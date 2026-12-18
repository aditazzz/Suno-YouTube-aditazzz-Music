"""A print convention takes her literally. Give the three objections progressively more leverage."""
from promenade import *
from questions import sweet,wind
def lift(f):
 return ease(f,beats30[87],beats30[91])
def ridge(x,f):
 # The ink swells on the take, and the shoes solve the local slope of the new baseline.
 return 922-174*lift(f)*(.5+.5*cos(pi*min(1,abs((x-1149)/663))))**1.65
def made_of_sand(q):
 f=q.t
 v=lift(f)
 if v:
  with at():
   clip(-77,198,2392,723)
   dune(1691,887,931,269*v,flip=True)
   dune(646,881,872,152*v)
 p=sk.Path().moveTo(-155,922)
 for x in range(-155,2256,8):p.lineTo(x,ridge(x,f))
 p.lineTo(2256,1190).lineTo(-155,1190).close()
 show(p,P);show(p,I,3.4)
 if v<.02:return
 with at():
  cut(p)
  # A field of engraving cuts turns under her foot.
  for i in range(49):
   x=1273-i*3.15
   show(bez(x,ridge(x,f)+3,x+22,872,x+17,882,722-i*6,1046+i*4),I,1.9+2.2*(i%4==0))
  for j in range(49):
   x=1340+9*j
   nib(x,ridge(x,f)+9,x+66,930+2*j,2.2)
  for j in range(25):nib(349,967+j*4,1752,941+6*j,1.97)
def proofmark(x,baseline,scale,rise,prog):
 # Actual path sample, including the weightless arc above the dot.
 s=scale
 with at(x,baseline,s,-11):
  p=path('M-80 -194 C-101 -336 129 -318 97 -205 C81 -128 -27 -152 -21 -55')
  u=seg(prog,0,.82)
  if u>0:
   trace(p,u,P,34);redline(p,u,21)
  if prog>=.938:dot(-19,0,19*min(1.12,bounce((prog-.936)*140,9)),R)
  meter=sk.PathMeasure(p,False)
  (v,d)=meter.getPosTan(meter.getLength()*u)
  a=v.x();b=v.y()
  if prog>.82:
   off=ease(prog,.82,.943)
   a+=3*off-8*sin(pi*off);b+=55*off-7*sin(pi*off)
  c=cos(radians(-11));h=sin(radians(-11))
  return x+s*(a*c-b*h),baseline+s*(a*h+b*c)
def the_duties(q):
 A.c.clear(P)
 j=['Lamp','Dunes','Wind'].index(q.key)
 t,f,u=q.t,q.f,q.u
 z=[1.478,1.254,1.442][j]
 phase=(kclock(f,beats30)-kclock(q.a,beats30))*.5
 x=161+232*phase*z
 y=ridge(x,t) if j==1 else 922
 rise=lift(t) if j==1 else 0
 answer=[beats30[83],beats30[91],beats30[99]][j]
 lastdot=[beats30[85],beats30[93],beats30[101]][j]
 mark=seg(f,answer,lastdot)
 gust=ease(f,beats30[95],beats30[98])*(1-.51*ease(f,beats30[100],q.b)) if j==2 else 0
 drop=beats30[83]
 sway=sin(pi*seg(f,drop,drop+14))
 # Pan first through the sentence, then catch back up with her as she walks out of it.
 cx=526+540*u+103*sin(pi*u)+118*ease(t,answer,q.b)
 zoom=[1.023+.121*sin(tau*u),.966+.089*cos(tau*u),1.115-.218*ease(u,0,.71)][j]
 roll=[-2+4*u,2-6*ease(t,beats30[87],beats30[91])+4*ease(t,beats30[91],q.b),-1.37+4.26*gust][j]
 focus=ease(t,q.a,q.cue()+7)*(1-ease(t,answer,q.b-6))
 screen(mix(cx,931+5*sin(.05*t),focus),mix(534-46*rise+31*sin(pi*u),550+4*sin(.039*t),focus),mix(zoom,1.026+.002*q.k,focus),mix(roll,-.38,focus))
 gutter(-212)
 header(q.g,'A MATTER OF DUTY',18+j,x=953,w=1720,y=85 if j==1 else 116)
 label=['She would keep a lamp lit.','She would search the dunes.','She would listen to the wind.'][j]
 at_=q.cue()
 if not j:
  # A halo belonging to the lamp, long before the light belonging to her.
  with at(1221,616,.76+.23*ease(t,at_,drop),-10+18*u):
   sun(0,0,159)
   for l in [0,1]:sprig((1 if not l else -1)*173,-3,1.79,180*l)
  railway(-245,2139,y+1)
 elif j==1:made_of_sand(q)
 else:
  # Each curled gust carries a little group of sorts to the left.
  with at(1191-791*u,564,1.26):
   wind(0,0,1314)
  for n,l in enumerate('wind'):
   a=seg(t,beats30[95]+3*n,beats30[99]+2*n)
   if 0<a<1:
    with at(1987-2460*a,575-190*sin(a*pi*2.2+n*.11),1,316*a+n*3):text(l,0,0,76,I,'i',rim=6)
  railway(-245,2094,y+1)
 # Steel stamp and a small return on the bass.
 dy=(-22 if j==1 else -46)*(1-bounce(t-at_,12))
 if t>=at_:
  with at(979,(222 if j==1 else 257)+dy,1,-.5*(1-ease(t,at_,at_+8))):
   text(label,0,0,115,I,'b','c',1429,reveal=seg(t,at_-2,at_+11),rim=8)
 # Knees, belt and wind. All contact points are expressed in drawing coordinates.
 feet=None
 if j==1:
  feet=[]
  for delta in (.5,0):
   dx,dy,theta=stride(phase+delta)
   # Hold the current sole contact fixed on the changing tangent of the dune.
   # On a rolling step it migrates from the heel, to the flat, to the toe.
   edge=36 if theta>0 else -15 if theta<0 else 0
   footx=x+(dx+edge*cos(radians(theta)))*z
   ground=ridge(footx,f)
   ang=degrees(atan2(ridge(footx+1,f)-ridge(footx-1,f),2))
   dx+=edge*(cos(radians(theta))-cos(radians(theta+ang)))
   dy+=edge*(sin(radians(theta))-sin(radians(theta+ang)))
   feet.append((dx,dy+(ground-y)/z,theta+ang))
 lean=[3+21*sway+11*ease(f,drop+14,drop+22),10+17*rise,8+29*gust][j]-[4,12,25][j]*sin(pi*mark)
 tilt=[1,4,-21*gust][j]+4*sin(.14*f)-12*ease(mark,.48,.94)
 bend=18*sway+9*rise+21*gust
 # One hand takes the bail. In the gust the same wrist hooks it while the fingers save the glasses.
 reach=ease(f,drop-20,drop)
 if j<2:
  tx=mix(23+51*cos(phase*tau),113,reach)+25*ease(f,drop+8,drop+21)
  ty=mix(-192,-258,reach)+41*sway+21*rise+6*sin(phase*tau)
  tx-=31*j
 else:
  tx=89;ty=-225
 point=(tx,ty)
 trail=(-83+12*gust+10*rise,-214+10*cos(tau*phase)+4*gust-5*rise)
 pitch=-79+5*sin(phase*tau)
 stand=pathend(x,y,pitch,trail,z)
 size=[1.056,1.22,1.594][j]
 markx=[693,698,781][j]
 base=[807,745,852][j]
 with live():
  tpx,tpy=proofmark(markx,base,size,rise,mark)
  raise_=ease(f,answer-12,answer)
  relax=ease(f,lastdot+3,q.b)
  # Get enough reach from the pencil without changing its length. Rotate on the grip.
  hx=x+trail[0]*z;hy=y+trail[1]*z
  dx=hx-tpx;dy=hy-tpy
  pointA=degrees(atan2(dy,dx))
  while pointA-pitch>180:pointA-=360
  while pointA-pitch< -180:pointA+=360
  r=raise_*(1-relax)
  theta=mix(pitch,pointA,r)
  L=mix(-trail[1]*z/abs(sin(radians(pitch))),min(409*z,max(16,hypot(dx,dy))),r)
  if j==1:
   # Keep the lead planted on the sloped part of the dune.
   for _ in range(3):
    dd=ridge(hx-L*cos(radians(theta)),f)-y
    L=mix((-trail[1]*z+dd)/abs(sin(radians(pitch))),min(409*z,max(16,hypot(dx,dy))),r)
   stand=hx-L*cos(radians(theta))
  xx=hx-L*cos(radians(theta));yy=hy-L*sin(radians(theta))
  ex=step_x(answer-12,q.a,161,z)-152
  if f<answer-12:
   if j==1:
    p=sk.Path().moveTo(-500,931)
    for i in range(47):
     wx=mix(-484,stand,(i+1)/47)
     p.lineTo(wx,ridge(wx,t)+8*sin(i*.12))
    p.lineTo(stand,yy)
    redline(p)
   else:journey(stand,y,y)
  else:
   ry=ridge(ex,t) if j==1 else y
   redline(bez(-543,954,193,897,ex-268,970,ex,ry),1,10)
   redline(bez(ex,ry,ex+37,ry-74,ex-149,base-112,markx-113*size,base-165*size),raise_,7)
   if relax:
    redline(quad(markx-16,base,markx+81,y,xx,yy),1,9)
  def cargo(targets,shoulder):
   lx,ly=targets[0]
   fall=seg(t,drop-12,drop)
   if t<drop-12:return
   with at(lx,ly-(1-fall*fall)*717,1,-9*sin(phase*tau)-23*gust):
    lamp(0,0,.912)
  with keyline(x-720,y-820,1240,998,3.1):
   pencil_tip(xx,yy,theta,z)
   fatima(f,x,y,z,mode='walk',phase=phase,feet=feet,targets=[point,trail],lean=lean,bend=bend,look=.9-.92*ease(f,answer-5,lastdot-5),tilt=tilt,flow=.32+.1*j+1.13*gust+.18*sin(.36*f),held=None,grips=[f>=drop-2,True],prop=cargo,guard=gust)
