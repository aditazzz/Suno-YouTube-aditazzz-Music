"""The camera meets the company at road level, flies up with them and falls back to the map."""
from v3_parade import *
from v3_celestial import vault,near_sparks,silkroad,falloff,sickle,river
from v3_actor import knit
from v3_sleeves import local
from v3_hanging import leap
def pool(x,y,h,*_):
    oval(x,y+3,max(12,h*.14),min(6,h*.011),0x63170927)
# Cast shadows on a path the width of the ribbon, never out into the sky.
on_road=local(caravan,shadow=pool)
on_foot=local(walk,shadow=pool)

def slope(fn,x,w=62):
    return degrees(atan2(fn(x+w)-fn(x-w),2*w))
def in_saddle(t,up,small):
    # Blue streamers catch the moon. Keep the saddle and the root tips in the same space.
    light=[1.16,.06,0,0,.03, .02,1.24,.04,0,.065, 0,.05,1.13,0,.06, 0,0,0,1,0]
    wash(-63,-472,279,269,0x688ed5ff)
    A.c.saveLayer(None,sk.Paint(ColorFilter=sk.ColorFilters.Matrix(light)))
    with at(0,0,1.09):
        leap(t,up,small)
    A.c.restore()
    a=complex(-84,-563)*rotate(3.23*sin(t-.8))
    wash(*xy(a),110,87,0x56ffcb65)
    star(*xy(a),24,LIT,4,.13)
mounted=local(cast.camel,palm=in_saddle)
def mount(x,z,fn,t,kind='palm',weight=1,go=False):
    y=fn(x)
    a=slope(fn,x,88*z)
    heel=complex(x,y)
    pool(x,y,(697 if kind=='palm' else 463)*z,1.27,True)
    impact(x+42*z,y,1.28*z,t,True)
    spray(x+57*z,y,z,t,True,1.49)
    with at(x,y,z,a):
        with lighting('night',weight):
            if kind=='camel':(mounted if go else cast.camel)(t,go)
            elif kind=='palm':return heel+z*rotate(a)*leap(t)
            else:getattr(cast,kind)(t)
def low(f):
    g=in_place(f,3026);t=phase(g,3064);d=(g-3026)/30;k=seg(g,3026,3112)
    # A shallow arc away from her heels and under the first two crowns.
    u=.52*k+.48*smooth(k)
    m=1694*d-98*sin(t)
    vault(d*1.3,t,m,.16,.12,moon=(957+292*k,353-122*u,272-85*k),tilt=-8+11*k,band=(385,677,1.06))
    h=947-88*k+12*cos(2*t-.52)
    fn=horizon(h,m*.76,-.091+.137*k,.52)
    beyond(m*.85,t,fn,True,.82)
    falloff(fn,m,True)
    silkroad(fn,m,97-53*k)
    # A second contour at road height makes the landing foot read against red.
    path=ribbon(fn)
    with at(0,4):pen(path,8,0xfffe9774)
    x=449-206*u+49*sin(t*.36)
    z=3.43-2.04*u-.287*sin(pi*u)
    pa=1474-779*u
    ca=2476-1286*u
    pb=3340-1509*u
    if ca<2500:
        mount(ca,1.92-.63*u,fn,t-1.33,'camel',.87)
    a=mount(pa,2.31-.93*u,fn,t-.59)
    b=mount(pb,2.16-.829*u,fn,t-1.77)
    cast.garland(a,b,t,23+17*u,2.08-.72*u,1,6)
    # The held world does not steal a step from her.
    x-=7*(f-g)
    on_foot(f,x,z,fn,True)
    impact(x+z*48,fn(x),z*1.23,phase(f,3064),True)
    near_sparks(t,m*1.21,fn,1.38,True)
    front(d*2.72,True,.64)
    brush(g,3050,True,-108,1.26,162)

def lift(f):
    from v3_starlight import rider
    k=seg(f,3119,3229);t=phase(f,3064);d=(f-3119)/30
    s=.33*k+.67*(1-(1-k)**1.84)
    a=ease(k,.05,.95)
    m=986*d
    vault(d,t,.69*m,.18+.37*a,.08+.37*a,(1646-324*k,255+113*k,167+61*k),-3+16*k,(368,643,1.06))
    # Dunes fall below a ribbon which peels away from its near end first.
    floor=horizon(901+106*s+7*cos(2*t),.75*m,-.027,.91)
    beyond(m,t,floor,True,.79)
    falloff(floor,m)
    z=1.091*(.341**s)
    x=414-166*s-56*k
    def ramp(u):
        climb=(636-u*.234+26*sin(.003*u+d*.96))*a
        return mix(floor(u),957+.018*(u-810)+22*sin(.0029*u+d*1.16),a)-climb
    if a>0:
        wash(x+157,578,747,609,alpha(0xff7e9cff,.33*a))
        for j in range(3):
            q=ribbon(lambda u:ramp(u)+74+19*j)
            pen(q,2.4 if not j else 1.5,alpha(0xffde574d,a*(.42-j*.091)))
    silkroad(ramp,m,42-24*s)
    near_sparks(t,m,ramp,.54+1.1*a)
    if k>.12:
        # The board occupies the clear strip above the midpoint of the swinging cord.
        # Perspective brings the two crowns closer together as the camera retreats.
        rider(x+z*(1611-105*sin(4*k)),155-44*s+6*cos(.62*t),.355-.149*s,
              -17+7*sin(t*.47),ease(k,.12,.28))
    on_road(f,x,z,ramp,night=True)
    on_foot(f,x,z,ramp,True)
    front(d*2,True,1-.37*s)
    brush(f,3134,True,-118,1.03,169)

def below(f):
    t=phase(f,3064);k=seg(f,3229,3338);d=(f-3229)/30
    s=.27*k+.73*ease(k,.05,.83)
    z=.254+1.16*s
    m=855*d-24*sin(2*t-.5)
    vault(d*1.16,t,m,.28,.04,(1514+361*k,268-519*s,124+72*k),-5-22*s,(-233,552-233*s,1.27))
    fn=lambda x:209+117*sin(x*.0023)-722*ease(k,0,.52)
    # Tilt from their glowing line right down to his one lamp.
    if k<.56:
        silkroad(fn,695*d,18)
        near_sparks(t,m,fn,.86)
        on_road(f,-107-1466*k,.39,fn,True)
    base=horizon(878+33*s,671*d,.025,.91)
    beyond(m*1.56,t,base,True,1.13)
    falloff(base,m)
    x=1315-445*s-173*k
    foot=base(x)
    shadow(x,foot,z*361,1,True)
    mapreader(seg(f,3250,3329),x,foot,z,True)
    wash(x+147*z,foot-213*z,288*z,281*z,0x57ffae51)
    for j in range(17):
        u=x+74*z+51*j*z
        oval(u,base(u)+15*z+7*(-1)**j,13*z,4*z,0xff373462)
    front(d*1.89,True)
    if k>.76:
        # The travelling cord takes us back up to the sky with the next downbeat.
        p=ease(k,.76,1)
        with at(-911+811*p,1386-1046*p):cast.garland(-198-291j,3187-202j,t,124,4.11,1,6)
    brush(f,3257,True,-105,1.2,154)

def close(f):
    from v3_walkclose import portrait_stride
    g=in_place(f,3338);t=phase(g,3064);d=(g-3338)/30;k=seg(g,3338,3443)
    m=d*1012
    vault(d*1.16,t,m,.33,.38,(1297+374*k,266+75*sin(4*k),135),-8+12*k,(159,522,1))
    fn=horizon(921+19*cos(2*t-.6),m,.041-.067*k,.75)
    silkroad(fn,m,25)
    near_sparks(t,m,fn,1.12)
    x=1831-212*k+111*cos(t*.39)
    a=mount(x,1.19+.16*k,fn,t+.33,'palm',.81)
    cast.garland(a,a+1081+141j,t,119,1.62,1,5)
    # One lamp travels at the edge of the lens, its chain swings with the brass mount.
    q=complex(66+86*k+68*sin(2.1*d),108+124*cos(1.53*d))
    line(q.real-142,-359,*xy(q),cast.DATE,11)
    line(q.real-141,-357,*xy(q),0xffdd7351,3.6)
    cast.glass(*xy(q),4.19,-21+12*sin(t),t,0,1)
    hue=phase(f,3064)
    z=.923+.111*k
    x=822-91*k+81*sin(1.6*d)-2.7*(f-g)
    y=376+13*cos(2*hue-.6)+10*sin(d)
    portrait_stride(f,x,y,z,hue)
    wash(x-177,y+49,191,283,0x53ffae45)
    wash(x+285,y+78,318,229,0x229fe6ff)
    with at(x,y+bob(hue)*z,z,turn(hue)):
        for j,(cx,cy,rx) in enumerate([(-118,56,46),(21,62,58)]):
            with at(cx,cy):
                cut(sk.Path().addOval(sk.Rect.MakeLTRB(-rx,-33,rx,32)))
                for i in range(6):
                    u=(i*26+44*d+12*j)%130-68
                    star(u,-14+13*sin(.065*u+.45*j),5+3*(i%2),MOON)
    brush(g,3365,True,-96,1.09,137)
    brush(g,3415,True,-139,1.24,130)

def extinguish(f):
    d=(f-3449)/30;k=seg(f,3449,3503);t=phase(f,3064)
    power=int(f<3476)
    flare=ease(f,3476,3486)
    m=1152*d
    vault(d,t,m,.17+.83*flare,.28,(1521+167*k,321-136*k,134),6*k,(420,653-167*k,1.21))
    fn=horizon(937-94*k+13*cos(2*t-.48),m,-.057+.118*k,.62)
    silkroad(fn,m,36-14*k)
    near_sparks(t,m,fn,1.02)
    a=mount(139-547*k,1.61-.29*k,fn,t-.3,'palm',.12+.87*power)
    b=mount(2466-671*k,1.57-.23*k,fn,t-1.6,'palm',.12+.87*power)
    cast.garland(a,b,t,223+68*cos(pi*k),3.91-.66*k,power,6)
    brush(f,3462,True,-104,1.28,152)

@contextmanager
def silhouette(deep=False):
    # Keep a faint blue tone in the camel's cloth and on the knuckles of the roots.
    v=.049 if deep else .083
    tone=[v*.82,0,0,0,.027, 0,v*.8,0,0,.052, 0,0,v,0,.143, 0,0,0,1,0]
    A.c.saveLayer(None,sk.Paint(ColorFilter=sk.ColorFilters.Matrix(tone)))
    try:yield
    finally:A.c.restore()

def border_light(draw):
    # Register a single edge against the sky. The moving cord and every foot share this drawing.
    r=sk.PictureRecorder();c=A.c
    A.c=r.beginRecording(sk.Rect.MakeLTRB(-30,-30,1950,1110))
    try:draw()
    finally:A.c=c
    pic=r.finishRecordingAsPicture()
    ink=sk.ColorFilters.Blend(0xb1a8dffe,sk.BlendMode.kSrcIn)
    dst=sk.ImageFilters.ColorFilter(ink,sk.ImageFilters.Dilate(3.2,3.2))
    c.saveLayer(None,sk.Paint(ImageFilter=dst))
    c.drawPicture(pic)
    c.restore()
    with silhouette(True):c.drawPicture(pic)
def skyline(f):
    k=seg(f,3503,3558);d=(f-3503)/30;t=phase(f,3064)
    lift=.51*k+.49*(1-(1-k)**2)
    m=1439*d
    z=.536-.138*lift
    x=353-171*lift
    # Follow the curve beyond the horizon. The moon clears the leading hat.
    vault(d*1.5,t,m*.48,1,.95,(449-204*k,353+36*k,322-59*lift),-16+12*k,
          (516+244*k,501-97*k,1.29),depth=0)
    def high(u):
        return 771-114*lift+.032*(u-910)-121*cos((u-m*.28)*.0024-.92)+18*sin(.74*d+.005*u)
    # Cold light behind the line and a little light below it. The string stays unlit.
    with at(0,0):
        for j in range(13):
            a=188*j-128
            wash(a,high(a)-93,463,286,0x725fa5f7)
            wash(a,high(a)-86,363,156,0x70a2d5f9)
    ridges(.73*m,0,True,374+116*lift)
    near_sparks(t,m,high,1.53)
    floating=local(caravan,shadow=lambda *a,**kw:None)
    def line_up():
        floating(f,x,z,high,night=True,power=0,trail=False)
    border_light(line_up)
    silkroad(high,m,23-6*lift)
    # Run the white-blue sparks out from underneath each of the landing feet.
    for j,(_,offset,scale,delay,height) in enumerate(TRAIN[:-1]):
        px=x+offset*z
        impact(px,high(px),.84,t-.61*j+.28*delay,True)
    # Red remains in the road and in the only patch of knitting against this sky.
    lip=high(x);rot=slope(high,x,24)
    with silhouette():
        actor(f,x,lip,z*H,'day',0,anchor=3064,angle=rot)
    hue=phase(f,3064)
    with at(x,lip,z*H/HEIGHT,rot):
        with at(0,-BASE+bob(hue),1,turn(hue)):knit(hue,f)
    if x<400:wash(x,lip-z*H*.93,75,56,0x4dfe1b2b)
    brush(f,3503,True,-157,1.16,157)

def learned(f):
    d=(f-3558)/30;t=phase(f,3064)
    if f<3613:
        k=seg(f,3558,3613)
        m=1471*d
        z=2.09-.942*(1-(1-k)**2.12)
        x=1170-304*k+53*sin(.72*t)
        vault(d,t,m,1,.41,(436+202*k,317-85*k,231-62*k),-7+7*k,(592,653-306*k,1.18))
        fn=horizon(1024-102*k+13*cos(2*t-.46),m,-.019+.041*k,.39)
        silkroad(fn,m,47-18*k)
        near_sparks(t,m,fn,1.17)
        mount(208-664*k,1.63-.25*k,fn,t-1.7,'tent',.35)
        mount(x,z,fn,t,'camel',.73,True)
        mount(2048-199*k,1.37,fn,t-.74,'palm',.34)
        brush(f,3571,True,-129,1.26,164)
    else:
        k=seg(f,3613,3668);m=869*d
        vault(d*1.24,t,m,1,.65,(1760-311*k,374-83*k,192-38*k),7+11*k,
              (17+421*k,579-95*k,1.11))
        fn=horizon(831-152*k+9*cos(2*t-.31),m,.121-.214*k,.65)
        silkroad(fn,m,31-11*k)
        near_sparks(t,m*1.46,fn,1.4)
        # Track toward the back of the line so that the pair pass us together.
        z=1.06-.27*k;x=1249-678*k
        # Keep the sprung crown alone against a strip of clear starlight.
        # We have followed the board on the climb. It has already gone past.
        mount(x-718,z*1.09,fn,t+.64,'tent',.36)
        mount(x-1215,z*1.31,fn,t+1.21,'palm',.37)
        mount(x+626*z,z*1.22,fn,t-.71,'palm',.34)
        mount(x,z,fn,t,'camel',.67,True)
        brush(f,3640,True,-99,1.15,132)
