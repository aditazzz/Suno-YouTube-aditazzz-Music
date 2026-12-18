from actors import *
from crown import Tree
from planet import Planet,R
from landing import Landing
import orbital

def church():
    # The long view reveals a roofless pair of ruined arcades. The sun
    # clears the eastern opening. No finials, glyphs or symbols.
    rng=np.random.default_rng(418)
    rocks=[stone('Shell limestone',np.array([.25,.174,.136])*s,4.6,.0041) for s in (.67,.85,1.03,1.16)]
    def masonry(v):block('Travertine',v,rng.choice(rocks),.019)
    for start,vec,num in [([-6,5.97,0],[1,0,0],5),([-6,-3.63,0],[0,1,0],4),([6,-3.63,0],[0,1,0],4)]:
        w=np.array(vec);n=rz(np.pi/2)@w;Z=np.array([0,0,1])
        for i in range(num+1):
            base=np.array(start)+w*i*2.4
            if i==num and num==4:continue
            whole=num==5 or i>=2
            for j in range(8 if whole else (2 if i==0 else 4)):
                width=.278+.069*(j in [0,7])
                masonry([base+w*x*width+n*y*.298+Z*z for z in [.264*j-.03,.264*j+.227] for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))])
            if not whole or i==num:continue
            for j in range(19):
                a,b=np.pi*np.array([j+.019,j+.981])/19
                masonry([base+w*(1.2+r*np.cos(t))+Z*(2.08+r*np.sin(t))+n*y for y in (-.29,.29) for r,t in ((.934,a),(1.39,a),(1.39,b),(.934,b))])
    for i in range(58):
        side=rng.choice([-1,1])
        x,y=side*rng.uniform(2.31,5.9),rng.uniform(-1.78,5.9)
        h=rng.uniform(.054,.32);A=rz(rng.uniform(-1,1))@rx(.23)
        masonry([np.array([x,y,0])+A@[u*.27,v*.19,z] for z in (-.18,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])

def rail(f):
    # The two guard keys around the orbital interval set only the
    # tangents of the local lens carriage. Orbit has its own spherical rail.
    if f<5580:
        v=key(f,[(5380,1.82,-3.43,1.42,-.24,-.68,.411,36),
                 (5416,1.29,-2.45,.971,-.141,-.56,.201,33),
                 (5454,.79,-.605,.546,.039,-.063,-.061,43),
                 (5470,.858,-.729,.54,.051,-.065,-.061,40),
                 (5504,.88,-2.54,.792,0.,0.,.074,34),
                 (5530,1.26,-3.941,.922,-.063,0,.382,33),
                 (5580,1.401,-6.74,1.013,0,0,.894,32)])
        return v[:3],v[3:6],v[-1],0.
    if 5906<=f<6390:
        return orbital.path(f)
    if f<=6474:
        k=[(5580,6.958,.147,.205,.894,32),(5640,11.5,.134,.093,1.768,32),
           (5712,16.4,.148,-.092,2.702,36),(5756,19.,.216,-.206,2.679,36),
           (5800,31,.409,-.296,2.01,34),(5831,101,.619,-.37,.69,32),
           (5906,5800,1.09,-.31,0.,30),(5980,370000,1.20,-.197,-900.,32),
           (6314,1.84e6,1.18,.391,-2.e4,33),(6390,5350,1.022,.183,0.,30),
           (6421,189,.731,.067,.38,32),(6448,10.,.314,.02,1.42,33),
           (6474,3.608,.232,.047,.25,37)]
        dist,theta,az,z,mm=key(f,[(p[0],np.log(p[1]),*p[2:]) for p in k]);dist=np.exp(dist)
        u=ease(6441,6474,f)
        point=np.array([.185*u,-.446*u,z])
        pos=np.array([np.cos(theta)*np.sin(az),-np.cos(theta)*np.cos(az),np.sin(theta)])*dist+[0,-.446*u,0]
        bank=.063*np.sin((f-5895)*.015)*ease(5800,5950,f)*ease(6464,6366,f)
        return pos,point,mm,bank
    v=key(f,[(6474,.165,-3.957,.829,.185,-.446,.25,37),
         (6495,.566,-3.397,.721,.288,-.484,.209,43),
         (6537,.521,-3.102,.583,.322,-.494,.193,43),
         # The camera lowers its gaze before moving in. Both faces leave
         # the field at the edge of the mat. Land on the loop, not the eyes.
         (6557,-.015,-2.983,.292,.136,-.679,-.063,42),(6569,-.092,-2.322,.69,-.037,-.754,-.089,41),(6582,.046,-1.476,.505,.004,-.732,-.038,46),
         (6598,.132,-1.188,.294,.062,-.735,.008,50),
         (6617,.243,-1.084,.227,.231,-.748,.034,51),
         (6628,.429,-1.024,.207,.419,-.73,.059,53),
         (6636,.536,-.996,.202,.515,-.712,.105,56),
         (6650,.541,-.99,.199,.516,-.713,.105,57),
         (6667,.549,-.999,.207,.514,-.714,.105,56),
         (6674,.599,-1.412,.286,.493,-.741,.06,53),
         (6686,.794,-2.753,.65,.413,-.754,-.025,43),(6695,.91,-3.263,.613,.178,-.602,.12,41),
         (6742,.617,-3.91,.781,.029,-.49,.385,40),
         (6790,.133,-6.61,1.265,-.036,-.34,1.285,37),
         (6832,-.093,-6.21,1.188,-.052,-.324,1.239,38),
         (6862,-.217,-5.81,1.024,-.076,-.331,1.055,40),
         (6895,-.067,-3.82,.732,.091,-.61,.649,43),
         (6923,.18,-3.826,.741,.182,-.739,.598,43),
         (6944,.141,-3.46,.736,.173,-.734,.552,43),
         (6975,.331,-10.87,1.106,.017,-.468,2.619,32),
         (6996,.418,-14.54,1.204,-.147,-.166,3.21,31),
         (7010,.432,-14.64,1.211,-.149,-.149,3.218,31)])
    return v[:3],v[3:6],v[-1],0.
class Home:
    def __init__(self,which):
        self.which=which;self.cam=camera()
        self.planet=Planet(which=='earth')
        if which=='earth':
            self.orbit=orbital.Orbit(self.planet)
            return
        self.child=Child(self.cam) if which=='return' else None
        if self.child:
            # The pressure hollow and the sphere meet in the same mineral
            # field. Large-scale veins dim in the small sheltered area.
            bed=self.child.bed
            p=vertices(bed.data)+self.child.base
            data=bed.data.attributes.new('metres','FLOAT_VECTOR','POINT')
            data.data.foreach_set('vector',p.astype('f').ravel())
            bed.data.materials[0]=self.planet.land.data.materials[0]
        self.woman=Woman()
        church();self.tree=Tree()
        self.string=fil('Thread',221,silk(),.00212)
        if self.child:self.arrival=Landing()
        self.spill=light('Return · softbox','AREA',(.3,-2.31,1.68),8,(1,.639,.412),2.65,(0,-.5,.48))
        self.rim=light('Gold through the leaves','AREA',(.91,.91,1.71),46,(1,.618,.268),1.16,(0,-.32,.36))
        self.glow=light('Light held in the sand','POINT',(.01,-.047,.153),.1,(1,.39,.095),.12)
        self.motes=cloud('Sap rising',780,emissive('Pollen light',(1,.472,.073),5.4))
        self.rng=np.random.default_rng(412).random((5,780))
    def __call__(self,f):
        eye,at,mm,bank=rail(f)
        at[2]-=.058*np.exp(-((f-5446)/7.3)**2)+.286*np.exp(-((f-6458)/10.)**2)
        d=float(norm(eye)[0]);scale=1. if self.which!='earth' else 200/d
        self.planet.pose(f,d,scale)
        c=self.cam
        c.data.clip_start=max(.004,d*scale*.00017)
        c.data.clip_end=max(200,d*scale*8+min(1.45e7*scale,1.e6))
        lens(c,eye*scale,at*scale,mm,3.91 if f<6700 else 5.61,bank)
        c.data.dof.use_dof=d<46
        if self.which!='earth':
            self.tree.pose(f)
            start=self.woman.home(f)
            self.glow.data.energy=float(.09+.83*np.exp(-((f-5456)/12)**2)+.116*ease(6480,6600,f))
            if self.child:
                end=self.child.pose(f)
                self.arrival.pose(f,self.child.cup)
                # For the finger insert limit the top ray to the underside
                # of the chin before the image can exceed the B test size.
                if 6534<=f<=6698:
                    vec=self.child.head_center-eye
                    hd=np.linalg.norm(vec[:2]);vd=vec[2]
                    dolly=np.linalg.norm(at[:2]-eye[:2])
                    d0=np.hypot(hd,vd)
                    close=ease(2.59,2.395,47*d0/mm)
                    # Begin the tilt while her face is still at the waking
                    # distance. Ease out after the camera clears the hand.
                    close=max(close,ease(6550,6566,f)*ease(6699,6684,f))
                    top=np.arctan2(vd,hd)-np.arcsin(.109/d0)
                    pitch=np.arctan2(at[2]-eye[2],dolly)
                    pitch-=close*.012*np.logaddexp(0,(pitch+np.arctan(10.125/mm)-top)/.012)
                    at[2]=eye[2]+dolly*np.tan(pitch)
                    lens(c,eye,at,mm,3.91+7.61*ease(6613,6636,f)*ease(6685,6668,f))
                    c.data.dof.focus_distance=float(mix(norm(eye-at)[0],norm(eye-end)[0],ease(6621,6635,f)*ease(6681,6668,f)))
                
                self.glow.location=tuple(mix(start,end,ease(6591,6642,f))+[0,-.079,.128])
                self.glow.data.energy=float(.41*ease(6488,6568,f)*ease(6743,6661,f))
            else:
                end=np.array([1.78,.126,.002])
            # Drape the two ends into a shallow hollow toward the lens.
            s=np.linspace(0,1,221);q=mix(start,end,s[:,None])
            q[:,0]+=.024*np.sin(3*TAU*s)*np.sin(np.pi*s)
            q[:,1]-=(.054+.038*(self.child is None))*np.sin(np.pi*s)+.014*np.sin(TAU*2*s)
            q[:,2]=.002+np.maximum(0,start[2]-.002)*np.maximum(0,1-2.3*s)**2+np.maximum(0,end[2]-.002)*np.maximum(0,2.3*s-1.3)**2
            if self.child:
                # Sand rises slightly below her sleeve. Drape the silk on its actual surface.
                if not hasattr(self,'bedz'):self.bedz=ground_sample()
                # For an instant both hands take the slack out of the
                # cord. The lifted part has a shallow suspended sag, then
                # it settles back on the sand at the catch on "left".
                taut=ease(6601,6624,f)*ease(6636,6630,f)
                if taut:
                    lifted=mix(start[2],end[2],s)-.061*s*(1-s)
                    q[:,2]=mix(q[:,2],np.maximum(lifted,q[:,2]),taut)
                z=self.bedz(q[:,0]-self.child.base[0],q[:,1]-self.child.base[1])
                q[:,2]=np.maximum(q[:,2],z+.00186)
                for _ in range(24):q[1:-1,2]=np.maximum(z[1:-1]+.00186,.25*(q[:-2,2]+2*q[1:-1,2]+q[2:,2]))
                q[:8]=mix(start,q[:8],np.linspace(0,1,8)[:,None])
                q[-8:]=mix(q[-8:],end,np.linspace(0,1,8)[:,None])
            strand(self.string,q)
            u,a,b,r0,g=self.rng;phi=(u+.0034*f)%1
            k=ease(5454,5644,f);w=ease(5630,5756,f)*ease(6485,6410,f)
            radius=(.077+k*4.4*phi**1.79)*b
            theta=a*TAU+phi*3.8
            pts=np.stack([np.sin(theta)*radius-.434*phi*k,np.cos(theta)*radius-.23*k,phi*(.14+5.6*k)],1)
            self.motes(pts,ease(5460,5492,f)*(.0012+.014*g*g)*np.sin(np.pi*phi)*(.26+.74*w))
            return dict(dist=d,palm=start.tolist(),tie=end.tolist(),cup=self.child.cup.tolist() if self.child else None)
        return dict(dist=d,**self.orbit.pose(f,eye))
