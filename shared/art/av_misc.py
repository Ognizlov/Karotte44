from run import *
from av_tiere import all_objs, nose, bubbles, ear
import fx
def stars_post(col='#ffffff',n=14,seed=2): 
    r=np.random.default_rng(seed); P=[(r.uniform(-.9,.9),r.uniform(-.8,.9),r.uniform(.1,.24),r.random()) for _ in range(n//2)]
    return lambda o,X,Y,t: fx.add_glints(o['b'],X,Y,t,P,col,1.6)
# ---------- Fantasy ----------
@item('avatar','s-slime',bg=('#6b3df0','#170838','rad','#c8ff6a'),light=dict(rim='#d8ff8a',rim2='#7affd8',key=1.2),samples=56,post=lambda o,X,Y,t:o['b'].__iadd__((np.exp(-((X/.75)**2+((Y+.35)/.55)**2))*.9)[...,None]*fx.H('#7dff3a')))
def _():
    m=('jelly',dict(tr=.62,r=.06,ior=1.2,sss=.3,coat=1,em=.22)); g1='#9dff5a'
    h=blob([E((0,0,-.35),(.72,.55,.5),g1),E((0,0,.1),(.45,.4,.42),g1),*[C((x,-.1,z),(x*1.1,-.12,z-l),.13,.09,g1) for x,z,l in((-.6,-.5,.3),(.62,-.45,.32),(.2,-.55,.3),(-.2,-.6,.25))],E((.0,.02,.4),(.2,.2,.16),g1)],m,k=.25,res=.035)
    e=[]
    for x,y,z,r,l in((-.17,-.28,.0,.21,(-4,0)),(.27,-.3,.14,.15,(8,4)),(.12,-.32,-.32,.1,(0,-10))): q=eye(x,y-.18,z,r,iris='#ff3d6a',look=l,ps=.5); e.append(q)
    mt=blob([E((0,-.56,-.42),(.26,.08,.09),'#1c0a24'),],res=.018); th=[cone((-.17+.085*i,-.62,-.36-.012*(2-abs(2-i))),.032,.09,mat('gloss','#fffdf0'),(180,0,0),bev=0) for i in range(5)]
    co=[G([cyl((0,0,0),.1,.03,mat('gold','#ffb52e'),(90,0,0),bev=.01)],(x,-.05,z)) for x,z in((-.45,-.55),(.45,-.35),(.1,-.7))]; [spin(c,1,2,i*.3) for i,c in enumerate(co)]
    g=G([h,mt,*th,*co]+all_objs(e),(0,0,-.85)); A(lambda t:setattr(g,'scale',(1+.05*sin(2*t),1+.05*sin(2*t),1-.065*sin(2*t)))); [A(lambda t,q=q,i=i:q.gaze(16*sin(t+i*.33),10*cos(t+i*.2))) for i,q in enumerate(e)]
@item('avatar','s-ghost',bg=('#4a5cff','#0a0828','nebula+stars','#8a5cff'),light=dict(rim='#8ad8ff',rim2='#d08aff',key=1),glow=.5)
def _():
    w='#eef4ff'; fold=lambda P:.035*np.sin(np.arctan2(P[...,1],P[...,0])*9)*smooth(.1,-.9,P[...,2])
    h=blob([E((0,0,.2),(.5,.46,.52),w),C((0,0,.1),(0,.05,-1.1),.5,.62,w),C((-.42,-.1,-.05),(-.82,-.35,.2),.14,.09,w),C((.42,-.1,-.05),(.82,-.35,.2),.14,.09,w)],('skin',dict(sss=.5,r=.4,coat=.2)),k=.2,disp=fold)
    e=[blob([E((s*.18,-.42,.25),(.105,.1,.15),'#0a0618',rot=(0,s*-10,0))],('gloss',{}),res=.015) for s in(-1,1)]; p=[ball((s*.18,-.535,.24),.028,mat('glow','#7ae8ff',em=8)) for s in(-1,1)]
    mt=blob([E((0,-.46,-.1),(.2,.1,.13),'#0a0618')],('gloss',{}),res=.015); tg=blob([E((.05,-.55,-.2),(.09,.1,.08),'#ff4a7a'),C((.06,-.6,-.22),(.09,-.66,-.36),.06,.045,'#ff4a7a')],('gloss',{}),k=.05,res=.015)
    fl=[ball((x,y,z),.035,mat('glow','#8affff',em=12)) for x,y,z in((-.8,-.55,-.4),(.75,-.6,-.55),(.6,-.4,.75))]; [bob(f,.12,1,i*.3) for i,f in enumerate(fl)]
    g=G([h,*e,*p,mt,tg],(0,0,-.4)); bob(g,.05); sway(g,6,1,.2); A(lambda t:[q.location.__setitem__(0,s*.18+.03*sin(t)) for q,s in zip(p,(-1,1))])
def scales(k=.012,f=26): return lambda P:-k*np.abs(np.sin(P[...,0]*f+np.floor(P[...,2]*f/3)*1.57)*np.sin(P[...,2]*f))
@item('avatar','s-dragon',bg=('#ff9a5a','#7a1230','rays+bokeh','#ffe0a0'),light=dict(rim='#ffe08a',rim2='#ff5a7a',key=1.15),post=lambda o,X,Y,t:smoke2(o,X,Y,t))
def _():
    c='#2fc46a';d='#0f7a48';y='#ffe08a'
    h=blob([E((0,.05,.12),(.52,.46,.44),c),E((0,-.4,-.12),(.36,.36,.24),c),E((-.17,-.7,-.02),(.09,.08,.075),c),E((.17,-.7,-.02),(.09,.08,.075),c),E((0,.2,-.85),(.55,.42,.55),c),*[E((s*.25,-.33,.32),(.18,.12,.08),d,rot=(0,s*16,0)) for s in(-1,1)]],('skin',dict(sss=.15,r=.35,coat=.4)),k=.13,disp=scales(),res=.022,sub=[E((s*.17,-.79,.0),(.04,.06,.035),'#0b3a22') for s in(-1,1)],paint=[E((0,-.35,-.8),(.3,.4,.5),y),E((0,-.5,-.33),(.34,.5,.1),'#8af0a0')])
    hr=[tube(spl([(s*.26,.05,.48),(s*.4,.08,.7),(s*.42,-.02,.95)],10),[.1-.0095*i for i in range(10)],mat('gloss','#fff0c8',r=.3)) for s in(-1,1)]; sp=[cone((0,-.14+.12*i,.6-.03*i*i),.07,.2,mat('gloss','#ff8a2a',r=.3),(-14*i+14,0,0)) for i in range(3)]
    er=[]
    for s in(-1,1): q=plate(spl([(0,0),(.16,.16),(.42,.2),(.3,.02),(.36,-.12),(.14,-.12)],30,True),.02,mat('skin','#ff8a5a',sss=.5),(s*.44,.05,.12),(90,0,0),.012); q.scale=(s,1,1); g_=G([q],(s*.44,.05,.12)); twitch(g_,s*-20,.3); er.append(g_)
    ey=eyes(.23,-.42,.19,.15,iris='#ffd21e',pupil='slit',lid=.2,lidc='#1f9a54',tilt=-14,low=.2); tt=[cone((s*x,-.68+.1*abs(x)*3,-.235),.028,.085,mat('gloss','#fffdf0'),(180,0,0),bev=0) for s in(-1,1) for x in(.1,.24)]
    m=tube(spl([(-.33,-.5,-.12),(-.2,-.7,-.205),(0,-.77,-.2),(.2,-.7,-.205),(.33,-.5,-.12)],20),.014,'#0b3a22')
    g=G([h,*hr,*sp,*er,*tt,m]+all_objs(ey),(0,0,-.5)); sway(g,4); breathe(g,.012,2)
def smoke2(o,X,Y,t):
    for s in(-1,1):
        for i in range(5): u=(t+i/5)%1; a=.32*(1-u)**1.5*min(1,u*8); d=np.exp(-(((X-s*(.2+.32*u))**2+(Y+.02-.35*u*u+.12*u)**2)/(.05+.13*u)**2)); o['add']+=(d*a)[...,None]*fx.H('#ffe8d8')
@item('avatar','s-crystal',bg=('#3a1a8a','#07031c','nebula+stars','#5a7aff'),light=dict(rim='#8af0ff',rim2='#ff7af0',key=1.4,fill=1.2),samples=72,glow=.6,post=lambda o,X,Y,t:fx.add_glints(o['add'],X,Y,t,[(-.2,.5,.35,.1),(.4,.05,.25,.5),(-.5,-.1,.22,.75)],'#e0f8ff',1.6))
def _():
    C_=[(0,0,.26,1.5,0,0,'#7ac8ff'),(-.3,-.1,.17,1.0,-24,6,'#b78bff'),(.32,-.08,.18,1.08,24,4,'#6af0ff'),(-.52,.05,.12,.66,-46,0,'#ff8ae8'),(.55,.02,.12,.62,48,0,'#8a9bff'),(.1,-.3,.13,.62,9,18,'#ff9af0'),(-.14,-.32,.1,.45,-14,24,'#8affea')]
    P=[]
    for x,y,r,h,a,b,c in C_: q=gem((x,y,-.85),r,h,mat('ice',c,tr=.9,r=.02,ior=1.5,em=.35),(b,a,0),6); q.rotation_euler[2]=x*5; P.append(q)
    rk=blob([E((x,0,-.92),(.3,.3,.16),'#2a2050') for x in(-.4,0,.4)],('matte',dict(bump=.8)),k=.1); g=G([*P,rk],(0,0,0)); A(lambda t:g.rotation_euler.__setitem__(2,.35*sin(t)))
    l=lamp((0,-.05,-.5),26,.15,'#a8d8ff'); A(lambda t:setattr(l.data,'energy',22+14*sin(t)))
@item('avatar','s-wizard',bg=('#5a3df0','#0c0630','nebula+stars','#b06aff'),light=dict(rim='#8ad0ff',rim2='#ff8af0',key=1.15),glow=.55,post=lambda o,X,Y,t:(fx.add_glints(o['add'],X,Y,t,[(.62,.12,.4,.0),(.4,.4,.2,.4),(.85,.35,.2,.7)],'#aef4ff',1.3)))
def _():
    s_='#f2b98c';v='#5b2ad8'
    f=blob([E((0,0,-.05),(.36,.34,.36),s_),E((0,-.38,-.06),(.1,.12,.11),'#e8946a'),E((-.17,-.27,-.1),(.13,.12,.1),'#ee9f78'),E((.17,-.27,-.1),(.13,.12,.1),'#ee9f78')],('skin',{}),k=.07)
    bd=blob([E((0,-.08,-.5),(.4,.3,.35),'#f4f6ff'),C((0,-.15,-.6),(0,-.25,-1.1),.32,.12,'#f4f6ff'),E((-.17,-.36,-.21),(.17,.1,.07),'#f4f6ff',rot=(0,18,0)),E((.17,-.36,-.21),(.17,.1,.07),'#f4f6ff',rot=(0,-18,0))],k=.08); fur(bd,26000,.17,(0,-.1,-1.5),curl=.012,w=.005,jit=.25)
    bw=[]
    for s in(-1,1): q=blob([E((s*.17,-.36,.16),(.14,.06,.045),'#f4f6ff',rot=(0,s*-14,0))]); fur(q,4000,.09,(s*.9,-.2,.3)); bw.append(q)
    ey=eyes(.15,-.31,.05,.075,iris='#3ad8ff',em=1.2,lid=.3,lidc='#e39d72',ps=.35)
    ht=lathe(spl([(.7,-.0),(.68,.03),(.5,.05),(.4,.12),(.33,.4),(.22,.72),(.09,1.0),(.0,1.08)],40),mat('cloth',v,sheen=1,bump=.4,bscale=14),(0,.04,.25),(-5,0,0)); ht.modifiers.new('s','SOLIDIFY').thickness=.03
    for v_ in ht.data.vertices: z=v_.co.z; v_.co.x+=.5*max(0,z-.45)**2*1.6; v_.co.y-=.12*max(0,z-.4)
    bnd=torus((0,.03,.37),.385,.05,mat('gold','#ffb52e'),(-5,0,0)); st=[plate(star2(5,r,r*.42),.02,mat('glow','#ffd84a',em=2.2),(x,y,z),(80,a,0),.008) for x,y,z,r,a in((-.12,-.35,.56,.09,10),(.13,-.27,.78,.06,-20),(.2,-.36,.5,.045,30))]
    rb=blob([E((0,.15,-1.05),(.8,.4,.45),v)],('cloth',{})); sf=tube([(.62,-.45,-1.2),(.62,-.45,0)],.035,mat('matte','#6b4526',bump=1)); orb=ball((.62,-.45,.12),.12,mat('glow','#5ae8ff',em=5)); cl=[tube(spl([(.62,-.45,-.02),(.62+.15*math.cos(a),-.45+.15*math.sin(a),.08),(.62+.06*math.cos(a),-.45+.06*math.sin(a),.25)],8),.018,mat('matte','#6b4526')) for a in(0,2.1,4.2)]; lp=lamp((.55,-.6,.12),14,.1,'#6ae8ff')
    A(lambda t:(emset(orb.data.materials[0],4+3*sin(2*t)),setattr(lp.data,'energy',13+7*sin(2*t)))); g=G([f,bd,*bw,ht,bnd,*st]+all_objs(ey),(0,0,-.5)); sway(g,3)
@item('avatar','s-unicorn',bg=('#ffb8f0','#6a4ae8','rays+bokeh','#ffffff'),light=dict(rim='#ffd0f8',rim2='#8ae8ff',key=1.2),post=lambda o,X,Y,t:fx.add_glints(o['add'],X,Y,t,[(-.55,.75,.35,0),(-.2,.9,.2,.4),(.7,.5,.2,.7),(-.8,.2,.2,.55)],'#fff8d0',1.4))
def _():
    w='#ffffff';ex=[(-.27,-.36,.12),(.17,-.5,.12)]
    h=blob([E((.0,.05,.16),(.4,.46,.42),w),C((-.05,-.2,.0),(-.16,-.68,-.42),.3,.2,w),E((-.18,-.75,-.45),(.22,.2,.18),'#ffd9e8'),C((.1,.2,0),(.35,.4,-1.1),.36,.55,w)],k=.2,sub=[E((-.29,-.9,-.42),(.03,.06,.045),'#c06a90'),E((-.12,-.95,-.43),(.03,.06,.045),'#c06a90')]); fur(h,42000,.035,(0,.3,-.7),lenf=clear(ex,.13),cvar=.05)
    RB=['#ff4a7a','#ff9a3a','#ffe04a','#5ae87a','#4ac8ff','#a06aff']
    mn=blob([Pt([(.12,.02,.6),(.34,.12,.58),(.55,.2,.1),(.7,.1,-.9)],(.12,.2,.26,.24),w),E((.04,-.16,.56),(.13,.1,.09),w)],k=.1)
    fur(mn,34000,.34,(.9,-.1,-1.3),curl=.035,w=.006,jit=.18,colf=lambda p,c:np.array([hexc(q)[:3] for q in RB])[(np.floor((np.arctan2(p[:,0]-.1,p[:,2]+.6)*2.4+p[:,1]*1.4)*2.2).astype(int))%6])
    hn=tube([(-.04,-.3,.45),(-.12,-.5,1.02)],[.085,.004],mat('gold','#ffc23a'),smooth_=False); sw=tube([(-.04-.08*u+.08*(1-u)*math.cos(u*40),-.3-.2*u+.08*(1-u)*math.sin(u*40),.45+.57*u) for u in np.linspace(0,.96,120)],[.018*(1-.8*u) for u in np.linspace(0,1,120)],mat('gold','#fff0a8',r=.1))
    ey=[eye(-.27,-.36,.12,.115,iris='#8a4af0',lid=.22,lidc='#ffd9f0',look=(-14,0),sc=(.8,1,1.1)),eye(.17,-.5,.12,.125,iris='#8a4af0',lid=.22,lidc='#ffd9f0',look=(-4,0))]; A(lambda t:[e.set(.22+.78*pulse(t,.7,.07)) for e in ey])
    g=G([h,mn,hn,sw,ear(-1,(.25,.05,.5),(.34,-.02,.82),.11,.03,w,'#ffc0d8',.03,4000,sub=(.06,.1,.13)),ear(1,(.24,.05,.52),(.34,-.02,.84),.11,.03,w,'#ffc0d8',.03,4000,sub=(.06,.1,.13))]+all_objs(ey),(.2,0,-.8)); g.location=(.17,0,-.9); g.scale=(.95,)*3; sway(g,4)
# ---------- Essen ----------
@item('avatar','s-donut',bg=('#ff9ad0','#a01a6a','half','#ffe0f4'),light=dict(rim='#ffe0f0',rim2='#8ae8ff',key=1.2))
def _():
    R,r=.52,.27; wv=lambda a:.03+.05*np.sin(a*5)+.03*np.sin(a*8+1); bite=[E((.62,-.05,.52),(.17,.4,.17)),E((.78,-.05,.3),(.15,.4,.15)),E((.42,-.05,.72),(.15,.4,.15))]
    d=blob([Tr((0,0,0),R,r,'#d98a3c')],('skin',dict(r=.6,sss=.3,bump=.25,bscale=16)),res=.024,sub=bite,paint=[Tr((0,0,0),R+.27,.05,'#f7cf8a')]+[E(b.lo*.5+b.hi*.5,(b.hi-b.lo)*.52,'#ffe3a8') for b in bite])
    ic=S(lambda P:np.maximum(np.hypot(np.hypot(P[...,0],P[...,2])-R,P[...,1])-r-.035,P[...,1]+.02+wv(np.arctan2(P[...,2],P[...,0]))),'#ff5ab0',(-.85,-.35,-.85),(.85,.1,.85)); gl=blob([ic],('gloss',dict(r=.08,sss=.2)),res=.022,sub=bite,sm=5); sp=[];rg=random.Random(4)
    for i in range(70):
        a=rg.uniform(0,tau);b=rg.uniform(-1.0,1.0);x=(R+(r+.04)*math.sin(b))*math.cos(a);z=(R+(r+.04)*math.sin(b))*math.sin(a);y=-(r+.04)*math.cos(b)
        if (x-.62)**2+(z-.52)**2<.07 or (x-.78)**2+(z-.3)**2<.05 or (x-.42)**2+(z-.72)**2<.05: continue
        u=rg.uniform(0,pi); dx,dz=.045*math.cos(u),.045*math.sin(u); sp.append(tube([(x-dx,y,z-dz),(x+dx,y,z+dz)],.017,mat('gloss',rg.choice(['#ffe04a','#4ae0ff','#ffffff','#7aff6a','#a06aff','#ff8a2a'])),smooth_=False))
    g=G([d,gl,*sp]); A(lambda t:(g.rotation_euler.__setitem__(0,math.radians(14+8*sin(t))),g.rotation_euler.__setitem__(2,math.radians(20*cos(t))))); bob(g,.04,1,.3)
@item('avatar','s-avocado',bg=('#d8f07a','#2f7a2a','rays','#fbffe0'),light=dict(rim='#fbffd0',rim2='#ffe08a',key=1.15))
def _():
    pr=lambda s,y=0,q=1:[E((0,y,-.25),(.52*s,.4*q,.52*s)),E((0,y,.3),(.3*s,.28*q,.38*s))]
    cut=Bx((0,-1.0,0),(2,1.02,2),.0); sh=blob(pr(1.0),('gloss',dict(r=.4,bump=1,bscale=30)),k=.35,base='#24451a',sub=[Bx((0,-1.0,0),(2,.96,2),.0,'#e8f58a')],res=.022)
    fl=S(lambda P:np.maximum(field(P,pr(.93),.35)[0],P[...,1]+.06-.0),None,(-.6,-.12,-.8),(.6,.4,.7)); 
    def fc(P): q=field(P,pr(.93),.35)[0]; return np.array([hexc('#5fae2a')[:3],hexc('#b8e04a')[:3],hexc('#fbf6a8')[:3]])
    m=blob([fl],('skin',dict(r=.35,coat=.5,sss=.4)),res=.02,base='#fbf3a0',sub=[E((0,-.08,-.28),(.235,.2,.235),'#e8d47a')],paint=[S(lambda P:-(field(P,pr(.8),.35)[0]),'#cfe86a',(0,)*3,(1,)*3),S(lambda P:-(field(P,pr(.9),.35)[0]),'#6fb52e',(0,)*3,(1,)*3)],edge=.05)
    pit=ball((0,0,0),.215,mat('gloss','#7a4420',r=.18,noise='#4a2410',nscale=3)); pit.location=(0,-.1,-.28); g=G([sh,m,pit],(0,0,-.1)); sway(g,9); A(lambda t:(pit.location.__setitem__(1,-.1-.55*smooth(.3,.5,t)*(1-smooth(.62,.8,t))),pit.rotation_euler.__setitem__(2,tau*smooth(.3,.8,t)),g.rotation_euler.__setitem__(2,.35*sin(t))))
@item('avatar','s-pizza',bg=('#ffb04a','#a81a1a','rays+half','#ffe9a0'),light=dict(rim='#fff0b0',rim2='#ff8a5a',key=1.2))
def _():
    ch='#ffc22e'; tri=lambda P:np.maximum(np.maximum(np.abs(P[...,0])*.93-(P[...,2]+.78)*.42,P[...,2]-.45),np.abs(P[...,1])-.05)-.03
    base=blob([S(lambda P:tri(P-np.array((0,.09,0))),'#e09a48',(-.65,-.1,-.85),(.65,.25,.55))],('skin',dict(r=.7,bump=.5)),res=.024)
    chz=blob([S(tri,ch,(-.65,-.12,-.85),(.65,.12,.55)),*[C((x,-.04,z),(x*1.0,-.05,z-l),.06,.045,ch) for x,z,l in((-.28,-.12,.32),(.2,-.3,.38),(.38,.1,.3),(-.05,-.6,.38))],*[E((x,-.05,z),(.09,.05,.08),'#ffd95a') for x,z in((-.2,.3),(.25,.0),(.05,-.35))]],('gloss',dict(r=.22,sss=.35)),k=.09,res=.022)
    cr=blob([Pt([(-.66,.0,.42),(-.33,-.04,.55),(0,-.05,.58),(.33,-.04,.55),(.66,.0,.42)],(.12,.15,.16,.15,.12),'#c97a30')],('skin',dict(r=.55,noise=None,bump=.6)),paint=[E((x,-.15,.64),(.13,.12,.05),'#8a4a1a') for x in(-.4,.05,.45)],edge=.05)
    pp=[G([cyl((x,-.1,z),.135,.05,mat('gloss','#c8241c',r=.3,noise='#8a1410',nscale=12),(90,0,0),bev=.02),torus((x,-.12,z),.125,.016,'#a01814')],(x,-.1,z)) for x,z in((-.24,.22),(.22,.27),(.02,-.12))]; ol=[torus((x,-.11,z),.05,.024,mat('gloss','#1c1a22'),(100,10,0)) for x,z in((-.02,.33),(.16,.03),(-.12,-.38+.2))]
    lf=[plate(spl([(0,-.12),(.07,0),(0,.13),(-.07,0)],24,True),.01,mat('gloss','#3fae3a',r=.35),(x,-.15,z),(75,a,0),.006) for x,z,a in((-.05,.12,50),(.3,.1,-30),(0,-.42,10))]
    g=G([base,chz,cr,*pp,*ol,*lf],(0,0,.1)); sway(g,7); A(lambda t:(g.rotation_euler.__setitem__(2,.35*sin(t+.25)),g.rotation_euler.__setitem__(0,-.1)))
@item('avatar','s-sushi',bg=('#ff8a7a','#8a1030','rad+rings','#ffffff'),light=dict(rim='#ffffff',rim2='#ffc08a',key=1.2))
def _():
    rg=np.random.default_rng(2); rc=blob([E((0,0,-.22),(.62,.36,.26),'#fff')],('matte',{}),k=.1); gr=[]
    v,f,_=BL[rc.name]; q=v[rg.choice(len(v),620)]; me=bm_mesh(lambda B,b:B.ops.create_uvsphere(b,u_segments=10,v_segments=6,radius=1)); me.materials.append(mat('skin','#fffdf4',r=.35,coat=.4)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    for p in q: o=link(bpy.data.objects.new('g',me)); o.location=p; o.scale=(.03,.03,.062); o.rotation_euler=rg.uniform(0,3,3); gr.append(o)
    sl=S(lambda P:np.hypot(P[...,0]/.8,P[...,1]/.46)*0+np.maximum(np.hypot(np.maximum(np.abs(P[...,0])-.45,0),np.maximum(np.abs(P[...,1])-.18,0))-.27,np.abs(P[...,2]-.12+.32*P[...,0]**2+.35*P[...,1]**2)-.075)*.8,'#ff7a3a',(-.8,-.5,-.35),(.8,.5,.3))
    sm_=blob([sl],('gloss',dict(r=.12,sss=.5)),res=.02,paint=[S(lambda P,c=c:np.abs(P[...,0]+P[...,1]*.35-c+.05*np.sin(P[...,2]*9+P[...,1]*6))-.02,'#ffd0b0',(0,)*3,(1,)*3) for c in np.linspace(-.62,.62,8)],edge=.012,sm=3)
    n=S(lambda P:np.maximum(np.abs(field(P,[E((0,0,-.1),(.67,.45,.36))],.1)[0])-.018,np.abs(P[...,0])-.12),'#10241a',(-.15,-.55,-.5),(.15,.55,.35)); nb=blob([n],('matte',dict(r=.5,bump=.8,bscale=20)),res=.018)
    cs=G([tube([(-.1+.1*i,-.75,-.02-.05*i),(1.5,-.2,1.25-.12*i)],[.035,.05],mat('gloss',['#1c1a22','#1c1a22'][i])) for i in(0,1)],(1.5,-.2,1.2)); g=G([sm_,nb,rc,*gr],(0,0,-.1)); g.scale=(1.12,)*3; g.rotation_euler=(.12,0,.3); bob(g,.05,1); A(lambda t:(cs.rotation_euler.__setitem__(1,math.radians(3*sin(t))),g.rotation_euler.__setitem__(2,.35+.2*sin(t+.3))))
@item('avatar','s-burger',bg=('#ffd45a','#d9481e','rays+half','#fff6d0'),light=dict(rim='#fff0b0',rim2='#ff9a7a',key=1.2))
def _():
    L=[]; dome=blob([S(lambda P:np.maximum(E((0,0,0),(.66,.62,.42)).f(P),-P[...,2]-.02)-.02,'#e8963a',(-.7,-.66,-.06),(.7,.66,.46))],('gloss',dict(r=.28,coat=.6)),res=.028,paint=[E((0,0,-.02),(.9,.9,.06),'#ffd998')],edge=.05); rg=random.Random(1); se=[]
    for i in range(46): a=rg.uniform(0,tau); b=rg.uniform(.05,1.05); x,y,z=.68*math.sin(b)*math.cos(a),.64*math.sin(b)*math.sin(a),.44*math.cos(b); q=ball((x,y,z),(.022,.022,.036),mat('gloss','#fff4d8',r=.3)); q.rotation_euler=(rg.random()*3,rg.random()*3,0); se.append(q)
    L.append((G([dome,*se]),.3)); wav=lambda A_,f,T:S(lambda P:np.maximum(np.hypot(P[...,0],P[...,1])-.7-.04*np.sin(np.arctan2(P[...,1],P[...,0])*f),np.abs(P[...,2]-A_*np.sin(np.arctan2(P[...,1],P[...,0])*f)*smooth(.3,.7,np.hypot(P[...,0],P[...,1])))-T)*.6,None,(-.78,-.78,-.16),(.78,.78,.16))
    L.append((blob([wav(.075,11,.02)],('skin',dict(r=.35)),res=.022,base='#5fd03a',paint=[]),.2)); L.append((G([cyl((x,y,0),.31,.075,mat('gloss','#e8281c',r=.15,sss=.3),bev=.03) for x,y in((-.3,-.25),(.32,-.2),(0,.3))]),.1))
    ck=blob([S(lambda P:np.maximum(np.maximum(np.abs(P[...,0]),np.abs(P[...,1]))-.62,np.abs(P[...,2]+.32*np.maximum(np.hypot(P[...,0],P[...,1])-.62,0)*1.5)-.022)*.7,'#ffb81e',(-.66,-.66,-.3),(.66,.66,.06))],('gloss',dict(r=.25,sss=.3)),res=.024); ck.rotation_euler[2]=.78; L.append((G([ck]),.03))
    L.append((blob([S(lambda P:np.maximum(np.hypot(P[...,0],P[...,1])-.66,np.abs(P[...,2])-.1),'#5a2c16',(-.7,-.7,-.12),(.7,.7,.12))],('gloss',dict(r=.45,coat=.5)),res=.026,disp=lambda P:.05*fx.fbm(P[...,0]*7+30,P[...,1]*7+30,P[...,2]*7+30,(64,64,64),3)-.02),-.09)); L.append((cyl((0,0,0),.64,.2,mat('gloss','#e8a04a',r=.35),bev=.07),-.27))
    zs=[.32,.2,.11,.02,-.11,-.3]; g=G([l for l,_ in L],(0,0,-.05)); g.rotation_euler=(.17,0,0)
    A(lambda t:([l.location.__setitem__(2,z*(1+.72*(smooth(.12,.38,t)-smooth(.6,.74,t)))-.07) for (l,_),z in zip(L,zs)],g.rotation_euler.__setitem__(2,tau/4*0+.5*sin(t)),L[2][0].rotation_euler.__setitem__(2,tau*t)))
@item('avatar','s-icecream',bg=('#9ae8ff','#3a5ae8','rad+bokeh','#ffffff'),light=dict(rim='#ffffff',rim2='#ff9ad8',key=1.2))
def _():
    cn=lathe([(.02,-1.02),(.34,-.1),(.36,-.08)],mat('skin','#e8a04a',r=.55),(0,0,0)); gd=[tube([((.02+.33*u)*math.cos(a0+s*u*2.6)*1.03,(.02+.33*u)*math.sin(a0+s*u*2.6)*1.03,-1.02+.92*u) for u in np.linspace(0,1,16)],.013,mat('skin','#c97a28')) for s in(-1,1) for a0 in np.linspace(0,tau,9,endpoint=False)]
    nz=lambda P:.05*fx.fbm(P[...,0]*5+30,P[...,1]*5+30,P[...,2]*5+30,(64,64,64),4); sc=lambda c,x,z,r,dr:blob([E((x,0,z),(r,r,r*.95),c),*[E((x+r*.92*math.cos(a),r*.92*math.sin(a),z-r*.55),(.1,.1,.08),c) for a in np.linspace(0,tau,11)],*dr],('skin',dict(r=.3,sss=.45,coat=.4)),k=.07,disp=nz,res=.024)
    A1=sc('#ff7ab8',-.2,.12,.33,[C((-.3,-.3,.0),(-.31,-.31,-.4),.06,.05,'#ff7ab8')]); B1=sc('#8af0c8',.22,.1,.31,[C((.25,-.29,.0),(.26,-.3,-.28),.055,.045,'#8af0c8')]); C1=sc('#fff0c0',.0,.5,.31,[])
    sauce=blob([S(lambda P:np.maximum(np.linalg.norm(P-np.array((0,0,.5)),axis=-1)-.335,-(P[...,2]-.52-.09*np.sin(np.arctan2(P[...,1],P[...,0])*6))),'#5a2410',(-.36,-.36,.38),(.36,.36,.86))],('gloss',dict(r=.05)),res=.022,sm=4); ch=ball((.02,-.05,.87),.1,mat('gloss','#e01030',r=.05,sss=.3)); sm=tube(spl([(.02,-.05,.93),(.08,-.06,1.05),(.2,-.08,1.12)],8),.012,'#4a7a2a'); wf=cyl((.36,.05,.62),.05,.62,mat('skin','#d98a3c',r=.5,bump=.6,bscale=22),(0,28,0)); sp=[tube([(x,y,z),(x+.04,y,z+.03)],.013,mat('gloss',c),smooth_=False) for x,y,z,c in((-.14,-.31,.62,'#ffe04a'),(.1,-.33,.6,'#4ae0ff'),(-.02,-.29,.7,'#ff5a9a'),(.2,-.25,.66,'#7aff6a'),(-.24,-.2,.63,'#fff'))]
    g=G([cn,*gd,A1,B1,C1,sauce,ch,sm,wf,*sp],(0,0,-.9)); g.scale=(.93,)*3; sway(g,6); A(lambda t:g.rotation_euler.__setitem__(2,.35*sin(t+.25)))
