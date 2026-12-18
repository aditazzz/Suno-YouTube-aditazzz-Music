"""Camera and lead continue down the path through a single stopped sculpture."""
from v3_parade import *

def timing(f):
    g=min(f,2270)
    k=seg(g,2207,2270)
    p=seg(f,2270,2339)
    # The lens continues its journey on the rest. The oasis has just one time coordinate.
    return g,phase(g),k,p
def position(f):
    g,t,k,p=timing(f)
    gain=.67+.33*k
    if not p:
        return 247+248*k+38*sin(pi*k),851+103*k+12*cos(2*t-.5),gain*612
    # Vanishing point just in front of the sun. One 496-unit step per beat on the ground.
    scale=1/(1+1.21*p)
    return 111+384*scale-80*p,595+(359+12*cos(2*t-.5))*scale,612*scale
def camera(f,layer):
    g,t,k,p=timing(f)
    z=(.69+.31*k)/(1-layer*.085*p)
    x=584+265*k-75*p*layer-86*(layer-1)*(1-k)
    y=570+33*k+7*cos(2*t-.77)
    return x,y,z
def project(f,x,y,level):
    a,b,z=camera(f,level)
    return complex(a+(x-849)*z,b+(y-603)*z),z

@platecache
def bead(i):
    # Suspended drops as tiny lenses. A gold horizon and one reflected sun.
    with at(0,0,1,19-i*14):
        p='M-1.1 -.07 C-.93 -.68 -.5 -.93 .21 -.87 C1.05 -.79 1.12 .02 .8 .46 C.22 1.19 -.61 .76 -1.1 -.07Z'
        whole(p,grad(-.2,-.91,.32,.89,[0xfffff9cf,0xff76eded,0xff36b6cb,0xff3d6899,0xff70eae0],[0,.23,.55,.78,1]),.102,0xff316285)
        with at():
            cut(p)
            show('M-1.31 -.13 Q.19 -.52 1 .15 Q0 0 -1.4 .13Z',0xc2ffe9a6)
            dot(-.41,-.41,.18,0xfff9ffdf)
            dot(-.09,-.48,.072,0xfffff6ad)
            pen('M.77 .21 Q.63 .62 .09 .56',.14,0xffafffdc)
def drop_line(f,source):
    g,t,k,p=timing(f)
    # Ballistic jets leave the well rim. The particles have no simulation clock after 2270.
    r=rng(384)
    for j in range(39):
        u=(j/39+(t-phase(2270))/(3*pi))%1
        a=r.uniform(158,664);b=r.uniform(48,138);c=r.uniform(326,656)
        level=1.66+(3+.3*cos(j*4.72))*u
        pt=source+complex(-u*a,-4*b*u*(1-u)+c*u*u)
        q,z=project(f,*xy(pt),level)
        size=(3+r.uniform(2.3,23.1)*u*u+9*int(j%6==0))*z*(.63+.61*u)*ease(k,.26,.91)
        if size<.9:continue
        with at(*xy(q),size,26-73*u):bead(j%3)
        if j%6==0:
            wash(q.real,q.imag,2*size,2*size,0x45fffcd7)
            star(q.real-size*.55,q.imag-size*.46,.62*size,SUN)
from types import FunctionType, SimpleNamespace
lifts=FunctionType(cast.old.roots.__code__,dict(cast.old.roots.__globals__,oval=lambda *a,**k:None))
leap=FunctionType(cast.palm.__code__,dict(cast.palm.__globals__,old=SimpleNamespace(roots=lifts)),'leap',cast.palm.__defaults__)
def held(f):
    g,t,k,p=timing(f)
    d=(g-2207)/30;distance=d*1062-35*p
    # Sun, birds and remote trees are far enough to slip by only a few points.
    day(d*2,t,distance,.16+.37*k)
    fn=horizon(827-52*k-11*p+10*cos(2*t-.75),distance,-.035,.77)
    beyond(distance,t,fn,False,.92)
    sand(fn,distance)
    eddies(fn,1.28*distance-81*p)
    light_motes(d,t)
    # Different distances within the stopped world. Ground shadows stay behind.
    springs=ease(g,2263,2270)
    marks=[(726,904,1.21,1.09),(1834,826,1.14,.94),(1115,889,1.01,1.06),
           (1395,939,.508,1.21),(1812,1040,1.62,1.63)]
    levels=[t-.04,t-1.8,t-.72,t-1.02,t-.36]
    here=[]
    for j,((x,y,s,l),u) in enumerate(zip(marks,levels)):
        height=(100,67,129,205,95)[j]*springs
        x+=(1-k)*((104,435,296,326,712)[j]+66*sin(4*k))
        loc,z=project(f,x,y,l)
        r=z*s
        shadow(*xy(loc),r*[638,638,471,647,440][j],.87 if j<2 or j==3 else 1.51)
        spray(*xy(loc),1.48*r,u,False,1.6+springs*1.2)
        impact(*xy(loc),1.38*r,u,False,1.48)
        here.append((loc-z*height*1j,r,u))
    airborne=leap if springs>.1 else cast.palm
    hooks=[]
    for j in (0,1):
        q,r,u=here[j]
        with at(*xy(q),r):
            hooks.append(q+r*airborne(u))
    # On the last leap the weight of each lantern carries it out to the right.
    a,b=hooks
    c=.5*(a+b)+1j*(153+55*sin(2*t-.33))
    pen(quad(*xy(a),*xy(c),*xy(b)),9,KEY)
    pen(quad(*xy(a),*xy(c),*xy(b)),3,LIT)
    for j in range(7):
        w=(j+1)/8
        pos=mix(mix(a,c,w),mix(c,b,w),w)
        q=mix(-14+37*sin(t-.5*j),-57+7*cos(j*.9),springs)
        cast.glass(*xy(pos),(1.17+.33*sin(pi*w))*camera(f,1)[2],q,t,j)
    q,r,u=here[2]
    with at(*xy(q),r,-5*springs):cast.camel(u)
    q,r,u=here[3]
    with at(*xy(q),r,12*springs):airborne(u,1,True)
    x,y,h=position(f)
    shadow(x,y,h,.94)
    actor(f,x,y,h)
    if g<2270:impact(x+38,y,h/410,phase(f))
    # The lens slips past the slopping well, looking through the beads at the small hat.
    q,r,u=here[4]
    with at(*xy(q),-r,0,r):cast.well(u)
    source=complex(1812+(1-k)*(712+66*sin(4*k)),1040-95*springs)+1.62*complex(-141,-195-37*sin(u)**2)
    drop_line(f,source)
    front(d*2.21-.29*p)
    brush(g,2221,False,-114,.95,151)
