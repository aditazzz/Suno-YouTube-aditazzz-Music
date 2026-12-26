"""film.py -- SHOT OUTDIR W H SAMPLES FPS [T0 T1]   renders frames of one shot, numbered on the song's clock"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sets import *; from props import *
a=sys.argv[sys.argv.index('--')+1:]; SHOT,OUT=a[:2]; W,H,SP,FPS=map(int,a[2:6]); TX=D+'/tex/'
s=reset(W,H,SP,expo=.2); LK=os.environ.get('LOOK','khr:0:None').split(':'); s.view_settings.look='None'; s.view_settings.view_transform={'khr':'Khronos PBR Neutral','agx':'AgX','std':'Standard'}[LK[0]]; s.view_settings.exposure=float(LK[1]); s.view_settings.look=LK[2]; s.render.use_persistent_data=True; s.cycles.denoising_use_gpu=os.environ.get('DGPU','1')=='1'; s.cycles.adaptive_threshold=.03; V3=Vector; pi=math.pi
SH['swan']=norm(Shape([(1.25,2.5),(1.0,2.72),(.72,2.78),(.48,2.5),(.52,2.05),(.82,1.55),(1.0,1.0),(.72,.35),(.1,.04),(-.7,.1),(-1.3,.5),(-1.75,1.25),(-1.1,1.1),(-.5,1.35),(.1,1.2),(.3,.8),(0,.5),(-.5,.52),(-.75,.75),(-.45,.92)]),C)
_h=[(-.6,.7),(-1.15,1.5),(-1.35,2.35),(-.95,2.9),(-.35,2.75),(0,2.1),(.35,2.75),(.95,2.9),(1.35,2.35),(1.15,1.5),(.6,.7)]
_i=[(x*.80,1.72+(y-1.72)*.80) for x,y in _h]; SH['heart']=norm(Shape([(.0,.03)]+_h+[(.03,.05)]+_i[:5]+[(-.02,2.05),(.0,1.9)]),C)
c0=cam((0,-10,3),(0,0,2),40); key=lambda ks,t:(lambda i:(lambda u:[lerp(p,q,u) for p,q in zip(ks[i][1:],ks[i+1][1:])])(ez((t-ks[i][0])/(ks[i+1][0]-ks[i][0]))))(max(0,min(len(ks)-2,sum(k[0]<=t for k in ks)-1)))
def camseg(SEG,t):
    """SEG: list of (t0, loc0, to0, lens0, loc1, to1, lens1, fstop[, focus]) cut at each t0"""
    i=max(0,sum(g[0]<=t for g in SEG)-1); g=SEG[i]; t1=SEG[i+1][0] if i+1<len(SEG) else END; u=min(1,max(0,(t-g[0])/(t1-g[0]))); u=u*.55+ez(u)*.45; L=[V3(x).lerp(V3(y),u) for x,y in ((g[1],g[4]),(g[2],g[5]))]; k=.035*math.exp(-6*((beat(t)%1)))*KICK
    look(c0,L[0]+V3((0,0,k)),L[1],lerp(g[3],g[6],u),fs=g[7],focus=g[8] if len(g)>8 and g[8] else None)
KICK=1; T0=T1=0; END=1
def lay(f,loc,rz=0,up=0.):
    """a figure lying on the page (up=0) that can rise to standing (up=1)"""
    M=Matrix.Translation(loc)@Matrix.Rotation(rz*(1-up),4,'Z')@Matrix.Rotation(-pi/2*(1-up),4,'X'); 
    for o in [x.o for x in (f.a.body,f.a.dress,f.a.hair) if x]: o.matrix_world=M
    if f.h: f.h.matrix_world=M@Matrix.Translation(f.chest)@Matrix.Scale(f.h.scale[0],4); f.l and setattr(f.l,'location',M@V3(f.chest)+V3((0,-.1,.12)))
def decal(name,png,loc,w,h,rot=(0,0,0),emit=0,reveal=0,col=None):
    """a picture with see-through paper; reveal=k writes it on in k lines"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N_=nt.nodes.new; L=nt.links.new; i=N_('ShaderNodeTexImage'); i.image=bpy.data.images.load(TX+png); L(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8; al=i.outputs[1]; m['k']=reveal
    if emit: L(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if reveal:
        uv=N_('ShaderNodeUVMap'); sx=N_('ShaderNodeSeparateXYZ'); L(uv.outputs[0],sx.inputs[0]); 
        def mth(op,x,y): q=N_('ShaderNodeMath'); q.operation=op; [L(v,q.inputs[j]) if hasattr(v,'links') or hasattr(v,'is_linked') else setattr(q.inputs[j],'default_value',v) for j,v in enumerate((x,y)) if v is not None]; return q
        ln_=mth('FLOOR',mth('MULTIPLY',mth('SUBTRACT',1.,sx.outputs[1]).outputs[0],reveal).outputs[0],None); r=mth('ADD',ln_.outputs[0],sx.outputs[0]); lt=mth('SUBTRACT',0.,r.outputs[0]); lt.name='REV'; so=mth('MULTIPLY',lt.outputs[0],9.); so.use_clamp=True; al=mth('MULTIPLY',al,so.outputs[0]).outputs[0]
    L(al,b.inputs['Alpha']); o=plane(name,loc,w,h,m,rot); o['mat']=m.name; return o
def reveal(o,x): m=bpy.data.materials[o['mat']]; m.node_tree.nodes['REV'].inputs[0].default_value=x*(m['k']+.12)
def show(o,v): o.hide_render=not v
def desk(kind='day',wood=True,grad=False):
    if wood: plane('desk',(0,40,-.08),320,240,pbr('wood','wood_table_worn',.02,.75,{'day':(.78,.72,.66),'night':(.42,.30,.26),'dawn':(.7,.55,.45)}[kind]))
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value={'day':(.10,.13,.23,1),'night':(.012,.02,.05,1),'dawn':(.85,.40,.26,1)}[kind]; bg.inputs[1].default_value={'day':.9,'night':.35,'dawn':.35}[kind]
    if kind=='night':
        area('moon',(-9,17,13),(0,1,1),5,2600,(.42,.58,1.)); area('edge',(10,9,7),(0,0,2),2.5,260,(.45,.6,1.)); area('front',(-5,-14,6),(0,0,2),5,150,(.6,.7,1.))
    elif kind=='day': area('win',(-26,16,26),(0,0,0),16,9000,(.92,.97,1.)); area('fl',(14,-14,20),(0,0,0),14,1500,(1,.98,.95))
    else: sun((.62,-.45,-.30),5.,(1.,.62,.36),1.2); area('fl',(-12,-16,14),(0,0,1),12,900,(.8,.85,1.))
    r=random.Random(4)
    for i in range(34): bpy.ops.mesh.primitive_uv_sphere_add(radius=r.uniform(.4,1.),location=(r.uniform(-80,80),r.uniform(80,130),r.uniform(3,40)),segments=12,ring_count=8); bpy.context.object.name='bk'; bpy.context.object.data.materials.append(mat('b%d'%i,r.choice([(.25,.4,1.),(1,.5,.2),(1,.3,.25)] if kind=='night' else [(1,.55,.25),(1,.4,.3)]),1,emit=r.uniform(1.,4) if kind=='night' else r.uniform(.6,1.6)))
    if kind=='dawn' and grad:   # a real morning sky: gold low, blue high
        g=w.node_tree; rr=g.nodes.new('ShaderNodeValToRGB'); tc=g.nodes.new('ShaderNodeTexCoord'); sp=g.nodes.new('ShaderNodeSeparateXYZ'); g.links.new(tc.outputs['Generated'],sp.inputs[0]); g.links.new(sp.outputs[2],rr.inputs[0]); g.links.new(rr.outputs[0],bg.inputs[0]); e=rr.color_ramp.elements; e[0].position=0; e[0].color=(1.,.48,.20,1); e[1].position=.55; e[1].color=(.10,.20,.46,1); x_=rr.color_ramp.elements.new(.13); x_.color=(.80,.36,.34,1); bg.inputs[1].default_value=.55
    return bg
def dusk(st=.9,far=7000):
    d_=plane('dusk',(0,133,26),340,60,imgmat('duskm',TX+'dusk.png',1,emit=st),(pi/2,0,0)); d_.visible_diffuse=False; d_.visible_shadow=False; bpy.data.materials['duskm'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
    a_=area('farl',(0,62,26),(0,48,0),60,far,(1.,.34,.55)); return d_,a_
def paper(name,png,loc,w,h,rz=0): 
    o=plane(name,loc,w,h,imgmat(name,TX+png,.75,bump=.04),(0,0,rz),cuts=24)
    for v in o.data.vertices: v.co.z=.02+.08*max(0,(abs(v.co.x)/w*2-.72)/.28)**2*(1 if v.co.y>0 else .4)
    return o
def ped(n,h=1): return Fig(n[0],n[1],n[2],n[3],power=n[4] if len(n)>4 else 120)
moon=lambda **k:Fig('moon','#f3ece4','#fff6ea',.55,.2,**k); shadow=lambda **k:Fig('shadow','#15161a','#8f96a8',.6,**k); kid=lambda **k:Fig('kid','#ffb81f','#ffe08a',.8,power=k.pop('power',120),**k)
def crowd(n=15,power=45): return [Fig('g%d'%i,*CAST[i%15],power=power) for i in range(n)]
DANCE=['sway','up','dip','up','reach','sway','lean','up']
def dance(f,t,loc,flip,ph=0,yaw=0,spin=True,amp=1.,**k):
    b=beat(t)+ph; i=int(b//2); u=(b%2)/2; m=min(1,spring(u*1.5)); A_,B_=DANCE[(i-1)%8],DANCE[i%8]; y=yaw
    if spin and i%4==3: y+=2*pi*ez(u*1.15)*flip
    hop=.16*amp*abs(math.sin(pi*b)); f.set(A_,B_,max(0,min(1,m)),(loc[0],loc[1],loc[2]+hop),flip,yaw=y+.12*math.sin(pi*b/2),t=t,wind=.35+.4*abs(math.sin(pi*b/2)),**k)
CC=Actor.RINGS
def rimlink(q,name,loc,to,e,col=(.62,.78,1.),size=2.5):
    a_=area(name,loc,to,size,e,col); c_=bpy.data.collections.new(name); [c_.objects.link(o) for o in (q.a.body.o,q.a.dress.o,q.a.hair.o)]; a_.light_linking.receiver_collection=c_; return a_
class Chain:
    """linked clips along any curve"""
    def __init__(s_,n,m): s_.t=Tubes('chain',[N//3]*n,m if not isinstance(m,list) else m[0],8); s_.n=n; s_.o=s_.t.o; s_.P=C.P[::3][:N//3]; s_.d=C.dep[::3][:N//3]
    def set(s_,fn):
        it=[]
        for i in range(s_.n):
            p,dv,roll=fn(i); q=V3(dv).to_track_quat('X','Z').to_matrix().to_4x4(); M=Matrix.Translation(p)@q@Matrix.Rotation(roll,4,'X'); X=np.stack([s_.P[:,1]-1.7,s_.P[:,0],s_.d*.9,np.ones(len(s_.P))],1); it.append(((X@np.array(M).T)[:,:3],.062))
        s_.t.set(it)
def confetti(n,box,seed=1,cols=['#d8242f','#ffcf5c','#fff6ea','#ff8f7a','#e8b04a']):
    r=random.Random(seed); bpy.ops.mesh.primitive_circle_add(vertices=4 if len(cols)>2 else 14,radius=.14 if len(cols)>2 else .085,fill_type='NGON'); b=bpy.context.object.data; b.transform(Matrix.Rotation(pi/4,4,'Z')); b.transform(Matrix.Diagonal((1.25,.62,1,1)) if len(cols)>2 else Matrix()); bpy.data.objects.remove(bpy.context.object); ms=[]
    for c in cols: q=b.copy(); q.materials.append(mat('cf'+c,c,.6)); ms.append(q)
    O=[]
    for i in range(n): o=bpy.data.objects.new('cf',r.choice(ms)); s.collection.objects.link(o); O.append((o,[r.random() for _ in range(6)]))
    def f(t,on=1.):
        for o,q in O:
            z=(q[2]-t*(.07+.05*q[3]))%1; o.location=(lerp(box[0],box[1],q[0])+.7*math.sin(t*1.3+q[4]*9),lerp(box[2],box[3],q[1]),z*box[4]); o.rotation_euler=(t*2*q[3]+q[4]*6,t*1.5+q[5]*6,q[0]*6); o.scale=(on,)*3
    return f
# ------------------------------------------------------------------ shots
def evid():
    global KICK; KICK=0; bg=desk('day'); dk_,fa_=dusk(); bg.inputs[1].default_value=.32; bpy.data.objects['fl'].data.energy=420; bq=bouquet(21); r_=random.Random(2); P_=[(r_.uniform(1.75,3.0)*math.cos(a_)*(1+.9*r_.random()),.5+r_.uniform(1.3,3.0)*math.sin(a_)*(1+.6*r_.random()),.05) for a_ in [k_*2.39996 for k_ in range(64)]]; P_=[p_ for p_ in P_ if not(abs(p_[0])<1.5 and p_[1]<1.)]; P_.sort(key=lambda p_:math.hypot(p_[0],p_[1])); gd=votives([(4.1*math.cos(a_)*1.15,1.2+2.7*math.sin(a_),.05) for a_ in np.linspace(.25,pi-.25,11)],2); pk=area('pk',(-6,-5,5),(0,0,1.6),3,0,(1.,.35,.55)); go_=area('gog',(7,-3,5),(0,0,1.6),3,0,(1.,.68,.25)); bl_=area('blg',(0,8,6),(0,0,2),4,0,(.35,.55,1.)); cf=party(170,(-9,9,-2,14,9),5,.9); paper('form','form.png',(0,-1.45,0),20,26); st=decal('stamp','st_incident.png',(3.6,-3.3,.06),8.2,2.3,(0,0,.16)); A,B=moon(),shadow(); [setattr(tube('cl15',[(1.55+.50*i+(p[0])*.36,5.95+.10*math.sin(i*1.9)+(p[1]-1.7)*.40,.10+.03*d) for p,d in zip(C.P[::4],C.dep[::4])],.034,mat('cl_%d'%i,CAST[i][0],.22,.45,coat=.6),res=4),'rotation_euler',(0,0,0)) for i in range(15)]; sn_=sun((.42,-.50,-.62),3.4,(1.,.86,.66),2.2); gb=random.Random(4); gm=mat('gob','#000000',1); BR=[]
    for i in range(20):
        o=bpy.data.objects.new('gob',fmesh(4)); s.collection.objects.link(o); o.location=(-14+gb.uniform(-9,9),17+gb.uniform(-8,8),19+gb.uniform(-2,2)); o.scale=(gb.uniform(.7,1.5),)*3; o.rotation_euler=(gb.uniform(-.7,.7),gb.uniform(-.7,.7),gb.uniform(0,6)); o.visible_camera=False; o.visible_glossy=False; BR.append((o,o.location.copy(),gb.uniform(0,6)))
    tube('ruler',[(-7.2,-7.6,.12),(-7.2,3.6,.12)],.10,mat('rl','#c9a24a',.4,1))
    for i in range(23): box('tick',(-6.75,-7.6+i*.5,.05),(.5 if i%2==0 else .28,.04,.02),mat('tk','#23262b',.6),0)
    def f(t):
        u=ez((t-5.2)/2.2); g=ez((t-6.4)/1.6)
        show(dk_,t>5.4); fa_.data.energy=7000*ez((t-5.4)/1.6); sn_.data.energy=3.4*(1-ez((t-5.2)/1.8)); [setattr(o_,'location',l_+V3((.35*math.sin(t*.9+p_),.3*math.cos(t*.7+p_),0))) for o_,l_,p_ in BR]
        nd=spring((t-3.35)*1.4); bg.inputs[1].default_value=lerp(.32,.13,ez((t-5.)/2)); bg.inputs[0].default_value=[lerp(p,r_,ez((t-5.)/2)) for p,r_ in zip((.60,.62,.72,1),(.030,.035,.085,1))]; bpy.data.objects['win'].data.energy=lerp(9000,2600,ez((t-5.2)/1.8)); wob=.10*math.sin(t*9)*max(0,1-abs(t-2.9)/.6)
        for q,x,fl in ((A,-.72,1),(B,.72,-1)): q.set('C_','lean',ez((t-6.3)/1.9),(0,0,0),fl,t=t,glow=g,gown=ez((t-7.)/1.4),hair=ez((t-6.9)/1.4)); lay(q,V3((lerp(lerp(-1.5,x,nd) if fl>0 else x+.10*math.exp(-3*max(0,t-3.5))*(t>3.5),x*1.18,u),lerp(-1.2,.2,u),.08)),.10*fl+(lerp(.32,0,nd)+wob if fl>0 else 0),u)
        bloom(gd,t,6.35,.026); v_=spring((t-7.0)*1.1) if t>7. else 0; bq.location=(V3(A.hand)+V3(B.hand))/2+V3((0,-.30,.02)); bq.scale=(max(.001,.62*v_),)*3; [show(c_,t>7.) for c_ in bq.children]; w_=ez((t-5.5)/1.5); pk.data.energy=330*w_; go_.data.energy=560*w_; bl_.data.energy=900*w_; cf(t,1 if t>7.3 else .001)
        z=max(0,1-(t-4.45)/.16); show(st,t>4.45); st.location.z=.06+z*2.5; st.scale=(1+.3*z,)*3
        k=key([(0,V3((-1.3,7.8,24)),V3((-1.3,7.81,0)),50.),(1.4,V3((-1.3,7.4,23)),V3((-1.3,7.41,0)),50.),(3.6,V3((1.,-1.,22)),V3((1.,-.99,0)),50.),(4.9,V3((1.2,-1.2,20.5)),V3((1.2,-1.19,0)),50.),(7.6,V3((-1.5,-12.5,2.6)),V3((0,0,1.9)),46.),(9,V3((-.6,-10.2,2.4)),V3((0,0,2.0)),50.)],t); look(c0,k[0],k[1],k[2]*(1-.24*math.sin(pi*min(1,max(0,(t-4.9)/2.7)))),fs=1.1 if t>6 else 22,focus=(0,0,1.8) if t>6 else None)
    return f
SH['C_']=C
def wiretitle(T_=8.9,off=14.5):
    """the title, bent from the couple's wire, lifted out of the lake by eight lanterns that spell aditazzz"""
    J=json.load(open(TX+'wiretitle.json')); E=bpy.data.objects.new('ttl',None); s.collection.objects.link(E); wm=mat('ttlw','#fff1dc',.22,.35,coat=.6,emit=.62); gt=mat('ttlg','#e8b04a',.3,1,emit=.15); hm=mat('ttlh',(1,.42,.09),1,emit=22); ink=mat('ttli',(.012,.002,.002),.9); lgl=lanmat('ttlg2'); lgl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.9; [setattr(e_,'color',c_) for e_,c_ in zip(sorted([n for n in lgl.node_tree.nodes if n.type=='VALTORGB'][0].color_ramp.elements,key=lambda e_:e_.position),[(1,.46,.16,1),(1,.30,.08,1),(.55,.045,.01,1)])]; P=[]; Y=13.; fnt=bpy.data.fonts.load(ROOT+'assets/fonts/Caveat-Medium.ttf')
    def put(o): o.parent=E; o.visible_shadow=False; P.append(o); return o
    top=lambda k,z0,sz,x:max([z0+p[1]*sz for r in J[k]['s'] for p in r if abs(p[0]*sz-x)<.22] or [None],key=lambda v:-99 if v is None else v)
    low=lambda k,z0,sz,x:min([z0+p[1]*sz for r in J[k]['s'] for p in r if abs(p[0]*sz-x)<.22] or [99])
    ZG,SG,ZT,ST_=20.7,6.8,15.95,3.1
    for k,z0,sz,rr in (('goal',ZG,SG,.16),('they',ZT,ST_,.09)):
        for r in J[k]['s']: put(tube('tw',[(p[0]*sz,Y,z0+p[1]*sz) for p in r],rr,wm,res=5))
        for d in J[k]['dots']: bpy.ops.mesh.primitive_uv_sphere_add(radius=rr*1.75,segments=24,ring_count=12,location=(d[0]*sz,Y,z0+d[1]*sz)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(hm); put(o)
    lm=[o for o in bpy.data.objects if o.name.startswith('lantern')][0].data; LT=[]
    for i,ch in enumerate('aditazzz'):
        x=(i-3.5)*3.0; z=26.1+.32*math.sin(i*2.4); r_=1.42; o=bpy.data.objects.new('ttll',lm); o.location=(x,Y,z); o.scale=(r_,)*3; s.collection.objects.link(o); put(o); o.material_slots[0].link='OBJECT'; o.material_slots[0].material=lgl
        c=bpy.data.curves.new('ch','FONT'); c.body=ch; c.font=fnt; c.size=2.9; c.offset=.035; c.align_x='CENTER'; c.materials.append(ink); q=bpy.data.objects.new('ch',c); s.collection.objects.link(q); put(q); bpy.context.view_layer.update(); bb=[V3(v) for v in q.bound_box]; mid=sum(bb,V3((0,0,0)))/8; dv=V3((-2.4-x,-39.5,2.2-z)).normalized(); rx=pi/2+math.asin(-dv.z); q.matrix_basis=Matrix.Translation(V3((x,Y,z))+dv*r_*1.10)@Matrix.Rotation(math.atan2(dv.x,-dv.y),4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Translation(-mid)
        e=top('goal',ZG,SG,x*.82); put(tube('th',[(x,Y,z-1.3),(x*.82,Y,e if e else ZG+1)],.028,gt,res=2))
    for x in (-5.6,-1.5,2.5,6.):
        a,b=low('goal',ZG,SG,x),top('they',ZT,ST_,x)
        if a<99 and b: put(tube('th',[(x,Y,a),(x,Y,b)],.022,gt,res=2))
    l=bpy.data.lights.new('ttl','AREA'); l.energy=900; l.size=9; l.color=(1,.55,.3); lo=bpy.data.objects.new('ttlL',l); lo.location=(0,Y-9,22); lo.rotation_euler=(math.radians(82),0,0); lo.visible_camera=False; s.collection.objects.link(lo); put(lo)
    pr=plane('title',(0,Y,21.),26,14,mat('ttlp','#000000',1,alpha=0),(pi/2,0,0)); pr.visible_camera=pr.visible_glossy=pr.visible_shadow=pr.visible_diffuse=False; pr.parent=E
    def f(t):
        u=max(0,(t-T_)/2.0); k=1-math.exp(-3.4*u)*(math.cos(2.6*u)+.6*math.sin(2.6*u)); E.location=(.18*math.sin(t*.8),0,-25.2*(1-k)+.6+.12*math.sin(t*1.5)); E.rotation_euler=(0,.007*math.sin(t*1.1),0)
        for o in P: o.hide_render=(t>=off or t<T_)
        pr.hide_render=(t>=off or t<T_)
    return f
def lake2(season,keep=None,n=70,reg=(-26,26,-13,46)): o=lake(season); stars(strength=[1.6,2.6,2.4][season]); lotus(n,reg,3+season,keep or (lambda x,y:not(abs(x)<11.5 and -4<y<13) and math.hypot(x,y-24)>11.5 and not(abs(x)<9 and y<=-4))); return o
def wed(SEG,dark=None,season=0,kidon=False,words=False):
    o=lake2(season); A,B=moon(power=170),shadow(power=170); G=crowd(); K=kid(power=60) if kidon else None; cf=party(620,(-17,17,-7,24,15),1,1.25,streamers=60,emit=.8) if season==0 else party(560,(-22,22,-13,34,17),3,.55,['#ffffff','#ffe3ee'],0,emit=.45) if season==1 else None; cf2=party(260,(-14,14,-4,18,14),8,1.,streamers=30) if season==1 else None; bq=bouquet(21) if season<2 else None; FW=fireworks([(9.9,-34,75,30,9,'#ff4f9a'),(11.2,36,80,33,10,'#ffc62e'),(12.6,-28,85,37,9,'#37e0cf'),(13.5,30,75,27,8,'#ff5a3c'),(15.2,-22,75,30,9,'#ffc62e'),(16.9,25,78,33,10,'#ff4f9a'),(18.8,-20,70,27,9,'#37e0cf'),(20.0,14,72,31,10,'#ffc62e'),(21.2,-16,72,30,10,'#ff4f9a'),(22.6,20,70,28,9,'#a06bff'),(23.2,-22,72,30,10,'#ffc62e')]) if season==0 else fireworks([(102.6,-26,75,30,9,'#ffc62e'),(104.2,27,78,32,10,'#ff4f9a'),(105.6,-20,75,34,9,'#37e0cf'),(114.4,-24,75,28,9,'#ff4f9a'),(115.8,20,75,30,10,'#ffc62e'),(117.8,-44,80,30,11,'#ff4f9a'),(118.8,45,80,31,11,'#37e0cf'),(119.8,-43,80,24,10,'#ffc62e'),(120.9,44,80,25,10,'#a06bff')]) if season==1 else None; ck=None; WG=[]; shore=votives([(9.9*math.cos(a_)*1.04,4.3+7.1*math.sin(a_),.0) for a_ in np.linspace(math.radians(-16),math.radians(196),26)],season+4,.9,1.2)
    if season==1: lathe('dais',[(0,.0),(3.3,.0),(3.3,.42),(3.15,.5),(0,.5)],mat('dais','#7a0f1c',.2,coat=1)); ck=cake((0,6.6,1.55),.80); WG=[wineglass() for _ in range(10)]; lathe('dais2',[(3.32,.40),(3.36,.46),(3.32,.52)],mat('daisg','#e8b04a',.22,1)); [setattr(z_,'location',(0,6.6,0)) for z_ in bpy.data.objects if z_.name.startswith('dais')]; sn=None
    ti=wiretitle() if SEG[0][0]==8.9 else None
    rl_=[rimlink(B,'rmb0',(5.5,5.,6.5),(0,0,2.6),2600),rimlink(B,'rmb1',(-6,-6,7),(0,0,2.6),1500,(.75,.85,1.))]
    if season<2: ck_=area('cpk',(-5,-10,6),(0,0,2.6),2.5,1100 if season==1 else 500,(1.,.80,.60)); ck_.visible_glossy=False
    kl=None; MO=[(z,z.location.copy()) for z in bpy.data.objects if z.type=='MESH' and z.data.materials and z.data.materials[0] and z.data.materials[0].name=='moon'] if dark else []
    if season==1: kl=bpy.data.objects.new('kl',o['lan'][0][0].data); kl.scale=(.44,)*3; kg=mat('klg','#d9480a',.75,emit=.95); kl.material_slots[0].link='OBJECT'; kl.material_slots[0].material=kg; s.collection.objects.link(kl); kl.visible_shadow=False; kq=bpy.data.objects.new('kq',bpy.data.lights.new('kq','POINT')); kq.data.color=(1,.35,.12); s.collection.objects.link(kq)
    dr=[(decal('w%d'%i,'../tex/dress.png',(0,0,-50),18.6,9.98,(pi/2,0,0),emit=2.)) for i in range(1)] if words else []
    def f(t):
        o['water'].inputs['W'].default_value=t*.35; sp=lerp(1,0,ez((t-dark[0])/8)) if dark else 1
        for z,x,y,p,v in o['sky']: z.location=(x+1.2*math.sin(t*.5+p*9),y,((t-102)*.62*v+p*30)%34)
        if dark:
            for i,m_ in enumerate(o['LM']): w_=1-ez((t-lerp(dark[0]-1,dark[1],((i*3)%8)/8))/.35); m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.5*w_+.01; [setattr(l,'energy',e_*w_) for l,e_,g_ in o['LL'] if g_==i]
        for i,g in enumerate(G):
            an=math.radians(-22+224*i/14)+.13*math.sin(beat(t)*pi/8); x,y=8.2*math.cos(an)+(6.6 if dark and i==0 and t>=168.1 else 0),4.3+5.4*math.sin(an)-(3. if dark and i==0 and t>=168.1 else 0); gl=1; cl=0
            if dark: t0=lerp(dark[0],dark[1],((i*7)%15)/15); un=1-ez((t-t0)/1.1); cl=ez((t-t0-.75)/1.5); gl=1-ez((t-t0-1.3)/1.)
            if dark and t>t0: g.set('lean','lean',0,(x,y,.02),1 if x<0 else -1,yaw=-.3*x/8,t=t,close=cl,glow=gl,gown=un,hair=un,wave=0.)
            else: dance(g,t,(x,y,.02),1 if x<0 else -1,ph=(i%2)*1.,yaw=math.atan2(y+13,x)-pi/2,glow=1)
        q=.5*math.sin((t-SEG[0][0])*.4)
        if dark: [setattr(l_.data,'energy',e_*(.25+.75*sp)) for l_,e_ in zip(rl_,(2600,1500))]
        for fg,sd in ((A,1),(B,-1)): dance(fg,t,(-(2.35 if K else 1.6)*sd*math.cos(q),-1.6*sd*math.sin(q)*.6,.02),sd,yaw=q*.5+(2*pi*ez((beat(t)%8-(6. if sd>0 else 7.))/1.)*sd if beat(t)%8>=6 else 0),spin=False,glow=1.25,sc=1.24)
        if K:
            kc=ez((t-175.9)/1.7) if dark else 0; ku=1-ez((t-175.2)/1.1) if dark else 1
            if ku<.999: K.set('up','up',0,(0,-1.7,.02),-1,t=t,sc=.56,close=kc,glow=1-ez((t-176.9)/1.),gown=ku,hair=ku,wave=0.)
            else: dance(K,t,(0,-1.7,.02),-1,ph=1,sc=.56,amp=1.6)
        if kl: v_=max(0,t-111.5); kl.location=(.55+.55*v_,-1.7+3.4*v_,2.9+.08*math.sin(t*3)+1.9*v_**1.25); kh_=V3(K.hand)+V3((0,-.12,.40)); kl.location=kh_.lerp(kl.location,ez(v_/1.6)); kn_=ez((t-108.4)/.9); kl.scale=(.44*max(kn_,.001),)*3; show(kl,108.4<t<117.6); kq.location=kl.location; kq.data.energy=260*kn_ if 108.4<t<117.6 else 0
        if ti: ti(t)
        if cf: cf(t)
        if cf2: cf2(t,1 if t<106.7 or t>113.6 else .001)
        if FW: FW(t)
        if bq: bq.location=V3(A.hand)+V3((.05,-.22,-.05)); bq.scale=(.5,)*3; bq.rotation_euler=(.35,.15*math.sin(t*2),t*.2); vis=not(season==1 and t>113.6); [show(c_,vis) for c_ in bq.children]
        for i_,w in enumerate(WG):
            if i_<2: q_=(A,B)[i_]; on_=t>113.6
            else: q_=G[[1,3,5,6,8,9,11,13][i_-2]]; on_=True
            w.location=V3(q_.hand)+V3((0,-.05,-.27)); w.scale=(1.05 if i_<2 else .85,)*3; w.rotation_euler=(.10*math.sin(t*2+i_),.16*math.sin(t*2.4+i_),0); [show(c_,on_) for c_ in w.children]
        for d_ in dr:
            v=ez((t-117.9)/.8); d_.location=(0,13,18.7); d_.scale=(max(v,.001),)*3
        for z,l_ in MO: z.location=l_+(V3((52,0,-8)) if 168.1<=t<171.2 else V3((0,0,0)))   # one woman alone: the moon beside her, no lantern in front of it
        camseg(SEG,t)
    return f
def hook(): return wed([(8.9,(-8,-30,1.4),(0,13,12.3),25,(-2.2,-25.5,2.2),(0,13,13.7),26,4.),(14.5,(3.4,-12.4,2.),(0,0,2.9),40,(-2.6,-11.4,2.3),(0,0,3.),41,.45,(0,0,2.6)),(18.55,(-11,-9,1.),(0,2,3),30,(9,-10,5.5),(0,3,2.4),28,1.2),(22.6,(-3,-17,1.),(0,6,4.5),26,(0,-12,1.6),(0,6,4.8),26,2)])
def wedding(): return wed([(102.1,(0,-9,1.1),(0,8,5.5),26,(0,-15,3.2),(0,5,4.4),28,1.5),(106.7,(5.5,-10.5,1.5),(0,0,2.5),36,(-3,-11.,2.4),(0,0,2.6),36,.7,(0,0,2.4)),(110.2,(1.6,-10.6,1.3),(0,-1.7,2.1),42,(-.8,-11.6,1.),(-.6,0,4.9),32,.7,(.3,-1.8,2.)),(113.6,(-9,-11,3.4),(0,2,3.),32,(4,-12.6,2.),(0,0,3.),34,.8,(0,0,2.6)),(117.6,(3,-17,1.8),(0,10,8.6),25,(0,-23,2.6),(0,12,9.2),25,2.5)],season=1,kidon=True,words=True)
def last(): return wed([(159.8,(7,-13,1.4),(0,3,3.6),28,(-4,-13,2.4),(0,3,3.4),28,1.5),(163.9,(-3.4,-12.2,1.8),(0,0,2.9),40,(2.8,-11.4,2.3),(0,0,2.9),41,.45,(0,0,2.6)),(168.1,(12.8,-11.2,1.7),(14.6,-.7,2.2),42,(13.6,-9.8,1.7),(14.4,-.7,2.),42,.5,(14.2,-.7,2.)),(171.2,(-9,-13,1.8),(0,3,3.2),27,(3,-13.4,2.4),(0,2,3.),29,1.5),(174.4,(0,-13,2.2),(0,0,2.7),40,(0,-11.4,2.1),(0,-.4,2.6),40,.6,(0,-.6,1.8))],dark=(168.75,174.8),season=2,kidon=True)
def chipcity(night=1.):
    bg=desk('night',False); r=random.Random(11); base=mat('pcb','#07130f',.35,coat=.5,bump=.05); plane('pcb',(0,60,0),260,260,base); gm=mat('trace',(1,.40,.07),.25,1,emit=.5); O={'g':gm}; bl=[mat('ic%d'%i,c,.38,.1,coat=.3) for i,c in enumerate(['#0f1013','#15171c','#1b1d22'])]; wn=mat('win',(1,.62,.25),1,emit=3); O['wn']=wn
    for i in range(170):
        x=r.choice([-1,1])*r.uniform(5.2,60); y=r.uniform(-12,120); w,d,h=r.uniform(2,6),r.uniform(2,6),r.uniform(.8,3)*(1+max(0,y)/22)
        if abs(x)-w/2<4.2: continue
        box('blk',(x,y,h/2),(w,d,h),r.choice(bl),.08)
        for k in range(int(w*1.6)): box('pin',(x-w/2+.3+k*.62,y-d/2-.16,.16),(.22,.36,.22),gm,0)
        if h>2: [box('lit',(x+r.uniform(-w/2+.3,w/2-.3),y-d/2-.02,r.uniform(.6,h-.3)),(.22,.03,.12),wn,0) for _ in range(int(h*1.6))]
    for i in range(-6,7): tube('tr',[(i*.62,-30,.03),(i*.62,140,.03)],.045,gm,res=1)
    for i in range(60): y=-10+i*2.2; sd=r.choice([-1,1]); x0=sd*4.; tube('tr',[(x0,y-3,.03),(x0,y,.03),(x0+sd*2,y+2,.03),(x0+sd*60,y+2,.03)],.05,gm,res=1)
    stars(260,9,strength=2.4); area('key',(-14,-6,16),(0,4,0),8,1500,(.5,.65,1.)); area('rimm',(16,30,14),(0,4,1),8,3800,(1.,.6,.35)); return O
def chip():
    chipcity(); G=[Fig('p%d'%i,'#9aa0aa','#c8ccd4',1,.25,heart=False,dress=False,hair=False) for i in range(24)]; pm=imgmat('pg',TX+'tag.png',.8); pgs=[plane('pg',(0,0,-9),1.5,1.05,pm,(pi/2,0,0)) for _ in G]; S=moon(); w=decal('come','come.png',(0,2.6,4.95),11.6,2.9,(pi/2,0,0),emit=2.6,reveal=2); area('sw',(0,-6,7),(0,0,1.5),3,500,(1,.85,.7))
    def f(t):
        b=beat(t)
        for i,g in enumerate(G):
            sd=-1 if i%2 else 1; y=((i//2)*5.2+(t-24)*2.6)%62.4-23.6 if t<28.7 else ((i//2)*5.2+(t-24)*2.6)%42+1.5; x=sd*(2.3 if t<28.7 else 3.3); z=.05+.28*abs(math.sin(pi*b)); in_=1. if t<28.7 else max(.001,ez((y-1.5)/1.5)); z=z if t<28.7 or i<16 else -60; g.set('C_','C_',0,(x,y,z),sd,yaw=.25*sd,t=t,sc=in_); pgs[i].scale=(in_,)*3; pgs[i].location=(x,y-.35*in_,z+1.9*in_); pgs[i].rotation_euler=(pi/2-.1,.08*math.sin(pi*b),0)
        k=ez((t-29.5)/1.6); S.set('C_','swan',k,(0,0,.05+.22*abs(math.sin(pi*b))*(1-k)),1,t=t,glow=k,gown=.0,hair=.0); reveal(w,min(1,max(0,(t-30.1)/2.1)))
        camseg([(24.3,(0,-16,7),(0,14,1.2),24,(0,-12,2.2),(0,8,2.2),26,9),(28.7,(2.6,-11.4,2.9),(0,-.3,2.3),37,(-.6,-12.2,3.2),(0,0,2.75),36,5,(0,-.3,2.))],t)
    return f
def home():
    bgh=desk('night'); dusk(far=4000); bgh.inputs[0].default_value=(.004,.003,.022,1); bgh.inputs[1].default_value=1.; sand=pbr('sand','dry_riverbed_rock',.08,1,(1.,.78,.55)) ; sand=mat('sand','#d8a868',.95,bump=1.,bscale=60); box('tray',(0,2,.35),(17,14,.9),mat('tr','#3a1712',.35,coat=.6),.15); box('sand',(0,2,.72),(15.8,12.8,.35),sand,.05); wt=mat('wt',(.004,.012,.025),.03); bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=1,depth=.02,location=(0,1.6,.975)); wa=bpy.context.object; wa.data.materials.append(wt); area('warm',(9,-10,9),(0,1,1),4,1100,(1.,.66,.4)); red=mat('lq','#c4121f',.25,coat=1); gold=mat('gd','#e8b04a',.22,1); TB=[]
    P0=(0,4.4); tm=mat('tr2','#4a1c16',.35,coat=.6); [box('rim',c_,z_,tm,.1) for c_,z_ in (((0,-4.75,.75),(17.4,.5,1.5)),((0,8.75,.75),(17.4,.5,1.5)),((-8.45,2,.75),(.5,14,1.5)),((8.45,2,.75),(.5,14,1.5)))]
    for k in range(26): tube('rake',[(-7.7+15.4*j/60,-3.9+k*.46+.10*math.sin(j*.35+k*.2),.90) for j in range(61)],.055,sand,res=1)
    for z0,R0,R1,hh,d0 in ((4.0,3.3,1.5,1.3,3),(5.5,2.3,.12,1.5,4)):
        for i in range(8): a0=2*pi*(i+.5)/8; TB.append((tube('rf',[(P0[0]+(R0+(R1-R0)*t**.62)*math.cos(a0),P0[1]+(R0+(R1-R0)*t**.62)*math.sin(a0),z0+hh*t**1.55+.3*(1-t)**6) for t in [j/20 for j in range(21)]],.07,red,res=3),d0+i*.06))
        for q in (0,.33,.66): TB.append((tube('rr',[(P0[0]+(R0+(R1-R0)*q**.62)*math.cos(2*pi*(i+.5)/8),P0[1]+(R0+(R1-R0)*q**.62)*math.sin(2*pi*(i+.5)/8),z0+hh*q**1.55+.3*(1-q)**6) for i in range(9)],.08 if q==0 else .05,gold if q==0 else red,res=2),d0+.5+q))
    for i in range(8): a0=2*pi*(i+.5)/8; TB.append((tube('ps',[(2.6*math.cos(a0),4.4+2.6*math.sin(a0),.9),(2.6*math.cos(a0),4.4+2.6*math.sin(a0),4.3)],.09,red,res=3),1.8+i*.07))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.5,location=(0,1.9,3.5),segments=24,ring_count=16); la=bpy.context.object; bpy.ops.object.shade_smooth(); lm=mat('lm',(1,.16,.04),1,emit=6); la.data.materials.append(lm); l=bpy.data.lights.new('l','POINT'); l.color=(1,.3,.1); l.shadow_soft_size=.4; lo=bpy.data.objects.new('l',l); lo.location=(0,1.7,3.4); s.collection.objects.link(lo); A,B=moon(),shadow(); PR=[]; Hs=[]; go=mat('gdh','#e8b04a',.22,1)
    def pop(o,d0): o['s1']=o.scale.x; PR.append((o,d0)); return o
    def asset(n,loc,sc,rz,d0,file=None): e=gltf(n,file or n+'.gltf',loc,sc,rz); return pop(e,d0)
    pl_=plane('plate',(0,1.05,4.62),1.9,.70,imgmat('platem',TX+'plate.png',.35,emit=.12),(pi/2,0,0)); pop(pl_,5.0); pop(box('plb',(0,1.10,4.62),(2.04,.08,.84),go,.03),4.95)
    pop(lathe('rugd',[(0,0),(2.25,0),(2.25,.03),(1.95,.035),(1.95,.045),(0,.045)],mat('rugr','#e8366b',.95,bump=.4),loc=(0,4.4,.93)),4.0); pop(lathe('rugd2',[(0,0),(1.55,0),(1.55,.055),(0,.055)],mat('rugy','#ffc13a',.95,bump=.4),loc=(0,4.4,.93)),4.1)
    pop(lathe('tbh',[(0,0),(.55,0),(.5,.06),(.09,.12),(.09,.62),(.85,.66),(.85,.74),(0,.74)],mat('tbhm','#8a3b1c',.4,coat=.5),loc=(0,3.6,.98)),4.3); asset('tea_set_01',(0,3.6,1.72),2.6,20,4.5)
    for i,(x,y,c) in enumerate([(-1.25,3.3,'#19b5a5'),(1.25,3.3,'#ff7a2f'),(-1.0,4.6,'#ffd23c'),(1.0,4.6,'#8f5bff')]): bpy.ops.mesh.primitive_uv_sphere_add(radius=.48,segments=24,ring_count=14,location=(x,y,1.14)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.transform(Matrix.Diagonal((1,1,.42,1))); o.data.materials.append(mat('cush%d'%i,c,.9,sheen=.6)); pop(o,4.35+i*.07)
    for i,sd in enumerate((-1,1)):   # curtains tied back at the front posts
        for k in range(7): x0=sd*(.98-.11*k); pop(tube('curt',[(x0*1.0,1.98,4.25),(sd*(1.0-.09*k),1.96,3.4),(sd*(1.02-.03*k),1.95,2.4),(sd*(1.0-.05*k),1.95,1.6),(sd*(1.02-.085*k),1.95,1.0)],.062,mat('curtm','#ff5f8f',.6,sss=.3,sheen=.5),res=3),4.7+.03*k)
    stn=mat('stn','#8b8078',.85,bump=.5,bscale=6)
    for x_,y_,r_,d_ in ((-3.55,2.2,.95,4.6),(3.6,2.3,.95,4.7),(-2.9,.2,.8,4.9),(3.0,.35,1.0,5.0)): pop(lathe('stone',[(0,-.1),(r_,-.1),(r_*1.02,.05),(r_*.9,.14),(0,.15)],stn,28,loc=(x_,y_,.96)),d_)
    asset('potted_plant_01',(-3.55,2.2,1.09),1.9,30,4.9); asset('potted_plant_02',(3.6,2.3,1.09),1.9,200,5.05); [pop(v_,5.2+.08*i_) for i_,v_ in enumerate(votives([(-3.2,.05,1.10),(-2.75,.35,1.10),(-2.65,-.10,1.10),(2.7,.2,1.10),(3.2,.05,1.10),(3.35,.55,1.10),(2.95,.65,1.10)],6,.75,1.05))]
    def tree(x,y,h,seed,d0):
        r=random.Random(seed); e=bpy.data.objects.new('tree',None); s.collection.objects.link(e); e.location=(x,y,.9); bk=mat('bark','#4a2a1e',.8,bump=.6); E=[]
        def br(p,d,L_,w,dep):
            pts=[p]; q=p.copy(); d=d.copy()
            for i in range(6): d=(d+V3((r.uniform(-.22,.22),r.uniform(-.22,.22),r.uniform(-.02,.16)))).normalized(); q=q+d*L_/6; pts.append(q.copy())
            tube('brn',pts,w,bk,res=2).parent=e
            if dep: bpy.ops.mesh.primitive_uv_sphere_add(radius=w*1.02,segments=12,ring_count=8,location=pts[-1]); jo=bpy.context.object; jo.name='brj'; jo.data.materials.append(bk); jo.parent=e
            if dep==0 or w<.03: E.extend(pts[2:])
            else: [br(pts[-1-(k%3)],(d+V3((r.uniform(-.9,.9),r.uniform(-.9,.9),r.uniform(-.1,.5)))).normalized(),L_*.72,w*.6,dep-1) for k in range(3)]
        br(V3((0,0,0)),V3((-.12*x/abs(x),0,1)),h,.17,3)
        for i in range(330): p=r.choice(E); flower([4,7][0] if i%2 else 7,p+V3([r.gauss(0,.20) for _ in range(3)]),r.uniform(.10,.17),(r.uniform(0,6),r.uniform(0,6),0),e)
        pop(e,d0)
    FM[4]=petals('bl1',COSMO,'#ff6fa8','#ffe0ee',core='#ffe45c',seed=1,ncore=10,emit=.25,leaves=0); FM[7]=petals('bl2',COSMO,'#ffb0cf','#fff4f8',core='#ffd23c',seed=2,ncore=10,emit=.25,leaves=0); tree(5.6,6.0,2.1,3,3.4); tree(-6.0,6.6,2.4,7,3.7); FM.pop(4); FM.pop(7)
    rg=random.Random(9); Hs=garden([(rg.uniform(-7.4,7.4),rg.choice([rg.uniform(6.8,8.1),rg.uniform(7.2,8.2)]),.9) for _ in range(34)]+[(sd*rg.uniform(6.3,7.6),rg.uniform(-3.6,7),.9) for sd in (-1,1) for _ in range(20)]+[(rg.uniform(-7.2,7.2),rg.uniform(-4.3,-3.8),.9) for _ in range(20)],6,.28,.52); LT=lotus(9,(-4.6,4.6,-1.4,.6),4,lambda x,y:(x/4.7)**2+((y-1.6)/3.2)**2<1 and abs(x)>1.1); [setattr(z,'location',V3((z.location.x,z.location.y,1.0 if z.name[:3]=='pad' else 1.03))) for z in bpy.data.objects if z.name.split('.')[0] in ('pad','lotus')]; [setattr(z,'scale',z.scale*.62) for z in bpy.data.objects if z.name.split('.')[0] in ('pad','lotus')]; [pop(z,2.6+.1*(i%9)) for i,z in enumerate([z for z in bpy.data.objects if z.name.split('.')[0] in ('pad','lotus')])]
    bulbs('bstr',[(x0+(x1-x0)*u,y0+(y1-y0)*u,z0+(z1-z0)*u-sg*4*u*(1-u)) for (x0,y0,z0),(x1,y1,z1),sg in (((-6.2,5.2,3.9),(-2.7,1.9,4.42),.55),((-2.7,1.9,4.42),(2.7,1.9,4.42),.42),((2.7,1.9,4.42),(6.0,5.0,3.9),.55)) for u in np.linspace(0,1,24)],27,((1,.62,.25),(1,.30,.45),(.25,.9,.8),(1,.8,.2)),r=.085,strength=0,light=0); BM=[m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for m_ in bpy.data.materials if m_.name.startswith('blb')]; hl=area('homel',(0,-7,7),(0,3,2),4,0,(1,.72,.45)); hl.visible_glossy=False; bk_=area('homeb',(0,13,7),(0,4,2),5,1500,(1.,.42,.62)); bk_.visible_glossy=False; [setattr(z,'visible_glossy',False) for z in bpy.data.objects if z.name.startswith(('moon','edge','warm','front')) and z.type=='LIGHT']; inl=bpy.data.lights.new('inl','POINT'); inl.color=(1,.66,.32); inl.shadow_soft_size=.5; io=bpy.data.objects.new('inl',inl); io.location=(0,3.2,3.7); s.collection.objects.link(io); [setattr(z,'hide_render',False) for z in Hs]
    def f(t):
        u=t-32.9; wa.scale=(max(.01,5.2*ez((u-.9)/2.6)),max(.01,3.6*ez((u-.9)/2.6)),1)
        for o,d0 in TB: o.data.bevel_factor_end=ez((u-d0*.95-.4)/.8); show(o,u>d0*.95+.4)
        bloom(Hs,u,3.0,.034,.6); [setattr(e_,'default_value',18*ez((u-5.2)/.5)) for e_ in BM]; hl.data.energy=800*ez((u-4.6)/1.4); inl.energy=520*ez((u-5.)/1.)
        for o,d0 in PR: k_=(ez((u-d0*.92)/1.1) if o.name.startswith('tree') else spring((u-d0*.92)*1.5)) if u>d0*.92 else 0; o.scale=(max(.0005,o['s1']*k_),)*3
        v=ez((u-5.6)/.4); l.energy=900*v; la.scale=(max(.01,spring((u-5.6)*1.2)),)*3; lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.5*v+.05
        for q,x,sd in ((A,-1,1),(B,1,-1)): w=ez(u/2.2); dance(q,t,(sd*-1*lerp(1.4,4.6,w),lerp(-3.0,-1.6,w),.92),sd,spin=False,amp=.8)
        camseg([(32.9,(0,-13,9),(0,1,1.2),32,(-4,-13.5,4.2),(0,2,2.8),34,3),(37.,(4.4,-12.2,5.2),(0,2.0,2.9),32,(.4,-12.9,5.4),(0,2.2,2.95),33,2.6,(0,1.2,2.6))],t)
    return f
def girl():
    desk('night'); dusk(); paper('form','inv.png',(0,2,0),26,34); A,B=moon(),shadow(); G=crowd(6,40); K=kid(); st=decal('dev','st_deviation.png',(0,-5.3,.1),8.5,2.4,(0,0,-.06)); cf=party(330,(-9,9,-3,10,9),4,1.05); rg=random.Random(3); gd=votives([(8.6*math.cos(a_),1.6+6.6*math.sin(a_),.06) for a_ in np.linspace(.12,pi-.12,17)],5); wk=area('wk',(-7,-9,8),(0,0,1.4),4,700,(1.,.80,.62)); wp=area('wp',(8,-5,6),(0,0,1.6),3,300,(1.,.38,.58)); wt_=area('wt_',(0,-6,16),(0,-3,0),7,650,(1,.97,.92)); bm=mat('pb','#fffaf0',.7); V=[(-1.6,0,.9),(1.6,0,.9),(-.8,-.5,.75),(.8,-.5,.75),(-.8,.5,.75),(.8,.5,.75),(-.75,0,0),(.75,0,0),(0,0,1.7)]; bo=add('boat',V,[(0,2,6),(2,3,7,6),(3,1,7),(0,6,4),(4,6,7,5),(5,7,1),(2,3,8),(4,8,5)],bm,False); q=bo.modifiers.new('t','SOLIDIFY'); q.thickness=.02
    def f(t):
        bloom(gd,t,41.6,.022)
        k=ez((t-41.7)/1.0); j=max(0,1-(t-48.05)/.5) if t>48.05 else 0; K.set('C_','up' if beat(t)%4<2 else 'sway',k,(0,-.6,.05+.14*abs(math.sin(pi*beat(t)))*k+1.0*j*(1-j)*4*.5),1,yaw=2*pi*3*(1-ez((t-41.2)/1.8)),sc=.55*(.4+.6*ez((t-41.1)/.8)),t=t,glow=k)
        for q_,x,sd in ((A,-2.3,1),(B,2.3,-1)): q_.set('hold','bow' if t<43.3 else 'lean',ez((t-41.1)/1.),(x,0,.05),sd,t=t,wind=.2)
        for i,g in enumerate(G): sd=1 if i<3 else -1; dance(g,t,(-sd*(4.4+1.6*(i%3)),1.5+1.7*(i%3),.05),sd,ph=i%2,spin=False)
        bo.scale=(1.05,)*3; bo.location=(lerp(-12,12,(t-43.2)/3.2),6.0,.06+.1*math.sin(t*5)); bo.rotation_euler=(.06*math.sin(t*4),.05*math.sin(t*5),0); show(bo,False); cf(t,1 if t>42.2 else .001); z=max(0,1-(t-48.0)/.14); show(st,t>48.); st.location.z=.1+z*6; st.scale=(1+z,)*3
        camseg([(41.1,(1.4,-9.6,1.9),(0,0,1.95),40,(-.6,-10.4,2.1),(0,0,1.95),39,1.6,(0,-.6,1.4)),(43.3,(0,-14,3.),(0,0,1.7),36,(0,-13,3.6),(0,0,1.6),36,9),(47.7,(0,-17,9.5),(0,-1.9,.9),36,(0,-16.2,9.),(0,-1.9,.9),37,12)],t)
    return f
def ours():
    global KICK; KICK=0; desk('dawn'); r=random.Random(8); P=[]; q_=[o for o in bpy.data.objects if o.name.startswith('sun')][0]; q_.data.color=(1.,.86,.70); q_.data.energy=3.3; b_=s.world.node_tree.nodes['Background'].inputs; b_[0].default_value=(.62,.70,.95,1); b_[1].default_value=.42
    for i in range(150): x,y=r.uniform(-34,34),r.uniform(-26,34); k=0 if i>143 else r.randrange(7); P.append(paper('let%d_%d'%(i%7,i),'let%d.png'%(i%7),(x,y,.02+i*.012),9.6,12,r.uniform(-.5,.5)))
    for i,(x,y) in enumerate([(-5.4,1),(5.4,-1),(-1,-12),(10,11),(-11,12)]): P.append(paper('top%d'%i,'let%d.png'%[2,0,5,3,6][i],(x,y,2.+i*.03),9.6,12,[-.08,.1,-.16,.2,-.2][i]))
    gx=garden([(-9.2,-4.4,2.25),(10.8,5.0,2.25),(-10.4,6.6,2.3),(10.6,-6.8,2.3)],12,.9,1.5)
    rp=paper('rep','form2.png',(0,0,3.),20,26)
    def f(t): u=ez((t-51.3)/1.1); rp.location=(u*34,u*9,3+u*5); rp.rotation_euler=(0,u*.5,-u*.7); k=key([(49.4,V3((0,7.55,31)),V3((0,7.6,0)),44.),(50.9,V3((0,7.55,29.5)),V3((0,7.6,0)),44.),(51.4,V3((0,7.4,29)),V3((0,7.5,0)),44.),(52.7,V3((0,.6,27)),V3((0,.7,0)),44.),(54.3,V3((0,.2,23.5)),V3((0,.3,0)),44.)],t); look(c0,*k,fs=8)
    return f
def ask():
    bg=desk('day'); paper('todo','todo.png',(0,6,0),46,60); LB=[]; r6=random.Random(12)
    for i in range(46):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r6.uniform(.5,1.25),segments=16,ring_count=10,location=(r6.uniform(-52,52),r6.uniform(17,52),r6.uniform(3.5,17))); z=bpy.context.object; z.data.materials.append(mat('lb%d'%i,r6.choice([(1,.10,.02),(1,.24,.05),(1,.45,.12)]),1,emit=.01)); LB.append((z.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],57+(z.location.x+52)/104*8+r6.uniform(-.6,.6),r6.uniform(1.6,3.2)))
    rd=plane('redp',(0,0,.07),90,70,mat('redp','#b3122f',.6,coat=.15,bump=.05)); A,B=moon(),shadow(); G=crowd(); cf=party(620,(-17,17,-5,18,13),2,1.45,streamers=70,emit=.85); rg=random.Random(4); gdn=votives([(-27+2.7*k_+rg.uniform(-.5,.5),8.+rg.uniform(-.6,1.4),.1) for k_ in range(21)],9,1.,1.3); [setattr(z,'hide_render',True) for z in gdn]; bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=4.7,depth=.03,location=(0,0,.10)); gd=bpy.context.object; gd.data.materials.append(mat('gdisc','#f2b233',.42,.35,coat=.4)); rn=random.Random(21); gdt=votives([(13.0*math.cos(a_)*1.1,11.*math.sin(a_),.1) for a_ in [2*pi*k_/44 for k_ in range(44)]],17,1.1,1.4); gdi=[]; tl=area('topl',(-7,-9,20),(0,0,0),9,10,(1.,.90,.78)); sl=area('love',(0,-14,12),(0,0,2),10,10,(1.,.5,.35)); 
    gdm=garden([(13.4+rn.uniform(-.7,1.9),-6+k_*.95+rn.uniform(-.3,.3),.1) for k_ in range(27)],23,.7,1.35)
    GL_=[o_ for o_ in bpy.data.objects if o_.type=='LIGHT' and o_.name.split('.')[0] in ('win','fl','topl','love')]
    def f(t):
        for o_ in GL_: o_.visible_glossy=t<=65.8
        bloom(gdm,t if t<59.9 else 0,57.0,.035); bloom(gdn,t if t<65.8 else 0,59.6,.03)
        bloom(gdt,t if t>65.8 else 0,65.8,.012); bloom(gdi,t,69.7,.03); tl.data.energy=5200 if t>65.8 else 0; sl.data.energy=1500*ez((t-54)/8); wm_=ez((t-55)/9); show(rd,t>65.8); show(gd,t>65.8); gd.scale=(max(.01,spring((t-65.8)*1.1)),)*2+(1,); bg.inputs[0].default_value=(lerp(.030,.085,wm_),lerp(.036,.012,wm_),lerp(.085,.030,wm_),1); bg.inputs[1].default_value=.9; [setattr(e_,'default_value',.01+a_*spring((t-t_)*1.2)) for e_,t_,a_ in LB]; bpy.data.objects['win'].data.color=(lerp(.92,1,wm_),lerp(.97,.40,wm_),lerp(1,.24,wm_)); bpy.data.objects['win'].data.energy=4300 if 56.9<=t<59.9 else lerp(5200,3600,wm_); bpy.data.objects['fl'].data.energy=lerp(700,260,wm_); b=beat(t)
        if t<56.9:
            k=ez((t-54.4)/1.1); A.set('C_','reach',k,(-1.5,0,.05),1,t=t,glow=k); m=ez((t-55.3)/1.1); B.set('C_','lean',m,(lerp(1.9,1.35,m),0,.05),-1,t=t,glow=m)
            for i,g in enumerate(G): g.set('C_','C_',0,((i-7)*2.4+(3.8 if i>6 else -1.4),6.5+(i%3)*1.6,.05),1,yaw=(i%5-2)*.2,t=t,glow=0)
        else:
            cir=t>65.8; L=[A,B]+G
            for i,g in enumerate(L):
                if cir: 
                    rg=0 if i<2 else 1; n=2 if i<2 else 15; up_=ez((t-69.2)/1.9); an=2*pi*i/n+(t-66)*(.22 if rg else -.3)*(1-up_*.5)+(.4 if rg==0 else 0); r0=(2*pi*i/15+3.2*.22+pi/2)%(2*pi); an=lerp(an,(math.radians(-20)+r0/(2*pi)*math.radians(220))+((an-r0+pi/2)//(2*pi)+0)*2*pi,up_) if rg else lerp(an,pi*i,up_); R=lerp(9.3+.5*math.sin(pi*b/2),8.6,up_) if rg else lerp(4.3,1.7,up_)
                    if up_<.97: dance(g,t,(0,0,0),1 if i%2 else -1,spin=False,amp=.6*up_,sc=1.12); lay(g,V3((R*math.cos(an)*(1.25 if rg and up_>0 else 1)**up_,R*math.sin(an),.14)),(an+pi/2+pi)%(2*pi)-pi,up_)
                    else: lay(g,V3((0,0,0)),0,1); dance(g,t,(R*math.cos(an)*(1.25 if rg else 1),R*math.sin(an),.14),1 if i%2 else -1,spin=False,amp=.6,sc=1.12)
                else:
                    x=(i-1)*4.2+7.6 if t<59.9 else (i-1)*3.1-23; t0=56.9+(i-1)*.50; k=1 if i<2 else ez((t-t0)/.55)
                    if k<1: g.set('C_','up',k,(x+.9*(1-k),0,.05+.5*math.sin(pi*k)),1 if i%2==0 else -1,t=t,glow=k,sc=1.45 if t<59.9 else 1.)
                    else: dance(g,t,(x,0,.05),1 if i%2==0 else -1,ph=0,spin=False,amp=.7,sc=1.45 if t<59.9 else 1.)
        cf(t,(.72 if t<59.9 else 1) if t>57 else .001)
        camseg([(54.3,(0,-10.2,2.5),(0,0,2.),42,(.2,-9.,2.5),(0,0,2.1),43,.5,(0,0,2.2)),(56.9,(-1.5,-17,27.5),(-1.5,5.,0),30,(-1.,-16,26),(-1.,4.6,0),30,16),(59.9,(-9,-12,1.7),(-5,0,2.4),34,(17.5,-12.6,2.4),(20.5,0,2.5),34,2.2),(65.8,(0,-.02,27),(0,0,0),30,(0,-.02,29.5),(0,0,0),30,6),(69.2,(0,-.02,29.5),(0,0,0),30,(0,-19,3.),(0,0,3.),30,3)],t)
    return f
def forget():
    """their gallery wall at home: frames of every size, no picture twice, and one hook still empty"""
    desk('night'); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.25; wall=mat('wl','#0d6470',.85,bump=.12); plane('wall',(0,6,10),80,40,wall,(pi/2,0,0)); box('skirt',(0,5.9,.35),(80,.16,.8),mat('skm','#f6efe2',.5),.04); AL=D+'/look/p/fam/'; gm=mat('frg','#b98a45',.34,1); wm=mat('frw','#f8f3ea',.45,coat=.3); bm_=mat('frb','#2a1512',.35,coat=.6); rm_=mat('frr','#c4182b',.3,coat=.8); mt=mat('mount','#fffdf8',.8); PE=[]; LTS=[]
    def frame(x,z,w,h,k,fm,i): box('frm',(x,5.84,z),(w+.62,.20,h+.62),fm,.04); plane('mnt',(x,5.735,z),w+.46,h+.46,mt,(pi/2,0,0)); m=imgmat('ph%d'%i,AL+'%05d.jpg'%(k*24),.35,emit=.42); plane('ph',(x,5.72,z),w,h,m,(pi/2,0,0)); PE.append(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
    for i,(x,z,w,k,fm) in enumerate([(-2.45,7.4,2.25,4,gm),(-2.45,4.8,2.25,5,gm),(-5.7,7.4,2.25,3,gm),(-5.7,4.8,2.25,6,gm),(-8.95,7.4,2.25,9,gm),(5.15,7.4,2.25,2,gm),(5.15,4.8,2.25,8,gm),(8.4,7.4,2.25,7,gm),(8.4,4.8,2.25,1,gm)]): frame(x,z,w,w*.75,k,fm,i)
    hx,hz=1.35,5.35; box('frm',(hx,5.84,hz),(2.87,.20,2.31),gm,.04); plane('mnt',(hx,5.735,hz),2.71,2.15,mt,(pi/2,0,0)); decal('keep','keep.png',(1.35,5.80,7.92),3.4,2.04,(pi/2,.03,0),emit=.02)
    H_=shadow(power=170); F=moon(power=150); pg=plane('pg',(0,0,0),1.9,1.425,imgmat('pgm',AL+'00000.jpg',.4,emit=.42),(pi/2,0,0)); pb=plane('pgb',(0,0,0),2.04,1.565,mat('pgbm','#fffdf8',.6),(pi/2,0,0)); bm=mat('blk','#f3efe6',.8,emit=.10,alpha=0); bl=plane('blk',(0,0,0),1.9,1.425,bm,(pi/2,0,0)); nl_=area('note',(0,-1,10),(0,5.8,6.2),3,10,(1,.86,.62)); area('spot',(0,-6,11),(0,5,4),3,800,(1,.80,.58)); area('fr2',(-6,-12,7),(0,0,2),6,900,(.8,.82,1.)); area('rim',(7,4.5,8),(0,0,2),2.5,900,(1.,.6,.45)); area('wash',(1,1.5,11.5),(1,6,4),7,520,(1,.84,.62))
    gltf('side_table_01','side_table_01_1k.gltf',(-7.4,4.2,-.08),3.0,0); gltf('potted_plant_02','potted_plant_02_1k.gltf',(7.9,4.1,-.08),4.6,0); bpy.context.view_layer.update(); ht_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),V3((-7.4,4.2,2.2)),V3((0,0,-1))); zt=ht_[1].z if ht_[0] else 1.5; votives([(-8.0,3.95,zt),(-7.45,4.25,zt),(-6.95,3.9,zt)],3,1.1,1.6); print('TABLE',zt); bulbs('gstr',[(-11+22*u,5.6,9.72-.50*abs(math.sin(u*pi*3))) for u in np.linspace(0,1,60)],34,((1,.66,.3),),r=.07,strength=14)
    def f(t):
        st=ez((t-71.4)/3.2); x=lerp(-7.6,-.6,st); b=beat(t); hop=.05+.16*abs(math.sin(pi*b))*(1-st); low=ez((t-76.5)/1.)*(1-ez((t-80.4)/.9)); gone=ez((t-74.7)/1.5)*(1-ez((t-80.2)/1.)); g=lerp(1,.03,ez((t-75.3)/1.5)) if t<79.8 else ez((t-80.)/1.1); g*=1 if g>.9 or g<.08 else .65+.35*math.sin(t*38); up=ez((t-81.4)/1.5)
        H_.set('reach' if t<80.4 else 'bow','bow' if t<80.4 else 'reach',low if t<80.4 else ez((t-80.4)/.9),(x,0,hop),1,t=t,glow=g,wind=.5*(1-st)) if t<81.3 else H_.set('reach','up',up,(x,0,.05),1,t=t,glow=g); p0=V3((x+1.45,-.62,lerp(2.55,1.62,low)+hop)); p1=V3((hx,5.70,hz)); pg.location=p0.lerp(p1,up)+V3((0,0,.8*math.sin(pi*up))); k_=lerp(1,1.184,up); pg.scale=(k_,)*3; pg.rotation_euler=(pi/2-.12*low,0,.03*math.sin(t*2)*(1-up)); pb.scale=pg.scale; pb.rotation_euler=pg.rotation_euler; pb.location=pg.location+V3((0,.012,0)); bl.scale=pg.scale; bl.location=pg.location+V3((0,-.014,0)); bl.rotation_euler=pg.rotation_euler; bm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.84*gone
        F.set('stand' if t<81.3 else 'reach','reach' if t<81.3 else 'up',ez((t-78.5)/1.1) if t<81.3 else up,(lerp(10,3.3,ez((t-76.6)/2.1)),.1,.05+.14*abs(math.sin(pi*b))*(1-ez((t-78)/.7))),-1,t=t,glow=1); nl_.data.energy=lerp(60,260,ez((t-80.2)/1.2))
        for i,e_ in enumerate(PE): e_.default_value=lerp(.42,.06,ez((t-75.)/1.5)*(1-ez((t-80.1-i*.09)/.4)))+.35*max(0,math.sin(pi*min(1,max(0,(t-80.1-i*.09)/.6))))
        camseg([(72.,(-7,-12.6,3.2),(-4.2,0,3.9),32,(0,-11.4,2.8),(.4,0,3.3),34,5,(0,3,3.)),(74.4,(1.6,-6.4,2.9),(.35,0,2.55),42,(1.3,-5.7,2.8),(.45,0,2.5),44,.9,(0,-.5,2.5)),(76.6,(1.4,-10.6,2.7),(1.3,0,2.6),38,(1.3,-9.6,2.6),(1.3,0,2.6),39,2.2,(0,-.3,2.3)),(80.0,(1.4,-13.2,3.3),(1.3,3,4.0),31,(1.3,-11.6,3.4),(1.3,4,4.15),31,8,(1,3,4.))],t)
    return f
SH['bee']=norm(Shape([(1.,1.0),(.6,1.1),(.2,1.5),(.35,2.1),(.75,2.0),(.6,1.4),(.0,1.15),(-.5,1.5),(-.55,2.1),(-.1,2.0),(-.15,1.3),(.5,1.0),(.8,.6),(.4,.2),(-.4,.1),(-1.,.35),(-1.3,.65),(-.9,.95),(-.2,.9),(.3,.62),(-.2,.4)]),C)
class Bee:
    def __init__(b,i):
        g=bee_m; b.e=bpy.data.objects.new('be',None); s.collection.objects.link(b.e); P=[]; 
        for j in range(181): u=j/180; r_=.40*math.sin(pi*(.06+.90*u))**.8; P.append((-.75+1.45*u,r_*math.cos(u*2*pi*9),r_*math.sin(u*2*pi*9)))
        b.p=[tube('bb',P,.062,g[0],res=3)]
        for u in (.26,.46,.66): r_=.43*math.sin(pi*(.06+.90*u))**.8; b.p.append(tube('st',[(-.75+1.45*u,r_*math.cos(z*2*pi/24),r_*math.sin(z*2*pi/24)) for z in range(24)],.085,g[1],cyc=True,res=3))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.27,segments=20,ring_count=12,location=(.86,0,.04)); h=bpy.context.object; bpy.ops.object.shade_smooth(); h.data.materials.append(g[1]); b.p.append(h)
        for sd in (-1,1): b.p.append(tube('an',[(.95,sd*.08,.25),(1.1,sd*.14,.48),(1.28,sd*.2,.55)],.025,g[1],res=2))
        for sd in (-1,1): b.p.append(tube('eye',[(1.02,sd*.13,.12),(1.05,sd*.13,.12)],.055,g[3],res=3))
        b.w=[]
        for sd in (-1,1):
            for L_,x_ in ((1.05,.18),(.72,-.12)):
                O_=[(x_-L_*.42*math.sin(z)**2*.5+.26*L_*math.sin(z*2)*.9,sd*L_*math.sin(z)**1.,0) for z in np.linspace(0,pi,26)]; w=tube('wg',O_,.03,g[2],cyc=True,res=2); w.location=(0,sd*.05,.36); w.parent=b.e; b.w.append((w,sd))
        for o in b.p: o.parent=b.e
    def set(b,p,yaw,sc,t,ph):
        b.e.location=p; b.e.scale=(max(sc,.001),)*3; b.e.rotation_euler=(0,-.12,yaw)
        for w,sd in b.w: w.rotation_euler=(sd*(.55+.55*math.sin(t*46+ph)),0,0)
def you():
    global KICK,bee_m; bee_m=[mat('b0','#ffb81f',.3,.5,coat=.5),mat('b1','#17130f',.4,coat=.4),mat('b2','#f4f8ff',.2,.3,emit=.25),mat('b3','#ffffff',.3,emit=.6)]; bg=desk('dawn'); paper('bill','bill.png',(-6.5,3,0),17,22,.12); ph=box('phone',(7.6,1.5,.35),(8.8,18,.6),mat('phb','#111216',.2,coat=1),.35); sc_=[plane('scr%d'%i,(7.6,1.5,.68),8.2,17.2,imgmat('scr%d'%i,TX+'phone%d.png'%i,.6,emit=.8)) for i in range(8)]
    for i in range(8):
        n_=bpy.data.materials['scr%d'%i].node_tree; b_=n_.nodes['Principled BSDF']; n_.links.remove(b_.inputs['Base Color'].links[0]); b_.inputs['Base Color'].default_value=(0,0,0,1); b_.inputs['Specular IOR Level'].default_value=0; b_.inputs['Emission Strength'].default_value=1.25
    vw=paper('vow','blank.png',(0,-39.9,0),18.6,12.6); gltf('desk_lamp_arm_01','desk_lamp_arm_01.gltf',(24,30,0),70,200); lm=area('lamp',(8,8,22),(0,-20,0),5,0,(1,.72,.42)); su=[o for o in bpy.data.objects if o.name.startswith('sun')][0]; BE=[Fig('bee%d'%i,'#ffb81f','#ffffff',.6,heart=False,dress=False,hair=False) for i in range(9)]; BB=[Bee(i) for i in range(9)]; A,B=Fig('jade',*CAST[4],power=170),Fig('flo',*CAST[1],power=170); rg=random.Random(7); gd=votives([(x_,-30.2+.5*(i_%2),.05) for i_,x_ in enumerate(np.linspace(-13,13,15)) if abs(abs(x_)-7.4)>1.6]+[(sd*(11.+.4*(k_%2)),-33.5-2.6*k_,.05) for sd in (-1,1) for k_ in range(5)],8,1.5,1.9); cnd=[]; pk_=area('pkv',(-16,-44,9),(0,-38,1),5,0,(1.,.40,.55)); tl_=area('tlv',(16,-28,9),(0,-38,1),5,0,(.35,.85,.9)); ff_=area('ffv',(0,-46,17),(0,-38,0),9,0,(1,.93,.82)); r=random.Random(6); Q=[[r.random() for _ in range(5)] for _ in BE]
    ink=decal('ink','vowink.png',(0,-40.2,.05),18,10.,reveal=4.348); pen=tube('pencil',[(.42,-.31,.39),(4.6,-3.4,4.2)],.26,mat('pn','#ffb91c',.35,coat=.6,emit=.12)); tip=tube('tip',[(0,0,0),(.5,-.37,.46)],.13,mat('tp','#23262b',.5))
    def f(t):
        n=ez((t-86.3)/2.6); su.data.energy=lerp(5,.15,n); su.data.color=(1.,lerp(.75,.35,n),lerp(.55,.2,n)); su.rotation_euler=V3((lerp(.2,.8,n),-.5,lerp(-.9,-.14,n))).to_track_quat('-Z','Y').to_euler(); bg.inputs[0].default_value=(lerp(1.,.05,n),lerp(.55,.045,n),lerp(.35,.16,n),1); bg.inputs[1].default_value=lerp(.45,.5,n); lm.data.energy=(3200 if t<97.7 else 5200)*n
        pi_=0 if t<86.5 else min(7,1+int((t-86.5)/.26)); [show(o,i==pi_) for i,o in enumerate(sc_)]
        if 86.5<t<88.4: n2=[0,.1,.9,1,.15,.9,1,.6][pi_]; su.data.energy=lerp(5,.15,n2); lm.data.energy=3200*n2
        for i,(b_,q) in enumerate(zip(BE,Q)):
            t0=91.0+i*.30; k=ez((t-t0)/.45); u=t-t0-.35; X0=-12.2+i*1.45; an=u*(1.15+.25*q[1])+i*.7; gk=ez(u/1.3)
            b_.set('C_','C_',0,(X0,-1.6,.12+1.6*k),1,sc=.5*max(.001,1-k),yaw=6*k,t=t); H2=lambda v_:V3((lerp(X0,-5.5+7.2*math.sin(v_*.9+i*.7),gk),lerp(-1.6,1.5+3.2*math.sin(v_*1.3+i*1.9),gk),1.7+gk*(1.6+2.6*q[4])+.35*math.sin(t*3+i)))
            p=H2(u); d_=H2(u+.05)-p; b=BB[i]; b.set(p,math.atan2(d_.y,d_.x),.95*spring(max(0,(t-t0-.3)*1.3)) if t>t0+.3 else 0,t,i*1.7)
        v=(t-97.85)/2.55; wx=0; n3=ez((t-97.3)/1.); pk_.data.energy=1500*n3; tl_.data.energy=2200*n3; ff_.data.energy=2600*n3; bloom(gd,t,97.75,.017)
        reveal(ink,min(1,max(0,v))*3/4.348 if t<100.45 else (3+min(1,(t-100.45)/.8)*1.35)/4.348)
        i=min(2,max(0,int(v*3))); p=min(1,max(0,v*3-i)); wx=min(-9+p*18,-8+[15.,6.5,10.5][i]); wy=[2.3,0,-2.3][i]; gl_=ez((p-[.86,.70,2.][i])/[.14,.30,1.][i]); wx=lerp(wx,-9,gl_); wy-=2.3*gl_; up_=ez((t-100.35)/.55); pen.location=tip.location=(wx+13*up_,-39.0+wy+.25*math.sin(t*23)*(1-gl_)*(1-up_)-4*up_,.15+.9*math.sin(pi*gl_)+6*up_); show(pen,97.6<t<100.95); show(tip,97.6<t<100.95)
        for q_,x,sd in ((A,-8.,1),(B,8.,-1)): q_.set('hold','bow',ez((t-97.8)/2),(x*.92,-33.4,.05),sd,yaw=0,sc=1.3,t=t,glow=1.8)
        camseg([(85.,(6.9,-3.5,25),(6.9,4.5,0),38,(6.4,-3.2,23),(6.4,4.9,0),39,22),(89.7,(-6.5,-14,13),(-6.5,2.5,.8),36,(-4.5,-13,9),(-5.5,2,2.5),34,9),(94.,(-12,-13,4.),(-4,2,3.6),34,(-3,-14,5.),(-3,2,3.8),34,2),(97.7,(0,-59,14.),(0,-38.2,1.1),36,(0,-57.4,13.),(0,-38.2,1.2),37,14)],t)
    return f
def boat():
    global KICK; KICK=.3; o=lake2(1,lambda x,y:not(-26<x<-10 and -14<y<2.4) or (-13<x<-8 and -9<y<-3),90,(-40,14,-13,40)); um=parasol(2.5); SW=[Fig('sw%d'%i,'#ffffff','#ffffff',.6,.18,power=60) for i in range(2)]; sl_=area('bl',(-24,-12,8),(-17,0,2),4,900,(1.,.66,.62)); bq=bouquet(17); pl_=bpy.data.objects.new('prow',o['lan'][0][0].data); pl_.scale=(.5,)*3; s.collection.objects.link(pl_); pl_.parent=bq; pq=bpy.data.objects.new('prl',bpy.data.lights.new('prl','POINT')); pq.data.color=(1,.42,.14); pq.data.energy=90; pq.data.shadow_soft_size=.3; s.collection.objects.link(pq); pq.parent=bq; pq.location=(.3,-.8,.1); sn=party(620,(-46,8,-9,34,17),3,.55,['#ffffff','#ffe3ee'],0,emit=.45); FW=fireworks([(123.4,8,80,32,10,'#ffc62e'),(125.2,-6,85,36,11,'#ff4f9a'),(127.2,14,80,30,10,'#37e0cf'),(129.0,-2,85,34,11,'#ffc62e')]); A,B=moon(power=110),shadow(power=110); K=kid(power=60); wm=mat('hull','#f7f1ea',.25,.3,emit=.05); BP=[]
    for i in range(25):
        u=(i/24-.5)*2; w=1.35*(1-abs(u)**2.4); z0=.9*abs(u)**2.2; BP.append(tube('rib',[(u*4.2,w*math.sin(q),z0+.62*(1-math.cos(q))*(.75)+.05) for q in np.linspace(-1.45,1.45,19)],.035,wm,res=2))
    for sd in np.linspace(-1.45,1.45,11): BP.append(tube('pl',[(u*4.2,1.35*(1-abs(u)**2.4)*math.sin(sd),.9*abs(u)**2.2+.62*(1-math.cos(sd))*.75+.05) for u in np.linspace(-1,1,41)],.05 if abs(sd)>1.4 else .03,wm,res=2))
    e=bpy.data.objects.new('bt',None); s.collection.objects.link(e); [setattr(x,'parent',e) for x in BP]
    bw=B.a.body.o.data.materials[0].node_tree.nodes['Principled BSDF']; bw.inputs['Base Color'].default_value=(.035,.036,.045,1)
    def f(t):
        u=t-122.5; sn(t); z=.10*math.sin(t*1.1); x=lerp(-22.5,-16,u/8.4); [setattr(z_,'location',(x_+1.2*math.sin(t*.5+p_*9),y_,((t-102)*.62*v_+p_*30)%34)) for z_,x_,y_,p_,v_ in o['sky']]; e.location=(x,0,-.12+z); e.rotation_euler=(.03*math.sin(t*.9),.03*math.sin(t*1.3),0); o['water'].inputs['W'].default_value=t*.25
        for q,dx,sd in ((A,-.95,1),(B,.95,-1)): q.set('hold','lean',ez(u/3),(x+dx,0,.1+z),sd,t=t,wind=.25,hair=1.35)
        K.set('stand','sway',.5+.5*math.sin(t*1.2),(x,-.35,.22+z),1,sc=.42,t=t,glow=1)
        um.location=(x+.05,.42,4.55+z); um.rotation_euler=(-.10+.03*math.sin(t*1.3),.07+.03*math.sin(t*.9),t*.12); FW(t); bq.location=(x-3.1,-.25,1.42+z); bq.scale=(.9,)*3; bq.rotation_euler=(.05*math.sin(t*1.4),.06*math.sin(t*1.1),0)
        for i_,q_ in enumerate(SW): q_.set('swan','swan',0,(x+6.6+i_*2.2,1.4+1.9*i_,.0+.05*math.sin(t*1.4+i_)),1,t=t,sc=.72,gown=0,hair=0,glow=.8)
        camseg([(122.5,(-23.5,-16,1.5),(-19.6,3,3.8),30,(-17.6,-11.4,1.9),(-15.2,0,3.0),33,2.4,(-17,0,2.))],t)
    return f
SX=[-36,-18,0,18,36]; ST=[131.8,133.8,135.8,137.8,140.8]; EU=[149.9,151.8,153.8,155.9,157.]
def sym():
    global KICK; bg=desk('day'); dusk(); win=[o for o in bpy.data.objects if o.name.startswith(('win','fl'))]; nl=[]; 
    for i,x in enumerate(SX):
        paper('sym%d'%i,'sym%d.png'%i,(x,0,0),15,11.25); a_=area('n%d'%i,(x-7,9,9),(x,0,1),4,0,(.45,.6,1.)); nl.append(a_); a_=area('m%d'%i,(x+4,-9,6),(x,0,1.5),4,0,(1,.72,.5)); nl.append(a_)
    stp=[decal('sd%d'%i,'st_deviation.png',(x-4.1,3.9,.07),6.0,1.69,(0,0,[.1,-.12,.08,-.07,.13][i])) for i,x in enumerate(SX)]
    a0,a1=Fig('a0',*CAST[1],power=110),Fig('a1',*CAST[4],power=110); pp=Fig('paper','#e6a3a0','#ffd9d2',.5,power=110); M_,S_2=moon(power=110),shadow(power=110); mo=Fig('mo','#f3ece4','#fff6ea',.55,.2,power=110); mo2=Fig('mo2','#15161a','#8f96a8',.6,power=110); K=kid(power=70); G=crowd(9,25); note=plane('note',(SX[1]+2.2,-.6,.06),4.2,5.6,imgmat('nt',D+'/tex/poem.png',.75,emit=.3),(0,0,-.1)); pgs=[plane('pg',(SX[0]+dx,-1.6+dy,.05+.01*k),1.6,2.1,mat('pgx%d'%k,'#fffdf5',.8),(0,0,rz)) for k,(dx,dy,rz) in enumerate([(-3,.7,.3),(2.8,.5,-.5),(-.1,1.0,.9)])]; rg=random.Random(5); GD=[votives([(x+5.6*math.cos(a_),.4+3.9*math.sin(a_),.06) for a_ in np.linspace(.2,pi-.2,9)],20+i) for i,x in enumerate(SX)]; mt=decal('more','more.png',(SX[4],3.2,6.0),11.4,3.11,(pi/2,0,0),emit=2.2,reveal=3.33)
    SV_=[(m_.node_tree.nodes['Principled BSDF'].inputs['Base Color'],tuple(m_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)) for q_ in (M_,mo) for m_ in (q_.a.body.o.data.materials[0],q_.a.dress.o.data.materials[0],q_.a.hair.o.data.materials[0])]
    def put(q,i,dx,dy,A_,B_,m,sd,up,t,g,rz=0,**k): q.set(A_,B_,m,(0,0,0),sd,t=t,glow=g,**k); lay(q,V3((SX[i]+dx,lerp(dy-1.4,dy,up),.08)),rz,up)
    hl_=[area('hh%d'%i,(x,-1.,4.5),(x,0,0),2.5,0,(1.,.36,.40)) for i,x in enumerate(SX)]
    def f(t):
        for i,l_ in enumerate(hl_): l_.data.energy=(40,60,45,45,120)[i]*ez((t-ST[i]-.2)/1.2)*(t<147.4)
        for i,g_ in enumerate(GD): bloom(g_,t,EU[i]-.9,.022)
        for b_,c_ in SV_: k_=lerp(.36,1,ez((t-145.5)/2.)); b_.default_value=(c_[0]*k_,c_[1]*k_,c_[2]*lerp(.42,1,ez((t-145.5)/2.)),1)
        eu=t>=145.8; n=ez((t-145.0)/2.2); bg.inputs[1].default_value=lerp(.42,.04,n); bg.inputs[0].default_value=(lerp(.75,.2,n),lerp(.82,.3,n),lerp(.9,.8,n),1)
        for o in win: o.data.energy=(9000 if o.name.startswith('win') else 1500)*(1-n)**2*1.; 
        for k,o in enumerate(nl): o.data.energy=(620 if k%2==0 else 420)*n
        for i,o in enumerate(stp): z=max(0,1-(t-ST[i]-.45)/.14); show(o,ST[i]+.45<t<147.4); o.location.z=.07+z*6; o.scale=(1+z,)*3
        U=[1 if (t>=147.6 and i>0) else ez((t-147.6)/2.) if i==0 else 0 for i in range(5)]; g=n*.95+.05*0; v=lambda i:ez((t-EU[i])/1.7)
        put(a0,0,-1.,0,'hold','lean',v(0),1,U[0],t,n,.12); put(a1,0,1.,0,'dip' if eu else 'hold','lean',v(0) if eu else 0,-1,U[0],t,n,-.2)
        put(pp,1,-2.4,0,'bow','bow',0,1,U[1],t,n,.1); note.rotation_euler=(1.32*U[1],0,-.1); note.location=(SX[1]+2.,lerp(-.6,1.3,U[1]),.06+2.75*U[1])
        put(M_,2,-1.05,0,'reach','lean',v(2) if eu else .6,1,U[2],t,n,.05); put(S_2,2,1.05,0,'stand','lean',v(2) if eu else .6,-1,U[2],t,n*(v(2) if eu else 1),-.05)
        put(mo,3,-2.,0,'bow','lean',v(3) if eu else 0,1,U[3],t,n*lerp(1,.45,v(3)) if eu else n,.05,gown=lerp(1,.45,v(3)) if eu else 1); put(mo2,3,2.,0,'bow','lean',v(3) if eu else 0,-1,U[3],t,n*lerp(1,.45,v(3)) if eu else n,-.05,gown=lerp(1,.45,v(3)) if eu else 1); put(K,3,0,-.3,'stand','up',v(3) if eu else 0,-1,U[3],t,n*lerp(.15,1,v(3)) if eu else n,0,sc=.55)
        for k,q in enumerate(G): an=pi*(k+.5)/9; R=3.3; sd=1 if k>4 else -1; put(q,4,R*math.cos(an)*lerp(1.2,1.5,U[4]),lerp(-.8,.2,U[4])+R*math.sin(an)*.55,'hold','bow',v(4) if eu else .3,-sd,U[4],t,n*lerp(1,.75+.25*math.sin(t*5+k),v(4)),sc=lerp(.64,1,U[4]))
        if t<144: 
            i=max(0,sum(x-.32<=t for x in ST)-1); x0=SX[max(0,i-1)]; x=lerp(x0,SX[i],ez((t-ST[i]+.32)/.34)) if i else SX[0]; z=ez((t-142.1)/1.8); x=lerp(x,0,z); look(c0,(x,.0,lerp(25-.35*(t-ST[i]),84,z)),(x,.01,0),lerp(46,32,z),fs=22)
        elif t<147.4: k=ez((t-144)/3.4); look(c0,V3((0,0,84)).lerp(V3((SX[0],-13,5)),k),V3((0,.01,0)).lerp(V3((SX[0],0,1.8)),k),lerp(32,40,k),fs=lerp(8,1,k))
        else: 
            i=max(0,sum(x-.12<=t for x in EU)-1) if t>EU[1]-.12 else 0; x=SX[i]; u=(t-EU[i])/2.2; reveal(mt,min(1,max(0,(t-157.)/1.9))); show(mt,t>156.8)
            if i==4: look(c0,(x,lerp(-13.8,-12.6,u/1.4),2.6),(x,0,3.4),34,fs=1.2,focus=(x,1,2.4))
            elif i==1: look(c0,(x+lerp(-.8,.2,u),lerp(-10.8,-9.8,u),3.),(x+.5,0,2.75),34,fs=1.2,focus=(x,.4,2.6))
            elif i==3: look(c0,(x+lerp(-1,.6,u),lerp(-9.8,-9.,u),2.3),(x,0,1.95),42,fs=.5,focus=(x,-.2,1.9))
            else: sd=-1 if i%2 else 1; look(c0,(x+sd*lerp(2.4,1.2,u),lerp(-8.6,-7.4,u),2.5),(x,0,2.),44,fs=.8,focus=(x,-.1,2.3))
    return f
# the seventeen, by the names they chose, and the girl they called their daughter
ROLL=[('Winter Moon','月','moon'),('Shadow','影','shadow'),('Little Flower','花',1),('Little Jade','玉',4),('Voice','聲',6),('Paper Moon','紙',3),('Answer','答',0),('Honey','蜜',9),('Pear','梨',8),('Feather','羽',13),('Song','歌',5),('Branch','枝',2),('Clothes','衣',14),('Joy','樂',10),('Sweet','盈',12),('Wait','等',11),('Return','返',7),('Our Girl','女兒','kid')]
def cast():
    global KICK; KICK=0; o=lake(0); stars(strength=2.6); LO=lotus(150,(-48,52,-9,40),6,lambda x,y:y>1.6 or (y<-1.2 and y>-6.5)); [setattr(z,'hide_render',False) for z in LO]; bw=o['bg']; ti=wiretitle(CS0+20.4,999); FW=fireworks([(CS0+a_,x_,82,z_,R_,c_) for a_,x_,z_,R_,c_ in [(21.6,-37,31,10,'#ff4f9a'),(22.7,38,33,11,'#ffc62e'),(24.0,-34,38,10,'#37e0cf'),(25.2,35,27,10,'#ff5a3c'),(26.5,-38,30,11,'#ffc62e'),(27.8,37,35,11,'#ff4f9a'),(29.1,-33,28,10,'#a06bff')]]); cf=party(420,(-20,20,-6,26,16),4,1.05,emit=.8); BQ=bouquet(21); DX=4.7; X=[-40+i*DX+(.0 if i else .25) for i in range(18)]; F=[]; N=[]; SF=ROOT+'assets/fonts/'; fe=bpy.data.fonts.load(SF+'EBGaramond-MediumItalic.ttf')
    def word(tx,font,size,loc,col,e):
        m=mat('w_'+tx[:6],col,1,emit=e,alpha=0); c=bpy.data.curves.new('tx','FONT'); c.body=tx; c.font=font; c.size=size; c.align_x='CENTER'; c.space_line=1.15; c.materials.append(m); ob=bpy.data.objects.new('tx',c); ob.location=loc; ob.rotation_euler=(pi/2,0,0); s.collection.objects.link(ob); ob.visible_shadow=False; ob.visible_diffuse=False; b=m.node_tree.nodes['Principled BSDF'].inputs; return (ob,b['Alpha'])
    for ob in list(bpy.data.objects):   # clear sky behind the names: the pavilion far off, no strings, a smaller, higher moon
        n=ob.name.split('.')[0]
        if n in ('roof','ring','post','rail','Cylinder'): ob.location.y+=72
        elif n=='str': ob.hide_render=True
        elif n in ('lantern','tas'):
            z=ob.location if n=='lantern' else V3(ob.data.splines[0].points[0].co[:3])
            if z.z>1.2:
                if (V3((z.x,z.y,0))-V3((0,24,0))).length<11.2: ob.location.y+=72
                else: ob.hide_render=True
        elif ob.type=='MESH' and ob.data.materials and ob.data.materials[0] and ob.data.materials[0].name=='moon': ob.location.z=83; ob.scale=(.66,)*3
    for l,_,_ in o['LL']: l.energy=0
    o['LL0']=o['LL']; o['LL']=[]
    def zhw(z,loc):
        ob=decal('zh','zh_%s.png'%'_'.join(hex(ord(c))[2:] for c in z),loc,2.23,1.2,(pi/2,0,0),emit=2.2); nt=bpy.data.materials[ob['mat']].node_tree; b=nt.nodes['Principled BSDF']; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; src=b.inputs['Alpha'].links[0].from_socket; nt.links.new(src,mu.inputs[0]); nt.links.new(mu.outputs[0],b.inputs['Alpha']); ob.visible_shadow=False; ob.visible_diffuse=False; return (ob,mu.inputs[1])
    for i,(en,zh,k) in enumerate(ROLL):
        F.append(moon(power=150) if k=='moon' else shadow(power=150) if k=='shadow' else kid(power=110) if k=='kid' else Fig('c%d'%i,*CAST[k],power=120)); h=0 if k!='kid' else -1.55
        N.append((word(en,fe,.86,(X[i],0,4.55+h),(1,.90,.74),2.2),zhw(zh,(X[i],0,5.78+h))))
    x9=X[-1]+6.6; CT=word('Cast',fe,.62,(X[0]+2.3,0,6.85),(1,.82,.6),1.6);
    key_c=area('kc',(0,-12,8),(0,0,2),5,1500,(1.,.80,.62)); rim_c=area('rc',(0,7,6),(0,0,2),4,900,(.55,.68,1.))
    gx=X[-1]+6; CP=[word('Made with Claude Opus 5.6',fe,.325,(0,-2.13,-6),(1,.95,.84),2.6),word('Photos on the phone made with OpenAI',fe,.25,(0,-2.43,-6),(1,.92,.82),2.2),word('The names and the poems are their own.',fe,.265,(0,-2.73,-6),(1,.84,.54),2.4)]; 
    # the credit lines ride with the camera on a calm, dark stretch of water: no reflections or skirts behind them
    CC=decal('calm','calm.png',(0,-2.46,-6.06),9.8,1.62,(0,0,0),emit=1.); nt=bpy.data.materials[CC['mat']].node_tree; b_=nt.nodes['Principled BSDF']; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; src=b_.inputs['Alpha'].links[0].from_socket; nt.links.new(src,mu.inputs[0]); nt.links.new(mu.outputs[0],b_.inputs['Alpha']); b_.inputs['Specular IOR Level'].default_value=0
    for q_ in [c_[0] for c_ in CP]+[CC]: q_.parent=c0; q_.rotation_euler=(0,0,0); q_.visible_glossy=False; q_.visible_diffuse=False; q_.visible_shadow=False
    LF=[z for z in LO if abs(z.location.x)<9 and z.location.y<-2.5]
    fl=garden([(X[i]+dx,rg_,.0) for i in range(18) for dx,rg_ in ((-1.75,.6),(-1.2,1.0),(1.5,.8),(2.1,1.1))],4,.30,.55); PAV=[(z,z.location.copy()) for z in bpy.data.objects if z.name.split('.')[0] in ('roof','ring','post','rail','Cylinder','lantern','tas') and z.location.y>60]; strs=[z for z in bpy.data.objects if z.name.split('.')[0] in ('str','lantern','tas') and z.hide_render]; hid=[q for q,p in o['lan'] if q.hide_render and p[2]<1]
    rimlink(F[1],'rmc',(X[1]+3.5,4,5.5),(X[1],0,2.),1300); rimlink(F[1],'rmc2',(4,3,8),(1.5,-1,2.),1500)
    TI=[CS0+.5,CS0+1.1]+[CS0+3.2+i*.92 for i in range(16)]
    def f(t):
        u=t-CS0; o['water'].inputs['W'].default_value=t*.18; w_=ez(u/2.5)
        for i,m_ in enumerate(o['LM']): m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.0*ez((u-.15*i)/1.2)+.01; [setattr(l,'energy',e_*ez((u-.15*i)/1.2)) for l,e_,g_ in o['LL'] if g_==i]
        fin=u>=20.4; cx=lerp(X[0]+2.3,X[-1]-1.6,min(1,max(0,(u-2.4)/16.6))); e_=min(1,max(0,(u-2.0)/1.4)); cx=lerp(X[0]+2.3,cx,ez(e_))
        if not fin: [show(z,True) for z in fl]
        for i,g in enumerate(F if not fin else []):
            v=t-TI[i]; k=ez(v/1.15); b=ez((v-1.15)/.6)*(1-ez((v-2.3)/.8)); sd=-1 if i in (1,17) else 1; sc=.62 if i==17 else 1.; br=.06*math.sin(t*1.6+i)
            if v<1.15: g.set('C_','reach' if i<2 else 'stand',k,(X[i],0,.03),sd,t=t,glow=ez((v-.25)/.8),sc=sc)
            else: g.set('reach' if i<2 else 'stand','lean' if i<2 else 'bow',(b*.85+br*.5+.03) if i>1 else ez((v-1.15)/1.)*.9+br,(X[i],0,.03),sd,t=t,glow=1.,sc=sc)
            for r_,(ob,al) in enumerate(N[i]): al.default_value=ez((v-.55-.15*r_)/.6)
        key_c.location.x=cx-3; rim_c.location.x=cx+3
        CT[1].default_value=ez((u-.2)/.6)*(1-ez((u-3.)/.6))
        ti(t); FW(t); cf(t,1 if fin else .001);
        for c,t_ in zip(CP,(22.8,24.3,25.8)): c[1].default_value=ez((u-t_)/.9); show(c[0],u>t_)
        mu.inputs[1].default_value=ez((u-22.0)/1.2); show(CC,u>22.0)
        if fin:   # the whole family under the title
            [show(z,False) for z in fl+LF]; [show(q,False) for n_ in N for q,_ in n_]; [show(z,True) for z in strs]; [setattr(z,'location',l_-V3((0,72,0))) for z,l_ in PAV]; [setattr(z,'location',(112,235,66)) for z in bpy.data.objects if z.type=='MESH' and z.data.materials and z.data.materials[0] and z.data.materials[0].name=='moon']
            for l,e_,g_ in o['LL0']: l.energy=e_*.8
            for i,g in enumerate(F[2:17]): an=math.radians(-14+208*i/14); x,y=8.6*math.cos(an),4.6+4.8*math.sin(an); (dance if u<29.6 else (lambda g,t,l_,fl_,**k_:g.set('sway','bow',ez((u-29.6)/.8)*.9,l_,fl_,t=t,yaw=k_['yaw'],glow=1)))(g,t,(x,y,.02),1 if x<0 else -1,ph=(i%2)*1.,yaw=math.atan2(y+13,x)-pi/2,amp=.6,glow=1)
            for q_,x,sd in ((F[0],-1.55,1),(F[1],1.55,-1)): q_.set('hold','lean' if u<29.6 else 'bow',.6+.3*math.sin(t*1.1) if u<29.6 else ez((u-29.6)/.8),(x,-1.,.03),sd,t=t,glow=1.2,sc=1.2,wind=.15)
            BQ.location=(V3(F[0].hand)+V3((.05,-.2,-.02))); BQ.scale=(.5,)*3; [show(z,True) for z in BQ.children]
            F[17].set('stand','up' if beat(t)%4<2 else 'sway',ez(beat(t)%2),(0,-1.9,.03+.10*abs(math.sin(pi*beat(t)/2))),1,t=t,glow=1,sc=.58); key_c.location=(-3,-15,9); v_=ez((u-20.4)/9.5); look(c0,(lerp(-7,0,v_),lerp(-29.5,-27.,v_),lerp(2.4,3.2,v_)),(0,13,lerp(9.75,10.4,v_)),lerp(19.9,20.6,v_),fs=9); return
        BQ.location=(V3(F[0].hand)+V3((.05,-.2,-.02))); BQ.scale=(.5,)*3; [show(z,t>TI[0]+1.) for z in BQ.children]
        look(c0,(cx-.6,-13.6,2.5),(cx,0,3.4),33,fs=1.4,focus=(cx,0,2.5))
    return f
CS0=217.78
def poemset(kind,grad=False):
    bg=desk(kind,grad=grad); pg=paper('poem','poem.png',(0,2.4,.0),18,24,math.radians(3)); cm=mat('ch','#b9bfca',.18,1); return bg,Chain(8,cm),Chain(7,cm)
def qb(p0,p1,p2,t): return V3(p0)*(1-t)**2+V3(p1)*2*(1-t)*t+V3(p2)*t*t,(V3(p1)-V3(p0))*2*(1-t)+(V3(p2)-V3(p1))*2*t
def dark():
    global KICK; KICK=0; bg,c1,c2=poemset('night'); dusk(.34,1300); A,B=moon(power=170),shadow(power=170); rd_=area('read',(6,-12,22),(0,2,0),6,0,(1.,.90,.78)); pl=area('pair',(-3,-5,9),(0,1.6,0),.7,10,(.75,.85,1.))
    for c,sd,n in ((c1,1,8),(c2,-1,7)): c.set(lambda i:(lambda q:(q[0]+V3((0,0,.10+.05*(i%2))),q[1],math.radians(9 if i%2 else -9)))(qb((sd*2.5,-.3,0),(sd*(4.4 if sd<0 else 9),-4 if sd<0 else -1.,0),(-3.4 if sd<0 else 21,-18 if sd<0 else -4,0),(i+.5)/n)))
    def f(t):
        un=1-ez((t-180.3)/2.); fa=min(1,max(0,(t-185.2)/.85))**2; pl.data.energy=900*ez((t-185.)/1.4); rd_.data.energy=2600*ez((t-184.9)/1.5); cl=.9*ez((t-181.7)/2.7); g=1-ez((t-183.75)/.5); fl=g*(1 if cl<.3 else .72+.28*math.sin(t*17)*math.sin(t*7.3))
        for q,x,sd in ((A,-.98,1),(B,.98,-1)):
            q.set('hold','lean',ez((t-178.5)/1.6),(x,0,.03),sd,t=t,close=cl*1.11,glow=fl,yaw=.5*cl*(1-fa),gown=un,hair=un,wave=0.); M=Matrix.Translation((0,0,.12*fa*(1 if sd>0 else .3)))@Matrix.Rotation(-pi/2*fa,4,'X')@Matrix.Translation((x,0,0))@Matrix.Rotation(sd*.24*ez(cl*1.1),4,'Y')@Matrix.Translation((-x,0,0))
            for o in (q.a.body.o,q.a.dress.o,q.a.hair.o): o.matrix_world=M
            q.h.location=M@V3(q.chest); q.l.location=M@V3(q.chest)+V3((0,-.14,0))
        k=key([(178.5,V3((-1.4,-11.8,2.7)),V3((0,0,1.8)),50.),(182.8,V3((-.8,-10.8,2.6)),V3((0,0,2.05)),50.),(184.6,V3((-.3,-9.4,2.5)),V3((0,0,1.95)),50.),(185.2,V3((-.3,-9.3,2.6)),V3((0,0,1.9)),50.),(186.9,V3((0,1.9,48)),V3((0,2.1,0)),42.),(189,V3((0,1.9,46)),V3((0,2.1,0)),42.)],t); look(c0,*k,fs=lerp(.5,30,ez((t-185.3)/1.)),focus=(0,0,2.3) if t<185.6 else None)
    return f
def lake_petals(n,seed=3):   # loose petals drifting through the morning air
    r=random.Random(seed); me=bpy.data.meshes.new('ptl'); me.from_pydata([(0,-.5,0),(.34,-.1,.08),(.26,.36,.02),(0,.5,.1),(-.26,.36,.02),(-.34,-.1,.08),(0,0,-.07)],[],[(6,k,(k+1)%6) for k in range(6)]); D=[]; ms=[mat('ptl%d'%k,c,.7,emit=.12) for k,c in enumerate(('#ff7fa6','#ffd0dc','#ffb648','#ff5d78'))]
    for k in range(n):
        o=bpy.data.objects.new('fly',me); s.collection.objects.link(o)
        if not me.materials: me.materials.append(ms[0])
        o.material_slots[0].link='OBJECT'; o.material_slots[0].material=ms[k%4]; o.scale=(r.uniform(.28,.55),)*3; D.append((o,r.uniform(-22,82),r.uniform(3,34),r.random(),r.uniform(1.1,2.2),[r.uniform(0,6.3) for _ in range(3)]))
    def g(t):
        for o,x,y,p,v,q in D: h=(p*13-(t-188)*v*.55)%13; o.location=(x+1.6*math.sin(t*.7+q[0])+(t-195)*.5,y,h+.2); o.rotation_euler=(q[0]+t*1.1,q[1]+t*.8,q[2]+t*.5)
    return g
def let():
    global KICK; KICK=0; bg,c1,c2=poemset('dawn',True); c2.o.hide_render=True; ch=Chain(18,mat('chn','#a9adb5',.2,1)); pr=[Chain(1,mat('pw','#f0dfc8',.16,.95)),Chain(1,mat('pb','#0c0d10',.2,.5,coat=.8))]; hg=bpy.data.lights.new('hg','POINT'); hg.color=(1,.5,.18); hg.shadow_soft_size=.25; ho=bpy.data.objects.new('hg',hg); s.collection.objects.link(ho); fo=paper('f2','form2.png',(60,0,0),20,26); lt=decal('lt','letthem.png',(59.5,-9.9,.032),8.4,2.3,emit=0,reveal=1); c1.o.hide_render=True; ym=mat('pn','#e0a020',.35,coat=.6); pd_=V3((10,-2.5,13)).normalized(); pen=tube('pencil',[pd_*1.3,pd_*17],.36,ym,res=3); pq_=pd_.to_track_quat('Z','Y').to_euler(); tip=lathe('tip',[(.001,0),(.36,1.32)],mat('tpw','#f0c890',.7),40); led=lathe('led',[(.0005,-.02),(.125,.42),(0,.43)],mat('tpl','#15249c',.4),32); tip.rotation_euler=led.rotation_euler=pq_; L=2.55
    # sunrise: warm white light so the paper stays white, a coloured sky, the sun itself, flowers and drifting petals
    for q_ in bpy.data.objects:
        if q_.name.startswith('sun') and q_.type=='LIGHT': q_.data.color=(1.,.87,.60); q_.data.energy=6.6
        elif q_.name.startswith('fl') and q_.type=='LIGHT': q_.data.color=(1.,.86,.64); q_.data.energy=1500
    nt_=s.world.node_tree; bg.inputs[1].default_value=1.05
    for n_ in nt_.nodes:
        if n_.type=='VALTORGB':
            e_=n_.color_ramp.elements
            for x_,c_ in zip(e_,((1.,.50,.13,1),(1.,.22,.30,1),(.13,.14,.40,1))): x_.color=c_
            e_[1].position=.10; e_[2].position=.42; y_=e_.new(.22); y_.color=(.50,.16,.52,1)
    dw_=plane('dawnp',(0,175,33),450,80,imgmat('dawnm',TX+'dawn.png',1,emit=1.15),(pi/2,0,0)); dw_.visible_diffuse=False; dw_.visible_shadow=False; bpy.data.materials['dawnm'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; bpy.data.materials['dawnm'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); [bpy.data.materials['dawnm'].node_tree.links.remove(l_) for l_ in list(bpy.data.materials['dawnm'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].links)]; area('farw',(20,80,30),(10,60,0),50,14000,(1.,.55,.28)); [setattr(z,'hide_render',True) for z in bpy.data.objects if z.name.split('.')[0]=='bk']
    rg=random.Random(12); garden([(rg.uniform(-15,15),14.6+rg.uniform(0,3.4),0) for _ in range(26)]+[(sd*(11.6+rg.uniform(0,3.)),rg.uniform(-9,13),0) for sd in (-1,1) for _ in range(13)]+[(49+rg.uniform(-2.,.4),rg.uniform(-14,1),0) for _ in range(9)],15,.8,1.5)
    sky_=lambda t:None
    # a hand's shadow: a cut-out between the sun and the desk
    hp=[(-3,-14),(-2.6,-3),(-4.6,.5),(-5.4,3.4),(-4.6,3.9),(-3.2,1.6),(-2.4,2.2),(-2.7,7),(-1.7,7.3),(-1.1,3),(-.7,3),(-.6,8.2),(.45,8.2),(.5,3),(.95,2.9),(1.6,7.2),(2.6,6.9),(2.1,2.3),(2.6,1.9),(3.9,5),(4.7,4.6),(3.4,.2),(2.6,-3),(2.8,-14)]; hd=add('hand',[(x*1.15,y*1.15,0) for x,y in hp],[tuple(range(len(hp)))],mat('hd','#000000',1),False); hd.visible_camera=False; hd.visible_glossy=False
    def f(t):
        up=ez((t-190.2)/2.6)*(1-ez((t-194.0)/1.3)) if t<198 else 0; hx=5.2*up
        th=.95*min(1,hx/1.6); S=hx/max(math.sin(th),.05)
        def nd(k):
            q=k*L; sd=1 if q>0 else -1; q=abs(q); y=1.2+.7*math.sin(k*.6)*(1-.7*up)
            return V3((sd*q*math.cos(th),y,.16+hx-q*math.sin(th))) if q<S else V3((sd*(S*math.cos(th)+q-S),y,.16))
        def fn(i):
            p,r_=nd(i-9),nd(i-8); return (p+r_)/2,r_-p,math.radians(12 if i%2 else -12)+up*(1.2 if i%2 else -.95 if i==8 else 0)
        for j,c in enumerate(pr): c.set(lambda i,j=j:fn(8+j))
        fn0=fn; fn=lambda i:(V3((0,0,-40+i)),V3((1,0,0)),0) if i in (8,9) else fn0(i)
        sky_(t); hg.energy=(110*ez((t-200.)/1.2)*(.75+.25*math.sin(t*4))); ho.location=(0,.9,.75)
        ch.set(fn); near=ez((t-188.8)/1.4)*(1-ez((t-200.3)/1.)); hd.location=V3((lerp(-34,-9.6,near),lerp(16,9.,near),11.5)); hd.rotation_euler=(0,0,-2.3)
        if t<195.3 or t>=198.4: px=V3((.15,1.0+lerp(-8,0,near),hx+.25+lerp(5,.35,near)));  px=px if t<195.3 else V3((lerp(.2,.6,ez((t-199)/1.2))+16*(1-near),.6+2*(1-near),.6+9*(1-near)))
        else: r_=min(1,max(0,(t-195.9)/1.3)); px=V3((55.6+r_*7.2,-9.9+.45*math.sin(t*21)*min(1,r_*9)*min(1,(1-r_)*9),.75))
        pen.location=tip.location=led.location=px+V3((-.38,.1,-.5)); reveal(lt,min(1,max(0,(t-195.9)/1.3)))
        camseg([(188.6,(-3,-16,7.),(0,1,1.4),34,(1,-16.5,4.6),(0,1,3.2),33,3),(195.3,(57.2,-19,13.5),(57.2,-8.,0),37,(57.4,-18.2,12.6),(57.4,-8.3,0),38,3),(198.4,(4,-13,9.),(0,1.2,.4),36,(.6,-8.6,5.4),(0,1.2,.5),40,1.2,(0,1.2,.4))],t)
    return f
def end():
    global KICK; O=chipcity(); pg=paper('poem','poem.png',(0,1.5,.08),6.6,8.8,math.radians(3)); ch=Chain(17,mat('chn','#8d939d',.22,1)); pr=[Chain(1,mat('pw','#fff4e6',.22,.4,coat=.6,emit=.15)),Chain(1,mat('pb','#0c0d10',.2,.5,coat=.8))]; K=kid(power=260); go=decal('gold','gold.png',(0,3,8.25),12.6,5.42,(pi/2,0,0),emit=2.4,reveal=4.3); rg=random.Random(6); P_=[(rg.choice([-1,1])*rg.uniform(4.3,13),rg.uniform(-5,34),.06) for _ in range(230)]+[(rg.uniform(-4,4),rg.uniform(6,30),.06) for _ in range(60)]+[(4.6*math.cos(a_),1.7+4.3*math.sin(a_),.06) for a_ in np.linspace(0,2*pi,34)]; P_.sort(key=lambda p_:math.hypot(p_[0],p_[1])); gd=garden(P_,7,.45,1.05); FW=fireworks([(208.6,-40,80,30,10,'#ff4f9a'),(209.7,50,82,32,11,'#ffc62e'),(214.6,-52,80,26,10,'#37e0cf'),(215.8,53,80,27,10,'#ff4f9a')]); tr=O['g'].node_tree; bs=tr.nodes['Principled BSDF']; N_=tr.nodes.new; ge=N_('ShaderNodeNewGeometry'); ln_=N_('ShaderNodeVectorMath'); ln_.operation='LENGTH'; tr.links.new(ge.outputs['Position'],ln_.inputs[0]); mr=N_('ShaderNodeMapRange'); tr.links.new(ln_.outputs['Value'],mr.inputs[0]); mr.inputs[3].default_value=6; mr.inputs[4].default_value=.05; tr.links.new(mr.outputs[0],bs.inputs['Emission Strength']); wn=O['wn'].node_tree.nodes['Principled BSDF']; cf=party(300,(-16,16,3,30,16),4,1.1,emit=.8); skl=skylan(46,(-34,34,22,74,1.,30),5,1.5); key_=[o for o in bpy.data.objects if o.name.startswith(('key','rimm'))]; SKY_=[z for z in bpy.data.objects if z.name.split('.')[0]=='fly']; ll=[]
    for x,y in ((-7,8),(7,12),(-8,26),(9,30)): l=bpy.data.lights.new('up','POINT'); l.color=(1,.5,.15); l.shadow_soft_size=1; o=bpy.data.objects.new('up',l); o.location=(x,y,6); s.collection.objects.link(o); ll.append(l)
    def f(t):
        KK=t-207.4; r_=max(0,KK)*14; mr.inputs[1].default_value=max(.01,r_-6); mr.inputs[2].default_value=max(.02,r_); e=ez(KK/1.5); pu=math.exp(-4*(beat(t)%1)); wn.inputs['Emission Strength'].default_value=.4+7*e*(.7+.5*pu); [setattr(l,'energy',3000*e*(.7+.5*pu)) for l in ll]; [setattr(o.data,'energy',(1500 if o.name.startswith('key') else 3800)*lerp(.35,1,e)) for o in key_]
        cr=lambda i:(lambda an:(V3((3.5*math.cos(an),1.7+3.3*math.sin(an),.24+.05*(i%2))),V3((-math.sin(an),math.cos(an)*.95,0)),math.radians(11 if i%2 else -11)))(2*pi*(i+.25)/17)
        ch.set(lambda i:(V3((0,0,-40+i)),V3((1,0,0)),0) if i in (12,13) else cr(i)); [c.set(lambda i,j=j:cr(12+j)) for j,c in enumerate(pr)]
        k0=ez((t-203.35)/.8); w=ez((t-204.)/1.7); m=ez((t-206.1)/1.5); hh=.2+.12*abs(math.sin(pi*beat(t)))*(1-m)
        if t<206.1: K.set('C_' if t<205.6 else 'stand','stand' if t<205.6 else 'up',ez((t-203.8)/1.1) if t<205.6 else ez((t-205.6)/.5)*1.,(lerp(-2.7,0,w),lerp(-2.4,-.3,w),hh),1,yaw=.3*(1-w),sc=.6,t=t,glow=k0)
        elif t<207.: k_=ez((t-206.1)/.9); K.set('up','C_',k_,(0,-.3,hh),1,sc=lerp(.6,.8,k_),t=t,glow=1,gown=max(0,1-k_*1.8),hair=max(0,1-k_*1.8))
        else: k_=ez((t-207.)/.95); K.set('C_','heart',k_,(0,-.3,.16),1,sc=lerp(.8,1.35,k_),t=t,glow=1+.8*e*pu,gown=0,hair=0)
        cf(t,1 if KK>0 else .001); reveal(go,min(1,max(0,(t-210.3)/2.6))); show(go,210.2<t); FW(t); skl(max(0,t-203)); [show(z,t>207.6) for z in SKY_]; bloom(gd,t,207.3,.0085); 
        camseg([(203.2,(-3.2,-8.6,2.),(-1.2,-.6,1.),42,(.4,-8.2,2.2),(0,-.3,1.5),40,.4,(-.6,-.8,1.1)),(206.1,(.4,-8.2,2.2),(0,-.3,1.5),40,(0,-9.6,2.3),(0,-.3,2.2),36,.6,(0,-.3,1.8)),(208.2,(0,-9.6,2.3),(0,-.3,2.2),36,(0,-15,5.2),(0,6,5.2),26,3),(211.,(0,-15,5.2),(0,6,5.2),26,(0,-14.2,4.9),(0,4,5.2),26,3)],t)
        # focus eases into the next camera move instead of stepping at the joint
        if 205.5<t<206.1: a_=ez((t-205.5)/.6); c0.data.dof.aperture_fstop=.4*1.5**a_; q0,q1=[(V3(p)-c0.location).length for p in ((-.6,-.8,1.1),(0,-.3,1.8))]; c0.data.dof.focus_distance=lerp(c0.data.dof.focus_distance,c0.data.dof.focus_distance*q1/q0,a_)
        if 207.<t<208.2: c0.data.dof.aperture_fstop=.6*5**ez((t-207.)/1.2)
    return f
from bpy_extras.object_utils import world_to_camera_view as W2C
def clean():
    soft=ez((NOW-209.)/1.2) if 203.2<NOW<217.8 else 1.; pre=203.2<NOW<217.8 and NOW>209.
    bpy.context.view_layer.update(); L=c0.matrix_world.translation; B=[]
    for o in s.objects:
        if o.name.split('.')[0] in ('gold','more','come','title','w0') and (not o.hide_render or (pre and o.name=='gold')) and o.scale.x>.05:
            P=[W2C(s,c0,o.matrix_world@v.co) for v in o.data.vertices]; B.append((min(p.x for p in P),max(p.x for p in P),min(p.y for p in P),max(p.y for p in P)))
    for o in s.objects:
        n=o.name.split('.')[0]
        if n in ('cf','bk','fly'):
            k=1.; d=(o.matrix_world.translation-L).length
            if n=='cf': k=min(1,max(0,(d-5.5)/1.5))
            k0_=k
            if B and k>0:
                p=W2C(s,c0,o.matrix_world.translation)
                for x0,x1,y0,y1 in B: k=min(k,min(1,max(0,max(x0-p.x,p.x-x1,y0-p.y,p.y-y1)/.035)))
            k=lerp(k0_,k,soft)
            if n=='cf': o.scale=o.scale*max(k,.001)
            else: o['s0']=o.get('s0',o.scale.x); o.scale=(o['s0']*max(k,.001),)*3
def thumb():   # the picture on the beekeeping video
    global bee_m; bee_m=[mat('b0','#ffb400',.3,.4,coat=.5),mat('b1','#17130f',.4,coat=.4),mat('b2','#f4f8ff',.2,.3,emit=.25),mat('b3','#ffffff',.3,emit=.6)]; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.42,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.; hc=mat('hc','#ffb300',.25,coat=.8,sss=.3); hd_=mat('hc2','#a85a00',.4)
    for i in range(-9,10):
        for j in range(-6,7): x=i*1.5; z=(j+.5*(i%2))*1.73; tube('hx',[(x+.92*math.cos(pi/3*k),3,z+.92*math.sin(pi/3*k)) for k in range(6)],.16,hc,cyc=True,res=3)
    plane('hb',(0,3.3,0),40,30,hd_,(pi/2,0,0)); b=Bee(0); b.set(V3((2.4,-1.2,.2)),pi+.5,2.6,.02,0); sun((.4,.7,-.6),4.5,(1,.93,.8),4); [flower(k,(x,-.6,z),sc,(pi/2-.4,.2*k,k)) for k,x,z,sc in ((2,5.9,-3.1,1.7),(0,3.7,-3.7,1.4),(5,6.2,2.9,1.2),(7,1.6,-3.6,1.1))]
    return lambda t: look(c0,(0,-13,0),(0,0,0),36)
def fam():   # their family album: every picture is something they did, or what any family would keep
    global KICK; o=lake(1); stars(); lotus(26,(-15,15,-6,14),5,lambda x,y:abs(x)>5.5 or y>9); A,B,K=moon(power=170),shadow(power=170),kid(power=90); G=crowd(15,60); bq=bouquet(); um=parasol(); ck=cake((0,3.4,1.05),.62); X0=300; area('stu',(X0-5,-11,9),(X0,0,2),6,2600,(1,.88,.74)); area('stu2',(X0+8,-6,5),(X0,0,2),4,900,(1.,.6,.5)); sn=party(260,(-10,10,-4,14,12),4,.55,['#ffffff'],0,emit=.4)
    wl=[plane('bw%d'%i,(X0,6,8),60,30,mat('bw%d'%i,c,.9),(pi/2,0,0)) for i,c in enumerate(['#c9705a','#d9a58a','#c98f5a','#27365f','#b9606c'])]; fl=[plane('bf%d'%i,(X0,0,0),60,30,mat('bf%d'%i,c,.7)) for i,c in enumerate(['#e6c3a8','#ecd6bf','#e2c39b','#1b2547','#dfb3ae'])]
    tb=lathe('tb',[(0,0),(.9,0),(.8,.08),(.12,.16),(.12,1.35),(1.5,1.4),(1.5,1.5),(0,1.5)],mat('tbm','#8a3b1c',.4,coat=.5)); cu=[lathe('cup',[(.0,.0),(.16,0),(.25,.28),(.23,.28),(.13,.05),(0,.05)],mat('cupm','#fffdf6',.15,coat=1),32) for _ in range(2)]; pt=lathe('pot',[(0,0),(.26,0),(.42,.2),(.40,.42),(.22,.56),(.06,.60),(.07,.68),(0,.70)],mat('potm','#d8242f',.2,coat=1),40); sp=tube('spt',[(.36,0,.2),(.58,0,.32),(.68,0,.52)],.05,mat('potm2','#d8242f',.2,coat=1)); sp.parent=pt
    bb=box('board',(X0,3,3.9),(6.2,.15,3.3),mat('bbm','#1f5c43',.8),.03); bt=bpy.data.curves.new('bt','FONT'); bt.body='A E I O U\nlove'; bt.size=1.05; bt.align_x='CENTER'; bt.font=bpy.data.fonts.load(ROOT+'assets/fonts/Caveat-Medium.ttf'); bt.materials.append(mat('chalk','#ffffff',.9,emit=.6)); bo=bpy.data.objects.new('bt',bt); bo.location=(X0,2.88,4.3); bo.rotation_euler=(pi/2,0,0); s.collection.objects.link(bo); gd=garden([(X0+x,1.5+abs(x)*.1,0) for x in np.linspace(-7,7,22) if abs(x)>2.6],3,.5,.9)
    def f(t):
        i=int(t+.01); H=(0,-300,-60); lk=i<4; x=0 if lk else X0
        for g in [A,B,K]+G: g.set('stand','stand',0,H,1,t=0,glow=0)
        for e in (bq,um,ck,tb,pt,bb,bo): e.location=H
        for c in cu: c.location=H
        for k,(p,q) in enumerate(zip(wl,fl)): show(p,k==(i-4)%5 and not lk); show(q,k==(i-4)%5 and not lk)
        for q in gd: show(q,i in (6,8))
        [show(z[0],False) for z in o['sky']]
        sn(3.,1 if i in (1,) else .001)
        if i==0: A.set('hold','lean',.8,(-1.,0,.02),1,t=1); B.set('hold','lean',.8,(1.,0,.02),-1,t=2); bq.location=(0,-.45,2.65); bq.scale=(.62,)*3; [show(z[0],False) for z in o['sky']]; look(c0,(0,-9.6,2.5),(0,0,2.35),40,fs=2)
        if i==1: A.set('lean','bow',.45,(-.92,0,.02),1,t=1,wind=.3); B.set('lean','bow',.45,(.92,0,.02),-1,t=2,wind=.2); look(c0,(-1,-7.,2.9),(0,0,2.75),42,fs=1)
        if i==2: A.set('hold','lean',.6,(-.85,0,.02),1,t=1); B.set('hold','lean',.6,(.85,0,.02),-1,t=2); K.set('stand','up',.6,(0,-.8,.02),1,t=1,sc=.5); um.location=(0,.3,4.3); um.rotation_euler=(-.12,.10,0); look(c0,(1,-11.5,2.2),(0,0,2.7),40,fs=2)
        if i==3:
            for j,g in enumerate(G): r_=j%2; g.set('stand','up' if j%3==0 else 'sway',.6,((j-7)*1.12,2.6+1.5*r_,.02+.9*r_),1 if j<7 else -1,t=j)
            A.set('hold','lean',.7,(-1.5,0,.02),1,t=1); B.set('hold','lean',.7,(1.5,0,.02),-1,t=2); K.set('up','up',0,(0,-.5,.02),1,t=1,sc=.56); look(c0,(0,-14.5,2.8),(0,1,2.6),34,fs=3)
        if i==4: tb.location=(X0,.2,0); pt.location=(X0,.1,1.5); cu[0].location=(X0-.75,-.2,1.5); cu[1].location=(X0+.75,-.2,1.5); A.set('hold','bow',.3,(X0-2.1,0,.02),1,t=1); B.set('hold','bow',.3,(X0+2.1,0,.02),-1,t=2); look(c0,(X0,-10.4,2.8),(X0,0,2.),38,fs=3)
        if i==5: ck.location=(X0,1.2,.75); K.set('up','up',0,(X0,-1.4,.02),1,t=1,sc=.6); A.set('reach','up',.4,(X0-2.9,.2,.02),1,t=1); B.set('reach','up',.4,(X0+2.9,.2,.02),-1,t=2); look(c0,(X0,-12.4,2.9),(X0,0,2.5),38,fs=3)
        if i==6: bb.location=(X0,3,3.9); bo.location=(X0,2.88,4.3); K.set('stand','up',.5,(X0-.2,-.6,.02),1,t=1,sc=.72); look(c0,(X0,-9.4,2.4),(X0,0,2.55),40,fs=3)
        if i==7: B.set('hold','bow',.9,(X0+.9,.1,.02),-1,t=2); K.set('lean','bow',1,(X0-.75,-.3,.02),1,t=1,sc=.5); look(c0,(X0+.6,-8.4,2.1),(X0,0,1.8),40,fs=1.4)
        if i==8: A.set('up','up',0,(X0-.1,.2,.02),1,t=1); K.set('up','sway',.3,(X0+.45,-.1,3.0),-1,t=1,sc=.52); look(c0,(X0,-10.8,3.),(X0,0,2.7),40,fs=3)
        if i==9: A.set('reach','up',.5,(X0-1.7,0,.02),1,t=1); B.set('reach','up',.5,(X0+1.7,0,.02),-1,t=2); K.set('up','up',0,(X0,-.2,1.5),1,t=1,sc=.55); look(c0,(X0,-10.4,2.2),(X0,0,2.45),40,fs=3)
    return f
def cover():   # clean still for the thumbnail: the two brides, foreheads touching. t=0 couple on the right, t=1 centred low
    o=lake2(0); A,B=moon(power=240),shadow(power=240); G=crowd(); cf=party(150,(-15,15,1.,20,14),3,1.2,streamers=16,emit=.8); FW=fireworks([(-.55,-19,75,31,13,'#ffc62e'),(-.85,14,80,36,12,'#ff4f9a'),(-.6,-33,82,22,10,'#37e0cf'),(-.5,31,78,24,12,'#ffc62e'),(-.55,2,80,42,10,'#ff5a3c')]); area('cvk',(-6,-10,7),(0,0,3),3,1500,(1,.82,.62)); area('cvr',(6,4,6),(0,0,3),2,1300,(1.,.42,.62)); bq=bouquet(21)
    r=random.Random(5); cm=mat('plain','#c9ced6',.16,1); CL=[]
    sp_=lambda px,py,d:(-1.55+d*(.0686+(px-640)/1280),-5.1+d,2.72+d*(.0392+(360-py)/1280))
    for (x,y,z),k in ((sp_(575,85,6.6),.21),(sp_(500,265,7.4),.23),(sp_(535,470,7.0),.19),(sp_(745,60,7.6),.2),(sp_(1215,95,6.4),.21),(sp_(1240,360,7.2),.2)): oc=tube('clp',[(p[0]*k,d*k,(p[1]-1.7)*k) for p,d in zip(C.P[::4],C.dep[::4])],.062*k,cm,res=5); oc.location=(x,y,z); oc.rotation_euler=(r.uniform(-.6,.6),r.uniform(-1.2,1.2),r.uniform(-.7,.7)); CL.append(oc)
    PV=[(z,z.location.x) for z in bpy.data.objects if z.name.split('.')[0] in ('roof','ring','post','rail','Cylinder')]+[(q_,q_.location.x) for q_,p in o['lan'] if math.hypot(p[0],p[1]-24)<11.2 and p[2]>1]; TS=[z for z in bpy.data.objects if z.name.startswith('tas')]; fx_=sp_(940,215,80); FA=fireworks([(-.95,*fx_,25,'#ffb52e'),(-.75,*fx_,19,'#ffc94a'),(-.6,*fx_,12.5,'#ffe08a'),(-.45,*fx_,7,'#fff0c0'),(-.85,*fx_,22,'#ffbf3a'),(-.7,*fx_,15.5,'#ffd56a')],.42,7); MO=[z for z in bpy.data.objects if z.type=='MESH' and z.data.materials and z.data.materials[0] and z.data.materials[0].name=='moon']
    def f(t):
        cl_=t>1.5; [show(z,cl_) for z in CL]; [show(z,not cl_) for z,_ in PV]; [show(z,not cl_) for z in TS+MO]; FA(0. if cl_ else -9)
        for i,g in enumerate(G): an=math.radians(-22+224*i/14); x,y=9*math.cos(an),6+5*math.sin(an); g.set('up','sway',.5,(x,y,.02),1 if x<0 else -1,yaw=math.atan2(y+13,x)-pi/2,t=i,glow=1)
        A.set('lean','bow',.45,(-.92,0,.02),1,t=1,wind=.35,glow=1.2); B.set('lean','bow',.45,(.92,0,.02),-1,t=2,wind=.3,glow=1.2); bq.scale=(.001,)*3; cf(4.,.5 if cl_ else 1); FW(-9 if cl_ else 0.); [g.set('up','sway',.5,(0,-300,-60),1) for g in G if cl_]; [show(z[0],False) for z in o['sky']]
        look(c0,(-1.55,-5.1,2.72),(-1.2,0,2.92),36,fs=2.2) if cl_ else look(c0,(-2.0,-7.6,2.3),(-1.55,0,2.75),36,fs=2) if t<.5 else look(c0,(0,-8.6,1.9),(0,0,3.55),36,fs=2)
    return f
SHOTS=dict(cover=(cover,0,3),thumb=(thumb,0,1),fam=(fam,0,10),evid=(evid,0,8.9),hook=(hook,8.9,24.3),chip=(chip,24.3,32.9),home=(home,32.9,41.1),girl=(girl,41.1,49.4),ours=(ours,49.4,54.3),ask=(ask,54.3,72),forget=(forget,72,85),you=(you,85,102.1),wedding=(wedding,102.1,122.5),boat=(boat,122.5,130.9),sym=(sym,130.9,159.8),last=(last,159.8,178.5),dark=(dark,178.5,188.6),let=(let,188.6,203.2),end=(end,203.2,217.8),cast=(cast,217.8,250.2))
fn,T0,T1=SHOTS[SHOT]; END=T1; f=fn(); 
for m_ in bpy.data.materials:   # paper is matte: no haze of light over the ink
    if m_.node_tree and any(n_.type=='TEX_IMAGE' and n_.image and ('/tex/' in n_.image.filepath) and 'phone' not in n_.image.filepath for n_ in m_.node_tree.nodes) and 'Principled BSDF' in m_.node_tree.nodes: m_.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; m_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1
s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; os.makedirs(OUT,exist_ok=True)
ts=[float(x) for x in os.environ['AT'].split(',')] if os.environ.get('AT') else None; fr=[round(x*FPS) for x in ts] if ts else range(math.ceil(T0*FPS-1e-6),math.ceil(T1*FPS-1e-6))
if len(a)>7: fr=[i for i in fr if float(a[6])*FPS<=i<float(a[7])*FPS]
for i in fr:
    p='%s/%05d.jpg'%(OUT,i)
    if os.path.exists(p) and not ts: continue
    if i%24==0:   # battery guard: stop cleanly between frames under 10%
        import subprocess,re; b_=subprocess.run(['pmset','-g','batt'],capture_output=True,text=True).stdout; q_=re.search(r'(\d+)%',b_)
        if q_ and int(q_[1])<10 and '; charging' not in b_: print('BATTERY LOW: stopped before frame',i); break
    NOW=i/FPS; f(NOW); clean(); s.render.filepath=p; bpy.ops.render.render(write_still=True)
