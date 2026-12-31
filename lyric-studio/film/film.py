"""Renders a 3D lyric film.  python film.py <song> [--stills t,t,...] [--shot n] [--scale 35] [--samples 24] [--part i/n]

songs/<name>/film.py holds START, END, KICKS, FIX and SHOTS = [(from, builder), ...] in seconds of the song.
Words and their times come from work/<name>/timeline.json, so the lyrics stay out of the code.
"""
import argparse, importlib.util, json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import kit

class Shot:
    def __init__(self, song, lines, a, b): self.song, self.lines, self.a, self.b = song, lines, a, b; self.len = b - a; self.kicks = [k - a for k in song.KICKS if a - 1 < k < b + 1]
    def s(self, line, *ks): return ' '.join(self.lines[line][k]['w'] for k in ks)
    def w(self, line, k): return self.lines[line][k]['start'] - self.a - 0.05
    def kick(self, t, d=9.0): return kit.pulse(t, self.kicks, d)

def main():
    p = argparse.ArgumentParser(); p.add_argument('song'); p.add_argument('--stills'); p.add_argument('--shot', type=int); p.add_argument('--scale', type=int, default=100); p.add_argument('--samples', type=int, default=32); p.add_argument('--out'); p.add_argument('--step', type=int, default=1); a = p.parse_args()
    spec = importlib.util.spec_from_file_location('song', kit.ROOT / 'songs' / a.song / 'film.py'); song = importlib.util.module_from_spec(spec); spec.loader.exec_module(song)
    lines = json.loads((kit.ROOT / 'work' / a.song / 'timeline.json').read_text())['lines']
    for l, w, t in song.FIX: lines[l][w]['start'] = t
    total = round((song.END - song.START) * kit.FPS); cuts = [round((s[0] - song.START) * kit.FPS) for s in song.SHOTS] + [total]
    want = sorted({min(total - 1, max(0, round((float(t) - song.START) * kit.FPS))) for t in a.stills.split(',')}) if a.stills else range(0, total, a.step)
    out = Path(a.out) if a.out else kit.ROOT / 'work' / a.song / 'film'; out.mkdir(parents=True, exist_ok=True)
    for i, (start, fn) in enumerate(song.SHOTS):
        n0, n1 = cuts[i], cuts[i + 1]; todo = [f for f in want if n0 <= f < n1 and (a.shot is None or a.shot == i) and (a.stills or not (out / f'{f:05d}.png').exists())]
        if not todo: continue
        t0 = time.time(); kit.M.clear(); kit._mesh_anim.clear(); kit.reset(a.samples, a.scale); c = Shot(song, lines, song.START + n0 / kit.FPS, song.START + n1 / kit.FPS)
        anim = fn(c); kit.bake(anim, 0.0, n1 - n0, getattr(c, 'extra', ())); print(f'shot {i} {fn.__name__} built {time.time() - t0:.1f}s', flush=True)
        for f in todo: t1 = time.time(); kit.render(out / f'{f:05d}.png', f - n0); print(f'{f} {time.time() - t1:.1f}s', flush=True)

main()
