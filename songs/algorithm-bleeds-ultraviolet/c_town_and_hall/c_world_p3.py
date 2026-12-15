"""CUT 2 COPY (fix_DBC, Dec 12): cut1/work/C/hall/c_world_p3.py + the new lock (lock_mix, --lockimg). Segment C world (Blender 5.2, Eevee, PROXY). Through gpuq (cw.sh):

    Blender -b car_clean.blend -P c_world.py -- [--mode main|posts] [--frames a-b] [--step n] [--test]

main  : master frames (absolute numbers) -> frames/world/#####.jpg, 1600x900 (the comp upscales to 1920x1080)
posts : our own post media (the car in its new paint in the town) -> data/stills/*.png
Reuses v2 (w2.py): the car rig, the corrected stock 991.1 RS wing, the box/tile + atlas material idea, the road's wake mask idea.
New: Ultraviolet paint, DKWHEEL plate, the town (CC0 textures + props), trivision billboards, the town collapsing into the Explore grid,
chorus 2's feed architecture, the canyon doorway."""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c_tl as T
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
MODE = arg('--mode', 'main'); TEST = '--test' in argv
D = bpy.data; C = bpy.context; sc = C.scene; FPS = 30
BASE = arg('--base', HERE)                         # data/ and frames/ live here (the script itself may run from a snapshot folder)
ROOT = '~/Projects/deadletter-studio'; PH = os.path.join(ROOT, 'assets', 'polyhaven'); TEX = os.path.join(BASE, 'data', 'tex')
random.seed(23)

# ================================================================== the car: car_v3 (V3, Dec 6). Run on car_v3.blend. Never touch its paint, wing, plates, lid.
sys.path.insert(0, '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/phase3/car'); import car_p3 as car_v3   # Phase 3: car_p3 (same API, corrected wing)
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
root = CAR['root']; body = CAR['body']; corner = CAR['corner']; R_WHEEL = CAR['R_AXLE']['F']
car_v3.assert_car()

# ================================================================== helpers
def nodes(m): return m.node_tree.nodes, m.node_tree.links
def mat(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, emit=None, es=0.0):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def tex(N, path, non_color=False, ext='REPEAT', interp='Linear'):
    # feed3 (Dec 11): --tex3 <dir> swaps V3's post textures (data/tex/<name>.png) for <dir>/<name>_feed3.png where one exists
    if arg('--tex3') and os.path.dirname(os.path.abspath(path)) == os.path.abspath(TEX):
        _p3 = os.path.join(arg('--tex3'), os.path.splitext(os.path.basename(path))[0] + '_feed3.png')
        if os.path.exists(_p3): print('[feed3] tex', os.path.basename(path), '->', _p3, flush=True); path = _p3
    t = N.new('ShaderNodeTexImage'); t.image = D.images.load(path, check_existing=True); t.extension = ext; t.interpolation = interp
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    return t
def M_(N, L, op, *ins, clamp=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = bool(clamp)
    for i, x in enumerate(ins):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]
def mixc(N, L, fac, a, b, blend='MIX'):
    n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = blend
    for sock, v in ((n.inputs['Factor'], fac), (n.inputs['A'], a), (n.inputs['B'], b)):
        if isinstance(v, (int, float)): sock.default_value = v
        elif isinstance(v, tuple): sock.default_value = (*v, 1) if len(v) == 3 else v
        else: L.new(v, sock)
    return n.outputs['Result']
def mixf(N, L, fac, a, b):
    n = N.new('ShaderNodeMix'); n.data_type = 'FLOAT'
    for sock, v in ((n.inputs['Factor'], fac), (n.inputs[2], a), (n.inputs[3], b)):
        if isinstance(v, (int, float)): sock.default_value = v
        else: L.new(v, sock)
    return n.outputs[0]
def attr(N, name):
    a = N.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = name; return a.outputs['Fac']
def sep(N, L, v):
    s = N.new('ShaderNodeSeparateXYZ'); L.new(v, s.inputs[0]); return s.outputs
def comb(N, L, x, y, z=0.0):
    c = N.new('ShaderNodeCombineXYZ')
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)): c.inputs[i].default_value = v
        else: L.new(v, c.inputs[i])
    return c.outputs[0]
def ramp01(N, L, x, a, b):                       # clamp((x - a) / (b - a))
    return M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', x, a), b - a if isinstance(a, (int, float)) and isinstance(b, (int, float)) else 1.0, clamp=True)
def tramp(N, L, time, t0, dur):                  # clamp((time - t0) / dur), t0 a socket or a number
    return M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', time, t0), dur, clamp=True)
def noise_cells(N, L, coord2, n):               # one random value per cell of an n x n grid over a 0..1 coordinate
    s = sep(N, L, coord2); c = comb(N, L, M_(N, L, 'FLOOR', M_(N, L, 'MULTIPLY', s[0], n)), M_(N, L, 'FLOOR', M_(N, L, 'MULTIPLY', s[1], n)), 0.37)
    w = N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '3D'; L.new(c, w.inputs['Vector']); return w.outputs['Value']
def pixel_mask(N, L, prog, coord2, n=22):       # pixel diffusion: cells switch on as prog passes their random value
    return M_(N, L, 'GREATER_THAN', M_(N, L, 'MULTIPLY', prog, 1.08), noise_cells(N, L, coord2, n))

# the per-frame values every shader reads (keyed every frame)
CTRL = D.node_groups.new('C_CTRL', 'ShaderNodeTree'); VAL = {}
go = CTRL.nodes.new('NodeGroupOutput')
for k in ('time', 'cary', 'scroll', 'crank', 'eng'):
    CTRL.interface.new_socket(k, in_out='OUTPUT', socket_type='NodeSocketFloat')
    v = CTRL.nodes.new('ShaderNodeValue'); v.label = k; CTRL.links.new(v.outputs[0], go.inputs[k]); VAL[k] = v
def ctrl(N):
    g = N.new('ShaderNodeGroup'); g.node_tree = CTRL; return g.outputs
UV = T.UV_C
def duo(N, L, col, fac):                         # a post's image collapses to an Ultraviolet duotone (a material transform, tile by tile; not a grade)
    bw = N.new('ShaderNodeRGBToBW'); L.new(col, bw.inputs[0])
    return mixc(N, L, fac, col, mixc(N, L, bw.outputs[0], (0.035, 0.0, 0.12), (0.72, 0.50, 1.0)))
def bleed_fac(N, L, time, Y, coord2, n=14):      # "bleeding Ultraviolet" (119.9): runs out from the car along the corridor at 200 m/s, pixel by pixel
    tb = M_(N, L, 'ADD', T.C['bleed'], M_(N, L, 'DIVIDE', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', Y, T.car_y(T.C['bleed']))), 200.0))
    return M_(N, L, 'MULTIPLY', pixel_mask(N, L, tramp(N, L, time, tb, 0.5), coord2, n), 0.9)
# CUT 2 FIX (fix_DBC, Dec 12): the lock is no longer one picture registered in the camera's view under a full-screen 2D still (the
# frozen, game-looking street, 3911-3964). With --lockimg: on "locked" (130.88) ONE print (the hero: object prop 'hero' = 1, slot 'hk')
# shows the whole street photo (a Phase 3 frame of the car, cut1 seg B 2460) in its own frame; on "target" (131.44) every other print
# takes the same photo in a fast wave running out from the hero (pixel by pixel, like a feed refreshing); all let go at V3's release.
LOCKIMG = arg('--lockimg'); T_HERO = float(arg('--thero', '130.84')); T_WAVE = float(arg('--twave', '131.40'))
V_WAVE = float(arg('--vwave', '900')); LOCK_VD = []; HERO_POS = tuple(float(x) for x in arg('--heropos', '0,0,0').split(','))
def lock_mix(N, L, col, time, uv=None, hero=None):
    if LOCKIMG:
        if uv is None: return col                    # surfaces without their own frame keep their posts
        t_ = tex(N, LOCKIMG, ext='EXTEND'); L.new(uv, t_.inputs['Vector'])
        geo = N.new('ShaderNodeNewGeometry'); vd = N.new('ShaderNodeVectorMath'); vd.operation = 'DISTANCE'
        L.new(geo.outputs['Position'], vd.inputs[0]); vd.inputs[1].default_value = HERO_POS; LOCK_VD.append(vd)
        tin = M_(N, L, 'ADD', T_WAVE, M_(N, L, 'DIVIDE', vd.outputs['Value'], V_WAVE))
        if hero is not None: tin = mixf(N, L, hero, tin, T_HERO)
        on = pixel_mask(N, L, tramp(N, L, time, tin, 0.12), uv, 18)
        f = M_(N, L, 'MULTIPLY', on, M_(N, L, 'SUBTRACT', 1.0, tramp(N, L, time, T.T_REL - 0.05, 0.3)))
        return mixc(N, L, f, col, t_.outputs['Color'])
    cd = N.new('ShaderNodeCameraData'); tcw = N.new('ShaderNodeTexCoord')
    t_ = tex(N, os.path.join(TEX, 'lock.png'), ext='EXTEND'); L.new(tcw.outputs['Window'], t_.inputs['Vector'])
    tin = M_(N, L, 'ADD', T.T_LOCK + 0.28, M_(N, L, 'MULTIPLY', cd.outputs['View Distance'], 0.0035))
    f = M_(N, L, 'MULTIPLY', tramp(N, L, time, tin, 0.22), M_(N, L, 'SUBTRACT', 1.0, tramp(N, L, time, T.T_REL - 0.05, 0.3)))
    return mixc(N, L, f, col, t_.outputs['Color'])

# ================================================================== textures
def tset(name):
    d = os.path.join(PH, 'textures', name); fs = os.listdir(d)
    pick = lambda k: os.path.join(d, [f for f in fs if k in f][0]) if any(k in f for f in fs) else None
    return pick('_diff'), pick('_rough'), pick('_nor_gl')
def pbr_mat(name, tname, scale=0.25, tint=(1, 1, 1), coord='Object', rough_mul=1.0):
    m = D.materials.new(name); m.use_nodes = True; N, L = nodes(m); b = N['Principled BSDF']; di, ro, no = tset(tname)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); L.new(tc.outputs[coord], mp.inputs['Vector'])
    td = tex(N, di); L.new(mp.outputs[0], td.inputs['Vector']); L.new(mixc(N, L, 1.0, td.outputs['Color'], tint) if tint != (1, 1, 1) else td.outputs['Color'], b.inputs['Base Color'])
    n_ = [n for n in N if n.type == 'MIX'];
    if n_: n_[-1].blend_type = 'MULTIPLY'
    if ro: tr = tex(N, ro, True); L.new(mp.outputs[0], tr.inputs['Vector']); L.new(M_(N, L, 'MULTIPLY', tr.outputs['Color'], rough_mul), b.inputs['Roughness'])
    if no: tn = tex(N, no, True); L.new(mp.outputs[0], tn.inputs['Vector']); nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6; L.new(tn.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m

# ================================================================== the road (whole length): town asphalt -> explore tiles; canyon asphalt between the doorways
S_FAR = T.Y_END - 50
def plane(name, x0, x1, z, m, y0, y1, uv_scale=1.0):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]; f = bm.faces.new(vs)
    if f.normal.z < 0: f.normal_flip()
    for lp in f.loops: lp[uvl].uv = (lp.vert.co.x * uv_scale, lp.vert.co.y * uv_scale)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m); return o
YT0 = T.car_y(109.9) + 20.0                      # the road's tiling wave starts here and spreads both ways
def road_mat():
    m = D.materials.new('c_road'); N, L = nodes(m); b = N['Principled BSDF']; di, ro, no = tset('asphalt_02'); di6 = tset('asphalt_06')[0]
    cg = ctrl(N); time = cg['time']; cary = cg['cary']
    geo = N.new('ShaderNodeNewGeometry'); P_ = sep(N, L, geo.outputs['Position']); X, Y = P_[0], P_[1]
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.25, 0.25, 0.25); L.new(geo.outputs['Position'], mp.inputs['Vector'])
    td = tex(N, di); tr = tex(N, ro, True); tn = tex(N, no, True)
    for t_ in (td, tr, tn): L.new(mp.outputs[0], t_.inputs['Vector'])
    verse = M_(N, L, 'LESS_THAN', time, 99.0)       # until the engine callback the road is segment B's town road (asphalt, line positions, violet lane paint in the wake)
    td6 = tex(N, di6); L.new(mp.outputs[0], td6.inputs['Vector'])
    asph = mixc(N, L, verse, mixc(N, L, 1.0, td.outputs['Color'], (0.55, 0.55, 0.58), 'MULTIPLY'), mixc(N, L, 1.0, td6.outputs['Color'], (0.45, 0.45, 0.48), 'MULTIPLY'))
    def band(c, w): return M_(N, L, 'LESS_THAN', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', X, c)), w)
    yel = M_(N, L, 'ADD', band(0.12, 0.055), band(-0.12, 0.055), clamp=True)
    dash = M_(N, L, 'LESS_THAN', M_(N, L, 'MODULO', M_(N, L, 'ADD', Y, 5000.0), 9.0), 3.0)
    wht = mixf(N, L, verse, M_(N, L, 'ADD', band(3.5, 0.06), band(-3.5, 0.06), clamp=True), M_(N, L, 'ADD', band(4.05, 0.08), band(-4.05, 0.08), clamp=True))
    canyon = M_(N, L, 'MULTIPLY', M_(N, L, 'LESS_THAN', Y, T.Y_P1), M_(N, L, 'GREATER_THAN', Y, T.Y_P2))
    yel_c = M_(N, L, 'MULTIPLY', band(0.0, 0.07), dash)
    yl = mixf(N, L, canyon, yel, yel_c)
    c1 = mixc(N, L, yl, asph, (0.62, 0.45, 0.05)); c1 = mixc(N, L, M_(N, L, 'MULTIPLY', wht, M_(N, L, 'SUBTRACT', 1.0, canyon)), c1, (0.7, 0.7, 0.68))
    # wet sheen in the car's wake (town only): gloss, no colour
    d = M_(N, L, 'SUBTRACT', Y, cary); wk = M_(N, L, 'MULTIPLY', M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', d, 1.5), 6.0, clamp=True), M_(N, L, 'LESS_THAN', d, 70.0))
    wk = M_(N, L, 'MULTIPLY', wk, M_(N, L, 'LESS_THAN', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', X, T.LANE)), 3.2)); wk = M_(N, L, 'MULTIPLY', wk, M_(N, L, 'LESS_THAN', time, 101.0))
    rough = mixf(N, L, M_(N, L, 'MULTIPLY', wk, M_(N, L, 'MULTIPLY', tramp(N, L, time, 84.5, 4.0), 0.85)), tr.outputs['Color'], 0.06)
    wkp = M_(N, L, 'MULTIPLY', M_(N, L, 'MULTIPLY', M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', d, 1.0), 6.0, clamp=True), verse), M_(N, L, 'MULTIPLY', M_(N, L, 'ADD', yl, wht, clamp=True), M_(N, L, 'SUBTRACT', 1.0, canyon)))
    c1 = mixc(N, L, wkp, c1, (0.10, 0.02, 0.36))      # the lane paint inherits the tint behind the car (as in B)
    # explore tiles: seams + posts; the wave reaches each row at t_road(y); seg 2 is tiles from the start
    tr_y = M_(N, L, 'ADD', 109.9, M_(N, L, 'DIVIDE', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', Y, YT0)), 110.0))
    my = M_(N, L, 'MODULO', M_(N, L, 'SUBTRACT', T.Y_GRID0, Y), T.P); rowi = M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', T.Y_GRID0, Y), T.P))
    u = M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', 5.0, X), 10.0, clamp=True); v = M_(N, L, 'DIVIDE', my, 10.0, clamp=True)
    prog = mixf(N, L, M_(N, L, 'LESS_THAN', Y, T.Y_P2), tramp(N, L, time, tr_y, 0.8), 1.0)
    prog = M_(N, L, 'MULTIPLY', prog, M_(N, L, 'SUBTRACT', 1.0, canyon))
    on = pixel_mask(N, L, prog, comb(N, L, u, M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', T.Y_GRID0, Y), 10.0)), 2.2)
    seam = M_(N, L, 'ADD', M_(N, L, 'GREATER_THAN', my, 10.0), M_(N, L, 'GREATER_THAN', M_(N, L, 'ABSOLUTE', X), 4.93), clamp=True)
    cell = M_(N, L, 'MODULO', M_(N, L, 'MULTIPLY', rowi, 7.0), 16.0)
    au = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', M_(N, L, 'MODULO', cell, 4.0), u), 4.0); av = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', M_(N, L, 'SUBTRACT', 3.0, M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', cell, 4.0))), v), 4.0)
    at = tex(N, os.path.join(TEX, 'atlas_sq.png'), ext='EXTEND'); L.new(comb(N, L, au, av), at.outputs and at.inputs['Vector'])
    timg = lock_mix(N, L, duo(N, L, at.outputs['Color'], bleed_fac(N, L, time, Y, comb(N, L, u, v), 12)), time, uv=comb(N, L, u, v))
    tilec = mixc(N, L, seam, timg, (0.0, 0.0, 0.0))
    col = mixc(N, L, on, c1, tilec)
    L.new(col, b.inputs['Base Color']); L.new(mixf(N, L, on, rough, 0.18), b.inputs['Roughness'])
    em = mixc(N, L, on, UV, mixc(N, L, seam, timg, UV))
    L.new(em, b.inputs['Emission Color']); L.new(M_(N, L, 'MAXIMUM', M_(N, L, 'MULTIPLY', on, mixf(N, L, seam, 0.85, 1.3)), M_(N, L, 'MULTIPLY', wkp, 2.2)), b.inputs['Emission Strength'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6; L.new(tn.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m
ROAD = plane('road', -T.ROAD_HW, T.ROAD_HW, 0.0, road_mat(), S_FAR, 120.0)

# ================================================================== ground beside the road: pavement -> under-the-grid glow -> void
def side_mat():
    m = D.materials.new('c_side'); N, L = nodes(m); b = N['Principled BSDF']; di, ro, no = tset('concrete_pavement')
    cg = ctrl(N); time = cg['time']; geo = N.new('ShaderNodeNewGeometry'); P_ = sep(N, L, geo.outputs['Position']); X, Y = P_[0], P_[1]
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.4, 0.4, 0.4); L.new(geo.outputs['Position'], mp.inputs['Vector'])
    td = tex(N, di); L.new(mp.outputs[0], td.inputs['Vector']); ax = M_(N, L, 'ABSOLUTE', X)
    walk = M_(N, L, 'LESS_THAN', ax, T.FRONT0)
    base = mixc(N, L, walk, (0.035, 0.034, 0.036), mixc(N, L, 1.0, td.outputs['Color'], (0.85, 0.83, 0.8), 'MULTIPLY'))
    ttip = M_(N, L, 'ADD', 107.6, M_(N, L, 'DIVIDE', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', Y, T.car_y(107.4) - 40.0)), 70.0))
    seg2 = M_(N, L, 'LESS_THAN', Y, T.Y_P2)
    arch = M_(N, L, 'MAXIMUM', tramp(N, L, time, ttip, 1.2), seg2)
    incol = M_(N, L, 'LESS_THAN', ax, 15.3)
    col = mixc(N, L, arch, base, mixc(N, L, incol, (0.004, 0.003, 0.008), (0.02, 0.0, 0.06)))
    L.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
    b.inputs['Emission Color'].default_value = (*UV, 1); L.new(M_(N, L, 'MULTIPLY', arch, mixf(N, L, incol, 0.03, 0.8)), b.inputs['Emission Strength'])
    return m
SIDE_M = side_mat()
for s_ in (-1, 1):
    plane(f'side_{s_}', min(T.ROAD_HW * s_, 300 * s_), max(T.ROAD_HW * s_, 300 * s_), 0.14, SIDE_M, T.Y_P1, 120.0)
    plane(f'side2_{s_}', min(T.ROAD_HW * s_, 300 * s_), max(T.ROAD_HW * s_, 300 * s_), 0.14, SIDE_M, S_FAR, T.Y_P2)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((T.ROAD_HW * s_, T.Y_P1, 0.0), (T.ROAD_HW * s_, 120.0, 0.0), (T.ROAD_HW * s_, 120.0, 0.14), (T.ROAD_HW * s_, T.Y_P1, 0.14))]; bm.faces.new(vs)
    me = D.meshes.new('curb'); bm.to_mesh(me); bm.free(); o = D.objects.new('curb', me); sc.collection.objects.link(o); me.materials.append(mat('c_curb', (0.32, 0.31, 0.30), 0.7))

VERSE_ONLY = []                                    # B's road is 8.8 m wide: until the engine callback the pavement comes in to +-4.4
for s_ in (-1, 1):
    VERSE_ONLY.append(plane(f'ext_{s_}', min(4.4 * s_, T.ROAD_HW * s_), max(4.4 * s_, T.ROAD_HW * s_), 0.14, SIDE_M, T.car_y(100.0), 120.0))
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((4.4 * s_, T.car_y(100.0), 0.0), (4.4 * s_, 120.0, 0.0), (4.4 * s_, 120.0, 0.14), (4.4 * s_, T.car_y(100.0), 0.14))]; bm.faces.new(vs)
    me = D.meshes.new('curbB'); bm.to_mesh(me); bm.free(); o = D.objects.new('curbB', me); sc.collection.objects.link(o); me.materials.append(mat('c_curbB', (0.5, 0.5, 0.48), 0.7)); VERSE_ONLY.append(o)
# ================================================================== the town = the explore grid's side columns, standing up
def unit_box(name, origin='front'):
    """unit box, local x 0..1 (outward from the street), y -0.5..0.5 (along), z 0..1 (up); front face = x 0"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    P = [(0, -.5, 0), (1, -.5, 0), (1, .5, 0), (0, .5, 0), (0, -.5, 1), (1, -.5, 1), (1, .5, 1), (0, .5, 1)]
    vs = [bm.verts.new(p) for p in P]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        face = bm.faces.new([vs[i] for i in f])
        for lp in face.loops: co = lp.vert.co; lp[uvl].uv = (0.5 - co.y, co.z)
    bm.normal_update()
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return me
WALLS = ['brick_wall_001', 'painted_plaster_wall', 'blue_plaster_wall', 'concrete_wall_006']
def building_mat():
    m = D.materials.new('c_bld'); N, L = nodes(m); b = N['Principled BSDF']
    cg = ctrl(N); time = cg['time']
    tc = N.new('ShaderNodeTexCoord'); O = sep(N, L, tc.outputs['Object']); NO = sep(N, L, tc.outputs['Normal'])
    lx, ly, lz = O[0], O[1], O[2]
    front = M_(N, L, 'LESS_THAN', NO[0], -0.5)
    geo = N.new('ShaderNodeNewGeometry'); P_ = sep(N, L, geo.outputs['Position']); Y, Z = P_[1], P_[2]
    along = M_(N, L, 'ADD', Y, 5000.0)
    wc = comb(N, L, M_(N, L, 'DIVIDE', along, 3.0), M_(N, L, 'DIVIDE', Z, 3.0))
    var = attr(N, 'var'); wall = None
    for i, w in enumerate(WALLS):
        di = tset(w)[0]; t_ = tex(N, di); L.new(wc, t_.inputs['Vector'])
        c_ = mixc(N, L, 1.0, t_.outputs['Color'], (0.92, 0.88, 0.84), 'MULTIPLY')
        wall = c_ if wall is None else mixc(N, L, M_(N, L, 'COMPARE', var, float(i), 0.5) if False else M_(N, L, 'LESS_THAN', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', var, float(i))), 0.5), wall, c_)
    hgt = attr(N, 'h0')
    bx = M_(N, L, 'MODULO', along, 3.0); fz = M_(N, L, 'MODULO', M_(N, L, 'SUBTRACT', Z, 4.75), 3.4)
    win = M_(N, L, 'MULTIPLY', M_(N, L, 'LESS_THAN', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', bx, 1.5)), 0.72), M_(N, L, 'LESS_THAN', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', fz, 1.55)), 0.95))
    win = M_(N, L, 'MULTIPLY', win, M_(N, L, 'MULTIPLY', M_(N, L, 'GREATER_THAN', Z, 4.75), M_(N, L, 'LESS_THAN', Z, M_(N, L, 'SUBTRACT', hgt, 0.9))))
    gfl = M_(N, L, 'LESS_THAN', Z, 4.45); cornice = M_(N, L, 'GREATER_THAN', Z, M_(N, L, 'SUBTRACT', hgt, 0.55))
    fac = mixc(N, L, M_(N, L, 'ADD', gfl, cornice, clamp=True), wall, (0.03, 0.03, 0.035))
    fac = mixc(N, L, win, fac, (0.012, 0.014, 0.02))
    tuv = attr(N, 'tuv'); uvm = M_(N, L, 'MULTIPLY', tramp(N, L, time, tuv, 0.7), win)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    glass_em = M_(N, L, 'MULTIPLY', uvm, M_(N, L, 'ADD', 0.06, M_(N, L, 'MULTIPLY', lw.outputs['Fresnel'], 0.9)))
    # the post on the facade (pixel diffusion), standing then flat orientation
    tpost = attr(N, 'tpost'); tflat = attr(N, 'tflat'); side = attr(N, 'side'); tall = attr(N, 'tall'); post = attr(N, 'post'); post2 = attr(N, 'post2')
    pmask = M_(N, L, 'MULTIPLY', pixel_mask(N, L, tramp(N, L, time, tpost, 0.8), comb(N, L, ly, lz), 18), front)
    fmask = pixel_mask(N, L, tramp(N, L, time, tflat, 0.6), comb(N, L, M_(N, L, 'ADD', ly, 3.1), lz), 14)
    us = M_(N, L, 'SUBTRACT', 0.5, ly); vs_ = lz
    uf = M_(N, L, 'ADD', 0.5, M_(N, L, 'MULTIPLY', side, M_(N, L, 'SUBTRACT', 0.5, lz))); vf = M_(N, L, 'SUBTRACT', 0.5, M_(N, L, 'MULTIPLY', side, ly))
    def atl(fname, cols, rows, idx, u, v):
        cell = M_(N, L, 'MODULO', idx, float(cols * rows)); cx = M_(N, L, 'MODULO', cell, float(cols)); cy = M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', cell, float(cols)))
        uu = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', cx, M_(N, L, 'MINIMUM', M_(N, L, 'MAXIMUM', u, 0.002), 0.998)), float(cols))
        vv = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', M_(N, L, 'SUBTRACT', float(rows - 1), cy), M_(N, L, 'MINIMUM', M_(N, L, 'MAXIMUM', v, 0.002), 0.998)), float(rows))
        t_ = tex(N, os.path.join(TEX, fname), ext='EXTEND'); L.new(comb(N, L, uu, vv), t_.inputs['Vector']); return t_.outputs['Color']
    stand = mixc(N, L, tall, atl('atlas_sq.png', 4, 4, post, us, vs_), atl('atlas_wide.png', 2, 4, post, us, vs_))
    flat = mixc(N, L, tall, atl('atlas_sq.png', 4, 4, post2, uf, vf), atl('atlas_tall.png', 4, 2, post, uf, vf))
    flat = duo(N, L, flat, bleed_fac(N, L, time, Y, comb(N, L, uf, vf), 12))
    pc = mixc(N, L, fmask, stand, flat)
    # bezel: a thin dark edge on the post (the explore grid's look)
    edge = M_(N, L, 'ADD', M_(N, L, 'GREATER_THAN', M_(N, L, 'ABSOLUTE', ly), 0.493), M_(N, L, 'ADD', M_(N, L, 'LESS_THAN', lz, 0.007), M_(N, L, 'GREATER_THAN', lz, 0.993)), clamp=True)
    pc = mixc(N, L, edge, pc, (0.0, 0.0, 0.0))
    nonfront = M_(N, L, 'SUBTRACT', 1.0, front)
    base = mixc(N, L, nonfront, fac, (0.05, 0.05, 0.055))
    col = mixc(N, L, pmask, base, pc)
    L.new(col, b.inputs['Base Color'])
    L.new(mixf(N, L, pmask, mixf(N, L, win, 0.8, 0.04), 0.3), b.inputs['Roughness'])
    emc = mixc(N, L, pmask, UV, pc); L.new(emc, b.inputs['Emission Color'])
    L.new(mixf(N, L, pmask, M_(N, L, 'MULTIPLY', glass_em, front), 1.05), b.inputs['Emission Strength'])
    return m
BMAT = building_mat(); BOX = unit_box('c_box'); BOX.materials.append(BMAT)

def front_glass_mat():
    """storefront glass: dim interior -> the dwell post (pixel diffusion) -> transparent as the facade turns into a post. Paint shop variant."""
    m = D.materials.new('c_store'); N, L = nodes(m); b = N['Principled BSDF']; cg = ctrl(N); time = cg['time']
    uvn = N.new('ShaderNodeUVMap'); UVs = sep(N, L, uvn.outputs['UV'])
    kind = attr(N, 'kind'); tuv = attr(N, 'tuv'); tdw = attr(N, 'tdw'); tpost = attr(N, 'tpost')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; L.new(uvn.outputs['UV'], nz.inputs['Vector'])
    interior = mixc(N, L, nz.outputs['Fac'], (0.05, 0.035, 0.025), (0.32, 0.22, 0.13))
    pw = tex(N, os.path.join(TEX, 'paint_window.png'), ext='EXTEND'); L.new(uvn.outputs['UV'], pw.inputs['Vector'])
    # the purple swatch spreads (87.0): a growing disc from its centre with a ragged edge
    dx = M_(N, L, 'SUBTRACT', UVs[0], 0.79); dy = M_(N, L, 'MULTIPLY', M_(N, L, 'SUBTRACT', UVs[1], 0.5), 0.69)
    r = M_(N, L, 'SQRT', M_(N, L, 'ADD', M_(N, L, 'MULTIPLY', dx, dx), M_(N, L, 'MULTIPLY', dy, dy)))
    rr = M_(N, L, 'MULTIPLY', tramp(N, L, time, 87.0, 0.9), 1.35)
    spread = M_(N, L, 'LESS_THAN', M_(N, L, 'ADD', r, M_(N, L, 'MULTIPLY', nz.outputs['Fac'], 0.12)), rr)
    pcol = mixc(N, L, spread, pw.outputs['Color'], (0.22, 0.03, 0.75))
    isp = M_(N, L, 'GREATER_THAN', kind, 0.5)
    base = mixc(N, L, isp, interior, pcol)
    dwt = tex(N, os.path.join(TEX, 'dwell_wide.png'), ext='EXTEND'); L.new(uvn.outputs['UV'], dwt.inputs['Vector'])
    dm = pixel_mask(N, L, tramp(N, L, time, tdw, 0.55), uvn.outputs['UV'], 16)
    col = mixc(N, L, dm, base, dwt.outputs['Color'])
    em_s = mixf(N, L, dm, mixf(N, L, isp, 0.5, mixf(N, L, spread, 0.55, 2.2)), 1.15)
    L.new(col, b.inputs['Base Color']); L.new(col, b.inputs['Emission Color'])
    uvm = tramp(N, L, time, tuv, 0.7)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.4
    tint = M_(N, L, 'MULTIPLY', M_(N, L, 'MULTIPLY', uvm, M_(N, L, 'SUBTRACT', 1.0, dm)), lw.outputs['Fresnel'])
    L.new(M_(N, L, 'ADD', em_s, 0.0), b.inputs['Emission Strength'])
    # the wake: the glass picks up the violet as a reflection (coat tint), not as paint
    if 'Coat Tint' in b.inputs:
        L.new(mixc(N, L, uvm, (1, 1, 1), (0.55, 0.25, 1.0)), b.inputs['Coat Tint']); b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.02
    b.inputs['Roughness'].default_value = 0.08
    al = M_(N, L, 'SUBTRACT', 1.0, pixel_mask(N, L, tramp(N, L, time, tpost, 0.8), uvn.outputs['UV'], 18))
    al = M_(N, L, 'MULTIPLY', al, pixel_mask(N, L, tramp(N, L, time, attr(N, 'tin'), 0.6), uvn.outputs['UV'], 18))      # V3: the paint-shop window diffuses onto B's facade at the start
    L.new(al, b.inputs['Alpha'])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m
SMAT = front_glass_mat()

# ---- the grid layout -> buildings
NROWS = int((T.Y_GRID0 - T.Y_P1) / T.P)
def ttip_y(y): return 107.4 + abs(y - (T.car_y(107.4) - 40.0)) / 70.0
def tsnap_y(y): return 104.9 + abs(y - (T.car_y(104.9) - 30.0)) / 120.0
def tpost_y(y): return 102.6 + abs(y - (T.car_y(102.6) - 20.0)) / 160.0
def tdw_y(y): return T.C['respond'] + 0.06 + abs(y - T.Y_PAUSE) / 250.0
def tpass(y):                                      # when the car passes y
    lo, hi = T.T0 - 0.5, T.T1
    if T.car_y(hi) > y: return 1e4
    if T.car_y(lo) < y: return T.T0 + 0.2 + (y - T.car_y(lo)) / 200.0      # behind the opening: the wake is already there
    for _ in range(40):
        mid = (lo + hi) / 2
        if T.car_y(mid) > y: lo = mid
        else: hi = mid
    return (lo + hi) / 2
def tuv_y(y):
    yl = T.car_y(T.C['spark'])
    if yl - 200 < y < yl - 8: t = T.C['spark'] + (yl - 8 - y) / 240.0
    else: t = tpass(y) + 0.25
    return min(t, T.C['respond'] + abs(y - T.Y_PAUSE) / 250.0)
BOARD_AT = {   # name: (side, y)
    'bb1': (-1, T.car_y(83.4) - 26.0), 'bb2': (1, T.car_y(85.1) - 24.0), 'bb3': (1, T.car_y(89.3) - 40.0), 'bb4': (-1, T.car_y(89.3) - 70.0),
    'bb5': (1, T.Y_PAUSE - 30.0), 'bb6': (-1, T.Y_PAUSE - 62.0), 'bb7': (1, T.Y_PAUSE - 100.0)}
Y_PAINT = T.Y_PAINT
BLDS = []; STORES = []
for side in (1, -1):                               # +1 = left column (+x), -1 = right column (-x)
    tiles = []
    for bk in range(0, NROWS // 2):
        tallc = (1 if bk % 3 == 0 else -1 if bk % 3 == 1 else 0)
        if tallc == side: tiles.append((2 * bk, 2))
        else: tiles += [(2 * bk, 1), (2 * bk + 1, 1)]
    bounds = []
    for (r0, n) in tiles: bounds.append((T.row_y(r0) + T.TILE / 2 + T.GAP / 2, T.row_y(r0 + n - 1) - T.TILE / 2 - T.GAP / 2))
    jit = [0.0] + [random.uniform(-2.4, 2.4) for _ in range(len(tiles) - 1)] + [0.0]
    for i, ((r0, n), (ya, yb)) in enumerate(zip(tiles, bounds)):
        y0a, y0b = ya + jit[i], yb + jit[i + 1]
        alley = random.random() < 0.12
        if alley: y0b += 1.4
        c0 = (y0a + y0b) / 2; w0 = (y0a - y0b); c1 = T.row_y(r0) if n == 1 else (T.row_y(r0) + T.row_y(r0 + 1)) / 2; w1 = n * T.TILE + (n - 1) * T.GAP
        h0 = random.uniform(9.0, 17.5)
        for bn, (bs, by) in BOARD_AT.items():
            if bs == side and y0b <= by <= y0a: h0 = max(h0, 14.5)
        o = D.objects.new(f'bld_{side}_{i}', BOX); sc.collection.objects.link(o); o.rotation_mode = 'XYZ'
        o['var'] = float(random.randrange(4)); o['h0'] = h0; o['side'] = float(side); o['tall'] = float(n == 2)
        o['post'] = float(random.randrange(16 if n == 1 else 8)); o['post2'] = float(random.randrange(16))
        o['tuv'] = tuv_y(c0); o['tpost'] = tpost_y(c0); o['tsnap'] = tsnap_y(c0); o['ttip'] = ttip_y(c0); o['tflat'] = ttip_y(c0) + 0.95
        BLDS.append(dict(o=o, side=side, c0=c0, w0=w0, c1=c1, w1=w1, h0=h0, d0=random.uniform(12, 16)))
        # storefronts (dims fixed at build; they fade out as the post takes the facade)
        nst = 1 if w0 < 8 else 2
        for k in range(nst):
            sw = min(4.6, w0 / nst - 1.2); sy = c0 + (0 if nst == 1 else (k - 0.5) * w0 / 2)
            kind = 0.0
            if side == -1 and abs(sy - Y_PAINT) < 4.2 + sw / 2 + 0.6: continue      # room for the paint shop's double-height window
            bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); hh = 3.15
            vs = [bm.verts.new(p) for p in ((0, sw / 2, 0), (0, -sw / 2, 0), (0, -sw / 2, hh), (0, sw / 2, hh))]; f = bm.faces.new(vs)
            for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
            me = D.meshes.new('store'); bm.to_mesh(me); bm.free(); so = D.objects.new(f'store_{side}_{i}_{k}', me); sc.collection.objects.link(so); me.materials.append(SMAT)
            if side == -1: so.rotation_euler = (0, 0, math.pi)
            so.location = (side * (T.FRONT0 - 0.04), sy, 0.62)
            if side == 1: so.rotation_euler = (0, 0, 0)
            so['kind'] = kind; so['tuv'] = tuv_y(sy) if not kind else min(tuv_y(sy), 87.4); so['tdw'] = tdw_y(sy); so['tpost'] = tpost_y(c0)
            STORES.append((so, tpost_y(c0)))
bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); sw, hh = 8.0, 5.5
vs = [bm.verts.new(p) for p in ((0, sw / 2, 0), (0, -sw / 2, 0), (0, -sw / 2, hh), (0, sw / 2, hh))]; f = bm.faces.new(vs)
for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
me = D.meshes.new('paintshop'); bm.to_mesh(me); bm.free(); so = D.objects.new('store_paint', me); sc.collection.objects.link(so); me.materials.append(SMAT)
so.rotation_euler = (0, 0, math.pi); so.location = (-(T.FRONT0 - 0.06), Y_PAINT, 0.5)
so['kind'] = 1.0; so['tin'] = T.T0 + 0.1; so['tuv'] = 87.4; so['tdw'] = tdw_y(Y_PAINT); so['tpost'] = tpost_y(Y_PAINT); STORES.append((so, tpost_y(Y_PAINT)))
print('buildings', len(BLDS), 'storefronts', len(STORES), 'rows', NROWS)

# background blocks (skyline depth behind the street walls; they sink as the town tidies up)
BG = []
for side in (1, -1):
    y = 80.0
    while y > T.Y_P1:
        w = random.uniform(12, 30); h = random.uniform(14, 40); x = side * random.uniform(30, 70)
        o = D.objects.new('bg', BOX); sc.collection.objects.link(o); o.rotation_mode = 'XYZ'
        o['var'] = float(random.randrange(4)); o['h0'] = h; o['side'] = float(side); o['tall'] = 0.0; o['post'] = 0.0; o['post2'] = 0.0
        o['tuv'] = tuv_y(y); o['tpost'] = 1e4; o['tflat'] = 1e4
        o.location = (x, y - w / 2, 0.14); o.rotation_euler = (0, 0, 0 if side > 0 else math.pi); o.scale = (random.uniform(14, 24), w, h)
        BG.append((o, h, 103.8 + abs(y - T.car_y(104.0)) / 150.0)); y -= w + random.uniform(2, 10)

# ================================================================== trivision billboards
def board_mats(name, faces):
    ms = []
    for fk in faces:
        m = D.materials.new(f'bd_{name}_{fk}'); N, L = nodes(m); b = N['Principled BSDF']; t_ = tex(N, os.path.join(TEX, fk + '.png'), ext='EXTEND')
        L.new(t_.outputs['Color'], b.inputs['Base Color']); L.new(t_.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.9; b.inputs['Roughness'].default_value = 0.35
        ms.append(m)
    return ms
NS = 12
def slat_mesh(i, n, sw, h):
    r = sw / math.sqrt(3); bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    ang = [math.radians(180 + 120 * k) for k in range(3)]
    for k, th in enumerate(ang):
        a0, a1 = th - math.radians(60), th + math.radians(60)        # viewer's left edge, right edge
        p0 = (r * math.cos(a0) * 1.0, r * math.sin(a0), 0); p1 = (r * math.cos(a1), r * math.sin(a1), 0)
        vs = [bm.verts.new((p0[0], p0[1], 0)), bm.verts.new((p1[0], p1[1], 0)), bm.verts.new((p1[0], p1[1], h)), bm.verts.new((p0[0], p0[1], h))]
        f = bm.faces.new(vs); f.material_index = k
        for lp, uv in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))): lp[uvl].uv = uv
    bm.normal_update()
    for f in bm.faces:
        cx = sum(v.co.x for v in f.verts) / 4; cy = sum(v.co.y for v in f.verts) / 4
        if f.normal.x * cx + f.normal.y * cy < 0: f.normal_flip()
    me = D.meshes.new('slat'); bm.to_mesh(me); bm.free(); return me
BOARDS = []
frame_m = mat('c_board_frame', (0.02, 0.02, 0.022), 0.4, 0.5)
def make_board(name, faces, loc, yaw, w, h, flips, retract):
    ms = board_mats(name, faces); piv = empty('BD_' + name, Vector(loc)); piv.rotation_euler = (0, 0, yaw); sw = w / NS; slats = []
    for i in range(NS):
        me = slat_mesh(i, NS, sw, h)
        for m_ in ms: me.materials.append(m_)
        o = D.objects.new(f'slat_{name}_{i}', me); sc.collection.objects.link(o); o.parent = piv; o.location = (0, (NS / 2 - i - 0.5) * sw, 0); slats.append(o)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, verts=bm.verts, vec=(0.3, w + 0.35, h + 0.35)); bmesh.ops.translate(bm, verts=bm.verts, vec=(0.22, 0, h / 2))
    me = D.meshes.new('bframe'); bm.to_mesh(me); bm.free(); fo = D.objects.new('bframe_' + name, me); sc.collection.objects.link(fo); fo.parent = piv; me.materials.append(frame_m)
    BOARDS.append(dict(piv=piv, slats=slats, flips=flips, retract=retract, frame=fo)); return piv
BOARD_RISE = {}
FX = T.FRONT0 - 0.45
for bn, (side, by) in BOARD_AT.items():
    tf = {'bb1': 83.4, 'bb2': 85.1}.get(bn, T.C['spark'] + max(0.0, T.car_y(T.C['spark']) - 8 - by) / 240.0)
    w_, h_ = {'bb1': (7.0, 8.75), 'bb2': (7.0, 8.75)}.get(bn, (6.0, 7.5)); a_ = math.radians(40.0) if bn in ('bb1', 'bb2', 'bb3') else 0.0
    loc = (side * (FX if not a_ else T.FRONT0 - 0.3 - (w_ / 2) * math.sin(a_)), by, 4.0 if a_ else 4.9); yaw = (0.0 if side > 0 else math.pi) + (-a_ if side > 0 else a_)
    if bn in ('bb1', 'bb2'): loc = (loc[0] - side * 0.4, loc[1], loc[2])          # V3: B's facades stand at 8.6
    make_board(bn, (bn + '_a', bn + '_b', 'dwell'), loc, yaw, w_, h_, [tf, tdw_y(by)], tpost_y(by) - 0.1)
    BOARDS[-1]['rise'] = T.T0 + 0.05 if bn in ('bb1', 'bb2') else (T.T0 + 0.05 + max(0.0, -115.0 - by) / 900.0)
# the pause board: freestanding on the right sidewalk, angled to the oncoming street; legs
pv = make_board('pause', ('dwell', 'dwell', 'dwell'), (-7.3, T.Y_PAUSE, 0.75), math.pi + math.radians(28), 4.0, 5.0, [], tpost_y(T.Y_PAUSE) - 0.1)
for k in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, verts=bm.verts, vec=(0.12, 0.12, 0.6)); bmesh.ops.translate(bm, verts=bm.verts, vec=(0.22, k * 1.5, -0.475))
    me = D.meshes.new('leg'); bm.to_mesh(me); bm.free(); lo_ = D.objects.new('leg', me); sc.collection.objects.link(lo_); lo_.parent = pv; me.materials.append(frame_m)

# ================================================================== CC0 street props (sidewalks), they sink when the town tidies into the grid
PROPS = []
def load_gltf(name):
    d = os.path.join(PH, 'models', name); f = [x for x in os.listdir(d) if x.endswith('.gltf')][0]
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(d, f)); new = [o for o in D.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    for o in new:
        if o.type != 'MESH': o.select_set(False)
    if len(meshes) > 1:
        for o in meshes: o.select_set(True)
        C.view_layer.objects.active = meshes[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.join()
    ob = C.view_layer.objects.active if len(meshes) > 1 else meshes[0]
    keep = ob.name
    for o in list(D.objects):
        try:
            if o.name != keep and o in new: D.objects.remove(o, do_unlink=True)
        except ReferenceError: pass
    ob.parent = None; bpy.ops.object.select_all(action='DESELECT'); ob.location = (0, 0, -100); return ob
def tprop(y): return 104.6 + abs(y - (T.car_y(104.9) - 30.0)) / 150.0
Y_NEW = T.car_y(98.0); YB0 = T.car_y(82.71)
if MODE in ('main', 'posts'):
    spec = [('street_lamp_01', 26.0, 0.0, 5.6, math.pi / 2), ('tree_small_02', 26.0, 13.0, 6.4, 0.0), ('fire_hydrant', 71.0, 5.0, 5.45, 0.0),
            ('metal_trash_can', 53.0, 20.0, 5.5, 0.0), ('modular_street_seating', 83.0, 40.0, 8.2, math.pi / 2), ('utility_box_01', 97.0, 61.0, 8.4, math.pi / 2),
            ('planter_box_03', 61.0, 31.0, 8.3, 0.0)]
    for name, step, off, ax, yaw in spec:
        try: src = load_gltf(name)
        except Exception as ex: print('prop fail', name, ex); continue
        for side in (1, -1):
            isb = name in ('tree_small_02', 'street_lamp_01')
            if isb:                                   # as in B's town up to where the engine callback hides the change: trees every 14 m at 6.2, lamps every 28 m at 4.75
                first, stb, axb = ((0.25 if side < 0 else 7.25), 14.0, 6.2) if name.startswith('tree') else ((11.25 if side < 0 else 18.25), 28.0, 4.75)
                n_ = -8
                while YB0 - (first + stb * n_) > Y_NEW:
                    y = YB0 - (first + stb * n_); n_ += 1
                    clear = any(bs == side and -5.0 < y - by < 9.0 for bn, (bs, by) in BOARD_AT.items() if bn in ('bb1', 'bb2', 'bb3'))
                    if y > 112 or clear or (side < 0 and (-4.0 < y - T.Y_PAUSE < 14.0 or abs(y - Y_PAINT) < 7.0)): continue      # V3: nothing between the car and the pause board
                    o = src.copy(); sc.collection.objects.link(o); o.location = (side * axb, y, 0.14); o.rotation_euler = (0, 0, yaw + (0 if side > 0 else math.pi))
                    PROPS.append((o, tprop(y)))
            y = 70.0 - off - (step / 2 if side < 0 else 0)
            while y > T.car_y(112.0) - 120:
                if isb and y > Y_NEW: y -= step; continue
                if not (-4.0 < y - T.Y_PAUSE < 14.0 and side < 0):
                    o = src.copy(); sc.collection.objects.link(o); o.location = (side * ax, y, 0.14); o.rotation_euler = (0, 0, yaw + (0 if side > 0 else math.pi))
                    PROPS.append((o, tprop(y)))
                y -= step
        src.hide_render = True
print('props', len(PROPS))

# ================================================================== V3: the hand-over from B is the SAME street (no background dissolve)
# B's town (animatic2/work/B/wB.py, dumped by dump_btown.py into data/btown.json) is rebuilt here exactly, in this segment's coordinates
# (x - 3.8: road centres meet; y + B's car distance at 82.70: the car at y 0). Everything this segment adds that the camera could see at f2481
# arrives with a visible move: from 82.75 the street beyond Y_SW rebuilds itself (B's far blocks sink, this segment's rise, far first), and the
# two cue boards rise out of the pavement; the paint-shop window is pixel-diffused onto B's facade. B's town is hidden after 101 s.
import json
BT = json.load(open(os.path.join(BASE, 'data', 'btown.json')))   # Phase 3: data read from V3's C folder (--base)
SB = BT['car_2480'][1] - BT['v_8271'] / FPS * 1.0 if False else -(BT['car_2480'][1] - BT['v_8271'] * (T.T0 - 2480 / FPS))   # B's car distance at 82.70
DXB = -3.8; Y_SW = -115.0; T_REB = T.T0 + 0.05
def to_c(M):
    M = Matrix(M); M = Matrix.Translation(Vector((DXB, SB, 0.0))) @ M; return M
def t_rebuild(y): return T_REB + max(0.0, (Y_SW - y)) / 900.0             # far first would need the far end known; nearer the boundary first, 0.0-0.4 s
def bfac_mat(name):
    m = D.materials.new('C' + name); N, L = nodes(m); b = N['Principled BSDF']; tn = name.replace('B_fac_', '')
    cg = ctrl(N); di = tset(tn)[0]
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.33, 0.33, 0.33); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    d = tex(N, di); d.projection = 'BOX'; d.projection_blend = 0.2; L.new(mp.outputs['Vector'], d.inputs['Vector'])
    geo = N.new('ShaderNodeNewGeometry'); P_ = sep(N, L, geo.outputs['Position']); X, Y, Z = P_[0], P_[1], P_[2]
    gx = M_(N, L, 'LESS_THAN', M_(N, L, 'MODULO', M_(N, L, 'ADD', M_(N, L, 'SUBTRACT', Y, SB), 10000.0), 3.6), 1.7); gz = M_(N, L, 'LESS_THAN', M_(N, L, 'MODULO', M_(N, L, 'SUBTRACT', Z, 1.0), 3.4), 1.9)
    upper = M_(N, L, 'GREATER_THAN', Z, 4.2); ground = M_(N, L, 'LESS_THAN', Z, 3.4); shop = M_(N, L, 'MULTIPLY', ground, M_(N, L, 'GREATER_THAN', Z, 0.5))
    win = M_(N, L, 'ADD', M_(N, L, 'MULTIPLY', M_(N, L, 'MULTIPLY', gx, gz), upper), shop, clamp=True)
    dd = M_(N, L, 'SUBTRACT', Y, cg['cary'])                                                          # B's wake on the shop glass behind the car
    wk = M_(N, L, 'MULTIPLY', M_(N, L, 'MULTIPLY', M_(N, L, 'GREATER_THAN', dd, 2.5), M_(N, L, 'LESS_THAN', dd, 420.0)), M_(N, L, 'MINIMUM', M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', dd, 2.5), 6.0), 1.0))
    wk = M_(N, L, 'MULTIPLY', wk, M_(N, L, 'LESS_THAN', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', X, T.LANE)), M_(N, L, 'MULTIPLY_ADD', dd, 0.3, 12.0)))
    glass = mixc(N, L, M_(N, L, 'MULTIPLY', wk, shop), (0.02, 0.025, 0.03), (0.06, 0.012, 0.20))
    L.new(mixc(N, L, win, d.outputs['Color'], glass), b.inputs['Base Color'])
    L.new(M_(N, L, 'MULTIPLY_ADD', win, -0.78, 0.85), b.inputs['Roughness'])
    b.inputs['Emission Color'].default_value = (*UV, 1); L.new(M_(N, L, 'MULTIPLY', M_(N, L, 'MULTIPLY', wk, shop), 0.9), b.inputs['Emission Strength'])
    return m
def bbox_mesh():
    bm = bmesh.new(); P = [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0), (-.5, -.5, 1), (.5, -.5, 1), (.5, .5, 1), (-.5, .5, 1)]
    vs = [bm.verts.new(p) for p in P]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([vs[i] for i in f])
    me = D.meshes.new('cb_box'); bm.to_mesh(me); bm.free(); return me
BFM = {}; BTOWN = []                                  # (object, z0, height, t_sink or None)
BCAP = mat('C_B_cornice', (0.55, 0.52, 0.48), 0.7)
BGL = {}
if MODE == 'main':
    for nm, key in (('tree_small_02', 'ASSET_tree'), ('street_lamp_01', 'ASSET_lamp'), ('fire_hydrant', 'ASSET_hydrant')):
        try: g = load_gltf(nm); g.hide_render = True; BGL[key] = g
        except Exception as ex: print('btown gltf fail', nm, ex)
    for e in BT['objs']:
        M = to_c(e['M']); y = M.translation.y
        if e['type'] == 'MESH' and e['name'].split('.')[0] in ('bldg', 'cornice'):
            mn = e['mats'][0]
            o = D.objects.new('btown_' + e['name'], bbox_mesh()); sc.collection.objects.link(o)
            o.data.materials.append(BCAP if mn == 'B_cornice' else BFM.setdefault(mn, bfac_mat(mn)))
            o.matrix_world = M; h = o.scale.z
        elif e['type'] == 'EMPTY' and e.get('inst') in BGL:
            src = BGL[e['inst']]; o = src.copy(); sc.collection.objects.link(o); o.hide_render = False
            _l, rq, rs = src.matrix_world.decompose(); o.matrix_world = M @ Matrix.LocRotScale(Vector((0, 0, 0)), rq, rs); h = 8.0
        else: continue
        BTOWN.append((o, o.location.z, h, t_rebuild(y) if y < Y_SW else None))
    # this segment's own street in B's stretch goes (B's street is there instead); beyond Y_SW it rises in
    keep = []
    for B_ in BLDS:
        if B_['c0'] > Y_SW: D.objects.remove(B_['o'], do_unlink=True)
        else: B_['rise'] = t_rebuild(B_['c0']); keep.append(B_)
    BLDS[:] = keep
    ST2 = []
    for so, tpo in STORES:
        if so.name == 'store_paint': so.location.x = -(8.6 - 0.06); ST2.append((so, tpo)); continue
        if so.location.y > Y_SW: D.objects.remove(so, do_unlink=True)
        else: so['rise'] = t_rebuild(so.location.y); ST2.append((so, tpo))
    STORES[:] = ST2
    BG2 = []
    for o, h, tb in BG:
        if o.location.y > Y_SW: D.objects.remove(o, do_unlink=True)
        else: o['rise'] = t_rebuild(o.location.y); BG2.append((o, h, tb))
    BG[:] = BG2
    PR2 = []
    for o, tpr in PROPS:
        if o.location.y > Y_SW: D.objects.remove(o, do_unlink=True)
        else: o['rise'] = t_rebuild(o.location.y); PR2.append((o, tpr))
    PROPS[:] = PR2
    print('btown', len(BTOWN), 'SB', round(SB, 2), 'kept C buildings', len(BLDS))
def rise_k(o, t):                                     # 0 = still under the ground, 1 = in place
    r = o.get('rise') if hasattr(o, 'get') else None
    return 1.0 if r is None else T.ease_io((t - r) / 0.5)

# ================================================================== chorus 2: the feed architecture (individual tiles near the action)
def tile_mat():
    m = D.materials.new('c_tile'); N, L = nodes(m); b = N['Principled BSDF']; cg = ctrl(N)
    tc = N.new('ShaderNodeTexCoord'); O = sep(N, L, tc.outputs['Object']); NO = sep(N, L, tc.outputs['Normal'])
    u = M_(N, L, 'ADD', O[0], 0.5); v = M_(N, L, 'ADD', O[1], 0.5); front = M_(N, L, 'GREATER_THAN', NO[2], 0.5)
    post = attr(N, 'post'); tall = attr(N, 'tall')
    def atl(fname, cols, rows, idx):
        cell = M_(N, L, 'MODULO', idx, float(cols * rows)); cx = M_(N, L, 'MODULO', cell, float(cols)); cy = M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', cell, float(cols)))
        uu = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', cx, M_(N, L, 'MINIMUM', M_(N, L, 'MAXIMUM', u, 0.002), 0.998)), float(cols)); vv = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', M_(N, L, 'SUBTRACT', float(rows - 1), cy), M_(N, L, 'MINIMUM', M_(N, L, 'MAXIMUM', v, 0.002), 0.998)), float(rows))
        t_ = tex(N, os.path.join(TEX, fname), ext='EXTEND'); L.new(comb(N, L, uu, vv), t_.inputs['Vector']); return t_.outputs['Color']
    pc = mixc(N, L, tall, atl('atlas_sq.png', 4, 4, post), atl('atlas_tall.png', 4, 2, post))
    geo = N.new('ShaderNodeNewGeometry'); Yw = sep(N, L, geo.outputs['Position'])[1]
    pc = lock_mix(N, L, duo(N, L, pc, bleed_fac(N, L, cg['time'], Yw, comb(N, L, u, v), 12)), cg['time'], uv=comb(N, L, u, v))
    edge = M_(N, L, 'ADD', M_(N, L, 'ADD', M_(N, L, 'LESS_THAN', u, 0.008), M_(N, L, 'GREATER_THAN', u, 0.992)), M_(N, L, 'ADD', M_(N, L, 'LESS_THAN', v, 0.006), M_(N, L, 'GREATER_THAN', v, 0.994)), clamp=True)
    pc = mixc(N, L, edge, pc, (0, 0, 0))
    # ignition: a wall block flares when its cylinder fires (attr cyl = its place in the 720-degree cycle, -1 = not a piston)
    cyl = attr(N, 'cyl'); ph = M_(N, L, 'FRACT', M_(N, L, 'SUBTRACT', cg['crank'], cyl))
    flash = M_(N, L, 'MULTIPLY', M_(N, L, 'POWER', M_(N, L, 'SUBTRACT', 1.0, ph), 9.0), M_(N, L, 'MULTIPLY', cg['eng'], M_(N, L, 'GREATER_THAN', cyl, -0.5)))
    pc = mixc(N, L, M_(N, L, 'MULTIPLY', flash, 0.6), pc, (0.80, 0.55, 1.0))
    col = mixc(N, L, front, (0.01, 0.008, 0.016), pc)
    L.new(col, b.inputs['Base Color']); L.new(col, b.inputs['Emission Color']); L.new(M_(N, L, 'MULTIPLY', front, M_(N, L, 'ADD', 1.15, M_(N, L, 'MULTIPLY', flash, 3.2))), b.inputs['Emission Strength']); b.inputs['Roughness'].default_value = 0.25
    return m
TMAT = tile_mat()
def tile_mesh():
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, verts=bm.verts, vec=(1.0, 1.0, 0.03)); me = D.meshes.new('c_tile'); bm.to_mesh(me); bm.free(); me.materials.append(TMAT); return me
TME = tile_mesh(); TME_T = tile_mesh()
def rotm(x, y, z): return Matrix((x, y, z)).transposed()
R_FLOOR = rotm((-1, 0, 0), (0, -1, 0), (0, 0, 1))
R_WALL_R = rotm((0, 1, 0), (0, 0, 1), (1, 0, 0))       # right wall (x<0) facing +x
R_WALL_L = rotm((0, -1, 0), (0, 0, 1), (-1, 0, 0))     # left wall (x>0) facing -x
R_END = rotm((-1, 0, 0), (0, 0, 1), (0, 1, 0))         # facing +y (seen by the camera coming down the road)
R_START = rotm((1, 0, 0), (0, 0, 1), (0, -1, 0))       # facing -y
ARCH = []   # dict(o, kind, base_loc, base_rot(Matrix3), w, h, row/stack info)
def add_tile(kind, loc, R, w, h, tall=False, seg=1, k=0, **kw):
    o = D.objects.new('tile', TME); sc.collection.objects.link(o); o['post'] = float(random.randrange(8 if tall else 16)); o['tall'] = float(tall); o['cyl'] = -1.0
    o.rotation_mode = 'QUATERNION'; o.location = loc; o.rotation_quaternion = R.to_quaternion(); o.scale = (w, h, 1.0)
    d = dict(o=o, kind=kind, loc=Vector(loc), q=R.to_quaternion(), w=w, h=h, seg=seg, k=k, up=('floor' if kind == 'floor' else 'z')); d.update(kw); ARCH.append(d); return o
WX = 15.30; NW = 4; WALL_H = NW * T.P; NWT = NW + 1
SEGS = [(1, T.car_y(115.2) + 70.0, T.Y_P1), (2, T.Y_P2, T.Y_END)]
for seg, ya, yb in SEGS:
    y = ya
    j = 0
    while y > yb + T.TILE / 2:
        for side, R in ((-1, R_WALL_R), (1, R_WALL_L)):
            for k in range(NWT):
                o_ = add_tile('wall', (side * WX, y, 0.0), R, T.TILE, T.TILE, seg=seg, k=k, side=side, j=(j // 2) % 3)
                o_['cyl'] = T.fire_phase((j // 2) % 3, side < 0)      # left bank = cylinders 1-2-3, right bank = 4-5-6
        if seg == 2:                                  # seg 2 floor side columns (seg 1's are the fallen town)
            pass
        y -= T.P; j += 1
# seg 2 floor side columns with the same tall pattern
y0 = T.Y_P2 - 0.5; r = 0
while y0 - 2 * T.P > T.Y_END:
    bk = r // 2; tallc = (1 if bk % 3 == 0 else -1 if bk % 3 == 1 else 0)
    for side in (1, -1):
        cx = side * T.P
        if r % 2 == 0 and tallc == side: add_tile('floor', (cx, y0 - (T.P + T.TILE) / 2, 0.18), R_FLOOR, T.TILE, 2 * T.TILE + T.GAP, tall=True, seg=2, side=side)
        elif tallc != side: add_tile('floor', (cx, y0 - T.TILE / 2, 0.18), R_FLOOR, T.TILE, T.TILE, seg=2, side=side)
    y0 -= T.P; r += 1
# towers: stacks of tall tiles further out, both segments
for seg, ya, yb in SEGS:
    y = ya - random.uniform(0, 20)
    while y > yb + 10:
        for side in (1, -1):
            for ring, xr in ((0, random.uniform(32, 40)), (1, random.uniform(55, 75))):
                R = R_WALL_L if side > 0 else R_WALL_R; n = random.randint(2, 4); z0 = random.uniform(0, 12)
                for k in range(n): add_tile('tower', (side * xr, y + random.uniform(-6, 6), z0 + 10.5 + k * 20.3), R, T.TILE, 20.0, tall=True, seg=seg, k=k, side=side)
        y -= random.uniform(24, 36)
# end wall (doorway 1) and start wall (doorway 2): 3 columns x NW rows, the road column's bottom tile open
for yw, R, seg in (() if T.NO_CANYON else ((T.Y_P1, R_END, 1), (T.Y_P2, R_START, 2))):
    for ci, cx in enumerate((-T.P, 0.0, T.P)):
        for k in range(NW):
            if ci == 1 and k == 0: continue
            add_tile('end', (cx, yw, 0.14 + 5 + k * T.P), R, T.TILE, T.TILE, seg=seg, k=k)
print('arch tiles', len(ARCH))
# seams: purple light behind the walls (only seen through the gaps), and the endless upper walls (shader grid)
def seam_mat(ya=None, right=False):
    m = mat('c_seam', (0.01, 0.0, 0.03), 0.6, emit=UV, es=1.0)
    if ya is None: return m
    N, L = nodes(m); b = N['Principled BSDF']; cg = ctrl(N); geo = N.new('ShaderNodeNewGeometry'); Y = sep(N, L, geo.outputs['Position'])[1]
    j = M_(N, L, 'MODULO', M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', M_(N, L, 'SUBTRACT', ya + T.P / 2, Y), 2 * T.P)), 3.0)
    ph = M_(N, L, 'FRACT', M_(N, L, 'SUBTRACT', cg['crank'], M_(N, L, 'ADD', M_(N, L, 'DIVIDE', j, 3.0), 0.5 if right else 0.0)))
    flash = M_(N, L, 'MULTIPLY', M_(N, L, 'POWER', M_(N, L, 'SUBTRACT', 1.0, ph), 7.0), cg['eng'])
    L.new(M_(N, L, 'ADD', 1.0, M_(N, L, 'MULTIPLY', flash, 16.0)), b.inputs['Emission Strength'])
    L.new(mixc(N, L, M_(N, L, 'MULTIPLY', flash, 0.5), UV, (0.85, 0.65, 1.0)), b.inputs['Emission Color']); return m
SEAM = seam_mat()
def upper_mat():
    m = D.materials.new('c_upper'); N, L = nodes(m); b = N['Principled BSDF']; cg = ctrl(N)
    geo = N.new('ShaderNodeNewGeometry'); P_ = sep(N, L, geo.outputs['Position']); Y, Z = P_[1], P_[2]
    zz = M_(N, L, 'SUBTRACT', Z, cg['scroll']); my = M_(N, L, 'MODULO', M_(N, L, 'ADD', Y, 50000.0), T.P); mz = M_(N, L, 'MODULO', M_(N, L, 'ADD', zz, 50000.0), T.P)
    u = M_(N, L, 'DIVIDE', my, 10.0); v = M_(N, L, 'DIVIDE', mz, 10.0)
    seam = M_(N, L, 'ADD', M_(N, L, 'GREATER_THAN', my, 10.0), M_(N, L, 'GREATER_THAN', mz, 10.0), clamp=True)
    ci = comb(N, L, M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', M_(N, L, 'ADD', Y, 50000.0), T.P)), M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', M_(N, L, 'ADD', zz, 50000.0), T.P)), 1.7)
    w = N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '3D'; L.new(ci, w.inputs['Vector']); cell = M_(N, L, 'FLOOR', M_(N, L, 'MULTIPLY', w.outputs['Value'], 16.0))
    au = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', M_(N, L, 'MODULO', cell, 4.0), M_(N, L, 'MINIMUM', u, 0.998)), 4.0); av = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', M_(N, L, 'SUBTRACT', 3.0, M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', cell, 4.0))), M_(N, L, 'MINIMUM', v, 0.998)), 4.0)
    t_ = tex(N, os.path.join(TEX, 'atlas_sq.png'), ext='EXTEND'); L.new(comb(N, L, au, av), t_.inputs['Vector'])
    timg = lock_mix(N, L, duo(N, L, t_.outputs['Color'], bleed_fac(N, L, cg['time'], Y, comb(N, L, u, v), 12)), cg['time'], uv=comb(N, L, u, v))
    col = mixc(N, L, seam, timg, UV)
    L.new(col, b.inputs['Base Color']); L.new(col, b.inputs['Emission Color']); L.new(mixf(N, L, seam, 0.8, 1.1), b.inputs['Emission Strength'])
    return m
UPPER = upper_mat()
ARCH_STATIC = []
for seg, ya, yb in SEGS:
    for side in (1, -1):
        o = plane(f'seam_{seg}_{side}', side * (WX + 0.25) - 0.01, side * (WX + 0.25) + 0.01, 0, SEAM, yb, ya)
        o.data.vertices[2].co.z = WALL_H + 0.3; o.data.vertices[3].co.z = WALL_H + 0.3
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((side * (WX + 0.3), ya, 0.0), (side * (WX + 0.3), yb, 0.0), (side * (WX + 0.3), yb, WALL_H + 0.5), (side * (WX + 0.3), ya, WALL_H + 0.5))]; bm.faces.new(vs)
        me = D.meshes.new('seamw'); bm.to_mesh(me); bm.free(); so = D.objects.new('seamwall', me); sc.collection.objects.link(so); me.materials.append(seam_mat(ya, side < 0)); ARCH_STATIC.append((so, seg, 0.0))
        bm = bmesh.new(); xu = side * (WX + 0.12); vs = [bm.verts.new(p) for p in ((xu, ya, WALL_H - 4.0), (xu, yb, WALL_H - 4.0), (xu, yb, 160.0), (xu, ya, 160.0))]; f = bm.faces.new(vs)
        me = D.meshes.new('upper'); bm.to_mesh(me); bm.free(); uo = D.objects.new('upper', me); sc.collection.objects.link(uo); me.materials.append(UPPER); ARCH_STATIC.append((uo, seg, WALL_H))
        D.objects.remove(o, do_unlink=True)
    for yw in (() if T.NO_CANYON else ((T.Y_P1,) if seg == 1 else (T.Y_P2,))):
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-WX, yw, WALL_H + 0.14), (WX, yw, WALL_H + 0.14), (WX, yw, 160.0), (-WX, yw, 160.0))]; bm.faces.new(vs)
        me = D.meshes.new('upper_end'); bm.to_mesh(me); bm.free(); uo = D.objects.new('upper_end', me); sc.collection.objects.link(uo); me.materials.append(UPPER); ARCH_STATIC.append((uo, seg, WALL_H))
        bm = bmesh.new(); yb_ = yw + (-0.3 if seg == 1 else 0.3)
        for (xa_, xb_, za_, zb_) in ((-WX, -5.05, 0.0, WALL_H + 0.3), (5.05, WX, 0.0, WALL_H + 0.3), (-5.05, 5.05, T.TILE + 0.2, WALL_H + 0.3)):
            bm.faces.new([bm.verts.new(p) for p in ((xa_, yb_, za_), (xb_, yb_, za_), (xb_, yb_, zb_), (xa_, yb_, zb_))])
        me = D.meshes.new('seam_end'); bm.to_mesh(me); bm.free(); so = D.objects.new('seam_end', me); sc.collection.objects.link(so); me.materials.append(SEAM); ARCH_STATIC.append((so, seg, 0.0))

# ================================================================== the canyon (between the doorways): v2's rock blocks, sand
def rock_mat(name, tname, tint, scale=0.08):
    m = D.materials.new(name); N, L = nodes(m); b = N['Principled BSDF']; di = tset(tname)[0]
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    d = tex(N, di); d.projection = 'BOX'; d.projection_blend = 0.3; L.new(mp.outputs['Vector'], d.inputs['Vector'])
    L.new(mixc(N, L, 1.0, d.outputs['Color'], tint, 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.92; return m
SAND = rock_mat('c_sand', 'red_dirt_mud_01', (0.95, 0.62, 0.42), 0.12); ROCK = rock_mat('c_rock', 'mud_cracked_dry_03', (0.85, 0.42, 0.24), 0.05)
CANY = []
for s_ in (-1, 1): CANY.append(plane(f'sand_{s_}', min(T.ROAD_HW * s_, 160 * s_), max(T.ROAD_HW * s_, 160 * s_), 0.03, SAND, T.Y_P2 - 1, T.Y_P1 + 1))
y = T.Y_P1 - 2
while y > T.Y_P2 + 2:
    for side in (-1, 1):
        for layer in range(2):
            w = random.uniform(6, 14); h = random.uniform(14, 34) * (1.0 if layer == 0 else 1.5); x = side * (random.uniform(14, 20) + layer * 14)
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = D.meshes.new('rock'); bm.to_mesh(me); bm.free()
            o = D.objects.new('rock', me); sc.collection.objects.link(o); me.materials.append(ROCK); o.scale = (w, random.uniform(8, 14), h); o.location = (x, y - random.uniform(0, 6), h / 2 - 1.0)
            o.rotation_euler = (random.uniform(-0.06, 0.06), random.uniform(-0.08, 0.08), random.uniform(-0.25, 0.25)); CANY.append(o)
    y -= 9.0

# ================================================================== her contact shadow (she is composited from her own render)
def shadow_mat():
    m = D.materials.new('c_hshadow'); N, L = nodes(m); b = N['Principled BSDF']; uvn = N.new('ShaderNodeUVMap'); s = sep(N, L, uvn.outputs['UV'])
    dx = M_(N, L, 'SUBTRACT', s[0], 0.5); dy = M_(N, L, 'SUBTRACT', s[1], 0.5); r = M_(N, L, 'SQRT', M_(N, L, 'ADD', M_(N, L, 'MULTIPLY', dx, dx), M_(N, L, 'MULTIPLY', dy, dy)))
    a = M_(N, L, 'MULTIPLY', M_(N, L, 'SUBTRACT', 1.0, M_(N, L, 'DIVIDE', r, 0.5), clamp=True), 0.75)
    b.inputs['Base Color'].default_value = (0, 0, 0, 1); L.new(a, b.inputs['Alpha']); b.inputs['Roughness'].default_value = 1.0
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m
bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new(p) for p in ((-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0))]; f = bm.faces.new(vs)
for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
me = D.meshes.new('hshadow'); bm.to_mesh(me); bm.free(); HSH = D.objects.new('her_shadow', me); sc.collection.objects.link(HSH); me.materials.append(shadow_mat()); HSH.scale = (0.75, 0.75, 1)

# ================================================================== light + sky
w = D.worlds.new('c_sky'); sc.world = w; w.use_nodes = True; N, L = nodes(w); bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(200)); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
e_day = N.new('ShaderNodeTexEnvironment'); e_day.image = D.images.load(os.path.join(PH, 'hdris', 'kloppenheim_07_4k.hdr')); L.new(mp.outputs['Vector'], e_day.inputs['Vector'])
e_nt = N.new('ShaderNodeTexEnvironment'); e_nt.image = D.images.load(os.path.join(PH, 'hdris', 'rogland_moonlit_night_4k.hdr')); L.new(mp.outputs['Vector'], e_nt.inputs['Vector'])
feedc = N.new('ShaderNodeMix'); feedc.data_type = 'RGBA'; feedc.blend_type = 'MULTIPLY'; feedc.inputs['Factor'].default_value = 1.0; L.new(e_nt.outputs['Color'], feedc.inputs['A']); feedc.inputs['B'].default_value = (0.55, 0.25, 1.0, 1)
sepd = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sepd.inputs[0]); zz_ = N.new('ShaderNodeMath'); zz_.operation = 'MULTIPLY_ADD'; L.new(sepd.outputs['Z'], zz_.inputs[0]); zz_.inputs[1].default_value = 0.5; zz_.inputs[2].default_value = 0.5
crB = N.new('ShaderNodeValToRGB'); L.new(zz_.outputs[0], crB.inputs['Fac']); el = crB.color_ramp.elements          # segment B's late-afternoon town sky (wB.py sk_day)
stops = [(0.0, (0.10, 0.09, 0.08)), (0.49, (0.30, 0.28, 0.25)), (0.505, (1.05, 0.88, 0.68)), (0.60, (0.55, 0.62, 0.78)), (1.0, (0.20, 0.34, 0.70))]
el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1); el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
for p_, c_ in stops[1:-1]: e_ = el.new(p_); e_.color = (*c_, 1)
dayB = N.new('ShaderNodeMix'); dayB.data_type = 'RGBA'; L.new(crB.outputs['Color'], dayB.inputs['A']); L.new(e_day.outputs['Color'], dayB.inputs['B']); VLOOK = dayB.inputs['Factor']
skym = N.new('ShaderNodeMix'); skym.data_type = 'RGBA'; L.new(dayB.outputs['Result'], skym.inputs['A']); L.new(feedc.outputs['Result'], skym.inputs['B']); L.new(skym.outputs['Result'], bg.inputs['Color'])
SKYMIX = skym.inputs['Factor']; SKYSTR = bg.inputs['Strength']
key = D.lights.new('car_key', 'AREA'); key.shape = 'RECTANGLE'; key.size = 14.0; key.size_y = 3.0; key.energy = 160; key.color = (1.0, 0.94, 0.88)
ko = D.objects.new('car_key', key); sc.collection.objects.link(ko); ko.parent = root; ko.location = (3.5, 0, 9.0)
sun = D.lights.new('sun', 'SUN'); sun.color = (1.0, 0.72, 0.48); sun.angle = math.radians(1.2); so = D.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = Euler((math.radians(70), 0, math.radians(150))); SUN_O = so
def canyon_w(cy): return 0.0 if T.NO_CANYON else T.smooth(T.Y_P1 + 3, T.Y_P1 - 3, cy) * (1 - T.smooth(T.Y_P2 + 3, T.Y_P2 - 3, cy))
STRIPS = []                                        # light bars across the feed road (they stand still; the highlights slide over the paint as the car passes under)
STRIP_E = float(arg('--strip', '1100'))          # V3: was 2600 (washed the paint out in the feed)
for i in range(6):
    ld = D.lights.new(f'strip{i}', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 9.0; ld.size_y = 1.0; ld.energy = 0.0; ld.color = (0.88, 0.82, 1.0)
    lo_ = D.objects.new(f'strip{i}', ld); sc.collection.objects.link(lo_); lo_.location = (0, 0, 9.0); STRIPS.append((lo_, ld))
YREF_FOLD = T.car_y(T.T_FOLD) - 20.0

# ================================================================== camera
cam_d = D.cameras.new('cam'); cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.008; cam_d.clip_end = 4000
cam = D.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_mode = 'QUATERNION'
def look_quat(p, l, up):
    f = (Vector(l) - Vector(p)).normalized(); u = Vector(up); r_ = f.cross(u)
    if r_.length < 1e-6: r_ = f.cross(Vector((0, -1, 0)))
    r_.normalize(); u = r_.cross(f).normalized(); return Matrix((r_, u, -f)).transposed().to_quaternion()

# ================================================================== per-frame state (handler)
def ease_back(x, s=1.4):
    x = T.clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def b_state(B, t):
    d = B
    s_ = T.ease_io((t - d['tsnap']) / 1.1) if 'tsnap' in d else 0.0
    return s_
CAMPOS = [Vector((0, 0, 0))]
def _hide(o, v):                                   # V3 speed-up: only touch hide_render when it changes (each change rebuilds the depsgraph)
    v = bool(v)
    if o.hide_render != v: o.hide_render = v

def apply(t):
    # buildings: snap (slide like feed tiles into the 10 m grid, fronts in to the road edge), flatten, tip outward face-up
    for B in BLDS:
        o = B['o']; side = B['side']
        s_ = T.ease_io((t - o['tsnap']) / 1.1); tp = ease_back((t - o['ttip']) / 1.0, 0.9); fl = T.smooth(o['ttip'] - 0.5, o['ttip'] + 0.2, t)
        yc = T.lerp(B['c0'], B['c1'], s_); w = T.lerp(B['w0'], B['w1'] - 0.0, s_); h = T.lerp(B['h0'], T.TILE, s_); d = T.lerp(B['d0'], 0.35, fl)
        fx = T.lerp(T.FRONT0, T.ROAD_HW + T.GAP, s_)
        ang = math.radians(90) * tp
        rk = T.ease_io((t - B['rise']) / 0.5) if 'rise' in B else 1.0
        o.location = (side * fx, yc, 0.14 + 0.035 * T.smooth(0.9, 1.0, tp) - (1 - rk) * (h + 1)); o.rotation_euler = (0, ang, 0 if side > 0 else math.pi); o.scale = (d, w, h)
        _hide(o, False)
    for so, tpo in STORES:
        _hide(so, t > tpo + 1.0)
        if 'z0' not in so: so['z0'] = so.location.z
        so.location.z = so['z0'] - (1 - rise_k(so, t)) * 6.0
    for o, h, tb in BG: o.location.z = 0.14 - (h + 1) * T.ease_io((t - tb) / 1.6) - (1 - rise_k(o, t)) * (h + 1); _hide(o, t > tb + 1.7)
    for o, z0, h, ts in BTOWN:
        k = T.ease_io((t - ts) / 0.5) if ts is not None else 0.0
        o.location.z = z0 - k * (h + 1.5); _hide(o, k >= 1.0 or t > 101.0)
    for o, tpr in PROPS:
        k = T.ease_io((t - tpr) / 0.8); o.location.z = 0.14 - 6.0 * k - (1 - rise_k(o, t)) * 6.0; _hide(o, k >= 1.0)
    for B in BOARDS:
        n_done = 0.0
        for i, sl in enumerate(B['slats']):
            k = sum(ease_back((t - tf - i * 0.035) / 0.42, 1.2) for tf in B['flips'])
            sl.rotation_euler = (0, 0, -math.radians(120) * k)
        rt = T.ease_io((t - B['retract']) / 0.5); B['piv'].scale = (max(1 - rt, 0.001), max(1 - rt, 0.001), max(1 - rt, 0.001)); _hide(B['piv'], rt >= 1.0)
        if 'z0' not in B: B['z0'] = B['piv'].location.z
        B['piv'].location.z = B['z0'] - (1 - (T.ease_io((t - B['rise']) / 0.55) if 'rise' in B else 1.0)) * 15.0
        for ch in B['piv'].children: _hide(ch, rt >= 1.0)
    # the architecture
    arch_on = t > T.C['down'] - 0.8
    rise = T.arch_rise(t); scr = T.wall_scroll(t)
    cp = CAMPOS[0]
    for A in ARCH:
        o = A['o']
        if not arch_on: _hide(o, True); continue
        kind = A['kind']; loc = A['loc'].copy(); q = A['q']; sc_w, sc_h = A['w'], A['h']; vis = True
        if kind == 'wall':
            side = A['side']; z = ((A['k'] * T.P + scr) % (NWT * T.P)) - T.P; hgt = T.TILE / 2 + z                 # hgt = distance from the wall's foot
            grow = (1 - T.smooth(WALL_H - T.P + 1.0, WALL_H + 2.0, z)) * T.smooth(-5.2, 4.9, hgt)
            if A['seg'] == 1: fo = T.fold(t, loc.y - YREF_FOLD); grow *= T.burst(t, max(hgt, 0.0))
            else: fo = 1.0
            th = fo * math.pi / 2; upd = Vector((side * math.cos(th), 0.0, math.sin(th))); nrm = Vector((-side * math.sin(th), 0.0, math.cos(th)))
            pist = T.PIST_A * T.piston(t, A['j']) * T.smooth(0.9, 1.0, fo)
            loc = Vector((side * WX - side * pist, loc.y, 0.14)) + upd * hgt + nrm * (0.02 + 0.16 * (1 - T.clamp(fo)))
            q = rotm((0.0, -side, 0.0), tuple(upd), tuple(nrm)).to_quaternion()
            sc_w *= grow; sc_h *= grow; vis = grow > 0.01
        elif kind == 'tower':
            loc.z -= (1 - rise) * 110 * (1 if A['seg'] == 1 else 0)
        elif kind == 'end':
            loc.z -= (1 - rise) * (WALL_H + 12) * (1 if A['seg'] == 1 else 0)
        dist = (loc - cp).length
        f = T.face_cam(t, dist) * T.smooth(7.0, 12.0, dist) if dist < 400 else 0.0      # V3: tiles near the lens ease back flat (one swept through the lens at 3934-3940)
        if f > 0 and kind != 'end':
            her = T.her_active(t)
            if her and kind == 'floor' and abs(loc.x - T.HER_X) < 6 and abs(loc.y - T.her_pos(t, her)[1]) < 7: f = 0.0
        if f > 0:
            dvec = (cp - loc).normalized()
            upv = Vector((0, -1, 0)) if kind == 'floor' else Vector((0, 0, 1))
            xa = upv.cross(dvec)
            if xa.length > 1e-4:
                xa.normalize(); ya = dvec.cross(xa); qf = rotm(tuple(xa), tuple(ya), tuple(dvec)).to_quaternion()
                if q.dot(qf) < 0: qf = -qf
                q = q.slerp(qf, f)
            if kind == 'floor': loc.z += 0.5 * sc_h * f * 0.9
        o.location = loc; o.rotation_quaternion = q; o.scale = (max(sc_w, 0.001), max(sc_h, 0.001), 1.0); _hide(o, not vis)
    for so, seg, z0 in ARCH_STATIC:
        _hide(so, not arch_on); so.location.z = -(1 - rise) * (WALL_H + 170) * (1 if seg == 1 else 0)
    cw = canyon_w(cp.y)
    for o in CANY: _hide(o, T.NO_CANYON or not (T.T_P1 - 1.5 < t < T.T_P2 + 1.6))
    for o in VERSE_ONLY: _hide(o, t > 99.0)
    S_ = 2 * T.P; base_ = math.floor(T.car_y(t) / S_) * S_
    for i, (lo_, ld) in enumerate(STRIPS): lo_.location = (0.0, base_ + (2.5 - i) * S_, 9.0); _hide(lo_, t < T.C['down'] - 1.0)
    her = T.her_active(t)
    if her: x, y, _ = T.her_pos(t, her); HSH.location = (x, y, 0.2); _hide(HSH, False)
    else: _hide(HSH, True)
def handler(scene, *a):
    t = (scene.frame_current + scene.frame_subframe) / FPS
    p, l, up, lens = T.cam(t); CAMPOS[0] = Vector(p); apply(t)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler)

# ================================================================== keys
rng = (T.F0, T.F1 - 1)
fr_arg = arg('--fr') or arg('--frames')      # use --fr in queue jobs: a literal --frames makes tools/collide_check.py take the dry run for its own CLI and the dry run then renders for real
if fr_arg: a_, b_ = fr_arg.split('-'); rng = (int(a_), int(b_))
if arg('--list'): _l = [int(x) for x in arg('--list').split(',')]; rng = (min(_l), max(_l))
MB_STEPS = [1]
if MODE == 'main':
    k0, k1 = rng[0] - 2, rng[1] + 2
    for fr in range(k0, k1 + 1):
        t = fr / FPS; cs = T.car_s(t)
        root.location = (T.car_x(t), -cs, 0.0); root.keyframe_insert('location', frame=fr)
        root.rotation_euler = (0, 0, T.car_yaw(t)); root.keyframe_insert('rotation_euler', frame=fr)
        body.rotation_euler = (-T.car_pitch(t), -T.car_roll(t), 0); body.keyframe_insert('rotation_euler', frame=fr)
        p, l, up, lens = T.cam(t)
        cam.location = p; cam.rotation_quaternion = look_quat(p, l, up); cam_d.lens = lens
        cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_quaternion', frame=fr); cam_d.keyframe_insert('lens', frame=fr)
        eng_ = T.smooth(T.T_ENG - 0.05, T.T_ENG + 0.3, t) * (1 - T.lock_hold(t))
        for k, v in (('time', t), ('cary', -cs), ('scroll', T.wall_scroll(t)), ('crank', T.crank(t)), ('eng', eng_)): VAL[k].outputs[0].default_value = v; VAL[k].outputs[0].keyframe_insert('default_value', frame=fr)
        cw = canyon_w(p[1]); feed = T.sky_feed(t) * (1 - cw)
        SKYMIX.default_value = feed; SKYMIX.keyframe_insert('default_value', frame=fr)
        SKYSTR.default_value = T.lerp(1.0, 0.06, feed); SKYSTR.keyframe_insert('default_value', frame=fr)
        vl = T.verse_look(t); VLOOK.default_value = vl; VLOOK.keyframe_insert('default_value', frame=fr)       # B's late afternoon -> this segment's dusk
        sun.energy = T.lerp(4.2, 5.5, vl) * (1 - feed); sun.keyframe_insert('energy', frame=fr)
        sun.color = tuple(T.lerp(a_, b_, vl) for a_, b_ in zip((1.0, 0.80, 0.58), (1.0, 0.72, 0.48))); sun.keyframe_insert('color', frame=fr)
        SUN_O.rotation_euler = Euler((math.radians(70), 0, math.radians(35 if t < 99.0 else 150))); SUN_O.keyframe_insert('rotation_euler', frame=fr)   # B's sun until the engine callback hides the change
        key.energy = T.lerp(60.0, 160.0, vl) * (1 + float(arg('--keyfeed', '1.5')) * feed); key.keyframe_insert('energy', frame=fr)      # V3: was x5 in the feed (the paint went white at 2:15)
        for lo_, ld in STRIPS: ld.energy = STRIP_E * feed; ld.keyframe_insert('energy', frame=fr)
        sc.view_settings.exposure = T.lerp(T.lerp(0.6, 0.75, vl), 0.2, feed); sc.keyframe_insert('view_settings.exposure', frame=fr)
        cam_d.clip_start = 0.08; cam_d.keyframe_insert('clip_start', frame=fr)
        BR = car_v3.blur_rule(T.car_v(t), FPS, close_up=True); SH = BR['shutter']; ST = BR['steps']
        if '--band' in argv and BR['mode'] in ('avoid', 'wide_ok'):      # fix2: strobe band in the launch close-up: long shutter, many steps, spokes smear forward
            kk = T.car_v(t) / (car_v3.TYRE_R['R'] * FPS) / car_v3.SPOKE_PERIOD; SH = 0.5 + 0.5 * T.smooth(0.2, 0.35, kk); ST = 8
        if arg('--pancap'):                                               # fix1: camera blur arc capped at --pancap deg per frame (shutter x turn rate)
            p0, l0, _u, _n = T.cam((fr - 1) / FPS); d0 = Vector(l0) - Vector(p0); d1 = Vector(l) - Vector(p)
            ang = math.degrees(d0.angle(d1)) if d0.length and d1.length else 0.0
            if ang > 1e-6: SH = min(SH, float(arg('--pancap')) / ang)
        sc.render.motion_blur_shutter = SH; sc.keyframe_insert('render.motion_blur_shutter', frame=fr); MB_STEPS[0] = max(MB_STEPS[0], ST)
    for idb in [o for o in D.objects] + [cam_d, CTRL, w.node_tree, sun, sc, key] + [ld for _, ld in STRIPS]:
        ad = getattr(idb, 'animation_data', None)
        if ad and ad.action:
            try:
                for fc in ad.action.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            except Exception: pass
    sc.frame_set(k0); car_v3.key_wheels_from_path(CAR, k0, k1, d0=T.car_s(k0 / FPS))      # every wheel at v / r, the right way (car_v3)
    RES = int(arg('--res', '1600')); sc.render.resolution_x, sc.render.resolution_y = RES, RES * 9 // 16
    out = os.path.join(HERE, 'frames', arg('--out', 'world' + ('_test' if TEST else ''))); os.makedirs(out, exist_ok=True); sc.render.filepath = os.path.join(out, '#####')
    sc.frame_start, sc.frame_end = rng; sc.frame_step = int(arg('--step', '1')); sc.render.fps = FPS; sc.frame_set(rng[0])
    try:                                           # wheel direction, measured on the rig itself: the FL wheel's world rotation between two consecutive frames
        _sp = corner['FL'][2]; C.view_layer.update(); _m0 = _sp.matrix_world.copy(); _y0 = root.matrix_world.translation.y
        sc.frame_set(rng[0] + 1); C.view_layer.update(); _m1 = _sp.matrix_world.copy(); _y1 = root.matrix_world.translation.y
        _ax, _an = (_m1.to_quaternion() @ _m0.to_quaternion().inverted()).to_axis_angle()
        print('SPINPROBE frames', rng[0], rng[0] + 1, 'car dy %.3f m' % (_y1 - _y0), 'wheel axis (%.2f %.2f %.2f) angle %.1f deg' % (_ax.x, _ax.y, _ax.z, math.degrees(_an)),
              'rolling-without-slip angle %.1f deg' % math.degrees(abs(_y1 - _y0) / R_WHEEL), 'FORWARD' if _ax.x * _an > 0 and _y1 < _y0 else 'CHECK'); sys.stdout.flush()
        sc.frame_set(rng[0])
    except Exception as e_: print('SPINPROBE failed', e_)

sc.render.engine = 'BLENDER_EEVEE'; ee = sc.eevee
for k_, v_ in (('shadow_resolution_scale', float(arg('--shres', '1.0'))), ('shadow_step_count', int(arg('--shsteps', '6')))):
    try: setattr(ee, k_, v_)
    except Exception as ex: print('eevee', k_, ex)
for attr_, v in (('taa_render_samples', int(arg('--spp', '8')) if not TEST else 4), ('use_raytracing', '--nort' not in argv), ('use_shadows', True)):
    try: setattr(ee, attr_, v)
    except Exception as ex: print('eevee', attr_, ex)
sc.render.use_motion_blur = MODE == 'main'
if MODE == 'main':
    for tgt, at_ in ((sc.eevee, 'motion_blur_steps'), (sc.render, 'motion_blur_steps')):
        try: setattr(tgt, at_, min(int(arg('--mbmax', '6')), MB_STEPS[0])); print('motion blur steps', getattr(tgt, at_)); break
        except Exception: pass
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'JPEG' if MODE == 'main' else 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.quality = 92
if TEST: sc.render.resolution_percentage = 50

if MODE == 'posts':                    # our own post media: the car parked in the opening street, stills from many angles
    t = 82.0; VAL['time'].outputs[0].default_value = t; VAL['cary'].outputs[0].default_value = 30.0; VAL['scroll'].outputs[0].default_value = 0.0
    root.location = (T.LANE, 30.0, 0.0); CAMPOS[0] = Vector((0, 60, 2)); apply(t); SKYMIX.default_value = 0.0; sun.energy = 4.2
    for c, (hub, steer, spin) in corner.items(): spin.rotation_euler = (0.4, 0, 0)
    for A in ARCH: A['o'].hide_render = True
    for so_, seg, z0 in ARCH_STATIC: so_.hide_render = True
    for o in CANY: o.hide_render = True
    HSH.hide_render = True
    bpy.app.handlers.frame_change_pre.clear()
    sd = os.path.join(BASE, 'data', 'stills'); os.makedirs(sd, exist_ok=True)
    cx, cy = T.LANE, 30.0
    V = {  # name: (cam offset from car (x, y, z) in car space: front = -y, left = +x), look offset, lens
        'p_rear34': ((2.6, 5.2, 0.85), (0.0, 0.6, 0.75), 40), 'p_wing': ((1.1, 3.2, 1.55), (0.0, 1.95, 1.2), 50), 'p_wing2': ((3.4, 2.4, 1.3), (0.0, 1.9, 1.15), 55),
        'p_side': ((5.8, 0.1, 0.75), (0.0, 0.1, 0.6), 40), 'p_caliper': ((1.9, -1.9, 0.45), (0.8, -1.2, 0.35), 45), 'p_front34': ((-2.8, -5.2, 0.8), (0.0, -0.6, 0.6), 40),
        'p_top': ((0.01, 0.2, 9.0), (0.0, 0.2, 0.0), 35), 'p_wheel': ((2.0, 2.4, 0.45), (0.8, 1.3, 0.35), 45),
        'a_00': ((-3.5, 4.5, 1.6), (0.0, 0.3, 0.6), 35), 'a_01': ((4.5, -3.0, 0.5), (0.0, 0.0, 0.7), 32), 'a_02': ((0.0, 6.5, 0.9), (0.0, 0.0, 0.7), 45),
        'a_03': ((0.0, -6.5, 0.7), (0.0, 0.0, 0.6), 45), 'a_04': ((2.2, 1.0, 2.6), (0.0, 0.6, 0.9), 28), 'a_05': ((-1.4, -1.6, 0.35), (-0.8, -1.2, 0.35), 30),
        'a_06': ((-5.0, 1.5, 0.4), (0.0, 0.5, 0.75), 35), 'a_07': ((1.6, 3.6, 0.6), (0.0, 1.7, 1.0), 30), 'a_08': ((6.0, 6.0, 3.0), (0.0, 0.0, 0.5), 40),
        'a_09': ((-0.5, 2.8, 0.55), (0.0, 2.27, 0.48), 50), 'lock': ((3.1, 5.6, 1.15), (0.0, 0.5, 0.7), 34), 'a_10': ((3.0, -3.2, 1.3), (0.0, -1.0, 0.6), 30), 'a_11': ((-2.4, 3.0, 0.8), (0.0, 1.5, 1.0), 34)}
    sc.render.resolution_x = sc.render.resolution_y = 1200; sc.render.resolution_percentage = 100 if not TEST else 50
    only = arg('--only'); only = set(only.split(',')) if only else None
    for name, (po, lo, lens) in V.items():
        if only and name not in only: continue
        p = (cx + po[0], cy + po[1], po[2]); l = (cx + lo[0], cy + lo[1], lo[2]); cam.location = p; cam.rotation_quaternion = look_quat(p, l, (0, 0, 1)); cam_d.lens = lens
        sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if name == 'lock' else (1200, 1200)
        sc.render.filepath = os.path.join(sd, name); bpy.ops.render.render(write_still=True); print('STILL', name)
    # the meme's duck: alone on a seamless sweep, soft light
    try:
        duck = load_gltf('rubber_duck_toy'); lo_, hi_ = bbox(duck); s = 0.12 / max(hi_.z - lo_.z, 1e-3); duck.scale = (s, s, s); C.view_layer.update(); lo_, hi_ = bbox(duck)
        duck.location = (500 - (lo_.x + hi_.x) / 2 + duck.location.x, 500 - (lo_.y + hi_.y) / 2 + duck.location.y, duck.location.z - lo_.z + 100); duck.rotation_euler = (0, 0, math.radians(200)); duck.hide_render = False
        sweep = plane('sweep', 499, 501, 100.0, mat('c_sweep', (0.55, 0.62, 0.72), 0.6), 499, 501)
        C.view_layer.update(); lo_, hi_ = bbox(duck); c_ = (lo_ + hi_) / 2
        al = D.lights.new('duck_key', 'AREA'); al.size = 0.4; al.energy = 30; alo = D.objects.new('duck_key', al); sc.collection.objects.link(alo); alo.location = c_ + Vector((0.25, -0.3, 0.35)); alo.rotation_euler = look_quat(alo.location, c_, (0, 0, 1)).to_euler()
        p = c_ + Vector((0.05, -0.28, 0.16)); cam.location = p; cam.rotation_quaternion = look_quat(p, c_, (0, 0, 1)); cam_d.lens = 50; sun.energy = 0.5
        sc.render.filepath = os.path.join(sd, 'duck'); bpy.ops.render.render(write_still=True); print('STILL duck')
    except Exception as ex: print('duck fail', ex)
if '--diag' in argv:
    for fr in (3501, 3531, 3591, 3021):
        sc.frame_set(fr); t = fr / FPS; cp = CAMPOS[0]; print('DIAG', fr, 'cam', tuple(round(v, 1) for v in cp), 'look', tuple(round(v, 1) for v in T.cam(t)[1]))
        near = [A for A in ARCH if A['kind'] == 'wall' and abs(A['o'].location.y - cp.y) < 12]
        for A in near[:10]: o = A['o']; print('  wall', A['side'], tuple(round(v, 1) for v in o.location), tuple(round(v, 2) for v in o.scale), o.hide_render, tuple(round(v, 2) for v in o.rotation_quaternion))
        nb = [B for B in BLDS if abs(B['o'].location.y - cp.y) < 15]
        for B in nb[:4]: o = B['o']; print('  bld', tuple(round(v, 1) for v in o.location), tuple(round(v, 1) for v in o.scale), tuple(round(v, 2) for v in o.rotation_euler), o.hide_render)
        print('  cam obj', tuple(round(v, 1) for v in cam.location))
    sys.stdout.flush(); os._exit(0)
print('C WORLD READY', MODE, rng)
if '--profile' in argv:                                # where the time goes, one frame (no files written except the test stills)
    import time
    out = os.path.join(BASE, 'frames', 'prof'); os.makedirs(out, exist_ok=True); f0 = rng[0]
    for f in (f0, f0 + 1, f0 + 2):
        t0 = time.time(); sc.frame_set(f); print('PROF frame_set', f, round(time.time() - t0, 2)); sys.stdout.flush()
    def rr(tag):
        sc.frame_set(f0); sc.render.filepath = os.path.join(out, tag); t0 = time.time(); bpy.ops.render.render(write_still=True); print('PROF render', tag, round(time.time() - t0, 2)); sys.stdout.flush()
    ee = sc.eevee
    def tryset(k, v):
        try: setattr(ee, k, v); return True
        except Exception as e: print('PROF n/a', k, e); return False
    print('PROF current', ee.taa_render_samples, getattr(ee, 'shadow_resolution_scale', None), getattr(ee, 'shadow_step_count', None), getattr(ee, 'shadow_ray_count', None), getattr(ee, 'use_shadow_jitter_viewport', None))
    rr('cur')
    tryset('taa_render_samples', 4); tryset('shadow_resolution_scale', 0.5); rr('spp4_sh05')
    tryset('shadow_step_count', 2); rr('spp4_sh05_st2')
    tryset('shadow_ray_count', 1); tryset('shadow_resolution_scale', 0.25); rr('spp4_sh025_st2')
    tryset('taa_render_samples', 3); rr('spp3_sh025_st2')
    sc.render.use_motion_blur = False; rr('spp3_nomb'); sc.render.use_motion_blur = True
    print('PROF objects', len(D.objects), 'meshes', len([o for o in D.objects if o.type == 'MESH']), 'trees', len(trees), 'images', len(D.images), sum(i.size[0] * i.size[1] for i in D.images) / 1e6, 'Mpx')
    sys.stdout.flush(); os._exit(0)
if arg('--p3'): exec(open(os.path.join(HERE, arg('--p3'))).read()); sys.stdout.flush(); os._exit(0)   # Phase 3 look hook (f3)
if MODE == 'main' and arg('--list'):               # stills of single frames (tests), then quit before -a
    for fr in [int(x) for x in arg('--list').split(',')]:
        sc.frame_set(fr); sc.render.filepath = os.path.join(out, f'{fr:05d}'); bpy.ops.render.render(write_still=True); print('STILL', fr); sys.stdout.flush()
    os._exit(0)
if MODE == 'posts': sys.stdout.flush(); os._exit(0)
