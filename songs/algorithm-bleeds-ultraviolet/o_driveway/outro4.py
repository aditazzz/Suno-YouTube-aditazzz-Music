"""CUT 2 refine_O (Dec 11 2026): the outro set f5931-6714 rebuilt as an ordinary late-afternoon driveway that looks real.
ChatGPT #4 / viewer #1: the brick wall, jack, tool chest and phone block read as arch-viz placeholders. Now: a contemporary
Austin-style house front (limestone, warm stucco, cedar-slat garage door, charcoal-clad upper volume, black-framed glass with warm
rooms behind it), a broom-finished concrete driveway with saw-cut joints, a limestone planter wall with ornamental grasses, a
specimen tree throwing dappled shade on the foreground, low golden sun (16 deg) + a clear late-afternoon sky. Her WHITE car
(her_car.py, not in this repo) is parked where the placeholder hatchback was; her phone lies on the wall cap; the laptop sits on her car's
glass roof. She (her_v4) is rendered IN this Cycles scene (no separate layer): real light, a real long shadow.
Cameras: V3/Cut 1 keys, adjusted only where the set moved (the phone insert is now above the phone; the laptop push lands with the
screen filling ~88 % of the frame so the session's type is >= 44 px, no 2D zoom). Physical depth of field, focus on the subject.
    Blender -b -P outro4.py -- [--fr a-b | --stills f,f] [--res 1920] [--spp 96] [--noise 0.03] [--tag x] [--cpu] [--projonly] [--nohair]
(never a literal --frames: the collision gate reads it as its own; never --out: the gate writes there)"""
import bpy, bmesh, os, sys, math, json, time, random
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FILM = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet'
PH = '~/Projects/deadletter-studio/assets/polyhaven'
sys.path.insert(0, FILM + '/build/phase3/car'); sys.path.insert(0, FILM + '/build/phase3/look'); sys.path.insert(0, FILM + '/build/animatic2/her')
import look_p3 as P3
import dlib as L_
from dlib import D, C, mat, pbr, box, plane, cyl, gltf, ease, spline
F0, F1, FA = 5931, 6714, 6452
HER_CAR_X = -1.45; GT_X = 1.45
HER = Vector((-0.22, 1.30, 0.0)); K = 1.39 / 1.68
ARGS = L_.argv()
fa = L_.arg('--fr'); st = L_.arg('--stills')
FRAMES = [int(x) for x in st.split(',')] if st else (list(range(int(fa.split('-')[0]), int(fa.split('-')[1]) + 1)) if fa else [])
NEED_CAR = any(f > FA for f in FRAMES) or ('--car' in ARGS)
T0 = time.time()
def log(*a): print('[O4 %4.0fs]' % (time.time() - T0), *a, flush=True)

# ================================================================== 1. her first (her_v4 builds into an empty scene)
import her_v4 as HV
HV.clear_scene()
HERON = '--nother' not in ARGS
her = None; her_objs = []
if HERON:
    her = HV.build(at=(0, 0, 0), yaw=0.0, pose='stand', hairK=(8 if '--nohair' in ARGS else 24))
    her_objs = list(D.objects)
sc = C.scene; sc.render.fps = 30
for o in list(D.objects):
    if o.type in ('LIGHT', 'CAMERA'): D.objects.remove(o, do_unlink=True)

# ================================================================== 2. materials
def m_principled(name, color, rough=0.5, metal=0.0, coat=0.0, coat_r=0.05, spec=0.5):
    m = mat(name, color, rough, metal, coat=coat)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    try: b.inputs['Coat Roughness'].default_value = coat_r
    except Exception: pass
    return m
def m_tex(name, tex, scale, tint=None, rough_mul=1.0):
    try: return pbr(name, tex, scale, tint=tint, rough_mul=rough_mul)
    except Exception as ex: log('tex', tex, ex); return mat(name, tint or (0.5, 0.5, 0.5), 0.6)
def m_glass_window(name):                     # architectural glass: thin, reflective, sees the warm room behind it
    m = D.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (0.75, 0.80, 0.80, 1); b.inputs['Roughness'].default_value = 0.0
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.52
    try: m.use_thickness_from_shadow = False
    except Exception: pass
    return m
def m_grass(name, base, tip):
    m = D.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); mix = N.new('ShaderNodeMixShader'); mix.inputs['Fac'].default_value = 0.35
    dif = N.new('ShaderNodeBsdfDiffuse'); tr = N.new('ShaderNodeBsdfTranslucent'); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.45
    mx2 = N.new('ShaderNodeMixShader'); mx2.inputs['Fac'].default_value = 0.12
    ramp = N.new('ShaderNodeValToRGB'); attr = N.new('ShaderNodeAttribute'); attr.attribute_name = 'tipk'
    ramp.color_ramp.elements[0].color = (*base, 1); ramp.color_ramp.elements[1].color = (*tip, 1)
    Lk.new(attr.outputs['Fac'], ramp.inputs['Fac']); Lk.new(ramp.outputs['Color'], dif.inputs['Color']); Lk.new(ramp.outputs['Color'], tr.inputs['Color'])
    Lk.new(dif.outputs[0], mix.inputs[1]); Lk.new(tr.outputs[0], mix.inputs[2]); Lk.new(mix.outputs[0], mx2.inputs[1]); Lk.new(gl.outputs[0], mx2.inputs[2])
    Lk.new(mx2.outputs[0], out.inputs['Surface'])
    return m

M = dict(
    drive=m_tex('O4_drive', 'brushed_concrete_03', 0.45, tint=(2.3, 2.9, 3.8)),
    joint=m_principled('O4_joint', (0.10, 0.095, 0.09), 0.9),
    slab_edge=m_tex('O4_slab_edge', 'concrete_wall_008', 0.6, tint=(0.85, 0.83, 0.80)),
    gravel=m_tex('O4_gravel', 'gravel_floor_02', 0.55, tint=(0.95, 0.90, 0.82)),
    mulch=m_tex('O4_mulch', 'brown_mud_dry', 0.6, tint=(0.55, 0.45, 0.36)),
    lime=m_tex('O4_lime', 'white_sandstone_blocks_02', 0.42, tint=(1.0, 0.95, 0.86)),
    cap=None,
    stucco=m_tex('O4_stucco', 'painted_plaster_wall', 0.5, tint=(0.97, 0.94, 0.88)),
    cedar=m_tex('O4_cedar', 'laminate_floor_02', 0.9, tint=(1.08, 0.56, 0.31)),
    clad=m_tex('O4_clad', 'wooden_panels', 0.7, tint=(0.16, 0.16, 0.17)),
    metal=m_principled('O4_bronze', (0.035, 0.032, 0.03), 0.38, 1.0),
    frame=m_principled('O4_frame', (0.018, 0.018, 0.02), 0.45, 0.6),
    glass=m_glass_window('O4_glass'),
    pavers=m_tex('O4_pavers', 'square_concrete_pavers', 0.5, tint=(0.93, 0.91, 0.87)),
    doorwood=m_tex('O4_doorwood', 'dark_paneled_wood', 0.8, tint=(0.75, 0.55, 0.40)),
    grass=m_grass('O4_grass', (0.20, 0.20, 0.09), (0.78, 0.64, 0.38)),
    grass2=m_grass('O4_grass2', (0.10, 0.16, 0.06), (0.36, 0.42, 0.16)),
    soil=m_principled('O4_soil', (0.06, 0.045, 0.035), 0.95),
    interior=m_principled('O4_interior', (0.55, 0.48, 0.40), 0.8),
    plate_d=m_principled('O4_dark', (0.03, 0.03, 0.032), 0.55),
)
def m_honed(name, col=(0.60, 0.55, 0.46)):            # honed limestone coping: smooth, a soft mottle, no joints (the phone lies on it)
    m = D.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7.0; nz.inputs['Detail'].default_value = 9.0
    rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (col[0] * 0.86, col[1] * 0.86, col[2] * 0.84, 1); rp.color_ramp.elements[1].color = (col[0] * 1.08, col[1] * 1.07, col[2] * 1.05, 1)
    Lk.new(tc.outputs['Object'], nz.inputs['Vector']); Lk.new(nz.outputs['Fac'], rp.inputs['Fac']); Lk.new(rp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.52
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 160.0; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.05
    Lk.new(tc.outputs['Object'], nz2.inputs['Vector']); Lk.new(nz2.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M['cap'] = m_honed('O4_cap')
CEDARS = [M['cedar']] + [m_tex('O4_cedar%d' % i, 'laminate_floor_02', 0.9 + 0.13 * i, tint=t) for i, t in enumerate(((1.0, 0.52, 0.29), (1.16, 0.62, 0.35)), 1)]

# ================================================================== 3. ground: driveway slab, joints, beds
SLAB_X0, SLAB_X1, SLAB_Y0, SLAB_Y1 = -3.4, 4.2, -14.0, 8.0
box('drive_slab', (SLAB_X1 - SLAB_X0, SLAB_Y1 - SLAB_Y0, 0.16), ((SLAB_X0 + SLAB_X1) / 2, (SLAB_Y0 + SLAB_Y1) / 2, -0.08), M['drive'])
for y in (-11.0, -8.0, -5.0, -2.0, 1.0, 4.0):                       # saw-cut control joints (a hair proud of the slab, a near-black line)
    box('joint', (SLAB_X1 - SLAB_X0 - 0.01, 0.007, 0.002), ((SLAB_X0 + SLAB_X1) / 2, y, 0.0006), M['joint'])
box('joint', (0.007, SLAB_Y1 - SLAB_Y0 - 0.01, 0.002), (0.05, (SLAB_Y0 + SLAB_Y1) / 2, 0.0006), M['joint'])
box('gravel_R', (1.0, 22.0, 0.10), (4.7, -3.0, -0.07), M['gravel'])              # right gravel strip, 2 cm below the slab
box('walk', (1.7, 22.0, 0.14), (6.05, -3.0, -0.06), M['pavers'])                  # the entry walk
box('ground_far', (60, 60, 0.1), (0, 0, -0.17), M['gravel'])
# the left planter wall: limestone, a precast cap, a raised bed of mulch behind it
WALL_X = -3.58; WALL_T = 0.36; WALL_H = 0.56; CAP_T = 0.05
box('pwall', (WALL_T, 15.0, WALL_H), (WALL_X, 0.1, WALL_H / 2), M['lime'])
box('pwall_cap', (WALL_T + 0.05, 15.0, CAP_T), (WALL_X, 0.1, WALL_H + CAP_T / 2), M['cap'], 0.006)
box('pwall_end', (3.0, WALL_T, WALL_H), (WALL_X - 1.32, -7.42, WALL_H / 2), M['lime'])
box('pbed', (8.0, 15.6, 0.50), (WALL_X - WALL_T / 2 - 4.0, 0.4, 0.25), M['mulch'])
CAP_Z = WALL_H + CAP_T

# ================================================================== 4. the house front (facade at y = 7.6 .. 8.8)
GZ = 3.3
box('gar_wall_L', (1.05, 0.30, GZ), (-3.35, 7.75, GZ / 2), M['stucco'])
box('gar_wall_R', (1.15, 0.30, GZ), (3.425, 7.75, GZ / 2), M['stucco'])
box('gar_head', (5.6, 0.30, GZ - 2.45), (0.05, 7.75, 2.45 + (GZ - 2.45) / 2), M['stucco'])
box('gar_mass', (7.8, 6.0, GZ), (0.05, 10.9, GZ / 2), M['stucco'])
for i in range(26):                                                     # the cedar-slat sectional door, recessed 0.16
    z = 0.02 + i * 0.0935
    box('door_slat', (5.56, 0.05, 0.078), (0.05, 7.93, z + 0.039), CEDARS[(i * 7) % 3], 0.004)
box('door_back', (5.6, 0.02, 2.45), (0.05, 7.97, 1.225), M['plate_d'])
box('door_jamb_L', (0.04, 0.16, 2.45), (-2.73, 7.84, 1.225), M['frame']); box('door_jamb_R', (0.04, 0.16, 2.45), (2.83, 7.84, 1.225), M['frame'])
box('canopy', (8.3, 1.25, 0.24), (0.05, 7.35, GZ + 0.12), M['metal'], 0.004)                     # the cantilevered roof edge
box('soffit', (8.2, 1.2, 0.02), (0.05, 7.37, GZ - 0.005), M['cedar'])
for x in (-2.0, 0.05, 2.1):                                                                     # three recessed downlights, on
    cyl('dl_ring', 0.055, 0.012, (x, 7.25, GZ - 0.012), M['frame'], seg=24)
    cyl('dl_lens', 0.04, 0.004, (x, 7.25, GZ - 0.019), mat('O4_dl', (1, 1, 1), 0.3, emit=(1.0, 0.78, 0.52), es=18.0), seg=24)
    sp = D.lights.new('downlight', 'SPOT'); sp.energy = 22; sp.spot_size = math.radians(85); sp.spot_blend = 0.6; sp.color = (1.0, 0.76, 0.5); sp.shadow_soft_size = 0.03
    so = L_.link(D.objects.new('downlight', sp)); so.location = (x, 7.25, GZ - 0.03)
# left wing: limestone, single storey, a clerestory window
box('wingL', (5.6, 6.0, 3.0), (-6.7, 11.2, 1.5), M['lime'])
box('wingL_cope', (5.7, 0.36, 0.10), (-6.7, 8.2, 3.05), M['metal'])
box('wingL_win_f', (3.2, 0.06, 0.62), (-6.9, 8.18, 2.25), M['frame']); box('wingL_win', (3.06, 0.02, 0.5), (-6.9, 8.15, 2.25), m_principled('O4_darkglass', (0.006, 0.007, 0.008), 0.14))
# right wing: ground floor stucco + a big black-framed window wall + the entry; upper floor charcoal-clad cantilever
WIN = (6.0, 9.6, 0.25, 2.75, 8.80)                                               # x0 x1 z0 z1 facade y
# window wall: frame members + glass + a warm room behind it
x0, x1, z0, z1, fy = WIN
for xm in (x0, (x0 + x1) / 2, x1): box('win_mul', (0.07, 0.12, z1 - z0 + 0.07), (xm, fy - 0.07, (z0 + z1) / 2), M['frame'])
for zm in (z0, z1): box('win_rail', (x1 - x0 + 0.07, 0.12, 0.07), ((x0 + x1) / 2, fy - 0.07, zm), M['frame'])
box('win_glass', (x1 - x0, 0.012, z1 - z0), ((x0 + x1) / 2, fy - 0.07, (z0 + z1) / 2), M['glass'])
# the room behind (cut the facade: the ground floor mass is built around the opening)
box('gfR_a1', (0.45, 5.4, 3.0), (4.025, 11.5, 1.5), M['stucco']); box('gfR_a2', (0.45, 5.4, 3.0), (5.775, 11.5, 1.5), M['stucco'])   # the entry recess
box('gfR_a3', (1.3, 5.4, 0.3), (4.9, 11.5, 2.85), M['stucco']); box('gfR_a4', (1.3, 5.12, 2.7), (4.9, 11.64, 1.35), M['stucco'])
box('gfR_b', (10.2 - 9.6, 5.4, 3.0), ((9.6 + 10.2) / 2, 11.5, 1.5), M['stucco'])
box('gfR_c', (3.6, 5.4, 0.25), (7.8, 11.5, 0.125), M['stucco']); box('gfR_d', (3.6, 5.4, 0.25), (7.8, 11.5, 2.875), M['stucco'])
box('room_floor', (3.5, 4.0, 0.02), (7.8, 10.9, 0.26), m_tex('O4_oak', 'herringbone_parquet', 0.8, tint=(1.0, 0.85, 0.7)))
box('room_back', (3.6, 0.05, 2.6), (7.8, 12.9, 1.5), M['interior']); box('room_ceil', (3.6, 4.2, 0.03), (7.8, 10.9, 2.73), M['interior'])
box('room_l', (0.05, 4.2, 2.6), (6.02, 10.9, 1.5), M['interior']); box('room_r', (0.05, 4.2, 2.6), (9.58, 10.9, 1.5), M['interior'])
for name, kw in (('mid_century_lounge_chair', dict(height=0.85, loc=(7.0, 10.6, 0.27), rotz=math.radians(200))),
                 ('modern_wooden_cabinet', dict(width=1.6, loc=(8.5, 12.6, 0.27), rotz=0.0)),
                 ('potted_plant_02', dict(height=1.3, loc=(9.1, 10.2, 0.27))),
                 ('modern_ceiling_lamp_01', dict(height=0.5, loc=(7.8, 10.9, 2.22)))):
    try: gltf(name, **kw)
    except Exception as ex: log('asset', name, ex)
ra = D.lights.new('room', 'AREA'); ra.shape = 'RECTANGLE'; ra.size = 2.6; ra.size_y = 2.6; ra.energy = 260; ra.color = (1.0, 0.72, 0.46)
ro = L_.link(D.objects.new('room', ra)); ro.location = (7.8, 10.9, 2.68)
pl = D.lights.new('room_lamp', 'POINT'); pl.energy = 60; pl.color = (1.0, 0.68, 0.40); pl.shadow_soft_size = 0.15
L_.link(D.objects.new('room_lamp', pl)).location = (7.8, 10.9, 2.0)
# entry: a tall pivot door in warm wood under the upper volume
box('entry_frame', (1.3, 0.04, 2.7), (4.9, 9.06, 1.35), M['frame'])
box('entry_door', (1.1, 0.06, 2.6), (4.9, 9.01, 1.3), M['doorwood'], 0.004)
cyl('entry_pull', 0.014, 1.1, (5.33, 8.96, 1.15), M['metal'], seg=12)
# upper floor: the charcoal cantilever over the entry and window wall
box('up_L', (1.45, 6.0, 3.0), (4.525, 11.0, 4.5), M['clad']); box('up_R', (0.85, 6.0, 3.0), (9.975, 11.0, 4.5), M['clad'])
box('up_B', (4.3, 6.0, 0.86), (7.4, 11.0, 3.43), M['clad']); box('up_T', (4.3, 6.0, 0.76), (7.4, 11.0, 5.62), M['clad'])
box('up_cope', (6.7, 6.1, 0.12), (7.1, 11.0, 6.06), M['metal'])
for zz in (3.89, 5.21): box('up_win_rail', (4.3, 0.10, 0.06), (7.4, 7.98, zz), M['frame'])
for xx in (5.28, 7.4, 9.52): box('up_win_mul', (0.06, 0.10, 1.38), (xx, 7.98, 4.55), M['frame'])
box('up_win', (4.2, 0.012, 1.3), (7.4, 7.975, 4.55), M['glass'])
box('up_room', (4.3, 0.05, 1.4), (7.4, 10.6, 4.55), M['interior']); box('up_floor', (4.3, 2.6, 0.01), (7.4, 9.3, 3.865), m_tex('O4_oak2', 'herringbone_parquet', 0.8, tint=(1.0, 0.85, 0.7)))
ra2 = D.lights.new('room2', 'AREA'); ra2.size = 3.5; ra2.size_y = 1.4; ra2.energy = 170; ra2.color = (1.0, 0.74, 0.5)
L_.link(D.objects.new('room2', ra2)).location = (7.4, 9.6, 5.2)
try: gltf('wooden_bookshelf_worn', height=1.3, loc=(8.4, 10.35, 3.87), rotz=math.pi)
except Exception as ex: log('asset shelf', ex)
box('up_soffit', (6.6, 0.9, 0.02), (7.1, 8.45, 2.99), M['cedar'])
for x in (4.06, 5.74): cyl('wl', 0.045, 0.30, (x, 8.74, 2.3), M['metal'], seg=16)

# ================================================================== 5. planting: grasses (made here), shrubs, trees, pots (CC0)
rng = random.Random(911)
GRASS = []
def grass_clump(loc, h=0.7, n=70, spread=0.22, m=None, lean=0.55):
    bm = bmesh.new(); tip = bm.verts.layers.float.new('tipk') if False else None
    cols = []
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(0, 0.07); hh = h * rng.uniform(0.55, 1.1); lw = rng.uniform(0.008, 0.014)
        out = rng.uniform(0.15, 1.0) * lean; tw = rng.uniform(-0.6, 0.6)
        base = Vector((math.cos(a) * r0, math.sin(a) * r0, 0)); dirh = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-dirh.y, dirh.x, 0))
        prev = None; segs = 5
        for s in range(segs + 1):
            t = s / segs; p = base + dirh * (spread * out * t * t * 1.4 + 0.03 * t) + Vector((0, 0, hh * (t - 0.32 * out * t * t)))
            w = lw * (1 - t * 0.92); sd = (side * math.cos(tw * t) + Vector((0, 0, 1)) * 0.0)
            va = bm.verts.new(p - sd * w); vb = bm.verts.new(p + sd * w); cols.append((va, t)); cols.append((vb, t))
            if prev: bm.faces.new((prev[0], prev[1], vb, va))
            prev = (va, vb)
    me = D.meshes.new('grass'); bm.to_mesh(me); bm.free()
    at = me.attributes.new('tipk', 'FLOAT', 'POINT')
    for i, v in enumerate(me.vertices): at.data[i].value = max(0.0, min(1.0, v.co.z / max(h, 1e-3)))
    o = L_.link(D.objects.new('grass', me)); o.location = loc; o.rotation_euler = (0, 0, rng.uniform(0, 6.28)); me.materials.append(m or M['grass'])
    GRASS.append(o); return o
for i in range(46):                                                    # behind the planter wall (bed top z = 0.50): a full drift
    y = -7.0 + i * 0.33 + rng.uniform(-0.10, 0.10); x = WALL_X - 0.42 - rng.uniform(0, 0.7)
    grass_clump((x, y, 0.50), h=rng.uniform(0.62, 0.95), n=110)
for i in range(30):
    y = -6.8 + i * 0.5 + rng.uniform(-0.15, 0.15); x = WALL_X - 1.2 - rng.uniform(0, 1.8)
    grass_clump((x, y, 0.50), h=rng.uniform(0.7, 1.05), n=96, m=M['grass2'] if i % 3 == 0 else None)
for i in range(22):                                                    # the right gravel strip
    y = -8.0 + i * 0.66 + rng.uniform(-0.12, 0.12)
    grass_clump((4.72 + rng.uniform(-0.12, 0.12), y, -0.02), h=rng.uniform(0.5, 0.75), n=84)
rock_m = m_tex('O4_rock', 'rock_face_03', 1.2, tint=(1.05, 1.0, 0.95))
for i, (x, y, r) in enumerate(((4.75, -5.6, 0.34), (4.62, -5.15, 0.22), (4.85, 1.9, 0.30), (4.7, 5.3, 0.26), (-5.6, -3.2, 0.42), (-5.0, 3.6, 0.36))):
    bmr = bmesh.new(); bmesh.ops.create_icosphere(bmr, subdivisions=3, radius=1.0)
    rr = random.Random(77 + i)
    for v in bmr.verts:
        n = v.co.normalized(); k = 1.0 + 0.16 * math.sin(3.1 * n.x + i) * math.cos(2.7 * n.y - i) + 0.08 * rr.uniform(-1, 1)
        v.co = Vector((n.x * k * 1.25, n.y * k * 0.95, max(n.z, -0.35) * k * 0.62))
    mer = D.meshes.new('boulder'); bmr.to_mesh(mer); bmr.free(); ob = L_.link(D.objects.new('boulder', mer)); mer.materials.append(rock_m)
    for pl_ in mer.polygons: pl_.use_smooth = True
    zb = 0.5 if x < -4 else -0.02
    ob.scale = (r, r, r); ob.location = (x, y, zb + r * 0.62 * 0.30); ob.rotation_euler = (0, 0, rr.uniform(0, 6.28))
for x, y in ((-3.6, 7.0), (-3.2, 7.15), (3.85, 7.05), (4.2, 7.2), (-4.4, 7.4)):    # garage corners
    grass_clump((x, y, -0.02 if x > -4 else 0.5), h=0.6, n=56)
for name, kw in (('shrub_02', dict(height=1.1, loc=(-5.2, 7.6, 0.5))), ('shrub_02', dict(height=0.9, loc=(-7.6, 7.7, 0.5))),
                 ('shrub_02', dict(height=0.8, loc=(9.6, 8.3, 0.0))), ('planter_pot_clay', dict(height=0.75, loc=(4.15, 8.3, 0.0))),
                 ('potted_plant_04', dict(height=1.15, loc=(5.75, 8.35, 0.0))),
                 ('island_tree_02', dict(height=6.2, loc=(7.6, -3.8, 0.0), rotz=0.6)),       # the specimen tree: dappled shade on the foreground
                 ('tree_small_02', dict(height=4.6, loc=(-6.6, 4.4, 0.5), rotz=1.1)),
                 ('tree_small_02', dict(height=8.5, loc=(-3.0, 19.0, 0.0), rotz=2.2)),     # the neighbourhood's canopy over the roofline
                 ('island_tree_02', dict(height=9.5, loc=(4.5, 21.0, 0.0), rotz=0.3)),
                 ('tree_small_02', dict(height=7.5, loc=(12.0, 17.0, 0.0), rotz=0.9)),
                 ('island_tree_02', dict(height=8.0, loc=(-11.5, 15.0, 0.0), rotz=1.9))):
    try: gltf(name, **kw)
    except Exception as ex: log('asset', name, ex)

# ================================================================== 6. her car: her white car (her_car.py, not in this repo)
MYC = None
try:
    import her_car
    MYC = her_car.build(loc=(HER_CAR_X, 0.0, 0.0), yaw=0.0, prefix='MY')
    log('her car built', len(MYC['meshes']), 'meshes')
except Exception as ex:
    import traceback; traceback.print_exc(); log('HER CAR MISSING, placeholder box', ex)
    ph = box('MY_placeholder', (1.92, 4.75, 1.45), (HER_CAR_X, 2.375, 0.88), m_principled('MY_ph', (0.8, 0.8, 0.78), 0.3, coat=1.0)); MYC = dict(root=ph, meshes=[ph], body=ph)
C.view_layer.update()
CARSET = set(MYC['meshes'])
def roof_z(x, y):
    dg = C.evaluated_depsgraph_get()
    o = Vector((x, y, 4.0))
    for _ in range(6):
        hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit: return None
        if ob in CARSET or (ob and ob.name.startswith('MY')): return loc.z
        o = loc - Vector((0, 0, 0.001))
    return None

# ================================================================== 7. the laptop on her car's glass roof, screen to the driveway
alu = m_principled('O4_alu', (0.62, 0.63, 0.65), 0.28, 1.0)
TILT = math.radians(18); LID_H = 0.225; LID_W = 0.34; SW, SH = 0.315, 0.197
def reparent(o, p):
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw
def group(name, loc, rot, build):
    before = set(D.objects); r = build(); piv = D.objects.new(name, None); L_.link(piv); C.view_layer.update()
    for o in set(D.objects) - before - {piv}:
        if o.parent is None: reparent(o, piv)
    piv.location = loc; piv.rotation_euler = rot; C.view_layer.update(); return piv, r
def _laptop():
    box('lap_base', (0.34, 0.235, 0.014), (0, 0, 0.007), alu, 0.004)
    for x in (-0.15, 0.15):
        for y in (-0.10, 0.10): cyl('lap_foot', 0.006, 0.002, (x, y, -0.001), M['plate_d'], seg=10)
    box('lap_keys', (0.29, 0.11, 0.0008), (0, 0.035, 0.0145), M['plate_d'])
    box('lap_pad', (0.13, 0.08, 0.0006), (0, -0.07, 0.0143), m_principled('O4_pad', (0.5, 0.51, 0.53), 0.35, 1.0))
    lc = Vector((0, 0.1175 + math.sin(TILT) * LID_H / 2, 0.014 + math.cos(TILT) * LID_H / 2))
    box('lap_lid', (LID_W, 0.008, LID_H), lc + Vector((0, 0.005, 0)), alu, 0.003, rot=(-TILT, 0, 0))
    box('lap_bezel', (LID_W - 0.006, 0.0012, LID_H - 0.006), lc + Vector((0, 0.0003, 0)), M['plate_d'], rot=(-TILT, 0, 0))
    return plane('lap_screen', SW, SH, lc + Vector((0, -0.0006, 0)), mat('O4_lapscr', (0.01, 0.01, 0.012), 0.06), rot=(math.pi / 2 - TILT, 0, 0))
LAP_N = Vector((0.15, -0.99, 0)).normalized(); LAPYAW = math.atan2(LAP_N.x, -LAP_N.y)
LX, LY = HER_CAR_X + 0.24, 1.95
cz = [roof_z(LX + dx, LY + dy) for dx, dy in ((-0.17, -0.12), (0.17, -0.12), (-0.17, 0.12), (0.17, 0.12))]
cz = [z for z in cz if z is not None] or [1.62]
zf = [roof_z(LX, LY - 0.12) or max(cz)]; zb = [roof_z(LX, LY + 0.12) or max(cz)]
pitch = math.atan2(zb[0] - zf[0], 0.24)
zl = roof_z(LX - 0.17, LY) or max(cz); zr = roof_z(LX + 0.17, LY) or max(cz)
roll = math.atan2(zl - zr, 0.34)
LAP = Vector((LX, LY, sum(cz) / len(cz) + 0.0035)); log('laptop on the roof at z %.3f (corners %s) pitch %.1f roll %.1f deg' % (LAP.z, [round(z, 3) for z in cz], math.degrees(pitch), math.degrees(roll)))
_, scr = group('LAP_PIV', LAP, (pitch, roll, LAPYAW), _laptop)
def quad(o, w, h): return [o.matrix_world @ Vector(p) for p in ((-w / 2, h / 2, 0), (w / 2, h / 2, 0), (w / 2, -h / 2, 0), (-w / 2, -h / 2, 0))]
SCR = quad(scr, SW, SH); SC = (SCR[0] + SCR[2]) / 2
SN = (scr.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); SU = (SCR[0] - SCR[3]).normalized()      # the screen's real normal and up (roof pitch/roll included)
PAT = Vector((HER_CAR_X + 0.46, 1.42, 0)); PAT.z = (roof_z(PAT.x, PAT.y) or 1.55) + 0.005; log('roof pat point', tuple(round(c, 3) for c in PAT))

# ================================================================== 8. her phone, face up on the wall cap (wakes 6041)
PH_C = Vector((WALL_X + 0.02, -1.25, CAP_Z + 0.0042)); PHYAW = math.radians(46)            # its top points away from the insert's camera
def _phone():
    box('ph_body', (0.0716, 0.1476, 0.0078), (0, 0, 0), m_principled('O4_phone', (0.05, 0.05, 0.055), 0.32, 0.8), 0.0035)
    box('ph_glass', (0.0706, 0.1466, 0.0004), (0, 0, 0.0039), mat('O4_phglass', (0.004, 0.004, 0.005), 0.04), 0.003)
    for i, z in enumerate((0.04, 0.0)): cyl('ph_lens', 0.006, 0.0012, (-0.022, 0.055 - i * 0.016, -0.0045), M['plate_d'], seg=16)
    return plane('ph_screen', 0.0668, 0.1430, (0, 0, 0.0042), mat('O4_phscr', (0.004, 0.004, 0.005), 0.06))
_, phs = group('PHONE_PIV', PH_C, (0, 0, PHYAW), _phone)
PHQ = quad(phs, 0.0668, 0.1430); PHC = (PHQ[0] + PHQ[2]) / 2

# ================================================================== 9. light: low golden sun + a clear late-afternoon sky (HDRI sun clamped, the lamp takes over)
SUN_EL, SUN_AZ = 17.0, -35.0                 # toward the sun: behind the opening camera, to its right
w = D.worlds.new('O4_world'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; Lk = w.node_tree.links
for n in list(N): N.remove(n)
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); env = N.new('ShaderNodeTexEnvironment'); vm = N.new('ShaderNodeVectorMath'); bg = N.new('ShaderNodeBackground'); wo = N.new('ShaderNodeOutputWorld')
env.image = D.images.load(PH + '/hdris/syferfontein_18d_clear_puresky_4k.hdr', check_existing=True)
mp.inputs['Rotation'].default_value = (0, 0, math.radians(144.1 - SUN_AZ))
vm.operation = 'MINIMUM'; vm.inputs[1].default_value = (24.0, 24.0, 24.0)
bg.inputs['Strength'].default_value = float(L_.arg('--sky', '0.85'))
Lk.new(tc.outputs['Generated'], mp.inputs['Vector']); Lk.new(mp.outputs['Vector'], env.inputs['Vector']); Lk.new(env.outputs['Color'], vm.inputs[0])
Lk.new(vm.outputs['Vector'], bg.inputs['Color']); Lk.new(bg.outputs['Background'], wo.inputs['Surface'])
sun = D.lights.new('sun', 'SUN'); sun.energy = float(L_.arg('--sunw', '5.2')); sun.angle = math.radians(0.9); sun.color = (1.0, 0.80, 0.58)
so = L_.link(D.objects.new('sun', sun)); a = math.radians(SUN_AZ)
so.rotation_euler = (math.radians(90 - SUN_EL), 0, math.atan2(math.cos(a), -math.sin(a)))
C.view_layer.update(); log('sun dir', tuple(round(c, 3) for c in (so.matrix_world.to_3x3() @ Vector((0, 0, 1)))))

# ================================================================== 10. the 911 (path B): car_p4 when approved, else car_p3; never edited here
CAR = None
if NEED_CAR:
    use4 = os.path.exists(FILM + '/build/phase3/car/CAR_P4_READY') and '--p3' not in ARGS
    try:
        import importlib; car_mod = importlib.import_module('car_p4' if use4 else 'car_p3')
    except Exception as ex:
        log('car_p4 import failed, car_p3', ex); import car_p3 as car_mod; use4 = False
    CAR = car_mod.setup(); log('911 from', 'car_p4' if use4 else 'car_p3')
    root = CAR['root']; root.location = (GT_X, 2.27, 0.0); root.rotation_euler = (0, 0, math.pi); C.view_layer.update()

# ================================================================== 11. her keys (her3's acting, re-aimed at this set), then she joins the set at real scale
def H2(p): return (Vector(p) - HER) * K
if HERON:
    rig, H = her['rig'], her['H']; E = Vector(her['G']['eyes'])
    def fr_(t): return int(round(t * 30))
    def nrm(v): return Vector(v).normalized()
    def key_arm(s, f):
        for b in ('IK-Hand.' + s, 'IK-Pole-Forearm.' + s): HV.key_bone(rig, b, f)
    def hand(s, wrist, fingers, back, elbow, f):
        H.hand(rig, s, HV.W2Cp(rig, wrist), HV.W2Cd(rig, fingers), HV.W2Cd(rig, back), HV.W2Cp(rig, elbow)); H.upd(); key_arm(s, f)
    _hd = Vector(H.wpos(rig, 'DEF-Head')); Fw = E - _hd; Fw.z = 0; Fw.normalize(); Lw = Vector((0, 0, 1)).cross(Fw).normalized()
    def rest(s, f):
        sg = 1 if s == 'L' else -1; Zv = Vector((0, 0, 1))
        hand(s, E + Lw * sg * 0.215 - Zv * 0.60 - Fw * 0.01, nrm(-Zv + Fw * 0.08), nrm(Lw * sg), E + Lw * sg * 0.26 - Zv * 0.42 - Fw * 0.30, f)
    roof = H2(PAT); up = Vector((0, 0, 1))
    fd = nrm(Vector((-1.0, 0.25, -0.12))); elb = E + Vector((-0.30, -0.12, -0.42))
    rest('L', fr_(197.7)); rest('R', fr_(197.7)); rest('L', fr_(204.20))
    for t, dz in ((204.52, 0.07), (204.64, 0.014), (204.80, 0.06), (205.02, 0.014), (205.22, 0.03), (205.65, 0.02)):
        hand('L', roof + Vector((0.05, -0.02, dz)), fd, up, elb, fr_(t))
    rest('L', fr_(206.35)); rest('L', fr_(223.84)); rest('R', fr_(223.84))
    lap = H2(SC); gt = H2((1.2, 3.6, 0.9)); car = H2((-1.45, 1.6, 1.25))
    KEYS = [(197.7, car, 0, 0, 'calm'), (198.96, car, 0, -7, 'amused'), (199.4, car, 0, 6, 'amused'), (199.9, car, 0, 0, 'amused'),
            (202.3, car, 0, 0, 'calm'), (204.4, roof, 8, 10, 'amused'), (206.5, car, 0, 0, 'calm'), (208.3, lap, 0, 0, 'curious'),
            (208.9, lap, 6, 26, 'curious'), (215.0, lap, 6, 26, 'amused'), (217.6, gt, -4, -12, 'curious'), (223.84, gt, -4, -12, 'amused')]
    for t, look, pitch_, yaw, ex in KEYS:
        f = fr_(t); HV.face(her, frame=f, **HV.EXPR[ex]); HV.head(her, pitch=pitch_, yaw=yaw, frame=f); HV.look(her, look, frame=f)
    HROOT = D.objects.new('HER_ROOT', None); L_.link(HROOT)
    for o in her_objs:
        if o.name in D.objects and o.parent is None: o.parent = HROOT
    HROOT.location = HER; HROOT.scale = (1 / K,) * 3; C.view_layer.update()
    for o in her_objs:
        if o.name in D.objects and o.name.startswith('WGT'): o.hide_render = True
    log('her placed at', tuple(HER), 'scale', round(1 / K, 4))

# ================================================================== 12. camera: Cut 1's keys, re-aimed where the set moved; physical DOF
def on_n(s, z=None): p = SC + SN * s; return (p.x, p.y, z if z else p.z)
PHL = tuple(PHC); CARL = (-1.2, 1.7, 1.0); SCL = tuple(SC)
d_ph = Vector((-math.sin(PHYAW), math.cos(PHYAW), 0))                # the phone's "up" on the cap; the insert camera sits behind its bottom edge
PCAM = PHC - d_ph * 0.19 + Vector((0, 0, 0.47)); PCAM2 = PHC - d_ph * 0.17 + Vector((0.012, 0, 0.445))
KA = [(5900, (-1.20, -4.80, 1.58), (-0.3, 1.6, 1.12), 26),
      (5931, (-1.40, -4.50, 1.58), (-0.5, 1.5, 1.12), 26),            # the flat wide: her car, her, the empty bay, the house
      (5969, (-1.80, -3.95, 1.52), (-2.2, 0.1, 0.92), 27),            # "I don't want a Porsche.": the pan finds the wall and the grasses
      (5996, (-2.45, -2.95, 1.40), (-3.30, -1.15, 0.62), 31),
      (6028, tuple(PCAM + Vector((0.03, -0.03, 0.04))), PHL, 50),
      (6036, tuple(PCAM), PHL, 50),                                    # onto the phone from above; it wakes on 6041 "I don't need a Porsche."
      (6066, tuple(PCAM2), PHL, 50),
      (6074, tuple(PCAM2 + Vector((0.04, -0.04, 0.03))), PHL, 50),
      (6139, (-0.35, -2.85, 1.42), CARL, 27),                         # back out in one sweep: "I drive a perfectly good car.": her car, plainly
      (6185, (0.05, -1.65, 1.70), (-1.0, 1.9, SC.z - 0.05), 30),
      (6240, on_n(1.35, SC.z + 0.32), SCL, 42),
      (6268, on_n(0.68), SCL, 56),                                     # "Hey Claude?" 6263: the laptop is a Claude Code session
      (6290, on_n(0.60), SCL, 58),
      (6437, on_n(0.575), SCL, 58),                                    # "Of course." 6438: into the screen
      (6452, on_n(0.52), SCL, 58),
      (6475, on_n(0.44), SCL, 58)]
INL = (0.10, 1.30, 0.15)
KB = [(6430, (5.00, -0.60, 2.00), INL, 35), (6453, (4.70, -1.20, 2.10), INL, 34), (6535, (4.25, -2.55, 2.45), (0.00, 1.45, 0.35), 31),
      (6600, (3.10, -3.00, 2.50), (-0.08, 1.56, 0.5), 28), (6714, (2.95, -3.45, 2.60), (-0.11, 1.53, 0.5), 28), (6760, (2.90, -3.60, 2.63), (-0.11, 1.53, 0.5), 28)]
def sample(keys, f0, f1, sig):
    out = {}; k0, k1 = keys[0][0], keys[-1][0]
    for f in range(k0, k1 + 1): out[f] = [list(spline([(k[0], k[i]) for k in keys], f)) if i < 3 else spline([(k[0], k[i]) for k in keys], f) for i in (1, 2, 3)]
    sm = {}; w = [math.exp(-0.5 * (d / sig) ** 2) for d in range(-3 * sig, 3 * sig + 1)]
    for f in range(f0, f1 + 1):
        acc = [[0.0] * 3, [0.0] * 3, 0.0]; tot = 0.0
        for d, wt in zip(range(-3 * sig, 3 * sig + 1), w):
            g = out[min(max(f + d, k0), k1)]; tot += wt
            for i in range(3): acc[0][i] += g[0][i] * wt; acc[1][i] += g[1][i] * wt
            acc[2] += g[2] * wt
        sm[f] = (Vector(acc[0]) / tot, Vector(acc[1]) / tot, acc[2] / tot)
    return sm
CAMS = sample(KA, F0, FA, 5); CAMS.update(sample(KB, FA + 1, F1, 6))
FSTOP = [(5931, 7.0), (6005, 7.0), (6030, 3.2), (6072, 3.2), (6100, 5.6), (6200, 5.6), (6240, 3.2), (6452, 3.2), (6453, 9.0), (6714, 9.0)]
def fstop(f):
    for (a, va), (b, vb) in zip(FSTOP, FSTOP[1:]):
        if a <= f <= b: return va + (vb - va) * ease((f - a) / max(b - a, 1))
    return FSTOP[-1][1]
cam, cd = L_.camera(30); cd.dof.use_dof = '--nodof' not in ARGS
def upv(fr):                                                          # the laptop push rolls with the screen (the roof is not level)
    if fr <= 6185 or fr > FA: return Vector((0, 0, 1))
    u = ease((fr - 6185) / 83.0); return (Vector((0, 0, 1)) * (1 - u) + SU * u).normalized()
for fr in range(F0, F1 + 1):
    p, l, lens = CAMS[fr]; L_.key_cam(cam, cd, fr, p, l, lens, up=tuple(upv(fr)))
    cd.dof.focus_distance = (Vector(l) - Vector(p)).length; cd.dof.keyframe_insert('focus_distance', frame=fr)
    cd.dof.aperture_fstop = fstop(fr); cd.dof.keyframe_insert('aperture_fstop', frame=fr)
if CAR:
    for f_, z in ((F0, -60.0), (FA, -60.0), (FA + 1, 0.0)):
        CAR['root'].location.z = z; CAR['root'].keyframe_insert('location', index=2, frame=f_)
    L_.linear_all([CAR['root']])
    for fc in getattr(CAR['root'].animation_data.action, 'fcurves', []) or []:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
L_.linear_all([cam, cd])
try: L_.linear_all([cd])
except Exception: pass
proj = {}
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
for fr in range(F0, F1 + 1):
    sc.frame_set(fr)
    proj[fr] = dict(screen=L_.project(sc, cam, SCR), phone=L_.project(sc, cam, PHQ), her=L_.project(sc, cam, [HER, HER + Vector((0, 0, 1.68))]),
                    cam=list(cam.matrix_world.translation), q=list(cam.matrix_world.to_quaternion()), lens=cd.lens)
json.dump(dict(frames=proj, her=list(HER), laptop=list(SC), roof_pat=list(PAT), gt=[GT_X, 2.27, 0.0], sensor=36.0, FA=FA, phone=list(PHC)),
          open(os.path.join(HERE, 'data', 'proj%s.json' % L_.arg('--tag', '')), 'w'))
log('cam 6050', [tuple(round(c, 3) for c in v) if hasattr(v, '__len__') else round(v, 1) for v in CAMS[6050]], 'PHC', tuple(round(c, 3) for c in PHC))
log('proj written; screen px at 6300', [tuple(round(c) for c in q[:2]) for q in proj[6300]['screen']], 'phone px at 6050', [tuple(round(c) for c in q[:2]) for q in proj[6050]['phone']])
if '--projonly' in ARGS or not FRAMES: log('no render asked'); sys.exit(0)

# ================================================================== 13. render
RES = int(L_.arg('--res', '1920'))
P3.cycles(sc, spp=int(L_.arg('--spp', '96')), res=(RES, RES * 9 // 16), mblur=True, shutter=0.5, persistent=True, clamp_ind=3.0, noise=float(L_.arg('--noise', '0.03')))
cy = sc.cycles; cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 8; cy.volume_bounces = 0
if '--cpu' in ARGS: cy.device = 'CPU'
P3.grade(sc, exposure=float(L_.arg('--exp', '0.25')))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.quality = 95
if CAR:
    # the 911 reads like f2940 (deep Ultraviolet, real reflections): a cool soft fill linked to the 911 only, the sun does the rest
    rc_ = D.collections.new('O4_car_recv')
    for o in CAR['meshes']: rc_.objects.link(o)
    fl = P3.softbox(sc, 'O4_car_fill', 3.0, 2.0, float(L_.arg('--fillw', '120')), (4.6, -2.2, 2.4), (GT_X, 2.1, 0.6), color=P3.COOL)
    try: fl.light_linking.receiver_collection = rc_
    except Exception as ex: log('fill link', ex)
    # the golden sun pushes the approved Ultraviolet to magenta (t2: door hue 281-293, target 258-272): the 911 gets its own sun from the
    # same direction (same shadows), near-neutral and a touch lower; the warm sun lights everything else (light linking, receivers only)
    ex_ = D.collections.new('O4_sun_excl')
    for o in CAR['meshes']: ex_.objects.link(o)
    try:
        so.light_linking.receiver_collection = ex_
        for co in ex_.collection_objects: co.light_linking.link_state = 'EXCLUDE'
        s9 = D.lights.new('sun911', 'SUN'); s9.energy = sun.energy * float(L_.arg('--k911', '0.62')); s9.angle = sun.angle; s9.color = (0.94, 0.93, 1.0)
        so9 = L_.link(D.objects.new('sun911', s9)); so9.rotation_euler = so.rotation_euler.copy(); so9.light_linking.receiver_collection = rc_
        log('911 lit by its own near-neutral sun (warm sun excluded)')
    except Exception as ex: log('sun911 link FAILED', ex)
if FRAMES and min(FRAMES) > FA: cd.clip_start, cd.clip_end = 0.5, 200.0
else: cd.clip_start, cd.clip_end = 0.02, 200.0
out = os.path.join(HERE, 'frames', 'set' + L_.arg('--tag', '')); os.makedirs(out, exist_ok=True)
log('OUTRO4 READY', len(FRAMES), 'frames', FRAMES[0], FRAMES[-1], 'car', bool(CAR), 'res', RES, 'device', cy.device)
for fr in FRAMES:
    p = os.path.join(out, f'{fr:05d}.jpg')
    if os.path.exists(p) and os.path.getsize(p) > 200 and '--force' not in ARGS: continue
    t1 = time.time(); sc.frame_set(fr); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    if CAR:
        try:
            _b = P3.door_probe(sc)
            if _b: P3.write_probe(os.path.join(HERE, 'data', 'probe_set' + L_.arg('--tag', '') + '.json'), fr, _b)
        except Exception as ex: log('probe', ex)
    print('[O] frame %d %.2f s' % (fr, time.time() - t1), flush=True)
print('[O] RENDER DONE', flush=True)
