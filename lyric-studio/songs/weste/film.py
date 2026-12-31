"""3D film for "weste": black stone, steel and gold, one real object for every line."""
from kit import *
from things import *

START, END = 3.55, 17.46 # the end falls on the beat of the start, so the film loops
FIX = [(5, 6, 14.93), (5, 7, 15.16)]
KICKS = [3.42, 3.59, 4.334, 4.83, 5.574, 6.814, 7.564, 8.308, 8.804, 9.548, 10.788, 11.538, 12.282, 12.778, 13.522, 14.762, 15.512, 16.256, 16.752, 17.496, 18.736, 19.486, 20.23]

def pop(o, t, d=0.16, rise=0.0, base=None):
    """A word jumps to its size."""
    if 's0' not in o: o['s0'] = o.scale.x; o['z0'] = o.location.z
    k = back(prog(t, 0, d)); s = o['s0'] * max(0.001, k); o.scale = (s, s, s); o.location.z = o['z0'] - rise * (1 - k); o.hide_render = t < 0

def stairs(c):
    n, tr, ri, wd = 17, 1.5, 1.05, 7.0; stone = mat('stone', '#2b2a2c', 0, 0.42, rough_var=0.15, rough_scale=2, bump=0.12, bump_scale=30, col2='#201f22', col_scale=1.5); led = mat('led', (1, .6, .25), emit=(1.0, 0.50, 0.17), power=9)
    for i in range(n):
        box((wd, tr + 0.5, ri), stone, (0, i * tr + tr / 2 + 0.25, i * ri - ri / 2), bev=0.03); box((wd - 0.5, 0.05, 0.05), led, (0, i * tr - 0.045, i * ri - 0.115), bev=0.0)
        box((wd, 0.34, 0.09), stone, (0, i * tr + 0.03, i * ri - 0.045), bev=0.03)
    for q in (-1, 1):
        o = box((0.5, 40, 44), M['concrete'], (q * (wd / 2 + 0.25), 16, 8), bev=0)
        p = np.array([(q * (wd / 2 - 0.22), y, y * ri / tr + 1.55) for y in np.linspace(-6, n * tr, 60)]); obj(tube(p, 0.075, M['gold'], n=20))
    box((12, 0.5, 30), M['concrete'], (0, n * tr + 4, n * ri + 10), bev=0)
    box((wd, 14, 0.4), stone, (0, -6.9, -0.2 - ri), bev=0)
    L = [(0, 1, 1.5), (1, 2, 0.8), (2, 3, 1.5), (3, 4, 0.8), (4, 5, 1.5), (5, 6, 0.8), (6, 7, 1.5)]; ws = []
    for k, st, size in L:
        ws.append((sign(c.s(0, k), size, (0, st * tr + 0.42, st * ri), depth=0.3, bev=0.025, fit=4.3, stand=True), c.w(0, k) if k else -0.2))
    bag = mat('bag', (0.012, 0.012, 0.013), 0, 0.3, coat=0.3, rough_var=0.12, rough_scale=5, bump=0.35, bump_scale=7, bump_detail=3); sacks = []
    for x, st, r, t0, sd, yaw in ((-2.55, 2.0, 0.92, 0.10, 1, 20), (2.6, 4.0, 0.95, 0.48, 2, 100), (-2.6, 6.0, 0.95, 0.80, 3, 200), (2.45, 8.0, 1.0, 1.05, 4, 300)):
        s = sack(bag, M['gold'], r, sd); s.location = (x, st * tr + 0.95, st * ri); s.rotation_euler.z = rad(yaw); sacks.append((s, t0, st * ri))
    area((0, 4, 14), (0, 8, 5), 3, 900, WARM, 10); area((-3, -7, 8), (0, 5, 4), 5, 1500, (1, 0.86, 0.68), 5); area((3.2, 14, 16), (0, 8, 5), 1.2, 700, COLD, 8)
    top = area((0, n * tr + 3.4, n * ri + 3), (0, 0, 2), 5, 900, WARM, 6)
    cam = camera((0, -7, 3), (0, 3, 2), 28, 2.8); card(cam, 1.5, (1, .9, .75))
    keys = [(-0.1, 0.6), (0.24, 1.0), (0.48, 2.4), (0.93, 4.4), (1.27, 6.2), (1.5, 7.2)]
    def anim(t):
        u = float(np.interp(t, [k[0] for k in keys], [k[1] for k in keys])); hit = c.kick(t, 10)
        for o, w in ws: lit(o, t - w, hit)
        for s, t0, z in sacks:
            q = prog(t, t0 - 0.24, 0.24); land = t - t0; s.location.z = z + 9 * (1 - inn(q, 2)); sq = 0.16 * math.exp(-9 * land) * math.cos(26 * land) if land > 0 else -0.06; s.scale = (1 + sq * 0.6, 1 + sq * 0.6, 1 - sq); s.hide_render = q <= 0
        cam_to(cam, (0.5 * math.sin(t * 2), u * tr - 7.6 + 2.6 * (1 - out(prog(t, 0, .3))) * -1, u * ri + 3.5), (0, u * tr + 1.2, u * ri + 0.7), (0, u * tr + .4, u * ri + .5), roll=rad(1.4) * math.sin(t * 2.3), lens=28 + 1.4 * hit)
    return anim

def spine(c):
    bone = mat('bone', (0.80, 0.74, 0.64), 0, 0.30, coat=0.35, rough_var=0.12, rough_scale=5, bump=0.25, bump_scale=14, col2=(0.62, 0.52, 0.40), col_scale=3, sub=0.15)
    hot = mat('hot', (0.5, 0.02, 0.008), 0, 0.35, coat=0.6, emit=(1.0, 0.012, 0.004), power=0.5, bump=0.25, bump_scale=14); disc = mat('disc', (0.30, 0.25, 0.22), 0, 0.35, coat=0.5, sub=0.1)
    hotd = mat('hotd', (0.5, 0.05, 0.02), emit=(1.0, 0.06, 0.008), power=1); me = vertebra(bone); mh = me.copy(); mh.materials[0] = hot
    root = empty(); n, h = 14, 7; zh = (h - 4) * 0.80
    for i in range(n):
        z = (i - 4) * 0.80 - zh; bend = 0.45 * math.sin(z * 0.42 + 0.6); s = 1.0 - 0.03 * max(0, i - h); tilt = 0.45 * 0.42 * math.cos(z * 0.42 + 0.6)
        obj(mh if i == h else me, (0, bend, z), (-tilt, 0, 0), s, root)
        if i < n - 1: d = lathe([(0, -0.10), (0.50, -0.10), (0.585, -0.05), (0.60, 0), (0.585, 0.05), (0.50, 0.10), (0, 0.10)], hotd if i in (h - 1, h) else disc, 48, angle=180); obj(d, (0, bend + 0.55 * s + 0.4 * tilt, z + 0.40), (-tilt, 0, 0), (s, 0.78 * s, 1), root)
    white = (1, .93, .84); a = sign(c.s(0, 7)[:5], 1.75, (0, -2.1, -1.55), white, 'steel', 0.3, 0.025, 1.1, fit=3.25); b = sign(c.s(0, 7)[5:], 1.75, (0, -2.1, -2.62), white, 'steel', 0.3, 0.025, 1.1, fit=3.25); ah = sign(c.s(1, 0), 0.85, (0.92, -1.7, 1.75), (1, .012, .004), 'steel', 0.24, 0.02, 0.65)
    area((-4, -1.5, 3), (0, 0, 0), 1.2, 300, WARM, 7); area((4.5, 1.5, 1), (0, 0, 0), 0.8, 380, COLD, 8); area((0, -8, 5), (0, -2, -2), 5, 200, (1, 1, 1), 3); lamp = point((0.0, -0.95, 0.1), 60, RED, 0.25); area((0, 5, 4), (0, 0, 0), 5, 120, RED, 1)
    cam = camera((0, -11, 0), (0, 0, 0), 50, 2.8); card(cam, 0.8); t1, t2 = c.w(0, 7), c.w(1, 0)
    def anim(t):
        hit = max(pulse(t, [t1 + 0.05], 5), pulse(t, [t2], 6)); power(hot, 0.22 + 0.42 * hit); power(hotd, 0.5 + 2.4 * hit); lamp.data.energy = 4 + 20 * hit
        lit(a, t - t1); lit(b, t - t1 - 0.2); lit(ah, t - t2); root.rotation_euler = (0, 0.05 * spring(t - t1, 9, 7) + 0.07 * spring(t - t2, 9, 7), rad(mix(62, 16, out(prog(t, -0.05, 0.95), 2)))); root.location.x = -0.2
        cam_to(cam, (mix(0.8, 0.0, out(t / .9)), mix(-8.6, -10.4, out(t / .5)), mix(-.8, -.4, out(t / .6))), (0, 0, -0.75), (0, -1.3, -.6), roll=0.02 * hit * math.sin(t * 60), lens=48 + 2 * c.kick(t))
    return anim

def pray(c):
    wall = mat('wall', '#4a4b50', 0, 0.8, rough_var=0.1, bump=0.55, bump_scale=6, bump_detail=12, col2='#33343a', col_scale=1.3); plane(24, 24, wall, (0, 0.55, 0), (rad(90), 0, 0))
    amber = mat('amber', (0.42, 0.10, 0.012), 0, 0.10, coat=0.8, sub=0.35, col2=(0.16, 0.025, 0.004), col_scale=5); r = beads(amber, M['gold'], M['black'], 0.17, 1.72, 3.45, 32); r.location = (0, 0, 3.0)
    cyl(0.07, 1.7, M['gold'], (0, 0.0, 3.05), (0, rad(90), 0), bev=0.02); [cyl(0.16, 0.05, M['gold'], (q * 0.72, 0.52, 3.05), (rad(90), 0, 0), bev=0.015) for q in (-1, 1)]; [cyl(0.05, 0.55, M['gold'], (q * 0.72, 0.27, 3.05), (rad(90), 0, 0)) for q in (-1, 1)]
    a = sign(c.s(1, 1), 0.95, (0, 0.46, 1.0), fit=2.15, depth=0.16); b = sign(c.s(1, 2, 3, 4), 0.62, (0, 0.46, -2.55), fit=3.5, depth=0.16)
    sun = spot((-7, -13, 7.5), (0.1, 0.5, 0.0), 21000, (1, 0.66, 0.36), 26, 0.15, 0.05)
    for i in range(-5, 6): b_ = cyl(0.13, 12, M['dark'], (-3.4 + i * 0.52, -6.2, 3.6)); b_.visible_camera = b_.visible_glossy = False
    for z in (1.6, 4.0): b_ = box((8, 0.2, 0.22), M['dark'], (-3.4, -6.2, z), bev=0); b_.visible_camera = b_.visible_glossy = False
    area((4, -3, 3), (0, 0, 0), 1.5, 170, COLD, 5); cam = camera((0, -11, 0), (0, 0, 0), 50, 3.2); card(cam, 0.55)
    def anim(t):
        r.rotation_euler = (rad(1.2) * math.sin(t * 4), rad(7) * math.cos(t * 5.2 + .2) * math.exp(-t * .9), rad(8) * math.sin(t * 3)); lit(a, t - c.w(1, 1), c.kick(t)); lit(b, t - c.w(1, 2))
        cam_to(cam, (mix(-0.6, 0.2, ease(t / .8)), mix(-9.0, -10.6, out(t / .55)), mix(0.9, -0.1, out(t / .6))), (0, 0.2, mix(.7, -0.1, out(t / .5))), (0, 0, 0), lens=50 + 2.4 * c.kick(t))
    return anim

def door(c):
    paint = mat('paint', '#3a4148', 0.35, 0.42, rough_var=0.16, rough_scale=2.2, bump=0.22, bump_scale=24, col2='#2a2f35', col_scale=1.4); blk = mat('blk', (0.006, 0.006, 0.007), 0, 0.6, sheen=0.1); W2, T, B = 2.15, 3.6, -4.2; hw, h0, h1 = 1.3, 0.30, 1.75
    for sz, lo in (((W2 * 2, 0.3, T - h1), (0, 0, (T + h1) / 2)), ((W2 * 2, 0.3, h0 - B), (0, 0, (h0 + B) / 2)), ((W2 - hw, 0.3, h1 - h0), (-(W2 + hw) / 2, 0, (h0 + h1) / 2)), ((W2 - hw, 0.3, h1 - h0), ((W2 + hw) / 2, 0, (h0 + h1) / 2))): box(sz, paint, lo, bev=0)
    for sz, lo in (((hw * 2 + 0.5, 0.16, 0.2), (0, -0.18, h1 + 0.08)), ((hw * 2 + 0.5, 0.16, 0.2), (0, -0.18, h0 - 0.08)), ((0.2, 0.16, h1 - h0 + 0.1), (-hw - 0.13, -0.18, (h0 + h1) / 2)), ((0.2, 0.16, h1 - h0 + 0.1), (hw + 0.13, -0.18, (h0 + h1) / 2))): box(sz, M['steel'], lo, bev=0.025)
    for x in (-1.9, 1.9):
        for z in np.arange(B + 0.4, T, 0.62): ball(0.075, M['steel'], (x, -0.15, z), 20, scale=(1, 0.55, 1))
    for x in np.linspace(-hw + 0.42, hw - 0.42, 4): cyl(0.06, h1 - h0 + 0.1, M['steel'], (x, 0.0, (h0 + h1) / 2), n=24)
    wall = mat('w', '#17181b', 0, 0.8, bump=0.4, bump_scale=7); box((0.5, 0.8, 20), wall, (-W2 - 0.3, -0.1, 0), bev=0.02); box((0.5, 0.8, 20), wall, (W2 + 0.3, -0.1, 0), bev=0.02)
    hatch = box((hw * 2 + 0.1, 0.05, h1 - h0 + 0.08), M['dark'], (0, 0.09, (h0 + h1) / 2), bev=0.01)
    glow_ = mat('glow', (0, 0, 0), emit=(1, 0.50, 0.16), power=1.0); box((8, 0.6, 3), M['concrete'], (0, 0.1, T + 1.5), bev=0); plane(14, 12, glow_, (0, 5.2, 1), (rad(90), 0, 0)); g = guard(blk, M['gold']); g.scale = (0.84,) * 3; g.location = (0, 1.5, 1.20)
    side = spot((1.5, 4.5, 3.2), (0, -3, -1.5), 900, WARM, 60, 0.3, 0.05)
    a = sign(c.s(1, 5), 0.42, (0, -0.22, 3.12)); b = sign(c.s(1, 6), 0.9, (0, -0.22, 2.45), (1, .012, .004), 'steel', fit=3.2, k=0.6); d = sign(c.s(1, 7), 0.9, (0, -0.22, -0.35), fit=3.3); e = sign(c.s(1, 8), 1.05, (0, -0.22, -1.32), fit=3.0)
    box((0.62, 0.12, 0.9), M['steel'], (1.35, -0.2, -2.35), bev=0.05); cyl(0.13, 0.08, M['gold'], (1.35, -0.29, -2.3), (rad(90), 0, 0), bev=0.02); ring = empty((1.35, -0.62, -2.3)); k0 = key(M['gold'], 0.3); k0.rotation_euler = (rad(-90), 0, 0); k0.location = (1.35, -0.78, -2.3)
    ar = np.linspace(0, 2 * np.pi, 60, endpoint=False); obj(tube(np.stack([0 * ar, 0.27 * np.cos(ar), 0.27 * np.sin(ar) - 0.27], 1), 0.018, M['steel'], True, 10), (0, -0.17, -0.03), parent=ring); ks = []
    for i in range(4): k = key(M['steel'] if i % 2 else M['gold'], 0.5 + 0.06 * i); k.parent = ring; k.location = (0.05 * (i - 1.5), -0.17, -0.50); k.rotation_euler = (0, 0, rad(35 * i)); ks.append(k)
    area((-4, -6, 5), (0, 0, 0), 1.2, 260, COLD, 6); area((3, -7, -1), (0, 0, -1), 3, 90, WARM, 3); cam = camera((0, -11, 0), (0, 0, 0), 50, 3.2); card(cam, 0.6); t0 = c.w(1, 6) - 0.10
    def anim(t):
        q = out(prog(t, t0, 0.16)); hatch.location.x = -2.65 * q; side.data.energy = 900 * q; lit(a, t - c.w(1, 5)); lit(b, t - c.w(1, 6)); lit(d, t - c.w(1, 7)); lit(e, t - c.w(1, 8)); g.location.x = mix(0.5, 0, out(prog(t, t0, 0.35)))
        for i, k in enumerate(ks): k.rotation_euler.y = rad(16) * math.sin(t * 21 + i) * math.exp(-2.5 * t) + rad(5 * (i - 1.5)); k.rotation_euler.x = rad(9) * math.sin(t * 17 + i * 2) * math.exp(-2 * t)
        cam_to(cam, (mix(1.3, 0, out(t / .6)), mix(-8.0, -10.9, out(t / .5)), mix(0.9, 0.0, out(t / .55))), (0, 0, mix(1.2, -0.05, out(t / .45))), (0, -.2, .6), lens=50 + 2.6 * c.kick(t), roll=rad(0.6) * spring(t - t0, 8, 8))
    return anim

def cash(c):
    plane(40, 40, M['marble'], (0, 0, 0)); wall = mat('w', '#232123', 0, 0.62, rough_var=0.1, bump=0.3, bump_scale=8); plane(40, 20, wall, (0, 2.6, 8), (rad(90), 0, 0)); m = Money(); rnd = random.Random(7); L = []
    H = {(0, 1): 9, (1, 1): 7, (2, 1): 10, (0, 0): 5, (1, 0): 6, (2, 0): 4, (0, -1): 2, (1, -1): 3, (2, -1): 1}
    for lay in range(10):
        for (ix, iy), n_ in H.items():
            if lay < n_: L.append((((ix - 1) * 1.57 + rnd.gauss(0, .025), 0.4 + iy * 0.86 + rnd.gauss(0, .02), lay * 0.182), rnd.gauss(0, .035) + (math.pi if rnd.random() < .5 else 0), m.bundle(k=len(L))))
    a = sign(c.s(2, 0), 0.72, (0, 2.48, 5.35), depth=0.2); b = sign(c.s(2, 1), 1.2, (0.15, 2.48, 4.3), fit=4.15, depth=0.2); d = sign(c.s(2, 2), 0.72, (0, 2.48, 3.25), depth=0.2)
    area((-5, -3, 6), (0, 0, 1), 2, 420, WARM, 5); area((5, -1, 4), (0, 0, 1), 1, 260, COLD, 5); area((0, -2, 9), (0, 0.5, 0), 3, 300, (1, .9, .75)); cam = camera((0, -9, 3), (0, 0, 2), 40, 3.2); card(cam, 0.8); n = len(L)
    def anim(t):
        for i, ((x, y, z), rz, o) in enumerate(L):
            t1 = -0.36 + 0.72 * (i / n) ** 0.9; q = prog(t, t1 - 0.3, 0.3); o.location = (x, y, z + 8 * (1 - inn(q, 2)) + 0.05 * max(0, math.sin(prog(t, t1, .1) * math.pi)) * (q >= 1)); k = 1 - q; o.rotation_euler = (1.4 * k * math.sin(i * 2.1), 1.1 * k * math.cos(i * 1.7), rz + 1.5 * k)
        lit(a, t - c.w(2, 0)); lit(b, t - c.w(2, 1), c.kick(t)); lit(d, t - c.w(2, 2))
        cam_to(cam, (mix(-1.5, 0.45, ease(t / 1.0)), mix(-6.8, -8.6, out(t / .7)), mix(1.6, 3.3, out(t / .8))), (0, 1.0, mix(2.0, 2.6, out(t / .5))), (0, 0.6, 1.8), lens=42 + 2.2 * c.kick(t))
    return anim

def velcro(c):
    dark_ = mat('nylon', (0.016, 0.016, 0.018), 0, 0.6, sheen=0.3); back = mat('backing', (0.006, 0.006, 0.007), 0, 0.9); plane(12, 14, back, (0, 0, 0), (rad(90), 0, 0)); fuzz(dark_, 6.4, 10.4)
    rub = mat('rub', (0.014, 0.014, 0.015), 0, 0.42, bump=0.10, bump_scale=60); ivory = mat('ivory', (0.80, 0.72, 0.58), 0, 0.42); m = Money(); L = []
    for i, (x, z, rz, tt) in enumerate(((-0.55, -0.15, 8, -0.05), (0.55, -0.42, -7, 0.0), (0.0, 0.02, 2, c.w(2, 3)))): o = m.bundle(k=i); o.rotation_euler = (rad(90), rad(rz), 0); o.scale = (1.55,) * 3; L.append((o, x, z, tt, -0.10 - 0.27 * (i == 2)))
    P = [(patch(c.s(2, 3), 2.9, 0.95, 0.86, rub, ivory, (0, 0, 2.35)), c.w(2, 3), 3), (patch(c.s(2, 4, 5, 6), 2.7, 0.62, 0.5, rub, ivory, (0, 0, 1.38)), c.w(2, 4), -2)]
    web = mat('web', (0.022, 0.021, 0.022), 0, 0.5, sheen=0.2, bump=0.5, bump_scale=30, stretch=(6, 1, 1)); red = mat('gd', (0.86, 0.50, 0.12), 0.25, 0.32, coat=0.4); S1 = strap(c.s(2, 7), 6.2, 1.05, 1.0, web, red, 1); S2 = strap(c.s(2, 8), 6.2, 1.05, 0.51, web, red, -1); w1, w2 = c.w(2, 7), c.w(2, 8)
    for (s, l, fs, fl), z, tt in ((S1, -1.72, w1), (S2, -2.88, w2)):
        for o, f in ((s, fs), (l, fl)): o.location = (0, -0.05, z); moving(o, lambda t, f=f, tt=tt: f(inn(prog(t, tt - 0.12, 0.22), 1.4)))
    area((-5, -2.2, 4), (0, 0, 0), 1.2, 420, WARM, 6); area((5, -2.5, 1), (0, 0, -1), 0.8, 300, COLD, 7); area((0, -7, 6), (0, 0, 0), 4, 460, (1, .95, .88)); cam = camera((0, -10.5, 0), (0, 0, 0), 50, 4); card(cam, 0.8)
    def anim(t):
        for o, x, z, tt, y in L: q = inn(prog(t, tt - 0.16, 0.16), 2); o.location = (x, y - 6 * (1 - q), z)
        for o, tt, a in P: q = inn(prog(t, tt - 0.14, 0.14), 2); o.location.y = -0.10 - 5 * (1 - q); o.rotation_euler.y = rad(a + 25 * (1 - q)) * (0.5 + .5 * (1 - q))
        h = max(pulse(t, [w1 + .1, w2 + .1], 14), c.kick(t) * .7); cam_to(cam, (mix(-2.2, 0.4, out(t / 1.0)), -10.4 + 1.2 * (1 - out(t / .5)), mix(-0.6, -.1, t)), (0, 0, -0.35), (0, -.2, 0), lens=50 + 2.4 * h)
    return anim

def bells(c):
    wall = mat('w', '#3a3835', 0, 0.8, bump=0.6, bump_scale=9, bump_detail=12, col2='#2b2a28', col_scale=1.5); plane(20, 24, wall, (0, 0.12, 0), (rad(90), 0, 0)); br = mat('brushed', (0.52, 0.53, 0.55), 1, 0.30, bump=0.35, bump_scale=9, bump_detail=8, stretch=(1, 40, 90), rough_var=0.08, rough_scale=2)
    box((3.7, 0.22, 6.6), br, (0, 0, 0.35), bev=0.06, seg=5); [cyl(0.085, 0.05, M['steel'], (sx * 1.66, -0.125, 0.35 + sz * 3.1), (rad(90), 0, 0), bev=0.015) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(13):
        for j in range(6): cyl(0.042, 0.03, M['black'], (-1.42 + i * 0.135, -0.105, 2.65 + j * 0.135), (rad(90), 0, 0), n=16)
    cyl(0.34, 0.08, M['dark'], (1.12, -0.12, 2.98), (rad(90), 0, 0), bev=0.02); cyl(0.24, 0.05, M['black'], (1.12, -0.16, 2.98), (rad(90), 0, 0), bev=0.01); ball(0.16, M['black'], (1.12, -0.16, 2.98), 40, scale=(1, .55, 1))
    rows = []; T = [c.s(3, 0), c.s(3, 1), c.s(3, 2, 3), c.s(3, 4)]; TT = [c.w(3, 0), c.w(3, 1), c.w(3, 2), c.w(3, 4)]; glass = mat('acryl', (0, 0, 0), 0, 0.04, alpha=0.05); ink = mat('ink', (0.012, 0.010, 0.008), 0, 0.6)
    for i in range(4):
        z = 1.62 - i * 1.13; pap = mat(f'pap{i}', (0.62, 0.55, 0.42) if i != 3 else (0.66, 0.50, 0.24), 0, 0.7, emit=(1, 0.74, 0.42), power=0.0, bump=0.1, bump_scale=30); led = mat(f'led{i}', (0.05, .05, .05), emit=(1, 0.62, 0.25), power=0)
        box((2.62, 0.06, 0.86), M['dark'], (-0.36, -0.12, z), bev=0.02); box((2.46, 0.02, 0.70), pap, (-0.36, -0.150, z), bev=0.004); word(T[i], 0.62, ink, (-0.36, -0.163, z), depth=0.004, bev=0.0008, fit=2.2); box((2.50, 0.03, 0.74), glass, (-0.36, -0.20, z), bev=0.008)
        cyl(0.30, 0.10, M['steel'], (1.36, -0.13, z), (rad(90), 0, 0), bev=0.02); obj(tube([(0.235 * math.cos(a), 0, 0.235 * math.sin(a)) for a in np.linspace(0, 6.2832, 60, endpoint=False)], 0.024, led, True, 10), (1.36, -0.185, z)); b = cyl(0.19, 0.12, M['chrome'], (1.36, -0.19, z), (rad(90), 0, 0), bev=0.03); rows.append((pap, led, b, TT[i]))
    area((-4.5, -2.5, 5), (0, 0, 0), 1.0, 330, WARM, 7); area((5, -2.0, -1), (0, 0, 0), 0.7, 260, COLD, 7); area((0, -7, 4), (0, 0, 0), 4, 90, (1, .95, .88)); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.2); card(cam, 0.7)
    def anim(t):
        for pap, led, b, tt in rows: k = 0 if t < tt else 0.55 + 0.5 * math.exp(-8 * (t - tt)); power(pap, k); power(led, 3.2 * (t >= tt)); b.location.y = -0.19 + 0.07 * pulse(t, [tt], 12)
        cam_to(cam, (mix(-3.0, 0.6, out(t / 1.0)), mix(-7.2, -10.2, out(t / .7)), mix(1.4, 0.1, out(t / .8))), (0, 0, mix(1.0, -0.05, out(t / .7))), (0, -.2, mix(1.3, 0, t)), lens=50 + 2.4 * c.kick(t))
    return anim

def safe(c):
    wall = mat('paper', '#2c2320', 0, 0.75, col2='#241c1a', col_scale=2, bump=0.15, bump_scale=60); Y, w, h, x0, z0 = 0.35, 2.3, 2.45, 0.0, 0.45; hw, hh = w / 2, h / 2
    for sz, lo in (((16, 0.3, 12), (0, Y, z0 + hh + 6)), ((16, 0.3, 12), (0, Y, z0 - hh - 6)), ((8, 0.3, h), (-hw - 4, Y, z0)), ((8, 0.3, h), (hw + 4, Y, z0))): box(sz, wall, lo, bev=0)
    for i in range(-14, 15): box((0.05, 0.02, 24), M['goldrough'], (i * 0.5 + .25, Y - 0.155, 0), bev=0).hide_render = abs(i * .5 + .25) < hw
    inn_ = mat('inn', (0.05, 0.045, 0.04), 0.6, 0.45); box((w, 0.1, h), inn_, (0, Y + 2.2, z0), bev=0); [box((0.1, 2.3, h), M['steel'], (q * (hw + 0.0), Y + 1.05, z0), bev=0) for q in (-1, 1)]; [box((w, 2.3, 0.1), M['steel'], (0, Y + 1.05, z0 + q * hh), bev=0) for q in (-1, 1)]
    for sz, lo in (((w + .3, .12, .16), (0, Y - .18, z0 + hh)), ((w + .3, .12, .16), (0, Y - .18, z0 - hh)), ((.16, .12, h + .3), (-hw, Y - .18, z0)), ((.16, .12, h + .3), (hw, Y - .18, z0))): box(sz, M['steel'], lo, bev=0.03)
    b = bar(M['gold'], 1.04); rnd = random.Random(2); floor = z0 - hh + 0.05
    for l, row in enumerate((4, 3, 2, 1)):
        for d in range(2):
            for i in range(row): obj(b, ((i - (row - 1) / 2) * 0.555, Y + 0.62 + d * 1.07 + rnd.gauss(0, .015), floor + l * 0.211), (0, 0, rad(90) + rnd.gauss(0, .02)))
    inside = area((0, Y + 0.6, z0 + hh - 0.12), (0, Y + 0.9, z0 - hh), 1.6, 80, WARM, 0.8)
    door_ = empty((-hw - 0.55, Y - 0.32, z0)); f = empty((hw + 0.55, 0, 0), door_); frame(w, h, M['goldrough'], f); pic = tex(mat('pic', (1, 1, 1), 0, 0.42, bump=0.35, bump_scale=45, coat=0.25), landscape()); plane(w + .05, h + .05, pic, (0, -0.06, 0), (rad(90), 0, 0), f); box((w + 0.8, 0.05, h + 0.8), M['dark'], (0, 0.02, 0), bev=0, parent=f)
    a = sign(c.s(3, 5, 6, 7), 0.52, (0, Y - .27, 2.95), fit=3.2, depth=0.16); d = sign(c.s(3, 8), 0.8, (0, Y - .27, -1.95), fit=3.6, depth=0.16); e = sign(c.s(3, 9), 0.7, (0, Y - .27, -2.85), fit=2.9, depth=0.16)
    pl = spot((0.3, -3.5, 5.5), (0, 0.2, 0.2), 1500, WARM, 48, 0.8, 0.3); area((5, -4, 0), (0, 0, 0), 1, 150, COLD, 6); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.4); card(cam, 0.7); t1 = c.w(3, 8) - 0.20
    def anim(t):
        door_.rotation_euler.z = -rad(118) * ease(prog(t, t1, 0.36)); inside.data.energy = 25 + 130 * out(prog(t, t1, .2)); lit(a, t - c.w(3, 5)); lit(d, t - c.w(3, 8)); lit(e, t - c.w(3, 9), c.kick(t))
        cam_to(cam, (mix(2.2, 0.35, out(t / .9)), mix(-7.8, -10.3, out(t / .45)), mix(0.9, 0.25, out(t / .7))), (0, 0, mix(0.7, 0.05, out(t / .5))), (0, 0, .3), lens=50 + 2.4 * c.kick(t))
    return anim

def pendant(c):
    wall = mat('w', '#1b1b1e', 0, 0.55, bump=0.3, bump_scale=8); plane(30, 30, wall, (0, 1.3, 0), (rad(90), 0, 0)); g = M['gold']; piv = empty((0, 0, 4.6)); L = []; lk = cuban_link(g)
    for q in (-1, 1):
        s = np.linspace(0, 1, 80); P = np.stack([q * (1.10 + 1.55 * s ** 1.15), 0 * s + 0.05, -5.0 + 6.4 * s ** 0.95], 1); L += chain(P, g, 0.36, (0, -1, 0), piv, me=lk)
    pl = empty((0, 0, -5.35), piv); W2, H2 = 3.3, 1.35; o = outline(round_rect(W2, H2, 0.22), 0.26, g, 0.05, 4); o.parent = pl; blk = outline(round_rect(W2 - 0.46, H2 - 0.46, 0.10), 0.04, M['black'], 0.008); blk.parent = pl; blk.location = (0, -0.16, 0); I = ice(); stones_on(round_rect(W2 - 0.19, H2 - 0.19, 0.16), 0.07, I, pl, -0.185, 1); stones_on(round_rect(W2 - 0.44, H2 - 0.44, 0.09), 0.05, I, pl, -0.185, 2)
    gl = mat('goldlit', (0.95, 0.62, 0.22), 1, 0.22, emit=(1, 0.50, 0.12), power=0.22); word(c.s(4, 3), 0.92, gl, (0, -0.24, 0), depth=0.14, bev=0.022, fit=2.6, parent=pl)
    a = sign(c.s(4, 0, 1), 0.62, (0, 1.2, 2.75), fit=2.5, depth=0.16); a2 = sign(c.s(4, 2), 0.62, (0, 1.2, 1.98), fit=2.3, depth=0.16); b = sign(c.s(4, 4), 1.15, (0, 1.2, -2.5), fit=3.4, depth=0.2)
    area((-4.5, -3, 3), (0, 0, -.5), 1.0, 420, WARM, 7); area((4.5, -2.5, 0), (0, 0, -.5), 0.6, 420, COLD, 7); sw = area((0, -5, 6), (0, 0, -0.5), 1.0, 400, (1, .93, .82), 4); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.0); card(cam, 1.3, (1, .9, .74)); t1 = c.w(4, 3)
    def anim(t):
        piv.rotation_euler = (rad(2.5) * math.cos(t * 5), rad(7) * math.cos(t * 4.4) * math.exp(-t * .8), 0); pl.rotation_euler.z = rad(mix(-38, 4, out(t / .8))); sw.location.x = mix(-6, 6, ease(t / .92)); look(sw, (0, 0, -.6)); lit(a, t - c.w(4, 0)); lit(a2, t - c.w(4, 2)); lit(b, t - c.w(4, 4), c.kick(t))
        cam_to(cam, (mix(1.0, -0.2, out(t / .8)), mix(-7.8, -10.4, out(t / .5)), mix(-0.6, 0, out(t / .5))), (0, 0, mix(-.1, 0.05, out(t / .4))), (0, -.2, -.75), lens=50 + 2.4 * c.kick(t))
    return anim

def brush(c):
    wet = mat('wet', (0.012, 0.013, 0.016), 0, 0.07, rough_var=0.06, rough_scale=3, coat=1.0, bump=0.10, bump_scale=2.2); plane(40, 40, wet, (0, 0, 0)); wall = mat('w', '#2a3140', 0, 0.6, bump=0.25, bump_scale=6); plane(40, 24, wall, (0, 4.2, 8), (rad(90), 0, 0)); g = M['gold']; lk = cuban_link(g)
    x = np.linspace(-5, 5, 160); chain(np.stack([x, -0.45 + 0.16 * np.sin(x * .9), np.full(160, .215)], 1), g, 0.52, me=lk); chain(np.stack([x, 1.35 + 0.35 * np.sin(x * .7 + 1), np.full(160, .215)], 1), g, 0.52, me=lk)
    ivory = mat('iv', (0.82, 0.80, 0.75), 0, 0.22, coat=0.6); blk = mat('gr', (0.012, 0.012, 0.014), 0, 0.42); tb = toothbrush(ivory, blk, c.s(4, 7), mat('tl', (0.95, 0.60, 0.18), 0.2, 0.3, emit=(1, 0.55, 0.14), power=0.0)); tb.scale = (0.61,) * 3
    fm = mat('foam', (0.92, 0.95, 1.0), 0, 0.28, coat=0.5, sub=0.25, bump=0.35, bump_scale=70, emit=(.7, .85, 1), power=0.06); rnd = random.Random(8); foam(fm, [(-1.15, -0.55, 0.30, 0.34, 60), (-0.75, -0.95, 0.0, 0.40, 70), (-1.55, -1.05, 0.0, 0.34, 60), (-0.45, -0.5, 0.32, 0.20, 40), (-1.3, -0.2, 0.25, 0.28, 50), (0.35, -1.15, 0, .15, 26), (-0.1, -1.35, 0, .10, 20)], 2)
    drop = bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1), mat('drop', (1, 1, 1), 0, 0.0, trans=1.0, ior=1.33), 'drop', 180)
    for i in range(130): q = 0.02 + 0.075 * rnd.random() ** 2.5; obj(drop, (rnd.uniform(-2.6, 2.6), rnd.uniform(-3.4, 1.0), 0.0), scale=(q * rnd.uniform(.9, 1.4), q, q * .55))
    a = sign(c.s(4, 5), 1.1, (0.4, 4.05, 3.75), (0.62, 0.80, 1.0), 'steel', fit=3.8, k=1.3); b = sign(c.s(4, 6), 0.75, (0.4, 4.05, 2.75), (0.62, 0.80, 1.0), 'steel', k=1.3)
    moon = spot((-9, -6, 11), (0.6, 4, 3.0), 9000, (0.45, 0.64, 1.0), 38, 0.2, 0.04)
    for q in (0, 1): m1 = box((0.22, 0.1, 9), M['dark'], (-5.4 + 0.0, -2.6, 7.4), (0, 0, rad(40)), bev=0) if q else box((9, 0.1, 0.22), M['dark'], (-5.4, -2.6, 7.6), (0, 0, rad(40)), bev=0); m1.visible_camera = m1.visible_glossy = False
    area((4.5, -2, 4.5), (-.5, -.4, 0), 1.2, 420, WARM, 4); area((-4, 1.5, 3.5), (0, 0, 0), 0.8, 260, COLD, 4); area((0, -6, 5), (0, 0, 0), 3, 110, (.8, .9, 1)); cam = camera((0, -8, 4), (0, 0, 1), 42, 6.0); card(cam, 0.8, (.85, .93, 1)); tm = D.materials['tl']; t1 = c.w(4, 7)
    def anim(t):
        s = math.sin(2 * math.pi * 6.0 * t); tb.location = (-1.42 + 0.22 * s, -0.50 + 0.03 * math.cos(2 * math.pi * 6 * t), 0.65); tb.rotation_euler = (rad(-6), rad(-3 + 1.2 * s), rad(-4)); power(tm, 1.1 * (t > t1)); lit(a, t - c.w(4, 5), c.kick(t)); lit(b, t - c.w(4, 6))
        cam_to(cam, (mix(-0.6, 0.42, out(t / .8)), mix(-6.3, -7.4, out(t / .5)), mix(3.4, 4.6, out(t / .6))), (mix(-0.2, 0.32, out(t / .5)), 0.6, mix(1.2, 1.5, out(t / .4))), (-.4, -.7, .6), lens=42 + 2.2 * c.kick(t))
    return anim

def number(c):
    fl = mat('fl', '#242426', 0, 0.38, rough_var=0.16, rough_scale=1.8, bump=0.35, bump_scale=7, bump_detail=12, col2='#19191b', col_scale=1.1, coat=0.25); plane(50, 50, fl, (0, 0, 0)); wall = mat('w', '#222225', 0, 0.7, bump=0.5, bump_scale=6, bump_detail=10); plane(50, 30, wall, (0, 3.4, 10), (rad(90), 0, 0))
    N = []; side = M['gold']
    for k in range(3): o = word(c.s(5, k), 4.4, M['chrome'], (0, 0, 0), depth=0.75, bev=0.06, font='narrow', side=side); bpy.context.view_layer.update(); o.location = ((k - 1) * 1.42, 0.10 * k, o.dimensions.y / 2); N.append((o, c.w(5, k) + 0.02, o.location.z))
    rnd = random.Random(3); rock = mat('rock', '#4a494b', 0, 0.8, bump=0.4, bump_scale=10); R = []
    for k in range(3):
        for i in range(34):
            def f(bm, i=i): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); [setattr(v, 'co', v.co * rnd.uniform(.6, 1.2)) for v in bm.verts]
            a, sp = rnd.random() * 6.28, rnd.uniform(1.0, 4.2); q = 0.018 + 0.05 * rnd.random() ** 2; R.append((obj(bm_mesh(f, rock, 'rock', 20), scale=q), k, (math.cos(a) * sp, math.sin(a) * sp * .8 - .6, rnd.uniform(1.5, 5.5)), rnd.uniform(-20, 20), rnd.uniform(-.5, .5), q))
    a = sign(c.s(5, 3), 0.95, (0, 3.25, 5.95), fit=4.4); b = sign(c.s(5, 4), 1.15, (-0.12, 3.02, 4.6), (1, .012, .004), 'steel', fit=3.6, k=0.6)
    A = outline([(-2.35, -.62), (1.95, -.62), (1.95, -.95), (2.75, 0), (1.95, .95), (1.95, .62), (-2.35, .62)], 0.2, M['dark'], 0.03); A.location = (0, 3.22, 4.6)
    area((-5, -2, 6), (0, 0, 1), 1.2, 520, WARM, 6); area((5, 0, 3), (0, 0, 1), 0.8, 420, COLD, 6); area((0, -5, 9), (0, 0, 0), 3, 260, (1, .94, .86)); cam = camera((0, -9, 2), (0, 0, 2), 42, 3.2); card(cam, 1.5, (1, .95, .88), lo=0.30)
    def anim(t):
        sh = 0
        for o, tt, z in N: q = prog(t, tt - 0.2, 0.2); l = t - tt; o.location.z = z + 9 * (1 - inn(q, 2)) + (0.07 * abs(math.sin(l * 26)) * math.exp(-14 * l) if l > 0 else 0); o.rotation_euler = (rad(90) - 0.25 * (1 - q), 0, 0.2 * (1 - q)); sh = max(sh, math.exp(-13 * l) if l > 0 else 0)
        for o, k, v, w, x, q in R: l = t - N[k][1]; o.hide_render = l < 0; l = max(0, l); o.location = (N[k][0].location.x + x + v[0] * l, -0.2 + N[k][0].location.y + v[1] * l, max(q * .6, v[2] * l - 9.8 * l * l)); o.rotation_euler = (w * min(l, .5), w * .7 * min(l, .5), 0)
        lit(a, t - c.w(5, 3)); lit(b, t - c.w(5, 4)); cam_to(cam, (mix(-0.7, 0.35, ease(t / 1.2)) + .06 * sh * math.sin(t * 90), mix(-8.3, -9.6, out(t / .8)), mix(1.0, 2.6, out(t / .9)) + .08 * sh * math.sin(t * 77)), (0, 0.6, mix(1.9, 2.75, out(t / .7)) + .05 * sh * math.sin(t * 83)), (0, -.3, 1.5), lens=42 + 1.6 * c.kick(t))
    return anim

def bulletproof(c):
    wall = mat('w', '#1d1e21', 0, 0.6, bump=0.45, bump_scale=6, bump_detail=10); plane(40, 40, wall, (0, 2.3, 0), (rad(90), 0, 0)); gl = mat('glass', (0.90, 0.97, 0.95), 0, 0.0, trans=1.0, ior=1.45); w, h, z0 = 3.9, 6.9, 0.15
    pane = box((w, 0.09, h), gl, (0, 0, z0), bev=0); hits = [(-0.55, 0.75), (0.75, -0.65)]; S_ = shards(gl, w, h, 0.09, hits, 250)
    for sz, lo in (((w + .5, .34, .25), (0, 0, z0 + h / 2 + .1)), ((w + .5, .34, .25), (0, 0, z0 - h / 2 - .1)), ((.25, .34, h + .4), (-w / 2 - .1, 0, z0)), ((.25, .34, h + .4), (w / 2 + .1, 0, z0))): box(sz, M['dark'], lo, bev=0.03)
    a = sign(c.s(5, 5), 1.05, (0, 2.2, 2.1), fit=3.7); b = sign(c.s(5, 6), 1.6, (0, 2.2, 0.72), (1, .012, .004), 'steel', fit=3.7, k=0.75); d = sign(c.s(5, 7), 1.35, (0, 2.2, -0.70), (1, .012, .004), 'steel', fit=3.9, k=0.75)
    area((-5, -2.5, 4), (0, 0, 0), 0.8, 420, WARM, 7); area((5, -2, 0), (0, 0, 0), 0.6, 460, COLD, 8); area((0, 1.6, 5.5), (0, 0, 0), 5, 260, (.9, .95, 1), .5); cam = camera((0, -10, 0), (0, 0, 0), 50, 4.5); card(cam, 0.5); tc, tb = c.w(5, 6), c.w(5, 7); rnd = random.Random(9); V = []
    for o, q, d_ in S_:
        n = min(hits, key=lambda p: math.hypot(q[0] - p[0], q[1] - p[1])); r = max(.15, d_); k = 1 / (0.35 + d_); V.append((q[0] * .5 + (q[0] - n[0]) / r * .9 * k + rnd.gauss(0, .3), -(2.2 * k + rnd.uniform(.4, 2.6)), q[1] * .35 + (q[1] - n[1]) / r * .9 * k + rnd.gauss(0, .3), rnd.gauss(0, 2.2), rnd.gauss(0, 2.2), rnd.gauss(0, 1.5), rnd.gauss(0, .02), rnd.gauss(0, .02)))
    def anim(t):
        pane.hide_render = t >= tc; l = t - tb; T = 0 if l < 0 else (1 - math.exp(-7 * l)) * 0.60 + 0.30 * l # bursts, then hangs in the air in slow motion
        for (o, q, d_), v in zip(S_, V): k = 1.0 if t >= tc + d_ * .02 else 0; o.hide_render = t < tc; o.location = (q[0] + v[0] * T, v[1] * T, z0 + q[1] + v[2] * T - 0.5 * T * T); o.rotation_euler = (v[3] * T * 1.6 + v[6] * k, v[5] * T * 1.6, v[4] * T * 1.6 + v[7] * k)
        lit(a, t - c.w(5, 5)); lit(b, t - tc); lit(d, t - tb, c.kick(t)); s = max(pulse(t, [tc], 14), pulse(t, [tb], 9))
        cam_to(cam, (mix(1.3, -0.7, ease(t / c.len)) + .05 * s * math.sin(t * 95), mix(-9.6, -10.6, out(t / .6)) + 1.0 * ease(prog(t, .5, 1.1)), 0.35 + .06 * s * math.sin(t * 81)), (0, 0.4, 0.25), (0, 1.9 * out(prog(t, tb - t * 0, .2)) , .3), lens=50 + 2.2 * c.kick(t))
    return anim

def medal(c):
    mv, bk = speaker(2.75); mv.location = bk.location = (0, 1.6, -0.1); wood = mat('cab', (0.012, 0.012, 0.013), 0, 0.45, bump=0.25, bump_scale=45); plane(30, 30, wood, (0, 1.62, 0), (rad(90), 0, 0)); g = M['gold']; lk = cuban_link(g); piv = empty((0, 0, 5.0))
    for q in (-1, 1): s = np.linspace(0, 1, 90); chain(np.stack([q * (0.30 + 1.85 * s ** 1.2), 0 * s + 0.02, -3.42 + 4.6 * s ** 0.96], 1), g, 0.40, (0, -1, 0), piv, me=lk)
    md = empty((0, 0, -5.15), piv); R = 1.55; o = obj(lathe([(0, .10), (R * .84, .10), (R * .86, .15), (R * .90, .17), (R * .985, .16), (R, .10), (R, -.10), (R * .97, -.13), (0, -.13)], g, 160, angle=30), rot=(rad(90), 0, 0), parent=md); f = cyl(R * .835, 0.02, g, (0, -0.105, 0), (rad(90), 0, 0), n=120, parent=md); I = ice(); stones_on(ring_pts(R * .93), 0.075, I, md, -0.175, 3)
    [stones_on(ring_pts(R * .93 - 0.17 - 0.128 * k), 0.064, I, md, -0.15, 4 + k) for k in range(10)]; crown(g, I, md, -0.32, 0.80); obj(tube([(0.17 * math.cos(a), 0.17 * math.sin(a) * .8, 0) for a in np.linspace(0, 6.2832, 50, endpoint=False)], 0.065, g, True, 16), (0, 0.0, R + 0.09), (0, rad(90), 0), parent=md)
    led = mat('ring', (0, 0, 0), emit=(1, 0.52, 0.18), power=2); obj(tube([(3.12 * math.cos(a), 0, 3.12 * math.sin(a)) for a in np.linspace(0, 6.2832, 200, endpoint=False)], 0.035, led, True, 10), (0, 1.56, -0.1))
    k1 = area((-4.5, -3, 3), (0, 0, 0), 1.0, 480, WARM, 7); area((4.5, -2.5, 0), (0, 0, 0), 0.6, 420, COLD, 7); sw = area((0, -5, 5), (0, 0, 0), 1.0, 420, (1, .93, .82), 4); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.0); card(cam, 1.3, (1, .9, .74))
    def anim(t):
        k = c.kick(t, 8); mv.location.y = 1.6 - 0.24 * k; power(led, 0.8 + 5 * k); piv.rotation_euler = (rad(-4.5) * k + rad(1.5) * math.sin(t * 7), rad(2) * math.sin(t * 4.2 + .6), 0); md.rotation_euler.z = rad(mix(46, -8, out(t / 1.1))); sw.location.x = mix(-6, 6, ease(t / c.len)); look(sw, (0, 0, 0))
        cam_to(cam, (mix(-1.6, 0.2, out(t / .9)), mix(-5.6, -9.2, out(t / .8)) + 0.8 * ease(prog(t, .7, .6)), mix(-1.0, 0.15, out(t / .8))), (0.17 * ease(prog(t, .45, .6)), 0, mix(-.3, 0.2, out(t / .6))), (0, -.2, -.1), lens=50 + 2.8 * k)
    return anim

SHOTS = [(3.55, stairs), (4.97, spine), (5.94, pray), (6.65, door), (7.45, cash), (8.40, velcro), (9.42, bells), (10.49, safe), (11.45, pendant), (12.37, brush), (13.39, number), (14.61, bulletproof), (16.23, medal)]
