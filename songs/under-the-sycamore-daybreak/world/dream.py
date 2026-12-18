"""The young tree, open stone nave and the child's resting pose."""
from clothes import *
from light import aim
from grove import drift,bough
def plane_z(z):
    return np.logaddexp(0,z/.0015)*.0015-.00041
def stone(name,col,scale,amount):
    m=mat(name,col,.89)
    tc=node(m,'TexCoord').outputs['Object'];dye=texture(m,tc,scale,4)
    link(m,ramp(m,dye,[(.17,np.array(col)*.58),(.78,np.array(col)*1.22)]),shade(m).inputs['Base Color'])
    emboss(m,texture(m,tc,scale*9,3),.28,amount)
    return m
def block(name,p,m,width=.009):
    o=mesh(name,p,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,smooth=False)
    mod=o.modifiers.new('Soft broken arris','BEVEL');mod.width=width;mod.segments=3
def trail(name,coords,m,ref=(0,0,1)):
    co=catmull(coords,6)
    Q=sweep(co[:,:3],co[:,3],16,ref)
    q=Q-co[:,None,:3]
    a=np.arange(16)[None,:,None]*(TAU/16);u=np.linspace(0,1,len(co))[:,None,None]
    Q+=q*(.083*np.sin(a*5+u*3.4)+.053*np.cos(a*3-u*6))
    grid(name,Q,m,subdiv=1)
def leaf(name,base,rot,size,m,up=.0):
    # Five toothed lobes with a midrib and a shallow cup.
    border=np.array([[0,0],[-.05,.29],[.03,.25],[.09,.54],[.16,.51],[.21,.66],[.275,.53],[.31,.568],[.328,.356],[.52,.628],[.52,.55],[.84,.73],[.773,.513],[.82,.476],[.73,.412],[.805,.36],[.64,.202],[.95,.261],[.928,.18],[1.24,0]])
    v=np.vstack([border,border[-2:0:-1]*[1,-1]])
    line=np.c_[v,.16*v[:,0]-.37*v[:,1]**2+.034*np.sin(v[:,0]*8)]
    pivot=np.array([.41,0,.048])
    mid=.43*line+.57*pivot;mid[:,2]+=.028
    pts=np.vstack([pivot,mid,line])*size@rot.T+base
    n=len(v);f=[(0,k+1,(k+1)%n+1) for k in range(n)]+[(k+1,n+k+1,n+(k+1)%n+1,(k+1)%n+1) for k in range(n)]
    mesh(name,pts,f,m)
def nave():
    rng=np.random.default_rng(935)
    sand=stone('Violet grit',(.085,.065,.123),6,.0012)
    mesh('Silt inside the nave',[(-6,-5,-.061),(6,-5,-.061),(6,1.95,-.061),(-6,1.95,-.061)],[(0,1,2,3)],sand)
    rocks=[stone('Lime wash',np.array([.17,.14,.151])*s,3,.0032) for s in (.68,.82,.94,1.09)]
    # Narrow joints fade under the sand where she lies.
    for j in range(3):
        for i in range(-6,6):
            x=.57*i+.23*(j%2);y=.83+.39*j
            q=np.array([[x,y],[x+.555,y],[x+.555,y+.378],[x,y+.378]])+rng.uniform(-.005,.005,(4,2))
            block('Flagstone',np.vstack([np.c_[q,[-.045]*4],np.c_[q,rng.uniform(.003,.019,4)]]),rng.choice(rocks),.004)
    # Roofless arcade with a missing right bay. No fittings or icons.
    for i in range(-3,4):
        x=i*1.85+.93
        for j in range(8 if i!=2 else 3):
            size=.193+.036*(j==0)+.021*(j==7)
            q=np.array([[x-size,1.46],[x+size,1.46],[x+size,1.9],[x-size,1.9]])+rng.uniform(-.008,.008,(4,2))
            block('Worn pier',np.vstack([np.c_[q,np.full(4,j*.168)],np.c_[q,np.full(4,(j+1)*.168-.006)]]),rng.choice(rocks))
        if i in (1,2):continue
        for k in range(15):
            a,b=np.pi*np.array([k+.018,k+.982])/15
            pts=[]
            for y in [1.48,1.90]:
                for theta,r in [(a,.566),(a,.895),(b,.895),(b,.566)]:
                    pts.append([x+.76+r*np.cos(theta),y,1.343+r*np.sin(theta)])
            block('Voussoir',pts,rng.choice(rocks))
    start=set(scene().objects)
    # The low arc that remains at the open end.
    block('Sunken stone',[[x,y,z] for z in (-.05,.047) for x,y in ((.565,1.05),(.836,1.05),(.836,1.33),(.565,1.33))],rocks[1])
    # Continuous mortar bed underneath the dressed stones.
    aa=np.linspace(0,np.pi,64)
    grid('Mortar',np.array([np.stack([.19+.50*np.cos(aa),np.full_like(aa,y),.018+.50*np.sin(aa)],1) for y in (1.09,1.30)]),rocks[0],wrap=False,thick=.055)
    for k in range(15):
        a,b=np.pi*np.array([k+.018,k+.978])/15
        pts=[]
        for y in [1.08,1.31]:
            for theta,r in [(a,.437),(a,.576),(b,.576),(b,.437)]:
                pts.append([.19+r*np.cos(theta),y,.018+r*np.sin(theta)])
        block('Broken half arch',pts,rocks[(k*7)%4])
    for o in set(scene().objects)-start:
        o.location.x-=.282;o.location.y+=.432;o.scale=(1.43,1.,1.10)
    block('West spring',[[x,y,z] for z in (-.05,.047) for x,y in ((-.85,1.48),(-.59,1.48),(-.59,1.79),(-.85,1.79))],rocks[1])

class Dream:
    def __init__(self,dress,cam):
        self.d=dress;self.c=cam;self.r=dress.rain
        nave()
        d=self.d;r=self.r
        self.head=np.array([-.345,-.123,.116])
        R=rz(.423)@ry(-.08)@rx(-.163)@ry(-np.pi/2)@rz(np.pi)
        self.head_rot=R
        r.head(self.head,R)
        # Press the cuff and its filaments onto the floor.
        bpy.context.view_layer.update()
        for o in r.hat:
            if o.type=='MESH':
                p=vertices(o.data)
            else:
                p=np.empty((len(o.data.points),3),'f');o.data.points.foreach_get('position',p.ravel())
            M=np.array(o.matrix_world);W=p@M[:3,:3].T+M[:3,3]
            if np.min(W[:,2])<.013:
                W[:,2]=.0008+.003*np.logaddexp(0,W[:,2]/.003)
                pt=(W-M[:3,3])@np.linalg.inv(M[:3,:3]).T
                if o.type=='MESH':update(o,pt)
                else:hairpos(o,pt)

        # Lower hand cups the cheek, with the tips emerging past the hairline.
        wrist=np.array([-.286,-.201,.0235])
        d.limb('Resting sleeve',np.array([-.173,-.019,.045]),np.array([-.163,-.221,.026]),wrist,True,1,True)
        # Shorter fingers with a fuller palm, in Rain's local hand axes.
        self.hand_scale=(.416,.463,.527)
        r.hand(1,wrist,[-1,.61,.095],[0,-.24,-1],self.hand_scale)
        self.press_hand(1)
        # The pillow hand yields only under the cheek. Preserve each finger's
        # thickness and ground contact outside that area.
        from mathutils.bvhtree import BVHTree
        h=r.hands[1]
        bm=bmesh.new();bm.from_mesh(h.data);bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=1,use_grid_fill=True);bm.to_mesh(h.data);bm.free()
        src=D.objects['Rain · head'];deps=bpy.context.evaluated_depsgraph_get()
        ev=src.evaluated_get(deps);me=ev.to_mesh();me.transform(src.matrix_world)
        bvh=BVHTree.FromPolygons(vertices(me).tolist(),[list(x.vertices) for x in me.polygons]);ev.to_mesh_clear()
        M=np.array(h.matrix_world);q=vertices(h.data)@M[:3,:3].T+M[:3,3]
        for v in q:
            hit=bvh.ray_cast((v[0],v[1],-.02),(0,0,1),.12)
            if hit[0] is not None:
                cap=max(.0004,hit[0].z-.00046)
                v[2]=max(.00025,cap-.0013*np.logaddexp(0,(cap-v[2])/.0013))
        faces=[list(x.vertices) for x in h.data.polygons]
        for _ in range(18):
            overlaps=bvh.overlap(BVHTree.FromPolygons(q.tolist(),faces))
            if not overlaps:break
            idx=list({v for _,i in overlaps for v in faces[i]})
            q[idx,2]=np.maximum(.00022,q[idx,2]-.0016)
        update(h,(q-M[:3,3])@np.linalg.inv(M[:3,:3]).T)
        # The upper thigh rolls forward until the knee rests in the bed.
        # Both shins turn back, with the lower leg behind the near one.
        self.legs=[]
        for j,(h,m,l) in enumerate([
          ((.053,.011,.128),(.024,-.161,.037),(.197,-.170,.018)),
          ((.069,.045,.044),(.127,-.118,.031),(.271,.015,.018))]):
            h,m,l=map(np.array,(h,m,l))
            up=unit(m-l);up[2]=.04
            up=unit(up);side=unit(np.cross([.24,-1,0],up));forward=np.cross(up,side)
            R=np.column_stack([side,forward,up])@rx(-.963 if j==0 else -.412)
            shoe=d.shoes[j];l=shoe.place(l-R@ANKLE*shoe.L,R,True)
            self.legs.append(np.array([h,m,l]))
            d.limb('Child denim',h,m,l,False,1-2*j,True,R)
        a=np.arange(64)*TAU/64
        # Curved seat joining the two trouser legs under the ribbed hem.
        q=np.linspace(-1.56,1.55,30)[:,None]
        pants=np.stack(np.broadcast_arrays(.059+.070*np.sin(q),
                     .016+.065*np.cos(q)*np.cos(a),.080+.074*np.cos(q)*np.sin(a)),2)
        pants[:,:,2]=plane_z(pants[:,:,2]-.012*ease(.066,.094,pants[:,:,0])*ease(.058,.014,pants[:,:,2]))
        grid('Denim seat',pants,d.denim,r.root,subdiv=1)
        # A few out-of-focus dream specks. Their light is camera-only.
        self.motes=[]
        gold=mat('Dream',(.80,.39,.057))
        b=shade(gold);b.inputs['Emission Color'].default_value=(1,.512,.104,1);b.inputs['Emission Strength'].default_value=6.5
        for i in range(9):
            o=sphere('Dream pollen',(0,0,0),.0019,gold,n=12)
            o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
            self.motes.append(o)
        self.pose(0)
        bough(drift(self.legs[0][1]),trail,leaf)
    def press_hand(self,i):
        h=self.r.hands[i];bpy.context.view_layer.update()
        p=vertices(h.data);M=np.array(h.matrix_world);q=p@M[:3,:3].T+M[:3,3]
        q[:,2]=.0003+.002*np.logaddexp(0,q[:,2]/.002)
        update(h,(q-M[:3,3])@np.linalg.inv(M[:3,:3]).T)
    def jumper(self,t):
        d=self.d
        u=np.linspace(0,1,61)[:,None];a=np.arange(96)[None,:]*(TAU/96)
        puff=np.sin(np.pi*u)**1.65
        w=np.interp(u,[0,.07,.19,.48,.75,.87,.94,1],[.088,.092,.089,.081,.091,.080,.064,.054])
        h=np.interp(u,[0,.085,.17,.42,.71,.838,.925,1],[.098,.098,.099,.092,.106,.107,.079,.056])
        gathers=(.0035*np.sin(u*49-3*np.cos(3*a))+.0023*np.cos(7*a+19*u))*(1-.7*puff)
        rib=.0017*np.cos(a*32)*(1-ease(.09,.11,u)+ease(.923,.94,u))
        lift=.070*ease(.37,-.64,np.cos(a))*ease(.497,0,u)
        x=.070-u*.308+.005*np.cos(a+.6)*puff-lift+.014*ease(.89,1,u)*np.cos(a)
        y=.014+.023*np.sin(np.pi*u)-.072*u*u+(w+gathers+rib)*np.cos(a)+.008*t*puff*np.minimum(0,np.cos(a))
        z=.091+.021*u+.016*t*puff+(h+gathers+rib+.009*t*puff)*np.sin(a)
        # Contract the elastic rib against the seat, with extra room on
        # the side where the top leg is brought forward.
        cuff=ease(.179,.008,u)
        z-=.019*cuff*ease(.1,.99,np.sin(a))
        y-=.011*cuff*np.cos(a)
        y+=.020*cuff*ease(.1,-.71,np.cos(a))
        z-=.002*cuff*np.cos(a)
        z-=.005*cuff*ease(0,-.77,np.cos(a))*ease(.76,0,np.sin(a))
        P=np.stack(np.broadcast_arrays(x,y,plane_z(z)),2)
        o=d.surface('Honey cable jumper',P,d.wool,rev=True,subdiv=1,thick=.004)
        if len(o.data.materials)==1:
            o.data.materials.append(d.trim)
            o.data.polygons.foreach_set('material_index',np.repeat(((u[:-1,0]<.085)|(u[:-1,0]>.937)).astype('i'),96))
        # The ribbed welt rolls underneath and ends at the actual seat.
        # Shoulder expansion has zero weight on this bottom row.
        if 'Inside jumper facing' not in d.parts:
            from mathutils.bvhtree import BVHTree
            deps=bpy.context.evaluated_depsgraph_get()
            bpy.context.view_layer.update()
            trousers=[]
            for name in ('Denim seat','Child denim1','Child denim-1'):
                trousers.append(BVHTree.FromObject(D.objects[name],deps))
            outer=P[0]
            inner=[]
            for pt in outer:
                axis=unit([.044,.014,.081]-pt)
                stops=[b.ray_cast(pt,axis,.1)[3] for b in trousers]
                depth=min([.034]+[v for v in stops if v is not None])
                inner.append(pt+axis*max(.00015,depth-.0031))
            inner=np.array(inner)
            tucked=np.stack([outer,mix(outer,inner,.21),inner])
            d.surface('Inside jumper facing',tucked,d.trim,subdiv=1)
        for i in (0,5,56,60):d.seam('Jumper rib '+str(i),P[i],d.welt,.0017,True)
        for k in (15,21,27,33,39,45,51):
            y=np.arange(6,55);p=y*.53
            for j in [-1,1]:
                index=k+j*.92*np.sin(p)
                lo=np.floor(index).astype(int)
                path=mix(P[y,lo],P[y,lo+1],(index-lo)[:,None])
                path+=unit(path-P[y].mean(1))*(.001+j*.00084*np.cos(p))[:,None]
                d.seam('Cabled knit '+str((k,j)),path,d.purl,.0014)
    def pose(self,f):
        seconds=f/30;u=f/COUNT['B']
        breath=.5-.5*np.cos(seconds*TAU/3.78+.3*np.sin(1.53*seconds)+.79)
        self.jumper(breath)
        # Only the upper loose curls follow the shoulder. The ends under
        # the cheek and the contact at the closed hand remain pinned.
        self.r.head(self.head,self.head_rot,breath)
        top=np.array([-.158,-.053,.169+.019*breath])
        elbow=np.array([-.129,-.193,.119+.011*breath])
        wrist=np.array([-.056,-.275,.023])
        self.d.limb('Draped sleeve',top,elbow,wrist,True,-1,True)
        if not hasattr(self,'posed'):
            self.r.hand(0,wrist,[.95,-.108,-.146],[.20,-.534,.91],self.hand_scale);self.press_hand(0);self.posed=True
        for i,o in enumerate(self.motes):
            t=(i*.382+seconds*(.103+.022*np.sin(88*i)))%1
            p=(-.165+.126*np.cos(i*2.53)+.138*np.sin(5*t+i*7)*t+.018*np.sin(13*t+i*2.8),-.025+.089*np.sin(i),.186+.384*t)
            put(o,p,scale=(.0031+.00105*np.sin(i))*(np.sin(np.pi*t)**1.4))
        target=np.array([-.093,-.105,.232])
        rail=np.array([.718-.31*u,-1.83+.033*u,.538-.100*u])
        # Compensate for the change in foreshortening as the lens tracks
        # around her feet. Keep the opposite arch outside the focus plane.
        aim(self.c,target+rail*(1.257+.116*u),target,47,1.20)
