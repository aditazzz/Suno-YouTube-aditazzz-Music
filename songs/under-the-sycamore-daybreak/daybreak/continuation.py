"""Carry the cuff and pressure ridges across the change of coordinate basis.
The approved H2 camera, light, print deformation, rider and crumbling sand stay live."""
from stage import *
def through(ride):
    yarn=fabric('Ribbed cotton · slate',(.113,.114,.134),354,.19)
    for shoe in [ride.foot.shoe]:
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
    bed=ride.print
    def animate(f):
        info=ride(f)
        shape=vertices(bed.sheet.data).reshape(len(bed.radius),-1,3)
        X=shape[:,:,0];Y=shape[:,:,2]
        def cut(d,s):return np.exp(-(d/s)**2)
        # Recessed rim, heel pad and the herringbone moulding around the signature.
        d=np.sqrt((X/.281)**2+((Y+.407)/.444)**2)
        field=.014*cut(d-.974,.041)-.009*cut(d-1.046,.042)+.007*cut(d-.854,.043)
        field+=.011*cut(np.sin((Y+.07+abs(X)*.47)*33),.39)*ease(.087,.147,abs(X))*ease(.86,.719,d)
        field+=.012*cut(np.sin((Y+.066+abs(X)*.46)*33),.44)*ease(-.529,-.591,Y)*ease(.85,.74,d)
        for s in (-1,1):
            field+=.029*cut(X-.054*s,.019)*ease(-.179,-.229,Y)*ease(-.55,-.504,Y)
        keep=float(ease(1566,1560,f))
        shape[:,:,1]+=field*keep
        update(bed.sheet,shape)
        for o in bed.tread:
            o.data.bevel_depth=.015*float(ease(1561,1566,f))
            if f<=1561:o.hide_render=True
        return dict(info,pressure=keep)
    return animate
