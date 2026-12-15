"""Animatic V3, section A, 0-8 s: V2's garage glide (garage2.py: same set, same camera, same re-timing) around car_v3.
    Blender -b <A3>/car/car_v3.blend -P garage3.py -a -- [--fr a-b] [--test]     -> frames/garage3/#####.png (1280x720, Eevee, AgX as V2)
    Blender -b <A3>/car/car_v3.blend -P garage3.py -- --stills a,b,c             -> frames/garage3_test"""
import bpy, bmesh, os, sys, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = '~/Projects/deadletter-studio'; PH = os.path.join(ROOT, 'assets', 'polyhaven')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
TEST = '--test' in argv; D = bpy.data; C = bpy.context; sc = C.scene
F0, F1 = 0, 240
# V3: the car is car_v3, untouched (one Ultraviolet paint, one wing, its own glass, centre-locks, PCCB): nothing of it is edited here
sys.path.insert(0, '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/phase3/car'); car_v3 = __import__(os.environ.get('CARMOD', 'car_p3')); print('[c2] car module', car_v3.__name__, flush=True)   # cut2: CARMOD=car_p4 (with car_p4.blend) once CAR_P4_READY
CAR = car_v3.setup()
# ------------------------------------------------------------------ materials
def mat(name, col, rough=0.5, metal=0.0, coat=0.0):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; return m
def tex_mat(name, folder, scale=1.0, tint=None, rough_mul=1.0):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; T = os.path.join(PH, 'textures', folder)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    for f in sorted(os.listdir(T)):
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = D.images.load(os.path.join(T, f)); im.projection = 'BOX'; im.projection_blend = 0.3; nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        if '_diff' in f:
            src = im.outputs['Color']
            if tint:
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; mx.inputs['B'].default_value = (*tint, 1); nt.links.new(src, mx.inputs['A']); src = mx.outputs['Result']
            nt.links.new(src, b.inputs['Base Color'])
        elif '_rough' in f: im.image.colorspace_settings.name = 'Non-Color'; nt.links.new(im.outputs['Color'], b.inputs['Roughness'])
        elif '_nor' in f:
            im.image.colorspace_settings.name = 'Non-Color'; nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6; nt.links.new(im.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m
YEL = mat('racing_yellow_enamel', (0.85, 0.55, 0.02), 0.22, 0.0, 0.6)
RED = mat('deep_red_enamel', (0.32, 0.012, 0.015), 0.28, 0.0, 0.5)
REDCLOTH = tex_mat('red_rag', 'rough_linen', 3.0, tint=(0.75, 0.05, 0.05))
STEEL = mat('steel', (0.62, 0.62, 0.64), 0.22, 1.0); BLACK = mat('black_rubber', (0.02, 0.02, 0.022), 0.6)
COVER = tex_mat('car_cover', 'rough_linen', 2.0, tint=(0.33, 0.33, 0.35))
def box(name, lo, hi, m, bevel=0.004, parent=None):
    lo, hi = Vector(lo), Vector(hi); bpy.ops.mesh.primitive_cube_add(size=1, location=tuple((lo + hi) / 2)); o = C.active_object; o.name = name; o.scale = tuple(hi - lo)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if bevel: bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3
    return o
def cyl(name, loc, r, depth, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=32); o = C.active_object; o.name = name; o.data.materials.append(m); return o
# ------------------------------------------------------------------ the garage
floor = tex_mat('floor', 'brushed_concrete_03', 0.6, tint=(0.85, 0.82, 0.78))
bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, 0)); C.active_object.data.materials.append(floor)
wallm = tex_mat('wall', 'painted_plaster_wall', 0.5, tint=(0.80, 0.78, 0.74))
for loc, rot in (((3.4, 0, 2), (math.pi / 2, 0, math.pi / 2)), ((0, 3.6, 2), (math.pi / 2, 0, 0)), ((-3.0, 0, 2), (math.pi / 2, 0, math.pi / 2))):
    bpy.ops.mesh.primitive_plane_add(size=8, location=loc, rotation=rot); C.active_object.data.materials.append(wallm)
# racing-yellow tool chest (against the right wall, ahead of the car), drawers with steel pulls
cx0, cx1, cy0, cy1 = 2.75, 3.35, -3.1, -1.9
box('chest', (cx0, cy0, 0.08), (cx1, cy1, 1.05), YEL, 0.01)
for i in range(7):
    z0 = 0.16 + i * 0.125; box(f'drawer_gap{i}', (cx0 - 0.004, cy0 + 0.03, z0), (cx0 + 0.01, cy1 - 0.03, z0 + 0.006), BLACK, 0)
    box(f'pull{i}', (cx0 - 0.03, cy0 + 0.25, z0 + 0.05), (cx0 - 0.005, cy1 - 0.25, z0 + 0.07), STEEL, 0.004)
for y in (cy0 + 0.06, cy1 - 0.06):
    for x in (cx0 + 0.06, cx1 - 0.06): cyl('caster', (x, y, 0.045), 0.04, 0.03, BLACK, (0, math.pi / 2, 0))
box('chest_top', (cx0 - 0.01, cy0 - 0.01, 1.05), (cx1 + 0.01, cy1 + 0.01, 1.08), BLACK, 0.006)
# deep-red floor jack (low chassis, long handle, saddle) by the front wheel
jx, jy = 1.55, -1.95
box('jack_frame', (jx - 0.14, jy - 0.30, 0.05), (jx + 0.14, jy + 0.30, 0.17), RED, 0.012)
box('jack_arm', (jx - 0.05, jy - 0.42, 0.12), (jx + 0.05, jy - 0.05, 0.22), RED, 0.01)
cyl('jack_saddle', (jx, jy - 0.44, 0.24), 0.06, 0.04, STEEL)
h = cyl('jack_handle', (jx + 0.0, jy + 0.62, 0.42), 0.018, 0.95, RED, (math.radians(-58), 0, 0))
for dx, dy in ((-0.12, -0.25), (0.12, -0.25), (-0.12, 0.25), (0.12, 0.25)): cyl('jack_wheel', (jx + dx, jy + dy, 0.045), 0.045, 0.03, STEEL, (0, math.pi / 2, 0))
# the red creeper beside the car, a red rag on it
kx, ky = 1.42, -0.45
box('creeper_deck', (kx - 0.24, ky - 0.52, 0.07), (kx + 0.24, ky + 0.52, 0.10), RED, 0.02)
box('creeper_head', (kx - 0.18, ky - 0.50, 0.10), (kx + 0.18, ky - 0.32, 0.14), RED, 0.03)
for dx in (-0.2, 0.2):
    for dy in (-0.45, 0.45): cyl('creeper_caster', (kx + dx, ky + dy, 0.035), 0.03, 0.025, BLACK, (0, math.pi / 2, 0))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=40, size=0.42, location=(kx + 0.05, ky + 0.15, 0.106)); rag = C.active_object; rag.data.materials.append(REDCLOTH)
dm = rag.modifiers.new('wrinkle', 'DISPLACE'); tx = D.textures.new('wr', 'CLOUDS'); tx.noise_scale = 0.05; dm.texture = tx; dm.strength = 0.03; rag.rotation_euler.z = 0.5
rag.modifiers.new('sol', 'SOLIDIFY').thickness = 0.003
# a work light on a stand
cyl('worklight_pole', (2.1, 1.7, 0.6), 0.012, 1.2, BLACK); wl = box('worklight_head', (2.0, 1.62, 1.18), (2.2, 1.78, 1.32), YEL, 0.01)
# the cover, pulled back over the rear half (shrink-wrapped to the body, its front edge rolled)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=50, size=1, location=(0, 1.55, 1.5)); cov = C.active_object; cov.scale = (2.6, 2.0, 1); bpy.ops.object.transform_apply(scale=True)
sw = cov.modifiers.new('wrap', 'SHRINKWRAP'); sw.target = D.objects['body_paint']; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.offset = 0.025
cl = cov.modifiers.new('drape', 'DISPLACE'); tx2 = D.textures.new('drape', 'CLOUDS'); tx2.noise_scale = 0.25; cl.texture = tx2; cl.strength = 0.03
cov.modifiers.new('sm', 'SMOOTH').iterations = 6; cov.modifiers.new('sol', 'SOLIDIFY').thickness = 0.006; cov.data.materials.append(COVER)
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=2.1, location=(0, 0.56, 1.22), rotation=(0, math.pi / 2, 0)); roll = C.active_object; roll.data.materials.append(COVER)
sw2 = roll.modifiers.new('wrap', 'SHRINKWRAP'); sw2.target = D.objects['body_paint']; sw2.wrap_method = 'PROJECT'; sw2.use_negative_direction = True; sw2.use_project_z = True; sw2.offset = 0.06
# ------------------------------------------------------------------ light: warm daylight through the open door (front), a cool overhead tube, the work light
sun = D.lights.new('sun', 'SUN'); sun.energy = 3.2; sun.color = (1.0, 0.84, 0.66); sun.angle = math.radians(2.5)
so = D.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(68), 0, math.radians(200))
ar = D.lights.new('overhead', 'AREA'); ar.shape = 'RECTANGLE'; ar.size = 2.4; ar.size_y = 0.12; ar.energy = 220; ar.color = (0.92, 0.96, 1.0)
ao = D.objects.new('overhead', ar); sc.collection.objects.link(ao); ao.location = (0.8, 0.0, 3.0)
fill = D.lights.new('door_fill', 'AREA'); fill.size = 4.0; fill.energy = 380; fill.color = (1.0, 0.9, 0.78)
fo = D.objects.new('door_fill', fill); sc.collection.objects.link(fo); fo.location = (1.0, -4.5, 1.6); fo.rotation_euler = (math.radians(90), 0, 0)
wsp = D.lights.new('worklight', 'SPOT'); wsp.energy = 90; wsp.color = (1.0, 0.75, 0.45); wsp.spot_size = math.radians(80)
wso = D.objects.new('worklight', wsp); sc.collection.objects.link(wso); wso.location = (2.1, 1.6, 1.22); wso.rotation_euler = (Vector((1.2, -0.4, 0.1)) - wso.location).to_track_quat('-Z', 'Y').to_euler()
w = D.worlds.new('garage'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = D.images.load(os.path.join(PH, 'hdris', 'kloppenheim_07_4k.hdr')); nt.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.35
# ------------------------------------------------------------------ the camera glide (low, continuous)
cd = D.cameras.new('cam'); cd.sensor_width = 36; cd.clip_start = 0.01; cam = D.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0
KEYS = [  # frame, position, look-at, lens
    (0,   (2.30, -3.05, 0.62), (2.75, -2.55, 0.55), 50.0),
    (45,  (2.25, -2.35, 0.48), (2.75, -2.05, 0.40), 50.0),
    (80,  (2.05, -1.95, 0.30), (1.60, -1.95, 0.16), 45.0),
    (115, (1.95, -1.10, 0.24), (1.45, -0.55, 0.10), 40.0),
    (150, (1.70, -1.25, 0.38), (0.86, -1.10, 0.34), 40.0),
    (185, (1.80, -0.40, 0.62), (0.96, 0.10, 0.62), 40.0),
    (212, (1.30, 0.10, 0.96), (0.80, 0.18, 1.00), 40.0),
    (232, (0.98, 0.16, 1.00), (0.74, 0.18, 1.01), 40.0),
    (240, (0.93, 0.165, 1.00), (0.70, 0.18, 1.01), 40.0)]
def catmull(t):
    ts = [k[0] for k in KEYS]
    if t >= ts[-1]: return [Vector(KEYS[-1][1]), Vector(KEYS[-1][2]), KEYS[-1][3]]
    j = max(i for i, x in enumerate(ts) if x <= t); j = min(j, len(KEYS) - 2); u = (t - ts[j]) / (ts[j + 1] - ts[j])
    out = []
    for i in (1, 2, 3):
        P = [KEYS[max(0, min(len(KEYS) - 1, n))][i] for n in (j - 1, j, j + 1, j + 2)]
        if isinstance(P[0], float): out.append(P[1] + (P[2] - P[1]) * (u * u * (3 - 2 * u))); continue
        P = [Vector(p) for p in P]; m1 = (P[2] - P[0]) * 0.5; m2 = (P[3] - P[1]) * 0.5
        out.append(P[1] * (2 * u ** 3 - 3 * u ** 2 + 1) + m1 * (u ** 3 - 2 * u ** 2 + u) + P[2] * (-2 * u ** 3 + 3 * u ** 2) + m2 * (u ** 3 - u ** 2))
    return out
cam.rotation_mode = 'QUATERNION'
# Dec 5: the glide is re-timed (same path): the bare floor between the yellow chest and the red jack (path time 50-70) is crossed in a quick
# move that lands on the red on the beat at frame 63 (2.09 s); the time it saves goes to the red jack and creeper. Monotone cubic through RT.
RT = [(0, 0.0), (50, 46.0), (62, 72.0), (120, 120.0), (240, 240.0)]
def retime(o):
    ts = [k[0] for k in RT]
    if o >= ts[-1]: return RT[-1][1]
    j = max(i for i, x in enumerate(ts) if x <= o); j = min(j, len(RT) - 2); h = ts[j + 1] - ts[j]; u = (o - ts[j]) / h
    def tang(i):
        if i <= 0: return (RT[1][1] - RT[0][1]) / (ts[1] - ts[0])
        if i >= len(RT) - 1: return (RT[-1][1] - RT[-2][1]) / (ts[-1] - ts[-2])
        d0 = (RT[i][1] - RT[i - 1][1]) / (ts[i] - ts[i - 1]); d1 = (RT[i + 1][1] - RT[i][1]) / (ts[i + 1] - ts[i]); return 2 * d0 * d1 / (d0 + d1)
    m1, m2 = tang(j) * h, tang(j + 1) * h; p1, p2 = RT[j][1], RT[j + 1][1]
    return p1 * (2 * u ** 3 - 3 * u ** 2 + 1) + m1 * (u ** 3 - 2 * u ** 2 + u) + p2 * (-2 * u ** 3 + 3 * u ** 2) + m2 * (u ** 3 - u ** 2)
# Cut 2 (refine_A, Dec 11): the first 2.5 s re-staged. Frame 0 is a readable photograph of the three garage colours (the Ultraviolet nose
# and its yellow caliper, the red jack, the racing-yellow chest) from low at the door, the morning light from the door side; a slow push,
# then the glide swings round onto the red jack and hands over to Cut 1's path at frame 75 (velocity matched through the key at 90).
_c2 = arg('--c2keys')
def _cat(keys, t):
    ts = [k[0] for k in keys]
    if t >= ts[-1]: return [Vector(keys[-1][1]), Vector(keys[-1][2]), keys[-1][3]]
    j = max(i for i, x in enumerate(ts) if x <= t); j = min(j, len(keys) - 2); u = (t - ts[j]) / (ts[j + 1] - ts[j])
    out = []
    for i in (1, 2, 3):
        P = [keys[max(0, min(len(keys) - 1, n))][i] for n in (j - 1, j, j + 1, j + 2)]
        if isinstance(P[0], float): out.append(P[1] + (P[2] - P[1]) * (u * u * (3 - 2 * u))); continue
        P = [Vector(p) for p in P]; T_ = [ts[max(0, min(len(keys) - 1, n))] for n in (j - 1, j, j + 1, j + 2)]; h_ = T_[2] - T_[1]
        m1 = (P[2] - P[0]) / max(1e-6, T_[2] - T_[0]) * h_; m2 = (P[3] - P[1]) / max(1e-6, T_[3] - T_[1]) * h_
        if j == 0: m1 = Vector((0, 0, 0))        # the opening starts at rest (a held photograph that begins to breathe)
        out.append(P[1] * (2 * u ** 3 - 3 * u ** 2 + 1) + m1 * (u ** 3 - 2 * u ** 2 + u) + P[2] * (-2 * u ** 3 + 3 * u ** 2) + m2 * (u ** 3 - u ** 2))
    return out
HAND = 75
def _old(o): return catmull(retime(o))
_o75, _o90 = _old(HAND), _old(90)
NK = [(0, (0.15, -4.45, 0.44), (1.80, -1.80, 0.47), 32.0), (34, (0.30, -4.28, 0.43), (1.80, -1.80, 0.44), 33.0),
      (60, (1.40, -3.30, 0.40), (1.30, -1.70, 0.24), 35.0)]
if _c2:
    import json as _js; NK = [tuple(k) for k in _js.loads(open(_c2).read())]
NK = NK + [(HAND, tuple(_o75[0]), tuple(_o75[1]), _o75[2]), (90, tuple(_o90[0]), tuple(_o90[1]), _o90[2])]
def campose(o): return _old(o) if o >= HAND else _cat(NK, o)
for fr in range(F0, F1 + 1):
    p, g, lens = campose(fr); f_ = (g - p).normalized(); r_ = f_.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f_)
    cam.location = p; cam.rotation_quaternion = Matrix((r_, u_, -f_)).transposed().to_quaternion(); cd.lens = lens; cd.dof.focus_distance = (g - p).length
    cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_quaternion', frame=fr); cd.keyframe_insert('lens', frame=fr); cd.dof.keyframe_insert('focus_distance', frame=fr)
# ------------------------------------------------------------------ render (Eevee proxy with raytraced reflections)
fa = arg('--fr'); a_, b_ = (F0, F1) if not fa else map(int, fa.split('-'))
sc.frame_start, sc.frame_end, sc.frame_step = a_, b_, int(arg('--step', '1'))
sc.render.engine = 'BLENDER_EEVEE'; ee = sc.eevee
for k, v in (('taa_render_samples', 12 if TEST else 24), ('use_raytracing', True), ('use_shadows', True), ('use_gtao', True)):
    try: setattr(ee, k, v)
    except Exception as ex: print('eevee', k, ex)
try: ee.ray_tracing_options.resolution_scale = '2'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100; sc.render.fps = 30
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.4
sc.render.use_overwrite = '--overwrite' in argv                       # resumable: an interrupted job picks up where it stopped
st = arg('--stills'); out = os.path.join(HERE, arg('--frdir', 'frames') if not st else 'stills' + arg('--tag', '')); os.makedirs(out, exist_ok=True); sc.render.filepath = os.path.join(out, '#####')
exec(open(os.path.join(HERE, 'hook_epic.py')).read())   # Phase 3 look layer
print('[garage3] READY', a_, b_, flush=True)
if '--dry' in argv: print('[garage3] DRY ok', flush=True); sys.exit(0)
try: car_v3.assert_car(); print('[garage3] car_v3 assert ok', flush=True)
except Exception as ex: print('[garage3] car_v3 assert:', ex, flush=True)
if st:
    for f_ in [int(x) for x in st.split(',')]:
        sc.frame_set(f_); sc.render.filepath = os.path.join(out, f'{f_:05d}'); bpy.ops.render.render(write_still=True); print('[garage3] still', f_, flush=True)
