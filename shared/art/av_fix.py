"""Überarbeitete Profilbilder (Wunschliste vom 26.12.): Drachenfeuer, Phönix, Donnergott, Hai, Pharao, Wolf, Fuchs, Herz, Wolke, Kaktus, Bubble Tea, Sushi."""
from run import *
from av_anim import *
from av_level import *
def halb(f, lo, hi, col=None): return S(f, col, lo, hi)
class Jet:
    """Feuerstrahl als leuchtende Fläche im Raum: beginnt im Rachen und wird von Kiefer und Zähnen richtig verdeckt.
       kopf = bewegtes Objekt, p/d = Ursprung und Richtung in dessen Koordinaten, on(t) = Stärke 0..1, lip = Anteil der Länge bis zu den Lippen"""
    n = 0
    def __init__(s, kopf, p, d, L, on, lip=.3, W=.62, stops=fx.FIRE, licht=None, w0=.05):
        s.k, s.p, s.d, s.L, s.on, s.lip, s.W, s.st, s.w0 = kopf, Vector(p), Vector(d).normalized(), L, on, lip, W, stops, w0; Jet.n += 1; s.H, s.B = 200, 280; kit.SC.render.use_persistent_data = False   # sonst bleibt das erste Flammenbild stehen
        s.im = bpy.data.images.new(f'jet{Jet.n}', s.B, s.H, alpha=True, float_buffer=True); s.im.colorspace_settings.name = 'Non-Color'
        me = pymesh([(0, -.75, 0), (1, -.75, 0), (1, .75, 0), (0, .75, 0)], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
        m = bpy.data.materials.new('jet'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N('ShaderNodeOutputMaterial'); mx = N('ShaderNodeMixShader'); e = N('ShaderNodeEmission'); tr = N('ShaderNodeBsdfTransparent'); tx = N('ShaderNodeTexImage'); tx.image = s.im; tx.extension = 'CLIP'
        nt.links.new(tx.outputs[0], e.inputs[0]); nt.links.new(tx.outputs[1], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
        s.o = addo('jet', me, None, smooth_=False); me.materials.append(m); s.o.rotation_mode = 'QUATERNION'; s.o.visible_shadow = False; s.l = lamp((0, 0, 0), .01, .15, '#ff7a2a'); s.E = licht or 40; A(s.go)
    def go(s, t):
        a = float(s.on(t)); s.o.hide_render = bool(a <= .002); s.l.data.energy = .01 + s.E * a; bpy.context.view_layer.update(); M_ = s.k.matrix_world; P = M_ @ s.p; d = (M_.to_3x3() @ s.d).normalized(); y = d.cross(Vector((0, -7, 0)) - P).normalized(); z = d.cross(y)
        s.o.matrix_world = Matrix.Translation(P) @ Matrix((d, y, z)).transposed().to_4x4() @ Matrix.Diagonal((s.L, s.L, 1, 1)); s.l.location = P + d * s.L * (s.lip + .12) + Vector((0, -.25, 0))
        if a <= .002: return
        u = (np.arange(s.B) + .5) / s.B; v = ((np.arange(s.H) + .5) / s.H - .5) * 1.5; U, V = np.meshgrid(u, v); w = s.w0 + s.W * np.clip(U - s.lip * .75, 0, 1) ** .85; f = fx.fbm(U * 3.2 - t * 12 + 40, V * 5 + 30, t * 3, (12, 64, 3), 5, 2); g = fx.fbm(U * 6 - t * 24 + 40, V * 9 + 30, t * 3 + .5, (24, 64, 3), 4, 8)
        r = a * 1.25; D = np.exp(-(np.abs(V + .10 * f * U) / w) ** 2 * 1.5) * smooth(0, .05, U) * smooth(r, r - .45, U + .15 * f) * (1.35 - .45 * U + f * 1.25 * smooth(.1, .5, U) + g * .55) * smooth(0, .25, a); D = np.clip(D * smooth(.72, .42, np.abs(V)) * smooth(1, .68, U), 0, 1.3)
        c = fx.ramp(D, s.st); al = smooth(.10, .42, D); px = np.dstack([c / np.maximum(al, .15)[..., None] * .9, al]).astype(np.float32); s.im.pixels.foreach_set(px.ravel()); s.im.update()

# ---------- Federn ----------
class Federn:
    """Sammelt gebogene Federn (Wurzel im Ursprung, Spitze +Z, Schauseite -Y) zu einem Netz mit Farbverlauf."""
    def __init__(s): s.v, s.f, s.c, s.n = [], [], [], 0
    def add(s, M, L, w, stops, bend=0., side=0., k=1., seed=0, nu=12, nv=6, spitz=1.):
        u = np.linspace(0, 1, nu); q = np.linspace(-1, 1, nv + 1); U, Q = np.meshgrid(u, q, indexing='ij'); rg = np.random.default_rng(seed)
        W = w * (np.sin(pi * np.clip(U, 0, 1) ** .72) ** .75 * (1 - .15 * U) * spitz + .10 * (1 - U)); fr = 1 + .10 * rg.normal(0, 1, U.shape) * (abs(Q) > .9) * (U > .3)
        X = Q * W * fr + side * L * U ** 2; Z = L * U - abs(Q) * W * .35; Y = bend * L * U ** 2 + .30 * W * Q ** 2 - .012 * (abs(Q) < .1)
        P = np.stack([X, Y, Z], -1).reshape(-1, 3); M = np.array(M); P = P @ M[:3, :3].T + M[:3, 3]; xs = [a for a, _ in stops]; cs = np.array([hexc(c)[:3] for _, c in stops]); g = np.clip(U + .06 * np.sin(abs(Q) * 9 + U * 20) * (1 - U), 0, 1).ravel()
        C_ = np.stack([np.interp(g, xs, cs[:, i]) for i in range(3)], 1) * (1 + .35 * (abs(Q) < .1).ravel()[:, None] - .18 * abs(Q).ravel()[:, None]) * k
        i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv), indexing='ij'); a = (i * (nv + 1) + j).ravel() + s.n; s.f.append(np.stack([a, a + 1, a + nv + 2, a + nv + 1], 1)); s.v.append(P); s.c.append(C_); s.n += len(P)
    def obj(s, m):
        v, f, c = np.concatenate(s.v), np.concatenate(s.f), np.concatenate(s.c); me = bpy.data.meshes.new('fed'); me.from_pydata(v.tolist(), [], f.tolist()); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); return addo('fed', me, m)
def gefieder(o, m, L, w, comb, dist, stops, lift=.25, lenf=None, keep=None, colk=.12, seed=1, bend=.05, spitz=1.):
    """Deckt einen Blob dachziegelartig mit Federn."""
    from scipy.spatial import cKDTree
    v, f, _ = BL[o.name]; rg = np.random.default_rng(seed); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; nr = np.cross(b - a, c - a); ar = np.linalg.norm(nr, axis=1); t = rg.choice(len(f), 26000, p=ar / ar.sum()); p = (a[t] + b[t] + c[t]) / 3; N = nr[t] / (ar[t][:, None] + 1e-12)
    if ((a - v.mean(0)) * nr).sum() < 0: N = -N
    if keep is not None: q = keep(p); p, N = p[q], N[q]
    tr = cKDTree(p); alive = np.ones(len(p), bool); F = Federn(); l_ = lenf(p) if lenf else np.ones(len(p))
    for i in range(len(p)):
        if not alive[i]: continue
        for j in tr.query_ball_point(p[i], dist * l_[i]): alive[j] = False
        cb = np.array(comb(p[i]) if callable(comb) else comb, float); T = cb - (cb @ N[i]) * N[i]; T /= np.linalg.norm(T) + 1e-9; z = T + lift * N[i] + rg.normal(0, .06, 3); z /= np.linalg.norm(z); y = -(N[i] - (N[i] @ z) * z); y /= np.linalg.norm(y); x = np.cross(y, z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p[i] - N[i] * .012
        F.add(M, L * l_[i] * rg.uniform(.85, 1.15), w * l_[i], stops(p[i]) if callable(stops) else stops, bend, 0, 1 + rg.normal(0, colk), i, 7, 4, spitz)
    return F.obj(m)

FM = lambda e: mat('gloss','@col',r=.34,coat=.35,em=e)
def phkopf(schopf=1.0):   # Adlerkopf mit Flammenschopf, schaut nach -Y
    sk=blob([E((0,.02,0),(.155,.2,.15),'#e03008'),E((0,-.13,-.015),(.11,.13,.105),'#ff8a14')],k=.08,res=.016); go=mat('gold','#ffb42a',r=.2)
    hf=gefieder(sk,FM(.2),.115,.034,(0,1,.12),.034,lambda p:((0,'#a01408'),(.5,'#ff5a0c'),(1,'#ffd84a')) if p[2]>-.03 else ((0,'#c82a08'),(.5,'#ff9a1a'),(1,'#fff0a8')),.16,keep=lambda p:(p[:,1]>-.2)&(np.linalg.norm(np.c_[np.abs(p[:,0])-.115,p[:,1]+.105,p[:,2]-.035],axis=1)>.062),bend=.0)
    bk=blob([C((0,-.2,-.005),(0,-.34,.0),.078,.052,'#ffa81a'),C((0,-.34,.0),(0,-.42,-.06),.052,.026,'#ffb52a'),C((0,-.42,-.06),(0,-.425,-.125),.024,.005,'#ff9a1a')],('gloss',dict(r=.18,sss=.2,coat=1)),k=.05,res=.01,sub=[E((s*.045,-.28,.035),(.012,.028,.012),'#5a1a04') for s in(-1,1)]); lj=blob([C((0,-.2,-.06),(0,-.345,-.072),.045,.018,'#e87a10')],('gloss',dict(r=.2)),res=.01)
    ey=[ball((s*.112,-.108,.036),(.034,.04,.038),mat('gloss','#ffb81a',em=1.3,r=.05)) for s in(-1,1)]+[ball((s*.139,-.124,.036),(.009,.0105,.027),mat('matte','#060001',r=.6),(0,0,s*30)) for s in(-1,1)]+[ball((s*.148,-.136,.05),.0065,mat('glow','#ffffff',em=6)) for s in(-1,1)]; br=[blob([C((s*.08,-.215,.045),(s*.15,-.02,.112),.030,.016,'#ff9a14')],('gloss',dict(r=.25)),res=.01) for s in(-1,1)]
    CR=[]
    for i in range(9):
        F=Federn(); a=(i-4)/4; F.add(np.eye(4),(.62-.16*abs(a)+.05*(i%2))*schopf,.05,((0,'#8a0a04'),(.4,'#e03004'),(.75,'#ff8a10'),(1,'#ffe884')),.35,.0,1,i,16,4); q=F.obj(FM(.35)); q.location=(.045*a,.03+.02*(i%3),.12); q.rotation_euler=(-.62-.16*(i%3),.42*a,0); CR.append((q,a,i))
    return G([sk,hf,bk,lj,*ey,*br,*[c[0] for c in CR]],(0,0,0)),CR
@item('avatar','d-phoenix',still=.1,bg=('#8a1408','#0a0106','smoke','#ff6a1a'),light=dict(rim='#ffb03a',rim2='#ff5a1a',key=.62,rimk=1.5,fill=.25),glow=.3,n=40,samples=24,post=lambda o,X,Y,t:phx2(o,X,Y,t))
def _():
    fm=lambda e:mat('gloss','@col',r=.34,coat=.35,em=e); G4=((0,'#5a0410'),(.35,'#c81408'),(.65,'#ff5a08'),(.88,'#ffb01e'),(1,'#fff0a0'))
    # Körper und Hals als S-Schwung, Kopf im Dreiviertelprofil
    bd=blob([E((.03,.05,-.78),(.31,.26,.4),'#b01208'),Pt([(.03,.02,-.55),(.1,.02,-.2),(.1,.02,.08),(.0,0,.3)],(.235,.165,.125,.125),'#b01208')],k=.16,res=.03); col=lambda p:((0,'#3a0208'),(.45,mixc('#a80c04','#ff6a08',float(np.clip(p[2]*1.1+.75,0,1)))),(.8,mixc('#ff5a08','#ffc21e',float(np.clip(p[2]*1.1+.65,0,1)))),(1,'#ffdc70'))
    bf=gefieder(bd,fm(.2),.2,.062,(.0,.1,-1),.062,col,.22,lenf=lambda p:np.clip(.62-.62*p[:,2],.55,1.15),keep=lambda p:(p[:,1]<.18)&(p[:,2]<.33)); bd.hide_render=True; b2=blob([E((.03,.05,-.78),(.3,.25,.39),'#7a0a08'),Pt([(.03,.02,-.55),(.1,.02,-.2),(.1,.02,.08),(.0,0,.3)],(.225,.155,.115,.115),'#7a0a08')],k=.16,res=.03)
    hd,CR=phkopf(); hd.location=(-.02,-.05,.36); hd.scale=(1.5,)*3
    # Schwingen: drei Lagen, jede Feder einzeln gelenkt
    W=[]
    for s in(-1,1):
        R=[]
        def reihe(n,L0,L1,w,y,a0,a1,p0,p1,g,em,bend):
            for i in range(n):
                u=i/(n-1); F=Federn(); F.add(np.eye(4),L0+(L1-L0)*math.sin(pi*(.15+.62*u)),w,g,bend,s*-.10,1+.08*(-1)**i,i+n,18,6); q=F.obj(fm(em)); p=[p0[k]+(p1[k]-p0[k])*u for k in range(3)]; q.location=(s*p[0],y+.012*i,p[2]+.10*math.sin(pi*u)); q.rotation_euler=(0,s*math.radians(a0+(a1-a0)*u),0); q['a']=q.rotation_euler[1]; q['u']=u; R.append(q)
        reihe(12,.62,1.08,.088,.24,128,6,(.12,0,-.5),(.6,0,.06),((0,'#1c0008'),(.35,'#5a0208'),(.66,'#c81a04'),(.86,'#ff7a0a'),(1,'#ffe070')),.42,.10)
        reihe(11,.36,.62,.07,.16,130,0,(.12,0,-.48),(.58,0,.1),((0,'#2a0208'),(.45,'#a00c04'),(.8,'#ff5a06'),(1,'#ffc83a')),.4,.08)
        reihe(10,.2,.36,.056,.08,130,-6,(.12,0,-.45),(.56,0,.13),((0,'#5a0408'),(.5,'#e03404'),(1,'#ffa41a')),.38,.06)
        w=G(R,(s*.12,.15,-.45)); W.append((s,w,R))
    g=G([bf,b2,hd,*[w for _,w,_ in W]],(0,0,0)); g.scale=(.98,)*3; lamp((-.25,-1.2,-.7),14,.5,'#ff8a2a')
    def an(t):
        for s,w,R in W:
            w.rotation_euler[1]=s*(.02-.17*sin(t)); w.rotation_euler[2]=s*.16*cos(t)
            for q in R: q.rotation_euler[1]=q['a']+s*.16*q['u']*sin(t-.12)*-1; q.rotation_euler[0]=.05*sin(2*t+q['u'])
        g.location[2]=.0+.035*sin(t+.25); hd.rotation_euler=(.05*sin(t+.1),.03*sin(t),-.92+.12*sin(t+.4))
        for q,a,i in CR: q.rotation_euler=(-.62-.16*(i%3)+.10*sin(2*t-i*.13),.42*a+.07*sin(2*t+i*.21),0)
    A(an)
def phx2(o,X,Y,t):
    s=X.shape[0]/256; a=np.clip(o['a'][...,0],0,1); f=fx.fire(X,Y+1,t,2.6,3,3); g=fx.gf(a,10*s); up=np.r_[g[int(14*s):],np.repeat(g[-1:],int(14*s),0)]; d=np.clip(up*.62+f*.95-.12,0,.8)*smooth(1.25,.7,Y); o['b']+=fx.ramp(d,fx.FIRE)*.62
    R=np.hypot(X,Y+.15); e=np.clip(fx.gf(a,4*s)*1.0*smooth(.5,.95,R)*smooth(-.75,-.1,Y)+f*.9-.42,0,.8); o['add']+=fx.ramp(e,fx.FIRE)*.8; o['add']+=fx.parts(X,Y,t,54,6,(.12,1),(.005,.015),('#ffd04a','#ff6a2a','#fff0a0'),.2,((-1,1),(-1.1,1.1)),2)

# ---------- Drachen: Feuer kommt aus dem Rachen ----------
def dkopf(c, d, bauch, sk, horn, auge, zahn='#fff4dc', zusatz=None, kamm='#ff8a2a'):   # Kopf Richtung -Y mit klappbarem Unterkiefer J
    sc = lambda P: -.010 * np.abs(np.sin(P[..., 0] * 24 + np.floor(P[..., 2] * 8.3) * 1.57) * np.sin(P[..., 2] * 26)) * smooth(-.62, -.3, P[..., 1]); iv = mat('gloss', zahn, r=.18); rot = '#7a0a12'
    hd = blob([E((0, .1, .2), (.33, .36, .29), c), C((0, -.08, .15), (0, -.78, .06), .235, .135, c), E((0, -.84, .07), (.165, .13, .095), c), *[E((s * .085, -.86, .145), (.07, .085, .055), c) for s in (-1, 1)], *[C((s * .1, -.56, .24), (s * .3, -.08, .37), .055, .085, c) for s in (-1, 1)], *[E((s * .27, .02, .0), (.14, .2, .2), c) for s in (-1, 1)]],
        sk, k=.085, disp=sc, res=.018, sm=1, sub=[Bx((0, -.62, -.13), (.5, .62, .105), .03, rot), *[E((s * .1, -.955, .15), (.03, .05, .026), '#2a0404') for s in (-1, 1)], *[E((s * .235, -.30, .235), (.085, .13, .062), '#1c0204', rot=(-12, s * -8, 0)) for s in (-1, 1)]])
    gm = ('gloss', dict(r=.16, sss=.35, coat=1)); ob = blob([Bx((0, -.5, -.03), (.115, .36, .035), .03, '#a81a22')], gm, res=.015)
    jw = blob([C((0, .02, -.12), (0, -.76, -.13), .185, .095, c), *[C((s * .2, .06, -.08), (s * .12, -.5, -.12), .10, .07, c) for s in (-1, 1)]], sk, k=.08, disp=sc, res=.018, sm=1, sub=[Bx((0, -.5, .035), (.5, .7, .115), .02, rot)], paint=[E((0, -.35, -.3), (.13, .6, .12), bauch)])
    zg = blob([Pt([(0, .0, -.09), (0, -.35, -.055), (0, -.62, -.06), (0, -.74, -.02)], (.085, .085, .06, .02), '#ff4a5a')], gm, res=.014, k=.04); zu = [cone((s * x, y, -.05), r_, l, iv, (0, s * -6, 0), bev=0) for s in (-1, 1) for x, y, r_, l in ((.07, -.77, .026, .16), (.115, -.62, .019, .09), (.13, -.49, .019, .085), (.145, -.36, .018, .08))]
    zo = [cone((s * x, y, -.07), r_, l, iv, (180, s * 5, 0), bev=0) for s in (-1, 1) for x, y, r_, l in ((.045, -.93, .018, .08), (.115, -.88, .032, .2), (.14, -.74, .021, .1), (.155, -.61, .021, .1), (.165, -.48, .02, .09), (.175, -.35, .018, .08))]
    kn = [cone((s * .15, -.02 - .15 * i, -.24 + .015 * i), .035, .13, iv, (155, s * -25, 0), bev=0) for s in (-1, 1) for i in range(3)] if zusatz != 'bart' else []
    J = G([jw, zg, *zu, *kn], (0, .06, -.08)); ey = [ball((s * .225, -.315, .235), (.068, .085, .062), mat('gloss', auge, em=1.7, r=.05)) for s in (-1, 1)]; sl = [ball((s * .283, -.355, .235), (.012, .02, .05), mat('matte', '#050001'), (0, 0, s * 28)) for s in (-1, 1)]; gl = [ball((s * .292, -.375, .262), .01, mat('glow', '#ffffff', em=6)) for s in (-1, 1)]; li = [blob([C((s * .11, -.55, .245), (s * .34, -.13, .355), .042, .05, d)], sk, res=.014) for s in (-1, 1)]
    Hn = [tube(spl(p, 14), [r0 - (r0 - .004) * (i / 13) ** 1.1 for i in range(14)], horn) for s in (-1, 1) for p, r0 in (([(s * .17, .16, .4), (s * .28, .42, .6), (s * .36, .72, .68), (s * .34, .98, .86)], .095), ([(s * .3, .18, .14), (s * .44, .42, .2), (s * .5, .62, .34)], .062), ([(s * .3, .18, -.06), (s * .42, .38, -.1), (s * .5, .54, -.02)], .05))]
    ka = [cone((0, .02 + .16 * i + .05 * (i > 2), .5 - .02 * i ** 1.9), .05 + .012 * min(i, 3), .2 + .05 * min(i, 3), mat('gloss', kamm, r=.25), (-28 - 17 * i, 0, 0), bev=0) for i in range(6)]
    return G([hd, ob, J, *zo, *ey, *sl, *gl, *li, *Hn, *ka[:3]], (0, .3, 0)), J, ka
def drache(c, d, bauch, sk, horn, stops, auge, zahn='#fff4dc', dreh=-1.0, L=1.6, on=None, feuer=fx.FIRE, zusatz=None, sfx=dict(r=.3), kamm='#ff8a2a', gross=.92, ort=(.20, .1, -.04), licht=40):
    """Drachenkopf Richtung -Y; Unterkiefer klappt am Gelenk, der Strahl startet zwischen den Kiefern im Schlund."""
    K, J, ka = dkopf(c, d, bauch, sk, horn, auge, zahn, zusatz, kamm)
    nk = blob([Pt([(0, .16, .16), (0, .42, -.05), (0, .5, -.45), (0, .32, -1.0)], (.27, .28, .31, .4), c)], sk, k=.1, res=.03, paint=[S(lambda P: P[..., 1] - .26 + .2 * np.clip(-P[..., 2] - .2, 0, 1) + .9 * np.abs(P[..., 0]), bauch, (0,) * 3, (1,) * 3)], edge=.04)
    sf = gefieder(nk, mat(sk[0], '@col', **sk[1]), .17, .085, (0, .15, -1), .078, stops, .1, keep=lambda p: (p[:, 1] - .2 + .2 * np.clip(-p[:, 2] - .2, 0, 1) + .9 * np.abs(p[:, 0]) > 0), bend=.0, spitz=.9)
    al = G([K, nk, sf, *ka[3:]], (0, 0, 0)); al.scale = (gross,) * 3; al.location = ort
    def an(t):
        a = on(t); h = smooth(.08, .3, t) * (1 - smooth(.3, .42, t)); J.rotation_euler[0] = .10 + .03 * sin(2 * t) + .50 * a + .10 * h; K.rotation_euler[0] = -.13 * a + .12 * h + .02 * sin(t); K.location[1] = .3 + .06 * h - .05 * a + .008 * sin(9 * t) * a; al.rotation_euler[2] = dreh + .06 * sin(t)
    A(an); Jet(K, (0, -.28, -.13), (0, -1, -.27), L, on, lip=.5, W=.72, stops=feuer, licht=licht, w0=.05); return al, K, J
AN = lambda t: smooth(.32, .42, t) * (1 - smooth(.76, .88, t))
def funken(o, X, Y, t, c=('#ffb04a', '#ff5a2a'), n=30): o['add'] += fx.parts(X, Y, t, n, 6, (-.2, 1), (.005, .014), c, .15, ((-1, 1), (-1.1, 1.1)), 1.8)
@item('avatar','m-dragon',still=.6,bg=('#a81a10','#120208','smoke','#ff7a2a'),light=dict(rim='#ffb04a',rim2='#ff4a3a',key=.85,rimk=1.5),glow=.35,n=40,samples=24,post=lambda o,X,Y,t:funken(o,X,Y,t))
def _():
    drache('#c01424','#6a0616','#ffb45a',('gloss',dict(r=.28,sss=.08,coat=.6)),mat('gloss','#2a1c20',r=.25),((0,'#3a020a'),(.5,'#a80e1e'),(.85,'#e02a30'),(1,'#ff7a4a')),'#ffc81a',on=AN)
@item('avatar','lv-dragon',still=.6,bg=('#7a1206','#0a0203','rays+smoke','#ffb02a'),light=dict(rim='#ffe08a',rim2='#ff6a2a',key=1.0,rimk=1.4,fill=.8),glow=.3,n=40,samples=24,post=lambda o,X,Y,t:funken(o,X,Y,t,('#ffe07a','#ff9a2a'),40))
def _():
    al,K,J=drache('#ffae22','#ffcf5a','#fff0b8',('gold',dict(r=.26)),mat('gloss','#fff0cc',r=.2),((0,'#7a3a04'),(.5,'#f09a14'),(.85,'#ffc83a'),(1,'#fff0a0')),'#e01000',on=AN,zusatz='bart',kamm='#e81a1a',dreh=-.92)
    go=mat('gold','#ffd86a',r=.15); W=[]
    for s in(-1,1): q=tube(spl([(s*.14,-.93,.08),(s*.34,-1.08,.0),(s*.5,-.9,.2),(s*.72,-.98,.12)],18),[.026-.0013*i for i in range(18)],go); g_=G([q],(s*.14,-.93,.08)); sway(g_,10,1,.3*(s>0)); g_.parent=K; g_.matrix_parent_inverse=Matrix.Translation((0,.3,0)).inverted(); W.append(g_)

# ---------- Hai ----------
@item('avatar','k-shark',still=.5,bg=('#1a9af0','#01143a','rays','#7ad8ff'),light=dict(rim='#a8f0ff',rim2='#5a9aff',key=1.05,rimk=1.5,fill=.6),n=40,samples=24,post=lambda o,X,Y,t:tiefe(o,X,Y,t))
def _():
    c='#4f7396'; w='#eaf2f8'; sk=('gloss',dict(r=.32,sss=.12,coat=.55,bump=.12,bscale=60))
    # stromlinienförmig: spitze Schnauze oben, Maul darunter, Körper nach hinten
    kp=[C((0,-.98,.20),(0,-.45,.14),.075,.30,c),E((0,-.25,.08),(.44,.52,.36),c),C((0,.1,.06),(0,1.1,.0),.44,.36,c),C((0,1.1,.0),(0,2.5,.05),.36,.07,c)]
    bauch=S(lambda P:P[...,2]-(.0+.16*np.clip((P[...,1]+.9),0,.5)-.10*np.clip(P[...,1]+.2,0,1))-.012*np.sin(P[...,1]*14),w,(0,)*3,(1,)*3)
    b=blob(kp,sk,k=.2,res=.022,paint=[bauch,*[S(lambda P,i=i:np.maximum(np.abs(P[...,1]-.22-.11*i-.25*(P[...,2]))-.013,np.abs(P[...,2]-.02)-.15+.012*i),'#1c2c3e',(0,)*3,(1,)*3) for i in range(5)]],edge=.012,sub=[E((0,-.52,-.12),(.29,.40,.15),'#8a1626'),*[E((s*.075,-.93,.165),(.022,.035,.014),'#152433') for s in(-1,1)]])
    ra=blob([E((0,-.36,-.10),(.26,.32,.17),'#5a0a18')],('gloss',dict(r=.2,sss=.3)),res=.02)
    jw=blob([S(lambda P:np.maximum(E((0,-.36,-.16),(.315,.44,.21)).f(P),P[...,2]+.17-.10*np.clip(-P[...,1]-.45,0,1)),w,(-.34,-.84,-.4),(.34,.1,-.05))],sk,k=.05,res=.018,sub=[E((0,-.42,-.12),(.235,.34,.13),'#a81e30')]); zg=blob([E((0,-.42,-.235),(.13,.26,.05),'#ff6a78')],('gloss',dict(r=.15,sss=.4)),res=.018)
    zm=mat('gloss','#ffffff',r=.1); 
    def zahn(x,y,z,h,br,auf,a): 
        v=[(-br,0,0),(br,0,0),(0,.0,h),(0,br*.7,0),(0,-br*.55,h*.25)]; f=[(0,4,2),(4,1,2),(1,3,2),(3,0,2),(0,1,4),(0,3,1)]; q=addo('z',pymesh(v,f),zm,(x,y,z),(0 if auf else 180,0,0),smooth_=False); q.rotation_euler[2]=a if auf else -a; return q
    ob=[];un=[]
    for i in range(15): a=-1.32+2.64*i/14; x=.262*math.sin(a); y=-.50-.325*math.cos(a); ob.append(zahn(x,y,-.035+.035*math.cos(a),.135 if i%2==0 else .10,.036,False,a))
    for i in range(12): a=-1.2+2.4*i/11; x=.262*math.sin(a); y=-.40-.385*math.cos(a); un.append(zahn(x,y,-.185+.045*max(0,math.cos(a)),.11 if i%2 else .085,.032,True,a))
    J=G([jw,zg,*un],(0,.0,-.12)); ey=[ball((s*.286,-.60,.205),(.064,.080,.070),mat('gloss','#05070c',r=.03)) for s in(-1,1)]+[ball((s*.318,-.655,.236),.014,mat('glow','#ffffff',em=6)) for s in(-1,1)]+[torus((s*.290,-.60,.205),.070,.014,mat('gloss','#2e4862'),(90,0,s*58),a=40,b=10) for s in(-1,1)]; br=[blob([C((s*.21,-.77,.262),(s*.36,-.46,.300),.034,.03,'#3d5c7a')],sk,res=.014) for s in(-1,1)]
    def flosse(pts,d=.035): return plate(spl(pts,40,True),d,mat('gloss',c,r=.35,bump=.1,bscale=40),(0,0,0),(90,0,0),.028)
    rf=G([flosse([(-.34,0),(-.12,.34),(.16,.60),(.22,.52),(.15,.26),(.24,0)])]); rf.location=(0,.55,.36); rf.rotation_euler=(0,0,pi/2)
    pf=[]
    for s in(-1,1): q=G([flosse([(0,.16),(.36,.06),(.74,-.18),(.70,-.25),(.36,-.17),(0,-.16)])]); q.scale=(s,1,1); q.location=(s*.36,.28,-.12); q.rotation_euler=(.35,s*.28,s*.25); pf.append((q,s))
    sf=G([flosse([(-.1,0),(.02,.42),(.22,.78),(.30,.74),(.2,.3),(.16,0),(.22,-.26),(.26,-.48),(.18,-.50),(0,-.25)])]); sf.location=(0,2.4,.08); sf.rotation_euler=(0,0,pi/2)
    kf=G([b,ra,J,*ob,*ey,*br,rf,*[q for q,_ in pf],sf],(0,.4,0)); 
    def an(t):
        k=pulse(t,.5,.17); J.rotation_euler[0]=.30+.10*sin(t)*0+.30*k; kf.rotation_euler=(.10-.16*k,.05*sin(t),.70+.10*sin(t)*(1-.4*k)); kf.location=(-.32+.02*k,.62-.62*k,-.02+.035*sin(2*t)+.03*k); sf.rotation_euler[2]=pi/2+.30*sin(2*t)
        for q,s in pf: q.rotation_euler[1]=s*(.26+.13*sin(2*t+.2))
    A(an); lamp((0,-1.9,-.7),16,.4,'#bfe8ff')
def tiefe(o,X,Y,t):
    o['add']+=bubbles(X,Y,t,15,8,.5); n=np.abs(fx.fbm(X*2.6+20,Y*2.6-t*2+20,t*3,(64,2*2,3),3,4)); ca=np.exp(-(n/.06)**2)*smooth(-.1,.9,Y); o['c']*=1+.22*ca[...,None]; o['b']+=(ca*.10)[...,None]*fx.H('#bff2ff')

# ---------- Pharao: Goldmaske ----------
@item('avatar','k-pharao',bg=('#1a5ac0','#05062a','rays+stars','#ffd86a'),light=dict(rim='#ffe8a8',rim2='#5ad8ff',key=1.05,rimk=1.4,fill=.75),glow=.35,n=40,samples=24,post=lambda o,X,Y,t:fx.add_glints(o['add'],X,Y,t,[(-.42,.55,.32,.1),(.02,.86,.3,.45),(.5,-.2,.26,.75)],'#fff4c0',1.3))
def _():
    g_='#ffb63a'; bl='#0f2fb8'; go=('gold',dict(r=.24)); lap=mat('gloss',bl,r=.12)
    # Gesicht
    f=blob([E((0,-.04,.04),(.30,.33,.36),g_),E((0,-.10,-.17),(.235,.27,.22),g_),C((0,-.345,.13),(0,-.43,-.03),.028,.046,g_),*[E((s*.036,-.385,-.04),(.036,.045,.03),g_) for s in(-1,1)],*[E((s*.155,-.27,-.05),(.10,.09,.09),g_) for s in(-1,1)],E((0,-.33,-.285),(.085,.075,.055),g_),
        E((0,-.352,-.152),(.078,.05,.021),g_,k=.02),E((0,-.35,-.198),(.066,.05,.024),g_,k=.02),*[C((s*.07,-.345,.165),(s*.25,-.23,.17),.03,.022,g_) for s in(-1,1)],C((0,.0,-.2),(0,.04,-.75),.17,.21,g_)],go,k=.055,res=.0135,sub=[E((s*.145,-.37,.075),(.092,.055,.044),g_,rot=(0,s*-4,s*18)) for s in(-1,1)],sm=2)
    # Nemes-Kopftuch: geschlossene Schale, fällt glatt auf die Schultern
    def tuch(P):
        x,y,z=P[...,0],P[...,1],P[...,2]; q=np.clip((.32-z)/1.25,0,1); br=.40+.36*q**.8+.0*x; ku=E((0,.04,.17),(.43,.41,.44)).f(P)
        la=np.maximum(np.maximum(np.abs(x)-br,np.abs(y+.02+.10*q-.10)-.20+.05*q),np.maximum(z-.24,-.80-z)); return smin(ku,la,.10)
    st=S(lambda P:np.where(P[...,2]>.20,np.abs((np.hypot(P[...,0]*.9,(P[...,2]-.60)*1.0)*8.2+.35)%1-.5)-.27,np.abs((P[...,2]*8.2-np.abs(P[...,0])*1.5)%1-.5)-.27)/8.2,bl,(0,)*3,(1,)*3)
    nm=blob([S(tuch,g_,(-.80,-.45,-.84),(.80,.50,.64))],('gloss',dict(r=.16,met=.75,coat=.6)),res=.0115,paint=[st],edge=.007,sm=1,sub=[S(lambda P:np.maximum(np.maximum(np.hypot(P[...,0]/.305,(P[...,2]+.02)/.375)-1,-P[...,2]-.9)*.3,P[...,1]+.02),g_,(0,)*3,(1,)*3),S(lambda P:np.maximum(np.maximum(np.abs(P[...,0])-.24+.05*np.clip(-P[...,2]-.3,0,1),P[...,2]+.10),P[...,1]+.0),g_,(0,)*3,(1,)*3)])
    sb=tube([(.335*math.sin(a),-.315+.24*(1-math.cos(a))+.02,.285+.055*math.cos(a)) for a in np.linspace(-1.35,1.35,21)],.034,mat('gold','#ffd46a',r=.12)); oh=[blob([E((s*.315,-.10,.01),(.03,.055,.095),g_),E((s*.32,-.12,-.07),(.026,.035,.035),g_)],go,k=.03,res=.011) for s in(-1,1)]
    e=[]
    for s in(-1,1):
        e+=[blob([E((s*.143,-.30,.075),(.078,.048,.034),'#fbfdff',rot=(0,s*-4,s*20))],('gloss',dict(r=.06)),res=.009),ball((s*.138,-.342,.077),(.030,.014,.032),mat('gloss','#0a0c14',r=.03)),ball((s*.128,-.356,.090),.007,mat('glow','#ffffff',em=5))]
        ob=[(s*.055,-.355,.058),(s*.10,-.366,.108),(s*.155,-.355,.118),(s*.21,-.318,.088),(s*.25,-.272,.055),(s*.315,-.19,.045)]; un=[(s*.055,-.355,.058),(s*.10,-.358,.040),(s*.16,-.345,.036),(s*.215,-.31,.05),(s*.25,-.272,.055)]
        e+=[tube(spl(ob,18),[.010,.013,.0145,.0155,.016,.016,.016,.016,.016,.016,.016,.016,.016,.016,.016,.015,.014,.012],lap),tube(spl(un,14),.0115,lap),tube(spl([(s*.05,-.375,.175),(s*.12,-.372,.215),(s*.2,-.325,.212),(s*.285,-.235,.165)],16),[.013,.017,.019,.020,.020,.020,.020,.019,.019,.018,.017,.016,.014,.012,.010,.007],lap)]
    ba=G([lathe(spl([(.0,.0),(.062,-.0),(.058,-.12),(.052,-.26),(.056,-.34),(.045,-.40),(.0,-.41)],30),mat('gold','#ffb63a',r=.2),wob=lambda a,z:1+.05*math.sin(a*6+z*60)),*[torus((0,0,-.05-.062*i),.060-.0015*i,.011,lap,(0,0,0),a=40,b=10) for i in range(5)]]); ba.location=(0,-.355,-.325); ba.rotation_euler=(-.10,0,0)
    # Kobra und Geier auf der Stirn
    ur=G([tube(spl([(0,-.30,.33),(0,-.42,.36),(0,-.385,.45),(0,-.44,.55),(0,-.50,.575),(0,-.54,.55)],18),[.024,.027,.03,.034,.04,.048,.057,.064,.066,.062,.055,.047,.042,.04,.038,.034,.026,.012],mat('gold','#ffd05a',r=.16)),plate(spl([(0,-.09),(.075,.0),(.06,.10),(0,.14),(-.06,.10),(-.075,0)],30,True),.012,lap,(0,-.415,.47),(78,0,0),.006),*[ball((s*.028,-.525,.585),.011,mat('glow','#ff2a3a',em=5)) for s in(-1,1)]])
    kr=[torus((0,.06,-.80-.085*i),.44+.10*i,.046,(lap,mat('gold','#ffb63a',r=.18),mat('gloss','#12b8a8',r=.12),mat('gloss','#d81e30',r=.12),mat('gold','#ffb63a',r=.18))[i],(14,0,0),sc=(1,.72,1)) for i in range(5)]
    g=G([f,nm,sb,*oh,*e,ba,ur],(0,.1,-.5)); g.location=(0,.1,-.44); g.scale=(1.14,)*3; G(kr); gl=[q.data.materials[0] for q in e if 0]
    A(lambda t:(g.rotation_euler.__setitem__(2,.34*sin(t)),g.rotation_euler.__setitem__(0,.03*sin(2*t)))); li=area((-3,-3.4,1.2),e=140,size=.7,col='#fff6d8'); A(lambda t:li.location.__setitem__(0,-3*math.cos(tau*t)))

# ---------- Wolf und Fuchs ----------
def hund(schn, dick, kopf, aug, ar, augm, alm, tilt, iris, ps, haut, farbe, L, n, em=0, w=.0042, nase='#0d0a0c', ang=.8, lidc='#1a1014', blink=.8, wange=1.0, kurz=.2, sitz=.62, backe=1.0):
    """Hundekopf Richtung -Y: Auge sitzt in einer Mandelhöhle, Fell kurz im Gesicht, lang an den Wangen."""
    nx = np.array((0, -schn, -.10)); ax, ay, az = aug
    h = blob([E((0, .06, .13), kopf, haut), C((0, -.26, .0), (0, -schn + .10, -.085), dick, dick * .56, haut), *[E((s * .24, -.04, -.12), (.21 * backe, .26 * backe, .23 * backe), haut) for s in (-1, 1)], *[C((s * ax * .55, ay - .02, az + alm[1] * 1.7), (s * ax * 1.45, ay + .12, az + alm[1] * 1.9), .06, .05, haut) for s in (-1, 1)]], k=.16, res=.02,
        sub=[E((s * ax, ay - .10, az), (alm[0], .22, alm[1]), '#0c0608', rot=(0, s * tilt, s * 14)) for s in (-1, 1)])
    def lenf(p):
        d = np.linalg.norm(p - nx, axis=1); f = kurz + (1 - kurz) * smooth(.35, .95, d) ** 1.2; f *= 1 + wange * .8 * smooth(.26, .42, np.abs(p[:, 0])) * smooth(.2, -.1, p[:, 2]); e = np.min([np.hypot((p[:, 0] - s * ax) / alm[0], (p[:, 2] - az) / alm[1]) + 3 * (p[:, 1] > ay + .22) for s in (-1, 1)], 0); f *= smooth(.95, 1.9, e) * .85 + .15 * (e > 1.02); return f * smooth(.075, .14, d)
    def comb(p): q = p - np.array((0, -schn - .1, .05)); q /= np.linalg.norm(q, axis=1)[:, None]; q[:, 0] *= 1.3; q[:, 2] -= .25 * smooth(.1, -.2, p[:, 2]); return q * 1.35
    fur(h, n, L, lenf=lenf, combf=comb, w=w, jit=.22, colf=farbe, cvar=.10); ey = [eye(s * ax, ay + ar * sitz, az, ar, iris=iris, pupil='round', ps=ps, ir=ang, look=(-s * 3, -2), lid=.0, lidc=mat('matte', lidc, r=.8), tilt=s * tilt * .4, em=em, white='#f4f0ea', hl=1.15) for s in (-1, 1)]
    nz = nose((0, -schn - .015, -.055), (dick * .46, dick * .36, dick * .33), nase)
    def zu(b):   # 0 offen … 1 zu; Glanzlichter verschwinden unter dem Lid
        for e in ey:
            e.set(1.03 * b - .05)
            for q in e.g.children:
                if q.data.materials and q.data.materials[0].name.startswith('glow'): q.hide_render = bool(b > .25)
    return h, ey, nz, zu
def mix3(c, col, m): return c + (np.array(hexc(col)[:3]) - c) * np.clip(m, 0, 1)[:, None]
@item('avatar','d-wolf',still=.05,bg=lambda N,t:wolfbg2(N,t),light=dict(rim='#dbe8ff',rim2='#8ab8ff',key=.95,rimk=2.2,fill=.6,warm='#dfe8ff'),glow=.35,n=44,samples=24,post=lambda o,X,Y,t:heul(o,X,Y,t))
def _():
    ax,ay,az=.180,-.345,.135
    def fb(p,c):
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; k=mix3(np.tile(np.array(hexc('#5c6884')[:3]),(len(p),1)),'#262d42',smooth(.12,.34,z)*smooth(.26,.02,x)*.9+smooth(.05,.35,y)*.4)
        k=mix3(k,'#e9eef8',smooth(.04,-.10,z-.35*np.clip(-y-.3,0,1)*0+(-.10)*smooth(-.2,-.6,y))*.98); k=mix3(k,'#f2f5fc',np.exp(-((x-.125)/.055)**2-((z-.245)/.035)**2)*(y<-.1)*.95); k=mix3(k,'#3a435c',smooth(.075,.03,x)*smooth(-.25,-.42,y)*smooth(-.09,-.02,z)*.85); k=mix3(k,'#1a1f30',np.exp(-((x-ax-.075)/.075)**2-((z-az-.025)/.03)**2)*(y<.05)*.8); k=mix3(k,'#4a5672',smooth(.30,.42,x)*smooth(-.25,.05,z)*.6); return k
    h,ey,nz,zu_=hund(1.0,.175,(.37,.38,.33),(ax,ay,az),.10,None,(.086,.045),-24,'#ffc02a',.34,'#3a4258',fb,.17,62000,em=1.1,w=.0046,lidc='#39435c',ang=.90,wange=.35,sitz=.45,backe=.86)
    ob=G([],(0,0,0)); jw=blob([C((0,-.22,-.19),(0,-.83,-.165),.10,.058,'#e9eef8')],res=.018,sub=[E((0,-.52,-.09),(.075,.34,.05),'#6a1420')]); jf=fur(jw,9000,.05,(0,.6,-.4),w=.0042); zu=blob([E((0,-.5,-.125),(.05,.24,.022),'#d8566a')],('gloss',{}),res=.012); zz=[cone((s*.045,-.80,-.11),.015,.085,mat('gloss','#fffdf2'),bev=0) for s in(-1,1)]; J=G([jw,zu,*zz],(0,-.16,-.16))
    oz=[cone((s*x,y,-.155),r_,l,mat('gloss','#fffdf2'),(180,0,0),bev=0) for s in(-1,1) for x,y,r_,l in((.058,-.86,.019,.11),(.03,-.915,.010,.045),(.08,-.73,.012,.05))]
    er=[ear(s,(.255,.08,.36),(.335,.06,.80),.155,.03,'#5c6884','#b09aa6',.085,9000,tipc='#1c2234',deg=9,sub=(.085,.12,.20)) for s in(-1,1)]
    K=G([h,nz,J,*oz,*er]+all_objs(ey),(0,.22,-.12)); br=blob([E((0,.22,-.62),(.46,.36,.42),'#8792ad'),E((0,.3,-1.1),(.66,.45,.5),'#5c6884')],k=.2,res=.035,paint=[E((0,-.2,-.75),(.24,.4,.5),'#eef2fb')],edge=.1); fur(br,34000,.26,(0,.1,-1.5),w=.0052,jit=.3)
    def an(t):
        hl=smooth(.30,.46,t)*(1-smooth(.80,.95,t)); K.rotation_euler=(-.10-.86*hl+.02*sin(6*t)*hl,.0,-.66-.40*hl+.05*sin(t)); K.location=(.10,.22,-.28-.08*hl); J.rotation_euler[0]=.04+.42*hl+.03*sin(8*t)*hl
        b=max(pulse(t,.17,.045),smooth(.33,.43,t)*(1-smooth(.84,.95,t))); zu_(b)
    A(an); flaum(.10)
def wolfbg2(N,t):
    X,Y=fx.grid(N); b=fx.back(N,t,'#223a92','#030614','stars','#cfe0ff'); mx,my,R=-.18,.34,.60; d=np.hypot(X-mx,Y-my); hl=smooth(.30,.5,t)*(1-smooth(.8,.97,t)); n=fx.fbm(X*2.4+20,Y*2.4+20,0*X,(64,64,64),5,3); m=smooth(R,R-.012,d)[...,None]
    b=b+(np.exp(-(np.maximum(d-R,0)/.28)**1.2)*(1-m[...,0])*(.55+.55*hl))[...,None]*fx.H('#8ab0ff'); b=b*(1-m)+m*(fx.H('#eef2ff')*(1.0+.35*hl-.42*smooth(.0,.35,n)[...])[...,None]*(1-.22*(d/R)**2)[...,None]) if np.ndim(n) else b
    for i,(yy,c,s) in enumerate(((-.45,'#16224e',2.2),(-.62,'#0a1130',3.1))): h=yy+.17*(1-2*np.abs(((X*s*2.5+i*.37)%1)-.5))+.06*np.sin(X*3+i); q=smooth(.01,-.01,Y-h)[...,None]; b=b*(1-q)+q*fx.H(c)
    f=np.clip(fx.fbm(X*1.2+t*2+20,Y*3+20,t*2,(64,64,2),4,6)+.35,0,1)*np.exp(-((Y+.62)/.25)**2); return b+(f*.4)[...,None]*fx.H('#8aa0e0')
def heul(o,X,Y,t):
    hl=smooth(.42,.5,t)*(1-smooth(.78,.86,t))
    if hl>0:   # Schallringe und Atem steigen aus der Schnauze zum Mond
        x0,y0=-.42,.44
        for i in range(3): u=(t*6+i/3)%1; d=np.hypot(X-x0,Y-y0); c=(X-x0)*-.45+(Y-y0)*.89; o['add']+=(np.exp(-((d-.08-.42*u)/.012)**2)*smooth(.72,.92,c/np.maximum(d,1e-3))*(1-u)*hl*.55)[...,None]*fx.H('#cfe0ff')
    o['add']+=fx.parts(X,Y,t,30,3,(.2,-1),(.006,.016),('#dfe8ff',),k=.7)
@item('avatar','s-fox',still=.05,bg=('#ffb35a','#8a1e0a','rad+bokeh','#ffe9b0'),light=dict(rim='#ffd9a0',rim2='#ff7a5a',key=1.0,rimk=1.4),glow=.3,n=40,samples=24)
def _():
    ax,ay,az=.225,-.33,.07
    def fb(p,c):
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; k=mix3(np.tile(np.array(hexc('#ff7210')[:3]),(len(p),1)),'#d84a08',smooth(.15,.5,z)*.45+smooth(.0,.4,y)*.35)
        ln=-.035-.05*smooth(.15,.40,x)+.10*smooth(.17,.34,x)*0-.03*smooth(-.3,-.7,y); k=mix3(k,'#fff8ee',smooth(.022,-.022,z-ln)); k=mix3(k,'#fff3e2',np.exp(-((x-.17)/.05)**2-((z-.245)/.026)**2)*(y<-.05)*.75); k=mix3(k,'#ff8a2a',smooth(.07,.02,x)*smooth(-.1,-.4,y)*smooth(.0,.05,z)*.5); return k
    h,ey,nz,zu_=hund(.80,.15,(.41,.39,.35),(ax,ay,az),.142,None,(.112,.096),-14,'#ffa01e',.50,'#ff7210',fb,.13,66000,w=.0040,em=.35,ang=.93,wange=1.0,kurz=.22,sitz=.86,lidc='#f56a14',nase='#1a0d0c')
    m=[tube(spl([(0,-.80,-.115),(0,-.79,-.15),(s*.045,-.755,-.178),(s*.105,-.65,-.165),(s*.15,-.53,-.115)],18),[.0085]*14+[.008,.007,.005,.003],mat('matte','#3a140c')) for s in(-1,1)]
    er=[ear(s,(.27,.08,.36),(.42,.05,.90),.19,.03,'#ff7210','#ffe6d0',.075,10000,tipc='#2a120e',deg=13,at=.42,sub=(.105,.14,.25)) for s in(-1,1)]
    K=G([h,nz,*m,*er]+all_objs(ey),(0,.1,-.35)); br=blob([E((0,.16,-.80),(.40,.34,.40),'#ff7210')],k=.2,res=.03,paint=[E((0,-.14,-.72),(.27,.36,.40),'#fff8ee')],edge=.05); fur(br,26000,.17,(0,.1,-1.3),w=.0045)
    sw=blob([Pt([(.25,.5,-1.0),(.72,.5,-.75),(.80,.5,-.25),(.62,.5,.12)],(.12,.20,.21,.05),'#ff7210')],k=.05,res=.03,paint=[E((.68,.5,.10),(.3,.4,.22),'#fff8ee')],edge=.05); fur(sw,22000,.17,combf=lambda p:np.c_[-.3*np.ones(len(p)),np.zeros(len(p)),1.3*np.ones(len(p))],w=.0045); sg=G([sw],(.25,.5,-1.0)); sway(sg,8,2,.2)
    def an(t): K.rotation_euler=(.03+.03*sin(2*t),.13*sin(t),-.34+.20*sin(t+.12)); K.location=(.02,.1,-.46+.018*sin(2*t)); zu_(max(pulse(t,.30,.045),pulse(t,.39,.045)))
    A(an); flaum(.16)

# ---------- Donnergott: Sturmtitan aus Gewitterstein ----------
def risse(o, col='#7ae0ff', skala=2.6, breit=.035, k=9):
    """Leuchtende Blitzadern auf einem Blob; Stärke über Rückgabe steuerbar."""
    m = o.data.materials[0]; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; tc = N('ShaderNodeTexCoord'); ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3.5; ns.inputs['Detail'].default_value = 4; ad = N('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (.35,) * 3
    vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = skala; r = N('ShaderNodeMapRange'); r.inputs[1].default_value = breit; r.inputs[2].default_value = 0; r.inputs[3].default_value = 0; r.inputs[4].default_value = 1; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k
    nt.links.new(tc.outputs['Object'], ad.inputs[2]); nt.links.new(ns.outputs['Color'], ad.inputs[0]); nt.links.new(tc.outputs['Object'], ns.inputs['Vector']); nt.links.new(ad.outputs[0], vo.inputs['Vector']); nt.links.new(vo.outputs['Distance'], r.inputs[0]); nt.links.new(r.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = hexc(col); return mu.inputs[1]
@item('avatar','lv-thunder',still=.12,bg=('#1c3a9a','#02040f','smoke','#6a9aff'),light=dict(rim='#8ad8ff',rim2='#5a8aff',key=.75,rimk=2.6,fill=.45,warm='#e6eeff'),glow=.55,n=40,samples=24,post=lambda o,X,Y,t:donner(o,X,Y,t))
def _():
    st='#62749f'; ms=('gloss',dict(r=.42,coat=.25,bump=.45,bscale=9)); fels=lambda P:.012*fx.fbm(P[...,0]*5+30,P[...,1]*5+30,P[...,2]*5+30,(64,64,64),3)
    kf=blob([E((0,.0,.12),(.315,.34,.36),st),E((0,-.10,-.14),(.255,.27,.20),st),C((0,-.335,.10),(0,-.42,-.03),.034,.055,st),*[E((s*.042,-.375,-.035),(.04,.045,.032),st) for s in(-1,1)],*[C((s*.05,-.345,.175),(s*.26,-.22,.225),.052,.042,st) for s in(-1,1)],*[E((s*.175,-.235,-.02),(.10,.10,.062),st) for s in(-1,1)],E((0,-.315,-.30),(.115,.085,.07),st),*[C((s*.25,-.02,-.12),(s*.10,-.26,-.30),.075,.075,st) for s in(-1,1)],E((0,-.345,-.145),(.095,.05,.02),st,k=.02),E((0,-.340,-.200),(.08,.05,.024),st,k=.02),C((0,.05,-.2),(0,.08,-.7),.21,.27,st)],ms,k=.06,res=.0145,disp=fels,sm=1,sub=[E((s*.145,-.36,.095),(.085,.085,.040),'#04060e',rot=(0,s*14,s*18)) for s in(-1,1)])
    ko=blob([E((0,.14,-.86),(.50,.34,.34),st),*[E((s*.60,.10,-.88),(.32,.30,.30),st) for s in(-1,1)],*[E((s*.24,-.13,-.92),(.27,.16,.22),st) for s in(-1,1)]],('gloss',dict(r=.42,coat=.25,bump=.45,bscale=9.01)),k=.10,res=.026,disp=fels); r1=risse(kf,skala=1.9,breit=.013,k=6); r2=risse(ko,skala=2.6,breit=.03,k=7)
    au=[blob([E((s*.147,-.285,.095),(.080,.05,.036),'#d8f8ff',rot=(0,s*14,s*18))],('glow',dict(em=6,r=.5+.001*s)),res=.01) for s in(-1,1)]
    # geflügelter Helm, Gold auf dunklem Stahl
    go=mat('gold','#ffc04a',r=.16); sl=mat('metal','#6a7a9c',r=.22)
    he=blob([S(lambda P:np.maximum(np.abs(E((0,.03,.17),(.385,.415,.425)).f(P))-.02,-(P[...,2]-.235-.10*np.clip(P[...,1]+.1,-.4,.1)-.22*np.exp(-(P[...,0]/.10)**2)*0)),'#7a8ab0',(-.45,-.45,.1),(.45,.5,.65)),*[S(lambda P,s=s:np.maximum(np.maximum(np.abs(E((0,.03,.02),(.385,.415,.62)).f(P))-.018,np.maximum(np.abs(P[...,1]-.02-.25*(P[...,2]+.05))-.115,np.abs(P[...,2]+.03)-.29)),-s*P[...,0]),'#7a8ab0',(-.45,-.3,-.36) if s<0 else (0,-.3,-.36),(0,.3,.3) if s<0 else (.45,.3,.3)) for s in(-1,1)]],('metal',dict(r=.24)),k=.02,res=.0145)
    rf=tube([(.40*math.sin(a),.03-.43*math.cos(a),.235-.035*math.cos(a)) for a in np.linspace(-pi*.98,pi*.98,40)],.030,go); ka=tube(spl([(0,-.40,.22),(0,-.375,.40),(0,-.20,.58),(0,.05,.63),(0,.32,.5)],18),[.026,.034,.042,.048,.05,.05,.05,.05,.05,.05,.05,.05,.048,.045,.04,.036,.03,.026],go); na=plate([(-.04,.13),(.04,.13),(.03,.02),(0,-.07),(-.03,.02)],.022,go,(0,-.435,.17),(83,0,0),.01); ed=ball((0,-.455,.27),(.04,.022,.055),mat('glow','#6ae8ff',em=5))
    kg=[tube(spl([(s*.35,-.13,.24),(s*.325,-.20,.0),(s*.27,-.235,-.20)],12),.017,go) for s in(-1,1)]; W=[]
    for s in(-1,1):
        F=[]
        for r_,(n,L0,L1,w,y) in enumerate(((7,.42,.86,.075,.05),(6,.28,.52,.062,-.0),(5,.16,.30,.05,-.045))):
            for i in range(n): u=i/(n-1); fd=Federn(); fd.add(np.eye(4),L1-(L1-L0)*u,w,(((0,'#3a4a78'),(.6,'#9ab4e8'),(1,'#f4faff')),((0,'#5a3a0a'),(.6,'#e8a02a'),(1,'#ffe08a')),((0,'#8a5a14'),(.6,'#ffc04a'),(1,'#fff0b0')))[r_],.10,s*.10,1,i+7*r_,12,6); q=fd.obj(mat('gloss','@col',r=.28,met=.35+.3*(r_>0),coat=.6,em=.12)); q.location=(s*.012*i,y+.012*i,-.045*i); q.rotation_euler=(0,s*(.20+.62*u),0); q['u']=u; q['a']=q.rotation_euler[1]; F.append(q)
        nb=G([ball((0,-.09,-.06),(.085,.05,.085),go),torus((0,-.125,-.06),.052,.012,mat('glow','#6ae8ff',em=4),(90,0,0),a=40,b=10)]); g_=G([*F,nb]); g_.location=(s*.385,.02,.20); g_.rotation_euler=(-.12,0,s*-.45); W.append((s,g_,F))
    # gegabelter Kinnbart aus Metall statt Haaren
    ba=[tube(spl([(x*.5,-.345,-.33),(x,-.40,-.46),(x*.8,-.37,-.40-l)],12),[w_-(w_-.004)*(i/11)**1.2 for i in range(12)],go) for x,l,w_ in((0,.20,.062),(-.085,.13,.046),(.085,.13,.046))]
    sc=[]
    for s in(-1,1): q=blob([S(lambda P:np.maximum(np.abs(E((0,0,0),(.36,.34,.32)).f(P))-.022,-P[...,2]-.02),'#7a8ab0',(-.4,-.4,-.05),(.4,.4,.36))],('metal',dict(r=.24)),res=.02); rr=torus((0,0,-.01),.35,.032,go,(0,0,0),sc=(1,.95,1)); dn=[cone((x,-.05,.30-.25*abs(x)),.06,.24,go,(0,math.degrees(x*1.1),0),bev=0) for x in(-.16,.08,.24)]; g_=G([q,rr,*dn]); g_.location=(s*.66,.04,-.80); g_.rotation_euler=(.25,s*.42,0); g_.scale=(s,1,1); sc.append(g_)
    K=G([kf,*au,he,rf,ka,na,ed,*kg,*ba,*[w for _,w,_ in W]],(0,.05,-.6)); K.location=(0,.05,-.72); K.scale=(1.13,)*3; area((0,-4,-1.6),(0,0,-.3),e=110,size=1.6,col='#cfe0ff'); l=lamp((0,-1.1,-.25),2,.3,'#8ad8ff'); fl=lambda t:max(pulse(t,.25,.05),.7*pulse(t,.34,.04),pulse(t,.70,.05)); em_=[q.data.materials[0] for q in au]
    def an(t):
        f=fl(t); [emset(m,1.7+2.6*f) for m in em_]; r1.default_value=2.2+.8*sin(2*t)+7*f; r2.default_value=2.6+1.0*sin(2*t+.3)+8*f; l.data.energy=1.5+20*f; K.rotation_euler=(.02+.02*sin(2*t),.02*sin(t),.24*sin(t)); K.location[2]=-.72+.012*sin(2*t)
        for s,w,F in W:
            w.rotation_euler[1]=s*(.05*sin(t+.2)+.05*f)
            for q in F: q.rotation_euler[1]=q['a']+s*.05*q['u']*sin(2*t)
    A(an)
def donner(o,X,Y,t):
    s=X.shape[0]/256
    for at,w,sd,xs in((.25,.05,2,-1),(.34,.04,5,1),(.70,.05,9,1),(.52,.03,12,-1)):
        k=pulse(t,at,w*1.7)
        if k>0: r=np.random.default_rng(sd); P=fx.bolt((xs*r.uniform(.35,.8),1.1),(xs*r.uniform(.75,.95),-.45),r,.14,6); d=fx.draw_line(X,Y,P,.016)*4+fx.draw_line(X,Y,P,.10,1.1)*.9; o['b']+=(d*k)[...,None]*fx.H('#a8d8ff'); o['b']+=k*.22*fx.H('#6a9aff')
    for i,(x0,y0,x1,y1) in enumerate(((-.80,-.62,-.62,.02),(.80,-.62,.62,.05),(-.66,.55,-.30,.34),(.66,.55,.30,.34),(-.45,-.8,.0,-.72),(.45,-.8,.05,-.7))):   # kleine Lichtbögen auf der Figur
        for h in range(3):
            k=pulse(t,(i*.17+h*.33)%1,.035)+pulse(t,(i*.17+h*.33)%1-1,.035)
            if k>.02: r=np.random.default_rng(100+i*7+h); P=fx.bolt((x0,y0),(x1,y1),r,.16,5); o['add']+=((fx.draw_line(X,Y,P,.009)*2.4+fx.draw_line(X,Y,P,.04,1.2)*.5)*k)[...,None]*fx.H('#a0e4ff')
    r=np.random.default_rng(7)
    for i in range(22): x=r.uniform(-1,1); y=1.2-2.4*((r.random()+2*t)%1); o['b']+=(np.exp(-((X-x+(Y-y)*.15)/.006)**2)*np.exp(-((Y-y)/.09)**2)*.4)[...,None]*fx.H('#a8c8ff')

# ---------- Herzklopfen ----------
def herz3(R=.70, t=.46):
    """Sauberes, pralles Herz: Abstand zur Herzkurve, nach vorn und hinten rund aufgeblasen."""
    H_ = np.array(heart2(R, 160))
    def f(P): d = sdpoly(P[..., 0], P[..., 2], H_); q = np.clip(-d / (R * .52), 0, 1); th = t * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) ; return np.where(d < 0, (np.abs(P[..., 1]) - th) * .55, np.hypot(d, P[..., 1]) * .8)
    return S(f, '#ff1238', (-R * 1.05, -t, -R * 1.1), (R * 1.05, t, R * .85))
@item('avatar','m-heart',still=.12,bg=('#ff4a80','#4a0220','rad','#ffd0e0'),light=None,glow=.4,n=40,samples=24,post=lambda o,X,Y,t:puls(o,X,Y,t))
def _():
    from scipy.ndimage import gaussian_filter
    world('#ffb0c4','#a03050','#3a0418',.8); area((-2.3,-3.2,3.4),e=260,size=1.5,col='#fff4ee'); wl=[area((2.6,-4,.4),e=120,size=4,col='#ffd0d8'),area((0,-4,-3.4),e=60,size=4,col='#ff9ab0')]; area((-3.4,2.2,1.4),e=300,size=1.4,sy=3.5,col='#ffc8dc'); area((3.4,2.2,1.6),e=300,size=1.4,sy=3.5,col='#ffb08a')
    for q in wl: q.visible_glossy=False
    R=.74; res=.018; ax=[np.arange(-a,b,res) for a,b in((.92,.94),(.62,.64),(.95,.80))]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=gaussian_filter(herz3(R).f(P),(3.2,3.2,3.2)); v,f,_,_=marching_cubes(d.astype(np.float32),-.012,spacing=(res,)*3); v+=[a[0] for a in ax]; h=addo('herz',pymesh(v,f[:,::-1]),mat('gloss','#ff0f34',r=.09,sss=.25,coat=1)); sm=h.modifiers.new('s','SMOOTH'); sm.factor=.5; sm.iterations=12
    ge=mat('glow','#ff6a8a',em=1); em_=h.data.materials[0].node_tree.nodes['Principled BSDF']; em_.inputs['Emission Color'].default_value=hexc('#ff1a3a')
    g=G([h],(0,0,0)); bt=lambda t:max(pulse(t,.10,.085),.62*pulse(t,.27,.085),pulse(t,.60,.085),.62*pulse(t,.77,.085)); kl=[]
    for i,(x,y,z,s_) in enumerate(((-.78,.15,.42,.15),(.80,.1,.30,.12),(.70,-.3,-.52,.10),(-.72,-.25,-.42,.085),(.46,.2,.78,.09))):
        q=addo('klein',h.data,None,(x,y,z)); q.scale=(s_/.72,)*3; m2=q.modifiers.new('s','SMOOTH'); m2.iterations=8; q.visible_glossy=False; q.rotation_euler=(0,.25*(-1)**i,0); kl.append((q,x,z,i))
    def an(t):
        b=bt(t); g.scale=(.90+.13*b,.90+.16*b,.90+.115*b); g.rotation_euler=(0,.05*sin(t),.30*sin(t)); g.location=(0,0,.06+.02*b); em_.inputs['Emission Strength'].default_value=.06+.30*b
        for q,x,z,i in kl: q.location[2]=z+.05*sin(t+i*.21); q.scale=(((.15,.12,.10,.085,.09)[i]/.72)*(1+.22*bt((t-.04)%1)),)*3; q.rotation_euler[2]=.5*sin(t+i*.3)
    A(an)
def puls(o,X,Y,t):   # weiche Herzwellen laufen beim Schlag nach außen
    H_=np.array(heart2(1,90))
    for a in(.10,.60):
        for k,s_ in((0,1.),(.17,.6)):
            u=((t-a-k)%1)/.5
            if u<1: z=.72+.75*u; o['b']+=(np.exp(-(sdpoly(X/z,(Y-.04)/z,H_)*z/(.022+.03*u))**2)*(1-u)**1.4*s_*.75)[...,None]*fx.H('#ff9ab8')

# ---------- Gewitterwolke ----------
@item('avatar','m-cloud',still=.31,bg=('#33457e','#070a1c','smoke','#6a7ac0'),light=dict(rim='#a8c8ff',rim2='#b89aff',key=1.0,rimk=1.8,fill=.7,warm='#eef2ff'),glow=.5,n=40,samples=24,post=lambda o,X,Y,t:gewitter(o,X,Y,t))
def _():
    from scipy.ndimage import gaussian_filter
    rg=np.random.default_rng(4); c='#a9b6d6'; K_=[(0,0,.16,.42),(-.42,.02,.04,.29),(.43,.02,.05,.30),(-.22,.04,.42,.27),(.20,.05,.44,.30),(-.63,.06,-.06,.19),(.66,.06,-.05,.19),(.0,-.06,-.02,.40)]; P_=[E((x,y,z),(r_,r_*.86,r_*.92),c) for x,y,z,r_ in K_]
    for x,y,z,r_ in K_:   # Blumenkohl-Bäusche auf den großen Ballen
        for _ in range(22):
            v=rg.normal(0,1,3); v[1]=-abs(v[1])*.8; v/=np.linalg.norm(v)
            q=np.array((x,y,z))+v*r_*.90; 
            if q[2]<-.16 or (abs(q[0])<.36 and -.14<q[2]<.36 and q[1]<-.1): continue
            P_.append(E(q,rg.uniform(.085,.15),c))
    boden=S(lambda P:(P[...,2]+.20+.03*np.sin(P[...,0]*9)*np.cos(P[...,1]*7)),None,(0,)*3,(1,)*3)
    h=blob(P_,('matte',dict(r=1,sss=.35,sheen=.3)),k=.045,res=.02,sub=[boden],disp=lambda P:.022*fx.fbm(P[...,0]*6+30,P[...,1]*6+30,P[...,2]*6+30,(64,64,64),4),sm=1); a=h.data.color_attributes['col']; n_=len(a.data); z=np.empty(n_*3,np.float32); h.data.vertices.foreach_get('co',z); z=z.reshape(-1,3)[:,2]; q=smooth(-.22,.55,z)[:,None]; cc=np.array(hexc('#4a5682')[:3])*(1-q)+np.array(hexc('#e4eaf8')[:3])*q; a.data.foreach_set('color',np.c_[cc,np.ones(n_)].astype(np.float32).ravel())
    em=h.data.materials[0].node_tree.nodes['Principled BSDF']; em.inputs['Emission Color'].default_value=hexc('#9ac4ff')
    ey=eyes(.185,-.355,.17,.115,iris='#ffc81a',lid=.36,lidc='#7684ac',tilt=-22,low=.22,ps=.42,blink=None,em=.5); br=[blob([Pt([(s*.055,-.475,.265),(s*.18,-.475,.325),(s*.32,-.40,.355)],(.036,.046,.022),'#39446c')],('matte',dict(sss=.2)),res=.014) for s in(-1,1)]; mu=blob([E((0,-.42,-.055),(.135,.10,.062),'#1a1f3c')],('gloss',dict(r=.4)),res=.013); zz=[box((x,-.505+.12*x*x*4,-.022),(.026,.014,.026),mat('gloss','#ffffff'),(0,0,x*60),.008) for x in(-.082,-.028,.028,.082)]+[box((x,-.505+.12*x*x*4,-.088),(.026,.014,.022),mat('gloss','#ffffff'),(0,0,x*60),.008) for x in(-.056,0,.056)]
    G_=G([*br,mu,*zz]+all_objs(ey),(0,0,.1)); g=G([h,G_],(0,0,.1)); lu=lamp((0,-.35,-.62),.1,.3,'#a8d8ff')
    def an(t):
        f=blitzk(t); vor=smooth(.12,.26,t)*(1-smooth(.26,.32,t)); em.inputs['Emission Strength'].default_value=.02+.55*f; lu.data.energy=.01+60*f; g.location=(.016*sin(9*t)*(vor+min(1,f)),0,.20+.03*sin(t)+.03*vor-.03*f); g.scale=(.95-.05*vor+.05*f,.95,.95+.05*vor-.04*f); G_.scale=(1,1,1)
        for q,s in zip(br,(-1,1)): q.location[2]=-.022*vor-.012*f; q.rotation_euler[1]=0
        for e in ey: e.gaze(0,-14*smooth(.2,.3,t)*(1-smooth(.5,.62,t)))
    A(an)
def blitzk(t): return max(pulse(t,.30,.045),.75*pulse(t,.39,.035),.9*pulse(t,.74,.045))
def gewitter(o,X,Y,t):
    r=np.random.default_rng(3); s=X.shape[0]/256
    for i in range(46): x=r.uniform(-.66,.66); L=r.uniform(.05,.09); y=.02-1.15*((r.random()+(2+i%2)*t)%1); u=X-x+(Y-y)*.10; o['b']+=(np.exp(-(u/.0075)**2)*np.exp(-((Y-y)/L)**2)*smooth(.02,-.08,Y)*.85)[...,None]*fx.H('#a8c8ff')
    for at,w,sd,x,x1 in((.30,.045,1,-.10,-.34),(.39,.035,4,.22,.40),(.74,.045,9,.10,-.02)):   # Blitze schlagen aus der Unterseite, hinter der Wolke
        k=pulse(t,at,w*1.6)
        if k>0:
            rg=np.random.default_rng(sd); P=fx.bolt((x,.05),(x1,-1.1),rg,.15,6); d=fx.draw_line(X,Y,P,.021)*4+fx.draw_line(X,Y,P,.10,1.2)*1.0
            for j in range(3): p=P[int(len(P)*(.3+.2*j))]; q=fx.bolt(tuple(p),(p[0]+(-1)**j*rg.uniform(.18,.36),p[1]-rg.uniform(.2,.36)),rg,.16,5); d=d+fx.draw_line(X,Y,q,.010)*2.4+fx.draw_line(X,Y,q,.05,1.2)*.4
            o['b']+=(d*k)[...,None]*fx.H('#b8d8ff'); o['b']+=k*.22*fx.H('#8aa8ff')

# ---------- Tanzkaktus ----------
@item('avatar','m-cactus',still=.1,bg=('#ffb040','#c03a1a','rays','#fff0b0'),light=dict(rim='#fff0a8',rim2='#ff9a7a',key=1.1,rimk=1.3),n=40,samples=24,post=lambda o,X,Y,t:noten(o,X,Y,t))
def _():
    c='#2fae4c'; hoch=.56; Rk=.30
    # Körper steht gerade; beim Tanzen wird alles (auch Gesicht und Stacheln) über dieselbe Biegung verformt
    rip=lambda P:.018*np.cos(np.arctan2(P[...,1],P[...,0])*14)*smooth(.40,.30,np.abs(P[...,0]))*smooth(-.17,-.23,P[...,1]*0-.2+.0)
    ge=S(lambda P:np.hypot(P[...,0],(P[...,2]-.10)*.92)-.255,None,(0,)*3,(1,)*3)
    bd=blob([C((0,0,-.62),(0,0,.36),.285,.275,c)],('skin',dict(r=.42,sss=.2,coat=.3)),k=.1,res=.02,disp=lambda P:.020*np.cos(np.arctan2(P[...,1],P[...,0])*14)*(1-smooth(.06,-.06,ge.f(P))*(P[...,1]<0)))
    a=bd.data.color_attributes['col']; n_=len(a.data); v=np.empty(n_*3,np.float32); bd.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); q=(.5-.5*np.cos(np.arctan2(v[:,1],v[:,0])*14))[:,None]*(1-smooth(.06,-.06,ge.f(v))*(v[:,1]<0))[:,None]; cc=np.array(hexc('#38bd58')[:3])*(1-q)+np.array(hexc('#177a34')[:3])*q; a.data.foreach_set('color',np.c_[cc,np.ones(n_)].astype(np.float32).ravel())
    teile=[bd]; st=mat('gloss','#fff4d0',r=.4)
    for k in range(14):   # Stachelbüschel sauber auf den Rippen, Gesicht bleibt frei
        w=tau*k/14; 
        for zz in np.linspace(-.5,.48,8):
            r_=.305 if zz<.36 else math.sqrt(max(.01,.305**2-(zz-.33)**2)); x,y=r_*math.cos(w),r_*math.sin(w)
            if y>.12 or (y<0 and math.hypot(x,(zz-.10)*.92)<.29): continue
            for d_ in(-.5,0,.5): N=Vector((math.cos(w+d_*.9),math.sin(w+d_*.9),.35+.3*abs(d_)+(.9 if zz>.4 else 0))).normalized(); teile.append(tube([(x,y,zz),tuple(Vector((x,y,zz))+N*.075)],[.0055,.0012],st,smooth_=False))
    def bluete(p,q,col): return [ball((p[0]+.085*q*math.cos(w),p[1]+.085*q*math.sin(w),p[2]+.03*q),(.085*q,.05*q,.022),mat('skin',col,sss=.5),(0,-28,math.degrees(w))) for w in np.linspace(0,tau,8,endpoint=False)]+[ball((p[0],p[1],p[2]+.05*q),.05*q,mat('gloss','#ffd84a'))]
    teile+=bluete((0,-.03,.635),1.25,'#ff3d9a')
    # Gesicht: Sonnenbrille, großer singender Mund mit Zunge und Zähnen
    br=[blob([S(lambda P,s=s:np.maximum(sdpoly(P[...,0]*s,P[...,2],np.array(spl([(.02,.265),(.14,.275),(.262,.262),(.255,.17),(.19,.125),(.09,.13),(.03,.19)],40,True))),np.abs(np.hypot(P[...,0],P[...,1])-.325)-.014)-.008,'#0b0912',(-.29,-.36,.10) if s<0 else (0,-.36,.10),(0,-.12,.29) if s<0 else (.29,-.12,.29))],('gloss',dict(r=.04)),res=.0115) for s in(-1,1)]; teile+=br+[tube([(.335*math.sin(w),-.335*math.cos(w),.268) for w in np.linspace(-1.5,1.5,24)],.013,mat('gold','#ffc83a'))]
    mund=G([],(0,0,0)); mr=blob([S(lambda P:np.maximum(np.hypot(P[...,0]/.125,(P[...,2]+.02)/.10)-1,-9)*.1,'#4a0a18',(-.13,-.36,-.13),(.13,-.2,.09))],('gloss',{}),res=.01) if 0 else None
    M_=[]   # Mund: gewölbte Scheibe auf der Haut, Höhe wird im Takt geändert
    def scheibe(rx,rz,rad,col,x0=0,z0=0,m='matte',halb=None):
        V=[(x0,z0)]; 
        for j in range(1,9):
            for i in range(48): w=tau*i/48; X_,Z_=x0+rx*j/8*math.cos(w),z0+rz*j/8*math.sin(w); V.append((X_,max(Z_,halb) if halb is not None else Z_))
        F=[(0,1+i,1+(i+1)%48) for i in range(48)]+[(1+j*48+i,1+(j+1)*48+i,1+(j+1)*48+(i+1)%48,1+j*48+(i+1)%48) for j in range(7) for i in range(48)]; o=addo('sch',pymesh([(x,-math.sqrt(rad*rad-x*x),z) for x,z in V],F),mat(m,col,r=.8)); M_.append((o,np.array(V),rad)); return o
    li=scheibe(.150,.150,.296,'#0f5a28'); ra=scheibe(.128,.128,.300,'#5a0a1c'); zu=scheibe(.085,.07,.304,'#ff5a70',0,-.075); za=scheibe(.098,.05,.306,'#ffffff',0,.085)
    offen=lambda t:.16+.84*(abs(sin(2*t+.02))**.8)*(.72+.28*sin(1*t+.2))
    P0=[]   # alle Teile über den Dreh-/Biegepunkt verformen
    arme=[]
    for s in(-1,1):
        ar=blob([Pt([(0,0,0),(s*.24,-.02,-.02),(s*.34,-.02,.12),(s*.35,-.02,.34)],(.085,.105,.105,.09),c)],('skin',dict(r=.42,sss=.2,coat=.3)),res=.018); stc=[tube([(s*(.35+.095*math.cos(w)),-.02+.095*math.sin(w),z),(s*(.35+.16*math.cos(w)),-.02+.16*math.sin(w),z+.03)],[.005,.0012],st,smooth_=False) for w in np.linspace(0,tau,6,endpoint=False) for z in(.10,.20,.30)]
        g_=G([ar,*stc,*bluete((s*.35,-.02,.425),.6,'#ffb02a')]); arme.append((s,g_))
    for o in teile:
        if o.type=='CURVE': 
            s_=o.data.splines[0]; P0.append((o,'c',np.array([list(p.co)[:3] for p in s_.points])))
        else: me=o.data; w=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',w); w=w.reshape(-1,3); mw=np.array(Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)); w=w@mw[:3,:3].T+mw[:3,3]; o.matrix_basis=Matrix.Identity(4); P0.append((o,'m',w))
    def biege(P,k,tw,sq):   # k Krümmung zur Seite, tw Drehung nach oben zunehmend, sq Stauchung
        z=(P[:,2]+.62); h=z*(1+sq); q=1-.5*sq; w=tw*np.clip(z/1.2,0,1.2); x,y=P[:,0]*q*np.cos(w)-P[:,1]*q*np.sin(w),P[:,0]*q*np.sin(w)+P[:,1]*q*np.cos(w); th=k*h
        r_=np.where(abs(k)<1e-4,0,1/k if abs(k)>1e-4 else 0); 
        return np.c_[(r_-(r_-x)*np.cos(th)) if abs(k)>1e-4 else x,y,((r_-x)*np.sin(th) if abs(k)>1e-4 else h)-.62]
    def an(t):
        k=.62*sin(1*t); tw=.55*sin(1*t+.10); sq=.055*sin(2*t+.12)*-1; o_=offen(t)
        for o,a_,P in P0:
            Q=biege(P,k,tw,sq)
            if a_=='c':
                for p,q in zip(o.data.splines[0].points,Q): p.co=(*q,1)
            else: o.data.vertices.foreach_set('co',Q.astype(np.float32).ravel()); o.data.update()
        for i,(o,V,rad) in enumerate(M_):
            x,z=V[:,0].copy(),V[:,1].copy(); z=z*o_ ; x=x*(1.16-.30*o_)
            if i==2: z=np.maximum(z,-.122*o_*np.sqrt(np.clip(1-(x/.128/(1.16-.30*o_))**2,0,1)))
            if i==3: z=np.minimum(z,.118*o_*np.sqrt(np.clip(1-(x/.128/(1.16-.30*o_))**2,0,1)))
            z=z-.03+.035*(x/.12)**2*(1-o_); Q=biege(np.c_[x,-np.sqrt(np.maximum(rad*rad-x*x,0)),z],k,tw,sq); o.data.vertices.foreach_set('co',Q.astype(np.float32).ravel()); o.data.update()
        for s,g_ in arme:
            z=-.16 if s<0 else -.02; Q=biege(np.array([[s*.24,0,z],[s*.24,0,z+.1]]),k,tw,sq); g_.location=Q[0]; g_.rotation_euler=(0,k*(z+.62)-s*(.10+.42*sin(2*t+(.0 if s>0 else .5))),tw*.5)
    A(an); G_=[o for o in kit.SC.objects if o.parent is None and o.type in('MESH','CURVE','EMPTY','CURVES')]; g=G(G_,(0,0,0)); g.location=(0,0,.07); g.scale=(1.08,)*3
    pt=lathe(spl([(0,-1.02),(.30,-1.02),(.345,-.98),(.40,-.60),(.40,-.585)],24)+[(.46,-.585),(.47,-.57),(.47,-.46),(.455,-.445),(.40,-.445),(.385,-.50),(0,-.50)],mat('skin','#e0622a',r=.5,bump=.25,coat=.25)); er=ball((0,0,-.50),(.385,.385,.035),mat('matte','#4a2a18',bump=1.,bscale=18)); zi=tube([(.40*math.cos(w)*1.0,.40*math.sin(w),-.78+.075*(i%2)) for i,w in enumerate(np.linspace(0,tau,29)[:-1])],.016,mat('gloss','#ffe0a0'),cyc=True,smooth_=False); zi.scale=(.955,.955,1); pu=[ball((.372*math.cos(w),.372*math.sin(w),-.9),(.024,.024,.024),mat('gloss','#ffe0a0')) for w in np.linspace(0,tau,16,endpoint=False)]
def noten(o,X,Y,t):
    for i,(x,y,c) in enumerate(((-.74,-.1,'#ffffff'),(.76,.05,'#ffffff'),(-.62,.45,'#fff0a0'),(.66,.5,'#fff0a0'))):
        u=(t+i*.27)%1; k=min(1,6*u,3*(1-u)); a=.25*math.sin(tau*(2*t+i*.3)); xx=X-x-.05*math.sin(tau*u); yy=Y-y-.42*(u-.4); p=xx*math.cos(a)+yy*math.sin(a); q=-xx*math.sin(a)+yy*math.cos(a); s=.9
        d=np.minimum(np.hypot((p*.92+q*.38)/1.35,(-p*.38+q*.92))-.036*s,np.maximum(np.abs(p-.040)-.008,np.abs(q-.085)-.085)); d=np.minimum(d,np.maximum(np.abs(q-.155+.55*(p-.04))-.018,np.abs(p-.075)-.036)); m=(smooth(.006,-.006,d)*k)[...,None]; o['b']=o['b']*(1-m)+fx.H(c)*1.3*m

# ---------- Bubble Tea: alle Perlen bleiben im Becher ----------
@item('avatar','m-boba',still=.1,bg=('#ff9ad0','#7a2a9a','bokeh+rad','#ffffff'),light=dict(rim='#ffe0f0',rim2='#a8d8ff',key=1.1,rimk=1.3,fill=.75),glow=.3,n=40,samples=40)
def _():
    R=lambda z:.345+.145*(z+.80)/1.18; Rt=lambda z:R(z)-.026; pr=.074
    glas=mat('gloss','#ffffff',alpha=.15,r=.03); cp=lathe([(0,-.82),(.31,-.82),(.335,-.81)]+[(R(z),z) for z in np.linspace(-.79,.36,24)]+[(R(.36)+.012,.375),(R(.36)+.012,.40)],glas); bo=lathe([(0,-.80),(Rt(-.79),-.79),(Rt(-.79),-.77),(0,-.77)],mat('gloss','#ffffff',alpha=.25,r=.05))
    # Milchtee mit Verlauf und Karamell-Schlieren
    zs=np.linspace(-.775,.30,70); seg=140; V=[];F=[];Cc=[]; hell=np.array(hexc('#f3cfa4')[:3]); mitt=np.array(hexc('#d9985c')[:3]); dunk=np.array(hexc('#6a2c0e')[:3])
    for i in range(seg):
        w=tau*i/seg
        for z in zs:
            V.append((Rt(z)*math.cos(w),Rt(z)*math.sin(w),z)); q=float(smooth(-.75,.25,z)); c=mitt*(1-q)+hell*q; b_=.30+.24*math.sin(3*w+.6)+.16*math.sin(5*w+2.1)+.09*math.sin(11*w); d=smooth(.035,-.035,z-(-.62+1.0*max(0,b_)))*(.55+.45*smooth(.3,-.5,z)); c=c*(1-d*.85)+dunk*d*.85; Cc.append(c)
    m_=len(zs); F=[(i*m_+j,((i+1)%seg)*m_+j,((i+1)%seg)*m_+j+1,i*m_+j+1) for i in range(seg) for j in range(m_-1)]; te=addo('tee',pymesh(V,F),mat('skin','@col',sss=.15,r=.35,coat=.5)); a=te.data.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.array(Cc),np.ones(len(V))].astype(np.float32).ravel()); ob=cyl((0,0,.30),Rt(.3),.012,mat('skin','#fbe6c8',sss=.3),bev=0)
    ei=[box((x,y,.305),(.10,.10,.09),mat('gloss','#ffffff',alpha=.42,r=.05),rt,.025) for x,y,rt in((-.17,-.14,(12,18,20)),(.20,-.10,(-14,10,50)),(.02,.20,(20,-12,10)))]
    pm=mat('gloss','#24100a',r=.08,sss=.05); P=[]; rg=np.random.default_rng(5)
    def perle(w,z,bew): b=ball((0,0,0),(pr*.5,pr,pr),pm,seg=24); P.append((b,w,z,bew)); return b
    for k,(z,n) in enumerate(((-.695,12),(-.568,12),(-.440,13))):
        for i in range(n): perle(tau*(i+.5*(k%2))/n+rg.uniform(-.04,.04),z+rg.uniform(-.012,.012),0)
    for i in range(8): perle(tau*(i+.25)/8+rg.uniform(-.1,.1),-.310+rg.uniform(-.02,.03),1)
    for i in range(6): perle(tau*(i+.6)/6+.15,-.10+.11*(i%3),2)
    # Deckel mit Sahnehaube
    dk=lathe(spl([(R(.36)+.03,.385),(R(.36)+.035,.42),(.50,.47),(.44,.62),(.29,.75),(.13,.80),(.095,.80)],40),mat('gloss','#ffffff',alpha=.13,r=.03)); rm=torus((0,0,.40),R(.36)+.022,.026,mat('gloss','#ff4aa0',r=.12),(0,0,0))
    sa=lathe(spl([(0,.36),(.36,.36),(.42,.42),(.385,.485),(.29,.50),(.315,.545),(.25,.60),(.17,.605),(.18,.645),(.10,.69),(.0,.71)],60),mat('skin','#fffaf2',sss=.4,r=.5),wob=lambda w,z:1+.045*math.sin(7*w+z*16)); zi=[ball((r_*math.cos(w),r_*math.sin(w),z),.014,mat('gloss',c_)) for w,r_,z,c_ in((-1.2,.36,.50,'#ff4a8a'),(-1.9,.33,.52,'#ffd23a'),(-.6,.28,.585,'#4ad8ff'),(-2.4,.27,.59,'#8aff6a'),(-1.55,.27,.60,'#b06aff'),(-1.0,.18,.65,'#ffd23a'),(-2.2,.16,.655,'#ff4a8a'))]
    # durchsichtiger Strohhalm, in dem Perlen aufsteigen
    ha=G([lathe([(.075,.0),(.075,1.5)],mat('gloss','#ff5ab0',alpha=.38,r=.05)),lathe([(.068,.0),(.068,1.5)],mat('gloss','#ffd0e8',alpha=.15,r=.05))]); hp=[ball((0,0,0),.056,pm,seg=20) for _ in range(3)]
    for q in hp: q.parent=ha
    ha.location=(.02,.02,.30); ha.rotation_euler=(0,.24,0)
    g=G([cp,bo,te,ob,*ei,*[p[0] for p in P],dk,rm,sa,*zi,ha],(0,0,-.75)); g.location=(0,0,-.74); g.scale=(1.03,)*3
    def an(t):
        for i,(b,w,z,bew) in enumerate(P):
            ph=(i*.37)%1
            if bew==0: zz=z+.007*sin(2*t+ph); ww=w+.10*sin(t)
            elif bew==1: zz=z+.020+.035*sin(2*t+ph); ww=w+.16*sin(t+.1)
            else: zz=z+.13*sin(t+ph); ww=w+.35*sin(t+.15)
            r_=Rt(zz)-.028; b.location=(r_*math.cos(ww),r_*math.sin(ww),zz); b.rotation_euler[2]=ww
        for i,q in enumerate(hp): u=(t+i/3)%1; q.location=(0,0,.05+1.25*u); q.hide_render=bool(u>.97)
        g.rotation_euler=(.10,.11*sin(t),.16*sin(t+.2))
    A(an)

# ---------- Sushi: Lachs-Nigiri, das Nori-Band liegt eng an ----------
@item('avatar','s-sushi',still=.1,bg=('#ff7a6a','#6a0c28','half','#ffd8c8'),light=dict(rim='#ffffff',rim2='#ffc08a',key=1.0,rimk=.6,fill=.75),glow=.2,n=40,samples=24)
def _():
    rg=np.random.default_rng(2); reis=Bx((0,0,-.20),(.62,.33,.215),.20,'#fffaf0')
    def lf(P):   # Lachs: Decke, die sich über den Reis legt
        x,y=P[...,0],P[...,1]; h=.085-.30*np.abs(x)**2.6-.62*np.abs(y)**2.2; u=np.maximum(np.hypot(np.maximum(np.abs(x)-.46,0),np.maximum(np.abs(y)-.13,0))-.30,np.abs(P[...,2]-h)-.0); return (np.hypot(np.maximum(np.hypot(np.maximum(np.abs(x)-.46,0),np.maximum(np.abs(y)-.13,0))-.265,0),np.abs(P[...,2]-h))-.072)*.8
    lx=S(lf,'#ff6a2a',(-.86,-.52,-.42),(.86,.52,.20)); fett=[S(lambda P,c=c:np.abs(P[...,0]+P[...,1]*.55-c+.035*np.sin(P[...,1]*7+c*5)-.16*P[...,1]**2)-.0135,'#ffd9bc',(0,)*3,(1,)*3) for c in np.linspace(-.78,.78,11)]
    la=blob([lx],('gloss',dict(r=.13,sss=.35,coat=1)),res=.0135,paint=fett,edge=.012,sm=3); rk=blob([reis],('skin',dict(r=.6,sss=.4)),res=.022)
    zu=lambda P:smin(reis.f(P),lf(P),.10); B_=.135
    nb=blob([S(lambda P:np.maximum(np.maximum(zu(P)-.040,-(zu(P)-.012)),np.abs(P[...,0]+.02*np.sin(P[...,1]*5))-B_),'#12301f',(-B_-.05,-.48,-.50),(B_+.05,.48,.24))],('gloss',dict(r=.42,coat=.35,bump=.55,bscale=26)),res=.0125,sm=3)
    v,f,_=BL[rk.name]; q=v[rg.choice(len(v),2600)]; q=q[(np.abs(q[:,0])>B_-.01)&(lf(q)>.03)]; from scipy.spatial import cKDTree
    al=np.ones(len(q),bool); T=cKDTree(q); W_=[]
    for i in range(len(q)):
        if al[i]: al[T.query_ball_point(q[i],.046)]=False; W_.append(q[i])
    me=bm_mesh(lambda B,b:B.ops.create_uvsphere(b,u_segments=12,v_segments=8,radius=1)); me.materials.append(mat('skin','#fffdf6',r=.28,coat=.5,sss=.4)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); gr=[]
    for p in W_: o=link(bpy.data.objects.new('g',me)); o.location=p; o.scale=(.031,.031,.058); o.rotation_euler=rg.uniform(0,3.1,3); gr.append(o)
    se=[]
    for _ in range(16):   # Sesam und Frühlingszwiebel auf dem Lachs
        x=rg.choice([-1,1])*rg.uniform(.20,.62); y=rg.uniform(-.24,.1); h=.085-.30*abs(x)**2.6-.62*abs(y)**2.2+.074; se.append(ball((x,y,h),(.022,.013,.008),mat('gloss','#fff0c8',r=.3),(0,0,rg.uniform(0,180)),seg=14))
    g=G([la,rk,nb,*gr,*se],(0,0,0)); g.scale=(1.03,)*3
    ho=mat('gloss','#5a2a14',r=.28,bump=.25,bscale=7); br=G([box((0,.05,-.655),(1.02,.56,.045),ho,(0,0,0),.03),*[box((x,.05,-.76),(.07,.5,.07),ho,(0,0,0),.02) for x in(-.55,.55)]]); wa=blob([E((0,0,0),(.13,.11,.085),'#8ed04a'),E((.05,-.03,.05),(.08,.07,.06),'#9ade54'),E((-.05,.0,.055),(.07,.07,.055),'#84c840')],('matte',dict(sss=.3,bump=.5,bscale=14)),k=.05,res=.014); wa.location=(-.68,-.36,-.555)
    ing=[torus((.70+.012*i,-.33,-.585+.028*i),.115-.022*i,.026,mat('skin','#ffa8b4',sss=.6,r=.3,coat=.6),(8*i,6*(-1)**i,40*i),sc=(1,.85,1)) for i in range(4)]
    st=G([tube([(0,-.05*i,0),(1.75,-.02*i,0)],[.020,.042],mat('gloss',c_,r=.15),smooth_=False) for i,c_ in((0,'#1a1016'),(1.6,'#1a1016'))]+[tube([(1.25,-.05*i*.6,0),(1.32,-.05*i*.58,0)],.040,mat('gold','#ffc04a'),smooth_=False) for i in(0,1.6)]); st.location=(.02,.02,.44); st.rotation_euler=(0,-.80,-.05)
    a_=G([g,br,wa,*ing,st],(0,0,0)); a_.rotation_euler=(.42,0,0); a_.location=(0,0,.12)
    def an(t): h=abs(sin(t)); g.location=(0,-.04,-.13+.12*h); g.rotation_euler=(0,.05*sin(t),.30+.16*sin(t+.05)); g.scale=(1.03*(1+.02*(1-h)),1.03*(1+.02*(1-h)),1.03*(1-.035*(1-h)**3)); a_.rotation_euler[2]=.03*sin(t); st.rotation_euler[1]=-.80-.03*sin(t+.1); st.location[2]=.33+.16*h
    A(an)
