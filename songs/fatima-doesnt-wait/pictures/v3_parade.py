"""Camera stations along the caravan. The red hat always leads to screen left."""
from v3_land import *
import v3_troupe as cast
from v3_travel import beyond,eddies,impact,brush
from v3_actor import actor,phase,lighting,bob,turn,BASE,hero
from types import SimpleNamespace
H=482
# Centres in the moving plane, scalar, gait shift, height for the ground shadow.
TRAIN=[('camel',469,.97,.92,457),('palm',860,1.407,0,986),('well',1280,.91,.81,410),
       ('tent',1728,.916,2.22,421),('palm',2189,1.435,1.27,995),('camel',2679,1,2.11,470),
       ('palm',3070,1.08,2.48,767),('baby',3414,.52,.81,372)]
def rotate(a):return complex(cos(radians(a)),sin(radians(a)))
def mapreader(f,x,y,s,night=False,ink=False):
    u=seg(f,0,1)
    key=I if ink else KEY
    warm=P if ink else 0xfff8b66b
    cloak=I if ink else 0xff5e3c55
    with at(x,y,s):
        oval(0,1,98,9,alpha(key,.44))
        for i in (-1,1):
            pen(quad(i*16,-155,i*20,-60,i*42,-8),29,key)
            nib(i*42,-4,i*42-38,-1,17,key)
            pen(quad(i*16,-155,i*20,-60,i*42,-8),13,cloak)
        whole('M-35 -267 Q-67 -199 -56 -111 L-69 -69 Q4 -83 69 -56 Q53 -85 47 -207 L28 -262Z',cloak,5,key)
        for i in range(6):
            nib(15+i*5,-206,9+i*9,-75,3,warm)
        with at(-15,-288,1,16*sin(u*pi)+8):
            whole('M-42 -14 Q-49 -40 -6 -51 Q45 -49 36 -5 L16 30 -22 33 Q-47 15 -39 8 L-52 2Z',warm,4,key)
            whole('M-56 -35 Q-30 -74 19 -52 Q49 -48 58 -62 Q72 -27 43 -15 L28 20 Q8 9 3 -21 Q-32 -1 -56 -35Z',key,3,key)
            nib(-35,-33,32,-48,3,warm);nib(-28,-9,-18,-5,6,key)
        whole('M-38 -257 Q18 -236 42 -271 Q86 -249 111 -270 L81 -237 138 -231 Q91 -208 30 -231 Q-18 -213 -38 -257Z',warm,5,key)
        pen('M-28 -247Q8 -230 41 -256',3,key)
        if night:
            pen('M61 -173 L84 -258 143 -258',7,key)
            cast.glass(141,-258,1.18,2,.11,0,1)
            wash(124,-207,169,172,0x80ff933e)
        a=7+180*ease(u,.25,.79)-21*sin(pi*ease(u,.25,.79))+9*sin(pi*u*3)
        center=complex(-77,-184-18*sin(pi*u))
        for side in (-1,1):
            start=complex(21*side,-238)
            end=center+66*side*rotate(a)
            p=quad(*xy(start),10*side-14,-127,*xy(end))
            pen(p,26,key);pen(p,15,warm)
        with at(*xy(center),1,a):
            whole('M-72 -44 L-22 -57 19 -42 75 -53 71 44 22 54 -23 36 -74 51Z',P if ink else LIT,4,key)
            pen('M-22 -57 L-23 36 M19 -42L22 54',2.4,alpha(key,.66))
            pen('M-62 29 Q-38 -29 -21 -6 Q-4 17 24 -12 L52 -21',4,key if ink else BERRY)
            star(48,-23,14,key if ink else BERRY,4,.32,.7)
            for i in (-1,1):dot(i*68,0,9,key);dot(i*68,0,5,warm)

def caravan(g,x,z,fn,night=False,power=1,sprint=1,air=0,only=None,kick=0,up=1,lag=0,trail=True):
    t=phase(g)*sprint
    points={};places={}
    for j,(kind,offset,scale,delay,h) in enumerate(TRAIN):
        if (only!=None and j not in only) or (night and j==7):continue
        u=t-.61*j+.28*delay
        sx=x+z*(offset+lag*(.55+.065*j))
        floor=fn(sx);sy=floor-air*z*(45+19*cos(delay))
        a=degrees(atan2(fn(sx+25)-fn(sx-25),50))
        a=max(-25,min(25,a)) if night else max(-16,min(16,a))
        pts=complex(sx,sy)
        places[j]=(kind,pts,scale*z,u,a,h,floor)
        if -342*z<sx<1920+398*z:
            shadow(sx,floor,h*z,.72 if kind=='palm' else 1.42,night)
    for j,(kind,p,r,u,a,h,floor) in places.items():
        sx,sy=xy(p)
        if not -520*z<sx<1920+398*z and j not in (1,4,6):continue
        if trail and -250*z<sx<1920:
            spray(sx+z*83,floor-3,z,u,night,1+2*air)
            impact(sx+z*42,floor-5,z*1.35,u,night)
        # Even off screen the two anchor points remain in their own moving spaces.
        with at(sx,sy,r,a):
            if kind=='palm':
                if -460*r<sx<1920+460*r:
                    with lighting('night' if night else 'day',.38+.51*power):
                        hook=cast.palm(u,up if j==1 else 1)
                else:
                    lean=3.6*sin(u-.8)+4*(1-up if j==1 else 0)
                    hook=complex(0,-151+6*cos(u*2-.33)-17*(1-cos(2*u)))+complex(-79,-366)*rotate(lean*.63)
                points[j]=p+r*hook*rotate(a)
            else:
                with lighting('night' if night else 'day',.38+.51*power):
                    if kind=='camel':cast.camel(u,night and j==5)
                    elif kind=='baby':cast.palm(u,1,True)
                    else:getattr(cast,kind)(u)
    if 1 in points and 4 in points:
        a,b=points[1],points[4]
        if a.real<2050 and b.real>-120:
            with at(*xy(a),z):cast.garland(0j,(b-a)/z,t,79,1.12,power,8,kick)
    if 6 in points and not night and -625*z<points[6].real<1920:
        p=points[6]
        with at(*xy(p),z*.95):cast.kite(0j,t)
    return points

def walk(f,x,z,fn,night=False,power=1,h=H,anchor=None,whistle=0):
    y=fn(x)
    a=degrees(atan2(fn(x+24)-fn(x-24),48))
    shadow(x,y,z*h,.81,night)
    if -h*z*.4<x<1920+h*z*.45:
        return actor(f,x,y,z*h,'night' if night else 'day',power,anchor=anchor or (3064 if night else 1679),angle=a,whistle=whistle)

def wake(f):
    g=in_place(f,1556);u=g-1556;t=phase(g)
    if f<1580:
        # Under the first palm, the root unfolds with the snare.
        a=seg(f,1556,1580)
        day(u/16,t,u*34)
        base=horizon(897+11*cos(t*2-.8),34*u,-.063,1.2)
        beyond(39*u,t,base)
        sand(base,u*34);eddies(base,u*34)
        walk(f,312-97*a,1.24,base)
        z=2.12-.61*a
        x=1094-397*a
        with at(x,base(x),z,-1.4):
            cast.palm(t);spray(54,0,1.4,t,False,1.9)
        with at(1901-454*a,base(1901-454*a),1.79-.31*a):
            cast.well(t+.74)
        impact(x,base(x),2,t)
        front(u/12,False,.77);brush(f,1566,False,-119,.89,161)
    elif f<1609:
        a=seg(f,1580,1609)
        day(u/20,t,650+u*30)
        base=horizon(993+9*cos(t*2-.8),37*u,-.028,.61)
        beyond(41*u,t,base);sand(base,u*37);eddies(base,u*37)
        # Three quarters on the pail, with running roots crossing the near edge.
        x=1163-a*461
        with at(x,base(x),2.04-.15*a):
            cast.well(t+.6)
        with at(303-a*417,1033,2.53):cast.palm(t)
        with at(2213-488*a,base(2010),1.74):cast.tent(t+.78)
        impact(x,base(x),2,t+.6);front(u/17)
    else:
        a=seg(g,1609,1646)
        day(u/14,t,u*36)
        base=horizon(932+11*cos(t*2-.8),34*u,-.014,.78)
        beyond(u*46,t,base);sand(base,u*34);eddies(base,u*34)
        tree=745+314*a+249*(1-ease(g,1609,1632))
        pa=complex(tree,base(tree));pb=complex(1754+298*a,base(1754+298*a))
        from v3_spurt import rattle
        rattle(g,a,pa,pb,1288+256*a,base(1288+256*a),t)
        walk(f,388-112*a-10*min(6,f-1609),1.79-.44*a,base)
        impact(pa.real,pa.imag,1.67,t);impact(pb.real,pb.imag,1.56,t+1.17)
        front(u/13);brush(g,1632,False,-164,1.18,151)
    light_motes(.03*u,t)
def sweep(f):
    from v3_crane import crane
    crane(f)

def runners(f):
    g=in_place(f,1873);t=phase(g);d=(g-1873)/30;k=seg(g,1873,1979)
    motion=d*663
    day(d,t,motion)
    z=1.09+.27*sin(pi*k)
    x=427-2335*smooth(k)
    fn=horizon(911+7*cos(2*t-.57),motion,.018*sin(5*k),1.2)
    # Track from the lead to the last pair of legs without reversing screen direction.
    beyond(motion,t,fn);sand(fn,motion);eddies(fn,motion)
    from v3_spurt import stumble as check
    check(g,x,z,fn)
    walk(f,x-(f-g)*8,z,fn)
    front(d*1.46)
    light_motes(d,t)
def lamplit(f,night=False):
    if 2040<=f<2096:
        from v3_angles import reflected
        return reflected(f)
    start=3449 if night else 1985
    g=in_place(f,start);t=phase(g);d=(g-start)/30;k=seg(g,start,start+110)
    power=(1-ease(f,3475,3477)) if night else 1
    if night:sky_night(d,t,1-power,.29,d*210)
    else:day(2*d,t,d*978)
    # The near lamp arcs on a different plane from her face.
    v=ease(k,.02,.79) if night else .65*ease(k,.13,.58)
    z=1.39-.38*v
    a=complex(-53+835*v,35+128*v)
    b=complex(1981+71*v,72+75*v)
    def path_under(x):
        return mix(a.imag,b.imag,(x-a.real)/(b.real-a.real))+z*667
    if night:road(path_under,489*d,22)
    else:
        beyond(1162*d,t,path_under);sand(path_under,936*d);eddies(path_under,936*d)
    rings=[]
    for p,shift in ((a,0),(b,1.45)):
        # The ring is 517 units from the root. Plant the tree first, then
        # tie the string onto the actual ring as it bobs with each stride.
        s=z*667/517
        u=t+shift
        lean=3.6*sin(u-.8)
        rootx=p.real-s*(complex(-79,-366)*rotate(lean*.63)).real
        foot=complex(rootx,path_under(rootx))
        with at(*xy(foot),s):
            with lighting('night' if night else 'day',power):knot=cast.palm(u)
        rings.append(foot+s*knot)
        impact(*xy(foot),s,u,night)
    cast.garland(*rings,t,144+145*(1-v),2.58+1.33*(1-v),power,5)
    x=-652+1168*v+17*sin(t*.45)
    if x>-723 and night:
        scale=.72+.21*ease(k,.39,1)
        y=376+89*(1-v)
        actor(f,x,y+BASE*scale,HEIGHT*scale,'night' if night else 'day',power,anchor=3064 if night else 1679,legs=True)
        if power:
            wash(x+144,y+74,182,221,0x5effb83a)
            wash(x+129,y-18,83,83,0x42ffd365)
    if not night:light_motes(d,t)
from v3_land import night as sky_night
def stumble(f):
    from v3_angles import smallest
    return smallest(f)
def release(f):
    if f<2359:
        from v3_angles import whistle
        return whistle(f)
    else:
        from v3_spurt import pursuit
        pursuit(f)
