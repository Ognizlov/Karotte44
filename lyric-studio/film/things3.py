"""Even more objects for the 3D films: people in hoods, football, net, train, lamps, soles, socks."""
from kit import *
from things import *
from things2 import *

def hooded(cloth, dark, gold=None, seed=1, link=None):
    """Head and shoulders of somebody in a hood, face in the dark, facing -y."""
    root = empty(); h = empty((0, 0, 0), root); A = np.linspace(0, TAU, 72, endpoint=False); P = []
    for q in np.concatenate([np.linspace(.72, .80, 4), np.linspace(.84, math.pi - .001, 40)]): # angle away from -y
        r = 1 + .05 * (q < .76); P.append([(.44 * r * math.sin(q) * math.cos(a) * (1 - .10 * max(0, -math.sin(a))), -.52 * math.cos(q) - .02, .56 * r * math.sin(q) * math.sin(a) + .10 * max(0, math.sin(a)) * math.sin(q) + .012 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, q * 3 + seed)))) for a in A])
    obj(surface(P, cloth, closed_v=True), parent=h); rim = P[0]; obj(tube(rim, .042, cloth, True, 14), parent=h); ball(.36, dark, (0, .02, -.02), 40, h, (.95, 1, 1.25))
    def body(bm):
        for p, s in (((0, .08, -.55), (.56, .50, .36)), ((.34, .10, -.78), (.52, .44, .30)), ((-.34, .10, -.78), (.52, .44, .30)), ((0, .34, -.62), (.50, .34, .40)), ((0, .10, -1.15), (.92, .46, .52)), ((.62, .10, -1.10), (.46, .42, .40)), ((-.62, .10, -1.10), (.46, .42, .40)), ((0, .08, -1.9), (.98, .48, .95)), ((.86, .08, -1.7), (.28, .34, .75)), ((-.86, .08, -1.7), (.28, .34, .75)), ((0, .08, -2.9), (.95, .46, 1.1)), ((.90, .05, -2.7), (.26, .32, .8)), ((-.90, .05, -2.7), (.26, .32, .8))):
            g = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1); bmesh.ops.transform(bm, matrix=Matrix.Translation(p) @ Matrix.Diagonal((*s, 1)), verts=g['verts'])
    o = obj(bm_mesh(body, cloth, 'body')); obj(melt(o, .045, 10, cloth), parent=root)
    for q in (-1, 1): obj(tube([(q * .17, -.44, -.50), (q * .19, -.50, -.66), (q * .18, -.50, -.90), (q * .20, -.47, -1.16)], .016, M['steel'], n=8), parent=root); cyl(.026, .10, gold or M['steel'], (q * .20, -.47, -1.20), n=12, parent=root)
    if gold:
        a = np.linspace(.18, math.pi - .18, 90); chain([(-.62 * math.cos(x), -.24 - .34 * math.sin(x), -.72 - .66 * math.sin(x)) for x in a], gold, .075, (0, -1, .35), root, me=link)
    return root, h

def football(white, black, R=.5):
    """A classic ball of 12 black and 20 light patches with seams."""
    g = (1 + 5 ** .5) / 2; V = [Vector(v).normalized() for v in [(0, a, b * g) for a in (1, -1) for b in (1, -1)] + [(a, b * g, 0) for a in (1, -1) for b in (1, -1)] + [(b * g, 0, a) for a in (1, -1) for b in (1, -1)]]
    def f(bm): bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    me = bm_mesh(f, white, 'football', 180); me.materials.append(black); import itertools
    d0 = min((a - b).length for a, b in itertools.combinations(V, 2)); F = [(a + b + c).normalized() for a, b, c in itertools.combinations(V, 3) if max((a - b).length, (b - c).length, (a - c).length) < d0 * 1.1]
    C = np.array([tuple(v) for v in V] + [tuple(v) for v in F]); W_ = np.array([.985] * 12 + [1.0] * 20); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); s = co @ C.T; s[:, :12] += .008; o = np.sort(s, 1); gap = o[:, -1] - o[:, -2]; r = R * (1 - .035 * np.exp(-(gap / .012) ** 2)); me.vertices.foreach_set('co', (co * r[:, None]).ravel())
    pc = np.array([tuple(p.center) for p in me.polygons]); pc /= np.linalg.norm(pc, axis=1)[:, None]; s = pc @ C.T; s[:, :12] += .008; me.polygons.foreach_set('material_index', (s.argmax(1) < 12).astype(np.int32)); me.update(); return smooth(me, 180)

def net(w, h, m, nx=22, nz=14, r=.011):
    """A goal net in the x-z plane. Returns (object, bulge(points, x, z, depth, width)) for moving()."""
    V, F = [], []; L = [[(x, 0, z) for z in np.linspace(0, h, 40)] for x in np.linspace(-w / 2, w / 2, nx)] + [[(x, 0, z) for x in np.linspace(-w / 2, w / 2, 60)] for z in np.linspace(0, h, nz)]
    for l in L:
        b = len(V)
        for p in l:
            d = (0, 1) if l[0][0] != l[1][0] else (1, 0)
            for k in range(4): a = TAU * k / 4; V.append((p[0] + (r * math.cos(a) if d == (1, 0) else 0), p[1] + r * math.sin(a), p[2] + (r * math.cos(a) if d == (0, 1) else 0)))
        for i in range(len(l) - 1):
            for k in range(4): F.append((b + i * 4 + k, b + i * 4 + (k + 1) % 4, b + i * 4 + 4 + (k + 1) % 4, b + i * 4 + 4 + k))
    o = obj(mesh(V, F, m, 'net', 180)); P = np.array(V)
    def at(x, z, depth, s=.5, wave=0.0): e = np.minimum(1, np.minimum((w / 2 - np.abs(P[:, 0])) / .4, np.minimum(P[:, 2], h - P[:, 2]) / .4)); q = P.copy(); d = np.hypot(P[:, 0] - x, P[:, 2] - z); q[:, 1] += e * (depth * np.exp(-(d / s) ** 2) + wave * np.sin(d * 7)); return q
    return o, at

def lamp_shade(m, inner, R=1.1):
    """A factory lamp hanging from above, open at the bottom."""
    root = empty(); P = [(.16, .62), (.17, .46), (.30, .40), (.62, .26), (.90, .06), (1.0, -.10), (1.03, -.11)]; obj(lathe([(x * R, z * R) for x, z in P], m, 96, angle=50), parent=root); obj(lathe([(x * R * .97, z * R - .015) for x, z in P[1:]][::-1], inner, 96, angle=50), parent=root); cyl(.17 * R, .2, m, (0, 0, .66 * R), bev=.02, parent=root); return root
