"""3D film for "outfits": black, steel and gold, one real object for every line."""
from stage import *
from things3 import *
from things4 import *

START, END = 0.0, 11.0
FIX = []
KICKS = [.28, .66, 1.555, 2.33, 2.715, 3.59, 4.13, 4.39, 4.77, 5.66, 6.46, 8.49, 8.87, 9.77, 10.54, 10.92]

def jacken(c):
    back_wall(2.6, '#232326', .35, 6); cl = mat('nylon', (.010, .010, .012), 0, .34, coat=.15, rough_var=.08, bump=.16, bump_scale=9); li = mat('lining', (.012, .012, .013), 0, .7); L = []
    cyl(.055, 14, M['gold'], (0, .0, 2.02), (0, rad(90), 0), n=40)
    for i, (x, yaw) in enumerate(((0, 0), (-1.95, 74), (-2.62, 78), (1.95, -74), (2.62, -78), (-3.3, 80), (3.3, -80))):
        p = empty((x, 0, 2.02)); r = puffer(cl, li, M['gold'], i % 3) if i < 3 else None
        if r is None: r = empty(); src = L[1 if i % 2 else 2][1]; [obj(o.data, o.location, o.rotation_euler, parent=r) for o in src.children if o.type == 'MESH']
        r.location = (0, 0, -.75); r.parent = p; h = hook(M['steel']); h.location = (0, 0, -.75); h.rotation_euler.z = 0; h.parent = p; p.rotation_euler.z = rad(yaw); L.append((p, r, yaw, i))
    w = rows(c, [(0, (0, 1), .95, (0, .15, 3.02), 3.0), (0, (2,), 1.15, (0, -1.0, -1.55), 3.0), (0, (3,), 1.25, (0, -1.0, -2.50), 3.2, GOLDL)]); area((-4.6, -2.6, 2.5), (0, 0, .2), .8, 620, WARM, 7); area((4.8, -2.2, .5), (0, 0, .2), .7, 560, COLD, 7); area((0, -6, 5), (0, 0, 0), 3, 210, (1, .95, .88)); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.4); card(cam, .8)
    def anim(t):
        for p, r, yaw, i in L:
            s = math.exp(-1.6 * t); p.rotation_euler = (rad(7) * s * math.cos(t * 5.2 + i) * (i == 0), rad(7 if i else 5) * s * math.sin(t * 6 + i * .7), rad(yaw + (26 * s * math.cos(t * 4.2) if i == 0 else 7 * s * math.sin(t * 5 + i))))
        w(t, c.kick(t)); arrive(cam, c, t, (-1.7, -9.6, .7), (.2, -10.1, .1), (0, 0, .25), (0, 0, .2), (0, -.5, .2), lens=50, d=.7)
    return anim

def autos(c):
    world((.004, .005, .008), 1); road = mat('road', (.016, .016, .019), 0, .20, rough_var=.12, rough_scale=1.2, coat=.8, bump=.35, bump_scale=20); plane(60, 60, road, (0, 20, 0)); plane(60, 24, mat('w', '#17181c', 0, .6, bump=.3, bump_scale=3), (0, 11, 8), (rad(90), 0, 0))
    paint = mat('paint', (.006, .006, .007), .0, .16, coat=1, rough_var=.02); gl = mat('glass', (.004, .004, .006), 0, .05, coat=1); led = mat('led', (.05, .05, .05), 0, .4, emit=(.85, .93, 1), power=0); ty = mat('ty', (.014, .014, .015), 0, .55); A = []
    for x, y, yaw, s, tx in ((0, 0, 9, 1.45, 'SCHWARZ'), (-2.75, 3.5, 17, 1.45, None), (2.9, 3.7, -4, 1.45, None)): k = car(paint, gl, M['black'], M['steel'], led, ty, tx); k.location = (x, y, 0); k.scale = (s,) * 3; k.rotation_euler.z = rad(yaw); A.append((k, x, y, yaw))
    for q in (-1, 1): cyl(.05, 9, mat(f'tube{q}', (0, 0, 0), emit=(1, .55, .2) if q < 0 else (.5, .72, 1), power=5), (q * 5.9, 9.5, 4.5), bev=0)
    w = rows(c, [(1, (0, 1), 1.0, (0, 1.2, 5.15), 3.2), (1, (2,), 1.5, (0, 1.2, 3.95), 4.0, GOLDL)]); area((-6, 1, 4.5), (0, 0, .8), 1.0, 900, WARM, 8); area((6, 0, 4), (0, 0, .8), 1.0, 900, COLD, 8); tp = area((0, 1, 7.5), (0, 0, 0), 5, 420, (1, .96, .9), 1.2); cam = camera((0, -11, 1), (0, 0, 2), 46, 4.5); card(cam, .5); t1 = c.w(1, 2); S = [spot((math.sin(rad(yaw)) * 3.4 + x + q * .95, y - 3.45 * math.cos(rad(yaw)), .85), (x + q * 1.2 + math.sin(rad(yaw)) * 8, y - 12, -.4), 0, (.85, .93, 1), 46, .6, .08) for k, x, y, yaw in A[:1] for q in (-1, 1)]
    for o in w.signs: o.visible_glossy = False
    def anim(t):
        on = 0 if t < t1 - .03 else .5 if t < t1 + .03 else .15 if t < t1 + .07 else 1; power(led, .15 + 9 * on)
        for s in S: s.data.energy = 22 * on
        for i, (k, x, y, yaw) in enumerate(A): d = 1 - out(prog(t, 0, .50 + .08 * i), 3); k.location = (x + d * math.sin(rad(yaw)) * -5, y + 5 * d, 0); k.rotation_euler.x = rad(1.2) * spring(t - .42 - .08 * i, 2.4, 5)
        w(t, c.kick(t)); arrive(cam, c, t, (1.5, -10.0, .7), (.45, -10.9, 1.15), (0, 0, 1.75), (0, 0, 2.12), (0, -2.6, 1.0), lens=46, d=.9)
    return anim

def korsage(c):
    world((.006, .005, .006), 1); v = velvet(mat('velvet', (.055, .0022, .004), 0, .7, sheen=.15), 14, 12, 12, .24); v.location = (0, 2.6, 0); plane(40, 40, M['marble'], (0, 0, 0)); sat = mat('satin', (.011, .010, .012), 0, .25, coat=.25, sheen=.3); g = corset(sat, lace_mat((.012, .012, .014)), M['gold'], mat('stand', (.34, .24, .15), 0, .65, sheen=.4, bump=.1, bump_scale=90)); s = 1.30; g.scale = (s,) * 3; g.location = (0, 0, .0)
    w = rows(c, [(2, (0, 1), .95, (0, 1.7, 6.95), 3.9), (2, (2,), 1.2, (0, 1.7, 6.02), 4.2), (2, (3,), 1.25, (0, -1.6, 0, 1), 3.2, GOLDL)]); a1 = area((-4.5, -3, 5), (0, 0, 3.4), 1.0, 0, WARM, 6); a2 = area((4.5, -1.5, 4), (0, 0, 3.4), .7, 0, COLD, 6); sp = spot((0, -4.5, 9), (0, .3, 2.9), 0, (1, .88, .74), 32, .6, .25); bk = area((0, 1.2, 9), (0, 2.6, 3), 3, 130, (1, .55, .45), 1); cam = camera((0, -10, 4), (0, 0, 3), 46, 4.5); card(cam, .6); t1 = c.w(2, 1) - .04
    def anim(t):
        on = 0 if t < t1 else .6 if t < t1 + .04 else .3 if t < t1 + .07 else 1; on = .35 + .65 * on; a1.data.energy = 560 * on; a2.data.energy = 520 * on; sp.data.energy = 1500 * on; g.rotation_euler.z = rad(-52 * (1 - out(prog(t, 0, 1.3), 2.5)) + 9 * t)
        w(t, c.kick(t)); arrive(cam, c, t, (-1.2, -10.1, 3.1), (.2, -10.6, 3.5), (0, 0, 3.25), (0, 0, 3.28), (0, -.6, 3.2), lens=46, d=.9)
    return anim

def loch(c):
    world((.002, .002, .003), 1); con = mat('con', '#34353a', 0, .62, rough_var=.2, rough_scale=2.0, bump=.9, bump_scale=6, bump_detail=12, col2='#15161a', col_scale=1.1); R, Y0, Y1 = 3.9, -14, 24; pr = []
    for y in np.arange(Y0, Y1, 2.3): pr += [(R, y + .06), (R, y + 2.24), (R + .09, y + 2.27), (R + .09, y + 2.33)]
    obj(lathe(pr, con, 140, angle=30), rot=(rad(-90), 0, 0)); sky = mat('sky', (0, 0, 0), emit=(.60, .76, 1), power=.42); cyl(R * 1.5, .05, sky, (0, Y1 + 7, 0), (rad(90), 0, 0))
    for i in range(25): y = -9 + i * 1.34; a = rad(-24); cx, cz = (R - .02) * math.cos(a), (R - .02) * math.sin(a); u = np.array((-math.sin(a), 0, math.cos(a))); nn = np.array((math.cos(a), 0, math.sin(a))); p0 = np.array((cx, y, cz)); obj(tube([p0 - u * .5 + nn * .1, p0 - u * .5 - nn * .26, p0 - u * .46 - nn * .30, p0 + u * .46 - nn * .30, p0 + u * .5 - nn * .26, p0 + u * .5 + nn * .1], .045, M['steel'], n=12))
    iron = mat('iron', (.11, .11, .12), 1, .42, rough_var=.15, rough_scale=4, bump=.3, bump_scale=18); lid = empty((0, Y1 + .55, 0)); cyl(R + .45, .28, iron, (0, 0, 0), (rad(90), 0, 0), n=120, bev=.05, parent=lid); [ring(r, .05, M['steel'], (0, -.15, 0), lid, 100, 10) for r in (1.0, 2.0, 3.1)]; [box((.14, .08, 2.9), M['steel'], (1.95 * math.sin(a), -.15, 1.95 * math.cos(a)), (0, a, 0), .02, parent=lid) for a in np.linspace(0, TAU, 12, endpoint=False)]
    sun = spot((-.5, Y1 + 5, 1.0), (.2, 0, -.6), 2600, (.66, .80, 1), 40, .5, .5); fill = area((0, -9, 3), (0, 2, 0), 2, 300, WARM, 2); rim = point((0, 6, 0), 120, (.6, .76, 1), .8); w = rows(c, [(3, (0, 1), 1.05, (0, 0, 2.62), 3.0), (3, (2,), 1.15, (0, 0, 1.72), 3.1), (3, (3,), 1.9, (0, 0, -2.35), 3.2, REDL, 'steel', .9)]); cam = camera((0, -9, 0), (0, 0, 0), 50, 4); card(cam, .5); t1 = c.w(3, 3) + .05
    def anim(t):
        k = inn(prog(t, t1 - .34, .34), 1.6); j = .05 * spring(t - t1, 9, 11); lid.location.x = -8.6 * (1 - k); o = 1 - k; sun.data.energy = 2600 * o; rim.data.energy = 110 + 110 * o; fill.data.energy = 300 + 90 * c.kick(t)
        w(t, c.kick(t)); f = out(t / .55, 3); cam_to(cam, (.25 * (1 - f) + j, mix(-5.2, -9.6, f) - .35 * max(0, t - .7), -.1 + j), (0, 15, mix(-.4, .1, f)), (0, 0, 0), roll=rad(16) * (1 - f) + rad(1.5) * t, lens=50 + 2 * c.kick(t))
    return anim

def million(c):
    back_wall(2.4, '#1f1c18', .3, 6); plane(40, 40, M['marble'], (0, 0, 0)); body = mat('drum', (.016, .016, .018), 0, .28, coat=.5); ink = mat('ink', (.62, .60, .55), 0, .4); D_ = []; z0, s, t1 = 4.35, .345, c.w(4, 2); xs = [-1.62, -.98, -.48, .02, .66, 1.16, 1.66]
    for i, ch in enumerate('1000000'): o, q = drum(1.75, 1.34, body, ink, int(ch), 1.35); o.scale = (s,) * 3; o.location = (xs[i], 1.75 * s + .26, z0); D_.append((o, q, int(ch), t1 - .05 + .065 * i))
    fr = mat('case', (.012, .012, .013), 0, .22, coat=.8); [box((4.0, 1.5, .44), fr, (0, .95, z0 + q * .53), bev=.05) for q in (-1, 1)]; [box((.12, 1.5, .8), fr, (q * 1.97, .95, z0), bev=.03) for q in (-1, 1)]; [box((4.02, .03, .035), M['gold'], (0, .19, z0 + q * .325), bev=.01) for q in (-1, 1)]; [box((.10, .5, .72), fr, (x, .46, z0), bev=.02) for x in (-1.30, .34)]; [ball(.035, M['gold'], (x, .19, z0 - .22), 20) for x in (-1.30, .34)]
    [cyl(.07, z0 - .5, M['steel'], (q * 1.75, 1.2, (z0 - .5) / 2), bev=.01) for q in (-1, 1)]; mo = Money(); B, rnd = [], random.Random(3); hs = [5, 8, 7, 4]; hb = [7, 10, 9, 6]
    for row, (y, H_) in enumerate(((.05, hs), (1.0, hb))):
        for cx in range(4):
            for k in range(H_[cx]): x = (cx - 1.5) * .86; b = mo.bundle((x, y, .175 * k), (0, 0, rad(90 + rnd.uniform(-4, 4))), k=rnd.randrange(3)); B.append((b, .175 * k, .0 + .055 * k + .05 * ((cx * 2 + row) % 4), x))
    br = bar(M['gold'], .95); G = [(obj(br, (x, -.95, z), (0, 0, rad(a))), z, .34 + .07 * i, x) for i, (x, z, a) in enumerate(((-1.15, 0, 3), (0, 0, -2), (1.15, 0, 2), (-.58, .19, 1), (.58, .19, -3)))]
    w = rows(c, [(4, (0, 1), 1.0, (0, 1.4, 5.82), 3.9), (4, (2,), 1.3, (0, -2.5, 0, 1), 3.0, GOLDL)]); area((-5, -3, 6), (0, 0, 2), 1.2, 560, WARM, 6); area((5, -2, 4), (0, 0, 2), .8, 430, COLD, 6); area((0, -6, 8), (0, 0, 2), 3, 260, (1, .94, .86)); cam = camera((0, -10, 3), (0, 0, 3), 48, 4.5); card(cam, .7)
    def anim(t):
        for b, z, a, x in B: q = 1 - out(prog(t, a - .06, .24), 2.4); b.location.x = x + math.copysign(6.0, x) * q; b.location.z = z + .55 * math.sin(math.pi * min(1, q * 1.2)) * (q < .83)
        for o, z, a, x in G: q = 1 - out(prog(t, a - .06, .24), 2.4); o.location.x = x + math.copysign(6.0, x + .01) * q; o.location.z = z + .40 * math.sin(math.pi * min(1, q * 1.2)) * (q < .83)
        for o, q, n, tt in D_: k = out(prog(t, -.5, tt + .55), 2.2); o.rotation_euler.x = -rad(36) * (n + 10 * 3 * (1 - k)) + rad(5) * spring(t - tt, 7, 9); lit(q, t - tt, c.kick(t) + .5 * (1 + math.sin(t * 24)) * (t > tt + .3))
        w(t, c.kick(t)); arrive(cam, c, t, (-1.0, -9.9, 2.6), (.25, -10.2, 3.0), (0, 0, 2.55), (0, 0, 2.62), (0, -.6, 2.4), lens=48, d=.9)
    return anim

def baller(c):
    CX = -.80
    world((.010, .009, .008), 1); back_wall(6, '#201d1a', .3, 4); plane(40, 40, M['marble'], (0, 0, 0)); T = [c.w(5, i) + .04 for i in range(3)] + [10.54 - c.a]; blk = mat('iron', (.020, .020, .023), .6, .22, coat=.6, rough_var=.08); root, b = cash_cannon(M['gold'], blk, mat('bore', (.01, .008, .006), 0, .8), blk); yaw = 24; root.rotation_euler.z = rad(yaw); root.scale = (1.18,) * 3; b.rotation_euler.x = rad(-17)
    mo = Money(); note = mo.paper; bsdf(note).inputs['Roughness'].default_value = .55; ms = [note_mesh(note, bend=q) for q in (.12, -.16, .22)]; rnd = random.Random(12); Nn = []; cn = coin(M['gold'], .15); bpy.context.view_layer.update(); mw = b.matrix_basis
    def mouth(y0): d = Matrix.Rotation(rad(yaw), 4, 'Z') @ Matrix.Rotation(rad(-17), 4, 'X') @ Vector((0, -1, 0)); return Vector((0, y0, 1.12 * 1.18)) + Matrix.Rotation(rad(yaw), 4, 'Z') @ Vector((0, 0, 0)) + d * 2.3, d
    m0, d0 = mouth(0)
    for i, t0 in enumerate(T):
        for j in range(48 if i < 3 else 30):
            isc = j % 5 == 4; o = obj(cn if isc else rnd.choice(ms), (0, 0, -9), scale=1 if isc else .46); v = (d0 + Vector((rnd.gauss(-.20, .55), rnd.gauss(0, .2), rnd.gauss(.06, .17)))) * rnd.uniform(3.5, 8.0); Nn.append((o, t0 + rnd.uniform(0, .07), v, [rnd.uniform(0, TAU) for _ in range(3)], [rnd.uniform(-7, 7) for _ in range(3)], isc, rnd.uniform(0, 6)))
    w = rows(c, [(5, (0,), .95, (0, 2.0, 7.0), 3.1), (5, (1,), 1.15, (0, 2.0, 6.02), 3.75), (5, (2,), 1.4, (0, 2.0, 4.82), 4.4, GOLDL)]); area((-5, -4, 6), (0, 0, 1), 1.2, 700, WARM, 6); area((5.5, -2, 4), (0, 0, 1), .8, 620, COLD, 6); area((0, -6, 8), (0, 0, 1), 3, 260, (1, .94, .86)); area((0, -12.5, 4.5), (0, 0, 1.5), 3, 330, (1, .93, .84)); fl = point(tuple(m0 + d0 * .25 + Vector((CX, .6, 0))), 0, (1, .55, .2), .2); cam = camera((0, -10, 3), (0, 0, 3), 44, 5); card(cam, .6)
    def anim(t):
        hit = pulse(t, T, 9); roll = 1 - out(prog(t, 0, .45), 3); rc = sum(.42 * math.exp(-6 * (t - q)) * (1 - math.exp(-60 * (t - q))) for q in T if t > q); dx = Matrix.Rotation(rad(yaw), 4, 'Z') @ Vector((0, 1, 0)) * (rc + 4.2 * roll); root.location = (CX + dx.x, .6 + dx.y, 0); b.rotation_euler.x = rad(-17) - rad(5) * hit + rad(9) * (1 - ease(prog(t, .35, .3)))
        for ch in root.children:
            if abs(ch.location.x) > .8 and ch.type == 'EMPTY': ch.rotation_euler.x = (rc + 4.2 * roll) / 1.15
        fl.data.energy = 420 * pulse(t, T, 26)
        for o, t0, v, e, sp, isc, ph in Nn:
            l = t - t0; o.hide_render = l < 0
            if l < 0: o.location = (0, 0, -9); continue
            q = (1 - math.exp(-2.3 * l)) / 2.3; p = Vector((CX, .6, 0)) + m0 + v * q * 1.15; p.z -= (1.9 if not isc else 3.0) * l * l; p.x += .0 if isc else .18 * math.sin(l * 5 + ph) * min(1, l * 2); fz = .05 if not isc else .16; o.location = (p.x, p.y, max(fz, p.z)); k = 1 if p.z > fz else 0
            if k or 'r' not in o: o.rotation_euler = tuple(x + y * l for x, y in zip(e, sp))
            if p.z < .4: f = 1 - clamp((p.z - fz) / .35); o.rotation_euler = (o.rotation_euler.x * (1 - f), o.rotation_euler.y * (1 - f), o.rotation_euler.z)
        w(t, hit); arrive(cam, c, t, (-1.8, -9.9, 2.0), (.1, -11.2, 3.0), (0, 0, 3.0), (0, 0, 3.35), (0, -1.0, 2.0), lens=46, d=1.0, kick=0); cam.location.x += .05 * spring(t - max([q for q in T if q <= t] or [9]), 9, 9)
    return anim

SHOTS = [(0.0, jacken), (1.60, autos), (2.80, korsage), (4.80, loch), (6.17, million), (8.37, baller)]
