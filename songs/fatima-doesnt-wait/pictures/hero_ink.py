"""Pigments and cutting tools for the colour plate. Same coordinates and press as Errata."""
from press import *

# Black key and overprints. A cool blue key in the distance, aubergine at the lens.
KEY=0xff23182e
DEEP=0xff16162d
BERRY=0xff661f37
CLAY=0xffa64d49
LIT=0xffffdf8c
SUN=0xfffff1b8
MILK=0xfffff1d3
PEARL=0xfff4d6be
VIOLET=0xff654365
SAND=0xffffb369
COPPER=0xffbf6a46
BROWN=0xff412036
GOLD=0xfff8b758
COLD=0xff27203e
DYE=0xff301c37

def wash(x,y,rx,ry,col,fall=1.0):
    """Elliptical, feathered pool of reflected colour."""
    with at(x,y,rx,0,ry):
        dot(0,0,1,radial(0,0,1,[col,alpha(col,(col>>24)/255*.54),alpha(col,0)],[0,.5*fall,1]))

def pen(q,w=2,col=KEY):
    show(q,col,w)

def whole(q,fill,width=4,edge=KEY):
    art(q,fill,edge,width)

def xy(z):
    return z.real,z.imag

def curve(*z):
    return bez(*[v for p in z for v in xy(p)])

def cutline(q,r=2,col=KEY,start=.02,end=.04,tilt=.45):
    """Tapered engraving stroke following a path, weighted toward the bend."""
    pm=sk.PathMeasure(path(q),False)
    L=pm.getLength()
    if L<.1:return
    n=min(120,max(8,int(L/5)))
    left=[];right=[]
    for i in range(n+1):
        t=i/n
        pos,tan=pm.getPosTan(L*t)
        u=complex(pos.x(),pos.y())
        delta=.5*r*complex(-tan.y(),tan.x())*(mix(start,end,t)+sin(pi*t**(.5+tilt))**.82)
        left.append(xy(u+delta));right.append(xy(u-delta))
    poly(left+right[::-1],col)

def gold(x,y,u,v):
    return grad(x,y,u,v,[0xfffff4b3,0xffd77335,0xffffd675,0xfffff1a9,0xffae4c39,0xfff6ae47],[0,.23,.43,.6,.79,1])
