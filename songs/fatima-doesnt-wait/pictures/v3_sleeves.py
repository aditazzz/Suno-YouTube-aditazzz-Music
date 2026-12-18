"""Keep the inside seam defined at full extension without moving the wrist or shoulder."""
from types import FunctionType
import cast
from press import *
def flex(root,end,l1,l2,side):
    length=hypot(end[0]-root[0],end[1]-root[1])
    scale=max(1,(length+1.7)/(l1+l2))
    return cast.ik(root,end,l1*scale,l2*scale,side)
def local(function,**k):
    return FunctionType(function.__code__,dict(function.__globals__,**k),function.__name__,function.__defaults__)
close=local(cast.close_sleeve,ik=flex)
sleeve=local(cast.sleeve,close_sleeve=close)
fatima=local(cast.fatima,sleeve=sleeve,ik=flex)

# A left-facing impression keeps the four blocks in reading order.
import couture
def verso():
    with at(0,0,-1,0,1):couture.wool()
reverse_cap=local(couture.beanie,wool=verso)
verso_actor=local(fatima,beanie=reverse_cap)
