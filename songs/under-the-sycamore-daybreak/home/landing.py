"""A barn owl's flare, weight transfer and folded primaries. One falling plane leaf."""
from stage import *
from crown import TIP
from owl import Barn
class Landing:
    def __init__(self):
        self.barn=Barn()
        self.catch=obj('Catch')
        honey=mat('Last sycamore leaf',(.76,.273,.018),.68,.09)
        co=node(honey,'TexCoord').outputs['Generated']
        emboss(honey,texture(honey,co,48.,3.4),.29,.00086)
        thin=node(honey,'BsdfTranslucent')
        self.transmit=thin.inputs['Color']
        self.transmit.default_value=(.74,.346,.026,1)
        back=node(honey,'AddShader')
        link(honey,shade(honey).outputs[0],back.inputs[0])
        link(honey,thin.outputs[0],back.inputs[1])
        link(honey,back.outputs[0],honey.node_tree.nodes.get('Material Output').inputs[0])
        rib=mat('Fallen leaf vein',(.612,.28,.061))
        prev=set(scene().objects)
        leaf('Last leaf',[-.06,0,0],np.eye(3),.124,honey)
        self.leaf=(set(scene().objects)-prev).pop();self.leaf.parent=self.catch
        # The small leaf reprises the distant network. Its ribs follow the
        # actual folded triangles, so they turn edge-on with the lobes.
        self.honey=shade(honey)
        self.last_tint=None
        P=vertices(self.leaf.data)
        n=(len(P)-1)//2
        lines=[P[[0,i+1,n+i+1]] for i in (5,11,19,n-11,n-5)]
        self.ribs=cord('Sap under the leaf',lines,emissive('Gold ribs',(1,.465,.056),1.64),.00153,self.catch,rad=[1.26,.76,.056])
        cord('Petiole',[[(-.085,0,0),(-.06,0,0),(-.011,0,.009),(.077,0,.015)]],rib,.0016,self.catch)
    def pose(self,f,palm):
        self.barn.pose(f)
        fall=ease(6855,6923,f)
        q=mix(TIP,palm+[0,0,.006],fall)
        q+=np.array([.168*np.sin(fall*TAU*1.56),-.079*np.sin(fall*TAU),.042*np.sin(fall*TAU*2.4)])*np.sin(fall*np.pi)
        from actors import interp
        # The stem arrives first. A small rebound leaves the blade tilted
        # against the dunes, then the breeze dies.
        k=ease(6868,6894,f)
        if self.last_tint!=k:
            shade0=mix(np.array([.76,.228,.009]),np.array([.255,.081,.004]),k)
            self.honey.inputs['Base Color'].default_value=(*shade0,1)
            # As the blade turns edge-on, the underside shelters the palm.
            self.transmit.default_value=(*mix(np.array([.74,.346,.026]),np.array([.033,.011,.001]),k),1)
            self.ribs.hide_render=f<6869
            self.ribs.data.bevel_depth=.00153*float(k)
            self.last_tint=k
        v=min(fall,float(ease(6855,6923,6903)))
        angular=rz(v*7.41)@rx((1-v)*2.04+.69+.167*np.sin(5*np.pi*v))@ry(.99*np.sin(v*4*np.pi))
        tilt=.162*np.sin(.28*(f-6922))*np.exp(-abs(f-6922)*.073)
        cradle=rz(-.266+tilt)@ry(-1.328+tilt)@rx(1.415)
        settle=ease(6898,6919,f)
        R=interp(angular,cradle,settle)
        q+=R@np.array([.075,0.,0.])*settle
        put(self.catch,q,R)
