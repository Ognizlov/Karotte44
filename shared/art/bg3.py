# Baukasten für 3D-Hintergründe: Kamera, Gelände, Bäume, Gras, Dunst, Sonne, flache Teilchen (Blätter, Konfetti)
from run import *
from bgk import *
def view(loc, tgt, fov=50, roll=0):   # fov senkrecht in Grad
    c = kit.CAM; c.data.lens = 18 / math.tan(math.radians(fov / 2)); c.data.clip_end = 5000; c.location = loc; q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y'); c.rotation_euler = q.to_euler(); c['f'] = 1 / math.tan(math.radians(fov / 2)); bpy.context.view_layer.update(); return c
def proj(P):   # Weltpunkte → Bildkoordinaten (X, Y, Tiefe)
    c = kit.CAM; m = np.array(c.matrix_world.inverted()); P = np.atleast_2d(np.asarray(P, float)); q = P @ m[:3, :3].T + m[:3, 3]; z = -q[:, 2]; f = c.data.lens / 18; return q[:, 0] / z * f, q[:, 1] / z * f, z
def sun(d, e=3, col='#fff0d8', ang=1.5):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = e; l.color = hexc(col)[:3]; l.angle = math.radians(ang); o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler(); return o
def meshq(V, F, cols=None, m=None, sm=True, name='mq'):   # schnelles Netz aus Feldern (Vierecke oder Dreiecke)
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), k, np.int32))
    if cols is not None: a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[cols, np.ones(len(V))].astype(np.float32).ravel())
    me.update(); me.polygons.foreach_set('use_smooth', [sm] * len(F)); 
    if m is not None: me.materials.append(M(m))
    return me
def obj(me, loc=(0, 0, 0), rot=(0, 0, 0), sc=1): o = link(bpy.data.objects.new(me.name, me)); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = sc if hasattr(sc, '__len__') else (sc,) * 3; return o
def gridf(nx, ny): i = np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]; i = i.ravel(); return np.stack([i, i + 1, i + nx + 1, i + nx], 1)
def terrain(hf, y0=1, y1=60, w=1.3, nx=420, ny=420, colf=None, m=None, cx=0, pw=1.0):   # Sichtkegel-Gitter: y von y0 bis y1 (gestuft), Breite wächst mit y
    y = y0 * (y1 / y0) ** (np.linspace(0, 1, ny) ** pw); u = np.linspace(-1, 1, nx); Yg, U = np.meshgrid(y, u, indexing='ij'); Xg = cx + U * w * Yg; Z = hf(Xg, Yg); V = np.stack([Xg, Yg, Z], -1); n = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    c = colf(Xg, Yg, Z, np.abs(n[..., 2])) if colf else np.full(V.shape, .5); return obj(meshq(V.reshape(-1, 3), gridf(nx, ny), np.broadcast_to(c, V.shape).reshape(-1, 3), m or mat('matte', '@col', r=.9)))
def nz(x, y, f=1, oct=5, seed=1, ridge=False, z=.5): return fx.fbm(np.asarray(x) * f + 64, np.asarray(y) * f + 64, 0 * np.asarray(x) + z, (128, 128, 128), oct, seed, ridge)
def mixf(a, b, w): a = H(a) if isinstance(a, str) else a; b = H(b) if isinstance(b, str) else b; return a + (b - a) * w[..., None]
def pinemesh(seed=1, snow=0, col=('#0f3a2a', '#1f5a3a'), n=17, br=13, tr='#2a1a12', w=.34):   # Nadelbaum Höhe 1
    q = np.random.default_rng(seed); V = []; F = []; Cc = []
    def add(v, f, c): b = len(V); V.extend(v); F.extend([[b + i for i in t] for t in f]); Cc.extend(c)
    k = 7; add([(r * math.cos(tau * i / k), r * math.sin(tau * i / k), z) for r, z in ((.026, 0), (.004, .95)) for i in range(k)], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], [H(tr)] * (2 * k))
    for j in range(n):
        u = j / (n - 1); z0 = .1 + .86 * u ** .95; R = w * (1 - u) ** .85 * q.uniform(.88, 1.1) + .015
        for i in range(br if u < .7 else 8):
            a = tau * (i + q.uniform(-.3, .3)) / (br if u < .7 else 8) + j * 1.7; L = R * q.uniform(.78, 1.12); wd = L * .3 + .008; dr = L * q.uniform(.38, .6); ca, sa = math.cos(a), math.sin(a); pts = []; cc = []; S_ = 5
            for s in range(S_ + 1):
                e = s / S_; r = L * e; z = z0 + .02 - dr * e ** 1.4 + .012 * (1 - e); ww = wd * (1 - e) ** .7 * (1 if s % 2 else .62) + .002
                for g in (-1, 0, 1): pts.append((r * ca - g * ww * sa, r * sa + g * ww * ca, z + (.014 * (1 - e) + .012 if g == 0 else -.012))); b = q.uniform(.75, 1.25); c = np.array(mixc(col[0], col[1], .25 + .75 * e)[:3]) * b; cc.append(c if not snow else c + (H('#f2f7ff') - c) * min(1, snow * (1.0 if g == 0 else .72) * q.uniform(.6, 1.2)))
            add(pts, [(s * 3 + g, s * 3 + g + 1, s * 3 + g + 4, s * 3 + g + 3) for s in range(S_) for g in (0, 1)], cc)
    return meshq(V, F, np.array(Cc), mat('matte', '@col', r=.85), sm=False, name='pine')
def leaftree(seed=1, cols=('#2f7a2a', '#7ac03a'), leaves=9000, ls=.03, bark='#3a261c', depth=5, spread=.55, h=1.0, lean=0, r0=.045, m=None, quad=True, up=.25, bm='matte'):   # Laubbaum Höhe ~2: Äste und Blätter
    q = np.random.default_rng(seed); tips = []; tb = []
    def grow(p, d, L, r, k):
        pts = [p]; dd = d
        for i in range(4): dd = dd + q.normal(0, .13, 3) + np.array((0, 0, up * .15)); dd = dd / np.linalg.norm(dd); pts.append(pts[-1] + dd * L / 4)
        tb.append((pts, np.linspace(r, r * .68, 5)))
        if k <= 2: tips.extend([(pts[i], L, k) for i in range(1, 5)])
        if k == 0: return
        for i in range(3 if k > 2 else q.integers(2, 4)): e = q.normal(0, 1, 3); e = e / np.linalg.norm(e); nd = dd * (1 - spread * .6) + e * spread + np.array((0, 0, up * .4)); grow(pts[-1 if i < 2 else 3], nd / np.linalg.norm(nd), L * q.uniform(.68, .84), r * .64, k - 1)
    grow(np.zeros(3), np.array((lean, 0, 1.)), .62 * h, r0, depth); cu = bpy.data.curves.new('br', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 2; cu.resolution_u = 3
    for P, R in tb:
        s = cu.splines.new('POLY'); s.points.add(len(P) - 1)
        for p, c, r in zip(s.points, P, R): p.co = (*c, 1); p.radius = r
    cu.materials.append(mat(bm, bark, r=.9, bump=.5, bscale=20)); a = link(bpy.data.objects.new('br', cu)); T = np.array([t[0] for t in tips]); n = leaves; i = q.integers(0, len(T), n); P = T[i] + q.normal(0, .055 * h, (n, 3)); X_ = q.normal(0, 1, (n, 3)); X_ /= np.linalg.norm(X_, axis=1)[:, None]; Y_ = np.cross(X_, q.normal(0, 1, (n, 3))); Y_ /= np.linalg.norm(Y_, axis=1)[:, None]; s = (ls * q.uniform(.6, 1.3, n))[:, None]
    N_ = np.cross(X_, Y_); V = np.stack([P - X_ * s, P - Y_ * s * .55 + N_ * s * .15, P + X_ * s, P + Y_ * s * .55 + N_ * s * .15], 1).reshape(-1, 3); hh = (P[:, 2] - P[:, 2].min()) / np.ptp(P[:, 2]); w = np.clip(.15 + .7 * hh + q.normal(0, .22, n), 0, 1); C_ = pal(cols, q.integers(0, len(cols), n)) if len(cols) > 2 else mixf(cols[0], cols[1], w); C_ = C_ * q.uniform(.8, 1.15, n)[:, None]; b = obj(meshq(V, np.arange(4 * n).reshape(-1, 4), np.repeat(C_, 4, 0), m or mat('matte', '@col', r=.6, sss=.25), name='leaves')); b.parent = a; return a, b, T
def hairs(P, D, L, w, cols, K=4, bend=(0, 0, 0), m=None, wob=0, seed=1):   # Gras: Wurzelpunkte, Richtung, Länge
    n = len(P); q = np.random.default_rng(seed); s = np.linspace(0, 1, K); D = D / np.linalg.norm(D, axis=1)[:, None]; b = np.asarray(bend, float) if np.ndim(bend) == 1 else bend; pts = P[:, None] + D[:, None] * (L[:, None] * s)[..., None] + (b if np.ndim(b) == 2 else np.tile(b, (n, 1)))[:, None] * (L[:, None] * s ** 2)[..., None]
    h = bpy.data.hair_curves.new('g'); h.add_curves([K] * n); h.attributes['position'].data.foreach_set('vector', pts.astype(np.float32).ravel()); R = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); w = np.broadcast_to(w, (n,)); R.data.foreach_set('value', (w[:, None] * np.linspace(1, .12, K)[None]).astype(np.float32).ravel())
    a = h.attributes.new('col', 'FLOAT_COLOR', 'CURVE'); a.data.foreach_set('color', np.c_[cols, np.ones(n)].astype(np.float32).ravel()); h.materials.append(m or mat('matte', '@col', r=.6, sss=.1)); return link(bpy.data.objects.new('g', h))
def haze(col, k=.02, d0=0, hk=0, h0=0, mx=1.0, col2=None, y=None):   # Dunst: jedes Material nach Kameraabstand (und Höhe) in die Himmelsfarbe ziehen
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('hz'): continue
        nt = m.node_tree; o = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not o or not o.inputs[0].links: continue
        src = o.inputs[0].links[0].from_socket; N = nt.nodes; L = nt.links; cd = N.new('ShaderNodeCameraData'); lp = N.new('ShaderNodeLightPath'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = hexc(col); mx_ = N.new('ShaderNodeMixShader')
        def mt(op, a, b=None):
            n = N.new('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b)):
                if v is None: continue
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L.new(v, n.inputs[i])
            return n.outputs[0]
        d = mt('MAXIMUM', mt('SUBTRACT', cd.outputs['View Distance'], d0), 0); f = mt('MULTIPLY', d, -k)
        if hk: g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0]); f = mt('MULTIPLY', f, mt('EXPONENT', mt('MULTIPLY', mt('MAXIMUM', mt('SUBTRACT', s.outputs[2], h0), 0), -hk)))
        f = mt('MULTIPLY', mt('SUBTRACT', 1, mt('EXPONENT', f)), mx); f = mt('MULTIPLY', f, lp.outputs['Is Camera Ray']); L.new(f, mx_.inputs[0]); L.new(src, mx_.inputs[1]); L.new(e.outputs[0], mx_.inputs[2]); L.new(mx_.outputs[0], o.inputs[0]); m['hz'] = 1
def dyn(*o):   # bewegte Teile: werden pro Bild gerendert, der Rest nur einmal
    for x in o:
        x['dyn'] = 1
        for c in x.children: dyn(c)
    return o[0]
SK = {}   # flache Teilchen: Form 0 Blütenblatt, 1 Rechteck, 2 Kreis, 3 Herz, 4 Blatt, 5 Ring
@nb.njit(fastmath=True, cache=True)
def _flat(im, al, xs, ys, ax, cs, sh, sf, op, x0, y0, d):
    h, w = al.shape
    for i in range(len(xs)):
        ux, uy, vx, vy = ax[i]; det = ux * vy - uy * vx
        if abs(det) < 1e-9: continue
        r = math.sqrt(max(ux * ux + uy * uy, vx * vx + vy * vy)) * (1.45 + sf[i]) + d * 2; cx, cy, q = (xs[i] - x0) / d, (y0 - ys[i]) / d, r / d + 1; sc = math.sqrt(abs(det)); aa = min(.6, d / sc * 1.1) + sf[i]
        for y in range(max(0, int(cy - q)), min(h, int(cy + q) + 1)):
            for x in range(max(0, int(cx - q)), min(w, int(cx + q) + 1)):
                px, py = x0 + x * d - xs[i], y0 - y * d - ys[i]; a = (px * vy - py * vx) / det; b = (-px * uy + py * ux) / det; s = sh[i]
                if s == 0: r_ = math.hypot(a / (.62 + .3 * b - .25 * b * b), b); e = 1 - r_; e = min(e, .0 + (math.hypot(a * 1.6, b - 1.12) - .3) * 1.2) if b > .5 else e; lum = .78 + .22 * b + .16 * abs(a)
                elif s == 1: e = 1 - max(abs(a), abs(b)); lum = 1.
                elif s == 2: e = 1 - math.hypot(a, b); lum = 1.
                elif s == 3:
                    a2 = abs(a) * 1.12; b2 = b * 1.05 + .25; b3 = b2 - .72 * math.sqrt(a2) * .75; e = (1 - math.hypot(a2, b3)) * .9; lum = .8 + .3 * b
                elif s == 4: e = (1 - b * b) * .5 - abs(a); lum = .85 + .3 * (abs(a) < .03) + .15 * (a > 0)
                else: rr = math.hypot(a, b); e = .12 - abs(rr - .85); lum = 1.
                m = (e + aa * .5) / aa; m = 0. if m < 0 else 1. if m > 1 else m
                if m <= 0: continue
                m = m * m * (3 - 2 * m) * op[i]
                for c in range(3): im[y, x, c] += (cs[i, c] * lum - im[y, x, c]) * m
                al[y, x] = max(al[y, x], m)
def flat(im, X, Y, xs, ys, size, ang, tilt, cs, shape=0, soft=0, op=1, asp=1.0, spec=0, L=(-.4, .5, .75), al=None, o=None):
    """Drehende Papier-/Blattteilchen: ang = Drehung im Bild, tilt = Kippung (rad), beides Felder."""
    n = len(xs); f = lambda v, t=float: np.ascontiguousarray(np.broadcast_to(np.asarray(v, t), (n,))); size, ang, tilt = f(size), f(ang), f(tilt); ct = np.cos(tilt); ct = np.where(np.abs(ct) < .06, .06 * np.where(ct < 0, -1, 1), ct); c, s = np.cos(ang), np.sin(ang); ax = np.stack([c * size * asp, s * size * asp, -s * size * ct, c * size * ct], 1)
    nx, ny, nz_ = -s * np.sin(tilt), c * np.sin(tilt), np.cos(tilt); sg = np.where(nz_ < 0, -1, 1); lam = np.clip((nx * L[0] + ny * L[1] + nz_ * L[2]) * sg, 0, 1); cs = np.broadcast_to(np.asarray(cs, float), (n, 3)) * (.45 + .75 * lam)[:, None]
    if spec: cs = cs + (spec * lam ** 18)[:, None]
    al = np.ascontiguousarray(o['a'][..., 0]).copy() if o is not None else np.zeros(X.shape) if al is None else al; im = np.ascontiguousarray(im); _flat(im, al, np.ascontiguousarray(xs, float), np.ascontiguousarray(ys, float), ax, np.ascontiguousarray(cs), f(shape, np.int64), f(soft), f(op), X[0, 0], Y[0, 0], X[0, 1] - X[0, 0])
    if o is not None: o['c'] = im; o['a'] = al[..., None]
    return im
def fall(n, seed, t, ypad=.15, sp=(1, 2), xr=(-1.95, 1.95), wob=.12, wf=(1, 3)):   # nahtlos fallende Punkte: x, y(1→-1), Zufall
    q = np.random.default_rng(seed); u = (q.random(n) + t * q.integers(sp[0], sp[1] + 1, n)) % 1; ph = q.random(n); f = q.integers(wf[0], wf[1] + 1, n); return q.uniform(*xr, n) + wob * np.sin(tau * (u * f + ph)), 1 + ypad - u * (2 + 2 * ypad), u, q
def ovl(o, col, a):   # Farbschicht vor die 3D-Ebene
    a = a[..., None] if a.ndim == 2 else a; o['c'] = o['c'] * (1 - a) + col * a; o['b'] = o['b'] * (1 - a); return o
def shafts(X, Y, t, sx, sy, seed=1, n=14, ln=2.2, sp=1, sharp=1.0):   # Lichtbahnen von einem Punkt
    a = np.arctan2(X - sx, sy - Y) / tau; r = np.hypot(X - sx, Y - sy); N = round(n), round(n * 2.7)
    if abs(sy) < 1: v = fx.pn((a * N[0]) % N[0], 0 * a + .5, t * sp + 0 * a, (N[0], 64, max(1, sp)), seed) + .5 * fx.pn((a * N[1]) % N[1], 0 * a + 1.5, t * sp + 0 * a, (N[1], 64, max(1, sp)), seed + 1)   # Quelle im Bild: rundum nahtlos
    else: v = fx.pn(a * n + 20, 0 * a + .5, t * sp + 0 * a, (64, 64, max(1, sp)), seed) + .5 * fx.pn(a * n * 2.7 + 9, 0 * a + 1.5, t * sp + 0 * a, (64, 64, max(1, sp)), seed + 1)
    return smooth(.0, .6 / sharp, v + .12) * np.exp(-r / ln)
