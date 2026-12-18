"""At the end of the line. The coordinates of the tip and of the grooves
share one arc-length parameter. The last shot returns to the 5380 set."""
from passage import *
from choice import Inscription
from cast import Person

def basin(x,y):
    # A gently sloping basin between the last bank and the monuments.
    u=y-486
    r=np.hypot(x,u)
    b=.031*(r-4.)+.02*(r-4.)*np.cos(.29*x+.39*u)
    h=terrain(x,y)
    return mix(b*ease(2.,8.,r),h,ease(18.,41.,r))
def tracks():
    # The stranger starts at the broken left springer, then draws an
    # irregular arch and its neighbour around the young crown. Leave gaps
    # at the broken ends and where roots spread over the stone.
    return [
     [(-.426,-.051),(-.433,.077),(-.438,.281),(-.419,.372),(-.374,.461),(-.282,.541),(-.166,.598),(-.095,.612)],
     [(-.097,.555),(-.077,.647),(-.021,.653),(-.026,.598)],
     [(.082,.591),(.158,.605),(.265,.565),(.347,.501),(.407,.398),(.413,.289),(.409,.141),(.408,-.016)],
     [(.491,.025),(.476,.049),(.47,.142),(.463,.296),(.476,.319)],
     [(.346,.243),(.33,.397),(.278,.468),(.168,.529),(.131,.524)],
     [(-.086,.531),(-.225,.489),(-.335,.398),(-.361,.303),(-.368,.156),(-.354,.073)],
     [(-.323,-.118),(-.193,-.068),(-.068,-.011),(-.014,.073),(.001,.181),(-.014,.266),(-.079,.318),(-.143,.322),(-.194,.369)],
     [(-.133,.325),(-.205,.281),(-.269,.302),(-.306,.292)],
     [(-.019,.268),(-.008,.342),(.05,.396),(.07,.456),(.111,.466)],
     [(.041,.387),(.121,.39),(.193,.444)],
     [(.188,.463),(.237,.427),(.293,.403)],
     [(.312,.314),(.243,.331),(.17,.293),(.134,.306),(.071,.246),(.026,.159),(.038,.054),(.108,.009),(.199,-.021),(.253,-.097),(.348,-.112)],
     [(.165,.292),(.188,.352),(.16,.383)],
     [(.257,.242),(.176,.246),(.102,.222),(.045,.183)],
     [(.364,.042),(.256,.071),(.174,.04),(.093,.046),(.035,.076)],
     [(-.31,.188),(-.232,.204),(-.119,.147),(-.05,.134),(-.015,.075)],
     [(-.422,.035),(-.314,.058),(-.235,.022),(-.129,.034),(-.061,.029),(-.009,.069)],
     [(-.342,-.149),(-.241,-.118),(-.107,-.154),(-.054,-.068),(.004,.018),(.013,-.079),(.088,-.107),(.136,-.174)],
     [(.223,-.004),(.308,.003),(.372,-.046),(.469,-.038)]]

def lettering(sand,f):
    T=[(4907,4976),(4981,4991),(4997,5050),(5054,5063),(5067,5075),(5082,5094),(5102,5127),
       (5129,5136),(5140,5152),(5154,5160),(5161,5166),(5169,5194),(5198,5202),(5205,5210),
       (5214,5224),(5231,5243),(5247,5260),(5265,5282),(5286,5293)]
    start=np.array([.16,.293,.022])
    if f<T[0][0]:
        a=ease(4861,4907,f)
        return 0.,mix(start,sand.point(0.),a)+[.071*np.sin(a*np.pi),0,.106*np.sin(a*np.pi)]
    for i,(a,b) in enumerate(T):
        if f<a:
            h=ease(T[i-1][1],a,f)
            t,x,y=sand.splines[i-1]
            return i-1.e-4,mix(np.array([x[-1],y[-1],.0]),sand.point(i),h)+[0,0,.024*np.sin(np.pi*h)]
        if f<b:
            u=(f-a)/(b-a);t=i+.62*u+.38*ease(0,1,u)
            return t,sand.point(t)
    a=ease(5293,5324,f)
    return float(len(T)),mix(sand.point(len(T)),[.472,.36,.023],a)+[0.,0.,.147*np.sin(a*np.pi)]

def stranger(r):
    origin=np.array([.652,.653,0.]);scale=1.056
    angle=2.41;A=rz(angle)
    p=Person(r,5,origin,angle,scale)
    # Relax the trouser folds across the sharply bent knees.

    caps=[sphere('Shoulder of shirt',[0,0,0],[.076,.077,.073],p.cloth,p.root,16) for j in range(2)]
    # Fit the last two joints about a cylindrical grip in hand space.
    o=p.hands[1];q=vertices(o.data)
    x,y,z=q.T.copy();a=ease(.086,.154,-x)
    thumb=ease(-.033,-.053,y)*ease(.113,.094,-x)
    weight=a*(1.-thumb)
    radius=.021+.006*np.sin(-x*204.)
    theta=3.324*weight
    q[:,0]=mix(x,-.079-radius*np.sin(theta),ease(.082,.121,-x))
    q[:,2]=mix(z,-.043+radius*np.cos(theta),ease(.084,.119,-x))
    q[:,2]-=.006*thumb;q[:,0]+=.006*thumb
    update(o,q)
    # The insert resolves the rounded fingertips. Bend the existing
    # finger pads by distance along their axes, retaining the thickness
    # of the skin on both sides of the last two joints.
    shaft=-x
    little=ease(.003,.024,y)
    first=ease(-.024,-.041,y)
    mid=np.interp(shaft,[.079,.095,.105,.115,.125,.137,.155],[-.008,-.013,-.017,-.025,-.031,-.044,-.058])
    mid-=.008*little+.005*first+.004*little*ease(.109,.122,shaft)
    normal=z-mid
    length=(shaft-.079)*1.19-.493*normal
    a=np.clip(length/.0246,-.44,3.61)
    thick=.024+.012*np.tanh(normal/.014)
    live=ease(.073,.101,shaft)*(1.-ease(-.028,-.039,y)*ease(-.031,-.044,z)*ease(.109,.086,shaft))
    pads=q.copy()
    pads[:,0]=mix(x,-.079-thick*np.sin(a),live)
    pads[:,2]=mix(z,-.043+thick*np.cos(a),live)
    pads[:,1]=y-.003*little*live+.003*first*live
    wood=stone('Olive wood',(.118,.041,.016),17,.001)
    bark=stone('Scraped bark',(.471,.251,.116),12.91,.00033)
    stick=obj('The stick',None,p.root)
    a=np.linspace(-.151,.461,53)
    t=np.stack([.0032*np.sin(a*31)*ease(.08,.39,a),a,.0076*np.sin(a*23)*ease(.07,.4,a)],1)
    grid('Stem',sweep(t,.0127+.0013*np.sin(a*41)+.0023*ease(.051,-.041,a),18),wood,stick)
    sphere('Knob',t[0],[.014,.013,.014],wood,stick)
    tip=np.array([.0,.496,0.])
    grid('Point',sweep(np.linspace(t[-1],tip,13),np.linspace(.0127,.00021,13),18),bark,stick)
    band=sphere('End grain',t[-1],[.0118,.0041,.0118],wood,stick,18)
    def pose(f,tip_world):
        insert=4866<=f<5013
        band.hide_render=not insert
        update(p.hands[1],pads if insert else q)
        laugh=ease(4752,4792,f)*ease(4871,4829,f)
        lean=ease(4841,4918,f)*ease(5336,5293,f)
        chuckle=(.031+.123*laugh)*(np.sin(f*.337)+.43*np.sin(f*.52))
        hip=np.array([.0,-.032+.051*lean,.429+.027*lean+.059*chuckle+.006*np.cos(f*.071)])
        for j in (0,1):
            s=2*j-1
            p.leg(j,np.array([.226*s,-.326,0]),np.array([.176*s,.231,.059]),hip+[s*.109,0,0],1.14,-1.132)
        if f>=4719:
            for j in (0,1):
                o=p.parts['Trouser'+str(j)]
                Q=vertices(o.data).reshape(30,24,3)
                for _ in range(4):Q[12:18]=.245*Q[11:17]+.51*Q[12:18]+.245*Q[13:19]
                Q[:,:,2]=np.maximum(-.008,Q[:,:,2]-.021*np.exp(-((np.arange(30)[:,None]-14.5)/3.9)**2))
                update(o,Q)
        tip=(tip_world-origin)@A/scale
        turn=.18+.364*lean*np.clip(tip[0]-.16,-.7,.781)
        roll=-.041+.156*np.clip(tip[0],-.4,.619)*lean
        # Square his shoulders a little over the planted knees. Keep the
        # point pinned to the arc-length score and solve the grip below.
        upright=ease(5017,5052,f)*ease(5241,5214,f)
        R=rz(-turn)@ry(roll-.32*upright)@rx(-.149+.414*laugh-.698*lean+.426*chuckle+.225*upright)
        sh=hip+R@[p.wide*.904,0,.454]
        for j,cap in enumerate(caps):
            cap.hide_render=f<4719
            cap.location=hip+R@[p.wide*.904*(j*2-1),0,.454]
        # Shaft passes through the thumb-index pocket. Its shoulder-end
        # can move along an arc, the point remains in the scored channel.
        v=unit(sh-tip);reach=float(norm(sh-tip)[0])
        D=unit(mix(np.array([-.182+.22*upright,-.191+.22*upright,1.]),v,.311+.649*ease(.805,1.094,reach)))
        X=unit(np.cross(D,[1,0,.082]));Z=np.cross(X,D)
        for i in range(4):
            wr=tip+.496*D-.951*(X*.079-Z*.043)
            D=unit(mix(D,v,ease(.595,.711,norm(wr-sh)[0])*.58))
            X=unit(np.cross(D,[1,0,.082]));Z=np.cross(X,D)
        grip=tip+.496*D
        wrist=grip-.951*(X*.079-Z*.043)
        # Slide his hand along the wood during the long reach to the
        # left jamb. The tip and the grain of the stick stay together.
        for j in range(3):
            over=.007*np.logaddexp(0,(norm(wrist-sh)[0]-.598)/.007)
            wrist+=over*D
        put(stick,grip,np.column_stack([X,-D,-Z]))
        other=hip+R@[-.263,.294,.058]+[.0,.0,.041*laugh]
        other=mix(other,np.array([-.327,.251,.221]),lean)
        glance=ease(5206,5220,f)*ease(5241,5225,f)
        other+=upright*np.array([-.038,-.157,.042])
        p.upper(hip,R,.081+.594*laugh+chuckle-.291*lean-.07*upright+.63*glance,-.332+.176*lean-.23*upright+.11*glance,[
          (other,[-.691,-.49,-.759],[-.249,.421,-.741],[-1,0,.156]),
          (wrist,[.816,-.814,-.132],X,Z)])
        return dict(stranger_laugh=float(laugh),stick_target=tip_world.tolist(),reach=float(norm(sh-wrist)[0]))
    return p,pose

def road_end(c,w,host,line):
    from actors import interp

    m=emissive('Landfall',(1.,.435,.054),3.67)
    pearl=mat('Porcelain roads',(.784,.753,.73),.31,.174,.146)
    def approach(f):
        return key(f,[(4480,6.37,-72.24,21.55),(4500,2.12,-62.64,18.05),(4534,-2.69,-46.08,12.12),
                  (4583,-6.27,-23.67,7.88),(4624,-1.772,-5.41,1.6),(4649,-.381,-.714,.001),(4651,-.381,-.714,.001)])
    ahead=np.linspace(4440,4650,787)
    route=np.array([approach(t) for t in ahead])
    route[:,2]=np.maximum(route[:,2],basin(route[:,0],route[:,1]+486)+.006)
    path=fil('The homeward line',len(route),m,.041)
    ways=[]
    for i in range(-6,7):
        if not i:continue
        y=np.linspace(-91.,.173,487)
        x=(i*1.949+3.589*np.sin(y*.127+1.816*i))*ease(-.628,-39.71,y)
        P=np.c_[x,y,basin(x,y+486)+.03]
        ways.append((fil('Confluence',len(y),pearl,.047),P))
    sled=shell('Warm wind',np.zeros((101,9,3)),m)
    grains=cloud('The falling away of wind',1491,m)
    u,h,v,b,z=np.random.default_rng(1106).random((5,1491))
    def pose(f):
        P=approach(f)
        P[2]=max(P[2],basin(P[0],P[1]+486)+.001)
        tangent=approach(f+.41)-approach(f-.41)
        yaw=-np.arctan2(tangent[0],tangent[1])*ease(4648,4621,f)
        slope=np.arctan2(tangent[2],np.hypot(*tangent[:2]))*ease(4648,4627,f)
        bank=.33*np.sin(.047*f)*ease(4646,4595,f)
        R=rz(yaw)@rx(slope)@ry(bank)
        if f<4649:
            put(w.r.root,P,R)
            start=w.surf(f,slope,bank,ease(4509,4577,f)*ease(4649,4610,f))
        else:
            put(w.r.root,[0,0,0],np.eye(3))
            start=w.home(f)
        d=np.linspace(-1.49,1.41,101)[:,None]
        L=np.linspace(-1.,1.,9)*.162*ease(1.431,.446,d)*ease(-1.51,-.47,d)
        patch=np.stack(np.broadcast_arrays(L,d,-.0006-.3*L**2),2)
        update(sled,patch@R.T+P-[0,0,1.54*ease(4649,4657,f)])
        p=route.copy();p[:,2]-=.041
        p[:,2]=mix(p[:,2],-.11,ease(4647,4691,f))
        t=np.linspace(0,1,221)
        trail=start+np.c_[1.61*t+.289*t*np.sin(16*t-.23*f),-4.5*t,.741*t+.399*t*np.sin(.149*f-13*t)]
        q=mix(trail,resting(start),ease(4612,4671,f))
        q[:,2]=np.maximum(q[:,2],.002+basin(*([q[:,0],q[:,1]+486])))
        strand(line,q)
        shot=key(f,[(4500,5.86,-76.61,24.14,1.836,-59.5,16.31,29.,-.119),
             (4542,3.51,-56.51,17.08,-5.771,-38.74,10.31,29.,.071),
             (4582,-12.11,-33.47,10.91,-8.337,-23.51,8.24,32.,.101),
             (4624,-6.31,-13.53,4.439,-2.884,-4.241,1.977,32.,-.042),
             (4657,.819,-7.821,1.791,-1.253,-.579,.741,34.,.0),
             (4719,2.21,-5.53,.577,-.671,-.24,.582,41.,.0)])
        lens(c,shot[:3],shot[3:6],shot[6],8.,shot[7])
        strength=ease(7.,1.,abs(p[:,1]-P[1]))
        strand(path,p,framing(c,p,842)*ease(4691,4649,f)*ease(f-36,f-8,ahead)*(.814+.521*strength)*ease(1.42,5.58,norm(p-shot[:3]).ravel()))
        for o,V in ways:strand(o,V,framing(c,V,841.)*ease(4678,4607,f)*ease(-.42,-2.71,V[:,1]))
        age=(u+.015*f*(.811+.337*h))%1.
        a=np.interp(f-age*26.,ahead,np.arange(len(ahead))).astype('i')
        Q=route[a]+np.c_[(v-.5)*age*3.47,age*b,age*(1.-age)*z*4.126]
        grains(Q,(.002+.0089*b**3)*ease(4658,4613,f)*np.sin(age*np.pi)*framing(c,Q,832)*ease(1.,4.2,norm(Q-shot[:3]).ravel()))
        return dict(**host(f,np.array([.16,.293,.022])),clearance=float(P[2]-basin(P[0],P[1]+486)))
    return pose
def resting(start):
    end=np.array([1.78,.126,.002])
    s=np.linspace(0,1,221);q=mix(start,end,s[:,None])
    q[:,0]+=.024*np.sin(3*TAU*s)*np.sin(np.pi*s)
    q[:,1]-=.092*np.sin(np.pi*s)+.014*np.sin(TAU*2*s)
    q[:,2]=.002+np.maximum(0,start[2]-.002)*np.maximum(0,1-2.3*s)**2
    return q

def audience(c,which):
    w=Woman();w.d.walk(w.cache,9)
    # The cloth fitting pose carries a walk translation. Both knees must
    # stay at the landing marks all the way into the H3 bow.
    put(w.r.root,[0,0,0],np.eye(3))
    actor,host=stranger(w.r)
    line=fil('Thread',221,silk(),.0055)
    sky();pyramids=stone_hills(486)
    lamp=light('Light at the saddle','AREA',(-2.18,5.62,2.826),644,(1.,.458,.196),4.17,(0,0,.251))
    D.objects['Eastern sky'].rotation_euler=(-Vector((-.196,1.,.231))).to_track_quat('-Z','Y').to_euler()
    x=np.r_[-np.geomspace(18.24,261,151)[::-1],np.linspace(-18,18,243),np.geomspace(18.24,261,151)]
    y=np.r_[np.linspace(-108,17,517),np.geomspace(17.31,242,171)]
    x,y=np.meshgrid(x,y)
    h=basin(x,y+486)
    if which=='arrive':
        m=sand_light(True)
        shell('On the lee side',np.stack([x,y,h],2),m)
        rim(w.r.root,.69)
        old=[(l,l.data.energy) for l in w.r.root.children if l.type=='LIGHT']
        # Light from the wind subsides as the fine surface of the map
        # comes into focus. Meet the first bridge frame in the same sand.
        a=drive(m,0.)
        end=m.node_tree.nodes['Material Output'].inputs['Surface']
        source=end.links[0].from_socket
        tc=node(m,'TexCoord').outputs['Object']
        dye=texture(m,tc,9.61,4);color=np.array([.384,.214,.146])
        sand=node(m,'BsdfPrincipled')
        sand.inputs['Roughness'].default_value=.89
        link(m,ramp(m,dye,[(.17,color*.58),(.78,color*1.22)]),sand.inputs['Base Color'])
        bump=node(m,'Bump',Strength=.494,Distance=.00129)
        link(m,texture(m,tc,351.,1.73),bump.inputs['Height'])
        link(m,bump.outputs['Normal'],sand.inputs['Normal'])
        fade=node(m,'MixShader')
        link(m,a,fade.inputs[0]);link(m,source,fade.inputs[1]);link(m,sand.outputs[0],fade.inputs[2])
        link(m,fade.outputs[0],end)
        arrive=road_end(c,w,host,line)
        def settle(f):
            u=float(ease(4654,4718,f));a.default_value=u
            for l,watt in old:l.data.energy=watt*(1-u)
            return arrive(f)
        return settle
    return revelation(c,w,host,line,actor,pyramids,x,y,h,lamp)

def home_sand(m,bs):
    # Local branch of the 5380 material before the first pulse.
    xy=node(m,'TexCoord').outputs['Object']
    alt=drive(m,4.0)
    l=node(m,'VectorMath');l.operation='LENGTH';link(m,xy,l.inputs[0])
    dis=op(m,'MAXIMUM',l.outputs['Value'],alt)
    dust=texture(m,xy,307,1.5);grain=texture(m,xy,6.4,3.1)
    ground=ramp(m,grain,[(.12,(.151,.085,.067)),(.81,(.448,.31,.194))])
    hill=ramp(m,texture(m,xy,.43,3.5),[(.14,(.129,.068,.063)),(.87,(.51,.28,.154))])
    dry=blend(m,mapping(m,dis,3,52),ground,hill)
    link(m,dry,bs.inputs[0]);bs.inputs['Roughness'].default_value=.85
    bump=node(m,'Bump',Strength=.31,Distance=.0016)
    link(m,frac(m,mapping(m,dis,7,1),dust),bump.inputs['Height'])
    link(m,bump.outputs['Normal'],bs.inputs['Normal'])
    return alt

def disappear(actor):
    # Release his outline with the same fine wind that cleared the glass.
    materials={m for ob in actor.root.children_recursive if ob.data and hasattr(ob.data,'materials') for m in ob.data.materials}
    materials.update([actor.pants,actor.cloth,actor.scarf,actor.skin,actor.hair])
    state=[]
    for m in materials:
        socket=m.node_tree.nodes['Material Output'].inputs['Surface']
        orig=socket.links[0].from_socket
        ctl=drive(m,0.);state.append(ctl)
        xyz=node(m,'NewGeometry').outputs['Position']
        z=node(m,'SeparateXYZ');link(m,xyz,z.inputs[0])
        grain=texture(m,xyz,34,1.71)
        t=add(m,add(m,frac(m,z.outputs[2],.421),frac(m,grain,.493)),ctl)
        a=mapping(m,t,.912,1.086)
        shader=node(m,'MixShader')
        link(m,a,shader.inputs[0]);link(m,orig,shader.inputs[1]);link(m,node(m,'BsdfTransparent').outputs[0],shader.inputs[2])
        link(m,shader.outputs[0],socket)
    def pose(f):
        for v in state:v.default_value=1.341*ease(5331,5358,f)
        for ob in actor.root.children_recursive:ob.hide_render=f>=5358
    return pose
def revelation(c,w,host,line,actor,pyramids,x,y,h,lamp):
    from portico import church
    extent=(-.578,.584,-.258,.713)
    sand=Inscription('Map',tracks(),extent,.0162,(.384,.214,.146),4.8)
    m=sand.m;old=shade(m)
    # Use the same wind field in metres on the scored mesh and all four
    # apron meshes. The only local displacement left is the actual cut.
    ripple=drive(m,0.)
    xy=node(m,'NewGeometry').outputs['Position']
    split=node(m,'SeparateXYZ');link(m,xy,split.inputs[0])
    xw,yw=split.outputs[0],split.outputs[1]
    phase=add(m,frac(m,24.,xw),frac(m,53.,yw))
    phase=add(m,phase,frac(m,texture(m,xy,3.9,2.3),4.5))
    wind=op(m,'SINE',phase,0.)
    amplitude=mapping(m,texture(m,xy,1.38,2.),.18,.76,.13,.54)
    bump=old.inputs['Normal'].links[0].from_node
    grit=bump.inputs['Height'].links[0].from_socket
    link(m,add(m,grit,frac(m,ripple,frac(m,wind,amplitude))),bump.inputs['Height'])
    local=sand.base.copy()
    alt=home_sand(m,floor:=node(m,'BsdfPrincipled'))
    dissolve=drive(m,0.);surf=node(m,'MixShader')
    link(m,dissolve,surf.inputs[0]);link(m,old.outputs[0],surf.inputs[1]);link(m,floor.outputs[0],surf.inputs[2])
    link(m,surf.outputs[0],m.node_tree.nodes['Material Output'].inputs['Surface'])
    # Extend the near floor to a precise rectangular join around the drawing.
    a,b,e,g=extent
    X=np.r_[x[0][x[0]<a],a,b,x[0][x[0]>b]]
    Y=np.r_[y[:,0][y[:,0]<e],e,g,y[:,0][y[:,0]>g]]
    land=[]
    for xx,yy in [(X,Y[Y<=e]),(X,Y[Y>=g]),(X[X<=a],Y[(Y>=e)&(Y<=g)]),(X[X>=b],Y[(Y>=e)&(Y<=g)])]:
        u,v=np.meshgrid(xx,yy)
        z=basin(u,v+486.)
        P=np.stack([u,v,z],2)
        land.append(shell('Sand outside the drawing',P,m))
    # Match the elevation and noise coordinates of the return shot,
    # limited to the ground inside its local field of view.
    x,y=np.meshgrid(np.r_[-np.geomspace(33.5,271.,103)[::-1],np.linspace(-33,33,337),np.geomspace(33.5,271.,103)],np.r_[np.linspace(-16,66,381),np.geomspace(66.5,412.,143)])
    r=np.hypot(x,y)
    h=0.
    for s in (1.2,6.8,38):
        h+=s*ease(1.4*s,6*s,r)*ease(90*s,25*s,r)*(.066*np.sin(x/s+1.33*np.sin(y/s))+.057*np.sin(.65*x/s+1.8*y/s)+.041*np.cos(.5*x/s-.41*y/s))
    h*=ease(2.,7.,r)
    last=shell('Sand under the arches',np.stack([x,y,h],2),m)
    church()
    pieces=[o for o in scene().objects if o.name.startswith('Travertine')]
    # The overhead angle resolves his curls. Carry them on his pivot
    # and retain his profile against the sliver of sky.
    rng0=np.random.default_rng(727)
    fibres=[]
    for o in actor.pivot.children:
        if not o.name.startswith('Loose curl'):continue
        a=rng0.random((171,1))*TAU
        b=np.arccos(rng0.random((171,1))*2.-1.)
        t=np.linspace(0,1,12)[None,:];L=a+5.9*t
        radius=.030+.0049*np.sin(t*np.pi)+.0012*np.cos(3*L)
        p=b+.261*t+.113*np.cos(L)
        th=a+.24*np.sin(L)
        fibres.append(np.array(o.location)+np.stack([np.sin(p)*np.cos(th),np.sin(p)*np.sin(th),np.cos(p)],2)*radius[:,:,None])
    a=rng0.random((2701,1))*TAU
    b=rng0.random((2701,1))*(1.611-.655*np.sin(a))
    t=np.linspace(0,1,12)[None,:]
    th=a+.19*t+.071*np.sin(7*t)
    ph=b+.21*t+.076*np.cos(7*t)
    q=np.stack([.124*np.cos(th)*np.sin(ph),-.012+.134*np.sin(th)*np.sin(ph),.013+.149*np.cos(ph)],2)
    fibres.append(q)
    haircurves('Short curls',np.vstack(fibres),(.0003+.0013*np.sin(t*np.pi)),actor.hair,actor.pivot)
    tc=node(actor.hair,'TexCoord').outputs['Object']
    emboss(actor.hair,texture(actor.hair,tc,127,2),.39,.0027)
    vanish=disappear(actor)
    day=scene().world.node_tree.nodes['Background'].inputs[0]
    env=day.links[0].from_socket
    night=drive(scene().world,0.)
    link(scene().world,blend(scene().world,night,env,(.113,.073,.125,1)),day)
    oldsun=D.objects['Eastern sky'];oldfill=D.objects['Reflected blue']
    sun=light('Breaking day','SUN',(.245,.97,-.057),1.1,(1,.48,.176),.038)
    fill=light('Sky vault','SUN',(-.31,-.55,1),.54,(.436,.615,1),.65)
    soft=light('Return · softbox','AREA',(.3,-2.31,1.68),8,(1,.639,.412),2.65,(0,-.5,.48))
    rimlight=light('Gold through the leaves','AREA',(.91,.91,1.71),46,(1,.618,.268),1.16,(0,-.32,.36))
    until=light('Light held in the sand','POINT',(.01,-.047,.153),.09,(1,.39,.095),.12)
    spark=light('The dream','POINT',(.0,.136,.237),0.,(1,.389,.076),.21)
    dust=cloud('Sand pushed by the stick',361,mat('Wet ochre',(.291,.154,.081)))
    pollen=cloud('Seeds of light',681,emissive('Her way home',(1,.439,.067),4.51))
    rng=np.random.default_rng(307)
    aa,bb,cc,dd=rng.random((4,361))
    ii,jj,kk,ll,mm=rng.random((5,681))
    trace=sand.sample(ii*len(sand.splines))
    # The lens looks just off vertical so its up-vector stays continuous.
    shots=[(4719,2.21,-5.53,.577,-.671,-.24,.582,41.,7.9),
       (4778,2.92,-4.88,.492,-.597,-.214,.646,42.,6.5),
       (4812,3.74,-4.265,.476,-.518,-.351,.557,43.,6.5),
       (4854,3.892,-3.41,.512,-.362,-.406,.507,42.,6.5),
       (4865,3.81,-3.33,.52,-.312,-.382,.479,42.,6.4)]
    # Reverse angle from the near springer, clear of his resting arm.
    writing=[(4866,-1.638,-.153,1.242,.021,.522,.323,45.,7.4),
       (4898,-1.503,.019,.966,-.173,.297,.198,36.,7.8),
       (4933,-1.349,.059,.756,-.283,.356,.195,31.,7.8),
       (4957,-1.24,.133,.739,-.243,.541,.252,34.,7.9),
       (4982,-1.107,.172,.813,-.091,.642,.263,36.,7.9),
       (5012,-.797,-.039,1.119,.043,.591,.226,37.,8.8),
       (5028,-.521,.019,1.496,-.229,.396,.093,41.,8.6),
       (5059,-.458,.307,1.933,-.476,.413,.052,40.,8.1),
       (5113,-.499,.153,2.668,-.509,.216,0.,41.,9.3),
       (5171,-.576,.139,2.973,-.582,.181,0.,42.,9.3),
       (5203,-.611,.092,3.043,-.618,.169,.04,41.,9.3),
       (5230,.51,-1.716,3.221,-.476,-.047,.193,39.,7.3),
       (5257,2.642,-3.66,1.053,-.517,-.411,.501,39.,6.3),
       (5277,2.97,-3.761,1.034,-.509,-.363,.487,39.,6.1),
       (5306,3.58,-4.213,.991,-.546,-.486,.46,41.,6.47)]
    # On the downbeat the score in the sand takes over the frame.
    ignition=[(5307,-.292,.225,2.039,-.295,.292,.014,38.,8.9),
       (5325,-.296,.22,2.049,-.298,.302,.012,38.,9.4),
       (5338,-.496,.223,2.311,-.502,.318,.026,37.,8.4),
       (5348,-.04,-.878,3.048,-.587,-.097,.092,36.,7.6),
       (5361,1.11,-2.526,2.861,-.433,-.541,.214,36.,5.8),
       (5373,1.861,-3.552,1.714,-.256,-.694,.453,36.5,4.36),
       (5380,1.82,-3.43,1.42,-.24,-.68,.411,36.,3.91),
       (5416,1.29,-2.45,.971,-.141,-.56,.201,33.,3.91)]
    def pose(f):
        s=key(f,shots if f<4866 else writing if f<5307 else ignition)
        lens(c,s[:3],s[3:6],s[6],s[7])
        clearance=key(f,[(4719,0.),(4822,.017),(4856,.02),(4865,.019),(4866,.055),(4927,.031),(4980,.0),(5018,.039),(5056,.0),(5200,.0),(5226,.078),(5261,.035),(5288,.053),(5306,.042),(5307,.032),(5324,.021),(5339,.062),(5346,.142),(5352,.123),(5367,.023),(5376,0.)])[0]
        # Pan just wide of the left cuff as she comes back into view.
        cuff=ease(5316,5327,f)*ease(5336,5327,f)+ease(5337,5341,f)*ease(5347,5341,f)
        c.data.shift_x=float(-clearance-.027*cuff)
        c.data.shift_y=float(.013*cuff+.059*ease(5347,5360,f)*ease(5379,5363,f))
        # Offset the lens towards his drawing hand. A rising vertical
        # gate keeps the near edge below the frame until the two-shot.
        insert=ease(5013,5056,f)*ease(5230,5205,f)
        if insert:
            x0,y0,h0,centre,optic=key(f,[
                (5013,-.79,.10,1.52,-.14,36.),
                (5056,-.82,.305,2.13,-.074,40.),
                (5104,-.89,.256,2.38,-.194,42.),
                (5175,-.934,.271,2.47,-.195,43.),
                (5205,-.948,.290,2.52,-.207,43.),
                (5230,-.53,-.36,2.96,-.431,40.)])
            oldrot=c.rotation_euler.to_quaternion()
            eye=np.array([x0,y0,h0])
            axis=Vector((0.,.035,-h0)).to_track_quat('-Z','Y')
            c.location=mix(s[:3],eye,insert)
            c.rotation_euler=oldrot.slerp(axis,float(insert)).to_euler()
            c.data.lens=float(mix(s[6],optic,insert))
            c.data.shift_x=float(mix(c.data.shift_x,(centre-x0)*optic/(36*h0),insert))
            c.data.shift_x-=float(.083*ease(5037,5052,f)*ease(5085,5055,f)+.050*ease(5206,5219,f)*ease(5229,5221,f))
            c.data.dof.focus_distance=float(mix(c.data.dof.focus_distance,np.hypot(h0-.056,centre-x0),insert))
        w0=ease(5333,5369,f)
        u,tip=lettering(sand,f)
        if f<5358:
            state=host(f,tip)
        else:state={}
        vanish(f)
        start=w.home(f)
        cord0=resting(start)
        cord0[:,1]-=.277*ease(4825,4961,f)*ease(5373,5355,f)*np.sin(np.pi*np.linspace(0,1,221))**1.44
        strand(line,cord0)
        line.data.bevel_depth=float(mix(.0055,.00212,w0))
        # Focus on the working hand and then rack to the drawing.
        if 4906<=f<5043:
            wt=ease(4906,4937,f)*ease(5043,5013,f)
            c.data.dof.focus_distance=float(mix(c.data.dof.focus_distance,norm(s[:3]-tip-[0,0,.184])[0],wt))
        ignite=(.0 if f<5307 else ease(5304,5314,f))*ease(5367,5343,f)
        fire=ignite*ease(-.036,.111,(f-5307)*.051+.133-np.hypot(sand.P[:,:,0],sand.P[:,:,1]+.092))
        field=float(4866<=f<=5240)*ease(5241,5226,f)
        ripple.default_value=float(field)
        sand.base=local*(1.-field)
        sand.pose(u,fire)
        if f>5341:
            sand.P[:,:,2]*=ease(5364,5341,f)
            update(sand.o,sand.P)
        d=norm(s[:3])[0]
        alt.default_value=float(d)
        dissolve.default_value=float(ease(5344,5364,f))
        night.default_value=float(w0)
        # Change sets while looking vertically down at the common ground.
        for ob in pieces:ob.hide_render=f<5342
        for ob in pyramids+land:ob.hide_render=f>=5365
        sand.o.hide_render=f>=5365;last.hide_render=f<5365
        for ob,power in [(oldsun,6.03),(oldfill,.437),(lamp,644)]:
            ob.data.energy=float(power*(1.-w0))
        for ob,power in [(sun,1.1),(fill,.54),(soft,8.),(rimlight,46.),(until,.09)]:
            ob.data.energy=float(power*w0)
        spark.data.energy=float(2.83*ignite)
        # Throw a handful of the displaced lip just past the point.
        q=(aa+.071*f)%1.
        side=TAU*bb
        P=tip+np.stack([np.sin(side)*(.013+q*.057),np.cos(side)*(.013+q*.041),q*(1.-q)*cc*.111],-1)
        dust(P,(.00057+dd*.0013)*np.sin(np.pi*q)*ease(.016,.003,tip[2])*ease(4906,4912,f)*ease(5294,5290,f))
        age=np.clip((f-5307-20*jj)/37.,0.,1.)
        pts=trace+np.c_[.31*age**2*(kk-.7),age*.214*(ll-.123),.004+age**1.4*(mm**2*.49+.141)]
        pollen(pts,np.sin(age*np.pi)*(.0013+.0029*ll))
        return dict(stroke=float(u),lit=float(ignite),hand=start.tolist(),**state)
    return pose
