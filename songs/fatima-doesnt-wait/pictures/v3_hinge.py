"""A single rostrum swing between the two plates on the spoken 'but'."""
from v3_gate import *
from v3_sleeves import local

def rolled(start,end,side,back=False,close=False):
    # Rotate an elbow through depth. The projected bend can vanish, the cloth cannot.
    sign=1 if side>0 else -1
    amount=sign*max(.042,abs(side))
    def joint(a,b,l,m,_):
        return v3_sleeves.flex(a,b,l,m,amount)
    local(v3_sleeves.close,ik=joint)(start,end,sign)
pivot=local(v3_sleeves.fatima,sleeve=rolled)
def across(f):
    q=Frame(f)
    start=1481;end=1499
    k=seg(f,start,end)
    turn=ease(f,start,end-3)
    pan=ease(f,start+3,end)
    edge=1920*(1-pan)
    arc=sin(pi*k)
    # Both plates are ink, separated by the gutter. The tap still happens after the turn.
    A.c.clear(P)
    with at(edge,0):
        clip(0,0,1924,1080)
        paper(False)
        border(712,192,.576,False)
        with at(712,192,.576):
            clip(0,0,1920,1080)
            with inkprint():inside_gate(f,False,1510,0)
    state={}
    def keep(f,x,y,size,**kw):
        # Recover her mark on the old page from its actual camera transform.
        m=A.c.getTotalMatrix()
        a=m.mapXY(x,y);b=m.mapXY(x+size,y)
        unit=1920/A.width
        state.update(kw)
        state['x']=edge and a.x()*unit+1920*pan
        state['y']=a.y()*unit
        state['size']=hypot(b.x()-a.x(),b.y()-a.y())*unit
    with at(-1920*pan,0):
        clip(0,-4,1920,1088)
        local(questions.sweet,suspended=lambda q:None,fatima=keep)(q)
    if pan:
        page.gutter(edge+31,0,1080,72)
        A.fibre=None
    # The hand releases the lamp and the pencil, the chin goes across the lens,
    # and the turning shoulder catches up half a beat after the eyes.
    x0=state.pop('x');y0=state.pop('y');s0=state.pop('size')
    x=mix(x0,518,pan)+47*arc
    y=mix(y0,924,pan)+30*arc
    z=mix(s0,1.56,pan)+.24*arc
    dip=ease(f,1495,1508)
    hinge=ease(f,1492,1502)
    a0,b0=state['targets']
    hand=(mix(a0[0],94+22*dip,turn)-83*arc,mix(a0[1],-235-17*dip,turn)+26*arc)
    arm=(mix(b0[0],-43-31*dip,turn)+17*arc,mix(b0[1],-192,turn)+9*arc)
    lean=mix(state['lean'],9+11*dip+6*sin(.15*f),turn)-12*arc
    tilt=mix(state['tilt'],9-21*dip+6*sin(.16*f),turn)-15*arc
    spin=sin(pi*ease(f,start+1,end-1))
    look=mix(state['look'],.88,turn)-1.76*spin
    with keyline(x-725,y-1295,1550,1540,5):
        pivot(f,x,y,z,lean=lean,tilt=tilt,look=look,glasses=1-.367*dip,
            held=None,targets=[hand,arm],grips=[False,f<1484],adjust=hinge,portrait_arm=True,
            near=-1+2*ease(f,1485,1493),flow=.22+.09*turn+.75*arc,
            feet=[(-29+58*turn,-37*arc,-11*arc),(28-59*turn,-26*sin(pi*pan),9*arc)])
    return plate(False)
