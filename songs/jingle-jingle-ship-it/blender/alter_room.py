"""alter_room.py: the mantel / alter-ego plate moved into her living room (cast v2, her Dec 20 notes), used by alter/alter4.py.
  dress(G)            after build_set(): the green wall becomes her living room's soft black limewash; the room's own crystal chandelier (appended from
                      cast_work/living/room.blend) hangs top left; the same lavish fir as the living room plates (xmaslib, same seed) stands at the right
                      with presents under it; and the fireplace gets a real fire: a sooty firebox, a hearth, an iron grate, logs with glowing embers, flames.
  after_cast(G, cA, cB)  her Santa-hat earrings on "me"; the dress's two bodice pom-poms (gold near the top edge on her right, red below the bust) on "also me".
  fire_loop(G, cam, out)  after the plate: N frames of the fire alone as a crop (the same frame, only the flames and their light move), a seamless loop.
  boxes(G, cam)       pixel boxes of the new things."""
import bpy, os, math, json, time
import numpy as np
from mathutils import Vector, Matrix
import xmaslib as X
D = bpy.data
FIRE = {}
ST = {}


def _p(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def dress(G):
    wb = G['wb']; E = G['E']; log = G['log']; WALL_Y = G['WALL_Y']; PIL_X = G['PIL_X']; PIL_W = G['PIL_W']; OPEN_Z = G['OPEN_Z']
    # ---- the wall: her living room's soft black limewash (aptlook7 neon_wall: value .35, mix (.040, .038, .037) at .93)
    lw = G['tex_mat']('AL_wall_lime', 'painted_plaster_wall', scale=0.55, tint=(0.026, 0.022, 0.022), tint_mix=0.95, nor=0.35, value=1.0)
    for o in D.objects:
        if o.name.startswith('AL_wall') and o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(lw)
    # ---- the chandelier: the living room's own, appended
    path = os.path.join(G['FILM'], 'cast_work/living/room.blend'); names = ['APT7_chand_bulbs', 'APT7_chand_crystal', 'APT7_chand_metal', 'APT7_chand_sleeves']
    with D.libraries.load(path, link=False) as (src, dst): dst.objects = [n for n in src.objects if n in names]
    ch = [o for o in dst.objects if o is not None]; c0 = Vector((0.90, -2.90, 0.0))
    at = Vector(json.loads(E('AR_CHAND', '[-1.12, -0.42, -0.08]')))
    for o in ch:
        G['sc'].collection.objects.link(o); o.matrix_world = Matrix.Translation(at - c0) @ o.matrix_world
    ST['chand'] = ch; log('chandelier appended', [o.name for o in ch])
    # ---- the tree (the living room's: same builder, same seed), presents under it
    tx, ty = json.loads(E('AR_TREE', '[1.62, 0.08]'))
    T = X.big_fir('V2_tree', (tx, ty, 0.0), h=2.08, rbase=.62, seed=21, n_orn=170, n_bulbs=360, k_orn=1.35, bulb_es=float(E('AR_TREE_ES', '26')),
                  orn_cols=[((.55, .012, .02), 0.0, .14, 1.0), ((.85, .60, .20), 1.0, .20, .0), ((.78, .78, .80), 1.0, .10, .0), ((.55, .012, .02), 0.0, .14, 1.0), ((.85, .60, .20), 1.0, .32, .0), ((.06, .20, .10), 0.0, .2, 1.0)])
    ST['tree'] = T
    L = D.lights.new('AR_tree_L', 'POINT'); L.energy = 18; L.color = (1.0, .66, .34); L.shadow_soft_size = .3; lo = D.objects.new('AR_tree_L', L); G['sc'].collection.objects.link(lo); lo.location = (tx - .55, ty - .55, 1.0); lo.visible_camera = False
    objs, placed = X.pile('AR_gift', (tx - .05, ty - .12, 0.0), .95, 16, seed=33, hmax=.34, ring=True, avoid=lambda p: p.x < 1.02 or p.y > WALL_Y - .14)
    ST['gifts'] = objs; log('tree + presents', len(placed))
    # ---- the fire
    brick = D.materials.get('AL_brick'); soot = G['tex_mat']('AL_brick_soot', 'brick_wall_001', scale=1.6, tint=(0.070, 0.050, 0.042), nor=1.0)
    fb = D.objects.get('AL_firebox')
    if fb: fb.data.materials.clear(); fb.data.materials.append(soot)
    ox = PIL_X - PIL_W / 2                                                   # the opening's half width
    for sg in (-1, 1):                                                       # the firebox's side cheeks, angled in
        wb.box(f'AR_cheek{sg}', (0.012, WALL_Y - 0.505, OPEN_Z - 0.01), (sg * (ox - 0.012), 0.505 + (WALL_Y - 0.505) / 2, (OPEN_Z - 0.01) / 2), soot, 0)
    slate = X.pbr('AR_slate', (0.030, 0.030, 0.034), rough=.55)
    wb.box('AR_hearth', (2 * ox + 0.50, 0.30, 0.026), (0, 0.52, 0.013), slate, .004)
    wb.box('AR_hearth_in', (2 * ox - 0.03, WALL_Y - 0.505, 0.022), (0, 0.505 + (WALL_Y - 0.505) / 2, 0.011), X.pbr('AR_ash', (0.05, 0.045, 0.042), rough=.95), 0)
    iron = X.pbr('AR_iron', (0.02, 0.02, 0.022), rough=.5, metal=.8)
    A = X.Acc(); gy = 0.605
    for i, x in enumerate(np.linspace(-0.26, 0.26, 7)): X.tube_into(A, [(x, gy - 0.075, 0.075), (x, gy + 0.065, 0.075)], .0065, 8)
    for x in (-0.30, 0.30): X.tube_into(A, [(x, gy - 0.08, 0.022), (x, gy - 0.08, 0.080)], .009, 8); X.tube_into(A, [(x, gy + 0.07, 0.022), (x, gy + 0.07, 0.080)], .009, 8)
    X.tube_into(A, [(-0.31, gy - 0.08, 0.08), (0.31, gy - 0.08, 0.08)], .008, 8); A.make('AR_grate', [iron])
    bark = _bark(); logs = []
    for i, (a, b, r) in enumerate((((-0.25, 0.575, 0.12), (0.24, 0.585, 0.12), .052), ((-0.22, 0.630, 0.14), (0.20, 0.645, 0.135), .048), ((-0.10, 0.56, 0.205), (0.17, 0.635, 0.19), .040))):
        La = X.Acc(); X.tube_into(La, [a, b], r, 18, 0, r * .97); logs.append(La.make(f'AR_log{i}', [bark], smooth=True))
    flames(G)
    for nm, e in (('AL_fire', float(E('AR_FIREW', '90'))), ('AL_fire2', float(E('AR_FIRE2W', '14')))):
        o = D.objects.get(nm)
        if o: o.data.energy = e; FIRE[nm] = e
    log('fire built')


def _bark():
    m = D.materials.get('AR_bark')
    if m: return m
    m = D.materials.new('AR_bark'); m.use_nodes = True; nt = m.node_tree; b = _p(m); b.inputs['Base Color'].default_value = (0.05, 0.032, 0.020, 1); b.inputs['Roughness'].default_value = .9
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .004
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    # embers: the underside and the cracks glow orange
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.1; mr.inputs['From Max'].default_value = -0.6; nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 90; nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.06; cr.inputs['From Max'].default_value = 0.0; nt.links.new(vo.outputs['Distance'], cr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(mr.outputs['Result'], mx.inputs[0]); m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = .55
    nt.links.new(cr.outputs['Result'], m2.inputs[0]); nt.links.new(m2.outputs[0], mx.inputs[1])
    b.inputs['Emission Color'].default_value = (1.0, 0.30, 0.04, 1); es = nt.nodes.new('ShaderNodeMath'); es.operation = 'MULTIPLY'; es.inputs[1].default_value = 6.0
    nt.links.new(mx.outputs[0], es.inputs[0]); nt.links.new(es.outputs[0], b.inputs['Emission Strength']); return m


def flames(G):
    """flame sheets standing on the logs, facing the lens: emission with a teardrop mask broken up by 4D noise; FIRE_T (0..1) runs a seamless loop"""
    m = D.materials.new('AR_flame'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); mixs = N('ShaderNodeMixShader'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission')
    tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['UV'], sep.inputs[0])
    attr = N('ShaderNodeAttribute'); attr.attribute_type = 'OBJECT'; attr.attribute_name = 'seed'
    tv = N('ShaderNodeValue'); tv.name = 'FIRE_T'; tv.outputs[0].default_value = 0.0; FIRE['node'] = (m, tv.name)
    def mth(op, a, b=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    th = mth('MULTIPLY', tv.outputs[0], 2 * math.pi); zc = mth('MULTIPLY', mth('COSINE', th), 0.55); wc = mth('MULTIPLY', mth('SINE', th), 0.55)
    u = sep.outputs['X']; v = sep.outputs['Y']
    cmb = N('ShaderNodeCombineXYZ'); L(mth('ADD', mth('MULTIPLY', u, 2.2), attr.outputs['Fac']), cmb.inputs['X']); L(mth('MULTIPLY', v, 1.4), cmb.inputs['Y']); L(zc, cmb.inputs['Z'])
    nz = N('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = .55
    L(cmb.outputs[0], nz.inputs['Vector']); L(mth('ADD', wc, attr.outputs['Fac']), nz.inputs['W'])
    n = nz.outputs['Fac']
    du = mth('ABSOLUTE', mth('ADD', mth('SUBTRACT', u, 0.5), mth('MULTIPLY', mth('MULTIPLY', mth('SUBTRACT', n, 0.5), 0.55), v)))
    width = mth('MULTIPLY', mth('POWER', mth('SUBTRACT', 1.0, v, clamp=True), 0.75), mth('ADD', 0.30, mth('MULTIPLY', n, 0.38)))
    edge = mth('DIVIDE', mth('SUBTRACT', width, du), 0.22); core = mth('MINIMUM', mth('MAXIMUM', edge, 0.0), 1.0)
    top = mth('SUBTRACT', 1.0, mth('POWER', v, 2.2), clamp=True); bot = mth('MINIMUM', mth('MULTIPLY', v, 9.0), 1.0)
    mask = mth('MULTIPLY', mth('MULTIPLY', mth('POWER', core, 1.6), top), bot)
    ramp = N('ShaderNodeValToRGB'); e = ramp.color_ramp.elements; e[0].position = 0.0; e[0].color = (1.0, 0.62, 0.16, 1); e[1].position = 1.0; e[1].color = (0.30, 0.02, 0.0, 1)
    k = e.new(0.28); k.color = (1.0, 0.34, 0.04, 1); k = e.new(0.62); k.color = (0.80, 0.10, 0.01, 1)
    hv = mth('ADD', mth('MULTIPLY', v, 0.9), mth('MULTIPLY', mth('SUBTRACT', 1.0, core), 0.55)); L(hv, ramp.inputs['Fac'])
    L(ramp.outputs['Color'], em.inputs['Color']); st = mth('MULTIPLY', mth('ADD', 0.25, mask), float(G['E']('AR_FLAME_ES', '2.2'))); L(st, em.inputs['Strength'])
    L(mask, mixs.inputs['Fac']); L(tr.outputs[0], mixs.inputs[1]); L(em.outputs[0], mixs.inputs[2]); L(mixs.outputs[0], out.inputs['Surface'])
    rng = np.random.default_rng(5); objs = []
    spots = [(-0.17, 0.60, 0.13, .20, .34), (-0.05, 0.62, 0.15, .24, .44), (0.08, 0.61, 0.14, .22, .40), (0.19, 0.60, 0.13, .18, .30), (0.00, 0.58, 0.12, .30, .30), (-0.22, 0.63, 0.15, .14, .24), (0.23, 0.64, 0.15, .14, .22)]
    for i, (x, y, z, w, h) in enumerate(spots):
        V = []; F = []; nu, nv = 8, 12
        for j in range(nv + 1):
            for k_ in range(nu + 1):
                uu = k_ / nu; vv = j / nv; V.append((x + (uu - .5) * w, y + 0.012 * math.sin(uu * math.pi) * (1 - vv) + rng.uniform(-.004, .004), z + vv * h))
        for j in range(nv):
            for k_ in range(nu):
                a = j * (nu + 1) + k_; F.append((a, a + 1, a + nu + 2, a + nu + 1))
        me = D.meshes.new(f'AR_flame{i}'); me.from_pydata(V, [], F); me.update(); uv = me.uv_layers.new()
        for li, l in enumerate(me.loops):
            vi = l.vertex_index; uv.data[li].uv = ((vi % (nu + 1)) / nu, (vi // (nu + 1)) / nv)
        me.materials.append(m); o = D.objects.new(f'AR_flame{i}', me); G['sc'].collection.objects.link(o); o['seed'] = float(rng.uniform(0, 40)); o.visible_shadow = False
        try: o.visible_diffuse = True; o.visible_glossy = True
        except Exception: pass
        objs.append(o)
    FIRE['flames'] = objs


def set_fire_t(t):
    m, nm = FIRE['node']; m.node_tree.nodes[nm].outputs[0].default_value = t
    fl = 1.0 + 0.10 * math.sin(2 * math.pi * t * 3 + .7) + 0.06 * math.sin(2 * math.pi * t * 5 + 2.1)
    for nm2, e in FIRE.items():
        if nm2.startswith('AL_fire'):
            o = D.objects.get(nm2)
            if o: o.data.energy = e * fl


def _fuzzy_pom(name, c, nrm, r, col, rng, metal=0.0):
    mat = D.materials.get(name + '_m') or X.pbr(name + '_m', col, rough=.55, sheen=1.0, metal=metal); V = []; F = []
    for i in range(1400):
        d = Vector(rng.normal(size=3)); d.normalize(); L_ = r * rng.uniform(.30, .55); w = r * rng.uniform(.05, .09)
        s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); t = d.cross(s); p0 = Vector(c) + d * r * .62; k = len(V)
        V += [p0 + s * w, p0 + t * w, p0 - s * w, p0 - t * w, p0 + d * L_]; F += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.materials.append(mat)
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=r * .70, location=c); core = bpy.context.active_object; core.name = name + '_core'; core.data.materials.append(mat)
    for p in core.data.polygons: p.use_smooth = True
    return [o, core]


def after_cast(G, cA, cB):
    log = G['log']; E = G['E']
    import earrings as ER, rain_her as H
    try:
        head = next((o for o in cA.all_objects if o.name.startswith('GEO-rain_head')), None); FA = G['F']['A']
        ST['ear'] = ER.add_at(head, FA['eyes'][0], FA['eyes'][1], size=float(E('AR_EAR', '1.35')), log=log)
    except Exception:
        import traceback; traceback.print_exc()
    # the bodice pom-poms on "also me" (the real dress: gold near the top edge on her right, red below the centre of the bust)
    try:
        dr = [o for o in cB.all_objects if o.type == 'MESH' and o.name.startswith('HER_treedress') and not any(k in o.name for k in ('pom', 'bow', 'belt', 'tinsel', 'strap', 'seq', 'pail'))]
        dg = bpy.context.evaluated_depsgraph_get(); P = []
        for o in dr:
            ev = o.evaluated_get(dg); me = ev.to_mesh(); P.append(np.array([ev.matrix_world @ v.co for v in me.vertices])); ev.to_mesh_clear()
        P = np.concatenate(P); top = P[:, 2].max(); band = P[P[:, 2] > top - 0.10]; cx = float(np.median(band[:, 0]))
        rng = np.random.default_rng(8); ST['poms'] = []; spots = []
        dxg = float(E('AR_POMGX', '-0.070')); dzg = float(E('AR_POMGZ', '0.030')); dxr = float(E('AR_POMRX', '0.012')); dzr = float(E('AR_POMRZ', '0.125'))
        for nm, (dx, dz, col, r, metal) in (('gold', (dxg, dzg, (0.80, 0.52, 0.08), .0165, .35)), ('red', (dxr, dzr, (0.62, 0.025, 0.035), .0160, 0.0))):
            px, pz = cx + dx, top - dz; m = (np.abs(P[:, 0] - px) < .014) & (np.abs(P[:, 2] - pz) < .014)
            if not m.any(): log('pom: no surface at', nm); continue
            q = P[m]; fy = q[:, 1].min(); c = Vector((px, fy - .0165 * .55, pz)); ST['poms'] += _fuzzy_pom('AR_pom_' + nm, c, (0, -1, 0), r, col, rng, metal); spots.append((nm, [round(v, 3) for v in c]))
        log('bodice pom-poms', spots, 'dress top', round(top, 3), 'cx', round(cx, 3))
    except Exception:
        import traceback; traceback.print_exc()


def _box(G, cam, objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o for c in o.bound_box]
    return G['pt_box'](cam, pts) if pts else None


def boxes(G, cam):
    B = {}
    try:
        B['fire'] = _box(G, cam, FIRE.get('flames', []) + [D.objects.get('AR_log0'), D.objects.get('AR_grate')])
        B['fireplace_opening'] = G['pt_box'](cam, [(-(G['PIL_X'] - G['PIL_W'] / 2), 0.50, 0.0), (G['PIL_X'] - G['PIL_W'] / 2, 0.50, G['OPEN_Z'])])
        B['chandelier'] = _box(G, cam, ST.get('chand', [])); B['tree'] = _box(G, cam, [ST['tree'][k] for k in ('tree', 'star') if k in ST.get('tree', {})])
        B['presents'] = _box(G, cam, [o for o in ST.get('gifts', [])])
        if ST.get('poms'): B['dress_poms'] = _box(G, cam, ST['poms'])
        ear = [o for o in D.objects if o.name.startswith('ER_')]
        if ear: B['earrings'] = _box(G, cam, ear)
    except Exception:
        import traceback; traceback.print_exc()
    return B


def fire_loop(G, cam, out):
    n = int(G['E']('AR_FIRELOOP', '0'))
    if n <= 0 or 'node' not in FIRE: return
    sc = G['sc']; b = boxes(G, cam)['fireplace_opening']; pad = 24; x0, y0, x1, y1 = max(0, b[0] - pad), max(0, b[1] - pad), min(1920, b[2] + pad), min(1080, b[3] + pad)
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x = x0 / 1920; sc.render.border_max_x = x1 / 1920; sc.render.border_min_y = 1 - y1 / 1080; sc.render.border_max_y = 1 - y0 / 1080
    try: sc.render.use_persistent_data = True
    except Exception: pass
    d = os.path.splitext(out)[0] + '_fire'; os.makedirs(d, exist_ok=True)
    json.dump(dict(crop=[x0, y0, x1, y1], frames=n, fps=12), open(os.path.join(d, 'loop.json'), 'w'))
    for i in range(n):
        set_fire_t(i / n); sc.render.filepath = os.path.join(d, f'fire_{i:02d}.png'); t = time.time(); bpy.ops.render.render(write_still=True); G['log']('fire frame', i, f'{time.time() - t:.0f}s')
    sc.render.use_border = False
