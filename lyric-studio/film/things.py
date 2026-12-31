"""Objects for the 3D films."""
from kit import *

def sack(m, rope, r=1.0, seed=1):
    """A full, tied sack. Folds run into the neck, the bottom sits flat."""
    nu, nv = 220, 150; P = []
    prof = [(0.0, 0.0), (0.62, 0.0), (0.93, 0.10), (1.06, 0.40), (1.02, 0.78), (0.84, 1.15), (0.56, 1.45), (0.30, 1.64), (0.17, 1.74), (0.16, 1.80), (0.26, 1.92), (0.40, 2.10), (0.44, 2.20)]
    t = np.linspace(0, 1, len(prof)); s = np.linspace(0, 1, nv); k = np.ones(3) / 3
    from scipy.interpolate import PchipInterpolator
    R, Z = PchipInterpolator(t, [p[0] for p in prof])(s), PchipInterpolator(t, [p[1] for p in prof])(s)
    for i in range(nv):
        neck = clamp((Z[i] - 0.55) / 1.2); body = clamp(Z[i] / 0.25)
        for j in range(nu):
            a = 2 * math.pi * j / nu; d = Vector((math.cos(a), math.sin(a), 0))
            f = 1 - abs(noise.noise(Vector((d.x * 2.6, d.y * 2.6, seed * 5.1 + Z[i] * 0.25)))) * 2.2; f2 = noise.noise(Vector((d.x * 7, d.y * 7, seed * 3.3 + Z[i] * 0.4)))
            soft = noise.noise(Vector((d.x * 1.3, d.y * 1.3, Z[i] * 1.4 + seed * 9.7))); crease = 1 - abs(noise.noise(Vector((d.x * 1.9 + Z[i], d.y * 1.9 - Z[i], Z[i] * 1.7 + seed)))) * 2
            q = R[i] * (1 + 0.16 * neck * f + 0.07 * neck * f2 + body * (0.10 * soft + 0.05 * max(0, crease) ** 3))
            P.append((q * d.x, q * d.y, Z[i] + body * 0.03 * f2 + (0.10 * f if i > nv * 0.88 else 0) * (i - nv * 0.88) / (nv * 0.12)))
    F = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu)]
    root = empty(); o = obj(mesh(np.array(P) * r, F, m, 'sack', 180), parent=root); o.modifiers.new('sub', 'SUBSURF').render_levels = 1
    for z, q in ((1.72, 0.205), (1.775, 0.20), (1.83, 0.205)):
        a = np.linspace(0, 2 * np.pi, 240, endpoint=False); tw = 16
        for ph in (0, 2 * np.pi / 3, 4 * np.pi / 3): obj(tube(np.stack([(q + 0.016 * np.cos(tw * a + ph)) * np.cos(a), (q + 0.016 * np.cos(tw * a + ph)) * np.sin(a), z + 0.016 * np.sin(tw * a + ph)], 1) * r, 0.017 * r, rope, True, 8), parent=root)
    return root

def vertebra(m, s=1.0):
    """A lumbar vertebra seen from behind: body, arch, spine and wings, melted together."""
    def f(bm):
        def part(fn, M_):
            g = fn(bm); bmesh.ops.transform(bm, matrix=M_, verts=g['verts'])
        T, Rm, S_ = Matrix.Translation, Matrix.Rotation, lambda *v: Matrix.Diagonal((*v, 1))
        cone = lambda r1, r2, d: (lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r1, radius2=r2, depth=d)); sph = lambda r: (lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r))
        part(cone(0.62, 0.50, 0.22), T((0, 0.55, -0.20)) @ S_(1, 0.78, 1)); part(cone(0.50, 0.62, 0.22), T((0, 0.55, 0.20)) @ S_(1, 0.78, 1)); part(cone(0.5, 0.5, 0.3), T((0, 0.55, 0)) @ S_(1, 0.78, 1))
        part(sph(0.2), T((0, -0.02, 0.0)) @ S_(1.7, 1.0, 1.35)); part(sph(0.2), T((0.26, 0.12, 0.05)) @ S_(1, 1.6, 1)); part(sph(0.2), T((-0.26, 0.12, 0.05)) @ S_(1, 1.6, 1))
        part(cone(0.17, 0.12, 0.62), T((0, -0.34, -0.12)) @ Rm(rad(68), 4, 'X') @ S_(0.55, 1.35, 1)); part(sph(0.15), T((0, -0.63, -0.24)) @ S_(0.62, 0.8, 1.35))
        for q in (1, -1):
            part(cone(0.13, 0.09, 0.66), T((q * 0.60, 0.02, 0.06)) @ Rm(rad(q * 80), 4, 'Y') @ S_(1.25, 0.7, 1)); part(sph(0.125), T((q * 0.93, 0.0, 0.12)) @ S_(1, 0.75, 1.25))
            part(sph(0.16), T((q * 0.30, -0.06, 0.30)) @ S_(0.8, 0.8, 1.3)); part(sph(0.15), T((q * 0.25, -0.08, -0.30)) @ S_(0.8, 0.8, 1.3))
    o = obj(bm_mesh(f, m, 'vertebra')); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = 0.028; r.use_smooth_shade = True
    q = o.modifiers.new('s', 'SMOOTH'); q.iterations = 9; q.factor = 0.6
    dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); D.objects.remove(o); smooth(me, 180); me.materials.clear(); me.materials.append(m); return me

# ------------------------------------------------------------------ letters that light up
def sign(text, size, loc, col=(1.0, 0.80, 0.55), side='gold', depth=0.2, bev=0.016, k=1.5, font='wide', fit=None, rot=(90, 0, 0), stand=False, parent=None, off=0.10):
    """Illuminated letters in a metal housing. The face is dark until lit() switches it on. stand: loc is where they stand."""
    face = mat('face', tuple(off * mix(v, 1, 0.1) for v in col), 0, 0.3 if col[1] > 0.3 else 0.5, coat=0.3 if col[1] > 0.3 else 0, emit=col, power=0); o = word(text, size, face, (0, 0, 0), rot, depth, bev, font, side=M[side] if isinstance(side, str) else side, fit=fit)
    bpy.context.view_layer.update(); z = 0
    if stand: z = -min((o.matrix_basis @ Vector(v))[2] for v in o.bound_box)
    o.location = (loc[0], loc[1], loc[2] + z); o['k'] = k; o['m'] = face.name
    if parent: o.parent = parent
    return o

def lit(o, t, hit=0.0):
    """Switches letters on at t = 0, with the short stutter of a real lamp."""
    v = 0.0 if t < 0 else 0.75 if t < 0.035 else 0.25 if t < 0.065 else 1.0
    power(D.materials[o['m']], o['k'] * v * (1 + 0.35 * hit + 0.5 * math.exp(-12 * max(0, t)) * (t > 0.065)))

# ------------------------------------------------------------------ prayer beads
def beads(bead, cap, thread, r=0.17, w=1.42, h=3.9, n=33):
    root = empty(); a = np.linspace(0, 2 * np.pi, 600); q = (1 - np.cos(a)) / 2 # 0 at the top, 1 at the bottom
    P = np.stack([w * np.sin(a) * (0.30 + 0.70 * q ** 0.8), 0 * a, -h * q], 1); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); step = L / (n + 1.6)
    obj(tube(P[:-1], 0.022, thread, True, 8), parent=root); b = lathe([(0.03, -r * 0.93)] + [(r * math.cos(x), r * 0.96 * math.sin(x)) for x in np.linspace(-1.35, 1.35, 22)] + [(0.03, r * 0.93)], bead, 40, 'bead', 180); d = lathe([(0.035, -0.02), (0.075, -0.018), (0.09, 0), (0.075, 0.018), (0.035, 0.02)], cap, 24, 'cap', 180)
    for i, (p, R) in enumerate(frames_along(P, step, (0, 1, 0), step * 1.3)):
        if (p - Vector((0, 0, -h))).length < step * 0.55: continue
        o = obj(b, p, (R @ Matrix.Rotation(rad(90), 3, 'Y')).to_euler(), 1.0, root); o.rotation_euler.rotate_axis('Z', i * 1.7)
    for i, (p, R) in enumerate(frames_along(P, step, (0, 1, 0), step * 1.8)): obj(d, p, (R @ Matrix.Rotation(rad(90), 3, 'Y')).to_euler(), 1.0, root)
    z = -h; obj(lathe([(0.02, 0.16), (0.10, 0.14), (0.12, 0.05), (0.09, -0.02), (0.15, -0.10), (0.17, -0.25), (0.12, -0.42), (0.08, -0.46), (0.12, -0.52), (0.13, -0.60), (0.02, -0.60)], cap, 48), (0, 0, z), parent=root)
    rnd = random.Random(4); silk = mat('silk', (0.30, 0.008, 0.012), 0, 0.42, sheen=0.6)
    for i in range(130):
        x, y = rnd.gauss(0, .045), rnd.gauss(0, .045); f = 2.0 + rnd.random() * .5; l = 1.05 + rnd.random() * .06; obj(tube([(x * (1 + f * s) , y * (1 + f * s), z - 0.58 - l * s) for s in np.linspace(0, 1, 7)], 0.011, silk, n=5), parent=root)
    return root

# ------------------------------------------------------------------ cell door
def key(m, L=0.62):
    root = empty(); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); obj(tube(np.stack([0.12 * np.cos(a), 0 * a, 0.10 * np.sin(a) - 0.10], 1), 0.028, m, True, 12), parent=root); cyl(0.03, L, m, (0, 0, -0.2 - L / 2), n=20, parent=root, bev=0.006); cyl(0.05, 0.05, m, (0, 0, -0.24), n=20, parent=root, bev=0.01)
    for z, w in ((-0.12, 0.15), (-0.2, 0.10), (-0.05, 0.12)): box((w, 0.035, 0.055), m, (w / 2 + 0.01, 0, -0.2 - L - z - 0.24 + 0.02), bev=0.006, parent=root)
    return root

def guard(m, brass):
    """Head and shoulders with a peaked cap, meant to be seen against the light, turned a little to the side."""
    root = empty(); h = empty((0, 0, 0), root); h.rotation_euler.z = rad(-38)
    ball(0.33, m, (0, 0.03, 0.06), 48, h, (0.86, 1.0, 1.05)); ball(0.24, m, (0, -0.09, -0.17), 40, h, (0.88, 1.0, 0.95)); ball(0.10, m, (0, -0.24, -0.29), 32, h, (1.1, 0.9, 0.7)) # skull, jaw, chin
    ball(0.062, m, (0, -0.35, -0.07), 24, h, (0.8, 1.1, 1.0)); obj(tube([(0, -0.29, 0.06), (0, -0.33, -0.01), (0, -0.36, -0.07)], [0.035, 0.042, 0.05], m, n=16), parent=h); [ball(0.075, m, (q * 0.285, 0.04, -0.03), 24, h, (0.4, 0.8, 1.2)) for q in (-1, 1)] # nose and ears
    cyl(0.165, 0.5, m, (0, 0.05, -0.42), parent=root); o = obj(lathe([(0, 0.05), (0.17, 0.04), (0.30, -0.03), (0.66, -0.16), (0.88, -0.27), (0.98, -0.45), (1.02, -0.8), (1.02, -1.8), (0, -1.8)], m, 64, angle=180), (0, 0.07, -0.48), scale=(1, 0.5, 1), parent=root)
    c = empty((0, 0, 0.17), h); c.rotation_euler.x = rad(-7); obj(lathe([(0, 0.30), (0.25, 0.29), (0.42, 0.235), (0.455, 0.20), (0.43, 0.165), (0.345, 0.10), (0.335, 0.0), (0, 0.0)], m, 64, angle=180), parent=c)
    a = np.linspace(-1.2, 1.2, 30); v = [(r * math.sin(x), -r * math.cos(x), 0.02 - 0.55 * (r - .33) * math.cos(x)) for x in a for r in (0.33, 0.53 - 0.17 * (abs(x) / 1.2) ** 2)]; o = obj(mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(29)], m, 'visor', 180), parent=c); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = 0.022
    cyl(0.06, 0.025, brass, (0, -0.40, 0.17), (rad(76), 0, 0), n=6, parent=c, bev=0.006); return root

# ------------------------------------------------------------------ money
def note_picture():
    """A made-up fifty: fine line patterns, no copy of a real note."""
    from PIL import Image, ImageDraw, ImageFont
    p = ROOT / 'work/fonts/note.png'
    if p.exists(): return p
    w, h = 1400, 740; im = Image.new('RGB', (w, h), '#d9b98a'); d = ImageDraw.Draw(im); X = np.arange(0, w, 4)
    for k in range(64): d.line([(int(x), int(h * k / 64 + 16 * math.sin(x / 70 + k * .33) + 8 * math.sin(x / 23 - k * .2))) for x in X], fill='#c79a5f' if k % 2 else '#cfa970', width=2)
    for cx, cy, R in ((980, 370, 250), (330, 380, 170)):
        for r in range(12, R, 9): d.line([(cx + (r + 9 * math.sin(11 * a + r * .05)) * math.cos(a), cy + (r + 9 * math.sin(11 * a + r * .05)) * math.sin(a)) for a in np.linspace(0, 6.2832, 260)], fill='#a8662c', width=3)
    d.rectangle([22, 22, w - 22, h - 22], outline='#8a4e1e', width=7); d.rectangle([40, 40, w - 40, h - 40], outline='#8a4e1e', width=2); f = lambda s: ImageFont.truetype(str(FONTS / 'wide.ttf'), s)
    d.text((980, 370), '50', font=f(250), fill='#6e3510', anchor='mm'); d.text((130, 120), '50', font=f(96), fill='#6e3510', anchor='mm'); d.text((w - 140, h - 110), '50', font=f(84), fill='#6e3510', anchor='mm')
    d.rectangle([600, 0, 650, h], fill='#d8d2c4'); [d.line([(600, y), (650, y + 30)], fill='#b9b1a0', width=4) for y in range(-30, h, 24)]
    im.save(p); return p

class Money:
    def __init__(self):
        self.paper = tex(mat('note', (1, 1, 1), 0, 0.62), note_picture()); self.edge = mat('edge', '#cdb48c', 0, 0.8); self.band = mat('band', '#efe9dc', 0, 0.55); self.L, self.B, self.T = 1.5, 0.79, 0.17; self.kinds = [self.make(s) for s in range(3)]
    def make(self, seed):
        """One bundle of notes as a single body: many thin, slightly shifted sheets."""
        rnd = random.Random(seed); n = 26; V, F, U, I = [], [], [], []; L, B, T = self.L, self.B, self.T
        for i in range(n):
            z0 = T * i / n; dx, dy, a = rnd.gauss(0, .008), rnd.gauss(0, .007), rnd.gauss(0, .004); hh = T / n * 0.78; curl = rnd.uniform(0, .012) * (1 + 1.6 * (i == n - 1)); b = len(V); m = 12
            for top in (0, 1):
                for k in range(m + 1):
                    x = L * (k / m - .5); lift = curl * (abs(x) / (L / 2)) ** 4 * (i / n)
                    for y in (-B / 2, B / 2): V.append((x * math.cos(a) - y * math.sin(a) + dx, x * math.sin(a) + y * math.cos(a) + dy, z0 + top * hh + lift)); U.append((k / m, (y + B / 2) / B))
            q = lambda t, k, s: b + t * (m + 1) * 2 + k * 2 + s
            for k in range(m):
                F.append((q(1, k, 0), q(1, k + 1, 0), q(1, k + 1, 1), q(1, k, 1))); I.append(0 if i == n - 1 else 1)
                if i == 0: F.append((q(0, k, 0), q(0, k, 1), q(0, k + 1, 1), q(0, k + 1, 0))); I.append(0)
                for s in (0, 1): F.append((q(0, k, s), q(0, k + 1, s), q(1, k + 1, s), q(1, k, s)) if s == 0 else (q(0, k, s), q(1, k, s), q(1, k + 1, s), q(0, k + 1, s))); I.append(1)
            for k in (0, m): F.append((q(0, k, 0), q(1, k, 0), q(1, k, 1), q(0, k, 1)) if k == 0 else (q(0, k, 0), q(0, k, 1), q(1, k, 1), q(1, k, 0))); I.append(1)
        me = mesh(V, F, self.paper, 'bundle', 30, U); me.materials.append(self.edge); me.polygons.foreach_set('material_index', I); return me
    def bundle(self, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, k=0):
        root = empty(loc, parent); root.rotation_euler = rot; obj(self.kinds[k % 3], parent=root); box((0.24, self.B + 0.035, self.T + 0.02), self.band, (0.0, 0, self.T / 2), bev=0.008, parent=root); return root

# ------------------------------------------------------------------ velcro
def fuzz(m, w, h, seed=2, tile=0.8, n=700):
    """The soft side of velcro: thousands of tiny loops on a wall in the x-z plane, facing -y."""
    rnd = random.Random(seed); V, F = [], []
    for i in range(n):
        x, z, a, r, t = rnd.random() * tile, rnd.random() * tile, rnd.random() * 6.28, rnd.uniform(.018, .034), rnd.uniform(-.5, .5); g = np.linspace(-0.6, 3.7, 9); b = len(V)
        for k, q in enumerate(g):
            u, v = r * math.cos(q), r * (1 + math.sin(q)); c = Vector((x + u * math.cos(a) + v * t, -v * 1.1, z + u * math.sin(a))); 
            for s in range(3): V.append((c.x + .0034 * math.cos(s * 2.09 + a), c.y + .0034 * math.sin(s * 2.09), c.z + .0034 * math.sin(s * 2.09 + a)))
        for k in range(8):
            for s in range(3): F.append((b + k * 3 + s, b + k * 3 + (s + 1) % 3, b + k * 3 + 3 + (s + 1) % 3, b + k * 3 + 3 + s))
    me = mesh(V, F, m, 'fuzz', 180); root = empty(); nx, nz = math.ceil(w / tile), math.ceil(h / tile)
    for i in range(nx):
        for j in range(nz): obj(me, (-w / 2 + i * tile, 0, -h / 2 + j * tile), parent=root)
    return root

def patch(text, w, h, size, rubber, letters, loc=(0, 0, 0), font='wide', edge=None):
    """A rubber patch with raised letters and a raised rim."""
    root = empty(loc); box((w, 0.09, h), rubber, (0, 0, 0), bev=0.035, parent=root); word(text, size, letters, (0, -0.055, 0), depth=0.05, bev=0.010, font=font, fit=w - 0.36, parent=root)
    x, z = w / 2 - 0.085, h / 2 - 0.085; p = [(x * sx - 0.06 * sx * (1 - math.cos(q)), z * sz) for sx, sz, q in ((1, 1, 0), (-1, 1, 0), (-1, -1, 0), (1, -1, 0))]
    P = []
    for (cx, cz, a0) in ((x - .08, z - .08, 0), (-x + .08, z - .08, 90), (-x + .08, -z + .08, 180), (x - .08, -z + .08, 270)): P += [(cx + .08 * math.cos(rad(a0 + a)), -0.045, cz + .08 * math.sin(rad(a0 + a))) for a in np.linspace(0, 90, 8)]
    obj(tube(P, 0.016, edge or letters, True, 10), parent=root); return root

def strap(text, w, h, size, body, letters, side=1, font='wide', cx=0.0):
    """A strap in the x-z plane that rolls down onto the wall. Returns set(f): f = 0 rolled up .. 1 closed, for moving()."""
    nx = 150; X = np.linspace(-w / 2, w / 2, nx); prof = [(-h / 2, 0), (-h / 2, 0.055), (-h / 2 + 0.03, 0.075), (h / 2 - 0.03, 0.075), (h / 2, 0.055), (h / 2, 0)]; m = len(prof)
    V = np.array([(x, -y, z) for x in X for z, y in prof]); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(nx - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple((nx - 1) * m + j for j in range(m))]
    s = obj(mesh(V, F, body, 'strap', 30)); o = word(text, size, letters, (cx, -0.095, 0), depth=0.045, bev=0.010, font=font); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); D.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me)
    for x in np.arange(-w / 2, w / 2, 0.07): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    bm.to_mesh(me); bm.free(); smooth(me, 30); l = obj(me); R = 0.42
    def bend(P, f):
        P = P.copy(); u = side * P[:, 0] + w / 2; e = f * (w + 0.5) - 0.25; g = np.maximum(0, u - e) / R; q = np.minimum(g, 5.2); rr = R - 0.03 * q; hgt = -P[:, 1]; past = np.maximum(0, g - 5.2) * R
        x = np.where(g > 0, e + (rr - hgt) * np.sin(q) + past * np.cos(q), u); y = np.where(g > 0, rr - (rr - hgt) * np.cos(q) + past * np.sin(q), hgt); P[:, 0] = side * (x - w / 2); P[:, 1] = -y; return P
    lv = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', lv); lv = lv.reshape(-1, 3)
    return s, l, (lambda f: bend(V, f)), (lambda f: bend(lv, f))

# ------------------------------------------------------------------ picture, frame, gold bars
def landscape():
    """An oil painting made of brush strokes: evening over hills with a small house."""
    from PIL import Image, ImageDraw
    p = ROOT / 'work/fonts/landscape.png'
    if p.exists(): return p
    w, h = 900, 1080; rnd = random.Random(3); im = Image.new('RGB', (w, h), '#5a3a20'); d = ImageDraw.Draw(im)
    hill = lambda x, k: h * (0.56 + 0.11 * k) + 46 * math.sin(x / (150 + 40 * k) + k * 2.1) + 22 * math.sin(x / 61 + k)
    def col(x, y):
        for k in (3, 2, 1, 0):
            if y > hill(x, k): b = 1 - 0.23 * k; return tuple(int(v * b * (1 - 0.25 * (y - hill(x, k)) / h)) for v in ((112, 104, 62), (96, 98, 50), (82, 84, 40), (66, 66, 32))[k])
        q = y / (h * .6); s = math.exp(-(((x - 610) / 210) ** 2 + ((y - 400) / 170) ** 2)); return tuple(int(clamp(v + s * a, 0, 255)) for v, a in zip((mix(74, 226, q), mix(86, 150, q), mix(104, 84, q)), (110, 80, 30)))
    for size, n in ((60, 2600), (30, 9000), (15, 26000)):
        for _ in range(n):
            x, y = rnd.random() * w, rnd.random() * h; c = [int(clamp(v + rnd.gauss(0, 11), 0, 255)) for v in col(x, y)]; a = (0.25 * math.sin(x / 90 + y / 140) if y < hill(x, 0) else 0.5 * math.cos(x / 150)) + rnd.gauss(0, .2); l = size * rnd.uniform(.6, 1.4)
            d.line([(x - l * math.cos(a), y - l * math.sin(a)), (x + l * math.cos(a), y + l * math.sin(a))], fill=tuple(c), width=max(2, size // 5))
    d.ellipse([570, 350, 660, 440], fill='#ffe9b0'); x, y = 270, int(hill(270, 1)) + 8; d.polygon([(x - 62, y), (x - 62, y - 62), (x + 62, y - 62), (x + 62, y)], fill='#3a2417'); d.polygon([(x - 82, y - 58), (x, y - 126), (x + 82, y - 58)], fill='#24140c'); d.rectangle([x - 18, y - 46, x + 14, y - 14], fill='#ffc65a')
    im.save(p); return p

def frame(w, h, m, parent=None):
    """A carved gold frame around a w x h opening, in the x-z plane, front towards -y."""
    prof = [(0, 0.0), (0, 0.10), (0.05, 0.14), (0.09, 0.13), (0.13, 0.17), (0.24, 0.27), (0.32, 0.30), (0.38, 0.28), (0.41, 0.22), (0.46, 0.23), (0.50, 0.18), (0.50, 0.0)]; V, F = [], []; k = len(prof)
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)): V += [(sx * (w / 2 + d), -e, sz * (h / 2 + d)) for d, e in prof]
    F = [(i * k + j, ((i + 1) % 4) * k + j, ((i + 1) % 4) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(4) for j in range(k)]; o = obj(mesh(V, F, m, 'frame', 40), parent=parent)
    b = bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=0.036), m, 'pearl', 180); leaf = bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.12), m, 'leaf', 180)
    for s in (1, -1):
        for x in np.linspace(-w / 2 - .06, w / 2 + .06, round(w / 0.082)): obj(b, (x, -0.135, s * (h / 2 + 0.07)), parent=parent)
        for z in np.linspace(-h / 2 - .06, h / 2 + .06, round(h / 0.082)): obj(b, (s * (w / 2 + 0.07), -0.135, z), parent=parent)
        for x in np.linspace(-w / 2, w / 2, round(w / 0.27)): obj(leaf, (x, -0.255, s * (h / 2 + 0.27)), (0, rad(35 * s), 0), (0.95, 0.5, 0.55), parent)
        for z in np.linspace(-h / 2, h / 2, round(h / 0.27)): obj(leaf, (s * (w / 2 + 0.27), -0.255, z), (0, rad(90 + 35 * s), 0), (0.95, 0.5, 0.55), parent)
        for q in (1, -1):
            for a, r, sc in ((0, .0, 1.5), (45, .15, 1.2), (-45, .15, 1.2), (90, .17, 1.0), (-90, .17, 1.0)): obj(leaf, (s * (w / 2 + 0.27) + r * math.cos(rad(a + 45)) * s, -0.29, q * (h / 2 + 0.27) + r * math.sin(rad(a + 45)) * q), (0, rad(a * s * q), 0), (sc, 0.5, sc * .7), parent)
    return o

def bar(m, L=1.0):
    """A cast gold bar with sloping sides and a stamped top."""
    a, b, h = L / 2, L * 0.26, L * 0.20; v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a * .88, -b * .74, h), (a * .88, -b * .74, h), (a * .88, b * .74, h), (-a * .88, b * .74, h)]
    def f(bm):
        q = [bm.verts.new(p) for p in v]; [bm.faces.new([q[i] for i in g]) for g in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.025 * L, segments=4, affect='EDGES', profile=0.5)
    return bm_mesh(f, m, 'bar', 40)

# ------------------------------------------------------------------ stones, plate, medal
def stone(m, r=0.05):
    """A cut stone, table up (+z)."""
    n = 8; V = [(r * .55 * math.cos(2 * math.pi * (i + .5) / n), r * .55 * math.sin(2 * math.pi * (i + .5) / n), r * .42) for i in range(n)] + [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0.12 * r) for i in range(n)] + [(0, 0, -r * .5)]
    F = [tuple(range(n))] + [(n + i, n + (i + 1) % n, i) for i in range(n)] + [(i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [(n + (i + 1) % n, n + i, 2 * n) for i in range(n)]; me = D.meshes.new('stone'); me.from_pydata(V, [], F); me.materials.append(m); return me

def ice(): return mat('ice', (0.95, 0.97, 1.0), 0.88, 0.04, coat=1.0, emit=(0.85, 0.92, 1.0), power=0.025)

def stones_on(path, r, m, parent, y, seed=1):
    """Sets stones along a closed line in the x-z plane, facing -y, each slightly tilted so that they glitter one by one."""
    P = np.array(list(path) + [path[0]], float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = round(s[-1] / (2.0 * r)); me = stone(m, r * 0.97); rnd = random.Random(seed)
    for d in np.arange(n) * s[-1] / n: obj(me, (np.interp(d, s, P[:, 0]), y, np.interp(d, s, P[:, 1])), (rad(90) + rnd.gauss(0, .07), rnd.gauss(0, .07), 0.39), parent=parent)

def ring_pts(r, n=120): return [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
def round_rect(w, h, r, n=10): return [(sx * (w / 2 - r) + r * math.cos(rad(a0 + a)), sz * (h / 2 - r) + r * math.sin(rad(a0 + a))) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.linspace(0, 90, n)]

def crown(m, ice_, parent=None, y=0.0, s=1.0):
    """A solid crown with a jewelled band, facing -y."""
    root = empty((0, y, 0), parent); root.scale = (s,) * 3; tips = [(-1.0, 0.50), (-0.52, 0.72), (0.0, 0.95), (0.52, 0.72), (1.0, 0.50)]; low = [(-0.74, -0.02), (-0.27, 0.05), (0.27, 0.05), (0.74, -0.02)]
    P = [(-0.72, -0.52)] + [p for k in range(5) for p in ([tips[k]] + ([low[k]] if k < 4 else []))] + [(0.72, -0.52)]; o = outline(P, 0.22, m, 0.045, 5); o.parent = root
    b = outline(round_rect(1.56, 0.34, 0.08), 0.20, m, 0.04, 4); b.parent = root; b.location = (0, -0.09, -0.60)
    for (x, z), r in zip(tips, (.10, .11, .13, .11, .10)): ball(r, m, (x, -0.02, z + 0.05), 40, root)
    me = stone(ice_, 0.085)
    for x in np.linspace(-0.62, 0.62, 8): obj(me, (x, -0.235, -0.60), (rad(90), 0, 0.39), parent=root)
    return root

# ------------------------------------------------------------------ toothbrush, foam
def toothbrush(body, grip, text, letters):
    """Lies along x with the bristles down (-z), head at the left."""
    root = empty(); xs = np.linspace(0, 6.2, 90); hw = np.interp(xs, [0, .15, .9, 1.25, 1.7, 2.3, 5.9, 6.2], [.10, .24, .25, .17, .10, .24, .22, .10]); hz = np.interp(xs, [0, .15, 1, 1.5, 2.3, 5.9, 6.2], [.05, .085, .09, .085, .17, .16, .07]); zc = 0.52 * (np.sqrt((xs - 1.55) ** 2 + 0.12) + xs - 1.55) / 2 - 0.02; n = 28
    def body_(k0, k1, sc, m):
        idx = range(k0, k1); V, F = [], []
        for i in idx: a = np.linspace(0, 2 * np.pi, n, endpoint=False); f = lambda v: np.sign(v) * np.abs(v) ** 0.75; V += [(xs[i], hw[i] * sc * f(math.cos(q)), zc[i] + hz[i] * sc * f(math.sin(q))) for q in a]
        N = len(idx); F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(N - 1) for j in range(n)] + [tuple(range(n)), tuple((N - 1) * n + j for j in range(n))[::-1]]; obj(mesh(V, F, m, 'brush', 50), parent=root)
    body_(0, 90, 1.0, body); body_(36, 86, 1.035, grip)
    rnd = random.Random(5); w = mat('br', (0.80, 0.86, 0.90), 0, 0.35, sub=0.2); g = mat('br2', (0.75, 0.45, 0.10), 0, 0.35, sub=0.2)
    for i in range(9):
        for j in range(4):
            x, y = 0.18 + i * 0.09, (j - 1.5) * 0.105
            for k in range(16): a, r = rnd.random() * 6.28, 0.036 * math.sqrt(rnd.random()); L = 0.42 + rnd.uniform(-.015, .015) + (0.05 if i in (0, 8) else 0); px, py = x + r * math.cos(a), y + r * math.sin(a); obj(tube([(px, py, zc[4]), (px + rnd.gauss(0, .006), py + rnd.gauss(0, .006), zc[4] - L)], 0.0075, g if i in (3, 4, 5) else w, n=5), parent=root)
    o = word(text, 0.40, letters, (4.05, -0.262, 0.52 * 2.5 - 0.02), (90, 0, 0), 0.02, 0.004, fit=3.5, parent=root); o.rotation_euler = (Matrix.Rotation(-math.atan(0.52), 3, 'Y') @ Matrix.Rotation(rad(90), 3, 'X')).to_euler(); return root

def foam(m, spots, seed=1):
    """Creamy foam: heaps melted into one soft body, with small bubbles on it. spots are (x, y, z, radius, count)."""
    rnd = random.Random(seed); bub = bm_mesh(lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1), m, 'bubble', 180)
    def heap(bm):
        for x, y, z, R, n in spots:
            for i in range(n):
                a, q = rnd.random() * 6.28, rnd.random() ** .5 * R; h = math.sqrt(max(0, R * R - q * q)) * 0.55 * rnd.random(); r = R * rnd.uniform(.16, .34); g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
                bmesh.ops.transform(bm, matrix=Matrix.Translation((x + q * math.cos(a), y + q * math.sin(a), z + h + r * .3)), verts=g['verts'])
    o = obj(bm_mesh(heap, m, 'foam')); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = 0.013; r.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.iterations = 5; q.factor = 0.5
    dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); D.objects.remove(o); smooth(me, 180); me.materials.clear(); me.materials.append(m); o = obj(me); n = len(me.vertices)
    for i in rnd.sample(range(n), min(n, 700)):
        v = me.vertices[i]
        if v.co.z > 0.02 and v.normal.z > -.2: obj(bub, v.co, scale=0.006 + 0.022 * rnd.random() ** 3)
    return o

# ------------------------------------------------------------------ breaking glass
def shards(m, w, h, th, hits, n=230, seed=3, gap=0.006):
    """Cuts a pane (x-z plane) into pieces that are smaller near the hits. Returns [(object, centre, distance to the nearest hit)]."""
    from scipy.spatial import Voronoi
    rnd = random.Random(seed); P = []
    for hx, hz in hits:
        for k in range(n // (2 * len(hits))): a, r = rnd.random() * 6.28, 0.06 + 1.5 * rnd.random() ** 2.0; P.append((hx + r * math.cos(a), hz + r * math.sin(a)))
    P += [(rnd.uniform(-w / 2, w / 2), rnd.uniform(-h / 2, h / 2)) for _ in range(n // 2)]; P = np.array([p for p in P if abs(p[0]) < w / 2 - .01 and abs(p[1]) < h / 2 - .01])
    A = np.concatenate([P] + [np.stack([sx * P[:, 0] + ox, sz * P[:, 1] + oz], 1) for sx, sz, ox, oz in ((-1, 1, w, 0), (-1, 1, -w, 0), (1, -1, 0, h), (1, -1, 0, -h))]); vo = Voronoi(A); L = []
    for i in range(len(P)):
        poly = vo.vertices[vo.regions[vo.point_region[i]]]; c = poly.mean(0); poly = sorted(map(tuple, poly), key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0])); q = []
        for p in poly: v = np.array(p) - c; l = np.linalg.norm(v); q.append(v * max(0.3, 1 - gap / max(l, 1e-6)))
        k = len(q); V = [(x, -th / 2, z) for x, z in q] + [(x, th / 2, z) for x, z in q]; F = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(j + k, (j + 1) % k + k, (j + 1) % k, j) for j in range(k)]
        me = D.meshes.new('shard'); me.from_pydata(V, [], F); me.materials.append(m); L.append((obj(me, (c[0], 0, c[1])), c, min(math.hypot(c[0] - hx, c[1] - hz) for hx, hz in hits)))
    return L

def speaker(R=2.6):
    """A big bass speaker facing -y. Returns the part that moves."""
    root = empty(); back = empty(); cone = mat('cone', (0.014, 0.014, 0.015), 0, 0.5, bump=0.25, bump_scale=60); rb = mat('surround', (0.010, 0.010, 0.011), 0, 0.30, coat=0.25)
    f = lambda pr, m, p, a=180: obj(lathe(pr, m, 160, angle=a), rot=(rad(90), 0, 0), parent=p)
    f([(R * .90, 0.02), (R * .90, .10), (R * .93, .16), (R * 1.06, .16), (R * 1.09, .12), (R * 1.09, -.2)], M['dark'], back, 30); f([(R * .93, .165), (R * .945, .18), (R * .96, .165)], M['gold'], back)
    f([(R * .72 + R * .18 * k, 0.02 + 0.17 * math.sin(math.pi * k)) for k in np.linspace(0, 1, 24)], rb, root); f([(R * .28, -0.62), (R * .5, -0.36), (R * .73, 0.02)], cone, root); f([(0.0, -.30), (R * .12, -.325), (R * .22, -.43), (R * .29, -0.62)], M['black'], root)
    for i in range(8): a = i * math.pi / 4 + .39; cyl(0.085, 0.06, M['steel'], (R * 1.0 * math.cos(a), -0.18, R * 1.0 * math.sin(a)), (rad(90), 0, 0), n=6, bev=0.012, parent=back)
    return root, back
