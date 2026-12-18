"""Planes passing the camera. The foreground crosses the leading edge on a drum hit."""
from v3_land import *
from v3_actor import phase,hero
from finish import cv2

@platecache
def windward(nite):
    ink=0xff171837 if nite else 0xff452340
    back=0xff362c65 if nite else 0xff88374c
    rim=0xffa6bbf3 if nite else 0xffffae52
    # One full compound frond, stem to tip. Two ranks of blades catch different light.
    def stem(t):
        return complex(731*t,658*t*t-360*t)
    for rank in (-1,1):
        for j in range(19):
            u=.045+.048*j+.009*rank
            a=stem(u)
            angle=.41*(u-.34)+.17*rank
            d=complex(cos(angle),sin(angle))
            b=complex(141-65*u,rank*(55+169*sin(pi*u)**.5))*(1-u**3)
            b=d*b
            c=a+complex(86,rank*29)*d
            end=a+b+complex(33+2*j,51+17*cos(6*j))
            p=curve(a,c,end-b*.39-39j,end,end-.48*b-3j,c-54-5j,a)
            show(p,grad(*xy(a),*xy(end),[ink,ink,back]) if rank==1 else ink)
            cutline(curve(a+14,c-8,end-b*.41-28j,end),4.1,alpha(rim,.75))
            if j%4!=1:cutline(curve(a+8,c-21,end-b*.43-33j,end-17),2.3,alpha(rim,.28))
    p=quad(0,0,365,-180,731,298)
    cutline(p,35,ink,1.1,.04,.2)
    cutline(p,5.3,rim,.8,.04,.2)
def brush(f,hit,nite=False,y=-74,z=1.31,speed=113):
    x=256+(f-hit)*speed
    if x>2110 or x<-1190*z:return
    with at(x,y,z,-8+3*cos((f-hit)*.17)):
        windward(nite)

@platecache
def clump(nite,k):
    key=(0xff263056,0xff192048)[k] if nite else (0xffb1666d,0xff814465)[k]
    edge=0xff8598c8 if nite else 0xfffdb66e
    # Date palms just over a lip of sand.
    for x,s,a in [(-106,.59,-9),(104,.72,12),(0,1.,-2)]:
        with at(x,0,s,a):
            q='M-17 36 C-29 -58 17 -180 -16 -278 L-5 -283 C35 -162 -1 -58 21 32Z'
            show(q,key);cutline('M-17 33 C-24 -65 19 -156 -16 -278',4.5,edge)
            with at(-10,-272):
                for side in [-1,1]:
                    with at(0,0,side,0,1):
                        for j in range(5):
                            with at(0,0,1+.2*sin(j*4+side),j*27-84):
                                show('M-7 7 Q85 -77 154 26 Q130 13 97 4 L106 -2 81 2 85 -5 53 -2 55 -9 24 3 23 -4Z',key)
                                cutline('M-7 5 Q85 -73 154 26',3,edge)
            for j in range(11):nib(-13,-16-j*21,14,-26-j*21,3.7,alpha(edge,.56))
    show('M-311 34 Q6 -49 318 38 L318 93 -311 94Z',key)
    cutline('M-295 30 Q9 -47 312 36',7,edge)
def beyond(motion,t,fn,nite=False,amount=1):
    # Stage in the space behind the path. No hard edge where the clumps meet the sand.
    with at():
        p=ribbon(fn);p.lineTo(2233,-285).lineTo(-327,-285).close()
        cut(p)
        for layer in range(2):
            for i in range(2):
                x=(-587+1273*layer+2314*i+motion*(.48+layer*.35))%4628-490
                if x>2350:continue
                z=(.34+.21*layer+.14*i)*amount
                with at(x,fn(x)+1,z,0,z,op=.45+layer*.25):clump(nite,layer)
    # A passing flock briefly takes the same diagonal as her scarf.
    for i in range(5):
        x=1840-(motion*.34)%3456+113*i
        if x<-80 or x>1994:continue
        a=sin(1.86*t-.7*i)
        y=374+53*sin(.002*motion)+8*a-31*(i%3)+11*i
        with at(x,y,.66-.085*i,6*sin(t*.5+i)):
            for side in (-1,1):
                with at(0,0,side,0,1):
                    q=quad(-1,0,32,-23-14*a,73,-17-35*a)
                    cutline(q,10,MOON if nite else DUSK,.92,.05)
                    cutline(q,2.8,LIT,.93,.02)

def eddies(fn,motion,nite=False,depth=1):
    """Long engraved scallops on the lee side, moving twice as fast at the near edge."""
    high=0xff889ad1 if nite else 0xffffd587
    low=0xff101431 if nite else 0xff802c47
    with at():
        p=ribbon(fn);p.lineTo(2288,1687).lineTo(-300,1687).close()
        cut(p)
        for j in range(5):
            d=(35+18*j+15*j*j)*depth
            for i in range(4):
                x=(motion*(1.14+.17*j)+73*j*j+777*i)%3108-685
                y=fn(x)+d
                if x>1990 or y>1214:continue
                with at(x,y,.68+.12*j,-3+1.6*sin(i*7+j)):
                    q='M-44 23 Q126 -44 296 8 Q447 48 680 3 Q469 76 286 35 Q179 7 -44 23'
                    show(q,grad(9,-19,3,52,[alpha(low,.45),alpha(low,.16),alpha(low,0)]))
                    cutline('M-46 23 Q126 -44 296 8 Q447 48 680 3',6,alpha(high,.82))
                    for k in range(4):nib(63-23*k,22+k*4,211+56*k,21+5*k,2+j*.45,alpha(low,.5))
def impact(x,y,z,t,nite=False,strength=1):
    # The puff expands from the planted pad and disperses into discrete grains.
    u=((t-.21)/pi)%1
    r=rng(477)
    with at(x,y,z):
        for j in range(17):
            v=u*(.84+.22*r.random())
            k=sin(pi*v)
            cx=22+v*(34+214*r.random())
            cy=-k*strength*(8+53*r.random())
            size=k*(5+9*r.random())
            if j%3==0:
                wash(cx,cy,2.6*size,1.54*size,alpha(0xff839bd8 if nite else 0xffffc765,.71*k))
            nib(cx,cy,cx+size*1.9,cy-2,1.9+size*.27,alpha(MOON if nite else SUN,.96*k))
def close(f,samples):
    # Every offset, including the filter radius, is zero relative to frame 1680.
    if f==1680:return hero.shot(f,width=1920,samples=samples)
    A.begin(1920*samples)
    t=phase(f);d=(f-1680)/30;r=phase(1680)
    dx=76*sin(1.51*d)-27*d
    dy=7*(cos(2*t-.66)-cos(2*r-.66))+18*(1-exp(-3*d*d))
    z=exp(-.023*d-.011*sin(1.87*d))
    hero.sky(d*3.4,t)
    hero.dunes(2.26*math.tanh(1.11*d))
    # The palms swing into view behind the advancing birds.
    amount=ease(abs(d),0,.69)
    if amount:
        with at(op=amount):
            beyond(1430*d,t,lambda x:776+33*sin((x-220*d)*.005),False,.85)
            eddies(lambda x:835+43*sin((x-326*d)*.004),764*d)
    with at(-61*sin(d*2.3)-34*d,dy*1.4-13*(sin(t)**2-sin(r)**2)):
        hero.oasis(d,t)
    with at(88*sin(1.98*d)+44*d+62*(1-exp(-d*d*2)),dy+16*(cos(2*t-.4)-cos(2*r-.4))):hero.camel(t,d)
    if not A.test:
        A.s.flushAndSubmit()
        cv2.GaussianBlur(A.buf,(0,0),.56*samples,dst=A.buf)
    with at(734+dx,354+dy,z,.73*sin(1.39*d)):
        with at(-734,-354):hero.figure(f,t,0)
    wash(239,599,466,431,0x22ffe988)
    light_motes(3*d,t)
    brush(f,1664,False,-99,1.22)
    brush(f,1735,False,-98,1.38,122)
    from v3_scene import plate
    return plate()
