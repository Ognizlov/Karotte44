"""3D film for "latenight": black, steel and gold, one real object for every line."""
from kit import *
from things import *
from things2 import *

START, END = 0.0, 23.53 # ten bars, so the film loops on the beat
FIX = [(4, 0, 9.55), (7, 0, 16.86), (7, 7, 18.43), (9, 0, 21.08), (9, 1, 21.40), (9, 7, 22.93)]
KICKS = sorted(round(2.353 * i + p, 3) for i in range(11) for p in (-0.05, 0.39, 1.70))
REDL, GREEN, GOLDL = (1, .012, .004), (.03, 1, .14), (1, .40, .045)

def rows(c, L):
    """Puts up words: (line, words, size, place, widest, colour, side metal, brightness). Returns run(t)."""
    W_ = []
    for li, ks, size, loc, fit, *r in L: r = list(r) + [None] * 3; W_.append((sign(c.s(li, *ks), size, loc, r[0] or (1, .80, .55), r[1] or 'gold', depth=.18, fit=fit, k=r[2] or (.95 if r[0] is GOLDL else 1.5), stand=len(loc) > 3), c.w(li, ks[0])))
    def run(t, hit=0.0):
        for i, (o, w) in enumerate(W_): lit(o, t - w, hit)
    return run

def lights(warm=420, cold=320, top=140, at=(0, 0, 0), d=1.0):
    area((-4.5 * d, -3 * d, 3.5 * d), at, 1.0, warm, WARM, 7); area((4.5 * d, -2.5 * d, 0.5), at, .7, cold, COLD, 7); area((0, -7 * d, 5 * d), at, 4, top, (1, .95, .88))

def back_wall(y=1.0, col='#1c1c1f', b=.35, s=7): return plane(40, 40, mat('w', col, 0, .62, rough_var=.1, bump=b, bump_scale=s, bump_detail=10), (0, y, 0), (rad(90), 0, 0))

def tower(c):
    from scipy.interpolate import PchipInterpolator
    front = mat('front', (0.05, 0.052, 0.058), 0.9, 0.34, rough_var=.1, bump=.1, bump_scale=30); top = 21.0; w, d = 4.2, 4.0; box((w, d, top + 10), front, (0, d / 2, top / 2 - 5), bev=.04); obj(window_wall(w - .34, top + 9, 15, 60, 4, .30, .30, .8), (0, -.02, -9.2))
    led = mat('led', (1, .6, .25), emit=(1, .50, .17), power=7)
    for i in range(6): box((.07, .16, top + 9.6), M['dark'] if 0 < i < 5 else M['goldrough'], (-w / 2 + .17 + i * (w - .34) / 5, -.07, top / 2 - 4.9), bev=.01)
    for z in np.arange(-6, top + .1, 3.0): box((w + .16, .22, .20), front, (0, -.06, z), bev=.03); box((w, .04, .035), led, (0, -.19, z - .03), bev=0)
    box((w - 1, d - 1, 1.6), front, (0, d / 2, top + .8), bev=.04); box((w - 2.2, d - 2, 1.3), front, (0, d / 2, top + 2.2), bev=.04); cyl(.09, 5, M['steel'], (0, d / 2, top + 5.2), r2=.03); beacon = mat('beacon', (0, 0, 0), emit=REDL, power=9); ball(.14, beacon, (0, d / 2, top + 7.7))
    rnd = random.Random(8); dk = mat('dk', (0.02, 0.022, 0.028), 0, .7)
    for i in range(26): x = rnd.uniform(4.5, 22) * (-1 if i % 2 else 1); y = rnd.uniform(9, 46); house(x, y, rnd.uniform(3, 5.5), 4, rnd.uniform(9, 13) + y * .16 * rnd.random(), dk, i, p=.42, z=-9 + 2, power_=.9)
    for i in range(9): house((i - 4) * 9 + rnd.uniform(-2, 2), 58 + rnd.uniform(0, 8), 6.5, 4, rnd.uniform(12, 22), dk, 40 + i, p=.35, z=-7, power_=.7, sides=False)
    moon(4.2, .8).location = (13.5, 78, 38); world((.006, .009, .019), 1)
    P = [((0, 0), 4.5, 2.6, -9, None), ((0, 1), 7.5, 3.5, 0, GOLDL), ((0, 2), 10.5, 2.6, 0, None), ((0, 3), 13.5, 2.6, 0, None), ((0, 4), 16.5, 3.5, 0, GOLDL)]; ws = []
    bd = mat('bd', (.008, .008, .010), 0, .35, coat=.3)
    for (l, k), z, fit, w0, col in P: box((w - .02, .14, 1.62), bd, (0, -.10, z), bev=.02); ws.append((sign(c.s(l, k), 1.9, (0, -.34, z), col or (1, .80, .55), 'gold', .30, .025, 1.0 if col else 1.5, fit=fit), c.w(l, k) if w0 == 0 else -.2))
    f = PchipInterpolator([-.2, 0, .45, 1.0, 1.35, 1.75, 2.2], [3.7, 4.2, 6.9, 10.0, 12.6, 15.6, 17.1]); a1 = area((-6, -7, 0), (0, 0, 0), 2, 620, WARM, 5); a2 = area((6.5, -5, 0), (0, 0, 0), 1.4, 520, COLD, 6); cam = camera((0, -12, 3), (0, 0, 3), 42, 5.6); card(cam, .7, (1, .92, .82))
    def anim(t):
        u = float(f(t)); hit = c.kick(t, 10)
        for o, w_ in ws: lit(o, t - w_, hit)
        a1.location.z, a2.location.z = u + 5, u + 2; look(a1, (0, 0, u + 1)); look(a2, (0, 0, u + 1)); s = math.sin(t * 1.9 + .3)
        cam_to(cam, (2.3 * s - 1.0, -11.6, u - 1.9), (0.0, 0, u + .75), (0, -.3, u + .7), roll=rad(2.2) * math.sin(t * 2.4), lens=39 + 1.6 * hit)
    return anim

def bill(c):
    br = mat('brushed', (0.40, 0.41, 0.43), 1, .30, bump=.30, bump_scale=9, bump_detail=8, stretch=(1, 40, 90), rough_var=.08, rough_scale=2); box((7, .3, 12), br, (0, .15, 0), bev=0); s = -.42
    for x in (-1.78, 1.78):
        for z in (-3.1, 3.3): cyl(.10, .06, M['steel'], (x, -.02, z), (rad(90), 0, 0), bev=.02); box((.13, .02, .022), M['black'], (x, -.055, z), (0, rad(35), 0), bev=0)
    rbox(3.25, 1.45, .22, .26, M['dark'], (0, -.08, s), .05); led = mat('led', (0, 0, 0), emit=GOLDL, power=2); o = rbox(2.36, .44, .10, .14, led, (0, -.17, s), .02); rbox(2.24, .33, .12, .10, M['black'], (0, -.18, s), .02); pap = Money().paper; d = np.array((0, 3.1, 1.25)); d = d / np.linalg.norm(d); n = note_sheet(pap, 3.5, 1.80, (0, -.15, s), d); ch = []
    for q in (-1, 1):
        for i in range(4): m = mat(f'ch{q}{i}', (.05, .03, .01), 0, .4, emit=GOLDL, power=0); o = outline([(-.17, -.13), (0, .04), (.17, -.13), (.17, 0), (0, .17), (-.17, 0)], .05, m, .012); o.location = (q * 1.55, -.03, s - 1.25 - .36 * i); ch.append((m, 3 - i))
    w = rows(c, [(1, (0,), 1.0, (0, -.12, 2.75), 2.9), (1, (1,), 1.0, (0, -.12, 1.80), 3.1), (1, (2,), 1.3, (0, -.12, .78), 3.5, GOLDL)]); lights(330, 300, 90); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.6); card(cam, .7); t1 = c.w(1, 2)
    def anim(t):
        q = .25 * out(prog(t, -.1, .35)) + .75 * inn(prog(t, .30, t1 - .30 + .12), 2.0); n.location = tuple(d * (-1.0 + 4.75 * q)); w(t, c.kick(t)); power(led, 2 + 9 * pulse(t, [t1 + .05], 6))
        for m, i in ch: power(m, 3.0 * max(0, math.sin((t * 3.2 - i / 4) * TAU)) ** 2 + .15)
        cam_to(cam, (mix(2.0, .15, out(t / .8)), mix(-7.6, -9.9, out(t / .6)), mix(-1.0, .0, out(t / .7))), (0, 0, mix(-.5, .05, out(t / .5))), (0, -.4, s + .3), lens=50 + 2.4 * c.kick(t))
    return anim

def slot(c):
    blk = mat('lack', (.012, .010, .011), 0, .16, coat=.8, rough_var=.05); W2, hw, h0, h1 = 2.0, 1.60, -1.42, .52; g = M['gold']
    for sz, lo in (((W2 * 2, .5, 3.4), (0, .25, h1 + 1.7)), ((W2 * 2, .5, 3.2), (0, .25, h0 - 1.6)), ((W2 - hw, .5, h1 - h0), (-(W2 + hw) / 2, .25, (h0 + h1) / 2)), ((W2 - hw, .5, h1 - h0), ((W2 + hw) / 2, .25, (h0 + h1) / 2))): box(sz, blk, lo, bev=0)
    zc = (h0 + h1) / 2; P = [(x, -.05, z + zc) for x, z in round_rect(hw * 2 + .08, h1 - h0 + .08, .06)]; obj(tube(P, .075, g, True, 16)); r = tex(mat('reel', (1, 1, 1), 0, .34, coat=.4), reel_picture()); R = [reel(r, 1.16, .99) for _ in range(3)]; inn_ = box((3.4, .1, 2.2), M['black'], (0, 1.6, zc), bev=0)
    for i, o in enumerate(R): o.location = ((i - 1) * 1.045, 1.22, zc)
    for q in (-1, 1): box((.03, .10, h1 - h0), g, (q * .522, .10, zc), bev=.01); o = outline([(0, -.13), (.24, 0), (0, .13)], .06, mat('arr', (.3, .01, .01), 0, .3, emit=REDL, power=.8), .01); o.location = (q * -1.66, -.10, zc); o.scale.x = q
    area((0, .02, h1 - .10), (0, .3, zc), 2.9, 34, (1, .93, .82), .1); area((0, .02, h0 + .10), (0, .3, zc), 2.9, 16, (1, .85, .65), .1)
    bd = rbox(3.86, 1.35, .16, .20, M['dark'], (0, -.06, 1.72), .04); B = [mat(f'b{i}', (.3, .2, .1), 0, .2, emit=(1, .66, .30), power=1) for i in range(3)]; bm_ = [bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.062), m, 'bulb', 180) for m in B]; pts = np.array(round_rect(3.66, 1.15, .14, 6)); pp = np.concatenate([pts, pts[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]); nb = 42
    for i in range(nb): q = s[-1] * i / nb; obj(bm_[i % 3], (np.interp(q, s, pp[:, 0]), -.17, 1.72 + np.interp(q, s, pp[:, 1])))
    w = rows(c, [(1, (3, 4), .62, (0, -.10, 2.92), 2.0), (1, (5,), 1.1, (0, -.16, 1.70), 3.15, REDL, 'gold', .8)])
    for i in range(5): m = mat(f'k{i}', (.25, .16, .06) if i != 2 else (.3, .01, .01), 0, .2, coat=.5, emit=GOLDL if i != 2 else REDL, power=.5); rbox(.58, .36, .16, .08, g, ((i - 2) * .74, -.05, -2.02), .03); rbox(.48, .26, .20, .06, m, ((i - 2) * .74, -.09, -2.02), .03)
    rbox(2.9, .62, .10, .12, g, (0, -.02, -2.86), .03); rbox(2.74, .48, .12, .10, M['black'], (0, -.03, -2.86), .02); me = coin(M['gold'], .17); rnd = random.Random(4); C = [(obj(me), rnd.uniform(-1.2, 1.2), rnd.gauss(0, 1.0), rnd.uniform(-3.4, -1.2), rnd.uniform(3.2, 7.0), rnd.uniform(0, .20), rnd.uniform(8, 20)) for _ in range(46)]
    lights(300, 280, 80); cam = camera((0, -11, 0), (0, 0, 0), 50, 3.6); card(cam, .6); T = [c.w(1, 5) + .02, c.w(1, 5) + .30, c.w(1, 5) + .58]
    def anim(t):
        for o, tt in zip(R, T): l = t - tt; o.rotation_euler.x = 15.5 * max(0, -l) + (.10 * math.exp(-11 * l) * math.sin(30 * l) if l > 0 else 0)
        w(t, c.kick(t)); win = t > T[2]
        for i, m in enumerate(B): power(m, 5.5 if int(t * (16 if win else 9)) % 3 == i else .5)
        for o, x, vx, vy, vz, dl, sp in C: l = t - T[2] - dl; o.hide_render = l < 0; l = max(0, l); o.location = (x * .8 + vx * l, -.15 + vy * l, -2.85 + vz * l - 7 * l * l); o.rotation_euler = (sp * l, sp * .6 * l + x, 0)
        cam_to(cam, (mix(-2.0, .25, out(t / 1.0)), mix(-8.6, -10.9, out(t / .8)), mix(-.9, .05, out(t / .8))), (0, 0, mix(-.4, .12, out(t / .6))), (0, 0, 0), lens=50 + 2.4 * c.kick(t))
    return anim

def fly(c):
    world((.007, .010, .022), 1); cl = mat('cloud', (.13, .155, .235), 0, 1.0, bump=.6, bump_scale=3.5, bump_detail=10); dk = cloud_deck(cl); dk.location = (0, -9, -.6)
    body = mat('jet', (.012, .012, .014), .3, .14, coat=1.0, rough_var=.03); j = jet(body, M['gold'], mat('gl', (.004, .005, .008), 0, .03, coat=1), mat('cab', (0, 0, 0), emit=(1, .72, .36), power=6)); j.scale = (.56,) * 3
    nav = mat('nav', (0, 0, 0), emit=REDL, power=14); ball(.05, nav, (-1.72, -3.84, .5), 12, j); st = mat('strobe', (0, 0, 0), emit=(1, .95, .9), power=0); ball(.05, st, (-3.5, 0, 2.02), 12, j)
    P = [((2, 0), 14, 1.75, 4.2), ((2, 1), 5.0, 1.35, 5.9), ((2, 2, 3), .4, .95, 4.3), ((2, 4), -2.5, .80, 3.4)]; ws = []
    for (l, *k), y, z, fit in P: col = GOLDL if len(k) == 1 and k[0] in (1, 4) else (1, .80, .55); ws += [(sign(c.s(l, q), 9, (x, y, z), col, 'steel', .5, .04, 1.0 if col is GOLDL else 1.5, fit=f_), c.w(l, q)) for q, x, f_ in ([(k[0], 0, fit)] if len(k) == 1 else [(k[0], -fit * .27, fit * .44), (k[1], fit * .27, fit * .44)])]
    moon(4.6, .85).location = (12, 95, 16); key_ = D.lights.new('sun', 'SUN'); key_.energy = 1.5; key_.color = (.62, .74, 1); key_.angle = .03; o = link(D.objects.new('sun', key_)); o.location = (8, 30, 30); look(o, (0, 0, 0))
    area((-6, -9, 10), (0, 1, 5), 3, 1500, WARM, 3); area((6, -4, 9), (0, 1, 5.5), 2, 1300, COLD, 4); spot((5, 9, 10), (0, 0, 5.2), 9500, (.72, .84, 1), 30, .6, .3); spot((-7, 6, 9), (0, 0, 5.2), 3200, (1, .78, .5), 30, .6, .3); cam = camera((0, -11, 6), (0, 2, 5), 40, 8); card(cam, .9, (.9, .93, 1), lo=.12)
    for o, _ in ws: # no letters mirrored in the wings
        for q in (o, *o.children_recursive): q.visible_glossy = False
    def anim(t):
        k = t / c.len; j.location = (mix(-2.4, .15, out(t / 1.6, 2)) + .40 + .1 * math.sin(t * 2), mix(-1.0, 1.0, k), mix(5.15, 5.45, out(t / 1.5, 2))); j.rotation_euler = (rad(-20 + 5 * math.sin(t * 1.7)), rad(-21 + 3 * k), rad(-36 + 5 * k)); power(st, 25 * (t * 1.7 % 1 < .1))
        dk.location = (0, -5 - 3.4 * t, -.75)
        for o, w_ in ws: lit(o, t - w_, c.kick(t))
        cam_to(cam, (mix(.9, -.3, ease(k)), -11.0, mix(4.5, 6.0, out(t / 1.4))), (0, 4, mix(1.2, 1.55, out(t / 1.4))), (0, 0, 5.0), lens=41 + 1.8 * c.kick(t), roll=rad(-2 + 3 * k))
    return anim

def eyes(c):
    back_wall(.35, '#1f1d1d', .5, 9); E = []; lid = mat('lid', (.10, .075, .05), .9, .34, rough_var=.1, bump=.2, bump_scale=40);
    r, b, u, l, hairs = eye(1.45, lid, M['gold'], M['black']); r.location = (0, -.35, .10); E.append((b, u, l)); ring(1.66, .13, M['dark'], (0, -.02, .10)); ring(1.80, .035, M['gold'], (0, -.06, .10))
    w = rows(c, [(3, (0,), 1.4, (0, .22, 2.65), 3.4), (3, (1,), 2.0, (0, .22, -2.55), 2.4, GOLDL)]); lights(380, 330, 130); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.0); card(cam, .9); t1 = c.w(3, 1)
    def anim(t):
        k = inn(prog(t, t1 - .10, .15), 2); f = 1 - k + .04 * spring(t - t1 - .05, 9, 12)
        for b, u, l in E: u.rotation_euler.x = -rad(mix(-3, 36, f)); l.rotation_euler.x = rad(mix(1, 30, f)); b.rotation_euler = (rad(4 * math.sin(t * 7)), 0, rad(-20 + 40 * ease(prog(t, .02, .22))) * (1 - .8 * ease(prog(t, .2, .12))))
        for h in hairs: h.rotation_euler.x = rad(mix(72, 0, clamp(f)))
        w(t, c.kick(t)); cam_to(cam, (mix(-.9, .15, out(t / .6)), mix(-7.2, -9.7, out(t / .55)), mix(.4, 0, out(t / .5))), (0, 0, 0), (0, -1.6, .1), lens=50 + 2.4 * c.kick(t))
    return anim

def tokyo(c):
    world((.010, .007, .016), 1); wet = mat('wet', (.012, .012, .015), 0, .10, rough_var=.09, rough_scale=1.6, coat=1, bump=.18, bump_scale=2.4); plane(60, 120, wet, (0, 30, 0)); red = mat('tw', (.62, .045, .018), 0, .38, coat=.3, emit=(1, .05, .012), power=.12); t_ = lattice_tower(red, 17.5, 7.4); t_.location = (.2, 27, 0)
    for x, y, z, e in ((-3.5, 21, .5, 2600), (4, 21, .5, 2600), (0, 24, 9, 1500), (0, 20, 14, 1500)): spot((x, y, z), (.2, 27, z + 6), e, (1, .42, .20), 70, .6, .4)
    dk = mat('dk', (.026, .026, .032), 0, .55, bump=.3, bump_scale=5); jp = lambda s, x, y, z, size, col, q: [sign(ch, size, (x, y, z - i * size * 1.12), col, 'dark', .10, .01, 1.2, 'jp', rot=(90, 0, 90 * q * -1 if False else 0)) for i, ch in enumerate(s)]
    H = [(-4.3, 5, 3.2, 8.5), (4.4, 6.5, 3.2, 9.5), (-5.2, 11, 4, 11), (5.4, 13, 4, 8), (-6.6, 18, 5, 9), (7.4, 20, 5, 12)]
    for i, (x, y, w_, h) in enumerate(H): house(x, y, w_, 5, h, dk, 60 + i, nx=round(w_ / .34), p=.34, power_=.42)
    for s, x, y, z, size, col in (('東京', -2.05, 2.0, 5.3, .85, REDL), ('夜', 2.10, 3.6, 5.9, .95, GOLDL), ('居酒屋', 3.1, 8.6, 7.6, .9, (.35, .75, 1)), ('音楽', -2.75, 8.0, 7.0, .95, GOLDL)):
        n = len(s); hh = n * size * 1.12 + .25; box((size + .3, .22, hh), M['dark'], (x, y + .14, z - (n - 1) * size * .56), bev=.03)
        for i, ch in enumerate(s): lit(sign(ch, size, (x, y, z - i * size * 1.12), col, 'dark', .08, .008, 1.0 if col != REDL else .7, 'jp'), 9)
    lan = mat('lan', (.5, .03, .01), 0, .6, emit=(1, .07, .012), power=.55); L = []
    for i in range(5): o = lantern(lan, M['black'], .30); o.location = ((i - 2) * .98, 3.2, 4.35 - .10 * (2 - abs(i - 2))); L.append(o)
    obj(tube([(x, 3.2, 5.32 + .012 * x * x) for x in np.linspace(-3.4, 3.4, 30)], .018, M['black'], n=6))
    box((3.9, .9, .95), M['dark'], (0, .9, .47), bev=.05); box((3.94, .94, .05), M['gold'], (0, .9, .90), bev=.01); rbox(3.45, .72, .12, .08, mat('bo', (.010, .010, .012), 0, .5), (0, 1.70, 3.02), .02); w1 = sign(c.s(3, 2, 3, 4), .75, (0, 1.6, 3.02), fit=3.05, depth=.12); o = sign(c.s(3, 5), 1.7, (0, .8, .95), (1, .80, .55), 'gold', .34, .03, 1.5, fit=3.3, stand=True); w3 = sign(c.s(3, 6), 1.0, (0, -.6, 0), fit=2.0, stand=True, depth=.25); box((3.3, .10, .10), M['dark'], (0, 1.72, 2.68), bev=.02); [cyl(.05, 3.0, M['dark'], (q * 1.55, 1.72, 1.5)) for q in (-1, 1)]
    area((-3, -6, 5), (0, 0, 1), 2, 260, WARM, 4); area((4, -4, 3), (0, 1, 1), 1, 160, COLD, 4); point((0, 1.2, .9), 45, REDL, .3); cam = camera((0, -9, 1), (0, 0, 2), 36, 4); card(cam, .5)
    def anim(t):
        for i, l in enumerate(L): l.rotation_euler = (rad(4) * math.sin(t * 4 + i), rad(5) * math.sin(t * 3.4 + i * 1.3), 0)
        lit(w1, t - c.w(3, 2)); lit(o, t - c.w(3, 5), c.kick(t)); lit(w3, t - c.w(3, 6)); k = t / c.len
        cam_to(cam, (mix(-1.0, .55, ease(k)), mix(-9.6, -8.2, k), mix(.9, 1.55, out(t / 1.0))), (0, 4, mix(3.2, 3.35, k)), (0, 1.5, 2), lens=34 + 1.6 * c.kick(t))
    return anim

def pin(c):
    rnd = random.Random(12); gr = mat('street', (.030, .030, .034), 0, .32, coat=.4, rough_var=.1); plane(40, 40, gr, (0, 0, 0)); A = mat('bl', (.16, .165, .18), .8, .34, rough_var=.08); B = mat('bl2', (.42, .27, .10), 1, .30); led = mat('route', (1, .5, .1), emit=(1, .50, .13), power=4.5); st = .98; px, py = 1 * st, -1 * st + .0
    for i in range(-6, 8):
        for j in range(-5, 6):
            if (i, j) == (1, -1) or j < -2: continue
            x0, y0, s = (i - .0) * st, (j - .0) * st, st - .24
            for a, b, w_, d in random.Random(i * 31 + j).choice([[(0, 0, 1, 1)], [(-.25, 0, .48, 1), (.25, 0, .48, 1)], [(-.25, -.25, .48, .48), (.25, -.25, .48, .48), (-.25, .25, .48, .48), (.25, .25, .48, .48)], [(0, -.25, 1, .48), (-.25, .25, .48, .48), (.25, .25, .48, .48)]]): h = rnd.uniform(.08, .5) * (1.0 if j > -2 else .5); box((w_ * s, d * s, h), A if rnd.random() < .82 else B, (x0 + a * s, y0 + b * s, h / 2), bev=.015, seg=2)
    hs = st / 2; route = [(-4.5, 4 * st + hs), (-1 * st - hs, 4 * st + hs), (-1 * st - hs, 2 * st + hs), (hs, 2 * st + hs), (hs, -1 * st)];
    for (x0, y0), (x1, y1) in zip(route, route[1:]): box((abs(x1 - x0) + .07, abs(y1 - y0) + .07, .03), led, ((x0 + x1) / 2, (y0 + y1) / 2, .02), bev=0)
    px, py = 1 * st, -1 * st; ro = mat('pin', (.50, .012, .008), 0, .16, coat=.9, emit=REDL, power=.05); R = .62; ang = math.acos(R / 1.75); P = [(0, -1.75 + .02)] + [(R * math.sin(math.pi - a), -R * math.cos(math.pi - a)) for a in np.linspace(math.pi - (math.pi / 2 - (math.pi / 2 - ang)), 0, 40)][0:]
    a0 = math.pi - ang; P = [(0.0, -1.75), (.03, -1.70)] + [(R * math.sin(a), R * math.cos(a)) for a in np.linspace(a0, 0, 44)]; pn = empty(); obj(lathe(P, ro, 96, angle=180), parent=pn); ball(.30, M['gold'], (0, -.42, .10), 48, pn); ring(.33, .05, M['gold'], (0, -.50, .10), pn).rotation_euler.x = rad(-8)
    rg = [mat(f'rg{i}', (0, 0, 0), emit=REDL, power=0) for i in range(3)]; RG = [obj(tube([(math.cos(a), math.sin(a), 0) for a in np.linspace(0, TAU, 120, endpoint=False)], .022, m, True, 8)) for m in rg]
    wl = mat('w', '#1c1c1f', 0, .6, bump=.35, bump_scale=6); plane(40, 24, wl, (0, 5.6, 10), (rad(90), 0, 0)); w = rows(c, [(4, (0, 1), 1.15, (0, 5.45, 5.35), 4.0), (4, (2,), 1.6, (0, 5.45, 3.95), 4.6), (4, (3, 4, 5), 1.0, (0, -3.05, 0, 1), 3.5, GOLDL)])
    lights(1500, 1200, 420, (0, 1, 0), 1.5); cam = camera((0, -10, 6), (0, 0, 1), 42, 5); card(cam, .8); t1 = c.w(4, 3)
    def anim(t):
        q = prog(t, t1 - .22, .22); l = t - t1; pn.location = (px, py, 1.75 + 8 * (1 - inn(q, 2)) + (.10 * abs(math.sin(l * 22)) * math.exp(-11 * l) if l > 0 else 0)); pn.rotation_euler.z = rad(-30) * (1 - q) + rad(14) * math.sin(t * 2.2); pn.scale = (1, 1, 1 - .12 * pulse(t, [t1], 16)); pn.hide_render = q <= 0; w(t, c.kick(t))
        for i, (o, m) in enumerate(zip(RG, rg)): l = t - t1 - i * .16; k = clamp(l / .8); o.location = (px, py, .05); r = .15 + 2.6 * out(k, 2); o.scale = (r, r, 1); power(m, 5 * (1 - k) if l > 0 else 0); o.hide_render = l <= 0 or k >= 1
        k = t / c.len; cam_to(cam, (mix(-1.8, .8, ease(k)), mix(-9.0, -10.2, out(t / 1.0)), mix(7.6, 6.2, out(t / 1.0))), (0, 1.3, mix(1.15, 1.35, out(t / .9))), (px * .5, py, .6), lens=42 + 2 * c.kick(t))
    return anim

def ringing(c):
    plane(40, 40, M['marble'], (0, 0, 0)); plane(40, 24, mat('w', '#1d1c1e', 0, .6, bump=.35, bump_scale=6), (0, 2.6, 8), (rad(90), 0, 0)); scr = tex(mat('scr', (0, 0, 0), 0, .10, coat=.6), call_picture(), 1.1, True); p = phone(scr, M['dark'], 4.1); p.location = (0, 0, 2.28); cyl(1.15, .16, M['gold'], (0, .05, .08), bev=.04, n=120); box((1.5, .30, .24), M['dark'], (0, .05, .26), bev=.05); rg = []
    for i in range(3): m = mat(f'rg{i}', (0, 0, 0), emit=GREEN, power=0); rg.append((rbox_ring(m), m, i))
    w = rows(c, [(4, (6, 7), .95, (0, 2.45, 6.65), 4.1), (4, (8,), 1.1, (0, -1.75, 0, 1), 3.35, GREEN, 'steel', .75)]); area((-5, -3, 6), (0, 0, 2), 1.2, 420, WARM, 6); area((5, -2, 4), (0, 0, 2), .8, 400, COLD, 6); area((0, -6, 8), (0, 0, 1), 3, 150, (1, .95, .88)); cam = camera((0, -10, 3), (0, 0, 3), 46, 3.6); card(cam, .2); t1 = c.w(4, 8)
    def anim(t):
        buzz = max(0, math.sin(TAU * t * 1.7 + .6)) ** .5 * (t > .05); p.rotation_euler = (rad(-3), rad(1.3) * math.sin(t * 118) * buzz, rad(mix(38, -10, out(t / .8))) + rad(5) * math.sin(t * 2.4)); p.location.x = .022 * math.sin(t * 131) * buzz; w(t, c.kick(t))
        for o, m, i in rg: k = (t * 1.15 + i / 3) % 1; s = 1 + .8 * k; o.scale = (s, 1, 1 + .16 * k); o.location = (0, .75, 2.35); power(m, 2.6 * (1 - k) ** 1.5 * (.35 + .65 * (t > t1)))
        cam_to(cam, (mix(1.6, -.35, out(t / .9)), mix(-7.6, -10.6, out(t / .7)), mix(2.2, 3.1, out(t / .7))), (0, .3, mix(2.2, 2.62, out(t / .6))), (0, -.1, 2.6), lens=46 + 2.2 * c.kick(t))
    return anim

def rbox_ring(m, w=2.3, h=4.5): return obj(tube([(x, 0, z) for x, z in round_rect(w, h, .5)], .026, m, True, 8))

def drive(c):
    paint = mat('paint', (.010, .010, .012), .4, .12, coat=1.0, rough_var=.03); R, z0 = 1.42, -1.75; a = [(1.70 * math.cos(q), z0 + 1.70 * math.sin(q)) for q in np.linspace(math.pi + .05, -.05, 60)]; cx = -.1
    P = [(-6, 4.4), (-6, z0 - .35)] + [(cx + x, max(z, z0 - .35)) for x, z in a] + [(6, z0 - .35), (6, 4.4)]; o = outline(P, .7, paint, .10, 6); o.location = (0, .30, 0); ln = [(cx + 1.70 * math.cos(q), -.145, z0 + 1.70 * math.sin(q)) for q in np.linspace(math.pi + .1, -.1, 80)]; obj(tube(ln, .028, M['gold'], n=10)); box((8, 1.0, 5), M['black'], (0, 1.4, 0), bev=0)
    box((12, .05, .05), M['gold'], (0, -.08, z0 - .22), bev=.015); box((.012, .03, 4.5), M['black'], (1.93, -.055, 1.6), bev=0); wh, tn = wheel(R, M['gold'], mat('ty', (.016, .016, .017), 0, .55, bump=.15, bump_scale=60)); wh.location = (cx, -.10, z0)
    road = mat('road', (.020, .020, .023), 0, .30, rough_var=.16, rough_scale=1.4, coat=.8, bump=.5, bump_scale=26); plane(60, 60, road, (0, 0, z0 - R)); D_ = [box((1.6, .16, .012), mat('dash', (.75, .72, .66), 0, .5), (0, -2.6, z0 - R + .006), bev=0) for _ in range(5)]
    w = rows(c, [(5, (0, 1, 2), .95, (0, -.16, 2.55), 3.4), (5, (3,), 1.3, (0, -.16, 1.25), 3.65, GOLDL)]); S = [area((0, -4.5, 4.2), (0, 0, 0), .6, 90, WARM if i % 2 else (1, .72, .45), 3) for i in range(3)]; area((4, -5, .5), (0, 0, -1.8), 1.5, 60, COLD, 3); area((-4, -5, 0), (0, 0, -1.8), 1.0, 480, WARM, 3); area((0, -6, -1.2), (0, 0, -1.75), 2.2, 150, (1, .85, .68), 1.2); cam = camera((0, -10, 0), (0, 0, 0), 50, 4); card(cam, .45); V = 15.0
    def anim(t):
        tn.rotation_euler.y = V / R * t;
        for i, d in enumerate(D_): d.location.x = 8 - ((i * 3.4 + V * t) % 17)
        for i, s in enumerate(S): x = 7 - ((i * 4.7 + V * .8 * t) % 14); s.location.x = x; look(s, (x * .7, 0, 0)); s.data.energy = 9 * math.exp(-(x / 4.5) ** 2)
        w(t, c.kick(t)); b = .02 * math.sin(t * 41) + .015 * math.sin(t * 67); cam_to(cam, (mix(-2.6, .3, out(t / 1.0)), mix(-7.4, -10.2, out(t / .8)), mix(-1.6, -.15, out(t / .8)) + b), (0, 0, mix(-1.4, -.10, out(t / .7)) + b * .5), (0, -.3, -1), lens=50 + 2.2 * c.kick(t))
    return anim

def clock(c):
    back_wall(.5, '#19191d', .35, 8); face = mat('face', (.008, .008, .010), 0, .22, coat=.5, rough_var=.06); d = dial(1.62, face, M['gold'], ['XII', 'I', 'II', 'III', 'IIII', 'V', '', 'VII', 'VIII', 'IX', 'X', 'XI', ''], 0, 360, 5, .70, .34, M['gold'], None, mat('num', (.9, .62, .25), .3, .3, emit=(1, .50, .12), power=.5), 'narrow'); d.location = (0, 0, -.15); I = ice(); stones_on(ring_pts(1.62 * 1.085), .062, I, d, -.31, 2)
    sky = cyl(.36, .02, mat('sky', (.010, .018, .05), 0, .3), (0, -.03, -.68), (rad(90), 0, 0), parent=d); ring(.37, .022, M['gold'], (0, -.045, -.68), d); mo = empty((0, -.045, -.68), d); cyl(.20, .02, M['gold'], (0, 0, .10), (rad(90), 0, 0), parent=mo, bev=.006); cyl(.185, .022, mat('sh', (.010, .018, .05), 0, .3), (.09, -.004, .15), (rad(90), 0, 0), parent=mo); star = bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=.013), M['gold'], 'st', 180); [obj(star, (x, 0, z), parent=mo) for x, z in ((-.25, .02), (.24, -.06), (-.12, -.22), (.10, -.25), (-.24, -.12), (0, -.13))]
    h = needle(.86, .052, M['gold'], M['gold'], d, .2, -.08); m = needle(1.30, .040, M['gold'], M['gold'], d, .2, -.12); s = needle(1.38, .014, mat('sec', (.5, .01, .01), 0, .3, emit=REDL, power=.5), M['chrome'], d, .28, -.16)
    w = rows(c, [(5, (4, 5), .62, (0, .38, 3.05), 2.0), (5, (6,), 1.15, (0, .38, 2.27), 2.9), (5, (7,), 1.5, (0, .38, -2.62), 3.5, GOLDL)]); lights(420, 380, 120); sw = area((0, -5, 5), (0, 0, 0), 1, 380, (1, .93, .82), 4); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.0); card(cam, .8)
    def anim(t):
        k = ease(prog(t, 0, .80)); H = mix(.4, 3.0, k); h.rotation_euler.y = rad(30 * H); m.rotation_euler.y = rad(360 * H); s.rotation_euler.y = rad(6 * math.floor(t * 8) + 5 * spring((t * 8 % 1) / 8, 14, 30) - 60); sw.location.x = mix(-6, 6, ease(t / c.len)); look(sw, (0, 0, 0)); w(t, c.kick(t))
        cam_to(cam, (mix(2.4, -.2, out(t / .9)), mix(-7.2, -10.4, out(t / .7)), mix(.8, 0, out(t / .7))), (0, 0, mix(-.2, .15, out(t / .5))), (0, -.1, 0), lens=50 + 2.4 * c.kick(t))
    return anim

def radar(c):
    pan = mat('pan', '#2a2c30', .5, .42, rough_var=.12, bump=.18, bump_scale=30, col2='#1d1f22', col_scale=1.5); box((8, .3, 14), pan, (0, .15, 0), bev=0); R, z0 = 1.62, -.10; am = (1, .42, .07);
    o = obj(lathe([(R * 1.0, .02), (R * 1.0, .24), (R * 1.05, .30), (R * 1.16, .30), (R * 1.21, .24), (R * 1.22, 0)], M['dark'], 160, angle=40), (0, 0, z0), (rad(90), 0, 0)); ring(R * 1.02, .025, M['gold'], (0, -.27, z0)); cyl(R, .02, mat('scr', (.010, .006, .003), 0, .2, coat=.6), (0, -.02, z0), (rad(90), 0, 0), n=128)
    for i in range(12): a = TAU * i / 12; cyl(.055, .05, M['steel'], (R * 1.105 * math.cos(a), -.31, z0 + R * 1.105 * math.sin(a)), (rad(90), 0, 0), n=6, bev=.01)
    g = mat('grid', (0, 0, 0), emit=am, power=.55); [ring(R * q, .008, g, (0, -.036, z0), n=100, k=6) for q in (.25, .5, .75, .97)]; [box((.012, .006, R * 1.96), g, (0, -.036, z0), (0, rad(a), 0), bev=0) for a in (0, 45, 90, 135)]
    sw = tex(mat('sweep', (0, 0, 0), 0, .4), sweep_picture(), 2.4, True); pl = empty((0, -.050, z0)); q = plane(2 * R * .985, 2 * R * .985, sw, (0, 0, 0), (rad(90), 0, 0), pl); nt = sw.node_tree; ad = nt.nodes.new('ShaderNodeAddShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); im = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); ou = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(im.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.7; nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], ou.inputs[0])
    bl = mat('blip', (0, 0, 0), emit=REDL, power=0); bx, bz = .62, z0 + .55; ball(.085, bl, (bx, -.07, bz), 20, scale=(1, .4, 1)); tg = mat('tg', (0, 0, 0), emit=REDL, power=0); T = empty((bx, -.09, bz));
    for s0, s1 in ((1, 1), (-1, 1), (-1, -1), (1, -1)): box((.13, .012, .028), tg, (s0 * .20, 0, s1 * .26), bev=0, parent=T); box((.028, .012, .13), tg, (s0 * .26, 0, s1 * .20), bev=0, parent=T)
    w = rows(c, [(6, (0, 1), .85, (0, -.10, 3.0), 3.1), (6, (2,), 1.1, (0, -.10, 2.17), 3.2), (6, (3, 4, 5), 1.0, (0, -.10, -2.55), 3.6, REDL, 'steel', .75)]); lights(330, 300, 90); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.4); card(cam, .5); t1 = c.w(6, 3)
    for q in (-1, 1): cyl(.13, .16, M['steel'], (q * 1.75, -.1, -1.75), (rad(90), 0, 0), bev=.03); box((.02, .02, .10), M['white'], (q * 1.75, -.19, -1.70), bev=0)
    def anim(t):
        a = rad(48) - 5.2 * (t1 - t); pl.rotation_euler.y = a - rad(0); on = t > t1; power(bl, 4 * on * (.45 + .55 * math.exp(-3 * ((t - t1) % 1.2)))); power(tg, 1.8 * on); k = 1 + 2.2 * (1 - out(prog(t, t1, .22))); T.scale = (k, 1, k); T.hide_render = not on
        for o_ in T.children: o_.hide_render = not on
        w(t, c.kick(t)); cam_to(cam, (mix(-1.9, .25, out(t / 1.0)), mix(-7.2, -10.2, out(t / .8)), mix(-.8, .1, out(t / .8))), (0, 0, mix(-.2, .15, out(t / .6))), (0, -.1, 0), lens=50 + 2.4 * c.kick(t))
    return anim

def phones(c):
    back_wall(.30, '#1a1a1d', .3, 8); L = []; rnd = random.Random(6); im = call_picture()
    for r, z in enumerate((2.72, -1.02, -3.42)):
        for i in range(4):
            s = tex(mat(f's{r}{i}', (0, 0, 0), 0, .10, coat=.6), im, 0, True); p = phone(s, M['steel'] if (r + i) % 2 else M['gold'], 2.12); x = (i - 1.5) * 1.17; p.location = (x, -.02, z); box((.7, .22, .10), M['dark'], (x, .12, z - .55), bev=.02); L.append((p, s, rnd.uniform(0, .62), rnd.uniform(0, 6), x, z))
    w = rows(c, [(6, (6, 7), .80, (0, .10, 1.16), 2.9), (6, (8,), 1.0, (0, .10, .40), 3.7, GREEN, 'steel', .75)]); lights(380, 330, 120); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.8); card(cam, .12)
    def anim(t):
        for p, s, t0, f, x, z in L: on = t > t0; l = t - t0; b = max(0, math.sin(TAU * t * 1.7 + f)) ** .5 * on; power(s, (0.9 + .5 * math.exp(-9 * l)) * on); p.rotation_euler = (0, rad(2.4) * math.sin(t * 121 + f) * b, 0); p.location = (x + .02 * math.sin(t * 133 + f) * b, -.02 - .10 * math.exp(-8 * l) * on, z)
        w(t, c.kick(t)); cam_to(cam, (mix(2.2, -.2, out(t / 1.0)), mix(-6.6, -10.1, out(t / .8)), mix(-1.2, 0, out(t / .8))), (0, 0, mix(-.9, -.08, out(t / .7))), (0, -.1, 0), lens=50 + 2.2 * c.kick(t))
    return anim

def speedo(c):
    pan = mat('leder', (.016, .015, .015), 0, .5, bump=.45, bump_scale=70, coat=.1); box((8, .3, 14), pan, (0, .16, 0), bev=0); face = mat('face', (.007, .007, .009), 0, .30, coat=.4); red = mat('hot', (.5, .01, .01), 0, .4, emit=REDL, power=.6); wh = mat('ink', (.8, .76, .68), 0, .5, emit=(1, .86, .66), power=.55); d = dial(1.72, face, M['chrome'], [str(v) for v in range(0, 321, 40)], -130, 130, 4, .68, .30, wh, red, wh); d.location = (0, 0, .0); ring(1.72 * .985, .02, M['gold'], (0, -.05, 0), d)
    n = needle(1.42, .055, mat('nd', (.5, .01, .008), 0, .3, emit=REDL, power=1.6), M['dark'], d, .16, -.14); word('km/h', .26, wh, (0, -.02, -.62), depth=.02, bev=.003, font='small', parent=d); q = rbox(.98, .30, .02, .06, M['dark'], (0, -.02, -1.08), .01); word('02:59', .24, mat('am', (0, 0, 0), emit=GOLDL, power=1.6), (0, -.045, -1.08), depth=.01, bev=.002, font='small')
    w = rows(c, [(7, (0, 1, 2), .85, (0, -.06, 2.70), 3.4), (7, (3,), 1.2, (0, -.06, -2.62), 3.65, GOLDL)]); lights(330, 330, 100); sw = area((0, -5, 4), (0, 0, 0), .7, 300, WARM, 4); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.2); card(cam, .5)
    def anim(t):
        v = np.interp(t, [0, .12, .5, .62, 1.0, 1.1], [60, 95, 205, 200, 292, 296]) + 3 * math.sin(t * 50); n.rotation_euler.y = rad(-130 + 260 * v / 320); s = .5 + 1.2 * t; sw.location.x = 6 - (t * 13 % 12); look(sw, (0, 0, 0)); w(t, c.kick(t)); j = .018 * s
        cam_to(cam, (mix(1.7, -.15, out(t / .9)) + j * math.sin(t * 73), mix(-6.8, -10.0, out(t / .8)), mix(-.7, .05, out(t / .7)) + j * math.sin(t * 91)), (0, 0, mix(-.3, .05, out(t / .5))), (0, -.1, .2), lens=50 + 2.4 * c.kick(t), roll=rad(mix(-7, 0, out(t / .9))))
    return anim

def tunnel(c):
    world((.004, .004, .006), 1); R = 5.2; wl = mat('tw', (.030, .032, .038), .3, .34, rough_var=.12, rough_scale=1.0, bump=.15, bump_scale=6); a0 = rad(-14); A = np.linspace(a0, math.pi - a0, 60); Y = np.linspace(-6, 130, 18)
    obj(surface([[(R * math.cos(a), y, R * math.sin(a) + 1.2) for a in A] for y in Y], wl)); road = mat('road', (.018, .018, .021), 0, .22, rough_var=.12, rough_scale=1.2, coat=.9, bump=.3, bump_scale=20); plane(14, 140, road, (0, 60, 0)); warm = mat('w1', (0, 0, 0), emit=(1, .58, .24), power=4.2); red = mat('w2', (0, 0, 0), emit=(1, .035, .012), power=3.4)
    for i in range(34): y = -3 + i * 3.6; m = red if i % 4 == 2 else warm; obj(tube([(R * .985 * math.cos(a), y, R * .985 * math.sin(a) + 1.2) for a in A], .055 if m is warm else .075, m, n=8)); box((.16, 1.7, .01), mat('dash', (.8, .74, .62), 0, .5) if i == 0 else D.materials['dash'], (0, y, .008), bev=0)
    for q in (-1, 1): box((.10, 140, .06), M['gold'], (q * 4.3, 60, .30), bev=0); box((.5, 140, .26), M['dark'], (q * 4.55, 60, .13), bev=.03)
    gy = 62.0; box((9.2, .3, .34), M['steel'], (0, gy + .25, 5.35), bev=.04); [box((.30, .3, 5.4), M['steel'], (q * 4.2, gy + .25, 2.7), bev=.04) for q in (-1, 1)]; [box((.10, .12, .5), M['steel'], (x, gy + .2, 5.0), bev=.02) for x in (-2, 2)]; rbox(6.6, 4.05, .14, .22, mat('bd', (.012, .013, .016), 0, .55), (0, gy + .10, 3.05), .03); obj(tube([(x, gy, z + 3.05) for x, z in round_rect(6.4, 3.85, .16)], .035, M['gold'], True, 8)); w = rows(c, [(7, (4, 5), 1.0, (0, gy - .08, 4.42), 3.0), (7, (6,), 1.5, (0, gy - .08, 3.18), 4.6), (7, (7,), 1.6, (0, gy - .08, 1.82), 5.7, GOLDL)])
    cam = camera((0, 0, 2), (0, 60, 3), 36, 8); area((0, -1.5, 3), (0, 20, 1), 2, 60, (1, .9, .75), 1); hd = spot((0, 0, 1), (0, 20, 2), 700, (1, .93, .84), 60, .7, .2)
    def anim(t):
        y = gy - mix(46, 11.8, 1 - (1 - clamp(t / 1.24)) ** 2.1); s = .03 * (1 - t / 1.3); cam_to(cam, (.7 * math.sin(t * 2.4) + s * math.sin(t * 80), y, 1.55 + s * math.sin(t * 97)), (0, y + 11, mix(2.4, 3.15, ease(t / 1.0))), (0, gy, 3), lens=36 + 1.6 * c.kick(t), roll=rad(5) * math.sin(t * 2.6 + .4) * (1 - t / 1.4)); hd.location = (0, y, 1); look(hd, (0, y + 20, 2.4)); w(t, c.kick(t))
    return anim

def allnight(c):
    br = mat('br', '#241f1d', 0, .8, bump=.6, bump_scale=5, bump_detail=12, col2='#171514', col_scale=2); plane(30, 30, br, (0, .5, 0), (rad(90), 0, 0)); ch, cw = .34, 1.0; bk = [mat(f'bk{i}', c_, 0, .78, bump=.5, bump_scale=14, bump_detail=10) for i, c_ in enumerate(('#2b2322', '#231d1c', '#332826'))]; rnd = random.Random(2); me = [bm_mesh(lambda bm: (bmesh.ops.create_cube(bm, size=1), bmesh.ops.scale(bm, vec=(cw - .045, .2, ch - .045), verts=bm.verts), bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.018, segments=2, affect='EDGES')), m, 'brick') for m in bk]
    for j in range(-13, 14):
        for i in range(-4, 5): obj(rnd.choice(me), (i * cw + (j % 2) * cw / 2, .42 + rnd.uniform(-.012, .012), j * ch))
    rbox(3.75, 3.7, .30, .45, M['dark'], (0, .05, .1), .06); rbox(3.35, 3.30, .06, .34, mat('rt', (.10, .006, .004), 0, .3, coat=.6), (0, -.12, .1), .02); obj(tube([(x, -.13, z + .1) for x, z in round_rect(3.40, 3.35, .34)], .03, M['gold'], True, 10)); B = [mat(f'b{i}', (.3, .2, .1), 0, .2, emit=(1, .66, .30), power=1) for i in range(3)]; me = [bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=.068), m, 'bulb', 180) for m in B]; so = lathe([(.09, 0), (.095, .05), (.07, .06)], M['gold'], 20)
    pts = np.array(round_rect(3.57, 3.52, .39, 8)); pp = np.concatenate([pts, pts[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]); nb = 54
    for i in range(nb): q = s[-1] * i / nb; x, z = np.interp(q, s, pp[:, 0]), .1 + np.interp(q, s, pp[:, 1]); obj(me[i % 3], (x, -.20, z)); obj(so, (x, -.11, z), (rad(90), 0, 0))
    w = rows(c, [(8, (0,), 2.2, (0, -.24, .82), 2.6), (8, (1,), 2.0, (0, -.24, -.68), 3.0, GOLDL)]); lights(330, 330, 110); cam = camera((0, -10, 0), (0, 0, 0), 50, 3.2); card(cam, .6)
    def anim(t):
        for i, m in enumerate(B): power(m, 6.5 if int(t * 13) % 3 == i else .7)
        w(t, c.kick(t)); cam_to(cam, (mix(-1.6, .2, out(t / .6)), mix(-6.6, -9.4, out(t / .55)), mix(-.9, .05, out(t / .5))), (0, 0, mix(-.2, .08, out(t / .4))), (0, -.2, .1), lens=50 + 2.4 * c.kick(t))
    return anim

def play(c):
    plane(40, 40, M['marble'], (0, 0, 0)); plane(40, 24, mat('w', '#1d1c1f', 0, .6, bump=.35, bump_scale=6), (0, 3.2, 9), (rad(90), 0, 0)); body = mat('pad', (.018, .018, .020), 0, .36, rough_var=.05, bump=.05, bump_scale=160, coat=.15); lb = mat('lb', (0, 0, 0), emit=GOLDL, power=2); r, st, bt = controller(body, M['gold'], lb); r.scale = (1.08,) * 3
    box((3.2, 1.9, .10), M['black'], (0, -.95, .30), (rad(28), 0, 0), bev=.04); box((3.4, 1.3, .24), M['dark'], (0, -.35, .12), bev=.05)
    w = rows(c, [(8, (2,), 1.0, (0, 3.05, 5.35), 2.0), (8, (3,), 1.3, (0, 3.05, 4.28), 4.0), (8, (4,), 1.5, (0, 3.05, 2.95), 4.6, GOLDL)]); area((-5, -3, 6), (0, 0, 1), 1.2, 480, WARM, 6); area((5, -1, 4), (0, 0, 1), .8, 420, COLD, 6); area((0, -5, 9), (0, 0, 0), 3, 240, (1, .95, .88)); cam = camera((0, -9, 6), (0, 0, 1), 44, 5); card(cam, .8); b0 = [b.location.z for b in bt]; H = [[c.w(8, 3) + .0, c.w(8, 4) + .22], [.10, c.w(8, 4)], [c.w(8, 2), c.w(8, 4) + .44], [c.w(8, 3) + .14, c.w(8, 4) + .11], [c.w(8, 3) + .28, c.w(8, 4) + .55]]
    def anim(t):
        r.location = (0, -1.0, .78 + .03 * math.sin(t * 5)); r.rotation_euler = (rad(28), rad(3) * math.sin(t * 7), rad(mix(-24, 5, out(t / 1.0))) + rad(3) * math.sin(t * 5));
        for b, z, h in zip(bt, b0, H): b.location.z = z - .055 * pulse(t, h, 13)
        for i, s in enumerate(st): s.rotation_euler = (rad(17) * math.sin(t * 9 + i * 2), rad(17) * math.cos(t * 7.4 + i), 0)
        power(lb, 1.5 + 3 * c.kick(t)); w(t, c.kick(t));
        cam_to(cam, (mix(1.9, -.3, out(t / 1.0)), mix(-6.4, -8.8, out(t / .9)), mix(4.2, 5.6, out(t / .9))), (0, .4, mix(1.2, 2.12, out(t / .8))), (0, -.8, .9), lens=42 + 2 * c.kick(t))
    return anim

def sofa(c):
    fl = mat('fl', '#1c1a1a', 0, .26, rough_var=.12, rough_scale=1.6, coat=.5, bump=.12, bump_scale=5); plane(40, 40, fl, (0, 0, 0)); plane(40, 24, mat('w', '#211e1d', 0, .65, bump=.35, bump_scale=6), (0, 1.35, 9), (rad(90), 0, 0)); le = mat('le', (.026, .017, .013), 0, .30, coat=.35, rough_var=.08, rough_scale=5, bump=.35, bump_scale=55, sheen=.1); s, C = couch(le, M['gold'], M['gold']);
    w = rows(c, [(9, (0,), 1.4, (0, 1.2, 4.75), 3.7), (9, (1, 2), .85, (0, 1.2, 3.55), 2.9)]); txt = c.s(9, 3); L = []; X = np.linspace(-1.12, 1.12, len(txt)); t1 = c.w(9, 3)
    for i, ch in enumerate(txt): o = sign(ch, .84, (X[i], -.42, 1.02), GOLDL, 'gold', .30, .03, 1.5, stand=True); L.append((o, o.location.z, i))
    lamp = lathe([(.30, 0), (.52, -.62), (.50, -.62), (.28, 0)], M['gold'], 64); area((-5, -4, 5), (0, 0, 1), 1.4, 420, WARM, 5); area((5, -3, 3), (0, 0, 1), .8, 380, COLD, 6); area((0, -6, 8), (0, 0, 1), 3, 200, (1, .92, .82)); cam = camera((0, -10, 2), (0, 0, 2), 46, 3.6); card(cam, .8); D.meshes.remove(lamp)
    def anim(t):
        hit = 0
        for o, z, i in L: tt = t1 - .12 + i * .035; q = prog(t, tt - .20, .20); l = t - tt; b = .10 * math.exp(-9 * l) * math.cos(24 * l) if l > 0 else 0; o.location.z = z + 5.5 * (1 - inn(q, 2)) - b * .9; o.rotation_euler = (rad(90), rad(14) * (1 - q) * (-1) ** i + rad(3) * math.sin(i * 2.7), rad(4) * math.sin(i * 1.9)); o.hide_render = q <= 0; lit(o, l, c.kick(t)); hit += b if l > 0 else 0
        for g in C: g.scale = (1, 1, 1 - .5 * clamp(hit * .5, -.2, .4))
        w(t, c.kick(t)); cam_to(cam, (mix(-2.0, .25, out(t / .9)), mix(-7.6, -10.0, out(t / .7)), mix(1.5, 2.7, out(t / .7))), (0, 0, mix(1.7, 2.55, out(t / .6))), (0, -.6, 1.3), lens=44 + 2 * c.kick(t))
    return anim

def vinyl(c):
    plane(40, 40, mat('tab', (.012, .012, .014), 0, .30, rough_var=.05, coat=.12), (0, 0, -.52)); plane(40, 24, mat('w', '#1d1c1f', 0, .6, bump=.35, bump_scale=6), (0, 3.0, 9), (rad(90), 0, 0)); box((4.3, 4.0, .40), mat('ply', (.014, .013, .013), 0, .18, coat=.8), (.1, .15, -.22), bev=.05); box((4.34, 4.04, .05), M['gold'], (.1, .15, -.30), bev=.01); [cyl(.22, .12, M['steel'], (.1 + x * 1.8, .15 + y * 1.65, -.46), bev=.02) for x in (-1, 1) for y in (-1, 1)]
    cyl(1.70, .10, M['steel'], (-.15, .15, .03), bev=.02, n=160); vm = mat('vin', (.006, .006, .007), 0, .20, coat=.6); rec = record(vm, mat('lab', (.62, .33, .07), .85, .30, rough_var=.06), M['black'], 1.64); rec.location = (-.15, .15, .085); arm = tonearm(M['chrome'], M['dark'], 2.05); arm.location = (1.80, 1.45, .0); cyl(.10, .10, M['gold'], (1.85, -1.35, .02), bev=.02); [box((.16, .16, .05), mat('kn', (.02, .02, .02), 0, .3, emit=GOLDL, power=.8) if i == 0 else M['steel'], (-1.75 + .28 * i, -1.62, .0), bev=.02) for i in range(2)]
    w = rows(c, [(9, (4,), 1.1, (0, 2.85, 4.35), 3.0), (9, (5,), 1.7, (0, 2.85, 3.05), 4.2, GOLDL), (9, (6,), 1.0, (-.92, -2.75, -.52, 1), 1.75), (9, (7,), 1.0, (1.02, -2.75, -.52, 1), 1.6, REDL, 'gold', .8)]); area((-5, -2, 5), (0, 0, 0), .7, 420, WARM, 6); area((5, 1.5, 4), (0, 0, 0), .6, 420, COLD, 6); area((0, -5, 9), (0, 0, 0), 3, 240, (1, .95, .88)); cam = camera((0, -9, 6), (0, 0, 1), 44, 5); card(cam, .8)
    def anim(t):
        rec.rotation_euler = (rad(.5) * math.sin(t * 5), rad(.5) * math.cos(t * 5), -5.4 * t); q = ease(prog(t, -.05, .32)); arm.rotation_euler = (rad(4) * (1 - inn(q, 3)), 0, rad(mix(2, -31.5 - 2 * t, q))); w(t, c.kick(t))
        cam_to(cam, (mix(-2.0, .35, ease(t / 1.3)), mix(-7.6, -9.6, out(t / 1.0)), mix(4.2, 6.3, out(t / 1.0))), (0, .3, mix(.7, .95, out(t / .8))), (0, -.6, .2), lens=42 + 2 * c.kick(t))
    return anim

SHOTS = [(0.0, tower), (2.16, bill), (3.13, slot), (4.65, fly), (6.98, eyes), (7.56, tokyo), (9.36, pin), (10.70, ringing), (12.05, drive), (13.13, clock), (14.27, radar), (15.44, phones), (16.75, speedo), (17.80, tunnel), (19.05, allnight), (19.58, play), (20.97, sofa), (21.98, vinyl)]
