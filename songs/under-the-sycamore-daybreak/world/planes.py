"""Exit the road at leaf scale, follow the same fork down to the knee."""
from sets import *
from actors import Woman
from clockwork import HERE
BASE=np.array([1.42,-1.49,4.47])
def tree():
    rng=np.random.default_rng(5812)
    bark=mat('Young cork',(.291,.161,.106),.91)
    co=node(bark,'TexCoord').outputs['Object']
    scale=node(bark,'VectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1.,1.,.58)
    link(bark,co,scale.inputs[0])
    tone=texture(bark,scale.outputs[0],3.73,4.13)
    look=ramp(bark,tone,[(.13,(.045,.017,.012)),(.386,(.109,.058,.034)),(.4,(.241,.163,.127)),(.512,(.279,.241,.17)),(.538,(.126,.099,.071)),(.61,(.151,.127,.082)),(.625,(.461,.381,.245)),(.81,(.615,.57,.346))])
    link(bark,look,shade(bark).inputs['Base Color'])
    emboss(bark,texture(bark,scale.outputs[0],39.9,4.),.68,.024)
    trunk=[[0,0,-.37,.531],[-.13,.08,.36,.36],[-.187,.17,1.49,.293],[-.148,.11,2.32,.262],
           [.126,.163,3.66,.201],[-.182,.14,4.725,.136],[-.246,.131,5.86,.052],[-.18,.148,6.36,.012]]
    trail('Plane',trunk,bark,[0,1,0])
    # This fork and its endpoint are shared on both sides of bar 33.
    arm=np.array([[.117,.156,3.54,.133],[.236,-.321,3.855,.098],[.762,-.496,4.067,.081],
          [1.051,-.783,4.217,.063],[1.311,-.917,4.404,.041],[1.446,-1.214,4.47,.018],
          [*BASE,.007]])
    trail('Petiolar branch',arm,bark)
    for j in range(10):
        a=j*TAU/10+.172
        s=np.linspace(0,1,8)
        v=np.interp(s,[0,.3,1],[.16,.49,1.52+.27*np.cos(j)])
        q=np.stack([-.067+v*np.cos(a+s*.37),.03+v*np.sin(a+s*.37),.423*np.exp(-9.*s)+.073*np.sin(s*12)-s*.108,.169*(1.-s)**1.3+.008],1)
        if np.sin(a)<-.55:q[3:,2]-=.123
        trail('Knuckle',q,bark)
    # Linked sprays around a corridor for the two lens moves.
    models=[]
    for i,col in enumerate([(.062,.152,.049),(.129,.27,.055),(.218,.311,.042),(.108,.228,.101)]):
        m=mat('Chlorophyll',col,.745,.127);bs=shade(m)
        t=node(m,'BsdfTranslucent');t.inputs[0].default_value=(*np.multiply(.704,col),1)
        n=node(m,'AddShader');link(m,bs.outputs[0],n.inputs[0]);link(m,t.outputs[0],n.inputs[1]);link(m,n.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
        name='Leaf prototype'+str(i);leaf(name,[0,0,0],np.eye(3),1.,m);models.append(D.objects[name])
    num=0
    for j in range(33):
        z=2.33+.113*j
        a=2.401*j
        x,y=(np.interp(z,np.array(trunk)[:,2],np.array(trunk)[:,k]) for k in [0,1])
        origin=np.array([x,y,z])
        v=np.array([np.cos(a),np.sin(a),.27])
        if v[0]>.1 and v[1]<.51 and z<4.92:continue
        d=rng.uniform(1.63,2.97)*(.48+.52*ease(6.,4.5,z))
        p=np.linspace(0.,1,6)[:,None]
        pp=origin+v*d*p+np.array([.105,-.125,.22])*np.sin(4.54*p)
        trail('Scaffold',np.c_[pp,.087*(1.-p[:,0])+.006],bark)
        for pt in pp[2:]:
            for side in (-1,1):
                V=rz(side*.79)@v*rng.uniform(.46,.94)
                dest=pt+V
                trail('Shoot',[[*pt,.032],[*(pt+.55*V+[0,0,.167]),.017],[*dest,.003]],bark)
                for k in range(7):
                    t=k/7
                    mid=catmull([pt,pt+.55*V+[0,0,.167],dest],6)[round(12*t)]
                    twig=mid+rng.uniform(-.214,.214,3)
                    cord('Terminal',[[mid,twig]],bark,.0031,rad=[1.,.483])
                    for l in range(3):
                        o=models[num] if num<4 else obj('Lobed blade',models[rng.integers(4)].data)
                        put(o,twig,rz(a+k*1.4+l*2.09)@ry(rng.uniform(-.91,1.09)),rng.uniform(.113,.246));num+=1
    return bark,arm

def plane_leaf(gold):
    # The H2 image looks through the lamina from beneath. The camera
    # clears it onto the folded upper surface, pointing down the rib.
    m=mat('Membrane',(.123,.319,.061),.617,.093)
    bs=shade(m);co=node(m,'TexCoord').outputs['Object']
    tint=ramp(m,texture(m,co,49.,4.),[(.241,(.031,.104,.014)),(.555,(.183,.372,.042)),(.716,(.471,.613,.123))])
    link(m,tint,bs.inputs['Base Color'])
    emboss(m,texture(m,co,621.,3.),.543,.00052)
    tr=node(m,'BsdfTranslucent');link(m,tint,tr.inputs[0])
    A=node(m,'AddShader');link(m,bs.outputs[0],A.inputs[0]);link(m,tr.outputs[0],A.inputs[1]);link(m,A.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
    rib=mat('Midrib',(.317,.463,.061),.69)
    def point(q):
        x,y=np.array(q).T
        return BASE+np.stack([x,-y,-.024*x-.41*x*x+.027*abs(x)*np.cos(46*y+9*x)+.016*x*np.cos(88*x+11*y)],1)
    v=np.array([[0,0],[.031,-.023],[.067,-.014],[.063,.001],[.145,.008],[.164,-.001],[.16,.045],[.233,.076],[.209,.089],[.193,.118],[.166,.109],[.113,.123],[.146,.163],[.157,.205],[.212,.281],[.194,.279],[.19,.31],[.124,.286],[.101,.29],[.046,.236],[.072,.329],[.053,.323],[.047,.353],[0,.444]])
    boundary=np.vstack([v,v[-2:0:-1]*[-1,1]])
    # Give each lobe a branching rib, then finer teeth along every edge.
    P=[];sprays=[]
    for j,(a,b) in enumerate(zip(boundary,np.roll(boundary,-1,0))):
        protrude=np.array([(b-a)[1],-(b-a)[0]])*.114
        P.extend([a,mix(a,b,.63)+protrude])
        if j%2:sprays.append(point(np.linspace([0,max(.007,a[1]*.547)],a,41))+[0,0,.00053])
    P=np.array(P)
    lines=np.array([point(mix([0,.121],P,t)) for t in np.linspace(.0001,1.,51)])
    grid('Five lobes',lines,m,rev=True)
    cord('Veins',sprays,rib,.00157,rad=np.linspace(.93,.08,41))
    for k,path in enumerate(sprays):
        small=[]
        for j in (11,21,28):
            delta=(path[j+5]-path[j-5])@rz(.691*(-1)**k)
            small.append(np.linspace(path[j],path[j]+.393*delta,6))
        cord('Capillary',small,rib,.00049,rad=np.linspace(.93,.11,6))
    u=np.linspace(0.,1.,221)
    Q=BASE+np.c_[0*u,-.443*u,0*u]
    cord('Leaf keel',[Q],rib,.0049,rad=1.-.982*u)
    cord('One vein',[Q+np.c_[0*u,0*u,.00487*(1.-.982*u)]],gold,.00056,rad=1.-.93*u)
    return Q
def setting():
    bark,arm=tree()
    horizon(.892,.03,(-.283,1.,.07),(.122,.093,.171))
    light('Rose band','SUN',(-.23,.891,.274),4.52,(1,.59,.381),.079)
    light('Leaf translucency','AREA',(.34,.97,5.822),168,(1,.672,.43),2.45,(1.,0.,3.3))
    grid('Earth',np.array([[[x,y,-.001] for x in (-125,125)] for y in (-125,125)]),stone('Grains',(.324,.189,.138),14,.0023),wrap=False)
    for j in range(5):
        x,v=np.meshgrid(np.linspace(-80,80,273),np.linspace(-1.,1.,32))
        y=12.+10*j+v*5.27-.72*np.cos(.332*x)
        z=(1.43+j*.677+.69*np.sin(x*.139+j*4.184)+.472*np.sin(.317*x+j*1.851))*(1.-abs(v)**1.24)-.067
        grid('Distant erg',np.stack([x,y,z],2),mat('Distance',np.array([.178,.117,.164])*(1+j*.472)),wrap=False)
    return arm
def grove():
    with D.libraries.load(str(HERE/'fork.blend'),link=False) as (src,dst):
        dst.collections=['Sycamore']
    scene().collection.children.link(dst.collections[0])
    horizon(.892,.03,(-.283,1.,.07),(.122,.093,.171))
    return np.load(HERE/'arm.npy')
def reach(which):
    c=camera();w=Woman();o=w.r.root
    gold=emissive('Her current',(1,.461,.061),4.81)
    arm=grove()
    if which=='trunk':return below(c,w,gold)
    c.data.clip_start=.00006
    line=fil('Thread',185,silk(),.000067)
    c.data.dof.use_dof=False
    a=catmull(arm[::-1,:3],18)
    strand0=cord('Change of scale',[a+[0,0,.006]],gold,.0024)
    def pose(f):
        t=ease(2222,2328,f)
        delta=.319*(1.-t)
        root=BASE+[0.,-delta,.00487*(1.-delta/.443)]
        k=.0065
        put(o,root,rx(.0108),k)
        hand=w.surf(f,.08,.176*np.cos(.083*f),.12)
        s=np.linspace(0,1,185)
        p=root+k*np.c_[.941+4.19*s+.24*np.sin(17*s-.176*f),-7.*s,1.37+.23*np.cos(13*s+f*.135)+.84*s]
        strand(line,mix(hand,p,ease(.0,.213,s)[:,None]))
        u=ease(2241,2312,f)
        dist,angle,high,mm=key(f,[(2222,.029,-.09,.014,21),(2244,.052,-.274,.026,24),
                   (2276,.193,-.59,.192,31),(2303,.356,-.186,.662,38),
                   (2333,.882,.217,.779,34),(2369,1.59,.621,.393,32)])
        at=mix(root+[.0,.008,.002],BASE+[-.041,-.26,0],u)
        at=mix(at,[.956,-.756,4.103],ease(2325,2376,f))
        eye=at+[np.sin(angle)*dist,-np.cos(angle)*dist,high]
        at=at+[0.,0.,-.095*u*ease(2371,2337,f)]
        lens(c,eye,at,mm,8.,-.12*np.sin((f-2222)*.046))
        s=np.linspace(0,1,len(a))
        strand(strand0,a+[0,0,.006],ease(s-.067,s+.067,(f-2323)/64)*ease(s+.36,s+.05,(f-2323)/64))
        return dict(midrib=root.tolist())
    return pose

def below(c,w,gold):
    r=w.r;w.gather=True
    origin=np.array([.764,-1.587,0.])
    r.root.location=origin
    w.d.walk(w.cache,9);r.root.location=origin
    for j in range(3):
        x,y=np.meshgrid(np.linspace(-1,1,34),np.linspace(-66,66,271))
        h=.91+.418*j+.651*np.sin(.272*y+2.81*j)
        X=-11.-10*j+4.91*x+.94*np.cos(.28*y)
        grid('Westward ridge',np.stack([X,y,h*(1-abs(x)**1.22)-.063],2),mat('Dawn distance',np.array([.243,.149,.216])*(1+.329*j)),wrap=False)
    rim(r.root,.88)
    line=fil('Thread',235,silk(),.0043)
    # The contact beat. One narrow vein runs into the roots.
    center=origin+[.34,.53,.002]
    light('Shaft from the leaf','AREA',(1.49,-.422,2.291),82,(1,.561,.358),1.54,center)
    lamp=light('From the grains','POINT',center+[0,0,.052],.01,(1,.395,.097),.093)
    ring=fil('Heartbeat',231,gold,.0041)
    angle=np.linspace(0,TAU,231)
    rng=np.random.default_rng(3165)
    ripples=cloud('Dislodged sand',531,gold)
    t,yaw,weight,h=rng.random((4,531))
    cracks=[]
    for j in range(9):
        a=.051+j*.313
        t0=np.linspace(0,1,121)
        A=a+.106*np.sin(9*t0+j*.73)+.028*np.sin(t0*39+2.41*j)
        rho=(.29+.304*np.sin(j*1.489)**2)*t0
        Q=center+np.c_[rho*np.cos(A),rho*np.sin(A),.0003*np.cos(t0*38)]
        cracks.append((fil('Splinter',len(Q),gold,.00269),Q,t0))
    def pose(f):
        n=ease(2423,2516,f)
        bow=ease(2509,2574,f)*ease(2689,2622,f)
        hip=np.array([.011-.026*n,-.099-.086*n,.877-.422*n+.004*np.cos(.136*f)])
        legs=[]
        for j in (0,1):
            sg=j*2-1
            H=hip+[sg*.091,0,0]
            angle0=-1.335*n if j else 0.
            R=rz(-sg*.137)@rx(angle0)
            foot=w.d.shoes[j].footbed
            pivot=foot[np.argmax(foot[:,1])]
            fixed=np.array([sg*.156,-.456 if j else .18,0.])
            ankle=fixed+rz(-sg*.137)@pivot+R@(ANKLE-pivot)
            ankle[2]=-np.min((foot-ANKLE)@R[2])-.0015
            knee=ik(H,ankle,[.167*sg,1,-.521])
            if j:knee=mix(knee,np.array([.151,-.011,.062]),ease(.68,1.,n))
            legs.append((H,knee,ankle,R))
        w.shoes(legs)
        w.stand=1.-ease(.29,.92,n)
        R=rz(.021-.251*bow)@rx(-.129-.137*n-1.03*bow)
        head=R@rx(.344-.568*n+.165*bow)@rz(.216*(1-n))
        left=mix(hip+[-.281,.068,-.041],legs[0][1]+[-.019,-.025,.109],n)
        right=mix(hip+[.249,.041,-.076],[.289,.101,.394],n)
        right=mix(right,[.304,.452,.059],bow)
        right+=ease(2626,2662,f)*np.array([.137,.222,-.116])
        wind=w.cache['wind'][f%197]*.51+[.037,-.044,.02]
        w.upper(f,hip,R,head,wind,[(left,[.012,.871,-.21],[-.42,0,1],[-.69,-.7,.164]),
            (right,mix([.34,.162,-.78],[.438,.846,-.263],bow),mix([1,.11,.078],[.02,0,1],bow),[.871,-.378,.233])])
        hand=r.hands[1]
        if not hasattr(w,'raw'):w.raw=vertices(hand.data)
        A=np.array(hand.matrix_basis);q=w.raw@A[:3,:3].T+A[:3,3]
        q[:,2]-=(np.min(q[:,2])-.00026)*ease(2551,2574,f)*ease(2671,2631,f)*ease(-.041,.071,-w.raw[:,0])
        q[:,2]=.00019+.00136*np.logaddexp(0.,q[:,2]/.00136)
        update(hand,(q-A[:3,3])@np.linalg.inv(A[:3,:3]).T)
        tip=at_world(hand,[-.102,-.011,-.012])
        tip[2]=max(.00427,tip[2])
        u=np.linspace(0.,1.,235)
        Q=tip+np.c_[3.751*u**1.17+.063*np.sin(29*u),-.011*u+.47*u**1.85+.067*np.sin(21*u),u*0]
        Q[:,2]=.00344+(tip[2]-.00344)*np.maximum(0,1.-u*3.48)**2
        strand(line,Q)
        # A shimmer emerges in the sand under the actual fingers at 2574.
        pulse=ease(2573,2591,f)*ease(2674,2624,f)
        radius=.011+.637*ease(2574,2659,f)
        P=center+np.c_[np.cos(angle),np.sin(angle),0*angle]*radius
        strand(ring,P,pulse*(.88+.103*np.cos(17*angle))*(1.-.97*ease(2593,2620,f)*ease(.08,-.18,np.sin(angle))))
        lamp.data.energy=.002+pulse*(.929+.376*np.sin(.143*f))
        for i,(o,Q,T) in enumerate(cracks):
            strand(o,Q,(1.-T*.93)*ease(T-.021,T+.118,(f-2577-i*.73)/46)*pulse)
        age=np.clip((f-2574-t*52)/36,0,1)
        dist=.042+t*.293+age*.071
        P=center+np.c_[dist*np.sin(TAU*yaw),dist*np.cos(TAU*yaw),4.*age*(1.-age)*(.022+.104*h)]
        ripples(P,.00289*(.37+weight)*np.sin(np.pi*age))
        k=key(f,[(2369,2.012,-2.441,4.912,.948,-.703,4.129,31),
           (2403,3.17,-1.356,4.026,.159,-1.827,2.39,32),
           (2423,4.256,-.981,2.963,.58,-2.314,1.411,33),
           (2442,4.721,-1.232,2.118,.72,-1.995,.714,33),
           (2483,4.341,-2.888,1.317,.439,-1.889,.514,37),
           (2516,3.746,-3.406,1.16,.339,-1.722,.419,40),
           (2558,2.178,-2.125,.453,1.017,-1.297,.104,48),
           (2589,1.704,-1.735,.434,1.083,-1.14,.012,52),
           (2625,1.903,-1.622,.427,1.11,-1.123,-.031,52),
           (2662,2.354,-1.536,.53,1.133,-1.121,-.051,45)])
        lens(c,k[:3],k[3:6],k[-1],6.37,.113*np.sin(.043*(f-2369))*ease(2504,2437,f))
        return dict(hand_min=float(q[:,2].min()),knee=float(legs[1][1][2]),pulse=float(pulse))
    return pose
