from timecode import *
from caravan import *
prose=['and she would wait '*4 for j in range(12)]
@lru_cache(180)
def run(j,size,face):
 s=prose[j%len(prose)];xs=[];dx=0.
 for l in s:
  p,v=letters(l,face);width=(v+6)*size/1000
  xs.append((dx,width,l,p));dx+=width
 return dx,xs
def row(j,sz,x0,x1,shift,curve,c=I,face='b',limit=None):
 # Lay the sorts tangent to a deforming chase. Rotation only, no rubber letters.
 length0,info=run(j,sz,face);start=math.floor((x0+shift)/length0)
 p=sk.Path();m=sk.Matrix()
 for b in range(start,start+6):
  base=b*length0-shift
  if base>x1:break
  for dx,w,ch,outline in info:
   x=base+dx+w*.5
   if x<x0 or x>x1 or ch==' ':continue
   y=curve(x)
   if y< -80 or y>1200+sz:continue
   dy=(curve(x+1)-curve(x-1))*.5
   angle=atan2(dy,1);co=cos(angle);si=sin(angle);z=sz/1000
   m.setAll(z*co,-z*si,x-w*.5*co,z*si,z*co,y-w*.5*si,0,0,1)
   p.addPath(outline,m)
 show(p,alpha(c,.72 if sz>66 else .48))
def baseline(curve,x0,x1,step=14):
 n=max(1,int(abs(x1-x0)/step))
 return [(mix(x0,x1,i/n),curve(mix(x0,x1,i/n))) for i in range(n+1)]
def sheetwave(q,x,y,a,size,phase,level=1,top=0,night=False):
 col=P if night else I
 slope=tan(radians(a)); ct=cos(radians(a));sn=sin(radians(a))
 # Pencil point. A tangent from the deck meets the running stroke without a seam.
 px=x-size*(210*ct+10*sn);py=y+size*(-210*sn+10*ct)
 def wave(u):
  d=u-x
  return y+clamp_d(d,slope,phase)+48*level
 def trail(u):
  z=sat((px-u)/370)
  return mix(py+(u-px)*slope,wave(u)-55*level,smooth(z))
 t=q.g*21
 for j in range(7):
  sz=[94,89,73,61,52,48,45][j]*max(.82,level);off=[78,176,263,340,403,462,519][j]*level
  curve=lambda u:wave(u)+off+min(1,j*.24)*37*sin((u-x)*.004+phase+j*.11)
  row(j+q.index,sz,-330,2270,t*(1+.025*j),curve,col,'b' if j%3!=2 else 'i')
 # Dry brush hatching in between the lines
 for j in range(3):
  base=lambda u:wave(u)-5-j*4.7
  stroke(baseline(base,-400,2300),alpha(col,[.8,.5,.35][j]),[2.4,1.6,1.2][j])
 with live():
  redline(poly_path(baseline(trail,-465,px)),1,13*max(.87,level))
 return px,py
def poly_path(pts):
 p=sk.Path();p.addPoly(pts,False);return p
def clamp_d(d,slope,phase):
 # Flat under the trucks of the pencil. Swell into full curves beyond its ends.
 v=max(0,abs(d)-236)
 tangent=(min(236,abs(d))+285*math.tanh(v/285))*(1 if d>0 else -1)
 return tangent*slope+smooth(v/450)*(118*sin(d/357+phase)+65*sin(d/236+phase*.54))
def spray(q,x,y,amount=1,col=I,main=1):
 # Release from the back of the lead with a fresh splash on every backbeat
 t=q.g
 r=rng(262)
 for i in range(int(117*amount)):
  origin=r.random();age=(t*.042+origin)%1;u=age
  p=r.uniform(.31,1.1)
  distance=r.uniform(400,1320)*main
  xx=x-u*distance
  yy=y+(u*u*1005-u*1440)*p*main+u*203
  h=r.uniform(25,98)*(.6+.4*main)*(1-.27*u)
  angle=117*origin-56-u*180
  if i%3==0:
   if xx< -165 or xx>2090 or yy<-190 or yy>1220:continue
   with at(xx,yy,1,angle):
    text('abcdefghijklmnopqrstuvwxyz,.;?'[(i*13+7)%30],0,0,h,col,'i' if i%2 else 'b',rim=3.2 if col==I else 0)
  elif i%4==0:
   nib(xx,yy,xx-30-u*9,yy-17+35*u,4,col)
  else:dot(xx,yy,1.5+h*.038,col)
 for i in range(14):
  u=r.random();d=1.4*q.hit+.37
  h=35+r.random()*119
  nib(x-u*h*d,y-h*d*.77,x-28,y-12,r.uniform(1,4),col)
def point(x,y,a,size):
 return x-size*(210*cos(radians(a))+10*sin(radians(a))),y+size*(-210*sin(radians(a))+10*cos(radians(a)))
def rider(q,x,y,a,size,phase,lean=None,bend=None,look=.92,**kw):
 f=q.f
 lead=sin(phase+.92);hold=q.hold
 if lean==None:lean=17*lead+9+4*sin(phase*1.1)
 if bend==None:bend=11+5*cos(phase)+2*sin(.15*f)
 if q.key!='Barrel':bend=min(23,bend)
 if q.key in ['Slash','Lead','Gutter','Edge','Anthem','Chase','Wall','Orbit','Gift','Margin','Proof'] and 'targets' not in kw:kw.setdefault('pocket',True)
 if q.key in ['Arch','Lip','Stars','Windward','Kick'] and not kw.get('targets'):
  event=closest(q.a+.54*(q.b-q.a))
  if q.key=='Arch':event=st['W7']['a']+13
  if q.key=='Kick':event=st['Break1']['a']+29
  kw.setdefault('adjust',ease(f,event-12,event)*(1-ease(f,event+9,event+21)))
 with live():
  fatima(f,x,y,size,a,'ride',lean=lean,bend=bend,look=look,tilt=kw.pop('tilt',-a*.72+lead*3.1),flow=1.10+.11*sin(f*.135)+.09*cos(phase-.77),held=None,**kw)
def running(q,y=192,camels=True,speed=4,start=None,col=I,bg=P):
 g=q.g;d=g*speed;left= -d%2200-2200
 for u in [left,left+2200]:
  line(u+100,y,u+2100,y,col,2.3)
  line(u+100,y+6,u+2100,y+6,col,1.2)
  star(u+95,y,10,col);star(u+2105,y,10,col)
  if u+1860<2270 and u+2140>-230 and (start is None or u+2091<start-740 or u+2091>start+150):text(str(28+int(d/2200)),u+2091,y-21,30,alpha(col,.32),'i','r')
 if camels:
  x=((-675+4.75*(g-clock(byname['Slash']['a']))) if start==None else start)
  if start==None:x=x%2950-60
  line(x-718,y,x+83,y,col,2)
  train(x,y,.81,g*.045,n=4,c=col,bg=bg)
def slant(q):
 g=q.g;u=q.u;key=q.key
 # Complete a reversal at each snare, carrying through under the changing camera bank.
 phase=pi*kclock(q.f)
 wave=pi*kclock(q.t)
 angle=-12*cos(wave)-7+3*sin(.081*g)
 if key=='Spray':
  x=840+436*u+78*sin(u*pi);y=851+66*cos(wave+.5)-43*u
  size=1.28+.12*sin(pi*u)
 elif key=='Barrel':
  x=944+395*u;y=868-86*sin(u*pi)+40*cos(wave);size=1.1+.2*sin(pi*u)
  angle=-17-6*cos(wave)
 else:
  x=670+658*u;y=772+57*cos(wave)-74*u;size=1.15-.25*sin(pi*u)
 return x,y,angle,size,phase,wave
def map_sheet(x,y,s=1,mark=False):
 with at(x,y,s):
  for j in range(4):
   with at((j-2)*115,0):
    h=9 if j%2 else -9
    p=poly([(0,-126+h),(115,-126-h),(115,126-h),(0,126+h)],grad(0,0,115,0,[P,0xffcabbab] if j%2 else [0xffdfcbb2,C]))
    show(p,I,3)
  with at(-155,-6,.55):compass(0,0,76,I,P,I)
  for i in range(12):
   a=18*i-84;h=35*sin(i*.9)+15;line(a,h,a+10,h+12*cos(i*.9),I,2.8)
  for i in range(5):nib(-85+i*36,-66+8*sin(i),-59+i*36,-81+8*sin(i),4,I)
  star(145,-43,24,I,5,.42)
  if mark:text('best thing (so far)',4,93,46,I,'i','c',405)
def walltext(q,n,cue,stop,base=714,sc=1):
 # Historic wood type. Four sorts have independent trajectories after the impact.
 f=q.f;t=q.t;g=q.g;r=st[stop];end=r['b'];hit=r['a']
 start=word(cue,-1) if cue!=15 else q.a
 if t<start:return
 d=t-start
 stamp=1+.065*exp(-.44*d)*cos(1.76*d)
 sz=551*sc
 ws=[length(ch,sz,'t') for ch in 'WAIT'];w=sum(ws)+30
 x=984-w/2
 for j,(ch,v) in enumerate(zip('WAIT',ws)):
  u=seg(t,end,end+24)
  yy=base;xx=x+v*.5;roll=0
  if n==1:
   z=seg(t,closest(end+20),closest(end+20)+16);xx-=1840*z*z;yy+=168*z*z
  if n==2:
   xx+=(j-1.5)*430*u;yy-=sin(pi*u)*(640 if j%2 else 342);yy+=u*u*1120;roll=(-1 if j%2 else 1)*u*(78+16*j)
  if n==3:
   yy+=u*u*331;roll=(-1 if j%2 else 1)*u*12
  with at(xx,yy,1,roll,stamp):text(ch,0,0,sz,I,'t')
  x+=v+10
def wait_surf(q,n):
 f=q.f;t=q.t;g=q.g;u=q.u
 cue=[10,13,16][n-1];stop='W'+str(n);h=st[stop];hit=h['a'];end=h['b']
 page(g,False)
 push=1-ease(t,q.a,q.a+44)
 if n==1:
  # Rostrum levels as her mark becomes the rule. A beat to read the whole strike.
  screen(959-221*push+82*ease(t,end+16,q.b),542+73*push,1.011+.177*push+.052*ease(t,end+9,q.b),-4.4*push+5*ease(t,end+18,q.b))
 else:screen(962+74*(u-.5)-221*push,542+73*push,1.01+.038*u+.006*q.k+.195*push,1.5-3*u-3.6*push)
 gutter(61-55*u)
 if n==1:
  for jj in range(2):row(jj+11,57,-345,2310,17*g,lambda d:1012+70*jj+30*sin(d*.004+g*.043),I,'b')
 running(q,190+135*push,True,start=(g-clock(byname['Slash']['a']))*13+578 if n==1 else 524+1032*u)
 c=word(cue,0)
 walltext(q,n,cue,stop)
 pre=ease(f,c,hit-8);dash=seg(f,hit-6,end+7)
 phase=pi*kclock(f)
 if n==1:
  # One contact at a time. Pivot the point, mount, load the rear knee.
  d=f-c;fall=seg(d,0,12)**2;m=ease(d,10,30)
  if d<30:
   with live():
    redline(bez(-150,1002,125,950,328,910,496,904),1,12)
    pitch=-90*(1-fall)
    pencil_tip(496,904,pitch,1)
    # Step through. The shoe that takes the weight first becomes the rear shoe.
    rearfoot=ease(d,6,17);leadfoot=ease(d,17,29)
    back=399+227*rearfoot;front=459+321*leadfoot
    x=(back+front)*.5+3*m+9*sin(pi*leadfoot)-5*sin(pi*rearfoot)
    y=914-20*m
    ff=[(back-x,914-y-20*rearfoot-75*sin(pi*rearfoot),-18*sin(pi*rearfoot)),(front-x,914-y-20*leadfoot-67*sin(pi*leadfoot),12*sin(pi*leadfoot))]
    release=ease(d,3,8);swing=ease(d,23,30)
    palm=(mix(496+209*cos(radians(pitch))-x,105+26*m-33*swing,release),mix(904+209*sin(radians(pitch))-y,-227+18*swing,release))
    tuck=ease(d,20,26)
    hip=(mix(-54-15*sin(pi*m),-14,tuck),mix(-186-24*sin(pi*m),-172,tuck))
    with keyline(x-421,y-617,877,763,4):
     fatima(f,x,y,1,mode='idle',lean=7+22*sin(pi*m),bend=23*m+21*sin(pi*seg(d,11,26))**2,glasses=1,feet=ff,held=None,targets=[palm,hip],grips=[d<5,False],flow=.24+.71*swing,pocket=d>25,knee=1-2*ease(d,19,28))
   return
  # The center of the Anton cap is at 714 - .859375*551/2.
  def strike(f):
   xx=kf(f,c+30,706,c+33,701,hit-9,665,end+6,1830,end+14,2062,q.b,2534)
   yy=kf(f,c+30,894,hit-9,467.24,end+8,467.24,q.b,781)
   aa=kf(f,c+30,0,hit-16,-30,hit-9,0,end+8,0,q.b,27)
   return xx,yy,aa
  x,y,a=strike(f)
  size=1;px,py=point(x,y,a,size)
  with live():
   if f<hit-9:
    redline(bez(-396,1047,-12,942,169,py+23,px,py),1,15)
   else:
    redline(bez(-417,966,-54,927,51,477.24,386,477.24),1,16)
    redline(poly_path([(386,477.24),(min(1972,px),477.24)]),1,18)
    if px>1972:redline(quad(1972,477.24,px-8,py,px,py),1,16)
 elif n==2:
  x=438+1237*seg(f,c-5,end+19);y=762-187*sin(pi*seg(f,c,end+20));size=1.03;a=-11+26*dash
  px,py=point(x,y,a,size)
  with live():redline(bez(-70,878,347,909,px-225,py+65,px,py),1,12)
 else:
  x=486+1038*q.v;y=794-251*sin(pi*dash);size=1.12;a=-8-21*sin(pi*dash)+13*dash
  px,py=point(x,y,a,size)
  with live():redline(bez(-280,937,132,838,px-275,py+70,px,py),1,13)
 sx,sy=px,py
 if q.hold:
  if n==1:
   sx,sy=point(*strike(t),size)
  elif n==2:
   sx,sy=point(438+1237*seg(t,c-5,end+19),762-187*sin(pi*seg(t,c,end+20)),-11+26*seg(t,hit-6,end+7),size)
  else:sx,sy=point(486+1038*(t-q.a)/(q.b-q.a),794-251*sin(pi*seg(t,hit-6,end+7)),-8-21*sin(pi*seg(t,hit-6,end+7))+13*seg(t,hit-6,end+7),size)
 spray(q,sx,sy,.45*(1-ease(t,end,end+8)) if n==1 else .45,main=.66)
 with live(),keyline(x-493,y-628,974,903,5):rider(q,x,y,a,size,phase,bend=28+27*sin(pi*dash),lean=31*cos(phase+.6)*(ease(f,c+30,c+39) if n==1 else 1))
def ride(q):
 k=q.key
 if k in ('Slash','Scatter'):wait_surf(q,['Slash','Scatter'].index(k)+1)
 elif k in ('Barrel','Kick'):
  from curl import curl
  curl(q)
 else:
  from breakers import switch
  switch(q)
