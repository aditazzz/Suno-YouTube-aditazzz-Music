# refine_B2 (Cut 2): a copy of cut1/work/B/wB_p3.py; only the car module (B2_CAR=p4 -> car_p4) and HERE (pinned to cut1/work/B) differ.
"""Segment B world (Blender 5.2, Eevee, PROXY). Built on motion_proof/v2/w2.py (approved motion): same car rig, same corrected
stock 991.1 RS wing, same tile city + canyon + second scroll; new: Ultraviolet paint (her Dec 2 note), Texas DKWHEEL plates,
no road streaks (the Ultraviolet propagates through materials: lane paint, kerb-side glass, bollard rings, lamp heads,
salt-crust seams, guardrail reflectors), the post page portal, E3 salt flat, E4 coast, the town handoff, post-media clips.
Run through gpuq (see run.sh):
    Blender -b car_clean.blend -P wB.py -- --shot main|feed|posts [--frames a-b] [--env salt|coast|town] [--test] [--res 1280]"""
import bpy, bmesh, math, os, sys, random
try: sys.stdout.reconfigure(line_buffering=True)      # Dec 5: prints survive a Blender crash
except Exception: pass
from mathutils import Vector, Matrix, Euler
HERE = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/cut1/work/B'; sys.path.insert(0, HERE)   # refine_B2 copy: V3/cut1 data stay where they are
import tB as T
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
SHOT = arg('--shot', 'main'); TEST = '--test' in argv; FORCE = arg('--env')
D = bpy.data; C = bpy.context; sc = C.scene; FPS = T.FPS
BDIR = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/animatic3/work/B'   # Phase 3: V3's data (read only)
ROOT = '~/Projects/deadletter-studio'; PH = os.path.join(ROOT, 'assets', 'polyhaven')
V2 = os.path.join(ROOT, 'songs', 'algorithm-bleeds-ultraviolet', 'build', 'motion_proof', 'v2')
random.seed(11)

# ------------------------------------------------------------------ the car: V3 = the ONE car_v3 (A3/car/car_v3.py). This file no longer touches the
# paint, the wing, the plates, the glass or the lid (V2's own paint, wing lowering, uprights, plates and disc heat are removed).
sys.path.insert(0, '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/phase3/car'); exec('import car_p4 as car_v3' if os.environ.get('B2_CAR', 'p3') == 'p4' else 'import car_p3 as car_v3')   # refine_B2: car_p4 when chosen (same API)   # Phase 3: car_p3 (same API)
for o in list(D.objects):
    if o.type in ('LIGHT', 'CAMERA'): D.objects.remove(o, do_unlink=True)
def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
def empty(name, loc, parent=None):
    e = D.objects.new(name, None); sc.collection.objects.link(e); e.empty_display_size = 0.2
    if parent: e.parent = parent
    e.location = loc; return e
CAR = car_v3.setup()
root = CAR['root']; body = CAR['body']; corner = CAR['corner']; R_WHEEL = CAR['R_WHEEL']; R_AXLE = CAR['R_AXLE']
CAR_OBJS = [o for o in D.objects if o.type == 'MESH']
car_v3.assert_car()
print('CAR_V3 loaded', len(CAR['meshes']), 'meshes; R', R_AXLE)

# ------------------------------------------------------------------ helpers
def mat(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, emit=None, es=0.0):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def coll(name):
    c = D.collections.new(name); sc.collection.children.link(c); return c
def box_mesh(name):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    P = [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0), (-.5, -.5, 1), (.5, -.5, 1), (.5, .5, 1), (-.5, .5, 1)]
    vs = [bm.verts.new(p) for p in P]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        face = bm.faces.new([vs[i] for i in f])
        for lp in face.loops: co = lp.vert.co; lp[uvl].uv = (co.x + 0.5, 0.5 - co.y)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return me
def nodes(m): return m.node_tree.nodes, m.node_tree.links
def tex(N, path, non_color=False, ext='REPEAT'):
    t = N.new('ShaderNodeTexImage'); t.image = D.images.load(path, check_existing=True); t.extension = ext
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    return t
def math_(N, L, op, *ins, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = bool(clamp)
    for i, x in enumerate(ins):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]
def mixc(N, L, fac, a, b):
    m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'
    (L.new(fac, m.inputs['Factor']) if not isinstance(fac, (int, float)) else setattr(m.inputs['Factor'], 'default_value', fac))
    for sock, v in (('A', a), ('B', b)):
        if isinstance(v, tuple): m.inputs[sock].default_value = (*v, 1) if len(v) == 3 else v
        else: L.new(v, m.inputs[sock])
    return m.outputs['Result']

CTRL = D.node_groups.new('B_CTRL', 'ShaderNodeTree'); go = CTRL.nodes.new('NodeGroupOutput'); VAL = {}
for k in ('cary', 'wake', 'swap', 'rmode', 'page', 'load', 'tm'):
    CTRL.interface.new_socket(k, in_out='OUTPUT', socket_type='NodeSocketFloat')
    v = CTRL.nodes.new('ShaderNodeValue'); v.label = k; CTRL.links.new(v.outputs[0], go.inputs[k]); VAL[k] = v
UV_C = (0.30, 0.04, 0.95)
def uv_wake(N, L, side_k=0.18, base=1.0, near=2.5):
    g = N.new('ShaderNodeGroup'); g.node_tree = CTRL; geo = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs[0])
    d = math_(N, L, 'SUBTRACT', sp.outputs['Y'], g.outputs['cary'])
    a = math_(N, L, 'GREATER_THAN', d, near); b = math_(N, L, 'LESS_THAN', d, g.outputs['wake'])
    ramp = math_(N, L, 'MINIMUM', math_(N, L, 'DIVIDE', math_(N, L, 'SUBTRACT', d, near), 6.0), 1.0)     # the tint arrives over ~6 m, not as a hard edge
    wid = math_(N, L, 'MULTIPLY_ADD', d, side_k, base); ax = math_(N, L, 'ABSOLUTE', math_(N, L, 'SUBTRACT', sp.outputs['X'], T.LANE_X))
    c = math_(N, L, 'LESS_THAN', ax, wid)
    return math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', a, b), c), ramp), sp, g

SKEL = (0.46, 0.46, 0.49)
def load_mask(N, L):
    """Dec 5 'outrunning the feed': -> (loaded 0/1, the Ultraviolet loading line just behind the frontier, the placeholder shimmer). CTRL 'load' = world y of the frontier"""
    g = N.new('ShaderNodeGroup'); g.node_tree = CTRL; geo = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs[0])
    dl = math_(N, L, 'SUBTRACT', sp.outputs['Y'], g.outputs['load'])
    loaded = math_(N, L, 'GREATER_THAN', dl, 0.0); line = math_(N, L, 'MULTIPLY', loaded, math_(N, L, 'LESS_THAN', dl, 2.2))
    ph = math_(N, L, 'SUBTRACT', math_(N, L, 'MULTIPLY', math_(N, L, 'ADD', math_(N, L, 'ADD', sp.outputs['X'], sp.outputs['Y']), sp.outputs['Z']), 0.21), math_(N, L, 'MULTIPLY', g.outputs['tm'], 7.0))
    shim = math_(N, L, 'GREATER_THAN', math_(N, L, 'SINE', ph), 0.90)
    return loaded, line, shim

# ------------------------------------------------------------------ the shared road (city / canyon / salt / coast); paint mode by 'rmode'
S0, S1 = -120.0, 3200.0
def plane(name, x0, x1, z, m, y0=-S1, y1=-S0, uvscale=1.0):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]; f = bm.faces.new(vs)
    for lp in f.loops: lp[uvl].uv = (lp.vert.co.x * uvscale, lp.vert.co.y * uvscale)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m); return o
def road_mat(name='B_road', asphalt='asphalt_02', town=False):
    m = D.materials.new(name); N, L = nodes(m); b = N['Principled BSDF']; Tx = os.path.join(PH, 'textures', asphalt)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.25, 0.25, 1); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    dif = tex(N, os.path.join(Tx, f'{asphalt}_diff_2k.jpg')); rgh = tex(N, os.path.join(Tx, f'{asphalt}_rough_2k.jpg'), True); nor = tex(N, os.path.join(Tx, f'{asphalt}_nor_gl_2k.jpg'), True)
    for t_ in (dif, rgh, nor): L.new(mp.outputs['Vector'], t_.inputs['Vector'])
    base = mixc(N, L, 1.0, dif.outputs['Color'], (0.42, 0.42, 0.45)); N[base.node.name].blend_type = 'MULTIPLY'
    wake, sp, g = uv_wake(N, L, side_k=0.05, base=4.2)
    X = sp.outputs['X']; Y = sp.outputs['Y']
    def band(c, w): return math_(N, L, 'LESS_THAN', math_(N, L, 'ABSOLUTE', math_(N, L, 'SUBTRACT', X, c)), w)
    def dashes(per, on): return math_(N, L, 'LESS_THAN', math_(N, L, 'MODULO', math_(N, L, 'ADD', Y, 40000.0), per), on)
    def eq(v): return math_(N, L, 'LESS_THAN', math_(N, L, 'ABSOLUTE', math_(N, L, 'SUBTRACT', g.outputs['rmode'], v)), 0.5)
    if town:
        white = math_(N, L, 'ADD', band(-0.25, 0.08), band(7.85, 0.08), clamp=True)
        yellow = math_(N, L, 'ADD', band(3.68, 0.055), band(3.92, 0.055), clamp=True)
    else:
        city = math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', math_(N, L, 'ADD', band(3.75, 0.07), band(-3.75, 0.07)), dashes(9.0, 3.2)), math_(N, L, 'ADD', band(7.2, 0.09), band(-7.2, 0.09)), clamp=True)
        canyon_y = math_(N, L, 'ADD', band(0.13, 0.06), band(-0.13, 0.06), clamp=True); edges = math_(N, L, 'ADD', band(7.2, 0.09), band(-7.2, 0.09), clamp=True)
        coast_w = math_(N, L, 'ADD', edges, math_(N, L, 'MULTIPLY', band(0.0, 0.07), dashes(12.0, 4.0)), clamp=True)
        sw = math_(N, L, 'GREATER_THAN', math_(N, L, 'SUBTRACT', Y, g.outputs['swap']), 0.0)          # 0/1: city -> canyon sweep (v2)
        m0 = eq(0.0); m2 = eq(2.0); m3 = eq(3.0)
        white = math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', city, math_(N, L, 'SUBTRACT', 1.0, sw)), m0),
                      math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', math_(N, L, 'ADD', edges, math_(N, L, 'MULTIPLY', m0, 0.0)), math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', sw, m0), m2)), math_(N, L, 'MULTIPLY', coast_w, m3)), clamp=True)
        yellow = math_(N, L, 'MULTIPLY', canyon_y, math_(N, L, 'MULTIPLY', sw, m0))
    c1 = mixc(N, L, white, base, (0.75, 0.75, 0.72)); c2 = mixc(N, L, yellow, c1, (0.80, 0.55, 0.06))
    paint = math_(N, L, 'ADD', white, yellow, clamp=True)
    wk = math_(N, L, 'MULTIPLY', wake, paint)                                       # the lane paint inherits the tint behind the car (no streaks)
    c3 = mixc(N, L, wk, c2, (0.10, 0.02, 0.36)); L.new(c3, b.inputs['Base Color'])
    rr = N.new('ShaderNodeMix'); L.new(math_(N, L, 'MULTIPLY', wake, 0.45), rr.inputs['Factor']); L.new(rgh.outputs['Color'], rr.inputs[2]); rr.inputs[3].default_value = 0.18; L.new(rr.outputs[0], b.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.7; L.new(nor.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Emission Color'].default_value = (*UV_C, 1); L.new(math_(N, L, 'MULTIPLY', wk, 2.2), b.inputs['Emission Strength'])
    return m
ROAD = plane('road', -7.5, 7.5, 0.0, road_mat())

# ------------------------------------------------------------------ the city (v2): one collection that the second scroll lifts
CITY = coll('CITY'); city_root = empty('CITY_ROOT', Vector((0, 0, 0)))
def to_c(o, cl, rootobj):
    for c in o.users_collection: c.objects.unlink(o)
    cl.objects.link(o); o.parent = rootobj
def to_city(o): to_c(o, CITY, city_root)
CITY_S1 = 1420.0
side_m = mat('B_sidewalk', (0.11, 0.11, 0.115), 0.85)
for s_ in (-1, 1):
    to_city(plane(f'curb_{s_}', min(7.5 * s_, 10.6 * s_), max(7.5 * s_, 10.6 * s_), 0.14, side_m, y0=-CITY_S1))
    to_city(plane(f'ground_{s_}', min(10.6 * s_, 80 * s_), max(10.6 * s_, 80 * s_), 0.0, mat(f'B_cityground_{s_}', (0.03, 0.03, 0.035), 0.9), y0=-CITY_S1))
CITY_FLAT = [o for o in CITY.objects]
ATLAS = os.environ.get('FEED3_ATLAS') or (os.path.join(BDIR, 'data', 'atlas.png') if os.path.exists(os.path.join(BDIR, 'data', 'atlas.png')) else os.path.join(BDIR, 'data', 'atlas_v2.png'))   # feed3 (Dec 11): FEED3_ATLAS = the new posts' tile atlas
def building_mat():
    m = D.materials.new('B_building'); N, L = nodes(m); b = N['Principled BSDF']
    uvn = N.new('ShaderNodeUVMap'); at = N.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'post'
    hx = N.new('ShaderNodeAttribute'); hx.attribute_type = 'OBJECT'; hx.attribute_name = 'half'
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(uvn.outputs['UV'], sep.inputs[0])
    col = math_(N, L, 'MODULO', at.outputs['Fac'], 4.0); row = math_(N, L, 'FLOOR', math_(N, L, 'DIVIDE', at.outputs['Fac'], 4.0))
    hu = math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', sep.outputs['X'], math_(N, L, 'SUBTRACT', 1.0, math_(N, L, 'MULTIPLY', math_(N, L, 'ABSOLUTE', hx.outputs['Fac']), 0.5))),
               math_(N, L, 'MULTIPLY', math_(N, L, 'GREATER_THAN', hx.outputs['Fac'], 0.5), 0.5))
    u = math_(N, L, 'DIVIDE', math_(N, L, 'ADD', col, hu), 4.0); v = math_(N, L, 'DIVIDE', math_(N, L, 'ADD', math_(N, L, 'SUBTRACT', 3.0, row), sep.outputs['Y']), 4.0)
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(u, cmb.inputs[0]); L.new(v, cmb.inputs[1])
    atl = tex(N, ATLAS, ext='EXTEND'); L.new(cmb.outputs[0], atl.inputs['Vector'])
    geo = N.new('ShaderNodeNewGeometry'); nsp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], nsp.inputs[0])
    top = math_(N, L, 'GREATER_THAN', nsp.outputs['Z'], 0.5)
    psp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], psp.inputs[0])
    along = math_(N, L, 'ADD', psp.outputs['X'], psp.outputs['Y'])
    gx = math_(N, L, 'LESS_THAN', math_(N, L, 'MODULO', math_(N, L, 'ADD', along, 1000.0), 3.383), 2.9)
    gz = math_(N, L, 'LESS_THAN', math_(N, L, 'MODULO', psp.outputs['Z'], 3.3), 2.4)
    win = math_(N, L, 'MULTIPLY', gx, gz)
    cell = N.new('ShaderNodeCombineXYZ'); L.new(math_(N, L, 'FLOOR', math_(N, L, 'DIVIDE', math_(N, L, 'ADD', along, 1000.0), 3.383)), cell.inputs[0]); L.new(math_(N, L, 'FLOOR', math_(N, L, 'DIVIDE', psp.outputs['Z'], 3.3)), cell.inputs[1])
    L.new(math_(N, L, 'FLOOR', psp.outputs['X']), cell.inputs[2])
    wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(cell.outputs[0], wn.inputs['Vector'])
    lit = math_(N, L, 'GREATER_THAN', wn.outputs['Value'], 0.74)
    ground = math_(N, L, 'LESS_THAN', psp.outputs['Z'], 4.6)
    fac_col = mixc(N, L, win, (0.035, 0.035, 0.04), (0.015, 0.017, 0.022))
    wake, _, _ = uv_wake(N, L, side_k=0.35, base=9.0)
    wk = math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', wake, ground), win)          # the street-level GLASS takes the tint (not the walls)
    fac_col2 = mixc(N, L, wk, fac_col, (0.06, 0.012, 0.20))
    out_col = mixc(N, L, top, fac_col2, atl.outputs['Color'])
    e_win = math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', win, lit), 0.55)
    emc = mixc(N, L, top, (1.0, 0.82, 0.62), atl.outputs['Color']); emc2 = mixc(N, L, wk, emc, UV_C)
    es = math_(N, L, 'ADD', math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', top, 1.15), math_(N, L, 'MULTIPLY', math_(N, L, 'SUBTRACT', 1.0, top), e_win)), math_(N, L, 'MULTIPLY', wk, 0.7))
    # Dec 5: not loaded yet = a grey placeholder block with the loading shimmer; the frontier itself is a line of Ultraviolet across roof and walls
    loaded, line, shim = load_mask(N, L)
    L.new(mixc(N, L, loaded, SKEL, out_col), b.inputs['Base Color'])
    L.new(mixc(N, L, line, mixc(N, L, loaded, SKEL, emc2), UV_C), b.inputs['Emission Color'])
    es_sk = math_(N, L, 'MULTIPLY_ADD', shim, 0.34, 0.16)
    es2 = math_(N, L, 'ADD', math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', loaded, es), math_(N, L, 'MULTIPLY', math_(N, L, 'SUBTRACT', 1.0, loaded), es_sk)), math_(N, L, 'MULTIPLY', line, 2.8))
    L.new(es2, b.inputs['Emission Strength'])
    rgh = math_(N, L, 'MULTIPLY_ADD', win, -0.62, 0.75); L.new(math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', loaded, rgh), math_(N, L, 'MULTIPLY', math_(N, L, 'SUBTRACT', 1.0, loaded), 0.8)), b.inputs['Roughness'])
    return m
BMAT = building_mat(); BOX = box_mesh('B_box')
PITCH = T.TILE + T.GAP0
COLS = [(-T.TILE / 4, T.TILE / 2, -13.35, 5.0, -1, (10, 30)), (T.TILE / 4, T.TILE / 2, 13.35, 5.0, 1, (10, 30)),
        (-PITCH, T.TILE, -21.8, 10.0, 0, (16, 42)), (PITCH, T.TILE, 21.8, 10.0, 0, (16, 42)),
        (-2 * PITCH, T.TILE, -32.8, 10.0, 0, (20, 55)), (2 * PITCH, T.TILE, 32.8, 10.0, 0, (20, 55)),
        (-3 * PITCH, T.TILE, -43.8, 10.0, 0, (24, 60)), (3 * PITCH, T.TILE, 43.8, 10.0, 0, (24, 60))]
TILES = []; FRONTS = []
FRONT_DIR = os.path.join(BDIR, 'data') if os.path.exists(os.path.join(BDIR, 'data', 'front_A', '0000.png')) else os.path.join(V2, 'data')
FRONT_N = len([f for f in os.listdir(os.path.join(FRONT_DIR, 'front_A')) if f.endswith('.png')])
def front_mat(k):
    m = D.materials.new(f'B_front_{k}'); N, L = nodes(m); b = N['Principled BSDF']; t_ = N.new('ShaderNodeTexImage')
    img = D.images.load(os.path.join(FRONT_DIR, 'front_' + k, '0024.png')); t_.image = img; t_.extension = 'CLIP'     # still (sequences leaked GPU textures -> crash)
    wake, _, _ = uv_wake(N, L, side_k=0.35, base=9.0)
    col = mixc(N, L, math_(N, L, 'MULTIPLY', wake, 0.55), t_.outputs['Color'], UV_C)             # the glass in front of the post picks up the tint
    loaded, line, shim = load_mask(N, L)                                                          # Dec 5: storefront posts load in with the frontier too
    # the placeholder: a grey tile with the turning loading ring (270 degree arc, radius 0.7 m on the 3.4 x 4.2 m panel)
    uvn = N.new('ShaderNodeUVMap'); us = N.new('ShaderNodeSeparateXYZ'); L.new(uvn.outputs['UV'], us.inputs[0]); gt = N.new('ShaderNodeGroup'); gt.node_tree = CTRL
    px_ = math_(N, L, 'MULTIPLY', math_(N, L, 'SUBTRACT', us.outputs['X'], 0.5), 3.4); pz_ = math_(N, L, 'MULTIPLY', math_(N, L, 'SUBTRACT', us.outputs['Y'], 0.5), 4.2)
    rr_ = math_(N, L, 'SQRT', math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', px_, px_), math_(N, L, 'MULTIPLY', pz_, pz_)))
    ring_ = math_(N, L, 'LESS_THAN', math_(N, L, 'ABSOLUTE', math_(N, L, 'SUBTRACT', rr_, 0.70)), 0.11)
    ang_ = math_(N, L, 'DIVIDE', math_(N, L, 'ARCTAN2', pz_, px_), 2 * math.pi)
    arc_ = math_(N, L, 'LESS_THAN', math_(N, L, 'FRACT', math_(N, L, 'ADD', math_(N, L, 'ADD', ang_, 10.0), math_(N, L, 'MULTIPLY', gt.outputs['tm'], 1.4))), 0.72)
    skel_c = mixc(N, L, math_(N, L, 'MULTIPLY', ring_, arc_), SKEL, (0.13, 0.13, 0.16))
    colf = mixc(N, L, loaded, skel_c, col); L.new(colf, b.inputs['Base Color']); L.new(mixc(N, L, line, colf, UV_C), b.inputs['Emission Color'])
    L.new(math_(N, L, 'ADD', math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', loaded, 1.25), math_(N, L, 'MULTIPLY', math_(N, L, 'SUBTRACT', 1.0, loaded), math_(N, L, 'MULTIPLY_ADD', shim, 0.34, 0.24))), math_(N, L, 'MULTIPLY', line, 2.8)), b.inputs['Emission Strength'])
    b.inputs['Roughness'].default_value = 0.12
    return m
FMATS = [front_mat(k) for k in ('A', 'B', 'C')]
r = 0; s_row = S0 + 40
while s_row < CITY_S1 - 40:
    for ci, (x0, w0, x1, w1, half, hr) in enumerate(COLS):
        o = D.objects.new(f'tile_{r}_{ci}', BOX); o['post'] = float(random.randrange(16)); o['half'] = float(half)
        if half: o['post'] = float(TILES[-1][0]['post']) if (half == 1 and TILES and TILES[-1][2] == -1) else o['post']
        if not o.data.materials: o.data.materials.append(BMAT)
        to_city(o); hf = random.uniform(*hr)
        TILES.append((o, (x0, w0, x1, w1, hf, s_row), half))
    for side, ci in ((-1, 0), (1, 1)):
        for k in (-1, 1):
            bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); hw = 1.7; hh = 2.1
            vs = [bm.verts.new(p) for p in ((0, -hw, 0), (0, hw, 0), (0, hw, 2 * hh), (0, -hw, 2 * hh))]; f = bm.faces.new(vs)
            for lp, uv in zip(f.loops, ((1, 0), (0, 0), (0, 1), (1, 1)) if side < 0 else ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
            me = D.meshes.new('front'); bm.to_mesh(me); bm.free(); fo = D.objects.new(f'front_{r}_{side}_{k}', me); me.materials.append(FMATS[(r * 2 + k + (side > 0)) % 3]); to_city(fo)
            FRONTS.append((fo, side, s_row + k * 2.4))
    r += 1; s_row += PITCH
print('tiles', len(TILES), 'storefronts', len(FRONTS))
def arrayed(name, me, count, step, x, m, cl, rootobj, y0, z=-2.0):
    o = D.objects.new(name, me); me.materials.append(m); o.location = (x, y0, z)
    a = o.modifiers.new('arr', 'ARRAY'); a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (0, -step, 0); a.count = count; to_c(o, cl, rootobj); return o
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.11, radius2=0.09, depth=0.95); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.475))
me_b = D.meshes.new('bollard'); bm.to_mesh(me_b); bm.free()
bol_m = mat('B_bollard', (0.006, 0.006, 0.007), 0.55)
N_, L_ = nodes(bol_m); bsdf = N_['Principled BSDF']; gp = N_.new('ShaderNodeNewGeometry'); ps = N_.new('ShaderNodeSeparateXYZ'); L_.new(gp.outputs['Position'], ps.inputs[0])
ring = math_(N_, L_, 'LESS_THAN', math_(N_, L_, 'ABSOLUTE', math_(N_, L_, 'SUBTRACT', math_(N_, L_, 'MODULO', ps.outputs['Z'], 100.0), 0.80)), 0.035)
wk_b, _, _ = uv_wake(N_, L_, side_k=0.3, base=8.0); bsdf.inputs['Emission Color'].default_value = (*UV_C, 1)
L_.new(math_(N_, L_, 'MULTIPLY', math_(N_, L_, 'MULTIPLY', ring, wk_b), 9.0), bsdf.inputs['Emission Strength'])      # the rings light up as it passes
BOLL = [arrayed(f'bollards_{s_}', me_b.copy(), 380, 4.0, s_ * 7.85, bol_m, CITY, city_root, -S0 - 10) for s_ in (-1, 1)]
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.08, radius2=0.08, depth=7.6); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 3.8))
me_p = D.meshes.new('pole'); bm.to_mesh(me_p); bm.free()
pole_m = mat('B_pole', (0.10, 0.10, 0.11), 0.4, 0.8)
POLES = [arrayed(f'poles_{s_}', me_p.copy(), 76, 20.0, s_ * 9.1, pole_m, CITY, city_root, -S0 - 10) for s_ in (-1, 1)]
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, verts=bm.verts, vec=(1.0, 0.30, 0.10)); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 7.6))
me_h = D.meshes.new('lamphead'); bm.to_mesh(me_h); bm.free()
def head_mat(s_):
    m = mat(f'B_head_{s_}', (0.9, 0.9, 0.9), 0.3); N, L = nodes(m); b = N['Principled BSDF']; wk, _, _ = uv_wake(N, L, side_k=0.3, base=9.0)
    L.new(mixc(N, L, wk, (1.0, 0.86, 0.66), UV_C), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 22.0; return m
HEADS = [arrayed(f'heads_{s_}', me_h.copy(), 76, 20.0, s_ * 8.5, head_mat(s_), CITY, city_root, -S0 - 10) for s_ in (-1, 1)]

# ------------------------------------------------------------------ the canyon (v2): waits below the world; closes at the post page
CANY = coll('CANYON'); cany_root = empty('CANYON_ROOT', Vector((0, 0, -T.GAP2)))
def to_cany(o): to_c(o, CANY, cany_root)
def rock_mat(name, tex_name, tint, scale=0.08, seams=False):
    m = D.materials.new(name); N, L = nodes(m); b = N['Principled BSDF']; Tx = os.path.join(PH, 'textures', tex_name)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    files = sorted(os.listdir(Tx)); dfile = [f for f in files if '_diff' in f][0]
    d = tex(N, os.path.join(Tx, dfile)); d.projection = 'BOX'; d.projection_blend = 0.3; L.new(mp.outputs['Vector'], d.inputs['Vector'])
    mx = mixc(N, L, 1.0, d.outputs['Color'], tint); N[mx.node.name].blend_type = 'MULTIPLY'
    if seams:
        # Dec 5: the Ultraviolet runs through the rock's bedding seams in the car's wake (six strata lines per block, in the block's own space,
        # so they tilt and travel with it); nothing ahead of the car is touched
        wk, sp_, g_ = uv_wake(N, L, side_k=0.0, base=70.0)
        oz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], oz.inputs[0])
        band = math_(N, L, 'LESS_THAN', math_(N, L, 'FRACT', math_(N, L, 'MULTIPLY_ADD', oz.outputs['Z'], 6.0, 100.3)), 0.05)
        lit = math_(N, L, 'MULTIPLY', wk, band)
        L.new(mixc(N, L, lit, mx, (0.10, 0.02, 0.36)), b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (*UV_C, 1)
        L.new(math_(N, L, 'MULTIPLY', lit, 2.6), b.inputs['Emission Strength'])
    else: L.new(mx, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.92; return m
sand = rock_mat('B_sand', 'red_dirt_mud_01', (0.95, 0.62, 0.42), 0.12)
rock = rock_mat('B_rock', 'mud_cracked_dry_03', (0.85, 0.42, 0.24), 0.05, seams=True)
CY0, CY1 = 640.0, T.S_PORTAL + 520.0
for s_ in (-1, 1): to_cany(plane(f'sand_{s_}', min(7.55 * s_, 120 * s_), max(7.55 * s_, 120 * s_), 0.02, sand, y0=-CY1, y1=-CY0))
to_cany(plane('canyon_slab', -120, 120, -0.8, mat('B_cslab', (0.10, 0.05, 0.03), 0.9), y0=-CY1, y1=-CY0))
BEYOND = []                                                    # canyon pieces past the page (hidden once the page takes over)
s_ = CY0
while s_ < CY1:
    for side in (-1, 1):
        for layer in range(2):
            w = random.uniform(6, 14); h = random.uniform(14, 38) * (1.0 if layer == 0 else 1.5); x = side * (random.uniform(15, 22) + layer * 14)
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = D.meshes.new('rock'); bm.to_mesh(me); bm.free()
            o = D.objects.new('rock', me); me.materials.append(rock); o.scale = (w, random.uniform(10, 22), h); o.location = (x, -s_ - random.uniform(0, 10), h / 2 - 1.0)
            o.rotation_euler = (random.uniform(-0.06, 0.06), random.uniform(-0.08, 0.08), random.uniform(-0.25, 0.25)); to_cany(o)
            bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.08; bv.segments = 1
            if s_ > T.S_PORTAL - 8: BEYOND.append(o)
        if random.random() < 0.55:
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); me = D.meshes.new('boulder'); bm.to_mesh(me); bm.free()
            o = D.objects.new('boulder', me); me.materials.append(rock); sz = random.uniform(0.6, 1.6); o.scale = (sz * 1.3, sz, sz * 0.8)
            o.location = (side * random.uniform(8.6, 11.0), -s_ - random.uniform(0, 12), sz * 0.3); o.rotation_euler = (random.random(), random.random(), random.random()); to_cany(o)
            if s_ > T.S_PORTAL - 8: BEYOND.append(o)
    s_ += 12.0

# --- the post page: Instagram's white page rising across the canyon; the media window is the way through
PAGE = coll('PAGE'); page_root = empty('PAGE_ROOT', Vector((0, -T.S_PORTAL, -76.0)))
PX = T.car_x(T.T_PORTAL); WW, WH = 18.0, 22.5; WB = -1.0         # window: 18 x 22.5 m (4:5), its bottom 1 m under the road
def page_mat(name, img=None, emit=0.9):
    m = D.materials.new(name); N, L = nodes(m); b = N['Principled BSDF']
    if img:
        t_ = tex(N, img, ext='EXTEND'); L.new(t_.outputs['Color'], b.inputs['Base Color']); L.new(t_.outputs['Color'], b.inputs['Emission Color'])
    else:
        b.inputs['Base Color'].default_value = (0.93, 0.93, 0.94, 1); b.inputs['Emission Color'].default_value = (0.93, 0.93, 0.94, 1)
    b.inputs['Emission Strength'].default_value = emit; b.inputs['Roughness'].default_value = 0.6; return m
def quad(name, x0, x1, z0, z1, m, cl, rootobj, y=0.0, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]; f = bm.faces.new(vs)
    for lp, u in zip(f.loops, uv): lp[uvl].uv = u
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m); to_c(o, cl, rootobj); return o
HDR_IMG = os.path.join(BDIR, 'data', 'page_header.png'); ACT_IMG = os.path.join(BDIR, 'data', 'page_actions.png')
white_m = page_mat('B_page_white')
HB = 4.6                                                       # header band height (m), drawn into page_header.png (4:1 over the window width + margins)
quad('page_L', PX - 90, PX - WW / 2, WB - 2, WB + WH + 48, white_m, PAGE, page_root)
quad('page_R', PX + WW / 2, PX + 90, WB - 2, WB + WH + 48, white_m, PAGE, page_root)
quad('page_H', PX - WW / 2, PX + WW / 2, WB + WH, WB + WH + HB, page_mat('B_page_header', HDR_IMG if os.path.exists(HDR_IMG) else None), PAGE, page_root, uv=((1, 0), (0, 0), (0, 1), (1, 1)))
quad('page_T', PX - WW / 2, PX + WW / 2, WB + WH + HB, WB + WH + 48, white_m, PAGE, page_root)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = D.meshes.new('page_edge'); bm.to_mesh(me); bm.free()   # a hairline frame round the window
for nm_, (sx_, sz_, x_, z_) in {'eL': (0.12, WH, PX - WW / 2, WB + WH / 2), 'eR': (0.12, WH, PX + WW / 2, WB + WH / 2), 'eT': (WW, 0.12, PX, WB + WH)}.items():
    o = D.objects.new('page_' + nm_, me); o.scale = (sx_, 0.3, sz_); o.location = (x_, 0, z_); o.data.materials.append(mat('B_page_hair', (0.80, 0.80, 0.82), 0.5)) if not o.data.materials else None; to_c(o, PAGE, page_root)
# the action row lies on the road in front of the window (the post folds onto the surface the car is driving on)
act_m = D.materials.new('B_page_actions'); N, L = nodes(act_m); b = N['Principled BSDF']; out_ = N['Material Output']
if os.path.exists(ACT_IMG):
    t_ = tex(N, ACT_IMG, ext='EXTEND'); L.new(t_.outputs['Color'], b.inputs['Base Color']); L.new(t_.outputs['Color'], b.inputs['Emission Color'])
b.inputs['Emission Strength'].default_value = 0.8; b.inputs['Roughness'].default_value = 0.5
tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); g_ = N.new('ShaderNodeGroup'); g_.node_tree = CTRL
L.new(g_.outputs['page'], ms.inputs['Fac']); L.new(tr.outputs[0], ms.inputs[1]); L.new(b.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out_.inputs['Surface'])
try: act_m.surface_render_method = 'BLENDED'
except Exception: pass
bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); yA, yB = -T.S_PORTAL + 0.3, -T.S_PORTAL + 6.3
vs = [bm.verts.new(p) for p in ((PX - WW / 2, yA, 0.03), (PX + WW / 2, yA, 0.03), (PX + WW / 2, yB, 0.03), (PX - WW / 2, yB, 0.03))]; f = bm.faces.new(vs)
for lp, u in zip(f.loops, ((1, 1), (0, 1), (0, 0), (1, 0))): lp[uvl].uv = u
me = D.meshes.new('page_actions'); bm.to_mesh(me); bm.free(); ACT = D.objects.new('page_actions', me); sc.collection.objects.link(ACT); me.materials.append(act_m)

# ------------------------------------------------------------------ E3: the salt flat at sunset (beyond the page)
SALT = coll('SALT'); salt_root = empty('SALT_ROOT', Vector((0, 0, 0)))
def salt_mat():
    m = D.materials.new('B_salt'); N, L = nodes(m); b = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry'); vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 0.55
    L.new(geo.outputs['Position'], vo.inputs['Vector'])
    seam = math_(N, L, 'LESS_THAN', vo.outputs['Distance'], 0.035)
    no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 0.06; L.new(geo.outputs['Position'], no.inputs['Vector'])
    base = mixc(N, L, no.outputs['Fac'], (0.80, 0.74, 0.70), (0.92, 0.88, 0.84))
    col = mixc(N, L, math_(N, L, 'MULTIPLY', seam, 0.55), base, (0.45, 0.40, 0.38))
    wk, _, _ = uv_wake(N, L, side_k=0.30, base=6.0)
    lit = math_(N, L, 'MULTIPLY', wk, seam)                                       # the Ultraviolet runs through the crust's seams behind the car
    L.new(mixc(N, L, lit, col, (0.12, 0.03, 0.40)), b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (*UV_C, 1)
    L.new(math_(N, L, 'MULTIPLY', lit, 3.0), b.inputs['Emission Strength']); b.inputs['Roughness'].default_value = 0.55
    return m
SALT_Y0, SALT_Y1 = T.S_PORTAL - 260.0, T.S_PORTAL + 2600.0
for s_ in (-1, 1): to_c(plane(f'salt_{s_}', min(7.5 * s_, 2500 * s_), max(7.5 * s_, 2500 * s_), -0.04, salt_mat() if s_ < 0 else D.materials['B_salt'], y0=-SALT_Y1, y1=-SALT_Y0), SALT, salt_root)
haze = mat('B_ridge', (0.20, 0.12, 0.22), 0.9)
def ridge(name, x0, x1, y0, y1, hmax, m, cl, rootobj, n=40, seed=1):
    rnd = random.Random(seed); bm = bmesh.new(); rows = []
    for i in range(n + 1):
        u = i / n; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u; h = hmax * (0.35 + 0.65 * abs(math.sin(u * 7.3 + seed)) * rnd.uniform(0.6, 1.0))
        rows.append((bm.verts.new((x, y, -2)), bm.verts.new((x, y, h))))
    for (a0, b0), (a1, b1) in zip(rows, rows[1:]): bm.faces.new((a0, a1, b1, b0))
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m); to_c(o, cl, rootobj); return o
for i in range(6):
    yb = -(T.S_PORTAL + 300 + i * 420)
    ridge(f'ridgeL{i}', -1400, -900, yb, yb - 520, random.uniform(90, 180), haze, SALT, salt_root, seed=i)
    ridge(f'ridgeR{i}', 1100, 1500, yb - 100, yb - 640, random.uniform(70, 160), haze, SALT, salt_root, seed=10 + i)
ridge('ridgeF', -1600, 1600, -(T.S_PORTAL + 2700), -(T.S_PORTAL + 2700), 140, haze, SALT, salt_root, n=60, seed=33)

# ------------------------------------------------------------------ E4: the coast at blue hour (cliff on the car's left, the sea on its right)
COAST = coll('COAST'); coast_root = empty('COAST_ROOT', Vector((0, 0, 0)))
CO0, CO1 = T.s_feed(69.3) - 40, T.s_feed(81.2) + 520
s_ = CO0
while s_ < CO1:
    for layer in range(2):
        w = random.uniform(8, 16); h = random.uniform(18, 45) * (1.0 if layer == 0 else 1.6); x = random.uniform(13, 19) + layer * 16
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = D.meshes.new('cliff'); bm.to_mesh(me); bm.free()
        o = D.objects.new('cliff', me); me.materials.append(rock); o.scale = (w, random.uniform(10, 20), h); o.location = (max(x, 10.5 + w / 2), -s_ - random.uniform(0, 8), h / 2 - 1.0)   # V3: inner face never nearer than ~10 m to the road centre line (the slower car put the camera inside a cliff at f2170); same random sequence
        o.rotation_euler = (random.uniform(-0.05, 0.05), random.uniform(-0.12, 0.02), random.uniform(-0.2, 0.2)); to_c(o, COAST, coast_root)
    s_ += 13.0
grass = rock_mat('B_verge', 'park_dirt', (0.35, 0.33, 0.30), 0.1)
to_c(plane('verge_L', 7.5, 16.0, 0.02, grass, y0=-CO1, y1=-CO0), COAST, coast_root)
to_c(plane('verge_R', -9.5, -7.5, 0.02, grass, y0=-CO1, y1=-CO0), COAST, coast_root)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = D.meshes.new('seawall'); bm.to_mesh(me); bm.free()
sw_o = D.objects.new('seawall', me); me.materials.append(rock); sw_o.scale = (6.0, CO1 - CO0, 14.0); sw_o.location = (-12.5, -(CO0 + CO1) / 2, -7.0); to_c(sw_o, COAST, coast_root)
def sea_mat():
    m = D.materials.new('B_sea'); N, L = nodes(m); b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (0.006, 0.014, 0.03, 1); b.inputs['Roughness'].default_value = 0.06
    geo = N.new('ShaderNodeNewGeometry'); wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 0.03; wv.inputs['Distortion'].default_value = 6.0
    L.new(geo.outputs['Position'], wv.inputs['Vector']); bp_ = N.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 0.25; L.new(wv.outputs['Fac'], bp_.inputs['Height']); L.new(bp_.outputs['Normal'], b.inputs['Normal'])
    return m
to_c(plane('sea', -3000, -15.5, -12.0, sea_mat(), y0=-CO1 - 2000, y1=-CO0 + 600), COAST, coast_root)
for i in range(4):
    yb = -(CO0 + 200 + i * 520); ridge(f'headland{i}', -1500 - i * 200, -900, yb, yb - 600, random.uniform(60, 140), mat('B_headland', (0.02, 0.025, 0.045), 0.9), COAST, coast_root, seed=50 + i)
# guardrail on the sea side: posts + rail; reflectors that light Ultraviolet as the car passes
gr_post = D.meshes.new('grpost'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, verts=bm.verts, vec=(0.12, 0.12, 0.8)); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.4)); bm.to_mesh(gr_post); bm.free()
gm = mat('B_guard', (0.35, 0.36, 0.38), 0.35, 0.9)
arrayed('guard_posts', gr_post, int((CO1 - CO0) / 4) + 1, 4.0, -8.1, gm, COAST, coast_root, -CO0, z=0.0)
rail = D.objects.new('guard_rail', D.meshes.new('rail')); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(rail.data); bm.free(); rail.data.materials.append(gm)
rail.scale = (0.06, CO1 - CO0, 0.30); rail.location = (-8.02, -(CO0 + CO1) / 2, 0.62); to_c(rail, COAST, coast_root)
refl = D.meshes.new('reflector'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, verts=bm.verts, vec=(0.03, 0.10, 0.06)); bmesh.ops.translate(bm, verts=bm.verts, vec=(0.07, 0, 0.62)); bm.to_mesh(refl); bm.free()
rm = mat('B_reflector', (0.8, 0.8, 0.8), 0.3); N, L = nodes(rm); b = N['Principled BSDF']; wk, _, _ = uv_wake(N, L, side_k=0.2, base=12.0)
L.new(mixc(N, L, wk, (1.0, 0.95, 0.85), UV_C), b.inputs['Emission Color']); L.new(math_(N, L, 'ADD', 1.5, math_(N, L, 'MULTIPLY', wk, 14.0)), b.inputs['Emission Strength'])
arrayed('guard_refl', refl, int((CO1 - CO0) / 4) + 1, 4.0, -8.1, rm, COAST, coast_root, -CO0, z=0.0)

# ------------------------------------------------------------------ the town (late afternoon): where C takes over. Road centre x = 3.8, the car in the right lane
TOWN = coll('TOWN'); town_root = empty('TOWN_ROOT', Vector((0, 0, 0)))
TW0, TW1 = T.s_feed(80.0) - 120, T.s_feed(82.71) + 900
to_c(plane('town_road', -0.6, 8.2, 0.0, road_mat('B_town_road', 'asphalt_06', town=True), y0=-TW1, y1=-TW0), TOWN, town_root)
def pave_mat():
    m = D.materials.new('B_pave'); N, L = nodes(m); b = N['Principled BSDF']; Tx = os.path.join(PH, 'textures', 'concrete_pavement')
    files = sorted(os.listdir(Tx)); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.4, 0.4, 0.4); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    d = tex(N, os.path.join(Tx, [f for f in files if '_diff' in f][0])); L.new(mp.outputs['Vector'], d.inputs['Vector']); L.new(d.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8; return m
pv = pave_mat()
for x0, x1 in ((-4.8, -0.6), (8.2, 12.4)):
    o = plane('sidewalk', x0, x1, 0.15, pv, y0=-TW1, y1=-TW0); to_c(o, TOWN, town_root)
curb = mat('B_curb', (0.5, 0.5, 0.48), 0.7)
for x_ in (-0.6, 8.2):
    o = D.objects.new('curb', D.meshes.new('curbm')); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(o.data); bm.free(); o.data.materials.append(curb)
    o.scale = (0.18, TW1 - TW0, 0.15); o.location = (x_, -(TW0 + TW1) / 2, 0.075); sc.collection.objects.link(o); to_c(o, TOWN, town_root)
FACADES = ['brick_wall_001', 'painted_plaster_wall', 'blue_plaster_wall', 'concrete_wall_006', 'factory_wall']
def facade_mat(name):
    m = D.materials.new('B_fac_' + name); N, L = nodes(m); b = N['Principled BSDF']; Tx = os.path.join(PH, 'textures', name)
    files = sorted(os.listdir(Tx)); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.33, 0.33, 0.33); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    d = tex(N, os.path.join(Tx, [f for f in files if '_diff' in f][0])); d.projection = 'BOX'; d.projection_blend = 0.2; L.new(mp.outputs['Vector'], d.inputs['Vector'])
    geo = N.new('ShaderNodeNewGeometry'); ps_ = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], ps_.inputs[0])
    along = ps_.outputs['Y']; z = ps_.outputs['Z']
    gx = math_(N, L, 'LESS_THAN', math_(N, L, 'MODULO', math_(N, L, 'ADD', along, 10000.0), 3.6), 1.7); gz = math_(N, L, 'LESS_THAN', math_(N, L, 'MODULO', math_(N, L, 'SUBTRACT', z, 1.0), 3.4), 1.9)
    upper = math_(N, L, 'GREATER_THAN', z, 4.2); ground = math_(N, L, 'LESS_THAN', z, 3.4); shop = math_(N, L, 'MULTIPLY', ground, math_(N, L, 'GREATER_THAN', z, 0.5))
    win = math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', gx, gz), upper), shop, clamp=True)
    wk, _, _ = uv_wake(N, L, side_k=0.3, base=12.0)
    glass = mixc(N, L, math_(N, L, 'MULTIPLY', wk, shop), (0.02, 0.025, 0.03), (0.06, 0.012, 0.20))
    L.new(mixc(N, L, win, d.outputs['Color'], glass), b.inputs['Base Color'])
    L.new(math_(N, L, 'MULTIPLY_ADD', win, -0.78, 0.85), b.inputs['Roughness']); L.new(math_(N, L, 'MULTIPLY', win, 0.0), b.inputs['Metallic'])
    b.inputs['Emission Color'].default_value = (*UV_C, 1); L.new(math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', wk, shop), 0.9), b.inputs['Emission Strength'])
    return m
FMS = [facade_mat(n) for n in FACADES if os.path.isdir(os.path.join(PH, 'textures', n))]
cap = mat('B_cornice', (0.55, 0.52, 0.48), 0.7); CAPBOX = box_mesh('B_capbox'); CAPBOX.materials.append(cap)
for side, xin in ((-1, -4.8), (1, 12.4)):
    s_ = TW0
    while s_ < TW1:
        w = random.uniform(8, 18); h = random.uniform(7.5, 15.5); dpt = random.uniform(10, 16)
        o = D.objects.new('bldg', BOX.copy()); o.data.materials.clear(); o.data.materials.append(random.choice(FMS))
        o.location = (xin + side * dpt / 2, -(s_ + w / 2), 0.0); o.scale = (dpt, w - 0.2, h); sc.collection.objects.link(o); to_c(o, TOWN, town_root)
        c_ = D.objects.new('cornice', CAPBOX); c_.scale = (dpt + 0.5, w - 0.1, 0.45); c_.location = (xin + side * dpt / 2, -(s_ + w / 2), h); sc.collection.objects.link(c_); to_c(c_, TOWN, town_root)
        s_ += w
def gltf_coll(path, name):
    if not os.path.exists(path): print('no asset', path); return None
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in D.objects if o not in before]
    cl = D.collections.new('ASSET_' + name)
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        cl.objects.link(o)
    return cl
def instance(cl, loc, rotz=0.0, scale=1.0):
    e = D.objects.new('inst', None); e.instance_type = 'COLLECTION'; e.instance_collection = cl; e.location = loc; e.rotation_euler = (0, 0, rotz); e.scale = (scale,) * 3
    sc.collection.objects.link(e); to_c(e, TOWN, town_root); return e
M_ = os.path.join(PH, 'models')
tree_c = gltf_coll(os.path.join(M_, 'tree_small_02', 'tree_small_02_2k.gltf'), 'tree')
lamp_c = gltf_coll(os.path.join(M_, 'street_lamp_01', 'street_lamp_01_1k.gltf'), 'lamp')
hyd_c = gltf_coll(os.path.join(M_, 'fire_hydrant', 'fire_hydrant_1k.gltf'), 'hydrant')
s_ = TW0 + 6
while s_ < TW1:
    if tree_c: instance(tree_c, (-2.4, -s_, 0.15), random.uniform(0, 6.28), 1.0); instance(tree_c, (10.0, -s_ - 7, 0.15), random.uniform(0, 6.28), 1.0)
    if lamp_c and int(s_) % 28 < 14: instance(lamp_c, (-0.95, -s_ - 3, 0.15), -math.pi / 2); instance(lamp_c, (8.55, -s_ - 10, 0.15), math.pi / 2)
    s_ += 14.0
if hyd_c: instance(hyd_c, (-1.2, -(TW0 + 150), 0.15)); instance(hyd_c, (8.8, -(TW0 + 230), 0.15))
for cl in [c for c in (tree_c, lamp_c, hyd_c) if c]: pass

# ------------------------------------------------------------------ light: one world shader mixing five skies; one sun keyed per env
w = D.worlds.new('B_sky'); sc.world = w; w.use_nodes = True; N, L = nodes(w); bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(140)); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
e1 = N.new('ShaderNodeTexEnvironment'); e1.image = D.images.load(os.path.join(PH, 'hdris', 'rogland_moonlit_night_4k.hdr')); L.new(mp.outputs['Vector'], e1.inputs['Vector'])
e2 = N.new('ShaderNodeTexEnvironment'); e2.image = D.images.load(os.path.join(PH, 'hdris', 'kloppenheim_07_4k.hdr')); L.new(mp.outputs['Vector'], e2.inputs['Vector'])
sepd = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sepd.inputs[0])
zz = math_(N, L, 'MULTIPLY_ADD', sepd.outputs['Z'], 0.5, 0.5)
def grad(stops):
    cr = N.new('ShaderNodeValToRGB'); L.new(zz, cr.inputs['Fac']); el = cr.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1); el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]: e = el.new(p); e.color = (*c, 1)
    return cr.outputs['Color']
# the direction's z runs -1..1; generated coords map it to 0..1 (0.5 = horizon)
sk_sunset = grad([(0.0, (0.05, 0.03, 0.04)), (0.49, (0.30, 0.16, 0.12)), (0.505, (1.6, 0.62, 0.26)), (0.56, (0.85, 0.36, 0.30)), (0.70, (0.22, 0.14, 0.32)), (1.0, (0.05, 0.05, 0.16))])
sk_blue = grad([(0.0, (0.004, 0.006, 0.012)), (0.49, (0.02, 0.03, 0.06)), (0.505, (0.34, 0.30, 0.48)), (0.58, (0.10, 0.12, 0.30)), (1.0, (0.010, 0.016, 0.06))])
sk_day = grad([(0.0, (0.10, 0.09, 0.08)), (0.49, (0.30, 0.28, 0.25)), (0.505, (1.05, 0.88, 0.68)), (0.60, (0.55, 0.62, 0.78)), (1.0, (0.20, 0.34, 0.70))])
def mix_(a, b):
    m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; L.new(a, m.inputs['A']); L.new(b, m.inputs['B']); return m
m1 = mix_(e1.outputs['Color'], e2.outputs['Color']); m2 = mix_(m1.outputs['Result'], sk_sunset); m3 = mix_(m2.outputs['Result'], sk_blue); m4 = mix_(m3.outputs['Result'], sk_day)
L.new(m4.outputs['Result'], bg.inputs['Color'])
SKY = dict(dusk=m1.inputs['Factor'], sunset=m2.inputs['Factor'], blue=m3.inputs['Factor'], day=m4.inputs['Factor'], strength=bg.inputs['Strength'])
key = D.lights.new('car_key', 'AREA'); key.shape = 'RECTANGLE'; key.size = 14.0; key.size_y = 3.0; key.energy = 300; key.color = (0.92, 0.95, 1.0)
ko = D.objects.new('car_key', key); sc.collection.objects.link(ko); ko.parent = root; ko.location = (3.5, 0, 9.0)
sun = D.lights.new('sun', 'SUN'); sun.angle = math.radians(1.5); so = D.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_mode = 'XYZ'
# V3 paint consistency (director, Dec 6): the sunset sun turned the paint magenta. The sun is split by light linking: 'sun' lights everything but the
# car; 'sun_car' lights only the car, with a neutral colour and its own level per environment. The sky and the world look are unchanged.
CAR_RX = D.collections.new('CAR_RX')
for o_ in CAR_OBJS:
    if o_.type == 'MESH' and car_v3._under(o_, root): CAR_RX.objects.link(o_)
sunc = D.lights.new('sun_car', 'SUN'); sunc.angle = math.radians(1.5); soc = D.objects.new('sun_car', sunc); sc.collection.objects.link(soc); soc.rotation_mode = 'XYZ'
try:
    so.light_linking.receiver_collection = CAR_RX; soc.light_linking.receiver_collection = CAR_RX
    for co in CAR_RX.collection_objects: co.light_linking.link_state = 'EXCLUDE'
    so.light_linking.receiver_collection = None; CAR_EX = D.collections.new('CAR_EX')
    for o_ in CAR_RX.objects: CAR_EX.objects.link(o_)
    so.light_linking.receiver_collection = CAR_EX
    for co in CAR_EX.collection_objects: co.light_linking.link_state = 'EXCLUDE'
    for co in CAR_RX.collection_objects: co.light_linking.link_state = 'INCLUDE'
    print('LIGHTLINK ok', len(CAR_RX.objects))
except Exception as ex: print('LIGHTLINK failed', ex)
CARKEY_X = float(arg('--carkey', '2.6'))      # the car key's level in the warm environments (x the LOOK value)
# per env: (sun_car energy factor of the sun, sun_car colour, car key colour). Neutral/cool where the world light is warm.
# Dec 6 hue test 2 (salt/coast 0.25 + cool key x2.6) reached only 268-280 deg vs daylight 250: not within 15 deg, so neutral (the split is a no-op).
CARSUN = {'salt': (1.0, None, None), 'coast': (1.0, None, None),
          'canyon': (1.0, None, None), 'city': (1.0, None, None), 'town': (1.0, None, None)}
# a violet glow inside the right-rear and front-right wheel arches (light leaking out through the spokes, the Reel opener's match to the pulley)
arch = D.lights.new('arch_uv', 'POINT'); arch.color = UV_C; arch.energy = 0.0; arch.shadow_soft_size = 0.05
ao = D.objects.new('arch_uv', arch); sc.collection.objects.link(ao); ao.parent = corner['RR'][0]; ao.location = (0.28, 0, 0.12)      # V3: RR (the Reel and the story-ring macro both show the right-rear)

arch2 = D.lights.new('arch_uv_FL', 'POINT'); arch2.color = UV_C; arch2.energy = 0.0; arch2.shadow_soft_size = 0.05
ao2 = D.objects.new('arch_uv_FL', arch2); sc.collection.objects.link(ao2); ao2.parent = corner['FL'][0]; ao2.location = (-0.28, 0, 0.12)
fill2 = D.lights.new('wheel_fill_FL', 'POINT'); fill2.color = (1.0, 0.96, 0.90); fill2.energy = 0.0; fill2.shadow_soft_size = 0.25
fo2 = D.objects.new('wheel_fill_FL', fill2); sc.collection.objects.link(fo2); fo2.parent = corner['FL'][0]; fo2.location = (1.0, -0.6, 0.5)
# Dec 6: the wheel Reel (post clip 0, front-right) opens the segment on the match to A's bright silver crank pulley; unlit, the wheel read as a dark disc
# (mean 29 of 255 against A's 134). A neutral fill on that wheel, on in the macro post clip only.
# Dec 6 (the 1355/1356 join): the Reel's wheel rendered dark (rim-disc mean 37 of 255) against segment A's bright silver crank pulley (134). A point
# light 1.3 m off to the side did almost nothing (0.8 / 1.6 / 3.2 W: 40 / 40 / 42, the metal sends it away from the lens), so the wheel light is a soft
# spot from just above the lens axis (the Reel camera sits 3.1 m out from the hub), cone only as wide as the wheel so the tyre and the arch stay dark.
fill_fr = D.lights.new('wheel_fill_FR', 'SPOT'); fill_fr.color = (1.0, 0.97, 0.93); fill_fr.energy = 0.0; fill_fr.shadow_soft_size = 0.30
fill_fr.spot_size = 2 * math.atan(0.49 / 2.5); fill_fr.spot_blend = 0.45
ffo = D.objects.new('wheel_fill_FR', fill_fr); sc.collection.objects.link(ffo); ffo.parent = corner['RR'][0]; ffo.location = (-2.5, 0.0, 0.22)   # V3: on the Reel's right-rear wheel
ffo.rotation_euler = (-Vector(ffo.location)).to_track_quat('-Z', 'Y').to_euler()
REELFILL = float(arg('--reelfill', '0'))      # W; 0 = the clip as rendered on Dec 5. reel6.sh test renders stills at several levels and measures them
DISC_NODES = []            # V3: no brake-disc glow (car_v3 refuses an emitting disc)
# per-env look: (sky weights dusk/sunset/blue/day, sky strength, sun energy, sun color, sun rotation, key energy)
LOOK = {'city': (0, 0, 0, 0, 0.35, 0.0, (1, 1, 1), (78, 0, 215), 300),
        'canyon': (1, 0, 0, 0, 1.10, 3.5, (1.0, 0.58, 0.32), (78, 0, 215), 300),
        'salt': (1, 1, 0, 0, 1.00, 4.5, (1.0, 0.55, 0.30), (84, 0, 190), 160),
        'coast': (1, 1, 0.55, 0, 0.95, 1.3, (1.0, 0.50, 0.50), (74, 0, 200), 520),     # Dec 5: afterglow instead of full blue hour, a stronger warm-white key: the paint reads purple
        'town': (1, 1, 1, 1, 1.00, 4.2, (1.0, 0.80, 0.58), (70, 0, 35), 60)}
KEYCOL = {'coast': (1.0, 0.93, 0.86)}; KEYCOL0 = (0.92, 0.95, 1.0)
def look_at_t(t, env):
    """blended look for the current env (transitions under cover of the scroll / page / carousel / reflection)"""
    if SHOT == 'posts' or FORCE: a = b_ = LOOK[env]; u = 0
    elif env == 'city+canyon':
        u = T.smooth(T.T_SCROLL2 + 0.9, T.T_SCROLL2 + 2.5, t); a, b_ = LOOK['city'], LOOK['canyon']
    elif env == 'canyon' and t > T.T_PAGE0:
        u = T.smooth(66.4, 67.8, t); a, b_ = LOOK['canyon'], LOOK['salt']
    else: a = b_ = LOOK[env]; u = 0
    return tuple((x + (y - x) * u) if not isinstance(x, tuple) else tuple(xx + (yy - xx) * u for xx, yy in zip(x, y)) for x, y in zip(a, b_))

# ------------------------------------------------------------------ camera
cam_d = D.cameras.new('cam'); cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = T.SENSOR * (T.OVERSCAN if SHOT == 'feed' else 1.0); cam_d.clip_start = 0.02; cam_d.clip_end = 6000
cam = D.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_mode = 'QUATERNION'
def look_quat(p, l, up):
    f = (Vector(l) - Vector(p)).normalized(); u = Vector(up); r_ = f.cross(u).normalized(); u = r_.cross(f).normalized()
    return Matrix((r_, u, -f)).transposed().to_quaternion()

# ------------------------------------------------------------------ post-media clips (4:5): the funny posts, all our own renders
# k: (env, car s, cam pos rel car (dx, df, dz), look rel, lens, orbit deg over the clip, car rolling m/s, macro wheel)
POSTS = [('city', 260.0, (-3.9, -1.224, 0.364), (-0.78, -1.224, 0.364), 50.0, 0.0, 0.0, 'RR'),  # 0 @calipercore: the wheel Reel (clockwise). V3: the RIGHT-REAR wheel (A's f1355 is RR), camera on the axle axis (set from HUB_RR below)
         ('city', 330.0, (3.6, -5.2, 1.25), (0.0, -0.4, 0.75), 30.0, 10.0, 0.0, None),           # 1 @certifiednonbuyer: rear 3/4
         ('canyon', 1150.0, (-3.4, 4.6, 0.55), (0.0, 0.4, 0.62), 28.0, -6.0, 3.0, None),        # 2 @justlookingthanks911: low front 3/4
         ('salt', 1760.0, (6.4, -0.1, 0.9), (0.0, 0.0, 0.75), 35.0, 4.0, 2.0, None),            # 3 @wingbasedeconomy: profile, the wing
         ('town', 2520.0, (2.6, -5.4, 6.2), (0.0, -0.2, 0.4), 30.0, 6.0, 0.0, None),            # 4 @emotionalsupportgt3: parked outside, from above
         ('coast', 2200.0, (0.9, -3.2, 1.55), (0.0, -1.9, 1.15), 32.0, 8.0, 0.0, None),          # 5 @downforceforbreakfast: the wing from behind
         ('city', 420.0, (0.4, 6.5, 0.45), (0.0, 0.0, 0.55), 35.0, -5.0, 0.0, None)]            # 6 @emotionallyleasing911: nose on
CLIP = 48
REEL_STEP = math.radians(13.5)   # V3: the Reel's wheel, clockwise 13.5 deg/frame (car_v3 blur rule 'sharp'; 48 frames = 9 spoke periods, loops seamlessly); f1356 = +13.5 deg from the rest pose

SPIN_SIGN = 1.0
BLURRULE = arg('--blurrule'); BLUR_LOG = []        # 'F' or 'R': the axle in close-up for this job's frames
# ------------------------------------------------------------------ the per-frame state
def env_of(t):
    if SHOT == 'posts': return POSTS[min(int(t * FPS) // CLIP, len(POSTS) - 1)][0]
    return FORCE or T.env_at(t)
def apply(t):
    env = env_of(t); posts = SHOT == 'posts'
    if posts: sp, cam_s, z2 = 1.0, 0.0, 0.0
    else: sp = T.split(t); cam_s = T.car_s(t); z2 = T.scroll2(t)
    for o, (x0, w0, x1, w1, hf, s_row), half in TILES:
        x = x0 + (x1 - x0) * sp; wd = w0 + (w1 - w0) * sp
        if posts: g = 1.0
        else: g = T.rise_row(t, s_row)                       # Dec 5: the launch wave (was T.rise(t, s_row - cam_s))
        h = T.TILE_TOP + (hf - T.TILE_TOP) * g; bot = 1.34 * (1 - T.smooth(0.55, 1.0, sp))
        o.location = (x, -s_row, bot); o.scale = (wd, T.TILE, max(h - bot, 0.05))
    for fo, side, s_f in FRONTS:
        g = 1.0 if posts else min(1.0, T.rise_row(t, s_f))
        fo.location = (side * (13.35 - 2.5 - 0.03), -s_f, 0.25 - (1 - g) * 4.5); fo.hide_render = g < 0.02
    rz = 0.0 if posts else -8.0 + 8.0 * T.ease_io((T.m2v(t) - 3.5) / 0.85)
    for o in BOLL + POLES + HEADS: o.location.z = rz
    cz = z2 * 5.0; city_root.location.z = cz; cany_root.location.z = -T.GAP2 + z2 if not posts else 0.0
    for o in CITY_FLAT: o.hide_render = cz > 0.3
    show_city = env in ('city', 'city+canyon') and cz < 260
    show_cany = env in ('canyon', 'city+canyon') and (posts or t > T.T_SCROLL2 - 0.1) and (posts or t < 67.95)
    show_salt = env == 'salt' or (env == 'canyon' and not posts and t > 66.1)
    CITY.hide_render = not show_city; CANY.hide_render = not show_cany; SALT.hide_render = not show_salt
    COAST.hide_render = env != 'coast'; TOWN.hide_render = env != 'town'; ROAD.hide_render = env == 'town'
    for o in BEYOND: o.hide_render = (not posts) and t > 66.1
    pr = T.page_rise(t) if not posts else 0.0
    lift = 0.0 if t < 67.9 else 70.0 * T.ease_io((t - 67.9) / 1.1)          # once the camera is through, the page keeps scrolling up and away
    page_root.location.z = -76.0 * (1 - pr) + lift; PAGE.hide_render = posts or not (T.T_PAGE0 - 0.05 < t < 69.2) or env not in ('canyon', 'salt')
    ACT.hide_render = PAGE.hide_render or t > 68.0
    VAL['page'].outputs[0].default_value = T.smooth(66.75, 67.15, t)
    lk = look_at_t(t, env)
    SKY['dusk'].default_value, SKY['sunset'].default_value, SKY['blue'].default_value, SKY['day'].default_value = lk[0], lk[1], lk[2], lk[3]
    SKY['strength'].default_value = lk[4]; sun.energy = lk[5]; sun.color = lk[6]; so.rotation_euler = Euler(tuple(math.radians(a) for a in lk[7])); key.energy = lk[8]
    key.color = KEYCOL.get(env, KEYCOL0)
    e_ = 'salt' if (env == 'canyon' and not posts and t > 66.4) else ('city' if env == 'city+canyon' else env)
    f_, cc_, kc_ = CARSUN.get(e_, (1.0, None, None))
    sunc.energy = sun.energy * f_; sunc.color = cc_ or sun.color; soc.rotation_euler = so.rotation_euler.copy()
    if kc_: key.color = kc_; key.energy = key.energy * CARKEY_X
    # Dec 5, the instrumental's wheel pass (front-left): Ultraviolet leaks out through the spokes and pulses on the beat; a small neutral fill
    # keeps the yellow caliper yellow; the disc picks up a dull heat glow through the long brake (73.4 -> 80.0: 78 -> 25 m/s)
    if not posts:
        m2 = T.smooth(74.6, 75.4, t) * (1 - T.smooth(79.3, 80.0, t)); bph = ((t - T.T_LAUNCH) % 0.625) / 0.625
        arch2.energy = 1.6 * m2 * (0.45 + 0.55 * math.exp(-bph / 0.28)); fill2.energy = 0.5 * m2 * (1 - T.smooth(78.0, 78.7, t))     # t6: 2.5 / 1.0 washed the wheel and the paint pink
        heat = T.smooth(75.0, 78.6, t) * (1 - T.smooth(80.2, 81.4, t))
    else: arch2.energy = 0.0; fill2.energy = 0.0; heat = 0.0
    for nd_ in DISC_NODES: nd_.inputs['Emission Strength'].default_value = 0.10 * heat      # t6: 0.30 read as an orange-painted disc; a dull warmth only (stylized: this brake would not make a ceramic disc glow)
    VAL['rmode'].outputs[0].default_value = {'city': 0.0, 'canyon': 0.0, 'city+canyon': 0.0, 'salt': 2.0, 'coast': 3.0, 'town': 3.0}[env]
    m_ = (T.smooth(64.5, 64.9, t) * (1 - T.smooth(66.3, 66.7, t))) if not posts else (1.0 if POSTS[min(int(t * FPS) // CLIP, 6)][7] else 0.0)
    arch.energy = 6.0 * m_; fill_fr.energy = REELFILL * m_ if posts else 0.0
def handler(scene, *a):
    t = (scene.frame_current + scene.frame_subframe) / FPS; apply(t)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler)

# keyed: car, camera, the shader controls
if SHOT == 'feed': rng = (T.FH - 34, T.FH + 3)
elif SHOT == 'posts': rng = (0, CLIP * len(POSTS) - 1)
else: rng = (T.FH - 2, T.F1 - 1)
fr_arg = arg('--frames')
if fr_arg: a_, b_ = fr_arg.split('-'); rng = (int(a_), int(b_))
JOBS = [(j.split(':')[0], int(j.split(':')[1].split('-')[0]), int(j.split(':')[1].split('-')[1])) for j in arg('--jobs', '').split(',') if j]
if JOBS: rng = (min(j[1] for j in JOBS), max(j[2] for j in JOBS))
k0, k1 = rng[0] - 2, rng[1] + 2
for fr in range(k0, k1 + 1):
    t = fr / FPS
    if SHOT == 'posts':
        k = min(fr // CLIP, len(POSTS) - 1); j = fr - k * CLIP; env, cs0, cp, cl, lens, orb, roll, macro = POSTS[k]
        cs = cs0 + roll * j / FPS; cx = T.LANE_X
        root.location = (cx, -cs, 0.0); root.rotation_euler = (0, 0, 0); body.rotation_euler = (0, 0, 0)
        a = math.radians(orb) * (j / CLIP - 0.5); ca, sa = math.cos(a), math.sin(a)
        def rot(v): return (v[0] * ca - (-v[1]) * sa, -(v[0] * sa + (-v[1]) * ca), v[2])     # orbit about the car's vertical axis
        rp = rot(cp) if not macro else cp
        p = (cx + rp[0], -cs - rp[1], rp[2]); l = (cx + cl[0], -cs - cl[1], cl[2]); up = (0, 0, 1)
        for c, (hub, steer, spin) in corner.items():         # V3: car_v3 convention (+x = rolling forward); rolling posts at v / r per axle
            spin.rotation_euler = (REEL_STEP * (j + 1) if macro else cs / R_AXLE['F' if c[0] == 'F' else 'R'], 0, 0)
        if macro:                                            # the camera exactly on the wheel's axle axis: a true circle, centred
            C.view_layer.update(); hc = corner[macro][0].matrix_world.translation
            p = (hc.x - 3.12, hc.y, hc.z); l = (hc.x, hc.y, hc.z)
        VAL['cary'].outputs[0].default_value = -cs; VAL['wake'].outputs[0].default_value = 0.0
        VAL['load'].outputs[0].default_value = -1.0e6; VAL['tm'].outputs[0].default_value = 0.0             # post clips: everything loaded
    else:
        cs = T.car_s(t)
        root.location = (T.car_x(t), -cs, 0.0); root.rotation_euler = (0, 0, T.car_yaw(t))
        body.rotation_euler = (-T.car_pitch(t), -T.car_roll(t), 0)
        for c, (hub, steer, spin) in corner.items():         # V3: true rolling at v / r for each axle (front 0.347 m, rear 0.364 m), always forward
            spin.rotation_euler = (cs / R_AXLE['F' if c[0] == 'F' else 'R'], 0, 0)
        if BLURRULE:                                          # V3: the wheel macros follow car_v3.blur_rule (spokes smear to a clean disc, never strobe)
            rule = car_v3.blur_rule(max(T.car_v(t), 0.1), FPS, axle=BLURRULE, close_up=True); sc.render.motion_blur_shutter = rule['shutter']
            sc.render.keyframe_insert('motion_blur_shutter', frame=fr); BLUR_LOG.append((fr, rule['mode'], rule['shutter'], rule['steps']))
        p, l, up, lens = T.world_cam(t)
        if SHOT == 'feed': p, l, up, lens = (0.0, -cs, T.CAM_H0), (0.0, -cs, 0.0), (0.0, -1.0, 0.0), T.LENS0
        VAL['cary'].outputs[0].default_value = -cs; VAL['wake'].outputs[0].default_value = T.wake_len(t)
        VAL['swap'].outputs[0].default_value = (-cs + 30.0 - 260.0 * T.smooth(T.T_SCROLL2 + 0.7 + 0.0, T.T_SCROLL2 + 2.1, t)) if t > T.T_SCROLL2 + 0.5 else 5000.0
        VAL['load'].outputs[0].default_value = -T.s_load(t); VAL['tm'].outputs[0].default_value = t
    for ob in [root, body] + [corner[c][2] for c in corner]:
        ob.keyframe_insert('location', frame=fr); ob.keyframe_insert('rotation_euler', frame=fr)
    cam.location = p; cam.rotation_quaternion = look_quat(p, l, up); cam_d.lens = lens
    cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_quaternion', frame=fr); cam_d.keyframe_insert('lens', frame=fr)
    for k_ in ('cary', 'wake', 'swap', 'load', 'tm'): VAL[k_].outputs[0].keyframe_insert('default_value', frame=fr)
for idb in [o for o in D.objects] + [cam_d, CTRL]:
    ad = getattr(idb, 'animation_data', None)
    if ad and ad.action:
        try:
            fcs = list(ad.action.fcurves)
        except Exception:
            fcs = [fc for lay in getattr(ad.action, 'layers', []) for st in lay.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        # posts clips jump between setups: constant interpolation at the clip seams is irrelevant (each clip renders its own frames)

RES = int(arg('--res', '1280'))
if SHOT == 'feed': sc.render.resolution_x, sc.render.resolution_y = 1600, int(round(1600 * T.UI_H / T.UI_W))
elif SHOT == 'posts': sc.render.resolution_x, sc.render.resolution_y = 768, 960; cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = T.SENSOR * 1.25 * 0.8
else: sc.render.resolution_x, sc.render.resolution_y = RES, RES * 9 // 16
if SHOT == 'posts': cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = T.SENSOR * 0.8
sc.frame_start, sc.frame_end = rng; sc.frame_step = int(arg('--step', '1')); sc.render.fps = FPS; sc.frame_set(rng[0]); apply(rng[0] / FPS)
sc.render.engine = 'BLENDER_EEVEE'; ee = sc.eevee
for attr, v in (('taa_render_samples', 12 if not TEST else 6), ('use_raytracing', True), ('use_shadows', True)):
    try: setattr(ee, attr, v)
    except Exception as ex: print('eevee', attr, ex)
sc.render.use_motion_blur = SHOT in ('main', 'feed')      # posts: no blur (each clip's keys jump from the previous clip's set-up: blur smeared the first frame; the Reel's 13.5 deg/frame is 'sharp')
if not BLURRULE: sc.render.motion_blur_shutter = 0.5
if arg('--mbsteps'):                                  # Dec 5: more time steps = a wheel at speed is a smooth blur, not three ghost wheels
    try: ee.motion_blur_steps = int(arg('--mbsteps'))
    except Exception as ex: print('mbsteps', ex)
if BLURRULE and BLUR_LOG:
    stp = max(b[3] for b in BLUR_LOG)
    try: ee.motion_blur_steps = max(stp, int(arg('--mbsteps', '1')))
    except Exception as ex: print('blur steps', ex)
    print('BLURRULE', BLURRULE, 'modes', sorted({b[1] for b in BLUR_LOG}), 'shutter', min(b[2] for b in BLUR_LOG), '-', max(b[2] for b in BLUR_LOG), 'steps', stp)
try: sc.render.motion_blur_position = 'CENTER'
except Exception: pass
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.6
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.quality = 93
if '--resume' in argv: sc.render.use_overwrite = False; sc.render.use_placeholder = False
out = os.path.join(HERE, 'frames', SHOT + (('_' + FORCE) if FORCE else '') + ('2x' if arg('--pct') else '') + ('_test' if TEST else ''))
if arg('--pct'): sc.render.resolution_percentage = int(arg('--pct')); os.makedirs(out, exist_ok=True)
sc.render.filepath = os.path.join(out, '#####')
if '--spinprobe' in argv:
    # which way do the wheels turn? omega (world) from two keyed frames; rolling forward along -Y needs omega.x > 0
    for fr in (rng[0], rng[0] + 1):
        sc.frame_set(fr)
        if fr == rng[0]: M0 = corner['FR'][2].matrix_world.to_3x3().copy(); y0_ = root.matrix_world.translation.y
        else: M1 = corner['FR'][2].matrix_world.to_3x3().copy(); y1_ = root.matrix_world.translation.y
    q = (M1 @ M0.inverted()).to_quaternion(); ax, an = q.to_axis_angle()
    print('SPINPROBE frames', rng[0], rng[0] + 1, 'car dy %.3f' % (y1_ - y0_), 'omega axis (%.2f %.2f %.2f) angle %.1f deg' % (ax.x, ax.y, ax.z, math.degrees(an)), 'FORWARD' if ax.x * an > 0 and y1_ < y0_ else 'check', 'SPIN_SIGN', SPIN_SIGN)
    names = sorted({o.name for o in CAR_OBJS}); print('CAR OBJECTS', len(names), '|'.join(names)[:6000])
    print('DISC MATS', [(dm_.name, len([o for o in D.objects if o.type == 'MESH' and any(ms_.material == dm_ for ms_ in o.material_slots)])) for dm_ in {ms_.material for c_ in corner for ms_ in D.objects['Brake disc • ' + c_].material_slots if ms_.material}])
    print('CAR MATERIALS', '|'.join(sorted({ms_.material.name for o in CAR_OBJS for ms_ in o.material_slots if ms_.material}))[:4000])
    sc.frame_set(rng[0])
if '--probe' in argv:
    from bpy_extras.object_utils import world_to_camera_view as w2c
    for fr in range(rng[0], rng[1] + 1, sc.frame_step):
        sc.frame_set(fr); hub = corner['FR'][0].matrix_world.translation; v = w2c(sc, cam, hub)
        print('PROBE', fr, 'cam', tuple(round(x, 3) for x in cam.matrix_world.translation), 'FRhub', tuple(round(x, 3) for x in hub), 'px', round(v.x, 3), round(v.y, 3), 'car', tuple(round(x, 2) for x in root.matrix_world.translation))
    sc.frame_set(rng[0])
    if '--probe-only' in argv: sys.exit(0)
if '--mirrorprobe' in argv:
    from bpy_extras.object_utils import world_to_camera_view as w2c
    for fr in [int(x) for x in arg('--mirrorprobe').split(',')]:
        sc.frame_set(fr); M = root.matrix_world
        L_ = w2c(sc, cam, M @ Vector((0.9, 0, 0.6))); R_ = w2c(sc, cam, M @ Vector((-0.9, 0, 0.6))); F_ = w2c(sc, cam, M @ Vector((0, -2.0, 0.6))); B_ = w2c(sc, cam, M @ Vector((0, 2.0, 0.6)))
        print('MIRROR', fr, 'carLeft x %.3f carRight x %.3f front x %.3f rear x %.3f' % (L_.x, R_.x, F_.x, B_.x), 'cam', tuple(round(v, 2) for v in cam.matrix_world.translation), 'scale', tuple(round(v, 3) for v in cam.matrix_world.to_scale()), 'res', sc.render.resolution_x, sc.render.resolution_y)
    sys.exit(0)
if '--save' in argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'data', f'wB_{SHOT}.blend'))
print('WB READY', SHOT, FORCE, rng, sc.render.resolution_x, sc.render.resolution_y, 'R_WHEEL', round(R_WHEEL, 3))
if arg('--p3'): exec(open(os.path.join(HERE, arg('--p3'))).read()); sys.stdout.flush(); os._exit(0)   # Phase 3 look hook (f2)
if JOBS:
    if '--resume' in argv: sc.render.use_overwrite = False; sc.render.use_placeholder = False
    for env, a_, b_ in JOBS:
        FORCE = None if env == 'main' else env; sc.frame_start, sc.frame_end = a_, b_; sc.frame_set(a_)
        od = os.path.join(HERE, 'frames', (arg('--out', 'main') + ('' if env == 'main' else '_' + env))); os.makedirs(od, exist_ok=True)
        sc.render.filepath = os.path.join(od, '#####'); bpy.ops.render.render(animation=True)
        print('JOB DONE', env, a_, b_, od)
    sys.exit(0)
if '--extras' in argv or '--extras-only' in argv:   # main + the env overlaps the 2D moments need
    if '--extras-only' not in argv: bpy.ops.render.render(animation=True)
    for env, a_, b_ in (('salt', 2100, 2112), ('coast', 2089, 2099), ('coast', 2420, 2426), ('town', 2414, 2419)):
        FORCE = env; sc.frame_start, sc.frame_end = a_, b_; sc.frame_set(a_)
        sc.render.filepath = os.path.join(HERE, 'frames', 'main_' + env, '#####'); bpy.ops.render.render(animation=True)
        print('EXTRA', env, a_, b_)
    sys.exit(0)
