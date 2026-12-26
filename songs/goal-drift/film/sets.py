import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+'/../concepts']
from kit import *; from wire import *; from actor import *
import json; BT=json.load(open(D+'/beats.json')); SPB=60/BT['bpm']; beat=lambda t:(t-BT['first'])/SPB
C=clip(); SH={}
def S_(k,**a): SH[k]=norm(person(**a),C); return SH[k]
S_('stand'); S_('reach',hand=(1.25,2.75),elbow=(.66,2.42)); S_('up',hand=(.55,3.9),elbow=(.72,3.05),lean=-.05); S_('lean',hand=(1.02,2.62),elbow=(.66,2.18),lean=.30,bow=.32,hem=.85,train=1.1)
S_('dip',hand=(.75,3.35),elbow=(.62,2.7),lean=-.55,hem=1.15,train=.8); S_('sway',hand=(1.1,2.9),elbow=(.6,2.45),lean=.18,train=1.3); S_('bow',hand=(1.1,1.7),elbow=(.75,1.95),lean=.55,bow=.55,train=1.2); S_('hold',hand=(1.0,2.5),elbow=(.6,2.12),lean=.12,bow=.1,hem=.85)
ez=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def lerp(a,b,t): return a+(b-a)*t
def spring(x): return 1-math.exp(-6*x)*math.cos(9*x) if x>0 else 0.   # overshoot and settle
class Fig:
    def __init__(s,name,col,fine,metal=.3,rough=.22,heart=True,power=150,rad=.075,**k):
        s.hand=(0,0,-50); s.a=Actor(name,mat(name+'_b',col,rough,metal,coat=.6),mat(name+'_f',fine,.3,.4,emit=.03),**k); s.h=None
        if heart:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=rad,segments=24,ring_count=12); s.h=bpy.context.object; bpy.ops.object.shade_smooth(); s.hm=mat(name+'_h',(1,.42,.09),1,emit=30); s.h.data.materials.append(s.hm)
            s.l=None
            if power: l=bpy.data.lights.new(name+'_l','POINT'); l.color=(1,.52,.2); l.shadow_soft_size=.08; s.pw=power; s.l=bpy.data.objects.new(name+'_l',l); bpy.context.scene.collection.objects.link(s.l)
    def set(s,a,b,m,loc,flip=1,yaw=0,sc=1.,close=0.,glow=1.,gown=1.,hair=1.,t=0.,wind=0.,wave=.35):
        if isinstance(a,str) and a=='C_': gown*=ez(m*1.3-.3); hair*=ez(m*1.3-.3)
        P,dp=mix(SH.get(a,C) if isinstance(a,str) else a,SH.get(b,C) if isinstance(b,str) else b,ez(m))
        if close>0:
            class Q: pass
            q=Q(); q.P=P; q.dep=dp; d=np.diff(P,axis=0); q.th=np.unwrap(np.arctan2(d[:,1],d[:,0])); q.L=np.linalg.norm(d,axis=1).sum(); q=norm(q,C); P,dp=mix(q,C,close,wave)
        ch,hd=s.a.pose(P,dp,loc,flip,yaw,sc,gown=gown*max(0,1-close*1.15),hair=hair*max(0,1-close*1.1),t=t,wind=wind) 
        if s.h: 
            s.h.location=ch+np.array([0,-.035*sc,0]); s.h.scale=(max(sc*(.6+.4*glow),.01),)*3; s.hm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=30*glow+.02
            if s.l: s.l.location=ch+np.array([0,-.14*sc,0]); s.l.data.energy=s.pw*glow*sc*sc
        s.chest,s.head=ch,hd; s.hand=s.a.handp
CAST=[('#d8242f','#ff8a7a',.2),('#e8b04a','#ffe0a0',1),('#c9744a','#f3b48c',1),('#e6a3a0','#ffd9d2',.5),('#2f8f78','#a6e0c8',.3),('#7b2f63','#e39ac8',.3),('#f0c9a0','#fff0dc',.6),('#2b56b0','#a9c4ff',.4),('#b4c455','#eef5b8',.4),('#f08a1d','#ffd590',.4),('#ff7a63','#ffc9bb',.3),('#8d86b8','#d9d4f2',.4),('#ff9ec4','#ffdcea',.3),('#bcd8e8','#eefaff',.5),('#b03a6a','#f0a8c6',.3)]
def look(cam_,loc,to,lens=None,roll=0,fs=None,focus=None):
    cam_.location=loc; cam_.rotation_euler=((Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
    if lens: cam_.data.lens=lens
    if fs: cam_.data.dof.use_dof=True; cam_.data.dof.aperture_fstop=fs
    cam_.data.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length
LP=[None,((1.,.42,.05),(.95,.17,.012),(.30,.02,.002)),((1.,.34,.42),(.85,.07,.20),(.26,.006,.05)),None,((1.,.62,.12),(.95,.34,.03),(.32,.06,.003)),((1.,.20,.55),(.62,.03,.32),(.17,.004,.09)),None,((.30,1.,.80),(.02,.55,.50),(.002,.10,.13))]
def lanmat(name,pal=None):
    m=mat(name,(.55,.02,.012),.7,emit=1.5); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N_=nt.nodes.new; L=nt.links.new   # paper lit from inside: hot heart, deep red rim, dark ribs
    lw=N_('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42; r=N_('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(1.,.20,.035,1); e[1].position=.95; e[1].color=(.13,.002,.003,1); x=r.color_ramp.elements.new(.42); x.color=(.70,.028,.010,1); L(lw.outputs[1],r.inputs[0])
    if pal: e_=sorted(r.color_ramp.elements,key=lambda z:z.position); [setattr(z,'color',(*c,1)) for z,c in zip(e_,pal)]
    tc=N_('ShaderNodeTexCoord'); sp=N_('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); mu=N_('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=math.pi*6/.808; L(sp.outputs[2],mu.inputs[0]); si=N_('ShaderNodeMath'); si.operation='SINE'; L(mu.outputs[0],si.inputs[0]); ab=N_('ShaderNodeMath'); ab.operation='ABSOLUTE'; L(si.outputs[0],ab.inputs[0]); mr=N_('ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=.35; mr.inputs[3].default_value=.45; mr.inputs[4].default_value=1; L(ab.outputs[0],mr.inputs[0])
    mx=N_('ShaderNodeVectorMath'); mx.operation='SCALE'; L(r.outputs[0],mx.inputs[0]); L(mr.outputs[0],mx.inputs['Scale']); L(mx.outputs[0],b.inputs['Emission Color']); return m
def lake(season=0):
    """black water, red pavilion of lanterns, paper mountains, a paper moon"""
    s=bpy.context.scene; o={}
    w=bpy.data.materials.new('water'); w.use_nodes=True; nt=w.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.004,.010,.02,1); b.inputs['Roughness'].default_value=.035; b.inputs['Specular IOR Level'].default_value=1.; N_=nt.nodes.new
    n=N_('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=.55; n.inputs['Detail'].default_value=3; tc=N_('ShaderNodeTexCoord'); mp=N_('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,2.2,1); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); bp=N_('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.25; nt.links.new(n.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); o['water']=n
    plane('water',(0,120,0),700,500,w)
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; g=wd.node_tree; bg=g.nodes['Background']; r=g.nodes.new('ShaderNodeValToRGB'); tc=g.nodes.new('ShaderNodeTexCoord'); sp=g.nodes.new('ShaderNodeSeparateXYZ'); g.links.new(tc.outputs['Generated'],sp.inputs[0]); g.links.new(sp.outputs[2],r.inputs[0]); g.links.new(r.outputs[0],bg.inputs[0]); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.34,.075,.05,1); e[1].position=.42; e[1].color=(.010,.012,.045,1); q=r.color_ramp.elements.new(.14); q.color=(.10,.03,.075,1); bg.inputs[1].default_value=.85; o['bg']=bg
    if season:
        for e_,c in zip(sorted(e,key=lambda z:z.position),[[(.10,.16,.30,1),(.035,.06,.15,1),(.006,.012,.045,1)],[(.05,.045,.09,1),(.018,.02,.05,1),(.003,.004,.014,1)]][season-1]): e_.color=c
    rnd=random.Random(5)
    for k,(y,h,c) in enumerate([(210,42,[(.09,.028,.05),(.045,.07,.13),(.022,.024,.05)][season]),(165,30,[(.05,.018,.038),(.025,.042,.085),(.012,.013,.03)][season]),(125,17,[(.022,.010,.026),(.011,.020,.045),(.005,.006,.014)][season])]):   # torn paper ridges, all the way round
        V=[];F=[];n_=700
        for i in range(n_+1):
            an=(i/n_-.5)*2*math.pi*.98; x=an*y; z=h*(.35+.65*abs(math.sin(x*.013*(k+1)+k*2.1))**1.6)*(.8+.2*math.sin(x*.05+k))+1.2*math.sin(x*.21+k)+rnd.uniform(-.35,.35); V+=[(y*math.sin(an),y*math.cos(an),-1),(y*math.sin(an),y*math.cos(an),max(z,1.5))]
        for i in range(n_): F.append((2*i,2*i+2,2*i+3,2*i+1))
        add('ridge',V,F,mat('ridge%d'%k,c,1,emit=.45),False)
    bpy.ops.mesh.primitive_circle_add(vertices=96,radius=15,fill_type='NGON',location=(34,235,62),rotation=(math.radians(90),0,0)); bpy.context.object.data.materials.append(mat('moon',(1,.80,.58),1,emit=1.7))
    red=mat('lacq','#a80f1a',.25,0,coat=1); gold=mat('gld','#e8b04a',.22,1); LM=[lanmat('lan%d'%i,LP[i] if season<2 else [None,LP[1],None,None,LP[4],None,LP[2],None][i]) for i in range(8)]; lan=LM[0]; o['LM']=LM; o['LL']=[]; PX,PY=0,24
    # pavilion bent from wire: posts, two curved roofs, rails
    for z0,R0,R1,hh in ((9.2,11.,4.6,4.),(13.6,7.6,.4,4.6)):
        for i in range(8):
            a0=2*math.pi*(i+.5)/8; pts=[]
            for j in range(22): t=j/21; rr=R0+(R1-R0)*t**.62; zz=z0+hh*t**1.55+.9*(1-t)**6; pts.append((PX+rr*math.cos(a0),PY+rr*math.sin(a0),zz))
            tube('roof',pts,.17,red,res=3)
        for q in range(9):
            t=q/9; rr=R0+(R1-R0)*t**.62; zz=z0+hh*t**1.55; tube('ring',[(PX+rr*math.cos(2*math.pi*(i+.5)/8)*1,PY+rr*math.sin(2*math.pi*(i+.5)/8),zz+(.9*(1-t)**6)) for i in range(8)],.10 if q else .2,red if q else gold,cyc=True,res=2)
    for i in range(8):
        a0=2*math.pi*(i+.5)/8; x,y=PX+8.6*math.cos(a0),PY+8.6*math.sin(a0); tube('post',[(x,y,-.5),(x,y,9.9)],.26,red,res=4); a1=a0+math.pi/4
        if i not in (5,): 
            for zz in (1.1,2.0): tube('rail',[(x,y,zz),(PX+8.6*math.cos(a1),PY+8.6*math.sin(a1),zz)],.08,red,res=2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=9.6,depth=.5,location=(PX,PY,.05)); bpy.context.object.data.materials.append(mat('deck','#3a0a0c',.18,coat=1))
    LV=[(0,-1.)]+[((.34+.72*math.sin(math.pi*(.5+z*.5))**.75)*(1-.028*abs(math.sin(z*math.pi*6))),z*.94) for z in [-1+2*i/36 for i in range(37)]]+[(0,.94)]; V=[];F=[];K=40
    for r_,z in LV:
        for i in range(K): V.append((r_*math.cos(2*math.pi*i/K),r_*math.sin(2*math.pi*i/K),z*.86))
    for j in range(len(LV)-1):
        for i in range(K): F.append((j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i))
    lm=bpy.data.meshes.new('lant'); lm.from_pydata(V,[],F); lm.materials.append(lan); lm.polygons.foreach_set('use_smooth',[True]*len(F)); o['lan']=[]
    def lantern(p,sc_,light=0):
        q=bpy.data.objects.new('lantern',lm); q.location=p; q.scale=(sc_,)*3; s.collection.objects.link(q); q.visible_shadow=False; gi=len(o['lan'])*5%8; q.material_slots[0].link='OBJECT'; q.material_slots[0].material=LM[gi]; tube('tas',[(p[0],p[1],p[2]-.8*sc_),(p[0],p[1],p[2]-1.9*sc_)],.05*sc_,gold,res=2); o['lan'].append((q,p))
        if light: l=bpy.data.lights.new('ll','POINT'); l.energy=light; l.color=(1,.24,.08); l.shadow_soft_size=.8*sc_; z=bpy.data.objects.new('ll',l); z.location=(p[0],p[1],p[2]-.3); s.collection.objects.link(z); o['LL'].append((l,light,gi))
    for i in range(8): a0=2*math.pi*(i+.5)/8; lantern((PX+10.6*math.cos(a0),PY+10.6*math.sin(a0),8.0),.95,520)
    for sd in (-1,1):   # strings of lanterns sweeping out over the water toward us
        for i in range(12): t=(i+.5)/12; x=sd*(10.4+t*17); y=PY-4-t*30; z=9.4-5.*math.sin(t*math.pi)*.9+t*3.5; lantern((x,y,z),.62,160 if i%3==0 else 0)
        tube('str',[(sd*(10.4+t*17),PY-4-t*30,9.4-5.*math.sin(t*math.pi)*.9+t*3.5+.55) for t in [i/50 for i in range(51)]],.035,gold,res=2)
    for i in range(70): x=rnd.uniform(-60,60); y=rnd.uniform(-2,110); (abs(x)>9 or y>42) and lantern((x,y,.45),rnd.uniform(.28,.5))   # floating
    area('moonkey',(24,46,30),(0,0,2),14,9000,(1.,.74,.56)); area('fill',(-12,-20,12),(0,0,2.5),9,900,(1.,.62,.55)); 
    o['sky']=[]
    if season==1:   # paper lanterns let go into the snow
        for i in range(46):
            z=bpy.data.objects.new('fly',lm); z.scale=(rnd.uniform(.4,.75),)*3; s.collection.objects.link(z); z.visible_shadow=False; y_=rnd.uniform(16,70); o['sky'].append((z,rnd.choice([-1,1])*rnd.uniform(9+y_*.27,20+y_*.5),y_,rnd.uniform(0,1),rnd.uniform(.6,1.2)))
    return o
