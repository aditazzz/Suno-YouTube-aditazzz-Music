from interrupt import suspended
from popstage import *
def goldroad(q,x,y,a,size):
 px,py=point(x,y,a,size)
 p=bez(-350,1010,303,1147,px-352,py+143,px,py)
 show(p,PALE,27);redline(p,1,15)
def convoy(q,cam,x,y,a,size):
 with live():
  goldroad(q,x,y,a,size)
  with keyline(x-486*size,y-637*size,1001*size,891*size,5.5):
   rider(q,x,y,a,size,pi*kclock(q.f),lean=21+19*sin(q.f*.13),bend=27+15*sin(q.f*.156))
def grand(q):
 f=q.f;g=q.g;t=q.t
 start=byname['Rise']['a'];end=st['W7']['a']
 z=seg(t,start,end);v=seg(f,start,st['W7']['b'])
 open_=ease(t,start-2,start+25)+.06*sin(6.28*seg(t,start+25,start+49))
 x=-796+1651*z
 cam=Lens(x,1322-675*ease(z,0,.68),-963+1594*z,-.018*x,15.5-6.3*z,-3+6*z,1485)
 village(cam,g,open_,0,317)
 x1,y1,s1=cam.at(-635+1240*v,58+73*sin(v*pi),1575+317*z)
 # Trailing bits of cut foil. Grounded in the sheet and visibly suspended at the stop.
 glints(q,1.16)
 fx,fy,scale=cam.at(-635+1240*seg(t,start,st['W7']['b']),58+73*sin(seg(t,start,st['W7']['b'])*pi),1575+317*z)
 sx,sy=point(fx,fy,-8-9*cos(pi*kclock(t)),scale*1.31)
 rr=rng(38)
 for j in range(63):
  a=(rr.random()+g*.024)%1;b=rr.uniform(.25,1.1)
  xx=sx-rr.uniform(342,979)*a;yy=sy+12-(a*1151-1103*a*a)*b
  with at(xx,yy,rr.uniform(.4,1.1),g*7+270*j):
   if j%6:poly([(0,-12),(6,0),(0,12),(-6,0)],PALE if j%3==0 else G)
   else:star(0,0,15,C,4,.3);star(0,0,11,D,4,.2)

 with cam.ground():
  oval(-750+1335*z,2300-(1575+317*z),359,36,alpha(I,.24),blur=21)
 if q.key=="Arch":suspended(q)
 a=-8-9*cos(pi*kclock(f))
 convoy(q,cam,x1,y1,a,s1*1.31)
from harmony import galleries,sister,ribbon
from volume import desk,volume,deskshine
from folded import foldmap
def greeting(q):
 f=q.f;u=q.u;t=q.t;g=q.g
 cam=Lens(475-947*u,687+32*cos(pi*u),28+505*u,-11+20*u,11+sin(3*u),-3+6*u,1545)
 village(cam,g,1,0,54)
 glints(q,.58)
 # Return the map. Its left edge must pass from her live hand to his printed one.
 beat=closest(word(36,4),beats30)
 bx=1518-317*u;by=798-11*sin(pi*u)
 s=1.39
 x=233+944*u; y=938-67*sin(pi*u)
 a=-9+12*sin(u*pi*2)
 z=1.24
 # He occupies the verso of a gilded ticket.
 with at(bx,by,s):
  rect(-332,-493,662,522,P)
  rect(-330,-490,658,523,BRONZE,4)
  cartouche(-324,-484,646,506,I,.66)
  with at():
   clip(-307,-467,614,471)
   sun(186,-307,91,I,PALE)
   for j in range(40):nib(-302,-436+4*j,152+j*3,-437+6*j,1.2)
   dune(43,12,672,137,BRONZE,PALE)
   boy(0,0,1,3,0,True)
  flourish(0,53,.63)
 ex=bx-277*s;ey=by-200*s
 k=ease(t,beat-12,beat+3)
 w=.778
 # Stiff card in her hand. Solve its translation at the exchange, then release.
 near=1-ease(abs(t-beat),0,16)
 # Reserve the gap at the start. After the pass the map belongs to him.
 before=seg(f,q.a,beat)
 after=seg(f,beat,q.b)
 x=ex-w*460-z*116-276*(1-before)+727*after**1.24
 y=mix(925,ey+206*z,before)+136*sin(pi*after)+16*after
 a*=1-near
 lead=(116,-206)
 r=radians(a)
 handx=x+(lead[0]*cos(r)-lead[1]*sin(r))*z
 handy=y+(lead[0]*sin(r)+lead[1]*cos(r))*z
 center=ex-230*w if t>=beat else handx+w*230
 hook=ey if t>=beat else handy
 with live():
  with at(center,hook,1,4*(1-k)):
   map_sheet(0,0,w)
  if t>=beat:handpose(ex,ey,0,True)
  arrow=ease(f,beat+1,beat+13)
  redline(bez(ex-164,ey-128,ex-36,ey-135,ex+11,ey-137,ex+141,ey-309),arrow,13)
  redline(poly_path([(ex+39,ey-276),(ex+141,ey-309),(ex+146,ey-213)]),seg(f,beat+10,beat+16),13)
  goldroad(q,x,y,a,z)
  with keyline(x-591,y-698,1274,1034,5):
   rider(q,x,y,a,z,pi*kclock(f),lean=15+7*sin(pi*u),bend=34,grips=[t<=beat,False],targets=[(116-15*ease(t,beat,beat+7),-206-63*ease(t,beat,beat+7)),(-107,-241)])
def smile(q):
 f=q.f;g=q.g;t=q.t;u=q.u
 cue=word(37,2);lower=ease(f,cue-13,cue+4)
 reply=ease(t,cue+9,word(37,-2)+7)
 cam=Lens(-614+1382*u,666-142*u,547+473*ease(u,0,1),17-33*u,9-5*u,-3+4*u,1651)
 village(cam,g,1,0,276,False)
 glints(q,.51)
 # Her foreground plane and his are cut from the same stock.
 push=.6*sin(pi*u)
 close=ease(f,word(37),cue+5)*(1-ease(f,word(37,5)+5,q.b-1))
 bx=1456-139*u+77*close;by=1007+push*200+80*close
 sc=1.94+push*.41+.26*close
 with at(bx,by,sc,-3+reply*4):
  with keyline(-447,-607,938,807,5):
   boy(0,17+3.2*sin(reply*pi),1,0,reply,True)
  p='M-277 -16Q-136 -6 0 -11Q156 -16 279 -10L257 30 -250 30Z'
  art(p,PALE,I,3);line(-230,11,233,11,D,3);flourish(0,17,.81)
 # Her hand lowers the smoked glass at the exact lyric.
 x=467+246*u-30*close;y=921+push*124+690*close
 sz=1.91+push*.58+1.83*close
 a=2+4*cos(pi*kclock(f))*(1-.88*close)
 reach=lower*(1-ease(f,word(37,6)-16,q.b-4))
 raise_=ease(f,cue-24,cue-11)*(1-ease(f,word(37,6)-9,q.b+1))
 grin=ease(f,cue-1,cue+8)*(1-ease(f,word(37,-1)-16,q.b-4))
 ty=-239-71*raise_+8*reach
 tx=110-47*raise_
 with live():
  goldroad(q,x,y,a,sz)
  with keyline(x-305*sz,y-485*sz,560*sz,569*sz,5):
   fatima(f,x,y,sz,a,'ride',held=None,lean=16,bend=29,smile=grin,glasses=1-.61*reach,look=.27+.18*ease(f,cue-19,cue+25),tilt=-8+8*lower,targets=[(73,-187),(-51,-186)],grips=[False,False],flow=.87,adjust=raise_)
  if lower:
   star(x+137*sz,y-345*sz,31*sin(pi*seg(f,cue-4,cue+19)),C,4,.28)
def friends(q):
 galleries(q)
from roads import top
from quartet import anthem,composed
from foreedge import depart as edge
def pop(q):
 if q.key in ('Rise','Arch'):grand(q)
 else:{'Gift':greeting,'Smile':smile,'Company':friends,'Prints':top,'X':top,'Anthem':anthem,'Calm':composed,'Edge':edge}[q.key](q)
