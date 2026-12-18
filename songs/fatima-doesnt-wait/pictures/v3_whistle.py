"""The corners of the smile draw in on the first breath out of the stop."""
from hero_ink import *
import hero_portrait
from types import FunctionType

def lips(k,s):
    # Keep the cheek and chin shading intact. The two lip edges meet at the corners.
    with at(-55-6*k,115-1.3*k,1,-2.1-s*1.4):
        wash(-2,12,39-11*k,14,0x778f3441)
        cutline(quad(-16+5*k,23,-2,25+4*k,14-4*k,21),3,0x94672938)
        a=-40+21*k;b=44-22*k
        y=-6+6*k;u=(-10-4*s)*(1-k)-2*k
        mid=-1-8*k
        upper=bez(a,y,a+9,-6-4*k,-19+9*k,-14-4*k,-8+2*k,-12-4*k,
                  -4,-11-4*k,-3,-9-4*k,0,-10-3*k,15-6*k,-18-2*k,b-8,-6-4*k,b,u,
                  b-9,u+2,10,mid-1,0,mid,-11,mid-1,a+10,y+4,a,y)
        lower=bez(a,y,a+9,y+3,-9,0,0,0,9,0,b-10,u+3,b,u,
                  b-5,u+9,17-6*k,15+6*k,3-k,16+5*k,-17+5*k,20+3*k,a+8,6,a,y)
        show(lower,grad(-9,1,0,19,[0xffa64a57,0xffe68981,0xffc65a62]))
        show(upper,grad(a,-15,b,2,[0xff9c4854,0xffac5259,0xff80384e]))
        seal=bez(a,y,a+12,y+2,-14,mid,0,mid,14,mid,b-10,u+3,b,u,
                  b-8,u+5,13-7*k,4+9*k,0,4+8*k,-12+5*k,4+9*k,a+9,y+4,a,y)
        show(seal,grad(0,-10,0,11,[BROWN,0xff2d1528,0xff843345]))
        if k<1:
            with at(op=1-ease(k,0,.62)):
                show(bez(-23,-3,-6,1,1,2,28,-5,8,5,-9,4,-23,-3),0xffffddaa)
        cutline(quad(a+3,y-4,-14+5*k,-16-4*k,-4,-11-4*k),2.5,0xfff8a66a)
        cutline(quad(a+3,y+3,-4,27+9*k,b-3,u+2),2.3,0xff973643)
        cutline(quad(-14+5*k,9+4*k,-6,14+4*k,4,11+4*k),3.8,0xffffb682)
        nib(6,10+4*k,10,8+4*k,2.27,0xffffd2a5)
        cutline(quad(b-8,u+3,b,u,b+4,u-4),3.1,BROWN)

def blowing(ref,t,glasses,k):
    fn=hero_portrait.portrait
    FunctionType(fn.__code__,dict(fn.__globals__,half_smile=lambda s:lips(k,s)))(ref,t,glasses)
