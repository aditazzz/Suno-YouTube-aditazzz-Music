"""Scored roof turning into a boat. The keel and eaves share a hinge."""
from surf import *
def sail(h,j):
 # Fold lines and the hooked end of a paper prow.
 with at(0,0,j,0,1):
  p=poly([(0,0),(279,-26),(369,-158),(0,-69)],grad(0,-139,0,-3,[C,0xffd8d1b9]))
  show(p,I,3)
  q=poly([(0,-69),(369,-158),(171,-75),(219,-22)],P)
  show(q,I,2)
  nib(1,-59,296,-127,4.2,N)
  nib(210,-29,336,-121,1.45,N)
  for l in range(8):nib(29+8*l,-36,64+13*l,-57-l*2,1.3,N)
def score(u,b):
 # Registered roof and side elevations.
 h=1-ease(u,0,.6)
 if h>0:
  # The sketched plan buckles into two triangular pockets.
  with at(0,0,1,0,h):
   q=poly([(-363,0),(-363,-302),(0,-488),(363,-302),(363,0)],alpha(N,.85*b))
   if b>.54:
    with at(0,0,1,0,op=ease(b,.54,.92)):
     for j in range(2):
      z=24+9*j
      show('M-354 -298L0 -473 355 -298',P,1.6)
      line(-331,-294+8*j,329,-294+8*j,P,2)
     for j in range(37):
      x=-352+j*19.6
      nib(x,-300,x+51,-301-(-abs(352-17*j)+395)*.255,1.9,P)
     rect(-51,-171,102,169,P,3)
     rect(-42,-162,84,162,P,1.4)
     dot(26,-74,5,P)
     for sign in [-1,1]:
      with at(0,0,sign,0,1):
       rect(121,-209,148,103,P,3)
       rect(129,-201,132,87,P,1.1)
       line(195,-206,195,-106,P,2.4)
       line(121,-158,269,-158,P,2.4)
       for i in range(19):nib(288+i*3.7,-18,293+i*3.7,-284,1.75,P)
       for i in range(12):nib(80+25*i,-8,82+25*i,-19,1.83,P)
       line(0,-306,0,-468,P,1.8)
       line(324,28,358,28,P,1.6)
     # Crossed braces in the roof, the first suggestion of sails.
     for j in (-1,1):
      line(0,-448,j*270,-314,P,2.3)
      line(0,-306,j*155,-396,P,1.8)
   trace('M-362 0L-362 -310 0 -493 362 -310 362 0 -362 0',b,P,5)
   trace('M-395 -303L0 -513 395 -303',seg(b,.35,.91),P,3)
   for j in [-1,1]:
    with at(0,0,j,0,1):
     show(quad(370,0,380,-18,394,-16),P,1.9)
     line(376,0,414,0,P,1.3)
 if u<=0:return
 # The ridge becomes the centreline. Both pocket interiors show between the folds.
 z=ease(u,.03,.94)
 with at(0,0,.988-.204*z,0,1):
  hh=168+149*ease(u,.44,1)
  for sign in [1,-1]:
   with at(0,0,sign,0,1):
    x=369-44*z
    tr=[(0,-38*z),(x,-55*z),(0,-hh)]
    with at(0,0,1,0,max(.01,ease(u,.13,.73))):
     poly(tr,P);poly(tr,I,3)
     show(quad(21,-124,102,-111,274,-73),I,1.6)
     for i in range(7):nib(6+i*2,-287+i*6,6+i*2,-85,1.3,I)
     nib(28,-151,251,-76,2.2,I)
     if sign==1:star(70,-172,27,N,5,.47)
    with at(0,0,1,0,max(.035,ease(u,.03,.84))):sail(u,1)
def weather(q):
 from chart import night,moon,globe,pale,sidereal,nightred
 f,t,u=q.f,q.t,q.u
 night(q,-3+3*ease(u,0,.36),.923+.061*ease(u,0,.33)+.003*q.k,929+87*ease(u,0,.33),501+6*sin(pi*u))
 with at(950,532,.92,16*u):A.c.translate(-960,-540);globe()
 build=word(19,2);rain=word(19,-1);tap=closest(rain-4)
 start=closest(word(19,7),beats30)
 z=bounce(t-closest(word(19,4),beats30),10)
 if z>0:
  with at(1241,161,z,2.2-5*u):
   cloud='M-156 43C-230 32 -177 -54 -124 -46C-133 -116 5 -108 17 -61C70 -98 119 -72 117 -26C188 -35 216 54 135 50Z'
   show(cloud,N);show(cloud,P,3)
   text('maybe',-3,15,104,P,'i')
   for j in range(3):nib(-97+j*6,63,-115+j*19,76+j*6,1.5,P)
 # Hinge timing, then the snap and paper trajectory.
 b=ease(f,build-9,closest(word(19,4),beats30))
 fold=seg(f,tap,tap+18)
 launch=seg(f,tap+13,q.b)
 xx=1098+1066*launch**1.38;yy=823-47*fold-104*launch-186*sin(launch*pi*.87)
 with at(xx,yy,1+.077*sin(pi*fold),-11*sin(pi*fold)-16*sin(pi*launch)+7*launch):
  score(fold,b)
 if launch:
  for j in range(5):
   x1=xx-197-j*32; y1=yy-77-j*19
   nib(x1-317*launch,y1+66,x1,y1,3.4,pale)
 # As the lead flicks through the paper hinge, the near hand comes up into the wind.
 x=499;y=824;z=1.217
 k=ease(f,tap-16,tap);arc=sin(pi*seg(f,tap+6,tap+27))
 yaw=-93-20.6*k-16*arc+11*launch
 h=(87,-222-15*arc)
 up=48*arc
 tx=x+z*(h[0]-(h[1]+up/z)/tan(radians(yaw)))
 with live():
  redline(bez(-196,922,80,915,324,828,tx,y-up),1,12,nightred)
  if 0<=f-tap<18:
   for i in range(7):
    a=i*.67+.6
    di=seg(f,tap,tap+18)
    nib(tx+46*cos(a),y-up-49*sin(a),tx+(57+68*di)*cos(a),y-up-(73+69*di)*sin(a),4.7,P)
  with keyline(156,117,837,901,4):
   pencil_tip(tx,y-up,yaw,z)
   fatima(f,x,y,z,lean=6+18*k-34*arc,look=.98-.7*ease(f,rain+8,q.b),tilt=5-17*arc,bend=17*k*(1-arc),targets=[h,(-57-44*arc,-200-51*arc)],held=None,grips=[True,False],flow=.2+.5*launch)
