# Effekt-Rahmen
from run import *
from fr_pixel import P2,out,hsv,lin,ringshine
from fr_deluxe import leaf,ringfire
from fr_anim import comet,twk,swirl
from mathutils import Quaternion
def RA(X,Y): return np.hypot(X,Y),np.arctan2(Y,X)/tau%1
def band(r,R,w,p=2): return np.exp(-(np.abs(r-R)/w)**p)
def segs(a,n,fill=.8,off=0,s=.004): q=((a*n+off)%1); return smooth(0,s*n,q)*smooth(fill+s*n,fill,q)
@item('frame','z-radar',light=None,flat=1,glow=0,n=48,post=lambda o,X,Y,t:rad(o,X,Y,t))
def _(): pass
def rad(o,X,Y,t):
    r,a=RA(X,Y); g=fx.H('#2aff7a'); b=smooth(.99,1.01,r)*smooth(1.5,1.48,r); o['c']+=(b[...,None]*fx.H('#04180e')); o['a']=np.maximum(o['a'],(b*.72)[...,None]); sw=(a+t)%1; tr=np.exp(-sw*5.5)*b; o['add']+=(tr*.75+np.exp(-(np.minimum(sw,1-sw)/.004)**2)*b*1.6)[...,None]*g
    for R,w,k in((1.02,.012,1.4),(1.17,.004,.5),(1.33,.004,.5),(1.49,.01,1.3)): o['add']+=(band(r,R,w)*k)[...,None]*g
    tk=segs(a,72,.12,.06,.0012)*((r>1.42)&(r<1.48))+segs(a,24,.08,.04,.0015)*((r>1.03)&(r<1.48))*.35+segs(a,12,.05,.025,.0015)*((r>1.37)&(r<1.48)); o['add']+=(tk*.9)[...,None]*g; q=np.random.default_rng(4)
    for i in range(11):
        A_,R=q.random(),q.uniform(1.09,1.43); age=(A_+t)%1; f=np.exp(-age*4.5); x,y=P2(tau*A_,R)[::2]; c=fx.H('#ff4a5a' if i%4==0 else '#a8ffb8'); o['add']+=(fx.dot(X,Y,x,y,.026)*f*2.6)[...,None]*c; d=np.hypot(X-x,Y-y); o['add']+=(np.exp(-((d-.03-.12*age*2.2)/.007)**2)*f*1.3)[...,None]*c
        if i%4==0: s=.055+.02*(1-f); bx=np.maximum(abs(X-x),abs(Y-y)); o['add']+=((np.abs(bx-s)<.006)*(np.minimum(abs(X-x),abs(Y-y))>s*.4)*f*1.6)[...,None]*c
@item('frame','z-glitch',light=dict(rim='#ff2a8a',rim2='#2af0ff',key=.8,rimk=1.6),glow=.4,n=40,ms=60,post=lambda o,X,Y,t:gli(o,X,Y,t))
def _():
    m=mat('gloss','#f4f6ff',r=.1,em=.35); rg=np.random.default_rng(2)
    for i in range(16): a=tau*i/16; p=[P2(a+q,1.1)[::2] for q in np.linspace(.03,tau/16-.03,8)]; tube([(x,0,z) for x,z in p],.045 if i%4 else .075,m)
    for a in(pi/4,3*pi/4,5*pi/4,7*pi/4): b=box(P2(a,1.24),(.09,.04,.09),m,(0,45,0),.01)
def gli(o,X,Y,t):
    fr=int(round(t*40)); N=X.shape[0]; rg=np.random.default_rng(fr//2+7); on=(fr%20) in(0,1,2,3,8,9,14,15,16); c,a=o['c'].copy(),o['a'].copy(); sh=int(N*(.028 if on else .009)); R=np.roll(a,-sh,1)[...,0]; B_=np.roll(a,sh,1)[...,0]
    if on:
        for _ in range(9): y0=int(rg.integers(0,N-20)); h=int(rg.integers(4,26)); d=int(rg.normal(0,N*.06)); c[y0:y0+h]=np.roll(c[y0:y0+h],d,1); a[y0:y0+h]=np.roll(a[y0:y0+h],d,1); R[y0:y0+h]=np.roll(R[y0:y0+h],d+sh//2,0 if False else 1); B_[y0:y0+h]=np.roll(B_[y0:y0+h],d-sh//2,1)
    r=np.hypot(X,Y); k=smooth(.965,1.0,r); sc=.75+.25*np.sin(Y*N*.55+tau*t*2); col=np.stack([np.maximum(c[...,0]*a[...,0],R*1.1),c[...,1]*a[...,0]+B_*.35*(1-a[...,0]),np.maximum(c[...,2]*a[...,0],B_*1.15)],-1)*sc[...,None]; al=np.clip(np.maximum(a[...,0],np.maximum(R,B_)*.9),0,1)*k; o['c']=col*k[...,None]; o['a']=al[...,None]
    if on:
        for _ in range(16): x,y=rg.uniform(-1.4,1.4),rg.uniform(-1.4,1.4); w,h=rg.uniform(.03,.22),rg.uniform(.01,.035); m=(abs(X-x)<w)&(abs(Y-y)<h)&(r>1.02)&(r<1.5); o['add']+=(m*1.2)[...,None]*fx.H(['#ff2a8a','#2af0ff','#ffffff','#ffe82a'][int(rg.integers(4))])
@item('frame','z-rainbow',light=None,flat=1,glow=0,n=40,mask=0,post=lambda o,X,Y,t:rbw(o,X,Y,t))
def _(): pass
def rbw(o,X,Y,t):
    r,a=RA(X,Y); n=fx.pn(a*6+20,r*2+20,t*2,(6,64,2),3)*.05; R=1.13+.028*np.sin(tau*(a*6-t*2))+n*.6; w=.075+.018*np.sin(tau*(a*4+t)); u=(r-R)/w; H_=np.stack([.5+.5*np.cos(tau*(a*2-t+u*.09+q)) for q in(0,-.333,-.667)],-1)**1.4; m=smooth(1.08,.94,np.abs(u))*smooth(.965,1.0,r); hl=np.exp(-((u+.3)/.22)**2)*(.75+.35*np.sin(tau*(a*3-t*2)))+.45*np.exp(-((u-.55)/.16)**2); sh=1-.42*smooth(.15,1,u); o['c']=(H_*1.05*sh[...,None]+hl[...,None]*.75)*m[...,None]; o['a']=m[...,None]; o['add']+=(np.exp(-np.maximum(np.abs(u)-1,0)**1.1*1.35)*(1-m)*.62*smooth(.97,1.02,r))[...,None]*H_; twk(o,X,Y,t,46,4,1.05,1.48,('#ffffff',),(.008,.017),1.5)
@item('frame','z-electric',light=dict(rim='#5ab8ff',rim2='#8a7aff',key=.9,rimk=1.5),glow=.5,n=40,post=lambda o,X,Y,t:elc(o,X,Y,t))
def _():
    dk=mat('metal','#2a3048',r=.28); torus((0,.05,0),1.03,.03,dk); cu=mat('gold','#e8783a',r=.2)
    for i in range(6):
        g=G([cyl((0,0,.0),.1,.05,dk,bev=.015),*[torus((0,0,.045+.034*k),.06,.017,cu,(0,0,0)) for k in range(4)],cyl((0,0,.1),.042,.2,mat('gloss','#e8ecff')),ball((0,0,.24),.065,mat('chrome','#dfe8ff')),ball((0,0,.24),.072,mat('glow','#5ac8ff',em=.0,alpha=.0))]); out(g,tau*i/6+pi/2,1.06,-.04); l=lamp(P2(tau*i/6+pi/2,1.32,-.3),2,.05,'#7ac8ff'); A(lambda t,l=l,i=i:setattr(l.data,'energy',1+7*max(0,sin(5*t+i*.37))))
def elc(o,X,Y,t):
    fr=int(round(t*40)); E_=np.zeros(X.shape); G_=E_.copy()
    for i in range(6):
        for k in range(2):
            rg=np.random.default_rng((fr//2)*50+i*7+k)
            if k and rg.random()<.45: continue
            a0,a1=tau*i/6+pi/2,tau*(i+1)/6+pi/2; n=6; R=1.31; p=[P2(a0+(a1-a0)*u,R+(.05+.09*k)*math.sin(pi*u)*(1 if k==0 else -1.3)+rg.normal(0,.028)*(0<u<1))[::2] for u in np.linspace(0,1,n)]; pts=np.concatenate([fx.bolt(p[j],p[j+1],rg,.16,3)[(j>0):] for j in range(n-1)]); f=(1.0,.55)[k]*rg.uniform(.65,1.15); E_+=fx.draw_line(X,Y,pts,.011,1.8)*f; G_+=fx.draw_line(X,Y,pts,.06,1.0)*f
            if rg.random()<.4: j=int(rg.integers(4,len(pts)-4)); q=pts[j]; e=q*(1+rg.uniform(.08,.16))+rg.normal(0,.06,2); E_+=fx.draw_line(X,Y,fx.bolt(q,e,rg,.2,3),.007,1.8)*f*.8
        x,y=P2(tau*i/6+pi/2,1.31)[::2]; G_+=fx.dot(X,Y,x,y,.09)*(1.0+.5*sin(5*t+i*.37))
    o['add']+=(E_*2.8)[...,None]*fx.H('#e8f8ff')+(G_*.75)[...,None]*fx.H('#2a8aff')
@item('frame','z-fireworks',light=None,flat=1,glow=0,n=48,ms=55,post=lambda o,X,Y,t:fwk(o,X,Y,t))
def _(): pass
def fwk(o,X,Y,t):
    r,a=RA(X,Y); o['add']+=(band(r,1.03,.014)*1.2+band(r,1.03,.05)*.35)[...,None]*fx.H('#ffd86a'); B_=[(.55,1.18,.0,'#ff3a8a','#ffd0e8'),(-1.0,.88,.18,'#3ac8ff','#d8f8ff'),(1.24,.08,.35,'#ffc02a','#fff4c8'),(-1.26,-.25,.52,'#8aff4a','#f0ffd0'),(.85,-1.0,.68,'#b06aff','#f0dcff'),(-.6,-1.18,.84,'#ff7a2a','#ffe8c8'),(-.25,1.3,.6,'#ffffff','#ffd86a')]
    q=np.random.default_rng(3)
    for x0,y0,p,c1,c2 in B_:
        u=(t-p)%1; nR=20
        if u<.18: v=u/.18; n=math.hypot(x0,y0); sx,sy=x0/n*1.02,y0/n*1.02; x,y=sx+(x0-sx)*v,sy+(y0-sy)*v; [o['add'].__iadd__((fx.dot(X,Y,x-(x0-sx)*.09*k,y-(y0-sy)*.09*k,.018-.002*k)*(1-k/7)*1.8)[...,None]*fx.H('#ffe8a8')) for k in range(6)]; continue
        v=(u-.18)/.66
        if v>1: continue
        if v<.12: o['add']+=(fx.dot(X,Y,x0,y0,.16)*(1-v/.12)*2.5)[...,None]*fx.H(c2)
        for ring,(m,S_) in enumerate(((nR,.4),(11,.24))):
            for i in range(m):
                an=tau*(i+.3*ring)/m+.2*q.random()*0; e=1-(1-min(1,v))**2.6; f=(1-v**1.6)*(1 if v<.45 else .55+.45*math.sin(v*60+i*2)); c=fx.H(c1 if ring==0 else c2)
                for k in range(5): e2=1-(1-max(0,v-.035*k))**2.6; x,y=x0+S_*e2*math.cos(an),y0+S_*e2*math.sin(an)-.13*v*v; o['add']+=(fx.dot(X,Y,x,y,.0195-.0026*k)*f*(1-k*.17)*2.3)[...,None]*(c if k else c*.5+.5)
@item('frame','z-neonpulse',light=dict(rim='#ff2ad8',rim2='#2af0ff',key=.5,fill=.35),glow=.65,thr=.8,n=36,post=lambda o,X,Y,t:npl(o,X,Y,t))
def _():
    for R,c,k in((1.05,'#ff2ad0',0),(1.17,'#8a4aff',.18),(1.29,'#2ae8ff',.36)):
        n=3
        for i in range(n):
            m=mat('glow',c,em=3,r=.5+R*.01+i*.001); a0=tau*i/n+R*3; g=G([tube([P2(a,R) for a in np.linspace(.09,tau/n-.09,30)],.02,m),*[cyl(P2(a,R,.02),.03,.05,mat('metal','#3a3a50'),(90,0,0),bev=.01) for a in(.05,tau/n-.05)]]); d=1 if k!=.18 else -1; A(lambda t,g=g,m=m,k=k,i=i,d=d,a0=a0:(g.rotation_euler.__setitem__(1,a0+d*tau*t/3),emset(m,.7+3.2*(.5+.5*sin(2*t-k-i*.0))**2)))
def npl(o,X,Y,t):
    r=np.hypot(X,Y)
    for i in range(2): u=(t*2+i*.5)%1; o['add']+=(band(r,1.03+.5*u,.016+.02*u)*(1-u)**1.5*.9)[...,None]*(fx.H('#ff2ad0')*(1-u)+fx.H('#2ae8ff')*u)
def flake(s,m,k=0):
    o=[]
    for i in range(6):
        a=tau*i/6; d=np.array((math.cos(a),0,math.sin(a))); o.append(tube([(0,0,0),d*s],.09*s,m,smooth_=False))
        for f,l in(((.42,.34),(.7,.26)) if k%2==0 else ((.55,.42),)):
            for q in(-1,1): e=np.array((math.cos(a+q*1.0),0,math.sin(a+q*1.0))); o.append(tube([d*s*f,d*s*f+e*s*l],.07*s,m,smooth_=False))
    if k%3==1: o.append(torus((0,0,0),s*.3,s*.055,m))
    return G(o)
@item('frame','z-snow',light=dict(rim='#c8f0ff',rim2='#c8c8ff',key=1.35,fill=.9),glow=.4,n=48,post=lambda o,X,Y,t:(o['add'].__iadd__(fx.parts(X,Y,t,60,3,(.12,-1),(.01,.026),('#ffffff','#d8f0ff'),.12,((-1.5,1.4),(-1.6,1.6)),1.1)*smooth(1.0,1.04,np.hypot(X,Y))[...,None]),fx.add_glints(o['add'],X,Y,t,[(.6,1.0,.26,0),(-1.05,.35,.22,.4),(.9,-.75,.24,.7)],'#ffffff',1.4)) and None)
def _():
    ic=mat('gloss','#c8ecff',tr=.45,r=.06,em=.12,film=280); torus((0,.05,0),1.04,.045,ic); sn=blob([Tr((0,0,0),1.06,.05,'#ffffff')]+[E(P2(a,1.09+.02*math.sin(a*7)),(.1,.09,.075+.03*math.sin(a*5)**2),'#ffffff') for a in np.linspace(.25,pi-.25,17)],('skin',dict(sss=.8,r=.7,bump=.3,bscale=20)),k=.08,res=.025,sub=[E((0,0,-.62),(1.6,.5,.95))]); rg=np.random.default_rng(4)
    for i in range(9): a=-pi*(.12+.76*i/8); L=rg.uniform(.12,.3); c=cone(P2(a,1.07+L*.0),.035,L,ic,(180,0,0),bev=0); c.location=(P2(a,1.07)[0],0,P2(a,1.07)[2]-L*.45)
    m=mat('gloss','#e8f8ff',r=.08,em=.3,film=300)
    for i,(a,s) in enumerate(((2.35,.24),(.75,.18),(-.5,.21),(3.6,.16),(-1.5,.15),(1.55,.14),(4.4,.2))): f=flake(s,m,i); A(lambda t,f=f,a=a,i=i:(setattr(f,'location',P2(a,1.26+.03*sin(t+i*.2),-.25)),setattr(f,'rotation_euler',(.35*sin(t+i*.3),tau*t/6*(1 if i%2 else -1),.5*sin(t+i*.17)))))
@item('frame','z-atom',light=dict(rim='#5af0ff',rim2='#a8ff5a',key=1.0,rimk=1.5),glow=.55,n=48,post=lambda o,X,Y,t:atm(o,X,Y,t))
def _():
    torus((0,.03,0),1.02,.028,mat('chrome','#b8d8ff'))
    for i,(c,tl) in enumerate((('#2ae8ff',.0),('#8aff3a',pi/3),('#ff5ad0',2*pi/3))):
        f=lambda u,tl=tl:(lambda x,z,y:(x*math.cos(tl)+z*math.sin(tl),y,-x*math.sin(tl)+z*math.cos(tl)))(1.45*math.cos(tau*u),1.06*math.sin(tau*u)*.98,0*u+.9*math.sin(tau*u*1+.5)*.0+.05); 
        f=lambda u,tl=tl:(lambda x,z:(x*math.cos(tl)+z*math.sin(tl),.45*math.sin(tau*u),-x*math.sin(tl)+z*math.cos(tl)))(1.46*math.cos(tau*u),1.1*math.sin(tau*u)); tube([f(k/90) for k in range(90)],.011,mat('glow',c,em=1.3),cyc=True)
        for q in(0,.5): b=[ball((0,0,0),(.075 if j==0 else .05*(1-j/11)),mat('glow',c,em=3.2*(1-j*.07),r=.5+j*.002+i*.0001) if j else mat('gloss',c,em=.7,r=.08)) for j in range(11)]; [A(lambda t,o=o,j=j,f=f,q=q,i=i:setattr(o,'location',f((t*(2 if i==1 else 1)*(-1 if i==2 else 1)+q-.011*j*(-1 if i==2 else 1))))) for j,o in enumerate(b)]
def atm(o,X,Y,t): r,a=RA(X,Y); o['add']+=(band(r,1.02,.09)*(.4+.2*np.sin(tau*(a*3-t*2))))[...,None]*fx.H('#3ac8ff'); twk(o,X,Y,t,30,8,1.05,1.5,('#c8f8ff','#d8ffb8','#ffd0f0'),(.007,.013),1.4)
@item('frame','z-sakura',light=dict(rim='#ffe0f0',rim2='#ffd8b8',key=1.35),glow=.2,n=48)
def _():
    br=mat('matte','#4a2c24',bump=1.4,bscale=10); tube(spl([P2(a,R) for a,R in((-2.5,1.04),(-3.0,1.1),(-3.6,1.05),(-4.2,1.13),(-4.75,1.07),(-5.3,1.12),(-5.8,1.05))],50),[.075-.001*i for i in range(50)],br); rg=np.random.default_rng(6)
    for a,l,d in((2.9,.34,.7),(2.3,.32,-.5),(1.75,.36,.6),(1.2,.3,-.6),(.75,.34,.5),(3.4,.26,-.4)): p=np.array(P2(a,1.08)); q=np.array(P2(a+d*.25,1.08+l*.8)); tube([p,(p+q)/2+np.array(P2(a,.04)),q],[.03,.02,.008],br)
    pk=['#ffb8d8','#ffd8ea','#ff9ac8']; 
    def blossom(R,c):
        o=[]
        for i in range(5):
            p=plate(spl([(0,0),(.34,.35),(.4,.75),(.15,1.0),(0,.88),(-.15,1.0),(-.4,.75),(-.34,.35)],28,True),.02,mat('skin',c,sss=.7,r=.6,em=.08),(0,0,0),(0,0,0),.012,bres=1); p.scale=(R,)*3; p.rotation_mode='QUATERNION'; p.rotation_quaternion=Quaternion((0,1,0),tau*i/5)@Quaternion((1,0,0),pi/2+.35); o.append(p)
        o.append(ball((0,-.03*R*5,0),(R*.13,)*3,mat('matte','#e8487a'))); o+=[ball((R*.32*math.cos(q),-.045*R*5,R*.32*math.sin(q)),R*.05,'#ffd84a') for q in np.linspace(0,tau,8,endpoint=False)]; return G(o)
    for i in range(26): a=.62+2.75*i/25+rg.uniform(-.05,.05); R=1.1+rg.uniform(-.06,.3)*(.6+.4*math.sin(a)); s=rg.uniform(.075,.13); b=blossom(s,pk[i%3]); b.location=P2(a,R,-.08-.01*(i%5)); A(lambda t,b=b,i=i:(b.rotation_euler.__setitem__(1,i+.14*sin(t+i*.17)),b.rotation_euler.__setitem__(2,.3*math.sin(i*2.1)+.12*sin(t+i*.1))))
    for i in range(18):
        p=plate(spl([(0,-.5),(.34,-.05),(.24,.45),(0,.36),(-.24,.45),(-.34,-.05)],24,True),.02,mat('skin',pk[i%3],sss=.7,em=.12),(0,0,0),(90,0,0),.01,bres=1); g=G([p]); s=rg.uniform(.075,.115); ph=i/18; x0=rg.uniform(-.9,1.5)
        A(lambda t,g=g,s=s,ph=ph,x0=x0,i=i:(lambda u:(setattr(g,'location',(x0-.7*u+.1*sin(2*u+i*.3),-.5 if i%4==0 else .6,1.55-3.1*u)),setattr(g,'rotation_euler',(tau*(u*2+i*.13),tau*u*(1 if i%2 else -1),tau*(u+i*.21))),setattr(g,'scale',(s,)*3)))((t+ph)%1))
@item('frame','z-equalizer',light=dict(rim='#ffffff',rim2='#ffffff',key=.7),glow=.45,thr=.95,n=48)
def _():
    torus((0,.02,0),1.03,.022,mat('chrome','#c8d0ff')); N=64; rg=np.random.default_rng(3); H_=[]
    for i in range(N):
        a=tau*i/N+pi/2; c=hsv(i/N,.85); hx='#%02x%02x%02x'%tuple(int(255*q**(1/2.2)) for q in c); m=mat('gloss',hx,em=.9,r=.15); b=box((0,0,.5),(.026,.03,.5),m,bev=.012); out(b,a,1.065,0); k=ball((0,0,0),(.03,.03,.012),mat('gloss','#ffffff',em=.8)); H_.append((b,k,a,rg.random(3)))
    def lv(i,t,p): x=abs(((i/N)*2)%2-1) if False else min(i,N-i)/(N/2); return .035+.36*abs(.5*sin(2*t+x*1.6)*math.cos(x*9)+.32*sin(4*t-x*2.3)+.18*sin(6*t+x*4))*(1.05-.35*x)
    def an(t):
        for i,(b,k,a,p) in enumerate(H_): h=lv(i,t,p); b.scale=(1,1,h); pk=max(lv(i,t-.012*j,p)-.018*j*.6 for j in range(6)); out(k,a,1.065+pk+.035,0)
    A(an)
@item('frame','z-blackhole',light=None,flat=1,glow=0,n=48,mask=0,post=lambda o,X,Y,t:bho(o,X,Y,t,[(0,'#000000',0),(.25,'#3a0c02',.6),(.5,'#e8500a',1.3),(.75,'#ffb84a',2.0),(1.05,'#fff8e8',3.4)]))
def _(): pass
def bho(o,X,Y,t,rm,tilt=.42,inc=.3,k=1.0):
    r,a=RA(X,Y); n,_,_=swirl(X,Y,t,10,9,3,2,4.5); m,_,_=swirl(X,Y,t,6,5,2,8,3); dop=.85+.3*np.cos(tau*a-2.6); d=(.82-(r-1.02)/.5+n*1.25+m*.7)*smooth(1.0,1.05,r)*smooth(1.52,1.3,r); o['add']+=fx.ramp(np.clip(d*dop*.85,0,1.2),rm)*k; o['add']+=(band(r,1.015,.014)*2.2)[...,None]*fx.H(rm[-1][1]); o['a']=np.maximum(o['a'],(smooth(.985,1.0,r)*smooth(1.32,1.05,r)*.85)[...,None])
    ct,st=math.cos(tilt),math.sin(tilt); u=X*ct+Y*st; v=(-X*st+Y*ct)/inc; R=np.hypot(u,v); A_=np.arctan2(v,u)/tau; f=fx.fbm((A_*8+5*(R-1)-t*3)%8,(R-1)*4+20,t*2,(8,64,2),5,4); fr=(v<0)|(r>1.0); D=(.8-(np.abs(R-1.35)/.17)**1.5+f*1.1)*smooth(1.12,1.2,R)*smooth(1.58,1.5,np.maximum(abs(X),abs(Y)))*(1.0+.5*np.sign(u)*np.minimum(1,np.abs(u))); D=np.clip(D,0,1.2)*np.where(v<0,1,smooth(1.0,1.03,r)); o['add']+=fx.ramp(D*.95,rm)*.9*k
