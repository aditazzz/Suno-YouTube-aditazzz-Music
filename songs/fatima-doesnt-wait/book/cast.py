from press import *
def pencil(x=0,y=0,a=0,size=1):
 # tip at -210. Heel at +210. Deck at -10.
 with at(x,y,size,a):
  art('M-210 0 L-176 -10 164 -10 166 10 -176 10Z',R,R2,1.4)
  rect(-176,3,342,6,R2);rect(-176,-9,342,4,0xfff94b39)
  line(-172,-8,161,-8,0xffffb396,1.2)
  show('M-210 0L-176 -10 Q-170 -5 -176 -2 Q-170 2 -176 5 Q-171 8 -176 10 Z',P)
  poly([(-210,0),(-176,5),(-176,10)],0xffcc9970)
  poly([(-210,0),(-198,-3.65),(-198,3.65)],R2)
  rect(185,-10,25,20,0xffb52629,0,6)
  rect(187,-9,21,6,0xfff3574d,0,3)
  rect(163,-11,26,22,grad(0,-11,0,11,[I,0xffa9a292,C,0xffaba292,I],[0,.17,.29,.65,1]),0,1.3)
  for i in [164,167,171,181,185,188]:line(i,-10,i,10,I,.8)
  for i in range(4):star(127+i*8,0,2.6,P)
def pencil_tip(x,y,a,size=1):
 r=radians(a);pencil(x+210*size*cos(r),y+210*size*sin(r),a,size)
def jug(x,y,k=1):
 with at(x,y,k):
  oval(20,-16,15,19,P,6);oval(20,-16,15,19,I,3)
  art('M-16 -42L15 -42 Q6 -25 19 -17 C52 11 20 31 12 42 L-15 42 C-19 33 -49 7 -20 -18 Q-7 -27 -16 -42Z')
  show('M-17 -19 C-25 3 -13 28 3 41L-15 41Q-44 4 -17 -19',I)
  for i in range(7):arc(-1,-6,27-i*2,36+i*1.7,90,154,I,1)
  oval(0,-42,17,3,P,4);oval(0,-42,17,3,I,2);line(-12,-33,12,-33,I,2)
  arc(0,-6,29,9,0,180,I,4)
  for j in range(-2,3):star(j*9,10-abs(j)**2,4,I)
def shoe(x,y,a,side):
 with at(x,y,side,a,1):
  art('M-14 -22 Q-1 -15 9 -25 Q14 -15 25 -13 Q40 -12 38 -3 Q37 1 18 0 L-16 0 Q-20 -13 -14 -22Z',C,I,2.4)
  show('M-17 -6 Q-5 -3 11 -5 Q22 -7 38 -6',I,1.5)
  show('M21 -6 Q22 -11 27 -13 M-13 -20 Q-4 -10 -11 -6',I,1.4)
  for j in range(4):line(5+j*4,-18+j*1.9,1+j*4,-13+j*1.75,I,1.65)
  show('M9 -20 Q22 -31 17 -25 Q14 -22 9 -20 Q-6 -27 2 -28 Q8 -27 9 -20',I,1.7)
def ik(root,end,l1,l2,side):
 x,y=root;u,v=end;d=max(.01,hypot(u-x,v-y))
 h=max(.02,min(d-.01,(d*d+l1*l1-l2*l2)/(2*d)))
 k=sqrt(max(0,l1*l1-h*h))*side
 return x+((u-x)*h+(v-y)*k)/d,y+((v-y)*h-(u-x)*k)/d
def trouser(root,foot,a=0,side=1,back=False,knee=None):
 x,y=root;u,v=foot;v-=18
 m,n=ik(root,(u,v),94,93,side if knee is None else knee)
 shade=I if back else 0xff1a2b40
 # Continuous outer and inner seams in the local frames of thigh and calf.
 def perp(x,y):
  d=max(1,hypot(x,y));return y/d,-x/d
 ax,ay=perp(m-x,n-y);bx,by=perp(u-m,v-n);cx,cy=perp(ay+by,-ax-bx)
 cx=-cx;cy=-cy
 g,f=getattr(A,'drape',(.2,0))
 # Let the outside seam follow the air while the inside hem stays by the ankle.
 speed=max(.06,min(1.26,g));fl=3*sin(.149*(f-6)+back*2.1)+3*cos(.219*(f-3))
 trailing=37+speed*(23+fl)+fl*.35;forward=27+4*speed
 L=u-trailing;rise=v-1-speed*(14+fl*1.4)
 p=sk.Path().moveTo(x-21*ax,y-21*ay)
 p.quadTo(m-28*ax,n-28*ay,m-27*cx,n-27*cy).cubicTo(m-29*bx-speed*12,n-29*by,L+14,rise-26,L,rise)
 p.quadTo(u-7,v+4,u+forward,v+3)
 p.cubicTo(u+forward-3,v-29,m+22*bx,n+22*by,m+23*cx,n+23*cy)
 p.quadTo(m+24*ax,n+24*ay,x+21*ax,y+21*ay).close()
 with at():
  clip(-395,-522,790,v+525)
  show(p,P,3.5);show(p,shade)
  with at():
   cut(p)
   for i in range(12):
    z=i/11
    end=mix(L-4,u+forward,z)
    k=1.62 if i in (1,2,7,11) else .74
    q=bez(x-17+z*32,y-7,x-23+39*z,y+21,m-34+57*z,n-26,m-23+35*z,n+1,m-21+33*z,n+38,end+15*(1-z),v-39,end,v+3)
    show(q,alpha(P,.9 if i in (1,2,7) else .56),k)
   nib(m-18*ax,n-18*ay,x-14*ax,y-14*ay,1.7,P)
   nib(m-23*bx-8*by,n-21*by+8*bx,m+12*cx,n+12*cy,2.1,P)
   show(quad(L+4,rise-6,u-7,v-1,u+forward,v-3),P,1.2)
 shoe(u,v+18,a,side)
def handpose(x,y,a=0,grip=True,side=1):
 with at(x,y,side*.72,a,.72):
  if grip:
   art('M-10 -4Q-7 -11 0 -10L8 -8Q11 -7 10 -4Q13 -2 10 1 Q13 5 8 6Q9 10 4 9L-5 7 Q-12 6 -10 -4Z',C,I,1.6)
   show('M-8 -4 Q-4 -11 1 -8 L5 -4 Q6 -1 2 -2 L-2 -3Q-3 0 -6 1 M-1 4L8 6M1 1L10 2M5 -3L10 -3',I,1.22)
   nib(-7,5,-5,2,1)
  else:
   art('M-10 -4Q-4 -5 1 -8Q7 -10 10 -14L13 -15Q16 -13 10 -8L8 -6L23 -7Q27 -7 26 -5L17 -3L26 -3Q30 -3 28 -1L17 .5L24 .5Q27 1 25 3L14 4L18 5Q21 6 19 7Q9 8 2 6Q-4 4 -10 5Z',C,I,1.52)
   show('M7 -2L18 -3M8 1 L20 .5M8 3.7L15 4M1 -3Q3 -5 8 -6',I,1.02)
   nib(0,4,-4,.9,1.3)
def close_sleeve(start,end,side):
 # One piece of cloth. The normal on the inside of the bend is positive.
 # Work outwards from the elbow so the two cubic outlines share a tangent.
 m,n=ik(start,end,70,64,side)
 E=complex(m,n);S=complex(*start);W=complex(*end)
 a=(S-E)/abs(S-E);b=(W-E)/abs(W-E)
 an=-side*a*1j;bn=side*b*1j
 inside=(a+b)/abs(a+b);t=(b-a)/abs(b-a)
 d=abs(a-b)/2
 p=sk.Path()
 def xy(z):return z.real,z.imag
 def to(c1,c2,x):p.cubicTo(*xy(c1),*xy(c2),*xy(x))
 root=S-an*7.85
 p.moveTo(*xy(root))
 outer=E-inside*(8.2-2.6*d*d)
 weight=5.15+3*d*d
 to(root-a*19-an*4.3,E+a*26-an*7.6,E+a*14-an*7.9)
 to(E+a*6-an*8.1,outer-t*min(weight,10.3),outer)
 to(outer+t*min(weight,10.3),E+b*6-bn*8.85,E+b*15-bn*8.6)
 to(E+b*30-bn*8.2,W-b*19-bn*3.9,W-b*4-bn*4.2)
 to(W-bn*3.5,W+bn*3.5,W-b*4+bn*4.3)
 r=min(57.,10.25/d)
 mid=E+inside*r
 rr=1.3+8.4*d
 to(W-b*min(26,5+.51*(59-r))+bn*5.25,mid+t*rr,mid)
 to(mid-t*rr,S-a*min(29,3+.49*(68-r))+an*6.75,S+an*7.85)
 to(S+an*10+a*11.1,S-an*9+a*10.5,root)
 # Filling over the inside half of the pen stroke hides the rear seam
 # when the two halves of the sleeve lie one over the other.
 p.close();show(p,I,3.95);show(p,C)
 def fold(x,y,u,v,r,s):
  def point(l,h):return E+b*l+bn*h
  q=sk.Path().moveTo(*xy(point(x,y)))
  q.quadTo(*xy(point(u,v)),*xy(point(r,s)))
  q.quadTo(*xy(point(u-1.2,v-2.1)),*xy(point(x,y)))
  show(q.close(),I)
 fold(5,-2,9,3.2,18,4.4)
 fold(9,-3.25,13,.7,17,.45)
def sleeve(start,end,side,back=False,close=False):
 if close:return close_sleeve(start,end,side)
 x,y=start;u,v=end;m,n=ik(start,end,70,64,side)
 dx=u-m;dy=v-n;d=max(1,hypot(dx,dy))
 a=degrees(atan2(dy,dx))
 # Smooth cap, two small creases at the bend, a tapered double French cuff.
 p=sk.Path().moveTo(x,y).lineTo(m,n)
 show(p,I,18.2);show(p,C,14.5)
 with at(x,y,1,degrees(atan2(n-y,m-x))):
  d0=hypot(n-y,m-x)
  for j in range(3):nib(-2,-6.8+j*1.8,d0-6,-6+j*1.3,1.16,I)
 with at(m,n,1,a):
  s=sk.Path().moveTo(-6,-5.7).quadTo(1,-10.35,15,-8.5).quadTo(d*.58,-6,d-7,-4.45)
  s.lineTo(d-5,4.43).quadTo(d*.61,6.2,16,7.6).quadTo(2,9,-6,6)
  show(s,C);show(s,I,1.76)
  for j in range(3):nib(6,7-j*2.45,d-17-j*4,5-j*1.1,1.13,I)
  for j in range(2):nib(1,-7+j*2.6,12+j*4,-4+j,1.28,I)
 with at(u,v,1,a):
  art('M-13 -4L-5 -3 -2 3 -14 4Z',C,I,1.6)
  art('M-19 -7.4L-10 -5.6 -8 5.6 -18 6.5Z',C,I,1.62)
  line(-16,-6,-15,6,I,1.15)
  dot(-12,2,1.2,I)
def hinge_hand(x,y,angle=0):
 # Index touches the hinge. The thumb stays below it with three curling fingers visible.
 with at(x,y,.79,angle,.79):
  art('M-11 1Q-9 -6 -5 -7Q0 -9 6 -6Q11 -5 10 -2Q9 -.3 6 -1L2 -2L5 0L7 1Q9 2 7 4Q8 7 3 7Q0 12 -5 9L-11 7Z',C,I,1.64)
  show('M-4 -1 Q-3 -5 1 -3 L5 0 M-5 3Q-5 -.8 -2 -.7L6 3 M-6 5Q-5 2 -2 3L4 6 M-7 7Q-6 5 -3 6L1 9',I,1.06)
  nib(-8,6,-9,2,1.2)
from portrait import locks,portrait as _human_face,HEAD
from couture import scarf,beanie,top
def face(look,f,glasses=1,fog=0,smile=0,flow=0):
 _human_face(look,f,glasses,fog,smile,flow)
 if glasses>0:
  with at(look*14-17*smile,2+(1-glasses)*53+smile*19,1-.14*abs(look),-8*(1-glasses)+12*smile,1,op=sat(glasses*4)):
   line(-36,-4,32,-4,I,3);show(quad(-8,-1,0,-7,8,-1),I,3)
   for j in [-1,1]:
    with at(j*17,-1,1-.37*max(0,j*look),0,1):
     if smile:dot(0,0,16.67,P)
     dot(0,0,15.2,I);dot(0,0,12.8,0xff0a1724)
     arc(0,0,11.8,11.8,187,260,alpha(P,.84),1.3)
     nib(-8,1,0,-9,2.4,P);nib(-6,4,3,-8,1,P)
     if 6018<=f<6058:
      # Her road travels all the way into the glass on the last backbeat.
      with at():
       cut(sk.Path().addCircle(0,0,14))
       m=seg(f,6022,6056)
       h=.6*sin(f*.17)+4
       z=32-81*m+12*j
       p=bez(-19,h+1,-8,h+6,-3,h-4,3,h,10,h+4,17,h-3,24,h)
       trace(p,seg(m,.085+.098*j,.41+.098*j),0xffff6540,1.84)
       if abs(z)<14:star(z,h,3.8,C,4,.25)
     if 466<=f<478:
      with at():
       p=sk.Path().addCircle(0,0,14)
       cut(p)
       w=(f-466)*4.8-22-j*6
       show(quad(w-12,14,w,-2,w+9,-18),C,4)
       line(w-5,14,w+16,-16,P,1.2)
     if fog>0:
      dot(0,0,12,alpha(P,.9*fog));arc(-1,0,10,10,32,118,alpha(I,.67*fog),1.2)
def stride(phase):
 z=phase%1
 # Pivot at the toe through take-off, land on the heel and roll flat.
 if z<=.5:
  angle=15*ease(z,.334,.5)-6*(1-ease(z,0,.062))
  pivot=36 if angle>=0 else -15
  return 58-z*232+pivot*(1-cos(radians(angle))),-pivot*sin(radians(angle)),angle
 q=(z-.5)*2
 a=kf(q,0,15,.24,30,.84,-9,1,-6)
 pivot=36 if a>=0 else -15
 h=sin(pi*q)
 return (-58+116*smooth(q)+pivot*(1-cos(radians(a))),-pivot*sin(radians(a))-15*h-.6*h*h,a)
def fatima(f,x,y,size=1,a=0,mode='idle',phase=0,lean=0,bend=0,look=.8,tilt=0,glasses=1,fog=0,smile=0,flow=None,feet=None,targets=None,held='staff',grips=None,pangle=None,prop=None,flip=False,pocket=False,adjust=0,seat=0,guard=0,sip=0,near=None,knee=None,hat=1,dismount=0,portrait_arm=False):
 """Root at the plane of the soles. All targets are in her local coordinates."""
 riding=mode=='ride';walk=mode=='walk'
 if flow==None:flow=(1+.1*sin(.34*f) if riding else .32 if walk else .08)+.05*sin(f*.15)
 if feet==None:feet=([stride(phase+.5),stride(phase)] if walk else [(-80,0,0),(74,0,0)] if riding else [(-29,0,0),(28,0,0)])
 with at(x,y,-size if flip else size,a,size):
  if riding:pencil(0,10)
  bob=0 if walk else 2*sin(f*.09)*(1-seat)
  hip=(lean*(-.43 if riding else .24-.67*dismount)+2*sin(.067*f)+(5.5*sin(tau*phase-.41) if walk else 0),-200+bend+bob)
  # Solve the supporting hip height for both planted shoes.
  required=max(foot[1]-18-sqrt(max(144.,187**2-(foot[0]-hip[0]-(-9 if j==0 else 9))**2)) for j,foot in enumerate(feet))
  if walk:
   hip=(hip[0],required+.33+.19*(1-cos(2*phase*tau))+.59*max(bend,0))
  elif riding:
   load=ease(abs(a),5,28)
   hip=(hip[0],max(required+.85+load*1.4,hip[1]-9.5*(1-load)))
  else:hip=(hip[0],mix(max(hip[1],required),max(required+.85,hip[1]-28.5),dismount))
  hx,hy=hip; shoulder=(hx+lean,hy-102+lean**2/242+1.5*sin(.06*f))
  sx,sy=shoulder;nx,ny=sx+lean*.17,sy-43+sin(.101*f)*1.4+(1.7*cos(2*tau*phase) if walk else 0)
  arms=[(sx+15,sy+8),(sx-15,sy+6)]
  if riding:
   targets=targets or [(sx+89-abs(lean)*.18+9*cos(f*.063),sy+83+lean*.33+10*sin(f*.09)),(sx-94+abs(lean)*.22,sy+77-lean*.5+8*sin(f*.093))]
  elif walk:
   targets=targets or [(sx+91,sy+73),(sx-15+52*cos(tau*phase),sy+120-9*cos(2*tau*phase))]
  else:targets=targets or [(sx+90,sy+78),(hx-45,hy+27+3*sin(.08*f))]
  if pocket:
   targets=[targets[0],(hx-17,hy+9)]
  if adjust:
   hand2=targets[1]
   # Transform the hinge through both the glasses and head rotations.
   da=radians(-8*(1-glasses)+12*smile);db=radians(tilt)
   gx=look*14-17*smile-31*(1-.14*abs(look))*cos(da)+3*sin(da)
   gy=2+(1-glasses)*53+19*smile-31*(1-.14*abs(look))*sin(da)-3*cos(da)
   hinge=(nx+HEAD*(gx*cos(db)-gy*sin(db)),ny+HEAD*(gx*sin(db)+gy*cos(db)))
   arc=(39 if smile or 5466<=f<5574 else 36 if f<482 else 31)*sin(pi*adjust)
   targets=[targets[0],(mix(hand2[0],hinge[0],adjust)-arc,mix(hand2[1],hinge[1],adjust))]
  if sip:
   # The near point of the turned rim is tangent to the cheek below the eyewear.
   an=radians(-7-66*sip)
   ux,uy=targets[0]
   x1,y1=(14+look*10)*HEAD,21*HEAD
   hh=radians(tilt)
   mx=nx+cos(hh)*x1-sin(hh)*y1
   my=ny+cos(hh)*y1+sin(hh)*x1
   hx1=mx+20*cos(an)-27.48*sin(an)
   hy1=my+11*sin(an)+27.48*cos(an)
   targets=[(mix(ux,hx1,sip),mix(uy,hy1,sip)),targets[1]]
  if guard:
   ux,uy=targets[0]
   # Her fist just touches the outside hinge, including the pitch of the head.
   g=radians(tilt);contact=HEAD*(14*look+30.5*(1-.14*abs(look)))+6
   g1=nx+contact*cos(g)+sin(g)*1.1
   g2=ny+contact*sin(g)-cos(g)*1.1
   targets=[(mix(ux,g1,guard),mix(uy,g2,guard)),targets[1]]
  # The left hand owns the brim from the first glimpse of red until release.
  k_hat=0
  if 272<=f<342 and hat!=1:
   k_hat=ease(f,272,286)*(1-ease(f,317,339))
  if 286<=f<=341 and hat!=1:
   k_hat=1-ease(f,317,339)
  vhat=seg(f,286,314)
  dxhat=-59*(1-ease(vhat,.22,1));dyhat=45*(1-ease(vhat,0,.56))-40*sin(pi*vhat)
  if k_hat:
   a1=radians(tilt-16*(1-vhat))
   h1=nx+dxhat-HEAD*(36*cos(a1)-18*sin(a1))
   h2=ny+dyhat-HEAD*(36*sin(a1)+18*cos(a1))
   targets=[targets[0],(mix(targets[1][0],h1,k_hat),mix(targets[1][1],h2,k_hat))]
  if grips==None:grips=[held!=None,False]
  def put(i):
   h=targets[i];r=arms[i];d=atan2(h[1]-r[1],h[0]-r[0])
   handpose(*h,degrees(d)+(-17 if i==1 else 0) if not grips[i] else 0,grips[i])
  scarf(sx,sy,flow,f)
  with at(nx,ny,1,tilt*.36):locks(flow,look,f)
  # The back of the neck follows her lean while the head is free to turn.
  poly([(nx-7,ny+11),(nx+8,ny+11),(sx+9,sy-4),(sx+17,sy+3),(sx-17,sy+5),(sx-8,sy-5)],I,2.6)
  poly([(nx-7,ny+11),(nx+8,ny+11),(sx+9,sy-4),(sx+17,sy+3),(sx-17,sy+5),(sx-8,sy-5)],C)
  for j in range(4):nib(nx-7+j*2,ny+12+j*.6,sx-7+j*1.3,sy-5-j*2,1.17,I)
  sleeve(arms[0],targets[0],-1,True)
  A.drape=(flow,f)
  for j in range(2):
   u,v,b=feet[j]
   reverse=j==0 and (riding if knee is None else knee<0)
   trouser((hx+(-1 if j==0 else 1)*9,hy), (u,v),b,-1 if reverse else 1,j==0,knee if j==0 else None)
  top(hx,hy,sx,sy,f,flow)
  if held=='staff':
   u,v=targets[0]
   angle=pangle if pangle!=None else -94+2.2*sin(f*.12)
   # Vertical shaft locked to the hand and the floor.
   r=radians(angle);pencil_tip(u-v/tan(r),0,angle)
  if held=='jug':jug(targets[0][0]-21,targets[0][1]+12,.81)
  if prop:prop(targets,shoulder)
  put(0)
  with at(nx,ny,HEAD,tilt):face(look,f,glasses,fog,smile,flow)
  if hat or 286<=f<342:
   at_rest=hat==1
   if at_rest:
    with at(nx,ny,HEAD,tilt):beanie(look,f,flow)
   elif f>=286:
    with at(nx+dxhat,ny+dyhat,HEAD*(.78+.22*ease(vhat,0,.54)),tilt-16*(1-vhat)):beanie(look,f,flow)
  if guard>.7:put(0)
  # Keep a consistent elbow plane throughout a stride. When she turns a
  # shoulder, interpolate the foreshortening rather than flipping the joint.
  if near is None:near=1 if (riding and not pocket) or 425<=f<=481 else -1
  if 272<=f<342 and hat!=1:near=-1+2*ease(f,274,286)-2*ease(f,325,339)
  sleeve(arms[1],targets[1],near,False,portrait_arm)
  if pocket:
   hx,hy=targets[1]
   with at(hx,hy,1,-15):
    show('M-14 -7L10 -3 9 7 -8 11Z',P)
    show('M-23 6L13 -6 13 22 -23 19Z',I)
    line(-23,6,14,-6,P,2.3)
    line(-21,9,13,-2,P,1)
  elif k_hat>.66:handpose(*targets[1],-12,True)
  elif adjust>.7:
   hinge_hand(*targets[1],-17+tilt*.56+smile*19)
  elif portrait_arm and not grips[1]:
   u,v=targets[1];j,k=ik(arms[1],targets[1],70,64,near)
   handpose(u,v,degrees(atan2(v-k,u-j))+9,False)
  else:put(1)
