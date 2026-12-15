# EPIC COPY (cut2/work/M_epic, epic_reflect Dec 13: cut2/work/M + --epic = hook_epic.py). # CUT 2 COPY (cut2/work/M, refine_DM Dec 11: cut1/work/M5 + --carp4 + --cut2 = hook_cut2.py). # CUT1 M5 COPY (cut1/work/M5, Dec 10: cut1/work/M + phase3/r5/hall hook_hall/hook_r5/arm_kit + hoist-in-tile fix in hook_r3). CUT1 COPY (cut1/work/M, from phase3/r3/hall, Dec 10; adds hook_cut1.py with --cut1). PHASE 3 ROUND 3 COPY (r3/hall, from r2/hall): exec chain mballet_p3.py -> hook_f4.py -> hook_f4_r2.py -> hook_hall.py (--hall)
"""Section M (Animatic V3): the mechanical ballet, f4731-5236 (157.69-174.53 s). Dec 6 2026 redesign of animatic2/work/D/ballet.py.

THE FEED BUILDS THE CAR IT HAS BEEN SHOWING HER, AND THE REFLECTION ALREADY KNOWS HOW IT ENDS.
The finished Ultraviolet car (car_v3) lives mirrored in the glass floor from the first frame. Above it every part arrives as a flat,
glowing 4:5 content tile (the real part squashed flat on a lit card = its picture), gains depth, its card rolls away, and the now heavy
part seats ON a beat (overshoot, settle, the carrier takes the load). Build order from Porsche's own pages (see STATUS.md): the
powertrain as a unit on a mobile carrier (flat-six, gearbox, both axles with spring struts, PCCB discs and yellow calipers, no wheels),
the body lowered from a raised tile while the carrier rises (rev 2), wheels with one centre-lock nut each, the wing on its two
uprights on the engine lid, lid shut last, down onto its tyres = onto its reflection. The body arrives as an unloaded grey
placeholder and the Ultraviolet loads into the paint from the floor upward (a separate cover shell; the paint material is untouched).

    Blender -b -P mballet.py -- [--fr a-b] [--step n] [--stills f,f,..] [--res 1280x720] [--samples n] [--tag x] [--dry] [--land]
  (never a literal "--frames": tools/collide_check.py would take it for its own)
Writes frames/m<tag>/#####.jpg (absolute master frames) and data/m_state.json. --dry builds and steps a few frames without rendering.
--land renders nothing by itself: it leaves the scene at the landed frame for the collision gate."""
import bpy, bmesh, os, sys, math, json, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); A3 = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/animatic3'   # P3 copy: V3 read only
sys.dont_write_bytecode = True                                                                    # never write into animatic3
sys.path.insert(0, os.path.join(A3, 'work', 'M')); sys.path.insert(0, os.path.join(A3, '..', 'phase3', 'car'))
import dlib as L_                                                                                  # CUT 2: --carp4 uses refine_car's car_p4
if '--carp4' in sys.argv or ('--carp3' not in sys.argv and os.path.exists(os.path.join(A3, '..', 'phase3', 'car', 'CAR_P4_READY'))):   # CUT 2 default: car_p4 once it is approved
    if os.path.exists(os.path.join(A3, '..', 'phase3', 'car', 'car_p4.py')): import car_p4 as car_v3
    else:
        import car_p3 as car_v3; car_v3.CAR_V3_BLEND = os.path.join(os.path.dirname(car_v3.__file__), 'car_p4.blend')
else: import car_p3 as car_v3                                                                    # P3: corrected wing, same API
print('[cut2] car module', car_v3.__name__, 'blend', getattr(car_v3, 'CAR_V3_BLEND', '?'), flush=True)
from dlib import D, C, mat, box, cyl, smooth, ease, spline
tl = L_.tl; sc = C.scene; random.seed(7)
FILM = os.path.abspath(os.path.join(A3, '..', '..')); ENGINE_BLEND = os.path.join(FILM, 'engine', 'scene.blend')
F0, F1 = 4731, 5236
I4 = Matrix.Identity(4)
def bt(bar, beat=1.0):
    """master seconds of bar (1 = 157.688, the break's first bar) and beat (1..4.99, fractions = 16ths etc.)"""
    i0 = tl.beat_index(157.70); b = i0 + 4 * (bar - 1) + (beat - 1); i = int(math.floor(b)); u = b - i
    return round((tl.BEATS[i] + (tl.BEATS[i + 1] - tl.BEATS[i]) * u) * 30) / 30.0        # snapped to the frame the film shows it on (frame = round(t*30))
def fr_of(t): return round(t * 30)
def back_out(u, s=1.7):
    u = min(max(u, 0.0), 1.0) - 1; return u * u * ((s + 1) * u + s) + 1
def clamp01(u): return min(max(u, 0.0), 1.0)
def ring(s, A, tau, per):
    """a landed mass settling: 0 before contact, a damped swing after (s = seconds since contact)"""
    return 0.0 if s <= 0 else A * math.exp(-s / tau) * math.sin(2 * math.pi * s / per)

# ------------------------------------------------------------------ the cue sheet (everything lands on the grid)
T_REV1 = bt(1, 1)             # 4731  the tach hub is the crank pulley: the engine post
T_ENG = bt(2, 1)              # 4806  the flat-six seats on the carrier
T_GBX = bt(2, 3)              # 4843  the gearbox mates with the engine
T_AX = dict(RL=bt(3, 1), RR=bt(3, 2), FL=bt(4, 1), FR=bt(4, 2))          # 4881 4899 4956 4974  axle corners: strut, disc, yellow caliper
T_MARRY = bt(5, 1)            # 5031  rev 2: the body meets the powertrain
T_POST = [bt(5, 1.25), bt(5, 1.5), bt(5, 1.75), bt(5, 2)]                 # the four lift posts take the sills, 16ths
T_WH = dict(FL=bt(5, 3), RL=bt(5, 4), RR=bt(6, 2), FR=bt(6, 3))          # 5068 5087 | 5124 5143  wheels: the left pair (front, rear), then the right pair (rear, front)
T_WING = bt(6, 1)             # 5106  the wing on its uprights lands on the lid (bar 6 downbeat, between the two pairs of wheels)
T_LID = bt(7, 1)              # 5181  the lid shuts: the car is complete
T_LOWER = bt(7, 2)            # 5199  the lift lets go
T_DOWN = bt(7, 3)             # 5218  onto its tyres, onto its reflection
L0, LM = 0.35, 0.62           # the carrier's build height and the height where body and powertrain meet (m above the final car)
LID_OPEN = math.radians(12.0)
def lift(t):
    """height of the powertrain / the whole car above its final place"""
    z = L0 + (LM - L0) * ease5((t - (T_MARRY - 0.62)) / 0.62)                       # the carrier rises into the body
    if t > T_LOWER:                                                                 # the lift lowers it under control; the tyres touch on T_DOWN with a little speed left
        u = clamp01((t - T_LOWER) / (T_DOWN - T_LOWER)); z -= LM * (0.78 * u * u * (3 - 2 * u) + 0.22 * u * u)
    for T_, A in ((T_ENG, 0.016), (T_GBX, 0.008), (T_AX['RL'], 0.006), (T_AX['RR'], 0.006), (T_AX['FL'], 0.006), (T_AX['FR'], 0.006), (T_MARRY, 0.020)):
        if T_ < t < T_LOWER: z -= ring(t - T_, A, 0.10, 0.26)                       # the carrier takes each load
    return max(z, 0.0)
def ease5(u): u = clamp01(u); return u * u * u * (u * (u * 6 - 15) + 10)
def body_bounce(t):
    """touch-down: the springs take the weight (body only; the wheels stay on the floor). Exactly zero from 0.5 s after."""
    s = t - T_DOWN
    return 0.0 if s <= 0 or s > 0.5 else -0.040 * math.exp(-s / 0.11) * math.sin(2 * math.pi * s / 0.40) * (1 - smooth(0.36, 0.5, s))

# ------------------------------------------------------------------ scene: the car, its mirror image, the flat-six
for o in list(D.objects): D.objects.remove(o, do_unlink=True)
CAR = car_v3.setup(lid_animation=True)
root, body, corner = CAR['root'], CAR['body'], CAR['corner']
C.view_layer.update()
CARMESH = list(CAR['meshes'])
def link(o): sc.collection.objects.link(o); return o
def empty(name, parent=None, M=None):
    e = D.objects.new(name, None); link(e); e.empty_display_size = 0.1; e.rotation_mode = 'XYZ'
    if parent: e.parent = parent
    if M is not None: e.matrix_basis = M
    return e
def bbox_of(objs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != 'MESH' or o.hide_render or not o.visible_camera: continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
    return lo, hi
def meshes_under(o): return ([o] if o.type == 'MESH' else []) + [c for c in o.children_recursive if c.type == 'MESH']

# THE REFLECTION COMES FIRST: the finished car, mirrored under the glass floor, static, from the first frame to the last.
MIR = D.objects.new('MIRROR', None); link(MIR); MIRS = []
for o in CARMESH:
    m_ = o.copy(); m_.name = 'mir_' + o.name; link(m_); mw_ = o.matrix_world.copy(); m_.parent = MIR; m_.matrix_parent_inverse = I4.copy(); m_.matrix_world = mw_; MIRS.append(m_)
MIR.scale = (1, 1, -1)
REC_M = D.collections.new('recv_mirror'); EXC_M = D.collections.new('excl_mirror')      # light linking: the lamps under the glass light only the reflection,
for o in MIRS: REC_M.objects.link(o); EXC_M.objects.link(o)                              # and the lamps above the glass never light it (the floor does not block light)
for co in EXC_M.collection_objects: co.light_linking.link_state = 'EXCLUDE'
def only_mirror(lo): lo.light_linking.receiver_collection = REC_M
def never_mirror(lo): lo.light_linking.receiver_collection = EXC_M

def append_engine():
    with D.libraries.load(ENGINE_BLEND, link=False) as (src, dst): dst.objects = list(src.objects)
    def under(o):
        p = o
        while p is not None:
            if p.name.startswith('Crankshaft centre'): return True
            p = p.parent
        return False
    keep = []
    for o in dst.objects:
        if o is None: continue
        if under(o): keep.append(o); link(o)
        else: D.objects.remove(o, do_unlink=True)
    return next(o for o in keep if o.name.startswith('Crankshaft centre')), keep
DATUM, ENG = append_engine(); C.view_layer.update()
ENGM = [o for o in ENG if o.type == 'MESH']
oil_m = mat('M_oilway', (0.20, 0.20, 0.22), 0.4, 0.6, emit=(0.26, 0.02, 1.0), es=0.0)
for o in ENGM:
    if o.name.startswith(('Raised oil gallery', 'Crankcase oilway', 'Horizontally opposed cylinder water jacket')):
        for s in o.material_slots: s.material = oil_m
OIL_ES = oil_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
ENG_TOP = [o for o in ENGM if bbox_of([o])[1].z > 0.775]          # intake side: hidden once the body covers it (never under an open lid)
PUL = None
for o in ENGM:
    if o.name.startswith('Pulley face'):
        lo, hi = bbox_of([o]); c = (lo + hi) / 2
        if abs(c.x) < 0.09 and (PUL is None or abs(c.z - 0.55) < abs(PUL[0].z - 0.55)): PUL = (c, (hi.x - lo.x) / 2)
if PUL is None: PUL = (Vector((0.0, 2.09, 0.55)), 0.07)
print('engine', len(ENGM), 'meshes; crank pulley', [round(x, 3) for x in PUL[0]], 'r', round(PUL[1], 3), '; hidden under the body', len(ENG_TOP), flush=True)

# ------------------------------------------------------------------ materials for the stand-in drivetrain, carrier, tiles
cast_m = D.materials.get('AlSi • shot blasted casting') or mat('M_cast', (0.55, 0.56, 0.58), 0.55, 0.9)
steel_m = mat('M_steel', (0.55, 0.56, 0.58), 0.32, 1.0); dark_m = mat('M_dark', (0.035, 0.035, 0.04), 0.5, 0.3)
spring_m = mat('M_spring', (0.10, 0.10, 0.11), 0.38, 0.7); yel_m = mat('M_yellow', (0.92, 0.60, 0.02), 0.5)
boot_m = mat('M_boot', (0.02, 0.02, 0.022), 0.75); zinc_m = mat('M_zinc', (0.72, 0.70, 0.62), 0.3, 1.0)
def tube(name, p0, p1, r, m, seg=16, r2=None):
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
    o = cyl(name, r, d.length, (p0 + p1) / 2, m, seg=seg, r2=r2); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o
def coil(name, p0, p1, r, wire, turns, m):
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0; n = 14 * turns; bm = bmesh.new(); rings = []
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n; ctr = Vector((r * math.cos(a), r * math.sin(a), d.length * i / n))
        tan = Vector((-r * math.sin(a), r * math.cos(a), d.length / (2 * math.pi * turns))).normalized(); e1 = Vector((math.cos(a), math.sin(a), 0)); e2 = tan.cross(e1)
        rings.append([bm.verts.new(ctr + (e1 * math.cos(b) + e2 * math.sin(b)) * wire) for b in (0, 1.257, 2.513, 3.770, 5.027)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(5): bm.faces.new((a_[k], a_[(k + 1) % 5], b_[(k + 1) % 5], b_[k]))
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = link(D.objects.new(name, me))
    o.location = p0; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for p in me.polygons: p.use_smooth = True
    return o
def hexbolt(name, head_r=0.011, length=0.03, m=None):
    """a hex-head bolt along local +z, the head at z=0..0.008, the shank below it"""
    h = cyl(name, head_r, 0.008, (0, 0, 0.004), m or zinc_m, seg=6); s = cyl(name + '_sh', head_r * 0.55, length, (0, 0, -length / 2), m or zinc_m, seg=10)
    piv = empty(name + '_piv'); h.parent = piv; s.parent = piv; return piv, [h, s]

# the gearbox (PDK) and what carries the axles: stand-ins, plain shapes, no invented detail. It sits ahead of the engine, between the rear wheels.
CR = Vector((0.0, 0.0, DATUM.matrix_world.translation.z))        # crank axis height
HUBP = {c: corner[c][0].matrix_world.translation.copy() for c in corner}
GBX = []
GBX.append(tube('gbx_bell', (0, 1.405, CR.z), (0, 1.26, CR.z), 0.215, cast_m, seg=28, r2=0.165))
gb = box('gbx_case', (0.34, 0.66, 0.30), (0, 0.94, CR.z - 0.03), cast_m, bevel=0.035); GBX.append(gb)
for k in range(5): GBX.append(box('gbx_rib', (0.36, 0.014, 0.32), (0, 0.70 + 0.11 * k, CR.z - 0.03), cast_m))
GBX.append(tube('gbx_nose', (0, 0.61, CR.z - 0.03), (0, 0.44, CR.z - 0.03), 0.12, cast_m, seg=24, r2=0.075))
GBX.append(tube('gbx_diff', (-0.20, HUBP['RL'].y, HUBP['RL'].z + 0.03), (0.20, HUBP['RL'].y, HUBP['RL'].z + 0.03), 0.125, cast_m, seg=28))
for sx in (-1, 1): GBX.append(tube('gbx_flange', (sx * 0.20, HUBP['RL'].y, HUBP['RL'].z + 0.03), (sx * 0.235, HUBP['RL'].y, HUBP['RL'].z + 0.03), 0.062, steel_m, seg=24))
GBX.append(box('gbx_pan', (0.30, 0.50, 0.03), (0, 0.95, CR.z - 0.195), dark_m, bevel=0.008))
GBX.append(box('rear_crossmember', (1.02, 0.07, 0.06), (0, 0.80, CR.z - 0.24), dark_m, bevel=0.012))
FRONTX = [box('front_crossmember', (1.04, 0.09, 0.06), (0, HUBP['FL'].y + 0.02, 0.215), dark_m, bevel=0.012),
          tube('steering_rack', (-0.42, HUBP['FL'].y - 0.14, 0.27), (0.42, HUBP['FL'].y - 0.14, 0.27), 0.026, cast_m)]
AXP = {}
for c in corner:
    h = HUBP[c]; sx = 1 if h.x > 0 else -1; rear = c[0] == 'R'; P = []
    P.append(box('knuckle_' + c, (0.085, 0.15, 0.25), (h.x - sx * 0.085, h.y, h.z), cast_m, bevel=0.02))
    P.append(tube('spindle_' + c, (h.x - sx * 0.05, h.y, h.z), (h.x + sx * 0.085, h.y, h.z), 0.034, steel_m, seg=20))
    lo_ = Vector((h.x - sx * 0.14, h.y + (0.05 if rear else 0.0), h.z - 0.09)); hi_ = Vector((h.x - sx * 0.25, h.y + (0.07 if rear else 0.03), h.z + 0.42))
    ax = hi_ - lo_
    P.append(tube('damper_' + c, lo_, lo_ + ax * 0.55, 0.027, dark_m)); P.append(tube('rod_' + c, lo_ + ax * 0.55, hi_, 0.011, steel_m))
    P.append(coil('spring_' + c, lo_ + ax * 0.40, lo_ + ax * 0.97, 0.055, 0.0075, 7, spring_m))
    P.append(tube('seat_' + c, lo_ + ax * 0.385, lo_ + ax * 0.40, 0.066, dark_m)); P.append(tube('isolator_' + c, lo_ + ax * 0.97, lo_ + ax * 1.0, 0.068, yel_m))
    if rear:
        P.append(tube('shaft_' + c, (sx * 0.235, h.y, h.z + 0.03), (h.x - sx * 0.12, h.y, h.z), 0.020, steel_m))
        P.append(tube('boot_' + c, (sx * 0.24, h.y, h.z + 0.03), (sx * 0.33, h.y, h.z + 0.022), 0.05, boot_m, r2=0.028))
        P.append(tube('boot2_' + c, (h.x - sx * 0.21, h.y, h.z + 0.006), (h.x - sx * 0.12, h.y, h.z), 0.028, boot_m, r2=0.05))
        for dy in (-0.16, 0.17): P.append(tube('link_' + c, (h.x - sx * 0.10, h.y + dy * 0.6, h.z - 0.10), (sx * 0.30, h.y + dy, h.z - 0.12), 0.013, dark_m))
    else:
        P.append(tube('arm_' + c, (h.x - sx * 0.10, h.y, h.z - 0.11), (sx * 0.34, h.y + 0.02, 0.215), 0.022, dark_m))
        P.append(tube('tierod_' + c, (h.x - sx * 0.10, h.y - 0.13, h.z - 0.02), (sx * 0.42, h.y - 0.14, 0.27), 0.011, steel_m))
    AXP[c] = P
C.view_layer.update()

# ------------------------------------------------------------------ the shared shader controls
CTRL = D.node_groups.new('M_CTRL', 'ShaderNodeTree'); go_ = CTRL.nodes.new('NodeGroupOutput'); VAL = {}
for k in ('front', 'front2', 'wr', 'wa', 'fo', 'shim'):
    CTRL.interface.new_socket(k, in_out='OUTPUT', socket_type='NodeSocketFloat'); v = CTRL.nodes.new('ShaderNodeValue'); CTRL.links.new(v.outputs[0], go_.inputs[k]); VAL[k] = v
def Mth(N, Lk, op, a, b=None, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: Lk.new(x, n.inputs[i])
    return n.outputs[0]
UVC = (0.26, 0.02, 1.0)

# tiles: a 4:5 card that glows like a screen (object colour: r = glow, g = 1 for an unloaded grey placeholder, a = opacity)
def card_mat():
    m = D.materials.new('M_tile'); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; out = N['Material Output']
    for n in list(N):
        if n != out: N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['UV'], sp.inputs[0]); u, v = sp.outputs['X'], sp.outputs['Y']
    oi = N.new('ShaderNodeObjectInfo'); oc = N.new('ShaderNodeSeparateColor'); Lk.new(oi.outputs['Color'], oc.inputs[0]); g = N.new('ShaderNodeGroup'); g.node_tree = CTRL
    # rounded corners (the card is 1 x 1.25: work in units of the width)
    ax = Mth(N, Lk, 'SUBTRACT', Mth(N, Lk, 'ABSOLUTE', Mth(N, Lk, 'SUBTRACT', u, 0.5)), 0.5 - 0.055)
    ay = Mth(N, Lk, 'SUBTRACT', Mth(N, Lk, 'MULTIPLY', Mth(N, Lk, 'ABSOLUTE', Mth(N, Lk, 'SUBTRACT', v, 0.5)), 1.25), 0.625 - 0.055)
    qx = Mth(N, Lk, 'MAXIMUM', ax, 0.0); qy = Mth(N, Lk, 'MAXIMUM', ay, 0.0)
    inside = Mth(N, Lk, 'LESS_THAN', Mth(N, Lk, 'SQRT', Mth(N, Lk, 'ADD', Mth(N, Lk, 'MULTIPLY', qx, qx), Mth(N, Lk, 'MULTIPLY', qy, qy))), 0.055)
    # a loaded post: a lit backdrop, a little brighter low in the frame (a product photo's floor)
    ramp = N.new('ShaderNodeValToRGB'); Lk.new(v, ramp.inputs['Fac']); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.50, 0.49, 0.60, 1); cr.elements[1].position = 1.0; cr.elements[1].color = (0.05, 0.04, 0.11, 1)
    for pos, col in ((0.31, (0.86, 0.85, 0.96, 1)), (0.35, (0.34, 0.31, 0.52, 1))): e_ = cr.elements.new(pos); e_.color = col
    # an unloaded post: the feed's grey placeholder with the loading shimmer travelling across it
    band = Mth(N, Lk, 'SUBTRACT', Mth(N, Lk, 'ADD', u, Mth(N, Lk, 'MULTIPLY', v, 0.35)), g.outputs['shim'])
    sh = Mth(N, Lk, 'POWER', 2.718, Mth(N, Lk, 'MULTIPLY', Mth(N, Lk, 'MULTIPLY', band, band), -40.0))
    grey = N.new('ShaderNodeMix'); grey.data_type = 'RGBA'; Lk.new(sh, grey.inputs['Factor']); grey.inputs['A'].default_value = (0.30, 0.30, 0.33, 1); grey.inputs['B'].default_value = (0.62, 0.60, 0.72, 1)
    col = N.new('ShaderNodeMix'); col.data_type = 'RGBA'; Lk.new(oc.outputs['Green'], col.inputs['Factor']); Lk.new(ramp.outputs['Color'], col.inputs['A']); Lk.new(grey.outputs['Result'], col.inputs['B'])
    geo = N.new('ShaderNodeNewGeometry'); st = Mth(N, Lk, 'MULTIPLY', oc.outputs['Red'], Mth(N, Lk, 'SUBTRACT', 1.0, Mth(N, Lk, 'MULTIPLY', geo.outputs['Backfacing'], 0.72)))
    em = N.new('ShaderNodeEmission'); Lk.new(col.outputs['Result'], em.inputs['Color']); Lk.new(Mth(N, Lk, 'MULTIPLY', st, 1.9), em.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); Lk.new(Mth(N, Lk, 'MULTIPLY', inside, oi.outputs['Alpha']), mx.inputs[0]); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(em.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'DITHERED'
    except Exception as ex: print('dithered fallback', ex)
    m.use_backface_culling = False
    return m
CARD_M = card_mat()
def card_obj(name, w):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); nx, ny = 16, 20; h = 1.25 * w
    vs = [[bm.verts.new(((i / nx - 0.5) * w, (j / ny - 0.5) * h, 0)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for lp, q in zip(f.loops, ((i / nx, j / ny), ((i + 1) / nx, j / ny), ((i + 1) / nx, (j + 1) / ny), (i / nx, (j + 1) / ny))): lp[uvl].uv = q
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(CARD_M); o = link(D.objects.new(name, me))
    md = o.modifiers.new('roll', 'SIMPLE_DEFORM'); md.deform_method = 'BEND'; md.deform_axis = 'X'; md.angle = 0.0
    o.color = (0, 0, 0, 1); o.visible_shadow = False; return o, md

# ------------------------------------------------------------------ groups: a part and its tile
GR = {}; ORDER = []
class Grp:
    """objs: top-level objects (re-parented to the group's flattening empty). n: the tile's normal (the picture faces +n), up: the card's long side.
    T: the seat time. stage: where the tile stops and the part gains depth, relative to home (the part travels -stage to seat). far: where the tile
    glides in from, relative to the stage. Times before T: glide dg, hold, depth dd, home dh."""
    def __init__(s, name, objs, n, up, T, stage, far, parent=None, pad=1.22, dg=0.55, hold=0.12, dd=0.30, dh=0.30, A=0.012, grey=0.0, k0=0.022, wmin=0.0,
                 light=0.0, peel=True, spin=0.0, cardoff=(0, 0), keep_card=False, t_in=None, soft=False, t_dead=1e9, glow_in=0.12, floorline=True, mirror=True):
        s.name = name; s.T = T; s.stage = Vector(stage); s.far = Vector(far); s.A = A; s.grey = grey; s.k0 = k0; s.spin = spin; s.keep_card = keep_card
        s.dg, s.hold, s.dd, s.dh = dg, hold, dd, dh; s.peel = peel; s.soft = soft; s.t_dead = t_dead; s.glow_in = glow_in; s.painted = []
        s.parent = parent or root; s.meshes = [m for o in objs for m in meshes_under(o)]
        for m in s.meshes:
            if m.hide_render: m['m_off'] = 1                                         # switched off in car_v3.blend: stays off
        lo, hi = bbox_of(s.meshes); n = Vector(n).normalized(); upv = Vector(up).normalized(); x = upv.cross(n).normalized(); upv = n.cross(x).normalized()
        cs = [Vector((a, b, c_)) for a in (lo.x, hi.x) for b in (lo.y, hi.y) for c_ in (lo.z, hi.z)]
        px = [p.dot(x) for p in cs]; py = [p.dot(upv) for p in cs]; pn = [p.dot(n) for p in cs]
        s.w = max(wmin, max(max(px) - min(px), (max(py) - min(py)) / 1.25) * pad); s.h = 1.25 * s.w
        fl = (-(max(py) - min(py)) / 2 + 0.19 * s.h) if floorline else 0.0             # the part's foot on the backdrop's floor line
        P = x * ((max(px) + min(px)) / 2 + cardoff[0]) + upv * ((max(py) + min(py)) / 2 + cardoff[1] + fl) + n * (min(pn) - 0.004)
        Bw = Matrix.Translation(P) @ Matrix((x, upv, n)).transposed().to_4x4()
        s.depth = max(pn) - min(pn); s.n = n
        s.B = s.parent.matrix_world.inverted() @ Bw                                   # rest matrix in the parent's space
        s.G = empty('G_' + name, s.parent, s.B)
        for o in objs:
            mw = o.matrix_world.copy(); o.parent = s.G; o.matrix_parent_inverse = Bw.inverted(); o.matrix_basis = mw
        s.card, s.roll = card_obj('tile_' + name, s.w); s.card.parent = s.parent; s.card.matrix_basis = s.B
        s.mcard, s.mroll = card_obj('tile_' + name + '_mir', s.w)                      # the tile's own glow in the glass floor
        s.lamp = None
        if light:
            l = D.lights.new('tile_light_' + name, 'AREA'); l.shape = 'RECTANGLE'; l.size = s.w * 0.8; l.size_y = s.h * 0.8; l.energy = 0.0; l.color = (0.92, 0.90, 1.0); l.use_shadow = False
            s.lamp = link(D.objects.new('tile_light_' + name, l)); s.lamp.parent = s.card; s.lamp.location = (0, 0, 0.02); s.lamp.rotation_euler = (math.pi, 0, 0); s.lE = light * 0.22; never_mirror(s.lamp)
        s.t_h0 = T - dh; s.t_d1 = s.t_h0 + 0.04; s.t_d0 = s.t_d1 - dd; s.t_st = s.t_d0 - hold; s.t_in = s.t_st - dg
        if t_in is not None: s.t_in = t_in; s.t_st = t_in + dg
        s.mirror = mirror; s.hidden = None; GR[name] = s; ORDER.append(s)
    def hide(s, v):
        if s.hidden != v:
            s.hidden = v
            for m in s.meshes:
                if not m.get('m_off'): m.hide_render = v
    def state(s, t):
        """-> part offset (parent space), flatten k, card offset, roll, card glow, card scale"""
        u_g = clamp01((t - s.t_in) / s.dg); g_ = 1 - (1 - u_g) ** 3                      # glides in and slows (a conveyor, no hurry)
        k = s.k0 + (1 - s.k0) * back_out((t - s.t_d0) / s.dd, 1.4) if t > s.t_d0 else s.k0
        u_h = clamp01((t - s.t_h0) / s.dh)
        home = (0.85 * u_h * u_h * (3 - 2 * u_h) + 0.15 * u_h * u_h) if s.soft else u_h * u_h * (1.6 - 0.6 * u_h)       # leaves from rest, arrives with speed left: a heavy thing meeting its stop
        off = s.stage * (1 - home) + s.far * (1 - g_)
        if t > s.T and s.stage.length > 1e-6: off = off - s.stage.normalized() * ring(t - s.T, s.A, 0.07, 0.20)
        coff = s.stage + s.far * (1 - g_)
        up_ = clamp01((t - (s.t_d0 + 0.10)) / 0.34) if s.peel else 0.0
        glow = clamp01((t - s.t_in) / s.glow_in) * (1 + 0.7 * math.exp(-((t - s.t_d0) / 0.09) ** 2)) * (1 - up_ ** 2)
        return off, k, coff, up_, glow, home
    def update(s, t):
        if t < s.t_in or t > s.t_dead:
            s.hide(True); s.card.hide_render = True; s.mcard.hide_render = True
            if s.lamp: s.lamp.data.energy = 0.0
            return
        s.hide(False); off, k, coff, up_, glow, home = s.state(t)
        for o in s.painted: hid(o, k < 0.5)                                            # while it is a picture only the placeholder shell shows (no two skins in one plane)
        rot = Matrix.Rotation(s.spin * (1 - clamp01((t - s.t_d0) / (s.T - s.t_d0))) ** 2, 4, 'Z') if s.spin else I4
        s.G.matrix_basis = Matrix.Translation(off) @ s.B @ rot @ Matrix.Diagonal((1, 1, k, 1))
        gone = (up_ >= 1.0 or glow <= 0.002) and not s.keep_card
        s.card.hide_render = gone; s.mcard.hide_render = gone or not s.mirror
        if s.lamp and not s.keep_card: s.lamp.data.energy = 0.0 if gone else s.lE * glow
        if gone: return
        sc_ = 1 - 0.55 * up_ ** 2
        Mc = Matrix.Translation(coff) @ s.B @ Matrix.Translation((0, 0.25 * s.h * up_ ** 2, -0.003 - 0.35 * up_ ** 2)) @ Matrix.Diagonal((sc_, sc_, sc_, 1))
        s.card.matrix_basis = Mc; s.roll.angle = 5.2 * up_ ** 1.5; s.card.color = (glow, s.grey, 0, 1)
        Mw = s.parent.matrix_world @ Mc if s.parent != root else Matrix.Translation((0, 0, root.location.z)) @ Mc
        s.mcard.matrix_basis = Matrix.Diagonal((1, 1, -1, 1)) @ Mw; s.mroll.angle = s.roll.angle; s.mcard.color = (glow * 0.8, s.grey, 0, 1)

def reparent_keep(o, p):
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw

# the lid carries the wing: for this section the uprights, the aerofoil and its fences ride on the hinge, so they shut with the lid
HINGE = D.objects['Deck hinge axis']; HINGE.rotation_mode = 'XYZ'; HINGE_CLOSED = tuple(HINGE.get('closed_rot', (0.0, 0.0, 0.0)))
WING_OBJS = [o for o in D.objects if o.name.startswith(('RS • original aerofoil', 'RS • aerofoil fences', 'RS • upright')) and o.parent == body]
LIDBOLT = []                                                    # the six fasteners on the lid: they turn home after the wing lands
for o in list(HINGE.children):
    if o.name.startswith('Milled hex'):
        lo, hi = bbox_of([o]); c = (lo + hi) / 2
        w_ = min([x for x in HINGE.children if x.name.startswith('Captive washer')], key=lambda x: ((sum(bbox_of([x]), Vector()) / 2) - c).length)
        piv = empty('lidbolt_piv', HINGE); piv.matrix_parent_inverse = HINGE.matrix_world.inverted(); piv.matrix_world = Matrix.Translation(c); C.view_layer.update()
        reparent_keep(o, piv); reparent_keep(w_, piv); LIDBOLT.append(dict(piv=piv, base=piv.matrix_basis.copy(), side=1 if c.x > 0 else -1, y=c.y, objs=[o, w_]))
LIDBOLT.sort(key=lambda b: (b['y'], -b['side']))

# the paint's unloaded state: a grey placeholder shell 1.2 mm outside every painted panel, cut away from the floor upward as the colour loads.
# The Ultraviolet paint material itself is never touched (car_v3's guard would say so).
def cover_mat(key):
    m = D.materials.new('M_placeholder_' + key); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; b = N['Principled BSDF']; out = N['Material Output']
    b.inputs['Base Color'].default_value = (0.36, 0.36, 0.39, 1); b.inputs['Roughness'].default_value = 0.42; b.inputs['Metallic'].default_value = 0.0
    geo = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); Lk.new(geo.outputs['Position'], sp.inputs[0]); g = N.new('ShaderNodeGroup'); g.node_tree = CTRL
    d = Mth(N, Lk, 'SUBTRACT', sp.outputs['Z'], g.outputs[key])
    line = Mth(N, Lk, 'LESS_THAN', d, 0.022)                                           # the loading line: the last 2 cm above the cut glow Ultraviolet
    b.inputs['Emission Color'].default_value = (*UVC, 1); Lk.new(Mth(N, Lk, 'MULTIPLY', line, 5.0), b.inputs['Emission Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); Lk.new(Mth(N, Lk, 'GREATER_THAN', d, 0.0), mx.inputs[0]); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(b.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'DITHERED'
    except Exception as ex: print('dithered fallback', ex)
    return m
COVER_M = cover_mat('front'); COVER_W = cover_mat('front2'); CLEAR_M = D.materials.new('M_clear'); CLEAR_M.use_nodes = True
_n = CLEAR_M.node_tree.nodes; _tr = _n.new('ShaderNodeBsdfTransparent'); CLEAR_M.node_tree.links.new(_tr.outputs[0], _n['Material Output'].inputs['Surface'])
COVERS = []; PAINTED = []
if '--nocover' not in L_.argv():
    for o in list(CARMESH):
        if not any(s.material and s.material.name == car_v3.PAINT_NAME for s in o.material_slots): continue
        c_ = o.copy(); c_.data = o.data.copy(); c_.name = 'cover_' + o.name; link(c_)
        c_.parent = o.parent; c_.matrix_parent_inverse = o.matrix_parent_inverse.copy(); c_.matrix_basis = o.matrix_basis.copy()
        cm = COVER_W if o in WING_OBJS else COVER_M
        for s in c_.material_slots: s.material = cm if (s.material and s.material.name == car_v3.PAINT_NAME) else CLEAR_M
        if o in WING_OBJS: WING_OBJS.append(c_)
        dp = c_.modifiers.new('off', 'DISPLACE'); dp.strength = 0.0012; dp.mid_level = 0.0; c_.visible_shadow = False
        COVERS.append(c_); PAINTED.append((o, o in WING_OBJS))
C.view_layer.update()
print('placeholder shells', [c.name for c in COVERS], flush=True)

# ------------------------------------------------------------------ the cast, in build order
E_OBJS = [DATUM]
Grp('engine', E_OBJS, (0, 1, 0), (0, 0, 1), T_ENG, (0, 0, 0.55), (0, 0, 0), dg=0.01, hold=1.0, dd=0.40, dh=0.40, A=0.0, light=260, pad=1.10, t_in=T_REV1, glow_in=0.36, t_dead=T_MARRY + 0.17)     # rev 1: it is already there, the tach's hub is its pulley
Grp('gearbox', GBX, (1, 0, 0), (0, 0, 1), T_GBX, (0, -0.55, 0.0), (0.5, -2.6, 0.5), dh=0.32, A=0.010, light=120, pad=1.25, t_dead=T_MARRY + 0.17)
for c in ('RL', 'RR', 'FL', 'FR'):
    sx = 1 if HUBP[c].x > 0 else -1; fy = 1 if c[0] == 'R' else -1
    for n_ in ('Brake disc • ' + c, 'caliper_' + c): AXP[c].append(D.objects[n_])
    Grp('axle_' + c, AXP[c], (sx, 0, 0), (0, 0, 1), T_AX[c], (sx * 0.62, 0, 0), (sx * 1.9, fy * 1.3, 0.9), A=0.010, light=110 if sx > 0 else 60, pad=1.18)
FX = Grp('frontx', FRONTX, (0, -1, 0), (0, 0, 1), bt(3, 3), (0, 0, 0.30), (0, -2.4, 0.5), A=0.006, pad=1.15, wmin=1.2, t_dead=T_MARRY + 0.17)
BODY_OBJS = [o for o in body.children if o not in WING_OBJS and not o.name.startswith('G_')]
Grp('body', BODY_OBJS, (0, 0, -1), (0, -1, 0), T_MARRY, (0, 0, 2.1), (0, -15.0, 0.4), dg=1.30, hold=0.15, dd=0.50, dh=1.25, A=0.0, grey=1.0, pad=1.10, light=1100, peel=False, keep_card=True, soft=True, floorline=False, mirror=False)
for c in ('FL', 'FR', 'RL', 'RR'):
    sx = 1 if HUBP[c].x > 0 else -1; fy = -1 if c[0] == 'R' else 1
    Grp('wheel_' + c, [D.objects['Tyre • ' + c], D.objects['wheel_' + c]], (sx, 0, 0), (0, 0, 1), T_WH[c], (sx * 0.85, 0, 0), (sx * 0.8, fy * 2.6, 0.35), A=0.008, spin=fy * 2.2, light=90)
for g_ in (GR['body'],): g_.painted = [o for o, w_ in PAINTED if not w_]
WG = Grp('wing', WING_OBJS, (0, 1, 0), (0, 0, 1), T_WING, (0, 0.10, 0.55), (0, 2.8, 1.1), parent=HINGE, A=0.010, light=140, pad=1.12, dg=0.6)
NUT = {}
for c in corner:
    o = D.objects['centrelock_' + c]; lo, hi = bbox_of([o]); ctr = (lo + hi) / 2; piv = empty('nut_piv_' + c, root, Matrix.Translation(ctr)); C.view_layer.update(); reparent_keep(o, piv)
    pass
WG.painted = [o for o, w_ in PAINTED if w_]
for c in corner:
    o = D.objects['centrelock_' + c]; lo, hi = bbox_of([o]); ctr = (lo + hi) / 2; piv = D.objects['nut_piv_' + c]
    NUT[c] = dict(piv=piv, base=Matrix.Translation(ctr), sx=1 if ctr.x > 0 else -1, o=o, T=round((T_WH[c] + 0.3125) * 30) / 30.0)       # the nut seats an eighth after its wheel
GB_BOLT = []
for k in range(6):
    a = math.radians(30 + 60 * k); piv, parts = hexbolt('bellbolt%d' % k)
    Bm = Matrix.Translation((0.222 * math.cos(a), 1.40, CR.z + 0.222 * math.sin(a))) @ Matrix.Rotation(math.radians(90), 4, 'X')        # head toward the gearbox side (-y)
    piv.parent = root; piv.matrix_basis = Bm; GB_BOLT.append(dict(piv=piv, base=Bm, parts=parts, T=T_GBX + 0.15625 * (1 + [0, 3, 1, 4, 2, 5].index(k))))

# ------------------------------------------------------------------ the carrier, the lift posts, the floor
car_yel = mat('M_carrier', (0.58, 0.27, 0.004), 0.5); deck_m = mat('M_deck', (0.06, 0.06, 0.065), 0.55, 0.4); post_m = mat('M_post', (0.60, 0.61, 0.63), 0.3, 1.0)
CARR = empty('CARRIER'); CB = []
for sx in (-0.50, 0.50):
    b_ = box('carrier_skid', (0.09, 4.3, 0.09), (sx, 0.05, 0.06), car_yel, bevel=0.015); b_.parent = CARR; CB.append(b_)
for y_ in (-1.95, -0.60, 0.80, 2.05):
    b_ = box('carrier_tie', (1.0, 0.07, 0.07), (0, y_, 0.06), car_yel, bevel=0.012); b_.parent = CARR; CB.append(b_)
DECK = empty('carrier_deck', CARR); COLS = []
dk = box('deck_spine', (0.32, 3.95, 0.035), (0, 0.05, 0.0), deck_m, bevel=0.008); dk.parent = DECK; CB.append(dk)
for y_ in (HUBP['FL'].y, HUBP['RL'].y):
    dk = box('deck_outrigger', (0.90, 0.07, 0.035), (0, y_, 0.0), deck_m, bevel=0.008); dk.parent = DECK; CB.append(dk)
for y_ in (-0.60, 0.80, 2.05):
    c_ = cyl('carrier_ram', 0.045, 1.0, (0, y_, 0.5), post_m); c_.parent = CARR; COLS.append(c_); CB.append(c_)
DECK_Z = 0.045                                                    # deck top, in car space (it rides with the powertrain)
JIG = []
def jig(x, y, ztop):
    p = cyl('jig', 0.017, ztop - DECK_Z, (x, y, (ztop - DECK_Z) / 2 + 0.017), post_m, seg=12); p.parent = DECK; JIG.append(p); CB.append(p)
    s_ = cyl('jig_sleeve', 0.026, 0.07, (x, y, 0.06), car_yel, seg=12); s_.parent = DECK; CB.append(s_)
dg0 = C.evaluated_depsgraph_get()
def under(x, y, default):
    hit, loc, *_ = sc.ray_cast(dg0, Vector((x, y, 0.06)), Vector((0, 0, 1)), distance=0.8)
    return (loc.z if hit else default)
for x_, y_ in ((-0.10, 1.55), (0.10, 1.55), (-0.10, 1.92), (0.10, 1.92)): jig(x_, y_, 0.385)                      # under the dry sump
for x_, y_ in ((-0.12, 0.75), (0.12, 0.75), (0, 1.12)): jig(x_, y_, CR.z - 0.215)                                 # under the gearbox pan
for c in corner:
    h = HUBP[c]; sx = 1 if h.x > 0 else -1; jig(sx * 0.40, h.y, h.z - 0.135)                                      # under each axle's inner end
POSTS = []
for sx in (-0.80, 0.80):
    for sy in (-0.55, 0.62):
        zt = under(sx, sy, 0.16)
        p = cyl('liftpost', 0.045, 1.0, (sx, sy, 0.5), post_m); pad = cyl('liftpad', 0.075, 0.02, (sx, sy, 0.0), dark_m)
        POSTS.append(dict(p=p, pad=pad, z=zt, x=sx, y=sy))
POSTS.sort(key=lambda q: (q['y'], -q['x']))
print('lift posts under the sills at z', [round(q['z'], 3) for q in POSTS], flush=True)

def stage_mat():
    m = D.materials.new('M_stage'); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; b = N['Principled BSDF']; out = N['Material Output']
    b.inputs['Base Color'].default_value = (0.020, 0.020, 0.024, 1); b.inputs['Roughness'].default_value = 0.2
    try: b.inputs['Specular IOR Level'].default_value = 0.0
    except Exception as ex: print('spec', ex)
    geo = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); Lk.new(geo.outputs['Position'], sp.inputs[0]); g = N.new('ShaderNodeGroup'); g.node_tree = CTRL
    def seam(ax, pitch): return Mth(N, Lk, 'LESS_THAN', Mth(N, Lk, 'ABSOLUTE', Mth(N, Lk, 'SUBTRACT', Mth(N, Lk, 'MODULO', Mth(N, Lk, 'ADD', ax, 400.0 + pitch / 2), pitch), pitch / 2)), 0.014)
    sm = Mth(N, Lk, 'MAXIMUM', seam(sp.outputs['X'], 1.6), seam(sp.outputs['Y'], 2.0))
    dy = Mth(N, Lk, 'SUBTRACT', sp.outputs['Y'], 0.6)
    r = Mth(N, Lk, 'SQRT', Mth(N, Lk, 'ADD', Mth(N, Lk, 'MULTIPLY', sp.outputs['X'], sp.outputs['X']), Mth(N, Lk, 'MULTIPLY', dy, dy)))
    q = Mth(N, Lk, 'DIVIDE', Mth(N, Lk, 'SUBTRACT', r, g.outputs['wr']), 1.1)
    band = Mth(N, Lk, 'POWER', 2.718, Mth(N, Lk, 'MULTIPLY', Mth(N, Lk, 'MULTIPLY', q, q), -1.0))
    es = Mth(N, Lk, 'MULTIPLY', sm, Mth(N, Lk, 'ADD', 0.16, Mth(N, Lk, 'MULTIPLY', band, g.outputs['wa'])))
    b.inputs['Emission Color'].default_value = (*UVC, 1); Lk.new(es, b.inputs['Emission Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Lk.new(Mth(N, Lk, 'MAXIMUM', g.outputs['fo'], sm), mx.inputs[0]); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(b.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception as ex: print('blended fallback', ex); m.blend_method = 'BLEND'
    try: m.use_transparent_shadow = False
    except Exception: pass
    return m
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=40); me = D.meshes.new('stage'); bm.to_mesh(me); bm.free()
stage = link(D.objects.new('stage', me)); me.materials.append(stage_mat()); stage.location = (0, 0, 0.005)
WAVES = [(T_REV1 + 0.03, 7.0, 5.0), (T_ENG, 7.0, 3.0), (T_MARRY, 7.5, 8.0), (T_LID, 8.0, 3.0), (T_DOWN, 10.0, 6.0)]            # (t0, m/s, strength): the floor's seams carry each big landing
def wave(t):
    out = (-50.0, 0.0)
    for t0, c_, a_ in WAVES:
        if t0 <= t < t0 + 2.2: out = ((t - t0) * c_, a_ * (1 - (t - t0) / 2.2))
    return out

# ------------------------------------------------------------------ light
w = D.worlds.new('M_world'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; Lk = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); mpn = N.new('ShaderNodeMapping'); mpn.inputs['Rotation'].default_value = (0, 0, math.radians(200)); Lk.new(tc.outputs['Generated'], mpn.inputs['Vector'])
e1 = N.new('ShaderNodeTexEnvironment'); e1.image = D.images.load(os.path.join(L_.PH, 'hdris', 'kloppenheim_07_4k.hdr')); Lk.new(mpn.outputs['Vector'], e1.inputs['Vector'])
Lk.new(e1.outputs['Color'], bg.inputs['Color']); SKY_S = bg.inputs['Strength']
def area(name, size, energy, loc, tgt=None, color=(1, 1, 1), sy=None):
    l = D.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size; l.energy = energy; l.color = color
    o = link(D.objects.new(name, l)); o.location = loc
    if tgt is not None: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return l
LIGHTS = [(area('top', 7, 620, (0, 0.2, 7.5), None, (0.95, 0.97, 1.0), 4.6), 620),
          (area('rimL', 3, 340, (4.8, 4.2, 2.6), (0, 1.0, 0.8), (0.85, 0.9, 1.0)), 340), (area('rimR', 3, 340, (-4.8, 4.2, 2.6), (0, 1.0, 0.8), (1.0, 0.92, 0.85)), 340),
          (area('frontL', 3.5, 340, (4.6, -4.6, 2.2), (0, -0.8, 0.8), (0.9, 0.92, 1.0)), 340), (area('sideL', 2.0, 210, (5.2, 0.4, 1.6), (0, 0.4, 0.8), (0.9, 0.9, 1.0), 3.0), 210),
          (area('frontR', 3.5, 200, (-4.6, -4.6, 2.2), (0, -0.8, 0.8), (0.86, 0.84, 1.0)), 200), (area('sideR', 2.0, 150, (-5.2, 0.4, 1.6), (0, 0.4, 0.8), (0.86, 0.84, 1.0), 3.0), 150)]
MLIGHTS = [(area('m_top', 7, 1100, (0, 0.4, -7.5), (0, 0.4, 0), sy=4), 1100), (area('m_rimL', 3, 520, (4.5, 4.0, -2.5), (0, 1.0, -0.8)), 520), (area('m_rimR', 3, 520, (-4.5, 4.0, -2.5), (0, 1.0, -0.8)), 520),
           (area('m_rear', 4, 650, (0, 6.5, -1.7), (0, 1.0, -0.8), sy=2.5), 650), (area('m_front', 4, 480, (0, -5.5, -1.7), (0, -1.0, -0.8), sy=2.5), 480), (area('m_sideL', 4, 420, (5.5, 0, -1.6), (0, 0, -0.7), sy=2.5), 420)]
for l_, _e in LIGHTS:
    never_mirror(D.objects[l_.name])
    l_.specular_factor = 0.45 if l_.name in ('frontL', 'sideL', 'frontR', 'sideR') else 0.6               # big soft boxes: keep their mirror image in the solid paint from washing the colour out
for l_, _e in MLIGHTS:
    only_mirror(D.objects[l_.name]); l_.use_shadow = l_.name == 'm_top'
    if l_.name != 'm_top': l_.specular_factor = 0.45

# WHEEL FIX (Dec 6 pm): the studio lights were tuned for the dark solid paint (albedo ~0.09); the same lights put ~5x that on the
# satin-platinum wheels (0.46) and the yellow calipers, which blew out to near white / pale yellow (measured: spokes ~185 sRGB, caliper
# saturation 0.53). Materials are car_v3's own and untouched. The fix is light linking: the lights in WHEEL_SKIP do not light the real
# wheels, tyres and calipers (they still light everything else exactly as before). (A dimmed twin-light version rendered wrong in Eevee.)
WHEEL_PARTS_M = []
for c_ in ('FL', 'FR', 'RL', 'RR'):
    for nm_ in ('wheel_' + c_, 'Tyre • ' + c_, 'caliper_' + c_):
        WHEEL_PARTS_M += meshes_under(D.objects[nm_])
EXC_W = D.collections.new('excl_mirror_wheels')
for o in MIRS + WHEEL_PARTS_M: EXC_W.objects.link(o)
for co in EXC_W.collection_objects: co.light_linking.link_state = 'EXCLUDE'
WHEEL_SKIP = [x for x in L_.arg('--wskip', 'top,rimL,rimR,frontL,frontR,sideL,sideR').split(',') if x]
for l_, e0 in LIGHTS:
    if l_.name in WHEEL_SKIP or (l_.name == 'tile_light_body' and 'body' in WHEEL_SKIP): D.objects[l_.name].light_linking.receiver_collection = EXC_W
if 'body' in WHEEL_SKIP: GR['body'].lamp.light_linking.receiver_collection = EXC_W
print('wheel fix: lights that skip the wheels and calipers', WHEEL_SKIP, len(WHEEL_PARTS_M), 'parts', flush=True)

# ------------------------------------------------------------------ the first frame: section D ends on the tach's hub; it is this engine's crank pulley
eng = GR['engine']; PULF = Vector((PUL[0].x, eng.B.translation.y + (PUL[0].y - eng.B.translation.y) * eng.k0, PUL[0].z))       # the pulley face while the engine is still a picture
D_MAC = 0.12 * 1920 / 720 / (36 / 50)                         # V2's macro distance: 6000 px per metre at 50 mm
CAP_R = 360.0 / 6000.0                                        # the display's hub is 360 px in radius on D's last frame
def flat_emit(name, col, es=1.0):
    m = D.materials.new(name); m.use_nodes = True; N_ = m.node_tree.nodes; out = N_['Material Output']
    for n in list(N_):
        if n != out: N_.remove(n)
    em = N_.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = es; m.node_tree.links.new(em.outputs[0], out.inputs['Surface']); return m
def srgb(v): v /= 255.0; return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
PULS = PULF + eng.stage                                       # ... and while it hovers over its jigs (car space; the world adds the lift)

# ------------------------------------------------------------------ camera (world coordinates; the car never moves in x or y)
zP = PULS.z + L0
CK = [  # t, position, look-at, lens
    (T_REV1, PULS + Vector((0, D_MAC, L0)), PULS + Vector((0, 0, L0)), 50.0),
    (T_REV1 + 0.27, Vector((0.03, PULS.y + 1.7, zP + 0.05)), Vector((0, 1.6, zP + 0.10)), 44.0),
    (bt(1, 2), Vector((0.45, 4.9, 1.62)), Vector((0, 1.6, 1.72)), 36.0),                # the whole tile: the engine post
    (bt(1, 3), Vector((2.6, 5.0, 0.80)), Vector((0, 1.5, 1.22)), 30.0),                 # round to the side and down: it is flat, and the car is already in the floor
    (bt(1, 4), Vector((3.5, 4.2, 0.60)), Vector((0, 1.3, 0.95)), 28.0),                 # it gains depth
    (T_ENG, Vector((3.7, 3.5, 0.56)), Vector((0, 1.1, 0.72)), 28.0),                    # the flat-six seats
    (bt(2, 2), Vector((3.6, 2.6, 0.58)), Vector((0, 1.0, 0.74)), 30.0),
    (T_GBX, Vector((3.4, 1.7, 0.62)), Vector((0, 1.1, 0.78)), 32.0),                    # the gearbox mates
    (bt(2, 4), Vector((3.3, 1.2, 0.66)), Vector((0.2, 1.2, 0.76)), 33.0),
    (T_AX['RL'], Vector((3.3, 0.8, 0.66)), Vector((0.3, 1.22, 0.74)), 34.0),            # rear axle: left (call) ...
    (T_AX['RR'], Vector((3.3, 0.2, 0.98)), Vector((0.0, 1.15, 0.78)), 33.0),            # ... right (response), seen over the gearbox
    (bt(3, 3), Vector((3.4, -0.7, 0.80)), Vector((0.1, 0.1, 0.72)), 30.0),              # forward along the carrier
    (bt(3, 4), Vector((3.3, -1.5, 0.64)), Vector((0.3, -0.9, 0.70)), 31.0),
    (T_AX['FL'], Vector((3.2, -1.9, 0.60)), Vector((0.4, -1.23, 0.72)), 32.0),          # front axle: left ...
    (T_AX['FR'], Vector((3.3, -2.7, 0.62)), Vector((0.0, -1.0, 0.86)), 30.0),           # ... right
    (bt(4, 3), Vector((3.3, -3.5, 0.50)), Vector((0, -0.4, 1.35)), 26.0),               # back and low: the body is coming down out of its tile
    (bt(4, 4), Vector((3.2, -3.9, 0.42)), Vector((0, -0.1, 1.22)), 25.0),
    (T_MARRY, Vector((3.0, -3.8, 0.40)), Vector((0, 0.0, 0.98)), 26.0),                 # rev 2: body and powertrain meet
    (bt(5, 2), Vector((3.6, -2.6, 0.62)), Vector((0.5, -1.0, 0.95)), 30.0),             # the posts take the sills; round to the left side
    (T_WH['FL'], Vector((4.2, -1.3, 0.85)), Vector((0.85, -1.23, 0.97)), 38.0),         # front-left wheel onto its hub, side on and large
    (T_WH['RL'], Vector((4.2, 1.0, 0.88)), Vector((0.85, 1.22, 0.99)), 38.0),           # along the flank: rear-left wheel (front, then rear)
    (T_WING, Vector((2.7, 3.7, 2.15)), Vector((0, 1.9, 1.74)), 34.0),                   # up over the haunch: the wing lands on the lid
    (T_WH['RR'], Vector((-1.3, 5.3, 1.05)), Vector((-0.8, 1.22, 0.98)), 34.0),          # round the tail: rear-right wheel comes in from the right
    (T_WH['FR'], Vector((-3.1, 3.3, 1.05)), Vector((-0.8, -0.9, 0.98)), 34.0),          # up the right flank: front-right wheel lands ahead
    (bt(6, 4), Vector((-2.1, 4.6, 1.90)), Vector((0, 1.6, 1.45)), 34.0),                # a rest: the colour finishes its climb
    (T_LID, Vector((-0.9, 4.9, 1.75)), Vector((0, 1.5, 1.36)), 34.0),                   # the lid shuts
    (T_LOWER, Vector((0.9, 5.8, 1.20)), Vector((0, 1.0, 1.00)), 32.0),
    (T_DOWN, Vector((0.8, 6.1, 0.72)), Vector((0, 0.0, 0.60)), 30.0),                   # onto its tyres
    (F1 / 30.0, Vector((0.7, 6.2, 0.68)), Vector((0, -1.0, 0.55)), 30.0),               # handover to F: low behind the still car
    (F1 / 30.0 + 0.6, Vector((0.68, 6.24, 0.68)), Vector((0, -1.0, 0.55)), 30.0)]
def ck(t, i):
    ks = [(k[0], tuple(k[i]) if i < 3 else k[i]) for k in CK]; return spline(ks, t)
cam, cd = L_.camera(50); cd.clip_start = 0.02

# ------------------------------------------------------------------ the per-frame state
def setz(o, z):
    if abs(o.location.z - z) > 1e-7: o.location.z = z
def hid(o, v):
    if o.hide_render != v: o.hide_render = v
T_ENG_HIDE = T_MARRY + 0.12; T_PT_HIDE = T_MARRY + 0.17
def apply(t):
    Lc = lift(t); setz(root, Lc)
    bb_ = body_bounce(t)
    for s in ORDER: s.update(t)
    # the body: it hangs under its tile, lowers slowly, and its lid is still open; after touch-down the springs take it
    gb_ = GR['body']
    if t >= gb_.t_in:
        off, k, coff, up_, glow, home = gb_.state(t)
        zb = (L0 + (LM - L0) * home + gb_.stage.z * (1 - home) + off.z - gb_.stage.z * (1 - home)) - Lc if t < T_MARRY else 0.0       # lowered slowly from its tile while the carrier rises: they meet at LM
        gb_.G.matrix_basis = Matrix.Translation((off.x, off.y, zb + bb_)) @ gb_.B @ Matrix.Diagonal((1, 1, k, 1))
        # its tile stays overhead as the studio's soft light until the lift lets go, then lifts away
        up2 = smooth(T_LOWER - 0.1, T_DOWN + 0.2, t); cz = gb_.stage.z - (Lc - L0) + 9.0 * up2 ** 2
        Mc = Matrix.Translation((coff.x, coff.y, cz)) @ gb_.B @ Matrix.Translation((0, 0, -0.004))
        gb_.card.matrix_basis = Mc; gl = clamp01((t - gb_.t_in) / 0.3) * (1 - up2); gb_.card.color = (gl * 0.55, 1.0, 0, 1)
        gb_.mcard.matrix_basis = Matrix.Diagonal((1, 1, -1, 1)) @ Matrix.Translation((0, 0, Lc)) @ Mc; gb_.mcard.color = gb_.card.color
        gb_.card.hide_render = gl <= 0.002; gb_.mcard.hide_render = True
        if gb_.lamp: gb_.lamp.data.energy = gb_.lE * gl
    # the lid: open while the body comes in, shut last (with the wing on it): a short fall, a small overshoot
    u = (t - (T_LID - 0.20)) / 0.20
    ang = LID_OPEN if u <= 0 else LID_OPEN * (1 - u * u) if u < 1 else -ring(t - T_LID, math.radians(0.5), 0.06, 0.16) * 0.0
    HINGE.rotation_euler = (HINGE_CLOSED[0] + ang, HINGE_CLOSED[1], HINGE_CLOSED[2])
    # the wing rides the hinge; its six fasteners turn home on the 16ths after it lands (left, right, left, right ...)
    for i, b in enumerate(LIDBOLT):
        Tb = T_WING + 0.15625 * (i + 1); u = clamp01((t - (Tb - 0.22)) / 0.22); showt = GR['body'].t_d0
        b['piv'].matrix_basis = b['base'] @ Matrix.Translation((0, 0, 0.07 * (1 - u) ** 2)) @ Matrix.Rotation(-9.0 * (1 - u) ** 2, 4, 'Z')
        for o in b['objs']: hid(o, t < Tb - 0.22)
    # centre-lock nuts: ONE per wheel, spun home an eighth after the wheel
    for c, n_ in NUT.items():
        u = clamp01((t - (n_['T'] - 0.26)) / 0.26); e = (1 - u) ** 2
        n_['piv'].matrix_basis = Matrix.Translation((n_['sx'] * 0.34 * e, 0, 0)) @ n_['base'] @ Matrix.Rotation(n_['sx'] * 14.0 * e, 4, 'X'); hid(n_['o'], t < n_['T'] - 0.26)
    for b in GB_BOLT:
        u = clamp01((t - (b['T'] - 0.2)) / 0.2); e = (1 - u) ** 2
        b['piv'].matrix_basis = Matrix.Translation((0, -0.09 * e, 0)) @ b['base'] @ Matrix.Rotation(10.0 * e, 4, 'Z')
        for o in b['parts']: hid(o, t < b['T'] - 0.2 or t > T_PT_HIDE)
    # the carrier: rides under the powertrain, rises for the marriage, then lowers and leaves to the front
    out_ = smooth(T_MARRY + 0.45, T_MARRY + 2.3, t); drop = smooth(T_MARRY + 0.2, T_MARRY + 0.75, t)
    CARR.location = (0, -11.0 * out_ ** 1.6, 0); dz = Lc + DECK_Z - (Lc + DECK_Z - 0.20) * drop; DECK.location = (0, 0, dz)
    for c_ in COLS: c_.scale = (1, 1, max(dz - 0.03, 0.01)); c_.location.z = max(dz - 0.03, 0.01) / 2
    for o in CB: hid(o, out_ >= 1.0)
    # the four lift posts: up to the sills on the 16ths after the marriage; they lower the car and end flush with the floor
    for i, q in enumerate(POSTS):
        u = back_out((t - (T_POST[i] - 0.13)) / 0.13, 1.2) if t < T_LOWER else 1.0
        hgt = max((q['z'] + Lc) * u, 0.0) * (1 - smooth(T_DOWN + 0.02, T_DOWN + 0.28, t)) if t > T_POST[i] - 0.13 else 0.0
        q['p'].scale = (1, 1, max(hgt - 0.02, 0.001)); q['p'].location.z = max(hgt - 0.02, 0.001) / 2; q['pad'].location.z = max(hgt - 0.01, 0.0)
        gone = hgt < 0.012; hid(q['p'], gone); hid(q['pad'], gone)
    # what the body or a wheel has covered is taken out of the render (it would cut through the lid and the arches); discs and yellow calipers stay
    for c in corner:
        if GR['axle_' + c].hidden: continue
        cov = t > (T_MARRY + 0.30 if c[0] == 'R' else T_WH[c] + 0.30)
        for o in GR['axle_' + c].meshes:
            if not o.get('m_off') and not o.name.startswith(('Brake disc', 'caliper_')): hid(o, cov)
def handler(scene, *a):
    apply((scene.frame_current + scene.frame_subframe) / 30.0)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler)

# ------------------------------------------------------------------ keys: camera, lights, shader values
fa = L_.arg('--fr'); a, b = (F0, F1) if not fa else map(int, fa.split('-'))
stills = [int(x) for x in L_.arg('--stills', '').split(',') if x]
if stills: a, b = min(stills), max(stills)
T_PAINT0, T_PAINT1 = bt(5, 2), bt(6, 3)
def front_z(t):
    """world height of the loading line: from under the sills to over the wing, as the build completes"""
    return lift(t) + 0.10 + 1.30 * smooth(T_PAINT0, T_PAINT1, t) + (5.0 if t > T_PAINT1 + 0.03 else 0.0)
def front2_z(t):
    """the wing takes its colour after it lands, from the lid upward, and is done as the lid shuts"""
    return lift(t) + 0.95 + 0.55 * smooth(T_WING + 0.10, T_LID - 0.08, t) + (5.0 if t > T_LID - 0.06 else 0.0)
state = {}
for fr in range(max(F0, a - 2), min(F1 + 2, b + 2) + 1):
    t = fr / 30.0
    L_.key_cam(cam, cd, fr, Vector(ck(t, 1)), Vector(ck(t, 2)), ck(t, 3))
    wr_, wa_ = wave(t); up = smooth(T_REV1, T_REV1 + 0.36, t)                           # the screen lights the room on the rev
    for k_, v_ in (('front', front_z(t)), ('front2', front2_z(t)), ('wr', wr_), ('wa', wa_), ('fo', 0.30), ('shim', ((t * 0.9) % 1.0) * 2.4 - 0.7)):
        VAL[k_].outputs[0].default_value = v_; VAL[k_].outputs[0].keyframe_insert('default_value', frame=fr)
    OIL_ES.default_value = up * (0.6 + 9.0 * math.exp(-((t - T_REV1 - 0.08) / 0.35) ** 2) + 6.0 * math.exp(-((t - T_ENG) / 0.3) ** 2) + 2.0 * (0.5 + 0.5 * math.cos(2 * math.pi * tl.beat_phase(t))))
    OIL_ES.keyframe_insert('default_value', frame=fr)
    SKY_S.default_value = 0.012 * up; SKY_S.keyframe_insert('default_value', frame=fr)
    for l_, e0 in LIGHTS + MLIGHTS:
        l_.energy = e0 * up; l_.keyframe_insert('energy', frame=fr)
    state[fr] = dict(lift=round(lift(t), 4), front=round(front_z(t), 3), puls=[round(x, 4) for x in (PULS + Vector((0, 0, lift(t))))], cam=[round(x, 3) for x in ck(t, 1)], look=[round(x, 3) for x in ck(t, 2)], lens=round(ck(t, 3), 2))
L_.linear_all([cam, cd, CTRL, w.node_tree, oil_m.node_tree] + [l for l, _ in LIGHTS + MLIGHTS])
os.makedirs(os.path.join(HERE, 'data'), exist_ok=True); _sp = os.path.join(HERE, 'data', 'm_state.json')
_old = json.load(open(_sp)) if os.path.exists(_sp) else {}; _old.update({str(k): v for k, v in state.items()}); json.dump(_old, open(_sp, 'w'))      # merged, so a chunk never drops another chunk's frames
res = L_.arg('--res', '1280x720').split('x')
L_.eevee(sc, samples=int(L_.arg('--samples', '8')), w=int(res[0]), h=int(res[1]), blur=True, exposure=0.55)
sc.render.motion_blur_shutter = 0.22
try: sc.eevee.shadow_pool_size = '1024'
except Exception as ex: print('shadow pool', ex)
if '--p3' in L_.argv(): exec(open(os.path.join(HERE, 'hook_f4.py')).read())   # PHASE 3: the look layer (materials, light, world, set, Cycles)
sc.frame_start, sc.frame_end = a, b; sc.frame_step = int(L_.arg('--step', '1'))
out = os.path.join(HERE, 'frames', 'm' + L_.arg('--tag', '')); os.makedirs(out, exist_ok=True); sc.render.filepath = os.path.join(out, '#####')
if '--resume' in L_.argv(): sc.render.use_overwrite = False
if '--cut1' in L_.argv(): exec(open(os.path.join(HERE, 'hook_cut1.py')).read())   # cut1 (Dec 10): draft output + focus over the whole range
if '--cut2' in L_.argv(): exec(open(os.path.join(HERE, 'hook_cut2.py')).read())   # CUT 2 (Dec 11, refine_DM): post tiles, final output
if '--epic' in L_.argv(): exec(open(os.path.join(HERE, 'hook_epic.py')).read())   # EPIC PASS (Dec 13, epic_reflect): f4760-4830 camera + floor polish for Astra's upgrade 7
cues = dict(rev1=T_REV1, engine=T_ENG, gearbox=T_GBX, axle=T_AX, marry=T_MARRY, posts=T_POST, wheel=T_WH, nut={c: NUT[c]['T'] for c in NUT}, wing=T_WING, lid=T_LID, lower=T_LOWER, down=T_DOWN)
json.dump(dict(cues=cues, frames={k: (fr_of(v) if not isinstance(v, (dict, list)) else ({c: fr_of(x) for c, x in v.items()} if isinstance(v, dict) else [fr_of(x) for x in v])) for k, v in cues.items()}),
          open(os.path.join(HERE, 'data', 'm_cues.json'), 'w'), indent=1)
print('M READY', a, b, 'errs', car_v3.assert_car(strict=False), flush=True)

def sync_table():
    """measured on the scene, frame by frame: the first frame on which each part is home (within 1 mm / 0.1 degree)"""
    rows = []
    def first(fn):
        for fr in range(F0, F1 + 1):
            if fn(fr / 30.0): return fr
        return None
    for g in ORDER:
        rows.append((g.name, fr_of(g.T), first(lambda t, g=g: t >= g.t_in and (g.stage * (1 - g.state(t)[5])).length < 0.001 and g.state(t)[1] > 0.999)))
    for c in ('FL', 'FR', 'RL', 'RR'): rows.append(('nut_' + c, fr_of(NUT[c]['T']), first(lambda t, c=c: t >= NUT[c]['T'] - 0.26 and (1 - clamp01((t - (NUT[c]['T'] - 0.26)) / 0.26)) ** 2 * 0.34 < 0.001)))
    rows.append(('lid shut', fr_of(T_LID), first(lambda t: (LID_OPEN * (1 - clamp01((t - (T_LID - 0.20)) / 0.20) ** 2)) < math.radians(0.1))))
    rows.append(('lift lets go', fr_of(T_LOWER), first(lambda t: t > T_MARRY + 1 and lift(t) < LM - 0.001)))
    rows.append(('tyres on the floor', fr_of(T_DOWN), first(lambda t: t > T_MARRY + 1 and lift(t) < 0.001)))
    rows.append(('body still', None, first(lambda t: t > T_DOWN and all(abs(body_bounce(t + k / 30.0)) < 1e-6 for k in range(0, 40)))))
    rows.append(('colour starts loading', fr_of(T_PAINT0), first(lambda t: front_z(t) - lift(t) > 0.105)))
    rows.append(('body fully Ultraviolet', fr_of(T_PAINT1), first(lambda t: front_z(t) - lift(t) > 1.39)))
    rows.append(('wing fully Ultraviolet', fr_of(T_LID), first(lambda t: front2_z(t) - lift(t) > 1.49)))
    json.dump(rows, open(os.path.join(HERE, 'data', 'm_sync.json'), 'w'), indent=0)
    for r in rows: print('SYNC %-24s cue %s  lands %s' % r, flush=True)
def handover_numbers():
    """where the car sits in the last frame (px, 1920x1080), projected from the scene at F1"""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc.frame_set(F1); C.view_layer.update(); out = {}
    for nm, objs in (('car', [o for o in CARMESH if o.visible_camera and not o.hide_render]), ('rear plate', [D.objects['plate_rear']]), ('wing', [o for o in WING_OBJS if not o.name.startswith('cover_')])):
        xs, ys = [], []
        for o in objs:
            for c in o.bound_box:
                v = w2c(sc, cam, o.matrix_world @ Vector(c)); xs.append(v.x * 1920); ys.append((1 - v.y) * 1080)
        out[nm] = [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))]
    out['camera'] = dict(pos=[round(x, 3) for x in cam.matrix_world.translation], lens=round(cd.lens, 2), look=[round(x, 3) for x in ck(F1 / 30.0, 2)])
    out['camera_velocity_mps'] = [round((ck(F1 / 30.0, 1)[i] - ck((F1 - 1) / 30.0, 1)[i]) * 30, 3) for i in range(3)]
    json.dump(out, open(os.path.join(HERE, 'data', 'm_handover.json'), 'w'), indent=1); print('HANDOVER', out, flush=True)
dg = L_.arg('--diag', '')
if dg:                                                                             # headless: what is in a part of the frame (x, y from the top left, 0-1), and the wing's materials
    from bpy_extras.object_utils import world_to_camera_view as w2c
    p_ = dg.split(','); fr = int(p_[0]); x0, y0, x1, y1 = map(float, p_[1:5])
    sc.frame_set(fr); C.view_layer.update(); ne = 0; ES = set(E_OBJS)
    for o in sc.objects:
        if o.type != 'MESH' or o.hide_render or not o.visible_camera: continue
        vs = [w2c(sc, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
        if all(v.z <= 0 for v in vs): continue
        xs = [v.x for v in vs]; ys = [1 - v.y for v in vs]
        if max(xs) < x0 or min(xs) > x1 or max(ys) < y0 or min(ys) > y1: continue
        em = [s_.material.name for s_ in o.material_slots if s_.material and s_.material.use_nodes and any(n.type == 'EMISSION' or (n.type == 'BSDF_PRINCIPLED' and (n.inputs['Emission Strength'].is_linked or n.inputs['Emission Strength'].default_value > 0)) for n in s_.material.node_tree.nodes)]
        if o in ES and not em: ne += 1; continue
        print('DIAG', fr, o.name, [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)], 'emissive', em, flush=True)
    print('DIAG engine meshes without emission in the region:', ne, flush=True)
    for o in WING_OBJS:
        for s_ in o.material_slots:
            m_ = s_.material; b_ = m_.node_tree.nodes.get('Principled BSDF') if m_ and m_.use_nodes else None
            print('WING', o.name, 'hide', o.hide_render, m_.name if m_ else None, [round(x, 3) for x in b_.inputs['Base Color'].default_value[:3]] if b_ else '', 'metal', round(b_.inputs['Metallic'].default_value, 2) if b_ else '', 'rough', round(b_.inputs['Roughness'].default_value, 2) if b_ else '', flush=True)
    print('front2', VAL['front2'].outputs[0].default_value, 'front', VAL['front'].outputs[0].default_value, 'lift', root.location.z, flush=True)
if '--dry' in L_.argv() or '--sync' in L_.argv(): sync_table()
if '--dry' in L_.argv():
    handover_numbers()
    for fr in (4731, 4760, 4806, 4843, 4881, 4956, 5000, 5031, 5068, 5143, 5181, 5218, 5236):
        sc.frame_set(fr); C.view_layer.update()
        print('dry', fr, 'lift', round(root.location.z, 3), 'body z', round(GR['body'].G.matrix_world.translation.z, 3), 'hidden', [g.name for g in ORDER if g.hidden], 'lid', round(math.degrees(HINGE.rotation_euler.x - HINGE_CLOSED[0]), 1), flush=True)
elif stills and L_.arg('--variants', ''):                                          # look-dev only: the same stills with one thing switched at a time
    ex0 = sc.view_settings.exposure
    for fr in stills:
        for v_ in L_.arg('--variants', '').split(','):
            for c_ in COVERS: c_.visible_camera = v_ != 'b'                             # b: no placeholder shells
            for g in ORDER:
                if g.lamp: g.lamp.hide_render = v_ == 'c'                               # c: no tile lamps
            GR['body'].card.visible_camera = v_ != 'd'                                  # d: the body's overhead tile not seen (it still shows in reflections)
            sc.view_settings.exposure = ex0 - (0.9 if v_ == 'e' else 0.5 if v_ == 'f' else 0.0)    # e, f: darker grade
            sc.frame_set(fr); sc.render.filepath = os.path.join(out, '%05d_%s' % (fr, v_)); bpy.ops.render.render(write_still=True)
elif stills:
    for fr in stills:
        sc.frame_set(fr); sc.render.filepath = os.path.join(out, '%05d' % fr); bpy.ops.render.render(write_still=True)
elif '--land' in L_.argv():
    sc.frame_set(F1)
elif '--norender' not in L_.argv():
    bpy.ops.render.render(animation=True)
