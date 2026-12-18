"""Roofless east bay. Sand settles around the actual dressed contact surfaces."""
from craft import *

def drift(knee):
    m=mat('Pale drift · feldspar',(.35,.22,.12),.88)
    co=node(m,'TexCoord').outputs['Object']
    dye=texture(m,co,7.3,4)
    dust=texture(m,co,463,1.2)
    tint=ramp(m,dye,[(.17,(.118,.093,.117)),(.79,(.328,.276,.258))])
    speck=ramp(m,dust,[(.18,(.47,.37,.31)),(.49,(.88,.81,.74)),(.81,(1.5,1.34,1.29))])
    mix0=node(m,'MixRGB');mix0.blend_type='MULTIPLY';mix0.inputs[0].default_value=.74
    link(m,tint,mix0.inputs[1]);link(m,speck,mix0.inputs[2])
    pressed=node(m,'Attribute');pressed.attribute_name='loose grains'
    loose=node(m,'MixRGB');loose.blend_type='MULTIPLY'
    link(m,pressed.outputs['Fac'],loose.inputs[0])
    link(m,mix0.outputs[0],loose.inputs[1])
    loose.inputs[2].default_value=(1.62,1.55,1.47,1)
    link(m,loose.outputs[0],shade(m).inputs['Base Color'])
    emboss(m,dust,.39,.00074)
    # Sand drifts inward from the nave and piles up on either side of the roots.
    # Continue the sand past the near corners of the wider dolly shot.
    corner=np.array([1.25,1.0])
    belt=.016*np.arange(1,56)
    x,y=np.meshgrid(np.r_[-1.25-belt[::-1],np.linspace(-1.25,1.25,626),1.25+belt],
                    np.r_[-1.-belt[::-1],np.linspace(-1.,1.2,551)])
    origin=len(belt)
    r=np.hypot((x+.09)/.608,(y+.12)/.32)+.038*np.sin(11*x+6*y)+.023*np.sin(23*y-16*x)
    crest=np.exp(-((r-1.10)/.28)**2)
    z=.012+crest*(.035+.019*np.sin(7*x+2*y)+.005*np.cos(27*y+9*x))
    z+=.050*np.exp(-((x+.54)**2+(y-.13)**2)/.056)
    z+=ease(.46,1.55,r)*(.006*np.cos(21*x+17*y)+.010*np.sin(8*x-23*y)+.024*np.sin(10*x+5*y))
    z+=.0023*np.sin(127*y+22*x+2*np.sin(19*x)+np.sin(33*y-13*x))*ease(.85,1.25,r)
    z+=.007*np.cos(9*x-5*y)+.017*np.exp(-((x+.438)**2+(y+.102)**2)/.018)
    z+=.017*ease(.21,.54,y)
    z-=.039*ease(.60,1.08,y)
    # Form a shallow pressure hollow from the evaluated contact points of
    # the resting pose. Hold this bed fixed as the upper chest breathes.
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    cap=np.full_like(x,.18)
    for o in D.objects['Dreamer'].children_recursive:
        if o.type!='MESH':continue
        ev=o.evaluated_get(dg);me=ev.to_mesh()
        M=np.array(o.matrix_world);p=vertices(me)@M[:3,:3].T+M[:3,3]
        ev.to_mesh_clear()
        p=p[p[:,2]<.08]
        if not len(p):continue
        ij=origin+np.rint((p[:,:2]+corner)*250).astype(int)
        np.minimum.at(cap,(ij[:,1],ij[:,0]),p[:,2])
    for j in range(24):
        for ax in [0,1]:cap=np.minimum(cap,np.minimum(np.roll(cap,1,ax),np.roll(cap,-1,ax))+.00178)
    z-=.020*np.exp(-((x-.28)**2+(y+.358)**2)/.023)
    # A shallow bowl under the kneecap. The displaced sand collects just
    # outside the compression edge. Keep a trough beyond the leg.
    k=np.hypot((x-knee[0]-.008)/.065,(y-knee[1])/.050)
    lip=np.exp(-((k-1.27)/.34)**2)
    z+=.012*np.exp(-.46*k*k)+.010*lip
    z-=.010*np.exp(-((x-.133)**2/.031+(y+.30)**2/.0085))
    z+=.008*np.exp(-((x-.218)**2/.013+(y+.19)**2/.0055))
    # Support the cupped palm up to the cheek. The sleeve edge is
    # lower than the palm and takes a correspondingly deeper impression.
    pillow=np.exp(-((x+.318)**2+(y+.177)**2)/.0014)
    z+=.026*pillow
    z=np.minimum(z,cap-.00025)
    for j in range(12):
        for ax in [0,1]:
            z[2:-2,2:-2]=(.5*z+.25*(np.roll(z,1,ax)+np.roll(z,-1,ax)))[2:-2,2:-2]
    # The yielding sand stays in contact under the heel of her palm,
    # even where the rolled cuff presses its own deeper groove.
    z+=.004*pillow
    z=np.minimum(z,cap+.00060)
    z+=.0008*np.exp(-((x-.06)**2+(y-.036)**2)/.016)
    bed=grid('Blown sand bed',np.stack([x,y,z],2),m,wrap=False)
    dust=bed.data.attributes.new('loose grains','FLOAT','POINT')
    scuff=.72*lip+.24*np.exp(-1.1*k*k)
    dust.data.foreach_set('value',scuff.astype('f').ravel())
    def altitude(x,y):return z[origin+round((y+1.)*250),origin+round((x+1.25)*250)]
    return altitude

def bough(alt,trail,leaf):
    rng=np.random.default_rng(731)
    bark=mat('Sycamore · shedding bark',(.27,.162,.075),.86)
    co=node(bark,'TexCoord').outputs['Object']
    scale=node(bark,'VectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1,1,.6)
    link(bark,co,scale.inputs[0])
    field=texture(bark,scale.outputs[0],17,3.2)
    link(bark,ramp(bark,field,[(.18,(.054,.040,.025)),(.38,(.111,.072,.047)),(.41,(.21,.161,.095)),(.572,(.243,.186,.128)),(.60,(.376,.314,.204)),(.8,(.498,.419,.28))]),shade(bark).inputs['Base Color'])
    emboss(bark,texture(bark,co,126),.48,.0047)
    tree=[[-.561,.114,-.048,.161],[-.557,.116,.09,.119],[-.559,.132,.20,.071],[-.566,.15,.35,.056],[-.548,.18,.47,.053],[-.496,.19,.78,.042],[-.447,.24,1.19,.033],[-.52,.28,1.88,.012],[-.625,.35,2.42,.003]]
    trail('Young sycamore',tree,bark,(0,1,0))
    # Root flares run under, then around, the small hollow. The exposed
    # knuckles break the rim of the drift at irregular intervals.
    roots=[
      [(-.558,.117,.191,.065),(-.47,.174,.072,.062),(-.281,.214,.046,.047),(-.081,.209,.048,.033),(.116,.229,.008,.024),(.219,.203,.007,.026),(.324,.144,.046,.032),(.455,.012,.052,.029),(.478,-.165,.043,.025),(.415,-.294,.027,.017),(.29,-.377,.017,.009),(.23,-.383,-.006,.002)],
      [(-.566,.125,.18,.057),(-.625,.019,.065,.057),(-.648,-.132,.047,.046),(-.586,-.255,.041,.036),(-.464,-.332,.044,.029),(-.371,-.394,.04,.021),(-.207,-.421,.022,.019),(-.104,-.439,.008,.012),(.026,-.434,-.014,.003)],
      [(-.561,.11,.13,.054),(-.718,.12,.039,.044),(-.828,.012,.028,.028),(-.936,-.221,.023,.017),(-1.15,-.325,-.02,.003)],
      [(-.548,.13,.13,.056),(-.493,.312,.037,.041),(-.31,.49,.033,.024),(-.153,.76,-.026,.003)],
      [(-.622,-.197,.045,.023),(-.682,-.266,.046,.02),(-.74,-.367,.021,.012),(-.814,-.462,-.014,.003)],
      [(.319,.128,.047,.021),(.432,.162,.047,.02),(.559,.111,.049,.016),(.81,.022,-.007,.002)],
      [(.479,-.16,.041,.017),(.536,-.215,.034,.014),(.608,-.266,.012,.004)],
      [(-.551,-.286,.042,.017),(-.52,-.392,.032,.013),(-.42,-.517,.004,.002)]]
    for i,rt in enumerate(roots):
        for j,(x,y,z,r) in enumerate(rt):
            if j and z>0:
                rt[j]=(x,y,.34*z+.66*alt(x,y)-.004,r)
        trail('Plane · embracing root',rt,bark)
    greens=[mat('Plane · young leaves',c,.77,.17) for c in [(.055,.133,.068),(.15,.215,.092),(.11,.203,.069),(.27,.247,.08)]]
    branches=[
      [(-.562,.15,.331,.041),(-.45,.136,.395,.032),(-.339,.11,.434,.025),(-.209,.125,.446,.018),(-.07,.112,.479,.014),(.092,.149,.508,.007),(.33,.182,.56,.002)],
      [(-.36,.11,.427,.018),(-.275,.094,.524,.012),(-.19,.042,.59,.008),(.014,-.06,.656,.002)],
      [(-.54,.15,.404,.033),(-.67,.118,.444,.024),(-.811,.137,.512,.015),(-.95,.03,.541,.002)],
      [(-.102,.124,.47,.012),(.016,.092,.436,.009),(.116,.089,.43,.006),(.248,.131,.484,.002)]]
    for br in branches:
        trail('Low fork',br,bark,(0,1,0))
        points=catmull(br,5)
        for k,(X,Y,Z,t) in enumerate(points[3::3]):
            p=[X+rng.uniform(-.044,.049),Y+rng.uniform(-.075,.085),Z+rng.uniform(-.062,.038)]
            trail('Twig',[[X,Y,Z,.0041],[*p,.00085]],bark,(0,1,0))
            for j in range(4):leaf('Young leaf',p,rz(1.6*j+.6*k)@ry(.31+.29*j),rng.uniform(.042,.087),rng.choice(greens))
    browns=[mat('Fallen plane leaf',c,.85) for c in ((.25,.093,.022),(.415,.197,.038),(.243,.147,.066))]
    for x,y,size in [(-.398,-.289,.036),(-.328,-.338,.022),(.235,-.386,.022),(.34,-.233,.033),(.44,-.329,.021),(.263,.052,.032),(-.358,.142,.025),(.565,-.178,.037),(-.218,-.494,.028),(.07,-.42,.015)]:
        dx=(alt(x+.012,y)-alt(x-.012,y))/.024;dy=(alt(x,y+.012)-alt(x,y-.012))/.024
        first=set(scene().objects)
        leaf('Shed leaf',(x,y,alt(x,y)+.0001),ry(-np.arctan(dx))@rx(np.arctan(dy))@rz(rng.uniform(0,TAU)),size,rng.choice(browns))

        o=(set(scene().objects)-first).pop()
        P=vertices(o.data)
        P[:,2]=[alt(xx,yy)+.00016+.0036*(np.hypot(xx-x,yy-y)/size)**2+.0017*np.sin((xx-x)*95)*np.sin((yy-y)*83) for xx,yy,_ in P]
        update(o,P)
