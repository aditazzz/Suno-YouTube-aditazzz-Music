"""Extend the approved illustration down to the rolling heel, in its own coordinates."""
from hero_ink import *
import hero, hero_stride as cloth, hero_tresses as hair, hero_portrait as beauty
from v3_wool import knit
hero.knit=knit
PERIOD=1800/131.9
STEP=496.
BASE=1680
HEIGHT=BASE+330

def phase(f,anchor=1679):
    return (f-anchor)*pi/PERIOD
def bob(t):
    return 9.2*cos(2*t-.41)+1.5*sin(t+.34)
def turn(t):
    return 2.15+1.25*sin(t-.5)+.55*sin(2*t-.3)

def rollfoot(t):
    """Leftward walk. One support interval, one recovery, two beats per shoe."""
    u=(t/pi)%2
    if u<1:
        x=STEP*(u-.5)
        a=7*(1-ease(u,0,.14))-18*ease(u,.69,1)
        lift=0
    else:
        h=u-1
        x=STEP*(.5-smooth(h))
        a=kf(h,0,-18,.23,-29,.63,-4,.86,10,1,7)
        lift=86*sin(pi*h)**1.4
    pivot=55 if a>=0 else -166
    return complex(x+pivot*(1-cos(radians(a))),-lift-pivot*sin(radians(a))),a

@platecache
def sneaker(back):
    q=('M-168 -38 Q-163 -52 -122 -59 Q-88 -65 -52 -112 Q-47 -120 -29 -111 '
       'L-8 -82 Q12 -64 38 -89 Q57 -83 57 -51 L63 -19 Q53 -6 13 -7 L-125 -6 Q-178 -10 -168 -38Z')
    whole(q,grad(-156,-59,51,-17,[SUN,0xffffe9b7,0xffe89168,0xff92627a] if not back else
                 [0xffffda99,0xffd9947b,0xff9c5864,0xff704562]),7)
    whole('M-171 -29 Q-136 -18 -92 -19 L61 -29 Q70 -18 59 -4 Q43 1 -104 0 Q-179 3 -171 -29Z',PEARL if back else MILK,6)
    pen('M-164 -19 Q-91 -7 61 -18',3.4,0xffad5c53)
    cutline('M-120 -54 Q-92 -48 -97 -24',4,0xff914c52)
    for j in range(4):
        x=-109+j*13;y=-57-j*9
        pen(quad(x,y,x+28,y-12,x+36,y+6),5,BROWN)
        nib(x,y-1,x+28,y+4,7,MILK)
    for j in range(6):nib(7+j*7,-32,11+j*7,-65,2.3,0xff8c535f)

def leg(t,back):
    sole,a=rollfoot(t+(pi if back else 0))
    sole+=complex(0,BASE-bob(t))
    hip=complex((-50 if back else 89)+10*sin(t-.2),679)
    ankle=sole+complex(0,-77)*complex(cos(radians(a)),sin(radians(a)))
    reach=ankle-hip
    n=reach/abs(reach)
    # The hip projects fore and aft a little less than the shoe.
    bend=sqrt(max(1300,463**2-.25*abs(reach)**2))
    knee=hip+.505*reach+n*1j*bend
    heel=sole+complex(10,-64)*complex(cos(radians(a)),sin(radians(a)))
    with at(*xy(sole),1,a):sneaker(back)
    def pleat(m):
        dr=complex(m*140,(-7 if back else 4)*m)
        return (hip+complex(83*m,-74),hip+complex(128*m,84),knee+complex(94*m,-82),
                knee+complex(100*m,0),knee+complex(109*m,90),heel+dr*1.04-138j,heel+dr+12j*sin(t+.5*m))
    l,r=pleat(-1),pleat(1)
    p=curve(*l)
    p.quadTo(*xy(heel+23j),*xy(r[-1]))
    for i in (6,3):p.cubicTo(*xy(r[i-1]),*xy(r[i-2]),*xy(r[i-3]))
    p.close()
    whole(p,grad(*xy(heel-150),*xy(heel+140),
         [0xffa85353,0xff492844,DEEP,0xff442544] if back else [0xffd17251,0xff653654,0xff262345,DEEP,0xff433453]),7)
    with at():
        cut(p)
        for j in range(13):
            v=-.96+.145*j
            pen(curve(*pleat(v)),5 if j%3==1 else 3,0xaaa86462 if v<-.14 else 0x92745b7d)
        for j in range(4):
            k=heel-20j-7j*j
            pen(quad(*xy(k-159),*xy(k+26j),*xy(k+165)),3.3,0xff765173)
        pen(curve(*l),16,LIT)
        with at(10,2):pen(curve(*l),3,0xffe99963)
        for j in range(7):
            a=knee-101+13j*j-52j
            nib(*xy(a),*xy(a+complex(71-j*4,28)),4,0xffb77066)

@contextmanager
def lighting(mode='day',power=1):
    """Colour and reflected light stay within the cut edge of the moving engraving."""
    if mode=='day':
        yield
        return
    if mode=='ash':
        transform=[.30,.48,.14,0,.055, .28,.46,.14,0,.05, .28,.45,.14,0,.066, 0,0,0,1,0]
    else:
        transform=[.72+.18*power,.01,.01,0,.012, .005,.71+.14*power,.06,0,.026,
                   .06,.07,.84,0,.085, 0,0,0,1,0]
    p=sk.Paint(ColorFilter=sk.ColorFilters.Matrix(transform))
    A.c.saveLayer(None,p)
    try:yield
    finally:
        if mode!='ash':
            # Cold silk edge on the right, amber reflected light entering from left.
            shader=grad(-240,75,444,112,[alpha(0xffffa520,.46*power),0x00ffaf55,
              alpha(0xff233c86,.06+.30*(1-power)),0x604264ac,0x6b70b0e9],[0,.36,.56,.86,1])
            A.c.drawPaint(sk.Paint(Shader=shader,BlendMode=sk.BlendMode.kSrcATop))
        A.c.restore()

def star_hand(f,t):
    # Far arm reaches into the space ahead. Use the same fingertip for the captured light.
    h=ease(f,3731,3757)
    give=ease(f,3759,3795)
    lower=ease(f,3797,3817)
    a=-33+19*cos(t)
    upper=mix(a,-121,h)+40*give+52*lower
    fore=mix(-59+17*cos(t),-144,h)+33*give+51*lower
    def unit(deg):return complex(sin(radians(deg)),cos(radians(deg)))
    s=complex(-83,305)
    e=s+255*unit(upper);w=e+187*unit(fore)
    tip=w+115*unit(fore+8)
    return s,e,w,tip,fore

def catch(f,t):
    s,e,w,tip,fore=star_hand(f,t)
    cloth.fingers(w,-90-fore-8,True)
    a=(e-s)/abs(e-s);b=(w-e)/abs(w-e)
    def seam(k):
        return (s-k*54j*a,s+64*a-k*67j*a,e-44*a-k*43j*a,e-22j*k*(a+b),
                e+43*b-43j*k*b,w-68*b-20j*k*b,w-19j*k*b)
    p=curve(*seam(1));r=seam(-1)
    p.quadTo(*xy(w+10*b),*xy(r[-1]))
    for i in (6,3):p.cubicTo(*xy(r[i-1]),*xy(r[i-2]),*xy(r[i-3]))
    p.quadTo(*xy(s-112*a),*xy(seam(1)[0])).close()
    whole(p,grad(*xy(s),*xy(w),[0xffbb7470,0xfff6ba76,0xffffeaba]),6)
    cutline(curve(*seam(.86)),13,SUN)
    cutline(curve(*seam(-.84)),15,0xffc97867)
    for k in (0,1):
        x=e+17*k*b+34j*b
        cutline(quad(*xy(x),*xy(x-21j*b),*xy(x-40j*b-19*a)),5.3,BROWN)
    with at(*xy(w),1,-fore):
        rect(-23,-34,46,40,cloth.CREAM,0,8);rect(-23,-34,46,40,KEY,5,8)
        dot(10,-16,5,COPPER)
    return tip

def head(f,t,glasses,hat=True,whistle=0):
    hair.tendril(t)
    # Map one blink into each travelling close-up.
    ref=1680+((f-1680) if 1651<=f<=1762 else (f-3370 if 3338<=f<3449 else ((f-110)%123)-51))
    if whistle:
        from v3_whistle import blowing
        blowing(ref,t,glasses,whistle)
    else:beauty.portrait(ref,t,glasses)
    hair.temple(t)
    if hat:knit(t,f)
    wash(-163,-78,72,119,0x4dff9d30)
    wash(-150,51,82,101,0x36ff9f32)
    wash(-92,116,55,61,0x20ffc158)
    wash(-181,209,112,167,0x45ff9231)
    beauty.glints(ref,glasses)

def actor(f,x,y,height,mode='day',power=1,glasses=0,anchor=1679,reach=False,angle=0,whistle=0,legs=True):
    """Origin is the ground between the feet. Return the catching hand in stage coordinates."""
    t=phase(f,anchor)
    z=height/HEIGHT
    dy=-BASE+bob(t)
    sleeve=cloth.sleeve
    if 1985<=f<2096 or 3449<=f<3558:
        from v3_walkclose import swing
        sleeve=swing
    with at(x,y,z,angle):
        with at(0,dy):
            with lighting(mode,power):
                cloth.silk(t,1)
                with at(0,0,1,turn(t)):hair.back(t)
                cloth.silk(t)
                if legs:
                    leg(t,True);leg(t,False)
                if reach:tip=catch(f,t)
                else:sleeve(t,True)
                cloth.neck()
                # The original upper plate ends below the belt. Overlap it on the pleats.
                with at():
                    if legs:
                        A.c.translate(10*sin(t-.2),0)
                        A.c.rotate(-1.4*sin(t+.7))
                        cut('M-800 -400 L900 -400 900 617 175 622 Q38 652 -143 632 L-800 635Z')
                        A.c.rotate(1.4*sin(t+.7))
                        A.c.translate(-10*sin(t-.2),0)
                    cloth.linen(t)
                sleeve(t,False);cloth.cowl(t)
                with at(0,0,1,turn(t)):head(f,t,glasses,mode!='ash',whistle)
            if mode=='ash':
                with at(0,0,1,turn(t)):knit(t,f)
            if whistle:
                for j in range(3):
                    with at(-206,109,whistle,-18+18*j):nib(-9,0,-112-22*(j%2),0,14,SUN)
    if reach:return complex(x,y)+z*(tip+dy*1j)*complex(cos(radians(angle)),sin(radians(angle)))
