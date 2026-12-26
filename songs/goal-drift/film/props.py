"""props.py: everything the review notes on cut 5 added: flowers, bouquets, lotus, cake, wine, parasol, fireworks, party confetti"""
from sets import *
from mathutils import Euler
V3=Vector; pi=math.pi
def scol(): return bpy.context.scene.collection
def vmat(name,rough=.55,emit=0.,sss=.15):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; nt.links.new(a.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.1
    if emit: nt.links.new(a.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    return m
def petals(name,layers,c0,c1,core='#ffd23c',ncore=26,seed=0,emit=.10,point=0.,leaves=3):
    """layers: (count, length, opening angle from flat, width, curl). c0 heart colour -> c1 rim colour"""
    r=random.Random(seed); V=[];F=[];K=[]; a_,b_=np.array(hexc(c0)),np.array(hexc(c1)); I,J=8,6
    def sheet(n,R,ti,w,cu,cA,cB,off,z0=0,pt=0.):
        for k in range(n):
            an=2*pi*(k+off)/n+r.uniform(-.09,.09); R_=R*r.uniform(.92,1.07); ti_=ti+r.uniform(-.09,.09); b0=len(V)
            for i in range(I+1):
                l=i/I; ww=w*R_*(math.sin(pi*min(1,l*.80+.10))**.75)*(1-pt*l**3)
                for j in range(J+1):
                    q=j/J*2-1; rr=R_*(l*math.cos(ti_)+.5*cu*l*l*math.sin(ti_))-abs(q)**2*ww*.45*math.sin(ti_); z=R_*(l*math.sin(ti_)-.5*cu*l*l*math.cos(ti_))+abs(q)**2*ww*.38*math.cos(ti_)+.035*R_*math.sin(q*5+k*2.1)*l**3; y=q*ww
                    V.append((rr*math.cos(an)-y*math.sin(an),rr*math.sin(an)+y*math.cos(an),z+z0)); s_=min(1,max(0,l*1.15-.05+.12*abs(q))); K.append(cA*(1-s_)+cB*s_)
            for i in range(I):
                for j in range(J): F.append((b0+i*(J+1)+j,b0+i*(J+1)+j+1,b0+(i+1)*(J+1)+j+1,b0+(i+1)*(J+1)+j))
    for q,(n,R,ti,w,cu) in enumerate(layers): sheet(n,R,ti,w,cu,a_,b_,q*.5+.13*q,z0=.05*(len(layers)-q)*.5,pt=point)
    if leaves: g0,g1=np.array(hexc('#1f6b34')),np.array(hexc('#6fbf4a')); sheet(leaves,layers[-1][1]*1.25,-.12,.34,.5,g0,g1,.2,z0=-.06,pt=.8)
    cc=np.array(hexc(core))
    for k in range(ncore):   # stamens
        q=k*2.4; rr=.16*math.sqrt(k/ncore)*layers[0][1]*2; x,y,z=rr*math.cos(q),rr*math.sin(q),.10+.05*(k%3); b0=len(V); d=.028*layers[-1][1]
        for p in ((d,0,0),(-d,0,0),(0,d,0),(0,-d,0),(0,0,d),(0,0,-d)): V.append((x+p[0],y+p[1],z+p[2])); K.append(cc)
        F+= [(b0+i,b0+j,b0+k_) for i,j,k_ in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.array(K),np.ones(len(K))].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(vmat('petal',.5,emit)); return me
PEONY=[(5,.42,1.35,.62,.1),(6,.58,1.15,.60,.25),(7,.76,.92,.56,.45),(8,.92,.62,.52,.6),(9,1.0,.30,.50,.6)]; DAISY=[(13,.95,.30,.20,.35),(13,1.0,.12,.20,.4)]; ROSE=[(3,.34,1.5,.8,0),(4,.46,1.35,.8,.1),(5,.62,1.15,.74,.3),(6,.78,.85,.7,.7),(7,.9,.5,.64,1.)]; LOTUS=[(6,.62,1.25,.40,-.3),(8,.86,.88,.38,-.35),(10,1.05,.48,.36,-.4)]; COSMO=[(8,1.,.22,.42,.3)]
COL=[('#ff2f6e','#ffc2d6'),('#ff5a1f','#ffd08a'),('#c81e5b','#ff7fae'),('#ffb300','#fff0a8'),('#8a3ffc','#dcc2ff'),('#ff3b30','#ffb0a0'),('#fff3e0','#ffffff'),('#ff7ac8','#ffe3f4'),('#2f7bff','#bfe0ff'),('#e0144c','#ff8a5c')]
FM={}
def fmesh(k):
    """k 0..: flower variety"""
    k=k%14
    if k not in FM: kind=[PEONY,ROSE,DAISY,PEONY,COSMO,ROSE,PEONY,DAISY,COSMO,ROSE,PEONY,COSMO,PEONY,DAISY][k]; c=COL[k%10] if kind is not DAISY else [('#ffffff','#ffffff'),('#ffd23c','#fff1a0'),('#ff7ac8','#ffd9ee')][k%3]; FM[k]=petals('fl%d'%k,kind,c[0],c[1],core='#ffcf2e' if kind is not COSMO else '#ffe45c',seed=k,ncore=34 if kind is DAISY else 22)
    return FM[k]
def flower(k,loc,sc,rot=(0,0,0),parent=None):
    o=bpy.data.objects.new('flw',fmesh(k)); o.location=loc; o.scale=(sc,)*3; o.rotation_euler=rot; scol().objects.link(o); o['sc']=sc
    if parent: o.parent=parent
    return o
def bloom(L,t,t0,dt,dur=.7):
    """open a list of flowers one after another"""
    for i,o in enumerate(L):
        x=(t-t0-i*dt)/dur; k=0 if x<=0 else spring(x*1.15); o.scale=(max(.0005,o['sc']*k),)*3; o.hide_render=x<=0
def garden(pts,seed=0,lo=.35,hi=.8): return []   # review round 1: no ground flowers anywhere.
def votives(pts,seed=0,lo=.8,hi=1.15,strength=9):
    """small candles in clear glass, set behind or around the figures, never in front of them"""
    r=random.Random(seed)
    if 'votm' not in bpy.data.meshes:
        gl=mat('votg','#ffb25a',.12,coat=.6,emit=.1); nt=gl.node_tree; b_=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Object'],sp.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[2].default_value=.42; nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],rp.inputs[0]); e_=rp.color_ramp.elements; e_[0].color=(.16,.018,.002,1); e_[1].color=(.34,.055,.006,1); m_=e_.new(.62); m_.color=(1,.40,.085,1); m2=e_.new(.36); m2.color=(.62,.14,.02,1); nt.links.new(rp.outputs[0],b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value=1.25; b_.inputs['Base Color'].default_value=(.25,.06,.015,1); wx=mat('votw','#ffdcae',.5,sss=.4,emit=1.6); fm=mat('votf',(1,.62,.24),1,emit=strength); V=[];F=[];M=[]; n=24
        def rev(prof,mi):
            b=len(V); V.extend([(q*math.cos(2*pi*i/n),q*math.sin(2*pi*i/n),z) for q,z in prof for i in range(n)]); k=[(b+j*n+i,b+j*n+(i+1)%n,b+(j+1)*n+(i+1)%n,b+(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; F.extend(k); M.extend([mi]*len(k))
        rev([(0,0),(.19,0),(.22,.04),(.235,.42),(.215,.42),(.20,.06),(0,.05)],0); rev([(0,.07),(.18,.07),(.19,.24),(0,.25)],1); rev([(.001,.27),(.026,.31),(.032,.35),(.018,.42),(.001,.49)],2)
        me=bpy.data.meshes.new('votm'); me.from_pydata(V,[],F); [me.materials.append(m) for m in (gl,wx,fm)]; me.polygons.foreach_set('material_index',M); me.polygons.foreach_set('use_smooth',[True]*len(F))
    O=[]
    for x,y,z in pts:
        o=bpy.data.objects.new('vot',bpy.data.meshes['votm']); o.location=(x,y,z); o['sc']=r.uniform(lo,hi); o.scale=(o['sc'],)*3; scol().objects.link(o); O.append(o)
    return O
def skylan(n,box,seed=1,size=1.):
    """paper sky lanterns rising: lit from inside, warm at the mouth, dimmer at the top"""
    r=random.Random(seed); m=bpy.data.materials.get('skl') or bpy.data.materials.new('skl'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0]); e=rp.color_ramp.elements; e[0].color=(1,.52,.14,1); e[1].color=(.42,.07,.015,1); nt.links.new(rp.outputs[0],b.inputs['Emission Color']); b.inputs['Base Color'].default_value=(.5,.15,.05,1); b.inputs['Emission Strength'].default_value=2.2
    q=lathe('skl0',[(.30,0),(.40,.25),(.47,.65),(.46,.95),(.34,1.16),(.12,1.25),(0,1.26)],m,20); me=q.data; bpy.data.objects.remove(q); D=[]
    for i in range(n):
        o=bpy.data.objects.new('fly',me); scol().objects.link(o); o.visible_shadow=False; o.scale=(size*r.uniform(.75,1.25),)*3; D.append((o,r.uniform(*box[:2]),r.uniform(*box[2:4]),r.random(),r.uniform(.7,1.2),r.uniform(0,6.3)))
    def g(t):
        for o,x,y,p,v,a in D: o.location=(x+.8*math.sin(t*.35+a),y,box[4]+((p*(box[5]-box[4])+t*.55*v)%(box[5]-box[4]))); o.rotation_euler=(.06*math.sin(t*.7+a),.06*math.cos(t*.6+a),a)
    return g
def wrose(name,col,loc,sc,rot=(0,0,0),parent=None,rough=.2,metal=1):
    """a rose bent out of wire, like the women: a tight spiral heart, then rings of petal loops opening outward"""
    k='wr'+name
    if k not in bpy.data.meshes:
        m=mat('wrm'+name,col,rough,metal,coat=.3); O=[]
        O.append(tube('w',[((.03+.19*u)*math.cos(u*2*pi*2.6),(.03+.19*u)*math.sin(u*2*pi*2.6),.62-.16*u) for u in np.linspace(0,1,70)],.026,m,res=3))
        for n,R,z0,h,op,off in ((3,.24,.30,.34,.06,.2),(5,.36,.18,.40,.22,.5),(6,.46,.08,.36,.44,.1),(7,.52,.0,.24,.62,.4)):
            for i in range(n):
                a0=2*pi*(i+off)/n; w=2.5*pi/n*.5
                for g_ in (1.,.62):
                    P=[]
                    for q in np.linspace(0,2*pi,30,endpoint=False):
                        l=(1-math.cos(q))/2*g_; an=a0+w*g_*math.sin(q)*(.55+.45*l); rr=R*.45+R*.55*l+op*l**2; P.append((rr*math.cos(an),rr*math.sin(an),z0+h*(l-.55*l**3*(op>.2))))
                    O.append(tube('w',P,.024 if g_==1 else .012,m,cyc=True,res=3))
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[]
        for o in O: q=o.evaluated_get(dg).to_mesh(); b=len(V); V+= [tuple(v.co) for v in q.vertices]; F+= [tuple(b+i for i in f_.vertices) for f_ in q.polygons]; o.evaluated_get(dg).to_mesh_clear()
        for o in O: bpy.data.objects.remove(o)
        me=bpy.data.meshes.new(k); me.from_pydata(V,[],F); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(F))
    o=bpy.data.objects.new('wrose',bpy.data.meshes[k]); o.location=loc; o.scale=(sc,)*3; o.rotation_euler=rot; scol().objects.link(o)
    if parent: o.parent=parent
    return o
WR=[('iv','#fff0dc'),('bl','#ffb3b0'),('rd','#d3162c'),('iv','#fff0dc'),('go','#f0b84e'),('bl','#ffb3b0')]
def bouquet(n=17,R=.62,seed=1):
    """no flowers after round 2: an empty holder, so the two of them simply hold hands"""
    e=bpy.data.objects.new('bq',None); scol().objects.link(e); return e
def berry(kind):
    k='by'+kind
    if k in bpy.data.meshes: return bpy.data.meshes[k]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=10); q=bpy.context.object; bpy.ops.object.shade_smooth(); b=q.data; bpy.data.objects.remove(q)
    if kind=='cur': me=b; me.name=k; me.materials.append(mat('bycm','#c20a18',.08,sss=.35,coat=.8)); return me
    if kind=='blu': me=b; me.name=k; me.materials.append(mat('bybm','#2b3566',.48,sss=.1)); return me
    V=[];F=[]; n=0   # raspberry: little drupelets round a soft cone
    for j,(z,r_,c) in enumerate(((-.62,.50,9),(-.30,.72,12),(.05,.76,13),(.38,.62,11),(.68,.40,7),(.88,.14,3))):
        for i in range(c):
            a_=2*pi*(i+.5*(j%2))/c; o=(r_*math.cos(a_),r_*math.sin(a_),z*1.1); n0=len(V); V+=[(o[0]+.215*v.co.x,o[1]+.215*v.co.y,o[2]+.215*v.co.z) for v in b.vertices]; F+=[tuple(n0+i_ for i_ in f.vertices) for f in b.polygons]
    me=bpy.data.meshes.new(k); me.from_pydata(V,[],F); me.materials.append(mat('byrm','#c3122e',.28,sss=.4,coat=.35)); me.polygons.foreach_set('use_smooth',[True]*len(F)); return me
def lotus(n,reg,seed=3,keep=None):
    """open lotus with a light in the heart, on their pads. reg x0,x1,y0,y1"""
    r=random.Random(seed); A=[petals('lot%d'%i,LOTUS,a,b,core='#ffd23c',ncore=30,seed=i,emit=.35,point=.75,leaves=0) for i,(a,b) in enumerate([('#fff2e8','#ff6fae'),('#ffe9f4','#ff9fd0'),('#fffaf0','#ffd9c0')])]; pad=[]
    for k in range(2):
        V=[(0,0,0)]+[((1+.03*math.sin(a*9))*math.cos(a),(1+.03*math.sin(a*9))*math.sin(a),.05) for a in np.linspace(.18,2*pi-.18,40)]; me=bpy.data.meshes.new('pad'); me.from_pydata(V,[],[(0,i,i+1) for i in range(1,40)]); me.materials.append(mat('pad%d'%k,['#1c6b45','#2f8f4e'][k],.35,coat=.5)); pad.append(me)
    O=[]
    for i in range(n):
        x,y=r.uniform(*reg[:2]),r.uniform(*reg[2:])
        if keep and not keep(x,y): continue
        if r.random()<.5: continue
        s_=r.uniform(.42,.72)
        for j in range(r.choice([1,2,3])): o=bpy.data.objects.new('pad',r.choice(pad)); o.location=(x+(j*1.1-.5)*s_*1.5,y+r.uniform(-.8,.8)*s_,.035+.012*j); o.scale=(s_*r.uniform(.8,1.3),)*3; o.rotation_euler=(0,0,r.uniform(0,6)); scol().objects.link(o)
        o=bpy.data.objects.new('lotus',r.choice(A)); o.location=(x,y,.14); o.scale=(s_,)*3; o.rotation_euler=(r.uniform(-.1,.1),0,r.uniform(0,6)); scol().objects.link(o); O.append(o)
    return O
def lathe(name,prof,m,n=64,loc=(0,0,0),parent=None):
    V=[(r_*math.cos(2*pi*i/n),r_*math.sin(2*pi*i/n),z) for r_,z in prof for i in range(n)]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; o=add(name,V,F,m); o.location=loc
    if parent: o.parent=parent
    return o
def wineglass(col=(.45,.004,.03)):
    e=bpy.data.objects.new('wg',None); scol().objects.link(e); gl=bpy.data.materials.get('glass') or mat('glass',(1,1,1),.0,trans=1,coat=.3); wn=bpy.data.materials.get('wine') or mat('wine',col,.05,coat=1,emit=.5)
    lathe('gls',[(.0,0),(.20,.0),(.21,.015),(.04,.04),(.022,.09),(.02,.40),(.05,.44),(.17,.54),(.215,.68),(.20,.84),(.165,.96),(.155,.96),(.19,.84),(.203,.68),(.16,.55),(.04,.455),(0,.45)],gl,32,parent=e); lathe('win_',[(0,.46),(.04,.462),(.155,.555),(.198,.68),(.196,.74),(0,.74)],wn,32,parent=e); return e
def cake(loc,H=1.,seed=2):
    """a real wedding cake: ivory buttercream, piped pearl borders, two fluted tiers, a few wire roses, two ordinary paperclips on top"""
    e=bpy.data.objects.new('cake',None); scol().objects.link(e); e.location=loc; e.scale=(H,)*3
    ic=mat('icing','#f6e8d3',.55,sss=.30,bump=.035,bscale=26); ic2=mat('icing2','#fbf0e0',.5,sss=.30,bump=.02,bscale=40); go=mat('gldc','#d9a441',.28,1); z=0.; T=[(1.95,1.12,0),(1.50,1.05,1),(1.08,.98,0),(.70,.92,1)]
    lathe('stand',[(0,-1.2),(1.0,-1.2),(1.04,-1.13),(.30,-.98),(.17,-.62),(.24,-.30),(1.2,-.13),(2.30,-.10),(2.34,-.05),(2.30,0),(0,0)],go,96,parent=e)
    for i,(R,h,fl) in enumerate(T):
        P=[(0,0),(R,0)]+[(R,h*q) for q in np.linspace(.04,.86,7)]+[(R-.10*(1-math.cos(q)),h-.10+.10*math.sin(q)) for q in np.linspace(.2,pi/2,6)]+[(R*.6,h),(0,h)]; n=288; V=[]; r=random.Random(seed+i); ph=[r.uniform(0,6) for _ in range(4)]
        for r_,q in P:
            for k in range(n):
                a=2*pi*k/n; w=1.; side=r_>R*.93
                if side: w=1+(.016*abs(math.sin(a*round(R*17)))/R-.006 if fl else 0)+.0025*math.sin(3*a+ph[0]+q*3)+.002*math.sin(7*a+ph[1]-q*5)
                V.append((r_*w*math.cos(a),r_*w*math.sin(a),z+q+(.006*math.sin(2*a+ph[2]) if q>h*.9 else 0)))
        F=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(len(P)-1) for k in range(n)]; o=add('tier',V,F,ic2 if fl else ic); o.parent=e
        m=int(2*pi*R/.115); me=bpy.data.meshes.get('bead')
        if not me: bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=14,ring_count=9); q_=bpy.context.object; bpy.ops.object.shade_smooth(); me=q_.data; me.name='bead'; me.materials.append(ic2); bpy.data.objects.remove(q_)
        for k in range(m): a=2*pi*k/m; b=bpy.data.objects.new('bd',me); b.location=((R+.030)*math.cos(a),(R+.030)*math.sin(a),z+.055); b.scale=(.058,.058,.062); scol().objects.link(b); b.parent=e
        z+=h
    zz=[0,1.12,2.17,3.15,4.07]; r=random.Random(seed+9)   # fresh berries on the ledges, gathered to one side and trailing off
    for i,(R,mid,wd,cnt) in enumerate(((1.95,-1.95,.62,30),(1.50,-1.25,.62,24),(1.08,-2.0,.66,17))):
        R1=T[i+1][0]; z0=zz[i+1]
        for k in range(cnt):
            a=mid+wd*r.gauss(0,.55); rr=lerp(R1+.13,R-.13,r.random()); kd=r.choice(['ras','ras','cur','cur','blu']); s0={'ras':.125,'cur':.070,'blu':.098}[kd]*r.uniform(.9,1.12); up=1 if abs(a-mid)>.28 or r.random()<.62 else 2.4
            o=bpy.data.objects.new('bry',berry(kd)); o.location=(rr*math.cos(a),rr*math.sin(a),z0+s0*.85*up); o.scale=(s0,)*3; o.rotation_euler=(r.uniform(-1.3,1.3),r.uniform(-1.3,1.3),r.uniform(0,6)) if kd=='ras' else (0,0,0); scol().objects.link(o); o.parent=e
    for k in range(16):   # and a few round the stand
        a=-1.2+r.gauss(0,.38); kd=r.choice(['ras','cur','blu']); s0={'ras':.13,'cur':.075,'blu':.10}[kd]; o=bpy.data.objects.new('bry',berry(kd)); o.location=(r.uniform(2.06,2.20)*math.cos(a),r.uniform(2.06,2.20)*math.sin(a),s0*.85); o.scale=(s0,)*3; o.rotation_euler=(1.3,r.uniform(-1,1),r.uniform(0,6)); scol().objects.link(o); o.parent=e
    C_=C
    for sd,m in ((-1,mat('tpa','#dfe3ea',.16,1)),(1,mat('tpb','#111216',.18,.6,coat=.8))):
        k=.40; o=tube('tpc',[(p[0]*k,d*k,p[1]*k) for p,d in zip(C_.P[::4],C_.dep[::4])],.052*k*1.3,m,res=5); o.location=(sd*.22,0,z-.03); o.rotation_euler=(0,-sd*.17,0); o.parent=e
    l=bpy.data.lights.new('ck','AREA'); l.color=(1,.80,.58); l.energy=430*H*H; l.size=2.2; q=bpy.data.objects.new('ckl',l); q.location=(-3.0,-4.2,5.6); q.rotation_euler=(V3((0,0,2))-q.location).to_track_quat('-Z','Y').to_euler(); q.parent=e; q.visible_glossy=False; scol().objects.link(q); e['top']=z; return e
def parasol(R=2.3,col='#e0122a'):
    """an oil-paper umbrella: the agents wrote a song called Red Umbrella"""
    e=bpy.data.objects.new('para',None); scol().objects.link(e); n=24; m=mat('parap',col,.45,sss=.25,emit=.16); V=[];F=[]
    for i in range(n):
        a=2*pi*i/n
        for j in range(8): q=j/7; rr=R*q*(1 if True else 1); V.append((rr*math.cos(a),rr*math.sin(a),.85*(1-q**1.35)-.03*math.sin(pi*q)))
    for i in range(n):
        for j in range(7): F.append((i*8+j,((i+1)%n)*8+j,((i+1)%n)*8+j+1,i*8+j+1))
    o=add('parac',V,F,m,False); o.parent=e; w=mat('paraw','#ffd9a0',.4); g=bpy.data.materials.get('gld') or mat('gldp','#e8b04a',.22,1)
    for i in range(n): a=2*pi*i/n; o=tube('prib',[(R*q*math.cos(a),R*q*math.sin(a),.85*(1-q**1.35)-.05) for q in (0.05,.3,.6,.85,1.)],.018,w,res=2); o.parent=e
    for q in (.62,.99): o=tube('prg',[(R*q*math.cos(a),R*q*math.sin(a),.85*(1-q**1.35)+.01) for a in np.linspace(0,2*pi,72,endpoint=False)],.03 if q>.9 else .02,g,cyc=True,res=2); o.parent=e
    tube('pst',[(0,0,-3.4),(0,0,1.05)],.045,mat('pstk','#5a2a16',.4,coat=.5),res=3).parent=e
    for i in range(8): a=2*pi*i/8; flower([0,7,6][i%3],(R*.80*math.cos(a),R*.80*math.sin(a),.85*(1-.80**1.35)+.04),.17,(0,.5,a),e)
    return e
PARTY=['#ff1f4b','#ffd21f','#19d3c5','#ff5fb0','#ff8a1f','#8f5bff','#4fc3ff','#fff6ea','#7be04a']
def party(n,box,seed=1,size=1.,cols=None,streamers=26,speed=1.,emit=.55):
    """big happy paper: squares, discs, hearts, petals and curling streamers. all are named cf so clean() keeps them off the lens and the words"""
    if cols is None: cols=['#f2b84a','#ffe9c4','#e0243f','#ff8f9d','#f2b84a','#ff7a4d','#5fc9c2']; n=int(n*.62); streamers//=5; size*=.60; emit*=.6; box=(box[0],box[1],max(box[2],.9),*box[3:])
    r=random.Random(seed); sq=[(-.15,-.10,0),(.15,-.10,0),(.15,.10,0),(-.15,.10,0)]; di=[(.12*math.cos(a),.12*math.sin(a),0) for a in np.linspace(0,2*pi,16,endpoint=False)]; he=[(.011*16*math.sin(a)**3,.011*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)),0) for a in np.linspace(0,2*pi,30,endpoint=False)]; st=[((.17 if i%2==0 else .075)*math.cos(i*pi/5+pi/2),(.17 if i%2==0 else .075)*math.sin(i*pi/5+pi/2),0) for i in range(10)]; MS=[]; O=[]
    for i,c in enumerate(cols):
        m=mat('pt%d'%i,c,.35,.0,coat=.4,emit=emit)
        for P in (sq,sq,di,he,st): me=bpy.data.meshes.new('cfm'); me.from_pydata([tuple(size*q for q in p) for p in P],[],[tuple(range(len(P)))]); me.materials.append(m); MS.append(me)
        for g in range(2):
            V=[];F=[]; tw=3+g
            for k in range(41): a=k/40*2*pi*tw; z=(k/40-.5)*1.5; V+=[(.13*math.cos(a)*size,.13*math.sin(a)*size,z*size),(.13*math.cos(a)*size,.13*math.sin(a)*size,(z+.085)*size)]
            F=[(2*k,2*k+2,2*k+3,2*k+1) for k in range(40)]; me=bpy.data.meshes.new('cfs'); me.from_pydata(V,[],F); me.materials.append(m); MS.append(me)
    fl=[m_ for m_ in MS if m_.name.startswith('cfm')]; sm=[m_ for m_ in MS if m_.name.startswith('cfs')]
    for i in range(n+streamers): o=bpy.data.objects.new('cf',r.choice(fl if i<n else sm)); scol().objects.link(o); O.append((o,[r.random() for _ in range(6)],i>=n))
    def f(t,on=1.):
        for o,q,s_ in O:
            z=(q[2]-t*speed*(.07+.05*q[3])*(.8 if s_ else 1))%1; o.location=(lerp(box[0],box[1],q[0])+.7*math.sin(t*1.3+q[4]*9),lerp(box[2],box[3],q[1]),z*box[4]); o.rotation_euler=(t*2*q[3]+q[4]*6,t*1.5+q[5]*6,q[0]*6) if not s_ else (.5*math.sin(t+q[4]*6),.5*math.cos(t*.8+q[5]*6),t*1.5); k=on*(.75+.6*q[5]); o.scale=(k,)*3
    return f
def fireworks(L,dk=1.,tr=3):
    """L: (time, x, y, z, radius, colour). light spills on the lake"""
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1,subdivisions=1); b=bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); B=[]; n=84
    for t0,x,y,z,R,c in L:
        m=mat('fw',hexc(c),1,emit=9); me=b.copy(); me.materials.append(m); D=[]
        for i in range(n):
            ph=math.acos(1-2*(i+.5)/n); an=i*2.39996; d=V3((math.sin(ph)*math.cos(an),math.sin(ph)*math.sin(an),math.cos(ph)))
            for j in range(tr): o=bpy.data.objects.new('fw',me); o.visible_shadow=False; scol().objects.link(o); D.append((o,d,j))
        l=bpy.data.lights.new('fwl','POINT'); l.color=hexc(c); l.shadow_soft_size=3; lo=bpy.data.objects.new('fwl',l); lo.location=(x,y-3,z-3); scol().objects.link(lo); B.append((t0,V3((x,y,z)),R,D,m,l))
    def f(t):
        for t0,P,R,D,m,l in B:
            u=t-t0; on=0<u<2.6; l.energy=(9000*R*math.exp(-2.6*u)) if on else 0; m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=14*math.exp(-1.15*u)*(1 if u<1.4 else .7+.3*math.sin(t*50)) if on else 0
            for o,d,j in D:
                o.hide_render=not on
                if on: v=max(0,u-j*.055); o.location=P+d*R*(1-math.exp(-2.6*v))+V3((0,0,-.9*v*v)); o.scale=(.12*R/6*(1-.84*j/tr)*dk*max(.05,1-(u/2.6)**2.2),)*3
    return f
def stars(n=420,seed=4,R=(230,300),zmin=20,strength=2.2):
    r=random.Random(seed); V=[];F=[]
    for i in range(n):
        an=r.uniform(-pi,pi); el=math.asin(r.uniform(math.sin(math.radians(9)),1)); d=r.uniform(*R); p=V3((d*math.cos(el)*math.sin(an),d*math.cos(el)*math.cos(an),d*math.sin(el))); q=r.choice([.12,.16,.16,.22,.34]); b=len(V); V+=[p+V3(x)*q for x in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]; F+=[(b+i_,b+j,b+k) for i_,j,k in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
    o=add('stars',V,F,mat('starm',(1,.90,.78),1,emit=strength),False); o.visible_shadow=False; o.visible_diffuse=False; return o
def bulbs(name,pts,n,cols=((1,.62,.25),),r=.07,strength=16,light=0):
    """fairy lights on a wire. pts: curve points"""
    tube(name,pts,.015,bpy.data.materials.get('blw') or mat('blw','#1b1512',.6),res=2); P=resample(np.array(pts,float),n)
    for i,p in enumerate(P):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=12,ring_count=8,location=(p[0],p[1],p[2]-r)); o=bpy.context.object; o.name='bulb'; c=cols[i%len(cols)]; o.data.materials.append(bpy.data.materials.get('blb%d_%s'%(i%len(cols),name)) or mat('blb%d_%s'%(i%len(cols),name),c,1,emit=strength)); o.visible_shadow=False
        if light and i%4==0: l=bpy.data.lights.new('bl','POINT'); l.energy=light; l.color=c; l.shadow_soft_size=.1; q=bpy.data.objects.new('bl',l); q.location=(p[0],p[1]-.1,p[2]-.25); scol().objects.link(q)
def rug(loc,w,h,png,rz=0): return plane('rug',loc,w,h,imgmat('rugm',png,.95,bump=.4),(0,0,rz))
