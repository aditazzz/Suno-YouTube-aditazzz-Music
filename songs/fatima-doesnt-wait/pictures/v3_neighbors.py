"""Separate ink impressions of moving objects on the desk, in camera coordinates."""
import concurrent.futures as cf
import cv2, numpy as np, sys, json
from itertools import combinations
from v3_exit import *
from v3_cut import D
cv2.setNumThreads(1)

def inspect(f):
    A.begin(1920)
    q=Frame(f)
    x,cam=lens(q)
    screen(*cam)
    hits={};shapes={}
    def take(label):
        m=(A.buf[:,:,3]>184).astype('uint8')
        a,b,w,h=cv2.boundingRect(m)
        if w:
            rect=(a,b,a+w,b+h)
            shapes[label]=(*rect,m[b:b+h,a:a+w].copy())
    points=list(positions(q,x))
    ties={}
    for kind,pos,t,s in points:
        A.c.clear(0)
        ties[kind]=play(kind,pos,t,s)
        take(kind)
    A.c.clear(0)
    lightrope(ties['last'],ties['first'],points[4][2])
    take('line')
    A.c.clear(0)
    binding.rider(q,x,path0(x),tangent(x),.833+.244*ease(q.u,.04,.71),pi*kclock(q.f),bend=11,lean=7,pocket=True)
    take('lead')
    for l,r in combinations(shapes.keys(),2):
        if r=='line' and l in ('first','last'):continue
        x,y,a,b,L=shapes[l];u,v,c,d,R=shapes[r]
        t=max(y,v);z=min(b,d);m=max(x,u);n=min(a,c)
        if t>=z or m>=n:continue
        cover=int(np.sum(L[t-y:z-y,m-x:n-x]&R[t-v:z-v,m-u:n-u]))
        if cover:hits[l+' '+r]=cover
    boxes={k:v[:4] for k,v in shapes.items()}
    return f,dict(hits=hits,boxes=boxes)
def run(label):
    with cf.ProcessPoolExecutor(5) as pool:data=dict(pool.map(inspect,range(6120,6281)))
    (D/(label+'.json')).write_text(json.dumps(data,indent=2))
    print([(k,v['hits']) for k,v in data.items() if v['hits']][:50])
    for who in ('lead','first','last','little'):
        boxes=[(k,*v['boxes'][who]) for k,v in data.items() if who in v['boxes'] and (who=='lead' or k>=6154)]
        print(who,min(boxes,key=lambda x:x[1]),max(boxes,key=lambda x:x[3]))
if __name__=='__main__':run(sys.argv[1])
