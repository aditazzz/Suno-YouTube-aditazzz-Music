from press import *
from bisect import bisect_right
import json
def get(k):return json.loads((B/(k+'.json')).read_text())
shots,stops,beats,sections,words,lyrics=map(get,['shots','stops','beats','sections','words','timed'])
st={q['name']:q for q in stops};byname={q['name']:q for q in shots}
cuts=[q['a'] for q in shots]
beats30=[q['frame'] for q in beats['hits']];down=[q['frame'] for q in beats['hits'] if q['down']]
snare=beats['snares'];kicks=beats['kicks']
def word(i,j=0):return round(lyrics[i]['wt'][j]*30)
def closest(f,arr=snare):return min(arr,key=lambda v:abs(f-v))
def last(f,arr=beats30):
 k=bisect_right(arr,f)
 return arr[k-1] if k else -1000
def clock(f):
 return f-sum(max(0,min(f,z['b']-1)-z['a']) for z in stops)
def within(f):return next((z for z in stops if z['a']<=f<z['b']),None)
class Frame:
 def __init__(self,f):
  self.f=f;self.sh=q=shots[bisect_right(cuts,int(f))-1];self.key=q['name'];self.sec=q['sec'];self.index=int(q['id'])
  self.a=a=q['a'];self.b=b=q['b'];self.d=f-a;self.v=(f-a)/(b-a);self.hold=r=within(f)
  self.t=t=r['a'] if r else f
  self.g=g=clock(f);self.dur=max(1,clock(b)-clock(a));self.u=(g-clock(a))/self.dur
  self.k=exp(-.38*(t-last(t,kicks))) if t>=0 else 0
  self.hit=exp(-.235*(t-last(t,snare)))
  self.pulse=exp(-.27*(t-last(t)))
  self.offset=(int(g*.42),int(g*.071))
  self.night=False
 def cue(self,j=0):return word(self.sh['line'],j)
 def rel(self,t):return (clock(t)-clock(self.a))/self.dur
 def info(self):return (self.key,self.f,self.t,self.g,self.k,self.hit)
A.hide=False
@contextmanager
def live():
 if A.hide:
  old=A.c;rec=sk.PictureRecorder();A.c=rec.beginRecording(sk.Rect.MakeWH(1,1))
  try:yield
  finally:A.c=old
 else:yield
def kclock(f,seq=snare):
 i=bisect_right(seq,f)-1;i=max(0,min(len(seq)-2,i))
 return i+seg(f,seq[i],seq[i+1])
