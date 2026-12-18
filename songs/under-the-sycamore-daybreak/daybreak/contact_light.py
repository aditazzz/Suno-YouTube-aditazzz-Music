"""Small motions propagated through the grain bed and the leaf surface."""
from stage import *
import inspect

def feather(action):
    pen=inspect.getclosurevars(action).nonlocals['pen']
    n=337
    u,v,w,h,s=np.random.default_rng(1205).random((5,n))
    dust=cloud('Scuffed sand',n,mat('Sun on fine grit',(.872,.684,.394),.726))
    a=TAU*v
    q=np.c_[np.cos(a),np.sin(a)]@rz(8.79)[:2,:2].T
    xy=[-.304,-.159]+np.c_[.051*np.cos(a),.017*np.sin(a)]@rz(8.79)[:2,:2].T+q*(.007*s[:,None])
    def pose(f):
        info=action(f)
        # The underside of the vane pushes a little air ahead of the quill.
        # Inelastic bounce followed by a quick slide in the direction of travel.
        t=np.maximum(0.,(f-1201-2.2*w-7*u*u)/30)
        vz=.121+.359*h
        flight=2*vz/9.81
        age=np.minimum(flight,t);bounce=np.clip(t-flight,0.,.31*flight)
        z=age*(vz-4.905*age)+bounce*(.31*vz-4.905*bounce)
        slide=(.18+.173*s)*(.235*(1.-np.exp(-t/.235)))
        p=xy+(q+[-.63,.19])*slide[:,None]
        height=pen.alt(*p.T)
        rad=(.00021+.00082*w*w)*ease(0.,.038,t)*ease(.39,.135,t)
        dust(np.c_[p,height+z+rad*.27],rad)
        return dict(info,grain_rise=float(max(z)))
    return pose

def vein(action):
    # Duplicate the evaluated axes, including the baked ripples of the blade.
    from planes import BASE
    tree=D.objects['Veins']
    mat0=emissive('Light carried through the leaf',(1.,.415,.036),6.28)
    branches=[]
    for sp in tree.data.splines:
        p=np.array([tree.matrix_world@pt.co.xyz for pt in sp.points])
        if len(p)<4:continue
        u=np.linspace(0,1,len(p))
        p[:,2]+=.00131*(1-u)+.00014
        dist=np.r_[0.,np.cumsum(norm(np.diff(p,axis=0)).reshape(-1))]
        # The signal runs from the moving sole out along each successive rib.
        y=BASE[1]-p[0,1]
        start=np.interp(y,.319*(1.-ease(2222,2328,np.arange(2222,2329)))[::-1],np.arange(2222,2329)[::-1])
        if dist[-1]<.042:continue
        branches.append((fil('Answering vein',len(p),mat0,.00111),p,u,start+dist*130.))
    assert len(branches)>=7
    lamp=light('Warmth on the midrib','POINT',BASE,0.,(1,.384,.034),.0039)
    path=fil('Wake on the midrib',251,mat0,.00089)
    def pose(f):
        info=action(f);root=np.array(info['midrib'])
        intensity=ease(2236,2240,f)*ease(2333,2309,f)
        lamp.location=root+[0.,0.,.0037]
        lamp.data.energy=float((.00052+.00037*np.cos((f-2240)*.342))*intensity)
        u=np.linspace(0,1,251)
        y=BASE[1]-root[1]+u*.106
        strand(path,BASE+np.c_[0*u,-y,.00518*(1.-.982*y/.443)],intensity*np.sin(u*np.pi)**.7*ease(.438,.346,y))
        for line,p,r,delay in branches:
            wave=f-delay
            envelope=ease(-3,2,wave)*ease(27.,5.,wave)
            strand(line,p,(1.-.74*r)*envelope*intensity)
        return dict(info,veins=len(branches),wake=float(intensity))
    return pose
