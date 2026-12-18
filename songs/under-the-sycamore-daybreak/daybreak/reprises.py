"""Additional beats in the director's pass."""
from stage import *
def stones():
    from actors import Woman
    from sets import horizon
    c=camera();w=Woman();w.d.walk(w.cache,30);r=w.r;r.root.location=(0,0,0)
    horizon(.26,.12,(-.447,1,.034),(.136,.106,.174))
    light('First cold light','AREA',(.468,.831,1.986),11.4,(.62,.78,1.),.714,(.154,.07,.97))
    light('Rim of the pocket','AREA',(-.136,-.686,1.337),17.,(1,.523,.278),.58,(.162,.064,.961))
    # Use the five intervals of the fitted welt for the mouth of the pocket.
    P=w.cache['cloth'][30].astype(float)
    edge=np.array([P[18+i,10+i] for i in range(6)])
    centre=edge.mean(0);normal=unit(np.array([.884,.469,0.]))
    across=unit(np.cross([0,0,1],normal))
    C=centre+.008*normal
    u,v=np.meshgrid(np.linspace(-1.,1.,63),np.linspace(0.,1.,38))
    base=C+u[:,:,None]*.087*across+np.stack([0*u,0*u,.024*u-.137*v],2)
    welt=fabric('Pocket lining',(.109,.064,.038),243,.23)
    piping=mat('Hand stitching',(.405,.265,.146))
    fabric0=grid('Pocket mouth',base,welt,r.root,wrap=False,subdiv=1,thick=.003)
    seam=fil('Turned edge',63,w.d.trim,.0028,r.root)
    seam2=fil('Saddle stitch',63,piping,.0007,r.root)
    stones=[]
    for j,s in enumerate((-1,1)):
        m=mat('Obsidian' if not j else 'Milk quartz',(.019,.014,.028) if not j else (.897,.841,.733),.237,.017,.089)
        emboss(m,texture(m,node(m,'TexCoord').outputs['Generated'],28,3),.19,.00014)
        o=sphere('Stone',C,(.025,.022,.029),m,r.root,48)
        q=vertices(o.data);q*=1.+.078*np.cos(q[:,1:2]*4+q[:,2:3]*1.93+3*j)
        update(o,q);stones.append(o)
    thread=fil('Thread',124,silk(),.00233)
    def pose(f):
        u0=ease(1238,1261,f);squeeze=ease(1244,1261,f)
        pocket=base+normal*(.024+.052*(1-u**6)*(1-v**4)-.004*squeeze)[:,:,None]
        update(fabric0,pocket);strand(seam,pocket[0]);strand(seam2,pocket[2]+normal*.002)
        for j,s in enumerate((-1,1)):
            stones[j].location=C+normal*.026+s*.032*across+[0,0,.011+s*.009-.033*squeeze]
        J=w.cache['j'][30];sh=J[12]
        wrist=C+normal*(.149-.081*u0)+across*(-.116+.047*u0)+[0,0,.12-.049*u0]
        el=ik(sh,wrist,[1,-.47,-.59],.294,.278)
        w.d.limb('Sleeve',sh,el,wrist,True,1)
        r.hand(1,wrist,across*.612+[0.,0.,-.931],normal,.847)
        point=at_world(r.hands[1],[-.115,-.012,-.018])
        t=np.linspace(0,1,124)
        strand(thread,point+np.c_[.041*t,.073*t+.014*np.sin(7*t),-.774*t])
        eye=C+.59*normal+across*(.081-.132*(f-1225)/37)+[0,0,.237]
        lens(c,eye,C-across*.138+[0,0,-.016],51.,9.3)
        return dict(pocket=float(squeeze))
    return pose

def omen(action):
    # A broad-winged hawk banks through the warm band immediately before the gust.
    base=obj('Hawk')
    umber=mat('Dark remiges',(.022,.012,.014),.89)
    sienna=mat('Rust underside',(.145,.049,.017),.82)
    tawny=mat('Buff bars',(.383,.212,.094))
    sphere('Mantle',[0.,0,0],(.078,.218,.071),umber,base)
    sphere('Crown',[0.,.186,.024],(.055,.072,.053),sienna,base)
    sphere('Breast',[0.,.074,-.031],(.068,.138,.046),tawny,base)
    beak=grid('Hooked bill',sweep(catmull([[0,.219,.013],[0,.269,.021],[0,.284,-.021]],7),.019,16,[1,0,0]),umber,base)
    wings=[]
    for s in (-1,1):
        o=obj('Wrist',None,base);wings.append(o)
        a,b=np.meshgrid(np.linspace(0,1,33),np.linspace(0,1,23))
        p=np.stack([s*(.035+.514*a),.156-.286*b+.036*np.sin(np.pi*a)-.088*a*a,.061*np.sin(np.pi*a)+.027*np.sin(np.pi*b)],2)
        grid('Arm wing',p,sienna,o,wrap=False,thick=.012)
        for i in range(18):
            v=i/17
            start=np.array([s*(.056+.465*v),-.065+.107*v**5,.026*np.sin(v*np.pi)])
            end=np.array([s*(.109+.573*v+.055*v**6),-.221+.077*v+.267*v**6,-.052*v**5])
            plume(o,start,end,.026+.013*v,umber if i%3 else sienna)
    for i in range(9):
        a=(i-4)/4
        plume(base,[a*.032,-.124,.009],[a*.134,-.387+.039*a*a,.002],.027,sienna if abs(a)<.55 else umber)
    def pose(f):
        info=action(f) or {}
        c=scene().camera;M=np.array(c.matrix_basis)
        u=(f-3306)/73.
        centre=np.array([-6.62+7.85*u,1.507-.223*np.sin(5.5*u)+2.584*ease(.79,1.,u),-11.74+1.72*np.sin(np.pi*u)])
        R=np.column_stack([[0,0,1],[1,0,0],[0,1,0]])@rz(.471*np.sin(5.41*u))@ry(.48+.39*np.sin(3.84*u))
        put(base,M[:3,3]+M[:3,:3]@centre,M[:3,:3]@R,1.12)
        for s,o in zip((-1,1),wings):o.rotation_euler.y=s*(.167+.682*np.cos((f-3314)*.251)*ease(3361,3341,f))
        return info
    return pose
def plume(parent,start,end,w,m):
    start=np.array(start);end=np.array(end)
    n=unit(np.cross(end-start,[0.,0.,1.]))
    a,t=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,21))
    g=.37+.64*np.sin(np.pi*t)**.57
    p=start+(end-start)*t[:,:,None]+(g*a*w)[:,:,None]*n
    p[:,:,2]+=.008*(1-a*a)*g
    grid('Flight feather',p,m,parent,wrap=False,thick=.0018)

def metal(home):
    # The inclusion is a shallow stratum. All offsets here are in metres,
    # independent of the planet mesh in the original shot.
    lead=mat('Lead into gold',(.111,.116,.146),.247,0.,.893)
    bs=shade(lead)
    a=np.linspace(0,TAU,141,endpoint=False)[None,:];t=np.linspace(.002,1,33)[:,None]
    r=t*(.058+.006*np.cos(3*a)+.003*np.sin(8*a))
    x=.021+r*np.cos(a);y=-.054+.693*r*np.sin(a)
    z=.0049*(1-t*t)+.00078*np.sin(12*a+17*t)
    ore=grid('Ground seam',np.stack([x,y,z],2),lead)
    feeder=[fil('Filaments in the palm',221,emissive('First light',(1,.411,.046),3.8),.00124) for _ in range(6)]
    spark=light('Glimmer of ore','POINT',(.003,-.067,.048),0.,(1,.419,.063),.042)
    def pose(f):
        info=home(f)
        set0=ease(5417,5437,f)*ease(5490,5469,f)
        hit=ease(5453,5455,f)
        ore.location.z=-.008*(1-set0)
        shade0=(1-hit)*np.array([.089,.094,.117])+hit*np.array([.978,.436,.041])
        bs.inputs['Base Color'].default_value=(*shade0,1)
        bs.inputs['Emission Color'].default_value=(1.,.39,.043,1.)
        bs.inputs['Emission Strength'].default_value=float(1.68*hit*set0)
        spark.data.energy=float(1.246*np.exp(-((f-5455)/4.72)**2))
        # A still half-beat in the sand. The push-off follows the same grid
        # as the first visible map line and eases back to the H3 response.
        home.planet.on.default_value=float(ease(5453,5455,f))
        home.glow.data.energy*=float(1-.836*ease(5434,5445,f)*ease(5454,5452,f))
        for i,o in enumerate(feeder):
            u=np.linspace(0,1,221);dist=(.168+.034*np.cos(7.76*i))*u
            theta=TAU*(i+.144*np.sin(12*u+i*2.36)+.172*np.cos(23*u+i)+.37*u)/6
            q=np.c_[.011+dist*np.cos(theta),-.041+dist*np.sin(theta),u*0+.001]
            strand(o,q,ease(u-.09,u+.09,(f-5453)*.041)*ease(5488,5471,f)*np.sin(u*np.pi)**.38)
        return dict(info,gold=float(hit))
    return pose
