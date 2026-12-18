"""Barn owl, in metres. A swept fan of overlapping primaries, shorter
secondaries and two tiers of coverts. Camera looks into the facial disc.
"""
from stage import *
from planet import attr,add,frac
from crown import PERCH

def plumage(label,tones,barred=False):
    m=mat(label,tones[1],.846,.285)
    bs=shade(m)
    co=attr(m,'vane')
    sep=node(m,'SeparateXYZ');link(m,co,sep.inputs[0])
    s,t,id0=sep.outputs
    mid=op(m,'ABSOLUTE',s,0.)
    # Split feather barbs to either side of a slightly raised shaft.
    striae=node(m,'CombineXYZ')
    link(m,frac(m,s,3.),striae.inputs[0])
    link(m,add(m,frac(m,t,107),frac(m,mid,-4.5)),striae.inputs[1])
    link(m,id0,striae.inputs[2])
    grain=texture(m,striae.outputs[0],.716,2.3)
    rough=texture(m,co,3.5,3.4)
    field=add(m,frac(m,rough,.598),frac(m,grain,.402))
    color=ramp(m,field,[(.259,tones[0]),(.494,tones[1]),(.697,tones[2])])
    if barred:
        phase=add(m,frac(m,t,32.),add(m,frac(m,id0,.144),frac(m,mid,-.73)))
        bands=mapping(m,add(m,op(m,'SINE',phase,0.),frac(m,grain,.66)),.864,1.18,0.,.79)
        color=blend(m,bands,color,(.049,.027,.017,1))
    edge=mapping(m,add(m,t,frac(m,grain,.102)),1.005,1.05,0.,.52)
    shaft=mapping(m,mid,.051,.01,.0,.68)
    color=blend(m,add(m,shaft,edge),color,(*tones[2],1))
    link(m,color,bs.inputs['Base Color'])
    emboss(m,add(m,grain,shaft),.398,.00073)
    return m

def vanes(name,par,mats,lines,widths,normal,material,samples=10,camber=.18):
    # The roots and tips are in the same local frame. Seven points across
    # the vane produce a thin cupped surface with a narrow raised rachis.
    lines=np.asarray(lines);a,b,c=(q[:,None,None] for q in lines.transpose(1,0,2))
    t=np.linspace(0,1,samples)[None,:,None,None]
    s=np.array([-1.,-.62,-.089,0,.089,.62,1.])[None,None,:,None]
    n=unit(np.broadcast_to(normal,(len(lines),3)))[:,None,None,:]
    v=unit(np.cross(b-a+(c-b),n))
    n=unit(np.cross(v,c-a))
    w=np.array(widths)[:,None,None,None]
    P=(1-t)**2*a+2*t*(1-t)*b+t*t*c
    breadth=np.maximum(.016,np.sin(np.pi*t**1.47))**.51
    P=P+w*breadth*(s*v+n*(camber*(1-s*s)+.067*np.exp(-s*s*143)))
    grid0=np.arange(len(lines)*samples*7).reshape(-1,samples,7)[:,:-1,:-1]
    faces=np.stack([grid0,grid0+1,grid0+8,grid0+7],3).reshape(-1,4)
    item=mesh(name,P,faces.tolist(),par=par)
    for m in mats:item.data.materials.append(m)
    item.data.polygons.foreach_set('material_index',np.repeat(material,(samples-1)*6).astype('i'))
    uv=np.concatenate(np.broadcast_arrays(s,t,np.arange(len(lines))[:,None,None,None]*.527),axis=3)
    item.data.attributes.new('vane','FLOAT_VECTOR','POINT').data.foreach_set('vector',uv.astype('f').ravel())
    return item,P

def profile(name,rows,par,m):
    p=catmull(rows,6)
    z,y,w,h=p.T;a=np.linspace(0,TAU,57,endpoint=False)[None,:]
    q=np.stack(np.broadcast_arrays(w[:,None]*np.sin(a),y[:,None]-h[:,None]*np.cos(a),z[:,None]),axis=2)
    return grid(name,q,m,par)
def mottled(label,colors,scale):
    m=mat(label,colors[1],.823,.272)
    co=node(m,'TexCoord').outputs['Object']
    n=texture(m,co,scale,3.76)
    link(m,ramp(m,n,[(.27,colors[0]),(.48,colors[1]),(.65,colors[2])]),shade(m).inputs['Base Color'])
    emboss(m,texture(m,co,719,2.17),.372,.00082)
    return m

class Barn:
    def __init__(self):
        rng=np.random.default_rng(7156)
        self.root=obj('Owl')
        self.body=obj('Keel',None,self.root)
        self.head=obj('Listening',None,self.body)
        self.head.location=(0,-.032,.267)
        cream=[(.311,.213,.14),(.74,.604,.426),(.975,.874,.713)]
        ochre=[(.053,.032,.021),(.238,.139,.065),(.568,.361,.179)]
        smoke=[(.037,.026,.021),(.154,.117,.088),(.41,.365,.282)]
        down=plumage('Speckled down',cream)
        buff=plumage('Tawny scapulars',ochre)
        ash=plumage('Grey down',smoke)
        flight=plumage('Barred remiges',[(.144,.093,.051),(.583,.441,.283),(.903,.77,.556)],True)
        quill=plumage('Barred coverts',ochre,True)
        horn=mat('Horn · bill and toes',(.233,.15,.086),.43)
        talon=mat('Curved nail',(.067,.049,.037),.46)
        chest=mottled('Buff flecked breast',cream,164)
        back=mottled('Dappled mantle',ochre,113)
        mask=mottled('Ivory disc',cream,272)
        # Chest is deepest under the shoulder. Taper the vent into a
        # swept tail and leave room below for both feathered tarsi.
        shape=np.array([(.036,.044,.006,.011),(.056,.032,.032,.035),
              (.093,.014,.053,.055),(.134,.002,.066,.065),
              (.172,-.003,.073,.073),(.195,-.008,.072,.067),
              (.232,-.014,.053,.049),(.253,-.018,.039,.037)])
        profile('Chest and keel',shape,self.body,chest)
        profile('Mantle',[(.057,.078,.014,.015),(.114,.055,.061,.053),(.197,.023,.075,.062),
                (.226,.01,.064,.053),(.257,-.01,.039,.047)],self.body,back)
        # A spotted bib, each feather lapping the one beneath.
        lines=[];width=[];normals=[];dots=[]
        # Stagger the roots over an ellipsoidal breast. Follow the
        # actual profile down towards the vent instead of a flat hem.
        skin=catmull(shape,11)
        def front(z,a,d):
            y,w,h=[np.interp(z,skin[:,0],values) for values in skin[:,1:].T]
            return np.array([(w+d)*np.sin(a),y-(h+d)*np.cos(a),z])
        for i in range(391):
            z=rng.uniform(.063,.239)
            a=rng.uniform(-1.389,1.389)
            curl=rng.uniform(-.081,.081)
            length=rng.uniform(.019,.036)
            n=np.array([np.sin(a),-np.cos(a),0.])
            lines.append([front(z,a,-.004),front(z-length*.61,a+curl*.6,.003),
                          front(z-length*.91,a+curl,.002)])
            width.append(rng.uniform(.0053,.0094));normals.append(n)
            if rng.uniform()<.145:dots.append((front(z-length*.56,a+curl*.57,.0042),n))
        vanes('Bib · lapped feathers',self.body,[down],lines,width,normals,[0]*len(lines),7)
        speckles=[]
        for p,n in dots:speckles.append([p+n*.002+[0,0,.0015],p+n*.003,p+n*.002+[0,0,-.0014]])
        vanes('Breast spots',self.body,[ash],speckles,[.00118]*len(speckles),[n for _,n in dots],[0]*len(speckles),5)
        tail=[]
        for a in np.linspace(-1,1,12):
            tail.append([[.027*a,.064,.114],[.044*a,.139,.066],[.057*a,.194-.017*a*a,.038+.021*a*a]])
        vanes('Short rounded tail',self.body,[flight],tail,[.015]*12,[0,0,1],[0]*12,14)
        # The nape is deep, with a continuous heart-shaped ruff in front.
        profile('Nape',[(-.059,.018,.012,.017),(-.038,.01,.057,.043),(.002,.006,.070,.061),
            (.037,.002,.06,.051),(.054,.003,.038,.039),(.061,.005,.001,.001)],self.head,back)
        a=np.linspace(0,TAU,128,endpoint=False)
        def disc(t,a):
            # Top notch, broad temples, narrow chin, concave eye sockets.
            x=.069*np.sin(a)*(.908+.226*np.cos(a))*t
            z=.059*np.cos(a)*t-.016*np.exp(-18.*np.sin(a)**2)*(np.cos(a)>0)*t-.005
            y=-.061+.012*t*t-.006*np.exp(-(x/.008)**2)+.006*np.exp(-((abs(x)-.024)**2+z*z)/.00026)
            return np.stack(np.broadcast_arrays(x,y,z),-1)
        grid('Heart · facial disc',disc(np.linspace(.001,1.,22)[:,None],a),mask,self.head,rev=True)
        rim=np.linspace(0,TAU,174,endpoint=False)
        ruff=np.stack([disc(.76,rim),disc(.97,rim)-[0,.008,0],disc(rng.uniform(1.01,1.14,len(rim)),rim)+[0,.019,0]],1)
        vanes('Ruff · warm outer ring',self.head,[buff,ash],ruff,[.00298]*len(rim),[0,-1,0],rng.integers(0,2,len(rim)),7)
        strands=[]
        for a in np.linspace(0,TAU,307,endpoint=False):
            line=disc(np.linspace(.29,.976,8),a+.021*np.sin(np.linspace(0,np.pi,8)))
            strands.append(line-[0,.00103,0])
        haircurves('Fine radial facial feathers',np.array(strands),np.linspace(.00033,.00008,8),mask,self.head)
        black=mat('Umber cornea',(.008,.004,.003),.21)
        brow=mat('Facial shading',(.166,.091,.043),.89)
        self.eyes=[]
        for sg in (-1,1):
            socket=sphere('Tear marking',(sg*.022,-.0551,.0005),(.0123,.0043,.0141),brow,self.head)
            socket.rotation_euler.y=.25*sg
            eye=sphere('Glossy dark eye',(sg*.022,-.058,.001),(.00825,.0061,.0097),black,self.head)
            self.eyes.append(eye)
        bill=np.array([[0,-.062,.002],[0,-.068,-.009],[0,-.076,-.017],[0,-.077,-.031]])
        grid('Hooked bill',sweep(bill,[.0058,.0056,.0031,.00023],18),horn,self.head)
        self.toes=[]
        for sg in (-1,1):
            x=.029*sg
            foot=obj('Toe flexors',None,self.root);foot.location=(x,0,0)
            self.toes.append(foot)
            profile('Feathered tarsus',[(.009,0,.006,.008),(.036,.005,.013,.014),(.073,.016,.019,.022),
                      (.111,.023,.021,.022)],foot,mask)
            for j in (-1,0,1,2):
                dx=j*.012 if j!=2 else .006*sg
                y=-.040 if j!=2 else .031
                toe=catmull([[0,0,.026],[dx*.48,y*.36,.008],[dx*.94,y*.86,-.006],[dx,y,-.021]])
                cord('Scaly toe',[toe],horn,.00327,foot,rad=np.linspace(1,.65,len(toe)))
                nail=catmull([toe[-1],[dx,y*1.006,-.026],[dx,y*.91,-.032]])
                cord('Talon',[nail],talon,.00198,foot,rad=np.linspace(1.,.04,len(nail)))
        self.wings=[]
        for sg in (-1,1):
            lines=[];width=[];types=[]
            # Fan the primaries beyond the wrist, use shorter rounded
            # secondaries inboard. Coverts fill the aerodynamic leading edge.
            for row,n in enumerate([23,21,18,15]):
                for i in range(n):
                    u=i/(n-1);j=1.-.207*row
                    span=.483*np.sin(u*1.765)**.831
                    tip=np.array([.039+span,.212-.276*u**2.33,.001-.054*(1-u)-.036*u**7])
                    start=np.array([.033+.166*u,-.019-.022*u,.005+.046*np.sin(u*1.92)])
                    tip=mix(start,tip,j)+[rng.uniform(-.007,.007),rng.uniform(-.005,.005),-.008*row]
                    mid=mix(start,tip,.56)+[.021*u,-.032*(.81-u),.026]
                    lines.append([start,mid,tip]);width.append((.028-.011*u)*(1-.051*row))
                    types.append(0 if row==0 else (1 if row==1 else int(rng.choice([2,3,4,4,4]))))
            o,open0=vanes('Flight · primaries to coverts',self.body,[flight,quill,ash,buff,down],lines,width,[0,0,1],types,14)
            self.wings.append((o,sg,open0))
            # Folded scapulars close over the primaries.
            folded=[]
            for j in range(6):
                for i in range(12):
                    u=i/11;v=j/5
                    x=sg*(.064+.009*np.sin(u*np.pi)-.009*v)
                    root=np.array([x*.81,-.016+.083*u,.224-.087*v])
                    folded.append([root,root+[.023*sg,.022,-.006],root+[.013*sg,.069,-.061+.023*u]])
            vanes('Scapulars',self.body,[buff,ash,quill],folded,[.0093]*len(folded),[sg,0,0],rng.choice([0,0,1,2],len(folded)),8)
        self.fill=light('Sky reflected in the disc','AREA',(.45,-2.17,2.24),13,(1.,.856,.675),.81,PERCH)
        edge_only(self.fill,self.root)
        self.parts=list(self.root.children_recursive)
        self.active=None

    def pose(self,f):
        active=f>=6764
        if active!=self.active:
            for o in self.parts:o.hide_render=not active
            self.fill.hide_render=not active
            self.active=active
        if not active:return
        # A gliding approach, then a braking stroke, feet first. The foot
        # coordinates stop at contact. The mass above continues to settle.
        p=key(f,[(6764,4.1,-.34,.683),(6789,2.189,-.458,.503),
             (6805,1.02,-.421,.268),(6817,.43,-.273,.205),(6825,.151,-.112,.168),
             (6834,0,0,0),(6995,0,0,0)])
        flight=ease(6834,6816,f)
        settle=np.exp(-((f-6838)/5.1)**2)
        body_yaw=-.748*ease(6831,6782,f)-.54
        put(self.root,PERCH+p,rz(body_yaw))
        self.body.location=(0,.011,-.016*(1-flight)-.015*settle+.0016*np.sin(f*.096))
        self.body.rotation_euler=(.105+.472*flight+.069*settle,.098*flight*np.cos(.17*f),-.046*ease(6850,6916,f))
        self.head.rotation_euler=(-.44*flight+.16*ease(6840,6871,f),-.086*ease(6834,6865,f),
                    .149+.328*ease(6834,6851,f)-.56*ease(6861,6884,f)+.415*ease(6921,6949,f))
        for o in self.eyes:o.scale.z=.0102*(1-.96*np.exp(-((f-6859)/1.5)**2))
        for o in self.toes:o.rotation_euler.x=.89*ease(6825,6802,f)
        tucked=ease(6831,6851,f)
        for o,sg,P in self.wings:
            # The carpal joint leads the wingtips in the braking stroke.
            x,y,z=np.moveaxis(P,-1,0)
            u=ease(.09,.49,x)
            flap=.546*np.sin((f-6763)*.296-1.1*u)*ease(6819,6803,f)
            angle=flap+(.701+.129*u)*ease(6808,6823,f)*ease(6844,6829,f)
            spread=np.stack([.041+(x-.041)*np.cos(angle)-z*np.sin(angle),
                     y+.028*flight,(x-.041)*np.sin(angle)+z*np.cos(angle)-.076*u**3+.029*np.sin(3.14*u)],axis=-1)
            # First sweep the wrist back, then fold the primary fan down
            # against the flanks. Keep the shoulder at the same point.
            fold=np.stack([.066+.013*np.sin(x*9.1)-.009*u+.16*z,
                    -.029+.365*x+.347*y,.036-.358*x-.351*y+.251*z],axis=-1)
            w=ease(0.,1.,tucked*(1.19-.19*u))
            v=mix(spread,fold,w[...,None])
            v[...,0]*=sg
            update(o,v+[0,.0,.196-.022*settle])
