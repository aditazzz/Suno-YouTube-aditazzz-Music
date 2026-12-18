"""Sand grains in delivery coordinates, with word-level optical bounds."""
from timeline import *
from functools import lru_cache
import numpy as np, cv2, itertools
from PIL import Image,ImageFont,ImageDraw
cv2.setNumThreads(1)
FONT=str(SRC/'film_S2/EBGaramond-SemiBold.ttf')
SIZE=72
ANCHOR=108
BASE=984
F=ImageFont.truetype(FONT,SIZE)
CUES={f:i for i,l in enumerate(LINES) for f in range(int(l['s']*30),int(l['e']*30))}
def smooth(t):
    u=np.clip(t,0.,1.)
    return u*u*(3-2*u)
def metadata(f):
    seg=segment(f)
    p=OUT/'raw480'/f'{f:04}.json' if f in CHANGE else ROOT/'codex/work'/('film' if seg.startswith('S') else 'look2')/'proofs'/seg/f'{f:04}.json'
    if f not in CHANGE and (1560<=f<=1605 or 4866<=f<=5240 or 6700<=f<=6730):
        p=OUT.parent/'film.1/.work/raw'/seg/f'{f:04}.json'
    if not p.is_file():return {}
    return json.loads(p.read_text())
def plan():
    result=[]
    for i,l in enumerate(LINES):
        ww=l['words'];n=len(ww)
        candidates=[]
        obstacles=[]
        for f in range(int(l['s']*30),int(l['e']*30)):
            for role,x,y,r,b in metadata(f).get('boxes',[]):
                if role in ('Traveller','Dreamer') or role=='Thread' and 6480<=f<=6737:
                    if b>=708:obstacles.append((f,x,y,r,b))
        obs=np.asarray(obstacles).reshape(-1,5)
        for rows in range(1,4):
            for breaks in itertools.combinations(range(1,n),rows-1):
                chunks=list(zip((0,)+breaks,breaks+(n,)))
                widths=[F.getlength(' '.join(ww[a:b])) for a,b in chunks]
                if max(widths)>881:continue
                for right in [False,True]:
                    X=1920-ANCHOR-round(max(widths)) if right else ANCHOR
                    hits=set();depth=0
                    for j,((a,b),width) in enumerate(zip(chunks,widths)):
                        y=BASE-80*(rows-j-1)
                        f0,x0,y0,x1,y1=obs.T
                        overlap=np.minimum.reduce([x1-X,X+width-x0,y1-y+52,y+20-y0])
                        mask=(overlap>-15)&(f0>=wwt(l,a)-6)
                        hits.update(f0[mask]);depth+=max(0,overlap[mask].max(initial=-15)+15)
                    penalty=abs(max(widths)-min(widths))*.12 + 95*rows+right*460+max(0,max(widths)-759)*2
                    candidates.append((len(hits)*2000+depth+penalty, len(hits), X,breaks,sorted(map(int,hits))[:5]))
        _,hit,x,br,spots=min(candidates)
        result.append([x,list(br)])
        if hit or x!=ANCHOR:print(i,hit,x,br,spots)
    (HERE/'placements.json').write_text(json.dumps(result))
def wwt(l,i):return l['wt'][i]*30
@lru_cache(None)
def positions():return json.loads((HERE/'placements.json').read_text())
@lru_cache(6)
def grains(i):
    l=LINES[i];x,br=positions()[i]
    return shape(i,l['words'],l['wt'],x,BASE,SIZE,br)
def shape(i,words,wt,x,base,size,br):
    rng=np.random.default_rng(711+i);font=ImageFont.truetype(FONT,size)
    cap=-font.getbbox('H',anchor='ls')[1]
    data=[];pen=x
    for j,w in enumerate(words):
        if j in br:pen=x
        y=base-80*sum(j<k for k in br)
        im=Image.new('L',(int(font.getlength(w)+48),size*2))
        ImageDraw.Draw(im).text((20,size+8),w,font=font,fill=255,anchor='ls',stroke_width=1)
        v,u=np.nonzero(im)
        field=np.vstack([u+round(pen)-20,y+v-size-8,np.asarray(im)[v,u]/255,
                         np.full(len(v),30*wt[j]),rng.random((5,len(v))),np.full(len(v),j)])
        data.append(field.astype('f'))
        pen+=font.getlength(w)+font.getlength(' ')
    return np.hstack(data),cap
def deposit(im,x,y,a,shine,scale=1.,tone=(176,222,255)):
    # Work only in the occupied tile. Accumulation gives scattered grains
    # independent glints and a common soft shadow against bright terrain.
    l=max(0,int(x.min())-24)//4*4;t=max(0,int(y.min())-24)//4*4
    w=(min(1920,int(x.max())+28)//4*4-l);h=min(1080,int(y.max())+28)//4*4-t
    idx=(y-t)*w+x-l
    c=np.minimum(1,np.bincount(idx,a,minlength=w*h).reshape(h,w).astype('f'))
    d=np.minimum(1.18,np.bincount(idx,a*shine,minlength=w*h).reshape(h,w).astype('f'))
    shadow=np.minimum(.85,2.4*cv2.GaussianBlur(c,(27,27),4.1))
    alpha=c+(1-c)*np.roll(shadow,3,0)
    out=np.dstack([np.minimum(255*c,col*d) for col in tone]+[alpha])
    s=1920//im.shape[1]
    if s>1:out=cv2.resize(out,(w//s,h//s),interpolation=cv2.INTER_AREA)
    target=im[t//s:(t+h)//s,l//s:(l+w)//s]
    target[:]=np.clip(target*(1-out[:,:,3:4])+out[:,:,:3]+.5,0,255).astype('uint8')
def trace(im,f,data,cap,i,end,title=False):
    x,y,a,on,g,p,lift,r,salt,word=data[:,data[3]<f+(54 if title else 7)]
    if title:
        inc=smooth((on-f+11*p+6*x/1920)/34)
        leave=smooth((f-end+24-9*g-4*x/1920)/18)
        X=x-inc*(13+36*r)+leave*(60+134*g)
        Y=y+inc*(19+23*lift)-leave*(31+121*r)+np.sin(x*.024+f*.092+p)*4
        # Sand lifts off the moving near flank and seats in its slope.
        Y+=.000035*(x-720)**2-.029*(x-100)+.17*(f-402)
        a*=np.minimum(1,1.7*(1-inc))*(1-leave)
    else:
        inc=smooth((on-f+1.6*p-1)/6)
        inc=np.where(word==0,smooth((on-f+1.6*p)/3.7),inc)
        duration=min(10,max(4,(end-data[3,-1])*.51))
        leave=smooth((f-end+duration*(.55+.45*g)+.8)/(duration*.8))
        X=x+(18+34*r)*leave-(16+30*g)*inc
        Y=y-(8+34*lift)*leave-(5+24*lift)*inc+np.sin(x*.06+p*5+f*.19)*(inc+leave)*7
        a*=((1-inc)**1.35*(1-leave)**1.17)
    a*=.89+.11*salt
    ok=a>.018
    if not ok.any():return None
    xx=np.rint(X[ok]).astype('i');yy=np.rint(Y[ok]).astype('i');wi=word[ok].astype('i')
    bounds=[]
    for j in np.unique(wi):
        m=wi==j
        b=list(map(int,[j,xx[m].min(),yy[m].min(),xx[m].max()+1,yy[m].max()+1]))
        assert b[1]>=48 and b[2]>=48 and b[3]<=1872 and b[4]<=1032,(i,f,b)
        bounds.append(b)
    if im is not None:
        shine=.91+.17*r[ok]+.22*np.maximum(0,np.cos(xx*.024-f*.088))**16*(salt[ok]>.67)
        deposit(im,xx,yy,a[ok],shine,tone=(161,202,234) if i==51 else (176,222,255))
    return [i,cap,bounds]
def lyrics(im,f):
    if f not in CUES:return None
    i=CUES[f];data,cap=grains(i)
    assert 40<=cap<=50
    return trace(im,f,data,cap,i,int(LINES[i]['e']*30))
if __name__=='__main__':plan()
