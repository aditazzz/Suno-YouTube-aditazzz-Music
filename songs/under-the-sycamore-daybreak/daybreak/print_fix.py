"""Fit the low sock to the shin. Press the actual negative of a heel into sand."""
from stage import *
import inspect
def fitted(pose):
    members=inspect.getclosurevars(pose).nonlocals
    foot=members['match'];cloth=members['cloth'];bed=members['print0']
    # The look insert and moving shoe use different parent scales. Construct
    # the ankle on the same physical last, in pre-scale shoe coordinates.
    yarn=fabric('Ribbed cotton · slate',(.113,.114,.134),354,.19)
    for shoe in [foot.shoe,cloth.shoes[1]]:
        sock=next(o for o in shoe.root.children if o.name.startswith('Snug sock'))
        sock.hide_render=True
        z=np.linspace(.052,.272,65)[:,None]
        u=np.arange(144)[None,:]*TAU/144
        bend=ease(.084,.218,z)
        x=.017*bend
        y=-.067+.16*(z-.056)+.089*bend
        r=np.interp(z,[.052,.075,.088,.103,.128,.158,.196,.239,.272],[.03,.035,.037,.036,.034,.031,.025,.014,.0002])
        r=r+.00075*np.cos(36*u)+.0008*np.sin(328*z+np.cos(3*u))
        p=np.stack([x+r*np.cos(u),y+r*1.17*np.sin(u),z+0*u],2)
        grid('Heel to calf',p/shoe.scale,yarn,shoe.root)
        for old in list(shoe.root.children):
            if old==sock:bpy.data.objects.remove(old,do_unlink=True)
    # Project H2's radial pressure surface into a dense local patch. Preserve
    # the original edge rings, so there is no rectangular insert on the sand.
    base=bed.rim.copy()
    z=base[:,2]
    theta=np.linspace(0,len(z),736,endpoint=False)
    edge=np.array([np.interp(theta,np.arange(len(z)+1),np.r_[u,u[0]]) for u in base.T]).T
    t=np.r_[np.linspace(0,1.34,301),np.linspace(1.37,18,80)][:,None]
    Q=edge[None,:,:]*t[:,:,None]
    X=Q[:,:,0];Y=Q[:,:,2]
    r=np.r_[0,.003,.011,.022,.041,.058,.076,.094,.102,.112,.14,.27,.49,.66,.80,1]
    original=np.interp(t/18,r,.094*np.exp(-15*r)-.049*np.exp(-((r-.078)/.022)**2))
    def cut(d,s):return np.exp(-(d/s)**2)
    # Recessed rim, heel pad and the herringbone moulding around the signature.
    d=np.sqrt((X/.281)**2+((Y+.407)/.444)**2)
    field=.014*cut(d-.974,.041)-.009*cut(d-1.046,.042)+.007*cut(d-.854,.043)
    field+=.011*cut(np.sin((Y+.07+abs(X)*.47)*33),.39)*ease(.087,.147,abs(X))*ease(.86,.719,d)
    field+=.012*cut(np.sin((Y+.066+abs(X)*.46)*33),.44)*ease(-.529,-.591,Y)*ease(.85,.74,d)
    for s in (-1,1):
        field+=.029*cut(X-.054*s,.019)*ease(-.179,-.229,Y)*ease(-.55,-.504,Y)
    press=grid('Sole in the sand',Q,bed.m,bed.sheet.parent)
    def animate(f):
        data=pose(f)
        # The H2 dark stroke objects are reserved for the opening itself.
        for ob in bed.tread:ob.hide_render=True
        bed.sheet.hide_render=True
        press.location=bed.sheet.location
        Q[:,:,1]=original+field*ease(1537,1545,f)
        update(press,Q)
        return data
    return animate
