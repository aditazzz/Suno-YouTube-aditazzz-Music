from surf import *
from questions import verse_rule
def imprint(t,start):
 d=t-start
 if d<0:return 0
 return 1+.06*exp(-.29*d)*cos(.75*d)
def printline(s,x,y,n,q,at_,width,face='b',dur=20,align='l',c=I):
 # Set the line in words. A steel strike puts each sort on its baseline.
 u=seg(q.t,at_,at_+dur);sz=min(n,width*1000/letters(s,face)[1]);w=length(s,sz,face)
 l=x if align=='l' else x-w*.5
 if u<=0:return
 if u==1:text(s,x,y,sz,c,face,align,width);return
 for part in s.split(' '):
  if (l-(x if align=='l' else x-w*.5))<w*u:
   text(part,l,y,sz,c,face,'l')
  l+=length(part+' ',sz,face)
@platecache
def geography(mark):
 # Fold-out master. All relief and the water mark are continuous across fold lines.
 for i in range(9):
  x=-397+i*72;y=69*cos(.7*i)
  if i%2==0 and i!=6:
   with at(x,y,.39+i*.019):
    for j in range(2):
     dune(j*51,34*j,186,41,detail=0,flip=bool(j))
  if i%2==1 and i<7:palm(x-24,y+52,.148,-7,detail=False)
 for j in range(7):
  p=bez(-90,-175+j*7,-64,-153+j*7,-79,-83+j*7,86,-109+j*7,234,-129+j*7,201,-35+j*7,438,-113+j*6)
  show(p,I,1.1 if j%3 else 2.7)
 for j in range(3):
  p=bez(-440,78+j*7,-345,69+j*7,-303,67+j*9,-283,121+j*7,-216,176+j*5,-117,74+j*5,49,126+j*5)
  show(p,I,1.25 if j else 3)
 compass(-338,-113,66,I,P,I)
 for j in range(27):
  def pt(w):return (-282+18.7*w,51+24*sin(.41*w)-4.5*w)
  if j not in [6,7,8,16]:line(*pt(j),*pt(j+.6),I,3.4)
 with at(258,-26,.221):
  well(0,0,.84)
 dot(202,-45,36,P);star(202,-44,31,I,5,.48,-.16)
 if mark==2:
  flourish(264,72,.68)
 elif mark:
  rect(43,60,395,82,P,0,3)
  text('best thing (so far)',245,118,58,I,'i','c',389)
  show('M206 -9Q187 43 206 59',I,2)
  nib(206,0,220,17,3)
 else:
  rect(117,9,250,66,P)
  line(148,73,361,73,I,1.7)
  for i in range(5):rect(122+45*i,118,44,9,I,i%2)
def foldmap(x,y,unfold=1,scale=1,mark=False,angle=0,thick=True):
 with at(x,y,scale,angle):
  # Six equal leaves foreshortened by hinge angle with alternating lift
  z=.18+.82*unfold;rise=92*sqrt(max(0,1-z*z))+11
  if thick:
   rect(-468*z+13,-173,936*z,387,alpha(I,.23),0,3,14)
  for j in range(6):
   u=-468+156*j;v=rise*(1 if j%2 else -1)
   with at(z*u,-v*.5,z,0,1):
    A.c.skew(0,v/156);A.c.translate(-u,0)
    rect(u,-190,157,380,P)
    with at():
     clip(u-.2,-190,156.4,380)
     geography(mark)
     rect(-457,-180,914,360,I,2)
     rect(-450,-174,900,348,I,1)
     rect(u,-190,156,380,grad(u,0,u+156,0,[alpha(I,.04),alpha(I,.16+.18*(1-unfold))] if j%2==0 else [alpha(I,.16+.18*(1-unfold)),alpha(C,.21)]))
    line(u,-190,u,190,alpha(I,.59),1.1)
    line(u,-190,u+156,-190,I,2);line(u,190,u+156,190,I,2)
    if j==5:line(u+156,-190,u+156,190,I,2)
def fold_ground(x,y,sz,ang,side=False):
 v= -223;u=88
 p=u-v/tan(radians(ang))
 px=x-p*sz if side else x+p*sz
 redline(bez(-94,y+70,121,y+91,161,y+2,px,y),1,11)
 return px
def atlas(q):
 g=q.g;f=q.f;t=q.t;u=q.u
 x=928+120*u;screen(x,518+96*u,.923+.15*u+.008*q.k,-2.5+2.2*u)
 gutter(34)
 header(g,'THE OUTWARD JOURNEY',9,y=123)
 # Folio is a foldout. It opens behind his hand rather than bending his drawing.
 bx=942-141*u
 with at(bx,178):
  portrait(854,639,0,'')
  for j in range(5):nib(636,452+j*7,751+j*11,425+j*5,2.5,I)
 line(146,926,1787,926,I,2.8)
 for j,L in enumerate(['The boy arrived','with a map of','the whole world.']):
  printline(L,441,219+64*j,66,q,q.a+6*j,535,'b',10,'c')
 h=st['Map'];a=ease(t,q.a-2,h['a']+18) if t<=h['a'] else mix(ease(h['a'],q.a-2,h['a']+18),1,ease(t,h['b'],h['b']+18))
 # printed hands stamped at the fold
 width=.18+.82*a
 mx=1304-68*u;my=676
 angle=180*(1-ease(t,word(2,4),word(2,7)))
 # A real flip about a transverse fold for a map too broad to swing in plane.
 if t<word(2,4):angle=180
 k=seg(t,word(2,5),word(2,8));vc=abs(cos(k*pi));sx=1.03
 left=mx-sx*468*width
 # The two knuckles stay in his plate, behind the map, when it fans out.
 gripheight=my-43
 fore=mx
 if vc<.85:
  for j in [-1,1]:
   line(fore+j*116,gripheight-66,fore+j*203,gripheight+11,I,29)
   for ii in range(3):nib(fore+j*(108+ii*6),gripheight-74,fore+j*(188+ii*6),gripheight+5,2.3,P)
   handpose(fore+j*205,gripheight+11,0,True)
 with at(mx,my,1,0,.022+.978*vc):
  foldmap(0,0,a,sx,False,180 if k<.5 else 0)
 # Printed finger tips curl over the edge at the two inner valley folds.
 if vc>.91:
  for j in [-1,1]:
   pos=mx+j*156*sx*width
   ridge=11+92*sqrt(max(0,1-width*width))
   yp=my-(190+.5*ridge*(1 if k<.5 else -1))*vc*sx
   for n in range(4):
    dx=pos-17+11*n
    with at(dx,yp+4+2*sin(n*1.29),1,-4):
     rect(-5,-11,12,26,P,0,5)
     rect(-5,-11,12,26,I,2,5)
     line(-1,3,4,3,I,1)
 with live():
  # Two planted strides happen against the frozen fold.
  phase=seg(f,q.a+3,h['b']+6)*1.03
  x=362+phase*232*1.24;y=924;z=1.24
  lean=5+23*ease(f,h['a']+6,h['b'])-13*ease(f,word(2,7),word(2,10))
  tip=x+(-93+203/tan(radians(-81)))*z
  redline(bez(-90,976,72,978,121,928,tip,y),1,11)
  grip=(-93,-203);an=-81.0
  pencil_tip(x+(grip[0]-grip[1]/tan(radians(an)))*z,y,an,z)
  reach=ease(f,word(2,4),word(2,5)+4)*(1-ease(f,word(2,8),word(2,10)))
  tx=mix(92,min(132,(left-x)/z),reach);ty=mix(-195,(my-y)/z+28*cos(k*pi),reach)
  fatima(f,x,y,z,mode='walk',phase=phase,targets=[(tx,ty),grip],grips=[reach>.59,True],held=None,look=1-ease(f,word(2,7),word(2,8)),lean=lean,tilt=-5+11*sin(.09*f))
def drink(x,y,z,pose):
 with at(x,y,z):
  rect(-388,-546,777,559,P)
  with at():
   clip(-367,-525,735,515)
   if pose==1:
    for i in range(73):nib(-395,-505+i*5,176-123*sin(i*.024),-505+i*5,2.7-i*.028)
    dune(-111,-19,858,208)
    well(253,-4,.78)
   else:
    sun(62,-324,179)
    for j in range(39):nib(-347,-37-j*5,369,-37-j*5,2.4-j*.04)
   boy(-44,2,1.1,pose)
   if pose==1:
    # The cup meets his profile, four knuckles under its rim
    show('M32 -97L137 -146 73 -273',I,48)
    for j in range(5):nib(121+j*4,-138,61+j*4,-240,2,P)
    with at(41,-292,1.12,-22):
     art('M-21 -20L46 -20 34 30 -8 30Z',P,I,4);rect(-25,-26,72,8,I,0,3)
     for j in range(8):nib(-17+j*4,-14,-7+j*4,29,2.4,I)
     handpose(28,16,96)
   if pose==2:
    for j in range(8):star(156+96*sin(j*4),-208+159*cos(j*4),12+6*sin(j),I)
  cartouche(-388,-546,777,559,I,.9)
def water(q):
 f=q.f;t=q.t;u=q.u
 screen(942+91*u,562-60*u,1.017+.054*u+.016*q.hit,1.8-3.1*u)
 gutter(45)
 header(q.g,'THE WELL',10,y=125)
 stage=1 if t<closest(word(3,4),beats30) else 2
 with at(1235-50*u,791,imprint(t,closest(word(3,4),beats30)) if stage==2 else 1):
  drink(0,0,.99,stage)
 # Catch the tail of the deep sigh. The next impression settles the page.
 for i,l in enumerate('sigh.'):
  if t<word(3,2):
   with at(1214-16*(t-q.a)-i*42,464-4*(t-q.a)+35*sin(i),1,-5*(t-q.a)+i*28):text(l,0,0,65,I,'i',rim=4)
 for i,s in enumerate(['He stayed for the water.','Then for the light.']):
  printline(s,470,271+i*67,61,q,word(3,i*4),622,'b',18,'c')
 x=461+48*sin(pi*q.v);y=906
 with live():
  line0=fold_ground(x,y,1.26,-95)
  fatima(f,x,y,1.26,lean=8+10*cos(q.v*pi),look=1-.92*ease(f,word(3,-1),q.b),tilt=5+7*sin(pi*q.v),pangle=-95,targets=[(88,-223),(-52,-172)])
 line(131,907,1756,907,I,2)
 text('Fig. 8.',1163,886,57,I,'i')
def best(q):
 f=q.f;t=q.t;g=q.g;u=q.u
 screen(844+207*u,552-51*u,.926+.176*u,-6+5*u)
 gutter(87)
 header(g,'THE DISCOVERY',11,y=102)
 with at(0,9*sin(pi*u)):
  foldmap(1163,551,1,1.34,t>=closest(word(4,4),beats30),-4)
 with live():
  # running point at the lower margin, a look at the qualifying phrase
  x=335;y=911
  lean=9+23*ease(f,word(4,4)-9,word(4,5))
  fold_ground(x,y,1.48,-97)
  fatima(f,x,y,1.48,lean=lean,look=.97-.97*ease(f,word(4,7),word(4,9)),tilt=11-21*ease(f,word(4,7),word(4,9)),pangle=-97,targets=[(88,-223),(-46,-193)])
 line(182,912,1817,912,I,2)
 flourish(1274,873,.94)
def citation(q):
 f=q.f;t=q.t;u=q.u;a=st['Desert']['a']
 # Move the entire justified forme after his arm. It hangs in the act of departure.
 screen(973+17*u,503+69*u,.917+.081*u+.008*q.k,-1.8+1.9*u)
 gutter(59)
 header(q.g,'A MATTER OF NECESSITY',12)
 dx=380*seg(t,word(5,0),a+1)**1.65
 with at(dx,0):
  with at(1080,154,.92):
   portrait(786,596,3,'')
  for j,s in enumerate(['He raised his arm.','There lay the road,','just over the hill.']):
   printline(s,795,242+j*67,61,q,q.a+j*7,500,'i',14,'c')
  for j in range(3):nib(751,512+j*14,1047,485+j*17,2.9)
  if dx>41:
   for i,ch in enumerate('east'):
    with at(1031-i*59+dx*.26,550-i*27,1,dx*.2+i*18):text(ch,0,0,70,I,'i')
 # Keep his exact alibi in the margin for her reply.
 printline('The desert won’t let him stay.',1026,794,84,q,word(5,2),1041,'b',17,'c')
 x=485+135*ease(f,q.a,a);y=922
 with live():
  # Walk on the white to the left of the questionable sentence.
  x=316
  fold_ground(x,y,1.4,-93)
  fatima(f,x,y,1.4,pangle=-93,lean=12+6*sin(f*.094),look=.9-.8*ease(f,a+8,a+28),targets=[(88,-223),(-49,-186)],tilt=-8*ease(f,a,a+17))
  hand('[citation needed]',1041,923,132,seg(f,a-2,a+24),-4,maxw=917)
  redline(bez(805,817,929,823,1013,810,1154,812),seg(f,a+17,a+25),7)
 line(119,923,496,923,I,2)
def verse(q):
 A.c.clear(P)
 {'Atlas':atlas,'Water':water,'Asterisk':best,'Citation':citation}[q.key](q)
