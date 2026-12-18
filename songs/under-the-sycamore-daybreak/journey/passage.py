"""The sea passage. Distances in metres, y increases toward the pyramids."""
from land import *
from actors import Woman
from planet import drive
from wind import framing

def passage(which):
    c=camera();c.data.clip_end=1150
    if which=='crossing':return crossing(c)
    from atlas import audience
    return audience(c,which)

def sky():
    w=horizon(.79,.927,(-.238,1.,-.008),(.151,.129,.226),1.09)
    # Give the water the radiance of the sky seen by the lens.
    b=w.node_tree.nodes['Background'].inputs[0].links[0].from_node
    rg=node(w,'LightPath').outputs
    link(w,op(w,'MAXIMUM',rg['Is Camera Ray'],rg['Is Glossy Ray']),b.inputs[0])
    light('Eastern sky','SUN',(-.409,.869,.203),6.03,(1.,.553,.239),.063)
    light('Reflected blue','SUN',(.618,-.421,.733),.437,(.503,.613,1.),.763)

def stone_hills(yorigin):
    # Vary the setback of individual courses. Oblique edges stay crisp.
    m=mat('Weathered courses',(.341,.231,.185),.89)
    co=node(m,'TexCoord').outputs['Object'];b=shade(m)
    n=node(m,'SeparateXYZ');link(m,co,n.inputs[0])
    z=frac(m,n.outputs['Z'],1.61)
    grain=texture(m,co,.561,2.)
    hue=blend(m,grain,(.169,.118,.086,1),(.477,.316,.183,1))
    link(m,blend(m,mapping(m,op(m,'FRACT',z,0.),.0,.132),(.122,.071,.041,1),hue),b.inputs[0])
    emboss(m,grain,.84,.269)
    air(m,84.,391.,(.577,.242,.147))
    structures=[]
    for i,(x,y,h,a) in enumerate([(-72,647,56,.29),(18,613,51,.427),(94,605,31,.378)]):
        z=np.arange(-14,h,.62)
        P=[]
        for hi in z:
            r=(h-hi)*.819
            corners=np.array([[-r,-r],[r,-r],[r,r],[-r,r]])
            for t in (.0,.621):
                L=np.c_[corners,np.full(4,hi+t)]@rz(a).T+[x,y-yorigin,0.]
                P.extend(L)
        F=[(j*4+k,j*4+(k+1)%4,j*4+(k+1)%4+4,j*4+k+4) for j in range(len(P)//4-1) for k in range(4)]
        F.append((-4+len(P),-3+len(P),-2+len(P),-1+len(P)))
        structures.append(mesh('Limestone '+str(i),P,F,m,smooth=False))
    return structures
def coast(x,y):
    return np.maximum(65.0-y+.294*x+4.6*np.sin(.126*x+1.37)+.91*np.sin(.44*x),y-226.-.387*x+5.73*np.sin(.139*x)+.81*np.cos(.432*x))

def terrain(x,y):
    d=coast(x,y)
    Z=2.27*dunes(x/2.54,y/2.713)+1.927*dunes(x/7.59,y/6.74)
    Z+=5.857+3.309*np.cos(.031*y-.038*x)
    Z+=16.28*np.exp(-((y-367.8+2.61*np.sin(.099*x))/14.59)**2)
    Z+=6.18*np.exp(-((y-279.-.41*x)/12.)**2)
    Z-=ease(367.,423.,y)*3.81
    Z=mix(Z,4.+.183*Z,ease(387.,450.,y))
    Z*=ease(9.1,23.,np.hypot(x,y-486))
    return mix(.118*np.minimum(d,38.),np.maximum(.69,Z)*ease(9.1,23.,np.hypot(x,y-486)),ease(6.,36.,d))
def water_z(x,y,f):
    # Deep-water dispersion at each angular wave number.
    t=(f-3600)/30.
    return (.124*np.sin(x*.408+y*1.041-3.309*t+.255*np.sin(.562*x))+
            .063*np.sin(x*1.649-y*1.392-4.602*t)+.041*np.sin(-x*.198+y*3.17-5.584*t+.463*np.sin(x*2.35-y*.56)))
def sea():
    m=mat('Aqua · shadow of the waves',(.028,.119,.14),.17,.013,.311)
    b=shade(m)
    time=drive(m,0.)
    g=node(m,'NewGeometry')
    p=g.outputs['Position']
    # Move short ripples in a different direction from the long swell.
    v=node(m,'VectorMath');v.operation='ADD';link(m,p,v.inputs[0])
    q=node(m,'CombineXYZ');link(m,frac(m,-.23,time),q.inputs[0]);link(m,frac(m,-.69,time),q.inputs[1]);link(m,q.outputs[0],v.inputs[1])
    n=texture(m,v.outputs[0],1.67,2.21)
    broad=texture(m,p,.077,3.49)
    shore=node(m,'Attribute');shore.attribute_name='tideline'
    z=node(m,'SeparateXYZ');link(m,p,z.inputs[0])
    beach=add(m,shore.outputs['Fac'],frac(m,-8.47,z.outputs[2]))
    edge=mapping(m,add(m,beach,frac(m,n,6.29)),-1.4,3.36)
    crest=frac(m,mapping(m,z.outputs['Z'],.124,.217),mapping(m,n,.566,.683))
    foam=op(m,'MAXIMUM',edge,crest)
    base=blend(m,broad,(.004,.034,.083,1),(.047,.147,.152,1))
    shallows=blend(m,mapping(m,beach,-32.,-2.),base,(.062,.361,.292,1))
    link(m,blend(m,foam,shallows,(.711,.82,.747,1)),b.inputs[0])
    link(m,add(m,.116,add(m,frac(m,.104,n),frac(m,.591,foam))),b.inputs['Roughness'])
    emboss(m,n,.547,.068)
    air(m,37.,318.,(.663,.414,.352))
    x=np.r_[-np.geomspace(29.1,329.,122)[::-1],np.linspace(-29,29,306),np.geomspace(29.1,329.,122)]
    y=np.r_[np.linspace(-87,46,63),np.linspace(46.2,247.,988),np.geomspace(247.3,397.,113)]
    x,y=np.meshgrid(x,y)
    x=x.astype('f');y=y.astype('f')
    points=np.stack([x,y,water_z(x,y,3765)],2)
    o=shell('East wind',points,m)
    att=o.data.attributes.new('tideline','FLOAT','POINT')
    att.data.foreach_set('value',coast(x,y).astype('f').ravel())
    def pose(f):
        f=min(4167,max(f,3671))
        points[:,:,2]=water_z(x,y,f)
        update(o,points)
        time.default_value=(f-3600)/30.
    return pose

def journey():
    # Smooth upper envelope above the actual lee and windward slopes.
    Y=np.linspace(-61,527,11761)
    X=6.466*np.sin(.0673*Y)+3.217*np.cos(.111*Y)+7.19*np.sin(.0286*Y+1.669)
    ground=terrain(X,Y)
    H=np.maximum(.375,ground+1.211)
    H+=9.33*np.exp(-((Y-81.4)/29.67)**2)+4.78*np.exp(-((Y-57.)/18.)**2)
    H+=.389*(1+np.cos(.21*Y))*ease(19.,36.,-coast(X,Y))
    H+=6.89*np.exp(-((Y-315.)/15.)**2)+.471*np.sin(.209*Y)*ease(230,258,Y)
    H+=4.31*ease(396.,437.,Y)
    H=np.maximum(H,25.714-.0104*(Y-384.)**2)
    H+=3.871*ease(389.,418.,Y)
    # Quadratic lift over each upcoming dune and mild low-pass relaxation.
    k=294
    p=np.pad(H,(k,k),mode='edge')
    H=np.maximum.reduce([p[k+i:k+i+len(H)]-.000059*i*i for i in range(-k,k+1,4)])
    h=np.exp(-.5*(np.arange(-121,122)/38.)**2)
    Z=np.convolve(H,h/h.sum(),'same')
    B=.414*np.sin(.071*Y-.632)-.127*np.sin(Y*.11+2.06)
    def at(y):return np.stack([np.interp(y,Y,X),y,np.interp(y,Y,Z)],-1)
    def pose(y):
        a,b,d=(at(y+.013)-at(y-.013)).T
        yaw=-np.arctan2(a,b);slope=np.arctan2(d,np.hypot(a,b))
        roll=np.interp(y,Y,B)
        return rz(yaw)@rx(slope)@ry(roll),roll,slope,yaw
    return at,pose

def crossing(c):
    sky();structures=stone_hills(0)
    x=np.r_[-np.geomspace(29.28,421.,149)[::-1],np.linspace(-29,29,236),np.geomspace(29.28,421.,149)]
    y=np.r_[np.linspace(-25,111,544),np.linspace(111.5,175.,48),np.linspace(175.3,478.,1188),np.geomspace(478.4,781.,98)]
    x,y=np.meshgrid(x,y)
    shell('Shore to shore',np.stack([x,y,terrain(x,y)],2),sand_light(True))
    ocean=sea();at,pose_at=journey()
    w=Woman();r=w.r;w.d.walk(w.cache,9);rim(r.root,.784)
    line=fil('Thread',311,silk(),.0074)
    lightmat=emissive('Her current',(1.,.389,.054),4.314)
    honey=emissive('Sunlit sand',(1.,.376,.074),1.74)
    white=mat('Water-polished tracks',(.942,.759,.626),.32,.203,.146)
    cold=mat('Lines of salt',(.736,.813,.879),.26,.262,.306)
    gold=cloud('Wind under her heels',2127,lightmat)
    lightwake=light('Under the tread','POINT',(0,0,.098),7.97,(1,.316,.042),.387,par=r.root)
    seaLight=light('Reflected from her path','POINT',(0,0,.181),19.46,(1,.468,.108),.82)
    U=np.linspace(-16,72,1093)
    winds=[fil('Current',len(U),honey if i else lightmat,.0102 if i else .042) for i in range(5)]
    sled=shell('Wind rising to her shoes',np.zeros((151,9,3)),honey)
    # Other paths travel across the sea on the water's own surface.
    tracers=[]
    for i in range(12):
        a=.031+i*.0027
        Y=np.linspace(-18.,479.,2977)
        X=(i-5.7)*(6.15+.641*np.sin(.102*Y+4.69))+(12.392*np.sin(Y*a+2.64*i)+.7*Y*.09*np.cos(i+Y*.029))*(1.-ease(263.,337.,Y))
        X=mix(X,at(Y)[:,0]+(i-5.5)*(.325+.4*np.cos(Y*.112+1.44*i)+1.37*ease(324.,380.,Y)),ease(281.,347.,Y)*ease(459.,385.,Y))
        base=terrain(X,Y)
        P=np.c_[X,Y,base]
        tracers.append((fil('World line',len(Y),white if i%2 else cold,.053+.009*(i%4)),P,base))
    seed=np.random.default_rng(9213)
    u,side,toss,rad,imp,pace=seed.random((6,2127))
    # eye offset, local target height and leftward lead, focal length and bank
    views=[
        (3618,-2.03,-7.98,2.104,.626,-1.477,28.,-.074),
        (3657,-.846,-5.72,1.881,.561,-1.043,27.,.065),
        (3695,-1.219,-4.42,1.183,.739,-.854,25.,.204),
        (3730,-4.64,-7.68,4.391,.586,-1.816,29.,-.097),
        (3765,-8.78,-9.44,8.257,.441,-2.696,28.,-.284),
        (3807,-4.38,-6.89,4.871,.511,-1.742,27.,-.152),
        (3842,-1.29,-4.16,2.818,.7,-.98,23.,.211),
        (3885,1.21,-4.8,1.041,.751,-1.17,24.,.146),
        (3912,.485,-3.764,.91,.727,-.921,25.,.055),
        (3966,-.718,-2.71,1.316,.787,-.797,23.,-.117),
        (4025,-.839,-2.17,1.311,.772,-.792,21.,-.144),
        (4059,-1.03,-1.661,1.119,.879,-.694,20.,.052),
        (4206,1.089,-3.231,1.993,.733,-.776,23.,.181),
        (4246,.218,-2.891,1.657,.719,-.831,21.,.043),
        (4296,-1.332,-4.66,1.423,.828,-1.136,26.,-.212),
        (4353,-1.46,-6.17,1.73,.586,-1.478,26.,.121),
        (4406,-.31,-8.31,1.921,.781,-1.899,27.,.067),
        (4450,.63,-9.13,1.343,.628,-2.117,28.,-.063),
        (4500,1.041,-10.822,2.994,.688,-2.446,29.,-.043)]
    def pose(f):
        y=(f-3618)*.48
        P=at(y);R,bank,slope,yaw=pose_at(y)
        put(r.root,P,R)
        drop=float(np.clip(-slope*1.71+.141,0,1))
        thread=w.surf(f,slope,bank,drop)
        t=np.linspace(0,1,311)
        trailing=np.c_[.631*t+.297*t*np.sin(t*17.48-.231*f),-5.67*t,
                        t*(.573+.37*np.sin(t*13.1-.163*f))]
        silkpath=thread+trailing@(rz(yaw*.243)@rx(.16*slope)@ry(bank)).T
        silkpath[:,0]+=1.163*t
        ocean(f)
        for pyramid in structures:pyramid.hide_render=f<4325
        if 4059<=f<4206:
            eye=P+R@[0,.921,1.241]
            aim=at(y+8.23)+[0,0,.266]
            lens(c,eye,aim,22.,6.68,-bank*.817)
        else:
            dx,dy,h,look,offset,mm,tilt=key(f,views)
            look+=.461*ease(4408,4449,f)
            reveal=ease(4351,4396,f)
            back=rz(yaw*.702*(1.-reveal))@rx(slope*(.431-.527*reveal))
            eye=P+back@[dx,dy,h]
            eye[2]=max(eye[2],terrain(*eye[:2])+.762,.711)
            aim=P+[0.,0.,look]
            right=unit(np.cross(aim-eye,[0.,0.,1.]))
            lens(c,eye,aim+right*offset,mm,6.781,tilt)
            c.data.dof.focus_distance=float(norm(aim-eye)[0])
        # The loose silk catches the crosswind to camera right. Limit
        # the underswing where the tail whips past the near plane.
        axis=np.array(c.matrix_basis)[:3,:3]
        local=(silkpath-eye)@axis
        down=-local[:,2]*3.13/c.data.lens
        turn=.077*np.logaddexp(0,(-down-local[:,1])/.077)*ease(.038,.241,t)
        silkpath+=turn[:,None]*axis[:,1]
        # Deflect the trailing end to the right of the rider and out of the lens.
        away=.119*np.logaddexp(0,(.448*local[:,2]+1.32-local[:,0])/.119)*ease(.041,.371,t)
        silkpath+=away[:,None]*axis[:,0]
        silkpath[:,2]=np.maximum(silkpath[:,2],np.maximum(terrain(*silkpath[:,:2].T),water_z(*silkpath[:,:2].T,f))+.015)
        strand(line,silkpath)
        # Keep a tangent patch beneath both soles, including through rolls.
        d=np.linspace(-1.413,1.389,151)[:,None]
        width=(.145+.013*np.sin(d*9-f*.37))*ease(-1.414,-.49,d)*ease(1.389,.453,d)
        l=width*np.linspace(-1.,1.,9)
        q=np.stack(np.broadcast_arrays(l,d,-.0001-.017*(l/.2)**2),2)
        update(sled,q@R.T+P)
        T=y+U;spine=at(T)
        tangent=P+U[:,None]*R[:,1]
        spine=mix(tangent,spine,ease(.617,2.614,abs(U))[:,None])
        phase=.32*U-.127*f
        for i,o in enumerate(winds):
            s=spine.copy()
            if i:
                th=phase+i*np.pi*.5
                r0=.087+.16*ease(.09,1.633,abs(U))+.562*ease(2.13,14.,abs(U))
                s[:,0]+=r0*np.cos(th)
                s[:,2]+=.41*r0*np.sin(th)-.163
            else:s[:,2]-=.045
            amp=ease(49.+8*np.sin(.031*f),23.+8*np.sin(.031*f),U)*ease(-16,-7,U)
            if f<4059 or f>=4206:
                amp*=mix(1.,ease(1.62,4.51,norm(s-eye).ravel())**1.44,ease(-.52,-2.62,U))
            if i:amp*=ease(-.577,.632,np.sin(.611*U+i-.169*f))
            strand(o,s,amp*framing(c,s,832.))
        seaLight.location=at(y+3.19)
        phase=(u+.014*f*(.74+.513*pace))%1.
        Q=at(y-13.37*phase+imp)
        Q[:,0]+=(side-.5)*(.211+phase*2.61)
        Q[:,2]+=phase*(1.-phase)*(toss*5.2-1.36)-.04
        gold(Q,(.003+.012*rad**3)*(1.-phase)**.83*framing(c,Q,839.)*ease(.77,2.56,norm(eye-Q).ravel()))
        for i,(o,L,base) in enumerate(tracers):
            y0=L[:,1]
            L[:,2]=np.maximum(water_z(L[:,0],y0,f),base)+.027
            strength=ease(y-17.,y-1.,y0)*ease(y+97.,y+45.,y0)*ease(9.2+i*1.31,24.1+i*1.8,y0)
            strand(o,L,strength*framing(c,L,831.))
        return dict(alt=float(P[2]),slope=float(slope),bank=float(bank),eye_clearance=float(eye[2]-max(0.,terrain(*eye[:2]))))
    return pose
