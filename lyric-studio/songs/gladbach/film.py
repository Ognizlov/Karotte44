"""3D film for "gladbach": black, steel and gold, one real object for every line."""
from stage import *
from things3 import *

START, END = 0.0, 10.9
FIX = []
KICKS = [round(.38 + .4478 * i, 3) for i in range(25)]

def bass(c):
    wood = mat('wood', (.014, .013, .013), 0, .34, coat=.3, rough_var=.1, bump=.25, bump_scale=14, stretch=(1, 1, 9)); box((8, .4, 12), wood, (0, .38, 0), bev=0); sp, back = speaker(1.62)
    for o in (sp, back): o.location = (0, 0, -.25)
    for x in (-1.82, 1.82):
        for z in (-3.35, 3.35): o = box((.34, .1, .34), M['steel'], (x, .15, z), bev=.03); cyl(.07, .08, M['dark'], (x, .08, z), (rad(90), 0, 0), n=6, bev=.01)
    ball(.34, mat('cap', (0.93, 0.57, 0.17), 1, .20), (0, .22, 0), 64, sp, (1, .45, 1)); area((0, -6, -.3), (0, 0, -.3), 1.6, 130, (1, .9, .8), 40)
    w = rows(c, [(0, (0,), 1.7, (0, .02, 2.42), 3.3), (0, (1, 2), 1.2, (0, .02, -2.78), 3.6, GOLDL)]); lights(420, 340, 120); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.4); card(cam, .6)
    def anim(t):
        k = c.kick(t, 8) + .5 * c.kick(t + .224, 8); sp.location.y = -.26 * k + .012 * math.sin(t * 170) * k; w(t + .06, k)
        arrive(cam, c, t, (-1.9, -6.6, -1.0), (.25, -10.0, 0), (0, 0, .6), (0, 0, 0), (0, -.2, 0), d=.75, kick=3)
    return anim

def gang(c):
    world((.008, .008, .011), 1); plane(40, 24, mat('w', '#1d1a1b', 0, .7, bump=.4, bump_scale=5), (0, 4.2, 4), (rad(90), 0, 0)); G = []; gold = mat('chain', (0.93, 0.57, 0.17), 1, .16); link_ = cuban_link(gold); dark = mat('void', (.002, .002, .002), 0, .9)
    for i, (x, y, z, s, yaw) in enumerate(((0, -.6, -.35, 1.18, 0), (-1.12, .45, -.05, 1.08, 16), (1.12, .45, -.05, 1.08, -16), (-1.95, 1.6, .42, 1.05, 22), (1.95, 1.6, .42, 1.05, -22))):
        cl = mat(f'cl{i}', (.010, .010, .012), 0, .8, bump=.5, bump_scale=70, sheen=.12); r, h = hooded(cl, dark, gold, i, link_); r.location = (x, y, z); r.scale = (s,) * 3; r.rotation_euler.z = rad(yaw); G.append((r, h, z, i))
    red = mat('tube', (0, 0, 0), emit=REDL, power=2.4)
    for q in (-1, 1): cyl(.05, 7, red, (q * 2.5, 3.6, 1.2), (0, rad(q * 14), 0))
    w = rows(c, [(1, (0, 1), .85, (0, 3.6, 3.95), 3.0), (1, (2,), 1.3, (0, 3.4, 2.62), 4.6, GOLDL), (1, (3, 4), 1.15, (0, -1.9, -2.55), 2.9)]); area((-5, -2, 3), (0, 0, 0), .9, 520, WARM, 7); area((5, -1, 2), (0, 0, 0), .7, 460, COLD, 7); area((-3.5, 3.6, 3.5), (0, 0, 0), 1.5, 260, REDL, 4); area((3.5, 3.6, 3.5), (0, 0, 0), 1.5, 260, REDL, 4); area((0, -7, 3), (0, 0, 0), 3, 90, (1, .95, .9)); cam = camera((0, -10, 0), (0, 0, 0), 44, 4); card(cam, .4)
    def anim(t):
        for r, h, z, i in G: k = c.kick(t - .02 * i, 7); r.location.z = z - .07 * k; h.rotation_euler = (rad(7) * k, 0, rad(7) * math.sin(t * 3 + i * 2))
        w(t, c.kick(t)); arrive(cam, c, t, (1.8, -7.2, -.9), (-.2, -10.3, -.1), (0, 0, .1), (0, .5, .48), (0, -.8, 0), lens=43, d=.7)
    return anim

def carte(c):
    cl = mat('cloth', (.018, .017, .018), 0, .55, sheen=.4, bump=.15, bump_scale=120); plane(40, 40, cl, (0, 0, 0)); plane(40, 24, mat('w', '#1f1c1b', 0, .6, bump=.35, bump_scale=6), (0, 2.9, 9), (rad(90), 0, 0))
    obj(lathe([(0, .05), (1.25, .05), (1.40, .10), (1.72, .15), (1.75, .17), (1.72, .19), (1.38, .14), (1.22, .09), (0, .09)], mat('plate', (.012, .012, .014), 0, .08, coat=1), 128)); obj(tube([(1.74 * math.cos(a), 1.74 * math.sin(a), .18) for a in np.linspace(0, TAU, 120, endpoint=False)], .022, M['gold'], True, 8))
    d = empty(); sil = mat('silver', (.84, .85, .87), 1, .10, rough_var=.03); a = np.linspace(0, math.pi / 2, 50); obj(lathe([(1.36, 0), (1.42, .01), (1.42, .05), (1.33, .08)] + [(1.31 * math.cos(x) ** .9, .08 + 1.18 * math.sin(x)) for x in a[:-1]] + [(0, 1.26)], sil, 128), parent=d); obj(lathe([(1.27, .0)] + [(1.27 * math.cos(x) ** .9, .06 + 1.14 * math.sin(x)) for x in a], M['chrome'], 96), parent=d); obj(tube([(1.33 * math.cos(x), 1.33 * math.sin(x), .09) for x in np.linspace(0, TAU, 120, endpoint=False)], .03, M['gold'], True, 8), parent=d); cyl(.05, .2, M['gold'], (0, 0, 1.33), parent=d); ball(.13, M['gold'], (0, 0, 1.50), 32, d, (1, 1, .85))
    for q in (-1, 1): # knife and fork
        x = q * 2.05; box((.10, 1.1, .03), M['gold'], (x, -.55, .03), bev=.012)
        if q > 0: box((.16, 1.2, .018), M['steel'], (x + .02, .6, .03), bev=.008)
        else: box((.20, .35, .03), M['steel'], (x, .2, .03), bev=.012); [box((.032, .6, .02), M['steel'], (x + (i - 1.5) * .056, .6, .03), bev=.008) for i in range(4)]
    o = sign(c.s(2, 2), 1.0, (0, -.25, .10), GOLDL, 'gold', .34, .03, 1.1, fit=2.3, stand=True); w = rows(c, [(2, (0, 1), 1.5, (0, 2.75, 4.55), 3.3), (2, (3, 4, 5), 1.0, (0, -2.15, .0, 1), 3.5)]); area((-5, -3, 6), (0, 0, 1), 1.2, 480, WARM, 6); area((5, -1, 4), (0, 0, 1), .8, 420, COLD, 6); area((0, -5, 9), (0, 0, 0), 3, 220, (1, .95, .88)); cam = camera((0, -9, 6), (0, 0, 1), 44, 4.5); card(cam, .8); t1 = c.w(2, 2)
    def anim(t):
        q = out(prog(t, t1 - .10, .55), 3); d.location = (.35 * q ** 2, .8 * q, .10 + 2.05 * q); d.rotation_euler = (rad(-14) * q, rad(20) * q, 0); lit(o, t - t1, c.kick(t) + 1.2 * pulse(t, [c.w(2, 5)], 8)); w(t, c.kick(t))
        arrive(cam, c, t, (-1.8, -8.6, 3.4), (.3, -9.3, 4.4), (0, 0, 1.75), (0, .3, 1.95), (0, -.5, .8), lens=43, d=.9)
    return anim

def ortsschild(c):
    world((.006, .008, .016), 1); road = mat('road', (.018, .018, .021), 0, .24, rough_var=.14, rough_scale=1.3, coat=.8, bump=.4, bump_scale=22); plane(60, 80, road, (0, 30, 0)); rnd = random.Random(5); [box((.14, 2.2, .01), mat('dash', (.75, .72, .66), 0, .5) if i == 0 else D.materials['dash'], (-2.6, 1 + i * 4.4, .008), bev=0) for i in range(8)]
    bok = [mat(f'bk{i}', (0, 0, 0), emit=e, power=p) for i, (e, p) in enumerate((((1, .5, .17), 9), ((1, .62, .3), 7), (REDL, 7), ((.5, .7, 1), 5)))]; me = [bm_mesh(lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.10), m, 'dot', 180) for m in bok]; dk = mat('dk', (.02, .021, .026), 0, .6)
    for i in range(60): obj(rnd.choice(me), (rnd.uniform(-11, 11), rnd.uniform(24, 40), rnd.uniform(.4, 3.4)))
    for i in range(9): house((i - 4) * 4.6 + rnd.uniform(-1, 1), 42, 3.8, 3, rnd.uniform(5, 12), dk, 20 + i, p=.4, power_=.8, sides=False)
    yl = mat('yellow', (.90, .42, .002), 0, .5, emit=(1, .40, .001), power=0); ink = mat('ink', (.001, .001, .001), 0, .9); z0 = 3.0; rbox(3.72, 2.42, .10, .16, ink, (0, 0, z0), .02); rbox(3.60, 2.30, .10, .13, yl, (0, -.02, z0), .012); rbox(3.72, 2.42, .05, .16, M['steel'], (0, .09, z0), .02)
    for q in (-1, 1): cyl(.075, 4.6, M['steel'], (q * 1.25, .17, 2.1), bev=.01)
    txt = c.s(3, 0).capitalize() + '-'; t2 = c.s(3, 1).lower(); W_ = [word(txt, .86, ink, (0, -.10, z0 + .47), depth=.05, bev=.008, font='small', fit=3.2), word(t2, .86, ink, (0, -.10, z0 - .50), depth=.05, bev=.008, font='small', fit=3.2)]
    hd = spot((-.9, -9, 1.0), (0, 0, z0), 0, (1, .95, .86), 34, .5, .15); h2 = spot((.9, -9, 1.0), (0, 0, z0), 0, (1, .95, .86), 34, .5, .15); area((-5, -3, 6), (0, 0, 3), 1, 260, WARM, 6); area((5, -1, 4), (0, 0, 3), .8, 320, COLD, 6); cam = camera((0, -9, 2), (0, 0, 3), 46, 3); card(cam, .5)
    def anim(t):
        on = 0 if t < .0 else min(1, t / .10); hd.data.energy = h2.data.energy = 520 * on; power(yl, .30 * on + .10 * c.kick(t))
        for i, o in enumerate(W_): k = back(prog(t, .0 + .10 * i, .2), 2.2); o.scale = (o['s0'] * k,) * 3 if 's0' in o else o.scale; o.hide_render = k <= 0.02
        j = .012 * math.exp(-2 * t); arrive(cam, c, t, (2.6, -5.4, 1.1), (-.3, -8.6, 2.35), (0, 0, 2.7), (0, 0, 2.72), (0, 0, z0), lens=42, d=1.0, roll=rad(5))
    for o in W_: o['s0'] = o.scale[0]
    return anim

def goal(c):
    world((.006, .008, .013), 1); grass = mat('grass', (.012, .040, .012), 0, .75, bump=1.0, bump_scale=60, bump_detail=10, col2=(.006, .022, .007), col_scale=1.1); plane(60, 60, grass, (0, 10, 0)); post = mat('post', (.80, .80, .82), .2, .22, coat=.6); w_, h_ = 4.0, 2.75
    for q in (-1, 1): cyl(.075, h_, post, (q * w_ / 2, 0, h_ / 2), n=32)
    cyl(.075, w_ + .15, post, (0, 0, h_), (0, rad(90), 0), n=32); n, f = net(w_, h_, mat('net', (.72, .72, .74), 0, .6), 26, 18, .010); n.location = (0, .95, 0)
    b = obj(football(mat('bw', (.90, .55, .17), 1, .24, rough_var=.05), mat('bb', (.012, .012, .014), 0, .28, coat=.4), .46)); st = mat('stand', '#15161a', 0, .8); rnd = random.Random(3)
    for i in range(7): box((40, 1.2, .8), st, (0, 9 + i * 1.3, .4 + i * .75), bev=0)
    dots = [bm_mesh(lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.05), mat(f'd{i}', (0, 0, 0), emit=e, power=5), 'd', 180) for i, e in enumerate(((1, .55, .2), (1, .8, .55), (.5, .7, 1)))]
    for i in range(230): k = rnd.randrange(7); obj(rnd.choice(dots), (rnd.uniform(-9, 9), 8.4 + k * 1.3, 1.0 + k * .75 + rnd.uniform(0, .25)))
    lamp = mat('flood', (0, 0, 0), emit=(1, .93, .82), power=8)
    for q in (-1, 1):
        for i in range(3):
            for j in range(4): cyl(.13, .05, lamp, (q * 5.0 + (j - 1.5) * .34, 15, 3.6 + i * .34), (rad(90), 0, 0), n=20)
        cyl(.06, 4, M['dark'], (q * 5.0, 15.2, 1.6))
    w = rows(c, [(4, (0,), 1.3, (0, .1, 6.05), 2.2), (4, (1,), 1.0, (0, .1, 4.92), 3.9), (4, (2,), 1.15, (0, .1, 3.74), 4.3, GOLDL)]); area((-5, -3, 7), (0, 0, 1), 1.2, 620, WARM, 6); area((5, -2, 6), (0, 0, 1), .9, 620, COLD, 6); area((0, 4, 7), (0, 0, 1), 2, 380, (1, .95, .9)); cam = camera((0, -9, 2), (0, 0, 3), 40, 4.5); card(cam, .5); t1 = c.w(4, 2) - .02; x1, z1 = .55, 1.55
    def pos(t):
        l = t - t1
        if l < 0: k = 1 + l / .62; return (mix(-1.5, x1, k), mix(-8.2, 1.25, k), mix(.5, z1, k) + 1.1 * math.sin(math.pi * clamp(k)) * .6) if k > 0 else (-1.5, -8.2, .5)
        y = 1.25 + .55 * math.sin(min(l / .16, 1) * math.pi / 2) - .75 * ease(prog(l, .16, .6)); z = z1 - 4.9 * max(0, l - .10) ** 2; z = max(.46, z) if l < .57 else .46 + .55 * abs(math.sin((l - .57) * 7.5)) * math.exp(-3 * (l - .57)); return (x1 + .25 * l, y, z)
    def nett(t): l = t - t1; return f(x1, z1, 0 if l < -.02 else .95 * math.sin(clamp((l + .02) / .17) * math.pi / 2) * math.exp(-3.2 * max(0, l - .16)) * (1 if l < .16 else math.cos(8 * (l - .16))), .62, 0 if l < 0 else .05 * math.exp(-3.5 * l) * math.sin(l * 26))
    moving(n, nett)
    def anim(t):
        b.location = pos(t); b.rotation_euler = (-9 * min(t, t1 + .2) - 2 * max(0, t - t1 - .2), .6, 3 * min(t, t1)); w(t, c.kick(t)); s = .05 * math.exp(-7 * max(0, t - t1)) * (t > t1); arrive(cam, c, t, (2.3, -7.4, .8), (-.35, -9.2, 2.1), (0, 0, 2.5), (0, 0, 3.15 + s * math.sin(t * 90)), (0, 0, 2), lens=40, d=.9)
    return anim

def bahn(c):
    world((.004, .005, .008), 1); tl = mat('tile', (.05, .052, .058), .2, .22, coat=.6, rough_var=.08)
    for q in (-1, 1): box((.3, 60, 9), tl, (q * 3.1, 20, 3), bev=0)
    plane(8, 60, mat('bed', (.02, .02, .022), 0, .6, bump=.9, bump_scale=14), (0, 20, -.1)); [box((.09, 60, .14), M['steel'], (q * 1.0, 20, .0), bev=.01) for q in (-1, 1)]; lt = mat('tl', (0, 0, 0), emit=(1, .62, .30), power=5); [box((.08, 2.0, .10), lt, (q * 2.9, -4 + i * 5, 6.1), bev=0) for i in range(9) for q in (-1, 1)]
    T = empty(); body = mat('train', (.045, .047, .054), .6, .22, coat=1, rough_var=.04); glass = mat('tg', (.004, .005, .007), 0, .03, coat=1); rbox(4.1, 6.4, .5, .62, body, (0, .25, 3.45), .12, T); rbox(3.55, 2.35, .10, .34, glass, (0, -.06, 3.0), .03, T); obj(tube([(x, -.08, z + 3.0) for x, z in round_rect(3.6, 2.4, .34)], .03, M['gold'], True, 10), parent=T); rbox(3.74, 1.70, .14, .18, M['black'], (0, -.08, 5.33), .03, T)
    box((4.14, .2, .16), M['gold'], (0, -.02, 1.42), bev=.03, parent=T); box((1.3, .5, .5), M['dark'], (0, -.15, .55), bev=.06, parent=T); box((.05, .06, 2.3), M['black'], (0, -.11, 3.0), bev=.01, parent=T); wp = [box((.035, .03, 1.5), M['steel'], (q * .9, -.14, 2.45), (0, rad(q * 22), 0), bev=.008, parent=T) for q in (-1, 1)]; hl = mat('hl', (0, 0, 0), emit=(1, .93, .80), power=12); rl = mat('rl', (0, 0, 0), emit=REDL, power=5)
    for q in (-1, 1): cyl(.25, .14, M['chrome'], (q * 1.45, -.05, .98), (rad(90), 0, 0), bev=.03, parent=T); cyl(.19, .16, hl, (q * 1.45, -.06, .98), (rad(90), 0, 0), parent=T); cyl(.09, .14, rl, (q * .98, -.05, .98), (rad(90), 0, 0), parent=T)
    amb = (1, .36, .03); W_ = [(sign(c.s(5, 0), 1.0, (0, -.20, 5.72), amb, 'dark', .05, .01, 1.5, fit=2.4, parent=T), c.w(5, 0)), (sign(c.s(5, 1) + c.s(5, 2), .9, (0, -.20, 4.94), amb, 'dark', .05, .01, 1.5, fit=3.5, parent=T), c.w(5, 1))]
    area((-5, -4, 5), (0, 0, 3), 1.6, 1300, WARM, 8); area((5, -3, 4), (0, 0, 2.6), 1.2, 1100, COLD, 8); area((0, -7, 1), (0, 0, 2), 2, 260, (1, .9, .8), 20); cam = camera((0, -9, 2), (0, 0, 3), 42, 4); card(cam, 1.1)
    def anim(t):
        k = out(t / .85, 3); T.location = (.012 * math.sin(t * 60) * (1 - k), mix(26, 0, k), .02 * math.sin(t * 47) * (1 - k))
        for o, w in W_: lit(o, t - w, c.kick(t))
        cam_to(cam, (mix(1.5, -.55, ease(t / 1.2)), mix(-9.4, -9.9, k), mix(1.3, 2.3, k)), (0, 0, mix(3.0, 3.42, k)), (0, T.location.y, 4.5), lens=43 + 2 * c.kick(t))
    return anim

def block(c):
    world((.007, .009, .018), 1); cn = mat('cn', (.055, .056, .062), 0, .7, bump=.35, bump_scale=3, rough_var=.1)
    for i, (x, y, w_, h, s) in enumerate(((-4.6, 3, 4.2, 15, 1), (4.6, 3, 4.2, 15, 2), (-6.0, 11, 4.6, 19, 3), (6.0, 11, 4.6, 19, 4))):
        house(x, y, w_, 6, h, cn, s, nx=8, p=.45, power_=1.0); q = -1 if x > 0 else 1
        for k in range(14): box((.5, 1.5, .5), M['dark'], (x + q * (w_ / 2 + .16), y - 1.5 + 3 * (k % 2), .9 + k * 1.05), bev=.02)
    box((7.4, 4, 22), cn, (0, 24, 11), bev=0); obj(window_wall(7.0, 21, 12, 30, 9, .30, .24, .7), (0, 21.96, .4)); plane(60, 90, mat('road', (.018, .018, .021), 0, .22, rough_var=.12, rough_scale=1.2, coat=.9, bump=.3, bump_scale=20), (0, 30, 0)); bd = mat('bd', (.008, .008, .010), 0, .4)
    P = [((6, 0), 1.9, 15.1, 2.0, None), ((6, 1), 1.9, 12.9, 3.6, None), ((6, 2), 2.9, 10.0, 6.9, GOLDL)]; ws = []
    for (l, k), sz, z, fit, col in P: ws.append((sign(c.s(l, k), sz, (0, 21.4, z), col or (1, .80, .55), 'gold', .5, .04, 1.1 if col else 1.6, fit=fit), c.w(l, k)))
    box((7.38, .2, 7.6), bd, (0, 21.84, 12.4), bev=.02); moon(3.0, .8).location = (9, 60, 41); a1 = area((-7, 10, 18), (0, 22, 11), 3, 1700, WARM, 6); area((7, 9, 14), (0, 22, 11), 2, 1500, COLD, 6); spot((-1, -4, 3), (-4.6, 2, 8), 1600, WARM, 70, .6, .4); spot((1, -4, 3), (4.6, 2, 8), 1600, COLD, 70, .6, .4); cam = camera((0, -6, 2), (0, 20, 10), 34, 8); card(cam, .5)
    def anim(t):
        k = t / c.len
        for o, w in ws: lit(o, t - w, c.kick(t))
        cam_to(cam, (mix(1.0, -.5, k), mix(-7, 3.2, out(k, 2)), mix(.8, 3.6, k)), (0, 21, mix(8.0, 10.6, out(k, 2))), (0, 21, 11), lens=33 + 2 * c.kick(t), roll=rad(mix(5, -2, k)))
    return anim

def untouchable(c):
    plane(40, 40, M['marble'], (0, 0, 0)); plane(40, 24, mat('w', '#1c1b1d', 0, .6, bump=.35, bump_scale=6), (0, 3.0, 9), (rad(90), 0, 0)); cr = crown(M['gold'], ice(), s=1.22); velvet = mat('vel', (.22, .006, .010), 0, .8, sheen=1.0, bump=.2, bump_scale=60)
    obj(lathe([(0, 1.02), (.98, 1.02), (1.02, .98), (1.02, .86), (.86, .80), (.80, .20), (1.0, .14), (1.06, .10), (1.06, 0)], M['dark'], 96)); [obj(tube([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, 100, endpoint=False)], .022, M['gold'], True, 8)) for r, z in ((1.03, .92), (1.07, .06))]; o = ball(.78, velvet, (0, 0, 1.12), 48); o.scale = (1.05, 1.05, .24)
    L = []; ls = mat('laser', (0, 0, 0), emit=REDL, power=8); box_ = [(-1.72, .9), (1.72, .9)]
    for q in (-1, 1): box((.24, .30, 4.3), M['dark'], (q * 1.80, -.9, 2.15), bev=.03); box((.03, .06, 4.1), M['gold'], (q * 1.70, -1.07, 2.15), bev=.008)
    B = [(.55, .55), (1.15, 1.15), (1.75, 1.75), (2.35, 2.35), (2.95, 2.95), (3.55, 3.55), (.6, 2.6), (2.6, .6), (1.6, 3.6), (3.6, 1.6)]
    for z0, z1 in B: l = math.hypot(3.5, z1 - z0); L.append(cyl(.0115, l, ls, (0, -.9, (z0 + z1) / 2), (0, math.atan2(3.5, z1 - z0), 0), n=10)); [cyl(.05, .07, M['chrome'], (q * 1.69, -.9, z0 if q < 0 else z1), (0, rad(90), 0), n=16) for q in (-1, 1)]
    w = rows(c, [(7, (0,), 1.0, (0, -.95, 4.75), 3.45, GOLDL)]); area((-5, -3, 6), (0, 0, 2), 1.2, 520, WARM, 6); area((5, -1, 4), (0, 0, 2), .8, 520, COLD, 6); area((0, -5, 9), (0, 0, 1), 3, 240, (1, .95, .88)); top = spot((0, -.5, 8), (0, 0, 1), 700, (1, .9, .75), 28, .5, .2); cam = camera((0, -9, 3), (0, 0, 2), 46, 4); card(cam, .9)
    def anim(t):
        cr.location = (0, 0, 2.16 + .03 * math.sin(t * 4)); cr.rotation_euler.z = rad(-38 + 52 * ease(t / c.len))
        for i, o in enumerate(L): o.hide_render = t < .05 + i * .035 or (int(t * 30) + i) % 23 == 0
        power(ls, 7 + 6 * c.kick(t)); w(t, c.kick(t)); arrive(cam, c, t, (-1.6, -8.6, 1.5), (.35, -9.9, 2.8), (0, 0, 2.5), (0, 0, 2.62), (0, -.4, 2.2), lens=45, d=.9)
    return anim

def lamp(c):
    back_wall(.55, '#201d1c', .5, 6); sh = mat('enamel', (.012, .012, .014), 0, .16, coat=.9); inn_ = mat('inner', (.86, .80, .70), 0, .4, emit=(1, .72, .36), power=0); L = lamp_shade(sh, inn_, 1.25); L.location = (0, -.9, 2.45); obj(tube([(0, 0, .8), (0, 0, 3)], .03, M['black'], n=8), parent=L); obj(tube([(1.29 * math.cos(a), 1.29 * math.sin(a), -.13) for a in np.linspace(0, TAU, 120, endpoint=False)], .03, M['gold'], True, 8), parent=L); bulb = mat('bulb', (.9, .85, .7), 0, .2, emit=(1, .74, .38), power=0); ball(.30, bulb, (0, 0, -.02), 32, L)
    K = empty((1.52, -.95, 2.5)); be = bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=.042), M['gold'], 'bead', 180); [obj(be, (0, 0, .9 - i * .094), parent=K) for i in range(44)]; z = .9 - 44 * .094; obj(lathe([(.02, .10), (.07, .08), (.16, -.10), (.20, -.26), (.14, -.38), (0, -.41)], M['gold'], 48), (0, 0, z), parent=K); box((.5, .3, .25), M['dark'], (1.46, -.9, 3.75), bev=.03)
    w = rows(c, [(8, (0,), 1.15, (-.25, .42, 1.15), 2.5), (8, (1,), 1.9, (-.25, .42, -.10), 1.9, REDL, 'gold', .8), (8, (2,), .95, (-.25, .42, -1.20), 2.1), (8, (3,), 1.7, (-.10, .42, -2.60), 3.0, GOLDL)]); sp = spot((0, -1.0, 2.35), (0, .2, -2), 0, (1, .74, .42), 100, .5, .25); area((-4.5, -3, 3.5), (0, 0, 0), 1, 190, WARM, 7); area((4.5, -2.5, .5), (0, 0, 0), .7, 260, COLD, 7); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.6); card(cam, .6); t1 = c.w(8, 0) + .09
    def anim(t):
        p = ease(prog(t, t1 - .14, .14)) * (1 - ease(prog(t, t1 + .05, .2))); K.location.z = 2.5 - .42 * p; K.rotation_euler.y = rad(5) * math.exp(-2.5 * max(0, t - t1)) * math.sin(9 * (t - t1)) * (t > t1); on = 0 if t < t1 else .4 if t < t1 + .04 else .1 if t < t1 + .08 else 1
        sp.data.energy = 420 * on; power(inn_, 1.1 * on); power(bulb, 9 * on); L.rotation_euler = (0, rad(5) * math.sin(t * 5 + 1), 0); w(t, c.kick(t)); arrive(cam, c, t, (-1.7, -6.9, 1.2), (.2, -10.1, 0), (0, 0, .9), (0, 0, .08), (0, .2, 0), d=.6)
    return anim

SHOTS = [(0.0, bass), (1.25, gang), (2.22, carte), (3.65, ortsschild), (4.95, goal), (6.64, bahn), (7.86, block), (8.56, untouchable), (9.84, lamp)]
