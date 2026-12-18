"""The reverse side of the last leaf."""
from sets import *
from actors import *
from clockwork import HERE
class StaticExit:
    def __init__(self):
        with D.libraries.load(str(HERE/'exit.blend'),link=False) as (src,dst):
            dst.collections=['Exit']
        scene().collection.children.link(dst.collections[0])
        # Continue the tangent plane into the backlit midrib. The contact
        # path at the end of H2 remains unchanged.
        from ride_path import along
        y=np.linspace(326.98,336.,110)[:,None];a=np.arange(32)[None,:]*TAU/32
        x=.493*np.sin(a)*(1.-.66*ease(327,335,y))
        z=np.minimum(0.,.71*np.cos(a)-.563)*(1.-.67*ease(327,335,y))
        grid('Root into petiole',along(y,x,z),D.materials['Canopy · midrib'])
        cord('Into the leaf',[along(y[:,0],0.,-.007)],D.materials['Rising sap'],.031)
        self.loops=[]
        self.motes=cloud('Fine sand struck from the road',740,D.materials['Rising sap'])
        self.noise=np.load(HERE/'dust.npy')
    def pose(self,f,s):
        u,a,h,v=self.noise
        t=(u+f*.0046)%1
        from ride_path import along
        p=along(s+31-36*t,(.36+3.9*v)*np.cos(TAU*a),.15+3.41*h+.23*np.sin(t*11))
        self.motes(p,.008*(.51+v)*np.sin(t*np.pi))
def exit_ride():
    import ride
    ride.Cavern=StaticExit
    rider=ride.Ride()
    return rider

def ascent(which):
    if which=='exit':return exit_ride()
    if which in ('leaf','trunk'):
        from planes import reach
        return reach(which)
    if which in ('glass','door','wind'):
        from choice import choice
        return choice(which)
    from wind import ridge
    return ridge(which)
