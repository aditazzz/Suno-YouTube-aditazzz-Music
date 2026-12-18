"""Bake co-registered story maps for the curved Earth. No runtime GIS dependency."""
import struct, zipfile, hashlib
import cv2
import numpy as np
from clockwork import TMP,ROOT
GEO=TMP/'r21/geo'
NASA=ROOT.parents[1]/'assets/earth_library/nasa'

def lines(source,box):
    # Use only the polyline records in the Natural Earth data archives.
    with zipfile.ZipFile(GEO/(source+'.zip')) as z:
        shp=z.read(next(n for n in z.namelist() if n.endswith('.shp')))
    x0,y0,x1,y1=box
    offset=100
    while offset<len(shp):
        words=struct.unpack_from('>I',shp,offset+4)[0]
        base=offset+8
        offset=base+words*2
        if struct.unpack_from('<I',shp,base)[0]!=3:continue
        l,b,r,t,n,v=struct.unpack_from('<4d2I',shp,base+4)
        if l>x1 or r<x0 or b>y1 or t<y0:continue
        groups=np.frombuffer(shp,'<i4',n,base+44)
        points=np.frombuffer(shp,'<f8',2*v,base+44+4*n).reshape(v,2)
        for poly in np.split(points,groups[1:]):yield poly

def bake(label,longitude,latitude):
    # 1 km per texel at the equator. Keep the Nile and delta resolved
    # throughout the dive. Clamp the far periphery to satellite colour.
    S=4096; span=42.
    B=longitude-span/2,latitude-span/2,longitude+span/2,latitude+span/2
    def read(name,gray=False):
        src=next((NASA/name).glob('*.jpg'))
        data=cv2.imread(str(src),0 if gray else 1)
        scale=data.shape[1]/360
        x,y=np.meshgrid(np.float32((180+B[0]+(np.arange(S)+.5)*span/S)*scale-.5),
                        np.float32((90-B[3]+(np.arange(S)+.5)*span/S)*scale-.5))
        return cv2.remap(data,x,y,cv2.INTER_CUBIC)
    relief=read('bmng_topo_bathy_2004-07')
    night=read('black_marble_2016_gray',True)
    target=GEO/label
    target.mkdir(exist_ok=True)
    cv2.imwrite(str(target/'relief.jpg'),relief,[cv2.IMWRITE_JPEG_QUALITY,98])
    rivers=np.zeros_like(night);roads=np.zeros_like(night)
    rng=np.random.default_rng(7189)
    for name,dst in [('roads',roads),('rivers',rivers)]:
        for p in lines(name,B):
            # Drop long ferry routes and ocean crossings.
            xy=(p-(B[0],B[3]))*[S/span,-S/span]
            if name=='roads' and np.linalg.norm(np.diff(xy,axis=0),axis=1).max()>70:continue
            intensity=int(rng.uniform(132,245)) if name=='roads' else 250
            pts=np.int32(xy*16)
            cv2.polylines(dst,[pts],False,intensity,1 if name=='roads' else 2,cv2.LINE_AA,4)
    # City lights pick out the actual floodplain and the settlements
    # between mapped roads. Sample as points rather than a luminous fill.
    y,x=np.indices((S,S),dtype='f')
    x=(x+.5-S/2)*span/S
    y=(S/2-y-.5)*span/S
    def bell(q,s):return np.exp(-np.square(q/s))
    dx=x-np.interp(y,[-5,-2,-1,0,1,2,3,4],[2,1.89,1.56,0,-.12,.2,.43,.42])
    reach=.063+.937*np.maximum(bell(dx,.64+5.7*np.clip((y-.84)/1.6,0,1)),bell(dx,5.1)*bell(y+.19,.72))
    reach*=.11+.89*bell(np.maximum(y-4,0),1.13)
    vein=bell(dx,.49)*bell(np.maximum(0,y-2.6),1)+.47*bell(dx,1.78)*bell(y-3.1,1.24)
    ocean=np.minimum(1.,np.maximum(0.,(relief[:,:,2].astype('f')-relief[:,:,0]+27)/27))
    delta=np.clip((night.astype('f')-11)/225,0,1)
    light=np.sqrt(delta)*(.06+.94*rng.random(night.shape,dtype='f')**4)
    road=roads.astype('f')/255.*(.18+.82*rng.random(night.shape,dtype='f')**2)*ocean
    river=rivers.astype('f')/255.*(.65+.35*rng.random(night.shape,dtype='f'))
    # A least-cost tree over the floodplain. Anchor it to the real Nile
    # segments and route the glints along roads and shaded drainage ridges.
    # The fine links in the desert are interpolated, not surveyed streams.
    from skimage.graph import MCP_Geometric
    block=np.s_[S//2-510:S//2+360,S//2-800:S//2+800]
    gray=cv2.cvtColor(relief[block],cv2.COLOR_BGR2GRAY).astype('f')
    cut=np.maximum(0.,cv2.GaussianBlur(gray,(0,0),4.5)-gray)
    route=cv2.GaussianBlur(roads[block].astype('f')/255.,(0,0),.98)
    wall=ocean[block]
    weight=(1.+rng.random(gray.shape,dtype='f')*.27)/(1.+np.minimum(4.,cut*.43)+route*6.+delta[block]*1.51)
    weight[wall<.2]=1.e3
    n=97.5238
    def pt(px,py):return (round(510-n*py),round(800+n*px))
    # Find the river sites at several branch heights.
    roots=[]
    for dy in (-.63,-.32,.02,1.17,1.63,2.04,2.38,2.69):
        j,k=pt(0,dy)
        ix=np.where(rivers[block][j]>84)[0]
        roots.append((j,int(ix[np.argmin(abs(ix-k))])))
    tree=MCP_Geometric(weight)
    tree.find_costs(roots)
    arms=np.zeros_like(gray,dtype='uint8')
    for side in (-1,1):
        for region,count in [(0,36),(1,77)]:
            for i in range(count):
                a=rng.uniform(.18,1.)**.88
                v=rng.uniform(0,1.)
                px=side*a*(6.15 if region else 4.23)
                py=(.86+v*(3.-1.04*a)+.72*a) if region else (.13-v*(1.81-.79*a)-a*.46)
                j,k=pt(px,py)
                if wall[j,k]<.23:continue
                line=tree.traceback((j,k))
                uv=np.array(line)[:,::-1]
                val=int(rng.uniform(45,136))
                cv2.polylines(arms,[np.int32(uv)],False,val,1,cv2.LINE_AA)
                # Small offshoots terminate at low points in the same valley.
                for h in range(4):
                    end=uv[rng.integers(len(uv))]+rng.integers(-57,58,2)
                    if end[1]<0 or end[1]>=len(wall) or wall[tuple(end[::-1])]<.22:continue
                    link=np.array(tree.traceback(tuple(end[::-1])))[:,::-1]
                    cv2.polylines(arms,[np.int32(link)],False,int(val*.46),1,cv2.LINE_AA)
    core=(river*(.59+.24*vein)+road*.45+light*.43)*reach
    core[block]+=arms/255*(.16+1.14*rng.random(arms.shape)**2.)
    core=np.minimum(1,core)
    soft=cv2.GaussianBlur(core,(0,0),2.35)
    mist=cv2.GaussianBlur(core,(0,0),9.)
    # In Cycles red carries the bright filaments, green the valley floor
    # and blue the city dust off the active network.
    channel=lambda a:np.uint8(np.clip(a*255,0,255))
    pack=cv2.merge((channel(light*.31+road*.12),channel(soft*1.36+mist*.7),channel(core)))
    cv2.imwrite(str(target/'basin.png'),pack)
    print(label,np.max(core),flush=True)

if __name__=='__main__':
    bake('nile',30.85,27.25)

