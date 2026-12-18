"""One camera model for the ride and for screen-space clearance checks."""
from clockwork import *
from motion import unit,ease,rz,mix,TAU,norm
import numpy as np
from functools import lru_cache
def key(f,keys):
    """C1 interpolation with time-weighted, monotone tangents."""
    a=np.array(keys,float);times=a[:,0];p=a[:,1:]
    slopes=np.diff(p,axis=0)/np.diff(times)[:,None]
    h,k=slopes[:-1],slopes[1:]
    tan=np.vstack([slopes[0],np.where(h*k>0,2*h*k/np.where(abs(h+k)>1e-10,h+k,1.),0.),slopes[-1]])
    i=int(np.clip(np.searchsorted(times,f)-1,0,len(p)-2));dt=times[i+1]-times[i]
    t=np.clip((f-times[i])/dt,0.,1.)
    return mix(p[i],p[i+1],t*t*(3-2*t))+dt*t*(1-t)*((1-t)*tan[i]-t*tan[i+1])
def distance(f):
    return float(key(f,[(1558,3.4),(1589,4.13),(1612,8.1),(1632,17),
      (1706,52),(1780,90),(1854,129),(1927,168),(2001,210),(2075,246),(2148,284),(2175,299),(2203,315.4),(2222,326.57)])[0])
def track(s):
    s=np.asarray(s);k=np.array([-70,-32,0,15,34,52,74,90,110,129,150,168,187,210,230,246,268,285,316,360.])
    pts=np.array([[-1,0],[0,0],[0,0],[1,0],[7,-12],[-1,-17],[-12,-10],[0,-8],[13,-15],[4,-8],[-6,-31],[-2,-37],[12,-35],[10,-18],[-4,-13],[-9,-7],[1,5],[8,21],[7,30],[0,36.]])
    # Unequal-time cubic tangents, including vertical freefalls.
    d=np.gradient(pts,k,axis=0)
    i=np.clip(np.searchsorted(k,s)-1,0,len(k)-2);dt=k[i+1]-k[i]
    u=((s-k[i])/dt)[...,None]
    p=mix(pts[i],pts[i+1],u*u*(3-2*u))+dt[...,None]*u*(1-u)*((1-u)*d[i]-u*d[i+1])
    return np.stack([p[...,0],s,p[...,1]],-1)
def frame(s):
    F=unit(track(s+.1)-track(s-.1));X=unit(np.cross(F,[0,0,1.]));Z=np.cross(X,F)
    return X,F,Z
def along(s,x,z):
    X,F,Z=frame(s)
    return track(s)+X*np.asarray(x)[...,None]+Z*np.asarray(z)[...,None]
def bank(f):
    return key(f,[(1558,0),(1632,-.31),(1669,.13),(1706,.53),(1743,.16),(1780,-.48),
                (1816,-.14),(1854,.60),(1890,.33),(1927,-.47),(1964,-.12),(2001,.54),(2038,.11),
                (2075,-.38),(2111,-.17),(2148,.28),(2160,.37),(2199,-.41),(2222,.093)])[0]
def view(f,s,angle,charge,pov):
        X,F,Z=frame(s)
        crane=ease(1841,1871,f)*ease(1937,1891,f)
        side=1.09*np.sin(.028*f)+1.27*pov-.76*crane
        back=4.39-1.05*pov+1.63*crane
        eye=track(s)-back*F+X*side+Z*(1.79-.41*pov+1.79*crane)
        target=track(s)+F*(2.21+.96*pov)+X*(.712*pov-.064*side)+Z*(.148-.37*pov-.74*crane)
        # Ease from the last sole impression into a moving, banked chase lens.
        portal=key(f,[(1558,0,-3.67,.08),(1573,.086,-2.71,.173),(1589,.106,-1.32,.261),(1600,.29,.521,.428),(1611,.13,2.97,.973)])
        eye=mix(portal,eye,charge);target=mix(np.array([0.,1.03,.053]),target,charge)
        # Frame relative to the local up vector even during the deep dive.
        axis=unit(target-eye)
        right=unit(np.cross(axis,mix(np.array([0.,0,1]),Z,charge)))
        up=unit(np.cross(right,axis))
        rot=np.column_stack([right,up,-axis])@rz(angle*.55*charge)
        return eye,rot,portal

def taper(f,dist):
    # As the high fork dives back into the road, let its light recede
    # before the camera passes through it. Keep this one bank clear.
    fall=3.1*ease(1971,1981,f)*ease(1997,1989,f)
    return ease(1.46+fall,3.05+fall,dist)

def print_rim(f):
    a=(TAU/184)*np.arange(184)
    z=-.924*np.cos(a)
    x=np.interp(z,[-.924,-.825,-.441,-.103,.244,.538,.817,.924],[0,.216,.286,.263,.361,.327,.215,0])*np.sign(np.sin(a))
    shape=np.stack([x,np.zeros_like(x),z],1)
    k=ease(1565,1595,f);s=ease(1559,1575,f)
    return shape,shape*[.006+.996*s+4.9*k,1,.007+s+1.49*k],ease(1581,1576,f)

@lru_cache(None)
def road_lines():
    # Same knots, heights, widths and forks as Cavern. Clip near-camera
    # segments before projection and include the bevel of each visible cord.
    y=np.linspace(.019,327,1768)
    items=[('Spun gold',along(y,0.,-2.61*ease(2.72,.01,y)**2-.007),.031)]
    for k in (63,132,173,232):
        t=np.linspace(0,1,142)
        side=k in (63,232)
        line=along(k+t*29,(-1 if side else 1)*2.89*np.sin(t*np.pi),(.78 if side else 1.67)*np.sin(t*np.pi*2)**2)
        items.append(('Fork',line,.016))
    return items

@lru_cache(600)
def projected(f):
    s=distance(f);angle=float(bank(f));charge=ease(1571,1611,f)
    pov=ease(1706,1753,f)*ease(1862,1818,f)+.81*ease(2001,2046,f)*ease(2148,2116,f)
    eye,rot,_=view(f,s,angle,charge,pov)
    focal=1920*(26.-5.1*charge-1.5*pov)/36
    rect=[]
    paths=road_lines()
    if f<1581:
        _,rim,width=print_rim(f)
        rim[:,1]=.094-.049*np.exp(-(.078/.022)**2)-.014
        paths=paths+[('Footprint',np.vstack([rim,rim[:1]]),.011*width)]
    for name,p,r in paths:
        rel=p-eye;cam=rel@rot;z=-cam[:,2]
        xy=cam[:,:2]*[focal,-focal]/np.maximum(z[:,None],.01)+[960,540]
        radius=1.4*focal*r/np.maximum(.01,z)+4
        if name=='Fork':radius*=taper(f,norm(rel).ravel())
        lo=xy-radius[:,None];hi=xy+radius[:,None]
        mn=np.minimum(lo[:-1],lo[1:]);mx=np.maximum(hi[:-1],hi[1:])
        ok=(mx[:,0]>=0)&(mn[:,0]<=1920)&(mx[:,1]>=600)&(mn[:,1]<=1080)&(np.minimum(z[1:],z[:-1])>.035)&(np.maximum(radius[1:],radius[:-1])>0)&(np.minimum(z[1:],z[:-1])<12.)
        rect.extend([[name,*row] for row in np.c_[np.floor(mn[ok]),np.ceil(mx[ok])].astype(int).tolist()])
    return rect

# These short runs on the sides of individual roots pass through the
# caption corners as we bank. Let the sap recede under the bark there.
# Values are (root, first frame, last frame, first knot, last knot).
# No screen mask on the rider or on the centreline of the ride.
GROOVES=[
    (4,1653,1660,80,90),(10,1676,1679,63,66),
    (15,1700,1711,57,71),(18,1705,1711,29,40),(21,1713,1717,11,20),
    (23,1730,1735,33,42),(18,1732,1745,86,91),(20,1741,1744,76,81),
    (26,1772,1792,49,82),(31,1773,1784,12,28),
    (31,1814,1817,70,77),(34,1816,1817,47,50),(39,1816,1824,5,13),
    (36,1830,1831,49,52),(46,1878,1880,28,34),(46,1911,1914,91,91),
    (49,1919,1928,71,93),(54,1921,1928,26,41),(51,1934,1936,78,81),
    (54,1946,1958,80,92),(57,1952,1958,61,74),(62,1955,1958,10,32),
    (60,1971,1973,54,57),(68,1984,1993,8,14),(65,1988,1988,36,36),
    (68,2014,2024,51,60),(70,2020,2053,42,84),(73,2037,2040,34,47),
    (76,2050,2061,24,37),(83,2061,2083,6,11),(73,2065,2066,92,92),
    (81,2098,2102,45,55),(78,2100,2108,77,92),(86,2114,2123,32,43),
    (91,2128,2129,8,9),(85,2137,2141,69,75)]
def sap_windows():
    return {i for _,a,b,_,_ in GROOVES for i in range(a-5,b+6)}

def sap_radii(f,sizes):
    radii={}
    for j,a,b,start,end in GROOVES:
        if f<=a-6 or f>=b+6:continue
        t=np.arange(sizes[j])
        wall=ease(start-9,start-2,t)*ease(end+10,end+3,t)
        alpha=ease(a-6,a-1,f)*ease(b+6,b+1,f)
        radii[j]=radii.get(j,1.)*(1.-alpha*wall)
    return radii
