"""Two yarns in the same stockinette. Only the colour plates use this cap."""
from hero_ink import *
import hero_knit
from types import FunctionType

# Each pair of legs in a stitch is a different face of the same thread.
# Ten rows. The letters are made by changing yarn on complete stitches.
chart=(
'110000 011110 110000011 111111',
'110000 111111 110000011 111111',
'110000 110011 011000110 110000',
'110000 110011 011000110 110000',
'110000 110011 011000110 111110',
'110000 110011 001101100 111110',
'110000 110011 001101100 110000',
'110000 110011 001111100 110000',
'111111 111111 000111000 111111',
'111111 011110 000111000 111111')
chart=tuple(row.replace(' ','00') for row in chart)
@platecache
def stitches():
    r=rng(1680)
    for j in range(-3,14):
        for i in range(-3,len(chart[0])+4):
            u=(i-(len(chart[0])-1)*.5)/16
            v=(j-4.5)*6.65
            x=-4+u*(153-12*u*u+.24*v)+r.uniform(-.27,.27)
            y=-177+v+10.6*u*u-2*u+r.uniform(-.19,.19)
            if y<-229 or y>-124 or abs(x)>163:continue
            front=0<=j<len(chart) and 0<=i<len(chart[0]) and chart[j][i]=='1'
            shade=sat(.46+.47*u)
            scale=1-.21*u*u+.0018*v
            with at(x,y,scale,-14*u+1,.98):
                if front:
                    a=tint(0xfffe8877,0xffe55062,shade)
                    b=tint(0xfff66254,0xffc83651,shade)
                    c=tint(0xffffb584,0xfffb7580,shade)
                    if i<6:
                        a=tint(a,0xffffb298,.53)
                        b=tint(b,0xffff9987,.53)
                        c=tint(c,0xffffc096,.44)
                else:
                    a=tint(0x60ff6854,0x47ef4756,shade)
                    b=tint(0x459b0f2e,0x49780829,shade)
                    c=0x47fd8072
                pen('M-3.42 -3.8 Q-2.83 .3 .04 3.42',4.45,a)
                pen('M.06 3.42 Q3.04 .5 3.42 -3.9',4.4,b)
                nib(-4,-3.6,-.7,3.45,1.14,c)
                nib(2.65,-3.5,.4,2.6,1.2,a)
                if r.random()<.16:nib(-4.3,-2.3,-1.7,-4.4,1.3,c)
# Substitute only in our private copy of the approved cap function.
_loom=hero_knit.knit
knit=FunctionType(_loom.__code__,dict(_loom.__globals__,monogram=stitches),'knit',_loom.__defaults__)

def plate():
    import hero
    from finish import savepic
    hero.knit=knit
    dest=O/'v3/hat'
    dest.mkdir(parents=True,exist_ok=True)
    pic=hero.shot(1680)
    for name,buf in [('hero_knitted',pic),('hero_knitted_390',hero.phone(pic)),
                     ('hat_1to1',pic[:434,497:991])]:
        savepic(dest/(name+'.png'),buf)
if __name__=='__main__':plate()
