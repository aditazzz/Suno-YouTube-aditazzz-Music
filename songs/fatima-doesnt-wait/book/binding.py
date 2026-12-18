"""The last distance is not on the map."""
from volume import *
from popstage import portal,goldenpalm,backdrop,ridge,PALE,LEAF,goldsun,glints,BRONZE,slot
from breakers import lens_type
from functools import lru_cache
def sunlight():
 # Daylight through an old casement rakes across the desk.
 rect(2078,-659,2215,1727,radial(3468,-15,1514,[0xfffff7d0,0x9affcf74,0x14ffd695,0x00ffefd4]))
 with at(2903,4,1,-5):
  A.c.skew(-.574,0)
  for i in range(4):
   for j in range(3):rect(311*i,482*j-119,281,435,alpha(0xffffe6ac,.28),0,7,13)
 with at(2814,-347,1,3.4):
  rect(-94,0,1933,609,alpha(I,.36),0,8,27)
  rect(-74,0,1755,566,grad(0,0,21,560,[I,BRONZE,I]))
  for i in range(4):
   rect(i*348,0,365,496,grad(0,0,0,501,[0xffffd580,C,0xfff3cea8]))
   rect(i*348-11,0,42,535,grad(-11+348*i,0,348*i+26,0,[0xffa77748,I,0xfff2d4a9]))
   line(i*348,0,i*348,497,0xffcb9d57,1.9)
  rect(-37,518,1799,67,grad(0,496,0,569,[BRONZE,0xffffce83,P,0xff86613c]))
  for i in range(4):nib(-19,521+i*13,1644,521+i*13,2.6,I)
def brass():
 # ornamental base, raised fluting and the reflection in the upper ring
 with at(2127,434,1.08):
  oval(-47,91,357,280,alpha(0xff130f15,.72),blur=39)
  oval(-33,36,328,269,alpha(0xff170d08,.51),blur=9)
  for z,r in [(19,281),(13,278),(7,267),(-6,260),(-17,254),(-33,232)]:
   oval(0,z,r,r*.69,grad(-r,z-r*.44,r,z+r*.64,[0xff322428,0xff896036,0xfff3bd66,0xff432b21,0xff99753c,0xff211924]))
   oval(0,z-4,r-3,r*.69-2,0xff331e19,3)
   arc(0,z-3,r-4,r*.69-4,53,177,PALE,2)
  with at(0,-33,1,0,.69):
   dot(0,0,226,radial(46,-27,275,[0xff1f1718,0xffa4753a,0xff392929]))
   for i in range(52):
    with at(0,0,1,i*360/52):
     show('M-2 133 Q39 227 0 211 Q-29 221 -2 133Z',0xff261e1f)
     show('M-3 140 Q-7 173 2 201Q-11 185 -3 145Z',G)
     line(0,206,0,210,PALE,3)
   for r in [123,129,207,215]:dot(0,0,r,LEAF,2)
  oval(0,-86,132,99,shiny(-114,-167,126,1))
  oval(0,-102,122,79,I)
  shape='M-53 -652L53 -652 54 -222Q53 -154 103 -134Q105 -26 0 -32Q-102 -25 -107 -124Q-54 -165 -54 -242Z'
  show(shape,grad(-94,0,93,0,[I,0xff3d2833,0xffb08238,0xff765028,0xffffe08a,0xffd79d4d,0xff2c1d1d]))
  for i in range(7):nib(-36+13*i,-546,-36+13*i,-136,3.55,BRONZE if i%2 else LEAF)
  for y,r in [(-214,63),(-238,69),(-248,71),(-444,77),(-467,69),(-491,74)]:
   oval(0,y,r,r*.43,shiny(-r,y,r,y));arc(0,y,r-3,r*.4,.1,179,PALE,2)
def flatten(q):
 v=1-ease(q.t,q.a,closest(word(42)-83,beats30))
 volume()
 # tabs return to scores in the page as the light beyond the table comes into view
 for j in range(4):
  l=322+j*328;slot(l-72,711,237)
  with at(l,773,.53):flourish(0,0,1.03)
 with at(991,632,.375,0,.265+.238*v):
  A.c.skew(-.39*(1-v),0)
  goldsun(471,-924,381,q.g*.28)
  with at(0,-168,.671):
   clip(-2808,-1262,5535,1329);backdrop(7)
  portal(.09*q.g)
 for i in range(3):
  x=607+342*i
  with at(x,719,.41,0,.135+.293*v):ridge(0,0,1311,279,i%2,.045*q.g,i==0)
 for j in [-1,1]:
  with at(940+j*505,698,j*.99,0,.425+.641*v):
   A.c.skew(.29*(1-v),0);goldenpalm(37+j,j==1)
 for i in range(2):
  for j in range(3):nib(273+743*i,898+j*6,906+743*i,895+j*6,1.6,I)
  with at(589+743*i,903,.881):
   rect(-203,-14,407,26,P)
   flourish(0,0,.87)
def roll(q):
 t=q.t;g=q.g;u=q.u;f=q.f
 xpos=1188+1750*u
 screen(xpos,542+32*sin(pi*u),.908+.221*u+.006*q.hit,6-12*u)
 desk()
 sunlight()
 flatten(q)
 brass()
 from foreedge import path0,tangent,rail,after_her,LANDING
 x=LANDING+(3628-LANDING)*u
 y=path0(x)
 z=.833+.082*u
 a=tangent(x)
 rail(q,x,y,a,z)
 after_her(1507+1686*u,u)
 with live():
  with keyline(x-412,y-474,883,712,5.5):
   rider(q,x,y,a,z,pi*kclock(f),bend=11,lean=7,pocket=True)
 deskshine(2880,272,1475,.18)
 glints(q,.53)
def cloth(x,y,w,h,c):
 rect(x,y,w,h,c,0,8)
 with at():
  clip(x,y,w,h)
  for i in range(int(h//3)):line(x,y+i*3,x+w,y+i*3,alpha(P,.047 if i%2 else .02),1.3)
  for i in range(int(w//3)):line(x+i*3,y,x+i*3,y+h,alpha(I,.21 if i%2 else .31),1.5)
@platecache
def coverface():
 # A navy bookcloth case. A blind impression under every line of brass foil.
 cloth(-6,59,801,951,grad(-9,0,781,0,[0xff0b1622,N,0xff334352,I,0xff212e3c,I],[0,.023,.057,.094,.53,1]))
 for i in range(5):line(18+i*5,68,18+i*5,1001,alpha(C,.19 if i%2 else .06),2)
 line(66,60,66,1008,0xff0e192c,10)
 line(71,64,71,1009,0xff444353,2)
 for y in [102,138,918,966]:
  for k in range(3):nib(-1,y+k*5,56,y+k*5,3,G)
 with at(416,535):
  cartouche(-317,-423,634,846,LEAF,.916)
  rect(-289,-396,578,792,G,1.24)
  for j in [-1,1]:
   with at(0,j*361,1,0,j):
    for s in [-1,1]:
     with at(235*s,0,-s,0,-1):
      sprig(4,9,1.28,6,LEAF)
    star(0,-25,19,LEAF)
  # Title stamped twice, a millimetre out of register. It catches the lamp.
  for s,y,z in [('A GREAT',-166,144),('STORY',-33,171)]:
   text(s,2,y+4,z,0xff070d1a,'b','c',551,14,weight=3.5)
   text(s,0,y-2,z,grad(0,y-98,0,y,[0xffffe494,0xfffff6cd,0xffffcd60]),'b','c',551,14,weight=2.05)
  for i in range(7):
   x=-177+i*59
   star(x,-315-15*cos(i*1.05),6+(i%4)*3,G,4,.24,.25)
  # Corner vegetation and dunes engraved directly in the foil.
  with at():
   clip(-279,159,558,160)
   sun(-15,233,65,LEAF,I)
   dune(147,323,624,105,LEAF,I,1,True)
   dune(-84,334,557,153,LEAF,I)
   palm(-171,322,.44,9,LEAF,I,seed=49,detail=False)
   palm(214,322,.34,-15,LEAF,I,seed=34,detail=False)
  nib(-226,324,237,324,2.9,G)
  # Red pencil on a tipped-in slip, exactly where the subtitle would have been.
  with at(5,96,1.18,-2):
   rect(-222,-59,446,108,alpha(I,.62),0,2,3)
   poly([(-222,-61),(211,-65),(219,-58),(217,38),(-224,42)],P)
   hand('corrected',-2,23,125,1,0,421)
  redline('M-25 33L-5 -6 22 37',1,10)
def endpaper(x,y,w,h):
 rect(x,y,w,h,grad(x,y,x+w,y,[0xffbdad97,P,C,0xfff3dfbb],[0,.09,.56,1]))
@lru_cache(1)
def handwriting():
 # Compute pressure samples at the right edge of the Caveat word.
 sz=122
 p,v=letters('Maktub','w')
 w=int(v*sz/1000)
 s=sk.Surface(w+30,221)
 c=s.getCanvas();c.clear(0);c.translate(0,160);c.scale(sz/1000,sz/1000)
 c.drawPath(p,paint(I))
 mask=s.makeImageSnapshot().toarray()[:,:,3]
 z=[]
 for i in range(w):
  v=np.nonzero(mask[:,i]>0)[0]
  z.append(int(np.percentile(v,53))-160 if v.size else z[-1] if z else -8)
 return w,z
def lastpage(q):
 f=q.f;t=q.t;hold=st['Maktub'];start=hold['a'];beat=hold['b'];speak=word(42)
 z=0 if q.key=='Binding' else 1
 if not z:
  q.offset=(0,0)
  shut=1;zoom=1
 else:
  shut=seg(t,beat+11,byname['Binding']['a']-1)
  zoom=1+1.19*(1-ease(shut,0,.87))
  if shut>=1:q.offset=(0,0)
 angle=-.74+2.12*ease(shut,0,1)
 screen(972,542,zoom,angle)
 desk()
 # Shaded block of present and past leaves, visible at the fore-edge.
 leaves(578,74,782,908)
 endpaper(578,74,779,905)
 for j in range(8):line(1358-j*.63,76,1357-j*.63,974,alpha(I,.09),1.16)
 gutter(576,71,908,56)
 if shut<.71:
  # A receding ornamental double rule.
  line(634,193,1294,193,I,1.9);line(634,199,1294,199,I,1)
  flourish(964,819,.69)
  with at(970,490):
   phrase='And Fatima waited.'
   sz=82
   w=length(phrase,sz)
   text(phrase,0,0,sz,I)
   a=length('And Fatima ',sz)-.5*w
   b=.5*w-length('.',sz)
   x0=a-6; y0=-13
   dx=b-x0+9
   with live():
    mark=seg(f,start+1,speak+1)
    redline(quad(x0,y0,x0+dx*.43,-17,x0+dx,-24),mark,8.8)
    sp=seg(f,speak+2,speak+7)
    wd,j=handwriting()
    if sp:
     with at(-wd/2+32,135,1,-6):
      hand('Maktub',0,0,122,sp,0,None,'l')
    phase=seg(f,speak+1,speak+3)
    dotx=wd*.5+47;doty=130-wd*.103
    if f>=beat:dot(dotx,doty,9.3,R)
    if f<beat+8:
     if f<=speak+1:
      xx=x0+dx*mark
      yy=y0-11*mark-158*(1-ease(f,start-1,start+1))
     elif f<=speak+7:
      xx=mix(x0+dx,32-wd/2+sp*wd,phase)
      yy=mix(-24,135-sp*wd*.106+j[min(wd-1,round(wd*sp))],phase)
     else:
      xx=dotx+599*ease(f,beat,beat+7);yy=doty-15*(1-ease(f,beat-5,beat))-372*ease(f,beat,beat+6)
     pencil_tip(xx,yy,-31+2.1*sin(.51*f),1.32)
 if shut>0:
  k=ease(shut,0,1)
  th=pi*(1-k)
  v=cos(th);tau0=sin(th)
  d=tau0/1784
  # Perspective from the hinge. At lift, the edge describes a real semicircle.
  with at(578,540):
   veil=ease(k,.25,.85)
   if veil:
    rect(0,-473,782,953,alpha(I,.47*(1-ease(k,.68,1))*veil))
   if k>.68:
    # Only the exposed end of the bookmark is seen between boards.
    elapsed=f-byname['Binding']['a']
    shift=0 if elapsed<=0 else (8.2*(1-exp(-elapsed*.28)*cos(elapsed*.65)) if elapsed<14 else 8.2)
    with at(691+shift,207+.36*shift,1,-8-.075*shift):
     rect(-276,-4,624,37,alpha(I,.61),0,8,5)
     pencil(0,0,0,1.614)
   if abs(v)>.001:
    mat=sk.Matrix.MakeAll(v+393*d,0,0,0,1,0,-d,0,1)
    A.c.concat(mat)
    with at(0,-540):
     if v<0:
      endpaper(-2,63,788,944)
      rect(31,101,705,871,alpha(I,.26),2)
     else:coverface()
 if shut>=.01:
  deskshine(1016,129,1339,.13*shut)
def end(q):
 if q.key=='Desk':roll(q)
 else:lastpage(q)
