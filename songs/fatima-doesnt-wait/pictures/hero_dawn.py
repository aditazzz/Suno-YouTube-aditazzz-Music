"""Dawn seen from within the engraved plate. Far sand, lit dust and the birds
of the well are registered at separate depths to the travelling camera."""
from hero_ink import *

RUST=0xffb25855
MAUVE=0xff814766
PEACH=0xffff9463
DAWN=0xffffed9d
GLOW=0xffffce77

def bank(x,y,w,h,shade,light,seed):
    r=rng(seed)
    with at(x,y,w/650,0,h/100):
        q='M-40 70 C14 67 6 36 97 36 C128 36 136 18 202 20 Q261 21 291 37 C317 39 359 27 396 55 C435 61 454 66 526 68 Q575 68 651 77 Q474 89 204 83 Q98 91 -40 70Z'
        show(q,shade)
        with at():
            cut(q)
            for j in range(19):
                a=20+j*3.9
                nib(-25+r.random()*60,a,631-r.uniform(0,100),a,2.3,light)
        cutline('M45 79 Q305 88 624 76',5.4,light)
        for j in range(6):
            a=79+j*4.3
            u=r.uniform(0,284);v=r.uniform(364,679)
            nib(u,a,v,a,1.6+r.random()*2,light)

def sky(d,t):
    rect(0,0,1920,1080,grad(0,-22,0,810,
        [0xff292e65,0xff5f4c83,0xffb0638b,0xffef8486,0xfffda172,0xffffce80,0xffffeda6,0xffffcf79],
        [0,.174,.346,.508,.628,.777,.928,1]))
    wash(319,467,837,730,0x45ffad88)
    wash(218,593,596,437,0xd9ffcd61)
    wash(1277,610,520,340,0x5affeab4)
    # Abbreviated sky engraving from the opening plate.
    for j in range(2):
        with at(1920*j,0,1-2*j,0,1):
            for i in range(36):
                y=i*8.7+5
                x=461*(1-i/39)**1.12+41*sin(i*1.9)+19*sin(i*5)
                nib(-93,y,x,y,6.7-i*.111,alpha(0xff30264e,.49-i*.009))
                if i<19:nib(-58,y+3,x*.65+18,y+3,1.1,0x456f6193)
    with at(d*6,0):
        r=rng(681)
        for j in range(128):
            x=r.uniform(-80,2050);y=r.uniform(0,327)
            if j%12:
                dot(x,y,r.uniform(.5,1.8),alpha(SUN,r.uniform(.22,.79)*(1-y/452)))
            else:star(x,y,r.uniform(2.4,6.5),alpha(SUN,.74-y/672),4,.23)
        for x,y,z in [(194,103,10),(465,246,6),(1055,139,9),(1303,57,6),(1788,133,5.5)]:
            star(x,y,z,alpha(MILK,.83),4,.16)
            wash(x,y,z*2.6,z*2.6,0x4cfff5b8)
        # Fine horizontal shelves of illuminated cloud with gaps around her eyes.
        bank(-203,156,542,131,0x2dca6886,0x33ffb597,317)
        bank(46,357,482,58,0x4dc96478,0x72ffbf8d,16)
        bank(-316,378,610,119,0x63cb586b,0x9fffb785,912)
        bank(237,478,525,65,0x4ff2a171,0xa9ffdb89,108)
        bank(842,308,460,74,0x43b25577,0x6dffc094,87)
        bank(1189,358,830,91,0x6abd5278,0x81ffc286,166)
        bank(1514,463,782,114,0x79e3817a,0x9affbe84,113)
        for j in range(36):
            y=r.uniform(372,688)
            x=r.uniform(-190,2070)
            nib(x,y,x+r.uniform(49,379),y,r.uniform(.9,3),alpha(SUN,r.uniform(.19,.61)))
    with at(227+2.4*d,644):
        # A pale gold sun with the same cut spokes and line screen as the well.
        wash(0,0,491,465,0x95fff196)
        wash(0,0,313,327,0xa1fff298)
        r=136
        for j in range(174):
            a=j*tau/174
            u=r*(1.07+.037*sin(j*.29))
            v=r*(1.56+.31*cos(j*.57)+.17*cos(j*.23)+(.68 if j%5==0 else 0))
            nib(u*cos(a),u*sin(a),v*cos(a),v*sin(a),1.1+2.5*(j%2),0x92fff7aa)
        dot(0,0,r+8,0x8fffef99,2.6)
        dot(0,0,r,grad(0,-r,0,r,[0xfffff9d0,0xfffff6b6,0xffffed8c]))
        dot(0,0,r,0xfffff5c4,3.2)
        for j in range(-9,18):
            y=j*7
            u=sqrt(r*r-y*y)
            nib(-u,y,u,y,1.2+(j+9)*.16,0x71ffcb67)
        wash(-79,-78,137,119,0x70fff5b8)
        for j in range(6):
            nib(-293+j*10,-43-j*6,66-j*16,-43-j*6,2+j%2,0xc4ffed96)
        cutline('M-129 46 Q-191 -114 8 -137',4.4,0x9fffffc8)
    # Birds from the plate. One wing tips before the other.
    for j,(x,y,s,a) in enumerate([(339,273,.81,-11),(212,316,.56,10),(416,340,.47,2)]):
        b=sin(t*.91+j)
        with at(x-13*d,y+5*b,s,a):
            for sign in (-1,1):
                k=(1 if sign>0 else .86)
                rise=20+8*b+4*sign
                with at(0,0,sign*k,0,k):
                    show(bez(-1,5,8,-10,33,-rise-4,59,-rise,38,-rise-10,14,-rise-7,-2,-7),0xff664061)
                    cutline(quad(0,3,22,-rise,53,-rise),1.9,0xccffc287)
    # A few almost-lost horizontal strokes high above the distant sand.
    for i in range(21):
        y=576+i*6.2
        x=1289+33*cos(i*1.21)
        nib(x,y,2166,y,2.3,0x60fff09a)

def dunes(d):
    with at(12*d,0):
        show('M-300 672 Q-82 631 47 679 C196 737 316 669 530 656 C713 634 709 696 1091 681 Q1318 679 1497 623 Q1579 602 1650 627 Q1755 658 2212 673 L2200 1150 -312 1150Z',
              grad(0,625,0,775,[0xfff29b78,0xffffcf79,0xfff59960]))
        q='M1492 624 Q1579 602 1650 627 Q1741 655 2043 671 L1747 676 Q1638 669 1605 644 Q1549 614 1492 624Z'
        show(q,0x90cf616a)
        cutline('M986 679 Q1286 687 1498 622 Q1560 608 1598 615',4,0xffffe797)
        cutline('M-212 682 Q-40 642 57 684 Q175 728 381 672',6,0xffffe58f)
        for i in range(18):
            y=682+i*3
            nib(-88,y,150+i*22,y+7,1.6,0x6ef2935d)
    with at(39*d,0):
        line1='M-246 694 C27 715 125 770 328 724 C483 685 467 630 668 689 Q849 755 1130 729 C1391 716 1657 641 1972 615 Q2130 595 2314 696 L2397 1170 -246 1170Z'
        show(line1,grad(0,672,0,831,[0xffffc06d,0xffffd380,0xffe99360]))
        side='M539 671 C619 651 717 744 995 730 L884 796 273 854 C462 792 412 688 539 671Z'
        show(side,grad(419,687,502,832,[0xffac515f,0xffdf705e,0xffffa156]))
        with at():
            cut(side)
            for i in range(47):
                pen(bez(550+i*3,662,436+3*i,700+2*i,474+i*4,805,287+i*6,857),1.5,0x99ffd977)
        cutline(line1,6.5,0xffffe68c)
        for i in range(13):
            x=-40+21*i
            nib(x,721+2*i,230+19*i,745+i,2.2,0xffe79a57)
    with at(95*d,0):
        # The foreground ridge runs against the direction of the shadows.
        crest='M-480 833 C-60 856 28 730 157 742 Q245 746 368 781 C562 839 1057 758 1332 775 C1567 785 1703 726 1976 745 L2400 765'
        show(crest+' L2400 1210 -480 1210Z',grad(0,751,0,1080,[0xffffd578,0xffffb05d,0xffe47a50,0xffab5160],[0,.36,.77,1]))
        q='M-200 848 C88 792 90 742 158 742 C261 747 333 802 537 806 C377 864 172 817 -200 929Z'
        show(q,grad(132,758,106,893,[0xffd4675a,0xffe37c55,0xfff7a155]))
        with at():
            cut(q)
            for j in range(34):
                pen(bez(112+j*4,729,212+j*17,792,-48+16*j,785,-211+j*9,917),1.7,0x94ffca6c)
        cutline(crest,9.5,0xffffda78)
        cutline('M-66 796 Q98 732 169 742 Q237 746 358 779',5.3,DAWN)
        for i in range(7):
            cutline(quad(1131+i*45,825,1590,793+i*7,2022+i*9,761),2.5,0xafea8753)
    with at(164*d,-37):
        # Raking lines take the place of grey hatching under the moving arm.
        p='M-436 976 Q-78 921 203 955 C443 980 619 1007 988 993 C1535 974 1709 859 2426 882 L2426 1346 -436 1346Z'
        show(p,grad(0,926,0,1112,[0xffcd6256,0xff94475c,0xff583a64]))
        with at():
            cut(p)
            for j in range(45):
                y=919+j*6.8
                q=bez(-344,y+24,-11,y-37,281,y+31,722+j*9,y+68)
                pen(q,2.1,0x60ffab5d if j%3 else 0x7792435c)
            for j in range(49):
                cutline(quad(1057,1057+j*7,1465,862+j*6,2087,887+j*6),2.2,0x92f99256)
        cutline('M-310 956 Q-70 913 202 951 C390 977 559 983 711 991',8,0xffffb062)
    r=rng(580)
    with at(123*d,0):
        for j in range(232):
            x=r.uniform(-402,2360);y=r.uniform(808,1110)
            u=r.uniform(4,44)
            nib(x,y,x+u,y+.037*u,r.uniform(1,3.2),0x91fcad61 if y>967 else 0x91ce6353)

@lru_cache(1)
def grains():
    # Choose grains once at the reference exposure. Grains leaving the light
    # must not change the random sequence and teleport their neighbours.
    r=rng(5589)
    grains=[]
    for i in range(115):
        x0=r.uniform(-320,1124) if i%3 else r.uniform(1079,2264)
        vx=r.uniform(25,119)
        y0=r.uniform(441,1032)
        vy=r.uniform(8,32)
        if (465<x0<1197 and y0<621) or (1440<x0 and y0<728):continue
        grains.append((i,x0,y0,vx,vy,r.uniform(1.2,3.7)))
    return tuple(grains)

def light_motes(d,t):
    # Sand caught against the light. Fade it out before it reaches her face.
    for i,x0,y0,vx,vy,k in grains():
        x=x0+vx*d
        y=y0-vy*d+sin(i+t*.52)*4
        shade=ease(max(465-x,x-1197,y-621),-40,0)*ease(max(1440-x,y-728),-40,0)
        if not shade:continue
        c=alpha(0xffffef9a,shade*(.55+.3*sin(i+t*.67)))
        if i%8==0:
            star(x,y,1.9*k,c,4,.23,.17)
            wash(x,y,k*3,k*3,alpha(0xfffff19a,shade*80/255))
        else:
            nib(x,y,x+k*1.53,y-k*.65,k*.78,c)
