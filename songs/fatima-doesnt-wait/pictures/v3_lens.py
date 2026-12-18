"""The portrait at the second look. Eye line in local coordinates, small turn to lens."""
from hero_ink import *
from v3_santiago import CHESTNUT,RUSSET,BRONZE,TAN,SKIN,HONEY,TWILIGHT,HAIR
SHADOW=0xff4e2431
INK=0xff1f1426
SUNLIT=0xffffda80
CLOVE=0xff7e3b3c
DARK=0xff351a2d

@platecache
def backdrop():
    rect(-80,-40,1000,900,grad(0,5,-153,674,[0xff462540,0xff9e4e48,0xfff5a14e,0xffffc564,0xff884345],[0,.38,.71,.85,1]))
    wash(651,461,650,580,0xb5ffbf5d)
    for i in range(126):
        a=i*tau/126
        rr=184+40*cos(i*8.62)
        nib(647+128*cos(a),521+128*sin(a),647+rr*cos(a),521+rr*sin(a),.73+i%3*.41,0x73ffdb7c)
    for i in range(126):
        x=i*331%979-175;y=i*71%467
        nib(x,y,x+113+i%5*33,y-13,1.9 if i%6 else 3.3,0x44ffe794)
    wash(647,521,287,284,0xe4ffd259)
    dot(647,521,119,grad(650,398,683,601,[0xfffff5c1,0xffffdf68]))
    dot(647,521,126,0xb1ffffa9,2)
    for i in range(6):
        y=550+i*28
        show(bez(-51,y,141,y-120,292,y+76,892,y-5).lineTo(903,902).lineTo(-55,911).close(),alpha(RUSSET,.12+i*.08))
    wash(651,489,199,216,0x87fff3a4)
    for i in range(15):nib(548,555+9*i,881,547+9*i,1.5,0x80fff3af)

def crystal(x,y,side):
    with at(x,y):
        dot(0,0,16,0xff281826)
        dot(0,-.25,14.2,grad(0,-14,1,15,[0xff190e1c,0xff452521,0xffb06930,0xffecb04b],[0,.43,.79,1]))
        for l in range(38):
            a=tau*l/38
            u=9+.9*cos(l*3)
            v=13.6-.9*sin(l*4)
            nib(u*cos(a),u*sin(a),v*cos(a),v*sin(a),1.1,0xa1723819 if l%3 else 0xafeba54c)
        dot(0,-.28,8.7,0xff130e1a)
        arc(0,0,13.4,13.4,53,112,0xfffbd269,1.6)
        dot(5.6*side,-5.2,3.55,0xfffff9df)
        dot(9.2*side,-2.4,1.35,0xffffdc75)
        dot(-4.2*side,4.6,1.75,0xfffadda6)
        nib(-12*side,3,-11*side,8,1.3,0xffffbb62)

def eye(side,smile,gaze,blink):
    near=side>0
    # Draw inner corner to outer. Both pupils rise to meet the camera together.
    with at(47 if near else -76,-.5 if near else 0,1 if near else -.92,-side*1.6,1):
        wash(0,-8,67,44,0x83a14436)
        wash(-13,-18,51,31,0x6d532134)
        wash(11,17,53,17,0x8bfeb269)
        with at(-2,-24+1.9*smile,1,2-3*gaze-2*smile):
            b='M-44 1 Q-47 -3 -43 -11 C-20 -13 -4 -23 19 -21 Q45 -22 60 -2 Q45 -12 26 -10 C1 -10 -20 5 -44 1Z'
            show(b,grad(-1,-18,0,4,[INK,0xff452131]))
            cutline('M-44 1 C-16 4 16 -24 52 -7',3.4,HAIR)
            cutline('M-39 -11 Q-3 -24 20 -23 Q42 -23 56 -6',2.4,HAIR)
            for i in range(18):
                u=-42+4.8*i
                v=-6.9-8.6*sin((u+29)*.033)
                cutline(quad(u,v+6,u+(i*.55-4),v-4,u+11,v-8+max(0,i-11)*1.65),1.9,0xb385483a if i%3 else HAIR)
        h=(1-blink)*(1-.17*smile)
        u=3.5*smile
        top=bez(-38,4,-19,13-32*h,7,11-30*h,38,-4-u*.54)
        low=bez(-38,4,-14,16-u,17,17-u,38,-4-u*.54)
        shape=sk.Path(top).cubicTo(17,17-u,-14,16-u,-38,4).close()
        show(bez(-41,4,-12,-27,12,-23,45,-9,24,11,6,19,-41,4),0x46642a31)
        if h>.04:
            show(shape,grad(0,-11,1,15,[0xff905044,0xffffdbac,0xffffefd3],[0,.46,1]))
            with at():
                cut(shape)
                crystal(side*(-10+11.3*gaze)-.21,1.9-3.1*gaze,side)
                pen(top,6,0x6e441a2d)
                wash(-37,5,10,8,0xbacf4936)
            cutline(low,2.4,SHADOW)
            cutline(quad(-29,10,-11,19,8,12-u),2.2,0xffeba161)
        cutline(bez(-39,-5,-19,6-32*h,13,3-30*h,38,-13-u),2.53,0xff783334)
        cutline(bez(-32,-8,-13,-2-28*h,10,-4-24*h,36,-16),2.25,0x9bffb463)
        cutline(top,5.28,INK,.13,.3,.89)
        cutline(quad(16,-11*h,35,-5-u,44,-8-u),3.5,INK,.84,.06)
        cutline(quad(17,12-u,31,9-u,39,-4-u),1.87,DARK)
        cutline(quad(-24,17,7,28-5*smile,36,5-u),2.84,0x88863735)
        cutline(quad(24,14-u,42,5-u,48,2-u),1.87,0xa6773539)
        dot(-31,6,1.7,SUNLIT)
        for j in range(3):
            nib(32+4*j,-5-u*.54,38+4*j,-8-u*.54-j,1.54,HAIR)

def bridge():
    # Sun falls along a narrow, straight plane. Keep the end light on its underside.
    wash(-18,33,38,80,0x72ffb25b)
    show('M-26 -23 L-42 62 Q-56 64 -50 75 Q-40 82 -28 82 L-1 73 Q-17 59 -15 26 L-14 -27Z',
         grad(-40,25,-18,31,[0x9e6c3034,0x65b35038,0x03b95642]))
    show('M-21 -26 L-38 58 L-24 71 L-4 65 Q-16 50 -12 9 L-12 -22Z',
         grad(-35,60,-13,63,[0xffdf7d45,0xfff99f57,0x33ef8550]))
    cutline('M-28 -15 L-43 59 Q-46 64 -41 67 L-35 71',3.5,0xa8662a2e,.04,.41)
    cutline('M-18 -18 Q-20 10 -32 54',5.5,0xfffac06e)
    cutline('M-16 -12 L-25 53',2.4,0xffffce76)
    wash(-31,60,17,10,0xb4ffbc70)
    nib(-38,59,-29,56,3.51,0xffffcb7a)
    show('M-45 68 Q-36 72 -27 74 Q-18 74 -13 68 Q-6 65 1 69 Q3 73 -4 74 Q-12 72 -17 79 Q-22 83 -28 80 Q-39 78 -45 68',0xa079342f)
    show('M-15 73 C-13 69 -3 65 1 70 Q0 74 -5 73 Q-11 70 -15 73Z',0xff5c2431)
    cutline('M-5 54 Q13 58 3 72',3.33,0xff933e32)
    cutline('M-46 69 Q-35 77 -26 77',2.8,0xff672431)
    nib(-26,83,-28,91,2.63,0xb7823934)
    nib(-10,82,-8,90,2.34,0xaff9aa65)

def smile(k):
    with at(-18,109,1,-1.23-1.75*k):
        left=-48-5*k;right=53+6*k
        l=-2-6*k;r=-3-10*k
        wash(-1,18,59,26,0x868e3e34)
        # The top lip has a low double peak. One corner lifts first.
        a=bez(left,l,-26,-3,-18,-13,-9,-11,-4,-9,-2,-8,2,-9,16,-14,28,-3,right,r,
              35,-1,14,4,1,2,-20,4,-32,-1,left,l)
        b=bez(left,l,-26,1,-9,-1,1,-1,14,-2,26,0,right,r,29,11,17,16,0,17,-21,17,-31,11,left,l)
        show(b,grad(0,0,1,17,[0xffa65043,0xffcc6952,0xffbc5849]))
        show(a,grad(-34,-8,39,0,[0xff7f3539,0xff974038,0xffa55241]))
        cutline('M-32 -6 Q-18 -13 -10 -11',2.44,0xe8e99359)
        cutline('M-4 -9 Q13 -15 27 -7',2.45,0xffe67c49)
        p=bez(left-1,l,-27,-1,-14,-2,-6,-1,3,0,4,-1,12,-1,24,-1,39,-4,right+1,r)
        cutline(p,3.65,0xff521f30,.4,.49)
        if k>.18:
            u=ease(k,.18,1)
            with at(op=u):
                show(bez(-36,-3,1,2,22,-1,44,-8,26,5+5*u,-8,8+u,-36,-3),0xff5e2230)
                show(bez(-34,-3,-8,2,23,-1,43,-8,20,1+9*u,-12,7,-34,-3),grad(-29,1,41,1,[0xffdc9e7d,0xfffff7cd,0xffffd792]))
                wash(6,1,29,6,0x52fff8ce)
                cutline('M-28 -1 Q5 3 34 -5',1.9,0xffffebe1)
        cutline(bez(left+11,l+6,-10,22,16,19,right-10,r+9),2.8,0x8667252e)
        cutline('M-15 9 Q-3 13 9 9',3.48,0xffff9666)
        nib(12,9,18,8,2.32,HONEY)
        cutline(quad(right-8,r+4,right+3,r+1,right+4,r-4),3.09,SHADOW,.44,.09)
        cutline(quad(right+5,r-4,right+6,r+2,right+2,r+6),2.6,0xb57e2f32)
        cutline(quad(left-3,l-4,left-1,l+1,left+6,l+2),2.4,0xf96e3030)
        wash(2,29,36,10,0x96693034)
        cutline('M-22 26 Q-2 33 28 24',2.7,0xad632933)

def ear():
    with at(137,13,1,9):
        k='M-18 -24 C3 -74 53 -53 40 -15 C32 17 25 47 0 61 Q-23 68 -28 37Z'
        whole(k,grad(-17,8,46,23,[SHADOW,0xffb95435,0xffffb658,0xffffdd75]),3.8,SHADOW)
        show('M-5 -17 C21 -55 42 -44 26 -11 Q20 19 -5 34 Q-23 28 -7 5Z',0xb6903636)
        cutline('M-2 -13 C11 -46 45 -46 27 -6',4.14,SHADOW)
        cutline('M-4 30 C21 12 9 -4 4 -13',5.6,0xffffa657)
        cutline('M24 -47 Q57 -35 24 32',8,LIT)
        nib(7,47,14,43,4.64,LIT)

FACE=('M-123 -109 C-143 -83 -131 -61 -137 -38 Q-141 -18 -137 -3 C-136 7 -144 24 -136 47 '
      'L-126 84 L-116 128 Q-113 142 -93 157 L-55 189 Q-45 197 -30 198 '
      'Q-6 201 12 194 L87 146 Q113 129 120 108 L135 56 '
      'C147 12 148 -44 131 -111 C124 -190 -86 -216 -123 -109Z')
@platecache
def planes():
    whole(FACE,grad(-144,4,142,34,[0xff7f3640,0xffb95a42,0xffd57549,0xffeb9151,0xffb8543e,0xff7c3233],[0,.13,.39,.71,.86,1]),5,DARK)
    with at():
        cut(FACE)
        wash(-36,63,125,159,0x7bff9260)
        wash(-112,56,52,61,0x85ea6d45)
        wash(45,-67,116,127,0x92ffb462)
        wash(61,11,118,96,0x87ff975a)
        wash(51,72,95,46,0x50ff7655)
        wash(-18,159,79,33,0x85e88355)
        # Hair and upper orbits carry the cool reflected colour of the sky.
        show('M-146 37 C-114 -61 -64 -64 -33 -51 Q33 -85 78 -48 Q103 -35 131 -12 L159 -110 105 -243 -161 -192Z',
             grad(2,-152,23,-19,[0xf535172c,0x98a13e35,0x41752b37]))
        show('M-147 -151 Q-46 -39 -121 9 Q-129 27 -119 50 L-101 77 Q-123 102 -101 150 L-149 135Z',
             grad(-145,13,-85,38,[0xac632032,0x44622730]))
        wash(-78,-9,70,42,0x9f812831)
        wash(50,-10,72,34,0x9a973736)
        wash(-38,31,29,89,0x848b3732)
        wash(-110,23,30,14,0x86ff9756)
        # Malar light ends on the ridge. A deep plane recedes to the angle of the jaw.
        show('M117 -60 Q117 -6 79 13 Q134 21 122 56 L105 92 L119 126 174 26 159 -86Z',0x73712230)
        show('M133 26 Q84 54 45 78 Q67 109 33 138 L1 163 Q90 143 116 118 L160 50Z',
             grad(65,46,95,101,[0xd58c3731,0x8f9e4232,0x2bff8352]))
        wash(72,41,68,20,0x99ffae64)
        wash(91,26,37,14,0x8cffc473)
        with at(86,43,1,-23):wash(0,0,46,9,0x80ffc269)
        wash(80,90,43,27,0x476f2d31)
        wash(19,74,24,25,0x74ffbe71)
        wash(-5,164,48,19,0x78ff9b68)
        wash(-119,108,42,75,0x47702b30)
        wash(-65,140,48,69,0x28652030)
        # Stubble darkens gradually toward the jaw. Flecks are lit at the right.
        edges=[(-132,106,47,75),(-82,154,51,54),(-37,183,63,42),(6,188,72,42),
               (75,152,74,57),(113,89,46,77),(136,58,34,76)]
        for x,y,rx,ry in edges:
            wash(x,y,rx*1.31,ry*1.49,0x473c1927)
        show(FACE,grad(-10,112,6,198,[0x00241624,0x22391722,0x51341727]))
        wash(-16,92,61,15,0x2c502527)
        wash(-8,109,96,72,0x49ffac64)
        wash(-9,132,63,38,0x37ffcd82)
        r=rng(90831)
        for i in range(1342):
            x=r.uniform(-140,143);y=r.uniform(27,205)
            d=(y-166+.0056*(x+14)**2)
            v=ease(d,-38,23)
            if 84<y<99 and abs(x+18)<50 and abs(x+18)>7:v=.6
            if abs(x+18)<54 and 98<=y<=130:continue
            if r.random()>v*.94:continue
            dx=-(x+14)*.022+r.uniform(-1.4,.48)
            dy=r.uniform(1.6,5.9)
            nib(x,y,x+dx,y+dy,r.uniform(.5,1.58),alpha(0xff341724 if i%5 else 0xffefa461,r.uniform(.24,.55)*v))
        # Caught edge, then a much narrower line of reflected gold.
        show('M110 -88 Q129 -62 126 -13 C131 36 111 94 100 114 Q78 145 6 192 Q145 166 181 -35Z',
             grad(100,53,137,65,[0x00ffce61,0x69ffc056,0xd2ffe884]))
        cutline('M132 -32 C147 25 122 89 113 103',4.7,0xa2ffb55e)
        cutline('M116 95 Q112 118 89 131',2.3,0x7cd66140)
        for j in range(13):
            x=95+j*1.3;y=127-4.1*j
            nib(x,y,x+9,y-9,1.86,0xa5ffbd58)
        for x,y in [(74,59),(91,42),(78,37),(-108,38),(-93,47),(110,12)]:
            dot(x,y,1.1,0xb588342e)
    cutline('M-126 86 L-116 125 Q-111 143 -91 158 L-56 188',4.8,0xff572332)
    cutline('M-33 198 Q-5 201 12 194 L88 145 Q114 129 120 108',3.7,0xff6b3036)

def features(u,k,g,blink):
    with at(-17*(1-u),1.1*(1-u)):
        eye(-1,k,g,blink);eye(1,k,g,blink)
        bridge()
        with at(1,-1.8*k):
            smile(k)
            wash(53,89-8*k,11,17,alpha(CLOVE,.46*k))
            cutline(quad(20,69,37,72,50,91-7*k),2.3,alpha(CLOVE,.18+.19*k))
            cutline(quad(-68,74,-80,86,-82,100-4*k),2.2,alpha(SHADOW,.22+.09*k))

def waves(w):
    # Long hair behind his jaw. Each curl has a fixed root and a delayed tip.
    q=('M-131 -85 Q-181 -76 -157 -8 C-197 8 -166 76 -189 94 Q-144 125 -63 89 L43 211 '
       'Q147 207 189 162 Q172 140 228 146 Q188 123 225 83 Q258 48 203 16 '
       'Q250 -71 175 -124 Q106 -242 -131 -85Z')
    whole(q,grad(-174,-131,60,163,[0xff32152b,INK,0xff211126,0xff54212a]),3.3,INK)
    for side in (1,-1):
        for j in range(12):
            k=sin(w-j*.24)
            r=cos(w*.91-j*.31)
            x=69+4*j
            if side==1:
                n=7*sin(j*3)+18*cos(.75*j)
                p=bez(x,-106,241,-88+j*8,147,-21,171+j*2,23+j*6,
                      212+29*k,87+j*6,248+22*r,57+11*j+26*k,276-j*5+52*k+n,23+12*j+48*r+n)
            else:
                p=bez(-105,-104,-209+3*j,-41,-115,13+j*6,-167-j*1.4,38+j*7,
                      -210,47+j*6,-208+24*k,102+4*j,-158+32*r,87+5*j+28*k)
            cutline(p,42-j*1.9,INK,.98,.01,.27)
            with at(0,-6):cutline(p,5,0xff783136 if side==1 else 0xff4b2130)
            with at(2,-9):cutline(p,1.97,0xffee9141 if side==1 else 0xff9a4632)
            if side==1:
                with at(9,-4):cutline(p,2.7,0x92ffd067 if j%4==1 else 0x7fce683e)
        if side==1:
            cutline(bez(158,66,199,121,307,60,302+43*sin(w),12+17*cos(2*w)),2.6,LIT)
            cutline(bez(142,116,177,176,232,179,265+33*sin(w),148+7*cos(w)),3.5,0xffed9847)

def parting(w):
    q=('M-135 8 Q-148 -21 -147 -56 Q-175 -69 -168 -113 Q-198 -156 -155 -184 '
       'Q-164 -219 -115 -216 C-83 -256 -9 -213 30 -233 Q76 -241 121 -199 '
       'Q192 -188 179 -133 Q226 -103 194 -77 Q193 -30 157 -29 '
       'Q148 -21 136 11 L124 -4 Q132 -46 106 -71 C89 -92 84 -118 61 -123 '
       'C18 -115 -22 -137 -53 -123 Q-107 -146 -117 -78 Q-129 -46 -127 -20Z')
    whole(q,grad(-46,-252,77,-19,[0xff422039,0xff1c1429,INK,0xff241626,0xff43232b]),4,INK)
    # The heavy part breaks into waves over the brow. Break the contour at the highlights.
    for i in range(11):
        x=-70+i*5.4
        y=-131-i*7.6
        a=21*sin(w-i*.31)
        q=bez(x,y,-14,y-83,52,y-19,101,y+17,159,y+62,192+a,y+41,215+36*cos(w+i*.28),y+9+a)
        cutline(q,35,INK if i%4 else 0xff221326,.22,.05,.41)
        with at(1,-8):cutline(q,6.5,0xff512535,.07,.006)
        with at(2,-7):cutline(q,2.23,0xff934633 if i%4 else 0xff6c3033)
        if i>7:
            with at(0,-12):cutline(q,2.7,HONEY if i==10 else 0xffcb6c34)
        if i%3==1:
            with at(0,7):cutline(q,2.18,0xff582332)
    for j in range(7):
        a=sin(w-.42*j)
        v=147+6*j
        p=bez(-56-4*j,-v,-137,-v-27,-172,-v+54,-153,-84, -135,-46,-138+a*9,-27,-156+8*a,-5-j*9)
        cutline(p,21-j*1.4,HAIR,.47,.05)
        with at(-4,-3):cutline(p,3.3,0xff612632 if j%2 else 0xff773531)
        with at(-7,-4):cutline(p,1.36,0xffa85537)
    for j in range(4):
        a=sin(w-.51*j)
        u=cos(w+.37*j)
        p=bez(-29+j*14,-185+6*j,-108+j*6,-191,-129+j*6,-133,-100+j*8,-104+8*j,
              -76+j*11,-74+6*j,-82+j*17+16*a,-47+11*u,-119+j*22+24*a,-46+14*u)
        cutline(p,25-j*2,INK,.72,.01,.29)
        with at(-6,-2):cutline(p,3.7,0xff673035,.47,.02)
        with at(-9,3):cutline(p,1.65,0xff8e4736)
    for j in range(8):
        a=sin(w-.3*j)
        p=bez(-3+10*j,-155,127,-129,104,-29,151+j*3,-44,229+a*31,-66,
              213+32*a,-136,265+46*a,-112+6*j+36*cos(w-.28*j))
        cutline(p,19-j*.92,HAIR,.54,.01,.32)
        with at(1,2):cutline(p,3.9,0xff612531)
        with at(2,5):cutline(p,2.36,0xffd47836 if j%3 else LIT)
    for i in range(4):
        q=bez(-137+i*12,-195,-44,-198-23*i,21,-269,118,-216+5*i,163,-182,254,-97,296+43*sin(w-.3*i),-204+13*i+41*cos(w-.14*i))
        cutline(q,6.3 if i%2 else 3.4,INK,.41,.04)
        with at(2,-3):cutline(q,1.82,HONEY if i%2 else 0xff91442f)
    cutline('M-150 -196 C-138 -232 -61 -235 -33 -219',3,0xffb5623e)
    cutline('M58 -236 Q135 -249 164 -185',4.11,LIT)
    wash(169,-106,97,146,0x30ff8a19)

def linen(w):
    # Collar, open at the throat. The scarf rests on the shoulders, clear of the jaw.
    whole('M-134 184 C-213 222 -352 233 -408 326 L-459 529 483 509 Q441 287 317 246 Q190 223 138 187Z',
          grad(-265,209,24,478,[0xffa36556,0xffffd392,0xffad685c,0xff694455]),4,SHADOW)
    whole('M-102 95 C-90 175 -104 211 -165 237 Q-79 349 -17 392 L134 229 Q95 201 113 84Z',
          grad(-101,165,98,213,[0xff6f3038,0xffa24b3a,0xffb9583e,0xffde7340,0xfff8a74e]),4,SHADOW)
    show('M-113 106 L-107 251 Q-74 295 -22 322 C-39 243 43 201 104 128 L70 85Z',
         grad(0,134,38,281,[DARK,0xa83e142a,0x2f722935]))
    cutline('M93 144 Q70 235 -3 325',9.3,0xff833036)
    cutline('M100 164 Q71 245 23 298',5.7,0xffffa455)
    for i in range(13):
        u=61+3*i
        nib(u,171+5*sin(i*.4),u-41,224+i*2,1.5,0x90663431)
    # The points lift independently. Both collars keep their roots sewn into the neckband.
    v=sin(w-.67)
    l=sin(w-1.24)
    left=(f'M-117 151 Q-152 163 {-184-17*l} {220-23*v} L{-131-18*l} {348-22*l} '
          f'L{-99-14*l} {291-12*l} L-19 385 Q{-61-14*l} 268 -102 226Z')
    right=(f'M104 160 Q149 168 {201+17*v} {225-23*v} L{116+26*v} {331-45*v} '
           f'L{95+19*v} {274-14*v} L-19 385 Q{29+21*v} 287 82 236Z')
    for j,q in enumerate((left,right)):
        with at(2,8):
            show(q,0x82743637)
        whole(q,grad(-136 if not j else 106,188,-71 if not j else 167,344,
             [LIT,0xffebb878,0xffcc8460,0xff8e4c4c] if not j else [0xffffdc8c,0xffffbc62,0xffeba365,0xffa05244]),4,DARK)
        with at():
            cut(q)
            t=v if j else -l
            for i in range(13):
                x=113+i*3 if j else -114-i*3
                pen(quad(x,185,x+(-27 if j else 18)+15*t,227,x-(19 if j else -29)+32*t,345),1.7,0x80b2593e)
            if j:
                pen(quad(105,167,192+15*v,222,106+34*v,326-30*v),4.6,LIT)
                cutline(quad(102,186,85+14*v,266,38+12*v,319),6,0x78ee9948)
        cutline(q,3.9,LIT)
    for j in range(2):
        with at(0,0,1 if j else -1,0,1):
            p=('M149 175 C161 198 191 215 219 224 Q296 234 417 298 L526 533 L-31 545 '
               'C-46 446 36 383 86 333 Q153 279 149 175Z')
            whole(p,grad(114,210,247,396,[0xff241b32,0xff48435a,0xff252036,0xff151529,0xff593343]),4,INK)
            with at():
                cut(p)
                for i in range(17):
                    x=201+6*i
                    cutline(bez(x,223,x+16,274,104,386,39+6*i,452),3.32 if i%4 else 9.6,0xef52334a if i%5 else 0xff8b5241)
                for i in range(10):pen(quad(274+9*i,243,222+5*i,302,196+9*i,443),2,0xff703d40)
                cutline('M157 189 Q227 248 290 240 Q381 268 402 294',22,COPPER)
                cutline('M198 221 Q236 246 302 240 Q339 254 401 284',10,SUN)
                cutline('M151 213 Q174 304 72 377',16,0xff292237)
                cutline('M162 219 Q206 263 95 379',8,0xff715043)
                cutline('M154 204 Q149 313 47 391',3.4,HONEY)
                cutline('M168 206 Q168 295 72 384',2.23,SAND)
    wash(262,259,143,104,0x5bff9f23)

def picture(f):
    # Separate the focus, look and smile by enough frames for each to register on a phone.
    move=ease(f,4016,4165)
    gaze=ease(f,4050,4077)
    blink=sin(pi*seg(f,4041,4049))**2
    smile0=.069+.931*ease(f,4075,4112)
    smile0*=1-.092*ease(f,4123,4171)
    w=(f-4036)*.052+.71*ease(f,4055,4094)
    with at(23,-16):backdrop()
    with at(379-5*move,304+3.5*move,1.016+.088*move,-2.5+2.1*gaze):
        waves(w)
        linen(w)
        with at(-4+4*gaze,2-4*gaze,1,-1.6+1.6*gaze):
            ear()
            planes()
            features(gaze,smile0,gaze,blink)
            parting(w)
    wash(631,491,243,174,0x6bffb731)
    wash(627,459,135,125,0x3bffe576)
    for j in range(22):
        x=(j*293+.66*(f-4054))%866-50
        if x<147 or x>579:
            y=70+131*j%593+15*sin(w*.48+j)
            dot(x,y,1+j%3,0x98ffe8a1)
            if j%3==2:wash(x,y,11,11,0x5affdf8a)
