"""Walk into the breach. Two planted feet share a path through the perspective ground."""
from v3_actor import *
from types import FunctionType
from v3_wool import stitches
from math import floor

PIVOT=(1139,643)
SLOW=.113

def route(f):
    # The same continuous perspective line supplies the feet and the shadows.
    # Extend past both ends for foot placement, even though the shot ends at 5249.
    if f<5145:
        d=f-5145
        return 1483-4.1*d-.025*d*d,907+.56*d,273+.62*d
    p=(f-5145)/103
    z=1/(1+1.113*p)
    return 817+666*z,474+433*z,273*z

def lens(f):
    return 1+SLOW*seg(f,5145,5248)
def projected(f):
    x,y,h=route(f)
    a,b=PIVOT
    s=lens(f)
    return a+(x-a)*s,b+(y-b)*s,h*s

def planted(f,back):
    # Midpoint of the active contact, with the insteps separated across the path.
    beat=(f-5249)/PERIOD+int(back)
    c=(floor(beat*.5)*2-int(back)+.5)*PERIOD+5249
    def print_at(g):
        x,y,h=route(g)
        return complex(x,y)+(-1 if back else 1)*complex(.024,-.019)*h
    v=beat%2
    if v<1:return print_at(c),0.
    return mix(print_at(c),print_at(c+2*PERIOD),smooth(v-1)),sin(pi*(v-1))**1.46

def slacks(f,t,back):
    x,y,h=route(f)
    z=h/HEIGHT
    ground,lift=planted(f,back)
    sole=(ground-complex(x,y))/z+1j*(BASE-bob(t)-144*lift)
    ankle=sole-78j+16
    hip=complex((-68 if back else 94)+17*sin(t-.2),648)
    # Elevation foreshortens the leading shin. The knee bends in the plane of travel.
    r=ankle-hip
    knee=hip+.512*r+complex(-61-159*lift,19+27*lift)
    heel=sole-61j
    with at(*xy(sole),.87,-7-19*lift,.93):sneaker(back)
    def line(m):
        return (hip+complex(91*m,-77),hip+complex(121*m,92),knee+complex(99*m,-81),
                knee+complex(102*m,0),knee+complex(121*m,132),heel+complex(117*m,-110),heel+complex(119*m,-4-13*m))
    l,r=line(-1),line(1)
    path=curve(*l)
    path.quadTo(*xy(heel+42j),*xy(r[-1]))
    for i in (6,3):path.cubicTo(*xy(r[i-1]),*xy(r[i-2]),*xy(r[i-3]))
    path.close()
    whole(path,grad(*xy(knee-144),*xy(knee+149),[0xffffcf8a,0xff693451,DEEP,0xff3d2946,0xff8e5660]),8)
    with at():
        cut(path)
        for j in range(13):pen(curve(*line(-.97+.156*j)),4.2 if j%3 else 6,0x92cc7569 if j<5 else 0x756d4950)
        pen(curve(*l),18,LIT)
        for j in range(4):
            a=heel-7j*j-7j
            pen(quad(*xy(a-156+19j),*xy(a+22j),*xy(a+164-25j)),4.3,0xff935261)

def side():
    with at(-135,2,.32,0,1):stitches()
sidecap=FunctionType(knit.__code__,dict(knit.__globals__,monogram=side),'sidecap',knit.__defaults__)
def profile(t):
    # Oblique reverse. A sliver of cheek and the low lens remain visible in silhouette.
    shape=('M-157 -78 Q-184 -45 -166 -6 Q-167 9 -188 39 Q-197 51 -167 59 '
           'L-165 72 Q-182 81 -161 89 Q-178 101 -150 108 Q-149 153 -103 150 '
           'L-48 128 Q-35 222 -58 257 L120 241 L112 -101Z')
    whole(shape,grad(-181,58,-37,33,[SUN,0xffe5835b,0xffa04339,BROWN]),7,KEY)
    cutline('M-164 6 Q-158 19 -188 40 Q-197 51 -168 56',7,SUN)
    cutline('M-178 -14 Q-154 -26 -122 -8',8,KEY)
    cutline('M-162 2 Q-157 12 -132 5',8,KEY)
    pen('M-196 30 L15 12',8,KEY)
    whole('M-197 24 Q-198 71 -172 78 Q-145 74 -128 22Z',DEEP,6,KEY)
    nib(-186,32,-177,58,5,SUN)
    hair.lock(t,4,2,(-96,-64,33),(-165,27,-34,85,-92,197,52),(-153,321,90,321,37,453,32),
              (-3,538,-91,473,-42,448,6),(-31,439,-22,451,-37,456,0),wind=.45)
    hair.lock(t,2,1,(-41,-65,52),(-78,81,62,83,-1,213,61),(-47,347,153,307,122,427,41),
              (98,542,279,520,257,443,7),(251,426,232,439,247,447,0),wind=.56)
    hair.lock(t,3,2,(69,-53,58),(28,83,156,74,100,252,78),(70,362,218,312,227,428,32),
              (235,523,342,480,321,403,6),(319,386,297,391,309,403,0),wind=.53)

def umbra(f,x,y,h,t,z):
    # Join the two cast legs at the hips. Even on the double support,
    # the silhouette touches the two true shoe positions in the tilted ground.
    with at(x,y,z,0,z,.69):
        ink=0xff231b30
        fade=grad(19,12,2667,1510,[0xff1f1a2b,0xf32a2335,0xa0241d2e,0x41261d30,0x002d2636],
                 [0,.39,.71,.87,1])
        for back in (True,False):
            mark,lift=planted(f,back)
            pt=(mark-complex(x,y))/z+complex(117*lift,48*lift)
            mid=complex(742,417)+(pt-84)*.39+complex(-75,53)*lift
            hip=complex(1337,746)+(76-45j)*(-1 if back else 1)
            d=complex(-114,29)
            shape=curve(pt+d,pt+d+complex(193,149),mid+d,hip+1.24*d)
            shape.lineTo(*xy(hip-1.24*d))
            shape.cubicTo(*xy(mid-d),*xy(pt-d+complex(211,165)),*xy(pt-d))
            shape.quadTo(*xy(pt-14j),*xy(pt+d))
            show(shape,ink)
            oval(*xy(pt-41),127,19,ink)
        show('M1039 751 Q1198 694 1450 652 Q1837 814 2117 1009 Q2392 1187 2418 1314 Q2359 1440 2018 1309 Q1528 1071 1039 751Z',ink)
        oval(2312,1298,314,117,ink)
        oval(2546,1429,76,46,ink)
        for j in range(3):
            edge=1018+j*42
            pen(bez(1911,1036,2153,edge-69,2454,edge+160,2784+75*sin(t*.8+j),edge+163),79-j*9,ink)
        for sign in (-1,1):
            elbow=complex(1762,977)+sign*complex(197,-57)
            q=complex(1280,733)+sign*complex(438*sin(t-.25),88*cos(t))
            pen(quad(1798,973,*xy(elbow),*xy(q)),73,ink)
        A.c.drawPaint(sk.Paint(Shader=fade,BlendMode=sk.BlendMode.kDstIn))

def crossing(f):
    x,y,h=route(f)
    t=phase(f,5249);z=h/HEIGHT
    umbra(f,x,y,h,t,z)
    for back in (True,False):
        mark,lift=planted(f,back)
        oval(*xy(mark),173*z,24*z,alpha(0xff332a39,.78*(1-lift)))
    with at(x,y,z):
        with at(0,-BASE+bob(t)):
            with lighting('ash',0):
                cloth.silk(t,1)
                slacks(f,t,True);slacks(f,t,False)
                cloth.sleeve(t,True)
                cloth.neck()
                with at():
                    clip(-260,196,570,443)
                    cloth.linen(t)
                cloth.sleeve(t,False)
                cloth.cowl(t)
                cloth.silk(t)
                with at(-17,0,.92,turn(t),1):
                    hair.back(t)
                    profile(t)
            with at(-17,0,.92,turn(t),1):sidecap(t,f)
