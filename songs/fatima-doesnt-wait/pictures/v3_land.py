"""The horizon, windward and lee slopes, the moving ground and the moving chart."""
from hero_ink import *
from hero_dawn import sky,light_motes
from v3_troupe import glass
from v3_actor import PERIOD,STEP,HEIGHT
DUSK=0xff834060
AMBER=0xffe98350
IRIS=0xff55547e
MIDNIGHT=0xff0e1639
HORIZON=0xffd38a8a
MOON=0xffbde0ff

def stopped(f):
    # A stopped drawing resumes one increment past its last position.
    return f-sum(max(0,min(f,b-1)-a) for a,b in ((1611,1617),(1943,1950),(2270,2339),(2378,2387),
                                                     (3078,3086),(3408,3415),(3731,3795),(5145,5249)))
def in_place(f,a):
    return a+stopped(f)-stopped(a)

@platecache
def dune(seed,night):
    r=rng(seed)
    if night:
        top=[0xff956f88,0xff554b7f,0xff353c68,0xff292b57][seed%4]
        lit=tint(top,MOON,.4);shade=tint(top,MIDNIGHT,.51)
        dark=tint(top,MIDNIGHT,.84)
    else:
        top=[0xfff8a968,0xffffc779,0xffffb862,0xffef8757][seed%4]
        lit=tint(top,SUN,.65);shade=tint(top,DUSK,.54)
        dark=tint(shade,0xff44244d,.58)
    p='M-1581 3218 C-1434 1047 -1268 344 -859 269 C-563 242 -185 -19 0 0 C93 9 371 218 851 222 C1328 233 1447 1134 1640 3208Z'
    shadow='M-1581 3218 C-1434 1047 -1268 344 -859 269 C-563 242 -185 -19 0 0 C-134 -5 -37 161 -329 211 Q-1021 351 -1581 3218Z'
    whole(p,grad(0,1,68,492,[lit,top,shade,dark],[0,.23,.62,1]),0)
    with at():
        cut(p)
        show(shadow,grad(-76,-12,-284,357,[top,shade,dark]))
        with at():
            cut(shadow)
            for i in range(55):
                x=-25-11*i
                q=bez(x,0,x-68,127,x-95,184,x-413,276)
                pen(q,r.uniform(1,3.1),alpha(lit,.48 if i%5 else .72))
        for j in range(19):
            x=49+j*23
            pen(bez(x,32,112+x,184,514,204+j*6,805,254+j*9),2.7 if j%4==0 else 1.8,alpha(top,.57))
        for i in range(86):
            x=r.uniform(-705,721);y=r.uniform(126,366)
            nib(x,y,x+r.uniform(22,134),y-2,2,alpha(shade,.55))
    pen('M-798 257 C-503 208 -185 -19 0 0 C93 9 371 218 851 222',3.5,lit)
    cutline('M-515 164 Q-103 -45 22 3 Q-69 -21 -120 103',7,lit)

def ridges(motion,crane,night=False,rise=0):
    # Every row travels at its own depth. The sun remains in front of her.
    for j,(spacing,amp,h,y) in enumerate([(620,.39,99,647),(981,.62,132,703),(1244,.86,197,747)]):
        y+=rise-crane*(84-19*j)
        offset=motion*(.039,.13,.31)[j]+(-139,133,456)[j]
        left=int(math.floor((-spacing*1.65-offset)/spacing))
        for i in range(left,left+int(1920/spacing)+6):
            x=i*spacing+offset
            z=1 if (i+j)%2==0 else -1
            with at(x,y-36*sin(i*9.7-j)+15*cos(i*2.5+j),z*amp,0,h*(.82+.18*cos(i*5))/215):
                dune(64+4*(i%4)+j,night)
def day(d,t,motion=0,crane=0):
    with at(0,-112*crane,1,0,1+.08*crane):
        with at(0,0,1,0,1):
            rect(-1,-10,1922,1414,0xffffce80)
            sky(d,t)
    ridges(motion,crane)
    if crane:wash(195,570,475,295,alpha(SUN,.32*crane))

@platecache
def stars():
    r=rng(1258)
    for j in range(1962):
        x=r.uniform(-542,2653);y=r.uniform(-492,1526)
        d=r.random()
        if j%21:
            dot(x,y,.6+2*d*d,alpha(MOON if j%7 else GOLD,.22+.69*d))
        else:
            k=2+d*5
            wash(x,y,k*4,k*4,0x58badaff)
            star(x,y,k*1.45,LIT if j%5==0 else MOON)
    for i in range(2076):
        x=r.uniform(-619,2510)
        y=423-.32*(x-960)+r.gauss(0,73)
        dot(x,y,r.uniform(.46,1.7),0x68cfdeff)

@platecache
def chart_lines():
    for i in range(1,12):
        r=128*i
        dot(0,0,r,0x5777b3ed,2 if i%4==0 else 1.23)
    for j in range(21):
        with at(0,0,1,j*180/21):
            line(-1560,0,1560,0,0x4978a6ec,1.5)
            if j%4==0:oval(0,0,1290,289,0x7381a5cf,1.33)
    for j in range(240):
        a=j*tau/240
        v=1006-(14 if j%5==0 else 0)
        line(1024*cos(a),1024*sin(a),v*cos(a),v*sin(a),0x8eb0c1d6,2)

def night(d,t,brightness=0,rise=0,drift=0):
    rect(-9,-3,1942,1099,grad(0,0,0,1151,[0xff090f2b,0xff132758,0xff244485,0xff715894,0xffea9293],[0,.35,.69,.91,1]))
    wash(280,494,1033,842,0x584176a4)
    with at(1020+39*d,512+67*rise,1+.024*rise,2*d-15):chart_lines()
    with at(14*d,83*rise,1,-1.15*d):
        stars()
        for j in range(38):
            x=(191*j+71)%2013;y=(397*j+25)%886
            size=(.82+.22*sin(t*.48+5*j))*(6+4*(j%3)+brightness*8)
            wash(x,y,3*size,3*size,alpha(MOON,.38+.38*brightness))
            star(x,y,size,SUN if j%4==0 else MOON,4,.15,.3)
            dot(x,y,size*.21,MILK)
    if brightness:
        wash(751,270,1311,441,alpha(0xff8facfa,.11*brightness))
        with at(14*d,83*rise,1,-1.15*d,op=.68*brightness):stars()
    ridges(drift,0,True,167+363*rise)
    wash(1627,211,173,173,0x6ca2d4ff)
    with at(1627+4*d,211+54*rise,.92,-26):
        show('M0 -92 C-115 -70 -110 85 4 89 Q54 92 83 40 C10 85 -70 -15 0 -92Z',grad(0,-96,0,96,[MOON,MILK,GOLD]))
        for i in range(3):arc(5,-5,103+i*11,103+i*11,39,290,0x77c1e9ff,1.3)

def horizon(y,motion,slope=-.034,wave=1):
    return lambda x:y+slope*(x-750)+wave*(18*sin(.00327*(x-motion))+8*sin(.00629*(x-motion+270)))

def ribbon(fn,low=-105,width=2140,step=24):
    pts=[(x,fn(x)) for x in range(low,low+width+step,step)]
    p=sk.Path();p.addPoly(pts,False)
    return p

def sand(fn,motion,night=False):
    p=ribbon(fn)
    top=fn(960)
    shade=[0xff8581a5,0xff443f70,0xff20234b,0xff131634] if night else [0xffffda87,0xfff19756,0xffb55655,0xff633557]
    h=max(224,1150-top)
    with at():
        q=sk.Path(p);q.lineTo(2240,1422).lineTo(-220,1422).close()
        show(q,grad(0,top-40,0,top+h,shade))
        cut(q)
        for j in range(27):
            d=17+5*j+.33*j*j
            pen(ribbon(lambda x:fn(x)+d+sin(.008*(x-motion)+.15*j)*j*.74,step=47),
                1.65+(j%4)*.43,alpha(shade[0] if j%3 else shade[3],.23))
        r=rng(83)
        for j in range(155):
            depth=r.uniform(3,429)
            x=(r.uniform(0,2510)+motion*(1+depth*.0024))%2510-365
            y=fn(x)+depth
            nib(x,y,x+r.uniform(11,95),y+r.uniform(-3,2),1.6+depth/145,alpha(shade[r.choice([0,2])],r.uniform(.19,.58)))
    pen(p,5,MOON if night else LIT)
    with at(0,-4):pen(p,1.4,0x99756c97 if night else 0x90ffea85)
def road(fn,motion,width=30):
    p=ribbon(fn,step=13)
    with at(0,width*.54):
        pen(p,width*2.45,0x23eb3f48)
        pen(p,width+7,0xff451735)
        pen(p,width,grad(0,0,1764,0,[0xfff83247,0xffb91c40,0xfffe463a,0xffa31233,0xfff13136]))
        pen(p,2.2,0x93ff9867)
    pen(p,3.3,0xffff9264)
    for j in range(25):
        x=(j*91+motion)%2275-175
        a=fn(x)+width*.82
        nib(x,a,x+51,a+fn(x+51)-fn(x),2.4,0xffff7553)
def shadow(x,y,h,w=1,nite=False):
    with at(x,y,h/450):
        col=0x8d10143a if nite else 0x6a703151
        p=poly([(-57*w,0),(68*w,0),(343+88*w,83),(382+54*w,89),(342-68*w,91)],col)
        oval(0,1,93*w,8,col)
        for j in range(5):nib(75*w,13,356+w*62+23*j,88+4*j,2.3,col)
def spray(x,y,z,t,night=False,spurt=1):
    r=rng(188)
    with at(x,y,z):
        for i in range(36):
            u=(t/pi+r.random())%1
            a=r.uniform(11,39)+u*r.uniform(61,170)
            b=-4*u*(1-u)*r.uniform(3,58)*spurt
            nib(a,b,a+r.uniform(4,15),b-u,r.uniform(1.7,5.5),MOON if night else (SUN if i%3 else AMBER))

def front(d,nite=False,level=1):
    # Streaks of the next ridge go by faster than the soles.
    col=0xff1a2145 if nite else 0xff753854
    for j in range(3):
        x=(d*718+j*917)%2880-695
        with at(x,1106+(1-level)*150+42*cos(j*7)):
            p='M-557 119 Q-329 4 -174 -35 Q114 -126 603 21 L687 183 -476 189Z'
            show(p,grad(0,-49,0,119,[alpha(col,.48),col]))
            for k in range(8):nib(-265,-5+k*7,252,14+k*5,2.8,alpha(SAND if not nite else MOON,.32))
