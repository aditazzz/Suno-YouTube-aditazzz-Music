"""Picture One. Portrait coordinates relative to the eye line, looking into the light at frame left."""
from hero_ink import *

# The high cheek, brief chin and lifted corners of the opening plate.
SKIN='M-122 -107 Q-154 -61 -137 -22 C-132 -7 -146 10 -142 37 C-139 70 -122 85 -112 109 C-103 130 -95 151 -73 164 C-60 173 -43 171 -27 165 C7 154 67 135 96 99 Q119 71 124 41 Q148 -42 95 -108 C32 -175 -80 -157 -122 -107Z'
def complexion():
    whole(SKIN,grad(-130,2,106,44,[0xffffc576,0xfffba562,0xffe47b54,0xffa8444b],[0,.24,.72,1]),6)
    with at():
        cut(SKIN)
        wash(-52,14,166,178,0xffffbc79)
        wash(-118,64,59,91,0x89ffcb7c)
        wash(-34,143,113,56,0x8affae67)
        wash(-99,111,34,47,0xcaffc277)
        wash(78,0,57,183,0x7c781d42)
        wash(-138,31,44,57,0xcfff704e)
        wash(44,45,74,57,0xcafb604b)
        wash(22,31,59,19,0x7dffb983)
        wash(-119,17,20,22,0xa2ffe393)
        wash(-37,144,34,14,0x7fffdf89)
        # Cuff casts a rounded shadow, clean light on the near cheek.
        show('M-166 -44 Q-71 -79 44 -43 C106 -23 89 47 81 89 Q119 38 159 61 L154 -170 -169 -167Z',
             grad(30,-89,7,49,[0x947c243e,0x19741e3d]))
        show('M-147 -119 C-83 -132 77 -85 84 -19 Q88 5 112 36 L156 8 134 -166Z',0x756f213d)
        show('M-96 153 C-42 179 31 116 84 76 Q80 65 88 48 Q109 43 129 53 L105 122 -56 191Z',0x666f2241)
        show('M-145 -96 Q-115 -76 -130 -29 Q-134 -16 -132 -1 Q-150 45 -109 93 C-96 111 -101 143 -58 169 Q-147 159 -167 21Z',
             grad(-147,1,-98,1,[SUN,0xffffd178,0x04ffb271]))
        show('M-142 -74 Q-133 -46 -134 -15 Q-145 27 -134 54 Q-117 86 -108 105 Q-89 163 -55 170 L-147 205 -163 -17Z',0xb9ffd874)
        wash(-71,18,19,53,0xa4ffdb8b)
        wash(-102,-12,46,26,0xc0c75c3f)
        wash(9,-14,70,35,0x9db14440)
        wash(3,-35,54,14,0x84ffc683)
        wash(-43,84,27,18,0x59ffe093)
        # A few freckles under the side light.
        for x,y,s in [(59,36,1.45),(47,34,1.8),(38,40,1.2),(54,42,1),(64,31,.9),(-132,33,1.2),(-126,29,1.3),(-121,34,.94)]:
            dot(x,y,s,0x929c3d32)
    cutline('M-134 -19 C-128 -3 -153 16 -135 62',4,0xff843b36)
    cutline('M-132 68 C-99 116 -106 149 -68 167',5.3,BROWN)
    cutline('M-109 107 Q-93 150 -69 162',6.2,0xfffdb353)
    cutline('M-110 104 Q-85 168 -55 169',3.7,SUN)
    cutline('M-69 167 C-35 182 81 128 100 93',6.3,KEY)

def ear():
    k='M89 29 C112 -11 148 1 141 37 C137 57 115 72 109 85 C100 101 82 97 80 82'
    whole(k,grad(96,18,125,71,[0xffce5c47,0xfff19960,0xffa04047]),4.5)
    show('M101 47 C104 22 134 8 130 30 C127 47 106 51 103 69 Q89 78 93 64Z',0xff9e3940)
    cutline('M99 49 C100 20 139 5 128 37',4.9,BROWN)
    cutline('M100 36 Q116 43 99 61',5.5,0xfff88d59)
    nib(116,55,102,74,3,0xffffbc65)

def jewel(t):
    # One bead of light tucked close to the lobe.
    dot(98,82,7.7,BROWN)
    dot(98,82,5.7,gold(93,76,102,87))
    dot(96,80,2.1,SUN)

def brow(side):
    shape='M-37 -3 Q-37 -8 -30 -10 C-6 -16 7 -22 25 -18 Q42 -14 53 -1 C42 -8 27 -12 16 -10 C-5 -7 -27 2 -34 0 Q-37 -1 -37 -3Z'
    show(shape,grad(0,-20,0,6,[0xff2c192a,0xff613036]))
    cutline('M-34 -8 C-10 -14 11 -24 33 -15',2.3,BROWN)
    cutline('M-34 0 C-9 -4 12 -15 31 -10',1.75,BROWN)
    for j in range(4):
        cutline(quad(-34+j*4,0-j*.9,-37+5*j,-4-j,-38+6*j,-10-j),1.4,0xb0612d38)

def iris(cx,cy,side):
    with at(cx,cy,1,0,1):
        dot(0,0,20.1,DEEP)
        dot(0,-.5,17.8,grad(0,-9,0,17,[0xff382b2c,0xff6c652e,0xffb5ae4b,0xffffaf41],[0,.36,.81,1]))
        dot(0,0,14,radial(0,0,14,[0xff8e4a16,0xffad551d,0x20fbaa21]))
        for j in range(42):
            a=j*tau/42
            k=16.-2*cos(5.76*j)
            nib(9*cos(a),9*sin(a),k*cos(a),k*sin(a),1.1,0xa355321a if j%3 else 0xb2ffdf6d)
        dot(0,-.6,11.5,0xff180f21)
        arc(0,-1,17.3,17.3,48,112,0xffeae686,1.5)
        # Both catchlights point towards the same strip of sky.
        dot(-7.5*side,-6,5.1,0xfffff9df)
        dot(6.3*side,6.5,2.1,0xffffeaab)
        nib(-9*side,12,-13*side,6.5,1.7,SUN)

def eye(side,blink,glance,on):
    far=side<0
    with at(-104 if far else 8,-6 if far else 0,-.726 if far else 1,5 if far else -1,.89 if far else 1):
        with at(-.5,(-40 if far else -42)-12*on,1,(9 if far else 11.5)+blink*1.5):
            brow(side)
        h=1-blink
        # The upper lid closes onto the lower arc. The lashes pivot off its tip.
        upper=bez(-39,5,-22,20-45*h,11,22-45*h,40,-6)
        lower=bez(-39,5,-14,14+6*h,17,19+3*h,40,-6)
        shape=sk.Path(upper)
        shape.cubicTo(17,22,-14,20,-39,5).close()
        show(bez(-39,4,-22,3-38*h,14,11-47*h,45,-9,9,22,-20,17,-39,4),0x5b9d303c)
        if h>.05:
            show(shape,grad(-5,-18,-5,16,[0xffba8388,0xffffe5c9,0xfffff1d9],[0,.57,1]))
            with at():
                cut(shape)
                iris((-10.9+glance)*side,-1,side)
                show(upper,0x49491d36,8)
                wash(-40,5,10,6,0x8ed0554e)
            cutline(lower,2.6,BROWN,.17,.28)
            cutline('M-34 9 Q-14 24 11 16',2.5,0xffffd186)
        cutline(bez(-37,-3,-12,0-42*h,11,3-37*h,36,-16),2.65,0xff8c413d)
        cutline(bez(-32,-6,-12,-7-33*h,9,-4-30*h,30,-18),2.5,0x8dffcc82)
        cutline(upper,4.9,KEY,.12,.3,.91)
        pm=sk.PathMeasure(upper,False)
        # Fine tips remain attached to the upper arc all the way through a blink.
        p=sk.Path()
        pm.getSegment(.63*pm.getLength(),pm.getLength(),p,True)
        cutline(p,3.6,KEY,.19,.37)
        # Separate short lashes turn from the lid and stop at the outer canthus.
        for j in range(4):
            pos,_=pm.getPosTan(pm.getLength()*(.696+.086*j))
            x,y=pos.x(),pos.y()
            q=quad(x,y,x+4.8,y-.9,x+6.1,y-6.9+blink*8.3+j*.24)
            cutline(q,2.35-.21*j,KEY,.88,.01,.22)
        if h>.26:
            cutline('M11 14 Q30 13 39 -5',1.35,BROWN)
            for j in range(2):nib(24+5*j,9-3*j,30+5*j,9-3*j,1.2,BROWN)
        dot(-35,5,1.2,0xffffdaa3)

def nose():
    wash(-65,52,33,18,0x92e56d53)
    show('M-61 -8 C-59 16 -65 31 -77 42 Q-95 55 -70 64 Q-54 75 -38 62 Q-64 64 -57 47 Q-56 20 -61 -8',
         grad(-61,10,-53,66,[0x00b45235,0xafb44040]))
    cutline('M-61 -8 Q-57 27 -81 47 Q-88 56 -70 60',4.4,0xff632334,.09,.34,.55)
    cutline('M-64 64 Q-57 68 -53 66',2.4,BERRY)
    show('M-52 62 Q-44 53 -35 59 Q-41 59 -45 63 Q-50 65 -52 62',BERRY)
    cutline('M-36 50 Q-26 55 -35 63',2.5,0xffaa453d)
    wash(-73,44,12,9,0xaaffda8e)
    nib(-79,45,-68,42,3,SUN)
    nib(-62,72,-59,79,2.6,0xb8a74a45)

def half_smile(s):
    with at(-55,115,1,-2.1-s*1.4):
        wash(2,14,36,14,0x92943e41)
        cutline('M-15 21 Q-3 25 13 21',3,0x96652a38)
        # Cupid's bow, lit lower lip and a single pale cut in the seal.
        upper=bez(-40,-6,-26,-5,-19,-14,-8,-12,-5,-11,-3,-9,0,-10,15,-18,19,-5,44,-10-s*4,
                   20,2,6,6,-1,4,-11,6,-27,0,-40,-6)
        lower=bez(-40,-6,-28,-2,-12,3,0,2,17,0,31,-5,44,-10-s*4,
                    30,-2,21,15,3,16,-18,20,-23,5,-40,-6)
        show(lower,grad(0,0,1,17,[0xffac5360,0xffe88780,0xffb95c63]))
        show(upper,grad(-29,-10,26,2,[0xff984b55,0xffa04d58,0xff7f3b50]))
        cutline('M-34 -7 Q-24 -8 -15 -12 Q-10 -14 -5 -11',2.6,0xffffb478)
        cutline(bez(-41,-6,-24,-6,-16,1,-6,-1,0,-3,1,1,7,-1,22,-2,30,-5,45,-11-s*4),4.3,0xff542437,.4,.3)
        show(bez(-23,-3,-6,1,1,2,28,-5,8,5,-9,4,-23,-3),0xffffddaa)
        cutline('M-32 0 Q-2 37 35 -5',2.7,0xff883e4b)
        cutline('M-17 8 Q-8 13 2 10',3.7,0xffffac83)
        nib(5,10,11,8,2,0xffffbd97)
        cutline(quad(27,-4,43,-9-s*3,48,-16-s*4),4.2,BROWN)
        nib(49,-13-s*4,52,-6-s*4,2.2,0xffae5151)
        nib(-43,-8,-36,-5,3.2,BROWN)

def shades(on,f):
    # Rotation of the frames away from the brow shortens the vertical radius.
    # The temple still seats behind the ear pivot at (110,12).
    g=sat(on)
    u=1-g
    centers=[(-114-4*u,7+49*u,51.5,56-18*u),(12+9*u,11+51*u,63,62-25*u)]
    x,y,rx,ry=centers[1]
    arm=bez(x+rx-2,y-ry*.27,x+rx+3,y-ry*.32,109,9,125,11)
    with at(4,7):pen(arm,10,0x5b712036)
    pen(arm,10.7,KEY);pen(arm,3.8,gold(x+rx,y-7,130,11))
    bridge=bez(-75,centers[0][1]-7,-65,centers[0][1]-22,-50,y-23,-36,y-7)
    with at(1,5):pen(bridge,8,0x739f3c39)
    pen(bridge,10.5,KEY);pen(bridge,5,gold(-76,0,-41,0))
    cutline(bridge,1.5,SUN)
    with at():
        cut(SKIN)
        for i,(x,y,rx,ry) in enumerate(centers):
            oval(x+5,y+7,rx+3,ry+3,0x6b742033,blur=2.3)
    for i,(x,y,rx,ry) in enumerate(centers):
        with at(x,y,rx/60,3,ry/60):
            dot(0,0,65.4,DEEP)
            dot(0,0,61.8,gold(-29,-55,31,54),2.2)
            dot(0,0,57.9,grad(-8,-52,5,53,[0xff282345,0xff554165,0xff9b596b,0xff3c2444,0xff1d172d],[0,.36,.58,.66,1]))
            with at():
                cut(sk.Path().addCircle(0,0,57.9))
                # Horizon reflected, with the two small incisions of the original glass.
                show('M-65 21 Q-6 1 72 5 L74 65 -68 69Z',grad(14,4,6,61,[0xff3e233e,DEEP]))
                show('M-63 22 Q-28 4 7 9 Q35 10 61 6 Q13 9 -9 13 Q-43 17 -63 22',0xfffba45d)
                wash(-37,10,53,26,0x78fd904f)
                with at(-3+3*sin(.09*(f-1680)+i),0):
                    show('M-59 7 Q-48 -31 -15 -47 L-2 -49 Q-28 -29 -49 6Z',0x93ffeacc)
                    cutline('M-42 6 Q-19 -24 4 -38',3.1,0xd0fff0c7)
                arc(0,0,53.7,53.7,205,270,0xaaffda90,1.9)
                cutline('M26 43 Q41 31 49 14',2.6,0x9b998aaf)
            if i:
                rect(53,-22,13,13,DEEP,0,3);dot(59,-16,3.4,GOLD)
            else:
                rect(-66,-23,12,13,DEEP,0,3);dot(-61,-17,2.7,GOLD)
        arc(x,y,rx+2.6,ry+2.2,182,231,0xffffcd76,2.7)
        if i:star(x-rx*.76,y-ry*.715,6.9,SUN,4,.2,.18)

def portrait(f,t,on=0):
    blink=sin(pi*seg(f,1704,1710))**2
    glance=1.8*sin((f-1680)*.052)-2.8*ease(f,1697,1703)+2.5*ease(f,1726,1733)
    complexion()
    ear()
    eye(-1,blink,glance,on)
    eye(1,blink,glance,on)
    nose()
    with at(-2,6,.945,0,.965):half_smile(.38+.29*sin(t*.28+.2))
    jewel(t)
    shades(on,f)

def glints(f,on):
    """Two brief reflections, attached to the upper bevels of the frames."""
    u=1-sat(on)
    a=.7+.28*cos((f-1681)*.18)
    x=-114-4*u
    y=7+49*u
    h=56-18*u
    x0=x-44;y0=y-.59*h
    wash(x0,y0,38,31,alpha(0xffffc64c,.36*a))
    star(x0,y0,10*a,0xfffff3b8,4,.19,.12)
    nib(x0-28,y0+1,x0+19,y0-2,2.5*a,0xeefff7b9)
    nib(x0+2,y0-11,x0-1,y0+11,2.3*a,0xeefff7c3)
    wash(x-31,y+.05*h,19,11,0x5affa536)
    nib(x-53,y+.04*h,x+21,y+.19*h,1.9,0xccfff486)
