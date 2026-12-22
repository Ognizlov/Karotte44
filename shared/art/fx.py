# Nachbearbeitung in linearem Licht: periodisches Rauschen, Hintergründe, Glühen, Teilchen, Feuer, Blitze
import numpy as np, math
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
from kit import hexc, smooth, sin, cos, tau, pi, pulse
def H(c): return np.array(hexc(c)[:3])
_g = {}
import numba as nb
@nb.njit(parallel=True, fastmath=True, cache=True)
def _pn(x, y, z, p0, p1, p2, pm, gr):
    n = x.size; o = np.empty(n)
    for i in nb.prange(n):
        fx_, fy, fz = np.floor(x[i]), np.floor(y[i]), np.floor(z[i]); ix, iy, iz = int(fx_), int(fy), int(fz); dx, dy, dz = x[i] - fx_, y[i] - fy, z[i] - fz
        u = dx * dx * dx * (dx * (dx * 6 - 15) + 10); v = dy * dy * dy * (dy * (dy * 6 - 15) + 10); w = dz * dz * dz * (dz * (dz * 6 - 15) + 10); s = 0.
        for a in range(2):
            ha = pm[((ix + a) % p0) & 255]
            for b in range(2):
                hb = pm[(ha + (iy + b) % p1) & 255]
                for c in range(2): g = gr[pm[(hb + (iz + c) % p2) & 255]]; s += (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w) * (g[0] * (dx - a) + g[1] * (dy - b) + g[2] * (dz - c))
        o[i] = s * 1.5
    return o
def tab(seed=0):
    if seed not in _g: r = np.random.default_rng(seed + 11); v = r.normal(size=(256, 3)); _g[seed] = (r.permutation(256), v / np.linalg.norm(v, axis=1)[:, None])
    return _g[seed]
def pn(x, y, z, per, seed=0):
    """Gradientenrauschen, periodisch in (px,py,pz) → nahtlose Schleifen."""
    pm, gr = tab(seed); x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)); return _pn(x.ravel(), y.ravel(), z.ravel(), int(round(per[0])), int(round(per[1])), int(round(per[2])), pm, gr).reshape(x.shape)
def fbm(x, y, z, per, oct=4, seed=0, ridge=False):
    a, s, o = .5, 1, 0
    for i in range(oct): n = pn(x * s, y * s, z * s, [p * s for p in per], seed + i); o = o + a * ((1 - 2 * np.abs(n)) if ridge else n); a *= .5; s *= 2
    return o
def grid(W, H_=None, ext=1.0):
    H_ = H_ or W; x = (np.arange(W) + .5) / H_ * 2 - W / H_; y = 1 - (np.arange(H_) + .5) / H_ * 2; X, Y = np.meshgrid(x * ext, y * ext); return X, Y
def ramp(v, stops):   # stops [(wert, farbe[, faktor])]
    xs = [s[0] for s in stops]; cs = np.array([H(s[1]) * (s[2] if len(s) > 2 else 1) for s in stops]); return np.stack([np.interp(v, xs, cs[:, i]) for i in range(3)], -1)
def dot(X, Y, x, y, r, p=2.0): return np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / (r * r)) ** (p / 2))
def glint(X, Y, x, y, r, rot=0):   # vierstrahliger Stern
    dx, dy = X - x, Y - y; c, s = math.cos(rot), math.sin(rot); a, b = np.abs(dx * c + dy * s) / r, np.abs(-dx * s + dy * c) / r
    return np.exp(-(a * 1.2 + b * 14)) + np.exp(-(b * 1.2 + a * 14)) + .9 * np.exp(-(a * a + b * b) * 40)
def add_glints(im, X, Y, t, pts, col='#ffffff', k=1.4):   # pts [(x,y,r,phase)]
    for x, y, r, p in pts:
        a = max(0, sin(t + p)) ** 3
        if a > .01: im += (glint(X, Y, x, y, r * (.6 + .4 * a), .3 * a) * a * k)[..., None] * H(col)
    return im
def parts(X, Y, t, n, seed=1, vel=(0, 1), size=(.008, .02), col=('#ffffff',), wob=.05, area=((-1.1, 1.1), (-1.2, 1.2)), k=1.0, p=2, tw=0):
    """Fliegende Leuchtpunkte mit nahtlosem Umlauf."""
    r = np.random.default_rng(seed); o = np.zeros((*X.shape, 3)); (x0, x1), (y0, y1) = area
    for i in range(n):
        s = r.uniform(*size); px, py, ph, m = r.uniform(x0, x1), r.random(), r.random(), int(r.integers(1, 3)); c = H(col[int(r.integers(len(col)))]); u = (py + t * m * (1 if vel[1] >= 0 else -1)) % 1 if vel[1] else py
        y = y0 + (y1 - y0) * u; x = px + wob * sin(u * 2 + ph) + vel[0] * u; f = min(1, 8 * u, 8 * (1 - u)) if vel[1] else 1
        if tw: f *= .5 + .5 * sin(t * tw + ph)
        a = int((s * 5) * X.shape[0] / 2) + 2; cx = int((x - X[0, 0]) / (X[0, 1] - X[0, 0])); cy = int((Y[0, 0] - y) / (Y[0, 0] - Y[1, 0])); sl = (slice(max(0, cy - a), max(0, cy + a)), slice(max(0, cx - a), max(0, cx + a)))
        if o[sl].size: o[sl] += (dot(X[sl], Y[sl], x, y, s, p) * f * k)[..., None] * c
    return o
def bloom(im, thr=1.0, k=.5, sig=(3, 8, 18), src=None):
    b = np.clip((im if src is None else src) - thr, 0, 12); o = 0
    for s, w in zip(sig, (1, .8, .6)): o = o + w * np.stack([gf(b[..., i], s) for i in range(3)], -1)
    return o * k
def back(N, t, c1, c2, style='rad', c3='#ffffff', seed=1, cy=.15, amt=1.0):
    X, Y = grid(N); r = np.hypot(X, Y - cy); im = H(c1) + (H(c2) - H(c1)) * smooth(0, 1.35, r)[..., None]; a = np.arctan2(X, Y - cy) / tau
    for st in style.split('+'):
        if st == 'rays': im = im + (H(c3) - im) * (.16 * amt * smooth(-.15, .15, np.sin((a * 12 + t) * tau)) * smooth(.1, .6, r))[..., None]
        if st == 'stars':
            q = np.random.default_rng(seed)
            for i in range(46): x, y, s, p = q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(.006, .015), q.random(); im = im + (dot(X, Y, x, y, s) * (.35 + .65 * (.5 + .5 * sin(t + p))) * amt)[..., None] * H(c3)
        if st == 'nebula': n = fbm(X * 1.3 + 4, Y * 1.3 + 4, t * 2, (64, 64, 2), 5, seed); m = fbm(X * 1.1 + 9, Y * 1.1 + 3, t * 2 + .5, (64, 64, 2), 4, seed + 7); im = im + smooth(-.05, .55, n)[..., None] * H(c3) * .8 * amt + smooth(0, .6, m)[..., None] * H(c1) * .7 * amt
        if st == 'bokeh':
            q = np.random.default_rng(seed)
            for i in range(11): x, y, s, p = q.uniform(-1, 1), q.random(), q.uniform(.05, .17), q.random(); yy = -1.2 + 2.4 * ((y + t) % 1); d = np.hypot(X - x, Y - yy); im = im + ((1 - smooth(s * .82, s, d)) * (.1 + .08 * smooth(s * .5, s, d)) * amt * min(1, 6 * ((y + t) % 1), 6 * (1 - (y + t) % 1)))[..., None] * H(c3)
        if st == 'grid':
            for v in (X * 5, (Y + t * .4) * 5): im = im + (np.exp(-(((v % 1) - .5) / .035) ** 2) * .35 * amt * smooth(1.3, .2, r))[..., None] * H(c3)
        if st == 'half': g = 15; u = (X + Y) * g / 2; v = (X - Y) * g / 2; d = np.hypot(u % 1 - .5, v % 1 - .5); im = im + (H(c3) - im) * ((1 - smooth(-.06, .06, d - .42 * smooth(.35, -1.1, Y + .12 * sin(t)))) * .28 * amt)[..., None]
        if st == 'rings': im = im + (np.exp(-((((r * 3 - t) % 1) - .5) / .1) ** 2) * .25 * amt * smooth(.2, .9, r))[..., None] * H(c3)
        if st == 'waves':
            for i in range(4): im = im * (1 - (.12 * smooth(-.01, .01, -.25 - i * .22 + .05 * np.sin(X * 5 + tau * (t + i * .3)) - Y))[..., None])
        if st == 'smoke': w = .5 - .5 * cos(t); f_ = lambda p: fbm(X * 1.6 + 5, Y * 1.6 + 8 - 2 * p, t * 2, (64, 64, 2), 5, seed); n = (f_(t % 1 - .5) * w + f_((t + .5) % 1 - .5) * (1 - w)) / math.sqrt(w * w + (1 - w) ** 2); im = im + smooth(.0, .6, n)[..., None] * H(c3) * .55 * amt
        if st == 'rain': n = np.random.default_rng(seed); 
        if st == 'glowc': im = im + (np.exp(-r * r * 3.2) * .9 * amt)[..., None] * H(c3)
    return im
def fire(X, Y, t, scale=3.0, speed=3, seed=0, ts=2):
    """Flammendichte 0..1+ (Y=0 Fuß, nach oben); nahtlos."""
    P = 64; wx = X * scale + .55 * pn(X * scale * .8 + 20, Y * scale * .7 - t * speed * 1 + 20, t * ts, (P, speed * 8 if speed else P, ts), seed + 3)
    return fbm(wx + 20, Y * scale * .75 - t * speed * 2 + 40, t * ts, (P, speed * 2, ts), 4, seed)
FIRE = [(0, '#000000', 0), (.18, '#7a0c00', .5), (.42, '#ff3a00', 1.1), (.68, '#ff9a10', 1.8), (.9, '#ffe27a', 2.6), (1.2, '#fffbe8', 3.4)]
BLUE = [(0, '#000000', 0), (.2, '#0b1f9c', .6), (.45, '#1f7dff', 1.3), (.72, '#5fe0ff', 2.0), (1, '#eaffff', 3.2)]
VIOL = [(0, '#000000', 0), (.2, '#3a0a8a', .7), (.45, '#a030ff', 1.4), (.72, '#ff6ae0', 2.0), (1, '#fff0ff', 3.2)]
GREEN = [(0, '#000000', 0), (.2, '#06501a', .7), (.45, '#1fe05a', 1.3), (.72, '#b8ff5a', 2.0), (1, '#fbffe0', 3.0)]
def bolt(p, q, rng, rough=.22, n=6):
    P = [np.array(p, float), np.array(q, float)]
    for i in range(n):
        o = [P[0]]
        for a, b in zip(P, P[1:]): d = b - a; m = (a + b) / 2 + np.array([-d[1], d[0]]) * rng.normal(0, rough); o += [m, b]
        P = o
    return np.array(P)
def draw_line(X, Y, P, w, soft=1.6):   # Abstand zur Linie → Leuchten
    d = np.full(X.shape, 9.0)
    for a, b in zip(P, P[1:]):
        ba = b - a; h = np.clip(((X - a[0]) * ba[0] + (Y - a[1]) * ba[1]) / (ba @ ba + 1e-9), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - h * ba[0], Y - a[1] - h * ba[1]))
    return np.exp(-(d / w) ** soft)
def tone(x, sat=1.06):
    x = np.clip(x, 0, 50); l = x.mean(-1, keepdims=True); x = np.clip(l + (x - l) * sat, 0, None); k = .72; y = np.where(x < k, x, k + (1 - k) * (1 - np.exp(-(x - k) / (1 - k)))); m = np.clip(x.max(-1, keepdims=True) - 1.6, 0, 6) / 6; y = y + (1 - y) * m * .6
    return np.where(y <= .0031308, y * 12.92, 1.055 * np.clip(y, 1e-6, None) ** (1 / 2.4) - .055)
