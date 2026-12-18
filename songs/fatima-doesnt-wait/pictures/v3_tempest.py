"""Lead into gold. The breaking dune is an engraving, down to its suspended spray."""
from hero_ink import *
from v3_actor import actor,phase,STEP,PERIOD,HEIGHT
from v3_scene import plate
from finish import finish,cv2
from timecode import Frame
from penmanship import tilted_pen
from v3_gate import glasses_actor
import engrave,scene,illumination as book,cast as ink
from v3_crossing import PIVOT,projected,lens,route,crossing

SOOT=0xff191925
SLATE=0xff3a3942
GREY=0xff7c7271
PALE=0xffdfcdb3
SKY=0xffafa096
BONE=0xfff3e0c1
FORM=('M-375 588 C212 479 734 25 1177 104 '
      'C1428 139 1538 290 1462 491 Q1433 575 1405 680 '
      'C1403 506 1408 325 1261 314 C1080 286 931 431 953 644 '
      'Q964 771 1070 879 L-519 1004Z')
LIP='M-404 601 C233 471 746 28 1177 104 C1428 139 1538 290 1462 491'

def pigment(m):
    if not m:return SOOT,SLATE,GREY,SKY,PALE,BONE
    return 0xff793b17,0xffae5616,0xffe88919,0xffffb62e,0xffffd75b,0xfffff4ad

@platecache
def background():
    rect(-1911,-1844,6022,3924,radial(1361,622,1311,[0xfff1dec3,0xffbcae9d,0xff625c60,0xff282732,SOOT],[0,.23,.55,.84,1]))
    r=rng(670)
    for j in range(158):
        x=r.uniform(-346,1800);y=22+5.19*j
        nib(x,y,x+r.uniform(144,722),y-r.uniform(9,21),r.uniform(.8,3.9),0x43373341 if j%3 else 0x27d5bda7)
    for k in range(4):
        y=696+43*k
        q=bez(-119,y,472,y-230,781,y+153,1203,y,1483,y-162,1774,y+66,2122,y-21)
        show(q.lineTo(2356,1297).lineTo(-613,1308),alpha(GREY,.21+.113*k))
    # The departing caravan is a distant memory on the far rim.
    from v3_troupe import camel
    for j in range(4):
        x=1449+j*113;y=739+8*cos(j)
        with at(x,y,-(.149+.026*j),0,.149+.026*j):
            p=sk.Paint(ColorFilter=sk.ColorFilters.Blend(0x75837672,sk.BlendMode.kSrcIn))
            A.c.saveLayer(None,p)
            camel(j*.96)
            A.c.restore()
        oval(x,y,55,3,0x5192887a)
    q='M-130 835 C637 894 1151 810 1420 808 Q1668 785 2236 830 L2268 1521 -501 1510Z'
    show(q,grad(0,798,68,1253,[0xffc7b69d,0xff94847b,0xff4f4650,0xff322e35]))
    for j in range(37):
        x=r.uniform(-114,1873);y=821+j*7.4
        nib(x,y,x+r.uniform(249,812),y-21,2.1,0x6f5f5856)
    wash(1208,635,343,449,0xb4ffedcf)
    # A fan of light rakes the ground in the gap, toward the camera.
    with at():
        cut('M865 492 Q1114 379 1290 620 L2410 1306 L1187 1290Z')
        show('M817 330 L2370 330 2370 1360 817 1360Z',grad(1101,488,1196,1182,
             [0x00fff4d6,0x1efff4d6,0x73f1dec5,0x4bcfb9a2,0x00dfd6c9],[0,.22,.53,.8,1]))
        for i in range(53):
            x=r.uniform(995,2419);a=r.uniform(.44,1.1)
            nib(1084,594,1084+(x-1084)*a,594+596*a,r.uniform(.8,5),0x23eae0c9)
        for i in range(147):
            k=r.random()
            x=1084+k*r.uniform(-71,1066)
            y=604+k*541
            nib(x,y,x+k*r.uniform(31,204),y-k*9,k*2.9,0x52867570)
    wash(1129,603,255,219,0xf6fff5df)
    wash(1140,634,84,99,0xb9fff9df)

@platecache
def breaker(gold):
    black,deep,shade,silt,light,lit=pigment(gold)
    whole(FORM,grad(217,898,1096,24,[black,deep,shade,silt,light],[0,.43,.74,.91,1]),5,deep)
    r=rng(5120)
    with at():
        cut(FORM)
        # A second fold in the rising face of sand, turning almost black at the throat.
        q='M-322 921 C394 833 681 363 1078 241 C1378 134 1496 320 1401 679 L1347 547 1330 351 Q798 471 1075 912 L-442 1023Z'
        show(q,radial(1211,612,621,[black,deep,shade]))
        p='M-67 904 C341 884 862 481 969 436 C880 619 994 793 1115 886Z'
        show(p,grad(388,696,1053,835,[deep,black]))
        for i in range(163):
            u=i/162
            x=1191-141*u
            y=106+201*u
            q=bez(-670+207*u,686+386*u,270+221*u,421+414*u,725+98*u,9+268*u,x,y,
                  1505-110*u,140+109*u,1529-144*u,301+11*u,1428-6*u,608+385*u)
            pen(q,r.uniform(1.2,3.5),alpha(black,.48) if i%3 else alpha(lit,.42))
        for i in range(71):
            u=i/71
            q=bez(-383+34*i,1072,371+579*u,970-112*u,558+183*u,437+177*u,1078+196*u,251+72*u)
            pen(q,1.26+1.75*(i%6==0),alpha(silt,.29))
        for j in range(84):
            u=j/84
            q=bez(971-417*u,941,736-286*u,655+274*u,845-326*u,301+154*u,1162-211*u,267+57*u)
            pen(q,1+j%3,alpha(black if j%4 else light,.28))
        for j in range(3172):
            x=r.uniform(-91,1522);y=r.uniform(101,914);v=sat((x-760)/480)
            nib(x,y,x+r.uniform(3,18),y-5+9*v,r.uniform(1,4),alpha(light if j%3 else black,r.uniform(.12,.38)))
        pen('M1041 855 C841 583 999 288 1261 314 C1408 325 1403 509 1405 680',16,black)
    cutline(LIP,10,lit)
    cutline('M97 509 C623 242 832 78 1184 115',4.3,light)
    # The hanging fall is thin enough to see the light in the gap.
    for j in range(19):
        x=1412+5*j
        q=bez(x,462-5*j,x-4,584,x-21,689,x+13,837)
        cutline(q,2.2+j%4,alpha(shade,.62))
    for j in range(18):
        cutline(bez(1130+j*10,308,1098+11*j,323,1042+13*j,355,1033+13*j,480+93*sin(j*.4)),2,alpha(silt,.47))
    show('M-360 852 Q424 906 1067 875 L635 1376 -416 1354Z',grad(411,866,417,1274,[deep,black]))
    for j in range(35):
        y=883+j*7.9
        nib(-142,y,1017-j*8,y+j*.4,2.1,alpha(silt,.25))

@lru_cache(1)
def foam():
    r=rng(929)
    points=[]
    for j in range(3048):
        if j%5==0:
            x=r.uniform(1052,1465)
            y=310+(r.random()**2)*(480 if x>1388 else 236)
            x+=r.gauss(0,.117*(y-320));u=.87
        elif j%7==0:
            y=r.uniform(427,855)
            x=1452+r.gauss(0,.13*(y-378));u=.92
        else:
            u=r.random()
            a=-1.958+u*2.141
            dist=(r.random()**3)*137+3
            x=1057+cos(a)*(415+dist)
            y=391+sin(a)*(291+dist)
        points.append((x,y,r.uniform(.9,4.1),u,r.uniform(.43,.98),j%5,r.uniform(21,215)))
    return points
def grains(gold,d):
    colors=pigment(gold)
    for x,y,r,u,op,j,v in foam():
        a=x+d*v*(1-u*.68);b=y+d*v*(u-.34)
        col=alpha(colors[(5,4,1,5,3)[j]],op)
        if j:dot(a,b,r,col)
        else:nib(a-2*r,b-3*r*u,a+3*r,b+r*u,r*1.7,col)

def storm_time(f):
    return min(f,5145)

def plasma(f):
    # Only the approach is moving. Frame 5145 is the fixed drawing for all 104 silent frames.
    t=storm_time(f)
    drift=(t-5145)/30
    s=ease(t,5060,5145)
    with at(0,0):
        background()
        with at(-144*(1-s),36*(1-s),1,0,1-.071*(1-s)):
            breaker(False)
            grains(False,drift*.42)
        for j in range(17):
            u=(j*713+drift*451)%2184-272
            v=93+(j*187)%753
            nib(u,v,u+112+21*(j%4),v-54,3.1,0x55766c63)
        wash(1179,665,188,293,0x56eee3cf)

def journey(f):
    z=1.83-.83*ease(f,5069,5145)
    a,b=PIVOT
    if f<5145:a,b=960,540
    with at(a,b,z*lens(f)):
        with at(-a-323*(z-1),-b-106*(z-1)):
            plasma(f)
            crossing(f)
            if f<5145:
                for i in range(72):
                    u=(i*1237+(f-5145)*27)%2170-210
                    y=31+i*79%940
                    nib(u,y,u+19+i%5*5,y-8,2.7,alpha(PALE,.26*(1-ease(f,5119,5145))))

BORDER='M1347 814 L1659 814 1659 463 1035 463 1035 814 1347 814'
def sketch(f):
    q=Frame(f)
    p=ease(f,4970,4984)
    k=seg(f,4970,5023)
    zoom=ease(f,5029,5086)
    Z=mix(1.498+.058-.515*ease(f,book.plant,book.threshold),3.27,zoom)
    y=mix(504+83*sin(pi*q.u),638,zoom)
    roll=mix(-.42-5.78*q.u,0,zoom)
    screen(mix(1352-17*q.u,1347,zoom),y,Z,roll)
    book.story(q)
    if p<1:
        with at(0,0,1,0,1,1-p):book.gilded(q,actor=False)
    with at():
        clip(1035,463,624,351)
        if f>=5023:
            with at(1035,463,.325):
                reveal=ease(f,5024,5057)
                if reveal:
                    cut(sk.Path.Circle(1890,177,2314*reveal))
                    plasma(f)
    trace(BORDER,k,SOOT,6.9)
    trace(BORDER,k,0xffca842f,3.5)
    if k>=1:
        with at(op=ease(f,5023,5031)):
            engrave.cartouche(1024,452,646,373,I,.43)
    x=1282+440*ease(f,4970,5016)-160*ease(f,5040,5058)
    drop=ease(f,5017,5035)
    hand=ease(f,5009,5019)*(1-ease(f,5035,5047))
    with at():
        redline(bez(-53,1212,731,1068,783,1063,949,921,1094,814,1202,886,1347,814),1,6)
        if k<1:
            pm=sk.PathMeasure(path(BORDER),False)
            pt,tn=pm.getPosTan(k*pm.getLength())
            tilted_pen(pt.x(),pt.y(),-88+53*ease(k,0,.37)+24*sin(pi*k),.842,.53)
        else:
            with at(op=1-ease(f,5023,5038)):tilted_pen(1347,814,-35,.842,.4)
        if f<5016:
            # Walk along the line she is drawing. The pencil leaves her hand to trace the border.
            u=ease(f,4970,5016)
            ink.fatima(f,x,814,.79,mode='walk',phase=2.4*u,lean=5,glasses=1,look=.86,tilt=-9*u,
                       targets=[(92,-230),(-52,-191)],grips=[False,False],held=None,portrait_arm=True)
        elif f<5056:
            glasses_actor(f,x,814-55*ease(f,5045,5056),.79,drop,hand,False,step=ease(f,5041,5057),exit=True)
        else:
            with at(1035,463,.325):
                clip(0,0,1920,1080)
                step=ease(f,5056,5086)
                h=mix(789,224,step)
                X=1641-121*step
                actor(f,X,896,h,'ash',0,anchor=5249)

def fall(f,samples):
    # Expose the unmodified city behind the falling sand in the same shot.
    old=scene.render(f,1920)
    A.begin(1920*samples)
    if samples==2:
        import skia as sk
        image=sk.Image.fromarray(old,colorType=sk.ColorType.kRGBA_8888_ColorType)
        A.c.drawImage(image,0,0)
    else:A.buf[:]=old
    u=seg(f,5249,5278)
    # A sheet of foil catches the light, then drops below the gate.
    d=1259*u*u
    a,b=PIVOT
    z=mix(lens(5248),1,ease(u,0,.8))
    with at(a,b+d,z,0,z,1-ease(u,.59,.99)):
        with at(-a,-b):
            breaker(True);grains(True,u)
    x,y,h=projected(5248)
    y-=.44*h
    # The joint of the wave and the city is the exact point of her last step.
    if u<.24:
        with at(a,b,lens(5248),0,lens(5248),1-ease(u,0,.24)):
            with at(-a,-b):crossing(f)
    with at(x,y,1+1.72*ease(u,0,.64),0,1+1.72*ease(u,0,.64),1-ease(u,.22,.73)):
        wash(0,0,372,336,0xfaffc14c)
        wash(0,0,133,184,0xffffef9b)
        r=rng(52)
        for i in range(51):
            with at(0,0,1,i*360/51):
                p=r.uniform(134,507)
                poly([(0,0),(p,-r.uniform(1,9)),(.71*p,2)],0x61fff6b3)
        star(0,0,95,SUN,4,.14)
    r=rng(5249)
    for i in range(536):
        a=r.uniform(-150,2048)
        b=r.uniform(36,999)
        v=r.uniform(.56,1.49)
        y=b+u*u*1186*v
        if y<1114:
            with at(a+u*r.uniform(-269,269),y,r.uniform(.38,1.56),f*v*13):
                poly([(-3,-19),(6,-7),(5,13),(-5,9)],alpha(SUN if i%2 else GOLD,1-ease(u,.62,.99)))
    wash(1071,319,1130,828,alpha(0xffffd972,.63*(1-ease(u,0,.68))))
    for j in range(7):
        x=728+202*j
        star(x,318+182*sin(j*17),(.5+.5*cos(tau*u+1.3*j))*58*(1-u),LIT,4,.15)
    if u>=.98:return old
    return cv2.resize(A.buf,(1920,1080),interpolation=cv2.INTER_AREA) if samples>1 else A.buf.copy()
def surge(f,samples):
    if f>=5249:return fall(f,samples)
    if f<5087:
        sketch(f)
        return finish(0,0,dest=1920)
    journey(f)
    return plate()
