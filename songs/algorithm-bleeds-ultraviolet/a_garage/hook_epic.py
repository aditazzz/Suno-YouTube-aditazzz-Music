# Phase 3 look layer for the garage (frame 1a). exec'd at the end of garage_p3.py inside its globals (sc, cam, cd, CAR, D, C, YEL, RED,
# STEEL, BLACK, REDCLOTH, floor, wallm, kx, ky, arg, argv ...). V3's camera, keys and set positions are untouched; this replaces
# materials, light, world and the creeper's geometry (a moulded creeper on swivel casters instead of bevelled boxes), and closes the
# room (ceiling, door header with the roller door rolled up) so the morning light comes in only through the open door.
#   Blender -b <phase3>/car/car_p3.blend -P garage_p3.py -- --stills 104 [--lres 960 --spp 64 --tag _t1]
import bmesh, time
sys.path.insert(0, '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/phase3/look'); import look_p3 as P3
FR = int(arg('--lookfr', '116'))   # the creeper key: the glide's slowest moment (0.2 deg/frame), so the still is not a smear
# ------------------------------------------------------------------ materials (the garage colours stay: racing yellow, deep red; the room neutral)
def principled(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def _mask(nt, scale, lo_t, hi_t, detail=6.0, coords='Object'):
    n_ = P3._noise(nt, scale, detail, 0, 1, coords); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo_t; mr.inputs['From Max'].default_value = hi_t
    nt.links.new(n_, mr.inputs['Value']); return mr.outputs['Result']
def _mixf(nt, f, a_, b_):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; nt.links.new(f, mx.inputs['Factor'])
    for k, v in (('A', a_), ('B', b_)):
        sk = next(i for i in mx.inputs if i.name == k and i.type == 'VALUE')
        if isinstance(v, float): sk.default_value = v
        else: nt.links.new(v, sk)
    return next(o for o in mx.outputs if o.type == 'VALUE')
def _mixc(nt, f, a_, b_):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(f, mx.inputs['Factor'])
    for k, v in (('A', a_), ('B', b_)):
        sk = next(i for i in mx.inputs if i.name == k and i.type == 'RGBA')
        if isinstance(v, tuple): sk.default_value = (*v, 1)
        else: nt.links.new(v, sk)
    return next(o for o in mx.outputs if o.type == 'RGBA')
def pnoise(m, scale, lo, hi, sock='Roughness', detail=6.0):
    nt = m.node_tree; b = principled(m); src = P3._noise(nt, scale, detail, lo, hi)
    nt.links.new(src, b.inputs[sock])
# powder-coated / enamel finishes: a little orange peel and roughness variation so they read as paint on steel, not plastic
for m, r in ((YEL, (0.18, 0.30)), (RED, (0.20, 0.34))):
    b = principled(m); b.inputs['Coat Weight'].default_value = 0.35; b.inputs['Coat Roughness'].default_value = 0.08
    pnoise(m, 60, *r); P3._bump(m.node_tree, b, P3._noise(m.node_tree, 900, 3), 0.025, 0.0004)
_yc = [float(x) for x in arg('--yel', '0.56,0.30,0.0').split(',')]; principled(YEL).inputs['Base Color'].default_value = (*_yc, 1)   # cut2: racing yellow that stays yellow under AgX in the door light (Cut 1 read cream)
pnoise(STEEL, 150, 0.16, 0.30); principled(BLACK).inputs['Roughness'].default_value = 0.72
# floor (round 2): sealed, worn concrete, neutral grey (brushed_concrete_03 desaturated, finer), roughness variation, oil stains, grit, a hairline crack
for l in list(floor.node_tree.links): floor.node_tree.links.remove(l)
for n in list(floor.node_tree.nodes): floor.node_tree.nodes.remove(n)
fnt = floor.node_tree; fo_ = fnt.nodes.new('ShaderNodeOutputMaterial'); fb = fnt.nodes.new('ShaderNodeBsdfPrincipled'); fnt.links.new(fb.outputs[0], fo_.inputs[0])
_d = P3._tex(fnt, P3.ph_tex('brushed_concrete_03', 'diff'), True, 1.6); _rr = P3._tex(fnt, P3.ph_tex('brushed_concrete_03', 'rough'), False, 1.6); _nn = P3._tex(fnt, P3.ph_tex('brushed_concrete_03', 'nor_gl'), False, 1.6)
_hs = fnt.nodes.new('ShaderNodeHueSaturation'); _hs.inputs['Saturation'].default_value = 0.12; _hs.inputs['Value'].default_value = 1.05; fnt.links.new(_d.outputs[0], _hs.inputs['Color'])
_mx = fnt.nodes.new('ShaderNodeMix'); _mx.data_type = 'RGBA'; _mx.blend_type = 'MULTIPLY'; _mx.inputs['Factor'].default_value = 1.0
fnt.links.new(_hs.outputs[0], _mx.inputs['A']); _mx.inputs['B'].default_value = (0.62, 0.63, 0.64, 1)
_mott = _mask(fnt, 0.8, 0.3, 0.7, 5); _base = _mixc(fnt, _mott, next(o for o in _mx.outputs if o.type == 'RGBA'), (0.17, 0.17, 0.17))
oil = _mask(fnt, 1.1, 0.64, 0.70, 7); oil2 = _mask(fnt, 6.0, 0.70, 0.76, 5)
_oilf = fnt.nodes.new('ShaderNodeMath'); _oilf.operation = 'MAXIMUM'; fnt.links.new(oil, _oilf.inputs[0]); fnt.links.new(oil2, _oilf.inputs[1])
vo = fnt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 0.9
_tcf = fnt.nodes.new('ShaderNodeTexCoord'); _dist = fnt.nodes.new('ShaderNodeTexNoise'); _dist.inputs['Scale'].default_value = 3.0; _dist.inputs['Detail'].default_value = 8
fnt.links.new(_tcf.outputs['Object'], _dist.inputs['Vector']); _vm = fnt.nodes.new('ShaderNodeVectorMath'); _vm.operation = 'MULTIPLY_ADD'
fnt.links.new(_dist.outputs['Color'], _vm.inputs[0]); _vm.inputs[1].default_value = (0.08, 0.08, 0.08); fnt.links.new(_tcf.outputs['Object'], _vm.inputs[2]); fnt.links.new(_vm.outputs[0], vo.inputs['Vector'])
_cr = fnt.nodes.new('ShaderNodeMapRange'); _cr.inputs['From Min'].default_value = 0.0035; _cr.inputs['From Max'].default_value = 0.0; fnt.links.new(vo.outputs['Distance'], _cr.inputs['Value'])
_crm = fnt.nodes.new('ShaderNodeMath'); _crm.operation = 'MULTIPLY'; fnt.links.new(_cr.outputs['Result'], _crm.inputs[0]); fnt.links.new(_mask(fnt, 0.5, 0.55, 0.62, 3), _crm.inputs[1])
crack = _crm.outputs[0]
_c2 = _mixc(fnt, _oilf.outputs[0], _base, (0.045, 0.043, 0.040)); _c3 = _mixc(fnt, crack, _c2, (0.03, 0.03, 0.03)); fnt.links.new(_c3, fb.inputs['Base Color'])
_rm = fnt.nodes.new('ShaderNodeMapRange'); _rm.inputs['To Min'].default_value = 0.30; _rm.inputs['To Max'].default_value = 0.80; fnt.links.new(_rr.outputs[0], _rm.inputs['Value'])
_rf = _mixf(fnt, _mask(fnt, 2.0, 0.35, 0.65, 4), _rm.outputs['Result'], 0.45); _rf = _mixf(fnt, _oilf.outputs[0], _rf, 0.14); fnt.links.new(_rf, fb.inputs['Roughness'])
_nm = fnt.nodes.new('ShaderNodeNormalMap'); _nm.inputs['Strength'].default_value = 0.25; fnt.links.new(_nn.outputs[0], _nm.inputs['Color'])
_grit = fnt.nodes.new('ShaderNodeTexVoronoi'); _grit.inputs['Scale'].default_value = 900.0; fnt.links.new(_tcf.outputs['Object'], _grit.inputs['Vector'])
_gh = fnt.nodes.new('ShaderNodeMath'); _gh.operation = 'SUBTRACT'; fnt.links.new(P3._noise(fnt, 160, 2, 0, 0.3), _gh.inputs[0]); fnt.links.new(crack, _gh.inputs[1])
_gh2 = fnt.nodes.new('ShaderNodeMath'); _gh2.operation = 'ADD'; fnt.links.new(_gh.outputs[0], _gh2.inputs[0]); fnt.links.new(_grit.outputs['Distance'], _gh2.inputs[1])
_fbp = fnt.nodes.new('ShaderNodeBump'); _fbp.inputs['Strength'].default_value = 0.12; _fbp.inputs['Distance'].default_value = 0.0008
fnt.links.new(_gh2.outputs[0], _fbp.inputs['Height']); fnt.links.new(_nm.outputs[0], _fbp.inputs['Normal']); fnt.links.new(_fbp.outputs['Normal'], fb.inputs['Normal'])
for n in wallm.node_tree.nodes:
    if n.type == 'MIX' and n.blend_type == 'MULTIPLY': n.inputs['B'].default_value = (0.78, 0.76, 0.72, 1)

# ------------------------------------------------------------------ the room closed: ceiling, door header, roller door rolled up in its housing
def slab(name, lo, hi, m, bev=0.0):
    lo, hi = Vector(lo), Vector(hi); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * (hi.x - lo.x), v.co.y * (hi.y - lo.y), v.co.z * (hi.z - lo.z)))
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); o.location = (lo + hi) / 2; me.materials.append(m); sc.collection.objects.link(o)
    if bev: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bev; bv.segments = 3
    for p in me.polygons: p.use_smooth = False
    return o
DOOR_Y, DOOR_TOP = -4.2, 2.25
slab('ceiling', (-3.0, -4.4, 2.80), (3.4, 3.6, 2.95), wallm)
slab('header', (-3.0, DOOR_Y - 0.2, DOOR_TOP), (3.4, DOOR_Y, 2.80), wallm)
slab('jamb_r', (2.75, DOOR_Y - 0.2, 0.0), (3.4, DOOR_Y, DOOR_TOP), wallm)
slab('jamb_l', (-3.0, DOOR_Y - 0.2, 0.0), (-2.45, DOOR_Y, DOOR_TOP), wallm)
DOORM = P3._ph_material('P3_rollerdoor', 'painted_metal_shutter', (0.55, 0.55, 0.56), 1.0, 0.35, 0.7, 0.5)[0] if P3.ph_tex('painted_metal_shutter', 'diff') else P3.mat_brushed_al('P3_rollerdoor')
bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=5.25, location=(0.15, DOOR_Y + 0.28, DOOR_TOP + 0.22), rotation=(0, math.pi / 2, 0), vertices=48)
C.active_object.name = 'door_roll'; C.active_object.data.materials.append(DOORM)
slab('door_lip', (-2.45, DOOR_Y + 0.02, DOOR_TOP - 0.06), (2.75, DOOR_Y + 0.07, DOOR_TOP), DOORM, 0.008)
# outside: a pale concrete apron and driveway in the sun (what the paint and the floor reflect), the morning sky
OUTM = P3.mat_concrete('P3_apron', (0.36, 0.35, 0.33), 0.35)
slab('apron', (-12, -30, -0.03), (12, DOOR_Y - 0.2, -0.004), OUTM)   # under the floor slab, which runs out to y -8

# ------------------------------------------------------------------ the creeper: a moulded deck on six swivel casters, padded headrest, the red rag on it
for o in [o for o in D.objects if o.name.startswith(('creeper_deck', 'creeper_head', 'creeper_caster'))]: D.objects.remove(o, do_unlink=True)
def ss(a, b, x): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
CA, CB, NSE, RINGS, SEG = 0.235, 0.52, 5.0, 22, 120
bm = bmesh.new(); ctr = bm.verts.new((kx, ky, 0.0)); rings = []
for i in range(1, RINGS + 1):
    u = i / RINGS; ring = []
    for j in range(SEG):
        t = 2 * math.pi * j / SEG; c, s = math.cos(t), math.sin(t)
        x = CA * u * math.copysign(abs(c) ** (2 / NSE), c); y = CB * u * math.copysign(abs(s) ** (2 / NSE), s)
        ring.append(bm.verts.new((kx + x, ky + y, 0.0)))
    rings.append(ring)
for j in range(SEG): bm.faces.new((ctr, rings[0][j], rings[0][(j + 1) % SEG]))
for i in range(RINGS - 1):
    for j in range(SEG): bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % SEG], rings[i][(j + 1) % SEG]))
for v in bm.verts:
    dx, dy = v.co.x - kx, v.co.y - ky; ux = abs(dx) / CA; uy = abs(dy) / CB
    z = 0.090 + 0.016 * ss(0.70, 0.93, ux) * (1 - ss(0.97, 1.0, ux)) - 0.004 * ss(0.15, 0.6, 1 - abs(dy) / CB) * (1 - ss(0.55, 0.9, ux))
    z += 0.010 * ss(0.80, 0.96, uy) * (1 - ss(0.985, 1.0, uy))                      # the moulded ends turn up
    v.co.z = z
dme = D.meshes.new('creeper_deck'); bm.to_mesh(dme); bm.free()
deck = D.objects.new('creeper_deck', dme); sc.collection.objects.link(deck)
for p in dme.polygons: p.use_smooth = True
so_ = deck.modifiers.new('sol', 'SOLIDIFY'); so_.thickness = 0.014; so_.offset = -1; so_.use_rim = True
deck.modifiers.new('sub', 'SUBSURF').levels = 2; deck.modifiers['sub'].render_levels = 2
# round 2 (judge r1): a less saturated moulded red with a roughness map, scuffs and wear, bevelled edges, ribs; bolt heads; vinyl headrest
# with grain, a piped seam and a dip; casters with pressed forks and rubber tyres on hubs
CREEPM = P3._new('P3_creeper_red')[0]; cb_ = principled(CREEPM); _nt = CREEPM.node_tree
scuff = _mask(_nt, 22, 0.66, 0.78, 8)                       # scuffed, dulled patches
wear = _mask(_nt, 3.0, 0.55, 0.75, 4)                         # broad wear where backs and boots go
_col = _mixc(_nt, wear, (0.125, 0.016, 0.015), (0.10, 0.020, 0.018)); _col = _mixc(_nt, scuff, _col, (0.16, 0.06, 0.055))
_nt.links.new(_col, cb_.inputs['Base Color']); cb_.inputs['Specular IOR Level'].default_value = 0.45
_r = _mixf(_nt, scuff, P3._noise(_nt, 35, 6, 0.30, 0.50), 0.72); _r = _mixf(_nt, wear, _r, 0.58); _nt.links.new(_r, cb_.inputs['Roughness'])
_tc = _nt.nodes.new('ShaderNodeTexCoord'); _wv = _nt.nodes.new('ShaderNodeTexWave'); _wv.wave_type = 'BANDS'; _wv.bands_direction = 'X'
_wv.inputs['Scale'].default_value = 26.0; _wv.wave_profile = 'SIN'; _nt.links.new(_tc.outputs['Object'], _wv.inputs['Vector'])
_ad = _nt.nodes.new('ShaderNodeMath'); _ad.operation = 'ADD'; _nt.links.new(_wv.outputs['Fac'], _ad.inputs[0]); _nt.links.new(P3._noise(_nt, 1400, 2, 0, 0.3), _ad.inputs[1])
_ad2 = _nt.nodes.new('ShaderNodeMath'); _ad2.operation = 'ADD'; _nt.links.new(_ad.outputs[0], _ad2.inputs[0]); _nt.links.new(P3._noise(_nt, 300, 3, 0, 0.5), _ad2.inputs[1])
_bp = P3._bump(_nt, cb_, _ad2.outputs[0], 0.14, 0.0006)
_bv = _nt.nodes.new('ShaderNodeBevel'); _bv.inputs['Radius'].default_value = 0.004; _bv.samples = 8; _nt.links.new(_bv.outputs['Normal'], _bp.inputs['Normal'])   # moulded edges catch light
dme.materials.append(CREEPM)
def deck_z(x, y):
    dx, dy = x - kx, y - ky; ux = abs(dx) / CA; uy = abs(dy) / CB
    return 0.090 + 0.016 * ss(0.70, 0.93, ux) * (1 - ss(0.97, 1.0, ux)) - 0.004 * ss(0.15, 0.6, 1 - abs(dy) / CB) * (1 - ss(0.55, 0.9, ux)) + 0.010 * ss(0.80, 0.96, uy) * (1 - ss(0.985, 1.0, uy))
ZINC = P3.mat_brushed_al('P3_zinc', (0.16, 0.16, 0.17), 0.62, 0.15)   # round 3: dull zinc, low specular
def bolt(x, y, z, r=0.0032):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z - r * 0.55), segments=20, ring_count=10); o = C.active_object
    o.scale = (1, 1, 0.42); o.data.materials.append(ZINC)
    for p_ in o.data.polygons: p_.use_smooth = True
import random as _rndm; _rnd0 = _rndm.Random(9)
for dx in (-0.17, 0.17):
    for dy in (-0.40, 0.0, 0.40):
        for ox in (-0.014, 0.014):
            for oy in (-0.014, 0.014): bolt(kx + dx + ox, ky + dy + oy, deck_z(kx + dx + ox, ky + dy + oy))   # the caster plate's four through-bolts
# headrest: subdivided pad with a dip in the middle, vinyl grain, a piped seam round its top edge
HX, HY_, HZ, HC = 0.15, 0.075, 0.018, Vector((kx, ky - 0.40, 0.112))
HZ = 0.024; HC = Vector((kx, ky - 0.40, deck_z(kx, ky - 0.40) + HZ * 0.92))
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
def _se(c, e): return math.copysign(abs(c) ** e, c)
for v in bm.verts:
    x, y, z = v.co; zz = _se(z, 0.55)
    v.co = Vector((_se(x, 0.30) * HX, _se(y, 0.30) * HY_, zz * HZ))
    if v.co.z > 0: v.co.z -= 0.015 * math.exp(-(v.co.x / 0.075) ** 2) * max(0.0, 1 - (v.co.y / HY_) ** 2) * (v.co.z / HZ)   # the head's dip
    if v.co.z < 0: v.co.z *= 0.75   # sits flat on the deck
hme = D.meshes.new('creeper_headrest'); bm.to_mesh(hme); bm.free(); hr = D.objects.new('creeper_headrest', hme); sc.collection.objects.link(hr); hr.location = HC
for p in hme.polygons: p.use_smooth = True
VINYL = P3._ph_material('P3_vinyl', 'fabric_leather_02', (0.034, 0.032, 0.033), 9.0, 0.38, 0.60, 0.8)[0]
hme.materials.append(VINYL)
cu_ = D.curves.new('seam', 'CURVE'); cu_.dimensions = '3D'; sp_ = cu_.splines.new('POLY'); pts_ = []
for j in range(80):
    t = 2 * math.pi * j / 80; c, s_ = math.cos(t), math.sin(t)
    pts_.append((math.copysign(abs(c) ** 0.30, c) * (HX + 0.0008), math.copysign(abs(s_) ** 0.30, s_) * (HY_ + 0.0008), 0.0))   # piping at the waist
sp_.points.add(len(pts_) - 1)
for pt, q in zip(sp_.points, pts_): pt.co = (*q, 1)
sp_.use_cyclic_u = True; cu_.bevel_depth = 0.0026; cu_.bevel_resolution = 3
seam = D.objects.new('creeper_seam', cu_); sc.collection.objects.link(seam); seam.location = HC; cu_.materials.append(VINYL)
# casters: a swivel plate, a pressed U fork (rounded plates + crown), a black rubber tyre (torus) on a grey hub, an axle nut
RUB = P3._new('P3_rubber')[0]; _pr = principled(RUB); _pr.inputs['Base Color'].default_value = (0.020, 0.020, 0.021, 1)
RUB.node_tree.links.new(P3._noise(RUB.node_tree, 400, 4, 0.62, 0.85), _pr.inputs['Roughness'])
HUB = P3._new('P3_hub')[0]; principled(HUB).inputs['Base Color'].default_value = (0.20, 0.20, 0.21, 1); principled(HUB).inputs['Roughness'].default_value = 0.4
def rounded(loc, size, rot_z, mat, bev):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = C.active_object; o.scale = size; o.rotation_euler = (0, 0, rot_z); bpy.ops.object.transform_apply(scale=True)
    b_ = o.modifiers.new('b', 'BEVEL'); b_.width = bev; b_.segments = 3; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def caster(x, y, yaw):
    base = Vector((x, y, 0)); zt = deck_z(x, y) - 0.014
    bpy.ops.mesh.primitive_cylinder_add(radius=0.026, depth=0.004, location=base + Vector((0, 0, zt - 0.002)), vertices=40); o = C.active_object; o.data.materials.append(ZINC)
    o.modifiers.new('b', 'BEVEL').width = 0.0012
    bpy.ops.mesh.primitive_cylinder_add(radius=0.010, depth=0.008, location=base + Vector((0, 0, zt - 0.008)), vertices=24); C.active_object.data.materials.append(ZINC)
    R = Matrix.Rotation(yaw, 3, 'Z'); off = R @ Vector((0, 0.010, 0))
    rounded(base + off + R @ Vector((0, 0, zt - 0.013)), (0.034, 0.030, 0.003), yaw, ZINC, 0.0012)                       # fork crown
    for sx in (-1, 1): rounded(base + off + R @ Vector((sx * 0.0145, 0.006, (zt - 0.013 + 0.020) / 2)), (0.0022, 0.015, zt - 0.033), yaw, ZINC, 0.0010)   # narrow pressed legs down to the axle
    wc = base + off + R @ Vector((0, 0.008, 0.026))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.019, minor_radius=0.0075, major_segments=48, minor_segments=16, location=wc, rotation=(0, math.pi / 2, yaw)); t_ = C.active_object
    t_.scale = (1, 1, 1.25); t_.data.materials.append(RUB)
    for p in t_.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0135, depth=0.017, location=wc, rotation=(0, math.pi / 2, yaw), vertices=32); h_ = C.active_object; h_.data.materials.append(HUB)
    h_.modifiers.new('b', 'BEVEL').width = 0.0015
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0035, depth=0.033, location=wc, rotation=(0, math.pi / 2, yaw), vertices=6); C.active_object.data.materials.append(ZINC)
import random as _rnd; _rnd.seed(4)
for dx in (-0.17, 0.17):
    for dy in (-0.40, 0.0, 0.40): caster(kx + dx, ky + dy, _rnd.uniform(-0.9, 0.9))
# the rag lies ON the deck: shrink-wrapped down onto it, then a soft crumple
rag.location.z = 0.13
rag.modifiers['wrinkle'].strength = 0.016; rag.modifiers['wrinkle'].texture.noise_scale = 0.07
sm_ = rag.modifiers.new('soft', 'SMOOTH'); sm_.iterations = 4; rag.modifiers.move(rag.modifiers.find('soft'), rag.modifiers.find('wrinkle') + 1)
for n in REDCLOTH.node_tree.nodes:
    if n.type == 'MIX' and n.blend_type == 'MULTIPLY': n.inputs['B'].default_value = (0.13, 0.020, 0.018, 1)   # a duller red cotton shop towel
_rb = principled(REDCLOTH)
for l in list(_rb.inputs['Roughness'].links): REDCLOTH.node_tree.links.remove(l)
_rb.inputs['Roughness'].default_value = 0.95; _rnt = REDCLOTH.node_tree
for n in _rnt.nodes:
    if n.type == 'MAPPING': n.inputs['Scale'].default_value = (9.0,) * 3          # cotton weave scale
    if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value = 0.9
_bcl = _rb.inputs['Base Color'].links[0].from_socket; _sm = _mask(_rnt, 7.0, 0.62, 0.72, 6)
_rnt.links.new(_mixc(_rnt, _sm, _bcl, (0.028, 0.020, 0.016)), _rb.inputs['Base Color'])   # an oil smudge
_rb.inputs['Specular IOR Level'].default_value = 0.15; _rb.inputs['Sheen Weight'].default_value = 0.3; _rb.inputs['Sheen Tint'].default_value = (0.6, 0.05, 0.05, 1)
sw = rag.modifiers.new('onto', 'SHRINKWRAP'); sw.target = deck; sw.wrap_method = 'PROJECT'; sw.use_project_z = True; sw.use_negative_direction = True; sw.use_positive_direction = False; sw.offset = 0.004
bpy.ops.object.select_all(action='DESELECT')
rag.modifiers.move(rag.modifiers.find('onto'), 0)

# ------------------------------------------------------------------ light: morning sun through the open door (warm, low, from behind the camera), sky through the
# opening (near-neutral, keeps the paint true), a faint cool tube overhead, the work light off. Nothing else.
D.objects['door_fill'].data.energy = 0.0; D.objects['worklight'].data.energy = 0.0
D.objects['overhead'].location.z = 2.76   # under the new ceiling
ov = D.objects['overhead'].data; ov.energy = float(arg('--tube', '0')); ov.color = (0.93, 0.96, 1.0)
sun = D.objects['sun']; sun.data.energy = float(arg('--sun', '9.0')); sun.data.color = (1.0, 0.86, 0.70); sun.data.angle = math.radians(0.6)
el, az = math.radians(float(arg('--sunel', '19'))), math.radians(float(arg('--sunaz', '28')))   # cut2: a lower sun from the door's left: it rakes the back wall and casts long shadows (Cut 1: 27 / -14, front light)
dirv = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el)))   # light travels into the garage (+y) and down
sun.rotation_mode = 'QUATERNION'; sun.rotation_quaternion = dirv.to_track_quat('-Z', 'Y')
# the sky through the opening: a portal so Cycles samples it well (the open door is the room's main light source)
pl = D.lights.new('door_portal', 'AREA'); pl.shape = 'RECTANGLE'; pl.size = 5.2; pl.size_y = DOOR_TOP; pl.cycles.is_portal = True
plo = D.objects.new('door_portal', pl); sc.collection.objects.link(plo); plo.location = (0.15, DOOR_Y - 0.1, DOOR_TOP / 2); plo.rotation_euler = (math.radians(90), 0, 0)   # emits into the room (+y)
# the morning sky: Blender's physical sky (sun disc off: the sun lamp is the sun), so the sky through the door has a real horizon and gradient
w = D.worlds.new('P3_morning'); sc.world = w; w.use_nodes = True; wnt = w.node_tree; wbg = wnt.nodes['Background']
sky = wnt.nodes.new('ShaderNodeTexSky')
for t in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING', 'HOSEK_WILKIE'):
    try: sky.sky_type = t; break
    except Exception: pass
for k, v in (('sun_disc', False), ('sun_elevation', el), ('sun_rotation', math.pi / 2 + az), ('altitude', 200.0), ('air_density', 1.0), ('aerosol_density', 1.6), ('dust_density', 1.6), ('ozone_density', 1.0)):
    try: setattr(sky, k, v)
    except Exception as ex: print('[1a] sky', k, ex)
wnt.links.new(sky.outputs['Color'], wbg.inputs['Color']); wbg.inputs['Strength'].default_value = float(arg('--sky', '0.35'))
print('[1a] sky type', sky.sky_type, flush=True)

# round 2: morning, not night. A large warm daylight key through the door onto the floor and creeper (light-linked to skip the car, so
# the paint stays violet) whose floor bounce fills under the car; a near-neutral soft fill on the car only, from the door side.
def _anc(o):
    r = []
    while o.parent: o = o.parent; r.append(o.name)
    return r
car_objs = [o for o in D.objects if o.type == 'MESH' and 'CAR_ROOT' in _anc(o)]
ex_c = D.collections.new('P3_link_car_excl'); in_c = D.collections.new('P3_link_car_only')
for o in car_objs: ex_c.objects.link(o); in_c.objects.link(o)
for co in ex_c.collection_objects: co.light_linking.link_state = 'EXCLUDE'
for co in in_c.collection_objects: co.light_linking.link_state = 'INCLUDE'
def area_light(name, size, size_y, energy, loc, target, color):
    l_ = D.lights.new(name, 'AREA'); l_.shape = 'RECTANGLE'; l_.size = size; l_.size_y = size_y; l_.energy = energy; l_.color = color
    o_ = D.objects.new(name, l_); sc.collection.objects.link(o_); o_.location = loc
    o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y'); return o_
key = area_light('P3_door_key', 1.4, 0.5, float(arg('--key', '420')), (2.2, DOOR_Y + 0.3, 0.75), (1.3, -0.4, 0.0), (1.0, 0.86, 0.70))   # round 3: one warm, low key from the door: a gradient and contact shadows
key.visible_camera = False; key.light_linking.receiver_collection = ex_c
cfill = area_light('P3_car_fill', 2.4, 1.0, float(arg('--carfill', '26')), (2.6, -1.6, 1.0), (0.6, 0.6, 0.45), (0.72, 0.82, 1.0))
cfill.visible_camera = False; cfill.light_linking.receiver_collection = in_c
bnc = area_light('P3_floor_bounce', 1.6, 0.25, float(arg('--bounce', '8')), (1.0, -0.4, 0.03), (-0.5, -0.4, 0.10), (1.0, 0.90, 0.80))
bnc.visible_camera = False; bnc.visible_glossy = False   # the sunlit floor's bounce reaching under the car
sill = area_light('P3_sill_strip', 3.2, 0.10, float(arg('--sill', '22')), (float(arg('--sillx', '2.45')), float(arg('--silly', '1.5')), float(arg('--sillz', '0.26'))), (0.99, float(arg('--silly', '1.5')), float(arg('--sillz', '0.26'))), (0.96, 0.97, 1.0))
sill.visible_camera = False; sill.visible_diffuse = False; sill.data.size_y = float(arg('--sillw', '0.10')); sill.light_linking.receiver_collection = in_c   # one long soft highlight along the sill
# cut2: the glide ends on the car's side glass (200-240), which the 2D phone glass then takes over. That glass mirrored the bare ceiling
# corner: near-black and empty (the viewer). The garage's overhead strip fixture, high on the right where the tilted glass mirrors it,
# now lights the car only: a long cool streak in the glass and along the roof line, the way a studio strip reads on a car.
if float(arg('--winstrip', '40')) > 0:
    wst = area_light('C2_window_strip', float(arg('--wsl', '2.6')), 0.09, float(arg('--winstrip', '40')), (float(arg('--wsx', '2.6')), float(arg('--wsy', '0.4')), float(arg('--wsz', '2.62'))), (0.75, 0.2, 1.05), (0.93, 0.96, 1.0))
    wst.visible_camera = False; wst.visible_diffuse = False; wst.light_linking.receiver_collection = in_c
# stains and grit under the car: a box empty over the car's footprint drives a heavier oil/grit mask there
import mathutils as _mu
_mn = _mu.Vector((1e9, 1e9, 0)); _mx_ = _mu.Vector((-1e9, -1e9, 0))
for o in car_objs:
    for c_ in o.bound_box:
        w_ = o.matrix_world @ _mu.Vector(c_); _mn.x = min(_mn.x, w_.x); _mn.y = min(_mn.y, w_.y); _mx_.x = max(_mx_.x, w_.x); _mx_.y = max(_mx_.y, w_.y)
cbox = D.objects.new('P3_carbox', None); sc.collection.objects.link(cbox); cbox.location = ((_mn.x + _mx_.x) / 2, (_mn.y + _mx_.y) / 2, 0); cbox.scale = ((_mx_.x - _mn.x) / 2, (_mx_.y - _mn.y) / 2, 1)
_ct = fnt.nodes.new('ShaderNodeTexCoord'); _ct.object = cbox
_cv = fnt.nodes.new('ShaderNodeVectorMath'); _cv.operation = 'MULTIPLY'; _cv.inputs[1].default_value = (1, 1, 0); fnt.links.new(_ct.outputs['Object'], _cv.inputs[0])
_cl = fnt.nodes.new('ShaderNodeVectorMath'); _cl.operation = 'LENGTH'; fnt.links.new(_cv.outputs[0], _cl.inputs[0])
_cm = fnt.nodes.new('ShaderNodeMapRange'); _cm.inputs['From Min'].default_value = 1.45; _cm.inputs['From Max'].default_value = 0.75; fnt.links.new(_cl.outputs['Value'], _cm.inputs['Value'])
_cs = fnt.nodes.new('ShaderNodeMath'); _cs.operation = 'MULTIPLY'; fnt.links.new(_cm.outputs['Result'], _cs.inputs[0]); fnt.links.new(_mask(fnt, 3.5, 0.46, 0.60, 6), _cs.inputs[1])
_cmax = fnt.nodes.new('ShaderNodeMath'); _cmax.operation = 'MAXIMUM'
for l_ in [l_ for l_ in fnt.links if l_.from_socket == _oilf.outputs[0]]:
    t_ = l_.to_socket; fnt.links.remove(l_); fnt.links.new(_cmax.outputs[0], t_)
fnt.links.new(_oilf.outputs[0], _cmax.inputs[0]); fnt.links.new(_cs.outputs[0], _cmax.inputs[1])
_fbp.inputs['Strength'].default_value = 0.20
sun.light_linking.receiver_collection = ex_c if '--sunoncar' not in argv else None   # the warm sun off the paint: keeps the Ultraviolet deep
print('[1a] carbox', tuple(round(v, 2) for v in _mn), tuple(round(v, 2) for v in _mx_), flush=True)
print('[1a] car meshes linked', len(car_objs), flush=True)

exec(open(os.path.join(HERE, 'jack_c1.py')).read())   # cut1: a real trolley jack
# ------------------------------------------------------------------ render
sc.frame_set(FR)
P3.cycles(sc, spp=int(arg('--spp', '256')), res=(1920, 1080), mblur=True, shutter=0.5, noise=float(arg('--noise', '0.015')))
P3.grade(sc, exposure=float(arg('--exp', '0.25')))
cd.dof.aperture_fstop = float(arg('--fstop', '2.0'))
# cut2: the opening photograph has enough depth of field to read all three colours (f/4.5), opening to Cut 1's f/2 by the jack (f75)
_fs1 = float(arg('--fstop', '2.0')); _fs0 = float(arg('--fstop0', '4.5'))
for _f in range(0, 241, 1):
    _u = min(1.0, max(0.0, (_f - 40) / 35.0)); _u = _u * _u * (3 - 2 * _u); cd.dof.aperture_fstop = _fs0 + (_fs1 - _fs0) * _u; cd.dof.keyframe_insert('aperture_fstop', frame=_f)
if '--cpu' in argv:
    sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(arg('--threads', '6'))
if arg('--lres'): sc.render.resolution_x, sc.render.resolution_y = int(arg('--lres')), int(arg('--lres')) * 9 // 16
probe = P3.door_probe(sc, cam)
if probe:
    s_ = sc.render.resolution_x / 1920.0; P3.write_probe(os.path.join(HERE, 'probe_1a%s.json' % arg('--tag', '')), FR, probe)
print('[1a] probe', probe, flush=True)
if '--lsobj' in argv:
    for o in D.objects:
        r = o
        while r.parent: r = r.parent
        if r.name != 'CAR_ROOT' or o.type == 'LIGHT': print('[1a] OBJ', o.name, o.type, tuple(round(d, 2) for d in o.dimensions), tuple(round(v, 2) for v in o.matrix_world.translation), 'hide', o.hide_render, flush=True)
    print('[1a] engine', sc.render.engine, 'world', sc.world.name, flush=True)

# ================================================================== EPIC PASS (epic_open, Dec 13 2026): Astra's opening, frames 0-150
# --shot open   0-136  one take: the low wide (0-72), the fast push into the headlamp glass (72-112), the wink (117-136)
# --shot mp     137-140 macro: Ultraviolet paint      --shot my 141-145 macro: yellow caliper      --shot mr 146-150 macro: red jack
# --shot old    151-240 Cut 2's own move and look, untouched, except that the jack handle is not seen by the camera (the red blur bar)
# Each shot is its own Blender run and keys only its own camera (one frame of run-in/out), so motion blur never smears across a cut.
SHOT = arg('--shot')
def _v(k, d): return Vector([float(x) for x in arg(k, d).split(',')])
def _sm(a, b, x): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def _hit(origin, target):
    C.view_layer.update(); dg = C.evaluated_depsgraph_get(); d = (Vector(target) - Vector(origin)).normalized()
    ok, loc, nor, idx, ob, mw = sc.ray_cast(dg, Vector(origin), d)
    if not ok: raise RuntimeError('epic: ray from %s to %s hits nothing' % (tuple(origin), tuple(target)))
    if nor.dot(d) > 0: nor = -nor
    return loc.copy(), nor.normalized(), ob.name
def _orient(o, aim, axis):
    """-Z along aim, the strip's long side (local X) along axis (made perpendicular to aim)"""
    z = -Vector(aim).normalized(); x = Vector(axis) - Vector(axis).dot(z) * z
    if x.length < 1e-5: x = z.orthogonal()
    x.normalize(); y = z.cross(x); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
def strip(name, length, width, energy, color=(1.0, 1.0, 1.0)):
    o = area_light(name, length, width, energy, (0, 0, 5), (0, 0, 0), color); o.visible_camera = False; o.visible_diffuse = False
    o.light_linking.receiver_collection = in_c; return o
def mirror_pose(campos, target, dist, swing=0.0, swing_axis=None):
    """where a light must sit for its mirror image to appear at the car surface point the camera sees toward target"""
    loc, nor, obn = _hit(campos, target); i = (loc - Vector(campos)).normalized(); r = i - 2 * i.dot(nor) * nor
    if swing and swing_axis is not None: r = Matrix.Rotation(swing, 3, Vector(swing_axis).normalized()) @ r
    return loc + r * dist, loc, nor, r, obn
def _keycam(frames, posef):
    for idb in (cam, cd):
        if idb.animation_data: idb.animation_data_clear()
    C.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    for fr in frames:
        p, g, lens, fstop, focus = posef(fr); f_ = (g - p).normalized(); r_ = f_.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f_)
        cam.location = p; cam.rotation_mode = 'QUATERNION'; q_ = Matrix((r_, u_, -f_)).transposed().to_quaternion()
        if _keycam.prev is not None and _keycam.prev.dot(q_) < 0: q_.negate()
        _keycam.prev = q_.copy(); cam.rotation_quaternion = q_
        cd.lens = lens; cd.dof.focus_distance = focus if focus else (g - p).length; cd.dof.aperture_fstop = fstop
        cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_quaternion', frame=fr); cd.keyframe_insert('lens', frame=fr)
        cd.dof.keyframe_insert('focus_distance', frame=fr); cd.dof.keyframe_insert('aperture_fstop', frame=fr)
_keycam.prev = None
def _lamp_centre():
    o = D.objects['headlight_L']; ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
    c = Vector([(min(w[i] for w in ws) + max(w[i] for w in ws)) / 2 for i in range(3)])
    loc, nor, obn = _hit(c + Vector((0.05, -0.45, 0.8)), c); print('[epic] lamp probe hit', obn, flush=True); return loc, nor
if SHOT == 'old':
    for n_ in ('jack_handle', 'jack_grip'): D.objects[n_].visible_camera = False
    print('[epic] old look, jack handle hidden from the camera', flush=True)
elif SHOT:
    LC, LN = _lamp_centre(); print('[epic] lamp centre', tuple(round(v, 3) for v in LC), 'normal', tuple(round(v, 3) for v in LN), flush=True)
    # ---- three small assembly overlaps the collision check found in props this opening now shows up close (new shots only; Cut 2's move untouched):
    # the jack's caster forks were solid blocks around their wheels (now two side plates each), the handle tube ran on inside the rubber grip
    # (now it ends where the grip starts), and the work light's pole ran 2 cm into its head (now it stops at the head)
    for s_, x_ in (('L', jx - 0.10), ('R', jx + 0.10)):
        D.objects.remove(D.objects['jack_fork' + s_], do_unlink=True); cxf = x_ + (0.06 if x_ > jx else -0.06)
        for t_, x0_ in (('a', cxf - 0.0205), ('b', cxf + 0.0165)):
            _plate('jack_fork' + s_ + t_, x0_, 0.004, [(Y1 - 0.10, 0.028), (Y1 - 0.04, 0.028), (Y1 - 0.05, 0.066), (Y1 - 0.09, 0.066)], ZINC, 0.001)
        _plate('jack_forktop' + s_, cxf - 0.0205, 0.041, [(Y1 - 0.09, 0.0655), (Y1 - 0.05, 0.0655), (Y1 - 0.05, 0.0695), (Y1 - 0.09, 0.0695)], ZINC, 0.001)
    # the handle stands more upright in the new shots (from the low door camera its old lean ran visually into the bumper corner)
    _ha = math.radians(float(arg('--hlean', '22'))); HD2 = Vector((0, math.sin(_ha), math.cos(_ha))); HE2 = HS + HD2 * 0.98
    for n_ in ('jack_socket', 'jack_handle', 'jack_grip'): D.objects.remove(D.objects[n_], do_unlink=True)
    _cyl('jack_socket', HS - HD2 * 0.03, HS + HD2 * 0.11, 0.024, RED, 24, 0.002)
    _cyl('jack_handle', HS + HD2 * 0.10, HE2 - HD2 * 0.1605, 0.0145, RED, 20)
    _cyl('jack_grip', HE2 - HD2 * 0.16, HE2 + HD2 * 0.004, 0.0185, GRIP, 20, 0.002)
    _wp = D.objects['worklight_pole']; _wp.scale.z = 1.178 / 1.2; _wp.location.z = 0.589
    # ---- the room: the wall flagged darker (Astra), the chest a deeper racing yellow in the raking sun
    wk = float(arg('--wallk', '0.42'))
    for n in wallm.node_tree.nodes:
        if n.type == 'MIX' and n.blend_type == 'MULTIPLY': n.inputs['B'].default_value = (0.78 * wk, 0.76 * wk, 0.72 * wk, 1)
    _yb = principled(YEL); _yb.inputs['Coat Weight'].default_value = float(arg('--ycoat', '0.12')); _yb.inputs['Specular IOR Level'].default_value = float(arg('--yspec', '0.3'))
    # ---- the open door as the car sees it: the morning sky and the sunlit drive, mirrored in the paint and the lamp glass (car only, no diffuse)
    dc = float(arg('--dcard', '300'))
    if dc > 0:
        for nm_, sz_, zc_, en_, col_ in (('E_door_sky', 1.25, 1.60, dc, (0.86, 0.92, 1.0)), ('E_door_ground', 0.90, 0.47, dc * float(arg('--dgr', '0.3')), (1.0, 0.90, 0.78))):
            o_ = area_light(nm_, 5.2, sz_, en_, (0.15, DOOR_Y - 0.15, zc_), (0.15, 0.0, zc_), col_); o_.visible_camera = False; o_.visible_diffuse = False
            o_.light_linking.receiver_collection = in_c
            if SHOT == 'open':
                for fr in range(-1, 139):
                    o_.data.energy = en_ * (1 - (1 - float(arg('--dclose', '0.4'))) * _sm(76, 108, fr)); o_.data.keyframe_insert('energy', frame=fr)
    if SHOT == 'open':
        A = _v('--A', '-0.2,-3.75,0.22'); LA = _v('--LA', '1.25,-2.05,0.50'); B = _v('--B', '0.83,-2.02,1.00'); LB = _v('--LB', '%f,%f,%f' % tuple(LC))
        CT = _v('--CT', '0.25,-2.95,0.62'); lensA = float(arg('--lensA', '26')); lensB = float(arg('--lensB', '45'))
        W72 = float(arg('--w72', '0.10')); T0, T1 = 72, int(arg('--land', '112')); DR = float(arg('--drift', '0.035'))
        def w_of(f):
            if f <= T0: return W72 * (max(0.0, f) / T0) ** 1.5
            u = (f - T0) / (T1 - T0); m0 = 1.5 * W72 / T0 * (T1 - T0) / (1 - W72)
            if u <= 1: return W72 + (1 - W72) * (m0 * (u ** 3 - 2 * u * u + u) + (-2 * u ** 3 + 3 * u * u) + DR * (u ** 3 - u * u))
            return 1 + (1 - W72) * DR * (u - 1)
        def pose_open(f):
            w = w_of(f); t = min(1.0, w); p = A * (1 - t) ** 2 + CT * 2 * t * (1 - t) + B * t * t
            if w > 1: p = B + (LB - B) * (w - 1)                      # the drift after landing: still easing toward the glass
            g = LA + (LB - LA) * _sm(0.0, 0.62, w); lens = lensA + (lensB - lensA) * _sm(0.05, 1.0, w)
            fstop = 5.6 + (float(arg('--fB', '4.0')) - 5.6) * _sm(0.2, 1.0, w)
            focus = (LC - p).length - 0.02                                # the lamp is the subject from frame 0
            return p, g, lens, fstop, focus
        _keycam(range(-1, 139), pose_open)
        # ---- the long white reflection on the paint (0-72): a strip softbox mirrored in the fender crown as the first frame sees it
        p0 = pose_open(0)[0]
        stl = strip('E_paint_strip', float(arg('--psl', '3.2')), float(arg('--psw', '0.07')), float(arg('--pse', '30')))
        tg = _v('--pst', '0.80,-1.35,0.74')
        pos, loc, nor, r, obn = mirror_pose(p0, tg, float(arg('--psd', '2.6'))); stl.location = pos; _orient(stl, loc - pos, _v('--psa', '0.15,1,0.05'))
        for fr in range(-1, 139):                                     # gone before the lamp fills the frame: the wink's two bars are the only lights in the glass
            stl.data.energy = float(arg('--pse', '30')) * (1 - _sm(76, 102, fr)); stl.data.keyframe_insert('energy', frame=fr)
        print('[epic] paint strip on', obn, tuple(round(v, 2) for v in loc), 'light at', tuple(round(v, 2) for v in pos), flush=True)
        # ---- the wink (117-137): two narrow bars whose mirror images slip across the lamp glass on the two laughs (4.08 s, 4.24 s)
        _pl = D.objects['Lamp projector lens L']; _pw = [_pl.matrix_world @ Vector(c_) for c_ in _pl.bound_box]; PC = sum(_pw, Vector((0, 0, 0))) / 8
        pw = pose_open(126)[0]; base, loc, nor, r0, obn = mirror_pose(pw, PC, 1.0); print('[epic] wink on', obn, tuple(round(v, 3) for v in loc), flush=True)   # the glass over the pupil
        ax = _v('--wax', '0.2,1,0.3'); ax = (ax - ax.dot(r0) * r0).normalized(); sw = r0.cross(ax).normalized()   # bars lie along ax, sweep around ax
        WD = float(arg('--wd', '1.4')); TH = math.radians(float(arg('--wth', '70'))); WE = float(arg('--we', '14'))
        GAP = math.radians(float(arg('--wgap', '18'))); TC = float(arg('--wtc', '124.8'))   # the pair crosses the pupil between the two laughs (122.4, 127.2)
        for i_ in (0, 1):
            b = strip('E_wink%d' % i_, float(arg('--wl', '0.45')), float(arg('--ww', '0.07')), WE)
            for fr in range(110, 140):
                u = (fr - TC) / float(arg('--wdur', '7.0')); th = TH * max(-1.0, min(1.0, u)) + (i_ - 0.5) * GAP
                rr = Matrix.Rotation(th, 3, ax) @ r0; b.location = loc + rr * WD; _orient(b, -rr, ax)
                if fr > 110 and _pq.dot(b.rotation_quaternion) < 0: b.rotation_quaternion.negate()
                _pq = b.rotation_quaternion.copy()
                b.keyframe_insert('location', frame=fr); b.keyframe_insert('rotation_quaternion', frame=fr)
                b.data.energy = WE * _sm(-1.0, -0.8, u) * (1 - _sm(0.8, 1.0, u)); b.data.keyframe_insert('energy', frame=fr)
    else:
        # ---- the three macros: a locked-off photograph each, breathing in by a hair
        MAC = {'mp': ('1.30,-1.72,0.98', '0.84,-1.30,0.74', 70, 137, 141, 4.0), 'my': ('1.36,-1.02,0.33', '0.80,-1.047,0.345', 62, 141, 146, 4.0),
               'mr': ('1.18,-2.86,0.20', '1.55,-2.36,0.20', 55, 146, 151, 4.0)}[SHOT]
        mp_, ml_ = _v('--mpos', MAC[0]), _v('--mlook', MAC[1]); mlens = float(arg('--mlens', str(MAC[2]))); a0, a1 = MAC[3], MAC[4]
        hit = _hit(mp_, ml_); print('[epic] macro', SHOT, 'looks at', hit[2], tuple(round(v, 3) for v in hit[0]), flush=True)
        def pose_m(f):
            u = (f - a0) / 5.0; p = mp_ + (hit[0] - mp_) * (float(arg('--mpush', '0.035')) * u); return p, ml_, mlens, float(arg('--mfstop', str(MAC[5]))), (hit[0] - p).length
        _keycam(range(a0 - 1, a1 + 1), pose_m)
        if SHOT == 'mp':
            stl = strip('E_macro_strip', 2.4, float(arg('--psw', '0.05')), float(arg('--pse', '30')))
            pos, loc, nor, r, obn = mirror_pose(mp_, ml_, 2.0); stl.location = pos; _orient(stl, loc - pos, _v('--psa', '0.2,1,0.1'))
        if SHOT == 'my':
            kk = area_light('E_caliper_kick', 0.5, 0.3, float(arg('--kick', '12')), (1.75, -1.75, 0.75), (0.79, -1.05, 0.35), (1.0, 0.95, 0.88))
            kk.visible_camera = False; kk.light_linking.receiver_collection = in_c
            for n_ in ('jack_handle', 'jack_grip'): D.objects[n_].visible_camera = False
    print('[epic] shot', SHOT, 'keyed', flush=True)
