from run import *
def all_objs(ey): return [q for e in ey for q in e.objs]
def ear(s, a, b, r1, r2, col, inner, L=.07, n=8000, tipc=None, deg=11, at=.35, sub=(.11, .17, .24)):
    a = (a[0] * s, *a[1:]); b = (b[0] * s, *b[1:]); mid = [(p + q) / 2 for p, q in zip(a, b)]
    e = blob([C(a, b, r1, r2, col)], k=.1, sub=[E((mid[0], mid[1] - r1 * 1.05, mid[2]), sub, inner, rot=(0, math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])), 0))], paint=[E(b, (.15, .2, .13), tipc)] if tipc else [])
    if L: fur(e, n, L, (0, .1, .6), w=.0035)
    g = G([e], a); twitch(g, s * deg, at + .07 * (s < 0)); return g
def chest(col, L=.14, z=-1.02, r=(.62, .42, .45), n=16000, paint=()):
    c = blob([E((0, .2, z), r, col)], paint=paint); fur(c, n, L, (0, .2, -.8)); return c
def nose(p, r=(.09, .065, .06), col='#15100f'): return blob([E(p, r, col), E((p[0], p[1] + .02, p[2] - r[2] * .8), (r[0] * .45, r[1] * .9, r[2] * .8), col)], ('gloss', {}), k=.05, res=.012)
def wmouth(y, z, w=.2, d=.07, r=.013, col='#24120e', lift=.05): return tube(spl([(-w, y + .16, z + lift), (-w * .5, y + .03, z - d * .3), (0, y - .02, z + .03), (w * .5, y + .03, z - d * .3), (w, y + .16, z + lift)], 24), r, col)
def whisk(y, z, x=.28, L=.55, col='#ffffff', r=.006):
    o = []
    for s in (-1, 1):
        for i in range(3): o.append(tube([(s * x, y, z - .05 * i), (s * (x + L * .5), y - .05, z + .06 - .08 * i), (s * (x + L), y + .1, z + .02 - .14 * i)], [r, r * .8, r * .2], col))
    return o

@item('avatar', 's-fox', bg=('#ffc46b', '#b8320a', 'rad+bokeh', '#ffe9b0'), light=dict(rim='#ffd9a0', rim2='#ff5a9a', key=1.15))
def _():
    w='#fff6ea'; o='#ff7414'; ex=[(-.25,-.5,.07),(.25,-.5,.07)]
    h=blob([E((0,.02,.1),(.55,.5,.45),o),C((0,-.35,-.1),(0,-.8,-.22),.21,.085,o),C((-.4,-.1,-.05),(-.14,-.3,-.4),.22,.12,w),C((.4,-.1,-.05),(.14,-.3,-.4),.22,.12,w)],k=.2,paint=[E((0,-.6,-.42),(.17,.45,.17),w),*[E((s*.25,-.62,.23),(.08,.2,.04),w,rot=(0,s*-20,0)) for s in(-1,1)]],edge=.03)
    fur(h,42000,.13,(0,.5,-.35),lenf=clear([*ex,(0,-.86,-.17,.1)],.14,lambda p:np.where(p[:,1]<-.45,.32,1)*np.clip(.5+1.1*np.abs(p[:,0]),.5,1.35)))
    ey=eyes(.25,-.5,.07,.145,iris='#ffb01e',lid=.36,lidc='#e85f0a',tilt=-15,low=.3,ps=.42,look=(0,-2)); m=tube(spl([(-.12,-.66,-.32),(-.05,-.8,-.335),(0,-.85,-.29),(.07,-.78,-.34),(.26,-.5,-.22)],24),.013,'#24120e')
    g=G([h,nose((0,-.89,-.17),(.085,.07,.06)),m,ear(-1,(.36,.02,.36),(.5,.02,.86),.2,.045,o,'#46201a',tipc='#24120e'),ear(1,(.36,.02,.36),(.5,.02,.86),.2,.045,o,'#46201a',tipc='#24120e')]+all_objs(ey),(0,0,-.5)); chest(w)
    sway(g,4); A(lambda t:g.rotation_euler.__setitem__(2,math.radians(-12+9*sin(t))))
@item('avatar','s-panda',bg=('#8fe0a8','#0d5a3c','half','#e8ffe0'),light=dict(rim='#d8ffe8',rim2='#ffe08a',key=1.2))
def _():
    w='#fffaf0';k_='#1b1a1f';ex=[(-.24,-.52,.05),(.24,-.52,.05)]
    h=blob([E((0,0,.02),(.64,.56,.54),w),E((0,-.42,-.16),(.28,.26,.2),w),E((-.4,-.12,-.16),(.28,.3,.26),w),E((.4,-.12,-.16),(.28,.3,.26),w)],k=.2,paint=[E((s*.28,-.5,.02),(.15,.3,.19),k_,rot=(0,s*32,0)) for s in(-1,1)],edge=.02)
    fur(h,42000,.1,(0,.4,-.4),lenf=clear([*ex,(0,-.68,-.09,.09)],.13,lambda p:np.where(p[:,1]<-.42,.4,1)))
    ears=[]
    for s in(-1,1):
        e=blob([E((s*.47,.05,.5),(.19,.12,.19),k_)],sub=[E((s*.47,-.1,.5),(.11,.09,.11),'#0e0d10')]); fur(e,7000,.07,(0,0,.2)); g=G([e],(s*.42,0,.4)); twitch(g,s*12,.3); ears.append(g)
    ey=eyes(.24,-.52,.05,.115,iris='#6b4020',lid=.4,lidc='#1b1a1f',tilt=8,look=(0,-6),ps=.5)
    leaf=[(0,0),(.06,.1),(.045,.26),(0,.38),(-.045,.24),(-.05,.1)]
    b=G([tube([(-.75,-.75,-.8),(0,-.8,-.4),(.75,-.72,-.1)],.05,mat('vinyl','#5fae3c',r=.4)),*[torus((x,-.78+abs(x)*.06,-.42+x*.48),.05,.013,'#3f7f28',rot=(0,63,0)) for x in(-.45,.12,.5)],*[plate(leaf,.008,'#6fd048',(x,-.8,z),(90+a,b_,0)) for x,z,a,b_ in((.42,-.2,20,40),(.55,-.14,-10,-20),(-.5,-.6,10,-60),(.62,-.1,30,80))]],(0,-.7,-.4))
    A(lambda t:b.rotation_euler.__setitem__(1,math.radians(4*sin(2*t))))
    g=G([h,nose((0,-.69,-.08),(.095,.06,.055)),blob([E((0,-.56,-.3),(.12,.12,.05),'#5a1820')],res=.02),*ears]+all_objs(ey),(0,0,-.5)); chest(k_); sway(g,3); A(lambda t:g.scale.__setitem__(2,1+.02*sin(4*t)))
@item('avatar','s-cat',bg=('#ffd45e','#d9531e','rays','#fff3c4'),light=dict(rim='#fff0b0',rim2='#7ad0ff',key=1.25))
def _():
    c='#9aa3b8'; d='#4b5268'; w='#eef1f7'; ex=[(-.26,-.5,.04),(.26,-.5,.04)]
    st=[E((s*x,-.4,z),(.028,.4,l),d,rot=(0,s*r,0)) for s in(-1,1) for x,z,l,r in((.0,.42,.17,0),(.13,.44,.15,8),(.26,.42,.12,16))]+[E((s*.58,-.1,z),(.16,.4,.028),d,rot=(0,s*r,0)) for s in(-1,1) for z,r in((.02,-14),(-.14,0))]
    h=blob([E((0,.02,.02),(.63,.53,.52),c),E((-.13,-.48,-.2),(.17,.17,.13),w),E((.13,-.48,-.2),(.17,.17,.13),w),E((-.36,-.15,-.18),(.3,.3,.25),c),E((.36,-.15,-.18),(.3,.3,.25),c),E((0,-.42,-.34),(.15,.17,.1),w)],k=.12,paint=st,edge=.02)
    fur(h,44000,.095,(0,.45,-.3),lenf=clear([*ex,(0,-.62,-.1,.07)],.16,lambda p:np.where(p[:,1]<-.45,.38,1)))
    ey=eyes(.26,-.5,.04,.17,iris='#8fe03a',pupil='slit',lid=.46,lidc='#8b94aa',tilt=-9,low=.25,look=(0,-3)); 
    g=G([h,nose((0,-.65,-.11),(.055,.05,.04),'#e87a90'),wmouth(-.62,-.24,.14,.07,.012,'#30323f',-.03),*whisk(-.55,-.17),*[ear(s,(.36,.02,.34),(.52,.02,.78),.2,.05,c,'#e8a0a8') for s in(-1,1)]]+all_objs(ey),(0,0,-.5)); chest(c,paint=[E((0,-.3,-1),(.25,.4,.5),w)])
    A(lambda t:(g.rotation_euler.__setitem__(1,math.radians(-5+3*sin(t))),[e.gaze(26*(pulse(t,.25,.16)),0) for e in ey]))
@item('avatar','s-penguin',bg=('#c5ecff','#1c6fb8','rad','#ffffff'),light=dict(rim='#ffffff',rim2='#8fd0ff',key=1.15),post=lambda o,X,Y,t:o['add'].__iadd__(fx.parts(X,Y,t,26,3,(.1,-1),(.012,.03),k=.9)))
def _():
    k_='#1a2436';w='#fbfcff';ex=[(-.21,-.47,.22),(.21,-.47,.22)]
    h=blob([E((0,.03,.2),(.56,.5,.5),k_),E((0,.05,-.5),(.68,.55,.62),k_)],k=.25,paint=[E((s*.21,-.5,.14),(.24,.3,.27),w) for s in(-1,1)]+[E((0,-.6,-.55),(.45,.5,.55),w)],edge=.02)
    fur(h,46000,.045,(0,.3,-.9),lenf=clear(ex,.1),w=.0045,cvar=.09)
    bk=blob([E((0,-.62,.07),(.13,.2,.065),'#ffab1a'),E((0,-.56,.0),(.1,.15,.045),'#e07a08')],('gloss',dict(coat=.6,r=.3)),k=.03,res=.015); ey=beads(.21,-.5,.22,.085)
    sc=G([torus((0,-.02,-.2),.5,.12,mat('cloth','#e8283c',bump=.9,bscale=30),(8,0,0),sc=(1,.95,1.05)),*[box((.24+.17*i,-.62+.03*i,-.5-.02*i),(.075,.035,.25),mat('cloth',['#e8283c','#c01c30'][i],bump=.9,bscale=30),(8,-8-22*i,0),.03) for i in(0,1)]],(0,0,-.2))
    br=[brow(s*.21,-.6,.42,.09,s*-14,.022,'#0b0f18') for s in(-1,1)]
    f=[]
    for s in(-1,1): q=blob([C((s*.62,.05,-.3),(s*.86,-.05,-.82),.13,.07,k_)]); fur(q,7000,.045,(0,.2,-.9)); q=G([q],(s*.6,0,-.25)); f.append(q)
    A(lambda t:[q.rotation_euler.__setitem__(1,math.radians(-s*(14+14*sin(2*t)))) for q,s in zip(f,(-1,1))])
    g=G([h,bk,sc,*ey,*br,*f],(0,0,-1)); sway(g,5)
@item('avatar','s-axolotl',bg=('#35c9d6','#0a3a6b','waves','#baffff'),light=dict(rim='#a8fff6',rim2='#ff9ad0'),post=lambda o,X,Y,t:o['add'].__iadd__(bubbles(X,Y,t,9)))
def _():
    p='#ff9ebb';d='#e8467c'
    h=blob([E((0,0,-.08),(.68,.5,.44),p),E((0,-.25,-.2),(.56,.32,.26),'#ffb9cd'),E((0,.2,-.75),(.42,.4,.5),p)],('skin',dict(sss=.5,coat=.5,r=.3)),k=.2,paint=[E((x,-.45,z),(.035,.3,.03),'#f47a9e') for x,z in((-.42,.12),(-.34,.2),(.4,.15),(.3,.23),(.48,.04))]); gl=[]
    for s in(-1,1):
        for i,(a,l) in enumerate(((62,.62),(88,.66),(116,.56))):
            q=[];b=np.array((s*.58,.08,.12-.16*i)); dv=np.array((s*math.sin(math.radians(a)),.1,math.cos(math.radians(a)))); up=np.array((-dv[2]*s,0,dv[0]*s))
            P=[b+dv*l*u+up*.1*u*u for u in np.linspace(0,1,7)]; q.append(tube(P,[.05,.048,.043,.036,.028,.02,.01],mat('skin',d)))
            for u in np.linspace(.2,.95,9):
                for v in(-1,1): c=b+dv*l*u+up*.1*u*u; e=c+(up*v*.9+dv*.55)*.15*(1.1-u*.6); q.append(tube([c,(c+e)/2+dv*.02,e],[.016,.013,.004],mat('skin','#ff3f7d',em=.25)))
            g=G(q,b); A(lambda t,g=g,s=s,i=i:g.rotation_euler.__setitem__(1,math.radians(s*9*sin(t+i*.17)))); gl.append(g)
    m=tube(spl([(-.34,-.52,-.08),(-.17,-.62,-.2),(0,-.645,-.23),(.17,-.62,-.2),(.34,-.52,-.08)],20),.017,'#7a1238')
    g=G([h,m,*beads(.38,-.5,.07,.095,(1,.7,1)),*gl],(0,0,-.6)); bob(g,.03); sway(g,3)
def bubbles(X,Y,t,n=9,seed=4,k=.5):
    r=np.random.default_rng(seed); o=np.zeros((*X.shape,3))
    for i in range(n):
        s=r.uniform(.03,.085); x=r.uniform(-.95,.95)+.03*sin(2*t+r.random()); y=-1.15+2.3*((r.random()+t)%1); d=np.hypot(X-x,Y-y)/s; m=(1-smooth(.92,1,d)); o+=(m*(.08+.9*smooth(.6,1,d)*.8)+np.exp(-(((X-x+s*.35)**2+(Y-y-s*.4)**2)/(s*.2)**2))*1.2)[...,None]*k*fx.H('#d8ffff')
    return o
@item('avatar','s-owl',bg=('#3d4fb8','#0a0c2a','stars','#fff3b0'),light=dict(rim='#9ab8ff',rim2='#ffcf7a',key=1.2),post=lambda o,X,Y,t:o['b'].__iadd__((( np.hypot(X-.55,Y-.55)<.3)*1.0+np.exp(-(np.hypot(X-.55,Y-.55)/.55)**2)*.5)[...,None]*fx.H('#fff0b8')*.9*(o['a']<.99)))
def _():
    b='#8a5426';l='#e8c08a';d='#4a2a14';ex=[(-.23,-.5,.13),(.23,-.5,.13)]
    h=blob([E((0,.03,.08),(.6,.5,.5),b),E((0,.1,-.7),(.66,.5,.6),b),*[E((s*.23,-.36,.1),(.27,.14,.28),l) for s in(-1,1)]],k=.14,paint=[E((s*.23,-.5,.12),(.2,.2,.21),'#fbe8c4') for s in(-1,1)]+[E((x,-.45,z),(.07,.4,.035),d) for z,xs in((-.5,(-.2,0,.2)),(-.66,(-.3,-.1,.1,.3)),(-.82,(-.2,0,.2))) for x in xs]+[E((0,-.4,.44),(.05,.4,.16),d)],edge=.02)
    def cf(p): v=np.zeros_like(p); 
    fur(h,30000,.12,(0,.3,-1.0),lenf=clear(ex,.15,lambda p:np.where((p[:,1]<-.3)&(p[:,2]>-.2),.55,1)),w=.0095,jit=.2,cvar=.2)
    tf=[ear(s,(.34,-.05,.45),(.6,-.02,.86),.11,.02,d,d,.12,3500,deg=9,sub=(.01,.01,.01)) for s in(-1,1)]
    bk=blob([C((0,-.56,.05),(0,-.68,-.1),.06,.02,'#ffb52e')],('gloss',{}),res=.012)
    ey=eyes(.23,-.5,.13,.18,iris='#ffb400',lid=.24,lidc='#6b3f1c',tilt=-12,ps=.55,ir=.75)
    g=G([h,bk,*tf]+all_objs(ey),(0,.1,-.2)); A(lambda t:(g.rotation_euler.__setitem__(1,math.radians(16*(smooth(.15,.28,t)-smooth(.75,.88,t)))),)); 
@item('avatar','m-hamster',bg=('#ffe0a8','#e0762c','rad+rays','#fff6dc'),light=dict(rim='#fff0c8',rim2='#ffb0a0',key=1.2))
def _():
    o='#f0a24a';w='#fff7ea';ex=[(-.22,-.5,.12),(.22,-.5,.12)]
    h=blob([E((0,0,.05),(.56,.5,.48),o),E((-.36,-.24,-.15),(.33,.32,.28),w),E((.36,-.24,-.15),(.33,.32,.28),w),E((0,-.5,-.08),(.15,.14,.11),w),E((0,.15,-.8),(.7,.5,.55),o)],k=.14,paint=[E((0,-.4,-.75),(.36,.4,.5),w)],edge=.03)
    fur(h,46000,.09,(0,.4,-.4),lenf=clear([*ex,(0,-.64,-.04,.05)],.11,lambda p:np.where((p[:,1]<-.46)&(p[:,2]>-.3),.4,1)))
    ch=[G([h],(0,0,-.2))]; ey=beads(.22,-.5,.12,.1,(1,.7,1.05)); ears=[]
    for s in(-1,1): e=blob([E((s*.4,.05,.48),(.16,.07,.16),o)],sub=[E((s*.4,-.03,.48),(.1,.06,.1),'#f7a8a0')]); fur(e,4000,.04,(0,0,.3)); g=G([e],(s*.36,0,.4)); twitch(g,s*16,.3+.1*s); ears.append(g)
    cap_=lathe(spl([(0,.0),(.1,.0),(.15,.07),(.14,.13)],10)+[(.0,.14)],mat('matte','#6b3f1c',bump=.5),(0,0,0)); nut=blob([E((0,0,-.12),(.13,.13,.17),'#c98a3a'),E((0,0,-.28),(.03,.03,.04),'#7a4a18')],('gloss',dict(r=.3)),k=.05,res=.015); ac=G([cap_,nut],(0,0,0)); ac.location=(0,-.78,-.42); ac.rotation_euler=(.25,0,0)
    pw=[]
    for s in(-1,1): q=blob([C((s*.38,-.45,-.62),(s*.15,-.74,-.5),.1,.07,'#f7b9a0'),*[C((s*.15,-.74,-.5+.05*i),(s*.07,-.84,-.49+.06*i),.032,.022,'#f7b9a0') for i in(-1,0,1)]],('skin',{}),k=.05,res=.018); pw.append(q)
    teeth=[box((x,-.655,-.17),(.024,.012,.045),'#fffdf0',bev=.01) for x in(-.027,.027)]
    g=G([h,nose((0,-.65,-.035),(.05,.04,.035),'#e8607a'),*whisk(-.6,-.08,.12,.4),*ey,*ears,*teeth],(0,0,-.2)); A(lambda t:(g.location.__setitem__(2,-.2+.022*sin(6*t)),ac.rotation_euler.__setitem__(1,.12*sin(3*t)),[q.location.__setitem__(2,.018*sin(6*t+.2)) for q in pw],ac.location.__setitem__(2,-.42+.02*sin(6*t+.2))))
@item('avatar','m-sloth',bg=('#b8e86a','#1f6b2c','bokeh','#f4ffc8'),light=dict(rim='#f0ffb0',rim2='#ffd080',key=1.2),n=40,ms=90)
def _():
    b='#8a6a48';f='#e8d2ae';d='#3a2618';ex=[(-.21,-.44,.0),(.21,-.44,.0)]
    br=tube([(-1.3,-.1,.7),(-.4,-.15,.8),(.4,-.12,.76),(1.3,-.05,.84)],.1,mat('matte','#6b4526',bump=1,bscale=7)); lv=[plate(circ2(.09)[:32]+[(-.2,0)],.008,'#58c23a',(x,-.2,z),(80,a,0)) for x,z,a in((-.85,.88,20),(.75,.95,-160),(.95,.7,-200),(-.55,.68,60))]
    h=blob([E((0,0,-.05),(.56,.48,.46),b),E((0,-.24,-.06),(.4,.24,.32),f),E((0,.15,-.8),(.6,.45,.55),b)],k=.12,paint=[E((0,-.42,-.06),(.38,.3,.31),f)]+[E((s*.25,-.42,-.02),(.16,.3,.075),d,rot=(0,s*22,0)) for s in(-1,1)],edge=.02)
    fur(h,40000,.15,(0,.4,-1),lenf=clear([*ex,(0,-.52,-.13,.08)],.09,lambda p:np.where((p[:,1]<-.33)&(p[:,2]>-.42)&(abs(p[:,0])<.4),.3,1)),curl=.008)
    ar=[]
    for s in(-1,1):
        q=blob([Pt([(s*.5,.05,-.5),(s*.78,-.05,-.05),(s*.62,-.12,.72)],(.15,.13,.12),b)]); fur(q,12000,.12,(0,.2,-1),curl=.006); ar+=[q,*[tube([(s*.62+.07*i,-.12,.76),(s*.62+.07*i,-.27,.9),(s*.62+.07*i,-.3,.7)],[.035,.028,.008],mat('gloss','#e8dcc0')) for i in(-1,0,1)]]
    ey=eyes(.21,-.44,.0,.085,iris='#4a2c12',lid=.5,lidc='#5a4028',tilt=8,ps=.5,blink=.55); m=tube(spl([(-.22,-.45,-.17),(-.1,-.5,-.235),(0,-.51,-.25),(.1,-.5,-.235),(.22,-.45,-.17)],20),.012,'#2a1810')
    g=G([h,nose((0,-.53,-.12),(.075,.05,.05),'#2a1a14'),m]+all_objs(ey),(0,0,.1)); A(lambda t:g.rotation_euler.__setitem__(1,math.radians(9*sin(t))))
@item('avatar','m-catyarn',bg=('#c9a8ff','#4a1f9a','half','#ffe0ff'),light=dict(rim='#ffd0ff',rim2='#8fd8ff',key=1.2))
def _():
    o='#ff9a2e';d='#c85a10';w='#fff4e4';ex=[(-.25,-.45,.18),(.25,-.45,.18)]
    h=blob([E((0,.02,.16),(.57,.48,.46),o),E((-.11,-.43,.0),(.15,.15,.11),w),E((.11,-.43,.0),(.15,.15,.11),w),E((0,.2,-.7),(.6,.45,.6),o)],k=.13,paint=[E((s*x,-.3,z),(.026,.4,l),d,rot=(0,s*r,0)) for s in(-1,1) for x,z,l,r in((.0,.53,.16,0),(.12,.54,.14,8))]+[E((s*.52,-.1,z),(.14,.4,.028),d) for s in(-1,1) for z in(.1,.23)]+[E((0,-.4,-.7),(.25,.4,.4),w)],edge=.02)
    fur(h,46000,.085,(0,.45,-.4),lenf=clear([*ex,(0,-.57,.08,.06)],.15,lambda p:np.where((p[:,1]<-.4)&(p[:,2]>-.2),.4,1)))
    ey=eyes(.25,-.45,.18,.165,iris='#2fc8a8',pupil='slit',lid=.12,lidc='#e07a1c',look=(0,-14),blink=.85)
    yb=G([ball((0,0,0),.3,mat('cloth','#ff3d7f')),*[torus((0,0,0),.297,.02,mat('cloth',['#ff3d7f','#ff6a9f'][i%2]),(37*i,71*i,13*i),a=64,b=8) for i in range(22)]],(0,0,0)); yb.location=(0,-.72,-.62)
    tl=tube(spl([(.2,-.8,-.85),(.55,-.85,-.95),(.75,-.7,-.7),(1.1,-.6,-.8)],20),.02,mat('cloth','#ff3d7f'))
    pw=[]
    for s in(-1,1): q=blob([C((s*.55,-.3,-.75),(s*.3,-.75,-.42),.13,.12,o),E((s*.29,-.8,-.4),(.12,.09,.09),w)],k=.06); fur(q,9000,.05,(0,.4,-.2)); q=G([q],(s*.55,-.3,-.75)); pw.append(q)
    g=G([h,nose((0,-.59,.075),(.05,.045,.035),'#e8607a'),*whisk(-.52,.02,.2,.5),*[ear(s,(.33,.02,.44),(.47,.02,.86),.18,.045,o,'#f7b0a0') for s in(-1,1)]]+all_objs(ey),(0,0,-.4)); sway(g,4,2)
    A(lambda t:(yb.rotation_euler.__setitem__(1,.7*sin(t)),yb.location.__setitem__(0,.12*sin(t)),[q.location.__setitem__(2,-.75+.09*max(0,sin(2*t+(.5 if s>0 else 0)))) for q,s in zip(pw,(-1,1))],[e.gaze(14*sin(t),0) for e in ey]))
