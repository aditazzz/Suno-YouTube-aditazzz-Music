"""The turned cuff and four blocks of reserved yarn from couture.wool, in perspective."""
from hero_ink import *

SCARLET=0xffda0c26
DRY=0xff960d2d
SEAM=0xff641032
EDGE=0xffff6841
SHADE=0xffb10d2a

CAP='M-173 -83 C-178 -174 -151 -244 -57 -259 C-8 -267 40 -269 84 -252 C156 -237 196 -158 186 -37 L162 -12 C86 -115 -91 -136 -171 -88Z'
RIM='M-169 -60 C-136 -80 -95 -86 -60 -86 C-11 -87 35 -80 66 -59 C102 -36 108 19 140 27 Q177 40 184 17'
CUFF=RIM+' Q199 -28 191 -57 C166 -124 45 -142 -60 -131 C-110 -129 -157 -122 -178 -108 C-190 -98 -189 -56 -169 -60Z'

def tuft(f,t):
    # The cream ball lags the hat a little at footfall.
    with at(67+5*sin(t*2-.6),-268+3*sin(t*2-.42),1,7*sin(t-.47)):
        r=rng(4132)
        edge=sk.Path()
        for j in range(158):
            a=j*tau/158
            k=57+2.6*cos(a*9)+2.1*cos(a*5)+r.uniform(-4,4)
            (edge.lineTo if j else edge.moveTo)(k*cos(a),k*sin(a))
        edge.close()
        whole(edge,radial(-24,-17,87,[MILK,SUN,0xffefb991,0xffae6370],[0,.46,.81,1]),4.2)
        for j in range(175):
            a=j*tau/175
            d=r.uniform(27,49);e=r.uniform(49,62)
            x=d*cos(a);y=d*sin(a);u=e*cos(a+.06);v=e*sin(a+.06)
            c=0xfffff4ca if j%4 or x<0 else 0xff943d52
            nib(x,y,u,v,r.uniform(1,4),c)
        for j in range(77):
            a=r.uniform(0,tau);d=r.uniform(6,44)
            x=d*cos(a);y=d*sin(a)
            c=0x89a74346 if x+y>32 else 0x77d88153
            if j%3==0:c=0xfffff8db
            nib(x-6,y+6,x+r.uniform(-5,5),y-9,r.uniform(1,3),c)
        for j in range(17):
            a=j*tau/17
            x=60*cos(a);y=60*sin(a)
            cutline(quad(x*.79,y*.78,x-8,y-3,x*1.08,y*1.08),2.6,SUN if x+y<-12 else 0xffab604f)

def monogram():
    # Winding, including the reversed O counter, is from the black-and-cream plate.
    k=[
        (-151,'M0 0L5 0 5 13 12 13 12 17 0 17Z',3.92,-12),
        (-93,'M0 3L3 0 11 0 14 3 14 14 11 17 3 17 0 14Z M5 4L5 13 9 13 9 4Z',4.46,-4.7),
        (-17,'M0 0L5 0 8 11 11 0 16 0 11 17 5 17Z',4.66,1.4),
        (74,'M0 0L13 0 13 4 5 4 5 6.5 12 6.5 12 10.5 5 10.5 5 13 13 13 13 17 0 17Z',4.09,10)]
    for j,(x,q,w,a) in enumerate(k):
        y=[-196,-209,-214,-211][j]
        with at(x,y,w,a,4.01):
            with at(.42,.62):pen(q,1.96,0xac720c28)
            whole(q,grad(0,0,4,17,[0xfffff8db,0xfffff6d9,0xffffdca1]),.75,0xff9e1431)
            with at():
                cut(q)
                for i in range(14):
                    nib(i+.1,-1,i,18,.14,0x4bbb4f40)

def knit(t,f,lettering=True):
    with at(-3,0,1,-1.8):
        whole(CAP,grad(-169,-112,175,-135,[0xffff4933,0xffed1323,SCARLET,0xffc40322,0xff870e2c],[0,.15,.44,.72,1]),7,KEY)
        with at():
            cut(CAP)
            wash(-96,-214,131,53,0x8dff382b)
            show('M-179 -37 Q-162 -221 -52 -254 Q-168 -224 -175 -148Z',LIT)
            show('M116 -241 Q172 -161 119 -64 L214 -43 203 -175Z',0x6c700e36)
            for j in range(-14,15):
                z=j/14
                x=182*z
                q=bez(x,-68,x*1.15,-198,59*z+24*z**3,-263+17*z*z,18,-269)
                pen(q,2.6,0x85a40d29)
                with at(-3,.3):cutline(q,2.2,0x82ff6556)
                for n in range(11):
                    if n>=5 and abs(j)<10:continue
                    y=-256+n*9+35*z*z
                    a=(x+3)*sqrt(max(.04,1-((y+108)/160)**2))*.94+4
                    with at(a,y,.91,27*z,.95):
                        cutline('M-4 -3Q-2 3 1 4',3,0x93ff8167)
                        cutline('M1 4 Q4 0 4 -4',2.8,0x6ca40e2c)
            cutline('M-172 -103 C-163 -225 -101 -243 -24 -261',13,GOLD,.3,.18)
            cutline('M-168 -109 Q-146 -233 -68 -235',5,SUN)
            cutline('M-131 -232 Q-88 -261 -4 -264',5,SUN)
            wash(54,-237,74,39,0x96481132)
            if lettering:monogram()
        # Rolled elastic cuff sits over the tops of the ears.
        with at(1,4):pen(CUFF,7,0x70270f28)
        whole(CUFF,grad(-174,-111,182,-65,[0xfffa362a,SCARLET,0xffdb0a25,0xffb20325,0xff79082c]),6.2,SEAM)
        with at():
            cut(CUFF)
            for i in range(31):
                z=(i-15)/15
                x=180*z+5
                p=quad(x+6*z,-145,x+4+5*z,-81,x-7*z,20+39*z)
                pen(p,6.7,0x64960b26 if z<.3 else 0x70630729)
                with at(-3,0):pen(p,2.35,0x91ff5853)
                for j in range(16):
                    v=-134+8*j+55*z*z
                    a=x+3+(v+94)*(-.1*z)
                    nib(a-3,v-2,a+.5,v+3,1.65,0x86ff6258)
                    nib(a+1,v+3,a+4,v-1,1.4,0x65ff9663)
            pen(CUFF,9,0x9bb5082b)
            with at(0,3.5):pen(CUFF,3.4,0x9eff6050)
            wash(-161,-99,28,56,0x49ff8038)
            # A narrow engraved underside, its hatching wholly inside the cuff.
            pen(RIM,20,0xd04a1030)
            with at(0,-5):pen(RIM,1.4,0xa0f44c46)
            pm=sk.PathMeasure(path(RIM),False)
            for j in range(58):
                pos,tan=pm.getPosTan(pm.getLength()*(j+.4)/58)
                z=complex(pos.x(),pos.y());u=complex(tan.x(),tan.y())
                nib(*xy(z-u*1.1),*xy(z+u*complex(6,-12)),3.55,KEY)
                nib(*xy(z+u*2),*xy(z+u*complex(7,-9)),1.35,0xeaf04b49)
        cutline(RIM,5.7,KEY)
        cutline('M-175 -60 Q-193 -79 -178 -108 Q-141 -131 -83 -132',8.3,0xffffb447)
        cutline('M-173 -107 Q-101 -144 32 -132',3.2,SUN)
        cutline('M-176 -65 Q-107 -98 -37 -90',3.4,0xffff7c3d)
        # Individual flecks of lit wool interrupt the ink contour.
        for i in range(18):
            a=i/18
            x=-179+7*a*a;y=-113+48*a
            nib(x+5,y,x-3*sin(pi*a)-4,y-5+sin(9*i)*5,2.2,0xc9ffaf49)
        cutline('M-172 -112 Q-168 -165 -143 -205',4,0xffffd477)
        tuft(f,t)
