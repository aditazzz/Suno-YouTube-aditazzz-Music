"""The travelling oasis. A pair of walking date palms, their lamps and the
front of the caravan. Palette separated from the dark key of the portrait."""
from hero_ink import *
from hero_dawn import sky,dunes,GLOW

BARK=0xff663957
PURPLE=0xff593959
SHELL=0xffe89a64
DATE=0xff985257
MID=0xff824d62
LEAF=0xff474369
BLUE=0xff595071
DUSK=0xffb96060
ROPE=0xff653853
BRASS=0xffbd6742
PALM_X=1528

def frond(az,length,drop,high,width,t,k,near):
    # Split leaflets on an arcing rachis as in engrave.palm.
    x=length
    y=drop+8*sin(t*.9-k*1.14)
    cx=az*length
    cy=high+4*sin(t*.87-k*1.18)
    hue=([0xff3b4866,0xff425269,0xff475071,0xff5c4c72][k%4] if near else
         [0xff735374,0xff77597a,0xff665479][k%3])
    core=tint(hue,0xff9a5e6c,.43)
    c=grad(0,0,x,y,[core,hue,tint(hue,0xffa46c77,.21)])
    q=quad(0,0,cx,cy,x,y)
    pen(q,5,c)
    count=12+int(length/17);r=rng(603+k)
    for sign in (-1,1):
        for j in range(1,count):
            u=(j+.16*sign)/count
            v=1-u
            pos=complex(2*cx*u*v+x*u*u,2*cy*u*v+y*u*u)
            axis=complex(cx*(1-2*u)+x*u,cy*(1-2*u)+y*u)
            axis/=max(.001,abs(axis))
            w=width*(.09+.91*sin(pi*u)**.58)*(1-.28*u)*r.uniform(.83,1.15)
            w*=.72 if sign<0 else 1
            if (j+5*k)%23==0:w*=.45
            dr=axis*complex(.63+.35*u,sign*.84)+complex(.14,.41+.13*sin(k+2*u+t*.75))
            p=pos+dr*w
            one=pos+axis*complex(.16,.78*sign)*w
            two=pos+dr*.57*w+axis*complex(.04,.21*sign)*w
            rt=4.1*(1-.33*u)
            leaf=sk.Path().moveTo(*xy(pos-axis*rt)).quadTo(*xy(one),*xy(p)).quadTo(*xy(two),*xy(pos+axis*rt)).close()
            show(leaf,c)
            if j%2==0 or sign>0:
                nib(*xy(pos+axis*1.3),*xy(p),1.15,0x79f99e72 if sign<0 else 0x81a28997)
    cutline(q,1.9,0xffe7986c)
    cutline(quad(0,0,.98*cx,cy+4,x-3,y+3),1.4,0xff6e3e61)

def crown(t,near):
    specs=[(.68,84,-127,-134,29),(.46,162,-92,-150,40),(.57,224,-31,-110,48),
           (.66,188,53,-84,46),(.91,109,116,-37,39),(.91,55,129,1,31)]
    for j,(az,x,y,cy,w) in enumerate(specs):
        for sign in (1,-1):
            k=2*j+(sign+1)//2
            with at(0,0,sign*(.98+.11*sin(k*4.53)),(3 if near else 7)*sin(3.89*k)+2*sin(t*.78-k*1.62),.88+.15*sin(k*1.5+.2)):
                frond(az,x,y,cy,w,t,k,near)
    for j in range(6):
        a=-26+10*j
        oval(a,11+10*sin(j*3.44),9,17,DATE)
        oval(a-2,7+10*sin(j*3.44),6,13,0xff77405a)
        nib(a-5,8+10*sin(j*3.44),a-4,2+10*sin(j*3.44),2.5,SHELL)

def root_arm(start,knee,toe,h,back=False):
    # The supporting root fans into fine feeder roots at the sand.
    A=start;B=knee;C=toe
    d=B-A;e=C-B
    u=d/abs(d);v=e/abs(e)
    q=curve(A,A+d*.5-u*15j,B-(u+v)*15,B,B+(u+v)*15,C-e*.43-9j,C)
    edge=0xff6f3955 if back else PURPLE
    tone=0xffa95a57 if back else 0xff7e4558
    cutline(q,19,edge,1.5,.42,.17)
    cutline(q,14,tone,1.5,.38,.17)
    with at(-4,-4):
        cutline(q,3.8,SHELL,1,.06,.15)
    with at(4,2):cutline(q,2.6,edge,1,.06,.21)
    for j in range(4):
        l=C-18*v
        m=C+complex(-43+21*j,h+2*sin(j*8)+(3-j)*.53)
        p=curve(l,l+v*24+complex(6*j-12,-5),m+complex(17 if j<2 else -12,4-1.8*j),m)
        cutline(p,6.3-j*.4,edge,1.15,.02,.06)
        with at(-.3,-1.7):cutline(p,2.8,DATE,1,.02,.14)
    for j in range(7):
        pos=mix(B,C,(j+1)/9)
        nib(*xy(pos-7j*v),*xy(pos+v*6+7j*v),2.4,0xcced9762)

def roots(t,bounce):
    s=cos(t-.17)
    start=complex(0,-147+bounce)
    for side in (1,-1):
        swing=side*s
        lift=(.5+.5*cos(t-.17+(0 if side<0 else pi)))**3
        trailing=swing>0
        knee=complex(65*swing-10-19*lift,-81+bounce*.4-40*lift)
        toe=complex(107*swing+5,-8-58*lift)
        if trailing:
            oval(toe.real+22,-2,52,6,0x848e445a,blur=1.5)
        root_arm(start+complex(11*side,0),knee,toe,5-10*lift,side==1)
    # Shorter, loose roots trail the lifted base.
    for j in range(5):
        x0=(j-2)*10
        d=sin(t-.8+j*.2)
        q=bez(x0,-160+bounce,x0+2,-135+bounce,x0*2+25*d,-121+bounce,x0*2+17,-102+16*d,
              x0*2+11,-83+16*d,x0*2.4+10,-89+13*d,x0*2.7+27,-75+15*d)
        cutline(q,7,BARK,1,.01,.19)
        with at(-2,0):cutline(q,2.1,SHELL,1,.02,.2)

def palm(t,near=True):
    bob=6*cos(t*2-.33)
    bend=3.4*sin(t-.8)
    if near:
        r=rng(930)
        # The shadow is laid down before the running roots.
        show('M-88 -5 C31 3 114 -7 158 -2 L619 141 532 171 219 48 29 10Z',0x93aa4c62)
        show('M61 -2 Q199 10 509 103 L281 57 104 11Z',0xffbc5a59)
        for i in range(14):
            nib(18+i*15,i*3,377+i*37,116+i*5,3,0xb67f4760)
        for j in range(39):
            x=97+r.uniform(-7,81)
            y=-r.uniform(1,33)*(.5+.5*cos(t*2-.2))
            nib(x,y,x+r.uniform(3,18),y-1,2.6,0xfff9a054)
        roots(t,bob)
    with at(0,-151+bob,1,bend*.42,1):
        q='M-40 6 C-29 -129 -99 -263 -94 -424 L-73 -422 C-68 -277 37 -132 31 5 Q17 21 4 16 Q-20 27 -40 6Z'
        shade=[0xffe79a62,0xffa35456,0xff804459,0xff603655] if near else [0xffe49c71,0xffae646c,0xff955975,0xff784e74]
        whole(q,grad(-90,-151,16,-179,shade),3.2,PURPLE if near else 0xff854e6c)
        with at():
            cut(q)
            for i in range(36):
                u=i/35
                y=11-433*u
                x=-2-87*smooth(u*.96)
                m=40-26*u
                p=quad(x-2*m,y-m*.73,x,y+m*.63,x+1.8*m,y-.81*m)
                pen(p,2.85,0xc8643551)
                with at(1,2.6):pen(p,1.55,0x9effb96e)
                nib(x-m*.7,y-6,x+m*.65,y+2,3.3,0xac653252)
                nib(x-m,y-12,x-m*.6,y+3,3.8,0xffd58055)
            for i in range(8):
                cutline(bez(-38+10*i,18,-31+11*i,-121,-95+5*i,-263,-91+2*i,-420),2.25,0x98f49d69)
            cutline('M-39 11 Q-35 -86 -66 -204 Q-100 -356 -94 -418',11,0xffffbf72)
        cutline('M-39 11 C-32 -129 -97 -266 -94 -425',4.7,0xffffbd6f)
        for i in range(21):
            u=i/21
            x=-4-87*smooth(u*.97)
            y=-i*18
            side=(-1)**i
            w=32-23*u
            show(quad(x+side*w,y,x+side*(w+9),y-8,x+side*(w+7),y-21).lineTo(x+side*(w-13),y-11).close(),MID)
        with at(-81,-422,1,1.62*bend+(-3 if near else 15)):crown(t,near)
    return -81+math.sin(radians(bend*.42))*373,-520+bob

def lamp(x,y,r,a,t,seed):
    with at(x,y,r,a):
        # Light on the sky, crystal pane and small pierced brass crown.
        wash(0,40,77,84,0xaeff8a32)
        wash(0,42,56,64,0xc5ffda59)
        line(0,-3,0,16,ROPE,3.3)
        dot(0,11,4.8,ROPE,2.3)
        whole('M-14 28 L-19 48 Q-16 65 -7 67 L7 67 Q16 64 19 48 L14 28Z',
              radial(-5,45,27,[0xfffffbd7,0xffffe47c,0xffffa82a,0xffeb6337]),3.4,PURPLE)
        cutline('M-7 29 Q-15 56 -6 65',2.7,BRASS)
        cutline('M7 29 Q15 56 6 65',2.7,BRASS)
        whole('M-20 28 Q-5 17 -6 12 L6 12 Q5 17 20 28 Q16 33 -20 31Z',0xff9b4b40,2.8,PURPLE)
        pen('M-15 27 L14 27',2.1,GOLD)
        whole('M-14 64 L16 64 Q10 73 0 75 Q-10 72 -14 64Z',BRASS,3,PURPLE)
        dot(0,77,4.2,PURPLE)
        dot(-1,75,2,GOLD)
        for j in range(5):dot(j*4-8,24,1.2,SUN)
        wash(-3,45,24,26,0x90fff26a)
        oval(-2,45,6.3,12+sin(t*2+seed),0xfffff8cb)
        star(-3,45,12,0xfffff6ce,4,.27)
        cutline('M-17 48 Q-14 66 0 67',3.7,0xfff8c357)
        wash(-2,49,47,43,0x49ffdf57)

def garland(t,first,last):
    a=complex(*first);b=complex(*last)
    c=(a+b)/2+complex(0,170+14*sin(t*1.2-.6))
    for pos,r in [(a,16),(b,13)]:
        x,y=xy(pos)
        pen(quad(x-r,y+2,x-3,y+7,x+r,y-2),6.7,ROPE)
        pen(quad(x-r,y,x-4,y+5,x+r,y-4),2.5,SHELL)
        dot(x,y,6.5,PURPLE);dot(x-1,y-1,3.5,GOLD)
    q=quad(*xy(a),*xy(c),*xy(b))
    pen(q,5.1,PURPLE)
    with at(0,-1):pen(q,1.8,0xfff7ae66)
    for j in range(46):
        u=(j+.5)/46;v=1-u
        p=a*v*v+c*2*u*v+b*u*u
        nib(*xy(p-2+1.5j),*xy(p+1-1.6j),1.6,BRASS)
    for j,u in enumerate([.215,.362,.52,.676,.826]):
        v=1-u;p=a*v*v+c*2*u*v+b*u*u
        lamp(*xy(p),(.79,.98,1.1,.96,.79)[j],-13+13*sin(t*.92-1.33-j*.58),t,j)

def oasis(d,t):
    # The second tree falls half a step back as the camera draws level.
    far=1958+11*(1-exp(-47*d*d))+4*(d+sqrt(d*d+.0025)-.05)
    with at(-12*d+10*(sqrt(d*d+.04)-.2),0):
        with at(far,815,.88,0):
            b=palm(t+1.49,False)
        with at(PALM_X,824):
            a=palm(t,True)
        garland(t,(PALM_X+a[0],824+a[1]),(far+.88*b[0],815+.88*b[1]))

def camel(t,d):
    # The camel walks on a separate phase, the long neck absorbing the landings.
    # Follow the shallow dip in the sand under the two-beat nod.
    ground=604-9*(1-exp(-2*d*d))
    nod=9*cos(2*t-1.45)-8*sin(6.9*d)
    with at(1781+7*sin(t-.84)-3*d,ground+nod,.99,2.1*sin(t-.37)-4):
        outline=('M-48 45 Q-8 39 7 73 C39 142 20 229 134 295 Q183 330 308 331 '
                 'L338 115 Q264 144 212 124 C149 104 147 38 102 -7 Q78 -32 54 -35 '
                 'Q16 -48 -11 -39 Q-50 -33 -79 -7 Q-94 4 -126 7 '
                 'C-149 7 -164 25 -158 41 Q-153 48 -144 48 C-147 61 -115 72 -98 62 '
                 'Q-84 66 -76 59 Q-57 58 -48 45Z')
        whole('M-8 -32 Q-22 -59 14 -68 Q20 -55 13 -32Z',MID,3.8,ROPE)
        # The narrow mane runs down the back of the neck.
        show('M55 -36 Q90 -45 125 -12 L113 -15 Q126 -10 137 10 L127 5 '
             'Q165 39 165 62 L157 57 Q204 114 240 107 L225 101 Q277 114 317 89 L316 185 197 226Z',MID)
        for j in range(11):
            cutline(quad(94+10*j,-24+12*j,128+10*j,-4+13*j,138+10*j,31+10*j),3,0xffd57d62)
        whole(outline,grad(3,124,160,34,[0xffffcb77,0xffe68e54,0xffc56858,0xff975066,0xff754663],[0,.2,.51,.82,1]),4.8,ROPE)
        with at():
            cut(outline)
            wash(-83,0,134,117,0xadffdd88)
            show('M-152 44 Q-116 58 -81 41 Q-57 48 -23 23 Q-11 20 -13 1 Q25 18 36 -32 '
                 'C41 19 15 23 52 57 Q37 45 26 51 Q48 83 63 164 Q73 227 136 260 L108 323 9 202 -10 73 -140 88Z',0x9cb65551)
            show('M10 -35 Q18 -3 -8 17 Q-35 27 -48 8 Q-23 17 -36 -17Z',0x74b25c4d)
            show('M29 -41 Q68 6 90 67 Q139 193 218 200 L364 192 299 42 92 -62Z',0x69a44b5b)
            cutline('M-158 46 Q-162 6 -115 7 Q-93 7 -66 -19 Q-40 -47 32 -44',13,GLOW)
            cutline('M2 56 C33 102 21 256 204 323',20,0xffffbf70)
            cutline('M32 96 Q75 272 188 288',7.1,0xffb75b58)
            for j in range(13):
                x=j*4
                cutline(bez(81+x,-7,123+x,68,102+x,166-j*3,249+x,190-j*4),
                        2.36 if j%2 else 3.2,0x92723857)
            for j in range(11):
                cutline(quad(21+j*2,82+j*7,38+j*4,134+j*10,56+j*7,173+j*10),2.25,0xffae5658)
            for j in range(9):
                nib(-45+j*7,27-j,-65+j*8,58+2*cos(j*3),2.5,0xb198444a)
            cutline('M-160 39 Q-130 35 -113 48 Q-85 60 -64 31',3.4,ROPE)
            cutline('M-141 48 Q-117 60 -95 51',3.7,0xffffb96c)
            show('M-143 31 Q-145 14 -127 21 Q-140 23 -143 31Z',PURPLE)
            cutline('M-150 29 Q-145 13 -129 17',3.3,0xffb35e4f)
            for j in range(4):
                dot(-135+j*6,34+2*cos(j*2),1.3,MID)
            # Eye with a long lid and a catchlight.
            cutline('M-53 -10 Q-36 -32 -10 -19',4,DATE)
            show('M-48 -5 Q-30 -20 -10 -9 Q-23 9 -43 2Z',0xffffc881)
            dot(-32,-4,8.5,0xff4a2b48);dot(-35,-6,2.6,0xffffd68e)
            cutline('M-50 -2 Q-36 -22 -11 -10 L-3 -13',4.4,0xff4a2b48)
            cutline('M-49 1 Q-28 9 -13 -6',2.8,0xff82404f)
            # A blue plaited halter with small brass studs.
            band='M-107 2 Q-83 27 -96 70 M31 -47 Q52 13 -7 74'
            pen(band,15.5,ROPE);pen(band,10.7,LEAF);pen(band,2.3,SHELL)
            for j in range(6):
                dot(-102+9*sin(j*.58),8+j*9,2.4,0xffffc969)
        # Lock of hair between his short, swept-back ears.
        show('M-34 -36 Q-6 -63 21 -51 L9 -54 Q20 -64 52 -46 Q66 -31 48 -32 Q10 -45 -13 -32 L-6 -41Z',MID)
        cutline('M-35 -35 Q-6 -57 26 -45',3.3,LIT)
        with at(47,-27,1,4*sin(t*1.3-.9)):
            whole('M-12 -2 Q-5 -36 42 -43 C45 -16 21 5 1 8',0xffce6e56,4.2,ROPE)
            show('M-5 -2 Q6 -32 33 -34 Q19 -8 3 -7Z',MID)
            cutline('M-10 -8 Q-5 -34 42 -43',4.6,GLOW)
        rein='M-90 35 Q-38 57 25 21'
        pen(rein,9,ROPE);pen(rein,4.2,0xffbb6952);pen(rein,1.4,GLOW)
        for x,y in [(-92,36),(25,21)]:
            dot(x,y,9.2,ROPE);dot(x,y,6.8,BRASS);dot(x-1,y-1,4,GLOW)
        with at(-20,51,1,9*sin(t-1.43)):
            pen('M0 0 Q-2 16 4 25',4,MID)
            dot(2,18,5,PURPLE)
            whole('M-9 39 Q-7 22 3 22 Q13 22 15 40 L20 45 -13 45Z',0xffda8b48,2.6,ROPE)
            dot(3,47,4,PURPLE)
            nib(-4,41,1,24,3,SUN)
        cutline('M-152 39 Q-160 12 -115 10 Q-89 6 -65 -17',5,0xffffd080)
        cutline('M-159 38 C-158 8 -135 10 -112 5 C-92 1 -86 -6 -62 -20 Q-30 -45 -5 -39',4.9,ROPE,.36,.53)
        cutline('M-1 63 Q24 84 39 167',4.8,GLOW)
