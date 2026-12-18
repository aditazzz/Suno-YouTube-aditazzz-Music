"""Locks of different weights. Each drawing is a succession of cubic waves with
a width at each knot. Only the roots are fixed to the head. The free length
carries the travelling wave and the lift from the previous footfall."""
from hero_ink import *

NIGHT=0xff241a32
WINE=0xff632c40
FLAME=0xffd26136
BARK=0xff372039

@lru_cache(128)
def ribbon(knots):
    # Tangents and width envelope of each lock before the wind hits.
    out=[]
    x,y,d=knots[0]
    p=complex(x,y)
    for j,(x1,y1,x2,y2,x3,y3,w) in enumerate(knots[1:]):
        a=complex(x1,y1); b=complex(x2,y2); c=complex(x3,y3)
        count=max(10,int((abs(p-a)+abs(a-b)+abs(b-c))/5))
        for i in range(count):
            t=i/count;u=1-t
            z=u*u*u*p+3*t*u*(u*a+t*b)+t*t*t*c
            out.append((z,mix(d,w,smooth(t))))
        p=c;d=w
    out.append((p,d))
    return out

def lock(t,seed,palette,*knots,detail=1,wind=1):
    pts=ribbon(knots)
    n=len(pts)-1
    motion=[]
    angle=seed*1.45
    for j,(z,w) in enumerate(pts):
        a=j/n
        b=a**.92*wind
        lag=.005*z.real+.009*z.imag
        dx=(8*sin(.58*t-lag+angle)+6*sin(1.1*t-lag*.77+angle))
        dy=14*sin(t*.63-lag+angle)+7*cos(t*1.46-lag)
        motion.append(z+b*complex(dx,dy))
    norm=[]
    for j,(z,w) in enumerate(pts):
        d=motion[min(j+1,n)]-motion[max(j-1,0)]
        norm.append(-1j*d*(w/max(.01,abs(d))))
    def edge(k):return [xy(p+q*k) for p,q in zip(motion,norm)]
    def volume(a,b,lo=0,hi=1,pressure=0):
        i=int(lo*n);m=int(hi*n)
        if not pressure:return edge(a)[i:m+1]+edge(b)[i:m+1][::-1]
        l=[];r=[]
        for j in range(i,m+1):
            k=(j-i)/max(1,m-i)
            s=sin(pi*k)**pressure
            l.append(xy(motion[j]+norm[j]*(a-(a-b)*.5*(1-s))))
            r.append(xy(motion[j]+norm[j]*(b+(a-b)*.5*(1-s))))
        return l+r[::-1]
    def trace_edge(k,col,w,lo=0,hi=1):
        stroke(edge(k)[int(n*lo):int(n*hi)+1],col,w)
    pal=[
        [NIGHT,0xff482038,0xff1e172f,0xff763243,0xff311b32],
        [BARK,0xff83394a,NIGHT,0xffa14139,0xff412337],
        [0xff492539,0xff9a473e,0xff411e32,0xffd56638,0xff5c273b],
        [0xff4a2037,0xff9a3c37,0xff49223a,0xffdf713e,0xff71293d]
    ][palette]
    base,light,shade,fire,glow=pal
    body=volume(1,-1)
    poly(body,KEY,6.7 if detail else 4.5)
    first=motion[0];mid=motion[int(n*.54)];tip=motion[-1]
    poly(body,grad(*xy(first),*xy(tip),[shade,base,glow,base,shade,light],[0,.14,.37,.59,.84,1]))
    poly(volume(.88,.16,.01,.97,.62),grad(*xy(first),*xy(tip),[base,light,fire,shade,light],[0,.21,.38,.57,1]))
    poly(volume(-.14,-.92,0,.89,.52),shade)
    trace_edge(.88,light,1.4)
    if detail:
        trace_edge(.97,KEY,2.7)
        trace_edge(-.8,base,2.2,.1,.94)
        trace_edge(-.3,KEY,2,.08,.96)
        trace_edge(.18,KEY,1.7,.13,.99)
        poly(volume(.73,.54,.09,.53,.48),0xffee7740 if palette>=2 else light)
        poly(volume(.85,.76,.32,.74,.65),0xfffc9d51 if palette>=2 else fire)
        poly(volume(-.45,-.62,.15,.72,.5),light)
        poly(volume(-.7,-.85,.59,.99,.6),fire)
        trace_edge(.39,glow,1.5,.11,.61)
        trace_edge(.5,fire,1.3,.36,.97)
        if palette>=2:trace_edge(.75,0xfff3ac57,1.4,.17,.47)
    # Short cuts into the ink side only. Leave the tips and lit ridges intact.
    if wind>=.3 and palette<=2 and max(w for z,w in pts)>32:
        with at():
            cut(sk.Path().addPoly(volume(-.16,-.95,.11,.8),True))
            for j in range(int(.13*n),int(.72*n),2):
                if abs(norm[j])<19:continue
                k=min(n-1,j+5)
                l=min(n-1,j+2)
                start=motion[j]-.92*norm[j]
                end=motion[k]-.23*norm[k]
                mid=motion[l]-.60*norm[l]
                cutline(curve(start,mid,mid+(.07-.06j)*(end-start),end),
                        3.2 if j%4 else 4.1,0xa9160f27 if j%6 else 0x738c403f)
    trace_edge(-1,KEY,2.4)
    if palette==3 or wind<.3:
        trace_edge(-.97,0xffe5793d,6.2,.04,.92)
        trace_edge(-.93,LIT,3.6,.1,.61)

def back(t):
    # Fill in the deep colour only where the lengths overlap.
    show('M-145 -91 C-177 19 -93 118 -113 166 Q-138 227 -91 320 L130 359 Q210 422 311 244 Q243 62 164 -66Z',KEY)
    # Two small locks caught between the far cheek and the front shoulder.
    lock(t,6,3,(-113,-77,29),(-188,6,-86,87,-112,151,40),(-130,192,-190,197,-175,257,22),(-163,308,-78,302,-91,356,3),wind=.22)
    lock(t,5,2,(-102,58,20),(-78,113,-59,172,-111,225,32),(-147,263,-100,284,-115,315,14),(-127,343,-167,335,-160,315,6),(-158,309,-149,307,-147,315,0),wind=.26)
    a=6*sin(.73*t)
    q=bez(-144,-67,-206,77,-80,73,-184+a,178,-226+a,221,-205+a,272,-190+a,292)
    cutline(q,4.8,KEY)
    with at(-1.7,-1):cutline(q,2.5,0xffffc868)
    lock(t,7,0,(-61,107,34),(-4,151,-44,214,-71,271,33),(-105,338,-39,355,14,361,4),wind=.3)
    # Underneath the streaming mass, spaced reversals break up the silhouette.
    lock(t,1,0,(99,57,66),(175,149,170,279,276,335,84),(345,372,389,330,453,375,42),
         (526,427,444,494,402,445,17),(391,432,398,410,414,412,6),(422,413,424,420,416,425,0))
    lock(t,3,1,(154,156,33),(207,326,493,246,504,354,40),
         (514,447,605,382,565,346,9),(551,334,535,351,547,358,0))
    lock(t,3,0,(136,177,47),(192,332,390,348,330,474,61),
         (299,539,406,569,438,503,16),(450,479,429,456,411,469,5),(401,475,410,484,411,484,0))
    lock(t,4,1,(114,32,74),(122,166,246,237,332,236,60),
         (472,234,410,360,532,324,20),(580,310,628,340,598,385,1))
    # The high wave has space underneath, away from the crown of the first palm.
    lock(t,0,2,(124,-47,39),(222,50,245,114,367,89,40),
         (482,65,520,157,597,108,17),(670,62,578,21,570,68,6),(569,81,583,86,589,75,0))
    lock(t,1,0,(155,20,51),(231,52,260,191,356,149,68),(454,106,493,211,564,191,33),
         (587,185,611,158,596,147,9),(586,139,578,147,581,156,0))
    lock(t,2,1,(146,51,63),(235,215,244,250,392,195,57),
         (514,149,519,274,590,233,29),(645,201,675,235,660,271,9),(646,303,618,288,627,274,0))
    lock(t,8,2,(112,-36,63),(205,-9,201,164,324,129,47),
         (411,104,469,126,516,171,16),(543,198,568,190,582,184,1))
    lock(t,2,1,(137,-39,35),(223,80,144,140,255,206,54),
         (345,260,426,164,489,244,40),(537,305,482,346,453,321,13),(434,305,452,291,460,301,0))
    lock(t,4,0,(139,69,47),(139,192,180,293,297,287,66),(398,282,390,416,473,387,16),
         (504,376,516,406,501,424,7),(490,436,469,430,477,419,0))
    lock(t,5,2,(119,74,25),(172,137,132,229,222,262,33),
         (304,292,357,236,423,293,28),(478,341,421,394,396,364,8),(383,349,404,337,410,354,0))
    lock(t,7,1,(98,85,48),(52,183,182,227,148,313,47),
         (120,384,226,407,286,380,16),(312,367,342,380,335,416,1))
    flyaways(t)
    # A curl of backlit copper along the edge, clear of the lenses.
    q=bez(-135,117,-140,161,-238,198,-196,272)
    cutline(q,8,0xfff29942)
    with at(-2,-2):cutline(q,3.7,SUN)
    q=bez(-132,76,-121,130,-199,170,-208,213)
    cutline(q,2.6,0xffffba62)

def flyaways(t):
    a=18*sin(t*.68-.8);b=15*cos(t*.83+.3)
    for i in range(2):
        q=bez(140,-38,257,-14+6*i,237,113+a,365,47+a+8*i,
              514,-31+a+12*i,488,152+b,611,91+12*i,653,70,633,34,618,36)
        cutline(q,4.8-i*2.4,KEY)
        with at(0,-1.5):cutline(q,1.3,GOLD)
    q=bez(335,184,483,77,551,241+b,627,185+a,702,136+a,738,228+b,695,248+b,
          668,262+b,646,237+b,669,226+b)
    cutline(q,4.4,KEY)
    with at(0,-1.4):cutline(q,1.9,0xffe98a4c)
    q=bez(-147,-44,-182,17,-91,104,-155,158,-216,210,-173,266,-134,280)
    cutline(q,4.5,KEY);cutline(q,1.65,SAND)
    q=bez(185,167,367,262,381,338+a,477,339+b,587,341+b,565,250+a,638,280+a,
          692,301+a,651,362+a,627,341+a)
    cutline(q,4.4,KEY)
    with at(0,-1.6):cutline(q,1.35,SAND)

def temple(t):
    # Comb over the ear. A fine S at the temple echoes the plate.
    lock(t,4,2,(68,-102,38),(85,-44,132,-43,147,-13,30),(189,71,84,143,172,201,25),
         (215,229,299,199,259,149,9),(240,125,210,150,228,166,1),wind=.38)
    lock(t,2,1,(43,-103,28),(70,-52,100,-45,102,-3,14),
         (104,11,90,18,92,29,1),wind=.0)
    cutline('M37 -80 Q92 -56 89 -12 Q89 4 76 23',3.6,BROWN)
    cutline('M62 -73 Q83 -46 115 -48',3.8,FLAME)

def tendril(t):
    a=sin(t*.7-1)
    lock(t,4,1,(170,103,20),(115,211,239,235,207+7*a,318,25),
         (176+4*a,397,322,403,287,464+11*a,10),(262,508+11*a,214,456,257,447,1),wind=.52)
    q=bez(164,160,111,272,266,254,230,327,206,374,284,383,301,435+a*11,321,490+a*11,263,507+a*11,250,479+a*11)
    cutline(q,4.2,KEY)
