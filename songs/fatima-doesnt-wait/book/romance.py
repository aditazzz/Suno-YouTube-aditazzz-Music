"""One continuous move. The paper blushes only in her handwriting."""
from spread import *
from folded import foldmap,geography
sigh=get('gestures')['exhale']
@platecache
def handsome():
 # Life-size detail within the page.
 w,h=821,867
 rect(-18,-17,w+36,h+34,P)
 cartouche(-13,-11,w+26,h+22,I,1.12)
 rect(23,29,w-46,h-152,I,3)
 with at():
  clip(26,31,w-52,h-158)
  r=rng(441)
  for j in range(87):
   y=51+j*8
   nib(21,y,298+136*cos(j*.09)+r.uniform(-64,64),y-17,r.uniform(1,3.2))
  sun(625,295,162)
  palm(643,813,1.1,14,detail=False)
  dune(221,801,1131,215)
  dune(622,794,645,257,flip=True)
  boy(469,764,1.63,0)
 for j in [0,1]:
  with at(w*.5,785,1 if j else -1,0,1):
   sprig(253,24,.54,0)
   line(232,24,254,24,I,3)
 text('THE BOY.',w*.5,829,102,I,'b','c',452,46)
def recede(q):
 h=byname['Portrait']['a'];t=q.t;g=q.g
 ex=sigh['onset'];him=word(29,-1)
 push=ease(t,word(28,2)+4,ex+2)
 turn=ease(t,ex+1,ex+24)
 back=ease(t,him+3,him+63)
 x=1013-979*(1-ease(t,h-10,h+89))-58*push-79*turn+128*back
 y=541-145*push+111*turn+52*back
 z=.948+.065*ease(t,h,h+94)+.526*push-.363*turn-.197*back
 ease_in=ease(t,h+68,h+91)*(1-ease(t,word(28,2)+4,ex-1))
 screen(mix(x+13*sin(.023*g),1003+2*sin(.028*g),ease_in),mix(y+6*sin(.021*g),540,ease_in),mix(z,1.013,ease_in),-2.4+2.2*ease(t,h,h+115)+.42*sin(.022*g))
 gutter(94)
 with at(936,103):handsome()
 p=closest(word(28,-1),beats30)
 if t>=p:
  za=seg(t,p,p+54)
  with at(1534,338,1,za*76):
   star(0,0,46+25*sin(pi*za),P,4,.27);star(0,0,38+25*sin(pi*za),I,4,.14)
 line(-830,977,1780,977,I,2)
 line(-1231,985,1770,985,I,1)
 # Witness comes up the outer edge, in a different plane to the engraved sitter.
 go=ease(t,h+53,word(28,1)+8)
 x=279-702*(1-go)
 y=671-65*ease(t,ex+7,ex+46)
 look=.59*ease(t,ex+6,ex+17)+.41*ease(t,ex+25,ex+33)
 with at(x,y,1,-3-4*sin(g*.07)):
  line(-1824,0,169,0,I,4)
  line(-1874,8,148,8,I,2)
  camel(0,0,1.804,go*702/(152*1.804),True,look)
def corner_fan(x,y,c):
 with at(x,y,1.177,-27+c*36):
  q='M0 0 Q-14 -17 -57 -47L15 -114 Q32 -45 0 0Z'
  art(q,C,I,2.1)
  with at():
   cut(q)
   for j in range(6):nib(-54,-69+7*j,38,-66+8*j,1.15)
   cornerp=poly([(-56,-48),(-7,-56),(15,-114)],0xffd1bda3)
   show(cornerp,I,1.4)
   show('M3 -100Q-10 -80 -36 -79L-17 -82 -23 -67Q-4 -77 -6 -90L8 -91',I)
  for j in range(3):
   with at(0,0,1,-9*(j+1)):show('M-57 -48 L-43 -65',I,1.5)
def actor(q):
 f=q.f;t=q.t;h=q.a;start=sigh['onset'];nothing=word(28);mean=word(29,1);seen=word(29,4);him=word(29,5)
 # Two pressure marks beneath the point. One crease becomes the standing pencil rest.
 x=743;y=975;z=1.856
 stop=closest(h+52,beats30)
 u=seg(f,h,stop);x-=991*(1-u)**2
 tx=x-198
 draw=1-ease(f,him+58,him+94)
 # Outer edge of the pencil, which pivots from board to staff about its red lead.
 if f<stop:
  z=mix(1.08,z,smooth(u))
  aa=-5*cos(pi*u)*(1-ease(u,.79,1))
  py=y-19*z
  px,yp=point(x,py,aa,z)
  with live():
   redline(bez(-1762,901,-1177,867,px-391,yp+63,px,yp),1,14)
   fatima(f,x,py,z,aa,'ride',lean=19-47*smooth(u),bend=mix(39+10*cos(pi*kclock(f)),29,ease(u,.79,1)),held=None)
  return
 d=f-stop;step=ease(d,0,19);z=1.856
 with live():
  # The tip slides to its own pencilled socket as she dismounts.
  corner=closest(him+35,beats30)
  blush=seg(f,him,corner-7)
  wipe=ease(f,corner+14,corner+39)
  trem=sin(19*wipe)*sin(pi*wipe)
  px=x-mix(210*z,188,step);py=y-9*z*(1-step)+54*sin(pi*wipe)
  redline(bez(-1351,901,-611,773,130,1001,px,py),1,14)
  an=mix(0,-85,ease(d,7,28))-6*ease(f,start+14,him+12)
  an+=6*wipe+6.86*trem
  # The live drawing is made by the same continuous stroke. Erasing works back along it.
  if blush>0 and wipe<1:
   with at(585,225,1.08,-10):
    redline('M0 51 C-17 30 -98 -2 -61 -53 C-38 -83 -7 -63 0 -41 C14 -86 71 -75 69 -31 Q70 2 -2 49',blush*(1-wipe),10)
   if wipe:
    for j in range(16):
     a=seg(wipe,j/20,1)
     if a>0:nib(571+109*cos(j)*a,235+(200+7*j)*a*a,587+109*cos(j)*a,236+(200+7*j)*a*a,4,alpha(R,.6*(1-a)))
  pencil_tip(px,py,an,z)
  # Fog creeps up her lenses on the recorded exhale. Her hands arrive on "seen him".
  present=ease(f,mean+6,seen)*(1-ease(f,him+5,him+15))
  fan=seg(f,him+5,him+14)*(1-ease(f,him+35,him+47))
  fanrot=sin((f-him)*.61)
  lean=kf(f,stop,-28,stop+20,18,nothing,28,start,25,start+12,14,mean,4,seen,29,him+16,7,corner+7,-3,corner+26,-11,corner+46,8)
  look=kf(f,stop,.97,nothing-25,.85,nothing,.19,word(28,2),1,start+7,.08,mean,.05,seen,.9,him,.23,corner,.73,corner+5,-.4,corner+17,-.3,corner+33,.08)
  tilt=kf(f,nothing,-8,start-5,-11,start+8,3,mean,-4,seen,-12,him,-6,corner-5,4,corner+11,-17,corner+32,3)
  fog=ease(f,start-1,start+7)*(1-ease(f,mean+8,him+35))
  lens=1
  hand1=(104+31*present+5*(1-step)-31*(1-ease(d,0,11)),-260-44*present+26*(1-step)+25*(1-ease(d,0,11)))
  u=seg(d,0,21)
  u1=seg(d,7,21)
  v=seg(d,9,22)
  feet=[(-80+51*smooth(u),-19*(1-u)-25*sin(pi*u),0),(74-46*smooth(u1),-19*(1-u1)-22*sin(pi*u1),0)]
  staffX=(px-x)/z+(-233-18*sin(pi*wipe)-(py-y)/z)/tan(radians(min(-72,an)))
  # She takes the shaft near the heel after the rotation has passed her sleeve.
  h0=mix(mix(-146,-112,ease(d,0,8)),staffX,ease(d,18,28))
  hand2=(mix(h0,82,present)+37*(1-ease(d,0,10)),mix(-233-18*sin(pi*wipe),-209,present)+33*(1-ease(d,0,10)))
  if fan>0:hand2=(mix(hand2[0],-85+13*fanrot,fan),mix(hand2[1],-254+11*fanrot,fan))
  def fan_prop(h,sh):
   if fan>.02:
    with at(*h[1],fan):corner_fan(0,0,fanrot)
  fatima(f,x,y,z,mode='idle',lean=lean,bend=(1-step)*29+11*seg(f,start,start+6)*(1-ease(f,start+6,start+16)),tilt=tilt,glasses=lens,look=look,fog=fog,held=None,feet=feet,targets=[hand1,hand2],grips=[False,present<.2 and d>24],flow=.15+.64*(1-u)+fan*.28,prop=fan_prop,near=1-2*present,knee=-1+2*ease(d,5,16),dismount=1-ease(d,0,11))
  # Fine hand-cut breath marks make the mist readable at phone scale.
  if .04<fog<1 and start+15>f:
   for j in range(3):
    with at(x-104,y-z*335,1,13*j):
     show(quad(-1,-9-j*12,-27-25*fog,-11-j*13,-46-22*fog,-27-j*13),alpha(I,.56*fog),2.9)
def smallgirl(k):
 # A corner flipbook. She grows into the big coat but the pencil is always full length.
 x=1504;y=900
 rect(x-382,y-727,709,783,P)
 cartouche(x-382,y-727,709,783,I,.82)
 line(x-344,y+1,x+295,y+1,I,3)
 z=.70+.782*k
 with live():
  v=1*k
  fatima(124+k*30,x-114+208*k,y,z,mode='walk',phase=v,lean=7,look=.91,glasses=ease(k,.68,.84),held=None,targets=[(89,-206),(-56,-177)])
  px=x-114+208*k+89*z
  pencil_tip(px,y,-90,1.5)
  handpose(px,y-z*206,0,True)
def pages(q,beg,end):
 # The little plate is printed in register on all five leaves.
 # Turn the left corners. Keep the right-hand window visible.
 n=max(0,min(4,bisect_right(beats30,q.t)-303))
 v=seg(q.t,beg,end)
 A.c.clear(P)
 with at():
  screen(985+6*sin(pi*v),558-8*v,1.004+.003*sin(pi*v),.9-1.4*v)
  gutter(962,w=131)
  header(q.g,'THE BEGINNING',6-n,x=1453,w=782,y=116)
  line(63,102,817,102,I,2)
  with at(464,249,.89):
   flourish(0,-68,1.17)
   for j,s in enumerate(['The pencil','was taller','than she was.']):
    text(s,0,149+j*144,112,I,'i','c',811)
   flourish(0,579,1.03)
  smallgirl(n*.25)
  # The riffle uncovers the same corner in the next impression.
  for j in range(4):
   p=seg(q.t,beats30[302+j]-4,beats30[302+j]+12)
   if 0<p<1:
    leaf_edge(-714+688*p,1,False,1,102+105*sin(p*pi),.043*sin(p*pi))
  with at(1475,900):
   for i in range(4):
    u=seg(q.t,beats30[303+i]-4,beats30[303+i]+6)
    if 0<u<1:
     with at(371,88,1,0):
      poly([(-234*u,0),(12,0),(12,-307*u)],I)
      poly([(-233*u,0),(-318*u,-285*u),(12,-306*u)],grad(-259*u,-236*u,0,-155*u,[C,P,0xffaa8966]))
      line(-233*u,0,-318*u,-285*u,I,2)
def storykey(t):
 # Large rectangular key cut into the right of a fold-out.
 rect(722,143,1048,788,P)
 cartouche(722,143,1048,788,I,1.1)
 text('LEGEND',1464,359,120,I,'b','c',486,34)
 flourish(1190,434,1.08)
 for j,s in enumerate(['dunes','well','his']):
  x=980
  y=531+88*j
  if j==0:
   with at(976,y-10,.26):dune(-78,-17,502,114,detail=0);dune(90,4,477,138,flip=True,detail=0)
  if j==1:well(x,y-5,.26)
  if j==2:
   for i in range(6):line(888+33*i,y-18,906+33*i,y-18,I,5.4)
  text(s,1142,y,85,I,'i','l',560)
def legend(q):
 f=q.f;t=q.t;g=q.g
 p=word(30,4);l=word(30,5);birth=word(30,-1)
 a=byname['Key']['a'];b=byname['Key']['b']
 launch=ease(t,l+39,b)
 screen(938+146*launch,534-79*ease(t,p-5,l+8)+71*launch,.902+.132*ease(t,p-9,l+6)+.104*launch,-1+2*launch)
 A.c.clear(P)
 with at(328,521,1,0,1.66):
  clip(-1230,-600,1592,1200)
  foldmap(-151,0,1,1.42,2)
 gutter(674,w=64)
 storykey(t)
 with live():
  # One correcting insertion. The black word was set before she got here.
  if f>=p:
   z=bounce(f-p+1,13)
   with at(982,350,1,-3):
    with at(0,0,1,0,z):hand('PERSONAL',0,0,117,1,0,maxw=407)
   redline('M1179 386L1197 348 1214 385',seg(f,p-1,l-4),10)
  if f>=l:
   redline(quad(1225,395,1420,408,1628,391),seg(f,l,l+9),8)
  x=559;y=912;z=1.092
  # Key the road directly into her point and sign it in the last row.
  dash=ease(f,p-39,p+1)
  redline(bez(-71,813,172,817,229,913,521,912,800,918,851,789,951,802,999,809,1028,793,1086,792),.51+.49*dash,13)
  hand('mine',1284,842,149,ease(f,p-27,p),-4.5,363)
  ang=-71-10*ease(f,p,l+38)-11*ease(f,l+39,b-3)
  arm=(98,-222)
  redline(quad(517,912,576,912,x+z*(arm[0]-arm[1]/tan(radians(ang))),912),1,10)
  # A shoulder turn and a second, much smaller, private checkmark.
  fatima(f,x,y,z,lean=14+11*sin(.09*f),tilt=-8+5*sin(.13*f),look=1-ease(f,l+30,birth),pangle=ang,targets=[arm,(-54,-174)])
  redline('M1415 814L1444 837 1518 760',ease(f,st['Breath']['a']+7,birth+9),8)
def romance(q):
 s=beats30[302]
 end=beats30[308]
 if q.f>=end:legend(q)
 elif q.f>=s:
  pages(q,s,end)
 else:
  recede(q);actor(q)
