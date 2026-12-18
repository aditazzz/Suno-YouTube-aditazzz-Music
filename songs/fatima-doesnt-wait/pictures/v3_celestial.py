"""Travel in the chart. Separate planes for sky engraving, luminous dust, moving stars and foil."""
from v3_land import *

@platecache
def sickle():
    # Lit edge, earthshine, the incised parallels and a spray of holes in the copper.
    wash(0,0,229,224,0x8096ceff)
    wash(-25,32,138,138,0x7bffb656)
    dot(0,0,100,grad(0,-105,13,118,[0xff192957,0xff365592,0xff696fa3,0xffeb98a0]))
    dot(0,0,101,0x87acd6ff,.8)
    with at():
        cut(sk.Path.Circle(0,0,100))
        r=rng(4354)
        for i in range(71):
            x=r.uniform(-93,94);y=r.uniform(-95,97)
            rr=r.uniform(1.4,14)
            dot(x,y,rr,0x133e437c)
            arc(x,y,rr,rr,130,264,0x406ec2df,.6)
        for j in range(44):
            y=j*4.5-96
            nib(-104,y,124,y-11,1.1,0x407bc0dd)
    # The horns point toward the same upper right as the small crescent on the page.
    q='M-28 -96 C-122 -71 -134 72 -23 98 Q60 117 95 30 C13 97 -95 -9 -28 -96Z'
    show(q,grad(-46,-92,-11,105,[0xffcbeaff,0xffffffde,0xffffffc5,0xffffca74]))
    with at():
        cut(q)
        for j in range(55):
            y=j*3.8-102
            nib(-103,y,128,y-6,.82,0xa1d69865)
        for i in range(27):
            x,y=r.uniform(-91,49),r.uniform(-90,96)
            dot(x,y,r.uniform(.49,3.2),0x4dc88473)
    cutline('M-28 -96 C-126 -59 -133 75 -23 98 Q60 117 95 30',2.1,MILK)
    cutline('M-28 -96 C-98 -10 11 97 95 30',1.3,SUN)
    for i in [0,1,4]:arc(0,0,105+2.3*i,105+2.3*i,42,270,0x92cdeaff,.73)
    for i in range(90):
        a=6.28*i/90
        k=111 if i%5 else 125
        nib(106*cos(a),106*sin(a),k*cos(a),k*sin(a),.85,0x89c6eaff)
    star(-75,72,12,SUN,4,.18,.18)
    wash(-75,72,24,24,0xaffff2af)

@platecache
def river():
    # A galactic arm follows the sweep of the road, with thousands of minute cutter's marks.
    r=rng(34593)
    def wave(x):
        return -.293*x+71*sin(x*.003-1.54)-52*cos(x*.0052+.66)
    for j in range(23):
        x=-2120+199*j
        with at(x,wave(x),1,-22):
            wash(0,0,539,188+51*sin(j*.75),0x204473fc if j%3 else 0x286bbce9)
            wash(0,18,324,104+17*cos(j*.85),0x29bc95f4)
            wash(65,0,313,46,0x2a8ebedf)
    for j in range(17):
        q=sk.Path()
        for i in range(170):
            x=-2100+i*25;y=wave(x)+(j-9)*12+18*sin(.019*x+.73*j)
            if not i:q.moveTo(x,y)
            else:q.lineTo(x,y)
        pen(q,.88,0x3489a9de)
    for j in range(3758):
        x=r.uniform(-2210,2210)
        y=wave(x)+r.gauss(0,79 if j%3 else 136)
        rad=.31+2.8*r.random()**2
        dot(x,y,rad,alpha(0xffcef4ff if j%6 else MILK,r.uniform(.31,.94)))
        if j%62==0:
            wash(x,y,26,26,0x6789d0ff)
            star(x,y,7+2*rad,MILK if j%4 else 0xffdcecff,4,.14,.25)
    for i in range(26):
        x=-1826+i*143
        y=wave(x)+r.uniform(-168,148)
        if i%4!=0:
            pen(quad(px,py,(px+x)*.5,(py+y)*.5-9,x,y),1.5,0x89accefb)
        px=x;py=y
        dot(x,y,10,0x92c7d6ff,1.7);star(x,y,10,MILK,4,.13,.07)
def vault(d,t,wind,fire=.2,elevation=0,moon=(1635,215,106),tilt=0,band=None,depth=1):
    rect(-17,-13,1994,1144,grad(-42,0,77,1139,[0xff060c27,0xff0c1a43,0xff1d3979,0xff415c99,0xffd58a9b],[0,.21,.56,.86,1]))
    wash(526,476,1131,843,0x492570ba)
    # The pole stays put while the concentric chart and visible stars overtake it.
    with at(1166+134*sin(d*.97),541+48*elevation,1.026,-19+tilt+6*d):chart_lines()
    shift=412*math.tanh(.00039*wind)
    with at(960+shift,540+32*elevation,1.14,-3.2*d+tilt*.37):
        with at(-960,-540):stars()
    if band is None:band=(878,485,1)
    x,y,k=band
    with at(x+wind*.138,y,k,tilt-3.8*d,op=.28+.7*fire):river()
    for j in range(68):
        a=.32 if j%4 else .63
        x=(j*379+73+wind*a)%2516-275
        y=68+(j*311)%873+58*elevation-52*d*(.12+.097*(j%4))
        size=(.72+.27*sin(t*.73+j*3.12))*(5+3*(j%3)+fire*7)
        if j%9==0:size*=1.63
        wash(x,y,3.2*size,3.2*size,alpha(0xffbddeff,.25+.32*fire))
        star(x,y,size,SUN if j%5==0 else MOON,4,.14,.14)
        dot(x,y,size*.23,MILK)
    x,y,m=moon
    with at(x,y,m/100,tilt-8):sickle()
    if fire:
        wash(624,538,1364,563,alpha(0xff86c2ff,.14*fire))
    if depth:
        ridges(wind*1.32,0,True,149+351*elevation)
def near_sparks(t,m,fn,scale=1,hot=False):
    # Successive grains cross the lens on two planes. Their origins are below the path.
    r=rng(66176)
    for j in range(84):
        z=.79 if j%3 else 1.44
        x=(r.uniform(0,2398)+m*z)%2398-231
        y=fn(x)+z*r.uniform(5,333)
        v=2.5+10*r.random()**3
        rad=scale*v*(.63+.32*sin(.67*t+j))
        col=0xffffaf82 if hot or j%4==0 else MOON
        star(x,y,rad,col,4,.19,.32)
        if rad>6:
            wash(x,y,rad*2.85,rad*2.86,alpha(col,.31))
            nib(x-3*rad,y,x+1.55*rad,y,2.3,alpha(col,.67))
def silkroad(fn,m,w=30):
    # The red line throws a warm reflection onto the spray below it.
    path=ribbon(fn,step=18)
    for k in (6.1,3.6):
        with at(0,w*.66):
            pen(path,k*w,0x16ff4047)
    road(fn,m,w)
    with at(0,w*.964):
        pen(path,2.1,0xffec682f)
    for j in range(3):
        with at(0,w*(1.4+.48*j)):
            pen(path,3-j*.65,alpha(0xffdf655a,.67-.16*j))
    for j in range(20):
        x=(201*j+m*(1+.27*(j%3)))%2770-437
        y=fn(x)
        v=43+34*(j%6)
        nib(x,y+.35*w,x+v,fn(x+v)+.35*w,1.4+.067*w,0xffffa172)
def falloff(fn,m,near=False):
    # The sand below the line. Moving micro-ridges carry across a cut without resetting the sky.
    from v3_travel import eddies
    sand(fn,m,True);eddies(fn,m,True,.76 if near else 1)
