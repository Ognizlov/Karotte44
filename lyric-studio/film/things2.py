"""More objects for the 3D films: city, jet, eyes, phone, wheel, dials, controller, couch, record player."""
from kit import *
from things import stones_on, ring_pts, round_rect, ice
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEX = ROOT / 'work/fonts'
TAU = 2 * math.pi
font = lambda name, s: ImageFont.truetype(str(FONTS / f'{name}.ttf'), s)
def picture(name, make):
    p = TEX / f'{name}.png'
    if not p.exists(): make().save(p)
    return p

def quads(Q, mats, idx, name='quads', uv=False):
    """Many separate four-sided faces in one body, each with one of the materials."""
    V = np.asarray(Q, float).reshape(-1, 3); me = mesh(V, np.arange(len(V)).reshape(-1, 4), None, name, 180, np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (len(Q), 1)) if uv else None)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', np.asarray(idx, np.int32)); me.update(); return me

def surface(P, m, closed_u=False, closed_v=False, name='surface', angle=180, uv=None, flip=False):
    """A skin over a grid of points P[i, j]."""
    P = np.asarray(P, float); a, b = P.shape[:2]; F = []
    for i in range(a if closed_u else a - 1):
        for j in range(b if closed_v else b - 1): f = (i * b + j, ((i + 1) % a) * b + j, ((i + 1) % a) * b + (j + 1) % b, i * b + (j + 1) % b); F.append(f[::-1] if flip else f)
    return mesh(P.reshape(-1, 3), F, m, name, angle, uv)

def ring(R, r, m, loc=(0, 0, 0), parent=None, n=120, k=12, a0=0, a1=TAU):
    """A ring (or part of one) in the x-z plane."""
    full = a1 - a0 > TAU - 1e-6; a = np.linspace(a0, a1, n, endpoint=not full); return obj(tube(np.stack([R * np.cos(a), 0 * a, R * np.sin(a)], 1), r, m, full, k), loc, parent=parent)

def melt(o, voxel=0.03, it=8, m=None):
    """Melts the overlapping parts of a body into one soft skin."""
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.iterations = it; q.factor = 0.6
    dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); D.objects.remove(o); smooth(me, 180); me.materials.clear(); me.materials.append(m); return me

def rbox(w, h, d, r, m, loc=(0, 0, 0), bev=0.03, parent=None, rot=None):
    """A slab with round corners in the x-z plane."""
    o = outline(round_rect(w, h, r), d, m, bev, 4); o.location = loc
    if rot: o.rotation_euler = rot
    if parent: o.parent = parent
    return o

# ------------------------------------------------------------------ city
def window_wall(w, h, nx, nz, seed=1, p=0.3, gap=0.22, power_=2.2):
    """Windows of a house front in the x-z plane (0 at the bottom), some of them lit."""
    rnd = random.Random(seed); warm = [mat('win', (0, 0, 0), emit=c, power=power_ * k) for c, k in (((1, .50, .17), 1.0), ((1, .60, .27), .6), ((.45, .66, 1), .4))]; dark = mat('windark', (0.012, 0.014, 0.018), 0, 0.06, coat=1); Q, I = [], []
    cw, ch = w / nx, h / nz
    for j in range(nz):
        row = rnd.random()
        for i in range(nx): x, z = -w / 2 + i * cw + gap * cw / 2, j * ch + gap * ch / 2; Q.append([(x, 0, z), (x + cw * (1 - gap), 0, z), (x + cw * (1 - gap), 0, z + ch * (1 - gap)), (x, 0, z + ch * (1 - gap))]); I.append(rnd.randrange(3) if rnd.random() < p * (0.5 + row) else 3)
    return quads(Q, warm + [dark], I, 'windows')

def house(x, y, w, d, h, m, seed, nx=None, p=0.3, z=0, power_=2.2, sides=True):
    root = empty((x, y, z)); box((w, d, h), m, (0, 0, h / 2), bev=0, parent=root); nx = nx or max(3, round(w / 0.7)); nz = max(4, round(h / 0.8)); obj(window_wall(w * .94, h * .97, nx, nz, seed, p, power_=power_), (0, -d / 2 - 0.02, 0.1), parent=root)
    if sides:
        q = -1 if x > 0 else 1; obj(window_wall(d * .94, h * .97, max(3, round(d / .7)), nz, seed + 50, p, power_=power_), (q * (w / 2 + 0.02), 0, 0.1), (0, 0, rad(90 * q)), parent=root)
    return root

def moon(R=1.0, k=0.9):
    def make():
        rnd = random.Random(5); w, h = 1024, 512; im = Image.new('L', (w, h), 205); d = ImageDraw.Draw(im)
        for i in range(26): x, y, r = rnd.uniform(0, w), rnd.uniform(90, h - 90), rnd.uniform(25, 95); d.ellipse([x - r * 1.3, y - r * .8, x + r * 1.3, y + r * .8], fill=rnd.randint(120, 160))
        im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im)
        for i in range(260): x, y, r = rnd.uniform(0, w), rnd.uniform(20, h - 20), 2 + 16 * rnd.random() ** 4; d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(150, 185), outline=235)
        return im.filter(ImageFilter.GaussianBlur(1.2)).convert('RGB')
    m = tex(mat('moon', (1, 1, 1), 0, 0.9), picture('moon', make), k, True); n, l = 64, 40; V = [(R * math.sin(math.pi * j / l) * math.cos(TAU * i / n), R * math.sin(math.pi * j / l) * math.sin(TAU * i / n), -R * math.cos(math.pi * j / l)) for i in range(n + 1) for j in range(l + 1)]
    return obj(surface(np.array(V).reshape(n + 1, l + 1, 3), m, uv=[(i / n, j / l) for i in range(n + 1) for j in range(l + 1)]))

def lattice_tower(m, h=14.0, w=5.4):
    """A steel tower of four curved legs with braces, two decks and a mast."""
    root = empty(); W_ = lambda q: w / 2 * (0.10 + 0.90 * (1 - q) ** 2.1); L = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; qs = np.concatenate([np.linspace(0, .62, 10), np.linspace(.67, 1, 8)])
    p = lambda k, q: (L[k % 4][0] * W_(q), L[k % 4][1] * W_(q), h * q)
    for k in range(4): obj(tube([p(k, q) for q in np.linspace(0, 1, 40)], np.linspace(.17, .06, 40), m, n=8), parent=root)
    for i, q in enumerate(qs):
        r = mix(.07, .03, q)
        for k in range(4):
            if i: obj(tube([p(k, q), p(k + 1, q)], r, m, n=6), parent=root)
            if i < len(qs) - 1 and i: obj(tube([p(k, q), p(k + 1, qs[i + 1])], r * .7, m, n=6), parent=root); obj(tube([p(k + 1, q), p(k, qs[i + 1])], r * .7, m, n=6), parent=root)
    warm = mat('deck', (0, 0, 0), emit=(1, .70, .38), power=5)
    for q, s, t in ((.42, 1.75, .6), (.80, 1.9, .34)): b = 2 * W_(q) * s * .72; box((b, b, t), m, (0, 0, h * q), bev=.04, parent=root); box((b + .03, b + .03, t * .42), warm, (0, 0, h * q + t * .08), bev=0, parent=root)
    cyl(.07, h * .24, m, (0, 0, h * 1.10), parent=root, r2=.02); return root

def lantern(m, cap, r=0.4):
    root = empty(); P = [(r * (0.45 + .55 * math.sin(math.pi * k) ** .6) * (1 + .035 * math.cos(k * TAU * 9)), (k - .5) * r * 2.3) for k in np.linspace(0, 1, 90)]; obj(lathe(P, m, 48, angle=180), parent=root)
    for s in (-1, 1): cyl(r * .47, r * .2, cap, (0, 0, s * r * 1.2), parent=root, bev=.01)
    cyl(.012, 1.2, cap, (0, 0, r * 1.3 + .6), n=8, parent=root); return root

# ------------------------------------------------------------------ money in the machine
def note_sheet(m, L, B, a, d, sag=0.05):
    """One bank note whose far end is at point a and that lies along direction d (towards a)."""
    a, d = np.array(a, float), np.array(d, float); d /= np.linalg.norm(d); up = np.cross((1, 0, 0), d); nx, ny = 30, 8
    P = [a - d * L * i / nx + np.array((1, 0, 0)) * B * (j / ny - .5) + up * (sag * math.sin(i / nx * 4.2) * (i / nx) + .05 * (2 * j / ny - 1) ** 2 * i / nx) for i in range(nx + 1) for j in range(ny + 1)]
    return obj(surface(np.array(P).reshape(nx + 1, ny + 1, 3), m, uv=[(1 - i / nx, 1 - j / ny) for i in range(nx + 1) for j in range(ny + 1)]))

def reel_picture():
    def make():
        w, h = 480, 440; im = Image.new('RGB', (w, h * 8), '#efe6d2'); d = ImageDraw.Draw(im); kinds = ['7', 'crown', 'BAR', 'gem', '7', 'bell', 'crown', 'BAR']
        for k, s in enumerate(kinds):
            y = h * (7 - k); c = (w / 2, y + h / 2); d.line([(0, y), (w, y)], fill='#c9b99a', width=5)
            if s == '7': d.text((c[0] + 7, c[1] + 9), '7', font=font('wide', 400), fill='#3a0503', anchor='mm'); d.text(c, '7', font=font('wide', 400), fill='#c3140c', anchor='mm', stroke_width=9, stroke_fill='#e0a63a')
            elif s == 'BAR': d.rounded_rectangle([40, c[1] - 85, w - 40, c[1] + 85], 26, fill='#141416', outline='#d79a2e', width=12); d.text(c, 'BAR', font=font('wide', 130), fill='#eab24a', anchor='mm')
            elif s == 'crown': P = [(-150, 110), (-175, -70), (-85, 10), (0, -130), (85, 10), (175, -70), (150, 110)]; d.polygon([(c[0] + a, c[1] + b) for a, b in P], fill='#dc9a24', outline='#7a4a0a', width=9); [d.ellipse([c[0] + a - 22, c[1] + b - 22, c[0] + a + 22, c[1] + b + 22], fill='#c3140c') for a, b in ((-175, -80), (0, -140), (175, -80))]
            elif s == 'gem': P = [(-90, -95), (90, -95), (160, -20), (0, 135), (-160, -20)]; d.polygon([(c[0] + a, c[1] + b) for a, b in P], fill='#2f6fb8', outline='#123', width=9); [d.line([(c[0] + a, c[1] - 20), (c[0], c[1] + 135)], fill='#a9d2f5', width=7) for a in (-60, 60)]; d.line([(c[0] - 160, c[1] - 20), (c[0] + 160, c[1] - 20)], fill='#a9d2f5', width=7)
            else: d.pieslice([c[0] - 110, c[1] - 130, c[0] + 110, c[1] + 130], 180, 360, fill='#dc9a24'); d.polygon([(c[0] - 110, c[1]), (c[0] + 110, c[1]), (c[0] + 160, c[1] + 95), (c[0] - 160, c[1] + 95)], fill='#dc9a24'); d.ellipse([c[0] - 30, c[1] + 80, c[0] + 30, c[1] + 140], fill='#7a4a0a')
        return im
    return picture('reel', make)

def reel(m, R=1.15, w=0.98):
    """A slot machine reel around the x axis; symbol 0 faces -y."""
    n = 96; P, U = [], []
    for i in range(n + 1):
        a = TAU * i / n
        for j in range(2): P.append((w * (j - .5), -R * math.cos(a), R * math.sin(a))); U.append((j, (i / n + .5 / 8)))
    return obj(surface(np.array(P).reshape(n + 1, 2, 3), m, uv=U, flip=True))

def coin(m, r=0.16):
    return lathe([(0, .022), (r * .74, .022), (r * .78, .034), (r * .95, .034), (r, .02), (r, -.02), (r * .95, -.034), (r * .78, -.034), (r * .74, -.022), (0, -.022)], m, 40, 'coin')

# ------------------------------------------------------------------ jet and clouds
def loft(sections, m, axis=2):
    """A wing: sections are (front point, chord, thickness), chord runs towards -x, axis is the thick direction."""
    k = 18; t = (1 - np.cos(np.linspace(0, math.pi, k))) / 2; y = 2.9 * (0.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1036 * t ** 4); P = []
    for (x, yy, z), ch, th in sections:
        for q, s in [(a, b) for a, b in zip(t, y)] + [(a, -b) for a, b in list(zip(t, y))[-2:0:-1]]: v = [x - ch * q, yy, z]; v[axis] += s * th * 1.7; P.append(v)
    n = 2 * k - 2; P = np.array(P).reshape(len(sections), n, 3); o = surface(P, m, closed_v=True, angle=50); e = len(sections); return mesh(P.reshape(-1, 3), [tuple(p.vertices) for p in o.polygons] + [tuple(range((e - 1) * n, e * n))], m, 'wing', 50)

def jet(body, trim, glass, light):
    """A private jet, nose towards +x, about 8 long."""
    from scipy.interpolate import PchipInterpolator
    root = empty(); S = [0, .012, .035, .07, .12, .19, .30, .60, .74, .87, .96, 1]; R = PchipInterpolator(S, [0, .10, .20, .32, .45, .54, .56, .56, .51, .33, .15, .04]); Z = PchipInterpolator(S, [-.17, -.165, -.14, -.10, -.045, 0, 0, 0, .04, .17, .28, .32]); L = 8.0
    p = lambda s, a, k=1.0: (L * (.5 - s), k * float(R(s)) * math.cos(a), float(Z(s)) + k * float(R(s)) * math.sin(a))
    s_ = np.concatenate([np.linspace(0, .2, 40) ** 1.0, np.linspace(.21, 1, 60)]); obj(surface([[p(s, a) for a in np.linspace(0, TAU, 72, endpoint=False)] for s in s_], body, closed_v=True), parent=root)
    def patch_(s0, s1, a0, a1, m, e=2.6, k=1.006, n=22): # a rounded patch lying on the skin
        g = np.linspace(0, TAU, n * 2, endpoint=False); f = lambda v: np.sign(v) * abs(v) ** (2 / e); V = []
        for q in np.linspace(0, 1, 6): V.append([p((s0 + s1) / 2 + (s1 - s0) / 2 * q * f(math.cos(x)), (a0 + a1) / 2 + (a1 - a0) / 2 * q * f(math.sin(x)), k) for x in g])
        return obj(surface(V, m, closed_v=True), parent=root)
    for q in (0, 1):
        A = (lambda a: a) if q == 0 else (lambda a: math.pi - a)
        for i in range(8): s = .235 + i * .042; patch_(s - .012, s + .012, A(.10), A(.50), trim, k=1.004); patch_(s - .0095, s + .0095, A(.14), A(.46), light, k=1.009)
        patch_(.088, .137, A(.62), A(1.10), glass); patch_(.078, .120, A(1.13), A(1.54), glass)
        obj(tube([p(s, A(-.12), 1.0) for s in np.linspace(.03, .95, 60)], np.interp(np.linspace(0, 1, 60), [0, .1, .9, 1], [.004, .018, .018, .004]), trim, n=8), parent=root)
        y = 1 if q == 0 else -1; obj(loft([((.75, y * .30, -.28), 2.35, .13), ((-.15, y * 1.5, -.18), 1.35, .10), ((-1.25, y * 3.5, .02), .62, .07), ((-1.42, y * 3.68, .12), .50, .05), ((-1.75, y * 3.80, .55), .24, .04)], body), parent=root)
        e = empty((-1.75, y * .98, .30), root); N = [(0.0, .62), (.13, .60), (.255, .72), (.30, .84), (.335, .74), (.355, .45), (.35, 0), (.30, -.62), (.215, -.86), (.19, -.84), (.13, -.70), (.0, -.95)]
        obj(lathe(N, body, 48, angle=60), rot=(0, rad(90), 0), parent=e); obj(tube([(.80, .315 * math.cos(a), .315 * math.sin(a)) for a in np.linspace(0, TAU, 60, endpoint=False)], .035, trim, True, 12), parent=e); obj(loft([((.35, -y * .28, 0), 1.0, .05), ((.35, -y * .62, -.05), 1.1, .05)], body), parent=e)
        obj(loft([((-3.42, 0, 1.86), 1.0, .06), ((-3.95, y * 1.45, 1.93), .48, .04)], body), parent=root)
    obj(loft([((-2.35, 0, .25), 1.75, .11), ((-3.32, 0, 1.88), 1.05, .08)], body, 1), parent=root); return root

def cloud_deck(m, w=60, d=80, n=420, seed=1, k=1.0):
    """The top of a sea of clouds: many round heaps, seen from above."""
    rnd = np.random.default_rng(seed); X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(0, d, int(n * d / w)), indexing='ij'); Z = np.full(X.shape, -1.2)
    big = [(rnd.uniform(-w / 2, w / 2), rnd.uniform(0, d), rnd.uniform(.9, 2.7)) for _ in range(800)]; sm = []
    for x, y, r in big: a, q = rnd.uniform(0, TAU, 16), r * np.sqrt(rnd.uniform(0, .95, 16)); sm += [(x + q_ * math.cos(b), y + q_ * math.sin(b), r * rnd.uniform(.16, .40), -r * .62 + .72 * math.sqrt(max(0, r * r - q_ * q_))) for b, q_ in zip(a, q)]
    for x, y, r, z in [(x, y, r, -r * .62) for x, y, r in big] + sm:
        i0, i1 = np.searchsorted(X[:, 0], (x - r, x + r)); j0, j1 = np.searchsorted(Y[0], (y - r, y + r)); s = np.s_[i0:i1, j0:j1]; q = r * r - (X[s] - x) ** 2 - (Y[s] - y) ** 2; Z[s] = np.where(q > 0, np.maximum(Z[s], z + .72 * np.sqrt(np.maximum(q, 0))), Z[s])
    from scipy.ndimage import gaussian_filter
    Z = gaussian_filter(Z, .9) * k; return obj(surface(np.stack([X, Y, Z], -1), m))

# ------------------------------------------------------------------ eyes
def eye(R=1.0, lid=None, rim=None, lash=None):
    """An eye ball with golden iris and two metal lids. Returns (root, ball, upper lid, lower lid, lashes); lids turn around x."""
    def make():
        n = 900; Y, X = np.mgrid[0:n, 0:n] / (n / 2) - 1; r, a = np.hypot(X, Y), np.arctan2(Y, X); rnd = np.random.default_rng(3); w = sum(rnd.uniform(.3, 1) * np.sin(a * f + rnd.uniform(0, 6) + 2.5 * r * rnd.normal()) for f in (23, 37, 51, 74, 97, 131)) / 3.2
        k = np.clip((r - .36) / .6, 0, 1); c = np.stack([.42 + .50 * (1 - k) + .22 * w, .20 + .30 * (1 - k) + .14 * w, .03 + .07 * (1 - k) + .03 * w], -1); c *= np.clip((1.0 - r) * 9, .08, 1)[..., None]; c[r < .38 + .012 * np.sin(a * 60)] = .004; c = np.clip(c, 0, 1); return Image.fromarray((c * 255).astype(np.uint8))
    white = mat('sclera', (.80, .76, .70), 0, .10, coat=1, sub=.1); iris = tex(mat('iris', (1, 1, 1), 0, .10, coat=1), picture('iris', make)); root = empty(); b = empty(parent=root); ball(R, white, n=64, parent=b); A = .50; P, U = [], []
    for i in range(24):
        for j in range(72): q, a = A * i / 23, TAU * j / 72; f = R * (1.004 + .045 * math.cos(q / A * math.pi / 2)); P.append((f * math.sin(q) * math.cos(a), -f * math.cos(q), f * math.sin(q) * math.sin(a))); U.append((.5 + .498 * i / 23 * math.cos(a), .5 + .498 * i / 23 * math.sin(a)))
    obj(surface(np.array(P).reshape(24, 72, 3), iris, closed_v=True, uv=U, flip=True), parent=b); L, hairs = [], []
    for s in (1, -1): # quarter shells: from the open edge over the top to the back
        g = empty(parent=root); n, k = 60, 26; T = lambda r, q, a: (r * math.cos(a), -r * math.sin(a) * math.cos(q), s * r * math.sin(a) * math.sin(q)); q_ = np.linspace(0, math.pi * .62, k); a_ = np.linspace(.02, math.pi - .02, n)
        for r, fl in ((R * 1.05, s < 0), (R * 1.10, s > 0)): obj(surface([[T(r, q, a) for a in a_] for q in q_], lid, flip=fl), parent=g)
        obj(tube([T(R * 1.078, 0, a) for a in a_], R * .042, rim, n=12), parent=g); L.append(g)
        if lash and s > 0: # thick, curved lashes that sit in the rim of the upper lid
            for a in np.linspace(.42, math.pi - .42, 13): k = math.sin(a); d = np.array((math.cos(a) * 1.0, -k, 0)); hairs.append(obj(tube([R * (.13 + .27 * k) * (d * (q * .9) + np.array((0, 0, 1)) * (q ** 2 * .62 - q * .12)) for q in np.linspace(0, 1, 12)], R * np.linspace(.034, .010, 12), lash, n=10), T(R * 1.09, 0, a), parent=g))
    return root, b, *L, hairs

# ------------------------------------------------------------------ phone
def call_picture(name='Sie', sub='Videoanruf …', kind=0):
    def make():
        w, h = 900, 1950; Y, X = np.mgrid[0:h, 0:w]; g = np.exp(-(((X - w / 2) / 420) ** 2 + ((Y - 640) / 520) ** 2)); im = Image.fromarray((np.stack([14 + 62 * g, 13 + 36 * g, 15 + 14 * g], -1)).astype(np.uint8)); d = ImageDraw.Draw(im); c = (w // 2, 640); r = 235
        for k in range(4): d.ellipse([c[0] - r - 40 - 46 * k, c[1] - r - 40 - 46 * k, c[0] + r + 40 + 46 * k, c[1] + r + 40 + 46 * k], outline=(int(190 - 40 * k), int(125 - 27 * k), int(50 - 10 * k)), width=6 - k)
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill='#c98f3c'); a = Image.new('L', (w, h), 0); q = ImageDraw.Draw(a) # a plain head with long hair
        q.ellipse([c[0] - 118, c[1] - 160, c[0] + 118, c[1] + 90], fill=255); q.rounded_rectangle([c[0] - 118, c[1] - 40, c[0] + 118, c[1] + 165], 50, fill=255); q.ellipse([c[0] - 200, c[1] + 100, c[0] + 200, c[1] + 420], fill=255); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255); im.paste(Image.new('RGB', (w, h), '#1a1310'), (0, 0), Image.composite(a, Image.new('L', (w, h), 0), m)); d = ImageDraw.Draw(im)
        d.ellipse([c[0] - 66, c[1] - 92, c[0] + 66, c[1] + 66], fill='#b98246'); d.text((w / 2, 1085), name, font=font('small', 130), fill='#fff6e8', anchor='mm'); d.text((w / 2, 1205), sub, font=font('small', 62), fill='#c9b48f', anchor='mm'); d.text((w / 2, 95), '02:59', font=font('small', 58), fill='#f3e6cf', anchor='mm')
        for x, col in ((245, '#e0251b'), (w - 245, '#1fc24a')): d.ellipse([x - 128, 1560 - 128, x + 128, 1560 + 128], fill=col)
        x = w - 245; d.rounded_rectangle([x - 72, 1560 - 42, x + 26, 1560 + 42], 18, fill='white'); d.polygon([(x + 36, 1560 - 10), (x + 74, 1560 - 38), (x + 74, 1560 + 38), (x + 36, 1560 + 10)], fill='white')
        x = 245; d.arc([x - 78, 1528, x + 78, 1684], 208, 332, fill='white', width=36); [d.rounded_rectangle([x + s * 62 - 24, 1552, x + s * 62 + 24, 1600], 12, fill='white') for s in (-1, 1)]; return im
    return picture(f'call{kind}', make)

def phone(scr, body=None, h=3.6, back=True):
    """A phone facing -y. scr is the material of its screen."""
    w = h * .476; root = empty(); r = h * .068; rbox(w, h, h * .034, r, body or M['steel'], bev=h * .012, parent=root); rbox(w * .972, h * .987, .012, r * .92, M['black'], (0, -h * .0285, 0), .004, root)
    q = round_rect(w * .93, h * .966, r * .8, 12); a, b = w * .93, h * .966; obj(mesh([(x, 0, z) for x, z in q], [tuple(range(len(q)))], scr, 'screen', 180, [(x / a + .5, z / b + .5) for x, z in q]), (0, -h * .0285 - .014, 0), parent=root)
    rbox(w * .27, h * .021, .006, h * .0103, M['black'], (0, -h * .0285 - .019, h * .452), .001, root); box((.03, h * .02, h * .1), body or M['steel'], (w / 2 + .012, 0, h * .16), bev=.008, parent=root); return root

# ------------------------------------------------------------------ car wheel
def wheel(R=1.5, rim=None, tyre=None, dark=None):
    """A car wheel facing -y. Returns (root, turning part)."""
    root = empty(); t = empty(parent=root); r = R * .77; f = lambda p, m, par, a=40, n=128: obj(lathe(p, m, n, angle=a), rot=(rad(90), 0, 0), parent=par)
    f([(r, -.55), (r * .985, .02), (r * 1.01, .20), (r * 1.05, .25), (R * .90, .30), (R * .97, .24), (R, .12), (R, -.50), (R * .95, -.62), (r, -.62)], tyre, t, 50)
    for q in (.87, .885, .965): f([(R * q - .006, .285 if q < .9 else .245), (R * q, .30 if q < .9 else .255), (R * q + .006, .285 if q < .9 else .245)], tyre, t, 180)
    f([(r * .90, -.55), (r * .90, .10), (r * .955, .17), (r * .985, .235), (r * 1.02, .235), (r * 1.03, .17)], rim, t, 35); n = 10
    for i in range(n):
        for s in (-1, 1):
            a = TAU * i / n; V = []
            for q in np.linspace(0, 1, 14): rr = mix(R * .10, r * .955, q); off = s * mix(.035, .105, q) * R * .9; y = -(mix(.03, .17, q ** 1.8)); w = mix(.050, .030, q) * R; c_ = np.array((math.cos(a), 0, math.sin(a))); n_ = np.array((-math.sin(a), 0, math.cos(a))); V.append([tuple(c_ * rr + n_ * (off + u * w) + np.array((0, y + v, 0))) for u, v in ((-1, .16), (-1, .03), (-.6, 0), (.6, 0), (1, .03), (1, .16))])
            obj(surface(V, rim, closed_v=True, angle=35), parent=t)
    f([(0, .10), (R * .10, .10), (R * .13, .07), (R * .19, .04), (R * .20, -.1)], rim, t); f([(0, .125), (R * .085, .12), (R * .095, .10)], M['black'], t); ring(R * .092, .010, rim, (0, -.118, 0), t, 60)
    for i in range(5): a = TAU * i / 5 + .3; cyl(R * .017, .06, M['steel'], (R * .15 * math.cos(a), -.075, R * .15 * math.sin(a)), (rad(90), 0, 0), n=6, bev=.004, parent=t)
    disc = mat('brake', (.42, .42, .44), 1, .28, rough_var=.1, rough_scale=20); f([(R * .20, -.10), (R * .60, -.10), (R * .60, -.17), (R * .2, -.17)], disc, t); hole = cyl_mesh(R * .011, .01, M['black'])
    for i in range(24):
        for k in range(3): a = TAU * (i + k * .33) / 24; q = R * (.34 + .09 * k); obj(hole, (q * math.cos(a), .097, q * math.sin(a)), (rad(90), 0, 0), parent=t)
    cal = mat('caliper', (.42, .012, .008), 0, .25, coat=.6); a = np.linspace(-.42, .42, 14); obj(surface([[tuple(np.array((math.cos(x), 0, math.sin(x))) * R * q + np.array((0, y, 0))) for q, y in ((.42, .02), (.42, .20), (.65, .20), (.65, .02), (.62, -.0), (.45, -.0))] for x in a], cal, closed_v=True, angle=35), (0, 0.03, 0), (0, rad(-150), 0), parent=root); return root, t

def cyl_mesh(r, h, m, n=16):
    o = cyl(r, h, m, n=n); me = o.data; D.objects.remove(o); return me

# ------------------------------------------------------------------ dials
def dial(R, face, rim, numbers, a0, a1, minor=5, num_r=.70, size=.2, tick=None, hot=None, ink=None, fnt='small'):
    """A round instrument facing -y: numbers from angle a0 to a1 (degrees, clockwise from the top)."""
    root = empty(); f = lambda p, m, a=40: obj(lathe(p, m, 160, angle=a), rot=(rad(90), 0, 0), parent=root); f([(0, 0), (R, 0), (R, .02)], face); f([(R * .985, 0), (R * 1.0, .22), (R * 1.03, .28), (R * 1.09, .30), (R * 1.14, .24), (R * 1.16, .10), (R * 1.16, -.2)], rim)
    tick, ink = tick or M['white'], ink or M['white']; n = (len(numbers) - 1) * minor; pos = lambda a, r: (r * math.sin(rad(a)), r * math.cos(rad(a)))
    for i in range(n + 1):
        a = mix(a0, a1, i / n); big = i % minor == 0
        if i == n and (a1 - a0) >= 359.9: break
        x, z = pos(a, R * (.90 if big else .925)); box((.045 if big else .018, .03, R * (.12 if big else .06)), hot if hot and i / n > .82 else tick, (x, -.02, z), (0, rad(a), 0), bev=.004, parent=root)
    for i, s in enumerate(numbers):
        if s: x, z = pos(mix(a0, a1, i / (len(numbers) - 1)), R * num_r); word(s, size, ink, (x, -.02, z), depth=.02, bev=.003, font=fnt, parent=root)
    return root

def needle(L, w, m, hub, parent=None, tail=.22, y=-.10):
    """A pointer to the top (+z), turned with rotation_euler.y (degrees clockwise)."""
    p = empty((0, y, 0), parent); o = outline([(-w, -L * tail), (w, -L * tail), (w * .75, 0), (w * .18, L), (-w * .18, L), (-w * .75, 0)], .03, m, .006); o.parent = p; cyl(w * 2.6, .09, hub, (0, -.02, 0), (rad(90), 0, 0), bev=.015, parent=p); return p

def sweep_picture():
    def make():
        n = 1000; Y, X = np.mgrid[0:n, 0:n] / (n / 2) - 1; a = (np.arctan2(X, -Y) % TAU) / TAU; r = np.hypot(X, Y); k = np.clip(a, 0, 1) ** 3.2 * (r < .995) * .55 + (a > .994) * (r < .995) * 1.0; return Image.fromarray((np.stack([k, k * .42, k * .07], -1).clip(0, 1) * 255).astype(np.uint8))
    return picture('sweep', make)

# ------------------------------------------------------------------ controller
def controller(body, trim, light):
    """A game controller lying flat, top +z, sticks towards the player (-y). Returns (root, sticks, buttons)."""
    root = empty()
    def f(bm):
        def part(loc, sc, rz=0, rx=0): g = bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1); bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ Matrix.Rotation(rad(rz), 4, 'Z') @ Matrix.Rotation(rad(rx), 4, 'X') @ Matrix.Diagonal((*sc, 1)), verts=g['verts'])
        part((0, .05, 0), (1.25, .62, .30))
        for q in (-1, 1): part((q * 1.02, .10, .0), (.66, .66, .33)); part((q * 1.30, -.42, -.05), (.42, .80, .31), q * 16, 6); part((q * 1.48, -.98, -.13), (.32, .50, .27), q * 18, 10); part((q * .52, -.28, -.02), (.42, .40, .27))
    obj(melt(obj(bm_mesh(f, body, 'pad')), .028, 14, body), parent=root); st, bt = [], []; f = lambda p, m, loc, par, a=40: obj(lathe(p, m, 64, angle=a), loc, parent=par)
    for x in (-.52, .52):
        f([(.27, .16), (.29, .245), (.265, .27), (.235, .245), (.22, .16)], trim, (x, -.33, 0), root, 180); s = empty((x, -.33, .20), root); f([(.0, -.05), (.07, -.05), (.065, .10), (.10, .14), (.205, .15), (.225, .18), (.215, .215), (.18, .222), (.15, .195), (0, .175)], M['rubber'], (0, 0, 0), s, 60); st.append(s)
    x, y = -1.05, .16; p = [(.09, .27), (.09, .09), (.27, .09), (.27, -.09), (.09, -.09), (.09, -.27), (-.09, -.27), (-.09, -.09), (-.27, -.09), (-.27, .09), (-.09, .09), (-.09, .27)]; o = outline(p, .12, M['black'], .02); o.rotation_euler = (0, 0, 0); o.location = (x, y, .345); o.parent = root; bt.append(o)
    for i, (dx, dy) in enumerate(((0, .21), (.21, 0), (0, -.21), (-.21, 0))): bt.append(obj(lathe([(0, .055), (.07, .05), (.092, .03), (.095, 0), (.095, -.08)], trim if i % 2 == 0 else M['black'], 40, angle=60), (1.05 + dx, y + dy, .335), parent=root))
    o = rbox(.92, .40, .04, .08, M['black'], (0, .24, .312), .015, root); o.rotation_euler = (rad(-3), 0, 0); o = rbox(.98, .46, .02, .10, light, (0, .24, .300), .012, root); o.rotation_euler = (rad(-3), 0, 0)
    for q in (-1, 1): box((.56, .20, .12), trim, (q * 1.02, .73, .12), (rad(-18), 0, rad(q * -8)), bev=.05, seg=5, parent=root); cyl(.045, .03, trim, (q * .62, .36, .325), n=24, bev=.008, parent=root)
    return root, st, bt

# ------------------------------------------------------------------ couch
def couch(leather, foot, knob, w=3.9):
    """A chesterfield sofa, front towards -y, seat 0.95 high. Returns (root, cushions)."""
    root = empty(); k = 5.2; W_ = w - .9
    def tuft(x, z): return .13 * (abs(math.cos((x + z) * k / 1.6)) * abs(math.cos((x - z) * k / 1.6))) ** .42
    X, Z = np.linspace(-W_ / 2 - .12, W_ / 2 + .12, 170), np.linspace(0, 1.0, 76); P = []
    for x in X: # back: tufted front, rolled over the top
        row = [(x, .42 - .10 * z - tuft(x, z) * min(1, (1.0 - z) * 6 + .15), .85 + z * 1.0) for z in Z]; row += [(x, .55 - .29 * math.cos(a) - .03, 1.85 + .27 * math.sin(a)) for a in np.linspace(.1, math.pi, 16)]; row += [(x, .81, 0.3)]; P.append(row)
    obj(surface(P, leather, angle=180, flip=True), parent=root); b = bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=.034), knob, 'knob', 180); s = math.pi * 1.6 / k / 2
    for i in range(-12, 13):
        for j in range(-12, 13):
            if (i + j) % 2 == 0:
                x, z = i * s, j * s
                if abs(x) < W_ / 2 and .05 < z < .93: obj(b, (x, .42 - .10 * z - .02, .85 + z), parent=root, scale=(1, .6, 1))
    for q in (-1, 1): # arms: a roll on a panel
        x = q * (w / 2 - .30); box((.40, 1.75, 1.05), leather, (x, -.12, .80), bev=.09, seg=5, parent=root); cyl(.30, 1.78, leather, (x + q * .02, -.12, 1.38), (rad(90), 0, 0), n=72, bev=.05, parent=root); a = np.linspace(0, TAU, 80, endpoint=False)
        obj(tube(np.stack([x + q * .02 + .255 * np.cos(a), 0 * a - 1.015, 1.38 + .255 * np.sin(a)], 1), .016, knob, True, 8), parent=root)
        for y in (-.85, .55): obj(lathe([(0, 0), (.06, 0), (.05, .06), (.10, .15), (.11, .22), (.07, .29), (0, .29)], foot, 32, angle=180), (q * (w / 2 - .32), y, 0), parent=root)
    box((w - .5, 1.55, .32), leather, (0, -.18, .46), bev=.06, seg=4, parent=root); C = []; cw = W_ / 2
    for q in (-1, 1): # seat cushions, a little puffed
        n = 40; U = np.linspace(-1, 1, n); P = []; e = lambda u, v: (max(0, 1 - abs(u) ** 7) * max(0, 1 - abs(v) ** 7)) ** .42
        T = [[(u * (cw / 2 - .02), v * .72, .16 * e(u, v) + .05 * (1 - u * u) * (1 - v * v)) for v in U] for u in U]; B_ = [[(x, y, -.13 * e(U[i], U[j])) for j, (x, y, z) in enumerate(r)] for i, r in enumerate(T)]
        g = empty((q * cw / 2, -.28, .79), root); obj(surface(T, leather), parent=g); obj(surface(B_, leather, flip=True), parent=g); E_ = round_rect(cw - .05, 1.43, .10, 8); obj(tube([(x, y, 0) for x, y in E_], .018, leather, True, 8), parent=g); C.append(g)
    return root, C

# ------------------------------------------------------------------ record player
def record(m, label, trim, R=1.6):
    """A record lying flat, turning around z."""
    root = empty(); r = np.linspace(R * .36, R * .965, 420); z = .022 + .0022 * np.sin(r * 260) - .004 * ((np.abs(r - R * .56) < .012) | (np.abs(r - R * .74) < .012)); obj(lathe([(R * .34, .02)] + list(zip(r, z)) + [(R * .985, .026), (R, .012), (R, -.012), (0, -.012)], m, 200, 'record', 180), parent=root)
    obj(lathe([(0, .024), (R * .335, .024), (R * .34, .018)], label, 96), parent=root); obj(tube([(R * .30 * math.cos(a), R * .30 * math.sin(a), .026) for a in np.linspace(0, TAU, 80, endpoint=False)], .007, trim, True, 8), parent=root); cyl(.035, .12, M['chrome'], (0, 0, .06), n=24, bev=.01, parent=root)
    for i in range(3): a = TAU * i / 3; box((R * .16, .035, .006), trim, (R * .17 * math.cos(a), R * .17 * math.sin(a), .027), (0, 0, a), bev=0, parent=root)
    return root

def tonearm(m, dark, L=2.0):
    """An S-shaped arm; its pivot is the origin, the needle hangs at (0, -L)."""
    root = empty(); cyl(.24, .10, dark, (0, 0, .05), bev=.02, parent=root); cyl(.13, .34, m, (0, 0, .24), bev=.02, parent=root); P = [(0, .55, .34), (0, 0, .34), (0, -L * .35, .33), (-.10, -L * .6, .32), (-.10, -L * .75, .31), (0, -L * .90, .29)]
    from scipy.interpolate import PchipInterpolator
    t = np.linspace(0, 1, len(P)); q = np.linspace(0, 1, 60); obj(tube(np.stack([PchipInterpolator(t, [p[k] for p in P])(q) for k in range(3)], 1), .034, m, n=16), parent=root); cyl(.13, .26, dark, (0, .56, .34), (rad(90), 0, 0), bev=.02, parent=root); box((.13, .34, .06), dark, (0, -L * .97, .25), (rad(9), 0, 0), bev=.015, parent=root); box((.10, .16, .10), m, (0, -L, .17), bev=.02, parent=root); return root
