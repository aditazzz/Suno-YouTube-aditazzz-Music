"""Wardrobe at the portrait scale. Shoulder and hip counter-rotate about her
spine. The pose at frame 1680 is just after the far hand's forward extreme."""
from hero_ink import *

SHADOW=0xff875474
GATHER=0xff69445e
CREAM=0xffffe6ae
LINEN=0xfff9c58f
HEM=0xffab6056

def neck():
    q='M-23 112 Q-2 208 -50 254 C-25 286 74 277 143 244 C93 213 102 155 108 70Z'
    whole(q,grad(-27,202,118,202,[0xffffcb78,0xffea864f,0xffc65649,0xff722443]),6)
    with at():
        cut(q)
        show('M-35 171 Q17 211 96 136 L93 77 -44 99Z',0xff9c3841)
        show('M-39 142 Q16 195 119 109 L123 35 -59 69Z',0xff62223a)
        for i in range(9):
            cutline(quad(70+i*4,110,63+i*4,211,87+5*i,224+i*3),2.5,0xff8e3342)
        cutline('M-25 140 Q-9 204 -45 252',13,0xffffd875)
        cutline('M-25 150 Q-13 200 -38 249',5,SUN)
        cutline('M73 153 Q50 208 21 241',9,0x69ffb272)

def silk(t,tail=0):
    # The silk passes between two locks at the shoulder. Its free edge lags
    # further behind than the double layer at the knot. One tangent at the dip.
    d=tail*61
    a=19*sin(.91*t-2.1+tail)
    b=27*sin(.83*t-3.7+tail)
    c=32*sin(.69*t-5.5+tail*.5)
    # As the front tail lifts, it curls toward the camera and foreshortens.
    fold=58*(1-tail)*ease(c,22,-23)
    def edge(v):
        length=685-d-18*v+13*sin(.64*t-2)-fold
        pt=complex(410,454+a+v*102+tail*67)
        tangent=complex(113,22+b-40*v+9*tail)
        return [complex(81,242+v*33),
                complex(205,239+v*84),pt-tangent,pt,
                pt+tangent,complex(526-d*.5,343+b+v*76+tail*96),complex(length,446+c+v*86+tail*94)]
    top=edge(0);bottom=edge(1)
    axis=top[-1]-top[-2]
    end=(top[-1]+bottom[-1])*.5-axis*41/abs(axis)
    p=curve(*top)
    p.quadTo(*xy((top[-1]+end)*.5-1-3j),*xy(end)).quadTo(*xy((bottom[-1]+end)*.5+2-2j),*xy(bottom[-1]))
    for i in (6,3):p.cubicTo(*xy(bottom[i-1]),*xy(bottom[i-2]),*xy(bottom[i-3]))
    p.close()
    whole(p,grad(252,330,664,462,[GATHER,0xffc67f7b,0xfff5b577,CREAM,0xffe6a074,MILK,0xffffc574],[0,.28,.42,.52,.66,.87,1]),5.4)
    with at():
        cut(p)
        if tail:show(p,0x54734060)
        for v in [.04,.1,.14,.84,.89,.96]:
            pen(curve(*edge(v)),2.8 if v in (.1,.89) else 1.6,HEM if v in (.1,.89) else 0xdbf5af58)
        for j in range(3):
            q=curve(*edge(.29+j*.14))
            cutline(q,3.4,0x91ab6563 if j<1 else SUN)
        cutline(curve(*top),14,SUN)
        cutline(curve(*bottom),19,0x94ae5170)
        for j in range(11):
            x=429+j*6-d*.13;y=371+c+d+3*j
            cutline(quad(x,y,x+12,y+45,x+6,y+152-3*j),2.7,0x65915362)
    cutline(curve(*edge(.05)),4.2,SUN)

def linen(t):
    # A continuous line from nape to hem. The near seam disappears under the sleeve.
    waist=10*sin(t-.2)
    # Loose linen falling vertically from the yoke, gathered into the waistband.
    torso=('M-23 234 Q-114 248 -132 304 C-143 348 -165 455 -155 511 '
           'Q-153 538 -135 563 Q-144 579 -132 586 Q-123 593 -106 605 '
           'C-25 635 105 631 164 600 Q180 590 174 567 '
           'C179 507 195 383 192 320 Q183 251 99 226Z')
    whole(torso,grad(-146,407,186,421,[0xffffd891,0xffffecb6,0xffffeab9,0xfff6d39d,0xffcb8980],[0,.08,.48,.79,1]),7)
    with at():
        cut(torso)
        # Two long folds from the scarf and one from the far shoulder.
        pleats=[
            'M-94 274 C-97 338 -155 456 -126 565',
            'M-29 310 C-87 406 -21 479 -105 572',
            'M44 304 C42 395 115 525 41 584']
        for j,q in enumerate(pleats):
            with at(6,0):cutline(q,[19,41,31][j],0x91ffefc5)
            cutline(q,[12,21,25][j],0x55d69968)
            with at(-5,0):cutline(q,3.4,0x82cb8157)
        cutline('M-47 308 Q-63 350 -61 419',3.3,0xffc5815c)
        cutline('M56 304 Q67 327 74 380',3.7,0xffcd895d)
        cutline('M-142 342 Q-156 429 -152 522',13,SUN)
        # The engraved side seam is in shadow under the sleeve.
        show('M104 267 C85 399 163 470 90 620 L206 621 227 248Z',
             grad(83,422,181,432,[0x35b2675f,0xeb885470]))
        for j in range(13):
            x=95+j*7
            y=326+j*6
            q=bez(x,y,x+11,418,x+32,496,x-2-2*j,615)
            cutline(q,4.1 if j%3==1 else 2.7,0xd1482c4c)
        for j in range(7):
            cutline(quad(158+6*j,472,150+8*j,550,108+7*j,607),2.7,0xb76b405a)
        # Very short turns where the weight of the linen rests on the belt.
        show('M-145 574 Q-114 588 -88 579 C-63 600 50 602 117 573 Q138 590 173 564 L177 634 -146 628Z',0x78c77b62)
        cutline('M-138 575 Q-119 585 -97 577',4.2,0xff875064)
        cutline('M-130 581 Q-117 581 -110 563',3.5,0xffb76b56)
        cutline('M22 612 Q61 596 79 569',4,0xffc77958)
        for j in range(4):
            nib(-134+6*j,581,-149+5*j,549+j*3,2.3,0xffb76a55)
    # High waist with a small curved brass buckle. The belt is seen from below.
    with at(waist,0,1,-1.4*sin(t+.7)):
        q='M-118 591 Q7 613 160 581 Q171 589 176 622 Q209 663 232 783 L-181 800 Q-183 727 -135 633 Q-130 598 -118 591Z'
        whole(q,grad(-144,614,206,694,[0xff864553,0xff302441,0xff243052,DEEP,0xff4a2843]),7)
        with at():
            cut(q)
            show('M-147 581 Q-54 620 174 573 L188 609 Q34 651 -148 624Z',0xff211830)
            pen('M-132 595 Q-12 622 169 583',4,GOLD)
            pen('M-142 627 Q1 653 177 618',4,0xffd99269)
            cutline('M-124 599 Q-23 621 104 596',2.7,SUN)
            for j in range(15):
                x=-119+20*j
                z=x/141
                y=639-13*z*z-4*z
                cutline(quad(x,y,x+z*11,y+42,x+z*48,y+156),4+j%3,0xff73516d if j>8 else 0xffac6d64)
                cutline(quad(x+6,y,x+z*14+6,y+42,x+z*83,y+140),10,KEY)
            for j in range(6):nib(-134+6*j,618,-177+10*j,779,3,0xffeda368)
            for j in range(12):nib(122+j*7,625,148+j*9,754,2.4,0xff996076)
        with at(-39,623,1,.7):
            rect(-32,-19,65,37,gold(-32,-19,32,24),0,8)
            rect(-32,-19,65,37,KEY,2,8)
            rect(-24,-12,48,23,DEEP,0,5)
            dot(0,-1,5,GOLD)
            pen('M-27 -13 Q-24 -18 -4 -16',2.4,SUN)

def cowl(t):
    # The scarf circles the neck, wider at the back in the wind.
    q='M-45 212 C2 240 81 222 116 206 Q143 203 142 227 C179 241 155 264 131 278 C85 296 8 324 -11 320 Q-56 317 -90 267 C-102 249 -84 241 -80 240 Q-76 207 -45 212Z'
    whole(q,grad(-81,231,140,270,[LIT,MILK,CREAM,0xffeda475,SHADOW]),6.5)
    with at():
        cut(q)
        show('M-74 229 Q-13 273 107 220 Q56 251 -38 255 C-74 250 -57 305 101 258 Q61 287 -23 285 L54 307 -17 325 -101 274Z',0xffeba46e)
        show('M-88 256 Q-23 319 122 245 Q101 278 34 290 Q-33 319 -88 256Z',0x8d9c4d50)
        show('M47 298 Q134 249 115 201 L174 226 159 286Z',0x6e834568)
        cutline('M-81 223 Q-46 284 127 213',5,GATHER)
        cutline('M-71 223 Q-4 269 101 217',5,SUN)
        cutline('M-81 238 C-88 277 7 302 134 239',5.7,0xff68364c)
        cutline('M-64 271 Q6 315 127 252',4,0xffa3584c)
        cutline('M-47 300 Q-2 319 98 270',4.2,SUN)
        cutline('M-74 247 Q-50 275 80 253',5,MILK)
        for i in range(10):
            cutline(quad(101+i*5,232,104+i*6,267,39+i*10,284),2,0xa36e3754)
        cutline('M-82 208 Q-106 256 -33 316',16,LIT)
    cutline('M-45 213 Q-78 205 -80 240 Q-106 254 -74 284',7.2,SUN)

def fingers(W,angle,far):
    # A narrow side view. The fingertips rest against one another, with the
    # little finger curled in first. The thumb lies across the other side.
    with at(*xy(W),.91,angle,.88 if far else -.88):
        q=('M19 -16 C-10 -13 -28 -28 -51 -25 C-63 -22 -74 -27 -89 -23 Q-99 -20 -94 -13 Q-117 -10 -126 4 '
           'C-130 11 -133 16 -136 24 Q-139 36 -130 33 C-137 43 -129 48 -123 44 '
           'Q-121 52 -112 46 Q-102 49 -93 41 Q-79 33 -61 32 Q-48 31 -38 23 '
           'Q-22 12 20 15Z')
        whole(q,grad(-70,-24,-54,45,[0xffffc171,0xffed965b,0xffc96552,0xff83394b]),4.45)
        cutline('M-131 33 C-116 11 -105 8 -83 1',3.3,BROWN,.57,.02)
        cutline('M-125 45 C-111 28 -104 23 -76 13',3.1,BROWN,.68,.02)
        cutline('M-113 46 Q-104 33 -74 24',2.7,BROWN,.69,.02)
        cutline('M-38 -19 Q-57 -4 -80 -9 Q-90 -9 -94 -14',3.5,0xff803640)
        cutline('M-37 -22 Q-48 -26 -65 -22 Q-76 -21 -89 -20',3.3,LIT)
        cutline('M-81 -16 Q-122 -7 -134 24',4.6,LIT)
        cutline('M-128 34 C-115 19 -106 14 -93 10',2.4,0xffffba73)
        nib(-62,-4,-40,-8,2.65,0xffffba74)
        nib(-17,6,-35,7,2.1,0xffca5444)

def sleeve(t,far):
    # Shared tangents and normals on both edges of the bend, as in cast.close_sleeve.
    drive=cos(t-.15)
    if far:
        S=complex(-81-8*drive,311-10*drive)
        upper=-5-27*drive
        fore=-32-39*cos(t-.29)
        L=257;D=176
    else:
        S=complex(150+22*drive,314+4*drive)
        upper=7+26*drive
        fore=-31+17*cos(t-.33)
        L=274;D=221
    a=complex(sin(radians(upper)),cos(radians(upper)))
    b=complex(sin(radians(fore)),cos(radians(fore)))
    E=S+L*a;W=E+D*b
    normal=-(a+b)*1j/abs(a+b)
    along=(a+b)/abs(a+b)
    def up(s,h):return S+a*complex(s,-h)
    def low(s,h):return E+b*complex(s,-h)
    def bent(x,y):return E+along*x+normal*y
    def wrist(x,y):return W+b*complex(x,-y)
    inside=41+32*(1-(a.real*b.real+a.imag*b.imag))
    # The outer seam swells as the fabric stacks above the bend.
    p=curve(up(0,55),up(61,70),up(L-112,40),up(L-58,43),
            up(L-34,44),bent(-23,46),bent(0,45),
            bent(23,44),low(29,43),low(61,38),
            low(89,34),wrist(-62,18),wrist(-24,20),
            wrist(-11,21),wrist(-16,-20),wrist(-26,-19),
            wrist(-69,-18),low(88,-32),low(68,-33),
            low(51,-34),bent(24,-inside+1),bent(0,-inside),
            bent(-24,-inside-1),up(L-64,-45),up(L-94,-49),
            up(L-123,-52),up(77,-56),up(27,-56),
            up(-76,-62),up(-94,31),up(0,55)).close()
    cuff=curve(wrist(-32,-24),wrist(-35,-9),wrist(-37,11),wrist(-32,24),
               wrist(-21,24),wrist(-12,21),wrist(2,21),
               wrist(7,14),wrist(9,-14),wrist(6,-20),
               wrist(-4,-20),wrist(-19,-23),wrist(-32,-24)).close()
    fingers(W,-90-fore-(8 if far else 3)+1.8*sin(t-.53),far)
    def band(start,end):
        return curve(up(-67,38*start),up(35,62*start),up(L-67,44*start),bent(0,43*start),
                     low(59,40*end),wrist(-71,16*end),wrist(-16,18*end))
    whole(p,grad(*xy(up(31,-59)),*xy(up(63,77)),[0xffffe9ad,0xffffc580,0xffc77462,0xff985e75] if far else
                [0xffedbb8f,0xffffedba,0xffffdfa4,0xfff0b182,0xffa66977],[0,.28,.64,1] if far else [0,.21,.48,.76,1]),6.5)
    with at():
        cut(p)
        p1=band(.57,-.05)
        p1.lineTo(*xy(wrist(-17,40))).lineTo(*xy(low(99,78))).lineTo(*xy(bent(0,81))).lineTo(*xy(up(103,101))).lineTo(*xy(up(-82,81))).close()
        show(p1,0x57a35868 if far else 0x52a75369)
        cutline(band(-.84,-.72),18,0x87ffd282)
        cutline(band(-.92,-.97),8,SUN)
        cutline(band(.91,.94),10,0x75ab525b)
        if not far:
            cutline(curve(up(-70,-6),up(-57,-86),up(62,-58),up(158,-51)),6,0xfffce3ab)
        # No joint line. Two small fold cuts turn with the crook.
        for j in range(2):
            a0=bent(12+j*21,-inside+6)
            a1=bent(11+j*17,-inside*.61)
            a2=bent(-1+j*20,-13-j*8)
            a3=bent(-20+j*24,-4-j*9)
            q=curve(a0,a1,a2,a3)
            with at(3,5):cutline(q,6,0x97fff4c2)
            cutline(q,5.8-1.1*j,GATHER,.8,.01)
    pen(p,3.2,KEY)
    whole(cuff,grad(*xy(wrist(0,-23)),*xy(wrist(0,25)),[LIT,CREAM,LINEN,SHADOW]),5.5)
    cutline(curve(wrist(-25,-23),wrist(-29,-14),wrist(-30,6),wrist(-26,23)),3.3,GATHER)
    dot(*xy(wrist(-12,8)),6.1,KEY)
    dot(*xy(wrist(-13,7)),3.9,GOLD)
