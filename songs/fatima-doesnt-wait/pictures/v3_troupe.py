"""The things she was supposed to leave behind. Local ground is y=0, travel is left."""
from hero_ink import *
import hero_oasis as old
from v3_actor import phase,PERIOD
AQUA=0xff65cbc6
FOAM=0xffecf7cd
SEA=0xff35687e
BRICK=0xffba6254
WOOD=0xff79394a
DATE=0xff57304d
BLUE=0xff324067
BRAID=0xff87474d

@platecache
def fan(half):
    # Independent spring of the two halves, but hundreds of cuts never need recomputing.
    for k,(az,x,y,cy,w) in enumerate([(.68,84,-127,-134,29),(.46,162,-92,-150,40),(.57,224,-31,-110,48),
           (.66,188,53,-84,46),(.91,109,116,-37,39),(.91,55,129,1,31)]):
        j=k*2+(1 if half>0 else 0)
        with at(0,0,half*(.98+.11*sin(4.53*j)),4*sin(3.89*j),.95+.15*sin(1.5*j+.2)):
            old.frond(az,x,y,cy,w,0,j,True)
@platecache
def trunk():
    q='M-40 6 C-29 -129 -99 -263 -94 -424 L-73 -422 C-68 -277 37 -132 31 5 Q17 21 4 16 Q-20 27 -40 6Z'
    whole(q,grad(-90,-151,16,-179,[GOLD,BRICK,WOOD,DATE]),4,DATE)
    with at():
        cut(q)
        for j in range(36):
            u=j/35;y=11-433*u;x=-2-87*smooth(u*.96);m=40-26*u
            pen(quad(x-2*m,y-.73*m,x,y+.63*m,x+1.8*m,y-.81*m),3.1,DATE)
            nib(x-m,y-7,x+m*.65,y+4,4.3,0xb5f5a055)
            nib(x-m,y-11,x-m*.65,y+6,5,SAND)
        for j in range(8):
            pen(bez(-38+10*j,18,-31+11*j,-121,-95+5*j,-263,-91+2*j,-420),2,0x90f79b66)
        pen('M-39 11 Q-35 -86 -66 -204 Q-100 -356 -94 -418',10,LIT)
    for j in range(19):
        x=-4-85*smooth(j/20);y=-j*19;side=(-1)**j;w=33-23*j/20
        show(quad(x+side*w,y,x+side*(w+9),y-8,x+side*(w+7),y-21).lineTo(x+side*(w-13),y-11).close(),BRAID)

def palm(t,up=1,small=False):
    bob=6*cos(t*2-.33)-17*(1-cos(2*t))*up
    lean=3.6*sin(t-.8)+4*(1-up)
    if up>=1:old.roots(t,bob)
    else:
        # The first root pulls free, leaving an empty socket with a rim of sand.
        oval(-77,-2,58,13,0xff793a50)
        arc(-77,-2,58,13,0,175,GOLD,6)
        old.root_arm(complex(13,-144+bob),complex(28,-77),complex(33,-6),1,True)
        with at():
            clip(-266,-390,537,392)
            old.root_arm(complex(-12,-144+bob),complex(-46-up*66,-68-up*57),
                         complex(-77-52*up,20-up*112),-16*up)
        for j in range(26):
            u=seg(up*1.7,j*.012,1.32)
            a=-77+sin(13*j)*(22+91*u)
            nib(a,-max(0,sin(pi*u)*(22+j*3)),a+10,-max(0,sin(pi*u)*(22+j*3))+1,4,LIT)
    with at(0,-151+bob,1,lean*.63):
        trunk()
        with at(-81,-422,1,1.7*lean):
            for side in (-1,1):
                with at(0,0,1,side*(4+4*small)*sin(t*1.76-.5*side)):fan(side)
            for j in range(7):
                x=-27+j*9;y=12+7*sin(j*4)
                oval(x,y,8,15,DATE);nib(x-3,y+6,x-5,y-11,3,SAND)
            if small:
                # Two pale streamers tied to a brass ring identify the last tree in the dark.
                for j in (0,1):
                    y=70+23*j+13*sin(t+j)
                    p=bez(2,27,64,10,59,y,144,y-32)
                    pen(p,18,KEY);pen(p,13,LIT if not j else AQUA);pen(p,2,WOOD)
                dot(4,29,14,KEY);dot(4,29,10,GOLD)
        pen('M-98 -368 Q-83 -359 -61 -367',8,WOOD)
        pen('M-98 -371 Q-83 -362 -61 -370',3,LIT)
    return complex(0,-151+bob)+complex(-79,-366)*complex(cos(radians(lean*.63)),sin(radians(lean*.63)))

def glass(x,y,s,a,t,j,power=1):
    if power>=.999:
        old.lamp(x,y,s,a,t,j)
        return
    with at(x,y,s,a):
        pen('M0 -2 L0 19',3.8,BLUE)
        dot(0,11,4.5,SAND,2)
        if power>0:wash(0,39,82,81,alpha(GOLD,.9*power))
        whole('M-14 28 L-19 48 Q-16 65 -7 67 L7 67 Q16 64 19 48 L14 28Z',
              grad(-17,40,17,40,[tint(0xff416898,GOLD,power),tint(0xff172948,SUN,power),tint(0xff15203d,SAND,power)]),3,0xff9b7891)
        pen('M-7 29 Q-15 56 -6 65 M7 29 Q15 56 6 65',2.5,0xff98728a)
        whole('M-20 28 Q-5 17 -6 12 L6 12 Q5 17 20 28 Q16 33 -20 31Z',0xff654765,3,0xff282444)
        pen('M-15 27 L12 27',2.1,0xffbf8b76)
        whole('M-14 64 L16 64 Q10 73 0 75 Q-10 72 -14 64Z',0xff89616d,3,0xff272041)
        dot(0,76,4,0xff938696)
        nib(-13,47,-6,34,3,0xffa4c9e5)
        if power>0:star(0,45,14,alpha(SUN,power))

def garland(first,last,t,sag=94,size=1,power=1,n=7,kick=0):
    a,b=first,last
    c=(a+b)*.5+complex(0,2*sag+31*sin(1.96*t-.8)+kick)
    q=quad(*xy(a),*xy(c),*xy(b))
    pen(q,6*size,0xff46253f)
    with at(0,-1.7*size):pen(q,2.1*size,0xffe9a054)
    lights=[]
    for j in range(n):
        u=(j+1)/(n+1);v=1-u
        p=a*v*v+2*c*u*v+b*u*u
        angle=-12+32*sin(1.04*t-.43*j-1.4)+7*sin(2*t-.66*j)+.19*kick
        s=size*(.78+.26*sin(pi*u))
        glass(*xy(p),s,angle,t,j,power)
        lights.append(p+44j*s*complex(cos(radians(angle)),sin(radians(angle))))
    return lights

def water(t,x,y,d=1,seed=0):
    r=rng(336+seed)
    with at(x,y,d,0,1):
        wave=sin(2*t-.6)
        p=bez(-31,3,8,-3,19,-47-18*wave,46,-29-15*wave,65,-17-13*wave,56,10,82,23,
              59,14,54,-11,37,-5,7,-1,1,22,-31,11)
        whole(p,AQUA,2.9,SEA)
        pen(bez(-31,2,8,-3,19,-47-18*wave,46,-29-15*wave),4,FOAM)
        for j in range(18):
            u=(t/pi+r.random())%1
            z=r.uniform(6,12)*(.38+.62*(1-u))
            a=44+u*r.uniform(75,135);b=-17-4*u*(1-u)*r.uniform(4,97)+u*u*141
            with at(a,b,z,degrees(atan2(271*u-89,101))):
                whole('M-1.5 0 Q.3 -1.6 .9 0 Q.3 1.6 -1.5 0Z',AQUA,.23,SEA)
                oval(-.08,-.25,.51,.21,FOAM)

def runner_leg(hx,hy,t,l,side,ink,color,shoe):
    v=(t/pi+side)%2
    if v<.82:
        angle=0
        x=hx+(.5-v/.82)*-l;y=-8
    else:
        u=(v-.82)/1.18
        x=hx+l*(.5-smooth(u));y=-8-l*.43*sin(pi*u);angle=-24*sin(tau*u)
    kx=hx+.44*(x-hx)-l*.33*sin(pi*min(1,max(0,(v-.82)/1.18)))
    ky=hy*.47+y*.53
    p=quad(hx,hy,kx,ky-7,x,y)
    pen(p,17,ink);pen(p,10,color)
    with at(x,y,1,angle):
        whole('M-8 -5 Q-25 -5 -29 6 L12 6 9 -6Z',shoe,3.2,ink);nib(-24,2,3,-2,3,GOLD)

@platecache
def stone():
    p='M-144 -196 L144 -196 140 -83 Q0 -31 -140 -83Z'
    whole(p,grad(-140,-144,146,-144,[GOLD,0xffe69660,BRICK,0xff7b4865,DATE]),6,KEY)
    with at():
        cut(p)
        for j in range(5):
            y=-211+j*32
            pen(quad(-148,y,0,y+44,148,y),4,DATE)
            pen(quad(-148,y+4,0,y+48,148,y+4),2,SAND)
            for i in range(7):
                x=-145+47*i+20*(j%2)
                z=y+22*(1-(x/146)**2)
                line(x,z,x+1,z+32,DATE,3.6)
                for k in range(4):nib(x+5+k*6,z+8,x-1+k*6,z+27,2.4,0x82713a4e)
    for side in (-1,1):
        x=side*115
        rect(x-10,-369,22,192,grad(x-10,0,x+10,0,[GOLD,WOOD,DATE]),0,4)
        rect(x-10,-369,22,192,KEY,3,4)
        for j in range(4):line(x-13,-336+j*5,x+13,-338+j*5,LIT,2.8)
    whole('M-165 -363 Q-129 -371 -84 -398 L-23 -435 0 -439 Q72 -383 164 -363 L162 -351 -165 -351Z',
          grad(-161,-399,147,-391,[GOLD,BRICK,DATE]),5)
    for j in range(21):nib(-154+15*j,-357,0,-429,3.2,WOOD if j%2 else SAND)
    line(-153,-357,149,-357,LIT,4)
    oval(0,-195,154,26,KEY)
    oval(0,-195,149,22,SAND)
    oval(0,-193,134,17,DATE)
    oval(-6,-188,121,11,SEA)
    for j in range(4):nib(-99+13*j,-191+3*j,98-7*j,-191+3*j,2.5,AQUA)
    whole('M-154 -197 Q0 -149 154 -197 L154 -171 Q0 -127 -154 -171Z',grad(-149,-171,155,-171,[SUN,SAND,COPPER,WOOD]),4)
    pen(quad(-149,-191,0,-150,149,-191),3,LIT)
    for i in range(14):
        x=-141+21.4*i;y=-193+21*(1-(x/151)**2)
        line(x,y,x+3,y+21,WOOD,2.8)

def well(t,slosh=1):
    bob=-37*sin(t)**2
    for i in (0,1):runner_leg(79-158*i,-83+bob,t,98,i,DATE,COPPER,WOOD)
    with at(0,bob,1,4*sin(t)):
        stone()
        with at(0,-346,1,55*sin(t-.7)):
            dot(0,0,21,KEY);dot(0,0,16,COPPER)
            for j in range(6):
                with at(0,0,1,60*j):line(0,0,0,15,DATE,3)
            dot(0,0,6,GOLD)
        with at(0,-346,1,26*sin(t-.41)+13):
            line(0,8,0,76,KEY,6);line(-1,9,-1,73,GOLD,2.4)
            arc(0,98,32,30,179,363,DATE,5)
            whole('M-36 94 L-31 143 Q0 155 31 143 L36 94Z',grad(-36,93,32,94,[GOLD,COPPER,WOOD]),5)
            oval(0,94,35,6,SEA);oval(0,94,36,7,KEY,4)
            pen('M-33 106Q0 118 33 106 M-31 134Q0 145 31 134',3.5,KEY)
            if slosh>.5:
                with at(25,93,.5):water(t,0,0,1,2)
        if slosh:water(t,118,-194,1)

def tent(t):
    bob=-34*sin(t)**2
    for i in (0,1):runner_leg(86-152*i,bob-92,t,137,i,KEY,SAND,WOOD)
    with at(0,bob,1,5.5*sin(t-.2)):
        line(-23,-331,-23,-422,KEY,7)
        b=9*sin(t*1.5)
        whole(bez(-22,-422,35,-400,49,-446+b,112,-404-b,75,-402,76,-365+b,-22,-385).close(),AQUA,4)
        pen(quad(-20,-407,41,-418,79,-407-b),3,SUN)
        p='M-154 -223 Q-68 -284 -23 -374 Q21 -297 150 -225 L178 -65 Q31 -19 -162 -88Z'
        whole(p,grad(-147,-222,176,-176,[LIT,COPPER,BERRY,DATE,BLUE]),5)
        with at():
            cut(p)
            for i in range(-8,10):
                u=i*23
                pen(quad(-23,-377,.74*u,-229,u,-28),12,SAND if i%2 else 0xb15a243d)
        whole('M-14 -243 L117 -55 Q64 -30 -101 -67Z',DEEP,5)
        for j in range(4):nib(-14,-220,83-j*38,-68,7,0xff653654)
        # The two canvas flaps lift and gather in brass loops.
        for side in (-1,1):
            s=side
            with at(-14,-235,s,0,1):
                rise=49+29*s*cos(t+.21)
                p=bez(0,0,87,79,59,128-rise,165,139-rise,145,116-rise,122,50,140,6).close()
                whole(p,grad(0,0,153,111,[SUN,GOLD,BRICK,BERRY]),4.5)
                for j in range(6):
                    pen(bez(12+j*14,10,60+j*12,57,81+j*9,108-rise,160,136-rise),4,WOOD if j%2 else LIT)
                pen(quad(142,11,188,43,157,131-rise),15,KEY)
                pen(quad(142,11,188,43,157,131-rise),9,COPPER)
                dot(159,135-rise,14,DATE);dot(158,134-rise,9,GOLD);dot(156,132-rise,4,WOOD)
                pen(quad(157,139-rise,163,171-rise,159,196-rise),5,BLUE)
                for j in range(-2,3):nib(159,179-rise,156+5*j,210-rise+4*sin(j),7,AQUA)
        whole('M-173 -225 Q-39 -202 169 -225 L166 -186 Q-26 -152 -174 -190Z',BLUE,4.5)
        for i in range(-7,8):
            x=i*22;y=-188-15*(i/7)**2
            poly([(x-10,y),(x,y-12),(x+10,y),(x,y+12)],GOLD);dot(x,y,4,BERRY)
        pen('M-167 -221Q0 -195 162 -221',4,SUN)
        pen('M-169 -192Q0 -159 161 -190',4,SAND)

@platecache
def blanket():
    whole('M-96 -304 Q7 -281 109 -304 L131 -205 Q22 -161 -109 -199Z',
          grad(-68,-304,119,-201,[0xff41637a,BLUE,DEEP]),4)
    pen('M-89 -291 L-97 -207 Q10 -176 119 -211 L102 -293',6,GOLD)
    pen('M-87 -278 L-91 -213 Q4 -190 112 -217 L99 -278',2.6,AQUA)
    for j in range(7):
        x=j*26-69;y=-242-9*cos(j*.98)
        poly([(x,y-24),(x+13,y),(x,y+24),(x-13,y)],0xffcb6848 if j%2 else SAND)
        star(x,y,10,SUN)
    for j in range(18):
        x=j*12-92;y=-187-15*((j-8)/8)**2
        nib(x,y-4,x+3,y+16,6,GOLD if j%2 else BRICK)
    whole('M-101 -323 Q6 -305 107 -330 L113 -298 Q0 -274 -105 -294Z',WOOD,5)
    pen('M-98 -311Q6 -291 107 -316',4,GOLD)

def camel(t,rider=False):
    from v3_gait import legs
    hop=10.6*cos(2*t-.61)-6
    legs(t,hop)
    with at(0,hop,1,1.96*sin(t-.26)):
        tail=28*sin(t-.1)
        p=bez(100,-280,165,-271,159,-193,194,-171+tail)
        pen(p,10,DATE);pen(p,4,SAND)
        nib(185,-194+tail,220,-159+tail,21,DATE)
        # The same eye, bell, mane and blue plait as the close at 1680.
        with at(-184,-392,.577):
            with at(-1781,-604):old.camel(t,0)
        q=('M-108 -277 Q-71 -292 -53 -329 C-43 -354 12 -369 42 -336 '
           'Q65 -305 110 -293 C161 -273 155 -196 104 -184 Q11 -128 -92 -181 Q-136 -198 -108 -277Z')
        whole(q,grad(-116,-274,144,-212,[0xfff9b369,0xffd17656,0xffb95c59,0xff864265]),4.2,DATE)
        with at():
            cut(q)
            for i in range(19):
                x=-118+15*i
                nib(x,-222,x+29,-151,2.5,0x8c71395b)
            pen('M-102 -289 Q24 -399 97 -296',9,LIT)
        blanket()
        if rider:
            with at(9,-321,.414,-5+8*sin(t-.59)):
                palm(t*.52,1,True)
            whole('M-74 -328 Q3 -302 79 -336 L72 -306 Q9 -282 -72 -303Z',BRICK,4)
            pen('M-71 -322 Q9 -299 74 -330',4,LIT)
        else:
            for j in (0,1):
                with at(-54+92*j,-334,1,-3+7*j):
                    rect(-43,-41,86,60,SAND if not j else COPPER,0,10)
                    rect(-43,-41,86,60,WOOD,4,10)
                    for i in [-27,24]:line(i,-41,i,17,DATE,6)
                    nib(-37,-33,33,-36,5,LIT)

@platecache
def midnight():
    p='M-162 13 C-191 -37 -139 -74 -100 -69 C-65 -134 20 -121 55 -86 C125 -108 161 -47 154 -26 C218 60 109 100 43 84 Q-6 134 -61 88 C-115 105 -187 72 -162 13Z'
    whole(p,radial(-62,2,216,[0xff4d3974,0xff181c46,0xff191739]),5,0xffd78066)
    with at():
        cut(p)
        r=rng(381)
        for i in range(127):
            x=r.uniform(-162,170);y=r.uniform(-104,96)
            star(x,y,r.uniform(2,10) if i%8==0 else 2.4,MILK if i%3 else SAND)
        for i in range(17):nib(-188,39+i*5,144-9*i,39+i*5,2.7,0x97865689)
        wash(36,-6,77,75,0x67f8bf51)
        whole('M45 -52 C-15 -51 -21 42 46 44 Q73 43 89 18 C43 49 13 -17 45 -52Z',SUN,1,GOLD)
        star(-80,-16,19,SUN);wash(-80,-16,43,43,0x62ffe984)
def kite(a,t):
    b=a+complex(213+38*sin(.66*t),-195+29*sin(.7*t))
    p=curve(a,a+129-14j,b-108+113j,b)
    pen(p,4,BLUE);pen(p,1.3,SAND)
    with at(*xy(b),1,-11+5*sin(t*.81)):
        for j in (0,1):
            p=bez(32,0,144,-82,231,56*sin(t+j),280,26+54*sin(t-.88+j))
            pen(p,9,DATE);pen(p,5,GOLD if j else 0xff986998)
        midnight()
    return b
