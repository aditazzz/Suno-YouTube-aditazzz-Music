"""Return along the lit river. A zoom shutter and a pulse in the existing
mineral flecks link the last geographic texture with the first dune field."""
import numpy as np,cv2
def fade(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)
def current(im,f):
    weight=float(fade((f-6328)/13)*fade((6370-f)/13))
    if weight<=0:return
    H,W=im.shape[:2];r=W/480.
    # Integrate the zoom around the camera's descending point of aim.
    x=.401*W;y=.31*H
    shutter=np.zeros_like(im,dtype='f')
    for i in range(-4,5):
        a=i*.0084
        q=cv2.warpAffine(im,np.float32([[1.-a,0.,a*x],[0.,1.-a,a*y]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        shutter+=q*((5-abs(i))/25.)
    plate=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA).astype('f')
    core=plate[:,:,1]
    yy,xx=np.ogrid[:270,:480]
    surface=cv2.GaussianBlur(core,(19,19),4.)
    # The lower edge already rolls into shadow. Suppress a second horizon.
    bed=fade((162.-73.*fade((f-6350)/12)-surface)/87.)*fade((236-yy)/63.)
    bed*=fade((147-np.abs(xx-(197+.98*np.maximum(0,yy-78))))/51.)
    # Travel with the original distribution of grains in the darker channel.
    delta=(f-6347)*14.6-(yy-111)*.76-(xx-239)*.4
    wave=.39+.61*np.exp(-(delta/95.)**2)
    flecks=np.maximum(0,core-cv2.GaussianBlur(core,(9,9),1.68)-3.)
    bright=(bed*wave*(68.+2.15*flecks)).astype('f')
    spill=cv2.GaussianBlur(bright,(59,59),12.)
    pool=bright[:,:,None]*np.float32([.31,.83,1.52])+spill[:,:,None]*np.float32([.245,.46,.64])
    if r!=1.:pool=cv2.resize(pool,(W,H),interpolation=cv2.INTER_CUBIC)
    grain=im.astype('f')
    # Soft roll-off at the top keeps the banks and neighbouring paths legible.
    result=grain+weight*(.69*(shutter-grain)+pool*np.minimum(1.,(255.-shutter)/94.))
    im[:]=np.clip(result+.5,0,255)
