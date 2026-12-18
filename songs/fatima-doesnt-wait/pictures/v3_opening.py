"""The sitter before she steps down from the plate, pulled from the same key as dawn."""
from press import *
from hero_ink import cutline as edge
from hero_tresses import ribbon
from v3_print import override,printed
import cast

# Use the same lid, iris, lip and brow cuts as dawn. Interpolate across the
# bridge as she turns to the reader. These curves are in the large portrait units.
def eye(j,q,blink,gaze,down,brow,glasses):
    far=max(0,j*q)
    cx=45*q+j*(62-7*abs(q))
    with at(cx,1-5*far,j*(1-.265*far),-1+5*far,.99-.075*far):
        with at(0,-39-16*brow-13*glasses,1,8+blink*2+2*far-2*brow):
            show('M-38 -3 Q-39 -9 -31 -12 C-6 -18 7 -24 25 -19 Q42 -14 53 -1 C42 -8 27 -12 16 -10 C-5 -7 -27 3 -34 1 Q-37 0 -38 -3Z',I)
            edge('M-35 -10 C-10 -16 11 -26 33 -16',2.7,I)
            for i in range(3):edge(quad(-34+i*4,0-i,-37+5*i,-4-i,-38+6*i,-11-i),2.4,I)
        if glasses>.975:return
        h=1-blink
        upper=bez(-39,5,-22,20-45*h,11,22-45*h,40,-6)
        lower=bez(-39,5,-14,19+3*h,17,20+4*h,40,-6)
        shape=sk.Path(upper).cubicTo(17,24,-14,22,-39,5).close()
        if h>.052:
            show(shape,C)
            with at():
                cut(shape)
                x=j*(12.4*gaze-1.8*q)
                with at(x,-1+down):
                    dot(0,0,20.4,I)
                    arc(0,-1,16.2,16.2,39,140,C,2.8)
                    for k in range(4):
                        a=radians(50+24*k)
                        nib(12*cos(a),12*sin(a),18.5*cos(a),18.5*sin(a),1.7,C)
                    dot(-7.4*j,-5.5,6.65,C);dot(6.5*j,6.6,2.75,C)
            edge(lower,4.3,I,.15,.33)
            edge('M-31 14 Q-9 27 9 21',2,I)
        edge(bez(-35,-4,-12,-2-42*h,11,1-40*h,36,-17),3.65,I)
        edge(upper,8.3,I,.22,.37,.87)
        pm=sk.PathMeasure(upper,False)
        # The lashes turn with the eyelid on the same six-frame blink.
        for k in range(4):
            pos,_=pm.getPosTan(pm.getLength()*(.644+.107*k))
            x,y=pos.x(),pos.y()
            edge(quad(x,y,x+7.3,y+.4,x+9+k*.74,y-10.4+blink*14-k*.3),4.1-.21*k,I,.65,.01,.22)
        if h>.26:
            for k in range(2):nib(19+6*k,12-4*k,28+6*k,13-4*k,2.7,I)

def mouth(q,s):
    with at(53*q,111,1.14-.18*abs(q),-3.4-s*2,1.06):
        # The bow and the pale incision on the lower lip stay separate in ink.
        upper=bez(-40,-6,-26,-5,-19,-14,-8,-12,-5,-11,-3,-9,0,-10,15,-18,19,-5,44,-10-s*4,
                   20,2,6,6,-1,4,-11,6,-27,0,-40,-6)
        lower=bez(-40,-6,-28,-2,-12,3,0,2,17,0,31,-5,44,-10-s*4,
                    30,-2,21,15,3,16,-18,20,-23,5,-40,-6)
        show(lower,I);show(upper,I)
        edge(bez(-41,-6,-24,-6,-16,1,-6,-1,0,-3,1,1,7,-1,22,-2,30,-5,45,-11-s*4),5,I,.4,.3)
        edge('M-23 -2 Q-6 6 27 -4',3.8,C)
        edge('M-21 6 Q-9 15 4 9',5.75,C)
        edge(quad(27,-4,43,-9-s*3,48,-16-s*4),6.4,I)
        nib(49,-13-s*4,52,-6-s*4,3.1,I)
        nib(-43,-8,-36,-5,4,I)
        nib(-14,25,14,23,3.5,I)

def engraving(look,f,glasses,fog,smile,flow):
    q=look
    blink=max(sin(pi*seg(f,k,k+6)) for k in (39,139,234,288,366,385,453))
    glance=1-ease(f,0,11) if f<42 else .09*sin(.043*f)+.78*ease(f,83,93)*(1-ease(f,124,135))+.78*ease(f,229,239)*(1-ease(f,392,407))
    down=7.8*ease(f,101,118)*(1-ease(f,156,173))
    arch=ease(f,8,18)*(1-ease(f,143,157)+ease(f,177,199)-ease(f,219,234)) if f<260 else .22+.22*sin(f*.087)
    amuse=.22+.6*ease(f,19,37)-.41*ease(f,87,118)+.54*ease(f,170,218)-.34*ease(f,354,382)
    # The chin turns farther than the temples. The neck and the hat register
    # at the old marks, even through the quick nod at the end of shot two.
    with at(0,0,.213,0,.211):
        p=sk.Path().moveTo(-132,-83).cubicTo(-126,-213,126,-213,132,-83)
        p.cubicTo(140,-45,130,-10,137,25)
        p.cubicTo(142,64,124+q*4,91,99+q*11,113-13*q)
        p.cubicTo(70+q*18,140-14*q,36+q*46,169,46*q,170)
        p.cubicTo(-36+46*q,169,-70+q*18,140+14*q,-99+q*11,113+13*q)
        p.cubicTo(-124+q*4,91,-142,64,-137,25).cubicTo(-130,-10,-140,-45,-132,-83).close()
        art(p,C,I,9.1)
        with at():
            cut(p)
            for k in range(6):
                edge(quad(-155+k*7,49+k*6,-128+k*7,97+k*3,-86+k*9,146),4.15,I)
            for j in [-1,1]:
                with at(0,0,j,0,1):
                    edge('M109 31 Q94 42 80 43',2.25,I)
                    for x,y,r in [(100,47,1.74),(90,51,1.47),(95,41,.85),(79,47,1.16)]:
                        dot(x,y,r,I)
        for j in (-1,1):
            eye(j,q,blink,glance,down,arch if j==-1 else .09,glasses)
        with at(57*q,0):
            edge(bez(4*q,4-13*abs(q),-1+6*q,26,22*q,43,21*q+1,49,
                     21*q+2,55,15*q,59,8*q-2,59),3.3+1.24*abs(q),I,.04,.35,.75)
            edge(quad(-21,57,-15,53,-8,62),6.3,I)
            edge(quad(11,62,16,56,21,57),4.5,I)
            nib(-5,65,6,65,3.6)
            nib(2,71,4,78,2.2)
        mouth(q,amuse)
        with at(-126+17*q,13):
            art('M13 14 C-22 -44 -49 8 -24 43 Q-13 56 -8 70 Q8 83 15 64',C,I,7)
            edge('M-23 25 Q-19 -1 -2 19 Q10 36 -3 48',5.6,I)
            dot(1,65,11.2,I);dot(-1,62,5.45,C)
            arc(2,91,12,22,-103,255,I,5.8)
    crown(q,f,flow)

@lru_cache(64)
def ground(knots):
    # Keep the curl under the ear round when the lens cuts in close.
    bigger=tuple(tuple(4*x for x in row) for row in knots)
    return tuple((p*.25,w*.25) for p,w in ribbon(bigger))

def strand(knots,phase,wind=1,depth=1):
    # Use the same spline envelopes that throw light at sunrise. Here
    # the rolled edges are reserves in the dark ink.
    pts=ground(knots)
    n=len(pts)-1
    linework=[]
    for i,(p,w) in enumerate(pts):
        u=i/n
        linework.append(p+wind*u**1.26*complex(3.7*sin(phase-u*3),3.1*cos(phase*.72-u*2.5)))
    tangent=[]
    for i,(p,w) in enumerate(pts):
        d=linework[min(n,i+1)]-linework[max(0,i-1)]
        tangent.append(-1j*d*(w/max(.01,abs(d))))
    def track(a,l=0,r=1):
        return [(v.real,v.imag) for v in (linework[i]+a*tangent[i] for i in range(int(l*n),int(r*n)+1))]
    shape=track(1)+track(-1)[::-1]
    poly(shape,I,1.4);poly(shape,I)
    stroke(track(.64,.03,.964),C,1.18*depth)
    stroke(track(.27,.21,.68),C,.63*depth)
    stroke(track(-.62,.08,.86),C,.96*depth)
    stroke(track(-.26,.31,.58),C,.54*depth)
    # A second narrow sliver widens, then dies into the uncut underside.
    a=track(.44,.06,.26)
    b=track(.64,.06,.26)
    poly(a+[(x[0]+(y[0]-x[0])*sin(pi*j/(len(a)-1)),x[1]+(y[1]-x[1])*sin(pi*j/(len(a)-1))) for j,(x,y) in enumerate(zip(a,b))][::-1],C)

def crown(q,f,flow):
    with at(-q*1.3,-.3):
        # Side part. Keep its strands under the rib of the moving cap.
        show('M-37 10 C-54 -14 -41 -45 -20 -46 C-4 -59 11 -52 15 -48 Q41 -45 39 -17 L34 9 Q28 -13 25 -18 Q11 -25 7 -35 C-5 -20 -30 -25 -29 3 Q-33 -4 -37 10Z',I)
        show('M-41 -3 C-47 -34 -20 -48 3 -48 M-37 -16 Q-32 -39 -4 -42 M-32 -30 C-17 -40 -4 -34 6 -45 M-35 -5 C-32 -30 -3 -25 6 -41 M10 -44 Q14 -28 32 -22 M16 -43 Q33 -38 34 -23 M13 -46 Q34 -42 37 -24 M-3 -49 Q-8 -47 -16 -47',C,1.15)
        show('M-33 -8 Q-29 -22 -9 -26 Q3 -30 7 -38 M11 -41 Q23 -39 30 -28 M-26 -34 Q-5 -39 4 -43',C,.61)
        p=f*.12
        strand(((-36,-17,6),(-44,5,-26,4,-33,22,4.8),(-42,37,-23,45,-31,57,3.7),
                (-40,71,-51,55,-41,53,1.1),(-38,52,-37,58,-40,57,.2)),p,.68+.52*flow,1.04)
        strand(((32,-25,5),(42,-12,28,1,34,15,4),(42,33,25,37,32,47,2.9),
                (39,55,46,47,42,43,1),(39,41,38,45,40,44,.15)),p-.83,.52,.85)

def curls(flow,look,f):
    # Shoulder mass falls in eight independent cascades. The hair lags
    # the turn and swings out behind her when she walks off the plate.
    with at(-look*2.7,0):
        p=(f-12)*.097
        wind=.78*flow+.044*sin(p)+.034*sin(.66*p)
        for j in (6,5,7,4,3,2,0,1):
            m=j/7;offset=j*1.648
            x=35*m-17.5
            reach=(.11+wind)*(95+13*sin(4*m))+5*sin(p+offset)
            length=114+19*sin(4*m)+14*cos(offset)-39*wind
            h=length+6*sin(p+offset)
            tip=x*1.95-reach
            a=sin(offset)*8-6*cos(p+offset)
            r=12+2*cos(offset+f*.074)
            knots=((x,-8,6.9),(x-12+a,-1,x+7+a,23,x-reach*.24,30+a*.33,8.2),
                   (x-reach*.46-a,47+a,x-reach*.22-8,h*.58+5*sin(offset),x-reach*.57,h*.69,9.55),
                   (x-reach*.84+12*sin(p+offset),h*.77-10,tip+r+7,h-2,tip,h,7.45),
                   (tip-r*1.9,h+3,tip-r*1.2,h-24,tip-2,h-14,3.7),
                   (tip+4,h-9,tip-1,h-4,tip-5,h-9,.36))
            strand(knots,p+offset,1.52,1.35)
        if wind>.06:
            q1=wind*51+33
            with at(op=ease(wind,.06,.26)):
                edge(bez(-16,-3,-23,23,-q1,38,-q1,56,-q1,76,-q1-19,71,-q1-11,63,-q1-8,60,-q1-6,65,-q1-8,66),1.85,I)

def plate(f,samples):
    with override(cast,_human_face=engraving,locks=curls):
        return printed(f,samples)
