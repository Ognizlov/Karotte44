from run import *
from av_misc import stars_post
import fx
n_=.088
def V(prims,**k): k.setdefault('n',n_); k.setdefault('k',.04); return voxel(prims,**k)
def show(o,z=-.85,yaw=.5,hop=.0,rot=(0,0,0),f=1,sq=.05,tilt=.1):
    g=G(o if isinstance(o,list) else [o],(0,0,z)); g.rotation_euler[0]=tilt
    def an(t):
        h=abs(math.sin(pi*2*f*t)) if hop else 0; g.location[2]=z+hop*h; g.rotation_euler[2]=yaw*sin(t); s=sq*(1-min(1,h*3)) if hop else sq*.5*(1+sin(2*t)); g.scale=(1+s,1+s,1-s*1.3)
    A(an); return g
def ey(x,y,z,w=.09,h=.13,c='#0c0a14',d=.5): return Bx((x,y,z),(w,d,h),.0,c)
@item('avatar','slime',bg=('#4a2ad8','#120632','grid','#8affa0'),light=dict(rim='#b8ff9a',rim2='#7ad8ff',key=1.2))
def _(): return show([V([E((0,0,-.42),(.74,.62,.44),'#58e048'),E((0,0,-.08),(.5,.42,.42),'#6cf05a'),E((.02,0,.34),(.14,.13,.14),'#6cf05a')],k=.2,paint=[ey(-.27,-.6,-.26),ey(.27,-.6,-.26),ey(-.31,-.6,-.2,.045,.045,'#fff'),ey(.23,-.6,-.2,.045,.045,'#fff'),ey(0,-.7,-.52,.14,.045,'#0f5a2a'),ey(-.3,-.35,.12,.09,.09,'#d0ffc0',.3)],m=('gloss',dict(r=.15,sss=.3)))],hop=.32) and None
@item('avatar','shroom',bg=('#2f7de8','#0c1f5a','grid','#bfe0ff'),light=dict(rim='#ffe0c8',rim2='#8ad0ff',key=1.15))
def _():
    r='#e8283c'; return show(V([S(lambda P:np.maximum(E((0,0,.1),(.8,.74,.6)).f(P),-(P[...,2]-.08)),r,(-.8,-.8,.06),(.8,.8,.72)),E((0,0,-.4),(.42,.4,.5),'#ffe6c4'),E((0,0,.06),(.66,.6,.05),'#e8cfae')],paint=[E(c,(q,q,q),'#fff') for c,q in(((0,-.62,.42),.2),((-.6,-.3,.3),.18),((.62,-.25,.32),.18),((.1,-.05,.75),.2),((-.35,.4,.55),.2),((.4,.5,.4),.2))]+[ey(-.16,-.45,-.32,.045,.13,d=.3),ey(.16,-.45,-.32,.045,.13,d=.3)]),hop=.2) and None
@item('avatar','ghost',bg=('#5a4af0','#0d0830','grid+stars','#c8b8ff'),light=dict(rim='#b8d8ff',rim2='#e0a8ff'))
def _():
    b=V([C((0,0,.2),(0,0,-.7),.55,.57,'#f4f6ff'),*[E((s*.62,-.15,-.1),(.16,.14,.12),'#f4f6ff') for s in(-1,1)]],sub=[Bx((x,0,-.95),(.09,1,.22),.0) for x in(-.36,0,.36)],paint=[ey(-.2,-.5,.2,.09,.18),ey(.2,-.5,.2,.09,.18),ey(-.2,-.5,.1,.04,.04,'#8a7aff'),ey(.2,-.5,.1,.04,.04,'#8a7aff'),ey(0,-.5,-.16,.09,.09)]); g=show(b,yaw=.6,sq=.02); A(lambda t:g.location.__setitem__(2,-.85+.09*sin(t)))
@item('avatar','frog',bg=('#2ac8a0','#06403c','half','#c8ffe8'),light=dict(rim='#d8ffb0',rim2='#8ae0ff',key=1.15))
def _():
    c='#4ac83a'; b=V([E((0,0,-.12),(.72,.56,.44),c),*[E((s*.42,-.08,.34),(.24,.24,.24),c) for s in(-1,1)],E((0,.05,-.66),(.6,.45,.3),c),*[E((s*.55,-.3,-.8),(.2,.24,.1),'#2f9a28') for s in(-1,1)]],paint=[*[ey(s*.42,-.35,.38,.14,.14,'#fff',.2) for s in(-1,1)],*[ey(s*.42-.02,-.4,.36,.075,.1,'#0c0a14',.2) for s in(-1,1)],ey(0,-.7,-.2,.5,.045,'#1a5a1a',.35),*[ey(s*.56,-.5,-.1,.09,.05,'#ff9ab8',.3) for s in(-1,1)],E((0,-.5,-.62),(.4,.4,.3),'#d0f59a')]); g=show(b,hop=.25,z=-.88)
@item('avatar','cat',bg=('#ff7ab0','#5a1048','half','#ffe0f0'),light=dict(rim='#ffd8a8',rim2='#a8c8ff',key=1.15))
def _():
    c='#ff9a3a';d='#d8641a';w='#fff2e0'; b=V([Bx((0,0,.1),(.56,.44,.44),.12,c),*[C((s*.36,0,.4),(s*.44,0,.7),.22,.1,c) for s in(-1,1)],Bx((0,.05,-.66),(.4,.36,.3),.1,c),*[Bx((s*.24,-.34,-.88),(.12,.13,.1),.03,w) for s in(-1,1)]],paint=[*[ey(s*.27,-.5,.12,.07,.12,'#1c1420') for s in(-1,1)],*[ey(s*.27-.04,-.5,.18,.03,.04,'#fff') for s in(-1,1)],ey(0,-.5,-.04,.05,.045,'#ff6a8a'),ey(0,-.5,-.18,.26,.1,w),ey(0,-.3,.5,.05,.12,d),*[ey(s*.18,-.3,.52,.045,.09,d) for s in(-1,1)],*[Bx((s*.6,0,z),(.14,.3,.04),.0,d) for s in(-1,1) for z in(.0,.18)],*[E((s*.4,-.2,.52),(.1,.12,.17),'#ff9ab0') for s in(-1,1)]])
    tl=V([Pt([(0,.4,-.8),(.5,.5,-.8),(.85,.45,-.5),(.8,.4,-.15)],(.09,.09,.09,.08),c)],paint=[E((.8,.4,-.12),(.16,.16,.12),w)]); t_=G([tl],(0,.4,-.8)); sway(t_,8,2); show([b,t_],z=-.95,yaw=.45,sq=.025)
@item('avatar','penguin',bg=('#5ad0ff','#0c3a8a','grid','#ffffff'),light=dict(rim='#ffffff',rim2='#8ab8ff',key=1.15),post=lambda o,X,Y,t:o['add'].__iadd__(fx.parts(X,Y,t,22,3,(.1,-1),(.014,.03),k=.9,p=6)))
def _():
    k_='#26345a';w='#fff'; b=V([E((0,0,.2),(.5,.46,.46),k_),E((0,0,-.42),(.6,.52,.56),k_),Bx((0,-.52,.1),(.13,.16,.07),.02,'#ffab1a'),*[Bx((s*.24,-.3,-.92),(.17,.24,.07),.02,'#ffab1a') for s in(-1,1)]],paint=[*[E((s*.2,-.5,.16),(.21,.3,.25),w) for s in(-1,1)],E((0,-.55,-.45),(.4,.4,.45),w),*[ey(s*.21,-.5,.24,.055,.1,'#0c0a14',.3) for s in(-1,1)],Bx((0,-.5,.1),(.13,.3,.07),.0,'#ffab1a')]); f=[]
    for s in(-1,1): q=V([C((s*.62,0,-.15),(s*.74,0,-.62),.11,.08,k_)]); g=G([q],(s*.58,0,-.1)); A(lambda t,g=g,s=s:g.rotation_euler.__setitem__(1,-s*(.35+.3*sin(4*t)))); f.append(g)
    g=show([b,*f],z=-.95,yaw=.3,sq=.02); A(lambda t:g.rotation_euler.__setitem__(1,.13*sin(2*t)))
@item('avatar','fox',bg=('#ff8a3a','#6a1408','half','#ffe0b0'),light=dict(rim='#ffe0a8',rim2='#ff7ab0',key=1.2))
def _():
    c='#ff7a1a';w='#fff4e4'; b=V([Bx((0,0,.12),(.58,.42,.4),.12,c),*[C((s*.36,0,.4),(s*.48,0,.78),.22,.1,c) for s in(-1,1)],Bx((0,-.5,-.1),(.2,.24,.14),.05,c),Bx((0,.05,-.64),(.38,.34,.3),.08,c)],paint=[*[E((s*.42,-.35,-.12),(.26,.3,.2),w) for s in(-1,1)],Bx((0,-.6,-.18),(.24,.3,.07),.0,w),ey(0,-.75,.0,.09,.05,'#17121a',.12),*[ey(s*.3,-.5,.16,.06,.1,'#17121a',.3) for s in(-1,1)],*[ey(s*.3-.03,-.5,.21,.03,.04,'#fff',.3) for s in(-1,1)],*[E((s*.48,0,.8),(.16,.2,.13),'#3a1a14') for s in(-1,1)],E((0,-.4,-.66),(.2,.3,.3),w)])
    tl=V([Pt([(0,.4,-.8),(.6,.5,-.7),(.9,.4,-.3),(.75,.4,.1)],(.1,.2,.22,.08),c)],paint=[E((.78,.4,.05),(.3,.3,.2),w)]); t_=G([tl],(0,.4,-.8)); sway(t_,10,2); show([b,t_],z=-.95,yaw=.5,sq=.025)
@item('avatar','robot',bg=('#22d8d8','#083a5a','grid','#c8ffff'),light=dict(rim='#8affff',rim2='#ff9ac8',key=1.1),glow=.5)
def _():
    m='#b8c4d8';d='#6a7690'; b=V([Bx((0,0,.16),(.56,.44,.38),.04,m),Bx((0,-.42,.18),(.42,.06,.24),.0,'#141a2a'),*[Bx((s*.62,0,.16),(.08,.18,.18),.0,'#ff4a6a') for s in(-1,1)],Bx((0,0,-.36),(.2,.2,.1),.0,d),Bx((0,0,-.74),(.46,.34,.28),.04,m),Bx((0,0,.62),(.05,.05,.12),.0,d)],paint=[Bx((0,-.4,-.74),(.22,.2,.14),.0,'#ffcf3a')]); e=[box((s*.2,-.5,.22),(.075,.02,.09),mat('glow','#2afff0',em=6),bev=.005) for s in(-1,1)]; mt=[box((-.18+.09*i,-.5,.02),(.032,.02,.03),mat('glow','#2afff0',em=5,r=.5+.001*i),bev=.003) for i in range(5)]; tp=box((0,0,.8),(.09,.09,.09),mat('glow','#ff3a5a',em=5),bev=.01); ar=[]
    for s in(-1,1): q=V([C((s*.58,0,-.58),(s*.76,-.1,-.95),.09,.09,d)]); g=G([q],(s*.55,0,-.55)); A(lambda t,g=g,s=s:g.rotation_euler.__setitem__(1,-s*(.5+.5*sin(2*t+(.5 if s>0 else 0))))); ar.append(g)
    A(lambda t:(emset(tp.data.materials[0],1+8*(int(t*4)%2)),[setattr(q,'scale',(1,1,1-.9*pulse(t,.7,.05))) for q in e],[setattr(q,'scale',(1,1,.6+1.6*abs(sin(3*t+i*.23)))) for i,q in enumerate(mt)])); show([b,*e,*mt,tp,*ar],z=-1,yaw=.4,sq=.015)
@item('avatar','alien',bg=('#8a3af0','#120432','stars+grid','#c8ff8a'),light=dict(rim='#c8ff8a',rim2='#c08aff',key=1.1))
def _():
    c='#7aea4a'; b=V([E((0,0,.22),(.66,.5,.48),c),E((0,-.05,-.18),(.34,.34,.3),c),C((0,0,-.4),(0,0,-.95),.13,.26,c)],k=.12,paint=[*[E((s*.28,-.5,.14),(.2,.35,.24),'#0c0a18',rot=(0,s*-28,0)) for s in(-1,1)],*[ey(s*.22,-.6,.24,.045,.045,'#fff') for s in(-1,1)],ey(0,-.4,-.24,.09,.04,'#2f7a1a',.25)]); a=[]
    for s in(-1,1): q=G([V([C((s*.25,0,.6),(s*.36,0,.88),.05,.05,c)]),box((s*.38,0,.95),(.085,)*3,mat('glow','#ffe84a',em=3),bev=.01)],(s*.25,0,.6)); sway(q,12,2,s*.25); a.append(q)
    g=show([b,*a],z=-.95,yaw=.55,sq=.02); g.scale=(.9,)*3
@item('avatar','ninja',bg=('#e8283c','#2a0410','rays','#ffb0a0'),light=dict(rim='#ff9a8a',rim2='#8a9aff',key=1.35))
def _():
    k_='#2c2a3e';r='#ff2f48'; b=V([Bx((0,0,.12),(.52,.46,.46),.12,k_),Bx((0,.05,-.66),(.42,.32,.32),.08,k_),Bx((0,0,.36),(.56,.5,.075),.0,r)],paint=[Bx((0,-.5,.1),(.42,.14,.13),.0,'#f2c090'),*[ey(s*.22,-.5,.1,.08,.055,'#0c0a14',.25) for s in(-1,1)],*[ey(s*.18,-.5,.12,.03,.03,'#fff',.25) for s in(-1,1)],Bx((0,-.3,-.7),(.5,.4,.05),.0,r)]); bd=[]
    for i in(0,1): q=G([V([C((.52,.2,.36-.1*i),(.95,.3,.3-.22*i),.06,.075,r)])],(.52,.2,.36)); A(lambda t,q=q,i=i:(q.rotation_euler.__setitem__(1,.3*sin(2*t+i*.2)),)); bd.append(q)
    sw=G([box((-.55,.4,.1),(.05,.03,.75),mat('chrome','#d8e0f0'),(0,-35,0),.01),box((.02,.4,-.6+.1),(.17,.06,.04),mat('gold','#ffb52e'),(0,-35,0),.01)],(0,0,0)); st=G([plate(star2(4,.2,.07),.03,mat('chrome','#c8d4e8')),torus((0,0,0),.05,.012,'#222')],(0,0,0)); A(lambda t:(setattr(st,'location',(1.5-3.0*((t*1.5)%1),-.7,.55-.25*math.sin(pi*((t*1.5)%1)))),st.rotation_euler.__setitem__(1,tau*6*t))); show([b,*bd,sw],z=-.95,yaw=.3,sq=.02)
@item('avatar','skull',bg=('#3a2a5a','#07040f','smoke','#ff3a5a'),light=dict(rim='#ff7a8a',rim2='#8a9aff',key=1.15),glow=.55,post=lambda o,X,Y,t:vfire(o,X,Y,t))
def _():
    w='#f4ecda';d='#2a1220'; b=V([E((0,.04,.2),(.62,.56,.48),w),Bx((0,-.1,-.24),(.36,.36,.14),.0,w)],k=.06,sub=[Bx((s*.27,-.5,.1),(.16,.26,.16),.0,d) for s in(-1,1)],paint=[Bx((0,-.55,-.09),(.05,.4,.05),.0,d),*[Bx((s*.27,-.3,.1),(.165,.24,.165),.0,d) for s in(-1,1)],*[Bx((x,-.5,-.33),(.03,.4,.09),.0,d) for x in(-.308,-.132,.132,.308)]]); j=G([V([Bx((0,-.08,-.56),(.36,.34,.13),.0,w)],paint=[Bx((x,-.5,-.48),(.03,.2,.06),.0,d) for x in(-.308,-.132,.132,.308)])],(0,.24,-.42)); e=[box((s*.27,-.27,.1),(.07,.02,.07),mat('glow','#ff0a1a',em=1.6),bev=.01) for s in(-1,1)]; A(lambda t:(j.rotation_euler.__setitem__(0,.06+.3*max(0,sin(3*t))),emset(e[0].data.materials[0],1.5+1.0*sin(4*t)))); g=show([b,j,*e],z=-.6,yaw=.45,sq=.0); g.location[2]=-.7; A(lambda t:g.location.__setitem__(2,-.62+.04*sin(t)))
def vfire(o,X,Y,t):
    q=22; Xq,Yq=(np.floor(X*q)+.5)/q,(np.floor(Y*q)+.5)/q; f=fx.fire(Xq,Yq+1,t,3,3); d=(f*1.3+.78-(Yq+1)*.62)*smooth(1.15,.5,np.abs(Xq)); o['b']+=fx.ramp(np.clip(np.floor(d*6)/6,0,1.2),fx.FIRE)*.9
@item('avatar','astro',bg=('#2a4af0','#03041c','stars+nebula','#7a5aff'),light=dict(rim='#8ad8ff',rim2='#ffa8d8',key=1.1))
def _():
    w='#f0f3fb'; b=V([Bx((0,0,.2),(.54,.48,.44),.14,w),Bx((0,-.42,.2),(.38,.1,.26),.04,'#1a7de8'),Bx((0,.05,-.62),(.42,.34,.32),.06,w),Bx((0,.42,-.5),(.34,.14,.38),.0,'#9aa6c0'),*[Bx((s*.2,0,-1.02),(.14,.17,.12),.0,'#c8d0e4') for s in(-1,1)]],paint=[Bx((-.16,-.5,.32),(.1,.2,.045),.0,'#d8f4ff'),Bx((-.25,-.5,.23),(.03,.2,.045),.0,'#d8f4ff'),Bx((0,-.3,-.6),(.18,.2,.1),.0,'#5a6a8a'),Bx((-.09,-.3,-.6),(.045,.2,.045),.0,'#ff3a4a'),Bx((.09,-.3,-.6),(.045,.2,.045),.0,'#4aff8a'),Bx((0,0,-.36),(.6,.5,.045),.0,'#ff7a3a')]); ar=[]
    for s in(-1,1): q=G([V([C((s*.5,0,-.45),(s*.82,-.1,-.62+.45*(s>0)),.12,.11,w)],paint=[E((s*.85,-.1,-.62+.45*(s>0)),(.15,.2,.15),'#ff7a3a')])],(s*.46,0,-.45)); sway(q,16 if s>0 else 6,3 if s>0 else 1); ar.append(q)
    g=show([b,*ar],z=-.1,yaw=.4,sq=0,tilt=.05); A(lambda t:(g.location.__setitem__(2,-.06+.09*sin(t)),g.rotation_euler.__setitem__(1,.16*sin(t+.25)))); g.scale=(.92,)*3
@item('avatar','dino',bg=('#9ae04a','#1a5a2a','half','#f0ffb8'),light=dict(rim='#f0ffb0',rim2='#8affd8',key=1.15))
def _():
    c='#3ac86a';d='#1f8a4a';b_='#d8f58a'; hd=V([Bx((-.05,-.3,.3),(.34,.5,.24),.05,c),Bx((-.05,.12,.12),(.26,.24,.34),.05,c)],paint=[*[Bx((-.05+s*.3,-.3,.38),(.14,.14,.1),.0,'#fff') for s in(-1,1)],*[Bx((-.05+s*.3,-.36,.36),(.14,.07,.075),.0,'#0c0a14') for s in(-1,1)],Bx((-.05,-.8,.42),(.17,.06,.04),.0,d)]); jw=G([V([Bx((-.05,-.3,-.02),(.3,.46,.06),.0,c)]),*[box((-.05+s*.26,-.72+.14*i,.07),(.03,.03,.045),'#fff',bev=.005) for s in(-1,1) for i in range(4)]],(-.05,.1,-.02))
    A(lambda t:jw.rotation_euler.__setitem__(0,.42*max(0,sin(2*t-.1)))); hg=G([hd,jw],(0,.1,.0)); A(lambda t:hg.rotation_euler.__setitem__(0,-.18*max(0,sin(2*t-.1))))
    bd=V([E((-.05,.2,-.42),(.36,.42,.46),c),Pt([(0,.4,-.5),(0,.9,-.7),(0,1.3,-.5)],(.3,.2,.06),c),*[Bx((-.05+s*.26,.14,-.86),(.14,.24,.2),.03,c) for s in(-1,1)],*[C((-.05+s*.3,-.12,-.3),(-.05+s*.3,-.34,-.4),.07,.06,c) for s in(-1,1)],*[Bx((-.05,y,z),(.05,.08,.1),.0,'#ff9a2a') for y,z in((.36,.42),(.55,.12),(.68,-.16),(.9,-.42))]],paint=[E((-.05,-.2,-.5),(.24,.3,.4),b_)]); g=G([hg,bd],(0,0,-.9)); g.rotation_euler=(.06,0,-.75); g.location=(.12,0,-.9); A(lambda t:(g.rotation_euler.__setitem__(2,-.75+.16*sin(t)),g.location.__setitem__(2,-.92+.06*abs(sin(1*t)))))
@item('avatar','dragon',bg=('#ff7a1a','#3a0408','rays','#ffd86a'),light=dict(rim='#ffd08a',rim2='#ff5a5a',key=1.2),glow=.5,n=40,post=lambda o,X,Y,t:dfire(o,X,Y,t))
def _():
    c='#e8283c';d='#8a1028';y='#ffb84a'; hd=V([Bx((0,-.02,.2),(.48,.4,.36),.1,c),Bx((0,-.48,.06),(.34,.3,.2),.05,c),*[C((s*.34,.1,.5),(s*.5,.14,.86),.1,.04,'#ffe8b8') for s in(-1,1)],*[Bx((0,.05+.18*i,.62-.06*i),(.05,.07,.09),.0,y) for i in range(3)],*[Bx((s*.17,-.72,.25),(.09,.1,.07),.0,c) for s in(-1,1)]],paint=[*[ey(s*.27,-.4,.32,.1,.1,'#ffe84a',.12) for s in(-1,1)],*[ey(s*.24,-.4,.3,.045,.1,'#0c0a14',.12) for s in(-1,1)],*[ey(s*.17,-.8,.25,.03,.04,'#2a0410',.06) for s in(-1,1)],*[ey(s*.27,-.4,.45,.14,.05,d,.12) for s in(-1,1)]]); tt=[box((x,-.76,-.18),(.035,.03,.05),'#fff',bev=.005) for x in(-.26,-.09,.09,.26)]
    jw=G([V([Bx((0,-.42,-.28),(.3,.3,.07),.0,c)],paint=[Bx((0,-.4,-.2),(.2,.24,.03),.0,'#ff8a5a')])],(0,.0,-.2)); A(lambda t:jw.rotation_euler.__setitem__(0,.45*smooth(.3,.42,t)*(1-smooth(.75,.85,t)))); wg=[]
    for s in(-1,1): q=G([V([S(lambda P,s=s:np.maximum(np.maximum(np.abs(P[...,1]-.4)-.05,-(s*P[...,0]-.35)),np.maximum(P[...,2]-.45+.35*np.abs(s*P[...,0]-.8),-(P[...,2]+.35-.28*np.abs(np.sin(s*P[...,0]*8))+.0))),d,(-1.25,.3,-.45) if s<0 else (.3,.3,-.45),(-.3,.5,.5) if s<0 else (1.25,.5,.5))],paint=[Bx((s*.75,.4,.3),(.6,.3,.06),.0,c)])],(s*.35,.4,0)); A(lambda t,q=q,s=s:q.rotation_euler.__setitem__(2,s*(.15+.4*sin(3*t)))); wg.append(q)
    bd=V([Bx((0,.2,-.7),(.42,.34,.36),.1,c)],paint=[Bx((0,-.1,-.7),(.25,.2,.4),.0,y)]); hg=G([hd,jw,*tt],(0,.1,-.2)); A(lambda t:hg.rotation_euler.__setitem__(0,.12-.2*(smooth(.1,.28,t)-smooth(.28,.42,t)))); g=G([hg,*wg,bd],(0,0,-1)); g.scale=(.92,)*3; bob(g,.04,3); lm=lamp((0,-1.3,-.35),.1,.2,'#ff8a2a'); A(lambda t:setattr(lm.data,'energy',60*smooth(.34,.42,t)*(1-smooth(.7,.8,t))+.01))
def dfire(o,X,Y,t):
    a=smooth(.34,.44,t)*(1-smooth(.68,.82,t))
    if a<=0: return
    q=22; X_,Y_=(np.floor(X*q)+.5)/q,(np.floor(Y*q)+.5)/q; v=(-.2-Y_)/.9; w=.16+.55*np.clip(v,0,1); f=fx.fbm(X_*3+20,Y_*3+t*9+20,t*3,(64,64,3),3,2); d=np.exp(-(X_/w)**2*1.6)*smooth(-.06,.04,v)*(1.15-.55*v+f*.9)*a; o['add']+=fx.ramp(np.floor(np.clip(d,0,1.2)*6)/6,fx.FIRE); o['a']*=(1-.75*smooth(.3,.7,d)[...,None]); o['c']*=(1-.75*smooth(.3,.7,d)[...,None])
@item('avatar','king',bg=('#8a2af0','#1c0440','rays+stars','#ffd84a'),light=dict(rim='#ffe08a',rim2='#c08aff',key=1.2),glow=.45,post=lambda o,X,Y,t:fx.add_glints(o['add'],X,Y,t,[(-.36,.78,.3,.1),(.3,.62,.22,.5),(0,.86,.26,.75)],'#fff4c0',1.3))
def _():
    s_='#f2be90';h='#8a4a1e'; b=V([Bx((0,0,.02),(.46,.42,.4),.08,s_),Bx((0,-.02,-.3),(.5,.46,.22),.06,h),Bx((0,.12,.06),(.52,.42,.36),.04,h),Bx((0,.05,-.78),(.6,.4,.26),.06,'#c81e3a'),Bx((0,.02,-.56),(.56,.44,.09),.0,'#fff6e8')],paint=[Bx((0,-.4,.12),(.34,.12,.16),.0,s_),*[ey(s*.2,-.4,.12,.05,.08,'#1c1420',.15) for s in(-1,1)],*[ey(s*.2,-.4,.26,.1,.035,h,.15) for s in(-1,1)],ey(0,-.5,-.26,.12,.04,'#e86a6a',.15),*[ey(x,-.5,-.56,.04,.04,'#1c1420',.15) for x in(-.4,-.12,.14,.4)]],sub=[]); ns=V([Bx((0,-.5,-.02),(.08,.09,.09),.0,'#e8a878')])
    cr=V([S(lambda P:np.maximum(np.maximum(np.abs(np.maximum(np.abs(P[...,0]),np.abs(P[...,1]))-.46)-.05,-(P[...,2]-.42)),P[...,2]-.62-.2*(np.cos(np.arctan2(P[...,1],P[...,0])*8)>.2)),'#ffc22e',(-.56,-.56,.4),(.56,.56,.86))],m=('gold',dict(r=.18)),jit=.03); gm=[box((x,-.53,.54),(.055,.03,.055),mat('gloss',c,em=1.2),(0,45,0),.01) for x,c in((-.3,'#2affd8'),(0,'#ff2a5a'),(.3,'#4a8aff'))]; show([b,ns,cr,*gm],z=-1,yaw=.45,sq=.018)
