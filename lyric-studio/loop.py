"""Own instrumentals in a given tempo, to put under a video.

python loop.py <collage|arcade> <bpm> <first downbeat in s> <length in s> <out.wav>
"""
import sys

import numpy as np
import soundfile as sf

from beat import SR, add, filt, hat, hz, kick, snare


def tone(m, dur, kind, decay=0.25, duty=0.25):
    t = np.arange(int(dur * SR)) / SR
    ph = (hz(m) * t) % 1
    y = {"pulse": np.where(ph < duty, 1.0, -1.0), "tri": 4 * np.abs(ph - 0.5) - 1, "saw": 2 * ph - 1}[kind]
    y = y * np.exp(-t / decay)
    y[-200:] *= np.linspace(1, 0, 200)
    return y


def boom(m, dur):
    t = np.arange(int(dur * SR)) / SR
    y = np.tanh(2.4 * np.sin(2 * np.pi * hz(m) * t)) * np.exp(-t * 1.5)
    y[-600:] *= np.linspace(1, 0, 600)
    return y


def main(style, bpm, first, length, out):
    beat, n = 60 / bpm, int(length * SR)
    bar, dr, lo, me = 4 * beat, np.zeros(n), np.zeros(n), np.zeros(n)
    k, s = kick(), snare()

    def put(track, y, t, vol):
        if 0 <= t < length:
            add(track, y, t, vol)

    roots = (38, 38, 34, 36) if style == "collage" else (40, 36, 43, 38)
    for b in range(-1, int(length / bar) + 1):
        t0, r = first + b * bar, roots[b % 4]
        if style == "collage":  # bouncy half-time with brass stabs
            for p in (0, 0.75, 1.5, 2.75) if b % 2 else (0, 1.5, 2.5):
                put(dr, k, t0 + p * beat, 0.9)
                put(lo, boom(r - 12 if r > 36 else r, 0.9 * beat), t0 + p * beat, 0.55)
            put(dr, s, t0 + 2 * beat, 0.7)
            for i in range(16):
                put(dr, hat(), t0 + i * beat / 4, 0.24 if i % 2 == 0 else 0.13)
            for p in (0, 0.75, 3.5) if b % 2 == 0 else (0, 1.5):
                for m in (r + 24, r + 27, r + 31):
                    put(me, filt(tone(m, 0.4, "saw", 0.13), "low", 2600), t0 + p * beat, 0.1)
            for i, m in enumerate((12, 0, 15, 12, 19, 15, 12, 10)):
                put(me, tone(r + 24 + m, 0.3, "tri", 0.1), t0 + i * beat / 2, 0.12)
        else:  # chiptune
            for p in range(4):
                put(dr, k, t0 + p * beat, 0.75)
            for p in (1, 3):
                put(dr, s, t0 + p * beat, 0.42)
            for i in range(8):
                put(dr, hat(0.02), t0 + (i + 0.5) * beat / 2, 0.16)
                put(lo, tone(r - 12 + (12 if i % 2 else 0), beat / 2, "tri", 0.3), t0 + i * beat / 2, 0.42)
            third = 3 if r in (40,) else 4
            for i in range(16):
                put(me, tone(r + 24 + (0, third, 7, 12)[i % 4], beat / 4, "pulse", 0.12, 0.125), t0 + i * beat / 4, 0.09)
            for p, m, d in ((0, 19, 1), (1, 16 if third == 4 else 15, 0.5), (1.5, 19, 0.5), (2, 24, 1), (3, 23 if b % 2 else 22, 0.5), (3.5, 19, 0.5)):
                put(me, tone(r + 24 + m - 12, d * beat, "pulse", 0.35, 0.5), t0 + p * beat, 0.1)
    width = np.roll(me, int(0.011 * SR))
    mix = np.stack([dr * 0.8 + lo + me, dr * 0.8 + lo + width])
    mix = np.tanh(mix * 1.1)
    mix /= np.abs(mix).max() * 1.05
    mix[:, -int(0.35 * SR) :] *= np.linspace(1, 0, int(0.35 * SR))
    sf.write(out, mix.T, SR)


if __name__ == "__main__":
    main(sys.argv[1], *map(float, sys.argv[2:5]), sys.argv[5])
