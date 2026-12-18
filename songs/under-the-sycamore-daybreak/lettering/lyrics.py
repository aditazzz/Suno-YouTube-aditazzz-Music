"""Independent sand pass. Composite premultiplied BGRA in the bottom 480 pixels."""
from clockwork import *
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2
sys.path.insert(0,str(ROOT.parents[1]))
from textfit import Recorder
LINES=json.loads((HERE/'timed.json').read_text())
ACTIVE={'S1':range(3,11),'S2':range(15,25),'S3':range(25,39)}
FACE=str(HERE/'EBGaramond-SemiBold.ttf')
BASE=600
# Breath groups in the two dark root masses, in reading order.
# Layout stays locked through each phrase even when the chase camera rolls.
RIDE={
    25:(67,91,888,(5,)),26:(66,87,888,(5,)),27:(66,89,888,(4,)),
    28:(68,86,888,(3,)),29:(67,88,888,(6,)),30:(68,88,888,(5,)),
    31:(68,92,888,(3,)),32:(68,87,888,(3,)),33:(70,86,888,(5,)),
    34:(70,87,888,(5,)),35:(67,83,888,(3,)),36:(67,82,888,(4,)),
    37:(68,87,888,(4,)),38:(65,77,804,(4,)),
    3:(71,92,888,(4,)),4:(71,92,888,(6,)),
    9:(70,101,888,(4,)),10:(71,87,1008,()),
    11:(65,86,888,(5,)),
    12:(65,1103,888,(5,)),
    13:(71,85,751,(3,6)),
    14:(64,1313,888,(3,)),
    16:(70,87,888,(5,)),17:(70,92,888,(3,)),18:(68,386,1003,()),19:(66,1217,883,(5,)),
    20:(68,92,888,(6,)),21:(69,91,933,(4,)),22:(68,97,888,(5,)),
    23:(72,87,888,(3,)),24:(72,86,973,()),
    15:(68,88,888,(5,))}

def smooth(x):
    y=np.clip(x,0,1)
    return y*y*(3-2*y)
@lru_cache(None)
def layout(i):
    l=LINES[i];size=72
    maxwidth=1036 if i in (1,2) else 1640
    while True:
        font=ImageFont.truetype(FACE,size)
        widths=np.array([font.getlength(w) for w in l['words']])
        space=font.getlength(' ')
        width=widths.sum()+space*(len(widths)-1)
        if width<=maxwidth:break
        size-=1
    if i in RIDE:
        size,x_start,first,breaks=RIDE[i]
        font=ImageFont.truetype(FACE,size)
        widths=np.array([font.getlength(w) for w in l['words']])
        space=font.getlength(' ')
    cap=font.getbbox('H')[3]-font.getbbox('H')[1]
    assert 40<=cap<=50,(l,cap)
    x=86 if i in (1,2) else (388 if i==0 else 960)-width*.5
    base=973
    rec=Recorder((1920,1080),f'film_{i:02}',pad=16)
    rng=np.random.default_rng(704+i)
    field=[]
    for wi,(word,w,on) in enumerate(zip(l['words'],widths,l['wt'],strict=True)):
        if i in RIDE and (wi==0 or wi in breaks):
            base=first+86*sum(wi>=j for j in breaks)
            x=x_start
        x0=round(x);im=Image.new('L',(int(w+40),123))
        g=ImageDraw.Draw(im);g.text((17,82),word,font=font,fill=255,anchor='ls',stroke_width=1)
        y,u=np.nonzero(im);alpha=np.asarray(im)[y,u].astype('f')/255
        u=u+x0-17;y=y+base-82
        box=[int(u.min()),int(y.min()),int(u.max()+1),int(y.max()+1)]
        rec.add(word,box,(52,640,1868,1048) if i in RIDE else (52,885,1868,1048),l['sec'])
        n=len(u)
        # Grain groups share a small gust, separate on the way out.
        rnd=rng.random((6,n),dtype=np.float32)
        field.append(np.vstack([u,y,alpha,np.full(n,on*30),rnd]).astype('f'))
        x+=w+space
    rec.assert_ok()
    return np.hstack(field),rec,cap
def cues(f):
    for i in ACTIVE[shot(f)]:
        l=LINES[i];end=l['e']*30
        if round(l['s']*30)-(7 if i in (0,11,39,41,43,48) else 0)<=f<round(end):yield i
def layer(f,measure=False):
    line=list(cues(f))
    if not line:return None,[]
    assert len(line)==1
    i=line[0];l=LINES[i];end=l['e']*30
    data,rec,cap=layout(i)
    valid0=data[3]<f+7
    if not np.any(valid0):return None,[]
    x,y,alpha,on,seed,phase,lift,wind,sheen,salt=data[:,valid0]
    # Incoming grains land at the vocal. At contiguous boundaries, a compact
    # two-frame catch makes the first consonant read through the change.
    coming=smooth((on-f+1.8*phase-1)/6.)
    if i not in (0,11,39,41,43,48):
        first=on==data[3,0]
        coming[first]=smooth((on[first]-f+1.9*phase[first])/3.7)
    duration=min(10,max(4,(end-data[3,-1])*.51))
    departing=smooth((f-end+duration*(.55+.45*seed)+.78)/(duration*.8))
    if i in RIDE:
        gust=-1 if i==11 else 1
        x0=x+gust*(23+41*wind)*departing-(26+29*seed)*coming
    else:x0=x+(62+68*wind)*departing-(29+40*seed)*coming
    y0=y-(9+48*lift)*departing-(6+32*lift)*coming+np.sin(.06*x+phase*5+f*.19)*(coming+departing)*9
    alpha=alpha*(1-coming)**1.45*(1-departing)**1.12*(.87+.13*salt)
    ok=alpha>.018
    if not ok.any():return None,[]
    xx=np.rint(x0[ok]).astype(np.int32);yy=np.rint(y0[ok]).astype(np.int32)
    assert min(xx.min(),1919-xx.max(),yy.min()-BASE,1079-yy.max())>=5,(i,f)
    swept=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
    report=[dict(index=i,cap=cap,swept=swept)]
    if measure:return None,report
    alpha=alpha[ok];idx=(yy-BASE)*1920+xx
    # Rasterize by optical coverage. Each grain retains its own facet.
    a=np.zeros((1080-BASE,1920),'f');value=np.zeros_like(a)
    np.add.at(a.ravel(),idx,alpha)
    glint=.89+.19*sheen[ok]+.20*np.maximum(0,np.cos(.024*xx-f*.088))**16*(salt[ok]>.7)
    np.add.at(value.ravel(),idx,alpha*glint)
    value/=np.maximum(1,a);np.minimum(a,1,out=a)
    # Soft contact shadow, applied only where the text lands.
    shadow=cv2.GaussianBlur(a,(0,0),4.35)
    out=np.zeros((*a.shape,4),'f')
    out[:,:,3]=a+(1-a)*np.minimum(.69,1.43*np.roll(shadow,3,0))
    for j,k in enumerate((176,222,255)):
        out[:,:,j]=np.minimum(255*a,k*value)
    return out,report
def apply(image,rgba):
    if rgba is None:return image
    h,w=image.shape[:2];q=image.copy()
    if w!=1920:rgba=cv2.resize(rgba,(w,h-BASE*w//1920),interpolation=cv2.INTER_AREA)
    area=q[-len(rgba):];area[:]=np.clip(area*(1-rgba[:,:,3:4])+rgba[:,:,:3]+.5,0,255).astype('uint8')
    return q
def check(folder,key):
    hits=[];count=0;clearance=1920;notes=[]
    for f in RANGES[key]:
        p=folder/key/f'{f:04}.json'
        if not p.is_file():raise FileNotFoundError(p)
        info=json.loads(p.read_text())
        _,report=layer(f,True)
        for item in report:
            count+=1
            a,b,c,d=item['swept']
            boxes=info['boxes']
            if key=='H2':
                from ride_path import projected
                boxes=boxes+projected(f)
            for role,x,y,u,v in boxes:
                gap=max(x-c,a-u,b-v,y-d)
                clearance=min(clearance,gap)
                if gap<6:hits.append([f,role,gap,x,y,u,v,a,b,c,d])
            notes.append([f,item])
    result=dict(frames=count,minimum_clearance_px=clearance,hits=hits,ink=notes)
    (folder/f'{key}_fit.json').write_text(json.dumps(result))
    print(key,'lyric frames',count,'minimum gap',clearance,'hits',len(hits),hits[:3])
    if hits:raise ValueError('Ink encroaches')
if __name__=='__main__':
    for key in ACTIVE:
        for i in ACTIVE[key]:
            data,r,h=layout(i);r.save(TMP/'fit')
            print(i,LINES[i]['text'],h,len(r.records))
        for f in RANGES[key]:layer(f,True)
    for k in sys.argv[1:]:check(TMP/'proofs',k)
