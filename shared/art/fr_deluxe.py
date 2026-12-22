# Deluxe-Rahmen
from run import *
from fr_pixel import P2,out,hsv,lin,ringshine
from av_tiere import ear
def leafp(L=.3,w=.09,n=14,s=.6): return [(w*math.sin(pi*u)**s*q*(1.15-.3*u),L*u) for q,U in((1,np.linspace(0,1,n)),(-1,np.linspace(1,0,n)[1:-1])) for u in U]
def leaf(L=.3,w=.09,col='#3fae3a',cup=.25,m=None,vein=None):   # gewölbtes Blatt mit Mittelrippe, zeigt nach +Z
    nu,nv=10,7; v=[];f=[]
    for i in range(nu):
        u=i/(nu-1); W=w*max(.02,math.sin(pi*min(1,u*.94+.04))**.7*(1.2-.35*u))
        for j in range(nv): q=j/(nv-1)*2-1; v.append((W*q,-cup*W*(1-abs(q))*1.2-.12*L*math.sin(pi*u)+.0,L*u))
    for i in range(nu-1):
        for j in range(nv-1): a=i*nv+j; f.append((a,a+1,a+nv+1,a+nv))
    return addo('leaf',pymesh(v,f),m or mat('gloss',col,r=.35,sss=.25,coat=.3))
def wingp(s,n=5): pass
def halo_ring(m,R=1.05,r=.05,y=0): return torus((0,y,0),R,r,m)
@item('frame','x-cat',light=dict(rim='#ffd0e8',rim2='#d8c0ff',key=1.25),post=lambda o,X,Y,t:None)
def _():
    c='#fff2e2';c2='#ff8420'; tr=blob([Tr((0,0,0),1.07,.055,c)],res=.03,paint=[E((1.1*math.cos(a),0,1.1*math.sin(a)),(.13,.3,.13),c2) for a in(pi*.14,pi*.86,-pi*.12,-pi*.88)]); fur(tr,42000,.085,combf=lambda p:np.c_[-p[:,2],0*p[:,0]-.4,p[:,0]]*.7,w=.0055)
    for s in(-1,1):   # Ohren wachsen aus dem Ring (unten rund ausgeschnitten)
        e=blob([C((s*.56,.02,.8),(s*.88,-.02,1.42),.33,.045,c)],k=.07,res=.02,sub=[E((0,0,0),(1.0,6,1.0),c),E((s*.71,-.36,1.1),(.15,.22,.3),'#ff6a9a',rot=(0,s*27,0))],paint=[E((s*.88,0,1.44),(.17,.4,.17),c2)]); fur(e,12000,.06,(0,.1,.6),w=.0045); g_=G([e],(s*.6,0,.85)); twitch(g_,s*12,.35+.07*(s<0))
    tl=blob([Pt([(.55,.12,-1.0),(1.0,.12,-1.22),(1.28,.05,-1.02),(1.24,0,-.66),(1.33,0,-.42)],(.09,.11,.12,.12,.07),c2)],res=.03,paint=[E((1.33,0,-.42),(.2,.3,.17),c)]); fur(tl,20000,.09,(.1,-.2,.6),w=.0055); g=G([tl],(.6,.1,-1.05)); A(lambda t:g.rotation_euler.__setitem__(1,.16*sin(t)-.02))
    P_=[]
    for s in(-1,1): q=blob([E((s*.34,-.12,-1.02),(.17,.14,.13),c)]+[E((s*.34+x,-.22,-.96),(.05,.06,.06),c) for x in(-.09,0,.09)],k=.06,res=.02); fur(q,7000,.035,(0,-.2,.2)); P_.append(q); [ball((s*.34+x,-.285,z),(rx,.03,rz),mat('gloss','#ff7aa8',r=.3)) for x,z,rx,rz in((0,-1.045,.06,.045),(-.09,-.955,.024,.03),(0,-.94,.026,.032),(.09,-.955,.024,.03))]
    bl=G([ball((0,-.16,-1.13),.1,mat('gold','#ffc02a')),torus((0,-.16,-1.12),.1,.014,mat('gold','#c87a0a'),(0,0,0)),ball((0,-.25,-1.17),.022,'#2a1408'),box((0,-.24,-1.2),(.007,.02,.03),'#2a1408',bev=0)],(0,-.1,-1.03)); sway(bl,16,2); flaum(.3)
@item('frame','x-flowers',light=dict(rim='#fff0c8',rim2='#ffc0e8',key=1.3),glow=.15,n=40)
def _():
    rg=np.random.default_rng(6); vi=[tube([P2(tau*i/60,1.08+.035*math.sin(tau*(i/60*9+k*.5)),.03*math.cos(tau*(i/60*9+k*.5))) for i in range(60)],.018,mat('matte',['#4a7a2a','#6a9a3a'][k]),cyc=True) for k in(0,1)]
    for i in range(46): a=tau*i/46+rg.uniform(-.05,.05); l=leaf(rg.uniform(.17,.27),.07,['#3f9a3a','#66b84a','#2f7a3a'][i%3]); out(l,a,1.06,.02,rg.uniform(-.5,.5)); l.rotation_euler[1]+=rg.uniform(-1.1,1.1); b=l.rotation_euler[1]; A(lambda t,l=l,b=b,p=rg.random():l.rotation_euler.__setitem__(1,b+.07*sin(t+p)))
    def flower(col,mid,n,R,typ):
        o=[]
        for ly in range(2 if typ!='d' else 1):
            for i in range(n): p=leaf(R*(1-.3*ly),R*(.34 if typ!='d' else .16),col if ly==0 else mixc(col,'#ffffff',.25),cup=.5 if typ!='d' else .15,m=mat('skin',col if ly==0 else mixc(col,'#ffffff',.25),sss=.5,r=.5)); p.rotation_euler=(.35+.35*ly,tau*(i+.5*ly)/n,0); p.location=(0,-.03*ly,0); p.rotation_mode='XYZ'; o.append(p)
        for p in o: a=p.rotation_euler[1]; p.rotation_mode='QUATERNION'; from mathutils import Quaternion; p.rotation_quaternion=Quaternion((0,1,0),a)@Quaternion((1,0,0),.3+.3*(p.location.y<-.01))
        o.append(ball((0,-.05,0),(R*.24,R*.16,R*.24),mat('cloth',mid,bump=1,bscale=30))); return G(o)
    F=[('#ff6aa8','#ffe04a',6,.27,'r'),('#ffffff','#ffc02a',13,.21,'d'),('#b07aff','#fff0a0',5,.23,'r'),('#ffb02a','#a8401a',7,.24,'r'),('#5ab8ff','#ffffff',5,.17,'r'),('#ff4a5a','#ffe04a',6,.22,'r')]
    for i in range(15): c=F[i%6]; a=pi/2+tau*(i+.5*(i%2)*.5)/15+.1; f=flower(*c); f.location=P2(a,1.12+.05*(-1)**i,-.12-.02*(i%3)); s=1.15 if i%3==0 else .9; A(lambda t,f=f,p=i/15,s=s,i=i:(setattr(f,'scale',(s*(1+.09*sin(2*t-p)),)*3),f.rotation_euler.__setitem__(1,.22*sin(t+p*2)*(-1)**i)))
    bt=G([ball((0,-.02,0),(.05,.06,.05),mat('matte','#ffc02a')),*[box((0,-.02+.0,z),(.052,.06,.01),'#2a1a0a',bev=0) for z in(-.02,.02)],*[ball((s*.05,.0,.05),(.05,.012,.035),mat('gloss','#e8f8ff',alpha=.6)) for s in(-1,1)]]); A(lambda t:(setattr(bt,'location',P2(tau*t+1,1.34+.06*sin(5*t),-.4)),bt.rotation_euler.__setitem__(1,-(tau*t+1)+.3*sin(5*t))))
@item('frame','x-laurel',light=dict(rim='#ffe8a0',rim2='#ffb05a',key=1.4),glow=.3,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#fff0b0',R=1.2,w=.2,k=1.4),fx.add_glints(o['add'],X,Y,t,[(-.95,.75,.34,.1),(.95,.75,.34,.45),(-1.2,-.2,.24,.7),(1.2,-.2,.24,.9)],'#fff6d0',1.6)) and None)
def _():
    go=mat('gold','#ffb52e',r=.2); g2=mat('gold','#ffd86a',r=.16)
    for s in(-1,1):
        tube([P2(pi/2+s*x,1.08) for x in np.linspace(.42,pi-.12,30)],[.02+.012*i/29 for i in range(30)],go)
        for i in range(15):
            a=pi/2+s*(.42+(pi-.65)*i/14)
            for k in(0,1): l=leaf(.3-.03*k,.085,m=g2 if k else go,cup=.4); out(l,a,1.07+.03*k,-.03-.05*k); b=l.rotation_euler[1]-s*(.55+.5*(1-k)*-1+.35*k)-s*.35; A(lambda t,l=l,b=b,i=i,s=s,k=k:(l.rotation_euler.__setitem__(1,b+s*.1*sin(t-i/15)),l.rotation_euler.__setitem__(2,s*.5+.35*sin(t-i/15+k*.3))))
            if i%4==1: ball(P2(a-s*.05,1.2,-.08),.035,mat('gloss','#e81e3a',r=.05))
    r_=mat('gloss','#e8142a',r=.35); [plate(spl([(0,0),(s*.12,.09),(s*.27,.1),(s*.27,-.08),(s*.12,-.07)][::s],24,True),.05,r_,(0,-.14,-1.14)) for s in(-1,1)]; ball((0,-.2,-1.14),(.06,.05,.065),r_); rb=[G([plate([(0,0),(s*.1,-.02),(s*.26,-.3),(s*.17,-.27),(s*.12,-.34)][::s],.03,r_,(0,-.1,-1.16))],(0,-.1,-1.16)) for s in(-1,1)]; [sway(q,7,1,.3*i) for i,q in enumerate(rb)]; st=brill((0,-.1,1.12),.13,mat('gloss','#ff2a4a',em=.9,r=.02),(80,0,0)); cr=G([torus((0,-.06,1.12),.15,.03,g2),*[ball((.19*math.cos(a),-.06,1.12+.19*math.sin(a)),.03,g2) for a in np.linspace(0,tau,8,endpoint=False)]])
@item('frame','x-headphones',light=dict(rim='#5ae0ff',rim2='#ff5ad8',key=1.1,rimk=1.6),glow=.5,n=36,post=lambda o,X,Y,t:hpw(o,X,Y,t))
def _():
    bk=mat('gloss','#1a1726',r=.2); wh=mat('gloss','#f2f4ff',r=.15); tube([P2(a,1.17,.0) for a in np.linspace(.12,pi-.12,40)],.085,bk); tube([P2(a,1.17,-.075) for a in np.linspace(.5,pi-.5,30)],.05,mat('cloth','#3a3454')); L=[]
    for i in range(22): m=mat('glow','#ffffff',em=3,r=.5+i*.001); L.append(m); a=.42+(pi-.84)*i/21; out(ball((0,0,0),(.045,.03,.018),m),a,1.25,-.06)
    cups=[]
    for s in(-1,1):
        m=mat('glow','#ffffff',em=2.6,r=.6+s*.01); L.append(m); m2=mat('glow','#ffffff',em=2.4,r=.7+s*.01)
        g=G([cyl((s*1.16,0,-.02),.34,.24,bk,(0,90,0),bev=.06),cyl((s*1.03,0,-.02),.31,.12,mat('cloth','#2a2438'),(0,90,0),bev=.05),cyl((s*1.3,0,-.02),.27,.06,wh,(0,90,0),bev=.025),torus((s*1.29,0,-.02),.29,.022,m,(0,90,0)),torus((s*1.335,0,-.02),.16,.016,m,(0,90,0)),box((s*1.16,-.33,-.02),(.07,.03,.12),wh,bev=.02),tube([(s*1.16,-.35,.05),(s*1.16,-.37,-.09)],.012,m)]); g.rotation_euler[2]=0; cups.append(g); breathe(g,.03,4)
    def an(t):
        for i,m in enumerate(L): c=hsv(i/22-t if i<22 else .5+(i-22)*.35-t,.9); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(*c,1); emset(m,(2.2+1.6*max(0,sin(4*t))) if i>=22 else 2.6)
    A(an)
def hpw(o,X,Y,t):
    for s in(-1,1):
        d=np.hypot((X*s-1.2),Y+.02); a=np.abs(np.arctan2(Y+.02,X*s-1.2))
        for i in range(3): u=(t*2+i/3)%1; o['add']+=(np.exp(-((d-.2-.35*u)/.013)**2)*smooth(1.0,.5,a)*(1-u)*1.3)[...,None]*(hsv(.5+t+i*.12))
@item('frame','x-comic',light=dict(rim='#ffffff',rim2='#ffe08a',key=1.2,fill=1.0),glow=.0,n=32)
def _():
    def burst(n,R,r,sd,m,y,d=.05): rg=np.random.default_rng(sd); p=[]; [p.append((q*math.cos(pi*i/n),q*math.sin(pi*i/n))) for i in range(2*n) for q in[(R*rg.uniform(.86,1.04) if i%2==0 else r)]]; return plate(p,d,m,(0,y,0),holes=[circ2(.99,80)[::-1]],bev=.012)
    f=lambda c:mat('matte',c,em=.35); b1=burst(17,1.5,1.22,1,f('#111018'),.18); b2=burst(17,1.45,1.18,1,f('#ff2a3a'),.1); b3=burst(15,1.32,1.12,3,f('#ffd21a'),0); b4=burst(19,1.18,1.06,5,f('#ffffff'),-.08); k4=burst(19,1.215,1.09,5,f('#111018'),-.03); r1=torus((0,-.13,0),1.02,.03,f('#111018')); dots=[]
    for i in range(60):
        a=tau*i/60
        for j in range(2): dots.append(cyl(P2(a+j*.05,1.17+.055*j,-.035),.017-.004*j,.02,f('#ff7a1a'),(90,0,0),bev=0,seg=16))
    dg=G(dots); tx=G([text('POW!',(0,-.3,0),.52,f('#ffe81a'),.05,bev=.012),text('POW!',(.03,-.2,-.035),.52,f('#111018'),.03,bev=.05),text('POW!',(.0,-.24,.0),.52,f('#e8102a'),.03,bev=.035)]); tx.location=(.78,0,.95); st=[]
    for a,s,c in((pi*.86,.2,'#2ac8ff'),(-pi*.22,.16,'#2ac8ff'),(-pi*.72,.22,'#ff5ad8')): g=G([plate(star2(5,1.25,.62),.1,f('#111018'),(0,.05,0),bev=.02),plate(star2(5,1,.46),.16,f(c),(0,-.1,0),bev=.02)]); g.location=P2(a,1.28,-.25); st.append((g,s))
    pp=lambda t,p:1+.05*(sin(2*t+p)+.5*sin(4*t+p)); st4=lambda t:math.floor(t*8)/8
    A(lambda t:([setattr(o,'scale',(pp(t,p),1,pp(t,p)) if 0 else (pp(t,p),pp(t,p),1)) for o,p in((b1,0),(b2,0),(b3,.2),(b4,.4),(k4,.4))],[o.rotation_euler.__setitem__(1,q*(.12 if int(t*8)%2 else -.0)) for o,q in((b1,1),(b2,1),(b3,-1),(b4,1),(k4,1))],setattr(tx,'scale',(1+.16*max(0,sin(2*t)),)*3),tx.rotation_euler.__setitem__(1,-.22+.06*sin(2*t)),[(setattr(g,'scale',(s*(1+.25*sin(2*t+i*.33)),)*3),g.rotation_euler.__setitem__(1,.3*sin(2*t+i*.33))) for i,(g,s) in enumerate(st)]))
    x=tx.location; tx.location=(.62,0,1.05)
@item('frame','x-lights',light=dict(rim='#ffd8a0',rim2='#a8c8ff',key=.65,fill=.35),glow=.6,thr=.8,n=36)
def _():
    N=14; C5=['#ff2a3a','#ffb01e','#2aff6a','#2ab8ff','#ff4ae0']; P=[]
    for i in range(N*8): u=i/(N*8); s=.055*abs(math.sin(pi*u*N)); P.append(P2(tau*u+pi/2,1.05+s*0+.1-s,.0))
    tube(P,.018,mat('gloss','#1c4a2a'),cyc=True); tube([P2(tau*i/90+pi/2,1.1+.03*math.sin(tau*i/90*22),.03*math.cos(tau*i/90*22)) for i in range(90)],.012,mat('gloss','#2a6a3a'),cyc=True); B=[]
    for i in range(N):
        a=pi/2+tau*(i+.5)/N; m=mat('gloss',C5[i%5],em=3,sss=.2,r=.05+i*.0001); g=G([cyl((0,0,.02),.045,.09,mat('gloss','#1c4a2a')),torus((0,0,.055),.043,.01,mat('gold','#ffb52e'),(0,0,0)),lathe(spl([(.0,.31),(.03,.28),(.075,.19),(.085,.12),(.05,.06)],16),m)]); out(g,a,1.13,-.06); b=g.rotation_euler[1]; B.append((m,g,b,i))
    def an(t):
        for m,g,b,i in B: k=.12+.88*max(0,sin(2*t-i/N*2+ (i%2)*.5))**1.5; emset(m,3.6*k); g.rotation_euler[1]=b+.13*sin(t+i*.21)
    A(an)
    for i in range(28): a=tau*i/28+rnd(i); l=leaf(.15,.035,'#1f7a34'); out(l,a,1.06,.05); l.rotation_euler[1]+=(-1)**i*.9
def rnd(i): return .05*math.sin(i*12.9)
@item('frame','x-ice',light=dict(rim='#a8f0ff',rim2='#b8a8ff',key=1.2,fill=1.0,rimk=1.6),glow=.4,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#e8fcff',R=1.18,w=.25,k=1.1),fx.add_glints(o['add'],X,Y,t,[(-.85,.95,.36,.0),(.7,1.1,.3,.3),(1.2,-.4,.3,.55),(-1.1,-.6,.3,.8),(.1,-1.25,.24,.15)],'#ffffff',1.7),o['add'].__iadd__(fx.parts(X,Y,t,26,5,(.05,-.5),(.01,.018),('#ffffff',),.1,((-1.5,1.5),(-1.5,1.6)),.8,tw=2))) and None,n=40)
def _():
    rg=np.random.default_rng(8); ms=[mat('gloss',c,tr=.6,r=.04,ior=1.4,em=.18,film=300) for c in('#d8f8ff','#8ae0ff','#5ab8ff','#b8c8ff')]; torus((0,.05,0),1.06,.06,ms[1])
    for i in range(74):
        a=tau*i/74+rg.uniform(-.03,.03); big=.5+.5*math.cos(3*(a-pi/2)); L=rg.uniform(.12,.2)+.24*big**2*rg.uniform(.6,1.1); g=gem((0,0,0),rg.uniform(.032,.05)*(1+.5*big),L,ms[i%4],tip=.4); out(g,a,1.03,rg.uniform(-.14,.1),rg.random()*2); b=g.rotation_euler[1]+rg.normal(0,.32); g.rotation_euler[1]=b; A(lambda t,g=g,p=a/tau:setattr(g,'scale',(1,1,.84+.2*sin(t-p*2)) ))
@item('frame','x-angel',light=dict(rim='#fff4d0',rim2='#c8e0ff',key=1.3,fill=.9),glow=.45,n=40,post=lambda o,X,Y,t:(o['add'].__iadd__(fx.parts(X,Y,t,26,4,(.04,.7),(.01,.02),('#fff4c0','#ffffff'),.1,((-1.5,1.5),(-1.4,1.5)),1.0,tw=2)),fx.add_glints(o['add'],X,Y,t,[(-.3,1.32,.34,.1),(.32,1.28,.3,.6)],'#fff4c0',1.5)) and None)
def _():
    torus((0,0,0),1.05,.045,mat('gold','#ffd86a',r=.14)); torus((0,-.03,0),1.05,.016,mat('glow','#fff4c8',em=1.4)); h=torus((0,-.1,1.33),.36,.045,mat('glow','#ffd84a',em=1.8),(12,0,0),sc=(1,1,1)); h.rotation_euler=(math.radians(20),0,0); A(lambda t:(h.location.__setitem__(2,1.3+.04*sin(t)),h.rotation_euler.__setitem__(1,.06*sin(t))))
    for s in(-1,1):
        fs=[]
        for ly,(n,L0,L1,y,w_) in enumerate(((9,.55,.98,.12,.075),(8,.36,.62,.03,.07),(7,.2,.36,-.05,.06))):
            for i in range(n):
                u=i/(n-1); L=L0+(L1-L0)*math.sin(pi*(.12+.62*u)); f=plate([(x*s,z) for x,z in leafp(L,w_,12,.45)][::s],.012,mat('skin',['#ffffff','#f4f6ff','#fffaf0'][ly],sss=.6,r=.5,em=.12),(0,0,0),(90,0,0),.008,bres=1); q=tube([(0,-.018,.02),(0,-.018,L*.92)],[.008,.003],mat('gold','#ffe8b0')); g=G([f,q]); g.location=(s*(.0+.12*u),y-.01*i,.34*u-.04*ly); an_=math.radians(122-120*u); g.rotation_euler=(0,s*an_,0); fs.append((g,an_,u))
        W=G([g for g,_,_ in fs]); W.location=(s*.95,.05,-.2); W.scale=(.61,1,.76)
        A(lambda t,W=W,fs=fs,s=s:(W.rotation_euler.__setitem__(1,-s*(.02+.16*sin(2*t))),[g.rotation_euler.__setitem__(1,s*(a-.12*u*sin(2*t-.14))) for g,a,u in fs]))
@item('frame','x-devil',light=dict(rim='#ff5a2a',rim2='#ff2a8a',key=1.05,rimk=1.7),glow=.45,n=40,post=lambda o,X,Y,t:dvl(o,X,Y,t))
def _():
    rk=mat('matte','#1c1014',bump=1.2,bscale=6,r=.6); torus((0,0,0),1.06,.07,rk); torus((0,-.02,0),1.06,.045,mat('glow','#ff3a0a',em=1.2)); hm=mat('gloss','#2a0a10',r=.15); ho=mat('gloss','#e81428',r=.14)
    for s in(-1,1):
        p=spl([(s*.52,-.02,.9),(s*.78,-.05,1.12),(s*.86,-.12,1.36),(s*.7,-.2,1.52)],18); tube(p,[.135-.0072*i for i in range(18)],ho); [torus(p[i],.137-.0072*i,.012,hm,(0,0,0)).__setattr__('rotation_euler',(Vector(p[i+1])-Vector(p[i])).to_track_quat('Z','Y').to_euler()) for i in(2,4,6,8,10,12)]
        ed=spl([(0,.05),(.12,.4),(.62,.62),(.5,.3),(.6,.06),(.42,.04),(.42,-.22),(.24,-.08),(.1,-.3)],50,True); m=mat('skin','#c8102a',sss=.5,r=.4,coat=.4); w=G([plate([(s*x,z) for x,z in ed][::s],.02,m,(0,0,0),(90,0,0),.01),*[tube([(0,-.02,.03),(s*x*.55,-.04,z*.6+.05),(s*x,-.02,z)],[.035,.026,.008],hm) for x,z in((.62,.62),(.6,.06),(.42,-.22))],cone((s*.63,0,.66),.02,.12,mat('gloss','#ffe8c0'),(0,s*40,0))]); w.location=(s*.98,.1,-.12); w.scale=(.86,)*3; w.location[0]=s*.93; A(lambda t,w=w,s=s:(w.rotation_euler.__setitem__(1,-s*(.12+.2*sin(2*t))),w.scale.__setitem__(0,.82-.12*sin(2*t))))
    tp=lambda t:spl([(.35,.1,-1.05),(.72,.05,-1.3),(1.08,-.05,-1.22+.06*sin(t)),(1.2+.05*sin(t),-.1,-.92),(1.38+.09*sin(t),-.1,-.72+.05*cos(t))],14); tl=tube(tp(0),[.055-.0028*i for i in range(14)],ho); sp=plate([(0,.2),(.11,.04),(.05,.05),(.03,-.03),(-.03,-.03),(-.05,.05),(-.11,.04)],.04,ho,(0,0,0),(90,0,0),.012)
    def an(t):
        p=tp(t); [setattr(q,'co',(*x,1)) for q,x in zip(tl.data.splines[0].points,p)]; tl.data.update_tag(); sp.location=p[-1]; d=Vector(p[-1])-Vector(p[-3]); sp.rotation_euler=(pi/2,math.atan2(d.x,d.z),0)
    A(an)
def dvl(o,X,Y,t):
    r=np.hypot(X,Y); a=np.arctan2(Y,X)/tau; f=fx.fbm(a*12+30,(r-1)*3-t*3+20,t*2,(12,3,2),4,2)*1.3; d=(1-(r-1)/(.12+.12*np.clip(Y*.5+.5,0,1)))+f*.8; d=np.clip(d,0,1)*smooth(.97,1.02,r)*(1-o['a'][...,0]*.8); o['add']+=fx.ramp(d*.95,fx.FIRE)*.7; o['add']+=fx.parts(X,Y,t,30,6,(.08,1),(.01,.02),('#ff8a2a','#ff3a1a'),.12,((-1.4,1.4),(-1.5,1.5)),1.4)
@item('frame','x-orbit',light=dict(rim='#8ad8ff',rim2='#c88aff',key=1.2,rimk=1.3),glow=.5,n=48,hole=.985,post=lambda o,X,Y,t:orb(o,X,Y,t))
def _():
    from av_space import bandmat
    for (rx,rz,sp,ph,q,cs),tl in zip(((1.42,.52,1,.0,.13,['#ff8a3a','#ffd08a','#e8602a','#ffe8b8']),(1.42,.52,-1,.4,.1,['#2a6af0','#8ae0ff','#2a8a4a','#ffffff']),(1.42,.52,1,.7,.075,['#b03af0','#ffa8f0','#7a1ad0','#ffa8f0'])),(-.45,.45,1.45)):
        f=lambda u,rx=rx,rz=rz,tl=tl:(lambda x,z,y:(x*math.cos(tl)+z*math.sin(tl),y,-x*math.sin(tl)+z*math.cos(tl)))(rx*math.cos(tau*u),rz*math.sin(tau*u),1.1*math.sin(tau*u))
        tube([f(i/80) for i in range(80)],.008,mat('glow',{.13:'#ffb05a',.1:'#5ac8ff',.075:'#d87aff'}[q],em=.7),cyc=True); q*=1.35; p=ball((0,0,0),q,bandmat(cs)); tr_=[ball((0,0,0),q*.5*(1-.09*i),mat('glow',cs[1],em=1.5*(1-.1*i),r=.5+.001*i)) for i in range(1,9)]; [A(lambda t,b=b,i=i,f=f,sp=sp,ph=ph:setattr(b,'location',f(sp*(t-.012*i-.012)+ph))) for i,b in enumerate(tr_)]; g=G([p]+([torus((0,0,0),q*1.6,q*.14,mat('gloss','#ffe8b8',em=.2),(18,0,0),sc=(1,1,.3))] if q>.12 else [])); A(lambda t,g=g,p=p,f=f,sp=sp,ph=ph:(setattr(g,'location',f(sp*t+ph)),p.rotation_euler.__setitem__(2,tau*t*2)))
    for k in range(3): m=ball((0,0,0),.03,mat('glow','#ffffff',em=4)); A(lambda t,m=m,k=k:setattr(m,'location',P2(tau*(t*2+k/3),1.06,-.2)))
    torus((0,.02,0),1.03,.022,mat('chrome','#c8d8ff'))
def orb(o,X,Y,t): r=np.hypot(X,Y); o['add']+=(np.exp(-((r-1.03)/.09)**2)*.35)[...,None]*fx.H('#5a8aff'); o['add']+=fx.parts(X,Y,t,34,3,(0,0),(.008,.016),('#ffffff','#a8d8ff','#ffd8a8'),0,((-1.5,1.5),(-1.5,1.5)),1,tw=2)
def ringfire(o,X,Y,t,rmp,k=1.0,h=.42,sp=4,sd=2,base=1.0,lean=.35):
    r=np.hypot(X,Y); a=np.arctan2(Y,X)/tau; up=np.clip(Y/np.maximum(r,.01)*.5+.5,0,1); L=h*(.55+.75*up); u=(r-base)/L
    aw=a+.012*fx.pn(a*10+20,(r-1)*4-t*sp+20,t*2,(10,sp,2),sd+9)+lean*.0; f=fx.fbm(aw*18+30,(r-1)*2.6-t*sp+20,t*3,(18,sp,3),5,sd)*1.7; g=fx.fbm(aw*9+30,(r-1)*1.6-t*2+20,t*2,(9,2,2),3,sd+5)*1.3
    d=1.08-u*1.05+(f*.7+g*.75)*smooth(-.1,.5,u); d=np.clip(d,0,1.15)*smooth(base-.045,base+.02,r)*smooth(1.58,1.35,np.maximum(np.abs(X),np.abs(Y))); o['add']+=fx.ramp(d,rmp)*k; return d
@item('frame','x-flames',light=None,flat=1,glow=0,n=40,mask=0,post=lambda o,X,Y,t:(ringfire(o,X,Y,t,fx.FIRE,1.0,.44),o['add'].__iadd__(fx.parts(X,Y,t,44,6,(.1,1),(.007,.017),('#ffd04a','#ff6a2a','#fff0a0'),.14,((-1.4,1.4),(-1.3,1.5)),2)*smooth(1.0,1.08,np.hypot(X,Y))[...,None])) and None)
def _(): pass
@item('frame','x-diamond',light=dict(rim='#d8e8ff',rim2='#ffd0f0',key=.95,fill=.7,rimk=1.5),glow=.45,n=40,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#ffffff',R=1.08,w=.12,k=1.2,n=2),fx.add_glints(o['add'],X,Y,t,[(0,1.33,.46,.0),(-.42,1.2,.34,.3),(.42,1.2,.34,.6),(-1.08,-.1,.28,.45),(1.08,-.1,.28,.85),(0,-1.08,.3,.2)],'#ffffff',1.9)) and None)
def _():
    pt=mat('chrome','#e8ecf8',r=.08); dm=lambda c='#e8f6ff':mat('chrome',c,r=.03,film=330,coat=1); torus((0,.02,0),1.03,.022,pt); torus((0,.02,0),1.16,.018,pt); N=34
    for i in range(N): a=tau*i/N+pi/2; b=brill(P2(a,1.095,-.03),.062,dm(),(80,0,0)); A(lambda t,b=b,i=i:(b.rotation_euler.__setitem__(0,1.4+.3*sin(2*t-i/N*3)),b.rotation_euler.__setitem__(2,.3*cos(2*t-i/N*3))))
    pts=[(-.78,.93,.09),(-.52,1.14,.12),(-.26,1.2,.1),(0,1.3,.17),(.26,1.2,.1),(.52,1.14,.12),(.78,.93,.09)]; g=[]
    for i,(x,z,s) in enumerate(pts): b=brill((x,-.1,z),s,dm(['#e8f6ff','#ffd8f0','#d8f0ff','#bfe8ff'][min(i,6-i)]),(78,0,0)); g+=[b,torus((x,-.07,z),s*1.06,.016,pt)]+[ball((x+s*1.07*math.cos(q),-.11,z+s*1.07*math.sin(q)),.02,pt) for q in np.linspace(.4,tau+.4,4,endpoint=False)]; A(lambda t,b=b,i=i:b.rotation_euler.__setitem__(1,.35*sin(t+i*.12)))
    for s in(-1,1): g+=[tube(spl([(s*.95,-.02,.62),(s*.72,-.05,.84),(s*.4,-.05,.98),(0,-.05,1.06)],20),.026,pt),tube(spl([(s*.9,-.03,.75),(s*.66,-.05,1.02),(s*.4,-.05,1.12),(s*.12,-.05,1.12)],20),.016,pt)]
    for i in range(3): x=(-.13,0,.13)[i]; tube([(x*.7,-.05,1.12),(x,-.06,1.5-.06*abs(i-1))],.012,pt); ball((x,-.06,1.52-.06*abs(i-1)),.028,mat('pearl','#ffffff'))
