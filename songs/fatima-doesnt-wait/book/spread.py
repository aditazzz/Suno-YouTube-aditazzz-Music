from interrupt import suspended
"""The second ride, across the binding."""
from surf import *
from folded import imprint
@platecache
def column(n=0,reverse=False):
 for j in range(20):
  text('and she would wait   and she would wait',0,j*49,39,alpha(I,.39),'i' if n%2 else 'b','l',708)
def leaf_edge(x,s=1,moon=False,flip=1,wide=455,curl=.06):
 # The turning sheet approaches the vertical plane of the camera.
 # Edge thickness, diffuse light transmission, cast shadow and the trough on the heel.
 with at(x,482,s*flip,0,s):
  w=wide;c=curl
  def side(o):
   return bez(o+c*1120,-1260,o-c*640,-610,o+c*2170,360,o-c*131,1430)
  def rib(start,end):
   p=side(start)
   return p.lineTo(end-c*131,1430).cubicTo(end+c*2170,360,end-c*640,-610,end+c*1120,-1260).close()
  show(rib(-130-244*c,w+64),grad(-167,0,54,0,[0x00152436,0x43181214,0x63281d11]),0,27)
  paper=grad(0,0,w+65,0,([0xff1b314e,0xff35516c,N,0xff101d2c] if moon else [0xffc2ad8f,C,0xfffff5dd,0xffcabb9f,0xff998574]))
  shape=rib(0,w)
  show(shape,paper)
  with at():
   cut(shape)
   # Reverse type visible only as show-through.
   with at(w*.94,-658,-.86,0,.91,op=.12 if not moon else .41):column(3)
   with at(58,-436,.99,0,op=.16 if not moon else .32):
    column(7)
   rect(-83,-960,w+193,2110,grad(0,0,w,0,[alpha(I,.26),alpha(P,0),alpha(C,.26),alpha(N,.32)]))
  show(side(0),I,3);show(side(3),C,4)
  for j in range(3):show(side(w-j*5),alpha(I,.35+j*.11),1.6)
def turn(q,w=586,duration=21,direction=-1,moon=False):
 # Accompanies a page boundary across the gate, moving at a different rate from the printed content.
 k=seg(q.t,q.a,q.a+duration)
 if k>=1:return
 x=-822+3100*k if direction==1 else 2134-3166*k
 with at(0,0,1,5.1*cos(pi*k)):
  leaf_edge(x,1,moon,-direction,w*(.15+sin(pi*k)*.92),.18*sin(4*k))
def jump(q,h):
 # The jump apex is pinned to the first frozen frame.
 d=clock(q.t)-clock(h['a'])
 x=1321+d*9.35
 running(q,248,False,speed=12)
 for i in reversed(range(4)):
  t=(x-212*i-1321)/193
  y=248-82*max(0,1-t*t)
  camel(x-212*i,y,.83,x/126+i*.21,i==0,.2,2+max(0,1-t*t)*13)
def seawall(q):
 f=q.f;t=q.t;g=q.g;u=q.u
 j=['Wall','Lip','Vault','Gutter'].index(q.key)
 h=st[['W4','W5','Break2','W6'][j]]
 a=h['a'];b=h['b']
 sec=seg(t,q.a,a);d=(t-b)
 k=seg(f,a,b)
 # Relative to the margin, the board runs up the part of the paper with the tightest curvature.
 pinch=ease(t,a-50,a)
 release=seg(t,b,max(b+1,q.b))
 moon=(1-ease(t,q.a,closest(q.a+27,beats30))) if j==0 else 0
 A.c.clear(P)
 if moon:
  q.night=moon>.6
  rect(-140,-170,2300,1430,grad(0,0,1552,0,[tint(P,N,sat(moon*1.7)),tint(P,N,moon),P]))
  for n in range(40):
   star(301+(n*331)%1218,73+(n*141)%903,(4+n%15)*moon,alpha(P,moon))
 roll=[-2,3,-4.5,1][j]+(12 if j%2 else -9)*pinch-9*release
 screen(998+139*u,567-103*pinch+63*release,1.015+.059*sec+.012*q.hit,roll)
 edge=2250-1007*pinch-2370*release
 if j==3:edge=1220-1810*sec
 gutter(2347-(g*29)%2640,w=135)
 # Far spread stamped on each bar. High running rule leaps the open gutter.
 for n in range(2):
  xx=2131+926*n-886*sec-842*release
  with at(xx,329,.75,0):
   portrait(807,635,(j+n)%4,'')
 for n in range(3):
  row(n+j+3,69,-360,2250,g*(21+n),lambda r:936+n*80+54*sin(.005*r+g*.09),tint(I,P,moon))
 if j==0 and t<closest(q.a+27,beats30):leaf_edge(edge-757,1,True,-1,740,.11)
 leaf_edge(edge,1,False,1,410+121*sin(pi*sec),.086)
 # Printed letters cleave to the lift, cut through by her continuous point.
 hit=closest(a-19,beats30) if j==2 else word([21,24,27,27][j],-1)
 if j==2:hit=closest(q.a+26,beats30)
 drop=ease(t,b-1,b+17)
 if t>=hit:
  with at(737+80*sec-1219*drop,775+364*drop,imprint(t,hit),-2+15*drop):
   s=485 if j!=2 else 530
   text('WAIT',0,0,s,tint(I,P,moon),'t','c',1094,7,rim=4.4)
 jump(q,h)
 if j==3:turn(q,448,19)
 # Load into a vertical bank, hang almost weightless, carve back out.
 def pose(f):
  r=seg(f,a,b)
  w=seg(f,a-47,a)
  launch=seg(f,b,max(b+1,q.b))
  if j==3:
   v=seg(f,q.a,q.b)
   return 481+1009*v,659+207*v+72*cos(2*pi*v),12-22*sin(pi*v),1.15-.16*v
  x=494+743*(1-(1-w)**1.48)+127*r+395*launch
  y=886-230*w*w-(378 if j==2 else 181)*r+358*launch*launch-52*sin(pi*launch)
  ang=-4-60*smooth((w-.45)*1.83)-12*sin(pi*r)+(14 if j==2 else 9)*r+85*ease(launch,.02,.78)
  if j==2:
   y+=121*r*r
   ang+=24*ease(r,.51,.96);x+=142*r*r
  return x,y,ang,1.145+.08*w-.27*r
 x,y,a1,size=pose(f);tx,ty,ta,ts=pose(t)
 sx,sy=point(tx,ty,ta,ts)
 spray(q,sx,sy,.91 if j!=3 else .54,main=1+.34*q.hit)
 if j==2:suspended(q)
 px,py=point(x,y,a1,size)
 with live():
  ty=(857+47*sin(g*.113)) if j!=3 else 743
  ctrl=min(px-224,643);co=cos(radians(a1));si=sin(radians(a1))
  redline(bez(-437,ty,26,ty-146,ctrl,ty+114,px-176*co,py-176*si,px-112*co,py-112*si,px-42*co,py-42*si,px,py),1,16)
  with keyline(x-872,y-795,1587,1332,6):
   rider(q,x,y,a1,size,pi*kclock(f),bend=32+22*sin(.127*f),lean=30+14*sin(.147*f))
@platecache
def adventure(num):
 # Four different illustrations from his journey.
 w=920;h=534
 rect(-460,-267,w,h,P)
 with at():
  clip(-438,-245,876,490)
  sun(220,-71,117)
  if num in (0,3):
   for j in range(32):
    xx=-442; yy=-229+j*10;th=1+1.5*cos(j*.42)
    show(bez(xx,yy,-372,yy-12,-311,yy-11,-244,yy,-129,yy+33,-87,yy-73,97,yy-13),I,th)
   palm(-341,217,1.16,29,seed=31,detail=False)
  if num==2:
   city(-236,124,.72,seed=27)
   palm(-378,197,.75,12,detail=False)
  for j in range(4):
   dune(281-j*199,201+j*19,775-j*53,166-j*17,detail=0,flip=j%2!=0)
  boy(-13,249,1.124,[0,3,3,2][num])
 cartouche(-460,-267,w,h,I,.94)
def across(q):
 f=q.f;t=q.t;g=q.g;u=q.u
 j=['Windward','Proof','Return','Chase'].index(q.key)
 A.c.clear(P)
 phase=pi*kclock(f);wave=pi*kclock(t)
 if j==1:screen(969+14*u,534+6*sin(pi*u),1.008+.003*q.k,-.57+.747*u)
 else:screen(953+58*u,517+53*cos(pi*u),.978+.055*sin(pi*u)+.012*q.k,-4.4+8*sin(u*pi*.79)-3*j%3)
 gutter(2165-2700*u,w=151)
 running(q,162,True,14,start=498+1181*u)
 x=538+896*u
 y=857+48*cos(wave);a=-5-13*cos(wave);z=1.164+.17*sin(pi*u) if j!=1 else 1.085
 extra={};over=None
 if j==0:
  trig=closest(word(22,-1))
  ang=-14.7*(1-bounce(t-trig,19))
  # Rotate the frame about her knuckles. A spot of raised ink on the low edge.
  dist=t-trig
  snap=1-ease(abs(dist),0,19)
  a=mix(a,-8,snap)
  y=mix(y,899,snap)
  grip=(111,-247)
  r=radians(a)
  hx=x+z*(grip[0]*cos(r)-grip[1]*sin(r))
  hy=y+z*(grip[0]*sin(r)+grip[1]*cos(r))
  bx=mix(975-dist*12,hx,snap)
  by=mix(552,hy,snap)
  with at(bx,by,.893*imprint(t,q.a),ang):
   with at(460,-64):adventure(0)
   if 0<=dist<16:
    for i in range(6):
     r=i*.31+3.68;length0=114*seg(t,trig,trig+16)
     nib(cos(r)*length0,sin(r)*length0,cos(r)*(length0+70),sin(r)*(length0+70),5,I)
  with at(bx-585,351,.81,-1):
   for i in range(7):
    line(-13,37+i*41,526-i*14,37+i*41,I,.9)
   compass(228,182,176,I,P,I)
  extra=dict(targets=[grip,(-96,-214)],grips=[snap>.64,False],lean=11+8*snap)
 elif j==1:
  by=370
  bx=1711-817*u
  with at(bx+390,by,.698,-1):
   adventure(1)
  xi=613-9*u
  with at(xi,332):
   text('Across the',0,-39,119,I,'i')
   typo='dessert.'
   wordsize=166
   t0=closest(word(23,7));e=seg(t,t0,t0+19)
   sx=-length(typo,wordsize)*.5
   for n,ch in enumerate(typo):
    w=length(ch,wordsize)
    d=e**1.5
    with at(sx+w*.5+(e*226 if n==3 else -length('s',wordsize)*e if n>3 else 0),135-(505*d if n==3 else 0),1,e*180 if n==3 else 0):
     text(ch,0,0,wordsize,I)
    if n==3:
     redline(bez(sx-6,153,sx+22,106,sx+w-11,109,sx+w,73,sx+w+5,15,sx-29,81,sx-23,174),seg(t,t0-2,t0+5)*(1-e),9)
    sx+=w
   if e>=1:flourish(0,208,.89)
  y+=103
 elif j==2:
  exchange=closest(word(25,4))
  # Right hand meeting his engraved hand, they let go in opposite directions.
  z=1.08
  k=t-exchange
  bx=850-15*k;by=459
  sc=.94
  a=8*sin(.074*k);y=814+28*sin(.15*k);x=982+8*k
  with at(bx,by,sc):adventure(2)
  # boy hand world position is the tip of the raised arm
  lampX=bx+sc*(-13+1.124*277);lampY=by+sc*(249-1.124*200)
  x+=.6*ease(k,-13,0)*(1-ease(k,0,14))*(lampX-145-x)
  y-=77*ease(k,-16,0)*(1-ease(k,0,15))
  dx=(lampX-x)/z;dy=(lampY-y)/z
  ang=radians(a)
  local=(cos(ang)*dx+sin(ang)*dy,cos(ang)*dy-sin(ang)*dx)
  reach=1-ease(abs(k),0,8)
  grip=(mix(118,local[0],reach),mix(-222,local[1],reach))
  if k>=0:
   lamp(lampX,lampY,1.07,False)
   handpose(lampX,lampY,0,True)
  def prop(h,sh):
   if k<0:lamp(*h[0],1,False)
  extra=dict(targets=[grip,(-101,-247+13*sin(f*.1))],grips=[k<=0,False],prop=prop)
 else:
  with at(1724-2050*u,442,.88,-5):adventure(3)
  for k in range(1,4):
   hit=beats30[bisect_right(beats30,q.a)+k*2-1]
   if t>=hit:
    with at(1678-(t-hit)*34,367+k*38,imprint(t,hit)*(.73-.079*k),-5+k*4):adventure(k%3)
  z=1.29+.15*u
  # A drink at speed. As the next adventure stamps in, she never even looks up.
  a0=closest(word(26,3))
  v=ease(f,a0-20,a0+2)*(1-ease(f,a0+22,a0+43))
  angle=-7-66*v
  def cup(h,sh):
   with at(*h[0],1,angle):
    jug(-19,12,.94)
  # lip of jug held at the mouth, thumb through its handle
  extra=dict(targets=[(104,-195),(-31,-165)],prop=cup,grips=[True,False],lean=8,bend=15,pocket=True,sip=v,tilt=-18*v)

 turn(q,626,24 if j!=1 else 9)
 px,py=sheetwave(q,x,y,a,z,phase*.32,.93)
 spray(q,px,py,.91,main=.86+.37*q.hit)
 with live(),keyline(x-683,y-837,1352,1342,6):rider(q,x,y,a,z,phase,**extra)
def many(q):
 from highroad import takeoff,ballistics,from_spine
 from updraft import flyover,lip,return_lamp
 if q.key=='Runup':takeoff(q)
 elif q.key=='Vault':ballistics(q)
 elif q.key=='Gutter':from_spine(q)
 elif q.key=='Wall':seawall(q)
 elif q.key=='Lip':lip(q)
 elif q.key=='Turnover':flyover(q)
 elif q.key=='Return':return_lamp(q)
 else:across(q)
