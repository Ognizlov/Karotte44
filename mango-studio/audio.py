"""story.json files in, per story: voices, timeline.json and the mixed audio.wav out."""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

import sfx
from voice import SR as VSR
from voice import Voice

SR = sfx.SR
FPS = 30
QUIET = {"fall", "black", "again", "burp"}  # beats where the music stops


def line(v, b, who):
    kind = b.get("voice")
    if kind == "burp":
        return sfx.burp()
    if kind == "meow":
        y = v.say("mango", "mjˈaːːˈaːːˈaːːˈaːːˈʊː!", f0=2.2, width=0.7, speed=0.5)
        y = np.tanh(y * 4) * 0.95
    elif b.get("ipa"):
        loud = b["say"].endswith("!") or "!!" in b["say"]
        y = v.say(who, b["ipa"], f0=(1.14 if loud else 1.0) * b.get("f0", 1), width=1.1 if loud else 1.0, speed=b.get("speed", 1))
        if loud:
            y = np.tanh(y * 1.9) * 0.9
    else:
        return None
    return resample_poly(y, SR // VSR, 1)


def rms_match(y, target=0.15):
    loud = np.abs(y) > 0.02
    r = np.sqrt(np.mean(y[loud] ** 2)) if loud.any() else 1
    return y * target / r


def build(path, v):
    story = json.loads(path.read_text())
    t = 0.0
    beats, clips = [], []
    for b in story["beats"]:
        who = b.get("who", "mango")
        y = line(v, b, who)
        pre = 0.0 if not beats else 0.06
        voice = t + pre
        dur = max(b.get("dur", 0), len(y) / SR if y is not None else 0)
        end = voice + dur
        nxt = end + b.get("post", 0)
        beats.append(dict(start=round(t, 4), voice=round(voice, 4), end=round(end, 4), next=round(nxt, 4)))
        if y is not None:
            clips.append((voice, rms_match(y, 0.19 if b.get("voice") == "meow" else 0.14), who))
        t = nxt
    frames = int(np.ceil(t * FPS))
    total = frames / FPS
    voices = np.zeros(int(total * SR) + SR)
    mango = np.zeros_like(voices)
    for at, y, who in clips:
        sfx.put(voices, y, at)
        if who == "mango":
            sfx.put(mango, y, at)

    fx = np.zeros_like(voices)
    for b, tb in zip(story["beats"], beats):
        for s in b.get("sfx", []):
            base = tb["end"] if s.get("from") == "end" else tb["voice"]
            sfx.put(fx, getattr(sfx, s["name"])(), max(0, base + s["dt"]))

    music = sfx.riddim(len(voices) / SR)
    music = np.pad(music, (0, len(voices) - len(music)))
    gate = np.ones_like(voices)
    for b, tb in zip(story["beats"], beats):
        if b["id"] in QUIET or b.get("mute"):
            gate[int(tb["start"] * SR) : int(tb["next"] * SR)] = 0
    k = int(0.04 * SR)
    gate = np.convolve(gate, np.ones(k) / k, "same")
    env = np.convolve(np.abs(voices), np.ones(k * 3) / (k * 3), "same")
    duck = 1 - 0.5 * np.clip(env / 0.05, 0, 1)

    out = voices + fx * 0.34 + music * gate * duck * 0.085
    out = out[: int(total * SR)]
    out = np.tanh(out / np.abs(out).max() * 1.5)
    out *= 0.89 / np.abs(out).max()
    sf.write(path.with_name("audio.wav"), np.stack([out, out], 1), SR)

    # Mouth opening per video frame, from the loudness of Mango's own voice.
    talk = []
    for i in range(frames):
        w = mango[int(i / FPS * SR) : int((i + 1.4) / FPS * SR)]
        talk.append(float(np.sqrt(np.mean(w**2))) if len(w) else 0.0)
    talk = np.array(talk)
    talk = np.clip(talk / (np.percentile(talk[talk > 0.01], 92) + 1e-9), 0, 1) ** 0.8
    path.with_name("timeline.json").write_text(json.dumps(dict(fps=FPS, frames=frames, beats=beats, talk=[round(float(x), 3) for x in talk])))
    print(f"{path.parent.name}: {total:.1f}s, {len(clips)} lines", flush=True)


if __name__ == "__main__":
    v = Voice()
    for p in sys.argv[1:]:
        build(Path(p), v)
