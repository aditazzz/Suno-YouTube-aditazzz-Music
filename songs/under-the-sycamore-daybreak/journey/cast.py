"""Ridge and bridge cast. Profiles and fingers bound from the evaluated Rain mesh.
All motion specified in metres above planted soles."""
from actors import *
from sets import horizon,rim,silk_trail
from ride import Print,Foot

def ringline(P,r,ratio=1.,n=28,wrinkle=.016):
    t=np.linspace(0,1,len(P))[:,None]
    a=np.arange(n)[None,:]*TAU/n
    R=np.asarray(r)[:,None]*(1.+wrinkle*np.sin(8*a+2*t)+.85*wrinkle*np.cos(5*a-11*t)+.024*np.sin(28*t+2*np.sin(a*3)))
    return np.asarray(P)[:,None,:]+np.stack([R*np.cos(a),R*ratio*np.sin(a),R*.029*np.sin(7*a+t*8)],2)

def cut_sleeve(A,B,C,r,n=24):
    s=np.linspace(0,1,30)[:,None]
    p=A+np.minimum(2*s,1)*(B-A)+np.maximum(0,2*s-1)*(C-B)
    p+=np.exp(-((s-.5)/.068)**2)*(A-2*B+C)*.026
    j=np.interp(s.ravel(),[0,.11,.39,.46,.51,.58,.78,.89,.931,.946,.996,1.],[.84,1,.81,.812,.767,.796,.688,.75,.73,.57,.58,.47])
    j*=r*(1.+.051*np.sin(50*s[:,0])*ease(.23,.41,s[:,0]))
    # Carry a smooth cross section around the bend even at a vertical sleeve.
    axis=unit(np.gradient(p,axis=0));b=unit(np.cross(axis[0],[0,1,.042]))
    vs=[]
    for v in axis:
        b=unit(b-(v@b)*v);vs.append(b)
    vs=np.array(vs);u=np.cross(vs,axis)
    a=np.arange(n)[None,:,None]*(TAU/n)
    return p[:,None]+j[:,None,None]*(1.+.046*np.sin(a*7+8*s[:,:,None]))*(np.cos(a)*vs[:,None]+np.sin(a)*u[:,None])

class Person(Tailor):
    def __init__(self,r,index,base,yaw,sz):
        self.i=index
        bridge=index==5
        self.root=put(obj('Stranger' if bridge else 'Witness'),base,rz(yaw),sz)
        super().__init__(self.root)
        t=[.73,.56,1.,.66,.87,1.][index]
        self.cloth=fabric('Woven shirt',np.array([.044,.033,.054] if not bridge else [.094,.087,.108])*t,183,.121)
        self.pants=fabric('Twilled trouser',(.019,.019,.036),244,.082)
        self.skin=mat('Face in shade',np.array([.071,.046,.045] if not bridge else [.188,.114,.072])*t,.671,.046)
        self.hair=mat('Hair in shadow',(.018,.012,.022),.63,.142)
        self.scarf=fabric('Woven scarf',(.139,.124,.159) if bridge else (.064,.055,.086),119,.155)
        self.pivot=obj('At the ear',None,self.root)
        me=D.objects['Rain · head'].data.copy();me.materials.clear();me.materials.append(self.skin)
        V=vertices(me);jaw=ease(-.032,-.109,V[:,2]);neck=ease(-.094,-.174,V[:,2])
        V[:,0]*=1.+jaw*(.16 if index%2 or bridge else -.018)
        V[:,1]+=jaw*(.017 if index%2 else .005)*ease(.055,.11,V[:,1]);V[:,2]=np.maximum(V[:,2],-.161)
        # Open the jaw slightly in the laugh. Break up repeated profiles.
        V[:,2]-=jaw*ease(.056,.076,V[:,1])*(.021 if index in (1,4,5) else .012)
        V[:,1]+=(.009+.002*index)*np.exp(-((V[:,2]+.032)/.017)**2)*ease(.089,.121,V[:,1])
        self.head=obj('Profile',me,self.pivot);update(self.head,V)
        for side in (-1,1):
            sphere('Eye in shade',[side*.043,.086,.000],[.027,.026,.018],self.hair,self.pivot,12)
        # Hairline falls below the occiput. Curled ends follow this cap.
        t,a=np.meshgrid(np.linspace(.001,1.,21),np.arange(48)*TAU/48,indexing='ij')
        q=t*(1.743-.639*np.sin(a)+.091*np.sin(7*a)+.029*np.sin(17*a))
        L=.117+.006*np.sin(a*9+t*4)
        Q=np.stack([L*np.cos(a)*np.sin(q),-.012+L*1.13*np.sin(a)*np.sin(q),.013+.142*np.cos(q)],2)
        grid('Hairline',Q,self.hair,self.pivot)
        if index in (0,3):sphere('Chignon',[0,-.132,.037],[.084,.089,.083],self.hair,self.pivot)
        if index==2:
            for sg in (-1,1):
                sphere('Loose waves',[sg*.089,-.07,-.063],[.062,.096,.17],self.hair,self.pivot)
        if index in (1,4,5):
            rng=np.random.default_rng(513+index)
            for j in range(27):
                p=Q[rng.integers(4,20),rng.integers(48)]
                sphere('Loose curl',p,[.032,.037,.034],self.hair,self.pivot,10)
        if bridge:
            sphere('Short beard',[0,.065,-.088],[.081,.056,.073],self.hair,self.pivot)
        self.hands=[]
        for k in (0,1):
            me=r.hands[k].data.copy();me.materials.clear();me.materials.append(self.skin)
            self.hands.append(obj('Knuckles',me,self.root))
        self.wide=[.173,.206,.168,.19,.216,.226][index]
        self.knees=[]
        for j in range(2):
            s=2*j-1
            foot=np.array([s*(.161+.031*(index%2)),s*.068*(-1)**index,0])
            knee=foot+[s*.014,.115,.484]
            self.knees.append(knee)
            if not bridge:self.leg(j,foot,knee,np.array([s*.091,0,.894]),1.)
    def leg(self,j,foot,knee,hip,scale,angle=0):
        s=2*j-1
        R=rz(-.17*s)@rx(angle)
        # A soft leather shoe. Flat sole tangent to the ground.
        t=np.linspace(0,1,10);a=np.arange(28)[None,:]*TAU/28
        rr=np.interp(t,[0,.08,.26,.66,1],[.93,1.,1.,.857,.596])[:,None]
        x=.057*rr*np.cos(a);y=.145*rr*np.sin(a)+.052-.055*t[:,None]**2
        z=.003+t[:,None]*(.119-.047*np.sin(a))
        Q=np.stack([x,y,z],2)@R.T
        Q[:,:,2]-=Q[:,:,2].min()+.001
        self.surface('Walking shoe'+str(j),Q+foot,self.hair,thick=.004)
        A=foot+Q[-1].mean(0)
        self.surface('Trouser'+str(j),cut_sleeve(hip,knee,A,.099*scale),self.pants)
    def upper(self,hip,R,tilt,turn,arms):
        k=self.i;wide=self.wide
        t=np.linspace(0,1,25)
        p=np.c_[t*0,.017*np.sin(np.pi*t),-.114+.669*t]
        radius=wide*np.interp(t,[0,.04,.24,.49,.74,.838,.887,.962,1],[1.02,1.,.91,.9,1.,1.08,1.05,.46,.332])
        q=ringline(p,radius,.682,36,.041)
        q[:,:,2]+=.014*np.sin(9*t[:,None]+4*np.arange(36)*TAU/36)
        self.surface('Tunic',hip+q@R.T,self.cloth,subdiv=1,thick=.003)
        head=hip+R@[0,.031,.681]
        self.surface('Nape',sweep(np.linspace(hip+R@[0,0,.449],head,13),np.full(13,.071)),self.skin)
        put(self.pivot,head,R@rz(turn)@rx(tilt),.87+.045*(k%2))
        for j in range(2 if k in (1,3,5) else 1):
            a=np.linspace(.0,TAU,61)
            Q=np.c_[.119*np.cos(a),.103*np.sin(a)+.026,.511-.044*np.sin(a)+.034*j+.026*np.cos(a+j*2)]
            self.surface('Cowl'+str(j),hip+sweep(Q,.044+.01*np.sin(a*3+j),16,[0,0,1])@R.T,self.scarf)
        for j,(w,hint,dir,up) in enumerate(arms):
            s=2*j-1
            sh=hip+R@[s*wide*.904,.0,.454]
            el=ik(sh,w,np.array(hint),.318,.293)
            self.surface('Elbow'+str(j),cut_sleeve(sh,el,w,.091),self.cloth,subdiv=1,thick=.004)
            x=unit(dir);y=unit(np.cross(up,x))
            put(self.hands[j],w,np.column_stack([-s*x,-s*y,np.cross(x,y)]),.951)
    def laugh(self,f):
        i=self.i;phase=f*.267+i*3.74
        u=ease(1254+7*i,1282+8*i,f)*ease(1478,1422,f)
        pulse=np.sin(phase)+.43*np.sin(1.72*phase+.71)
        nod=.5+.5*np.sin(.056*(f-1262)+i*2.1)
        forward=i in (0,3)
        bend=.133+(.591+.203*nod if forward else -.224*nod)*u+.045*pulse*u
        R=ry(.074*np.sin(.053*f+i))@rx(-bend)
        hip=np.array([.016*np.sin(phase),-.047-bend*.142,.912-.034*bend+.012*u*pulse])
        tilt=.171+u*((.351 if forward else .567)*nod+.083*pulse)
        arms=[]
        for j in (0,1):
            s=2*j-1
            if forward:
                w=self.knees[j]+[s*.029,.058,.11]
                w=mix(hip+[s*.268,.091,-.046],w,.51+.49*u)
                toward=[0,.69,-.73];up=[s*.44,.93,.11]
            elif i==2 and not j:
                w=hip+R@[-.042,.211,.482]+[0,0,.033*pulse]
                toward=[.54,-.28,.72];up=[-.2,1,.12]
            elif j==i%2 or i==4:
                w=hip+R@[s*.128,.201,.195]+[0,.026*nod,.036*pulse]
                toward=[-s,.07,.28];up=[.02,1,.04]
            else:
                w=hip+[s*(.329+.076*nod),.095,.014+.076*pulse]
                toward=[-.23*s,.22,-.85];up=[s,.31,.07]
            arms.append((w,[s*.72,-.68,-.43],toward,up))
        self.upper(hip,R,tilt,.316*np.sin(.03*f+i),arms)

def prelude(c):
    w=Woman();r=w.r;w.d.walk(w.cache,0)
    rim(r.root,.314)
    horizon(1.,bearing=(-.091,-1.,.015),ambient=(.077,.061,.129))
    light('The ridge','SUN',(-.119,-1.,.161),4.09,(1.,.54,.359),.069)
    edge_only(light('Towards the sun','AREA',(-.853,-1.37,1.92),21,(1.,.467,.27),1.54,(0,0,1.19),r.root),r.root)
    # The five bodies share the dune top, leaving a one-metre clear lane.
    group=[Person(r,k,[x,y,0],angle,size) for k,(x,y,angle,size) in enumerate([
          (-2.47,3.731,-1.839,.932),(-1.196,3.236,-1.314,1.029),(.95,3.1,1.947,.917),(1.94,3.65,1.272,.984),(2.86,3.107,2.033,1.085)])]
    for j,g in enumerate(group):
        edge_only(light('Narrow rim','AREA',(float(g.root.location.x)+(-1)**j*1.137,2.147,1.934),51,(1,.621,.486),.749,(float(g.root.location.x),3.235,1.13)),g.root)
    x,y=np.meshgrid(np.linspace(-45,45,212),np.linspace(-48,35,317))
    z=-.001-.136*np.maximum(-y-1,0.)-.056*np.maximum(abs(x)-3.35,0)
    z+=ease(4,17,-y)*(.84*np.sin(.42*x+.28*y)+.43*np.cos(x*.581+y*.378))
    grid('Pink ridge',np.stack([x,y,z],2),stone('Overlook sand',(.308,.177,.156),42,.00276),wrap=False)
    for j in range(4):
        x,v=np.meshgrid(np.linspace(-80,80,273),np.linspace(-1.,1.,32))
        y=-13.-14.*j+v*6.2-.72*np.cos(.48*x)
        z=(1.3+j*.61+.63*np.sin(x*.173+j*4.18)+.47*np.sin(.317*x+j*1.851))*(1.-abs(v)**1.24)-1.26
        grid('Beyond them',np.stack([x,y,z],2),mat('Distance',np.array([.159,.081,.117])*(1+j*.61)),wrap=False)
    line=fil('Thread',191,silk(),.0063)
    # Interpolate the walking performance at the actual quarter notes.
    timegrid=np.array(BEAT[68:85])*30
    def pose(f):
        j=int(np.rint(np.interp(f,timegrid,CLOCK[:17])))
        w.d.walk(w.cache,j);y=r.root.location.y
        for g in group:g.laugh(f)
        silk_trail(line,at_world(r.hands[1],[-.108,-.014,-.017]),f,[0,y,0],end=min(6.52,y+2.75),alt=lambda x,y:-.136*np.maximum(-y-1,0.))
        k=key(f,[(1262,-1.01,11.86,1.035,.12,2.726,.596,38),
                 (1337,.471,12.01,.894,.297,2.614,.573,39),
                 (1411,1.377,12.442,.674,.327,4.476,.671,44),
                 (1485,1.963,13.776,.542,.752,7.021,.712,49)])
        lens(c,k[:3],k[3:6],k[-1],8.1)
        return dict(step=float(w.cache['b'][j]),walk=j)
    return pose

def heel(c):
    """Match the incoming tread to the first print. Camera, lighting and
    coordinates at f1558 use an orthonormal change of basis from H2."""
    from ride_path import along
    G=rx(-np.pi/2)
    cache=load_walk()
    from types import SimpleNamespace
    lower=put(obj("Heel"),[0,0,0],scale=6.04)
    cloth=Dress(SimpleNamespace(root=lower,child=False))
    match=Foot()
    world=D.worlds.new('Pink at the rim');world.use_nodes=True;scene().world=world
    world.node_tree.nodes.get('Background').inputs[0].default_value=(.295,.154,.203,1)
    basis=obj('Down the print');before=set(scene().objects)
    print0=Print(emissive('Light through the footprint',(1,.481,.071),4.9))
    east=light('Over the print','AREA',(-1.32,-1.48,1.78),142,(1,.526,.391),2.,(0,0,.11))
    for name,x,y,z,energy,tint,sz in [('Backscatter',.261,1.6,2.377,156,(1,.523,.287),.80),
        ('Bounce off the sap',-.411,0,.31,62,(1,.472,.155),.46),('Skylight on the coat',-.31,-1.96,1.86,41,(.47,.59,.94),1.4),
        ('Daylight through a split',2.68,1.6,3.33,1140,(1,.351,.146),1.66),('In the grain',.437,1.6,.327,129,(1,.453,.123),1.16)]:
        light(name,'POINT',along(3.4+y,x,z),energy,tint,sz)
    for ob in set(scene().objects)-before:ob.parent=basis
    put(basis,[0,0,0],G)
    floor=grid('Continuing sand',np.array([[[x,y,-.0004] for x in (-96,96)] for y in (-96,96)]),print0.m,wrap=False)
    line=fil('Thread',191,silk(),.031)
    def pose(f):
        t=ease(1538,1556,f)
        j=f-1262
        J=cache['j'][j];b=float(cache['b'][j])
        offs=np.array([-.058+.055/6.04,(b-15)*STEP-.335+.665/6.04,.001])
        for k,boot in enumerate(cloth.shoes):
            p=(offs+J[18+k])*6.04;angle,_,yaw=J[20+k]
            rot=rz(yaw)@rx(angle)
            lo=np.min((boot.footbed*6.04)@rot[2])
            p[2]=max(p[2],-.017-lo)
            if k:
                p=mix(p,np.array([.055,.665,.096]),t);rot=interp(rot,rx(1.42-np.pi/2),t)
            ankle=boot.place(p/6.04,rot)
            hip,knee=J[9+6*k:11+6*k]+offs
            if k:knee=mix(knee,p/6.04+rot@[.086,.464,.407],t)
            cloth.jeans(hip,knee,ankle,2*k-1,rot)
            if k:
                o=cloth.parts['Twill1']
                q=vertices(o.data).reshape(93,44,3)
                # As the lens passes over her foot continue into the
                # exact insert cuff, with a consistent ring orientation.
                z=np.linspace(.81,.074,len(q))
                center=np.c_[.18*z,-.071+.34*z+.887*np.maximum(z-.106,0),z]
                u=np.arange(44)[None,:]*TAU/44
                X,Y=tube_frame(center,[1,0,0])
                cuff=center[:,None]+(.046+z*.026)[:,None,None]*(X[:,None]*np.cos(u)[:,:,None]-Y[:,None]*np.sin(u)[:,:,None])
                Q=p/6.04+cuff@rot.T
                update(o,mix(q,Q,ease(1543,1554,f)))
                for name in (' side fell',' edge',' hem stitch'):
                    cloth.parts['Twill1'+name].data.bevel_depth=.0012*ease(1546,1542,f)
        match.pose(f);put(match.root,[.055,.665,.096],rx(1.42-np.pi/2),6.04)
        for o in match.root.children_recursive:o.hide_render=f<1555
        for o in lower.children_recursive:o.hide_render=f>=1555
        # Silk is the free arc out of her swinging wrist, then on sand.
        a=(offs+J[14]+[.069,0,-.094])*6.04
        q=np.linspace(0,1,191)
        strand(line,np.c_[a[0]+ease(1547,1554,f)*2.83*ease(0.,.19,q)+1.23*q+.38*np.sin(q*11-.113*f)*q,a[1]-q*18,a[2]*np.maximum(0.,1.-q*2.97)**1.85+.021])
        print0.pose(f)
        print0.line.hide_render=f<1554
        for ob in print0.tread:ob.hide_render=f<1540
        floor.location.z=-.165*ease(1530,1544,f)
        # Fade the displaced print in underneath the settling last.
        print0.sheet.location.y=.192*(1.-ease(1530,1540,f))
        print0.sheet.hide_render=f<1530
        k=key(f,[(1485,-1.329,-18.98,4.391,-.946,-11.786,.39,36),
              (1504,-1.112,-15.391,4.86,-.842,-8.36,.31,39),
              (1522,-.78,-11.12,5.813,-.871,-4.73,.174,39),
              (1539,-.645,-5.336,5.71,-.581,-.42,.051,34),
              (1549,-.202,-1.479,4.421,-.134,.047,-.674,28),
              (1558,0,.08,3.67,0,.053,-1.03,26)])
        eye=k[:3];target=k[3:6];F=unit(target-eye)
        x=unit(np.cross(F,[0,1,0]));up=np.cross(x,F)
        put(c,eye,np.column_stack([x,up,-F]));c.data.lens=k[-1];c.data.sensor_width=36
        c.data.dof.aperture_fstop=4.31;c.data.dof.focus_distance=float(mix(norm(eye-target)[0],eye[2],t))
        east.location=mix(np.array([-4.,-5.,offs[1]*6.04+3.54]),np.array([-1.32,-1.48,1.78]),t)
        east.data.energy=mix(731.,142.,t)
        east.rotation_euler=(Vector((0,0,mix(offs[1]*6.04,.11,t)))-east.location).to_track_quat('-Z','Y').to_euler()
        return dict(walk=j,step=b,portal=eye.tolist())
    return pose
