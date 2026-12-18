"""Camel pace. Each side advances together, with the hind pad leading by a fraction."""
from hero_ink import *
DATE=0xff57304d
def joint(hip,pad,a,b,side):
    d=pad-hip;L=abs(d)
    t=(L*L+a*a-b*b)/(2*L)
    return hip+(d/L)*complex(t,side*sqrt(max(17,a*a-t*t)))

def toe(t,front):
    v=(t/pi+(.155 if not front else 0))%2
    if v<.952:
        v/=.952
        x=-62+124*v
        y=0
        pitch=8*(1-ease(v,0,.19))-24*ease(v,.76,1)
    else:
        v=(v-.952)/1.048
        x=62-124*smooth(v)
        y=-54*sin(pi*v)**1.48
        pitch=kf(v,0,-24,.27,-52,.69,-8,.86,14,1,8)
    pivot=-30 if pitch<0 else 9
    r=complex(cos(radians(pitch)),sin(radians(pitch)))
    return complex(x,y)+pivot*(1-r),r

def legs(t,hop):
    for j in (0,1,2,3):
        front=j%2==1
        near=j>=2
        offset=complex((-86 if front else 86)+(6 if near else -6),0)
        heel,r=toe(t+pi*near,front)
        heel+=offset
        pad=heel+r*complex(-1,-21)
        start=offset+complex((-8 if front else 6),-216+hop+6*cos(t+.15*j))
        # Elbow and carpus on the forelegs, stifle and hock on the hind legs.
        high=start+complex(24 if front else -35,51)
        low=joint(high,pad,78 if front else 73,88 if front else 91,1 if front else -1)
        u=high-start;v=low-high;w=pad-low
        def flank(k):
            return (start+complex(27*k,-17), start+u*.62+complex(24*k,-4),
                 high-v*.26+complex(15*k,-1),high+complex(14*k,0),
                 high+v*.37+complex(12*k,3),low-v*.28+complex(8*k,-2),low+complex(10*k,1),
                 low+w*.29+complex(8*k,2),pad-w*.2+complex(6*k,-3),pad+complex(8*k,5))
        a,b=flank(-1),flank(1)
        p=curve(*a);p.quadTo(*xy(pad+13j),*xy(b[-1]))
        for i in (9,6,3):p.cubicTo(*xy(b[i-1]),*xy(b[i-2]),*xy(b[i-3]))
        p.close()
        whole(p,grad(*xy(start-25),*xy(pad+24),[0xffcf7656,0xffb35a4e,0xff824253] if near else
                     [0xffab5a53,0xff713950,0xff593451]),4.3,DATE)
        with at():
            cut(p)
            cutline(curve(*flank(-.77)),6,SAND if near else 0xffca7356,.61,.37,.21)
            cutline(curve(*flank(.69)),5,0xb0522946,.73,.52,.17)
            for k in range(7):
                x=high-14+complex(0,3*k-16)
                nib(*xy(x),*xy(x+19-6j),2,0x8a6c3441)
        with at(*xy(heel),1,degrees(atan2(r.imag,r.real))):
            q='M-10 -24 Q-15 -18 -26 -15 Q-37 -12 -38 -5 Q-35 0 -21 0 L1 0 Q17 0 10 -12 L7 -23'
            whole(q,0xffa75a4e if near else 0xff7a4052,3.8,DATE)
            pen('M-36 -5 Q-21 -1 10 -5',3,DATE)
            cutline('M-32 -10 Q-22 -14 -13 -15',3.1,LIT)
            nib(-26,-11,-29,-4,2.5,DATE)
