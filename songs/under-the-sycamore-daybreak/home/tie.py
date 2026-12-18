"""A finger-sized tie, bound to the free fifth digit of the dressed Rain hand."""
from stage import *

def fifth(h,m,pressed):
    v=vertices(h.data)*np.asarray(h.scale)
    edge=np.empty((len(h.data.edges),2),'i')
    h.data.edges.foreach_get('vertices',edge.ravel())
    # Separate the outermost (short) digit beyond the webbing, then
    # measure along its own sloping axis rather than the palm axis.
    ends=v[:,0]>.0408
    pairs=edge[ends[edge].all(1)]
    adj={}
    for i,j in pairs:
        adj.setdefault(i,[]).append(j);adj.setdefault(j,[]).append(i)
    islands=[]
    while adj:
        stack=[next(iter(adj))];seen=set()
        while stack:
            i=stack.pop()
            if i in seen:continue
            seen.add(i);stack.extend(adj.pop(i,[]))
        if len(seen)>30:islands.append(list(seen))
    hand=max(islands,key=lambda ids:v[ids,1].mean())
    P=v[hand]
    print('Fifth digit',[(len(g),v[g].mean(0).round(5),v[g,0].max()) for g in islands])
    assert P[:,1].mean()>.005 and len(islands)>=4
    edges=edge[np.isin(edge,hand).all(1)]
    def section(normal,cut):
        d=v@normal-cut
        i,j=edges[(d[edges[:,0]]>0)!=(d[edges[:,1]]>0)].T
        return mix(v[i],v[j],(d[i]/(d[i]-d[j]))[:,None])
    x=np.array([1.,0,0])
    axis=unit(section(x,.050).mean(0)-section(x,.043).mean(0))
    target=section(x,.046).mean(0)
    u=unit(np.cross([0.,0.,1.],axis));w=unit(np.cross(axis,u))
    a=np.linspace(0,TAU,96,endpoint=False)
    ray=np.cos(a[:,None])*u+np.sin(a[:,None])*w
    q=section(axis,axis@target)
    center=q.mean(0)
    for _ in range(2):
        bounds=(q-center)@np.stack([u,w]).T
        center+=np.stack([u,w]).T@((bounds.max(0)+bounds.min(0))*.5)
    pad=np.vstack([section(axis,axis@center+k) for k in (-.00148,0,.00148)])
    radius=np.max((pad-center)@ray.T,axis=0)
    radius=.00169+radius
    path=center+ray*radius[:,None]+axis*(.00072*np.sin(a+.55))[:,None]
    carrier=obj('Fifth finger · tie',None,h);carrier.scale=1/np.asarray(h.scale)
    cord('Silk · finger wrap',[path],m,.00151,carrier,True)
    # Two crossing turns with a short returning tail. The cut end has
    # its own free fall, distinct from the tension on the long thread.
    k=10
    outward=ray[k]
    side=unit(np.cross(axis,outward))
    end=path[k]+outward*.00209
    t=np.linspace(-.83*np.pi,2.56*np.pi,127)
    twist=end+.00219*(np.cos(t)[:,None]*axis+np.sin(t)[:,None]*outward)+.00038*t[:,None]*side
    cord('Silk · overhand',[np.vstack([path[k],twist,end])],m,.0015,carrier)
    tail=fil('Tie · free end',41,m,.00149,carrier)
    print('Pinky circumference',sum(np.linalg.norm(np.roll(path,-1,axis=0)-path,axis=1)), 'width',radius.min(),radius.max(), 'centre',center)
    near=hand
    pad_shift=np.median(pressed[near]-vertices(h.data)[near],axis=0)
    def pose(f):
        carrier.location=tuple(pad_shift*ease(6571,6541,f))
        R=np.column_stack([at_world(carrier,b)-at_world(carrier) for b in np.eye(3)])
        # The free tail is carried by the hand, with delayed gravity.
        root=at_world(carrier,end)
        tangent=unit(R@axis+np.array([.45,-.31,-.23]))
        away=unit(R@outward)
        drop=ease(6540,6610,f)
        t=np.linspace(0,1,41)[:,None]
        direction=unit((.61+1.12*t)*tangent+(.86-t*.41)*away+
             (t**1.4)*[.15+.32*np.sin(.19*f)*ease(6640,6610,f),-.52,-3.26])
        path0=root+np.vstack([np.zeros(3),np.cumsum(.000512*direction[1:],axis=0)])
        path0[:,2]=np.maximum(.00152,path0[:,2])
        strand(tail,(path0-root)@R+end,1.-.34*t[:,0]**3)
        return root
    return pose
