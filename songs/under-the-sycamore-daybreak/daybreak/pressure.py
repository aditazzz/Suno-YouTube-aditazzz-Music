"""Fit the hands to evaluated wool, in metres and in the pose's own space."""
from stage import *
from mathutils.bvhtree import BVHTree
def skin(o,dg):
    e=o.evaluated_get(dg)
    mesh=e.to_mesh()
    m=np.array(e.matrix_world);q=vertices(mesh)@m[:3,:3].T+m[:3,3]
    tree=BVHTree.FromPolygons(q.tolist(),[tuple(p.vertices) for p in mesh.polygons])
    e.to_mesh_clear()
    return tree
def gap(tree,q,normal):
    d=np.zeros(len(q))-.05
    for j,a in enumerate(q):
        hit=tree.ray_cast(a+.162*normal,-normal,.236)[3]
        if hit is not None:d[j]=.162-hit
    return d
def advance(hand,tree,axis,push,margin):
    M=np.array(hand.matrix_world)
    v=vertices(hand.data)@M[:3,:3].T+M[:3,3]
    n=unit(axis)
    h=gap(tree,v,n).max()
    amount=np.clip(h+margin,-.029,.096)
    # Never pull a hand towards the garment while the arms are opening.
    delta=n*push*amount
    hand.location=tuple(np.array(hand.location)+delta)
    return delta
def sleeve(d,name,delta,tree=None):
    root=np.array(d.rain.root.location);o=d.parts[name]
    p=vertices(o.data).reshape(-1,36,3)
    t=np.linspace(0,1,len(p))[:,None,None]
    q=p+ease(.48,.92,t)*delta
    if tree is not None:
        n=unit([.33,0,1.]);points=q.reshape(-1,3)+root
        depth=gap(tree,points,n).reshape(len(p),36)
        lift=np.maximum(0,depth.max(1)+.004)
        # Spread pressure over the knit before changing the ring centres.
        for _ in range(6):
            lift[1:-1]=np.maximum(lift[1:-1],.84*np.maximum(lift[2:],lift[:-2]))
        q+=np.minimum(.084,lift)[:,None,None]*n
    update(o,q)
    for k,i in [(' fold 46',46),(' fold 50',50)]:
        if name+k in d.parts:strand(d.parts[name+k],q[i])
    tag=name+' outseam'
    if tag in d.parts and len(d.parts[tag].data.splines[0].points)==39:
        i=0 if name.endswith('1') and not name.endswith('-1') else 18
        strand(d.parts[tag],q[7:46,i])
    for idx in (46,49):
        stud=d.parts.get(name+' cuff '+str(idx))
        if stud is not None:stud.location=tuple(np.array(stud.location)+delta)
def fit(w,k,f,u):
    if u<.53:return
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    back=skin(k.d.parts['Honey cable jumper'],dg)
    for j,name in [(1,'Sleeve1'),(0,'Sleeve-1')]:
        delta=advance(w.r.hands[j],back,[1.,-.156 if j else .156,.165],ease(.53,.72,u),.0019)
        sleeve(w.d,name,delta)
    if u<.754:return
    bpy.context.view_layer.update()
    for j,name,tag in [(0,'Draped sleeve-1','Sleeve1'),(1,'Resting sleeve1','Sleeve-1')]:
        shoulder=skin(w.d.parts[tag],dg)
        delta=advance(k.r.hands[j],shoulder,[.33,0,1.],ease(.754,.88,u),.0017)
        sleeve(k.d,name,delta,shoulder)
