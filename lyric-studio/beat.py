"""Dark trap beat for the demo song plus the rapped lines, cut onto the grid.

python beat.py <rap.wav>  -> songs/stahl/audio.wav and vocals.wav
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
BPM = 82
BEAT = 60 / BPM
BAR = 4 * BEAT
BARS = 9
ROOT = Path(__file__).parent
N = int((BARS * BAR - 0.35) * SR)
rnd = np.random.default_rng(4)


def filt(y, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), y)


def add(track, y, t, vol=1.0):
    a = int(t * SR)
    y = y[: max(0, len(track) - a)]
    track[a : a + len(y)] += y * vol


def env(n, decay):
    return np.exp(-np.arange(n) / SR / decay)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def kick():
    t = np.arange(int(0.32 * SR)) / SR
    return np.tanh(2.2 * np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 34)))) * np.exp(-t * 11)) + filt(rnd.normal(size=len(t)), "high", 3000) * np.exp(-t * 400) * 0.3


def bass(m, dur, slide=None):
    t = np.arange(int(dur * SR)) / SR
    f = np.full(len(t), hz(m))
    if slide:
        k = np.clip((t - dur * 0.55) / 0.09, 0, 1)
        f = f * (hz(slide) / hz(m)) ** k
    y = np.tanh(2.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 1.1)
    y[-600:] *= np.linspace(1, 0, 600)
    return y


def snare():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 190 * t) * env(n, 0.05)
    clap = filt(rnd.normal(size=n), "band", (900, 7000)) * (env(n, 0.07) + 0.6 * (np.sin(t * 2 * np.pi * 80) > 0) * (t < 0.035))
    return np.tanh(1.6 * (0.6 * body + clap))


def hat(d=0.03):
    n = int(0.16 * SR)
    return filt(rnd.normal(size=n), "high", 7500) * env(n, d)


def bell(m, d=0.9):
    t = np.arange(int(1.6 * SR)) / SR
    return sum(a * np.sin(2 * np.pi * hz(m) * r * t) * np.exp(-t * k / d) for r, a, k in ((1, 1, 2.4), (2.0, 0.35, 4), (3.01, 0.22, 7), (5.4, 0.1, 12)))


def pad(ms, dur):
    t = np.arange(int(dur * SR)) / SR
    y = sum(((hz(m) * d * t + p) % 1) * 2 - 1 for m in ms for d, p in ((0.996, 0.1), (1.004, 0.6), (1.0, 0.3)))
    e = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.2)
    return filt(y, "low", 900) * e


def room(y, dec=1.4, wet=0.2):
    n = int(dec * SR)
    out = []
    for _ in range(2):
        ir = filt(rnd.normal(size=n), "band", (250, 6000)) * env(n, dec / 5)
        out.append(y + wet * fftconvolve(y, ir / np.sqrt((ir**2).sum()))[: len(y)])
    return np.array(out)


CHORDS = [(41, (53, 56, 60)), (37, (53, 56, 61)), (34, (53, 58, 61)), (36, (52, 55, 60))]  # Fm Db Bbm C


def music():
    drums, low, mel = np.zeros(N), np.zeros(N), np.zeros(N)
    k, s = kick(), snare()
    for b in range(BARS):
        t0, (root, ch) = b * BAR, CHORDS[b % 4]
        last = b == BARS - 1
        add(mel, pad(ch, BAR), t0, 0.05)
        for i, n in enumerate((ch[2] + 12, ch[1] + 12, ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 13 if b % 4 == 3 else ch[1] + 12, ch[0] + 12, ch[2])):
            if not last or i < 1:
                add(mel, bell(n), t0 + i * BEAT / 2, 0.16)
        if last:
            add(drums, k, t0, 1.0)
            add(low, bass(root - 12 + 5, BAR - 0.4), t0, 0.75)
            crash = filt(rnd.normal(size=int(1.9 * SR)), "high", 4500)
            add(drums, crash * env(len(crash), 0.5), t0, 0.3)
            continue
        for p, d in ((0, 1.4), (1.75, 0.7), (2.5, 1.4)) if b % 2 == 0 else ((0, 0.7), (0.75, 1.2), (2.5, 0.7), (3.25, 0.7)):
            add(drums, k, t0 + p * BEAT, 0.95)
            add(low, bass(root - 12, d * BEAT, root if p == 2.5 and b % 2 == 0 else None), t0 + p * BEAT, 0.6)
        for p in (1, 3):
            add(drums, s, t0 + p * BEAT, 0.62)
        for i in range(16):
            add(drums, hat(), t0 + i * BEAT / 4, 0.3 if i % 2 == 0 else 0.17)
        if b % 2:
            for i in range(9):
                add(drums, hat(0.02), t0 + 3 * BEAT + i * BEAT / 9, 0.1 + 0.02 * i)
        add(drums, hat(0.12), t0 + 2.5 * BEAT, 0.2)
    duck = np.ones(N)
    for b in range(BARS - 1):
        for p in (0, 2.5):
            a = int((b * BAR + p * BEAT) * SR)
            duck[a : a + 7000] = np.linspace(0.35, 1, 7000)[: len(duck[a : a + 7000])]
    return drums + low, room(mel * duck, 2.2, 0.5)


def stretch(y, rate):
    with tempfile.TemporaryDirectory() as d:
        sf.write(f"{d}/a.wav", y, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/a.wav", "-af", f"rubberband=tempo={rate}:formant=preserved:transients=crisp", f"{d}/b.wav"], check=True)
        return sf.read(f"{d}/b.wav")[0]


def tighten(y, hit, keep=0.05):
    """Shorten breaths inside a line; returns the audio and the new time of the last word."""
    level = np.convolve(np.abs(y), np.ones(960) / 960, "same")
    quiet = level < 0.035 * level.max()
    edge = np.flatnonzero(np.diff(np.r_[0, quiet, 0]))
    drop = np.zeros(len(y), bool)
    for a, b in zip(edge[::2], edge[1::2]):
        if b - a > (keep + 0.04) * SR and a > 0.1 * SR and b < len(y) - 0.1 * SR:
            drop[a + int(keep * SR / 2) : b - int(keep * SR / 2)] = True
    return y[~drop], hit - drop[: int(hit * SR)].sum() / SR


def rap(path):
    """Last stressed word of every line lands on beat 4."""
    from align import words

    import json

    lines = [[w for w in line] for line in json.loads((ROOT / "songs/stahl/lyrics.json").read_text())]
    y16 = librosa.load(path, sr=16000)[0]
    timed = words(y16, lines)
    y = librosa.load(path, sr=SR)[0]
    track = np.zeros(N)
    for b, line in enumerate(timed):
        a, z = line[0]["start"], line[-1]["end"]
        hit = line[-1]["start"]
        stop = min(z + 0.14, timed[b + 1][0]["start"] - 0.02 if b + 1 < len(timed) else z + 0.3)
        cut, hit = tighten(y[int(max(0, a - 0.03) * SR) : int(stop * SR)].copy(), hit - a + 0.03)
        cut[-900:] *= np.linspace(1, 0, 900)
        rate = np.clip(hit / (3 * BEAT), 0.72, 1.62)
        cut = stretch(cut, rate)
        print(f"{b + 1}: {hit:.2f}s  rate {rate:.2f}  {' '.join(w['w'] for w in line)}")
        add(track, cut / np.sqrt((cut**2).mean()) * 0.13, b * BAR + 0.0)
    v = filt(track, "high", 95)
    v = np.tanh(v * 2.4) / 1.6
    return v + 0.25 * filt(v, "high", 3500)


if __name__ == "__main__":
    v = rap(sys.argv[1])
    beat, mel = music()
    level = np.convolve(np.abs(v), np.ones(4800) / 4800, "same")
    dip = 1 - 0.3 * np.clip(level / 0.08, 0, 1)
    delay = np.zeros(N)
    add(delay, filt(v, "band", (500, 3500)), BEAT * 0.75, 0.16)
    out = np.stack([v, v]) * 0.95 + room(v, 0.7, 0.12) * 0.25 + np.stack([delay * 0.6, delay]) + beat * 0.62 * (0.4 + 0.6 * dip) + mel * dip
    out = np.tanh(out * 0.95)
    out /= np.abs(out).max() * 1.05
    out[:, -int(0.3 * SR) :] *= np.linspace(1, 0, int(0.3 * SR))
    sf.write(ROOT / "songs/stahl/audio.wav", out.T, SR)
    sf.write(ROOT / "songs/stahl/vocals.wav", v / np.abs(v).max() * 0.9, SR)
