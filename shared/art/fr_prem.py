# Premium-Rahmen und Level-Belohnungen
from run import *
from fr_fx import *
from fr_anim import shroom,bfly
@item('frame','w-cyber',light=dict(rim='#2af0ff',rim2='#ff3ab8',key=.9,rimk=1.7),glow=.55,n=48,post=lambda o,X,Y,t:cyb(o,X,Y,t))
def _():
    dk=mat('metal','#1c2438',r=.3); cy=mat('glow','#2af0ff',em=2.6)
    for s in(0,1):
        a0=pi*s; pts=lambda R0,R1,b0,b1:[P2(a,R0)[::2] for a in np.linspace(b0,b1,16)]+[P2(a,R1)[::2] for a in np.linspace(b1,b0,16)]; g=G([plate(pts(1.03,1.13,a0+.35,a0+pi-.35),.07,dk,(0,0,0),(90,0,0),.012),plate(pts(1.13,1.21,a0+.9,a0+1.7),.09,dk,(0,0,0),(90,0,0),.012),tube([P2(a,1.08,-.055) for a in np.linspace(a0+.42,a0+pi-.42,30)],.009,cy),*[box(P2(a0+1.0+.12*i,1.17,-.06),(.018,.01,.03),mat('glow','#ff3ab8',em=2.4),(0,90-math.degrees(a0+1.0+.12*i),0),0) for i in range(6)]]); A(lambda t,g=g:g.rotation_euler.__setitem__(1,.35*sin(t)))
    for i in range(3): g=G([plate([(-.09,-.05),(.09,-.05),(.05,.07),(-.05,.07)],.06,mat('gloss','#e8f8ff',em=.4),(0,0,0)),plate([(-.04,-.03),(.04,-.03),(0,.04)],.08,mat('glow','#ffb02a',em=2.5),(0,0,0))]); A(lambda t,g=g,i=i:out(g,-tau*t/3+tau*i/3,1.31,-.05))
def cyb(o,X,Y,t):
    r,a=RA(X,Y); c=fx.H('#2af0ff'); p=fx.H('#ff3ab8'); o['add']+=(band(r,1.42,.006)*segs(a,3,.72,t*3*1/1*(1/3)*3,.002)*1.6)[...,None]*c+(band(r,1.38,.013,4)*segs(a,60,.45,-t*5,.001)*segs(a,3,.4,t*3,.002)*1.3)[...,None]*c+(band(r,1.47,.005)*segs(a,4,.3,-t*4,.002)*1.6)[...,None]*p+(band(r,1.255,.004)*.6)[...,None]*c; q=(a*48)%1; h=(np.floor(a*48)*7919%13)/13; lv=.5+.5*np.sin(tau*(t*2+h)); o['add']+=((r>1.225)*(r<1.235+.05*lv)*(np.abs(q-.5)<.28)*segs(a,2,.36,.12,.002)*.9)[...,None]*c; s=(a-t)%1; o['add']+=(np.exp(-(1-s)*14)*smooth(1.02,1.05,r)*smooth(1.5,1.4,r)*.35)[...,None]*c
@item('frame','w-koi',light=None,glow=.35,n=48,samples=40,post=lambda o,X,Y,t:kop(o,X,Y,t))
def _():
    world('#e8fff8','#5a9aa0','#0a3a44',.8); area((-2.5,-5,3),e=300,size=2,col='#fff4d8'); area((3,-4,-1),e=90,size=2,col='#8ae8ff'); K=[]
    pat=[[('#ff4a1a',(-.2,0),.15),('#ff4a1a',(.14,.03),.15),('#ff4a1a',(.38,-.02),.07)],[('#1c1a24',(-.26,-.04),.1),('#1c1a24',(.0,.04),.14),('#ff9a1a',(.26,-.03),.1)],[('#ffb01e',(-.1,0),.3),('#ffb01e',(.3,0),.2)]]
    for i in range(3):
        b=blob([E((-.08,0,0),(.36,.1,.12),'#fdf8f0'),C((.2,0,0),(.48,0,0),.065,.025,'#fdf8f0')],('gloss',dict(r=.1,sss=.3)),k=.1,res=.016,paint=[E((x,-.08,z),(q,.2,q*.85),c) for c,(x,z),q in pat[i]]); fm=mat('gloss',['#ffb09a','#f4ead8','#ffe0a0'][i],alpha=.8,r=.2,film=300); tl=plate(spl([(0,0),(.16,.14),(.38,.18),(.28,.02),(.36,-.16),(.15,-.13)],24,True),.008,fm,(0,0,0)); pf=[plate(spl([(0,0),(.05,s*.13),(.16,s*.2),(.18,s*.08)],16,True),.008,fm,(-.2,-.02,s*.08)) for s in(-1,1)]; ey_=[ball((-.33,-.07,s*.07),.02,mat('gloss','#0a0810')) for s in(-1,1)]; g=G([b,tl,*pf,*ey_]); K.append((g,b.data,np.array([v.co for v in b.data.vertices]),tl,pf,i))
    def an(t):
        for g,me,bs,tl,pf,i in K:
            a=tau*(t+i/3); w=lambda x:.075*np.sin(x*5-tau*4*t+i)*np.clip(x+.25,0,1); c=bs.copy(); c[:,2]+=w(c[:,0])-.4*c[:,0]**2; me.vertices.foreach_set('co',c.ravel()); me.update(); tl.location=(.46,0,float(w(np.array(.46)))-.085); tl.rotation_euler=(pi/2,.3-.4*math.cos(2.3-tau*4*t+i),0)
            for s,p in zip((-1,1),pf): p.rotation_euler=(pi/2,.25*sin(3*t+i*.3)*s,0)
            R=1.27; g.scale=(.98,)*3; g.location=(R*math.cos(a),-.2,R*math.sin(a)); g.rotation_euler=(0,pi/2-a,0)
    A(an)
    for a,q in((.6,.17),(.95,.11),(3.5,.18),(3.95,.1),(5.2,.14)): x,_,z=P2(a,1.36); p=[(0,0)]+[(q*math.cos(b),q*math.sin(b)) for b in np.linspace(.25,tau-.25,36)]; l=plate(p,.012,mat('gloss','#3fae4a',r=.35),(x,-.5,z),(90,a*50,0),.006); sway(l,5,1,a)
    lt=G([(lambda l,j,q:(setattr(l,'rotation_mode','QUATERNION'),setattr(l,'rotation_quaternion',Quaternion((0,1,0),tau*q/(8-j*2)+j*.4)@Quaternion((1,0,0),.3+.4*j)),l)[-1])(leaf(.17-.03*j,.055,m=mat('skin',['#ff9acc','#ffc0e0','#ffe8f4'][j],sss=.6),cup=.5),j,q) for j in range(3) for q in range(8-j*2)]+[ball((0,-.06,0),.03,mat('gloss','#ffd84a'))]); lt.location=P2(3.72,1.33,-.62); sway(lt,6)
def kop(o,X,Y,t):
    r,a=RA(X,Y); n=1-np.abs(fx.pn(a*16,(r-1)*4+20,t*3,(16,64,3),5)); m=1-np.abs(fx.pn(a*22,(r-1)*5+31,t*3+1,(22,64,3),9)); c=np.clip(n*m,0,1)**8; e=1.5+.025*np.sin(tau*(a*9+t))+.02*np.sin(tau*(a*14-t)); b=smooth(.975,1.0,r)*smooth(e+.015,e-.015,r); w=fx.H('#0a5a62')*(1-smooth(1.0,1.5,r))[...,None]+fx.H('#0f8a8a')*smooth(1.0,1.5,r)[...,None]+(c*.5)[...,None]*fx.H('#8affea'); A_=o['a']; o['c']=o['c']+w*b[...,None]*(1-A_); o['a']=np.maximum(A_,(b*.93)[...,None]); o['add']+=(c*.12*b+band(r,e-.01,.013)*.75+band(r,1.0,.016)*.9)[...,None]*fx.H('#d8fff4')
@item('frame','w-storm',light=None,flat=1,glow=0,n=48,ms=60,mask=0,post=lambda o,X,Y,t:sto(o,X,Y,t))
def _(): pass
def sto(o,X,Y,t):
    r,a=RA(X,Y); n=fx.fbm(a*9,(r-1)*2.6+20,t*2,(9,64,2),6,3); n2=fx.fbm(a*9+.18,(r-1.03)*2.6+20,t*2,(9,64,2),6,3); L=1.27+.1*np.sin(tau*(a*2+.1))*.6+n*.42; m=smooth(L+.06,L-.12,r)*smooth(.96,1.02,r); lit=np.clip(.55+(n-n2)*2.6+.35*Y+n*.6,0,1.4); K=[(.12,.35,2,.05),(.17,.38,5,.035),(.45,.82,9,.05),(.5,.1,12,.035),(.74,.62,15,.05),(.9,.95,21,.04)]; fl=np.zeros(X.shape); B_=np.zeros(X.shape)
    for at,pa,sd,w in K:
        k=pulse(t,at,w)
        if k<.02: continue
        x,y=P2(tau*pa,1.2)[::2]; fl+=np.exp(-((X-x)**2+(Y-y)**2)/.16)*k*1.6; rg=np.random.default_rng(sd); a0=tau*pa; pts=[P2(a0-.42+.84*u,1.17+.16*math.sin(u*9+sd)+rg.normal(0,.03))[::2] for u in np.linspace(0,1,6)]; p=np.concatenate([fx.bolt(pts[j],pts[j+1],rg,.2,3)[(j>0):] for j in range(5)]); B_+=fx.draw_line(X,Y,p,.013,1.7)*k*3+fx.draw_line(X,Y,p,.07,1.0)*k*.8
        q=p[len(p)//2]; e=q*1.3+rg.normal(0,.08,2); B_+=fx.draw_line(X,Y,fx.bolt(q,e,rg,.2,4),.009,1.7)*k*2
    c=fx.ramp(lit,[(0,'#0c1024'),(.5,'#2f3860'),(.9,'#7886b8'),(1.4,'#c8d4f4')]); c=c+fl[...,None]*fx.H('#8ab0ff')*(.4+.9*lit)[...,None]; o['c']=c*m[...,None]; o['a']=(m*.97)[...,None]; o['add']+=(B_*smooth(.98,1.02,r))[...,None]*fx.H('#c0dcff'); q=np.random.default_rng(8)
    for i in range(46):
        x=q.uniform(-1.35,1.35); y=1.0-2.5*((q.random()+t*2)%1); d=(np.exp(-((X-x+(Y-y)*.12)/.006)**2)*smooth(.07,.0,np.abs(Y-y))*.6)*smooth(1.0,1.04,r)*(Y<.4); o['add']+=d[...,None]*fx.H('#a8c8ff')
@item('frame','w-crystal',light=dict(rim='#ff9af0',rim2='#8ae8ff',key=1.0,fill=.9,rimk=1.8),glow=.45,n=48,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#ffffff',R=1.15,w=.25,k=.8,n=2),fx.add_glints(o['add'],X,Y,t,[(0,1.45,.44,0),(-.6,1.25,.34,.3),(.62,1.22,.34,.55),(-1.2,.2,.26,.75),(1.2,.15,.26,.15),(0,-1.2,.26,.4)],'#fff4ff',1.8),twk(o,X,Y,t,40,3,1.05,1.5,('#ffd0ff','#c8f0ff'),(.008,.015),1.4)) and None)
def _():
    rg=np.random.default_rng(5); cs=['#b04aff','#ff5ad8','#5a7aff','#4ad8ff','#d88aff']; ms=[mat('gloss',c,tr=.5,r=.03,ior=1.5,em=.28,film=340,coat=1) for c in cs]; torus((0,.03,0),1.04,.045,mat('gold','#ffd8a0',r=.15))
    def cl(a,L,w,y,m,lean=0): g=gem((0,0,0),w,L,m,tip=.34); out(g,a,1.02,y,rg.random()); b=g.rotation_euler[1]+lean; g.rotation_euler[1]=b; p=a/tau; A(lambda t:setattr(g,'scale',(1,1,1+.05*sin(2*t-p*3)))); 
    for i in range(13): x=(i-6)/6; cl(pi/2-x*1.15,.5*(1-.62*abs(x)**.8)+(.05 if i%2 else 0),.085*(1-.35*abs(x)),-.12+.05*(i%2),ms[(i*2)%5],-.12*x*0)
    for i in range(12): x=(i-5.5)/6; cl(pi/2-x*1.2,.26*(1-.4*abs(x)),.06,-.22,ms[(i*2+1)%5],rg.normal(0,.2))
    for i in range(34): a=pi/2+1.3+(tau-2.6)*i/33; cl(a,rg.uniform(.1,.2),rg.uniform(.035,.055),-.05,ms[i%5],rg.normal(0,.3))
@item('frame','w-galaxy',light=None,flat=1,glow=0,n=48,mask=0,post=lambda o,X,Y,t:gax(o,X,Y,t))
def _(): pass
def gax(o,X,Y,t):
    r,a=RA(X,Y); n,_,_=swirl(X,Y,t,7,5,2,3,3); m,_,_=swirl(X,Y,t,5,4,1,9,2.4); arm=.5+.5*np.cos(tau*(a*2+(r-1)*1.7-t)); f=smooth(.97,1.03,r)*np.clip(1-(r-1)/.52,0,1)**.8*smooth(1.58,1.4,np.maximum(abs(X),abs(Y))); d=np.clip(.35+n*1.3+arm*.75,0,1.6)*f; c1=fx.ramp(d,[(0,'#000000',0),(.3,'#1a0a5a',.7),(.65,'#6a2af0',1.2),(1.0,'#ff5ad0',1.6),(1.5,'#fff0ff',3)]); c2=fx.ramp(np.clip(m*1.8+.1,0,1.2)*f,[(0,'#000000',0),(.5,'#0a6af0',.9),(1,'#5af0ff',1.8)]); o['add']+=c1*.95+c2*.75; o['a']=np.maximum(o['a'],(np.clip(d*1.1,0,.8))[...,None]); o['add']+=(band(r,1.01,.02)*1.4)[...,None]*fx.H('#ffb8f8'); q=np.random.default_rng(4)
    for i in range(120): R=1.03+.5*q.random()**1.3; A_=tau*(q.random()+t*(1 if R<1.2 else 0 if i%2 else 1)); s=q.uniform(.005,.012); o['add']+=(fx.dot(X,Y,R*math.cos(A_),R*math.sin(A_),s)*(.6+.6*sin(2*t+q.random()))*1.6)[...,None]*fx.H(['#ffffff','#ffd8f8','#b8e8ff','#fff0b8'][i%4])
    fx.add_glints(o['add'],X,Y,t,[(-.95,.7,.38,0),(1.0,.75,.3,.3),(.7,-1.05,.36,.6),(-.85,-.9,.26,.8)],'#fff0ff',1.7)
@item('frame','w-royal',light=dict(rim='#ffe8a0',rim2='#ff8a8a',key=1.35),glow=.35,n=48,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#fff4c0',R=1.1,w=.14,k=1.3,n=2),fx.add_glints(o['add'],X,Y,t,[(0,1.48,.42,0),(-.42,1.38,.3,.3),(.42,1.38,.3,.6),(-1.14,0,.28,.45),(1.14,0,.28,.9),(0,-1.18,.3,.2)],'#fff6d8',1.7)) and None)
def _():
    go=mat('gold','#ffb52e',r=.16); g2=mat('gold','#ffdc7a',r=.12); torus((0,0,0),1.1,.075,mat('gloss','#a80a2a',r=.12)); torus((0,-.02,0),1.02,.03,go); torus((0,-.02,0),1.19,.03,go)
    for i in range(24):
        a=tau*i/24+pi/2
        if i%6: out(ball((0,0,0),.034,mat('pearl','#fff4e8')) if i%2 else plate([(0,-.06),(.035,0),(0,.06),(-.035,0)],.03,g2,(0,0,0),bev=.008),a,1.105,-.075)
        s=tube(spl([(-.1,0,0),(-.05,0,.07),(.03,0,.08),(.05,0,.02),(.0,0,.02)],10),.014,go); out(s,a,1.21,-.01)
    for a,c in((0,'#2a7aff'),(pi,'#2a7aff'),(-pi/2,'#2ad87a')): p=P2(a,1.12,-.1); brill(p,.095,mat('gloss',c,em=.55,r=.02,coat=1),(80,0,0)); torus(p,.1,.02,g2); [ball((p[0]+.135*math.cos(q),-.1,p[2]+.135*math.sin(q)),.02,g2) for q in np.linspace(0,tau,8,endpoint=False)]
    ks=[(-.46,1.36),(-.24,1.4),(0,1.5),(.24,1.4),(.46,1.36)]; b=[]; L=spl([(-.5,.0),(-.25,-.05),(0,-.065),(.25,-.05),(.5,.0)],24)
    out_=[(-.42,0),(-.5,.3),(-.3,.13),(-.24,.33),(-.12,.14),(0,.42),(.12,.14),(.24,.33),(.3,.13),(.5,.3),(.42,0)]+[(x,-.055*(1-(x/.42)**2)) for x in np.linspace(.42,-.42,12)[1:-1]]; gc=mat('gloss','#ffb01e',r=.16,met=.5); b+=[plate(out_,.09,gc,(0,0,0),(90,0,0),.02),plate([(x*.86,z*.8+.03) for x,z in out_],.02,mat('gloss','#c8102e',r=.3),(0,.03,0)),tube([(x*.86,-.09,z+.012) for x,z in L],.03,g2)]+[ball((x,-.04,z+.02),.035,mat('gloss',c,em=.5,r=.04)) for x,z,c in((-.5,.32,'#ff2a4a'),(-.24,.35,'#2ad8ff'),(0,.45,'#ff2a4a'),(.24,.35,'#2ad8ff'),(.5,.32,'#ff2a4a'))]+[brill((x,-.12,z),s,mat('gloss',c,em=.6,r=.02,coat=1),(80,0,0)) for x,z,s,c in((0,.09,.07,'#ff1a3a'),(-.22,.06,.045,'#2a9aff'),(.22,.06,.045,'#2a9aff'))]; g=G(b); g.location=(0,-.05,1.1); A(lambda t:(g.location.__setitem__(2,1.1+.02*sin(2*t)),g.rotation_euler.__setitem__(1,.035*sin(t))))
def scaled(NA,NB,R,rf,col,m,twist=0,y0=0,span=(0,1)):   # Schlangenkörper mit Schuppenreihen
    v=[];f=[]; c=[]
    for i in range(NA+1):
        u=i/NA; a=tau*(span[0]+(span[1]-span[0])*u); q=rf(u)
        for j in range(NB): b=tau*(j+.5*(i%2))/NB; v.append(((R+q*math.cos(b))*math.cos(a),q*math.sin(b)+y0,(R+q*math.cos(b))*math.sin(a))); c.append(col(u,b))
    return v,c
def serpent(R,rad,c1,c2,belly,span,kind,sc=.55,N=230,M_=13):
    """Schuppiger Körper entlang des Kreises: jede Schuppe eine kleine gewölbte Raute."""
    o=[];V=[];F=[];C_=[]; a0,a1=span
    for i in range(N):
        u=i/(N-1); a=a0+(a1-a0)*u; q=rad(u)
        for j in range(M_):
            b=tau*(j+.5*(i%2))/M_; n=np.array((math.cos(b)*math.cos(a),math.sin(b),math.cos(b)*math.sin(a))); tg=np.array((-math.sin(a),0,math.cos(a)))*(1 if a1>a0 else -1); s_=np.cross(tg,n); p=np.array((R*math.cos(a),0,R*math.sin(a)))+n*q; L=abs(a1-a0)*R/N*1.45; W=pi*q/M_*1.12; k=len(V); lift=n*q*.17
            V+=[p-tg*L+n*q*.02,p+s_*W,p+tg*L*1.1+lift,p-s_*W,p+n*q*.13]; F+=[(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)]; bl=smooth(.3,.8,-math.cos(b)); base=lin(c1)+(lin(c2)-lin(c1))*(.5+.5*math.sin(u*46+j*.9))**2; C_+=[base*(1-bl)+lin(belly)*bl]*5
    ob=addo('sp',pymesh(V,F),None,smooth_=False); at=ob.data.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.array(C_),np.ones(len(C_))].astype(np.float32).ravel()); ob.data.materials.append(mat(kind[0],'@col',**kind[1])); core=tube([P2(a,R) for a in np.linspace(a0,a1,80)],[max(.003,rad(u)*.98) for u in np.linspace(0,1,80)],mat('matte',c1)); return [ob,core]
def dhead(c,c2,iv,eye,mt=('gold',dict(r=.24)),mane=None):   # Drachenkopf, schaut nach +X, in der XZ-Ebene
    iv=mat('gloss',iv,r=.2); h=blob([E((-.05,0,.02),(.2,.15,.15),c),C((.05,0,.02),(.4,0,-.02),.13,.075,c),E((.42,-.05,.03),(.06,.045,.045),c),E((.42,.05,.03),(.06,.045,.045),c),*[C((-.12,s*.1,.12),(.14,s*.08,.13),.04,.045,c) for s in(-1,1)],E((-.08,-.09,-.06),(.12,.1,.1),c)],mt,k=.05,res=.012,sub=[E((.47,-.07,.04),(.02,.03,.018),'#2a0804')]); j=G([blob([C((-.02,0,-.1),(.36,0,-.13),.085,.05,c)],mt,k=.05,res=.013,paint=[E((.2,0,-.06),(.24,.05,.035),'#c81a1a')])],(-.05,0,-.08)); th=[cone((x,-.06,-.065),.014,l,iv,(180,0,0),bev=0) for x,l in((.4,.08),(.32,.05),(.25,.045),(.18,.04))]; e=[ball((.06,-.125,.07),(.05,.035,.042),mat('glow',eye,em=2.2)),ball((.075,-.155,.07),(.011,.012,.034),'#0a0204'),blob([C((-.02,-.13,.11),(.13,-.12,.1),.02,.018,c2)],mt,res=.01)]
    hn=[tube(spl([(-.1,-.07,.12),(-.24,-.1,.24),(-.42,-.09,.27),(-.52,-.08,.36)],12),[.045-.0036*i for i in range(12)],iv),tube(spl([(-.14,-.1,.0),(-.28,-.14,.04),(-.4,-.12,.0)],8),[.03-.0036*i for i in range(8)],iv)]; wk=G([tube(spl([(.42,-.07,0),(.55,-.1,-.08),(.62,-.1,.06),(.76,-.1,-.02)],12),[.013-.001*i for i in range(12)],mat('gold','#ffe08a'))],(.42,0,0)); sway(wk,14,2); ob=[h,j,*th,*e,*hn,wk]
    if mane: m=blob([C((-.2,.03,.1),(-.24,.03,-.12),.07,.08,mane)],res=.02); fur(m,5000,.15,combf=lambda p:np.c_[np.zeros(len(p))-2.6,np.zeros(len(p))+.1,p[:,2]*3+.2],w=.006,jit=.25,colf=lambda p,q:q*np.random.default_rng(1).uniform(.4,1.3,(len(p),1))); ob.append(m)
    return G(ob),j
@item('frame','w-ouroboros',light=dict(rim='#ffd08a',rim2='#7affc8',key=1.25,rimk=1.5),glow=.4,n=48,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#fff0b0',R=1.12,w=.12,k=.9),o['add'].__iadd__(fx.parts(X,Y,t,26,6,(.08,1),(.008,.018),('#ffd04a','#5affb8'),.12,((-1.4,1.4),(-1.4,1.5)),1.6))) and None)
def _():
    hx=.62; b=serpent(1.13,lambda u:.03+.1*min(1,u*3.2)**.7,'#0f9a5a','#2ae88a','#ffd86a',(hx-tau+.16,hx-.12),('metal',dict(r=.25,met=.75,em=.05))); sp=[]
    for i in range(44): u=(i+1)/45; a=hx-tau+.16+(tau-.28)*u; c=cone((0,0,0),.03,.12*min(1,u*3)+.02,mat('gold','#ffb52e'),bev=0); out(c,a,1.13+.03+.1*min(1,u*3.2)**.7+.02,0); c.rotation_euler[1]+=.45; sp.append(c)
    h,j=dhead('#14a862','#ffb52e','#fff0c8','#ffb01a',('metal',dict(r=.25,met=.7)),'#ff8a1a'); h.scale=(1.25,1.25,-1.25); h.location=P2(hx-.02,1.15,-.12); h.rotation_euler=(0,-(hx+pi/2)-.2,0); j.rotation_euler[1]=.42; g=G([*b,*sp,h]); A(lambda t:(g.rotation_euler.__setitem__(1,-tau*t),j.rotation_euler.__setitem__(1,.36+.14*sin(2*t))))
@item('frame','w-phoenix',light=dict(rim='#ffd04a',rim2='#ff3a6a',key=1.0,rimk=1.4),glow=.45,n=48,mask=0,post=lambda o,X,Y,t:phf(o,X,Y,t))
def _():
    C3=['#ffe27a','#ffb01e','#ff6a10','#e02a14','#b8142a']
    def fea(L,w,col): p=[(w*math.sin(pi*u)**.6*(1-u*.35)*s,L*u) for s,U in((1,np.linspace(0,1,12)),(-1,np.linspace(1,0,12)[1:-1])) for u in U]; return G([plate(p,.012,mat('gloss',col,r=.3,em=.55),(0,0,0),(90,0,0),.007,bres=1),tube([(0,-.016,.02),(0,-.016,L*.9)],[.01,.003],mat('glow','#ffe08a',em=1.6))])
    for s in(-1,1):
        for ly,(n,L0,L1,y) in enumerate(((16,.34,.62,.1),(14,.24,.4,.02),(12,.15,.25,-.06))):
            for i in range(n): u=i/(n-1); a=pi/2+s*(2.75-2.35*u); f=fea((L0+(L1-L0)*math.sin(pi*min(1,u*.75+.12)))*.8,.075-.01*ly,C3[max(0,3-ly-(i%2))]); out(f,a,1.0+.01*ly,y); b=f.rotation_euler[1]+s*(.95-.45*u)*-1; A(lambda t,f=f,b=b,u=u,s=s:f.rotation_euler.__setitem__(1,b-s*.13*sin(2*t-u*.35)))
    hd=blob([E((0,-.1,1.22),(.13,.12,.125),'#ffb01e'),C((0,-.05,1.12),(0,.0,1.0),.11,.14,'#ff8a1a')],('gloss',dict(em=.3)),k=.06,res=.014); fur(hd,8000,.035,(0,.2,-.8),w=.006); bk=tube([(0,-.2,1.21),(0,-.29,1.2),(0,-.33,1.13)],[.045,.03,.005],mat('gloss','#ff7a1a')); e=[ball((s*.06,-.205,1.255),(.026,.02,.026),mat('gloss','#fff4c0',em=1.2)) for s in(-1,1)]+[ball((s*.06,-.222,1.252),(.012,.012,.014),'#1a0604') for s in(-1,1)]; ct=[fea(.27-.04*abs(i),.03,C3[2]) for i in(-2,-1,0,1,2)]; [(setattr(c,'location',(.022*i,-.08,1.31)),setattr(c,'rotation_euler',(-.1,.32*i,0))) for c,i in zip(ct,(-2,-1,0,1,2))]; g=G([hd,bk,*e,*ct],(0,0,1.1)); sway(g,7)
def phf(o,X,Y,t):
    c=dict(c=0*o['c'],a=0*o['a'],add=np.zeros_like(o['add'])); ringfire(c,X,Y,t,fx.FIRE,.75,.34); o['add']+=c['add']*(1-.75*np.clip(o['a'],0,1)); o['add']*=smooth(.96,1.01,np.hypot(X,Y))[...,None]*1.0+.0; o['add']+=fx.parts(X,Y,t,34,6,(.1,1),(.007,.016),('#ffd04a','#ff6a2a'),.14,((-1.4,1.4),(-1.3,1.5)),1.8)*smooth(1.0,1.05,np.hypot(X,Y))[...,None]
# ---------- Level-Belohnungen ----------
@item('frame','lv-boost',light=dict(rim='#5affc8',rim2='#5a9aff',key=1.1,rimk=1.6),glow=.5,n=40,post=lambda o,X,Y,t:bst(o,X,Y,t))
def _():
    dk=mat('gloss','#142a3a',r=.15); torus((0,.04,0),1.07,.06,dk)
    for s in(-1,1):
        for i in range(7):
            m=mat('glow','#3affb0',em=2,r=.5+i*.001+s*.0003); p=plate([(-.1,-.075),(0,.02),(.1,-.075),(.1,.01),(0,.105),(-.1,.01)],.05,m,(0,0,0),bev=.012); a=-pi/2+s*(.35+i*.4); out(p,a,1.17,-.05); p.rotation_euler=(pi/2,0,0); g=G([p]); th=-(a-pi/2)+(pi/2 if s<0 else -pi/2); p.rotation_euler=(pi/2,0,0); p.location=(0,0,0); g.location=P2(a,1.16,-.05); g.rotation_euler=(0,-(a)+ (0 if s>0 else pi),0); A(lambda t,m=m,i=i:emset(m,.35+3.6*max(0,sin(t*2-i/7))**3))
    ar=G([plate([(0,.34),(.32,.02),(.14,.02),(.14,-.26),(-.14,-.26),(-.14,.02),(-.32,.02)],.12,mat('gloss','#ff9a0a',r=.16,met=.4),(0,0,0),bev=.03),plate([(0,.23),(.19,.06),(.08,.06),(.08,-.2),(-.08,-.2),(-.08,.06),(-.19,.06)],.16,mat('glow','#fff0a0',em=.9),(0,0,0),bev=.012)]); ar.scale=(.88,)*3; A(lambda t:(setattr(ar,'location',(0,-.15,1.2+.06*sin(2*t))),ar.rotation_euler.__setitem__(2,.5*sin(t))))
def bst(o,X,Y,t):
    r=np.hypot(X,Y); q=np.random.default_rng(2)
    for i in range(40): x=q.uniform(-1.4,1.4); u=(q.random()+t*(1+i%2))%1; y=-1.5+3*u; o['add']+=(np.exp(-((X-x)/.008)**2)*smooth(-.24,0,Y-y)*(Y<y)*min(1,6*u,6*(1-u))*.9*smooth(1.02,1.12,r))[...,None]*fx.H('#5affc0' if i%3 else '#fff0a0')
@item('frame','lv-dragon',light=dict(rim='#ff8a3a',rim2='#ffd04a',key=1.2,rimk=1.6),glow=.45,n=48,mask=0,post=lambda o,X,Y,t:ldr(o,X,Y,t))
def _():
    a0,a1=2.3+pi*2*.0-tau+.35,2.3; hx=pi*.36; b=serpent(1.12,lambda u:.02+.115*min(1,u*2.6)**.7,'#c81420','#ff4a1a','#ffc84a',(hx-tau+.32,hx),('metal',dict(r=.24,met=.6,em=.06))); sp=[]
    for i in range(46): u=(i+1)/47; a=hx-tau+.32+(tau-.32)*u; q=.02+.115*min(1,u*2.6)**.7; f=plate([(0,-.02),(.05,.0),(.01,.2),(-.05,.0)],.012,mat('gold','#ffb52e'),(0,0,0),(90,0,0),.006,bres=1); g_=G([f]); s=min(1,u*2.2); g_.scale=(s,1,s); out(g_,a,1.12+q,0); bb=g_.rotation_euler[1]+.5; A(lambda t,g_=g_,bb=bb,u=u:g_.rotation_euler.__setitem__(1,bb+.16*sin(2*t-u*4)))
    tf=[plate(spl([(0,0),(.09,.13),(.02,.34),(-.05,.13)],16,True),.012,mat('gloss','#ff8a1a',em=.4),(0,0,0),(90,0,0),.006) for _ in range(4)]; tg=G(tf); [f.rotation_euler.__setitem__(1,-.9+.6*i) for i,f in enumerate(tf)]; tg.location=P2(hx-tau+.32,1.12); tg.rotation_euler=(0,-(hx+.32)-0+pi,0); sway(tg,14,2)
    h,j=dhead('#d81a20','#ffb52e','#fff0c8','#ffe04a',('metal',dict(r=.25,met=.55)),'#ff7a10'); h.scale=(1.42,1.42,-1.42); h.location=P2(hx+.0,1.2,-.16); bb=-(hx+pi/2)-.1; on=lambda t:smooth(.3,.4,t)*(1-smooth(.76,.88,t)); A(lambda t:(setattr(h,'rotation_euler',(0,bb+.09*sin(t),0)),j.rotation_euler.__setitem__(1,.12+.4*on(t))))
    for a,s in((-.5,1),(3.9,-1)): 
        cl=G([blob([E((0,0,0),(.09,.08,.07),'#d81a20')],('metal',dict(r=.25,met=.6)),res=.02)]+[tube(spl([(x,-.03,-.02),(x*1.8,-.12,-.1),(x*1.5,-.14,-.2)],6),[.03,.028,.024,.018,.01,.003],mat('gold','#ffd86a')) for x in(-.06,0,.06)]); out(cl,a,1.04,-.14); cl.rotation_euler[1]+=0
def ldr(o,X,Y,t):
    on=smooth(.3,.4,t)*(1-smooth(.76,.88,t)); r=np.hypot(X,Y); hx=pi*.36; p=np.array(P2(hx,1.16)[::2]); d0=np.array((-math.sin(hx+.02),math.cos(hx+.02))); x0,y0=p+d0*.6+np.array((.0,-.12))
    if on>0:
        a=np.arctan2(Y,X); a0=math.atan2(y0,x0); u=((a-a0)%tau)*1.2; v=r-1.2-.06*u; w=.05+.2*np.clip(u,0,1.3); f=fx.fbm(u*3-t*9+30,v*5+30,t*3,(9,64,3),4,2); d=np.exp(-(v/w)**2*1.7)*smooth(-.0,.08,u)*(1.2-.75*u+f*1.0)*on*(u<2.2); o['add']+=fx.ramp(np.clip(d,0,1.3),fx.FIRE)*smooth(.97,1.03,r)[...,None]
    o['add']+=fx.parts(X,Y,t,40,6,(.1,1),(.007,.017),('#ffd04a','#ff6a2a'),.14,((-1.4,1.4),(-1.3,1.5)),1.8)*smooth(1.0,1.05,r)[...,None]
@item('frame','lv-hole',light=None,flat=1,glow=0,n=48,mask=0,post=lambda o,X,Y,t:(bho(o,X,Y,t,[(0,'#000000',0),(.22,'#1a0a5a',.8),(.48,'#7a2aff',1.4),(.75,'#ff6ae8',1.9),(1.15,'#fff4ff',3.0)],-.5,.26,1.0),jet(o,X,Y,t)) and None)
def _(): pass
def jet(o,X,Y,t):
    r=np.hypot(X,Y); tl=-.5; ax=np.array((math.sin(-tl)*-1*-1,math.cos(tl))); ax=np.array((-math.sin(tl)*-1,math.cos(tl))); u=X*ax[0]+Y*ax[1]; v=X*ax[1]-Y*ax[0]; 
    for s in(-1,1): h=s*u-1.0; n=fx.fbm(v*5+30,h*4-t*6+30,t*2,(64,6,2),3,4+s); o['add']+=(np.exp(-(v/(.035+.09*np.clip(h,0,1)))**2)*smooth(0,.08,h)*np.clip(1.1-h*1.5+n*.7,0,1.3)*smooth(1.58,1.4,np.maximum(abs(X),abs(Y))))[...,None]*(fx.H('#5ac8ff')*1.4+.15)
    q=np.random.default_rng(6)
    for i in range(48): p=(q.random()+t)%1; R=1.5-.46*p**1.6; A_=tau*(q.random()+.55*p**2.2); f=min(1,p*5)*(1-smooth(.92,1,p)); [o['add'].__iadd__((fx.dot(X,Y,(R+.012*k)*math.cos(A_-.03*k),(R+.012*k)*math.sin(A_-.03*k),.012-.002*k)*f*(1-k*.25)*1.6)[...,None]*fx.H(['#ffffff','#d8a8ff','#a8e8ff'][i%3])) for k in range(4)]
@item('frame','lv-cosmos',light=dict(rim='#ffb8ff',rim2='#8af0ff',key=1.15,rimk=1.9),glow=.5,n=48,mask=0,post=lambda o,X,Y,t:lco(o,X,Y,t))
def _():
    from av_space import bandmat
    go=mat('gold','#ffb52e',r=.13); g2=mat('gold','#ffe08a',r=.1); torus((0,-.02,0),1.03,.032,go); N=11; K=[]
    for i in range(N):
        x=(i-(N-1)/2)/((N-1)/2); a=pi/2-x*1.08; h=.42*(1-.5*abs(x))*(1 if i%2==0 else .68); c=['#5af0ff','#ff5ad8','#ffe04a','#a86aff'][i%4]; g=G([plate(spl([(-.085,0),(-.07,h*.42),(-.022,h*.66),(0,h),(.022,h*.66),(.07,h*.42),(.085,0)],30),.05,go,(0,0,0),bev=.014),brill((0,-.05,h*.32),.048,mat('gloss',c,em=.9,r=.02,coat=1),(80,0,0)),ball((0,0,h+.03),.034 if i%2==0 else .024,mat('glow',c,em=2.4))]); out(g,a,1.05,-.05); K.append(g)
    tube([P2(pi/2-x,1.075,-.09) for x in np.linspace(-1.2,1.2,40)],.026,g2)
    for i in range(24): a=pi/2+1.32+(tau-2.64)*i/23; out(plate(star2(4,.05,.018) if i%2 else circ2(.02,16),.03,g2,(0,0,0),bev=.006),a,1.09,-.03)
    for i,(R,q,c,sp) in enumerate(((1.33,.115,['#ff8a3a','#ffd08a','#e8602a','#ffe8b8'],1),(1.4,.085,['#2a6af0','#8ae0ff','#2a8a4a','#ffffff'],1),(1.31,.07,['#b03af0','#ffa8f0','#7a1ad0','#ffa8f0'],1))): p=ball((0,0,0),q,bandmat(c)); g=G([p]+([torus((0,0,0),q*1.65,q*.13,mat('gloss','#ffe8b8',em=.25),(20,0,0),sc=(1,1,.3))] if i==0 else [])); A(lambda t,g=g,p=p,R=R,i=i:(setattr(g,'location',P2(-pi/2+1.15*sin(t+i/3)*1.0,R-.0,-.3 if cos(t+i/3)>0 else .5)),setattr(g,'scale',(1+.18*cos(t+i/3),)*3),p.rotation_euler.__setitem__(2,tau*t)))
def lco(o,X,Y,t):
    c=dict(c=0*o['c'],a=0*o['a'],add=np.zeros_like(o['add'])); gax(c,X,Y,t); k=(1-np.clip(o['a'],0,1)); o['add']+=c['add']*k*.85; o['c']+=c['c']*k; o['a']=np.maximum(o['a'],c['a']*.9); fx.add_glints(o['add'],X,Y,t,[(0,1.5,.46,0),(-.62,1.28,.32,.35),(.62,1.28,.32,.7)],'#ffffff',1.8); o['add']*=smooth(.965,1.01,np.hypot(X,Y))[...,None]
