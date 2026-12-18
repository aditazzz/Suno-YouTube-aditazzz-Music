"""The tunnel is built around a continuous, banked road. X right, Y down-course."""
from actors import *
from planet import frac,add,drive
from ride_path import distance,track,frame,along,bank,view,taper,sap_radii,print_rim
def grain_mat(kind):
    soil=kind==0
    m=mat('Soil · exposed loam' if soil else 'Fissured plane · sapwood',(.153,.087,.033),.904)
    b=shade(m)
    a=node(m,'Attribute');a.attribute_name='fibre'
    coords=a.outputs['Vector']
    pos=node(m,'TexCoord').outputs['Object']
    # Warp around knots in all three axes. Tangential fissures die out
    # under shallower flakes of plane bark. Avoid stretching the grit.
    warp=node(m,'TexNoise',Scale=1.136,Detail=3.8,Roughness=.617,Distortion=.32)
    link(m,pos,warp.inputs['Vector'])
    v=node(m,'VectorMath');v.operation='SCALE'
    link(m,warp.outputs['Color'],v.inputs[0]);v.inputs['Scale'].default_value=.38 if soil else .857
    summed=node(m,'VectorMath');summed.operation='ADD'
    link(m,coords,summed.inputs[0]);link(m,v.outputs[0],summed.inputs[1])
    uv=summed.outputs[0]
    coarse=texture(m,uv,1.163,4.7)
    fine=texture(m,uv,5.68,3.1)
    speck=texture(m,pos,25.,2.64)
    field=add(m,frac(m,coarse,.574),add(m,frac(m,fine,.266),frac(m,speck,.16)))
    palette=[(.141,(.016,.009,.012)),(.402,(.057,.039,.037)),(.491,(.113,.081,.057)),(.665,(.24,.129,.068)),(.834,(.331,.218,.107))] if soil else [(.139,(.012,.007,.006)),(.393,(.055,.022,.013)),(.461,(.154,.062,.025)),(.58,(.197,.114,.068)),(.594,(.281,.177,.119)),(.7,(.219,.119,.068)),(.87,(.465,.307,.134))]
    color=ramp(m,field,palette)
    if soil:
        emboss(m,add(m,field,frac(m,speck,.51)),.83,.121)
    else:
        # Fine sunken seams in the curled outer layer, superimposed on
        # the underlying grain. The vein light dies below intact bark.
        mosaic=node(m,'TexVoronoi',Scale=1.36)
        mosaic.feature='DISTANCE_TO_EDGE'
        link(m,uv,mosaic.inputs['Vector'])
        crack=mapping(m,mosaic.outputs['Distance'],.014,.093)
        flake=mapping(m,warp.outputs['Fac'],.325,.62,.11,.83)
        intact=add(m,1.,frac(m,frac(m,add(m,1.,frac(m,crack,-1)),flake),-.976))
        shade0=blend(m,mapping(m,coarse,.411,.534),(.035,.015,.009,1),color)
        color=blend(m,intact,(.013,.006,.005,1),shade0)
        color=blend(m,mapping(m,field,.525,.622,0,.54),color,(.377,.279,.19,1))
        height=add(m,frac(m,field,1.4),add(m,frac(m,speck,.23),frac(m,intact,.6)))
        emboss(m,height,.84,.092)
    link(m,color,b.inputs['Base Color'])
    if not soil:
        g=node(m,'Attribute');g.attribute_name='sap'
        vein=frac(m,mapping(m,coarse,.508,.54),mapping(m,coarse,.568,.552))
        b.inputs['Emission Color'].default_value=(1,.402,.046,1)
        link(m,frac(m,vein,g.outputs['Fac']),b.inputs['Emission Strength'])
        m.cycles.emission_sampling='NONE'
    return m
def skin(P,coords,m,name,sap=None,inside=False):
    o=grid(name,P,m,rev=inside)
    v=o.data.attributes.new('fibre','FLOAT_VECTOR','POINT')
    v.data.foreach_set('vector',np.ascontiguousarray(coords,'f').ravel())
    if sap is not None:
        v=o.data.attributes.new('sap','FLOAT','POINT');v.data.foreach_set('value',np.array(sap,'f').ravel())
    return o
class Cavern:
    def __init__(self):
        rng=np.random.default_rng(572)
        soil=grain_mat(0);bark=grain_mat(1)
        fibre=mat('Capillary hairs',(.337,.227,.13),.815,.218)
        fibre_rng=np.random.default_rng(1482);feed=[];tendrils=[]
        vein=emissive('Rising sap',(1,.463,.064),2.71)
        a=(TAU/116)*np.arange(116)[None,:];s=np.linspace(-2,328,761)[:,None]
        vault=7+np.sin(.31*s+3*a)+.94*np.sin(.16*s-5*a)+.24*np.sin(18*a+s*1.07)+rng.normal(0,.083,(len(s),116))
        blue=ease(125,147,s)*ease(210,181,s)
        P=along(s,vault*np.cos(a),1.7+vault*np.sin(a)*(1+1.47*blue))
        skin(P,P*[.91,.44,1.81],soil,'Loam and strata')
        # Composite all trees into one indexed mesh. Grain follows their length.
        pos=[];uv=[];sap=[];faces=[];filaments=[];hairs=[];offset=0
        def woody(line,r,tint,detail=34,forks=True):
            nonlocal offset
            if forks:
                # Continue primary roots into the soil at both ends.
                def bury(p):
                    mid=track(p[1])+[0,0,1.45]
                    delta=p-mid;delta[1]=0
                    return mid+unit(delta)*23.
                line=np.vstack([bury(line[0]),line,bury(line[-1])])
            p=catmull(line,10 if forks else 7)
            u,v=tube_frame(p,[0,0,1] if abs(unit(p[-1]-p[0])[2])<.76 else [1,0,0])
            t=np.linspace(0,1,len(p))[:,None]
            theta=np.arange(detail)[None,:]*TAU/detail
            ph=theta+.35*np.sin(4*t)+.16*np.sin(10*t)
            bend=rng.uniform(-5,5)
            L=r*(.97-.531*t+.09*np.cos(t*11+bend)+.036*np.sin(t*19.7))
            radius=L*(1+.14*np.cos(4*ph)+.087*np.cos(7*ph+3*t)+.073*np.sin(13*ph-6*t)+.06*np.sin(3*ph+bend))
            radius*=1.+.024*np.sin(23*ph+47*t)+.013*np.sin(3*ph+109*t)
            Q=p[:,None]+radius[:,:,None]*(u[:,None]*np.cos(theta)[...,None]+v[:,None]*np.sin(theta)[...,None])
            pos.append(Q.reshape(-1,3))
            distance=np.r_[0,np.cumsum(norm(np.diff(p,axis=0)).ravel())][:,None]
            uv.append(np.stack(np.broadcast_arrays(np.cos(ph)*r*2.71,np.sin(ph)*r*2.71,distance*.483),-1).reshape(-1,3))
            sap.append((tint*ease(.28,.68,np.sin(2*ph+2*t+bend))*ease(.0,.24,t)*ease(1,.69,t)).ravel())
            i=np.arange(len(p)*detail).reshape(-1,detail)[:-1]+offset;j=np.roll(i,-1,1)
            faces.append(np.stack([i,j,j+detail,i+detail],2).reshape(-1,4));offset+=Q.size//3
            if not forks:return
            # Irregular fans of rootlets, each emerging from a common
            # crevice and dividing into lighter, gravity-bent filaments.
            rng2=fibre_rng
            count=37
            pick=rng2.integers(11,len(p)-13,count)
            face=rng2.integers(0,detail,count)
            base=Q[pick,face]
            normal=unit(base-p[pick])
            side=unit(np.cross(normal,rng2.normal(size=normal.shape)))
            centre=base-normal*.051
            length=rng2.uniform(.28,.79,(count,1,1))
            w=np.linspace(0,1,9)[None,:,None]
            c=centre[:,None]+length*(normal[:,None]*(w-.46*w*w)
               +w*side[:,None]*.384+np.sin(w*8)*w*.074*side[:,None]-[0,0,1.12]*w*w)
            feed.append(c)
            knots=np.arange(count).repeat(7)
            loc=rng2.integers(2,8,len(knots))
            src=c[knots,loc]
            out=unit(.6*normal[knots]+rng2.normal(size=src.shape))
            t0=np.linspace(0,1,6)[None,:,None]
            frizz=src[:,None]+(.186+.21*rng2.random((len(src),1,1)))*(
                out[:,None]*t0*.74+side[knots,None]*np.sin(t0*6)*t0*.306-[0.,0.,.916]*t0**2)
            tendrils.append(frizz)
            # Threads of gold and new feeder roots emerge from grooves,
            # following the grain before they separate.
            ix=int(rng.integers(detail));edge=Q[:,ix]
            filaments.append(edge+.003*unit(edge-p))
            for j in range(3):
                i=int(rng.integers(4,len(p)-7));k=int(rng.integers(detail))
                dv=unit(Q[i,k]-p[i])
                woody([Q[i,k]-dv*.17*r,Q[i+2,k]+dv*r*.24,Q[i+5,k]+dv*r*.34+[.24,0,-.19],Q[i+6,k]-dv*.18*r],r*.189,tint*.21,9,False)
            ii=rng.integers(1,len(p)-2,70);jj=rng.integers(detail,size=70)
            q=Q[ii,jj];d=unit(q-p[ii]);drift=unit(rng.normal(size=q.shape))
            hairs.append(np.stack([q-d*.021,q+d*.047,q+d*.084+drift*.08,q+d*.156+drift*.11-[0,0,.13],q+d*.192+drift*.21-[0,0,.27]],1))
        for i in range(98):
            s=i*3.16+1.5
            a=i*2.4+.29*np.sin(i)
            t=np.linspace(0,1,9)
            angle=a+.84*np.sin(t*4.4+i*.79)
            radius=5.77+.59*np.sin(t*9+i)
            z=1.7+radius*np.sin(angle)
            x=radius*np.cos(angle)
            woody(along(s-12+t*28,x,z),rng.uniform(.77,1.69),rng.uniform(.17,.66))
        # Long overhead crossing roots and their attached side forks.
        for j in range(20):
            s=19+14.1*j
            x=np.linspace(-8,8,10);z=4.91+.61*np.sin(x*.52+j*5)+.16*x
            woody(along(s+x*.38,x,z),1.07,.78)
        o=mesh('Buttresses · branching wood',np.vstack(pos),np.vstack(faces).tolist(),bark)
        o.data.attributes.new('fibre','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.vstack(uv).astype('f').ravel())
        o.data.attributes.new('sap','FLOAT','POINT').data.foreach_set('value',np.concatenate(sap).astype('f'))
        haircurves('Feeding roots',np.vstack(hairs),np.array([.012,.008,.005,.003,.001]),fibre)
        haircurves('Capillary fans',np.vstack(feed),np.array([.031,.028,.024,.019,.014,.012,.009,.005,.0005]),fibre)
        haircurves('Root hair clusters',np.vstack(tendrils),np.array([.009,.008,.006,.004,.002,.0004]),fibre)
        self.strips=cord('Gold in cambium',filaments,vein,.0108)
        self.lengths=list(map(len,filaments))
        self.changed=set()
        # Support under the gold line. Contact plane is tangent under both shoes.
        s=np.linspace(.019,327,1768)[:,None];a=np.arange(48)[None,:]*TAU/48
        x=.497*np.sin(a)*(1+.056*np.sin(7*a+.67*s))
        z=np.minimum(0.,.71*np.cos(a)-.563)-2.61*ease(2.72,.01,s)**2
        P=along(s,x,z)
        skin(P,np.stack(np.broadcast_arrays(np.sin(a)*2,np.cos(a)*2,s*.087),2),bark,'The root under her feet',np.ones_like(x)*.38)
        for i in [0]:
            y=s[:,0]
            cord('Spun gold', [along(y,.256*i+.012*i*np.sin(y*4.1),z[:,0]-.007)],vein,.024 if i else .031)
        self.loops=[]
        for k in (63,132,173,232):
            t=np.linspace(0,1,142)
            inside_bank=k in (63,232)
            sign=-1 if inside_bank else 1
            fork=along(k+t*29,sign*2.89*np.sin(t*np.pi),(.78 if inside_bank else 1.67)*np.sin(t*np.pi*2)**2)
            line=cord('A wrong turn comes home',[fork],vein,.016)
            self.loops.append((line,fork))
        # The next shot rides into the canopy. At the far aperture look
        # up through an actual backlit leaf and its branching midrib.
        wrap=mat('Canopy · translucent membrane',(.25,.51,.068),.59)
        tip=shade(wrap)
        co=node(wrap,'TexCoord').outputs['Object']
        colour=ramp(wrap,texture(wrap,co,.873,3.36),[(.31,(.146,.28,.045)),(.633,(.619,.79,.164))])
        link(wrap,colour,tip.inputs['Base Color'])
        translucent=node(wrap,'BsdfTranslucent')
        link(wrap,colour,translucent.inputs['Color'])
        out=node(wrap,'AddShader')
        link(wrap,tip.outputs[0],out.inputs[0]);link(wrap,translucent.outputs[0],out.inputs[1])
        link(wrap,out.outputs[0],wrap.node_tree.nodes.get('Material Output').inputs['Surface'])
        rib=mat('Canopy · midrib',(.162,.223,.025))
        def membrane(x,z):
            return np.stack([6.+x,335.+.041*x*x+.28*np.cos(z+.33*x),31.+z],-1)
        x,z=np.meshgrid(np.linspace(-21,21,135),np.linspace(-19,19,144))
        grid('Next leaf · sunlit from above',membrane(x,z),wrap,wrap=False)
        for side in (-1,1):
            w=np.linspace(0,1,76)
            ribs=[]
            for y in range(-14,14,3):
                off=y+.78*side+.19*np.sin(.77*y)
                ribs.append(membrane(side*w*13+.12*off,off+9.*w**.84+.219*np.sin(w*13+y)*w)-[0,.082,0])
            cord('Canopy · tertiary veins',ribs,rib,.125,rad=1.24-w)
        z=np.linspace(-15,15,189)
        cord('Canopy · rachis',[membrane(z*.12,z)-[0,.13,0]],rib,.304)
        light('Sun behind the next leaf','POINT',(9,340.6,33),27200,(1,.816,.451),2.61)
        light('Reflected daylight','AREA',(7,325,32),4960,(.774,1.,.387),7.6,(6,300,25))
        self.motes=cloud('Fine sand struck from the road',740,vein)
        self.noise=rng.random((4,740))
    def pose(self,f,s):
        radii=sap_radii(f,self.lengths)
        for j in self.changed|set(radii):
            vals=radii.get(j,np.ones(self.lengths[j]))
            self.strips.data.splines[j].points.foreach_set('radius',vals.astype('f'))
        if radii or self.changed:self.strips.data.update_tag()
        self.changed=set(radii)
        u,a,h,v=self.noise
        t=(u+f*.0046)%1
        p=along(s+31-36*t,(.36+3.9*v)*np.cos(TAU*a),.15+3.41*h+.23*np.sin(t*11))
        self.motes(p,.008*(.51+v)*np.sin(t*np.pi))

class Print:
    def __init__(self,m):
        # Cross-section through a worn sole. The rim loosens and the sand
        # falls down the tunnel as the heel lifts.
        self.m=stone('Pink dawn sand',(.467,.259,.144),31,.006)
        self.rim=print_rim(1558)[0]
        self.sheet=grid('Last print',np.repeat(self.rim[None],16,axis=0),self.m)
        self.line=fil('11 · footprint edge',185,m,.011)
        self.tread=[]
        rubber=mat('Tread depression',(.136,.069,.042))
        for j in (-1,1):
            self.tread.append(cord('Heel · eleven',[[[j*.054,-.014,-.53],[j*.054,-.014,-.212]]],rubber,.015))
        self.dust=cloud('The sand gives way',590,self.m)
        self.seed=np.random.default_rng(124).random((4,590))
    def pose(self,f):
        k=ease(1565,1595,f)
        if f>1607:
            for o in [self.sheet,self.line,*self.tread]:o.hide_render=True
        else:
            for o in [self.sheet,self.line,*self.tread]:o.hide_render=False
        r=np.r_[0,.003,.011,.022,.041,.058,.076,.094,.102,.112,.14,.27,.49,.66,.80,1][:,None,None]
        _,core,width=print_rim(f)
        Q=core[None]+self.rim[None]*(r*18)
        Q[:,:,1]=(.094*np.exp(-15*r[:,0,0])-.049*np.exp(-((r[:,0,0]-.078)/.022)**2))[:,None]
        update(self.sheet,Q)
        # The luminous outline dies as the lens passes through the print,
        # just before the lower left rim would sweep across "I had".
        strand(self.line,np.vstack([Q[0],Q[0,:1]])-[0,.014,0],width)
        for o in self.tread:o.hide_render=f>1567
        a,t,g,b=self.seed;u=np.clip((f-1561-31*g)/33,0,1)
        P=self.rim[(184*a).astype(int)]*(1+.23*b[:,None]+.33*k)
        P[:,1]+=4.13*u*u
        self.dust(P,.018*(.42+t)*np.sin(np.pi*u))
class Foot:
    """An insert of the approved canvas and denim passing out at the top."""
    def __init__(self):
        self.root=obj('Heel')
        self.child=False;self.shoe=Canvas(self,1)
        self.shoe.place(np.zeros(3),np.eye(3))
        z=np.linspace(.074,.81,29)
        Q=sweep(np.c_[.18*z,-.071+.34*z+.887*np.maximum(z-.106,0),z],.046+z*.026,36)
        grid('Rolled cuff',Q,fabric('Denim',(.042,.068,.108),221),self.root,subdiv=1)
    def pose(self,f):
        for o in self.root.children_recursive:o.hide_render=f>=1578
        d=ease(1556,1579,f)
        put(self.root,[.055+.976*d,-.096-1.16*d,.665+2.31*d],rx(1.42-.623*d)@rz(-d*.44),6.04)
class Ride:
    def __init__(self):
        c=self.c=camera();self.w=Woman();self.cave=Cavern()
        self.o=self.w.r.root;self.foot=Foot()
        gold=emissive('Light through the footprint',(1,.481,.071),4.9)
        self.print=Print(gold)
        self.line=fil('Thread',201,silk(),.0072)
        # Earth has no unmotivated interior light. Warm pools follow the
        # route while changing sky colours enter the fissures above.
        w=D.worlds.new('Pink at the rim');w.use_nodes=True;scene().world=w
        w.node_tree.nodes.get('Background').inputs[0].default_value=(.295,.154,.203,1)
        self.start=light('Over the print','AREA',(-1.32,-1.48,1.78),142,(1,.526,.391),2.,(0,0,.11))
        self.rim=light('Backscatter','POINT',(0,0,1),156,(1,.523,.287),.80)
        self.room=light('Bounce off the sap','POINT',(0,0,0),62,(1,.472,.155),.46)
        self.diffuse=light('Skylight on the coat','POINT',(0,0,2),41,(.47,.59,.94),1.4)
        for i in range(29,39):
            s=5.+i*7.64
            tint=(.135,.428,1.) if 129<s<210 else ((1,.351,.146) if s<129 else (.264,.969,.519))
            light('Daylight through a split','POINT',along(s,2.68*(-1)**i,3.33),1140,tint,1.66)
            light('In the grain','POINT',along(s,(-1)**i*.437,.327),129 if s<129 else 73,(1,.453,.123),1.16)
    def __call__(self,f):
        c=self.c;s=distance(f);angle=float(bank(f));drop=float(ease(0,-.73,frame(s)[1][2]))
        X,F,Z=frame(s);R=np.column_stack([X,F,Z])
        # Bank from the pelvis, absorb the fall through the knees.
        put(self.o,track(s),R)
        hand=self.w.surf(f,F[2],angle,drop)
        self.cave.pose(f,s);self.print.pose(f);self.foot.pose(f)
        # The broad end of her thread streams out to screen right before
        # the caption baseline, reacting a little later than the coat.
        pov=ease(1706,1753,f)*ease(1862,1818,f)+.81*ease(2001,2046,f)*ease(2148,2116,f)
        t=np.linspace(0,1,201)
        q=along(s-7*t,1.02+3.72*t+.25*np.sin(t*13-.144*f),1.52+.226*np.sin(14*t-f*.16)+t*(1.23-1.60*pov))
        q=mix(hand,q,ease(0,.239,t)[:,None])
        charge=ease(1571,1611,f)
        eye,rot,portal=view(f,s,angle,charge,pov)
        put(c,eye,rot);c.data.lens=float(26.-5.1*charge-1.5*pov);c.data.dof.aperture_fstop=4.31
        c.data.dof.focus_distance=float(mix(max(.5,-portal[1]),norm(eye-track(s))[0],charge))
        # Only constrain the loose downstream end of the silk.
        for o,branch in self.cave.loops:
            dist=norm(branch-eye).ravel()
            strand(o,branch,taper(f,dist))
        local=(q-eye)@rot
        limit=.231*(-local[:,2])
        adjust=.058*np.logaddexp(0,(-limit-local[:,1])/.058)*ease(.008,.115,t)
        silk_bank=ease(1706,1727,f)*ease(1834,1810,f)+ease(2014,2032,f)*ease(2145,2118,f)
        ceiling=-local[:,2]*(.074+.056*np.sin(.15*f-t*19)+.017*np.cos(.27*f-t*22))
        adjust-=silk_bank*.059*np.logaddexp(0,(local[:,1]-ceiling)/.059)*ease(.025,.165,t)
        q+=adjust[:,None]*rot[:,1]
        strand(self.line,q)
        self.room.location=along(s,-.411,.31)
        self.rim.location=along(s+1.6,.261,2.377)
        self.diffuse.location=along(s-1.96,-.31,1.86)
        return dict(y=s,bank=angle,hand=hand.tolist())
