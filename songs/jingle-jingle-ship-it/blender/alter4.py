"""cast_work/alter/alter2.py <B1|B2>: cast plate 3, alter_ego. "Me" (her_A.blend) and "also me" (her_B1.blend looking at her / her_B2.blend nodding at the lens)
by the mantel with the garland and the two stockings. The mantel, garland and wall lights are the hero2 fork's (hero_work/alter/alter.py, read as text;
nothing there is edited). New: the two characters (build_her2.py), real knitted stockings (a stuffed sock shape, red heel and toe, a fluffy fleece cuff,
chenille letters with their own fibres, centred by measurement), a cooler blue-hour fill, an eye light for catchlights.
Run from the studio root: BN_OUT=... tools/gpuq.sh aiwfc_cast_alter_<v> Blender -b -P cast_work/alter/alter2.py -- B1
Env: BN_PCT, BN_SPP, BN_OUT, BN_DRY, BN_CPU, ALTER_CAM/ALTER_AIM/ALTER_LENS."""
import bpy, sys, os, math, json, glob, random, time, traceback
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); CW = HERE; sys.path.insert(0, CW); sys.path.insert(0, os.path.dirname(HERE))
ROOT = os.environ.get('STUDIO', os.getcwd()); FILM = os.path.join(ROOT, 'songs/all-i-want-for-christmas')
sys.path[:0] = [os.path.join(ROOT, 'songs/run-it/blender'), os.path.join(ROOT, 'characters', 'rain_her_r2')]
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
VAR = argv[0] if argv else 'B1'
E = os.environ.get
PCT = int(E('BN_PCT', '100')); SPP = int(E('BN_SPP', '96')); OUT = E('BN_OUT', os.path.join(CW, 'out', f'alter_{VAR}_p{PCT}.png')); DRY = E('BN_DRY', '0') == '1'
D = bpy.data; rad = math.radians; PH = os.path.join(ROOT, 'assets/polyhaven'); random.seed(7); T0 = time.time()
RES = (1920, 1080)


def log(*a): print(f'[alter2 {time.time() - T0:5.0f}s]', *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
import wb
sc = bpy.context.scene
src = open(os.path.join(FILM, 'hero_work/alter/alter.py')).read()
i0 = src.index('# ---------------------------------------------------------------- materials'); i1 = src.index('# ---------------------------------------------------------------- build')
G = globals(); exec(compile(src[i0:i1], 'hero_work/alter/alter.py [set]', 'exec'), G)
import wardrobe as W
import her_look as HL


def knit_two_tone(name, base, accent, toe_sg):
    """her hat's chunky stockinette (her_look.chunky_knit) in cream, with a candy-red toe and heel knitted in: the colour is chosen by where a stitch is on the stocking"""
    m = HL.chunky_knit(name, (1.0, 1.0, 1.0), stitch=0.0105); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    img_col = b.inputs['Base Color'].links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    def math_(op, a, b_=None, clamp=False):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    xs = math_('MULTIPLY', sep.outputs['X'], float(toe_sg))
    if STOCK7:      # fix7: the toe cap's edge is a gentle arc (xs = TOE_X0 + TOE_K (z - TOE_Z)^2, a '(' round the toe); the heel a round cap on the back-bottom corner
        zt = math_('ADD', sep.outputs['Z'], -TOE_Z); arc = math_('SUBTRACT', math_('SUBTRACT', xs, TOE_X0), math_('MULTIPLY', math_('MULTIPLY', zt, zt), TOE_K))
        toe = math_('MULTIPLY', arc, 400.0, clamp=True)
        hx = math_('ADD', xs, -HEEL_C[0]); hz = math_('ADD', sep.outputs['Z'], -HEEL_C[1])
        hd = math_('SQRT', math_('ADD', math_('MULTIPLY', hx, hx), math_('MULTIPLY', hz, hz)))
        heel = math_('MULTIPLY', math_('SUBTRACT', HEEL_R, hd), 400.0, clamp=True)
    else:
        toe = math_('MULTIPLY', math_('SUBTRACT', xs, 0.205), 400.0, clamp=True)                                # the toe: beyond x = 0.205 toward the toe
        hx = math_('ADD', xs, 0.118); hz = math_('ADD', sep.outputs['Z'], 0.452)                                 # the heel: a round patch at the back lower corner
        hd = math_('SQRT', math_('ADD', math_('MULTIPLY', hx, hx), math_('MULTIPLY', hz, hz)))
        heel = math_('MULTIPLY', math_('SUBTRACT', 0.098, hd), 400.0, clamp=True)
    mask = math_('MAXIMUM', toe, heel)
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (*base, 1); mix.inputs[7].default_value = (*accent, 1); nt.links.new(mask, mix.inputs['Factor'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    nt.links.new(img_col, mul.inputs[6]); nt.links.new(mix.outputs[2], mul.inputs[7]); nt.links.new(mul.outputs[2], b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value = 0.5
    if STOCK7:
        b.inputs['Sheen Weight'].default_value = float(E('ST7_SHEEN', '0.30')); b.inputs['Sheen Tint'].default_value = (1.0, 0.35, 0.35, 1)
        bn = b.inputs['Normal'].links[0].from_node if b.inputs['Normal'].is_linked else None
        if bn is not None and 'Strength' in bn.inputs: bn.inputs['Strength'].default_value = min(1.0, bn.inputs['Strength'].default_value * float(E('ST7_BUMPK', '1.6')))
    return m


STOCK_FACTS = {}
STOCK7 = E('AR_STOCK7', '1') == '1'           # fix7 (her note: "The stockings look very poorly made/plain the writing almost unreadable"): the premium stocking (as film_v5/stocking2.py)
TOE_X0, TOE_K, TOE_Z = 0.212, 2.5, -0.440; HEEL_C, HEEL_R = (-0.162, -0.512), 0.150


def stocking3d(tag, cx, toe_sg, words):
    """a great big knitted stocking, stuffed and soft: the sock's outline as a thick rounded body (remeshed, so it can sag and dimple), cream stockinette with a red
    toe and heel, a deep fluffy fleece cuff, a knitted loop on a brass hook; the words as chenille letters, each its own colour with its own pile, centred on the leg"""
    Wd = 0.30; TOP = 0.908; y = 0.438; h = Wd / 2; rng = np.random.default_rng(11 if tag == 'ME' else 12)
    knit = knit_two_tone('ST_knit_' + tag, (0.30, 0.006, 0.014), (0.82, 0.76, 0.64), toe_sg) if not STOCK7 else \
        knit_two_tone('ST_knit_' + tag, tuple(json.loads(E('ST7_RED', '[0.115, 0.0022, 0.0085]'))), tuple(json.loads(E('ST7_GREEN', '[0.008, 0.050, 0.021]'))), toe_sg)
    cuffm = W.fleece('ST_cuff', (0.86, 0.84, 0.80), sheen=.7); brass = D.materials.get('AL_brass') or wb.mat('AL_brass', (0.80, 0.56, 0.22), rough=.28, metal=1.0)
    pts = [(-h, 0, 'V'), (h, 0, 'V'), (h, -0.300, 'A'), (h + 0.035, -0.345, 'A'), (h + 0.105, -0.375, 'A'), (h + 0.158, -0.415, 'A'), (h + 0.162, -0.462, 'A'),
           (h + 0.120, -0.495, 'A'), (h + 0.03, -0.505, 'A'), (-0.045, -0.502, 'A'), (-h - 0.002, -0.482, 'A'), (-h - 0.022, -0.430, 'A'), (-h - 0.008, -0.370, 'A'), (-h, -0.320, 'A')]
    cu = D.curves.new('stk_' + tag, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = 0.006; cu.bevel_depth = 0.036; cu.bevel_resolution = 8; cu.resolution_u = 20
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = True
    for bp, (px, pz, t) in zip(sp.bezier_points, pts):
        bp.co = (toe_sg * px, pz, 0); bp.handle_left_type = bp.handle_right_type = 'VECTOR' if t == 'V' else 'AUTO'
    o = D.objects.new('stk_' + tag, cu); sc.collection.objects.link(o); o.rotation_euler = (rad(90), 0, 0); o.location = (0, 0, 0); body = to_mesh(o)
    body.data.transform(body.matrix_world); body.matrix_world = Matrix.Identity(4)                         # the sock in its own frame: x across, y depth, z down from the hanging point
    for p_ in body.data.polygons: p_.use_smooth = True
    rm = body.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.0045; rm.use_smooth_shade = True
    t1 = D.textures.new('stk_sag_' + tag, 'CLOUDS'); t1.noise_scale = 0.10; d1 = body.modifiers.new('sag', 'DISPLACE'); d1.texture = t1; d1.strength = 0.020; d1.mid_level = 0.5; d1.texture_coords = 'LOCAL'
    t2 = D.textures.new('stk_dimple_' + tag, 'CLOUDS'); t2.noise_scale = 0.030; d2 = body.modifiers.new('dimple', 'DISPLACE'); d2.texture = t2; d2.strength = 0.005; d2.mid_level = 0.5
    sm = body.modifiers.new('sm', 'SMOOTH'); sm.iterations = 4; sm.factor = 0.5
    body.data.materials.clear(); body.data.materials.append(knit); body.location = (cx, y, TOP); body = to_mesh(body); body.name = 'STOCKING_' + tag
    for p_ in body.data.polygons: p_.use_smooth = True
    # the front of the leg, measured (the letters lie on it)
    bpy.context.view_layer.update(); from mathutils.bvhtree import BVHTree
    V = [body.matrix_world @ v.co for v in body.data.vertices]; T = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in body.data.polygons])
    def front(x, z):
        hit = T.ray_cast(Vector((x, y - 0.5, z)), Vector((0, 1, 0))); return hit[0].y if hit[0] is not None else y - 0.04
    # the cuff: a deep soft roll of fleece round the top, with its pile
    cuff = wb.box(f'STOCKCUFF_{tag}', (Wd + 0.050, 0.110, 0.112), (cx, y, TOP - 0.046), cuffm, .034)
    ss = cuff.modifiers.new('ss', 'SUBSURF'); ss.levels = 2; ss.render_levels = 2
    t3 = D.textures.new('stk_cuff_' + tag, 'CLOUDS'); t3.noise_scale = 0.018; d3 = cuff.modifiers.new('nub', 'DISPLACE'); d3.texture = t3; d3.strength = 0.010; d3.mid_level = 0.5
    cuff = to_mesh(cuff); cuff.name = f'STOCKCUFF_{tag}'
    for p_ in cuff.data.polygons: p_.use_smooth = True
    cco, ctr = W.base_mesh(cuff); cc = cco.mean(0)
    pile = W.fibres(f'STOCKCUFF_pile_{tag}', cco, ctr, 30000 if not STOCK7 else int(E('ST7_FURN', '72000')), 0.0105 if not STOCK7 else float(E('ST7_FURL', '0.0165')), W.fibre_mat('ST_pile_white', (0.86, 0.84, 0.80), sheen=.6), rng, outward=lambda R: R - cc, r0=0.00030, droop=0.25)
    # hanging loop + hook
    lx = cx - toe_sg * (h - 0.012); parts = [wb.torus(f'stkloop_{tag}', 0.016, 0.0040, (lx, y, TOP + 0.010), cuffm, rot=(rad(90), 0, 0))]
    hy0 = y - 0.006; hy1 = SHELF_Y0 + 0.080 - 0.0006
    parts.append(wb.cyl(f'stkhook_{tag}', 0.0032, hy1 - hy0, (lx, (hy0 + hy1) / 2, TOP + 0.019), brass, verts=16, bevel=0, rot=(rad(90), 0, 0)))
    parts.append(wb.sph(f'stkhookend_{tag}', 0.0062, (lx, hy0, TOP + 0.019), brass, seg=16))
    parts = [to_mesh(p_) if p_.modifiers else p_ for p_ in parts]; hook = join(parts, 'STOCKHOOK_' + tag)
    if STOCK7:
        return stocking7_finish(tag, cx, toe_sg, words, body, cuff, pile, hook, front, Wd, TOP, y, h, rng)
    # the letters
    COLS = [(0.86, 0.81, 0.68)]      # her colours: candy red, forest green, lilac, blue
    font = D.fonts.load(os.path.join(ROOT, 'assets/fonts/InterDisplay-Black.otf'), check_existing=True)
    leg_top = TOP - 0.122; leg_bot = TOP - 0.345; nl = len(words); cap = 0.120 if nl == 1 else 0.088; gap_l = 0.022
    total_h = nl * cap + (nl - 1) * gap_l; zc = (leg_top + leg_bot) / 2 - 0.004; ci = 0 if tag == 'ME' else 3; letters = []; facts = []; piles = []
    lines = []                                                                # pass 1: every line's letters, measured
    for li, word in enumerate(words):
        glyphs = []
        for ch in word:
            cu = D.curves.new('ch', 'FONT'); cu.body = ch; cu.font = font; cu.size = 1.0; cu.extrude = 0.022; cu.bevel_depth = 0.012; cu.bevel_resolution = 3; cu.resolution_u = 12
            t = D.objects.new(f'let_{tag}_{li}_{ch}', cu); sc.collection.objects.link(t); t.rotation_euler = (rad(90), 0, 0)
            col = COLS[ci % len(COLS)]; mm = D.materials.get('ST_felt_cream') or fuzzy('ST_felt_cream', col, bump=0.35, scale=1400.0, sheen=0.35, rough=0.9); cu.materials.append(mm)
            m_ = to_mesh(t); lo, hi = wbox(m_); glyphs.append((m_, lo, hi, col, ci)); ci += 1
        hcap = max(hi.z - lo.z for _, lo, hi, _, _ in glyphs); s0 = cap / hcap; tw0 = sum((hi.x - lo.x) * s0 for _, lo, hi, _, _ in glyphs) + 0.10 * cap * (len(glyphs) - 1)
        lines.append((word, glyphs, hcap, tw0))
    kfit = min([1.0] + [(Wd - 0.064) / tw0 for _, _, _, tw0 in lines])              # ONE cap height for every line of a stocking: the widest word sets it (3 cm of knit each side)
    cap *= kfit; gap_l *= kfit; total_h = nl * cap + (nl - 1) * gap_l
    for li, (word, glyphs, hcap, _) in enumerate(lines):                       # pass 2: laid out from the measured boxes, centred on the leg
        s = cap / hcap; sp_ = 0.10 * cap; widths = [(hi.x - lo.x) * s for _, lo, hi, _, _ in glyphs]; tw = sum(widths) + sp_ * (len(glyphs) - 1); capw = cap
        z0 = zc + total_h / 2 - li * (cap + gap_l) - cap; x = cx - tw / 2
        for (m_, lo, hi, col, k), w in zip(glyphs, widths):
            m_.scale = (s, s, s * 1.0); bpy.context.view_layer.update(); lo2, hi2 = wbox(m_); xm = x + w / 2
            yf = min(front(xm + dx, z0 + capw * fz) for dx in (-w * .3, 0, w * .3) for fz in (.2, .5, .8))
            m_.location += Vector((x - lo2.x, (yf + 0.0035) - hi2.y, z0 - lo2.z)); x += w + sp_; bpy.context.view_layer.update()
            m_ = to_mesh(m_)
            for p_ in m_.data.polygons: p_.use_smooth = True
            lco, ltr = W.base_mesh(m_); keep = lco[ltr].mean(1)[:, 1] < lco[:, 1].max() - 0.004
            pass                                                            # (v2) felt appliqué: crisp edges, no chenille pile
            letters.append(m_)
        facts.append(dict(word=word, x0=round(cx - tw / 2, 4), x1=round(cx + tw / 2, 4), z0=round(z0, 4), z1=round(z0 + capw, 4), cap_mm=round(capw * 1000, 1), margin_mm=[round((cx - tw / 2 - (cx - h)) * 1000, 1), round((cx + h - (cx + tw / 2)) * 1000, 1)], off_centre_mm=round(((cx - tw / 2 + cx + tw / 2) / 2 - cx) * 1000, 3)))
    bpy.context.view_layer.update(); lt = join(letters, 'LETTERS_' + tag)
    for o in [lt, cuff, pile, hook] + piles: o.parent = body; o.matrix_parent_inverse = body.matrix_world.inverted()
    STOCK_FACTS[tag] = dict(leg_x=[round(cx - h, 3), round(cx + h, 3)], words=facts); log('stocking', tag, STOCK_FACTS[tag]); return body, lt, cuff


def _st7_mats():
    """fix7 materials: cream tackle twill (a fine diagonal twill weave in the bump), gold satin-stitch border (metallic thread, fine bands), cream
    embroidery thread, velvet, holly leaf, berry, the bell's brass"""
    def mk(name, col, rough, metal=0.0, sheen=0.0, coat=0.0, wave=None):
        m = D.materials.get(name)
        if m: return m
        m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Coat Weight'].default_value = coat
        if wave:
            scale, prof, strength = wave
            tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
            wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 0.6; wv.inputs['Detail'].default_value = 1.0
            nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
            bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = strength; bm.inputs['Distance'].default_value = 0.0006
            nt.links.new(wv.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
        return m
    return dict(
        twill=mk('ST7_twill_cream', (0.80, 0.73, 0.58), 0.78, sheen=0.35, wave=(900.0, 0, 0.35)),
        gold=mk('ST7_gold_satin', (0.70, 0.47, 0.13), 0.34, metal=0.75, wave=(1600.0, 0, 0.45)),
        thread=mk('ST7_thread_cream', (0.78, 0.72, 0.58), 0.70, sheen=0.4),
        velvet=mk('ST7_velvet', (0.10, 0.003, 0.008), 0.55, sheen=1.0),
        leaf=mk('ST7_holly', (0.010, 0.060, 0.022), 0.30, coat=0.6),
        berry=mk('ST7_berry', (0.50, 0.006, 0.012), 0.22, coat=1.0),
        brass=mk('ST7_bell_gold', (0.85, 0.60, 0.20), 0.20, metal=1.0),
        slot=mk('ST7_bell_slot', (0.010, 0.008, 0.006), 0.6))


def _kd2(bm):
    """a KD tree of the cream letters' vertices (x, z in the wall plane)"""
    from mathutils.kdtree import KDTree
    kd = KDTree(len(bm.verts))
    for i, v in enumerate(bm.verts): kd.insert(Vector((v.co.x, 0.0, v.co.z)), i)
    kd.balance(); return kd


def _clamp_border(bm, kd, maxd):
    """the offset outline makes miter spikes at acute inner corners (the M): pull any gold vertex farther than maxd from the cream letters back to maxd"""
    n = 0
    for v in bm.verts:
        q = Vector((v.co.x, 0.0, v.co.z)); co, i, d = kd.find(q)
        if d > maxd:
            nq = co + (q - co).normalized() * maxd; v.co.x, v.co.z = nq.x, nq.z; n += 1
    log('border spikes clamped', n)


def stocking7_finish(tag, cx, toe_sg, words, body, cuff, pile, hook, front, Wd, TOP, y, h, rng):
    """fix7: the rest of the premium stocking (matches film_v5/stocking2.py): the names as cream tackle-twill applique on a gold satin-stitched border
    (two thin layers lying on the knit, cream raised over gold), a cream blanket stitch round the green heel and toe, a velvet loop, a holly sprig with
    berries and a small gold jingle bell on the fur cuff. Everything is parented to the body (the yaw/roll after this moves it all together)."""
    import bmesh, xmaslib as X
    from mathutils.bvhtree import BVHTree
    M = _st7_mats(); bpy.context.view_layer.update()
    Vb = [body.matrix_world @ v.co for v in body.data.vertices]; TB = BVHTree.FromPolygons(Vb, [tuple(p.vertices) for p in body.data.polygons])
    def hit(x, z):
        r = TB.ray_cast(Vector((x, y - 0.6, z)), Vector((0, 1, 0))); return r[0].y if r[0] is not None else None
    W2 = lambda xs, zl: (cx + toe_sg * xs, TOP + zl)                        # sock frame (xs toward the toe, z down from the hang point) -> world x, z
    # the loop: velvet
    for o in [hook]:
        for i, m_ in enumerate(o.data.materials):
            if m_ and m_.name.startswith('ST_cuff'): o.data.materials[i] = M['velvet']
    # ---- the names: cream twill over a gold border, lying on the knit
    font = D.fonts.load(os.path.join(ROOT, 'assets/fonts', E('ST7_FONT', 'Anton-Regular.ttf')), check_existing=True)
    nl = len(words); Z_TOP, Z_BOT = float(E('ST7_ZTOP', '-0.150')), float(E('ST7_ZBOT', '-0.330'))
    cap = 0.122 if nl == 1 else 0.082; gap_l = 0.020; GOFF = float(E('ST7_BORDER', '0.045')); SPACE = 1.16
    def line_obj(word, off, name):
        cu = D.curves.new(name, 'FONT'); cu.body = word; cu.font = font; cu.size = 1.0; cu.offset = off; cu.space_character = SPACE; cu.resolution_u = 10
        t = D.objects.new(name, cu); sc.collection.objects.link(t); t.rotation_euler = (rad(90), 0, 0); return t
    # measure (cream at size 1) to fit the leg: 3.6 cm of knit each side, the gold border included
    meas = []
    for li, word in enumerate(words):
        t = line_obj(word, GOFF, f'st7m_{tag}_{li}'); bpy.context.view_layer.update(); lo, hi = wbox(t)
        c2 = line_obj(word, 0.0, f'st7c_{tag}_{li}'); bpy.context.view_layer.update(); lo2, hi2 = wbox(c2)
        meas.append((hi.x - lo.x, hi2.z - lo2.z)); D.objects.remove(t, do_unlink=True); D.objects.remove(c2, do_unlink=True)
    hcap = max(m_[1] for m_ in meas); s = cap / hcap
    kfit = min([1.0] + [(Wd - 0.072) / (w_ * s) for w_, _ in meas]); s *= kfit; cap *= kfit; gap_l *= kfit
    total = nl * cap + (nl - 1) * gap_l; zc = (Z_TOP + Z_BOT) / 2
    layers = []; facts = []; KD_ = {}
    for li, word in enumerate(words):
        zb = zc + total / 2 - li * (cap + gap_l) - cap                        # baseline (local z) of this line's cream caps
        for off, lift, mat in ((0.0, 0.0040, M['twill']), (GOFF, 0.0022, M['gold'])):
            t = line_obj(word, off, f'st7_{tag}_{li}_{"g" if off else "c"}'); t.scale = (s, s, s); bpy.context.view_layer.update()
            lo, hi = wbox(t); ref = line_obj(word, 0.0, 'st7ref'); ref.scale = (s, s, s); bpy.context.view_layer.update(); lr, hr = wbox(ref); D.objects.remove(ref, do_unlink=True)
            wx_, wz_ = W2(0.0, zb); dx = (cx - (lr.x + hr.x) / 2); dz = wz_ - lr.z           # centre on the leg by the cream letters' box; caps sit on the baseline
            t.location += Vector((dx, 0, dz)); t.data.materials.append(mat); m_ = to_mesh(t)
            m_.data.transform(m_.matrix_world); m_.matrix_world = Matrix.Identity(4)
            bm = bmesh.new(); bm.from_mesh(m_.data); bmesh.ops.triangulate(bm, faces=bm.faces[:])
            for _ in range(4): bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
            if off == 0.0: KD_[li] = _kd2(bm)
            elif li in KD_: _clamp_border(bm, KD_[li], GOFF * s * 1.35)
            for v in bm.verts:
                yy = hit(v.co.x, v.co.z)
                v.co.y = (yy if yy is not None else y - 0.045) - lift
            bm.to_mesh(m_.data); bm.free()
            for p_ in m_.data.polygons: p_.use_smooth = True
            so = m_.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.0016; so.offset = 0.0
            layers.append(m_)
            if off == 0.0:
                bpy.context.view_layer.update(); l2, h2 = wbox(m_)
                facts.append(dict(word=word, x0=round(l2.x, 4), x1=round(h2.x, 4), z0=round(l2.z, 4), z1=round(h2.z, 4), cap_mm=round(cap * 1000, 1),
                                  below_cuff_mm=round(((TOP - 0.120) - h2.z) * 1000, 1)))
    lt = join(layers, 'LETTERS_' + tag)
    # ---- blanket stitch round the heel and the toe (cream thread on the green, legs into the patch)
    A = X.Acc(); R_ = 0.0015; LIFT = 0.0020
    def onsurf(xs, zl):
        x, z = W2(xs, zl); yy = hit(x, z)
        if yy is None or any(hit(x + ex, z + ez) is None for ex, ez in ((.012, 0), (-.012, 0), (0, .012), (0, -.012))): return None
        return Vector((x, yy - LIFT, z))
    def stitch(curve):                                                       # curve: [(xs, z, nxs, nz)] along the patch edge, n into the patch
        run = []
        def flush():
            if len(run) >= 2: X.tube_into(A, run[:], R_, 6)
            run.clear()
        acc = 0.0; prev = None
        for xs, zl, nx, nz in curve:
            p = onsurf(xs, zl)
            if p is None: flush(); prev = None; continue
            run.append(p)
            if prev is not None: acc += (p - prev).length
            prev = p
            if acc >= 0.013:
                acc = 0.0; q = onsurf(xs + nx * 0.011, zl + nz * 0.011)
                if q is not None: X.tube_into(A, [p, q], R_, 6)
        flush()
    tz = np.linspace(-0.30, -0.56, 160)
    toe = []
    for zl in tz:
        xs = TOE_X0 + TOE_K * (zl - TOE_Z) ** 2; d = 2 * TOE_K * (zl - TOE_Z)
        tvec = Vector((d, 1.0)).normalized(); nn = Vector((tvec.y, -tvec.x))
        if nn.x < 0: nn = -nn
        toe.append((xs, zl, nn.x, nn.y))
    stitch(toe)
    heel = []
    for a in np.linspace(0, 2 * math.pi, 420):
        heel.append((HEEL_C[0] + HEEL_R * math.cos(a), HEEL_C[1] + HEEL_R * math.sin(a), -math.cos(a), -math.sin(a)))
    stitch(heel)
    st = A.make('STOCKSTITCH_' + tag, [M['thread']], smooth=True)
    # ---- holly sprig, berries and a small gold jingle bell on the cuff's front (the hook side)
    bpy.context.view_layer.update()
    Vc = [cuff.matrix_world @ v.co for v in cuff.data.vertices]; TC = BVHTree.FromPolygons(Vc, [tuple(p.vertices) for p in cuff.data.polygons])
    hx, hz = W2(float(E('ST7_HOLLYX', '-0.070')), float(E('ST7_HOLLYZ', '-0.052')))
    r = TC.ray_cast(Vector((hx, y - 0.6, hz)), Vector((0, 1, 0))); yf = (r[0].y if r[0] is not None else y - 0.06) - 0.014     # on the fur
    deco = []
    def leaf(name, ang, L, Wl, tilt):
        n = 13; pts = []
        for i in range(n + 1):                                               # spiny outline: 4 spines a side
            u = i / n; wdt = Wl / 2 * math.sin(math.pi * u) ** 0.8
            spike = 1.0 + (0.30 if (i % 3 == 1) else -0.05)
            pts.append((u * L, wdt * spike))
        outline = pts + [(u, -w) for u, w in reversed(pts[1:-1])]
        bm = bmesh.new(); vs = [bm.verts.new((u, w, 0.0)) for u, w in outline]; f = bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=[f])
        for _ in range(2): bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
        ca, sa = math.cos(rad(ang)), math.sin(rad(ang))
        for v in bm.verts:                                                   # into the world: along the leaf at angle ang in the wall plane, folded along the midrib toward the lens (-y), the tip lifting
            u, w = v.co.x, v.co.y; fold = 0.004 * abs(w) / (Wl / 2) + 0.007 * (u / L) ** 2
            v.co = Vector((hx + u * ca - w * sa, yf - fold - 0.002, hz + u * sa + w * ca))
        me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(M['leaf'])
        so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.0012
        for p_ in me.polygons: p_.use_smooth = True
        return o
    for i, (ang, L) in enumerate(((200, 0.060), (340, 0.058), (105, 0.048))):
        deco.append(leaf(f'STOCKHOLLY_{tag}_{i}', ang if toe_sg > 0 else 180 - ang, L, 0.026, 8))
    for i, (dx, dz) in enumerate(((0.0, 0.006), (0.011, -0.002), (-0.010, -0.003))):
        deco.append(wb.sph(f'STOCKBERRY_{tag}_{i}', 0.0085, (hx + dx, yf - 0.006, hz + dz), M['berry'], seg=24))
    bx_, bz_ = hx + toe_sg * 0.004, hz - 0.030
    deco.append(wb.sph(f'STOCKBELL_{tag}', 0.0145, (bx_, yf - 0.010, bz_), M['brass'], seg=32))
    deco.append(wb.box(f'STOCKBELLSLOT_{tag}', (0.0175, 0.0060, 0.0030), (bx_, yf - 0.0215, bz_ - 0.004), M['slot'], 0.0008))
    deco.append(wb.torus(f'STOCKBELLRING_{tag}', 0.0042, 0.0012, (bx_, yf - 0.010, bz_ + 0.0160), M['brass'], rot=(rad(90), 0, 0)))
    deco = [to_mesh(o) if o.modifiers else o for o in deco]
    for o in [lt, cuff, pile, hook, st] + deco: o.parent = body; o.matrix_parent_inverse = body.matrix_world.inverted()
    STOCK_FACTS[tag] = dict(leg_x=[round(cx - h, 3), round(cx + h, 3)], words=facts, holly=[round(hx, 3), round(yf, 3), round(hz, 3)])
    log('stocking7', tag, STOCK_FACTS[tag]); return body, lt, cuff


def append_her2(tag):
    path = os.path.join(FILM, 'cast_work/alter/her_A.blend') if tag == 'A' else os.path.join(FILM, 'alter_work7', f'her_{tag}.blend')      # (v2) read where they lie: a copy loses the skin textures      # alter_work2: B from here      # 'me' is the cast session's file, read where it lies (a copy loses its textures)
    with D.libraries.load(path, link=False) as (src_, dst): dst.collections = [c for c in src_.collections if c == 'HER_' + tag]
    c = dst.collections[0]; sc.collection.children.link(c); log('appended', c.name, len(c.all_objects), 'objects'); return c


def pt_box(cam, pts, pad=0):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    uv = [w2c(sc, cam, Vector(p)) for p in pts]; Wd, Hh = RES
    return [int(round(min(v.x for v in uv) * Wd - pad)), int(round((1 - max(v.y for v in uv)) * Hh - pad)), int(round(max(v.x for v in uv) * Wd + pad)), int(round((1 - min(v.y for v in uv)) * Hh + pad))]


def obj_pts(o):
    return [o.matrix_world @ Vector(c) for c in o.bound_box]


# ---------------------------------------------------------------- build
build_set()
import alter_room as AR
AR.dress(G)
sME = stocking3d('ME', -STOCK_X, -1, ['ME']); sALSO = stocking3d('ALSO', STOCK_X, 1, ['ALSO', 'ME'])
for (b_, _lt, _cf), cx_, tsg, yaw_, roll_ in ((sME, -STOCK_X, -1, 13.0, 3.0), (sALSO, STOCK_X, 1, 13.0, 3.5)):
    piv = Vector((cx_ - tsg * 0.138, 0.438, 0.918)); Rm = Matrix.Rotation(rad(-tsg * yaw_), 4, 'Z') @ Matrix.Rotation(rad(-tsg * roll_), 4, 'Y')
    b_.matrix_world = Matrix.Translation(piv) @ Rm @ Matrix.Translation(-piv) @ b_.matrix_world
bpy.context.view_layer.update()
garland(); wl_ = wall_lights(); wl_.location.z += float(E('ALTER_WL', '0.50'))      # the string lights hang above the frame: the wall over their heads stays clear for the lettering
cA = append_her2('A'); cB = append_her2(VAR)
if E('ALTER_MEBLACK', '1') == '1':                                         # alter_work2: "me"'s sweater read grey in this light (black on the bench plates): less sheen on the knit and its fuzz
    for mn, sw in (('HER_sweater_knit', float(E('ALTER_KNIT_SHEEN', '0.04'))), ('CW_fibre_black', float(E('ALTER_FUZZ_SHEEN', '0.05')))):
        m_ = D.materials.get(mn)
        if not m_: continue
        for nd in m_.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                nd.inputs['Sheen Weight'].default_value = sw
                try: nd.inputs['Specular IOR Level'].default_value = min(nd.inputs['Specular IOR Level'].default_value, 0.30)
                except Exception: pass
                if mn == 'CW_fibre_black': nd.inputs['Base Color'].default_value = (0.0040, 0.0040, 0.0048, 1)
        log('me sweater black:', mn, 'sheen', sw)
F = {t: json.load(open(os.path.join(HERE, f'her_{t}.json'))) for t in ('A', VAR)}
AR.after_cast(G, cA, cB)


def deformed_cos(o):
    """the object's posed vertex positions (armature + shape keys) at base topology: subdivision switched off while evaluating (Opus 14:50: the brow trim was
    skipped in t3 because the evaluated mesh was subdivided)"""
    off = [m for m in o.modifiers if m.type not in ('ARMATURE',) and m.show_viewport]
    for m in off: m.show_viewport = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
    cos = [v.co.copy() for v in me.vertices]; n = len(cos); ev.to_mesh_clear()
    for m in off: m.show_viewport = True
    bpy.context.view_layer.update()
    if n != len(o.data.vertices): raise RuntimeError(f'deformed_cos {o.name}: {n} != {len(o.data.vertices)}')
    return cos


def fix_sleeves(c):
    """Opus 14:50: with her arms folded, the lower forearm's skin came out through the jacket sleeve (collide FAIL body x HER_robe 3.2 cm). Forearm faces of
    the body that lie OUTSIDE the jacket surface and within ALTER_SLEEVE_D of it are deleted, so the sleeve shows there, as a jacket worn to the wrist would."""
    import bmesh
    from mathutils.bvhtree import BVHTree
    body = next((o for o in c.all_objects if o.type == 'MESH' and 'rain_body' in o.name), None)
    robe = next((o for o in c.all_objects if o.type == 'MESH' and o.name.startswith('HER_robe') and 'knot' not in o.name and 'tail' not in o.name), None)
    if not body or not robe: log('sleeve fix: no body/robe', body, robe); return
    dg = bpy.context.evaluated_depsgraph_get(); rev = robe.evaluated_get(dg); rme = rev.to_mesh(); rme.transform(robe.matrix_world)
    bvh = BVHTree.FromPolygons([v.co.copy() for v in rme.vertices], [tuple(p.vertices) for p in rme.polygons]); rev.to_mesh_clear()
    cos = deformed_cos(body); mw = body.matrix_world; D_ = float(E('ALTER_SLEEVE_D', '0.045'))
    gi = {g.index for g in body.vertex_groups if 'Forearm' in g.name or 'forearm' in g.name}
    hand = {g.index for g in body.vertex_groups if 'Hand' in g.name or 'Palm' in g.name or 'Finger' in g.name or 'Thumb' in g.name}
    bad = set()
    for v in body.data.vertices:
        wf = sum(g.weight for g in v.groups if g.group in gi); wh = sum(g.weight for g in v.groups if g.group in hand)
        if wf < 0.5 or wh > 0.05: continue
        p = mw @ cos[v.index]; loc, nrm, _, d = bvh.find_nearest(p)
        if loc is None or d > D_: continue
        # outside = the jacket lies inward of the skin (toward the arm's axis) and nothing covers it outward
        nn = (mw.to_3x3() @ v.normal).normalized()
        inn = bvh.ray_cast(p, -nn, D_); out = bvh.ray_cast(p + nn * 0.001, nn, 0.03)
        if inn[0] is not None and out[0] is None: bad.add(v.index)
    if not bad: log('sleeve fix: nothing outside'); return
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    fs = [f for f in bm.faces if sum(v.index in bad for v in f.verts) >= 2]
    bmesh.ops.delete(bm, geom=fs, context='FACES_ONLY'); bm.to_mesh(body.data); bm.free(); body.data.update()
    log('sleeve fix', body.name, robe.name, 'verts outside', len(bad), 'faces deleted', len(fs))


def paint_sleeves(c):
    """Opus 14:56: with her arms folded, the lower arm's jacket sleeve ends mid-forearm and bare skin shows to the wrist. Forearm faces of the body (forearm weight
    > ALTER_PAINT_W, no hand weight) take the jacket's own leather: a fitted sleeve to the wrist. Geometry untouched."""
    body = next((o for o in c.all_objects if o.type == 'MESH' and 'rain_body' in o.name), None)
    robe = next((o for o in c.all_objects if o.type == 'MESH' and o.name.startswith('HER_robe') and 'collar' not in o.name), None)
    if not body or not robe or not robe.data.materials: log('sleeve paint: no body/robe'); return
    lea = robe.data.materials[0]; W_ = float(E('ALTER_PAINT_W', '0.3'))
    gi = {g.index for g in body.vertex_groups if 'forearm' in g.name.lower()}
    hand = {g.index for g in body.vertex_groups if any(k in g.name.lower() for k in ('hand', 'palm', 'finger', 'thumb', 'index', 'middle', 'ring', 'pinky'))}
    ok = set()
    for v in body.data.vertices:
        wf = sum(g.weight for g in v.groups if g.group in gi); wh = sum(g.weight for g in v.groups if g.group in hand)
        if wf > W_ and wf > 2.0 * wh: ok.add(v.index)
    body.data.materials.append(lea); ix = len(body.data.materials) - 1; n = 0
    for p in body.data.polygons:
        if all(v in ok for v in p.vertices): p.material_index = ix; n += 1
    log('sleeve paint', body.name, lea.name, 'faces', n, 'groups', [g.name for g in body.vertex_groups if g.index in gi])


def fix_alter(c, facts):
    """Opus pass (14:40): (1) her brows' outer tips came out through the sides of the wig (two dark ticks on the pink): faces of the brow mesh farther than
    ALTER_BROWCUT from her face's centre line, along the eyes' axis, get a transparent material (topology and shape keys untouched).
    (2) the wig read as a glossy helmet and the lilac tips did not show: the shell under the strands goes rougher and darker (the strands carry the sheen band),
    the strands' tips go clearly lilac."""
    import bmesh
    eL, eR = Vector(facts['eyes'][0]), Vector(facts['eyes'][1]); ctr = (eL + eR) / 2; side = (eL - eR).normalized(); cut = float(E('ALTER_BROWCUT', '0.058'))
    dg = bpy.context.evaluated_depsgraph_get()
    for o in c.all_objects:
        if o.type != 'MESH' or 'eyebrows' not in o.name: continue
        cos = deformed_cos(o); mw = o.matrix_world
        cen = [sum((cos[v] for v in p.vertices), Vector()) / len(p.vertices) for p in o.data.polygons]
        far = [abs((mw @ c_ - ctr).dot(side)) > cut for c_ in cen]; ss = sorted(abs((mw @ c_ - ctr).dot(side)) for c_ in cen)
        if len(far) != len(o.data.polygons): log('brow trim: polygon count differs, skipped'); continue
        tm = D.materials.new('ALT_brow_hidden'); tm.use_nodes = True; nt_ = tm.node_tree
        for x in list(nt_.nodes): nt_.nodes.remove(x)
        oo = nt_.nodes.new('ShaderNodeOutputMaterial'); tb = nt_.nodes.new('ShaderNodeBsdfTransparent'); nt_.links.new(tb.outputs[0], oo.inputs['Surface'])
        o.data.materials.append(tm); ix = len(o.data.materials) - 1
        for p, f_ in zip(o.data.polygons, far):
            if f_: p.material_index = ix
        log('brow trim', o.name, 'faces hidden', sum(far), 'of', len(far), 'side dist range', round(ss[0], 4), round(ss[-1], 4), 'cut', cut)
    if E('ALTER_WIGV2', '1') == '1':
        LILAC = (0.50, 0.26, 0.92)
        m = D.materials.get('ALTER_wig_hair')
        if m:
            rp = next(n for n in m.node_tree.nodes if n.type == 'VALTORGB'); rp.color_ramp.elements[0].position = 0.55; rp.color_ramp.elements[1].position = 1.0; rp.color_ramp.elements[1].color = (*LILAC, 1)
        s = D.materials.get('ALTER_wig_shell')
        if s:
            b = next(n for n in s.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = 0.55
            for k, v in (('Coat Weight', 0.0), ('Sheen Weight', 0.1), ('Anisotropic', 0.5)):
                try: b.inputs[k].default_value = v
                except Exception: pass
            rp = next(n for n in s.node_tree.nodes if n.type == 'VALTORGB'); rp.color_ramp.elements[0].position = 0.55; rp.color_ramp.elements[1].position = 1.0; rp.color_ramp.elements[1].color = (LILAC[0] * .30, LILAC[1] * .30, LILAC[2] * .30, 1)
        log('wig v2 materials', bool(m), bool(s))
    if E('ALTER_HOTPINK', '0') == '1':                                     # alter_work3 (her 17:42 note: "the hair needs to be more vibrant"): saturated hot candy pink, strong sheen
        HOT = tuple(float(v) for v in E('ALTER_PINK', '1.0,0.016,0.30').split(',')); TIP = (HOT[0] * .90, HOT[1] * .8, HOT[2] * .95)
        m = D.materials.get('ALTER_wig_hair')
        if m:
            rp = next(n for n in m.node_tree.nodes if n.type == 'VALTORGB'); rp.color_ramp.elements[0].color = (*HOT, 1); rp.color_ramp.elements[1].color = (*TIP, 1)
            h = next(n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfHairPrincipled')
            for k, v in (('Roughness', 0.055), ('Radial Roughness', 0.16), ('Coat', 0.65), ('Random Color', 0.22), ('Random Roughness', 0.30)):
                try: h.inputs[k].default_value = v
                except Exception: pass
        s = D.materials.get('ALTER_wig_shell')
        if s:
            b = next(n for n in s.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = 0.30
            for k, v in (('Coat Weight', 0.35), ('Coat Roughness', 0.10), ('Anisotropic', 0.85)):
                try: b.inputs[k].default_value = v
                except Exception: pass
            rp = next(n for n in s.node_tree.nodes if n.type == 'VALTORGB'); rp.color_ramp.elements[0].color = (HOT[0] * .42, HOT[1] * .42, HOT[2] * .42, 1); rp.color_ramp.elements[1].color = (TIP[0] * .38, TIP[1] * .38, TIP[2] * .38, 1)
        log('wig hot pink', HOT)
        if E('ALTER_SOFT', '0') == '1':                                    # alter_work6 (her 19:43 note: "light on top of her head"): no white crown, a soft sheen band
            if m:
                for k, v in (('Roughness', 0.16), ('Radial Roughness', 0.35), ('Coat', 0.15)):
                    try: h.inputs[k].default_value = v
                    except Exception: pass
            if s:
                b.inputs['Roughness'].default_value = 0.45
                for k, v in (('Coat Weight', 0.06), ('Coat Roughness', 0.30), ('Specular IOR Level', 0.35)):
                    try: b.inputs[k].default_value = v
                    except Exception: pass
            log('wig soft sheen')


if E('ALTER_GLOSS', '1') == '1':                                           # alter_work2 (the brief: glossy lips): the alter ego's lip mask goes glossy and a deeper rose; "me" is untouched
    seen = set()
    for o in cB.all_objects:
        if o.type != 'MESH': continue
        for m_ in o.data.materials:
            if not m_ or not m_.name.startswith('MAT-rain.body') or m_.name in seen: continue
            seen.add(m_.name); nn = 0
            for nd in m_.node_tree.nodes:
                if nd.bl_idname == 'ShaderNodeMix' and nd.data_type == 'FLOAT' and abs(nd.inputs[3].default_value - 0.46) < 1e-3: nd.inputs[3].default_value = float(E('ALTER_LIPROUGH', '0.14')); nn += 1
                if nd.bl_idname == 'ShaderNodeHueSaturation' and abs(nd.inputs['Saturation'].default_value - 0.60) < 1e-3: nd.inputs['Saturation'].default_value = 0.85; nd.inputs['Value'].default_value = 1.10; nn += 1
            log('alter lips gloss:', m_.name, 'nodes changed', nn)
try: fix_alter(cB, F[VAR])
except Exception: traceback.print_exc()
if E('ALTER_GLAM', '0') == '1':                                            # alter_work4 (her 18:32 note): lashes, makeup, satin boots, less plastic wig
    try:
        sys.path.insert(0, HERE); import glam; glam.run(cB, F[VAR], log, E)
    except Exception: traceback.print_exc()
if E('ALTER_SLEEVEPAINT', '1') == '1':
    try: paint_sleeves(cB)
    except Exception: traceback.print_exc()
if E('ALTER_SLEEVEFIX', '0') == '1':
    try: fix_sleeves(cB)
    except Exception: traceback.print_exc()
cl = [float(v) for v in E('ALTER_CAM', '0,-4.3,1.30').split(',')]; ca = [float(v) for v in E('ALTER_AIM', '0,0,1.08').split(',')]
cd = D.cameras.new('ALTER_cam'); cam = D.objects.new('ALTER_cam', cd); sc.collection.objects.link(cam); cam.location = cl; wb.look_at(cam, ca)
cd.lens = float(E('ALTER_LENS', '60')); cd.sensor_width = 36; cd.clip_start = 0.02; cd.clip_end = 100; cd.dof.use_dof = True; cd.dof.aperture_fstop = float(E('ALTER_FSTOP', '5.6'))
cd.dof.focus_distance = abs(cl[1]) - 0.05
try: cd.dof.aperture_blades = 0
except Exception: pass
sc.camera = cam; bpy.context.view_layer.update()


def trim_lashes(coll, cam):
    """alter_work6 (her 19:43 note: "her eyelashes go over her hair"): no lash may be drawn over the wig. For every lash point, look along the camera ray
    behind it: if the first surface there is the wig (not her face), the lash reads on top of the hair, so that curve is shortened (scaled toward its root)
    until every point lies over her face. Lashes the fringe covers stay hidden behind it by ordinary occlusion."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    def bvh(objs):
        V, Fc = [], []
        for o in objs:
            ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world; n0 = len(V)
            V += [mw @ v.co for v in me.vertices]; Fc += [tuple(n0 + i for i in p.vertices) for p in me.polygons]; ev.to_mesh_clear()
        return BVHTree.FromPolygons(V, Fc) if Fc else None
    meshes = [o for o in coll.all_objects if o.type == 'MESH' and o.visible_get()]
    wig = [o for o in meshes if any(m and 'wig' in m.name.lower() for m in o.data.materials) and (E('ALTER_LASHSCALP', '0') == '1' or 'scalp' not in o.name.lower())]
    face = [o for o in meshes if o not in wig and ('head' in o.name.lower() or 'body' in o.name.lower() or 'eye' in o.name.lower())]
    Tw, Tf = bvh(wig), bvh(face); C = cam.matrix_world.translation
    log('lash trim: wig', [o.name for o in wig], 'face', [o.name for o in face])
    if Tw is None: return
    Ts = bvh([o for o in face if 'brow' not in o.name.lower() and 'lash' not in o.name.lower()])
    def strict_bad(p):
        # alter_work7 (fix6, "her eyelashes go over her hair"): a lash/brow point may show only where her face or eye is the first surface behind it
        # (as the camera sees it); hidden by the wig in front = fine; over the wig, or over nothing (past her silhouette) = bad
        d = (p - C).normalized(); q = p + d * 0.0004
        dist = (p - C).length; fr = Tw.ray_cast(p - d * 0.0004, -d, dist - 0.01)
        if fr[0] is not None: return False
        hw = Tw.ray_cast(q, d, 0.5); hf = Ts.ray_cast(q, d, 0.5) if Ts else (None, None, None, None)
        if hf[0] is None or hf[3] > float(E('ALTER_FACENEAR', '0.05')): return True
        if abs(hf[1].normalized().dot(d)) < float(E('ALTER_GRAZE', '0')): return True      # the side of her face (the strands hang there, not in this BVH)
        return hw[0] is not None and hw[3] < hf[3]
    if E('ALTER_STRICT', '0') == '1':
        import bmesh
        for o in [o for o in coll.all_objects if o.type == 'MESH' and ('eyebrows' in o.name or 'eyelashes' in o.name)]:
            cos = deformed_cos(o); mw = o.matrix_world
            hid = {i for i, m in enumerate(o.data.materials) if m and m.name.startswith('ALT_brow_hidden')}
            badv = {v.index for v in o.data.vertices if strict_bad(mw @ cos[v.index])}
            kill = [p.index for p in o.data.polygons if p.material_index in hid or any(v in badv for v in p.vertices)]
            bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); ks = set(kill)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in ks], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update()
            log('brow strict trim', o.name, 'bad verts', len(badv), 'faces deleted', len(kill), 'faces left', len(o.data.polygons))
    def bad(p):
        if E('ALTER_STRICT', '0') == '1': return strict_bad(p)
        d = (p - C).normalized(); q = p + d * 0.0004
        hw = Tw.ray_cast(q, d, 0.5); hf = Tf.ray_cast(q, d, 0.5) if Tf else (None, None, None, None)
        return hw[0] is not None and hw[3] < float(E('ALTER_LASHNEAR', '0.035')) and (hf[0] is None or hw[3] < hf[3])
    for o in [o for o in coll.all_objects if o.type == 'CURVES' and 'lash' in o.name.lower()]:
        cv = o.data; M = o.matrix_world; Mi = M.inverted(); nfix = 0; ncut = 0
        P = [M @ Vector(p.position) for p in cv.points]
        ev = o.evaluated_get(dg); Me = ev.matrix_world; Pe = [Me @ Vector(p.position) for p in ev.data.points] if len(ev.data.points) == len(P) else P      # where they render (deformed)
        log('lash trim', o.name, 'modifiers', [m.type for m in o.modifiers], 'eval shift m', round(max((a_ - b_).length for a_, b_ in zip(P, Pe)), 4))
        for c in cv.curves:
            a, n = c.first_point_index, c.points_length; r = P[a]; seg = [P[a + i] - r for i in range(n)]; re_ = Pe[a]; sege = [Pe[a + i] - re_ for i in range(n)]
            def ok(s): return not any(bad(re_ + v * s) for v in sege)
            if ok(1.0): continue
            if E('ALTER_LASHDBG', '0') == '1':
                for v in (sege[0], sege[-1]):
                    pp = re_ + v; d = (pp - C).normalized(); q = pp + d * 0.0004; hw = Tw.ray_cast(q, d, 0.5); hf = Tf.ray_cast(q, d, 0.5)
                    log('  dbg', [round(x, 4) for x in pp], 'wig', None if hw[0] is None else round(hw[3], 4), 'face', None if hf[0] is None else round(hf[3], 4))
            lo, hi = 0.0, 1.0
            for _ in range(7):
                m_ = (lo + hi) / 2
                if ok(m_): lo = m_
                else: hi = m_
            s = lo * float(E('ALTER_LASHMARGIN', '0.85')); nfix += 1; ncut += (s < 0.2)
            for i in range(n): cv.points[a + i].position = tuple(Mi @ (r + seg[i] * max(s, 0.02)))
        log('lash trim', o.name, 'curves', len(cv.curves), 'shortened', nfix, 'nearly removed', ncut)


if E('ALTER_LASHTRIM', '0') == '1':
    try: trim_lashes(cB, cam)
    except Exception: traceback.print_exc()

# light: a warm key from the room's fairy lights and fire, a cool blue-hour fill from the window side, a top light for the wig's sheen band, an eye light
if E('ALTER_SOFT', '0') != '1':
    wb.light('AL_key', 'AREA', (-1.9, -2.6, 2.25), 215, (1.0, 0.90, 0.78), 2.2, aim=(0, -0.1, 1.05))
    sh_ = wb.light('AL_sheen', 'AREA', (0.36, -1.7, 2.95), 520, (1.0, 0.96, 0.94), 0.30, aim=(0.31, 0, 1.36)); sh_.visible_diffuse = False      # the wig's sheen band (and a glint on the hats and the leather)
    wb.light('AL_fill', 'AREA', (2.5, -2.2, 1.35), 70, (0.50, 0.66, 1.0), 2.8, aim=(0, 0, 1.05))
    wb.light('AL_hair', 'AREA', (0.25, 0.35, 2.55), 150, (1.0, 0.90, 0.82), 0.9, aim=(0.2, -0.05, 1.3))
    lo_ = wb.light('AL_low', 'AREA', (0.0, -2.0, 0.35), 40, (1.0, 0.80, 0.62), 2.0, aim=(0, 0, 0.5)); lo_.visible_glossy = False      # alter_work2: full figure now shows the floor; no hotspot of this light on it                 # the floor's bounce: the boots and jeans are black, they need a little light to read
    ey = wb.light('AL_eye', 'AREA', (cl[0] - 0.25, cl[1] + 0.3, cl[2] + 0.35), 22, (1.0, 0.97, 0.92), 0.35, aim=(0, 0, 1.28)); ey.visible_diffuse = False
else:                                                                       # alter_work6 (her 19:43 note: "lighting is horrible ... washed out. It needs to be diffused"): a cosy living room at night
    KEY = float(E('ALTER_KEYW', '600'))
    wb.light('AL_key', 'AREA', (-2.2, -3.0, 2.0), KEY, (1.0, 0.86, 0.70), 4.0, aim=(0, 0, 1.0))                     # one big warm softbox, front-left
    wb.light('AL_fill', 'AREA', (2.6, -2.6, 1.5), KEY * float(E('ALTER_FILLK', '0.33')), (1.0, 0.92, 0.84), 3.5, aim=(0, 0, 1.0))   # gentle fill from the right
    rim = wb.light('AL_rim', 'AREA', (-1.2, 0.2, 2.1), float(E('ALTER_RIMW', '25')), (1.0, 0.82, 0.62), 2.5, aim=(0.3, 0, 1.25)); rim.data.visible_glossy if hasattr(rim.data, 'visible_glossy') else None
    lo_ = wb.light('AL_low', 'AREA', (0.0, -2.0, 0.35), 25, (1.0, 0.78, 0.58), 2.5, aim=(0, 0, 0.5)); lo_.visible_glossy = False
    f2 = D.objects.get('AL_fire2')
    if f2: f2.visible_glossy = False                                         # the small strong fire point light: no hot spot on the parquet
    ey = wb.light('AL_eye', 'AREA', (cl[0] - 0.25, cl[1] + 0.3, cl[2] + 0.35), 12, (1.0, 0.97, 0.92), 0.35, aim=(0, 0, 1.28)); ey.visible_diffuse = False
w = D.worlds.new('AL_world'); w.use_nodes = True; nt = w.node_tree; bg = nt.nodes.get('Background')
hdr = os.path.join(PH, 'hdris', 'christmas_photo_studio_04_4k.hdr')
if os.path.exists(hdr):
    en = nt.nodes.new('ShaderNodeTexEnvironment'); en.image = D.images.load(hdr); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value = (0, 0, rad(90)); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], en.inputs['Vector']); nt.links.new(en.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 0.06; sc.world = w

sc.render.engine = 'CYCLES'; sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = PCT
cy = sc.cycles; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.012; cy.use_denoising = True
cy.max_bounces = 10; cy.diffuse_bounces = 4; cy.glossy_bounces = 6; cy.transmission_bounces = 8; cy.transparent_max_bounces = 16; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 4.0; cy.blur_glossy = 1.0      # sequins and tinsel: indirect clamped, glossy filtered, so they glint without fireflies
try: sc.cycles_curves.shape = 'THICK'; sc.cycles_curves.subdivisions = 3
except Exception: pass
if E('BN_CPU', '0') != '1':
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.refresh_devices() if hasattr(pr, 'refresh_devices') else pr.get_devices()
        pr.kernel_optimization_level = 'OFF'; pr.metalrt = 'OFF'                 # the studio's GPU-safe setting (hair hangs the Metal build otherwise)
        for d in pr.devices: d.use = (d.type == 'METAL')
        cy.device = 'GPU'
    except Exception as ex: log('no GPU', ex)
else: cy.device = 'CPU'
sc.view_settings.view_transform = 'AgX' if E('ALTER_SOFT', '0') == '1' else 'Filmic'
for look in (('AgX - Medium High Contrast', 'Medium High Contrast', 'None') if E('ALTER_SOFT', '0') == '1' else ('Medium Contrast', 'Filmic - Medium Contrast', 'None')):
    try: sc.view_settings.look = look; break
    except Exception: pass
sc.view_settings.exposure = float(E('ALTER_EXP', '0')); sc.render.film_transparent = False; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'

BX = {}
try:
    BX['me_face'] = pt_box(cam, F['A']['face_pts'], 6); BX['also_me_face'] = pt_box(cam, F[VAR]['face_pts'], 6)
    BX['me'] = pt_box(cam, [(x, y, z) for x in (F['A']['box'][0][0], F['A']['box'][1][0]) for y in (0.0,) for z in (F['A']['box'][0][2], F['A']['box'][1][2])])
    BX['also_me'] = pt_box(cam, [(x, y, z) for x in (F[VAR]['box'][0][0], F[VAR]['box'][1][0]) for y in (0.0,) for z in (F[VAR]['box'][0][2], F[VAR]['box'][1][2])])
    if 'gift_box' in F['A']: BX['present'] = pt_box(cam, F['A']['gift_box'])
    for tag, (b_, lt, cuff) in (('ME', sME), ('ALSO', sALSO)):
        BX[f'stocking_{tag}'] = pt_box(cam, obj_pts(b_) + obj_pts(cuff)); BX[f'stocking_{tag}_letters'] = pt_box(cam, obj_pts(lt))
    bow = [o for o in cA.all_objects if o.name.startswith('HER_bow_') and o.type == 'MESH']
    if bow: BX['me_bow'] = pt_box(cam, [p for o in bow for p in obj_pts(o)])
    # clear wall: above the garland, beside the heads, under the string lights
    BX['clear'] = [0, 0, 1920, pt_box(cam, [(0, 0.0, max(F['A']['box'][1][2], F[VAR]['box'][1][2]) + 0.03)])[1]]
    if 'dress' in F[VAR]: BX['dress_world_z'] = F[VAR]['dress']['world_z']
    if F[VAR].get('blueprint'): BX['blueprint_paper'] = pt_box(cam, F[VAR]['blueprint'])
    BX['clear_left'] = pt_box(cam, [(-1.46, WALL_Y, 1.235), (-0.62, WALL_Y, 1.475)]); BX['clear_right'] = pt_box(cam, [(0.62, WALL_Y, 1.235), (1.46, WALL_Y, 1.475)])
except Exception: traceback.print_exc()
BX.update(AR.boxes(G, cam))
info = dict(variant=VAR, cam=cl, aim=ca, lens=cd.lens, boxes=BX, stockings=STOCK_FACTS)
os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(info, open(OUT[:-4] + '.json', 'w'), indent=1); log('FACTS', json.dumps(info))
bd = E('ALTER_BORDER')                                                     # x0,y0,x1,y1 in pixels of the 1920x1080 frame (top-left origin): render only that window, at film size
if bd:
    x0, y0, x1, y1 = [float(v) for v in bd.split(',')]; sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x = x0 / 1920; sc.render.border_max_x = x1 / 1920; sc.render.border_min_y = 1 - y1 / 1080; sc.render.border_max_y = 1 - y0 / 1080
sc.render.filepath = OUT
if not DRY:
    t = time.time(); bpy.ops.render.render(write_still=True); log('wrote', OUT, f'{time.time() - t:.0f}s')
    AR.fire_loop(G, cam, OUT)
