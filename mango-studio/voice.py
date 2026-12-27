"""Patois voices with several takes per line.

Both voices were invented by Qwen3-TTS VoiceDesign from a text description
(voices/*.wav), no real person was copied. Qwen3-TTS then speaks every line a
few times, half of them from a phonetic respelling. A phoneme recogniser
listens to all takes and the one closest to the hand-written Patois
pronunciation (`ipa` in the stories) is used. The sound itself is not
processed, which keeps it natural.
"""
import hashlib
import json
import re
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
import torch

SR = 24000
ROOT = Path(__file__).parent
CACHE = ROOT / "work" / "takes"
TTS = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
ASR = "facebook/wav2vec2-lv-60-espeak-cv-ft"
TAKES = 4
MEOW = ("Miiiaaaaaaaaooooooow! Miaaaaaaooooow!", "mjaaaaaau")
REF = "Mommy put har glass pon di table. Mi look pon di glass. Mi nah do nothing, yuh know. A nuh me. A gravity do dat."

# How Patois is written when it should be read aloud, not looked at.
RESPELL = {
    "mommy": "Mami", "table": "tyebl", "glass": "glaas", "say": "seh", "round": "roun", "brown": "Broun", "mawnin": "maanin",
    "strong": "strang", "bottom": "battam", "call": "kaal", "soft": "saaf", "scale": "skyel", "three": "tree", "o'clock": "aklak",
    "can": "kyan", "shake": "shyek", "hungry": "ungry", "breakfast": "Brekfas", "dinner": "Dinna", "touch": "tuch", "don't": "dohn",
    "again": "agen", "how": "hou", "now": "nou", "like": "laik", "liar": "laya", "so": "suh", "go": "guh", "him": "im", "must": "mus",
}


def spoken(say):
    text = re.sub(r"[A-Z]{2,}", lambda m: m[0].lower(), say).replace("...", ", ").strip(" ,")
    return text[0].upper() + text[1:]


def respelled(text):
    return re.sub(r"[A-Za-z']+", lambda m: RESPELL.get(m[0].lower(), m[0]), text)


def sounds(s):
    s = re.sub(r"[ˈˌː\s.,!?…'ʰ̃]", "", s)
    for a, b in {"æ": "a", "ɑ": "a", "ɐ": "a", "ə": "a", "ᵻ": "i", "ɪ": "i", "ɚ": "a", "ɜ": "a", "ʊ": "u", "ɔ": "o", "ɾ": "t", "ʧ": "tʃ", "ɛ": "e"}.items():
        s = s.replace(a, b)
    return s


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


def trim(y, floor=0.015, pad=0.03):
    y = y / (np.abs(y).max() + 1e-9) * 0.8
    loud = np.flatnonzero(np.abs(y) > floor)
    y = y[max(0, loud[0] - int(pad * SR)) : loud[-1] + int(2 * pad * SR)].copy()
    n = int(0.01 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-3 * n :] *= np.linspace(1, 0, 3 * n)
    return y


class Voice:
    def __init__(self):
        self.tts = self.asr = None

    def heard(self, y):
        if self.asr is None:
            from huggingface_hub import hf_hub_download
            from transformers import Wav2Vec2ForCTC

            vocab = json.loads(Path(hf_hub_download(ASR, "vocab.json")).read_text())
            self.asr = Wav2Vec2ForCTC.from_pretrained(ASR).eval(), {i: p for p, i in vocab.items()}
        model, names = self.asr
        x = torch.tensor(librosa.resample(y, orig_sr=SR, target_sr=16000), dtype=torch.float32)
        with torch.no_grad():
            ids = model(((x - x.mean()) / (x.std() + 1e-7))[None]).logits[0].argmax(-1)
        return "".join(names[i] for i in torch.unique_consecutive(ids).tolist() if not names[i].startswith("<"))

    def record(self, jobs):
        """jobs: (who, text, ipa). Makes all takes, keeps the best one of each line."""
        CACHE.mkdir(parents=True, exist_ok=True)
        jobs = [j for j in dict.fromkeys(jobs) if not self.path(*j).exists()]
        if not jobs:
            return
        from qwen_tts import Qwen3TTSModel

        torch.manual_seed(5)
        tts = Qwen3TTSModel.from_pretrained(TTS, device_map="cpu", dtype=torch.float32)
        prompts = {w: tts.create_voice_clone_prompt(ref_audio=str(ROOT / f"voices/{w}.wav"), ref_text=REF) for w in {j[0] for j in jobs}}
        for n, (who, text, ipa) in enumerate(jobs, 1):
            texts = [text if i % 2 == 0 else respelled(text) for i in range(TAKES)]
            wavs, _ = tts.generate_voice_clone(text=texts, language=["English"] * TAKES, voice_clone_prompt=prompts[who] * TAKES, max_new_tokens=70)
            scored = []
            for y in wavs:
                y = trim(np.asarray(y, dtype=np.float32))
                got = self.heard(y)
                want = sounds(ipa)
                slow = max(0, len(y) / SR - 0.16 * len(want) - 0.6)
                if who == "mango" and text == MEOW[0]:  # a shout: the longest, highest take wins
                    f0 = np.nanmedian(librosa.yin(y, fmin=120, fmax=900, sr=SR))
                    scored.append((1000 / (f0 * min(len(y) / SR, 2.6)), got, y))
                    continue
                scored.append((distance(sounds(got), want) / len(want) + 0.3 * slow, got, y))
            score, got, y = min(scored, key=lambda s: s[0])
            sf.write(self.path(who, text, ipa), y, SR)
            print(f"{n}/{len(jobs)} {who} {score:.2f} {text} -> {got}  (all {[round(s[0], 2) for s in scored]})", flush=True)

    def path(self, who, text, ipa):
        return CACHE / (hashlib.sha1(f"{who}|{text}|{ipa}|{TAKES}".encode()).hexdigest()[:16] + ".wav")

    def say(self, who, text, ipa):
        return sf.read(self.path(who, text, ipa), dtype="float32")[0]
