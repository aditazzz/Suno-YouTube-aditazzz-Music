"""One exposure in The book and the pictures. Only this process sees the new rig."""
from timecode import Frame
from v3_parade import *
from finish import finish,cv2,savepic
from scene import render as book_render
def exposure(f,samples=2,check=False):
    if f<482:
        from v3_opening import plate as first
        return first(f,samples)
    if 6120<=f<6281:
        from v3_exit import exposure as last
        return last(f,samples)
    if 1651<=f<1763:
        from v3_travel import close
        return close(f,samples)
    A.begin(1920*samples)
    A.hide=False
    shade=False
    inside=True
    if 1429<=f<1556:
        from v3_gate import enter
        return enter(f,samples)
    elif 1556<=f<1651:wake(f)
    elif 1763<=f<1873:sweep(f)
    elif 1873<=f<1985:runners(f)
    elif 1985<=f<2096:lamplit(f)
    elif 2096<=f<2207:stumble(f)
    elif 2207<=f<2339:
        from v3_hanging import held as suspended
        suspended(f)
    elif 2339<=f<2387:release(f)
    elif 2387<=f<2429:
        from v3_gate import exit_page
        return exit_page(f,samples)
    elif 2928<=f<3026:
        from v3_gate import enter
        return enter(f,samples,True)
    elif 3026<=f<3807:
        from v3_starlight import flight
        flight(f);shade=True
    elif 3807<=f<3852:
        from v3_gate import exit_page
        return exit_page(f,samples,True)
    elif 3852<=f<4270:
        from v3_sitter import portrait
        return portrait(f,samples)
    elif 4970<=f<5279:
        from v3_tempest import surge
        return surge(f,samples)
    elif 4869<=f<4970 or 5279<=f<5304:return book_render(f,1920)
    else:
        from v3_print import printed
        return printed(f,samples)
    if check:assert not A.boxes,A.boxes
    return plate(shade)
def plate(shade=False):
    stock=finish(0,0,shade,dest=1920)
    ink=A.buf if A.width==1920 else cv2.resize(A.buf,(1920,1080),interpolation=cv2.INTER_AREA)
    return cv2.addWeighted(stock,.42,ink,.58,0)
