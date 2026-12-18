"""Mature plane bark and backlit, palmate leaves. Metres, rest coordinates."""
from stage import *
from planet import attr,drive,frac,add

def plus(m,*xs):
    a=xs[0]
    for b in xs[1:]:a=add(m,a,b)
    return a

def mult(m,*xs):
    a=xs[0]
    for b in xs[1:]:a=frac(m,a,b)
    return a

def vec(m,kind,a,b):
    n=node(m,'VectorMath');n.operation=kind
    link(m,a,n.inputs[0])
    if hasattr(b,'node'):link(m,b,n.inputs[1])
    else:n.inputs[1].default_value=b
    return n.outputs[0]

def age(m,control):
    birth=node(m,'Attribute');birth.attribute_name='birth'
    t=drive(m,0);control.append(t)
    return op(m,'SUBTRACT',t,birth.outputs['Fac'])

def band(m,x,lo,hi,width):
    return mult(m,mapping(m,x,lo-width,lo),mapping(m,x,hi+width,hi))

def bark(control):
    m=mat('Platanus · flaking cream and umber',(.24,.134,.072),.879,.056)
    b=shade(m);b.inputs['Specular IOR Level'].default_value=.234;born=age(m,control)
    rest=attr(m,'rest')
    grain=attr(m,'cambium')
    # Sections run down each limb, so the longitudinal split turns into
    # the bough. Cork flakes break across that grain at several scales.
    twist=node(m,'TexNoise',Scale=3.76,Detail=4.,Roughness=.595,Distortion=.178)
    link(m,rest,twist.inputs['Vector'])
    warp=vec(m,'MULTIPLY',twist.outputs['Color'],(.111,.111,.069))
    grain=vec(m,'ADD',grain,warp)
    plane=vec(m,'ADD',rest,vec(m,'MULTIPLY',warp,(1.76,1.76,1.76)))
    fine=texture(m,grain,31,3)
    dust=texture(m,rest,173,2.7)
    fibre=texture(m,grain,6.54,3.8)
    coarse=texture(m,plane,2.93,4.3)
    flake=texture(m,plane,9.9,3.9)
    field=plus(m,frac(m,.71,coarse),frac(m,.228,flake),frac(m,.062,fine))
    # Pale exposed bark, muted olive-grey islands, and older russet cork.
    colour=ramp(m,field,[(.24,(.073,.034,.016)),(.395,(.127,.065,.029)),
       (.412,(.283,.184,.084)),(.448,(.314,.244,.147)),
       (.458,(.151,.115,.059)),(.512,(.198,.145,.082)),
       (.522,(.421,.325,.214)),(.574,(.532,.403,.252)),
       (.584,(.567,.462,.329)),(.726,(.535,.388,.235))])
    cracked=node(m,'TexVoronoi',Scale=9.13);cracked.feature='DISTANCE_TO_EDGE'
    link(m,grain,cracked.inputs['Vector'])
    gap=mult(m,mapping(m,cracked.outputs['Distance'],.077,.006),mapping(m,flake,.364,.609))
    plates=plus(m,band(m,field,.454,.457,.004),band(m,field,.517,.522,.003),band(m,field,.58,.584,.004))
    fissure=mult(m,mapping(m,fibre,.419,.312),mapping(m,coarse,.69,.36))
    patina=plus(m,frac(m,.44,gap),frac(m,.42,plates),frac(m,.83,fissure))
    colour=blend(m,patina,colour,(.025,.009,.005,1))
    colour=blend(m,mapping(m,fine,.19,.77,.59,1.),(.024,.009,.004,1),colour)
    link(m,colour,b.inputs['Base Color'])
    height=plus(m,frac(m,field,-.92),frac(m,fibre,.89),frac(m,dust,.212),frac(m,fine,.45),frac(m,patina,-.37))
    emboss(m,height,.73,.014)
    # Narrow lines of sap in the longitudinal checks, partly concealed
    # under intact bark. Only the leading edge of growing wood lights up.
    seam=band(m,fibre,.487,.497,.011)
    vein=mult(m,seam,mapping(m,coarse,.442,.612),mapping(m,flake,.248,.537))
    flash=mult(m,mapping(m,born,.112,.008),mapping(m,born,.0,.027))
    energy=plus(m,frac(m,vein,1.92),frac(m,flash,4.28))
    b.inputs['Emission Color'].default_value=(1.,.363,.025,1)
    link(m,energy,b.inputs['Emission Strength'])
    m.cycles.emission_sampling='NONE'
    return m

def blade(tone):
    m=mat('Sycamore · autumn lamina',tone,.712,.086)
    b=shade(m);co=attr(m,'blade')
    xy=node(m,'SeparateXYZ');link(m,co,xy.inputs[0])
    x,y=xy.outputs[:2];y=op(m,'ABSOLUTE',y,0)
    def distance(s,k):
        return op(m,'ABSOLUTE',plus(m,y,frac(m,x,-s),k),0.)
    mid=mapping(m,y,.022,.003)
    for s,k in ((.78,.058),(2.41,.003),(.235,.004)):
        d=distance(s,k)
        mid=op(m,'MAXIMUM',mid,mapping(m,d,.027,.005))
    fleck=texture(m,co,14.11,3.8)
    layer=texture(m,co,4.21,3.45)
    color=blend(m,mapping(m,layer,.241,.727,.39,1.),(.085,.036,.008,1),(*tone,1))
    color=blend(m,frac(m,mid,.52),color,(.926,.546,.122,1))
    link(m,color,b.inputs['Base Color'])
    emboss(m,plus(m,frac(m,mid,.361),fleck),.351,.00115)
    # Two-sided transmission from the sunrise, with veins left opaque.
    thin=node(m,'BsdfTranslucent')
    link(m,blend(m,mapping(m,mid,0.,1.,.98,.31),(.0,.0,.0,1.),color),thin.inputs[0])
    joint=node(m,'AddShader')
    link(m,b.outputs[0],joint.inputs[0]);link(m,thin.outputs[0],joint.inputs[1])
    link(m,joint.outputs[0],m.node_tree.nodes.get('Material Output').inputs['Surface'])
    return m
