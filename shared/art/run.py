# Aufruf: python run.py <modul,…> <all|ids> [--still] [--n 36] [--out DIR]   (rendert Bilder und packt animierte WebP)
import sys, os, time, importlib, argparse, numpy as np
from PIL import Image
from scipy.ndimage import zoom
import kit, fx
from kit import *
REG = {}
def item(kind, id, n=36, res=256, samples=40, **k):
    def d(fn): REG[f'{kind}:{id}'] = dict(kind=kind, id=id, fn=fn, n=n, res=res, samples=samples, **k); return fn
    return d
def shot(path):
    kit.SC.render.filepath = path; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(path, check_existing=False); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(path); return a.reshape(h, w, 4)[::-1].astype(np.float64)
BW, BH = 960, 540
def render_bg(it, ts, tag):   # Hintergrund 16:9: optional Blender-Ebene (scale), dazu bg(X,Y,t) und post(o,X,Y,t)
    k = it; H = k['res'] if k['res'] != 256 else BH; W = round(H * 16 / 9 / 2) * 2; np.random.seed(5); random.seed(5); has = False; X, Y = fx.grid(W, H); q = k.get('scale', .75)
    if k['fn'].__code__.co_argcount == 0:
        co = reset(round(H * q), k['samples'], ext=1, cam=k.get('cam', (0, 0)), dist=k.get('dist', 7)); kit.SC.render.resolution_x = round(W * q); co.data.sensor_fit = 'VERTICAL'; co.data.sensor_height = 36; kit.CAM = co; k['fn'](); has = True
        if not kit.SC.world: studio(**(k.get('light') or {}))
        s_ = kit.SC; rend = lambda: (lambda a: np.stack([zoom(a[..., i], (H / a.shape[0], W / a.shape[1]), order=1, grid_mode=True, mode='nearest') for i in range(4)], -1) if a.shape[0] != H else a)(shot(f'{kit.TMP}/{tag}.exr')); D = [o for o in s_.objects if o.get('dyn')]; base = None
        if k.get('static'):   # unbewegtes einmal in voller Güte, Bewegtes pro Bild davor (Unbewegtes verdeckt weiter)
            hr = {o: o.hide_render for o in D}; s_.cycles.samples = k.get('ss', 48) if k['samples'] > 10 else k['samples'] * 2; s_.render.resolution_x, s_.render.resolution_y = W, H
            for o in D: o.hide_render = True
            base = rend(); s_.cycles.samples = k['samples']; s_.render.resolution_x, s_.render.resolution_y = round(W * q), round(H * q)
            for o in D: o.hide_render = hr[o]
            for o in s_.objects:
                if not o.get('dyn') and o.type in ('MESH', 'CURVE', 'CURVES', 'FONT'): o.is_holdout = True
    for t in ts:
        if has:
            for f in kit.ANIM: f(t)
            if base is not None: a = base.copy(); (lambda d: a.__setitem__(slice(None), d + a * (1 - d[..., 3:])))(rend() if D else np.zeros(4))
            else: a = rend()
            c, al = a[..., :3] * k.get('exp', 1), a[..., 3:]; b = k['bg'](X, Y, t) if k.get('bg') else np.zeros_like(c)
            g = k.get('glow', .35); o = dict(c=c, a=al, b=b, add=fx.bloom(c, k.get('thr', 1.05), g, [z * H / 256 for z in (3, 8, 18)]) if g else 0 * c)
            if k.get('post'): k['post'](o, X, Y, t)
            im = o['c'] + o['b'] * (1 - o['a']) + o['add']
        else: im = k['fn'](X, Y, t)
        v = 1 - k.get('vig', .25) * smooth(.8, 2.1, np.hypot(X, Y * 1.1))[..., None]; yield Image.fromarray((np.clip(fx.tone(im * v) + np.random.default_rng(1).uniform(-.5, .5, im.shape) / 255, 0, 1) * 255 + .5).astype(np.uint8))
def save_bg(it, a, f, tag):   # AVIF-Schleife (groß und klein) und WebP-Standbild
    import subprocess; n = a.n or it['n']; W = None; P = None
    for j, im in enumerate(render_bg(it, [j / n for j in range(n)], tag)):
        if j == int(n * it.get('still', .12)): im.save(f + '-s.webp', quality=82, method=6)
        if P is None: fps = 1000 / it.get('ms', 66); P = [subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{im.width}x{im.height}', '-r', f'{fps:.4f}', '-i', '-', '-vf', v + 'format=yuv420p10le', '-c:v', 'libsvtav1', '-crf', str(q + it.get('crf', 0)), '-preset', '4', '-svtav1-params', 'keyint=-1:tune=0', '-loop', '0', '-f', 'avif', g], stdin=subprocess.PIPE) for v, q, g in (('', 38, f + '.avif'), ('scale=320:180:flags=lanczos,', 40, f + '-m.avif'))]
        for p in P: p.stdin.write(im.tobytes())
    for p in P: p.stdin.close(); assert p.wait() == 0
def bg(id, n=60, **k):
    def d(fn): REG['bg:' + id] = dict(kind='bg', id=id, fn=fn, n=n, res=256, samples=k.pop('samples', 16), **k); return fn
    return d
def render(it, ts, tag):
    k = it; N = k['res']; frame = k['kind'] == 'frame'; ext = k.get('ext', 1.6 if frame else 1.0); reset(N, k['samples'], ext=ext, ortho=frame, cam=k.get('cam', (0, 0))); np.random.seed(5); random.seed(5)
    r = k['fn'](); post = r if callable(r) else (k.get('post')); st = k.get('light', {}); 
    if st is not None and not kit.SC.world: studio(**st)
    has = any(o.type in ('MESH', 'CURVE', 'CURVES', 'FONT') for o in kit.SC.objects); out = []
    if frame:   # Profilbild als Loch, damit Teile dahinter verschwinden
        d = cyl((0, 0, 0), k.get('hole', .985), .02, 'black', (90, 0, 0), bev=0, seg=128); d.is_holdout = True
    X, Y = fx.grid(N, ext=ext)
    for t in ts:
        for f in kit.ANIM: f(t)
        a = shot(f'{kit.TMP}/{tag}.exr') if has and not k.get('flat') else np.zeros((N, N, 4)); c, al = a[..., :3], a[..., 3:]; e = k.get('exp', 1.0); c = c * e
        bl = fx.bloom(c, k.get('thr', 1.05), k.get('glow', .35), [q * N / 256 for q in (3, 8, 18)]) if k.get('glow', .35) else 0
        if frame:
            o = dict(c=c, a=al, add=np.zeros_like(c) + bl); 
            if post: post(o, X, Y, t)
            R = np.hypot(X, Y); ad = o['add'] * (smooth(ext * .995, ext * .86, np.maximum(abs(X), abs(Y))) * (smooth(.93, 1.0, R) if k.get('mask', 1) else 1))[..., None]; m = np.clip(ad.max(-1, keepdims=True), 0, 1) ** .8; A_ = 1 - (1 - np.clip(o['a'], 0, 1)) * (1 - m); col = (o['c'] + ad) / np.maximum(A_, 1e-4); im = np.concatenate([fx.tone(col), A_], -1)
        else:
            b = k['bg'](N, t) if callable(k.get('bg')) else fx.back(N, t, *k.get('bg', ('#6a5cff', '#1a1040')))
            sh = fx.gf(al[..., 0], 9); b = b * (1 - .35 * sh[..., None] * k.get('shadow', 1)); o = dict(c=c, a=al, b=b, add=np.zeros_like(c) + bl)
            if post: post(o, X, Y, t)
            v = 1 - .28 * smooth(.72, 1.05, np.hypot(X, Y))[..., None]; im = fx.tone((o['c'] + o['b'] * (1 - o['a']) + o['add']) * v)
        out.append(Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)))
    return out
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mods'); p.add_argument('ids'); p.add_argument('--still', action='store_true'); p.add_argument('--n', type=int); p.add_argument('--res', type=int); p.add_argument('--samples', type=int, default=20); p.add_argument('--threads', type=int, default=0); p.add_argument('--t', type=float, default=.12); p.add_argument('--out', default=kit.TMP + '/../out'); p.add_argument('--q', type=int, default=78); p.add_argument('--skip', action='store_true'); a = p.parse_args()
    sys.modules['run'] = sys.modules['__main__']
    for m in a.mods.split(','): importlib.import_module(m)
    ids = list(REG) if a.ids == 'all' else [r for i in a.ids.split(',') for r in REG if r == i or r.split(':')[1] == i or (i.endswith('*') and r.startswith(i[:-1]))]
    for i in ids:
        it = REG[i]; it['res'] = a.res or it['res']; it['samples'] = min(it['samples'], a.samples); kit.THREADS = a.threads; d = f"{a.out}/{it['kind']}"; os.makedirs(d, exist_ok=True); t0 = time.time(); f = f"{d}/{it['id']}"
        if a.skip and os.path.exists(f + ('.png' if a.still else '.avif' if it['kind'] == 'bg' else '.webp')): continue
        try:
            if it['kind'] == 'bg':
                if a.still: next(render_bg(it, [a.t], f'{os.getpid()}')).save(f + '.png')
                else: save_bg(it, a, f, f'{os.getpid()}')
                print(i, f'{time.time() - t0:.1f}s', os.path.getsize(f + ('.png' if a.still else '.avif')) // 1024, 'KB', flush=True); continue
            if a.still: render(it, [a.t], f'{os.getpid()}')[0].save(f + '.png')
            else:
                n = a.n or it['n']; fr = render(it, [j / n for j in range(n)], f'{os.getpid()}'); fr[0].save(f + '.webp', save_all=True, append_images=fr[1:], duration=it.get('ms', 60), loop=0, quality=a.q, method=5, allow_mixed=False, alpha_quality=80); fr[int(n * it.get('still', .12))].save(f + '-s.webp', quality=84, method=6)
            print(i, f'{time.time() - t0:.1f}s', os.path.getsize(f + ('.png' if a.still else '.webp')) // 1024, 'KB', flush=True)
        except Exception as e:
            import traceback; print('FEHLER', i, e, traceback.format_exc()[-900:], flush=True)
