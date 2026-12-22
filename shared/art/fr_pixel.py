# Pixel-Rahmen: Ringe aus einzeln bewegten 3D-Würfeln
from run import *
import colorsys
def P2(a,R,y=0): return (R*math.cos(a),y,R*math.sin(a))
def out(o,a,R,y=0,tw=0):   # Objekt an Ringposition, lokale Z-Achse zeigt nach außen
    o.location=P2(a,R,y); o.rotation_euler=(0,pi/2-a,tw); return o
def hsv(h,s=.85,v=1): return np.array([q**2.2 for q in colorsys.hsv_to_rgb(h%1,s,v)])
def lin(c): return np.array(hexc(c)[:3])
CU=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); FA=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
class VX:   # Würfelwolke: Mittelpunkte Q, Farben c; upd() bewegt/skaliert/färbt jeden Würfel
    def __init__(s,Q,c,n=.1,gap=None,m=('vinyl',{}),bev=None,dep=1.0):
        bev=n*.12 if bev is None else bev; gap=n*.028 if gap is None else gap; s.Q=np.array(Q,float); s.n=n/2-gap; s.d=np.array([1,dep,1]); s.k=len(s.Q); c=np.broadcast_to(np.array(c,float),(s.k,3)); V=(s.Q[:,None]+CU[None]*s.d*s.n).reshape(-1,3); o=s.o=addo('vx',pymesh(V,(FA[None]+np.arange(s.k)[:,None,None]*8).reshape(-1,4)),None,smooth_=False); s.a=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); s.col(c); o.data.materials.append(mat(m[0],'@col',**m[1]))
        if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='NONE'
    def col(s,c): s.a.data.foreach_set('color',np.c_[np.repeat(c,8,0),np.ones(s.k*8)].astype(np.float32).ravel())
    def upd(s,off=0,sc=1,c=None):
        sc=np.broadcast_to(np.array(sc,float),(s.k,)); V=(s.Q+off)[:,None]+CU[None]*s.d*s.n*np.maximum(sc,.001)[:,None,None]; s.o.data.vertices.foreach_set('co',V.astype(np.float32).ravel())
        if c is not None: s.col(c)
        s.o.data.update()
def cells(n=.1,r0=1.0,r1=1.21,y=0):   # Rasterzellen im Ring
    g=np.arange(-1.6+n/2,1.6,n); x,z=np.meshgrid(g,g); r=np.hypot(x,z); k=(r>r0)&(r<r1); return np.c_[x[k],np.full(k.sum(),y),z[k]]
def pol(Q): return np.arctan2(Q[:,2],Q[:,0])/tau%1,np.hypot(Q[:,0],Q[:,2])
def pic(rows,pal,n=.1,at=(0,0),y=-.12):   # Pixelbild aus Textzeilen → Q, Farben
    Q=[];c=[]; h=len(rows); w=len(rows[0])
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch in pal: Q.append((at[0]+(i-(w-1)/2)*n,y,at[1]+((h-1)/2-j)*n)); c.append(lin(pal[ch]))
    return np.array(Q),np.array(c)
def ringshine(o,X,Y,t,col='#ffffff',R=1.1,w=.13,k=1.0,n=1,a0=0):   # Lichtreflex läuft um den Ring
    r=np.hypot(X,Y); a=np.arctan2(Y,X)/tau
    for i in range(n): d=(a-t-i/n-a0+.5)%1-.5; o['add']+=(np.exp(-(d/.035)**2)*np.exp(-((r-R)/w)**2)*k*o['a'][...,0])[...,None]*fx.H(col)
def metalring(cs,hi,studs,gem=None):
    Q=cells(.1,1.0,1.215); a,r=pol(Q); c=np.where((r>1.12)[:,None],lin(cs[0]),lin(cs[1]))*np.random.default_rng(1).uniform(.8,1.1,len(Q))[:,None]; v=VX(Q,c,.1,m=('gold',dict(r=.24))); A(lambda t:v.upd(np.c_[Q[:,0],0*a,Q[:,2]]*(.028*np.maximum(0,np.sin(tau*(a*2-t)))**4)[:,None],1+.12*np.maximum(0,np.sin(tau*(a*2-t)))**6))
    for i,s in enumerate(studs): q,cc=pic(s[0],s[1],.08 if len(s)<4 else s[3],s[2],-.16); VX(q,cc,.08 if len(s)<4 else s[3],m=('gold',dict(r=.2)) if gem is None else gem)
ST=['.aa.','abba','abba','.aa.']
@item('frame','bronze',light=dict(rim='#ffc88a',rim2='#ff9a6a',key=1.2),glow=.2,post=lambda o,X,Y,t:ringshine(o,X,Y,t,'#ffd8a8',k=1.3))
def _(): metalring(('#c8702a','#8a4014'),0,[(ST,{'a':'#e8a05a','b':'#ffd09a'},(1.13*math.cos(a),1.13*math.sin(a))) for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)]) and None
@item('frame','silver',light=dict(rim='#c8e0ff',rim2='#ffffff',key=1.3),glow=.25,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#e8f4ff',k=1.5,n=2),fx.add_glints(o['add'],X,Y,t,[(.8,.8,.3,.0),(-.8,.8,.3,.5),(-.8,-.8,.25,.25),(.8,-.8,.25,.75)],'#e8f4ff')) and None)
def _():
    metalring(('#dfe6f2','#8a94ac'),0,[(['..a..','.aba.','abcba','.aba.','..a..'],{'a':'#f4f8ff','b':'#7ac8ff','c':'#d8f4ff'},(1.13*math.cos(a),1.13*math.sin(a))) for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)])
@item('frame','gold',light=dict(rim='#ffe8a0',rim2='#ffb05a',key=1.3),glow=.3,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#fff0b0',k=1.7,n=2),fx.add_glints(o['add'],X,Y,t,[(.0,1.25,.4,.0),(-1.15,.1,.3,.4),(1.15,-.1,.3,.65),(.1,-1.2,.3,.2)],'#fff6d0',1.6)) and None)
def _():
    metalring(('#ffc03a','#c87a0a'),0,[(['.aaa.','abcba','acdca','abcba','.aaa.'],{'a':'#ffe08a','b':'#ffb01e','c':'#ff2a4a','d':'#ffa8b8'},(1.13*math.cos(a),1.13*math.sin(a))) for a in(0,pi)]+[(['..a..','.aba.','abcba','.aba.','..a..'],{'a':'#ffe08a','b':'#2a9aff','c':'#c8f0ff'},(1.13*math.cos(a),1.13*math.sin(a))) for a in(-pi/2,pi/2)])
    Q=np.array([(1.29*math.cos(a),0,1.29*math.sin(a)) for a in np.linspace(0,tau,24,endpoint=False)]); v=VX(Q,lin('#ffd86a'),.07,m=('gold',{})); A(lambda t:v.upd(0,.8+.35*np.sin(tau*(np.arange(24)/8-t))))
@item('frame','slime',light=dict(rim='#d8ffb0',rim2='#7affc8',key=1.25),n=40)
def _():
    n=.1; Q=cells(n,1.0,1.21); a,r=pol(Q); rg=np.random.default_rng(4); c=np.where((r>1.13)[:,None],lin('#7cff4a'),lin('#2fc83a'))*rg.uniform(.85,1.1,len(Q))[:,None]; j=('gloss',dict(r=.12,sss=.3)); v=VX(Q,c,n,m=j); A(lambda t:v.upd(np.c_[Q[:,0],0*a,Q[:,2]]*(.03*np.sin(tau*(a*3-t)))[:,None],1+.07*np.sin(tau*(a*3-t))))
    D=[]   # Tropfen laufen herunter
    for i,(x,L,p) in enumerate(((-.95,5,.0),(-.55,4,.35),(-.15,3,.7),(.35,4,.15),(.75,6,.5),(1.05,4,.85))):
        for j_ in range(L): D.append((x,-.13,math.sqrt(max(0,1.21**2-x*x))-.05-j_*n,j_,L,p))
    D=np.array(D); w=VX(D[:,:3],np.where((D[:,3]==0)[:,None],lin('#b8ff7a'),lin('#5ae83a')),n,m=j)
    def an(t): u=(t+D[:,5])%1; ln=np.minimum(u*1.6,1)*D[:,4]; w.upd(np.c_[0*u,0*u,0*u],np.clip(ln-D[:,3]+.6,0,1)*np.where(u>.85,1-smooth(.85,1,u),1))
    A(an); F=VX(np.array([(q[0],-.13,q[2]-q[4]*n) for q in D if q[3]==0]),lin('#8aff5a'),n*.9,m=j); ps=np.array([q[5] for q in D if q[3]==0]); A(lambda t:(lambda u:F.upd(np.c_[0*u,0*u,-1.6*np.clip(u-.62,0,1)**2*4],np.where(u<.62,0,1)*(1-smooth(.85,.98,u))))((t+ps)%1))
    for x,z,h in((-.32,1.2,0),(1.2,-.55,.5)): 
        q,cc=pic(['.gggg.','gggggg','gwkgwk','gkkgkk','gggggg','gg..gg'],{'g':'#8aff5a','w':'#ffffff','k':'#0c2a10'},.065,(0,0),-.2); f=VX(q,cc,.065,m=j); g=G([f.o]); A(lambda t,g=g,x=x,z=z,h=h:(setattr(g,'location',(x,0,z+.12*abs(sin((t*2+h)/2)))),setattr(g,'scale',(1+.12*(1-abs(sin((t*2+h)/2))),1,1-.14*(1-abs(sin((t*2+h)/2)))))))
@item('frame','ice',light=dict(rim='#b8f0ff',rim2='#a8b8ff',key=1.3,fill=.9),glow=.35,post=lambda o,X,Y,t:(o['add'].__iadd__(fx.parts(X,Y,t,34,3,(.12,-1),(.012,.026),('#ffffff','#c8f0ff'),.1,((-1.5,1.5),(-1.6,1.6)),.9)),fx.add_glints(o['add'],X,Y,t,[(-.75,.95,.34,0),(.95,.6,.3,.35),(1.0,-.65,.24,.6),(-1.05,-.45,.26,.8)],'#ffffff',1.6)) and None)
def _():
    n=.1; Q=cells(n,1.0,1.21); a,r=pol(Q); rg=np.random.default_rng(2); m=('gloss',dict(r=.05,tr=.45,sss=.3,ior=1.31)); c=np.where((r>1.12)[:,None],lin('#eafcff'),lin('#7ad4f8'))*rg.uniform(.75,1.1,len(Q))[:,None]; VX(Q,c,n,m=m); I=[]
    for x,L in((-1.12,5),(-.95,3),(-.75,6),(-.5,3),(-.3,2),(.1,2),(.4,4),(.65,2),(.85,6),(1.05,3),(1.15,4)):
        for j in range(L): I.append((x,-.1-.01*j,math.sqrt(max(0,1.2**2-x*x))-.1-j*n*.85,1-.72*j/L))
    I=np.array(I); v=VX(I[:,:3],np.where((I[:,3]>.7)[:,None],lin('#c8f4ff'),lin('#8adcff')),n,m=m); v.upd(0,I[:,3]); sf=[]
    for x,z,s in((-.05,1.33,.05),(-1.28,.55,.035),(1.32,.35,.04)):
        q,cc=pic(['...w...','.w.w.w.','..www..','wwwwwww','..www..','.w.w.w.','...w...'],{'w':'#ffffff'},s,(0,0),-.2); g=G([VX(q,cc,s,m=('gloss',dict(em=.5))).o]); g.location=(x,0,z); A(lambda t,g=g:g.rotation_euler.__setitem__(1,tau*t/4*(1)))
    sn=cells(n,1.2,1.32); sn=sn[(sn[:,2]>.55)]; VX(sn,lin('#ffffff'),n,m=('skin',dict(sss=.6,em=.15)),bev=.03)
@item('frame','neon',light=dict(rim='#ff3af0',rim2='#2af0ff',key=.5,fill=.3),glow=.5,thr=.8)
def _():
    n=.1; Q=cells(n,1.0,1.21); a,r=pol(Q); b=VX(Q,lin('#1a1430'),n,m=('gloss',dict(r=.15))); k=cells(n,1.08,1.16,-.06); a2,_=pol(k); g=VX(k,lin('#fff'),n*.72,m=('glow',dict(em=3.2)))
    def an(t):
        w=((a2*2-t*2)%1); c=np.array([hsv(.86 if x<.5 else .5,.9) for x in ((a2*2-t)%1)]); g.upd(0,.55+.6*np.clip(1-w*1.6,0,1),c*(.25+1.0*np.clip(1-w*1.5,0,1))[:,None]); b.upd(np.c_[Q[:,0],0*a,Q[:,2]]*(.03*np.maximum(0,np.sin(tau*(a*4-2*t)))**3)[:,None])
    A(an)
    for q in range(8):
        a0=tau*(q+.5)/8; o=VX([(0,-.1,0)],lin('#fff'),.13,m=('glow',dict(em=3)),bev=.03); o.o.location=P2(a0,1.27); o.o.rotation_euler[1]=pi/4-a0; A(lambda t,o=o,q=q:o.upd(0,.6+.5*max(0,sin(2*t-q/4)),(hsv(.86 if q%2 else .5,.9)*(.3+.9*max(0,sin(2*t-q/4))))[None]))
@item('frame','ninja',light=dict(rim='#ff5a5a',rim2='#8a9aff',key=1.1,rimk=1.4),glow=.3)
def _():
    n=.1; Q=cells(n,1.0,1.21); a,r=pol(Q); c=np.where((r>1.13)[:,None],lin('#3a3c50'),lin('#1c1c2a'))*np.random.default_rng(1).uniform(.7,1.3,len(Q))[:,None]; VX(Q,c,n,m=('gloss',dict(r=.3)))
    B=cells(n,.98,1.24,-.1); B=B[(B[:,2]>.6)&(B[:,2]<.9)]; VX(B,lin('#e8142a'),n,m=('cloth',{}))
    T=np.array([(1.12+i*.09,-.12,.78-j*.095,i,j) for i in range(6) for j in range(2)]+[(1.12+i*.09,-.02,.55-j*.095,i,j+5) for i in range(5) for j in range(2)]); v=VX(T[:,:3],np.where((T[:,4]%5==0)[:,None],lin('#ff2a3a'),lin('#b80a1a')),n*.96,m=('cloth',{})); A(lambda t:v.upd(np.c_[0*T[:,3],0*T[:,3],.05*T[:,3]*np.sin(tau*(2*t-T[:,3]*.13+T[:,4]*.02))-.018*T[:,3]**1.5]))
    kn=VX([(1.1,-.16,.74)],lin('#ff3a4a'),.17,m=('cloth',{}),bev=.03)
    q,cc=pic(['....w....','....wg...','...wwg...','.ggwwwwww','..gwkww..','wwwwwggg.'.replace('w','w'),'...gww...','...gw....','....w....'],{'w':'#e8ecf8','g':'#8a92a8','k':'#1a1a26'},.058,(0,0),-.2)
    for a0,s,rt in((-pi/2,1.05,2),(pi*.86,.72,-3),(-pi*.12,.7,3)): 
        g=G([VX(q,cc,.058,m=('metal',dict(r=.15))).o]); g.location=P2(a0,1.16,-.05); g.scale=(s,)*3; A(lambda t,g=g,rt=rt:g.rotation_euler.__setitem__(1,tau*t*rt/1))
@item('frame','ghost',light=dict(rim='#b8c8ff',rim2='#e0b0ff',key=1.1),glow=.45,n=48,post=lambda o,X,Y,t:o['add'].__iadd__((np.exp(-((np.hypot(X,Y)-1.18)/.16)**2)*(.35+.3*fx.fbm(X*2+20,Y*2+20-t*2,t*2,(64,2,2),3,2)))[...,None]*fx.H('#8a9aff')*.8) is None)
def _():
    n=.1; Q=cells(n,1.0,1.21); a,r=pol(Q); v=VX(Q,lin('#cdd6ff'),n,m=('skin',dict(em=.35,sss=.6))); A(lambda t:v.upd(np.c_[Q[:,0],0*a,Q[:,2]]*(.05*np.sin(tau*(a*4-t))*(r>1.12))[:,None],.62+.38*np.sin(tau*(a*3+t))**2,(lin('#6a7aff')+(lin('#f4f6ff')-lin('#6a7aff'))*(.5+.5*np.sin(tau*(a*2-t)))[:,None])))
    q,cc=pic(['..www..','.wwwww.','wwwwwww','wkkwkkw','wkkwkkw','wwwwwww','wwwkwww','wwwwwww','wwwwwww','w.ww.ww'],{'w':'#fbfcff','k':'#1a1440'},.062,(0,0),0)
    for i in range(4):
        f=VX(q,cc,.062,m=('vinyl',dict(em=.12))); g=G([f.o]); s=(1.15,.9,1.05,.8)[i] if 1 else (1.0,.75,.9,.7)[i]
        A(lambda t,g=g,i=i,s=s:(lambda a:(setattr(g,'location',P2(a,1.24+.05*sin(3*t+i*.3),-.35 if math.cos(a+i)>-.2 else -.35)),setattr(g,'scale',(s*(1 if math.sin(a)>0 else -1),s,s*(1+.06*sin(4*t+i*.2)))),g.rotation_euler.__setitem__(1,.2*sin(2*t+i*.25))))(tau*(t+i/4)))
@item('frame','space',light=dict(rim='#7ac8ff',rim2='#c87aff',key=1.0,rimk=1.5),glow=.5,n=48)
def _():
    n=.1; Q=cells(n,1.0,1.21); a,r=pol(Q); rg=np.random.default_rng(5); base=np.array([lin(['#141a4a','#241a6a','#3a2a9a','#1a1040'][i]) for i in rg.integers(0,4,len(Q))]); st=rg.random(len(Q))<.24; ph=rg.random(len(Q)); VX(Q[~st],base[~st],n,m=('gloss',{})); s=VX(Q[st],lin('#fff'),n,m=('glow',dict(em=1.6))); cs=np.array([lin(['#ffffff','#8ae0ff','#ffd86a','#ff9af0'][i]) for i in rg.integers(0,4,st.sum())]); A(lambda t:s.upd(0,1,cs*(.06+.94*np.maximum(0,np.sin(tau*(t*2+ph[st])))**3)[:,None]+lin('#141a4a')*.3))
    pl,pc=pic(['..oyo..','.oooyo.','yyyyooo','ooyyyyy','ooooooo','.ooyoo.','..ooo..'],{'o':'#ff8a3a','y':'#ffd08a'},.062,(0,0),0); rq=np.array([(x*.062,-.08 if z<0 else .05,z*.062) for x,z in((-6,-1.6),(-5,-1.3),(-4,-1),(-3,-.8),(-2,-.6),(-1,-.4),(0,0),(1,.4),(2,.6),(3,.8),(4,1),(5,1.3),(6,1.6))]); p=G([VX(pl,pc,.062).o,VX(rq,lin('#fff0c0'),.062,m=('gloss',dict(em=.3))).o]); A(lambda t:(setattr(p,'location',P2(tau*t+2.2,1.24,-.3)),p.rotation_euler.__setitem__(1,.3*sin(t))))
    rk,rc=pic(['...r...','..rrr..','..www..','..wbw..','..wbw..','..www..','.rwwwr.','rrwwwrr','r..g..r'],{'r':'#ff2a4a','w':'#f4f6ff','b':'#2ac8ff','g':'#5a607a'},.058,(0,0),0); fl=np.array([(x*.058,0,-.29-j*.058,j) for x in(-1,0,1) for j in range(4 if x==0 else 2)]); fv=VX(fl[:,:3],lin('#ffb02a'),.058,m=('glow',dict(em=3))); g=G([VX(rk,rc,.058,m=('gloss',{})).o,fv.o]); A(lambda t:(setattr(g,'location',P2(tau*t-1.2,1.26,-.35)),g.rotation_euler.__setitem__(1,-(tau*t-1.2)),fv.upd(0,.7+.45*np.sin(tau*(6*t-fl[:,3]*.25)),np.where((fl[:,3]<1)[:,None],lin('#fff0a0'),lin('#ff6a1a')))))
@item('frame','devil',light=dict(rim='#ff6a3a',rim2='#ff2a6a',key=1.15,rimk=1.4),glow=.45,post=lambda o,X,Y,t:o['add'].__iadd__(fx.parts(X,Y,t,40,6,(.08,1),(.012,.024),('#ff8a2a','#ff3a1a','#ffd04a'),.12,((-1.4,1.4),(-1.5,1.5)),1.6,p=6)) is None)
def _():
    n=.1; Q=cells(n,1.0,1.21); a,r=pol(Q); rg=np.random.default_rng(3); c=np.where((r>1.13)[:,None],lin('#ff2a2a'),lin('#a80a1e')); lv=(rg.random(len(Q))<.3)&(r<1.13); VX(Q[~lv],c[~lv]*rg.uniform(.75,1.15,(~lv).sum())[:,None],n,m=('gloss',dict(r=.25))); w=VX(Q[lv],lin('#ff6a10'),n,m=('glow',dict(em=2.2))); ph=rg.random(lv.sum()); A(lambda t:w.upd(0,1,lin('#ff5a08')*(.35+.65*np.sin(tau*(t+ph))**2)[:,None]))
    H=['......kk','.....kkr','....kkrr','...kkrr.','..kkrrr.','..krrrr.','..rrrrr.','...rrrr.']
    for s in(-1,1): q,cc=pic([h if s>0 else h[::-1] for h in H],{'k':'#fff0c8','r':'#d8101e'},.078,(0,0),-.1); g=G([VX(q,cc,.078,m=('gloss',{})).o]); g.location=(s*.72,0,1.16); g.rotation_euler[1]=s*.12; A(lambda t,g=g,s=s:g.rotation_euler.__setitem__(1,s*(.1+.06*sin(2*t))))
    T=np.array([(1.0+.35*math.sin(u*3.4)*.6+u*.12,-.15,-.95+u*.95,u) for u in np.linspace(0,1,12)]); v=VX(T[:,:3],lin('#d8101e'),.085,m=('gloss',{})); sp,sc=pic(['..r..','.rrr.','rrrrr','rrrrr','..r..'],{'r':'#ff2a2a'},.07,(0,0),-.15); g=G([VX(sp,sc,.07,m=('gloss',{})).o]); sw=lambda t,u:.16*u**1.5*np.sin(tau*(t-u*.3)); A(lambda t:(v.upd(np.c_[sw(t,T[:,3]),0*T[:,3],0*T[:,3]]),setattr(g,'location',(T[-1,0]+float(sw(t,1.05)),0,.1)),g.rotation_euler.__setitem__(1,.5*sin(t-.25))))
@item('frame','fire',light=None,glow=.55,thr=.7,n=40)
def _():
    world(k=.15); n=.085; Q=cells(n,1.0,1.58); a,r=pol(Q); v=VX(Q,lin('#fff'),n,m=('glow',dict(em=2.4)),bev=.012)
    def an(t):
        f=fx.fbm(a*14+30,(r-1)*4.2-t*4+20,t*3,(14,4,3),3,2)*1.5; up=np.clip(Q[:,2]*.5+.5,0,1); d=1.12-(r-1)/(.26+.36*up)+f*.75; d=np.floor(np.clip(d,0,1.2)*7)/7; c=fx.ramp(d,fx.FIRE)/2.6; v.upd(np.c_[0*a,-.3*d,0*a],np.where(d>.2,np.clip(.55+d*.5,0,1),0),c)
    A(an)
@item('frame','rainbow',light=dict(rim='#ffffff',rim2='#ffffff',key=1.0),glow=.35,thr=.9,n=40)
def _():
    n=.1; Q=cells(n,1.0,1.32); a,r=pol(Q); v=VX(Q,lin('#fff'),n,m=('gloss',dict(em=.55,r=.15))); A(lambda t:v.upd(np.c_[Q[:,0],0*a,Q[:,2]]*(.055*np.sin(tau*(a*5-t*2-r*.5)))[:,None],np.where(r>1.22,.55+.45*np.sin(tau*(a*5-t*2)),1),np.array([hsv(h) for h in a*2-t-r*.35])))
@item('frame','crown',light=dict(rim='#ffe8a0',rim2='#ffa85a',key=1.35),glow=.35,post=lambda o,X,Y,t:(ringshine(o,X,Y,t,'#fff0b0',k=1.6,n=2),fx.add_glints(o['add'],X,Y,t,[(-.42,1.42,.36,.0),(0,1.5,.42,.33),(.42,1.42,.36,.66),(-1.1,-.4,.26,.2),(1.1,-.4,.26,.7)],'#fff6d0',1.7)) and None)
def _():
    metalring(('#ffc03a','#b8700a'),0,[(['.aaa.','abcba','acdca','abcba','.aaa.'],{'a':'#ffe08a','b':'#ffb01e','c':c,'d':'#ffffff'},P2(a,1.12)[::2]) for a,c in((-pi/2,'#ff2a4a'),(-pi*.1,'#2a9aff'),(-pi*.9,'#2a9aff'))])
    K=['c....c....c','g....g....g','gg..ggg..gg','ggg.gyg.ggg','gggggyggggg','ggrgggggbgg','ggrggpggbgg','yyyyyyyyyyy','ooooooooooo']; q,cc=pic(K,{'g':'#ffc02a','y':'#ffe48a','o':'#c87a0a','r':'#ff2a4a','b':'#2a9aff','p':'#b04aff','c':'#ff5a8a'},.093,(0,0),-.2); gm=np.array([K[8-int(round((z/.093)+4))][int(round(x/.093+5))] in 'rbpc' for x,_,z in q]); g=G([VX(q[~gm],cc[~gm],.093,m=('gold',dict(r=.2)),dep=1.6).o,VX(q[gm],cc[gm],.1,m=('gloss',dict(em=.8,r=.05)),dep=1.7).o]); A(lambda t:(setattr(g,'location',(0,0,1.1+.03*sin(2*t))),g.rotation_euler.__setitem__(1,.05*sin(t))))
