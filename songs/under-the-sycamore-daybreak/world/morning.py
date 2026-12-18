from sets import *
from actors import Woman

class Feather:
    """An asymmetric vane. Soft notches and strands both follow the shaft."""
    def __init__(self,alt):
        self.alt=alt
        quill=mat('Quill',(.729,.617,.486),.48)
        vane=fabric('Pale vanes',(.926,.877,.816),201,.24)
        bs=shade(vane)
        thin=node(vane,'BsdfTranslucent');thin.inputs[0].default_value=(.591,.546,.521,1)
        add=node(vane,'AddShader');link(vane,bs.outputs[0],add.inputs[0]);link(vane,thin.outputs[0],add.inputs[1]);link(vane,add.outputs[0],vane.node_tree.nodes.get('Material Output').inputs[0])
        def shape(t,u):
            w=.021*np.maximum(0,np.sin(np.pi*t))**.73*(.82+.18*np.cos(t*4.54))*(.91+.17*np.sign(u))
            for a,b in [(.26,-1),(.32,1),(.65,1),(.744,-1),(.827,-1)]:
                w*=1.-(b*u>0)*.35*np.exp(-((t-a)/.006)**2)
            return np.stack([.121*(t-.425)+abs(u)*w*.91,w*u+.008*(t-.167)**2,.024*(t-.52)**2+.0031*u**2+.00122*np.sin(17*t)*u],-1)
        t,u=np.meshgrid(np.linspace(0,1,251),np.linspace(-1,1,17),indexing='ij')
        P=shape(t,u);self.pivot=obj('Feather')
        grid('Vanes',P,vane,self.pivot,wrap=False,rev=True)
        x=np.linspace(-.207,1,76)
        p=shape(x,x*0)
        cord('Shaft',[p+[0,0,.00039]],quill,.00104,self.pivot,rad=1.-x*.96)
        t,u=np.meshgrid(np.linspace(.028,.98,149),np.linspace(.03,1.038,9),indexing='ij')
        for sg in (-1,1):
            haircurves('Barbs',shape(t,sg*u)+[0,0,.00039],.00012*(1.1-u*.67),quill,self.pivot)
        self.test=np.vstack([P.reshape(-1,3),p-[0,0,.001]])
    def pose(self,f):
        x,y,z,theta=key(f,[(966,.265,-.088,1.094,.2),(1021,.128,-.246,.693,1.46),(1067,-.358,-.479,.417,3.42),(1114,-.048,-.303,.266,4.34),(1152,-.309,-.285,.161,6.4),(1188,-.218,-.187,.046,7.31),(1205,-.304,-.159,0,8.79),(1262,-.304,-.159,0,8.79)])
        a=ease(1205,1182,f)
        R=rz(theta)@ry(.537*np.sin(.132*f)*a+.06)@rx(.91*np.sin(.189*f)*a-.068)
        q=self.test@R.T+[x,y,0]
        height=float(np.max(self.alt(q[:,0],q[:,1])-q[:,2]))
        put(self.pivot,[x,y,height+z],R)
        return dict(feather_xyz=list(map(float,self.pivot.location)),settled_gap_m=float(np.min(q[:,2]+height+z-self.alt(*q[:,:2].T))))
def morning(which):
    c=camera()
    if which=='ridge':
        from cast import prelude
        return prelude(c)
    if which=='gate':
        w=Woman();w.d.walk(w.cache,222);rim(w.r.root)
        line=fil('Thread',251,silk(),.00463);alt=bay()
        def gate(f):
            j=f-596;w.d.walk(w.cache,j)
            x=.52;y=-7.082+STEP*(w.cache['b'][j]-w.cache['b'][222])
            w.r.root.location=(x,y,0)
            J=w.cache['j'][j];pitch,roll,yaw=J[4]
            t=ease(839,936,f)
            w.r.head(J[3],rz(yaw*.74+.32*t)@rx(.294*t+.33*pitch)@ry(roll),w.cache['wind'][j])
            silk_trail(line,at_world(w.r.hands[1],[-.108,-.014,-.017]),f,[x,y,0])
            k=key(f,[(818,-.64,-12.21,1.121,-.367,-6.69,1.001,38),
                     (868,-.619,-8.96,1.44,-.672,-4.26,1.216,36),
                     (910,-.637,-5.38,1.941,-.596,-1.824,1.455,32),
                     (948,-.101,-2.55,2.117,-.472,.18,1.631,35),
                     (966,.278,-1.59,1.83,-.48,.218,1.822,39)])
            lens(c,k[:3],k[3:6],k[-1],6.6)
            return dict(walk=j,step=float(w.cache['b'][j]))
        return gate
    alt=bay()
    pen=Feather(alt)
    dust=cloud('Settling dust',436,mat('Pale grains',(.613,.517,.419),.811))
    rng=np.random.default_rng(261);u,v,h,size=rng.random((4,436))
    def nest(f):
        k=key(f,[(966,1.34,-4.612,2.783,-.181,-.02,.794,33),
                 (1014,.912,-3.02,1.041,-.263,-.065,.303,37),
                 (1058,.591,-2.071,.673,-.093,-.136,.136,44),
                 (1114,.343,-1.662,.628,-.142,-.196,.105,46),
                 (1162,.017,-1.053,.636,-.207,-.228,.071,49),
                 (1205,-.174,-.693,.574,-.29,-.155,-.003,54),
                 (1262,-.462,-.521,.562,-.319,-.149,-.033,61)])
        lens(c,k[:3],k[3:6],k[-1],6.9)
        t=(h+.00161*(f-966)*(1.+size))%1
        p=np.c_[u*2.13-1.35+t*.272+.067*np.sin(v*7+f*.03),v*.90-.627,.018+.391*(1.-t)**2]
        dust(p,(.00039+.00116*size**3)*np.sin(t*np.pi)*ease(.173,.477,norm(p-k[:3]).ravel()))
        return pen.pose(f)
    return nest
