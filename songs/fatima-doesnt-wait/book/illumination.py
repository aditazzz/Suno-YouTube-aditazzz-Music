from interrupt import suspended
"""The pullback and the first gold. All miniature cuts grow outwards from the planted point."""
from volume import *
from popstage import PALE,LEAF,BRONZE,goldsun,glints
from folded import imprint
from spread import column
begin=byname['Gravity']['a'];untold=byname['Blank']['a'];plant=word(33,1);dream=byname['Leaf']['a'];threshold=byname['Latch']['a']
home=st['Home']
@platecache
def leftpage(finish=True):
 with at(969,0):
  header(1,'HIS ROAD',62,x=-430,w=591,y=183)
  if finish:
   with at(-700,234,.88):portrait(648,441,3,'')
  else:
   compass(-393,399,144,I,P,I)
  for j,l in enumerate(['He had the morning to himself.','He could go as far as he liked.','He chose the road with a bend','in it. It promised a surprise.']):
   text(l,-691,702+j*45,39,alpha(I,.21),'b','l',554)
  flourish(-418,893,.69)
def silence():
 # Centre the line over the narrow untouched space. It is the only
 # reading on the spread, and never exceeds the untrimmed right leaf.
 text('This page',0,-126,81,I,'i','c',623)
 text('intentionally',0,-48,81,I,'i','c',623)
 text('left blank.',0,31,81,I,'i','c',623)
def story(q):
 t=q.t
 desk();volume()
 u=ease(t,word(31,1),word(31,-1))
 # The lamp, the letters and the ornament all take his side.
 while_=ease(t,word(32),word(32,2))
 lampx=mix(1397,549,u)
 deskshine(lampx,437,968,.48)
 if t<untold:
  from drifting import pull
  pull(q)
 else:leftpage()
 if t>=untold and t<plant:
  z=imprint(t,untold)
  with at(1346,390,z):
   silence()
 # The route narrows to a thread and stops exactly at the lead.
 x=1282;y=814;sc=.79
 lean=5-9*ease(q.f,untold,word(32,-1))
 if t<plant:
  with live(),keyline(944,354,710,563,5):
   a=-93+5*ease(q.f,dream,plant)
   h=max(0,1-ease(q.f,plant-11,plant))
   grip=(89,-213-18*h)
   u0=grip[0]-grip[1]/tan(radians(a))
   tx=x+u0*sc
   redline(bez(-435,1092,425,1029,607,1182,872,953,986,858,1077,826,tx,y),1,7.5)
   # Lift and jab the point.
   dy=47*sin(pi*seg(q.f,plant-21,plant))
   pencil_tip(tx,y-dy,a,sc)
   fatima(q.f,x,y,sc,lean=lean+20*ease(q.f,plant-9,plant),bend=12*ease(q.f,plant-7,plant),look=.77-.7*ease(q.f,untold,word(32,3))+.79*ease(q.f,dream,plant),tilt=-6*ease(q.f,word(32,0),word(32,-1))+13*ease(q.f,dream,plant),targets=[(grip[0],grip[1]-dy/sc),(-43,-183)],grips=[True,False],held=None)
def leafsprout(k,z=1,sheen=0):
 # A pair of acanthus lobes around the spine of each new growth.
 for j in (-1,1):
  with at(0,0,z*j,0,z):
   p='M0 0Q7 -23 24 -31C42 -43 31 -60 43 -62C51 -49 35 -41 49 -29 Q33 -3 0 0Z'
   show(p,shiny(-4,1,47,-64,sheen));show(p,BRONZE,1.25)
   show('M0 0Q17 -15 39 -42M17 -6L30 -15M21 -8L34 -17',BRONZE,1.21)
   show('M9 -8Q26 -25 28 -33',P,2)
def blossom(x,y,r,p):
 with at(x,y,r/29,p):
  for j in range(6):
   with at(0,0,1,j*60):
    show('M0 -4C-23 -15 -7 -24 0 -33Q20 -17 0 -4Z',LEAF)
    show('M0 -7L0 -23',BRONZE,1.4)
  dot(0,0,9,I);dot(0,0,5,PALE)
def grow(x,y,k,t):
 with at(x,y):
  for side in [-1,1]:
   with at(0,0,side,0,1):
    gold=shiny(42,1,299,-567,t*.124)
    q=bez(0,0,93,130,308,151,306,-96,305,-339,365,-505,235,-590,157,-658,30,-592,0,-655)
    trace(q,k,BRONZE,10);trace(q,k,gold,8.3)
    p=sk.PathMeasure(q,False)
    for j in range(22):
     l=(j+1)/23
     if k<l:break
     loc,tan0=p.getPosTan(p.getLength()*l)
     a=degrees(atan2(tan0.y(),tan0.x()))+90
     s=ease(k,l,l+.05)
     if j%4==1:blossom(loc.x(),loc.y(),22*s,t*1.17)
     else:
      with at(loc.x(),loc.y(),.517*s,a):leafsprout(j,1,t*.098+j)
    trace(bez(12,14,217,89,265,12,263,-67,262,-143,352,-323,263,-510,229,-598,82,-522,4,-611),k,G,3.1)
    if k>.09:
     for j in range(6):
      with at(112+j*30,56+22*sin(.46*j),.55*ease(k,.1,.24),4+2*j):sprig(-44,-15,.34,12,BRONZE)
@platecache
def illuminated():
 # Gold and ink marine block and skyline. No lettering left behind on her side.
 with at(1348,498):
  goldsun(49,-154,107,.04)
  for i in range(19):
   star(111+107*sin(i*2.31),-159+63*cos(i*1.09),3+i%10,BRONZE,4,.24,i)
  palm(173,194,.5,12,I,PALE,27,False)
  city(-245,-32,.96,I,PALE,37)
  for j in range(3):
   dune(-51+161*j,21+j*17,544,107-j*12,BRONZE,PALE,0,j%2)
  # white-capped sea on the left, a paper sail
  for j in range(7):
   yy=68+j*15
   for i in range(6):
    x=-287+i*53+8*cos(float(j))
    q=bez(x,yy,x+13,yy-6,x+24,yy-4,x+31,yy-19,x+31,yy-6,x+44,yy,x+57,yy)
    show(q,I,3.1);show(quad(x+17,yy+6,x+31,yy+5,x+34,yy-4),D,1.6)
  with at(-188,105,1,-7):
   art('M-53 -23L47 -23 31 -2 -29 0Z',G,I,2.3)
   art('M-2 -28L-2 -115 44 -28Z',P,I,2.4)
   show('M-9 -94 Q-54 -68 -41 -36L-9 -31Z',I)
   show('M-27 -38Q-28 -63 -14 -76',P,1.4)
  p=bez(-1,316,174,292,212,204,146,169,86,136,204,87,120,51)
  show(p,BRONZE,30);show(p,LEAF,27);show(p,P,14);redline(p,1,4)
  with at(187,73):compass(0,0,45,BRONZE,P,I)
def gilded(q,actor=True):
 f=q.f;t=q.t
 k=seg(t,plant,threshold)
 open_=ease(t,plant,closest(word(33,-1),beats30))
 k1=sat((t-plant+1)/19)
 z=1
 if t<plant:return
 # Impact peels away the original printed sentence in small outward flakes.
 appear=ease(t,plant,plant+32)
 d=t-plant
 if appear<1:
  with at(1346,390,1,0,op=1-appear):silence()
 radialspot=radial(1347,814,8+k1*734,[alpha(0xffffe196,.71),alpha(G,.21),alpha(G,0)])
 rect(975,133,736,827,radialspot)
 with at():
  clip(993,128,705,819)
  if k>.14:
   with at():
    cut(sk.Path.Circle(1347,814,12+ease(k,.14,.91)*756))
    illuminated()
  grow(1347,814,open_,t)
  rng1=rng(945)
  for j in range(113):
   a=rng1.uniform(-2.93,-.21)
   y=rng1.uniform(222,949)*ease(k,.0,.49)
   t0=rng1.uniform(.6,1.21)
   dx=y*cos(a)*.6;dy=y*sin(a)
   sz=rng1.uniform(3,14)*min(1,(d+1)*.27)*(1-.7*ease(k,.4,1))
   with at(1347+dx,814+dy+17*cos(.15*t+j),1,-41+t*t0*6):rect(0,0,sz,sz*.55,PALE if j%3 else D)
  if k<.35:
   with at(1347,814,.4+1.75*ease(k,0,.24)):
    star(0,0,61*(1-ease(k,.26,.35)),G,9,.55)
    star(0,0,86*(1-ease(k,.26,.35)),C)
  if k>.73:star(1347,159,22*ease(k,.73,1),G)
 if actor:
  with live():
   redline(bez(-435,1092,425,1029,607,1182,872,953,986,858,1077,826,1347,814),1,7)
   with keyline(922,129,775,878,5):
    fatima(f,1282,814,.79,lean=17-32*ease(k,.035,.33)+11*sin(k*pi),bend=12*(1-ease(k,.035,.24)),tilt=10-27*ease(k,.03,.39),look=.82-.78*ease(k,.65,.97),targets=[(89,-213),(-41-55*ease(k,.26,.85),-185-49*ease(k,.3,.74))],pangle=-88,flow=.15+.22*k1)
from shutter import stage as climb
def book(q):
 t=q.t;f=q.f;u=q.u
 if q.key=='Latch':climb(q);return
 # First full view of the binding. Fall back past his plate to the untouched rectangle.
 if q.key=='Gravity':
  x=mix(1355,956,ease(t,begin,word(31,2)))
  y=mix(509,553,ease(t,begin,word(31,2)))
  z=1.505-.623*ease(t,begin,word(31,3))+.033*u
  roll=-7.3+10.6*u
 elif q.key=='Blank':
  x=mix(956,1352,ease(t,untold,word(32,-1)+34))
  y=mix(553,504,u)
  z=.915+.559*ease(t,untold,word(32,-1)+48)+.032*u
  roll=3.3-3.72*ease(u,.04,.54)
 else:
  x=1352-17*u
  y=504+83*sin(pi*u)*ease(t,plant,plant+28)
  z=1.498+.058*ease(t,dream,plant)-.515*ease(t,plant,threshold)
  roll=-.42-5.78*u
 screen(x,y,z,roll)
 story(q)
 if t>=plant:gilded(q)
