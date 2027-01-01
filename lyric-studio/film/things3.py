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

def pane(name, tint=(1, 1, 1), ior=1.45, k=1.0):
    """Clear glass without refraction: see-through, with clean reflections at the edges. Renders without noise."""
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); t, g, x, f, o = (N.new('ShaderNode' + s) for s in ('BsdfTransparent', 'BsdfGlossy', 'MixShader', 'Fresnel', 'OutputMaterial')); t.inputs[0].default_value = (*tint, 1); g.inputs['Roughness'].default_value = .03; f.inputs[0].default_value = ior
    q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = k; q.use_clamp = True; L.new(f.outputs[0], q.inputs[0]); L.new(q.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m

def snowfall(c, w, d, h, loc=(0, 0, 0), n=260, v=1.1, wind=0.0, r=.02, seed=1, k=.55):
    """Falling flakes in a w x d x h room. Returns run(t)."""
    rnd = random.Random(seed); m = mat('flake', (.8, .85, .95), 0, .9, emit=(.75, .85, 1), power=k); me = [bm_mesh(lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * s), m, 'flake', 180) for s in (.7, 1, 1.45)]; G = [empty(loc) for _ in range(5)]; V = [v * s for s in (.75, .9, 1, 1.15, 1.35)]
    for i in range(n): g = i % 5; obj(rnd.choice(me), (rnd.uniform(-w / 2, w / 2) - wind * rnd.random() * c.len, rnd.uniform(-d / 2, d / 2), rnd.uniform(0, h + V[g] * c.len)), parent=G[g])
    def run(t):
        for i, g in enumerate(G): g.location = (loc[0] + wind * t + .10 * math.sin(t * 1.7 + i * 2), loc[1] + .06 * math.sin(t * 1.3 + i), loc[2] - V[i] * t)
    return run

def snow_mat(): return mat('snow', (.36, .40, .50), 0, .75, bump=.45, bump_scale=26, bump_detail=8, sub=.0, sheen=.3)

def snow_ground(w, d, m, loc=(0, 0, 0), res=.08, amp=.10, seed=3, dents=()):
    nx, ny = int(w / res), int(d / res); P = np.array([[(x, y, amp * noise.noise(Vector((x * .5, y * .5, seed))) + .03 * noise.noise(Vector((x * 2, y * 2, seed)))) for x in np.linspace(-w / 2, w / 2, nx)] for y in np.linspace(-d / 2, d / 2, ny)]); return obj(surface(P, m), loc), P

def foot(X, Y, x, y, a, L=.62):
    """Depth (0..1) of a shoe print at x, y pointing along angle a (0 = +y)."""
    u = (X - x) * math.cos(a) + (Y - y) * math.sin(a); v = -(X - x) * math.sin(a) + (Y - y) * math.cos(a); w = L * (.155 + .035 * np.sin(v / L * 3.6 + .5)); d = np.maximum(np.abs(u) / w, np.abs(v) / (L * .5)); r = np.hypot(np.abs(u) / w, np.maximum(0, np.abs(v) - L * .30) / (L * .20)); return 1 / (1 + np.exp((r - 1) * 11)) * (d < 2)

def fir(needle_, snow, h=3.0, seed=1):
    root = empty(); rnd = random.Random(seed); n = 15; A = np.linspace(0, TAU, n * 8, endpoint=False); cyl(.07 * h / 3, h * .2, M['dark'], (0, 0, h * .08), parent=root); K = 7
    for k in range(K):
        q = k / (K - 1); R, z = h * mix(.34, .07, q), h * mix(.36, 1.0, q); dz = h * mix(.24, .15, q); ph = rnd.uniform(0, 6)
        def skin(u1, lift, s): return [[(s * R * u * (1 + .13 * u * math.cos(n * a + ph)) * math.cos(a), s * R * u * (1 + .13 * u * math.cos(n * a + ph)) * math.sin(a), z - dz * u ** 1.25 - .05 * u * u * math.cos(n * a + ph) + lift * (1 - (u / u1) ** 6)) for u in np.linspace(.02, u1, 12)] for a in A]
        obj(surface(skin(1, 0, 1), needle_, closed_u=True), parent=root); obj(surface(skin(.80, .035 * h / 3, 1.02), snow, closed_u=True), parent=root)
    return root

def street_lamp(h=3.4, power_=160, snow=None):
    """An old lantern on a post; light bulb inside."""
    root = empty(); d = M['dark']; obj(lathe([(.20, 0), (.20, .10), (.12, .16), (.09, .5), (.055, .6), (.045, h - .1), (.10, h - .05), (.14, h)], d, 32), parent=root); gl = mat('lampglass', (.9, .7, .4), 0, .3, emit=(1, .58, .22), power=5); obj(lathe([(.10, h + .02), (.19, h + .46), (0, h + .46)], gl, 6), parent=root)
    for i in range(6): a = TAU * i / 6; obj(tube([(.11 * math.cos(a), .11 * math.sin(a), h), (.205 * math.cos(a), .205 * math.sin(a), h + .47)], .014, d, n=6), parent=root)
    obj(lathe([(.27, h + .46), (.25, h + .50), (.10, h + .64), (.03, h + .70), (0, h + .76)], d, 32), parent=root)
    if snow: obj(lathe([(.26, h + .505), (.24, h + .57), (.11, h + .70), (0, h + .78)], snow, 32, angle=180), parent=root)
    o = point((0, 0, h + .24), power_, (1, .60, .28), .15); o.parent = root; return root

def drum(R, w, body, ink, lit_digit, size=1.3):
    """A counter wheel turning around x with the digits 0..9. Returns (root, sign of lit_digit)."""
    root = empty(); o = obj(lathe([(0, -w / 2), (R - .04, -w / 2), (R, -w / 2 + .03), (R, w / 2 - .03), (R - .04, w / 2), (0, w / 2)], body, 160), rot=(0, rad(90), 0), parent=root); s = None
    for d in range(10):
        e = empty((0, 0, 0), root); e.rotation_euler.x = rad(36 * d); f = None
        if d == lit_digit: s = sign(str(d), size, (0, -R - .03, 0), (1, .62, .26), 'gold', .12, .014, 1.35, parent=e)
        else: word(str(d), size, ink, (0, -R - .03, 0), depth=.10, bev=.012, parent=e)
    return root, s

def sole(rubber, edge, tread, hole=(.02, .62, .23), L=3.0, seed=1):
    """The underside of a trainer in the x-z plane with a worn hole (x, z, radius). Facing -y, toe up."""
    root = empty(); k = L / 2; from scipy.interpolate import PchipInterpolator as Pi
    R_ = Pi([-1, -.96, -.84, -.55, -.12, .3, .58, .82, .95, 1], [0, .095, .158, .168, .145, .185, .202, .165, .090, 0]); L_ = Pi([-1, -.96, -.84, -.55, -.12, .3, .58, .82, .95, 1], [0, .095, .158, .162, .122, .165, .186, .172, .110, 0]); v = -np.cos(np.linspace(0, math.pi, 50)); pts = [(float(R_(a)) * L, a * k) for a in v] + [(-float(L_(a)) * L, a * k) for a in v[::-1][1:-1]]
    rnd = random.Random(seed); hx, hz, hr = hole; H = [(hx + hr * (1 + .10 * math.sin(3 * a + seed) + .05 * math.sin(7 * a + 2 * seed)) * math.cos(a), hz + hr * 1.1 * (1 + .10 * math.sin(3 * a + seed) + .05 * math.sin(7 * a + 2 * seed)) * math.sin(a)) for a in np.linspace(0, TAU, 60, endpoint=False)]
    o = outline(pts, .16, rubber, .03, 4, holes=[H]); o.parent = root; big = outline([(x * 1.07, z * 1.035) for x, z in pts], .30, edge, .05, 4, holes=[[(hx + (x - hx) * 1.25, hz + (z - hz) * 1.25) for x, z in H]]); big.location.y = .20; big.parent = root
    for z in np.arange(-k * .88, k * .9, .165): # wave shaped ribs
        xr, xl = float(R_(z / k)) * L - .09, -float(L_(z / k)) * L + .09; X = np.linspace(xl, xr, 30); seg = []
        for x in list(X) + [None]:
            zz = None if x is None else z + .035 * math.sin(x * 15)
            if x is None or math.hypot(x - hx, (zz - hz) / 1.1) < hr * 1.22 or abs(z / k + .16) < .07:
                if len(seg) > 3: obj(tube(seg, .034, tread, n=8), parent=root)
                seg = []
            else: seg.append((x, -.095, zz))
    obj(tube([(x, -.02, z) for x, z in H], .030, edge, True, 10), parent=root); return root

def sock(wool, band, s=1.0, flip=1):
    """A hanging sock: the cuff at the origin, the foot towards +x * flip."""
    root = empty(); root.scale = (s * flip, s, s); T = np.linspace(0, 1, 46); P = []; R = []
    for q in T:
        if q < .55: P.append((0, 0, -1.25 * q / .55))
        else: a = min(1, (q - .55) / .22) * rad(68); u = max(0, q - .77) / .23; P.append((.34 * (1 - math.cos(a)) + .62 * u * math.sin(rad(68)), 0, -1.25 - .34 * math.sin(a) - .62 * u * math.cos(rad(68))))
        R.append(.215 * (1 + .10 * math.exp(-((q - .62) / .09) ** 2)) * (1 if q < .90 else math.sqrt(max(.0009, 1 - ((q - .90) / .10) ** 2))))
    f = obj(tube(P, np.array(R), wool, n=32), parent=root); f.scale.y = .55
    for z, h in ((-.10, .20), (-.36, .07), (-.50, .07)): o = obj(lathe([(.215, h / 2), (.232, h / 2 - .01), (.236, 0), (.232, -h / 2 + .01), (.215, -h / 2)], band, 48), (0, 0, z), parent=root); o.scale.y = .58
    return root

def peg(m, metal):
    root = empty()
    for q in (-1, 1): box((.065, .05, .36), m, (0, q * .035, 0), (rad(q * 6), 0, 0), bev=.012, parent=root)
    cyl(.035, .10, metal, (0, 0, .02), (0, rad(90), 0), n=16, parent=root); return root

def megaphone(m, trim, dark):
    """Opens towards -y."""
    root = empty(); f = lambda P, mm: obj(lathe(P, mm, 96), rot=(rad(90), 0, 0), parent=root); a = np.linspace(0, 1, 24); H = [(.26 + .92 * q ** 1.9, -.2 + 1.9 * q) for q in a]; f(H + [(1.22, 1.70), (1.24, 1.66), (1.20, 1.62)] + [(r + .03, z - .02) for r, z in H[::-1]], m); obj(tube([(1.21 * math.cos(x), -1.69, 1.21 * math.sin(x)) for x in np.linspace(0, TAU, 120, endpoint=False)], .045, trim, True, 10), parent=root)
    f([(0, .95), (.10, .94), (.22, .80), (.26, .62), (.22, .60), (0, .60)], trim); f([(0, .45), (.27, .45), (.27, .42)], dark); f([(.30, -.15), (.40, -.22), (.42, -.9), (.34, -1.02), (.0, -1.05)], dark); f([(.43, -.40), (.45, -.42), (.45, -.50), (.43, -.52)], trim)
    obj(tube([(0, .55, -.35), (0, .50, -.9), (0, .58, -1.35)], .12, dark, n=16), parent=root); obj(tube([(0, .16, -.30), (0, .18, -.62), (0, .42, -.72)], .03, trim, n=8), parent=root); return root

def heart3(m, R=1.0, T=.42, n=140, k=34):
    """A full, soft heart facing -y, about 2 R wide."""
    a = np.linspace(0, TAU, n, endpoint=False); X = 1.0 * np.sin(a) ** 3 * R; Z = R * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16 + .10 * R; f = np.linspace(-math.pi / 2, math.pi / 2, k); P = np.stack([np.outer(np.sin(f) * 0 + np.cos(f) ** .62, X), np.outer(np.sin(f), np.ones(n)) * T * R, np.outer(np.cos(f) ** .62, Z - .12 * R) + .12 * R], -1); return surface(P, m, closed_v=True)

def planet(R, cols, seed=2):
    """A striped gas planet."""
    def make():
        w, h = 1600, 800; rng = np.random.default_rng(seed); v = np.linspace(0, 1, h)[:, None]; u = np.linspace(0, TAU, w)[None]; s = v * 30 + .16 * np.sin(u * 2 + v * 30) + .12 * np.sin(u * 5 - v * 50); b = .5 + .25 * np.sin(s) + .17 * np.sin(s * 2.7 + 1) + .10 * np.sin(s * 6.1 + 2 + .5 * np.sin(u * 5)); c = np.array(cols, float); i = np.clip(b, 0, .999) * (len(c) - 1); j = i.astype(int); im = c[j] * (1 - (i - j))[..., None] + c[j + 1] * (i - j)[..., None]; return Image.fromarray((im.clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    m = tex(mat('planet', (1, 1, 1), .35, .42, coat=.25), picture(f'planet{seed}b', make)); n, l = 96, 60; return surface(np.array([[(R * math.sin(math.pi * j / l) * math.cos(TAU * i / n), R * math.sin(math.pi * j / l) * math.sin(TAU * i / n), -R * math.cos(math.pi * j / l)) for j in range(l + 1)] for i in range(n + 1)]), m, uv=[(i / n, j / l) for i in range(n + 1) for j in range(l + 1)])

def puzzle_cube(cols, core, s=.62):
    """3 x 3 x 3 cube. cols: six sticker materials (+x, -x, +y, -y, +z, -z). Returns (root, [(piece, place)])."""
    root = empty(); L = []; rnd = random.Random(6); base = bm_mesh(lambda bm: (bmesh.ops.create_cube(bm, size=s * .985), bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.05, segments=4, affect='EDGES', profile=.5)), core, 'piece', 40); D_ = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; st = [outline(round_rect(s * .80, s * .80, .07), .02, m, .006) for m in cols]; bpy.context.view_layer.update(); me = [o.data for o in st]; dg = bpy.context.evaluated_depsgraph_get(); me = [D.meshes.new_from_object(o.evaluated_get(dg)) for o in st]; [m_.transform(o.matrix_world) for m_, o in zip(me, st)]; [D.objects.remove(o) for o in st]
    for p in [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]:
        o = obj(base, tuple(s * v for v in p), parent=root); L.append((o, Vector(p) * s))
        for i, d in enumerate(D_):
            if sum(a * b for a, b in zip(p, d)) == 1: q = Vector((0, -1, 0)).rotation_difference(Vector(d)); obj(rnd.choice(me) if rnd.random() < .55 else me[i], tuple(v * s * .498 for v in d), tuple(q.to_euler()), parent=o)
    return root, L

def chess_piece(kind, m, trim, h=1.9):
    root = empty(); k = h / 1.9; P = [(0, 0), (.42, 0), (.44, .05), (.42, .12), (.33, .17), (.35, .22), (.30, .28), (.20, .42), (.145, .70), (.13, 1.0), (.15, 1.16), (.25, 1.20), (.26, 1.24), (.18, 1.28)]
    if kind == 'queen': P += [(.17, 1.34), (.22, 1.48), (.30, 1.66), (.27, 1.68), (.20, 1.64), (0, 1.66)]
    else: P += [(.17, 1.34), (.20, 1.48), (.24, 1.62), (.22, 1.67), (.10, 1.72), (0, 1.73)]
    obj(lathe([(a * k, b * k) for a, b in P], m, 72, angle=40), parent=root)
    if kind == 'queen': [ball(.050 * k, trim, (.285 * k * math.cos(TAU * i / 9), .285 * k * math.sin(TAU * i / 9), 1.69 * k), 16, root) for i in range(9)]; ball(.085 * k, trim, (0, 0, 1.74 * k), 24, root)
    else: box((.07 * k, .06 * k, .30 * k), trim, (0, 0, 1.87 * k), bev=.012, parent=root); box((.21 * k, .06 * k, .07 * k), trim, (0, 0, 1.90 * k), bev=.012, parent=root)
    obj(tube([(.262 * k * math.cos(a), .262 * k * math.sin(a), 1.22 * k) for a in np.linspace(0, TAU, 60, endpoint=False)], .016 * k, trim, True, 8), parent=root); obj(tube([(.44 * k * math.cos(a), .44 * k * math.sin(a), .06 * k) for a in np.linspace(0, TAU, 60, endpoint=False)], .018 * k, trim, True, 8), parent=root); return root

def padlock(body, metal, dark):
    """Returns (root, shackle); the shackle slides up by .42 when open."""
    root = empty(); rbox(2.1, 1.65, .72, .26, body, (0, 0, -.55), .09, root); obj(tube([(x, -.375, z - .55) for x, z in round_rect(1.84, 1.39, .18)], .022, metal, True, 8), parent=root); cyl(.25, .06, metal, (0, -.40, -.50), (rad(90), 0, 0), bev=.02, parent=root); cyl(.085, .05, dark, (0, -.425, -.45), (rad(90), 0, 0), n=32, parent=root); box((.07, .05, .24), dark, (0, -.425, -.58), bev=.01, parent=root)
    for q in (-1, 1): cyl(.20, .08, dark, (q * .66, 0, .29), bev=.02, parent=root); [cyl(.06, .05, metal, (q * .86, -.38, z), (rad(90), 0, 0), n=24, bev=.015, parent=root) for z in (-.02, -1.10)]
    g = empty(parent=root); a = np.linspace(0, math.pi, 40); obj(tube([(.66, 0, -.25)] + [(.66 * math.cos(x), 0, .78 + .66 * math.sin(x)) for x in a] + [(-.66, 0, .18)], .135, metal, n=24), parent=g); return root, g

def dress(m, belt, stand, hem=2.05):
    """An evening dress on a tailor's stand; bust line at z = 1.15. Returns (root, moving skirt, shape(t))."""
    root = empty(); U = np.linspace(0, TAU, 200, endpoint=False); Z = np.linspace(1.18, -hem, 110); from scipy.interpolate import PchipInterpolator as Pi; rx = Pi([-hem, -1.2, -.35, .05, .32, .75, 1.0, 1.18], [1.22, .86, .56, .47, .315, .44, .47, .44]); fd = Pi([-hem, -1.0, 0, .3, 1.18], [.17, .11, .03, .004, .004]); zz, uu = np.meshgrid(Z, U, indexing='ij')
    def at(t): r = rx(zz); f = fd(zz) * np.sin(uu * 11 + .7 * np.sin(zz * 1.7) + .5 * math.sin(t * 1.6)) * (1 + .3 * np.sin(uu * 3)); s = np.clip(.2 - zz, 0, 9) * .035 * np.sin(t * 2.6 + zz * 1.4); top = np.where(zz > 1.0, (zz - 1.0) * -.45 * np.cos(uu * 2), 0); return np.stack([(r + f) * np.cos(uu) + s, (r * .66 + f) * np.sin(uu), zz + top * (np.cos(uu) ** 2 - .3)], -1)
    o = obj(surface(at(0), m, closed_v=True), parent=root); sk = lathe([(0, 1.75), (.10, 1.74), (.13, 1.68), (.125, 1.50), (.19, 1.42), (.40, 1.30), (.45, 1.16), (.44, .95), (.41, .75), (.29, .33)], stand, 72, angle=60); s_ = obj(sk, parent=root); s_.scale.y = .64; b = np.linspace(0, TAU, 90, endpoint=False); obj(tube(np.stack([.335 * np.cos(b), .335 * .68 * np.sin(b), 0 * b + .32], 1), .035, belt, True, 10), parent=root); obj(lathe([(0, 1.90), (.05, 1.88), (.06, 1.83), (.03, 1.78), (.10, 1.75), (.10, 1.73)], belt, 32), parent=root); return root, o, at

def rose_flower(petal, leafm, L=1.9):
    """A rose: flower at the origin, stem made by bend(k) for moving(). Returns (head, stem object, bend)."""
    h = empty()
    for j, (n, r, o, hgt) in enumerate(((3, .11, .10, .30), (4, .17, .28, .32), (5, .23, .52, .33), (6, .30, .85, .32))):
        for i in range(n):
            U, V = np.linspace(-1, 1, 18), np.linspace(0, 1, 16); a0 = TAU * i / n + j * .6; w = 1.35 * math.pi / n; P = [[((r * (.25 + .75 * v ** .6) + o * .16 * v ** 2.5) * math.cos(a0 + w * u * (.45 + .55 * v)), (r * (.25 + .75 * v ** .6) + o * .16 * v ** 2.5) * math.sin(a0 + w * u * (.45 + .55 * v)), -.10 + hgt * v * (1 - .22 * u * u * v) - o * .10 * v ** 4) for v in V] for u in U]; obj(surface(P, petal), parent=h)
    obj(lathe([(0, -.16), (.07, -.15), (.11, -.08), (.13, .0)], leafm, 24, angle=180), parent=h); q = np.linspace(0, 1, 40); A = np.linspace(0, TAU, 12, endpoint=False)
    def line_(k): ph = 2.5 * k * q ** 1.7; ds = L / 39; x = np.cumsum(np.sin(ph)) * ds; z = np.cumsum(np.cos(ph)) * ds; return x, z, ph
    def bend(k): x, z, ph = line_(k); return np.stack([(x[:, None] + .032 * np.cos(ph)[:, None] * np.cos(A)), .032 * np.sin(A) * np.ones((40, 1)), (z[:, None] - .032 * np.sin(ph)[:, None] * np.cos(A))], -1), (x[-1], 0, z[-1]), ph[-1]
    s = obj(surface(bend(0)[0], leafm, closed_v=True)); return h, s, bend

def vault_door(m, trim, dark, R=1.55):
    """A round safe door facing -y. Returns (root with the hinge at the left edge, hand wheel, bolts)."""
    h = empty(); root = empty((R * 1.12, 0, 0), h); f = lambda p, mm, a=40, n=128: obj(lathe(p, mm, n, angle=a), rot=(rad(90), 0, 0), parent=root); f([(0, .30), (R * .62, .30), (R * .64, .26), (R * .90, .26), (R * .93, .22), (R * .95, .05), (R * 1.0, .0), (R * 1.0, -.20), (R * .86, -.45), (0, -.45)], m); f([(R * .655, .27), (R * .67, .30), (R * .70, .30), (R * .715, .27)], trim); f([(R * .97, .03), (R * .985, .07), (R * 1.01, .05), (R * 1.01, .0)], trim)
    [cyl(.055, .06, trim, (R * .81 * math.cos(TAU * i / 16), -.28, R * .81 * math.sin(TAU * i / 16)), (rad(90), 0, 0), n=6, bev=.012, parent=root) for i in range(16)]; w = empty((0, -.36, 0), root); ring(.52, .055, trim, (0, -.22, 0), w, 100, 14); cyl(.16, .40, trim, (0, -.08, 0), (rad(90), 0, 0), bev=.03, parent=w)
    for i in range(5): a = TAU * i / 5; cyl(.035, .52, trim, (.28 * math.sin(a), -.20, .28 * math.cos(a)), (0, a, 0), n=16, parent=w); ball(.075, dark, (.60 * math.sin(a), -.22, .60 * math.cos(a)), 24, w)
    B = [cyl(.085, .34, trim, (R * .96 * math.cos(a), .24, R * .96 * math.sin(a)), (0, math.pi / 2 - a, 0), n=24, bev=.02, parent=root) for a in np.linspace(0, TAU, 12, endpoint=False)]; return h, w, B
