"""Concentric terrain meshes. Geodesic distance and ink stay in metres."""
from stage import *
R=6371000.
def drive(m,value):
    v=node(m,'Value').outputs[0];v.default_value=value;return v
def attr(m,name):
    a=node(m,'Attribute');a.attribute_name=name;return a.outputs['Vector']
def tex(m,file,uv,data=False):
    t=node(m,'TexImage');t.image=D.images.load(str(file),check_existing=True)
    if data:t.image.colorspace_settings.name='Non-Color';t.extension='CLIP'
    link(m,uv,t.inputs['Vector']);return t
def frac(m,x,y):
    return op(m,'MULTIPLY',x,y)
def add(m,x,y):
    return op(m,'ADD',x,y)
def smoothrange(m,x,a,b):
    return mapping(m,x,a,b)
def colour(m,b,uv,desired):
    link(m,uv,b.inputs[desired])

def terrain(xyz,fields,material,centre,edges,orbital):
    """Split at existing rings. Keep shared edges, normals and map data.

    The outer wedges' bounding boxes miss the centre, so rays at the hand
    don't descend through successively larger boxes around the same origin.
    """
    cols=xyz.shape[1]
    def finish(o,values):
        for name,val in values.items():
            k=o.data.attributes.new(name,'FLOAT_VECTOR','POINT')
            k.data.foreach_set('vector',np.ascontiguousarray(val,'f').ravel())
        o.data.update()
        return o

    # The first two metres have no relief. Use one closed triangle fan
    # there in long views, with the exact same circumference and pigment.
    def cap(i,detail=False):
        def points(v):
            rings=v[1:i+1].reshape(-1,3) if detail else v[i]
            return np.vstack([v[0,0],rings])
        j=np.arange(cols)
        faces=np.stack([1+j,1+(j+1)%cols,j*0],1)
        if detail:
            # Share one pole instead of emitting 448 zero-area triangles.
            a=1+np.arange((i-1)*cols).reshape(-1,cols)
            b=np.roll(a,-1,axis=1)
            faces=np.vstack([faces,np.stack([a+cols,b+cols,b],2).reshape(-1,3),
                             np.stack([a+cols,b,a],2).reshape(-1,3)])
        o=indexed_mesh('Dune centre',points(xyz),faces,material)
        return finish(o,{k:points(v) for k,v in fields.items()})

    fine=None
    if not orbital:
        o=cap(centre,detail=True)
        fine=o.data
        D.objects.remove(o,do_unlink=True)
    closed=cap(centre)
    high=cap(edges[1]) if orbital else None
    bands=[]
    for lo,hi in zip(edges,edges[1:]):
        # One guard row on either side supplies Blender's own smooth
        # normals to the cut edges. This temporary mesh never renders.
        guard=wrapped_grid('Terrain normals',xyz[lo-1:hi+2],None,rev=True)
        me=guard.data
        normals=np.empty((hi-lo+3,cols,3),'f')
        me.vertex_normals.foreach_get('vector',normals.ravel())
        D.objects.remove(guard,do_unlink=True)
        D.meshes.remove(me)
        width=cols//8
        a=np.arange((hi-lo)*(width+1),dtype='i').reshape(-1,width+1)[:,:-1]
        faces=np.stack([a+width+1,a+width+2,a+1,a],2).reshape(-1,4)
        sectors=[]
        for start in range(0,cols,width):
            ix=np.arange(start,start+width+1)%cols
            o=indexed_mesh('Dune sector',xyz[lo:hi+1,ix],faces,material)
            # Interior normals are automatic. Customise only shared rows
            # and columns, which no longer have all their neighbours.
            border=normals[1:-1,ix].copy()
            border[1:-1,1:-1]=0
            o.data.normals_split_custom_set_from_vertices(border.reshape(-1,3))
            sectors.append(finish(o,{k:v[lo:hi+1,ix] for k,v in fields.items()}))
        bands.append(sectors)
    return fine,closed,high,bands

def visible(objects,show):
    for o in objects:
        if o.hide_render==show:o.hide_render=not show

class Planet:
    def __init__(self,orbital=False):
        # Keep the authored sampling. At ground level retain distant
        # sun occluders and the skyline, never the planetary limb. The
        # orbit rail reaches 502 km altitude and 553 km displacement,
        # putting its far tangent inside 3,100 km of the origin.
        rings=np.r_[0,np.geomspace(.009,80,311),np.geomspace(81,R*.14,310),np.linspace(.141,np.pi,317)*R]
        centre=rings.searchsorted(2.)-1
        edges=[centre,rings.searchsorted(80.),rings.searchsorted(2000.),rings.searchsorted(64000.)]
        if orbital:edges.append(rings.searchsorted(3400000.))
        r=rings[:edges[-1]+2,None]
        a=np.arange(448)*TAU/448
        x=r*np.cos(a);y=r*np.sin(a)
        s=np.sin(r/R)*R
        z=-2*R*np.sin(.5*r/R)**2
        h=0.
        for scale in (1.2,6.8,38,223,1500,11300):
            h+=scale*ease(1.4*scale,6*scale,r)*ease(90*scale,25*scale,r)*(.066*np.sin(x/scale+1.33*np.sin(y/scale))+.057*np.sin(.65*x/scale+1.8*y/scale)+.041*np.cos(.5*x/scale-.41*y/scale))
        h*=ease(2.,7.,r)
        xyz=np.stack([s*np.cos(a),s*np.sin(a),z+h],2)
        m=mat('Earth · mineral and night',(.38,.23,.127),.85)
        n=xyz.copy();n[:,:,2]+=R;n=unit(n)
        lat=np.deg2rad(31);lng=np.deg2rad(-7)
        if orbital:
            from orbital import BASIN,COORDS
            lng,lat=np.deg2rad(COORDS[BASIN])
        east=n[:,:,0];north=n[:,:,1]*np.cos(lat)+n[:,:,2]*np.sin(lat)
        horiz=n[:,:,2]*np.cos(lat)-n[:,:,1]*np.sin(lat)
        uv=np.stack([.5+(lng+np.arctan2(east,horiz))/TAU,.5+np.arcsin(np.clip(north,-1,1))/np.pi,x*0],2)
        fields={'map':uv,'metres':np.stack([x,y,h],2)}
        if orbital:
            # A geodetic normal independent of the small-scale dune mesh.
            fields['vertical']=unit(np.stack([s*np.cos(a),s*np.sin(a),np.broadcast_to(z+R,x.shape)],2))
        self.fine,self.land,self.high,self.bands=terrain(xyz,fields,m,centre,edges,orbital)
        self.coarse=self.land.data
        self.alt=drive(m,1);self.front=drive(m,0);self.on=drive(m,0);self.echo=drive(m,0)
        geo=attr(m,'map');xy=attr(m,'metres')
        u=node(m,'VectorMath');u.operation='LENGTH';link(m,xy,u.inputs[0]);radius=u.outputs['Value']
        base=tex(m,IW/'work/ref/earth-day.jpg',geo)
        sky=tex(m,IW/'work/ref/clouds.png',geo)
        # The studio's cloud map stores the mask in its alpha channel.
        weather=blend(m,frac(m,.65,sky.outputs[1]),base.outputs[0],(.86,.83,.76,1))
        dis=op(m,'MAXIMUM',radius,self.alt)
        dust=texture(m,xy,307,1.5);grain=texture(m,xy,6.4,3.1)
        ground=ramp(m,grain,[(.12,(.151,.085,.067)),(.81,(.448,.31,.194))])
        hill=ramp(m,texture(m,xy,.43,3.5),[(.14,(.129,.068,.063)),(.87,(.51,.28,.154))])
        dry=blend(m,mapping(m,dis,3,52),ground,hill)
        field=blend(m,mapping(m,dis,1.e4,7.e5),dry,weather)
        bs=shade(m);colour(m,bs,field,'Base Color')
        emboss(m,frac(m,mapping(m,dis,7,1),dust),.31,.0016)
        # Project the routes into the pigment of the surface. The sphere
        # itself occludes the far side. A branch can never cross its limb.
        amount=0
        for j,span in enumerate([4,61,980,18300,352000]):
            q=node(m,'VectorMath');q.operation='MULTIPLY_ADD'
            link(m,xy,q.inputs[0])
            q.inputs[1].default_value=(.5/span,.5/span,0)
            q.inputs[2].default_value=(.5,.5,0.)
            pat=tex(m,TMP/'roads.png',q.outputs[0],True).outputs[0]
            if j>=2:
                drain=tex(m,TMP/'r21'/f'drain{j}.png',q.outputs[0],True).outputs[0]
                pat=blend(m,mapping(m,self.alt,31.,67.),pat,drain)
            l=mapping(m,dis,.019*span,.157*span)
            l=frac(m,l,mapping(m,dis,span*2.7,span*.57))
            inner=mapping(m,radius,0,.025*span,.29,1.)
            if j>0:l=frac(m,l,inner)
            if orbital and j==4:
                l=frac(m,l,mapping(m,self.alt,6500.,28000.,1.,.091))
            amount=add(m,amount,frac(m,l,pat))
        delta=op(m,'ABSOLUTE',op(m,'SUBTRACT',radius,self.front),0)
        size=add(m,.017,frac(m,.009,self.front))
        gap=op(m,'DIVIDE',delta,size)
        edge=add(m,frac(m,5.6,mapping(m,gap,1.12,.08)),frac(m,.64,mapping(m,gap,8,.28)))
        active=mapping(m,op(m,'DIVIDE',radius,add(m,.0001,self.front)),1.03,.85)
        watts=frac(m,self.on,add(m,edge,frac(m,frac(m,amount,active),add(m,1.87,frac(m,self.echo,3.62)))))
        bs.inputs['Emission Color'].default_value=(1,.342,.028,1)
        link(m,frac(m,watts,add(m,.17,frac(m,.83,mapping(m,self.alt,2.8,12)))),bs.inputs['Emission Strength']);m.cycles.emission_sampling='NONE'
        # The thin blue limb is solar scatter, confined to the planet.
        path=node(m,'LightPath').outputs['Is Camera Ray']
        edge=mapping(m,node(m,'LayerWeight').outputs['Facing'],.46,.985)
        space=mapping(m,self.alt,5.e5,8.e6)
        light0=node(m,'Emission',Color=(.078,.277,.686,1))
        mix0=node(m,'MixShader')
        link(m,frac(m,path,frac(m,space,frac(m,.64,edge))),mix0.inputs[0])
        link(m,bs.outputs[0],mix0.inputs[1]);link(m,light0.outputs[0],mix0.inputs[2])
        link(m,mix0.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
        self.sun=light('Breaking day','SUN',(.25,1,.09),6.1,(1,.593,.285),.038)
        self.fill=light('Sky vault','SUN',(-.31,-.55,1),.49,(.436,.615,1),.65)
        w=D.worlds.new('Upper air');w.use_nodes=True;scene().world=w
        tc=node(w,'TexCoord').outputs['Generated'];s0=node(w,'SeparateXYZ');link(w,tc,s0.inputs[0])
        elev=s0.outputs['Z']
        sun=node(w,'VectorMath');sun.operation='DISTANCE';link(w,tc,sun.inputs[0])
        self.bearing=sun.inputs[1];self.vacuum=drive(w,0);self.day=drive(w,0)
        warm=ramp(w,mapping(w,elev,-.23,.66),[(.0,(.292,.107,.124)),(.17,(1.92,.736,.267)),(.31,(.876,.41,.258)),(.57,(.259,.233,.302)),(1,(.076,.155,.349))])
        cold=ramp(w,mapping(w,elev,-.21,.62),[(0,(.441,.126,.116)),(.22,(.61,.19,.19)),(.47,(.184,.126,.235)),(1,(.034,.067,.192))])
        sky=blend(w,self.day,cold,warm)
        # Wide diffuse aureole and resolved disc.
        for sz,col in [(.46,(1.26,.40,.075,1)),(.196,(3.1,1.24,.21,1)),(.059,(7.,3.8,.937,1)),(.036,(39.,23.,12.,1))]:
            sky=blend(w,mapping(w,sun.outputs['Value'],sz,.034 if sz<=.036 else .016),sky,col,'ADD')
        sky=blend(w,self.vacuum,sky,(.00065,.00137,.0042,1))
        bounce=blend(w,self.vacuum,(.113,.073,.125,1),(.00081,.00161,.0041,1))
        env=blend(w,node(w,'LightPath').outputs['Is Camera Ray'],bounce,sky)
        link(w,env,w.node_tree.nodes.get('Background').inputs[0])
        self.sky_state=None
    def pose(self,f,d,scale):
        t=ease(BARS[76]-43,BARS[77]+37,f)
        air=ease(4.1,6.13,np.log10(max(1,d)))
        self.alt.default_value=float(d)
        self.front.default_value=float(min(2.e7,.024*np.exp((f-BARS[75])/15.8)))
        self.on.default_value=float(ease(5453,5457,f)*(1-.966*ease(6445,6491,f)))
        self.echo.default_value=float(np.exp(-((f-6180)/35)**2)+.45*np.exp(-((f-5500)/29)**2))
        if self.high is None:
            # Keep the object stable across the switch in a persistent
            # worker. Only the active centre mesh enters the render BVH.
            mesh=self.fine if d<250. else self.coarse
            if self.land.data!=mesh:self.land.data=mesh
        else:
            # On the high rail even the 160 m diameter spans less than a
            # pixel. On the low, steep part the view fits inside 64 km.
            high=d>=300000.
            visible([self.land,*self.bands[0]],not high)
            visible([self.high],high)
            visible(self.bands[-1],d>=30000.)
            if self.land.scale.x!=np.float32(scale):
                self.land.scale=self.high.scale=(scale,)*3
                for sectors in self.bands:
                    for o in sectors:o.scale=(scale,)*3
        # Rewriting unchanged world sockets invalidates the environment
        # importance map. The sun is stationary for most of the ascent.
        dawn=ease(6460,6996,f)
        if self.sky_state==(t,air,dawn):return
        self.sky_state=(t,air,dawn)
        self.day.default_value=t;self.vacuum.default_value=float(air)
        bearing=unit([.245+.59*air,.97-.36*air,-.057+t*.143+.042*dawn])
        self.bearing.default_value=tuple(bearing)
        self.sun.rotation_euler=(-Vector(bearing)).to_track_quat('-Z','Y').to_euler()
        self.sun.data.energy=(1.1+4.8*t)*(1-.18*air)
        self.sun.data.color=tuple(mix(np.array([1,.48,.176]),np.array([1,.936,.819]),air))
        self.fill.data.energy=.54*(1-air)
