"""Picture One, dawn. A self-contained colour plate on the v2 rostrum.
From the song directory use codex/bin/py codex/src/hero.py with a film frame.
"""
from hero_ink import *
from finish import finish,savepic,cv2
from hero_portrait import portrait,glints
from hero_knit import knit
import hero_tresses as curls
import hero_stride as costume
from hero_oasis import sky,dunes,oasis,camel
from hero_dawn import light_motes

HERO=1680
BEAT=1679
BPM=131.9
PROOFS=W/'hero'
TARGET=O/'hero'

def figure(f,t,glasses,lettering=True):
    bob=9.2*cos(2*t-.41)+1.5*sin(t+.34)
    roll=2.15+1.25*sin(t-.5)+.55*sin(2*t-.3)
    with at(734+7*sin(t+.22),354+bob):
        costume.silk(t,1)
        with at(0,0,1,roll):curls.back(t)
        costume.silk(t)
        costume.sleeve(t,True)
        costume.neck()
        costume.linen(t)
        costume.sleeve(t,False)
        costume.cowl(t)
        with at(0,0,1,roll):
            curls.tendril(t)
            portrait(f,t,glasses)
            curls.temple(t)
            knit(t,f,lettering)
            # Left-edge radiance belongs to the portrait. Follow the turn precisely.
            wash(-163,-78,72,119,0x4dff9d30)
            wash(-150,51,82,101,0x36ff9f32)
            wash(-92,116,55,61,0x20ffc158)
            wash(-181,209,112,167,0x45ff9231)
            glints(f,glasses)

def shot(f=HERO,glasses=0,width=1920,samples=2,lettering=True):
    """Draw one film frame. glasses ranges from 0 (over the rim) to 1 (worn high)."""
    A.begin(width*samples)
    t=pi*(f-BEAT)*BPM/(30*60)
    d=(f-HERO)/30
    sky(d,t)
    dunes(d)
    oasis(d,t)
    camel(t,d)
    # A single focus plane at her eyes, a lighter touch on the engraved distance.
    A.s.flushAndSubmit()
    sigma=.56*(width*samples/1920)
    cv2.GaussianBlur(A.buf,(0,0),sigma,dst=A.buf)
    figure(f,t,glasses,lettering)
    wash(239,599,466,431,0x22ffe988)
    light_motes(d,t)
    # Keep the engraved edges and tooth of the print, with less bite in warm skin.
    stock=finish(dest=width)
    ink=cv2.resize(A.buf,(width,width*9//16),interpolation=cv2.INTER_AREA)
    return cv2.addWeighted(stock,.42,ink,.58,0)

def phone(im):
    return cv2.resize(im,(390,219),interpolation=cv2.INTER_AREA)

if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frame',type=int,nargs='*')
    parser.add_argument('--glasses',type=float,default=0.)
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--samples',type=int,default=2)
    args=parser.parse_args()
    PROOFS.mkdir(exist_ok=True)
    for frame in args.frame or [HERO]:
        now=time.monotonic()
        im=shot(frame,args.glasses,args.width,args.samples)
        savepic(PROOFS/f'{frame}.png',im)
        savepic(PROOFS/f'{frame}-phone.png',phone(im))
        print(frame,round(time.monotonic()-now,2),flush=True)
