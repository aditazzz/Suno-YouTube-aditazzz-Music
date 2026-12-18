"""First light through amber. Camera palette separate from the low sky illumination."""
from stage import *
from clockwork import HERE
from sand import FIRST_BLUE
def horizon(pink=.6,amber=0,bearing=(-.17,1.,.012),ambient=(.088,.092,.205),power=1.):
    w=scene().world=D.worlds.new('The light before sunrise')
    w.use_nodes=True
    P=node(w,'TexCoord').outputs['Generated']
    xyz=node(w,'SeparateXYZ');link(w,P,xyz.inputs[0])
    blue=np.array([[.24,.176,.268],[1.49,.623,.392],[.851,.506,.583],[.237,.22,.384],[.082,.159,.373],[.046,.074,.189]])
    blush=np.array([[.44,.205,.315],[2.29,.72,.435],[1.27,.43,.428],[.619,.218,.341],[.163,.136,.309],[.052,.051,.169]])
    apricot=np.array([[.631,.27,.194],[2.53,1.04,.49],[1.45,.53,.32],[.537,.261,.287],[.158,.158,.292],[.043,.081,.19]])
    palette=mix(mix(blue,blush,pink),apricot,amber)
    grad=ramp(w,mapping(w,xyz.outputs['Z'],-.25,.54),list(zip([0,.186,.272,.436,.712,1.],palette*power)))
    p=node(w,'VectorMath');p.operation='DISTANCE';link(w,P,p.inputs[0]);p.inputs[1].default_value=unit(bearing)
    radius=p.outputs['Value']
    for reach,col in [(.53,(.61,.176,.081)),(.249,(1.83,.643,.215)),(.104,(6.1,2.81,.877))]:
        grad=blend(w,mapping(w,radius,reach,.014),grad,(*np.multiply(col,power),1),'ADD')
    out=blend(w,node(w,'LightPath').outputs['Is Camera Ray'],(*ambient,1),grad)
    link(w,out,w.node_tree.nodes.get('Background').inputs[0])
    return w

def rim(r,strength=1.):
    edge_only(light('Sky in her curls','AREA',(-1.53,1.64,1.91),181*strength,(1,.508,.29),1.01,(0,0,1.28),r),r)
    edge_only(light('Reflected warmth','AREA',(.927,1.34,1.644),68*strength,(1,.636,.423),1.12,(0,0,1.36),r),r)
    edge_only(light('Blue on wool','AREA',(.738,-1.93,2.461),34*strength,(.612,.719,1.),2.84,(0,0,1.19),r),r)
def silk_trail(line,hand,f,base,alt=None,heading=0,side=1.,end=6.7):
    t=np.linspace(0,1,len(line.data.splines[0].points))
    d=t*end
    p=np.stack([side*(.621+.105*np.sin(3.7*d-.049*f)+.073*np.sin(d*5.43-.127*f)+.176*d),-d,d*0],1)@rz(heading).T+base
    p[:,:2]=mix(hand[:2],p[:,:2],ease(0,1.08,d)[:,None]**.54)
    y=alt(*p[:,:2].T) if alt is not None else 0.
    p[:,2]=mix(hand[2],y+.0037,1.-np.maximum(0.,1-d/1.314)**1.94)
    strand(line,p)
def stone_floor():
    # The approach and two ruined side aisles. All displaced stones cut
    # the underlying silt. A clear level strip runs up to the sleeper.
    rng=np.random.default_rng(2709)
    stone0=stone('Quartz drift',(.298,.214,.205),6.5,.002)
    grid('Threshold',np.array([[[x,y,-.001 if y<-1.92 else -.061] for x in (-160,160)] for y in (-160,-2.14,-1.91,160)]),stone0,wrap=False)
    rubble=[stone('Weathered limestone',np.array([.21,.164,.154])*k,5.12,.005) for k in (.81,1.,1.23)]
    for sg in (-1,1):
        for j in range(6):
            base=np.array([sg*3.13,1.64-j*2.19,0.])
            n=[7,7,7,4,2,1][j]
            for k in range(n):
                u=.241+.069*(k in (0,6))
                block('South arcade',[base+[x*u,y*u,z] for z in (.219*k-.027,.219*k+.188) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],rng.choice(rubble),.015)
            if j<2:
                for k in range(17):
                    a,b=np.pi*np.array([k+.019,k+.981])/17
                    block('Stone ring',[base+[x,-1.095+r*np.cos(t),1.505+r*np.sin(t)] for x in (-.242,.242) for r,t in ((.817,a),(1.194,a),(1.194,b),(.817,b))],rng.choice(rubble),.013)
    # Shared meshes. Each pile sits into the floor, with the highest
    # ridges of sand between displaced pavers.
    stones=[]
    for i in range(5):
        q=rng.uniform(-.028,.028,(8,3))+np.array([[x,y,z] for z in (-.14,.135) for x,y in ((-.25,-.17),(.25,-.17),(.25,.17),(-.25,.17))])
        block('Spall '+str(i),q,rng.choice(rubble),.014)
        stones.append(D.objects['Spall '+str(i)])
    for i in range(114):
        o=stones[i] if i<5 else obj('Rubble',stones[i%5].data)
        if i>=5:
            m=o.modifiers.new('Broken arris','BEVEL');m.width=.011;m.segments=2
        z=rng.uniform(.12,1.06)
        put(o,[(-1)**i*rng.uniform(1.39,3.2),rng.uniform(-8.56,.88),-.021],rz(rng.uniform(0,TAU))@rx(rng.uniform(-.45,.42)),z)
    for j in range(7):
        for i in range(-4,5):
            x=.587*i+.153*(j%2);y=-.497-.504*j
            if abs(x)<1.08 and j>=4 or j<3 and abs(x)<.96:continue
            block('Split paving',[[x+u,y+v,z] for z in (-.12,.013+rng.uniform(-.011,.015)) for u,v in ((-.29,-.245),(.29,-.245),(.29,.245),(-.29,.245))],rng.choice(rubble),.003)
    bark=stone('Exposed root',(.162,.09,.049),27,.002)
    for x,sg in [(-.97,-1),(.52,1)]:
        p=np.array([[x,-.27,-.028,.015],[x+.091*sg,-.726,.022,.034],[x+.27*sg,-1.1,.047,.044],[x+.29*sg,-1.45,.019,.041],[x+.48*sg,-1.67,.024,.029],[x+.514*sg,-2.33,-.063,.009]])
        trail('Under paving',p,bark)
        for i in range(1,4):
            P=p[i,:3];trail('Fork',[[*P,.018],[*(P+[-sg*.218,-.17,.006]),.012],[*(P+[-sg*.372,-.299,-.097]),.004]],bark)
def canopy():
    bark=D.materials['Sycamore · shedding bark']
    greens=[m for m in D.materials if m.name.startswith('Plane · young leaves')]
    rng=np.random.default_rng(671)
    blades=[]
    for j,m in enumerate(greens):
        name='Plane blade '+str(j);leaf(name,[0,0,0],np.eye(3),1.,m)
        blades.append(D.objects[name])
        bs=shade(m);n=node(m,'BsdfTranslucent')
        n.inputs[0].default_value=(*(.68*np.array(bs.inputs['Base Color'].default_value[:3])),1.)
        joint=node(m,'AddShader');link(m,bs.outputs[0],joint.inputs[0]);link(m,n.outputs[0],joint.inputs[1]);link(m,joint.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
    used=0
    for j in range(14):
        a=2.4*j;v=np.array([np.cos(a),np.sin(a),.48])
        z=.723+j*.109
        p=np.array([np.interp(z,[.72,1.19,1.88,2.42],[-.51,-.447,-.52,-.625]),np.interp(z,[.72,2.42],[.19,.35]),z])
        v*=.55*(1.-.49*j/14)
        if v[0]>0:v[0]*=.62
        curve=np.array([p,p+.31*v+[0,0,.081],p+.72*v,p+v+[0,.052,.049]])
        trail('Crown',np.c_[curve,[.024,.016,.009,.002]],bark)
        for t in np.linspace(.35,1,7):
            start=catmull(curve,7)[round(t*21)]
            end=start+rng.uniform([-.135,-.114,-.086],[.051,.151,.14])
            trail('Spray',[[*start,.004],[*end,.001]],bark)
            for q in range(4):
                R=rz(q*1.7+a)@ry(rng.uniform(-.68,.95));s=rng.uniform(.058,.139)
                k=rng.integers(4)
                o=blades[used] if used<4 else obj('Plane spray',blades[k].data)
                put(o,end,R,s);used+=1
def bed():
    with np.load(HERE/'bed.npz') as pack:
        x,y=np.meshgrid(pack['x'],pack['y']);z=pack['z'].astype(float);scuff=pack['scuff']
    # The child's pressure field is the opening bed. The rolled brim and
    # pom leave finer compressed rings, with wind raking the top edge.
    A=(x+.345)*.912+(y+.123)*.410;B=-(x+.345)*.410+(y+.123)*.912
    brim=np.hypot((A+.041)/.109,B/.10);pom=np.hypot((A+.182)/.052,B/.052)
    z+=.018*np.exp(-((brim-1.11)/.168)**2)-.021*ease(1.01,.69,brim)
    z+=.009*np.exp(-((pom-1.14)/.241)**2)-.016*ease(1.08,.61,pom)
    z+=.00073*np.sin(539*A)*np.exp(-((brim-1.)/.164)**2)
    scuff+=.48*np.exp(-((brim-1.154)/.21)**2)+.24*np.exp(-((pom-1.17)/.318)**2)
    m=stone('Fine blown mica',(.398,.273,.178),8.4,.0017);bs=shade(m)
    value=node(m,'Attribute');value.attribute_name='rim'
    incoming=bs.inputs[0].links[0].from_socket
    link(m,blend(m,value.outputs['Fac'],incoming,(.616,.464,.313,1)),bs.inputs[0])
    emboss(m,texture(m,node(m,'TexCoord').outputs['Object'],519.,1.36),.42,.00098)
    o=grid('Blown sand bed',np.stack([x,y,z],2),m,wrap=False)
    o.data.attributes.new('rim','FLOAT','POINT').data.foreach_set('value',scuff.astype('f').ravel())
    return ground_sample()
def bay():
    nave();fix_nave();stone_floor()
    # Buried silt fills the outer bays. Broken, receding blue ridges beyond.
    grid('Sand apron',np.array([[[x,y,-.032] for x in (-32,32)] for y in (-35,35)]),stone('Sand in aisles',(.21,.165,.186),5,.002),wrap=False)
    for j in range(5):
        x,v=np.meshgrid(np.linspace(-84,84,433),np.linspace(-1,1,33))
        h=.56+j*.58+(.71+j*.107)*np.sin(.197*x+1.431*j)+.31*np.cos(x*.37+j)
        y=14.2+11.5*j+4.91*v+.724*np.cos(.224*x+3.147*j)
        z=-.11+np.maximum(.25,h)*(1.-np.abs(v)**1.42)
        m=mat('Beyond the nave',mix(np.array([.127,.115,.187]),np.array([.438,.264,.314]),j/4))
        air=node(m,'MixShader')
        air.inputs[0].default_value=.18+j*.098
        haze=node(m,'Emission');haze.inputs[0].default_value=(.271+.032*j,.155+.019*j,.227+.031*j,1.)
        link(m,shade(m).outputs[0],air.inputs[1]);link(m,haze.outputs[0],air.inputs[2])
        link(m,air.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
        m.cycles.emission_sampling='NONE'
        grid('Windward faces',np.stack([x,y,z],2),m,wrap=False)
    alt=bed();bough(alt,trail,leaf);canopy()
    light('Masonry in silhouette','SUN',(-.42,1,.211),3.36,(1,.497,.326),.067)
    light('Open sky','AREA',(-.53,-1.73,3.74),69,(.517,.615,1),3.1,(-.46,0,.31))
    light('First light between the piers','AREA',(.517,.538,.3),14.8,(1,.476,.261),.384,(-.361,-.16,.05))
    horizon(.29,bearing=(-.36,1.,.027))
    return alt
