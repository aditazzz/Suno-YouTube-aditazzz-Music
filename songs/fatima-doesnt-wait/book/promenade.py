"""The travelling verses. Coordinates belong to the printed landscape, not the lens."""
from folded import *
from penmanship import written
def track(t,x,drift,k):
 return x+drift*(t-k)
def step_x(f,a,x,scale,pace=1):
 return x+116*scale*pace*(kclock(f,beats30)-kclock(a,beats30))
def railway(x1,x2,y):
 line(x1,y,x2,y,I,2.3)
 for x in (x1,x2):star(x,y,12)
def pathend(cx,y,ang,h,z):
 return cx+z*(h[0]-h[1]/tan(radians(ang)))
def journey(x,y,line_y):
 redline(bez(-520,line_y+49,mix(-520,x,.39),line_y+3,mix(-520,x,.54),line_y-33,x,y),1,10)
def stroll(q,x,y,z,ang,phase,grip=(-79,-204),target=None,reach=0,lean=7,look=.87,tilt=0,flow=.4,bend=0,prop=None,fg=False):
 f=q.f
 target=target or (90,-191)
 xh=pathend(x,y,ang,grip,z)
 d=cos(tau*phase)
 hand1=(mix(32-46*d,target[0],reach),mix(-201+13*d,target[1],reach))
 with live(),keyline(x-600,y-681,1147,886,3.7):
  if not fg:pencil_tip(xh,y,ang,z)
  fatima(f,x,y,z,mode='walk',phase=phase,lean=lean,look=look,tilt=tilt,flow=flow,held=None,prop=prop,targets=[hand1,grip],grips=[reach>.68,True],bend=bend)
 return xh
def crossing(q):
 f,t,g,hh=q.f,q.t,q.g,st['Map']
 z=1.245;phase=(kclock(f,beats30)-46)*.5
 x=247+232*phase*z;y=932
 # He has been furnished with a map four times his size, upside down.
 u=q.u
 m=ease(t,hh['b'],q.b-5)
 screen(753+574*m+3*sin(.05*g),537-33*m,1.011+.055*m+.003*cos(g*.07),-.55+1.4*m)
 gutter(-95);header(g,'THE OUTWARD JOURNEY',9,x=1040,w=1990,y=97)
 railway(45,2180,y+1)
 if t<beats30[51]:
  printline('He came with a map.',463,274,99,q,q.a,917,'b',13,'c')
 with at(1548,155,1):
  with at(-383,0):
   portrait(766,640,0,'')
 # The top edge is a real hinge. Rotate the print over once about that axis.
 f0=beats30[51];f1=beats30[53]
 a=(g-clock(q.a))/(clock(f0)-clock(q.a))
 op=.126+.874*smooth(a)
 k=ease(t,f0,f1)
 mx=1600-29*op;my=590-139*ease(t,hh['b'],f0+15)+204*ease(t,f0+14,f1)
 width=.18+.82*op
 v=cos(k*pi)
 sy=.014+.986*abs(v);sx=1.138
 left=mx-sx*468*width
 with at(mx,my,1,0,sy):
  foldmap(0,0,op,sx,False,180 if k<.5 else 0)
 if sy>.35:
  for sign in [-1,1]:
   pos=mx+sign*156*sx*width
   ridge=11+92*sqrt(max(0,1-width*width))
   yp=my-(190+.5*ridge*(1 if k<.5 else -1))*sy*sx
   for n in range(4):
    with at(pos-17+11*n,yp+3+2*sin(n*1.29),1,-4):
     rect(-5,-11,12,26,P,0,5);rect(-5,-11,12,26,I,2,5);line(-1,3,4,3,I,1)
 # Loose sorts blow off the set line on the intake.
 stamp=closest(word(2,-1),beats30)

 for i,l in enumerate('sigh.'):
  if t>=beats30[52]:
   d=max(0,t-stamp+7-i)
   with at(1707+i*47+14*d,902-15*d+39*sin(.22*d+i*.5)*sat(d*.5),1,9*d):text(l,0,0,39,alpha(I,.4),'i',rim=4)
 reach=ease(f,f0-10,f0)*(1-ease(f,f0+12,f0+23))
 # Pinch the folded corner and run the fingers up the seam. The page
 # has left the hand by the time it is edge-on to the camera.
 pinch=ease(f,f0-1,f0+10)
 px=left+34+110*pinch
 py=my+(117+29*pinch)*v
 if 0<t-f0+7<23:
  with at(left,my,1,0,sy):
   fold=ease(t,f0-7,f0)*(1-ease(t,f0+12,f0+16))
   with at(3,208,fold):
    poly([(0,-121),(157,0),(0,0)],alpha(I,.23))
    art('M0 -121 L151 0 L147 -110Z',P,I,2.6)
    for ii in range(5):nib(12+19*ii,-109+17*ii,34+16*ii,-112,1.55)
 tx=(px-x)/z
 ty=(py-y)/z
 # Fully extend her arm into the turn. Her body ducks under the rising map.
 tx=max(68,min(129,tx))+44*sin(pi*seg(f,f0+12,f0+22))
 ty=max(-359,min(-177,ty))
 duck=sin(pi*seg(f,f0-9,f0+12))
 lean=8+19*duck-15*ease(f,f0+1,f0+15)
 hand2=(-84,-211+8*cos(tau*phase)+23*duck)
 ang=-81+7*sin(tau*phase)
 with live():journey(pathend(x,y,ang,hand2,z),y,y)
 stroll(q,x,y,z,ang,phase,hand2,(tx,ty),reach,lean,.96-.78*ease(f,f1-7,f1+9),7-21*reach,flow=.32+.29*duck,bend=27*duck)
def on_the_rail(q):
 f,t,g,u=q.f,q.t,q.g,q.u
 # The top rail of the second impression is now her bench.
 x0=497;ledge=481
 z=1.276
 stamp=closest(word(3,4),beats30)
 zoom=ease(t,q.a,beats30[55])
 screen(674+263*zoom+8*u,529-206*(1-zoom)+9*u,1.105-.093*zoom+.004*q.k,-1.9+1.7*zoom)
 gutter(-172)
 header(g,'WATER AND LIGHT',10,x=1150,w=1364,y=120)
 ledgeW=1150
 xx0=588
 with at(744,995):
  # Stamped change on the second "stayed". Rail stays under her.
  rect(-588,-514,1176,525,P)
  with at():
   clip(-565,-490,1131,478)
   with at(243,-7,1.03):
    if t<stamp:
     for j in range(65):nib(-843,-478+6*j,156+119*sin(j*.03),-478+6*j,2.4-j*.03)
     dune(-404,35,1286,258)
     well(212,9,.83)
    else:
     sun(2,-282,158)
     for j in range(34):nib(-873,-41-j*7,411,-37-j*7,2.5-j*.045)
    with at(0,0,imprint(t,stamp) if t>=stamp else 1):
     boy(-28,6,1.059,2 if t>=stamp else 1)
     if t<stamp:
      show('M46 -77L153 -138 78 -258',I,48)
      for j in range(6):nib(127+j*4,-143,75+j*4,-239,2,P)
      with at(35,-282,1.125,-18):
       art('M-21 -20L46 -20 34 30 -8 30Z',P,I,4);rect(-25,-26,72,8,I,0,3)
       for j in range(8):nib(-17+j*4,-14,-7+j*4,29,2.4,I)
       handpose(28,16,96)
     else:
      for j in range(10):star(199*sin(j*4),-228+163*cos(j*4),12+6*sin(j),I)
  cartouche(-588,-514,1176,525,I,.94)
 if t<stamp:
  printline('He stayed for the water.',1189,313,106,q,word(3),1116,'b',12,'c')
 else:
  printline('Then for the light.',1189,313,116,q,stamp-1,1116,'b',4,'c')
 for i,l in enumerate('sigh.'):
  d=t-q.a
  if d<21:
   with at(1243-19*d-i*42,472-55*sin(d*.12)-16*d+35*sin(i),1,-4*d+27*i):text(l,0,0,38,alpha(I,.45),'i',rim=3)
 # She folds at the knees onto the rail and lets her shoes swing in canon.
 settle=ease(f,q.a,beats30[55])
 takeoff=seg(f,beats30[60],beats30[62])
 y=ledge+z*(3+176*settle)+305*takeoff**2-95*sin(pi*takeoff)
 x=316+124*settle+219*takeoff
 c=kclock(f,beats30)
 swing=sin(pi*c)
 feet=[]
 for j in range(2):
  b=(-1 if j else 1)*swing
  a=sin(radians(9+b*31))
  xx=84+12*j+a*89
  yy=-68-94*(1-cos(radians(9+b*31)))+j*5
  feet.append((mix(-23+j*47,mix(xx,-58+116*j,ease(takeoff,.08,.92)),settle),mix(-22*j*sin(pi*settle),mix(yy,0,ease(takeoff,.04,.94)),settle),-33*a*settle*(1-takeoff)))
 lean=-10*settle+22*takeoff+6*sin(pi*c)
 grip=(-104,-209+3*cos(pi*c))
 base=ledge
 ang=-97-10*swing+18*takeoff
 drop=179*settle*(1-takeoff)
 px=x+grip[0]*z;py=y+grip[1]*z;tipy=y-z*drop
 px0=px+(tipy-py)/tan(radians(ang))
 with live():
  redline(bez(-240,507,-136,525,4,531,143,482,238,459,px0-17,ledge,px0,tipy),1,10)
  with keyline(x-471,y-804,1022,981,3.7):
   pencil_tip(px0,tipy,ang,z)
   fatima(f,x,y,z,lean=lean,feet=feet,held=None,grips=[False,True],targets=[(69,-204+9*cos(pi*c)),grip],look=.89-.81*ease(t,stamp+5,stamp+17),tilt=13+9*sin(pi*c)-19*ease(t,stamp+5,stamp+23),flow=.21+.65*takeoff,seat=settle*(1-takeoff))
def walkverse(q):
 A.c.clear(P)
 {'Atlas':crossing,'Water':on_the_rail,'Asterisk':he_points,'Citation':alibi}[q.key](q)
def he_points(q):
 f,t,g,u=q.f,q.t,q.g,q.u
 z=1.17;phase=(kclock(f,beats30)-62)*.5
 x=107+232*phase*z;y=915
 showmap=ease(t,q.a,word(4,4)+7)
 screen(476+863*showmap+4*sin(.06*t),544-43*showmap,1.01+.107*showmap+.002*q.k,-2.6+2.51*showmap)
 gutter(-197);header(g,'THE DISCOVERY',11,x=1078,w=1807,y=110)
 railway(-303,2430,y+1)
 # An interruption in the frame lets his hand out of the engraving.
 stamp=closest(word(4,4),beats30)
 with at(1381,485,1,-5+5*showmap):
  foldmap(0,0,ease(t,q.a,beats30[64]),1.26,2)
  if t>=stamp:
   # The note spans the folds on an uncreased strip.
   with at(206,128,imprint(t,stamp)):
    rect(-373,-97,747,147,alpha(I,.18),0,6,6)
    art('M-375 -98 L369 -97 369 36 -371 40Z',C,I,2.2)
    text('best thing (so far)',-5,8,101,I,'i','c',693)
 with at(-96,120,1):
  rect(0,0,738,553,P)
  with at():
   clip(12,16,695,524);sun(526,181,109)
   city(284,410,.85);dune(270,536,909,135)
   boy(402,561,1.215,0)
  cartouche(0,0,738,553,I,.83)
  with at(402,561,1.215):
   # A finger the length of a map rule.
   show('M97 -158Q129 -168 210 -212L345 -265',P,62)
   show('M97 -158Q129 -168 210 -212L345 -265',I,55)
   for j in range(9):nib(128,-158-4*j,312+6*sin(j),-238-4*j,1.7,P)
   with at(347,-266,1.55,-15):
    rect(-19,-18,13,36,P,0,2);rect(-18,-17,11,34,I,2,2);line(-14,-16,-14,17,I,1.6)
    handpose(5,0,0,False)
 ang=-82+5*sin(tau*phase);grip=(-84,-210+9*cos(tau*phase))
 with live():journey(pathend(x,y,ang,grip,z),y,y)
 stroll(q,x,y,z,ang,phase,grip,look=.9-.91*ease(t,stamp+14,stamp+23),tilt=-19+8*sin(pi*u)+12*ease(t,stamp+16,stamp+40),lean=9-18*ease(t,stamp,stamp+45))
def alibi(q):
 f,t,g,u=q.f,q.t,q.g,q.u
 a=st['Desert']['a']
 z=1.264;phase=(kclock(f,beats30)-70)*.5
 x=418+232*phase*z;y=951
 d=ease(t,q.a,word(5,1))
 screen(865+354*d+3*sin(.05*g),514+19*d,.992+.043*d+.002*q.k,-1.3+1.18*d)
 gutter(2048);header(g,'A MATTER OF NECESSITY',12,x=1054,w=1726,y=91)
 # The forme slides away after the boy. Only the excuse remains.
 dx=1460*seg(t,beats30[70],a)**.99
 with at(dx,0):
  with at(1181,134,.835):portrait(786,569,3,'')
  for j in range(4):
   with at(616,459+j*46):
    text('and she would wait',0,0,35,alpha(I,.28),'i','l',369)
  for j in range(3):nib(684,419+j*14,1047,413+j*17,2.9,alpha(I,.46))
 railway(140,2110,y+1)
 # She writes over her shoulder. Shaft and walking hand aim at the exposed edge of each letter.
 printline('The desert won’t let him stay.',1036,299,105,q,word(5),1319,'b',13,'c',alpha(I,1-.51*ease(t,beats30[74],a)))
 line_start=beats30[74]-9;end=beats30[76]
 amount=seg(f,line_start,end)
 lift=ease(f,beats30[72],line_start)
 aside=ease(f,end,q.b)
 with live():
  def solve():
   size=120
   tipx,tipy=written('[citation needed]',870,489,size,amount,-1)
   tx=-79-7*cos(tau*phase)
   ty=-205+6*cos(tau*phase)
   original=-82+6*sin(tau*phase)
   standing=pathend(x,y,original,(tx,ty),z)
   if f<beats30[72]:
    journey(standing,y,y)
   else:
    redline(bez(-160,976,136,922,190,y,583,y,666,y,669,898,619,725),.745+.255*lift,9)
   redline(bez(619,725,489,481,297,381,375,353,444,320,1059,333,1581,335),seg(f,line_start,line_start+18),8)
   dx=x+tx*z;dy=y+ty*z
   # Turn around the fingers, with the barrel entirely in the near hand.
   target=degrees(atan2(dy-tipy,dx-tipx))
   ang=original+lift*(target-original)-ease(aside,0,.83)*61
   L=mix(-ty*z/abs(sin(radians(original))),hypot(dx-tipx,dy-tipy),lift)
   if f>end:
    k=ease(f,end,end+6)
    L=mix(L,169,k)
   xx=dx-L*cos(radians(ang));yy=dy-L*sin(radians(ang))
   return xx,yy,ang,tx,ty
  xx,yy,ang,tx,ty=solve()
  with keyline(x-600,y-758,1222,920,3):
   # Foreshorten the eraser as she pitches the shaft into the sheet.
   pz=min(z,(y-yy)/(420*sin(radians(ang)))) if ang>0 else z
   pencil_tip(xx,yy,ang,pz)
   fatima(f,x,y,z,mode='walk',phase=phase,targets=[(9+47*cos(phase*tau),-194),(tx,ty)],held=None,grips=[False,True],lean=8-13*lift,tilt=-8+8*cos(phase*pi),look=.8-1.25*ease(f,beats30[72],a)+.56*ease(f,beats30[75],end))
