"""car_p4 (Dec 11 2026, refine_car: car_p3 + the finish pass, same API, loads car_p4.blend; see "P4 finish pass" below).
SWITCHING A SECTION FROM P3: `import car_p4 as car_v3` instead of car_p3, and a job that opens car_p3.blend as its base file opens
car_p4.blend instead (setup() prints "CAR_P4 WARNING" if the car in the file is not car_p4). Same API, same paint colour, wing,
wheels, plates and rig. New: car_p4.drl(on=True, strength=6.0) lights the headlamp light-guide rings (off by default; only for a
shot where the car's lamps should be on, e.g. driving at dusk). The tyres carry one geometry-nodes modifier (round-off +
loaded contact patch, computed in CAR_ROOT's frame; leave it on). Built by build_car_p4.py from car_p3.blend. Cycles.
car_p3 (Phase 3 copy of car_v3.py: same API, loads car_p3.blend). car_v3: the ONE hero-car setup every Animatic V3 section imports (Dec 6 2026, car audit part 2).

The geometry fixes live in car_v3.blend (built once by work/build_car_v3.py from car_clean.blend, which stays untouched):
one Ultraviolet paint on every painted panel (roof included, no grey speckle), the 30 cm roof / front-lid recess, one wing
(angle, height, two flat uprights on the engine lid), centre-lock nuts, 20"/21" wheel and tyre sizes, PCCB discs 410/390 mm
with yellow calipers, Texas DKWHEEL plates readable front and rear, engine lid shut with an opaque baffle under its grille.

Use, inside a Blender run:
    import sys; sys.path.insert(0, '<film>/build/animatic3/car'); import car_v3
    CAR = car_v3.setup()            # appends car_v3.blend if the open file is not it; builds the rig; installs the guard
    car_v3.key_wheels_from_path(CAR, f0, f1)   # after animating CAR['root']: keys every wheel at v / r, right direction
    rule = car_v3.blur_rule(speed_mps, fps, close_up=True); car_v3.apply_blur(scene, rule)
    car_v3.assert_car()             # raises if anything drifted (paint, lid, plates, wing, wheels)
Sections must NOT edit the paint, the wing, the plates or the lid. A render_pre guard re-applies the paint values and
re-shuts the lid if a section changes them, and prints a loud line saying so. Same for the glass (Dec 6): setup() rebuilds the
window glass as opaque dark gloss (clean at 4 Eevee samples) and the guard / assert_car() refuse any dithered transparency on the car.
Front of the car is -y, the car's left is +x, the ground is z = 0, the car rolls forward along its local -y.

PAINT IS PROVISIONAL, OWNER TO CONFIRM (Dec 6): two presets below; PAINT = ... selects the active one, and make_paint(), the
render guard and assert_car() all follow it. Active: PAINT_SOLID_PROPOSED (an estimate, not a verified Porsche value).
"""
import bpy, math, os
from mathutils import Vector

D = bpy.data; C = bpy.context
HERE = os.path.dirname(os.path.abspath(__file__))
CAR_V3_BLEND = os.path.join(HERE, 'car_p4.blend')   # P4 (Dec 11): car_p3 + the finish pass (build_car_p4.py)

# ---------------------------------------------------------------- the ONE paint. PROVISIONAL, OWNER TO CONFIRM.
PAINT_NAME = 'ABU_Ultraviolet_v3'
# the Dec 2 "recognizable Ultraviolet" (segment D's dcar.paint_mat): violet face, blue flop, metallic 0.6
PAINT_APPROVED_DEC2 = dict(face=(0.25, 0.045, 0.60), flop=(0.09, 0.06, 0.52), blend=0.45, metallic=0.6, roughness=0.26, coat=1.0, coat_rough=0.03, spec=0.5)
# proposed solid gloss + clearcoat, no flake (metallic 0), hue ~257 deg blue-violet leaning violet, saturated and dark: indigo in
# shade, deep purple in sun. (Base sRGB ~#51097C, hue ~283 deg; renders at door hue ~262-266 under AgX Medium High Contrast,
# which pulls violet toward blue. spec 0.1 = little base-layer specular under the coat: the default 0.5 laid a grey haze.) An ESTIMATE from the director's side, NOT a verified Porsche value (no paint code or swatch was read).
PAINT_SOLID_PROPOSED = dict(face=(0.085, 0.0025, 0.200), flop=(0.055, 0.0016, 0.150), blend=0.35, metallic=0.0, roughness=0.16, coat=1.0, coat_rough=0.03, spec=0.1)
PAINT = PAINT_SOLID_PROPOSED          # <- the active preset (one line)
# wheel finish: Porsche D1/S1 "platinum-coloured paint finish"; judged from christophorus_side_profile.jpg (even studio light): mid satin silver
WHEEL_MAT = 'Wheel • platinum satin'
WHEEL_FINISH = dict(base=(0.46, 0.46, 0.45), metallic=0.3, roughness=0.42)   # satin PAINT, not bare metal (metal mirrored dark sets)
# what the build measured (written by build_car_v3.py into the blend as custom props on CAR_ROOT; these are the targets)
TYRE_R = {'F': 0.6935 / 2, 'R': 0.7284 / 2}          # 265/35 ZR20 front, 325/30 ZR21 rear (Porsche D1/S1), unloaded
SPOKE_PERIOD = 2 * math.pi / 5                         # the wheel is 10 spokes in 5 pairs: the pattern repeats every 72 deg
CORNERS = ('FL', 'FR', 'RL', 'RR')
WHEEL_PARTS = ('Tyre • ', 'wheel_', 'Brake disc • ', 'centrelock_')
PAINTED = ('body_paint', 'Roof • inset magnesium pressing', 'Deck • original lifted pressing', 'RS • original aerofoil')


# glass (Dec 6, viewer note "grey speckle"): the built 'Glass / smoked graphite' was Fresnel-mix(Transparent BSDF, Glossy) on a
# DITHERED material = stochastic transparency: at 4 Eevee samples (sections B, C) the rear screen and side glass rendered as a
# salt-and-pepper grey panel; only ~128 samples converged it. setup() rebuilds it as ONE opaque Principled (dark neutral, glossy,
# clearcoat): deterministic at any sample count, reflects the sky, reads as tinted glass. The tail-lamp quartz cover had the same
# Transparent mix: it keeps its look (the lamp optics stay visible through it) but renders BLENDED (sorted, not dithered).
GLASS_MAT = 'Glass / smoked graphite'
GLASS_OBJS = ('body_window_glass',)
GLASS = dict(base=(0.006, 0.0065, 0.008), metallic=0.0, roughness=0.05, coat=1.0, coat_rough=0.02, spec=0.5)
LENS_COVERS = ('Lamp shell / thin quartz cover',)        # see-through lamp covers: kept, but never dithered


def _set(inp, v):
    for l in list(inp.links): inp.id_data.links.remove(l)
    inp.default_value = v


# ---------------------------------------------------------------- P4 finish pass (Dec 11 2026, refine_car; ChatGPT #2 "still looks like a toy")
# The paint COLOUR is unchanged (PAINT face / flop / blend / coat / coat_rough / spec / roughness exactly as car_p3). What P4 adds on top:
#  - the clearcoat gets a faint orange peel (coat normal only) and a light violet coat tint (depth at grazing angles);
#  - a sparse violet pearl flake in the base layer (1 cell in ~10, ~0.4 mm, metallic, tilted): it sparkles violet in sun, averages
#    out at distance, so the paint holds Ultraviolet in hard light instead of washing to lilac plastic;
#  - crevice darkening (AO, only local, 8 mm): shut lines and panel joints read as real gaps;
#  - real see-through tinted glass (interior visible), clear lamp covers; lamp optics (chrome bowls, glass projector lens,
#    satin light-guide ring, black housing); tyre rubber (sidewall bands, knurled ring, tread grooves; no text);
#    drilled PCCB discs; wheel clearcoat + brake-dust depth in the barrel. WHEEL_FINISH values unchanged.
P4 = dict(flake_frac=0.03, flake_col=(0.12, 0.02, 0.30), flake_rough=0.30, flake_tilt=0.10, flake_scale=9000.0,
          peel=0.003, peel_scale=350.0, coat_tint=(0.94, 0.90, 1.0), coat_ior=1.5, ao_dist=0.012, ao_floor=0.10, ao_samples=4)
# (first pass flake 0.10 / tilt 0.35 / peel 0.010 read as mottled, dirty paint in hard sun at 1:1; 4500 / 0.15 still read as white
#  glitter in a sunlit wheel macro. Now ~0.1 mm cells: sub-pixel even in macros, a violet shimmer, never sparkle noise)


def _nn(nt, t, name, loc=(0, 0)):
    n = nt.nodes.new(t); n.name = name; n.label = name; n.location = loc; return n


def _sock(socks, ident):
    return next(s for s in socks if s.identifier == ident)


def _math(nt, name, op, a=None, b=None, c=None):
    """a/b/c: a socket to link, or a number"""
    n = _nn(nt, 'ShaderNodeMath', name); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _fresh(name):
    m = D.materials.get(name) or D.materials.new(name)
    m.use_nodes = True
    for n in list(m.node_tree.nodes): m.node_tree.nodes.remove(n)
    return m, m.node_tree


def make_paint():
    """create or (re)write the one paint material: P3 colour, P4 coat / flake / crevice"""
    m, nt = _fresh(PAINT_NAME); L = nt.links
    out = _nn(nt, 'ShaderNodeOutputMaterial', 'paint_out'); b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'paint_bsdf')
    lw = _nn(nt, 'ShaderNodeLayerWeight', 'paint_lw')
    mx = _nn(nt, 'ShaderNodeMix', 'paint_mix'); mx.data_type = 'RGBA'
    L.new(lw.outputs['Facing'], _sock(mx.inputs, 'Factor_Float'))
    # crevice darkening
    ao = _nn(nt, 'ShaderNodeAmbientOcclusion', 'paint_ao'); ao.only_local = True; ao.samples = P4['ao_samples']
    aor = _nn(nt, 'ShaderNodeMapRange', 'paint_ao_range'); L.new(ao.outputs['AO'], aor.inputs['Value'])
    mul = _nn(nt, 'ShaderNodeMix', 'paint_ao_mul'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    _sock(mul.inputs, 'Factor_Float').default_value = 1.0
    L.new(_sock(mx.outputs, 'Result_Color'), _sock(mul.inputs, 'A_Color')); L.new(aor.outputs['Result'], _sock(mul.inputs, 'B_Color'))
    # pearl flake
    tc = _nn(nt, 'ShaderNodeTexCoord', 'paint_tc')
    vo = _nn(nt, 'ShaderNodeTexVoronoi', 'paint_flake_vor'); vo.voronoi_dimensions = '3D'; vo.feature = 'F1'
    L.new(tc.outputs['Object'], vo.inputs['Vector'])
    sep = _nn(nt, 'ShaderNodeSeparateColor', 'paint_flake_sep'); L.new(vo.outputs['Color'], sep.inputs['Color'])
    msk = _math(nt, 'paint_flake_mask', 'GREATER_THAN', sep.outputs[0], 0.9)
    vm = _nn(nt, 'ShaderNodeVectorMath', 'paint_flake_rand'); vm.operation = 'MULTIPLY_ADD'
    L.new(vo.outputs['Color'], vm.inputs[0]); vm.inputs[1].default_value = (2, 2, 2); vm.inputs[2].default_value = (-1, -1, -1)
    geo = _nn(nt, 'ShaderNodeNewGeometry', 'paint_geo')
    vs = _nn(nt, 'ShaderNodeVectorMath', 'paint_flake_tilt'); vs.operation = 'SCALE'; L.new(vm.outputs[0], vs.inputs[0])
    va = _nn(nt, 'ShaderNodeVectorMath', 'paint_flake_add'); va.operation = 'ADD'; L.new(geo.outputs['Normal'], va.inputs[0]); L.new(vs.outputs[0], va.inputs[1])
    vn = _nn(nt, 'ShaderNodeVectorMath', 'paint_flake_n'); vn.operation = 'NORMALIZE'; L.new(va.outputs[0], vn.inputs[0])
    nmix = _nn(nt, 'ShaderNodeMix', 'paint_flake_nmix'); nmix.data_type = 'VECTOR'
    L.new(msk, _sock(nmix.inputs, 'Factor_Float')); L.new(geo.outputs['Normal'], _sock(nmix.inputs, 'A_Vector')); L.new(vn.outputs[0], _sock(nmix.inputs, 'B_Vector'))
    fcol = _nn(nt, 'ShaderNodeMix', 'paint_flake_col'); fcol.data_type = 'RGBA'
    L.new(msk, _sock(fcol.inputs, 'Factor_Float')); L.new(_sock(mul.outputs, 'Result_Color'), _sock(fcol.inputs, 'A_Color'))
    frough = _nn(nt, 'ShaderNodeMix', 'paint_flake_rough'); frough.data_type = 'FLOAT'; L.new(msk, _sock(frough.inputs, 'Factor_Float'))
    L.new(_sock(fcol.outputs, 'Result_Color'), b.inputs['Base Color']); L.new(msk, b.inputs['Metallic'])
    L.new(_sock(frough.outputs, 'Result_Float'), b.inputs['Roughness']); L.new(_sock(nmix.outputs, 'Result_Vector'), b.inputs['Normal'])
    # orange peel on the coat only
    nz = _nn(nt, 'ShaderNodeTexNoise', 'paint_peel_noise'); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 2.0; nz.inputs['Roughness'].default_value = 0.5
    bp = _nn(nt, 'ShaderNodeBump', 'paint_peel'); bp.inputs['Distance'].default_value = 0.0005
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Coat Normal'])
    L.new(b.outputs['BSDF'], out.inputs['Surface'])
    _apply_values(m); return m


def _apply_values(m):
    N = m.node_tree.nodes; b = N['paint_bsdf']
    N['paint_lw'].inputs['Blend'].default_value = PAINT['blend']
    _sock(N['paint_mix'].inputs, 'A_Color').default_value = (*PAINT['face'], 1); _sock(N['paint_mix'].inputs, 'B_Color').default_value = (*PAINT['flop'], 1)
    _sock(N['paint_flake_rough'].inputs, 'A_Float').default_value = PAINT['roughness']; _sock(N['paint_flake_rough'].inputs, 'B_Float').default_value = P4['flake_rough']
    _sock(N['paint_flake_col'].inputs, 'B_Color').default_value = (*P4['flake_col'], 1)
    N['paint_flake_vor'].inputs['Scale'].default_value = P4['flake_scale']; N['paint_flake_vor'].inputs['Randomness'].default_value = 1.0
    N['paint_flake_mask'].inputs[1].default_value = 1.0 - P4['flake_frac']
    N['paint_flake_tilt'].inputs['Scale'].default_value = P4['flake_tilt']
    N['paint_peel_noise'].inputs['Scale'].default_value = P4['peel_scale']; N['paint_peel'].inputs['Strength'].default_value = P4['peel']
    N['paint_ao'].inputs['Distance'].default_value = P4['ao_dist']; N['paint_ao'].samples = P4['ao_samples']
    r = N['paint_ao_range'].inputs; r['From Min'].default_value = 0.0; r['From Max'].default_value = 1.0; r['To Min'].default_value = P4['ao_floor']; r['To Max'].default_value = 1.0
    _set(b.inputs['Coat Weight'], PAINT['coat']); _set(b.inputs['Coat Roughness'], PAINT['coat_rough'])
    _set(b.inputs['Coat IOR'], P4['coat_ior']); _set(b.inputs['Coat Tint'], (*P4['coat_tint'], 1))
    _set(b.inputs['Emission Strength'], 0.0); _set(b.inputs['Sheen Weight'], 0.0)
    _set(b.inputs['Specular IOR Level'], PAINT.get('spec', 0.5))


def paint_values(m=None):
    m = m or D.materials[PAINT_NAME]; N = m.node_tree.nodes; b = N['paint_bsdf']
    r = lambda v: tuple(round(x, 4) for x in v)
    return dict(face=r(_sock(N['paint_mix'].inputs, 'A_Color').default_value[:3]), flop=r(_sock(N['paint_mix'].inputs, 'B_Color').default_value[:3]),
                blend=round(N['paint_lw'].inputs['Blend'].default_value, 4), metallic=0.0,
                roughness=round(_sock(N['paint_flake_rough'].inputs, 'A_Float').default_value, 4),
                coat=round(b.inputs['Coat Weight'].default_value, 4), coat_rough=round(b.inputs['Coat Roughness'].default_value, 4),
                spec=round(b.inputs['Specular IOR Level'].default_value, 4), sheen=round(b.inputs['Sheen Weight'].default_value, 4),
                emission=round(b.inputs['Emission Strength'].default_value, 4),
                flake_frac=round(1.0 - N['paint_flake_mask'].inputs[1].default_value, 4), flake_scale=round(N['paint_flake_vor'].inputs['Scale'].default_value, 2),
                coat_tint=r(b.inputs['Coat Tint'].default_value[:3]), peel=round(N['paint_peel'].inputs['Strength'].default_value, 4))


_PAINT_NODES = ('paint_bsdf', 'paint_lw', 'paint_mix', 'paint_ao', 'paint_ao_range', 'paint_ao_mul', 'paint_flake_vor', 'paint_flake_mask',
                'paint_flake_col', 'paint_flake_rough', 'paint_flake_nmix', 'paint_peel', 'paint_peel_noise')


def paint_ok():
    m = D.materials.get(PAINT_NAME)
    if not m or not m.use_nodes or any(k not in m.node_tree.nodes for k in _PAINT_NODES): return False, 'paint material missing or not the P4 tree'
    v = paint_values(m)
    want = {k: (tuple(round(x, 4) for x in PAINT[k]) if isinstance(PAINT[k], tuple) else round(PAINT[k], 4)) for k in PAINT}
    want.update(flake_frac=round(P4['flake_frac'], 4), flake_scale=round(P4['flake_scale'], 2), coat_tint=tuple(round(x, 4) for x in P4['coat_tint']), peel=round(P4['peel'], 4))
    bad = {k: (v[k], want[k]) for k in want if v[k] != want[k]}
    if v['emission']: bad['emission'] = v['emission']
    if v['sheen']: bad['sheen'] = v['sheen']
    return (not bad), bad


# ---- wheels: WHEEL_FINISH unchanged (base / metallic / roughness); P4 adds a thin clearcoat and brake-dust depth in the barrel (AO)
WHEEL_P4 = dict(coat=0.35, coat_rough=0.08, ao_dist=0.07, ao_floor=0.42)


def make_wheel():
    m, nt = _fresh(WHEEL_MAT); L = nt.links
    out = _nn(nt, 'ShaderNodeOutputMaterial', 'wheel_out'); b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'wheel_bsdf')
    base = _nn(nt, 'ShaderNodeRGB', 'wheel_base')
    ao = _nn(nt, 'ShaderNodeAmbientOcclusion', 'wheel_ao'); ao.only_local = True; ao.samples = 4; ao.inputs['Distance'].default_value = WHEEL_P4['ao_dist']
    aor = _nn(nt, 'ShaderNodeMapRange', 'wheel_ao_range'); L.new(ao.outputs['AO'], aor.inputs['Value']); aor.inputs['To Min'].default_value = WHEEL_P4['ao_floor']
    mul = _nn(nt, 'ShaderNodeMix', 'wheel_mul'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; _sock(mul.inputs, 'Factor_Float').default_value = 1.0
    L.new(base.outputs[0], _sock(mul.inputs, 'A_Color')); L.new(aor.outputs['Result'], _sock(mul.inputs, 'B_Color'))
    L.new(_sock(mul.outputs, 'Result_Color'), b.inputs['Base Color']); L.new(b.outputs['BSDF'], out.inputs['Surface'])
    b.inputs['Coat Weight'].default_value = WHEEL_P4['coat']; b.inputs['Coat Roughness'].default_value = WHEEL_P4['coat_rough']
    b.inputs['Emission Strength'].default_value = 0.0
    apply_wheel_finish(); return m


def apply_wheel_finish():
    w = D.materials.get(WHEEL_MAT)
    if not w or not w.use_nodes: return
    N = w.node_tree.nodes
    if 'wheel_base' not in N: make_wheel(); return
    b = N['wheel_bsdf']; N['wheel_base'].outputs[0].default_value = (*WHEEL_FINISH['base'], 1)
    b.inputs['Base Color'].default_value = (*WHEEL_FINISH['base'], 1)        # unused (linked), kept equal for readers
    _set(b.inputs['Metallic'], WHEEL_FINISH['metallic']); _set(b.inputs['Roughness'], WHEEL_FINISH['roughness'])


def wheel_finish_ok():
    w = D.materials.get(WHEEL_MAT)
    if not w or not w.use_nodes or 'wheel_base' not in w.node_tree.nodes: return False
    N = w.node_tree.nodes; b = N['wheel_bsdf']
    return (tuple(round(x, 4) for x in N['wheel_base'].outputs[0].default_value[:3]) == tuple(round(x, 4) for x in WHEEL_FINISH['base'])
            and abs(b.inputs['Roughness'].default_value - WHEEL_FINISH['roughness']) < 1e-4 and abs(b.inputs['Metallic'].default_value - WHEEL_FINISH['metallic']) < 1e-4)


# ---- glass: see-through tinted (the interior shows), crisp Fresnel reflection; deterministic (Transparent + dielectric, no refraction
# noise), BLENDED for Eevee. Cut 2 renders are Cycles.
GLASS = dict(tint=(0.48, 0.51, 0.50), ior=1.52, rough=0.0)
LENS = dict(tint=(0.96, 0.965, 0.97), ior=1.49, rough=0.0)
LENS_MAT = 'Optic / clear polycarbonate'
LENS_COVERS = ('Lamp shell / thin quartz cover', LENS_MAT)        # see-through covers: never dithered


def _thin_glass(name, P):
    m, nt = _fresh(name); L = nt.links
    out = _nn(nt, 'ShaderNodeOutputMaterial', 'glass_out')
    fr = _nn(nt, 'ShaderNodeFresnel', 'glass_fresnel'); fr.inputs['IOR'].default_value = P['ior']
    inv = _math(nt, 'glass_inv', 'SUBTRACT', 1.0, fr.outputs[0])
    tcol = _nn(nt, 'ShaderNodeVectorMath', 'glass_tint'); tcol.operation = 'SCALE'; tcol.inputs[0].default_value = P['tint']; L.new(inv, tcol.inputs['Scale'])
    tr = _nn(nt, 'ShaderNodeBsdfTransparent', 'glass_tr'); L.new(tcol.outputs[0], tr.inputs['Color'])
    b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'glass_bsdf')
    b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = P['rough']; b.inputs['IOR'].default_value = P['ior']
    b.inputs['Metallic'].default_value = 0.0; b.inputs['Transmission Weight'].default_value = 0.0; b.inputs['Emission Strength'].default_value = 0.0
    b.inputs['Specular IOR Level'].default_value = 0.5
    add = _nn(nt, 'ShaderNodeAddShader', 'glass_add'); L.new(tr.outputs[0], add.inputs[0]); L.new(b.outputs[0], add.inputs[1])
    L.new(add.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    try: m.use_transparency_overlap = True
    except Exception: pass
    return m


def make_glass():
    m = _thin_glass(GLASS_MAT, GLASS)
    for n in GLASS_OBJS:
        o = D.objects.get(n)
        if o:
            for s in o.material_slots: s.material = m
    _thin_glass(LENS_MAT, LENS)
    return m


def fix_lens_covers():
    for n in LENS_COVERS:
        m = D.materials.get(n)
        if m:
            try: m.surface_render_method = 'BLENDED'
            except Exception: pass


def glass_ok():
    """[] if the glass is the P4 build and no car material is dithered see-through; else a list of problems"""
    bad = []
    for name, P in ((GLASS_MAT, GLASS), (LENS_MAT, LENS)):
        m = D.materials.get(name)
        if not m or not m.use_nodes or any(k not in m.node_tree.nodes for k in ('glass_tr', 'glass_bsdf', 'glass_tint', 'glass_fresnel')):
            bad.append(f'{name} missing or rebuilt'); continue
        N = m.node_tree.nodes
        if any(abs(a - c) > 1e-4 for a, c in zip(N['glass_tint'].inputs[0].default_value, P['tint'])): bad.append(f'{name} tint changed')
        if abs(N['glass_bsdf'].inputs['Roughness'].default_value - P['rough']) > 1e-4: bad.append(f'{name} roughness changed')
    m = D.materials.get(GLASS_MAT)
    for n in GLASS_OBJS:
        o = D.objects.get(n)
        if o and m and any(s.material != m for s in o.material_slots): bad.append(f'{n} wears another material')
    root = D.objects.get('CAR_ROOT'); seen = set()
    for o in D.objects:
        if o.type != 'MESH' or not root or not _under(o, root): continue
        for s in o.material_slots:
            mm = s.material
            if not mm or mm.name in seen or not mm.use_nodes: continue
            seen.add(mm.name); ts = {nd.type for nd in mm.node_tree.nodes}
            alpha = any(nd.type == 'BSDF_PRINCIPLED' and (nd.inputs['Alpha'].is_linked or nd.inputs['Alpha'].default_value < 0.999) for nd in mm.node_tree.nodes)
            if ('BSDF_TRANSPARENT' in ts or alpha) and getattr(mm, 'surface_render_method', 'BLENDED') == 'DITHERED':
                bad.append(f'dithered transparency in {mm.name}')
    return bad


# ---- lamp optics (built once into car_p4.blend by build_car_p4.py; values here)
LAMP_HOUSING = 'Lamp housing • black graphite p4'
LAMP_CHROME = 'Lamp reflector • chrome p4'
LAMP_LENS = 'Projector lens • glass p4'
LAMP_GUIDE = 'Light guide • satin acrylic p4'


def make_lamp_mats():
    m, nt = _fresh(LAMP_HOUSING); b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'bsdf'); o = _nn(nt, 'ShaderNodeOutputMaterial', 'out'); nt.links.new(b.outputs[0], o.inputs[0])
    b.inputs['Base Color'].default_value = (0.012, 0.012, 0.013, 1); b.inputs['Roughness'].default_value = 0.32; b.inputs['Coat Weight'].default_value = 0.25; b.inputs['Coat Roughness'].default_value = 0.15
    b.inputs['Emission Strength'].default_value = 0.0
    m, nt = _fresh(LAMP_CHROME); b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'bsdf'); o = _nn(nt, 'ShaderNodeOutputMaterial', 'out'); nt.links.new(b.outputs[0], o.inputs[0])
    b.inputs['Base Color'].default_value = (0.90, 0.91, 0.92, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.06
    b.inputs['Emission Strength'].default_value = 0.0
    m, nt = _fresh(LAMP_LENS); b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'bsdf'); o = _nn(nt, 'ShaderNodeOutputMaterial', 'out'); nt.links.new(b.outputs[0], o.inputs[0])
    b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.0
    b.inputs['IOR'].default_value = 1.5; b.inputs['Emission Strength'].default_value = 0.0
    m, nt = _fresh(LAMP_GUIDE); b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'guide_bsdf'); o = _nn(nt, 'ShaderNodeOutputMaterial', 'out'); nt.links.new(b.outputs[0], o.inputs[0])
    b.inputs['Base Color'].default_value = (0.82, 0.83, 0.85, 1); b.inputs['Roughness'].default_value = 0.28; b.inputs['Coat Weight'].default_value = 0.6
    b.inputs['Coat Roughness'].default_value = 0.05; b.inputs['Subsurface Weight'].default_value = 0.35; b.inputs['Subsurface Scale'].default_value = 0.004
    b.inputs['Emission Color'].default_value = (1.0, 0.97, 0.93, 1); b.inputs['Emission Strength'].default_value = 0.0


def drl(on=True, strength=6.0):
    """daytime running lights (the light-guide rings) on/off. Off by default: only a section that wants the car's lamps lit turns them on."""
    m = D.materials.get(LAMP_GUIDE)
    if m: m.node_tree.nodes['guide_bsdf'].inputs['Emission Strength'].default_value = strength if on else 0.0


# ---- tyre rubber and PCCB discs: shader detail keyed to per-vertex attributes written by build_car_p4.py
#   p4_hub (vector): vertex position relative to the hub centre in the car's frame at rest, +x outboard
#   p4_rn (float): normalised radius, 0 at the bead / inner edge of the friction ring, 1 at the tread / outer edge
TYRE_MAT = 'Tyre • rubber p4'
DISC_MAT = 'PCCB ceramic disc'


def _attr(nt, name, attr):
    a = _nn(nt, 'ShaderNodeAttribute', name); a.attribute_type = 'GEOMETRY'; a.attribute_name = attr; return a


def _band(nt, name, x, lo, hi, soft):
    """1 inside [lo, hi] with soft edges, 0 outside"""
    up = _nn(nt, 'ShaderNodeMapRange', name + '_up'); up.interpolation_type = 'SMOOTHSTEP'
    nt.links.new(x, up.inputs['Value']); up.inputs['From Min'].default_value = lo - soft; up.inputs['From Max'].default_value = lo + soft
    dn = _nn(nt, 'ShaderNodeMapRange', name + '_dn'); dn.interpolation_type = 'SMOOTHSTEP'
    nt.links.new(x, dn.inputs['Value']); dn.inputs['From Min'].default_value = hi + soft; dn.inputs['From Max'].default_value = hi - soft
    return _math(nt, name, 'MULTIPLY', up.outputs['Result'], dn.outputs['Result'])


def make_tyre():
    m, nt = _fresh(TYRE_MAT); L = nt.links
    out = _nn(nt, 'ShaderNodeOutputMaterial', 'out'); b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'tyre_bsdf'); L.new(b.outputs[0], out.inputs[0])
    hub = _attr(nt, 'hub', 'p4_hub'); rn = _attr(nt, 'rn', 'p4_rn')
    sx = _nn(nt, 'ShaderNodeSeparateXYZ', 'hub_xyz'); L.new(hub.outputs['Vector'], sx.inputs[0])
    # sidewall vs tread from the object-space normal (the axle is the object's x)
    geo = _nn(nt, 'ShaderNodeNewGeometry', 'geo'); vt = _nn(nt, 'ShaderNodeVectorTransform', 'n_obj')
    vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'OBJECT'; L.new(geo.outputs['Normal'], vt.inputs[0])
    nx = _nn(nt, 'ShaderNodeSeparateXYZ', 'n_xyz'); L.new(vt.outputs[0], nx.inputs[0])
    anx = _math(nt, 'abs_nx', 'ABSOLUTE', nx.outputs[0])
    swr = _nn(nt, 'ShaderNodeMapRange', 'sidewall'); swr.interpolation_type = 'SMOOTHSTEP'; L.new(anx, swr.inputs['Value'])
    swr.inputs['From Min'].default_value = 0.45; swr.inputs['From Max'].default_value = 0.75
    sw = swr.outputs['Result']; tread = _math(nt, 'tread', 'SUBTRACT', 1.0, sw)
    r = rn.outputs['Fac']
    rim_band = _band(nt, 'rimprot', r, 0.06, 0.15, 0.015)              # rim protector ridge: smoother rubber
    knurl_band = _band(nt, 'knurl', r, 0.42, 0.60, 0.01)               # knurled decor ring (no text)
    ang = _math(nt, 'ang', 'ARCTAN2', sx.outputs[2], sx.outputs[1])
    ridges = _math(nt, 'ridges', 'SINE', _math(nt, 'ang_k', 'MULTIPLY', ang, 720.0))
    knurl_h = _math(nt, 'knurl_h', 'MULTIPLY', _math(nt, 'knurl_sw', 'MULTIPLY', knurl_band, sw), ridges)
    # tread grooves: three circumferential grooves (lateral offsets in m, +x outboard)
    lat = sx.outputs[0]; grooves = None
    for i, g in enumerate((-0.055, 0.0, 0.055)):
        d = _math(nt, f'gd{i}', 'ABSOLUTE', _math(nt, f'gs{i}', 'SUBTRACT', lat, g))
        gr = _nn(nt, 'ShaderNodeMapRange', f'gw{i}'); gr.interpolation_type = 'SMOOTHSTEP'; L.new(d, gr.inputs['Value'])
        gr.inputs['From Min'].default_value = 0.0065; gr.inputs['From Max'].default_value = 0.0045
        grooves = gr.outputs['Result'] if grooves is None else _math(nt, f'gmax{i}', 'MAXIMUM', grooves, gr.outputs['Result'])
    groove = _math(nt, 'groove', 'MULTIPLY', grooves, tread)
    # micro texture
    tc = _nn(nt, 'ShaderNodeTexCoord', 'tc'); nz = _nn(nt, 'ShaderNodeTexNoise', 'micro'); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 900.0; nz.inputs['Detail'].default_value = 3.0
    # height: micro + knurl ridges - grooves
    h = _math(nt, 'h1', 'MULTIPLY_ADD', nz.outputs['Fac'], 0.25, knurl_h)
    h = _math(nt, 'h2', 'MULTIPLY_ADD', groove, -1.5, h)
    bp = _nn(nt, 'ShaderNodeBump', 'bump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.0015
    L.new(h, bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    # roughness: tread 0.72, sidewall 0.55, rim protector 0.38, knurl 0.62, groove 0.9
    rough = _math(nt, 'r_sw', 'MULTIPLY_ADD', sw, -0.17, 0.72)
    rough = _math(nt, 'r_rim', 'MULTIPLY_ADD', _math(nt, 'rim_sw', 'MULTIPLY', rim_band, sw), -0.17, rough)
    rough = _math(nt, 'r_kn', 'MULTIPLY_ADD', _math(nt, 'kn_sw', 'MULTIPLY', knurl_band, sw), 0.07, rough)
    rough = _math(nt, 'r_gr', 'MULTIPLY_ADD', groove, 0.2, rough)
    L.new(rough, b.inputs['Roughness'])
    # colour: carbon black, grooves darker, a faint grey bloom on the tread
    col = _math(nt, 'c_base', 'MULTIPLY_ADD', tread, 0.004, 0.016)
    col = _math(nt, 'c_gr', 'MULTIPLY_ADD', groove, -0.012, col)
    L.new(col, b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value = 0.18; b.inputs['Sheen Roughness'].default_value = 0.45; b.inputs['Sheen Tint'].default_value = (0.45, 0.45, 0.46, 1)
    b.inputs['Specular IOR Level'].default_value = 0.45; b.inputs['Emission Strength'].default_value = 0.0
    return m


def make_disc():
    """PCCB friction ring: dark ceramic with fine grain, the polished pad track, concentric machining and cross-drilled holes in
    curved rows (24 rows x 3 holes). Keyed to p4_hub / p4_rn so the pattern turns with the disc."""
    m, nt = _fresh(DISC_MAT); L = nt.links
    out = _nn(nt, 'ShaderNodeOutputMaterial', 'out'); b = _nn(nt, 'ShaderNodeBsdfPrincipled', 'disc_bsdf'); L.new(b.outputs[0], out.inputs[0])
    hub = _attr(nt, 'hub', 'p4_hub'); rn = _attr(nt, 'rn', 'p4_rn')
    sx = _nn(nt, 'ShaderNodeSeparateXYZ', 'hub_xyz'); L.new(hub.outputs['Vector'], sx.inputs[0])
    y, z = sx.outputs[1], sx.outputs[2]
    rm = _math(nt, 'r_m', 'SQRT', _math(nt, 'r2', 'ADD', _math(nt, 'yy', 'MULTIPLY', y, y), _math(nt, 'zz', 'MULTIPLY', z, z)))
    ang = _math(nt, 'ang', 'ARCTAN2', z, y)
    NROW = 24.0; holes = None
    for k, f in enumerate((0.30, 0.52, 0.74)):
        a = _math(nt, f'a{k}', 'MULTIPLY_ADD', ang, NROW / (2 * math.pi), 0.30 * k)
        fa = _math(nt, f'fa{k}', 'SUBTRACT', _math(nt, f'fr{k}', 'FRACT', a), 0.5)
        arc = _math(nt, f'arc{k}', 'MULTIPLY', fa, _math(nt, f'circ{k}', 'MULTIPLY', rm, 2 * math.pi / NROW))
        dr = _math(nt, f'dr{k}', 'MULTIPLY', _math(nt, f'drn{k}', 'SUBTRACT', rn.outputs['Fac'], f), 0.068)
        d = _math(nt, f'd{k}', 'SQRT', _math(nt, f'd2{k}', 'ADD', _math(nt, f'aa{k}', 'MULTIPLY', arc, arc), _math(nt, f'rr{k}', 'MULTIPLY', dr, dr)))
        hm = _nn(nt, 'ShaderNodeMapRange', f'hole{k}'); hm.interpolation_type = 'SMOOTHSTEP'; L.new(d, hm.inputs['Value'])
        hm.inputs['From Min'].default_value = 0.0040; hm.inputs['From Max'].default_value = 0.0031
        holes = hm.outputs['Result'] if holes is None else _math(nt, f'hmax{k}', 'MAXIMUM', holes, hm.outputs['Result'])
    track = _band(nt, 'track', rn.outputs['Fac'], 0.12, 0.92, 0.04)
    rings = _math(nt, 'rings', 'SINE', _math(nt, 'rings_k', 'MULTIPLY', rm, 2 * math.pi * 900.0))
    tc = _nn(nt, 'ShaderNodeTexCoord', 'tc'); nz = _nn(nt, 'ShaderNodeTexNoise', 'grain'); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 1500.0; nz.inputs['Detail'].default_value = 2.0
    col = _math(nt, 'c0', 'MULTIPLY_ADD', nz.outputs['Fac'], 0.05, 0.035)
    col = _math(nt, 'c1', 'MULTIPLY_ADD', track, 0.025, col)
    col = _math(nt, 'c2', 'MULTIPLY', col, _math(nt, 'c_h', 'SUBTRACT', 1.0, _math(nt, 'c_h9', 'MULTIPLY', holes, 0.92)))
    L.new(col, b.inputs['Base Color'])
    rough = _math(nt, 'r0', 'MULTIPLY_ADD', track, -0.22, 0.62)
    rough = _math(nt, 'r1', 'MULTIPLY_ADD', holes, 0.35, rough); L.new(rough, b.inputs['Roughness'])
    b.inputs['Metallic'].default_value = 0.15
    h = _math(nt, 'h0', 'MULTIPLY_ADD', _math(nt, 'rings_t', 'MULTIPLY', rings, track), 0.08, _math(nt, 'h_hole', 'MULTIPLY', holes, -1.0))
    bp = _nn(nt, 'ShaderNodeBump', 'bump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.002
    L.new(h, bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Emission Strength'].default_value = 0.0; b.inputs['Emission Color'].default_value = (0, 0, 0, 1)
    return m



# ---------------------------------------------------------------- loading and the rig (same API as animatic2/work/D/dcar.py)
def _bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


def _empty(name, loc, parent=None):
    e = D.objects.new(name, None); C.scene.collection.objects.link(e); e.empty_display_size = 0.2
    if parent: e.parent = parent
    e.location = loc; return e


def reparent(o, p):
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw


def _under(o, r):
    p = o.parent
    while p is not None:
        if p == r: return True
        p = p.parent
    return False


def ensure_loaded():
    """append the car from car_v3.blend unless it is already in this file"""
    if 'CAR_ROOT' in D.objects and D.objects['CAR_ROOT'].get('car_v3'): return
    if 'CAR_ROOT' in D.objects: raise RuntimeError('car_v3: a different car (CAR_ROOT without the car_v3 tag) is already in this file')
    with D.libraries.load(CAR_V3_BLEND, link=False) as (src, dst):
        dst.objects = list(src.objects)
    col = D.collections.new('CAR_V3'); C.scene.collection.children.link(col)
    for o in dst.objects:
        if o is not None: col.objects.link(o)
    C.view_layer.update()


def lock_lid():
    """engine lid shut: no animation on the hinge, rotation back to the built closed pose"""
    h = D.objects.get('Deck hinge axis')
    if not h: return
    if h.animation_data: h.animation_data_clear()
    h.rotation_mode = 'XYZ'; h.rotation_euler = tuple(h.get('closed_rot', (0.0, 0.0, 0.0)))


_ALLOW_LID = [False]


def setup(guard=True, lid_animation=False):
    """lid_animation=True only for the studio assembly (ballet), where the lid closes on camera; never on the road."""
    _ALLOW_LID[0] = bool(lid_animation)
    ensure_loaded()
    sc = C.scene; root = D.objects['CAR_ROOT']; root.rotation_mode = 'XYZ'
    m = D.materials.get(PAINT_NAME)
    if not m or not m.use_nodes or any(k not in m.node_tree.nodes for k in _PAINT_NODES): m = make_paint()
    _apply_values(m); apply_wheel_finish()
    make_glass(); fix_lens_covers()
    if not root.get('car_p4'): print('CAR_P4 WARNING: the car in this file is not car_p4 (no lamp optics / tyre / disc detail): open or append car_p4.blend')
    if not _ALLOW_LID[0]: lock_lid()
    C.view_layer.update()
    if 'BODY_PIVOT' in D.objects:                                       # already rigged in this run
        body = D.objects['BODY_PIVOT']
        corner = {c: (D.objects['HUB_' + c], D.objects['STEER_' + c], D.objects['SPIN_' + c]) for c in CORNERS}
    else:
        body = _empty('BODY_PIVOT', Vector((0, 0.15, 0.48)), root); C.view_layer.update()
        corner = {}
        for c in CORNERS:
            lo, hi = _bbox(D.objects['Tyre • ' + c]); ctr = (lo + hi) / 2
            hub = _empty('HUB_' + c, ctr, root); steer = _empty('STEER_' + c, Vector(), hub); spin = _empty('SPIN_' + c, Vector(), steer)
            C.view_layer.update()
            for n in WHEEL_PARTS:
                if n + c in D.objects: reparent(D.objects[n + c], spin)
            reparent(D.objects['caliper_' + c], steer); corner[c] = (hub, steer, spin)
        wheel = {o.name for c in corner for o in corner[c][2].children} | {'caliper_' + c for c in CORNERS}
        for o in list(D.objects):
            if o.parent == root and o.name not in wheel and o.name != 'BODY_PIVOT' and not o.name.startswith(('HUB_',)):
                reparent(o, body)
    R_AXLE = {'F': float(root.get('tyre_r_front', TYRE_R['F'])), 'R': float(root.get('tyre_r_rear', TYRE_R['R']))}
    if guard: install_guard()
    meshes = [o for o in D.objects if o.type == 'MESH' and _under(o, root)]
    plates = [D.objects[n] for n in ('plate_front', 'plate_rear') if n in D.objects]
    return dict(root=root, body=body, corner=corner, R_WHEEL=R_AXLE['F'], R_AXLE=R_AXLE, paint=m, plates=plates, meshes=meshes,
                datum=None, engine=[])


# ---------------------------------------------------------------- wheels: v / r, right direction, and the blur rule
def wheel_angle(distance_m, corner):
    """spin angle (rad, about the SPIN empty's local +x) after rolling distance_m forward. + x rotation moves the top of the
    wheel toward -y (the car's front), which is forward rolling. Front and rear differ: r = 0.347 m front, 0.364 m rear."""
    return distance_m / TYRE_R['F' if corner[0] == 'F' else 'R']


def set_wheels(car, distance_m):
    for c, (hub, steer, spin) in car['corner'].items():
        spin.rotation_mode = 'XYZ'; spin.rotation_euler.x = distance_m / car['R_AXLE']['F' if c[0] == 'F' else 'R']


def key_wheels_from_path(car, f0, f1, d0=0.0):
    """after CAR['root'] is animated: walk frames f0..f1, accumulate the distance travelled along the car's own forward axis
    (reversing counts negative) and key every SPIN empty, linear. Returns the per-frame distances."""
    sc = C.scene; root = car['root']; d = d0; prev = None; out = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); M = root.matrix_world; p = M.translation.copy(); fwd = (M.to_3x3() @ Vector((0, -1, 0))).normalized()
        if prev is not None: d += (p - prev).dot(fwd)
        prev = p; out[f] = d; set_wheels(car, d)
        for c, (hub, steer, spin) in car['corner'].items(): spin.keyframe_insert('rotation_euler', index=0, frame=f)
    for c, (hub, steer, spin) in car['corner'].items():
        ad = spin.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    return out


def _fcurves(action):
    if hasattr(action, 'fcurves') and action.fcurves is not None:
        try: return list(action.fcurves)
        except Exception: pass
    out = []                                                     # Blender 5 layered actions
    for layer in getattr(action, 'layers', []):
        for strip in layer.strips:
            for cb in getattr(strip, 'channelbags', []): out += list(cb.fcurves)
    return out


def blur_rule(speed_mps, fps=30, axle='R', close_up=True):
    """The wheel is 10 spokes in 5 pairs (pattern period 72 deg). Per frame the wheel turns step = v / (r * fps).
    - step <= 0.2 period: spokes read sharp and turn the right way. Shutter 0.5 (normal), no special handling.
    - step >= 1 period: the spokes would alias (wagon wheel). Use a blur arc of at least one period, so the spokes smear into a
      clean disc that never appears to stop or reverse: shutter = max(0.5, period/step) (<= 1), enough motion-blur steps.
    - in between (about 10-50 km/h at 30 fps): no shutter can hide it. For close-ups (wheel taller than ~1/4 of the frame) do
      not hold the wheel in shot at these speeds: frame it smaller, cut on the move, or let the speed leave the band. Wide shots
      are fine with shutter 0.5 (the spokes are too small to strobe visibly).
    Returns dict(step_deg, mode, shutter, steps, note)."""
    r = TYRE_R[axle]; step = speed_mps / (r * fps); P = SPOKE_PERIOD; k = step / P
    if k <= 0.2: return dict(step_deg=round(math.degrees(step), 1), mode='sharp', shutter=0.5, steps=1, note='spokes read; normal shutter')
    if k >= 1.0:
        sh = min(1.0, max(0.5, P / step)); arc = step * sh
        return dict(step_deg=round(math.degrees(step), 1), mode='disc', shutter=round(sh, 3), steps=int(min(32, max(4, math.ceil(arc / (P / 6))))),
                    note='blur arc >= one spoke period: spokes smear to a disc, no false motion')
    return dict(step_deg=round(math.degrees(step), 1), mode='avoid' if close_up else 'wide_ok', shutter=0.5, steps=4,
                note='strobe band: keep the wheel small in frame or out of a held close-up at this speed')


def apply_blur(scene, rule):
    scene.render.use_motion_blur = True                          # every mode uses a real shutter; 'sharp' is the normal 0.5
    scene.render.motion_blur_shutter = rule['shutter']
    for tgt, attr in ((scene.eevee, 'motion_blur_steps'), (scene.render, 'motion_blur_steps')):
        try: setattr(tgt, attr, rule['steps']); break
        except Exception: pass


# ---------------------------------------------------------------- checks and the guard
def plate_readable(o):
    """True if the plate texture reads left-to-right and upright for a viewer facing the plate's front face"""
    me = o.data; M = o.matrix_world; uv = me.uv_layers.active.data; f = me.polygons[0]
    pts = [(M @ me.vertices[me.loops[li].vertex_index].co, uv[li].uv.copy()) for li in f.loop_indices]
    n = (M.to_3x3() @ f.normal).normalized()
    (p0, a), = [x for x in pts if x[1].x < 0.5 and x[1].y < 0.5]
    (p1, b), = [x for x in pts if x[1].x > 0.5 and x[1].y < 0.5]
    (p2, c), = [x for x in pts if x[1].x < 0.5 and x[1].y > 0.5]
    right = (-n).cross(Vector((0, 0, 1)))
    return (p1 - p0).dot(right) > 0 and (p2 - p0).z > 0, n


def assert_car(strict=True):
    errs = []
    ok, bad = paint_ok()
    if not ok: errs.append(f'paint drift {bad}')
    for o in D.objects:
        if o.type != 'MESH': continue
        for s in o.material_slots:
            mn = s.material.name if s.material else ''
            if mn != PAINT_NAME and ('Ultraviolet' in mn or mn.startswith('M70') or 'ultraviolet' in mn): errs.append(f'other paint {mn} on {o.name}')
    for n in ('body_paint', 'Roof • inset magnesium pressing'):
        o = D.objects.get(n)
        if o and any((s.material is None or s.material.name != PAINT_NAME) for s in o.material_slots): errs.append(f'{n} not all paint')
    h = D.objects.get('Deck hinge axis')
    if h and not _ALLOW_LID[0]:
        want = tuple(h.get('closed_rot', (0, 0, 0)))
        if (h.animation_data and h.animation_data.action) or any(abs(a - b) > 1e-5 for a, b in zip(h.rotation_euler, want)): errs.append('engine lid not shut / animated')
    if not wheel_finish_ok(): errs.append('wheel finish differs from WHEEL_FINISH')
    errs += glass_ok()
    wings = [o for o in D.objects if o.name.startswith('RS • original aerofoil')]
    if len(wings) != 1: errs.append(f'{len(wings)} wings')
    if any(o.name.startswith('Swan neck') for o in D.objects): errs.append('swan-neck uprights present')
    ups = [o for o in D.objects if o.name.startswith('RS • upright')]
    if len(ups) != 2: errs.append(f'{len(ups)} uprights')
    for n in ('plate_front', 'plate_rear'):
        o = D.objects.get(n)
        if not o: errs.append(f'{n} missing'); continue
        rd, nrm = plate_readable(o)
        if not rd: errs.append(f'{n} mirrored or upside down')
        if (n == 'plate_rear') != (nrm.dot((D.objects['CAR_ROOT'].matrix_world.to_3x3() @ Vector((0, 1, 0)))) > 0): errs.append(f'{n} faces the wrong way')
    for c in CORNERS:
        o = D.objects.get('Brake disc • ' + c)
        if o:
            for s in o.material_slots:
                if s.material and s.material.use_nodes:
                    for nd in s.material.node_tree.nodes:
                        if nd.type == 'BSDF_PRINCIPLED' and nd.inputs['Emission Strength'].default_value > 0 and tuple(nd.inputs['Emission Color'].default_value[:3]) != (0, 0, 0):
                            errs.append(f'disc {c} emits ({s.material.name})')
                        if nd.type == 'EMISSION': errs.append(f'disc {c} has an emission shader')
    if errs and strict: raise AssertionError('car_v3: ' + '; '.join(errs))
    return errs


def _guard(scene, *a):
    ok, bad = paint_ok()
    if not ok:
        m = D.materials.get(PAINT_NAME)
        if not m or not m.use_nodes or any(k not in m.node_tree.nodes for k in _PAINT_NODES): make_paint()
        else: _apply_values(m)
        print('CAR_V3 GUARD: a section changed the paint, values re-applied:', bad)
    h = D.objects.get('Deck hinge axis')
    if h and not _ALLOW_LID[0] and any(abs(a_ - b) > 1e-5 for a_, b in zip(h.rotation_euler, tuple(h.get('closed_rot', (0, 0, 0))))):
        lock_lid(); print('CAR_V3 GUARD: the engine lid was open at render time; shut it')
    gb = glass_ok()
    if gb:
        make_glass(); fix_lens_covers(); print('CAR_V3 GUARD: glass drifted (low-sample speckle risk), rebuilt:', gb)


def install_guard():
    hs = bpy.app.handlers.render_pre
    for f in list(hs):
        if getattr(f, '__name__', '') == '_guard': hs.remove(f)
    hs.append(_guard)
