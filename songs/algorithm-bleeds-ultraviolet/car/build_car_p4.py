"""car_p4.blend from car_p3.blend (Dec 11 2026, refine_car; ChatGPT #2: "The Porsche still looks like a toy ... Improve paint depth,
clearcoat behavior, headlights, glass, rubber, panel definition, wheel detailing, contact shadows and reflections"; target f2940).
Paint colour, wing and wheel design untouched (her approval). What changes:
  - headlights: the one grey alloy inside each lamp is split into chrome reflector bowls (projector holder, bulb bowls) and a black
    graphite housing; a glass projector lens (biconvex, real refraction) in the holder; a satin acrylic light-guide ring around it
    (unlit; car_p4.drl() lights it); the cover is clear thin glass (was milky grey).
  - glass: see-through tinted (the cabin shows), crisp Fresnel reflections.
  - tyres: their own rubber material (sidewall / tread split, rim protector band, knurled ring, three tread grooves, sheen; no text).
  - brake discs: PCCB ring with cross-drilled holes in curved rows, pad track, concentric machining (keyed to the disc, turns with it).
  - wheels: WHEEL_FINISH unchanged + thin clearcoat + brake-dust depth in the barrel.
  - paint: P3 colour + orange-peel coat, coat tint, sparse violet pearl flake, crevice darkening for shut lines.
Run: Blender -b car_p3.blend --python build_car_p4.py -- [--save]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
D = bpy.data
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import car_p4 as C4
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
root = D.objects['CAR_ROOT']
log = []


def P(*a):
    s = ' '.join(str(x) for x in a); print('[p4]', s); log.append(s)


def islands(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); M = o.matrix_world
    seen = set(); out = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; comp = []; seen.add(f.index)
        while st:
            g = st.pop(); comp.append(g.index)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        pts = [M @ v.co for i in comp for v in bm.faces[i].verts]
        lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
        out.append(dict(faces=comp, lo=lo, hi=hi, c=(lo + hi) / 2, size=hi - lo))
    bm.free(); return out


def slot_index(o, mat):
    for i, s in enumerate(o.material_slots):
        if s.material == mat: return i
    o.data.materials.append(mat); return len(o.material_slots) - 1


def single_user(o):
    if o.data.users > 1: o.data = o.data.copy(); P('made single-user mesh for', o.name)


# ------------------------------------------------------------------ materials first
C4.make_lamp_mats(); C4.make_paint(); C4.make_glass(); C4.fix_lens_covers(); C4.make_wheel()
tyre_m = C4.make_tyre(); disc_m = C4.make_disc()
chrome = D.materials[C4.LAMP_CHROME]; housing = D.materials[C4.LAMP_HOUSING]; lensm = D.materials[C4.LAMP_LENS]; guidem = D.materials[C4.LAMP_GUIDE]


# ------------------------------------------------------------------ headlights
def mesh_obj(name, verts, faces, mat, parent):
    me = D.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    o = D.objects.new(name, me)
    col = root.users_collection[0]; col.objects.link(o)
    o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def ellipsoid(c, rx, ry, rz, nu=48, nv=24):
    vs = []; fs = []
    for j in range(1, nv):
        th = math.pi * j / nv
        for i in range(nu):
            ph = 2 * math.pi * i / nu
            vs.append((c.x + rx * math.sin(th) * math.cos(ph), c.y + ry * math.cos(th), c.z + rz * math.sin(th) * math.sin(ph)))
    top = len(vs); vs.append((c.x, c.y + ry, c.z)); bot = len(vs); vs.append((c.x, c.y - ry, c.z))
    for j in range(nv - 2):
        for i in range(nu):
            a = j * nu + i; b = j * nu + (i + 1) % nu; fs.append((a, b, b + nu, a + nu))
    for i in range(nu):
        fs.append((top, (i + 1) % nu, i)); fs.append((bot, (nv - 2) * nu + i, (nv - 2) * nu + (i + 1) % nu))
    return vs, fs


def torus_y(c, R, r, nu=96, nv=12):
    """a ring in the x-z plane (axis along y) centred at c"""
    vs = []; fs = []
    for i in range(nu):
        ph = 2 * math.pi * i / nu; ex = Vector((math.cos(ph), 0, math.sin(ph)))
        for j in range(nv):
            th = 2 * math.pi * j / nv
            p = c + ex * (R + r * math.cos(th)) + Vector((0, r * math.sin(th), 0)); vs.append(tuple(p))
    for i in range(nu):
        for j in range(nv):
            a = i * nv + j; b = i * nv + (j + 1) % nv; a2 = ((i + 1) % nu) * nv + j; b2 = ((i + 1) % nu) * nv + (j + 1) % nv
            fs.append((a, a2, b2, b))
    return vs, fs


LENS_R, LENS_T, GUIDE_R, GUIDE_r = 0.026, 0.009, 0.045, 0.0028
for side, sx in (('L', 1), ('R', -1)):
    o = D.objects['headlight_' + side]; single_user(o)
    ci = slot_index(o, chrome); hi_ = slot_index(o, housing)
    isl = islands(o); n_ch = n_ho = 0; ring = None
    lens_slot = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name == C4.LENS_MAT]
    for I in isl:
        mats = {o.data.polygons[i].material_index for i in I['faces']}
        c = I['c']; inner = 0.64 <= abs(c.x) <= 0.75 and -1.725 <= c.y <= -1.60 and I['size'].length < 0.2
        for i in I['faces']:
            p = o.data.polygons[i]
            if p.material_index in lens_slot: continue                      # the cover stays the (now clear) lens
            if inner: p.material_index = ci; n_ch += 1
            else: p.material_index = hi_; n_ho += 1
        if inner and 0.05 < I['size'].x < 0.09 and I['size'].y < 0.04 and 0.05 < I['size'].z < 0.09: ring = I
    P(f'headlight_{side}: {len(isl)} islands, chrome faces {n_ch}, housing faces {n_ho}, holder ring', ring and tuple(round(v, 3) for v in ring['c']))
    if ring is None: raise RuntimeError('projector holder ring not found in headlight_' + side)
    front_y = ring['lo'].y                                                   # the holder's front face
    # the p3 model had a thin lens shell of its own in the holder (cover material): replace it with the real lens below
    M = o.matrix_world; Mi = M.inverted(); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    old = [f for f in bm.faces if f.material_index in lens_slot and (lambda w: math.hypot(w.x - ring['c'].x, w.z - ring['c'].z) < 0.036
           and -0.035 < w.y - front_y < 0.02)(M @ f.calc_center_median())]
    bmesh.ops.delete(bm, geom=old, context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update()
    P(f'  removed {len(old)} faces of the old lens shell in the holder')
    lc = Vector((ring['c'].x, front_y - LENS_T * 1.02, ring['c'].z))   # seated on the holder's front face, not into it
    vs, fs = ellipsoid(lc, LENS_R, LENS_T, LENS_R); lo_ = mesh_obj('Lamp projector lens ' + side, vs, fs, lensm, root)
    gc = Vector((ring['c'].x, front_y - GUIDE_r - 0.0012, ring['c'].z))
    vs, fs = torus_y(gc, GUIDE_R, GUIDE_r); go = mesh_obj('Lamp light guide ' + side, vs, fs, guidem, root)
    P(f'  lens at {tuple(round(v, 4) for v in lc)} r {LENS_R} t {LENS_T}; guide ring at {tuple(round(v, 4) for v in gc)} R {GUIDE_R}')


# ------------------------------------------------------------------ hub attributes for the tyre and disc shaders
def write_hub_attrs(o, sign, ref_faces=None):
    single_user(o); me = o.data; M = o.matrix_world
    ref = range(len(me.vertices)) if ref_faces is None else sorted({v for i in ref_faces for v in me.polygons[i].vertices})
    W = [M @ v.co for v in me.vertices]
    pts = [W[i] for i in ref]
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)]); c = (lo + hi) / 2
    rel = [Vector(((w.x - c.x) * sign, w.y - c.y, w.z - c.z)) for w in W]
    rr = [math.hypot(v.y, v.z) for v in rel]; rref = [rr[i] for i in ref]; r0, r1 = min(rref), max(rref)
    for n in ('p4_hub', 'p4_rn'):
        if n in me.attributes: me.attributes.remove(me.attributes[n])
    a = me.attributes.new('p4_hub', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [x for v in rel for x in v])
    b = me.attributes.new('p4_rn', 'FLOAT', 'POINT'); b.data.foreach_set('value', [(r - r0) / max(1e-6, r1 - r0) for r in rr])
    return c, r0, r1


for c in C4.CORNERS:
    sign = 1 if c[1] == 'L' else -1
    t = D.objects['Tyre • ' + c]
    cc, r0, r1 = write_hub_attrs(t, sign)
    for s in t.material_slots: s.material = tyre_m
    # local radial vector + true radius per vertex: the round-off below pushes subdivided points back onto the circle
    Mi = t.matrix_world.inverted(); cl = Mi @ cc; ax = (Mi.to_3x3() @ Vector((1, 0, 0))).normalized(); me = t.data
    rad = [(v.co - cl) - ax * (v.co - cl).dot(ax) for v in me.vertices]
    for n in ('p4_rad', 'p4_r'):
        if n in me.attributes: me.attributes.remove(me.attributes[n])
    me.attributes.new('p4_rad', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', [x for v in rad for x in v])
    me.attributes.new('p4_r', 'FLOAT', 'POINT').data.foreach_set('value', [v.length for v in rad])
    P(f'Tyre {c}: hub {tuple(round(v, 3) for v in cc)} r {r0:.3f}-{r1:.3f}, material {tyre_m.name}')
    d = D.objects['Brake disc • ' + c]; me = d.data
    di = [i for i, s in enumerate(d.material_slots) if s.material == disc_m]
    ring_faces = [p.index for p in me.polygons if p.material_index in di]
    cc, r0, r1 = write_hub_attrs(d, sign, ring_faces)
    P(f'Disc {c}: {len(ring_faces)} ring faces, hub {tuple(round(v, 3) for v in cc)} r {r0:.3f}-{r1:.3f}')


# ------------------------------------------------------------------ loaded tyres: a flat contact patch (geometry nodes, in CAR_ROOT's frame)
# The tyre turns with its SPIN empty; the patch must stay at the bottom, so it is computed in CAR_ROOT space every frame:
# q = root-space position; z' = max(0, z * smoothstep(z / BAND)): points within BAND of the ground sink onto it (a ~10-13 cm flat
# patch, the planted contact shadow of a loaded tyre) and none dips under it as the faceted tyre turns; anything more than BAND
# below the root plane (parts flying in under it) is left alone.
BAND = 0.012     # 0.03 read as a pointed, melted foot from a low camera (hall test); 0.012 = a ~10 cm patch, <=3 mm of give
FLOOR = 0.0002   # the patch rests 0.2 mm above the root plane: never coplanar with a ground at z = 0 (no z-fighting)


def contact_patch_group():
    name = 'P4 tyre contact patch'
    ng = D.node_groups.get(name) or D.node_groups.new(name, 'GeometryNodeTree')
    for n in list(ng.nodes): ng.nodes.remove(n)
    if not ng.interface.items_tree:
        ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
        ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    oi = N.new('GeometryNodeObjectInfo'); oi.transform_space = 'RELATIVE'; oi.inputs['Object'].default_value = root
    inv = N.new('FunctionNodeInvertMatrix'); L.new(oi.outputs['Transform'], inv.inputs['Matrix'])
    pos = N.new('GeometryNodeInputPosition')
    tp = N.new('FunctionNodeTransformPoint'); L.new(pos.outputs[0], tp.inputs['Vector']); L.new(inv.outputs['Matrix'], tp.inputs['Transform'])
    sx = N.new('ShaderNodeSeparateXYZ'); L.new(tp.outputs[0], sx.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(sx.outputs[2], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = BAND
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(sx.outputs[2], m1.inputs[0]); L.new(mr.outputs['Result'], m1.inputs[1])
    a = N.new('ShaderNodeMath'); a.operation = 'MAXIMUM'; L.new(m1.outputs[0], a.inputs[0]); a.inputs[1].default_value = FLOOR    # never under the ground
    f = N.new('ShaderNodeMath'); f.operation = 'LESS_THAN'; L.new(sx.outputs[2], f.inputs[0]); f.inputs[1].default_value = -BAND  # far below: untouched
    dz = N.new('ShaderNodeMath'); dz.operation = 'SUBTRACT'; L.new(sx.outputs[2], dz.inputs[0]); L.new(a.outputs[0], dz.inputs[1])
    m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY_ADD'; L.new(f.outputs[0], m3.inputs[0]); L.new(dz.outputs[0], m3.inputs[1]); L.new(a.outputs[0], m3.inputs[2])
    cx = N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[0], cx.inputs[0]); L.new(sx.outputs[1], cx.inputs[1]); L.new(m3.outputs[0], cx.inputs[2])
    tb = N.new('FunctionNodeTransformPoint'); L.new(cx.outputs[0], tb.inputs['Vector']); L.new(oi.outputs['Transform'], tb.inputs['Transform'])
    # round-off: the p3 tyre is a 1.4k-vertex triangulated mesh whose outline shows facets in close-ups. Subdivide (linear, level 2)
    # and push every point back out to its interpolated true radius: the silhouette becomes a circle, the profile is unchanged.
    sub = N.new('GeometryNodeSubdivideMesh'); sub.inputs['Level'].default_value = 2; L.new(gi.outputs[0], sub.inputs['Mesh'])
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT_VECTOR'; na.inputs['Name'].default_value = 'p4_rad'
    nr = N.new('GeometryNodeInputNamedAttribute'); nr.data_type = 'FLOAT'; nr.inputs['Name'].default_value = 'p4_r'
    vn = N.new('ShaderNodeVectorMath'); vn.operation = 'NORMALIZE'; L.new(na.outputs['Attribute'], vn.inputs[0])
    vs = N.new('ShaderNodeVectorMath'); vs.operation = 'SCALE'; L.new(vn.outputs[0], vs.inputs[0]); L.new(nr.outputs['Attribute'], vs.inputs['Scale'])
    vd = N.new('ShaderNodeVectorMath'); vd.operation = 'SUBTRACT'; L.new(vs.outputs[0], vd.inputs[0]); L.new(na.outputs['Attribute'], vd.inputs[1])
    # only the outer tyre (shoulder + tread, the silhouette): the bead ring is ~12 segments and sits under the rim flange; pushing
    # its chords out drove the bead 9 mm into the wheel (collision gate FAIL, Dec 11 18:48). Fade the push out below rn 0.35.
    nrn = N.new('GeometryNodeInputNamedAttribute'); nrn.data_type = 'FLOAT'; nrn.inputs['Name'].default_value = 'p4_rn'
    wr = N.new('ShaderNodeMapRange'); wr.interpolation_type = 'SMOOTHSTEP'; L.new(nrn.outputs['Attribute'], wr.inputs['Value'])
    wr.inputs['From Min'].default_value = 0.20; wr.inputs['From Max'].default_value = 0.35
    vw = N.new('ShaderNodeVectorMath'); vw.operation = 'SCALE'; L.new(vd.outputs[0], vw.inputs[0]); L.new(wr.outputs['Result'], vw.inputs['Scale'])
    rd = N.new('GeometryNodeSetPosition'); L.new(sub.outputs['Mesh'], rd.inputs['Geometry']); L.new(vw.outputs[0], rd.inputs['Offset'])
    sp = N.new('GeometryNodeSetPosition'); L.new(rd.outputs[0], sp.inputs['Geometry']); L.new(tb.outputs[0], sp.inputs['Position'])
    L.new(sp.outputs[0], go.inputs[0])
    return ng


ng = contact_patch_group()   # round-off + contact patch, one modifier
for c in C4.CORNERS:
    t = D.objects['Tyre • ' + c]
    for md in list(t.modifiers):
        if md.type == 'NODES' and md.node_group == ng: t.modifiers.remove(md)
    md = t.modifiers.new('P4 contact patch', 'NODES'); md.node_group = ng
dg = bpy.context.evaluated_depsgraph_get()
for c in C4.CORNERS:
    t = D.objects['Tyre • ' + c]; ev = t.evaluated_get(dg); M = t.matrix_world
    zs = [(M @ v.co) for v in ev.data.vertices]; flat = [p for p in zs if p.z < 0.0012]
    P(f'contact patch {c}: min z {min(p.z for p in zs):.4f}, {len(flat)} verts on the ground, patch length {max(p.y for p in flat) - min(p.y for p in flat):.3f} m' if flat else f'contact patch {c}: none')

root['car_p4'] = 1
errs = C4.assert_car(strict=False) if hasattr(C4, 'assert_car') else []
P('assert_car:', errs or 'OK')
if '--save' in ARGS:
    out = os.path.join(HERE, 'car_p4.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
    P('saved', out)
open(os.path.join(HERE, 'build_car_p4.log'), 'w').write('\n'.join(log) + '\n')
