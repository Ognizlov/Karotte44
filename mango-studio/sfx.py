"""Sound effects and the backing riddim, all synthesised with numpy."""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rnd = np.random.default_rng(7)


def T(d):
    return np.arange(int(d * SR)) / SR


def filt(y, lo=None, hi=None):
    if lo and hi:
        return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), y)
    return sosfilt(butter(2, lo or hi, "high" if lo else "low", fs=SR, output="sos"), y)


def noise(d):
    return rnd.standard_normal(int(d * SR))


def sweep(f0, f1, d, power=1.0):
    t = T(d)
    f = f0 + (f1 - f0) * (t / d) ** power
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def ring(freqs, d, decay):
    t = T(d)
    return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * decay * (1 + i * 0.25)) for i, f in enumerate(freqs)) / len(freqs)


def put(y, x, at):
    i = int(at * SR)
    x = x[: max(0, len(y) - i)]
    y[i : i + len(x)] += x


def ding():
    return ring([1568, 3136, 4710], 0.9, 6) * 0.7


def scrape():
    d = 0.42
    t = T(d)
    y = filt(noise(d), 900, 3800) * (0.6 + 0.4 * np.sin(2 * np.pi * 34 * t)) + 0.25 * np.sin(2 * np.pi * (2100 + 160 * np.sin(2 * np.pi * 21 * t)) * t)
    return y * np.sin(np.pi * t / d) ** 0.5 * 0.33


def whistle():
    return sweep(1500, 420, 0.6) * np.linspace(0.3, 1, int(0.6 * SR)) * 0.28


def crash():
    y = np.zeros(int(1.5 * SR))
    put(y, noise(0.12) * np.exp(-T(0.12) * 40), 0)
    put(y, filt(noise(0.7), 2500) * np.exp(-T(0.7) * 9) * 0.7, 0)
    for _ in range(46):
        f = rnd.uniform(1900, 8200)
        put(y, ring([f, f * 1.51, f * 2.3], 0.35, rnd.uniform(14, 40)) * rnd.uniform(0.15, 0.6), rnd.exponential(0.16))
    return np.tanh(y * 1.3) * 0.8


def pop():
    return sweep(320, 1100, 0.09) * np.exp(-T(0.09) * 18) * 0.8


def sting():
    y = np.zeros(int(1.4 * SR))
    for i, f in enumerate([110, 131, 156]):
        t = T(1.2)
        saw = 2 * ((f * t) % 1) - 1
        put(y, filt(saw, hi=900) * np.exp(-t * 2.4) * 0.35, 0.0 + i * 0.012)
    return y


def tick():
    return filt(noise(0.03), 1800, 5000) * np.exp(-T(0.03) * 160) * 1.2


def dun():
    y = np.zeros(int(1.5 * SR))
    for at, f in [(0, 98), (0.24, 98), (0.48, 78)]:
        d = 0.9 if at > 0.4 else 0.22
        t = T(d)
        saw = (2 * ((f * t) % 1) - 1) + (2 * ((f * 1.5 * t) % 1) - 1) * 0.6 + (2 * ((f * 2.005 * t) % 1) - 1) * 0.5
        put(y, filt(saw, hi=1500) * np.exp(-t * 3) * 0.42, at)
    return y


def thud():
    return sweep(130, 42, 0.35, 0.5) * np.exp(-T(0.35) * 13) * 1.1 + np.pad(filt(noise(0.05), hi=700) * 0.6, (0, int(0.35 * SR) - int(0.05 * SR)))


def violin():
    y = np.zeros(int(2.1 * SR))
    for at, f, d in [(0, 659, 0.45), (0.42, 622, 0.45), (0.84, 587, 0.45), (1.26, 554, 0.8)]:
        t = T(d)
        ph = 2 * np.pi * f * t + 3.0 * np.sin(2 * np.pi * 6 * t)
        saw = sum(np.sin(k * ph) / k for k in range(1, 8))
        put(y, saw * np.minimum(1, t / 0.06) * np.minimum(1, (d - t) / 0.12) * 0.17, at)
    return y


def click():
    return filt(noise(0.02), 1200) * np.exp(-T(0.02) * 220) * 1.6


def kibble():
    y = np.zeros(int(0.95 * SR))
    for _ in range(80):
        f = rnd.uniform(1100, 3600)
        put(y, ring([f, f * 1.7], 0.03, 120) * rnd.uniform(0.3, 1), rnd.uniform(0, 0.8))
    return y * 0.7


def choir():
    d = 1.9
    t = T(d)
    y = sum(np.sin(2 * np.pi * f * t + 1.6 * np.sin(2 * np.pi * 5.3 * t + i)) for i, f in enumerate([523, 659, 784, 1046, 1318]))
    return y * np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.7) * 0.075


def cricket():
    y = np.zeros(int(0.95 * SR))
    for at in (0, 0.42):
        for k in range(3):
            t = T(0.05)
            put(y, np.sin(2 * np.pi * 4300 * t) * np.sin(np.pi * t / 0.05) * 0.24, at + 0.08 + k * 0.075)
    return y


def beeps():
    y = np.zeros(int(1.9 * SR))
    for i in range(7):
        put(y, np.sign(np.sin(2 * np.pi * (700 + i * 90) * T(0.06))) * 0.11, i * 0.125)
    for i in range(3):
        put(y, np.sign(np.sin(2 * np.pi * 330 * T(0.17))) * 0.17, 0.95 + i * 0.25)
    return filt(y, hi=5000)


def whoosh():
    t = T(0.32)
    return filt(noise(0.32), 500, 3500) * np.sin(np.pi * t / 0.32) ** 2 * 0.55


def boing():
    t = T(0.6)
    return np.sin(2 * np.pi * 190 * t + 7 * np.sin(2 * np.pi * 13 * t) * np.exp(-t * 4)) * np.exp(-t * 5) * 0.6


def burp():
    d = 0.95
    t = T(d)
    f = 74 + 20 * np.sin(2 * np.pi * 1.1 * t) + 9 * filt(noise(d), hi=30) * 8
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    src = saw * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 27 * t))) + noise(d) * 0.08
    y = filt(src, 380, 620) * 1.6 + filt(src, 850, 1250) + filt(src, hi=260) * 0.8
    return np.tanh(y * 1.2) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.15) * 0.75


def riddim(d, bpm=92):
    """One-drop loop: bass, offbeat skank, rim shot on beat three."""
    y = np.zeros(int((d + 2) * SR))
    beat = 60 / bpm
    chords = [(220.0, 261.6, 329.6), (196.0, 246.9, 293.7)]
    bass = [[(0, 55), (1.5, 65.4), (2, 82.4), (3, 65.4)], [(0, 49), (1.5, 61.7), (2, 73.4), (3, 49)]]
    bar = 0
    while bar * 4 * beat < d:
        c = chords[(bar // 2) % 2]
        t0 = bar * 4 * beat
        for b in range(4):
            t = T(0.11)
            stab = sum(np.sign(np.sin(2 * np.pi * f * 2 * t)) for f in c) * np.exp(-t * 26)
            put(y, filt(stab, 500, 3200) * 0.16, t0 + (b + 0.5) * beat)
            put(y, filt(noise(0.04), 7000) * np.exp(-T(0.04) * 90) * 0.12, t0 + b * beat)
            put(y, filt(noise(0.04), 7000) * np.exp(-T(0.04) * 90) * 0.07, t0 + (b + 0.5) * beat)
        put(y, sweep(110, 45, 0.25, 0.4) * np.exp(-T(0.25) * 14) * 0.7, t0 + 2 * beat)
        put(y, filt(noise(0.05), 900, 2600) * np.exp(-T(0.05) * 70) * 0.55, t0 + 2 * beat)
        for at, f in bass[(bar // 2) % 2]:
            t = T(beat * 0.8)
            put(y, (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 2.5) * np.minimum(1, t / 0.008) * 0.5, t0 + at * beat)
        bar += 1
    return y[: int(d * SR)]
