import bpy,math,random,os,sys
import numpy as np
from mathutils import Vector,Matrix
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))+'/'
def reset(W,H,SP,look='AgX - Medium High Contrast',expo=0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.samples=SP; s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.012
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    s.cycles.device='GPU'; s.render.resolution_x=W; s.render.resolution_y=H; s.render.resolution_percentage=100
    s.cycles.max_bounces=10; s.cycles.transparent_max_bounces=24; s.cycles.sample_clamp_indirect=8
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=expo
    s.render.image_settings.file_format='PNG'; return s
def lin(c): return tuple(((x/12.92) if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
def hexc(h): h=h.lstrip('#'); return lin(tuple(int(h[i:i+2],16)/255 for i in (0,2,4)))
def mat(name,col,rough=.4,metal=0,coat=0,sss=0,emit=0,trans=0,bump=0,bscale=40,sheen=0,alpha=1):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; c=hexc(col) if isinstance(col,str) else col
    I=b.inputs; I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.06
    I['Subsurface Weight'].default_value=sss; I['Subsurface Scale'].default_value=.1; I['Transmission Weight'].default_value=trans; I['Sheen Weight'].default_value=sheen; I['Alpha'].default_value=alpha
    if emit: I['Emission Color'].default_value=(*c,1); I['Emission Strength'].default_value=emit
    if bump:
        nt=m.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=6; k=nt.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.02
        t=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(t.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs['Fac'],k.inputs['Height']); nt.links.new(k.outputs[0],b.inputs['Normal'])
    return m
def imgmat(name,path,rough=.6,emit=0,bump=0):
    m=mat(name,(.8,.8,.8),rough,bump=bump,bscale=60); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); t.extension='EXTEND'; b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if emit: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    return m
def pbr(name,folder,scale=1.,rough_mul=1,tint=None,nrm=1.):
    d=ROOT+'assets/polyhaven/textures/'+folder+'/'; m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L(tc.outputs['Object'],mp.inputs[0])
    def im(k,cs):
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(d+folder+'_'+k+'_2k.jpg'); t.image.colorspace_settings.name=cs; t.projection='BOX'; t.projection_blend=.2; L(mp.outputs[0],t.inputs[0]); return t
    c=im('diff','sRGB'); out=c.outputs[0]
    if tint:
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L(out,x.inputs[6]); x.inputs[7].default_value=(*tint,1); out=x.outputs[2]
    L(out,b.inputs['Base Color']); r=im('rough','Non-Color'); q=N('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=rough_mul; L(r.outputs[0],q.inputs[0]); L(q.outputs[0],b.inputs['Roughness'])
    n=im('nor_gl','Non-Color'); nm=N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=nrm; L(n.outputs[0],nm.inputs['Color']); L(nm.outputs[0],b.inputs['Normal']); return m
def add(name,V,F,m,smooth=True,sub=0,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv=uv[me.loops[li].vertex_index]
    if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub
    return o
def tube(name,pts,r,m,cyc=False,res=8,caps=True):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=caps; sp=c.splines.new('POLY'); sp.points.add(len(pts)-1)
    for q,p in zip(sp.points,pts): q.co=(*p,1)
    sp.use_cyclic_u=cyc; sp.use_smooth=True; o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o
def box(name,c,sz,m,bev=.03,rot=(0,0,0),seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.name=name; o.scale=sz; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=seg; q.limit_method='ANGLE'; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def plane(name,c,w,h,m,rot=(0,0,0),cuts=1):
    V=[((i/cuts-.5)*w,(j/cuts-.5)*h,0) for j in range(cuts+1) for i in range(cuts+1)]; F=[(j*(cuts+1)+i,j*(cuts+1)+i+1,(j+1)*(cuts+1)+i+1,(j+1)*(cuts+1)+i) for j in range(cuts) for i in range(cuts)]
    uv=[(i/cuts,j/cuts) for j in range(cuts+1) for i in range(cuts+1)]; o=add(name,V,F,m,uv=uv); o.location=c; o.rotation_euler=rot; return o
def area(name,loc,to,size,power,col,sy=None,spread=180):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    l.spread=math.radians(spread); o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); o.visible_camera=False; return o
def sun(d,power,col,ang=1.):
    l=bpy.data.lights.new('sun','SUN'); l.energy=power; l.color=col; l.angle=math.radians(ang); o=bpy.data.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def cam(loc,to,lens,fstop=None,focus=None,shift=(0,0),roll=0):
    c=bpy.data.cameras.new('cam'); c.lens=lens; c.shift_x,c.shift_y=shift; c.clip_start=.01; c.clip_end=5000; o=bpy.data.objects.new('cam',c); o.location=loc
    o.rotation_euler=((Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length; c.dof.aperture_blades=9
    return o
def hdri(name,strength,rot=0,cam_col=None):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(ROOT+'assets/polyhaven/hdris/'+name); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(rot)); tc=nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
    if cam_col:
        b2=nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(*cam_col,1); lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(bg.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
def gltf(name,file,loc,scale,rotz=0):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ROOT+'assets/polyhaven/models/'+name+'/'+file); new=[o for o in bpy.data.objects if o not in before]; e=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.location=loc; e.scale=(scale,)*3; e.rotation_euler=(0,0,math.radians(rotz)); return e
def tulle(name,col=(.97,.96,.95),dens=.42,mesh=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; di=N('ShaderNodeBsdfDiffuse'); di.inputs[0].default_value=(*col,1); tl=N('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(*col,1); tr=N('ShaderNodeBsdfTransparent'); a=N('ShaderNodeMixShader'); a.inputs[0].default_value=.55; L(di.outputs[0],a.inputs[1]); L(tl.outputs[0],a.inputs[2])
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=dens*.55; mr.inputs[4].default_value=min(1,dens*2.1); L(lw.outputs['Facing'],mr.inputs[0]); x=N('ShaderNodeMixShader'); L(mr.outputs[0],x.inputs[0]); L(tr.outputs[0],x.inputs[1]); L(a.outputs[0],x.inputs[2]); L(x.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
def done(out):
    s=bpy.context.scene; s.render.filepath=out; bpy.ops.render.render(write_still=True)
