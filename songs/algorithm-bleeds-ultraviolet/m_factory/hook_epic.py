# hook_epic.py (epic pass, Dec 13 2026, epic_reflect): exec'd at the very end of mballet_p3.py with --epic (after hook_cut2).
# Astra's upgrade 7, "make the factory reflection unmistakable", f4776-4818: the camera tilts down and widens so the floor carries the
# finished car's whole reflection (wheels to wing) under the suspended engine and its empty carrier; the floor's polish at the station
# is cleaner for that second so the silhouette is sharp. Everything is an eased offset on the existing move: zero at f4759 and f4831,
# full f4778-4810 (--ep in1 / out0), so both joins are the untouched camera. Nothing else in the hall changes.
#   --ep "tilt=9,lens=0.82,camz=0,back=0,rough=0.4,gk=1"     the look (defaults below)
#   --epvars "a:tilt=6,lens=0.9;b:tilt=9,lens=0.82"          look-dev: each still once per variant -> #####_<name>.jpg
from bpy_extras.object_utils import world_to_camera_view as _w2c
EP0, EP1, EP2, EP3 = 4759, 4776, 4818, 4831
EP_DEF = dict(tilt=9.0, lens=0.82, camz=0.0, back=0.0, rough=0.4, gk=1.0, pan=0.0, in1=4776, wing=0.0, side=0.0, truck=0.0, glow=0.0, out0=4810)   # out0: the frame the move starts to leave (the engine seats on 4806)   # in1: frame the move is fully in; wing/side: W of the two reflection-only accents


def ep_parse(s):
    d = dict(EP_DEF)
    for kv in (s or '').split(','):
        if '=' in kv: k_, v_ = kv.split('='); d[k_.strip()] = float(v_)
    return d


def ep_w(f, in1=EP1, out0=EP2):
    return ease5((f - EP0) / (in1 - EP0)) * (1.0 - ease5((f - out0) / (EP3 - out0)))


# --- the floor's polish: an animated factor on the mirror layer's and the clear coat's roughness (1 outside the window)
_fm = D.materials.get('P3H_floor'); _fb = [n for n in _fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
EP_R = _fm.node_tree.nodes.new('ShaderNodeValue'); EP_R.outputs[0].default_value = 1.0
for _nm in ('Roughness', 'Coat Roughness'):
    _in = _fb.inputs[_nm]
    if _in.is_linked:
        _src = _in.links[0].from_socket; _mu = _fm.node_tree.nodes.new('ShaderNodeMath'); _mu.operation = 'MULTIPLY'
        _fm.node_tree.links.new(_src, _mu.inputs[0]); _fm.node_tree.links.new(EP_R.outputs[0], _mu.inputs[1]); _fm.node_tree.links.new(_mu.outputs[0], _in)
EP_GL0 = [(o_, o_.data.energy) for o_ in GL]
# two accents that exist only in the reflection (light-linked to the floor car, no shadows, the camera never sees them): a narrow spot
# from the lens side onto the wing's underside, uprights and end plate, and a low soft strip that lifts the pillars and the roof rail,
# so the mirrored silhouette closes at the bottom of the frame. Both are 0 W outside the window.
def _ep_spot(name, loc, tgt, deg, col):
    l_ = D.lights.new(name, 'SPOT'); l_.spot_size = math.radians(deg); l_.spot_blend = 0.6; l_.shadow_soft_size = 0.25; l_.use_shadow = False; l_.color = col; l_.energy = 0.0
    o_ = link(D.objects.new(name, l_)); o_.location = loc; o_.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o_.visible_camera = False; only_mirror(o_); return o_
# a soft glow that exists only in the floor's mirror (emission masked to rays leaving the floor, as the ghost's materials): it hangs
# where the floor shows what is behind the mirrored roof and wing, so the dark greenhouse and the wing read as a clean silhouette
# against a dim cool field instead of black on black. Nothing else sees it and it lights nothing.
def _ep_glow():
    m = D.materials.new('EP_glow'); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes
    for n in list(N_):
        if n.type != 'OUTPUT_MATERIAL': N_.remove(n)
    out_ = [n for n in N_ if n.type == 'OUTPUT_MATERIAL'][0]
    geo = N_.new('ShaderNodeNewGeometry'); lp = N_.new('ShaderNodeLightPath'); sp = N_.new('ShaderNodeSeparateXYZ'); si = N_.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sp.inputs[0]); nt.links.new(geo.outputs['Incoming'], si.inputs[0])
    oz = Mn(nt, 'ADD', sp.outputs['Z'], Mn(nt, 'MULTIPLY', si.outputs['Z'], lp.outputs['Ray Length']))
    fl = Mn(nt, 'LESS_THAN', Mn(nt, 'ABSOLUTE', Mn(nt, 'SUBTRACT', oz, FLOORZ)), 0.02)
    msk = Mn(nt, 'MULTIPLY', Mn(nt, 'MULTIPLY', fl, lp.outputs['Is Glossy Ray']), Mn(nt, 'SUBTRACT', 1.0, lp.outputs['Is Shadow Ray']))
    tc = N_.new('ShaderNodeTexCoord'); su = N_.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'], su.inputs[0])
    def edge(v):                                                    # soft falloff to nothing at the panel's edges
        e_ = Mn(nt, 'MULTIPLY', Mn(nt, 'MULTIPLY', v, Mn(nt, 'SUBTRACT', 1.0, v)), 4.0); return Mn(nt, 'POWER', Mn(nt, 'MAXIMUM', e_, 0.0), 0.8)
    fall = Mn(nt, 'MULTIPLY', edge(su.outputs['X']), edge(su.outputs['Y']))
    val = N_.new('ShaderNodeValue'); val.outputs[0].default_value = 0.0
    em = N_.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.80, 0.82, 1.0, 1); nt.links.new(Mn(nt, 'MULTIPLY', Mn(nt, 'MULTIPLY', fall, val.outputs[0]), msk), em.inputs['Strength'])
    tp = N_.new('ShaderNodeBsdfTransparent'); mx = N_.new('ShaderNodeAddShader')          # additive: the ceiling's own strips still show through it
    nt.links.new(tp.outputs[0], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], out_.inputs['Surface'])
    return m, val
_gm, EP_GLOW = _ep_glow()
EP_PANEL = plane('ep_glow_panel', 6.75, 15.5, (-5.6, -6.25, 4.6), _gm, rot=(math.radians(180), 0, 0))
EP_PANEL.visible_camera = False; EP_PANEL.visible_diffuse = False; EP_PANEL.visible_shadow = False; EP_PANEL.visible_volume_scatter = False; EP_PANEL.visible_transmission = False
try: never_mirror(EP_PANEL)
except Exception: pass
EP_WING = _ep_spot('ep_wing', (2.9, 4.6, 0.25), (0.0, 1.95, 1.28), 30, (0.92, 0.94, 1.0))
EP_SIDE = _ep_spot('ep_side', (4.6, 1.2, 0.20), (0.6, 0.3, 1.15), 34, (0.95, 0.95, 1.0))


def ep_key(P, frames):
    for fr in frames:
        t = fr / 30.0; w_ = ep_w(fr, P['in1'], P['out0'])
        p = Vector(ck(t, 1)); l = Vector(ck(t, 2)); ln = ck(t, 3)
        d = l - p; dist = d.length; d.normalize(); r = d.cross(Vector((0, 0, 1))); r.normalize()
        p = p + Vector((0, 0, P['camz'] * w_)) - d * (P['back'] * w_) + r * (P['truck'] * w_); l = l + r * (P['truck'] * w_ * 0.5)
        d = l - p; dist = d.length; d.normalize(); r = d.cross(Vector((0, 0, 1))); r.normalize()
        d2 = Matrix.Rotation(-math.radians(P['tilt'] * w_), 3, r) @ d
        d2 = Matrix.Rotation(math.radians(P['pan'] * w_), 3, 'Z') @ d2
        L_.key_cam(cam, cd, fr, p, p + d2 * dist, ln * (1.0 + (P['lens'] - 1.0) * w_))
        cd.dof.focus_distance = max(dist + P['back'] * w_, 0.05); cd.keyframe_insert('dof.focus_distance', frame=fr)
        EP_R.outputs[0].default_value = 1.0 + (P['rough'] - 1.0) * w_; EP_R.outputs[0].keyframe_insert('default_value', frame=fr)
        for o_, e0 in EP_GL0:
            o_.data.energy = e0 * (1.0 + (P['gk'] - 1.0) * w_); o_.data.keyframe_insert('energy', frame=fr)
        EP_GLOW.outputs[0].default_value = P['glow'] * w_; EP_GLOW.outputs[0].keyframe_insert('default_value', frame=fr)
        for o_, k_ in ((EP_WING, 'wing'), (EP_SIDE, 'side')):
            o_.data.energy = P[k_] * w_; o_.data.keyframe_insert('energy', frame=fr)
    L_.linear_all([cam, cd, _fm.node_tree, _gm.node_tree, EP_WING.data, EP_SIDE.data] + [o_.data for o_, _ in EP_GL0])


def ep_report(fr, tag=''):
    """where the two realities sit in the frame (fractions from the left / top)"""
    sc.frame_set(fr); C.view_layer.update()
    def box_(objs, flip):
        xs, ys = [], []
        for o in objs:
            if o.type != 'MESH': continue
            for c in o.bound_box:
                wp = o.matrix_world @ Vector(c)
                if flip: wp.z = -wp.z + 2 * FLOORZ
                v = _w2c(sc, cam, wp); xs.append(v.x); ys.append(1 - v.y)
        return [round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)] if xs else None
    wing_ = [o for o in MIRS if o.name.startswith(('mir_RS • original aerofoil', 'mir_RS • aerofoil fences', 'mir_RS • upright'))]
    hz = _w2c(sc, cam, Vector((-9.0, 1.0, 0.0)))
    cp = cam.matrix_world.translation; V = Vector((cp.x, cp.y, 2 * FLOORZ - cp.z)); hit = []
    for q in ((0.95, 1.6, 1.05), (-0.95, 1.6, 1.05), (0.95, 2.3, 1.36), (-0.95, 2.3, 1.36), (0.65, -0.7, 1.0), (-0.65, -0.7, 1.0), (0.6, 0.9, 1.30), (-0.6, 0.9, 1.30), (0.6, -0.2, 1.30), (-0.6, -0.2, 1.30)):
        dq = Vector(q) - V; tq = (4.6 - V.z) / dq.z; hq = V + dq * tq; hit.append((round(hq.x, 1), round(hq.y, 1)))
    print('[epic]   mirror sight lines past wing/roof reach z=4.6 at x %.1f..%.1f  y %.1f..%.1f ; robot box %s' % (min(h[0] for h in hit), max(h[0] for h in hit), min(h[1] for h in hit), max(h[1] for h in hit), box_(ROB, False)), flush=True)
    print('[epic] f%d %s lens %.1f  reflected car box %s  reflected wing box %s  engine box %s  far floor edge y %.3f' % (
        fr, tag, cd.lens, box_(MIRS, True), box_(wing_, True), box_([o for e_ in E_OBJS for o in meshes_under(e_) if not o.hide_render], False), 1 - hz.y), flush=True)


_vars = L_.arg('--epvars', '')
if not _vars:
    EP = ep_parse(L_.arg('--ep', ''))
    ep_key(EP, [f for f in sorted(state) if EP0 <= f <= EP3])
    print('[epic] camera window f%d-%d (full %d-%d):' % (EP0, EP3, EP1, EP2), EP, flush=True)
    for _f in (4792, 4812):
        if _f in state: ep_report(_f)
if _vars and stills:
    for _v in _vars.split(';'):
        _n, _s = _v.split(':'); _P = ep_parse(_s); ep_key(_P, [f for f in sorted(state) if EP0 <= f <= EP3])
        for fr in stills:
            ep_report(fr, _n)
            if '--norender' in L_.argv(): continue
            sc.frame_set(fr); sc.render.filepath = os.path.join(out, '%05d_%s' % (fr, _n)); sc.render.use_overwrite = True; bpy.ops.render.render(write_still=True)
    stills = []; sys.argv.append('--norender')                      # the variants were the job: mballet's own still/animation branch does nothing
