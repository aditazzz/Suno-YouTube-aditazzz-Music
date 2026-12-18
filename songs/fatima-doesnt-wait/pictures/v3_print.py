"""Set a single whole sentence on the fixed horizontal measure of the printer."""
from timecode import *
from penmanship import tilted_pen
import scene,promenade,popup,quartet
from contextlib import contextmanager

LINE='and she would wait.'
# At the stops specified in the brief, retain the old action under a corrected impression.
# Start, exclusive end, lead touches, lead leaves, left edge, baseline, type size, foil.
BANDS={
    'Shades':(428,478,445,454,75,985,104,False),
    'Atlas':(671,714,686,695,149,288,117,False),
    'Citation':(1050,1103,1067,1077,166,291,128,False),
    'Arch':(5344,5412,5372,5383,111,203,127,True),
    # The last pom-pom clears both the sentence and the gilt edge as she rides out.
    'Anthem':(5925,6018,5960,5971,71,177,105,True)
}
def interrupt(q):
    f=q.f
    a,b,hit,done,x,y,sz,foil=BANDS[q.key]
    if not a<=f<b:return
    measure=length(LINE,sz)
    h=sz*1.12
    with at():
        A.c.resetMatrix();A.c.scale(A.width/1920,A.width/1920)
        # Deliberately straight, including the period. All the ink lands at once.
        with at(x,y):
            w=measure+65
            if foil or q.key=='Shades':
                rect(-36,-h*.723,w+6,h,alpha(I,.31),0,4,8)
                rect(-35,-h*.765,w,h,P,0,4)
                rect(-35,-h*.765,w,h,shiny(-33,1,w,-13) if foil else I,5.2,4)
                for v in (-.685,.162):line(-24,v*h,w-45,v*h,I,1.6)
            text(LINE,0,0,sz,I,'b','l')
            p0=length('and she would ',sz)-4
            p1=p0+length('wait',sz)+9
            ty=-.209*sz
            q0=bez(p0,ty+7,p0+57,ty-2,p1-46,ty+1,p1,ty-9)
            t=seg(f,hit,done)
            redline(q0,t,.087*sz)
            if hit-7<=f<done+9:
                loc,_=sk.PathMeasure(q0,False).getPosTan(sk.PathMeasure(q0,False).getLength()*t)
                v=1-ease(f,hit-7,hit)
                u=ease(f,done,done+9)
                # The point exits along its own arc, never crossing the subject's eyes.
                with at(0,0,1,0,1,1-max(v,u)):
                    if q.key=='Shades':
                        tilted_pen(loc.x()+122*v+127*u,loc.y()+97*v+95*u,11-3*t,1.06,.54)
                    else:
                        tilted_pen(loc.x()+181*v+231*u,loc.y()-94*v-131*u,-33+4*t,1.19,.58)
@contextmanager
def override(module,**items):
    stash={k:getattr(module,k) for k in items}
    try:
        for k,v in items.items():setattr(module,k,v)
        yield
    finally:
        for k,v in stash.items():setattr(module,k,v)

def printed(f,samples):
    q=Frame(f)
    if q.key not in BANDS:return scene.render(f,1920)
    # Suppress only competing small type and the superseded pieces of the old citation.
    live_now=BANDS[q.key][0]<=f<BANDS[q.key][1]
    noop=lambda *a,**kw:None
    dust0=scene.dust
    def dust(g,light=False):
        if q.key not in ('Arch','Anthem'):interrupt(q)
        dust0(g,light)
    def printing(s,x,y,sz,*args,**kw):
        if live_now or (q.key=='Atlas' and f>=671):return
        text(s,x,y,sz,I,'b',maxw=917 if q.key=='Atlas' else 1319)
    def mainline(s,*a,**kw):
        if s!='and she would wait':return text(s,*a,**kw)
    def tip(s,x,y,*a,**kw):
        return 820+min(1,max(0,(f-1012)/34))*278,416-44*ease(f,1010,1039)
    def keep_road(path,t=1,w=10,col=R):
        if q.key=='Citation' and path.getBounds().top()<510:return
        redline(path,t,w,col)
    with override(scene,dust=dust),override(popup,suspended=interrupt),override(quartet,suspended=interrupt),override(
            promenade,header=noop,printline=printing,text=mainline,written=tip,redline=keep_road):
        result=scene.render(f,1920)
    return result
