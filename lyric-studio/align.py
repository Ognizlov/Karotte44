"""python align.py <name>   songs/<name>/audio.* + lyrics from song.js -> work/<name>/timeline.json

Finds the moment every single word is sung (CTC forced alignment with a German
speech model) and measures the bass, which makes the picture pulse.
A clean vocal track in songs/<name>/vocals.wav is used for the words if present.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import torch

os.environ.setdefault("DISABLE_SAFETENSORS_CONVERSION", "true")  # its download thread kept the program from ending
ROOT = Path(__file__).parent
MODEL = "jonatasgrosman/wav2vec2-large-xlsr-53-german"
FPS = 60
SAY = {"HIGH": "hai", "NOVOLINE": "novolein", "FACETIME": "feisteim", "LATE": "leit", "NIGHT": "neit", "ALL": "oll", "FORTNITE": "fortneit", "COUCH": "kautsch", "DRAKE": "dreik", "MORE": "mor", "LIFE": "leif", "7": "sieben", "6": "sechs", "1": "ein", "5": "fünf", "A8": "a acht", "GG-Belt": "gege belt", "Luniz": "lunis", "Burberry": "börberi", "Jeans": "dschiens", "BLN": "berlin", "Battlefield": "bättelfield", "H***n": "huren", "Flex": "flex", "Designer": "diseiner", "Kantstraße": "kantstrasse", "18": "achtzehn", "Asker": "asker", "300": "dreihundert", "22": "zweiundzwanzig", "10": "zehn", "iPhone": "aifon", "Money": "mani", "E**": "ihs", "2001": "zweitausendeins", "SLM": "es el em", "2-3": "zwei drei", "357": "drei fünf sieben", "V2": "vau zwei", "Shoot": "schut", "Rolis": "rolis", "SUV": "es ju wi", "Sweet": "swiet", "Sixteen": "sixtien", "through": "sru", "the": "se", "Track": "träck", "Free": "fri", "Game": "geim", "VVS": "vau vau es", "certified": "sörtifeid", "eBay": "ibei", "1942s": "neinzien forti tu", "Release": "rilies", "Day": "dei", "50": "fünfzig", "Jeans": "dschiens", "Weekday": "wiekdei", "Factory": "fäktori", "Gallery": "gälleri", "haten": "heiten", "Digga": "digga", "Fam": "fam", "Deutschrap": "deutschräp", "Dior": "dior", "iPhones": "aifons", "iCloud": "eiklaud", "Cops": "kops", "Young": "jang", "Player": "pleier"}  # these have to be spelled the way they are sung


def viterbi(logp, ids, blank):
    """Best frame for the start and end of every token."""
    states = [blank]
    for i in ids:
        states += [i, blank]
    T, S = len(logp), len(states)
    score = np.full(S, -np.inf)
    score[0], score[1] = logp[0, blank], logp[0, states[1]]
    came = np.zeros((T, S), np.int8)
    for t in range(1, T):
        opts = np.full((3, S), -np.inf)
        opts[0] = score
        opts[1, 1:] = score[:-1]
        for s in range(3, S, 2):
            if states[s] != states[s - 2]:
                opts[2, s] = score[s - 2]
        came[t] = opts.argmax(0)
        score = opts.max(0) + logp[t, states]
    s = S - 1 if score[-1] > score[-2] else S - 2
    path = [s]
    for t in range(T - 1, 0, -1):
        s -= int(came[t, s])
        path.append(s)
    path = np.array(path[::-1])
    return [(np.flatnonzero(path == 2 * k + 1)[0], np.flatnonzero(path == 2 * k + 1)[-1]) for k in range(len(ids))]


def words(audio, lines):
    from huggingface_hub import hf_hub_download
    from transformers import Wav2Vec2ForCTC

    vocab = json.loads(Path(hf_hub_download(MODEL, "vocab.json")).read_text())
    net = Wav2Vec2ForCTC.from_pretrained(MODEL).eval()
    x = torch.tensor((audio - audio.mean()) / (audio.std() + 1e-7), dtype=torch.float32)[None]
    with torch.no_grad():
        logp = net(x).logits[0].log_softmax(-1).numpy()
    sec = len(audio) / 16000 / len(logp)
    ids, owner = [], []
    for li, line in enumerate(lines):
        for wi, w in enumerate(line):
            for ch in re.sub(r"[^a-zäöüß]", "", SAY.get(w, w).lower()):
                if ch in vocab:
                    ids.append(vocab[ch])
                    owner.append((li, wi))
    out = [[None] * len(line) for line in lines]
    for (li, wi), (a, b) in zip(owner, viterbi(logp, ids, vocab.get("<pad>", 0))):
        w = out[li][wi]
        out[li][wi] = {"w": lines[li][wi], "start": w["start"] if w else round(a * sec, 3), "end": round((b + 1) * sec, 3)}
    last = 0.0
    for li, line in enumerate(out):  # a word without letters (***) gets the end of the word before it
        for wi, w in enumerate(line):
            line[wi] = w = w or {"w": lines[li][wi], "start": last, "end": last}
            last = w["end"]
    return out


def main(name):
    folder, work = ROOT / "songs" / name, ROOT / "work" / name
    lines = [[re.sub(r"^[rgb]:", "", w) for w in re.split(r"[\s|/]+", t) if w] for t in json.loads((work / "song.json").read_text())]
    mix = next(p for p in sorted(folder.glob("audio.*")))
    voc = folder / "vocals.wav"
    timed = words(librosa.load(voc if voc.exists() else mix, sr=16000)[0], lines) if lines else []
    y, sr = librosa.load(mix, sr=16000)
    spec = np.abs(librosa.stft(y, n_fft=1024, hop_length=80))
    low = spec[2:9].sum(0)
    hit = np.maximum(0, np.diff(low, prepend=low[0]))
    env, e = np.zeros(int(np.ceil(len(y) / sr * FPS))), 0.0
    top = np.percentile(hit[hit > 0], 99.3)
    for n in range(len(env)):
        a = int(n / FPS * sr / 80)
        e = max(e * 0.86, min(1.0, hit[a : a + 4].max(initial=0) / top) ** 1.5)
        env[n] = e
    end = min(timed[-1][-1]["end"] + 0.12, len(y) / sr) if timed else len(y) / sr
    (work / "timeline.json").write_text(json.dumps({"fps": FPS, "frames": len(env), "end": round(end, 3), "lines": timed, "bass": np.round(env, 3).tolist()}))
    for line in timed:
        print("  ".join(f"{w['w']} {w['start']:.2f}" for w in line))


if __name__ == "__main__":
    main(sys.argv[1])
