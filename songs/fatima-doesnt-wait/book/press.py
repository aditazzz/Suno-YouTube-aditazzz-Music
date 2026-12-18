"""Errata. All drawing in points on a 1920 by 1080 rostrum."""
import skia as sk, math,random,re, numpy as np, os
from functools import lru_cache
from math import tan,sin,cos,pi,exp,atan2,hypot,sqrt,radians,degrees
from contextlib import contextmanager
from pathlib import Path as File
ROOT=File(__file__).resolve().parents[1]
S=ROOT/'src';B=ROOT/'build';W=ROOT/'work';O=ROOT/'out'
P=0xfffff1d6; I=0xff152436; N=0xff11203a; R=0xffd52a29; R2=0xff9c1721; C=0xfffff8e5; G=0xffe5ad44; D=0xff996026
tau=pi*2
rng=random.Random
def sat(x):return max(0,min(1,x))
def seg(f,a,b):return sat((f-a)/(b-a))
def smooth(t):t=sat(t);return t*t*(3-2*t)
def ease(t,a,b):return smooth((t-a)/(b-a))
def mix(a,b,u):return a+(b-a)*u
def slide(f,a,b,x,y):return mix(x,y,ease(f,a,b))
def kf(f,*keys):
 for i in range(2,len(keys),2):
  if f<keys[i]:return slide(f,keys[i-2],keys[i],keys[i-1],keys[i+1])
 return keys[-1]
def bounce(f,d=12):
 if f<0:return 0
 t=f/d;return 1-exp(-6*t)*(cos(10*t)+.6*sin(10*t))
def alpha(col,a):return (col&0xffffff)|(int(sat(a)*255+.5)<<24)
def tint(a,b,k):return sum(round(mix((a>>i)&255,(b>>i)&255,sat(k)))<<i for i in (24,16,8,0))
def grad(x,y,u,v,colors,pos=None):return sk.GradientShader.MakeLinear([(x,y),(u,v)],colors,pos)
def radial(x,y,r,colors,pos=None):return sk.GradientShader.MakeRadial((x,y),r,colors,pos)
def shiny(x,y,u,v,q=0):return grad(x,y,u,v,[D,0xfff3c459,0xffffef9e,G,0xffb88029,0xffffda70,D],[0,.14,.23+.045*sin(q),.36,.58,.75+.05*sin(q),1])
@lru_cache(4096)
def paint(c,w=0,blur=0):
 p=sk.Paint(AntiAlias=True)
 if isinstance(c,int):p.setColor(c)
 else:p.setShader(c)
 if w:
  p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeJoin(sk.Paint.kRound_Join);p.setStrokeCap(sk.Paint.kRound_Cap)
 if blur:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
 return p
class Ink:
 c=None
 width=0
 buf=None
 test=False
 boxes=[]
 def begin(self,w):
  if self.width!=w:
   self.buf=np.empty((w*9//16,w,4),'uint8')
   self.s=sk.Surface(self.buf,colorType=sk.ColorType.kRGBA_8888_ColorType)
   self.width=w
  self.fibre=None; self.c=self.s.getCanvas(); self.c.restoreToCount(1);self.c.resetMatrix();self.c.scale(w/1920,w/1920);self.c.clear(P);self.boxes=[]
A=Ink()
@contextmanager
def at(x=0,y=0,s=1,a=0,sy=None,op=1):
 c=A.c;c.save()
 if x or y:c.translate(x,y)
 if a:c.rotate(a)
 if s!=1 or sy!=None:c.scale(s,s if sy is None else sy)
 if op<1:c.saveLayerAlpha(None,round(sat(op)*255))
 try:yield c
 finally:
  if op<1:c.restore()
  c.restore()
def clip(x,y,w,h):A.c.clipRect(sk.Rect.MakeXYWH(x,y,w,h),doAntiAlias=True)
def cut(p):A.c.clipPath(path(p),doAntiAlias=True)
def show(p,c=I,w=0,blur=0):A.c.drawPath(path(p),paint(c,w,blur))
def line(x,y,u,v,c=I,w=2):A.c.drawLine(x,y,u,v,paint(c,w))
def rect(x,y,w,h,c=I,l=0,r=0,blur=0):
 box=sk.Rect.MakeXYWH(x,y,w,h)
 if r:A.c.drawRoundRect(box,r,r,paint(c,l,blur))
 else:A.c.drawRect(box,paint(c,l,blur))
def oval(x,y,w,h,c=I,l=0,blur=0):A.c.drawOval(sk.Rect.MakeLTRB(x-w,y-h,x+w,y+h),paint(c,l,blur))
def dot(x,y,r,c=I,w=0):A.c.drawCircle(x,y,r,paint(c,w))
def poly(pts,c=I,w=0,close=True):
 p=sk.Path();p.addPoly(pts,close);show(p,c,w);return p
def stroke(pts,c=I,w=2):return poly(pts,c,w,False)
def path(q):
 if type(q)==str:return parsed(q)
 return q
@lru_cache(2048)
def parsed(q):
 p=sk.Path(); i=0
 z=re.findall(r'[MLCQZ]|-?(?:\d*\.)?\d+',q)
 while i<len(z):
  if z[i] in 'MLCQZ':m=z[i];i+=1
  if m=='Z':p.close();continue
  n=6 if m=='C' else 4 if m=='Q' else 2
  getattr(p,{'M':'moveTo','L':'lineTo','Q':'quadTo','C':'cubicTo'}[m])(*(float(b) for b in z[i:i+n]));i+=n
  if m=='M':m='L'
 return p
def art(q,c=P,o=I,w=2.5):
 p=path(q);show(p,c)
 if w:show(p,o,w)
def bez(x,y,*args):
 p=sk.Path().moveTo(x,y)
 for i in range(0,len(args),6):p.cubicTo(*args[i:i+6])
 return p
def quad(x,y,u,v,b,d):return sk.Path().moveTo(x,y).quadTo(u,v,b,d)
def arc(x,y,rx,ry,a,b,col=I,w=2):
 p=sk.Path().addArc(sk.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),a,b-a);show(p,col,w)
def nib(x,y,u,v,w,c=I):
 dx=u-x;dy=v-y;r=hypot(dx,dy)+.0001;ox=-dy*w/r;oy=dx*w/r
 show(sk.Path().moveTo(x,y).quadTo(x+.54*dx+ox,y+.54*dy+oy,u,v).quadTo(x+.35*dx-ox,y+.35*dy-oy,x,y),c)
def star(x,y,r,c=I,n=4,ratio=.22,a=0):
 return poly([(x+sin(pi*i/n+a)*r*(ratio if i%2 else 1),y-cos(pi*i/n+a)*r*(ratio if i%2 else 1)) for i in range(n*2)],c)
def trace(p,t=1,c=R,w=9):
 if t<=0:return
 if t>=1:show(p,c,w);return
 pm=sk.PathMeasure(path(p),False);q=sk.Path();pm.getSegment(0,pm.getLength()*t,q,True);show(q,c,w)
def redline(p,t=1,w=10,col=R):
 if t<=0:return
 trace(p,t,col,w)
 with at(.2,w*.59):trace(p,t,alpha(col,.62),w*.2)
 with at(1,-w*.7):trace(p,t,alpha(col,.48),w*.12)
faces={k:sk.Typeface.MakeFromFile(str(S/'fonts'/f'{name}.ttf')) for k,name in zip('bitw',['EBGaramond-SemiBold','EBGaramond-MediumItalic','Anton-Regular','Caveat-Medium'])}
@lru_cache(600)
def font(sz,face='b'):
 f=sk.Font(faces[face],sz);f.setSubpixel(True);f.setHinting(sk.FontHinting.kNone);f.setLinearMetrics(True);f.setEdging(sk.Font.Edging.kAntiAlias);return f
@lru_cache(4096)
def letters(s,face='b',track=0):
 f=font(1000,face);ids=f.textToGlyphs(s);ws=f.getWidths(ids)
 if 0 in ids:raise ValueError('Unavailable glyph '+s)
 p=sk.Path();dx=0
 for i,gid in enumerate(ids):
  g=f.getPath(gid)
  if g:p.addPath(g,dx,0)
  dx+=ws[i]+track
 return p,dx-track
def length(s,sz,face='b',track=0):return letters(s,face,track)[1]*sz/1000
def text(s,x,y,sz,col=I,face='b',align='c',maxw=None,track=0,reveal=1,rim=0,weight=0):
 if not s or reveal<=0:return 0
 p,v=letters(s,face,track)
 if maxw:sz=min(sz,maxw*1000/v)
 w=v*sz/1000
 l=x-{'l':0,'c':.5,'r':1}[align]*w
 if A.test:
  ma=A.c.getTotalMatrix();A.boxes.append((s,round(sz*ma.getMaxScale()*1920/A.width,1),round(w,2),maxw,ma.mapXY(l,y).x(),ma.mapXY(l+w,y).x()))
 with at(l,y,sz/1000):
  if reveal<1:clip(-120,-1400,(v+180)*reveal,2000)
  if rim:show(p,P,rim*1000/sz)
  show(p,col)
  if weight:show(p,col,weight*1000/sz)
 return w
def hand(s,x,y,sz,t=1,a=-5,maxw=None,align='c',col=R):
 with at(x,y,1,a):return text(s,0,0,sz,col,'w',align,maxw,reveal=t,weight=sz*.016)
def register():
 # Save the sheet-to-lens transform before drawing reliefs on the page.
 iv=sk.Matrix()
 if A.c.getTotalMatrix().invert(iv):A.fibre=iv
def screen(x=960,y=540,z=1,angle=0):
 A.c.translate(960,540);A.c.rotate(angle);A.c.scale(z,z);A.c.translate(-x,-y);register()
def platecache(f):
 @lru_cache(80)
 def build(*args):
  old=A.c;rec=sk.PictureRecorder();A.c=rec.beginRecording(sk.Rect.MakeLTRB(-5000,-4000,5000,4000))
  try:f(*args)
  finally:A.c=old
  return rec.finishRecordingAsPicture()
 def draw(*args):
  if A.test:f(*args)
  else:A.c.drawPicture(build(*args))
 return draw
@lru_cache(32)
def keypaint(d,c):
 fx=sk.ImageFilters.ColorFilter(sk.ColorFilters.Blend(c,sk.BlendMode.kSrcIn),sk.ImageFilters.Dilate(d,d))
 return sk.Paint(ImageFilter=fx)
@contextmanager
def keyline(x,y,w,h,d=4,c=P):
 rec=sk.PictureRecorder();old=A.c;A.c=rec.beginRecording(sk.Rect.MakeXYWH(x,y,w,h))
 try:yield
 finally:
  A.c=old;p=rec.finishRecordingAsPicture()
  from cutstock import lay;lay(A.c,p,d,c)
