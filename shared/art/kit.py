# Baukasten für die Shop-Grafik: SDF-Körper, Fell, Augen, Materialien, Licht, Nachbearbeitung (Blender/Cycles als Python-Modul)
import bpy, math, os, sys, time, random, warnings
import numpy as np
from mathutils import Vector, Matrix, Euler
warnings.filterwarnings('ignore')
from skimage.measure import marching_cubes
pi = math.pi; tau = 2 * pi
sin = lambda t: math.sin(tau * t); cos = lambda t: math.cos(tau * t)
TMP = os.environ.get('ART_TMP', '/tmp/claude-0/s/420533301834/scratchpad/bl/tmp'); os.makedirs(TMP, exist_ok=True)

def hexc(h, a=1.0):
    if not isinstance(h, str): return tuple(h) if len(h) == 4 else (*h, a)
    h = {'black': '000000', 'white': 'ffffff'}.get(h, h.lstrip('#')); h = ''.join(x * 2 for x in h) if len(h) == 3 else h; c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], a)
def mixc(a, b, t): a, b = hexc(a), hexc(b); return tuple(x + (y - x) * t for x, y in zip(a, b))
def smooth(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def pulse(t, at, w):   # weicher Buckel um at (Schleife)
    d = abs((t - at + .5) % 1 - .5); return 0 if d > w else .5 + .5 * math.cos(pi * d / w)

# ---------- Szene ----------
ANIM = []; SC = None; THREADS = 0
def A(fn): ANIM.append(fn); return fn
def reset(res=256, samples=40, ortho=False, ext=1.0, dist=7.0, cam=(0, 0), transparent=True):
    global SC
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable('cycles')
    ANIM.clear(); MATS.clear(); SC = s = bpy.context.scene
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True
    c.max_bounces = 7; c.transparent_max_bounces = 10; c.transmission_bounces = 8; c.caustics_reflective = False; c.caustics_refractive = False
    c.diffuse_bounces = 2
    if THREADS: s.render.threads_mode = 'FIXED'; s.render.threads = THREADS
    c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.sample_clamp_indirect = 6
    s.render.resolution_x = s.render.resolution_y = res; s.render.film_transparent = transparent
    s.render.use_persistent_data = not os.environ.get('NOPERSIST'); s.view_settings.view_transform = 'Raw' if 'Raw' in [v.identifier for v in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.image_settings.color_mode = 'RGBA'
    cd = bpy.data.cameras.new('c'); co = link(bpy.data.objects.new('c', cd)); s.camera = co
    ax, az = math.radians(cam[0]), math.radians(cam[1])
    co.location = (dist * math.sin(ax) * math.cos(az), -dist * math.cos(ax) * math.cos(az), dist * math.sin(az))
    co.rotation_euler = (pi / 2 - az, 0, ax)
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = 2 * ext
    else: cd.sensor_width = 36; cd.lens = 18 * dist / ext
    return co
def link(o): bpy.context.scene.collection.objects.link(o); return o
def world(top='#dfe8ff', mid='#6a6f8a', bot='#1a1626', k=.55):
    w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; n = w.node_tree.nodes; L = w.node_tree.links; bg = n['Background']
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); mp = n.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -1; r = n.new('ShaderNodeValToRGB')
    L.new(tc.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs[2], mp.inputs[0]); L.new(mp.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0])
    e = r.color_ramp.elements; e[0].color = hexc(bot); e[1].color = hexc(top); m = e.new(.5); m.color = hexc(mid); bg.inputs[1].default_value = k
def area(loc, target=(0, 0, 0), e=100, size=2, col='#ffffff', sy=None):
    d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.size = size; d.color = hexc(col)[:3]
    if sy: d.shape = 'RECTANGLE'; d.size_y = sy
    o = link(bpy.data.objects.new('l', d)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def lamp(loc, e=20, r=.1, col='#ffffff'):
    d = bpy.data.lights.new('p', 'POINT'); d.energy = e; d.shadow_soft_size = r; d.color = hexc(col)[:3]; o = link(bpy.data.objects.new('p', d)); o.location = loc; return o
def studio(rim='#7ab8ff', rim2='#ff8ad0', key=1.0, warm='#fff2e0', fill=.55, rimk=1.0):
    world(k=fill)
    area((-2.6, -4, 4), e=230 * key, size=2.4, col=warm); area((3.2, -4.5, .2), e=90 * key, size=3, col='#e6ebff'); area((0, -4.5, -3), e=70 * key, size=3, col='#fff4ea')
    area((-3.6, 2.4, 1.6), e=210 * rimk, size=1.6, sy=3.5, col=rim); area((3.6, 2.2, 1.8), e=210 * rimk, size=1.6, sy=3.5, col=rim2)

# ---------- Material ----------
MATS = {}
def mat(kind='vinyl', col='#ffffff', **k):
    key = (kind, str(col), str(sorted(k.items(), key=str)))
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    P = dict(vinyl=dict(r=.32, coat=.35, sss=.08), matte=dict(r=.75), skin=dict(r=.45, sss=.35, coat=.15), gloss=dict(r=.12, coat=1), rubber=dict(r=.55, coat=.1),
             metal=dict(r=.22, met=1), chrome=dict(r=.06, met=1), gold=dict(r=.2, met=1), glass=dict(r=.03, tr=1, ior=1.45), jelly=dict(r=.12, tr=.75, sss=.5, coat=.6, ior=1.33),
             cloth=dict(r=.9, sheen=.6), glow=dict(r=.5, em=6), ice=dict(r=.15, tr=.85, ior=1.31, coat=.4), pearl=dict(r=.2, coat=1, film=420), holo=dict(r=.12, met=1, film=520), wax=dict(r=.4, sss=.6)).get(kind, {}).copy()
    P.update({q: v for q, v in k.items() if q in ('r', 'coat', 'sss', 'met', 'tr', 'ior', 'sheen', 'em', 'film', 'alpha', 'aniso', 'bump', 'bscale', 'noise', 'nscale')})
    c = hexc(col) if not (isinstance(col, str) and col.startswith('@')) else None
    if c: I['Base Color'].default_value = c
    else:
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = col[1:]; nt.links.new(at.outputs['Color'], I['Base Color'])
        if P.get('em') : nt.links.new(at.outputs['Color'], I['Emission Color'])
    I['Roughness'].default_value = P.get('r', .5); I['Metallic'].default_value = P.get('met', 0); I['Coat Weight'].default_value = P.get('coat', 0); I['Coat Roughness'].default_value = .06
    I['Subsurface Weight'].default_value = P.get('sss', 0); b.subsurface_method = 'BURLEY'; I['Subsurface Scale'].default_value = .12; I['Subsurface Radius'].default_value = (1, .45, .3)
    I['Transmission Weight'].default_value = P.get('tr', 0); I['IOR'].default_value = P.get('ior', 1.45); I['Sheen Weight'].default_value = P.get('sheen', 0)
    if P.get('film'): I['Thin Film Thickness'].default_value = P['film']; I['Thin Film IOR'].default_value = 1.6
    if P.get('em'):
        if c: I['Emission Color'].default_value = hexc(k.get('ecol', col))
        I['Emission Strength'].default_value = P['em']
    if 'alpha' in P: I['Alpha'].default_value = P['alpha']
    if P.get('noise'):   # Farbflecken: zweite Farbe über Rauschen
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = P.get('nscale', 4); t.inputs['Detail'].default_value = 6
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .4; r.color_ramp.elements[1].position = .62; r.color_ramp.elements[0].color = c; r.color_ramp.elements[1].color = hexc(P['noise'])
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], I['Base Color'])
    if P.get('bump'):
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = P.get('bscale', 8); t.inputs['Detail'].default_value = 5; bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = P['bump']; bu.inputs['Distance'].default_value = .05
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], I['Normal'])
    m['b'] = 1; MATS[key] = m; return m
M = lambda x, d='vinyl': x if not isinstance(x, (str, tuple)) else mat(d, x)
def emset(m, v): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = v

# ---------- Grundformen ----------
def addo(name, me, m=None, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), smooth_=True):
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = sc if hasattr(sc, '__len__') else (sc,) * 3
    if m is not None: me.materials.append(M(m))
    if smooth_ and hasattr(me, 'polygons') and len(me.polygons): me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def pymesh(v, f, name='m'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.update(); return me
def bm_mesh(fn):
    import bmesh; bm = bmesh.new(); fn(bmesh, bm); me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); return me
def ball(loc, r=.1, m='#fff', rot=(0, 0, 0), seg=40): return addo('ball', bm_mesh(lambda B, b: B.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2, radius=1)), m, loc, rot, r)
def bevel(o, w=.03, s=3):
    b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = s; b.limit_method = 'ANGLE'; b.angle_limit = .6; b.harden_normals = False
    n = o.modifiers.new('n', 'WEIGHTED_NORMAL'); return o
def box(loc, half, m='#fff', rot=(0, 0, 0), bev=.04):
    o = addo('box', bm_mesh(lambda B, b: B.ops.create_cube(b, size=2)), m, loc, rot); o.data.transform(Matrix.Diagonal((*half, 1))); return bevel(o, bev) if bev else o
def cyl(loc, r, h, m='#fff', rot=(0, 0, 0), r2=None, bev=.03, seg=48):
    o = addo('cyl', bm_mesh(lambda B, b: B.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)), m, loc, rot); return bevel(o, bev) if bev else o
def cone(loc, r, h, m='#fff', rot=(0, 0, 0), bev=.02, seg=40): return cyl(loc, r, h, m, rot, r2=.002, bev=bev, seg=seg)
def torus(loc, R, r, m='#fff', rot=(90, 0, 0), a=96, b=24, sc=1):
    v = []; f = []
    for i in range(a):
        for j in range(b):
            u, w = tau * i / a, tau * j / b; v.append(((R + r * math.cos(w)) * math.cos(u), (R + r * math.cos(w)) * math.sin(u), r * math.sin(w))); f.append((i * b + j, ((i + 1) % a) * b + j, ((i + 1) % a) * b + (j + 1) % b, i * b + (j + 1) % b))
    return addo('tor', pymesh(v, f), m, loc, rot, sc)
def tube(pts, r=.03, m='#fff', cyc=False, smooth_=True, res=8, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Schlauch durch Punkte; r Zahl oder Liste."""
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 6; c.resolution_u = res; c.use_fill_caps = True
    s = c.splines.new('NURBS' if smooth_ else 'POLY'); s.points.add(len(pts) - 1); rr = r if hasattr(r, '__len__') else [r] * len(pts)
    for p, q, w in zip(s.points, pts, rr): p.co = (*q, 1); p.radius = max(w, .0005)
    if smooth_: s.order_u = 3; s.use_endpoint_u = not cyc
    s.use_cyclic_u = cyc; return addo('tube', c, m, loc, rot, smooth_=False)
def plate(poly, d=.06, m='#fff', loc=(0, 0, 0), rot=(90, 0, 0), bev=.015, holes=(), bres=3):
    """Ausgeschnittene Platte aus 2D-Umriss (x, z), nach vorn zur Kamera gedreht."""
    c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = d / 2; c.bevel_depth = bev; c.bevel_resolution = bres
    for pl in [poly, *holes]:
        s = c.splines.new('POLY'); s.points.add(len(pl) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, pl): p.co = (q[0], q[1], 0, 1)
    return addo('plate', c, m, loc, rot, smooth_=False)
def lathe(prof, m='#fff', loc=(0, 0, 0), rot=(0, 0, 0), seg=64, sc=1, wob=None):
    """Drehkörper aus Profil [(r, z)]."""
    v = []; f = []; n = len(prof)
    for i in range(seg):
        a = tau * i / seg
        for j, (r, z) in enumerate(prof): q = r * (wob(a, z) if wob else 1); v.append((q * math.cos(a), q * math.sin(a), z))
        for j in range(n - 1): f.append((i * n + j, ((i + 1) % seg) * n + j, ((i + 1) % seg) * n + j + 1, i * n + j + 1))
    return addo('lathe', pymesh(v, f), m, loc, rot, sc)
def spl(pts, n=40, cyc=False):   # Catmull-Rom durch Punkte
    p = np.array(pts, float); N = len(p); out = []
    for u in np.linspace(0, N if cyc else N - 1, n, endpoint=not cyc):
        i = int(min(u, N - 1 if cyc else N - 2)); t = u - i; g = (lambda k: p[k % N]) if cyc else (lambda k: p[min(max(k, 0), N - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in out]
def gem(loc, r, h, m, rot=(0, 0, 0), seg=6, tip=.45, base=.0):   # Kristall: Säule mit Spitze, facettiert
    v = [(0, 0, h)] + [(r * math.cos(tau * i / seg), r * math.sin(tau * i / seg), h * (1 - tip)) for i in range(seg)] + [(r * .82 * math.cos(tau * i / seg), r * .82 * math.sin(tau * i / seg), 0) for i in range(seg)] + [(0, 0, -h * base)]
    f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)] + [(1 + i, 1 + seg + i, 1 + seg + (i + 1) % seg, 1 + (i + 1) % seg) for i in range(seg)] + [(1 + seg + i, len(v) - 1, 1 + seg + (i + 1) % seg) for i in range(seg)]
    o = addo('gem', pymesh(v, f), m, loc, rot, smooth_=False); return o
def brill(loc, r, m, rot=(0, 0, 0), seg=8):   # Brillant
    R = lambda q, z, o=0: [(q * math.cos(tau * (i + o) / seg), q * math.sin(tau * (i + o) / seg), z) for i in range(seg)]
    v = R(.55, .36, .5) + R(1, .08) + [(0, 0, -.85)]; f = [tuple(range(seg))[::-1]]
    for i in range(seg): j = (i + 1) % seg; f += [(i, seg + j, seg + i)[::-1], (i, j, seg + j)[::-1], (seg + i, seg + j, 2 * seg)[::-1]]
    return addo('br', pymesh(v, f), m, loc, rot, r, smooth_=False)
def text(s, loc, size, m, d=.03, rot=(90, 0, 0), font=None, bev=.008):
    c = bpy.data.curves.new('x', 'FONT'); c.body = s; c.size = size; c.extrude = d; c.bevel_depth = bev; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    if font: c.font = bpy.data.fonts.load(font)
    return addo('text', c, m, loc, rot, smooth_=False)
def G(ch, loc=(0, 0, 0)):   # Gruppe mit Drehpunkt
    e = link(bpy.data.objects.new('g', None)); e.location = loc; bpy.context.view_layer.update()
    for o in ch:
        if o is None: continue
        o.parent = e; o.matrix_parent_inverse = Matrix.Translation(Vector(loc)).inverted()
    return e
def star2(n=5, R=1, r=.45, off=pi / 2): return [((R if i % 2 == 0 else r) * math.cos(off + pi * i / n), (R if i % 2 == 0 else r) * math.sin(off + pi * i / n)) for i in range(2 * n)]
def heart2(s=1, n=48): return [(s * .0625 * 16 * math.sin(a) ** 3, s * .0625 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, tau, n, endpoint=False)]
def circ2(R, n=64, c=(0, 0)): return [(c[0] + R * math.cos(tau * i / n), c[1] + R * math.sin(tau * i / n)) for i in range(n)]

# ---------- SDF-Körper ----------
def _rm(rot): return np.array(Euler([math.radians(a) for a in rot]).to_matrix()) if rot else None
class S:
    def __init__(s, f, col, lo, hi, k=None): s.f, s.col, s.lo, s.hi, s.k = f, col, np.array(lo, float), np.array(hi, float), k
def E(c, r, col=None, rot=None, k=None):
    c = np.array(c, float); r = np.array(r if hasattr(r, '__len__') else (r,) * 3, float); R = _rm(rot)
    def f(P):
        q = P - c
        if R is not None: q = q @ R
        a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / (r * r), axis=-1); return a * (a - 1) / np.maximum(b, 1e-6)
    m = r.max(); return S(f, col, c - m, c + m, k)
def C(a, b, r1, r2=None, col=None, k=None):
    a, b = np.array(a, float), np.array(b, float); r2 = r1 if r2 is None else r2; ba = b - a; L = ba @ ba
    def f(P): h = np.clip((P - a) @ ba / L, 0, 1); return np.linalg.norm(P - a - h[..., None] * ba, axis=-1) - (r1 + (r2 - r1) * h)
    m = max(r1, r2); return S(f, col, np.minimum(a, b) - m, np.maximum(a, b) + m, k)
def Bx(c, h, rd=.05, col=None, rot=None, k=None):
    c = np.array(c, float); h = np.array(h, float); R = _rm(rot)
    def f(P):
        q = P - c
        if R is not None: q = q @ R
        q = np.abs(q) - h + rd; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - rd
    m = np.linalg.norm(h); return S(f, col, c - m, c + m, k)
def Tr(c, R0, r, col=None, rot=None, k=None):
    c = np.array(c, float); R = _rm(rot)
    def f(P):
        q = P - c
        if R is not None: q = q @ R
        return np.hypot(np.hypot(q[..., 0], q[..., 2]) - R0, q[..., 1]) - r
    m = R0 + r; return S(f, col, c - m, c + m, k)
def Pt(pts, rr, col=None, k=None, n=14):   # Kette aus Kapseln entlang einer Kurve
    p = spl(pts, n); q = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rr)), rr); segs = [C(p[i], p[i + 1], q[i], q[i + 1]) for i in range(n - 1)]
    return S(lambda P: np.min([s.f(P) for s in segs], 0), col, np.min([s.lo for s in segs], 0), np.max([s.hi for s in segs], 0), k)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def field(P, prims, k, sub=(), paint=(), base='#ffffff', edge=.02):
    d = None; ds = []
    for s in prims: x = s.f(P); ds.append(x); d = x if d is None else smin(d, x, s.k or k)
    for s in sub: d = -smin(-d, s.f(P), s.k or k * .3)
    return d, ds
def colors(P, prims, paint, sub, base, edge, ksoft=.05):
    w = np.array([np.exp(-np.clip(s.f(P), -.5, 1) / ksoft) for s in prims]); w /= w.sum(0) + 1e-9
    c = np.einsum('ij,ik->jk', w, np.array([hexc(s.col or base)[:3] for s in prims]))
    for s in [*sub, *paint]:
        if s.col is None: continue
        q = 1 - smooth(-edge, edge, s.f(P)); c = c + (np.array(hexc(s.col)[:3]) - c) * q[:, None]
    return c
def blob(prims, m=None, k=.15, res=.03, sub=(), paint=(), base='#ffffff', edge=.018, disp=None, ksoft=.03, loc=(0, 0, 0), sm=2):
    lo = np.min([s.lo for s in prims], 0) - .12 - k * .3; hi = np.max([s.hi for s in prims], 0) + .12 + k * .3; ax = [np.arange(lo[i], hi[i] + res, res) for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d, _ = field(P, prims, k, sub)
    if disp: d = d + disp(P)
    v, f, _, _ = marching_cubes(d.astype(np.float32), 0, spacing=(res,) * 3); v += lo
    o = addo('blob', pymesh(v, f[:, ::-1]), None); me = o.data; cols = colors(v, prims, paint, sub, base, edge, ksoft)
    a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[cols, np.ones(len(cols))].astype(np.float32).ravel())
    if sm: s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = sm
    kind, kw = (m if isinstance(m, tuple) else (m or 'vinyl', {})); me.materials.append(mat(kind, '@col', **kw)); o.location = loc; o['v'] = 1
    BL[o.name] = (np.asarray(v), np.asarray(f), cols); return o
BL = {}
def voxel(prims, n=.1, k=.05, sub=(), paint=(), base='#ffffff', edge=.002, gap=.004, m=None, bev=.012, dots=(), jit=.06):
    """Voxelfigur: SDF im groben Raster abgetastet; dots = [(ix, iz, farbe, (tiefe))] überschreibt vorderste Würfel."""
    lo = np.floor((np.min([s.lo for s in prims], 0)) / n) * n + n / 2; hi = np.max([s.hi for s in prims], 0); ax = [np.arange(lo[i], hi[i] + n, n) for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d, _ = field(P, prims, k, sub); ins = d < 0
    p = np.pad(ins, 1); core = p[2:, 1:-1, 1:-1] & p[:-2, 1:-1, 1:-1] & p[1:-1, 2:, 1:-1] & p[1:-1, :-2, 1:-1] & p[1:-1, 1:-1, 2:] & p[1:-1, 1:-1, :-2]; idx = np.argwhere(ins & ~core)
    Q = P[tuple(idx.T)]; c = colors(Q, prims, paint, sub, base, edge, .01); rg = np.random.default_rng(3); c = c * (1 + rg.uniform(-jit, jit, len(c)))[:, None]
    for x, z, col, *dep in dots:   # x, z in Welt-Koordinaten; vorderster Würfel wird eingefärbt oder ergänzt
        near = np.where((abs(Q[:, 0] - x) < n * .5) & (abs(Q[:, 2] - z) < n * .5))[0]
        if len(near): i = near[np.argmin(Q[near, 1])]; c[i] = hexc(col)[:3]
    cube = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * (n / 2 - gap); F = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    V = (Q[:, None] + cube[None]).reshape(-1, 3); fa = (F[None] + np.arange(len(Q))[:, None, None] * 8).reshape(-1, 4); o = addo('vox', pymesh(V, fa), None, smooth_=False); a = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.c_[np.repeat(c, 8, 0), np.ones(len(V))].astype(np.float32).ravel()); kind, kw = m if isinstance(m, tuple) else (m or 'vinyl', {}); o.data.materials.append(mat(kind, '@col', **kw))
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'NONE'
    return o

# ---------- Fell ----------
def flaum(k=.33):   # Fell leuchtet leicht von innen (kräftiges Gelb ohne Olivstich)
    for m in bpy.data.materials:
        if m.name.startswith('fur'): nt = m.node_tree; at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE'); pb = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(at.outputs['Color'], pb.inputs['Emission Color']); pb.inputs['Emission Strength'].default_value = k
def fur(o, n=26000, L=.12, comb=(0, 0, -.6), lenf=None, w=.0042, jit=.35, curl=.0, cvar=.13, seed=1, tip=None, rough=.35, colf=None, combf=None):
    v, f, cols = BL[o.name]; rg = np.random.default_rng(seed); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; nr = np.cross(b - a, c - a); ar = np.linalg.norm(nr, axis=1)
    t = rg.choice(len(f), n, p=ar / ar.sum()); r1 = np.sqrt(rg.random(n)); r2 = rg.random(n); wa, wb, wc = 1 - r1, r1 * (1 - r2), r1 * r2
    p = a[t] * wa[:, None] + b[t] * wb[:, None] + c[t] * wc[:, None]; N = nr[t] / (ar[t][:, None] + 1e-12); cen = v.mean(0)
    if ((p - cen) * N).sum() < 0: N = -N
    col = cols[f[t, 0]] * wa[:, None] + cols[f[t, 1]] * wb[:, None] + cols[f[t, 2]] * wc[:, None]
    ln = L * rg.uniform(.65, 1.2, n) * (lenf(p) if lenf else 1); keep = ln > .008; p, N, col, ln = p[keep], N[keep], col[keep], ln[keep]; n = len(p)
    if colf: col = colf(p, col)
    cb = combf(p) if combf else np.tile(np.array(comb, float), (n, 1)); cb = cb - (cb * N).sum(1)[:, None] * N; D = N + cb + rg.normal(0, jit * .5, (n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    K = 5; s = np.linspace(0, 1, K); pts = p[:, None] + D[:, None] * (ln[:, None] * s[None])[..., None] + (cb * .5)[:, None] * (ln[:, None] * s[None] ** 2)[..., None]
    if curl: ph = rg.random((n, 1)) * tau; pts[..., 0] += curl * np.sin(s[None] * 9 + ph) * s; pts[..., 2] += curl * np.cos(s[None] * 9 + ph) * s
    pts[:, 0] -= N * .006; h = bpy.data.hair_curves.new('h'); h.add_curves([K] * n); h.attributes['position'].data.foreach_set('vector', pts.astype(np.float32).ravel())
    R = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); R.data.foreach_set('value', np.tile(w * np.array([1, 1, .85, .55, .12]), n).astype(np.float32))
    col = np.clip(col * (1 + rg.normal(0, cvar, n))[:, None], 0, 1); a = h.attributes.new('hcol', 'FLOAT_COLOR', 'CURVE'); a.data.foreach_set('color', np.c_[col, np.ones(n)].astype(np.float32).ravel())
    key = ('fur', rough)
    if key not in MATS:
        m = bpy.data.materials.new('fur'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); hb = nt.nodes.new('ShaderNodeBsdfPrincipled'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'hcol'
        hb.inputs['Roughness'].default_value = .55; hb.inputs['Sheen Weight'].default_value = .25; hb.inputs['Subsurface Weight'].default_value = 0; hb.inputs['Specular IOR Level'].default_value = .3
        nt.links.new(at.outputs['Color'], hb.inputs['Base Color']); nt.links.new(hb.outputs[0], out.inputs['Surface']); MATS[key] = m
    h.materials.append(MATS[key]); q = link(bpy.data.objects.new('hair', h)); q.parent = o; return q

# ---------- Augen, Mund ----------
def clear(pts, r=.16, base=None):   # Fell um Augen/Schnauze aussparen: pts [(x,y,z[,r])]
    def f(P):
        m = np.ones(len(P)) if base is None else base(P)
        for q in pts: rr = q[3] if len(q) > 3 else r; m = m * smooth(rr * .8, rr * 1.35, np.linalg.norm(P - np.array(q[:3]), axis=1))
        return m
    return f
def cap(r, ang, m, loc, rot=(90, 0, 0), grad=None, seg=48, rings=14, sc=1):
    """Kugelkappe (Öffnungswinkel ang) Richtung -Y; grad = [(0..1, farbe)] von der Mitte nach außen."""
    v = [(0, 0, r)]; f = []
    for j in range(1, rings + 1):
        a = math.radians(ang) * j / rings
        for i in range(seg): v.append((r * math.sin(a) * math.cos(tau * i / seg), r * math.sin(a) * math.sin(tau * i / seg), r * math.cos(a)))
    f += [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for j in range(rings - 1): f += [(1 + j * seg + i, 1 + (j + 1) * seg + i, 1 + (j + 1) * seg + (i + 1) % seg, 1 + j * seg + (i + 1) % seg) for i in range(seg)]
    o = addo('cap', pymesh(v, f), None, loc, rot, sc)
    if grad:
        rad = np.r_[0, np.repeat(np.arange(1, rings + 1) / rings, seg)]; xs = [g[0] for g in grad]; cs = np.array([hexc(g[1])[:3] for g in grad]); c = np.stack([np.interp(rad, xs, cs[:, i]) for i in range(3)], 1)
        a = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); o.data.materials.append(mat('gloss', '@col', **(m or {})))
    else: o.data.materials.append(M(m))
    return o
class Eye: pass
def eye(x, y, z, r=.16, iris='#3a2412', white='#ffffff', pupil='round', ir=.62, look=(0, 0), lid=0, lidc=None, tilt=0, low=0, hl=1, em=0, sc=(1, 1, 1), ps=.5, hx=-.32):
    """Glasauge mit Lidern. lid 0..1 = wie weit zu, tilt = Schrägstellung (böse/traurig), low = Unterlid."""
    g = []; e = Eye(); w = ball((x, y, z), r, mat('gloss', white, r=.08)); g.append(w); ang = math.degrees(math.asin(min(.98, ir)))
    dark = mixc(iris, '#000000', .75)
    gr = [(0, '#050308'), (ps * .92, '#050308'), (ps, mixc(iris, '#000', .3)), (.78, iris), (.9, mixc(iris, '#ffffff', .12)), (.96, dark), (1, dark)] if pupil == 'round' else [(0, mixc(iris, '#ffffff', .25)), (.5, iris), (.93, mixc(iris, '#000', .35)), (.97, dark), (1, dark)]
    ic = cap(r * 1.012, ang, dict(em=em) if em else None, (x, y, z), (90 - look[1], 0, look[0]), gr); g.append(ic); parts = [ic]
    if pupil == 'slit':
        s = cap(r * 1.02, ang * .86, mat('gloss', '#050308', r=.05), (x, y, z), (90 - look[1], 0, look[0])); s.scale = (.26, 1, 1.0) if False else (1, 1, 1); me = s.data
        for v in me.vertices: v.co.x *= .24
        for v in me.vertices: v.co.z = math.sqrt(max(0, (r * 1.02) ** 2 - v.co.x ** 2 - v.co.y ** 2))
        g.append(s); parts.append(s)
    if hl:
        d = Vector((hx, -1, .42)).normalized() * r * 1.0; h = ball(Vector((x, y, z)) + d, r * .17 * hl, mat('glow', '#ffffff', em=3)); d2 = Vector((-hx * .9, -1, -.3)).normalized() * r * 1.0; h2 = ball(Vector((x, y, z)) + d2, r * .075 * hl, mat('glow', '#ffffff', em=1.5)); g += [h, h2]
    e.g = G(g, (x, y, z)); e.g.scale = sc; e.lid = e.low = None; lc = lidc or '#ffffff'
    def mk(sign, a0):
        o = cap(r * 1.075, 90, M(lc, 'skin'), (x, y, z), (0, 0, 0)); o.rotation_mode = 'XYZ'; o.scale = sc; o['base'] = a0; return o
    if lidc:   # Oberlid: Halbkugel, um X nach vorn gekippt
        e.lid = mk(1, lid); e.lt = math.radians(tilt); e.a0 = lid
        def setl(v): e.lid.matrix_basis = Matrix.Translation((x, y, z)) @ Matrix.Rotation(e.lt, 4, 'Y') @ Matrix.Rotation(math.radians(-80 + 170 * v), 4, 'X') @ Matrix.Diagonal((*sc, 1))
        e.set = setl; setl(lid)
        if low: e.low = mk(-1, low); e.low.matrix_basis = Matrix.Translation((x, y, z)) @ Matrix.Rotation(-e.lt * .5, 4, 'Y') @ Matrix.Rotation(math.radians(180 + 80 - 90 * low), 4, 'X') @ Matrix.Diagonal((*sc, 1))
    e.parts = parts; e.objs = [e.g] + [q for q in (e.lid, e.low) if q]; e.look = look
    def gaze(ax, az):
        for q in parts: q.rotation_euler = (math.radians(90 - look[1] - az), 0, math.radians(look[0] + ax))
    e.gaze = gaze; return e
def eyes(dx, y, z, r=.16, look=(0, 0), tilt=0, blink=.7, **k):
    a = [eye(s * dx, y, z, r, look=look, tilt=s * tilt, **k) for s in (-1, 1)]
    if k.get('lidc') and blink is not None:
        A(lambda t: [e.set(e.a0 + (1.0 - e.a0) * pulse(t, blink, .075)) for e in a])
    return a
def beads(dx, y, z, r=.09, sc=(1, .6, 1.15), col='#0b0810', blink=.7, hl=1):
    out = []
    for s in (-1, 1):
        b = ball((s * dx, y, z), (r * sc[0], r * sc[1], r * sc[2]), mat('gloss', col, r=.06)); h = ball((s * dx - r * .3, y - r * sc[1] * .82, z + r * .42), r * .26 * hl, mat('glow', '#ffffff', em=3)); h2 = ball((s * dx + r * .3, y - r * sc[1] * .86, z - r * .35), r * .12 * hl, mat('glow', '#ffffff', em=1.6)); g = G([b, h, h2], (s * dx, y, z)); out.append(g)
    if blink is not None: A(lambda t: [setattr(g, 'scale', (1 + .15 * pulse(t, blink, .06), 1, 1 - .92 * pulse(t, blink, .06))) for g in out])
    return out
def smile(w, y, z, d=.07, r=.014, m='#1a0f18', x=0, bend=.05, skew=0):
    return tube([(x + w * u, y + bend * u * u, z - d * (1 - u * u) + skew * u) for u in np.linspace(-1, 1, 9)], [r * (1 - .45 * abs(u) ** 3) for u in np.linspace(-1, 1, 9)], m)
def brow(x, y, z, w, ang, r=.03, m='#2a1a12', arc=.03):
    s = math.radians(ang); return tube([(x + w * u * math.cos(s), y + .02 * u * u, z + w * u * math.sin(s) + arc * (1 - u * u)) for u in np.linspace(-1, 1, 7)], [r * (1 - .6 * u * u) for u in np.linspace(-1, 1, 7)], M(m, 'matte'))
def bob(o, amp=.03, f=1, ph=0, ax=2):
    b = o.location[ax]; A(lambda t: o.location.__setitem__(ax, b + amp * sin(f * t + ph))); return o
def sway(o, deg=4, f=1, ph=0, ax=1):
    b = o.rotation_euler[ax]; A(lambda t: o.rotation_euler.__setitem__(ax, b + math.radians(deg) * sin(f * t + ph))); return o
def spin(o, turns=1, ax=1, ph=0):
    b = o.rotation_euler[ax]; A(lambda t: o.rotation_euler.__setitem__(ax, b + tau * (turns * t + ph))); return o
def breathe(o, k=.02, f=1, ph=0):
    b = o.scale.copy(); A(lambda t: setattr(o, 'scale', (b[0] * (1 + k * .6 * sin(f * t + ph + .5)), b[1] * (1 + k * .6 * sin(f * t + ph + .5)), b[2] * (1 + k * sin(f * t + ph))))); return o
def twitch(o, deg=14, at=.4, w=.06, ax=1):
    b = o.rotation_euler[ax]; A(lambda t: o.rotation_euler.__setitem__(ax, b + math.radians(deg) * (pulse(t, at, w) - .6 * pulse(t, at + w * 1.5, w)))); return o
