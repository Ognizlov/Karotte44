# Hintergründe: Städte, Auto, Disco, Regenfenster, Silvester
from bg3 import *
from bg_land import lg, once
from bg_himmel import milky, stars, palm
from bg_neon import sunstripe, gridfloor, neonsky, FJ, glow
from fx import gf, bolt, draw_line
def win(V,F,C_,p,ax,ay,nx,ny,w,h,cols,q,dens=.55,k=(1,1),gap=.32,grp=0):   # Fensterraster auf einer Fassade
    p,ax,ay=[np.array(v,float) for v in(p,ax,ay)]
    for i in range(nx):
        on=q.random()<.5
        for j in range(ny):
            if grp and j%grp==0: on=q.random()<dens
            if (q.random()<dens) if not grp else on:
                a=p+ax*(w*(i+.5)/nx)+ay*(h*(j+.5)/ny); dx,dy=ax*w/nx*(.5-gap/2),ay*h/ny*(.5-gap/2); b=len(V); V.extend([a-dx-dy,a+dx-dy,a+dx+dy,a-dx+dy]); F.append((b,b+1,b+2,b+3)); C_.extend([np.array(H(cols[q.integers(len(cols))]))*q.uniform(.25,1.3)]*4)
@bg('a-retro',n=64,ms=56,static=True,ss=52,glow=0,crf=1,samples=12)
def _():
    view((0,-6.9,1.75),(0,4,1.62),42); world('#4a1a8a','#ff5aa0','#2a0a4a',.8); area((-4,-1,3.5),e=260,size=2,col='#3ad8ff'); area((4,-1,3.5),e=260,size=2,col='#ff3ad8'); area((0,5,2.2),e=420,size=4,sy=1.2,col='#ff8a4a'); area((0,-4,4),e=60,size=3,col='#c8b0ff'); bd=mat('metal','#a8b0c8',r=.24,met=.9,coat=.6); dk=mat('gloss','#0c0814',r=.2); gl=mat('gloss','#0a0618',r=.04,coat=1); rl=mat('glow','#ff1a3a',em=7); P=[]
    def loft(st,m,bev=.03):   # Stationen: (y, halbe Breite unten, oben, z unten, z oben)
        V=[];F=[]
        for y,w0,w1,z0,z1 in st: V+=[(-w0,y,z0),(w0,y,z0),(w0*1.03,y,z0+(z1-z0)*.55),(w1,y,z1),(-w1,y,z1),(-w0*1.03,y,z0+(z1-z0)*.55)]
        for i in range(len(st)-1): F+=[(i*6+j,i*6+(j+1)%6,i*6+6+(j+1)%6,i*6+6+j) for j in range(6)]
        n=len(st)-1; F+=[(5,4,3,2,1,0),tuple(n*6+j for j in range(6))]; return bevel(addo('lo',pymesh(V,F),m,smooth_=False),bev)
    P.append(loft([(-1.55,.86,.80,.30,.74),(-1.2,.90,.84,.24,.80),(-.2,.90,.84,.22,.80),(.7,.90,.82,.22,.72),(1.7,.86,.74,.24,.50),(1.95,.80,.66,.30,.42)],bd)); P.append(loft([(-1.28,.74,.62,.74,.82),(-.62,.76,.55,.76,1.10),(.12,.76,.54,.76,1.12),(.95,.74,.60,.70,.76)],gl,.03)); P.append(loft([(-.66,.57,.545,1.085,1.12),(.14,.56,.53,1.085,1.135)],bd,.015))
    for i in range(7): u=i/6; P.append(box((0,-1.2+.56*u,.835+.26*u),(.66-.10*u,.035,.012),dk,(-28,0,0),.006))
    P+=[box((0,-1.565,.57),(.78,.02,.125),dk,bev=.02),box((0,-1.60,.38),(.86,.07,.075),dk,bev=.03)]
    for s in(-1,1): P+=[box((s*(.33+.145*i),-1.59,.585),(.06,.012,.072),rl,bev=.01) for i in range(3)]+[box((s*.5,-1.595,.475),(.235,.012,.012),rl,bev=0)]
    P+=[box((0,-1.585,.56),(.15,.012,.065),mat('vinyl','#ffd84a'),bev=.01),text('PARTY',(0,-1.60,.56),.085,mat('matte','#1a0a2a'),.004,bev=0),box((0,-1.42,1.0),(.84,.10,.018),bd,(8,0,0),.012)]+[box((s*.68,-1.42,.9),(.02,.07,.1),bd,bev=.01) for s in(-1,1)]+[cyl((s*.34,-1.66,.31),.055,.14,mat('chrome','#c8d0e0'),(90,0,0)) for s in(-1,1)]+[cyl((s*.34,-1.735,.31),.04,.01,mat('glow','#4ab8ff',em=7),(90,0,0),bev=0) for s in(-1,1)]
    P+=[box((s*.905,-.1,.27),(.012,1.2,.012),mat('glow','#ff3ad8',em=6),bev=0) for s in(-1,1)]+[box((s*.8,.62,.86),(.09,.05,.05),bd,bev=.02) for s in(-1,1)]
    car=dyn(G(P)); A(lambda t:(setattr(car,'location',(.05*sin(t),0,.02+.006*sin(6*t)+.004*sin(11*t))),setattr(car,'rotation_euler',(0,math.radians(.5)*sin(3*t),math.radians(1.5)*sin(t)))))
    for y in(-1.0,1.25):
        for s in(-1,1):
            o=dyn(G([cyl((0,0,0),.31,.24,mat('rubber','#0c0a10'),(0,90,0),bev=.04),cyl((s*.02,0,0),.2,.23,mat('chrome','#d0d8f0'),(0,90,0))]+[box((s*.135,.1*math.cos(tau*i/5),.1*math.sin(tau*i/5)),(.012,.075,.022),dk,(math.degrees(tau*i/5),0,0),.005) for i in range(5)],(0,0,0))); o.location=(s*.80,y,.31); A(lambda t,o=o:setattr(o,'rotation_euler',(-tau*5*t,0,0)))
    lamp((0,-1.95,.5),16,.25,'#ff1a3a'); q=np.random.default_rng(3); V=[];F=[];C_=[]; bm=mat('matte','#160a30',r=.7)
    for i in range(120):
        x=-68+136*i/119+q.uniform(-.4,.4); h=1.7*(1.2+6*np.exp(-(abs(abs(x)-9)/6)**2)*q.uniform(.35,1.1)); w=q.uniform(.45,.9); y=60+q.uniform(-3,3)
        if abs(x)<4.6: h*=.45
        box((x,y,h/2),(w,.8,h/2),bm,bev=0); win(V,F,C_,(x-w,y-.83,.1),(1,0,0),(0,0,1),max(2,int(w*7)),int(h*5),2*w,h-.2,('#ffb0e0','#8ad8ff','#ffd88a','#ff6ad0'),q,.4)
        if q.random()<.3: cyl((x,y,h+.5),.03,1.0,bm,bev=0); ball((x,y,h+1),.07,mat('glow','#ff2a5a',em=5),seg=8)
    obj(meshq(V,F,np.array(C_),mat('glow','@col',em=1.6),sm=False)); haze('#e84a9a',.008,20)
def retropost(o,X,Y,t):
    hy=float(proj([(0,3000,0)])[1][0]); im=neonsky(X,Y,t,hy,('#ff8a7a','#d83aa0','#40197e','#0c0830')); m,c,r=sunstripe(X,Y,0,hy+.36,.46,t); im=im*(1-m[...,None])+c*1.1*m[...,None]; im+=(np.exp(-np.maximum(r-.46,0)/.16)*.6*(1-m))[...,None]*H('#ff4a9a'); up=(Y>=hy)[...,None]; a=o['a']; bk=np.where(up,im*(1-a)+o['c'],im); f=kit.CAM['f']; g,h,z,x=gridfloor(X,Y,t,hy,1.75,f,1.6,1.6,None,8); d=hy-Y; rf=bilin(bk,X,Y,X,np.minimum(hy+d*1.05,1),1)*np.exp(-d*1.1)[...,None]; rw=2.35; on=smooth(.02,-.02,np.abs(x)-rw); aa=z/f/X.shape[0]*2; ln=lambda c,w:np.exp(-((x-c)/(w+aa))**2); fl=H('#12042e')+rf*.22+(g*2.2+h*1.1)[...,None]*(H('#c83aff')*.6+H('#3ad8ff')*.35)*(1-on)[...,None]; n=fx.pn(x*9+40,(z*.9+t*12.8*.0+0),0*x+.5,(128,64,64),4); rd=H('#0c0820')*(1+.3*n)[...,None]+rf*.42; ds=smooth(.30,.26,np.abs(((z*.25+t*4)%1)-.5)); rd=rd+((ln(0,.055)*ds)*2.4)[...,None]*H('#fff0c8'); fl=fl*(1-on[...,None])+rd*on[...,None]+((ln(rw,.045)+ln(-rw,.045))*3.2+(np.exp(-np.abs(np.abs(x)-rw)/.3))*.35)[...,None]*H('#ff3ad8'); fog=1-np.exp(-np.maximum(z-10,0)*.02); fl=fl*(1-fog[...,None])+H('#ff5a9a')*.85*fog[...,None]; im=np.where(up,bk,fl)
    P=[]; L=[]
    for i in range(10):   # Palmen und Leitpfosten rasen vorbei
        u=((i/10)-t*1)%1; zz=3.2+40*u
        for s in(-1,1): xx=s*3.9*f/zz; yy=hy-1.75*f/zz; hh=3.6*f/zz; P.append((zz,palm(xx,yy,hh,-s*hh*.10,t,i%3+1),min(1,(1-u)*5)))
        for q_ in(0,.5): u2=((i+q_)/10-t*1)%1; z2=2.2+40*u2; [L.append((s*2.62*f/z2,hy-(1.75-.42)*f/z2,z2,min(1,(1-u2)*4))) for s in(-1,1)]
    for zz,p,k in sorted(P,key=lambda v:-v[0]): m=poly(X,p,1 if zz>14 else 2)*k; im=over(im,m,mixf('#0a0420','#a02a80',np.full((1,1),min(.75,(zz-3)*.02))))
    L=np.array(L); splat(im,X,Y,L[:,0],L[:,1],.02*2.2/L[:,2]+.002,H('#3ad8ff')*3*L[:,3:4],1.0); s=np.clip(gf(np.where(Y<hy+.02,a[...,0],0),5)*1.0,0,1)
    im=im*(1-np.where(up,0,a))+np.where(up,0,o['c']); sh=np.exp(-((X/.4)**2+((Y-float(proj([(0,-1.5,0)])[1][0])+.01)/.05)**2)**1.2)*(1-a[...,0]); im=im*(1-.8*sh[...,None])+(sh*.45)[...,None]*H('#ff3a8a'); o['c']=glow(im,.9,.42); o['a']=np.ones_like(o['a']); o['add']=0
REG['bg:a-retro'].update(post=retropost)
def tower(x,y,w,d,h,V,F,C_,q,bm,cols,dens=.45,nx=None,fl=5.0,sides=(1,1,1),top=1,grp=0,dn=4):
    box((x,y,h/2),(w,d,h/2),bm,bev=0); nx=nx or max(2,int(w*4)); e=.02
    if sides[0]: win(V,F,C_,(x-w,y-d-e,.2),(1,0,0),(0,0,1),nx,int(h*fl/2),2*w,h-.4,cols,q,dens,grp=grp)
    if sides[1]: win(V,F,C_,(x-w-e,y-d,.2),(0,1,0),(0,0,1),max(2,int(d*dn)),int(h*fl/2),2*d,h-.4,cols,q,dens,grp=grp)
    if sides[2]: win(V,F,C_,(x+w+e,y-d,.2),(0,1,0),(0,0,1),max(2,int(d*dn)),int(h*fl/2),2*d,h-.4,cols,q,dens,grp=grp)
@bg('a-city',n=72,ms=60,static=True,ss=64,glow=.5,thr=.9,crf=2)
def _():
    view((0,-2,1.55),(0,10,3.3),58); world('#3a2a8a','#a03a9a','#0a0618',.35); q=np.random.default_rng(11); V=[];F=[];C_=[]; bm=mat('gloss','#141028',r=.35,coat=.2); cols=('#ffd8a0','#ffb870','#8ad8ff','#ff8ad8','#b8a0ff'); y=1.5
    for s in(-1,1):
        y=.6
        while y<60: d=q.uniform(1.1,2.0); h=q.uniform(6,15)*(1+y*.012); w=1.6; xx=s*(3.6+w+q.uniform(-.25,.35)); tower(xx,y+d,w,d,h,V,F,C_,q,bm,cols,.36,nx=9,fl=6.4,sides=(1,s>0,s<0),dn=7); [box((s*(3.55),y+d,zz),(.12,d*.96,.05),mat('gloss','#241c44'),bev=0) for zz in(1.5,3.0)]; y+=2*d+.12
    for i in range(16): x=q.uniform(-14,14); tower(x,62+q.uniform(0,12),q.uniform(1.5,3),1,q.uniform(14,34)*(.6 if abs(x)<4 else 1),V,F,C_,q,bm,cols,.4,sides=(1,0,0),fl=3)
    obj(meshq(V,F,np.array(C_),mat('glow','@col',em=1.7),sm=False)); addo('gr',meshq([(-4,-4,0),(4,-4,0),(4,90,0),(-4,90,0)],[(0,1,2,3)]),mat('gloss','#0c0a18',r=.09,coat=0,bump=.22,bscale=2.4)); [box((s*3.1,30,.06),(.55,34,.06),mat('gloss','#1a1630',r=.25,bump=.2),bev=.02) for s in(-1,1)]
    ne=lambda c,e=6:mat('glow',c,em=e); C5=('#ff2ab8','#2ad8ff','#ffd02a','#8a4aff','#2affa0','#ff4a3a')
    T=['ラーメン','カラオケ','ゲーム','バー','ホテル','スシ','ネオン','パーティ','ナイト','クラブ','サイバー','コーヒー']
    for i,s_ in enumerate(T):   # senkrechte Leuchtschilder
        s=-1 if i%2 else 1; yy=2.6+i*1.75; zz=q.uniform(2.6,4.4)+.05*i; c=C5[i%6]; n=len(s_); hh=.52*n; x=s*(3.15-.0*i); box((x,yy,zz+hh/2),(.33,.06,hh/2+.12),mat('gloss','#0c0820'),bev=.02); L=[(x-.33,yy-.075,zz-.12),(x+.33,yy-.075,zz-.12),(x+.33,yy-.075,zz+hh+.12),(x-.33,yy-.075,zz+hh+.12)]; tube(L,.022,ne(c,7),cyc=True,smooth_=False)
        for k,ch in enumerate(s_): text(ch,(x,yy-.075,zz+hh-.52*(k+.5)),.5,ne(C5[(i+2)%6] if i%3 else '#ffffff',5),.012,font=FJ,bev=0)
        lamp((x-s*.5,yy-.6,zz+hh/2),26,.4,c)
    for i,(x,yy,zz,s_,c,z_) in enumerate(((-2.75,3.6,2.05,'OPEN','#2affa0',.34),(2.7,4.6,2.0,'BAR 24h','#ff2ab8',.34),(-2.7,8.0,2.3,'ARCADE','#ffd02a',.5),(2.65,9.5,2.4,'PARTY','#2ad8ff',.55))): text(s_,(x,yy,zz),z_,ne(c,7),.02,bev=.006); lamp((x,yy-.6,zz),14,.3,c)
    for s in(-1,1):
        for i in range(14): yy=1.4+i*2.6; sc_=q.choice(('#ffcf8a','#ff9ad8','#8ae0ff')); box((s*3.5,yy,.85),(.05,.95,.55),ne(sc_,.8),bev=0); [box((s*3.43,yy+u,.85),(.03,.03,.58),mat('gloss','#0c0818'),bev=0) for u in(-.95,-.32,.32,.95)]; [box((s*3.43,yy,zz),(.03,.97,.03),mat('gloss','#0c0818'),bev=0) for zz in(.3,1.0,1.4)]; box((s*3.36,yy,1.62),(.12,.97,.14),mat('gloss','#1a1030'),bev=.02); box((s*3.23,yy,1.62),(.012,.8,.07),ne(C5[(i*2+(s>0))%6],4),bev=0); [ball((s*3.4,yy+q.uniform(-.85,.85),.4+.0*k),(.05,.09,q.uniform(.08,.3)),mat('matte',('#3a1a3a','#1a1a3a','#5a2a2a')[k%3]),seg=10) for k in range(5)]; lamp((s*2.9,yy,1.0),7,.4,'#ffc080' if i%2 else '#c08aff')
    for i in range(7): yy=4+i*3.1; pts=[(-3.3+6.6*u,yy,4.2+.12*i+q.uniform(-.2,.2)*0-1.0*(1-(2*u-1)**2)*-.0-.55*math.sin(pi*u)) for u in np.linspace(0,1,14)]; tube(pts,.012,mat('matte','#0a0814')); [ball((p[0],p[1],p[2]-.12),(.11,.11,.13),ne('#ff5a2a' if i%2 else '#ff3a6a',2.6),seg=14) for p in pts[2:-2:2]] if i<4 else 0
    for i in range(3): x=(1.1,-.9,.7)[i]; yy=(5.2,8.5,13)[i]; u=[blob([C((0,0,.35),(0,0,.95),.15,.13,'#141024'),E((0,0,1.18),.12,'#241a2a'),C((-.07,0,.0),(-.06,0,.4),.06,.07,'#0c0a18'),C((.09,.08,.0),(.06,0,.4),.06,.07,'#0c0a18')],('matte',{}),res=.035,loc=(x,yy,0))]; lathe([(0,.18),(.3,.12),(.52,0),(.5,-.0),(.28,.09),(0,.14)],mat('gloss',('#ff3a8a','#3ad8ff','#ffd84a')[i],r=.2,em=.5),(x+.05,yy,1.52),seg=8); cyl((x+.05,yy,1.35),.012,.6,'#222')
    haze('#7a2a8a',.028,4)
    rd=ne('#ff2a3a',9); wt=ne('#fff0d8',9)
    for i in range(8):   # Schwebewagen
        dr=1 if i%2 else -1; sz=.32; b=dyn(G([box((0,0,0),(.42,.85,.13),mat('gloss','#1a1636',r=.15),bev=.06),box((0,-.05,.17),(.3,.45,.1),mat('gloss','#0a0a20',r=.05),bev=.05)]+[box((s*.3,-.86,.02),(.09,.02,.04),rd if dr>0 else wt,bev=0) for s in(-1,1)]+[box((0,0,-.15),(.3,.7,.015),ne(C5[i%6],8),bev=0)])); x=dr*(1.35 if i<4 else .55); z=(3.3,4.4,5.4,6.6,3.9,5.0,6.0,7.4)[i]; ph=q.random(); A(lambda t,b=b,x=x,z=z,ph=ph,dr=dr:setattr(b,'location',(x,(-1.5+62*((ph+t*dr)%1)),z+.06*sin(2*t+ph))))
REG['bg:a-city'].update(bg=lambda X,Y,t:lg(Y,[(-.2,'#d84aa0'),(.2,'#6a2a8a'),(1,'#120a34')]),post=lambda o,X,Y,t:rainpost(o,X,Y,t))
def rainpost(o,X,Y,t,k=1.0,col='#b8c8ff'):
    a=np.zeros(X.shape)
    for i,(s,w,sp,b) in enumerate(((.035,.0014,5,.16),(.075,.0024,4,.2),(.17,.0046,3,.2))):
        xs=X+Y*.10; c=np.floor(xs/s); q=np.random.default_rng(i); R=q.random((3,4000)); j=c.astype(int)%4000; u=(Y*.36+R[0][j]+t*(sp+(R[1][j]*3).astype(int)))%1; x=(xs/s-c-.5-(R[2][j]-.5)*.7)*s; ln=.06+.05*i; a+=np.exp(-(x/w)**2)*np.where(u<ln,(u/ln)*(1-u/ln)*4,0)*b
    o['add']=o['add']+(a*k*2)[...,None]*H(col)
@bg('lv-city',n=84,ms=60,static=True,ss=60,glow=.5,thr=.9,crf=1)
def _():
    view((0,-14,8.2),(0,16,6.6),50); world('#2a2a8a','#8a3aa8','#1a0a3a',.45); q=np.random.default_rng(5); V=[];F=[];C_=[]; bm=mat('gloss','#16143a',r=.3,coat=.4); bm2=mat('metal','#3a4a8a',r=.25,met=.8); c1=('#ffd8a0','#ffc070','#8ad8ff','#a8e8ff','#ff9ae0'); ne=lambda c,e=6:mat('glow',c,em=e); C5=('#2ad8ff','#ff2ab8','#8a4aff','#2affb0','#ffb02a')
    for iy in range(26):
        for ix in range(-13,14):
            x=ix*2.3+q.uniform(-.25,.25)+(.0); y=-4+iy*2.6+q.uniform(-.2,.2)
            if abs(x)<1.7 or (abs(x)<5.4 and 15<y<27): continue
            r=math.hypot(x*.8,(y-26)); h=1.2+q.gamma(2.2,1.0)*1.15+7.5*math.exp(-(r/13)**2)*q.uniform(.35,1.0); h*=1 if y>2 else .55; w=q.uniform(.55,.98); d=q.uniform(.6,1.0); tower(x,y,w,d,h,V,F,C_,q,bm,c1,.5,sides=(1,x>0,x<0),fl=4.2,grp=0)
            if h>5: 
                c=C5[q.integers(5)]
                if q.random()<.75: tube([(x-w,y-d,h),(x+w,y-d,h),(x+w,y+d,h),(x-w,y+d,h)],.035,ne(c,8),cyc=True,smooth_=False)
                if q.random()<.45: [box((x+s*(w+.015),y-d-.015,h/2),(.025,.025,h/2),ne(c,6),bev=0) for s in(-1,1)]
                if q.random()<.55: cyl((x,y,h+.9),.035,1.8,bm,bev=0); ball((x,y,h+1.85),.08,ne('#ff2a4a',9),seg=8)
                if q.random()<.4: box((x,y,h+.35),(w*.6,d*.6,.35),bm,bev=0)
    kx=[(0,0,13.5)]; lathe([(2.6,0),(2.2,1.5),(1.5,4),(1.1,8),(1.0,12),(1.6,13.2),(1.75,14),(1.2,14.6),(.55,15.4),(.18,18),(.03,22)],bm2,(0,21,0),seg=10)
    for a in range(10):
        A0=tau*(a+.0)/10; pr=[(2.6,0),(2.2,1.5),(1.5,4),(1.1,8),(1.0,12),(1.6,13.2)]; tube([((r+.03)*math.cos(A0),21+(r+.03)*math.sin(A0),z) for r,z in pr],.03,ne('#2ad8ff',7),smooth_=False)
        for z in np.linspace(.6,12.6,44): r=np.interp(z,[p[1] for p in pr],[p[0] for p in pr])+.02; A1=tau*(a+.5)/10; c_,s_=math.cos(A1),math.sin(A1); m=np.array((c_*r*.95,21+s_*r*.95,z)); tn=np.array((-s_,c_,0))*r*.2; b=len(V); V.extend([m-tn-(0,0,.06),m+tn-(0,0,.06),m+tn+(0,0,.06),m-tn+(0,0,.06)]); F.append((b,b+1,b+2,b+3)); C_.extend([H('#ffe0b0' if q.random()<.6 else '#8ae8ff')*q.uniform(.3,1.3)]*4)
    obj(meshq(V,F,np.array(C_),mat('glow','@col',em=1.9),sm=False)); [torus((0,21,z),r,.05,ne('#ff2ab8',9),(0,0,0),80,8) for z,r in((13.6,1.85),(14.3,1.6))]; ball((0,21,22),.16,ne('#ffffff',14),seg=12); lamp((0,18,13),900,1,'#ff5ad8'); lamp((0,17.5,3),500,1,'#2ad8ff')
    addo('gr',meshq([(-60,-20,0),(60,-20,0),(60,90,0),(-60,90,0)],[(0,1,2,3)]),mat('gloss','#120e2c',r=.2,coat=0)); box((0,20,.02),(1.05,46,.02),ne('#5a2ab8',.6),bev=0)
    for i in range(-4,24): lamp((0,i*2.6,1.2),30,.6,'#ff8a5a' if i%2 else '#b86aff')
    for k,(z,r,w,c,n) in enumerate(((9.6,3.3,.05,'#2affe0',1),(11.0,2.7,.04,'#ff5ad8',-1),(8.2,4.1,.045,'#8a6aff',1))):   # Hologrammringe
        g=[torus((0,0,0),r,w,ne(c,5),(0,0,0),96,8)]+[box((r*math.cos(a),r*math.sin(a),0),(.16,.05,.13),ne(c,6),(0,0,math.degrees(a)+90),0) for a in np.linspace(0,tau,8,endpoint=False)]; g=dyn(G(g)); g.location=(0,21,z); A(lambda t,g=g,n=n,k=k:setattr(g,'rotation_euler',(.12*math.sin(k+1),.1*math.cos(k*2),tau*n*t/4)))
    wt=ne('#fff0d0',9); rd=ne('#ff3a4a',9); cy=ne('#6ae8ff',9)
    def ship(m,L=.34): return meshq([(x*.05,y*L,z*.045) for x in(-1,1) for y in(-1,1) for z in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],None,m,sm=False)
    S_=[ship(m) for m in(wt,rd,cy)]
    for ln,(x,z,dr,n,m) in enumerate(((-.45,.35,1,20,1),(.45,.35,-1,20,0),(-1.0,4.6,1,13,1),(-.55,5.0,1,12,2),(1.0,4.6,-1,13,0),(.55,5.2,-1,11,0))):
        for i in range(n): b=dyn(obj(S_[m])); A(lambda t,b=b,x=x,z=z,dr=dr,i=i,n=n:setattr(b,'location',(x+(0 if z<1 else (3.9*smooth(9,15,yy:=-12+82*(((i+dr*2*t)/n)%1))*(1-smooth(27,33,yy)))*np.sign(x)),-12+82*(((i+dr*2*t)/n)%1),z))) 
    for k in range(3):   # Querverkehr
        for i in range(16): b=dyn(obj(S_[k],rot=(0,0,90))); A(lambda t,b=b,k=k,i=i:setattr(b,'location',(-34+68*(((i+(1,-1,1)[k]*2*t)/16)%1),(12.6,30.5,7.4)[k],(6.6,9.5,3.6)[k])))
    haze('#7a3ab0',.0165,14)
REG['bg:lv-city'].update(bg=lambda X,Y,t:mcbg(X,Y,t),post=lambda o,X,Y,t:mcpost(o,X,Y,t))
def mcbg(X,Y,t):
    im=lg(Y,[(-.3,'#ff6aa8'),(.05,'#a83ab8'),(.4,'#3a2290'),(1,'#0a0a34')]); stars(im,X,Y,t,420,4,.1,.8); im+=milky(X+.2,Y-.6,t,8,.35,'#4a6aff','#ff8ad8',.5); r=np.hypot(X-.98,Y-.62); m=smooth(.2,.194,r); tx=once('mcm',lambda:.85+.8*nz(X,Y,5,5,4)); lit=smooth(-.24,.2,(X-.98)*.8+(Y-.62)*.6+.05); im=im*(1-m[...,None])+(H('#ffd8f0')*(.12+.95*lit*tx)[...,None])*m[...,None]; im+=(np.exp(-np.maximum(r-.2,0)/.12)*.3*(1-m))[...,None]*H('#ff9ae0'); e=np.abs(np.hypot((X-.98)*.94+(Y-.62)*.34,((Y-.62)*.94-(X-.98)*.34)*3.6)-.36); bk=((Y-.62)*.94-(X-.98)*.34>0)&(r<.2); im+=((np.exp(-(e/.018)**2)+.6*np.exp(-((e-.05)/.012)**2))*.75*(1-bk))[...,None]*H('#e8b8ff'); return im
def mcpost(o,X,Y,t):
    b=np.zeros(X.shape)
    for i,(x0,a0,am) in enumerate(((-1.15,.2,.3),(-.55,-.1,.25),(.62,.15,.28),(1.3,-.25,.3))): a=a0+am*sin(t+i*.27); y0=-.25; dx,dy=X-x0,Y-y0; al=dx*math.sin(a)+dy*math.cos(a); ac=dx*math.cos(a)-dy*math.sin(a); b+=np.exp(-(ac/(.008+.05*np.maximum(al,0)))**2)*np.exp(-np.maximum(al,0)*.9)*(al>0)*.22
    o['add']=o['add']+b[...,None]*H('#a8c8ff')*(1-.75*o['a']); x,y,_=proj([(0,21,22)]); g=.7+.3*sin(3*t); o['add']+=(fx.glint(X,Y,x[0],y[0],.22)*1.2*g)[...,None]*H('#c8f0ff')
