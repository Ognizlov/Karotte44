from run import *
import fx
def wall(kind='brick'):
    world('#3a3a6a','#141428','#08080f',.12); m=bpy.data.materials.new('w'); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(pi/2,0,0); br=n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=2.6; br.inputs['Color1'].default_value=hexc('#4a3550'); br.inputs['Color2'].default_value=hexc('#3a2a48'); br.inputs['Mortar'].default_value=hexc('#1a1424'); br.inputs['Mortar Size'].default_value=.025
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=14; mx=n.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=.35; iv=n.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.9; bu.inputs['Distance'].default_value=.06
    L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],br.inputs[0]); L.new(tc.outputs['Object'],nz.inputs[0]); L.new(br.outputs['Color'],b.inputs['Base Color']); L.new(br.outputs['Fac'],iv.inputs[1]); L.new(nz.outputs[0],mx.inputs[0]); L.new(iv.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.42
    addo('wall',pymesh([(-2,0,-2),(2,0,-2),(2,0,2),(-2,0,2)],[(0,1,2,3)]),m,(0,.2,0))
class N_:   # Neonröhren je Farbe mit eigenem Flackern
    def __init__(s): s.m={}; wall()
    def __call__(s,p,c,r=.03,cyc=False,k=11,key='',smooth_=True):
        q=s.m.setdefault((c,key),mat('glow',c,em=k,r=.5+len(s.m)*.001)); q['k']=k; o=tube([(x,y_,z) for x,y_,z in [(v[0],0,v[1]) if len(v)==2 else v for v in p]],r,q,cyc=cyc,smooth_=smooth_)
        for v in ([] if cyc else (p[0],p[-1])): x,z=v[0],v[-1]; tube([(x,0,z),(x,.2,z)],r*1.15,mat('vinyl','#1a1822'))
        return o
    def flick(s,at,c=None,key=None,deep=.92): A(lambda t:[emset(m,m['k']*(1-deep*max(pulse(t,a,w) for a,w in at))) for (cc,kk),m in s.m.items() if (c is None or cc==c) and (key is None or kk==key)])
    def phase(s,f): A(lambda t:[emset(m,m['k']*f(t,kk)) for (cc,kk),m in s.m.items()])
def poly(p,n=12):
    o=[]
    for a,b in zip(p,p[1:]+p[:1]): o+=[(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u) for u in np.linspace(.0,1,n,endpoint=False)]
    return o
K=dict(bg=('#000','#000'),light=None,glow=.42,samples=56)
@item('avatar','n-smile',**K)
def _():
    n=N_(); n(circ2(.68),'#ffd21e',.034,True); n([(-.42,-.02),(-.4,-.2),(-.25,-.4),(0,-.48),(.25,-.4),(.4,-.2),(.42,-.02)],'#ff3da8',.03); 
    for s in(-1,1): [n([(s*.24-.09,.3-.09*d),(s*.24+.09,.3-.09*-d)][::1] if d>0 else [(s*.24-.09,.3+.0-.09*-1*1),(s*.24+.09,.3-.09)],'#25f4ee',.028,smooth_=False) for d in(1,)]; n([(s*.24-.09,.21),(s*.24+.09,.39)],'#25f4ee',.028,smooth_=False,key='b')
    n([(.05,-.47),(.06,-.62),(.17,-.68),(.27,-.6),(.27,-.4)],'#ff3da8',.028); n.flick([(.3,.03),(.37,.02)],'#ff3da8'); n.flick([(.7,.05)],'#25f4ee')
@item('avatar','n-heart',**K)
def _():
    n=N_(); 
    for i,(s,c) in enumerate(((.82,'#ff2358'),(.58,'#ff5ac0'),(.34,'#ffa0e8'))): n([(x*1.0,z+.05) for x,z in heart2(s)],c,.032-.004*i,True,key=i)
    n([(-.95,-.42),(-.62,-.24)],'#25f4ee',.026); n([(.55,.4),(.95,.62)],'#25f4ee',.026); n([(.95,.62),(.82,.64)],'#25f4ee',.022); n([(.95,.62),(.9,.5)],'#25f4ee',.022); n.phase(lambda t,k:1 if k=='' else .25+1.0*max(0,sin(2*t+k*.18)))
@item('avatar','n-bolt',**K)
def _():
    n=N_(); z=[(.14,.8),(-.38,-.06),(-.04,-.06),(-.16,-.8),(.4,.14),(.05,.14)]; n(poly(z),'#ffe03a',.036,True,k=13,smooth_=False); n(poly([(x*1.0*1.5+.0,y*1.22) for x,y in z]),'#3a6aff',.022,True,k=9,key='o',smooth_=False)
    for a in range(0,360,45): 
        if a in(0,180): continue
        x,y=math.sin(math.radians(a)),math.cos(math.radians(a)); n([(x*.72,y*.72),(x*.9,y*.9)],'#ff3da8',.022,key='r')
    n.flick([(.2,.02),(.25,.025),(.6,.03)],'#ffe03a'); A(lambda t:[emset(m,m['k']*(.15+1.1*(int(t*8)%2))) for (c,k),m in n.m.items() if k=='r'])
@item('avatar','n-cat',**K)
def _():
    n=N_(); n(spl([(-.6,-.05),(-.64,.66),(-.3,.42),(0,.46),(.3,.42),(.64,.66),(.6,-.05),(.36,-.52),(0,-.62),(-.36,-.52)],70,True),'#19e8ff',.034,True); n([(-.36,.5),(-.53,.53),(-.5,.3)],'#ff3df0',.018,key='e'); n([(.36,.5),(.53,.53),(.5,.3)],'#ff3df0',.018,key='e')
    for s in(-1,1): n([(s*.36,.1),(s*.24,.2),(s*.12,.08)],'#c8ff3a',.03); [n([(s*.36,-.2-.12*i),(s*.86,-.12-.2*i)],'#ff3df0',.02) for i in(0,1)]
    n([(-.16,-.28),(-.08,-.38),(0,-.26),(.08,-.38),(.16,-.28)],'#ff3df0',.024); n([(-.05,-.16),(.05,-.16),(0,-.22)],'#ffb03a',.02,True); n.flick([(.3,.025),(.36,.02),(.72,.04)],'#ff3df0'); n.flick([(.55,.03)],'#c8ff3a')
@item('avatar','n-alien',**K)
def _():
    n=N_(); n(spl([(0,.76),(-.42,.62),(-.58,.2),(-.4,-.3),(-.12,-.68),(0,-.72),(.12,-.68),(.4,-.3),(.58,.2),(.42,.62)],60,True),'#5aff3a',.034,True)
    for s in(-1,1): n(spl([(s*.1,-.06),(s*.2,.14),(s*.44,.24),(s*.38,.02),(s*.22,-.12)],30,True),'#e03aff',.028,True); n([(s*.75,.5),(s*.92,.66)],'#25f4ee',.022,key='z'); n([(s*.78,.2),(s*.97,.22)],'#25f4ee',.022,key='z')
    n([(-.13,-.4),(0,-.44),(.13,-.4)],'#5aff3a',.022); A(lambda t:[emset(m,m['k']*(.1+max(0,sin(3*t)))) for (c,k),m in n.m.items() if k=='z']); n.flick([(.42,.03),(.48,.02)],'#e03aff')
@item('avatar','n-skull',**K)
def _():
    n=N_(); n(spl([(-.26,-.36),(-.52,-.1),(-.56,.3),(-.3,.68),(0,.76),(.3,.68),(.56,.3),(.52,-.1),(.26,-.36),(.27,-.62),(-.27,-.62)],70,True),'#b06aff',.034,True); [n(circ2(.15,c=(s*.24,.14)),'#ff3a5a',.03,True) for s in(-1,1)]; n([(-.06,-.18),(0,-.03),(.06,-.18)],'#ff3a5a',.024); [n([(x,-.42),(x,-.6)],'#b06aff',.02) for x in(-.13,0,.13)]
    for s in(-1,1): n([(s*.86,-.86),(s*.5,-.62)],'#25f4ee',.03,key='b'); n([(s*.86,-.3),(s*.6,-.44)],'#25f4ee',.03,key='b')
    n.flick([(.2,.03),(.27,.02),(.65,.05)],'#ff3a5a')
@item('avatar','n-planet',**K)
def _():
    n=N_(); n(circ2(.42),'#8a5aff',.034,True); R=lambda a,x=.88,y=.26:(x*math.cos(a)*.95-y*math.sin(a)*.32,-.12*0+(y*math.sin(a)*.95+x*math.cos(a)*.32),0); n([(p[0],-.06 if math.sin(a)<0 else .08,p[1]) for a in np.linspace(pi*.86,tau+pi*.14,40) for p in[R(a)]],'#ff8a2a',.03); n([(-.33,.12),(-.05,.2),(.28,.14)],'#ff3da8',.02); n([(-.22,-.2),(.06,-.12),(.36,-.18)],'#ff3da8',.02)
    st=lambda x,z,r,k:[n([(x-r,z),(x+r,z)],'#ffe84a',.018,key=k),n([(x,z-r),(x,z+r)],'#ffe84a',.018,key=k)]; st(-.62,.62,.12,'a'); st(.6,-.62,.13,'b'); st(.66,.72,.08,'c'); A(lambda t:[emset(m,m['k']*(.08+1.1*max(0,sin(t*2+{'a':0,'b':.33,'c':.66}.get(k,0)))**2)) for (c,k),m in n.m.items() if k in('a','b','c')])
@item('avatar','n-crown',**K)
def _():
    n=N_(); n(poly([(-.62,-.36),(-.74,.32),(-.34,.02),(0,.54),(.34,.02),(.74,.32),(.62,-.36)],10),'#ffc81e',.036,True,k=13,smooth_=False); n([(-.6,-.54),(.6,-.54)],'#ffc81e',.034,k=13); [n(circ2(.07,20,(x,z)),'#ff3a6a',.024,True,key=i) for i,(x,z) in enumerate(((-.74,.44),(0,.67),(.74,.44)))]; [n(poly([(x,-.08),(x+.09,-.2),(x,-.32),(x-.09,-.2)],6),c,.02,True,key=i,smooth_=False) for i,(x,c) in enumerate(((-.36,'#25f4ee'),(0,'#ff3da8'),(.36,'#25f4ee')))]
    A(lambda t:[emset(m,m['k']*(.2+1.0*max(0,sin(2*t-k*.2)))) for (c,k),m in n.m.items() if k!=''])
