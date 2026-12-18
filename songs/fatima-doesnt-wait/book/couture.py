from press import *
# Brim and pom are hand-cut in the same units as the portrait.
@platecache
def wool():
 art('M-39 -22 C-41 -47 -34 -66 -14 -70 Q1 -77 21 -68 Q37 -60 38 -30 L38 -18 Q0 -25 -39 -22Z',R,I,2.4)
 show('M-38 -24 Q-40 -57 -20 -68 Q-37 -44 -25 -23Z',R2)
 for i in range(13):
  x=-35+5.7*i
  show(quad(x,-34,x*1.08,-57,x*.36-2,-69),R2 if i%2==0 else 0xfff36a4f,1.15)
 for j in range(4):
  for i in range(14):
   a=-31+i*4.7
   y=-62+j*3.6+.006*a*a
   show(quad(a,y,a+1.4,y+2.6,a+2.4,y-.2),alpha(C,.42),.65)
 # Ribbed, turned-back cuff sitting just over both ears.
 art('M-40 -31 Q-2 -37 39 -30 Q43 -29 42 -20 L39 -10 Q15 -21 0 -21 Q-14 -22 -37 -10 Q-43 -12 -40 -31Z',R,R2,1.6)
 for i in range(-10,11):
  x=i*3.65
  y=-21.4+10*(i/10)**2
  line(x,-31+.33*abs(i),x*1.02,y-1,R2,1.65)
  line(x+1.45,-31+.33*abs(i),x*1.02+1.2,y-3,0xfffd6c4e,.94)
 # Adita's lettering is white block knit above the rib. Separate paths
 # keep the counters open even after the yarn is reduced to a few pixels.
 for j,(x,shape) in enumerate([
  (-32,'M0 0L5 0 5 13 12 13 12 17 0 17Z'),
  (-17,'M0 3L3 0 11 0 14 3 14 14 11 17 3 17 0 14Z M5 4L5 13 9 13 9 4Z'),
  (0,'M0 0L5 0 8 11 11 0 16 0 11 17 5 17Z'),
  (19,'M0 0L13 0 13 4 5 4 5 6.5 12 6.5 12 10.5 5 10.5 5 13 13 13 13 17 0 17Z')]):
  with at(x,-54+(1 if j in (0,3) else 0),1,0,1.07):
   show(shape,R2,2.8);show(shape,0xfffffff5)
@platecache
def puff():
 p=sk.Path()
 for j in range(62):
  a=tau*j/62;r=15.75+1.04*sin(2.77*j)+.75*sin(4.5*j)
  (p.moveTo if not j else p.lineTo)(r*cos(a),r*sin(a))
 p.close();art(p,C,I,1.65)
 for j in range(29):
  a=tau*(j/29);r=8+3*cos(a*3)
  nib(r*cos(a),r*sin(a),14*cos(a+.06),14*sin(a+.06),1.18,alpha(I,.81))
 for j in range(14):
  a=tau*(j/14);r=8*cos(.7*j)
  nib(r*cos(a),r*sin(a),r*cos(a)+3,r*sin(a)-4,.92,I)
def beanie(look,f,flow):
 with at(look*1.5,0,1,1.5*look-2):
  wool()
  with at(-4-6*flow+1.8*sin(.13*(f-6)),-78+1.6*sin(.17*f),1,3*sin(.07*f)):
   puff()
def scarf(x,y,flow,f):
 # Two weights of silk, one tied at the nape and the other left loose.
 u=sat(.805*flow);a=sin((f-13)*.116);b=sin((f-21)*.137+1)
 with at(x-4,y-8):
  for k in (1,0):
   l=83+u*165+8*a-k*36;h=156-92*u+22*a-23*k
   d=28*b+12*k
   p=bez(3,-3,-l*.29,12+13*b,-l*.38,h*.32+d,-l*.61,h*.52+6*a,-l*.79,h*.76-d,-l*.87,h-13,-l,h)
   p.lineTo(-l+19,h+4).lineTo(-l+12,h+18)
   p.cubicTo(-l*.79,h+8,-l*.77,h*.77-d+14,-l*.59,h*.52+32+6*a)
   p.cubicTo(-l*.34,h*.42+d+26,-l*.28,22+17*b,5,8).close()
   art(p,P if k else C,I,2.24)
   with at():
    cut(p)
    for j in range(5):
     t=j/4;v=3+23*t
     q=bez(3,1,-l*.29,12+13*b+18*t,-l*.38,h*.32+d+24*t,-l*.61,h*.52+6*a+v,-l*.79,h*.76-d+14*t,-l*.87,h-13+19*t,-l,h+16*t)
     show(q,I,1.55 if not j or j==4 else .74)
    for i in range(5):nib(-l+38+5*i,h-18,-l+28+6*i,h+14,2.05,I)
def top(hx,hy,sx,sy,f,flow):
 with at(hx,hy,1,degrees(atan2(sx-hx,hy-sy)),hypot(sx-hx,sy-hy)/102):
  art('M-25 -23 Q-22 -51 -29 -73 C-33 -90 -32 -99 -14 -104 L-7 -107 11 -108 C32 -102 32 -97 29 -74 Q26 -52 25 -25 L21 -17 -23 -15Z',C,I,2.35)
  for j in range(5):
   nib(-23+3*j,-27,-30+j*2.5,-73+4*j,1.5 if j<2 else .88,I)
   nib(24-j*3,-30,26-j*2,-42-4*j,.92,I)
  for i in range(4):nib(-23+i*3,-30,9+i,-36-i,1.3,I)
  # Scarf wound round the neck at the collarbone.
  art('M-16 -112 Q2 -104 17 -111 Q24 -104 16 -99 L2 -91 Q-24 -91 -23 -104Z',P,I,1.9)
  show('M-19 -105 Q-6 -97 17 -106 M-18 -101 Q-4 -93 11 -101',I,1.3)
  art('M-24 -31 Q0 -27 24 -31 L30 -11 34 6 Q12 11 0 7 Q-12 10 -32 8 Z',I,I,1.8)
  show('M-24 -29 Q0 -26 24 -29 M-25 -21 Q1 -16 26 -21',C,1.38)
  for j in (-1,1):
   for i in range(4):nib(j*(7+4*i),-19,j*(10+6*i),7-3*i,1.2,C)
  rect(4,-29,11,8,C,1.4,2)
  dot(9,-25,1.3,C)
