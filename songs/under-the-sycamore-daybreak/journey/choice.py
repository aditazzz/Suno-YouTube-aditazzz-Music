"""A shelf, an unlocked door, a wind-carved word."""
from sets import *
from actors import Woman
from clockwork import HERE
import json

def box(name,p,s,m,width=.004,parent=None):
    x,y,z=np.asarray(s)*.5
    a=np.array([[u,v,w] for w in (-z,z) for u,v in ((-x,-y),(x,-y),(x,y),(-x,y))])
    o=mesh(name,a,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,parent,smooth=False)
    o.location=p
    if width:
        b=o.modifiers.new('Worn edges','BEVEL');b.width=width;b.segments=3
    return o
def pine():
    m=mat('Iron-dark timber',(.064,.037,.019),.641)
    coord=node(m,'TexCoord').outputs['Object']
    s=node(m,'VectorMath');s.operation='MULTIPLY';s.inputs[1].default_value=(.061,1.,.713)
    link(m,coord,s.inputs[0]);grain=texture(m,s.outputs[0],67,4.)
    link(m,ramp(m,grain,[(.291,(.027,.012,.009)),(.38,(.087,.046,.018)),(.723,(.179,.093,.041))]),shade(m).inputs[0])
    emboss(m,grain,.463,.0014)
    return m
def lathe(p,parent):
    a=np.arange(124)*TAU/124
    P=np.array([np.stack([r*np.sin(a),r*np.cos(a),a*0+z],1) for r,z in p])
    m=mat('Hand blown glass',(.862,.921,.936),.078)
    bs=shade(m);bs.inputs['Transmission Weight'].default_value=1.;bs.inputs['IOR'].default_value=1.461
    # Preserve the core through both walls with few transmission bounces.
    transparent=node(m,'BsdfTransparent')
    ray=node(m,'LightPath')
    mix0=node(m,'MixShader')
    link(m,op(m,'MAXIMUM',ray.outputs['Is Shadow Ray'],.38),mix0.inputs[0])
    link(m,bs.outputs[0],mix0.inputs[1]);link(m,transparent.outputs[0],mix0.inputs[2])
    link(m,mix0.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
    emboss(m,texture(m,node(m,'TexCoord').outputs['Object'],31.6,2.4),.091,.00052)
    grid('Glass walls',P,m,parent,rev=True,subdiv=1)
def glass(c):
    w=Woman();r=w.r
    w.stand=1.
    w.d.walk(w.cache,9);r.root.location=(0.,0.,0.)
    horizon(.79,ambient=(.018,.016,.038))
    wood=pine()
    top=1.013
    box('Shelf',(0,.524,top-.036),(2.2,.499,.072),wood,.006)
    box('Shelf apron',(0,.741,.5),(2.2,.04,1.01),wood)
    plaster=stone('Lime plaster',(.142,.112,.132),3.,.006)
    box('North return',(0,-1.82,1.3),(8.,.216,4.),plaster)
    box('Shutter',(-1.41,-.494,1.3),(.13,2.1,4.),wood)
    for x in (-1.,-.92,.87,.934):box('Slat',(x,-1.193,1.03),(.045,.071,3.2),wood)
    light('Slit of eastern light','AREA',(-.576,.063,1.621),29.,(1,.479,.252),.38,(0,.384,1.13))
    light('Cool window','AREA',(.69,.76,1.751),16.,(.392,.643,1.),.45,(0,.41,1.11))
    light('Window bar','AREA',(0.,1.17,1.534),4.,(1,.835,.671),.58,(0,.41,1.19))
    jar=obj('Jar')
    lathe([(.00005,.003),(.041,.003),(.056,0),(.063,.0002),(.067,.003),(.069,.012),(.069,.129),
        (.066,.143),(.05,.158),(.046,.164),(.046,.171),(.051,.172),(.051,.18),(.045,.181),(.042,.177),(.042,.161),
        (.061,.142),(.065,.132),(.065,.022),(.06,.014),(.042,.009),(.00001,.009)],jar)
    gold=emissive('Only a little left',(1,.387,.039),6.6)
    pulse=light('In her keeping','POINT',(0,0,.073),.73,(1,.392,.114),.046,par=jar)
    spiral=fil('Held current',188,gold,.0017,jar)
    lights=cloud('Captive motes',153,gold)
    silk0=fil('Thread',198,silk(),.0024)
    mat0=fabric('Soft linen',(.224,.221,.216),281,.13)
    patch=obj('Polishing linen',None,jar)
    a,z=np.meshgrid(np.linspace(-.83,.843,33),np.linspace(-.043,.044,25))
    radius=.071+.0011*np.cos(13*a+91*z)+.00083*np.sin(19*a+2.57*np.sin(z*91))
    rag=grid('Folds',np.stack([radius*np.cos(a),radius*np.sin(a),z+.0074*np.cos(a*4.61+27*z)],2),mat0,patch,wrap=False,thick=.0029)
    t=np.linspace(0,1,188);u,spin,h=np.random.default_rng(61).random((3,153))
    def pose(f):
        down=ease(2704,2727,f);away=ease(2726,2741,f)
        beat=np.interp(f,np.array(BEAT)*30,np.arange(len(BEAT)))
        phase=TAU*beat
        wipe=(1.-down)*np.sin(phase)
        P=np.array([.041-.058*down,.411+.076*down,top+(.063+.006*np.cos(phase))*(1-down)])
        jar.location=P
        a=.523+.547*wipe
        patch.rotation_euler.z=a
        patch.location.z=.076+.025*(1-down)*np.cos(phase)
        hip=w.J[0].copy()
        left=P+[-.096,-.048,.084]+away*np.array([-.08,-.051,-.012])
        right=P+rz(a)@[.106,-.072,patch.location.z+.012]+away*np.array([.051,-.069,.01])
        data=[(left,[.182,1.,-.216],[-1,.152,.173],[-.708,-.51,-.86]),
              (right,rz(a)@[-.18,1.,-.116],rz(a)@[1,.116,.177],[.774,-.41,-.834])]
        w.upper(f,hip,rx(-.104),rx(-.313),w.cache['wind'][f%145]*.221,data)
        # Preserve the posed hand silhouettes. The cylindrical glass
        # pushes back on the finger pads and the folds in the polishing rag.
        for j,hand in enumerate(r.hands):
            if not hasattr(w,'finger'):w.finger=[vertices(o.data) for o in r.hands]
            B=np.array(hand.matrix_basis)
            q=w.finger[j]@B[:3,:3].T+B[:3,3]-P
            l=norm(q[:,:2])
            target=np.interp(q[:,2],[0,.012,.134,.167,.181],[.067,.0693,.0693,.047,.052])[:,None]+.004*j
            q[:,:2]*=1.+np.logaddexp(0,(target-l)/.001)*.001/np.maximum(l,.00001)
            q[:,2]=np.maximum(top-P[2]+.0002,q[:,2])
            update(hand,(q+P-B[:3,3])@np.linalg.inv(B[:3,:3]).T)
        patch.location.x=away*.052
        patch.location.y=-away*.069
        pt=at_world(r.hands[1],[-.084,-.007,-.017])
        v=np.linspace(0.,1.,198)
        q=pt+np.c_[v*.834+.043*np.sin(10*v),-.043*v+.031*np.sin(7*v),0*v]
        q[:,2]=top+.0023+np.maximum(.0,pt[2]-top-.0023)*np.maximum(.0,1.-v*2.98)**1.84
        strand(silk0,q)
        Q=np.c_[.035*np.sin(t*13.7+f*.113),.041*np.cos(t*13.7+f*.113),.036+.087*t+.008*np.sin(17*t+.146*f)]
        dim=1.-.984*ease(2723,2737,f)
        strand(spiral,Q,dim*np.sin(np.pi*t)**.491)
        pulse.data.energy=dim*(.452+.164*np.cos(phase))
        a=spin*TAU+f*.079
        lights(P+np.c_[.059*u*np.sin(a),.059*u*np.cos(a),.018+.12*((f*.007+h)%1)],dim*(.00043+.00131*u)*np.sin(np.pi*((f*.007+h)%1)))
        k=key(f,[(2662,.386,1.561,1.282,.144,.405,1.142,48),
           (2697,.074,1.45,1.321,.124,.437,1.131,52),
           (2736,-.209,1.296,1.246,.018,.456,1.046,49)])
        lens(c,k[:3],k[3:6],k[-1],4.9)
        return dict(glass_gap=float(P[2]-top),polish=float(wipe))
    return pose

def choice(which):
    c=camera()
    if which=='glass':return glass(c)
    if which=='door':return door(c)
    return word(c)

def door(c):
    w=Woman();r=w.r
    w.d.walk(w.cache,0)
    wood=pine();plaster=stone('Plaster',(.132,.117,.164),5.8,.004)
    horizon(.941,.068,(.061,1.,.027),(.093,.067,.154))
    box('Doorway west',(-2.418,.78,1.741),(3.147,.326,3.72),plaster)
    box('Doorway east',(2.418,.78,1.741),(3.147,.326,3.72),plaster)
    box('Side wall',(4.034,-1.06,1.21),(.274,4.,3.66),plaster)
    box('Above lintel',(0,.78,2.882),(1.871,.338,1.413),plaster)
    box('Inside floor',(0,-2.285,-.079),(8.,6.,.154),wood)
    for s in [-1,1]:box('Jamb',(s*.842,.78,1.07),(.116,.406,2.23),wood)
    box('Lintel',(0,.78,2.218),(1.91,.406,.146),wood)
    for x in np.arange(-2.75,2.94,.231):
        box('Floorboard',(x,-2.38,-.029),(.228,6.14,.054),wood,.002)
    hinge=obj('Door');hinge.location=(-.786,.817,.017)
    for j in range(9):box('Board',(.086+j*.174,.0,1.061),(.173,.068,2.12),wood,.002,hinge)
    for j in (.23,1.84):box('Rail',(.772,-.052,j),(1.47,.042,.133),wood,.005,hinge)
    sphere('Handle',[1.307,-.093,.981],(.052,.067,.052),mat('Blackened iron',(.035,.042,.061),.531,.02,.45),hinge)
    light('Dawn at the threshold','SUN',(.036,1.,.15),4.96,(1.,.525,.301),.073)
    light('Reflected on walls','AREA',(-1.187,-1.36,1.773),11.,(.381,.469,1.),1.47,(0.,.34,.996))
    light('Escape','AREA',(-.279,1.837,1.801),97,(1,.517,.281),1.079,(0.,-.33,.843))
    x,y=np.meshgrid(np.linspace(-36.,36.,217),np.linspace(.648,71.,316))
    h=ease(3.7,16.,y)*(.687+.793*np.sin(.443*y+1.612*np.sin(.287*x))+.328*np.sin(.449*x+.429*y))
    grid('Over the sill',np.stack([x,y,h-.004],2),stone('Open sand',(.372,.196,.149),23,.002),wrap=False)
    line=fil('Thread',211,silk(),.0054)
    gold=emissive('She keeps it',(1.,.467,.086),4.8)
    path=fil('The road returns',371,gold,.0076)
    spark=light('At her heels','POINT',(0,0,.067),.14,(1,.415,.067),.075)
    def pose(f):
        j=f-2736;w.d.walk(w.cache,j);y=r.root.location.y
        opening=ease(2730,2773,f)
        alpha=1.666*opening
        hinge.rotation_euler.z=alpha
        # The hand leaves the boards as the front foot passes the jamb.
        u=ease(2728,2738,f)*ease(2756,2743,f)
        J=w.cache['j'][j]
        if u:
            A=J[12];target=at_world(hinge,[1.01,-.122,1.124])-[0,y,0]
            B=A+unit(target-A)*min(.548,np.linalg.norm(target-A))
            wrist=mix(J[14],B,u);el=ik(A,wrist,[1,-.19,-.69],.294,.278)
            w.d.limb('Sleeve',A,el,wrist,True,1)
            r.hand(1,wrist,mix(unit(wrist-el),[-.083,.76,.517],u),[1,-.19,.04],.847)
        hand=at_world(r.hands[1],[-.108,-.014,-.017])
        v=np.linspace(0,1,211)
        Q=np.c_[.443+.089*np.sin(31*v-.18*f)-.414*v,y-5.21*v,.0028+hand[2]*np.maximum(0.,1.-4.18*v)**1.88]
        Q[:,:2]=mix(hand[:2],Q[:,:2],ease(0,.141,v)[:,None]**.52)
        strand(line,Q)
        t=np.linspace(0,1,371)
        P=np.c_[.058+.127*np.sin(t*11+.037*f)+.291*t,.169+4.531*t,.003+.097*ease(.22,0.,t)*(1.-opening)]
        strand(path,P,ease(t-.11,t+.05,(f-2737)/78)*ease(y-.645,y+.19,P[:,1]))
        spark.location=(.0,y+.193,.074);spark.data.energy=.48*opening
        k=key(f,[(2736,-.838,-4.687,1.116,.729,.213,.778,38),
            (2773,-.417,-3.181,.913,.734,1.105,.811,34),
            (2809,.019,-1.347,.461,.801,2.047,.851,31)])
        lens(c,k[:3],k[3:6],k[-1],6.14)
        return dict(walk=j,angle=float(alpha))
    return pose

class Inscription:
    """A surface measured in real metres. A raised lip catches low light.
    Each stroke is parameterized by arc length independently of rendering order."""
    def __init__(self,name,tracks,extent,width,basecol,glint=2.18):
        x0,x1,y0,y1=extent
        step=width/5.7
        nx=int((x1-x0)/step)+1;ny=int((y1-y0)/step)+1
        self.width=width
        x,y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny))
        self.P=np.stack([x,y,x*0],2)
        self.A=np.full_like(x,1.e4);self.distance=np.full_like(x,5.)
        self.splines=[]
        for j,Q in enumerate(tracks):
            a=catmull(Q,15)
            length=np.r_[0,np.cumsum(norm(np.diff(a,axis=0)).ravel())]
            T=np.linspace(0,1,max(11,int(length[-1]/(.36*step))))
            u,v=[np.interp(T*length[-1],length,axis) for axis in a.T]
            self.splines.append((T,u,v))
            for cx,cy,t in zip(u,v,T):
                m=int((cx-x0)/step);n=int((cy-y0)/step)
                s=np.s_[max(0,n-14):n+15,max(0,m-14):m+15]
                d=np.hypot(x[s]-cx,y[s]-cy)/width
                hit=d<self.distance[s]
                t0=self.A[s]
                t0[hit]=np.minimum(t0[hit],j+t)
                self.distance[s][hit]=d[hit]
        d=self.distance
        self.groove=ease(1.03,.157,d)
        self.height=width*(-.638*self.groove+.179*np.exp(-((d-1.211)/.378)**2))
        self.base=width*.052*np.sin(x/width*.86+y/width*1.781+.43*np.sin(x/width*1.96))*ease(.67,2.19,d)
        edge=ease(0.,width*2.5,np.minimum.reduce([x-x0,x1-x,y-y0,y1-y]))
        self.base*=edge
        self.m=m=stone('Loose feldspar',basecol,9.61,.0023)
        bs=shade(m);incoming=bs.inputs[0].links[0].from_socket
        co=node(m,'TexCoord').outputs['Object']
        detail=texture(m,co,351.,1.73)
        comp=node(m,'Attribute');comp.attribute_name='compacted'
        ember=node(m,'Attribute');ember.attribute_name='lit'
        link(m,blend(m,comp.outputs['Fac'],incoming,(.053,.024,.021,1)),bs.inputs[0])
        bs.inputs['Emission Color'].default_value=(1,.464,.094,1)
        link(m,op(m,'MULTIPLY',glint,ember.outputs['Fac']),bs.inputs['Emission Strength'])
        m.cycles.emission_sampling='NONE'
        emboss(m,detail,.494,.00129)
        from land import shell
        self.o=shell(name,self.P,m)
        self.v=[self.o.data.attributes.new(k,'FLOAT','POINT') for k in ('compacted','lit')]
        self.v=[self.o.data.attributes[k] for k in ('compacted','lit')]
        if name=='Map':return
        # Extend the same material beyond the dense patch without a second
        # coincident surface. Inner vertices retain their surface coordinates.
        for xa,xb,ya,yb in [(-80,x0,-80,80),(x1,80,-80,80),(x0,x1,-80,y0),(x0,x1,y1,80)]:
            grid('Sand to horizon',np.array([[[x,y,0] for x in (xa,xb)] for y in (ya,yb)]),m,wrap=False)
    def point(self,u):
        j=int(np.clip(np.floor(u),0,len(self.splines)-1));t,x,y=self.splines[j]
        return np.array([np.interp(u-j,t,x),np.interp(u-j,t,y),0.])
    def sample(self,u):
        return np.vstack([self.point(i) for i in u])
    def pose(self,u,light):
        front=ease(-.053,.009,u-self.A)
        self.P[:,:,2]=self.height*front+self.base
        for val,attr in zip([self.groove*front,front*light*self.groove**2],self.v):
            attr.data.foreach_set('value',val.astype('f').ravel())
        update(self.o,self.P)
def word(c):
    tracks=[np.array(q)-[1.80,.361] for q in json.loads((HERE/'maktub.json').read_text())]
    sand=Inscription('Windscript',tracks,(-2.16,2.16,-.816,.831),.036,(.348,.205,.161),1.63)
    horizon(.96,.105,ambient=(.086,.073,.142))
    light('Across the script','SUN',(-.63,.7,.182),4.68,(1,.49,.278),.089)
    light('Reflected along the crest','AREA',(-1.668,1.29,1.38),63,(1,.532,.334),1.77,(0,0,0))
    motes=cloud('Dust brushed away',1602,mat('Quartz',(.697,.554,.382),.91))
    u,v,h,k=np.random.default_rng(927).random((4,1602))
    source=sand.sample(6.981*u)
    def pose(f):
        t=ease(2809,2932,f)
        # The wind carves first, then her light runs into the grooves.
        stage=7*t
        sand.pose(stage,.19+.713*ease(2860+sand.A*8.,2881+sand.A*7.,f))
        age=np.clip((stage-7*u)*.851,0.,1.)
        P=source+np.c_[age*(.14+.327*v),age*(.148+.273*h),.002+age*(1.-age)*(.107+.327*k)]
        motes(P,(.003+.00514*h)*np.sin(np.pi*age))
        a=key(f,[(2809,.52,-2.03,2.133,-1.23,-.246,0.,32),
           (2860,.117,-2.26,2.99,-.517,-.192,.0,30),
           (2901,-.019,-1.426,3.654,.0,-.141,.0,31),
           (2956,-.299,-1.571,4.286,.09,-.373,0.,32)])
        lens(c,a[:3],a[3:6],a[-1],7.114,-.174*np.sin(np.pi*(f-2809)/147))
        return dict(stroke=float(stage))
    return pose
