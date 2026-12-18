"""Portrait cut in reserve. All the curves are in local portrait units."""
from press import *
HEAD=.596
def locks(flow,look,f):
 # A bank of interleaved, combed S curves. The root follows the tilt, the
 # loose end takes another 10 to 18 frames to respond. Distinct curl periods.
 g=flow;wind=g+.06*sin((f-11)*.104)+.055*sin(.059*(f-18))
 with at(-look*4,0):
  for j in range(10):
   m=j/9;z=j*1.77
   delay=10+j*.96
   u=.093*(f-delay)+z*.65
   x=-21+42*m;xx=x-8*sin(z)
   reach=(116+23*sin(1+5*m))*(.12+.78*wind)+7*cos(u)
   v=(111+21*sin(m*4)+19*cos(z)-44*wind)
   ex=x*1.98-reach;ey=v+6*sin(u)
   r=11+3*cos(z+.14*f)
   a=sin(z)*9-9*cos(.09*(f-8)+z)
   b=12*sin(u-.43)+8*sin(z)
   c=17*sin(u-.8)+9*sin(z+.6)
   p=bez(x,-11,xx-14,2,x+3+a,23,x-reach*.25,31+a*.3,
    x-reach*.48-a,46+a,x-reach*.22-6,ey*.57+b,x-reach*.59,ey*.68+b*.55,
    x-reach*.86+c,ey*.75-15+b,ex+r+6,ey-3,ex,ey,
    ex-r*1.58,ey+5,ex-r,ey-19,ex-3,ey-11,
    ex+3,ey-5,ex-2,ey-4,ex-3,ey-5)
   if j in (0,1,4,6,8):show(p,I,13.2)
   show(p,I,10.8);show(p,C,7.8)
   with at(.72,-1.32):show(p,I,1.23)
   if j%2==0:
    with at(1.3,1.52):show(p,I,.74)
  if wind>.4:
   # Silk-fine flyaways above the heavy mass, thickening at the bend.
   for i in range(2):
    u=(f-14)*.105+i*2.15;e=-106*wind-31+16*i;d=12*sin(u)
    p=bez(-17,6,-30,27,-63,9+d,-78,20+d,-97,36+d,e+9,-3+7*i,e-6,11+13*i+d,e-14,20+d,e-1,17+d,e-1,14+d)
    show(p,I,2.65);show(p,C,1.27)
def mouth(turn,smile,f,warm=0):
 # Two cut edges and one unprinted highlight make the lip.
 smirk=ease(f,5991,6038)*(1-ease(f,6056,6081))
 with at(turn*15,20.5+turn*.1-.48*warm,1-.41*abs(turn)+.11*warm+.14*smirk,-5-5*smile-6*smirk,.85+smile*.12):
  s=smile+.46*warm*(1-smile)+.63*smirk
  if smirk:
   show(quad(6,0,10,-1-3.2*smirk,11,-1-5*smirk),I,1.26)
   nib(13,-2-4*smirk,14,-1.5-2*smirk,1.14)
  p=sk.Path().moveTo(-9,-s*2.4).cubicTo(-6,.15,-2,-5,.4,-2.9).cubicTo(3,-5,5,-1,9,-1-s*3).quadTo(3,2,0,1.5).quadTo(-4,1.9,-9,-s*2.4)
  show(p,I)
  show(quad(-8,-1.9*s,1,8+s*3.6,8,-.75-3*s),I,1.15+.65*s)
  nib(-4,3.1,4,2.7,1.85,I)
  show(quad(-10-1*s,-3*s,0,4*s+.4,10+1*s,-1.8-3.1*s),I,1.55)
  if s>.15:show(quad(-6,-s*.2,1,4*s,6,-.6-s),P,1.34*s)
def eye(x,side,q,f,smile,glasses):
 w=1-.56*max(0,q*side)
 blink=max((sin(pi*seg(f,k,k+6)) for k in (39,139,234,288,366,385,453,5494,5553)),default=0)
 glance=1-ease(f,0,11) if f<42 else .09*sin(.043*f)+.78*ease(f,83,93)*(1-ease(f,124,135))+.78*ease(f,229,239)*(1-ease(f,392,407))
 if 5466<=f<5574:glance=.96
 brow=ease(f,8,18)*(1-ease(f,143,157)+ease(f,177,199)-ease(f,219,234)) if f<260 else .22+.48*smile+.22*sin(f*.087)
 with at(x,-.2,w*side,0,1):
  # Brows stay visible above the smoke lenses.
  bare=smooth(max(1-glasses,smile))
  y0=-9.6-4.2*brow*(side==-1)-6.7*sat(glasses*1.4)+5.2*smile-1.4*bare
  with at(-.5,y0):
   show(sk.Path().moveTo(-8,.5-bare*1.4).quadTo(-9,-1.6-1.6*bare,-7,-2-.8*bare).cubicTo(-3,-2.1-1.6*bare,3,-5.0,7,-4+1.4*bare).quadTo(10,-3+1.7*bare,12,.5+1.3*bare).quadTo(8,-2+1.28*bare,4,-1).quadTo(-.3,-.04-bare,-7,1.6-1.6*bare).close(),I)
   if bare<.3:
    nib(-7.6,1,-5.5,-4,1.2);nib(-5,1.3,-2,-3.8,1.1)
  if glasses>=.97 and smile<.38:return
  h=(1-blink)*(1-.13*smile)
  with at(0,0,1+.091*bare,0,1+.257*bare):
   show(quad(-7,.9,1,-7.22*h+3*(1-h),8,-1.4),I,1.89)
   if h>.04:
    p=sk.Path().moveTo(-7,.9).quadTo(1,-7.22*h+3*(1-h),8,-1.4).quadTo(.6,7*h,-7,.9)
    with at():
     cut(p)
     xi=.21+2.03*side*glance
     yi=.3+1.9*ease(f,101,118)*(1-ease(f,156,173))
     dot(xi,yi,3.66,I);dot(xi-.95,yi-1.28,1.15,C);dot(xi+1.77,yi+1.28,.56,C)
    show(quad(-6,1,0,6.9*h,8,-1.4),I,1)
    show(quad(-6,-1,0,-10.45*h,7,-3),I,1)
   for i in range(3):nib(1.4+i*2.2,-.5-h,7.6+i*2.2,-3.7-h-.65*i,1.62)
   nib(4,2.3,9,-.75,.83)
def hairline(q):
 # Part and waves from the crown round the temples. Keep clear of the brow.
 with at(-q*3,-2):
  art('M-33 36 C-55 25 -37 17 -44 3 C-55 -21 -39 -47 -19 -46 C-6 -56 6 -49 12 -46 C34 -47 48 -25 36 -9 C29 -24 22 -17 8 -36 C-2 -20 -23 -26 -28 -7 C-34 7 -19 13 -33 27 Q-38 32 -33 36Z',C,I,2.8)
  show('M-38 22 C-49 9 -25 4 -39 -13 C-38 -35 -24 -31 -9 -43 M-34 10 C-49 -26 -1 -24 3 -43 M-32 1 C-35 -35 1 -17 7 -41 M-16 -46C-31 -42 -46 -29 -44 -9 M10 -43Q13 -27 33 -23 M14 -42 Q28 -37 37 -22 M-3 -47Q-12 -42 -23 -41 M23 -42Q42 -33 37 -16',I,1.45)
  for i in range(6):nib(-42+i*2.5,-8-2*i,-35+i*5,-26-1.2*i,1.19,I)
  show('M-34 15 C-49 34 -23 49 -33 60 C-44 70 -50 53 -41 55',I,3)
  show('M-34 15 C-49 34 -23 49 -33 60 C-44 70 -50 53 -41 55',C,1.4)
  if q<.33:
   with at(0,0,-1,0,1,op=sat((.46-abs(q))*6.8)):
    art('M-30 -22 C-52 3 -20 17 -38 37 Q-23 29 -29 11 Q-25 -8 -24 -16',C,I,1.9)
def portrait(look,f,glasses,fog,smile,flow):
 q=look*.84
 with at(q*6,0):
  bare=smooth(max(1-glasses,smile))
  p=sk.Path().moveTo(-29,-16).cubicTo(-26,-40,12,-43,26,-22).cubicTo(31,-12,26+bare*3.1,11,23+bare*1.25,18).quadTo(18+bare,30,6,36-1.5*bare).quadTo(2,38-1.71*bare,-3,36-1.5*bare).quadTo(-22-bare*2.8,27,-24-bare*1.32,14).quadTo(-30,-1,-29,-16).close()
  art(p,C,I,2.55)
  # Nose, zygoma and jaw are lines, never grey shading.
  nib(-22,13,-11-bare*4,8+2*bare,.89,I)
  for j in range(2):nib(-19+3*j,20+4*j,-19+3*j,16+4*j,.88,alpha(I,1-bare))
  with at(q*14,1):
   show(quad(1,-1,1+6*q,8,2.5+5*q,9),I,1.34)
   nib(2.6+5*q,9,-.35,11.4,1.9)
   nib(-4,9,-.1,10.5,1.58)
   nib(.4,13,2.5,15,.95)
  for side in (-1,1):
   # Retain the foreshortened eye all the way to three-quarter profile.
   eye(q*10+side*(12.5-abs(q)*1.7),side,q,f,smile,glasses)
  mouth(q,smile,f,bare)
  nib(-2,28,4,27,1.23,alpha(I,1-.65*bare))
  with at(-26,10):
   art('M3 5Q-4 6 -5 -3 C-6 -12 0 -11 2 -6',P,I,1.44)
   arc(0,12,4.1,8,-82,257,I,1.7)
   dot(0,5,2.5,I);dot(0,5,1.2,C)
 hairline(q)
