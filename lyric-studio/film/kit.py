"""Building kit for the 3D lyric films: scene set-up, materials, light, letters, objects and baking of movement.

Lengths are in decimetres-ish units, z is up, the camera usually looks along +y.
A shot is a function that builds its objects and returns anim(t), t in seconds since the shot began.
bake() calls anim for every frame and writes keyframes, so that Cycles can draw real motion blur.
"""
import math, random
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler, noise

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / 'work/fonts'
W, H, FPS = 1080, 1920, 30
D = bpy.data
rad = math.radians

# ------------------------------------------------------------------ maths
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
mix = lambda a, b, k: a + (b - a) * k
def ease(k): k = clamp(k); return k * k * (3 - 2 * k)
def out(k, p=3): return 1 - (1 - clamp(k)) ** p
def inn(k, p=3): return clamp(k) ** p
def back(k, s=1.6): k = clamp(k) - 1; return 1 + (s + 1) * k ** 3 + s * k * k
def prog(t, a, d): return clamp((t - a) / d)
def spring(t, f=5.0, damp=7.0): return 0.0 if t < 0 else math.exp(-damp * t) * math.sin(2 * math.pi * f * t)
def pulse(t, hits, d=9.0): return max([math.exp(-d * (t - h)) for h in hits if t >= h] or [0.0])
def wob(t, s, f=0.5): return noise.noise(Vector((t * f, s * 7.31, s * 1.7)))

# ------------------------------------------------------------------ scene
def reset(samples=48, scale=100, blur=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; r = s.render; c = s.cycles
    r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, scale; r.fps = FPS
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.adaptive_min_samples = 12
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 7; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transmission_bounces = 7; c.transparent_max_bounces = 12
    c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 0.6; c.sample_clamp_indirect = 6; c.sample_clamp_direct = 40
    r.use_motion_blur = blur; r.motion_blur_shutter = 0.4; r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - High Contrast'
    w = D.worlds.new('w'); s.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (0.012, 0.013, 0.016, 1); bg.inputs[1].default_value = 1
    return s

def world(col, k=1.0):
    bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = k

def link(o):
    bpy.context.scene.collection.objects.link(o); return o

def empty(loc=(0, 0, 0), parent=None):
    o = link(D.objects.new('empty', None)); o.location = loc
    if parent: o.parent = parent
    return o

# ------------------------------------------------------------------ materials
def hexc(h):
    h = h.lstrip('#'); f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))

def mat(name, col=(0.5, 0.5, 0.5), metal=0.0, rough=0.4, emit=None, power=0.0, coat=0.0, trans=0.0, ior=1.5, alpha=1.0, sheen=0.0, sub=0.0,
        rough_var=0.0, rough_scale=6.0, bump=0.0, bump_scale=30.0, bump_detail=6.0, scratch=0.0, stretch=None, col2=None, col_scale=4.0, coords='Object', aniso=0.0):
    """One principled material with optional wear: uneven gloss, fine bumps, scratches and a second colour."""
    if isinstance(col, str): col = hexc(col)
    if isinstance(col2, str): col2 = hexc(col2)
    if isinstance(emit, str): emit = hexc(emit)
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); I = b.inputs
    I['Base Color'].default_value = (*col, 1); I['Metallic'].default_value = metal; I['Roughness'].default_value = rough
    I['IOR'].default_value = ior; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = 0.06
    I['Transmission Weight'].default_value = trans; I['Alpha'].default_value = alpha; I['Sheen Weight'].default_value = sheen
    I['Subsurface Weight'].default_value = sub; I['Subsurface Scale'].default_value = 0.2; I['Anisotropic'].default_value = aniso
    if emit: I['Emission Color'].default_value = (*emit, 1); I['Emission Strength'].default_value = power
    if rough_var or bump or scratch or col2:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs[coords], mp.inputs[0])
        if stretch: mp.inputs['Scale'].default_value = stretch
        def noi(scale, detail=5.0, rgh=0.6, vec=mp):
            n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rgh; L.new(vec.outputs[0], n.inputs['Vector']); return n.outputs[0]
        def ramp_(src, a, b_, lo, hi):
            n = N.new('ShaderNodeMapRange'); L.new(src, n.inputs[0]); [setattr(n.inputs[i + 1], 'default_value', v) for i, v in enumerate((a, b_, lo, hi))]; return n.outputs[0]
        if rough_var: L.new(ramp_(noi(rough_scale), 0.3, 0.7, max(0.02, rough - rough_var), min(1, rough + rough_var)), I['Roughness'])
        if col2:
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (*col2, 1); L.new(ramp_(noi(col_scale, 8), 0.35, 0.68, 0, 1), mx.inputs[0]); L.new(mx.outputs[2], I['Base Color'])
        prev = None
        if bump:
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.02; L.new(noi(bump_scale, bump_detail), bp.inputs['Height']); prev = bp
        if scratch:
            sc = N.new('ShaderNodeMapping'); L.new(tc.outputs[coords], sc.inputs[0]); sc.inputs['Scale'].default_value = (1, 1, 60); sc.inputs['Rotation'].default_value = (0.3, 0.5, 0.2)
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = scratch; bp.inputs['Distance'].default_value = 0.004; L.new(noi(5, 4, 0.7, sc), bp.inputs['Height'])
            if prev: L.new(prev.outputs[0], bp.inputs['Normal'])
            prev = bp
        if prev:
            L.new(prev.outputs[0], I['Normal'])
    return m

def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def power(m, v): bsdf(m).inputs['Emission Strength'].default_value = v

def tex(m, path, strength=0.0, emit=False, uv=True):
    """Puts a picture on a material."""
    nt = m.node_tree; b = bsdf(m); n = nt.nodes.new('ShaderNodeTexImage'); n.image = D.images.load(str(path)); nt.links.new(n.outputs[0], b.inputs['Base Color'])
    if emit: nt.links.new(n.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength
    return m

class Mats(dict):
    """Materials are made when they are first used."""
    MAKE = dict(
        gold=lambda: mat('gold', (0.93, 0.57, 0.17), 1, 0.17, rough_var=0.07, rough_scale=3, scratch=0.05),
        goldrough=lambda: mat('goldrough', (0.80, 0.46, 0.13), 1, 0.36, rough_var=0.1, rough_scale=8, bump=0.12, bump_scale=60),
        steel=lambda: mat('steel', (0.60, 0.62, 0.65), 1, 0.26, rough_var=0.1, rough_scale=4, scratch=0.1),
        dark=lambda: mat('dark', (0.10, 0.105, 0.115), 1, 0.34, rough_var=0.12, rough_scale=5, bump=0.08, bump_scale=40),
        chrome=lambda: mat('chrome', (0.86, 0.87, 0.89), 1, 0.06, rough_var=0.03),
        black=lambda: mat('black', (0.010, 0.010, 0.012), 0, 0.22, coat=0.5, rough_var=0.08),
        rubber=lambda: mat('rubber', (0.012, 0.012, 0.013), 0, 0.55, bump=0.1, bump_scale=90),
        concrete=lambda: mat('concrete', '#26272a', 0, 0.72, rough_var=0.2, rough_scale=2.5, bump=0.5, bump_scale=9, bump_detail=12, col2='#3c3d41', col_scale=1.6),
        marble=lambda: mat('marble', (0.012, 0.012, 0.014), 0, 0.10, rough_var=0.07, rough_scale=2.0, coat=0.6, col2=(0.03, 0.03, 0.034), col_scale=1.2),
        white=lambda: mat('white', (0.86, 0.85, 0.82), 0, 0.28, coat=0.4),
    )
    def __getitem__(self, k):
        try:
            if k in self: return dict.__getitem__(self, k)
        except ReferenceError: pass
        self[k] = self.MAKE[k](); return dict.__getitem__(self, k)
M = Mats()

# ------------------------------------------------------------------ meshes
def smooth(me, angle=35):
    me.shade_smooth()
    if angle < 180: me.set_sharp_from_angle(angle=rad(angle))
    return me

def mesh(verts, faces, m=None, name='m', angle=35, uv=None):
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.validate()
    if uv is not None:
        l = me.uv_layers.new(); l.data.foreach_set('uv', np.asarray(uv, dtype=np.float32)[[lp.vertex_index for lp in me.loops]].ravel())
    smooth(me, angle)
    if m: me.materials.append(m)
    return me

def obj(me, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, parent=None):
    o = link(D.objects.new(me.name, me)); o.location = loc; o.rotation_euler = rot; o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    if parent: o.parent = parent
    return o

def bm_mesh(fn, m=None, name='bm', angle=35):
    bm = bmesh.new(); fn(bm); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me, angle)
    if m: me.materials.append(m)
    return me

def bevel(o, w=0.02, seg=3, angle=30):
    b = o.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = rad(angle); b.harden_normals = False
    return o

def box(size, m, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.02, seg=3, parent=None):
    def f(bm):
        bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, affect='EDGES', profile=0.5)
    return obj(bm_mesh(f, m, 'box', 40), loc, rot, 1, parent)

def cyl(r, h, m, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, n=64, bev=0.0, parent=None):
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
        if bev: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > 0.6], offset=bev, segments=3, affect='EDGES', profile=0.5)
    return obj(bm_mesh(f, m, 'cyl', 35), loc, rot, 1, parent)

def ball(r, m, loc=(0, 0, 0), n=32, parent=None, scale=1):
    return obj(bm_mesh(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=r), m, 'ball', 180), loc, scale=scale, parent=parent)

def plane(w, h, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    return obj(mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], m, 'plane', uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), loc, rot, 1, parent)

def lathe(profile, m, n=96, name='lathe', angle=35):
    """Turns a list of (radius, z) around the z axis."""
    p = np.array(profile, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); k = len(p)
    v = np.stack([np.outer(np.cos(a), p[:, 0]), np.outer(np.sin(a), p[:, 0]), np.tile(p[:, 1], (n, 1))], -1).reshape(-1, 3)
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    return mesh(v, f, m, name, angle)

def tube(path, r, m, closed=False, n=16, name='tube', shape=None, angle=180, cap=True):
    """A round (or shaped) rod along a line of points."""
    P = np.array(path, float); K = len(P); T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]; nrm = np.cross(T[0], (0, 0, 1)); nrm = np.cross(T[0], (0, 1, 0)) if np.linalg.norm(nrm) < 1e-3 else nrm; nrm /= np.linalg.norm(nrm)
    fr = []
    for i in range(K):
        nrm = nrm - T[i] * nrm.dot(T[i]); nrm /= np.linalg.norm(nrm); fr.append((nrm.copy(), np.cross(T[i], nrm)))
    if closed: # spread the twist that is left over the whole ring
        n0, b0 = fr[0]; e = fr[-1][0] - T[0] * fr[-1][0].dot(T[0]); tw = math.atan2(e.dot(b0), e.dot(n0))
        fr = [(u * math.cos(-tw * i / K) + v * math.sin(-tw * i / K), -u * math.sin(-tw * i / K) + v * math.cos(-tw * i / K)) for i, (u, v) in enumerate(fr)]
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); rr = np.broadcast_to(np.asarray(r, float), (K,)); sh = shape or (lambda a: (np.cos(a), np.sin(a))); cx, cy = sh(a)
    v = np.concatenate([P[i] + rr[i] * (np.outer(cx, fr[i][0]) + np.outer(cy, fr[i][1])) for i in range(K)])
    f = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % K) * n + (j + 1) % n, ((i + 1) % K) * n + j) for i in range(K if closed else K - 1) for j in range(n)]
    if cap and not closed: f += [tuple(range(n))[::-1], tuple((K - 1) * n + j for j in range(n))]
    return mesh(v, f, m, name, angle)

def outline(points, depth, m, bev=0.02, res=3, name='shape', holes=()):
    """Extrudes a flat outline (x, z) to a solid body with soft edges, lying in the x-z plane."""
    c = D.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth / 2; c.bevel_depth = bev; c.bevel_resolution = res; c.offset = -bev
    for pts in (points, *holes):
        s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, pts): p.co = (q[0], q[1], 0, 1)
    c.materials.append(m); o = link(D.objects.new(name, c)); o.rotation_euler = (rad(90), 0, 0); return o

def word(text, size, m, loc=(0, 0, 0), rot=(90, 0, 0), depth=0.12, bev=0.012, font='wide', align='CENTER', parent=None, space=1.0, side=None, fit=None):
    """Solid letters. fit: largest width, the word is made smaller to keep it."""
    c = D.curves.new(text, 'FONT'); c.body = text; c.font = next((f for f in D.fonts if f.name == font), None) or D.fonts.load(str(FONTS / f'{font}.ttf')); c.font.name = font
    c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.extrude = depth / 2; c.bevel_depth = bev; c.bevel_resolution = 3; c.space_character = space; c.offset = -bev * 0.6; c.resolution_u = 6
    o = link(D.objects.new(text, c)); c.materials.append(m)
    if side: # own material for the sides: turn into a mesh and sort the faces
        dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); D.objects.remove(o); me.materials.clear(); me.materials.append(m); me.materials.append(side)
        for p in me.polygons: p.material_index = 0 if abs(p.normal.z) > 0.9 else 1
        smooth(me, 30); o = link(D.objects.new(text, me))
    o.location = loc; o.rotation_euler = [rad(a) for a in rot]
    bpy.context.view_layer.update()
    if fit and o.dimensions.x > fit: o.scale = (fit / o.dimensions.x,) * 3
    if parent: o.parent = parent
    return o

# ------------------------------------------------------------------ light and camera
def look(o, at, roll=0.0):
    q = (Vector(at) - Vector(o.location)).to_track_quat('-Z', 'Y'); o.rotation_euler = (q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')).to_euler('XYZ', o.rotation_euler if any(o.rotation_euler) else Euler())

def area(loc, at, size, power_, col=(1, 1, 1), size_y=None, spread=180, cam=False):
    l = D.lights.new('area', 'AREA'); l.energy = power_; l.color = col; l.size = size; l.spread = rad(spread)
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    o = link(D.objects.new('area', l)); o.location = loc; look(o, at); o.visible_camera = cam; return o

def spot(loc, at, power_, col=(1, 1, 1), angle=40, blend=0.4, r=0.1):
    l = D.lights.new('spot', 'SPOT'); l.energy = power_; l.color = col; l.spot_size = rad(angle); l.spot_blend = blend; l.shadow_soft_size = r
    o = link(D.objects.new('spot', l)); o.location = loc; look(o, at); return o

def point(loc, power_, col=(1, 1, 1), r=0.05):
    l = D.lights.new('point', 'POINT'); l.energy = power_; l.color = col; l.shadow_soft_size = r; o = link(D.objects.new('point', l)); o.location = loc; return o

def card(cam, k=1.0, col=(1, 0.95, 0.88), size=(16, 22), back=2.5, up=3.0, lo=0.05):
    """A soft wall of light behind the camera that only shiny things see: gives letters and metal a clean gradient."""
    m = D.materials.new('card'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); L.new(sp.outputs[1], r.inputs[0])
    e = r.color_ramp.elements; e[0].position = 0.30; e[0].color = (lo, lo, lo, 1); e[1].position = 0.78; e[1].color = (1, 1, 1, 1); x = r.color_ramp.elements.new(0.52); x.color = (0.32, 0.32, 0.32, 1)
    em = N.new('ShaderNodeEmission'); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); L.new(mx.outputs[2], em.inputs[0]); em.inputs[1].default_value = k
    o = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    p = plane(*size, m, (0, up, back)); p.parent = cam; p.visible_camera = p.visible_diffuse = p.visible_shadow = p.visible_transmission = False; return p

WARM, COLD, RED = (1.0, 0.72, 0.42), (0.55, 0.74, 1.0), (1.0, 0.07, 0.03)

def camera(loc=(0, -10, 0), at=(0, 0, 0), lens=50, fstop=2.8, focus=None):
    c = D.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = lens; c.clip_start = 0.02; c.clip_end = 400; o = link(D.objects.new('cam', c)); bpy.context.scene.camera = o
    c.dof.use_dof = fstop is not None
    if fstop: c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 0
    cam_to(o, loc, at, focus); return o

def cam_to(o, loc, at, focus=None, roll=0.0, lens=None, fstop=None):
    """Places the camera. The focus is a point (or the point it looks at)."""
    o.location = loc; o.rotation_euler = (0, 0, 0); look(o, at, roll); o.data.dof.focus_distance = max(0.05, (Vector(focus if focus is not None else at) - Vector(loc)).length)
    if lens: o.data.lens = lens
    if fstop: o.data.dof.aperture_fstop = fstop

# ------------------------------------------------------------------ baking
_mesh_anim = []
def moving(o, fn):
    """fn(t) gives all points of the mesh at time t (same count each time)."""
    _mesh_anim.append((o, fn)); return o

def bake(anim, t0, frames, extra=()):
    """Runs anim for each frame (and one before and after) and keys whatever changed. extra: (data block, property path) pairs."""
    sc = bpy.context.scene; F = list(range(-1, frames + 1)); objs = [o for o in D.objects]; state, moved = [], {}
    lights = [l for l in D.lights]; cams = [c for c in D.cameras]
    for f in F:
        anim(t0 + f / FPS); row = {}
        for o in objs: row[('o', o.name)] = (tuple(o.location), tuple(o.rotation_euler), tuple(o.scale), o.hide_render)
        for l in lights: row[('l', l.name)] = (l.energy, tuple(l.color))
        for c in cams: row[('c', c.name)] = (c.lens, c.dof.focus_distance, c.dof.aperture_fstop)
        for m in D.materials: row[('m', m.name)] = (bsdf(m).inputs['Emission Strength'].default_value,) if any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes) else (0,)
        for i, e in enumerate(extra): row[('x', i)] = (e[0].path_resolve(e[1]),)
        state.append(row)
    def key(block, path, idx, vals):
        for i in idx if idx else [-1]:
            v = [x[i] if idx else x for x in vals]
            if max(v) - min(v) < 1e-7: continue
            if block.animation_data is None: block.animation_data_create()
            for f, x in zip(F, v):
                if idx: getattr(block, path)[i] = x
                else: setattr(block, path, x)
                block.keyframe_insert(path, index=i, frame=f)
    for o in objs:
        S = [r[('o', o.name)] for r in state]
        rots = [Euler(S[0][1])]
        for s in S[1:]: e = Euler(s[1]); e.make_compatible(rots[-1]); rots.append(e)
        key(o, 'location', (0, 1, 2), [s[0] for s in S]); key(o, 'rotation_euler', (0, 1, 2), [tuple(e) for e in rots]); key(o, 'scale', (0, 1, 2), [s[2] for s in S]); key(o, 'hide_render', None, [s[3] for s in S])
    for l in lights:
        S = [r[('l', l.name)] for r in state]; key(l, 'energy', None, [s[0] for s in S]); key(l, 'color', (0, 1, 2), [s[1] for s in S])
    for c in cams:
        S = [r[('c', c.name)] for r in state]; key(c, 'lens', None, [s[0] for s in S]); key(c.dof, 'focus_distance', None, [s[1] for s in S]) if False else None
        for path, i in (('focus_distance', 1), ('aperture_fstop', 2)):
            if max(s[i] for s in S) - min(s[i] for s in S) > 1e-7:
                for f, s in zip(F, S): setattr(c.dof, path, s[i]); c.dof.keyframe_insert(path, frame=f)
    for m in D.materials:
        S = [r[('m', m.name)][0] for r in state]
        if max(S) - min(S) > 1e-6:
            inp = bsdf(m).inputs['Emission Strength']
            for f, s in zip(F, S): inp.default_value = s; inp.keyframe_insert('default_value', frame=f)
    for i, e in enumerate(extra):
        for f, r in zip(F, state):
            holder, prop = (e[0].path_resolve(e[1].rsplit('.', 1)[0]), e[1].rsplit('.', 1)[1]) if '.' in e[1] else (e[0], e[1]); setattr(holder, prop, r[('x', i)][0]); holder.keyframe_insert(prop, frame=f)
    for o, fn in _mesh_anim:
        me = o.data; o.shape_key_add(name='Basis'); names = []
        for f in F:
            k = o.shape_key_add(name=f'f{f}'); k.data.foreach_set('co', np.asarray(fn(t0 + f / FPS), np.float32).ravel()); names.append(k)
        for f, k in zip(F, names):
            for g in (f - 1, f, f + 1): k.value = 1.0 if g == f else 0.0; k.keyframe_insert('value', frame=g)
    _mesh_anim.clear()
    from bpy_extras import anim_utils
    for a in D.actions:
        curves = [c for sl in a.slots for ch in [anim_utils.action_get_channelbag_for_slot(a, sl)] if ch for c in ch.fcurves]
        for c in curves:
            step = 'hide' in c.data_path
            for k in c.keyframe_points: k.interpolation = 'CONSTANT' if step else 'LINEAR'

def render(path, frame):
    s = bpy.context.scene; s.frame_set(frame); s.render.filepath = str(path); bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ jewellery
def cuban_link(m, a=1.0, b=0.62, r=0.30, twist=50, flat=0.40, name='link'):
    """One link of a cuban chain, long axis x. Filed flat on top and bottom, like the real thing."""
    n = 144; k = 48; t = np.linspace(0, 2 * np.pi, n, endpoint=False); s = lambda v, p: np.sign(v) * np.abs(v) ** p
    x, w = a * s(np.cos(t), 0.85), b * s(np.sin(t), 0.85); ph = rad(twist) * np.sin(np.pi / 2 * x / a)
    me = tube(np.stack([x, w * np.cos(ph), w * np.sin(ph) + 0.0], 1), r, m, True, k, name)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    z = co[:, 2]; e = 0.07; d = np.abs(z) - flat; co[:, 2] = np.sign(z) * (np.abs(z) - 0.95 * (d + np.sqrt(d * d + e * e)) / 2) # a soft edge instead of a hard cut
    me.vertices.foreach_set('co', co.ravel()); me.update(); return smooth(me, 180)

def frames_along(P, step, up=(0, 0, 1), start=0.0):
    """Places at equal distances along a line of points: position, tangent, up."""
    P = np.asarray(P, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)]); res = []
    d = start
    while d <= s[-1]:
        p = np.array([np.interp(d, s, P[:, i]) for i in range(3)]); q = np.array([np.interp(min(d + 0.02, s[-1]), s, P[:, i]) for i in range(3)]); o = np.array([np.interp(max(d - 0.02, 0), s, P[:, i]) for i in range(3)])
        x = Vector(q - o).normalized(); u = Vector(up); y = u.cross(x).normalized(); z = x.cross(y); res.append((Vector(p), Matrix((x, y, z)).transposed())); d += step
    return res

def chain(P, m, size=0.3, up=(0, 0, 1), parent=None, pitch=1.16, me=None, start=0.0):
    me = me or cuban_link(m); L = []
    for p, R in frames_along(P, size * pitch, up, start):
        o = obj(me, p, R.to_euler(), size, parent); L.append(o)
    return L
