"""Fourth set of objects: puffer jacket, car, lace band, gift box, shaft, cash cannon."""
from things3 import *
from scipy.interpolate import PchipInterpolator as Pi

def quilt(z, step, amp): return amp * np.abs(np.sin(np.pi * z / step)) ** .55

def puffer(cloth, lining, metal, seed=1):
    """A quilted jacket, front towards -y, collar at the origin, about 2.4 wide and 2.6 long."""
    root = empty(); S = np.linspace(0, 1, 150); U = np.linspace(0, TAU, 120, endpoint=False); k = [0, .07, .16, .30, .55, .80, .96, 1]
    z = Pi(k, [.02, -.10, -.28, -.62, -1.30, -1.98, -2.36, -2.44])(S); w = Pi(k, [.30, .46, .74, .84, .83, .82, .78, .62])(S); d = Pi(k, [.25, .30, .37, .43, .46, .46, .42, .33])(S)
    def skin(z, w, d, step, amp, wr=.045, ph=0.0):
        P = np.zeros((len(z), len(U), 3))
        for i in range(len(z)):
            for j, u in enumerate(U):
                n = wr * noise.noise(Vector((math.cos(u) * 4, math.sin(u) * 4, z[i] * 5 + seed + ph))); q = quilt(z[i] + .02 * math.sin(3 * u + seed), step, amp) + n; P[i, j] = ((w[i] + q) * math.cos(u), (d[i] + q) * math.sin(u), z[i])
        return P
    obj(surface(skin(z, w, d, .34, .062), cloth, closed_v=True), parent=root)
    obj(surface(skin(np.linspace(-.06, .34, 50), np.linspace(.33, .29, 50), np.linspace(.27, .25, 50), .20, .05, .01), cloth, closed_v=True), parent=root)
    obj(surface(np.stack([np.stack([r * .33 * np.cos(U), r * .28 * np.sin(U), 0 * U + h], 1) for r, h in ((1, .34), (.80, .345), (.74, .28), (.72, 0), (.01, -.02))]), lining, closed_v=True, angle=50), parent=root)
    for q in (-1, 1):
        s = np.linspace(0, 1, 110); ks = [0, .2, .5, .8, 1]; path = np.stack([q * Pi(ks, [.56, .90, 1.10, 1.14, 1.10])(s), Pi(ks, [0, 0, -.03, -.10, -.17])(s), Pi(ks, [-.36, -.62, -1.25, -1.90, -2.26])(s)], 1); ln = s * 2.1; r = Pi([0, .08, .25, .7, .93, .97, 1], [.20, .28, .285, .25, .22, .17, .05])(s) + quilt(ln + .05, .32, .05) * np.clip((1 - s) * 12, 0, 1)
        obj(tube(path, r, cloth, n=44), parent=root); obj(tube(path[-7:] + np.array((0, -.01, -.05)), np.array([.13, .185, .19, .19, .185, .17, .10]), lining, n=36), parent=root)
    zz = np.linspace(.30, -2.38, 90); yy = [-(np.interp(-v, -z, d) + .060) if v < -.05 else -.31 for v in zz]; yy = np.convolve(np.pad(yy, 4, 'edge'), np.ones(9) / 9, 'valid')
    F = np.stack([0 * zz, yy - .015, zz], 1); obj(tube(F, .055, cloth, n=14, shape=lambda a: (np.cos(a) * .35, np.sin(a))), parent=root); obj(tube(F + np.array((0, -.022, 0)), .020, metal, n=10), parent=root)
    p = F[14]; box((.055, .03, .05), metal, (0, p[1] - .05, p[2]), bev=.012, parent=root); obj(tube([(.022 * math.cos(a), p[1] - .07, p[2] - .10 + .07 * math.sin(a)) for a in np.linspace(0, TAU, 30, endpoint=False)], .011, metal, True, 8), parent=root)
    return root

def hook(m, h=.75):
    """A hanger hook rising from the collar; its bend sits on a rail at height h."""
    a = np.linspace(-90, 150, 40); return obj(tube([(0, 0, -.1), (0, 0, h - .32), (0, 0, h - .2)] + [(0, .135 * math.cos(rad(x)) * -1 + .0, h + .135 * math.sin(rad(x)) - .03) for x in a[8:]], .024, m, n=12))

def car(paint, glass, black, rim, led, tyre, text=None):
    """A low black coupe, nose towards -y, 4.5 long and 2 wide, wheels on z = 0."""
    root = empty(); ys = [-2.27, -2.20, -1.95, -1.45, -.80, .02, .62, 1.45, 2.00, 2.20, 2.25]; f = lambda v: Pi(ys, v)
    top, sh, hw, tw = f([.60, .68, .76, .84, .93, 1.27, 1.30, 1.13, .98, .93, .88]), f([.52, .58, .66, .76, .84, .89, .91, .95, .94, .90, .86]), f([.84, .90, .97, 1.02, 1.0, .99, 1.0, 1.05, 1.0, .94, .90]), f([.66, .72, .78, .80, .76, .58, .57, .60, .70, .72, .70]); bot = f([.20, .16, .14] + [.14] * 6 + [.2, .24])
    Y = np.unique(np.concatenate([np.linspace(-2.27, 2.25, 130), np.linspace(-2.27, -2.1, 14)])); V = np.linspace(0, 1, 46); P = []
    for y in Y:
        t, s, w, r, b = (float(q(y)) for q in (top, sh, hw, tw, bot)); g = clamp((t - s - .10) / .2); kn = [0, .10, .16, .24, .42, .56, .62, .84, .90, 1]
        x = Pi(kn, [0, .80 * w, .93 * w, .975 * w, w, .985 * w, .94 * w, r + .03, r - .05, 0])(V); z = Pi(kn, [b, b, b + .03, b + .12, mix(b, s, .62), s - .02, s + .015, max(s + .02, t - .055), max(s + .024, t - .022), t])(V)
        P.append(np.concatenate([np.stack([x, 0 * x + y, z], 1), np.stack([-x, 0 * x + y, z], 1)[-2:0:-1]]))
    P = np.array(P); me = surface(P, paint, closed_v=True, angle=180, flip=True); me.materials.append(glass); nb = P.shape[1]
    for i, pl in enumerate(me.polygons):
        c = pl.center; h = float(top(c.y)) - float(sh(c.y))
        if -.72 < c.y < .0 and abs(c.x) < float(tw(c.y)) - .05 and c.z > float(sh(c.y)) + .03: pl.material_index = 1
        elif -.45 < c.y < 1.15 and abs(c.x) > float(tw(c.y)) and float(sh(c.y)) + .045 < c.z < float(top(c.y)) - .07: pl.material_index = 1
    obj(me, parent=root); cap = lambda p, flip: obj(mesh(p, [tuple(range(len(p)))[::-1] if flip else tuple(range(len(p)))], paint, 'cap', 30), parent=root); cap(P[0], True); cap(P[-1], False)
    fy = -2.285; rbox(1.05, .20, .05, .07, black, (0, fy, .40), .012, root); [box((.018, .04, .17), rim, (x, fy - .02, .40), bev=.006, parent=root) for x in np.linspace(-.46, .46, 15)]; rbox(1.09, .24, .03, .09, rim, (0, fy + .012, .40), .012, root)
    for q in (-1, 1):
        obj(tube([(q * .40, fy - .01, .575), (q * .60, fy - .01, .590), (q * .80, fy + .02, .570), (q * .87, fy + .07, .545)], .019, led, n=10), parent=root); obj(tube([(q * .80, fy + .0, .545), (q * .74, fy - .01, .46), (q * .68, fy - .01, .40)], .012, led, n=10), parent=root)
        rbox(.17, .20, .05, .05, black, (q * .71, fy, .33), .012, root)
        box((.20, .13, .11), paint, (q * 1.10, -.50, .97), bev=.045, parent=root); box((.14, .05, .03), paint, (q * 1.0, -.47, .93), bev=.01, parent=root)
        for y in (-1.42, 1.36): a = cyl(.43, .10, black, (q * .975, y, .40), (0, rad(90), 0), bev=.01, parent=root); r, _ = wheel(1.5, rim, tyre); r.scale = (.245,) * 3; r.location = (q * .965, y, .3675); r.rotation_euler.z = rad(90 * q); r.parent = root
    if text: rbox(.56, .125, .02, .02, mat('plate', (.75, .74, .70), 0, .5, emit=(1, .97, .9), power=.10), (0, fy - .055, .245), .004, root); word(text, .11, black, (0, fy - .07, .245), depth=.01, bev=.001, font='small', parent=root, fit=.5)
    return root

def lace_picture():
    """White = thread, black = hole: a net with flowers and a scalloped border at the lower edge. Repeats sideways."""
    def make():
        w, h = 1024, 640; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
        for j in range(-1, 30):
            for i in range(-1, 33): x, y = i * 32 + 16 * (j % 2), j * 24; d.ellipse([x - 15, y - 13, x + 15, y + 13], outline=255, width=4)
        for cx, cy, R in [(128 + 256 * i, 400, 104) for i in range(4)] + [(256 * i, 190, 72) for i in range(5)]:
            for k in range(7): a = TAU * k / 7 + cx; d.ellipse([cx + R * .55 * math.cos(a) - R * .34, cy + R * .55 * math.sin(a) - R * .34, cx + R * .55 * math.cos(a) + R * .34, cy + R * .55 * math.sin(a) + R * .34], fill=235, outline=255, width=6)
            d.ellipse([cx - R * .3, cy - R * .3, cx + R * .3, cy + R * .3], fill=0, outline=255, width=12)
        d.rectangle([0, 0, w, 22], fill=255); X = np.arange(0, w + 1, 4); e = [560 + 62 * abs(math.sin(math.pi * x / 128)) for x in X]; d.polygon([(int(x), int(y)) for x, y in zip(X, e)] + [(w, h), (0, h)], fill=0); d.line([(int(x), int(y) - 10) for x, y in zip(X, e)], fill=255, width=20)
        return im
    return picture('lace', make)

def lace_mat(col=(.02, .02, .023)):
    m = mat('lace', col, 0, .55, sheen=.6); nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = D.images.load(str(lace_picture())); n.image.colorspace_settings.name = 'Non-Color'; nt.links.new(n.outputs[0], bsdf(m).inputs['Alpha']); return m

def velvet(m, w=12, h=12, folds=17, amp=.16, seed=2):
    """A curtain in the x-z plane with soft folds."""
    X = np.linspace(-w / 2, w / 2, 520); Z = np.linspace(0, h, 24); f = TAU * folds / w
    return obj(surface([[(x, amp * math.sin(f * x + .8 * math.sin(x * 1.3 + seed) + .05 * z) + .3 * amp * math.sin(2.3 * f * x + seed), z) for z in Z] for x in X], m))

def corset(sat, lace, metal, stand):
    """A laced bodice on a tailor's stand like in a shop window, front towards -y, foot of the stand at z = 0."""
    root = empty(); n = 300; U = np.linspace(-math.pi / 2, 1.5 * math.pi, n + 1); Zk = [-.55, -.30, 0, .32, .62, .95, 1.10, 1.30, 1.42, 1.52, 1.60]; rx = Pi(Zk, [.60, .59, .50, .335, .40, .475, .485, .46, .36, .17, .125]); ry = Pi(Zk, [.44, .43, .35, .245, .29, .36, .35, .29, .22, .13, .105]); z0 = 2.05
    at = lambda u, z, o=0.0: ((float(rx(z)) + o) * math.cos(u), (float(ry(z)) + o) * math.sin(u), z + z0)
    obj(surface([[at(u, z) for z in np.linspace(-.55, 1.60, 70)] for u in U], stand), parent=root); obj(lathe([(0, 1.80), (.05, 1.79), (.075, 1.73), (.05, 1.67), (.11, 1.64), (.135, 1.59), (.0, 1.59)], metal, 48), (0, 0, z0), parent=root)
    top = lambda u: 1.02 + .07 * abs(math.cos(u)) ** 1.5 * (math.sin(u) < 0) - .04 * (math.sin(u) > 0); low = lambda u: -.34 - .14 * max(0, -math.sin(u)) ** 6
    K = np.linspace(0, 1, 46); obj(surface([[at(u, mix(low(u), top(u), k), .020 + .010 * abs(math.sin(u * 8)) ** .5) for k in K] for u in U], sat), parent=root)
    for i in range(16): # bones
        u = -math.pi / 2 + TAU * (i + .5) / 16; obj(tube([at(u, mix(low(u) + .015, top(u) - .015, k), .032) for k in K], .009, sat, n=8), parent=root)
    for e, sg in ((top, 1), (low, -1)):
        obj(surface([[at(u, e(u) + sg * (.15 * k - .03), .034 + (.010 + .018 * k) * math.sin(u * 34) + .02 * k) for k in np.linspace(0, 1, 9)] for u in U], lace, uv=[(i / n * 5.0, 1 - k) for i in range(n + 1) for k in np.linspace(0, 1, 9)]), parent=root); obj(tube([at(u, e(u) - sg * .02, .040) for u in U[:-1]], .011, metal, True, 8), parent=root)
    u = -math.pi / 2
    for k in np.linspace(.07, .90, 8): x, y, z = at(u, mix(low(u), top(u), k), .045); box((.11, .022, .036), metal, (x, y, z), bev=.009, parent=root); ball(.017, metal, (x, y - .014, z), 16, root)
    b = bow(sat, .17, False); x, y, z = at(u, top(u) - .01, .07); b.location = (x, y, z); b.parent = root
    cyl(.05, 1.50, metal, (0, 0, .88), n=32, parent=root); obj(lathe([(0, .24), (.05, .24), (.09, .16), (.30, .09), (.56, .05), (.60, .0), (0, 0)], metal, 96), parent=root); obj(lathe([(0, 1.52), (.20, 1.52), (.10, 1.44), (.05, 1.40)], metal, 48), parent=root); return root

def bow(m, s=1.0, tails=True):
    """A ribbon bow facing -y, about 2 s wide."""
    root = empty()
    for q in (-1, 1):
        a = np.linspace(0, TAU, 60); L = [[(q * s * (.50 - .50 * math.cos(x)) , -s * .17 * math.sin(x) * (1 - .15 * math.cos(x)), s * (v * (.10 + .24 * (.5 - .5 * math.cos(x)) ** 1.1) + .05 * (.5 - .5 * math.cos(x)))) for v in np.linspace(-1, 1, 9)] for x in a]; o = obj(surface(L, m), parent=root); k = o.modifiers.new('s', 'SOLIDIFY'); k.thickness = .02 * s
        if tails: T = [[(q * s * (.06 + .52 * t ** .9) + v * .10 * s * (.5 + .5 * t), -s * (.05 + .04 * math.sin(t * 6)), -s * (.05 + .80 * t) - v * q * .05 * s + .07 * s * abs(v) * (t > .97)) for v in np.linspace(-1, 1, 7)] for t in np.linspace(0, 1, 30)]; o = obj(surface(T, m), parent=root); k = o.modifiers.new('s', 'SOLIDIFY'); k.thickness = .02 * s
    ball(.13 * s, m, (0, -.03 * s, 0), 24, root, (1, .9, 1.15)); return root

def cash_cannon(m, trim, dark, spoke):
    """An old cannon on two wheels. Returns (root, barrel empty); the barrel points along -y, its mouth 2.05 in front of the axle."""
    root = empty(); b = empty((0, 0, 1.12), root); P = [(0, -1.25), (.10, -1.22), (.13, -1.12), (.08, -1.02), (.20, -.96), (.46, -.90), (.52, -.80), (.52, -.60), (.47, -.55), (.455, .25), (.49, .30), (.49, .42), (.43, .47), (.36, 1.60), (.40, 1.68), (.50, 1.86), (.52, 1.96), (.49, 2.05), (.37, 2.05), (.34, 2.0), (.33, 1.2), (0, 1.2)]
    obj(lathe(P, m, 128, angle=32), rot=(rad(90), 0, 0), parent=b); bands = [(-.70, .535, .055), (.36, .505, .045), (1.64, .405, .035), (1.98, .525, .035)]; [obj(tube([(r * math.cos(a), -y, r * math.sin(a)) for a in np.linspace(0, TAU, 110, endpoint=False)], w, trim, True, 14), parent=b) for y, r, w in bands]
    obj(lathe([(0, 1.25), (.335, 1.25), (.335, 1.99)], dark, 64, angle=30), rot=(rad(90), 0, 0), parent=b); cyl(.09, 1.5, trim, (0, 0, 0), (0, rad(90), 0), bev=.02, parent=b)
    for q in (-1, 1):
        w = empty((q * .86, .05, .95), root); obj(tube([(0, .90 * math.cos(a), .90 * math.sin(a)) for a in np.linspace(0, TAU, 140, endpoint=False)], .075, spoke, True, 16), parent=w); obj(tube([(0, .955 * math.cos(a), .955 * math.sin(a)) for a in np.linspace(0, TAU, 140, endpoint=False)], .045, trim, True, 12), parent=w); cyl(.17, .26, trim, (q * .03, 0, 0), (0, rad(90), 0), bev=.03, parent=w)
        for i in range(10): a = TAU * i / 10; cyl(.034, .80, spoke, (0, .50 * math.sin(a), .50 * math.cos(a)), (-a, 0, 0), n=16, parent=w)
        pts = [(-.55, 1.05), (.55, 1.12), (1.3, .70), (2.5, .16), (2.5, .0), (2.25, .0), (1.1, .46), (.2, .72), (-.55, .80)]; o = outline(pts, .13, spoke, .03); o.rotation_euler = (rad(90), 0, rad(90)); o.location = (q * .60, 0, 0); o.parent = root
    cyl(.07, 1.95, M['steel'], (0, .05, .95), (0, rad(90), 0), bev=.02, parent=root); box((1.25, .16, .12), spoke, (0, 1.9, .35), bev=.03, parent=root); return root, b

def note_mesh(m, L=1.5, B=.79, bend=.16):
    nx, ny = 14, 4; return surface([[(L * (i / nx - .5), B * (j / ny - .5), bend * math.sin(i / nx * 5.0) * .5 + .05 * (2 * j / ny - 1) ** 2) for j in range(ny + 1)] for i in range(nx + 1)], m, uv=[(i / nx, j / ny) for i in range(nx + 1) for j in range(ny + 1)])
