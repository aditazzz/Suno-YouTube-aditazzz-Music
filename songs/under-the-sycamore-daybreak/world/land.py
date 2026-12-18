"""Land-scale travel. One surface for sand, light paths and blowing grains."""
from sets import *
from planet import frac,add
def air(m,near,far,col):
    # Aerial perspective affects camera rays only.
    b=m.node_tree.nodes['Material Output'].inputs['Surface']
    old=b.links[0].from_socket
    u=node(m,'CameraData').outputs['View Distance']
    factor=frac(m,mapping(m,u,near,far,.0,.941),node(m,'LightPath').outputs['Is Camera Ray'])
    haze=node(m,'Emission');haze.inputs[0].default_value=(*col,1)
    s=node(m,'MixShader');link(m,factor,s.inputs[0]);link(m,old,s.inputs[1]);link(m,haze.outputs[0],s.inputs[2]);link(m,s.outputs[0],b)
    m.cycles.emission_sampling='NONE'
def sand_light(shore=False):
    m=mat('Dunes at dawn',(.41,.224,.149),.887)
    tc=node(m,'TexCoord').outputs['Object'];b=shade(m)
    distance=node(m,'CameraData').outputs['View Distance']
    broad=texture(m,tc,.271,3.21);grain=texture(m,tc,131,1.32)
    n=node(m,'SeparateXYZ');link(m,tc,n.inputs[0])
    inc=node(m,'SeparateXYZ');link(m,node(m,'NewGeometry').outputs['Incoming'],inc.inputs[0])
    grazing=op(m,'DIVIDE',op(m,'ABSOLUTE',inc.outputs['Z'],0),op(m,'MAXIMUM',distance,.01))
    alpha=mapping(m,grazing,.004,.032)
    phi=add(m,add(m,frac(m,n.outputs['X'],16.41),frac(m,n.outputs['Y'],27.17)),frac(m,broad,36.))
    wave=frac(m,alpha,op(m,'SINE',phi,0))
    atten=frac(m,mapping(m,distance,4.,25.,.87,.0),add(m,grain,-.5))
    tint=ramp(m,broad,[(.21,(.287,.161,.104)),(.51,(.381,.219,.124)),(.872,(.509,.351,.193))])
    if shore:tint=blend(m,mapping(m,n.outputs['Z'],.12,.59),(.197,.119,.087,1),tint)
    link(m,blend(m,1.,tint,add(m,1.,add(m,frac(m,wave,.067),atten)),'MULTIPLY'),b.inputs[0])
    emboss(m,add(m,wave,frac(m,atten,.53)),.341,.0032)
    air(m,8. if not shore else 28.,108. if not shore else 281.,(.492,.271,.319) if not shore else (.734,.365,.239))
    return m
def shell(name,p,m):
    # Bulk transfer, so an entire strip has a single object and material.
    nr,nc=p.shape[:2]
    a=np.arange((nr-1)*nc,dtype='i').reshape(nr-1,nc)[:,:-1]
    F=np.stack([a,a+1,a+nc+1,a+nc],2).astype('i').ravel()
    M=D.meshes.new(name)
    M.vertices.add(nr*nc);M.vertices.foreach_set('co',np.ascontiguousarray(p,'f').ravel())
    M.loops.add(len(F));M.loops.foreach_set('vertex_index',F)
    M.polygons.add(len(F)//4);M.polygons.foreach_set('loop_start',np.arange(0,len(F),4,dtype='i'))
    M.polygons.foreach_set('use_smooth',np.ones(len(F)//4,bool));M.materials.append(m);M.update(calc_edges=True)
    return obj(name,M)
def dunes(x,y):
    # Asymmetric slip faces from two warped phase coordinates. Round the
    # keel enough for the camera to bank just over a crest.
    X=x+.99*np.sin(y*.23+x*.116)
    y=y+.71*np.cos(x*.381-y*.131)
    def profile(u):
        a=u-.427*np.sin(u+.868)
        return 1.-np.sqrt(.006+.51*(1.-np.cos(a)))
    a=profile(y*.391+.082*X+1.62*np.cos(.227*X+.141*y))
    b=profile(.186*y-.165*X+2.31*np.sin(.104*y+.121*X+1.36))
    west=.418*np.cos(.441*X+.081*y)+.227*np.sin(.109*X-.431*y)
    return (a-.371)*(2.62+.713*np.sin(.17*X-.08*y))+(b-.432)*2.769+west+.537*np.cos(.123*y+.082*X)
def terrace(x,y):
    x=np.asarray(x);y=np.asarray(y)
    r=np.hypot(x*.528,y)
    h=dunes(x,y)
    return mix(1.907-.217*ease(.41,1.2,r),h,ease(.91,7.9,r))-1.907
def flatland():
    x=np.r_[-np.geomspace(12.2,177,156)[::-1],np.linspace(-12,12,255),np.geomspace(12.2,177,156)]
    y=np.r_[-np.geomspace(12.2,152,121)[::-1],np.linspace(-12,52,396),np.geomspace(52.4,194,113)]
    x,y=np.meshgrid(x,y)
    shell('The ridge',np.stack([x,y,terrace(x,y)],2),sand_light())
    horizon(.89,.326,(-.197,1.,-.016),(.129,.116,.241))
    light('Raking sun','SUN',(-.369,.917,.141),5.52,(1,.467,.217),.049)
    light('Western fill','SUN',(.371,-.152,.816),.313,(.394,.486,1.),.83)
