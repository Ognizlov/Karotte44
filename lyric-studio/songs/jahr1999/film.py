"""3D film for "jahr1999": a winter night at the turn of the millennium, one real object for every line."""
from stage import *
from things3 import *

START, END = 0.0, 30.1
FIX = []
KICKS = [round(12.7 + .483 * i, 3) for i in range(-26, 37)]
NIGHT = (.006, .009, .020)

def skyline(y, n=13, z=-3, lo=5, hi=11, seed=9, step=2.4, p=.4, power_=.9):
    rnd = random.Random(seed); dk = mat('dk', (.050, .055, .075), 0, .7)
    for i in range(n): x, yy, h, w = (i - (n - 1) / 2) * step + rnd.uniform(-.4, .4), y + rnd.uniform(0, 4), rnd.uniform(lo, hi), step * rnd.uniform(.8, 1.02); box((w, 2.5, h), dk, (x, yy, z + h / 2), bev=0); obj(window_wall(w * .9, h * .96, max(4, round(w / .27)), round(h / .40), seed * 10 + i, p, .42, power_), (x, yy - 1.27, z + .1))

def winter(c):
    world(NIGHT, 1); sn = snow_mat(); g, _ = snow_ground(26, 30, sn, (0, 9, 0), .11, .09); stp = []; rnd = random.Random(2)
    for i, (y, h) in enumerate(((.0, .0), (1.5, 1.55), (3.0, 3.05))): # three snowed-in steps
        if i: box((4.9, 1.6, h), M['concrete'], (0, y + .55, h / 2), bev=.04)
        n = 90; P = [[(x, y - .30 + v * 1.68, h + .06 + .07 * (max(0, 1 - abs(2 * v - 1) ** 6) * max(0, 1 - abs(x / 2.5) ** 20)) ** .5 + .025 * noise.noise(Vector((x * 2.2, v * 3, i)))) for v in np.linspace(0, 1, 26)] for x in np.linspace(-2.5, 2.5, n)]
        if i: obj(surface(P, sn)); obj(tube([(x, y - .28, h + .05 - .05 * abs(noise.noise(Vector((x * 2.5, i, 1))))) for x in np.linspace(-2.48, 2.48, 80)], .075, sn, n=12))
    for x, y, h, s in ((-3.3, 6.5, 6.2, 1), (3.4, 7.2, 7.0, 2), (-5.6, 10, 7.5, 3), (5.9, 11, 8, 4), (0.4, 11.5, 8.6, 5)): f = fir(mat(f'fir{s}', (.006, .022, .014), 0, .8, bump=.6, bump_scale=30), sn, h, s); f.location = (x, y, -.1)
    for q in (-1, 1): l = street_lamp(3.3, 130, sn); l.location = (q * 1.78, -.55, 0)
    z = c.s(0, 2); W_ = [(sign(c.s(0, 0, 1), 1.0, (0, 2.72, 3.30), (1, .80, .55), 'gold', .2, fit=2.4, stand=True), -.2), (sign(z[:6] + '-', 1.25, (0, 1.18, 1.78), GOLDL, 'gold', .22, k=1.0, fit=3.5, stand=True), c.w(0, 2)), (sign(z[6:], 1.5, (0, -.15, .05), GOLDL, 'gold', .24, k=1.0, fit=2.5, stand=True), c.w(0, 2) + .25)]
    sf = snowfall(c, 9, 11, 7.5, (0, -.5, 0), 420, 1.0, .15, .018, k=.8); moon(2.4, .8).location = (-6.0, 46, 20); area((-6, -5, 7), (0, 1, 1.5), 2, 430, WARM, 6); area((6, -4, 6), (0, 1, 2), 2, 620, COLD, 7); area((0, 9, 9), (0, 2, 2), 3, 380, (.5, .68, 1)); cam = camera((0, -9, 2), (0, 0, 2), 42, 4.5); card(cam, .6)
    def anim(t):
        sf(t)
        for o, w in W_: lit(o, t - w, c.kick(t))
        arrive(cam, c, t, (-1.2, -7.9, 1.7), (.2, -9.3, 3.1), (0, 0, 1.7), (0, 1, 2.72), (0, 0, 1), lens=42, d=1.1)
    return anim

def page(month, num, seed):
    def make():
        w, h = 1000, 1120; im = Image.new('RGB', (w, h), (176, 164, 144)); a = np.asarray(im).astype(np.float32); a += np.random.default_rng(seed).normal(0, 3, (h, w, 1)); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rectangle([0, 0, w, 250], fill=(122, 10, 12)); d.text((w / 2, 128), month, font=font('wide', 104), fill=(235, 222, 196), anchor='mm'); d.text((w / 2, 640), num, font=font('wide', 560), fill=(20, 18, 18), anchor='mm'); d.rectangle([60, 985, w - 60, 991], fill=(122, 10, 12))
        for i in range(7): x = 120 + i * 127; d.ellipse([x - 26, 1018, x + 26, 1070], outline=(60, 50, 44), width=4); (i == seed % 7) and d.ellipse([x - 18, 1026, x + 18, 1062], fill=(122, 10, 12))
        return im
    return picture(f'page-{month}-{num}', make)

def kalender(c):
    back_wall(.55, '#1f1c1b', .5, 6); rbox(3.35, 4.1, .16, .16, mat('wood', (.05, .018, .010), 0, .3, coat=.6, rough_var=.1, bump=.2, bump_scale=10, stretch=(1, 1, 9)), (0, .38, -.35), .04); obj(tube([(x, .27, z - .35) for x, z in round_rect(3.18, 3.93, .14)], .035, M['gold'], True, 10)); w_, h_ = 2.62, 2.93; zt = 1.20
    box((w_ + .06, .34, .30), M['gold'], (0, .12, zt + .08), bev=.05); [cyl(.06, .04, M['steel'], (q * 1.1, -.07, zt + .08), (rad(90), 0, 0), bev=.01) for q in (-1, 1)]; box((w_, .30, h_), mat('block', (.55, .52, .46), 0, .8), (0, .14, zt - h_ / 2), bev=.01); pg = lambda mo, n, s: tex(mat(f'p{n}', (1, 1, 1), 0, .55), page(mo, n, s))
    U, V = np.linspace(0, 1, 9), np.linspace(0, 1, 40); uv = [(u, 1 - v) for u in U for v in V]
    def sheet(f, fall, y0, side):
        A = 2.7 * f; s = V * h_; phi = A * (V * .9 + .1) ** 1.2; dz = np.cumsum(np.concatenate([[0], np.cos(phi[1:]) * np.diff(s)])); dy = np.cumsum(np.concatenate([[0], np.sin(phi[1:]) * np.diff(s)])); P = np.zeros((len(U), len(V), 3)); P[..., 0] = (U[:, None] - .5) * w_; P[..., 1] = y0 - dy; P[..., 2] = zt - dz
        if fall > 0: r = Matrix.Rotation(side * 1.5 * fall, 3, 'Y') @ Matrix.Rotation(-1.2 * fall, 3, 'X'); o = np.array((0, y0, zt - 1.0)); P = (P - o) @ np.array(r).T + o + np.array((side * 2.6 * fall, -1.8 * fall, 1.1 * fall - 7.5 * fall * fall))
        return P.reshape(-1, 3)
    last = obj(surface(sheet(0, 0, -.02, 1).reshape(9, 40, 3), pg('DEZEMBER', '1', 3), uv=uv)); S_ = []; t1 = c.w(1, 1)
    for i, n in enumerate(('28', '29', '30')): o = obj(surface(sheet(0, 0, -.05 - .012 * (2 - i), 1).reshape(9, 40, 3), pg('NOVEMBER', n, i), uv=uv)); tt = t1 - .62 + .22 * i; sd = (1, -1, 1)[i]; y0 = -.05 - .012 * (2 - i); moving(o, lambda t, tt=tt, sd=sd, y0=y0: sheet(ease(prog(t, tt - .12, .28)), max(0, t - tt - .10), y0, sd))
    w = rows(c, [(1, (0,), 1.2, (0, .30, 2.65), 3.4), (1, (1,), 1.2, (0, .30, -2.95), 3.75, GOLDL)]); lights(330, 260, 90); cam = camera((0, -10, 0), (0, 0, 0), 50, 4); card(cam, .5)
    def anim(t): w(t, c.kick(t)); arrive(cam, c, t, (1.9, -7.0, 1.0), (-.25, -10.1, .1), (0, 0, .3), (0, 0, -.1), (0, 0, 0), d=.8)
    return anim

def fenster(c):
    world(NIGHT, 1); wl = mat('w', '#1d1b1d', 0, .65, bump=.45, bump_scale=6, bump_detail=10); X, Z0, Z1 = 1.16, -1.25, 1.55; zc = (Z0 + Z1) / 2
    for s, l in (((12, .5, 6), (0, .25, Z1 + 3)), ((12, .5, 6), (0, .25, Z0 - 3)), ((5, .5, Z1 - Z0), (-X - 2.5, .25, zc)), ((5, .5, Z1 - Z0), (X + 2.5, .25, zc))): box(s, wl, l, bev=0)
    wd = mat('wd', (.030, .028, .028), 0, .25, coat=.5, rough_var=.08); [box((.14, .62, Z1 - Z0 + .14), wd, (q * (X + .02), .2, zc), bev=.03) for q in (-1, 1)]; [box((2 * X + .2, .62, .14), wd, (0, .2, z), bev=.03) for z in (Z0, Z1)]; sn = snow_mat(); box((2 * X + .7, .62, .12), M['dark'], (0, -.10, Z0 - .08), bev=.03); gl = pane('glass'); WG = []
    for q in (-1, 1): # two casements hinged at the sides
        g = empty((q * (X - .06), -.02, zc)); h = Z1 - Z0 - .18; w_ = X - .08
        for a, b in (((.13, .09, h), (-q * .065, 0, 0)), ((.13, .09, h), (-q * (w_ - .065), 0, 0)), ((w_, .09, .13), (-q * w_ / 2, 0, h / 2 - .065)), ((w_, .09, .13), (-q * w_ / 2, 0, -h / 2 + .065)), ((w_, .06, .06), (-q * w_ / 2, 0, .30))): box(a, wd, b, bev=.015, parent=g)
        obj(tube([(-q * .10 - 0, -.055, -h / 2 + .10), (-q * (w_ - .10), -.055, -h / 2 + .10), (-q * (w_ - .10), -.055, h / 2 - .10), (-q * .10, -.055, h / 2 - .10)], .010, M['gold'], True, 6), parent=g); box((w_ - .2, .012, h - .2), gl, (-q * w_ / 2, 0, 0), bev=0, parent=g); cyl(.022, .16, M['gold'], (-q * (w_ - .065), -.10, -.05), (rad(90), 0, 0), n=16, parent=g); box((.035, .03, .26), M['gold'], (-q * (w_ - .065), -.18, -.13), bev=.01, parent=g); WG.append((g, q))
    dk = mat('dk', (.02, .022, .03), 0, .7); rnd = random.Random(4)
    skyline(20, 11, -7.5, 6.5, 11, 7, 1.9, .35, .9)
    for x, y, h, s in ((-1.3, 6.5, 4.6, 1), (1.6, 7.5, 5.2, 2)): f = fir(mat(f'fir{s}', (.006, .022, .014), 0, .8), sn, h, s); f.location = (x, y, -3.6)
    moon(1.5, .9).location = (2.6, 34, 5.2); obj(tube([(-X + .0, -.28, Z0 + .0), (X, -.28, Z0 + .0)], .07, sn, n=12)); cl = mat('samt', (.15, .008, .012), 0, .7, sheen=.9, bump=.15, bump_scale=70); obj(tube([(-2.3, -.42, Z1 + .32), (2.3, -.42, Z1 + .32)], .045, M['gold'], n=16)); [ball(.09, M['gold'], (q * 2.3, -.42, Z1 + .32)) for q in (-1, 1)]
    U, V = np.linspace(0, 1, 70), np.linspace(0, 1, 46); uu, vv = np.meshgrid(U, V, indexing='ij'); t1 = c.w(2, 3); top = Z1 + .28; ln = top - Z0 + .55
    def curtain(t, q):
        b = .12 + .10 * math.sin(t * 2.2 + q) + .95 * ease(prog(t, t1 - .1, .5)) * (1 + .22 * math.sin(t * 5.2 + q)); x = q * (2.12 - uu * (.62 + .10 * vv)) ; fold = .075 * np.sin(uu * 30 + 1.2 * np.sin(vv * 3 + t * 2.4)) * (.45 + .55 * vv); wv = .13 * np.sin(vv * 7 - t * 9 + uu * 3) * vv * min(1, b); P = np.stack([x + q * b * .30 * vv ** 2 * (.4 - uu) - q * b * .25 * uu * vv ** 2 + wv * .5, -.42 - fold - b * .95 * vv ** 1.7 * (.35 + .65 * uu) + wv, top - vv * ln + b * .42 * vv ** 2 * (.3 + .7 * uu) + .05 * b * np.sin(t * 8 + uu * 9) * vv], -1); return P.reshape(-1, 3)
    for q in (-1, 1): o = obj(surface(curtain(0, q).reshape(70, 46, 3), cl)); moving(o, lambda t, q=q: curtain(t, q))
    w = rows(c, [(2, (0, 1), .8, (0, -.02, 3.15), 2.3), (2, (2,), 1.15, (0, -.02, 2.32), 2.9, GOLDL), (2, (3, 4), .8, (0, -.02, -1.95), 3.5), (2, (5,), .62, (0, -.02, -2.55), 2.0), (2, (6,), 1.0, (0, -.02, -3.15), 3.5, GOLDL)]); s1 = snowfall(c, 8, 8, 7, (0, 5.0, -3.5), 260, 1.2, .5, .022, 1, .9); s2 = snowfall(c, 1.7, 2.6, 1.6, (-.2, -1.4, Z0 + .3), 110, .55, .25, .014, 2, .9)
    area((-5, -4, 4), (0, 0, 0), 1, 330, WARM, 7); area((5, -3, 1), (0, 0, 0), .8, 300, COLD, 7); area((0, 4, 3), (0, 0, 0), 2, 260, (.5, .68, 1)); area((0, -7, 4), (0, 0, 0), 3, 80, (1, .95, .9)); cam = camera((0, -10, 0), (0, 0, 0), 50, 4); card(cam, .45)
    def anim(t):
        k = ease(prog(t, t1 - .02, .30)); rt = .03 * abs(math.sin(t * 31)) * (t < t1) * ease(t / .8)
        for g, q in WG: g.rotation_euler.z = -q * (rad(66) * k + rad(5) * math.sin(t * 6 + q) * k + rt)
        s1(t); s2(t - t1 if t > t1 else -9); w(t, c.kick(t)); q = ease(t / 3.6); cam_to(cam, (mix(-1.3, .5, q), mix(-8.6, -10.4, out(t / 1.1)), mix(.9, -.1, q)), (0, 0, mix(.45, -.05, ease(t / 1.2))), (0, -.1, 0), lens=49 + 2 * c.kick(t))
    return anim

def jahr(c):
    bk = mat('lack', (.014, .013, .014), 0, .18, coat=.8, rough_var=.05); hw, hh = 1.86, .80; z0 = -.35; g = M['gold']
    for s, l in (((10, .5, 6), (0, .25, z0 + hh + 3)), ((10, .5, 6), (0, .25, z0 - hh - 3)), ((3, .5, 2 * hh), (-hw - 1.5, .25, z0)), ((3, .5, 2 * hh), (hw + 1.5, .25, z0))): box(s, bk, l, bev=0)
    obj(tube([(x, -.05, z + z0) for x, z in round_rect(2 * hw + .1, 2 * hh + .1, .06)], .07, g, True, 16)); box((4, .1, 2), M['black'], (0, 3.0, z0), bev=0); body = mat('dr', (.030, .030, .034), .6, .30, coat=.4); ink = mat('ink', (.62, .55, .42), 0, .4, emit=(1, .70, .36), power=.10); D_ = []; yr = c.s(3, 0); R = 2.05
    for i, ch in enumerate(yr): o, s = drum(R, .90, body, ink, int(ch), 1.15); o.location = ((i - 1.5) * .925, R + .18, z0); D_.append((o, s, int(ch), c.w(3, 0) + .02 + .30 * i))
    [box((.03, .1, 2 * hh), g, (q * .925, .12, z0), bev=.01) for q in (-1, 0, 1)]
    dl = dial(.98, mat('zf', (.012, .012, .014), 0, .25, coat=.5), g, ['12'] + [str(i) for i in range(1, 12)] + [''], 0, 360, 5, .74, .20, hot=mat('hot', (0, 0, 0), emit=REDL, power=2)); dl.location = (0, -.02, 2.15); n1, n2 = needle(.60, .05, g, g, dl), needle(.84, .035, g, g, dl, y=-.14); n3 = needle(.86, .014, mat('sec', (0, 0, 0), emit=REDL, power=3), g, dl, y=-.18)
    B = [mat(f'b{i}', (.3, .2, .1), 0, .2, emit=(1, .62, .26), power=.5) for i in range(3)]; bm_ = [bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.07), m, 'bulb', 180) for m in B]
    for r, z in enumerate((-1.62, -2.95)):
        for i in range(13): obj(bm_[(i + r) % 3], ((i - 6) * .285, -.06, z))
    rbox(3.5, 1.05, .12, .12, M['dark'], (0, -.02, -2.28), .03); obj(tube([(x, -.09, z - 2.28) for x, z in round_rect(3.36, .91, .10)], .022, g, True, 8)); pl = [cyl(.27, .12, g, ((i - 1) * 1.05, -.08, -2.28), (rad(90), 0, 0), bev=.03) for i in range(3)]; rd = mat('rd', (.3, .01, .01), 0, .2, coat=.6, emit=REDL, power=.6); K = [cyl(.20, .14, rd, ((i - 1) * 1.05, -.13, -2.28), (rad(90), 0, 0), bev=.03) for i in range(3)]
    area((0, -.1, z0 + hh - .05), (0, .6, z0), 3.4, 42, (1, .93, .82), .1); area((0, -.1, z0 - hh + .05), (0, .6, z0), 3.4, 24, (1, .85, .65), .1); lights(330, 300, 90); cam = camera((0, -10, 0), (0, 0, 0), 50, 4); card(cam, .6)
    def anim(t):
        fin = D_[-1][3]
        for o, s, d, tt in D_: l = t - tt; o.rotation_euler.x = -rad(36 * d) - 13 * max(0, -l) + (.07 * math.exp(-11 * l) * math.sin(30 * l) if l > 0 else 0); lit(s, l, .8 * c.kick(t))
        k = ease(prog(t, .2, fin)); n1.rotation_euler.y = rad(mix(-14, 0, k)); n2.rotation_euler.y = rad(mix(-168, 0, k)); n3.rotation_euler.y = rad(360 * t)
        for i, m in enumerate(B): power(m, 5 if int(t * (14 if t > fin else 7)) % 3 == i else .5)
        for i, o in enumerate(K): o.location.y = -.13 + .05 * pulse(t, [D_[i][3]], 9)
        power(rd, .6 + 3 * c.kick(t)); arrive(cam, c, t, (-1.9, -6.8, -.9), (.25, -10.1, .05), (0, 0, -.2), (0, 0, -.02), (0, .1, 0), d=.9, kick=2.6)
    return anim

def sanduhr(c):
    back_wall(1.3, '#1e1b1a', .5, 6); HB, zc = 1.28, .16; r = lambda z: .05 + .80 * np.sin(np.minimum(np.abs(z) / HB, 1) * math.pi * .64) ** 1.35; z = np.linspace(-HB, HB, 90); H = empty((0, -.35, zc)); H.scale = (.90,) * 3; obj(lathe([(float(a) + .035, float(b)) for a, b in zip(r(z), z)], pane('glas', (.97, .96, .93), 1.5, 1.3), 128, angle=180), parent=H); g = M['gold']
    for q in (-1, 1): obj(lathe([(0, q * (HB + .0)), (1.02, q * (HB + .0)), (1.08, q * (HB + .04)), (1.08, q * (HB + .10)), (1.0, q * (HB + .14)), (1.14, q * (HB + .18)), (1.14, q * (HB + .26)), (1.06, q * (HB + .30)), (0, q * (HB + .30))][::q], g, 96), parent=H)
    for i in range(3): a = TAU * i / 3 + rad(90); x, y = .98 * math.cos(a), .98 * math.sin(a); obj(lathe([(.05, -HB), (.07, -HB + .12), (.035, -.9), (.045, -.35), (.085, -.12), (.10, 0), (.085, .12), (.045, .35), (.035, .9), (.07, HB - .12), (.05, HB)], g, 24, angle=60), (x, y, 0), parent=H)
    sd = mat('sand', (.80, .42, .10), 0, .95, bump=1.0, bump_scale=110, bump_detail=3, emit=(1, .42, .06), power=.05); zz = np.linspace(.0, HB * .98, 400); vol = np.cumsum(r(zz) ** 2); vol /= vol[-1]; fill = .62; A = np.linspace(0, TAU, 72, endpoint=False); ca, sa = np.cos(A), np.sin(A); end = c.w(4, 4) + .12
    def upper(q): # q: how much is left
        h = float(np.interp(q * fill, vol, zz)); w_ = np.linspace(.0, max(h, .01), 26); rr = r(w_) * .97; top = np.linspace(1, 0, 14)[1:]; R_ = np.concatenate([rr, rr[-1] * top]); Z = np.concatenate([w_, w_[-1] - .30 * min(1, h) * rr[-1] * (1 - top)]); return np.stack([np.outer(ca, R_), np.outer(sa, R_), np.tile(np.maximum(Z, .0), (72, 1))], -1)
    def lower(q):
        h = float(np.interp(q * fill, vol[-1] - vol[::-1] + 0, zz)) * .92; w_ = np.linspace(0, max(h, .004), 26); rr = r(HB * .98 - w_) * .97; top = np.linspace(1, 0, 14)[1:]; R_ = np.concatenate([rr, rr[-1] * top]); Z = np.concatenate([w_, w_[-1] + .34 * min(1, q * 4) * rr[-1] * (1 - top)]) - HB * .985; return np.stack([np.outer(ca, R_), np.outer(sa, R_), np.tile(Z, (72, 1))], -1)
    left = lambda t: clamp((end - t) / (end + .55)); a = obj(surface(upper(1), sd, closed_u=True), parent=H); b = obj(surface(lower(.02), sd, closed_u=True), parent=H); moving(a, lambda t: upper(left(t)).reshape(-1, 3)); moving(b, lambda t: lower(1.02 - left(t)).reshape(-1, 3)); st = cyl(.020, HB, sd, (0, 0, -HB / 2), n=10, parent=H)
    j = c.s(4, 1); wl = [(sign(c.s(4, 0) + ' ' + j[:4] + '-', .9, (0, 1.16, 3.0), (1, .80, .55), 'gold', .2, fit=3.6), c.w(4, 0)), (sign(j[4:], 1.1, (0, 1.16, 2.15), GOLDL, 'gold', .2, k=.95, fit=3.5), c.w(4, 1) + .2)]; w = rows(c, [(4, (2, 3), .8, (0, 1.16, -2.28), 3.0), (4, (4,), 1.25, (0, 1.16, -3.12), 3.2, REDL)]); box((3, 1.9, .2), M['dark'], (0, .25, zc - HB * .9 - .37), bev=.05); area((-4.5, -3, 3.5), (0, 0, 0), 1, 420, WARM, 7); area((4.5, -2.5, .5), (0, 0, 0), .7, 340, COLD, 7); area((0, 1.0, 0), (0, -2, 0), 1.6, 30, (1, .6, .3)); area((0, -7, 5), (0, 0, 0), 4, 120, (1, .95, .88)); cam = camera((0, -10, 0), (0, 0, 0), 50, 4); card(cam, .5)
    def anim(t):
        for o, w0 in wl: lit(o, t - w0, c.kick(t))
        st.hide_render = t > end; w(t, c.kick(t)); H.rotation_euler.z = rad(10 * t); q = ease(t / c.len); cam_to(cam, (mix(-1.0, .6, q), mix(-8.8, -10.6, out(t / 1.0)), mix(.8, .0, q)), (0, 0, mix(.5, 0, ease(t / 1.0))), (0, -.4, 0), lens=49.5 + 2 * c.kick(t))
    return anim

def haus(c):
    world(NIGHT, 1); sn = snow_mat(); X, Y = np.meshgrid(np.linspace(-9, 9, 190), np.linspace(-9, 20, 300)); base = np.array([[.16 * noise.noise(Vector((x * .45, y * .45, 3))) * min(1, abs(x) / 1.5 + .25) for x in X[0]] for y in Y[:, 0]]) + .02 * np.sin(X * 3 + Y); steps = []
    nx, ny = 150, 330; x, y = np.meshgrid(np.linspace(-1.55, 1.55, nx), np.linspace(-8.5, 4.7, ny)); z_ = np.array([[.16 * noise.noise(Vector((a * .45, b * .45, 3))) * min(1, abs(a) / 1.5 + .25) for a in x[0]] for b in y[:, 0]]) + .02 * np.sin(x * 3 + y) + .012 - .16 * np.clip((np.abs(x) - 1.44) / .11, 0, 1)
    base[(np.abs(X) < 1.33) & (Y < 4.5) & (Y > -8.4)] -= .30; obj(surface(np.stack([X, Y, base], -1), sn))
    for i in range(17):
        for p, ox in ((0, -.52), (1, .50)): yy = -7.4 + i * .70 + .3 * p; s = 1 if i % 2 else -1; steps.append((foot(x, y, ox + s * .15 + .1 * math.sin(yy), yy, .1 * s, .58), -.55 + .085 * i + .04 * p))
    gr = obj(surface(np.stack([x, y, z_], -1), sn)); moving(gr, lambda t: np.stack([x, y, z_ - .13 * sum(f * ease(prog(t, tt, .07)) for f, tt in steps)], -1).reshape(-1, 3))
    br = mat('brick', (.055, .030, .024), 0, .8, bump=.6, bump_scale=18); yh = 6.4; hw = 2.25; box((2 * hw, 4, 3.0), br, (0, yh + 2, 1.5), bev=.02); o = outline([(-hw, 0), (hw, 0), (0, 1.75)], 4.0, br, 0); o.location = (0, yh + 2, 2.98)
    for q in (-1, 1): a = math.atan2(1.75, hw); l = math.hypot(1.75, hw) + .45; box((l, 4.6, .22), sn, (q * (hw / 2 + .10), yh + 1.95, 2.98 + .875 + .02), (0, q * a, 0), bev=.09, seg=4); box((l, 4.5, .10), M['dark'], (q * (hw / 2 + .08), yh + 1.95, 2.98 + .875 - .14), (0, q * a, 0), bev=.02)
    glow_ = mat('warm', (0, 0, 0), emit=(1, .50, .16), power=3.2); dr = mat('door', (.16, .02, .012), 0, .35, coat=.5); box((1.06, .10, 1.95), M['dark'], (0, yh - .02, .98), bev=.02); box((.90, .1, 1.82), glow_, (0, yh - .04, .93), bev=0); dg = empty((-.44, yh - .10, .93)); box((.88, .07, 1.80), dr, (.44, 0, 0), bev=.02, parent=dg); ball(.05, M['gold'], (.78, -.07, 0), 20, dg); ring(.22, .045, mat('kranz', (.02, .07, .03), 0, .8, bump=1, bump_scale=40), (.44, -.07, .42), dg, 60, 10); ball(.05, mat('schl', (.4, .01, .01), 0, .4), (.44, -.12, .21), 16, dg)
    for q in (-1, 1): box((.86, .10, 1.0), M['dark'], (q * 1.45, yh - .02, 1.45), bev=.02); box((.72, .1, .86), glow_, (q * 1.45, yh - .04, 1.45), bev=0); box((.04, .12, .86), M['dark'], (q * 1.45, yh - .06, 1.45), bev=0); box((.72, .12, .04), M['dark'], (q * 1.45, yh - .06, 1.5), bev=0); box((.94, .2, .09), sn, (q * 1.45, yh - .10, .95), bev=.04)
    dl = spot((0, yh - .2, 1.0), (0, 0, .1), 0, (1, .55, .22), 75, .8, .2); box((.5, .5, 1.3), br, (1.35, yh + 2.4, 4.6), bev=.02); box((.6, .6, .14), sn, (1.35, yh + 2.4, 5.3), bev=.06)
    for xx, yy, h, s in ((-4.0, 8, 6.0, 1), (4.2, 9, 7.0, 2), (-6.2, 13, 8, 3), (6.4, 12, 7, 4)): f = fir(mat(f'fir{s}', (.006, .022, .014), 0, .8, bump=.6, bump_scale=30), sn, h, s); f.location = (xx, yy, -.1)
    yb = yh + 2.1; [cyl(.05, 4.2, M['steel'], (q * 2.3, yb + .22, 5.9), n=12) for q in (-1, 0, 1)]; [box((5.9, .06, .06), M['steel'], (0, yb + .18, z), bev=.01) for z in (5.25, 6.45, 6.92, 7.8)]; w = rows(c, [(5, (0, 1, 2), 1.6, (0, yb, 7.35), 5.7), (5, (3, 4), 1.8, (0, yb, 5.85), 5.4, GOLDL)])
    sf = snowfall(c, 9, 13, 8, (0, 0, 0), 340, 1.0, .1, .019, k=.8); moon(2.2, .8).location = (-9, 50, 29); area((-6, -5, 7), (0, 1, 0), 2, 330, WARM, 6); area((6, -3, 6), (0, 1, 0), 2, 620, COLD, 7); area((-4, 0, 9), (0, yh, 5), 2, 620, (1, .9, .8)); cam = camera((0, -9, 2), (0, 0, 2), 42, 5.6); card(cam, .6); th = c.w(5, 4)
    def anim(t): k = ease(prog(t, th - .1, .35)); dg.rotation_euler.z = rad(-95) * k; dl.data.energy = 60 + 900 * k; power(glow_, 2.4 + 1.6 * k); sf(t); w(t, c.kick(t)); q = ease(t / c.len); cam_to(cam, (mix(1.3, -.2, q), mix(-9.2, -7.0, q), mix(1.5, 2.5, q)), (0, yh, mix(2.6, 3.35, q)), (0, 3, 1), lens=38 + 1.6 * c.kick(t))
    return anim

def burst(loc, R, col, n=90, seed=1, pw=7):
    """A firework: thin glowing rays. Returns set(t since the bang)."""
    rnd = np.random.default_rng(seed); d = rnd.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; sp = R * (.72 + .28 * rnd.random(n)); a = np.cross(d, (.3, .2, .9)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a); m = mat(f'fw{seed}', (0, 0, 0), emit=col, power=pw); F = []
    for i in range(n): o = i * 7; F += [(o + 0, o + 1, o + 2), (o + 1, o + 0, o + 3), (o + 2, o + 1, o + 3)] * 0 + [(o + 1 + k, o + 1 + (k + 1) % 3, o + 4 + (k + 1) % 3, o + 4 + k) for k in range(3)] + [(o + 0, o + 1 + (k + 1) % 3, o + 1 + k) for k in range(3)] + [(o + 4, o + 5, o + 6)]
    def at(t):
        t = max(0, t); h, q = 1 - math.exp(-3.4 * t), 1 - math.exp(-3.4 * max(0, t - .10)); w = R * .0075 * (1 if t > .01 else 0) * max(0, 1 - t / 1.9); V = np.zeros((n, 7, 3)); g = np.array((0, 0, -.9 * t * t)); H_, T_ = d * (sp * h)[:, None] + g, d * (sp * q * .96)[:, None] + g; V[:, 0] = T_
        for k in range(3): u = a * math.cos(TAU * k / 3) + b * math.sin(TAU * k / 3); V[:, 1 + k] = H_ * .75 + T_ * .25 + u * w * .8; V[:, 4 + k] = H_ + u * w
        return V.reshape(-1, 3)
    o = obj(mesh(at(.5), F, m, 'burst', 180), loc); return o, at, m

def millennium(c):
    world((.007, .008, .022), 1); skyline(16, 13, -5.2, 4, 8.5, 9, 2.0); wt = mat('wet', (.012, .013, .018), 0, .10, rough_var=.06, rough_scale=1.5, coat=1, bump=.25, bump_scale=3); plane(60, 30, wt, (0, 4, -4.6)); z = c.s(6, 0); bd = M['dark']; W_ = [sign(z[:6] + '-', 1.2, (0, 0, -.95), GOLDL, 'gold', .22, k=1.0, fit=3.6), sign(z[6:], 1.3, (0, 0, -2.0), GOLDL, 'gold', .22, k=1.0, fit=2.8)]
    for q in (-1, 1): box((.10, .10, 4.6), M['steel'], (q * 1.55, .28, -2.6), bev=.01)
    [box((3.9, .07, .07), M['steel'], (0, .20, zz), bev=.01) for zz in (-.62, -1.28, -1.68, -2.32)]; B = []
    for (x, y, z_), R, col, s, t0 in (((-1.5, 13, 3.2), 3.6, (1, .42, .08), 1, -.16), ((2.3, 14, 5.0), 4.4, (1, .05, .03), 2, .0), ((-.2, 12, 6.2), 3.6, (.45, .68, 1), 3, .14), ((3.2, 12, 1.6), 2.2, (1, .62, .25), 4, .30), ((-3.3, 15, 6.4), 3.2, (.2, 1, .4), 5, .38)): o, at, m = burst((x, y, z_), R, col, 110, s, 6); moving(o, lambda t, at=at, t0=t0: at(t - t0)); B.append((point((x, y - 1, z_), 0, col, .5), t0))
    area((-5, -4, 3), (0, 0, -1), 1.4, 420, WARM, 6); area((5, -3, 1), (0, 0, -1), 1, 420, COLD, 6); cam = camera((0, -10, 0), (0, 0, 0), 46, 5.6); card(cam, .6)
    def anim(t):
        for l, t0 in B: l.data.energy = 5000 * math.exp(-4 * (t - t0)) * (t > t0)
        for i, o in enumerate(W_): lit(o, t + .06 - .10 * i, c.kick(t))
        k = t / c.len; cam_to(cam, (mix(1.1, -.3, k), mix(-8.8, -10.3, out(k)), mix(-1.6, -.9, k)), (0, 4, mix(.3, .75, k)), (0, 0, -1.4), lens=42 + 2 * c.kick(t))
    return anim

def sohlen(c):
    back_wall(1.6, '#1d1c20', .5, 7); rb = mat('rb', (.040, .036, .034), 0, .55, bump=.25, bump_scale=70); ed = mat('ed', (.50, .47, .42), 0, .5, bump=.1, bump_scale=60); tr = mat('tr', (.075, .068, .062), 0, .5); S_ = []; wl = mat('wl', (.62, .58, .52), 0, .9, bump=1.0, bump_scale=55, stretch=(1, 1, .35), sheen=.4)
    for q in (-1, 1):
        o = sole(rb, ed, tr, (.03, .55, .25) if q > 0 else (-.02, .48, .29), 2.85, 3 + q); o.scale.x = q; ball(.34, wl, (.03 * q, .28, .52), 48, o, (1, .62, 1.1)); up = mat(f'up{q}', (.02, .02, .022), 0, .5, sheen=.3); b = box((.95, .8, 2.7), up, (.04, .72, -.05), bev=.35, seg=8, parent=o); S_.append((o, q))
    w = rows(c, [(7, (0,), 1.25, (0, 1.46, 3.0), 2.9, GOLDL), (7, (1, 2), .9, (0, 1.46, 2.12), 3.4), (7, (3,), .9, (0, 1.46, -2.30), 3.0), (7, (4,), 1.2, (0, 1.46, -3.15), 3.8, GOLDL)]); area((-4.5, -4, 3.5), (0, 0, 0), 1, 480, WARM, 7); area((4.5, -3, .5), (0, 0, 0), .7, 420, COLD, 7); area((0, -7, 5), (0, 0, 0), 3, 150, (1, .95, .88)); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, .5)
    def anim(t):
        for o, q in S_: k = back(prog(t, -.06 + .05 * (q > 0), .26), 1.3); p = c.kick(t - .02 * (q > 0), 7); o.location = (q * .80, mix(-3.2, -.55, k) - .22 * p, -.02 - mix(.4, 0, k)); o.rotation_euler = (rad(-7 + 8 * p), rad(q * (6 + 3 * math.sin(t * 2.6 + q))), rad(q * mix(14, -5, k)))
        w(t, c.kick(t)); arrive(cam, c, t, (-1.3, -8.0, -.6), (.3, -10.2, .05), (0, 0, .1), (0, 0, -.02), (0, -.6, 0), d=.7)
    return anim

def socken(c):
    back_wall(1.1, '#1c1b1f', .5, 7); rope = mat('rope', (.42, .33, .20), 0, .85, bump=.9, bump_scale=60, stretch=(1, 1, 5)); sag = lambda x: 1.42 - .16 * (1 - (x / 2.4) ** 2); obj(tube([(x, -.3, sag(x)) for x in np.linspace(-3.2, 3.2, 60)], .030, rope, n=10)); T = [-.2 if i == 0 else 0 for i in range(3)]; t1 = c.w(8, 1); PAL = (((.55, .52, .46), (.36, .014, .010)), ((.022, .022, .026), (.80, .44, .10)), ((.30, .012, .010), (.60, .56, .50))); G = []; pg = mat('pg', (.34, .20, .09), 0, .6, bump=.3, bump_scale=30, stretch=(6, 6, 1))
    for i, (a, b) in enumerate(PAL):
        x = (i - 1) * 1.17 - .30; g = empty((x, -.3, sag(x))); wl, bd = (mat(f's{i}{j}', cc, 0, .9, bump=1.0, bump_scale=48, stretch=(1, 1, .3), sheen=.5) for j, cc in enumerate((a, b)))
        for j in (1, 0): s = sock(wl, bd, 1.05); s.parent = g; s.location = (-.10 + .16 * j, .13 * j - .06, -.05 - .05 * j); s.rotation_euler.y = rad(3 - 6 * j)
        p = peg(pg, M['steel']); p.parent = g; p.location = (-.02, -.02, .02); G.append((g, t1 - .06 + .20 * i, i))
    w = rows(c, [(8, (0,), 1.0, (0, .96, 2.85), 3.7), (8, (1, 2), .95, (0, .96, -1.85), 3.5), (8, (3,), 1.3, (0, .96, -2.80), 3.6, GOLDL)]); area((-4.5, -4, 3.5), (0, 0, 0), 1, 430, WARM, 7); area((4.5, -3, .5), (0, 0, 0), .7, 380, COLD, 7); area((0, -7, 5), (0, 0, 0), 3, 130, (1, .95, .88)); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, .5)
    def anim(t):
        for g, tt, i in G: k = back(prog(t, tt, .22), 1.8); g.location.z = sag(g.location.x) + 3.6 * (1 - k); g.rotation_euler = (rad(16) * math.exp(-3 * max(0, t - tt)) * math.sin(11 * (t - tt)), rad(5 * math.sin(t * 4 + i)), rad(6 * math.sin(t * 3 + i * 2)))
        w(t, c.kick(t)); arrive(cam, c, t, (1.5, -7.9, .8), (-.25, -10.1, 0), (0, 0, .2), (0, 0, 0), (0, -.3, 0), d=.8)
    return anim

def hose(c):
    rib = mat('rib', (.24, .24, .26), 0, .9, bump=1.0, bump_scale=55, stretch=(1, .22, 1), col2=(.36, .36, .385), col_scale=60, sheen=.5); plane(9, 12, rib, (0, .55, -2), (rad(90), 0, 0)); sat = mat('satin', (.010, .011, .016), 0, .30, sheen=.6, bump=.12, bump_scale=120, coat=.15); st = mat('strp', (.62, .57, .48), 0, .45, sheen=.4); ch = M['gold']; zt, zb = 1.62, -4.2; U, V = np.linspace(0, 1, 56), np.linspace(0, 1, 120); uu, vv = np.meshgrid(U, V, indexing='ij'); nb = 9; ZB = [1.22 - .66 * i for i in range(nb)]; go = c.w(9, 1); rel = [go + .02 + .145 * i for i in range(nb)]; zz = zt + (zb - zt) * vv
    def gap(t, z): # how far the seam is open at height z
        p = np.interp(-z, [-zt] + [-a for a in ZB], [0] + [out(prog(t, r_, .34), 2) for r_ in rel]); return 1.72 * p * np.clip((zt - z) / .75, 0, 1) ** .7
    def cloth(t, q):
        g = gap(t, zz); x = (g + uu * (3.4 - g * .62)) * q - q * .07 * (q > 0) * 0; fold = .10 * np.sin(uu * (9 + 5 * g) + zz * .9 + q) * (.25 + .75 * np.clip(g, 0, 1)) + .05 * np.sin(zz * 2.2 + uu * 4 + t * 2) * np.clip(g, 0, 1); y = -.05 - .03 * (q > 0) - fold * .8 - .30 * np.exp(-uu * 9) * np.clip(g, 0, 1) - .10 * (1 - uu) ** 2; return np.stack([x - q * .0, y, zz], -1).reshape(-1, 3)
    for q in (-1, 1):
        me = surface(cloth(0, q).reshape(56, 120, 3), sat, flip=q > 0); me.materials.append(st); n = len(me.polygons); ui = np.repeat(np.arange(55), 119)[:n]; me.polygons.foreach_set('material_index', np.isin(ui, (5, 6, 10, 11)).astype(np.int32)); o = obj(me); moving(o, lambda t, q=q: cloth(t, q))
    B = []; bt = lathe([(0, .07), (.05, .07), (.075, .05), (.10, .055), (.115, .03), (.115, 0)], ch, 40); sk = lathe([(0, .02), (.05, .02), (.07, .05), (.105, .04), (.11, 0)], M['steel'], 40)
    for i, z in enumerate(ZB): B.append((obj(bt, (.10, -.3, z), (rad(90), 0, 0)), obj(sk, (-.1, -.3, z), (rad(90), 0, 0)), z, rel[i]))
    band = mat('band', (.013, .013, .016), 0, .7, bump=1.0, bump_scale=42, stretch=(1, .1, .04), sheen=.4); box((9, .55, 2.15), band, (0, -.02, 2.62), bev=.12, seg=5)
    w = rows(c, [(9, (0,), 1.15, (0, -.36, 3.12), 3.6, GOLDL), (9, (1,), 1.0, (0, -.36, 2.18), 3.75), (10, (0,), .8, (0, .42, .62), 2.9), (10, (1,), 1.35, (0, .42, -.62), 2.9, GOLDL), (10, (2,), 1.0, (0, .42, -2.0), 3.1, GOLDL)]); area((-4.5, -4, 3.5), (0, 0, 0), 1, 420, WARM, 7); area((4.5, -3, .5), (0, 0, 0), .7, 420, COLD, 7); area((0, -7, 5), (0, 0, 0), 3, 130, (1, .95, .88)); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, .5)
    def anim(t):
        for a, b, z, r_ in B: g = float(gap(t, np.array(z))); p = math.exp(-9 * max(0, t - r_)) * (t > r_); y = -.20 - .30 * clamp(g); a.location = (g + .09, y - .25 * p, z); b.location = (-g - .09, y + .02, z); b.hide_render = t < r_
        w(t, c.kick(t)); k = ease(t / 1.6); q = ease(prog(t, go, 1.6)); cam_to(cam, (mix(1.7, -.35, k) + .3 * q, mix(-7.6, -10.2, out(t / 1.0)), mix(1.6, .0, k)), (0, 0, mix(1.4, 0, k)), (0, -.3, 0), lens=49.5 + 2 * c.kick(t))
    return anim

def main_(c):
    world((.006, .008, .020), 1); wt = mat('wet', (.010, .012, .018), 0, .07, rough_var=.05, rough_scale=1.2, coat=1, bump=.55, bump_scale=2.2, stretch=(1, 3, 1)); plane(90, 120, wt, (0, 40, -2.2)); skyline(30, 15, -2.4, 5, 10.5, 12, 2.7, .45, 1.0); st = mat('bst', (.10, .018, .014), .5, .4, rough_var=.1); by = 7.0
    box((16, 1.6, .24), st, (0, by, -.62), bev=.03); [box((16, .05, .05), M['gold'], (0, by + q * .82, -.46), bev=.01) for q in (-1, 1)]; arch = lambda x: 2.35 * (1 - (x / 4.3) ** 2)
    for y in (-.75, .75):
        obj(tube([(x, by + y, -.5 + arch(x)) for x in np.linspace(-4.3, 4.3, 70)], .105, st, n=12)); [cyl(.022, arch(x), M['steel'], (x, by + y, -.5 + arch(x) / 2), n=8) for x in np.arange(-3.9, 4, .6)]
    [box((.5, 2.0, 2.2), M['concrete'], (q * 4.4, by, -1.6), bev=.04) for q in (-1, 1)]; lm = mat('lm', (0, 0, 0), emit=(1, .58, .22), power=8)
    for x in np.arange(-3.6, 3.7, .9): ball(.05, lm, (x, by - .80, -.30), 12); cyl(.012, .22, M['dark'], (x, by - .80, -.42), n=6)
    z = c.s(11, 0); W_ = [(sign(z[:5] + '-', 1.25, (0, by - .2, 3.95), GOLDL, 'gold', .25, k=1.0, fit=4.9, stand=True), -.1), (sign(z[5:], 1.35, (0, by - .2, 2.18), GOLDL, 'gold', .25, k=1.0, fit=4.2, stand=True), .12)]; [cyl(.045, 3.5, M['steel'], (q * 1.6, by + .2, 3.4), n=10) for q in (-1, 1)]; [box((5.2, .07, .07), M['steel'], (0, by - .05, zz), bev=.01) for zz in (3.88, 2.12)]
    w = rows(c, [(11, (1, 2), 1.35, (0, .6, -2.05, 1), 3.5)]); pier = box((4.6, 1.6, .5), M['concrete'], (0, .9, -2.32), bev=.05); moon(2.0, .85).location = (-8, 60, 23); area((-6, -3, 6), (0, 4, 1), 2, 800, WARM, 7); area((6, -2, 4), (0, 4, 1), 1.6, 900, COLD, 7); area((0, -5, 5), (0, 1, -1), 2, 160, (1, .9, .8)); cam = camera((0, -9, 1), (0, 5, 1), 40, 5.6); card(cam, .6)
    def anim(t):
        for o, w0 in W_: lit(o, t - w0, c.kick(t))
        w(t, c.kick(t)); k = ease(t / c.len); cam_to(cam, (mix(-2.2, .3, k), mix(-7.2, -8.6, out(t / .9)), mix(-.5, .9, out(t / 1.0))), (0, 5, mix(.6, .78, k)), (0, 5, 1), lens=40 + 1.8 * c.kick(t))
    return anim

def rocks(c):
    plane(40, 40, M['marble'], (0, 0, 0)); plane(40, 24, mat('w', '#1d1a1a', 0, .6, bump=.35, bump_scale=6), (0, 2.6, 9), (rad(90), 0, 0)); gl = pane('gl', (.97, .98, 1), 1.5, 1.5); G = empty((-.72, -.55, 0)); R, H = .92, 1.95; obj(lathe([(0, .02), (R * .88, .02), (R * .93, .08), (R * 1.0, H), (R * .955, H + .02), (R * .89, .30), (0, .26)], gl, 128, angle=50), parent=G)
    for i in range(18): a = TAU * i / 18; obj(tube([((R * .915 + .065 * k) * math.cos(a + .28 * k), (R * .915 + .065 * k) * math.sin(a + .28 * k), .14 + 1.05 * k) for k in np.linspace(0, 1, 8)], .012, gl, n=6), parent=G)
    obj(tube([(R * .98 * math.cos(a), R * .98 * math.sin(a), H + .01) for a in np.linspace(0, TAU, 100, endpoint=False)], .030, M['gold'], True, 10), parent=G); lq = mat('lq', (.90, .50, .14), 0, .03, trans=.0, alpha=.34, coat=1, emit=(1, .45, .08), power=.05); L = obj(lathe([(0, 0), (R * .86, 0), (R * .895, .78), (0, .78)], lq, 96, angle=50), (0, 0, .29), parent=G); ic = mat('eis', (.72, .84, .96), 0, .10, alpha=.62, coat=1, rough_var=.08, bump=.5, bump_scale=5, emit=(.55, .75, 1), power=.05); rnd = random.Random(3); C = []; t1 = c.w(12, 3)
    for i, (x, y, z, s) in enumerate(((-.28, -.25, .66, .50), (.30, .05, .70, .52), (-.10, .32, 1.15, .48), (.22, -.30, 1.25, .50), (-.30, .02, 1.62, .46))): o = box((s, s, s), ic, (x, y, z), bev=.07, seg=5, parent=G); C.append((o, (x, y, z), t1 - .10 + .11 * i, [rnd.uniform(-.5, .5) for _ in range(3)]))
    dp = bm_mesh(lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.035), lq, 'drop', 180); DR = [(obj(dp, parent=G), rnd.uniform(0, TAU), rnd.uniform(.5, 1.5), rnd.uniform(2.2, 4.2), rnd.randrange(5)) for _ in range(44)]
    B = empty((1.02, .55, 0)); B.scale = (.88,) * 3; rb = .60; obj(lathe([(0, .02), (rb * .95, .02), (rb, .08), (rb, 2.35), (rb * .93, 2.62), (rb * .55, 2.92), (rb * .33, 3.10), (rb * .30, 3.60)], pane('fl', (.93, .97, .95), 1.5, 1.5), 96, angle=60), parent=B); obj(lathe([(0, .07), (rb * .93, .07), (rb * .95, 2.2), (0, 2.2)], mat('wod', (.75, .82, .85), 0, .03, alpha=.16, coat=1), 96, angle=60), parent=B); obj(lathe([(rb * .36, 3.5), (rb * .37, 3.95), (rb * .33, 4.0), (0, 4.0)], M['gold'], 64), parent=B)
    lb = mat('lb', (.018, .05, .028), 0, .45); a = np.linspace(-1.25, 1.25, 40) - math.pi / 2; obj(surface([[((rb + .012) * math.cos(x), (rb + .012) * math.sin(x), z) for z in np.linspace(.55, 2.05, 12)] for x in a], lb), parent=B)
    for z in (.62, 1.98): obj(tube([((rb + .02) * math.cos(x), (rb + .02) * math.sin(x), z) for x in a], .016, M['gold'], n=8), parent=B)
    st = outline([(.30 * (1 if k % 2 == 0 else .42) * math.sin(TAU * k / 10), .30 * (1 if k % 2 == 0 else .42) * math.cos(TAU * k / 10)) for k in range(10)], .03, M['gold'], .006); st.parent = B; st.location = (-.06, -rb - .05, 1.35)
    w = rows(c, [(12, (0, 1, 2), .95, (0, 2.48, 5.55), 4.4), (12, (3,), 1.55, (0, 2.48, 4.52), 4.3, GOLDL), (12, (4, 5), .9, (0, -2.25, .0, 1), 3.3, GOLDL)]); area((-5, -3, 6), (0, 0, 1), 1.2, 760, WARM, 6); area((5, -1, 4), (0, 0, 1), .8, 680, COLD, 6); area((0, 2.3, 1.8), (0, -3, 1.3), 2.6, 60, (1, .62, .30)); area((0, -5, 9), (0, 0, 0), 3, 200, (1, .95, .88)); cam = camera((0, -9, 3), (0, 0, 2), 44, 4.5); card(cam, .8)
    def anim(t):
        for o, p, tt, r_ in C: l = t - tt; h = 4.6 * (1 - inn(prog(t, tt - .30, .30), 1.7)); bob = .10 * math.exp(-3.5 * max(0, l)) * math.sin(13 * l) * (l > 0); o.hide_render = h > 4.5; o.location = (p[0], p[1], p[2] + h + bob); o.rotation_euler = [v * (1 + 2.2 * h) for v in r_]
        for o, a_, v, vz, i in DR: l = t - (t1 - .10 + .11 * i); o.hide_render = l < 0 or l > .9; l = max(0, l); o.location = (.25 * math.cos(a_) + v * math.cos(a_) * l, .25 * math.sin(a_) + v * math.sin(a_) * l, 1.1 + vz * l - 7 * l * l)
        L.scale.z = 1 + .05 * math.sin(t * 22) * math.exp(-2.5 * max(0, t - t1)) * (t > t1); w(t, c.kick(t)); arrive(cam, c, t, (-1.2, -9.0, 3.5), (.3, -9.9, 3.9), (0, 0, 2.15), (0, .2, 2.3), (0, -.5, 1.4), lens=42, d=1.0)
    return anim

def megafon(c):
    back_wall(2.2, '#1f1a1a', .5, 6); rd = mat('mrot', (.42, .014, .010), 0, .24, coat=.7, rough_var=.05); M_ = megaphone(rd, M['gold'], M['black']); M_.location = (.55, .75, .10); R_ = [(ring(1.0, .022, mat(f'rg{i}', (0, 0, 0), emit=(1, .30, .05), power=3), n=140), i) for i in range(4)]
    w = rows(c, [(13, (0, 1), 1.0, (0, 2.06, 3.45), 4.5), (13, (2,), 1.15, (0, -2.0, -2.25), 3.0, GOLDL)]); lights(480, 420, 160); cam = camera((0, -10, 0), (0, 0, 0), 46, 4.5); card(cam, .8); t1 = c.w(13, 1); d = Vector((-.52, -1, .06)).normalized(); q0 = Vector((0, -1, 0)).rotation_difference(d)
    def anim(t):
        sh = .03 * math.sin(t * 83) * (t > t1); M_.rotation_euler = (q0.to_matrix() @ Matrix.Rotation(sh, 3, 'Y')).to_euler(); M_.scale = (1.0 + .06 * c.kick(t),) * 3
        for o, i in R_: q = ((t - t1) * 1.7 - i / 4); k = q % 1; o.hide_render = q < 0 or t < t1; p = Vector(M_.location) + d * (1.95 + 1.5 * k); o.location = p; o.rotation_euler = q0.to_matrix().to_euler(); o.scale = (1.12 + .30 * k,) * 3; power(D.materials[o.data.materials[0].name], 3.2 * (1 - k) ** 1.2)
        w(t, c.kick(t)); arrive(cam, c, t, (-2.1, -8.2, -.8), (.3, -10.4, .15), (0, 0, .2), (0, 0, .1), (0, -1, 0), lens=46, d=.7, kick=4, roll=rad(-6)); cam.rotation_euler.rotate_axis('Z', rad(2.5) * math.sin(t * 4.5))
    return anim

def blocks(c):
    world((.006, .008, .020), 1); cn = mat('cn', (.050, .050, .058), 0, .7, bump=.35, bump_scale=3, rough_var=.1); sn = snow_mat(); g, _ = snow_ground(50, 40, sn, (0, 12, 0), .2, .18); nx, nz, w_, h_ = 9, 15, 7.6, 15.0; y0 = 12.0; box((w_, 3, h_ + .6), cn, (0, y0 + 1.55, h_ / 2), bev=.03); box((w_ + .3, 3.3, .25), sn, (0, y0 + 1.5, h_ + .42), bev=.10, seg=4); rnd = random.Random(7); on = []; dark_ = mat('wd', (.012, .014, .018), 0, .06, coat=1); gr = 12; W_ = [mat(f'wi{i}', (.012, .012, .014), 0, .2, emit=((1, .52, .18), (1, .62, .30), (.5, .7, 1))[i % 3], power=0) for i in range(gr)]; Q, I = [], []; cw, ch = w_ / nx, h_ / nz; skip = lambda z: 7.1 < z < 13.9
    for j in range(nz):
        for i in range(nx):
            x, z = -w_ / 2 + (i + .18) * cw, (j + .28) * ch; a, b = cw * .64, ch * .52; zc = z + b / 2
            if skip(zc): continue
            Q.append([(x, 0, z), (x + a, 0, z), (x + a, 0, z + b), (x, 0, z + b)]); I.append(rnd.randrange(gr) if rnd.random() < .72 else gr)
    obj(quads(Q, W_ + [dark_], I), (0, y0 - .02, 0)); dk = M['dark']
    for j in range(nz):
        if not skip((j + .5) * ch): [box((cw * .9, .5, .34), cn, (q * cw * 2, y0 - .25, j * ch + .18), bev=.02) for q in (-1, 1)]; box((w_, .10, .06), cn, (0, y0 - .05, j * ch + .04), bev=.01)
    bd = mat('bd', (.008, .008, .010), 0, .4); box((w_ - .1, .2, 6.5), bd, (0, y0 - .06, 10.5), bev=.03); z = c.s(14, 2); ws = [(sign(c.s(14, 0, 1), 1.5, (0, y0 - .35, 12.75), (1, .80, .55), 'gold', .35, .03, 1.6, fit=5.6), c.w(14, 0)), (sign(z[:8] + '-', 1.7, (0, y0 - .35, 10.55), GOLDL, 'gold', .35, .03, 1.1, fit=6.9), c.w(14, 2)), (sign(z[8:], 2.0, (0, y0 - .35, 8.35), GOLDL, 'gold', .35, .03, 1.1, fit=6.4), c.w(14, 2) + .22)]
    for q, s in ((-1, 41), (1, 42)): house(q * 8.6, y0 + 7, 6, 5, 18, cn, s, nx=8, p=.45, power_=.9); l = street_lamp(3.2, 200, sn); l.location = (q * 3.0, 6.5, 0)
    for x, y, h, s in ((-4.6, 8.5, 4.2, 1), (4.7, 9, 4.8, 2)): f = fir(mat(f'fir{s}', (.006, .022, .014), 0, .8), sn, h, s); f.location = (x, y, 0)
    sf = snowfall(c, 11, 14, 14, (0, 3, 0), 420, 1.3, .2, .030, k=.9); moon(2.6, .8).location = (-7, 60, 32); area((-7, 1, 15), (0, y0, 9), 3, 1500, WARM, 6); area((7, 1, 11), (0, y0, 9), 2, 1500, COLD, 6); area((0, -2, 9), (0, 8, 0), 4, 300, COLD); cam = camera((0, -6, 2), (0, 12, 8), 34, 8); card(cam, .5); ord_ = list(range(gr)); random.Random(3).shuffle(ord_)
    def anim(t):
        sf(t)
        for n, i in enumerate(ord_): tt = -.1 + n * .075; power(W_[i], 0 if t < tt else 1.3 * (1 + .5 * c.kick(t) + 1.2 * math.exp(-10 * (t - tt))))
        for o, w0 in ws: lit(o, t - w0, c.kick(t))
        k = t / c.len; cam_to(cam, (mix(1.4, -.4, k), mix(-9, -3.6, out(k, 2)), mix(1.2, 3.2, k)), (0, y0, mix(6.6, 8.3, out(k, 2))), (0, y0, 9), lens=34 + 2 * c.kick(t), roll=rad(mix(4, -1.5, k)))
    return anim

SHOTS = [(0.0, winter), (1.85, kalender), (3.42, fenster), (7.40, jahr), (9.68, sanduhr), (13.02, haus), (14.92, millennium), (15.60, sohlen), (18.02, socken), (19.40, hose), (23.38, main_), (24.98, rocks), (27.28, megafon), (28.64, blocks)]
