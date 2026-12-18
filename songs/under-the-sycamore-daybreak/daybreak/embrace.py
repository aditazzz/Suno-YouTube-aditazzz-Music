"""Pose the original seated pair through a kneel, a hold and a release."""
from actors import *
from home import rail
from types import MethodType
def mix(a,b,t):return (1-t)*np.asarray(a)+t*np.asarray(b)

def hold(f):return ease(6752,6789,f)*ease(6857,6826,f)
def wrist(a,u,b):
    return tuple(mix(np.asarray(i),np.asarray(j),u) for i,j in zip(a,b))
def mother(self,f):
    u=hold(f);breath=.006*np.sin(f*.056)
    settle=ease(6658,6777,f)
    h0=np.array([-.381+.112*settle,-.714-.163*settle,.387-.14*settle+breath])
    hip=mix(h0,[-.391,-.822,.326+breath],u)
    R=interp(rz(-.251+.399*settle)@rx(-.159+.19*settle-breath),
             rz(-1.417)@rx(-.578-.015*np.sin(.099*f)),u)
    head=R@rx(-.147+.122*settle-.116*u)@rz(-.214*settle+.715*u)
    ankles=[]
    for j,s in enumerate((-1,1)):
        H=hip+[s*.096,0,0]
        A=rz(s*-.146)@rx(-1.35+1.47*settle)
        rot=interp(A,rz(-.34-.17*s)@rx(-1.293),u)
        z=-np.min((self.d.shoes[j].footbed-ANKLE)@rot[2])-.0013
        foot=np.array([-.381+s*.146,-1.026,z])+settle*np.array([.188+.026*s,.77,0.])
        foot=mix(foot,[-.509+.142*s,-1.106-.062*s,z],u)
        K=ik(H,foot,np.array([s*.041,1,-.57]))
        K[2]=mix(.067,max(.269,K[2]),settle)
        K=mix(K,[-.185+.136*s,-.655-.079*s,.069],u)
        ankles.append((H,K,foot,rot))
    self.shoes(ankles)
    left=hip+R@[-.223,.02,.453]+[-.066,.122,-.487]
    left[2]=max(.057,left[2]);left=mix(left,hip+[-.199,.283,.09],settle)
    reach=key(f,[(6645,-.026,-.729,.071),(6700,.044,-.62,.298),(6780,.149,-.904,.358),(6996,.149,-.918,.355)])
    a=(left,[-.12,.42,-.68],[-1,0,.15],mix(np.array([-1,-.56,-.12]),np.array([-.22,-.52,-.96]),settle))
    b=(reach,[.34,.73,-.46],[1,0,.09],mix(np.array([.72,-.47,-.53]),np.array([.05,-.52,.492]),settle))
    cradle=wrist(a,u,([.267,-.733,.411],[.033,-.93,-.023],[.66,.41,.06],[.14,.87,-.59]))
    across=wrist(b,u,([.28,-.995,.339+.006*np.sin(.106*f)],[-.114,.911,.181],[.96,-.27,.15],[.03,-.86,-.74]))
    cradle[0][0]+=.185*np.sin(np.pi*u)
    cradle[0][1]+=.154*np.sin(np.pi*u);across[0][1]-=.181*np.sin(np.pi*u)
    across[0][0]+=.027*np.sin(np.pi*u)
    across[0][2]-=.071*np.sin(np.pi*u)
    sweep=ease(6752,6758,f)*ease(6865,6850,f)
    away=ease(6850,6865,f)
    across[0][1]-=.069*away
    across[0][0]-=.029*away
    across[0][1]-=.079*sweep*(1-u)
    across[0][0]-=.058*sweep*(1-u)
    self.neck=hip+R@[0,.021,.666]
    return self.upper(f,hip,R,head,self.cache['wind'][f%146]*.38,[cradle,across])

def small(self,f):
    b=self.b;r=self.r;d=self.d
    u=hold(f)
    rise=ease(6687,6766,f);turn=ease(6687,6754,f);reach=ease(6833,6888,f)
    seat=np.array([.067,.016,.077])
    low=mix(seat,np.array([-.271,-.474,.083]),rise)
    dest=mix(low,np.array([.192,-.897,.234])-self.base,u)
    S=interp(np.eye(3),ry(np.pi/2),rise)
    Q=interp(rz(.183*turn)@S,rz(1.441)@rx(-.213)@ry(np.pi/2),u)
    torso=dest+Q@np.array([-.423,-.003,.0])
    head=mix(self.reference+[.008,.006,.061],torso,rise)
    R=interp(rz(-.21)@ry(.22)@self.orig,rz(.255-.265*reach)@rx(.114+.21*reach),turn)
    R=interp(R,rz(1.023)@rx(.144)@ry(-.226),u)
    self.head_center=self.base+head
    r.head(head,R,.43+.42*np.sin(f*.061))
    for o,q,delta in self.lids:update(o,q+delta*(1.-.996*ease(6778,6794,f)*ease(6845,6823,f)))
    for o,p in self.saved:
        target=(p-seat)@Q.T+dest
        target[:,2]=.0003+np.logaddexp(0,target[:,2]/.001)*.001
        if o.type=='MESH':update(o,target)
        else:strand(o,target)
    for j,sg in enumerate((1,-1)):
        h,m,l=b.legs[j];H0=mix(h,dest+[sg*.052,0,0],rise)
        M=self.oldshoes[j];start=M[:3,:3]@np.linalg.inv(np.diag(d.shoes[j].scale))
        rot=interp(interp(start,rz(-sg*.20)@rx(.176),rise),rz(1.36)@rx(-1.183),u)
        toe=mix(M[:3,3],np.array([low[0]+sg*.076,low[1]+.313,.017]),rise)
        toe=mix(toe,np.array([.331,-.879+sg*.071,.018])-self.base,u)
        tr=d.shoes[j].footbed@rot.T
        toe[2]=max(toe[2],-.0006-np.min(tr[:,2]))
        ankle=d.shoes[j].place(toe,rot)
        knee=mix(m,ik(H0,ankle,[.1*sg,.14,1],.178,.175),rise)
        knee=mix(knee,np.array([.125,-.873+sg*.068,.061])-self.base,u)
        d.limb('Child denim',H0,knee,ankle,False,sg,True,rot)
        sg=1-2*j
        sh0=np.array([-.158,-.053,.18] if not j else [-.173,-.019,.045])
        shoulder=mix(sh0,dest+interp(np.eye(3),rz(-1.701)@rx(.213),u)@[sg*.09,0,.237],rise)
        shoulder[2]+=.048*u
        M=self.oldhands[j];p=M[:3,3].copy()
        start=M[:3,:3]@np.linalg.inv(np.diag(b.hand_scale))
        if j==0:
            p+=np.array([-.024,-.071,.073]);start=ry(-.32)@rx(.42)@start
        dst=low+np.array([sg*(.169+.11*reach*(j==0)),.097-.04*reach,.124+(.116*reach if not j else .043)])
        hand=mix(p,dst,rise)
        target=np.array([-.099,-1.013,.764] if j==0 else [-.101,-.647,.764])
        hand=mix(hand,target-self.base,u)
        hand[2]+=.158*np.sin(np.pi*u)
        hand[1]-=sg*.119*np.sin(np.pi*u)
        hint=mix([sg*.52,-.56,-1],[-.333,-sg*.74,.71],u)
        el=ik(shoulder,hand,hint,.162,.145)
        d.limb('Resting sleeve' if j else 'Draped sleeve',shoulder,el,hand,True,-sg,True)
        direction=mix([.84 if not j else -.16,.41,.19 if not j else -.24],[-.89,.26*sg,.034],u)
        dorsal=mix([0,.08,-1 if not j else 1],[-.12,-.93*sg,.223],u)
        r.hand(j,hand,direction,dorsal,b.hand_scale)
        end=np.array(r.hands[j].rotation_quaternion.to_matrix())
        put(r.hands[j],hand,interp(start,end,rise),b.hand_scale)
    self.cup=at_world(r.hands[0],[.072,-.009,-.023])
    return self.knot(f)
def reunion(home):
    w=home.woman;k=home.child
    w.home=MethodType(mother,w);k.pose=MethodType(small,k)
    land=home.arrival.pose
    # The last key has the approved leaf's position and speed.
    def arrival(f,palm):
        ft=key(f,[(6752,6752),(6826,6778),(6845,6806),(6864,6834),(6881,6864),(6899,6899),(6901,6901)])[0]
        land(float(ft),palm)
    home.arrival.pose=arrival
    m=home.string.data
    def pose(f):
        info=home(f);u=hold(f)
        eye,at,mm,bank=rail(f)
        approach=ease(6752,6793,f)*ease(6856,6829,f)
        track=ease(6752,6827,f)
        eye=mix(eye,[.117+.946*track,-3.637,.969-.128*track],approach)
        at=mix(at,[-.061,-.806,.575],approach)
        mm=mix(mm,48.,approach)
        up=ease(6832,6857,f)*ease(6900,6864,f)
        eye=mix(eye,[-.152,-6.439,1.163],up)
        at=mix(at,[0,-.349,1.277],up)
        lens(home.cam,eye,at,mm,5.61,bank)
        # Lift the connection outside the sleeves on the camera side.
        from pressure import fit
        fit(w,k,f,u)
        start=at_world(w.r.hands[1],[-.093,-.012,-.015])
        end=k.knot(f)
        info.update(palm=start.tolist(),tie=end.tolist())
        points=m.splines[0].points
        rest=np.array([p.co[:3] for p in points])
        t=np.linspace(0,1,len(rest))[:,None]
        q=mix(start,end,t)+np.sin(np.pi*t)*[-.051,-.162,-.198]
        q[:,1]-=.094*np.sin(2*np.pi*t[:,0])**2
        strand(home.string,mix(rest,q,u))
        m.bevel_depth=.00212+.00162*u
        gap=float(np.linalg.norm(w.neck-k.head_center))
        return dict(info,hold=float(u),heads=gap)
    return pose
