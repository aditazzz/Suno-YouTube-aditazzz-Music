"""Plate XII. A double reading of the very same stars."""
from chart import *
from penmanship import written
# Meridian coordinates. Nodes lie in the same celestial sphere through both readings.
pins={
 'crown':(740,144),'curl':(638,180),'temple':(818,194),'nose':(846,248),'chin':(792,294),
 'nape':(689,279),'shoulder':(670,335),'throat':(781,337),'belt':(708,523),'hip':(608,529),
 'elbow':(544,433),'palm':(632,493),'knee':(721,690),'sole':(793,821),'heel':(669,806),
 'knee2':(603,685),'toe':(575,813),'hem':(499,730),'sleeve':(854,422),'wrist':(765,523),
 'flask':(838,519),'base':(812,617),'lip':(885,591),'trail':(263,733),'foot':(414,795),
 'cap':(1007,721),'crest':(1115,659),'arm':(452,278),'finger':(302,327),'arm2':(947,348),
 'finger2':(1062,295),'tail':(341,527),'crest2':(875,760),'arc':(264,512),'knot':(502,175)
}
old=[
 'chin throat sleeve wrist belt hip shoulder nape curl crown temple nose chin',
 'shoulder elbow palm belt wrist flask lip base wrist',
 'belt base sole heel toe hem hip','knee2 toe','knee heel','knee sole','hem knee2 knee base',
 'curl knot','knot arm finger','trail foot toe','heel crest2 cap crest','sleeve arm2 finger2','hip tail arc']
# Body is pitched to the right, both arms spread against the board.
new=[
 'crest cap crest2 sole heel toe foot trail',
 'foot hem hip belt lip crest2','wrist belt hip elbow shoulder',
 'shoulder throat wrist',
 'shoulder arm finger','throat arm2 finger2',
 'throat chin nose temple crown curl nape shoulder','curl knot','elbow tail arc']
def path_starbranch(label):
 return poly_path([pins[n] for n in label.split()])
def dotted(names,weight,ink,style):
 for l in names:
  p=path_starbranch(l);m=sk.PathMeasure(p,False);length=m.getLength()
  rr=math.ceil(length/16)
  for i in range(rr):
   pos,dr=m.getPosTan((i+.25)*length/rr)
   dot(pos.x(),pos.y(),weight,ink)
def waiting():
 # The engraver's demure invention. The face has no borrowed identity.
 with at():
  p='M687 279Q638 231 658 180Q704 134 758 152Q815 161 817 206L842 246L819 254Q814 292 782 293L775 329Q757 345 707 325Z'
  show(p,N);show(p,P,3.1)
  show('M773 226Q789 235 802 224M803 224L809 219M777 213L798 211M795 265Q805 262 813 265',P,3)
  show('M748 170Q719 225 697 226Q687 257 716 299Q678 318 659 295L655 235Q649 167 704 158',N)
  for j in range(6):
   show(bez(770-j*15,160,730-j*19,239,662-j*8,188,662-j*14,264,639-j*17,335,660-j*16,352,679-j*12,350),P,1.72)
  p='M702 310L779 334L812 378Q775 464 738 519Q797 599 813 705L838 801Q719 841 660 795L620 821L506 749Q533 615 605 521L596 349Z'
  show(p,N);show(p,P,2.8)
  for j in range(18):
   show(quad(619+6*j,522,558+14*j,650,540+15*j,744+58*sin(j*.16)),alpha(pale,.68),1.8 if j%4 else 3.4)
  for j in range(6):nib(644+11*j,373,661+7*j,485,2.6,P)
  for p in ('M615 358L544 433 633 493 750 512','M765 360L854 422 765 523'):
   show(p,P,39);show(p,N,33)
  with at(829,573,1.45,9):
   with at(-12,2):jug(0,0,1)
  line(617,499,755,522,P,5)
  show('M533 748Q627 810 663 787L762 803',P,5)
def sailor():
 # Ink under the asterism, incomplete until the last vertex.
 p='M585 358L665 300L775 313L838 376Q775 395 765 431L730 508L640 527L594 460Z'
 show(p,N);show(p,nightred,4)
 # Head in profile, loose curls cut horizontally, one round lens of the glasses.
 p='M703 290Q639 252 669 183Q701 128 779 161Q814 177 817 213L845 246L812 249Q804 301 765 285L744 332L670 318Z'
 show(p,N);show(p,P,3)
 for j in range(7):
  show(bez(781-12*j,165-1.4*j,697-8*j,199+11*j,700-48*j,131+9*j,621-17*j,164+14*j,552-23*j,197+16*j,523-30*j,118+10*j,491-19*j,146+14*j),P,2.1 if j%2 else 3.2)
 dot(789,214,24,P);dot(789,214,17,N);line(765,211,717,200,P,4);nib(783,218,795,205,4,P)
 show('M779 264Q799 277 812 261',P,2.9)
 show('M680 501Q541 590 352 507L532 457L520 424Q563 464 631 441',N)
 for j in range(11):show(quad(688,490,541,586-11*j,350+j*12,503-5*j),P,1.4)
 # Standing on two points of the remaining board.
 for branch in ['shoulder arm finger','throat arm2 finger2','hip hem foot','belt lip crest2']:
  m=path_starbranch(branch)
  show(m,N,46 if 'arm' in branch else 70)
  show(m,P,2.9)
  with at(4,-8):show(m,P,1.4)
 for j in range(6):
  nib(676+9*j,494,819+7*j,576,3,P)
  nib(560+9*j,554,465,739+3*j,2,P)
 show('M267 737Q542 891 1006 721Q1096 698 1119 652Q1093 722 1015 747Q551 945 265 753Z',nightred)
 for j in range(4):show(quad(251,784+17*j,610,963+13*j,1231,678+31*j),alpha(P,.79-j*.16),2.65)
def stellar(q):
 f,t=q.f,q.t
 a=beats30[178];b=beats30[182];strike=beats30[183];take=beats30[184]
 # An establishing exposure, a low pass through the name, then a wide recoil.
 pan=ease(t,b-9,strike+6)
 bend=ease(t,take-2,beats30[186])
 out=ease(t,beats30[187],beats30[189])
 u=seg(t,a,q.b)
 s=seg(t,a,beats30[194])
 z=1.025+.05*sin(4*pi*s)+.72*pan+.21*bend-1.01*out+.016*q.k
 cx=934+377*pan-624*bend+270*out+28*sin(t*.061)
 cy=492-50*pan+148*bend-116*out
 still=1-ease(t,a+34,b+3)+ease(t,beats30[189],beats30[190])
 z=mix(z,1.001-.052*out+.002*sin(.087*t),still)
 cx=mix(cx,958+4*sin(.069*t),still)
 cy=mix(cy,493+3*cos(.056*t),still)
 night(q,mix(-6+5.1*s+4.4*pan-6.3*bend+3*out,-.57,still),z,cx,cy)
 with at(712,483,.86,-5+15*s):
  A.c.translate(-963,-612)
  with at(op=.49):globe()
 moon(1702,131,.52,18*s);moon(87,644,.41,17-43*s)
 # Printed title on its own inset of indigo paper.
 sz=125
 tx,ty=1469,489
 with at(1478,455):
  rect(-294,-168,592,366,radial(0,0,340,[N,alpha(N,.14)]),0,61)
  flourish(0,-211,1.11,P)
  text('THE',0,-105,87,P,'b','c',314,195)
  text('WAITING',0,38,sz,P,'b','c',620,36)
  text('GIRL',0,238,sz,P,'b','c',420,71)
  flourish(0,296,1.13,P)
 # The print moves in impressions, the red marks have their own continuous clock.
 m=seg(t,beats30[184],beats30[189])
 if m<.55:
  with at(op=1-ease(m,.03,.45)):waiting()
 if m>.38:
  with at(op=ease(m,.38,.99)):sailor()
 dotted(old,2.73,alpha(P,1-.946*ease(m,.09,.68)),0)
 lengths=[]
 for j,l in enumerate(new):
  p=path_starbranch(l);lengths.append(sk.PathMeasure(p,False).getLength())
 run=sum(lengths)*m
 for j,l in enumerate(new):
  p=path_starbranch(l)
  draw=sat(run/lengths[j]);run-=lengths[j]
  if draw:
   trace(p,draw,nightred,7 if j else 10)
   if draw<1:
    pos,dr=sk.PathMeasure(p,False).getPosTan(lengths[j]*draw)
    sidereal(pos.x(),pos.y(),38)
 for i,(name,(x,y)) in enumerate(pins.items()):
  if i%4:star(x,y,13.8+2*sin(i+t*.13),P,5,.37);dot(x,y,3,N)
  else:sidereal(x,y,17.5+2*cos(i+t*.19))
 with live():
  # Her road strikes the label at mid-height and wraps around the sign.
  touch=strike-9
  atname=ease(t,touch,strike+7)
  rx=1164+707*seg(f,touch,strike+8)+689*seg(f,strike+8,take+9)
  rr=bez(-357,914,82,726,307,1143,876,867,1054,773,1021,457,1166,452)
  if f<touch:
   # Approach on the lower limb of the chart, hooked upward to the label.
   pm=sk.PathMeasure(rr,False);p=seg(f,a-12,touch)
   v,d=pm.getPosTan(pm.getLength()*p)
   rx,ry=v.x(),v.y();ang=degrees(atan2(d.y(),d.x()))*.61
   redline(rr,p,11,nightred)
  else:
   redline(rr,1,11,nightred)
   ang=0;ry=452
   redline(quad(1163,452,1540,451,1870,445),seg(f,touch,strike+8),12,nightred)
  if f<=take:
   rz=.733+.22*(1-pan)
   r=radians(ang)
   ax=rx+rz*(210*cos(r)+10*sin(r));ay=ry+rz*(210*sin(r)-10*cos(r))
   with keyline(ax-496,ay-649,996,914,4.2):
    rider(q,ax,ay,ang,rz,pi*kclock(f),lean=12+24*sin(pi*seg(t,a,b)),bend=9)
  if f>take:
   redline(bez(1857,446,2190,414,1928,917,1475,900,1262,896,1131,754,1115,659),seg(f,take,take+12),9,nightred)
  # Her corrected name comes last, once there is a board under the stars.
  with at(1485,569,1,-3.5):
   text('Surfer',0,0,142,nightred,'w','c',501,reveal=seg(f,beats30[188],beats30[190]),weight=2)
