from run import *
from av_tiere import all_objs, nose, bubbles, ear, wmouth, chest, whisk
from av_misc import stars_post
from av_space import rocket, flame, speed, bandmat
import fx
def steam(o,X,Y,t,x=0,y=.35,k=.6,w=.1,col='#ffffff',seed=1,amp=.16,h=.9):
    v=(Y-y)/h; q=np.clip(v,0,1); n=fx.fbm(X*3+20,Y*2.6-t*4+40,t*2,(64,4,2),4,seed); u=(X-x-amp*np.sin(q*5-t*tau)*q+n*.22*q)/(w+.22*q); d=np.exp(-u*u*1.5)*smooth(0,.12,v)*(1-smooth(.45,1,v))*(.75+1.1*n); o['add']+=(np.clip(d,0,1)*k)[...,None]*fx.H(col)
@item('avatar','m-coffee',bg=('#d89a5a','#3a1a0c','rad+bokeh','#ffe0b0'),light=dict(rim='#ffd8a0',rim2='#ff9a6a',key=1.2),post=lambda o,X,Y,t:(steam(o,X,Y,t,-.16,.22,.5),steam(o,X,Y,t,.16,.22,.45,seed=5)))
def _():
    c='#1f6f78'; cup=lathe(spl([(0,-.62),(.3,-.62),(.42,-.5),(.5,-.1),(.53,.2),(.5,.2),(.46,-.1),(.38,-.46),(0,-.52)],60),mat('gloss',c,r=.12)); bd=torus((0,0,.2),.515,.022,mat('gloss','#e8d0a0'),(0,0,0)); hd=tube(spl([(.47,0,.08),(.78,0,.12),(.82,0,-.2),(.62,0,-.38),(.4,0,-.36)],20),.06,mat('gloss',c,r=.12)); pl=lathe(spl([(0,-.68),(.4,-.7),(.8,-.6),(.86,-.56),(.8,-.57),(.4,-.65),(0,-.64)],40),mat('gloss','#e8d0a0',r=.15))
    cf=cyl((0,0,.1),.485,.02,mat('gloss','#6b3a1a',r=.06),bev=0,seg=96); lt=[plate(heart2(.27*q),.008,mat('gloss',c_,r=.2),(0,0,0),(0,0,180),.004) for q,c_ in((1,'#fbeed8'),(.62,'#a8683a'),(.36,'#fbeed8'))]; L=G(lt); L.location=(0,-.06,.118); [setattr(l,'location',(0,.0,.013*i)) for i,l in enumerate(lt)]
    bn=[blob([E((0,0,0),(.075,.055,.045),'#4a2410')],('gloss',dict(r=.25)),sub=[Bx((0,0,.045),(.08,.008,.02),.0,'#1f0d06')],res=.012) for i in range(5)]; [setattr(b,'location',p) or setattr(b,'rotation_euler',(1.2,i,i*2)) for i,(b,p) in enumerate(zip(bn,((-.55,-.55,-.6),(.5,-.6,-.6),(.68,-.45,-.56),(-.72,-.35,-.55),(.1,-.75,-.62))))]
    g=G([cup,bd,hd,pl,cf,L,*bn]); g.rotation_euler=(.62,0,0); g.location=(-.08,0,-.06); A(lambda t:(g.rotation_euler.__setitem__(2,.12*sin(t)),L.rotation_euler.__setitem__(2,tau*t)))
@item('avatar','m-heart',bg=('#ff5a8a','#5a0424','rings+rad','#ffd0e0'),light=dict(rim='#ffc0d8',rim2='#ff9a6a',key=1.15),glow=.45,post=lambda o,X,Y,t:None)
def _():
    hs=S(lambda P:((lambda x,y,z:(np.cbrt(np.maximum((x*x+2.25*y*y+z*z-1),-1e9))*0+np.sign(x*x+2.25*y*y+z*z-1)*np.abs(x*x+2.25*y*y+z*z-1)**(1/1)))(P[...,0]*0,P[...,1]*0,P[...,2]*0)*0+heartf(P)),'#ff1f4a',(-.85,-.5,-.85),(.85,.5,.85)); h=blob([hs],('gloss',dict(r=.1,sss=.3)),res=.026,sm=4)
    vn=[tube(p,r,mat('gloss','#b8082c')) for p,r in (([(-.1,-.0,.55),(-.12,0,.78),(-.3,0,.95)],[.11,.1,.09]),([(.1,.1,.5),(.14,.1,.82),(.34,.1,.9)],[.1,.09,.08]))]
    g=G([h,*vn],(0,0,-.05)); g.location[2]=-.1; bt=lambda t:max(pulse(t,.12,.09),.6*pulse(t,.3,.09),pulse(t,.62,.09),.6*pulse(t,.8,.09)); A(lambda t:(setattr(g,'scale',(.78+.13*bt(t),)*3),g.rotation_euler.__setitem__(2,.3*sin(t))))
    bn=[]
    for x,z,a in((-.33,.12,24),):
        q=G([box((x,-.47,z),(.22,.02,.075),mat('skin','#f2c8a0',r=.6),(0,a,0),.03),box((x,-.485,z),(.075,.016,.07),mat('skin','#e8b488',r=.7),(0,a,0),.01)]); q.parent=g; q.rotation_euler=(.05,0,-.35)
def heartf(P):
    x,y,z=P[...,0]/.68,P[...,1]/.68,(P[...,2]+.02)/.68; a=x*x+2.25*y*y+z*z-1; f=a**3-x*x*z**3-.1125*y*y*z**3; e=.02; return np.sign(f)*np.abs(f)**(1/3)*.18
@item('avatar','m-cactus',bg=('#ffb84a','#c8401a','rays','#fff0b0'),light=dict(rim='#fff0a8',rim2='#ff9a7a',key=1.15))
def _():
    c='#3aae4a'; rib=lambda P:0; 
    def arm(pts,rr): return Pt(pts,rr,c)
    bd=blob([C((0,0,-.4),(0,0,.42),.29,.27,c),arm([(-.2,0,-.12),(-.56,0,-.1),(-.6,0,.28)],(.1,.13,.12)),arm([(.2,0,.02),(.54,0,.06),(.58,0,.44)],(.1,.12,.11))],('skin',dict(r=.45,sss=.2)),k=.1,disp=lambda P:.016*np.cos(np.arctan2(P[...,1],P[...,0])*12)*smooth(.36,.28,np.abs(P[...,0])),res=.024)
    rg=np.random.default_rng(1); v,f,_=BL[bd.name]; I=rg.choice(len(v),300); sp=[]; h=[tuple(p) for p in v[I]]; cen=lambda p:np.array((0 if abs(p[0])<.38 else np.sign(p[0])*.58,0,min(max(p[2],-.4),.42)))
    fur(bd,1100,.075,(0,0,0),w=.0045,jit=.6,cvar=0,colf=lambda p,c_:np.tile(np.array(hexc('#fff6d0')[:3]),(len(p),1)))
    fl=[]; 
    for (x,y,z),q in (((0,-.05,.7),1.0),((-.6,0,.42),.5),((.58,0,.57),.55)): fl.append(G([*[ball((x+.085*q*math.cos(a),y+.085*q*math.sin(a),z+.02),(.075*q,.05*q,.03),mat('skin','#ff4aa0',sss=.5),(0,-20,math.degrees(a))) for a in np.linspace(0,tau,7,endpoint=False)],ball((x,y,z+.04),.05*q,mat('gloss','#ffd84a'))],(x,y,z)))
    sg=G([*[blob([S(lambda P,s=s:np.maximum(np.maximum(np.abs(P[...,0]-s*.135)-.115,np.abs(P[...,2]-.2)-.075-.0*P[...,0]),np.abs(P[...,1]+.3)-.025)-.02,'#0b0912',(s*.135-.14,-.36,.08),(s*.135+.14,-.24,.32))],('gloss',dict(r=.04)),res=.014) for s in(-1,1)],box((0,-.31,.235),(.05,.02,.018),mat('gloss','#0b0912'),bev=.01)],(0,-.3,.2)); m=smile(.12,-.3,.0,.055,.016,'#0b3014')
    must=[tube(spl([(0,-.33,.05),(s*.1,-.36,.02),(s*.22,-.32,.06),(s*.27,-.28,.13)],10),[.03,.042,.044,.04,.036,.03,.024,.018,.01,.004],mat('gloss','#2a1408')) for s in(-1,1)]
    g=G([bd,*fl,sg,*must],(0,0,-.5)); pt=lathe([(0,-1.0),(.32,-1.0),(.42,-.58),(.47,-.58),(.47,-.44),(.4,-.44),(.38,-.5),(0,-.5)],mat('skin','#d8602a',r=.6,bump=.3)); zz=[tube([(.44*math.cos(a),.44*math.sin(a),-.8+.06*(i%2)) for i,a in enumerate(np.linspace(0,tau,25))],.014,'#ffe0a0',smooth_=False)]; zz[0].scale=(.87,.87,1)
    A(lambda t:(g.rotation_euler.__setitem__(1,.2*sin(2*t)),g.location.__setitem__(2,-.5+.03*abs(sin(2*t))),g.rotation_euler.__setitem__(2,.35*sin(2*t+.25)))); 
@item('avatar','m-cloud',bg=('#4a5a8a','#0a0d20','smoke','#6a7ac0'),light=dict(rim='#8ab8ff',rim2='#b08aff',key=1.0),glow=.5,post=lambda o,X,Y,t:cl_post(o,X,Y,t))
def _():
    c='#8e99b8'; h=blob([E((0,0,.2),(.5,.38,.34),c),E((-.42,.02,.06),(.32,.3,.25),c),E((.42,.02,.08),(.34,.3,.27),c),E((-.2,.05,.42),(.28,.26,.24),c),E((.22,.05,.38),(.26,.26,.24),c),E((0,-.1,-.02),(.6,.3,.16),c)],('matte',dict(r=1,sss=.4)),k=.08,disp=lambda P:.05*fx.fbm(P[...,0]*3+30,P[...,1]*3+30,P[...,2]*3+30,(64,64,64),4),res=.026)
    ey=eyes(.19,-.35,.17,.11,iris='#ffd82a',lid=.38,lidc='#6a7498',tilt=-24,low=.3,ps=.4,blink=None); br=[brow(s*.2,-.44,.31,.15,s*24,.04,'#3a4262') for s in(-1,1)]; m=tube(spl([(-.17,-.42,-.1),(-.06,-.45,-.03),(.06,-.45,-.03),(.17,-.42,-.1)],14),.02,'#232842')
    g=G([h,*br,m]+all_objs(ey),(0,0,.1)); l=lamp((0,.1,.15),.1,.2,'#a8d8ff'); l2=lamp((.1,-.6,-.6),.1,.2,'#a8d8ff'); fl=lambda t:max(pulse(t,.3,.035),.7*pulse(t,.38,.03),pulse(t,.75,.04)); A(lambda t:(setattr(l2.data,'energy',.01+90*fl(t)),setattr(g,'location',(.02*sin(7*t)*(1 if fl(t)>.05 else .2),0,.12+.03*sin(t))),setattr(g,'scale',(1+.06*fl(t),)*3)))
def cl_post(o,X,Y,t):
    r=np.random.default_rng(3)
    for i in range(26): x=r.uniform(-.7,.7); y=.0-1.15*((r.random()+2*t)%1); u=X-x+(Y-y)*.12; o['b']+=(np.exp(-(u/.008)**2)*np.exp(-((Y-y)/.07)**2)*.7)[...,None]*fx.H('#a8c8ff')
    for at,w,sd in((.3,.035,1),(.38,.03,4),(.75,.04,9)):
        k=pulse(t,at,w*1.6)
        if k>0: rg=np.random.default_rng(sd); x=rg.uniform(-.25,.25); P=fx.bolt((x,-.02),(x+rg.uniform(-.25,.25),-1.1),rg,.16,5); d=fx.draw_line(X,Y,P,.018)*3+fx.draw_line(X,Y,P,.09,1.2)*.8; o['add']+=(d*k)[...,None]*fx.H('#b8d8ff'); o['b']+=k*.25*fx.H('#8aa8ff')
@item('avatar','m-lava',bg=('#4a0a8a','#0c0118','rad+bokeh','#ff7ae0'),light=dict(rim='#ff7ae0',rim2='#ffb04a',key=.8,fill=.3),glow=.5,samples=48)
def _():
    gl=lathe(spl([(.2,.62),(.27,.3),(.36,-.05),(.34,-.4),(.27,-.5)],40),mat('gloss','#c03aff',alpha=.3,r=.03)); tp=lathe([(0,.86),(.14,.86),(.215,.6),(0,.6)],mat('chrome','#e8c8f4',r=.1)); bs=lathe(spl([(.28,-.48),(.2,-.68),(.24,-.78),(.42,-1.0),(0,-1.0)],30),mat('chrome','#e8c8f4',r=.1)); lq=lathe(spl([(.0,.6),(.19,.6),(.255,.3),(.345,-.05),(.325,-.4),(.26,-.48),(0,-.48)],40),mat('glow','#7a10c8',em=.55))
    mt=('gloss',dict(em=2.6,r=.2)); st=[]
    def build(t): 
        B=[]; rg=np.random.default_rng(4)
        for i in range(6): ph=rg.random(); x=rg.uniform(-.1,.1); r=rg.uniform(.075,.135); u=(ph+t)%1; z=-.45+.95*(.5-.5*math.cos(tau*u)); B.append(E((x+.04*sin(u*2),-.0-.1,z),(r*(1-.25*abs(sin(u))),.12,r*(1+.3*abs(sin(u)))),'#ff8a1a'))
        return B+[E((0,-.05,-.47),(.26,.2,.1),'#ff5a1a'),E((0,-.05,.56),(.15,.14,.06),'#ffb02a')]
    hold=[None]
    def an(t):
        if hold[0]: bpy.data.objects.remove(hold[0])
        o=blob(build(t),('gloss',dict(em=1.25,r=.2)),k=.14,res=.028); o.location=(0,-.16,0); hold[0]=o
    A(an); bpy.data.objects.remove(lq); bk=cyl((0,.05,.05),.3,1.05,mat('glow','#7a1ae0',em=.9),r2=.19,bev=0); l=lamp((0,-.7,-.3),8,.2,'#ff8a3a')
@item('avatar','m-campfire',bg=('#2a3a8a','#05061c','stars','#cfe0ff'),light=dict(rim='#ff9a3a',rim2='#5a7aff',key=.35,fill=.35),glow=.4,post=lambda o,X,Y,t:cf_post(o,X,Y,t))
def _():
    wd=mat('matte','#7a4a26',bump=1,bscale=9,noise='#4a2a14',nscale=5); en=mat('matte','#d8a86a'); L=[]
    for i,(a,x,y) in enumerate(((20,0,-.18),(-22,0,-.06),(6,0,.18))): o=G([cyl((0,0,0),.1,1.35,wd,(0,90,0),bev=.02),*[cyl((s*.68,0,0),.085,.01,en,(0,90,0),bev=0) for s in(-1,1)],*[torus((s*.685,0,0),.045,.008,wd,(0,90,0)) for s in(-1,1)]]); o.location=(x,y,-.66+.04*i); o.rotation_euler=(0,math.radians(a*.55),math.radians(a))
    st=[blob([E((0,0,0),(.13,.11,.1),'#7a8298')],('matte',dict(bump=.8)),disp=lambda P:.03*fx.fbm(P[...,0]*6+30,P[...,1]*6+30,P[...,2]*6+30+i*5,(64,64,64),3)) for i in range(9)]; [setattr(s,'location',(.92*math.cos(a),-.3+.42*math.sin(a),-.82)) for s,a in zip(st,np.linspace(0,tau,9,endpoint=False))]
    gd=cyl((0,0,-.98),1.6,.2,mat('matte','#2a3a2a',bump=1)); mm=G([tube([(.95,-.5,-.75),(.33,-.42,-.05)],.016,wd),cyl((.33,-.42,-.03),.085,.13,mat('skin','#fff4ec',r=.6),(0,-40,0),bev=.035)],(.95,-.5,-.75)); sway(mm,4); l=lamp((0,-.35,-.2),60,.25,'#ff8a2a'); A(lambda t:setattr(l.data,'energy',55+18*sin(3*t)+10*sin(7*t)))
def cf_post(o,X,Y,t):
    y=Y+.62; f=fx.fire(X,y,t,2.6,3,1); w=.5*(1-.5*np.clip(y/1.3,0,1)); d=(1.25*np.exp(-(X/w)**2*1.3)-y*.95+f*.95)*smooth(-.08,.1,y); a=np.clip(d,0,1.2); o['add']+=fx.ramp(a,fx.FIRE)*1.05*(1-.0*o['a']); o['add']+=fx.parts(X,Y,t,18,6,(.15,1),(.006,.012),('#ffb04a','#ff7a2a'),.12,((-.35,.35),(-.4,1.1)),2.5)
    if False: pass
@item('avatar','m-sun',bg=('#3ab8ff','#0a5ad8','rad+bokeh','#ffffff'),light=dict(rim='#fff0a8',rim2='#ffb04a',key=1.1),glow=.45)
def _():
    f=blob([E((0,0,0),(.52,.42,.52),'#ffc81e')],('gloss',dict(r=.25,sss=.4,em=.35)),res=.035); R=[]
    for i in range(14):
        a=tau*i/14; o=cone((0,0,.72 if i%2 else .76),.12 if i%2 else .095,.3 if i%2 else .4,mat('gloss',['#ff9a1a','#ffd23a'][i%2],em=.5)); q=G([o]); q.rotation_euler[1]=a; A(lambda t,o=o,i=i:o.location.__setitem__(2,.74+.05*sin(2*t+i/2))); R.append(q)
    ring=G(R,(0,.1,0)); ring.location=(0,.12,0); spin(ring,1/7)
    gs=G([*[blob([S(lambda P,s=s:np.maximum(np.maximum(np.abs(P[...,0]-s*.2)-.15-.12*(P[...,2]-.12)*0,np.abs(P[...,2]-.12)-.09-.18*(s*P[...,0]-.2)*0),np.abs(P[...,1]+.44-.35*P[...,0]**2)-.022)-.03,'#0c0a16',(s*.2-.2,-.52,-.02),(s*.2+.2,-.34,.26))],('gloss',dict(r=.03)),res=.016) for s in(-1,1)],box((0,-.46,.17),(.06,.02,.025),mat('gloss','#0c0a16'),bev=.01)],(0,-.4,.12)); A(lambda t:(gs.location.__setitem__(2,.12+.075*pulse(t,.5,.12)),gs.rotation_euler.__setitem__(0,.1*pulse(t,.5,.12))))
    m=blob([S(lambda P:np.maximum(E((0,-.42,-.12),(.22,.16,.2)).f(P),P[...,2]+.13),'#6a1408',(-.25,-.6,-.34),(.25,-.2,-.1))],('gloss',{}),res=.016); th=blob([Bx((0,-.55,-.155),(.17,.03,.03),.015,'#fff')],('gloss',{}),res=.012); tg=blob([E((0,-.52,-.28),(.1,.07,.05),'#ff5a6a')],('gloss',{}),res=.014)
    g=G([f,gs,m,th,tg]); sway(g,8)
@item('avatar','m-jelly',bg=('#ff8ad8','#7a1a8a','half','#fff0fa'),light=dict(rim='#ffd8f0',rim2='#8affc8',key=1.2),samples=56)
def _():
    fl=lambda a,z:1+.06*math.cos(a*9); sh=lambda:lathe(spl([(0,.5),(.25,.5),(.33,.42),(.4,.2),(.42,.12),(.5,-.1),(.52,-.18),(.6,-.5),(.6,-.56),(0,-.56)],50),mat('jelly','#4aff8a',tr=.55,sss=.6,r=.05,em=.08),wob=fl,seg=108); j=sh(); cr=lathe([(0,.66),(.06,.72),(.1,.63),(.19,.6),(.2,.54),(.13,.5),(0,.5)],mat('gloss','#fffaf0',sss=.4),wob=lambda a,z:1+.12*math.cos(a*7),seg=70); ch=ball((0,0,.78),.105,mat('gloss','#e8102e',r=.04,sss=.2)); stm=tube(spl([(0,0,.85),(.05,0,1.0),(.17,0,1.06)],8),.011,'#5a7a2a')
    fr=[ball(p,.09,mat('gloss',c,sss=.4)) for p,c in(((-.2,-.25,-.1),'#ff3a5a'),((.22,-.22,-.3),'#ff9a1a'),((.02,-.32,-.36),'#ffd82a'),((.12,-.2,.12),'#b03aff'))]
    pl=lathe(spl([(0,-.66),(.6,-.66),(.86,-.58),(.88,-.55),(.8,-.57),(.6,-.6),(0,-.6)],30),mat('gloss','#ffffff',r=.1)); me=j.data; b=np.array([v.co for v in me.vertices]); up=G([cr,ch,stm])
    def an(t):
        z=(b[:,2]+.56)/1.06; dx=.16*np.sin(tau*(3*t)-z*1.6)*z*z*(.6+.4*sin(t)); sq=.05*sin(6*t)*z; c=b.copy(); c[:,0]=b[:,0]*(1-sq)+dx; c[:,1]*=(1-sq); c[:,2]=b[:,2]+sq*.5*z; me.vertices.foreach_set('co',c.ravel()); me.update(); zz=1.02; up.location=(.16*math.sin(tau*3*t-zz*1.6)*(.6+.4*sin(t)),0,.05*sin(6*t)*.5); up.rotation_euler=(0,.25*math.sin(tau*3*t-zz*1.6)*(.6+.4*sin(t)),0)
    A(an); kit.SC.camera.location[2]=1.2; kit.SC.camera.rotation_euler[0]=pi/2-.17
@item('avatar','m-popcorn',bg=('#ff4a4a','#5a0410','rays','#ffe0a0'),light=dict(rim='#fff0b0',rim2='#ff9a8a',key=1.2))
def _():
    n=16; v=[];f=[];
    for i in range(n*4+1):
        a=tau*i/(n*4); k=1+.03*abs(math.cos(a*n/2)); 
        for z,r in((-.95,.36),(.0,.52)): v.append((r*k*math.cos(a),r*k*math.sin(a),z+(.03*math.cos(a*n) if z==0 else 0)))
    me=pymesh(v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n*4)]); o=addo('bx',me,'#fff',smooth_=False); me.materials.append(mat('vinyl','#e8182e',r=.4)); [setattr(p,'material_index',(i//2)%2) for i,p in enumerate(me.polygons)]; o.modifiers.new('s','SOLIDIFY').thickness=.02; bk=box((0,.02,-.5),(.36,.36,.4),mat('matte','#3a0a10'),bev=0)
    def pc(seed):
        r=np.random.default_rng(seed); return blob([E(q,rr,c) for q,rr,c in [((0,0,0),.055,'#ffd27a')]+[(tuple(d/np.linalg.norm(d)*.07),r.uniform(.05,.075),r.choice(['#fff6dc','#fffbef','#ffe9b8'])) for d in r.normal(size=(7,3))]],('skin',dict(r=.6,sss=.4)),k=.035,res=.015)
    kk=[pc(i) for i in range(6)]; rg=np.random.default_rng(2); st=[]
    def cp(b): q=link(bpy.data.objects.new('k',b.data)); [q.modifiers.new('s','SMOOTH')]; return q
    for i in range(64): a=rg.uniform(0,tau); r=.46*math.sqrt(rg.random()); q=cp(kk[i%6]); q.location=(r*math.cos(a),r*math.sin(a),.02+.3*(1-(r/.5)**2)+rg.uniform(-.05,.05)); q.rotation_euler=rg.uniform(0,6,3); q.scale=(1.25,)*3; st.append(q)
    fly=[]
    for i in range(11): q=cp(kk[i%6]); q.scale=(1.2,)*3; x0,vx,ph=rg.uniform(-.3,.3),rg.uniform(-.75,.75),i/11; y=rg.uniform(-.4,0); hh=rg.uniform(.6,.95); A(lambda t,q=q,x0=x0,vx=vx,ph=ph,y=y,hh=hh:(lambda u:(setattr(q,'location',(x0+vx*u,y-.25*u,.15+hh*4*u*(1-u)*(1) - (.9*u*u))),setattr(q,'rotation_euler',(9*u,7*u,3))))((t+ph)%1))
    for b in kk: b.location=(0,0,-5)
    lb=text('POP!',(0,-.475,-.42),.24,mat('gloss','#ffd21e',r=.2),.02,(84,0,0)); disc=cyl((0,-.44,-.42),.27,.03,mat('gloss','#c81028'),(84,0,0)); G([o,bk,lb,disc]); kit.SC.camera.location[2]=1.1; kit.SC.camera.rotation_euler[0]=pi/2-.155
@item('avatar','m-fish',bg=('#1ab8e8','#042a6a','waves','#c8f8ff'),light=dict(rim='#c8f8ff',rim2='#ffd08a',key=1.2),post=lambda o,X,Y,t:o['add'].__iadd__(bubbles(X,Y,t,11,8,.6)))
def _():
    c='#ff7a14';w='#fffaf0';k_='#1a1420'
    b=blob([E((0,0,0),(.58,.3,.42),c),E((-.42,-.02,-.02),(.24,.22,.28),c),C((.4,0,0),(.62,0,0),.16,.1,c)],('gloss',dict(r=.2,sss=.35)),k=.15,disp=lambda P:-.008*np.abs(np.sin(P[...,0]*22+np.floor(P[...,2]*9)*1.57))*smooth(-.35,-.1,P[...,0]),res=.022,paint=[q for x,w_ in((-.2,.075),(.17,.085),(.52,.05)) for q in(S(lambda P,x=x,w_=w_:np.abs(P[...,0]-x-.09*np.cos(P[...,2]*3.6))-w_-.028,k_,(0,)*3,(1,)*3),S(lambda P,x=x,w_=w_:np.abs(P[...,0]-x-.09*np.cos(P[...,2]*3.6))-w_,w,(0,)*3,(1,)*3))])
    def fin(p,loc,r=.02): return G([blob([S(lambda P,p=np.array(p):np.maximum(sdpoly(P[...,0],P[...,2],p),np.abs(P[...,1])-.012)-.018+.006*np.sin(np.arctan2(P[...,2]-p[0][1],P[...,0]-p[0][0])*26),c,(min(q[0] for q in p)-.05,-.05,min(q[1] for q in p)-.05),(max(q[0] for q in p)+.05,.05,max(q[1] for q in p)+.05))],('skin',dict(r=.25,sss=.7,coat=.4)),res=.018)],loc)
    tl=fin(spl([(.0,.0),(.2,.3),(.4,.42),(.34,.12),(.38,-.12),(.42,-.4),(.2,-.28)],26,True),(0,0,0)); tl.location=(.62,0,0); dr=fin(spl([(-.3,0),(-.12,.26),(.12,.3),(.34,.18),(.32,0)],24,True),(0,0,0)); dr.location=(.0,0,.36); an_=fin(spl([(-.08,0),(.0,-.2),(.2,-.24),(.26,0)],20,True),(0,0,0)); an_.location=(.12,0,-.36); pf=fin(spl([(0,0),(.2,.12),(.34,.02),(.26,-.14),(.08,-.12)],20,True),(0,0,0)); pf.location=(-.12,-.3,-.08)
    e=eye(-.4,-.2,.1,.13,iris='#ffb01e',look=(-6,0),lid=.2,lidc='#e8640a',tilt=8,ps=.6); A(lambda t:e.set(.2+.8*pulse(t,.6,.06))); lp=[torus((-.64,-.06,-.1),.065,.034,mat('gloss','#ff9a5a',sss=.4),(90,0,70))]; g=G([b,tl,dr,an_,pf,*lp]+e.objs); g.rotation_euler[2]=-.22; A(lambda t:(tl.rotation_euler.__setitem__(2,.65*sin(3*t)),pf.rotation_euler.__setitem__(2,-.5+.4*sin(4*t)),pf.rotation_euler.__setitem__(1,.3*sin(4*t+.2)),g.rotation_euler.__setitem__(2,-.25+.12*sin(3*t+.3)),setattr(lp[0],'scale',(1+.25*sin(3*t),)*3),g.location.__setitem__(2,.05*sin(t))))
def sdpoly(x,y,p):
    d=np.full(np.shape(x),1e9); s=np.ones(np.shape(x)); n=len(p)
    for i in range(n):
        a,b=p[i],p[i-1]; ex,ey_=b[0]-a[0],b[1]-a[1]; wx,wy=x-a[0],y-a[1]; h=np.clip((wx*ex+wy*ey_)/(ex*ex+ey_*ey_+1e-12),0,1); d=np.minimum(d,(wx-ex*h)**2+(wy-ey_*h)**2); c1,c2,c3=y>=a[1],y<b[1],ex*wy>ey_*wx; s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)
@item('avatar','m-bee',bg=('#ffe05a','#e88a0a','rad+half','#ffffff'),light=dict(rim='#fff4b0',rim2='#ffb04a',key=1.2))
def _():
    y='#ffc21a';k_='#231a1c'; b=blob([E((.12,.1,-.12),(.52,.44,.42),y),E((-.28,-.22,.12),(.36,.34,.34),y)],k=.08,paint=[S(lambda P,x=x:np.abs((P[...,0]-x)+(P[...,1])*.15)-.07,k_,(0,)*3,(1,)*3) for x in(.12,.38,.62)],edge=.02); fur(b,42000,.085,(.5,.3,-.2),lenf=clear([(-.45,-.5,.14),(-.13,-.53,.14)],.13,lambda p:np.where(p[:,0]<-.02,.6,1))); flaum(.24)
    ey=[eye(x,yy,.15,.12,iris='#3a2412',look=(l,0),ps=.75,ir=.8,lid=.2,lidc='#e8a80a') for x,yy,l in((-.45,-.46,-8),(-.13,-.5,4))]; A(lambda t:[e.set(.2+.8*pulse(t,.35,.06)) for e in ey]); m=smile(.09,-.56,-.04,.05,.013,x=-.29); an=[]
    for s in(-1,1): q=G([tube(spl([(-.28+s*.1,-.3,.4),(-.3+s*.16,-.38,.62),(-.32+s*.26,-.46,.72)],8),.016,mat('gloss',k_)),ball((-.32+s*.27,-.47,.73),.045,mat('gloss',k_))],(-.28+s*.1,-.3,.4)); sway(q,7,3,s*.2); an.append(q)
    wg=[]
    for s,(y0,sc) in zip((-1,1),((-.05,1),(.3,1))): q=plate(spl([(0,0),(.1,.34),(.42,.62),(.66,.5),(.5,.2)],30,True),.006,mat('gloss','#e0f6ff',alpha=.42,film=380),(0,0,0),(90,0,0),.004); q2=plate(spl([(0,0),(.16,.2),(.46,.26),(.5,.1),(.3,-.02)],24,True),.006,mat('gloss','#e0f6ff',alpha=.42,film=380),(0,0,0),(90,0,0),.004); g_=G([q,q2]); g_.location=(.1,y0,.26); wg.append(g_)
    A(lambda t:[g_.rotation_euler.__setitem__(0,s*.35+.55*s*sin(12*t+ (.0))) for g_,s in zip(wg,(1,-1))]); st=cone((.7,.12,-.2),.06,.2,mat('gloss',k_),(0,100,0)); lg=[tube([(x,-.28,-.42),(x-.03,-.36,-.58),(x-.08,-.38,-.62)],.022,mat('gloss',k_)) for x in(-.1,.1,.3)]
    hn=G([lathe(spl([(0,-.16),(.12,-.16),(.17,-.02),(.14,.12),(.11,.14)],20),mat('gloss','#ff9a0a',sss=.4,r=.05)),lathe([(.13,.12),(.15,.12),(.15,.2),(0,.2)],mat('cloth','#ff5a6a'))]); hn.location=(-.12,-.52,-.62); hn.scale=(1.15,)*3; g=G([b,m,*an,*wg,st,*lg,hn]+all_objs(ey)); A(lambda t:(setattr(g,'location',(.05*sin(t),0,.05+.06*sin(2*t))),g.rotation_euler.__setitem__(1,.08*sin(t+.2)),hn.rotation_euler.__setitem__(1,.2*sin(2*t+.2))))
@item('avatar','m-octopus',bg=('#0ab8c8','#06205a','waves+bokeh','#a8fff8'),light=dict(rim='#a8f8ff',rim2='#ffa8e8',key=1.15),post=lambda o,X,Y,t:o['add'].__iadd__(bubbles(X,Y,t,8,3,.5)))
def _():
    c='#b03af0';p='#ff9ae0'; h=blob([E((0,.05,.34),(.46,.42,.44),c),E((0,-.02,-.02),(.38,.34,.26),c)],('skin',dict(sss=.35,coat=.8,r=.2)),k=.2,paint=[E((x,y,z),(q,)*3,'#d86aff') for x,y,z,q in((-.25,-.2,.62,.09),(.12,-.3,.66,.06),(.3,-.15,.52,.08),(-.08,-.25,.74,.05))]); T=[]
    ey=eyes(.18,-.33,.06,.12,iris='#ffc81e',pupil='slit',lid=.3,lidc='#9a28d8',tilt=-10); hold=[]
    def an(t):
        while hold: bpy.data.objects.remove(hold.pop())
        for i in range(8):
            a=(i-3.5)/3.5; bx=a*.33; L=.95; pts=[]
            for u in np.linspace(0,1,14): w_=.09*math.sin(tau*(t-u*.9)+i*.9)*u*1.6; pts.append((bx+a*(.35*u+.22*u*u)+w_,-.12-.22*u*(1-abs(a)*.6)+.05*math.cos(i*2+tau*(t-u)),-.1-.68*u+.3*u*u*abs(a)*1.0+(.14*max(0,u-.7)*3)*abs(math.sin(i*1.7))))
            hold.append(tube(pts,[.105*(1-.86*u)+.006 for u in np.linspace(0,1,14)],mat('skin',c,sss=.35,coat=.8,r=.2)))
            for u in range(2,12): q=pts[u]; hold.append(ball((q[0],q[1]-.085*(1-.86*u/13),q[2]-.01),(.034*(1-.7*u/13),.012,.034*(1-.7*u/13)),mat('gloss',p),seg=12))
    A(an); mo=torus((0,-.37,-.12),.035,.016,mat('gloss','#5a1080')); g=G([h,mo]+all_objs(ey),(0,0,.1)); bob(g,.035); breathe(g,.03,2)
