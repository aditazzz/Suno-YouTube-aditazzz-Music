"""The last train crosses the fore edge. The camera lets the very last root get clear."""
from timecode import *
from hero_ink import xy
from v3_print import override
from contextlib import contextmanager
import volume,binding,foreedge,scene,v3_troupe as troupe,hero_oasis as palm
from foreedge import path0,tangent,LANDING

# At this scale a pair of colour separations gives a positive, sharp-edged print.
# Save the outer blue tie to be pulled in a second colour on top of the key.
@contextmanager
def printink():
    BW=sk.ColorFilters.Matrix([.82,1.97,.34,0,-1.021]*3+[0,0,0,1,0])
    navy=[(I>>v&255)/255 for v in (16,8,0)]
    stock=[(C>>v&255)/255 for v in (16,8,0)]
    ramps=sk.ColorFilters.Matrix([r for a,b in zip(navy,stock) for r in (b-a,0,0,0,a)]+[0,0,0,1,0])
    A.c.saveLayer(None,sk.Paint(ColorFilter=sk.ColorFilters.Compose(ramps,BW)))
    try:yield
    finally:A.c.restore()

def extend():
    # Open the desk out beyond the right edge of the previous lens.
    im=volume.plank()
    with at(-1260,-1065,3.17,-2):
        A.c.drawImage(im,0,0,sk.SamplingOptions(sk.FilterMode.kLinear))
        rect(0,0,2048,2048,alpha(0xff271b20,.31))
    rect(-1010,-870,6000,3540,radial(1140,246,1663,[0x00ffdcad,0x5525140e,0xcf131325]))
    rect(1900,-750,3136,2310,radial(3468,-15,1514,[0xfffff7d0,0x9affcf74,0x14ffd695,0x00ffefd4]))
    with at(2814,-347,1,-5):
        rect(-94,0,2429,609,alpha(I,.36),0,8,27)
        rect(-74,0,2363,566,grad(0,0,21,560,[I,0xff704629,I]))
        for i in range(7):
            rect(i*348,0,365,496,grad(0,0,0,501,[0xffffd580,C,0xfff3cea8]))
            rect(i*348-11,0,42,535,grad(-11+348*i,0,348*i+26,0,[0xffa77748,I,0xfff2d4a9]))
            line(i*348,0,i*348,497,0xffcb9d57,1.9)
        rect(-37,518,2461,67,grad(0,496,0,569,[0xff704629,0xffffce83,P,0xff86613c]))
        for y in range(4):nib(-19,521+y*13,2330,521+y*13,2.6,I)
    # The light lands on wood through all the panes of the casement.
    with at(2903,4,1,-5):
        A.c.skew(-.574,0)
        for i in range(6):
            for j in (1,2,3):rect(311*i,482*j-119,281,435,alpha(0xffffdd8e,.29),0,7,13)
    rect(1770,-456,3072,2114,radial(4248,521,1642,[0xe9ffdb94,0x91ffc363,0x00ffd477]))

def lens(q):
    u=q.u
    x=LANDING+2296*u
    reveal=ease(q.f,6120,6154)
    # Hold enough room at the left for both blue ribbons on the smallest tree.
    cx=x-745-270*reveal+12*sin(pi*u)
    cy=542+32*sin(pi*u)-9*reveal
    z=.908-.176*reveal+.005*ease(u,.57,1)+.005*q.hit
    return x,(cx,cy,z,6-10*u)

def lightrope(left,right,t):
    # A taut string between two brass rings. When the ground curves up
    # under the well, the runners lift the lamps together to clear its roof.
    a=left;b=right
    d=b.real-a.real
    sag=34+9*sin(1.96*t-.8)
    for x,h in ((b.real-253,217),(a.real+181,218)):
        w=seg(x,a.real,b.real)
        clearance=path0(x)-h-63-mix(a.imag,b.imag,w)
        sag=min(sag,clearance/max(.48,4*w*(1-w)))
    c=(a+b)*.5+2j*max(6,sag)
    p=quad(*xy(a),*xy(c),*xy(b))
    show(p,I,6.5)
    show(p,C,1.4)
    for j in range(7):
        w=.183+.634*j/6;v=1-w
        k=a*v*v+2*c*w*v+b*w*w
        angle=14+19*sin(t-.43*j-1.4)+4*sin(t*2-.66*j)
        with at(*xy(k),.706+.039*sin(pi*w),angle):
            line(0,-1,0,17,I,5)
            dot(0,11,5,C,1.8)
            art('M-15 27 L-21 48 Q-17 67 -7 68 L7 68 Q17 67 21 48 L15 27Z',C,I,5.4)
            show('M-11 30 Q-21 48 -8 66 M11 30 Q21 48 8 66',I,2.8)
            show('M-23 29 Q-6 15 -6 12 L6 12 Q6 15 23 29 Q2 34 -23 29Z',I)
            line(-14,26,14,26,C,2.4)
            show('M-18 64 L18 64 Q10 77 0 75 Q-10 77 -18 64Z',I)
            dot(0,76,4.2,I)
            star(0,46,12.5,I,4,.27)
    for pt in (a,b):
        dot(*xy(pt),7,I);dot(*xy(pt),3.8,C)

def blue(t):
    bob=6*cos(t*2-.33)-17*(1-cos(2*t))
    lean=3.6*sin(t-.8)
    with at(0,-151+bob,1,lean*.63):
        with at(-81,-422,1,1.7*lean):
            for j in (0,1):
                y=111+89*j+18*sin(t+j)
                p=bez(3,29,94,25,74,y+28,218,y-30+26*sin(t-.5*j))
                show(p,I,48);show(p,C,36);show(p,0xff125f90 if not j else 0xff318bb2,28)
                show(p,0xffa8d4da,4.8)
            dot(4,29,22,I);dot(4,29,15,C);dot(4,29,8,0xff2c7191)

def runroot(t,bob):
    # The weight goes onto one root for less than half a cycle. Ground
    # travel on a support beat is measured at the actual scale of the tree.
    for side in (-1,1):
        v=(t/(2*pi)+.196+.5*(side>0))%1
        speed=rootground[0];x0=rootground[1];z=rootground[2];sh=rootground[3]
        reach=speed*.201/z
        if v<.402:
            x=reach*(v/.201-1)
            h=0
        else:
            u=(v-.402)/.598
            h=sin(pi*u)
            x=reach*(1-2*smooth(u))+speed/z*.055*sin(tau*u)
        y=-7-62*h+(path0(x0-z*x)-path0(x0))/sh
        knee=complex(x*.46-30*h,-80+bob*.47-43*h+(y+7+62*h)*.48)
        palm.root_arm(complex(11*side,-147+bob),knee,complex(x,y),6-12*h,side>0)
    for j in range(5):
        x0=(j-2)*10;d=sin(t-.8+j*.2)
        p=bez(x0,-160+bob,x0+2,-135+bob,x0*2+25*d,-121+bob,x0*2+17,-102+16*d,
              x0*2+11,-83+16*d,x0*2.4+10,-89+13*d,x0*2.7+27,-75+15*d)
        show(p,I,5.3)

def running_legs(x,scale,tilt):
    # Draw the stepping shoe at its fixed place on the curved path, then
    # transform it into the moving cutout. Two steps per beat under each prop.
    angle=radians(tilt)
    inv=complex(cos(angle),-sin(angle))
    velocity=2296*1800/(161*131.9)
    def leg(hx,hy,t,l,side,ink,color,shoe):
        window=.264
        v=(t/tau+.5*side+window*.5)%1
        stance=velocity*window
        if v<window:
            delta=stance*(.5-v/window);lift=0;pitch=0
        else:
            u=(v-window)/(1-window)
            delta=stance*(smooth(u)-.5)-sin(tau*u)*velocity*(1-window)/tau*(1-sin(pi*u))**3
            lift=sin(pi*u)**1.45*16
            pitch=21*sin(tau*u)
        world=x-hx*scale+delta
        pad=(complex(world-x,path0(world)-path0(x)-lift)*inv)/scale
        ax=-pad.real;ay=pad.imag-6
        arc=tangent(world)-tilt
        nx=.48*hx+.52*ax-29-7*lift/19
        ny=hy*.49+ay*.51-14*lift/19
        p=quad(hx,hy,nx,ny,ax,ay)
        show(p,I,20);show(p,color,10)
        with at(ax,ay,1,-arc+pitch):
            art('M-8 -5 Q-25 -5 -29 6 L12 6 9 -6Z',I,I,4.3)
            nib(-24,1,3,-2,3.6,C)
    return leg

def spill(t,x,y,d=1,seed=0):
    with at(x,y,.74,0,1):
        original_water(t,0,0,d,seed)
original_water=troupe.water

def play(kind,x,t,scale):
    global rootground
    y=path0(x)
    if kind in ('first','last','little'):
        small=kind=='little'
        z,sh=scale
        rootground=(2296*1800/(161*131.9)/(2 if small else 1),x,z,sh)
        with at(x,y,-z,0,sh):
            with printink(),override(palm,roots=runroot):
                tie=troupe.palm(t)
            if small:blue(t)
        return complex(x-z*tie.real,y+sh*tie.imag)
    if kind in ('well','tent'):
        with at(x,y,-scale,.58*tangent(x),scale):
            with printink(),override(troupe,runner_leg=running_legs(x,scale,.58*tangent(x)),water=spill):
                if kind=='tent':troupe.tent(t)
                else:troupe.well(t)
        return
    i=int(kind[-1])
    with at(x,y,1,tangent(x)):
        foreedge.camel(0,0,scale,t,i==0,0)
    return

def positions(q,x):
    f=q.f
    stride=(f-6120)*131.9/1800
    t=tau*stride
    for i in range(4):
        pos=x-426-235*i
        yield 'camel'+str(i),pos,(pos-i*11)/147+.1*i,.952+.028*q.u
    yield 'first',x-1341,t+.36,(.56,.694)
    yield 'well',x-1541,t+1.61,.428
    yield 'tent',x-1775,t+2.55,.445
    yield 'last',x-1975,t+.95,(.56,.686)
    yield 'little',x-2162,2*t+.81,(.327,.342)

def company(q,x):
    places=list(positions(q,x))
    for kind,pos,t,s in places:
        oval(pos+10,path0(pos)+14,76 if kind!='little' else 45,13,alpha(I,.43),blur=7)
    anchors={}
    with keyline(x-2320,130,2120,847,5.5):
        for who,pos,t,s in places:
            anchors[who]=play(who,pos,t,s)
        lightrope(anchors['last'],anchors['first'],places[4][2])

def desk(q):
    x,cam=lens(q)
    screen(*cam)
    extend()
    binding.flatten(q)
    binding.brass()
    y=path0(x)
    z=.833+.244*ease(q.u,.04,.71)
    a=tangent(x)
    foreedge.rail(q,x,y,a,z)
    company(q,x)
    with live(),keyline(x-554,y-631,1126,832,5.5):
        binding.rider(q,x,y,a,z,pi*kclock(q.f),bend=11,lean=7,pocket=True)
    rect(-730,-800,5600,3000,radial(3530,272,1675,[alpha(C,.12),alpha(P,.02),alpha(N,.20)]))
    binding.glints(q,.53)

def exposure(f,samples):
    with override(binding,roll=desk):
        return scene.render(f,1920)
