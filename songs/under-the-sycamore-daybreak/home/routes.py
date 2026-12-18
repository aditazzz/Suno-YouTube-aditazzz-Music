"""Intermediate branches from the courtyard to the satellite atlas.
Each span has its own dendritic structure. Rivulets leave a parent at
different heights, and get narrower as they approach the desert floor."""
from clockwork import *
import numpy as np,cv2

def drainage(index):
    N=4096
    rng=np.random.default_rng(34199+index)
    field=np.zeros((N,N),np.uint8)
    def twig(p,v,r,depth,strength):
        length=np.linalg.norm(v)
        normal=np.array([-v[1],v[0]])
        t=np.linspace(0,1,max(15,int(length*830)))
        drift=np.zeros_like(t)
        for j in [2,5,12,31,72]:
            drift+=np.sin(t*j*np.pi+rng.uniform(-np.pi,np.pi))*rng.uniform(.08,.25)/j
        path=p+t[:,None]*v+(drift*np.sin(t*np.pi)**.61)[:,None]*normal
        pts=np.int32(N*8+path*[N*8,-N*8])
        for seg in np.array_split(np.arange(len(t)),min(19,len(t)//3)):
            cv2.polylines(field,[pts[seg[0]:seg[-1]+2]],False,int(np.clip(strength*rng.uniform(.59,1.018),0,255)),max(1,round(r*(1-.49*t[seg[0]]))),cv2.LINE_AA,4)
        sites=rng.integers(0,len(t),max(1,int(length*105)))
        for i in sites:
            for _ in range(rng.integers(1,6)):
                xy=np.int32(pts[i]/16+rng.normal(0,3.2,2))
                cv2.circle(field,xy,int(rng.choice([0,0,1,1,2])),int(rng.integers(115,256)),-1,cv2.LINE_AA)
        if depth:
            for j in range(5):
                s=rng.uniform(.094,.978)
                tangent=v*rng.uniform(.01,.372)+normal*rng.uniform(.101,.383)*(-1)**j
                twig(path[int(s*(len(t)-1))],tangent,r*.61,depth-1,strength*rng.uniform(.69,.988))
        return path
    # Two sides of a continuous meandering stem, then rooted tributaries.
    phi=[0,0,1.14,2.8,1.786][index]
    for sign in (-1,1):
        a=phi+rng.uniform(-.24,.24)
        v=sign*np.array([np.cos(a),np.sin(a)])
        line=twig(np.zeros(2),v*.935,3,4,242)
        sign0=1 if sign<0 else -1
        for j in range(6):
            theta=a+sign0*(-1)**j*rng.uniform(.55,1.63)
            start=line[int(len(line)*rng.uniform(.009,.24))]
            twig(start,sign*np.array([np.cos(theta),np.sin(theta)])*rng.uniform(.44,.91),2.05,3,211)
    u=np.linspace(-1,1,N,dtype='f')**2
    field=np.uint8(field*np.clip((.994-u[:,None]-u[None,:])*7,0,1))
    cv2.imwrite(str(TMP/f'r21/drain{index}.png'),field)
if __name__=='__main__':
    for j in [2,3,4]:drainage(j)
