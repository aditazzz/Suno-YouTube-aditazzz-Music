"""The same oasis from the air. Separate paths arrive together on one word."""
from popstage import *
def footprint(x,y,a,side):
 with at(x,y,side,a,1):
  show('M-7 -3Q-14 -6 -13 -24Q-10 -38 2 -37Q17 -35 12 -16L8 -1Z')
  show('M-8 4L9 6 8 13Q-2 23 -9 13Z')
  for j in range(4):line(-10,-23+j*5,7,-30+j*5,P,1.7)
  line(-8,7,7,9,P,.9)
@platecache
def atlas2():
 # The sunward and seaward routes from one small oasis.
 rect(-1260,-860,4892,2978,grad(-270,170,2240,1050,[0xffcfad7d,P,C,P,PALE]))
 # The woven golden edge shows when she banks away from the fold.
 for j in range(2):
  with at(938,531,1,180*j):
   rect(-1814,-1310,3363,633,I)
   for i in range(6):
    rect(-1820,-733+i*10,3640,6,LEAF if i%2 else D)
   for i in range(24):
    x=i*142-1680
    star(x,-795,65,LEAF,12,.43);star(x,-795,48,P,12,.44);star(x,-795,34,I,12,.44)
 # An old-fashioned engraved rhumb rose, pale through the open centre.
 with at(805,536):
  col=0xffc99849
  for j in range(32):
   with at(0,0,1,j*11.25):
    nib(0,-246,0,-1126,2.1 if j%4 else 4,alpha(col,.66))
    if j%2==0:
     show('M0 -898Q-2 -444 -54 -231Q-21 -209 0 -208Z',alpha(col,.137))
     show('M-54 -231L0 -898 54 -231',alpha(col,.41),1.4)
  for r in [204,213,228,243,269,462,470,781]:
   dot(0,0,r,alpha(col,.63),3 if r in (204,243,470) else 1.6)
  for k in range(128):
   with at(0,0,1,360*k/128):
    line(0,-243,0,-(216 if k%4==0 else 233),col,1.8)
 with at(805,537,1.39):
  # Compass cut into foil away from the two paths.
  compass(0,0,119,I,PALE,LEAF,False)
 for x in (312,1004,1701):
  rect(x-72,-488,153,1991,grad(x-72,0,x+81,0,[alpha(I,0),alpha(I,.193),alpha(C,.172),alpha(C,0)],[0,.48,.51,1]))
  line(x,-488,x,1486,alpha(I,.44),1.2)
 for j in range(3):rect(-262+j*9,-105+j*9,2530-18*j,1320-j*18,BRONZE,4 if j==0 else 1.7)
 for j in range(9):
  x=116+j*310
  y=96+63*sin(j*2.15)
  with at(x,y,.85):
   dune(0,0,493,101,D,PALE,0,j%2)
   dune(102,46,371,71,I,PALE,0,1-j%2)
 with at(1299,338,.91):city(-265,-34,.86,I,PALE,31)
 with at(318,558,.51):
  sun(36,-149,94,D,PALE)
  well(-19,0,.91)
  palm(-158,-8,.57,7,detail=False);palm(145,-6,.77,-5,detail=False)
  oval(-16,3,188,29,D,3)
 # A little isthmus in the lower corner.
 for i in range(13):
  x=23+17*i
  show(bez(-350,647+i*19,-11,653+i*17,-17,811+i*4,x,884+i*6,73+i*21,935+i*4,384,1035+i*12,468,1349),D if i else I,2 if i else 5)
 for i in range(4):
  palm(93+46*i,825+i*15,.38+.067*i,i*8-5,I,PALE,13+i,False)
 with at(151,197,.75):city(-228,0,.86,I,PALE,9)
 for j in range(20):
  y=1054+10*j
  show(bez(-263,y,313,y-128,785,y+132,1358,y-31,1875,y-174,2145,y+178,2547,y-241),D if j%4 else I,1.4 if j%4 else 2.6)

 for j in range(8):
  show(bez(287,1035+j*9,563,889+j*9,793,1155+j*9,1103,1053+j*9,1386,954+j*9,1611,1167+j*9,2397,739+j*9),D if j%2 else I,2.1 if j<2 else 1.5)
 for j in range(3):
  x=1556+j*69
  palm(x,888+j*18,.515+.015*j,j*12-12,I,PALE,23+j,False)
 for j in range(22):
  star(1973+138*sin(j*23),393+203*cos(j*.77),5+j%8,D)
 city(1773,1083,.82,I,PALE,47)
routeR=bez(331,574,621,873,816,931,1138,764,1361,647,1551,483,1726,483,2032,483,2150,186,2498,204)
routeB=bez(415,495,501,388,653,165,881,280,1089,385,1102,518,1381,496,1501,485,1607,454,1726,483,1972,555,2056,711,2333,727)
def travel(p,t):
 m=sk.PathMeasure(p,False)
 pt,d=m.getPosTan(m.getLength()*sat(t))
 return pt.x(),pt.y(),degrees(atan2(d.y(),d.x()))
def where(p,x):
 m=sk.PathMeasure(p,False);lo=0;hi=1
 for _ in range(28):
  t=(lo+hi)*.5;pt,_=m.getPosTan(m.getLength()*t)
  if pt.x()<x:lo=t
  else:hi=t
 return hi
firstR=where(routeR,1726);firstB=where(routeB,1726)
def approach(f,a,cross,b,n):
 # Advance continuously through the snare, so neither line sees the join.
 return mix(0,n,seg(f,a,cross))+(1-n)*seg(f,cross,b)
def top(q):
 f=q.f;t=q.t;g=q.g;u=q.u
 a=byname['Prints']['a'];b=byname['X']['b'];start=word(39,0);cross=word(40,5)
 v=seg(t,a,b)
 # Skim the well, rise to see the two diverging trails, bank over the compass.
 if t<beats30[420]:
  rr=seg(t,a,beats30[420])
  z=2.13-.82*ease(t,a,beats30[415])-.043*rr
  cx=429+525*rr;cy=566+25*rr-25*sin(pi*rr)
  rot=-15.4+14.9*rr+8*cos(4.6*rr)
 else:
  rr=seg(t,beats30[420],cross)
  away=seg(t,cross,b)
  z=1.807-.986*smooth(rr)+.341*away**2
  cx=1249-127*rr+306*away**1.72
  cy=556-47*rr-32*away
  rot=12.6-19.7*rr+15.7*away
 screen(cx,cy,z,rot)
 atlas2()
 # Directional reflection of the upper lamp on the raised golden compass.
 with at(805,537,1,17+155*v):
  cut(sk.Path().addCircle(0,0,192))
  rect(-189,-187,376,396,grad(-209,-110,208,97,[0x00fff3ad,0x04fff3ad,0xacffffda,0x05fff7a3,0x00fff7a3],[0,.18+.43*v,.24+.43*v,.33+.43*v,1]))
 m=sk.PathMeasure(routeB,False)
 ht=approach(t,start-6,cross,b,firstB)
 step=m.getLength()*firstB/32
 n=min(46,int(m.getLength()*ht/step+1e-5))
 for j in range(n):
  l=(j+1)*step-12;v,d=m.getPosTan(l);side=(-1)**j
  ox=v.x()-side*16*d.y();oy=v.y()+side*16*d.x()
  with at(ox,oy,1.13+.12*exp(-max(0,n-j-1)*2)):
   footprint(0,0,degrees(atan2(d.y(),d.x()))+90,side)
 if n:
  tl=n*step
  for j in range(int((m.getLength()-tl)/47)):
   bit=sk.Path();m.getSegment(tl+j*47,tl+j*47+26,bit,True);show(bit,alpha(I,.44),4.6)
 with live():
  d=approach(f,start-2,cross,b,firstR)
  trace(routeR,d,P,25);redline(routeR,d,15)
  xx,yy,ang=travel(routeR,d)
  if .012<d<1:
   with at(xx,yy,1,ang):
    oval(142,9,103,28,alpha(I,.28),blur=13)
    pencil_tip(-3,0,-5,.60)
    # The foreshortened soles straddle the balance point.
    with at(123,-11,1,-5):
     for side in (-1,1):
      with at(58*side,0,.56,90-13*side):
       rect(-24,-14,65,28,P,0,13);rect(-24,-14,65,28,I,2,13)
       for k in range(4):line(8+k*4,-10,9+k*4,9,I,1.75)
       dot(-6,0,13,I)
     for side in (-1,1):line(5,0,54*side,0,I,26)

    # Overhead view of the top of the coat, outstretched palms, flying hem.
    with at(97,-8,.62,-3):
     art('M-54 -49L63 -25Q110 -18 116 24L-58 36 -9 4Z',C,I,3)
     for j in (-1,1):
      line(42,0,13,j*79,I,18);line(42,0,13,j*79,C,13);handpose(13,j*79,j*90,False)
     with at(68,-3,.92,84+6*sin(.12*t)):locks(.42,.7,t)
     dot(70,0,39,R);arc(71,0,36,36,-121,223,I,2)
     for j in range(5):nib(40+j*7,-21,51+j*7,21,2)
     from couture import puff
     with at(66,-1):puff()
     dot(99,-19,12,I);dot(99,16,12,I)
 if f>=cross:
  k=bounce(f-cross+2.25,17)
  with at(1726,483,k*1.12,8):
   dot(0,0,63,C);dot(0,0,54,I,3)
   for j in range(2):
    with at(0,0,1,90*j):line(-32,-32,32,32,BRONZE,21);line(-32,-32,32,32,shiny(-28,-28,30,32,t*.19),15)
   for j in range(11):
    with at(0,0,1,j*360/11):nib(0,73,1,101+18*sin(t*.221+j),8,G)
