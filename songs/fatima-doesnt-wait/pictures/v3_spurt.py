"""Three missed steps. The leader walks on one clock, her company on another."""
from v3_parade import *
from v3_actor import PERIOD
from types import FunctionType
import v3_gait

def jolt(g,hit):
    a=g-hit
    return kf(a,-3,0,-2,.12,-1,.48,0,1,1,.67,3,-.42,5,.16,8,0)

def airborne(kind,x,y,r,tilt,t,fast=True):
    # Rotate about the weight-bearing toe, and clear the tilted ground on the leap.
    with at(x,y,r,tilt):
        if not fast:
            if kind in ('palm','baby'):return complex(x,y)+r*rotate(tilt)*cast.palm(t,1,kind=='baby')
            return getattr(cast,kind)(t)
        if kind in ('palm','baby'):return complex(x,y)+r*rotate(tilt)*high_tree(t,1,kind=='baby')
        if kind=='well':well(t)
        elif kind=='tent':tent(t)
        else:camel(t)

def root(t,bob):
    from hero_oasis import root_arm
    for side in [1,-1]:
        a=t+(0 if side>0 else pi)
        swing=cos(a)
        kick=(.5+.5*sin(a))**1.47
        start=complex(10*side,-145+bob)
        knee=complex(-31+87*swing-47*kick,-95+bob*.35-49*kick)
        toe=complex(156*swing+9,-13-73*kick)
        root_arm(start,knee,toe,7-13*kick,side==1)
    for j in range(6):
        k=sin(t-.3*j)
        q=bez(-23+j*8,-149+bob,-19+13*j,-119+bob,27*k+13*j,-109,103+64*k,-71-13*j+9*cos(t+j))
        cutline(q,5,KEY)
        with at(-2,-1):cutline(q,2.1,0xffec9f65)
def long_leg(x,y,t,l,side,ink,color,shoe):
    v=t+pi*side
    heel=complex(x+l*.92*cos(v),-9-67*(.5+.5*sin(v))**1.4)
    knee=complex(x+l*.51*cos(v)-l*(.44+.17*sin(v)),.5*y-23-26*sin(v))
    p=curve(complex(x,y),complex(x-21,y+31),knee-22j,knee,knee+23j,heel-22-29j,heel)
    pen(p,18,ink);pen(p,11,color)
    with at(*xy(heel),1,-13-23*sin(v)):
        whole('M-15 -7 Q-39 -13 -51 4 Q-53 7 -42 8 L11 6 10 -9Z',shoe,4,ink)
        nib(-34,3,1,2,3,LIT)
def gallop(t,front):
    a=t-(0 if front else 1.72)
    swing=cos(a);fly=(.5+.5*sin(a))**1.64
    return complex(87*swing-18*front,-4-82*fly),rotate(-5-26*sin(a))

def sub(fn,**values):
    return FunctionType(fn.__code__,dict(fn.__globals__,**values),fn.__name__,fn.__defaults__)
high_tree=sub(cast.palm,old=SimpleNamespace(roots=root))
well=sub(cast.well,runner_leg=long_leg)
tent=sub(cast.tent,runner_leg=long_leg)
def camel(t):
    old=v3_gait.toe
    v3_gait.toe=gallop
    try:cast.camel(t)
    finally:v3_gait.toe=old

def rattle(g,a,pa,pb,px,py,t):
    k=jolt(g,1611)
    la=airborne('palm',pa.real-13*k,pa.imag-79*abs(k),1.18,11*k,t+1.09*k,False)
    lb=airborne('palm',pb.real+26*k,pb.imag-107*abs(k),1.19,7*k,t+1.17+1.23*k,False)
    airborne('tent',px+23*k,py-93*abs(k),.837,-14*k,t+.87+1.04*k,False)
    if k>.1:
        impact(pa.real+51,pa.imag,1.62,1.38*k,False,1.28)
        impact(px,py,1.43,1.66*k,False,1.53)
    tension=76*(1-ease(a,.04,.32))-47*sin(pi*ease(a,.17,.5))-214*k-171*max(-k,0)
    cast.garland(la,lb,t+.97*k,88,1.28,1,6,tension)

def stumble(g,x,z,fn):
    k=jolt(g,1943)
    if not k:return caravan(g,x,z,fn)
    t=phase(g);points={}
    for j,(kind,off,size,delay,h) in enumerate(TRAIN):
        sx=x+z*off-45*z*k-53*abs(k)**.37*(kind=='well')
        floor=fn(sx)
        a=degrees(atan2(fn(sx+25)-fn(sx-25),50))
        if not -505*z<sx<1920+398*z and j not in (1,4,6):continue
        u=t-.61*j+.28*delay+1.33*k
        jump=(63+22*sin(j*.83))*abs(k)
        shadow(sx,floor,h*z,.72 if kind=='palm' else 1.42)
        spray(sx+z*83,floor-3,z,u,False,1+1.6*abs(k))
        impact(sx+z*42,floor-5,z*1.35,u,False,1+1.3*abs(k))
        dy=-(jump+15*abs(k))*z
        points[j]=airborne(kind,sx,floor+dy,z*size,a-(14 if kind=='tent' else 11)*k,u,False)
    if 1 in points and 4 in points:
        a,b=points[1],points[4]
        with at(*xy(a),z):cast.garland(0j,(b-a)/z,t,79,1.12,1,8,-136*k)
    if 6 in points and -625*z<points[6].real<1920:
        with at(*xy(points[6]),z*.95):cast.kite(0j,t)

def dust(x,y,s,t,seed):
    r=rng(89+seed)
    # Each cloud detaches at a footfall. The wind shreds its top into a bright trailing line.
    with at(x,y,s):
        for i in range(19):
            a=(t/pi*.52+i/19)%1
            dx=21+457*a
            up=sin(pi*a)**.84
            dy=-up*r.uniform(7,79)
            w=r.uniform(9,42)*up
            oval(dx,dy,w*1.47,w*.67,alpha(0xfffcab58,.5*up))
            if i%2==0:
                pen(quad(dx-w,dy,dx-w*.61,dy-w*.91,dx+w*.58,dy-w*.42),3+4*up,alpha(0xffffea95,.88*up))
            nib(dx,dy-15,dx+19+92*a,dy-21,r.uniform(1.9,7.5),alpha(SUN,up))
        for i in range(7):
            u=(r.random()+t*.11)%1
            dx=62+315*u
            v=-22-141*u+14*i
            nib(dx,v,dx+r.uniform(45,149),v-11,4.6,alpha(SUN,.99*sin(u*pi)))
def string(a,b,t,k):
    # Wind drives the lamps back but both ends of the cord stay on the moving rings.
    c=(a+b)*.5+complex(38,33+24*sin(2*t)-42*k)
    pen(quad(*xy(a),*xy(c),*xy(b)),5.6,KEY)
    pen(quad(*xy(a),*xy(c),*xy(b)),2.5,GOLD)
    for j in range(8):
        v=(j+1)/9
        p=mix(mix(a,c,v),mix(c,b,v),v)
        angle=-60+11*cos(t-j*.4)-14*k
        cast.glass(*xy(p),.737,angle,t,j,1)

def distance(g):
    v=seg(g,2359,2378)
    advance=.69*v+.31*smooth(v)
    x=241-27*v
    z=.45-.047*v
    lag=538*(1-advance)
    return x,z,lag
def pursuit(f):
    g=in_place(f,2359)
    k=jolt(g,2378)
    d=(g-2359)/30
    t=phase(2359)+(g-2359)*2*pi/PERIOD
    m=d*1857
    x,z,lag=distance(g)
    lead=x-5.1*(f-g)
    day(d*2.76,t,m,.84)
    fn=horizon(782+9*cos(t-.61),m,-.021,.98)
    beyond(508+m*1.14,t,fn,False,.79)
    sand(fn,m);eddies(fn,m)
    points={}
    entries=[]
    for j,(kind,off,size,delay,h) in enumerate(TRAIN):
        u=t-.64*j+.23*delay+1.02*k
        sx=x+(off+(0 if j==0 else 72)+(39 if j>=6 else 0))*z+lag*(1+.035*j)+k*27+26
        r=z*size
        y=fn(sx)
        a=degrees(atan2(fn(sx+25)-fn(sx-25),50))
        lift=sin(u+.23)**2
        rise=lift*(38+14*(kind=='baby'))+abs(k)*(122+35*sin(.91*j))
        shadow(sx,y,z*h,.77 if kind=='palm' else 1.53)
        dust(sx+z*28,y-3,1.63*z,u,j)
        spray(sx+z*57,y-2,1.8*z,u,False,1.86)
        entries.append((kind,sx,y-rise*z,r,a-6.8+2.6*cos(u)+16*k,u))
    for j,params in enumerate(entries):
        points[j]=airborne(*params)
    string(points[1],points[4],t,k)
    with at(*xy(points[6]),z*.92):cast.kite(0j,t)
    walk(f,lead,z,fn)
    impact(lead+23,fn(lead),.58,phase(f))
    front(d*2.6)
