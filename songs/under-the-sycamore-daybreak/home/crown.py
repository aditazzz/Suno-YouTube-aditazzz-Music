"""Sycamore branching with successive flushes of light, bark and leaf."""
from stage import *
from sycamore import bark,blade
PERCH=np.array([.046,-.943,1.574])
TIP=np.array([.631,-.89,1.899])
class Tree:
    def __init__(self):
        rng=np.random.default_rng(347)
        axis=[];geo=[];timing=[];index=[];offset=0
        leaves=[];leafage=[];leafmat=[]
        fibre=[]
        self.age=[]
        def append(p,times,n):
            nonlocal offset
            a=np.arange(len(p)*n).reshape(-1,n)[:-1]
            b=np.roll(a,-1,1)
            index.append(np.stack([a,b,b+n,a+n],2).reshape(-1,4)+offset)
            geo.append(p.reshape(-1,3))
            timing.append(np.repeat(times,n));offset+=p.size//3
        def limb(points,radius,end,t0,t1,n=10,root=False):
            P=catmull(points,5 if n<14 else 10)
            t=np.linspace(0,1,len(P))
            u,v=tube_frame(P,[0,1,0] if abs((P[-1]-P[0])[1])<.7*norm(P[-1]-P[0])[0] else [1,0,0])
            r=end+(radius-end)*(1-t)**1.35
            if n>20:r+=radius*(.05*np.sin(12*t)+.019*np.cos(37*t))
            theta=np.arange(n)[None,:]*(TAU/n)
            phase=t[:,None]
            ridges=.079*np.sin(5*theta+3*phase)+.053*np.cos(7*theta-6*phase)+.023*np.sin(13*theta+7*phase)
            ridges+=.049*np.sin(3*theta+6*phase)
            if n>20:ridges+=.29*np.cos(theta*9+phase*4)*np.exp(-phase*10)
            ridges+=.019*np.cos(theta*19+phase*17)+.016*np.sin(theta*25+6*phase)+.018*np.sin(theta*12+31*phase)
            Q=P[:,None]+r[:,None,None]*(1+ridges[:,:,None])*(u[:,None]*np.cos(theta)[...,None]+v[:,None]*np.sin(theta)[...,None])
            dates=mix(t0,t1,t)
            axis.append(np.repeat(P,n,axis=0));append(Q,dates,n)
            length=np.r_[0,np.cumsum(norm(np.diff(P,axis=0)).ravel())][:,None]
            # Cylindrical, continuous around the seam. Use rest radius to
            # keep grain fixed while the cambium pushes the bark outward.
            ph=theta+.178*np.sin(phase*8.)+.041*np.sin(phase*22.4+theta*3)
            fibre.append(np.stack(np.broadcast_arrays(np.cos(ph)*r[:,None]*1.37,
               np.sin(ph)*r[:,None]*1.37,length*.167),2).reshape(-1,3))
            return P
        stem=limb([[0,0,-.17],[-.13,.031,.23],[-.55,.018,.71],[-.778,0,1.24],[-.68,.065,1.78],
             [-.55,.117,2.27],[-.297,.15,2.82],[-.27,.29,3.50],[-.52,.33,4.06],[-.24,.2,4.91],[.087,.213,5.72]],.435,.047,0,.59,92)
        for i in range(14):
            a=i*2.4;v=np.array([np.cos(a),np.sin(a),0])
            if v[1]<-.1:continue
            pts=[[-.31,0,.50],v*.49+[-.136,0,.112],v*1.06+[0,.13,.029],v*1.78+[.21,.11,.006],v*3.6+[.2,.16,-.075]]
            limb(pts,.225,.019,.038,.38,20,True)
        # The downward curl makes a natural crook for the owl.
        limb([[-.69,0,1.57],[-.63,-.362,1.624],[-.406,-.722,1.593],PERCH-[0,0,.034],[.33,-.897,1.608],TIP],.107,.012,.28,.61,20)
        # Lobed blades with a short petiole, swept margins and a folded midrib.
        border=np.array([[0.,0.],[.105,.014],[.031,.18],[-.046,.253],[.049,.221],
          [.074,.411],[.155,.378],[.242,.681],[.29,.464],[.363,.53],[.379,.31],
          [.525,.518],[.51,.458],[.656,.562],[.874,.654],[.797,.452],[.878,.404],
          [.731,.331],[.753,.27],[.625,.192],[.887,.226],[.843,.164],[1.009,.191],
          [.994,.115],[1.103,.09],[1.226,0.]])
        xy=np.vstack([border,border[-2:0:-1]*[1,-1]])
        shape=np.vstack([[.396,0,.102],np.c_[xy,.16*xy[:,0]-.374*xy[:,1]**2-.154*xy[:,0]**3+.026*np.sin(xy[:,0]*13)]])
        def spray(base,angle,size,t0):
            L=len(shape)
            for i in range(6):
                a=angle+i*2.37
                rot=rz(a)@ry(rng.uniform(-.85,1.02))@rx(rng.uniform(-.99,1.11))
                leaves.append(shape@rot.T*size*rng.uniform(.53,1.16)+base)
                leafage.append(t0+.091*rng.random())
                leafmat.append(rng.integers(4))
        for i in range(29):
            level=i/29
            a=2.399*i+.17
            l=(1.32+3.28*np.cos(1.46*level))*rng.uniform(.73,1.13)
            v=np.array([np.cos(a),np.sin(a)*.80,0])
            base=stem[int(43+level*56)]
            up=np.array([0,0,1.01+.67*rng.random()])
            t0=.26+.346*level
            points=[base,base+v*l*.21+up*.31,base+v*l*.58+up*.68+[.08,.22,0],base+v*l*.79+up*.73,base+v*l+up]
            main=limb(points,.163-.095*level,.014,t0,t0+.21,16)
            for j in range(10):
                s=rng.uniform(.24,1)
                start=main[round(s*(len(main)-1))]
                direction=rz((1 if j%2 else -1)*rng.uniform(.36,1.32))@v
                dv=(direction+[0,0,rng.uniform(.24,.91)])*rng.uniform(.44,1.39)
                second=limb([start,start+dv*.42+[0,0,.147],start+dv],.044,.005,t0+s*.21,t0+s*.21+.085,9)
                for k in range(4):
                    mid=second[4+2*k]
                    delta=rng.uniform([-.37,-.39,-.14],[.39,.41,.49])
                    third=limb([mid,mid+delta],.012,.0016,t0+s*.21+.052,t0+s*.21+.109,6)
                    for p in (third[3],third[-1]):spray(p,a,.164,t0+s*.21+.133)
        self.data=[]
        def store(o,p,s,dates,delta):
            # A spreading crown. The lower fork and perch stay fixed.
            for v in (p,s):v[:,2]-=.232*np.maximum(v[:,2]-4.17,0.)*ease(4.17,5.7,v[:,2])
            q=o.data.attributes.new('birth','FLOAT','POINT');q.data.foreach_set('value',dates.astype('f'))
            self.data.append((o,p,s,dates,delta,dates.min(),dates.max()+delta))
        wood=bark(self.age)
        p=np.vstack(geo);dt=np.concatenate(timing)
        o=indexed_mesh('Living sycamore',p,np.vstack(index),wood)
        # Collapse to ground at birth, move with the vascular front.
        store(o,p,np.vstack(axis),dt,.054)
        self.limbs=o
        for name,pts in [('rest',p),('cambium',np.vstack(fibre))]:
            a=o.data.attributes.new(name,'FLOAT_VECTOR','POINT')
            a.data.foreach_set('vector',np.ascontiguousarray(pts,'f').ravel())
        leaf_mats=[blade(tone) for tone in [(.959,.672,.041),(.769,.397,.016),(.98,.821,.145),(.729,.604,.071)]]
        k=np.arange(len(xy));faces=np.stack([0*k,k+1,(k+1)%len(k)+1],1)
        p=np.vstack(leaves);m=len(shape)
        o=indexed_mesh('Gold sycamore · canopy',p,(faces+np.arange(len(leaves))[:,None,None]*m).reshape(-1,3),smooth=False)
        for mat0 in leaf_mats:o.data.materials.append(mat0)
        o.data.polygons.foreach_set('material_index',np.repeat(leafmat,len(k)).astype('i'))
        coords=np.tile(shape,(len(leaves),1))
        coords[:,2]+=np.repeat(np.linspace(0.,287.,len(leaves)),m)
        a=o.data.attributes.new('blade','FLOAT_VECTOR','POINT')
        a.data.foreach_set('vector',coords.astype('f').ravel())
        store(o,p,np.repeat(p[1::m],m,axis=0),np.repeat(leafage,m),.059)
        # Warm light reflected off the sand and a raking low sun.
        group=D.collections.new('Sycamore · bounced light')
        group.objects.link(o);group.objects.link(self.limbs)
        self.bounce=light('Sun off the sand','AREA',(3.23,-3.96,1.34),405,(1.,.672,.368),4.82,(-.55,0,3.24))
        self.bounce.light_linking.receiver_collection=group
        self.rake=light('Low sun through the leaves','SUN',(1.14,.78,.234),3.93,(1.,.872,.576),.139)
        self.rake.light_linking.receiver_collection=group
        self.flash=light('First sap','POINT',(0,0,.14),.01,(1,.42,.103),.46)
    def pose(self,f):
        t=(f-5504)/228
        for val in self.age:val.default_value=float(t)
        for o,p,s,b,k,first,last in self.data:
            hidden=bool(t<first)
            if o.hide_render!=hidden:o.hide_render=hidden
            if not o.hide_render:
                if t>=last:
                    if not o.get('mature'):update(o,p);o['mature']=True
                else:
                    # Keep unopened tips at their attachment, not in free space.
                    q=ease(b,b+k,t)[:,None]
                    v=mix(s,p,q)
                    update(o,v);o['mature']=False
        self.bounce.data.energy=float(342.*ease(.16,.63,t))
        self.rake.data.energy=float(4.27*ease(.16,.53,t))
        self.flash.location=(-.46*ease(.0,.35,t),-.28,.081+3.42*ease(.0,.61,t))
        self.flash.data.energy=3.*ease(5448,5454,f)+(79.-17.*ease(0.,.19,t))*ease(-.05,.23,t)*ease(1.11,.42,t)
