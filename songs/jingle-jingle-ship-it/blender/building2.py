"""building2.py <lit|dark>: cast v2 plate, the Rate Limited building for Jingle Jingle Ship It, round 2 (her Dec 20 notes on the FINAL):
whites held (signs, clock, snow under ~235), an extravagant Christmas street (bare street trees wrapped in lights, a big decorated fir on the pavement,
fir garlands and wreaths on every shop front, wrapped lamp posts and clock post with bows, lit window displays, strings of lights across the street),
deeper soft snow, and her GT3 RS (Ultraviolet, yellow calipers) parked at the kerb in front, dusted with snow.
Builds on cast_work/building/building.py (imported, read only): same base scene, camera and boxes.
Run from the studio root:
  BL_W=3840 BL_SPP=64 BL_OUT=... tools/gpuq.sh aiwfc_v2_bld_lit /Applications/Blender.app/Contents/MacOS/Blender -b -P songs/all-i-want-for-christmas/cast_v2_work/building/building2.py -- lit
"""
import bpy, os, sys, math, json, time, random, importlib.util, traceback
import numpy as np
from mathutils import Vector, Matrix
FILM = os.environ.get('JJ_FILM', os.path.abspath('songs/all-i-want-for-christmas'))
sys.path.insert(0, os.path.join(FILM, 'cast_v2_work'))
import xmaslib as X
spec = importlib.util.spec_from_file_location('B0', os.path.join(FILM, 'cast_work/building/building.py')); B0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(B0)
D = bpy.data
K2 = dict(expo=0.40, neon=0.45, box=0.17, sky=1.7, tree_es=11.0, fir_es=12.0, lob=0.55, lamps=1.6, pool=420.0, moon=2.2, snowk=1.7, clock=0.15, look='AgX - Medium High Contrast', view='AgX', shopL=4.0, addr=0.35, sconce=0.5)
K2.update(json.loads(os.environ.get('BL_K2', '{}')))
B0.K.update(sky=K2['sky'], expo=K2['expo'], neon=K2['neon'], box=K2['box'], lamps=K2['lamps'], pool=K2['pool'], moon=K2['moon'])
log = B0.log

# deeper, rounder snow on every ledge (her "fluffier snow"): wrap the base slab builder
_slab = B0.slab
def slab_deep(acc, x0, x1, yf, yb, z, h, rng, over=0.035, droop=0.03, per_m=9):
    if yb > .30 or (h < .1 and yf < -.2): return _slab(acc, x0, x1, yf, yb, z, h, rng, over=over, droop=droop, per_m=per_m)      # the parapet cap and the lip at the sign's feet: as v1, so SHIP IT! stays clear
    k = K2['snowk']; return _slab(acc, x0, x1, yf, yb, z, h * k, rng, over=over * 1.5, droop=droop * 1.4, per_m=per_m + 3)
B0.slab = slab_deep
# the door wreath a little smaller and lower so ONE TERMINAL PLACE above the door reads
_wreath = B0.wreath
def wreath_door(c, R=0.50, r=0.115):
    c = Vector(c); return _wreath((c.x, c.y, c.z - .26), R=.34, r=.095)
B0.wreath = wreath_door


def fix_whites():
    """hold every white under clipping: the clock face, the address sign, the lobby sconces; the snow a touch less than paper-white"""
    n = 0
    clk = D.objects.get('ST_clockg')
    kids = list(clk.children_recursive) if clk else []
    for o in kids:
        if o.type == 'LIGHT': o.data.energy *= K2['clock']; n += 1
        if o.type == 'MESH':
            for m in o.data.materials:
                if m is None or not m.use_nodes: continue
                for nd in m.node_tree.nodes:
                    if nd.type == 'EMISSION': nd.inputs['Strength'].default_value *= K2['clock']; n += 1
                    if nd.type == 'BSDF_PRINCIPLED' and nd.inputs['Emission Strength'].default_value > 0: nd.inputs['Emission Strength'].default_value *= K2['clock']; n += 1
    for nm in ('ST_clk_glow',):
        o = D.objects.get(nm)
        if o: o.data.energy *= K2['clock']
    for nm, k in (('DW_lob_lamp', K2['lob']), ('DW_lob_wash', K2['lob']), ('L5_addr_lamp', K2['addr']), ('RLS_addr_light', K2['addr']), ('DW_sconceL0', K2['sconce']), ('DW_sconceL1', K2['sconce'])):
        o = D.objects.get(nm)
        if o: o.data.energy *= k
    for nm in ('RL7P2S_facem',):                                                     # the lit SHIP IT! box face: paper-white at any exposure, so its white comes down
        m = D.materials.get(nm)
        if m:
            for nd in m.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED':
                    bc = nd.inputs['Base Color']
                    if not bc.is_linked: c = bc.default_value; bc.default_value = (c[0] * .62, c[1] * .62, c[2] * .62, 1)
                    nd.inputs['Emission Strength'].default_value *= K2.get('face', .55)
                if nd.type == 'EMISSION': nd.inputs['Strength'].default_value *= K2.get('face', .55)
    s = D.materials.get('BLD_snow')
    if s:
        b = next(n_ for n_ in s.node_tree.nodes if n_.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (0.74, 0.78, 0.86, 1); b.inputs['Roughness'].default_value = .8
    log('whites held', n)


def car():
    """her GT3 RS (Rate Limited's own car at the kerb): Ultraviolet paint, yellow calipers, dusted with snow, no plate"""
    root = D.objects.get('TOYCAR'); objs = set(root.children_recursive) | {root} if root else set()
    c = D.collections.get('PORSCHE')
    if c: objs |= set(c.all_objects)
    n = 0
    for o in objs:
        nm = o.name
        if nm.startswith(B0.HIDE_PREFIX) or any(m and m.name.startswith('Plate') for m in getattr(o.data, 'materials', []) or []): continue
        B0.hide(o, False); n += 1
    for m in D.materials:
        if m.name.startswith('Paint1Mtl'):
            b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
            if b:
                if b.inputs['Base Color'].is_linked: m.node_tree.links.remove(b.inputs['Base Color'].links[0])
                b.inputs['Base Color'].default_value = (0.085, 0.022, 0.235, 1); b.inputs['Metallic'].default_value = .55; b.inputs['Roughness'].default_value = .30
                try: b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = .04
                except Exception: pass
            X.snowify(m, .55, .70, .95, col=(.74, .78, .86))
        if m.name.startswith('Caliper1Mtl'):
            b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
            if b:
                if b.inputs['Base Color'].is_linked: m.node_tree.links.remove(b.inputs['Base Color'].links[0])
                b.inputs['Base Color'].default_value = (0.95, 0.62, 0.0, 1); b.inputs['Roughness'].default_value = .35
    # a soft cap of snow on the roof, the bonnet and the engine lid (slabs following the car's top surface, sampled by ray casts)
    paint = [o for o in objs if o.type == 'MESH' and any(m and m.name.startswith('Paint1Mtl') for m in o.data.materials)]
    if paint:
        dg = bpy.context.evaluated_depsgraph_get(); A = X.Acc(); lo, hi = B0.bb(paint[0]); rng = random.Random(4)
        xs = np.linspace(lo.x + .25, hi.x - .25, 46); ys = np.linspace(lo.y + .20, hi.y - .20, 18); Z = np.full((len(xs), len(ys)), np.nan)
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                ok, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, Vector((x, y, hi.z + 1)), Vector((0, 0, -1)))
                if ok and ob in paint and nrm.z > .80: Z[i, j] = loc.z
        V = []; F = []; ids = {}
        for i in range(len(xs)):
            for j in range(len(ys)):
                if not np.isnan(Z[i, j]):
                    # thickness: thicker in the middle of each patch, a soft rounded edge
                    nb = sum(1 for di in (-2, -1, 0, 1, 2) for dj in (-2, -1, 0, 1, 2) if 0 <= i + di < len(xs) and 0 <= j + dj < len(ys) and not np.isnan(Z[i + di, j + dj]))
                    th = .022 * (nb / 25) ** 1.5 * (0.85 + 0.3 * rng.random())
                    ids[(i, j)] = len(V); V.append((xs[i], ys[j], Z[i, j] + th - .004))
        for (i, j), a in ids.items():
            if (i + 1, j) in ids and (i + 1, j + 1) in ids and (i, j + 1) in ids: F.append((a, ids[(i + 1, j)], ids[(i + 1, j + 1)], ids[(i, j + 1)]))
        if F: X.mesh('X2_car_snow', V, F, [B0.snow_mat()])
        log('car snow verts', len(V))
    log('car parts shown', n); return paint


def wrap_post(name, x, y, z0, z1, r, ribbon=True, bow_z=None, seed=3):
    """a post wrapped in a red-and-white ribbon spiral with warm bulbs, a bow near the top"""
    A = X.Acc(); P = []; n = int((z1 - z0) / .02)
    for i in range(n):
        z = z0 + (z1 - z0) * i / n; th = (z - z0) / .32 * 2 * math.pi; P.append((x + math.cos(th) * (r + .012), y + math.sin(th) * (r + .012), z))
    if ribbon: X.tube_into(A, P, .022, 6, 0, cap=False)
    o = A.make(name + '_ribbon', [X.pbr('X2_candy', (.62, .02, .03), rough=.35, sheen=.4, coat=.3)])
    Bp = []
    for i in range(int((z1 - z0) / .09)):
        z = z0 + (z1 - z0) * i / int((z1 - z0) / .09) + .045; th = (z - z0) / .32 * 2 * math.pi + math.pi; Bp.append((x + math.cos(th) * (r + .03), y + math.sin(th) * (r + .03), z))
    Bb = X.Acc(); X.spheres_into(Bb, Bp, .022, 1); Bb.make(name + '_bulbs', [X.bulb_mat('X2_bulb_post', (1.0, .64, .28), 30.0)])
    if bow_z: X.bow(name + '_bow', (x, y - r - .03, bow_z), 2.2, (0, -1, 0))
    return o


def street_trees(BF):
    C = BF['consts']; walk = C['WALK_Z']; curb = C['CURB_Y']; out = []
    spots = [(-24.0, 4.9, 1), (-17.6, 5.4, 2), (-9.4, 5.6, 3), (5.4, 5.5, 4), (15.6, 5.4, 5), (22.5, 4.9, 6)]
    bm = X.bulb_mat('X2_bulb_tree', (1.0, .60, .24), K2.get('tree_es', 34.0))
    nb = 0
    for i, (x, h, sd) in enumerate(spots):
        t, b, crown, n = X.lit_tree(f'X2_stree{i}', (x, curb + .65, walk + .04), h=h, seed=sd, bulb_mat_=bm); nb += n; out.append(t)
        # the tree's own glow on the snow and the facade
        L = D.lights.new(f'X2_stree{i}_L', 'POINT'); L.energy = K2.get('tree_L', 120.0); L.color = (1.0, .66, .35); L.shadow_soft_size = 1.5
        lo = D.objects.new(f'X2_stree{i}_L', L); X.coll().objects.link(lo); lo.location = crown; lo.visible_camera = False; lo.visible_glossy = False
        # a ring of snow round its foot (a tree pit)
    log('street trees', len(spots), 'bulbs', nb); return out


def big_tree(BF):
    C = BF['consts']; walk = C['WALK_Z']; curb = C['CURB_Y']
    x, y = 12.4, -2.0
    o = X.big_fir('X2_bigfir', (x, y, walk + .05), h=6.4, rbase=1.85, seed=9, snow=.55, n_orn=190, n_bulbs=520, bulb_es=K2.get('fir_es', 22.0))
    L = D.lights.new('X2_bigfir_L', 'POINT'); L.energy = 260; L.color = (1.0, .68, .38); L.shadow_soft_size = 1.2
    lo = D.objects.new('X2_bigfir_L', L); X.coll().objects.link(lo); lo.location = o['crown_c'] + Vector((0, -1.0, 0)); lo.visible_camera = False
    objs, placed = X.pile('X2_bigfir_gift', (x, y - .3, walk + .06), 2.3, 14, seed=4, hmax=.55, snow=.7, ring=True)
    log('big fir + presents', len(placed)); return o


def garlands(BF):
    C = BF['consts']; walk = C['WALK_Z']; z1 = walk + C['LOBBY'] + .26; mats = [X.bulb_mat('X2_bulb_warm', (1.0, .64, .28), 30.0), X.bulb_mat('X2_bulb_red', (1.0, .08, .05), 24.0), X.bulb_mat('X2_bulb_warm', (1.0, .64, .28), 30.0), X.bulb_mat('X2_bulb_grn', (.12, 1.0, .3), 12.0)]
    runs = [(-7.0, -2.75, z1 - .30, -.32), (2.75, 7.0, z1 - .30, -.32),               # the hero's shop front band, either side of the canopy
            (-18.6, -7.9, 4.05, -.40), (8.0, 17.1, 4.05, -.40)]                         # over the cafe and the laundromat
    k = 0
    for (xa, xb, z, y) in runs:
        n = max(2, int(round((xb - xa) / 1.55))); xs = np.linspace(xa, xb, n + 1)
        for i in range(n):
            P = X.catenary((xs[i], y, z), (xs[i + 1], y, z), .28, 14); X.garland(f'X2_garl{k}', P, density=70, k=1.15, bulb_mats=mats, seed=k); k += 1
    # garland framing the hero door's surround, and down the canopy's two posts
    log('garland swags', k)


def wreaths(BF):
    C = BF['consts']; walk = C['WALK_Z']; out = []
    spots = [(-4.22, .05, walk + 1.95, .40), (4.22, .05, walk + 1.95, .40), (-16.0, .12, walk + 1.85, .42), (-10.6, .12, walk + 1.85, .42), (10.2, .12, walk + 1.85, .42), (14.9, .12, walk + 1.85, .42)]
    for i, (x, y, z, R) in enumerate(spots): out += X.wreath(f'X2_wreath{i}', (x, y, z), R=R, r=.10, seed=20 + i)
    log('wreaths', len(spots))


def displays(BF):
    """lit window displays: warm rooms behind the shop glass, a little lit fir and a pile of presents in each window"""
    C = BF['consts']; walk = C['WALK_Z']
    for nm in ('DW_cafe_L', 'DW_laund_L'):
        o = D.objects.get(nm)
        if o: o.data.energy *= K2['shopL']; o.data.color = (1.0, .74, .48)
    spots = [(-4.22, .85, walk + .02, 'lob_l'), (4.22, .85, walk + .02, 'lob_r'), (-16.6, .95, .17, 'cafe_a'), (-10.0, .95, .17, 'cafe_b'), (10.6, .95, .17, 'laund_a'), (15.3, .95, .17, 'laund_b')]
    for i, (x, y, z, tag) in enumerate(spots):
        f = X.big_fir(f'X2_disp_{tag}', (x + .55, y + .25, z), h=1.55, rbase=.48, seed=40 + i, n_orn=34, n_bulbs=110, ribbon=False, bulb_es=18.0, k_orn=.9, tuft_k=.8)
        X.pile(f'X2_disp_{tag}_g', (x - .35, y, z), .6, 5, seed=50 + i, hmax=.32)
        L = D.lights.new(f'X2_disp_{tag}_L', 'AREA'); L.energy = 30; L.size = 1.2; L.color = (1.0, .72, .45)
        lo = D.objects.new(f'X2_disp_{tag}_L', L); X.coll().objects.link(lo); lo.location = (x, y + .3, z + 2.3); lo.visible_camera = False
    log('window displays', len(spots))


def across(BF):
    """strings of lights across the street: from the shop fronts out over the road to the near side (they leave the frame at its sides, under the title sky)"""
    C = BF['consts']; walk = C['WALK_Z']; mats = [X.bulb_mat('X2_bulb_warm', (1.0, .64, .28), 30.0), X.bulb_mat('X2_bulb_warm', (1.0, .64, .28), 30.0), X.bulb_mat('X2_bulb_red', (1.0, .08, .05), 24.0), X.bulb_mat('X2_bulb_warm', (1.0, .64, .28), 30.0), X.bulb_mat('X2_bulb_lil', (.62, .45, 1.0), 18.0), X.bulb_mat('X2_bulb_grn', (.12, 1.0, .3), 12.0)]
    wire = X.pbr('X2_wire', (.02, .025, .02), rough=.6); n = 0
    for (xa, za, xb, yb, zb, sag) in ((-7.2, 7.9, -22.0, -15.0, 7.6, .8), (7.2, 7.9, 22.0, -15.0, 7.6, .8), (-19.0, 7.0, -2.0, -15.5, 7.8, .7), (18.0, 7.0, 2.0, -15.5, 7.8, .7)):
        P = X.catenary((xa, -.45, za), (xb, yb, zb), sag, 80); A = X.Acc(); X.tube_into(A, P, .007, 5, 0, cap=False); A.make(f'X2_across{n}_wire', [wire])
        L = sum((P[i + 1] - P[i]).length for i in range(len(P) - 1)); nb = int(L / .36); Bp = []
        for k in range(1, nb):
            d = L * k / nb; acc = 0
            for i in range(len(P) - 1):
                s = (P[i + 1] - P[i]).length
                if acc + s >= d: Bp.append(tuple(P[i].lerp(P[i + 1], (d - acc) / s) - Vector((0, 0, .07)))); break
                acc += s
        Bb = X.Acc()
        for i, p in enumerate(Bp): X.spheres_into(Bb, [p], .042, 1, i % len(mats))
        Bb.make(f'X2_across{n}_bulbs', mats); n += 1
    log('strings across', n)


def posts(BF):
    C = BF['consts']; walk = C['WALK_Z']
    for nm, (x, y) in (('lamp0', (-13.6, -4.15)), ('lamp1', (9.2, -4.15))):
        wrap_post(f'X2_{nm}', x, y, walk + .25, walk + 3.55, .075, bow_z=walk + 3.35)
    g = D.objects.get('ST_clk_glow')                                                  # the panda clock's post stands under its glow light
    if g:
        x, y = g.matrix_world.translation.x, g.matrix_world.translation.y; wrap_post('X2_clock', x, y, walk + .25, walk + 3.1, .065, bow_z=walk + 3.05)
    log('posts wrapped')


def main():
    BF = json.load(open(os.path.join(B0.HERE, 'base_facts.json')))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B0.HERE, 'rl_night_base.blend')); sc = bpy.context.scene
    C = BF['consts']; B0.FACTS.update(WALK_Z=C['WALK_Z'], CURB_Y=C['CURB_Y'])
    B0.render_setup(sc); sc.view_settings.exposure = K2['expo']
    try: sc.view_settings.view_transform = K2['view']; sc.view_settings.look = K2['look']
    except Exception as ex: log('view', ex)
    B0.world(sc); cam = B0.camera(sc)
    rng = random.Random(12)
    B0.dress(sc, cam, BF, rng)
    fix_whites(); car(); street_trees(BF); big_tree(BF); garlands(BF); wreaths(BF); displays(BF); across(BF); posts(BF)
    # cool moonlight fill from above-left
    L = D.lights.new('X2_car_L', 'AREA'); L.energy = 160; L.size = 3.0; L.color = (1.0, .82, .62); lo = D.objects.new('X2_car_L', L); X.coll().objects.link(lo); lo.location = (-4.3, -8.5, 4.2)
    lo.rotation_euler = (Vector((-4.3, -5.9, .6)) - Vector(lo.location)).to_track_quat('-Z', 'Y').to_euler(); lo.visible_camera = False
    mo = D.objects.get('ST_moon')
    if mo: mo.data.color = (.62, .72, 1.0)
    z1 = C['WALK_Z'] + C['LOBBY'] + .26; M = dict(windows={})
    n = 0
    for j in B0.K['rows']:
        for i in B0.K['cols']:
            n += 1; x = -C['BW'] / 2 + C['SIDE'] + (i + .5) * C['PITCH']; zs = z1 + j * C['FLOOR'] + C['WIN_Z']
            M['windows'][n] = dict(box=B0.box_px(sc, cam, [(x - C['WIN_W'] / 2, .22, zs), (x + C['WIN_W'] / 2, .22, zs + C['WIN_H'])]), floor_from_bottom=j + 1, bay_from_left=i + 1)
    M['facade'] = B0.box_px(sc, cam, [(-C['BW'] / 2, 0, C['WALK_Z']), (C['BW'] / 2, 0, z1 + C['ROWS'] * C['FLOOR'] + .95)])
    car_objs = [o for o in D.objects if o.name.startswith('Object_') and not o.hide_render]
    pts = []
    for o in car_objs:
        lo, hi = B0.bb(o); pts += [lo, hi]
    if pts: M['car'] = B0.box_px(sc, cam, [Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), min(p.y for p in pts), max(p.z for p in pts)))])
    M['big_fir'] = B0.box_px(sc, cam, [(12.4 - 1.9, -2.0 - 1.9, C['WALK_Z']), (12.4 + 1.9, -2.0 - 1.9, C['WALK_Z'] + 6.4)])
    M.update(B0.FACTS.get('boxes', {})); B0.FACTS['manifest'] = M
    OUT = B0.OUT; os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(B0.FACTS, open(OUT[:-4] + '.json', 'w'), indent=1, default=str); log('FACTS', json.dumps(M, default=str))
    sc.render.filepath = OUT
    if os.environ.get('BL_SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['BL_SAVE'], copy=True, compress=True)
    if B0.DRY: log('DRY: no render'); return
    t = time.time(); bpy.ops.render.render(write_still=True); log('wrote', OUT, f'{time.time() - t:.0f}s')


try: main()
except Exception:
    traceback.print_exc(); sys.exit(3)
