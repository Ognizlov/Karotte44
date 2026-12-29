"""Own dark beat plus rapped takes, one line per bar, last word on beat 4.

python rapsong.py <song> <folder with takes>
songs/<song>/rap.json: {"bpm", "style": "rise" | "gallop", "takes": [[file, [line, line, ...]], ...]}
"""
import json
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

import beat as B

SR = B.SR
STYLE = {  # root note and chord of every bar
    "rise": [(45, (57, 60, 64)), (41, (57, 60, 65)), (38, (57, 62, 65)), (40, (56, 59, 64))],  # Am F Dm E
    "gallop": [(38, (57, 62, 65)), (34, (58, 62, 65)), (43, (58, 62, 67)), (33, (57, 61, 64))],  # Dm Bb Gm A
}


def hoof(v=1.0):
    n = int(0.09 * SR)
    return B.filt(B.rnd.normal(size=n), "band", (260, 1300)) * B.env(n, 0.014) * 2.2 * v


def tom(m=33):
    t = np.arange(int(0.3 * SR)) / SR
    return np.sin(2 * np.pi * (B.hz(m) * t + 3 * (1 - np.exp(-t * 30)))) * np.exp(-t * 14)


def string(m, dur):
    t = np.arange(int(dur * SR)) / SR
    y = sum(((B.hz(m) * d * t) % 1) * 2 - 1 for d in (0.997, 1.003))
    return B.filt(y, "low", 1700) * np.exp(-t * 9)


def wind(n):
    y = B.filt(B.rnd.normal(size=n), "band", (300, 900))
    t = np.arange(n) / SR
    return y * (0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t) * np.sin(2 * np.pi * 0.31 * t + 1))


def crash(d=1.9):
    n = int(d * SR)
    return B.filt(B.rnd.normal(size=n), "high", 4200) * B.env(n, 0.5)


def riser(d):
    n = int(d * SR)
    return B.filt(B.rnd.normal(size=n), "high", 2500) * np.linspace(0, 1, n) ** 3


def music(style, bars):
    dr, lo, me = np.zeros(B.N), np.zeros(B.N), np.zeros(B.N)
    k, s = B.kick(), B.snare()
    for b in range(bars):
        t0, (root, ch) = b * B.BAR, STYLE[style][b % 4]
        end = b == bars - 1
        if end:
            root, ch = STYLE[style][0]
            B.add(dr, k, t0, 1.0); B.add(lo, B.bass(root - 12, B.BAR - 0.4), t0, 0.7); B.add(dr, crash(), t0, 0.28 if style == "rise" else 0.1)
            B.add(me, B.pad(ch, B.BAR), t0, 0.07); B.add(me, B.bell(ch[2] + 12), t0, 0.2)
            continue
        if style == "rise":
            full = b >= 4  # second verse is bigger
            B.add(me, B.pad(ch, B.BAR), t0, 0.05 if not full else 0.075)
            for i, n in enumerate((ch[0] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 12, ch[2] + 12)):
                B.add(me, B.bell(n), t0 + i * B.BEAT / 2, 0.15)
            if full:
                for i in range(16):
                    B.add(me, string(ch[(0, 2, 1, 2)[i % 4]], 0.3), t0 + i * B.BEAT / 4, 0.07)
            hold = b == bars - 2  # the walls: silence, then the hit
            for p, d in ((0, 1.4), (1.75, 0.7), (2.5, 1.4)) if b % 2 == 0 else ((0, 0.7), (0.75, 1.2), (2.5, 0.7), (3.25, 0.7)):
                if b == 0 and p < 2 or hold and 0.9 < p < 2:
                    continue
                B.add(dr, k, t0 + p * B.BEAT, 0.95); B.add(lo, B.bass(root - 12, d * B.BEAT), t0 + p * B.BEAT, 0.58)
            for p in (1, 3):
                if b or p == 3:
                    B.add(dr, s, t0 + p * B.BEAT, 0.6)
            for i in range(16):
                if b:
                    B.add(dr, B.hat(), t0 + i * B.BEAT / 4, 0.28 if i % 2 == 0 else 0.15)
            if b == 3:
                B.add(dr, riser(B.BAR / 2), t0 + B.BAR / 2, 0.3)
            if b == 4:
                B.add(dr, crash(), t0, 0.25)
        else:
            still = b == bars - 2  # last line: only a heartbeat
            B.add(me, B.pad(ch, B.BAR), t0, 0.07)
            if still:
                for p in (0, 0.33, 1.5, 1.83):
                    B.add(dr, tom(31), t0 + p * B.BEAT, 0.9)
                continue
            kid = b in (5, 6, 8, 9)  # thinner while the boy speaks
            for p in range(4):
                for q, v in ((0, 1.0), (1 / 3, 0.5), (2 / 3, 0.8)):  # three-beat gallop
                    B.add(dr, hoof(v), t0 + (p + q) * B.BEAT, 0.42 if not kid else 0.2)
                    B.add(dr, tom(38 if q else 33), t0 + (p + q) * B.BEAT, 0.3 * v if not kid else 0.12)
                    B.add(me, string(ch[(0, 1, 2)[int(q * 3 + 0.1)]] - (0 if b < 10 else -12), 0.26), t0 + (p + q) * B.BEAT, 0.13 if not kid else 0.06)
            if kid:
                for i, n in enumerate((ch[2] + 24, ch[1] + 24, ch[2] + 25, ch[0] + 24)):
                    B.add(me, B.bell(n, 1.6), t0 + i * B.BEAT, 0.13)
            for p in (0, 2.67) if not kid else (0,):
                B.add(dr, k, t0 + p * B.BEAT, 0.9); B.add(lo, B.bass(root - 12, 1.9 * B.BEAT), t0 + p * B.BEAT, 0.55)
            if not kid:
                B.add(dr, s, t0 + 2 * B.BEAT, 0.6)
            if b >= 10:
                for i in range(12):
                    B.add(dr, B.hat(), t0 + i * B.BEAT / 3, 0.22)
            if b == 9:
                B.add(dr, riser(B.BAR / 2), t0 + B.BAR / 2, 0.35)
    air = wind(B.N) * (0.05 if style == "gallop" else 0.0)
    return dr + lo, B.room(me, 2.2, 0.5) + air


def rap(conf, folder):
    from align import words

    parts, lines, soft = [], [], []
    for file, text in conf["takes"]:
        y = librosa.load(Path(folder) / file, sr=SR)[0]
        parts += [y / np.abs(y).max() * 0.8, np.zeros(int(0.5 * SR))]
        lines += [t.split() for t in text]
        soft += [file.startswith("k")] * len(text)
    y = np.concatenate(parts)
    timed = words(librosa.resample(y, orig_sr=SR, target_sr=16000), lines)
    track, ghost = np.zeros(B.N), np.zeros(B.N)
    for b, line in enumerate(timed):
        a, z, hit = line[0]["start"], line[-1]["end"], line[-1]["start"]
        stop = min(z + 0.16, timed[b + 1][0]["start"] - 0.02 if b + 1 < len(timed) else z + 0.3)
        cut, hit = B.tighten(y[int(max(0, a - 0.03) * SR) : int(stop * SR)].copy(), hit - a + 0.03, 0.05 if not soft[b] else 0.09)
        cut[-900:] *= np.linspace(1, 0, 900)
        rate = float(np.clip(hit / (3 * B.BEAT), 0.74, 1.55))
        cut = B.stretch(cut, rate)
        wait = max(0.0, 3 * B.BEAT - hit / rate)  # short lines start later, the rhyme still lands on 4
        print(f"{b + 1}: {hit:.2f}s rate {rate:.2f} wait {wait:.2f}  {' '.join(w['w'] for w in line)}")
        B.add(track if not soft[b] else ghost, cut / np.sqrt((cut**2).mean()) * 0.13, b * B.BAR + wait)
    v = np.tanh(B.filt(track, "high", 95) * 2.4) / 1.6
    v = v + 0.25 * B.filt(v, "high", 3500)
    g = np.tanh(B.filt(ghost, "high", 160) * 2.0) / 1.6
    return v, g


if __name__ == "__main__":
    name, folder = sys.argv[1:3]
    conf = json.loads((B.ROOT / f"songs/{name}/rap.json").read_text())
    bars = sum(len(t) for _, t in conf["takes"]) + 1
    B.BPM, B.BEAT, B.BAR, B.BARS = conf["bpm"], 60 / conf["bpm"], 240 / conf["bpm"], bars
    B.N = int((bars * B.BAR - 0.3) * SR)
    v, g = rap(conf, folder)
    drums, mel = music(conf["style"], bars)
    both = v + g
    dip = 1 - 0.32 * np.clip(np.convolve(np.abs(both), np.ones(4800) / 4800, "same") / 0.08, 0, 1)
    delay = np.zeros(B.N)
    B.add(delay, B.filt(both, "band", (500, 3500)), B.BEAT * 0.75, 0.16)
    out = np.stack([both, both]) * 0.95 + B.room(v, 0.7, 0.12) * 0.25 + B.room(g, 2.0, 0.5) * 0.35 + np.stack([delay * 0.6, delay]) + drums * 0.6 * (0.4 + 0.6 * dip) + mel * dip
    out = np.tanh(out * 0.95)
    out /= np.abs(out).max() * 1.05
    out[:, -int(0.4 * SR) :] *= np.linspace(1, 0, int(0.4 * SR))
    sf.write(B.ROOT / f"songs/{name}/audio.wav", out.T, SR)
    sf.write(B.ROOT / f"songs/{name}/vocals.wav", both / np.abs(both).max() * 0.9, SR)
