"""Three folded impressions. The shore, the tower and the open window."""
from popstage import *
@platecache
def waiting(house):
 # The edges are die cut. Narrow tabs hold the chambers in their correct planes.
 shape=['M-220 0L-220 -452 Q-185 -502 -81 -465 Q17 -556 112 -464 Q192 -493 220 -424L220 0Z',
 'M-217 0L-217 -418 -185 -418 -185 -488 -127 -488 -127 -447 -81 -447 -81 -488 -26 -488 -26 -447 29 -447 29 -488 87 -488 87 -447 143 -447 143 -488 199 -488 199 -418 221 -418 221 0Z',
 'M-217 0L-217 -299 Q-217 -454 0 -533 Q217 -454 217 -299L217 0Z'][house]
 show(shape,BRONZE,28);show(shape,C,24);show(shape,LEAF,12);show(shape,I)
 with at():
  cut(shape)
  if house==0:
   rect(-179,-407,358,377,PALE)
   sun(66,-316,51,I,C)
   for j in range(13):
    for k in range(6):
     x=-219+75*k;y=-156+13*j
     show(bez(x,y,x+25,y,x+42,y-7,x+48,y-21,x+48,y-6,x+55,y,x+77,y),I,4)
   nib(-181,-161,-155,-334,17,I)
   show('M-154 -334 Q-108 -305 -142 -297 Q-119 -314 -154 -319Z',I)
   line(-178,-163,171,-163,I,3)
  if house==1:
   rect(-170,-390,349,355,PALE)
   for j in range(12):nib(-180,-384+j*6,157-j*7,-381+j*6,1.4)
   tower(0,0) if False else None
   with at(113,-19):tower(284,93,I)
   city(-147,0,.57,I,P,34)
  if house==2:
   show('M-171 -25L-171 -262 Q-171 -392 0 -471 Q171 -392 171 -262L171 -25Z',P)
   with at(-7,-40,1.11):dune(41,0,391,148,BRONZE,P)
   for s in [1,-1]:
    for i in range(2):
     line(s*(122+31*i),-335,s*(122+31*i),-34,I,11)
     line(s*173,-271+i*174,s*91,-271+i*174,I,8)
    star(105*s,-271,35,G,5,.4)
  for side in [-1,1]:
   with at(177*side,-18,-side,0,-1):corner(LEAF)
  for i in range(3):rect(-228,-15-i*6,459,4,PALE)
def ribbon(x,y,a,z,n):
 with at(x,y,z,a):
  if n==1:pencil(0,10,0,.9)
  else:
   q='M221 0 L208 22 -202 22 -161 10 -213 0Z'
   show(q,P,7);show(q,shiny(-197,10,197,14) if n==2 else N)
   for i in range(2):line(-165,5+i*11,210,5+i*11,PALE,2)
   for i in range(18):star(-137+i*19,10,4,I if n==2 else PALE)
def sister(n,x,y,z,a,fly,f,take=0,pause=0,flight=False):
 # wrists, elbows and shoes attach independently of the flying paper sleeve.
 with at(x,y,z,a):
  hop=sin(pi*fly)
  roll=sin(.138*f+n)
  waist=(6+fly*9,-168+fly*(19+10*roll))
  if flight:waist=([4,-7,2][n],[-167,-183,-171][n]+5*roll)
  sx=waist[0]+7+11*roll*fly;sy=waist[1]-91
  if flight:sx+=[3,-14,16][n]
  flow=fly*(1+.17*roll)
  # Each supporting rider owns her seams. Before she steps out the ink
  # stays fixed. On the road f is the print clock, including every stop.
  A.drape=(.2+.8*fly,f if fly else 0)
  h0=waist[0];v0=waist[1];c=[I,G,P][n]
  for j in [-1,1]:
   xx=28*j+fly*42*j
   yy=-51*hop if j==1 else -9*hop
   trouser((waist[0]+j*9,waist[1]+1),(xx,yy),j*7*hop if j==1 else 0,j,j<0)
   hx=sx+j*(40+66*fly)
   hy=sy+102-76*fly-42*j*hop+j*16*roll*fly
   if flight:
    if n==0:
     hx=sx+j*117;hy=sy+34-j*22+5*roll
    elif n==1:
     hx=sx+j*(91+4*roll);hy=sy-81-j*18+8*roll
    elif j<0:
     hx=sx-112;hy=sy+50+7*roll
    else:
     a0=radians(6*roll*flow)
     hx=sx+43*cos(a0)+21*sin(a0)
     hy=sy-40+43*sin(a0)-21*cos(a0)
   if j==1:
    hx=mix(hx,117,take)
    hy=mix(hy,-176,take)
   sleeve((sx+j*12,sy+5),(hx,hy),j==1 and -1 or 1,j<0)
   handpose(hx,hy,0 if j==1 else 169,j==1 and (take>.91 or (flight and n==2)))
  with at(sx,sy):
   # head and the three profiles
   with at(0,-40,1,6*roll*flow+21*pause-12*take):
    if n==0:
     art('M-28 -18 Q-36 -14 -46 -36 Q-50 -59 -20 -61 Q-4 -54 -13 -34 Q15 -48 31 -18 Q2 -27 -16 7 L-27 37 -56 72 Q-35 10 -28 -18Z',I,I,2.5)
     line(-36,-40,-18,-52,LEAF,3.6)
     with at(0,24,1,flow*57):
      show('M-19 -55L-25 -16Q-65 19 -22 91L-51 87Q-80 19 -47 -6Z',I)
      show('M-25 -51 Q-67 8 -34 79',PALE,2.5)
    if n==1:
     for i in range(14):
      t=tau*i/14;dot(-14+29*cos(t),-13+34*sin(t),18,I)
      arc(-14+29*cos(t),-13+34*sin(t),17,17,t*57-40,t*57+41,G,2)
    if n==2:
     art('M-12 -34Q33 -49 33 -13L13 28 24 72Q-8 65 -45 31L-49 94Q-69 47 -53 -4Q-49 -31 -12 -34Z',PALE,I,3)
     show('M-23 -29Q-51 -18 -43 42M-19 -28Q-45 1 -39 28',I,2)
    art('M-24 -14 Q-13 -37 17 -23 L28 -1 33 9 26 9 Q23 31 4 27 L5 55 -18 55 -18 10Z',P,I,3)
    show('M-24 14 Q-44 -8 -18 -28 Q17 -46 23 -19 Q3 -22 -2 -8 L-14 -2 -13 16Z',I)
    show('M7 -3L20 -5 M16 15Q20 19 24 15',I,2)
    dot(16,0,2.8,I);dot(-14,10,4.2,G)
    if n==2:
     oval(0,-24,57,9,I);rect(-22,-50,44,26,I,0,8);line(-23,-31,23,-31,G,5)
  # Embroidered dress flares in the direction of the binding.
  with at(h0,v0):
   xx=sx-h0;v=sy-v0
   tail=-57-99*flow
   skirt=sk.Path().moveTo(xx-19,v-12).lineTo(xx+17,v-12).quadTo(xx+35,v-4,20,0).quadTo(26,34,58,86-33*flow).quadTo(0,122,tail,97-42*flow).quadTo(-30,49,-22,1).quadTo(xx-35,v-6,xx-19,v-12)
   show(skirt,P,8);show(skirt,c);show(skirt,I,3.5)
   with at():
    cut(skirt)
    for j in range(13):
     p=quad(-21+j*3.5,1,-30+4*j,56,mix(tail,73,j/12),115-29*flow)
     show(p,PALE if n==0 else I,2+j%3)
    for j in range(3):
     show(quad(-29,-29-14*j,1,-15-14*j,27,-30-14*j),G if n==0 else I,3.1)
   line(-22,2,19,2,G if n==0 else I,8)
   star(xx-3,v+16,10,PALE if n==0 else I,5,.48)
@platecache
def slips(j):
 rect(-263,-661,535,128,alpha(I,.21),0,10,7)
 panel='M-272 -649 L-255 -669 L255 -669 L272 -649 L272 -559 L253 -541 L-253 -541 L-272 -559Z'
 art(panel,P,BRONZE,5);show(panel,I,1.3)
 line(-227,-655,227,-655,LEAF,2)
 text('She waits.',0,-568,103,I,'b','c',460)
 for s in (-1,1):star(241*s,-604,10,I)
def galleries(q):
 f=q.f;t=q.t;g=q.g;u=q.u
 meet=beats30[411];go=beats30[412]
 # Light falls across each caption before the exit. The lens comes up to the third ledge.
 push=ease(t,beats30[407],meet-5)*(1-ease(t,go,st['W8']['a']))
 p0=ease(t,beats30[406]+3,meet)
 cam=Lens(-27+196*p0+921*push,722-250*push,-10+172*p0+673*push,.55-3.55*p0,8.4+2.1*push,-.36+3*p0-3*push,1407+71*push)
 village(cam,g,1,0,57,False)
 glints(q,.71)
 xlist=[-836,0,836];anchor=[beats30[407],beats30[408],go]
 z0=1841
 girls=[]
 for j in range(3):
  xx=xlist[j];zz=z0+94*abs(j-1);sz=1.414
  label=anchor[j]
  door=label-(6 if j==0 else 9) if j<2 else beats30[409]
  open_=ease(t,door,door+16)
  with cam.ground():slot(xx-312,2300-zz,626)
  cam.contact(xx,zz,303,141)
  if open_==0:
   with cam.plane(xx,0,zz,sz):waiting(j)
  else:
   # Folding vanes swing backwards to release the very figure they framed.
   with cam.plane(xx,0,zz,sz):
    rect(-224,-30,448,44,PALE,0,7);rect(-224,-31,448,44,BRONZE,3,7)
    line(-218,-25,218,-25,I,3)
   for side in (-1,1):
    with cam.plane(xx+side*217*sz,0,zz,sz,90,-side*77*open_):
     with at(-side*217,0):
      clip(-256 if side<0 else 0,-584,257,645)
      waiting(j)
      line(0,-484,0,-9,BRONZE,5)
  with cam.plane(xx,0,zz,sz):
   with at(0,0,.978,0,1):slips(j)
   redline(quad(-25,-586,87,-594,191,-596),seg(t,label-4,label+3),9)
  launch=ease(t,label,label+19)
  ride=seg(t,label,st['W8']['a'])
  pause=ease(t,door,door+12)*(1-ease(t,meet-7,meet+2)) if j==2 else 0
  take=ease(t,meet-11,meet)*(1-ease(t,go-2,go+6)) if j==2 else 0
  # Stop on the right hand jamb, edge one foot out, look down, then look across.
  drift=84*open_ if j==2 else 0
  px=xx+drift+ride*159
  py=52+launch*(226-66*j)+107*sin(pi*launch)
  pz=zz-446*launch+312*ride
  cx,cy,scl=cam.at(px,py,pz)
  k=1.31*scl
  a=launch*(-6+8*sin(g*.14+j))
  girls.append((j,cx,cy,k,a,launch,t if launch or take or pause else 0,take,pause))
 for j,cx,cy,k,a,launch,time,take,pause in girls:
  with keyline(cx-425*k,cy-560*k,824*k,739*k,4.1):
   if launch>0 or j==2 and push>.22:
    slidein=1-ease(t,beats30[409]-2,beats30[410]) if j==2 else 0
    if slidein<1:ribbon(cx-122*slidein,cy+274*slidein,a-44*slidein,k,j)
   sister(j,cx,cy,k,a,launch,time,take,pause)
 # Use the same point for both wrists through the act of taking her hand.
 j,px,py,pz,a,launch,time,take,pause=girls[2]
 with live():
  x=131+1536*q.v;y=978+26*cos(pi*kclock(f))
  z=.844+.19*u+.62*push
  grip=ease(f,beats30[409]-2,meet-3)*(1-ease(f,go-2,go+9))
  offer=ease(f,beats30[409]-4,beats30[410])*(1-ease(f,go-2,go+8))
  angle=(-7+7*cos(pi*kclock(f)))*(1-grip)
  # The back hand stays open while she hesitates.
  nx=px+117*pz+119*z;ny=py-176*pz+186*z
  x=mix(x,nx,grip)+226*ease(f,go,q.b)
  y=mix(y,ny,grip)
  hand=(mix(-86,-119,offer),mix(-204,-186,offer))
  hx=x-z*(210*cos(radians(angle))+10*sin(radians(angle)))
  hy=y+z*(10*cos(radians(angle))-210*sin(radians(angle)))
  p=bez(-575,1094,(hx-680)*.41,955,hx-221,hy+135,hx,hy)
  show(p,PALE,29);redline(p,1,15)
  with keyline(x-500*z,y-657*z,1020*z,915*z,5.5):
   fatima(f,x,y,z,angle,'ride',lean=9-38*offer,bend=16,flow=1,look=.89-1.78*offer,tilt=-8*offer,targets=[(103-35*offer,-249),hand],grips=[False,take>.91],held=None)
