"""refine_F2 (Dec 12 2026): the final chorus 5237-5930 rebuilt as Astra's "The world is her scroll wheel".

One Blender scene, one camera keyed shot by shot (13 shots on the measured music; table SHOTS below). The car drives -y from the
origin (front = -y, as car_v3); the world is built in pieces that scroll like feed items:
  A  the launch item: black glass under the dark hall, lane dashes that stretch back like a pulled feed (launch hold) and snap
     back on the release; coffered monumental walls (refine_F's arch_c2 kit) whose rooms light up when the feed refreshes.
  B  the verse-2 town (cut1_C's street, baked static by town/c_world_p3.py --savebake): rises in a wave as A is dismissed;
     its windows light in a wave and all go dark but one on "the house gets quiet".
  C  the drum: a sheet of lit coffered rooms (arch_c2._bay) + standing slabs, bent by ONE Simple Deform (Bend) from flat to a
     closed cylinder (R 30 m) over gears 3-4; the hero's lane leaves the floor and climbs the wall (helix); the upper road (a
     ribbon) peels off the opposite wall with a linked twin car upside down on it: roof to roof on "Porsche"; peels away on "market".
Args: --fr A-B | --list a,b  --res 1920 --spp 96 --noise 0.03 --cpu --threads N --tag t --out DIR --norender --save X.blend
"""
import bpy, sys, os, math, time, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion

try: sys.stdout.reconfigure(line_buffering=True)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FILM = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet'; B = FILM + '/build'
PH = '~/Projects/deadletter-studio/assets/polyhaven'
sys.path.insert(0, B + '/phase3/car'); sys.path.insert(0, B + '/phase3/look'); sys.path.insert(0, B + '/cut2/work/F')
import arch_c2 as ARC
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
_CARA = arg('--car', 'p4' if os.path.exists(B + '/phase3/car/CAR_P4_READY') else 'p3')
if _CARA == 'p4': import car_p4 as CARM
else: import car_p3 as CARM
import look_p3 as P3
D = bpy.data; C = bpy.context; sc = C.scene; T0 = time.time()
def log(*a): print(f'[F2 {time.time() - T0:5.0f}s]', *a, flush=True)
FPS = 30
if arg('--list'): FRAMES = [int(x) for x in arg('--list').split(',')]
else:
    a_, b_ = (int(x) for x in arg('--fr', '5237-5930').split('-')); FRAMES = list(range(a_, b_ + 1, int(arg('--step', '1'))))
RES = int(arg('--res', '1920')); TAG = arg('--tag', 't')
F0, F1 = 5237, 5930
KA, KB = max(F0 - 2, min(FRAMES) - 3), min(F1 + 2, max(FRAMES) + 3)

# ------------------------------------------------------------------------------------------------ the music (measured, master frames)
# words (Nov 19 ASR + 5.5 ms) and the backing stems: drop 1 5343-5385, drop 2 5413-5442 (drums back 5442, bass 5460)
SHOTS = [  # name, first, last
    ('S1_hall_dark', 5237, 5292), ('S2_squat', 5293, 5329), ('S3_launch_hold', 5330, 5385), ('S4_release', 5386, 5411),
    ('S5_slowmo', 5412, 5441), ('S6_seam', 5442, 5461), ('S7_dismiss', 5462, 5499), ('S7b_rise', 5500, 5536), ('S8_town', 5537, 5611),
    ('S9_canyon', 5612, 5686), ('S10_curl', 5687, 5761), ('S11_wall', 5762, 5836), ('S12_roof', 5837, 5893), ('S13_peel', 5894, 5930)]
def shot_of(f):
    for n, a, b in SHOTS:
        if a <= f <= b: return n, a, b
    return (SHOTS[0] if f < F0 else SHOTS[-1])
CUTS = [a for n, a, b in SHOTS[1:]] + [5312, 5343]          # camera cuts inside shots: S2 2D insert -> macro at 5312; S3 wheel -> hold at 5343
CUTS = sorted(set(CUTS))
F_RELEASE, F_G2, F_ONE2, F_G3, F_G4, F_PORSCHE, F_MARKET = 5386, 5442, 5462, 5612, 5762, 5873, 5894

def ss(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def win(f, a, b): return ss((f - a) / max(1e-6, b - a))
def lerp(a, b, t): return a + (b - a) * t

# ------------------------------------------------------------------------------------------------ motion: world clock, speed, distance
SUB = 10
fgrid = np.arange((F0 - 40) * SUB, (F1 + 40) * SUB + 1) / SUB
def clock_rate(f):                                       # world seconds per frame / (1/30): slow motion through drop 2
    return 1.0 - 0.86 * ss((f - 5410) / 8.0) * (1 - ss((f - 5434) / 8.0))
def vel(f):                                              # m/s of world time
    if f < F_RELEASE: return 0.0
    v = 31.0 * (1 - math.exp(-(f - F_RELEASE) / 5.0)) + 3.0 * ss((f - 5398) / 14)
    v += 6.0 * ss((f - F_G2) / 10) + 8.0 * ss((f - F_ONE2) / 90)
    v += 7.0 * ss((f - F_G3) / 14) + 3.0 * ss((f - 5640) / 100)
    v += 6.0 * ss((f - F_G4) / 16) + 2.0 * ss((f - 5800) / 100)
    return v
rate = np.array([clock_rate(f) for f in fgrid]); vv = np.array([vel(f) for f in fgrid])
dsdf = vv * rate / FPS
S_ARR = np.concatenate([[0.0], np.cumsum(0.5 * (dsdf[1:] + dsdf[:-1]) / SUB)])
S_ARR -= np.interp(F_RELEASE, fgrid, S_ARR)
def s_car(f): return float(np.interp(f, fgrid, S_ARR))
def v_app(f): return float(np.interp(f, fgrid, dsdf)) * FPS          # apparent speed (m per real second)
log('distance at', {k: round(s_car(k), 1) for k in (5386, 5412, 5442, 5462, 5537, 5612, 5687, 5762, 5837, 5873, 5930)})

# ------------------------------------------------------------------------------------------------ the drum: geometry and the hero's lane
R = float(arg('--R', '30.0')); CIRC = 2 * math.pi * R
Y_C0 = -s_car(F_G3) + 40.0                                # the drum sheet starts a little behind where the car is at gear 3
Y_C1 = Y_C0 - 1450.0
def bend_deg(f):                                          # the fold: flat -> canyon -> overhead -> closed on gear 4
    a = 115.0 * win(f, 5614, 5686)
    a += 205.0 * win(f, 5690, 5758)
    a += 40.0 * win(f, 5752, 5776)
    return min(360.0, a)
Y_HEL0 = -s_car(5784); Y_HEL1 = -s_car(5834)              # the hero's lane climbs the right wall between these y (world)
TH_MAX = math.radians(float(arg('--thmax', '90')))
def theta_of_y(y):                                        # hero lane angle (0 = floor, + toward the +x wall)
    if y >= Y_HEL0: return 0.0
    if y <= Y_HEL1: return TH_MAX
    return TH_MAX * ss((Y_HEL0 - y) / (Y_HEL0 - Y_HEL1))
def tube_rot(th): return Matrix.Rotation(-th, 3, 'Y')     # tube-local (lane at the floor) -> world, about the axis (0, y, R)
def tube_to_world(p, th):
    p = Vector(p); a = Vector((0.0, p.y, R)); return a + tube_rot(th) @ (p - a)

def hero_frame(f):
    """origin on the road under the car centre, forward, up (world)"""
    s = s_car(f); y = -s
    if f < F_G4 + 10 or y >= Y_HEL0:
        return Vector((0, y, 0)), Vector((0, -1, 0)), Vector((0, 0, 1))
    th = theta_of_y(y); dy = 0.25
    p0 = tube_to_world((0, y + dy, 0), theta_of_y(y + dy)); p1 = tube_to_world((0, y - dy, 0), theta_of_y(y - dy))
    o = tube_to_world((0, y, 0.02), th); fw = (p1 - p0).normalized(); up = tube_rot(th) @ Vector((0, 0, 1))
    fw = (fw - up * fw.dot(up)).normalized(); return o, fw, up
def frame_mat(o, fw, up):
    left = up.cross(fw).normalized(); m = Matrix.Identity(4)
    for i in range(3): m[i][0], m[i][1], m[i][2] = left[i], -fw[i], up[i]
    m.translation = o; return m

# ------------------------------------------------------------------------------------------------ clear, car
for o in list(D.objects): D.objects.remove(o, do_unlink=True)
CAR = CARM.setup(); root, body = CAR['root'], CAR['body']; BODY0 = body.location.copy(); body.rotation_mode = 'XYZ'
root.rotation_mode = 'QUATERNION'
log('car', CARM.__name__, len(CAR['meshes']), 'meshes')
try: CARM.drl(True, float(arg('--drl', '5.0')))
except Exception as ex: log('drl', ex)

# brake / tail lamps: the rear light guides get a red emissive copy of their material (strength keyed)
TAIL = D.materials.new('F2_tail'); TAIL.use_nodes = True; _b = TAIL.node_tree.nodes['Principled BSDF']
_b.inputs['Base Color'].default_value = (0.35, 0.01, 0.01, 1); _b.inputs['Roughness'].default_value = 0.25
_b.inputs['Emission Color'].default_value = (1.0, 0.03, 0.02, 1); _b.inputs['Emission Strength'].default_value = 6.0
TAILK = _b.inputs['Emission Strength']
n_tail = 0
for o in CAR['meshes']:
    for sl in o.material_slots:
        if sl.material and sl.material.name.startswith('Unlit satin acrylic light guide'):
            cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
            if min(c.y for c in cs) > 1.4: sl.link = 'OBJECT'; sl.material = TAIL; n_tail += 1
log('tail lamp slots', n_tail)

def body_pose(f):
    """dz, pitch (rad; + = nose down) of the body on its springs"""
    sq = 0.0
    sq += -0.022 * win(f, 5300, 5328) * (1 - win(f, F_RELEASE, F_RELEASE + 3))            # the launch squat (rear down, nose up)
    sq += -0.030 * win(f, F_RELEASE, F_RELEASE + 2) * (1 - win(f, F_RELEASE + 4, F_RELEASE + 26))   # the hit
    for g in (F_G2, F_G3, F_G4):                                                      # each shift: a dip then a squat
        sq += 0.010 * win(f, g - 2, g) * (1 - win(f, g, g + 3)) - 0.012 * win(f, g + 2, g + 5) * (1 - win(f, g + 6, g + 20))
    hum = 0.0015 * math.sin(f * 2.1) * (1 if 5343 <= f < F_RELEASE else 0)               # the engine at the limiter on launch control
    return -abs(sq) * 0.6 + hum, sq

# ------------------------------------------------------------------------------------------------ the twin (linked duplicate: same meshes, same materials)
TW = {}
def dup_tree(o, parent):
    c = o.copy(); C.scene.collection.objects.link(c); c.parent = parent; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    if c.animation_data: c.animation_data_clear()
    TW[o.name] = c
    for ch in o.children: dup_tree(ch, c)
    return c
twin = dup_tree(root, None); twin.name = 'TWIN_ROOT'; twin.rotation_mode = 'QUATERNION'
TWIN_MESHES = [o for o in TW.values() if o.type == 'MESH']
log('twin objects', len(TW))

# ------------------------------------------------------------------------------------------------ materials
def nodes(m): return m.node_tree.nodes, m.node_tree.links
def mmath(N, L, op, a, b=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if hasattr(v, 'is_linked') or hasattr(v, 'links'): L.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]

# the haze: every set surface mixes toward a keyed colour with camera distance (one group, keyed per frame)
HZ = D.node_groups.new('F2_haze', 'ShaderNodeTree')
HZ.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); HZ.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
_hn = HZ.nodes; _hl = HZ.links; _gi = _hn.new('NodeGroupInput'); _go = _hn.new('NodeGroupOutput')
_cd = _hn.new('ShaderNodeCameraData')
HZ_D0 = _hn.new('ShaderNodeValue'); HZ_D0.name = 'HZ_D0'; HZ_D0.outputs[0].default_value = 40.0
HZ_L = _hn.new('ShaderNodeValue'); HZ_L.name = 'HZ_L'; HZ_L.outputs[0].default_value = 400.0
HZ_K = _hn.new('ShaderNodeValue'); HZ_K.name = 'HZ_K'; HZ_K.outputs[0].default_value = 0.0
HZ_C = _hn.new('ShaderNodeRGB'); HZ_C.name = 'HZ_C'; HZ_C.outputs[0].default_value = (0.05, 0.04, 0.08, 1)
_d = mmath(_hn, _hl, 'MAXIMUM', mmath(_hn, _hl, 'SUBTRACT', _cd.outputs['View Distance'], HZ_D0.outputs[0]), 0.0)
_e = mmath(_hn, _hl, 'EXPONENT', mmath(_hn, _hl, 'DIVIDE', mmath(_hn, _hl, 'MULTIPLY', _d, -1.0), HZ_L.outputs[0]))
_fac = mmath(_hn, _hl, 'MULTIPLY', mmath(_hn, _hl, 'SUBTRACT', 1.0, _e), HZ_K.outputs[0])
_em = _hn.new('ShaderNodeEmission'); _hl.new(HZ_C.outputs[0], _em.inputs['Color'])
_mx = _hn.new('ShaderNodeMixShader'); _hl.new(_fac, _mx.inputs[0]); _hl.new(_gi.outputs[0], _mx.inputs[1]); _hl.new(_em.outputs[0], _mx.inputs[2])
_hl.new(_mx.outputs[0], _go.inputs[0])
def hazed(m):
    N, L = nodes(m); out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    if not out.inputs['Surface'].is_linked: return m
    src = out.inputs['Surface'].links[0].from_socket; g = N.new('ShaderNodeGroup'); g.node_tree = HZ
    L.new(src, g.inputs[0]); L.new(g.outputs[0], out.inputs['Surface']); return m

def glass_floor(name, tile=(8.0, 10.0), rough=0.07, tone=0.012):
    """black glass: near-black polished stone with matte groove seams on a 4:5 (post) grid, object coords"""
    m = D.materials.new(name); m.use_nodes = True; N, L = nodes(m); b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    def groove(axis, per, w):
        fr = mmath(N, L, 'FRACT', mmath(N, L, 'DIVIDE', sp.outputs[axis], per)); d_ = mmath(N, L, 'MINIMUM', fr, mmath(N, L, 'SUBTRACT', 1.0, fr))
        return mmath(N, L, 'LESS_THAN', mmath(N, L, 'MULTIPLY', d_, per), w)
    g = mmath(N, L, 'MAXIMUM', groove('X', tile[0], 0.03), groove('Y', tile[1], 0.03))
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 4; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    rr = mmath(N, L, 'ADD', mmath(N, L, 'MULTIPLY', nz.outputs['Fac'], rough * 1.6), rough * 0.3)
    L.new(mmath(N, L, 'ADD', rr, mmath(N, L, 'MULTIPLY', g, 0.55)), b.inputs['Roughness'])
    cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; L.new(g, cm.inputs['Factor']); cm.inputs['A'].default_value = (tone, tone, tone * 1.06, 1)
    cm.inputs['B'].default_value = (tone * 0.4, tone * 0.4, tone * 0.45, 1); L.new(cm.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Specular IOR Level'].default_value = 0.6; b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.02
    return hazed(m)

def paint_mat(name, col=(0.75, 0.74, 0.70), rough=0.45):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; return hazed(m)

def thin_glass(name):
    m = D.materials.new(name); m.use_nodes = True; N, L = nodes(m)
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.86, 0.89, 0.88, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.02; fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.52
    mx = N.new('ShaderNodeMixShader'); L.new(mmath(N, L, 'MULTIPLY', fr.outputs[0], 0.7), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface']); return hazed(m)

def rk_attr(N):
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'rk'; return a.outputs['Fac']
# room light control (zone A and the drum share it): ROOMK keyed (0 = all dark), ROOMW = the wave front (world y): rooms ahead of
# the front (y < front) are lit. Each object carries its own copy of the material so A and C are keyed separately.
FEED3 = json.load(open(B + '/cut1/work/F/data/feed3_cells.json')); ATLAS = B + '/cut1/work/F/data/atlas_feed3.png'
NC, NR = FEED3['grid']; CELLS = list(range(len(FEED3['ids'])))
CELLS += [FEED3['ids'].index(k) for k in ('a01', 'b03', 'c07', 'a04', 'b05', 'c03', 'a09', 'c04', 'a05') if k in FEED3['ids']]
def room_ctrl(N, L, ctl):
    """1 where this room is lit now: rk > 0.22 (some rooms stay dark) * K * (world y below the wave front)"""
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    wav = mmath(N, L, 'LESS_THAN', mmath(N, L, 'ADD', sp.outputs['Y'], mmath(N, L, 'MULTIPLY', rk_attr(N), 6.0)), ctl['W'])
    return mmath(N, L, 'MULTIPLY', mmath(N, L, 'MULTIPLY', mmath(N, L, 'GREATER_THAN', rk_attr(N), 0.22), ctl['K']), wav)
def ctl_nodes(N, tag):
    k = N.new('ShaderNodeValue'); k.name = 'ROOMK'; k.outputs[0].default_value = 1.0
    w = N.new('ShaderNodeValue'); w.name = 'ROOMW'; w.outputs[0].default_value = 1e6
    return dict(K=k.outputs[0], W=w.outputs[0], kn=k, wn=w)
ROOM_CTLS = {}
def print_mat(tag, prk=1.3):
    m = D.materials.new('F2_print_' + tag); m.use_nodes = True; N, L = nodes(m); b = N['Principled BSDF']; ctl = ctl_nodes(N, tag)
    t_ = N.new('ShaderNodeTexImage'); t_.image = D.images.load(ATLAS, check_existing=True); t_.extension = 'EXTEND'
    uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap'; L.new(uvn.outputs[0], t_.inputs['Vector'])
    L.new(t_.outputs['Color'], b.inputs['Base Color']); L.new(t_.outputs['Color'], b.inputs['Emission Color']); b.inputs['Roughness'].default_value = 0.45
    on = mmath(N, L, 'ADD', 0.12, mmath(N, L, 'MULTIPLY', room_ctrl(N, L, ctl), 0.88))
    L.new(mmath(N, L, 'MULTIPLY', on, prk), b.inputs['Emission Strength']); ROOM_CTLS.setdefault(tag, []).append(ctl); return hazed(m)
def lamp_mat(tag, k=5.0):
    m = D.materials.new('F2_lamp_' + tag); m.use_nodes = True; N, L = nodes(m); ctl = ctl_nodes(N, tag)
    for n in list(N):
        if n.type != 'VALUE': N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    rp = N.new('ShaderNodeValToRGB'); E = rp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (1.0, 0.58, 0.30, 1); E[1].position = 1.0; E[1].color = (1.0, 0.86, 0.66, 1); e_ = E.new(0.5); e_.color = (1.0, 0.72, 0.45, 1)
    L.new(rk_attr(N), rp.inputs['Fac']); L.new(rp.outputs['Color'], em.inputs['Color'])
    L.new(mmath(N, L, 'MULTIPLY', room_ctrl(N, L, ctl), mmath(N, L, 'MULTIPLY', k, mmath(N, L, 'ADD', 0.6, mmath(N, L, 'MULTIPLY', rk_attr(N), 0.7)))), em.inputs['Strength'])
    L.new(em.outputs[0], out.inputs['Surface']); ROOM_CTLS.setdefault(tag, []).append(ctl); return hazed(m)
def street_lens(tag, k=90.0):
    m = D.materials.new('F2_lens_' + tag); m.use_nodes = True; N, L = nodes(m)
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.80, 0.58, 1)
    kn = N.new('ShaderNodeValue'); kn.name = 'LENSK'; kn.outputs[0].default_value = k; L.new(kn.outputs[0], em.inputs['Strength'])
    L.new(em.outputs[0], out.inputs['Surface']); return hazed(m)
_ct = (0.17, 0.168, 0.166)
M_CONC = hazed(P3._ph_material('F2_conc', 'concrete_wall_006', tuple(c / 0.35 for c in _ct), 0.25, 0.55, 0.95, 0.6, 'UV')[0])
M_BRZ = hazed(P3.mat_bronze('F2_bronze', tone=(0.11, 0.07, 0.04), rough=0.28))
M_GLASS = thin_glass('F2_glass')
M_PLAS = hazed(P3._ph_material('F2_plaster', 'painted_plaster_wall', (0.10, 0.092, 0.085), 0.35, 0.51, 0.6, 0.25, 'UV')[0])
M_WOOD = hazed(P3._ph_material('F2_wood', 'dark_paneled_wood', (0.55, 0.5, 0.45), 0.4, 0.35, 0.6, 0.3, 'UV')[0])
M_POLE = hazed(P3.mat_bronze('F2_pole', tone=(0.05, 0.036, 0.026), rough=0.36))
def arch_mats(tag, prk=1.3, lk=5.0): return [M_CONC, M_BRZ, M_GLASS, M_PLAS, M_WOOD, print_mat(tag, prk), lamp_mat(tag, lk), M_BRZ, M_POLE, street_lens(tag)]

def mesh_from(name, P, faces, mats=None, matidx=None, uv=None, attrs=None, coll=None):
    me = D.meshes.new(name); nv = len(P); faces = np.asarray(faces, dtype=np.int64)
    me.vertices.add(nv); me.vertices.foreach_set('co', np.asarray(P, dtype=np.float32).ravel())
    nl = faces.shape[1]
    me.loops.add(len(faces) * nl); me.loops.foreach_set('vertex_index', faces.ravel().astype(np.int32))
    me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', (np.arange(len(faces)) * nl).astype(np.int32))
    me.update(calc_edges=True); me.validate(verbose=False)
    for m_ in (mats or []): me.materials.append(m_)
    if matidx is not None: me.polygons.foreach_set('material_index', np.asarray(matidx, dtype=np.int32))
    if uv is not None:
        ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', np.asarray(uv, dtype=np.float32).ravel())
    for k, (dom, arr) in (attrs or {}).items():
        a = me.attributes.new(k, 'FLOAT', dom); a.data.foreach_set('value', np.asarray(arr, dtype=np.float32))
    o = D.objects.new(name, me); (coll or sc.collection).objects.link(o)
    for p in me.polygons: p.use_smooth = False
    return o

def q_to_mesh(name, q, mats, coll=None):
    P = np.concatenate(q.P); F = np.array(q.F, dtype=np.int64)
    return mesh_from(name, P, F, mats, np.array(q.M), np.concatenate(q.UV), {'rk': ('FACE', np.array(q.RK))}, coll)

def coll(name):
    c = D.collections.new(name); sc.collection.children.link(c); return c

# ------------------------------------------------------------------------------------------------ A: the launch item
CA = coll('A_launch')
EA = D.objects.new('A_root', None); CA.objects.link(EA)                        # A slides back / sinks on its dismissal (keyed)
M_FLOOR = glass_floor('F2_blackglass')
fl = mesh_from('A_floor', [(-420, 700, 0.003), (420, 700, 0.003), (420, -1400, 0.003), (-420, -1400, 0.003)], [(0, 1, 2, 3)], [M_FLOOR], coll=CA); fl.parent = EA
# the floor is cut by the seam in its own (object) y: visible only where y > cut (A_CUT keyed); beyond the cut, transparent
_N, _L = nodes(M_FLOOR); _out = [n for n in _N if n.type == 'OUTPUT_MATERIAL'][0]; _src = _out.inputs['Surface'].links[0].from_socket
_cutv = _N.new('ShaderNodeValue'); _cutv.name = 'A_CUT'; _cutv.outputs[0].default_value = -1e6
_tc = _N.new('ShaderNodeTexCoord'); _sp = _N.new('ShaderNodeSeparateXYZ'); _L.new(_tc.outputs['Object'], _sp.inputs[0])
_keep = mmath(_N, _L, 'GREATER_THAN', _sp.outputs['Y'], _cutv.outputs[0])
_tr = _N.new('ShaderNodeBsdfTransparent'); _mx = _N.new('ShaderNodeMixShader'); _L.new(_keep, _mx.inputs[0]); _L.new(_tr.outputs[0], _mx.inputs[1]); _L.new(_src, _mx.inputs[2])
_L.new(_mx.outputs[0], _out.inputs['Surface'])
A_CUT = _cutv
M_SLAB = P3._ph_material('F2_slab', 'concrete_wall_006', tuple(c / 0.35 for c in (0.06, 0.059, 0.058)), 0.25, 0.6, 0.95, 0.6, 'Object')[0]
_N, _L = nodes(M_SLAB); _out = [n for n in _N if n.type == 'OUTPUT_MATERIAL'][0]; _src = _out.inputs['Surface'].links[0].from_socket
_tc = _N.new('ShaderNodeTexCoord'); _sp = _N.new('ShaderNodeSeparateXYZ'); _L.new(_tc.outputs['Object'], _sp.inputs[0])
_cv = _N.new('ShaderNodeValue'); _cv.name = 'A_CUT2'; _cv.outputs[0].default_value = -1e6
_keep = mmath(_N, _L, 'GREATER_THAN', _sp.outputs['Y'], _cv.outputs[0])
_tr = _N.new('ShaderNodeBsdfTransparent'); _mx = _N.new('ShaderNodeMixShader'); _L.new(_keep, _mx.inputs[0]); _L.new(_tr.outputs[0], _mx.inputs[1]); _L.new(_src, _mx.inputs[2])
_L.new(_mx.outputs[0], _out.inputs['Surface']); A_CUT2 = _cv
SX, SZ = 64.0, 4.0
slab = mesh_from('A_slab', [(-SX, 700, 0.0), (SX, 700, 0.0), (SX, -1400, 0.0), (-SX, -1400, 0.0), (-SX, 700, -SZ), (SX, 700, -SZ), (SX, -1400, -SZ), (-SX, -1400, -SZ)],
                 [(0, 3, 7, 4), (1, 5, 6, 2), (4, 7, 6, 5), (0, 4, 5, 1)], [M_SLAB], coll=CA); slab.parent = EA
fl.data.vertices.foreach_set('co', np.array([(-SX, 700, 0.003), (SX, 700, 0.003), (SX, -1400, 0.003), (-SX, -1400, 0.003)], dtype=np.float32).ravel())
_ys = -s_car(F_ONE2) + 1.3
cap = mesh_from('A_cap', [(-SX, _ys, 0.0), (SX, _ys, 0.0), (SX, _ys, -SZ), (-SX, _ys, -SZ)], [(0, 1, 2, 3)], [M_SLAB], coll=CA); cap.parent = EA
# the seam itself: a violet light line in the glass (a real light strip), races from ahead to the rear wheel (S6), rides A after
M_SEAM = D.materials.new('F2_seam'); M_SEAM.use_nodes = True; _N, _L = nodes(M_SEAM)
for n in list(_N): _N.remove(n)
_o = _N.new('ShaderNodeOutputMaterial'); _e = _N.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = (0.42, 0.16, 1.0, 1)
SEAMK = _N.new('ShaderNodeValue'); SEAMK.name = 'SEAMK'; SEAMK.outputs[0].default_value = 0.0; _L.new(SEAMK.outputs[0], _e.inputs['Strength']); _L.new(_e.outputs[0], _o.inputs['Surface'])
seam = mesh_from('A_seam', [(-64, -0.025, 0.004), (64, -0.025, 0.004), (64, 0.025, 0.004), (-64, 0.025, 0.004)], [(0, 1, 2, 3)], [M_SEAM], coll=CA)
seam.visible_shadow = False; seam.parent = EA
# lane dashes: individual objects (keyed: they stretch back on the launch hold, snap back on the release)
M_PAINT = paint_mat('F2_lane', (0.30, 0.30, 0.29), 0.55)
dash_me = None; DASHES = []
for lx in (-1.9, 1.9, -5.6, 5.6):
    solid = abs(lx) > 3
    for i in range(int(arg('--ndash', '70'))):
        y0 = 2.0 + i * 9.0 - 120.0                                                    # rest y of the dash's rear end (world, A rest)
        L_ = 9.0 if solid else 3.0
        o = mesh_from(f'A_dash_{lx}_{i}', [(-0.08, -L_, 0.006), (0.08, -L_, 0.006), (0.08, 0, 0.006), (-0.08, 0, 0.006)], [(0, 1, 2, 3)], [M_PAINT], coll=CA)
        o.location = (lx, y0, 0); o.parent = EA; DASHES.append((o, y0, L_))
log('A dashes', len(DASHES))
# monumental walls: refine_F's coffered slabs (arch_c2.facade) both sides; their rooms light up on the refresh (ROOMW wave)
rngA = np.random.default_rng(5); qA = ARC.Q(); t_ = 0
for side in (-1, 1):
    y = 300.0
    while y > -280.0:
        L2 = float(rngA.choice([24.0, 32.0, 40.0])); Hz = float(rngA.choice([15.0, 20.0, 25.0, 30.0]))
        X = side * float(rngA.uniform(34.0, 52.0))
        ARC.facade(qA, t_, (X, y - L2, Hz), (2.5, L2, Hz), rngA, CELLS, NC, NR); t_ += 1
        y -= 2 * L2 + float(rngA.uniform(8, 26))
for side in (-1, 1):                                                               # street lamps along the launch road
    for i in range(24):
        ARC.lamp_post(qA, 0, (side * 8.6, 240.0 - i * 22.0, 0.0), side)
archA = q_to_mesh('A_arch', qA, arch_mats('A'), CA); archA.parent = EA
log('A arch quads', len(qA.F))

# ------------------------------------------------------------------------------------------------ B: the town (static bake of cut1_C's street)
CB = coll('B_town')
TOWN_TY = -s_car(F_ONE2) - 110.0
SEAM_END = -s_car(F_ONE2) + 1.3                                                  # where the seam stops: the rear axle at the 2nd ONE                                                  # town y +110 sits under the car at the 2nd "ONE"
ET = D.objects.new('B_root', None); CB.objects.link(ET); ET.location = (0, TOWN_TY, 0)
TOWN = []; TOWN_LUM = []; TOWN_WASH = []; TOWN_LAMPS = []
if '--notown' not in argv:
    with D.libraries.load(B + '/cut2/work/F2/sets/town_bake.blend', link=False) as (src, dst):
        dst.objects = list(src.objects)
    MW = {o.name: o.matrix_world.copy() for o in dst.objects if o is not None}
    def bcen(o, mw):
        if o.type != 'MESH': return mw.translation.copy()
        cs = [mw @ Vector(c) for c in o.bound_box]; return sum(cs, Vector()) / 8.0
    BC = {o.name: bcen(o, MW[o.name]) for o in dst.objects if o is not None}
    def under_car(o):
        p = o
        while p is not None:
            if p.name.startswith('CAR_ROOT') or p.name.startswith('BODY_PIVOT') or p.name.startswith(('HUB_', 'STEER_', 'SPIN_')): return True
            p = p.parent
        return False
    for o in dst.objects:
        if o is None: continue
        if o.type == 'CAMERA' or under_car(o) or o.name.startswith(('car_key', 'tile', 'seamwall', 'upper')): D.objects.remove(o, do_unlink=True); continue
        if o.type == 'LIGHT' and (o.light_linking.receiver_collection is not None or o.data.type == 'SUN'): D.objects.remove(o, do_unlink=True); continue
        if o.hide_render: D.objects.remove(o, do_unlink=True); continue
        if BC[o.name].y + TOWN_TY < float(arg('--townfar', '-760')) and o.type in ('MESH', 'LIGHT') and not o.name.startswith(('road', 'side_', 'ext_', 'curb', 'p3_kerb')):
            D.objects.remove(o, do_unlink=True); continue
        if BC[o.name].y + TOWN_TY > SEAM_END + 30 and o.type in ('LIGHT', 'MESH') and o.name.startswith(('p3', 'tree', 'street', 'round', 'mid_', 'potted', 'Shelf', 'wooden', 'modern', 'metal', 'fire', 'planter', 'arm_', 'utility', 'slat', 'bframe', 'leg')):
            D.objects.remove(o, do_unlink=True); continue                            # behind the new post's edge: never seen
        TOWN.append(o)
    for o in TOWN:
        CB.objects.link(o)
    for o in TOWN:
        if o.parent is None or o.parent.name not in D.objects or o.parent not in TOWN:
            o.parent = ET; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = MW[o.name]
    for o in TOWN:
        if o.type == 'LIGHT':
            if o.name.startswith('p3_wash'): TOWN_WASH.append((o, o.data.energy))
            elif o.name.startswith('p3_lamp'): TOWN_LAMPS.append((o, o.data.energy))
    for m in D.materials:
        if m.name.startswith('P3_lum_'): TOWN_LUM.append(m)
    TCEN = {o.name: BC[o.name] + Vector((0, TOWN_TY, 0)) for o in TOWN}
    log('town objects', len(TOWN), 'wash', len(TOWN_WASH), 'lamps', len(TOWN_LAMPS), 'lum mats', [m.name for m in TOWN_LUM])
TC_G = D.node_groups.new('F2_tcut', 'ShaderNodeTree')
TC_G.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); TC_G.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
_n = TC_G.nodes; _l = TC_G.links; _i = _n.new('NodeGroupInput'); _o2 = _n.new('NodeGroupOutput'); _g = _n.new('ShaderNodeNewGeometry'); _sp = _n.new('ShaderNodeSeparateXYZ')
_l.new(_g.outputs['Position'], _sp.inputs[0]); TCUT = _n.new('ShaderNodeValue'); TCUT.name = 'TCUT'; TCUT.outputs[0].default_value = 1e6
_k = mmath(_n, _l, 'LESS_THAN', _sp.outputs['Y'], TCUT.outputs[0]); _t = _n.new('ShaderNodeBsdfTransparent'); _m = _n.new('ShaderNodeMixShader')
_l.new(_k, _m.inputs[0]); _l.new(_t.outputs[0], _m.inputs[1]); _l.new(_i.outputs[0], _m.inputs[2]); _l.new(_m.outputs[0], _o2.inputs[0])
_tm = set()
for o in TOWN:
    if o.type == 'MESH':
        for sl in o.material_slots:
            if sl.material: _tm.add(sl.material)
for m in _tm:
    if not m.use_nodes: continue
    N, L = nodes(m); outs = [n for n in N if n.type == 'OUTPUT_MATERIAL']
    for out in outs:
        if not out.inputs['Surface'].is_linked: continue
        src = out.inputs['Surface'].links[0].from_socket; g = N.new('ShaderNodeGroup'); g.node_tree = TC_G; L.new(src, g.inputs[0]); L.new(g.outputs[0], out.inputs['Surface'])
log('town materials cut', len(_tm))
# window control in the town: the lum materials (each room's light panel) get a wave front (world y) and a keep-one switch
TOWN_CTL = []
for m in TOWN_LUM:
    N, L = nodes(m); out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; src = out.inputs['Surface'].links[0].from_socket
    tc = N.new('ShaderNodeObjectInfo'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Location'], sp.inputs[0])
    w = N.new('ShaderNodeValue'); w.name = 'TW'; w.outputs[0].default_value = 1e6
    k = N.new('ShaderNodeValue'); k.name = 'TK'; k.outputs[0].default_value = 1.0
    keep = N.new('ShaderNodeAttribute'); keep.attribute_type = 'OBJECT'; keep.attribute_name = 'f2_keep'
    lit = mmath(N, L, 'LESS_THAN', mmath(N, L, 'ADD', sp.outputs['Y'], mmath(N, L, 'MULTIPLY', tc.outputs['Random'], 14.0)), w.outputs[0])
    on = mmath(N, L, 'MAXIMUM', mmath(N, L, 'MULTIPLY', lit, k.outputs[0]), keep.outputs['Fac'])
    dk = N.new('ShaderNodeBsdfDiffuse'); dk.inputs['Color'].default_value = (0.02, 0.018, 0.016, 1)
    mx = N.new('ShaderNodeMixShader'); L.new(on, mx.inputs[0]); L.new(dk.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    TOWN_CTL.append((w, k))
TOWN_BLD = [o for o in TOWN if o.name.startswith('p3bld_')]
SIGN_K = []                                                                         # the street's signs go dark on "quiet" too
for m in [m for m in D.materials if m.name.startswith('P3_sign_')]:
    N, L = nodes(m); outs = [n for n in N if n.type == 'OUTPUT_MATERIAL']
    if not outs or not outs[0].inputs['Surface'].is_linked: continue
    out = outs[0]; src = out.inputs['Surface'].links[0].from_socket
    k = N.new('ShaderNodeValue'); k.name = 'SK'; k.outputs[0].default_value = 1.0
    dk = N.new('ShaderNodeBsdfDiffuse'); dk.inputs['Color'].default_value = (0.03, 0.028, 0.026, 1)
    mx = N.new('ShaderNodeMixShader'); L.new(k.outputs[0], mx.inputs[0]); L.new(dk.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    SIGN_K.append(k)
if not TOWN: TCEN = {}
# "the house gets quiet": all dark but one window, on a building left of the road ahead of the car at 5600 (seen in S8's frame)
_ykeep = -s_car(5606) + 48.0
_cand = sorted([o for o in TOWN_BLD if TCEN[o.name].x > 0], key=lambda o: abs(TCEN[o.name].y - _ykeep))
KEEP_OBJ = None
for o in _cand:
    if any(sl.material in TOWN_LUM for sl in o.material_slots if sl.material): o['f2_keep'] = 1.0; KEEP_OBJ = o; break
log('keep window', KEEP_OBJ.name if KEEP_OBJ else None)
# F2b (Astra's 5478 note): in S7 the town's wet road runs on under the camera wherever the dismissed launch item has slid away
M_EXT = P3.mat_asphalt('F2b_ext', wet=float(arg('--extwet', '0.85')), scale=0.25)
_N, _L = nodes(M_EXT); _out = [n for n in _N if n.type == 'OUTPUT_MATERIAL'][0]; _src = _out.inputs['Surface'].links[0].from_socket
_gp = _N.new('ShaderNodeNewGeometry'); _sp = _N.new('ShaderNodeSeparateXYZ'); _L.new(_gp.outputs['Position'], _sp.inputs[0])
EXTC = _N.new('ShaderNodeValue'); EXTC.name = 'EXTC'; EXTC.outputs[0].default_value = -1e6
_tr = _N.new('ShaderNodeBsdfTransparent'); _mx = _N.new('ShaderNodeMixShader'); _L.new(mmath(_N, _L, 'LESS_THAN', _sp.outputs['Y'], EXTC.outputs[0]), _mx.inputs[0])
_L.new(_tr.outputs[0], _mx.inputs[1]); _L.new(_src, _mx.inputs[2]); _L.new(_mx.outputs[0], _out.inputs['Surface']); hazed(M_EXT)
_y0 = SEAM_END - 0.4
ext = mesh_from('F2b_ext', [(-300, _y0, -0.03), (300, _y0, -0.03), (300, _y0 + 700, -0.03), (-300, _y0 + 700, -0.03)], [(0, 1, 2, 3)], [M_EXT], coll=CB)

# ------------------------------------------------------------------------------------------------ C: the drum
CC = coll('C_drum')
qC = ARC.Q(); rngC = np.random.default_rng(23)
UMAX = math.pi * R
BAYW, BAYL = 8.0, 10.0
NU = int(round(2 * UMAX / BAYW)); BW = 2 * UMAX / NU                              # bays across (exact fit, the seam closes clean)
NY = int(round((Y_C0 - Y_C1) / BAYL)); BL = (Y_C0 - Y_C1) / NY
ROAD_HW = 7.5
def u_hero(y):                                                                     # where the hero's lane sits on the sheet at y
    return R * theta_of_y(y)
U_OPP = -R * TH_MAX + 0.0                                                          # the opposite wall (the upper road's home), sheet u
def in_road(u, y, pad=0.0):
    return abs(u) < ROAD_HW + pad or abs(u - u_hero(y)) < ROAD_HW + pad
EZ = np.array([0.0, 1.0, 0.0]); NN = np.array([0.0, 0.0, 1.0]); RR = np.array([1.0, 0.0, 0.0])
nb = 0; BAYQ = []; SLABQ = []                                                      # F2b: quad ranges of every bay / slab (post-filter, bands)
for j in range(NY):
    yc = Y_C0 - (j + 0.5) * BL
    for i in range(NU):
        uc = -UMAX + (i + 0.5) * BW
        if in_road(uc, yc, BW / 2 - 0.5): continue
        o_ = np.array([0.0, 0.0, 0.0]); _q0 = len(qC.F)
        ARC._bay(qC, 0, o_, RR, EZ, NN, uc, yc, BW / 2, BL / 2, 0.45, float(arg('--roomd', '3.2')), float(rngC.random()), int(CELLS[int(rngC.integers(len(CELLS)))]), NC, NR)
        BAYQ.append((_q0, len(qC.F), uc, yc, j)); nb += 1
nf_rooms = len(qC.F)
# standing slabs (the city's buildings), clear of the lanes and of the upper road's wall band
ns = 0
for j in range(0, NY, 2):
    for side in (-1, 1):
        for k in range(2):
            u = side * float(rngC.uniform(16.0, UMAX - 8.0)); y = Y_C0 - (j + float(rngC.uniform(0.2, 1.8))) * BL
            if in_road(u, y, 9.0) or abs(u - U_OPP) < 22.0: continue
            hh = float(rngC.choice([4.0, 5.0, 6.0, 7.5])); L2 = float(rngC.choice([8.0, 12.0, 16.0]))
            _q0 = len(qC.F); _hs = (2.5, L2, hh) if rngC.random() < 0.5 else (L2 * 0.6, 2.5, hh)
            ARC.facade(qC, 0, (u, y, hh), _hs, rngC, CELLS, NC, NR); SLABQ.append((_q0, len(qC.F), u, y, _hs[0], _hs[1])); ns += 1
# the floor lane (road strip) and lamps along it
qR = ARC.Q()
for side in (-1, 1):
    for i in range(int((Y_C0 - Y_C1) / 24.0)):
        yl = Y_C0 - 6 - i * 24.0
        if yl < Y_HEL0 + 20: break
        ARC.lamp_post(qR, 0, (side * (ROAD_HW + 0.8), yl, 0.0), side)
# F2b (Dec 12 evening, Astra's S12 notes): along the fully climbed lane (rows from Y_P0 on) the first bay column each side gives way
# to a concrete plinth (an ivory light strip inlaid, the lane lamps, a street of lit window walls like the launch road's); every
# BAND_N-th row of rooms is a lit band (lamps up, no dark rooms) so rings of light trace the curl and race past in the drum.
BAND_N = int(arg('--bandn', '3'))
J0 = next(j for j in range(NY + 1) if Y_C0 - j * BL <= Y_HEL1 + 1e-6); Y_P0 = Y_C0 - J0 * BL
PL_IN, PL_OUT = ROAD_HW, None                                                       # plinth: lane edge -> the next kept bay column
_uh1 = R * TH_MAX
_edges = sorted(abs(-UMAX + i * BW - _uh1) for i in range(NU + 1) if -UMAX + i * BW - _uh1 > 0)
PL_OUT = [e for e in _edges if e > ROAD_HW + 4.0][0]                                 # first grid edge beyond the dropped column (far side)
_edn = sorted(_uh1 - (-UMAX + i * BW) for i in range(NU + 1) if -UMAX + i * BW - _uh1 < 0)
PL_OUTN = [e for e in _edn if e > ROAD_HW + 4.0][0]                                  # camera side (toward the floor)
keepq = np.ones(len(qC.F), dtype=bool); BDQ = np.zeros(len(qC.F))
for q0, q1, uc, yc, j in BAYQ:
    if j % BAND_N == 0: BDQ[q0:q1] = 1.0
    if j >= J0:
        d_ = uc - _uh1
        if (0 < d_ - BW / 2 < PL_OUT - 0.01) or (0 < -d_ - BW / 2 < PL_OUTN - 0.01): keepq[q0:q1] = False
for q0, q1, u, y, hu, hy in SLABQ:                                                  # slabs that would stand on the plinth or the walls
    if y - hy < Y_P0 + 2 and (abs(u - _uh1) - hu < max(PL_OUT, PL_OUTN) + 0.5): keepq[q0:q1] = False
log('F2b: plinth rows from', J0, 'y', round(Y_P0, 1), 'out', round(PL_OUT, 2), round(PL_OUTN, 2), 'quads dropped', int((~keepq).sum()), 'band quads', int(BDQ.sum()))
_kq = np.nonzero(keepq)[0]
qC.P = [qC.P[k] for k in _kq]; qC.M = [qC.M[k] for k in _kq]; qC.UV = [qC.UV[k] for k in _kq]; qC.RK = [qC.RK[k] for k in _kq]
qC.F = [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(_kq))]; BDQ = BDQ[_kq]
P_all = [np.concatenate(qC.P)]; F_all = [np.array(qC.F)]; M_all = [np.array(qC.M)]; UV_all = [np.concatenate(qC.UV)]; RK_all = [np.array(qC.RK)]
BD_all = [BDQ]
off = len(P_all[0])
Pr = np.concatenate(qR.P); P_all.append(Pr); F_all.append(np.array(qR.F) + off); M_all.append(np.array(qR.M)); UV_all.append(np.concatenate(qR.UV)); RK_all.append(np.array(qR.RK)); BD_all.append(np.zeros(len(qR.F)))
off += len(Pr)
# road strip: subdivided along y (it bends with the sheet), 1 quad across (flat floor), UV = metres (u across, v along)
M_ROAD = P3.mat_asphalt('F2_road', wet=0.7, scale=0.25)
_N, _L = nodes(M_ROAD); _b = _N['Principled BSDF'] if 'Principled BSDF' in _N else [n for n in _N if n.type == 'BSDF_PRINCIPLED'][0]
_uv = _N.new('ShaderNodeUVMap'); _uv.uv_map = 'UVMap'; _sp = _N.new('ShaderNodeSeparateXYZ'); _L.new(_uv.outputs[0], _sp.inputs[0])
def _band(N, L, x, c, hw): return mmath(N, L, 'LESS_THAN', mmath(N, L, 'ABSOLUTE', mmath(N, L, 'SUBTRACT', x, c)), hw)
_dash = mmath(_N, _L, 'LESS_THAN', mmath(_N, _L, 'FRACT', mmath(_N, _L, 'DIVIDE', _sp.outputs['Y'], 9.0)), 0.34)
_ln = mmath(_N, _L, 'MAXIMUM', mmath(_N, _L, 'MULTIPLY', _band(_N, _L, _sp.outputs['X'], 0.0, 0.08), _dash),
            mmath(_N, _L, 'MAXIMUM', _band(_N, _L, _sp.outputs['X'], 6.6, 0.09), _band(_N, _L, _sp.outputs['X'], -6.6, 0.09)))
_cm = _N.new('ShaderNodeMix'); _cm.data_type = 'RGBA'; _L.new(_ln, _cm.inputs['Factor'])
_bc = _b.inputs['Base Color']
if _bc.is_linked: _L.new(_bc.links[0].from_socket, _cm.inputs['A'])
else: _cm.inputs['A'].default_value = _bc.default_value
_cm.inputs['B'].default_value = (0.34, 0.34, 0.33, 1); _L.new(_cm.outputs['Result'], _bc)
if _cm.inputs['A'].is_linked:                                                       # F2b: less brown (Astra's 5815 note): desaturated, cooler, glossier
    _src = _cm.inputs['A'].links[0].from_socket; _hs = _N.new('ShaderNodeHueSaturation'); _hs.inputs['Saturation'].default_value = float(arg('--roadsat', '0.3'))
    _hs.inputs['Value'].default_value = float(arg('--roadval', '0.5')); _L.new(_src, _hs.inputs['Color'])
    _tn = _N.new('ShaderNodeMix'); _tn.data_type = 'RGBA'; _tn.blend_type = 'MULTIPLY'; _tn.inputs['Factor'].default_value = 1.0
    _L.new(_hs.outputs['Color'], _tn.inputs['A']); _tn.inputs['B'].default_value = (0.86, 0.78, 1.0, 1); _L.new(_tn.outputs['Result'], _cm.inputs['A'])
_rr = _b.inputs['Roughness']
if _rr.is_linked:
    _L.new(mmath(_N, _L, 'MULTIPLY', _rr.links[0].from_socket, float(arg('--roadrough', '0.5'))), _rr)
hazed(M_ROAD)
nseg = int((Y_C0 - Y_C1) / 4.0); ys = np.linspace(Y_C0, Y_C1, nseg + 1); NXR = 16; xs_ = np.linspace(-ROAD_HW, ROAD_HW, NXR + 1)
rp = np.concatenate([np.stack([np.full_like(ys, xv), ys, np.zeros_like(ys)], 1) for xv in xs_])
rf = np.array([(j * (nseg + 1) + i, j * (nseg + 1) + i + 1, (j + 1) * (nseg + 1) + i + 1, (j + 1) * (nseg + 1) + i) for j in range(NXR) for i in range(nseg)])
ruv = rp[:, :2].copy()
ruvl = np.array([ruv[list(f_)] for f_ in rf]).reshape(-1, 2)
P_all.append(rp); F_all.append(rf + off); M_all.append(np.full(len(rf), 10)); UV_all.append(ruvl); RK_all.append(np.zeros(len(rf))); BD_all.append(np.zeros(len(rf)))
# the two edges of the sheet: plain concrete strips (they meet overhead and close the drum)
P = np.concatenate(P_all); F = np.concatenate(F_all); MI = np.concatenate(M_all); UVc = np.concatenate(UV_all); RKc = np.concatenate(RK_all)
M_CONC_C = hazed(P3._ph_material('F2_conc_c', 'concrete_wall_006', tuple(c / 0.35 for c in (0.075, 0.074, 0.073)), 0.25, 0.5, 0.9, 0.6, 'UV')[0])
_cm_ = arch_mats('C', float(arg('--prkc', '3.4')), float(arg('--lkc', '0.8'))); _cm_[0] = M_CONC_C
drum = mesh_from('C_drum', P, F, _cm_ + [M_ROAD], MI, UVc, {'rk': ('FACE', RKc), 'bd': ('FACE', np.concatenate(BD_all))}, CC)
# F2b lit bands: band rooms always on, lamps at BANDK (the launch walls' 5), prints a little brighter
def _bd(N): a = N.new('ShaderNodeAttribute'); a.attribute_name = 'bd'; return a.outputs['Fac']
for _m, _kind in ((_cm_[5], 'print'), (_cm_[6], 'lamp')):
    _N, _L = nodes(_m)
    _bk = _N.new('ShaderNodeValue'); _bk.name = 'BANDK'; _bk.outputs[0].default_value = float(arg('--bandk', '20.0')) if _kind == 'lamp' else float(arg('--bandp', '4.4'))
    if _kind == 'lamp':
        _em = [n for n in _N if n.type == 'EMISSION'][0]; _src = _em.inputs['Strength'].links[0].from_socket
        _add = mmath(_N, _L, 'MULTIPLY', mmath(_N, _L, 'MULTIPLY', _bd(_N), _bk.outputs[0]), mmath(_N, _L, 'ADD', 0.6, mmath(_N, _L, 'MULTIPLY', rk_attr(_N), 0.7)))
        _L.new(mmath(_N, _L, 'MAXIMUM', _src, _add), _em.inputs['Strength'])
    else:
        _b = [n for n in _N if n.type == 'BSDF_PRINCIPLED'][0]; _src = _b.inputs['Emission Strength'].links[0].from_socket
        _L.new(mmath(_N, _L, 'MAXIMUM', _src, mmath(_N, _L, 'MULTIPLY', _bd(_N), _bk.outputs[0])), _b.inputs['Emission Strength'])
log('drum: bays', nb, 'slabs', ns, 'quads', len(F), 'R', R, 'y', round(Y_C0), round(Y_C1))
# the fold: one Simple Deform (Bend) about the floor line; origin x right, y up, z along the road
DO = D.objects.new('C_bend_origin', None); CC.objects.link(DO); DO.rotation_euler = (math.radians(90), 0, 0); DO.location = (0, 0, 0)
bm = drum.modifiers.new('fold', 'SIMPLE_DEFORM'); bm.deform_method = 'BEND'; bm.origin = DO; bm.deform_axis = 'Z'; bm.angle = 0.0
try: bm.limits = (0.0, 1.0)
except Exception: pass
drum.cycles.use_deform_motion = True

# the hero's climbing lane (only from the closed drum on): a ribbon on the tube wall, with lamps on its edges
def lane_points(y, u_off, h=0.02):
    th = theta_of_y(y) + u_off / R; a = Vector((0.0, y, R))
    return a + Matrix.Rotation(-th, 3, 'Y') @ Vector((0.0, 0.0, -(R - h)))
ysH = np.linspace(Y_HEL0, Y_C1 + 5, int((Y_HEL0 - Y_C1) / 2.0))
hp = []; xsH = np.linspace(-ROAD_HW, ROAD_HW, 17)
for ux in xsH:
    for y in ysH: hp.append(tuple(lane_points(y, ux)))
nH = len(ysH); hf = [(j * nH + i, j * nH + i + 1, (j + 1) * nH + i + 1, (j + 1) * nH + i) for j in range(16) for i in range(nH - 1)]
huv = np.array([[(xsH[j], ysH[i]), (xsH[j], ysH[i + 1]), (xsH[j + 1], ysH[i + 1]), (xsH[j + 1], ysH[i])] for j in range(16) for i in range(nH - 1)]).reshape(-1, 2)
helix = mesh_from('C_lane', hp, hf, [M_ROAD], None, huv, None, CC)
helix.data.polygons.foreach_set('material_index', np.zeros(len(hf), dtype=np.int32))
# its lamps: arch lamp posts built flat, then each placed on the lane's frame
qL = ARC.Q(); LP = []
for side in (-1, 1):
    for i in range(int((Y_HEL0 - Y_C1) / 24.0)):
        yl = Y_HEL0 + 10 - i * 24.0
        if yl < Y_HEL1 + 6: continue                                                  # F2b: the lit walls stand there (both sides)
        q0 = len(qL.P); ARC.lamp_post(qL, 0, (side * (ROAD_HW + 3.2), 0.0, 0.0), side); LP.append((q0, len(qL.P), yl))
PL_ = []
for q0, q1, yl in LP:
    th = theta_of_y(yl); a = Vector((0.0, yl, R)); Mr = Matrix.Rotation(-th, 3, 'Y')
    for k in range(q0, q1):
        pts = qL.P[k]; out_ = []
        for p in pts:
            v = Vector((p[0], p[1] + yl, p[2])); out_.append(tuple(a + Mr @ (v - a)))
        qL.P[k] = np.array(out_)
lampsH = q_to_mesh('C_lane_lamps', qL, arch_mats('C', 3.4, 0.8), CC) if qL.P else None
# F2b: the climb lane's lamps burn cold violet-white (the hall's cold reflections on the wet road, Astra's 5815 note)
if lampsH:
    _lm = lampsH.data.materials[9]; _em = [n for n in _lm.node_tree.nodes if n.type == 'EMISSION'][0]
    _em.inputs['Color'].default_value = (0.58, 0.45, 1.0, 1)
# F2b: plinth + ivory strips + lit walls along the fully climbed lane (y <= Y_P0): sheet-relative d (signed, + = far side) wraps
def tube_pt(d, y, h=0.0):
    a = Vector((0.0, y, R)); return a + Matrix.Rotation(-(TH_MAX + d / R), 3, 'Y') @ Vector((0.0, 0.0, -(R - h)))
STRIP_W = float(arg('--stripw', '0.36')); STRIP_C = float(arg('--stripc', str(ROAD_HW + 0.04 + STRIP_W / 2)))   # at the foot of the walls
ysP = np.arange(Y_P0, Y_C1 + 5, -4.0); PP = []; PF = []; PM = []; PUV = []
for sg, dout in ((1, PL_OUT), (-1, PL_OUTN)):
    br = [ROAD_HW, STRIP_C - STRIP_W / 2, STRIP_C + STRIP_W / 2] + list(np.linspace(STRIP_C + STRIP_W / 2, dout, 5)[1:])
    for k in range(len(br) - 1):
        d0, d1 = sg * br[k], sg * br[k + 1]; mi = 1 if k == 1 else 0
        for i in range(len(ysP) - 1):
            y0, y1 = ysP[i], ysP[i + 1]; b0 = len(PP)
            PP += [tuple(tube_pt(d0, y0)), tuple(tube_pt(d1, y0)), tuple(tube_pt(d1, y1)), tuple(tube_pt(d0, y1))]
            PF.append((b0, b0 + 1, b0 + 2, b0 + 3) if sg < 0 else (b0, b0 + 3, b0 + 2, b0 + 1)); PM.append(mi)
            uvq = [(d0, y0), (d1, y0), (d1, y1), (d0, y1)]; PUV += uvq if sg < 0 else [uvq[0], uvq[3], uvq[2], uvq[1]]
M_STRIP = D.materials.new('F2b_strip'); M_STRIP.use_nodes = True; _N, _L = nodes(M_STRIP)
for n in list(_N): _N.remove(n)
_o = _N.new('ShaderNodeOutputMaterial'); _e = _N.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = (1.0, 0.93, 0.80, 1)
STRIPK = _N.new('ShaderNodeValue'); STRIPK.name = 'STRIPK'; STRIPK.outputs[0].default_value = float(arg('--stripk', '6.0'))
_L.new(STRIPK.outputs[0], _e.inputs['Strength']); _L.new(_e.outputs[0], _o.inputs['Surface']); hazed(M_STRIP)
plinth = mesh_from('C_plinth', PP, PF, [M_CONC_C, M_STRIP], PM, PUV, None, CC)
qW = ARC.Q(); rngW = np.random.default_rng(77); WALLS = []
# far side: the wall stands right at the lane (its rooms fill the gap between the roofs at the hold); camera side: behind the lamps
W_GEOM = {1: (float(arg('--wallin', str(ROAD_HW + STRIP_W + 0.14))), float(arg('--wallth', '4.0'))), -1: (ROAD_HW + 4.1, PL_OUTN - 0.1 - (ROAD_HW + 4.1))}
for sg, dout in ((1, PL_OUT), (-1, PL_OUTN)):
    W_IN, TH_ = W_GEOM[sg]; HT = TH_ / 2; dc = sg * (W_IN + HT); y = Y_P0 - float(rngW.uniform(2, 10))
    while y > Y_C1 + 30:
        L2 = float(rngW.choice([12.0, 16.0, 20.0])); hz = float(rngW.choice([3.5, 4.0] if sg > 0 else [5.0, 6.0, 7.0]))   # radial walls lean over the lane: clear of the upper road
        q0 = len(qW.P); ARC.facade(qW, 0, (0.0, y - L2, hz - 0.1), (HT, L2, hz), rngW, CELLS, NC, NR); WALLS.append((q0, len(qW.P), dc))
        y -= 2 * L2 + float(rngW.uniform(5, 14))
for q0, q1, dc in WALLS:
    Mr = Matrix.Rotation(-(TH_MAX + dc / R), 3, 'Y'); a = Vector((0.0, 0.0, R))
    for k in range(q0, q1):
        qW.P[k] = np.array([tuple(a + Mr @ (Vector((p[0], p[1], p[2])) - a)) for p in qW.P[k]])
lanewalls = q_to_mesh('C_lanewalls', qW, arch_mats('W', 3.4, float(arg('--lkw', '4.0'))), CC) if qW.P else None
log('F2b: plinth quads', len(PF), 'strip at', round(STRIP_C, 2), 'walls', len(WALLS), 'quads', len(qW.F))

# the upper road: a ribbon peeling off the opposite wall (shape set per frame in tube-local coords, then turned with the lane)
NRB = int(arg('--nrb', '420')); RB_HW = float(arg('--ribhw', '4.5'))          # F2b: narrower, finer (the dip is a tight U now)
def twin_lead(f): return 16.0 * (1 - win(f, 5840, F_PORSCHE)) + (-30.0) * win(f, F_MARKET, 5930)   # + = twin ahead of the hero
def ribbon_profile(f):
    """tube-local: the ribbon centre line z(y) above the lane floor at the twin's span; dips to roof-to-roof around the cars"""
    yc = -s_car(f); top = 2 * R - 0.05
    gap = float(arg('--gap', '2.88'))                                             # lane surface to ribbon surface: two roofs + ~0.5 m
    dip = win(f, 5812, 5852) * (1 - win(f, F_MARKET, 5918))                       # descends for the reveal, holds, peels away on "market"
    zlow = lerp(top, gap, dip)
    ys = np.linspace(yc + 160, yc - 260, NRB)
    # F2b (Astra: make the impossible geography register): the dip hugs the two cars, flat just over both, then the road bends
    # straight back up to the ceiling, so its lit edges visibly curve away; on "market" it relaxes into the built peel shape
    ld = twin_lead(f); mb = win(f, F_MARKET, F_MARKET + int(arg('--ribmb', '12')))
    cen = yc - 0.5 * ld * (1 - mb); half = lerp(float(arg('--ribflat', '4.0')) + 0.5 * abs(ld), 26.0, mb)
    d = (ys - cen); wfall = np.where(d > 0, lerp(float(arg('--ribwb', '9.0')), 60.0, mb), lerp(float(arg('--ribwa', '9.0')), 95.0, mb))
    shape = np.exp(-(np.maximum(0.0, np.abs(d) - half) / wfall) ** 2)
    peel = win(f, F_MARKET, 5925)                                                  # on "market" the ribbon also swings away sideways
    z = top - (top - zlow) * shape
    x = 18.0 * peel * shape
    return ys, z, x
M_RIB = P3.mat_asphalt('F2_ribbon', wet=0.5, scale=0.25)
_N, _L = nodes(M_RIB); _b = [n for n in _N if n.type == 'BSDF_PRINCIPLED'][0]
_tc = _N.new('ShaderNodeTexCoord'); _sp = _N.new('ShaderNodeSeparateXYZ'); _L.new(_tc.outputs['UV'], _sp.inputs[0])
_gp = _N.new('ShaderNodeNewGeometry'); _spg = _N.new('ShaderNodeSeparateXYZ'); _L.new(_gp.outputs['Position'], _spg.inputs[0])
_dash = mmath(_N, _L, 'LESS_THAN', mmath(_N, _L, 'FRACT', mmath(_N, _L, 'DIVIDE', _spg.outputs['Y'], 9.0)), 0.34)
_ln = mmath(_N, _L, 'MAXIMUM', mmath(_N, _L, 'MULTIPLY', _band(_N, _L, _sp.outputs['X'], 0.0, 0.08), _dash),
            mmath(_N, _L, 'MAXIMUM', _band(_N, _L, _sp.outputs['X'], 5.3, 0.09), _band(_N, _L, _sp.outputs['X'], -5.3, 0.09)))
_cm = _N.new('ShaderNodeMix'); _cm.data_type = 'RGBA'; _L.new(_ln, _cm.inputs['Factor']); _bc = _b.inputs['Base Color']
if _bc.is_linked: _L.new(_bc.links[0].from_socket, _cm.inputs['A'])
_cm.inputs['B'].default_value = (0.62, 0.61, 0.58, 1); _L.new(_cm.outputs['Result'], _bc)
M_RIBSIDE = hazed(P3.mat_bronze('F2_ribside', tone=(0.06, 0.045, 0.035), rough=0.3))
M_RIBEDGE = D.materials.new('F2_ribedge'); M_RIBEDGE.use_nodes = True; _N, _L = nodes(M_RIBEDGE)            # LED edge strips along the upper road (lights)
for n in list(_N): _N.remove(n)
_o = _N.new('ShaderNodeOutputMaterial'); _e = _N.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = (1.0, 0.93, 0.80, 1); _e.inputs['Strength'].default_value = float(arg('--ribedge', '12.0'))
_L.new(_e.outputs[0], _o.inputs['Surface'])
hazed(M_RIB)
# ribbon mesh: 4 verts per section (bottom face = the twin's road, top face, thickness 0.35 m)
rb_f = []; rb_m = []
for i in range(NRB - 1):
    a0, a1 = 4 * i, 4 * (i + 1)
    rb_f += [(a0 + 0, a1 + 0, a1 + 1, a0 + 1), (a0 + 3, a0 + 2, a1 + 2, a1 + 3), (a0 + 0, a0 + 3, a1 + 3, a1 + 0), (a0 + 1, a1 + 1, a1 + 2, a0 + 2)]
    rb_m += [0, 1, 2, 2]
rib = mesh_from('C_ribbon', np.zeros((4 * NRB, 3)), rb_f, [M_RIB, M_RIBSIDE, M_RIBEDGE], rb_m, np.zeros((len(rb_f) * 4, 2)), None, CC)
rib.cycles.use_deform_motion = False
def ribbon_coords(f):
    ys, z, x = ribbon_profile(f); th = theta_of_y(-s_car(f)); a = lambda y: Vector((0.0, y, R)); Mr = Matrix.Rotation(-th, 3, 'Y')
    P = []
    for k in range(NRB):
        for (dx, dz) in ((-RB_HW, 0.0), (RB_HW, 0.0), (RB_HW, 0.35), (-RB_HW, 0.35)):
            v = Vector((x[k] + dx, ys[k], z[k] + dz)); P.append(tuple(a(ys[k]) + Mr @ (v - a(ys[k]))))
    return np.array(P, dtype=np.float32), ys
def ribbon_shape(f):
    P, ys = ribbon_coords(f)
    if rib.data.shape_keys: return
    rib.data.vertices.foreach_set('co', P.ravel())
    uv = []
    for i in range(NRB - 1):
        for (u_, v_) in ((-6.0, ys[i]), (-6.0, ys[i + 1]), (6.0, ys[i + 1]), (6.0, ys[i])): uv.append((u_, v_))
        for _ in range(12): uv.append((0, 0))
    rib.data.uv_layers['UVMap'].data.foreach_set('uv', np.array(uv, dtype=np.float32).ravel()); rib.data.update()
def twin_on_ribbon(f):
    """the twin's frame: on the ribbon's underside, upside down, a little ahead/behind the hero so it aligns on 'Porsche'"""
    ys, z, x = ribbon_profile(f); yh = -s_car(f)
    lead = twin_lead(f)
    yt = yh - lead                                                                # + lead = ahead of the hero (the car drives -y)
    zt = float(np.interp(-yt, -ys, z)); xt = float(np.interp(-yt, -ys, x))
    th = theta_of_y(yh); a = Vector((0.0, yt, R)); Mr = Matrix.Rotation(-th, 3, 'Y')
    dz = (float(np.interp(-(yt - 0.5), -ys, z)) - float(np.interp(-(yt + 0.5), -ys, z)))
    fw_l = Vector((0.0, -1.0, dz)).normalized(); up_l = Vector((0.0, -dz, -1.0)).normalized()
    o = a + Mr @ (Vector((xt, yt, zt)) - a)
    return o, Mr @ fw_l, Mr @ up_l

# ------------------------------------------------------------------------------------------------ world, light
HDR_DUSK = PH + '/hdris/qwantani_dusk_2_puresky_4k.hdr'
w = D.worlds.new('F2_world'); sc.world = w; w.use_nodes = True; N, L = nodes(w); bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(float(arg('--skyrot', '200'))))
env = N.new('ShaderNodeTexEnvironment'); env.image = D.images.load(HDR_DUSK, check_existing=True); L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
cl = N.new('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs['Factor'].default_value = 1.0; L.new(env.outputs[0], cl.inputs['A']); cl.inputs['B'].default_value = (1.8, 1.8, 1.8, 1)
hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.4; L.new(cl.outputs['Result'], hs.inputs['Color'])
_sz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], _sz.inputs[0])                      # below the horizon: the dark (the void under the posts)
_hz = N.new('ShaderNodeMapRange'); _hz.inputs['From Min'].default_value = -0.08; _hz.inputs['From Max'].default_value = 0.01; L.new(_sz.outputs['Z'], _hz.inputs['Value'])
_dk = N.new('ShaderNodeMix'); _dk.data_type = 'RGBA'; L.new(_hz.outputs['Result'], _dk.inputs['Factor']); _dk.inputs['A'].default_value = (0.004, 0.004, 0.006, 1)
L.new(hs.outputs[0], _dk.inputs['B']); L.new(_dk.outputs['Result'], bg.inputs['Color'])
SKY = bg.inputs['Strength']; SKY.default_value = 0.2
def area(name, size, energy, loc, tgt, color, sy=None, parent=None):
    l = D.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size; l.energy = energy; l.color = color
    o = D.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    if tgt is not None: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if parent: o.parent = parent
    return o
CARC = D.collections.new('F2_car_recv')
for o in CAR['meshes'] + TWIN_MESHES: CARC.objects.link(o)
def car_only(o):
    try: o.light_linking.receiver_collection = CARC
    except Exception as ex: log('light link', ex)
    o.visible_glossy = False
key = area('car_key', 9, 0, (2.0, 0.5, 6.5), (0, 0.3, 0.6), (0.95, 0.93, 1.0), 3, root); car_only(key)
rim = area('car_rim', 6, 0, (-4.0, 6.0, 2.4), (0, 0.5, 0.7), (0.86, 0.80, 1.0), 2, root); car_only(rim)
tkey = area('twin_key', 9, 0, (2.0, 0.5, 6.5), (0, 0.3, 0.6), (0.95, 0.93, 1.0), 3, twin); car_only(tkey)
def spot(name, energy, loc, tgt, color, size_deg, parent):
    l = D.lights.new(name, 'SPOT'); l.energy = energy; l.color = color; l.spot_size = math.radians(size_deg); l.spot_blend = 0.6; l.shadow_soft_size = 0.05
    o = D.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.parent = parent
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
HEAD = [spot(f'head_{s}', 0, (s * 0.62, -1.95, 0.62), (s * 0.9, -30.0, -1.2), (1.0, 0.95, 0.88), 34, root) for s in (-1, 1)]
THEAD = [spot(f'thead_{s}', 0, (s * 0.62, -1.95, 0.62), (s * 0.9, -30.0, -1.2), (1.0, 0.95, 0.88), 34, twin) for s in (-1, 1)]
bright = spot('bright_sweep', 0, (1.6, -8.0, 4.5), (0.85, -1.29, 0.36), (1.0, 0.72, 0.42), 22, root)
tl = D.lights.new('tail_glow', 'AREA'); tl.size = 1.4; tl.size_y = 0.12; tl.shape = 'RECTANGLE'; tl.color = (1.0, 0.05, 0.03); tl.energy = 0.0
tlo = D.objects.new('tail_glow', tl); sc.collection.objects.link(tlo); tlo.parent = root; tlo.location = (0, 2.25, 0.72); tlo.rotation_euler = (math.radians(-80), 0, 0)
tlo.visible_glossy = False
# F2b (Astra's S12 notes): the continuous edge along both roofs and windscreens comes from the real strips (the upper road's ivory
# LED edges, the plinth strip) in the paint; the upper car gets its own fill (+0.5 stop, twin only)
TWC = D.collections.new('F2b_twin_recv')
for o in TWIN_MESHES: TWC.objects.link(o)
TFILL = area('twin_fill', 4.0, 0, (3.4, 0.2, 0.9), (0, 0.3, 0.6), (0.95, 0.93, 1.0), 2.0, twin)
try: TFILL.light_linking.receiver_collection = TWC
except Exception as ex: log('light link', ex)
TFILL.visible_glossy = False
# F2b S7: the backs of the town's first buildings face the dismissed launch item (its lit walls behind the camera): a broad warm
# bounce from there, S7 only, so they read as buildings on the new road instead of black boxes
_o7 = Vector((0.0, -s_car(F_ONE2), 0.0))
S7FILL = area('s7_fill', 70.0, 0, tuple(_o7 + Vector((0.0, 70.0, 14.0))), tuple(_o7 + Vector((0.0, -10.0, 4.0))), (1.0, 0.86, 0.72), 18.0)
S7FILL.visible_glossy = False
for o in (key, rim, tkey, tlo, bright, *HEAD, *THEAD, TFILL, S7FILL):
    try: o.visible_camera = False
    except Exception: pass

# ------------------------------------------------------------------------------------------------ the camera
cam_d = D.cameras.new('F2_cam'); cam = D.objects.new('F2_cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.rotation_mode = 'QUATERNION'; cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.05; cam_d.clip_end = 4000
cam_d.dof.use_dof = True
def look(pos, tgt, up):
    pos = Vector(pos); fwd = (Vector(tgt) - pos).normalized(); up = Vector(up)
    rt = fwd.cross(up); rt = rt.normalized() if rt.length > 1e-6 else Vector((1, 0, 0)); u2 = rt.cross(fwd).normalized()
    m = Matrix((rt, u2, -fwd)).transposed(); return m.to_quaternion()
def roll_q(q, deg): return q @ Quaternion((0, 0, 1), math.radians(deg))
def CF(f):
    """car frame helpers at f: P(right, fwd, up) -> world point; the car's up"""
    o, fw, up = hero_frame(f); rt = fw.cross(up).normalized()
    return (lambda r_, f_, u_: o + rt * r_ + fw * f_ + up * u_), up, o, fw
M_HAND = json.load(open(B + '/cut2/work/M/data/m_handover.json'))['camera']
def s12_hold(P):
    """F2b: the roof-to-roof hold (Astra): broadside turned toward the noses, centred between the roofs, ~30-35 mm, zero roll"""
    az = math.radians(float(arg('--b12az', '15'))); d = float(arg('--b12d', '8.6')); h = float(arg('--b12h', '1.44')); yc = -0.3
    return P(d * math.cos(az), yc + d * math.sin(az), h), P(0.0, yc, h), float(arg('--b12lens', '30'))
def camera(f, force=None):
    """(pos, quaternion, lens, focus distance, fstop) for frame f (fractional ok; force = the shot to use)"""
    n, a, b = force or shot_of(int(math.floor(f))); P, up, o, fw = CF(f); t = (f - a) / max(1, b - a)
    if n == 'S1_hall_dark':                                       # M's hand-over: low behind the still car, still drifting a little
        dt = (f - 5236) / FPS; dv = Vector((-0.107, 0.113, -0.018)) * dt * (1 - 0.35 * t)
        push = (Vector(M_HAND['look']) - Vector(M_HAND['pos'])).normalized() * 1.1 * ss((f - 5244) / 48.0)   # a slow push in on the brake lights
        pos = Vector(M_HAND['pos']) + dv + push; tgt = Vector(M_HAND['look']) + dv * 0.3
        return pos, look(pos, tgt, (0, 0, 1)), M_HAND['lens'], (pos - Vector((0, 1.4, 0.6))).length, 4.0
    if n == 'S2_squat':                                           # (5293-5311 is the 2D feed pull) macro: the rear suspension compressing
        pos = P(2.35, -0.05 - 0.2 * t, 0.50); tgt = P(0.85, -1.25, 0.52)
        return pos, look(pos, tgt, up), 30, (pos - P(0.9, -1.25, 0.45)).length, 2.8
    if n == 'S3_launch_hold':
        if f < 5343:                                              # the wheel face-on (the spinner becomes it): rear right
            pos = P(2.05, -1.29, 0.37); tgt = P(0.0, -1.29, 0.37)
            return pos, look(pos, tgt, up), 35, 1.20, 4.0
        tt = (f - 5343) / (5385 - 5343)                           # the hold: low profile, still, the road stretched back to the right
        pos = P(7.2, 0.6 + 0.15 * tt, 0.55); tgt = P(0.0, 0.0 + 0.1 * tt, 0.62)
        return pos, look(pos, tgt, up), 26, (pos - tgt).length, 5.6
    if n == 'S4_release':                                         # low rear, left behind (world-fixed)
        o0, fw0, up0 = hero_frame(F_RELEASE)
        pos = o0 + Vector((1.1, 7.0, 0.42)); tgt = o0 + Vector((0.0, -12.0, 0.55))
        return pos, look(pos, tgt, (0, 0, 1)), 22, 9.0, 8.0
    if n == 'S5_slowmo':                                          # slow motion: orbit from the front right quarter to the side, tracking
        ang = lerp(35.0, 85.0, ss(t)); r_ = 6.2
        pos = P(r_ * math.sin(math.radians(ang)), r_ * math.cos(math.radians(ang)) - 0.3, 0.75); tgt = P(0, -0.1, 0.55)
        return pos, look(pos, tgt, up), 30, (pos - tgt).length, 4.0
    if n == 'S6_seam':                                            # locked side view
        pos = P(6.4, -1.2, 1.0); tgt = P(0.0, -1.2, 0.5)
        return pos, look(pos, tgt, up), 26, (pos - tgt).length, 8.0
    if n == 'S7_dismiss':                                         # world-fixed, high behind-right: A slides back under us and falls away; the car runs on
        o0 = hero_frame(F_ONE2)[0]
        pos = o0 + Vector((-16.0, 34.0, 21.0)) + Vector((0.0, 6.0, -3.0)) * ss(t)
        tgt = P(0.0, lerp(10.0, 6.0, t), 0.0) * 0.6 + (o0 + Vector((0.0, 8.0, -6.0))) * 0.4
        return pos, look(pos, tgt, (0, 0, 1)), 24, (pos - P(0, 0, 0)).length, 11.0
    if n == 'S7b_rise':                                           # high ahead looking back, down to the town chase: the town has risen around her
        tt = ss(t)
        pos = P(lerp(4.0, -3.0, tt), lerp(20.0, 8.0, tt), lerp(7.5, 0.75, tt)); tgt = P(lerp(0.0, -0.4, tt), lerp(-20.0, 0.0, tt), lerp(0.0, 0.62, tt))
        return pos, look(pos, tgt, up), lerp(24, 28, tt), (pos - P(0, 0, 0.6)).length, 8.0
    if n == 'S8_town':                                            # chase through the town: low front-left, the car coming at us
        pos = P(-2.5, 5.8 - 0.8 * t, 0.72); tgt = P(-0.3, 0.0, 0.6)
        return pos, look(pos, tgt, up), 30, (pos - tgt).length, 5.6
    if n == 'S9_canyon':                                          # over the wing, down the right quarter to the rear caliper
        tt = ss(min(1, t * 1.15))
        pos = P(lerp(0.3, 1.9, tt), lerp(-4.2, -3.0, tt), lerp(2.5, 0.8, tt)); tgt = P(lerp(0.0, 0.85, tt), lerp(8.0, -1.29, tt), lerp(0.4, 0.45, tt))
        return pos, look(pos, tgt, up), lerp(22, 30, tt), (pos - tgt).length, lerp(8.0, 4.0, tt)
    if n == 'S10_curl':                                           # BRIGHT on the caliper, then through the rim out to the wide profile
        tt = ss(win(f, 5698, 5752))
        pos = P(lerp(2.0, 6.6, tt), lerp(-2.45, -3.5, tt), lerp(0.52, 2.4, tt)); tgt = P(lerp(0.85, -1.0, tt), lerp(-1.29, -1.5, tt), lerp(0.36, 3.4, tt))
        return pos, look(pos, tgt, up), lerp(32, 16, tt), (pos - P(0.85 * (1 - tt), -1.3, 0.4)).length, lerp(3.5, 8.0, tt)
    if n == 'S11_wall':                                           # chase locked to the car: it climbs the wall, the city turns around us
        pos = P(0.0, -4.9 - 0.5 * t, 1.6); tgt = P(0.0, 6.0, 0.75)
        return pos, look(pos, tgt, up), 26, 5.1, 8.0
    if n == 'S12_roof':                                           # the reveal: wide from ahead-right, in to the roof-to-roof profile
        u1 = ss(win(f, a, 5856)); tt = ss(win(f, 5852, F_PORSCHE - 2))      # look up at the upper road coming down off the far wall, then settle beside them
        pos0 = P(lerp(5.0, 5.6, u1), lerp(-9.0, -5.0, u1), lerp(1.1, 1.3, u1)); tgt0 = P(0.0, lerp(22.0, 12.0, u1), lerp(12.0, 3.6, u1))
        pos1, tgt1, l1 = s12_hold(P)
        pos = pos0.lerp(pos1, tt); tgt = tgt0.lerp(tgt1, tt)
        return pos, look(pos, tgt, up), lerp(17, l1, tt), lerp(14.0, (pos1 - tgt1).length, tt), lerp(8, 5.6, tt)
    if n == 'S13_peel':                                           # the upper road peels away; we pull back and up, fast
        tt = ss(win(f, a + 4, b))
        pos = P(lerp(6.9, 6.0, tt), lerp(-0.3, 14.0, tt), lerp(1.53, 7.5, tt)); tgt = P(0.0, lerp(-0.3, -10.0, tt), lerp(1.53, 2.5, tt)); ln = lerp(26, 22, tt)
        kb = 1 - ss(win(f, a, a + int(arg('--b13blend', '12'))))                 # F2b: leave from the new roof-to-roof hold, into the built pull-back
        if kb > 0:
            p1, t1, l1 = s12_hold(P); pos = pos.lerp(p1, kb); tgt = tgt.lerp(t1, kb); ln = lerp(ln, l1, kb)
        return pos, look(pos, tgt, up), ln, (pos - tgt).length, 8.0
    pos = P(5, 5, 2); return pos, look(pos, P(0, 0, 0.5), up), 30, 7, 8

# ------------------------------------------------------------------------------------------------ keys
def fc_all(idb):
    ad = idb.animation_data
    return CARM._fcurves(ad.action) if ad and ad.action else []
def interp(idb, mode, path=None):
    for fc in fc_all(idb):
        if path and fc.data_path != path: continue
        for k in fc.keyframe_points: k.interpolation = mode
LIFT = float(arg('--lift', '0.013'))                                              # the loaded tyre's contact patch reaches 1.2-1.4 cm below the hub frame
log('keying', KA, KB)
for f in range(KA, KB + 1):
    o, fw, up = hero_frame(f); m = frame_mat(o + up * LIFT, fw, up)
    root.location = m.translation; root.rotation_quaternion = m.to_quaternion()
    root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_quaternion', frame=f)
    dz, pitch = body_pose(f); body.location = BODY0 + Vector((0, 0, dz)); body.rotation_euler = (pitch, 0, 0)
    body.keyframe_insert('location', frame=f); body.keyframe_insert('rotation_euler', frame=f)
    if f >= 5806:
        to, tf, tu = twin_on_ribbon(f); tm = frame_mat(to + tu * LIFT, tf, tu)
    else: tm = Matrix.Translation((0, 0, -500))
    twin.location = tm.translation; twin.rotation_quaternion = tm.to_quaternion()
    twin.keyframe_insert('location', frame=f); twin.keyframe_insert('rotation_quaternion', frame=f)
for idb in (root, body, twin): interp(idb, 'LINEAR')
_d = 0.0; _prev = None; DIST = {}
for f in range(KA, KB + 1):                                                        # path length (the climb is longer than its y)
    p = hero_frame(f)[0]
    if _prev is not None: _d += (p - _prev).length
    _prev = p; DIST[f] = _d
for c in CARM.CORNERS:
    sp = D.objects['SPIN_' + c]; ts = TW.get(sp.name); r_ = CAR['R_AXLE']['F' if c[0] == 'F' else 'R']
    for f in range(KA, KB + 1):
        for o_ in (sp, ts):
            if o_ is None: continue
            o_.rotation_mode = 'XYZ'; o_.rotation_euler.x = DIST[f] / r_; o_.keyframe_insert('rotation_euler', index=0, frame=f)
    for o_ in (sp, ts):
        if o_ is not None: interp(o_, 'LINEAR')

# camera: keyed every frame; at each cut an extra key half a frame before it holds the old shot (shutter opens on the frame)
for f in range(KA, KB + 1):
    pos, q, lens, fd, fs = camera(f)
    cam.location = pos; cam.rotation_quaternion = q; cam_d.lens = lens; cam_d.dof.focus_distance = max(0.3, fd); cam_d.dof.aperture_fstop = fs
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
    cam_d.keyframe_insert('lens', frame=f); cam_d.dof.keyframe_insert('focus_distance', frame=f); cam_d.dof.keyframe_insert('aperture_fstop', frame=f)
    if f in CUTS and f - 1 >= KA:
        pos, q, lens, fd, fs = camera(f - 0.5, force=shot_of(f - 1))
        cam.location = pos; cam.rotation_quaternion = q; cam_d.lens = lens; cam_d.dof.focus_distance = max(0.3, fd)
        cam.keyframe_insert('location', frame=f - 0.5); cam.keyframe_insert('rotation_quaternion', frame=f - 0.5)
        cam_d.keyframe_insert('lens', frame=f - 0.5); cam_d.dof.keyframe_insert('focus_distance', frame=f - 0.5)
interp(cam, 'LINEAR'); interp(cam_d, 'LINEAR')
sc.render.motion_blur_position = 'START'

# A: dashes stretch on the hold, snap back on the release; the seam; A's dismissal (slides back, sinks, tilts away)
STR0, STR1 = 5340, F_RELEASE
def stretch(f):
    k = 1.0 + 1.6 * win(f, STR0, STR1 - 2)
    if f >= STR1 - 2: k = 1.0 + 1.6 * math.exp(-(f - (STR1 - 2)) / 2.2) * math.cos((f - (STR1 - 2)) * 0.55)
    return max(0.6, k)
for f in range(KA, KB + 1):
    k = stretch(f); piv = 1.6                                                       # pivot just behind the rear wheels
    for o, y0, L_ in DASHES:
        yy = y0 if y0 < piv else piv + (y0 - piv) * k
        o.location.y = yy; o.scale = (1, k if y0 >= piv else 1.0, 1)
        o.keyframe_insert('location', index=1, frame=f); o.keyframe_insert('scale', index=1, frame=f)
for o, y0, L_ in DASHES: interp(o, 'LINEAR')
def seam_y(f):
    yr = -s_car(f) + 1.3                                                            # the rear axle
    if f < F_G2: return -1e5
    if f <= F_ONE2: return -s_car(F_ONE2) + 1.3 if f == F_ONE2 else yr - 42.0 * (1 - (f - F_G2) / (F_ONE2 - 1 - F_G2)) if f < F_ONE2 - 1 else yr
    return -s_car(F_ONE2) + 1.3
for f in range(KA, KB + 1):
    sy = seam_y(f); seam.location = (0, sy if sy > -1e4 else 9000, 0); seam.keyframe_insert('location', index=1, frame=f)
    SEAMK.outputs[0].default_value = 0.0 if sy < -1e4 else 14.0 * (1 - win(f, F_ONE2 + 6, F_ONE2 + 30)); SEAMK.outputs[0].keyframe_insert('default_value', frame=f)
    A_CUT.outputs[0].default_value = sy if sy > -1e4 else -1e6; A_CUT.outputs[0].keyframe_insert('default_value', frame=f)
    A_CUT2.outputs[0].default_value = (sy - 0.01) if sy > -1e4 else -1e6; A_CUT2.outputs[0].keyframe_insert('default_value', frame=f)
    TCUT.outputs[0].default_value = (sy - 0.02) if sy > -1e4 else -1e6; TCUT.outputs[0].keyframe_insert('default_value', frame=f)
    # dismissal: after the 2nd ONE, A slides back (+y), sinks and tilts down at its far edge
    d = max(0.0, f - F_ONE2)
    EA.location = (0, 2.2 * d * d / 10.0, -0.02 * d * d / 10.0 - 6.0 * win(f, F_ONE2 + 10, F_ONE2 + 60)); EA.rotation_euler = (math.radians(-9.0 * win(f, F_ONE2, F_ONE2 + 70)), 0, 0)
    EA.keyframe_insert('location', frame=f); EA.keyframe_insert('rotation_euler', frame=f)
for idb in (seam, EA): interp(idb, 'LINEAR')
for f in range(KA, KB + 1):                                                         # F2b: the road extension follows A's front edge back
    d = max(0.0, f - F_ONE2); EXTC.outputs[0].default_value = (SEAM_END + 2.2 * d * d / 10.0 - 0.05) if f >= F_ONE2 else -1e6
    EXTC.outputs[0].keyframe_insert('default_value', frame=f)
    if F_ONE2 < f < 5500 and '--s7cut' not in argv:                                 # S7 only: the town is no longer sliced at the seam (no hollow
        TCUT.outputs[0].default_value = max(seam_y(f) - 0.02, EXTC.outputs[0].default_value); TCUT.outputs[0].keyframe_insert('default_value', frame=f)   # buildings on the new road)
# A_CUT is in the floor's object space: keep the seam relation by keying after EA (EA moves only after the seam passed)
# A's rooms: dark in the hall, they light (front to back) as the feed refreshes (5300-5345)
for ctl in ROOM_CTLS.get('A', []):
    for f in range(KA, KB + 1, 2):
        ctl['wn'].outputs[0].default_value = lerp(-1000.0, 1000.0, win(f, 5298, 5350)); ctl['wn'].outputs[0].keyframe_insert('default_value', frame=f)
_lk = D.materials['F2_lens_A'].node_tree.nodes['LENSK'].outputs[0]
for f in range(KA, KB + 1, 2):
    _lk.default_value = 90.0 * win(f, 5304, 5330); _lk.keyframe_insert('default_value', frame=f)
for ctl in ROOM_CTLS.get('C', []):
    ctl['kn'].outputs[0].default_value = 1.0; ctl['wn'].outputs[0].default_value = 1e6

# B: the town rises as the seam passes (buildings come up from below in a wave ahead of the car), then scrolls away at gear 3
def rise_front(f):                                                                  # monotonic: follows the seam in, then keeps going back
    if f < F_G2: return -1e6
    if f <= F_ONE2 - 1: return seam_y(f) - 6.0
    return seam_y(F_ONE2 - 1) - 6.0 + (f - (F_ONE2 - 1)) * 1.5
def town_rise(f, y): return ss((rise_front(f) - y) / 40.0) * ss((f - F_G2 + 2) / 16.0)
GROUNDN = ('road', 'side_', 'ext_', 'curb', 'p3_kerb', 'bg')
TOWN_RISE = [o for o in TOWN if o.type == 'MESH' and o.parent == ET and not o.name.startswith(GROUNDN)]
TB_Z = {o.name: (o.location.z, max(3.0, o.dimensions.z), TCEN[o.name].y) for o in TOWN_RISE}
for f in range(max(KA, F_G2 - 2), min(KB, F_ONE2 + 75) + 1):
    for o in TOWN_RISE:
        z0, h, y = TB_Z[o.name]; r_ = town_rise(f, y)
        o.location.z = z0 - (h + 0.6) * (1 - r_); o.keyframe_insert('location', index=2, frame=f)
for o in TOWN_RISE: interp(o, 'LINEAR')
log('town rise objects', len(TOWN_RISE))
# visibility by zone (constant keys)
def vis_key(objs, fn):
    for o in objs:
        prev = None
        for f in range(KA, KB + 1):
            v = fn(f)
            if v != prev or f in (KA, KB):
                o.hide_render = not v; o.keyframe_insert('hide_render', frame=f); prev = v
        interp(o, 'CONSTANT', 'hide_render')
A_ON = lambda f: f < F_ONE2 + 75
B_ON = lambda f: F_G2 <= f < F_G3
C_ON = lambda f: f >= F_G3
vis_key([o for o in CA.objects if o.type in ('MESH',) and o.name != 'A_cap'], A_ON)
vis_key([cap], lambda f: F_ONE2 <= f < F_ONE2 + 75)
vis_key([o for o in TOWN if o.type == 'MESH'], B_ON)
vis_key([o for o in TOWN if o.type == 'LIGHT'], lambda f: F_ONE2 + 4 <= f < F_G3)
vis_key([drum], C_ON); vis_key([helix] + ([lampsH] if lampsH else []), lambda f: f >= 5772); vis_key([rib], lambda f: f >= 5806)
vis_key([o for o in TW.values() if o.type in ('MESH', 'LIGHT')], lambda f: f >= 5806)
# town windows: lit in a wave (ahead first) through S8; "the house gets quiet" 5592-5609: all dark but one
for f in range(KA, KB + 1):
    yh = -s_car(f)
    for wn, kn in TOWN_CTL:
        wn.outputs[0].default_value = (yh + lerp(-80.0, 520.0, win(f, 5538, 5586))) if f >= F_ONE2 else -1e6
        kn.outputs[0].default_value = 1.0 - win(f, 5592, 5609)
        wn.outputs[0].keyframe_insert('default_value', frame=f); kn.outputs[0].keyframe_insert('default_value', frame=f)
    for o, e in TOWN_WASH:
        o.data.energy = e * (1.0 - win(f, 5592, 5609)); o.data.keyframe_insert('energy', frame=f)
    for o, e in TOWN_LAMPS:
        o.data.energy = e * (1.0 - 0.85 * win(f, 5594, 5609)); o.data.keyframe_insert('energy', frame=f)
    for sk in SIGN_K:
        sk.outputs[0].default_value = 1.0 - win(f, 5592, 5606); sk.outputs[0].keyframe_insert('default_value', frame=f)
# the fold
for f in range(KA, KB + 1):
    bm.angle = math.radians(bend_deg(f)); drum.keyframe_insert('modifiers["fold"].angle', frame=f)
interp(drum, 'LINEAR')
# lights, sky, haze, exposure, tail lamps per frame
GN = HZ.nodes
def look_keys(f):
    n, a, b = shot_of(f)
    sky = 0.06 if f < 5300 else 0.16 if f < F_ONE2 else 0.30 if f < F_G3 else lerp(0.32, 0.0, win(f, 5700, 5776))
    exp = {'S1_hall_dark': 0.2, 'S2_squat': 0.45, 'S3_launch_hold': 0.35, 'S4_release': 0.35, 'S5_slowmo': 0.4, 'S6_seam': 0.4, 'S7_dismiss': 0.5, 'S7b_rise': 0.6,
           'S8_town': 0.75, 'S9_canyon': 0.7, 'S10_curl': 0.75 + 0.3 * win(f, 5700, 5730), 'S11_wall': 1.15, 'S12_roof': 1.4 - 0.3 * win(f, 5852, 5862) + 0.25 * win(f, 5858, 5870), 'S13_peel': 1.25}[n]
    hz = (0.0, (0.05, 0.04, 0.08)) if f < F_ONE2 else (0.0, (0.05, 0.04, 0.08)) if f < F_G3 else (float(arg('--hzk', '0.35')), (0.030, 0.024, 0.055))
    keyk = 0.0 if f < 5300 else 60.0 if f < F_G3 else 70.0
    tail = 8.0 if f < F_RELEASE + 8 else 2.5
    head = 0.0 if f < 5300 else 900.0
    return sky, exp, hz, keyk, tail, head
for f in range(KA, KB + 1):
    sky, exp, hz, keyk, tail, head = look_keys(f)
    SKY.default_value = sky; SKY.keyframe_insert('default_value', frame=f)
    sc.view_settings.exposure = exp; sc.view_settings.keyframe_insert('exposure', frame=f)
    GN['HZ_K'].outputs[0].default_value = hz[0]; GN['HZ_K'].outputs[0].keyframe_insert('default_value', frame=f)
    GN['HZ_C'].outputs[0].default_value = (*hz[1], 1); GN['HZ_C'].outputs[0].keyframe_insert('default_value', frame=f)
    side = win(f, 5832, 5838)
    key.location = (lerp(2.0, -3.2, side), lerp(0.5, 1.2, side), lerp(6.5, 1.5, side)); tkey.location = (lerp(2.0, 3.2, side), lerp(0.5, 1.2, side), lerp(6.5, 1.5, side))
    for o_ in (key, tkey):
        o_.rotation_euler = (Vector((0, 0.4, 0.6)) - Vector(o_.location)).to_track_quat('-Z', 'Y').to_euler(); o_.keyframe_insert('location', frame=f); o_.keyframe_insert('rotation_euler', frame=f)
    kk = keyk * (1 - 0.5 * side)
    for o_ in (key, tkey):
        o_.visible_glossy = side > 0.5; o_.keyframe_insert('visible_glossy', frame=f)
        o_.data.color = (lerp(0.95, 1.0, side), lerp(0.93, 0.84, side), lerp(1.0, 0.72, side)); o_.data.keyframe_insert('color', frame=f)
    for l_ in (key.data, tkey.data): l_.energy = kk; l_.keyframe_insert('energy', frame=f)
    rim.data.energy = keyk * 0.6; rim.data.keyframe_insert('energy', frame=f)
    TAILK.default_value = tail; TAILK.keyframe_insert('default_value', frame=f)
    tl.energy = tail * 3.0 * (1 - win(f, F_RELEASE, F_RELEASE + 4)); tl.keyframe_insert('energy', frame=f)
    for h in HEAD + THEAD: h.data.energy = head; h.data.keyframe_insert('energy', frame=f)
    bw = win(f, 5681, 5687) * (1 - win(f, 5694, 5704))
    bright.location = (1.6, lerp(-7.0, 5.0, win(f, 5680, 5704)), 4.5); bright.keyframe_insert('location', frame=f)
    bright.data.energy = 2600.0 * bw; bright.data.keyframe_insert('energy', frame=f)
    TFILL.data.energy = float(arg('--tfillk', '40')) * win(f, 5850, 5866); TFILL.data.keyframe_insert('energy', frame=f)
    S7FILL.data.energy = float(arg('--s7fill', '40000')) * (1.0 if F_ONE2 <= f < 5500 else 0.0); S7FILL.data.keyframe_insert('energy', frame=f)
vis_key([TFILL], lambda f: f >= 5806)
vis_key([ext, S7FILL], lambda f: F_ONE2 <= f < 5500)
# F2b S7: two roofless shells at the town's near edge read as black boxes from this high camera once the edge is no longer sliced
def _under(o, names):
    while o is not None:
        if o.name in names: return True
        o = o.parent
    return False
S7_HIDE = [o for o in TOWN if o.type == 'MESH' and _under(o, set(arg('--s7hide', 'p3bld_2_L,p3bld_3_L').split(',')))]
vis_key(S7_HIDE, lambda f: B_ON(f) and not (F_ONE2 <= f < 5500))
log('F2b S7 hidden', [o.name for o in S7_HIDE])
vis_key([plinth] + ([lanewalls] if lanewalls else []), lambda f: f >= 5772)
log('keys done')

# ------------------------------------------------------------------------------------------------ render
SPP = int(arg('--spp', '96'))
P3.cycles(sc, spp=SPP, res=(RES, RES * 9 // 16), mblur=True, shutter=0.5, persistent=True, clamp_ind=3.0, noise=float(arg('--noise', '0.03')))
sc.render.motion_blur_position = 'START'
if '--cpu' in argv: sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(arg('--threads', '6'))
cy = sc.cycles; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 6; cy.volume_bounces = 0; cy.transparent_max_bounces = 8
P3.grade(sc, exposure=0.4)
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.quality = 92
for o in CAR['meshes'] + TWIN_MESHES:
    if any(k in o.name for k in ('Wheel', 'Tyre', 'Rim', 'rim', 'wheel', 'disc', 'Disc', 'nut', 'centrelock')):
        try: o.cycles.motion_steps = 3
        except Exception: pass
sc.render.fps = FPS; sc.frame_start, sc.frame_end = KA, KB
OUT = arg('--out', os.path.join(HERE, 'frames', TAG)); os.makedirs(OUT, exist_ok=True)
log('READY frames', FRAMES[0], FRAMES[-1], 'n', len(FRAMES), 'res', RES, 'spp', SPP, 'car', CARM.__name__)
try: log('assert_car', CARM.assert_car(strict=False) or 'ok')
except Exception as ex: log('assert_car', ex)
if arg('--saveblend'):                                                              # the final: everything keyed, the ribbon as shape keys
    f0r, f1r = max(KA, 5804), KB
    P0, ys0 = ribbon_coords(f0r); ribbon_shape(f0r)
    uv = []
    for i in range(NRB - 1):
        for (u_, v_) in ((-6.0, 0), (-6.0, 1), (6.0, 1), (6.0, 0)): uv.append((u_, v_))
        for _ in range(12): uv.append((0, 0))
    rib.data.uv_layers['UVMap'].data.foreach_set('uv', np.array(uv, dtype=np.float32).ravel())
    rib.shape_key_add(name='Basis', from_mix=False)
    for f in range(f0r, f1r + 1):
        Pk, _ = ribbon_coords(f); kb = rib.shape_key_add(name=f'f{f}', from_mix=False); kb.data.foreach_set('co', Pk.ravel())
        for g in (f - 1, f, f + 1):
            kb.value = 1.0 if g == f else 0.0; kb.keyframe_insert('value', frame=g)
    interp(rib.data.shape_keys, 'LINEAR'); rib.cycles.use_deform_motion = True
    sc.render.filepath = os.path.join(HERE, 'frames', 'final', '#####')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg('--saveblend')), compress=False)
    log('SAVED', arg('--saveblend'), 'ribbon keys', f0r, f1r)
if '--save' in argv:
    sc.frame_set(FRAMES[0]); ribbon_shape(FRAMES[0]); bpy.ops.wm.save_as_mainfile(filepath=arg('--save')); log('saved', arg('--save'))
if '--norender' in argv:
    for fr in (FRAMES[0], FRAMES[len(FRAMES) // 2], FRAMES[-1]):
        sc.frame_set(fr); ribbon_shape(fr); C.view_layer.update()
        from bpy_extras.object_utils import world_to_camera_view as w2c
        tw_ = D.objects['TWIN_ROOT'].matrix_world @ Vector((0, 0, 0.65)); he_ = root.matrix_world @ Vector((0, 0, 0.65))
        log('proj', fr, 'hero', tuple(round(v, 2) for v in w2c(sc, cam, he_)), 'twin', tuple(round(v, 2) for v in w2c(sc, cam, tw_)))
        log('dry', fr, shot_of(fr)[0], 'car', tuple(round(v, 2) for v in root.matrix_world.translation), 'cam', tuple(round(v, 2) for v in cam.matrix_world.translation), 'bend', round(bend_deg(fr), 1))
    if '--hub' in argv:
        from bpy_extras.object_utils import world_to_camera_view as w2c
        sc.frame_set(5336); C.view_layer.update(); hv = w2c(sc, cam, D.objects['HUB_RR'].matrix_world.translation)
        open(os.path.join(HERE, 'hub_5336.txt'), 'w').write(f'{hv.x * 1920:.1f} {(1 - hv.y) * 1080:.1f}\n'); log('hub', hv)
    log('F2_DONE (no render)')
else:
    n = 0; t_r = time.time()
    for fr in FRAMES:
        fp = os.path.join(OUT, f'{fr:05d}.jpg')
        if os.path.exists(fp) and os.path.getsize(fp) > 200 and '--force' not in argv: continue
        if 5293 <= fr <= 5311: continue                                             # the 2D feed pull (f2_comp.py)
        sc.frame_set(fr); ribbon_shape(fr)
        v = v_app(fr); rule = CARM.blur_rule(max(0.01, v), FPS, axle='R', close_up=shot_of(fr)[0] in ('S2_squat', 'S3_launch_hold', 'S9_canyon', 'S10_curl'))
        if '--noblur' in argv: sc.render.use_motion_blur = False
        else:
            rule = dict(rule); rule['steps'] = min(rule['steps'], int(arg('--maxsteps', '8'))); CARM.apply_blur(sc, rule)
        sc.render.filepath = fp; t1 = time.time(); bpy.ops.render.render(write_still=True); n += 1
        log('frame', fr, f'{time.time() - t1:.2f}s', shot_of(fr)[0], 'v', round(v * 3.6), 'blur', rule['mode'], rule['steps'])
    log(f'F2_DONE rendered {n} frames, {(time.time() - t_r) / max(n, 1):.2f} s/frame')
