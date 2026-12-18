from timecode import *
from finish import *
from engrave import dust
from concussion import register_hit,fall
def render(f,width=960,kind='film',hide=False):
 outwidth=width
 if width>=1280:width*=int(os.environ.get('ERRATA_SAMPLE','2'))
 A.begin(width); A.hide=hide
 if kind=='model':
  from c4look import look as model
  model(f)
  return finish(dest=outwidth)
 q=Frame(f)
 hit=register_hit(q)
 if q.sec=='INTRO':
  from start import entry
  entry(q)
 elif q.sec=='V1':
  from promenade import walkverse
  walkverse(q)
 elif q.sec=='V2':
  from objections import the_duties,sweet
  if q.key=='Sweet':sweet(q)
  else:the_duties(q)
 elif q.sec=='CH1':
  from surf import ride
  ride(q)
 elif q.sec=='V3':
  from chart import chart
  chart(q)
 elif q.sec=='CH2':
  from spread import many
  many(q)
 elif q.sec=='BRIDGE':
  from romance import romance
  romance(q)
 elif q.sec=='BUILD':
  from illumination import book
  book(q)
 elif q.sec=='FINAL':
  from popup import pop
  pop(q)
 elif q.sec=='OUTRO':
  from binding import end
  end(q)
 else:raise ValueError(q.key)
 A.c.restoreToCount(1);A.c.resetMatrix();A.c.scale(width/1920,width/1920)
 if hit:fall(hit)
 if q.key!='Binding':dust(q.g,q.night)
 return finish(*q.offset,q.night,dest=outwidth)
