"""Three switchbacks behind the leaders. The lens rises as it leaves the first ridge."""
from v3_land import *
from v3_actor import phase
from v3_travel import brush,eddies,impact
import v3_troupe as cast
from v3_parade import mapreader,walk,rotate

@platecache
def procession(kind,n):
    t=n*tau/24
    if kind=='p':cast.palm(t)
    if kind=='c':cast.camel(t)
    if kind=='t':cast.tent(t)
    if kind=='w':cast.well(t)
    if kind=='b':cast.palm(t,1,True)

def dune_face(fn,j,u):
    bright=[0xfff7a95e,0xffe09065,0xff9e586b,0xff6e4061][j]
    low=[0xff713052,0xff994558,0xffa26274,0xffb86b77][j]
    if j==0:
        sand(fn,2160*u);eddies(fn,2160*u)
        return
    q=ribbon(fn,step=15)
    p=sk.Path(q).lineTo(2466,2015).lineTo(-430,2015).close()
    h=fn(947)
    show(p,grad(0,h-30,0,h+245,[tint(bright,GOLD,.54),bright,low]))
    with at():
        cut(p)
        for n in range(22):
            d=8+3*n+.45*n*n
            pen(ribbon(lambda x:fn(x-5*d)+d,step=56),1.2 if n%3 else 2.1,
                alpha(LIT if n%3 else DUSK,.26))
    pen(q,5 if j==1 else 3.1,LIT)

def crane(f):
    t=phase(f);k=seg(f,1763,1873);d=(f-1763)/30
    # Optical axis locked to the leading hat until the first rise.
    lift=1-(1-k)**1.91*.75-.25*(1-k)
    push=exp(math.log(5.43)*(1-.42*k-.58*(1-(1-k)**2)))
    lead=639-211*lift-219*k
    base=962-121*lift-75*k+5*cos(2*t)*(1-k)
    with at(0,-221*lift,1,0,1+.094*lift):
        rect(0,0,1920,1470,0xffffd685)
        sky(2.4*d,t)
    # The back ridges come into view from behind one another. The sun clears the last one.
    ridges(1050*lift+1380*k,lift,False,-76*lift)
    # Back to front. Local distances per footfall shrink with range.
    for j in (3,2,1,0):
        depth=[1,.48,.30,.17][j]
        zoom=1+(push-1)*depth
        height=base-lift*[0,123,249,373][j]
        offset=(lead-209)*depth+(1-k)*[0,361,-183,148][j]
        advance=k*[0,234,-181,135][j]
        def ridge(x):
            u=(x-211-offset)/zoom+211
            v=u-advance-(k-1)*249/(1+2*j)
            if j==0:
                delta=.118*(v-211)+26*sin((v-211)*.0059)-13*sin((v-211)*.011)
            elif j==1:
                delta=17-.072*(v-911)+38*sin(.0048*v+1.4)
            elif j==2:
                delta=16-.079*(v-706)+41*cos(.0049*v+3.8)
            else:
                delta=29-.084*(v-683)+32*sin(.0064*v+1.8)
            return height+delta*mix(.34,1,lift)
        dune_face(ridge,j,k)
        if j:
            # A line heading back across the second spur, then forward on the third.
            direction=1 if j==2 else -1
            scales=(None,.188,.121,.077)
            kinds=['','pctpcwpctpcptp','pcpcptcpwpctpcptcp','pctpcpctpwcpcptpcpcptp']
            spacing=[0,124,88,63][j]
            left=[0,325,372,353][j]
            row=[]
            for i,kind in enumerate(kinds[j]):
                origin=left+spacing*i+advance+9*sin(.81*i+j)
                x=211+offset+(origin-211)*zoom
                size=scales[j]*zoom*(1+.17*sin(.43*i+j)+.10*cos(1.17*i))
                if x<220 or x>1920+size*369:continue
                if j==3 and abs(origin-1615)<103:continue
                y=ridge(x);ts=t-i*.694+j
                if kind=='p':size*=1.24
                if x<390:size*=ease(x,230,390)
                size*=ease(k,.02+.041*j,.19+.048*j)
                if size<.012:continue
                row.append((x,y,size,ts,kind))
            for x,y,size,ts,kind in row:
                shadow(x,y,size*(657 if kind=='p' else 414),1)
            last=None
            for x,y,size,ts,kind in row:
                q=round(ts*24/tau)%24
                with at(x,y,direction*size,0,size):
                    procession(kind,q)
                if kind=='p':
                    hook=complex(x-79*direction*size,y-517*size)
                    if last and 0<hook.real-last.real<600 and j!=2:
                        p=quad(*xy(last),*xy(.5*(last+hook)+184j*size),*xy(hook))
                        pen(p,1.8,DATE)
                        for i in range(1,6):
                            v=i/6
                            a=mix(last,hook,v)+368j*size*v*(1-v)
                            wash(*xy(a),55*size,61*size,0xabffde86)
                            dot(*xy(a),max(1.2,14*size),SUN)
                    last=hook
            if j==3:
                x=211+offset+(1615-211)*zoom
                if x<1990:mapreader(ease(k,.72,1),x,ridge(x),.205*zoom)
            haze=tint(0xffffcc7b,0xfff39076,j/3)
            q=ribbon(ridge,step=26)
            q.lineTo(2490,-20).lineTo(-211,-20).close()
            show(q,alpha(haze,[0,.149,.118,.092][j]))
            continue
        # The three different sized trees nearest the lens are the original company.
        hook=[]
        stage=[(465,'c',.342),(681,'p',.481),(884,'w',.427),(1106,'t',.467),
               (1317,'p',.674),(1581,'c',.526),(1810,'p',.572),(1952,'b',.222)]
        for i,(mark,kind,s) in enumerate(stage):
            x=lead+(mark-209)*push
            size=push*s
            y=ridge(x)
            if x>1920+size*446 and kind!='p':continue
            h=size*(662 if kind=='p' else 431)
            shadow(x,y,h,.81 if kind=='p' else 1.19)
            a=max(-9,min(9,degrees(atan2(ridge(x+34)-ridge(x-34),68))))
            if x<1920+size*446:
                spray(x,y,size*1.18,t-.61*i,False,1.41)
                impact(x,y,size*1.95,t-.61*i)
            with at(x,y,size,a):
                if kind=='p':
                    if x<1920+size*410:
                        anchor=cast.palm(t-i*.61)
                    else:anchor=complex(-81,-517)
                    hook.append(complex(x,y)+size*anchor*rotate(a))
                elif kind=='c':cast.camel(t-.61*i)
                elif kind=='w':cast.well(t+1.3)
                elif kind=='t':cast.tent(t-.96)
                else:cast.palm(t+.87,1,True)
        if len(hook)>1:
            a,b=hook[:2]
            if a.real<1935:
                with at(*xy(a),push):cast.garland(0j,(b-a)/push,t,17,.422,1,9)
            with at(*xy(hook[2]),push*.444):cast.kite(0j,t)
        walk(f,lead,.302*push,ridge)
    wash(196,487,512,398,alpha(0xffffe897,.33*lift))
    front(d*1.94);brush(f,1763,False,-87,.98,125)
    light_motes(d,t)
DATE=cast.DATE
