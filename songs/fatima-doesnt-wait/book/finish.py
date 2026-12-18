from press import *
import cv2,ctypes
cv2.setNumThreads(1)
def paper():
 aim=W/'grain.npy'
 if not aim.is_file():
  g=np.random.default_rng(263);n=2048
  def layer(s,t):return cv2.resize(g.standard_normal((n//t,n//s),dtype='f'),(n,n),interpolation=cv2.INTER_CUBIC)
  z=layer(1,1)*2.8+layer(4,3)*1.7+layer(23,16)*1.45+layer(120,180)*2.4
  for i in range(25000):
   x,y=g.integers(0,n,2);d=g.uniform(2,15);a=g.normal(0,.72);l=round(d*cos(a));h=round(d*sin(a));v=g.choice([-1,1])*g.uniform(2,9)
   cv2.line(z,(x,y),(x+l,y+h),v,1)
   if i%5==0:cv2.line(z,(x,y+1),(x+l,y+h+1),-v*.6,1)
  for i in range(1800):
   x,y=g.integers(0,n,2);cv2.circle(z,(x,y),i%2,float(-g.uniform(5,47)),-1)
  np.save(aim,z.clip(-70,70).astype('int8'))
 return np.load(aim,mmap_mode='r')
grain=paper()
press=ctypes.CDLL(str(W/'register.dylib')).impress
press.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_int];press.restype=None
def finish(u=0,v=0,night=False,dest=None):
 x=A.buf;h,w=x.shape[:2]
 # Exact 2x2 coverage integration at the film gate, before the paper tooth and bite.
 factor=1.0
 if dest and w!=dest:
  factor=w/dest
  w=dest;h=dest*9//16;x=cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA)
 soft=cv2.GaussianBlur(x,(5,5),max(.7,w*.00087))
 geom=[0.,0.,1920/w,0.,0.,1920/w]
 if getattr(A,'fibre',None) is not None:
  # For a dimensional plate use the tangent plane at the centre of the lens.
  def point(ix,iy):
   p=A.fibre.mapXY((ix+.5)*factor,(iy+.5)*factor);return p.x(),p.y()
  h0=w*.5;v0=h*.5;step=12.
  x0,y0=point(h0,v0);x1,y1=point(h0+step,v0);x2,y2=point(h0,v0+step)
  a,b,c,d=(x1-x0)/step,(y1-y0)/step,(x2-x0)/step,(y2-y0)/step
  geom=[x0-a*h0-c*v0,y0-b*h0-d*v0,a,b,c,d]
 geo=np.rint(np.array(geom)*65536).astype(np.int32)
 out=np.empty_like(x)
 press(out.ctypes.data,x.ctypes.data,soft.ctypes.data,grain.ctypes.data,w,h,geo.ctypes.data,int(night))
 return out
def savepic(name,x):cv2.imwrite(str(name),cv2.cvtColor(x,cv2.COLOR_RGBA2BGR))
if __name__=='__main__':
 A.begin(1920);text('Fig. 7. Fatima waits.',920,590,151);hand('doesn’t wait',1320,462,161);redline(bez(1110,560,1300,534,1400,566,1500,536))
 savepic(W/'proof.jpg',finish())
