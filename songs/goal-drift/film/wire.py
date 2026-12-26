"""One wire, many shapes. A shape is a planar curve stored as its bend (tangent angle along its length), so going from one
shape to another really bends the wire instead of sliding points. All shapes run the same way: hand end -> head -> front ->
foot -> back -> chest, which is the order of a real gem clip (outer end, top loop, bottom loop, inner loop)."""
import numpy as np, math
N=420
def smooth(P,n=N):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(Q)-2):
        p0,p1,p2,p3=Q[i-1:i+3]; a=.5
        t0=0;t1=t0+max(np.linalg.norm(p1-p0),1e-6)**a;t2=t1+max(np.linalg.norm(p2-p1),1e-6)**a;t3=t2+max(np.linalg.norm(p3-p2),1e-6)**a
        for t in np.linspace(t1,t2,40,endpoint=False):
            A1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1;A2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2;A3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
            B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2;B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3; out.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    out.append(P[-1]); R=resample(np.array(out),n)
    for _ in range(26): R[1:-1]=R[1:-1]*.5+(R[:-2]+R[2:])*.25
    return resample(R,n)
def resample(P,n=N):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,d[-1],n); return np.stack([np.interp(u,d,P[:,k]) for k in range(P.shape[1])],1)
class Shape:
    def __init__(s,P,depth=None,anchor='foot',raw=False):
        P=resample(np.array(P,float)) if raw else smooth(P); d=np.diff(P,axis=0); s.th=np.unwrap(np.arctan2(d[:,1],d[:,0])); s.L=np.linalg.norm(d,axis=1).sum(); s.P=P
        k=np.linspace(0,1,N); s.dep=np.zeros(N) if depth is None else np.interp(k,[a for a,_ in depth],[b for _,b in depth]); s.foot=np.array([P[:,0].mean()*0,P[:,1].min()])
def build(th,L,cx):
    st=L/(N-1); d=np.stack([np.cos(th),np.sin(th)],1)*st; P=np.vstack([[0,0],np.cumsum(d,0)]); P[:,1]-=P[:,1].min(); P[:,0]+=cx-P[int(N*.62),0]; return P
def norm(sh,ref):   # same number of turns as ref so the morph never adds a loop
    m=np.median(sh.th[int(N*.4):int(N*.7)]-ref.th[int(N*.4):int(N*.7)]); sh.th=sh.th-2*math.pi*round(m/(2*math.pi)); return sh
def mix(a,b,t,wave=0.):
    """t may vary along the wire: wave>0 lets the bend travel from the hand end to the chest"""
    k=np.linspace(0,1,N-1); w=np.clip((t*(1+wave)-k*wave),0,1) if wave else np.full(N-1,t); w=w*w*(3-2*w); th=a.th*(1-w)+b.th*w; L=a.L*(1-t)+b.L*t
    i=int(N*.62); cx=a.P[i,0]*(1-t)+b.P[i,0]*t; P=build(th,L,cx); wd=np.r_[w,w[-1]]; return P,a.dep*(1-wd)+b.dep*wd
def arc(cx,cy,r,a0,a1,n=24): return [(cx+r*math.cos(a0+(a1-a0)*i/n),cy+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def ln(p,q,n=20): return [(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n) for i in range(1,n)]
def clip(h=3.4,R=.5):
    r=.31; pi=math.pi
    return Shape([(-R,1.1)]+ln((-R,1.1),(-R,h-R))+arc(0,h-R,R,pi,0)+ln((R,h-R),(R,.42))+arc(.07,.42,.43,0,-pi)+ln((-.36,.42),(-.33,h-1.05))+arc(-.02,h-1.05,r,pi,0)+ln((.29,h-1.05),(.29,1.0))+[(.29,1.)],raw=True,depth=[(0,.0),(.30,0),(.5,0),(.62,.07),(1,.07)])
# a figure drawn with one line, facing +x: hand, elbow, shoulder, round the head, throat, chest, waist, skirt, hem, back, heart
def person(hand=(1.05,2.42),elbow=(.52,2.02),lean=0.,head=(.13,3.42),hem=1.0,train=1.0,dh=0.,bow=0.):
    hx,hy=head; r=.31
    P=[hand,((hand[0]+elbow[0])/2+.03,(hand[1]+elbow[1])/2-.05),elbow,(.10,2.40),(-.20,2.74),(-.13,3.0),(hx-.31,hy-.06),(hx-.22,hy+.22),(hx+.06,hy+.33),(hx+.29,hy+.14),(hx+.27,hy-.16),(hx+.07,hy-.31),(.02,2.93),(.10,2.68),(.31,2.38),(.24,2.05),(.12,1.78),(.24,1.40),(.46,.85),(.66*hem,.30),(.70*hem,.05),(.35,.0),(-.4,.0),(-1.05*train,.02),(-1.28*train,.09),(-1.02*train,.34),(-.62,.86),(-.33,1.42),(-.22,1.80),(-.30,2.18),(-.24,2.50),(-.04,2.55),(.10,2.40),(.07,2.22),(-.05,2.18),(-.11,2.29),(-.02,2.37)]
    P=np.array(P,float); y=P[:,1]; P[:,0]+=lean*np.clip(y/3.4,0,None)**1.6
    if bow: # head bows forward
        c=np.array([.0+lean*.75,2.85]); m=(y>2.9)&(np.arange(len(P))>4)&(np.arange(len(P))<13); a=-bow; R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); P[m]=(P[m]-c)@R.T+c
    return Shape(P,depth=[(0,-.42),(.05,-.30),(.13,0),(.35,0),(1,0)])
