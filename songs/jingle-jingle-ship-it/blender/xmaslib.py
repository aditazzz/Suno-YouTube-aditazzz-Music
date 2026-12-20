"""xmaslib.py: Christmas set dressing built in code for the cast v2 plates (Jingle Jingle Ship It, Dec 20 2026).
Bare street trees wrapped in warm lights, a big decorated fir (ornaments, lights, ribbon, star), fir garlands, wrapped presents
with real ribbon and bows, wrapped posts. Everything is plain bpy mesh data (no operators except primitive templates), metres, Z up."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
D = bpy.data


def coll(name='XMAS2'):
    c = D.collections.get(name) or D.collections.new(name)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c


def mesh(name, V, F, mats, mi=None, smooth=True, cname='XMAS2'):
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(f) for f in F]); me.update()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if mi is not None and len(mi) == len(me.polygons): me.polygons.foreach_set('material_index', list(mi))
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    o = D.objects.new(name, me); coll(cname).objects.link(o); return o


def pbr(name, col, rough=.5, metal=0.0, coat=0.0, sheen=0.0, emit=None, es=0.0, sss=0.0):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    try:
        b.inputs['Coat Weight'].default_value = coat; b.inputs['Sheen Weight'].default_value = sheen
        if sss: b.inputs['Subsurface Weight'].default_value = sss
    except Exception: pass
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m


def emis(name, col, es):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = es; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface']); return m


def bulb_mat(name, col, es):
    """a glass bulb that glows: emission plus a little diffuse so it is not a flat dot"""
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .3
    b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = es; return m


def snowify(mat, amount=0.9, lo=0.2, hi=0.7, col=(0.80, 0.83, 0.88)):
    if mat is None or not mat.use_nodes or mat.get('x2_snow'): return False
    nt = mat.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None: return False
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi; mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = amount
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*col, 1)
    bc = b.inputs['Base Color']
    if bc.is_linked: nt.links.new(bc.links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = bc.default_value
    nt.links.new(mr.outputs['Result'], mx.inputs['Factor']); nt.links.new(mx.outputs[2], bc)
    rr = b.inputs['Roughness']
    if not rr.is_linked:
        m2 = nt.nodes.new('ShaderNodeMapRange'); m2.inputs['From Min'].default_value = 0; m2.inputs['From Max'].default_value = 1; m2.inputs['To Min'].default_value = rr.default_value; m2.inputs['To Max'].default_value = .75
        nt.links.new(mr.outputs['Result'], m2.inputs['Value']); nt.links.new(m2.outputs['Result'], rr)
    mat['x2_snow'] = 1; return True


class Acc:
    def __init__(self): self.V = []; self.F = []; self.M = []
    def add(self, V, F, mi=0):
        n0 = len(self.V); self.V += [tuple(v) for v in V]; self.F += [tuple(n0 + i for i in f) for f in F]; self.M += [mi] * len(F)
    def make(self, name, mats, smooth=True, cname='XMAS2'):
        if not self.F: return None
        return mesh(name, self.V, self.F, mats, self.M, smooth, cname)


def tube_into(acc, P, r, n=8, mi=0, r1=None, cap=True):
    """a tube through points P; radius r (tapering to r1 at the end)"""
    P = [Vector(p) for p in P]; m = len(P); V = []; F = []
    if m < 2: return
    up0 = Vector((0, 0, 1))
    for i, p in enumerate(P):
        a = P[max(i - 1, 0)]; b = P[min(i + 1, m - 1)]; t = (b - a).normalized(); up = up0 if abs(t.dot(up0)) < .95 else Vector((1, 0, 0))
        s = t.cross(up).normalized(); u2 = s.cross(t).normalized(); rr = r if r1 is None else r + (r1 - r) * i / (m - 1)
        for j in range(n):
            th = 2 * math.pi * j / n; V.append(p + s * (math.cos(th) * rr) + u2 * (math.sin(th) * rr))
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % n; F.append((i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j))
    if cap: V.append(P[-1]); F += [(m * n - n + j, m * n - n + (j + 1) % n, len(V) - 1) for j in range(n)]
    acc.add(V, F, mi)


_ICO = {}


def ico(sub=1):
    if sub not in _ICO:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1.0); t = bpy.context.active_object
        _ICO[sub] = (np.array([v.co[:] for v in t.data.vertices]), [tuple(p.vertices) for p in t.data.polygons]); D.objects.remove(t, do_unlink=True)
    return _ICO[sub]


def spheres_into(acc, P, r, sub=1, mi=0):
    tv, tf = ico(sub); r = np.broadcast_to(np.asarray(r, float), (len(P),))
    for i, p in enumerate(P):
        acc.add([tuple(np.array(p) + v * r[i]) for v in tv], tf, mi)


def catenary(a, b, sag, n):
    a = Vector(a); b = Vector(b); return [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, n)]


# ------------------------------------------------------------------------------------------------ bare street tree wrapped in lights
def lit_tree(name, base, h=5.5, seed=1, bulb_mat_=None, bark=None, spacing=0.055, br=0.018):
    """a bare deciduous street tree, trunk and branches wrapped in warm lights (the classic city Christmas look).
    Returns (tree object, bulbs object, crown centre)."""
    rng = random.Random(seed); base = Vector(base)
    bark = bark or pbr('X2_bark', (.045, .032, .024), rough=.85); snowify(bark, .9, .45, .85)
    bm = bulb_mat_ or bulb_mat('X2_bulb_tree', (1.0, .62, .26), 42.0)
    T = Acc(); B = []
    def wrap(P, r, pitch):
        # bulbs spiralling round a branch path P at radius r+, one every `spacing` metres
        P = [Vector(p) for p in P]; L = sum((P[i + 1] - P[i]).length for i in range(len(P) - 1)); n = max(2, int(L / spacing)); acc_len = 0; seg = 0
        cum = [0.0]
        for i in range(len(P) - 1): cum.append(cum[-1] + (P[i + 1] - P[i]).length)
        for k in range(n):
            d = L * k / n
            while seg < len(P) - 2 and cum[seg + 1] < d: seg += 1
            u = (d - cum[seg]) / max(1e-6, cum[seg + 1] - cum[seg]); p = P[seg].lerp(P[seg + 1], u); t = (P[seg + 1] - P[seg]).normalized()
            up = Vector((0, 0, 1)) if abs(t.z) < .95 else Vector((1, 0, 0)); s = t.cross(up).normalized(); u2 = s.cross(t).normalized()
            th = d / pitch * 2 * math.pi; rr = r(d / L) + br * .7
            B.append(tuple(p + s * math.cos(th) * rr + u2 * math.sin(th) * rr))
    def branch(p0, d, L, r0, depth):
        P = [p0]; q = Vector(p0); dd = Vector(d).normalized(); segs = 6
        for i in range(segs):
            dd = (dd + Vector((rng.uniform(-.18, .18), rng.uniform(-.18, .18), rng.uniform(-.05, .12)))).normalized(); q = q + dd * (L / segs); P.append(q.copy())
        r1 = r0 * .45; tube_into(T, P, r0, 8 if depth < 2 else 6, 0, r1)
        wrap(P, lambda u: r0 + (r1 - r0) * u, 0.10 + 0.05 * depth)
        if depth >= 2: return
        nk = 3 if depth == 0 else 2
        for k in range(nk):
            u = rng.uniform(.45, .9); i = int(u * segs); pp = P[i]; ang = rng.uniform(0, 2 * math.pi)
            nd = (dd * .6 + Vector((math.cos(ang), math.sin(ang), rng.uniform(.3, .9))) * .7).normalized()
            branch(pp, nd, L * rng.uniform(.45, .62), r0 * .55, depth + 1)
    trunk_h = h * .40; P = [base + Vector((rng.uniform(-.03, .03), rng.uniform(-.03, .03), trunk_h * i / 5)) for i in range(6)]
    tube_into(T, P, .13 * h / 5.5, 10, 0, .10 * h / 5.5); wrap(P, lambda u: .13 * h / 5.5 - .03 * u * h / 5.5, 0.075)
    top = P[-1]; nmain = 5
    for k in range(nmain):
        ang = 2 * math.pi * k / nmain + rng.uniform(-.3, .3); d = Vector((math.cos(ang) * .55, math.sin(ang) * .55, 1.0))
        branch(top, d, h * rng.uniform(.38, .48), .075 * h / 5.5, 0)
    # a grate of snow round the foot
    t = T.make(name, [bark]); b = Acc(); spheres_into(b, B, br, 1); bo = b.make(name + '_bulbs', [bm])
    return t, bo, top + Vector((0, 0, h * .3)), len(B)


# ------------------------------------------------------------------------------------------------ fir tufts (wreath / garland / big tree)
def tufts_into(acc, p, along, n, L=(.10, .17), w=(.016, .026), spread=1.0, rng=None, mi_choices=(0, 1), droop=0.0, out=None):
    rng = rng or random.Random(3); along = Vector(along).normalized() if Vector(along).length > 1e-6 else Vector((1, 0, 0))
    for i in range(n):
        d = (along * rng.choice((-1, 1)) * rng.uniform(.3, 1.0) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.6, .8) - droop)) * spread).normalized()
        if out is not None: d = (d + Vector(out) * .8).normalized()
        LL = rng.uniform(*L); ww = rng.uniform(*w); s = d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0)); nn = s.cross(d).normalized()
        q = Vector(p) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * .02
        V = [q - d * LL * .3, q + s * ww, q + d * LL * .7, q - s * ww, q + nn * ww * .8]
        acc.add(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)], rng.choice(mi_choices))


def fir_mats():
    g1 = pbr('X2_fir_a', (.018, .075, .032), rough=.72, sheen=.2); g2 = pbr('X2_fir_b', (.030, .110, .045), rough=.68, sheen=.2); return g1, g2


def garland(name, P, density=60, k=1.0, bulbs_every=.22, seed=5, bulb_mats=None, snow=True):
    """a thick fir garland along path P (a swag), warm bulbs through it. density = tufts per metre"""
    rng = random.Random(seed); g1, g2 = fir_mats()
    if snow: snowify(g1, .85, .45, .9); snowify(g2, .85, .45, .9)
    A = Acc(); P = [Vector(p) for p in P]; L = 0; B = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; seg = (b - a); sl = seg.length; n = max(1, int(sl * density))
        for j in range(n):
            q = a + seg * (j + rng.random()) / n; tufts_into(A, q, seg, 1, L=(.12 * k, .20 * k), w=(.018 * k, .03 * k), rng=rng, droop=.3)
        L += sl
    o = A.make(name, [g1, g2])
    nb = int(L / bulbs_every); Bp = []
    cum = [0.0]
    for i in range(len(P) - 1): cum.append(cum[-1] + (P[i + 1] - P[i]).length)
    for kk in range(nb):
        d = L * (kk + .5) / nb; i = max(0, min(len(P) - 2, int(np.searchsorted(cum, d) - 1))); u = (d - cum[i]) / max(1e-6, cum[i + 1] - cum[i])
        Bp.append(tuple(P[i].lerp(P[i + 1], u) + Vector((rng.uniform(-.06, .06), -.07 * k, rng.uniform(-.06, .05)))))
    mats = bulb_mats or [bulb_mat('X2_bulb_warm', (1.0, .64, .28), 30.0)]
    Ab = Acc()
    for i, p in enumerate(Bp): spheres_into(Ab, [p], .026 * k, 1, i % len(mats))
    ob = Ab.make(name + '_bulbs', mats)
    return o, ob


def wreath(name, c, R=.40, r=.10, normal=(0, -1, 0), seed=7, bow_col=(.55, .02, .025)):
    """a fir wreath facing `normal`: tufts round a ring, berries, warm bulbs, a ribbon bow at the bottom"""
    rng = random.Random(seed); c = Vector(c); nz = Vector(normal).normalized(); ax = Vector((0, 0, 1)).cross(nz); ax = ax.normalized() if ax.length > 1e-3 else Vector((1, 0, 0)); ay = nz.cross(ax).normalized()
    g1, g2 = fir_mats(); A = Acc()
    for i in range(int(520 * R / .47)):
        th = rng.uniform(0, 2 * math.pi); ph = rng.uniform(0, 2 * math.pi); rr = r * rng.uniform(.5, 1.0)
        p = c + ax * (math.cos(th) * (R + math.cos(ph) * rr)) + ay * (math.sin(th) * (R + math.cos(ph) * rr)) + nz * (abs(math.sin(ph)) * rr * .8 + .01)
        tang = -ax * math.sin(th) + ay * math.cos(th); tufts_into(A, p, tang, 1, L=(.09 * R / .4, .15 * R / .4), w=(.014, .024), rng=rng, out=nz * .5)
    o = A.make(name, [g1, g2])
    E = Acc(); n = 16; P = []
    for i in range(n):
        th = 2 * math.pi * (i + .5) / n; P.append(c + ax * math.cos(th) * R * rng.uniform(.9, 1.1) + ay * math.sin(th) * R * rng.uniform(.9, 1.1) + nz * r * .95)
    spheres_into(E, P, .026, 1, 0)
    Pb = [c + ax * math.cos(2 * math.pi * (i + .2) / 12 + .3) * R * rng.uniform(.85, 1.15) + ay * math.sin(2 * math.pi * (i + .2) / 12 + .3) * R * rng.uniform(.85, 1.15) + nz * r * .9 for i in range(12)]
    spheres_into(E, Pb, .03, 1, 1)
    e = E.make(name + '_lights', [bulb_mat('X2_bulb_wreath', (1.0, .68, .32), 26.0), pbr('X2_berry', (.5, .015, .02), rough=.3, coat=.6)])
    bw = bow(name + '_bow', c - ay * R + nz * (r + .02), R / .4 * .9, nz, bow_col)
    return [o, e, bw]


def bow(name, c, k=1.0, normal=(0, -1, 0), col=(.56, .02, .028), mat=None):
    """a ribbon bow (two loops, a knot, two tails) facing `normal`"""
    red = mat or pbr('X2_bow_%02d%02d%02d' % tuple(int(v * 99) for v in col), col, rough=.32, sheen=.5, coat=.3); c = Vector(c); nz = Vector(normal).normalized()
    ax = Vector((0, 0, 1)).cross(nz); ax = ax.normalized() if ax.length > 1e-3 else Vector((1, 0, 0)); az = nz.cross(ax).normalized(); A = Acc()
    def W(x, y, z): return c + ax * x + nz * y + az * z
    def rib(P, rx, ry, n=10):
        P = [Vector(p) for p in P]; m = len(P); V = []; F = []
        for i, p in enumerate(P):
            a = P[max(i - 1, 0)]; b = P[min(i + 1, m - 1)]; t = (b - a).normalized(); s = t.cross(nz).normalized()
            for j in range(n):
                th = 2 * math.pi * j / n; V.append(p + s * (math.cos(th) * rx) + nz * (math.sin(th) * ry))
        for i in range(m - 1):
            for j in range(n):
                j2 = (j + 1) % n; F.append((i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j))
        A.add(V, F)
    for sg in (-1, 1):
        rib([W(sg * (.012 + .085 * math.sin(t)) * k, .004 * k * math.sin(t), (.045 * math.sin(2 * t) + .020 * math.sin(t)) * k) for t in np.linspace(0, math.pi, 16)], .022 * k, .006 * k)
        rib([W(sg * (.010 + .050 * t) * k, .006 * k, (-.01 - .15 * t - .02 * t * t) * k) for t in np.linspace(0, 1, 8)], .019 * k, .005 * k)
    spheres_into(A, [W(0, .008 * k, 0)], .024 * k, 2)
    return A.make(name, [red])


# ------------------------------------------------------------------------------------------------ the big decorated fir
def big_fir(name, base, h=6.0, rbase=1.9, seed=9, snow=0.0, n_orn=160, n_bulbs=420, star=True, ribbon=True, orn_cols=None, bulb_es=26.0, k_orn=1.0, tuft_k=1.0):
    """a full Christmas fir: whorls of branches clad in tufts, glass baubles (red, gold, silver), warm lights, a ribbon spiral, a glowing star.
    Returns dict of objects and the list of surface points used."""
    rng = random.Random(seed); base = Vector(base); g1, g2 = fir_mats()
    if snow: snowify(g1, snow, .5, .9); snowify(g2, snow, .5, .9)
    A = Acc(); S = []
    nw = int(16 * h / 6.0) + 4
    for w in range(nw):
        u = w / (nw - 1); z = h * (.06 + .86 * u); R = rbase * (1 - u) ** 1.05 + .05; nb = max(5, int(14 * (1 - u) + 5))
        for b in range(nb):
            ang = 2 * math.pi * (b + rng.random() * .5) / nb + w * .7; d = Vector((math.cos(ang), math.sin(ang), 0))
            L = R * rng.uniform(.85, 1.08); ns = max(3, int(L / .07))
            for s in range(ns):
                t = (s + 1) / ns; p = base + Vector((0, 0, z)) + d * (L * t) + Vector((0, 0, -.18 * L * t * t + rng.uniform(-.04, .04)))
                nt_ = int((6 + 6 * (1 - t)) * tuft_k)
                tufts_into(A, p, d, nt_, L=(.10, .20), w=(.016, .028), rng=rng, droop=.25)
                if t > .7: S.append((p.copy(), d.copy(), u))
    trunk = Acc(); tube_into(trunk, [base, base + Vector((0, 0, h * .95))], .09 * h / 6, 8, 0, .02)
    o = A.make(name, [g1, g2]); tr = trunk.make(name + '_trunk', [pbr('X2_bark_fir', (.06, .04, .03), rough=.9)])
    out = dict(tree=o, trunk=tr)
    # surface points on the cone, for baubles and lights
    def surf(u, ang, inset=0.0):
        R = rbase * (1 - u) ** 1.05 + .05; z = h * (.06 + .86 * u); return base + Vector((math.cos(ang) * (R * .92 - inset), math.sin(ang) * (R * .92 - inset), z - .10 * R))
    cols = orn_cols or [((.62, .02, .03), 0.0, .18, .9), ((.85, .58, .16), 1.0, .22, .2), ((.80, .80, .82), 1.0, .12, .2), ((.62, .02, .03), 0.0, .18, .9), ((.05, .22, .10), 0.0, .2, .9), ((.85, .58, .16), 1.0, .3, .0)]
    Om = [pbr(f'X2_orn{i}', c, rough=r_, metal=m_, coat=co) for i, (c, m_, r_, co) in enumerate(cols)]
    O = Acc(); hooks = Acc()
    for i in range(n_orn):
        u = rng.uniform(.03, .9) ** 1.25; ang = rng.uniform(0, 2 * math.pi); p = surf(u, ang, rng.uniform(.0, .12)); r = rng.uniform(.055, .09) * k_orn * (1.15 - .4 * u) * h / 6
        spheres_into(O, [p], r, 2, i % len(Om)); spheres_into(hooks, [p + Vector((0, 0, r * 1.02))], r * .22, 1, 0)
    out['orn'] = O.make(name + '_baubles', Om); out['caps'] = hooks.make(name + '_caps', [pbr('X2_cap_gold', (.8, .6, .25), rough=.25, metal=1)])
    Bp = []
    for i in range(n_bulbs):
        u = (i + rng.random()) / n_bulbs; ang = u * 2 * math.pi * 11 + rng.uniform(-.25, .25); Bp.append(surf(u * .93, ang, -.03))
    Bm = Acc()
    for i, p in enumerate(Bp): spheres_into(Bm, [p], .028 * h / 6, 1, 0)
    out['bulbs'] = Bm.make(name + '_lights', [bulb_mat('X2_bulb_fir2', (1.0, .66, .30), bulb_es)])
    if ribbon:
        R_ = Acc(); P = [surf(min(.95, t), t * 2 * math.pi * 4.5 + 1.0, -.05) for t in np.linspace(.0, .92, 260)]
        # a flat ribbon: a thin, wide tube
        tube_into(R_, P, .045 * h / 6, 6, 0, .03 * h / 6, cap=False)
        out['ribbon'] = R_.make(name + '_ribbon', [pbr('X2_ribbon_gold', (.80, .50, .12), rough=.3, metal=.6, sheen=.3)])
    if star:
        out['star'] = star_mesh(name + '_star', base + Vector((0, 0, h * .985)), .22 * h / 6)
    out['crown_c'] = base + Vector((0, 0, h * .45)); out['pts'] = S
    return out


def star_mesh(name, c, R, normal=(0, -1, 0), es=14.0):
    c = Vector(c); nz = Vector(normal).normalized(); ax = Vector((0, 0, 1)).cross(nz).normalized(); az = Vector((0, 0, 1))
    V = []; F = []
    for side in (-1, 1):
        V.append(c + nz * (.06 * R * side))
    for i in range(10):
        th = math.pi / 2 + i * math.pi / 5; rr = R if i % 2 == 0 else R * .42; V.append(c + ax * math.cos(th) * rr + az * math.sin(th) * rr)
    for i in range(10):
        a = 2 + i; b = 2 + (i + 1) % 10; F.append((0, b, a)); F.append((1, a, b))
    m = pbr('X2_star', (1.0, .75, .28), rough=.25, metal=.8, emit=(1.0, .72, .30), es=es)
    return mesh(name, V, F, [m], smooth=False)


# ------------------------------------------------------------------------------------------------ presents
PAPERS = [((.60, .03, .04), (.86, .66, .22)), ((.04, .22, .12), (.70, .05, .06)), ((.80, .78, .74), (.62, .03, .04)), ((.34, .06, .36), (.85, .66, .30)),
          ((.82, .55, .14), (.06, .25, .14)), ((.05, .12, .32), (.80, .80, .82)), ((.70, .30, .40), (.95, .92, .88)), ((.62, .03, .04), (.95, .93, .90))]


def paper_mat(i, col, pattern=True):
    """wrapping paper: a base colour with a soft printed pattern (dots or stripes) and a satin sheen"""
    name = f'X2_paper{i}'; m = D.materials.get(name)
    if m: return m
    m = pbr(name, col, rough=.42, sheen=.4, coat=.15); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if pattern:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14, 14, 14); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        if i % 2 == 0:
            vt = nt.nodes.new('ShaderNodeTexVoronoi'); vt.feature = 'F1'; vt.inputs['Randomness'].default_value = 0.0; nt.links.new(mp.outputs[0], vt.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .18; mr.inputs['From Max'].default_value = .22; mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0
            nt.links.new(vt.outputs['Distance'], mr.inputs['Value']); fac = mr.outputs['Result']
        else:
            wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.inputs['Scale'].default_value = .5; wv.inputs['Distortion'].default_value = 0
            nt.links.new(mp.outputs[0], wv.inputs['Vector']); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .45; mr.inputs['From Max'].default_value = .55
            nt.links.new(wv.outputs['Fac'], mr.inputs['Value']); fac = mr.outputs['Result']
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*col, 1)
        pc = tuple(min(1, c * .55 + .35) for c in col) if sum(col) < 1.6 else tuple(c * .55 for c in col)
        mx.inputs[7].default_value = (*pc, 1); mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = .55
        nt.links.new(fac, mul.inputs[0]); nt.links.new(mul.outputs[0], mx.inputs['Factor']); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    return m


def present(name, c, size, rz=0.0, idx=0, bow_k=None, ribbon_col=None, tag=False, snow=0.0, pattern=True):
    """a wrapped box (bevelled), a ribbon cross over the top and down every side, a big bow on top. size = (w, d, h) metres. c = centre of the base.
    Returns list of objects (+ the tag's object if tag)."""
    w, d, h = size; c = Vector(c); pcol, rcol = PAPERS[idx % len(PAPERS)]; rcol = ribbon_col or rcol
    pm = paper_mat(idx % len(PAPERS), pcol, pattern); rm = pbr('X2_rib_%02d%02d%02d' % tuple(int(v * 99) for v in rcol), rcol, rough=.28, sheen=.6, coat=.35, metal=.15 if rcol[0] > .8 and rcol[2] < .4 else 0)
    if snow: snowify(pm, snow, .55, .9)
    Rm = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z')
    def box(x0, x1, y0, y1, z0, z1, bev=.0):
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return [tuple(Rm @ Vector(v)) for v in V], F
    A = Acc(); V, F = box(-w / 2, w / 2, -d / 2, d / 2, 0, h); A.add(V, F, 0)
    rw = min(w, d) * .13; t = .004 + min(w, d) * .006
    V, F = box(-rw / 2, rw / 2, -d / 2 - t, d / 2 + t, -.001, h + t); A.add(V, F, 1)
    V, F = box(-w / 2 - t, w / 2 + t, -rw / 2, rw / 2, -.001, h + t * 1.05); A.add(V, F, 1)
    o = A.make(name, [pm, rm], smooth=False)
    mod = o.modifiers.new('bev', 'BEVEL'); mod.width = min(w, d, h) * .03; mod.segments = 2; mod.limit_method = 'ANGLE'
    bk = bow_k if bow_k is not None else min(w, d) / .30 * 1.1
    b = bow(name + '_bow', Rm @ Vector((0, 0, h + t + .008 * bk)), bk, Rm.to_3x3() @ Vector((0, 0, 1)), rcol, rm)
    # stand the bow up: rotate the loops so they rise from the top
    b.rotation_mode = 'XYZ'
    objs = [o, b]
    return objs


def bow_up(name, top_c, k, col, mat=None, yaw=0.0, loops=6, tails=True, wide=0.40):
    """a full florist's bow for the top of a present: `loops` satin loops in a rosette, each standing up at an angle, a round knot, and two tails
    lying on the lid with notched ends. k = loop length (m)"""
    m = mat or pbr('X2_bowu_%02d%02d%02d' % tuple(int(v * 99) for v in col), col, rough=.28, sheen=.6, coat=.35)
    c = Vector(top_c); A = Acc()
    def rib(P, wdt, th, side_fn):
        P = [Vector(p) for p in P]; m_ = len(P); V = []; F = []
        for i, p in enumerate(P):
            a = P[max(i - 1, 0)]; b = P[min(i + 1, m_ - 1)]; t = (b - a).normalized(); side = side_fn(i / (m_ - 1))
            nrm = t.cross(side).normalized(); side = nrm.cross(t).normalized()
            for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                V.append(p + side * sx * wdt / 2 + nrm * sy * th / 2)
        for i in range(m_ - 1):
            for j in range(4):
                j2 = (j + 1) % 4; F.append((i * 4 + j, i * 4 + j2, (i + 1) * 4 + j2, (i + 1) * 4 + j))
        A.add(V, F)
    for li in range(loops):
        ang = yaw + 2 * math.pi * li / loops + (0.25 if li % 2 else 0.0); el = math.radians(38 + 22 * (li % 2)); Lk = k * (0.92 + 0.12 * ((li * 7) % 3) / 2)
        R = Matrix.Rotation(ang, 3, 'Z'); d = R @ Vector((math.cos(el), 0, math.sin(el))); side = R @ Vector((0, 1, 0))
        P = []
        for t in np.linspace(0, 2 * math.pi, 44):
            a_ = .5 - .5 * math.cos(t); b_ = math.sin(t)                   # a teardrop loop in the plane of d and the up-ish normal
            up = d.cross(side).normalized()
            P.append(c + d * (Lk * a_) + up * (Lk * .26 * b_ * (0.4 + 0.6 * a_)) + Vector((0, 0, .004)))
        rib(P, k * wide, k * .018, lambda u, side=side: side)
    if tails:
        for sg in (-1, 1):
            R = Matrix.Rotation(yaw + math.pi / 2 + sg * .35, 3, 'Z'); d = R @ Vector((1, 0, 0)); side = R @ Vector((0, 1, 0))
            P = [c + d * (k * 1.5 * t) + Vector((0, 0, .003 + k * .05 * math.sin(math.pi * t) * .5)) for t in np.linspace(0.05, 1, 12)]
            rib(P, k * wide * .9, k * .016, lambda u, side=side: side)
    spheres_into(A, [c + Vector((0, 0, k * .10))], k * .16, 2)
    return A.make(name, [m])


def present2(name, c, size, rz=0.0, idx=0, ribbon_col=None, snow=0.0, pattern=True, bow_k=None):
    """present with the big upright bow (the hero look)"""
    w, d, h = size; c = Vector(c); pcol, rcol = PAPERS[idx % len(PAPERS)]; rcol = ribbon_col or rcol
    pm = paper_mat(idx % len(PAPERS), pcol, pattern); rm = pbr('X2_rib_%02d%02d%02d' % tuple(int(v * 99) for v in rcol), rcol, rough=.28, sheen=.6, coat=.35)
    if snow: snowify(pm, snow, .55, .9)
    Rm = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z')
    def box(x0, x1, y0, y1, z0, z1):
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return [tuple(Rm @ Vector(v)) for v in V], F
    A = Acc(); V, F = box(-w / 2, w / 2, -d / 2, d / 2, 0, h); A.add(V, F, 0)
    rw = min(w, d) * .14; t = .002 + min(w, d) * .004
    V, F = box(-rw / 2, rw / 2, -d / 2 - t, d / 2 + t, -.0005, h + t); A.add(V, F, 1)
    V, F = box(-w / 2 - t, w / 2 + t, -rw / 2, rw / 2, -.0005, h + t * 1.1); A.add(V, F, 1)
    o = A.make(name, [pm, rm], smooth=False)
    mod = o.modifiers.new('bev', 'BEVEL'); mod.width = min(w, d, h) * .025; mod.segments = 3; mod.limit_method = 'ANGLE'
    k = bow_k or min(w, d) * .42
    b = bow_up(name + '_bow', Rm @ Vector((0, 0, h + t * 1.1)), k, rcol, rm, yaw=rz + .5)
    return [o, b]


def pile(prefix, c, R, n, seed=2, hmax=.45, snow=0.0, ring=False, avoid=None):
    """a pile of presents round point c within radius R (on the floor at c.z, a few stacked)"""
    rng = random.Random(seed); c = Vector(c); placed = []; objs = []
    for i in range(n * 6):
        if len(placed) >= n: break
        w = rng.uniform(.22, .48) * hmax / .45; d = w * rng.uniform(.7, 1.1); h = rng.uniform(.14, .40) * hmax / .45
        ang = rng.uniform(0, 2 * math.pi); rr = R * (rng.uniform(.55, 1.0) if ring else math.sqrt(rng.random()))
        p = c + Vector((math.cos(ang) * rr, math.sin(ang) * rr, 0))
        if avoid and avoid(p): continue
        rad = math.hypot(w, d) / 2
        z = c.z
        ok = True
        for (q, qr, qh, qw) in placed:
            dist = (Vector((p.x, p.y, 0)) - Vector((q.x, q.y, 0))).length
            if dist < (rad + qr) * .82:
                if rad < qr * .8 and dist < qr * .35 and qh < .5 * hmax + .2: z = max(z, q.z + qh); continue
                ok = False; break
        if not ok: continue
        p.z = z; idx = rng.randrange(len(PAPERS)); objs += present2(f'{prefix}{len(placed)}', p, (w, d, h), rng.uniform(0, math.pi), idx, snow=snow)
        placed.append((p, rad, h + .02, w))
    return objs, placed
