"""3D film for "ice": black, steel, gold and red, one real object for every line."""
from stage import *
from things3 import *

START, END = 3.45, 27.45 # without the intro
FIX = []
KICKS = [round(4.13 + .5128 * i, 3) for i in range(-2, 47)]
ROSE = (1, .05, .03)

def planet_(c):
    world((.003, .004, .009), 1); rnd = random.Random(4); S_ = [bm_mesh(lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.05 * k), mat(f'st{i}', (0, 0, 0), emit=e, power=6), 'star', 180) for i, (k, e) in enumerate(((1, (1, .9, .8)), (.7, (.6, .75, 1)), (1.5, (1, .7, .4))))]; [obj(rnd.choice(S_), (rnd.uniform(-14, 14), 30 + rnd.uniform(0, 6), rnd.uniform(-22, 22))) for _ in range(150)]
    g = empty((0, 1.2, .05)); p = obj(planet(1.35, ((.16, .05, .02), (.55, .24, .06), (.90, .58, .24), (.98, .80, .52), (.62, .22, .05), (.30, .09, .03))), parent=g); rg = empty(parent=g); rg.rotation_euler = (rad(20), rad(-17), 0)
    for a, b, m in ((1.62, 1.86, M['goldrough']), (1.90, 2.22, M['gold']), (2.27, 2.36, M['steel']), (2.42, 2.62, M['goldrough'])): o = obj(lathe([(a, -.006), (b, -.006), (b, .006), (a, .006), (a, -.006)], m, 200, angle=30), parent=rg)
    me = [bm_mesh(lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r), M['gold'], 'rock', 30) for r in (.018, .03, .042)]; dr = empty(parent=rg)
    for i in range(150): a, r = rnd.uniform(0, TAU), rnd.uniform(1.6, 2.75); obj(rnd.choice(me), (r * math.cos(a), r * math.sin(a), rnd.gauss(0, .03)), (a, a * 2, 0), parent=dr)
    mo = ball(.17, mat('mond', (.45, .44, .42), 0, .8, bump=1, bump_scale=8), (0, 0, 0), 32); w = rows(c, [(0, (0, 1), 1.0, (0, .1, 3.0), 3.4), (0, (2, 3), .8, (0, .1, 2.15), 2.4), (0, (4,), .95, (0, .1, -2.15), 3.0), (0, (5,), 1.2, (0, .1, -3.0), 3.7, GOLDL)]); k_ = area((-6, -4, 4), (0, 1, 0), 1.4, 1100, WARM, 1.4); area((6, 1, 1), (0, 1, 0), 1.2, 700, COLD, 5); area((0, -7, 4), (0, 0, 0), 3, 90, (1, .95, .9)); cam = camera((0, -10, 0), (0, 0, 0), 50, 5.6); card(cam, .6)
    def anim(t): p.rotation_euler.z = .5 * t; dr.rotation_euler.z = .35 * t; a = -2.2 + 1.5 * t; mo.location = (2.1 * math.cos(a), 1.2 + 2.0 * math.sin(a), .5 + .35 * math.cos(a)); g.rotation_euler.y = rad(4 * math.sin(t)); w(t, c.kick(t)); arrive(cam, c, t, (1.5, -9.0, 1.0), (-.3, -10.2, .1), (0, 0, .2), (0, 0, 0), (0, 0, 0), d=1.1)
    return anim

def telefon(c):
    back_wall(.75, '#1d1a1a', .5, 6); rd = mat('bak', (.30, .010, .008), 0, .14, coat=1, rough_var=.03); g = M['gold']; B = empty((0, .25, -.10)); rbox(2.35, 2.55, .62, .42, rd, (0, .1, -.05), .12, B); obj(tube([(x, -.215, z - .05) for x, z in round_rect(2.08, 2.28, .32)], .022, g, True, 8), parent=B)
    d = dial(.80, mat('zf', (.014, .014, .016), 0, .2, coat=.6), g, ['', ''], 0, 300, 1, .7, .1); d.parent = B; d.location = (0, -.46, -.28); rt = empty((0, -.10, 0), d)
    o = outline(ring_pts(.74, 100), .05, rd, .012, holes=[[(.53 * math.sin(rad(40 + 29 * i)) + .118 * math.cos(a), .53 * math.cos(rad(40 + 29 * i)) + .118 * math.sin(a)) for a in np.linspace(0, TAU, 24, endpoint=False)] for i in range(10)]); o.parent = rt; cyl(.27, .05, g, (0, -.04, 0), (rad(90), 0, 0), bev=.015, parent=rt)
    for i in range(10): x, z = .53 * math.sin(rad(40 + 29 * i)), .53 * math.cos(rad(40 + 29 * i)); word(str((i + 1) % 10), .15, M['white'], (x, -.035, z), depth=.02, bev=.002, font='small', parent=d)
    for q in (-1, 1): box((.16, .34, .30), g, (q * .48, -.30, 1.02), bev=.05, parent=B)
    H = empty((0, -.20, 1.16)); a = np.linspace(-1, 1, 40); obj(tube([(x * 1.02, -.02, .16 - .10 * x * x) for x in a], np.interp(np.abs(a), [0, .7, 1], [.145, .155, .17]), rd, n=24), parent=H)
    for q in (-1, 1): obj(lathe([(0, .20), (.24, .18), (.27, .10), (.27, -.06), (.25, -.13), (.20, -.15), (0, -.15)], rd, 48), (q * 1.02, -.02, -.04), (0, rad(q * 9), 0), parent=H); obj(lathe([(.275, .03), (.29, .02), (.29, -.02), (.275, -.03)], g, 48), (q * 1.02, -.02, -.06), (0, rad(q * 9), 0), parent=H)
    N = 760; u = np.linspace(0, 1, N); A = np.linspace(0, TAU, 8, endpoint=False)
    def cord(t): # from the left cup down in a loop and back to the box
        e = np.array(H.location) + np.array((-1.06, 0, -.24)); P0, P1, P2, P3 = e, np.array((-2.15, -.45, -.6)), np.array((-1.7 + .12 * math.sin(t * 5), -.5, -2.4)), np.array((-.55, .0, -1.48)); U = u[:, None]; C = (1 - U) ** 3 * P0 + 3 * U * (1 - U) ** 2 * P1 + 3 * U * U * (1 - U) * P2 + U ** 3 * P3; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n1 = np.cross(T, (0, 1, 0)); n1 /= np.linalg.norm(n1, axis=1)[:, None]; n2 = np.cross(T, n1); w_ = TAU * 40 * u; r = .085 * np.minimum(1, np.minimum(u, 1 - u) * 25); h = C + (n1 * np.cos(w_)[:, None] + n2 * np.sin(w_)[:, None]) * r[:, None]; T2 = np.gradient(h, axis=0); T2 /= np.linalg.norm(T2, axis=1)[:, None]; a1 = np.cross(T2, T); a1 /= np.linalg.norm(a1, axis=1)[:, None] + 1e-9; a2 = np.cross(T2, a1); return (h[:, None] + .024 * (a1[:, None] * np.cos(A)[:, None] + a2[:, None] * np.sin(A)[:, None])).reshape(-1, 3)
    co = obj(surface(cord(0).reshape(N, 8, 3), M['black'], closed_v=True)); hits = [c.w(1, i) for i in (0, 1, 3, 6)]
    w = rows(c, [(1, (0, 1), .9, (0, .60, 3.1), 3.75), (1, (2, 3), .85, (0, .60, 2.28), 3.1), (1, (4, 5), .85, (.1, .60, -2.05), 2.6), (1, (6,), 1.3, (0, .60, -2.95), 3.5, GOLDL)])
    def place(t): r = pulse(t, [0.0, hits[1], hits[3]], 4.5); H.location = (.02 * math.sin(t * 95) * r, -.20, 1.16 + .20 * abs(math.sin(t * 24)) * r); H.rotation_euler = (0, rad(7) * math.sin(t * 48) * r, 0)
    def crd(t): place(t); return cord(t)
    moving(co, crd); lights(430, 340, 130); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, .7)
    def anim(t): place(t); rt.rotation_euler.y = rad(150) * max(0, math.sin(min(1, t / 1.5) * math.pi)) ** 1.5; w(t, c.kick(t)); arrive(cam, c, t, (-1.2, -8.6, .4), (.3, -10.2, 0), (0, 0, .3), (0, 0, .03), (0, 0, 0), d=.9)
    return anim

def wuerfel(c):
    back_wall(1.9, '#1b1b1e', .5, 7); cm = [mat(n, col, mt, r_, coat=.5) for n, col, mt, r_ in (('k1', (.86, .50, .14), 1, .2), ('k2', (.42, .010, .008), 0, .2), ('k3', (.60, .62, .65), 1, .22), ('k4', (.72, .66, .55), 0, .25), ('k5', (.03, .05, .12), .3, .2), ('k6', (.03, .11, .06), .2, .25))]; R, L = puzzle_cube(cm, mat('core', (.010, .010, .012), 0, .3, coat=.4), .66); R.location = (0, -.1, .02); w = rows(c, [(2, (0, 1), 1.0, (0, 1.76, 3.55), 4.0), (2, (2, 3), .9, (0, 1.76, 2.55), 4.1), (2, (4,), .95, (0, 1.76, -2.55), 3.7), (2, (5,), 1.2, (0, 1.76, -3.55), 4.5, GOLDL)]); lights(520, 420, 170); cam = camera((0, -10, 0), (0, 0, 0), 47, 4.5); card(cam, .8); T = [(-.1, 2, 1, 1), (.42, 0, 1, -1), (.88, 2, -1, 1), (1.34, 0, -1, 1)]; prev = {}
    def anim(t):
        for i, (o, p) in enumerate(L):
            m = Matrix.Translation(p)
            for tt, ax, sd, dr in T:
                q = m.to_translation()
                if abs(q[ax] - sd * .66) < .2: m = Matrix.Rotation(dr * math.pi / 2 * ease(prog(t, tt, .34)), 4, 'XYZ'[ax]) @ m if t > tt else m
                elif t <= tt: break
            o.location = m.to_translation(); e = m.to_euler('XYZ', prev[i]) if i in prev else m.to_euler(); o.rotation_euler = e; prev[i] = e.copy()
        R.rotation_euler = (rad(28), rad(4 * math.sin(t * 2)), rad(mix(20, 62, t / c.len))); R.location.z = .05 + .08 * math.sin(t * 3); w(t, c.kick(t)); arrive(cam, c, t, (.8, -9.3, .8), (-.2, -10.3, .1), (0, 0, .1), (0, 0, 0), (0, -1, 0), lens=47, d=.9)
    return anim

PH = .86
def podium(c):
    box((4.1, 3.6, PH), M['black'], (0, .72, PH / 2), bev=.04); box((4.14, 3.64, .05), M['gold'], (0, .72, PH - .06), bev=.015); box((4.14, 3.64, .04), M['gold'], (0, .72, .03), bev=.01)

def strings(pts, m): return [cyl(.010, 1, m, n=8) for _ in range(pts)]
def span(o, a, b): a, b = Vector(a), Vector(b); d = b - a; o.location = (a + b) / 2; o.rotation_euler = (math.atan2(-d.y, math.hypot(d.x, d.z)), math.atan2(d.x, d.z), 0); o.scale = (1, 1, d.length)

def herz(c):
    back_wall(1.3, '#1f1919', .5, 6); rm = mat('herz', (.46, .008, .012), .25, .14, coat=1, rough_var=.03); H = empty(); obj(heart3(rm, .98, .44), parent=H); wd = mat('holz', (.10, .045, .018), 0, .35, coat=.5, bump=.25, bump_scale=8, stretch=(1, 9, 9)); X = empty((0, -.3, 2.0)); box((2.5, .20, .12), wd, (0, 0, 0), bev=.04, parent=X); box((.20, 1.3, .12), wd, (0, -.05, .09), bev=.04, parent=X); [cyl(.075, .24, M['gold'], (q * 1.12, 0, 0), bev=.02, parent=X) for q in (-1, 0, 1)]; s = strings(3, mat('faden', (.75, .70, .60), 0, .5)); P = [(-.62, 0, .78), (0, -.1, .52), (.62, 0, .78)]; hk = [ball(.055, M['gold'], p, 20, H) for p in P]
    w = rows(c, [(3, (0, 1, 2), 1.0, (0, 1.16, 3.05), 3.9), (3, (3,), .95, (0, 1.16, -2.05), 3.2), (3, (4,), 1.5, (0, 1.16, -3.05), 3.6, REDL, 'gold', .9)]); lights(460, 360, 150); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, .7)
    def anim(t):
        a = math.sin(t * 11.5); X.rotation_euler = (rad(4 * math.cos(t * 9)), rad(13 * a), rad(6 * a)); X.location.z = 2.0 + .07 * math.sin(t * 23); H.location = (.22 * math.sin(t * 11.5 - .5), -.35, -.25 + .14 * abs(math.sin(t * 11.5 + .6))); H.rotation_euler = (rad(5 * math.cos(t * 8)), rad(15 * math.sin(t * 11.5 - .4)), rad(14 * math.sin(t * 6)))
        H.scale = (1 + .06 * c.kick(t),) * 3; RX, RH = X.rotation_euler.to_matrix(), H.rotation_euler.to_matrix(); S = H.scale[0]
        for o, p, q in zip(s, P, (-1.12, 0, 1.12)): span(o, Vector(X.location) + RX @ Vector((q, 0, 0)), Vector(H.location) + RH @ (Vector(p) * S))
        w(t, c.kick(t)); arrive(cam, c, t, (-.9, -9.0, .4), (.3, -10.1, 0), (0, 0, .15), (0, 0, 0), (0, -.6, 0), d=.7)
    return anim

def schach(c):
    n = 10; a, b = mat('f1', (.013, .012, .012), 0, .10, coat=.8, rough_var=.04), mat('f2', (.30, .22, .14), .1, .16, coat=.8, rough_var=.05); Q, I = [], []; u = .92
    for i in range(-5, 5):
        for j in range(-4, 7): Q.append([(i * u, j * u, 0), (i * u + u, j * u, 0), (i * u + u, j * u + u, 0), (i * u, j * u + u, 0)]); I.append((i + j) % 2)
    obj(quads(Q, [a, b], I)); plane(40, 24, mat('w', '#1b191a', 0, .6, bump=.35, bump_scale=6), (0, 4.2, 9), (rad(90), 0, 0)); bl = mat('sb', (.012, .012, .014), 0, .14, coat=1); qn = chess_piece('queen', M['gold'], M['gold'], 2.35); kn = chess_piece('king', bl, M['steel'], 2.45); hit = c.w(4, 4) - .02; rnd = random.Random(2)
    for x, y, k, m in ((-2.3, 3.2, 1.35, bl), (-1.38, 3.3, 1.2, bl), (2.3, 3.2, 1.35, bl), (1.5, 2.4, 1.2, bl)): p = chess_piece('king' if k > 1.3 else 'queen', m, M['steel'], k * 1.3); p.location = (x, y, 0)
    w = rows(c, [(4, (0, 1, 2), 1.15, (0, 4.06, 5.95), 5.4), (4, (3,), 1.15, (0, 4.06, 4.7), 4.4), (4, (4,), 1.35, (0, -2.25, .0, 1), 3.1, GOLDL)]); area((-5, -3, 6), (0, 0, 1), 1.2, 620, WARM, 6); area((5, -1, 4), (0, 0, 1), .8, 560, COLD, 6); area((0, -5, 9), (0, 0, 0), 3, 240, (1, .95, .88)); cam = camera((0, -9, 3), (0, 0, 2), 44, 4.5); card(cam, .8)
    def anim(t):
        k = inn(prog(t, hit - .42, .42), 2.2); qn.location = (mix(-2.2, .05, k) + .0, mix(.9, .25, k), .05 * math.sin(k * math.pi)); qn.rotation_euler = (0, rad(7) * math.sin(clamp((t - hit + .2) / .35) * math.pi), 0); l = max(0, t - hit); f = min(1, l / .30) ** 1.9; an = rad(90) * f - (rad(7) * abs(math.sin((l - .30) * 18)) * math.exp(-9 * (l - .30)) if l > .30 else 0); kn.rotation_euler = (0, an, 0); kn.location = (.86 + .36 * f, .0, .44 * 1.28 * math.sin(an)); w(t, c.kick(t)); arrive(cam, c, t, (-1.0, -8.6, 2.2), (.3, -9.4, 3.3), (0, 0, 1.7), (0, .3, 2.45), (0, -.2, 1.2), lens=42, d=.7)
    return anim

def schloss(c):
    back_wall(.95, '#1b1b1d', .5, 6); R, g = padlock(mat('lk', (.90, .54, .16), 1, .30, rough_var=.02, rough_scale=1.5, scratch=.05), M['steel'], M['dark']); R.location = (0, -.25, .15); R.scale = (1.02,) * 3; lk = cuban_link(M['steel']); a = np.linspace(-1, 1, 60); chain([(x * 3.0, -.25 + .25 * x * x, 1.10 + .55 * x * x) for x in a], M['steel'], .42, (0, -1, 0), me=lk); z = c.s(5, 3); ts = c.w(5, 3) + .04
    w = rows(c, [(5, (0, 1), 1.0, (0, .82, 2.95), 3.8), (5, (2,), .8, (-1.38, .82, -2.0), .95)]); W_ = [(sign(z[:5] + '-', 1.0, (.52, .82, -2.0), GOLDL, 'gold', .18, k=.95, fit=2.5), c.w(5, 3)), (sign(z[5:], 1.0, (0, .82, -2.9), GOLDL, 'gold', .18, k=.95, fit=3.85), c.w(5, 3) + .12)]; lights(460, 380, 150); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, .8)
    def anim(t):
        k = inn(prog(t, ts - .09, .09), 2); g.location.z = .42 * (1 - k); g.rotation_euler.z = rad(24) * (1 - ease(prog(t, ts - .34, .2))); s = math.exp(-9 * max(0, t - ts)) * (t > ts); R.rotation_euler = (0, rad(5 * math.sin(t * 2.2)) + rad(4) * s * math.sin(t * 60), rad(mix(-24, 8, ease(t / 1.1)))); R.location.z = .15 - .10 * s
        for o, w0 in W_: lit(o, t - w0, c.kick(t))
        w(t, c.kick(t)); arrive(cam, c, t, (-1.1, -8.9, .7), (.25, -10.1, 0), (0, 0, .2), (0, 0, .03), (0, -.6, 0), d=.9); cam.location.y += .5 * s
    return anim

def narben(c):
    lt = mat('leder', (.030, .017, .012), 0, .42, coat=.15, rough_var=.1, bump=1.0, bump_scale=34, bump_detail=12, col2=(.016, .010, .008), col_scale=1.5); plane(12, 16, lt, (0, .12, 0), (rad(90), 0, 0)); char = mat('kohle', (.004, .003, .003), 0, .9, bump=1, bump_scale=60); em = []; z = c.s(6, 5); hot = c.w(6, 5)
    L = [(c.s(6, 0), .8, 3.05, 2.2, c.w(6, 0)), (c.s(6, 1), 1.15, 2.20, 3.6, c.w(6, 1)), (c.s(6, 2, 3), .85, 1.25, 3.6, c.w(6, 2)), (c.s(6, 4), .8, -1.55, 2.0, c.w(6, 4)), (z[:5] + '-', 1.1, -2.30, 3.1, hot), (z[5:], 1.1, -3.12, 3.3, hot + .14)]
    for i, (s, sz, zz, f, w0) in enumerate(L): m = mat(f'glut{i}', (.02, .008, .004), 0, .8, emit=(1, .12, .006), power=0, bump=1, bump_scale=50); word(s, sz, char, (0, .085, zz), depth=.07, bev=.035, fit=f * 1.02); o = word(s, sz * .99, m, (0, .035, zz), depth=.035, bev=.006, fit=f); em.append((o, m, w0))
    hp = [(.62 * math.sin(a) ** 3, .62 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in np.linspace(0, TAU, 90, endpoint=False)]; hm = mat('hm', (.02, .008, .004), 0, .8, emit=(1, .12, .006), power=0, bump=1, bump_scale=50); zc = -.18; obj(tube([(x, .085, zz + zc) for x, zz in hp], .105, char, True, 12)); obj(tube([(x, .035, zz + zc) for x, zz in hp], .060, hm, True, 12)); ir = mat('eisen', (.05, .03, .025), .8, .5, emit=(1, .13, .008), power=.8); B = empty(); obj(tube([(x, 0, zz) for x, zz in hp], .085, ir, True, 14), parent=B); cyl(.035, .74, M['dark'], (0, -.06, .10), (0, rad(90), 0), n=12, parent=B); cyl(.06, 4.5, M['steel'], (0, -2.25, .10), (rad(90), 0, 0), n=20, parent=B); tp = c.w(6, 2) + .05
    th = mat('naht', (.55, .42, .26), 0, .6) # stitched scars beside the heart
    for q in (-1, 1):
        P = [(q * (1.45 + .16 * math.sin(v * 5)), .06, zc + .75 - 1.5 * v) for v in np.linspace(0, 1, 30)]; obj(tube(P, .035, mat('narbe', (.11, .035, .025), 0, .5), n=10)); [obj(tube([(P[i][0] - .16, .085, P[i][2] + .05), (P[i][0] - .09, .0, P[i][2] + .02), (P[i][0] + .09, .0, P[i][2] - .02), (P[i][0] + .16, .085, P[i][2] - .05)], .017, th, n=8)) for i in range(3, 29, 5)]
    area((-4.5, -3, 3.5), (0, 0, 0), 1, 480, WARM, 7); area((4.5, -2.5, .5), (0, 0, 0), .7, 420, COLD, 7); gl = point((0, -.5, zc), 0, (1, .3, .05), .2); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, .5)
    def anim(t):
        for o, m, w0 in em: l = t - w0; o.hide_render = l < 0; power(m, 0 if l < 0 else .85 + 1.3 * math.exp(-5 * l) + .10 * math.sin(t * 17 + w0 * 9) + .25 * c.kick(t))
        l = t - tp; k = inn(prog(t, tp - .24, .24), 2) * (1 - ease(prog(t, tp + .06, .26))); B.location = (1.5 * (1 - k), mix(-5.5, -.02, k), zc - 4.6 * (1 - k)); B.rotation_euler.x = rad(6) * (1 - k); [setattr(o, 'hide_render', k < .01) for o in B.children]; power(hm, 0 if l < 0 else 1.0 + 2.0 * math.exp(-4 * l) + .12 * math.sin(t * 21)); gl.data.energy = 60 * k + (70 * math.exp(-4 * l) if l > 0 else 0); q = ease(t / 1.5); cam_to(cam, (mix(1.2, -.3, q), mix(-8.2, -10.1, out(t / .9)), mix(.9, 0, q)), (0, 0, mix(.9, 0, ease(t / 1.0))), (0, 0, 0), lens=50 + 2 * c.kick(t))
    return anim

def meter(c):
    bk = mat('lack', (.26, .008, .008), 0, .16, coat=.9, rough_var=.04); back_wall(.9, '#1a1819', .5, 6); rbox(3.7, 3.25, .5, .42, bk, (0, .32, -.20), .10); g = M['gold']; obj(tube([(x, .05, z - .20) for x, z in round_rect(3.44, 2.99, .32)], .035, g, True, 10)); dl = dial(1.12, mat('zf', (.62, .54, .42), 0, .45), g, ['0', '20', '40', '60', '80', '100'], -120, 120, 5, .70, .19, tick=M['black'], hot=mat('hr', (.5, .01, .01), 0, .4), ink=M['black']); dl.location = (0, -.20, -.10); hm = mat('hm', (.5, .01, .015), 0, .2, coat=.8, emit=ROSE, power=.2); h = obj(heart3(hm, .17, .4), (0, -.03, -.62), parent=dl); n = needle(.92, .05, M['black'], g, dl, y=-.10)
    B = [mat(f'b{i}', (.3, .2, .1), 0, .2, emit=(1, .62, .26), power=.5) for i in range(3)]; bm_ = [bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.062), m, 'bulb', 180) for m in B]; pts = np.array(round_rect(3.58, 3.13, .37, 8)); pp = np.concatenate([pts, pts[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]); N = 48; [obj(bm_[i % 3], (np.interp(s[-1] * i / N, s, pp[:, 0]), .04, -.20 + np.interp(s[-1] * i / N, s, pp[:, 1]))) for i in range(N)]
    me = heart3(mat('fl', (.5, .01, .015), .2, .2, coat=1, emit=ROSE, power=.15), .13, .5); rnd = random.Random(7); F = [(obj(me), rnd.uniform(-2.2, 2.2), rnd.uniform(2.6, 5.5), rnd.uniform(-1.8, -.4), rnd.uniform(0, .22), rnd.uniform(-3, 3)) for _ in range(26)]; w = rows(c, [(7, (0, 1, 2), 1.0, (0, .78, 3.15), 3.9), (7, (3, 4), 1.0, (0, .78, 2.2), 3.9), (7, (5,), 1.6, (0, .78, -2.75), 3.6, REDL, 'gold', .9)]); lights(440, 340, 130); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, .7); tk = c.w(7, 5)
    def anim(t):
        v = mix(-120, 20, ease(prog(t, .0, .5))) - 40 * ease(prog(t, .5, .35)) + 30 * ease(prog(t, .9, .3)); v = mix(v, 117, out(prog(t, tk - .12, .18), 2)) + 3 * math.sin(t * 31); n.rotation_euler.y = rad(v); win = t > tk
        for i, m in enumerate(B): power(m, 5.5 if int(t * (15 if win else 7)) % 3 == i else .5)
        power(hm, .3 + (5 if win else 1.5) * c.kick(t) + 1.5 * win); h.scale = (1 + .25 * c.kick(t),) * 3
        for o, vx, vz, vy, dl_, sp in F: l = t - tk - dl_; o.hide_render = l < 0; l = max(0, l); o.location = (vx * l, -.2 + vy * l, -.6 + vz * l - 5 * l * l); o.rotation_euler = (sp * l, sp * l * .7, sp * l)
        w(t, c.kick(t)); arrive(cam, c, t, (1.7, -7.5, -.6), (-.25, -10.1, .02), (0, 0, -.2), (0, 0, .05), (0, -.1, 0), d=.9, kick=2.6)
    return anim

def sofa(c):
    plane(40, 40, M['marble'], (0, 0, 0)); plane(40, 24, mat('w', '#1d1b1b', 0, .6, bump=.35, bump_scale=6), (0, 2.5, 9), (rad(90), 0, 0)); S, C = couch(mat('lth', (.055, .008, .008), 0, .30, coat=.35, rough_var=.08, bump=.35, bump_scale=60), M['gold'], M['gold'], 3.9); S.location = (0, .9, PH); podium(c); qm = sign('?', 2.5, (0, .45, .98 + PH), REDL, 'gold', .42, .035, .95, stand=True); t9 = c.w(8, 8)
    w = rows(c, [(8, (0, 1), 1.1, (0, 2.38, 6.3), 4.2), (8, (2, 3, 4), 1.0, (0, 2.38, 5.25), 4.7), (8, (5, 6), .8, (0, -1.16, .43), 3.6), (8, (7, 8), 1.0, (0, -2.35, .0, 1), 3.0, GOLDL)]); area((-5, -3, 6), (0, 0, 1), 1.2, 640, WARM, 6); area((5, -1, 4), (0, 0, 1), .8, 560, COLD, 6); area((0, -5, 9), (0, 0, 0), 3, 240, (1, .95, .88)); cam = camera((0, -9, 3), (0, 0, 2), 44, 5); card(cam, .8)
    def anim(t):
        h = drop(t, .22, 6, .26, .16); qm.location.z = qm['z0'] + h; qm.rotation_euler.z = rad(-14 + 20 * math.sin(t * 1.7)); k = math.exp(-5 * max(0, t - .22)) * (t > .22); [setattr(g, 'location', (g.location.x, g.location.y, g['z0'] - .10 * k)) for g in C]; lit(qm, t - .22, c.kick(t) + .8 * pulse(t, [t9], 6)); w(t, c.kick(t)); arrive(cam, c, t, (1.8, -8.2, 2.3), (-.3, -10.3, 3.8), (0, 0, 2.2), (0, .3, 2.95), (0, 0, 2.2), lens=42.5, d=1.0)
    qm['z0'] = qm.location.z
    for g in C: g['z0'] = g.location.z
    return anim

def eis(c):
    plane(40, 40, M['marble'], (0, 0, 0)); plane(40, 24, mat('w', '#1b1b1f', 0, .6, bump=.35, bump_scale=6), (0, 2.5, 9), (rad(90), 0, 0)); vl = mat('sm', (.016, .014, .020), 0, .8, sheen=.8, bump=.2, bump_scale=70); podium(c); G = empty((-.72, -.20, PH)); box((1.75, 1.45, .62), M['black'], (0, 0, .33), bev=.10, seg=5, parent=G); box((1.52, 1.22, .10), vl, (0, 0, .64), bev=.05, parent=G); obj(tube([(x, y, .645) for x, y in round_rect(1.74, 1.44, .12)], .022, M['gold'], True, 8), parent=G); Ld = empty((0, .70, .66), G); box((1.75, .30, 1.45), M['black'], (0, .12, .72), bev=.10, seg=5, parent=Ld); box((1.50, .06, 1.20), vl, (0, -.04, .72), bev=.02, parent=Ld)
    R = empty((0, -.05, 1.28), G); ring(.50, .070, mat('wg', (.84, .85, .88), 1, .10), (0, 0, 0), R, 120, 20); ic = mat('dia', (.90, .95, 1), .92, .025, coat=1, emit=(.7, .85, 1), power=.05); d = obj(stone(ic, .40), (0, 0, .70), parent=R); [cyl(.028, .30, M['chrome'], (.25 * math.cos(a), .25 * math.sin(a), .62), (rad(14 * math.sin(a)) * -1, rad(14 * math.cos(a)), 0), n=10, parent=R) for a in (.8, 2.4, 3.9, 5.5)]; ms = stone(ic, .055)
    for a in np.linspace(.35, 2.79, 15):
        if abs(a - math.pi / 2) > .42: obj(ms, (.57 * math.cos(a), -.03, .57 * math.sin(a)), (0, math.pi / 2 - a, 0), parent=R); obj(ms, (.50 * math.cos(a), -.075, .50 * math.sin(a)), (rad(90), 0, 0), parent=R)
    gl = [(mat(f'gz{i}', (0, 0, 0), emit=(.9, .95, 1), power=0), p) for i, p in enumerate(((.15, -.42, .86), (-.24, -.36, .74), (.02, -.45, .62)))]; GZ = []
    for m, p in gl: o = outline([(.20 * (1 if k % 2 == 0 else .07) * math.sin(TAU * k / 8), .20 * (1 if k % 2 == 0 else .07) * math.cos(TAU * k / 8)) for k in range(8)], .004, m, 0); o.parent = R; o.location = p; GZ.append((o, m))
    gn = mat('gn', (.020, .070, .022), 0, .5); pt = mat('pt', (.26, .004, .008), 0, .5, sheen=.12); V = empty((1.45, .15, PH)); V2 = empty((0, 0, 0), V); V2.scale = (-1, 1, 1); obj(lathe([(0, .02), (.24, .02), (.28, .08), (.30, .5), (.20, .95), (.13, 1.15), (.18, 1.28), (.165, 1.28), (.115, 1.15)], M['dark'], 64, angle=50), parent=V); obj(tube([(.18 * math.cos(a), .18 * math.sin(a), 1.28) for a in np.linspace(0, TAU, 60, endpoint=False)], .018, M['gold'], True, 8), parent=V); hd, st, bend = rose_flower(pt, gn, 1.35); hd.scale = (1.25,) * 3
    for o in (hd, st): o.parent = V2
    tb = c.w(9, 3); kk = lambda t: ease(prog(t, tb - .1, .95)); moving(st, lambda t: bend(.04 + .94 * kk(t))[0].reshape(-1, 3) + np.array((0, 0, .95))); rnd = random.Random(5); pm = surface([[(.14 * u * (1 - .5 * v * v), .05 * (u * u + v * v), .17 * v) for v in np.linspace(-1, 1, 9)] for u in np.linspace(-1, 1, 9)], pt); PF = [(obj(pm), tb + .25 + .13 * i, rnd.uniform(-.3, .3), rnd.uniform(0, 6)) for i in range(7)]
    w = rows(c, [(9, (0, 1), 1.0, (0, 2.38, 6.45), 4.0), (9, (2,), 1.9, (0, 2.38, 5.2), 3.7, (.45, .72, 1), 'steel', 1.3), (9, (3, 4), .8, (0, -1.16, .43), 3.5), (9, (5,), .95, (0, -2.45, .0, 1), 3.1, REDL, 'gold', .9)]); area((-5, -3, 6), (0, 0, 1), 1.2, 620, WARM, 6); area((5, -1, 4), (0, 0, 1), .8, 680, COLD, 6); area((0, -5, 9), (0, 0, 0), 3, 260, (1, .97, .95)); spot((-.7, -4, 6.8), (-.7, -.2, 2.4), 500, (.9, .95, 1), 22, .5, .1); cam = camera((0, -9, 3), (0, 0, 2), 44, 5); card(cam, .9)
    def anim(t):
        Ld.rotation_euler.x = rad(mix(88, -14, back(prog(t, -.15, .45), 1.1))); k = ease(prog(t, .0, .4)); R.location.z = mix(.75, 1.28, k); R.rotation_euler.z = rad(-35 + 55 * t)
        for i, (o, m) in enumerate(GZ): s = max(0, math.sin(t * 7 + i * 2.1)) ** 6 * (t > c.w(9, 2) - .1); o.scale = (max(.01, 1.5 * s),) * 3; o.rotation_euler = (0, t * 1.2, -R.rotation_euler.z); o.hide_render = s < .03; power(m, 8 * s)
        q, e, a = bend(.04 + .94 * kk(t)); hd.location = (e[0], 0, e[2] + .95); hd.rotation_euler = (0, a, 0)
        for o, tt, x, y in PF: l = t - tt; o.hide_render = l < 0; l = max(0, l); f = min(1, l / .75); o.location = (.66 + x * .8 + .15 * math.sin(l * 6 + y), .0 + x, PH + max(.03, 1.5 - 2.6 * f * f)); o.rotation_euler = (1.57 * f + (1 - f) * y, y * (1 - f), y)
        w(t, c.kick(t)); arrive(cam, c, t, (-1.7, -7.8, 2.2), (.3, -10.2, 3.9), (0, 0, 2.2), (.0, .3, 2.95), (-.3, -.3, 2.2), lens=43, d=.9)
    return anim

def kleid(c):
    plane(40, 40, M['marble'], (0, 0, 0)); plane(40, 24, mat('w', '#1c1818', 0, .6, bump=.35, bump_scale=6), (0, 2.3, 9), (rad(90), 0, 0)); rs = mat('seide', (.34, .006, .010), .12, .30, sheen=.7, coat=.2, bump=.06, bump_scale=90); R, o, at = dress(rs, M['gold'], mat('puppe', (.05, .045, .04), 0, .6, bump=.3, bump_scale=90), 1.85); podium(c); R.location = (0, .1, 1.90 + PH); moving(o, lambda t: at(t).reshape(-1, 3)); obj(lathe([(0, 0), (.62, 0), (.62, .05), (.10, .12), (.05, .25), (.05, .6), (0, .6)], M['gold'], 64), (0, .1, PH))
    sk = mat('tuch', (.86, .62, .30), .35, .30, sheen=.8, bump=.05, bump_scale=80); U, V = np.linspace(0, 1, 120), np.linspace(-1, 1, 18); uu, vv = np.meshgrid(U, V, indexing='ij')
    def scarf(t, q): # starts at the neck, flows out to one side
        x = q * (.10 + .10 * np.sin(np.minimum(uu * 9, 1.57)) + 1.9 * uu ** 1.15); z = 3.56 + .05 - 1.35 * uu + .55 * uu ** 2 + (.16 * np.sin(uu * 9 - t * 6.5 + q) + .08 * np.sin(uu * 17 - t * 9)) * uu; w_ = .10 + .24 * uu ** .6; y = -.16 - .25 * uu + .22 * np.sin(uu * 7 - t * 5.5 + 1.3 * q) * uu + .05 * np.sin(vv * 4 + uu * 12) * uu; return np.stack([x, y + .03 * vv, z + vv * w_ * (1 + .12 * np.sin(uu * 11 - t * 5))], -1).reshape(-1, 3)
    for q in (-1, 1): s = obj(surface(scarf(0, q).reshape(120, 18, 3), sk), (0, 0, PH)); moving(s, lambda t, q=q: scarf(t, q))
    nk = np.linspace(0, TAU, 60, endpoint=False); obj(tube([(.17 * math.cos(a), .1 + .13 * math.sin(a), 3.56 + PH + .03 * math.sin(2 * a)) for a in nk], .065, sk, True, 12)); w = rows(c, [(10, (0, 1), .9, (0, 2.16, 7.1), 3.8), (10, (2, 3), 1.15, (0, 2.16, 6.05), 4.9, REDL, 'gold', .95), (10, (4, 5), .8, (0, -1.16, .43), 3.5), (10, (6,), .95, (0, -2.35, .0, 1), 3.35, GOLDL)]); area((-5, -3, 6), (0, 0, 2), 1.2, 700, WARM, 6); area((5, -1, 4), (0, 0, 2), .8, 660, COLD, 6); area((0, -5, 9), (0, 0, 1), 3, 260, (1, .95, .88)); cam = camera((0, -9, 3), (0, 0, 2), 44, 5); card(cam, .7)
    def anim(t): R.rotation_euler.z = rad(-22 + 24 * t / c.len); w(t, c.kick(t)); arrive(cam, c, t, (1.9, -7.9, 2.0), (-.3, -10.7, 3.9), (0, 0, 2.6), (0, .3, 3.35), (0, -.3, 2.8), lens=41.5, d=1.0)
    return anim

def room(c):
    wl = mat('w', '#171416', 0, .6, bump=.4, bump_scale=6); W0, H0 = 1.18, 3.9; y = 1.2
    for s, l in (((10, .4, 8), (0, y + .2, H0 + 4)), ((5, .4, H0), (-W0 - 2.5, y + .2, H0 / 2)), ((5, .4, H0), (W0 + 2.5, y + .2, H0 / 2))): box(s, wl, l, bev=0)
    plane(40, 40, M['marble'], (0, 0, 0)); g = M['gold']; [box((.13, .5, H0 + .1), g, (q * (W0 + .05), y + .1, H0 / 2), bev=.03) for q in (-1, 1)]; box((2 * W0 + .23, .5, .13), g, (0, y + .1, H0 + .04), bev=.03); rl = mat('rl', (.12, .006, .008), 0, .8); box((6, .1, 6), mat('inn', (.16, .020, .014), 0, .7, emit=(1, .12, .03), power=.16), (0, y + 4.6, 3), bev=0); nh = mat('neon', (0, 0, 0), emit=ROSE, power=6); obj(tube([(.95 * math.sin(a) ** 3, y + 4.3, 2.5 + .95 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in np.linspace(0, TAU, 100, endpoint=False)], .055, nh, True, 12)); point((0, y + 3.2, 2.5), 90, (1, .10, .05), .4); lt = mat('pld', (.020, .018, .019), 0, .32, coat=.3, bump=.25, bump_scale=70); DR = []
    def leaf(q):
        h = empty((q * W0, y - .02, 0)); w_ = W0 - .01; n, m = 60, 190; X, Z = np.linspace(0, w_, n), np.linspace(.03, H0 - .03, m); k = 5.3; P = [[(-q * x, -.06 - .10 * (abs(math.cos((x * 1.0 + z) * k / 1.6)) * abs(math.cos((x - z) * k / 1.6))) ** .42 * min(1, 12 * min(x, w_ - x) + .05) * min(1, 12 * min(z, H0 - z)), z) for z in Z] for x in X]; obj(surface(P, lt, flip=q > 0), parent=h); box((w_, .08, H0 - .04), lt, (-q * w_ / 2, 0, H0 / 2), bev=.01, parent=h); s = math.pi * 1.6 / k / 2; b = bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=.032), g, 'kn', 180)
        for i in range(0, 12):
            for j in range(0, 30):
                x, z = i * s, j * s
                if (i + j) % 2 == 0 and False: pass
                if (i + j) % 2 == 1 and .05 < x < w_ - .05 and .1 < z < H0 - .1: obj(b, (-q * x, -.075, z), parent=h)
        cyl(.035, 1.1, g, (-q * (w_ - .14), -.26, 1.75), n=20, parent=h); [cyl(.022, .2, g, (-q * (w_ - .14), -.16, zz), (rad(90), 0, 0), n=12, parent=h) for zz in (1.3, 2.2)]; return h
    DR = [(leaf(q), q) for q in (-1, 1)]; sp = spot((0, y + 2.5, 3.2), (0, -1.5, 0), 0, (1, .35, .12), 80, .7, .3); cd = mat('kordel', (.26, .006, .010), 0, .6, sheen=.9, bump=.8, bump_scale=40, stretch=(5, 1, 1)); rp = []
    for x in (-1.72, 1.72): obj(lathe([(0, 0), (.26, 0), (.27, .05), (.10, .10), (.045, .16), (.045, 1.12), (.085, 1.15), (.085, 1.24), (.03, 1.28), (.09, 1.36), (.06, 1.46), (0, 1.48)], g, 48, angle=50), (x, -.75, 0))
    def rope(t): u = ease(prog(t, c.w(11, 5) - .25, .3)); return u
    A = np.linspace(0, TAU, 14, endpoint=False); U = np.linspace(0, 1, 60)
    def rp_(t):
        k = rope(t); f = np.array([ease((u - .22) / .78) for u in U]); x = (1 - k) * (-1.62 + 3.24 * U) + k * (-1.62 + .10 * np.sin(U * 3) + .9 * f); z = (1 - k) * (1.12 - 1.68 * U * (1 - U)) + k * (.07 + 1.05 * np.clip(1 - U / .36, 0, 1) ** 1.25); yy = -.75 + k * (-.25 * f + .10 * np.sin(U * 12) * f); C = np.stack([x, yy, z], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n1 = np.cross(T, (0, 1, 0)); n1 /= np.linalg.norm(n1, axis=1)[:, None] + 1e-9; n2 = np.cross(T, n1); return (C[:, None] + .062 * (n1[:, None] * np.cos(A)[:, None] + n2[:, None] * np.sin(A)[:, None])).reshape(-1, 3)
    ro = obj(surface(rp_(0).reshape(60, 14, 3), cd, closed_v=True)); moving(ro, rp_); box((3.9, .14, 1.0), M['black'], (0, y - .12, 4.78), bev=.05); obj(tube([(x_, y - .20, z_ + 4.78) for x_, z_ in round_rect(3.76, .86, .05)], .018, g, True, 8)); w = rows(c, [(11, (0, 1, 2), 1.0, (0, y - .12, 6.45), 4.1), (11, (3, 4), .75, (0, y - .12, 5.68), 2.2), (11, (5,), 1.0, (0, y - .24, 4.78), 3.3, REDL, 'gold', .9), (11, (6,), 1.1, (0, -2.1, .0, 1), 2.9, GOLDL)]); area((-5, -3, 6), (0, 0, 2), 1.2, 560, WARM, 6); area((5, -1, 4), (0, 0, 2), .8, 480, COLD, 6); area((0, -5, 9), (0, 0, 1), 3, 200, (1, .95, .88)); cam = camera((0, -9, 3), (0, 0, 2), 44, 5); card(cam, .7); to = c.w(11, 5) - .12
    def anim(t):
        k = ease(prog(t, to - .05, .55))
        for h, q in DR: h.rotation_euler.z = q * rad(-62) * k * -1 * -1
        sp.data.energy = 1100 * k; w(t, c.kick(t)); arrive(cam, c, t, (-1.8, -8.2, 2.0), (.25, -10.6, 3.4), (0, 0, 2.4), (0, .5, 3.1), (0, 0, 2), lens=41.5, d=1.0)
    return anim

def tresor(c):
    st = mat('bst', (.10, .105, .115), 1, .36, rough_var=.1, rough_scale=6, bump=.15, bump_scale=8, stretch=(1, 1, 30)); R = 1.42; z0 = .02; hole = ring_pts(R * 1.02, 120); o = outline([(-4, -6), (4, -6), (4, 6), (-4, 6)], .7, st, 0, holes=[hole]); o.location = (0, .45, z0); ring(R * 1.10, .085, M['gold'], (0, .08, z0), None, 140, 14); ring(R * 1.24, .03, M['dark'], (0, .09, z0), None, 140, 8)
    for i in range(20): a = TAU * i / 20; cyl(.06, .07, M['steel'], (R * 1.36 * math.cos(a), .08, z0 + R * 1.36 * math.sin(a)), (rad(90), 0, 0), n=6, bev=.012) if abs(math.cos(a)) * R * 1.36 < 2.1 else None
    h, wl, B = vault_door(M['dark'], M['gold'], M['black'], R); h.location = (-R * 1.12, -.02, z0); [cyl(.13, .62, M['steel'], (-R * 1.12 - .02, -.10, z0 + q * .62), n=32, bev=.03) for q in (-1, 1)]; inn_ = mat('kammer', (.10, .055, .02), .8, .4); obj(lathe([(R * 1.02, 0), (R * 1.02, 3.0), (0, 3.0)], inn_, 96, angle=40), (0, .2, z0), (rad(-90), 0, 0)); hg = mat('hg', (.93, .55, .16), 1, .14, rough_var=.04, emit=(1, .4, .06), power=.06); H = obj(heart3(hg, .78, .46), (0, 1.25, z0 + .05)); pl = [point((x, .75, z0 + z), 0, (1, .55, .20), .25) for x, z in ((-.9, .8), (.9, .8), (0, -1.05))]
    bm_ = bar(M['gold'], .62); [obj(bm_, (x, 1.25 + (j % 2) * .1, z0 - R * .98 + .02 + .13 * j), (0, 0, rad(8 * (j - 1)))) for j, xs in enumerate(((-.66, 0, .66), (-.33, .33))) for x in xs]; z = c.s(12, 5); w = rows(c, [(12, (0, 1, 2), 1.0, (0, .02, 3.08), 3.85), (12, (3,), .9, (0, .02, 2.22), 2.6), (12, (4,), .9, (0, .02, -2.16), 2.2), (12, (5,), 1.15, (0, .02, -3.06), 3.85, GOLDL)]); lights(460, 380, 150); cam = camera((0, -10, 0), (0, 0, 0), 50, 5); card(cam, .8); t0 = c.w(12, 2)
    def anim(t):
        s = ease(prog(t, .0, .62)); wl.rotation_euler.y = rad(430) * s; k = ease(prog(t, t0 - .12, .75)); h.rotation_euler.z = rad(-118) * k
        for i, b in enumerate(B): a = TAU * i / 12; r = R * (.96 - .13 * ease(prog(t, .25, .35))); b.location = (r * math.cos(a), .24, r * math.sin(a))
        for p in pl: p.data.energy = 130 * k * (1 + .5 * c.kick(t))
        H.scale = (1 + .09 * c.kick(t, 7),) * 3; H.rotation_euler = (0, 0, rad(22 * math.sin(t * 2.2))); w(t, c.kick(t)); q = ease(t / 2.3); cam_to(cam, (mix(-1.5, .25, q), mix(-7.6, -10.3, out(t / .9)) + .7 * ease(prog(t, t0 + .5, 1)), mix(-.7, 0, q)), (0, 0, mix(-.2, 0, q)), (0, .3, 0), lens=49 + 2.4 * c.kick(t))
    return anim

SHOTS = [(3.45, planet_), (5.30, telefon), (7.22, wuerfel), (9.10, herz), (10.18, schach), (11.22, schloss), (12.98, narben), (14.98, meter), (16.95, sofa), (19.20, eis), (20.90, kleid), (22.92, room), (24.84, tresor)]
