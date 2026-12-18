"""Low Earth orbit in the same local east/north/up frame as the sand.
The solar disc and both scattering bands are evaluated against the ray
tangent to the sphere. The near hemisphere alone supplies all ground light.
"""
from stage import *
from planet import R,add,frac,attr,drive,tex

BASIN='nile'
COORDS={'nile':(30.85,27.25)}
FILES=TMP/'r21/geo'/BASIN

def path(f):
    # Height, great circle displacement south, local pitch, yaw, lens, roll.
    # Traverse the same rail in reverse. The sun keeps rising as we descend.
    apex=6163
    if f<=apex:
        t=(f-5906)/(apex-5906)
    else:
        t=(6390-f)/(6390-apex)
    t=np.clip(t,0,1)
    if t>.72:
        q=(t-.72)/.28
        t=.72+.28*(q+q*q-q**3)
    v=key(t,[(0,np.log(5143.),2680,62.43,.310,30,.010),
       (.117,np.log(31300),14850,64,.233,30,.024),
       (.23,np.log(134000),64500,62,.13,29,-.022),
       (.375,np.log(282000),196000,48,.041,26,-.069),
       (.55,np.log(406000),347000,34.5,.017,23.2,-.071),
       (.78,np.log(471000),489000,32.37,-.026,21.9,-.046),
       (1.,np.log(502000),553000,33.84,-.032,22.5,-.011)])
    alt=np.exp(v[0]);off=v[1]/R;pitch=np.deg2rad(v[2]);yaw,mm,bank=v[3:]
    if t<.375:
        # At exponential speed interpolate the arc in log metres too,
        # so the patch under her palm does not slide away and swing back.
        arc=key(t,[(0,np.log(2680)),(.117,np.log(14850)),(.23,np.log(64500)),(.375,np.log(196000)),(.55,np.log(347000))])[0]
        off=np.exp(arc)/R
    if f>apex:
        join=ease(.23,0,t)
        alt*=1.-.1123*join
        off*=1.+.041*join
        yaw-=.493*join
        pitch-=.068*join
        bank+=.035*join
    N=np.array([np.sin(yaw),np.cos(yaw),0])
    up=np.array([0.,0.,1.])
    local=up*np.cos(off)-N*np.sin(off)
    forward=up*np.sin(off)+N*np.cos(off)
    eye=(R+alt)*local-up*R
    ray=forward*np.cos(pitch)-local*np.sin(pitch)
    return eye,eye+ray*np.linalg.norm(eye),mm,bank

def dot(m,a,b):
    n=node(m,'VectorMath');n.operation='DOT_PRODUCT'
    link(m,a,n.inputs[0])
    if b is not None:link(m,b,n.inputs[1])
    return n.outputs['Value'],n.inputs[1]
def madd(m,vec,factor,offset):
    v=node(m,'VectorMath');v.operation='MULTIPLY_ADD'
    link(m,vec,v.inputs[0])
    v.inputs[1].default_value=factor;v.inputs[2].default_value=offset
    return v.outputs[0]
def product(m,*args):
    v=args[0]
    for a in args[1:]:v=frac(m,v,a)
    return v
def plus(m,*args):
    v=args[0]
    for a in args[1:]:v=add(m,v,a)
    return v
def intensity(m,x,colour):
    return blend(m,x,(0.,0.,0.,1.),colour)
def power(m,x,e):return op(m,'POWER',x,e)

class Orbit:
    def __init__(self,p):
        self.planet=p
        m=p.land.data.materials[0]
        geo=attr(m,'map')
        lon,lat=COORDS[BASIN]
        uv=madd(m,geo,(360/42,180/42,0),(.5-(lon+180)/42,.5-(lat+90)/42,0))
        day=tex(m,FILES/'relief.jpg',uv)
        day.extension='EXTEND'
        roads=tex(m,FILES/'basin.png',uv,True)
        ch=node(m,'SeparateXYZ');link(m,roads.outputs[0],ch.inputs[0])
        core,soft,city=ch.outputs
        surface=node(m,'NewGeometry')
        normal=attr(m,'vertical')
        view=surface.outputs['Incoming']
        facing,_=dot(m,normal,view)
        above,self.solar=dot(m,normal,None)
        self.phase=drive(m,0)
        self.twilight=drive(m,0)
        self.strength=drive(m,0)
        self.intensify=drive(m,0)
        dayline=add(m,above,self.twilight)
        sunlit=mapping(m,dayline,-.053,.073)
        dawn=mapping(m,dayline,-.143,.018)
        # The blue shadow of Earth. Mountains and coasts keep the same
        # geographic coordinates through the transition to daylight.
        xy=attr(m,'metres')
        location=madd(m,xy,(.00001,.00001,.00001),(6.,7.,2.))
        hill=texture(m,location,1.49,5.)
        small=texture(m,location,6.3,4.)
        detail=plus(m,.46,frac(m,hill,.53),frac(m,small,.48))
        shade0=blend(m,1.,day.outputs[0],(.041,.071,.156,1),'MULTIPLY')
        blue=blend(m,1.,shade0,(.002,.005,.018,1),'ADD')
        dusk=blend(m,1.,day.outputs[0],(.305,.216,.179,1),'MULTIPLY')
        base=blend(m,dawn,blue,dusk)
        direct=blend(m,1.,day.outputs[0],(1.61,.945,.552,1),'MULTIPLY')
        base=blend(m,sunlit,base,direct)
        base=blend(m,detail,(0,0,0,1),base)
        # Resolve fine terrain and individual lights inside large satellite
        # pixels on the lower part of the ascent. Above 200 km the mask is
        # identically zero. Keep the geographic thalweg fixed throughout.
        close=mapping(m,self.planet.alt,200000,67000)
        grain=texture(m,location,63.2,4.1)
        bed=texture(m,location,369.,3.56)
        mineral=plus(m,frac(m,.57,grain),frac(m,.43,bed))
        local=blend(m,mapping(m,mineral,.33,.66),(.34,.381,.453,1),(1.31,1.26,1.13,1))
        base=blend(m,close,base,local,'MULTIPLY')
        # A cloud field at synoptic and local scales. Broken cloud
        # attenuates roads. Its crests catch sunlight before the floor.
        synoptic=tex(m,IW/'work/ref/clouds.png',geo).outputs[1]
        wind=node(m,'TexNoise',Scale=.39,Roughness=.66,Detail=7.,Distortion=.38)
        link(m,location,wind.inputs['Vector'])
        field=plus(m,frac(m,synoptic,.67),frac(m,wind.outputs['Fac'],.67),frac(m,hill,.179))
        weather=mapping(m,field,.469,.85)
        layer=blend(m,dawn,(.074,.096,.159,1),(.38,.339,.317,1))
        layer=blend(m,sunlit,layer,(1.62,1.15,.76,1))
        base=blend(m,frac(m,.77,weather),base,layer)
        # The river braid and its floodplain lead the scattered lights.
        # Propagation time is measured on the surface, not in image pixels.
        radial=node(m,'VectorMath');radial.operation='LENGTH';link(m,xy,radial.inputs[0])
        r=frac(m,radial.outputs['Value'],.000001)
        delta=op(m,'ABSOLUTE',add(m,r,self.phase),0.)
        wave=mapping(m,delta,.29,.015)
        ignite=mapping(m,add(m,r,self.phase),.15,-.045)
        running=plus(m,.49,frac(m,.49,ignite),frac(m,1.94,wave),self.intensify)
        transmission=product(m,mapping(m,weather,0.,1.,1.,.36),mapping(m,dayline,-.05,.142,1.,.066),mapping(m,facing,.038,.232))
        points=product(m,plus(m,frac(m,core,6.7),frac(m,city,.59)),transmission,running)
        # A warm filament under scattered, individually resolved pinpricks.
        fibres=mapping(m,mineral,.525,.688)
        points=product(m,points,plus(m,1.,frac(m,close,plus(m,-.943,frac(m,fibres,1.54)))))
        haze=product(m,soft,running,transmission,.68,plus(m,1.,frac(m,close,-.53)))
        base=blend(m,haze,base,(1.,.293,.026,1),'ADD')
        base=blend(m,points,base,(1.,.456,.083,1),'ADD')
        # Observer path length increases at grazing angles. Warm scatter
        # stays confined to the dawn side of the limb.
        limb=mapping(m,facing,.337,.018)
        burn=blend(m,dawn,(.032,.09,.216,1),(.698,.357,.193,1))
        base=blend(m,frac(m,.77,limb),base,burn)
        base=blend(m,mapping(m,facing,.079,.009),base,(.231,.507,.872,1),'ADD')
        visible=node(m,'Emission');link(m,base,visible.inputs[0])
        output=m.node_tree.nodes.get('Material Output').inputs[0]
        old=output.links[0].from_socket
        switch=node(m,'MixShader')
        link(m,self.strength,switch.inputs[0]);link(m,old,switch.inputs[1])
        link(m,visible.outputs[0],switch.inputs[2]);link(m,switch.outputs[0],output)
        # Outside the horizon the camera ray misses the Earth. Compute
        # the optical tangent above the limb continuously across the lens.
        w=scene().world
        ray=node(w,'TexCoord').outputs['Generated']
        elev,self.up=dot(w,ray,None)
        self.dip=drive(w,0)
        self.reveal=drive(w,0)
        self.flare=drive(w,0)
        edge=add(w,elev,self.dip)
        dist=node(w,'VectorMath');dist.operation='DISTANCE'
        link(w,ray,dist.inputs[0]);self.sun=dist.inputs[1]
        sep=dist.outputs['Value']
        sky=blend(w,mapping(w,edge,.193,0),(.00079,.0018,.0067,1),(.005,.011,.034,1))
        for width,color in [(.081,(.006,.033,.144,1)),(.037,(.019,.096,.54,1)),(.017,(.086,.416,1.,1)),(.008,(.39,.53,.77,1))]:
            sky=blend(w,mapping(w,edge,width,0),sky,color,'ADD')
        forward=mapping(w,sep,1.05,.016)
        sky=blend(w,product(w,mapping(w,edge,.036,0),forward),sky,(4.1,1.02,.153,1),'ADD')
        for size,c in [(.61,(.086,.017,.007,1)),(.26,(.55,.114,.014,1)),(.135,(1.5,.34,.021,1)),(.059,(6.1,2.74,.394,1)),(.018,(59.,48.,26.,1))]:
            sky=blend(w,frac(w,self.flare,mapping(w,sep,size,.014 if size<.02 else 0)),sky,c,'ADD')
        out=w.node_tree.nodes.get('Background').inputs[0]
        before=out.links[0].from_socket
        link(w,blend(w,self.reveal,before,sky),out)

    def pose(self,f,eye):
        up=eye+[0,0,R]
        h=float(np.linalg.norm(up)-R);up=unit(up)
        dip=np.arccos(R/(R+h))
        self.up.default_value=up
        self.dip.default_value=float(np.sin(dip))
        t=key(f,[(5906,-.101),(6054,-.064),(6111,-.039),(BARS[84],.0002),(6145,.022),(6200,.043),(6390,.071)])[0]
        bearing=.353+.062*ease(6054,6274,f)
        v=np.array([np.sin(bearing),np.cos(bearing),0])
        right=unit(np.cross(v,up));v=unit(np.cross(up,right))
        sun=v*np.cos(t-dip)+up*np.sin(t-dip)
        self.solar.default_value=self.sun.default_value=tuple(sun)
        self.flare.default_value=float(.079+.921*ease(6115,BARS[84],f))
        self.twilight.default_value=float(.142+.039*ease(6020,6260,f))
        self.reveal.default_value=float(ease(40000,156000,h))
        self.strength.default_value=float(ease(10500,93000,h))
        self.phase.default_value=-float(key(f,[(5906,.0),(6033,.38),(6112,1.44),(6170,.157),(6180,0.),(6219,1.12),(6390,3.2)])[0])
        self.intensify.default_value=float(.65*np.exp(-((f-6180)/24)**2))
        return {'altitude_m':h,'sun_above_limb_rad':float(t),'dip_rad':float(dip)}
