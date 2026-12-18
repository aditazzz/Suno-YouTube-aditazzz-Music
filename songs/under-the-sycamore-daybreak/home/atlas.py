"""One ink drawing for the planet's geodesics, one for the tributary scales."""
from clockwork import *
import cv2,numpy as np
from scipy.interpolate import CubicSpline
def draw(world):
    rng=np.random.default_rng(9421 if world else 284456)
    S=4096 if world else 2048
    im=np.zeros((S,S),np.uint8)
    def path(stops,width,level=255):
        t=np.linspace(0,1,118)
        p=CubicSpline(np.linspace(0,1,len(stops)),stops)(t)
        w=np.gradient(p,axis=0)
        lateral=np.stack([-w[:,1],w[:,0]],1)/np.maximum(np.linalg.norm(w,axis=1)[:,None],1e-8)
        shift=np.zeros_like(t)
        for k in (3,7,19,43):
            shift+=rng.uniform(.028,.072)/k*np.sin(t*k*6.28+rng.uniform(-3,3))
        p+=lateral*(np.linalg.norm(p[-1]-p[0])*shift*np.sin(np.pi*t))[:,None]
        pts=np.int32((.5+p*[.5,-.5])*S)
        for j in range(4):
            cv2.polylines(im,[pts[29*j:29*j+31]],False,int(level),max(1,round(width*(1-.18*j))),cv2.LINE_AA)
        for k in rng.integers(2,115,7):
            v=pts[k].astype(float)+rng.normal(size=2)*width*1.2
            cv2.circle(im,np.int32(v),max(1,int(width*.4*rng.random())),255,-1,cv2.LINE_AA)
        return p
    def spray(base,tip,w,depth):
        v=tip-base;side=np.array([-v[1],v[0]])
        p=path([base,base+v*.37+side*rng.uniform(-.17,.15),base+v*.74+side*rng.uniform(-.12,.10),tip],w,rng.integers(178,256))
        if depth:
            for i,k in enumerate((32,59,81,101)):
                ray=(v*rng.uniform(.19,.48)+side*(-1)**i*rng.uniform(.12,.33))
                spray(p[k],p[k]+ray,w*.48,depth-1)
    if world:
        trunks=[path([[.0,-.18],[.012,-.074],[0,0],[-.017,.085],[.031,.176],[.046,.251],[.012,.36]],13)]
        for j in range(9):
            offset=rng.normal(0,.014,(7,2))
            trunks.append(path(np.array([[0,-.18],[.012,-.074],[0,0],[-.017,.085],[.031,.176],[.046,.251],[.012,.36]])+offset,3))
        for sg in [-1,1]:
            for j in range(10):
                u=(j+rng.random())/10
                spray(trunks[j][int(46+67*u)],np.array([sg*(.68-.59*u)*rng.uniform(.72,1),.013+.55*u+rng.uniform(-.054,.058)]),9.-3*u,3)
            for j in range(9):
                u=(j+rng.random())/9
                spray(trunks[j][rng.integers(0,23)],np.array([sg*(.68-.65*u),-.21-u*.36+rng.uniform(-.09,.09)]),6.8,3)
    else:
        for a in np.arange(15)*np.pi*2/15:
            v=np.array([np.cos(a),np.sin(a)])
            spray(v*.002,v*rng.uniform(.48,.94),4.1,3)
    # Local routes linking the fine terminals, dimmer than the main paths.
    for j in range(255):
        p=rng.uniform(-.88,.88,2)
        q=p+rng.uniform(-.19,.19,2)
        path([p,p*.62+q*.38+rng.uniform(-.05,.05,2),q],1,rng.integers(17,48))
    # Do not carry rectangular texture edges around the limb.
    v=np.linspace(-1,1,S,dtype='f')**2
    fade=np.clip((.99-v[:,None]-v[None,:])*7,0,1)
    cv2.imwrite(str(TMP/('world.png' if world else 'roads.png')),np.uint8(im*fade))
if __name__=='__main__':
    draw(True);draw(False)
