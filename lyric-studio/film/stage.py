"""Shared set-up of the 3D films: rows of words, lights, walls."""
from kit import *
from things import *
from things2 import *

REDL, GREEN, GOLDL = (1, .012, .004), (.03, 1, .14), (1, .40, .045)

def rows(c, L):
    """Puts up words: (line, words, size, place, widest, colour, side metal, brightness). Returns run(t). A place with four numbers stands on the floor."""
    W_ = []
    for li, ks, size, loc, fit, *r in L: r = list(r) + [None] * 3; W_.append((sign(c.s(li, *ks), size, loc, r[0] or (1, .80, .55), r[1] or 'gold', depth=.18, fit=fit, k=r[2] or (.95 if r[0] is GOLDL else .8 if r[0] is REDL else 1.5), stand=len(loc) > 3), c.w(li, ks[0])))
    def run(t, hit=0.0):
        for o, w in W_: lit(o, t - w, hit)
    run.signs = [o for o, _ in W_]; return run

def lights(warm=420, cold=320, top=140, at=(0, 0, 0), d=1.0):
    area((-4.5 * d, -3 * d, 3.5 * d), at, 1.0, warm, WARM, 7); area((4.5 * d, -2.5 * d, 0.5), at, .7, cold, COLD, 7); area((0, -7 * d, 5 * d), at, 4, top, (1, .95, .88))

def back_wall(y=1.0, col='#1c1c1f', b=.35, s=7): return plane(40, 40, mat('w', col, 0, .62, rough_var=.1, bump=b, bump_scale=s, bump_detail=10), (0, y, 0), (rad(90), 0, 0))

def arrive(cam, c, t, a, b, at0=(0, 0, 0), at1=(0, 0, 0), focus=(0, -.1, 0), lens=50, d=.8, kick=2.2, roll=0.0):
    """The usual camera move: quickly from a to b, then a slow drift, with a small push on every kick."""
    k = out(t / d); g = .05 * max(0, t - d); cam_to(cam, tuple(mix(p, q, k) + g * (q - p) * .25 for p, q in zip(a, b)), tuple(mix(p, q, k) for p, q in zip(at0, at1)), focus, lens=lens + kick * c.kick(t), roll=roll * (1 - k))

def drop(t, t0, h=8.0, d=.22, b=.10):
    """Height of a thing that falls and lands at t0 with a short bounce."""
    l = t - t0; return h * (1 - inn(prog(t, t0 - d, d), 2)) + (b * abs(math.sin(l * 20)) * math.exp(-10 * l) if l > 0 else 0)
