"""bench3.py <wide|santa|present>: cast v2 bench plates (her Dec 20 notes: "Fluffier snow maybe cityscape background"; her Santa-hat earrings).
Runs cast_work/bench/bench2.py unchanged (read as text), with castlib patched before it runs:
  - snowfall: fewer, bigger, softer flakes spread in depth (the near ones big and out of focus), not specks;
  - bench_snow: deeper, rounder snow on the seat ends, the back rail and the drifts;
  - plaza: the far fir line and the cool far dots are replaced by a lit city skyline (the LWICD city: blocks of lit windows, one tall tower with its
    windows lit in a column) far behind the plaza, under the title sky;
  - her: the Santa-hat earrings (cast_v2_work/earrings.py) hung on her after she is built.
Run from the studio root: BN_K='{"cooper":1,"hand_z":0.004}' BN_OUT=... tools/gpuq.sh aiwfc_v2_bench_<mode> Blender -b -P cast_v2_work/bench/bench3.py -- <mode>"""
import bpy, os, sys, math, random, traceback
import numpy as np
from mathutils import Vector, Matrix
FILM = os.environ.get('JJ_FILM', os.path.abspath('songs/all-i-want-for-christmas'))
sys.path.insert(0, os.path.join(FILM, 'cast_work')); sys.path.insert(0, os.path.join(FILM, 'cast_v2_work'))
import castlib as C
import xmaslib as X, earrings as ER
D = bpy.data
log = C.log

# ---- softer, bigger snowfall with depth
def snowfall(sc, cam, faces):
    rng = random.Random(21); P = []; R = []; cl = Vector(cam.location)
    from bpy_extras.object_utils import world_to_camera_view as w2c
    tries = 0; n = int(os.environ.get('BV_FLAKES', '380'))
    while len(P) < n and tries < 40000:
        tries += 1; y = cl.y + 1.2 + (rng.random() ** 1.6) * (26.0 - cl.y); p = Vector((rng.uniform(-9, 9), y, rng.uniform(0.05, 5.5))); v = w2c(sc, cam, p)
        if not (-.05 < v.x < 1.05 and -.05 < v.y < 1.05): continue
        if v.y > .62 and rng.random() < .80: continue
        ok = True
        for (fx, fy, fr, fd) in faces:
            if v.z < fd + .25 and math.hypot((v.x - fx) * 1920, (v.y - fy) * 1080) < fr * 1.15: ok = False
        if not ok: continue
        d = (p - cl).length; P.append(tuple(p)); R.append(rng.uniform(.009, .016) * (0.8 + d / 14.0))
    m = D.materials.new('BN_flake2'); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (.88, .91, .98, 1); b.inputs['Roughness'].default_value = .8
    try: b.inputs['Subsurface Weight'].default_value = .5; b.inputs['Transmission Weight'].default_value = .25
    except Exception: pass
    b.inputs['Emission Color'].default_value = (.75, .85, 1.0, 1); b.inputs['Emission Strength'].default_value = float(os.environ.get('BV_FLAKE_ES', '0.18'))
    A = X.Acc(); X.spheres_into(A, P, R, 2); o = A.make('BN_snowfall2', [m], cname='SNOW'); log('snowfall (v2)', len(P), 'flakes'); return o
C.snowfall = snowfall

# ---- deeper snow on the bench and its drifts
_bench_snow = C.bench_snow
def bench_snow(B, zones):
    _blobs = C.blobs
    def blobs(name, items, res=0.012, thr=0.6, mat=None):
        k = 1.45 if 'bench' in name else 1.30
        items = [((p[0], p[1], p[2] + (.006 if 'bench' in name else 0)), r * k, h * k) for (p, r, h) in items]
        return _blobs(name, items, res=res, thr=thr, mat=mat)
    C.blobs = blobs
    try: return _bench_snow(B, zones)
    finally: C.blobs = _blobs
C.bench_snow = bench_snow

# ---- the city skyline behind the plaza
def window_mat():
    m = D.materials.new('BV_city'); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); N = nt.nodes.new; L = nt.links.new
    b.inputs['Base Color'].default_value = (.010, .012, .022, 1); b.inputs['Roughness'].default_value = .8
    geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], sep.inputs[0])
    def mth(op, a, bb=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, bb)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    wx, wz = 2.6, 3.0
    fx = mth('FRACT', mth('DIVIDE', sep.outputs['X'], wx)); fz = mth('FRACT', mth('DIVIDE', sep.outputs['Z'], wz))
    inx = mth('MULTIPLY', mth('GREATER_THAN', fx, .22), mth('LESS_THAN', fx, .78)); inz = mth('MULTIPLY', mth('GREATER_THAN', fz, .25), mth('LESS_THAN', fz, .75))
    win = mth('MULTIPLY', inx, inz)
    cell = N('ShaderNodeCombineXYZ'); L(mth('FLOOR', mth('DIVIDE', sep.outputs['X'], wx)), cell.inputs['X']); L(mth('FLOOR', mth('DIVIDE', sep.outputs['Z'], wz)), cell.inputs['Y']); L(mth('FLOOR', mth('DIVIDE', sep.outputs['Y'], 7.0)), cell.inputs['Z'])
    wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L(cell.outputs[0], wn.inputs['Vector'])
    lit = mth('GREATER_THAN', wn.outputs['Value'], float(os.environ.get('BV_DARKFRAC', '0.68')))
    mask = mth('MULTIPLY', win, lit)
    mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (1.0, .66, .34, 1); mix.inputs[7].default_value = (.62, .74, 1.0, 1)
    L(mth('GREATER_THAN', mth('FRACT', mth('MULTIPLY', wn.outputs['Value'], 7.3)), .72), mix.inputs['Factor'])
    L(mix.outputs[2], b.inputs['Emission Color']); L(mth('MULTIPLY', mask, float(os.environ.get('BV_WIN_ES', '2.8'))), b.inputs['Emission Strength'])
    return m


def tower_mat():
    """the LWICD tower: dark glass with a teal-lit frame edge (its film's cover) and lit windows"""
    m = window_mat().copy(); m.name = 'BV_tower'; return m


def skyline():
    rng = random.Random(41); A = X.Acc(); wm = window_mat(); n = 0
    def blk(x0, x1, y0, y1, h):
        V = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)]
        A.add(V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    x = -1300.0
    while x < 1300:
        w = rng.uniform(26, 70); y0 = rng.uniform(700, 1000); d = rng.uniform(20, 40); dist = y0 + 9.6
        cz = 1.0 - min(1.0, abs(x) / 1300.0); hmax = (0.050 + 0.035 * cz) * dist; h = rng.uniform(.25, 1.0) ** .7 * hmax       # under the title sky: at most ~4.9 degrees over the horizon
        if rng.random() < .18: x += rng.uniform(15, 50); continue                                                                  # gaps: a skyline, not a wall
        blk(x, x + w, y0, y0 + d, h); n += 1
        if rng.random() < .35: blk(x + w * .25, x + w * .7, y0 + 2, y0 + d - 2, min(hmax * 1.12, h + rng.uniform(6, 16))); n += 1        # a setback upper block
        x += w + rng.uniform(-4, 6)
    o = A.make('BV_skyline', [wm], smooth=False, cname='SET')
    # the tall tower, a little left of centre
    T = X.Acc(); tx = float(os.environ.get('BV_TOWER_X', '-210')); blk_ = lambda *a: None
    V = [(tx, 760, 0), (tx + 50, 760, 0), (tx + 50, 800, 0), (tx, 800, 0), (tx, 760, 68), (tx + 50, 760, 68), (tx + 50, 800, 68), (tx, 800, 68)]
    T.add(V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    to = T.make('BV_tower', [wm], smooth=False, cname='SET')
    E = X.Acc()
    for (a, b) in (((tx, 759, 0), (tx, 759, 68)), ((tx + 50, 759, 0), (tx + 50, 759, 68)), ((tx, 759, 68), (tx + 50, 759, 68))):
        X.tube_into(E, [a, b], .9, 6)
    E.make('BV_tower_edge', [X.emis('BV_teal', (.25, 1.0, .85), 6.0)], cname='SET')
    log('skyline', n, 'blocks')


_plaza = C.plaza
def plaza(sc, cam, B):
    _plaza(sc, cam, B)
    gone = 0
    for o in list(D.objects):
        if o.name.startswith('BN_fir_') and o.type == 'MESH':
            lo = min((o.matrix_world @ Vector(c)).y for c in o.bound_box)
            if lo > 40: D.objects.remove(o, do_unlink=True); gone += 1
        elif o.name.startswith('BN_far_cool'): D.objects.remove(o, do_unlink=True)
    log('far fir line removed', gone)
    cam.data.clip_end = 2500; skyline()
    # a soft city glow on the horizon
    w = sc.world; nt = w.node_tree
    for nd in nt.nodes:
        if nd.type == 'VALTORGB':
            e = nd.color_ramp.elements; e[0].color = (0.075, 0.075, 0.17, 1)
C.plaza = plaza

# ---- her earrings
_her = None
def patch_her(G):
    global _her
    _her = G['her']
    def her(B, cam, look_at=None):
        hr = _her(B, cam, look_at)
        try: C.FACTS['earrings'] = {k: v for k, v in ER.add(hr, hr['H'], size=float(os.environ.get('BV_EAR', '1.5')), log=log).items() if k != 'objs'}
        except Exception: traceback.print_exc()
        return hr
    G['her'] = her

src = open(os.path.join(FILM, 'cast_work/bench/bench2.py')).read()
src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))", "HERE = os.path.join(FILM_, 'cast_work/bench')")
i = src.index('def main():')
G = dict(__name__='bench2_v2', FILM_=FILM)
exec(compile(src[:i], 'bench2.py [defs]', 'exec'), G)
patch_her(G)
exec(compile(src[i:], 'bench2.py [main]', 'exec'), G)
