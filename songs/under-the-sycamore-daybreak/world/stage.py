from clockwork import BARS,TMP
from dream import *
from light import light,dawn,camera,edge_only
from sand import Dunes,erg,sandmat,mapping,op,blend,Drift
from mathutils import Quaternion
def key(f,keys):
    """C1 interpolation with time-weighted, monotone tangents."""
    a=np.array(keys,float);times=a[:,0];p=a[:,1:]
    slopes=np.diff(p,axis=0)/np.diff(times)[:,None]
    h,k=slopes[:-1],slopes[1:]
    tan=np.vstack([slopes[0],np.where(h*k>0,2*h*k/np.where(abs(h+k)>1e-10,h+k,1.),0.),slopes[-1]])
    i=int(np.clip(np.searchsorted(times,f)-1,0,len(p)-2));dt=times[i+1]-times[i]
    t=np.clip((f-times[i])/dt,0.,1.)
    return mix(p[i],p[i+1],t*t*(3-2*t))+dt*t*(1-t)*((1-t)*tan[i]-t*tan[i+1])
def lens(c,eye,at,mm,stop=4,roll=0):
    aim(c,eye,np.asarray(at),mm,stop)
    if roll:c.rotation_euler.rotate_axis('Z',float(roll))
    c.data.sensor_width=36
def emissive(name,color,brightness):
    m=mat(name,color);b=shade(m)
    b.inputs['Emission Color'].default_value=(*color,1)
    b.inputs['Emission Strength'].default_value=brightness
    m.cycles.emission_sampling='NONE'
    return m
def silk():
    m=mat('Carmine · twisted silk',(.90,.0035,.014),.43,.31)
    shade(m).inputs['Sheen Tint'].default_value=(.91,.061,.065,1)
    return m
def strand(o,p,r=None):
    a=o.data.splines[0].points
    a.foreach_set('co',np.c_[p,np.ones(len(p))].astype('f').ravel())
    if r is not None:a.foreach_set('radius',np.broadcast_to(r,len(p)).astype('f').ravel())
    o.data.update_tag()
def fil(name,n,m,r,par=None):
    return cord(name,[np.zeros((n,3))],m,r,par)
def at_world(o,p=(0,0,0)):
    m=np.array(o.matrix_basis)
    q=m[:3,:3]@p+m[:3,3]
    return q if o.parent is None else at_world(o.parent,q)
def cloud(name,count,m):
    # Eight-sided double pyramids. Occlusion and defocus come from the lens.
    a=np.arange(8)*TAU/8
    form=np.vstack([np.c_[np.sin(a),np.cos(a),a*0],[0,0,1.1],[0,0,-1.1]])
    tri=np.array([(j,(j+1)%8,9) for j in range(8)]+[((j+1)%8,j,8) for j in range(8)])
    o=mesh(name,np.zeros((count*10,3)),(tri+np.arange(count)[:,None,None]*10).reshape(-1,3).tolist(),m)
    o.visible_diffuse=False;o.visible_glossy=False;o.visible_shadow=False
    def set_cloud(p,r):
        update(o,p[:,None,:]+form[None]*np.asarray(r).reshape(-1,1,1))
    return set_cloud
def finger(h,m):
    """Cut the dressed hand across the first free joints. Fit silk around
    the nearest complete finger loop, in its own moving coordinates."""
    V=vertices(h.data);E=np.empty((len(h.data.edges),2),'i')
    h.data.edges.foreach_get('vertices',E.ravel())
    x=V[:,0]
    # Connected components distal to the knuckles separate the four fingers.
    best=None
    for x0 in np.linspace(.086,.135,26):
        use=x>x0;edges=E[use[E].all(1)]
        adj={}
        for i,j in edges:
            adj.setdefault(i,[]).append(j);adj.setdefault(j,[]).append(i)
        islands=[]
        while adj:
            stack=[next(iter(adj))];seen=set()
            while stack:
                a=stack.pop()
                if a in seen:continue
                seen.add(a);stack.extend(adj.pop(a,[]))
            if len(seen)>15:islands.append(list(seen))
        rings=[]
        for group in islands:
            hit=np.isin(E,group)
            ij=E[hit.any(1)&~hit.all(1)]
            if len(ij)<6:continue
            a,b=V[ij[:,0]],V[ij[:,1]]
            q=mix(a,b,((x0-a[:,0])/(b[:,0]-a[:,0]))[:,None])
            if x[group].max()-x0<.009:continue
            q=q*np.array(h.scale)
            if np.ptp(q[:,1])<.003 or np.ptp(q[:,1])>.017:continue
            rings.append(q)
        if rings:
            # Prefer a separate foreground finger with room for the knot.
            score=abs(4-len(rings))*2+abs(x0-.114)
            if best is None or score<best[0]:best=(score,min(rings,key=lambda q:(q@np.array(h.matrix_basis.to_3x3())[1]).mean()))
    if best is None:raise RuntimeError('No free finger on Rain')
    q=best[1];cen=(q.min(0)+q.max(0))*.5
    a=np.linspace(0,TAU,81)
    d=np.stack([0*a,np.cos(a),np.sin(a)],1)
    radial=np.max((q-cen)@d.T,axis=0)
    path=cen+d*(radial[:,None]+.00104)
    holder=obj('Scale-free knot',None,h);holder.scale=1/np.array(h.scale)
    cord('Silk · loop',[path],m,.00118,holder,True)
    k=np.argmin(path@np.array(h.matrix_basis.to_3x3())[1])
    end=path[k];sphere('Silk · double knot',end,(.0028,.0024,.0026),m,holder,16)
    cord('Cut end',[catmull([end,end+[-.004,-.002,.002],end+[-.009,-.003,.0025]])],m,.001,holder)
    print('Fitted knot',cen,'radius',radial.min(),radial.max())
    return lambda:at_world(holder,end)
def ground_sample():
    p=vertices(D.objects['Blown sand bed'].data).reshape(-1,736,3)
    def height(x,y):
        x=np.asarray(x);y=np.asarray(y)
        u=np.interp(x,p[0,:,0],np.arange(p.shape[1]));v=np.interp(y,p[:,0,1],np.arange(len(p)))
        i=np.clip(np.int32(u),0,p.shape[1]-2);j=np.clip(np.int32(v),0,len(p)-2)
        z=p[:,:,2]
        return mix(mix(z[j,i],z[j,i+1],u-i),mix(z[j+1,i],z[j+1,i+1],u-i),v-j)
    return height
def fix_nave():
    # Centre each arch on the two springers. Complete the missing east pier.
    for o in list(scene().objects):
        if o.name.startswith('Voussoir'):o.location.x+=.165
    m=D.objects['Worn pier'].data.materials[0]
    for j in range(8):
        block('Last pier',[(x,y,z) for z in (.168*j,.168*(j+1)-.005) for x,y in ((8.12,1.46),(8.54,1.46),(8.54,1.9),(8.12,1.90))],m)
    # The half arch is buried in a wall, with rough coping around it.
    for i in range(-10,12):
        x=.72*i
        if abs(x)<1.04:continue
        for k in range(1+(abs(i)*7%3)):
            block('East wall',[(u,v,z) for z in (k*.199-.052,k*.199+.142) for u,v in ((x-.358,1.53),(x+.356,1.53),(x+.356,1.87),(x-.358,1.87))],m)
def load_walk():
    with np.load(Path(__file__).resolve().parent/'retime.npz') as data:return dict(data)
