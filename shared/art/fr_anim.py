# Magie, Party, Natur
from run import *
from fr_pixel import P2,out,hsv,lin,ringshine
from fr_deluxe import leaf,leafp,ringfire
from mathutils import Quaternion
def comet(o,X,Y,t,a0,R,c,sp=1,L=.3,w=.05,k=1.6,wob=.05,wn=5,dirn=1):   # Lichtschweif auf der Kreisbahn
    r=np.hypot(X,Y); a=(np.arctan2(Y,X)/tau*dirn-a0-t*sp+.5)%1-.5; b=np.clip(-a/L,0,1)*(a<0); rr=R+wob*np.sin(tau*(wn*np.arctan2(Y,X)/tau))
    o['add']+=((np.exp(-((r-rr)/(w*(1-b)+.004))**2)*(1-b)**1.8*(a<0)+np.exp(-((r-rr)**2+(a*tau*R)**2)/(w*1.25)**2)*1.4)*k)[...,None]*fx.H(c)
def twk(o,X,Y,t,n,seed,r0,r1,cols,s=(.01,.02),k=1.3,rot=0,tw=2):   # Funkeln im Ring
    q=np.random.default_rng(seed)
    for i in range(n):
        a=tau*(q.random()+rot*t); R=q.uniform(r0,r1); f=max(0,sin(tw*t+q.random()))**2; z=q.uniform(*s); c=fx.H(cols[i%len(cols)])
        if f>.02: o['add']+=(fx.dot(X,Y,R*math.cos(a),R*math.sin(a),z)*f*k)[...,None]*c
@item('frame','y-sparks',light=dict(rim='#fff0a8',rim2='#ff9af0',key=1),glow=.5,n=48,post=lambda o,X,Y,t:spk(o,X,Y,t))
def _():
    torus((0,.03,0),1.03,.02,mat('gold','#ffd86a',r=.12))
    for i in range(9):
        a=tau*i/9+.3; s=(.13,.07,.095)[i%3]; m=mat('gold',['#ffd84a','#ffb0e8','#a8d8ff'][i%3],r=.12,em=.25); st=plate(star2(5,1,.5),.22,m,(0,0,0),(90,0,0),.08); g=G([st]); A(lambda t,g=g,a=a,s=s,i=i:(setattr(g,'location',P2(a+tau*t/3*1*(3 if i%3==1 else 0)/3*1,1.24+.07*sin(t+i*.3),-.2)),setattr(g,'scale',(s*(1+.15*sin(3*t+i*.4)),)*3),setattr(g,'rotation_euler',(.0,tau*t*(1 if i%2 else -1),.8*sin(t*2+i*.3)))))
def spk(o,X,Y,t):
    for i,(c,R,sp,d) in enumerate((('#ffd84a',1.12,1,1),('#ff7af0',1.2,1,-1),('#7ad8ff',1.27,1,1))): comet(o,X,Y,t,i/3+.1,R,c,sp,.42,.045,1.5,.035,4+i,d)
    twk(o,X,Y,t,90,3,1.04,1.5,('#fff0b0','#ffb0f0','#b0e8ff','#ffffff'),(.008,.017),1.8,1/1 if 0 else 0,2); fx.add_glints(o['add'],X,Y,t,[(-.9,.85,.3,.0),(.95,.8,.26,.33),(.85,-.95,.3,.66),(-1.05,-.6,.22,.5)],'#fffbe0',1.6)
@item('frame','y-wand',light=dict(rim='#c88aff',rim2='#ffd86a',key=1.2,rimk=1.4),glow=.5,n=48,post=lambda o,X,Y,t:wnd(o,X,Y,t))
def _():
    torus((0,.03,0),1.04,.035,mat('gloss','#3a1a8a',r=.12)); torus((0,0,0),1.1,.012,mat('gold','#ffc84a')); torus((0,0,0),.99,.012,mat('gold','#ffc84a')); [out(plate(star2(4,.055,.022),.03,mat('gold','#ffd86a'),(0,0,0),bev=.008),tau*i/12,1.045,-.06) for i in range(12)]
    w=G([tube([(0,0,-.62),(.02,0,-.3),(0,0,-.03)],[.045,.034,.022],mat('gloss','#4a2414',r=.25,bump=.6)),*[torus((0,0,z),q,.016,mat('gold','#ffc84a'),(0,0,0)) for z,q in((-.6,.045),(-.42,.043),(-.05,.026))],ball((0,0,-.65),.055,mat('gloss','#b04aff',em=.6)),plate(star2(5,.17,.08),.07,mat('glow','#ffe04a',em=2.0),(0,0,.09),bev=.03)]); A(lambda t:(setattr(w,'location',P2(pi/2-tau*t,1.17,-.35)),setattr(w,'rotation_euler',(0,tau*t+.75+.35*sin(4*t),0))))
def wnd(o,X,Y,t):
    comet(o,X,Y,t,-.25,1.17,'#b86aff',1,.7,.07,.9,.06,6,-1); comet(o,X,Y,t,-.25,1.2,'#ffd84a',1,.5,.03,1.4,.09,5,-1); comet(o,X,Y,t,-.25,1.13,'#ff7ae0',1,.55,.025,1.3,.08,7,-1); q=np.random.default_rng(2)
    for i in range(46):
        p=i/46; age=(t-p)%1; a=pi/2-tau*p; R=1.17+q.uniform(-.12,.2); x=R*math.cos(a)+q.normal(0,.05); y=R*math.sin(a)-.22*age; f=math.exp(-age*3.2)*(.6+.4*sin(6*t+i)); o['add']+=(fx.dot(X,Y,x,y,q.uniform(.012,.026))*f*2)[...,None]*fx.H(['#ffe86a','#ff8af0','#8ae8ff'][i%3])
        if i%6==0 and f>.15: o['add']+=(fx.glint(X,Y,x,y,.16)*f*1.2)[...,None]*fx.H('#fff4c0')
RU=[[(0,0,0,1),(0,1,.5,.7),(0,.55,.5,.25)],[(0,0,0,1),(0,.95,.5,.6),(.5,.6,0,.35)],[(0,0,0,1),(.5,0,.5,1),(0,.75,.5,.35)],[(.25,0,.25,1),(0,.75,.25,1),(.25,1,.5,.75)],[(0,0,.5,1),(.5,0,0,1)],[(0,0,0,1),(0,1,.5,.5),(.5,.5,0,0)],[(.25,0,.25,1),(0,.35,.5,.65)],[(0,.5,.25,1),(.25,1,.5,.5),(.5,.5,.25,0),(.25,0,0,.5)],[(0,0,0,1),(0,.5,.5,1),(0,.5,.5,0)],[(.5,1,0,.65),(0,.65,.5,.35),(.5,.35,0,0)]]
def rune(k,h,m,y=0,w=.014): return [tube([((a-.25)*h,y,(b-.5)*h),((c-.25)*h,y,(d-.5)*h)],w,m,smooth_=False) for a,b,c,d in RU[k%10]]
@item('frame','y-runes',light=dict(rim='#5af0ff',rim2='#a87aff',key=.95,rimk=1.5),glow=.6,n=48,post=lambda o,X,Y,t:rnp(o,X,Y,t))
def _():
    st=mat('matte','#3a3f58',bump=1.3,bscale=5,r=.55); gl=[mat('glow','#3af0ff',em=3,r=.5+i*.001) for i in range(12)]; r1=[]; rg=np.random.default_rng(3)
    for i in range(12):
        a=tau*i/12; p=[(R*math.sin(q),R*math.cos(q)-1.16) for R,U in((1.27,np.linspace(-.235,.235,7)),(1.045,np.linspace(.235,-.235,7))) for q in U]; g=G([plate(p,.12,st,(0,0,0),(90,0,0),.018),*rune(i,.13,gl[i],-.085,.011)]); r1.append((g,a))
    def an(t):
        for i,(g,a) in enumerate(r1): k=.5+.5*sin(t*2-i/12*2); out(g,a+.5*sin(t),1.16+.035*k,-.02); emset(gl[i],.6+3.4*k**2)
    A(an); o2=[]
    for i in range(20): m=mat('glow','#b07aff',em=2.2); g=G(rune(i+3,.095,m,0,.0085)); o2.append((g,tau*i/20))
    A(lambda t:[out(g,a-.42*sin(t+.12),1.4,-.1) for g,a in o2]); torus((0,-.05,0),1.33,.007,mat('glow','#b07aff',em=1.8)); torus((0,-.05,0),1.47,.007,mat('glow','#b07aff',em=1.8)); torus((0,0,0),1.0,.018,mat('gold','#ffc84a'))
    [A(lambda t,b=b,i=i:setattr(b,'location',P2(-tau*t/4-tau*i/4,1.47,-.1))) for i,b in enumerate([ball((0,0,0),.04,mat('glow','#ffe08a',em=4)) for _ in range(4)])]
def rnp(o,X,Y,t): r=np.hypot(X,Y); o['add']+=(np.exp(-((r-1.16)/.2)**2)*(.22+.1*sin(2*t)))[...,None]*fx.H('#2ac8ff'); o['add']+=fx.parts(X,Y,t,30,4,(0,.8),(.008,.016),('#8af0ff','#c8a0ff'),.08,((-1.4,1.4),(-1.4,1.5)),1.3,tw=2)*smooth(1.0,1.05,r)[...,None]
def swirl(X,Y,t,arms,tw,sp,seed,rs=3.0,oct=5):   # Spiralrauschen: a verdreht mit Radius; arms muss durch sp teilbar sein, sonst springt die Schleife
    px=abs(sp); assert arms%px==0
    r=np.hypot(X,Y); a=np.arctan2(Y,X)/tau; return fx.fbm((a*arms+tw*(r-1)-t*sp)%px,(r-1)*rs+20,t*2,(px,64,2),oct,seed),r,a
@item('frame','y-portal',light=None,flat=1,glow=0,n=48,mask=0,post=lambda o,X,Y,t:prt(o,X,Y,t))
def _(): pass
def prt(o,X,Y,t):
    n,r,a=swirl(X,Y,t,9,7,3,2,2.6); m,_,_=swirl(X,Y,t,6,4,-2,7,4); e=1.34+.07*n+.03*np.sin(tau*(a*7+t*2)); b=smooth(.97,1.03,r)*smooth(e+.05,e-.12,r); d=np.clip(.5+n*1.5+m*.8,0,1.3)*b; rm=[(0,'#020c04',.4),(.3,'#0a5a1a',.7),(.6,'#3af03a',1.3),(.9,'#c8ff5a',2.0),(1.3,'#ffffe0',3.2)]; c=fx.ramp(d,rm); o['c']+=c*b[...,None]; o['a']=np.maximum(o['a'],(b*.96)[...,None]); ed=np.exp(-((r-1.01)/.03)**2)*1.6+np.exp(-((r-e+.03)/.035)**2)*(1.0+.6*n); o['add']+=(ed*smooth(.95,1.0,r))[...,None]*fx.H('#8aff4a')+np.exp(-((r-e)/.1)**2)[...,None]*fx.H('#2ad82a')*.45
    q=np.random.default_rng(3)
    for i in range(34): u=(t*(1+i%2)+q.random())%1; R=1.55-.5*u; an=tau*(q.random()+.35*u); o['add']+=(fx.dot(X,Y,R*math.cos(an),R*math.sin(an),q.uniform(.012,.024))*min(1,5*u,5*(1-u))*1.8)[...,None]*fx.H(['#c8ff6a','#6aff8a','#ffffff'][i%3])
@item('frame','y-hearts',light=dict(rim='#ffd0e8',rim2='#ffb0a8',key=1.3),glow=.3,n=48,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#fff0f8',R=1.05,w=.1,k=1.2),twk(o,X,Y,t,30,5,1.1,1.5,('#ffd0f0','#ffffff'),(.01,.018))) and None)
def _():
    torus((0,.05,0),1.05,.055,mat('gloss','#ff3a7a',r=.1)); [A(lambda t,b=b,i=i:setattr(b,'location',P2(tau*(i/26+t/13),1.05,-.05))) for i,b in enumerate([ball((0,0,0),.026 if i%2 else .036,mat('pearl','#fff0f4')) for i in range(26)])]
    rg=np.random.default_rng(4); C_=['#ff2a5a','#ff6aa8','#ff3a8a','#ffa0c8','#e81e4a']
    for i in range(20):
        a0=rg.uniform(-pi*.95,-.05*pi) if i<13 else rg.uniform(0,tau); s=rg.uniform(.07,.17); h=blob([S(lambda P:sdh(P),C_[i%5],(-1.2,-.5,-1.2),(1.2,.5,1.2))],('gloss',dict(r=.08,sss=.2)),res=.09,sm=3) if i<5 else None
        if i<5: HB.append(h); g=G([h])
        else: q=link(bpy.data.objects.new('h',HB[i%5].data)); q.modifiers.new('s','SMOOTH').iterations=3; g=G([q])
        x0=1.2*math.cos(a0); sd=1 if x0>0 else -1; ph=i/20; A(lambda t,g=g,s=s,ph=ph,sd=sd,i=i:(lambda u:(setattr(g,'location',P2(-pi/2+sd*(.12+.86*u)*pi,1.22+.1*math.sin(i*2.4)+.06*sin(2*u+i),-.3)),setattr(g,'scale',(s*min(1,u*5)*(1-smooth(.86,1,u))*(1+.1*sin(4*t+i*.3))+1e-4,)*3),setattr(g,'rotation_euler',(0,.3*sin(u*2+i*.3),.7*sin(t+i*.2)))))((t+ph)%1))
HB=[]
def sdh(P): x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; z=z*1.0+.12; f=np.sqrt(np.maximum((x*x+(z-np.sqrt(x+1e-6)*.62)**2*1.15),0)+ (y*1.9)**2)-.82; return f*.6
@item('frame','y-bubbles',light=dict(rim='#a8f0ff',rim2='#ffb0f0',key=1.1),glow=.3,n=48,post=lambda o,X,Y,t:bub(o,X,Y,t))
def _(): torus((0,.04,0),1.04,.05,mat('gloss','#8ae0ff',tr=.5,r=.03,film=420)); [out(ball((0,0,0),.05+.03*math.sin(i*7.1)**2,mat('gloss','#ffffff',tr=.3,sss=.5,r=.1)),tau*i/30,1.06+.04*math.sin(i*3.3),-.05) for i in range(30)]
def soap(o,X,Y,x,y,R,t,k=1.0):   # schillernde Seifenblase
    d=np.hypot(X-x,Y-y)/R; m=smooth(1.02,.97,d)
    if not m.any(): return
    e=np.clip(d,0,1)**4; ph=(X-x)/R*.5+(Y-y)/R*.8+d*d*1.3+t+x; ir=np.stack([.5+.5*np.cos(tau*(ph+q)) for q in(0,.33,.67)],-1); A_=(m*(.1+.75*e))[...,None]*k; h=np.exp(-(((X-x)/R+.38)**2+((Y-y)/R-.42)**2)/.022)+.5*np.exp(-(((X-x)/R-.4)**2+((Y-y)/R+.45)**2)/.012); c=ir*.75+.25; o['c']=o['c']*(1-A_)+c*A_; o['a']=1-(1-o['a'])*(1-A_); o['c']+=(h*m*1.2*k)[...,None]; o['a']=np.maximum(o['a'],(h*m*k)[...,None])
def bub(o,X,Y,t):
    q=np.random.default_rng(7)
    for i in range(26): u=(q.random()+t*(1+(i%5==0)))%1; sd=-1 if i%2 else 1; R=q.uniform(.05,.17); an=-pi/2+sd*(.03+.95*u)*pi; rr=1.16+R*.6+q.uniform(-.02,.16); s=min(1,u*6); pop=smooth(.93,1,u); soap(o,X,Y,rr*math.cos(an)+.03*sin(2*t+i),rr*math.sin(an),R*s*(1+.25*pop)+1e-3,t,1-pop)
@item('frame','y-notes',light=dict(rim='#5af0ff',rim2='#ff7af0',key=1.2,rimk=1.4),glow=.45,n=48,post=lambda o,X,Y,t:nts(o,X,Y,t))
def _():
    C_=['#ff3a8a','#ffc02a','#2ad8ff','#8aff4a','#b06aff']; torus((0,.05,0),1.02,.02,mat('gloss','#2a1a5a'))
    for i in range(10):
        m=mat('gloss',C_[i%5],r=.1,em=.25); hd=lambda x,z:ball((x,0,z),(.1,.06,.075),m,(0,-22,0)); nt=[hd(0,0),box((.088,0,.19),(.014,.018,.2),m,bev=.006)]
        if i%3==0: nt+=[hd(.3,.05),box((.388,0,.24),(.014,.018,.2),m,bev=.006),plate([(.075,.33),(.4,.38),(.4,.46),(.075,.41)],.04,m,(0,0,0),bev=.008)]
        elif i%3==1: nt+=[tube(spl([(.09,0,.38),(.17,0,.3),(.21,0,.2),(.17,0,.1)],8),[.03,.028,.026,.022,.018,.014,.01,.004],m)]
        g=G(nt,(.12,0,.15)); s=.72 if i%3 else .62; A(lambda t,g=g,i=i,s=s:(lambda u:(setattr(g,'location',P2(tau*u,1.26+.075*sin(3*u+t),-.3)),setattr(g,'scale',(s*(1+.14*abs(sin(4*t+i*.5))),)*3),setattr(g,'rotation_euler',(0,.3*sin(2*t+i*.3),.5*sin(t+i*.2)))))((i/10-t/5*1)%1))
def nts(o,X,Y,t):
    r=np.hypot(X,Y); a=np.arctan2(Y,X)/tau
    for i in range(5): rr=1.1+.075*i+.045*np.sin(tau*(a*4+t))+.02*np.sin(tau*(a*7-t*2)); l=np.exp(-((r-rr)/.009)**2); o['add']+=(l*1.1)[...,None]*fx.H(['#ff5ab0','#c87aff','#7a9aff','#5ad8ff','#8affc8'][i])*(.55+.45*np.sin(tau*(a*2-t+i*.1)))[...,None]
@item('frame','y-disco',light=dict(rim='#ff5af0',rim2='#2af0ff',key=1.1,rimk=2.0),glow=.5,n=48,post=lambda o,X,Y,t:dsc(o,X,Y,t))
def _():
    v=[];f=[]; NA,NB=72,12; R,q=1.12,.11
    for i in range(NA):
        for j in range(NB):
            k=len(v)
            for u,w in((i+.07,j+.07),(i+.93,j+.07),(i+.93,j+.93),(i+.07,j+.93)): a,b=tau*u/NA,tau*w/NB; v.append(((R+q*math.cos(b))*math.cos(a),q*math.sin(b),(R+q*math.cos(b))*math.sin(a)))
            f.append((k,k+1,k+2,k+3))
    o=addo('d',pymesh(v,f),mat('chrome','#e8ecff',r=.05),smooth_=False); [o.data.materials.append(mat('chrome',c,r=.06,em=.12)) for c in('#ff5ad8','#5ad8ff','#ffd84a','#8a5aff')]; o.data.polygons.foreach_set('material_index',np.random.default_rng(2).choice(5,len(f),p=[.5,.14,.14,.1,.12]).astype(np.int32)); torus((0,0,0),R,q*.95,mat('metal','#2a2440')); g=G([o]); A(lambda t:g.rotation_euler.__setitem__(1,tau*t/4*1)); L=[lamp(P2(tau*i/4,1.5,-1.2),14,.05,c) for i,c in enumerate(('#ff3af0','#2af0ff','#ffe04a','#7a5aff'))]; [A(lambda t,l=l,i=i:setattr(l,'location',P2(tau*(i/4-t),1.45,-1.0))) for i,l in enumerate(L)]
def dsc(o,X,Y,t):
    q=np.random.default_rng(5); r=np.hypot(X,Y)
    for i in range(44): a=tau*(q.random()+t/1*(1 if i%2 else -1)*.25*4/4); R=q.uniform(1.24,1.5); c=hsv(q.random(),.7); f=.35+.65*max(0,sin(2*t+q.random())); x,y=R*math.cos(a),R*math.sin(a); o['add']+=(np.exp(-(((X-x)*math.cos(a)+(Y-y)*math.sin(a))/.026)**4-((-(X-x)*math.sin(a)+(Y-y)*math.cos(a))/.018)**4)*f*1.0)[...,None]*c
    fx.add_glints(o['add'],X,Y,t,[(-.8,.8,.42,0),(.95,.6,.34,.25),(.7,-.9,.38,.5),(-1.05,-.4,.3,.75)],'#ffffff',1.8)
# ---------- Natur ----------
@item('frame','y-vines',light=dict(rim='#f0ffb8',rim2='#a8ffd8',key=1.3),glow=.2,n=48,post=lambda o,X,Y,t:o['add'].__iadd__(fx.parts(X,Y,t,20,4,(.1,.5),(.012,.022),('#e8ff8a','#b8ffa0'),.14,((-1.4,1.4),(-1.4,1.4)),1.5,tw=2)) is None)
def _():
    br=mat('matte','#5a3a1e',bump=1.2,bscale=9); g2=mat('gloss','#4a9a2e',r=.4); [tube([P2(tau*i/120,1.07+.05*math.sin(tau*(i/120*7+k/3)),.05*math.cos(tau*(i/120*7+k/3))) for i in range(120)],[.034,.026,.02][k],br if k<2 else g2,cyc=True) for k in range(3)]; rg=np.random.default_rng(5)
    for i in range(40):
        a=tau*i/40+rg.uniform(-.06,.06); s=rg.uniform(.2,.34)*(1.25 if i%4==0 else 1); c=['#4fb83a','#2f8a34','#86d04a','#3a9f4a'][i%4]; l=leaf(s,s*.42,c,cup=.35); vn=tube([(0,-.02,.02),(0,-.045,s*.55),(0,-.05,s*.92)],[.007,.005,.002],'#b8e88a'); vn.parent=l; out(l,a,1.1,-.05-.02*(i%3),rg.uniform(-.4,.4)); l.rotation_euler[1]+=rg.uniform(-.9,.9)+(-1)**i*.35; b=tuple(l.rotation_euler); A(lambda t,l=l,b=b,p=i/40:setattr(l,'rotation_euler',(b[0]+.22*sin(t*2-p*3),b[1]+.12*sin(t-p*2),b[2])))
    for i in range(9):
        a=tau*(i+.3)/9; p=[(0,0,0)]+[(.09*math.cos(q*2.1)*(1-q*.14)+.05*q,-.05,.05*q+.07*math.sin(q*2.1)*(1-q*.14)) for q in np.linspace(0,5.2,20)]; tn=tube(p,[.014-.0005*k for k in range(21)],g2); out(tn,a,1.12,-.08); tn.scale=(.9*(-1)**i,1,.9)
    for i in range(5):
        a=pi/2+tau*i/5+.2; pt=[leaf(.15,.062,m=mat('skin',['#ff7ac8','#ffffff','#ffb04a'][i%3],sss=.5)) for _ in range(6)]
        for j,p in enumerate(pt): p.rotation_mode='QUATERNION'; p.rotation_quaternion=Quaternion((0,1,0),tau*j/6)@Quaternion((1,0,0),.35)
        f=G(pt+[ball((0,-.05,0),.035,mat('gloss','#ffe04a'))]); f.location=P2(a,1.12,-.2); A(lambda t,f=f,i=i:(setattr(f,'scale',(1+.12*sin(t+i*.2),)*3),f.rotation_euler.__setitem__(1,.3*sin(t+i*.2))))
def shroom(cap,s=1,sp='#fff8ea',st='#fbeed8',em=0):
    c=blob([S(lambda P:np.maximum(E((0,0,.0),(.2,.2,.17)).f(P),-P[...,2]-.01)-.015,cap,(-.23,-.23,-.03),(.23,.23,.2))],('gloss',dict(r=.15,sss=.2,**({'em':em} if em else {}))),res=.013,paint=[E((.2*math.cos(a)*math.cos(e),.2*math.sin(a)*math.cos(e),.17*math.sin(e)),(q,)*3,sp) for a,e,q in((-1.6,.45,.05),(-.7,.75,.036),(-2.5,.7,.04),(-1.2,1.15,.035),(-2.0,.15,.03),(-.4,.25,.035),(-2.9,.25,.03))]); k=blob([C((0,0,-.2),(0,0,.0),.062,.048,st),E((0,0,-.2),(.075,.075,.05),st)],('skin',{}),res=.014,k=.04); sk=lathe(spl([(.05,-.06),(.095,-.085),(.05,-.05)],8),mat('skin',st)); g=G([c,k,sk],(0,0,-.2)); g.scale=(s,)*3; return g
@item('frame','y-mushrooms',light=dict(rim='#ffd8a8',rim2='#8affc8',key=1.2),glow=.4,n=48,post=lambda o,X,Y,t:(o['add'].__iadd__(fx.parts(X,Y,t,34,8,(.06,.8),(.008,.02),('#d8ff7a','#8affd8','#fff0a0'),.12,((-1.4,1.4),(-1.4,1.5)),1.7,tw=2))) is None)
def _():
    m=blob([Tr((0,0,0),1.05,.055,'#4a7a2a')],res=.03,disp=lambda P:.018*fx.pn(P[...,0]*7+40,P[...,1]*7+40,P[...,2]*7+40,(64,64,64))); fur(m,46000,.065,combf=lambda p:np.c_[p[:,0],np.zeros(len(p))-.3,p[:,2]],w=.0055,cvar=.25); rg=np.random.default_rng(6); pal=['#e8202e','#ff7a1a','#e8202e','#8a4af0','#ff5aa8','#2ac8d8']; N=17
    for i in range(N):
        a=tau*i/N+pi/2+rg.uniform(-.05,.05); s=[1.25,.62,.9,.7][i%4]*(1.2 if i==0 else 1); g=shroom(pal[i%6],s,em=.35 if i%6 in(3,5) else 0); g['s']=s; out(g,a,1.09,-.1-.02*(i%3)); b=g.rotation_euler[1]+rg.normal(0,.16); A(lambda t,g=g,b=b,s=s,i=i:(g.rotation_euler.__setitem__(1,b+.07*sin(t+i*.23)),setattr(g,'scale',(s*(1-.05*sin(2*t+i*.31)),s*(1-.05*sin(2*t+i*.31)),s*(1+.08*sin(2*t+i*.31))))))
def bfly(c1,c2,s=1,em=.12):
    W=[]
    for sd in(-1,1):
        up=spl([(0,.03),(.16,.26),(.42,.36),(.46,.2),(.3,.02),(0,-.02)],40,True); lo=spl([(0,0),(.26,-.02),(.34,-.18),(.2,-.34),(.06,-.2)],40,True); q=lambda p,f,cx,cz:[((x-cx)*f+cx,(z-cz)*f+cz) for x,z in p]; mk=lambda p,m,y,d=.008:plate([(x*sd,z) for x,z in p][::sd],d,m,(0,y,0),(90,0,0),.004,bres=1); dk=mat('gloss','#1a1026'); a=mat('skin',c1,em=em,sss=.4); b=mat('skin',c2,em=em,sss=.4)
        w=G([mk(up,dk,0),mk(lo,dk,.004),mk(q(up,.8,.2,.16),a,-.012),mk(q(lo,.76,.19,-.15),b,-.012),mk(q(up,.38,.24,.17),b,-.024),mk(q(lo,.36,.2,-.16),a,-.024),*[ball((sd*x,-.02,z),.018,'#ffffff') for x,z in((.4,.29),(.43,.21),(.28,-.24))]]); W.append((w,sd))
    bd=G([ball((0,-.02,0),(.028,.03,.15),mat('cloth','#2a1a2e')),ball((0,-.03,.15),.038,mat('cloth','#2a1a2e')),*[tube(spl([(sd*.012,-.04,.18),(sd*.05,-.06,.27),(sd*.1,-.07,.31)],8),.006,'#1a1026') for sd in(-1,1)]]); g=G([bd]+[w for w,_ in W]); return g,W
@item('frame','y-butterflies',light=dict(rim='#d8b8ff',rim2='#a8f0ff',key=1.3),glow=.3,n=48,post=lambda o,X,Y,t:(twk(o,X,Y,t,46,9,1.02,1.45,('#ffd0ff','#b8f0ff','#fff0b8'),(.009,.018),1.5,0,2),ringshine(o,X,Y,t,'#e8d8ff',R=1.05,w=.1,k=.9)) and None)
def _():
    tube([P2(tau*i/90,1.05+.02*math.sin(tau*i/90*11),.02*math.cos(tau*i/90*11)) for i in range(90)],.022,mat('gold','#e8c8ff',r=.15,em=.1),cyc=True); rg=np.random.default_rng(3); [ (lambda l,a:(out(l,a,1.05,.03),l.rotation_euler.__setitem__(1,l.rotation_euler[1]+rg.uniform(-1.2,1.2))))(leaf(.15,.05,m=mat('gold','#d8b0ff',r=.2,em=.08)),tau*i/30) for i in range(30)]
    P_=[('#ff7ae0','#ffd84a',.62),('#4ab8ff','#b8f8ff',.8),('#ffa02a','#fff0a0',.56),('#a86aff','#ff9af0',.74),('#3ae8b8','#e8ffb0',.55),('#ff5a7a','#ffc8a0',.68),('#5a7aff','#8af0ff',.5)]
    for i,(c1,c2,s) in enumerate(P_):
        g,W=bfly(c1,c2); g.scale=(s,)*3; a0=tau*i/7+.4; fl=(6,5,7,6,8,5,7)[i]; d=1 if i%2 else -1
        A(lambda t,g=g,W=W,i=i,a0=a0,fl=fl,d=d:(lambda a:(setattr(g,'location',P2(a,1.22+.09*sin(2*t+i*.3),-.35)),setattr(g,'rotation_euler',(.25,.35*sin(t+i*.21)+.25*math.cos(a),.2*sin(2*t+i))),[w.rotation_euler.__setitem__(2,sd*(.35+.85*abs(sin(fl*t/2+i*.13)))) for w,sd in W]))(a0+.34*sin(t+i*.37)*d))
@item('frame','y-sunflower',light=dict(rim='#fff0a8',rim2='#ffc07a',key=1.35),glow=.15,n=48)
def _():
    for ly,(n,L,w,R,y,cs) in enumerate(((26,.4,.1,.98,.08,('#f09a0a','#ffb01e')),(26,.36,.095,.97,.0,('#ffc21e','#ffd23a')))):
        for i in range(n): a=tau*(i+.5*ly)/n; p=leaf(L*(1+.07*math.sin(i*4.7)),w,m=mat('skin',cs[i%2],sss=.45,r=.5),cup=.4); out(p,a,R,y,.12*math.sin(i*3.1)); b=tuple(p.rotation_euler); p.rotation_mode='QUATERNION'; A(lambda t,p=p,b=b,a=a,ly=ly,i=i:(lambda th,la:setattr(p,'rotation_quaternion',Quaternion((0,1,0),b[1]+.05*sin(t-a/tau*2))@Quaternion((1,0,0),th)))(.1+.2*sin(t*2-a/tau*4+ly*.3)-.25*ly*0,0))
    sd=blob([Tr((0,0,0),1.03,.045,'#5a3414')],res=.03); fur(sd,16000,.035,combf=lambda p:np.c_[p[:,0]*.3,0*p[:,0]-1,p[:,2]*.3],w=.011,cvar=.35,colf=lambda p,q:np.where((np.random.default_rng(2).random(len(p))<.25)[:,None],np.array(hexc('#d8901e')[:3]),q))
    lb=G([ball((0,0,0),(.13,.09,.1),mat('gloss','#e8182a',r=.08)),box((0,-.05,0),(.005,.05,.1),'#1a0a10',bev=0),ball((-.14,0,0),(.06,.06,.06),mat('gloss','#15101a')),*[ball((x,-.075+.02*abs(x)*8,z),.022,mat('gloss','#15101a')) for x,z in((-.05,.045),(-.05,-.045),(.05,.05),(.05,-.05))],*[ball((-.18,-.03,s*.022),.012,'#ffffff') for s in(-1,1)]]); A(lambda t:(lambda a:(setattr(lb,'location',P2(a,1.03,-.14)),lb.rotation_euler.__setitem__(1,-a-pi/2+pi+.06*sin(8*t))))(tau*t))
    bs=G([ball((0,0,0),(.1,.075,.075),mat('cloth','#ffc02a')),*[torus((x,0,0),.07,.014,'#1c120a',(0,90,0)) for x in(-.03,.03)],ball((-.1,0,.01),.05,mat('cloth','#2a1a0a'))]); wn=[G([ball((.0,0,.1),(.045,.014,.09),mat('gloss','#eaf8ff',alpha=.55))]) for _ in(0,1)]; [setattr(w,'parent',bs) for w in wn]; A(lambda t:(setattr(bs,'location',P2(-tau*t+2,1.4+.06*sin(3*t),-.4)),bs.rotation_euler.__setitem__(1,tau*t-2+pi/2+pi),[w.rotation_euler.__setitem__(1,(.35 if i else -.25)+.35*sin(12*t+i*.5)) for i,w in enumerate(wn)]))
