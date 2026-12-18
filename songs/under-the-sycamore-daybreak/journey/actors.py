"""Performances on look1's dressed Rain surfaces. All sizes in metres."""
from stage import *
def new_adult():
    # The studio's rig loader looks up original unqualified datablock names.
    # Archive the already evaluated child in memory before appending the
    # second rig. No source library or image is changed on disk.
    if D.objects.get('Dreamer'):
        for image in list(D.images):
            if image.name.startswith('HER_hat_knit'):image.name='B · '+image.name
        for lib in (D.objects,D.collections,D.materials,D.node_groups,D.armatures,D.meshes):
            for item in list(lib):
                if item.name.startswith(('Dreamer','Thread','Blown sand bed')):continue
                if item.library is None:item.name=('B · '+item.name)[:61]
    return Dress(Rain(False))
def basis(q):
    return np.array(q.to_matrix())
def interp(A,B,t):
    return basis(Matrix(A.tolist()).to_quaternion().slerp(Matrix(B.tolist()).to_quaternion(),float(t)))
class Woman:
    def __init__(self):
        self.d=new_adult();self.r=self.d.rain
        self.cache=load_walk()
        self.J=self.cache['j'][9].astype(float)
        self.base=self.cache['cloth'][9].astype(float)-self.J[0]
        self.palm=None
    def shoes(self,ankles):
        for j,(hip,knee,center,R) in enumerate(ankles):
            self.d.shoes[j].place(center-R@ANKLE,R)
            self.d.jeans(hip,knee,center,2*j-1,R)
    def upper(self,f,hip,R,head,wind,wrists,ride=False):
        d=self.d;r=self.r
        # Bind the yoke to the shoulder line and retain the simulated folds
        # of the original wool. The back panel follows the pelvis later.
        P=self.base.copy()
        h=np.linspace(1,0,len(P))[:,None]
        rel=P@R.T
        lower=ease(.44,.99,h)
        if ride:
            stream=P.copy()
            stream[:,:,1]-=lower*(.43+.07*np.sin(.24*f+h*11+P[:,:,0]*6))
            stream[:,:,2]+=lower*(.26+.07*np.cos(.18*f+9*P[:,:,0]))
            stream[:,:,0]+=lower*.071*np.sin(h*9-f*.15)
            rel=mix(rel,stream,lower[:,:,None])
        else:
            # The skirt pools under the belt. Ease front panels over knees,
            # keeping the back edge on the ground.
            a=np.arange(80)*TAU/80
            flare=ease(.59,1,h)
            edge=np.stack(np.broadcast_arrays(.335*np.sin(a)+.018*np.cos(5*a+h*4),
                            .346*np.cos(a)-.001+.019*np.sin(a*7),
                            -hip[2]+.012+.013*np.cos(a*4)**2+.092*ease(.09,.8,np.cos(a))+.128*ease(-.11,-.78,np.cos(a))*ease(.235,.37,hip[2])),2)
            folded=P.copy();folded[:,:,1]-=.046*lower
            folded=mix(folded,edge,flare[:,:,None])
            rel=mix(rel,folded,lower[:,:,None])
            rel[:,:,2]=.004-hip[2]+np.logaddexp(0,(hip[2]+rel[:,:,2]-.004)/.007)*.007
        if getattr(self,'gather',False):
            # The front panel folds up onto the high knee, while the
            # opposite side falls behind the kneecap, above the turned sole.
            a=TAU*np.arange(80)/80
            side=np.sin(a)[None,:];front=np.cos(a)[None,:]
            t=ease(.477,.997,h)
            flap=ease(.09,-.62,side)*ease(-.392,.68,front)
            v=np.maximum(0.,-front)
            edge=np.stack(np.broadcast_arrays(.283*side-.031*flap+.013*np.cos(8*a+4*h),
              .317*front+.158*flap-.111*v+.011*np.cos(6*a+3*h),
              -.358+.422*flap+.204*v+.031*np.sin(7*a+3*h)),2)
            skirt=mix(P,edge,t[:,:,None])
            skirt[:,:,0]+=.047*side*np.sin(np.pi*t)
            skirt[:,:,1]+=.093*flap*np.sin(np.pi*t)
            skirt[:,:,1]-=.171*v*ease(.438,.73,h)*ease(1.06,.771,h)
            skirt[:,:,0]+=.061*side*ease(.436,.758,h)*v
            skirt[:,:,2]-=.129*v*t
            rel=mix(P@R.T,skirt,ease(.228,.543,h)[:,:,None])
        if 4649<=f<4696:
            fly=P.copy()
            fly[:,:,1]-=lower*(.43+.07*np.sin(.24*f+h*11+P[:,:,0]*6))
            fly[:,:,2]+=lower*(.26+.07*np.cos(.18*f+9*P[:,:,0]))
            fly[:,:,0]+=lower*.071*np.sin(h*9-f*.15)
            rel=mix(rel,mix(P@R.T,fly,lower[:,:,None]),ease(4692,4649,f))
        stand=getattr(self,'stand',0.)
        if stand:
            air=getattr(self,'air',0.)
            Q=P@R.T;fly=ease(.32,.986,h)
            Q[:,:,1]-=fly*air*(.265+.054*np.sin(11*h+.185*f+9*P[:,:,0]))
            Q[:,:,0]+=fly*air*(.213+.063*np.cos(11*h+.129*f+7*P[:,:,0]))
            Q[:,:,2]+=fly*air*(.17+.047*np.cos(.174*f+17*h+10*P[:,:,0]))
            rel=mix(rel,Q,stand)
        d.coat(self.J,rel+hip)
        pos=hip+R@np.array([0,.021,.666])
        r.head(pos,head,wind);r.blink(361+f-6784)
        for j,(w,towards,palm,hint) in enumerate(wrists):
            sg=j*2-1
            shoulder=hip+R@np.array([sg*.164,.004,.459])
            el=ik(shoulder,w,np.asarray(hint),.294,.278)
            d.limb('Sleeve',shoulder,el,w,True,sg)
            r.hand(j,w,towards,palm,.847)
        return at_world(r.hands[1],[-.093,-.012,-.015])
    def home(self,f):
        bow=ease(5380,5454,f)*ease(5595,5496,f)
        kneel=ease(5375,5439,f)
        reunion=ease(6380,6485,f)
        lean=reunion*ease(6763,6662,f)
        settle=ease(6658,6777,f)
        breath=.006*np.sin(f*.056)
        # Knees and tucked toe caps remain planted through the bow.
        hip=np.array([-.381+.112*settle,-.714-.163*settle,.472-.085*kneel+.06*bow-.14*settle+breath])
        arrive=ease(4696,4649,f)
        ant=ease(4881,4992,f)*ease(5239,5215,f)
        laugh=ease(5224,5243,f)*ease(5300,5271,f)
        beat=np.sin(.402*f)+.46*np.sin(.671*f)
        eyeup=ease(4657,4706,f)*ease(4906,4842,f)
        hip[2]+=.026*laugh*beat+.009*ant
        if arrive:
            hip=mix(hip,[-.381-.045*np.sin(f*.083),-.773,.765+.027*np.sin(.17*f)],arrive)
        ankles=[]
        for j in (0,1):
            sg=j*2-1
            H=hip+[sg*.096,0,0]
            R=rz(sg*-.146)@rx(-1.35+1.47*settle)
            z=-np.min((self.d.shoes[j].footbed-ANKLE)@R[2])-.0013
            L=np.array([-.381+sg*.146,-1.026,z])+settle*np.array([.188+.026*sg,.77,0.])
            K=ik(H,L,np.array([sg*.041,1,-.57]))
            K[2]=mix(.067,max(.269,K[2]),settle)
            if arrive:
                # Land on the staggered soles, roll up onto the toes,
                # tuck the far boot and then set the near knee in the sand.
                a=ease(4651+7*j,4686+8*j,f)
                R=rz(sg*(-.19+.044*a))@rx(-1.35*a)
                A=R@ANKLE+[-.381+sg*.067,-.714-.229*sg,.001]
                L=mix(A,L,a)
                L[2]=-.0013-np.min((self.d.shoes[j].footbed-ANKLE)@R[2])
                K=ik(H,L,np.array([sg*.18,1,.08-.67*a]))
                K[2]=mix(max(.067,K[2]),.067,ease(.624,1.,a))
            ankles.append((H,K,L,R))
        self.shoes(ankles)
        tilt=.159+1.244*bow+.927*lean-.19*settle+breath
        tilt+=.169*ant-.094*eyeup-laugh*(.311+.081*beat)
        tilt=mix(tilt,.39,arrive)
        R=rz((-.251-.45*lean+.399*settle-.183*eyeup-.221*laugh)*(1.-arrive))@rx(-tilt)
        head=R@rx(-.147+.165*bow+.122*settle)@rz(-.282*lean-.214*settle)
        head=head@rx(.242*eyeup-.195*ant+(.477+.108*beat)*laugh+.457*arrive)@rz(-.212*eyeup-.104*ant-.217*laugh)
        wind=self.cache['wind'][f%146]*.38
        if arrive:wind=mix(wind,self.cache['wind'][f%210]*.85+[.054*np.cos(f*.154),-.294,.162],arrive)
        left=hip+R@[-.223,.02,.453]+[-.066,.122,-.487]
        left[2]=max(.057,left[2]);left=mix(left,hip+[-.199,.283,.09],settle)
        contact=np.array([-.052,-.085,.049])
        reach=key(f,[(5380,-.11,-.49,.72),(5410,-.07,-.31,.419),
                 (5440,-.022,-.158,.123),(5454,*contact),(5492,*contact),
                 (5505,-.076,-.382,.154),(5530,-.166,-.45,.282),(5585,-.156,-.425,.386),
                 (5905,-.154,-.431,.397),(6390,-.154,-.457,.32),(6495,-.052,-.733,.056),
                 (6600,-.047,-.734,.052),(6645,-.026,-.729,.071),
                 (6700,.044,-.62,.298),(6780,.149,-.904,.358),(6996,.149,-.918,.355)])
        down=max(bow,lean)
        direction=mix(np.array([.34,.73,-.46]),mix(np.array([.53,.86,-.178]),np.array([.964,.118,-.171]),reunion),down)
        near=ease(6548,6571,f)*ease(6625,6614,f)
        if near:
            # The loose sand rises under the outstretched fingers. Move
            # the cuff and hand as a unit before setting down the pads.
            reach[2]+=.038*near
            direction[2]+=.163*near
        if 6390<=f:
            # Same Rain UVs with the approved clear nail finish.
            self.r.hands[1].data.materials[0]=D.materials['B · MAT-rain.body'] if near else self.r.skin
        dorsal=mix(np.array([1.,0,.09]),np.array([.013,0,1]),down)
        reach+=ant*np.array([.007,.137,-.264])+laugh*np.array([.056,-.045,.071+.041*beat])
        left+=laugh*np.array([.091,.083,.12+.045*beat])
        # Gather her hands in by the coat before she laughs. The thread
        # follows the dressed right hand, including during the pullback.
        gather=ease(5036,5072,f)*ease(5235,5216,f)
        left+=np.array([.023,-.176,.038])*gather
        reach+=np.array([-.021,-.177,.013])*gather
        if arrive:
            wr=[]
            for sg in [-1,1]:
                sh=hip+R@[sg*.164,.004,.459]
                wr.append(sh+unit([sg*.43,-.18+.11*np.sin(.114*f+sg),-.36])*(.484+.052*np.sin(f*.063+sg)))
            left=mix(left,wr[0],arrive)
            reach=mix(reach,wr[1],arrive)
            dorsal=mix(dorsal,[.35,0,.91],arrive);direction=mix(direction,[.33,-.72,-.17],arrive)
        args=[(left,mix([-.12,.42,-.68],[-.33,-.72,-.17],arrive),mix([-1,0,.15],[-.35,0,.91],arrive),mix(np.array([-1,-.56,-.12]),np.array([-.22,-.52,-.96]),settle)),
             (reach,direction,dorsal,mix(np.array([.72,-.47,-.53]),np.array([.05,-.52,.492]),settle))]
        if arrive:
            def hold(j,w):
                a=args[j]
                return (w,*a[1:3],mix(a[3],[.17*(j*2-1),-1,-.821],np.sin(np.pi*arrive)))
            args=[hold(j,a[0]+np.array([(.064*j-.032),.023,-.103])*np.sin(np.pi*arrive)) for j,a in enumerate(args)]
        p=self.upper(f,hip,R,head,wind,args)
        if down>.9:
            hand=self.r.hands[1]
            if self.palm is None:self.palm=vertices(hand.data)
            a=self.palm.copy()
            M=np.array(hand.matrix_basis);q=a@M[:3,:3].T+M[:3,3]
            zmin=q[:,2].min()
            # Only bend at contact. Soft palm pads yield into the sand.
            press=max(ease(5441,5454,f)*ease(5505,5492,f),ease(6460,6495,f)*ease(6652,6640,f))
            q[:,2]-=press*(1.-near)*(zmin-.00025)*ease(-.024,.063,-a[:,0])
            # Uncurl the heel of the hand at the contact beat.
            push=.023*ease(.002,.043,-a[:,0])*ease(.149,.079,-a[:,0])
            q[:,2]-=push*press*(1-reunion)
            q[:,2]=.00019+.001*np.logaddexp(0,q[:,2]/.001)
            if near:
                # The adult's cuff turns almost a right angle on the
                # sand. Tuck the wrist seam along the sleeve's own axis.
                sleeve=self.d.parts['Sleeve1']
                rings=vertices(sleeve.data).reshape(-1,36,3)
                tuck=rings[-6].mean(axis=0)
                fold=ease(-.009,.039,a[:,0])*near
                q=mix(q,tuck+.39*(q-reach),fold[:,None])
                if not hasattr(self,'floor'):self.floor=ground_sample()
                sand=self.floor(q[:,0]-.554,q[:,1]+.375)
                top=np.maximum(0,sand)
                q[:,2]+=near*(np.max(top-q[:,2])-.00045)*ease(.0,.066,-a[:,0])
                q[:,2]=mix(q[:,2],top+.00155*np.logaddexp(0,(q[:,2]-top)/.00155),near)
                start=at_world(hand,[-.135,-.010,-.054])
                start[2]=max(start[2],self.floor(start[0]-.554,start[1]+.375)+.0021)
                p=mix(p,start,near)
            update(hand,(q-M[:3,3])@np.linalg.inv(M[:3,:3]).T)
        elif self.palm is not None:update(self.r.hands[1],self.palm)
        return p
    def surf(self,f,slope,bank,drop):
        h=np.array([-.045*np.sin(f*.083),-.059,.764-.116*drop+.027*np.sin(.17*f)])
        legs=[]
        for j in (0,1):
            sg=j*2-1
            R=rz(-.19*sg)
            foot=np.array([sg*.067,-.229*sg,.001])
            ankle=foot+R@ANKLE
            hip=h+[.096*sg,0,0]
            knee=ik(hip,ankle,[sg*.24,1.,.08])
            legs.append((hip,knee,ankle,R))
        self.shoes(legs)
        lean=.39+.37*drop
        R=ry(-.60*bank)@rx(-lean)
        head=R@rx(.31+.18*drop)@rz(-bank*.56+.12*np.cos(f*.06))
        wind=self.cache['wind'][f%210]*.85+[.054*np.cos(f*.154),-.294,.162+.11*drop]
        arms=[]
        for j in range(2):
            sg=j*2-1
            shoulder=h+R@[sg*.164,.004,.459]
            target=shoulder+unit([sg*(.43-.17*drop),-.18+.11*np.sin(.114*f+sg),-.36+sg*bank*.43+.26*drop])* (.484+.052*np.sin(f*.063+sg))
            arms.append((target,[sg*.33,-.72,-.17],[sg*.35,0,.91],[sg*.45,-.71,-.49]))
        return self.upper(f,h,R,head,wind,arms,True)

