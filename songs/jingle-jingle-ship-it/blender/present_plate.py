"""present_plate.py: the hero present (her note f702/f865: "The present should be bigger and more interesting we can't read what it says").
A big box in deep red paper printed with gold dots, a wide gold satin ribbon round it both ways, a big upright bow, and a large cream gift tag
(brass eyelet, red-and-white baker's twine tied to the ribbon) hanging flat on its front, BLANK so the film letters it big and sharp.
Transparent 2400 x 2400 RGBA, three-quarter view from a little above. Writes <out>.png + <out>.json (boxes; tag corners for a perspective warp).
Run from the studio root: BN_OUT=... tools/gpuq.sh aiwfc_v2_present Blender -b -P cast_v2_work/present/present_plate.py"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
FILM = os.environ.get('JJ_FILM', os.path.abspath('songs/all-i-want-for-christmas')); sys.path.insert(0, os.path.join(FILM, 'cast_v2_work'))
bpy.ops.wm.read_factory_settings(use_empty=True)
import xmaslib as X
D = bpy.data; sc = bpy.context.scene
OUT = os.environ.get('BN_OUT', os.path.join(FILM, 'cast_v2_work/present/out/present.png')); SPP = int(os.environ.get('BN_SPP', '128')); RESX = int(os.environ.get('BN_RES', '2400'))
w, d, h = .44, .36, .30
X.PAPERS[0] = ((.22, .004, .010), (.72, .46, .10))
X.pbr('X2_rib_714509', (.72, .46, .10), rough=.22, metal=.75, sheen=.4, coat=.4)
objs = X.present2('P_box', (0, 0, 0), (w, d, h), 0.0, 0, bow_k=.215)
# the tag: a cream card with rounded corners hanging on the front face, a brass eyelet, twine up to the ribbon
tw, th = .215, .128; lean = math.radians(-4); tilt = math.radians(-6)
card = D.meshes.new('P_tag'); V = []; nr = 6; r = .014
cs = [(tw / 2 - r, th / 2 - r), (-tw / 2 + r, th / 2 - r), (-tw / 2 + r, -th / 2 + r), (tw / 2 - r, -th / 2 + r)]
for k, (cx, cz) in enumerate(cs):
    for i in range(nr + 1):
        a = math.pi / 2 * k + math.pi / 2 * i / nr; V.append((cx + r * math.cos(a), cz + r * math.sin(a)))
n = len(V); verts = [(x, -.0012, z) for x, z in V] + [(x, .0012, z) for x, z in V]
faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
card.from_pydata(verts, [], faces); card.update()
cm = X.pbr('P_card', (.86, .80, .66), rough=.85); card.materials.append(cm)
# uv: the card face maps 0..1 (front face = -y)
uv = card.uv_layers.new()
for li, l in enumerate(card.loops):
    x, y, z = verts[l.vertex_index]; uv.data[li].uv = ((x + tw / 2) / tw, (z + th / 2) / th)
tag = D.objects.new('P_tag', card); X.coll().objects.link(tag)
tc = Vector((-.035, -d / 2 - .012, h * .44))
M = Matrix.Translation(tc) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Rotation(lean, 4, 'X'); tag.matrix_world = M
corners_w = [M @ Vector((sx * tw / 2, -.0013, sz * th / 2)) for (sx, sz) in ((-1, 1), (1, 1), (1, -1), (-1, -1))]      # TL, TR, BR, BL as seen from the front
hole = M @ Vector((-tw / 2 + .020, -.0014, th / 2 - .020))
bpy.ops.mesh.primitive_torus_add(major_radius=.0065, minor_radius=.0018, location=hole, major_segments=28, minor_segments=10)
ey = bpy.context.active_object; ey.name = 'P_eyelet'; ey.rotation_euler = (math.pi / 2 + lean, tilt, 0); ey.data.materials.append(X.pbr('P_brass', (.80, .58, .25), rough=.25, metal=1.0))
# twine: from the hole up over the box's front edge to the ribbon crossing on top
top_front = Vector((0.0, -d / 2 - .002, h + .004)); knot = Vector((0.0, -.02, h + .012))
P = [hole.lerp(top_front, t) + Vector((0, -.006 * math.sin(math.pi * t), 0)) for t in np.linspace(0, 1, 10)] + [top_front.lerp(knot, t) for t in np.linspace(.2, 1, 4)]
A = X.Acc(); X.tube_into(A, P, .0016, 8, cap=False); tw_m = X.pbr('P_twine', (.62, .04, .05), rough=.7); A.make('P_twine', [tw_m])
# camera, light, film
cd = D.cameras.new('P_cam'); cam = D.objects.new('P_cam', cd); sc.collection.objects.link(cam); cam.location = (.62, -1.55, .78)
cam.rotation_euler = (Vector((0.02, 0, .20)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 58; sc.camera = cam
def light(nm, kind, loc, e, col, size, aim):
    L = D.lights.new(nm, kind); L.energy = e; L.color = col
    if kind == 'AREA': L.size = size
    o = D.objects.new(nm, L); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
light('P_key', 'AREA', (-1.1, -1.3, 1.5), 140, (1.0, .88, .74), 1.4, (0, 0, .2))
light('P_fill', 'AREA', (1.4, -1.0, .6), 40, (.75, .82, 1.0), 1.6, (0, 0, .2))
light('P_rim', 'AREA', (.4, 1.2, 1.2), 90, (1.0, .78, .55), 1.0, (0, 0, .3))
light('P_top', 'AREA', (0, -.2, 1.6), 25, (1.0, .95, .9), 1.0, (0, 0, .3))
wd = D.worlds.new('P_w'); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs['Color'].default_value = (.05, .055, .07, 1); wd.node_tree.nodes['Background'].inputs['Strength'].default_value = .6; sc.world = wd
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RESX; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.refresh_devices() if hasattr(pr, 'refresh_devices') else pr.get_devices()
    pr.kernel_optimization_level = 'OFF'; pr.metalrt = 'OFF'
    for dv in pr.devices: dv.use = (dv.type == 'METAL')
    sc.cycles.device = 'GPU'
except Exception as ex: print('gpu', ex)
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as w2c
def px(p): v = w2c(sc, cam, Vector(p)); return [round(v.x * RESX, 1), round((1 - v.y) * RESX, 1)]
pts = [o.matrix_world @ Vector(c) for o in D.objects if o.type == 'MESH' for c in o.bound_box]
q = [px(p) for p in pts]; box = [int(min(a[0] for a in q)), int(min(a[1] for a in q)), int(max(a[0] for a in q)) + 1, int(max(a[1] for a in q)) + 1]
tc_px = [px(p) for p in corners_w]; tb = [int(min(a[0] for a in tc_px)), int(min(a[1] for a in tc_px)), int(max(a[0] for a in tc_px)) + 1, int(max(a[1] for a in tc_px)) + 1]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(dict(res=[RESX, RESX], present=box, tag_blank=tb, tag_corners_TL_TR_BR_BL=tc_px, tag_size_m=[tw, th], box_m=[w, d, h]), open(OUT[:-4] + '.json', 'w'), indent=1)
print('FACTS', open(OUT[:-4] + '.json').read())
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('wrote', OUT)
