# Hintergründe: Himmel, Wasser, Weltall (reine Rechenbilder)
from run import *
from bg3 import *
from fr_fx import RA
def lg(Y,stops): return fx.ramp(Y,stops)   # senkrechter Verlauf
def milky(X,Y,t,seed=2,rot=.5,c1='#5a4ae8',c2='#ff8ac0',k=1.0):
    u=X*math.cos(rot)+Y*math.sin(rot); v=-X*math.sin(rot)+Y*math.cos(rot); n=fx.fbm(u*1.3+20,v*2.2+20,.3+0*u,(64,64,64),6,seed); m=fx.fbm(u*2.2+30,v*3.6+20,.7+0*u,(64,64,64),6,seed+3); b=np.exp(-((v+.12*n)/.3)**2); d=np.clip(b*(.55+1.1*n)-np.exp(-((v+.05+.22*m)/.085)**2)*.42*(.6+m),0,2); return d[...,None]*(H(c1)*.8+H(c2)*smooth(.35,.95,d)[...,None]*1.2)*k
def meteor(im,X,Y,t,x0,y0,dx,dy,at,L=.18,w=.004,col='#d8ecff',k=2.6,tail=.5):   # Sternschnuppe
    u=((t-at)%1)/L
    if u>1: return im
    n=math.hypot(dx,dy); hx,hy=x0+dx*u,y0+dy*u; ux,uy=dx/n,dy/n; a=(hx-X)*ux+(hy-Y)*uy; b=(X-hx)*uy-(Y-hy)*ux; f=min(1,u*5)*(1-smooth(.7,1,u)); q=np.clip(1-a/tail,0,1)*(a>-.004); im+=(np.exp(-(b/(w*(.4+q)))**2)*q**2.2*f*k)[...,None]*H(col)+(np.exp(-(b/(w*6))**2)*q**3*f*.22*k)[...,None]*H(col); splat(im,X,Y,hx,hy,.011,H('#ffffff')*3*f,1.0); return im
@bg('stars',n=72)
def _(X,Y,t):
    im=lg(Y,[(-1,'#1c1250'),(-.3,'#120c3a'),(1,'#050516')])+milky(X,Y,t,2,.42,'#4a3ad8','#ff9ad0',.75); n=fx.fbm(X*1.1+20,Y*1.1+20,t*2,(64,64,2),4,9); im+=np.clip(n+.1,0,1)[...,None]*H('#2a1a8a')*.35; stars(im,X,Y,t,900,3,k=.8); stars(im,X,Y,t,70,8,k=1.5,s=(.004,.011))
    for i,(x,y,p) in enumerate(((-1.1,.55,0),(.9,.68,.3),(.2,-.45,.55),(-.5,.15,.8),(1.35,-.2,.15))): f=max(0,sin(t+p))**2; im+=(fx.glint(X,Y,x,y,.16+.08*f)*(.25+1.0*f))[...,None]*H(['#c8d8ff','#ffe8c8'][i%2])
    return meteor(meteor(im,X,Y,t,-1.3,.95,1.5,-.62,.2,.16),X,Y,t,1.5,.9,-1.2,-.7,.68,.14)
@bg('galaxy',n=90)
def _(X,Y,t): return spiral(X,Y,t,.5,-.32,1.25,('#2a1aa8','#c83ae8','#ffd8b8'))
def spiral(X,Y,t,tilt,rot,R0,cs,core=1.0,ns=2600):
    c,s=math.cos(rot),math.sin(rot); u=(X*c+Y*s)/R0; v=(-X*s+Y*c)/(R0*tilt); r=np.hypot(u,v)+1e-6; a=np.arctan2(v,u)/tau; lr=np.log(r+.06); im=lg(Y,[(-1,'#0a0628'),(1,'#03030f')]); stars(im,X,Y,t,520,5,k=.55)
    ph=a*2-lr*.62-t; arm=.5+.5*np.cos(tau*ph); n=fx.fbm((a*12-lr*3.8-t*6)%6,lr*3.4+20,t*2,(6,64,2),6,3); m=fx.fbm((a*20-lr*6-t*10)%10,lr*5+20,t*2,(10,64,2),5,8); f=np.exp(-(r/.78)**2.6)*(.55+.45*smooth(0,.3,r)); d=np.clip((arm**1.5*1.6+.16)*(.74+1.35*n)*f,0,2); dust=np.clip(.5+.5*np.cos(tau*(ph+.13)),0,1)**5*np.clip(.55+m*1.6,0,1)*smooth(.08,.3,r); im+=d[...,None]*(H(cs[0])*1.6*(1-smooth(.2,.6,r))[...,None]+H(cs[0])+H(cs[1])*smooth(.25,.9,d)[...,None]*1.3); im*=(1-.75*dust*np.minimum(1,f*2.4))[...,None]; k=np.exp(-(r/.075)**1.0); im+=(k*1.7*core)[...,None]*H(cs[2])+(np.exp(-(r/.26)**1.3)*.3)[...,None]*H(cs[2]); q=np.random.default_rng(4); h=ns//2; rr=q.gamma(2.2,.17,h)+.03; aa=q.normal(0,.075+.05*rr,h)+np.log(rr+.06)*.62/2; mm=q.random(h)**4; col=pal(('#ffffff','#a8c8ff','#ffb8e0','#ffe0b0','#8ad8ff'),q.integers(0,9,h)); tw=.6+.4*np.sin(tau*(t*2+q.random(h)))
    for g in(0,.5): A_=tau*(aa+g+t/2); x,y=rr*np.cos(A_)*R0,rr*np.sin(A_)*R0*tilt; splat(im,X,Y,x*c-y*s,x*s+y*c,.0022+.005*mm,col*((.5+2.4*mm)*tw)[:,None],1.0)
    nb_=np.tile(q.random(13),2); A2=tau*(np.tile(q.normal(0,.05,13),2)+np.log(nb_*.7+.16)*.31+np.repeat((0,.5),13)+t/2); rr=nb_*.7+.1
    for i in range(0,26): x,y=rr[i]*math.cos(A2[i])*R0,rr[i]*math.sin(A2[i])*R0*tilt; splat(im,X,Y,x*c-y*s,x*s+y*c,.012+.012*(i%13%4)/3,H('#ff4a9a' if i%13%3 else '#5ad8ff')*.8)
    return glow(im,1.0,.22)
@bg('a-spiral',n=90,ms=60)
def _(X,Y,t): return glow(spiral(X,Y,t,.86,.2,1.55,('#0a4ac8','#1ad8e8','#fff0c8'),1.0,3400),1.2,.15)
def curtain(X,Y,t,seed,fr,pitch,cols,f=1.15,steps=44,w1=.35,hs=1.5,k=1.0):
    pm,gr=fx.tab(seed); r=half(lambda x,y:auro(x,y,t,f,pitch,pm,gr,fr,steps,w1,hs),X,Y); return np.maximum(r[...,0],0)[...,None]*fx.ramp(np.clip(r[...,1]*1.9,0,1),[(i/(len(cols)-1),c) for i,c in enumerate(cols)])*k
def pines(X,seed,y0,h0,h1,n,x0=-1.85,x1=1.85,gap=0): q=np.random.default_rng(seed); return poly(X,[pine(x,y0-.02+q.uniform(-.02,.02),q.uniform(h0,h1),q.uniform(.3,.42),8,q) for x in np.linspace(x0,x1,n)+q.normal(0,.03,n) if abs(x)>gap])
ST={}
def once(k,fn):
    if k not in ST: ST[k]=fn()
    return ST[k]
def berge(seed,hh,y0,y1,snow,rock,cam=(0,0,1.2),tg=(0,10,1.9),fov=48,sund=(-.5,-.3,.6),sc='#a8c8ff',e=2.2,wk=.5,hz=('#12384a',.02),w=1.25,sl=.62,fr=.13,mid=0,sky=('#4ac8b8','#2a5a8a','#0a1020')):
    def f():
        view(cam,tg,fov); world(*sky,wk); sun(sund,e,sc,3)
        def h(x,y): r=nz(x,y,fr,3,seed,True)*1.02+nz(x,y,fr*7,5,seed+2,True)*.13; v=np.clip(r-.14,0,2)**1.75*hh*2.25; return v*smooth(y0,y0+(y1-y0)*.35,y)*(1-mid*np.exp(-(x/(.22*y))**2))-.05
        def c(x,y,z,n): s=smooth(sl-.1,sl+.12,n+nz(x,y,1.2,4,seed+5)*.35+(z/hh-.45)*.22); return mixf(rock,snow,s)*(1+nz(x,y,3,3,seed+8)*.5)[...,None]
        terrain(h,y0,y1,w,760,520,c,mat('matte','@col',r=.8)); haze(hz[0],hz[1])
    return f
def _aur(): berge(4,5.2,9,60,'#dff4ff','#1c2c3a')()
def _aurbg(X,Y,t): return 0
@bg('aurora',n=80,ms=70,static=True,glow=0,post=lambda o,X,Y,t: aurpost(o,X,Y,t))
def _(): _aur()
def aurpost(o,X,Y,t):
    y0=-.38; sky=lg(Y,[(-.4,'#12384a'),(.1,'#0a1c3a'),(1,'#040818')]); stars(sky,X,Y,t,420,3,y0,.6); sky+=curtain(X,Y,t,3,1.5,.42,('#2aff8a','#3affc8','#3a9aff','#a04aff')); im=sky*(1-o['a'])+o['c']; im=over(im,once('aup',lambda:pines(X,5,y0-.01,.09,.2,64)),'#030c14'); im=mirror(im,X,Y,y0,t,.016,.72,'#c8f0ff',9,3); im+=(np.exp(-((Y-y0)/.035)**2)*.12)[...,None]*H('#5affc0'); im=over(im,once('auf',lambda:poly(X,[pine(x,-1.1,h,.4,10,np.random.default_rng(int(abs(x)*99))) for x,h in((-1.72,1.05),(-1.42,.78),(1.6,1.15),(1.32,.7),(-1.15,.42),(1.05,.4))])),'#02070c'); o['c']=glow(im,.75,.3); o['a']=np.ones_like(o['a']); o['add']=0
def iglu():
    sn=mat('matte','#e8f0ff',r=.7,sss=.2); out=[]; R=1.0; n=7
    for k in range(n):
        a0,a1=[pi/2*(k+e)/n for e in(.04,.96)]; m=max(1,round(15*math.cos((a0+a1)/2))); off=.5*(k%2)
        for i in range(m):
            b0,b1=[tau*(i+off+e)/m for e in(.025,.975)]; mid=(b0+b1)/2%tau
            if k<3 and abs(mid-1.5*pi)<.42: continue
            v=[(r*math.cos(a)*math.cos(b),r*math.cos(a)*math.sin(b),r*math.sin(a)) for r in(.8,1) for a in(a0,a1) for b in np.linspace(b0,b1,5)]; f=[]
            for s in range(4): f+=[(10+s,11+s,16+s,15+s),(s,5+s,6+s,1+s),(s,1+s,11+s,10+s),(5+s,15+s,16+s,6+s)]
            f+=[(0,10,15,5),(4,9,19,14)]; o=addo('ig',pymesh(v,f),sn,smooth_=False); bevel(o,.03,2); out.append(o)
    for i in range(9): a=pi*i/8; out.append(box((.46*math.cos(a),-1.22,.5*math.sin(a)+.02),(.12,.3,.1),sn,(0,-math.degrees(a)+90,0),.03))
    lamp((0,-.1,.4),60,.2,'#ff9a3a'); lamp((0,-1.8,.35),8,.2,'#ff9a3a'); out.append(ball((0,0,.02),(.78,.78,.05),mat('glow','#ff8a2a',em=1.5))); return G(out)
@bg('a-aurora',n=80,ms=70,static=True,ss=40,glow=.3,thr=.9)
def _():
    berge(12,5.5,16,75,'#e8e4ff','#3a3a6a',(0,0,1.35),(0,10,2.25),50,(.7,-.4,.5),'#c8b0ff',2.0,.55,('#2a1c5a',.018),1.3,.6,.11,.55,('#8a5ae8','#5a4ab8','#101030'))()
    def g(x,y): return .28*nz(x,y,.35,4,3)+.03*nz(x,y,2.5,3,6)-.35*np.exp(-((x)**2+(y-8)**2)/6)*.0
    terrain(g,1.6,18,1.4,420,420,lambda x,y,z,n:mixf('#c8d0ff','#ffffff',smooth(-.1,.2,z)),mat('matte','@col',r=.6,sss=.15)); P=[pinemesh(i,.75,('#12303a','#1a4a4a')) for i in(1,2,3)]; q=np.random.default_rng(4)
    for i in range(46):
        x,y=q.uniform(-13,13),q.uniform(8.5,17)
        if abs(x)>2.0+.25*(y-8): s=q.uniform(1.0,2.5); obj(P[i%3],(x,y,float(g(np.array([x]),np.array([y]))[0])-.05),(0,0,q.uniform(0,360)),(s*.9,s*.9,s))
    for x,y,s in((-3.9,5.4,2.3),(-4.7,6.4,2.9),(4.3,5.6,2.5),(5.3,7,3.1),(-3.0,7.4,1.6),(3.4,8.2,1.7)): obj(P[int(s*10)%3],(x,y,-.1),(0,0,s*200),(s*.9,s*.9,s))
    i=iglu(); i.location=(0,6.4,.02); i.scale=(.85,)*3; i.rotation_euler=(0,0,.35)
    haze('#2a1c5a',.004)
REG['bg:a-aurora'].update(bg=lambda X,Y,t:aubg(X,Y,t))
def aubg(X,Y,t):
    sky=lg(Y,[(-.6,'#4a2a7a'),(0,'#1a1450'),(1,'#050520')]); stars(sky,X,Y,t,560,6,-.6,.75); sky+=curtain(X,Y,t,7,1.9,.5,('#3affd0','#4a8aff','#c83aff','#ff4aa8'),k=1.25,w1=.28); sky+=curtain(X*-1,Y,t+.35,11,1.3,.4,('#ff5ad0','#a04aff','#5a4aff'),k=.55); return meteor(sky,X,Y,t,1.2,.9,-1.3,-.35,.45,.15)
WV=waves(34,2.6,.09,.0105,1.45,.55,3)
def seashade(X,Y,t,W,ch,pitch,f,sky,sunv,deep,scat,sunc,far=70,fogc=None,fogk=.03,sp=900,sk=1.0,foam=0,glatt=0):   # glatt: Abstand, ab dem die Wellen geglättet werden (gegen Flimmern in der Ferne)
    o=sea(X,Y,W,t,ch,pitch,f,far); s,nx,ny,nz,e=[o[...,i] for i in range(5)]
    if glatt: q_=1/(1+np.clip(s/glatt,0,99)**1.5); nx,ny=nx*q_,ny*q_; l_=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx,ny,nz=nx/l_,ny/l_,nz/l_
    dx,dy,dz=rays(X,Y,f,pitch); d=dx*nx+dy*ny+dz*nz; rx,ry,rz=dx-2*d*nx,dy-2*d*ny,dz-2*d*nz; rz=np.abs(rz); F=.02+.98*np.clip(1+d,0,1)**5; w=s>0; hx,hy,hz=sunv; sd=np.clip(rx*hx+ry*hy+rz*hz,0,1); r=sky(rx,ry,rz); sss=np.clip(.35+e*3.2,0,1.6)*np.clip(1-nz*.55,0,1); c=r*F[...,None]+(H(deep)*(1-F[...,None])+H(scat)*(sss*(1-F))[...,None]); c=c+((sd**sp)*22*sk+sd**(sp/9)*.8*sk)[...,None]*H(sunc)
    if foam: n=fx.fbm((dx*s)*1.6+30,(dy*s)*1.6+30,t*3,(64,64,3),4,4); q=smooth(.05,.2,e+n*.12)*smooth(.0,.35,n+.1)*foam; c=c*(1-q[...,None])+H('#ffffff')*.9*q[...,None]
    g=1-np.exp(-np.maximum(s,0)*fogk); bgc=sky(dx,dy,np.maximum(dz,.0)); c=c*(1-g[...,None])+(bgc if fogc is None else H(fogc))*g[...,None]; return np.where(w[...,None],c,bgc),w,s
@bg('ocean',n=72,crf=2)
def _(X,Y,t):
    sv=np.array((.12,.93,.36)); sv/=np.linalg.norm(sv)
    def sky(x,y,z): c=fx.ramp(z,[(0,'#cfeeff'),(.12,'#8ad4ff'),(.45,'#2a8af0'),(1,'#0a4ac0')]); s=np.clip(x*sv[0]+y*sv[1]+z*sv[2],0,1); return c+(s**900*8+s**60*.5+s**8*.18)[...,None]*H('#fff4d0')
    im,w,s=seashade(X,Y,t,WV,.62,-.2,1.25,sky,sv,'#02425e','#12c8b8','#fff0c8',60,None,.03,700,.55,.75)
    def cl(x,y): pm,gr=fx.tab(5); r=vclouds(x,y,t,1.25,-.2,.6,3.2,4.6,.02,.55,sv[0],sv[1],sv[2],2,3.2,22,30,pm,gr,0,0.); return r
    c=half(cl,X,Y); a=c[...,2]*np.exp(-c[...,3]*.05)*(~w); im=im*(1-a[...,None])+(c[...,0]*1.25)[...,None]*H('#fff6e8')*np.exp(-c[...,3]*.05)[...,None]*(~w)[...,None]+(c[...,1]*.55)[...,None]*H('#a8d0f8')*(~w)[...,None]*np.exp(-c[...,3]*.05)[...,None]; return glow(im,1.0,.3)
WS=waves(34,3.0,.1,.0085,1.57,.6,8)
@bg('a-sunset',n=72,crf=1)
def _(X,Y,t):
    sv=np.array((0,.985,.115)); sv/=np.linalg.norm(sv)
    def sky(x,y,z): c=fx.ramp(z,[(0,'#ffb04a'),(.1,'#ff6a4a'),(.24,'#d83a7a'),(.48,'#5a2a9a'),(1,'#1a1458')]); s=np.clip(x*sv[0]+y*sv[1]+z*sv[2],0,1); return c+(smooth(.9981,.9986,s)*3.5+s**90*.9+s**12*.35)[...,None]*H('#ffd87a')
    im,w,s=seashade(X,Y,t,WS,.55,-.08,1.35,sky,sv,'#1a0a3a','#c83a6a','#ffc86a',80,None,.02,420,.75); pm,gr=fx.tab(8); c=half(lambda x,y:vclouds(x,y,t,1.35,-.08,.5,2.6,3.7,-.02,.5,0,1.,.05,2,3.4,22,26,pm,gr,0,0.),X,Y); a=c[...,2]*np.exp(-c[...,3]*.06)*(~w); im=im*(1-a[...,None]*.9)+((c[...,0]*1.5)[...,None]*H('#ff9a5a')+(c[...,1]*.4)[...,None]*H('#8a3a9a'))*(np.exp(-c[...,3]*.06)*(~w))[...,None]
    P=[]; 
    for x0,y0,h,ln,sd in((1.28,-1.1,1.5,.22,1),(1.5,-1.1,1.15,.3,2),(-1.5,-1.1,1.3,-.26,3)): P+=palm(x0,y0,h,ln,t,sd)
    im=over(im,poly(X,P),'#0c0414'); q=np.random.default_rng(3); by=[]
    for i in range(6): u=(q.random()+t)%1; x,y,s_=-1.2+2.4*u,.42+.06*i*(-1)**i+.03*sin(2*t+i),.035; f=.5*sin(9*t+i*.3); by+=[[(x-s_,y+s_*f),(x-s_*.45,y+s_*(.35+f*.5)),(x,y),(x-s_*.45,y+s_*(.18+f*.5))],[(x+s_,y+s_*f),(x+s_*.45,y+s_*(.35+f*.5)),(x,y),(x+s_*.45,y+s_*(.18+f*.5))]]
    return glow(over(im,poly(X,by)*.85,'#2a0a2a'),.95,.4)
def palm(x0,y0,h,ln,t,sd):
    q=np.random.default_rng(sd); sw=.03*sin(t+sd*.3); f=lambda u:(x0+ln*u*u+sw*u*u,y0+h*u); L=[f(u) for u in np.linspace(0,1,14)]; w=lambda u:.03*(1-.6*u); o=[[(x-w(i/13),y) for i,(x,y) in enumerate(L)]+[(x+w(i/13),y) for i,(x,y) in enumerate(L)][::-1]]; cx,cy=L[-1]
    for i in range(11):
        a=pi*(-.12+1.24*i/10)+q.normal(0,.06); R=h*q.uniform(.33,.42); s=.05*sin(t*2+i*.4+sd); pts=[]; n=34; bx=[(cx+R*u*math.cos(a+s)*(1-.12*u),cy+R*(u*math.sin(a+s)*.75-(.3+.32*abs(math.cos(a)))*u*u+.12*u)) for u in np.linspace(0,1,n)]; up=[];dn=[]
        for k,(x,y) in enumerate(bx): u=k/(n-1); l=R*.3*math.sin(pi*min(1,u*.86+.1))**.7; e=(1 if k%2 else .16)*l; up.append((x+e*.5*math.cos(a),y+e*.22)); dn.append((x+e*.45*math.cos(a),y-e))
        o.append(up+dn[::-1])
    return o
@bg('a-shooting',n=84,ms=60,static=True,glow=0,post=lambda o,X,Y,t: shpost(o,X,Y,t))
def _(): berge(21,4.6,10,60,'#a8b8ff','#1a2050',tg=(0,10,1.95),sund=(.6,-.2,.5),sc='#a8b0ff',e=1.6,wk=.45,hz=('#262c8a',.022),sky=('#5a6aff','#2a3090','#080a20'),fr=.12)()
def shpost(o,X,Y,t):
    y0=-.42; im=lg(Y,[(-.45,'#ff8ab0'),(-.22,'#a04ac0'),(.08,'#3a2a9a'),(.5,'#12104c'),(1,'#050520')])+milky(X-.1,Y-.25,t,6,.95,'#5a5aff','#ff8ad8',.85); stars(im,X,Y,t,900,5,y0,.85); stars(im,X,Y,t,40,9,0,1.3,(.005,.011))
    for i,(x,y,dx,dy,a) in enumerate(((-1.4,.95,1.35,-.62,.0),(.1,1.0,1.1,-.55,.13),(-.7,.7,1.0,-.44,.31),(-1.6,.5,.95,-.42,.42),(.4,.8,1.05,-.5,.55),(-.9,1.0,1.4,-.65,.69),(-.2,.55,.85,-.38,.82),(-1.2,.8,.8,-.37,.9))): meteor(im,X,Y,t,x,y,dx,dy,a,.2,.0045,['#d8ecff','#ffe8d0','#e0d0ff'][i%3],3.0,.62)
    im=im*(1-o['a'])+o['c']; im=over(im,once('sh3',lambda:pines(X,12,y0-.01,.06,.16,80)),'#060724'); im=mirror(im,X,Y,y0,t,.012,.8,'#c8d0ff',9,3); fg=once('sh4',lambda:poly(X,[[(-1.8,-1.1),(-1.8,-.66),(-1.3,-.74),(-.8,-.86),(-.3,-.9),(.3,-.93),(.9,-.89),(1.8,-.8),(1.8,-1.1)],[(-.075,-.92),(-.07,-.79),(-.045,-.765),(-.01,-.79),(0,-.92)],[(.035,-.92),(.04,-.81),(.06,-.785),(.09,-.81),(.1,-.92)],pine(-1.55,-.75,.8,.38,10,np.random.default_rng(1)),pine(-1.2,-.8,.48,.4,8,np.random.default_rng(2)),pine(1.55,-.9,.65,.38,9,np.random.default_rng(3))])); hd=smooth(.031,.027,np.hypot(X+.04,Y+.742))+smooth(.027,.023,np.hypot(X-.065,Y+.763)); o['c']=glow(over(im,np.clip(fg+hd,0,1),'#030414'),.8,.35); o['a']=np.ones_like(o['a']); o['add']=0
