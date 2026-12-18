"""Book engineering. Each piece has a ground hinge, a cut profile, a fold and a paper tab."""
from surf import *
from contextlib import contextmanager
BRONZE=0xff81501e
LEAF=0xffebb144
PALE=0xffffe299
class Lens:
 def __init__(self,x=0,y=660,z=0,yaw=0,pitch=9,roll=0,lens=1340):
  self.x=x;self.y=y;self.z=z;self.lens=lens
  self.c=cos(radians(yaw));self.s=sin(radians(yaw))
  self.r=cos(radians(pitch));self.t=sin(radians(pitch))
  self.roll=roll
 def tv(self,x,y,z):
  a=x-self.x;b=y-self.y;c=z-self.z
  h=a*self.s+c*self.c
  return (a*self.c-c*self.s,-b*self.r-h*self.t,h*self.r-b*self.t)
 def at(self,x,y,z):
  a,b,d=self.tv(x,y,z)
  return 960+self.lens*a/d,540+self.lens*b/d,self.lens/d
 @contextmanager
 def plane(self,x,y,z,s=1,fold=90,yaw=0):
  # A homography induced by the 3D origin and two spanning vectors.
  a=radians(yaw);h=radians(fold)
  u=self.tv(x,y,z)
  v=self.tv(x+s*cos(a),y,z+s*sin(a))
  w=self.tv(x+s*sin(a)*cos(h),y-s*sin(h),z-s*cos(a)*cos(h))
  p,r,d=u
  dx,dy,dz=[v[j]-u[j] for j in range(3)]
  sx,sy,sz=[w[j]-u[j] for j in range(3)]
  f=self.lens
  m=sk.Matrix.MakeAll((960*dz+f*dx)/d,(960*sz+f*sx)/d,960+f*p/d,(540*dz+f*dy)/d,(540*sz+f*sy)/d,540+f*r/d,dz/d,sz/d,1)
  with at():A.c.concat(m);yield
 def ground(self):
  return self.plane(0,0,2300,fold=0)
 def start(self):screen(960,540,1,self.roll)
 def contact(self,x,z,w,depth=150,c=0x7227110a):
  with self.ground():
   y=2300-z
   oval(x+9,y,w,depth*.37,c,blur=8)
   poly([(x-w,y),(x+w,y),(x+w+depth*.64,y+depth),(x+depth*.64-w,y+depth)],grad(x,y,x,y+depth,[0x562d1816,0x082d1816]))
def slot(x,y,w,s=1):
 with at(x,y,s):
  poly([(0,0),(w,0),(w-14,41),(20,41)],0xffe6c898)
  line(0,0,w,0,0xff957446,3);line(17,39,w-17,39,C,4)
  for i in range(int(w/18)-1):nib(11+i*18,3,20+i*18,37,1,0xffa08150)
@platecache
def groundart():
 rect(-4800,-3300,9600,5170,I)
 rect(-4780,-3270,9560,5070,grad(-2900,-180,2700,180,[0xffbda377,P,0xffffefd0,0xffd3ac6a,P]))
 # Large linocut bands belonging to the floor. The camera looks almost along their plane.
 # The bookcloth decoration survives the foreshortening of the lowest pass.
 for j in range(-5,6):
  with at(j*910,-788):
   for k in range(3):
    with at(-342,k*241,1.8):
     sprig(-30,0,1.13,0,BRONZE)
     sprig(414,0,1.13,180,BRONZE)
     star(192,0,30,BRONZE,8,.31)
 for j in (-1,1):
  with at(1448*j,1345,j*1.337,0,1.4):
   for n in range(5):
    with at(404*n-857,0,1):
     for k in range(2):flourish(0,81*k,1,BRONZE if k else I)
     star(206,38,27,BRONZE,8,.3)
 gutter(13,-3000,4780,155)
 for j in (-1,1):
  with at(j*1370,821,1,0):
   compass(0,0,275,I,P,LEAF)
 for k in [1040,1061,1108,1710,1730]:
  line(-3650,k,3650,k,BRONZE,3 if k!=1108 else 12)
 for j in range(12):
  x=-2850+j*510
  sprig(x,1157,1.5,0,D)
@platecache
def backdrop(seed):
 # printed bailey at the furthest pop-up plane
 for j in range(8):
  with at(-2600+j*740,0,1.76):
   city(0,0,1.24,I,P,j+seed)
 for j in range(20):
  with at(-2410+j*263,0,1):
   h=219+107*sin(.67*j)
   rect(-36,-h,75,h,I);rect(-27,-h+14,42,h-14,LEAF)
   for l in range(3):rect(-42,-h+l*11,86,6,P)
   rect(-15,-h+52,14,29,I,0,7)
   nib(6,-h,44,-h-49,10,G)
def goldsun(x,y,r,p=0):
 with at(x,y,r/410,p):
  for i in range(112):
   with at(0,0,1,i*360/112):
    h=702+40*cos(2.2*i)+108*(i%3==0)
    nib(0,-417,0,-h,11 if i%3 else 21,LEAF)
    line(0,-429,0,-h+30,0xfffff1ac,2)
  dot(0,0,407,shiny(-198,-315,195,348,p));dot(0,0,393,BRONZE,2.4);dot(0,0,372,C,4)
  for j in range(22):
   yy=90+12*j;dx=sqrt(370*370-yy*yy);nib(-dx,yy,dx,yy,4,BRONZE)
def gild(p,scale=1):
 show(p,shiny(-60,-102,123,-744,scale))
 show(p,I,3)
def tower(h,w,col=I):
 with at(0,0,w/200,0,h/760):
  show('M-104 0 L-78 -700 77 -700 103 0Z',col)
  show('M-104 0 L-78 -700 -19 -698 -25 0Z',shiny(-110,-10,10,-700))
  rect(-108,-710,214,34,LEAF);rect(-109,-718,218,8,I)
  for j in range(5):
   x=-82+j*40
   rect(x-14,-756,29,43,I);rect(x-14,-757,13,41,PALE)
  for k in [664,638,522,498,244,218,87]:
   rect(-84,-k,163,7,PALE)
  for j in range(4):
   rect(-57+33*j,-611,18,64,P,0,9)
  for j in range(4):
   for k in range(5):
    x=-61+j*39;y=-459+k*41
    star(x,y,22,LEAF,4,.54);star(x,y,14,I,4,.54)
  for j in range(9):nib(-4+j*8,-13,5+j*7,-216,2.45,PALE)
def portal(flash=0):
 q='M-601 0L-601 -685 Q-378 -702 -229 -819 Q-111 -918 0 -984 Q111 -918 229 -819 Q378 -702 601 -685 L601 0 353 0 353 -306 Q367 -531 0 -749 Q-367 -531 -353 -306 L-353 0Z'
 with at(15,-7):show(q,BRONZE,17)
 show(q,C,23);show(q,I);show(q,shiny(-580,-85,550,-911,flash),14)
 with at():
  cut(q)
  for j in range(90):
   x=-611+j*14;nib(x,-949,x+211,-391,2,P)
  for j in range(32):
   y=-48-j*25;line(-615,y,610,y,alpha(LEAF,.47),1)
 arch='M-383 0L-383 -306 Q-399 -554 0 -788 Q399 -554 383 -306 L383 0'
 show(arch,LEAF,54);show(arch,BRONZE,31);show(arch,PALE,22);show(arch,I,3)
 show('M-470 -32 L-470 -283 Q-500 -582 0 -873 Q500 -582 470 -283L470 -30',LEAF,14)
 for j in (-1,1):
  with at(0,0,j,0,1):
   for i in range(13):
    th=i/12*pi*.45
    x=415*cos(th);y=-259-476*sin(th)-78*(1-cos(th))
    star(x,y,23,LEAF,4,.45,th);dot(x,y,5,P)
   for i in range(6):
    star(425,-12-i*46,26,G,4,.42)
    dot(425,-12-i*46,5,P)
   with at(544,0):tower(802,197)
   with at(774,0):tower(517,162)
   rect(603,-378,116,378,I)
   for i in range(7):rect(613,-357+i*52,84,28,LEAF)
   with at(291,-706,.79):
    dot(0,0,69,I);dot(0,0,62,LEAF,7);star(0,0,60,PALE,12,.35);dot(0,0,15,I)
 dot(0,-885,63,LEAF);dot(0,-885,58,I);star(0,-885,53,PALE,12,.49);dot(0,-885,20,G)
 for j in range(3):
  a=-704-j*9
  nib(-516,a,-238,a-102,6,C)
  nib(516,a,238,a-102,6,C)
def ridge(x,y,w,h,mode=1,phase=0,flip=False):
 with at(x,y,-w/650 if flip else w/650,0,h/225):
  p='M-335 0 C-208 -36 -154 -67 -69 -153 Q12 -232 81 -212 C175 -175 219 -37 332 0Z'
  with at(0,-6):show(p,C,9)
  show(p,shiny(-288,-86,196,-16,phase) if mode==1 else P);show(p,I,2.5)
  shaded='M-160 -1 C100 -80 -57 -183 76 -212 C190 -163 191 -45 332 0Z'
  show(shaded,I if mode==1 else shiny(-81,-90,307,13,phase))
  with at():
   cut(shaded)
   for i in range(28):show(bez(-163+11*i,2,32+11*i,-37,-38+2*i,-200,91,-200),LEAF if mode else BRONZE,.95 if i%5 else 3)
  show(bez(-280,-6,-101,-43,-45,-223,81,-209),P,3)
  for i in range(12):nib(-160+12*i,-44-i*9,-9+6*i,-129-i*5,1.9,I)
@platecache
def goldenpalm(seed,light):
 # Two registered cuts, the rear one made of metal leaf.
 with at(-5,-5):palm(0,0,1,0,PALE,BRONZE,seed,False)
 palm(0,0,1,0,LEAF if light else I,BRONZE if light else LEAF,seed,False)
 for j in range(8):nib(-24+j*5,-7,21+j*2,-287,1.5,C if light else G)
def stand_palm(cam,x,z,size,side,k,seed=24,lit=False):
 if k<=.01:return
 cam.contact(x,z,size*55,size*97)
 with cam.ground():slot(x-86*size,2300-z,177*size)
 with cam.plane(x,0,z,size,89*k,-side*13):
  with at(0,0,side,5*side,1):goldenpalm(seed,lit)
def village(cam,g,unfold=1,archx=0,sunx=0,palms=True):
 # From farthest to nearest. The sun, skyline, dunes and gate have separate hinges.
 p=.055*g
 A.c.clear(0xfffcdd9d)
 rect(-360,-390,2680,1830,radial(1130,225,1441,[C,0xffffe7a9,0xffcb9043,0xff764730]))
 cam.start()
 with cam.ground():groundart()
 with cam.plane(sunx,0,4550,1,15+75*unfold):
  goldsun(0,-1280,711,p*1.45)
 with cam.plane(0,0,4010,1.4,90*unfold):backdrop(21)
 for j in range(6):
  xx=-2813+j*1150;z=3700-j*43
  with cam.plane(xx,0,z,1,89*min(1,unfold*1.35)):
   ridge(0,0,1574,530 if j%2 else 353,j%2,p,j%3==0)
 if palms:
  for x,z,h,s in [(-1170,3560,2.6,1),(1008,3411,2.37,-1),(1550,3350,2.36,1),(-1456,3360,1.97,-1)]:
   stand_palm(cam,x+archx,z,h,s,unfold,42+x%7,True)
 for j in (-1,1):
  cam.contact(archx+571*j,2940,209,412)
  with cam.ground():slot(archx+571*j-207,2300-2940,406)
 with cam.plane(archx,0,2940,1,91*unfold,6):portal(p)
 # Camera plate tracking follows the central spread, independent of the hinge opening.
 with cam.plane(archx,0,2940,1,90,6):register()
 # Two folding gussets transfer the lintel load into the page.
 for side in [-1,1]:
  with cam.plane(archx+side*596,0,2940,1,90,side*74):
   h=unfold*358
   poly([(0,0),(0,-h),(-226*side,0)],BRONZE)
   poly([(0,0),(-89*side,-h*.41),(-226*side,0)],PALE)
   line(-89*side,-h*.41,-226*side,0,C,5)

 for i in range(6):
  x=archx-2366+i*925;z=2630-i*43
  cam.contact(x,z,391,119)
  with cam.plane(x,0,z,1,86*unfold):
   ridge(0,0,1396,202 if i in (2,3) else 395,1-i%2,p,i%2)
 if palms:
  stand_palm(cam,archx-830,2130,2.2,-1,unfold,49)
  stand_palm(cam,archx+1153,2220,2.37,1,unfold,37)
def glints(q,amount=1,c=C):
 r=rng(230);g=q.g
 for j in range(int(135*amount)):
  z=r.uniform(1,3.6);x=(r.uniform(-60,2080)-g*(z+.7))%2170-125;y=(r.uniform(50,1080)-10*sin(g*.079+j)-.48*g*z)%1280-100
  if j%6==0:
   h=sin(g*.151+j*1.3)
   star(x,y,(5+z*4)*(.74+h*.43),c,4,.21,.12*h)
  else:
   with at(x,y,1,j+g*3):rect(0,0,z*2,z*1.1,LEAF if j%3 else P)
