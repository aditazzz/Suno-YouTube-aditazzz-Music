"""text -> centre-line wire strokes (units: 1 = font size). strokes ordered left to right"""
import numpy as np, json, sys
from PIL import Image,ImageDraw,ImageFont
from skimage.morphology import skeletonize
from scipy.ndimage import gaussian_filter, gaussian_filter1d
def strokes(txt,font,idx=0,S=420,soft=3.):
    f=ImageFont.truetype(font,S,index=idx); b=f.getbbox(txt); im=Image.new('L',(b[2]-b[0]+120,b[3]-b[1]+120)); ImageDraw.Draw(im).text((60-b[0],60-b[1]),txt,font=f,fill=255)
    K=skeletonize(gaussian_filter(np.asarray(im,float),soft)>110); pts=set(map(tuple,np.argwhere(K))); nb=lambda p:[q for q in ((p[0]+i,p[1]+j) for i in (-1,0,1) for j in (-1,0,1) if i or j) if q in pts]
    used=set(); out=[]; ends=sorted([p for p in pts if len(nb(p))==1],key=lambda p:p[1])
    def walk(p):
        path=[p]; used.add(p)
        while True:
            c=[q for q in nb(path[-1]) if q not in used]
            if not c:
                r=[q for q in nb(path[-1]) if q not in path[-6:]]
                if r and len(path)>8: path.append(r[0])
                return path
            d=np.array(path[-1])-np.array(path[max(0,len(path)-12)]); c.sort(key=lambda q:-np.dot(np.array(q)-np.array(path[-1]),d)/(np.linalg.norm(np.array(q)-np.array(path[-1]))+1e-9)); q=c[0]
            for z in c[1:]:
                if abs(z[0]-q[0])+abs(z[1]-q[1])==1 and len(nb(z))<=3: used.add(z)
            used.add(q); path.append(q)
    for e in ends:
        if e not in used: out.append(walk(e))
    for p in sorted(pts,key=lambda p:p[1]):
        if p not in used and any(q not in used for q in nb(p)): out.append(walk(p))
    R=[]
    for w in out:
        if len(w)<S*.045: continue
        a=np.array(w,float); a=np.stack([a[:,1],-a[:,0]],1); cl=np.hypot(*(a[0]-a[-1]))<3; m='wrap' if cl else 'nearest'; e0,e1=a[0].copy(),a[-1].copy(); a=np.stack([gaussian_filter1d(a[:,k],7,mode=m) for k in (0,1)],1)
        if not cl: a[0],a[-1]=e0,e1
        R.append((a[::4]/S).tolist()+[(a[-1]/S).tolist()])
    A=np.concatenate([np.array(r) for r in R]); c=(A.min(0)+A.max(0))/2; R=[(np.array(r)-c).tolist() for r in R]; return sorted(R,key=lambda r:min(p[0] for p in r)),(A.max(0)-A.min(0)).tolist()
if __name__=='__main__':
    Fs=[('/System/Library/Fonts/Supplemental/Savoye LET.ttc',0),('/System/Library/Fonts/Supplemental/SnellRoundhand.ttc',0),('/System/Library/Fonts/Supplemental/Brush Script.ttf',0),('assets/fonts/Caveat-Medium.ttf',0)]
    I=Image.new('RGB',(1500,1500),'#1a1030'); d=ImageDraw.Draw(I)
    for k,(f,i) in enumerate(Fs):
        for tx,sc,x0,y0 in (('Goal Drift',210,400,190),('They Got Married',150,1080,190)):
            R,wh=strokes(tx,f,i); print(k,tx,len(R),[round(v,2) for v in wh])
            for r in R: d.line([(x0+p[0]*sc,y0+k*370-p[1]*sc) for p in r],fill='#ffe9cf',width=8,joint='curve')
    I.save('look/wiretext.png')
