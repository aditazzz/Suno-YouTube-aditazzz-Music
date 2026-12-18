"""Both pictures use one doorway and one action on the hinge of her glasses."""
from v3_parade import *
import v3_sleeves
from timecode import Frame
from finish import finish
import cast as ink,engrave as page,questions,chart,scene
from v3_scene import plate
from contextlib import contextmanager

@contextmanager
def inkprint(blue=False):
    # Re-map the colour values of the plate onto its two printer's inks.
    if blue:
        cm=[.46,.89,.27,0,.015, .48,.92,.26,0,.028, .41,.89,.25,0,.081, 0,0,0,1,0]
    else:
        cm=[.59,1.21,.28,0,-.48, .56,1.14,.27,0,-.42, .48,1.01,.23,0,-.29, 0,0,0,1,0]
    A.c.saveLayer(None,sk.Paint(ColorFilter=sk.ColorFilters.Matrix(cm)))
    try:yield
    finally:A.c.restore()

def inside_gate(f,night,tap,run):
    u=ease(f,tap,tap+14)
    t=phase(1679)+2.14*u+phase(max(f,tap+8),tap+8)
    if night:sky_night(run,t,.1,0,90*run)
    else:day(run,t,60*run)
    fn=horizon(876,100*run,-.02,.43)
    sand(fn,100*run,night)
    if night:road(fn,100*run)
    # The root unfolds in the very plate she has touched.
    x=863+73*run
    with at(x,fn(x),1.02):
        a=complex(x,fn(x))+1.02*cast.palm(t,u)
    with at(1374,fn(1374),.9):cast.well(t+.84,u)
    with at(1828,fn(1828),1.02):
        b=complex(1828,fn(1828))+1.02*cast.palm(t+1.28)
    cast.garland(a,b,t,44,.93,1,5)
    if night:
        from v3_starlight import rider
        rider(438,433,.53,-9,.66)

def paper(blue):
    if blue:
        A.c.clear(N)
        rect(-259,-286,2631,1637,radial(814,546,1071,[0xff253d66,0xff0b1731]))
        chart.field()
        with at(931,519,.947,14):chart_lines()
    else:
        page.page(0,x=46)
        page.flourish(987,104,.72)
        for y in (123,965):
            line(141,y,1778,y,0x8c162733,2)
            line(152,y+6,1765,y+6,0x59162733,1.4)
def border(x,y,s,blue):
    tone=P if blue else I
    w,h=1920*s,1080*s
    rect(x-22,y-22,w+44,h+44,N if blue else P)
    page.cartouche(x-23,y-23,w+46,h+46,tone,.93)
    rect(x-2,y-2,w+4,h+4,tone,3)
def glasses_actor(f,x,y,z,drop,contact,blue,step=0,exit=False):
    look=.88 if not exit else .79-.6*drop
    dip=9*(1-drop)-12*drop+6*sin(.16*f)
    hinge=contact
    lean=9+11*drop+6*sin(.15*f)
    hand=(94+22*drop,-235-17*drop)
    arm=(-43-31*drop,-192)
    with keyline(x-717,y-1158,1534,1474,5 if not blue else 6):
        if blue and exit:
            with at(x,y,z):ink.pencil(0,10)
        draw=v3_sleeves.verso_actor if exit else v3_sleeves.fatima
        draw(f,x,y,z,lean=lean,tilt=dip,look=look,glasses=1-.367*drop,held=None,
                    targets=[hand,arm],grips=[False,False],adjust=hinge,portrait_arm=True,near=1,
                    flow=.31+.3*step,flip=exit,
                    feet=[(29+51*step,-47*sin(pi*step),-6*sin(pi*step)),(-31+17*step,0,0)])
def enter(f,samples,blue=False):
    if 1482<=f<1499:
        from v3_hinge import across
        return across(f)
    if f<1482:
        # The lamp and spoken aside stay in the v2 drawing. Silence the former loose type.
        old=questions.suspended
        try:
            questions.suspended=lambda q:None
            return scene.render(f,1920)
        finally:questions.suspended=old
    a,b,tap=(2928,3026,2965) if blue else (1492,1556,1510)
    drop=ease(f,a+(12 if blue else 3),tap-2)
    hand=ease(f,a,tap-8)*(1-ease(f,tap+1,tap+13))
    step=ease(f,tap+3,b-14)
    push=ease(f,tap-4,b-2);transfer=int(f>=(3010 if blue else 1538))
    # The plate occupies exactly the gate by the last exposure. The frame itself passes the lens.
    x=mix(712,-20,push);y=mix(192,-12,push);s=mix(.576,1.022,push)
    px=mix(518,x+365*s,step)
    py=mix(924,y+875*s,step)
    z=mix(1.56,1.54*s,step)
    paper(blue);border(x,y,s,blue)
    run=ease(f,tap,b-4)
    # Record once. Ink and colour share paths, so no element jumps when the iris crosses it.
    rec=sk.PictureRecorder();old=A.c
    A.c=rec.beginRecording(sk.Rect.MakeWH(1920,1080))
    try:inside_gate(f,blue,tap,run)
    finally:A.c=old
    p=rec.finishRecordingAsPicture()
    reveal=ease(f,tap-6,b-20)
    origin=complex(551,315)
    with at(x,y,s):
        clip(0,0,1920,1080)
        if reveal<1:
            with inkprint(blue):A.c.drawPicture(p)
        if reveal>0:
            with at():
                if reveal<1:
                    cx=(origin.real-x)/s;cy=(origin.imag-y)/s
                    radius=2640*reveal
                    mask=sk.Path.Circle(cx,cy,radius)
                    cut(mask)
                A.c.drawPicture(p)
                if reveal<1:
                    dot(cx,cy,radius-4,GOLD,9)
                    dot(cx,cy,radius-26,alpha(SUN,.53),3)
        if transfer:
            with at():
                clip(0,0,1920,1080)
                walk(f,365-3.2*(f-(3010 if blue else 1538)),1.38,lambda a:875,blue)
    if 0<reveal<.65:
        p=bez(551,315,587,249,622,433,711,464,769,482,903,508,956,475)
        with at(op=1-ease(reveal,.11,.64)):
            trace(p,ease(f,tap-7,tap),R,12)
            trace(p,ease(f,tap-7,tap),SAND,4)
    if transfer<1:
        glasses_actor(f,px,py,z,drop,hand,blue,step)
    land=3010 if blue else 1538
    if abs(f-land)<5:
        a=1-abs(f-land)/5
        wash(x+s*364,y+s*441,s*342,s*591,alpha(0xffffcd6a,.4*a))
        for i in range(17):
            theta=tau*i/17
            star(x+s*(365+cos(theta)*(212+13*(f-land))), y+s*(500+362*sin(theta)), a*(8+i%5*3),SUN)
    if tap-1<=f<=tap+9:
        p=seg(f,tap-1,tap+9)
        cx=x+15;cy=py-251*z
        wash(cx,cy,90,90,alpha(SUN,.62*sin(pi*p)))
        star(cx,cy,48*sin(pi*p),GOLD,8,.28,.41)
    return plate(blue)

@platecache
def empty():
    rect(0,0,1920,1080,P)
    page.sun(387,323,159,I,P)
    for k in range(36):
        nib(617,90+9*k,2023-k*18,74+9*k,1.4+1.9*cos(k/15),0xb3152436)
    page.dune(421,640,1392,188)
    page.dune(1516,643,1495,157,flip=True)
    page.dune(827,710,1774,126)
    rect(0,636,1920,444,P)
    for j in range(22):nib(24+j*17,645+3*j,1847-12*j,636+4*j,2.6,I)
    for j,(x,y) in enumerate([(221,874),(529,837),(816,789),(1129,744),(398,984)]):
        oval(x,y,84,21,I);arc(x,y+2,95,29,10,170,I,4.2)
        for k in range(9):
            a=k*tau/9
            nib(x+110*cos(a),y+31*sin(a),x+149*cos(a),y+42*sin(a),5,I)
    for j in range(24):
        x=1366-63*j;y=924+27*sin(j*.36)
        oval(x,y+14*(-1)**j,14,6,alpha(I,.64))
    page.bush(1789,907,.76)

def exit_page(f,samples,blue=False):
    a,b=(3807,3852) if blue else (2387,2429)
    pull=ease(f,a,a+26);change=ease(f,a+3,a+17)
    s=mix(1,.593,pull)
    x=mix(0,146,pull);y=mix(0,194,pull)
    if pull:paper(blue);border(x,y,s,blue)
    with at(x,y,s):
        clip(0,0,1920,1080)
        if change<1:
            if blue:
                from v3_starlight import reach
                reach(f)
            else:
                # The released line runs right off its original print.
                with at():
                    rect(0,0,2877,1200,P);release(f)
        if change:
            with at():
                # A fresh impression wipes the plate, leaving no double image.
                edge=2200*(1-change)-155
                cut(bez(edge-155,-70,edge+195,198,edge-139,865,edge+142,1171).lineTo(2288,1171).lineTo(2288,-70).close())
                if blue:
                    from v3_starlight import constellation
                    constellation(f)
                else:
                    empty()
                    mapreader(seg(f,a+6,b),1482,944,1.24,ink=True)
    if pull:
        drop=1-ease(f,a+19,b-5)
        hand=ease(f,a+12,a+21)*(1-ease(f,b-9,b))
        px=1518+811*(1-pull)
        glasses_actor(f,px,925,1.62,drop,hand,blue,exit=True)
        if not blue:page.flourish(x+960*s,y+1080*s+80,.72)
    return plate(blue)
