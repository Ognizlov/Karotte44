"""Überarbeitete Rahmen: Phönix, Drachenring (Shop) und Drachenring (Level 50); Köpfe wie bei den Profilbildern."""
from fr_prem import *
from av_fix import *
ang = lambda P: np.arctan2(P[:, 2], P[:, 0])
def ringdrache(c, d, bauch, sk, horn, stops, auge, kamm, h, lang, neig, gr=.66, gier=.38, dick=.142, tief=-.16, zusatz=None):
    """Drache, dessen Leib den Ring bildet. h = Winkel des Nackens, lang = Länge des Leibs in rad (im Uhrzeigersinn), neig = Kopf weiter nach außen/innen."""
    ra = lambda u: dick * np.interp(u, [0, .06, .3, .62, .88, 1], [.95, 1.0, 1.0, .84, .50, .16]); R = 1.0 + dick * .93; Ru = lambda u: 1.0 + ra(u) * .93; A_ = np.linspace(h + .02, h - lang, 90); U = np.linspace(0, 1, 90)
    lb = blob([Pt([P2(a, float(Ru(u))) for a, u in zip(A_, U)], [float(ra(u)) for u in U], c, n=90)], sk, res=.0165, k=.02, paint=[S(lambda P: np.hypot(P[..., 0], P[..., 2]) - (1.0 + .5 * ra(np.clip(((h - np.arctan2(P[..., 2], P[..., 0])) % tau) / lang, 0, 1))), bauch, (0,) * 3, (1,) * 3)], edge=.012)
    u_ = lambda p: ((h - math.atan2(p[2], p[0])) % tau) / lang; sf = gefieder(lb, mat(sk[0], '@col', **sk[1]), .088, .046, lambda p: (p[2], 0, -p[0]), .038, stops, .10, lenf=lambda p: .45 + .55 * np.clip(ra(np.clip(((h - ang(p)) % tau) / lang, 0, 1)) / dick, 0, 1), keep=lambda p: (np.hypot(p[:, 0], p[:, 2]) > .995 + .5 * ra(np.clip(((h - ang(p)) % tau) / lang, 0, 1))) & (p[:, 1] < .06), bend=.0, spitz=.9)
    torus((0, 0, 0), 1.0, .026, mat('gold', '#ffc23a', r=.16)); F = Federn(); n = 32
    for i in range(n):   # Rückenkamm aus Flossenstacheln
        u = (i + 1.2) / (n + .6); a = h - lang * u; q = float(ra(u)); z = Vector((math.cos(a), 0, math.sin(a))); tg = Vector((math.sin(a), 0, -math.cos(a))); zz = (z + tg * .75).normalized(); x = Vector((0, -1, 0)).cross(zz) * -1; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = x, (0, 1, 0), zz; M[:3, 3] = z * (float(Ru(u)) + q * .84); F.add(M, (.07 + .13 * q / dick) * (1.12 if i % 2 else .88), .034 * (.5 + .5 * q / dick), ((0, mixc(kamm, '#000', .45)), (.6, kamm), (1, mixc(kamm, '#ffffff', .45))), 0, .0, 1, i, 7, 4)
    kf = F.obj(mat('gloss', '@col', r=.25, em=.12)); K, J, ka = dkopf(c, d, bauch, sk, horn, auge, zusatz=zusatz, kamm=kamm)
    for q in ka[3:]: bpy.data.objects.remove(q)
    al = G([K], (0, 0, 0)); a = h + neig; B = Matrix(((0, math.sin(a), math.cos(a)), (-1, 0, 0), (0, -math.cos(a), math.sin(a)))) @ Matrix.Rotation(gier, 3, 'Z'); o = Vector(P2(h, R)) - B @ Vector((0, .30, .13)) * gr; o.y += tief * .6; al.matrix_world = Matrix.Translation(o) @ B.to_4x4() @ Matrix.Diagonal((gr, gr, gr, 1))
    return dict(lb=lb, sf=sf, kf=kf, K=K, J=J, al=al, B=B, R=R, h=h, lang=lang, ra=ra)
def kralle(a, c, sk, gold, R=1.135):   # Pranke greift um den Ring nach innen
    p = lambda r, y, da=0: tuple(P2(a + da, r, y)); q = blob([C(p(R + .02, -.08), p(R - .06, -.17), .075, .062, c), *[C(p(R - .06, -.18, da * .5), p(R - .155, -.165, da), .034, .028, c) for da in (-.085, 0, .085)]], sk, k=.035, res=.0125)
    return G([q, *[tube(spl([p(R - .15, -.17, da), p(R - .215, -.165, da * 1.1), p(R - .25, -.10, da * 1.1)], 7), [.026, .025, .022, .018, .013, .008, .002], gold) for da in (-.085, 0, .085)]])
def welle(D, amp, n=3):   # Leib schlängelt: alle Punkte wandern radial mit
    L = []
    for o in (D['lb'], D['sf'], D['kf']): w = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', w); w = w.reshape(-1, 3); L.append((o, w, ((D['h'] - ang(w)) % tau)))
    def an(t):
        for o, w, u in L: k = 1 + amp * np.sin(n * u - tau * t) * smooth(.0, .7, np.minimum(u, D['lang'] - u) + .15 * 0); o.data.vertices.foreach_set('co', np.c_[w[:, 0] * k, w[:, 1], w[:, 2] * k].astype(np.float32).ravel()); o.data.update()
    A(an)
@item('frame','w-ouroboros',still=.1,light=dict(rim='#ffd08a',rim2='#7affc8',key=1.1,rimk=1.5),glow=.3,n=48,samples=24,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#f0ffc0',R=1.13,w=.12,k=.28),o['add'].__iadd__(fx.parts(X,Y,t,26,6,(.08,1),(.008,.018),('#ffd04a','#5affb8'),.12,((-1.4,1.4),(-1.4,1.5)),1.6)*smooth(1.0,1.05,np.hypot(X,Y))[...,None])) and None)
def _():
    sk=('metal',dict(r=.27,met=.55,coat=.6)); go=mat('gold','#ffc23a',r=.18); D=ringdrache('#0b8a50','#ffc84a','#ffd46a',sk,go,((0,'#02331e'),(.5,'#0c9a58'),(.85,'#3ae896'),(1,'#d8ffb0')),'#ffb81a','#ffb52e',.98,tau-.36,-.10)
    welle(D,.012); [kralle(a,'#0b8a50',sk,go) for a in(-.55,3.75)]; K,J=D['K'],D['J']; A(lambda t:(J.rotation_euler.__setitem__(0,.30+.10*sin(2*t)),K.rotation_euler.__setitem__(0,-.05*sin(2*t)),K.rotation_euler.__setitem__(2,.08*sin(t))))
AF = lambda t: smooth(.28,.38,t)*(1-smooth(.76,.88,t))
@item('frame','lv-dragon',still=.6,light=dict(rim='#ffb04a',rim2='#ff5a2a',key=1.05,rimk=1.5),glow=.3,n=48,samples=24,mask=0,post=lambda o,X,Y,t:o['add'].__iadd__(fx.parts(X,Y,t,40,6,(.1,1),(.007,.017),('#ffd04a','#ff6a2a'),.14,((-1.4,1.4),(-1.3,1.5)),1.8)*smooth(1.0,1.05,np.hypot(X,Y))[...,None]) is None)
def _():
    sk=('gloss',dict(r=.26,sss=.05,coat=.7,met=.25)); go=mat('gold','#ffc23a',r=.18); D=ringdrache('#c01020','#ffb52e','#ffcf5a',sk,mat('gloss','#fff0cc',r=.2),((0,'#3a020a'),(.5,'#b01020'),(.85,'#ee2e2a'),(1,'#ffb04a')),'#ffd21a','#ffb52e',.86,tau-1.35,.34)
    welle(D,.012); [kralle(a,'#c01020',sk,go) for a in(-.62,3.80)]; K,J,al=D['K'],D['J'],D['al']
    A(lambda t:(J.rotation_euler.__setitem__(0,.08+.03*sin(2*t)+.52*AF(t)),K.rotation_euler.__setitem__(0,-.12*AF(t)+.12*smooth(.08,.26,t)*(1-smooth(.26,.38,t))),K.rotation_euler.__setitem__(2,.05*sin(t))))
    Jet(K,(0,-.28,-.13),(0,-1,-.16),1.45,AF,lip=.33,W=.46,licht=16,w0=.05)
@item('frame','w-phoenix',still=.1,light=dict(rim='#ffb03a',rim2='#ff5a1a',key=.8,rimk=1.4,fill=.4),glow=.3,n=48,samples=24,mask=0,post=lambda o,X,Y,t:phr(o,X,Y,t))
def _():
    G1=((0,'#1c0008'),(.35,'#5a0208'),(.66,'#c81a04'),(.86,'#ff7a0a'),(1,'#ffe070')); G2=((0,'#2a0208'),(.45,'#a00c04'),(.8,'#ff5a06'),(1,'#ffc83a')); G3=((0,'#7a1004'),(.5,'#ff6a08'),(1,'#ffd84a')); W=[]
    for s in(-1,1):
        for ly,(n,L0,L1,w,y,g,em) in enumerate(((13,.46,.86,.115,.16,G1,.42),(12,.30,.52,.09,.08,G2,.4),(14,.17,.25,.06,.0,G3,.38))):
            for i in range(n):
                u=i/(n-1); a=pi/2-s*(.36+2.28*u); el=(L0+(L1-L0)*math.sin(pi*min(1,u*.8+.16))**1.2); d=a+s*(.22+.98*math.sin(pi*min(1,u*.9+.12))**1.1); F=Federn(); F.add(np.eye(4),el*(1+.06*(-1)**i),w,g,.10,s*-.10,(1+.08*(-1)**i)*float(.16+.84*smooth(.02,.34,u)),i+20*ly,14,6); q=F.obj(FM(em)); q.location=P2(a,1.0+.012*ly,y-.004*i); W.append((q,pi/2-d,s,u,ly))
    for k in range(9): i=k-4; F=Federn(); F.add(np.eye(4),.56-.045*abs(i),.062,G1 if i%2 else G2,.05,.12*np.sign(i),1,60+k,16,6); q=F.obj(FM(.42)); q.location=P2(-pi/2+.085*i,.99,.05-.012*(4-abs(i))); W.append((q,pi-.17*i,0,i/4,3))
    torus((0,-.01,0),1.005,.030,mat('gold','#ffb42a',r=.16))
    hs=blob([Pt([(.20,.02,.98),(.15,-.05,1.10),(.07,-.10,1.24)],(.17,.135,.115),'#b01208')],k=.05,res=.02); hf=gefieder(hs,FM(.2),.125,.042,(.35,.1,-1),.042,((0,'#3a0208'),(.45,'#e03a06'),(.8,'#ff9a14'),(1,'#ffdc70')),.22,keep=lambda p:p[:,1]<.12); hs.data.materials[0]=mat('matte','#7a0a08')
    hd,CR=phkopf(.52); hd.scale=(1.62,)*3; hd.location=(.09,-.20,1.21); lamp((-.3,-1.6,1.5),14,.3,'#ffd890')
    def an(t):
        for q,b,s,u,ly in W: q.rotation_euler=(.04*sin(2*t+u),b+(-s*(.10+.05*(ly==0))*sin(2*t-u*.35-.05*ly) if s else .07*sin(2*t+u*.2)),0)
        hd.rotation_euler=(.06*sin(2*t),.03*sin(t),-1.02+.16*sin(t))
        for q,a,i in CR: q.rotation_euler=(-.98-.16*(i%3)+.10*sin(2*t-i*.13),.42*a+.07*sin(2*t+i*.21),0)
    A(an)
def phr(o,X,Y,t):
    r=np.hypot(X,Y); c=dict(c=0*o['c'],a=0*o['a'],add=np.zeros_like(o['add'])); ringfire(c,X,Y,t,fx.FIRE,.8,.46); al=np.clip(o['a'],0,1); f=fx.fire(X,Y+1.6,t,2.4,3,3)[...,None]; o['add']+=c['add']*(1-al*.93)*smooth(1.02,1.16,r)[...,None]; o['add']+=fx.ramp(np.clip(f[...,0]*1.0-.30+.60*smooth(1.15,1.45,r),0,.8)*al[...,0]*smooth(1.1,1.3,r),fx.FIRE)*.6
    o['add']+=fx.parts(X,Y,t,38,6,(.1,1),(.007,.016),('#ffd04a','#ff6a2a'),.14,((-1.4,1.4),(-1.3,1.5)),1.8); o['add']*=smooth(.96,1.01,r)[...,None]
