# Hintergründe: gebaute 3D-Landschaften
from bg3 import *
once_={}
def once(k,f):
    if k not in once_: once_[k]=f()
    return once_[k]
def lg(Y,s): return fx.ramp(Y,s)
def snowfall(o,X,Y,t,n=(260,150,40),k=1.0,wind=.12,tint='#ffffff'):   # Schnee in drei Tiefen
    for i,(m,s,sf,sp) in enumerate(((n[0],(.0035,.007),.5,(1,2)),(n[1],(.008,.014),.6,(2,3)),(n[2],(.024,.05),1.0,(3,4)))):
        x,y,u,q=fall(m,40+i,t,.15,sp,(-2.2,2.2),.07+.03*i,(1,2)); x=x+wind*(i+1)*(u-.5); o['c']=flat(o['c'],X,Y,x,y,q.uniform(*s,m),0,0,H(tint)*k*(.95,1,.8)[i],2,sf,(.75,.9,.42)[i],o=o); 
    return o
def lights(o,X,Y,t,P,cols,r=.012,k=2.2,f=2,seed=1):   # Lichterkette an Weltpunkten
    x,y,z=proj(P); q=np.random.default_rng(seed); n=len(P); tw=.55+.45*np.sin(tau*(t*q.integers(1,f+1,n)+q.random(n))); a=np.zeros_like(o['c']); rr=r/z*6; splat(a,X,Y,x,y,rr,pal(cols,np.arange(n))*(k*tw)[:,None],1.0); splat(a,X,Y,x,y,rr*.45,(tw*k)[:,None]*np.ones(3),2.0); o['c']=o['c']+a; return o
def logcabin(sc=1):
    w=mat('matte','#6a3a1e',r=.8,noise='#3a1c0e',nscale=6,bump=.4,bscale=14); d=mat('matte','#4a2412',r=.8); sn=mat('matte','#f4f8ff',r=.7,sss=.25); P=[]
    for j in range(8):
        z=.09+.16*j; P+=[cyl((0,s*.8,z),.085,2.3,w,(0,90,0),bev=.01,seg=16) for s in(-1,1)]+[cyl((s*1.05,0,z+.08),.085,1.9,w,(90,0,0),bev=.01,seg=16) for s in(-1,1)]
    for y in(-.78,.78): P.append(plate([(-1.1,1.3),(1.1,1.3),(0,2.1)],.14,w,(0,y,0)))
    for s in(-1,1): P.append(box((s*.66,0,1.78),(.86,1.12,.045),d,(0,s*36,0),.01)); P.append(blob([Bx((0,0,0),(.86,1.14,.075),.07,'#f4f8ff')],('matte',dict(r=.7,sss=.25)),res=.035,disp=lambda Q:.035*np.sin(Q[...,1]*7+s)*np.sin(Q[...,0]*5)*(Q[...,2]<0)+.02*np.sin(Q[...,1]*17+Q[...,0]*3))); P[-1].location=(s*.70,0,1.88); P[-1].rotation_euler=(0,math.radians(s*36),0)
    g=mat('glow','#ffb04a',em=5.5); P.append(box((.0,-.83,.52),(.24,.04,.5),mat('matte','#7a3a1a',r=.6,bump=.3),bev=.02)); P.append(ball((.15,-.89,.5),.03,'gold' and mat('gold','#ffd070')))
    for x in(-.66,.66): P+=[box((x,-.85,.72),(.22,.03,.22),g,bev=.0),box((x,-.9,.72),(.015,.02,.22),d,bev=0),box((x,-.9,.72),(.22,.02,.015),d,bev=0),box((x,-.93,.47),(.28,.07,.03),sn,bev=.02)]+[box((x+e*.25,-.89,.72),(.025,.03,.27),d,bev=.01) for e in(-1,1)]
    P+=[box((x,-.86,1.62),(.12,.03,.12),g,bev=0) for x in(0,)]+[box((.55,.25,2.1),(.17,.17,.5),mat('matte','#8a4a3a',r=.9,bump=.6,bscale=20),bev=.02),box((.55,.25,2.62),(.21,.21,.05),sn,bev=.03)]+[box((0,-1.02,.04),(.4,.2,.04),d,bev=.01)]
    o=G(P); o.scale=(sc,)*3; return o
FLAKE={}
@bg('a-snow',n=72,static=True,ss=56,glow=.45,thr=1.0,crf=2)
def _():
    view((0,-1.2,1.55),(0,10,2.35),50); world('#2a3a8a','#3a4aa8','#141a3a',.5); sun((-.5,.35,.6),1.7,'#a8b8ff',3)
    def g(x,y): d=np.exp(-((x-.6)**2+(y-8.5)**2)/9); return .5*nz(x,y,.22,4,3)*(1-d)+.35*smooth(12,26,y)*(2+2*nz(x,y,.12,3,9))*2+.02*nz(x,y,3,3,6)
    terrain(g,1.2,60,1.35,460,460,lambda x,y,z,n:mixf('#dfe6ff','#ffffff',smooth(-.1,.3,z)),mat('matte','@col',r=.65,sss=.2)); G0=lambda x,y:float(g(np.array([x*1.]),np.array([y*1.]))[0])
    c=logcabin(1.12); c.location=(.75,8.6,0); c.rotation_euler=(0,0,-.32); lamp((.35,6.6,.9),45,.3,'#ff9a3a'); lamp((-.6,7.0,.7),22,.3,'#ffb05a'); lamp((1.6,6.9,.7),14,.3,'#ffb05a')
    P=[pinemesh(i,.6,('#0f2f2a','#1a4a3a')) for i in(1,2,3)]; q=np.random.default_rng(7)
    for i in range(150):
        x,y=q.uniform(-22,22),q.uniform(11,34); s=q.uniform(1.8,4.2); obj(P[i%3],(x,y,G0(x,y)-.05),(0,0,q.uniform(0,360)),(s,s,s*1.05))
    for x,y,s in((-4.3,6.6,3.6),(-5.6,8,4.6),(4.9,7.4,4.0),(6.4,9.6,5.2),(-3.2,10.5,3.8),(3.6,11,4.4),(-6.8,6,4),(-1.9,12.5,3.5)): obj(P[int(s*10)%3],(x,y,G0(x,y)-.08),(0,0,s*200),(s*.95,s*.95,s))
    X_=(-1.95,7.3); obj(pinemesh(5,.3,('#0f3a24','#1f6a3a'),w=.4),(*X_,G0(*X_)-.05),(0,0,20),(1.9,1.9,2.2)); u=np.linspace(.04,.93,70); kit.CH=np.stack([X_[0]+.4*1.9*(1-u)**.85*1.0*np.cos(tau*u*6),X_[1]+.4*1.9*(1-u)**.85*np.sin(tau*u*6)-.05,G0(*X_)+2.2*(.1+.84*u)-.12*(1-u)],1); kit.CH=kit.CH[kit.CH[:,1]<X_[1]+.15]; addo('st',plate(star2(5,.16,.07),.05,mat('glow','#ffd84a',em=7),bev=.01).data,None,(X_[0],X_[1],G0(*X_)+2.2),(90,0,0)); lamp((X_[0],X_[1]-.6,1.2),9,.3,'#ffb05a')
    sn=mat('matte','#f8faff',r=.7,sss=.3); mx,my=-.95,5.7; z=G0(mx,my); [ball((mx,my,z+h),r,sn) for h,r in((.2,.27),(.55,.2),(.83,.145))]; cone((mx-.05,my-.2,.83+z),.03,.2,'#ff7a1a',(95,0,-12)); [ball((mx+e*.055-.04,my-.13,z+.88),.017,mat('gloss','#0a0a10')) for e in(-1,1)]; [ball((mx-.03,my-.2+.01*i,z+.5+.09*i),.02,mat('gloss','#0a0a10')) for i in range(2)]; cyl((mx,my,z+.96),.16,.02,mat('cloth','#1a1420')); cyl((mx,my,z+1.05),.1,.18,mat('cloth','#1a1420')); torus((mx,my,z+.69),.13,.035,mat('cloth','#e8344a'),(0,0,0)); [tube([(mx+s*.18,my,z+.6),(mx+s*.42,my-.05,z+.78)],.012,'#3a2414',smooth_=False) for s in(-1,1)]; box((mx+.1,my-.19,z+.6),(.03,.02,.12),mat('cloth','#e8344a'),(0,8,0),.01)
    for x,y in((-.35,6.3),(.05,5.2)):
        pass
    kit.EV=np.array([(0.75+(-1.2+2.4*v)*1.12*math.cos(-.32)+.96*math.sin(-.32)*0-.30*1.12*0,0,0) for v in(0,)]); haze('#26307a',.022,6)
def snowbg(X,Y,t):
    im=lg(Y,[(-.2,'#5a5ad0'),(.2,'#2a2f8a'),(1,'#0a0c34')]); r=np.hypot(X+.95,Y-.62); im+=(smooth(.125,.118,r)*.9)[...,None]*H('#fff6e0')*(.8+.9*once('mo',lambda:nz(X,Y,7,5,2)))[...,None]+(np.exp(-(r/.3)**1.2)*.4)[...,None]*H('#a8b0ff'); q=np.random.default_rng(3); splat(im,X,Y,q.uniform(-1.8,1.8,260),q.uniform(0,1,260),.003,np.ones((260,3))*(q.random(260)**3*(.6+.4*np.sin(tau*(t*2+q.random(260)))))[:,None]); return im
def snowpost(o,X,Y,t):
    lights(o,X,Y,t,kit.CH,('#ff3a4a','#ffd84a','#4aff8a','#4ab8ff','#ff6ad8'),.016,2.4); cx,cy,_=proj([(1.2,8.7,3.1)]); q=np.random.default_rng(2)
    for i in range(26): u=(i/26+t)%1; x=cx[0]+.32*u*u+.03*sin(t+i*.37)*u; y=cy[0]+.62*u; r=.02+.11*u; a=fx.dot(X,Y,x,y,r)*(1-u)**1.4*.34*min(1,u*8); o['c']=o['c']*(1-a[...,None])+H('#b8b8e8')*.62*a[...,None]; o['b']=o['b']*(1-a[...,None])
    snowfall(o,X,Y,t,k=1.05)
REG['bg:a-snow'].update(bg=snowbg,post=snowpost)
def torii(loc,s=1,rz=0):
    r=mat('vinyl','#e8341e',r=.4); k=mat('vinyl','#1a1218',r=.4); P=[cyl((x,0,1.0),.085,2.0,r,(0,-x*3,0),r2=.075) for x in(-.85,.85)]+[cyl((x,0,.08),.13,.2,k) for x in(-.87,.87)]+[box((0,0,1.55),(1.08,.05,.07),r),box((0,0,1.75),(.06,.06,.13),k),]
    for z,h,w,m in((1.93,.06,1.2,r),(2.04,.05,1.32,k)):
        n=20; v=[]
        for i in range(n+1): u=-1+2*i/n; v+=[(w*u,y,z+.12*u*u+e) for y,e in((-.1,-h),(.1,-h),(.1,h),(-.1,h))]
        P.append(bevel(addo('kb',pymesh(v,[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(n) for j in range(4)]+[(3,2,1,0),(n*4,n*4+1,n*4+2,n*4+3)]),m,smooth_=False),.015))
    g=G(P); g.location=loc; g.scale=(s,)*3; g.rotation_euler=(0,0,math.radians(rz)); return g
def petals(o,X,Y,t,n=(80,36,9),cols=('#ffc8dc','#ff9ac0','#ffe4ee'),shape=0,wind=.9,seed=60,sizes=((.01,.016),(.02,.032),(.05,.085)),k=1.0):
    for i in range(3):
        m=n[i]; q=np.random.default_rng(seed+i); u=(q.random(m)+t*q.integers(1,2+(i>0),m))%1; ph=q.random(m); x=q.uniform(-2.6,1.8,m)+wind*u+.1*np.sin(tau*(u*2+ph)); y=1.15-2.3*u+.05*np.sin(tau*(u*3+ph)); flat(o['c'],X,Y,x,y,q.uniform(*sizes[i],m),tau*(ph+t*q.choice((-1,1),m)*q.integers(1,3,m)),tau*(ph*3+t*q.integers(1,4,m)),pal(cols,q.integers(0,9,m))*k,shape,(.1,.12,.75)[i],(.95,1,.62)[i],.8,o=o)
    return o
@bg('sakura',n=80,ms=66,static=True,ss=56,glow=.3,thr=1.0)
def _():
    view((0,-.5,1.5),(0,10,2.55),50); world('#ffc8d8','#ffb0c0','#7a5a7a',.75); sun((-.6,-.35,.55),3.6,'#fff0d8',2); q=np.random.default_rng(3)
    def g(x,y): return -.55+1.3*np.exp(-((x-3.4)**2/7+(y-6.5)**2/12))+.9*np.exp(-((x+4.6)**2/3+(y-6)**2/9))+.05*nz(x,y,1.5,4,2)-.4*smooth(8,12,y)
    terrain(g,1.5,30,1.4,420,360,lambda x,y,z,n:mixf('#5a9a3a','#a8d05a',np.clip(.5+nz(x,y,1.2,4,5)*1.5,0,1))); n=26000; x=q.uniform(-6,6,n)*1.0; y=q.uniform(2.2,9,n); z=g(x,y); w=z>-.2; x,y,z=x[w],y[w],z[w]; n=len(x); C_=mixf('#4a8a2a','#c0e05a',np.clip(q.random(n)+nz(x,y,.9,3,5),0,1)); C_=np.where((q.random(n)<.12)[:,None],H('#ffb8d0'),C_); hairs(np.stack([x,y,z-.02],1),q.normal(0,.35,(n,3))+np.array((0,0,1.)),q.uniform(.1,.24,n),.006,C_,bend=(.3,0,-.3))
    addo('w',meshq([(-60,1,-.36),(60,1,-.36),(60,200,-.36),(-60,200,-.36)],[(0,1,2,3)]),mat('gloss','#6ab0d8',r=.04,coat=0,bump=.12,bscale=1.6)); a,b,T=leaftree(9,('#ff8ab4','#ffd8e6'),46000,.03,'#4a2c28',6,.6,1.22,-.22,.085,m=mat('matte','@col',r=.6,sss=.35),up=.12); a.location=(3.0,6.2,.55); a.rotation_euler=(0,0,.4); a2,b2,_=leaftree(4,('#ff9ac0','#ffe0ea'),22000,.03,'#4a2c28',5,.6,1.0,.3,.06,m=mat('matte','@col',r=.6,sss=.35)); a2.location=(-4.6,6.6,.25); a2.scale=(1.05,)*3
    torii((-1.35,9.5,-.5),1.15,10)
    def f(x,y): r=np.hypot(x-1.0,(y-60))/1.0; return -.6+17*np.exp(-(r/13.5)**1.0)*(1+.05*nz(np.arctan2(y-60,x-1)*3,r*.05,2,4,3))-1.5*np.exp(-(r/2.6)**2)
    terrain(f,34,60,.9,520,300,lambda x,y,z,n:mixf('#5a6ab0','#ffffff',smooth(7.4,8.6,z+1.3*nz(np.arctan2(y-60,x-1)*9,z*.12,2.2,3,5)))); terrain(lambda x,y:-.6+2.2*np.clip(nz(x,y,.12,5,8)+.12,0,1)*smooth(20,26,y)*(1-smooth(33,36,y)),18,37,1.3,360,160,lambda x,y,z,n:np.broadcast_to(H('#5a8a7a'),(*x.shape,3))); haze('#ffc0d0',.012,9)
REG['bg:sakura'].update(bg=lambda X,Y,t:sakbg(X,Y,t),post=lambda o,X,Y,t:petals(o,X,Y,t))
def sakbg(X,Y,t):
    im=lg(Y,[(-.2,'#ffd8d0'),(.1,'#ffb8cc'),(.5,'#d8a0e0'),(1,'#8a8af0')]); r=np.hypot(X+.55,Y-.55); im+=(smooth(.13,.12,r)*1.0)[...,None]*H('#fff8e8')+(np.exp(-(r/.5)**1.1)*.4)[...,None]*H('#fff0d0'); n=fx.fbm(X*1.1+20+t*0,Y*3.2+20,t*1,(64,64,1),5,4); return im+(smooth(.05,.45,n)*.4)[...,None]*(H('#ffffff')-im*.5)
def flower(kind,col,c2='#ffd23a',n=8):   # Blüte mit Stiel, Höhe 1
    V=[];F=[];C_=[]
    def add(v,f,c): b=len(V); V.extend(v); F.extend([[b+i for i in t] for t in f]); C_.extend(c)
    k=5; add([(.012*math.cos(tau*i/k),.012*math.sin(tau*i/k)+.03*math.sin(z*2),z) for z in(0,.5,.93) for i in range(k)],[(j*k+i,j*k+(i+1)%k,j*k+k+(i+1)%k,j*k+k+i) for j in(0,1) for i in range(k)],[H('#4a8a2a')]*(3*k))
    for a in(.6,3.4): add([(.02*math.cos(a),.02*math.sin(a),.1),(.1*math.cos(a+.25),.1*math.sin(a+.25),.34),(.2*math.cos(a),.2*math.sin(a),.5),(.1*math.cos(a-.25),.1*math.sin(a-.25),.34)],[(0,1,2,3)],[H('#5a9a3a')]*4)
    L=.19; up={'tulpe':1.15,'mohn':.45,'marg':.1,'glocke':.8}[kind]; m={'tulpe':6,'mohn':5,'marg':12,'glocke':6}[kind]; w={'tulpe':.11,'mohn':.16,'marg':.045,'glocke':.09}[kind]
    for i in range(m):
        a=tau*i/m; ca,sa=math.cos(a),math.sin(a); P=[]; cc=[]
        for s in range(5):
            e=s/4; r=L*(e if up<1 else .62*math.sin(pi*min(1,e*.78))); z=.93+(L*up*e**1.3 if up<1 else .3*e); ww=w*math.sin(pi*(.12+.8*e))**.7
            for g in(-1,0,1): P.append((r*ca-g*ww*sa,r*sa+g*ww*ca,z-(.02 if g==0 else 0))); cc.append(np.array(mixc(mixc(col,'#000000',.25),mixc(col,'#ffffff',.22),e)[:3]))
        add(P,[(s*3+g,s*3+g+1,s*3+g+4,s*3+g+3) for s in range(4) for g in(0,1)],cc)
    if kind in('marg','mohn'): add([(0,0,.985)]+[(.05*math.cos(tau*i/8),.05*math.sin(tau*i/8),.95) for i in range(8)],[(0,1+i,1+(i+1)%8,0)[:3]+(1+(i+1)%8,) for i in range(8)],[H(c2 if kind=='marg' else '#2a1420')]*9)
    return meshq(V,F,np.array(C_),mat('matte','@col',r=.55,sss=.3),name='fl')
@bg('a-petals',n=80,ms=66,static=True,ss=52,glow=.35,thr=1.0)
def _():
    view((0,-1,1.05),(0,10,1.62),50); world('#8ac8ff','#ffd8a8','#4a6a3a',.7); sun((.45,.75,.42),4.2,'#ffd08a',2); area((0,-3,4),e=260,size=5,col='#fff0e0',target=(0,6,0)); q=np.random.default_rng(5)
    def g(x,y): return .35*nz(x,y,.16,3,3)+.9*smooth(12,40,y)*(1+1.4*nz(x,y,.06,3,8))*2
    terrain(g,.8,80,1.3,360,360,lambda x,y,z,n:mixf('#4a8a2a','#b8d84a',np.clip(.45+nz(x,y,.4,4,5)*1.4+.2*smooth(10,40,y),0,1))); n=34000; y=.9+13*q.random(n)**1.5; x=q.uniform(-1.3,1.3,n)*y; hairs(np.stack([x,y,g(x,y)-.02],1),q.normal(0,.3,(n,3))+np.array((0,0,1.)),q.uniform(.12,.3,n)*(1+.02*y),.0045*(1+.06*y),mixf('#3a7a1a','#c8e85a',q.random(n)),bend=(.3,0,-.25))
    K=[flower('mohn','#ff2a2a'),flower('mohn','#ff5a1a'),flower('tulpe','#ff3a9a'),flower('tulpe','#ffc81a'),flower('tulpe','#b04aff'),flower('marg','#ffffff'),flower('marg','#ffb0e0'),flower('glocke','#4a6aff'),flower('glocke','#8a4aff')]; m=3000; y=1.0+24*q.random(m)**1.7; x=q.uniform(-1.25,1.25,m)*y; z=g(x,y); p=nz(x,y,.35,3,20)*4+q.normal(0,.7,m)
    for i in range(m):
        s=q.uniform(.3,.52)*(1+.015*y[i]); k=int(np.clip(p[i]*1.6+4.5,0,8.9)); obj(K[k],(x[i],y[i],z[i]-.02),(q.normal(-6,9),q.normal(4,9),q.uniform(0,360)),s)
    a,b,_=leaftree(12,('#3a7a2a','#a8d04a'),24000,.036,'#4a3020',5,.6,1.35,.1,.07); a.location=(-6.4,15,.7); a.scale=(1.5,)*3; a,b,_=leaftree(13,('#4a8a2a','#c0d85a'),16000,.036,'#4a3020',5,.6,1.2,-.1,.06); a.location=(8.8,21,1.6); a.scale=(1.6,)*3; haze('#ffe0b0',.018,7)
REG['bg:a-petals'].update(bg=lambda X,Y,t:petbg(X,Y,t),post=lambda o,X,Y,t:petpost(o,X,Y,t))
def petbg(X,Y,t):
    im=lg(Y,[(-.2,'#ffe8b8'),(.12,'#ffd0a0'),(.5,'#8ac0f8'),(1,'#3a7ae8')]); r=np.hypot(X-.62,Y-.42); im+=(smooth(.1,.09,r)*2)[...,None]*H('#fff8d8')+(np.exp(-(r/.42)**1.1)*.7)[...,None]*H('#ffdf9a'); n=fx.fbm(X*.9+20,Y*2.6+20,t*1,(64,64,1),5,7); return im+(smooth(.02,.4,n)*.55)[...,None]*(H('#fff4ea')-im*.6)
def petpost(o,X,Y,t):
    s=shafts(X,Y,t,.62,.42,5,12,1.4)*.13; o['add']=o['add']+s[...,None]*H('#ffd890'); petals(o,X,Y,t,(60,30,8),('#ff5a7a','#ffd24a','#ff9ad8','#b878ff','#ffffff','#ff7a3a'),0,1.1,70); q=np.random.default_rng(3)
    for i in range(3):   # Schmetterlinge
        u=(q.random()+t)%1; x=-1.9+3.8*u; y=-.25+.32*i-.2*(i==2)+.12*sin(2*t+i*.3); f=abs(math.cos(tau*(t*14+i*.3)))*.9+.1; c=H(('#ff9a1a','#4ab8ff','#ff5ad0')[i]); s=.034-.005*i
        for e in(-1,1): flat(o['c'],X,Y,np.array([x+e*s*.8*f,x+e*s*.6*f]),np.array([y+s*.5,y-s*.45]),np.array([s,s*.7]),np.array([-e*.75,-e*2.3]),0,np.stack([c,c*.8]),0,.05,1,.9*f,o=o)
        flat(o['c'],X,Y,np.array([x]),np.array([y]),s*.75,.1,0,H('#1a0f14'),2,.05,1,.13,o=o)
@bg('a-forest',n=80,ms=66,static=True,ss=64,glow=.5,thr=.9,crf=1)
def _():
    view((0,-1.5,1.25),(0,10,2.0),52); world('#3ac8c0','#1a6a7a','#0a1a2a',.42); sun((.15,.75,.75),4.5,'#c8ffd8',3); area((-2,-3,5),e=160,size=5,col='#8affd8',target=(0,6,0)); q=np.random.default_rng(6)
    def g(x,y): pth=x-.9*np.sin(y*.32); return .55*nz(x,y,.3,4,3)+.35*smooth(.5,1.8,np.abs(pth))-.12+.05*nz(x,y,2,4,8)
    def gc(x,y,z,n): pth=np.abs(x-.9*np.sin(y*.32)); return mixf(mixf('#1c5a2a','#5aa03a',np.clip(.5+1.5*nz(x,y,1.1,4,5),0,1)),'#6a4a34',smooth(.62,.38,pth+.3*nz(x,y,2,3,7)))
    terrain(g,.35,45,1.9,460,460,gc); n=30000; y=.9+11*q.random(n)**1.4; x=q.uniform(-1.35,1.35,n)*(y+.6); w=np.abs(x-.9*np.sin(y*.32))>.62; x,y=x[w],y[w]; n=len(x); hairs(np.stack([x,y,g(x,y)-.02],1),q.normal(0,.45,(n,3))+np.array((0,0,1.)),q.uniform(.08,.26,n),.006,mixf('#1a5a2a','#7ad05a',q.random(n)),bend=(.2,0,-.5)); bk=mat('matte','#3a2a24',r=.9,noise='#2a4a2a',nscale=2.2,bump=1.0,bscale=5)
    def tree(x,y,r,h,sd):
        rg=np.random.default_rng(sd); z=float(g(np.array([x]),np.array([y]))[0]); N=52; M_=40; ln=rg.normal(0,.05); V=[]
        for j in range(M_):
            u=(j/(M_-1))**1.6; zz=-.25+h*u; R=r*(.62+1.25*math.exp(-u*h*1.5)); cx=x+ln*h*u+.16*r*math.sin(zz*1.3+sd); cy=y+.1*r*math.cos(zz*1.1+sd)
            for i in range(N): a=tau*i/N; rt=1+.42*math.exp(-u*h*1.7)*math.cos(a*5+sd+zz*.9)+.13*math.cos(a*9+zz*1.4+sd)+.05*math.sin(a*17+zz*2); V.append((cx+R*rt*math.cos(a),cy+R*rt*math.sin(a),z+zz))
        i=np.arange(N); addo('tr',meshq(V,np.concatenate([np.stack([j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i],1) for j in range(M_-1)])),bk)
        for k in range(4): a=rg.uniform(0,tau); zz=rg.uniform(.45,.8)*h; L=rg.uniform(1.2,2.4); tube(spl([(x+ln*zz,y,z+zz),(x+ln*zz+L*.5*math.cos(a),y+L*.3*math.sin(a),z+zz+L*.3),(x+L*math.cos(a),y+L*.5*math.sin(a),z+zz+L*.75)],9),np.linspace(r*.34,r*.08,9),bk)
        return z
    for x,y,r,h,s in((-3.0,4.6,.52,9,1),(3.3,5.2,.6,9,2),(-1.9,9.5,.42,10,3),(2.6,10.2,.4,10,4),(-5.4,8.2,.6,11,5),(5.8,9,.6,11,6),(-3.6,14,.5,12,7),(.9,15.5,.42,12,8),(5,15,.5,12,9),(-7.8,13,.6,12,10),(-1.0,20,.5,13,11),(3.4,21,.5,13,12),(-5.4,20,.6,13,13),(8.6,16,.6,13,14)): tree(x,y,r,h,s)
    lf=mat('matte','@col',r=.6,sss=.3)
    for i in range(30):
        x,y=q.uniform(-10,10),q.uniform(5,18); z=1.25+y*q.uniform(.4,.62); n=2600; P=q.normal(0,1,(n,3))*np.array((1.7,1.3,.55))+np.array((x,y,z)); s=.09; A_=q.normal(0,1,(n,3)); A_/=np.linalg.norm(A_,axis=1)[:,None]; B_=np.cross(A_,q.normal(0,1,(n,3))); B_/=np.linalg.norm(B_,axis=1)[:,None]; obj(meshq(np.stack([P-A_*s,P-B_*s*.5,P+A_*s,P+B_*s*.5],1).reshape(-1,3),np.arange(4*n).reshape(-1,4),np.repeat(mixf('#1a6a3a','#8ae05a',q.random(n)),4,0),lf))
    kit.GL=[]
    def pilz(x,y,s,c,c2):
        z=float(g(np.array([x]),np.array([y]))[0]); lathe([(.0,0),(.12,0),(.085,.2),(.075,.55),(.1,.75)],mat('glow',mixc(c,'#ffffff',.55),em=.55),(x,y,z-.03),(q.normal(0,6),q.normal(0,6),0),24,s); m=mat('glow',c,em=1.5,r=.3,coat=.6); lathe([(.02,.62),(.3,.64),(.42,.66),(.445,.7),(.4,.8),(.28,.92),(.12,.99),(0,1.0)],m,(x,y,z-.03),(0,0,0),32,s); lathe([(0,.655),(.41,.665)],mat('glow',c2,em=3.2),(x,y,z-.04),(0,0,0),32,s)
        for k in range(9): a=q.uniform(0,tau); e=q.uniform(.2,.85); r=.42*math.sin(e*pi/2); ball((x+s*r*math.cos(a),y+s*r*math.sin(a),z-.03+s*(.66+.33*math.cos(e*pi/2))),(s*.045,s*.045,s*.02),mat('glow',mixc(c2,'#ffffff',.6),em=2.5),seg=12)
        lamp((x,y-.1,z+s*.45),9*s*s,.1,c2); kit.GL.append((x,y,z+s*.7,s,c2))
    for a in((-1.55,3.4,.9,'#2ab8ff','#6affff'),(-1.95,3.9,.55,'#2ab8ff','#6affff'),(-1.15,3.1,.36,'#2ab8ff','#6affff'),(1.75,3.9,1.15,'#c83aff','#ff8aff'),(2.25,3.5,.6,'#c83aff','#ff8aff'),(1.3,3.5,.4,'#ff4aa8','#ffa0d8'),(-1.4,7.2,.8,'#3affa0','#a8ffd0'),(1.75,7.6,.7,'#2ab8ff','#6affff'),(2.2,8.2,1.0,'#2ab8ff','#6affff'),(-2.6,6.3,.6,'#c83aff','#ff8aff'),(.9,12,.8,'#c83aff','#ff8aff'),(-1.2,12.4,.9,'#3affa0','#a8ffd0')): pilz(*a)
    haze('#1f8a8c',.034,3.5)
REG['bg:a-forest'].update(bg=lambda X,Y,t:lg(Y,[(-.3,'#48d0bc'),(.3,'#1f8a8c'),(1,'#0f3a50')]),post=lambda o,X,Y,t:forpost(o,X,Y,t))
def forpost(o,X,Y,t):
    o['add']=o['add']+(shafts(X,Y,t,.35,1.5,3,16,2.6)*.42*smooth(-1,.6,Y))[...,None]*H('#a8ffd8'); a=np.zeros_like(o['c'])
    for i,(x,y,z,s,c) in enumerate(kit.GL): px,py,d=proj([(x,y,z)]); splat(a,X,Y,px,py,.75*s/d,H(c)*.3*(1+.35*sin(2*t+i*.37)))
    q=np.random.default_rng(8); n=80; u=(q.random(n)+t*q.integers(1,2,n))%1; ph=q.random(n); x=q.uniform(-1.8,1.8,n)+.12*np.sin(tau*(t+ph)); y=-1+1.7*u+.05*np.sin(tau*(2*t+ph)); f=np.sin(pi*u)*(.5+.5*np.sin(tau*(t*q.integers(1,4,n)+ph))); splat(a,X,Y,x,y,q.uniform(.004,.011,n),pal(('#d8ff8a','#8affe0','#ffb8ff'),q.integers(0,9,n))*(f*2.4)[:,None],1.0); o['add']=o['add']+a
@bg('a-fireflies',n=84,ms=66,static=True,ss=52,glow=.35,thr=.9,crf=1)
def _():
    view((0,-1,.75),(0,10,1.75),50); world('#6a6af0','#d87ac0','#2a2050',.95); sun((.45,.8,.42),4.5,'#ffc0d0',3); area((0,-4,4),e=420,size=5,col='#7a9aff',target=(0,6,0)); q=np.random.default_rng(2)
    def g(x,y): return .22*nz(x,y,.3,4,3)-.75*smooth(5.4,7.5,y)*(1-smooth(17,22,y))+.6*smooth(22,40,y)
    terrain(g,.7,60,1.3,360,360,lambda x,y,z,n:mixf('#16341e','#3a5a2a',np.clip(.5+nz(x,y,1,4,5),0,1))); addo('w',meshq([(-60,3,-.33),(60,3,-.33),(60,80,-.33),(-60,80,-.33)],[(0,1,2,3)]),mat('gloss','#1a1a4a',r=.03,coat=0,bump=.1,bscale=1.3)); n=42000; y=.8+6.0*q.random(n)**1.25; x=q.uniform(-1.3,1.3,n)*(y+.4); w=g(x,y)>-.36; x,y=x[w],y[w]; n=len(x); hairs(np.stack([x,y,g(x,y)-.02],1),q.normal(0,.22,(n,3))+np.array((.05,0,1.)),q.uniform(.25,.75,n)*(.7+.5*smooth(.2,1.2,np.abs(x)/y)),.0052,mixf('#1f6a34','#a8c85a',q.random(n)**1.2),K=5,bend=q.normal(0,.35,(n,3))*np.array((1,.6,.2))+np.array((.18,0,-.22)))
    for i in range(120):   # Rohrkolben und Pusteblumen
        y=q.uniform(1.6,5.6); x=q.uniform(-1.25,1.25)*y; h=q.uniform(.7,1.15); z=float(g(np.array([x]),np.array([y]))[0]); l=q.normal(.05,.1)
        if abs(x)<.45*y*.6: continue
        tube([(x,y,z),(x+l*.4,y,z+h*.6),(x+l,y,z+h)],.006,mat('matte','#4a6a2a'));
        if i%3: cyl((x+l*.94,y,z+h*.93),.022,.17,mat('matte','#6a3a1e',r=.9),(0,l*30,0),bev=.01,seg=12)
        else: ball((x+l,y,z+h),.06,mat('glow','#ffe0f0',em=.35,alpha=.5),seg=16)
    P=[pinemesh(i,0,('#141a30','#24304a')) for i in(1,2)]
    for i in range(130): x,y=q.uniform(-34,34),q.uniform(23,36); s=q.uniform(1.6,4); obj(P[i%2],(x,y,.0),(0,0,q.uniform(0,360)),(s,s,s))
    a,b,_=leaftree(5,('#1a3a2a','#3a5a3a'),26000,.034,'#241a1a',6,.62,1.3,.2,.08); a.location=(-3.9,5.6,-.1); a.scale=(1.05,)*3; haze('#b86ab0',.02,8)
REG['bg:a-fireflies'].update(bg=lambda X,Y,t:ffbg(X,Y,t),post=lambda o,X,Y,t:ffpost(o,X,Y,t))
def ffbg(X,Y,t):
    im=lg(Y,[(-.25,'#ff9a8a'),(0,'#d86ab0'),(.35,'#5a3ab0'),(1,'#12104a')]); q=np.random.default_rng(3); n=300; splat(im,X,Y,q.uniform(-1.8,1.8,n),q.uniform(.05,1,n),.0034,np.ones((n,3))*(q.random(n)**3*(1+.0*n)*(.6+.4*np.sin(tau*(t*2+q.random(n)))))[:,None]*1.4); r=np.hypot(X-.72,Y-.58); im+=(smooth(.16,.153,r)*.8*(.95+.9*once('mo2',lambda:nz(X,Y,7,5,4))))[...,None]*H('#fff0d8')+(np.exp(-(r/.38)**1.2)*.45)[...,None]*H('#ffc0d8'); return im
def ffpost(o,X,Y,t):
    q=np.random.default_rng(12); a=np.zeros_like(o['c']); n=64; ph=q.random((6,n)); x0=q.uniform(-1.75,1.75,n); y0=q.uniform(-.85,.3,n); D=q.uniform(.4,1.6,n)
    for tr in range(7):
        tt=t-tr*.006; x=x0+.16*np.sin(tau*(tt+ph[0]))+.06*np.sin(tau*(3*tt+ph[1])); y=y0+.1*np.sin(tau*(tt*2+ph[2]))+.05*np.sin(tau*(3*tt+ph[3])); f=np.clip(np.sin(tau*(tt*q.integers(1,2)+ph[4]))*1.3+.35,0,1)*(1-tr/7)**2; splat(a,X,Y,x,y,.0085*D*(1-.07*tr),pal(('#e8ff5a','#ffe04a','#b8ff6a'),np.arange(n))*(f*1.9)[:,None],1.0)
        if tr==0: splat(a,X,Y,x,y,.075*D,pal(('#c8ff4a','#ffd04a','#a8ff6a'),np.arange(n))*(f*.17)[:,None]); splat(a,X,Y,x,y,.004*D,np.ones((n,3))*(f*3)[:,None])
    o['add']=o['add']+a; m=np.exp(-((Y+.12)/.07)**2)*(.5+.6*fx.fbm(X*1.4+20,Y*5+20,t*1,(64,64,1),4,6))*.35; ovl(o,H('#e8a0d0')*.75,np.clip(m,0,.6))
