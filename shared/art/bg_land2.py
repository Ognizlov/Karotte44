# Hintergründe: Vulkan, Lava, Pixelwelt, Hexennacht, Himmelslaternen
from bg3 import *
from bg_land import lg, once, lights
from bg_himmel import milky
from fx import bolt, draw_line, gf
def smoke(X,Y,t,cx,y0,w0,w1,seed,sp=2,h=1.4,bend=0,sc=1.0):   # aufsteigende Rauchsäule: Dichte und Relief
    u=np.clip((Y-y0)/h,0,1.5); c=cx+bend*u**1.6; w=w0+(w1-w0)*u**.8; s=(X-c)/w; n=fx.fbm(s*1.3*sc+20,(u*3.2*sc)-t*sp*0+20-t*sp,t*2,(64,64,2),6,seed) if 0 else fx.fbm(s*1.3*sc+20,u*3.2*sc+60-t*sp,t*2+0*u,(64,sp if sp>1 else 1,2),6,seed); d=np.clip(1.05-np.abs(s)+n*1.5,0,1)*smooth(-.02,.05,Y-y0); return d,n,u
@bg('a-volcano',n=72,static=True,ss=52,glow=.4,thr=.95,crf=2,cam=(0,0))
def _():
    view((0,-1.5,1.5),(0,10,3.65),54); world('#3a1a4a','#6a2a3a','#0c0610',.55); sun((-.7,-.35,.5),1.3,'#8a8aff',3); q=np.random.default_rng(3)
    def cn(x,y): r=np.hypot(x,(y-26)); a=np.arctan2(y-26,x); rl=nz(np.cos(a)*3.2,np.sin(a)*3.2,1,5,4,True)*.9; h=11.2*np.exp(-np.maximum(r-1.5,0)/6.0)*(1-.10*rl)-1.6*np.exp(-(r/1.35)**4)+.25*nz(x,y,.6,5,7); return h-1.1,a,r
    def h(x,y): return np.maximum(cn(x,y)[0],-.9+.5*nz(x,y,.4,4,2)+1.6*smooth(3.5,7.5,np.abs(x))*np.exp(-((y-7)/5)**2)*(1+nz(x,y,.7,5,3)))
    def lv(x,y):
        z,a,r=cn(x,y); o=0*x
        for a0,w,ln,s in((-1.62,.05,1,1),(-1.25,.028,.8,2),(-2.05,.034,.85,3),(-.75,.022,.5,4),(-2.5,.024,.55,5)): b=a0+.13*np.sin(r*.55+s)+.05*np.sin(r*1.7+s*2); d=np.abs(np.angle(np.exp(1j*(a-b))))*r; o=np.maximum(o,np.exp(-(d/(w*(5+r*.55)))**2)*smooth(17*ln,10*ln,r)*smooth(1.0,1.6,r))
        return o
    kit.LV=lv; terrain(h,1.1,60,1.3,760,640,lambda x,y,z,n:mixf(mixf('#1c1418','#4a343a',np.clip(.5+1.4*nz(x,y,1.1,5,5),0,1)),'#080506',np.clip(lv(x,y)*1.4,0,1)),mat('matte','@col',r=.85))
    y=np.linspace(9,30,240); X_,Y_=np.meshgrid(np.linspace(-9,9,300),y); w=lv(X_,Y_); k=w>.42; i=np.arange(X_.size).reshape(X_.shape); a=i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]; ok=(k[:-1,:-1]&k[1:,1:])&(np.hypot(X_,Y_-26)[:-1,:-1]>1.0); F=np.stack([q_[ok] for q_ in a],1); me=meshq(np.stack([X_,Y_,h(X_,Y_)+.06],-1).reshape(-1,3),F,mixf('#ff3a08','#ffd04a',smooth(.55,1,w).ravel()),mat('glow','@col',em=3.2)); obj(me)
    for x,z in((0,10.2),): lamp((x,26-.5,z+1.6),5200,.8,'#ff6a1a')
    for i in range(9): yy=9+i*1.7; lamp((.25*math.sin(i),yy,float(h(np.array([0.]),np.array([yy]))[0])+.9),110,.4,'#ff5a14')
    addo('w',meshq([(-40,2,-.55),(40,2,-.55),(40,24,-.55),(-40,24,-.55)],[(0,1,2,3)]),mat('gloss','#1a0a10',r=.04,coat=0,bump=.13,bscale=1.2)); dead=mat('matte','#0a0608')
    def ast(p,d,L_,r,k):
        e=p+d*L_; tube([tuple(p),tuple((p+e)/2+q.normal(0,.05*L_,3)),tuple(e)],[r,r*.85,r*.65],dead)
        if k: [ast(e,(lambda v:v/np.linalg.norm(v))(d+q.normal(0,.55,3)),L_*q.uniform(.6,.8),r*.62,k-1) for _ in range(2+(k>2))]
    for x,y,s in((-2.9,3.6,.62),(3.3,4.2,.75),(4.1,6.5,.7)): ast(np.array((x,y,float(h(np.array([x]),np.array([y]))[0])-.1)),np.array((.1*np.sign(-x),0,1.)),s,.06*s*1.4,5)
    haze('#4a1a30',.012,8); kit.TOP=proj([(0,26,10.0)])
REG['bg:a-volcano'].update(bg=lambda X,Y,t:volbg(X,Y,t),post=lambda o,X,Y,t:volpost(o,X,Y,t))
def volbg(X,Y,t):
    im=lg(Y,[(-.3,'#a83a2a'),(.05,'#5a1a4a'),(.6,'#1a0c34'),(1,'#08061a')]); q=np.random.default_rng(1); splat(im,X,Y,q.uniform(-1.8,1.8,260),q.uniform(0,1,260),.003,np.ones((260,3))*(q.random(260)**3)[:,None]); x0,y0=kit.TOP[0][0],kit.TOP[1][0]; d,n,u=smoke(X,Y,t,x0,y0-.04,.09,.62,4,3,.95,.42); lit=np.exp(-u*3.0)*2.2; c=H('#241420')*(1.0+1.8*np.clip(n+.2,0,1))[...,None]+(np.clip(.55-n*1.4,0,1.4)*lit)[...,None]*H('#ff5a1a'); a=smooth(.05,.6,d)*.96; f=pulse(t,.36,.03)+.7*pulse(t,.42,.02)+pulse(t,.8,.03); c=c+(np.clip(.6-n*1.6,0,1.2)*np.exp(-((X-x0-.2)**2+(Y-y0-.45)**2)/.06)*f*1.5)[...,None]*H('#b8a0ff'); im=im*(1-a[...,None])+c*a[...,None]
    if f>.05:
        rg=np.random.default_rng(5 if t<.6 else 9); P=bolt((x0+.05,y0+.12),(x0+(.5 if t<.6 else -.32),y0+.62),rg,.2,6); im+=(draw_line(X,Y,P,.0045)*4+draw_line(X,Y,P,.03,1.2)*.5)[...,None]*H('#d0c0ff')*f
    return im
def volpost(o,X,Y,t):
    x0,y0=kit.TOP[0][0],kit.TOP[1][0]; a=np.zeros_like(o['c']); q=np.random.default_rng(7); n=360; vx=q.normal(0,.2,n); vy=q.uniform(.35,.95,n); ph=q.random(n); L=q.uniform(.4,.75,n); m=q.integers(1,3,n)
    for tr in range(6):
        u=((ph+t*m)%1)-tr*.012; w=(u>0)&(u<1); T=u*1.5; x=x0+vx*T*1.3; y=y0-.03+vy*T*1.15-.85*T*T; c=np.clip(1.25-u*1.25,0,1)*(1-tr/6)**1.5*w*(y>y0-.55*np.abs(x-x0)*2.0-.04); splat(a,X,Y,x,y,q.uniform(.003,.0085,n) if tr==0 else .004,fx.ramp(np.clip(1-u,0,1),[(0,'#7a0a00'),(.4,'#ff3a00'),(.8,'#ffa02a'),(1,'#ffe8a0')])*(c*2.6)[:,None],1.0)
    fl=1+.18*sin(3*t)+.1*sin(5*t+.3); a+=(np.exp(-(((X-x0)/.06)**2+((Y-y0-.04)/.13)**2))*2.6*fl)[...,None]*H('#ff9a3a')+(np.exp(-(np.hypot(X-x0,Y-y0-.05)/.35)**1.2)*.55*fl)[...,None]*H('#ff4a14'); a+=fx.parts(X,Y,t,60,5,(.25,1),(.003,.007),('#ffb04a','#ff6a1a'),.08,((-1.8,1.8),(-1.1,1.1)),1.6,1.0,2); o['add']=o['add']+a
@nb.njit(parallel=True,fastmath=True,cache=True)
def crust(x,y,t,pm,gr,fr,sp):   # Lavakruste: Voronoi-Platten, driftend, periodisch in y
    n=x.size; o=np.empty((n,4)); PY=8
    for i in nb.prange(n):
        a,b=x[i]*fr,y[i]*fr-t*sp; w=n3(a*.6+30,b*.5+40,.5,64,PY//2,64,pm,gr)*.55; a+=w; b+=n3(a*.7+50,b*.5+20,1.5,64,PY//2,64,pm,gr)*.4; ia,ib=int(math.floor(a)),int(math.floor(b)); d1=d2=9.; cid=0.; nx=ny=0.
        for p in range(-1,2):
            for q in range(-1,2):
                h=pm[(pm[(ia+p)&255]+((ib+q)%PY))&255]; jx=.5+.42*gr[h,0]; jy=.5+.42*gr[h,1]; dx=ia+p+jx-a; dy=ib+q+jy-b; d=math.sqrt(dx*dx+dy*dy)
                if d<d1: d2=d1; d1=d; cid=gr[h,2]; nx=dx; ny=dy
                elif d<d2: d2=d
        o[i,0]=d2-d1; o[i,1]=cid; o[i,2]=nx; o[i,3]=ny
    return o
def lavaplane(X,Y,t,ch,pitch,f,fr=.55,sp=4,xc=0,flow=1):   # Lavafläche in Perspektive: Farbe und Abstand
    dx,dy,dz=rays(X,Y,f,pitch); w=dz<-.01; s=np.where(w,ch/np.maximum(-dz,.01),0); x,y=dx*s+xc,dy*s; pm,gr=fx.tab(3); r=crust(x.ravel(),y.ravel(),-t*flow,pm,gr,fr,sp).reshape(*X.shape,4); e=r[...,0]; n=fx.fbm(x*fr*2.4+30,(y*fr+t*sp)*2+0,0*x+.5,(64,16,64),5,6); hot=fx.fbm(x*fr*.45+20,(y*fr+t*sp)*.5,t*2,(64,4,2),3,9); th=.10+.30*np.clip(hot+.12,0,1)
    g=np.exp(-np.maximum(e-.02,0)/(th*.55))*(1+.0*n); cr=smooth(th*.4,th*1.6+.12,e+n*.16); rock=(H('#1a0d0c')*(1.0+1.6*np.clip(n+.25+(-r[...,2]*.5+r[...,3]*.35),0,1.3))[...,None]+H('#ff4a10')*(.035+.10*np.clip(.3-n,0,1))[...,None]); lava=fx.ramp(np.clip(g*.9+.42*n+.22,0,1.1),[(0,'#a81400',1.0),(.35,'#ff3a00',1.5),(.7,'#ff9a14',1.9),(1.05,'#ffe88a',2.3)]); return lava*(1-cr[...,None])+rock*cr[...,None],s,w
@bg('lava',n=72,static=True,ss=48,glow=0,crf=2)
def _():
    view((0,0,2.1),(0,10,1.35),54); world('#ff7a3a','#5a1a14','#ff4a10',.75); q=np.random.default_rng(3); bk=mat('matte','#4a3438',r=.8,noise='#7a5650',nscale=1.2,bump=.7,bscale=3)
    def side(sg):
        def h(y,z): return 4.2+.5*np.sin(y*.35+sg)+.045*y*0+1.3*(1-nz(y*.55,z*.32+sg*9,1,6,4+sg,True))+.5*nz(y,z*.6,1.6,4,8)-.22*(4-z)*.6-1.4*smooth(15,24,y)
        y=1.0*(34/1.0)**np.linspace(0,1,420); z=np.linspace(-.4,9.5,320); Y_,Z_=np.meshgrid(y,z,indexing='ij'); XX=sg*np.maximum(h(Y_,Z_),1.0); return obj(meshq(np.stack([XX,Y_,Z_],-1).reshape(-1,3),gridf(320,420)[:,::1 if sg>0 else -1],None,bk))
    side(1); side(-1); a=np.linspace(0,tau,80); 
    Y_,Z_=np.meshgrid(np.linspace(-14,14,320),np.linspace(-.4,12,240),indexing='ij'); D=31-1.6*nz(Y_,Z_*.5,.5,6,12,True)-1.2*np.exp(-(Z_/2)**2); obj(meshq(np.stack([Y_,D+2.2*np.exp(-((Y_)/2.3)**4),Z_],-1).reshape(-1,3),gridf(240,320),None,bk))
    for x,y,s in((-2.3,6.4,.6),(2.5,8.5,.75),(-1.3,12.5,.7),(1.6,15,.9),(-2.7,18,1.1)): blob([E((0,0,0),(s*1.1,s*.9,s*.7),'#2a1a1a')],('matte',dict(r=.85,bump=.6)),res=.06*s+.02,disp=lambda P:.32*s*fx.fbm(P[...,0]*2.2/s+40,P[...,1]*2.2/s+40,P[...,2]*2.2/s+40,(64,64,64),4,int(s*9)),loc=(x,y,-.05))
    for i in range(12): y=2+i*2.4; o=area((0,y,.05),e=190+22*y,size=3.5,sy=2.2,col='#ff5a14',target=(0,y,9))
    lamp((0,27,4),5200,1.2,'#ff7a1a'); lamp((0,27,1),1500,1.2,'#ff9a2a'); haze('#7a1a08',.016,6)
REG['bg:lava'].update(bg=lambda X,Y,t:lavabg(X,Y,t),post=lambda o,X,Y,t:lavapost(o,X,Y,t))
def lavabg(X,Y,t):
    im=lg(Y,[(0,'#ff8a2a'),(.4,'#e84a1a'),(1,'#5a1428')])*1.1; n=fx.fbm(X*1.2+20,Y*2+30-t*0,t*1,(64,64,1),5,3); im=im*(1+n[...,None]*.8); f=1/math.tan(math.radians(27)); p=-math.atan((2.1-1.35)/10); c,s,w=lavaplane(X,Y,t,2.1,p,f,.85,8); fog=1-np.exp(-np.maximum(s-6,0)*.03); c=c*(1-fog[...,None])+H('#ff5a1a')*.9*fog[...,None]; return np.where((w&(s<31))[...,None],c,im)
def lavapost(o,X,Y,t):
    P=proj([(0,30.5,7.4),(0,30.5,0),(1.9,30.5,7),(2.6,30.5,0)]); x0,yt,yb=0,P[1][0],P[1][1]; wt,wb=P[0][2],P[0][3]; v=np.clip((yt-Y)/(yt-yb),0,1.2); w=wt+(wb-wt)*v; s=X/w; n=fx.fbm(s*2.6+20,v*2.2*0+(v**.8)*3-t*6+30*0,t*1,(64,6,1),5,5); m=smooth(1.02,.86,np.abs(s)+n*.18)*smooth(-.01,.04,yt-Y)*smooth(1.03,.98,v); c=fx.ramp(np.clip(.62+n*1.0-.25*np.abs(s),0,1.1),[(0,'#a81400'),(.35,'#ff3a00',1.5),(.7,'#ffa01a',2.1),(1.05,'#fff0a0',2.8)]); o['c']=o['c']*(1-m[...,None])+c*m[...,None]; o['a']=np.maximum(o['a'],m[...,None]); im=o['c']+o['b']*(1-o['a']); g=np.exp(-((X/.42)**2+((Y-yb-.02)/.12)**2)); im+=(g*(.8+.1*sin(3*t)))[...,None]*H('#ff8a2a'); r=np.random.default_rng(3)
    for i in range(7):   # platzende Blasen
        x,y=r.uniform(-.75,.75),r.uniform(-.9,-.35); u=((t+r.random())%1)/.22; s_=.05*(1+(-y-.3)*1.6)
        if u<1: d=np.hypot((X-x),(Y-y)*1.7); R=s_*min(1,u*1.6); k=smooth(R,R*.93,d)*(1-smooth(.62,.7,u)); im=im*(1-k[...,None])+(H('#ff6a10')*1.2+H('#ffe08a')*(1.8*np.exp(-(((X-x+R*.35)/(R*.4))**2+((Y-y-R*.3)/(R*.3))**2)))[...,None])*k[...,None]; q=np.random.default_rng(i); a=q.uniform(.2,2.9,16); uu=max(0,u-.62)/.38; splat(im,X,Y,x+np.cos(a)*uu*s_*3,y+s_*.5+np.sin(a)*uu*s_*4-uu*uu*s_*4.5,.006,H('#ffb03a')*3*(uu>0)*(1-uu),1.0)
    im+=fx.parts(X,Y,t,90,4,(.15,1),(.003,.009),('#ffd06a','#ff8a2a','#ff5a1a'),.1,((-1.8,1.8),(-1.1,1.15)),1.8,1.0,3); h=np.stack([fx.gf(im[...,i],0) for i in range(3)],-1) if 0 else im; o['c']=glow(h,1.05,.33); o['a']=np.ones_like(o['a']); o['add']=0
@bg('pixel',n=60,ms=70,static=True,ss=40,glow=.2,thr=1.1,samples=12)
def _():
    view((0,-14.5,5.4),(0,2.5,3.35),38); world('#8ad0ff','#dff0ff','#7ab86a',.85); sun((-.55,-.5,.75),3.4,'#fff0d0',1.5); q=np.random.default_rng(3); n=.5; ix=np.arange(-34,35); iy=np.arange(-20,44); h=lambda i,j:(lambda x,y:np.floor((1.6*nz(x,y,.11,3,3)+3.4*smooth(8,20,y)*(1+1.3*nz(x,y,.09,3,6))+.6*smooth(4,9,np.abs(x))*(1+nz(x,y,.2,2,4)))/n)*n)(i*n,j*n); I,J=np.meshgrid(ix,iy,indexing='ij'); Z=h(I,J); rv=np.abs(I*n-1.6*np.sin(J*n*.33)+.4)<1.15; rv&=(J*n<14); Z=np.where(rv,-.75,np.maximum(Z,0)); V=[];C_=[]
    def cube(x,y,z,s,c): V.append((x,y,z,s)); C_.append(H(c)*q.uniform(.92,1.08))
    for a in range(len(ix)):
        for b in range(len(iy)):
            z=Z[a,b]; x,y=ix[a]*n,iy[b]*n; top='#e8d08a' if rv[a,b] else ('#ffffff' if z>4.4 else '#9aa0a8' if z>3.6 else ('#6ac83a','#5ab832','#78d444')[q.integers(3)]); zn=min(Z[max(a-1,0),b],Z[min(a+1,len(ix)-1),b],Z[a,max(b-1,0)]); cube(x,y,z,n,top); k=z-n
            while k>max(zn-n,-1.6) : cube(x,y,k,n,'#8a5a34' if z<3.6 else '#7a808a'); k-=n
            if not rv[a,b] and z<3 and q.random()<.075: s=.14; c=('#ff4a5a','#ffd84a','#ffffff','#c86aff','#ff8ad0')[q.integers(5)]; cube(x,y,z+n/2+.1,s,'#3a8a2a'); cube(x,y,z+n/2+.24,s*1.25,c)
            elif not rv[a,b] and z<3 and q.random()<.13: [cube(x+q.uniform(-.15,.15),y+q.uniform(-.15,.15),z+n/2+.07+.1*i,.1,'#4aa82a') for i in range(2)]
    gz=lambda x,y:float(Z[int(round(x/n))+34,int(round(y/n))+20])+n/2
    def tree(x,y,s=1,lc=('#3aa02a','#4ab832','#2f8a22')):
        z=gz(x,y); T=int(3*s); [cube(x,y,z+.25+n*k,n,'#7a4a26') for k in range(T)]; R=2 if s<1.3 else 3
        for i in range(-R,R+1):
            for j in range(-R,R+1):
                for k in range(0,R+2):
                    if i*i+j*j+(k-R*.5)**2*1.3<=R*R+.8 and q.random()<.94: cube(x+i*n,y+j*n,z+n*T+k*n+.1,n,lc[q.integers(3)])
    for x,y,s in((-6,-1.5,1),(6.5,-1,1.4),(-8.5,4,1.4),(9.5,5,1),(4.5,6,1),(-4.5,7.5,1.4),(-11.5,8,1),(12.5,9.5,1.4),(7.5,10.5,1)): tree(round(x/n)*n,round(y/n)*n,s,(('#ff9ac8','#ffb8dc','#ff7ab0') if x in(-6,4.5) else ('#3aa02a','#4ab832','#2f8a22')))
    hx,hy=-4.5,2.5; z=gz(hx,hy)   # Häuschen
    for i in range(-3,4):
        for j in range(-2,3):
            for k in range(5):
                if abs(i)==3 or abs(j)==2: 
                    if j==-2 and abs(i)<1 and k<3: c='#6a3a1a'
                    elif j==-2 and abs(i)==2 and k==2: c='#ffe08a'
                    else: c='#d8b088' if abs(i)<3 else '#8a5a34'
                    cube(hx+i*n,hy+j*n,z+.25+k*n,n,c)
    for k in range(4):
        for i in range(-4+k,5-k):
            for j in range(-3,4): cube(hx+i*n,hy+j*n,z+.25+(5+k)*n,n,'#c83a3a' if (i+j)%2 else '#d84a44')
    [cube(hx+2*n,hy+n,z+(7+k)*n,n,'#8a8a92') for k in range(4)]
    B_=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*.97; Fq=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); V=np.array(V); W=V[:,None,:3]+B_[None]*V[:,3][:,None,None]; o=obj(meshq(W.reshape(-1,3),(Fq[None]+np.arange(len(V))[:,None,None]*8).reshape(-1,4),np.repeat(np.array(C_),8,0),mat('vinyl','@col',r=.55,coat=.1,sss=0),sm=False)); b=o.modifiers.new('b','BEVEL'); b.width=.02; b.segments=1; b.limit_method='ANGLE'
    wm=mat('gloss','#2a9af0',r=.08,tr=.35,coat=0); wt=[]
    for a in range(len(ix)):
        for b_ in range(len(iy)):
            if rv[a,b_]: wt.append((ix[a]*n,iy[b_]*n))
    wt=np.array(wt); W0=np.concatenate([wt[:,None]+np.array([(-.25,-.25),(.25,-.25),(.25,.25),(-.25,.25)])[None],np.zeros((len(wt),4,1))],2); me=meshq(W0.reshape(-1,3),np.arange(len(wt)*4).reshape(-1,4),None,wm,sm=False); w=dyn(obj(me)); ph=nz(wt[:,0],wt[:,1],.5,2,5)
    def wave(t): W1=W0.copy(); W1[...,2]=(-.24+.05*np.round(3*np.sin(tau*(2*t+wt[:,1]*.25+ph*1.5)))/3)[:,None]; me.vertices.foreach_set('co',W1.astype(np.float32).ravel()); me.update()
    A(wave); wh=mat('vinyl','#ffffff',r=.6,sss=.2)
    def clump(P,s,m,loc): V=np.array(P,float)*s; W=V[:,None]+B_[None]*s; o=obj(meshq(W.reshape(-1,3),(Fq[None]+np.arange(len(V))[:,None,None]*8).reshape(-1,4),None,m,sm=False),loc); bevel(o,.02,1); return dyn(o)
    for i,(x,y,z,s) in enumerate(((-7,14,7.7,.7),(3,18,9.3,.8),(11,15,7.4,.6),(-14,20,10.2,.9),(17,22,9.6,.9))):
        P=[(a,b,c) for a in range(-4,5) for b in range(-1,2) for c in range(3) if a*a/16+b*b/2.2+(c-.3)**2/3.2<1+.25*q.uniform(-1,1)]; o=clump(P,s,wh,(x,y,z)); A(lambda t,o=o,x=x,i=i:setattr(o.location,'x',((x+21+42*t)%42)-21))
    def schaf(x,y,rz,ph,col='#f8f4ee'):
        z=gz(x,y); w_=mat('vinyl',col,r=.8); d=mat('vinyl','#3a2f38',r=.6); P=[box((0,0,.52),(.42,.3,.28),w_,bev=.04),box((0,-.0,.8),(.3,.2,.06),w_,bev=.03),box((.5,0,.68),(.16,.17,.17),d,bev=.03),box((.44,0,.87),(.15,.16,.06),w_,bev=.03)]+[box((a,b,.13),(.07,.07,.15),d,bev=.02) for a in(-.26,.26) for b in(-.17,.17)]+[box((.665,b,.73),(.012,.04,.05),'#ffffff',bev=0) for b in(-.09,.09)]+[box((.675,b,.72),(.012,.02,.035),'#0a0a10',bev=0) for b in(-.08,.08)]; g=dyn(G(P)); g.rotation_euler=(0,0,math.radians(rz)); A(lambda t:setattr(g,'location',(x,y,z+.55*max(0,sin(2*t+ph))**.8*(pulse(t,.25+ph,.26))))); return g
    schaf(3,-2.5,200,0); schaf(5,2,-40,.33); schaf(-2.5,-4,-20,.6,'#ffb8d0')
    s=dyn(G([box((0,0,0),(1.5,.3,1.5),mat('glow','#ffd84a',em=2.2),bev=.06),box((0,-.05,0),(1.0,.32,1.0),mat('glow','#fff0a0',em=2.6),bev=.06)])); s.location=(9.5,28,11.4); haze('#c0e4ff',.012,20)
REG['bg:pixel'].update(bg=lambda X,Y,t:lg(np.floor(Y*14)/14,[(-.3,'#d8f0ff'),(.3,'#8ad0ff'),(1,'#3a9af0')]))
def kuerbis(loc,s=1,rz=0,face=0,q=random):
    n=48; V=[];mm=30; cut=[]
    for j in range(mm+1):
        ph=pi*j/mm
        for i in range(n): a=tau*i/n; r=math.sin(ph)*(1-.10*abs(math.sin(a*5+pi/2*0))**.6*1.0)*(1.0); V.append((r*math.cos(a),r*math.sin(a),.78*math.cos(ph)-.12*math.exp(-(math.sin(ph)/.25)**2)*math.cos(ph)))
    i=np.arange(n); F=np.concatenate([np.stack([j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n],1) for j in range(mm)]); b=obj(meshq(V,F,None,mat('vinyl','#ff6a0a',r=.35,sss=.25,coat=.5))); P=[b,tube([(0,0,.6),(.02,0,.82),(.12,0,1.0)],[.11,.075,.06],mat('matte','#4a6a2a'))]; g=mat('glow','#ffb02a',em=7)
    if face:
        def pl(pts): 
            v=[(x,-math.sqrt(max(0,1-x*x-(z/.78)**2))*.985-.012,z) for x,z in pts]; return addo('f',pymesh(v,[tuple(range(len(v)))]),g,smooth_=False)
        P+=[pl([(e*.42,.38),(e*.5,.1),(e*.16,.1)][::e]) for e in(-1,1)]+[pl([(-.06,.03),(.06,.03),(0,.13)]),]+[pl(p) for p in([(-.55,-.12),(-.36,-.2),(-.3,-.36)],[(-.36,-.2),(-.2,-.24),(-.2,-.14),(-.08,-.14),(-.08,-.26),(.08,-.26),(.1,-.4),(-.1,-.42),(-.3,-.36)],[(.08,-.26),(.2,-.24),(.2,-.14),(.36,-.2),(.3,-.36),(.1,-.4)],[(.36,-.2),(.55,-.12),(.3,-.36)])]
    o=G(P); o.location=loc; o.scale=(s,)*3; o.rotation_euler=(0,0,math.radians(rz)); return o
@bg('a-witchnight',n=80,ms=66,static=True,ss=52,glow=.4,thr=.95)
def _():
    view((0,-1.2,1.15),(0,10,2.55),52); world('#5a3ac0','#6a3a9a','#140a24',.5); sun((.1,.85,.5),2.4,'#c8a8ff',3); area((-3,-3,4),e=90,size=4,col='#8a6aff',target=(0,6,0)); q=np.random.default_rng(4)
    def g(x,y): return .25*nz(x,y,.3,4,3)+2.3*np.exp(-((x-2.2)**2/9+(y-14)**2/14))+.03*nz(x,y,2.4,3,6)
    terrain(g,.8,50,1.4,400,400,lambda x,y,z,n:mixf('#1a1430','#3a3a5a',np.clip(.5+nz(x,y,1,4,5)*1.3,0,1))); G0=lambda x,y:float(g(np.array([x*1.]),np.array([y*1.]))[0]); n=16000; y=1.0+9*q.random(n)**1.3; x=q.uniform(-1.4,1.4,n)*(y+.3); hairs(np.stack([x,y,g(x,y)-.02],1),q.normal(0,.35,(n,3))+np.array((0,0,1.)),q.uniform(.08,.26,n),.005,mixf('#1f2a44','#5a5a8a',q.random(n)),bend=(.25,0,-.3)); st=mat('matte','#2a2240',r=.9,noise='#3a3058',nscale=3,bump=.6,bscale=9); rf=mat('matte','#1a1030',r=.8,bump=.4,bscale=16); gl=mat('glow','#ffa02a',em=6)
    def haus():   # schiefes Hexenhaus
        P=[]; 
        def turm(x,y,r,h,rh,ln,z0=0):
            m=26; pr=[(r*1.12,z0),(r*1.0,z0+.3),(r*.92,z0+h*.6),(r*1.0,z0+h),(r*1.2,z0+h+.06)]; P.append(lathe(pr,st,(x,y,0),(0,ln,0),20)); k=[(r*1.5,z0+h),(r*1.05,z0+h+rh*.25),(r*.55,z0+h+rh*.55),(r*.22,z0+h+rh*.82),(.015,z0+h+rh*1.05)]; a=lathe(k,rf,(x,y,0),(0,ln,0),20); P.append(a)
            for zz in np.linspace(z0+.55,z0+h-.35,max(1,int(h/.75))): P.append(plate([(-.11,-.15),(.11,-.15),(.11,.08),(.06,.17),(0,.2),(-.06,.17),(-.11,.08)],.05,gl,(x+math.sin(math.radians(ln))*zz,y-r*1.0,zz),(90,0,0),bev=0))
        turm(0,0,.62,1.9,1.7,-3); turm(.95,.2,.42,2.7,1.5,5); turm(-.85,.1,.36,1.3,1.1,-8); turm(.3,.5,.3,3.6,1.3,2); P.append(plate([(-.2,0),(.2,0),(.2,.45),(.1,.6),(0,.65),(-.1,.6),(-.2,.45)],.08,mat('matte','#3a1f14'),(-.02,-.68,.05),(90,0,0))); P.append(box((-.05,-.78,.02),(.32,.2,.04),st)); return G(P)
    h=haus(); h.location=(2.2,13.5,G0(2.2,13.5)-.15); h.scale=(1.35,)*3
    for x,y,s,f,rz in((-1.75,4.3,.42,1,18),(-2.45,4.9,.3,1,30),(-1.15,4.0,.2,1,-5),(1.9,3.9,.36,1,-22),(2.45,4.5,.5,1,-28),(1.4,4.6,.2,0,0),(-3.2,6.4,.4,1,15),(.75,7.4,.24,1,0),(-.6,8.4,.26,1,8)): kuerbis((x,y,G0(x,y)+s*.6),s,rz,f); lamp((x-.05*x,y-s*1.8,G0(x,y)+s*.5),5*s if f else 0,.08,'#ff8a2a')
    dk=mat('matte','#120c1c',r=.9)
    def ast(p,d,L_,r,k):
        e=p+d*L_; tube([tuple(p),tuple((p+e)/2+q.normal(0,.07*L_,3)),tuple(e)],[r,r*.85,r*.66],dk)
        if k: [ast(e,(lambda v:v/np.linalg.norm(v))(d+q.normal(0,.62,3)+np.array((0,0,.05))),L_*q.uniform(.62,.82),r*.64,k-1) for _ in range(2+(k>3))]
    for x,y,s in((-3.4,5.4,.95),(4.6,6.2,1.0),(-5.4,11,1.2)): ast(np.array((x,y,G0(x,y)-.1)),np.array((-.12*np.sign(x),0,1.)),s,.11*s,6)
    for x,y,rz,k in((-.5,5.6,8,0),(.35,6.3,-6,1),(-1.6,7.2,5,1),(1.3,8.6,-9,0),(-2.4,9.2,10,0)):
        z=G0(x,y); pr=[(-.2,-.1),(.2,-.1),(.2,.35)]+[(.2*math.cos(a),.35+.2*math.sin(a)) for a in np.linspace(0,pi,12)][1:-1]+[(-.2,.35)] if not k else [(-.05,-.1),(.05,-.1),(.05,.25),(.19,.25),(.19,.36),(.05,.36),(.05,.56),(-.05,.56),(-.05,.36),(-.19,.36),(-.19,.25),(-.05,.25)]; plate(pr,.09,st,(x,y,z),(90+q.normal(0,4),rz,0),bev=.02)
    haze('#4a2a8a',.02,6)
REG['bg:a-witchnight'].update(bg=lambda X,Y,t:hexbg(X,Y,t),post=lambda o,X,Y,t:hexpost(o,X,Y,t))
MX,MY,MR=-.28,.36,.34
def hexbg(X,Y,t):
    im=lg(Y,[(-.3,'#a04ac8'),(0,'#5a2a9a'),(.45,'#24145a'),(1,'#0c0828')]); q=np.random.default_rng(3); n=300; splat(im,X,Y,q.uniform(-1.8,1.8,n),q.uniform(-.1,1,n),.003,np.ones((n,3))*(q.random(n)**3*(.6+.4*np.sin(tau*(t*2+q.random(n)))))[:,None]*1.3); r=np.hypot(X-MX,Y-MY); m=smooth(MR,MR-.008,r); tx=once('moh',lambda:np.clip(.92+.75*nz(X,Y,3.2,6,4)-.35*smooth(.05,.35,nz(X,Y,2.2,3,9)),0,1.3)); im=im*(1-m[...,None])+H('#ffe2a0')*(.95*tx*(1-.25*(r/MR)**3))[...,None]*m[...,None]; im+=(np.exp(-(np.maximum(r-MR,0)/.2)**.9)*.6*(1-m))[...,None]*H('#c88aff'); n=fx.fbm(X*1.0+t*0+20,Y*3+20,t*1,(64,64,1),5,5); c=smooth(.02,.4,n)*.55; im=im*(1-c[...,None])+H('#5a3a9a')*.9*c[...,None]; return im
HX=[[(-.62,.05),(-.9,.16),(-1.0,.1),(-.88,.03),(-1.02,-.02),(-.86,-.05),(-.98,-.13),(-.62,-.03),(.75,.03),(.75,.0),(-.62,-.03)]]
HB=[(-.34,.0),(-.30,.22),(-.42,.42),(-.36,.55),(-.18,.62),(-.26,.70),(-.2,.86),(-.06,.93),(-.22,.99),(.12,1.0),(-.02,1.08),(-.16,1.42),(-.34,1.5),(-.24,1.36),(-.26,1.1),(-.44,1.03),(-.22,.985),(-.34,.9),(-.5,.8),(-.62,.6),(-.78,.5),(-.7,.46),(-.88,.3),(-.72,.3),(-.8,.12),(-.6,.2)]
def hexpost(o,X,Y,t):
    u=(t*1.0)%1; x=-1.95+3.9*u; y=.28+.2*math.sin(pi*u*1.15)+.02*sin(3*t); s=.155; a=.1+.12*math.cos(pi*u); R=lambda P,sx=1:[(x+s*(px*math.cos(a)-pz*math.sin(a)),y+s*(px*math.sin(a)+pz*math.cos(a))) for px,pz in P]; fl=.05*sin(9*t); B2=[(px-(.10 if i>19 else 0)*(1+math.sin(9*tau*t)*.6),pz+(fl if i>18 else 0)) for i,(px,pz) in enumerate(HB)]; leg=[(-.12,.0),(.02,-.05),(.24,-.3),(.36,-.3),(.38,-.36),(.2,-.38),(.1,-.2),(-.1,-.12),(-.3,0)]; arm=[(-.2,.55),(.08,.3),(.34,.1),(.38,.04),(.3,.03),(0,.2),(-.26,.42)]; cat=[(-.58,.02),(-.44,.03),(-.42,.18),(-.36,.24),(-.37,.31),(-.42,.29),(-.46,.31),(-.47,.24),(-.52,.14),(-.6,.1),(-.68,.2),(-.72,.17),(-.64,.05)]; m=poly(X,[R(p) for p in(HX[0],B2,leg,arm)],2)
    q=np.random.default_rng(4); P=[]
    for i in range(22):
        uu=(q.random()+t*q.integers(1,3))%1; bx=1.9-3.8*uu; by=q.uniform(-.05,.85)+.05*sin(3*t+q.random()); bs=q.uniform(.02,.05); f=math.sin(tau*(t*10+q.random()))*.55; P.append([(bx+bs*px,by+bs*(pz+abs(px)*f)) for px,pz in((0,.1),(.12,.28),(.16,.12),(.5,.3),(1,.1),(.78,-.02),(.6,-.18),(.4,-.06),(.2,-.22),(0,-.34),(-.2,-.22),(-.4,-.06),(-.6,-.18),(-.78,-.02),(-1,.1),(-.5,.3),(-.16,.12),(-.12,.28))])
    m=np.maximum(m,poly(X,P,2)); e=np.clip(fx.gf(m,2.2)-m*.0,0,1)*0; k=(m*(1-o['a'][...,0])); o['b']=o['b']*(1-k[...,None])+H('#120a24')*k[...,None]; b=np.zeros_like(o['c'])
    for i in range(34): uu=i/34; g=(t-uu*.16); 
    tr=np.arange(46)/46; tt=u-tr*.16; w=(tt>0); xx=-1.95+3.9*tt; yy=.28+.2*np.sin(pi*tt*1.15)-.01; j=np.random.default_rng(5); splat(b,X,Y,xx-.14+j.normal(0,.012,46),yy+j.normal(0,.03,46)*(1+tr*2)-.04*tr,.006,pal(('#b8ff6a','#ffe06a','#d88aff'),np.arange(46))*(w*(1-tr)**1.4*2.2*(.5+.5*np.sin(tau*(t*6+j.random(46)))))[:,None],1.0); o['add']=o['add']+b*(1-o['a']); n=fx.fbm(X*1.2+20-0*t,Y*3.6+20,t*2,(64,64,2),5,8); n2=fx.fbm(X*.9+40+.5*sin(t),Y*3+20,t*1,(64,64,1),4,3); f=np.clip(.45+n*1.1+n2*.7,0,1)*np.exp(-((Y+.52)/.2)**2)*.55; ovl(o,H('#9a7ae8')*.75,f)
def laterne(m,m2):   # Papierlaterne, Höhe 1
    a=lathe([(.24,0),(.27,.03),(.36,.45),(.38,.75),(.33,.94),(.2,1.02),(0,1.05)],m,seg=20,wob=lambda a,z:1+.03*math.cos(a*10)); b=torus((0,0,.01),.24,.018,mat('matte','#5a2a14'),(0,0,0),40,8); c=ball((0,0,.1),(.09,.09,.06),m2); return G([a,b,c]+[tube([(-.24*x,-.24*y,.02),(.24*x,.24*y,.02)],.008,mat('matte','#3a1a10')) for x,y in((1,0),(0,1))])
@bg('a-lanterns',n=84,ms=66,samples=10,glow=.5,thr=.85,scale=.75)
def _():
    view((0,-6,0),(0,10,0),50); world('#2a1a5a','#4a2a5a','#6a3a2a',.35); q=np.random.default_rng(8); ms=[]
    m=bpy.data.materials.new('pap'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=hexc('#ff9a4a'); b.inputs['Roughness'].default_value=.8; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Object'],sp.inputs[0]); nt.links.new(sp.outputs[2],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.7; e=r.color_ramp.elements; e[0].position=0; e[0].color=hexc('#ffe08a'); e[1].position=1; e[1].color=hexc('#c83a10'); k=e.new(.4); k.color=hexc('#ff8a2a')
    base=laterne(m,mat('glow','#fff0b0',em=9)); kids=list(base.children); N=88
    for c in kids: c.hide_render=True
    for i in range(N):
        d=q.choice((0,1,2,3),p=(.10,.22,.34,.34)); y=(-1.6,2.5,8,17)[d]+q.uniform(-.6,1.6); D=y+6; hw=D*.4663; s=.62; x=q.uniform(-1,1)*hw*1.78; ph=q.random(); g=link(bpy.data.objects.new('g',None)); 
        if d==0: x=np.sign(x)*max(abs(x),hw*.75)
        for c in kids: o=link(bpy.data.objects.new('l',c.data)); o.parent=g; o.matrix_local=c.matrix_local.copy()
        g.scale=(s,)*3; w=q.uniform(.02,.05)*D
        A(lambda t,g=g,x=x,y=y,hw=hw,ph=ph,w=w:(setattr(g,'location',(x+w*sin(t+ph*7),y,-1.35*hw+2.75*hw*((ph+t)%1))),setattr(g,'rotation_euler',(.12*sin(t+ph*5),.14*sin(2*t+ph*3),ph*9))))
def lanpost(o,X,Y,t):
    y0=-.5; sky=lg(Y,[(-.5,'#c85a6a'),(-.2,'#7a3a8a'),(.25,'#2a2270'),(1,'#0a0a30')])+milky(X-.3,Y-.3,t,6,.8,'#4a4ae8','#ff8ac0',.5); q=np.random.default_rng(3); n=360; splat(sky,X,Y,q.uniform(-1.8,1.8,n),q.uniform(-.3,1,n),.003,np.ones((n,3))*(q.random(n)**3*(.6+.4*np.sin(tau*(t*2+q.random(n)))))[:,None]*1.4); r1=once('la1',lambda:ridge(X,-.34,.16,31,1.0)); r2=once('la2',lambda:ridge(X,-.42,.08,33,1.7)); sky=over(sky,smooth(.004,-.004,Y-r1),H('#4a2a6a')); im=over(sky,smooth(.004,-.004,Y-r2),'#1c1238'); L=(o['c']+o['add'],np.clip(o['a'],0,1)); sh=once('lsh',lambda:(lambda q:poly(X,[pine(x,y0-.01,q.uniform(.03,.09),.4,5,q) for x in np.linspace(-1.85,1.85,90)]+[[(-1.8,y0-.01),(1.8,y0-.01),(1.8,y0+.012),(-1.8,y0+.012)]]))(np.random.default_rng(3))); im=over(im,sh,'#0e0820'); im=im*(1-L[1])+L[0]; im=mirror(im,X,Y,y0,t,.014,.85,'#ffd8d0',9,3); w=np.where(Y[...,None]<y0,1.0,0.0)*(L[1].max()>0); im=im*(1-L[1]*w)+L[0]*w; a=np.zeros_like(im); q=np.random.default_rng(6)
    for i in range(20): d=q.random(); y=y0-.03-.42*d; x=(q.uniform(-1.8,1.8)+.02*sin(t+q.random())); s=.006+.026*d; k=1+.15*sin(5*t+i*.37); splat(a,X,Y,x,y,s,H('#ffc06a')*2.4*k); splat(a,X,Y,x,y,s*5,H('#ff7a2a')*.28*k); im=over(im,smooth(1,.8,np.hypot((X-x)/(s*1.9),(Y-y+s*.7)/(s*.5))),'#ff8ab0'); a+=(np.exp(-((X-x)/(s*1.0))**2)*np.exp(-np.maximum(y-Y,0)/(s*5))*(Y<y)*.5*k)[...,None]*H('#ff9a4a')
    o['c']=im+a; o['a']=np.ones_like(o['a']); o['add']=0
REG['bg:a-lanterns'].update(post=lanpost)
