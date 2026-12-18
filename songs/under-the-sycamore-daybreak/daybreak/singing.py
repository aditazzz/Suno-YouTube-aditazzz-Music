from land import *
from actors import Woman
from clockwork import HERE
def framing(c,P,start):
    # Once the crest is beneath the camera, let the light return
    # under the sand, leaving the dark lip of the near dune clean.
    M=np.array(c.matrix_basis.inverted())
    q=P@M[:3,:3].T+M[:3,3]
    proj=q[:,:2]/np.maximum(-q[:,2:],.0001)*[1.,-1.]*1920*c.data.lens/36.+[960,540]
    return 1.-ease(start-153.,start,proj[:,1])*ease(1136.,876.,proj[:,0])
def height(x,y):
    return dunes(x,y)+.014
def twin(c,gold):
    horizon(.804,.399,(-.213,1.,-.012),(.129,.112,.193))
    light('Crest light','SUN',(-.452,.821,.179),5.692,(1,.51,.271),.054)
    x,y=np.meshgrid(np.r_[-np.geomspace(19.4,139,101)[::-1],np.linspace(-19,19,377),np.geomspace(19.4,139,101)],np.r_[np.linspace(-13,56,638),np.geomspace(56.4,187.,119)])
    shell('Two ridges',np.stack([x,y,height(x,y)],2),sand_light())
    pearl=mat('Pearlescent quartz',(.61,.792,.93),.366,.363,.36)
    # A very pale companion catches the other half of the sky.
    splines=[]
    for j,m in [(-1,gold),(1,pearl)]:
        y=np.linspace(-8.,66.,1769)
        x=.68*np.sin(.46*y)+1.12*np.sin(.267*y-.597)+j*(.281+.098*np.cos(.671*y)+.357*np.maximum(0.,y-19)*ease(17.,26.,y))
        P=np.c_[x,y,height(x,y)+.027]
        o=cord('Lines together',[P],m,.042 if j<0 else .061)
        splines.append((o,P))
    # Keep both lines grounded. Part them across two distinct far ridges.
    for j,(o,P) in enumerate(splines):
        a=P[:,1]
        P[:,0]+=(2*j-1)*.47*np.maximum(0.,a-21.)*ease(21.,32.,a)
        P[:,2]=height(P[:,0],a)+.028
    pearl_bs=shade(pearl)
    pearl_bs.inputs['Emission Color'].default_value=(.372,.719,1.,1.)
    # Fine blown streamers picked up by the crossing light.
    grains=cloud('The path in her light',984,gold)
    u,v,s,r=np.random.default_rng(821).random((4,984))
    def pose(f):
        dark=ease(3012,3118,f)
        scene().view_settings.exposure=.28-2.87*dark
        pearl_bs.inputs['Emission Strength'].default_value=(.88+dark*5.7)*ease(3007,3030,f)
        shade(gold).inputs['Emission Strength'].default_value=4.37+21.*dark
        y,offset,z,tilt,mm=key(f,[(2956,-7.,-2.35,4.915,-.071,34),
             (2994,.69,-1.416,3.411,.084,31),(3030,6.22,.317,3.67,-.039,29),
             (3068,10.18,.882,4.52,-.124,32),(3104,13.93,1.441,6.91,.016,31),(3122,15.67,.829,7.27,0,29)])
        def path(t):return .68*np.sin(.46*t)+1.12*np.sin(.267*t-.597)
        x=path(y)
        eye=[x+offset,y,z]
        aim=[path(y+7.4)-2.01+2.32*dark,y+9.7+8.4*dark,1.544]
        lens(c,eye,aim,mm,8.9,tilt)
        for j,(o,P) in enumerate(splines):
            # The bends light in progression. Keep the near side visible
            # only where the film camera has passed the lettering.
            step=(f-2956)*.273+.018+14*ease(3049,3112,f)
            strength=ease(P[:,1]-1.641,P[:,1]+1.02,step+5.6-j*1.37)
            strand(o,P,strength*framing(c,P,837.)*(1.+.153*np.sin(P[:,1]*3.62-.143*f)))
        tau=(u+.0051*f)%1
        P=splines[0][1][np.int32(tau*1767)]
        grains(P+np.c_[.311*v-.11,.472*s,.025+.219*r**2],(.006+.013*u)*ease(P[:,1],P[:,1]+2,(f-2956)*.273+5.6)*np.sin(np.pi*tau))
    return pose
def song(which):
    c=camera();c.data.clip_end=440
    gold=emissive('Light carried in sand',(1,.436,.056),4.37)
    if which=='roads':return twin(c,gold)
    w=Woman();w.stand=1.;r=w.r
    w.d.walk(w.cache,9)
    r.root.location=(0,0,-.001)
    rim(r.root,.548)
    flatland()
    line=fil('Thread',265,silk(),.0059)
    spark=light('Her note','POINT',(.286,.252,.093),.121,(1,.46,.108),.241)
    voice=np.load(HERE/'voice.npy')
    col=emissive('Radiance',(1,.452,.075),3.453)
    lifts=[]
    for i in range(7):
        y=np.linspace(-4.,71.,1301)
        x=.862+(.269+1.294*ease(.43,14.,y))*np.sin(.202*y+.071*i)+.055*y+.55*ease(0,3,-y)
        if i:
            x+=(-1)**i*(1.74+1.86*((i+1)//2)+.89*np.sin(.471*y+1.428*i))
        P=np.c_[x,y,terrace(x,y)+.009]
        lifts.append((fil('A breath' if i else 'Singing line',len(y),col,.0041 if i else .018),P))
    rng=np.random.default_rng(1706)
    h,u,v,b,amp,tag=rng.random((6,4189))
    dust=cloud('Over the lip',len(h),gold)
    wind=cloud('Saltating grains',2236,mat('Light catching dust',(.729,.469,.276),.71))
    side,q,sp,y0=rng.random((4,2236))
    from songlight import orchestra
    illuminate=orchestra(c)
    def pose(f):
        opening=ease(3241,3397,f)
        gust=ease(3349,3494,f)
        windiness=.117+.171*opening+.661*gust
        w.air=windiness
        swell=float(voice[f])
        breath=.032*np.sin(.057*f)+.016*swell
        hip=w.J[0]+[.0,.0,-.027+.021*opening+.081*breath]
        R=rz(.197*(1.-opening))@rx(-.148+.283*opening+breath)
        head=R@rx(-.124+.306*opening+.071*np.cos(.049*f))@rz(.352*np.cos(.018*f))
        # Both ankles are fixed to the stance marks from the walk.
        legs=[]
        for j in range(2):
            s=2*j-1
            foot=rz(-.127*s)
            H=hip+[s*.096,0,0]
            Q=np.array([s*.162,-.116*s,0.])+foot@ANKLE
            legs.append((H,ik(H,Q,[.114*s,1,0]),Q,foot))
        w.shoes(legs)
        arms=[]
        for j in range(2):
            s=2*j-1
            sh=hip+R@[s*.164,.004,.459]
            rise=ease(3244+27*j,3380+21*j,f)
            a=.186+rise*(1.987+.148*s+.071*np.sin(.048*f+j))
            direction=np.array([s*np.sin(a),.184+.149*rise+.088*np.sin(.071*f+j),-np.cos(a)])
            wr=sh+unit(direction)*(.524+.037*rise)
            arms.append((wr,unit(direction+[.0,.067,-.121*rise]),[.47*s*(1.-rise),-.941,.381+.403*rise],[s*.19,-.841,-.691]))
        # Hush on the palm, then the fingers release. Neither ankle moves.
        hush=ease(3126,3168,f)*ease(3248,3207,f)
        chest=hip+R@[.016,.151,.407]
        dst=(chest+[.139,.014,-.042],[-1.,.03,.34],[.09,.97,.19],[.63,.39,-.79])
        arms[1]=tuple(mix(np.array(a),np.array(b),hush) for a,b in zip(arms[1],dst))
        head=head@rx(-.182*hush+.209*ease(3203,3232,f)*ease(3282,3249,f))
        thread=w.upper(f,hip,R,head,w.cache['wind'][f%183]+np.array([.154,-.326,.168])*windiness,arms)
        t=np.linspace(0,1,265)
        p=thread+np.c_[.912*t+gust*(.541*t+1.036*t*t)+.089*np.sin(t*19-.166*f)*t,-3.83*t+.208*t*np.cos(.187*f+17*t),t*0]
        alt=terrace(p[:,0],p[:,1])+.005
        p[:,2]=mix(alt,thread[2]*np.ones_like(t),np.maximum(0,1.-t*2.57)**1.748)
        p[:,1]+=ease(3110,3184,f)*ease(3341,3289,f)*ease(.017,.944,t)*2.074
        p[:,2]=np.maximum(p[:,2],terrace(p[:,0],p[:,1])+.004)
        p[:,2]+=ease(0,.311,t)*gust*(.337+.311*np.sin(14*t-.126*f)+1.623*t)
        strand(line,p)
        spark.data.energy=.119+swell**2*.824
        k=key(f,[(3104,7.21,2.311,1.337,-.31,-1.18,.513,43),
           (3177,6.58,.181,1.437,-.123,-1.267,.577,41),
           (3251,5.23,-3.487,1.48,-.652,-1.12,.606,41),
           (3324,3.331,-5.29,1.12,-.811,-.707,.649,42),
           (3397,.973,-6.791,1.18,-.972,-.047,.716,41),
           (3471,-.757,-6.118,1.353,-1.039,.163,.77,39),
           (3528,-1.631,-4.218,1.741,-.932,.871,1.006,32),
           (3568,-1.563,-.692,1.789,-.087,3.691,.971,28),
           (3618,.238,6.24,2.911,1.313,13.432,.492,28)])
        close=ease(3122,3167,f)*ease(3249,3203,f)
        k=mix(k,np.array([4.113,.44,1.333,-.11,-.54,1.171,53.]),close)
        lens(c,k[:3],k[3:6],k[-1],6.9,.073*np.sin((f-3533)*.049)*ease(3507,3564,f))
        for i,(o,P) in enumerate(lifts):
            y=P[:,1];front=(f-3377-i*3.41)*.414
            u0=ease(y-6.21,y+1.2,front)
            near=ease(7.,1.,y)
            d=P.copy()
            d[:,2]+=u0*(.316+.571*np.sin(y*.271-.049*f+i*2.41)**2+.058*np.sin(y*.61-.13*f))+(.167*swell*near if not i else 0.)
            amp0=.757+near*swell*.607 if not i else u0*ease(-.247,.241,np.cos(y*.277+1.74*i))
            strand(o,d,amp0*ease(.257,1.761,y)*ease(71,64,y)*framing(c,d,814.))
        # Advect grains from measured crests. Trajectories have an upward
        # impulse and gravity term, delayed by distance and by dune.
        age=(u+f*.0061*(.614+.832*v))%1
        Y=b*78-7+9*age;X=(tag-.5)*29+age*(.627+v*1.436)
        H=terrace(X,Y)
        front=ease(Y-12.,Y+7.,(f-3378)*.429)
        size=front*np.sin(age*np.pi)*(.004+.026*amp**3)*ease(.6,3.7,np.hypot(X,Y))
        dust(np.c_[X,Y,H+.062+age*(1.-age)*(1.78+4.37*h)],size)
        a=(q+f*(.004+.008*sp))%1
        x=(side-.5)*28+a*1.63;y=y0*28-6+a*2.86
        z=terrace(x,y)+a*(1.-a)*(.43+1.31*sp)
        wind(np.c_[x,y,z],(.005+.008*sp)*np.sin(a*np.pi)*(.171+.779*gust))
        hit=illuminate(f,chest,swell)
        return dict(swell=swell,open=float(opening),gust=float(gust),**hit)
    return pose
