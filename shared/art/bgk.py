# Rechenkerne für Hintergründe (numba): Punkte, Meer, Wolken, Polarlicht, Spiegelung, Silhouetten
import numpy as np, math, numba as nb
from scipy.ndimage import map_coordinates as mc, gaussian_filter as gf
from PIL import Image, ImageDraw, ImageFont
import fx
from kit import smooth, sin, cos, tau, pi, pulse, hexc
H = fx.H
@nb.njit(fastmath=True)
def n3(x, y, z, p0, p1, p2, pm, gr):
    fx_, fy, fz = np.floor(x), np.floor(y), np.floor(z); ix, iy, iz = int(fx_), int(fy), int(fz); dx, dy, dz = x - fx_, y - fy, z - fz
    u = dx * dx * dx * (dx * (dx * 6 - 15) + 10); v = dy * dy * dy * (dy * (dy * 6 - 15) + 10); w = dz * dz * dz * (dz * (dz * 6 - 15) + 10); s = 0.
    for a in range(2):
        ha = pm[((ix + a) % p0) & 255]
        for b in range(2):
            hb = pm[(ha + (iy + b) % p1) & 255]
            for c in range(2):
                h = pm[(hb + (iz + c) % p2) & 255]; s += (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w) * (gr[h, 0] * (dx - a) + gr[h, 1] * (dy - b) + gr[h, 2] * (dz - c))
    return s * 1.5
@nb.njit(fastmath=True)
def fb(x, y, z, p0, p1, p2, oc, pm, gr):
    a, s, o = .5, 1, 0.
    for i in range(oc): o += a * n3(x * s, y * s, z * s, p0 * s, p1 * s, p2 * s, pm, gr); a *= .5; s *= 2
    return o
@nb.njit(parallel=False, fastmath=True, cache=True)
def _splat(im, xs, ys, rs, cs, x0, y0, d, p):
    h, w = im.shape[:2]
    for i in range(len(xs)):
        R = rs[i] * (2.6 if p > 1.5 else 6); cx, cy, q = (xs[i] - x0) / d, (y0 - ys[i]) / d, R / d + 1
        for y in range(max(0, int(cy - q)), min(h, int(cy + q) + 1)):
            for x in range(max(0, int(cx - q)), min(w, int(cx + q) + 1)):
                r2 = ((x - cx) ** 2 + (y - cy) ** 2) * d * d / (rs[i] * rs[i]); k = math.exp(-r2) if p > 1.5 else (1 / (1 + 4 * r2) ** 1.5) if p > .5 else (1. if r2 < .8 else max(0., (1 - r2) * 5))
                for c in range(3): im[y, x, c] += cs[i, c] * k
def splat(im, X, Y, xs, ys, rs, cs, p=2.0):   # Leuchtpunkte: p 2 weich, 1 mit Hof, 0 Scheibe
    xs, ys = np.atleast_1d(xs).astype(float), np.atleast_1d(ys).astype(float); n = len(xs); rs = np.broadcast_to(np.asarray(rs, float), (n,)); cs = np.broadcast_to(np.asarray(cs, float), (n, 3)); _splat(im, xs, ys, np.ascontiguousarray(rs), np.ascontiguousarray(cs), X[0, 0], Y[0, 0], X[0, 1] - X[0, 0], p); return im
def pal(cs, idx): return np.array([H(c) for c in cs])[idx % len(cs)]
def bilin(im, X, Y, x, y, order=1, mode='nearest'):   # Bild an Weltkoordinaten abtasten
    d = X[0, 1] - X[0, 0]; c = [(Y[0, 0] - y) / d, (x - X[0, 0]) / d]; return np.stack([mc(im[..., i], c, order=order, mode=mode) for i in range(im.shape[-1])], -1) if im.ndim == 3 else mc(im, c, order=order, mode=mode)
def mirror(im, X, Y, y0, t, amp=.02, dark=.75, tint='#ffffff', fr=9, sp=3, seed=1, sq=1.0):   # Spiegelung im Wasser unterhalb y0
    d = np.maximum(y0 - Y, 0); q = 1 / (d + .06); n = fx.fbm(X * fr * .35 * q * .22 + 20, q * 2.2 + 20, t * sp, (64, 64, sp), 3, seed); n2 = fx.pn(X * fr * q * .12 + 9, q * 5 + 20, t * sp, (64, 64, sp), seed + 4)
    r = bilin(im, X, Y, X + (n * .5 + n2 * .4) * amp * (1 + d), np.minimum(y0 + d * sq + (n + n2 * .6) * amp * 3 * (d + .15), 1.0)); f = dark * (.62 + .38 * smooth(0, .8, 1 - d)); m = (Y < y0)[..., None]; return np.where(m, r * H(tint) * f[..., None], im)
def poly(X, pts, ss=2, blur=0):   # gefüllte Polygone (Weltkoordinaten) → Maske
    h, w = X.shape; k = h * ss / 2; im = Image.new('L', (w * ss, h * ss)); d = ImageDraw.Draw(im)
    for p in pts: d.polygon([((x * k + w * ss / 2), (h * ss / 2 - y * k)) for x, y in p], fill=255)
    a = np.asarray(im.resize((w, h), Image.LANCZOS if 0 else Image.BOX), float) / 255; return gf(a, blur) if blur else a
def ridge(X, y0, amp, seed, fr=1.0, oct=6, rough=.55, ph=0.0):   # Bergkamm als Höhe je Spalte
    x = X[0] * fr + ph; o = 0; a = amp; s = 1.0
    for i in range(oct): o = o + a * (1 - 2 * np.abs(fx.pn(x * s + 30 + i * 7.3, 0 * x + .5 + i, 0 * x + .5, (64, 64, 64), seed + i))); a *= rough; s *= 2.03
    return y0 + o
def over(im, m, c): m = m[..., None] if m.ndim == 2 else m; return im * (1 - m) + (H(c) if isinstance(c, str) else c) * m
def pine(x, y, h, w=.36, n=7, rg=None):   # Tanne als Polygon
    p = [(x, y + h)]; L = []; R = []
    for i in range(1, n + 1): u = i / n; q = w * h * u ** .9 * (1 + (rg.uniform(-.12, .12) if rg is not None else 0)); yy = y + h * (1 - u * .9); L += [(x - q, yy - .02 * h), (x - q * .45, yy + .015 * h)]; R += [(x + q, yy - .02 * h), (x + q * .45, yy + .015 * h)]
    return p + R + [(x + .025 * h, y + .08 * h), (x + .025 * h, y), (x - .025 * h, y), (x - .025 * h, y + .08 * h)] + L[::-1]
def stars(im, X, Y, t, n=500, seed=1, ymin=-1, k=1.0, s=(.0018, .006), cols=('#ffffff', '#cfe0ff', '#ffe8c8', '#ffd0e8')):
    q = np.random.default_rng(seed); x, y = q.uniform(-1.8, 1.8, n), q.uniform(ymin, 1, n); m = q.random(n) ** 5; f = .55 + .45 * np.sin(tau * (t * q.integers(1, 4, n) + q.random(n))); splat(im, X, Y, x, y, s[0] + (s[1] - s[0]) * m, pal(cols, q.integers(0, 9, n)) * ((.35 + 1.6 * m) * f * k)[:, None], 1.0 if s[1] > .0055 else 2.0); return im
def glow(im, thr=.9, k=.4, sig=(6, 18, 44)):
    h = im.shape[0] / 540; b = np.clip(im - thr, 0, 10)[::2, ::2]; o = 0
    for s, w in zip(sig, (1, .8, .7)): o = o + w * np.stack([gf(b[..., i], s * h / 2) for i in range(3)], -1)
    return im + k * np.repeat(np.repeat(o, 2, 0), 2, 1)[:im.shape[0], :im.shape[1]]
# ---------- Meer ----------
def waves(n, L0, L1, amp, dirc, spread, seed, cyc=(1, 6)):   # Wellen mit ganzzahligen Umläufen → Schleife
    q = np.random.default_rng(seed); o = []
    for i in range(n): L = L0 * (L1 / L0) ** (i / (n - 1)); a = dirc + q.normal(0, spread); k = tau / L; o.append((k * math.cos(a), k * math.sin(a), amp * L * q.uniform(.6, 1.2), tau * max(cyc[0], min(cyc[1], round(1.2 / math.sqrt(L)))), q.uniform(0, tau)))
    return np.array(o)
@nb.njit(parallel=True, fastmath=True, cache=True)
def sea(X, Y, W, t, ch, pitch, f, far):
    """Strahl trifft Wellenfläche: liefert Abstand, Normale, Höhe (Abstand < 0 = Himmel)."""
    h, w = X.shape; o = np.empty((h, w, 5)); cp, sp = math.cos(pitch), math.sin(pitch)
    for j in nb.prange(h):
        for i in range(w):
            dx, dy, dz = X[j, i], f, Y[j, i]; L = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= L; dy /= L; dz /= L; dy, dz = dy * cp - dz * sp, dy * sp + dz * cp
            if dz >= -1e-4: o[j, i, 0] = -1; continue
            s = (ch - .0) / -dz
            if s > far: o[j, i, 0] = -1; continue
            for it in range(5):
                x, y = dx * s, dy * s; e = 0.; lod = s * .0022
                for q in range(len(W)):
                    if tau / math.hypot(W[q, 0], W[q, 1]) < lod * 5: continue
                    e += W[q, 2] * math.sin(W[q, 0] * x + W[q, 1] * y - W[q, 3] * t + W[q, 4])
                s = s + ((ch + dz * s) - e) / -dz * .8
            x, y = dx * s, dy * s; e = gx = gy = 0.; lod = s * .0022
            for q in range(len(W)):
                L_ = tau / math.hypot(W[q, 0], W[q, 1]); k = min(1., max(0., (L_ / (lod * 5) - 1)))
                if k <= 0: continue
                p = W[q, 0] * x + W[q, 1] * y - W[q, 3] * t + W[q, 4]; e += W[q, 2] * math.sin(p) * k; c = W[q, 2] * math.cos(p) * k; gx += c * W[q, 0]; gy += c * W[q, 1]
            n = 1 / math.sqrt(1 + gx * gx + gy * gy); o[j, i, 0] = s; o[j, i, 1] = -gx * n; o[j, i, 2] = -gy * n; o[j, i, 3] = n; o[j, i, 4] = e
    return o
def rays(X, Y, f, pitch):
    L = np.sqrt(X * X + f * f + Y * Y); a, b = f / L, Y / L; return X / L, a * math.cos(pitch) - b * math.sin(pitch), a * math.sin(pitch) + b * math.cos(pitch)
# ---------- Wolken ----------
@nb.njit(parallel=True, fastmath=True, cache=True)
def vclouds(X, Y, t, f, pitch, ch, z0, z1, cov, sc, sx, sy, sz, pz, dens, steps, far, pm, gr, sph, wind):
    """Volumenwolken zwischen z0 und z1; Flug nach vorn (pz = Periode in Flugrichtung). Liefert Licht, Umgebung, Deckung, Tiefe."""
    h, w = X.shape; o = np.zeros((h, w, 4)); cp, sp = math.cos(pitch), math.sin(pitch)
    for j in nb.prange(h):
        for i in range(w):
            dx, dy, dz = X[j, i], f, Y[j, i]; L = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= L; dy /= L; dz /= L; dy, dz = dy * cp - dz * sp, dy * sp + dz * cp
            if abs(dz) < 1e-4: dz = 1e-4
            a, b = (z0 - ch) / dz, (z1 - ch) / dz
            if a > b: a, b = b, a
            a = max(a, .05); b = min(b, far)
            if b <= a: continue
            st = (b - a) / steps; T = 1.; li = am = dp = 0.; s = a + st * (((i * 73 + j * 151) % 64) / 64.)
            for q in range(steps):
                x, y, z = dx * s, dy * s, ch + dz * s; hh = (z - z0) / (z1 - z0); g = 4 * hh * (1 - hh); g = g ** .5 if g > 0 else 0.
                d = fb(x * sc + 40, y * sc + t * pz + 400 * 0, z * sc * 1.2 + 20 + wind * t, 64, pz, 64, 5, pm, gr) + cov - (1 - g) * .55
                if d > 0:
                    d2 = fb((x + sx * .22) * sc + 40, (y + sy * .22) * sc + t * pz, (z + sz * .22) * sc * 1.2 + 20 + wind * t, 64, pz, 64, 3, pm, gr) + cov - (1 - g) * .4; k = 1 - math.exp(-d * dens * st); l = math.exp(-max(0., d2) * 5.5); li += T * k * l; am += T * k * (.35 + .65 * hh); dp += T * k * s; T *= 1 - k
                    if T < .02: break
                s += st
            o[j, i, 0] = li; o[j, i, 1] = am; o[j, i, 2] = 1 - T; o[j, i, 3] = dp / max(1e-4, 1 - T)
    return o
def half(fn, X, Y): Xs, Ys = X[::2, ::2], Y[::2, ::2]; r = fn(Xs, Ys); r = np.stack([gf(r[..., i], .7) for i in range(r.shape[-1])], -1); h, w = X.shape; from scipy.ndimage import zoom; return np.stack([zoom(r[..., i], (h / r.shape[0], w / r.shape[1]), order=1, grid_mode=True, mode='nearest') for i in range(r.shape[-1])], -1)
# ---------- Polarlicht ----------
@nb.njit(parallel=True, fastmath=True, cache=True)
def auro(X, Y, t, f, pitch, pm, gr, fr, steps, w1, hs):
    h, w = X.shape; o = np.zeros((h, w, 2)); cp, sp = math.cos(pitch), math.sin(pitch)
    for j in nb.prange(h):
        for i in range(w):
            dx, dy, dz = X[j, i], f, Y[j, i]; L = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= L; dy /= L; dz /= L; dy, dz = dy * cp - dz * sp, dy * sp + dz * cp
            if dz < .02: continue
            a = b = 0.
            for q in range(steps):
                u = (q + ((i * 37 + j * 91) % 16) / 16.) / steps; s = (.8 + hs * u ** 1.4) / (dz * 1.6 + .32); x, y = dx * s * fr, dy * s * fr; wx = .55 * n3(x * .5 + 20, y * .5 + 20, t * 2, 64, 64, 2, pm, gr); wy = .55 * n3(x * .5 + 33, y * .5 + 12, t * 2 + .5, 64, 64, 2, pm, gr); v = n3(x * w1 + wx + 20, (y + wy) * 1.0 + 20, t * 2, 64, 64, 2, pm, gr); r = math.exp(-(v / .075) ** 2) * (.45 + 1.1 * max(0., .4 + n3(x * 1.4 + 9, y * .7 + 7, t * 2, 64, 64, 2, pm, gr))); r *= .62 + .7 * n3(x * 9 + 7, y * 9 + 3, t * 4, 64, 64, 4, pm, gr); r = max(0., r); k = math.exp(-u * 2.6) * (1 if u > .05 else u * 20); a += r * k; b += r * k * u
            o[j, i, 0] = a / steps * 9; o[j, i, 1] = b / max(a, 1e-5)
    return o
