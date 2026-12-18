"""Chapter two. A road can leave the ground. The girl in the chart has company."""
from v3_parade import *
from v3_actor import star_hand
import asterism

@platecache
def skater():
    asterism.sailor()
    for branch in asterism.new:
        pen(asterism.path_starbranch(branch),2.7,0xff739bdf)
    nodes=set(' '.join(asterism.new).split())
    for name in sorted(nodes):
        x,y=asterism.pins[name]
        wash(x,y,28,28,0x59d9eeff)
        star(x,y,12,SUN if name in ('crown','finger','crest') else MOON,4,.36)
        dot(x,y,4,MILK)

def rider(x,y,s,a,b):
    with at(x,y,-s,a,s,op=b):
        with at(-690,-480):skater()

from v3_nightflight import low,lift,below,close,learned,skyline,extinguish,vault,near_sparks,silkroad,pool

S=.414
Y=956
V=STEP*S/PERIOD
def horizontal(f):
    return 1567-V*max(0,min(64,f-3731))-742*(1-ease(f,3668,3731))-4.2*max(0,f-3795)
def tip(f):
    t=phase(f,3064)
    return complex(horizontal(f),Y)+S*(star_hand(f,t)[3]+1j*(bob(t)-BASE))

def meteor(p,k,tr,spin):
    with at(*xy(p),k,spin):
        if tr:
            for j in range(5):
                with at(j*1.7,-2.3*j,1,1.3*j):
                    nib(1,-2,388*tr,-268*tr,14-j*1.9,alpha(MOON,.68-.08*j))
            for j in range(18):dot(18*j*tr,(-13*j+14*sin(j))*tr,1+j%4,LIT)
        wash(0,0,123,104,0x92ffcf5e)
        wash(0,0,61,63,0xa5ffed97)
        star(0,0,49,GOLD,4,.19)
        star(0,0,32,MILK,8,.29)
        dot(0,0,12,SUN)

def reach(f):
    g=in_place(f,3668);t=phase(g,3064);d=(g-3668)/30
    light=ease(f,3794,3795)
    k=seg(g,3668,3731);m=d*1273
    vault(d,t,m,.81-.44*light,.53,(1785-132*k,583+83*k,127),4*k,(196+394*k,766,1.06))
    fn=lambda u:Y
    silkroad(fn,m,32)
    near_sparks(t,m,fn,1.26)
    # The last carrier recedes as she advances into the open sky.
    x=1208+1086*k
    if x<2260:
        from v3_nightflight import mount
        mount(x,.91,fn,t-.82,'palm',.29)
    brush(g,3681,True,-118,1.28,149)
    point=tip(3795)
    # The last tassel on the cord is exactly where her fingers arrive.
    cast.garland(complex(-317-376*(1-k),95),point,t,45,1.74,light,4)
    # A small ring where the tip of the captured star arrives.
    dot(*xy(point),12,cast.BRAID,5)
    dot(*xy(point),8,GOLD,2)
    cast.garland(complex(1271-216*(1-k),-131),complex(2114,25),t,105,1.58,light,5)
    with at(1952-558*ease(f,3795,3820)-190*(1-k),Y,.799):
        with lighting('night',.35+.51*light):cast.well(t+1.08)
    loc=horizontal(f)
    pool(loc,Y,S*HEIGHT,.85,True)
    if f<3731 or f>=3795:impact(loc+112,Y,1.46,t,True,1.72)
    fingertip=actor(f,loc,Y,S*HEIGHT,'night',.27+.73*light,anchor=3064,reach=True)
    stop=tip(3757)
    if f<3757:
        k=seg(g,3690,3731)
        p=stop+complex(538,-474)*(1-k)
    elif f<3795:
        p=fingertip
    else:p=point
    if f>=3690:
        tr=1-ease(f,3757,3764)
        meteor(p,(.84+.16*ease(f,3757,3765))*(1-ease(f,3797,3808)),tr,0 if f<3757 else (f-3757)*2)
    if f>=3795:
        v=seg(f,3795,3807)
        wash(*xy(point),532,471,alpha(GOLD,.43*(1-v)))
        dot(*xy(point),19+514*v,alpha(LIT,.58*(1-v)),4.3)
        for i in range(17):
            ang=i*tau/17;r=66+406*v*(.67+.28*cos(i))
            star(point.real+r*cos(ang),point.imag+r*sin(ang),19*(1-v),SUN)

@platecache
def star_line():
    # A new constellation drawn in the same hand as the chart. No legend.
    rect(-8,-10,1940,1100,radial(880,602,1514,[0xff223e67,0xff0c1933]))
    with at(960,531,.92,-13):chart_lines()
    with at(op=.58):stars()
    p=[]
    for j,(x,y,s) in enumerate([(264,718,1.03),(574,724,.92),(916,710,1.16),(1249,741,.89),(1607,713,1.072)]):
        with at(x,y,s):
            if j%2==0:
                seq=[[(0,0),(-12,-100),(-50,-375),(-72,-484)],[(44,4),(-12,-100),(-93,-37),(-128,-11)]]
                for i in [-1,1]:
                    for k in range(3):
                        seq.append([(-72,-484),(-72+i*(86+k*12),-565+k*62),(-72+i*(96+43*k),-530+k*79)])
            else:
                seq=[[(-262,-285),(-197,-308),(-118,-192),(-39,-211),(12,-289),(104,-233),(171,-182),(201,-122)],
                     [(-262,-285),(-198,-271),(-147,-134),(-83,-98),(56,-92),(150,-126),(171,-182)],
                     [(-95,-99),(-138,-21),(-148,2)],[(-78,-93),(-76,-31),(-39,2)],[(62,-90),(47,-30),(21,2)],[(121,-111),(146,-30),(174,2)]]
            for branch in seq:
                stroke(branch,MOON,3.6)
                for u,v in branch:
                    wash(u,v,23,23,0x91efc36a);dot(u,v,6.6,LIT);star(u,v,14,MILK,4,.2)
        p.append((x,y+31))
    pen('M72 839 Q719 757 963 819 Q1403 909 1852 751',3.9,0xffdf5853)
def constellation(f):
    star_line()
    with at(805,293,.52):star(0,0,41+13*sin(.21*f),P)

def flight(f):
    if f<3119:low(f)
    elif f<3229:lift(f)
    elif f<3338:below(f)
    elif f<3449:close(f)
    elif f<3503:extinguish(f)
    elif f<3558:skyline(f)
    elif f<3668:learned(f)
    else:reach(f)
