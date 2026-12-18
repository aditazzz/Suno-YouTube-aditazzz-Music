"""Hand-cut plate proofs. The light marks are incisions, the ink is the surface left high."""
from press import *
def dust(g,light=False):
 r=rng(841);c=C if light else 0xfffffceb
 for j in range(44):
  x0=r.uniform(-60,1990);y0=r.uniform(-30,1170);s=r.uniform(1.2,4)
  x=(x0+g*s*.115+16*sin(j+g*.021))%2020-50;y=(y0-g*(.16+.08*s)+11*cos(j+g*.018))%1180-50
  oval(x,y,s*.95,s,alpha(c,(.42+.16*cos(g*.08+j))*(.5 if light else .8)),blur=s*.5)
def gutter(x,y=-600,h=2600,w=170):
 rect(x-w,y,2*w,h,grad(x-w,0,x+w,0,[0x00200807,0x101c1620,0x541e1221,0x911e1120,0x321d1011,0x0f1d0d00,0x00200807],[0,.24,.48,.50,.54,.71,1]))
 line(x+5,y,x+5,y+h,alpha(C,.22),1.4)
def page(g,right=True,x=77,night=False):
 A.c.clear(N if night else P)
 if right:
  gutter(x)
  rect(x-23,-300,11,1800,alpha(I,.14))
 else:gutter(1840)
def sprig(x,y,s=1,a=0,col=I):
 with at(x,y,s,a):
  show('M0 0Q38 -10 91 -3Q126 1 147 -10',col,1.8)
  for j in range(7):
   for flip in (1,-1):
    with at(j*14,-4,1,0,flip):
     show('M1 0 Q11 -15 27 -12Q18 -9 13 -4 Z',col)
  dot(136,-13,4,col);star(154,-13,10,col)
def flourish(x,y,s=1,col=I):
 with at(x,y,s):
  for sign in (-1,1):
   with at(0,0,sign,0,1):
    show('M0 0C39 8 62 -40 102 -16C124 2 89 13 88 -5Q89 -16 101 -9 M38 -8Q70 -6 78 -18M92 -19 Q136 1 182 -4',col,2.1)
    show('M10 -2Q32 -28 55 -19Q29 -17 10 -2 M25 -3Q59 -2 69 8Q42 9 25 -3',col)
    nib(108,-11,174,-8,4,col);dot(183,-4,3,col);star(195,-4,5,col)
  star(0,-8,18,col,4,.37)
  dot(0,-8,4,P)
def header(g,title,num,col=I,x=960,w=1580,y=86):
 col=alpha(col,.31)
 text(title,x,y,30,col,'b',maxw=w*.55,track=144)
 text(str(num),x+w*.5,y,31,col,'i','r')
 for j in (-1,1):
  with at(x+j*w*.45,y-12,-j,0,1):nib(0,0,w*.21,0,2.4,col);star(w*.213,0,9,col)
 line(x-w*.5,y+22,x+w*.5,y+22,col,1.6)
def corner(col=I):
 # Mirrored printer's fleuron
 show('M1 113L1 24 Q1 1 25 1L116 1 M10 88L10 23Q10 10 23 10L93 10 M19 76L19 39Q39 39 39 19 L76 19',col,2)
 show('M40 14 Q77 -23 119 8 Q92 -1 72 21 Q53 40 44 16 M14 40 Q-23 77 8 119 Q-1 92 21 72 Q40 53 16 44',col)
 show('M49 15Q62 24 77 10 Q55 18 55 12 M15 49Q24 62 10 77 Q18 55 12 55',P,1.3)
 show('M31 31C55 48 29 71 21 60C16 49 32 46 28 58 M31 31C48 55 71 29 60 21C49 16 46 32 58 28',col,2.6)
 star(17,17,20,col,4,.42);dot(17,17,6,P);dot(17,17,3,col)
 for i in range(6):nib(30+i*3,30+i*3,70+i*4,46-i*3,2.8,col)
def cartouche(x,y,w,h,col=I,scale=1):
 for z,t in [(0,3.3),(6,1.5),(14,5),(20,1.5)]:rect(x+z*scale,y+z*scale,w-2*z*scale,h-2*z*scale,col,t*scale)
 for j in range(4):
  u=x+(j%2)*w;v=y+(j//2)*h
  with at(u,v,(-1 if j%2 else 1)*scale,0,(-1 if j//2 else 1)*scale):corner(col)
 for j in (0,1):
  with at(x+w*.5,y+j*h,scale,0,(-1 if j else 1)*scale):
   poly([(-46,7),(0,-16),(46,7),(0,31)],col)
   star(0,7,18,P,4,.33);dot(0,7,3,col)
   for sign in (-1,1):
    with at(sign*27,0,sign,0,1):
     nib(0,3,130,-7,5,col);nib(6,1,55,-14,4,col)
def compass(x,y,r,col=I,paper=P,ink=R,letters=False):
 with at(x,y,r/100):
  for sz,w in [(96,.9),(90,2),(77,.8),(61,1)]:dot(0,0,sz,col,w)
  for j in range(64):
   with at(0,0,1,j*360/64):
    line(0,-90,0,-(80 if j%4 else 73),col,1.2)
  for j in range(8):
   with at(0,0,1,j*45):
    h=111 if j%2==0 else 65
    poly([(0,0),(10,-10),(0,-h)],paper);poly([(0,0),(-10,-10),(0,-h)],col if j else ink)
    poly([(-10,-10),(0,-h),(10,-10),(0,0)],col,1.45)
  dot(0,0,12,paper);dot(0,0,9,col);dot(0,0,4,ink)
  if letters:
   for j,l in enumerate('NESW'):text(l,sin(j*pi/2)*127,-cos(j*pi/2)*127+7,23,col)
def hatch(q,box,step=6,slope=-.5,w=1.2,c=I,seed=0):
 x,y,u,v=box
 with at():
  cut(q);r=rng(seed);dy=v-y;dx=u-x
  for j in range(-int(dx*abs(slope)/step)-1,int((dy+dx*abs(slope))/step)+2):
   h=y+j*step+r.random()*.7
   show(quad(x,h,x+dx*.45,h+dx*slope*.43+r.random(),u,h+dx*slope),c,w*(.6+.8*r.random()))
def palm(x,y,size=1,rot=0,c=I,bg=P,seed=12,detail=True):
 with at(x,y,size,rot):
  r=rng(seed)
  art('M-31 1 C-13 -63 -28 -206 24 -305 L39 -302 Q0 -200 30 0Z',c,c,1.6)
  for i in range(25):
   z=i/25;y1=-300*z;m=28*z**3-6*sin(z*pi);d=25-16*z
   show(quad(m-d,y1-4,m,y1+4,m+d,y1-8),bg,1.9)
   nib(m+d*.85,y1-4,m-d*.5,y1-15,2.8,bg)
   if i%3==0:poly([(m-d,y1-6),(m-d-6,y1-20),(m,y1)],c)
  for j in range(5):nib(18-3*j,-9,28-3*j,-266,2.3,bg)
  with at(30,-300):
   for j in range(12):
    sign=1 if j%2 else -1
    with at(0,0,sign,0,1):
     xx=[148,200,166,119,74,39][j//2]*r.uniform(.86,1.1)
     yy=[64,-25,-68,-119,-120,106][j//2]*r.uniform(.7,1.22)
     cx=xx*r.uniform(.56,.96);cy=min(-23,yy)-r.uniform(35,77)
     show(quad(0,0,cx,cy,xx,yy),c,4.2)
     for z in range(2,18 if detail else 13):
      u=z/(19 if detail else 14)
      ox=2*cx*u*(1-u)+xx*u*u;oy=2*cy*u*(1-u)+yy*u*u
      w=(.4+.6*sin(pi*u))*(1-u**6);dx=(25+13*r.random())*w;dy=(37+22*r.random())*w
      for sg in (1,-1):
       k=sg*.6 if sg<0 else sg
       ex=ox+dx*(1.0 if sg<0 else .27);ey=oy+dy*k+yy*.065
       path0=sk.Path().moveTo(ox-2.35,oy).quadTo(ex-3,oy+dy*k*.35,ex,ey).quadTo(ox+dx*.65,oy+dy*k*.32,ox+2.05,oy+1)
       show(path0,c)
     show(quad(0,1,cx,cy+2,xx,yy),bg,1.1)
   for j in range(6):
    oval(r.uniform(-19,21),r.uniform(-5,21),7,11,c)
def dune(x,y,wide,h,c=I,paper=P,detail=1,flip=False):
 with at(x,y,(-1 if flip else 1)*wide/500,0,h/120):
  p=parsed('M-306 44 C-119 22 -46 -109 52 -106 C85 -98 98 -57 262 7 L310 74 -300 74Z')
  show(p,paper);show(p,c,1.45)
  q=parsed('M52 -106C-13 -90 56 -26 -110 52L286 19 Q128 -29 86 -77 Q68 -98 52 -106')
  show(q,c)
  with at():
   cut(q)
   for i in range(28):show(bez(-106,49-i*3,105,-36-i*3,5,-104,58,-106),paper,.95+(i/26)**2*.8)
   for i in range(27):nib(64+i*6,-88+i*3,125+i*6,43,1.7,paper)
  if detail:
   for i in range(1,22):
    nib(-146+6*i,-22-i*2.3,-94+i*4,-42-i*2.5,1.3,c)
def city(x,y,size=1,col=I,paper=P,seed=92):
 with at(x,y,size):
  rr=rng(seed)
  for j in range(21):
   u=j*23;h=rr.uniform(25,90);w=rr.uniform(26,46)
   if j in [3,8,13]:h+=44
   if j%5==1:
    oval(u+w/2,-h,w/2,w*.52,paper);oval(u+w/2,-h,w/2,w*.52,col,2)
    for i in range(6):arc(u+w/2,-h,w*.5-i*2,w*.52,182,275,col,1.4)
   rect(u,-h,w,h,paper);rect(u,-h,w,h,col,1.6);rect(u,-h,w*.38,h,col);rect(u-2,-h-4,w+4,5,col)
   for i in range(int((h-5)/16)):
    for k in range(2):rect(u+w*(.52+k*.27),-h+i*16+6,4,8,col,0,2)
def sun(x,y,r,c=I,bg=P):
 for j in range(112):
  a=j*tau/112;d=r*(1.17+.17*sin(j*6.45)+(.68 if j%4==0 else .32))
  nib(x+cos(a)*r*1.04,y+sin(a)*r*1.04,x+cos(a)*d,y+sin(a)*d,2 if j%2 else 3,c)
 dot(x,y,r,bg);dot(x,y,r,c,2)
 for i in range(0,int(r*.82),5):
  u=sqrt(r*r-i*i)*.97
  nib(x-u,y+i,x+u,y+i,1+i/r*3,c)
def well(x,y,s=1,c=I,bg=P):
 with at(x,y,s):
  r=rng(181)
  for side in (-1,1):
   with at(123*side,-54,side,0,1):
    art('M-12 0L-10 -259 10 -265 13 0Z',c,c,2)
    for j in range(5):
     show(bez(-9+j*3.3,-249,-3+j*3.1,-121,-13+j*3,-96,-8+j*3,-15),bg,1.2)
    art('M1 -190L-79 -267 -65 -269 0 -221Z',c,c,1)
    nib(-3,-203,-55,-251,2,bg)
    for j in range(7):line(-12,-217+j*3,12,-219+j*3,bg,1)
  art('M-163 -308 Q-66 -302 152 -313 L168 -290 160 -284 Q-24 -276 -159 -282 Z',c,c,2)
  for j in range(5):show(quad(-158,-306+4*j,-22,-302+4*j,154,-310+5*j),bg,1.4)
  oval(-160,-294,8,13,bg);oval(-160,-294,6,11,c,2);oval(-160,-294,2,6,c,1)
  for yy in [-261,-255]:
   show(quad(-110,yy,40,yy+38,136,yy-8),c,2)
  dot(14,-277,32,c);dot(14,-277,24,bg);dot(14,-277,21,c,2);dot(14,-277,8,c)
  for j in range(8):line(14,-277,14+21*sin(pi/4*j),-277+21*cos(pi/4*j),c,4)
  line(-15,-277,-15,-141,c,4);line(44,-272,44,-72,c,3)
  for j in range(14):nib(-17,-272+j*9,-12,-268+j*9,1.5,bg)
  for j in range(3):
   k=-j*34
   with at(0,k):
    q='M-158 -45 Q0 -27 158 -45L154 -8 Q9 12 -157 -5Z'
    art(q,bg,c,2.6)
    with at():
     cut(q)
     for z in range(9):
      xx=(z-4.5+(j%2)*.5)*38;xx=157*sin(xx/110)
      line(xx,-44,xx+2,-1,c,2.4)
      for i in range(7):
       h=r.uniform(-38,-4);nib(xx+3,h,xx+3+r.uniform(6,23),h+r.random()*4,1.2,c)
     for z in range(98):
      xx=r.uniform(-160,150);yy=r.uniform(-45,4);nib(xx,yy,xx-5,yy+11,1.5,c)
     for z in range(29):
      xx=-157+z*3;nib(xx,-40,xx-5,-4,3-z*.07,c)
  art('M-174 -118Q4 -95 174 -118L174 -95Q0 -60 -174 -95Z',c,c,2)
  oval(0,-116,175,24,bg);oval(0,-116,175,24,c,3);oval(0,-118,141,14,c)
  for j in range(3):arc(0,-116+j*4,167,29,7,171,bg,1.2)
  for j in range(17):
   a=pi*j/16
   line(cos(a)*141,-118+sin(a)*14,cos(a)*174,-116+sin(a)*24,c,2)
   line(cos(a)*174,-116+sin(a)*24,cos(a)*173,-95+sin(a)*16,bg,1.2)
  with at(-15,-160,1,-6):
   arc(0,1,26,29,181,360,c,3)
   art('M-33 0L31 0 25 41 -25 41Z',c,c,2)
   for i in range(6):line(-28+i*9,2,-24+i*8,40,bg,1)
   for i in [5,31]:line(-31+i*.13,i,31-i*.13,i,bg,2)
   oval(0,0,32,6,bg);oval(0,0,28,4,c)
def bush(x,y,s=1,c=I,bg=P,seed=45):
 r=rng(seed)
 with at(x,y,s):
  for j in range(22):
   w=r.uniform(-70,70);h=r.uniform(-83,-24);p=sk.Path().moveTo(0,0).quadTo(w*.72,h-11,w,h).quadTo(w*.76,h+14,0,0)
   show(p,c)
   nib(0,0,w,h,1.5,bg)
  for i in range(21):nib(-55-i*.6,i*.7,62+i*.4,r.random()*8,1.15,c)
@platecache
def oasis():
 with at():
  clip(262,119,1396,638)
  rect(262,119,1396,638,P)
  sun(1363,324,87)
  r=rng(471)
  # Engraver's sky, cut away behind her silhouette
  for j in range(78):
   y=116+j*4.7;w=2.8*(1-j/90)**2+.45
   for x1,x2 in [(245,760-200*sin(j*.044)),(901+150*sin(j*.043),1248),(1472,1670)]:
    for l in range(3):
     u=mix(x1,x2,l/3);v=mix(x1,x2,(l+1)/3)
     nib(u-8,y,v+r.uniform(-11,14),y+1,w*r.uniform(.75,1.5))
  for dx,yy,z in [(445,328,1.05),(1509,380,.45),(1079,308,.73)]:
   with at(dx,yy,z):
    for i in range(5):
     show(quad(-75+i*28,-i*4,-46+i*28,-35-i*6,-14+i*28,-i*4),I,2)
     nib(-80,-5+i*4,120+i*8,-7+i*5,2.1)
  for j in range(5):
   x=867+j*38;y=186+sin(j*.83)*52
   with at(x,y,r.uniform(.56,1),r.uniform(-25,28)):
    show('M-23 -9Q-8 -13 0 0Q10 -13 24 -7Q8 -7 0 6Q-9 -7 -23 -9')
  city(276,491,.84)
  city(1312,504,.59,seed=31)
  for x,y,s,h in [(435,521,661,89),(715,524,428,51),(1220,540,620,78),(1576,534,478,111)]:dune(x,y,s,h)
  rect(260,552,1400,215,P)
  for i in range(51):
   y=545+2.8*i
   for j in range(14):
    u=r.uniform(184,1669);nib(u,y,u+r.uniform(12,175),y+r.uniform(-1,1),r.uniform(.7,2.9))
  show('M210 634 Q440 560 890 626 Q1425 594 1695 658 L1695 811 212 812Z',P)
  for x,y,s,a in [(1555,610,.82,-11),(295,647,1.04,9),(513,612,.55,4),(1611,640,1.16,5),(346,667,1.38,1)]:palm(x,y,s,a,seed=int(x))
  for x,y,s in [(339,641,1.2),(499,643,.78),(1545,630,1.4),(1456,637,1.1),(298,723,1.5),(417,746,1.1),(1595,771,1.6),(1514,753,1.3)]:bush(x,y,s,seed=x)
  for j in range(700):
   u=r.uniform(300,1690);v=r.uniform(635,765)
   if 636<u<955 and v<705:continue
   nib(u,v,u-r.uniform(4,45),v+r.uniform(-1,2),r.uniform(.75,2.7))
  for j in range(23):nib(935+r.uniform(-40,50),688+j,1544+r.uniform(-148,16),687+j,2.8)
  well(1190,694,1.09)
  # Reserve of paper around the living cut
  rect(650,236,277,462,alpha(P,.91),0,132,18)
  for j in range(14):nib(667+r.uniform(-98,38),706+1.6*j,922+r.uniform(-38,51),708+j*1.7,1.9)
  bush(522,697,.59);bush(1373,728,.67)
 cartouche(240,97,1440,682)
def window(x,y,scale=1,dark=False,open_=0):
 with at(x,y,scale):
  rect(-133,-170,266,338,P);cartouche(-133,-170,266,338,I,.65)
  q='M-88 111L-88 -26Q-88 -92 0 -135Q88 -92 88 -26L88 111Z'
  show(q,I,14);show(q,N if dark else C)
  if dark:
   for i in range(8):star(-63+((i*53)%118),-42+32*sin(i*32),5+i%4,P)
   show('M-88 99Q-17 4 88 67L88 110 -88 110Z',P)
   show('M-88 56Q-19 37 88 101 L88 110 -88 110Z',N)
  else:
   sun(0,30,34);line(0,-110,0,-76,I,3)
  for j in (-1,1):
   with at(88*j,0,-j*max(.001,1-open_),0,1):
    rect(0,-14,88,125,I,6)
    line(0,41,88,41,I,5);line(43,-15,43,111,I,5)
  for i in range(2):rect(-106+i*7,111+i*10,212-14*i,7,I)
def lamp(x,y,s=1,lit=True):
 # Handle centered at origin
 with at(x,y,s):
  arc(0,30,35,32,170,370,I,4)
  art('M-27 47L-20 29 -12 26 -10 12 10 12 12 26 22 30 29 47Z',I,I,2)
  rect(-28,48,56,59,C,0,14)
  rect(-28,48,56,59,I,3,14)
  for sign in (-1,1):
   with at(0,0,sign,0,1):
    show('M13 113C54 106 26 53 36 31Q33 22 21 27',I,6)
    show('M26 52L-20 101M18 109Q9 114 0 111',I,2)
  if lit:show('M-10 92Q-12 82 -7 76Q-7 81 -4 82Q1 80 2 62Q18 81 9 92Q0 102 -10 92Z',I)
  art('M-27 101Q0 97 27 101L37 122Q0 131 -37 122Z',I,I,3)
  for y in (20,33,38,108,118,122):nib(-y*.22,y,y*.24,y,2,P)
  rect(-36,42,72,7,I,0,2)
