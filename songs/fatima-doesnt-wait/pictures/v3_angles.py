"""Two portrait drawings. Low and near the front for the gold lamps, full profile for the whistle."""
from v3_parade import *
from v3_actor import beauty,cloth,hair,knit
from v3_walkclose import swing
from v3_wool import stitches
from types import FunctionType

def sunglass(x,y,rx,ry,tilt,t,light,side):
    with at(x,y,rx/60,tilt,ry/60):
        dot(0,0,65,DEEP)
        dot(0,0,61.8,gold(-29,-55,31,54),2.4)
        dot(0,0,58,grad(-6,-60,5,60,[0xff2d244b,0xff603e62,0xffd17260,0xff4d2e55,0xff251831],[0,.3,.62,.68,1]))
        with at():
            cut(sk.Path().addCircle(0,0,58))
            show('M-66 29 Q0 3 79 14 L66 80 -76 66Z',grad(0,10,0,65,[0xff573146,DEEP]))
            cutline('M-67 29 Q-2 2 79 14',3.2,SAND)
            if light:
                # Each lens sees the lights from a slightly different point on the string.
                a=-18+8*sin(t-.21*side)
                pen(quad(-76,a-14,7,a+12,74,a-10),2.9,LIT)
                for j in range(3):
                    x0=((light+57*j+side*8)%171)-86
                    y0=a+5-.0039*x0*x0
                    w=1-.24*(x0/92)**2
                    with at(x0,y0,w,-16+25*sin(t+.006*x0),w*1.09):
                        wash(0,10,34,39,0xe1ffa028)
                        pen('M0 -1 L0 9',2.5,SUN)
                        whole('M-7 7 L0 2 7 7 9 18 0 26 -9 19Z',GOLD,1.8,0xffd86836)
                        oval(0,14,5.2,9,SUN)
                        star(0,14,7,MILK)
            with at(-5+2*sin(t*.46+side),-3):
                show('M-59 7 Q-48 -31 -15 -47 L-2 -49 Q-28 -29 -49 6Z',0x9effeacc)
                cutline('M-42 6 Q-19 -24 4 -38',3.2,MILK)
            arc(0,0,54,54,209,273,0xfffcd493,1.9)
            cutline('M18 46 Q37 37 49 19',3.2,0xff85617a)
        if side>0:
            rect(53,-21,13,12,DEEP,0,2);dot(59,-15,3.4,GOLD)
        arc(0,0,62,62,181,235,LIT,2.8)
        wash(-41,-39,31,37,0x9effc445)
        star(-48,-39,11+4*sin(1.4*t),SUN,4,.16,.24)
        nib(-73,-39,-12,-39,2.4,0xfffff4bf)

def face_lamp(f,t):
    face=('M-127 -111 C-150 -72 -133 -8 -137 22 C-139 64 -109 115 -56 150 '
          'Q-19 179 21 162 C69 141 116 99 125 55 C135 -37 146 -81 91 -118 Q1 -148 -127 -111Z')
    whole(face,grad(-137,10,130,31,[0xffffc576,0xfffaab67,0xffec8154,0xffad424b],[0,.3,.67,1]),6)
    with at():
        cut(face)
        wash(-36,28,141,146,0xfffeb978)
        for s in (-1,1):
            wash(-8+s*100,48,54,48,0x95ff6c4e)
            wash(-8+s*91,25,43,26,0x86ffbb7c)
            wash(-8+s*67,-19,58,33,0xb9c75245)
            for j in range(5):
                dot(s*(87+6*j),37+6*sin(j*5),1.2+.43*cos(j),0x9680272c)
        wash(-17,124,68,47,0xb2ffbe7b)
        wash(-19,137,31,21,0x82ffe0a6)
        wash(-8,-4,22,53,0xd1ffcf8d)
        show('M-144 -29 Q-99 -68 18 -55 Q109 -55 143 -6 L169 -177 -166 -142Z',grad(-4,-108,6,16,[0xd75e2038,0x15492337]))
        show('M-119 113 Q-22 186 37 139 Q115 91 133 8 L146 162 -69 205Z',0x5e871c37)
        cutline('M-128 -99 Q-122 -33 -132 27 C-134 88 -73 140 -36 158',11,LIT)
        cutline('M-126 -61 Q-146 54 -88 108',4,SUN)
    with at(10,-4):beauty.ear()
    blink=sin(pi*seg(f,2066,2071))**2
    for side in (-1,1):
        with at(-9+side*63,1,side*.945,side*1.2,1):
            with at(-8,0):beauty.eye(1,blink,9-6*side+2*side*sin(t*.39),0)
    # The gaze is slightly above the horizon. The underside of the nose catches the bounce.
    wash(-10,48,35,16,0xb8ef7148)
    show('M-25 47 Q-12 41 3 46 Q8 42 13 47 Q9 56 -9 55 Q-27 54 -25 47Z',0xacc4443e)
    for s in (-1,1):
        with at(-9,0,s,0,1):
            cutline('M6 51 Q14 43 20 49 Q13 49 6 51',3.2,BERRY)
            cutline('M17 35 Q32 45 18 51',2.4,0xffba5243)
    nib(-21,39,-8,37,3.2,0xffffe59d)
    with at(43,-1,1,2.4,.98):beauty.half_smile(.4+.51*ease(f,2042,2074))
    with at(10,-4):beauty.jewel(t)
    for s in [-1,1]:
        with at(-6,0,s,0,1):
            arm='M124 49 Q134 27 141 16'
            pen(arm,10.5,KEY);pen(arm,4.3,LIT)
            oval(68,67,67,36,0x7c852438,blur=3)
    bridge='M-24 58 Q-9 40 9 57'
    pen(bridge,10,KEY);pen(bridge,4.7,LIT)
    for s in (-1,1):sunglass(-8+s*69,62,58.6,33,-2*s,t,79+(f-2040)*1.66,s)
    with at(15,-4):hair.temple(t)
    with at(3,-14,1,-6.9):knit(t,f)
    wash(-117,-13,91,131,0x39ffac4c)
    wash(-85,73,72,49,0x3bff812a)
    wash(93,-31,108,61,0x3affb52d)

def stitch_side():
    with at(-72,7,.692,4,1):stitches()
side_knit=FunctionType(knit.__code__,dict(knit.__globals__,monogram=stitch_side),'side',knit.__defaults__)

def face_whistle(f,t):
    u=ease(f,2346,2356)
    w=1-u
    # Single silhouette runs through the bridge, upper lip, chin and behind the ear.
    skin=('M-114 -111 C-142 -80 -147 -53 -134 -19 C-132 -11 -133 -1 -140 9 '
          'Q-148 23 -166 39 C-179 54 -147 53 -143 61 '
          'Q-138 72 -145 82 Q-158 100 -135 112 Q-126 117 -126 135 '
          'C-127 162 -103 170 -68 158 C-25 144 17 145 70 88 Q105 69 109 21 '
          'C119 -65 63 -149 -23 -143Z')
    whole(skin,grad(-162,32,85,54,[0xffffcc73,0xfffab56c,0xffed8055,0xffae414b],[0,.21,.64,1]),6)
    # Let the outline meet each lip corner without crossing the mouth.
    show('M-143 83 Q-146 87 -148 95 Q-142 100 -136 102 L-112 104 -116 86Z',0xfffab46d)
    with at():
        cut(skin)
        wash(-90,38,116,152,0xc2ffb971)
        wash(-102,127,62,65,0xaaffba77)
        wash(-68,38,66,63,0xaffe6647)
        wash(-77,20,45,31,0x6affe699)
        wash(-40,-6,87,49,0x76a23338)
        wash(-92,-19,50,22,0xbdb54b3f)
        show('M-169 -21 Q-84 -92 46 -8 Q71 4 78 51 L167 -9 109 -163 -189 -154Z',grad(0,-101,0,33,[0xc67b1c3e,0x10491827]))
        show('M-121 152 Q-82 164 -8 118 Q49 90 57 21 L153 8 87 130 -71 196Z',0x6385273e)
        cutline('M-130 -72 C-146 -38 -112 -4 -162 37 Q-174 44 -143 51',10,SUN)
        cutline('M-128 114 Q-118 169 -81 159',7,LIT)
        for j in range(6):dot(-82+6.1*j,21+5*sin(j*11),1.63,0x97952833)
    with at(-48,-3):beauty.ear();beauty.jewel(t)
    with at(-97,-6,.87,1,1):beauty.eye(1,0,-4+2*u,0)
    cutline('M-169 45 Q-158 54 -145 53',3.2,BROWN)
    nib(-165,34,-147,23,3.3,SUN)
    # The puckered lip projects past the edge, opening into her usual half-smile.
    with at(-143,94,1,-3):
        h=-11*w-1*u
        b=23+29*u
        e=-4-8*u
        wash(11,18,24,12,0x76863043)
        mid=complex(h,0)
        edge=complex(b,e)
        b0=mid+complex(9,3*u)
        b1=edge+complex(-10,6)
        lower=curve(mid,b0,b1,edge,edge-9+9j,7+21j,1+16j,
                    -6+15j,mid-8+6j,mid).close()
        upper=curve(mid,b0,b1,edge,edge-8+2j,mid+17-10j,mid+10-11j,
                    mid+3-14j,mid-7-5j,mid).close()
        show(lower,grad(0,-1,0,20,[0xffab414c,0xffff8e84,0xffbd4a54]))
        show(upper,grad(h,-15,12,6,[0xffdc615b,0xffbc4550,0xff88354b]))
        cutline(curve(mid,mid-7-5j,mid+3-14j,mid+10-11j),2.7,BERRY,.4,.15)
        cutline(curve(mid,mid-8+6j,-6+15j,1+16j,7+21j,edge-9+9j,edge),2.8,BERRY,.7,.1)
        cutline(curve(mid,b0,b1,edge),3.6,BROWN,.64,.22)
        oval(h+1,0,1.4+2.7*w,1+4*w,DEEP)
        cutline(quad(h-1,7,-5,14,6,12),3.5,0xffffaf77)
        cutline(quad(h,-7,h+3,-14,h+16,-9),2.7,LIT)
        nib(h,5,h+2,8,2.7,SUN)
        cutline(quad(b-6,e+3,b+1,e,b+2,e-4),2.6,BROWN)
    # A single lens and the long gold side piece establish the change of angle.
    arm='M-60 39 C-23 28 8 11 74 11'
    with at(0,5):pen(arm,11,0x69762a43)
    pen(arm,11,KEY);pen(arm,4.6,gold(-49,35,74,8))
    oval(-113,52,56,31,0x7c852438,blur=2.9)
    sunglass(-118,45,55,28.2,-3,t,0,1)
    with at(-37,-6):hair.temple(t)
    with at(6,-9,1,1.8):side_knit(t,f)
    wash(-153,31,54,86,0x60ff9f42)
    wash(-129,112,47,45,0x33ff9d3b)

def close_walk(f,x,y,z,profile=False):
    t=phase(f)
    a=turn(t)-2.7 if profile else -3+.81*sin(t-.55)
    with at(x,y+z*bob(t),z):
        cloth.silk(t,True)
        with at(0,0,1,a):
            if profile:cut('M-91 -112 L800 -438 922 870 -75 800 -30 222 -77 141Z')
            hair.back(t)
        cloth.silk(t)
        swing(t,True)
        cloth.neck()
        with at(0,274,1,2.2*cos(t-.1)):
            with at(0,-274):
                cloth.linen(t);swing(t,False);cloth.cowl(t)
        with at(0,0,1,a):
            hair.tendril(t)
            if profile:face_whistle(f,t)
            else:face_lamp(f,t)
        if profile:
            with at(-184,96,1,-4,1,1-ease(f,2347,2353)):
                r=ease(f,2338,2343)
                for j in [-1,0,1]:
                    with at(0,0,1,-j*23):
                        a=-42-52*r
                        cutline(quad(-13-18*r,0,a,-7*j,a-65*r,0),14,0xff893852)
                        cutline(quad(-11-18*r,-1,a,-7*j-2,a-75*r,-3),9,SUN)

def reflected(f):
    t=phase(f);d=(f-2040)/30;k=seg(f,2040,2096)
    travel=d*1257
    day(d*2.8,t,travel)
    foot=horizon(937+8*cos(2*t-.42),travel,-.018,.68)
    beyond(travel,t,foot);sand(foot,travel);eddies(foot,travel)
    # A low lens under the string. The lower edge of every lamp clears the crown.
    a=complex(-1761+1262*k,-117+18*sin(t))
    b=complex(2224+1262*k,-108+18*sin(t-.57))
    with at(a.real+182,foot(a.real+182),2.02):ha=cast.palm(t)
    with at(b.real+182,foot(b.real+182),2.02):hb=cast.palm(t-.73)
    A0=complex(a.real+182,foot(a.real+182))+2.02*ha
    B0=complex(b.real+182,foot(b.real+182))+2.02*hb
    cast.garland(A0,B0,t,108,2.11,1,9)
    with at(1654+146*k,987,1.12):cast.camel(t-.72)
    z=1.13+.21*k
    x=926-296*k+29*sin(t-.23)
    y=518+99*k+12*cos(2*t-.7)
    close_walk(f,x,y,z)
    for i in [-1,1]:
        wash(x+i*z*103,y+31*z,185,226,alpha(0xffffb333,.19+.13*sin(t*.72+2*i)))
    light_motes(2.1*d,t)
    brush(f,2081,False,-136,.97,140)
def whistle(f):
    k=seg(f,2339,2359);t=phase(f)
    d=1.07*k
    day(d*4,t,d*871)
    fn=horizon(877+9*cos(2*t-.7),d*763,-.023,.99)
    beyond(d*908,t,fn);sand(fn,d*763);eddies(fn,d*763)
    caravan(f,1009-562*k,.906,fn,air=1-ease(k,0,.35),only=[1,2,3,4,5,6,7])
    with at(2060-674*k,fn(2060-674*k),.916):cast.camel(t*1.5)
    x=745-231*k
    close_walk(f,x,475-66*k+12*cos(2*t-.47),1.23-.21*k,True)
    front(2*d)
    light_motes(d,t)
def smallest(f):
    t=phase(f);d=(f-2096)/30
    fall=ease(f,2120,2138);recover=ease(f,2143,2166);sprint=ease(f,2165,2206)
    yawn=fall-recover
    speed=d*909+831*sprint
    day(d*2.16,t,speed)
    if f<2152:
        k=seg(f,2096,2152)
        fn=horizon(922+11*cos(t*2-.56),speed,-.026,1.18)
        beyond(speed*1.38,t,fn);sand(fn,speed);eddies(fn,speed)
        x=974+508*k
        size=1.02+.24*k
        tail=478-1211*k
        with at(tail,fn(tail),1.63-.31*k):cast.camel(t+.7)
        brush(f,2110,False,-112,1.06,151)
    else:
        k=seg(f,2152,2207)
        fn=horizon(989-167*k+12*cos(t*2-.61),speed,-.061+.09*k,1.7)
        beyond(speed*1.77,t,fn);sand(fn,speed);eddies(fn,speed)
        x=1364-719*k-102*sprint
        size=1.46-.71*k
        tail=-432+623*k
        with at(tail,fn(tail),1.58-.39*k):cast.camel(t+.7)
        brush(f,2193,False,-74,1.33,151)
    shadow(x,fn(x),size*645,1)
    ang=-76*yawn+6*sin(pi*recover)-19*sin(pi*ease(f,2156,2172))-7*sprint
    root=t+phase(max(f,2164),2164)*.84
    # Each lifted root turns around the lower feeder. At the bottom of the
    # tumble the first brush of the crown also carries weight.
    contacts=[]
    for side in [-1,1]:
        u=side*cos(root-.17)
        lift=(.5-.5*u)**3
        for tail in [-40,21]:
            contacts.append(complex(107*u+5+tail,-2-68*lift))
    # Travel the true arc of the crown, including the angle the fronds make with the trunk.
    lean=3.6*sin(root-.8)
    crown=complex(0,-151+6*cos(2*root-.33)-17*(1-cos(2*root)))+complex(-81,-422)*rotate(.63*lean)
    for j,(a,d) in enumerate([(84,-127),(162,-92),(224,-31),(188,53),(109,116),(55,129)]):
        h=j*2
        tip=complex(-a*(.98+.11*sin(4.53*h)),(d-8*sin(h*1.14))*(.95+.15*sin(1.5*h+.2)))
        contacts.append(crown+tip*rotate(2.33*lean-8*sin(root*1.76+.5)+4*sin(3.89*h)))
    floor=min(fn(x+toe.real)-toe.imag for toe in [size*rotate(ang)*v for v in contacts])
    foot=mix(fn(x),floor,ease(abs(ang),4,42))+6*yawn
    from v3_hanging import leap
    with at(x,foot-61*sin(pi*recover),size,ang):
        leap(root,1,True)
    spray(x+62,fn(x),1.8,root,False,1+1.4*sprint)
    impact(x+10,fn(x),1.98,root,False,1+.7*sprint)
    if 2131<=f<=2151:
        with at(0,0,1,0,1,1-ease(f,2141,2152)):
            spray(x-561*size,fn(x-561*size),2.61,(f-2131)*.14,False,2.71)
    front(d*2.04,False,1.09);light_motes(d*1.6,t)
