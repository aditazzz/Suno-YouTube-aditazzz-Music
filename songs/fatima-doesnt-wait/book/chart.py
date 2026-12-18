from interrupt import suspended
from surf import *
silk=0xfffff2d6
pale=0xffb4bcd0
nightred=0xfffa4035
def sidereal(x,y,r,a=0,c=silk):
 with at(x,y,r/40,a):
  for i in range(16):
   b=pi*i/8;h=58 if i%4==0 else 42 if i%2==0 else 27
   nib(15*cos(b),15*sin(b),h*cos(b),h*sin(b),1.6,c)
  star(0,0,42,c,8,.22);dot(0,0,8,N);star(0,0,6,c)
@platecache
def field():
 r=rng(3304)
 for j in range(1236):
  x=r.uniform(-1107,3030);y=r.uniform(-680,1732);v=r.random()
  if j%31==0:star(x,y,r.uniform(5,16),P)
  else:dot(x,y,1.2+v**3*2.4,alpha(P,.3+.67*v))
 for j in range(6):
  X,Y=r.uniform(-160,2107),r.uniform(-115,1015);x=X;y=Y
  for i in range(r.randint(4,8)):
   a=x+r.uniform(-158,120);b=y+r.uniform(-150,142)
   line(x,y,a,b,alpha(pale,.48),1.1)
   dot(x,y,4,P);dot(x,y,9,pale,1.2);x=a;y=b
@platecache
def globe():
 with at(963,612):
  for w,th in [(842,1.4),(835,3.1),(808,1.6),(774,1.2),(758,2.25),(692,.9),(645,1.15),(470,1.35),(312,.9),(158,.68)]:
   dot(0,0,w,alpha(P,.84 if w>700 else .59),th)
  for j in range(240):
   a=tau*j/240;d=803 if j%5==0 else 825
   line(835*cos(a),835*sin(a),d*cos(a),d*sin(a),P,1.5)
  for i in range(4):
   with at(0,0,1,45*i):
    oval(0,0,757,142,alpha(pale,.52),1.25)
    oval(0,0,757,321,alpha(pale,.5),1.1)
  for j in range(16):
   with at(0,0,1,22.5*j):
    dot(0,-794,6,P);star(0,-794,19,N,4,.32)
    line(0,-761,0,-48,alpha(pale,.42),.88)
    if j%4:
     text(str(15*j),0,-765,32,alpha(P,.38),'i')
  with at(0,0,1,-14):
   arc(0,0,757,481,180,360,P,1.4)
   for j in range(54):
    z=pi+pi*j/54
    dot(757*cos(z),481*sin(z),2.5,P)
  sidereal(0,0,45)
  for i in range(8):
   with at(0,0,1,45*i):nib(0,-62,0,-194,3,pale)
def moon(x,y,s,rot):
 with at(x,y,s,rot):
  dot(0,0,96,P);dot(0,0,109,P,1.6);dot(0,0,117,pale,1.2)
  # A relief map of an imagined moon
  with at():
   cut(sk.Path().addCircle(0,0,96))
   for i in range(29):
    y1=-92+6.6*i;u=sqrt(97**2-y1**2)
    nib(-u,y1,u*.2-31*sin(y1/32),y1,6.2,I)
   for x,y,r in [(-13,39,8),(21,11,23),(33,-22,8),(16,-63,13),(-36,-21,9),(-1,-22,5),(55,50,16),(-21,-69,8)]:
    oval(x,y,r,r*.84,I,1.5)
    for i in range(4):arc(x+i*1.1,y,r-i*.8,r*.84,73,243,I,1)
  for j in range(36):
   a=tau*j/36;nib(126*cos(a),126*sin(a),(156 if j%3 else 183)*cos(a),(156 if j%3 else 183)*sin(a),3,P)
def night(q,roll,z,x,y):
 q.night=True;A.c.clear(N)
 rect(-100,-100,2120,1280,radial(1167,465,1444,[0xff1b304e,0xff10213a,0xff0b1a31]))
 screen(x,y,z,roll);field()
def chart(q):
 f=q.f;t=q.t;g=q.g;u=q.u;k=q.key
 if k in ('Waiting','Stars'):
  from asterism import stellar
  stellar(q)
  return
 if k=='Meridian':
  start=byname['Meridian']['a'];end=byname['Waiting']['a']
  s=seg(t,start,end);v=seg(f,start,end)
  zoom=sin(pi*seg(t,start,end))**2
  night(q,-11+19*s+13.2*zoom,1.31-.47*s+.012*q.k+.338*zoom,795+454*s-39*zoom,543-63*s-72*zoom)
  with at(963,612,1,22*s-7):A.c.translate(-963,-612);globe()
  with at(0,0):
   moon(488,211,1.04,-s*43)
   compass(-2,290,92,P,N,P)
   for sign in (-1,1):
    with at(923+940*sign,-101,sign,0,1):
     sprig(-145,28,.93,180,P)
  if k=='Meridian':
   with at(-104,0,1,0,op=ease(q.t,q.a,q.a+12)):
    text('THE  NIGHT  SEA',1124,188,30,alpha(P,.29),'b','c',1290,160)
  rx=229+1437*v
  def yof(l):return 764+85*sin((l-125)*.0067)+55*cos(l*.01156)-.053*l
  vals=[-600,-171,55,216,378,545,692,830,998,1150,1346,1532,1715,1897,2100,2460]
  # Each star is reached at an actual second or fourth beat.
  contacts=[start]+[z for z in beats30[1::2] if start+6<z<end-7]+[end]
  vals=vals[:3]+[216+1491*(i/(len(contacts)-1))**1.01 for i in range(len(contacts))]+[1930,2150,2410]
  travelvals=vals[3:3+len(contacts)]
  idx1=max(0,bisect_right(contacts,f)-1)
  rx=mix(travelvals[idx1],travelvals[idx1+1],seg(f,contacts[idx1],contacts[idx1+1]))
  for j,d in enumerate(vals):
   y1=yof(d)
   if j%3:sidereal(d,y1,26 if j%2 else 21)
   else:star(d,y1,27,silk,5,.34,-.4);dot(d,y1,39,pale,1.3)
  # Trace the same crests as the previous page. Only the segment up to the tip is red.
  rt=seg(f,start,end)
  idx=max(0,bisect_right(vals,rx)-1);d0,d1=vals[idx:idx+2]
  ry=mix(yof(d0),yof(d1),seg(rx,d0,d1))
  p=poly_path([(l,yof(l)) for l in vals[:idx+1]]+[(rx,ry)])
  angle=degrees(atan2(yof(d1)-yof(d0),d1-d0))*.7
  angle=15*sin(.008*rx)+4*cos(pi*kclock(f,contacts))-6
  size=1.23-.14*s;theta=radians(angle)
  xh=rx+(210*cos(theta)+10*sin(theta))*size;yh=ry+(210*sin(theta)-10*cos(theta))*size
  with live():
   redline(p,1,12,nightred)
   with keyline(xh-479,yh-734,990,945,4.4,P):
    rider(q,xh,yh,angle,size,pi*kclock(f),bend=29+12*sin(.17*f),lean=18+28*cos(.064*f))
   for d in vals:
    if d<rx and rx-d<84:sidereal(d,yof(d),24+19*sin((rx-d)*pi/84))
  return
 if k=='Embers':
  from firelight import blaze
  blaze(q)
 elif k=='Weather':
  from origami import weather
  weather(q)
 else:
  night(q,-2-7*u,.90+.04*u,918+189*u,419+21*u)
  with at(1124,479,1,9*u):A.c.translate(-960,-540);globe()
  cross=word(20,6);x=623+691*ease(f,q.a,cross)+211*ease(f,cross,q.b)
  def side(x):return 841-.000112*(x-288)**2
  # A page of dawn is about to come across. The low band stops it.
  from spread import leaf_edge
  leaf_edge(2281-413*u,.92,False,1,581,.115)
  # A printed chart route and her separate road.
  for j in range(44):
   l=j*56-200
   if l<1841:
    line(l,side(1314)+(l-1314)*.44,l+27,side(1314)+(l+27-1314)*.44,P,9)
    line(l,side(1314)+(l-1314)*.44,l+27,side(1314)+(l+27-1314)*.44,I,4)
  suspended(q)
  sidereal(1314,side(1314),52)
  with live():
   redline(poly_path(baseline(side,-356,x)),1,12,nightred)
   yy=side(x)
   with keyline(x-150,yy-626,834,822,4):
    rider(q,x+201,yy-65,-15,.99,pi*kclock(f))
