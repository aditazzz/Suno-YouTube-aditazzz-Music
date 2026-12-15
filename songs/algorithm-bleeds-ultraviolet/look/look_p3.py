"""Phase 3 shared look foundation (Dec 7 2026). Imported by every Phase 3 hook so the four chapters share ONE vocabulary.
Her spec: PHASE3_DIRECTION_dec7.md; brief: PHASE3_LOOKDEV_BRIEF_dec7.md section 3.
  - render: Cycles on the GPU, real reflections/refraction, 180-degree shutter, clamped indirect (no fireflies), OIDN denoise.
  - grade: ONE curve for the film: AgX, 'AgX - Medium High Contrast' (the paint was calibrated under it); per chapter only
    exposure and white balance (light colour) change. Grain is added at encode (grain_vf), never baked.
  - materials: neutral graphite / concrete / dark stone / glass / brushed aluminium / polished metal / asphalt; copper and gold
    only inside the phone. Ultraviolet belongs to the car and what it changes. Nothing glows that is not a light.
  - banned: emissive edge outlines, grid floors, bloom haze, lens flares, flat unshaded fills, wire stands, placeholder boxes.
Use:  sys.path.insert(0, '<film>/build/phase3/look'); import look_p3 as P3
"""
import bpy, math, os, json
from mathutils import Vector
D = bpy.data
FILM = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet'
PH = '~/Projects/deadletter-studio/assets/polyhaven'
CAR_DIR = FILM + '/build/phase3/car'

# palette (linear RGB). sRGB hex in comments for the look sheet.
GRAPHITE = (0.010, 0.010, 0.011)      # #1a1a1b
CONCRETE = (0.30, 0.29, 0.27)          # #959189
STONE_DARK = (0.022, 0.021, 0.020)     # #282725
BONE = (0.70, 0.67, 0.62)              # #dad5ce
BRONZE = (0.20, 0.11, 0.05)            # #7c5c3e
WARM = (1.0, 0.86, 0.70)               # ~3800 K practicals
DAY = (1.0, 0.97, 0.93)                # ~5600 K daylight, near neutral (keeps the paint true)
COOL = (0.86, 0.91, 1.0)               # ~7500 K rim / sky fill
AMBER = (1.0, 0.62, 0.18)              # the diagnostic accent


# ------------------------------------------------------------------ render and grade
def cycles(sc, spp=160, res=(1920, 1080), mblur=True, shutter=0.5, persistent=True, clamp_ind=4.0, noise=0.02):
    sc.render.engine = 'CYCLES'; c = sc.cycles
    c.device = 'GPU'
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
        for d in pr.devices: d.use = (d.type != 'CPU')   # GPU only: CPU+GPU hybrid crashed in image sampling (f3, Dec 7)
    except Exception as e: print('[p3] gpu', e)
    c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = noise
    c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    c.sample_clamp_direct = 0; c.sample_clamp_indirect = clamp_ind; c.blur_glossy = 0.6
    c.max_bounces = 10; c.glossy_bounces = 6; c.transmission_bounces = 10; c.transparent_max_bounces = 16
    c.caustics_reflective = False; c.caustics_refractive = False
    try: c.use_light_tree = True
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.use_motion_blur = mblur; sc.render.motion_blur_shutter = shutter
    sc.render.use_persistent_data = persistent
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.color_depth = '8'
    grade(sc)


def grade(sc, exposure=0.0, look='AgX - Medium High Contrast'):
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look; sc.view_settings.exposure = exposure; sc.view_settings.gamma = 1.0
    try: sc.display_settings.display_device = 'sRGB'
    except Exception: pass


def grain_vf(strength=5):
    """ffmpeg filter for the film grain added at encode (temporal, luma-weighted): one value for the whole film"""
    return f'noise=c0s={strength}:c0f=t+u'


# ------------------------------------------------------------------ materials
def _new(name):
    m = D.materials.get(name)
    if m: D.materials.remove(m)
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs[0])
    return m, nt, b


def _tex(nt, path, colour=True, scale=1.0, coords='Object'):
    if not os.path.exists(path): return None
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs[coords], mp.inputs['Vector'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(path, check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.25
    if not colour: t.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs[0], t.inputs[0]); return t


def ph_tex(name, kind):
    """path of a Poly Haven texture map already in assets/polyhaven/textures/<name>/ (kind: diff, rough, nor_gl)"""
    d = os.path.join(PH, 'textures', name)
    if not os.path.isdir(d): return ''
    for f in sorted(os.listdir(d)):
        if kind in f and f.lower().endswith(('.jpg', '.png', '.exr')): return os.path.join(d, f)
    return ''


def _noise(nt, scale=8.0, detail=8.0, lo=0.0, hi=1.0, coords='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs[coords], n.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi
    nt.links.new(n.outputs['Fac'], mr.inputs['Value']); return mr.outputs['Result']


def _bump(nt, b, height_socket, strength=0.2, dist=0.01):
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
    nt.links.new(height_socket, bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return bp


def _ph_material(name, tex, tint=(1, 1, 1), scale=1.0, rough_lo=0.3, rough_hi=0.9, bump=0.3, coords='Object'):
    m, nt, b = _new(name)
    d = _tex(nt, ph_tex(tex, 'diff'), True, scale, coords); r = _tex(nt, ph_tex(tex, 'rough'), False, scale, coords); n = _tex(nt, ph_tex(tex, 'nor_gl'), False, scale, coords)
    if d:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        nt.links.new(d.outputs[0], mx.inputs['A']); mx.inputs['B'].default_value = (*tint, 1); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*tint, 1)
    if r:
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough_lo; mr.inputs['To Max'].default_value = rough_hi
        nt.links.new(r.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    if n:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump; nt.links.new(n.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    return m, nt, b


def mat_concrete(name='P3_concrete', tone=CONCRETE, scale=0.5):
    """board-formed / cast concrete: Poly Haven concrete if present, else procedural; matte, fine relief"""
    if ph_tex('concrete_wall_006', 'diff'):
        m, nt, b = _ph_material(name, 'concrete_wall_006', tuple(t / 0.35 for t in tone), scale, 0.55, 0.95, 0.6); return m
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (*tone, 1); b.inputs['Roughness'].default_value = 0.85
    _bump(nt, b, _noise(nt, 40, 10), 0.15); return m


def mat_stone_polished(name='P3_stone', tone=STONE_DARK, rough=0.08, vein=0.25):
    """polished dark stone floor: near-black, low roughness with soft variation (real reflections, never a mirror grid)"""
    m, nt, b = _new(name)
    r = _noise(nt, 1.6, 6, rough * 0.6, rough * 2.2); nt.links.new(r, b.inputs['Roughness'])
    v = _noise(nt, 0.7, 12, 1 - vein, 1.0)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
    mx.inputs['A'].default_value = (*tone, 1); nt.links.new(v, mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Specular IOR Level'].default_value = 0.5; b.inputs['Coat Weight'].default_value = 0.3; b.inputs['Coat Roughness'].default_value = rough * 0.5
    return m


def mat_brushed_al(name='P3_brushed_al', tone=(0.62, 0.62, 0.63), rough=0.28, aniso=0.7):
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (*tone, 1); b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough; b.inputs['Anisotropic'].default_value = aniso
    tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 300
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 400); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], w.inputs['Vector'])
    _bump(nt, b, w.outputs['Fac'], 0.04, 0.002); return m


def mat_polished_metal(name='P3_polished', tone=(0.80, 0.80, 0.80), rough=0.06):
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (*tone, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = rough
    return m


def mat_cast_al(name='P3_cast_al', tone=(0.45, 0.45, 0.46)):
    """sand-cast / machined aluminium: metallic, rough with grain"""
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (*tone, 1); b.inputs['Metallic'].default_value = 1.0
    nt.links.new(_noise(nt, 120, 4, 0.32, 0.52), b.inputs['Roughness']); _bump(nt, b, _noise(nt, 300, 2), 0.05, 0.001); return m


def mat_graphite(name='P3_graphite', tone=GRAPHITE, rough=0.45):
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (*tone, 1); nt.links.new(_noise(nt, 20, 5, rough * 0.8, rough * 1.25), b.inputs['Roughness']); return m


def mat_glass(name='P3_glass', tint=(0.9, 0.93, 0.92), rough=0.0, ior=1.5):
    """real glass (Cycles refraction). Architectural glazing gets a faint green-grey absorption tint"""
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough; b.inputs['IOR'].default_value = ior; return m


def mat_bronze(name='P3_bronze', tone=BRONZE, rough=0.32):
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (*tone, 1); b.inputs['Metallic'].default_value = 1.0
    nt.links.new(_noise(nt, 30, 6, rough * 0.8, rough * 1.3), b.inputs['Roughness']); return m


def mat_asphalt(name='P3_asphalt', wet=0.0, scale=0.25):
    """asphalt: Poly Haven asphalt_02 if present; wet lowers roughness in puddle patches (reflections, not glow)"""
    m, nt, b = (_ph_material(name, 'asphalt_02', (0.55, 0.55, 0.56), scale, 0.55, 0.95, 0.8, 'Object') if ph_tex('asphalt_02', 'diff') else _new(name))
    if wet > 0:
        rr = b.inputs['Roughness']; src = rr.links[0].from_socket if rr.is_linked else None
        pud = _noise(nt, 0.35, 3, 0, 1); cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.45; cr.inputs['From Max'].default_value = 0.55
        nt.links.new(pud, cr.inputs['Value'])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; nt.links.new(cr.outputs['Result'], mx.inputs['Factor'])
        if src: nt.links.new(src, mx.inputs['A'])
        else: mx.inputs['A'].default_value = 0.8
        mx.inputs['B'].default_value = 0.04 + 0.2 * (1 - wet); nt.links.new(mx.outputs['Result'], rr)
    return m


def mat_copper(name='P3_copper', rough=0.22):
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (0.93, 0.55, 0.40, 1); b.inputs['Metallic'].default_value = 1.0
    nt.links.new(_noise(nt, 200, 4, rough * 0.7, rough * 1.5), b.inputs['Roughness']); return m


def mat_gold(name='P3_gold', rough=0.18):
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (1.0, 0.77, 0.34, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = rough; return m


def mat_soldermask(name='P3_soldermask', tone=(0.006, 0.010, 0.008)):
    """the board's dark satin solder mask with a clear coat over copper"""
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (*tone, 1); b.inputs['Roughness'].default_value = 0.35
    b.inputs['Coat Weight'].default_value = 0.8; b.inputs['Coat Roughness'].default_value = 0.12; return m


# ------------------------------------------------------------------ light
def softbox(sc, name, size, size_y, energy, loc, target, color=DAY, spread=180):
    l = D.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = size_y; l.energy = energy; l.color = color
    try: l.spread = math.radians(spread)
    except Exception: pass
    o = D.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def world_hdri(sc, path, strength=1.0, rot_z_deg=0.0, sat=1.0, tint=(1, 1, 1)):
    w = D.worlds.new('P3_world'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links; bg = N['Background']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_z_deg))
    t = N.new('ShaderNodeTexEnvironment'); t.image = D.images.load(path, check_existing=True)
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; mx.inputs['B'].default_value = (*tint, 1)
    L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); L.new(t.outputs[0], hs.inputs['Color']); L.new(hs.outputs[0], mx.inputs['A'])
    L.new(mx.outputs['Result'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength; return w


def world_flat(sc, color=(0.002, 0.002, 0.0025), strength=1.0):
    w = D.worlds.new('P3_world_flat'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*color, 1); bg.inputs['Strength'].default_value = strength; return w


def haze(sc, density=0.004, color=(0.8, 0.82, 0.85), anisotropy=0.3, size=200.0, center=(0, 0, 20)):
    """a volume box: atmospheric depth and visible shafts (Cycles volume). Density in 1/m."""
    me = D.meshes.new('P3_haze'); s = size / 2
    vs = [(-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s), (-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s)]
    me.from_pydata(vs, [], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    o = D.objects.new('P3_haze', me); sc.collection.objects.link(o); o.location = center
    m = D.materials.new('P3_haze'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = density; v.inputs['Color'].default_value = (*color, 1); v.inputs['Anisotropy'].default_value = anisotropy
    nt.links.new(v.outputs[0], nt.nodes['Material Output'].inputs['Volume']); me.materials.append(m)
    o.visible_shadow = False; return o


def haze_ok(sc, density=0.004, color=(0.8, 0.82, 0.85), anisotropy=0.3, size=200.0, center=(0, 0, 20), scale=None):
    """haze() with the box faces wound OUTWARD so Cycles actually renders the volume (round 2, Dec 7; haze() itself left as is
    because older scripts rely on it). scale=(sx, sy, sz) sets a non-cubic box. Every round 2 set uses this one."""
    o = haze(sc, density=density, color=color, anisotropy=anisotropy, size=size, center=center)
    me = o.data
    for poly in me.polygons:
        c = poly.center; n = poly.normal
        if n.dot(c) < 0:
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        break
    me.update()
    if scale: o.scale = scale
    return o


def kill_emission(skip=(), keep=(), log=True):
    """every non-light emissive surface off (outlines, grid seams, glowing trim) unless its material name contains a keep string"""
    n = 0
    for m in D.materials:
        if m.name in skip or any(k in m.name for k in keep) or not m.use_nodes: continue
        for nd in m.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                es = nd.inputs['Emission Strength']
                if es.is_linked:
                    for l in list(es.links): m.node_tree.links.remove(l)
                if es.default_value > 0: es.default_value = 0.0; n += 1
            elif nd.type == 'EMISSION':
                nd.inputs['Strength'].default_value = 0.0; n += 1
    if log: print('[p3] emission off on', n, 'nodes', flush=True)


# ------------------------------------------------------------------ the paint check: where the lit door is in frame
def door_probe(sc, cam=None, side=None, frame=None):
    """pixel box of the car's door panel (body_paint at the side facing the camera, mid door) for hue_check.py.
    Returns dict(x0, y0, x1, y1) in render pixels, or None if the door is off frame / facing away."""
    from bpy_extras.object_utils import world_to_camera_view
    cam = cam or sc.camera; root = D.objects.get('CAR_ROOT')
    if not root: return None
    M = root.matrix_world; cp = cam.matrix_world.translation
    best = None
    for sx in ((1, -1) if side is None else (side,)):
        n = (M.to_3x3() @ Vector((sx, 0, 0))).normalized(); c = M @ Vector((sx * 0.96, -0.25, 0.62))
        if (cp - c).dot(n) <= 0: continue
        pts = [M @ Vector((sx * 0.96, -0.25 + dy, 0.62 + dz)) for dy in (-0.28, 0.28) for dz in (-0.12, 0.12)]
        W, H = sc.render.resolution_x, sc.render.resolution_y; uv = [world_to_camera_view(sc, cam, p) for p in pts]
        if any(u.z <= 0 for u in uv): continue
        xs = [u.x * W for u in uv]; ys = [(1 - u.y) * H for u in uv]
        box = dict(x0=max(0, int(min(xs))), y0=max(0, int(min(ys))), x1=min(W, int(max(xs))), y1=min(H, int(max(ys))))
        if box['x1'] - box['x0'] > 6 and box['y1'] - box['y0'] > 6:
            area = (box['x1'] - box['x0']) * (box['y1'] - box['y0'])
            if not best or area > best[0]: best = (area, box)
    return best[1] if best else None


def write_probe(path, frame, box):
    d = json.load(open(path)) if os.path.exists(path) else {}
    d[str(frame)] = box; json.dump(d, open(path, 'w'), indent=0)
