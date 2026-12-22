from run import *
from av_misc import all_objs, stars_post
import fx
TX={}
def bandmat(cols, scale=1, warp=.25, r=.6):   # Gasplanet: Bänder mit Verwirbelung
    m=bpy.data.materials.new('band'); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; L=nt.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=7; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3)
    sp=n.new('ShaderNodeSeparateXYZ'); ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=warp; ad=n.new('ShaderNodeMapRange'); ad.inputs[1].default_value=-1+warp*.5; ad.inputs[2].default_value=1+warp*.5; rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for i,c in enumerate(cols): e[i].position=i/(len(cols)-1)
    for i,c in enumerate(cols): e[i].color=hexc(c)
    L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],nz.inputs[0]); L.new(tc.outputs['Object'],sp.inputs[0]); L.new(nz.outputs[0],ma.inputs[0]); L.new(sp.outputs[2],ma.inputs[2]); L.new(ma.outputs[0],ad.inputs[0]); L.new(ad.outputs[0],rp.inputs[0]); L.new(rp.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=r; return m
@item('avatar','s-moon',bg=('#2b3f8f','#04061a','stars+nebula','#4a6aff'),light=None,post=stars_post('#fff0c0',10,5),glow=.4)
def _():
    world('#5a78ff','#141a40','#05060f',.35); area((-3.4,-3.2,2.2),e=420,size=1.4,col='#fff0cc'); area((3.6,1.5,-.5),e=120,size=2,col='#5a7aff')
    rg=np.random.default_rng(7); cr=rg.normal(size=(60,3)); cr/=np.linalg.norm(cr,axis=1)[:,None]; rr=np.r_[rg.uniform(.16,.3,9),rg.uniform(.04,.12,51)]
    def dp(P):
        n=P/np.maximum(np.linalg.norm(P,axis=-1,keepdims=True),1e-6); o=0
        for c,q in zip(cr,rr): d=np.linalg.norm(n-c,axis=-1)/q; o=o+q*.22*(smooth(1,.55,d)-.5*np.exp(-((d-1.05)/.14)**2))
        return o-.012*fx.fbm(P[...,0]*5+30,P[...,1]*5+30,P[...,2]*5+30,(64,64,64),4)
    m=blob([E((0,0,0),(.72,.72,.72),'#e8dcbc')],('matte',dict(r=.95)),res=.018,disp=dp,sm=1,paint=[E(c*.72,(q*.75,)*3,'#b8a88a') for c,q in zip(cr[:9],rr)],edge=.05); g=G([m]); g.rotation_euler=(.1,.2,0); A(lambda t:g.rotation_euler.__setitem__(2,tau*t))
    ast=G([ball((0,0,0),.055,mat('gloss','#fff')),cap(.045,70,mat('chrome','#ffb52e'),(0,-.02,.005)),box((0,.01,-.09),(.04,.03,.05),'#f2f4fa',bev=.02),*[tube([(s*.035,0,-.07),(s*.09,-.02,-.1-.03*s)],.017,'#f2f4fa') for s in(-1,1)],*[tube([(s*.02,0,-.13),(s*.03,-.01,-.21)],.02,'#f2f4fa') for s in(-1,1)]]); ast.scale=(1.35,)*3
    A(lambda t:(setattr(ast,'location',(1.0*sin(t),-.95*cos(t),.32*sin(t+.1))),setattr(ast,'rotation_euler',(0,tau*t,tau*t*0+.4))))
@item('avatar','s-planet',bg=('#7a2af0','#0a0424','nebula+stars','#ff5ad0'),light=dict(rim='#ffb0f0',rim2='#7a9aff',key=1.2,fill=.25),post=stars_post('#ffffff',12,8))
def _():
    p=ball((0,0,0),.56,bandmat(['#8a2a1a','#ff8a3a','#ffd08a','#e8602a','#ffe8b8','#c8482a','#ff9a4a','#7a2418']),seg=72); rg=np.random.default_rng(3); g=[p]; rk=[]
    for i,(a,b,c) in enumerate(((.74,.84,'#ffe0b0'),(.86,.9,'#c88a6a'),(.93,1.08,'#ffc98a'))): r=lathe([(a,.006),(b,.006),(b,-.006),(a,-.006),(a,.006)],mat('gloss',c,alpha=.85,r=.4),seg=128); g.append(r)
    me=bm_mesh(lambda B,b:B.ops.create_icosphere(b,subdivisions=1,radius=1)); me.materials.append(mat('matte','#ffe8c8'))
    for i in range(150): a=rg.uniform(0,tau); q=rg.uniform(.72,1.12); o=link(bpy.data.objects.new('r',me)); o.location=(q*math.cos(a),q*math.sin(a),rg.uniform(-.02,.02)); o.scale=rg.uniform(.006,.022,3); rk.append(o)
    R_=G([*rk]); T=G([*g,R_]); T.rotation_euler=(math.radians(18),math.radians(-20),0); T.scale=(.93,)*3; A(lambda t:(R_.rotation_euler.__setitem__(2,tau*t),p.rotation_euler.__setitem__(2,tau*t)))
    m=ball((0,0,0),.11,mat('matte','#9ab8ff',bump=1,bscale=5)); A(lambda t:setattr(m,'location',(.98*cos(t+.1),-.9*sin(t+.1),.5*sin(t+.2))))
@item('avatar','s-alien',bg=('#2af07a','#04240f','rings+stars','#c8ffa0'),light=dict(rim='#c8ff7a',rim2='#7a8aff',key=1.15))
def _():
    c='#6ad83a';d='#2f8a1e'
    h=blob([E((0,0,.1),(.56,.48,.4),c),E((0,-.1,-.28),(.42,.4,.3),c),E((0,.15,-.95),(.42,.36,.5),c),*[E((x,y,z),(q,)*3,d) for x,y,z in((-.45,-.3,.32),(.48,-.28,.25),(.38,-.4,-.3),(-.4,-.38,-.22),(.05,-.33,.46)) for q in(.05,)]],('skin',dict(sss=.4,coat=.7,r=.22)),k=.14,sub=[E((0,-.52,-.3),(.33,.2,.13),'#3a0a2a')],res=.022)
    th=[cone((x,-.45+abs(x)*.25,z),.035,.12,mat('gloss','#fff8d8'),(180 if z>-.3 else 0,0,0),bev=0) for x,z in((-.22,-.22),(-.11,-.2),(0,-.19),(.11,-.2),(.22,-.22),(-.16,-.39),(.05,-.4),(.17,-.38))]; tg=blob([E((.02,-.42,-.38),(.18,.16,.05),'#ff5a9a')],('gloss',{}),res=.018)
    e=[eye(x,y,z,r,iris=i,lid=.18,lidc='#4aa828',ps=.45,look=l) for x,y,z,r,i,l in((-.3,-.4,.12,.15,'#ffb400',(-4,0)),(0,-.48,.24,.19,'#ff4a2a',(0,0)),(.3,-.4,.12,.15,'#ffb400',(4,0)))]; A(lambda t:[q.set(.18+.8*pulse(t,.2+.22*i,.06)) for i,q in enumerate(e)]); A(lambda t:[q.gaze(16*sin(t+.1*i),8*cos(t)) for i,q in enumerate(e)]); an=[]
    for s in(-1,1): q=G([tube(spl([(s*.2,0,.42),(s*.28,-.02,.66),(s*.46,-.06,.8)],8),[.04,.036,.032,.03,.028,.026,.026,.026],mat('skin',c)),ball((s*.47,-.06,.82),.075,mat('glow','#f0ff5a',em=2.5))],(s*.2,0,.42)); sway(q,9,2,.2*s); an.append(q)
    g=G([h,*th,tg,*an]+all_objs(e),(0,0,-.6)); sway(g,4)
def rocket(body='#f4f6ff',acc='#ff3048',win='#4ad8ff'):
    b=lathe(spl([(.13,-.5),(.24,-.3),(.29,.02),(.25,.32),(.13,.6),(.0,.8)],40),mat('gloss',body,r=.15)); n=lathe(spl([(.262,.28),(.225,.4),(.135,.6),(.0,.815)],20),mat('gloss',acc,r=.12)); rg=torus((0,-.255,.1),.115,.03,mat('gold','#ffc24a')); w=ball((0,-.245,.1),(.105,.05,.105),mat('gloss',win,r=.02)); bnd=torus((0,0,-.24),.262,.02,mat('gloss',acc),(0,0,0))
    f=[]
    for a in(0,120,240): p=plate(spl([(.2,-.05),(.42,-.3),(.46,-.66),(.3,-.5),(.16,-.46)],30,True),.05,mat('gloss',acc,r=.12),(0,0,0),(90,0,0),.02); f.append(G([p])); f[-1].rotation_euler[2]=math.radians(a-30)
    nz=lathe([(.1,-.5),(.16,-.62),(.13,-.62)],mat('chrome','#9aa3b8')); riv=[ball((.285*math.sin(a),-.285*math.cos(a),-.05),.012,mat('chrome','#c8d0e0')) for a in np.linspace(0,tau,16)]; return [b,n,rg,w,bnd,*f,nz,*riv]
def flame(o,X,Y,t,ang,base,L=.7,W=.16,k=1.0,st=fx.FIRE):   # Triebwerksstrahl hinter der Figur
    c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang)); u=(X-base[0])*c+(Y-base[1])*s; v=-((-(X-base[0]))*s+(Y-base[1])*c); q=np.clip(v/L,0,1); w=W*(1-q*.75)*(1+.12*sin(4*t)); n=fx.fbm(u*5+20,v*3-t*8+40,t*2,(64,8,2),3,4); d=np.exp(-(u/w)**2*1.4)*(1-q)**.8*(v>-.02)*(1+.9*n); o['b']+=fx.ramp(d*1.25,st)*k
@item('avatar','s-rocket',bg=('#3a5af0','#06082a','stars+nebula','#6a8aff'),light=dict(rim='#8ad8ff',rim2='#ffb06a',key=1.15),post=lambda o,X,Y,t:(flame(o,X,Y,t,-32,(-.36,-.5),.8,.2),speed(o,X,Y,t,-32)))
def _():
    g=G(rocket()); g.rotation_euler=(0,math.radians(32),0); A(lambda t:(setattr(g,'location',(.05+.02*sin(5*t),0,.08+.02*cos(4*t))),[c for c in g.children if 0])); r=G([g]); lamp((-.5,-.5,-.75),10,.2,'#ff9a3a')
def speed(o,X,Y,t,ang,n=16,seed=3,col='#cfe4ff'):
    r=np.random.default_rng(seed); c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang)); u=X*c+Y*s; v=-X*s+Y*c
    for i in range(n): x=r.uniform(-1,1); y=1.3-2.6*((r.random()+t*2)%1); o['b']+=(np.exp(-((u-x)/.007)**2)*np.exp(-((v-y)/.13)**2)*.8)[...,None]*fx.H(col)
@item('avatar','s-ufo',bg=('#1a3a8a','#03081c','stars+nebula','#2ad8a0'),light=dict(rim='#8affd8',rim2='#c08aff',key=1),samples=56,glow=.5,post=lambda o,X,Y,t:beam(o,X,Y,t))
def _():
    b=lathe(spl([(0,.1),(.3,.1),(.62,.03),(.82,-.06),(.8,-.1),(.55,-.17),(.25,-.21),(0,-.21)],50),mat('chrome','#b8c4e8',r=.14)); d=lathe(spl([(.34,.08),(.33,.22),(.22,.38),(0,.44)],20),mat('gloss','#c8f4ff',alpha=.22,r=.04)); al=G([blob([E((0,0,.17),(.12,.11,.1),'#7aea4a'),E((0,0,.27),(.13,.12,.1),'#7aea4a')],('skin',{}),k=.05,res=.015),*beads(.055,-.1,.25,.036,(1,.6,1.3))]); rim=torus((0,0,-.075),.81,.025,mat('gloss','#ff3d8a'),(0,0,0))
    L=[]
    for i in range(14): a=tau*i/14; m=bpy.data.materials.new('x'); m=mat('glow',['#ffe04a','#4affd8','#ff5aa8'][i%3],em=4,r=.5+i*.001); q=ball((.66*math.cos(a),.66*math.sin(a),-.125),.045,m); L.append((q,m,i))
    A(lambda t:[emset(m,1+9*max(0,sin(2*t-i/7))) for q,m,i in L]); u=G([b,d,al,rim,*[q for q,_,_ in L]],(0,0,.0)); u.rotation_euler=(.2,0,0); bob(u,.04,1); u.location[2]=.38; bob(u,.035,1); A(lambda t:(u.rotation_euler.__setitem__(1,.13*sin(t+.2)),u.rotation_euler.__setitem__(2,.4*sin(t+.45))))
    w='#fbf8f2';k_='#2a2228'   # Kuh
    cw=blob([E((0,0,0),(.2,.12,.12),w),E((-.24,-.03,.07),(.09,.08,.085),w),E((-.31,-.05,.03),(.055,.06,.05),'#ffb0b8'),*[C((x,y,-.06),(x*1.1,y,-.21),.035,.03,w) for x in(-.13,.13) for y in(-.06,.06)],E((.05,0,-.12),(.06,.05,.05),'#ffb0b8')],('skin',{}),k=.05,res=.013,paint=[E((.07,-.1,.05),(.08,.1,.07),k_),E((-.08,-.1,-.02),(.05,.1,.05),k_),E((-.22,-.08,.12),(.04,.05,.05),k_)]); cg=G([cw,*[ball((-.29,-.03+.0*s-.09*(s>0),.11),.016,mat('gloss','#0a0810')) for s in(-1,1)],*[cone((-.21,s*.05,.17),.018,.06,mat('gloss','#ffe8c0'),bev=0) for s in(-1,1)],tube(spl([(.19,0,.05),(.28,0,.06),(.31,0,-.06)],8),.011,w)]); cg.scale=(1.2,)*3
    A(lambda t:(setattr(cg,'location',(0,-.2,-.42+.1*sin(t))),setattr(cg,'rotation_euler',(.2*sin(t),.3+.35*sin(t+.2),.3))))
def beam(o,X,Y,t):
    w=.3+(.3-Y)*.42; m=smooth(1.0,.75,np.abs(X)/w)*smooth(.34,.2,Y); r=.6+.4*np.cos((Y*3.2+t*2)*tau)**8; o['b']+=(m*(.35+.35*r)*smooth(-1.3,.3,Y))[...,None]*fx.H('#7affd0'); o['add']+=(m*.1*r)[...,None]*fx.H('#7affd0')
@item('avatar','s-astro',bg=('#4a3ae0','#05041c','nebula+stars','#ff6ac8'),light=dict(rim='#8ae0ff',rim2='#ff9ae0',key=1.2,fill=.7),post=stars_post('#ffffff',14,9))
def _():
    w='#f2f4fb'; h=blob([E((0,.05,.12),(.62,.58,.58),w)],('gloss',dict(r=.2,coat=.8)),sub=[E((0,-.52,.1),(.46,.3,.36))],k=.08,res=.026); rm=tube([(.47*math.cos(a)*1.0,-.36-.12*math.cos(a)**0*0-.13*(1-abs(math.cos(a))**2),.1+.38*math.sin(a)) for a in np.linspace(0,tau,48,endpoint=False)],.035,mat('gold','#ffb52e'),cyc=True)
    vs=ball((0,-.1,.1),(.475,.47,.385),mat('chrome','#ffb347',r=.03)); 
    # Umgebung nur für die Spiegelung im Visier
    e1=ball((-2.6,-5.6,2.2),1.5,bandmat(['#0a3a9a','#1f7de8','#2fae5a','#1f7de8','#f4f8ff','#1a5ad0','#2fae5a','#f4f8ff']),seg=48); e1.visible_camera=False; lamp((-1.5,-8,5),900,.5); [ball((x,-7,z),.09,mat('glow','#fff',em=20)) for x,z in((2.5,3),(3.8,1),(1.4,-1.6),(-4,-2),(4.5,-2.8),(0,4.4))]
    bd=blob([E((0,.15,-.95),(.72,.45,.45),w),C((-.55,.1,-.8),(-.85,-.1,-1.2),.2,.18,w),C((.55,.1,-.8),(.85,-.1,-1.2),.2,.18,w)],('cloth',dict(bump=.5,bscale=10)),k=.12); nk=torus((0,.05,-.46),.42,.09,mat('metal','#a8b2c8'),(0,0,0)); pk=box((0,-.33,-.84),(.22,.06,.13),mat('gloss','#e8ecf6'),(-14,0,0)); bt=[ball((x,-.41,-.8),.032,mat('glow',c,em=2.5)) for x,c in((-.11,'#ff3a4a'),(0,'#ffd84a'),(.11,'#4aff8a'))]; ep=[cyl((s*.62,.02,.12),.15,.1,mat('gloss','#ff4a5a'),(0,90,0)) for s in(-1,1)]; an=tube([(.62,.05,.2),(.66,.05,.75)],.014,mat('chrome','#c8d0e0')); tp=ball((.66,.05,.78),.04,mat('glow','#ff3a4a',em=4))
    A(lambda t:(setattr(e1,'location',(-2.6+5.2*(.5+.5*sin(t)),-5.6,1.6)),e1.rotation_euler.__setitem__(2,tau*t),emset(tp.data.materials[0],1+7*pulse(t,.5,.2)))); g=G([h,rm,vs,nk,*ep,an,tp],(0,0,-.5)); sway(g,5); g2=G([bd,pk,*bt],(0,0,-1)); 
