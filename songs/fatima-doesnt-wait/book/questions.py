from interrupt import suspended
from timecode import *
from caravan import *
def question_path(x,y,size,prog):
 with at(x,y,size,-12):
  redline('M-83 -189C-86 -320 126 -324 97 -202 C79 -113 -26 -145 -23 -44',seg(prog,0,.83),23)
  if prog>.83:dot(-24,5,18*min(1.2,bounce((prog-.83)*44,7)),R)
def wind(x,y,w=980,c=I):
 with at(x,y,w/980):
  for i in range(11):
   show(bez(-40,68+i*10,385,68+i*4,232,-97+i*5,556,-91+i*7,752,-82+i*7,730,38+i*3,947,12+i*9),c,1.45 if i%4 else 3)
  show('M834 45C1034 109 1049 -143 889 -128C765 -112 829 10 892 -37 Q930 -64 894 -89',c,4)
  show('M44 55C219 86 174 -94 72 -59 C19 -40 67 37 107 -7',c,2)
  for i in range(4):nib(47,188+i*7,562+i*88,106+i*6,2.6,c)
def verse_rule(y=868):
 line(128,y,1792,y,I,2.3)
 for x in [131,1791]:star(x,y,10,I)
def questions(q):
 f,t,g,u=q.f,q.t,q.g,q.u;k=q.key
 page(g,x=41)
 if k=='Sweet':
  sweet(q);return
 j=['Lamp','Dunes','Wind'].index(k)
 z=.91+u*.19+q.k*.012
 screen(821+228*u,561-53*u,z,1.3-2.9*u)
 gutter(42)
 header(g,'A MATTER OF DUTY',18+j)
 label=['She would keep a lamp lit.','She would search the dunes.','She would listen to the wind.'][j]
 a=q.cue(0);act=q.cue(-1)
 x=488 if j!=1 else 481
 with at(0,-(1-bounce(t-q.a+1))*66):
  verse_rule()
  with at(713,210+30*j):
   if not j:
    sun(527,372,126)
    for b in [0,1]:sprig(561+(-1 if b else 1)*103,364,1.55,180*b)
   elif j==1:
    with at():
     clip(-34,51,1136,422);dune(355,371,880,184);dune(803,403,773,125,flip=True)
     for l in range(25):nib(-15,407+l*3,1058,403+l*3,2.7)
   else:
    with at(28+36*u,270):wind(0,0,966)
  text(label,1207,317,97,I,'b','c',1095,reveal=seg(t,a,a+23))
 tx=-87;ty=-209-j*7;angle=-84+2*j;tu=tx-ty/tan(radians(angle))
 redline(bez(-60,933,127,941,203,908,x+tu*1.53,867),1,10)
 with live():
  if j==0:
   def give(targets,shoulder):
    x1,y1=targets[0];z=seg(f,q.cue(6)-7,q.cue(6))
    if z:lamp(x1,y1-650*(1-z*z),1.09)
  else:give=None
  targets=[[(104,-202),(-58,-167)],[(83,-210),(26,-366)],[(87,-217),(-24,-317)]][j]
  targets[1]=(tx,ty)
  lean=12*sin(q.v*3.3)+8*bounce(f-act)
  # A pencil standing between the left hand and the floor
  pencil_tip(x+tu*1.53,867,angle,1.53)
  if j:
   def give(targets,shoulder):lamp(*targets[0],.98)
  fatima(f,x,867,1.53,look=.82-.82*ease(f,act-8,act+9),tilt=8*sin(pi*q.v)-14*ease(f,act-12,act+2),targets=targets,held=None,prop=give,grips=[True,True],lean=lean,flow=.16+j*.18)
  question_path([1242,1148,1236][j],761,1.18,seg(f,q.cue([7,4,4][j]),min(act,q.b-14)))
def sweet(q):
 f,t,g,u=q.f,q.t,q.g,q.u
 hit=q.cue();start=st['Sweet']['a'];end=st['Sweet']['b']
 screen(1042-104*u,519+18*u,.918+.111*u+q.k*.01,-1.6+u*2.2)
 gutter(32)
 header(g,'THE ROAD TO THE EAST',21,x=1197,w=1118,y=117)
 # Train arriving from beyond the edge. Freeze a gait and the last loose sorts in mid-air.
 if t>=hit:
  loc=-104+(g-clock(hit))*13.9
  train(loc,169,.8,(g-clock(hit))*.114,n=3)
  line(-215,169,loc+58,169,I,2)

 verse_rule(881)
 # His plate is already planted by the time the singer leans over.
 with at(1004,181):
  portrait(684,608,1,'')
  rect(-38,559,254,20,P,0,4);rect(-38,559,254,20,I,3,4)
  line(-31,568,212,568,I,2)
 flourish(1359,838,.87)
 with at(376,441,.82,-4):sprig(-120,-108,1.45);sprig(120,108,1.45,180)
 hand('Sweet.',413,478,171,seg(t,hit,hit+9),-3)

 suspended(q)
 # Tip at the floor and shaft pass exactly through the left grip.
 xx=853;yy=880;size=1.41
 setdown=ease(f,hit+11,start)
 hx=mix(69,135,setdown);hy=mix(-214,-198,setdown)-39*sin(pi*setdown)
 pat=ease(f,start,start+19);wh=ease(f,end-30,end-13)
 x2=hx-pat*29+12*sin(pi*seg(f,start+18,start+34))-54*wh
 y2=hy-pat*64-9*sin(tau*seg(f,start+19,start+36))-58*wh
 tx=-70;ty=-224
 angle=-76
 tu=tx-ty/tan(radians(angle))
 redline(bez(-280,950,348,914,353,874,xx+size*tu,yy),1,10)
 with live():
  pencil_tip(xx+size*tu,yy,angle,size)
  if f<start:lamp(xx+size*hx,yy+size*hy,1.11)
 if t>=start:lamp(xx+size*135,yy-size*198,1.11)
 with live():
  fatima(f,xx,yy,size,lean=9+21*setdown-17*wh+6*sin(pi*pat),look=.87-.82*ease(f,start+17,start+36)+.66*wh,tilt=3+12*pat-24*wh+3*sin(f*.25),held=None,targets=[(x2,y2),(tx,ty)],grips=[f<=start or wh>.5,True],flow=.22)
  if wh>.55:
   for j in range(3):
    with at(959,422,1,-18+j*17):nib(0,0,45*ease(wh,.55,1),0,6,R)
