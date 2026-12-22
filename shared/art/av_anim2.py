from run import *
from av_anim import *
@item('avatar','m-robot',bg=('#7a6aff','#160a3a','rays+rings','#8affff'),light=dict(rim='#8affff',rim2='#ff8ad8',key=1.1),glow=.45)
def _():
    m=mat('gloss','#e8ecf8',r=.15,met=.2); d=mat('metal','#4a5470',r=.3); y=mat('gloss','#ffb01e',r=.15)
    hd=G([box((0,0,.42),(.42,.33,.28),m,bev=.13),box((0,-.3,.43),(.34,.05,.2),mat('gloss','#0a0c18',r=.04),bev=.05),*[cyl((s*.45,0,.42),.11,.08,y,(0,90,0)) for s in(-1,1)],tube([(0,0,.68),(0,0,.86)],.016,d),ball((0,0,.9),.055,mat('glow','#ff3a7a',em=5))],(0,0,.12)); e=[]
    for s in(-1,1): e.append(tube([(s*.15+.075*math.cos(a),-.365,.44+.085*math.sin(a)) for a in np.linspace(.25,pi-.25,10)],.021,mat('glow','#3affe8',em=6)))
    mo=[box((-.1+.05*i,-.36,.31),(.016,.01,.02),mat('glow','#3affe8',em=5,r=.5+.001*i),bev=.003) for i in range(5)]; 
    for q in e+mo: q.parent=hd; q.matrix_parent_inverse=Matrix.Translation((0,0,.12)).inverted()
    bd=G([box((0,0,-.3),(.34,.27,.28),m,bev=.12),cyl((0,0,.07),.12,.14,d),cyl((0,-.27,-.26),.13,.04,mat('gloss','#0a0c18'),(90,0,0)),*[box((-.075+.05*i,-.3,-.26),(.016,.01,.05),mat('glow',c,em=5),bev=.003) for i,c in enumerate(('#ff3a7a','#ffd83a','#3aff8a','#3ad8ff'))]],(0,0,-.6)); eq=[c for c in bd.children][-4:]
    arms=[]
    for s in(-1,1):
        lo=G([tube([(0,0,0),(s*.3,0,0)],.05,d),ball((0,0,0),.085,y),G([torus((s*.38,0,0),.08,.035,y,(90,0,0),a=48)])],(0,0,0)); up=G([tube([(0,0,0),(s*.32,0,0)],.055,d),ball((0,0,0),.1,y)],(0,0,0)); lo.parent=up; lo.location=(s*.34,0,0); up.parent=bd; up.matrix_parent_inverse=Matrix.Translation((0,0,-.6)).inverted(); up.location=(s*.38,0,-.12); arms.append((s,up,lo))
    lg=[G([tube([(s*.17,0,-.55),(s*.2,0,-.9)],.06,d),box((s*.21,-.06,-.95),(.12,.17,.07),y,bev=.05)],(s*.17,0,-.5)) for s in(-1,1)]
    def an(t):
        w=sin(2*t); bd.rotation_euler=(0,.14*w,.3*w); bd.location=(.07*w,0,-.6+.05*abs(cos(2*t))); hd.location=(.11*w,0,.12+.05*abs(cos(2*t))); hd.rotation_euler=(0,-.2*w,-.25*w)
        for s,u,l in arms: q=sin(2*t+(0 if s>0 else .5)); u.rotation_euler=(0,-s*(.25+.55*q),0); l.rotation_euler=(0,-s*(1.0+.5*q),0)
        for i,q in enumerate(mo): q.scale=(1,1,.5+1.6*abs(sin(2*t+i*.2)))
        for i,q in enumerate(eq): q.scale=(1,1,.4+1.0*abs(sin(2*t+i*.31)))
    A(an)
@item('avatar','m-boba',bg=('#ffb0d8','#8a2a8a','bokeh+rad','#ffffff'),light=dict(rim='#ffe0f0',rim2='#a8d8ff',key=1.2),samples=48)
def _():
    cp=lathe(spl([(.33,-.78),(.36,-.76),(.47,.36),(.48,.4)],30),mat('gloss','#ffffff',alpha=.16,r=.04)); lq=lathe([(0,-.74),(.335,-.74),(.44,.22),(0,.22)],mat('skin','#e8b088',sss=.4,r=.3,coat=.6)); sw=blob([Pt([(.28*math.cos(a)*(1+.2*a/9),.28*math.sin(a)*(1+.2*a/9),-.5+.085*a) for a in np.linspace(0,8,12)],(.05,)*4,'#8a4a1e')],res=.03)
    ld=lathe(spl([(.5,.38),(.52,.42),(.5,.46),(.4,.6),(.2,.72),(0,.75)],30),mat('gloss','#ffffff',alpha=.22,r=.04)); rm=torus((0,0,.4),.495,.03,mat('gloss','#ff5aa8'),(0,0,0)); fm=blob([E((.17*math.cos(a),.17*math.sin(a),.36),(.2,.2,.15),'#fff8f0') for a in np.linspace(0,tau,6)]+[E((0,0,.46),(.18,.18,.16),'#fff8f0')],('matte',{}),k=.06); st=cyl((.1,0,.78),.065,1.3,mat('gloss','#ff3d9a',r=.1),(0,14,0),bev=.01); P=[]
    rg=np.random.default_rng(5)
    for i in range(34):
        a=rg.uniform(0,tau); r=rg.choice([.31,.31,.2]); z0=-.68+.34*rg.random()**1.5; b=ball((0,0,0),.066,mat('gloss','#2a120c',r=.05,sss=.1),seg=20); ph=rg.random(); up=rg.random()<.35
        A(lambda t,b=b,a=a,r=r,z0=z0,ph=ph,up=up:setattr(b,'location',((r+.05)*math.cos(a+.5*sin(t+ph)*.3),(r+.05)*math.sin(a+.5*sin(t+ph)*.3)-.02,z0+(.42*max(0,sin(t+ph)) if up else .02*sin(2*t+ph))))); P.append(b)
    lb=plate(heart2(.17),.012,mat('gloss','#ff3d7a',r=.2),(0,-.455,-.12),(84,0,0)); g=G([cp,lq,ld,rm,fm,st,*P,lb],(0,0,-.7)); g.scale=(.98,)*3; sway(g,7); A(lambda t:g.rotation_euler.__setitem__(0,.1))
@item('avatar','m-ghost',bg=('#7a3af0','#0a0226','smoke+stars','#d85aff'),light=dict(rim='#d8a8ff',rim2='#7af0ff',key=1.0),glow=.5)
def _():
    w='#f4f0ff'; sh=blob([E((0,0,.22),(.46,.42,.46),w),C((0,0,.1),(0,.05,-.85),.46,.6,w)],('cloth',dict(sheen=.8,r=.8)),k=.15,sub=[S(lambda P:P[...,2]+.62+.09*np.sin(np.arctan2(P[...,1],P[...,0])*7),None,(-1,-1,-1),(1,1,0))]+[E((s*.17,-.45,.24),(.11,.25,.14),'#080312',rot=(0,s*-16,0)) for s in(-1,1)],disp=lambda P:.045*np.sin(np.arctan2(P[...,1],P[...,0])*7+1)*smooth(.0,-.8,P[...,2])); 
    eg=[ball((s*.17,-.3,.22),.045,mat('glow','#ff4af0',em=8)) for s in(-1,1)]; mh=blob([E((0,-.43,-.08),(.12,.08,.15),'#080312')],('gloss',{}),res=.015); hs=[]
    for s in(-1,1): q=blob([C((s*.42,-.1,-.12),(s*.74,-.42,.1),.15,.1,w),*[C((s*.76,-.44,.1),(s*(.76+.09*j),-.56,.2-.02*abs(j)),.045,.03,w) for j in(-1,0,1)]],('cloth',{}),k=.07,res=.022); g_=G([q],(s*.42,-.1,-.12)); hs.append(g_); A(lambda t,g_=g_,s=s:g_.rotation_euler.__setitem__(1,-s*(.3*pulse(t,.5,.22))))
    g=G([sh,*eg,mh,*hs],(0,0,-.2)); A(lambda t:(setattr(g,'location',(0,-1.5*pulse(t,.5,.2),-.08+.05*sin(t)+.05*pulse(t,.5,.2))),setattr(mh,'scale',(1,1,1)),g.rotation_euler.__setitem__(1,.1*sin(2*t))))
@item('avatar','m-snowman',bg=('#8ad0ff','#1a4aa8','rad+bokeh','#ffffff'),light=dict(rim='#ffffff',rim2='#ffb8d8',key=1.1),post=lambda o,X,Y,t:o['add'].__iadd__(fx.parts(X,Y,t,46,3,(.15,-1),(.01,.032),k=.85)))
def _():
    w='#f4f8ff'; sn=('matte',dict(sss=.5,bump=.35,bscale=30,r=.7)); hd=blob([E((0,0,.36),(.36,.35,.34),w)],sn); bd=blob([E((0,0,-.28),(.5,.48,.44),w),E((0,.0,-.98),(.66,.62,.5),w)],sn,k=.05); ck=mat('matte','#16141c',bump=.8); e=[ball((s*.13,-.31,.45),.05,ck) for s in(-1,1)]; ms=[ball((.055*i*1.05,-.34+.01*i*i,.2+.013*i*i),.022,ck) for i in(-3,-2,-1,0,1,2,3)]; bt=[ball((0,-.47+.02*i,-.12-.2*i),.045,ck) for i in(0,1,2)]
    ct=cone((0,-.52,.34),.065,.42,mat('gloss','#ff7a1a',r=.4,bump=.3),(98,0,0)); sc=mat('cloth','#e8203c',bump=.8,bscale=26); s1=torus((0,0,.07),.31,.085,sc,(5,0,0)); s2=G([box((.24,-.42,-.14),(.08,.035,.22),sc,(6,-10,0),.03),*[tube([(.17+.035*i,-.44,-.36),(.165+.04*i,-.45,-.43)],.012,'#ffffff') for i in range(5)]],(.22,-.36,.06)); sway(s2,7,2)
    ht=G([cyl((0,0,.72),.27,.34,mat('cloth','#1e1a28')),cyl((0,0,.57),.43,.04,mat('cloth','#1e1a28')),cyl((0,0,.62),.278,.075,mat('cloth','#e8203c')),plate(spl([(0,-.05),(.07,.0),(.05,.09),(0,.13),(-.05,.09),(-.07,0)],20,True),.015,mat('gloss','#3fae3a'),(.17,-.24,.67),(80,-24,20)),ball((.12,-.28,.62),.03,mat('gloss','#ff3a4a'))],(0,0,.55)); A(lambda t:(ht.location.__setitem__(2,.55+.22*pulse(t,.5,.16)),ht.rotation_euler.__setitem__(1,-.12+.3*pulse(t,.5,.16))))
    wd=mat('matte','#6b4326',bump=.8); am=[]
    for s in(-1,1): a=G([tube([(s*.42,-.05,-.15),(s*.72,-.12,.06),(s*.95,-.15,.32)],[.032,.026,.018],wd),tube([(s*.8,-.13,.14),(s*1.0,-.14,.12)],[.018,.01],wd),tube([(s*.86,-.14,.2),(s*.84,-.15,.38)],[.018,.01],wd)],(s*.42,0,-.15)); sway(a,14 if s>0 else 5,3 if s>0 else 1); am.append(a)
    h=G([hd,*e,*ms,ct,s1,s2,ht],(0,0,.05)); sway(h,6); G([bd,*bt,*am])
@item('avatar','m-chick',still=0.5,bg=('#ffe88a','#f08a1a','rays','#ffffff'),light=dict(rim='#fff8c8',rim2='#ffb07a',key=1.45),n=40)
def _():
    y='#ffd42a'; hell=lambda p,c:np.tile((1.0,.62,.05),(len(c),1)); ex=[(-.17,-.36,.18),(.17,-.36,.18)]; h=blob([E((0,0,.12),(.42,.38,.4),y),E((0,.02,-.3),(.46,.42,.4),y)],k=.2); fur(h,40000,.09,(0,.3,-.2),lenf=clear([*ex,(0,-.42,.06,.07)],.09),colf=hell); tf=[tube(spl([(0,0,.48),(.03*i,-.02,.62),(.1*i,-.05,.7+.02*(1-abs(i)))],8),[.03,.028,.026,.024,.02,.016,.01,.004],mat('cloth',y)) for i in(-1,0,1)]
    bk=[blob([C((0,-.36,.07),(0,-.52,.05),.075,.02,'#ff8a1a')],('gloss',{}),res=.012),blob([C((0,-.36,.02),(0,-.47,.01),.055,.02,'#e86a0a')],('gloss',{}),res=.012)]; b2=G([bk[1]],(0,-.34,.03)); A(lambda t:b2.rotation_euler.__setitem__(0,.4*max(0,sin(4*t))*(1 if .4<t<.9 else 0))); e=beads(.17,-.37,.18,.075); W=[]
    for s in(-1,1): q=blob([E((s*.5,-.02,-.2),(.09,.2,.24),y,rot=(0,s*-20,0))]); fur(q,9000,.08,(0,.2,-.8),colf=hell); g_=G([q],(s*.42,0,-.05)); A(lambda t,g_=g_,s=s:g_.rotation_euler.__setitem__(1,-s*(.9*abs(sin(3*t))*smooth(.3,.42,t)*(1-smooth(.8,.92,t))))); W.append(g_)
    ck=G([h,*tf,bk[0],b2,*e,*W],(0,0,-.6)); zz=lambda P:.09*np.abs(((np.arctan2(P[...,1],P[...,0])*7/tau)%1)*2-1)
    sm_=('gloss',dict(r=.35,sss=.4)); sh=lambda up:blob([S(lambda P:np.maximum(np.abs(E((0,0,-.28),(.6,.57,.72)).f(P))-.018,(-(P[...,2]+.22-zz(P))) if up else (P[...,2]+.26-zz(P))),'#fffaf0',(-.66,-.63,-1.05),(.66,.63,.5))],sm_,res=.026,paint=[E((x,yy,z),(.07,.1,.06),'#e8c89a') for x,yy,z in((-.4,-.4,-.5),(.3,-.45,-.7),(.1,-.5,-.45),(.45,-.3,-.2),(-.25,-.45,.1),(.2,-.4,.2),(-.5,-.2,-.75))],edge=.03)
    flaum()
    bo=sh(False); bo.location=(0,0,-.1); tp=G([sh(True)],(0,0,.2)); 
    def an(t): k=smooth(.22,.36,t)*(1-smooth(.86,.98,t)); w=.05*math.sin(tau*12*t)*pulse(t,.16,.1); ck.location=(0,0,-.72+.3*k); ck.rotation_euler=(0,.07*sin(3*t)*k,0); tp.location=(.0+.02*k+w*.4,0,.12+.80*k); tp.rotation_euler=(0,.28*k+w,0); bo.rotation_euler=(0,w,0)
    A(an); gb=G([bo]); gb.location=(0,0,-.08)
@item('avatar','m-whale',bg=('#4ad0ff','#0a3a9a','rad+bokeh','#ffffff'),light=dict(rim='#ffffff',rim2='#8af0ff',key=1.15),post=lambda o,X,Y,t:sea(o,X,Y,t))
def _():
    c='#2f6ae8';w='#e8f4ff'; b=blob([E((-.12,0,-.05),(.6,.42,.42),c),C((.3,0,.0),(.78,.05,.42),.24,.08,c)],('gloss',dict(r=.22,sss=.2)),k=.25,paint=[S(lambda P:P[...,2]+.2-.25*np.maximum(P[...,0]+.1,0)**1.5,w,(0,)*3,(1,)*3)]+[S(lambda P,i=i:np.maximum(np.abs(P[...,2]+.24+.055*i-.12*np.maximum(P[...,0],0))-.009,np.abs(P[...,0]+.3)-.42),'#9ab8e0',(0,)*3,(1,)*3) for i in range(4)],edge=.012,res=.022); tl=G([blob([E((s*.2,0,.07),(.24,.05,.1),c,rot=(0,s*-28,0)) for s in(-1,1)],('gloss',dict(r=.22)),k=.06)],(0,0,0)); tl.location=(.8,.05,.48); tl.rotation_euler=(.2,.35,.5); pf=G([blob([E((.1,-.06,-.1),(.22,.05,.09),c,rot=(0,40,0))],('gloss',dict(r=.22)))],(0,0,0)); pf.location=(-.08,-.38,-.2)
    e=eye(-.46,-.27,-.02,.075,iris='#1a1424',look=(-14,0),lid=.25,lidc='#2458cc',tilt=8,ps=.8,ir=.85); A(lambda t:e.set(.25+.75*pulse(t,.75,.06))); m=tube(spl([(-.7,-.12,-.1),(-.5,-.34,-.17),(-.3,-.42,-.15)],12),.013,'#14307a'); hb=ball((-.18,-.02,.36),(.06,.05,.02),mat('gloss','#14307a')); g=G([b,tl,pf,m,hb]+e.objs); 
    A(lambda t:(setattr(g,'location',(0,0,-.02+.07*sin(t))),g.rotation_euler.__setitem__(1,.1*sin(t+.2)),tl.rotation_euler.__setitem__(1,.35+.35*sin(2*t)),pf.rotation_euler.__setitem__(1,.35*sin(2*t+.2))))
def sea(o,X,Y,t):
    k=smooth(.05,.2,t)*(1-smooth(.75,.98,t)); hx,hz=-.18+.02*sin(t),.36+.07*sin(t); r=np.random.default_rng(3)
    for i in range(70):
        u=(r.random()+2*t)%1; vx=r.normal(0,.3); x=hx+vx*u; y=hz+(1.9*u-2.3*u*u)*r.uniform(.75,1.0)*k; s=r.uniform(.012,.028); d=dot_(X,Y,x,y,s)*k*.9*min(1,5*(1-u)); o['add']+=d[...,None]*fx.H('#d8f4ff')
    for i,(yy,c,a) in enumerate(((-.42,'#2a8af0',.75),(-.58,'#1a62d8',.92))): wv=yy+.045*np.sin(X*6+tau*(t+i*.4))+.02*np.sin(X*13-tau*2*t); q=smooth(.008,-.008,Y-wv); fo=np.exp(-((Y-wv)/.014)**2)*.9; m=(q*a)[...,None]; H_=fx.H(c)*(1+.5*np.clip((Y-yy),-1,0))[...,None]; o['c']=o['c']*(1-m)+H_*m*o['a']; o['b']=o['b']*(1-m)+H_*m; o['add']+=fo[...,None]*fx.H('#e8fbff')*.8
dot_=fx.dot
@item('avatar','m-rocket2',bg=('#ff7a3a','#1a0a4a','rad','#ffd08a'),light=dict(rim='#ffd08a',rim2='#8ab8ff',key=1.15,fill=.6),glow=.45,post=lambda o,X,Y,t:launch(o,X,Y,t))
def _():
    g=G(rocket('#f4f6ff','#2a6aff','#ffe04a')); g.scale=(.86,)*3; A(lambda t:(setattr(g,'location',(.018*sin(9*t),0,.2+.05*sin(t))),g.rotation_euler.__setitem__(2,.7*sin(t)),g.rotation_euler.__setitem__(1,.035*sin(5*t)))); l=lamp((0,-.7,-.55),60,.2,'#ff9a3a'); A(lambda t:setattr(l.data,'energy',50+20*sin(6*t)))
def launch(o,X,Y,t):
    flame(o,X,Y,t,0,(0,-.32),.75,.2,1.2); r=np.random.default_rng(2); o['b']+=np.exp(-((Y+1)/.5)**2)[...,None]*fx.H('#ff8a3a')*.6
    for i in range(30):
        ph=r.random(); u=(ph+t*(1+i%2))%1; s=r.choice([-1,1]); x=s*(.1+1.0*u**.7)*r.uniform(.6,1); y=-.86+.34*u*r.uniform(.2,1); q=.1+.26*u; d=np.hypot(X-x,Y-y)/q; sh=smooth(1,.55,d)*min(1,5*u)*(1-u**3); lt=.5+.5*np.clip((Y-y)/q+.2,-1,1); c=fx.H('#fff0e4')*lt[...,None]+fx.H('#ff7a3a')*(1-lt[...,None])*.9; m=(sh*.92)[...,None]; o['b']=o['b']*(1-m)+c*m
    speed(o,X,Y,t,0,12,5,'#ffe0c0')
@item('avatar','m-dj',bg=('#e02ad8','#0c0230','rays+rings','#2affe8'),light=dict(rim='#ff5af0',rim2='#3affe8',key=.95,rimk=1.5),glow=.45,post=lambda o,X,Y,t:lasers(o,X,Y,t))
def _():
    c='#4acb3a'; h=blob([E((0,0,.08),(.56,.46,.36),c),E((0,-.12,-.06),(.54,.4,.26),c),*[E((s*.32,-.08,.4),(.2,.19,.2),c) for s in(-1,1)],E((0,.1,-.7),(.44,.36,.5),c)],('gloss',dict(r=.25,sss=.35,coat=.8)),k=.12,paint=[E((0,-.4,-.7),(.32,.4,.4),'#d8f59a'),*[E((x,y,z),(.05,)*3,'#2f9a28') for x,y,z in((-.4,-.3,.22),(.44,-.25,.18),(.1,-.35,.38),(-.08,-.3,.42))]])
    ey=eyes(.32,-.2,.42,.155,iris='#ffd21e',lid=.44,lidc='#3aa82c',tilt=0,ps=.5,blink=None); m=tube(spl([(-.42,-.36,.04),(-.2,-.5,-.1),(0,-.535,-.13),(.2,-.5,-.1),(.42,-.36,.04)],20),.017,'#14501a'); hp=G([tube([(.6*math.cos(a),.06,.12+.66*math.sin(a)) for a in np.linspace(.0,pi,24)],.045,mat('gloss','#1a1626')),*[cyl((s*.6,.02,.1),.2,.13,mat('gloss','#1a1626'),(0,90,0)) for s in(-1,1)],*[torus((s*.675,.02,.1),.14,.02,mat('glow',c_,em=5),(0,90,0)) for s,c_ in((-1,'#ff3af0'),(1,'#2affe8'))]],(0,0,.1))
    hd=G([h,m,hp]+all_objs(ey),(0,.1,-.6)); A(lambda t:(hd.rotation_euler.__setitem__(0,.13*abs(sin(2*t))),hd.location.__setitem__(2,-.6-.045*abs(sin(2*t))),hd.rotation_euler.__setitem__(1,.05*sin(2*t))))
    dk=box((0,-.75,-.82),(.95,.3,.1),mat('gloss','#15121f'),(18,0,0),.03); D=[]
    for s in(-1,1): q=G([cyl((0,0,0),.27,.02,mat('gloss','#0a0910',r=.15)),*[torus((0,0,.012),r_,.004,mat('gloss','#2a2638'),(0,0,0),a=48,b=6) for r_ in(.14,.18,.22)],cyl((0,0,.012),.09,.012,mat('gloss','#ff3a8a' if s<0 else '#2affe8')),box((.05,0,.02),(.02,.008,.006),'#fff',bev=0)]); q.location=(s*.42,-.79,-.7); q.rotation_euler=(math.radians(22),0,0); D.append(q); A(lambda t,q=q,s=s:setattr(q,'rotation_quaternion',(1,0,0,0)) or setattr(q,'rotation_euler',(Matrix.Rotation(math.radians(22),3,'X')@Matrix.Rotation(-tau*2*t if s>0 else .7*sin(4*t),3,'Z')).to_euler()))
    L=[box((-.08+.055*i,-.98,-.72),(.018,.01,.03),mat('glow',c_,em=5,r=.5+.001*i),bev=.002) for i,c_ in enumerate(('#ff3a5a','#ffd23a','#3aff7a','#3ad8ff'))]; A(lambda t:[setattr(q,'scale',(1,1,.4+1.8*abs(sin(2*t+i*.27)))) for i,q in enumerate(L)]); hn=blob([C((.52,-.3,-.55),(.45,-.72,-.6),.09,.07,c),*[C((.45,-.74,-.6),(.45+.08*j,-.88,-.63),.035,.045,c) for j in(-1,0,1)]],('gloss',dict(r=.25,sss=.35)),k=.05,res=.02); A(lambda t:hn.location.__setitem__(0,.03*sin(4*t)))
def lasers(o,X,Y,t):
    for i,c in enumerate(('#ff3af0','#2affe8','#7aff3a','#ffd23a','#7a5aff')): a=math.radians(-60+30*i+26*sin(t+i*.21)); u=(X-(i-2)*.12)*math.cos(a)+(Y-1.15)*math.sin(a); v=(X-(i-2)*.12)*math.sin(a)-(Y-1.15)*math.cos(a); o['b']+=((np.exp(-(u/.012)**2)*1.2+np.exp(-(u/(.03+.1*np.clip(v,0,3)))**2)*.28)*(v>0)*(.55+.45*sin(4*t+i*.3)))[...,None]*fx.H(c)
@item('avatar','m-dragon',still=0.55,bg=('#ff5a1a','#22030a','smoke','#ffb03a'),light=dict(rim='#ffb04a',rim2='#ff4a3a',key=.95),glow=.45,n=40,post=lambda o,X,Y,t:breath(o,X,Y,t))
def _():
    c='#c81e2e';d='#6a0a1a';y='#ffc46a'; sk=('gloss',dict(r=.3,sss=.12,coat=.5)); sc=lambda P:-.014*np.abs(np.sin(P[...,0]*24+np.floor(P[...,2]*8)*1.57)*np.sin(P[...,2]*25))
    hd=blob([E((.1,.05,.22),(.38,.34,.32),c),C((-.05,-.05,.14),(-.62,-.12,.04),.24,.13,c),E((-.66,-.12,.12),(.12,.14,.09),c),E((-.02,-.24,.36),(.2,.09,.08),d,rot=(0,18,0)),Pt([(.25,.1,.1),(.55,.15,-.2),(.4,.1,-1.0)],(.27,.32,.4),c)],sk,k=.13,disp=sc,res=.022,paint=[S(lambda P:P[...,0]-.12-.35*(P[...,2]+.2)*0+.6*(P[...,2]+.35)*.6,y,(0,)*3,(1,)*3) if False else E((.14,-.12,-.8),(.2,.3,.5),y)],sub=[E((-.73,-.24,.15),(.035,.05,.03),'#1c0308')])
    jw=G([blob([C((.0,-.05,-.1),(-.54,-.12,-.13),.13,.075,c)],sk,k=.05,disp=sc,paint=[C((.0,-.05,-.0),(-.54,-.12,-.05),.08,.05,'#ff7a6a')],res=.02),*[cone((-.5+.13*i,-.19,-.05),.024,.085,mat('gloss','#fff6e0'),bev=0) for i in range(4)]],(.1,0,-.05)); tt=[cone((-.68+.12*i,-.235-.01*(i%2),-.03+.015*i),.028,.1,mat('gloss','#fff6e0'),(180,0,0),bev=0) for i in range(5)]
    hr=[tube(spl([(.2,s*.16+.05,.45),(.5,s*.22+.05,.68),(.86,s*.24+.05,.7)],12),[.095-.0078*i for i in range(12)],mat('gloss','#3a2a2a',r=.3)) for s in(-1,1)]; sp=[cone((.42+.11*i,.1,.33-.17*i),.07,.26,mat('gloss','#ff8a2a'),(0,62+12*i,0),bev=0) for i in range(5)]; e=eye(-.03,-.27,.27,.095,iris='#ffd21e',pupil='slit',lid=.34,lidc='#9a1424',tilt=-24,look=(-14,0),em=1.5); A(lambda t:e.set(.34+.5*pulse(t,.12,.06)))
    g=G([hd,jw,*tt,*hr,*sp]+e.objs,(.45,0,-.7)); l=lamp((-.75,-.6,-.1),.1,.2,'#ff8a2a'); on=lambda t:smooth(.3,.4,t)*(1-smooth(.72,.84,t)); A(lambda t:(jw.rotation_euler.__setitem__(1,-.5*on(t)-.04*sin(t)),g.rotation_euler.__setitem__(1,.09*smooth(.1,.28,t)*(1-smooth(.3,.4,t))-.07*on(t)),setattr(g,'location',(.47+.05*(1-on(t)),0,-.68)),setattr(l.data,'energy',.01+80*on(t))))
def breath(o,X,Y,t):
    a=smooth(.3,.4,t)*(1-smooth(.72,.84,t)); sm=1-a
    if a>0: v=(-.42-X)/.75; yc=.02-.22*v; w=.08+.5*np.clip(v,0,1.2); f=fx.fbm(X*3.2+t*8+30,Y*3.2+30,t*3,(8,64,3),4,2); d=np.exp(-((Y-yc)/w)**2*1.3)*smooth(-.1,.1,v)*(1.2-.35*v+f*1.1)*a; o['add']+=fx.ramp(np.clip(d,0,1.3),fx.FIRE)*1.0; k=smooth(.3,.8,d)[...,None]*.8; o['c']*=1-k; o['a']*=1-k
    o['add']+=fx.parts(X,Y,t,26,6,(-.2,1),(.006,.014),('#ffb04a','#ff5a2a'),.15,((-1,1),(-1.1,1.1)),1.8)
