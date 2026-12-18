"""The walk at portrait distance. Preserve the approved cuff, pleating, hand and collar."""
from hero_stride import *
from v3_actor import lighting,bob,turn,head,hair

def swing(t,far):
    # The two elbows trade the foreground. The wrists follow a fraction later.
    drive=sin(1.46*cos(t-.15))
    delay=sin(1.41*cos(t-.39))
    if far:
        S=complex(-86-13*drive,310-11*drive)
        upper=-8-32*drive
        fore=-49-35*delay
        L=257;D=176
    else:
        S=complex(143+25*drive,313+10*drive)
        upper=4+34*drive
        fore=-51+32*delay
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

def portrait_stride(f,x,y,z,t):
    drive=cos(t-.15)
    lift=cos(2*t-.63)
    with at(x,y+bob(t)*z,z):
        with lighting('night',1):
            # Scarf, curls and foreground lock have three distinct settling times.
            with at(81,242,1,-3.2*cos(2*t-1.45)):
                with at(-81,-242):silk(t,1)
            with at(0,0,1,turn(t)-1.94*cos(2*t-1.25)):hair.back(t+.09*lift)
            with at(81,242,1,-2.35*cos(2*t-1.22)):
                with at(-81,-242):silk(t)
            # Tilt about the throat, the waist and near shoulder going opposite ways.
            with at(29,241,1,2.2*drive-1.1):
                with at(-29,-241):swing(t,True)
            neck()
            with at(29,241,1,2.2*drive-1.1):
                with at(-29,-241):
                    linen(t)
                    swing(t,False)
                    cowl(t)
            with at(0,0,1,turn(t)):head(f,t,0)
