from land import *
def orchestra(c):
    gold=emissive('Sung gold',(1,.417,.049),14.)
    honey=emissive('Answer',(1,.604,.116),9.)
    pulse=light('The held note','POINT',(0,0,0),0,(1,.387,.038),.093)
    fire=sphere('Heart light',(0,0,0),(.001,)*3,gold)
    arc=np.linspace(0,1,481)
    chords=[fil('Exhale',len(arc),gold if j%3 else honey,.0072) for j in range(15)]
    waves=[fil('Touching the sand',len(arc),honey if j%2 else gold,.014) for j in range(12)]
    spot=[light('Breath on the sand','POINT',(0,0,0),0,(1,.431,.074),.85) for i in range(9)]
    dust=cloud('Resonance',6912,honey)
    u,spread,z,tag,speed=np.random.default_rng(221).random((5,6912))
    # In world space the sky gets its light along the advancing wave normal.
    world=scene().world
    slot=world.node_tree.nodes.get('Background').inputs[0]
    sky=slot.links[0].from_socket
    dot=node(world,'VectorMath');dot.operation='DISTANCE'
    link(world,node(world,'TexCoord').outputs['Generated'],dot.inputs[0])
    reach=node(world,'MapRange');reach.clamp=True
    link(world,dot.outputs['Value'],reach.inputs[0])
    reach.inputs[3].default_value=1.;reach.inputs[4].default_value=0.
    extra=node(world,'MixRGB');extra.blend_type='ADD'
    link(world,sky,extra.inputs[1]);link(world,reach.outputs[0],extra.inputs[0])
    lightpath=node(world,'LightPath')
    result=node(world,'MixRGB')
    link(world,lightpath.outputs['Is Camera Ray'],result.inputs[0])
    link(world,sky,result.inputs[1]);link(world,extra.outputs[0],result.inputs[2])
    link(world,result.outputs[0],slot)
    def voice(f,heart,swell):
        catch=ease(3138,3163,f)
        flare=ease(3204,3214,f)
        fade=ease(3284,3255,f)
        bright=ease(3214,3267,f)
        scene().view_settings.exposure=.28-2.87*(1.-bright)
        amount=(.144*catch+.224*catch*swell+.853*flare)*fade
        pulse.location=heart+[.052,.035,.004]
        pulse.data.energy=float(amount*(2.05+2.16*swell))
        fire.location=heart;fire.scale=(.056*amount,)*3
        dot.inputs[1].default_value=unit(np.array([-.99,.25,.025]))
        reach.inputs[1].default_value=.019+1.15*bright
        reach.inputs[2].default_value=.11+1.68*bright
        extra.inputs[2].default_value=(6.4*flare*fade,1.65*flare*fade,.272*flare*fade,1.)
        shade(gold).inputs['Emission Strength'].default_value=22.-13*bright
        # A short trembling thread builds at her chest before it can escape.
        for i,o in enumerate(chords):
            j=i-7;a=arc;delay=abs(j)*1.42
            length=.085*catch+ease(3203+delay,3256+delay,f)*24
            dist=length*a
            side=.068*j*dist+(.16+.026*j)*np.sin(dist*1.073+i*.673-.123*f)*np.minimum(1,dist)
            x=heart[0]-.61*dist+.803*side
            y=heart[1]+.803*dist+.609*side-.11*dist**1.46*(i%3)
            q=heart[2]+(.0168*j+.067)*dist+(.226+.019*j)*np.sin(.91*dist-.14*f+i*.336)*np.minimum(1,dist*4)
            q=np.maximum(q,terrace(x,y)+.019)
            p=np.c_[x,y,q]
            strand(o,p,amount*(.47+.34*np.sin(dist*3-.331*f+j))*(1+dist*.23)*np.sin(a*np.pi)**.38)
        for j,o in enumerate(waves):
            theta=-2.27+arc*4.36+j*.018
            rad=(f-3208-3.42*j)*.347
            radius=np.maximum(.002,rad)*(.96+.051*np.cos(theta*4-f*.023)+.053*np.sin(theta*7-j*.18))
            x=np.sin(theta)*radius;y=np.cos(theta)*radius
            p=np.c_[x,y,terrace(x,y)+.024+.031*np.sin(theta*6+f*.067+j)**2]
            amp=ease(0.,2.,rad)*fade*(.33+.11*radius)
            strand(o,p,amp*np.sin(np.pi*arc)**.47*framing_low(c,p))
            if j<9:
                a0=-1.35+.306*j;d=max(0.,(f-3209)*.333)
                x0=np.sin(a0)*d;y0=np.cos(a0)*d
                spot[j].location=(x0,y0,float(terrace(x0,y0))+.33)
                spot[j].data.energy=float(21*fade*ease(0,4,d)*(1+d*.52))
        age=np.clip((f-3206-tag*38)/52,0.,1.)
        d=age*(11+speed*18)
        theta=spread*3.16-1.55
        X=d*np.sin(theta);Y=d*np.cos(theta)
        Z=terrace(X,Y)+.009+age*(1.-age)*(1.3+z**4*8.3)
        dust(np.c_[X,Y,Z],(.0041+.012*u**3)*(1.+d*.104)*fade*np.sin(age*np.pi))
        return dict(heart=heart.tolist(),wave=float(amount),sky=float(bright))
    return voice
def framing_low(c,p):
    from wind import framing
    return framing(c,p,854.)
