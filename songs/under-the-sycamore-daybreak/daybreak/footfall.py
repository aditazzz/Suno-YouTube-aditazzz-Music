from stage import *
import inspect
def dust(action):
    parts=inspect.getclosurevars(action).nonlocals
    c=parts['c'];r=parts['r'];g=parts['g'];d=parts['d']
    sand=cloud('Heel strike',1821,stone('Loosened sand',(.466,.292,.189),81,.001))
    a,u,h,b=np.random.default_rng(159).random((4,1821))
    def pose(f):
        action(f);y=r.root.location.y
        u0=ease(774,807,f)
        t=(f-745)/63.
        lens(c,mix(np.array([.765-t*.554,y-1.724-t*.763,.231+.251*t]),np.array(c.location),u0),
            mix(np.array([-.133,y-.049,.205]),np.array([-.92,y+.01,.75]),u0),mix(45.,52.,u0),5.7)
        age=np.clip((f-745-18.51*np.floor(b*3)-u*3.7)/21.,0,1)
        z0=.582*(8+np.floor(b*3))
        X=(.086+.142*age*a)*(-1.)**np.floor(b*3)+.069*np.sin(a*27)
        Y=z0-.101-.53*age*h+.168*a
        Z=g.height(X,Y)+.002+age*(1-age)*(.193+.501*u)
        sand(np.c_[X,Y,Z],(.0011+.0034*a)*np.sin(age*np.pi)*ease(798,781,f))
    return pose

