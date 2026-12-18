"""Gate, dry seed heads, the open eaves and the last step into the approved walk."""
from choice import *
from sets import *
def field():
    horizon(.26,.06,(-.289,1,.057),(.129,.11,.194))
    light('Light through timber','SUN',(-.45,.85,.193),4.56,(1,.524,.306),.067)
    light('Sky on the iron','AREA',(.871,-2.314,2.451),74,(.554,.642,1),2.34,(0.,.1,.88))
    x,y=np.meshgrid(np.linspace(-64,64,244),np.linspace(-23,109,384))
    h=ease(2.7,18.,y)*(.821+1.311*np.sin(.382*y+.671*np.sin(.443*x))+.515*np.sin(.229*x+.347*y))
    grid('Sand outside',np.stack([x,y,h-.005],2),stone('Cold sand',(.287,.191,.196),7.13,.002),wrap=False)
def clumps():
    rng=np.random.default_rng(197)
    straw=[fabric('Hay',col,187,.12) for col in ((.482,.268,.079),(.674,.423,.189),(.326,.169,.049))]
    blades=[]
    for x,y in [(-.31,.24),(-.22,.39),(.016,.221),(.17,.06),(.29,.372),(.66,.319),(.82,.376),(1.19,.46),(-1.17,.513)]:
        a,l,w,lean,dx,dy=rng.random((6,89));a*=TAU
        r=.19*lean;t=np.linspace(0,1,12)[None,:]
        h=.079+.438*l
        X=x+.213*(dx-.5);Y=y+.121*(dy-.5)
        p=np.stack([X[:,None]+(r*np.cos(a))[:,None]*t**1.56,Y[:,None]+(r*np.sin(a))[:,None]*t**1.56,h[:,None]*(t-.207*lean[:,None]*t**3)],2)
        for j in range(3):
            A=p[j::3]
            blades.append((cord('Dry grass',A,straw[j],.00213,rad=np.linspace(1.,.081,12)),A))
        for i in range(0,89,5):
            e=p[i,-1];d=unit(e-p[i,-2]);tr=np.cross(d,[0.,1.,0])
            paths=[np.stack([e-d*.037,e+d*.027])]
            for j in range(6):
                pt=e+d*(.008*j-.034)
                paths.append(np.stack([pt,pt+d*.03+tr*.009*(-1)**j]))
            head=cord('Seeds',paths,straw[1],.00223)
            blades.append((head,np.array(paths)))
    def wind(f):
        for o,A in blades:
            for s,q in zip(o.data.splines,A):
                p=q.copy();z=p[:,2]
                p[:,0]+=(.077+.075*np.sin(4*p[:,0]+f*.096)+.367*np.exp(-((f-689-13*p[:,0])/5.6)**2))*z*z
                s.points.foreach_set('co',np.c_[p,np.ones(len(p))].astype('f').ravel())
            o.data.update_tag()
    return wind
def arrival(k):
    c=camera();wood=pine()
    dark=mat('Old iron',(.052,.032,.023),.411,.26,.659)
    rust=stone('Flaked iron',(.239,.074,.019),97,.0017)
    lime=stone('Limestone',(.317,.232,.191),6,.0051)
    field()
    if k=='grass':
        for j in range(8):
            for i in range(-7,9):box('Lower courses',(.436*i+.192*(j%2),.748,.09+j*.188),(.425,.371,.181),lime,.011)
        blow=clumps()
        line=fil('Thread',201,silk(),.0042)
        def grass(f):
            t=np.linspace(0.,1.,201)
            u=(f-667)/41.
            p=np.c_[t*2.46-1.23,.036+.17*np.sin(5*t+f*.12),.021+.178*ease(.14,.8,t)]
            p[:,2]+=.089*np.sin(13*t+f*.14)+.69*(u-.5)
            p[:,2]=np.maximum(.004,p[:,2])
            strand(line,p);blow(f)
            lens(c,[-.36+.391*u,-1.12,.169+.034*u],[.098+.203*u,.311,.226],48,3.7)
        return grass
    if k=='roof':
        nave();fix_nave()
        from grove import bough
        bough(lambda x,y:np.zeros_like(x),trail,leaf)
        # Rafters terminate in torn fibres. The gaps stay open to the sky.
        tile=stone('Weathered clay',(.243,.091,.056),18,.003)
        for j in range(-8,8):
            x=j*.47
            if j in (-4,-1,0,1,5):continue
            length=1.648 if j<-4 or j>5 else [.816,.341,.68,.511][j%4]
            theta=.369+.053*np.sin(1.8*j)
            beam=box('Rafter',(x,1.581-length*.5,2.374+length*.5*np.tan(theta)),(.108,length/np.cos(theta),.135),wood,.007)
            beam.rotation_euler.x=-theta
            for i in range(6):
                tip=np.array([x-.043+i*.016,1.58-length,2.397+length*np.tan(theta)])
                d=.049+(.128*np.sin(i*5+j)**2)
                trail('Splinter',[[*tip,.011],[*(tip+[.006,-d,.026]),.001]],wood)
            for i in range(int(length/.238)):
                if (i+2*j)%5==3:continue
                shingle=box('Broken roof edge',(x,1.464-.239*i,2.54+.239*i*np.tan(theta)),(.474,.296,.049),tile,.018)
                shingle.rotation_euler.x=-theta+.074*(i%3)
        for i in range(-3,4):
            if i in (1,2):continue
            mid=1.85*i+1.855
            for j in range(-6,7):
                xx=mid+j*.145
                low=1.332+np.sqrt(max(0,.875**2-(j*.145)**2))
                if abs(xx)<.545:continue
                box('Stone under eaves',(xx,1.671,(low+2.263)*.5),(.144,.339,2.263-low),lime,.004)
        for x,w in [(-2.226,3.29),(2.359,3.59)]:box('Wall plate',(x,1.68,2.264),(w,.365,.214),wood,.009)
        def roof(f):
            u=ease(707,749,f)
            lens(c,[.527-.549*u,-2.81+.28*u,.798],[.273-.55*u,1.393,2.037+.573*u],37.,6.82)
        return roof

    w=Woman();r=w.r;w.d.walk(w.cache,5);rim(r.root,.58)
    thread=fil('Thread',194,silk(),.005)
    for side,x in [(-1,-.487),(1,1.189)]:
        box('Weathered post',(x,0,.704),(.171,.206,1.43),wood,.013)
        for j in range(7):
            for i in range(6):box('Boundary',(x+side*(.298+.478*i),.04,.093+.194*j),(.468,.343,.186),lime,.011)
    rng=np.random.default_rng(421)
    tufts=[]
    for xx in (-.638,1.281,1.873,-1.52):
        for _ in range(70):
            x=xx+rng.normal(0,.094);z=rng.uniform(.053,.37);a=rng.normal(0,.063)
            tufts.append([(x,-.256,0),(x+.32*a,-.268,z*.67),(x+a,-.308,z)])
    cord('Stubble',tufts,mat('Dried husks',(.512,.294,.083)),.003,rad=[1.,.61,.09])
    pivot=obj('One surviving hinge');pivot.location=(1.084,0.,1.145)
    leaf0=obj('Dropped gate',None,pivot)
    for j in range(9):
        x=-.083-j*.162
        plank=box('Grey oak',(x,0,-.411+.03*np.sin(4*j)),(.15,.059,1.11+.065*np.cos(j*5.2)),wood,.006,leaf0)
        plank.rotation_euler.y=.019*np.cos(3*j)
        for i in (-.838,-.061):
            sphere('Square nail',(x,-.064,i),(.012,.006,.012),dark,leaf0,12)
        for i in range(3):
            v=np.linspace(-.933,.064,21)
            q=np.c_[x-.047+.037*i+.004*np.sin(19*v+i),v*0-.031,v]
            cord('Split grain',[q],dark,.0016,leaf0)
    for z in (-.846,-.071):box('Gate rail',(-.731,-.041,z),(1.439,.043,.116),wood,.005,leaf0)
    box('Brace',(-.723,-.065,-.454),(1.476,.043,.091),wood,.004,leaf0).rotation_euler.y=.525
    box('Hinge strap',(-.237,-.093,-.061),(.612,.027,.093),dark,.012,leaf0)
    box('Torn strap',(-.23,-.089,-.848),(.328,.031,.078),dark,.012,leaf0)
    for z in (1.118,.273):
        box('Pintle',(1.091,-.083,z),(.053,.065,.174),dark,.019)
        box('Anchor',(1.184,-.091,z),(.191,.055,.089),rust,.01)
    script=D.curves.new('Old lettering','FONT')
    script.body='aditazzz';script.size=.073;script.extrude=.00051
    script.bevel_depth=.00067;script.bevel_resolution=2
    script.font=D.fonts.load(str(Path(__file__).resolve().parent.parent/'film_S2/EBGaramond-SemiBold.ttf'))
    script.materials.append(mat('Chalk in grain',(.551,.339,.151)))
    put(obj('Carved name',script,leaf0),[-1.118,-.089,-.256],ry(.525)@rx(np.pi/2))
    hook=obj('Broken latch',None,leaf0);hook.location=(-1.275,-.1,-.33)
    box('Latch plate',(-1.278,-.054,-.333),(.195,.036,.166),rust,.009,leaf0)
    box('Hanging tongue',(-.131,-.019,.0),(.314,.037,.068),dark,.007,hook)
    for j in range(4):
        box('Sheared end',(-.292-.011*(j%2),-.019,-.024+.016*j),(.037,.033,.018),rust,.003,hook)
    box('Broken spur',(-.256,-.04,.044),(.053,.036,.071),rust,.012,hook)
    for x in (-1.345,-1.211):
        for z in (-.387,-.273):sphere('Old fixing',(x,-.081,z),(.014,.012,.014),dark,leaf0,12)
    sphere('Rivet',(0,-.043,0),(.027,.014,.027),rust,hook)
    box('Empty catch',(-.457,-.121,.795),(.137,.043,.131),dark,.007)
    cord('Keeper',[[(-.502,-.139,.824),(-.502,-.196,.824),(-.417,-.196,.824),(-.417,-.141,.824)]],rust,.015)
    def gate(f):
        j=f-586;w.d.walk(w.cache,j);J=w.cache['j'][j]
        origin=np.array([-.111,r.root.location.y-1.283,0.])
        r.root.location=origin
        push=ease(606,646,f);release=ease(638,665,f)
        pivot.rotation_euler.z=-.031-1.206*push+.128*release
        leaf0.rotation_euler.y=-.078-.012*np.sin(.143*f)
        hook.rotation_euler.y=-1.166-.371*np.sin(.229*(f-611))*(.19+push)
        reach=ease(594,612,f)*ease(647,631,f)
        target=at_world(leaf0,[-.918,-.102,-.091])-origin
        hand=mix(J[14],J[12]+unit(target-J[12])*min(.546,np.linalg.norm(target-J[12])),reach)
        elbow=ik(J[12],hand,[.49,-.56,-.86],.294,.278)
        w.d.limb('Sleeve',J[12],elbow,hand,True,1)
        r.hand(1,hand,mix(unit(hand-elbow),[.07,.19,.93],reach),[.637,-.91,.03],.847)
        grip=at_world(r.hands[1],[-.104,-.01,-.014])
        silk_trail(thread,grip,f,origin)
        if f<633 or f>=652:
            t=min(1.19,(f-592)/41.)
            lens(c,[1.371-.441*t,-5.92+.58*t,1.206],[-.479,-.123,.854],40.,5.41)
        else:
            t=(f-633)/34.;pt=at_world(hook)
            R=rz(pivot.rotation_euler.z)@ry(leaf0.rotation_euler.y)
            lens(c,pt+R@[-.153-.352*t,-1.31,.251],pt+R@[-.037,.01,-.015],45.,6.4)
        return dict(hinge=float(pivot.rotation_euler.z),latch=at_world(hook).tolist())
    return gate
