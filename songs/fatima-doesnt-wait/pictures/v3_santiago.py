"""The image under the engraved portrait. Sun, hair, glance, smile."""
from hero_ink import *
CHESTNUT=0xff462038
RUSSET=0xff743246
BRONZE=0xffbd6044
TAN=0xffe39759
SKIN=0xfff2a25f
HONEY=0xffffcd81
TWILIGHT=0xff383152
HAIR=0xff241728

@platecache
def sunset():
    rect(-100,-130,1060,1280,grad(0,-48,0,889,[0xff6f3850,0xffdc7251,0xfff6b95f,0xffffdc80,0xffbe6862,0xff553053]))
    wash(602,287,583,469,0xbbffdc72)
    dot(636,233,174,0xffffe493)
    dot(636,233,181,0xb7fff7b8,2.2)
    for j in range(98):
        a=j*tau/98
        d=232+83*sin(j*7.2)
        nib(636+192*cos(a),233+192*sin(a),636+d*cos(a),233+d*sin(a),2.3,0xbcfff8be)
    for j in range(64):
        y=9*j+25
        nib(-55,y,424+137*sin(5*j),y-21,3.2,0x69ffcd77)
    for j in range(5):
        y=439+j*39
        show(bez(-57,y,141,y-115,429,y+82,952,y-27).lineTo(947,1011).lineTo(-52,966),alpha(RUSSET,.21+j*.08))
    for n in range(18):
        u=448+n*22
        nib(511,u,842,u-20,3,0x7bf9945a)

def eye(x,y,side,smile,look,blink):
    with at(x,y,.79 if side==-1 else 1,side*-4,1):
        # A dark brow and a small crescent of reflected desert in each iris.
        brow=bez(-41,-22,-22,-33,0,-42,26,-36,38,-35,46,-27,52,-23)
        cutline(brow,15,HAIR,.79 if side==1 else .06,.13 if side==1 else .74)
        for j in range(10):
            u=-29+j*7
            nib(u,-26-9*sin(j*.33),u+10*side,-36-6*sin(j*.33),2.9,0xff6a2b30)
        pen(quad(-36,-10,0,-28,38,-10),2.2,0xc6974238)
        with at(0,0,1,0,max(.025,1-blink-.12*smile)):
            p='M-40 1 Q-10 -24 18 -14 Q29 -12 40 -6 Q27 9 3 10 Q-24 13 -40 1Z'
            show(p,grad(0,-18,0,14,[0xffa55847,0xffffd698,0xffffe9bf]))
            with at():
                cut(p)
                x1=1-12*look
                dot(x1,-4,16.5,HAIR)
                dot(x1,-4,14,radial(x1,6,17,[0xffd08537,0xff934126,0xff461e28]))
                dot(x1,-5,9.3,DEEP)
                star(x1-6,-9,5.6,MILK)
                dot(x1-7,-9,3.55,MILK);dot(x1+6,1,1.73,HONEY)
            cutline('M-40 1 Q-10 -24 18 -14 Q29 -12 43 -7',6.1,KEY,.32,.33)
            cutline('M-35 5 Q2 19 32 1',2.7,CHESTNUT)
        cutline(quad(-39,2,13,-28*(1-blink),40,-5),3.4,HAIR)
        cutline(quad(2,18,27,17-smile*8,42,6-smile*7),3.1,0x9d833644)

def smile_line(k):
    with at(-41,105,1,-3):
        wash(0,14,75,61,0x69752f39)
        x=-51-7*k;y=-4-11*k
        u=59+9*k;v=-4-24*k
        upper=bez(x,y,-25,-3,-17,-16,-5,-9,10,-17,29,-3,u,v,34,9,-15,9,x,y)
        lower=bez(x,y,-25,2,18,8,u,v,29,31,-17,23,x,y)
        show(lower,grad(0,-5,0,22,[0xff913d37,0xffdd7654,0xff99473f]))
        show(upper,0xff873836)
        slit=bez(x,y,-16,2,4,-3,u,v,31,1+21*k,-11,4+15*k,x,y)
        show(slit,HAIR)
        with at():
            cut(slit)
            show(bez(x,y,-27,-1,5,-6,u,v,38,7+7*k,-6,9+4*k,x,y),grad(-12,0,-12,17,[0xffffedc0,0xffe1a978]))
        cutline(bez(x-3,y,-23,4,13,0,u+4,v-2),4.3,0xff501c29)
        nib(-14,16,16,13,4,0xffffb56a)
        cutline(quad(u-2,v+6,u+9,v,u+8,v-12),4.7,RUSSET)
        cutline(quad(-21,29,4,33,31,22),3.9,0x85632c36)

def face(v,smile,look,wind,blink):
    # The shadow below the jaw rolls onto his collar as he turns.
    whole('M-117 51 Q-96 228 -151 263 Q-34 332 131 248 L126 28Z',grad(-87,234,120,81,[BRONZE,RUSSET,HAIR]),4)
    for j in range(13):nib(55+6*j,134,64+5*j,227,3.2,0x8eff9a53)
    with at(146,16,.94,12):
        whole('M-29 5 Q4 -62 33 -43 Q55 -28 27 21 Q-6 67 -29 42Z',TAN,5,CHESTNUT)
        cutline('M-4 13 Q25 -28 29 -21 Q24 -6 6 18',6,RUSSET)
        nib(18,-34,37,-18,6,LIT)
    p=('M-139 -108 C-158 -54 -143 -33 -147 1 Q-151 19 -142 48 L-124 116 '
       'Q-117 140 -66 179 Q-50 190 -15 183 C8 181 88 146 112 117 '
       'Q132 90 147 44 L151 -47 Q154 -157 51 -177 Q-45 -214 -139 -108Z')
    whole(p,grad(-156,-33,158,44,[HONEY,SKIN,0xffd87448,0xffa0403b,RUSSET],[0,.2,.49,.81,1]),5,CHESTNUT)
    with at():
        cut(p)
        wash(-56,46,152,170,0x70ffa851)
        wash(49,38,87,39,0x76ffbb72)
        wash(84,14,81,79,0x55b63b36)
        wash(-44,141,103,57,0x9ff7ad61)
        show('M71 -121 Q118 -74 104 -26 Q146 -2 104 79 Q83 118 6 156 Q19 130 16 96 Q-31 66 -93 96 L-126 49 -149 19 -133 165 -88 228 100 194 203 32 167 -187Z',0x55381130)
        # Stubble follows the turn of the jaw. Leave light on the cheekbones.
        beard='M-144 49 Q-119 89 -95 104 Q-53 67 8 91 Q48 126 96 65 L143 1 114 183 -55 215 -159 111Z'
        show(beard,grad(-125,73,104,113,[0x39482731,0x6534192a,0x96502135]))
        with at():
            cut(beard)
            r=rng(4077)
            for j in range(322):
                x=r.uniform(-149,143);y=r.uniform(49,186)
                a=(x+37)*.036
                nib(x,y,x-a,y+r.uniform(3,10),r.uniform(.9,2.2),0x9c49202c if j%5 else 0x78e89a53)
        cutline('M-138 -127 Q-150 -57 -144 43 Q-131 127 -69 173',11,HONEY)
        cutline('M-121 115 Q-86 182 -39 181',5,LIT)
        cutline('M147 -57 Q143 51 103 132',12,HONEY)
        cutline('M-71 -64 C-112 -86 -127 -52 -153 -41',29,0x56a84435)
        with at(-14*(1-v),0):
            eye(-100,1,-1,smile,look,blink)
            eye(32,0,1,smile,look,blink)
            show('M-46 -46 Q-58 3 -80 44 Q-74 63 -40 57 L-9 52 Q-21 25 -26 -34Z',grad(-72,4,-9,5,[HONEY,SKIN,0xffbb573b]))
            cutline('M-47 -32 Q-54 9 -80 42 Q-79 53 -57 54',3.3,RUSSET)
            cutline('M-42 -20Q-56 22 -69 44',6,HONEY)
            show('M-62 54 Q-56 48 -41 57 Q-22 39 -12 49 Q-13 56 -25 53 L-39 63Z',0xff793036)
            cutline('M-21 32 Q-2 44 -15 54',3.6,0xff8b3837)
            nib(-69,39,-48,34,6,HONEY)
            smile_line(smile)
        wash(-138,-39,52,146,0x58ffa64f)
        nib(-45,164,-15,154,3.4,0xc1ffba6f)
        # Forehead reflected light from the bright side of the swept hair.
        cutline('M-122 -73 Q-92 -105 -26 -108',5.1,0x83ffc86f)
    hair(v,wind)

def hair(v,w):
    q=('M-149 -43 C-181 -65 -159 -104 -180 -128 Q-203 -164 -166 -186 '
       'Q-195 -228 -114 -222 C-64 -269 24 -225 48 -242 Q72 -252 92 -270 Q111 -251 98 -240 '
       'C171 -232 134 -189 210 -175 Q225 -138 183 -130 Q203 -105 174 -83 Q186 -27 135 3 '
       'L119 -51 C114 -108 44 -91 8 -132 Q-22 -149 -71 -134 Q-141 -121 -149 -43Z')
    whole(q,grad(-171,-218,148,-75,[0xff653138,HAIR,0xff211526,0xff452137]),4)
    with at():
        cut(q)
        for j in range(24):
            y=-156-j*4
            cutline(bez(-188,y+26,-112,y-72,23,y+103,198,y+9),5 if j%3 else 8,0xff753742 if j%3 else 0xff472339)
    # Locks unroll from the part, each tip carrying less weight than the last.
    for j in range(8):
        x=-94+10*j;y=-161-8*j
        k=15*sin(w-.53*j)
        p=bez(x,y,-13,y-106,78,y+56,161,y+23,212,y+9,209,y-17+k,252+k,y-33+k)
        cutline(p,47-2.1*j,HAIR,.6,.01,.39)
        with at(0,7):cutline(p,6.5,0xff783637,.11,.02,.49)
        with at(0,-7):cutline(p,3.7,LIT if j>=6 else 0xffb4613a)
    for j in range(5):
        k=9*sin(w-.6*j)
        p=bez(-94+23*j,-164,-143+14*j,-148,-153+17*j,-129,-126+12*j+k,-68+k)
        cutline(p,19-2*j,HAIR,.86,.03,.29)
        with at(-4,0):cutline(p,3.5,0xffb4613a)
    cutline('M-173 -139 Q-199 -205 -144 -197 Q-173 -220 -117 -219 Q-51 -261 24 -230',7,LIT)
    cutline(bez(-115,-192,17,-282,115,-108,216+6*sin(w),-173),8,0xffc5753f)
    cutline(bez(113,-135,182,-130,138,-35,207+16*cos(w),-61),12,0xff532235)
    cutline(bez(123,-146,183,-130,153,-52,199+21*cos(w),-69),3,HONEY)

def picture(f):
    """Mid-twenties, shoulders and head only. Local aperture 769 by 709."""
    v=ease(f,4015,4116);look=ease(f,4052,4083)
    smile=ease(f,4077,4121)*(.87+.13*cos(.09*f))
    blink=sin(pi*seg(f,4050,4057))**2
    w=(f-3990)*.068
    sunset()
    with at(385-22*v,326+17*v,1.008+.075*v,-3+5*v):
        whole('M-91 163 Q-139 216 -251 231 Q-349 239 -421 509 L462 521 Q394 301 317 261 Q221 223 115 171Z',
              grad(-267,263,285,308,[0xff87414c,0xff31213d,DEEP,TWILIGHT,0xff754152]),6)
        for j in range(14):
            x=-288+j*7
            nib(x,243-j,x-75,468,2.9,SAND if j<4 else 0xffc17256)
            nib(-x,249-j,-x+75,468,3,0xff946067)
        with at(137,213,1,-5):
            for j in range(2):
                p=bez(-22,27,154,48,169,99+14*sin(w+j),358,41+45*sin(w-1+j))
                cutline(p,48,WOOD if j else GOLD,1.46,.24,.27)
        with at(0,0,1,-3+5*v):face(v,smile,look,w,blink)
        collar='M-124 166 Q-17 247 134 148 L163 203 Q192 216 169 237 Q32 311 -79 265 L-153 222Z'
        whole(collar,grad(-141,187,169,210,[HONEY,0xffffe4a5,GOLD,BRONZE,0xff672b36]),5)
        with at():
            cut(collar)
            for i in range(9):cutline(quad(-116-i*7,189+i*6,-18,271+i*7,178,135+14*i),5.5,BRONZE if i%2 else SUN)
        whole('M-158 195L-85 241 -13 392 -192 264 -164 248 -193 234Z',TWILIGHT,4)
        whole('M165 194L27 291 -13 392 239 266 213 249 241 240Z',TWILIGHT,4)
        pen('M-162 206 L-99 251 -13 392 49 289 171 208',4,GOLD)
        dot(-140,252,26,KEY);dot(-140,252,23,GOLD,3);star(-140,252,17,SUN)
    wash(653,170,218,196,0x62ffb032)
    wash(675,131,120,129,0x41fff682)
    for j in range(38):
        x=(197*j+1.76*(f-4000))%885-38;y=88+113*j%680+16*sin(.041*f+j)
        if x<188 or x>561:
            dot(x,y,1+j%4,0xc3ffe7a7)
            if j%6==0:wash(x,y,11,12,0x78ffcf63)
WOOD=0xff844351
