"""Optical print of the wind along the low dune. The writing is in both editions."""
from letter import *
@lru_cache(2)
def inscription(i):
    title,start,baseline,size=('Under the Sycamore',369,838,111) if i==50 else ('inspired by The Alchemist by Paulo Coelho',383,946,62)
    words=title.split()
    return shape(i,words,[start/30]*len(words),ANCHOR,baseline,size,[])
def spline(knots):
    p=np.asarray([knots[0]]+knots+[knots[-1]],float)
    a,b,c,d=[p[i:len(p)-3+i] for i in range(4)]
    u=np.arange(16)[:,None,None]/16
    return (b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(-a+3*b-3*c+d)))).transpose(1,0,2).reshape(-1,2)
@lru_cache(1)
def handwriting():
    # One continuous hand, with the t bar and i dot picked up in the return.
    a=[(0,0),(9,-10),(22,-30),(34,-32),(39,-24),(34,-29),(23,-27),(14,-16),(13,-4),(20,-1),(30,-8),(41,-32),(34,-9),(39,0),(53,-5)]
    d=[(51,-4),(62,-22),(77,-31),(87,-25),(81,-30),(70,-26),(60,-10),(63,-1),(74,-5),(85,-22),(99,-59),(95,-72),(87,-50),(81,-12),(86,0),(99,-5)]
    it=[(111,-29),(105,-7),(110,-1),(123,-9),(142,-57),(137,-63),(125,-15),(126,-2),(142,-7)]
    # Producer fix (Dec 15): a flat cursive z with no descender, so zzz never reads as ggg.
    z=[(0,-4),(5,-27),(9,-30),(20,-30),(32,-31),(33,-29),(19,-15),(5,-2),(6,-1),(19,-2),(33,-2),(45,-6)]
    p=a+d+it+[(143+x,y) for x,y in a[1:]]
    for j in range(3):p.extend((196+j*45+x,y) for x,y in z[1:])
    p.extend([(363,-13),(397,-16)])
    return spline(p)
def sign(im,f,record):
    # Producer fix (Dec 15): the finished name holds still and clean ~1.1 s (496-530) before it sinks into the line.
    t=smooth((f-458)/38);sink=smooth((f-531)/27);fd=min(f,496)
    path=handwriting()*1.73+[121,922]
    # The foot of the moving dream filament is sampled on the clean plate.
    s=1920//im.shape[1]
    a=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA).astype('f')
    y=np.arange(196,269);strip=a[y,70:429]
    score=strip[:,:,2]-.71*strip[:,:,0]+.31*strip[:,:,1]
    xs=(score.argmax(1)+70)*4.
    centre=float(np.median(xs[-17:]))
    if not 370<centre<1480:centre=float(np.interp(f,[458,490,530,559],[490,835,769,758]))
    def line(x):return 966-73*np.sin(.004*(x-127))+.00032*(x-525)**2
    path[:,1]+= .07*(fd-490)-.029*(path[:,0]-120)
    q=path.copy();q[:,1]+=sink*(line(q[:,0])-q[:,1])
    p=q[:max(2,int(len(q)*t))]
    lead=spline([(centre,1036),(centre-54,997),(max(92,centre-257),1016),(166,999),(111,975),tuple(p[0])])
    tip=spline([tuple(p[-1]),(p[-1,0]+65,p[-1,1]-7),(centre+111,1008),(centre,1036)])
    plate=np.zeros((420,1920),np.uint8)
    def stroke(seg,k):
        pts=np.int32(np.round(seg-[0,640]))
        cv2.polylines(plate,[pts],False,255,k,cv2.LINE_AA)
    stroke(lead,4);stroke(p,7)
    if t>=.99:stroke(tip,3)
    if f>=494:
        stroke(np.array([[306,834],[309,829]]),10)
        stroke(np.array([[317,867],[399,858]]),6)
    strength=smooth((f-458)/9)*(1-sink)
    # Reflected light along the flank, a hot filament and the setting grains.
    halo=cv2.GaussianBlur(plate,(51,51),10.).astype('f')
    r=plate[:,:,None]*np.array([.61,.91,1.08])+halo[:,:,None]*[.32,1.24,2.84]
    target=im[640//s:1060//s]
    if s>1:r=cv2.resize(r,(target.shape[1],target.shape[0]),interpolation=3)
    target[:]=np.clip(target+r*strength,0,255)
    xx,yy=path.T
    record.append([52,60,[[0,int(xx.min()-6),int(yy.min()-6),int(xx.max()+6),int(yy.max()+6)]]])
def intro(im,f):
    records=[]
    if 315<=f<=465:
        for i,end in [(50,455),(51,465)]:
            g,h=inscription(i)
            q=trace(im,f,g,h,i,end,True)
            if q:records.append(q)
    if 458<f<559:sign(im,f,records)
    return records
