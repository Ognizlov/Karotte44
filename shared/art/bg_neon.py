# Hintergründe: Neon, Code, Tunnel, Städte
from bg3 import *
from bg_land import lg, once
from bg_himmel import milky, stars
from fx import gf, draw_line, bolt
FJ='/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
def glyphs(s,px=48,font=FJ,bold=1):   # Zeichensatz als Feld (n, px, px)
    f=ImageFont.truetype(font,int(px*.88)); o=[]
    for c in s: im=Image.new('L',(px,px)); d=ImageDraw.Draw(im); b=d.textbbox((0,0),c,font=f); d.text(((px-b[2]-b[0])/2,(px-b[3]-b[1])/2),c,fill=255,font=f,stroke_width=bold); o.append(np.asarray(im,float)/255)
    return np.array(o)
KANA='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789Z'
GL=[None]
@nb.njit(parallel=True,fastmath=True,cache=True)
def coderain(u,v,t,G,seed,tail,flick,rows):   # u Spalte, v Zeile (beide Zellmaß), Ergebnis: Helligkeit, Kopf
    n=u.size; o=np.zeros((n,2)); ng,P=G.shape[0],G.shape[1]
    for i in nb.prange(n):
        c=int(math.floor(u[i])); r=int(math.floor(v[i])); fu,fv=u[i]-c,v[i]-r; h=(c*7919+seed*104729)&0xffff; h=(h*31421+6927)&0xffff; a=h/65536.; h2=(h*31421+6927)&0xffff; b=h2/65536.; sp=1+int(b*2.99); per=rows
        hd=((a+t*sp)%1.)*per; d=(hd-r)%per; L=tail*(.5+b)
        if d>L: continue
        k=(r%rows)*131+c*17; g=((k*31421+6927)&0xffff); q=int(t*flick+((g*77)&255)/256.) % int(flick); g=((g+(q*3571 if (g&7)<3 else 0))*31421+6927)&0xffff; g=g%ng
        x=int(fu*P); y=int(fv*P); m=G[g,min(P-1,max(0,y)),min(P-1,max(0,x))]; br=(1-d/L)**1.3; o[i,0]=m*br; o[i,1]=m*(1. if d<1 else 0.)
    return o
def glyphset():
    if GL[0] is None: GL[0]=np.stack([gf(g,.6) for g in glyphs(KANA,40)])
    return GL[0]
def codecol(r,c1='#0aff5a',c2='#d8ffe0'): return r[...,0:1]*H(c1)+r[...,1:2]*H(c2)*1.6
@bg('matrix',n=80,ms=66,crf=4)
def _(X,Y,t):   # drei Ebenen Zeichenregen
    im=lg(Y,[(-1,'#01140a'),(.2,'#011008'),(1,'#000503')])*1.0; G=glyphset()
    for i,(s,k,tl,bl) in enumerate(((.05,.22,16,0),(.078,.55,15,0),(.125,1.25,13,0))):
        a=coderain((X/s+100.5+i*.3).ravel(),((1.2-Y)/s).ravel(),t,G,11+i*7,tl,12,(56,36,24)[i]).reshape(*X.shape,2); im=im*(1-np.clip(a[...,:1]*.6*k,0,1))+codecol(a,('#0a9a4a','#0aff5a','#2aff6a')[i],'#e0ffe8')*k
    im=glow(im,.35,.5,(4,14,36)); return im*(1+.10*smooth(.02,0,np.abs(((Y+t*2.4+1.2)%2.4)-1.2)))[...,None]
@bg('a-matrix',n=80,ms=60,crf=4)
def _(X,Y,t):   # Flug durch einen Gang aus Code
    G=glyphset(); im=np.zeros((*X.shape,3)); hw,hh=1.5,.95; x,y=X-.05*sin(t),Y-.03*cos(t); f=1.15; zx=hw/np.maximum(np.abs(x),1e-4)*f; zy=hh/np.maximum(np.abs(y),1e-4)*f; z=np.minimum(zx,zy); w=zx<zy; s=.125; dz=z*1.0; rows=24
    uw=(dz/s*.62+t*rows)%rows; v1=(hh-y*z/f)/s; a=coderain(np.floor(uw).ravel()+np.mod(uw,1).ravel(),(v1+(np.floor(uw)*5%7)).ravel(),t,G,3,11,12,24).reshape(*X.shape,2); ux=(x*z/f)/s+40; b=coderain(ux.ravel(),uw.ravel(),0*t,G,9,14,12,rows).reshape(*X.shape,2); r=np.where(w[...,None],a,b*np.array((.75,.6))); fog=np.exp(-dz*.16); im=codecol(r,'#0aff5a','#e8ffee')*(fog*2.3)[...,None]; im+=(np.exp(-dz*.55)*.016)[...,None]*H('#0aff6a'); e=np.exp(-(np.abs(zx-zy)/np.minimum(zx,zy)/.018)**2)*fog; im+=(e*1.1)[...,None]*H('#4aff9a'); rr=np.hypot(x/1.5,y); im+=(np.exp(-(rr/.075)**1.2)*2.2+np.exp(-(rr/.3)**1.1)*.35)[...,None]*H('#b8ffd0')
    q=np.random.default_rng(4); n=46   # fliegende Zeichen
    for i in range(n):
        zz=((q.random()-t*q.integers(1,3))%1)*9+.55; px,py=q.uniform(-1.3,1.3)*f/zz,q.uniform(-.8,.8)*f/zz; S=.11*f/zz; j=q.integers(len(G)); k=min(1,(9.5-zz)/3)*min(1,(zz-.55)*3)
        a_=[int((px-S-X[0,0])/(X[0,1]-X[0,0])),int((px+S-X[0,0])/(X[0,1]-X[0,0])),int((Y[0,0]-py-S)/(Y[0,0]-Y[1,0])),int((Y[0,0]-py+S)/(Y[0,0]-Y[1,0]))]; sl=(slice(max(0,a_[2]),max(0,a_[3])),slice(max(0,a_[0]),max(0,a_[1])))
        if X[sl].size: m=mc(G[j],[((py-Y[sl])/S+1)*.5*39,((X[sl]-px)/S+1)*.5*39],order=1,mode='constant'); im[sl]+=(m*k*1.5)[...,None]*H('#5affa0')
    return glow(im,.4,.5,(4,14,36))
def sunstripe(X,Y,cx,cy,R,t,n=7,c1='#ffe84a',c2='#ff2a8a'):   # Synthwave-Sonne
    r=np.hypot(X-cx,Y-cy); v=np.clip((cy+R-Y)/(2*R),0,1); u=v*n*1.6-t; gap=smooth(.42,1.0,v)*.62; f=np.abs((u%1)-.5)*2; st=np.where(v>.4,smooth(gap-.06,gap+.06,f),1.0); return smooth(R,R-.006,r)*st,fx.ramp(v,[(0,c1),(.45,'#ff8a3a'),(1,c2)]),r
def gridfloor(X,Y,t,hy,ch,f,sx,sz,col,sp=2,w=.012,road=None):   # Neongitter-Boden bis zum Horizont
    d=np.maximum(hy-Y,1e-4); z=ch*f/d; x=X*z/f; aa=z*z/(ch*f)*(2/X.shape[0]); ax=z/f*(2/X.shape[0]); l=lambda v,wd,a:np.exp(-(np.abs((v+.5)%1-.5)/(wd+a*.7))**2)*np.minimum(1,(wd*1.6)/(wd+a*.7)); g=l(x/sx,w/sx*2.2,ax/sx)+l(z/sz+t*sp,w/sz*3.0,aa/sz); h=l(x/sx,w/sx*11,ax/sx)*.2+l(z/sz+t*sp,w/sz*16,aa/sz)*.2; return g,h,z,x
def neonsky(X,Y,t,hy,cs): im=lg(Y,[(hy,cs[0]),(hy+.22,cs[1]),(hy+.6,cs[2]),(1,cs[3])]); return stars(im,X,Y,t,360,4,hy+.15,.9)
@bg('synth',n=64,ms=60,static=True,ss=40,glow=0,crf=1)
def _():   # verspiegelte Berge
    view((0,0,.62),(0,10,1.9),50); world('#5a1a8a','#ff5a9a','#ff8a4a',.8); sun((0,.9,.2),3.5,'#ff6aa8',4); area((-6,0,5),e=420,size=5,col='#4ad8ff',target=(0,14,0)); area((6,0,5),e=300,size=5,col='#b04aff',target=(0,14,0))
    def h(x,y): r=nz(x,y,.16,3,5,True)*1.1; return np.maximum(0,np.clip(r-.2,0,2)**1.4*5.2*smooth(1.8,7.5,np.abs(x)-.02*y)*smooth(8,14,y))-.02
    n=64; y=8*(40/8)**np.linspace(0,1,54); Y_,U=np.meshgrid(y,np.linspace(-1,1,n),indexing='ij'); X_=U*Y_*1.0; Z=h(X_,Y_); V=np.stack([X_,Y_,Z],-1).reshape(-1,3); F=gridf(n,54); T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); T=T[(V[T][...,2].max(1)>.01)]; o=obj(meshq(V,T,None,mat('metal','#5a2a9a',r=.22,met=.85),sm=False)); w=o.copy(); w.data=o.data.copy(); link(w); w.data.materials.clear(); w.data.materials.append(mat('glow','#ff5ad8',em=3.0)); m=w.modifiers.new('w','WIREFRAME'); m.thickness=.035; m.use_replace=True; haze('#ff5a9a',.02,14)
def synthpost(o,X,Y,t):
    hy=float(proj([(0,3000,0)])[1][0]); im=neonsky(X,Y,t,hy,('#ff7a8a','#c83aa8','#3a1a7a','#0c0830')); m,c,r=sunstripe(X,Y,0,hy+.42,.46,t); im=im*(1-m[...,None])+c*1.15*m[...,None]; im+=(np.exp(-np.maximum(r-.46,0)/.16)*.6*(1-m))[...,None]*H('#ff4a9a'); a=o['a']; im=im*(1-a)+o['c']; g,h,z,x=gridfloor(X,Y,t,hy,.62,kit.CAM['f'],.8,.8,None,4); fl=(Y<hy)[...,None]; f=np.exp(-z*.035); base=H('#12042e')*1.0+(np.exp(-(z/14)**1)*0)[...,None]; d=hy-Y; rf=bilin(im,X,Y,X,np.minimum(hy+d*1.0,1),1)*.28*np.exp(-d*1.4)[...,None]; fc=base+rf+(g*2.6*f+h*1.3*f)[...,None]*(H('#ff3ad8')*.75+H('#3ad8ff')*.35); fog=1-np.exp(-np.maximum(z-8,0)*.03); fc=fc*(1-fog[...,None])+H('#ff5a9a')*.8*fog[...,None]; im=np.where(fl,fc,im)
    P=[]
    from bg_himmel import palm
    for x0,h_,ln,s in((-1.45,1.25,.2,2),(1.5,1.35,-.22,1),(-1.72,1.05,.12,3),(1.75,1.0,-.1,4)): P+=palm(x0,-1.05,h_,ln,t,s)
    pm=poly(X,P,2); e=np.clip(gf(pm,1.6)-gf(np.roll(pm,-3 if 1 else 0,1),1.6),0,1)*pm; im=over(im,pm,'#0a0420')+(e*1.6)[...,None]*H('#ff5ad8'); o['c']=glow(im,.85,.4); o['a']=np.ones_like(o['a']); o['add']=0
REG['bg:synth'].update(post=synthpost)
@bg('a-waves',n=80,ms=60,crf=1)
def _(X,Y,t):   # Meer aus Leuchtpunkten
    im=lg(Y,[(-1,'#0a0428'),(.1,'#1a0a4a'),(.35,'#0c0830'),(1,'#04031a')]); stars(im,X,Y,t,160,3,.2,.5); nx,ny=230,96; j=np.arange(ny)[:,None]; i=np.arange(nx)[None]; z=1.25*(16/1.25)**(j/(ny-1)); x=(i/(nx-1)-.5)*2*1.95*z/1.5*1.0; z=np.broadcast_to(z,(ny,nx)); h=lambda x,z:.17*np.sin(x*1.35+z*.7-tau*2*t)+.12*np.sin(x*.55-z*1.35+tau*t*2+1)+.09*np.sin(x*2.3+z*2.1-tau*3*t+2)+.12*np.sin(z*.8-tau*2*t+np.sin(x*.7)); y=h(x,z); f=1.5; px=x*f/z; py=(y-.82)*f/z+.22; k=np.clip((y+.42)/.85,0,1); c=fx.ramp(k,[(0,'#2a1aff',.5),(.35,'#6a2aff',.9),(.62,'#ff2ac8',1.4),(.85,'#ff8ad8',2.2),(1,'#ffffff',3)])*(1.15*np.exp(-z*.085)+.05)[...,None]; mix_=smooth(-1.2,1.2,px+.5*np.sin(tau*t)*.4)[...,None]; c2=fx.ramp(k,[(0,'#0a3aff',.5),(.35,'#0a8aff',.9),(.62,'#1affe8',1.4),(.85,'#a0fff0',2.0),(1,'#ffffff',3)])*(1.15*np.exp(-z*.085)+.05)[...,None]; c=(c*(1-mix_)+c2*mix_)*np.minimum(1,z/3.4)[...,None]**1.1; blur=np.abs(1/z-1/3.2)*.012; r=(.0095/z**.72+blur*.6).clip(.0022,.009); splat(im,X,Y,px.ravel(),py.ravel(),r.ravel(),(c*(1/(1+blur*160))[...,None]).reshape(-1,3),2.0)
    for q in range(5):   # Leuchtbänder
        yy=.34+.05*q+.1*np.sin(X*(1.5+.2*q)+tau*(t+q*.17))+.05*np.sin(X*3.1-tau*(2*t)+q); d=np.abs(Y-yy)/(1+.0*X); cc=fx.ramp(np.clip(X/3.6+.5+.12*sin(t+q*.2),0,1),[(0,'#7a2aff'),(.35,'#ff2ab8'),(.7,'#2ad8ff'),(1,'#2affb0')]); im+=(np.exp(-(d/.0038)**2)*(1.5-.2*q)+np.exp(-(d/.03))*.16+smooth(.16,0,yy-Y)*(Y<yy)*.07)[...,None]*cc
    return glow(im,.8,.4)
@bg('a-tunnel',n=72,ms=50,crf=2)
def _(X,Y,t):   # sechseckige Neonröhre mit Ringen
    ro=.35*sin(t)*.5; cx,cy=.3*sin(t),.15*cos(t); f=.92; hx_=lambda x,y:np.maximum(np.abs(y),np.maximum(np.abs(.866*x+.5*y),np.abs(.866*x-.5*y))); c_,s_=math.cos(ro),math.sin(ro); z=f/(hx_(X,Y)+1e-5)
    for _i in range(6): b=1-np.exp(-z*.13); px,py=X-cx*b,Y-cy*b; px,py=px*c_+py*s_,-px*s_+py*c_; z=f/(hx_(px,py)+1e-5)
    r=np.hypot(px,py); a=np.arctan2(py,px)/tau; Q=(a*6)%6; w=np.floor(Q); u=np.tan((Q-w-.5)*tau/6)/np.tan(tau/12); fog=np.exp(-z*.075); per=24; Z=z*2.6+t*per; k=np.floor(Z)%per; aa=np.clip(z*z*.0035,0,.4); im=np.zeros((*X.shape,3))
    hs=lambda a,b,c:np.mod(np.sin(a*12.99+b*78.2+c*37.7)*43758.5,1); pn_=np.floor((u+1)*2.5); h1=hs(k,w,pn_); eu=np.abs(((u+1)*2.5)%1-.5); ez=np.abs(Z%1-.5); im+=(H('#1a0f4a')*(.4+1.1*h1)[...,None]+H('#3a2a8a')*(.35*smooth(.3,.45,np.maximum(eu,ez)))[...,None])*fog[...,None]; im*=(1-.85*smooth(.455,.49,np.maximum(eu,ez)))[...,None]; li=(h1>.86)*smooth(.36,.30,np.maximum(eu,ez))*(.5+.5*np.sin(tau*(3*t+h1*50))); im+=(li*1.6*fog)[...,None]*(H('#2ad8ff')*(h1>.93)[...,None]+H('#ff5ad8')*(h1<=.93)[...,None])
    d3=np.abs((Z+3)%6-3)*.7; m=np.floor((Z+3)/6)%4; rc=sum(H(c)*(m==i)[...,None] for i,c in enumerate(('#ff2ab8','#2ad8ff','#8a4aff','#2affb0'))); im+=((np.exp(-(d3/(.07+aa*.7))**2)*3.2/(1+aa*2)+np.exp(-d3/.42)*.55)*fog)[...,None]*rc; cr=np.exp(-((1-np.abs(u))/(.022+aa*.1))**2)*2.2+np.exp(-(1-np.abs(u))/.12)*.45; pu=.55+.45*np.sin(tau*(Z/per*4-t*7)); im+=(cr*pu*fog)[...,None]*(H('#5a6aff')*.6+rc*.6)
    g=np.exp(-(r/.075)**1.3); im+=(g*1.9)[...,None]*H('#ffffff')+(np.exp(-r/.16)*.6)[...,None]*H('#c88aff'); rg=np.random.default_rng(5); n=80; A_=rg.random(n)*tau; rr=rg.uniform(.3,.8,n); uu=(rg.random(n)-t*rg.integers(2,4,n))%1
    for j in range(8): zz=.7+11*((uu+j*.006)%1); b=1-np.exp(-zz*.13); splat(im,X,Y,np.cos(A_)*rr/zz+cx*b,np.sin(A_)*rr/zz+cy*b,.006/zz**.6,pal(('#ffffff','#8ae8ff','#ff9ae0'),np.arange(n))*(1.3*np.minimum(1,(12-zz)/4)*(1-j/8))[:,None],2.0)
    return glow(im,.8,.4)
@bg('a-warp',n=60,ms=50,crf=2)
def _(X,Y,t):   # Hyperraum
    q=np.random.default_rng(7); r=np.hypot(X,Y)+1e-5; a=np.arctan2(Y,X)/tau; im=np.zeros((*X.shape,3))+H('#02031a')
    for j,(N,sd,k) in enumerate(((150,1,1.0),(96,2,1.5),(44,3,2.4))):
        u=(a%1)*N; i=np.floor(u).astype(int)%N; g=np.random.default_rng(sd); ph=g.random(N)[i]; sp=g.integers(1,3+(j==0),N)[i]; wd=g.uniform(.12,.4,N)[i]; br=(g.random(N)**2.2)[i]; ln=g.uniform(.18,.6,N)[i]; hue=g.random(N)[i]; z=np.log(r*9+1)/np.log(10*2.2); h=(ph+t*sp)%1*1.6-.3; d=(z-(h-ln))/ln; m=np.where((d>0)&(d<1),d**1.6*smooth(1,.94,d),0); x=np.exp(-((u%1-.5)/(wd*.5*(1+.03/r)))**2); c=H('#5a8aff')*(1-smooth(.35,.75,hue))[...,None]+H('#b8e0ff')*(smooth(.35,.55,hue)*(1-smooth(.8,.9,hue)))[...,None]+H('#c86aff')*smooth(.8,.9,hue)[...,None]; im+=(m*x*br*k*4.2*smooth(.02,.16,r))[...,None]*(c+.25*d.clip(0,1)[...,None]**6)
    n=fx.fbm((a%1)*8,np.log(r+.02)*1.6+40-t*6,t*2,(8,6,2),4,5) if 0 else fx.fbm((a%1)*8,(np.log(r+.02)*1.6+40)-t*4,.5+0*r,(8,4,64),4,5); im+=(np.clip(n+.18,0,1)*smooth(.03,.4,r)*np.exp(-r*.55)*.9)[...,None]*(H('#2a3aff')*.8+H('#8a2aff')*.45); im+=(np.exp(-(r/.055)**1.2)*2.6+np.exp(-(r/.2))*.75*(1+.12*sin(3*t)))[...,None]*H('#a8c8ff')+(np.exp(-(r/.02)**2)*3)[...,None]
    s=(t*2)%1; im+=(np.exp(-((r-s*2.3)/(.05+.12*s))**2)*.35*(1-s)**1.4*smooth(0,.1,s))[...,None]*H('#8ab8ff'); return glow(im,.85,.45)
