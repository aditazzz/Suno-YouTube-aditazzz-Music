# refine_B2 (Cut 2, Dec 11): section B 1611-2426 in the finished look. exec'd inside wB_p3.py's globals, on top of cut1_B's hook (cutB.py up to
# its render section: the city hook, feed tiles, emission off, the landscape light swing). V3's timeline, camera, car path: untouched.
# What this adds (against ChatGPT #6/#7 and the viewer's wheel note):
#   1. real CC0 rock: Poly Haven cliff scans (coastal_cliff_01/02, namaqualand_cliff_01/02, rock_face_01) instanced as the canyon walls (two
#      rows, banded sandstone strata + desert varnish in the shader) and the coast cliffs; scaled scans as the salt-flat ranges and headlands
#   2. roadside: gravel shoulders, delineator posts, talus boulders, small-rock patches, dry scrub (rooibos, dry branches)
#   3. air: aerial perspective (distance haze) on every landscape surface; per-env light: canyon golden hour -> salt sunset -> coast blue hour
#   4. the car deep, not bright: car-only fills scaled down with the world light
#   5. the wheel macros: spokes read (short blur arc, slow forward step) instead of a grey disc; disc blur elsewhere capped at 1.25 periods
#   6. the story ring as real light: a gradient light ring round the right-rear tyre (65.15-66.25), drawn on like a new story
# Blender -b car_p4|p3.blend -P cut1/work/B/wB_p3.py -- --shot main --frames a-b --p3 <abs>/cutB2.py --list a-b[,c-d@env] --outdir <abs>
#          --spp 128 --res 1920 [--cpu --threads 6] [--dry] + cut1_B's light flags
import time as _tm2, random as _rnd2
import numpy as _np2
B2 = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/cut2/work/B2'
CB1 = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/cut1/work/B'
_srcB = open(os.path.join(CB1, 'cutB.py')).read()
exec(_srcB[:_srcB.index('# ------------------------------------------------------------------ D. render')])
print('[B2] cut1_B hook set up', round(_tm2.time() - t_start, 1), 's', flush=True)
from mathutils import Matrix as _M2
PHM = os.path.join(PH, 'models'); PHT = os.path.join(PH, 'textures')
def _col(k, d): return tuple(float(v) for v in arg(k, d).split(','))

# ------------------------------------------------------------------ 0. shader helpers
def _nd(N, ty, **kw):
    n = N.new(ty)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def _m(N, L, op, a, b=None, c=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def _mix(N, L, fac, a, b, blend='MIX'):
    n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = blend
    for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(v, (int, float)): sock.default_value = v
        elif isinstance(v, tuple): sock.default_value = (*v[:3], 1.0)
        else: L.new(v, sock)
    return n.outputs[2]
def _img(N, path, nc=False):
    t = N.new('ShaderNodeTexImage'); t.image = D.images.load(path, check_existing=True)
    if nc: t.image.colorspace_settings.name = 'Non-Color'
    return t

# ------------------------------------------------------------------ 1. aerial perspective: one shared group, values set per frame
HZG = D.node_groups.new('B2_haze', 'ShaderNodeTree')
HZG.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); HZG.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
_N, _L = HZG.nodes, HZG.links; _gi = _N.new('NodeGroupInput'); _go = _N.new('NodeGroupOutput')
_cd = _N.new('ShaderNodeCameraData'); HZ_D = _N.new('ShaderNodeValue'); HZ_D.outputs[0].default_value = 400.0
HZ_M = _N.new('ShaderNodeValue'); HZ_M.outputs[0].default_value = 0.0; HZ_C = _N.new('ShaderNodeRGB'); HZ_C.outputs[0].default_value = (0.5, 0.4, 0.4, 1)
_f = _m(_N, _L, 'MULTIPLY', _m(_N, _L, 'SUBTRACT', 1.0, _m(_N, _L, 'EXPONENT', _m(_N, _L, 'MULTIPLY', _m(_N, _L, 'DIVIDE', _cd.outputs['View Distance'], HZ_D.outputs[0]), -1.0))), HZ_M.outputs[0])
_em = _N.new('ShaderNodeEmission'); _L.new(HZ_C.outputs[0], _em.inputs['Color']); _em.inputs['Strength'].default_value = 1.0
_ms = _N.new('ShaderNodeMixShader'); _L.new(_f, _ms.inputs[0]); _L.new(_gi.outputs[0], _ms.inputs[1]); _L.new(_em.outputs[0], _ms.inputs[2]); _L.new(_ms.outputs[0], _go.inputs[0])
def add_haze(m):
    if m is None or not m.use_nodes or m.get('b2hz'): return
    outs = [n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL']
    if not outs: return
    out = next((n for n in outs if n.is_active_output), outs[0]); s = out.inputs['Surface']
    if not s.links: return
    src = s.links[0].from_socket; g = m.node_tree.nodes.new('ShaderNodeGroup'); g.node_tree = HZG
    m.node_tree.links.new(src, g.inputs[0]); m.node_tree.links.new(g.outputs[0], s); m['b2hz'] = 1

# ------------------------------------------------------------------ 2. the scan library (Poly Haven glTF, CC0): baked meshes, no objects left behind
SCAN = {}; BB = {}
DECI = {'coastal_cliff_01': 0.22, 'coastal_cliff_02': 0.11, 'namaqualand_cliff_01': 0.5, 'namaqualand_cliff_02': 0.4, 'namaqualand_boulder_02': 0.3,
        'namaqualand_boulder_04': 0.4, 'namaqualand_boulder_05': 0.3, 'sand_rocks_small_01': 0.08}
CACHE = os.path.join(B2, 'cache'); os.makedirs(CACHE, exist_ok=True)
def b2_import(name):
    cp = os.path.join(CACHE, '%s_d%s.blend' % (name, str(round(DECI.get(name, 1.0) * fa('--deci', '1.0'), 3))))
    if os.path.exists(cp) and '--nocache' not in argv:
        with D.libraries.load(cp, link=False) as (src_, dst_): dst_.meshes = list(src_.meshes)
        out = [m for m in dst_.meshes if m is not None]
        for me in out:
            me.use_fake_user = True; co = _np2.empty(len(me.vertices) * 3, dtype=_np2.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); BB[me.name] = (co.min(0), co.max(0))
        return out
    out = b2_import_src(name)
    try: D.libraries.write(cp, set(out), fake_user=True, path_remap='ABSOLUTE')
    except Exception as ex: print('[B2] cache write failed', name, ex, flush=True)
    return out
def b2_import_src(name):
    fp = os.path.join(PHM, name, name + '.gltf'); before = set(D.objects)
    bpy.ops.import_scene.gltf(filepath=fp)
    new = [o for o in D.objects if o not in before]; out = []
    for o in new:
        if o.type == 'MESH':
            me = o.data.copy(); me.transform(o.matrix_world); me.use_fake_user = True; out.append(me)
    for o in new: D.objects.remove(o, do_unlink=True)
    r = DECI.get(name, 1.0) * fa('--deci', '1.0')
    if r < 0.999:                                         # fewer triangles (the normal maps keep the surface detail): BVH and memory per frame
        dg = C.evaluated_depsgraph_get(); out2 = []
        for me in out:
            ot = D.objects.new('b2_tmp', me); sc.collection.objects.link(ot); md = ot.modifiers.new('dec', 'DECIMATE'); md.ratio = r
            C.view_layer.update(); ev = ot.evaluated_get(C.evaluated_depsgraph_get()); m2 = D.meshes.new_from_object(ev); m2.name = me.name + '_d'
            m2.use_fake_user = True; D.objects.remove(ot, do_unlink=True); out2.append(m2)
        out = out2
    for me in out:
        co = _np2.empty(len(me.vertices) * 3, dtype=_np2.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        BB[me.name] = (co.min(0), co.max(0))
    return out
for _n in ('coastal_cliff_01', 'coastal_cliff_02', 'namaqualand_cliff_01', 'namaqualand_cliff_02', 'rock_face_01', 'namaqualand_boulder_02',
           'namaqualand_boulder_04', 'namaqualand_boulder_05', 'sand_rocks_small_01', 'wild_rooibos_bush', 'dry_branches_medium_01'):
    try: SCAN[_n] = b2_import(_n)
    except Exception as ex: print('[B2] import failed', _n, ex, flush=True); SCAN[_n] = []
for _n in ('namaqualand_boulder_02', 'namaqualand_boulder_04', 'namaqualand_boulder_05', 'sand_rocks_small_01', 'wild_rooibos_bush', 'dry_branches_medium_01'):
    for me in SCAN[_n]:                                  # small props: origin at the bottom centre
        lo, hi = BB[me.name]; me.transform(_M2.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
        BB[me.name] = (lo - _np2.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]), hi - _np2.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]))
print('[B2] scans', {k: [(m.name, len(m.polygons)) for m in v] for k, v in SCAN.items()}, flush=True)

# rock shader on a scan: its own albedo detail (luminance) under our tones; sandstone strata by height in the set, desert varnish streaks, dusty ledges
def b2_rock_variant(me, name, stops, period, varnish, dust, lumk=2.0):
    me2 = me.copy(); me2.name = name; me2.use_fake_user = True
    for i, m0 in enumerate(list(me2.materials)):
        if m0 is None: continue
        m = m0.copy(); m.name = name + '_m%d' % i; N, L = m.node_tree.nodes, m.node_tree.links
        b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = b.inputs['Base Color']
        src = bc.links[0].from_socket if bc.is_linked else None
        tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
        a_s = N.new('ShaderNodeAttribute'); a_s.attribute_type = 'OBJECT'; a_s.attribute_name = 'b2s'
        a_z = N.new('ShaderNodeAttribute'); a_z.attribute_type = 'OBJECT'; a_z.attribute_name = 'b2z'
        a_p = N.new('ShaderNodeAttribute'); a_p.attribute_type = 'OBJECT'; a_p.attribute_name = 'b2p'
        zr = _m(N, L, 'MULTIPLY_ADD', sp.outputs['Z'], a_s.outputs['Fac'], a_z.outputs['Fac'])
        no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 0.05; no.inputs['Detail'].default_value = 3.0
        mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], no.inputs['Vector'])
        zw = _m(N, L, 'ADD', _m(N, L, 'ADD', zr, _m(N, L, 'MULTIPLY', _m(N, L, 'SUBTRACT', no.outputs['Fac'], 0.5), 6.0)), _m(N, L, 'MULTIPLY', a_p.outputs['Fac'], 37.0))
        ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'EASE'
        els = ramp.color_ramp.elements; els[0].position = 0.0; els[0].color = (*stops[0][1], 1.0); els[1].position = 1.0; els[1].color = (*stops[-1][1], 1.0)
        for pos, c in stops[1:-1]: e = els.new(pos); e.color = (*c, 1.0)
        L.new(_m(N, L, 'FRACT', _m(N, L, 'DIVIDE', zw, period)), ramp.inputs['Fac'])
        tone = ramp.outputs['Color']
        if src is not None:
            bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs[0]); lum = _m(N, L, 'MINIMUM', _m(N, L, 'MULTIPLY', bw.outputs[0], lumk), 1.25)
            cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.blend_type = 'MULTIPLY'; cm.inputs[0].default_value = 1.0
            L.new(tone, cm.inputs[6]); cl = N.new('ShaderNodeCombineColor'); [L.new(lum, cl.inputs[k]) for k in range(3)]; L.new(cl.outputs[0], cm.inputs[7]); col = cm.outputs[2]
        else: col = tone
        # desert varnish: dark vertical streaks (noise stretched along z)
        vn = N.new('ShaderNodeTexNoise'); vn.inputs['Scale'].default_value = 1.0; vn.inputs['Detail'].default_value = 2.0
        vm = N.new('ShaderNodeMapping'); vm.inputs['Scale'].default_value = (0.9, 0.9, 0.06); L.new(tc.outputs['Object'], vm.inputs['Vector']); L.new(vm.outputs['Vector'], vn.inputs['Vector'])
        vk = _m(N, L, 'MULTIPLY', _m(N, L, 'MAXIMUM', _m(N, L, 'SUBTRACT', vn.outputs['Fac'], 0.52), 0.0), 4.0 * varnish)
        col = _mix(N, L, _m(N, L, 'MINIMUM', vk, 0.6), col, (0.05, 0.035, 0.03))
        # dust on the ledges (world-up faces)
        geo = N.new('ShaderNodeNewGeometry'); gz = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], gz.inputs[0])
        ledge = _m(N, L, 'MULTIPLY', _m(N, L, 'MAXIMUM', _m(N, L, 'SUBTRACT', gz.outputs['Z'], 0.72), 0.0), 3.0 * dust)
        col = _mix(N, L, _m(N, L, 'MINIMUM', ledge, 0.7), col, stops[1][1])
        L.new(col, bc)
        b.inputs['Metallic'].default_value = 0.0
        if b.inputs['Roughness'].is_linked:
            rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.78; rr.inputs['To Max'].default_value = 1.0
            L.new(b.inputs['Roughness'].links[0].from_socket, rr.inputs['Value']); L.new(rr.outputs['Result'], b.inputs['Roughness'])
        else: b.inputs['Roughness'].default_value = 0.9
        add_haze(m); me2.materials[i] = m
    return me2
CANY_STOPS = [(0.00, (0.62, 0.30, 0.17)), (0.18, (0.80, 0.55, 0.36)), (0.34, (0.58, 0.24, 0.13)), (0.52, (0.70, 0.40, 0.22)),
              (0.66, (0.40, 0.17, 0.10)), (0.80, (0.84, 0.62, 0.42)), (1.00, (0.62, 0.30, 0.17))]
COAST_STOPS = [(0.00, (0.24, 0.22, 0.20)), (0.30, (0.34, 0.31, 0.27)), (0.55, (0.20, 0.19, 0.18)), (0.80, (0.30, 0.27, 0.24)), (1.00, (0.24, 0.22, 0.20))]
MTN_STOPS = [(0.00, (0.30, 0.18, 0.14)), (0.35, (0.40, 0.26, 0.19)), (0.70, (0.24, 0.15, 0.12)), (1.00, (0.30, 0.18, 0.14))]
VAR = {}
for _n in ('coastal_cliff_01', 'coastal_cliff_02', 'namaqualand_cliff_01', 'namaqualand_cliff_02', 'rock_face_01'):
    if not SCAN[_n]: continue
    VAR[('cany', _n)] = b2_rock_variant(SCAN[_n][0], 'B2_cany_' + _n, CANY_STOPS, fa('--strata', '11.0'), 1.0, 1.0)
for _n in ('coastal_cliff_01', 'coastal_cliff_02'):
    if SCAN[_n]: VAR[('coast', _n)] = b2_rock_variant(SCAN[_n][0], 'B2_coast_' + _n, COAST_STOPS, 7.0, 0.8, 0.5)
for _n in ('coastal_cliff_02', 'namaqualand_cliff_02'):
    if SCAN[_n]: VAR[('mtn', _n)] = b2_rock_variant(SCAN[_n][0], 'B2_mtn_' + _n, MTN_STOPS, 60.0, 0.3, 0.6, 1.6)
    if SCAN[_n]: VAR[('mtnc', _n)] = b2_rock_variant(SCAN[_n][0], 'B2_mtnc_' + _n, [(0.0, (0.07, 0.07, 0.08)), (0.5, (0.11, 0.10, 0.11)), (1.0, (0.07, 0.07, 0.08))], 60.0, 0.2, 0.2, 1.4)
for _n in ('namaqualand_boulder_02', 'namaqualand_boulder_04', 'namaqualand_boulder_05', 'sand_rocks_small_01'):
    for i, me in enumerate(SCAN[_n]): VAR[('cany', _n)] = b2_rock_variant(me, 'B2_canyb_' + _n, CANY_STOPS[1:4], 3.0, 0.5, 0.4, 2.2); VAR[('coast', _n)] = b2_rock_variant(me, 'B2_coastb_' + _n, COAST_STOPS, 3.0, 0.4, 0.3)
for _n in ('wild_rooibos_bush', 'dry_branches_medium_01'):
    for me in SCAN[_n]:
        for m in me.materials: add_haze(m)
print('[B2] rock variants', len(VAR), flush=True)

# ------------------------------------------------------------------ 3. placing: walls (rows of scans facing the road), props
NEWOBJ = []
def place(me, cl, rootobj, loc, rotz, scl, b2p=0.0):
    o = D.objects.new('b2_' + me.name, me); cl.objects.link(o); o.parent = rootobj
    o.location = loc; o.rotation_euler = (0.0, 0.0, rotz); o.scale = scl
    o['b2s'] = float(scl[2]); o['b2z'] = float(loc[2]); o['b2p'] = float(b2p); NEWOBJ.append(o); return o
def wall(side, s0, s1, kinds, inner, scl, cl, rootobj, rnd, zbase=0.0, step=(0.55, 0.8), beyond=None, facing='side'):
    """a row of scans along the road (world y = -s); side +1 = +x, faces the road; returns the objects"""
    s = s0; objs = []
    while s < s1:
        nm = rnd.choice(kinds); me = VAR[nm]
        lo, hi = BB[SCAN[nm[1]][0].name]; k = rnd.uniform(*scl); kz = k * rnd.uniform(0.85, 1.3); flip = rnd.choice((-1, 1))
        Lm = (hi[0] - lo[0]) * k; xin = inner + rnd.uniform(0.0, 3.0)
        if side > 0: rz = -math.pi / 2; X0 = xin - k * lo[1]          # model -Y (the scanned face) -> world -X
        else: rz = math.pi / 2; X0 = -xin + k * lo[1]                  # model -Y -> world +X
        mid = s + Lm / 2; cx = (lo[0] + hi[0]) / 2 * k * flip
        Y0 = -mid + (cx if side > 0 else -cx)
        o = place(me, cl, rootobj, (X0, Y0, zbase - k * 0.9), rz + rnd.uniform(-0.006, 0.006), (k * flip, k, kz), rnd.random())
        objs.append(o)
        if beyond is not None and s > beyond: BEYOND.append(o)
        s += Lm * rnd.uniform(*step)
    return objs
RND = _rnd2.Random(int(fa('--seed', '7')))
SP = T.S_PORTAL
CYA, CYB = 640.0, T.S_PORTAL + 520.0                      # V3's canyon span (own names: the city hook's CY0/CY1 are its y range)
COA, COB = T.s_feed(69.3) - 40, T.s_feed(81.2) + 520      # V3's coast span
print('[B2] spans canyon', CYA, round(CYB), 'coast', round(COA), round(COB), flush=True)
# --- the canyon: hide V3's boxes; two rows of scans each side
nh = 0
for cl_ in (CANY, COAST):
    for o in list(cl_.objects):
        if o.type == 'MESH' and o.name.startswith(('rock', 'cliff', 'boulder')):
            cl_.objects.unlink(o); nh += 1
BEYOND[:] = []
CW = [('cany', 'coastal_cliff_01'), ('cany', 'coastal_cliff_02'), ('cany', 'namaqualand_cliff_02'), ('cany', 'coastal_cliff_02')]
CW = [k for k in CW if k in VAR]
for side in (-1, 1):
    wall(side, CYA - 60, CYB, CW, fa('--inner', '12.5'), (2.6, 3.4), CANY, cany_root, RND, beyond=SP - 8)
    wall(side, CYA - 60, CYB, CW, fa('--inner2', '30'), (4.2, 5.6), CANY, cany_root, RND, zbase=0.0, step=(0.5, 0.7), beyond=SP - 8)
# --- the coast: cliffs on the +x side (the car's left), real coastal scans; far headlands across the sea
KW = [k for k in (('coast', 'coastal_cliff_01'), ('coast', 'coastal_cliff_02')) if k in VAR]
wall(1, COA - 40, COB, KW, fa('--coastin', '12.0'), (2.4, 3.2), COAST, coast_root, RND)
wall(1, COA - 40, COB, KW, 30.0, (4.0, 5.2), COAST, coast_root, RND, step=(0.5, 0.7))
for o in list(COAST.objects):
    if o.name.startswith('headland'): COAST.objects.unlink(o)
MW = [k for k in (('mtn', 'coastal_cliff_02'), ('mtn', 'namaqualand_cliff_02'), ('mtn', 'namaqualand_cliff_02')) if k in VAR]
MWC = [('mtnc', k[1]) for k in MW if ('mtnc', k[1]) in VAR]
wall(-1, COA - 900, COB + 2500, MWC, 850.0, (9.0, 14.0), COAST, coast_root, RND, zbase=-12.0, step=(0.6, 0.9))
wall(-1, COA - 900, COB + 2500, MWC, 1500.0, (14.0, 20.0), COAST, coast_root, RND, zbase=-12.0, step=(0.6, 0.9))
# --- the salt flat: V3's flat ridge strips -> scaled scans as the ranges (left, right, ahead)
for o in list(SALT.objects):
    if o.name.startswith('ridge'): SALT.objects.unlink(o)
for side, inn in ((-1, 950.0), (1, 1100.0), (-1, 1700.0), (1, 1900.0)):
    wall(side, SP - 400, SP + 3200, MW, inn, (10.0, 18.0) if inn < 1500 else (16.0, 26.0), SALT, salt_root, RND, zbase=-2.0, step=(0.6, 0.9))
def ahead_row(y, x0, x1, scl, cl, rootobj):
    x = x0
    while x < x1:
        nm = RND.choice(MW); lo, hi = BB[SCAN[nm[1]][0].name]; k = RND.uniform(*scl); kz = k * RND.uniform(0.45, 1.5)
        Lm = (hi[0] - lo[0]) * k
        place(VAR[nm], cl, rootobj, (x + Lm / 2, y + k * lo[1], -2.0 - k * 0.6), math.pi + RND.uniform(-0.1, 0.1), (k, k, kz), RND.random())   # model -Y -> world +Y (faces back toward the road)
        x += Lm * RND.uniform(0.6, 0.85)
ahead_row(-(SP + 3000), -2600, 2600, (14.0, 22.0), SALT, salt_root)
def range_mat(name, tint, rough_tex='aerial_rocks_02'):
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.012, 0.012, 0.012); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    dt = _img(N, os.path.join(PHT, rough_tex, f'{rough_tex}_diff_2k.jpg')); dt.projection = 'BOX'; dt.projection_blend = 0.4; L.new(mp.outputs['Vector'], dt.inputs['Vector'])
    geo = N.new('ShaderNodeNewGeometry'); gz = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], gz.inputs[0])
    flat = _m(N, L, 'MINIMUM', _m(N, L, 'MULTIPLY', _m(N, L, 'MAXIMUM', _m(N, L, 'SUBTRACT', gz.outputs['Z'], 0.80), 0.0), 6.0), 1.0)
    c = _mix(N, L, 1.0, dt.outputs['Color'], tint, 'MULTIPLY'); c = _mix(N, L, flat, c, tuple(min(1.0, v * 1.35) for v in tint))
    L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.95; add_haze(m); return m
def mountain_range(name, p0, p1, depth, hmax, seed, m, cl, rootobj, z0=-2.0, nu=360, nv=48):
    """a ridged range from p0 to p1 (x, y), depth across; peaks up to hmax (numpy heights, one mesh)"""
    rs = _np2.random.RandomState(seed); p0 = _np2.array(p0, float); p1 = _np2.array(p1, float); ax = p1 - p0; Lr = float(_np2.linalg.norm(ax)); ax /= Lr; nx = _np2.array([-ax[1], ax[0]])
    u = _np2.linspace(0, 1, nu)[:, None]; v = _np2.linspace(-0.5, 0.5, nv)[None, :]
    ridge = _np2.zeros((nu, 1)); amp = 1.0; fr = 2.0
    for k in range(6):
        ridge += amp * (1.0 - _np2.abs(_np2.sin(fr * _np2.pi * u + rs.uniform(0, 6.3)))) ** 2; amp *= 0.5; fr *= 2.1
    ridge = ridge / ridge.max(); env_ = _np2.clip(_np2.sin(_np2.pi * u) * 1.6, 0, 1) ** 0.5
    off = 0.18 * _np2.sin(3.0 * _np2.pi * u + rs.uniform(0, 6.3))                       # the crest wanders across the depth
    prof = _np2.clip(1.0 - (_np2.abs(v - off) / 0.5) ** 1.4, 0, 1)
    rough = 0.12 * _np2.sin(37 * u + 11 * v + rs.uniform(0, 6.3)) * _np2.sin(23 * v - 7 * u)
    h = hmax * (0.25 + 0.75 * ridge) * env_ * prof * (1 + rough)
    P = p0[None, None, :] + (u * Lr)[..., None] * ax[None, None, :] + (v * depth)[..., None] * nx[None, None, :]
    import bmesh as _bm
    bm = _bm.new(); vs = [[bm.verts.new((float(P[i, j, 0]), float(P[i, j, 1]), float(z0 + h[i, j]))) for j in range(nv)] for i in range(nu)]
    for i in range(nu - 1):
        for j in range(nv - 1): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(m); o = D.objects.new(name, me); cl.objects.link(o); o.parent = rootobj; NEWOBJ.append(o); return o
RM_SALT = range_mat('B2_range_salt', _col('--rangesa', '0.42,0.28,0.24'))
RM_SEA = range_mat('B2_range_sea', _col('--rangeco', '0.10,0.10,0.11'))
for o in [o for o in SALT.objects if o.name.startswith('b2_B2_mtn')]: SALT.objects.unlink(o)       # the scaled-scan mesas: replaced by ranges
for i, (p0, p1, dp, hm) in enumerate((((-1300, -(SP - 600)), (-1100, -(SP + 3400)), 700, 260), ((1500, -(SP - 400)), (1250, -(SP + 3400)), 800, 330),
                                      ((-2600, -(SP + 3300)), (2600, -(SP + 3500)), 900, 380), ((-2300, -(SP + 900)), (-2500, -(SP + 4200)), 900, 420))):
    mountain_range(f'b2_range_salt{i}', p0, p1, dp, hm, 21 + i, RM_SALT, SALT, salt_root)
for o in [o for o in COAST.objects if o.name.startswith('b2_B2_mtnc')]: COAST.objects.unlink(o)
for i, (x, dp, hm) in enumerate(((-900, 500, 150), (-1500, 700, 230))):
    mountain_range(f'b2_range_sea{i}', (x, -(COA - 900)), (x - 150, -(COB + 2600)), dp, hm, 41 + i, RM_SEA, COAST, coast_root, z0=-14.0)
print('[B2] walls placed; V3 boxes hidden', nh, 'new', len(NEWOBJ), flush=True)

# --- the floor: V3's sand -> red terrain scan texture; gravel shoulders; scrub, talus, delineators
def swap_tex(mname, tname, scale):
    m = D.materials.get(mname)
    if not m: return
    N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    for n in N:
        if n.type == 'TEX_IMAGE' and n.image and '_diff' in n.image.name:
            n.image = D.images.load(os.path.join(PHT, tname, f'{tname}_diff_2k.jpg'), check_existing=True)
            v = n.inputs['Vector'].links[0].from_node if n.inputs['Vector'].is_linked else None
            if v and v.type == 'MAPPING': v.inputs['Scale'].default_value = (scale, scale, scale)
            nt = _img(N, os.path.join(PHT, tname, f'{tname}_nor_gl_2k.jpg'), True); nt.projection = n.projection; nt.projection_blend = n.projection_blend
            if n.inputs['Vector'].is_linked: L.new(n.inputs['Vector'].links[0].from_socket, nt.inputs['Vector'])
            nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0; L.new(nt.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], b.inputs['Normal'])
            break
    add_haze(m)
swap_tex('B_sand', 'terrain_red_01', fa('--sandsc', '0.35'))
swap_tex('B_verge', 'dry_riverbed_rock', 0.3)
def gravel_mat():
    m = D.materials.new('B2_gravel'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    ts = [_img(N, os.path.join(PHT, 'gravel_road', f'gravel_road_{k}_2k.jpg'), k != 'diff') for k in ('diff', 'rough', 'nor_gl')]
    for t_ in ts: L.new(mp.outputs['Vector'], t_.inputs['Vector'])
    L.new(_mix(N, L, 1.0, ts[0].outputs['Color'], _col('--gravtint', '0.92,0.78,0.66'), 'MULTIPLY'), b.inputs['Base Color'])
    L.new(ts[1].outputs['Color'], b.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); L.new(ts[2].outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], b.inputs['Normal'])
    add_haze(m); return m
GRAV = gravel_mat()
for x0_, x1_ in ((7.5, 9.7), (-9.7, -7.5)):
    o = plane('b2_shoulder', x0_, x1_, 0.024, GRAV, y0=-CYB, y1=-(CYA - 80)); to_c(o, CANY, cany_root)
o = plane('b2_shoulder_c', 7.5, 9.7, 0.032, GRAV, y0=-COB, y1=-COA); to_c(o, COAST, coast_root)
o = plane('b2_shoulder_cr', -9.5, -7.5, 0.032, GRAV, y0=-COB, y1=-COA); to_c(o, COAST, coast_root)
# delineator posts: white flexible post, amber retro-reflector (glossy, not a light)
def deli_mesh():
    import bmesh as _bm
    bm = _bm.new(); r = _bm.ops.create_cube(bm, size=1.0); _bm.ops.scale(bm, verts=bm.verts, vec=(0.09, 0.05, 1.1)); _bm.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.55))
    me = D.meshes.new('b2_deli'); bm.to_mesh(me); bm.free()
    bm = _bm.new(); _bm.ops.create_cube(bm, size=1.0); _bm.ops.scale(bm, verts=bm.verts, vec=(0.075, 0.012, 0.17)); _bm.ops.translate(bm, verts=bm.verts, vec=(0, 0.0, 0.93))
    me2 = D.meshes.new('b2_deli_refl'); bm.to_mesh(me2); bm.free()
    pm = D.materials.new('B2_deli_post'); pm.use_nodes = True; pb = pm.node_tree.nodes['Principled BSDF']; pb.inputs['Base Color'].default_value = (0.78, 0.78, 0.76, 1); pb.inputs['Roughness'].default_value = 0.45
    rm_ = D.materials.new('B2_deli_refl'); rm_.use_nodes = True; rb = rm_.node_tree.nodes['Principled BSDF']; rb.inputs['Base Color'].default_value = (0.95, 0.45, 0.04, 1); rb.inputs['Roughness'].default_value = 0.12
    try: rb.inputs['Coat Weight'].default_value = 1.0
    except Exception: pass
    add_haze(pm); add_haze(rm_); me.materials.append(pm); me2.materials.append(rm_); return me, me2
DM, DR = deli_mesh()
def delineators(cl, rootobj, sides, s0, s1, every, x):
    s = s0
    while s < s1:
        for sd in sides:
            for me in (DM, DR):
                o = D.objects.new('b2_deli', me); cl.objects.link(o); o.parent = rootobj; o.location = (sd * x, -s, 0.0); o.rotation_euler = (0, 0, 0 if sd > 0 else math.pi)
        s += every
delineators(CANY, cany_root, (-1, 1), CYA - 60, CYB, fa('--deli', '32'), 9.0)
delineators(COAST, coast_root, (1,), COA, COB, 32.0, 9.0)
delineators(SALT, salt_root, (-1, 1), SP - 200, SP + 2400, 48.0, 8.4)
def scatter(cl, rootobj, sides, s0, s1, kinds, every, xr, scl, rnd, beyond=None, rotx=False):
    s = s0
    while s < s1:
        sd = rnd.choice(sides); nm = rnd.choice(kinds); mes = SCAN[nm[1]] if nm[0] == 'raw' else [VAR[nm]]
        me = rnd.choice(mes); k = rnd.uniform(*scl)
        o = place(me, cl, rootobj, (sd * rnd.uniform(*xr), -s - rnd.uniform(0, every), -0.04 * k), rnd.uniform(0, 2 * math.pi), (k, k, k * rnd.uniform(0.8, 1.2)), rnd.random())
        if beyond is not None and s > beyond: BEYOND.append(o)
        s += every * rnd.uniform(0.4, 1.0)
BOUL = [k for k in (('cany', 'namaqualand_boulder_02'), ('cany', 'namaqualand_boulder_04'), ('cany', 'namaqualand_boulder_05')) if k in VAR]
BOULC = [('coast', k[1]) for k in BOUL if ('coast', k[1]) in VAR]
SCRUB = [('raw', 'wild_rooibos_bush'), ('raw', 'dry_branches_medium_01')]
if BOUL:
    scatter(CANY, cany_root, (-1, 1), CYA - 60, CYB, BOUL, 7.0, (11.0, 16.0), (0.8, 2.6), RND, beyond=SP - 8)          # talus at the wall foot
    scatter(CANY, cany_root, (-1, 1), CYA - 60, CYB, BOUL, 26.0, (10.2, 12.0), (0.3, 0.8), RND, beyond=SP - 8)         # strays near the shoulder
if ('cany', 'sand_rocks_small_01') in VAR:
    scatter(CANY, cany_root, (-1, 1), CYA - 60, CYB, [('cany', 'sand_rocks_small_01')], 16.0, (10.6, 13.0), (0.7, 1.1), RND, beyond=SP - 8)
scatter(CANY, cany_root, (-1, 1), CYA - 60, CYB, SCRUB, 4.0, (10.0, 14.5), (0.7, 1.4), RND, beyond=SP - 8)
if BOULC: scatter(COAST, coast_root, (1,), COA, COB, BOULC, 9.0, (10.5, 15.0), (0.6, 2.2), RND)
scatter(COAST, coast_root, (1,), COA, COB, SCRUB, 3.5, (10.0, 15.5), (0.6, 1.3), RND)
print('[B2] roadside placed; objects now', len(NEWOBJ), flush=True)
for m_ in ('B_salt', 'B_sea', 'B_road', 'B_verge', 'B_cslab', 'B_guard', 'B_reflector', 'CB_rock_coast', 'CB_rock_canyon'):
    add_haze(D.materials.get(m_))
for o in list(CANY.objects) + [ROAD]:
    for sl in o.material_slots: add_haze(sl.material)

# ------------------------------------------------------------------ 4. the story ring as light: a gradient ring round the right-rear tyre (65.15-66.25)
RRH = corner['RR'][0]; _lh = root.matrix_world.inverted() @ RRH.matrix_world.translation
RING_SIDE = 1.0 if _lh.x > 0 else -1.0
def ring_obj():
    import bmesh as _bm
    bm = _bm.new(); R0 = R_AXLE['R'] + fa('--ringgap', '0.035'); r0 = fa('--ringw', '0.010'); n0, n1 = 160, 12
    rows = []
    for i in range(n0):
        a = 2 * math.pi * i / n0; ca, sa = math.cos(a), math.sin(a); row = []
        for j in range(n1):
            b_ = 2 * math.pi * j / n1; rr = R0 + r0 * math.cos(b_)
            row.append(bm.verts.new((r0 * math.sin(b_), rr * ca, rr * sa)))
        rows.append(row)
    for i in range(n0):
        for j in range(n1): bm.faces.new((rows[i][j], rows[(i + 1) % n0][j], rows[(i + 1) % n0][(j + 1) % n1], rows[i][(j + 1) % n1]))
    me = D.meshes.new('b2_storyring'); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    m = D.materials.new('B2_storyring'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; out = N['Material Output']
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    ang = _m(N, L, 'DIVIDE', _m(N, L, 'ADD', _m(N, L, 'ARCTAN2', sp.outputs['Z'], sp.outputs['Y']), math.pi), 2 * math.pi)        # 0..1 round the ring
    ramp = N.new('ShaderNodeValToRGB'); els = ramp.color_ramp.elements; els[0].position = 0.0; els[0].color = (1.0, 0.62, 0.12, 1); els[1].position = 1.0; els[1].color = (0.62, 0.10, 1.0, 1)
    e = els.new(0.5); e.color = (1.0, 0.05, 0.38, 1); els[0].color = (1.0, 0.45, 0.02, 1); els[1].color = (0.45, 0.05, 1.0, 1)
    L.new(_m(N, L, 'ABSOLUTE', _m(N, L, 'SUBTRACT', _m(N, L, 'MULTIPLY', _m(N, L, 'FRACT', _m(N, L, 'ADD', ang, 0.125)), 2.0), 1.0)), ramp.inputs['Fac'])
    global RING_DRAW, RING_E
    RING_DRAW = N.new('ShaderNodeValue'); RING_DRAW.outputs[0].default_value = 0.0; RING_E = N.new('ShaderNodeValue'); RING_E.outputs[0].default_value = 0.0
    on = _m(N, L, 'LESS_THAN', _m(N, L, 'FRACT', _m(N, L, 'ADD', _m(N, L, 'SUBTRACT', 1.0, ang), 0.25)), RING_DRAW.outputs[0])
    em = N.new('ShaderNodeEmission'); L.new(ramp.outputs['Color'], em.inputs['Color']); L.new(_m(N, L, 'MULTIPLY', on, RING_E.outputs[0]), em.inputs['Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); L.new(on, ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs['Surface']); me.materials.append(m)
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    o = D.objects.new('b2_storyring', me); sc.collection.objects.link(o); o.parent = RRH
    o.matrix_parent_inverse = _M2.Identity(4)
    o.location = (RING_SIDE * fa('--ringx', '0.13'), 0.0, 0.0)
    try: o.visible_shadow = False
    except Exception: pass
    return o
STORY = ring_obj()
def ring_state(t):
    a0, a1 = T.T_RING0, T.T_RING1
    draw = T.smooth(a0 - 0.10, a0 + 0.30, t)                       # draws on round the tyre like a new story loading
    fade = 1.0 - T.smooth(a1 - 0.30, a1 + 0.05, t)
    RING_DRAW.outputs[0].default_value = draw + 0.002 if draw > 0 else 0.0
    RING_E.outputs[0].default_value = fa('--ringE', '1.0') * fade
    STORY.hide_render = draw <= 0.0 or fade <= 0.0

# ------------------------------------------------------------------ 5. wheels: spokes read in the macros; elsewhere a clean disc (>= 1.25 spoke periods of blur)
PER = math.radians(72.0)
MACROS = [(int(a), int(b)) for a, b in (p.split('-') for p in arg('--macros', '1928-2004,2232-2396').split(','))]
WRAMP = fa('--wramp', '8')
def wheel_w(fr):
    w = 0.0
    for a, b in MACROS:
        if a <= fr <= b: w = max(w, min(1.0, (fr - a) / WRAMP, (b - fr) / WRAMP))
    return max(0.0, w)
def _lin(idb):
    ad = getattr(idb, 'animation_data', None)
    if not (ad and ad.action): return
    try: fcs = list(ad.action.fcurves)
    except Exception: fcs = [fc for lay in getattr(ad.action, 'layers', []) for st in lay.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
WSTEP = math.radians(fa('--wstep', '11')); WARC = math.radians(fa('--warc', '16'))
def _wstep(fr, R): return (T.car_s((fr + 1) / FPS) - T.car_s((fr - 1) / FPS)) / 2.0 / R
def wheel_angle(fr, R):
    """a pure function of the frame (never of the job's range): inside a macro window the angle accumulates from the window's start"""
    for a, b in MACROS:
        if a <= fr <= b:
            A = T.car_s(a / FPS) / R
            for g in range(a + 1, fr + 1):
                w = wheel_w(g); A += _wstep(g, R) * (1 - w) + WSTEP * w
            return A
    return T.car_s(fr / FPS) / R
for c, (hub, steer, spin) in corner.items():
    R = R_AXLE['F' if c[0] == 'F' else 'R']; loc0 = tuple(spin.location)
    spin.animation_data_clear(); spin.location = loc0
    for fr in range(k0, k1 + 1):
        st = _wstep(fr, R); arc_t = 0.5 * st if st <= 0.2 * PER else 1.25 * PER
        w = wheel_w(fr); A = wheel_angle(fr, R); arc = arc_t * (1 - w) + WARC * w
        for df, dA in ((-0.25, -arc / 2), (0.0, 0.0), (0.25, arc / 2)):
            spin.rotation_euler = (A + dA, 0.0, 0.0); spin.keyframe_insert('rotation_euler', frame=fr + df)
    _lin(spin)
print('[B2] wheels re-keyed: macros', MACROS, 'step %.0f arc %.0f deg' % (math.degrees(WSTEP), math.degrees(WARC)), flush=True)

# ------------------------------------------------------------------ 6. light per env: canyon golden hour -> salt sunset -> coast blue hour; haze; car-only lights scaled
ENVL = {   # sun elevation, sun x, sun colour, car-only lights x, haze colour, haze distance, haze max
    'canyon': (fa('--elcy', '4.5'), fa('--sunkcy', '0.85'), _col('--suncolcy', '1.0,0.60,0.34'), fa('--carkcy', '0.42'), _col('--hzcy', '0.90,0.55,0.38'), fa('--hzdcy', '420'), fa('--hzmcy', '0.75')),
    'salt': (fa('--elsa', '1.6'), fa('--sunksa', '0.55'), _col('--suncolsa', '1.0,0.46,0.30'), fa('--carksa', '0.45'), _col('--hzsa', '0.62,0.36,0.40'), fa('--hzdsa', '1400'), fa('--hzmsa', '0.70')),
    'coast': (fa('--elco', '-1.2'), fa('--sunkco', '0.0'), _col('--suncolco', '1.0,0.45,0.32'), fa('--carkco', '0.40'), _col('--hzco', '0.045,0.040,0.065'), fa('--hzdco', '900'), fa('--hzmco', '0.85')),
}
_p3_light_cutB = p3_light
KS0, KS1 = fa('--ks0', '66.15'), fa('--ks1', '67.0')      # as the post page rises, the canyon's golden hour sinks into the salt flat's sunset (V3 switched at 66.4: a pop mid-macro)
def _lerp(a, b, k):
    if isinstance(a, tuple): return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k
def env_light(e, t):
    if e == 'canyon':
        k = T.smooth(KS0, KS1, t)
        if k > 0: return tuple(_lerp(a, b, k) for a, b in zip(ENVL['canyon'], ENVL['salt']))
    return ENVL[e]
EXP0, EXPC, EXPU = fa('--exp', '-0.45'), fa('--expc', '0.5'), fa('--expu', '0.7')
_CARL = [(key, 'energy'), (sunc, 'energy'), (bl, 'energy'), (wl, 'energy'), (_wf, 'energy')] + [(lf_, 'energy') for lf_ in LFILL]
def p3_light(t):
    _p3_light_cutB(t)
    if '--wheelfill1' not in argv: wl.energy = fa('--wheelfill', '42')
    lk = land_k(t); env = FORCE or env_of(t)
    e = 'salt' if env == 'salt' else ('coast' if env in ('coast', 'town') else 'canyon')
    el, sk, scol, ck, hc, hd, hm = env_light(e, t)
    el = SUN_EL + (el - SUN_EL) * lk
    az = math.radians(SUN_AZ + (SUN_AZ_L - SUN_AZ) * lk); elr = math.radians(max(el, 0.25))
    sv = Vector((math.cos(elr) * math.cos(az), math.cos(elr) * math.sin(az), math.sin(elr))); rot = (-sv).to_track_quat('-Z', 'Y').to_euler()
    so.rotation_euler = rot; soc.rotation_euler = rot
    if _wso: _wso.rotation_euler = rot
    sk_ = 1.0 + (sk - 1.0) * lk; sun.energy = sun.energy * sk_; sunc.energy = sunc.energy * sk_
    sun.color = tuple(a_ + (b_ - a_) * lk for a_, b_ in zip(sun.color, scol))
    if SKYTEX:
        try: SKYTEX.sun_elevation = math.radians(el)
        except Exception: SKYTEX.sun_elevation = math.radians(max(el, 0.0))
    ck_ = 1.0 + (ck - 1.0) * lk
    for ob_, at_ in _CARL: setattr(ob_, at_, getattr(ob_, at_) * ck_)
    lfk = 1.0 + (fa('--lfillk', '0.45') - 1.0) * lk                     # the diffuse flank fill on its own (it flattens the paint)
    for lf_ in LFILL: lf_.energy = lf_.energy * lfk
    HZ_M.outputs[0].default_value = hm * lk; HZ_D.outputs[0].default_value = hd; HZ_C.outputs[0].default_value = (*(c_ * fa('--hzk', '1.0') for c_ in hc), 1.0)
    ring_state(t)
def handler_b2(scene, *a):
    t = (scene.frame_current + scene.frame_subframe) / FPS; apply(t); p3_light(t); set_update(t); cb_update(t)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler_b2)

# ------------------------------------------------------------------ 7. render: 1920 native, adaptive, list of frames, skip what exists, JPG q92
SPP = int(arg('--spp', '128')); RESX = int(arg('--res', '1920'))
P3.cycles(sc, spp=SPP, res=(RESX, RESX * 9 // 16), mblur=True, shutter=0.5, persistent='--persist' in argv); sc.cycles.transparent_max_bounces = 16
sc.cycles.adaptive_threshold = fa('--noise', '0.02'); sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 6; sc.cycles.diffuse_bounces = 3
try: sc.cycles.volume_bounces = 0
except Exception: pass
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.render.image_settings.color_mode = 'RGB'
if '--cpu' in argv:
    sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(arg('--threads', '6'))
EXPV = {'city': None, 'canyon': fa('--expcy', '0.35'), 'salt': fa('--expsa', '0.0'), 'coast': fa('--expco', '0.9'), 'town': fa('--expto', '-0.3')}
def exposure_at(fr, env):
    t = fr / FPS
    city = EXP0 + (EXPC - EXP0) * T.smooth(1584 / FPS, 1608 / FPS, t) + EXPU * T.smooth(1712 / FPS, 1726 / FPS, t)
    if fr <= 1730: return city
    e = env if env in EXPV and EXPV[env] is not None else 'canyon'
    v = EXPV[e]
    if e == 'canyon': v = city + (v - city) * T.smooth(1731 / FPS, 1748 / FPS, t); v = v + (EXPV['salt'] - v) * T.smooth(KS0, KS1, t)
    return v + fa('--expmac', '0.0') * (T.smooth(1926 / FPS, 1940 / FPS, t) * (1 - T.smooth(1986 / FPS, 1997 / FPS, t)) + T.smooth(2356 / FPS, 2368 / FPS, t))
cam_d.dof.use_dof = '--nodof' not in argv; cam_d.dof.aperture_fstop = fa('--fstop', '5.6'); cam_d.clip_end = 20000
def focus_obj(fr):
    for (a, b), c in zip(MACROS, ('RR', 'FL')):
        if a + 4 <= fr <= b - 2: return corner[c][0]
    return body
for o in [o for o in D.objects if o.type == 'MESH' and any(k_ in o.name for k_ in ('wheel_', 'Tyre', 'Brake disc', 'centrelock', 'caliper'))]:
    try: o.cycles.motion_steps = int(arg('--wsteps', '4'))
    except Exception: pass
OUT = arg('--outdir'); os.makedirs(OUT, exist_ok=True); probe = os.path.join(OUT, 'probe.json')
FRS = []
_ba = sys.argv[:sys.argv.index('--')] if '--' in sys.argv else sys.argv
for part in arg('--list', '%d-%d' % rng).split(','):
    part, _, en_ = part.partition('@')
    a_, b_ = (int(x) for x in part.split('-')) if '-' in part else (int(part), int(part)); FRS += [(f, en_ or FORCE) for f in range(a_, b_ + 1)]
def outpath(fr, en):
    d_ = os.path.join(OUT, 'main_' + en if en else 'main'); os.makedirs(d_, exist_ok=True); return os.path.join(d_, f'{fr:05d}.jpg')
if '--probeb2' in argv:
    for fr_p in [int(x) for x in arg('--probeb2').split(',')]:
        sc.frame_set(fr_p); C.view_layer.update(); cp = cam.matrix_world.translation; cr = root.matrix_world.translation
        print('[B2] PROBE', fr_p, 'cam', tuple(round(v, 1) for v in cp), 'car', tuple(round(v, 1) for v in cr), 'CANY hidden', CANY.hide_render, 'root z', round(cany_root.matrix_world.translation.z, 1), 'CY', CYA, CYB, 'SP', round(SP, 1), flush=True)
        near = []
        for o in NEWOBJ[:80]:
            bb = [o.matrix_world @ Vector(c_) for c_ in o.bound_box]; mn = [min(v[i] for v in bb) for i in range(3)]; mx = [max(v[i] for v in bb) for i in range(3)]
            near.append((abs((mn[1] + mx[1]) / 2 - cr.y), o.name, o.users_collection[0].name, [round(v) for v in mn], [round(v) for v in mx], o.hide_render))
        for r_ in sorted(near)[:6]: print('[B2]   ', r_, flush=True)
print('[B2] scene ready', round(_tm2.time() - t_start, 1), 's; frames', len(FRS), FRS[0], '-', FRS[-1], 'spp', SPP, 'res', RESX, 'car', bpy.data.filepath, flush=True)
nren = 0
for fr_, en_ in FRS:
    FORCE = en_; fp_ = outpath(fr_, en_)
    if os.path.exists(fp_) and os.path.getsize(fp_) > 1000 and '--force' not in argv: continue
    sc.frame_set(fr_); C.view_layer.update(); sc.render.motion_blur_shutter = 0.5
    obj_blur(fr_ >= 1645 or 1581 <= fr_ <= 1625)                  # as refine_B1's --riseblur (the launch risers blur; matches B1 at the 1610/1611 join)
    env_ = env_of(fr_ / FPS); sc.view_settings.exposure = exposure_at(fr_, FORCE or ('canyon' if env_ in ('canyon', 'city+canyon') else env_))
    fo_ = focus_obj(fr_); cam_d.dof.focus_object = fo_; cam_d.dof.focus_distance = (fo_.matrix_world.translation - cam.matrix_world.translation).length
    try: box_ = P3.door_probe(sc); P3.write_probe(probe, fr_, box_)
    except Exception: box_ = None
    if '--dry' in argv: print('[B2] DRY', fr_, 'env', env_, 'exp %.2f' % sc.view_settings.exposure, 'ring', not STORY.hide_render, 'haze %.2f' % HZ_M.outputs[0].default_value, 'RRspin %.4f' % corner['RR'][2].rotation_euler.x, flush=True); continue
    sc.render.filepath = fp_; t0 = _tm2.time()
    bpy.ops.render.render(write_still=True); nren += 1
    print('[B2] RENDERED', fr_, 'env', env_, 'exp %.2f' % sc.view_settings.exposure, 'door', box_, round(_tm2.time() - t0, 1), 's', flush=True)
print('[B2] DONE frames rendered', nren, 'total', round(_tm2.time() - t_start, 1), 's', flush=True)
