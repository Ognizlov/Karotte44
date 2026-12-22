"""Geheimes Profilbild (Easter Egg, Lobbycode 1111): Foto einer Silhouette vor Lichtstreifen, das Licht wird lebendig.
   python geheim.py FOTO ZIELORDNER [--bild 0.3]     Das Foto liegt absichtlich nicht im Repo.
   Die Person bleibt, wie sie ist. Bewegt wird nur das Licht: Die Streifen laufen alle auf einen Fluchtpunkt zu, also wird der Hintergrund
   in Strahl-Koordinaten (Winkel, Höhe) zerlegt, hinter der Person aufgefüllt und von dort animiert."""
import sys, os, subprocess, numpy as np
from PIL import Image
from scipy import ndimage as nd
import fx
tau = 2 * np.pi; ID = 'g-neon'; N = 640; FR = 72; MS = 60
XV, YV = 1350., 8000.; CX, CY, R0 = 645., 548., 432.   # Fluchtpunkt der Streifen, Bildausschnitt
sn = lambda x: np.sin(tau * x)
def sm(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def laden(pfad):
    im = np.asarray(Image.open(pfad).convert('RGB'), np.float32) / 255; H, W = im.shape[:2]; L = im @ np.array([.25, .6, .15], np.float32)
    lb, n = nd.label(L < .16); s = nd.sum(np.ones_like(L), lb, range(1, n + 1)); m = nd.binary_fill_holes(lb == np.argmax(s) + 1)
    lin = im ** 2.2; T0, T1, NT = (-140 - XV) / YV, (W + 330 - XV) / (YV - H), 2600; th = np.linspace(T0, T1, NT); ys = np.arange(0, H, 2.)
    tx = np.zeros((len(ys), NT, 3), np.float32); ok = np.zeros((len(ys), NT), np.float32); weit = nd.binary_dilation(m, iterations=7).astype(np.float32)
    for j, y in enumerate(ys):
        x = XV + th * (YV - y); c = np.stack([np.full(NT, y), x]); 
        for k in range(3): tx[j, :, k] = nd.map_coordinates(lin[..., k], c, order=1, mode='nearest')
        ok[j] = (nd.map_coordinates(weit, c, order=1, mode='nearest') < .01) & (x > 1) & (x < W - 2)
    # Lücken (hinter der Person, außerhalb des Fotos) entlang des Strahls auffüllen
    g = lambda a, s: nd.gaussian_filter1d(a, s, axis=0, mode='nearest', truncate=6)
    fill = np.zeros_like(tx); w = np.zeros_like(ok)
    for s, k in ((8, 1), (30, 1e-3), (110, 1e-6), (320, 1e-9)): fill += k * g(tx * ok[..., None], s); w += k * g(ok, s)
    leer = w < 1e-13; fill /= np.maximum(w, 1e-13)[..., None]; idx = np.arange(NT); gut = ~leer.any(0)
    if not gut.all(): q = np.abs(idx[:, None] - idx[gut][None]).argmin(1); fill = fill[:, idx[gut][q]]
    a = nd.gaussian_filter(ok, 2) ** 3 * ok; tx = tx * a[..., None] + fill * (1 - a[..., None])
    grob = nd.gaussian_filter1d(tx, 26, axis=1); return dict(lin=lin, m=nd.gaussian_filter(m.astype(np.float32), .9), hart=m, grob=grob, fein=tx - grob, T0=T0, T1=T1, NT=NT)
def probe(a, y, x): return np.stack([nd.map_coordinates(a[..., k], [y, x], order=1, mode='nearest') for k in range(3)], -1) if a.ndim == 3 else nd.map_coordinates(a, [y, x], order=1, mode='nearest')
_q = np.random.default_rng(11); KOM = [(_q.uniform(.04, .96), int(_q.integers(1, 3)), _q.random(), _q.uniform(.0011, .0026), _q.uniform(.5, 1.0), i % 4) for i in range(22)]; STB = [(_q.uniform(-1.1, 1.1), _q.random(), 1 + int(_q.integers(0, 2)), _q.uniform(.003, .010), _q.uniform(.4, 1), _q.random()) for _ in range(54)]
def bild(D, t):
    i = (np.arange(N) + .5) / N * 2 - 1; X, Y = np.meshgrid(i, i); r = np.hypot(X, Y); W = D['lin'].shape[1]
    st = .60; d = t - st; aus = sm(st - .085, st - .035, t) * (1 - sm(st, st + .004, t)); aus *= 1 - .55 * (np.sin(t * 720) > .55); knall = np.exp(-max(d, 0) / .055) * (d >= 0) * (1 - sm(.3, .38, d)); wir = max(d, 0) / .20   # Licht geht aus → Schlag
    zo = 1 - .012 * sn(t) - .035 * knall; px = CX + X * R0 * zo; py = CY + Y * R0 * zo
    # --- Hintergrund in Strahl-Koordinaten ---
    bx, by = px + 7 * sn(t), py; th = (bx - XV) / (YV - by); u = (th - (-XV / YV)) / ((W - XV) / YV + XV / YV)   # u: 0 links … 1 rechts
    hx, hy = 640., 470.; hr = np.hypot(px - hx, py - hy) / R0
    sch = .0032 * sn(t + u * 1.2 + by / 2600) + .0016 * sn(2 * t - u * 2.6 + by / 1500) + .0055 * np.exp(-((hr - wir * 1.7) / .16) ** 2) * (0 < wir < 1) * (1 - wir) * np.sign(px - hx)
    xi = (th + sch - D['T0']) / (D['T1'] - D['T0']) * (D['NT'] - 1); yi = by / 2
    ca = 5 * knall; gr = np.stack([probe(D['grob'][..., k], yi, xi + s) for k, s in ((0, ca * 3), (1, 0), (2, -ca * 3))], -1); fe = np.stack([probe(D['fein'][..., k], yi, xi + s) for k, s in ((0, ca * 3), (1, 0), (2, -ca * 3))], -1)
    ph = .5 + .5 * sn(u * 6.3 + .13 * sn(u * 23)); we = .5 + .5 * np.cos(tau * (u * 1.35 - t)); w2 = .5 + .5 * np.cos(tau * (u * 2.2 + t + .3))
    gain = .16 + 1.05 * we ** 2.4 + .40 * w2 ** 4; gr = gr ** 1.35 * 1.25; c = np.maximum(gr * gain[..., None] + fe * (.7 + 1.9 * (.5 + .5 * sn(2 * t + ph * 1.7)) ** 2 * (.4 + we))[..., None], 0)
    vio = (.5 + .5 * np.cos(tau * (u * 1.1 + t + .25 - by / 5200))) ** 3; tuerk = (.5 + .5 * np.cos(tau * (u * 1.6 - t - .3))) ** 4   # Farbwellen
    lum = c @ np.array([.2, .5, .3]); c = c * (1 - .72 * vio[..., None]) + (lum * vio)[..., None] * np.array([1.15, .10, 1.95]) * .95; c = c * (1 - .45 * tuerk[..., None]) + (lum * tuerk)[..., None] * np.array([.02, 1.25, 1.25]) * .5
    for ku, v, p0, b, s, f in KOM:   # Lichtpulse, die an den Strahlen hochschießen
        q = ((1.18 - (t * v + p0) % 1 * 1.75) * 2 * R0 + CY - R0); tr = (py - q) / (R0 * 1.1); k = np.exp(-(((th - (-XV / YV)) / ((W - XV) / YV + XV / YV) - ku) * .157 / b) ** 2) * np.where(tr > 0, np.exp(-np.maximum(tr, 0) * 3.4), np.exp(-(tr / .035) ** 2)); k = k ** (1 + 1.2 * np.clip(tr, 0, 1)); c = c + (k * s * (1.25 + 1.6 * np.exp(-(tr / .05) ** 2)))[..., None] * np.array([(.45, .85, 1.3), (.95, .5, 1.5), (.35, 1.25, 1.2), (1.1, 1.15, 1.35)][f])
    c = c + (np.exp(-(hr / .62) ** 2) * (.10 + .06 * sn(2 * t) + 1.5 * knall))[..., None] * np.array([.35, .8, 1.25])
    c = c * (1 - .955 * aus) * (1 + 1.1 * knall)
    if 0 < wir < 1: c = c + (np.exp(-((hr - wir * 2.0) / .055) ** 2) * (1 - wir) ** 1.3 * 2.2 + np.exp(-((hr - wir * 2.0) / .2) ** 2) * (1 - wir) ** 1.5 * .5)[..., None] * np.array([.55, 1.0, 1.5])
    # --- Person: unverändert, nur das Licht der Streifen legt sich als Kante um sie ---
    sx, sy = px - 3 * sn(t), py; M = probe(D['m'], sy, sx); pe = probe(D['lin'], sy, sx) * 1.2 + np.array([.0004, .0007, .0018])
    M3 = M[..., None]; li = np.stack([fx.gf((c * (1 - M3))[..., k], N * .035) for k in range(3)], -1) + .5 * np.stack([fx.gf((c * (1 - M3))[..., k], N * .10) for k in range(3)], -1)
    di = probe(D['dist'], sy, sx) * N / (2 * R0); ka = np.exp(-di / 2.6) * 1.35 + np.exp(-di / 11.) * .28
    im = c * (1 - M3) + (pe + li * ka[..., None]) * M3
    im = im + fx.bloom(im, .8, .55, [z * N / 256 for z in (2.5, 7, 18)])
    for x0, p0, v, s, h, z in STB:   # Lichtstaub davor
        y = 1.15 - (p0 + t * v) % 1 * 2.3; x = x0 + .06 * sn(t + p0) ; k = np.exp(-(np.hypot(X - x, Y - y) / (s * (1 + 2.5 * (z > .85)))) ** 2) * h * (.35 + .65 * max(0, sn(2 * t + z)) ** 2) * (.30 if z > .85 else 1.0) * (1 - .8 * aus) * (1 - M); im = im + k[..., None] * np.array([.75, 1.0, 1.35])
    im = im * (1 - .30 * sm(.74, 1.06, r))[..., None]
    l = im @ np.array([.25, .55, .2]); im = np.maximum(l[..., None] + (im - l[..., None]) * 1.16, 0); im = 1 - np.exp(-im * 1.22); return Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8))
def _f(a): return bild(_D, a)
def _init(p):
    global _D; _D = laden(p); _D['dist'] = nd.distance_transform_edt(_D['hart']).astype(np.float32)
if __name__ == '__main__':
    foto, ziel = sys.argv[1:3]
    if '--bild' in sys.argv: _init(foto); T = [float(x) for x in sys.argv[sys.argv.index('--bild') + 1].split(',')]; S = Image.new('RGB', (400 * len(T), 400)); [S.paste(bild(_D, t).resize((400, 400), Image.LANCZOS), (400 * j, 0)) for j, t in enumerate(T)]; S.save(ziel); sys.exit()
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4, initializer=_init, initargs=(foto,)) as ex: F = list(ex.map(_f, [j / FR for j in range(FR)]))
    os.makedirs(ziel, exist_ok=True); f = f'{ziel}/{ID}'
    k = [x.resize((256, 256), Image.LANCZOS) for x in F]; k[0].save(f + '.webp', save_all=True, append_images=k[1:], duration=MS, loop=0, quality=76, method=5); k[int(FR * .2)].save(f + '-s.webp', quality=86, method=6)
    # große Fassung für die Enthüllung
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{N}x{N}', '-r', f'{1000 / MS:.4f}', '-i', '-', '-vf', 'scale=560:560:flags=lanczos,format=yuv420p10le', '-c:v', 'libsvtav1', '-crf', '34', '-preset', '4', '-svtav1-params', 'keyint=-1:tune=0', '-loop', '0', '-f', 'avif', f + '-gross.avif'], input=b''.join(x.tobytes() for x in F), check=True)
    print([(x, os.path.getsize(f + x) // 1024) for x in ('.webp', '-s.webp', '-gross.avif')])
