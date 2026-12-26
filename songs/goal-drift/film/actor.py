"""A living wire: body tube + a gown and hair woven from fine strands. One mesh each, fixed topology, so any frame can be set."""
import bpy,math,numpy as np
from wire import *
def frames(P):
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; U=np.zeros_like(P); u=np.cross(T[0],[0,1,0]); 
    if np.linalg.norm(u)<1e-3: u=np.array([1.,0,0])
    for i in range(len(P)):
        u=u-T[i]*np.dot(u,T[i]); u/=np.linalg.norm(u)+1e-9; U[i]=u
    return U,np.cross(T,U)
class Tubes:
    """many tubes in one mesh. set([(points, radius or radii), ...]) every frame with the same counts"""
    def __init__(s,name,counts,mat,sides=8):
        s.k=sides; s.counts=counts; F=[]; b=0
        for n in counts:
            for i in range(n-1):
                for j in range(sides): F.append((b+i*sides+j,b+i*sides+(j+1)%sides,b+(i+1)*sides+(j+1)%sides,b+(i+1)*sides+j))
            F.append(tuple(b+j for j in range(sides))[::-1]); F.append(tuple(b+(n-1)*sides+j for j in range(sides))); b+=n*sides
        me=bpy.data.meshes.new(name); me.from_pydata(np.zeros((b,3)).tolist(),[],F); me.polygons.foreach_set('use_smooth',[len(f)==4 for f in F]); me.materials.append(mat); s.me=me; s.o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(s.o)
        a=np.arange(sides)*2*math.pi/sides; s.c,s.s_=np.cos(a),np.sin(a)
    def set(s,items):
        V=[]
        for P,r in items:
            P=np.asarray(P,float); U,W=frames(P); r=np.broadcast_to(np.asarray(r,float),(len(P),)); V.append((P[:,None]+(U[:,None]*s.c[None,:,None]+W[:,None]*s.s_[None,:,None])*r[:,None,None]).reshape(-1,3))
        s.me.vertices.foreach_set('co',np.concatenate(V).ravel()); s.me.update()
FI=lambda f:int(f*(N-1))
class Actor:
    RINGS=15; RIB=26; HAIR=20
    def __init__(s,name,mat,fine,r=.066,dress=True,hair=True):
        s.r=r; s.body=Tubes(name,[N],mat,12); s.dress=Tubes(name+'_gown',[49]*s.RINGS+[30]*s.RIB,fine,5) if dress else None; s.hair=Tubes(name+'_hair',[34]*s.HAIR,fine,5) if hair else None
        s.rng=np.random.RandomState(abs(hash(name))%9999 if False else sum(map(ord,name))); s.hj=s.rng.uniform(-1,1,(s.HAIR,3))
    def pose(s,P,dep,loc,flip=1,yaw=0,sc=1.,gown=1.,hair=1.,t=0.,wind=.0,fr=.011,grow=None):
        """P,dep from mix(). gown/hair 0..1 = how much is woven. t = seconds, for breathing threads. returns chest and head points"""
        c,sn=math.cos(yaw),math.sin(yaw); loc=np.asarray(loc,float)
        def W(x,y,z): x=np.asarray(x)*flip*sc; y=np.asarray(y)*sc*flip; z=np.asarray(z)*sc; return np.stack(np.broadcast_arrays(x*c-y*sn,x*sn+y*c,z),-1)+loc+[0,0,s.r*sc]
        B=W(P[:,0],dep,P[:,1]); r=np.full(N,s.r*sc); e=np.linspace(0,1,6); r[:6]*=np.sqrt(np.clip(1-(1-e)**2,.04,1)); r[-6:]*=np.sqrt(np.clip(1-e**2,.04,1)); s.body.set([(B,r)])
        if grow is not None: pass
        fa,fb,ba,bb=.415,.565,.90,.70   # skirt: front edge going down, back edge going up (as a fraction of the wire)
        if s.dress:
            it=[]; ph=np.linspace(0,2*math.pi,49); g=max(gown,1e-3)
            def ell(u,a):   # u 0 waist..1 hem; a = angle
                f=P[FI(fa+(fb-fa)*u)]; b=P[FI(ba+(bb-ba)*u)]; m=(f+b)/2; h=(f-b)/2; dpt=(.10+.62*u**1.2)*min(1,gown*1.4)
                w=.028*u*np.sin(a*7+u*3+t*1.1); return m[0]+h[0]*np.cos(a)*(1+w),dpt*np.sin(a)*(1+w*2),m[1]+h[1]*np.cos(a)
            for i in range(s.RINGS):
                u=(i+.6)/s.RINGS; k=np.clip((g*1.25-u)*6,0,1); a=ph*(k if k>0 else 1e-3); x,y,z=ell(u,a); it.append((W(x,y,z),fr*sc*(k*.9+.02)))
            for i in range(s.RIB):
                a0=2*math.pi*(i+.5)/s.RIB; u=np.linspace(0,1,30)*np.clip(g*1.1,.01,1); q=[ell(v,a0+.55*math.sin(v*2.2+i)*(1 if i%2 else -1)) for v in u]; x,y,z=np.array(q).T; it.append((W(x,y,z),fr*sc*(1 if g>.02 else .02)))
            s.dress.set(it)
        if s.hair:
            it=[]; hd=P[FI(.165):FI(.30)]; hc=hd.mean(0); hi=np.argmax(hd[:,1]); 
            for i in range(s.HAIR):
                j=s.hj[i]; p0=P[FI(.16+.085*(i/s.HAIR))]; v=np.linspace(0,1,34); L=(1.55+.45*j[0])*hair; back=-(.16+.20*(i/s.HAIR)); 
                x=p0[0]+back*np.sin(v*1.5)*1.5*hair-(wind*.9)*v**1.6*L-.05*np.sin(v*5+j[1]*3+t*1.3)*v*hair; z=p0[1]+.10*np.sin(v*3.0)*hair-L*v**1.25*(1-.28*wind); y=j[2]*.30*np.sin(v*2.2)*hair+.03*np.sin(v*7+j[0]*5+t)*v
                it.append((W(x,y,z),fr*sc*1.05*(1-.55*v)*(1 if hair>.02 else .02)))
            s.hair.set(it)
        s.handp=W(P[0,0],dep[0],P[0,1]); return W(*[np.array(q) for q in (P[-10,0],0.,P[-10,1])]),W(np.array(hc[0]),np.array(0.),np.array(hc[1])) if s.hair else None
