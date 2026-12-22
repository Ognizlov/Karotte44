# Hintergründe: Disco, Regenfenster, Silvester, Gold, Konfetti, Herzen
from bg3 import *
from bg_land import lg, once
from bg_himmel import milky, stars
from fx import gf, bolt, draw_line
from kit import *
from bgk import glow
def leute(X,Y,t,n,y0,s0,s1,seed,beat=4,xr=1.9):   # tanzende Menge als Umrisse (Wahrscheinlichkeit 0..1)
    q=np.random.default_rng(seed); m=np.zeros(X.shape); d_=X[0,1]-X[0,0]
    for i in range(n):
        s=q.uniform(s0,s1); x=-xr+2*xr*(i+.5)/n+q.uniform(-.05,.05); ph=q.random(); b=abs(sin(beat*t/2+ph*.3))*.09*s; y=y0+q.uniform(-.03,.03)+b; sw=.05*s*sin(beat*t/2+ph); up=q.random(2)<.72; J=[]; hd=(x+sw*1.6,y+.02*s)
        J.append((hd,hd,.105*s,.105*s)); J.append(((x+sw,y-.17*s),(x,y-.75*s),.15*s,.13*s))
        for k,e in enumerate((-1,1)):
            sh=(x+sw+e*.13*s,y-.13*s); w=.09*sin(beat*t+ph+k*.4)*s
            if up[k]: el=(sh[0]+e*(.16*s)+w*.4,sh[1]+.12*s); ha=(el[0]+e*(.03*s)+w,el[1]+.27*s+.03*s*sin(beat*t+ph))
            else: el=(sh[0]+e*.1*s,sh[1]-.2*s); ha=(el[0]-e*.06*s+w,el[1]-.14*s)
            J+=[(sh,el,.05*s,.042*s),(el,ha,.042*s,.033*s),(ha,ha,.045*s,.045*s)]
        r=.8*s; sl=(slice(max(0,int((Y[0,0]-y-r)/d_)),max(0,int((Y[0,0]-y+r)/d_)+1)),slice(max(0,int((x-r-X[0,0])/d_)),max(0,int((x+r-X[0,0])/d_)+1))); xx,yy=X[sl],Y[sl]
        if not xx.size: continue
        D=np.full(xx.shape,9.)
        for a,b_,r1,r2 in J: a=np.array(a);ba=np.array(b_)-a; h=np.clip(((xx-a[0])*ba[0]+(yy-a[1])*ba[1])/(ba@ba+1e-9),0,1); D=np.minimum(D,np.hypot(xx-a[0]-h*ba[0],yy-a[1]-h*ba[1])-(r1+(r2-r1)*h))
        m[sl]=np.maximum(m[sl],np.clip(.5-D/d_,0,1))
    return m
DC=('#ff2ab8','#2ad8ff','#ffd02a','#8a4aff','#2affa0','#ff5a2a')
@bg('a-disco',n=64,ms=62,samples=12,scale=.75,glow=.5,thr=.95,crf=1)
def _():
    view((0,-7.2,1.75),(0,2,2.45),46); world('#6a4ae8','#2a1a5a','#0a0414',.7); q=np.random.default_rng(2)
    b=G([]); R=1.02; V=[];F=[]; n=0; rows=21; mb=mat('chrome','#e8ecff',r=.03); fl=[]
    for j in range(rows):
        a0,a1=pi*(j+.04)/rows,pi*(j+.96)/rows; m=4*max(1,round(rows*math.sin((a0+a1)/2)/2)); jt=q.normal(0,.035,(m//4,3))   # viermal gleich, damit eine Vierteldrehung die Schleife schließt
        for i in range(m): b0,b1=tau*(i+.03)/m,tau*(i+.97)/m; p=[np.array((R*math.sin(a)*math.cos(c),R*math.sin(a)*math.sin(c),R*math.cos(a))) for a,c in((a0,b0),(a1,b0),(a1,b1),(a0,b1))]; c_=sum(p)/4; j_=jt[i%(m//4)]; k_=i//(m//4)*pi/2; j_=np.array((j_[0]*math.cos(k_)-j_[1]*math.sin(k_),j_[0]*math.sin(k_)+j_[1]*math.cos(k_),j_[2])); p=[v+np.cross(j_,v-c_)+c_/R*.012 for v in p]; V+=p; F.append((n,n+1,n+2,n+3)); n+=4
    o=obj(meshq(V,F,None,mb,sm=False)); g=G([o,ball((0,0,0),R*.985,mat('gloss','#0a0a14')),cyl((0,0,1.06),.12,.12,mat('chrome','#c0c8e0')),cyl((0,0,2.3),.018,2.4,mat('chrome','#888'))]); g.location=(0,0,3.35); A(lambda t:setattr(g,'rotation_euler',(0,0,tau*t/4)))
    # Spiegelkugel ist 42-fach symmetrisch genug: Viertel-Drehung wirkt wie Schleife
    L=[]
    for i in range(10): a=tau*i/10; c=DC[i%6]; o=area((5.2*math.cos(a),5.2*math.sin(a),3.4+1.6*math.sin(i*2.2)),e=210,size=.7,col=c,target=(0,0,3.35)); L.append(o)
    L+=[area((3.4*math.cos(a),3.4*math.sin(a)-1.5,7.6),e=300,size=1.1,col=DC[i%6],target=(0,0,3.35)) for i,a in enumerate(np.linspace(0,tau,9)[:-1])]+[area((s*3.2,-5.6,4.8),e=190,size=1.0,col=c,target=(0,0,3.35)) for s,c in((-1,'#2ad8ff'),(1,'#ff5ad8'))]
    A(lambda t:[setattr(o.data,'energy',210*(.55+.65*max(0,sin(4*t+i*.3)))) for i,o in enumerate(L)]); lamp((0,-5,5),90,.3,'#ffffff')
    T=[]
    for i in range(-8,9):
        for j in range(-3,12): m=bpy.data.materials.new('t'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF'].inputs; c=DC[(i*3+j*5)%6]; p['Base Color'].default_value=hexc('#0a0812'); p['Roughness'].default_value=.12; p['Emission Color'].default_value=hexc(c); box((i*1.0,j*1.0,-.05),(.465,.465,.05),m,bev=.02); T.append((p['Emission Strength'],q.random(),(i+j)%2,math.hypot(i,j-3)))
    A(lambda t:[setattr(e,'default_value',.04+2.1*max(0,sin(4*t-d*.16+(.5 if k else 0)))**2) for e,ph,k,d in T])
    for s in(-1,1):   # Boxentürme
        for k in range(3): bx=box((s*5.4,5.5,.85+1.5*k),(.85,.6,.72),mat('matte','#120e1c'),(0,0,-s*14),.05); 
        for k in range(3):
            for dz,rr in((-.22,.42),(.42,.17)): w=torus((s*5.4-s*.15,5.5-.62,.85+1.5*k+dz),rr,.035,mat('glow',DC[(k*2+(s>0))%6],em=4),(90,0,-s*14)); cone((s*5.4-s*.15,5.5-.56,.85+1.5*k+dz),rr*.92,.2,mat('gloss','#1c1a26'),(90,0,-s*14)); breathe(w,.05,4,k*.1)
    box((0,7.5,.5),(2.1,.6,.55),mat('gloss','#140e28',r=.15),bev=.05); text('DJ',(0,6.86,.52),.6,mat('glow','#ff2ab8',em=6),.02); box((0,9.5,2.6),(8,.1,2.6),mat('gloss','#120a24',r=.3),bev=0)
    EQ=[]
    for i in range(24): x=-5.7+11.4*i/23; m=mat('glow',DC[int(i/4)%6],em=3.2); o=box((x,9.3,0),(.17,.05,1.0),m,bev=0); f1,f2,p1=int(q.integers(2,5)),int(q.integers(4,8)),q.random(); A(lambda t,o=o,f1=f1,f2=f2,p1=p1:(setattr(o,'scale',(1,1,(h:=.5+.5*abs(sin(f1*t+p1))+.55*abs(sin(f2*t/1+p1*2))))),setattr(o.location,'z',1.0+h)))
def discobg(X,Y,t): return lg(Y,[(-.5,'#2a0a4a'),(.6,'#12062a'),(1,'#060214')])
def discopost(o,X,Y,t):
    bx,by,_=proj([(0,0,3.35)]); bx,by=bx[0],by[0]; a=np.zeros((*X.shape,3)); hz=fx.fbm(X*1.3+20,Y*1.6+20,t*2,(64,64,2),4,3)
    for i in range(12):
        an=tau*i/12+.5*sin(t)+.14*sin(2*t+i/3); dx,dy=X-bx,Y-by; al=dx*math.cos(an)+dy*math.sin(an); ac=-dx*math.sin(an)+dy*math.cos(an); w=.006+.075*np.maximum(al,0); a+=(np.exp(-(ac/w)**2)*(al>.18)*np.exp(-np.maximum(al,0)*.75)*.42*(1+1.1*hz)*(.6+.4*sin(4*t+i*.3)))[...,None]*H(DC[(i)%6 if i<6 else i-6])
    for i,(x0,c) in enumerate(((-1.5,'#ff2ab8'),(-.95,'#2ad8ff'),(.95,'#ffd02a'),(1.5,'#8a4aff'))):
        an=.55*sin(t+i*.25)*(1 if i<2 else -1)+(.3 if i<2 else -.3); dx,dy=X-x0,1.06-Y; al=dx*math.sin(an)+dy*math.cos(an); ac=dx*math.cos(an)-dy*math.sin(an); w=.012+.11*np.maximum(al,0); a+=(np.exp(-(ac/w)**2)*np.exp(-np.maximum(al,0)*.62)*.36*(1+1.2*hz)*(al>0))[...,None]*H(c)+(fx.dot(X,Y,x0,1.0,.05)*2)[...,None]*H(c)
    q=np.random.default_rng(4); n=152; v4=lambda a:np.tile(a,4); th=v4(q.uniform(0,tau,38))+np.repeat(np.arange(4),38)*pi/2+tau*t/4; el=v4(q.uniform(-.95,.75,38)); x=1.75*np.sin(th)*np.sqrt(1-el**2)*1.15; w=np.cos(th)>-.1; y=el*1.0; e=np.sin(pi*((v4(q.random(38))+t)%1)); splat(a,X,Y,x[w],y[w],.013,(pal(DC,np.arange(n)%38)*(e*.55)[:,None])[w],2.0); o['add']=o['add']+a*(1-.35*o['a'])
    for y0,s0,s1,n,sd,c,k in((-.52,.26,.34,17,5,'#2a1250',.9),(-.72,.42,.56,12,6,'#0c0620',1.0)):
        m=leute(X,Y,t,n,y0,s0,s1,sd); rim=np.clip(gf(1-m,2.5*X.shape[0]/540),0,1)*m*1.6; col=H(c)*1.0+(rim*.9)[...,None]*(H('#ff4ac8')*smooth(.5,-1,X)[...,None]+H('#3ad8ff')*smooth(-.5,1,X)[...,None]); m=m*k; ovl(o,col,m); o['add']=o['add']*(1-m[...,None]*.85)
REG['bg:a-disco'].update(bg=discobg,post=discopost)
# ---------- Regen am Fenster ----------
def stadtunscharf(X,Y):   # unscharfe Lichter der Stadt
    im=lg(Y,[(-1,'#0a1030'),(-.2,'#2a2a6a'),(.15,'#4a2a6a'),(1,'#0a0c2a')])*.8; q=np.random.default_rng(3); n=150
    for i in range(n):
        d=q.random(); x,y=q.uniform(-2,2),q.normal(-.12,.28) if d<.8 else q.uniform(-1,1); r=q.uniform(.03,.10)*(1+.6*(y<-.3)); c=H(('#ffb04a','#ff6a3a','#ffd88a','#ff3a6a','#3ad8ff','#8a6aff','#ff5ad8','#ffffff')[q.integers(8)]); dd=np.hypot(X-x,Y-y); im+=((smooth(r,r*.9,dd)*(.55+.45*smooth(.4*r,r,dd)))*q.uniform(.12,.75))[...,None]*c
    for x,w,h in((-1.4,.25,.75),(-.85,.18,.5),(-.35,.22,.9),(.3,.16,.55),(.8,.26,1.0),(1.35,.2,.65)): im*=(1-.45*smooth(w,w-.09,np.abs(X-x))*smooth(h-.2,h-.3,Y+.35)*smooth(-.75,-.55,Y))[...,None]
    return im
@bg('a-rain',n=84,ms=60,crf=1)
def _(X,Y,t):
    S=once('rs',lambda:stadtunscharf(X,Y)); d_=X[0,1]-X[0,0]; k=X.shape[0]/540; Bl=once('rb',lambda:np.stack([gf(S[...,i],16*k) for i in range(3)],-1)); hgt=np.zeros(X.shape); msk=np.zeros(X.shape); wipe=np.zeros(X.shape); q=np.random.default_rng(5)
    def drop(x,y,r,sy=1.15,h=1):
        R=r*1.5; i0,i1=int((Y[0,0]-y-R)/d_),int((Y[0,0]-y+R)/d_)+2; j0,j1=int((x-R-X[0,0])/d_),int((x+R-X[0,0])/d_)+2; sl=(slice(max(0,i0),max(0,i1)),slice(max(0,j0),max(0,j1))); xx=X[sl]
        if not xx.size: return
        dx,dy=(xx-x)/r,(Y[sl]-y)/(r*sy); dx=dx*(1+.28*np.clip(dy,-1,1)); e=1-(dx*dx+dy*dy); z=np.sqrt(np.clip(e,0,1))*r*h; hgt[sl]=np.maximum(hgt[sl],z); msk[sl]=np.maximum(msk[sl],np.clip(e*r/d_*.6,0,1))
    def stat():
        for i in range(1500): drop(q.uniform(-1.8,1.8),q.uniform(-1,1),q.uniform(.003,.0085)*(1+.8*(i%17==0)),1.05)
        for i in range(150): drop(q.uniform(-1.8,1.8),q.uniform(-1,1),q.uniform(.011,.021),q.uniform(1.0,1.25))
        return hgt.copy(),msk.copy()
    h0,m0=once('rd',stat); q=np.random.default_rng(9); clear=np.zeros(X.shape); mv=[]
    for i in range(20):   # laufende Tropfen: warten, dann rutschen; Spur wischt die Scheibe frei
        x=-1.75+3.5*(i+.5)/20+q.uniform(-.07,.07); ph=q.random(); r=q.uniform(.022,.038); w=[q.uniform(.05,.13) for _ in range(3)]; u=(t+ph)%1; f=lambda u:1.12-2.35*(u+.045*np.sin(tau*3*u)*1.0-.03*np.sin(tau*5*u)); xx=lambda y:x+.022*np.sin(y*7+i)+.010*np.sin(y*17+i*2); y=f(u); mv.append((xx(y),y,r)); sp=(Y>y)&(Y<1.2); yy=Y; age=np.clip((yy-y)/1.5,0,1); wd=r*(.72-.35*age); tr=smooth(wd,wd*.55,np.abs(X-xx(yy)))*sp*(1-age)**.7; clear=np.maximum(clear,tr)
        g=np.random.default_rng(100+i)
        for k_ in range(26): yk=1.1-2.3*(k_+g.random())/26; a=(yk-y); 
        for k_ in range(26):
            yk=1.1-2.3*(k_+g.random())/26; a=yk-y; rk=g.uniform(.003,.0095); 
            if 0<a<1.35: mv.append((xx(yk)+g.normal(0,.004),yk,rk*(1-a/1.6)))
    hgt=h0*(1-smooth(.0,.35,clear)); msk=m0*(1-smooth(.0,.35,clear)); [drop(*a) for a in mv]; hs=gf(hgt,.7*k); gx,gy=np.gradient(hs,axis=1)/d_,-np.gradient(hs,axis=0)/d_; m=msk[...,None]; fog=np.clip(.80-.62*clear,0,1)[...,None]; fl=1+.10*sin(2*t); im=(Bl*1.25+H('#4a5a9a')*.07)*fog+S*(1-fog)*fl; n=np.sqrt(gx*gx+gy*gy+1); rf=bilin(once('rf',lambda:np.stack([gf(S[...,i],3*k) for i in range(3)],-1)),X,Y,np.clip(X-gx*.55,-1.77,1.77),np.clip(-Y*.35-gy*.55*1.0+.0,-.98,.98),1); edge=np.clip((np.hypot(gx,gy)-.8)/1.6,0,1); dr=rf*1.35*(1-.62*edge)[...,None]+(np.clip(-gx*.5+gy*.75-.35,0,1)**2*1.5)[...,None]*H('#d8e4ff')*.55; im=im*(1-m)+dr*m; sh=np.clip(np.roll(msk,int(3*k),0)-msk,0,1)*.25; im*=(1-sh)[...,None]; ff=pulse(t,.5,.035)*.8+pulse(t,.57,.03)*.5; im=im+ff*.16*H('#b8c8ff')*(1+Y[...,None]); return glow(im,.8,.35)
# ---------- Silvester ----------
def skyline(X,y0,seed,n,hm,w0=.05,w1=.12,xr=1.85):
    q=np.random.default_rng(seed); P=[]; W=[]; x=-xr
    while x<xr:
        w=q.uniform(w0,w1); h=hm*q.uniform(.35,1.0)*(1+.5*(q.random()<.15)); P.append([(x,y0-.02),(x,y0+h),(x+w,y0+h),(x+w,y0-.02)]); 
        if q.random()<.4: P.append([(x+w*.3,y0+h),(x+w*.3,y0+h*1.12),(x+w*.7,y0+h*1.12),(x+w*.7,y0+h)])
        if q.random()<.3: P.append([(x+w*.48,y0+h),(x+w*.5,y0+h*1.4),(x+w*.52,y0+h)])
        for i in range(int(w/.014)):
            for j in range(int(h/.02)):
                if q.random()<.36: W.append((x+.008+i*.014,y0+.012+j*.02,q.integers(5),q.uniform(.3,1)))
        x+=w+q.uniform(-.005,.02)
    return P,np.array(W)
@bg('a-fireworks',n=90,ms=56,crf=2)
def _(X,Y,t):
    y0=-.46; sky=lg(Y,[(y0,'#5a2a7a'),(-.1,'#2a1a5a'),(.4,'#100c34'),(1,'#05051c')]); stars(sky,X,Y,t,240,5,0,.5); fw=np.zeros_like(sky); q=np.random.default_rng(12); E=[]
    B_=[(-1.15,.42,.42,'#ff3a6a','#ffd0a0','peon'),(.1,.62,.52,'#ffc83a','#fff0c0','willow'),(1.1,.45,.44,'#3ad8ff','#e0ffff','ring'),(-.45,.25,.34,'#b05aff','#ffb0ff','peon'),(.65,.72,.38,'#5aff7a','#f0ffc0','cross'),(-1.4,.72,.32,'#ff8a2a','#ffe8a0','willow'),(1.45,.78,.34,'#ff4ad8','#ffd0f0','peon'),(-.75,.78,.42,'#4a8aff','#ffffff','cross'),(.45,.28,.3,'#ff5a3a','#ffe0a0','ring'),(-.05,.35,.36,'#ffe04a','#ffffff','heart')]
    for i,(x,y,R,c,c2,k) in enumerate(B_):
        u=(t-i/len(B_))%1; g=np.random.default_rng(i+3)
        if u>.88:   # Aufstieg
            v=(u-.88)/.12; 
            for j in range(9): vv=max(0,v-j*.03); splat(fw,X,Y,x*(.96+.04*vv)+.004*math.sin(vv*30),y0+.02+(y-y0)*(1-(1-vv)**2),.0052*(1-j/12),H('#ffd890')*2.0*(1-j/9)*(vv>0),1.0)
        T=u/.62
        if T>=1: continue
        n=190 if k!='ring' else 90; a=g.uniform(0,tau,n); z=g.uniform(-1,1,n); s=np.sqrt(1-z*z); vx,vy=s*np.cos(a),s*np.sin(a); sp=g.uniform(.92,1.02,n)
        if k=='willow': sp=g.uniform(.45,1.0,n)
        if k=='ring': a=np.arange(n)*tau/n; vx,vy=np.cos(a),np.sin(a)*.42+np.cos(a)*.2; w=np.arange(n)%3==0; vx=np.where(w,s*np.cos(a)*.5,vx); vy=np.where(w,s*np.sin(a)*.5,vy)
        if k=='heart': a=np.arange(n)*tau/n; vx=np.sin(a)**3*.95; vy=(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))/16
        N=9 if k!='willow' else 20; dt=.018 if k!='willow' else .026
        for j in range(N):
            tt=T-j*dt
            if tt<0: break
            e=(1-math.exp(-tt*4.6)); gr=(.16 if k!='willow' else .42)*tt*tt; px,py=x+vx*sp*R*e,y+vy*sp*R*e-gr; f=(1-smooth(.5,1,T))*(1-j/N)**1.4*(1 if k!='cross' else 1)*(.65+.35*np.sin(tau*(T*9+g.random(n))) if T>.35 else 1); col=mixf(np.tile(H(c),(n,1)),c2,np.full(n,max(0,1-T*3.2)));
            if k in('cross',): col=np.where((np.arange(n)%2==0)[:,None],col,H('#ff5a8a'))
            if k=='willow': col=mixf(col,'#ff7a1a',np.full(n,min(1,T*.8)))
            splat(fw,X,Y,px,py,(.0058 if j==0 else .0038)*(1.15-.3*T),col*np.asarray(f*(1.9 if j==0 else .95)).reshape(-1,1),1.0 if j==0 else 2.0)
        E.append((x,y,c,max(0,1-T*2.4)))
        if T<.12: fw+=(np.exp(-(np.hypot(X-x,Y-y)/(.16))**1.3)*(1-T/.12)*1.6)[...,None]*H(c2)
        sm=np.exp(-(np.hypot(X-x,Y-y+.02*T)/(R*.8))**2)*np.clip(.5+fx.fbm(X*3+20,Y*3+20,0*X+.5+i,(64,64,64),4,i)*1.6,0,1)*(1-T)*T*.8; fw+=sm[...,None]*(H(c)*.35)
    im=sky*1.15+glow(fw*2.3,.75,.5)
    for x,y,c,k in E: im+=(np.exp(-np.hypot(X-x,(Y-y)*1.2)/.7)*k*.12)[...,None]*H(c)
    amb=sum(H(c)*k for x,y,c,k in E)+0*H('#fff')
    for sd,hm,c,k in((21,.30,'#2a1a56',.35),(22,.20,'#150e34',.95)):
        P,W=once(('sk',sd),lambda:skyline(X,y0,sd,0,hm)); m=once(('sm',sd),lambda:poly(X,P,2)); im=over(im,m,H(c)*(1+.0)+amb*.03); l=once(('sl',sd),lambda:splat(np.zeros_like(im),X,Y,W[:,0],W[:,1],.0036,pal(('#ffd890','#ffb860','#a8d8ff','#ffe8c0','#ff9ad0'),W[:,2].astype(int))*W[:,3:4]*2.3*k,0.0)); im+=l*m[...,None]
    tx=.52; tw=once('ftw',lambda:poly(X,[[(tx-.045,y0-.02),(tx-.018,y0+.25),(tx-.012,y0+.42),(tx+.012,y0+.42),(tx+.018,y0+.25),(tx+.045,y0-.02)],[(tx-.05,y0+.40),(tx-.035,y0+.45),(tx+.035,y0+.45),(tx+.05,y0+.40),(tx+.02,y0+.38),(tx-.02,y0+.38)],[(tx-.006,y0+.45),(tx,y0+.66),(tx+.006,y0+.45)]],3)); im=over(im,tw,'#1a1240'); im+=(np.exp(-((Y-y0-.42)/.008)**2)*(np.abs(X-tx)<.044)*1.6)[...,None]*H('#ff5ad8'); splat(im,X,Y,tx,y0+.66,.008,H('#ff3a4a')*3*(.5+.5*sin(4*t)),1.0); im=mirror(im,X,Y,y0,t,.02,.8,'#d0d0ff',9,3); return glow(im,1.0,.25)
# ---------- Goldschatz ----------
def coinmesh(m,r=1.0,h=.09):
    pr=[(0,h*.55),(r*.76,h*.55),(r*.80,h*.95),(r*.95,h),(r,h*.8),(r,-h*.8),(r*.95,-h),(r*.80,-h*.95),(r*.76,-h*.55),(0,-h*.55)]; o=lathe(pr,m,seg=40); s=plate(star2(5,.5*r,.22*r),h*.5,m,(0,0,h*.62),(0,0,0),bev=.012); s2=plate(star2(5,.5*r,.22*r),h*.5,m,(0,0,-h*.62),(0,0,0),bev=.012); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[]
    for q in(o,s,s2): e=q.evaluated_get(dg); me=e.to_mesh(); b=len(V); M_=q.matrix_world; V+=[tuple(M_@v.co) for v in me.vertices]; F+=[[b+i for i in p.vertices] for p in me.polygons]
    for q in(o,s,s2): bpy.data.objects.remove(q)
    me=pymesh(V,F,'coin'); me.materials.append(m); me.polygons.foreach_set('use_smooth',[len(p.vertices)<20 and False or True for p in me.polygons]); return me
@bg('gold',n=72,ms=60,static=True,ss=72,glow=.45,thr=1.0,samples=14)
def _():
    view((0,-7,2.5),(0,3,1.35),44); world('#ffe0a0','#a8601a','#2a1404',.62); area((-4,-4,6),e=620,size=2.5,col='#fff2d0',target=(0,1,0)); area((4.5,-2,4),e=380,size=2,col='#ffc070',target=(0,2,1)); area((0,7,5),e=700,size=3,col='#ffb040',target=(0,2,1)); q=np.random.default_rng(4); g1=mat('gold','#ffc23a',r=.17); g2=mat('gold','#ffd76a',r=.13); g3=mat('gold','#f0a020',r=.22); sv=mat('chrome','#dfe4f0',r=.14); K=[coinmesh(m) for m in(g1,g2,g3,sv)]
    h=lambda x,y:1.55*np.exp(-((x+2.7)**2/3.2+(y-2.4)**2/3))+1.9*np.exp(-((x-2.9)**2/3.4+(y-3.2)**2/3.4))+2.5*np.exp(-((x-.2)**2/7+(y-7)**2/5))+.22*np.exp(-((x)**2/9+(y+1)**2/3)); n=5200; y=-3.6+12*q.random(n)**.95; x=q.uniform(-1,1,n)*(4.6+.62*(y+3.6))*.86; e=.02; z=h(x,y); nx,ny=-(h(x+e,y)-z)/e,-(h(x,y+e)-z)/e; addo('fl',meshq([(-20,-9,-.06),(20,-9,-.06),(20,14,-.06),(-20,14,-.06)],[(0,1,2,3)]),mat('gloss','#7a4208',r=.4)); terrain(lambda a,b:h(a,b-7)-.10,3,17,1.2,120,120,None,mat('gold','#a86a10',r=.35)).location=(0,-7,0)
    for i in range(n): v=Vector((nx[i]+q.normal(0,.35),ny[i]+q.normal(0,.35),1)).normalized(); o=link(bpy.data.objects.new('c',K[(0,0,1,1,2,0,3 if i%5==0 else 1)[i%7]])); s=.19*q.uniform(.9,1.1); o.scale=(s,s,s); o.location=(x[i],y[i],z[i]+q.uniform(0,.07)); o.rotation_euler=(v.to_track_quat('Z','Y')@Euler((0,0,q.uniform(0,6))).to_quaternion()).to_euler()
    gems=[('#ff1a4a',.24),('#1a8aff',.22),('#1aff7a',.22),('#c83aff',.23),('#ffffff',.2)]
    for i in range(34): a,b=q.uniform(-4.2,4.2),q.uniform(-2.8,5); c,s=gems[i%5]; s*=q.uniform(.7,1.25); brill((a,b,float(h(np.array([a]),np.array([b]))[0])+.16),s,mat('glass',c,r=.0,ior=1.75,tr=.75,em=.35),(q.uniform(-35,35),q.uniform(-35,35),q.uniform(0,90)))
    wd=mat('matte','#6a2f14',r=.55,noise='#3f1a0a',nscale=5,bump=.4,bscale=12,coat=.3); P=[box((0,-.62,.42),(1.05,.07,.42),wd,bev=.03),box((0,.62,.42),(1.05,.07,.42),wd,bev=.03),box((-1.0,0,.42),(.07,.62,.42),wd,bev=.03),box((1.0,0,.42),(.07,.62,.42),wd,bev=.03)]+[box((x,-.66,.42),(.09,.07,.44),g1,bev=.02) for x in(-.98,-.4,.4,.98)]+[box((0,-.67,z),(1.08,.06,.05),g1,bev=.02) for z in(.05,.82)]+[box((0,-.74,.66),(.16,.05,.19),g2,bev=.04),cyl((0,-.8,.68),.045,.05,mat('matte','#1a0a04'),(90,0,0))]
    V=[];N=14   # offener Deckel
    for i in range(N+1): a=pi*i/N; V+=[(s*1.08,-.66*math.cos(a),.62*math.sin(a)) for s in(-1,1)]
    D=addo('dk',pymesh(V,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(N)]+[tuple(i*2 for i in range(N+1)),tuple(i*2+1 for i in range(N+1))[::-1]]),wd,smooth_=False); so=D.modifiers.new('s','SOLIDIFY'); so.thickness=.08; R=[D]+[tube([(x,-.70*math.cos(a),.66*math.sin(a)) for a in np.linspace(0,pi,16)],.055,g1) for x in(-1.0,-.4,.4,1.0)]; dk=G(R); dk.location=(0,.66,.84); dk.rotation_euler=(math.radians(-68),0,0)
    dk.children; [setattr(o,'location',o.location) for o in R]; ch=G(P+[dk]); ch.location=(-.1,1.0,.32); ch.rotation_euler=(.05,.03,-.2); ch.scale=(1.18,)*3
    for i in range(240): o=link(bpy.data.objects.new('c',K[i%3])); a,b=q.uniform(-1,1),q.uniform(-.6,.6); o.scale=(.19,)*3; o.location=(-.1+a*1.05,1.0+b*1.0,1.28+.42*(1-a*a)*(1-b*b*2)*q.uniform(.6,1)); o.rotation_euler=(q.uniform(-.9,.9),q.uniform(-.9,.9),q.uniform(0,6))
    lamp((0,1.0,2.1),60,.3,'#ffd070'); kz=[]; m=g2   # Krone und Kelch
    kr=[lathe([(.5,0),(.52,.04),(.5,.1),(.5,.24),(.53,.28)],m,seg=48),torus((0,0,.05),.51,.05,m,(0,0,0)),]
    for i in range(8): a=tau*i/8; kr+=[plate([(-.17,0),(.17,0),(.12,.22),(0,.44),(-.12,.22)],.04,m,(.5*math.cos(a),.5*math.sin(a),.24),(90,0,math.degrees(a)+90)),ball((.5*math.cos(a),.5*math.sin(a),.71),.055,m),ball((.54*math.cos(a+.39),.54*math.sin(a+.39),.15),.06,mat('gloss',gems[i%4][0],em=.6,r=.05))]
    kr=G(kr); kr.location=(1.75,-.35,.42); kr.rotation_euler=(.22,-.28,.4); kr.scale=(.95,)*3; ke=lathe([(0,0),(.3,.01),(.31,.05),(.12,.1),(.06,.2),(.055,.4),(.1,.46),(.06,.52),(.2,.62),(.33,.82),(.36,1.12),(.33,1.12),(.29,.84),(0,.66)],g2,(-2.35,-.9,.28),(8,-14,0),48,.95); [ball((-2.35+.31*math.cos(a)-.16,-.9+.31*math.sin(a)-.1,1.12),.05,mat('gloss',gems[i%4][0],em=.6,r=.05)) for i,a in enumerate(np.linspace(pi,2*pi,5))]
    for i in range(30):   # fallende Münzen
        o=dyn(link(bpy.data.objects.new('c',K[i%3]))); s=.19*(1.0+.5*(i%7==0)); o.scale=(s,)*3; a,b=q.uniform(-3.6,3.6),q.uniform(-2.5,4); ph=q.random(); m1,m2=int(q.integers(1,4)),int(q.integers(1,4)); zz=float(h(np.array([a]),np.array([b]))[0]); A(lambda t,o=o,a=a,b=b,ph=ph,m1=m1,m2=m2,zz=zz:(setattr(o,'location',(a,b,5.6-(5.6-zz)*(((t*2+ph)%1)**1.25))),setattr(o,'rotation_euler',(tau*(m1*2*t+ph),tau*(m2*2*t+ph*3),ph*6))))
    kit.CP=np.stack([x,y,z+.12],1)[q.permutation(n)[:46]]; haze('#c8741a',.02,9)
def goldpost(o,X,Y,t):
    o['add']=o['add']+(shafts(X,Y,t,-.35,1.35,3,15,2.4)*.36)[...,None]*H('#ffd070'); x,y,z=proj(kit.CP); q=np.random.default_rng(3)
    for i in range(len(x)): f=max(0,sin(t*int(q.integers(1,3))+q.random()))**7; o['add']+=((fx.glint(X,Y,x[i],y[i],.10+.05*q.random())*f*1.7)[...,None]*H('#fff2c0')) if f>.02 else 0
    o['add']+=fx.parts(X,Y,t,60,5,(.05,1),(.002,.006),('#ffe08a','#ffc04a'),.08,((-1.8,1.8),(-1.1,1.1)),1.3,1.0,2)
REG['bg:gold'].update(bg=lambda X,Y,t:lg(Y,[(-.2,'#c8741a'),(.3,'#7a3c0c'),(1,'#2a1204')]),post=goldpost)
# ---------- Konfetti ----------
KC=('#ff2a5a','#2ad8ff','#ffd02a','#5aff6a','#b05aff','#ff7a2a','#ff5ad8','#4a7aff')
def stream(L,t,x,y0,sp,R,turns,c,w,ph,ln):   # Luftschlange als Kette flacher Stücke
    n=90; u=np.linspace(0,1,n); s=(ph+t*sp)%1; y=1.25+ln-(2.5+2*ln)*s+ln*u-ln*.0; a=tau*(turns*u+t*2+ph); px=x+R*np.cos(a)*(.6+.4*np.sin(u*5+ph*6))+.12*np.sin(u*3+tau*t+ph*5); z=np.sin(a); dx=np.gradient(px); dy=np.gradient(y); L.append((px,y,np.hypot(dx,dy)*.75,np.arctan2(dy,dx),z,np.full(n,w),c))
@bg('confetti',n=72,ms=60,crf=1)
def _(X,Y,t):
    r=np.hypot(X*.8,Y-.25); im=H('#6a2ae8')+(H('#1a0a4a')-H('#6a2ae8'))*smooth(0,1.5,r)[...,None]; a=np.arctan2(X,Y+.1)/tau; im=im*(1+.22*smooth(-.2,.2,np.sin(tau*(a*14+t)))*smooth(.05,.7,r))[...,None]; q=np.random.default_rng(1)
    for i in range(16): x,p,s=q.uniform(-1.8,1.8),q.random(),q.uniform(.06,.2); y=-1.25+2.5*((p+t)%1); d=np.hypot(X-x,Y-y); im+=((1-smooth(s*.85,s,d))*(.07+.06*smooth(.4*s,s,d)))[...,None]*H(KC[i%8])
    o=dict(c=im,a=np.ones((*X.shape,1))); C5=KC
    def lay(n,sd,s0,s1,sf,op,sp,shp):
        x,y,u,g=fall(n,sd,t,.15,sp,(-1.95,1.95),.09,(1,3)); ph=g.random(n); sh=g.choice(shp,n); flat(o['c'],X,Y,x,y,g.uniform(s0,s1,n),tau*(ph+t*g.choice((-1,1),n)*g.integers(1,3,n)),tau*(ph*3+t*g.integers(2,6,n)),pal(C5,g.integers(0,8,n))*1.05,sh,sf,op,np.where(sh==1,.62,1.0),1.0,o=o)
    lay(170,3,.009,.014,.12,.7,(1,1),(1,1,2)); L=[]; g=np.random.default_rng(8)
    for i in range(9): stream(L,t,-1.6+3.2*(i+.5)/9+g.uniform(-.1,.1),0,1,g.uniform(.05,.085),g.uniform(4,6),KC[(i*3)%8],g.uniform(.011,.017),g.random(),g.uniform(.7,1.1))
    for back in(1,0):
        for px,y,ln,an,z,w,c in L: k=(z<0) if back else (z>=0); cc=np.tile(H(c),(len(px),1))*(.42 if back else 1.0+.5*np.clip(z,0,1)[:,None]**3); ax=np.maximum(ln,w*.4)/w; flat(o['c'],X,Y,px[k],y[k],w[k],an[k],0,cc[k],1,.05,1,ax[k],0,o=o)
        if back: lay(150,4,.017,.026,.05,1,(1,2),(1,1,1,2,3))
    lay(60,5,.028,.04,.05,1,(2,2),(1,1,2,3)); lay(16,6,.07,.11,.85,.55,(2,3),(1,2)); im=o['c']; q=np.random.default_rng(4)
    for i in range(12): f=max(0,sin(2*t+q.random()))**5; im=im+(fx.glint(X,Y,q.uniform(-1.6,1.6),q.uniform(-.85,.85),.085)*f*1.1)[...,None]
    return glow(im,1.0,.3)
@bg('a-hearts',n=80,ms=62,samples=16,scale=.8,glow=.4,thr=1.0)
def _():
    view((0,-8,0),(0,0,0),44); world('#ffd8f0','#ff7ac0','#5a1a6a',.75); area((-4,-5,5),e=520,size=2.5,col='#fff0f4'); area((4,-3,-3),e=320,size=2.5,col='#ff8ae0'); area((3.5,4,4),e=520,size=2.5,col='#ffb0a0'); area((-4,4,-2),e=420,size=2.5,col='#c06aff'); q=np.random.default_rng(5)
    def hf(P): x,y,z=P[...,0],P[...,1],P[...,2]; a=np.sqrt(x*x+.06*0); zz=z-.62*np.sqrt(np.abs(x)+.004)*.92+.12; return (np.sqrt(x*x*1.0+zz*zz+(y*1.75)**2)-.62)*.62
    s_=S(hf,'#ffffff',(-.85,-.5,-.9),(.85,.5,1.0)); base=blob([s_],('gloss',{}),res=.035,sm=6); me=base.data; me.materials.clear(); base.hide_render=True; mk=[mat('gloss','#ff1a4a',r=.12,sss=.15),mat('gloss','#ff4a9a',r=.12,sss=.2),mat('glass','#ff5a9a',r=.02,ior=1.42,tr=.85),mat('metal','#ff8ab8',r=.14,met=1),mat('pearl','#ffd0e8',r=.15,film=430),mat('glass','#c85aff',r=.02,ior=1.42,tr=.85),mat('gloss','#ff7a5a',r=.12,sss=.2)]; me.materials.append(mk[0]); N=46
    for i in range(N):
        o=link(bpy.data.objects.new('h',me)); m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=6; o.material_slots[0].link='OBJECT'; o.material_slots[0].material=mk[i%7]; d=(0,1,2,2,1)[i%5]; y=(-3.0,.5,5.5)[d]+q.uniform(-.8,.8); D=y+8; hw=D*.404; s=q.uniform(.26,.5)*(1,1.0,1.15)[d]; x=(-1+2*((i*.618034)%1))*hw*1.72; ph=(i*.381966*1.7)%1; sp=2 if d==0 else 1; tw=int(q.choice((-1,1))); w=q.uniform(.05,.16); a0=q.uniform(-.35,.35)
        if d==0: x=np.sign(x)*max(abs(x),hw*.7)
        o.scale=(s,)*3; H_=hw+1.1*s; A(lambda t,o=o,x=x,y=y,H_=H_,ph=ph,sp=sp,tw=tw,w=w,a0=a0:(setattr(o,'location',(x+w*sin(t+ph*7),y,H_-2*H_*((ph+sp*t)%1))),setattr(o,'rotation_euler',(.2*sin(t+ph*3),a0+.25*sin(t+ph*5),tau*(tw*t+ph) if ph<.55 else .7*sin(t+ph*9)))))
def heartbg(X,Y,t):
    im=lg(Y,[(-1,'#a81a7a'),(0,'#ff5aa8'),(1,'#ffb0c8')]); r=np.hypot(X-.0,Y-.1); im+=(np.exp(-(r/.8)**2)*.35)[...,None]*H('#fff0f0'); q=np.random.default_rng(3); x,y,u,g=fall(34,11,t,.25,(1,1),(-1.9,1.9),.06,(1,2)); s=g.uniform(.05,.17,34); o=dict(c=im,a=np.ones((*X.shape,1))); flat(o['c'],X,Y,x,y,s,.35*np.sin(tau*(t+g.random(34))),0,pal(('#ffffff','#ffe0f0','#ff8ac8'),g.integers(0,9,34)),3,.5,.2,o=o); return o['c']
REG['bg:a-hearts'].update(bg=heartbg,post=lambda o,X,Y,t:o.__setitem__('add',o['add']+fx.parts(X,Y,t,46,6,(.05,-1),(.003,.008),('#ffffff','#ffd0f0'),.06,((-1.8,1.8),(-1.1,1.1)),1.1,1.0,2)))
