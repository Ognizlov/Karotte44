# Hintergründe: Unterwasser, Wolken, Zuckerwelt, Gewitter, Lavablasen, Kristallhöhle, Götterdämmerung, Kosmos
from bg3 import *
from bg_land import lg, once, lights
from bg_himmel import milky, stars, seashade, spiral
from fx import gf, bolt, draw_line
from bgk import glow
@nb.njit(parallel=True,fastmath=True,cache=True)
def meta(X,Y,B,f,k):   # weiche Kugeln per Strahlmarsch: Normale, Tiefe, Treffer, Nähe
    h,w=X.shape; o=np.zeros((h,w,6)); n=len(B)
    for j in nb.prange(h):
        for i in range(w):
            dx,dy,dz=X[j,i],Y[j,i],f; L=math.sqrt(dx*dx+dy*dy+dz*dz); dx/=L; dy/=L; dz/=L; s=1.6; mn=9.
            for it in range(64):
                px,py,pz=dx*s,dy*s,dz*s-4.; d=9.
                for q in range(n): e=math.sqrt((px-B[q,0])**2+(py-B[q,1])**2+(pz-B[q,2])**2)-B[q,3]; hh=max(k-abs(d-e),0.)/k; d=min(d,e)-hh*hh*k*.25
                mn=min(mn,d)
                if d<.003 or s>7.5: break
                s+=d*.92
            o[j,i,5]=mn
            if d<.02:
                g=np.zeros(3); wt=0.
                for q in range(n): vx,vy,vz=px-B[q,0],py-B[q,1],pz-B[q,2]; r=math.sqrt(vx*vx+vy*vy+vz*vz); e=math.exp(-(r-B[q,3])*7/k*.55); g[0]+=e*vx/r; g[1]+=e*vy/r; g[2]+=e*vz/r; wt+=e
                L=math.sqrt(g[0]**2+g[1]**2+g[2]**2)+1e-9; o[j,i,0]=g[0]/L; o[j,i,1]=g[1]/L; o[j,i,2]=g[2]/L; o[j,i,3]=s; o[j,i,4]=1
    return o
@bg('a-blobs',n=84,ms=66,crf=0)
def _(X,Y,t):
    q=np.random.default_rng(6); B=[]
    for i in range(17): x,z,ph,m,r=-2.6+5.2*(i+.5)/17+q.uniform(-.1,.1),q.uniform(-.5,.7),q.random(),1,q.uniform(.24,.5); u=(ph+t*m)%1; y=-2.1+4.2*(.5-.5*math.cos(tau*u)) if i%2 else -2.0+4.0*(.5-.5*math.cos(tau*(u+.13*math.sin(tau*u)/tau))); B.append((x+.16*sin(t+ph*3),y*.86,z,r*(1+.10*sin(2*t+ph*5))))
    B+=[(-2.9+.83*i,-1.92+.12*sin(t+i*.27)+.16*math.sin(i*2.3),.2+.3*math.sin(i*1.7),.60+.14*math.sin(i*3.1)) for i in range(8)]+[(-2.9+.83*i,1.98+.12*sin(t+i*.31+.3)+.14*math.sin(i*1.9),.2+.3*math.cos(i*2.7),.55+.12*math.sin(i*2.6)) for i in range(8)]; o=meta(X,Y,np.array(B),2.2,.55); nx,ny,nz_,s,hit,mn=[o[...,i] for i in range(6)]
    bgc=lg(Y,[(-1,'#ff3a5a'),(-.35,'#a81a8a'),(.3,'#4a1a9a'),(1,'#1a0a5a')])*.8; bgc=bgc+(np.exp(-np.maximum(mn,0)/.28)*.38)[...,None]*fx.ramp(Y,[(-1,'#ffb04a'),(0,'#ff5a4a'),(1,'#ff2ab8')]); 
    for i in range(14): x,p,s_=q.uniform(-1.8,1.8),q.random(),q.uniform(.02,.07); y=-1.2+2.4*((p+t)%1); d=np.hypot(X-x,Y-y); bgc=bgc+((1-smooth(s_*.8,s_,d))*(.10+.25*smooth(.5*s_,s_,d)))[...,None]*H('#ffb0d0')
    py=np.where(hit>0,Y*s/2.2,0); base=fx.ramp(py*.8,[(-1,'#ffd02a'),(-.35,'#ff7a1a'),(.25,'#ff2a5a'),(1,'#d81ab8')]); L=lambda a,b,c:np.clip(nx*a+ny*b-nz_*c,0,1); fr=np.clip(1+nz_*1.0,0,1)**2.2; k1=L(-.5,.6,.62); sss=np.clip(.5+.5*(-ny),0,1); c=base*(.35+.75*k1+.55*sss**2)[...,None]+(k1**50*2.4+smooth(.975,.99,L(.5,.55,.66))*.55)[...,None]*H('#fff4e0')+(fr*.95)[...,None]*fx.ramp(ny,[(-1,'#ffb02a'),(0,'#ff5aa8'),(1,'#8a5aff')])+(L(.75,-.5,.3)**3*.6)[...,None]*H('#ff5ae0'); e=np.clip(hit,0,1); return glow(bgc*(1-e[...,None])+c*e[...,None],.95,.35)
def fisch(c1,c2,c3,L=1,st=3,h=.42):   # stilisierter Fisch entlang X
    n=22; m=16; V=[];F=[];C_=[]
    for i in range(n+1):
        u=i/n; x=(.5-u)*1.0; hh=h*.5*math.sin(pi*min(1,u*1.02+.02))**.75*(1-.72*smooth(.55,1,np.array(u)).item())+.012; w=hh*.42
        for j in range(m): a=tau*j/m; V.append((x,w*math.cos(a),hh*math.sin(a))); s=.5+.5*math.cos(u*tau*st); C_.append(np.array(mixc(c1,c2,1 if s>.62 and .1<u<.9 else 0)[:3])*(1.1 if math.sin(a)>-.2 else 1.5))
    F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n) for j in range(m)]
    def fin(P,c): b=len(V); V.extend(P); C_.extend([np.array(H(c))]*len(P)); F.append(tuple(range(b,b+len(P))))
    fin([(-.46,0,.03),(-.74,.0,.24*h*2.2),(-.66,0,.0)],c3); fin([(-.46,0,-.03),(-.66,0,0),(-.74,0,-.24*h*2.2)],c3); fin([(.18,0,h*.42),(.02,0,h*.78),(-.30,0,h*.55),(-.26,0,h*.26)],c3); fin([(.05,0,-h*.44),(-.12,0,-h*.72),(-.28,0,-h*.26)],c3); fin([(.16,-h*.2,-.02),(-.02,-h*.42,-.10),(0,-h*.22,.05)],c3); fin([(.16,h*.2,-.02),(-.02,h*.42,-.10),(0,h*.22,.05)],c3)
    me=pymesh(V,F,'fi'); a=me.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.array(C_),np.ones(len(V))].astype(np.float32).ravel()); me.materials.append(mat('gloss','@col',r=.25,coat=.5,sss=0)); [setattr(p,'use_smooth',len(p.vertices)==4 and i<n*m) for i,p in enumerate(me.polygons)]; ey=[ball((.36,s*h*.135,.035*h*2.4),(.045,.02,.045),mat('gloss','#ffffff')) for s in(-1,1)]+[ball((.365,s*h*.155,.035*h*2.4),(.025,.014,.028),mat('gloss','#050508')) for s in(-1,1)]; return me,ey
@bg('a-bubbles',n=84,ms=62,static=True,ss=60,glow=.4,thr=1.0,samples=12,crf=1,exp=.84)
def _():
    view((0,-6.5,1.55),(0,3,1.85),50); world('#8af0ff','#1a9ad8','#0a4a7a',.8); sun((.15,-.15,1),3.4,'#d8fff4',4); area((0,-7,4),e=420,size=4,col='#c8f8ff',target=(0,2,1)); q=np.random.default_rng(3)
    g=lambda x,y:.30*nz(x,y,.35,4,3)+.55*smooth(1.8,4.5,np.abs(x))*(1+nz(x,y,.4,3,6))+.018*np.sin(y*9+2*nz(x,y,.8,2,8)*4+x*2)-.1; terrain(lambda x,y:g(x,y-6.5),1.6,34,1.3,380,380,lambda x,y,z,n:mixf('#c8b078','#fff0c0',np.clip(.5+nz(x,y,1.2,4,5)*1.4,0,1)),mat('matte','@col',r=.9)).location=(0,-6.5,0); G0=lambda x,y:float(g(np.array([x*1.]),np.array([y*1.]))[0]); cc=('#ff4a8a','#ff8a2a','#b84aff','#ffd03a','#ff5a5a','#3affc0','#ff7ad8')
    def fels(x,y,s): blob([E((0,0,0),(s*1.2,s,s*.8),'#5a6a7a'),E((s*.6,.1,s*.2),(s*.7,s*.6,s*.6),'#4a5a70')],('matte',dict(r=.9,bump=.8,bscale=5)),res=.05*s+.02,disp=lambda P:.3*s*fx.fbm(P[...,0]*2/s+40,P[...,1]*2/s+40,P[...,2]*2/s+40,(64,64,64),4,int(s*9)),loc=(x,y,G0(x,y)))
    [fels(*a) for a in((-3.4,1.2,1.0),(3.6,1.6,1.15),(-2.2,3.6,.7),(2.3,4.4,.8),(-5.2,4,1.5),(5.6,5,1.7),(.6,6.5,.6))]
    def ast(p,d,L,r,k,m,sp):
        e=p+d*L; tube([tuple(p),tuple(e)],[r,r*.8],m); ball(tuple(e),r*.85,m,seg=12)
        if k: [ast(e,(lambda v:v/np.linalg.norm(v))(d+q.normal(0,sp,3)*(1,.6,1)+(0,0,.25)),L*q.uniform(.7,.95),r*.78,k-1,m,sp) for _ in range(2+(q.random()<.35))]
    for i,(x,y,s) in enumerate(((-2.6,.2,.42),(-3.7,.4,.5),(2.8,.3,.46),(3.9,.9,.55),(-1.7,2.4,.36),(1.8,3.0,.4),(-4.6,2.4,.6),(4.9,3,.6))): c=cc[i%7]; [ast(np.array((x+q.normal(0,.12),y,G0(x,y)+.15)),np.array((q.normal(0,.3),0,1.)),s,.075*s/.42,4,mat('vinyl',c,r=.5,sss=.3),.55) for _ in range(2)]
    for i,(x,y,s) in enumerate(((-1.9,-.6,.42),(2.1,-.5,.38),(-3.0,-.9,.5),(3.2,-.7,.55),(-.9,1.8,.3),(1.0,2.2,.36),(0.2,4.2,.4))):   # Hirnkorallen
        c=cc[(i*3+1)%7]; blob([E((0,0,s*.25),(s,s*.9,s*.72),c)],('vinyl',dict(r=.5,sss=.25)),res=.03,disp=lambda P:.045*np.sin(16*fx.fbm(P[...,0]*2.4+30,P[...,1]*2.4+30,P[...,2]*2.4+30,(64,64,64),2,i)*3),loc=(x,y,G0(x,y)))
    for i in range(26):   # Röhrenschwämme und Anemonen
        x=q.uniform(-4.6,4.6); y=q.uniform(-.6,5); 
        if abs(x)<1.1 and y<2: continue
        c=cc[i%7]; z=G0(x,y)
        if i%2: [lathe([(.05,0),(.075,.2),(.095,h_),(.12,h_+.06),(.07,h_+.05),(.05,h_*.5)],mat('vinyl',c,r=.5,sss=.3),(x+q.normal(0,.13),y+q.normal(0,.1),z),(q.normal(0,8),q.normal(0,8),0),16) for h_ in q.uniform(.25,.8,4)]
        else:
            n=60; P=np.array([(x,y,z+.05)]*n)+q.normal(0,.05,(n,3)); D=q.normal(0,1,(n,3)); D[:,2]=np.abs(D[:,2])+.6; hairs(P,D,q.uniform(.3,.5,n),.022,np.tile(np.array(H(mixc(c,'#ffffff',.35)))*1.0,(n,1)),K=5,bend=(.15,0,.25))
    for i in range(38): x=(-1)**i*q.uniform(1.4,6.5); y=q.uniform(2.5,8); z=G0(x,y); h_=q.uniform(1.2,3.2); n=9; hairs(np.array([(x,y,z)]*n)+q.normal(0,.07,(n,3))*(1,1,0),q.normal(0,.14,(n,3))+np.array((0,0,1.)),q.uniform(.6,1,n)*h_,.035,mixf('#1a7a4a','#8ae04a',q.random(n)),K=8,bend=(.18,0,0))
    for x,y,c in((-.75,-1.2,'#ff6a3a'),(1.35,.2,'#ff4a6a')): s=plate(star2(5,.26,.11),.05,mat('vinyl',c,r=.6,bump=.5,bscale=30),(x,y,G0(x,y)+.05),(8,5,x*40),bev=.03)
    T=[fisch('#ff7a1a','#ffffff','#ff7a1a',st=2.5,h=.46),fisch('#2a6aff','#ffd82a','#ffd82a',st=1.2,h=.56),fisch('#ffd82a','#1a1a2a','#ffffff',st=3,h=.72),fisch('#ff4ab0','#b04aff','#ffa0e0',st=1,h=.42)]; [setattr(o,'hide_render',True) for _,ey in T for o in ey]
    def swim(k,x0,y,z,s,d,ph,n=1):
        me,ey=T[k]; o=obj(me); ch=[]; 
        for e in ey: c=link(bpy.data.objects.new('e',e.data)); c.matrix_basis=e.matrix_basis.copy(); c.parent=o; ch.append(c)
        dyn(o); hw=(y+6.5)*.4663*1.78+s; A(lambda t:(setattr(o,'location',(d*(-hw+2*hw*((t*n+ph)%1)),y+.12*sin(2*t+ph),z+.10*sin(2*t*1+ph*5))),setattr(o,'scale',(s,s,s)),setattr(o,'rotation_euler',(0,-.05*cos(2*t+ph*5),(0 if d>0 else pi)+.20*sin(9*t+ph*9)))))
    for a in((0,0,-1.6,1.15,.62,1,.12),(0,0,-1.1,.85,.5,1,.22),(1,0,1.0,2.2,.62,-1,.45),(2,0,.4,1.5,.6,-1,.7),(2,0,.9,1.75,.5,-1,.77),(3,0,2.6,2.8,.6,1,.5),(3,0,3.0,3.1,.55,1,.56),(1,0,4,3.4,.6,-1,.1)): swim(*a)
    for i in range(24): swim(1 if i%3 else 3,0,5.5+q.uniform(-.7,.7),3.6+q.uniform(-.5,.5),.26,1,.25+q.uniform(-.09,.09))
    haze('#1a8ac8',.085,6)
def wasserbg(X,Y,t,cs=('#0a5a9a','#1a9ad8','#7ae8ff')): im=lg(Y,[(-.4,cs[0]),(.25,cs[1]),(1,cs[2])]); n=fx.pn(X*2.2/(1.35-Y).clip(.3,3)+20,4/(1.35-Y).clip(.3,3)+20,t*3,(64,64,3),4); return im+(smooth(.05,.5,n)*smooth(.35,1,Y)*.8)[...,None]*H('#e0ffff')
def blasen(o,X,Y,t,cols,n=7,seed=4):   # aufsteigende Luftblasen in Ketten
    q=np.random.default_rng(seed); a=np.zeros_like(o['c']); 
    for c in range(n):
        x0=cols[c%len(cols)]+q.uniform(-.05,.05)
        for i in range(9): ph=(i/9+q.uniform(-.03,.03)+c*.137)%1; u=(t+ph)%1; s=q.uniform(.008,.03)*(.6+.6*u); y=-.9+2.0*u; x=x0+.045*sin(3*t+ph*3)+.03*sin(u*4); d=np.hypot(X-x,(Y-y)*1.06)/s; m=smooth(1.04,.96,d)*min(1,u*8); a+=(m*(.10+.75*d**5*(.6+.4*np.clip((Y-y)/s,-1,1)))+np.exp(-((X-x+s*.35)**2+(Y-y-s*.38)**2)/(s*.17)**2)*1.5*m)[...,None]*H('#d8fbff')
    o['add']=o['add']+a; return o
def reefpost(o,X,Y,t):
    s=shafts(X,Y,t,.25,2.1,5,20,3.2,1)*.36*smooth(-1.2,.7,Y); o['add']=o['add']+s[...,None]*H('#c0fff4')
    P=once('reefp',lambda:rays(X,Y,1/math.tan(math.radians(25)),math.atan((1.85-1.55)/9.5))); dz=P[2]; z=np.where(dz<-.02,1.6/np.maximum(-dz,.02),99); gx,gy=P[0]*z,P[1]*z; w=lambda f,s,p:np.abs(fx.pn(gx*f+40,gy*f+40,t*2+p,(64,64,2),s)); ca=np.clip(1-3.2*w(1.1,3,0)-0*1,0,1)**2.2*.7+np.clip(1-3.6*w(1.7,7,.4),0,1)**2.4*.5; o['c']=o['c']*(1+(ca*(dz<-.02)*np.exp(-z*.06)*1.3)[...,None]*H('#e0fff0')); blasen(o,X,Y,t,(-1.05,.92,-.42,1.5,-1.55,.3)); o['add']+=fx.parts(X,Y,t,50,9,(.1,1),(.002,.005),('#d8ffff',),.05,((-1.8,1.8),(-1.1,1.1)),.7,2,1)
REG['bg:a-bubbles'].update(bg=wasserbg,post=reefpost)
def qualle(c,c2,s=1,seed=1,n=9):   # leuchtende Qualle
    q=np.random.default_rng(seed); gm=mat('glass',c,r=.05,tr=.72,ior=1.12,em=.85,coat=.5); pr=[(0,.62)]+[(.62*math.sin(a),.62*math.cos(a)*(.95)) for a in np.linspace(.12,pi/2*1.05,15)]; b=lathe(pr+[(.60,-.06),(.55,-.03),(.5,.03),(.35,.12),(0,.2)],gm,seg=64,wob=lambda a,z:1+.05*math.cos(a*12)*(z<.12)); inn=lathe([(0,.42),(.18,.38),(.3,.24),(.26,.1),(.12,.06),(0,.1)],mat('glow',c2,em=1.7),seg=32,wob=lambda a,z:1+.22*math.cos(a*4)); L=[]; g=G([b,inn]); g.scale=(s,)*3
    for i in range(n+8):
        lo=i>=n; a=tau*i/n if not lo else tau*(i-n)/8+.3; r=.5 if not lo else .16; N=22; ln=q.uniform(1.4,2.5) if not lo else q.uniform(.9,1.5); w=(.010 if not lo else .042); c_=tube([(r*math.cos(a),r*math.sin(a),-ln*j/(N-1)) for j in range(N)],[w*(1-.75*j/(N-1))*(1 if not lo else 1+.5*math.sin(j*1.9)) for j in range(N)],mat('glow',c if not lo else c2,em=1.8 if not lo else .9,alpha=1 if not lo else .75),res=3); c_.parent=g; L.append((c_.data.splines[0].points,a,r,ln,q.random(),lo))
    def anim(t,f=2):
        k=sin(f*t); b.scale=(1-.10*k,1-.10*k,1+.13*k); inn.scale=(1-.05*k,1-.05*k,1+.06*k)
        for P,a,r,ln,ph,lo in L:
            for j,p in enumerate(P): u=j/(len(P)-1); wv=(.05+.20*u)*sin(f*t-u*1.4+ph*.25)*(1 if not lo else .6); rr=r*(1-.10*k)*(1-.35*u*(0 if lo else 1)); p.co=(rr*math.cos(a)+wv*math.cos(a+1.2)+.10*u*sin(t+ph),rr*math.sin(a)+wv*math.sin(a+1.2),-ln*u*(1-.05*k)-(.02 if not lo else -.05),1)
        for P,*_ in L: P[0].id_data.update_tag()
    A(anim); return g
@bg('a-deepsea',n=84,ms=64,samples=14,scale=.7,glow=.65,thr=.75,crf=1)
def _():
    view((0,-9,0),(0,0,0),42); world('#0a3a8a','#061a4a','#01040f',.35); q=np.random.default_rng(4)
    for x,y,z,s,c,c2,sd in((-1.75,-.8,.9,1.25,'#ff5ad8','#ffb0f0',1),(2.45,1.0,.35,1.05,'#3ac8ff','#b0f0ff',2),(.55,3.5,1.7,.9,'#8a5aff','#d0b0ff',3),(-4.6,4,-.3,.95,'#2affc8','#b0ffe8',4),(5.0,5,2.1,.85,'#ff6a8a','#ffd0b0',5),(.4,7,-1.6,.8,'#3ac8ff','#c0f0ff',6),(-2.4,8.5,3.1,.8,'#ff5ad8','#ffc0f0',7)):
        g=qualle(c,c2,s,sd); g.rotation_euler=(.12,.16*math.sin(sd*2),0); lamp((x,y-.2,z-.2),26*s,.3,c); A(lambda t,g=g,x=x,y=y,z=z,sd=sd:(setattr(g,'location',(x+.10*sin(t+sd*.3),y,z+.20*sin(t+sd*.21)+.05*sin(2*t-.2))),setattr(g,'rotation_euler',(.12,.16*math.sin(sd*2)+.06*sin(t+sd*.4),0))))
    # Anglerfisch
    d=mat('skin','#2a3a5a',r=.45); b=blob([E((0,0,0),(.62,.34,.44),'#2c3c60'),E((-.55,0,.02),(.3,.12,.2),'#2c3c60'),E((.3,0,-.2),(.4,.3,.2),'#24324f')],('vinyl',dict(r=.4,sss=.1,bump=.5,bscale=12)),k=.2,res=.028,sub=[E((.62,0,-.06),(.34,.5,.14),'#4a1024')]); te=[cone((.42+.05*math.cos(i*2.1),-.22+.055*i,.055),.018,.13,mat('gloss','#f0f8ff'),(180,0,0),bev=0,seg=8) for i in range(9)]+[cone((.46+.04*math.cos(i*1.7),-.22+.055*i,-.17),.018,.14,mat('gloss','#f0f8ff'),bev=0,seg=8) for i in range(9)]; ey=[ball((.27,-.28,.18),.085,mat('gloss','#e8fff0',em=.5)),ball((.29,-.355,.185),.04,mat('gloss','#04060a'))]; an=tube([(.1,0,.4),(.25,0,.78),(.6,0,.88),(.88,0,.66)],[.022,.016,.012,.01],d); li=ball((.9,0,.62),.075,mat('glow','#c8ff7a',em=9)); fi=[plate([(0,0),(-.38,.34),(-.30,0),(-.38,-.32)],.02,mat('vinyl','#3a4c78',r=.4),(-.72,0,.02),(90,0,0)),plate([(.25,0),(0,.26),(-.35,.18),(-.3,0)],.02,mat('vinyl','#3a4c78'),(-.05,0,.38),(90,0,0)),plate([(.1,0),(-.22,-.24),(-.24,.03)],.02,mat('vinyl','#3a4c78'),(-.05,-.33,-.1),(90,0,0))]; sway(fi[0],0); g=G([b,*te,*ey,an,li,*fi]); l=lamp((.95,-.35,.45),75,.1,'#c8ff7a'); l2=lamp((.2,-1.3,.5),14,.4,'#6aa8ff'); l2.parent=g; l.parent=g; g.scale=(.92,)*3; A(lambda t:(setattr(g,'location',(1.35+.35*sin(t),-1.4,-1.62+.10*sin(2*t))),setattr(g,'rotation_euler',(0,.05*sin(2*t),.10*sin(3*t))))); haze('#04143a',.05,8)
def tiefbg(X,Y,t): im=lg(Y,[(-1,'#010512'),(-.2,'#041a4a'),(.5,'#0a3f8a'),(1,'#1a7ac8')]); r1=once('ds1',lambda:ridge(X,-.72,.26,41,1.2)); return over(im,smooth(.02,-.02,Y-r1),'#010a22')
def tiefpost(o,X,Y,t): o['add']=o['add']+(shafts(X,Y,t,-.2,1.9,6,18,1.7,1)*.30*(1-.6*o['a'][...,0]))[...,None]*H('#6ad0ff'); q=np.random.default_rng(7); n=170; u=(q.random(n)+t*q.integers(1,2,n))%1; x=q.uniform(-1.85,1.85,n)+.07*np.sin(tau*(t+q.random(n))); y=1.1-2.2*u; b=np.zeros_like(o['c']); s=q.random(n)**3; splat(b,X,Y,x,y,.0025+.012*s,pal(('#a8d8ff','#6affd8','#ffb0f0'),q.integers(0,9,n))*((.65-.35*s)*np.sin(pi*u))[:,None],2.0); o['add']+=b; r2=once('ds2',lambda:ridge(X,-.90,.12,43,2.3)); ovl(o,H('#00040e'),smooth(.012,-.012,Y-r2)); blasen(o,X,Y,t,(-1.3,1.2),2,8)
REG['bg:a-deepsea'].update(bg=tiefbg,post=tiefpost)
# ---------- Wolken ----------
def wolken(X,Y,t,sv,pitch,ch,z0,z1,cov,sc,pz,dens,steps,far,seed,f,cs,skyf,fog,k=1.15,amb=.6,wind=0.):
    pm,gr=fx.tab(seed); L=np.linalg.norm(sv); sv=[s/L for s in sv]; c=half(lambda x,y:vclouds(x,y,t,f,pitch,ch,z0,z1,cov,sc,sv[0],sv[1],sv[2],pz,dens,steps,far,pm,gr,0,wind),X,Y); d=np.exp(-c[...,3]*fog)[...,None]; col=(c[...,0]*k)[...,None]*H(cs[0])+(c[...,1]*amb)[...,None]*H(cs[1]); a=c[...,2:3]; return skyf*(1-a*d)+col*d,c
def ballon(cs,s=1):   # Heißluftballon
    n=16; P=[]; pr=[(.0,1.0)]+[(math.sin(a)*(1-.10*max(0,-math.cos(a))),math.cos(a)*(1 if a<pi/2 else 1.25)) for a in np.linspace(.1,pi*.86,26)]; V=[];F=[];C_=[]; m=96
    for i in range(m):
        a=tau*i/m
        for r,z in pr: w=1-.035*abs(math.cos(a*n/2)); V.append((r*w*math.cos(a),r*w*math.sin(a),z)); C_.append(H(cs[int(((i+.5)/m*n))%len(cs)] if abs(z)>.13 else cs[-1]))
    k=len(pr); F=[(i*k+j,((i+1)%m)*k+j,((i+1)%m)*k+j+1,i*k+j+1) for i in range(m) for j in range(k-1)]; b=obj(meshq(V,F,np.array(C_),mat('cloth','@col',r=.6,sheen=.2,sss=.1))); z=pr[-1][1]; P=[b,box((0,0,z-.62),(.17,.17,.13),mat('matte','#8a5a2a',r=.9,bump=.7,bscale=40),bev=.03),torus((0,0,z-.49),.18,.025,mat('matte','#5a3414'),(0,0,0),32,8),ball((0,0,z-.2),(.06,.06,.13),mat('glow','#ffb02a',em=8))]+[tube([(e*.15,g*.15,z-.5),(e*.33,g*.33,z+.02)],.008,mat('matte','#3a2a1a')) for e in(-1,1) for g in(-1,1)]; o=G(P); o.scale=(s,)*3; return o
@bg('a-clouds',n=84,ms=66,samples=14,scale=.75,glow=.25,crf=2)
def _():
    view((0,-9,0),(0,0,0),45); world('#a8dcff','#e8f6ff','#ffe8d0',.95); sun((-.6,-.45,.55),3.6,'#fff0d0',2)
    for i,(x,y,z,s,cs) in enumerate(((-2.5,-1.5,.65,.92,('#ff3a4a','#ffd23a','#ff3a4a','#ffffff')),(2.7,1,1.25,.86,('#2a8aff','#ffffff','#2ad8c8','#ffffff')),(.65,7,1.5,.85,('#ff8a2a','#ffe04a','#ff4a9a','#ffe04a')),(-6.2,9,2.6,.8,('#8a4aff','#ff9ae0')),(6.6,10,.2,.8,('#3ac85a','#ffe04a')))): g=ballon(cs,s); A(lambda t,g=g,x=x,y=y,z=z,i=i:(setattr(g,'location',(x+.10*sin(t+i*.3),y,z+.16*sin(t+i*.23))),setattr(g,'rotation_euler',(.03*sin(t+i*.4),.035*sin(t+i*.13),i+.12*sin(t+i*.5)))))
    haze('#a8dcff',.014,8)
def wolkbg(X,Y,t):
    sk=lg(Y,[(-1,'#1a5ab8'),(-.4,'#3a86dc'),(-.12,'#b8dcf8'),(.0,'#ffe4c8'),(.10,'#c0e6ff'),(.4,'#5ab4ff'),(1,'#1a6ae0')]); r=np.hypot(X+1.05,Y-.62); sk=sk+(np.exp(-(r/.12)**1.3)*2.2+np.exp(-(r/.6))*.45)[...,None]*H('#fff2c8'); im,c=wolken(X,Y,t,(-.75,.30,.45),-.05,1.45,-1.6,.65,.045,.52,2,7.5,48,24,5,1.25,('#fff2dc','#7fa8e8'),sk,.026,1.5,.60); return im
REG['bg:a-clouds'].update(bg=wolkbg,post=lambda o,X,Y,t:vogel(o,X,Y,t))
def vogel(o,X,Y,t):
    P=[]
    for i in range(7): u=(t+.1)%1; x=-2.2+4.4*u-.07*abs(i-3)*1.0; y=.22+.13*(i-3)*.42+.05*sin(t)+.012*sin(2*t+i*.2); s=.032; f=.5*sin(8*t+i*.17); P+=[[(x,y),(x-s*.5,y+s*(.35+f*.6)),(x-s*1.5,y+s*(.2+f*1.1)),(x-s*.45,y+s*(.15+f*.5))],[(x,y),(x+s*.5,y+s*(.35+f*.6)),(x+s*1.3,y+s*(.2+f*1.1)),(x+s*.5,y+s*(.15+f*.5))],[(x-s*.4,y+.0),(x,y+s*.13),(x+s*.5,y),(x,y-s*.13)]]
    ovl(o,H('#2a3a5a'),poly(X,P,3)*.85)
@bg('a-storm',n=80,ms=60,static=True,ss=48,glow=.4,thr=1.0,crf=2)
def _():   # Leuchtturm im Sturm
    view((0,-7,1.35),(0,3,2.25),52); world('#5a6a9a','#3a3a6a','#0a0c1a',.55); sun((.4,.6,.6),1.4,'#a8b8ff',5); area((-6,-3,4),e=900,size=4,col='#a8b4ff',target=(3,1.5,2)); q=np.random.default_rng(3)
    def fd(P): return .42*fx.fbm(P[...,0]*.8+40,P[...,1]*.8+40,P[...,2]*1.1+40,(64,64,64),6,4,True)-.32
    blob([E((3.2,2.2,-.7),(2.6,2.2,1.55),'#2a2a38'),E((1.6,1.4,-1.0),(1.5,1.2,.95),'#24242f'),E((5.2,2.5,-.2),(1.8,2,1.7),'#2a2a38'),E((.4,1.0,-1.15),(.6,.5,.65),'#20202a')],('matte',dict(r=.55,bump=.8,bscale=3,coat=.5)),k=.6,res=.06,disp=fd); wh=mat('matte','#e8e4e0',r=.6,bump=.15); rd=mat('matte','#c8222e',r=.55); T=[]; z0=.75
    for i in range(6): a,b=i/6,(i+1)/6; r=lambda u:.46-.17*u; T.append(lathe([(r(a),2.6*a),(r(b),2.6*b)],rd if i%2 else wh,seg=40))
    dk=mat('gloss','#1a1a24',r=.3); T+=[cyl((0,0,2.64),.42,.08,dk),torus((0,0,2.86),.40,.014,dk,(0,0,0)),cyl((0,0,2.95),.21,.52,mat('glass','#ffe8b0',tr=.9,em=.6),bev=0),ball((0,0,2.92),.13,mat('glow','#fff0b0',em=16)),lathe([(.30,3.2),(.27,3.26),(.12,3.44),(.03,3.52),(.012,3.8)],rd,seg=32)]+[tube([(.40*math.cos(a),.40*math.sin(a),2.66),(.40*math.cos(a),.40*math.sin(a),2.87)],.01,dk) for a in np.linspace(0,tau,12,endpoint=False)]+[box((-.02,-.42+.05*z,z),(.05,.04,.09),mat('glow','#ffb84a',em=5),bev=.01) for z in(.75,1.6)]+[box((0,-.47,.2),(.1,.03,.2),mat('matte','#3a1a10'),bev=.02)]; g=G(T); g.location=(2.95,1.9,z0); lamp((2.95,1.6,z0+2.95),50,.2,'#ffd88a'); P=[box((0,0,.28),(.5,.36,.28),wh,bev=.02),addo('d',pymesh([(-.58,-.44,.54),(.58,-.44,.54),(.58,.44,.54),(-.58,.44,.54),(-.58,0,.9),(.58,0,.9)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)]),rd,smooth_=False),box((-.2,-.37,.28),(.09,.02,.1),mat('glow','#ffb84a',em=5),bev=.01),box((.22,-.37,.28),(.09,.02,.1),mat('glow','#ffb84a',em=5),bev=.01),box((.35,.1,.9),(.06,.06,.16),mat('matte','#4a3a3a'))]; h=G(P); h.location=(4.15,2.0,1.02); h.rotation_euler=(0,0,-.12); kit.LH=(2.95,1.9,z0+2.92); haze('#2a2c4a',.012,8)
SW=waves(38,5.2,.12,.019,1.25,.6,5,(1,5))
FL=((.12,-.75,.62,.05,1),(.17,-.75,.62,.04,1),(.44,.32,.75,.05,2),(.63,-1.25,.7,.05,3),(.67,-1.25,.7,.05,3),(.86,-.2,.8,.05,4))
def stormbg(X,Y,t):
    f=kit.CAM['f']; pit=math.atan((2.25-1.35)/10); fl=[(pulse(t,a,w),x,y,s) for a,x,y,w,s in FL]; F_=sum(v[0] for v in fl)
    sk=lg(Y,[(-.25,'#6a6a9a'),(.05,'#34386a'),(1,'#0c0e26')]); im,c=wolken(X,Y,t,(.3,.6,.6),pit,1.35,3.2,6.6,.20,.30,2,2.6,30,34,9,f,('#8a90c8','#2a2e58'),sk,.022,.8,.75,0.); d=c[...,2]
    for v,x,y,s in fl:
        if v<.02: continue
        r=np.hypot(X-x,(Y-y)*1.3); im+=(np.exp(-(r/.55)**1.3)*v*(.25+1.5*c[...,0]+.6*d))[...,None]*H('#b8b0ff')*1.4; rg=np.random.default_rng(s*7); y1=-.22; P=bolt((x,y+.42),(x+rg.uniform(-.12,.16),y1),rg,.17,7); b=draw_line(X,Y,P,.0042)*5+draw_line(X,Y,P,.028,1.1)*.55
        for k in(18,40,66,90): Q=bolt(P[k],P[k]+np.array((rg.uniform(-.32,.32),-rg.uniform(.12,.34))),rg,.22,5); b+=draw_line(X,Y,Q,.0026)*2.6+draw_line(X,Y,Q,.015,1.1)*.25
        im+=(b*v)[...,None]*H('#dcd4ff')
    def sky(x,y,z): return fx.ramp(z,[(0,'#5a5e90'),(.3,'#30346a'),(1,'#12142e')])*(1+F_*1.3)
    sv=np.array((-.12,.95,.22)); se,w,s=seashade(X,Y,t,SW,1.35,pit,f,sky,sv/np.linalg.norm(sv),'#06101f','#1a4a5a','#c8c8ff',70,'#3a3e68',.022,90,.04+F_*.22,1.1,4); return np.where(w[...,None],se,im)
def stormpost(o,X,Y,t):
    x,y,_=proj([kit.LH]); x,y=x[0],y[0]; F_=sum(pulse(t,a,w) for a,_,_,w,_ in FL); o['c']=o['c']*(1+.9*F_)+o['a']*H('#8a8ae0')*.10*F_; b=np.zeros(X.shape); hz=.75+.8*fx.fbm(X*2+20,Y*2+20,t*2,(64,64,2),4,3)
    for k in(0,.5): 
        an=tau*(t+k); cx,sy=math.cos(an),math.sin(an); dx,dy=X-x,Y-y; dr=1 if cx>=0 else -1; el=.05*sy; al=(dx*dr); ac=dy-dx*el*dr; wd=.012+.085*np.maximum(al,0)*(1+.9*abs(sy)); L=max(.05,abs(cx))*2.8; b+=np.exp(-(ac/wd)**2)*(al>0)*np.exp(-np.maximum(al,0)/L*1.6)*(.30+.35*abs(sy))*hz; b+=np.exp(-(np.hypot(dx,dy)/(.10+.32*max(0,-sy)**6))**1.4)*max(0,-sy)**8*1.6
    o['add']=o['add']+b[...,None]*H('#ffe8a8'); o['add']+=(fx.dot(X,Y,x,y,.05)*1.4)[...,None]*H('#fff0c0'); from bg_city import rainpost; rainpost(o,X+Y*.32,Y,t,.75)
    g=np.random.default_rng(4); a=np.zeros_like(o['c']); px,py,_=proj([(.3,.6,-.2),(1.3,.1,-.1),(2.4,-.2,.0)])
    for i in range(3): u=((t*2+i*.33)%1); n=70; ang=g.uniform(.5,2.7,n); v=g.uniform(.12,.5,n); xx=px[i]+np.cos(ang)*v*u*1.1+g.normal(0,.05,n); yy=py[i]-.12+np.sin(ang)*v*u*2.1-1.5*u*u*.5; splat(a,X,Y,xx,yy,g.uniform(.003,.011,n)*(1+u),np.ones((n,3))*.2*max(0,1-u)*min(1,u*8),2.0)
    o['add']+=a*H('#d8e4ff')
REG['bg:a-storm'].update(bg=stormbg,post=stormpost)
# ---------- Zuckerwelt ----------
def puff(loc,s,cs,seed,n=9,flatb=.5):
    q=np.random.default_rng(seed); P=[]
    for i in range(n): a=q.uniform(-1,1); r=q.uniform(.34,.6)*(1.05-.5*abs(a)); P.append(E((a*1.25,q.uniform(-.35,.35),r*.62+q.uniform(-.04,.10)),(r,r*.92,r*.88),cs[i%len(cs)]))
    o=blob(P,('matte',dict(r=1,sss=.55)),k=.22,res=.045,disp=lambda Q:.17*np.abs(fx.fbm(Q[...,0]*2.6+40,Q[...,1]*2.6+40,Q[...,2]*2.6+40,(64,64,64),4,seed)),ksoft=.12); o.location=loc; o.scale=(s,s,s); return o
def lolli(loc,s,cs,rz=0,sp=5):
    m=140; V=[];F=[];C_=[]; rr=np.linspace(0,1,26)
    for r in rr:
        for i in range(m): a=tau*i/m; th=.17*math.sqrt(max(0,1-r**5)); V+=[(r*math.cos(a),-th,r*math.sin(a))]; k=(a/tau*2+r*1.6)%1; C_.append(np.array(H(cs[int(k*len(cs))%len(cs)])))
    F=[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(25) for i in range(m)]; a=obj(meshq(V,F,np.array(C_),mat('gloss','@col',r=.1,coat=1,sss=.15))); b=a.copy(); link(b); b.scale=(1,-1,1); g=G([a,b,cyl((0,0,-1.9),.065,2.1,mat('gloss','#fff8f0'))]); g.location=loc; g.scale=(s,)*3; g.rotation_euler=(0,.0,math.radians(rz)); return g
def stock(loc,s,ry=0,cs=('#ff2a4a','#ffffff')):   # Zuckerstange
    p=[(0,0,u*2.2) for u in np.linspace(0,1,30)]+[(.45-.45*math.cos(a),0,2.2+.45*math.sin(a)) for a in np.linspace(0,pi*1.08,26)][1:]; p=np.array(p); m=22; V=[];C_=[]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    for i in range(len(p)):
        d=p[min(i+1,len(p)-1)]-p[max(i-1,0)]; d/=np.linalg.norm(d); n1=np.array((0,1.,0)); n2=np.cross(d,n1)
        for j in range(m): a=tau*j/m; V.append(p[i]+.15*(math.cos(a)*n1+math.sin(a)*n2)); C_.append(np.array(H(cs[int(((L[i]*1.5+a/tau)%1)*2)])))
    o=obj(meshq(V,[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(len(p)-1) for j in range(m)],np.array(C_),mat('gloss','@col',r=.1,coat=1)),loc,(0,ry,0),s); return o
def baer(loc,s,c,rz=0):
    m=('jelly',dict(tr=.72,sss=.5,r=.08,coat=1,em=.12)); o=blob([E((0,0,.52),(.36,.28,.44),c),E((0,-.04,1.12),(.32,.28,.29),c),E((-.23,0,1.36),.115,c),E((.23,0,1.36),.115,c),E((-.3,-.17,.66),(.12,.2,.13),c),E((.3,-.17,.66),(.12,.2,.13),c),E((-.2,-.2,.13),(.15,.24,.15),c),E((.2,-.2,.13),(.15,.24,.15),c),E((0,-.28,1.05),(.12,.09,.09),c)],m,k=.10,res=.03); e=[ball((x*.11,-.28,1.18),.035,mat('gloss','#3a0a1a')) for x in(-1,1)]; g=G([o,*e]); g.location=loc; g.scale=(s,)*3; g.rotation_euler=(0,0,math.radians(rz)); return g
@bg('a-candy',n=80,ms=66,static=True,ss=72,glow=.3,thr=1.05,samples=14)
def _():
    view((0,-8,1.9),(0,3,2.05),46); world('#ffe0f4','#ffc0e8','#c89aff',1.0); sun((-.5,-.55,.65),2.8,'#fff0e0',4); area((5,4,4),e=420,size=4,col='#8ad8ff',target=(0,2,1)); q=np.random.default_rng(6); pk=('#ff9ad0','#ffb8e0','#ffc8ea'); bl=('#9ad8ff','#b8e4ff','#c8f0ff'); vi=('#d0a8ff','#e0c0ff'); wt=('#fff4fa','#ffe0f0')
    for i,(x,y,z,s,c) in enumerate(((-3.6,.2,-.5,1.7,pk),(3.7,.3,-.55,1.75,bl),(-.1,-1.6,-1.05,1.5,wt),(-1.9,-2.2,-1.0,1.2,bl),(2.1,-2.1,-1.0,1.25,pk),(0,2.6,-.75,2.2,pk),(-5.4,3.6,-.3,2.2,vi),(5.6,4,-.3,2.2,pk),(-2.4,5.2,-.4,2.1,bl),(2.8,5.6,-.4,2.2,vi),(0,8.5,-.5,2.6,wt),(-6.5,8.5,.0,2.8,pk),(6.8,9,.0,2.8,bl),(-3.4,11.5,.1,2.6,wt),(3.6,12,.2,2.8,pk),(0,14,.2,3,vi),(-9.5,13,.6,3.2,bl),(9.5,13.5,.6,3.2,wt))): puff((x,y,z),s,c,i+1,9 if i<12 else 7)
    lolli((-3.3,.5,2.55),.92,('#ff3a7a','#ffffff','#ff3a7a','#ffd84a'),14); lolli((3.5,.9,2.8),1.0,('#3ac8ff','#ffffff','#8a5aff','#ffffff'),-14); lolli((-1.75,3.6,2.05),.62,('#5ae06a','#ffffff','#ffe04a','#ffffff'),6); lolli((5.6,4.4,3.0),.85,('#ff8a2a','#ffffff','#ff4a9a','#ffffff'),-10); stock((-4.75,1.4,.2),1.15,-8); stock((1.65,3.2,-.1),.85,10,('#3ac86a','#ffffff')); stock((-5.9,4.9,.5),1.2,6,('#ff5ad8','#ffffff')); baer((-1.25,-1.1,-.12),.72,'#ff2a4a',12); baer((.0,-.6,-.22),.72,'#ffc81a',0); baer((1.25,-1.0,-.12),.72,'#2ad85a',-14)
    for k,c in enumerate(('#ff5a7a','#ff9a4a','#ffe04a','#5ae07a','#4ab8ff','#a07aff')): R=7.4-.34*k; tube([(R*math.cos(a),17,-.6+R*.86*math.sin(a)) for a in np.linspace(.02,pi-.02,60)],.17,mat('vinyl',c,r=.4,sss=.2,em=.12))
    D=[]; 
    def bonbon(c,c2): r=mat('gloss',c,r=.1,coat=1); f=[addo('fl',pymesh([(0,0,0)]+[(e*(.34),.24*math.cos(tau*i/14),.24*math.sin(tau*i/14)) if i%2 else (e*.26,.18*math.cos(tau*i/14),.18*math.sin(tau*i/14)) for i in range(14)],[(0,1+i,1+(i+1)%14) for i in range(14)]),mat('gloss',c2,r=.15),(e*.24,0,0),smooth_=False) for e in(-1,1)]; return G([ball((0,0,0),(.27,.24,.24),r),torus((0,0,0),.235,.03,mat('gloss',c2),(0,90,0),48,10),*f])
    def macaron(c): return G([lathe([(0,.16),(.2,.15),(.31,.08),(.32,.03),(.30,.02)],mat('vinyl',c,r=.6),seg=40),lathe([(0,-.16),(.2,-.15),(.31,-.08),(.32,-.03),(.30,-.02)],mat('vinyl',c,r=.6),seg=40),cyl((0,0,0),.285,.06,mat('vinyl','#fff0e8'))])
    def donut(c): return G([torus((0,0,-.02),.27,.13,mat('vinyl','#e8a860',r=.6),(0,0,0)),torus((0,0,.025),.27,.128,mat('gloss',c,r=.1,coat=1),(0,0,0))]+[cyl((.27*math.cos(a)+.05*math.cos(a*5),.27*math.sin(a)+.05*math.sin(a*7),.155),.011,.06,mat('vinyl',('#ffffff','#ffe04a','#4ad8ff','#8aff6a')[i%4]),(90,0,i*77),bev=0,seg=8) for i,a in enumerate(np.linspace(0,tau,20,endpoint=False))])
    for i,(g,x,y,z,s) in enumerate(((bonbon('#ff3a7a','#ffd0e8'),-1.7,0,3.35,1.0),(donut('#ff7ac0'),.55,.5,3.6,1.15),(macaron('#8ae0c0'),2.05,-.5,3.1,.95),(bonbon('#4a9aff','#d0ecff'),2.0,3,4.4,1.0),(macaron('#c89aff'),-2.6,2.6,4.35,1.1),(donut('#6a3a24'),-4.4,3,4.5,1.1),(bonbon('#ffc02a','#fff0b0'),4.6,1.8,4.55,1.0),(macaron('#ff9ab0'),-.6,3.8,4.75,1.0))):
        g.scale=(s,)*3; dyn(g); m=(-1)**i; A(lambda t,g=g,x=x,y=y,z=z,i=i,m=m:(setattr(g,'location',(x,y,z+.13*sin(t+i*.29))),setattr(g,'rotation_euler',(1.0+.25*sin(t+i*.2),.3*sin(t+i*.4),i+.6*sin(t+i*.17)))))
    haze('#ffc8ea',.022,9)
def candybg(X,Y,t): im=lg(Y,[(-.4,'#ffd8ec'),(.05,'#ffb8e4'),(.5,'#c8a8ff'),(1,'#8ab8ff')]); n=fx.fbm(X*.9+20,Y*2.4+20,t*1,(64,64,1),5,7); im=im+(smooth(.02,.4,n)*.5)[...,None]*(H('#ffffff')-im*.6); q=np.random.default_rng(2); [splat(im,X,Y,q.uniform(-1.8,1.8),q.uniform(.1,1),.009,H('#ffffff')*1.4*max(0,sin(t+q.random())),1.0) for _ in range(26)]; return im
def candypost(o,X,Y,t): x,y,u,g=fall(80,5,t,.15,(1,2),(-1.9,1.9),.05,(1,2)); ph=g.random(80); flat(o['c'],X,Y,x,y,g.uniform(.011,.018,80),tau*(ph+t*g.choice((-1,1),80)),0,pal(('#ff4a8a','#ffe04a','#4ad8ff','#8aff6a','#ffffff','#b06aff'),np.arange(80)),1,.25,.95,2.6,o=o)
REG['bg:a-candy'].update(bg=candybg,post=candypost)
# ---------- Level-Hintergründe ----------
@bg('lv-crystal',n=84,ms=64,static=True,ss=80,glow=.4,thr=.95,crf=0)
def _():
    view((0,-6.5,1.5),(0,4,1.95),54); world('#3a3aa8','#3a2a80','#120a2a',.6); q=np.random.default_rng(9); bk=mat('matte','#2a2448',r=.7,noise='#3f3470',nscale=1.2,bump=.7,bscale=3,coat=.2)
    th=np.linspace(-.12,1.12,260)*pi; y=np.linspace(-7,24,320); TH,Y_=np.meshgrid(th,y,indexing='ij'); R=1-.0*TH; d=nz(np.cos(TH)*2.6,Y_*.38,1,6,3,True)*1.15+.5*nz(np.cos(TH)*5,Y_*.9+np.sin(TH)*4,1,4,8); rx=5.6-d*1.5-1.6*smooth(8,22,Y_); rz=5.0-d*1.4-1.2*smooth(8,22,Y_); obj(meshq(np.stack([rx*np.cos(TH),Y_,rz*np.sin(TH)-.2],-1).reshape(-1,3),gridf(320,260),None,bk)); X_,Z_=np.meshgrid(np.linspace(-7,7,120),np.linspace(-1,7,90),indexing='ij'); obj(meshq(np.stack([X_,21-1.8*nz(X_,Z_,.4,5,5,True),Z_],-1).reshape(-1,3),gridf(90,120),None,bk)); addo('w',meshq([(-9,-9,-.08),(9,-9,-.08),(9,26,-.08),(-9,26,-.08)],[(0,1,2,3)]),mat('gloss','#0c1a4a',r=.02,coat=0,bump=.08,bscale=1.4))
    CR=[('#b04aff','#ff8aff'),('#2ab8ff','#a0f0ff'),('#ff3aa8','#ffb0e0'),('#3affd8','#c0fff4')]; kit.KP=[]
    def bueschel(x,y,z,s,ci,n=9,up=1):
        c,c2=CR[ci]
        for i in range(n): a=q.uniform(0,tau); ti=q.uniform(4,38)*(i>0); L=s*q.uniform(.55,1.0)*(1.35 if i==0 else .9-.012*ti); r=L*q.uniform(.12,.17); d_=Vector((math.sin(math.radians(ti))*math.cos(a),math.sin(math.radians(ti))*math.sin(a),math.cos(math.radians(ti))*up)); m=mat('glass',c,r=.03,tr=.72,ior=1.5,em=.1 if i%3 else .34,coat=.8); o=gem((x+d_.x*.1,y+d_.y*.1,z-.05*up),r,L,m,seg=6,tip=q.uniform(.2,.34)); o.rotation_euler=(d_.to_track_quat('Z','Y')@Euler((0,0,q.uniform(0,1))).to_quaternion()).to_euler(); 
        l_=lamp((x,y-.25*s,z+up*.35*s),13*s*s,.15,c2); l_.visible_glossy=False; kit.KP.append((x,y,z+up*.5*s,s,c2))
    for a in((-3.0,-1.0,-.1,1.75,0,10),(3.1,-.8,-.1,1.9,1,11),(-1.9,-2.3,-.1,.75,1,7),(2.05,-2.4,-.1,.7,2,7),(-3.7,2.0,.1,2.6,2,11),(3.9,2.4,.1,2.5,0,11),(-2.1,3.4,-.1,1.1,3,8),(1.9,3.8,-.1,1.2,3,8),(-3.4,6.5,.1,3.0,1,11),(3.3,7,.1,3.2,2,11),(-4.3,.2,.2,2.6,0,9),(4.5,.2,.2,2.7,3,9),(-1.0,5.2,-.1,.8,0,7),(.95,6.2,-.1,.9,1,7),(-2.6,9,-.1,2.2,2,9),(2.6,9.4,-.1,2.3,0,9),(0,14.5,-.1,4.6,1,14),(-1.8,11.5,-.1,1.6,0,8),(1.9,11,-.1,1.5,0,8)): bueschel(*a[:5],n=a[5])
    def dk(h,yy): i,j=int((h+.12)/1.24*259),int((yy+7)/31*319); return rx[i,j]*math.cos(h*pi),rz[i,j]*math.sin(h*pi)-.2
    for h,yy,s,ci in((.68,1.2,1.7,1),(.34,1.8,1.8,0),(.53,4.0,1.7,2),(.22,2.6,1.5,3),(.79,3.6,1.6,0),(.44,7.5,2.0,1),(.62,8.5,1.9,3),(.50,12,2.2,0)): xx,zz=dk(h,yy); bueschel(xx,yy,zz+.12,s,ci,n=9,up=-1)
    for o in kit.SC.objects:
        if o.type=='LIGHT': o.visible_glossy=False
    lamp((0,17,3.2),1300,.6,'#8ae0ff').visible_glossy=False; lamp((0,3,3),130,1,'#b08aff').visible_glossy=False; haze('#2a2a8a',.022,7)
def krispost(o,X,Y,t):
    a=np.zeros_like(o['c']); P=kit.KP; x,y,z=proj([p[:3] for p in P])
    for i,p in enumerate(P): k=.5+.5*sin(t*(1+i%2)+i*.37); splat(a,X,Y,x[i],y[i],1.05*p[3]/z[i],H(p[4])*(.015+.075*k)); a+=(fx.glint(X,Y,x[i]+.06*math.sin(i*3),y[i]+.07*p[3]*math.cos(i),.12)*max(0,sin(2*t+i*.31))**6*1.3)[...,None]*H(p[4])
    o['add']=o['add']+a+(shafts(X,Y,t,.05,1.7,4,14,1.7)*.22)[...,None]*H('#7f92ff'); m=np.exp(-((Y+.18)/.10)**2)*(.5+.7*fx.fbm(X*1.6+20,Y*5+20,t*2,(64,64,2),4,6))*.30; ovl(o,H('#7a8aff')*.7,np.clip(m,0,.6)); o['add']+=fx.parts(X,Y,t,80,7,(.05,1),(.002,.007),('#c8f0ff','#ffb0ff','#b0a0ff'),.09,((-1.8,1.8),(-1.05,1.1)),1.5,1.0,2)
REG['bg:lv-crystal'].update(post=krispost)
@bg('lv-storm',n=84,ms=60,static=True,ss=64,glow=.5,thr=.95,crf=2)
def _():   # Tempel der Götter
    view((0,-9,1.0),(0,2,2.15),50); world('#ffb070','#8a5ab8','#2a1450',.42); sun((0,.85,.5),3.4,'#ffc070',3); area((-6,-6,5),e=460,size=4,col='#b8a0ff',target=(0,1,1)); area((5,-5,3),e=420,size=3,col='#ffb080',target=(0,1,1)); q=np.random.default_rng(5); mb=mat('vinyl','#f4e8d8',r=.35,sss=.1,coat=.15,bump=.06); go=mat('gold','#ffc84a',r=.2); 
    blob([E((0,1.5,-.55),(3.1,2.3,.55),'#6a5a6a'),E((0,1.5,-1.3),(2.1,1.6,.9),'#4a3f58'),E((.2,1.5,-2.2),(1.0,.8,1.0),'#3a3050'),E((-.9,1.5,-1.9),(.7,.6,.8),'#40365a'),E((1.3,1.7,-1.8),(.6,.6,.7),'#40365a')],('matte',dict(r=.85,bump=.7,bscale=3)),k=.4,res=.05,disp=lambda P:.34*fx.fbm(P[...,0]*1.1+40,P[...,1]*1.1+40,P[...,2]*.7+40,(64,64,64),5,3,True)*(P[...,2]<-.2)-.12)
    for i in range(7): box((0,1.3-.0*i,-.02+.13*i),(2.55-.17*i,1.9-.15*i,.07),mb,bev=.02)
    z=.92; 
    def saeule(x,y,h=1.75,r=.135): return [lathe([(r*(1.05-.16*u),z+.1+u*(h-.2)) for u in np.linspace(0,1,8)],mb,(x,y,0),seg=60,wob=lambda a,zz:1-.05*abs(math.cos(a*8))),box((x,y,z+.05),(r*1.35,r*1.35,.05),mb,bev=.015),lathe([(r*.9,z+h-.12),(r*1.35,z+h-.02),(r*1.35,z+h+.02)],go,(x,y,0),seg=32),box((x,y,z+h+.03),(r*1.4,r*1.4,.035),mb,bev=.01)]
    for i in range(6): x=-1.35+2.7*i/5; saeule(x,.35); saeule(x,2.35)
    for y in(1.0,1.7): saeule(-1.35,y); saeule(1.35,y)
    box((0,1.35,z+1.92),(1.58,1.22,.12),mb,bev=.02); box((0,1.35,z+2.06),(1.66,1.3,.035),go,bev=.01); plate([(-1.62,0),(1.62,0),(0,.62)],2.5,mb,(0,1.35,z+2.1),(90,0,0),bev=.02); plate([(-1.72,0),(-1.56,0),(0,.60),(1.56,0),(1.72,0),(0,.72)],.08,go,(0,.07,z+2.09),(90,0,0),bev=.01); plate([(-.05,.02),(.20,.26),(.06,.26),(.16,.50),(-.13,.20),(.0,.20),(-.12,.02)][::-1],.05,mat('glow','#ffe07a',em=6),(0,.02,z+2.12),(90,0,0),bev=.005); ball((0,1.4,z+1.0),.34,mat('glow','#ffd86a',em=5)); lamp((0,1.0,z+1.0),150,.3,'#ffc04a'); lamp((0,-.3,1.4),46,.3,'#ffb84a')
    for x in(-1.95,1.95):   # Feuerschalen
        lathe([(.10,0),(.05,.1),(.05,.5),(.16,.62),(.24,.78),(.20,.78),(.05,.66)],go,(x,-.35,.30),seg=32); lamp((x,-.5,1.35),34,.12,'#ff9a3a')
    for i in range(20): a=q.uniform(0,tau); R=q.uniform(3.4,7); s=q.uniform(.07,.42); zz=q.uniform(-2.2,3.4); 
    for i,(x,y,zz,s) in enumerate(((-4.3,1,.9,.5),(4.5,1.6,1.5,.55),(-3.6,-1.6,-1.2,.34),(3.5,-1.8,-1.0,.36),(-5.6,4,3.2,.7),(5.8,4.5,-.6,.8),(-2.6,.6,-2.0,.25),(2.9,.2,-2.2,.28),(5.2,3,3.9,.4),(-4.9,2,-1.5,.4),(3.9,0,3.1,.2),(-3.7,0,2.7,.22))): o=blob([E((0,0,0),(s*1.15,s,s*.75),'#6a5a74'),E((.1*s,0,-.5*s),(s*.6,s*.55,s*.8),'#4a3f60')],('matte',dict(r=.85,bump=.6,bscale=4)),k=.2*s,res=.07*s+.015,disp=lambda P:.35*s*fx.fbm(P[...,0]*2/s+40,P[...,1]*2/s+40,P[...,2]*2/s+40,(64,64,64),4,i)); o.location=(x,y,zz); dyn(o); A(lambda t,o=o,zz=zz,i=i:(setattr(o.location,'z',zz+.12*sin(t+i*.31)),setattr(o,'rotation_euler',(.05*sin(t+i*.2),.06*sin(t+i*.5),i))))
    kit.BO=proj([(-1.95,-.35,1.1),(1.95,-.35,1.1),(0,1.4,z+1.0),(0,.0,z+2.8)]); haze('#c07a8a',.010,9)
GF=((.10,-1.15,.05,1),(.14,-1.15,.04,1),(.33,1.05,.05,2),(.52,-.55,.05,3),(.70,1.4,.05,4),(.74,1.4,.04,4),(.90,.62,.05,5))
def gotbg(X,Y,t):   # Wolkenwirbel mit goldenem Auge
    cx,cy=0,.52; x,y=X-cx,(Y-cy)*1.7; r=np.hypot(x,y)+1e-4; a=np.arctan2(y,x)/tau; lr=np.log(r+.12); ph=a+lr*.42; bl=lambda fn:(lambda w:(fn(((t)%1)-.5)*w+fn(((t+.5)%1)-.5)*(1-w))/math.sqrt(w*w+(1-w)**2))(.5-.5*cos(t)); n=bl(lambda p:fx.fbm(((ph*8-p*2.4)%8),lr*3.2+40+.35*p,t*2,(8,64,2),6,5)); m=bl(lambda p:fx.fbm(((ph*5-p*1.5)%5),lr*2.1+30,t*1+.3,(5,64,1),5,9)); d=np.clip(.55+1.15*n+.5*m,0,1.4); n2=bl(lambda p:fx.fbm((((a+.012)+(lr+.05)*.42)*8-p*2.4)%8,(lr+.05)*3.2+40+.35*p,t*2,(8,64,2),5,5)); li=np.clip(.5+(n-n2)*4.2,0,1.6); gl=np.exp(-(r/.52)**1.2); im=fx.ramp(d,[(0,'#1a0c3a'),(.45,'#5a2a7a'),(.8,'#c05a7a'),(1.2,'#ffb070')])*(.42+.75*li)[...,None]*(.55+.9*np.exp(-r*.8))[...,None]; im+=(gl*1.35)[...,None]*H('#ffc060')+(np.exp(-(r/.2)**1.4)*1.5)[...,None]*H('#fff0c0'); im=im*(1-.45*smooth(-.35,-1,Y))[...,None]
    for at,x0,w,s in GF:
        v=pulse(t,at,w)
        if v<.02: continue
        rg=np.random.default_rng(s*5); P=bolt((x0*.55,.98),(x0+rg.uniform(-.1,.1),-1.05),rg,.13,7); b=draw_line(X,Y,P,.0050)*5+draw_line(X,Y,P,.035,1.1)*.6
        for k in(22,48,80,104): Q=bolt(P[k],P[k]+np.array((rg.uniform(-.4,.4),-rg.uniform(.15,.4))),rg,.2,5); b+=draw_line(X,Y,Q,.003)*2.8+draw_line(X,Y,Q,.018,1.1)*.3
        im+=(b*v)[...,None]*H('#ffe0a0' if s%2 else '#d8b8ff')+(np.exp(-(np.abs(X-x0*.8)/.5)**1.4)*v*(.25+.6*li))[...,None]*H('#e0b0ff')*.8
    return im
def gotpost(o,X,Y,t):
    F_=sum(pulse(t,a,w) for a,_,w,_ in GF); o['c']=o['c']*(1+.55*F_); s=shafts(X,Y,t,0,.62,6,16,1.5)*.45; o['add']=o['add']+(s*(1-.5*o['a'][...,0]))[...,None]*H('#ffd080'); x,y,_=kit.BO
    for i in range(2): k=(X-x[i])/.10; v=(Y-y[i])/.10; f=fx.fire(k,v,t,2.2,3,i); d=np.clip(1.15-np.abs(k)*1.15*(1+.7*np.clip(v,0,3))-.42*v+f*1.15,0,1.3)*smooth(-.35,.05,v)*(v<4); o['add']+=fx.ramp(np.where(np.abs(k)<3,d,0),fx.FIRE)*1.1
    o['add']+=(np.exp(-(np.hypot(X-x[2],(Y-y[2])*1.1)/.16)**1.3)*(.42+.12*sin(2*t)))[...,None]*H('#ffc860'); m=np.clip(.35+1.2*fx.fbm(X*1.1+20-0*t,Y*3+20,t*2,(64,64,2),5,8),0,1)*smooth(-.55,-1.0,Y)*.9; ovl(o,H('#c88ab0')*.75,m); o['add']+=fx.parts(X,Y,t,80,7,(.1,1),(.002,.007),('#ffd880','#ffb050','#e0b0ff'),.09,((-1.8,1.8),(-1.05,1.1)),1.6,1.0,2)
REG['bg:lv-storm'].update(bg=gotbg,post=gotpost)
@bg('lv-cosmos',n=96,ms=56,crf=2)
def _(X,Y,t):   # Ursprung des Universums
    r=np.hypot(X,Y*1.04)+1e-4; a=np.arctan2(Y,X)/tau; lr=np.log(r+.05); q=np.random.default_rng(5); im=np.zeros((*X.shape,3))+H('#04021a'); sw=a+lr*.10
    ex=lambda s,pa,pr,oc,sd,k:fx.fbm((sw*pa)%pa,(lr*s-t*pr)%pr if 0 else lr*s+pr*8-t*pr,.5+0*r+sd,(pa,pr,64),oc,sd); n1=ex(1.7,6,2,6,3,1); n2=ex(2.6,9,3,6,7,1); n3_=ex(1.2,4,2,5,11,1); fil=np.clip(1-np.abs(n2)*3.4,0,1)**2.2
    e=np.exp(-r*.72)*smooth(.02,.22,r); im+=(np.clip(n1+.22,0,1)*e*2.0)[...,None]*H('#2a1aff')+(np.clip(n2+.10,0,1)*e*2.3)[...,None]*H('#ff2ac8')*smooth(1.2,.1,r)[...,None]+(np.clip(n3_+.05,0,1)*e*1.9)[...,None]*H('#1ad8ff')*smooth(.15,.9,r)[...,None]+(np.clip(n1*n2*7,0,1)*e*1.6)[...,None]*H('#ffb04a'); im+=(fil*e*.9*np.clip(.4+n1*1.5,0,1))[...,None]*H('#ffd8f8'); dk=np.clip(-n1*2.4-.04,0,.85)*smooth(.1,.4,r); im*=(1-dk)[...,None]
    stars(im,X,Y,t,360,6,-1,.65)
    for k,(sp,c) in enumerate(((0,'#8ac8ff'),(.333,'#ffb0f0'),(.666,'#ffe0a0'))): s=(t+sp)%1; R=.05+1.95*s**1.25; w=.016+.075*s; im+=((np.exp(-((r-R)/w)**2)*1.1+np.exp(-np.maximum(R-r,0)/(.16+.3*s))*(r<R)*.16)*(1-s)**1.5*.62*smooth(0,.05,s)*(.7+.6*n2))[...,None]*H(c)
    n=900; aa=q.random(n)*tau; ph=q.random(n); sp=q.integers(1,3,n); sz=q.random(n)**4
    for j in range(16): u=(ph+t*sp)%1-j*.0024; w=u>0; rr=.02+2.0*np.clip(u,0,1)**1.7; x,y=np.cos(aa+rr*.35)*rr,np.sin(aa+rr*.35)*rr; f=np.clip(u*7,0,1)*(1-smooth(.75,1,u))*w*(1-j/16)**1.3*(1 if j==0 else .55); splat(im,X,Y,x,y,(.0014+.0052*sz)*(.35+rr),pal(('#ffffff','#a8d8ff','#ffb8f0','#ffe0a8','#b8a0ff'),np.arange(n))*(f*(.7+2.4*sz))[:,None],1.0 if j==0 else 2.0)
    for i in range(7):   # junge Galaxien treiben nach außen
        u=(i/7+t)%1; an=tau*(i*.381966*1.7+.1); R=.12+1.75*u**1.35; x,y=math.cos(an+.3*u)*R*1.25,math.sin(an+.3*u)*R*.9; s=.03+.17*u; f=min(1,u*6)*(1-smooth(.82,1,np.array(u)).item()); ti,ro=.35+.4*((i*.37)%1),i*1.3; sl=(slice(max(0,int((1-y-s*2)*X.shape[0]/2)),max(0,int((1-y+s*2)*X.shape[0]/2))),slice(max(0,int((x+X.shape[1]/X.shape[0]-s*2)*X.shape[0]/2)),max(0,int((x+X.shape[1]/X.shape[0]+s*2)*X.shape[0]/2)))); xx,yy=X[sl]-x,Y[sl]-y
        if not xx.size: continue
        c_,s_=math.cos(ro),math.sin(ro); uu=(xx*c_+yy*s_)/s; vv=(-xx*s_+yy*c_)/(s*ti); g=np.hypot(uu,vv)+1e-4; ga=np.arctan2(vv,uu); arm=.5+.5*np.cos(2*ga-6.2*np.log(g+.12)-tau*2*t); d=np.exp(-(g/.62)**2)*(arm**2*1.2+.12); c=H(('#5ab8ff','#ff7ad8','#ffb86a','#8a7aff')[i%4]); im[sl]+=((d*1.5*f)[...,None]*c+(np.exp(-(g/.16)**1.3)*1.9*f)[...,None]*H('#fff4e0'))
    b=.9+.1*sin(3*t); ry=np.clip(fx.pn((a*18)%18,0*r+.5,t*3,(18,64,3),4)+.5*fx.pn((a*41)%41,0*r+.5,t*4,(41,64,4),6),0,1); im+=(ry*np.exp(-r*2.0)*1.7*smooth(.0,.08,r))[...,None]*H('#d8d0ff'); im+=(np.exp(-(r/.085)**1.25)*3.4*b+np.exp(-(r/.26)**1.1)*.75)[...,None]*H('#fff0ff')+(np.exp(-(Y/.010)**2)*np.exp(-np.abs(X)*1.25)*1.2*b+np.exp(-(Y/.045)**2)*np.exp(-np.abs(X)*1.7)*.32)[...,None]*H('#a8c0ff')
    return glow(im,.95,.4)
# ---------- Neu ----------
@nb.njit(parallel=True,fastmath=True,cache=True)
def kerr(X,Y,f,inc,roll,cd):   # Lichtstrahlen ums Schwarze Loch: Scheibentreffer (2×) und Austrittsrichtung
    h,w=X.shape; o=np.zeros((h,w,10)); ci,si=math.cos(inc),math.sin(inc); cr,sr=math.cos(roll),math.sin(roll)
    for j in nb.prange(h):
        for i in range(w):
            x0,y0=X[j,i]*cr+Y[j,i]*sr,-X[j,i]*sr+Y[j,i]*cr; L=math.sqrt(x0*x0+y0*y0+f*f); vx,vy,vz=x0/L,f/L,y0/L; vy,vz=vy*ci-vz*si,vy*si+vz*ci; px,py,pz=0.,-cd*ci,-cd*si; hx,hy,hz=py*vz-pz*vy,pz*vx-px*vz,px*vy-py*vx; h2=hx*hx+hy*hy+hz*hz; k=0; dead=0
            for s in range(420):
                r2=px*px+py*py+pz*pz; r=math.sqrt(r2)
                if r<1.02: dead=1; break
                if r>cd*1.6: break
                dt=.045*r if r<6 else .09*r; a=-1.5*h2/(r2*r2*r); vx+=a*px*dt; vy+=a*py*dt; vz+=a*pz*dt; qx,qy,qz=px+vx*dt,py+vy*dt,pz+vz*dt
                if pz*qz<0 and k<2:
                    u=pz/(pz-qz); cx,cy=px+(qx-px)*u,py+(qy-py)*u; R=math.sqrt(cx*cx+cy*cy)
                    if 2.4<R<11.5: o[j,i,k*3]=R; o[j,i,k*3+1]=math.atan2(cy,cx); o[j,i,k*3+2]=(-cy*vx+cx*vy)/R; k+=1
                px,py,pz=qx,qy,qz
            L=math.sqrt(vx*vx+vy*vy+vz*vz); o[j,i,6]=vx/L; o[j,i,7]=vy/L; o[j,i,8]=vz/L; o[j,i,9]=dead
    return o
@bg('k-hole',n=90,ms=60,crf=1)
def _(X,Y,t):   # Schwarzes Loch mit gekrümmtem Licht
    R=once('kr',lambda:kerr(X,Y,1.75,-.13,.16,22.)); d=R[...,6:9]; al,be=np.arctan2(d[...,0],d[...,1])*4,np.arcsin(np.clip(d[...,2],-1,1))*4; sk=once('ks',lambda:(lambda n,m:np.clip(n+.12,0,1)[...,None]*H('#3a2a9a')*.9+np.clip(m+.02,0,1)[...,None]*H('#a02a6a')*.6+H('#03030f'))(fx.fbm(al*.7+20,be*.7+20,0*X+.5,(64,64,64),6,3),fx.fbm(al*.5+30,be*.9+30,0*X+.5,(64,64,64),5,8)))
    def st():
        s=np.zeros((*X.shape,3))
        for f,sd in((9,1),(17,2),(30,3)): u,v=al*f*.5,be*f*.5; i,j=np.floor(u).astype(int),np.floor(v).astype(int); g=np.random.default_rng(sd).random((5,65536)); k=(i*7919+j*104729)&65535; dd=np.hypot(u-i-.2-.6*g[0][k],v-j-.2-.6*g[1][k]); m=g[2][k]; s+=(np.exp(-(dd/(.03+.05*m**6)/(1+f*.02))**2)*(m>.62)*(.4+2.5*m**8))[...,None]*(H('#a8c8ff')*(g[3][k]<.5)[...,None]+H('#ffe0c0')*(g[3][k]>=.5)[...,None])
        return s
    S=once('kst',st); im=(sk+S*(.85+.15*sin(2*t)))*(1-R[...,9:10]); q=0
    for k in(1,0):
        r,ph,v=R[...,k*3],R[...,k*3+1]/tau,R[...,k*3+2]; m=r>0; rr=np.maximum(r,1); tw=ph*1.0-3.4/rr**.55; w=np.stack([fx.fbm(((ph+c)*8-tw*0-t*c2*1.0)%8,rr*1.5+20,.5+0*r+s_,(8,64,64),5,s_) for c,c2,s_ in((0,0,3),)],0)[0]*0
        n=fx.fbm(((ph-t)*7+rr*.55)%7,rr*1.25+20,t*2,(7,64,2),5,4); n2=fx.pn(((ph-t)*3+rr*.2)%3,rr*4.2+20,t*1,(3,64,1),9); ri=.55+.45*np.sin(rr*9+n*3); b=np.clip(.62+1.25*n+.5*n2,0,1.7)*(.75+.25*ri)*smooth(2.5,3.1,r)*smooth(11.4,6.0,r)*(3.0/rr)**1.25; g=np.clip(1+.62*v/np.sqrt(rr/3.0),.25,1.9)**3; c=fx.ramp(np.clip(b*1.25,0,1.4),[(0,'#3a0800',0),(.25,'#c83a0a',.9),(.6,'#ff9a3a',1.6),(1,'#ffe0a8',2.6),(1.4,'#ffffff',3.4)]); a_=np.clip(b*2.4,0,.96)*m; im=im*(1-a_[...,None])+c*(g*m)[...,None]*1.15
    return glow(im,.9,.42)
@bg('k-orbit',n=90,ms=66,crf=1)
def _(X,Y,t):   # Blick aus der Umlaufbahn: Tag-Nacht-Grenze, Städte, Polarlicht
    R=2.6; cx,cy=.35,-2.62; x,y=(X-cx)/R,(Y-cy)/R; r=np.hypot(x,y); in_=r<1; z=np.sqrt(np.clip(1-r*r,0,1)); im=np.zeros((*X.shape,3))+H('#02030c'); stars(im,X,Y,t,700,4,-1,.9); im+=milky(X,Y-.5,t,4,.35,'#3a3ac8','#c86a9a',.45); th=.32; yy=y*math.cos(th)-z*math.sin(th)*-1*-1; zz=y*math.sin(th)+z*math.cos(th); lo,la=np.arctan2(x,zz)/tau*8,np.arcsin(np.clip(yy,-1,1))*3.2; dr=.10*sin(t)
    sx,sy_,sz=.28,.60,-.75; L=x*sx+y*sy_+z*sz; day=smooth(-.06,.24,L); n=fx.fbm(lo*2.0+40,la*2.0+40,0*X+.5,(64,64,64),8,12); land=smooth(.02,.06,n); dt=fx.fbm(lo*6+40,la*6+40,0*X+.5,(64,64,64),5,7); ic=smooth(2.45,2.75,la+dt*.4); s=H('#04204f')*(1-land)[...,None]+mixf('#1f5a2a','#a08a4a',np.clip(.5+dt*2,0,1))*land[...,None]; s=s*(1-ic[...,None])+H('#e8f4ff')*ic[...,None]; w1=fx.fbm(lo*1.4+30+.25*sin(t),la*2.2+30,t*1,(64,64,1),7,21); w2=fx.fbm(lo*3+30+w1*1.5,la*4+30+w1,t*1+.4,(64,64,1),6,25); cl=smooth(.02,.40,w1*.8+w2*.6); hx,hy,hz=sx*.0+.0,0,1; sp=np.clip(x*.38+y*.27+z*.88,0,1)**60*(1-land)*(1-cl); c=(s*(1-cl[...,None]*.92)+H('#ffffff')*.95*cl[...,None])*(day*.85)[...,None]+(sp*day*1.4)[...,None]*H('#fff0d0'); tm=np.exp(-((L-.05)/.085)**2); c+=(tm*(.18+.5*cl))[...,None]*H('#ff7a3a')
    ct=fx.fbm(lo*16+20,la*16+20,0*X+.5,(256,256,64),4,31); cg=np.clip(ct*2.2+.05,0,1)**2*land*smooth(-.02,.30,fx.fbm(lo*3+50,la*3+50,0*X+.5,(64,64,64),3,33)+.08); c+=(cg*(1-day)*(1-.75*cl)*3.4*(.92+.08*sin(5*t)))[...,None]*H('#ffb050'); li=0
    for i in range(6): g=np.random.default_rng(i+3); v=pulse(t,g.random(),.03)+.6*pulse(t,g.random(),.02); px,py=g.uniform(-1.6,.0),g.uniform(-.75,.05); c+=(np.exp(-(np.hypot(X-px,(Y-py)*1.5)/.10)**1.5)*v*cl*(1-day)*2.2)[...,None]*H('#a8b8ff')
    fr=(1-z)**2.6; c+=(fr*(.14+.55*day))[...,None]*H('#3a9aff'); e=smooth(1,.9975,r)[...,None]; im=im*(1-e)+c*e; h=np.maximum(r-1,0); at=smooth(-.35,.6,(x*sx+y*sy_)/np.maximum(r,1e-3)); im+=((np.exp(-h/.011)*1.1+np.exp(-h/.035)*.35)*(.10+1.35*at)*(1-e[...,0]))[...,None]*H('#5ab4ff')
    ag=np.arctan2(x,y); v=fx.pn(ag*7+20,0*X+.5,t*2,(64,64,2),5); k=np.exp(-((ag+.34)/.24)**2)*(1-day if 0 else 1)*(.45+.9*np.clip(v+.3,0,1)); ray=.65+.6*fx.pn(ag*60+20,0*X+.5,t*4,(256,64,4),9); hh=(r-1.004); im+=(k*ray*np.where(hh>0,np.exp(-hh/.026),np.exp(hh/.006))*1.5)[...,None]*fx.ramp(np.clip(hh/.07,0,1),[(0,'#2aff8a'),(.5,'#3affc8'),(1,'#c83aff')])
    a0=.36; px,py=cx+R*1.002*math.sin(a0),cy+R*1.002*math.cos(a0); d=np.hypot(X-px,Y-py); im+=(np.exp(-(d/.055)**1.2)*3.2+np.exp(-(d/.35)**1.0)*.6)[...,None]*H('#fff0d8')+(fx.glint(X,Y,px,py,.42)*1.5)[...,None]*H('#cfe4ff')
    for i,(k_,s_,c_) in enumerate(((.45,.05,'#5a8aff'),(.75,.09,'#ff8a5a'),(1.25,.035,'#8affc8'),(1.6,.12,'#a06aff'))): qx,qy=px*(1-k_)+.05*k_,py*(1-k_); dd=np.hypot(X-qx,Y-qy); im+=(smooth(s_,s_*.9,dd)*(.03+.05*smooth(.6*s_,s_,dd)))[...,None]*H(c_)
    u=(t+.62)%1; ax,ay=-1.95+3.9*u,.34+.18*math.sin(pi*u); s_=.05; P=[[(-.16,-.10),(.16,-.10),(.16,.10),(-.16,.10)],[(-.05,-.55),(.05,-.55),(.05,.55),(-.05,.55)]]+[[(a+o_,b),(a+.36+o_,b),(a+.36+o_,b+.34),(a+o_,b+.34)] for a in(-.95,.59) for b in(-.40,.06) for o_ in(0,)]+[[(-.95,-.03),(.95,-.03),(.95,.03),(-.95,.03)]]; co,si=math.cos(.35),math.sin(.35); m=poly(X,[[(ax+s_*(p*co-q_*si)*1.5,ay+s_*(p*si+q_*co)*1.5) for p,q_ in pl] for pl in P],4); im=over(im,m,H('#c8d0e8')*.9); im+=(fx.glint(X,Y,ax,ay,.12)*max(0,sin(2*t))**6)[...,None]
    return glow(im,1.0,.28)
