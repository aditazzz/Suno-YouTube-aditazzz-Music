"""One unbroken portrait. The pauses belong to Fatima."""
from types import FunctionType
import v3_sleeves
from timecode import *
from hero_ink import *
from finish import finish
import romance as book,cast,engrave
from v3_lens import picture

def still_life(f):
    book.handsome()
    p=ease(f,4016,4048)
    if not p:return
    with at(26,31):
        clip(0,0,769,709)
        with at():
            edge=-320+1360*p
            cut(bez(edge+263,-52,edge+155,138,edge-117,563,edge-241,814).lineTo(-441,814).lineTo(-441,-52).close())
            picture(f)
            glint=seg(f,4024,4052)
            edge=-640+1968*glint
            if 0<glint<1:
                rect(-20,-30,870,908,grad(edge-290,170,edge+181,331,
                    [0x00ffe18e,0x54fff6a9,0x10ffdf7e,0x00ffe88e]))
                nib(edge-280,736,edge+126,-21,27,0x50fff6dc)
    if p<1:wash(612,246,251,221,alpha(0xffffb442,.27*sin(pi*p)))

def turn_fraction(f):
    return ease(f,4115,4129)*(1-ease(f,4130,4145))+ease(f,4172,4188)

def leaf(f):
    # Page crest, underside and the thin black line of the next plate.
    v=turn_fraction(f)
    if not v:return
    end=ease(f,4172,4188)
    x=mix(1849,941,v)-1294*end**2
    a=89+53*sin(pi*v)
    q=bez(x+126,-471,x-96,115,x+116,524,x-76,1551)
    q.lineTo(3060,1820).lineTo(3147,-526).close()
    with at(-27,0):show(q,0x4820122a,41,12)
    show(q,grad(x-31,4,x+219,4,[0xffd7b384,C,P]))
    with at():
        cut(q)
        for j in range(3):
            u=15*j+1053
            line(u,109,u,908,alpha(I,.4),1.4)
        engrave.flourish(1343,571,.88,I)
        for j in range(17):
            y=457+j*11
            nib(x+56,y,1379-7*j,y-6,1.3,alpha(I,.27))
    if end>0:
        # The final turn reveals the first real page of the following riffle.
        # Its gutter and picture stay still behind the rolling edge.
        with at():
            cut(q)
            A.c.resetMatrix();A.c.scale(A.width/1920,A.width/1920)
            book.pages(Frame(4188),beats30[302],beats30[308])
    back=bez(x+126,-471,x-96,115,x+116,524,x-76,1551,x+116+a,789,x+a+34,152,x+126,-471)
    whole(back,grad(x,347,x+a,342,[0xff9d704f,0xfff9ecc8,C,0xffa7845f]),2.1,alpha(I,.83))

HEART='M0 51 C-17 30 -98 -2 -61 -53 C-38 -83 -7 -63 0 -41 C14 -86 71 -75 69 -31 Q70 2 -2 49'
def gaze(look,f,glasses,fog,smile,flow):
    # Tilt the glass around each hinge, leaving the full upper eyelid in the light.
    u=1-glasses
    import portrait as etched
    def attention(x,side,q,f,smile,glasses):
        def lit(a,b,r,*args,**kw):
            amount=sat(u/.228)
            return dot(a+1.94*side*amount,b-.78*amount,r,*args,**kw)
        v3_sleeves.local(etched.eye,dot=lit)(x,side,q,f,smile,glasses)
    v3_sleeves.local(cast._human_face,eye=attention)(look,f,glasses,fog,smile,flow)
    def attached(a,b,c,d,*args,**kw):
        if a==-36 and c==32:c=17+14*(1-.37*max(0,look))
        line(a,b,c,d,*args,**kw)
    frames=v3_sleeves.local(cast.face,_human_face=lambda *a:None,line=attached)
    rot=-8*u+12*smile
    x=look*14-17*smile
    y=2+53*u+smile*19
    if u>0:
        pen(quad(x-28,y-3,x-34,10,-27,3),2.81,I)
    with at(x,y,1,rot,1-.54*sat(u/.228)):
        with at(0,0,1,-rot):
            with at(-x,-y):
                frames(look,f,glasses,fog,smile,flow)
def performance(f):
    x=743;y=975;z=1.856
    lean=kf(f,4034,11,4054,7,4078,17,4093,21,4106,15,4115,3,4128,-9,4146,23,4164,19,4186,-17)
    look=kf(f,4034,.08,4058,.89,4094,1,4115,-.16,4129,-.31,4141,.96,4169,.98,4186,.25)
    dip=ease(f,4042,4059)*(1-ease(f,4117,4132))+.97*ease(f,4134,4147)*(1-ease(f,4167,4180))
    fingers=ease(f,4038,4048)*(1-ease(f,4059,4066))+.98*ease(f,4128,4139)*(1-ease(f,4145,4154))
    fog=1-ease(f,4039,4056)
    # The star on his pin, her breath, and her look. The camel is only a witness.
    redline(bez(-1351,901,-611,773,130,1001,555,975),1,14)
    amount=.85*seg(f,4078,4105)
    wipe=ease(f,4112,4128)
    v=amount*(1-wipe)
    if v:
        with at(548,205,.98,-10):redline(HEART,v,9)
    if wipe>0 and wipe<1:
        for j in range(19):
            u=seg(wipe,j/26,1)
            nib(539+69*cos(j),215+u*u*136,552+69*cos(j),210+u*u*138,4,alpha(R,.68*(1-u)))
    m=sk.PathMeasure(path(HEART),False)
    pos,_=m.getPosTan(m.getLength()*v)
    target=complex(548,205)+.98*complex(pos.x(),pos.y())*complex(cos(radians(-10)),sin(radians(-10)))
    # Pivot about a grip below the heart. The red lead draws and the ferrule erases.
    rise=ease(f,4066,4078)
    rest=ease(f,4127,4140)
    lift=rise*(1-rest)
    pivot=complex(567,585)
    contact=target+complex(0,210*z)
    rot=-90-180*rise+180*ease(f,4105,4113)
    if wipe:contact+=complex(12*sin(28*wipe)*sin(pi*wipe),8*cos(31*wipe)*sin(pi*wipe))
    p=mix(pivot,contact,lift)
    # Her wrist turns in depth. Shorten the projected shaft at mid-turn so
    # the ends pass in front of the page without striking the little witness.
    a=radians(rot)
    project=.263+.737*abs(sin(a))**3.4
    with at(*xy(p),z*project,rot,z):cast.pencil()
    reach=turn_fraction(f)
    tx=108+21*reach
    ty=-255+35*reach
    # Slide the grip slightly along the barrel. The hand stays close to the hip.
    grip=p-41*project*lift*abs(sin(a))*complex(cos(a),sin(a))*sin(a)
    staff=((grip.real-x)/z,(grip.imag-y)/z)
    tilt=-5-9*dip+8*ease(f,4103,4117)*(1-ease(f,4130,4138))
    draw=v3_sleeves.local(v3_sleeves.fatima,face=gaze,HEAD=cast.HEAD*(1+.109*dip))
    draw(f,x,y,z,lean=lean+7*dip,look=look,tilt=tilt-2.4*dip,glasses=1-.228*dip,adjust=fingers,
        fog=fog,held=None,targets=[(tx,ty),staff],grips=[False,True],near=1,portrait_arm=True,
        flow=.16+.49*reach,smile=.15*dip)
def portrait(f,samples):
    if f<4015 or f>=4188:
        import scene
        return scene.render(f,1920)
    q=Frame(f)
    # Track in to the two eye lines. Ease out in time to see the pencil turn.
    near=ease(f,4040,4059)*(1-ease(f,4072,4087))
    if near:
        A.c.translate(960,540)
        A.c.scale(1+.43*near,1+.43*near)
        A.c.translate(-960-178*near,-540+178*near)
    gl=dict(book.recede.__globals__,handsome=lambda:still_life(f))
    if f>4024:gl['star']=lambda *args:None
    def witness(x,y,z,phase,cap,look):
        book.camel(x,y,z*(1-.13*ease(f,4016,4054)),phase,cap,look*(1-ease(f,4117,4147)))
    gl['camel']=witness
    FunctionType(book.recede.__code__,gl)(q)
    if f<4038:book.actor(q)
    else:performance(f)
    leaf(f)
    A.c.restoreToCount(1);A.c.resetMatrix();A.c.scale(samples,samples)
    engrave.dust(q.g)
    return finish(*q.offset,dest=1920)
