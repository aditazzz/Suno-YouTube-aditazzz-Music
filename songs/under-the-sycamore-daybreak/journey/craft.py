"""Geometry and surfaces shared by both performances."""
import bpy,bmesh,sys,os
from mathutils import Matrix,Vector
from motion import *
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
D=bpy.data
def scene():return bpy.context.scene
def obj(name,data=None,par=None):
    o=D.objects.new(name,data);scene().collection.objects.link(o);o.parent=par;return o
def put(o,p,R=None,scale=1):
    o.location=p
    if R is not None:
        o.rotation_mode='QUATERNION';o.rotation_quaternion=Matrix(R.tolist()).to_quaternion()
    o.scale=np.broadcast_to(scale,3).tolist()
    return o
def mesh(name,P,F,mat=None,par=None,smooth=True):
    me=D.meshes.new(name);me.from_pydata(np.asarray(P).reshape(-1,3).tolist(),[],F);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if mat:me.materials.append(mat)
    return obj(name,me,par)
def vertices(me):
    a=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',a.ravel());return a.astype(float)
def update(o,P):
    assert np.isfinite(P).all(),o.name
    o.data.vertices.foreach_set('co',np.ascontiguousarray(P,'f').ravel());o.data.update()
def sub(o,level=1):
    mod=o.modifiers.new('Tailor smoothing','SUBSURF');mod.levels=level;mod.render_levels=level
def solid(o,thick):
    mod=o.modifiers.new('Selvedge','SOLIDIFY');mod.thickness=thick;mod.offset=-1
def grid(name,P,m,par=None,wrap=True,rev=False,subdiv=0,thick=0):
    nr,nc=P.shape[:2]
    a=np.arange((nr-1)*nc).reshape(nr-1,nc)
    b=np.roll(a,-1,1)
    if not wrap:a,b=a[:,:-1],b[:,:-1]
    f=np.stack([a,b,b+nc,a+nc],2).reshape(-1,4)
    o=mesh(name,P,(f[:,::-1] if rev else f).tolist(),m,par)
    if subdiv:sub(o,subdiv)
    if thick:solid(o,thick)
    return o
def sphere(name,p,r,m,par=None,n=24):
    me=D.meshes.new(name);bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2,radius=1)
    bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    me.materials.append(m)
    return put(obj(name,me,par),p,scale=r)
def cord(name,paths,m,r,par=None,cyclic=False,rad=None):
    cu=D.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1;cu.resolution_u=1
    for line in paths:
        s=cu.splines.new('POLY');s.points.add(len(line)-1);s.use_cyclic_u=cyclic
        s.points.foreach_set('co',np.c_[line,np.ones(len(line))].astype('f').ravel())
        if rad is not None:s.points.foreach_set('radius',np.array(rad,'f'))
    cu.materials.append(m)
    return obj(name,cu,par)
def mat(name,col,rough=.7,sheen=0,metal=0):
    m=D.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1)
    b.inputs['Roughness'].default_value=rough;b.inputs['Sheen Weight'].default_value=sheen
    b.inputs['Metallic'].default_value=metal
    return m
def shade(m):return m.node_tree.nodes.get('Principled BSDF')
def node(m,name,**kw):
    n=m.node_tree.nodes.new('ShaderNode'+name)
    for k,v in kw.items():n.inputs[k.replace('_',' ')].default_value=v
    return n
def link(m,src,tgt):m.node_tree.links.new(src,tgt)
def texture(m,co,scale,detail=2):
    t=node(m,'TexNoise',Scale=scale,Detail=detail,Roughness=.61)
    link(m,co,t.inputs['Vector']);return t.outputs['Fac']
def ramp(m,f,colors):
    r=node(m,'ValToRGB');el=r.color_ramp.elements
    for i,(a,col) in enumerate(colors):
        p=el[i] if i<2 else el.new(a);p.position=a;p.color=(*col,1)
    link(m,f,r.inputs[0]);return r.outputs[0]
def emboss(m,v,amp,depth):
    b=node(m,'Bump',Strength=amp,Distance=depth);link(m,v,b.inputs['Height'])
    link(m,b.outputs['Normal'],shade(m).inputs['Normal'])
def fabric(name,col,weft=360,sheen=.22):
    m=mat(name,col,.78,sheen);bs=shade(m);co=node(m,'TexCoord').outputs['Generated']
    bs.inputs['Sheen Tint'].default_value=(*np.sqrt(col),1)
    f=texture(m,co,53)
    link(m,ramp(m,f,[(.23,np.array(col)*.71),(.77,np.array(col)*1.32)]),bs.inputs['Base Color'])
    emboss(m,texture(m,co,weft),.23,.00065)
    return m
class Tailor:
    def __init__(self,par):
        self.par=par;self.parts={}
    def surface(self,name,P,m,**kw):
        if name in self.parts:update(self.parts[name],P)
        else:self.parts[name]=grid(name,P,m,self.par,**kw)
        return self.parts[name]
    def seam(self,name,p,m,r,loop=False):
        if name in self.parts:
            cu=self.parts[name].data
            cu.splines[0].points.foreach_set('co',np.c_[p,np.ones(len(p))].astype('f').ravel());cu.update_tag()
        else:self.parts[name]=cord(name,[p],m,r,self.par,loop)
    def stud(self,name,p,rot,r,mat):
        if name not in self.parts:self.parts[name]=sphere(name,p,r,mat,self.par,16)
        put(self.parts[name],p,rot,r)
def catmull(p,n=6):
    p=np.asarray(p);pp=np.concatenate([p[:1],p,p[-1:]])
    a,b,c,d=[pp[i:i+len(p)-1,None] for i in range(4)]
    t=np.arange(n)[None,:,None]/n
    line=b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(-a+3*b-3*c+d)))
    return np.vstack([line.reshape(-1,p.shape[1]),p[-1]])
def tube_frame(P,ref):
    tangent=unit(np.gradient(P,axis=0))
    e=unit(np.cross(tangent,ref))
    return np.cross(e,tangent),e
def sweep(line,radius,n=32,ref=(1,0,0)):
    p=np.asarray(line);u,w=tube_frame(p,ref);a=(np.arange(n)*(TAU/n))[None,:,None]
    return p[:,None]+np.asarray(radius).reshape(-1,1,1)*(u[:,None]*np.cos(a)+w[:,None]*np.sin(a))
def hairpos(o,points):
    o.data.points.foreach_set('position',np.ascontiguousarray(points,'f').ravel());o.data.update_tag()
def haircurves(name,p,r,m,par=None):
    g=D.hair_curves.new(name);g.add_curves([p.shape[1]]*len(p))
    o=obj(name,g,par);hairpos(o,p);g.points.foreach_set('radius',np.broadcast_to(r,p.shape[:2]).astype('f').ravel());g.materials.append(m)
    return o
