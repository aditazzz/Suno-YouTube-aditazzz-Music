"""Dune profiles, a wind-sorted surface and impressions in world space."""
from craft import *

FIRST_BLUE=[(0,(.166,.159,.229)),(.12,(1.41,.53,.232)),(.17,(.972,.426,.284)),
            (.236,(.302,.237,.36)),(.39,(.074,.143,.321)),(1,(.019,.042,.136))]

def attach(m,item,socket):
    if hasattr(item,'node'):link(m,item,socket)
    else:socket.default_value=item

def op(m,kind,x,y):
    n=node(m,'Math');n.operation=kind
    attach(m,x,n.inputs[0]);attach(m,y,n.inputs[1])
    return n.outputs[0]
def mapping(m,value,a,b,c=0,d=1):
    n=node(m,'MapRange',From_Min=a,From_Max=b,To_Min=c,To_Max=d)
    n.interpolation_type='SMOOTHERSTEP';n.clamp=True
    link(m,value,n.inputs[0]);return n.outputs[0]
def blend(m,u,x,y,method='MIX'):
    n=node(m,'MixRGB');n.blend_type=method
    for i,v in enumerate([u,x,y]):attach(m,v,n.inputs[i])
    return n.outputs[0]
def west_horizon(m,elevation,sky_colour):
    # Share the limiting colour between the sky and the terrain. The
    # shadowed air in the basin is cooler than the glow toward the sun.
    low=blend(m,mapping(m,elevation,.012,.068),(.257,.195,.251,1),(.166,.166,.282,1))
    return blend(m,mapping(m,elevation,.046,.098,.15,1.),low,sky_colour)
def sky(w,direction,grad):
    # A below-ridge point with two angular falloffs. The camera turns past
    # the broad apricot band, never seeing the disc above the horizon.
    p=node(w,'VectorMath');p.operation='DISTANCE'
    link(w,direction,p.inputs[0]);p.inputs[1].default_value=(-.118,.993,.009)
    d=p.outputs['Value']
    xyz=node(w,'SeparateXYZ');link(w,direction,xyz.inputs[0])
    west=mapping(w,xyz.outputs['Y'],.77,.18)
    grad=blend(w,west,grad,west_horizon(w,xyz.outputs['Z'],grad))
    tint=blend(w,mapping(w,d,.316,.01),grad,(.531,.138,.033,1),'ADD')
    tint=blend(w,mapping(w,d,.174,.013),tint,(2.8,1.06,.235,1),'ADD')
    return blend(w,mapping(w,d,.093,.007),tint,(8.,3.41,.93,1),'ADD')

def west_air(m,eye,dis,crest=None):
    # West of the path we look across a long basin full of lifted dust.
    # Vary the optical depth continuously with range. No fog along the
    # forward sightline into the sun, or on the close ripples and prints.
    west=mapping(m,eye.outputs['Y'],-.77,-.18)
    run=op(m,'MAXIMUM',op(m,'SUBTRACT',dis,12.),0.)
    depth=op(m,'MULTIPLY',op(m,'MULTIPLY',run,run),-1./(19.5**2))
    if crest is not None:
        # Backlit, lifted fines feather the last part of the west slip face.
        # Weight the actual crest, so it stays attached during the pan.
        edge=op(m,'MULTIPLY',mapping(m,dis,11.,24.),crest)
        depth=op(m,'ADD',depth,op(m,'MULTIPLY',-.92,edge))
    t=op(m,'EXPONENT',depth,0)
    return op(m,'MULTIPLY',west,op(m,'SUBTRACT',1.,t))

def sandmat():
    m=mat('Quartz · wind sorted',(.36,.242,.164),.91)
    b=shade(m);tc=node(m,'TexCoord').outputs['Object']
    dis=node(m,'CameraData').outputs['View Distance']
    inc=node(m,'NewGeometry').outputs['Incoming']
    xyz=node(m,'SeparateXYZ');link(m,tc,xyz.inputs[0]);x,y,z=xyz.outputs
    eye=node(m,'SeparateXYZ');link(m,inc,eye.inputs[0])
    def add(x,y):return op(m,'ADD',x,y)
    def mul(x,y):return op(m,'MULTIPLY',x,y)
    def sine(x):return op(m,'SINE',x,0)
    # Reduce both the height and albedo oscillation as the projected
    # separation falls below a few samples. Break the ridges with turbulence.
    slant=op(m,'DIVIDE',op(m,'ABSOLUTE',eye.outputs['Z'],0),dis)
    grain=texture(m,tc,146,1.5)
    broad=texture(m,tc,.68,3.2);veins=texture(m,tc,3.5,2.2)
    phi=add(add(mul(x,21.6),mul(y,32.7)),add(mul(broad,15.7),mul(veins,3.7)))
    wave=add(mul(sine(phi),.75),mul(sine(add(mul(phi,2),.52)),.25))
    patches=mapping(m,texture(m,tc,1.02),.24,.72,.12,1)
    reach=mapping(m,slant,.005,.030)
    relief=mul(mul(patches,reach),wave)
    fine=mul(add(grain,-.5),mapping(m,dis,16,3,.09,1.))
    tint=ramp(m,broad,[(.18,(.255,.164,.127)),(.84,(.404,.311,.215))])
    # Inset sole tone and disturbed, paler sand around the lip.
    attr=node(m,'Attribute');attr.attribute_name='compaction'
    mark=attr.outputs['Fac']
    grain_tone=add(add(1,mul(relief,.094)),mul(fine,1.04))
    col=blend(m,1,tint,mul(grain_tone,add(1,mul(mark,-.326))),'MULTIPLY')
    link(m,col,b.inputs['Base Color'])
    emboss(m,add(mul(relief,.79),mul(fine,.36)),.38,.0031)
    # Aerial perspective increases in stages. Send only camera rays
    # through the colored air so the dunes don't light one another.
    d=mapping(m,dis,6.7,69.,0,.70)
    d=add(d,mapping(m,dis,6.,27.,0,.11))
    haze=ramp(m,mapping(m,dis,7.,83.),[(0,(.073,.123,.242)),(.49,(.165,.212,.362)),(.97,(.238,.282,.436))])
    fwd=op(m,'MULTIPLY',eye.outputs['Y'],-1)
    glaze=mul(mapping(m,fwd,.88,1.),mapping(m,dis,16.,72.))
    haze=blend(m,glaze,haze,(.558,.229,.119,1),'ADD')
    # As the land vanishes the air takes the same angular colour as the
    # world above it. Keep the low shadowed part of the basin a cooler lilac.
    edge=node(m,'Attribute');edge.attribute_name='crest'
    veil=west_air(m,eye,dis,edge.outputs['Fac'])
    elevation=mul(eye.outputs['Z'],-1.)
    sky_colour=ramp(m,mul(add(elevation,.05),2.5),FIRST_BLUE)
    horizon=west_horizon(m,elevation,sky_colour)
    d=add(veil,mul(d,op(m,'SUBTRACT',1.,veil)))
    haze=blend(m,op(m,'DIVIDE',veil,d),haze,horizon)
    d=mul(d,node(m,'LightPath').outputs['Is Camera Ray'])
    air=node(m,'Emission');link(m,haze,air.inputs[0])
    mux=node(m,'MixShader');link(m,d,mux.inputs[0]);link(m,b.outputs[0],mux.inputs[1]);link(m,air.outputs[0],mux.inputs[2])
    link(m,mux.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
    return m

def desert(m,profiles):
    # One continuous height field with smooth valleys at the joins. Both
    # faces meet at the swept crest. Sample densely nearest the tracking rail.
    def axis(short,lt,rt):
        edge=np.geomspace(8.08,122,183)
        return np.r_[short[0]-edge[::-1],np.linspace(short[0]-8,short[1]+8,lt),short[1]+edge[:rt]]
    x,y=np.meshgrid(axis((0.,0.),291,142),axis((-6.,26.),481,183))
    base=ease(.206,1.86,abs(x))*(.047*np.sin(x*1.5+y*.74)+.021*np.sin(y*1.43-.68*x+.7*np.sin(3*x))-.026)
    base-=.046*ease(1.3,3.0,abs(x))
    z=base.copy()
    for kk,(line,i,spread) in enumerate(profiles):
        s=(x,y)[i];d=(y,x)[i]
        inside=(s>=line[0,i])&(s<=line[-1,i])
        t=s[inside]
        mid=np.interp(t,line[:,i],line[:,1-i])
        h=np.interp(t,line[:,i],line[:,2])
        a=(t-line[0,i])/(line[-1,i]-line[0,i])
        shift=.11*np.sin(.84*t+kk)+.048*np.sin(1.74*t-.14*kk)
        mid+=shift*(.59+.205*h)*(1-ease(13,48,abs(mid)))
        h+=(.023*np.sin(t*1.17-kk*1.14)+.017*np.sin(t*.64-kk*.32))*(1-ease(8,22,abs(mid)))
        side=d[inside]-mid
        slope=1.+.159*np.sin(a*8-.27*kk)
        width=np.maximum(.04,h+.215)*np.where(side<0,spread[0]*slope,spread[1]/slope)
        u=np.clip(abs(side)/width,0.,1.)
        H=(h+.14)*np.where(side<0,(1-u)**1.37,(1-u)**1.27*(1+.68*u))-.14
        H+=.049*np.sin(.89*mid+.33*t)*np.sin(.27*mid-.79*t)*np.sin(u*3.14)
        old=z[inside];D=np.maximum(0,.122-abs(old-H))
        z[inside]=np.maximum(old,H)+D*D/(4*.122)
    z+=ease(1.1,6.1,abs(x))*(1-ease(13,26,np.hypot(x,y-9)))*(.027*np.cos(.81*x-.93*y+.24*np.cos(2*x))+.046*np.sin(.62*y-.36*x))
    # The east saddle falls below the dolly at the second angle. This
    # single world-space hollow is seen from both cameras.
    z*=1-.58*ease(6,10,y)*ease(27,22,y)*ease(.32,1.5,x)*ease(7.69,4.25,x)
    # Smooth the distant contour in world space. Near slip edges keep
    # their narrow divide and the low saddle between dune systems.
    far=ease(18,44,np.hypot(x,y-9))
    # A swept horn and a lower saddle on the west bank. Their long axes
    # cross the second sightline obliquely. Smooth the narrow ridge on
    # the coarse end of the height grid to suppress tessellation scallops.
    west=ease(-12.,-18.,x)*ease(-34.,-26.,x)*ease(-25.,-15.,y)*ease(20.,15.,y)
    z+=west*(.38*np.exp(-((y+2.2)/4.6)**2)-.29*np.exp(-((y-7.3)/3.5)**2)
             +.18*np.exp(-((y-13.)/3.2)**2)-.24*np.exp(-((y+10.)/3.7)**2)
             +.101*np.sin(.64*y+.35*x+.5))
    limit=-np.maximum(4.9,.535*y-.85)
    soft=np.maximum(west,ease(limit,limit-1.7,x)*ease(-40.,-31.,x)*ease(21.,16.,y)*.82)
    for _ in range(6):
        for axis0 in (1,0):
            z+=.213*soft*(np.roll(z,1,axis0)+np.roll(z,-1,axis0)-2*z)
    for _ in range(2):
        for axis0 in (0,1):
            z+=.175*far*(np.roll(z,1,axis0)+np.roll(z,-1,axis0)-2*z)
    z*=1-(1-ease(.315,1.32,abs(x)))*(1-ease(26,28.5,y))
    P=np.stack([x,y,z],2)
    a=np.arange(x.size).reshape(x.shape)[:-1,:-1];b=a+1
    keep=(x[:1,:-1]<-.23)|(x[:1,1:]>.23)|(y[:-1,:1]<-6.)|(y[1:,:1]>26)
    o=mesh('Continuous shifting ridges',P,np.stack([a,b,b+x.shape[1],a+x.shape[1]],2)[keep].tolist(),m)
    # Relative elevation below the crest, measured across each west bank.
    # The path and near ridges never receive this extra extinction.
    cap=z.copy()
    for shift in range(1,12):
        cap=np.maximum(cap,np.maximum(np.roll(z,shift,1),np.roll(z,-shift,1)))
    peak=ease(.021*np.abs(x)+.025,0.,cap-z)*ease(-5.,-9.,x)*ease(.70,1.35,cap)
    attr=o.data.attributes.new('crest','FLOAT','POINT')
    attr.data.foreach_set('value',peak.astype('f').ravel())
    def sample(X,Y):
        j=np.searchsorted(y[:,0],Y);i=np.searchsorted(x[0],X)
        v=(Y-y[j-1,0])/(y[j,0]-y[j-1,0])
        u=(X-x[0,i-1])/(x[0,i]-x[0,i-1])
        return mix(mix(z[j-1,i-1],z[j-1,i],u),mix(z[j,i-1],z[j,i],u),v)
    return sample
def erg(m):
    crests=[];profiles=[]
    def shelf(points,slope=(2.46,5.2),spray=False):
        p=catmull(points,23);profiles.append((p,0,slope))
        if spray:crests.append(p)
    def bank(points,slope=(2.5,4.85),spray=False):
        p=catmull(points,23);profiles.append((p,1,slope))
        if spray:crests.append(p)
    # Wind channels, seen from the dolly behind her.
    bank([(-2.7,-5,-.1),(-2.34,-1,.13),(-3.36,3,.31),(-5.48,7,1.09),(-4.03,10,.80),(-2.6,13,.26),(-2.19,17,.06),(-3.94,21,.57),(-7.9,25,1.29),(-9.1,28,.59),(-8.1,32,-.12)],(2.8,3.66),True)
    bank([(2.24,-3,-.13),(3.1,3,.31),(2.38,7,.16),(4.01,10,.34),(6.47,14,.78),(5.82,18,.744),(3.29,22,.33),(3.11,25,.44),(5.34,28,.79),(6.84,33,-.15)],(2.73,5.8),True)
    shelf([(-18,14,-.15),(-13,16,1.65),(-10,20,1.92),(-7,21,1.06),(-3,20,.25),(-.83,21,-.1)],(2.51,5.15),True)
    shelf([(1.19,19,-.1),(3.1,21,.26),(7.2,26,.97),(10,23,1.43),(15,18,.71),(19,14,-.12)])
    shelf([(-23,29,-.21),(-18,29,1.9),(-12,34,2.28),(-7,34,1.77),(-1,31,.51),(4,31,.94),(10,35,1.53),(16,31,2.13),(27,24,-.18)],(2.82,4.63),True)
    shelf([(-39,40,-.13),(-27,42,2.81),(-17,46,3.87),(-11,42,2.74),(-4,41,1.54),(3,45,2.12),(9,50,3.7),(17,51,4.8),(27,42,2.1),(38,35,-.18)])
    shelf([(-45,64,-.23),(-36,65,4.9),(-22,66,5.42),(-6,73,2.48),(4,73,3.18),(12,67,4.83),(21,65,5.2),(44,63,.55)])
    # The westward view opens up across oblique horns.
    bank([(-11,-14,-.25),(-8,-8,.81),(-8,-4,1.64),(-14,2,1.63),(-11,5,1.18),(-6.65,10,.89),(-8.1,14,1.23),(-15,19,1.56),(-18,22,1.3),(-19,28,-.21)],(4.48,2.51),True)
    bank([(-21,-30,-.3),(-18,-20,1.7),(-14,-15,2.8),(-15,-7,2.27),(-21,-1,2.68),(-25,5,2.37),(-17,13,1.92),(-20,17,2.01),(-26,27,4.1),(-25,34,1.8),(-26,40,-.26)],(4.92,2.74),True)
    bank([(-43,-48,-.21),(-33,-32,3.47),(-32,-22,5.3),(-34,-11,4.46),(-39,-3,3.51),(-36,8,4.16),(-33,14,4.33),(-40,24,3.39),(-46,40,3.64),(-45,51,-.22)],(5.75,2.48))
    bank([(-69,-85,-.18),(-57,-59,6.55),(-54,-41,7.32),(-61,-28,6.01),(-65,-12,7.18),(-59,3,6.68),(-55,14,7.8),(-57,34,6.55),(-67,56,-.41)],(4.6,2.65))
    return crests,desert(m,profiles)

class Drift:
    """Thin saltation layer. Keep the base of each plume on its own divide."""
    def __init__(self,crests,height):
        # Rarefied forward scatter, integrated along the thin layer. No
        # secondary bounce cost or light emitted into the scene.
        m=mat('Fine sand carried along the divide',(.49,.286,.143))
        m.cycles.emission_sampling='NONE'
        tc=node(m,'NewGeometry').outputs['Position']
        co=node(m,'VectorMath');co.operation='MULTIPLY';co.inputs[1].default_value=(1.,1.5,7.)
        link(m,tc,co.inputs[0])
        uv=node(m,'VectorMath');uv.operation='ADD'
        link(m,co.outputs[0],uv.inputs[0]);self.phase=uv.inputs[1]
        wisp=texture(m,uv.outputs[0],1.93,3.4)
        att=node(m,'Attribute');att.attribute_name='loading'
        cover=op(m,'MULTIPLY',att.outputs['Fac'],mapping(m,wisp,.28,.74,.025,.49))
        # Attenuate the airborne grains through the same column of air.
        eye=node(m,'SeparateXYZ');link(m,node(m,'NewGeometry').outputs['Incoming'],eye.inputs[0])
        air=west_air(m,eye,node(m,'CameraData').outputs['View Distance'])
        through=op(m,'SUBTRACT',1.,air)
        cover=op(m,'MULTIPLY',cover,op(m,'MULTIPLY',through,through))
        dust=node(m,'Emission',Color=(.692,.392,.218,1))
        clear=node(m,'BsdfTransparent')
        mix0=node(m,'MixShader');link(m,cover,mix0.inputs[0])
        link(m,clear.outputs[0],mix0.inputs[1]);link(m,dust.outputs[0],mix0.inputs[2])
        link(m,mix0.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
        for i,path in enumerate(crests):
            k=0 if i in (0,1,4,5) else 1
            # Find the crest again after the height fields have merged.
            P=path.copy()
            xx=np.broadcast_to(P[:,None,:2],(len(P),45,2)).copy()
            xx[:,:,k]+=np.linspace(-.54,.54,45)
            zz=height(*xx.transpose(2,0,1))
            peak=zz.argmax(axis=1)
            good=ease(.23,.85,P[:,2])*ease(0,6,peak)*ease(44,38,peak)
            P[:,:2]=xx[np.arange(len(P)),peak]
            for j in range(4):P[1:-1]=P[1:-1]*.5+.25*(P[2:]+P[:-2])
            P[:,2]=height(P[:,0],P[:,1])
            P=P[:,None,:]
            u=np.linspace(0,1,16)[None,:]
            s=np.linspace(0,1,len(P))[:,None]
            strength=(.64+.23*np.sin(22*s+4*i)+.13*np.sin(47*s-7*i))
            height0=strength*(.158+.052*P[:,:,2])
            delta=np.stack(np.broadcast_arrays(.40*u**1.64,-.31*u**1.31,height0*u-.013),-1)
            o=grid('Windblown sand',P+delta,m,wrap=False)
            attr=o.data.attributes.new('loading','FLOAT','POINT')
            density=good[:,None]*strength*ease(0,.14,u)*(1-u)**1.56
            attr.data.foreach_set('value',density.astype('f').ravel())
            o.visible_transmission=False;o.visible_diffuse=False;o.visible_shadow=False;o.visible_glossy=False
    def pose(self,seconds):
        self.phase.default_value=(-.883*seconds,.483*seconds,-.387*seconds)

class Dunes:
    def __init__(self):
        m=sandmat()
        self.crests,self.height=erg(m)
        self.drift=Drift(self.crests,self.height)
        x,y=np.meshgrid(np.linspace(-32/145.,32/145.,69),np.linspace(-6,26.,4401))
        self.xy=np.stack([x,y,x*0],2)
        self.path=grid('Soft sand · the crossing',self.xy,m,wrap=False)
        self.comp=self.path.data.attributes.new('compaction','FLOAT','POINT')
        self.density=np.zeros_like(y,'f')
        self.marks=[]
        for k in range(-9,33):
            p,theta=mark(k)
            rows=np.nonzero(abs(y[:,0]-p[1])<.20)[0]
            pl=(self.xy[rows]-p)@rz(theta)
            u,v=pl[:,:,0],pl[:,:,1]
            # Signed distance to a slightly crumbled last with a narrower
            # waist. Rounded corners around the ball and the heel.
            w=np.interp(v,[-.096,-.066,-.025,.027,.087],[.047,.045,.041,.051,.054])
            lateral=(u-.0037*np.sin(23*v)*(1-2*(k%2)))/w
            dist=np.sqrt(lateral**2+(np.maximum(0,abs(v+.003)-.088)/.049)**2)
            noise=.5*np.sin(u*126+v*49+k*7.03)+.3*np.cos(302*v+k)+.2*np.sin(155*v-302*u)
            dist+=.053*noise
            pressed=ease(1.17,.655,dist)
            tread=(.72+.13*np.cos(226*v+.82*np.cos(90*u)))*pressed
            # Finite support on both sides of the rim. The former Gaussian
            # left near-zero and subnormal vertex heights far across the flat
            # path, exactly where Metal missed patches of sand at 1080.
            # Roll the outside slope back into the unbroken wind ripples.
            rim=ease(.93,1.19,dist)*ease(1.74,1.19,dist)
            # Sand gathers ahead of the toe as it pushes off. A lower
            # trailing edge avoids a second hard shadow behind the heel.
            lip=(.00225+.00074*noise+.00094*ease(.055,.137,v))*rim
            lip*=.49+.51*ease(-.145,-.071,v)
            depth=-.0059*pressed+lip
            dye=pressed*(.42+.107*tread)-.14*lip/.004
            self.marks.append((k,rows,depth,dye,ease(-.11,.105,v),tread))
    def pose(self,b):
        self.drift.pose(b*.616)
        for k,rows,depth,dye,t,tread in self.marks:
            age=b-k
            contact=ease(.00,.186,age-.138*t)
            z=depth*contact-.00145*tread*ease(.74,1.26,age-.135*t)
            # Keep a true zero outside contact, even at the first heel
            # sample. One micron is far below the grain size.
            active=np.abs(z)>=1.e-6
            self.xy[rows,:,2]=np.where(active,z,0.)
            self.density[rows]=np.where(active,dye*contact,0.)
        self.comp.data.foreach_set('value',self.density.ravel())
        update(self.path,self.xy)
