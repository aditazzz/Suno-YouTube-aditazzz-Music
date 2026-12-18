from craft import *
from sand import Dunes,sky,FIRST_BLUE

def light(name,kind,pos,power,col,size,target=(0,0,0),par=None):
    data=D.lights.new(name,kind);data.energy=power;data.color=col
    if kind=='SUN':data.angle=size
    elif kind=='AREA':data.shape='DISK';data.size=size
    else:data.shadow_soft_size=size
    lamp=obj(name,data,par);lamp.location=pos
    lamp.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return lamp
def edge_only(lamp,root,exclude=()):
    receivers=D.collections.new('Character · reflected rim')
    for o in root.children_recursive:
        if o.type in {'MESH','CURVE','CURVES'} and o.name not in exclude:
            receivers.objects.link(o)
    lamp.light_linking.receiver_collection=receivers
    return lamp

def dawn(child,traveller):
    w=D.worlds.new('Before first light');w.use_nodes=True;scene().world=w
    tc=node(w,'TexCoord');xyz=node(w,'SeparateXYZ');link(w,tc.outputs['Generated'],xyz.inputs[0])
    remap=node(w,'MapRange',From_Min=-.05,From_Max=.35)
    link(w,xyz.outputs['Z'],remap.inputs[0])
    colors=[(0,(.104,.093,.242)),(.16,(.282,.186,.38)),(.31,(.18,.125,.273)),(.59,(.050,.056,.156)),(1,(.017,.019,.082))] if child else FIRST_BLUE
    grad=ramp(w,remap.outputs[0],colors)
    if not child:grad=sky(w,tc.outputs['Generated'],grad)
    path=node(w,'LightPath');mix0=node(w,'MixRGB')
    mix0.inputs[1].default_value=(*((.050,.029,.14) if child else (.118,.179,.383)),1)
    link(w,path.outputs['Is Camera Ray'],mix0.inputs[0]);link(w,grad,mix0.inputs[2])
    link(w,mix0.outputs[0],w.node_tree.nodes.get('Background').inputs[0])
    if child:
        light('Dawn through broken stone','AREA',(.096,.83,.248),9.2,(1,.462,.218),.39,(-.09,-.124,.16))
        light('East · through the fork','AREA',(-.429,.364,.247),3.8,(1,.418,.196),.226,(-.31,-.142,.147))
        edge_only(light('East · amber thread','AREA',(-.561,.014,.234),3.0,(1,.448,.185),.147,(-.36,-.131,.13)),traveller)
        # This strong kicker is for cloth. Transmission through the groom
        # would carry it under her cheek. Let the fork and the soft amber
        # rim pick out the exposed strands and their underlying locks.
        edge_only(light('East · edge of the drift','AREA',(.07,.478,.275),14,(1,.459,.215),.244,(-.071,-.114,.12)),traveller,
                  exclude=('Flax · breathing curls','Honey · curl interiors'))
        light('Open roof','AREA',(-.64,-.60,1.48),13,(.365,.315,1),1.5)
        # Keep the full foreground on the illuminated side of the softbox.
        light('Reflected blush','AREA',(-.46,-1.16,.49),5.94,(1,.565,.48),.95,(-.17,-.35,.12))
        light('Blue hour','SUN',(-1,1,.5),.37,(.456,.318,1),.31)
    else:
        sun=light('First sun','SUN',(-.138,1.,.128),4.81,(1,.473,.228),.065)
        light('Morning · sky','SUN',(.29,-.31,.76),.37,(.377,.546,1),.70)
        edge_only(light('Horizon silk','AREA',(-1.84,1.31,1.864),238,(1,.488,.205),1.064,(0,0,1.23),traveller),traveller)
        edge_only(light('Hair · first light','AREA',(1.25,1.634,1.911),99,(1,.576,.335),1.22,(0,0,1.44),traveller),traveller)
        edge_only(light('Windward','AREA',(.94,-1.92,2.96),48,(.661,.772,1),2.85,(0,0,1.16),traveller),traveller)
        return sun

def camera():
    c=obj('Portrait lens',D.cameras.new('Portrait lens'));scene().camera=c;c.data.clip_start=.032;c.data.clip_end=350
    c.data.dof.use_dof=True;c.data.dof.aperture_blades=9
    return c
def aim(cam,eye,poi,lens,f):
    cam.location=eye;cam.rotation_euler=(Vector(poi)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.dof.focus_distance=float(norm(np.asarray(eye)-poi)[0])
    cam.data.dof.aperture_fstop=f
def rail(cam,f,y):
    if f<CUT:
        u=f/CUT;theta=-.122+.295*u;dist=6.53-.39*u
        high=1.057-.076*u;lens=54;lead=.02;level=.828
    else:
        u=(f-CUT)/(COUNT['A']-CUT);theta=1.931+.441*u;dist=6.04-.21*u
        high=.932+.164*u;lens=54;lead=.442;level=.867
    aim(cam,(dist*np.sin(theta),y-dist*np.cos(theta),high),np.array([0,y+lead,level]),lens,5.7)
