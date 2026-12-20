"""earrings.py: her Santa-hat earrings (refs_earrings_and_dress.jpg, left): a small white pom at the lobe, a red felt hat hanging down from it, widening,
a white fluffy fur brim at the bottom. One on each ear of her avatar (rain_her rig: DEF-Head, GEO-rain_head).
    add(hr, H) after her build/pose: finds each ear lobe on the evaluated head mesh and hangs an earring from it (parented to nothing: the plate is a still).
The lobe is under her curls from the front, so each earring hangs from the lobe and swings a little forward of it, where the curls part at the jaw."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
D = bpy.data


def _mat(name, col, rough, sheen=0.0, sss=0.0, bump=0.0, scale=900.0):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .4
        if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.004, .004, .004)
    except Exception: pass
    if bump:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .002
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def _lathe(name, prof, n=28, mat=None, M=Matrix()):
    """surface of revolution about local Z: prof = [(r, z), ...] top to bottom"""
    V = []; F = []
    for (r, z) in prof:
        for j in range(n):
            th = 2 * math.pi * j / n; V.append(M @ Vector((r * math.cos(th), r * math.sin(th), z)))
    m = len(prof)
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % n; F.append((i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j))
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if mat: me.materials.append(mat)
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def _fuzzy_ball(name, c, r, mat, rng, n=420, M=Matrix()):
    """a fluffy pom: a core sphere plus many short tufts sticking out (reads as fur at this size)"""
    V = []; F = []
    for i in range(n):
        d = Vector(rng.normal(size=3)); d.normalize(); L = r * rng.uniform(.25, .55); w = r * rng.uniform(.10, .16)
        s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); t = d.cross(s)
        p0 = Vector(c) + d * r * .78; k = len(V)
        V += [p0 + s * w, p0 + t * w, p0 - s * w, p0 - t * w, p0 + d * L]
        F += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r * .86, location=c); core = bpy.context.active_object; core.name = name + '_core'; core.data.materials.append(mat)
    me = D.meshes.new(name); me.from_pydata([tuple(M @ v) if False else tuple(v) for v in V], [], F); me.update(); me.materials.append(mat)
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return [o, core]


def _fur_ring(name, c, R, r, mat, rng, ax, n=900):
    """the brim: a torus of fur tufts round axis ax"""
    ax = Vector(ax).normalized(); e1 = ax.cross(Vector((1, 0, 0)) if abs(ax.x) < .9 else Vector((0, 1, 0))).normalized(); e2 = ax.cross(e1)
    V = []; F = []
    for i in range(n):
        th = rng.uniform(0, 2 * math.pi); ph = rng.uniform(0, 2 * math.pi); radial = e1 * math.cos(th) + e2 * math.sin(th)
        d = (radial * math.cos(ph) + ax * math.sin(ph)); p0 = Vector(c) + radial * R + d * r * .75
        dd = (d + Vector(rng.normal(size=3)) * .35).normalized(); L = r * rng.uniform(.3, .65); w = r * rng.uniform(.09, .15)
        s = dd.cross(ax if abs(dd.dot(ax)) < .9 else e1).normalized(); t = dd.cross(s); k = len(V)
        V += [p0 + s * w, p0 + t * w, p0 - s * w, p0 - t * w, p0 + dd * L]
        F += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.materials.append(mat)
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r * .82, location=c, major_segments=40, minor_segments=12)
    t = bpy.context.active_object; t.name = name + '_core'; t.rotation_mode = 'QUATERNION'; t.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ax); t.data.materials.append(mat)
    return [o, t]


def one(tag, lobe, down, fwd, S, rng, size=1.0):
    """one earring hanging from `lobe` along `down` (unit), facing `fwd`. S = her rig scale. Returns objects."""
    k = S * size; down = Vector(down).normalized(); out = []
    white = _mat('ER_fur_white', (.86, .85, .82), .9, sheen=1.0, sss=.1, bump=.3); red = _mat('ER_felt_red', (.58, .02, .03), .75, sheen=.8, bump=.15, scale=1500.0)
    gold = _mat('ER_hook_gold', (.85, .62, .26), .25); next(n for n in gold.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Metallic'].default_value = 1.0
    z = Vector((0, 0, 1)); q = (-down).rotation_difference(z) if False else z.rotation_difference(-down)
    R = q.to_matrix().to_4x4()
    top = Vector(lobe)
    # the hook: a short gold wire loop through the lobe
    bpy.ops.mesh.primitive_torus_add(major_radius=.0035 * k, minor_radius=.00055 * k, location=top + down * .0030 * k, major_segments=24, minor_segments=8)
    hk = bpy.context.active_object; hk.name = f'ER_{tag}_hook'; hk.rotation_mode = 'QUATERNION'; hk.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(fwd).cross(down)); hk.data.materials.append(gold); out.append(hk)
    pc = top + down * .0095 * k
    out += _fuzzy_ball(f'ER_{tag}_pom', pc, .0042 * k, white, rng, 260)
    # the hat: hangs from the pom, widening to the brim; a slight curl at the tip
    L = .030 * k; rb = .0085 * k
    prof = [(.0012 * k, 0.0)] + [(.0012 * k + (rb - .0012 * k) * (t ** .8), -L * t) for t in np.linspace(.05, 1.0, 16)] + [(rb * .92, -L - .0006 * k), (0.0, -L - .0008 * k)]
    M = Matrix.Translation(pc + down * .0030 * k) @ R
    hat = _lathe(f'ER_{tag}_hat', prof, 28, red, M); out.append(hat)
    bc = pc + down * (.0030 * k + L - .0005 * k)
    out += _fur_ring(f'ER_{tag}_brim', bc, rb * .92, .0032 * k, white, rng, down, 520)
    return out


def add(hr, H, size=1.0, fwd_push=0.010, side_push=0.004, log=print, head=None):
    """hang one earring from each ear lobe of her head. Returns {'L': lobe point, 'R': ..., 'objs': [...]}"""
    rng = np.random.default_rng(11); rig = hr['rig']; S = rig.matrix_world.to_scale()[0]
    import hair as HR
    left, front, up = [Vector(v) for v in HR.head_axes(rig)]
    hd = Vector(H.wpos(rig, 'DEF-Head')); eL = Vector(H.wpos(rig, 'DEF-Eye.L')); eR = Vector(H.wpos(rig, 'DEF-Eye.R')); ec = (eL + eR) / 2
    head = head or D.objects.get('GEO-rain_head'); out = dict(objs=[])
    co = None
    if head is not None:
        try: co, _, _ = H.eval_mesh(head)
        except Exception:
            dg = bpy.context.evaluated_depsgraph_get(); ev = head.evaluated_get(dg); me = ev.to_mesh(); co = np.array([ev.matrix_world @ v.co for v in me.vertices]); ev.to_mesh_clear()
    lz = -0.060 * S                                                                     # lobe height below the eyes (her stylised head)
    for s_, sg in (('L', 1), ('R', -1)):
        lobe = None
        if co is not None and len(co):
            rel = co - np.array(ec); s = rel @ np.array(left) * sg; f = rel @ np.array(front); u = rel @ np.array(up)
            m = (np.abs(u - lz) < 0.012 * S) & (f < 0.0) & (f > -0.07 * S)
            if m.any():
                i = np.argmax(np.where(m, s, -1e9)); lobe = Vector(co[i])
        if lobe is None: lobe = ec + left * sg * 0.075 * S + up * lz - front * .02 * S
        p = lobe + left * sg * side_push * S + front * fwd_push * S
        down = (-up * .92 + left * sg * .10).normalized()
        out[s_] = list(p); out['objs'] += one(s_, p, down, front, S, rng, size)
    log('earrings at', {k: [round(x, 3) for x in v] for k, v in out.items() if k != 'objs'}, 'S', round(S, 3))
    return out


def add_at(head, eL, eR, S=1.0, front=(0, -1, 0), up=(0, 0, 1), size=1.0, fwd_push=0.010, side_push=0.004, log=print):
    """the same earrings when only the head mesh and the eye centres are known (a character appended without a usable rig)"""
    rng = np.random.default_rng(11); front = Vector(front).normalized(); up = Vector(up).normalized(); eL = Vector(eL); eR = Vector(eR)
    left = (eL - eR).normalized(); ec = (eL + eR) / 2; out = dict(objs=[])
    dg = bpy.context.evaluated_depsgraph_get(); ev = head.evaluated_get(dg); me = ev.to_mesh(); co = np.array([ev.matrix_world @ v.co for v in me.vertices]); ev.to_mesh_clear()
    lz = -0.060 * S; lobes = {}
    for s_, sg in (('L', 1), ('R', -1)):
        rel = co - np.array(ec); s = rel @ np.array(left) * sg; f = rel @ np.array(front); u = rel @ np.array(up)
        m = (np.abs(u - lz) < 0.012 * S) & (f < 0.0) & (f > -0.07 * S)
        lobes[s_] = Vector(co[np.argmax(np.where(m, s, -1e9))]) if m.any() else ec + left * sg * 0.075 * S + up * lz - front * .02 * S
    fmax = max((lobes[k] - ec).dot(front) for k in lobes)                      # both at the front-most lobe's depth: one was found behind the curls
    for s_, sg in (('L', 1), ('R', -1)):
        lobe = lobes[s_] + front * (fmax - (lobes[s_] - ec).dot(front))
        p = lobe + left * sg * side_push * S + front * fwd_push * S
        down = (-up * .92 + left * sg * .10).normalized(); out[s_] = list(p); out['objs'] += one(s_, p, down, front, S, rng, size)
    log('earrings at', {k: [round(x, 3) for x in v] for k, v in out.items() if k != 'objs'}); return out
