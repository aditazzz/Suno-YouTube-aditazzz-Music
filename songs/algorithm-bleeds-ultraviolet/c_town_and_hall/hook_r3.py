# CUT 2 COPY (fix_DBC, Dec 12): + the hero print (--hero NAME:HK), --probe a-b (find a hero), heroquad.json per rendered frame.
# cut1 copy (Dec 10, cut1_C): hook_r3.py with JPEG output + skip-existing for resumable chunks. Original: phase3/r3/explore/hook_r3.py
# Phase 3 frame 3: Instagram Explore architecture. exec'd at the end of c_world_p3.py (its globals: sc, T, ARCH, BLDS, ...).
# The V3 mechanism is untouched: same camera, car, scroll, pistons, fold, her path. This layer replaces the look:
#   - every wall post = a ROOM: a concrete coffer, bronze frame, thin glass, a 6 m deep warm-lit room with the post as a backlit print
#     on its back wall; room-blocks slide (pistons) as whole concrete blocks on steel runners
#   - the wall continues upward (10 more rows that scroll with the feed, the same column content) into haze; no top/bottom "pop"
#     (rooms grow out of the floor line in the bottom slot, wrap only under the floor and high in the haze)
#   - floor: the Explore posts sink under polished black stone (the content moved into the walls), brass inlay on the grid
#   - suspended steel gantries with downlights, haze, a cool dark hall; warm rooms; violet only from the car (and the V3 bleed)
# Use: Blender -b car_p3.blend -P c_world_p3.py -- --base <V3 C> --fr a-b --p3 hook_f3.py [--stills 3550] [--rfr a-b]
#      [--spp 128] [--res 1920] [--out stills] [--tag _t1]
import bmesh, json, time as _time
sys.path.insert(0, '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/phase3/look'); import look_p3 as P3
F3 = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/phase3/f3'
SPP = int(arg('--spp', '96')); RESX = int(arg('--res', '1920')); TAG = arg('--tag', '')
DEPTH = 6.0; NE = 10; NR = 5 + NE                      # room depth (m); extra rows above the V3 five; ring length per column
YMIN, YMAX = float(arg('--ymin', '-1400')), float(arg('--ymax', '-560'))
FLOOR_LO = float(arg('--floork', '0.10'))              # how much of the floor's posts still shows under the black stone once the walls stand
IMG_K = float(arg('--imgk', '1.0')); LAMP_K = float(arg('--lampk', '7.0'))
car_mats = set()
for o in CAR['meshes']:
    for s_ in o.material_slots:
        if s_.material: car_mats.add(s_.material.name)
car_mats.add(car_v3.PAINT_NAME)

# ------------------------------------------------------------------ materials
def room_img_mat(side=False):
    """the post as a backlit print on the room's back wall: V3's tile shader rebuilt for the panel (same atlas cells by 'post'/'tall',
    the same bleed duotone (119.9) and lock (129.9)); the ignition flare is warm light instead of violet"""
    m = D.materials.new('P3R_imgside' if side else 'P3R_img'); N, L = nodes(m); b = N['Principled BSDF']; cg = ctrl(N)
    tc = N.new('ShaderNodeTexCoord')
    if side:                                             # salon hang on the side walls: UV x carries the print's slot k (0, 1, 2)
        U = sep(N, L, tc.outputs['UV']); k = M_(N, L, 'FLOOR', U[0]); u = M_(N, L, 'SUBTRACT', U[0], k); v = U[1]
        def eq(kv): return M_(N, L, 'LESS_THAN', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', k, kv)), 0.5)
        post = M_(N, L, 'ADD', M_(N, L, 'ADD', M_(N, L, 'MULTIPLY', attr(N, 'pa'), eq(0.0)), M_(N, L, 'MULTIPLY', attr(N, 'pb'), eq(1.0))), M_(N, L, 'MULTIPLY', attr(N, 'pc'), eq(2.0)))
        tall = 0.0
    else:
        O = sep(N, L, tc.outputs['Object'])
        u = M_(N, L, 'ADD', M_(N, L, 'DIVIDE', O[0], 8.56), 0.5); v = M_(N, L, 'ADD', M_(N, L, 'DIVIDE', O[1], 8.36), 0.5 - 0.1 / 8.36)
        post = attr(N, 'post'); tall = attr(N, 'tall')
    def atl(fname, cols, rows, idx):
        cell = M_(N, L, 'MODULO', idx, float(cols * rows)); cx = M_(N, L, 'MODULO', cell, float(cols)); cy = M_(N, L, 'FLOOR', M_(N, L, 'DIVIDE', cell, float(cols)))
        uu = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', cx, M_(N, L, 'MINIMUM', M_(N, L, 'MAXIMUM', u, 0.002), 0.998)), float(cols)); vv = M_(N, L, 'DIVIDE', M_(N, L, 'ADD', M_(N, L, 'SUBTRACT', float(rows - 1), cy), M_(N, L, 'MINIMUM', M_(N, L, 'MAXIMUM', v, 0.002), 0.998)), float(rows))
        t_ = tex(N, os.path.join(TEX, fname), ext='EXTEND'); L.new(comb(N, L, uu, vv), t_.inputs['Vector']); return t_.outputs['Color']
    pc = atl('atlas_sq.png', 4, 4, post) if side else mixc(N, L, tall, atl('atlas_sq.png', 4, 4, post), atl('atlas_tall.png', 4, 2, post))
    geo = N.new('ShaderNodeNewGeometry'); Yw = sep(N, L, geo.outputs['Position'])[1]
    # fix_DBC: the hero print (object prop 'hero' = 1; 'hk' = its side slot 0-2, or -1 = the back print) takes the photo first
    hk = attr(N, 'hk')
    if side: hsel = M_(N, L, 'LESS_THAN', M_(N, L, 'ABSOLUTE', M_(N, L, 'SUBTRACT', k, hk)), 0.5)
    else: hsel = M_(N, L, 'LESS_THAN', hk, -0.5)
    hero = M_(N, L, 'MULTIPLY', attr(N, 'hero'), hsel)
    pc = lock_mix(N, L, duo(N, L, pc, bleed_fac(N, L, cg['time'], Yw, comb(N, L, u, v), 12)), cg['time'], uv=comb(N, L, u, v), hero=hero)
    cyl = attr(N, 'cyl'); ph = M_(N, L, 'FRACT', M_(N, L, 'SUBTRACT', cg['crank'], cyl))
    flash = M_(N, L, 'MULTIPLY', M_(N, L, 'POWER', M_(N, L, 'SUBTRACT', 1.0, ph), 9.0), M_(N, L, 'MULTIPLY', cg['eng'], M_(N, L, 'GREATER_THAN', cyl, -0.5)))
    L.new(pc, b.inputs['Base Color']); L.new(pc, b.inputs['Emission Color'])
    oi = N.new('ShaderNodeObjectInfo'); vk = M_(N, L, 'ADD', 0.8, M_(N, L, 'MULTIPLY', oi.outputs['Random'], 0.4))
    L.new(M_(N, L, 'MULTIPLY', M_(N, L, 'MULTIPLY', IMG_K, vk), M_(N, L, 'ADD', 1.0, M_(N, L, 'MULTIPLY', flash, 1.2))), b.inputs['Emission Strength'])
    b.inputs['Roughness'].default_value = 0.5
    return m
def lamp_mat():
    """the room's recessed ceiling lamp (a real light source): warm, flares when its cylinder fires (same formula as the post)"""
    m = D.materials.new('P3R_lamp'); m.use_nodes = True; N, L = nodes(m)
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*P3.WARM, 1)
    cg = ctrl(N); cyl = attr(N, 'cyl'); ph = M_(N, L, 'FRACT', M_(N, L, 'SUBTRACT', cg['crank'], cyl))
    flash = M_(N, L, 'MULTIPLY', M_(N, L, 'POWER', M_(N, L, 'SUBTRACT', 1.0, ph), 9.0), M_(N, L, 'MULTIPLY', cg['eng'], M_(N, L, 'GREATER_THAN', cyl, -0.5)))
    oi = N.new('ShaderNodeObjectInfo'); rp = N.new('ShaderNodeValToRGB'); E = rp.color_ramp.elements      # rooms vary: amber, warm, neutral white
    E[0].position = 0.0; E[0].color = (1.0, 0.66, 0.40, 1); E[1].position = 1.0; E[1].color = (0.96, 0.95, 0.92, 1)
    e_ = E.new(0.5); e_.color = (*P3.WARM, 1); L.new(oi.outputs['Random'], rp.inputs['Fac']); L.new(rp.outputs['Color'], em.inputs['Color'])
    L.new(M_(N, L, 'MULTIPLY', M_(N, L, 'MULTIPLY', LAMP_K, M_(N, L, 'ADD', 0.6, M_(N, L, 'MULTIPLY', oi.outputs['Random'], 0.8))), M_(N, L, 'ADD', 1.0, M_(N, L, 'MULTIPLY', flash, 2.5))), em.inputs['Strength'])
    L.new(em.outputs[0], out.inputs['Surface']); return m
def thin_glass(name='P3R_glass'):
    """architectural glazing as a thin pane: transparent + a Fresnel reflection (no false refraction through a single plane)"""
    m = D.materials.new(name); m.use_nodes = True; N, L = nodes(m)
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.86, 0.89, 0.88, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.02; fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.52
    rk = N.new('ShaderNodeMath'); rk.operation = 'MULTIPLY'; rk.inputs[1].default_value = float(arg('--glassr', '0.55')); L.new(fr.outputs[0], rk.inputs[0])
    mx = N.new('ShaderNodeMixShader'); L.new(rk.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface']); return m
def plaster(name, tone, rough=0.75):
    m, nt, b = P3._ph_material(name, 'painted_plaster_wall', tone, 0.35, rough * 0.85, rough, 0.25) if P3.ph_tex('painted_plaster_wall', 'diff') else P3._new(name)
    if not P3.ph_tex('painted_plaster_wall', 'diff'): b.inputs['Base Color'].default_value = (*tone, 1); b.inputs['Roughness'].default_value = rough
    return m
M_IMG = room_img_mat(); M_IMGS = room_img_mat(True); M_LAMP = lamp_mat(); M_GLASS = thin_glass()
M_CONC = P3.mat_concrete('P3R_concrete', tone=(0.16, 0.155, 0.148), scale=0.35)
M_FRAME = P3.mat_bronze('P3R_bronze', tone=(0.11, 0.07, 0.04), rough=0.28)
M_INT = plaster('P3R_int', tuple(float(v) for v in arg('--inttone', '0.10,0.092,0.085').split(',')), 0.6)
if '--intmirror' in argv: M_INT = P3.mat_polished_metal('P3R_int', tuple(float(v) for v in arg('--mirtone', '0.30,0.26,0.22').split(',')), float(arg('--mirrough', '0.07')))   # smoked bronze mirror lining: the print reflects into the reveals
M_INTF = P3._ph_material('P3R_intfloor', 'dark_paneled_wood', (0.55, 0.5, 0.45), 0.4, 0.35, 0.6, 0.3)[0] if P3.ph_tex('dark_paneled_wood', 'diff') else P3.mat_graphite('P3R_intfloor')
M_STEEL = P3.mat_polished_metal('P3R_steel', (0.62, 0.62, 0.63), 0.12)
M_GRAPH = P3.mat_graphite('P3R_graphite', (0.02, 0.02, 0.021), 0.38)
MATS = [M_IMG, M_CONC, M_FRAME, M_GLASS, M_INT, M_INTF, M_LAMP, M_STEEL, M_IMGS]

# ------------------------------------------------------------------ the room module (local x, y in tile units (x10 m by the object scale), z in metres)
def room_mesh():
    bm = bmesh.new(); a = 0.5; b = 0.45; bf = 0.438; Dp = DEPTH
    def quad(vs, nrm, mi):                               # x, y given in tile units -> metres here (object scale stays ~1: textures keep their size)
        f = bm.faces.new([bm.verts.new((v[0] * T.TILE, v[1] * T.TILE, v[2])) for v in vs]); f.normal_update()
        if f.normal.dot(Vector(nrm)) < 0: f.normal_flip()
        f.material_index = mi; return f
    def ring(r0, r1, z, nrm, mi):                        # a square frame face between half-sizes r0 > r1 at depth z
        for (sx, sy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if sx: quad([(sx * r1, -r1, z), (sx * r0, -r0, z), (sx * r0, r0, z), (sx * r1, r1, z)], nrm, mi)
            else: quad([(-r1, sy * r1, z), (-r0, sy * r0, z), (r0, sy * r0, z), (r1, sy * r1, z)], nrm, mi)
    def tube(r, z0, z1, inward, mi):                     # four walls at half-size r from depth z0 to z1, normals in or out
        for (sx, sy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (-sx, -sy, 0) if inward else (sx, sy, 0)
            if sx: quad([(sx * r, -r, z0), (sx * r, r, z0), (sx * r, r, z1), (sx * r, -r, z1)], n, mi)
            else: quad([(-r, sy * r, z0), (r, sy * r, z0), (r, sy * r, z1), (-r, sy * r, z1)], n, mi)
    ring(a, b, 0.0, (0, 0, 1), 1)                        # concrete coffer face
    tube(b, 0.0, -0.45, True, 1)                         # concrete reveal
    ring(b, bf, -0.45, (0, 0, 1), 2)                     # bronze frame face
    tube(bf, -0.45, -0.56, True, 2)                      # bronze frame lip
    quad([(-bf, -bf, -0.50), (bf, -bf, -0.50), (bf, bf, -0.50), (-bf, bf, -0.50)], (0, 0, 1), 3)    # glass, outer face
    quad([(-bf, -bf, -0.53), (bf, -bf, -0.53), (bf, bf, -0.53), (-bf, bf, -0.53)], (0, 0, -1), 3)   # inner face (30 mm pane)
    zi0, zi1 = -0.56, -float(arg('--roomd', '3.2'))     # the room is the front of a 6 m block (pistons slide the block 3.2 m)
    for (sx, sy, mi) in ((1, 0, 4), (-1, 0, 4), (0, 1, 4), (0, -1, 5)):      # room walls (in), the floor (local -y) dark wood
        n = (-sx, -sy, 0)
        if sx: quad([(sx * bf, -bf, zi0), (sx * bf, bf, zi0), (sx * bf, bf, zi1), (sx * bf, -bf, zi1)], n, mi)
        else: quad([(-bf, sy * bf, zi0), (bf, sy * bf, zi0), (bf, sy * bf, zi1), (-bf, sy * bf, zi1)], n, mi)
    quad([(-bf, -bf, zi1), (bf, -bf, zi1), (bf, bf, zi1), (-bf, bf, zi1)], (0, 0, 1), 4)          # back wall
    pb = bf - float(arg('--margin', '0.075')); zp = zi1 + 0.06; lift = 0.04
    quad([(-pb, -pb + lift, zp), (pb, -pb + lift, zp), (pb, pb, zp), (-pb, pb, zp)], (0, 0, 1), 0)  # the post: backlit print, slightly off the floor
    tube_side = 0.004                                    # print edge (bronze), 4 cm deep
    for (sx, sy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (sx, sy, 0)
        if sx: quad([(sx * pb, -pb + lift, zp), (sx * pb, pb, zp), (sx * pb, pb, zp - 0.05), (sx * pb, -pb + lift, zp - 0.05)], n, 2)
        else:
            yy = pb if sy > 0 else -pb + lift
            quad([(-pb, yy, zp), (pb, yy, zp), (pb, yy, zp - 0.05), (-pb, yy, zp - 0.05)], n, 2)
    SPR = []                                             # side-wall prints: 1.25 m squares, stacked, 3 cm off the plaster
    zc_ = (zi0 + zi1) / 2; sz = min(1.25, (zi0 - zi1) - 0.35); hs = sz / 2 / T.TILE
    for sx in (1, -1):
        xw = sx * (bf - 0.003)
        for k_, yc in enumerate((-0.26, 0.0, 0.26)):
            f = quad([(xw, yc - hs, zc_ + sz / 2), (xw, yc + hs, zc_ + sz / 2), (xw, yc + hs, zc_ - sz / 2), (xw, yc - hs, zc_ - sz / 2)], (-sx, 0, 0), 8)
            SPR.append((f, sx, k_, yc * T.TILE, zc_, sz))
            for (a0, a1) in (((yc - hs, zc_ + sz / 2), (yc + hs, zc_ + sz / 2)), ((yc - hs, zc_ - sz / 2), (yc + hs, zc_ - sz / 2))):
                pass
    ly = bf - 0.0008                                     # a luminous ceiling panel (soft: its reflection in the paint is a rectangle, not a sequin)
    for z0, z1 in ((-0.75, zi1 + 0.35),):
        quad([(-(bf - 0.04), ly, z0), (bf - 0.04, ly, z0), (bf - 0.04, ly, z1), (-(bf - 0.04), ly, z1)], (0, -1, 0), 6)
    tube(a, 0.0, -Dp, False, 1)                          # the block's outer shell (seen when pistons slide it out)
    quad([(-a, -a, -Dp), (a, -a, -Dp), (a, a, -Dp), (-a, a, -Dp)], (0, 0, -1), 1)
    for (sx, sy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # steel runners on the outer shell (two per side), 6 cm wide, 3 cm proud
        for o_ in (-0.3, 0.3):
            w_ = 0.005; pr = 0.006                       # 10 cm wide, 6 cm proud: machined rails the block slides on
            if sx:
                x0, x1 = sx * a, sx * (a + pr)
                quad([(x1, o_ - w_, -0.3), (x1, o_ + w_, -0.3), (x1, o_ + w_, -Dp + 0.3), (x1, o_ - w_, -Dp + 0.3)], (sx, 0, 0), 7)
                quad([(x0, o_ + w_, -0.3), (x1, o_ + w_, -0.3), (x1, o_ + w_, -Dp + 0.3), (x0, o_ + w_, -Dp + 0.3)], (0, 1, 0), 7)
                quad([(x0, o_ - w_, -0.3), (x1, o_ - w_, -0.3), (x1, o_ - w_, -Dp + 0.3), (x0, o_ - w_, -Dp + 0.3)], (0, -1, 0), 7)
            else:
                y0, y1 = sy * a, sy * (a + pr)
                quad([(o_ - w_, y1, -0.3), (o_ + w_, y1, -0.3), (o_ + w_, y1, -Dp + 0.3), (o_ - w_, y1, -Dp + 0.3)], (0, sy, 0), 7)
                quad([(o_ + w_, y0, -0.3), (o_ + w_, y1, -0.3), (o_ + w_, y1, -Dp + 0.3), (o_ + w_, y0, -Dp + 0.3)], (1, 0, 0), 7)
                quad([(o_ - w_, y0, -0.3), (o_ - w_, y1, -0.3), (o_ - w_, y1, -Dp + 0.3), (o_ - w_, y0, -Dp + 0.3)], (-1, 0, 0), 7)
    uvl = bm.loops.layers.uv.new('UVMap')
    for f, sx, k_, ycm, zc_, sz in SPR:
        for lp in f.loops:
            co = lp.vert.co; lp[uvl].uv = (k_ + min(0.999, max(0.001, 0.5 + sx * (co.z - zc_) / sz)), 0.5 + (co.y - ycm) / sz)
    me = D.meshes.new('P3R_room'); bm.to_mesh(me); bm.free()
    for m_ in MATS: me.materials.append(m_)
    return me
ROOM = room_mesh()
print('[p3f3] room: z range', round(min(v.co.z for v in ROOM.vertices), 2), 'int mat', M_INT.name, [n.type for n in M_INT.node_tree.nodes][:6], 'glassr', arg('--glassr', '0.55'), 'roomd', arg('--roomd', '3.2'), 'argv', argv[-12:], flush=True)

# ------------------------------------------------------------------ walls: rooms, the ring of 15 per column, extras within the y range
COLS = {}
for A in ARCH:
    if A['kind'] == 'wall': COLS.setdefault((A['seg'], A['side'], round(A['loc'].y, 3)), []).append(A)
RING = []                                                 # dict(o, seg, side, y, j, i, cyl)
nx = 0
for key_, lst in COLS.items():
    lst.sort(key=lambda A: A['k']); seg, side, y = key_
    inr = YMIN <= y <= YMAX
    for A in lst:
        A['o'].data = ROOM; A['p3'] = inr
        if inr: RING.append(dict(o=A['o'], seg=seg, side=side, y=y, j=A['j'], i=A['k'], A=A))
    if not inr: continue
    for m in range(NE):
        src = lst[m % 5]['o']; o = D.objects.new('room_x', ROOM); sc.collection.objects.link(o)
        for k_ in ('post', 'tall', 'cyl'): o[k_] = src[k_]
        o.rotation_mode = 'QUATERNION'; RING.append(dict(o=o, seg=seg, side=side, y=y, j=lst[0]['j'], i=5 + m, A=None)); nx += 1
COLR = {}
for R in RING: COLR.setdefault((R['seg'], R['side'], R['y']), []).append(R)
TWINS = {}                                                # one per column: the room one ring below the bottom slot, so the wall rises out of the trench without a wrap pop
for k_, lst in COLR.items():
    o = D.objects.new('room_tw', ROOM); sc.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.hide_render = True
    for p_ in ('post', 'tall', 'cyl'): o[p_] = lst[0]['o'][p_]
    TWINS[k_] = dict(o=o, lst=lst)
GOOD = (2, 3, 4, 5, 7, 9, 10, 11)
for o_ in D.objects:
    if o_.data is ROOM and 'post' in o_:
        p_ = int(round(float(o_['post']))); o_['post'] = float(GOOD[p_ % 8]); o_['tall'] = 0.0
        o_['pa'] = float(GOOD[(p_ + 3) % 8]); o_['pb'] = float(GOOD[(p_ + 5) % 8]); o_['pc'] = float(GOOD[(p_ + 6) % 8])
print('[p3f3] columns', len(COLS), 'ring objects', len(RING), 'extras', nx, 'posts remapped to car cells', flush=True)
# far columns keep V3's own behaviour but with rooms (lost in the haze)

def ring_pose(R, t, scr, twin=False):
    side = R['side']; seg = R['seg']; P_ = T.P
    z = ((R['i'] * P_ + scr) % (NR * P_)) - P_ - (NR * P_ if twin else 0.0); hgt = T.TILE / 2 + z
    if seg == 1: fo = T.fold(t, R['y'] - YREF_FOLD); rise = T.arch_rise(t)
    else: fo = 1.0; rise = 1.0
    settled = T.smooth(0.85, 1.0, fo) * rise ** 4          # 1 = the wall stands and the upper rows are in
    vis = True
    if z >= 3.5 * P_:                                     # upper rows (the extras zone)
        if settled < 0.999 and z < 4.5 * P_: return None    # crossing band while the wall is still folding: hidden
        if z > (NR - 1.5) * P_: return None                 # the wrap, high in the haze
        th = math.pi / 2; g = 1.0; hgt_e = hgt + (1 - rise) * 220.0 * (1 if seg == 1 else 0)
        nrm_off = 0.02
    else:
        if z < -P_ and not twin: return None               # the wrap, under the floor: the column's twin already stands there (no pop)
        g_v3 = T.smooth(-5.2, 4.9, hgt) * (1 - T.smooth(WALL_H - P_ + 1.0, 3.75 * P_, z))
        if seg == 1: g_v3 *= T.burst(t, max(hgt, 0.0))
        g = T.lerp(g_v3, 1.0, settled)                     # standing: full rooms rise out of the trench at the wall's foot
        hgt_e = hgt
        th = fo * math.pi / 2; nrm_off = 0.02 + 0.16 * (1 - T.clamp(fo))
    if g <= 0.01: return None
    upd = Vector((side * math.cos(th), 0.0, math.sin(th))); nrm = Vector((-side * math.sin(th), 0.0, math.cos(th)))
    pist = T.PIST_A * T.piston(t, R['j']) * T.smooth(0.9, 1.0, fo)
    loc = Vector((side * WX - side * pist, R['y'], 0.14)) + upd * hgt_e + nrm * nrm_off
    q = rotm((0.0, -side, 0.0), tuple(upd), tuple(nrm)).to_quaternion()
    depth = g * (0.15 + 0.85 * T.smooth(0.55, 1.0, fo))
    return loc, q, (g, g, max(depth, 0.001))

for A in ARCH:                                            # towers and V3's thin upper planes: replaced by the continuous wall
    if A['kind'] == 'tower': A['o'].hide_render = True
for so, seg, z0 in ARCH_STATIC: so.hide_render = True
HIDE_ALWAYS = [A['o'] for A in ARCH if A['kind'] in ('tower', 'end')] + [so for so, seg, z0 in ARCH_STATIC]

# ------------------------------------------------------------------ floor: posts under polished black stone, brass inlay
FK = D.node_groups.new('P3_FK', 'ShaderNodeTree'); FK.interface.new_socket('k', in_out='OUTPUT', socket_type='NodeSocketFloat')
_fo = FK.nodes.new('NodeGroupOutput'); FKV = FK.nodes.new('ShaderNodeValue'); FK.links.new(FKV.outputs[0], _fo.inputs['k'])
def floor_k(t): return T.lerp(1.0, FLOOR_LO, T.smooth(T.T_FOLD + 0.2, T.T_FOLD + 1.6, t))
def stone_over(m, inlay=None):
    """darken the post into a black polished floor: base x0.18, emission x floor_k(t), clear coat; optional inlay mask -> brass"""
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]; g = N.new('ShaderNodeGroup'); g.node_tree = FK
    es = b.inputs['Emission Strength']
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(g.outputs[0], mul.inputs[1])
    if es.is_linked: L.new(es.links[0].from_socket, mul.inputs[0])
    else: mul.inputs[0].default_value = es.default_value
    L.new(mul.outputs[0], es)
    bc = b.inputs['Base Color']
    if bc.is_linked:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        L.new(bc.links[0].from_socket, mx.inputs['A']); mx.inputs['B'].default_value = (0.10, 0.10, 0.105, 1); L.new(mx.outputs['Result'], bc); col = mx.outputs['Result']
    else: bc.default_value = (0.02, 0.02, 0.021, 1); col = None
    rr = b.inputs['Roughness']
    if rr.is_linked: L.remove(rr.links[0])
    rr.default_value = 0.16
    rn = P3._noise(nt, 0.35, 6, 0.07, 0.24)                 # polished, but not one even mirror: soft roughness variation
    L.new(rn, rr)
    b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.035; b.inputs['Coat IOR'].default_value = 1.5
    ec = b.inputs['Emission Color']                       # V3's violet seam glow off: emission only where the post is
    if inlay is not None:
        msk = inlay(N, L)
        if col is not None:
            m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; L.new(msk, m2.inputs['Factor']); L.new(col, m2.inputs['A']); m2.inputs['B'].default_value = (0.78, 0.56, 0.30, 1); L.new(m2.outputs['Result'], bc)
        L.new(msk, b.inputs['Metallic'])
        rmx = N.new('ShaderNodeMix'); rmx.data_type = 'FLOAT'; L.new(msk, rmx.inputs['Factor']); L.new(rn, rmx.inputs[2]); L.new(P3._noise(nt, 3.0, 4, 0.18, 0.34), rmx.inputs[3]); L.new(rmx.outputs[0], rr)
        if ec.is_linked:
            m3 = N.new('ShaderNodeMix'); m3.data_type = 'RGBA'; L.new(msk, m3.inputs['Factor']); L.new(ec.links[0].from_socket, m3.inputs['A']); m3.inputs['B'].default_value = (0, 0, 0, 1); L.new(m3.outputs['Result'], ec)
def road_inlay(N, L):
    geo = N.new('ShaderNodeNewGeometry'); P_ = sep(N, L, geo.outputs['Position']); X, Y = P_[0], P_[1]
    my = M_(N, L, 'MODULO', M_(N, L, 'SUBTRACT', T.Y_GRID0, Y), T.P)
    def band(v, a, b): return M_(N, L, 'MULTIPLY', M_(N, L, 'GREATER_THAN', v, a), M_(N, L, 'LESS_THAN', v, b))
    joint = M_(N, L, 'ADD', band(my, 10.05, 10.10), band(M_(N, L, 'ABSOLUTE', X), 4.95, 4.99), clamp=True)      # 5 cm brass, 4 cm at the lane edge
    return joint
stone_over(D.materials['c_road'], road_inlay)
stone_over(D.materials['c_bld'])
stone_over(TMAT)                                          # seg 2 floor tiles (flat), the same rule
sm = P3.mat_stone_polished('P3_hallfloor', tone=(0.016, 0.016, 0.017), rough=0.07, vein=0.3)
for o in D.objects:
    if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('c_side', 'c_curb', 'c_curbB'):
        o.data.materials[0] = sm
# her contact shadow stays (c_hshadow)

# ------------------------------------------------------------------ the hall: back structure, ceiling, gantries, haze, light
def box(name, c, s, m):
    bm_ = bmesh.new(); bmesh.ops.create_cube(bm_, size=1.0); me = D.meshes.new(name); bm_.to_mesh(me); bm_.free(); me.materials.append(m)
    o = D.objects.new(name, me); sc.collection.objects.link(o); o.location = c; o.scale = s; return o
YC = (YMIN + YMAX) / 2; YL = (YMAX - YMIN) + 80
for s_ in (-1, 1):
    box('p3_back', (s_ * (WX + DEPTH + 0.6), YC, 80.0), (0.6, YL, 160.0), M_CONC)
# the roof: deep concrete beams across the hall with open slots between them; a low sun ahead of the camera draws the shafts
# the roof: a deep concrete slab with one square skylight per bay (every 6 posts); a low sun ahead of the camera draws one shaft per skylight
HOLE = float(arg('--hole', '5.0')); BAY = 6 * T.P; WR = WX + DEPTH + 1.5; ZR = 156.0; TH = float(arg('--beamh', '1.6'))
yb_ = YMAX + 40
while yb_ > YMIN - 120:
    yh = yb_ - BAY / 2                                    # skylight centre
    box('p3_roof', (0.0, yb_ - (BAY - HOLE) / 4, ZR), (2 * WR, (BAY - HOLE) / 2, TH), M_CONC)
    box('p3_roof', (0.0, yh - HOLE / 2 - (BAY - HOLE) / 4, ZR), (2 * WR, (BAY - HOLE) / 2, TH), M_CONC)
    for s_ in (-1, 1): box('p3_roof', (s_ * (HOLE / 2 + (WR - HOLE / 2) / 2), yh, ZR), (WR - HOLE / 2, HOLE, TH), M_CONC)
    yb_ -= BAY
SUN = D.lights.new('p3_sun', 'SUN'); SUN.energy = float(arg('--sun', '6.0')); SUN.color = (0.93, 0.96, 1.0); SUN.angle = math.radians(1.0)
SUNO = D.objects.new('p3_sun', SUN); sc.collection.objects.link(SUNO)
SUNO.rotation_euler = (math.radians(float(arg('--sunel', '48'))), 0.0, math.radians(float(arg('--sunaz', '8'))))   # light travels toward +y (the camera) and down
# suspended steel gantries spanning the hall at the top of the original wall (scale), clear of the pistons and of the camera's descent
GANT_Y = [y for y in [-679.0 - 61.0 * n for n in range(-1, 12)] if not (-726.0 < y < -688.0) and YMIN < y < YMAX]
SPOTS = []
for gy in GANT_Y:
    zb = 4 * T.P - 0.6; hw = WX - T.PIST_A - 0.8
    for sy in (-1.15, 1.15): box('p3_gant', (0.0, gy + sy, zb), (2 * hw, 0.18, 0.7), M_GRAPH)            # stringers
    box('p3_gant', (0.0, gy, zb - 0.32), (2 * hw, 2.3, 0.06), M_GRAPH)                                     # deck
    for sy in (-1.15, 1.15):
        box('p3_rail', (0.0, gy + sy, zb + 1.1), (2 * hw, 0.05, 0.05), M_STEEL)                            # handrails
        for xi in range(-7, 8): box('p3_post', (xi * hw / 7.5, gy + sy, zb + 0.72), (0.05, 0.05, 0.78), M_GRAPH)
    for xr in (-hw + 0.5, hw - 0.5):
        for sy in (-1.15, 1.15): box('p3_rod', (xr, gy + sy, (zb + 153.0) / 2), (0.06, 0.06, 153.0 - zb), M_STEEL)
    for xs in (-6.0, 0.0, 6.0):                           # downlights under the deck: cool, narrow, they draw the shafts in the haze
        ld = D.lights.new('p3_spot', 'SPOT'); ld.energy = float(arg('--spot', '60000')); ld.color = P3.COOL; ld.spot_size = math.radians(38); ld.spot_blend = 0.55
        ld.shadow_soft_size = 0.35; lo = D.objects.new('p3_spot', ld); sc.collection.objects.link(lo); lo.location = (xs, gy, zb - 0.45); lo.rotation_euler = (0, 0, 0); SPOTS.append(ld)
print('[p3f3] gantries', len(GANT_Y), GANT_Y, flush=True)
HZ = P3.haze(sc, density=float(arg('--haze', '0.0045')), color=(0.86, 0.88, 0.92), anisotropy=float(arg('--aniso', '0.25')), size=1.0, center=(0, YC, 80))
HZ.scale = (2 * WX + 0.4, YL, 160.0)        # up to the roof: the ceiling is lost in the haze
_bm = bmesh.new(); _bm.from_mesh(HZ.data)                 # look_p3.haze() winds its faces inward: Cycles then treats the inside as outside and the haze never renders
_c = HZ.data.polygons[0].center; _n = HZ.data.polygons[0].normal
if _n.dot(_c) < 0: bmesh.ops.reverse_faces(_bm, faces=_bm.faces[:]); print('[p3f3] haze normals flipped outward', flush=True)
_bm.to_mesh(HZ.data); _bm.free()
_hv = [n for n in HZ.data.materials[0].node_tree.nodes if n.type == 'PRINCIPLED_VOLUME'][0]
_hv.inputs['Emission Strength'].default_value = float(arg('--hazeem', '0.0')); _hv.inputs['Emission Color'].default_value = (0.62, 0.66, 0.72, 1)
P3.world_flat(sc, color=(0.0018, 0.0021, 0.0027), strength=1.0)
for lo_, ld in STRIPS: ld.energy = 0.0
sun.energy = 0.0
# the car's long shoulder light: V3's softbox above the car, near-neutral so the paint stays Ultraviolet
KW = float(arg('--keywarm', '0'))                         # Phase 3 r2: warm the key/cards slightly (light only, never the paint); 0 = the approved look
key.color = (1.0, 0.985 - 0.5 * KW, 0.97 - KW); KEY_E = float(arg('--key', '520'))
LC = D.collections.new('P3_carlight')                    # the car's softbox lights the car only (its reflection was a bright strip in the polished lane)
for o in [root] + list(root.children_recursive):
    if o.type == 'MESH' and o.name not in LC.objects: LC.objects.link(o)
ko.light_linking.receiver_collection = LC
print('[p3f3] key linked to', len(LC.objects), 'car meshes', flush=True)
# two big soft cards seen only in the paint: one long highlight along the shoulder; the rooms' emitters no longer speckle the car
CARDS = []
LCC = D.collections.new('P3_cardrecv')
for o_ in LC.objects:
    if not any(sl.material and sl.material.use_nodes and 'glass_bsdf' in sl.material.node_tree.nodes for sl in o_.material_slots): LCC.objects.link(o_)
print('[p3f3] card receivers', len(LCC.objects), 'of', len(LC.objects), flush=True)
for nm, loc, size, en in (('p3_card_shoulder', (float(arg('--cardx', '2.2')), 0.3, 2.6), (1.6, 9.0), float(arg('--card', '300'))),
                          ('p3_card_top', (-0.6, 0.8, 3.4), (2.5, 5.0), float(arg('--card2', '120')))):
    ld = D.lights.new(nm, 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y = size; ld.energy = en; ld.color = (1.0, 0.99 - 0.5 * KW, 0.98 - KW)
    lo = D.objects.new(nm, ld); sc.collection.objects.link(lo); lo.parent = root; lo.location = loc
    lo.rotation_euler = (Vector((0.0, 0.3, 0.75)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    lo.light_linking.receiver_collection = LCC
    for v_ in ('visible_camera', 'visible_diffuse', 'visible_transmission', 'visible_volume_scatter'):
        try: setattr(lo, v_, False)
        except Exception: pass
    CARDS.append(ld)
LCX = D.collections.new('P3_nocar')                      # rooms light everything except the car (their hundreds of small emitters speckled the paint)
for o in LC.objects: LCX.objects.link(o)
for co in LCX.collection_objects:
    try: co.light_linking.link_state = 'EXCLUDE'
    except Exception as e_: print('[p3f3] exclude', e_); break
for A in ARCH:
    if A['kind'] == 'wall': A['o'].light_linking.receiver_collection = LCX
for R in RING: R['o'].light_linking.receiver_collection = LCX
for tw in TWINS.values(): tw['o'].light_linking.receiver_collection = LCX
# the floor after the fold: polished stone platforms on the side columns, a trench at each wall's foot the room blocks rise out of
def stone_inlay_mat(name, tone=(0.016, 0.016, 0.017)):
    m = P3.mat_stone_polished(name, tone=tone, rough=0.07, vein=0.3); nt = m.node_tree; N, L = nt.nodes, nt.links; b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    geo = N.new('ShaderNodeNewGeometry'); P_ = sep(N, L, geo.outputs['Position'])
    def band(v, a, b_): return M_(N, L, 'MULTIPLY', M_(N, L, 'GREATER_THAN', v, a), M_(N, L, 'LESS_THAN', v, b_))
    my = M_(N, L, 'MODULO', M_(N, L, 'SUBTRACT', T.Y_GRID0, P_[1]), T.P)
    msk = band(my, 10.05, 10.10)
    bc = b.inputs['Base Color']; src = bc.links[0].from_socket
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(msk, mx.inputs['Factor']); L.new(src, mx.inputs['A']); mx.inputs['B'].default_value = (0.78, 0.56, 0.30, 1); L.new(mx.outputs['Result'], bc)
    L.new(msk, b.inputs['Metallic']); rr = b.inputs['Roughness']; rsrc = rr.links[0].from_socket
    rm = N.new('ShaderNodeMix'); rm.data_type = 'FLOAT'; L.new(msk, rm.inputs['Factor']); L.new(rsrc, rm.inputs[2]); L.new(P3._noise(nt, 3.0, 4, 0.18, 0.34), rm.inputs[3]); L.new(rm.outputs[0], rr)
    return m
M_PLAT = stone_inlay_mat('P3_platform')
M_EDGE = P3.mat_polished_metal('P3_edge', (0.30, 0.30, 0.31), 0.32)
XT = WX - T.PIST_A - 0.55                                 # trench edge: clear of a block pushed fully out
PLAT1, PLAT2 = [], []
for s_ in (-1, 1):
    for (ya, yb, lst) in ((T.Y_P1, YMAX + 40, PLAT1), (YMIN - 120, T.Y_P1, PLAT2)):
        yc_, yl_ = (ya + yb) / 2, (yb - ya)
        lst.append(box('p3_plat', (s_ * (T.ROAD_HW + XT) / 2, yc_, (0.175 - 10.0) / 2), ((XT - T.ROAD_HW), yl_, 10.175), M_PLAT))
        lst.append(box('p3_nosing', (s_ * (XT - 0.04), yc_, 0.18 - 0.03), (0.08, yl_, 0.06), M_EDGE))         # steel nosing, bevel-height step
        for zr in (-0.45, -1.3):                                                                               # machined rails in the trench wall
            lst.append(box('p3_trail', (s_ * (XT + 0.05), yc_, zr), (0.1, yl_, 0.09), M_STEEL))
    box('p3_trenchfloor', (s_ * (XT + WX + DEPTH + 0.6) / 2, YC, -10.2), ((WX + DEPTH + 0.6 - XT), YL, 0.4), M_CONC)
# her landing: an inlaid honed stone plate with a bevelled steel frame, flush with the platform, along her walk (3522-3561)
_her = T.HER1; hy0 = T.her_pos(_her['t0'], _her)[1]; hy1 = T.her_pos(_her['t1'], _her)[1]
M_HONED = P3._new('P3_honed')[0]; _b = [n for n in M_HONED.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; _b.inputs['Base Color'].default_value = (0.030, 0.029, 0.028, 1); _b.inputs['Roughness'].default_value = 0.30
LAND = [box('p3_landing', (T.HER_X, (hy0 + hy1) / 2, 0.1753 - 0.01), (2.4, abs(hy1 - hy0) + 4.0, 0.02), M_HONED)]
for dx_, sxx, syy in ((-1.24, 0.08, abs(hy1 - hy0) + 4.16), (1.24, 0.08, abs(hy1 - hy0) + 4.16)):
    LAND.append(box('p3_landedge', (T.HER_X + dx_, (hy0 + hy1) / 2, 0.1754 - 0.01), (sxx, syy, 0.02), M_EDGE))
for dy_ in (-1, 1):
    LAND.append(box('p3_landedge', (T.HER_X, (hy0 + hy1) / 2 + dy_ * (abs(hy1 - hy0) / 2 + 2.04), 0.1754 - 0.01), (2.56, 0.08, 0.02), M_EDGE))
print('[p3f3] landing y', round(hy0, 2), round(hy1, 2), flush=True)
BLDS_O = [B['o'] for B in BLDS]
BLDS_O += [o for o in D.objects if o.name.startswith(('side_', 'side2_'))]      # V3's flat ground at 0.14 would lid the trench
for o_ in D.objects:                                      # ...and it ran under the walls to x=300: clamp it to the trench edge so the trench is open from the start
    if o_.name.startswith(('side_', 'side2_')) and o_.type == 'MESH':     # (hiding it at the swap revealed the trench rooms in one frame: a pop at 3541)
        mw = o_.matrix_world; mi = mw.inverted()
        for v_ in o_.data.vertices:
            w_ = mw @ v_.co
            if abs(w_.x) > XT: w_.x = math.copysign(XT, w_.x); v_.co = mi @ w_
        o_.data.update()
FLOOR_TILES = [A['o'] for A in ARCH if A['kind'] == 'floor' and YMIN - 60 <= A['loc'].y <= YMAX + 60]
def t_floor_swap(): return T.T_FOLD + 1.7                 # the posts are at 5 % under the stone by then: the platforms take over
# two lower suspended bridges where this camera sees them (scale at mid depth); a single hard shaft from a high skylight
for gy, zb in ((float(arg('--lowg1', '-842.0')), 13.5), (float(arg('--lowg2', '-913.0')), 19.0)):
    hw = XT - 0.4
    for sy in (-1.0, 1.0): box('p3_gant', (0.0, gy + sy, zb), (2 * hw, 0.16, 0.55), M_GRAPH)
    box('p3_gant', (0.0, gy, zb - 0.25), (2 * hw, 2.0, 0.05), M_GRAPH)
    for sy in (-1.0, 1.0):
        box('p3_rail', (0.0, gy + sy, zb + 1.05), (2 * hw, 0.045, 0.045), M_STEEL)
        for xi in range(-9, 10): box('p3_post', (xi * hw / 9.5, gy + sy, zb + 0.66), (0.04, 0.04, 0.78), M_GRAPH)
    for xr in (-hw + 0.4, hw - 0.4):
        for sy in (-1.0, 1.0): box('p3_rod', (xr, gy + sy, (zb + 155.0) / 2), (0.05, 0.05, 155.0 - zb), M_STEEL)
SH = D.lights.new('p3_shaft', 'SPOT'); SH.energy = float(arg('--shaft', '2.0e7')); SH.color = (0.92, 0.95, 1.0); SH.spot_size = math.radians(float(arg('--shaftdeg', '7'))); SH.spot_blend = 0.6; SH.shadow_soft_size = 0.5
SHO = D.objects.new('p3_shaft', SH); sc.collection.objects.link(SHO); SHO.location = (float(arg('--shx', '-7.0')), float(arg('--shy', '-930.0')), 150.0)
_tgt = Vector((float(arg('--shtx', '3.0')), float(arg('--shty', '-860.0')), 0.0)); SHO.rotation_euler = (_tgt - SHO.location).to_track_quat('-Z', 'Y').to_euler()
SHO.light_linking.receiver_collection = LCX              # the shaft lights the hall and the haze, not the paint (it greyed the door)
if float(arg('--shdens', '0')) > 0:                       # suspended dust inside the beam only (a cone just inside the spot's cone): the shaft reads, the hall stays clear
    _L = (_tgt - SHO.location).length; _r = math.tan(SH.spot_size / 2) * _L * 0.85
    bm_ = bmesh.new(); bmesh.ops.create_cone(bm_, cap_ends=True, cap_tris=False, segments=24, radius1=0.05, radius2=_r, depth=_L)
    me_ = D.meshes.new('p3_dust'); bm_.to_mesh(me_); bm_.free(); DU = D.objects.new('p3_dust', me_); sc.collection.objects.link(DU)
    DU.location = (SHO.location + _tgt) / 2; DU.rotation_euler = (SHO.location - _tgt).to_track_quat('Z', 'Y').to_euler()
    md = D.materials.new('P3_dust'); md.use_nodes = True; nt_ = md.node_tree; nt_.nodes.remove(nt_.nodes['Principled BSDF'])
    vv = nt_.nodes.new('ShaderNodeVolumePrincipled'); vv.inputs['Density'].default_value = float(arg('--shdens', '0')); vv.inputs['Color'].default_value = (0.9, 0.92, 0.95, 1); vv.inputs['Anisotropy'].default_value = 0.6
    nt_.links.new(vv.outputs[0], nt_.nodes['Material Output'].inputs['Volume']); me_.materials.append(md); DU.visible_shadow = False
    print('[p3f3] shaft dust cone L', round(_L, 1), 'r', round(_r, 2), flush=True)
P3.kill_emission(skip=car_mats, keep=('P3R_', 'c_road', 'c_bld', 'c_tile', 'P3_'))
if float(arg('--tail', '0')) > 0:                   # lit tail lamps: the rear light guides / emitter facets under the quartz lens (rear = car-local +y)
    mt = P3._new('P3_taillamp')[0]; _t = [n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    _t.inputs['Base Color'].default_value = (0.35, 0.01, 0.008, 1); _t.inputs['Roughness'].default_value = 0.15
    _t.inputs['Emission Color'].default_value = (1.0, 0.03, 0.015, 1); _t.inputs['Emission Strength'].default_value = float(arg('--tail', '0'))
    bpy.context.view_layer.update(); RI = root.matrix_world.inverted(); TL = []
    for o_ in root.children_recursive:
        if o_.type != 'MESH': continue
        c_ = RI @ (sum((o_.matrix_world @ Vector(c) for c in o_.bound_box), Vector()) / 8)
        if c_.y > 1.5 and c_.z > 0.5:
            for sl in o_.material_slots:
                if sl.material and sl.material.name in ('Unlit satin acrylic light guide', 'Prismatic facets under quartz'): sl.material = mt; TL.append(o_)
    print('[p3f3] taillights lit', [o_.name for o_ in TL], flush=True)
for o in D.objects:                                       # nothing from the town is left standing in the hall
    if o.name.startswith(('store', 'board', 'btown', 'bg_')): o.hide_render = True

# ------------------------------------------------------------------ per-frame: V3 apply() then this layer
def p3_handler(scene, *a_):
    t = (scene.frame_current + scene.frame_subframe) / FPS; scr = T.wall_scroll(t); on = t > T.C['down'] - 0.8
    for R in RING:
        r = ring_pose(R, t, scr) if on else None; o = R['o']
        if r is None:
            if not o.hide_render: o.hide_render = True
            continue
        loc, q, s = r; o.location = loc; o.rotation_quaternion = q; o.scale = s
        if o.hide_render: o.hide_render = False
    for tw in TWINS.values():                              # the room about to wrap stands one ring below, in the trench, with the same post
        o = tw['o']; r = None
        if on:
            for R in tw['lst']:
                zm = ((R['i'] * T.P + scr) % (NR * T.P)) - T.P
                if (NR - 2) * T.P <= zm < (NR - 1) * T.P:
                    r = ring_pose(R, t, scr, twin=True)
                    for p_ in ('post', 'tall', 'cyl', 'pa', 'pb', 'pc'):
                        if p_ in R['o'] and o.get(p_) != R['o'][p_]: o[p_] = R['o'][p_]
                    break
        if r is None:
            if not o.hide_render: o.hide_render = True
            continue
        loc, q, s = r; o.location = loc; o.rotation_quaternion = q; o.scale = s
        if o.hide_render: o.hide_render = False
    for A in ARCH:
        if A['kind'] == 'wall' and not A.get('p3'):
            sx = A['o'].scale.x / T.TILE; A['o'].scale = (sx, A['o'].scale.y / T.TILE, max(min(sx, 1.0), 0.001))
    for o in HIDE_ALWAYS:                                  # V3's apply() re-shows these every frame (seam walls, thin upper planes, towers)
        if not o.hide_render: o.hide_render = True
    FKV.outputs[0].default_value = floor_k(t)
    kt = T.smooth(T.T_FOLD + 0.2, T.T_FOLD + 1.6, t)        # the flattened town tiles draw back to the trench edge while their posts fade (they lidded the trench: the swap popped)
    if kt > 0:
        for B in BLDS:
            o = B['o']
            if o.hide_render: continue
            tgt = max(0.3, XT - abs(o.location.x)); sz = o.scale.z
            if sz > tgt: o.scale = (o.scale.x, o.scale.y, sz + (tgt - sz) * kt)
    sw = t > t_floor_swap()
    for o in BLDS_O:
        if sw and not o.hide_render: o.hide_render = True
    for o in FLOOR_TILES:
        if not o.hide_render: o.hide_render = True
    for o in PLAT1:
        if o.hide_render == sw: o.hide_render = not sw
    key.energy = KEY_E
    for lo_, ld in STRIPS: ld.energy = 0.0
    sun.energy = 0.0
    HZ.hide_render = False
bpy.app.handlers.frame_change_pre.append(p3_handler)
# V3 keyed these per frame; this layer owns them now
for idb in (key, sun, sc.world):
    if getattr(idb, 'animation_data', None): idb.animation_data_clear()
for lo_, ld in STRIPS:
    if ld.animation_data: ld.animation_data_clear()
exp_curve = None
P3.cycles(sc, spp=SPP, res=(RESX, RESX * 9 // 16), mblur=True)
try:                                                      # GPU only (look_p3 enables every device, the CPU too: a hybrid render crashed in CPU image sampling)
    _pr = bpy.context.preferences.addons['cycles'].preferences
    for _d in _pr.devices: _d.use = _d.type != 'CPU'
    print('[p3f3] devices', [(_d.name, _d.type, _d.use) for _d in _pr.devices], flush=True)
except Exception as e_: print('[p3f3] devices', e_)
def drop_fcurves(idb, sub):                              # V3 keyed the exposure; keep the shutter keys, drop exposure keys (5.x channelbags)
    ad = getattr(idb, 'animation_data', None)
    if not (ad and ad.action): return 0
    n = 0
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        for fc in list(cb.fcurves):
            if sub in fc.data_path: cb.fcurves.remove(fc); n += 1
    except Exception as e_:
        print('[p3f3] channelbag', e_)
        for fc in list(getattr(ad.action, 'fcurves', [])):
            if sub in fc.data_path: ad.action.fcurves.remove(fc); n += 1
    return n
print('[p3f3] exposure keys dropped', drop_fcurves(sc, 'exposure'), flush=True)
def clamp_shutter(idb, cap):
    ad = getattr(idb, 'animation_data', None); vals = []
    if not (ad and ad.action): return vals
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        if 'motion_blur_shutter' in fc.data_path:
            for kp in fc.keyframe_points:
                vals.append(round(kp.co[1], 3)); kp.co[1] = min(kp.co[1], cap); kp.handle_left[1] = min(kp.handle_left[1], cap); kp.handle_right[1] = min(kp.handle_right[1], cap)
            fc.update()
    return vals
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = min(sc.render.motion_blur_shutter, 0.5)
_sv = clamp_shutter(sc, float(arg('--shutter', '0.5')))
print('[p3f3] shutter: V3 keys clamped to', arg('--shutter', '0.5'), 'n', len(_sv), 'range', (min(_sv), max(_sv)) if _sv else None, flush=True)
sc.view_settings.exposure = float(arg('--exp', '0.0'))
# r3 (Dec 8): Explore ending exposure ramp. V3 pulled its exposure down as the feed opened (dropped above with the V3 keys), so
# the ending 3586-3605 blew out. --expkeys "f:off,f:off,..." = stops added to --exp, interpolated smoothly (monotone cubic) between
# keys, 0 before the first key and the last value after the last one. Light-only: the view exposure, never the paint.
EXP0 = sc.view_settings.exposure
EXPK = sorted((int(a.split(':')[0]), float(a.split(':')[1])) for a in arg('--expkeys', '').split(',') if ':' in a)
def exp_off(f):
    if not EXPK or f <= EXPK[0][0]: return EXPK[0][1] if EXPK and f >= EXPK[0][0] else 0.0
    if f >= EXPK[-1][0]: return EXPK[-1][1]
    xs = [k[0] for k in EXPK]; ys = [k[1] for k in EXPK]; n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, n - 1)] + [d[-1]]
    m[0] = 0.0                                            # ease out of the first key: no step in slope at the ramp start
    i = max(j for j in range(n - 1) if xs[j] <= f); h = xs[i + 1] - xs[i]; u = (f - xs[i]) / h
    h00 = 2 * u**3 - 3 * u**2 + 1; h10 = u**3 - 2 * u**2 + u; h01 = -2 * u**3 + 3 * u**2; h11 = u**3 - u**2
    return h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1]
SWEEP = [float(x) for x in arg('--expsweep', '').split(',') if x.strip()]
# r3 (Dec 8): keyed key/card warmth for the door hue at the ending. --kwkeys "f:kw,..." (same curve as --expkeys; outside the keys
# the base --keywarm). kw > 0 warmer (hue up, toward magenta), kw < 0 cooler (hue down, toward blue). Light only, never the paint.
KWK = sorted((int(a.split(':')[0]), float(a.split(':')[1])) for a in arg('--kwkeys', '').split(',') if ':' in a)
KWSWEEP = [float(x) for x in arg('--kwsweep', '').split(',') if x.strip()]
def kw_at(f):
    if not KWK or f < KWK[0][0]: return KW
    global EXPK
    sv = EXPK; EXPK = KWK; v = exp_off(f); EXPK = sv; return v
def set_warm(kw):
    c = (1.0 - max(0.0, -kw), 0.985 - 0.5 * kw, 0.97 - kw); key.color = c
    for ld in CARDS: ld.color = (c[0], c[1] + 0.005, c[2] + 0.01)
KMK = sorted((int(a.split(':')[0]), float(a.split(':')[1])) for a in arg('--kmulkeys', '').split(',') if ':' in a)   # key+cards strength multiplier, same curve
LSWEEP = [tuple(map(float, x.split('/'))) for x in arg('--lsweep', '').split(',') if '/' in x]                     # calibration: kw/mul pairs
CARD_E0 = [ld.energy for ld in CARDS]
def kmul_at(f):
    if not KMK or f < KMK[0][0]: return 1.0
    global EXPK
    sv = EXPK; EXPK = KMK; v = exp_off(f); EXPK = sv; return v
def set_mul(m):
    global KEY_E
    KEY_E = float(arg('--key', '520')) * m; key.energy = KEY_E
    for ld, e0 in zip(CARDS, CARD_E0): ld.energy = e0 * m
print('[p3r3] warmth keys', KWK, 'sweep', KWSWEEP, 'kmul keys', KMK, 'lsweep', LSWEEP, flush=True)
print('[p3r3] exposure base', EXP0, 'keys', EXPK, 'sweep', SWEEP, flush=True)
sc.cycles.volume_step_rate = float(arg('--vstep', '4.0')); sc.cycles.volume_max_steps = 256
sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 24

# ------------------------------------------------------------------ fix_DBC: the hero print (probe, set, per-frame quad for the comp)
from bpy_extras.object_utils import world_to_camera_view
def _print_faces():                                       # (poly index, slot) of the ROOM mesh's prints: side slots 0-2 and the back (-1)
    uvd = ROOM.uv_layers['UVMap'].data; out = []
    for p_ in ROOM.polygons:
        if p_.material_index == 8: out.append((p_.index, int(math.floor(sum(uvd[li].uv[0] for li in p_.loop_indices) / len(p_.loop_indices)))))
        elif p_.material_index == 0: out.append((p_.index, -1))
    return out
PFACES = _print_faces()
def _quad(o, pi):
    cam = sc.camera; rx, ry = sc.render.resolution_x, sc.render.resolution_y; pts = []
    for vi in ROOM.polygons[pi].vertices:
        w = o.matrix_world @ ROOM.vertices[vi].co; c = world_to_camera_view(sc, cam, w); pts.append((c.x * rx, (1 - c.y) * ry, c.z))
    return pts
def _visible(o, pi):                                       # a ray from the camera to the print's centre reaches it (through its own glass)
    dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera.matrix_world.translation
    ctr = o.matrix_world @ ROOM.polygons[pi].center; d = (ctr - cam); dist = d.length; d.normalize(); org = cam.copy()
    for _ in range(12):
        hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, org, d, distance=dist - (org - cam).length + 0.05)
        if not hit: return False
        if ob.name == o.name and (loc - ctr).length < 0.25: return True
        see_through = (not ob.visible_camera) or ob.hide_render or ob.name == HZ.name or (ob.type == 'MESH' and ob.data is ROOM and ob.data.polygons[idx].material_index == 3)
        if not see_through and ob.type == 'MESH' and len(ob.material_slots) and all(sl.material and sl.material.node_tree and not any(n.type == 'BSDF_PRINCIPLED' or n.type == 'EMISSION' for n in sl.material.node_tree.nodes) for sl in ob.material_slots): see_through = True
        if see_through: org = loc + d * 0.01; continue
        if _VDBG is not None and len(_VDBG) < 30: _VDBG.append((o.name, ob.name, round((loc - ctr).length, 2)))
        return False
    return False
_VDBG = []
def _area(q):
    return abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))) / 2
if arg('--probe'):
    a_, b_ = map(int, arg('--probe').split('-')); score = {}; cnt = {}
    print('[probe] res', sc.render.resolution_x, sc.render.resolution_y, 'cam', sc.camera.name, 'faces', PFACES, flush=True)
    for fr in range(a_, b_ + 1, 2):
        sc.frame_set(fr)
        for R in RING:
            o = R['o']
            if o.hide_render: cnt['hidden'] = cnt.get('hidden', 0) + 1; continue
            for pi, k_ in PFACES:
                q = _quad(o, pi)
                if min(c[2] for c in q) <= 0.1: cnt['behind'] = cnt.get('behind', 0) + 1; continue
                inside = sum(1 for c in q if 0 <= c[0] <= sc.render.resolution_x and 0 <= c[1] <= sc.render.resolution_y)
                if inside < 3: cnt['out'] = cnt.get('out', 0) + 1; continue
                ar = _area(q)
                if ar < 600: cnt['small'] = cnt.get('small', 0) + 1; continue
                vis = _visible(o, pi); cnt['vis' if vis else 'occl'] = cnt.get('vis' if vis else 'occl', 0) + 1
                score.setdefault((o.name, k_), []).append((fr, round(ar), int(vis), [tuple(round(v, 1) for v in c[:2]) for c in q]))
    print('[probe] counts', cnt, 'occluders', _VDBG, flush=True)
    best = sorted(score.items(), key=lambda kv: (-sum(x[2] for x in kv[1]), -sum(x[1] for x in kv[1])))[:40]
    json.dump([dict(name=k[0], hk=k[1], n=len(v), frames=v) for k, v in best], open(arg('--probeout'), 'w'), indent=0)
    for k, v in best[:40]: print('[probe]', k, 'frames', len(v), 'vis', sum(x[2] for x in v), 'first', v[0][0], 'last', v[-1][0], 'mean area', round(sum(x[1] for x in v) / len(v)), 'q', v[len(v) // 2][3], flush=True)
    sys.stdout.flush(); os._exit(0)
HERO = None
if arg('--hero'):
    hn, hk_ = arg('--hero').split(':'); HERO = (D.objects[hn], int(hk_))
    for o_ in D.objects:
        if o_.data is ROOM: o_['hero'] = 0.0; o_['hk'] = -9.0
    HERO[0]['hero'] = 1.0; HERO[0]['hk'] = float(HERO[1])
    sc.frame_set(int(arg('--heroposfr', '3942'))); pis_ = [pi for pi, k_ in PFACES if k_ == HERO[1]]
    hp_ = sum((HERO[0].matrix_world @ ROOM.polygons[pi].center for pi in pis_), Vector()) / len(pis_)
    for vd_ in LOCK_VD: vd_.inputs[1].default_value = tuple(hp_)
    print('[fix_DBC] hero', hn, 'slot', hk_, 'wave origin', tuple(round(c, 2) for c in hp_), 'lock nodes', len(LOCK_VD), flush=True)
def hero_dump(fr, outdir):                                 # fix_DBC: the hero print's corners in this frame (render px; for the reflection comp)
    if HERO is None: return
    pi_ = [pi for pi, k_ in PFACES if k_ == HERO[1]]
    qs = {str(pi): _quad(HERO[0], pi) for pi in pi_}
    jp = os.path.join(outdir, 'heroquad.json'); dj = json.load(open(jp)) if os.path.exists(jp) else {}
    dj[str(fr)] = dict(quads=qs, vis={str(pi): _visible(HERO[0], pi) for pi in pi_}, hidden=HERO[0].hide_render); json.dump(dj, open(jp, 'w'))

# ------------------------------------------------------------------ render
def render_frames(frs, outdir):
    os.makedirs(outdir, exist_ok=True); probe = os.path.join(outdir, 'probe.json')
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.quality = 95   # cut1: draft world frames as JPEG q95
    for fr in frs:
        if os.path.exists(os.path.join(outdir, f'{fr:05d}{TAG}.jpg')) and '--force' not in argv: print(f'[cut1] skip {fr} (exists)', flush=True); continue
        sc.frame_set(fr); box_ = P3.door_probe(sc)
        if box_: P3.write_probe(probe, fr, box_)
        sc.view_settings.exposure = EXP0 + exp_off(fr)
        for kws in KWSWEEP:                               # calibration: the same frame rendered at other warmths
            set_warm(kws); sc.render.filepath = os.path.join(outdir, f'{fr:05d}{TAG}_kw{kws:+.2f}.png'); bpy.ops.render.render(write_still=True)
            print(f'[p3r3] frame {fr} kw sweep {kws:+.2f}', flush=True)
        for kws, ms in LSWEEP:
            set_warm(kws); set_mul(ms); sc.frame_set(fr)     # frame_set re-runs the handler, which writes key.energy = KEY_E
            sc.render.filepath = os.path.join(outdir, f'{fr:05d}{TAG}_kw{kws:+.2f}_m{ms:.2f}.png'); bpy.ops.render.render(write_still=True)
            print(f'[p3r3] frame {fr} lsweep kw {kws:+.2f} mul {ms:.2f}', flush=True)
        set_warm(kw_at(fr)); set_mul(kmul_at(fr)); sc.frame_set(fr)
        sc.render.filepath = os.path.join(outdir, f'{fr:05d}{TAG}.jpg'); t0 = _time.time()
        bpy.ops.render.render(write_still=True)
        print(f'[p3r3] frame {fr} warmth {kw_at(fr):+.3f}', flush=True)
        print(f'[p3r3] frame {fr} exposure {sc.view_settings.exposure:.3f} (off {exp_off(fr):+.3f})', flush=True)
        for so in SWEEP:                                  # calibration: the same render saved at other exposure offsets (view transform only)
            sc.view_settings.exposure = EXP0 + so
            D.images['Render Result'].save_render(os.path.join(outdir, f'{fr:05d}{TAG}_e{so:+.2f}.png'), scene=sc)
        sc.view_settings.exposure = EXP0 + exp_off(fr)
        print(f'[p3f3] frame {fr} rendered in {_time.time() - t0:.1f} s door {box_}', flush=True)
        hero_dump(fr, outdir)
outdir = os.path.join(F3, arg('--dir') or arg('--out', 'stills'))          # fix_DBC: --dir (gpuq's collision gate takes --out for itself)
if '--dry' in argv:                                       # fix_DBC: build + hero + the quads of a few frames, no render
    os.makedirs(outdir, exist_ok=True)
    _dl = [x for x in arg('--dry').split(',') if x]; _dl = sum(([*range(int(x.split('-')[0]), int(x.split('-')[1]) + 1)] if '-' in x else [int(x)] for x in _dl), [])
    for fr in _dl: sc.frame_set(fr); hero_dump(fr, outdir); print('[dry] frame', fr, 'quad written', flush=True)
    print('[dry] ok', flush=True); sys.stdout.flush(); os._exit(0)
if '--colorcode' in argv:                                 # debug: room slots as flat emitters (print red, room walls green, glass blue, reveal/coffer yellow)
    for i_, colr in ((0, (1, 0, 0)), (4, (0, 1, 0)), (3, (0, 0, 1)), (1, (1, 1, 0))):
        mm = P3._new(f'cc{i_}')[0]; bb = [n for n in mm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; bb.inputs['Emission Color'].default_value = (*colr, 1); bb.inputs['Emission Strength'].default_value = 0.5
        if i_ == 3: bb.inputs['Alpha'].default_value = 0.15
        ROOM.materials[i_] = mm
if arg('--stills'): render_frames([int(x) for x in arg('--stills').split(',')], outdir)
elif arg('--rfr'):
    a_, b_ = map(int, arg('--rfr').split('-')); render_frames(range(a_, b_ + 1), outdir)
if arg('--dbgring'):                                      # debug: ring rooms near a y at a frame (z, hgt, scale, visible)
    fr_, yq = arg('--dbgring').split(','); sc.frame_set(int(fr_)); t_ = int(fr_) / FPS; scr_ = T.wall_scroll(t_)
    for R in RING:
        if abs(R['y'] - float(yq)) < 6 and R['side'] < 0:
            z = ((R['i'] * T.P + scr_) % (NR * T.P)) - T.P
            if z < 2 * T.P: print('[dbgring] y %.1f i %d z %.2f hgt %.2f scale %.3f hidden %s loc_z %.2f' % (R['y'], R['i'], z, T.TILE / 2 + z, R['o'].scale[0], R['o'].hide_render, R['o'].location.z))
    print('[dbgring] scroll speed m/s', round((T.wall_scroll(t_ + 0.5) - T.wall_scroll(t_ - 0.5)), 2)); sys.stdout.flush(); os._exit(0)
if arg('--dbgvis'):                                       # debug: which objects change visibility between two frames (no render)
    if '-' in arg('--dbgvis'):                            # a range: count big visibility toggles for every consecutive pair
        a0, a1 = map(int, arg('--dbgvis').split('-')); prev = None
        for f_ in range(a0, a1 + 1):
            sc.frame_set(f_); cur = {o.name: (o.hide_render, o.scale[0], tuple(round(v, 1) for v in o.location)) for o in D.objects if o.name.startswith('room')}
            if prev:
                n_on = sum(1 for k in cur if prev[k][0] and not cur[k][0] and cur[k][1] > 0.02); n_off = sum(1 for k in cur if not prev[k][0] and cur[k][0] and prev[k][1] > 0.02)
                if n_on or n_off:
                    tw = [k for k in cur if k.startswith('room_tw') and not cur[k][0]]
                    print('[dbgvis] %d: on %d off %d, twins visible %d' % (f_, n_on, n_off, len(tw)))
            prev = cur
        sys.stdout.flush(); os._exit(0)
    fa, fb = map(int, arg('--dbgvis').split(',')); st = {}
    for f_ in (fa, fb):
        sc.frame_set(f_); st[f_] = {o.name: (o.hide_render, tuple(round(v, 2) for v in o.location), tuple(round(v, 2) for v in o.scale)) for o in D.objects if o.type == 'MESH'}
    ch = [(n, st[fa][n], st[fb][n]) for n in st[fa] if st[fa][n][0] != st[fb][n][0] and (not st[fb][n][0] and st[fb][n][2][0] > 0.02 or not st[fa][n][0] and st[fa][n][2][0] > 0.02)]
    print('[dbgvis] visibility changes', len(ch))
    for c in ch[:60]: print('[dbgvis]', c)
    sys.stdout.flush()
    os._exit(0)
if arg('--dbgcam'):                                       # debug: look square at the right wall from the lane (no file kept beyond the test)
    fr = int(arg('--dbgcam')); sc.frame_set(fr)
    dc = D.cameras.new('dbg'); dc.lens = 24; dco = D.objects.new('dbg', dc); sc.collection.objects.link(dco); dco.rotation_mode = 'QUATERNION'
    yy = root.location.y - float(arg('--dbgdy', '8')); dco.location = (2.0, yy, 8.0); dco.rotation_quaternion = look_quat(dco.location, (-15.3, yy, 8.0), (0, 0, 1)); sc.camera = dco
    if arg('--dbgview') == 'up':                          # from the lane, looking up the corridor at the gantries
        dco.location = (0.0, root.location.y + 5, 3.0); dco.rotation_quaternion = look_quat(dco.location, (0.0, root.location.y - 120, 45.0), (0, 0, 1)); dc.lens = 20; dc.clip_end = 2000
    sc.render.use_motion_blur = False
    if '--dbgpanel' in argv:
        for i_, colr in ((0, (1, 0, 0)), (4, (0, 1, 0)), (3, (0, 0, 1))):
            mm = P3._new(f'dbg{i_}')[0]; bb = [n for n in mm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; bb.inputs['Emission Color'].default_value = (*colr, 1); bb.inputs['Emission Strength'].default_value = 1.0
            if i_ == 3: bb.inputs['Alpha'].default_value = 0.3
            ROOM.materials[i_] = mm
        print('[dbg] slots', [m_.name for m_ in ROOM.materials], 'faces per slot', [sum(1 for p_ in ROOM.polygons if p_.material_index == i_) for i_ in range(8)], flush=True)
    for R in RING:
        if R['side'] < 0 and abs(R['y'] - yy) < 6: o = R['o']; print('[dbg] ring', R['i'], o.name, tuple(round(v, 2) for v in o.location), tuple(round(v, 3) for v in o.scale), tuple(round(v, 3) for v in o.rotation_quaternion), o.hide_render, o.data.name, flush=True)
    others = [o for o in D.objects if o.type == 'MESH' and not o.hide_render and o.data.name != 'P3R_room' and abs(o.location.y - yy) < 30 and o.location.x < -14]
    print('[dbg] others near the right wall', [(o.name, tuple(round(v, 1) for v in o.location), tuple(round(v, 1) for v in o.dimensions)) for o in others][:20], flush=True)
    m = D.materials['P3R_img']; b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    print("[dbg] img", b.inputs["Emission Strength"].is_linked, flush=True)
    sc.render.filepath = os.path.join(outdir, f'dbg_{fr}{TAG}.png'); bpy.ops.render.render(write_still=True)
