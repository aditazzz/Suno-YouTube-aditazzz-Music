"""living.py <room|probe|neutral|hope|hug|point>: cast plate 6, her living room from Rate Limited (the locked room: songs/run-it/blender/jobs/blrl5_a1's
still builder + aptlook7.apply, read only: the white Cloud sofa, the aubergine wall, her window) dressed for Christmas (a lit tree, two stockings, fairy
lights, a wall calendar with a BLANK page), her on the sofa in the bow sweater with the laptop, Claude beside her. One camera for every variant.
  room     builds the room once (7 minutes on the CPU), dresses it, saves cast_work/living/room.blend (+ room.json); every variant opens that file
  neutral  both to camera, then (same build) living_deadpan: Claude's head turned to her, deadpan
  hope     she looks at Claude, hopeful        hug  she hugs him        point  she points at him ("Stay in your lane!")
  probe    room.blend as it is (layout check)
  shocked  plate 7, close on her: hands to her cheeks, the unwrapped present in her lap     pleased  the same, a small pleased smile to camera
  flat     plate 7, her_deadpan: medium close, a flat look to camera
Run from the studio root: BN_OUT=<dir>/living_<v>.png tools/gpuq.sh aiwfc_cast_living_<v> Blender -b -P cast_work/living/living.py -- <v>
Env: BN_PCT, BN_SPP, BN_OUT, BN_DRY, BN_CPU, BN_HAIRK, BN_FUZZK, BN_K (json overrides of K)."""
import bpy, os, sys, math, json, time, random, traceback
import numpy as np
from mathutils import Vector, Matrix
FILM = os.environ.get('JJ_FILM', os.path.abspath('songs/all-i-want-for-christmas')); HERE = os.path.join(FILM, 'cast_work/living'); V2 = os.path.join(FILM, 'cast_v2_work')
sys.path.insert(0, os.path.join(FILM, 'cast_work')); sys.path.insert(0, V2)
import castlib as C
from castlib import wb, wbrig, D, rad, log, upd, tube, FACTS
MODE = C.MODE if C.MODE in ('room', 'probe', 'neutral', 'hope', 'hug', 'point', 'shocked', 'pleased', 'flat', 'wide') else 'neutral'
import xmaslib as X, earrings as ER
CLOSE = MODE in ('shocked', 'pleased', 'flat')          # plate 7: her alone, close, in the same room (her_shocked, its pleased variant, her_deadpan)
CAMS = dict(shocked=((-0.60, -1.50, 0.98), (0.87, -1.56, 0.915), 37.0, 4.0), pleased=((-0.60, -1.50, 0.98), (0.87, -1.56, 0.915), 37.0, 4.0), flat=((-0.52, -1.56, 1.03), (0.87, -1.60, 1.005), 50.0, 3.5))
K = dict(cam=(-1.46, -2.08, 0.90), aim=(1.52, -2.02, 0.94), lens=31.0, fstop=5.6, her=(0.87, -1.74), him_dy=-0.47, him_x=1.07, tree=(1.66, -3.22), wall_x=2.07)
K.update(json.loads(os.environ.get('BN_K', '{}')))
os.environ.setdefault('RL5_STILL', ''); os.environ['APT7_SIGN3D'] = 'hide'
RES = (1920, 1080); C.RES = RES; PCT = C.PCT; SPP = C.SPP
BLEND = os.path.join(HERE, 'room.blend'); RJSON = os.path.join(HERE, 'room.json'); ARTDIR = os.path.join(HERE, 'art')
LIB = os.path.join(C.ROOT, 'library/universe/sheets/entries')
SUBS = dict(afaf_hair='asking-for-a-friend__robot-face-close', afaf_porsche='asking-for-a-friend__gt3rs-close', aislop_fable='ai-slop-city-fable__window-tower-night',
            aislop_tower='ai-slop-city-fable__slop-tower-letters', mirror_face='algorithm-bleeds-ultraviolet__girl-white-car', mirror_hall='look-what-i-can-do__city-windows-spell',
            next_answer_c='great-idea-ted-v3__thinking-pill', next_conf='asking-for-a-friend__valuation-counter', ragna_elon='look-what-i-can-do__claude-robot-head',
            ragna_oars='algorithm-bleeds-ultraviolet__christmas-lights-gt3', ted_page='great-idea-ted-v3__meeting-minutes-board', x_slopcore='look-what-i-can-do__linkedin-profile-card')
EXACT = dict(blk_push='songs/rate-limited/workers/rl7_art_r3/src/blk_push.png', blk_square='songs/rate-limited/workers/rl7_art_r3/src/blk_square.png',
             runit_boombox='songs/rate-limited/workers/rl7_art_r3/src/runit_boombox.png', syc_neon='songs/rate-limited/workers/rl7_art_r3/src/syc_neon.png',
             lwicd_billboard='songs/rate-limited/workers/rl7_tvprint/art/lwicd_billboard.png')


def make_print(base, out, aspect):
    """a print for a gallery frame whose own file is gone from disk: the same film's frame from the library (or the print's own source), centre-cropped to the frame's window"""
    src = os.path.join(C.ROOT, EXACT[base]) if base in EXACT else os.path.join(LIB, SUBS.get(base, 'look-what-i-can-do__city-window-mosaic') + '.jpg')
    if not os.path.exists(src): src = os.path.join(LIB, 'look-what-i-can-do__city-window-mosaic.jpg')
    img = D.images.load(src); w, h = img.size; px = np.array(img.pixels[:], 'f').reshape(h, w, 4)
    if w / h > aspect: cw = int(round(h * aspect)); x0 = (w - cw) // 2; crop = px[:, x0:x0 + cw]
    else: ch = int(round(w / aspect)); y0 = (h - ch) // 2; crop = px[y0:y0 + ch]
    new = D.images.new('print_' + base, crop.shape[1], crop.shape[0]); new.pixels = crop.ravel(); new.filepath_raw = out; new.file_format = 'PNG'; new.save(); D.images.remove(img)
    log('print made:', base, '<-', os.path.relpath(src, C.ROOT), crop.shape[1], 'x', crop.shape[0])


def art_fallback(AL):
    ff0 = AL.framed_fixed; os.makedirs(ARTDIR, exist_ok=True); made = []
    def ff(name, wall_pt, R, Up, Nv, W_, H_, key, kind, matb=.03, fw=.02, *a, **k):
        path = key if os.path.isabs(key) else os.path.join(AL.ART2, key + '.png')
        if not os.path.exists(path) and not os.path.isabs(key): path = os.path.join(AL.ART3, key + '.png')
        if not os.path.exists(path):
            base = os.path.splitext(os.path.basename(path))[0]; sub = os.path.join(ARTDIR, base + '.png')
            if not os.path.exists(sub): make_print(base, sub, max(W_ - 2 * (matb + fw), .05) / max(H_ - 2 * (matb + fw), .05))
            key = sub; made.append(base)
        return ff0(name, wall_pt, R, Up, Nv, W_, H_, key, kind, matb, fw, *a, **k)
    AL.framed_fixed = ff; return made


def boxw(o):
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]; return [round(min(p[i] for p in P), 3) for i in range(3)], [round(max(p[i] for p in P), 3) for i in range(3)]


# ================================================================================================ stage 1: the room
def dress(sc):
    """Christmas in her living room. The wall is at x = wall_x, faces -X; the camera looks along +X, so screen right is -Y."""
    wx = K['wall_x']; rng = random.Random(6); out = {}
    for o in D.objects:                                                        # out: the parcel pile, the lamp and its drum table (the tree stands there)
        if o.name.startswith(('HER_PILE', 'RL4_lamp', 'RL4_side_')): o.hide_render = True; o.hide_viewport = True
    # the tree: a clump of Poly Haven firs (CC0) in a wicker basket, warm bulbs, red and gold baubles, a gold star
    tx, ty = K['tree']; firs = [o for o in C.gltf('fir_sapling') if o.type == 'MESH']; firs.sort(key=lambda o: o.name); warm = C.emit('LV_bulb', (1.0, .62, .28), 30.0); P = []; tops = []
    for i, (src, s, rz) in enumerate(((firs[0], 2.45, 20), (firs[1], 2.75, 150), (firs[2], 3.05, 265), (firs[0], 1.9, 200))):
        c = sum((src.matrix_world @ Vector(cn) for cn in src.bound_box), Vector()) / 8; zmin = min((src.matrix_world @ Vector(cn)).z for cn in src.bound_box)
        o = src.copy(); bpy.context.scene.collection.objects.link(o); wb.col_link(o, 'SET'); o.parent = None; o.name = f'LV_tree_{i}'
        o.matrix_world = Matrix.Translation((tx, ty, 0.20)) @ Matrix.Rotation(rad(rz), 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-c.x, -c.y, -zmin)) @ src.matrix_world; upd()
        me = o.data; idx = rng.sample(range(len(me.vertices)), min(len(me.vertices), 500)); tops.append(max((o.matrix_world @ Vector(cn)).z for cn in o.bound_box))
        for j in idx:
            p = o.matrix_world @ me.vertices[j].co
            if p.z > 0.42 and p.x < wx - .06 and all((p - Vector(q)).length > .085 for q in P): P.append(tuple(p))
    for f in firs: D.objects.remove(f, do_unlink=True)
    C.bulbs('LV_tree_lights', P[::2], .011, warm)
    red = wb.mat('LV_bauble_red', (0.42, 0.012, 0.016), rough=.16, coat=1.0); gold = wb.mat('LV_bauble_gold', (0.83, 0.58, 0.22), rough=.22, metal=1.0)
    for i, p in enumerate(P[1::2][:34]): wb.sph(f'LV_bauble{i}', rng.choice((.026, .030, .034)), (p[0], p[1], p[2] - .035), red if i % 2 else gold, seg=24)
    top = max(tops); out['tree_top'] = round(top, 3)
    st = wb.cyl('LV_star', .055, .012, (tx, ty, top + .03), gold, 5, .002, rot=(0, rad(90), 0)); st.scale = (1, 1, 1)
    wb.cyl('LV_basket', .21, .24, (tx, ty, 0.128), cloth_basket(), 48, .012, r2=.25)
    wb.light('LV_tree_glow', 'POINT', (tx - .45, ty + .1, 0.95), 26, (1.0, .66, .34), .25)
    # a row of presents under it
    papers = [wb.mat('LV_paper_r', (.50, .02, .03), rough=.4), wb.mat('LV_paper_g', (.03, .14, .07), rough=.4), wb.mat('LV_paper_c', (.80, .74, .62), rough=.5), wb.mat('LV_paper_b', (.03, .06, .22), rough=.4)]; rib = wb.mat('LV_rib', (.86, .80, .66), rough=.35)
    for i, (dx, dy, s, rz) in enumerate(((-.52, .30, .21, 10), (-.60, -.02, .16, -18), (-.44, -.30, .24, 28), (-.80, .16, .12, 40))):
        x, y = tx + dx, ty + dy; z = K.get('floor', 0.008) + s * .36
        wb.box(f'LV_gift{i}', (s, s * .8, s * .72), (x, y, z), papers[i % 4], .006, rot=(0, 0, rad(rz))); wb.box(f'LV_gift{i}_r', (s * .16, s * .8 + .004, s * .72 + .004), (x, y, z), rib if i != 2 else papers[0], .002, rot=(0, 0, rad(rz)))
    # fairy lights: a string in soft swags along the wall just above the sofa's back, and round the window
    Pl = []
    for a, b_ in ((-1.00, -1.62), (-1.62, -2.24), (-2.24, -2.86)):
        for i in range(0, 13):
            t = i / 12; Pl.append((wx - .016, a + (b_ - a) * t, 1.085 - .085 * math.sin(math.pi * t)))
    for i in range(0, 15): Pl.append((wx - .05, -0.385, 0.78 + 1.14 * i / 14))
    for i in range(0, 15): Pl.append((wx - .05, -0.895, 0.78 + 1.14 * i / 14))
    for i in range(1, 6): Pl.append((wx - .05, -0.385 - .51 * i / 6, 1.955))
    C.bulbs('LV_fairy', Pl, .0105, C.emit('LV_bulb2', (1.0, .64, .30), 34.0))
    for lx, ly, lz in ((wx - .25, -1.9, 1.02), (wx - .25, -0.64, 1.3)): wb.light(f'LV_fairy_glow{ly}', 'POINT', (lx, ly, lz), 5, (1.0, .66, .34), .3)
    # the wall calendar: a card on a nail, wire binding, a blank candy-red header band and a BLANK cream page
    cy, cz, cw, ch = -1.20, 1.52, 0.36, 0.50; x0 = wx - .006
    card = wb.box('LV_cal_card', (.008, cw, ch), (x0 - .004, cy, cz), wb.mat('LV_cal_card', (.80, .76, .68), rough=.7), .001)
    band_h = .095; wb.box('LV_cal_band', (.002, cw - .03, band_h), (x0 - .0095, cy, cz + ch / 2 - .028 - band_h / 2), wb.mat('LV_cal_band', (.50, .022, .030), rough=.6), 0)
    page_h = ch - band_h - .062; pz = cz + ch / 2 - .028 - band_h - .012 - page_h / 2
    wb.box('LV_cal_page', (.002, cw - .03, page_h), (x0 - .0095, cy, pz), wb.mat('LV_cal_page', (.90, .86, .76), rough=.8), 0)
    wire = wb.mat('LV_cal_wire', (.10, .10, .11), rough=.4, metal=1.0)
    for i in range(13): wb.torus(f'LV_cal_ring{i}', .009, .0016, (x0 - .009, cy - (cw - .06) / 2 + (cw - .06) * i / 12, cz + ch / 2 - .010), wire, rot=(0, 0, 0))
    wb.cyl('LV_cal_nail', .004, .014, (x0 - .008, cy, cz + ch / 2 + .012), wire, 12, 0, rot=(0, rad(90), 0))
    out['calendar'] = dict(page=[[x0 - .011, cy + (cw - .03) / 2, pz + page_h / 2], [x0 - .011, cy - (cw - .03) / 2, pz - page_h / 2]],
                           band=[[x0 - .011, cy + (cw - .03) / 2, cz + ch / 2 - .028], [x0 - .011, cy - (cw - .03) / 2, cz + ch / 2 - .028 - band_h]], card=[[x0, cy + cw / 2, cz + ch / 2], [x0, cy - cw / 2, cz - ch / 2]])
    # two knitted stockings on the wall between the sofa's end and the tree (the mantel plate's builder, smaller)
    try:
        srcA = open(os.path.join(C.FILM, 'hero_work/alter/alter.py')).read(); G = dict(bpy=bpy, D=D, np=np, Vector=Vector, Matrix=Matrix, wb=wb, sc=sc, os=os, math=math, rad=rad, random=random, glob=__import__('glob'),
                                                                                    PH=os.path.join(C.ROOT, 'assets/polyhaven'), ROOT=C.ROOT, HERE=HERE, log=log, json=json)
        exec(compile(srcA[srcA.index('# ---------------------------------------------------------------- materials'):srcA.index('# ---------------------------------------------------------------- build')], 'alter.py [set]', 'exec'), G)
        src2 = open(os.path.join(C.FILM, 'cast_work/alter/alter2.py')).read(); import wardrobe as W, her_look as HL; G.update(W=W, HL=HL, STOCK_FACTS={})
        exec(compile(src2[src2.index('def knit_two_tone('):src2.index('def append_her2(')], 'alter2.py [stockings]', 'exec'), G)
        for tag, y_, sg, words in (('ME', -2.52, -1, ['ME']), ('ALSO', -2.84, 1, ['ALSO', 'ME'])):
            body, lt, cuff = G['stocking3d'](tag, 0.0, sg, words); upd(); M0 = body.matrix_world.copy(); k = 0.56
            body.matrix_world = Matrix.Translation((wx - .052 * k - .004, y_, 1.44)) @ Matrix.Rotation(rad(-90), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation((0.0, -0.438, -0.908)) @ M0; upd()
        out['stockings'] = G['STOCK_FACTS']
    except Exception: traceback.print_exc(); log('STOCKINGS FAILED')
    return out


def cloth_basket():
    m = D.materials.get('LV_basket') or wb.wood('LV_basket', (0.22, 0.13, 0.06), (0.42, 0.28, 0.14), scale=14.0, rough=.7); return m


def build_room():
    B5 = C._load('blrl5_a1'); AL = C._load('aptlook7'); made = art_fallback(AL); B5.prefs(); A, H5 = B5.setup(); room0 = A.room
    def room(*aa, **k):
        S = room0(*aa, **k); AL.apply(S, log=log)
        if AL.SEAT.get('top'):
            R4 = S['R4']; R4.SOFA['seat_top'] = AL.SEAT['top']; s4 = S.get('room4', {}).get('sofa')
            if isinstance(s4, dict) and 'seat_top' in s4: s4['seat_top'] = AL.SEAT['top']
        upd(); return S
    S = room('night', 100, SPP); sc = S['sc']; R4 = S['R4']
    sc.render.resolution_x, sc.render.resolution_y = RES; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.012; sc.cycles.use_denoising = True
    K['floor'] = R4.FZ; facts = dress(sc)
    cam = A.cam('LV_cam', K['cam'], K['aim'], K['lens'], K['fstop'], (K['her'][0], K['her'][1] - 0.25, 0.80)); sc.camera = cam; upd()
    arm = S['arm']
    for o in [arm] + list(arm.children_recursive) + [o for o in D.objects if o.parent is None and o.name in ('hips', 'CLAUDE')]:
        if o.animation_data: o.animation_data_clear()
    info = dict(arm=arm.name, seat=AL.SEAT, floor=R4.FZ, K=K, dress=facts, prints_made=sorted(set(made)), neon=getattr(AL, 'NEON', None))
    json.dump(info, open(RJSON, 'w'), indent=1, default=str)
    for img in D.images:                                                      # generated textures travel inside the file
        try:
            if img.type == 'IMAGE' and img.has_data and (img.source == 'GENERATED' or not img.filepath or not os.path.exists(bpy.path.abspath(img.filepath))) and not img.packed_file: img.pack()
        except Exception as ex: log('pack', img.name, ex)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=False); log('room saved', BLEND, 'prints made', sorted(set(made)))


# ================================================================================================ stage 2: the cast
def gpu(sc):
    if os.environ.get('BN_CPU') == '1': sc.cycles.device = 'CPU'; return
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.refresh_devices() if hasattr(pr, 'refresh_devices') else pr.get_devices()
        pr.kernel_optimization_level = 'OFF'; pr.metalrt = 'OFF'
        for d in pr.devices: d.use = (d.type == 'METAL')
        sc.cycles.device = 'GPU'
    except Exception as ex: log('gpu', ex)
    try: sc.cycles_curves.shape = 'THICK'; sc.cycles_curves.subdivisions = 3
    except Exception: pass


def claude_on_sofa(arm, seat, look='camera', her_face=None, cam=None):
    R = wbrig.Rig(arm); x, y = K['him_x'], K['her'][1] + K['him_dy']
    for o in [arm] + list(arm.children_recursive):
        if o.animation_data: o.animation_data_clear()
    arm.rotation_mode = 'XYZ'; arm.location = (x, y, 0); arm.rotation_euler = (0, 0, rad(-90)); upd(); M = arm.matrix_world.to_3x3()
    Wp = lambda p: tuple(Vector((x, y, 0)) + M @ Vector(p)); jz = seat + 0.055
    R.hips((0, 0, jz - 0.27)); R.spine(rad(-2), 0, 0)
    for s, dx in (('L', -.085), ('R', .085)):
        R.at('POLE_knee_' + s, Wp((dx, -.12, jz + .6))); R.foot(s, Wp((dx, -.228, jz + .004)), wbrig.RX(rad(-66)))
    hz = jz + 0.148
    for s, dx in (('L', -.135), ('R', .135)): R.hand(s, Wp((dx, -.185, hz)), wbrig.RX(rad(-20)), pole=Wp((dx * 4.5, .12, jz + .30)))
    R.fingers('L', .45); R.fingers('R', .45)
    head_pose(R, look, her_face, cam); FACTS['claude'] = dict(at=[x, y], seat=seat); return R


def head_pose(R, look, her_face, cam):
    if look == 'her' and her_face is not None:                                # the deadpan look: head turned to her, lids level
        R.head((rad(2), 0, rad(-40))); R.lids(0.0); R.brows(-2); R.eyes(Vector(her_face))
    elif look == 'hugged':                                                     # stiff, eyes a touch wider, straight down the lens
        R.head((rad(1), rad(4), 0)); R.lids(-0.12); R.brows(-6); R.eyes(Vector(cam.location))
    else:
        R.head((rad(3), 0, 0)); R.lids(0.0); R.brows(-2); R.eyes(Vector(cam.location))
    upd()


def her_on_sofa(seat, cam, him_head, st0):
    import herlib as HB
    AH0 = C._load('blrl4_act_her'); xh, yh = K['her']; seat_c = (seat - .004) / AH0.SC; st = dict(st0)      # st: his near shoulder and chest (world), for the hug

    def pose(rig, body, H, ctx, PO, AH, R):
        import hair as HR
        A = PO.ah(); cp = PO.cp
        for s, sg in (('L', 1), ('R', -1)):
            H.foot(rig, s, (sg * 0.06, -0.39, 0.078), (sg * 0.05, -1, 0), (0, 0, 1), (sg * 0.05, -2.0, 0.6))
            if 'h2_footup_' + s not in rig.keys(): rig['h2_footup_' + s] = (0.0, 0.0, 1.0)
        H.aim_bone(rig, 'MSTR-Pelvis', pos=H.C(rig, (0.0, -0.06, seat_c + 0.10))); H.turn(rig, 'MSTR-Pelvis', pitch=4)
        H.turn(rig, 'FK-Spine', pitch=-2); H.turn(rig, 'FK-RibCage', pitch=-3); H.turn(rig, 'FK-Chest', pitch=-1)
        Wi = rig.matrix_world.inverted(); him = Wi @ Vector(him_head); toward = 1.0 if him.x > 0 else -1.0        # which of her sides he is on (her own frame: + = her left)
        def turn_to_him(deg, pitch=0.0, roll=0.0):
            f0 = Wi.to_3x3() @ Vector(HR.head_axes(rig)[1]); H.turn(rig, 'FK-Neck', yaw=deg * .4); H.turn(rig, 'FK-Head', yaw=deg * .6); H.upd(); f1 = Wi.to_3x3() @ Vector(HR.head_axes(rig)[1])
            if (f1.x - f0.x) * toward < 0: H.turn(rig, 'FK-Neck', yaw=-deg * .8); H.turn(rig, 'FK-Head', yaw=-deg * 1.2); H.upd()
            if pitch or roll: H.turn(rig, 'FK-Head', pitch=pitch, roll=roll); H.upd()
        kn = cp(rig, H, 'DEF-Shin1.L'); ctx['knee_z'] = kn.z; ctx['knee_y'] = kn.y
        shr = cp(rig, H, 'DEF-Upperarm1.R'); shl = cp(rig, H, 'DEF-Upperarm1.L')
        def typing(s):
            if s == 'R':
                H.hand(rig, 'R', PO.reach(shr, (-0.10, kn.y + 0.05, kn.z + 0.17), 0.95, R['arm']), (0.15, -0.9, -0.35), (0, 0.35, 0.95), (-0.6, shr.y + 0.4, shr.z - 0.4))
                A.fingers(rig, 'R', dict(Index=(14, 18, 10, 0), Middle=(16, 20, 12, 0), Ring=(18, 22, 12, -3), Pinky=(20, 24, 14, -7), Thumb=(6, 10, 8, -8)))
            else:
                H.hand(rig, 'L', PO.reach(shl, (0.11, kn.y + 0.12, kn.z + 0.10), 0.95, R['arm']), (-0.2, -0.9, -0.3), (0, 0.3, 0.95), (0.6, shl.y + 0.4, shl.z - 0.4))
                A.fingers(rig, 'L', dict(Index=(14, 18, 10, 3), Middle=(16, 20, 12, 0), Ring=(18, 22, 12, -3), Pinky=(20, 24, 14, -7), Thumb=(6, 10, 8, 8)))
        near = 'L' if toward > 0 else 'R'; far = 'R' if near == 'L' else 'L'; sgn = 1 if near == 'L' else -1; shn = shl if near == 'L' else shr
        if MODE in ('neutral', 'wide'):
            typing('L'); typing('R'); A.face(rig, look_at=None, smile=0.04, lids=0.12, brows=0.0)
        elif MODE == 'hope':
            typing('L'); typing('R'); turn_to_him(34.0, pitch=-2.0, roll=0.0); A.face(rig, look_at=None, smile=0.55, lids=0.0, brows=0.75, wide=0.35, brow_in=0.35)
        elif MODE == 'point':
            typing(far); turn_to_him(38.0, pitch=-1.0)
            tgt = him + Vector((0, -0.24, -0.04)); d = (tgt - shn).normalized(); w = Vector(shn) + d * (R['arm'] * 0.62) + Vector((0, -0.05, -0.02))      # her near arm half out, the finger at his face: the hand stays in the gap between them, never over his face
            H.hand(rig, near, tuple(w), tuple(d), (0, 0.2, 1.0), (shn.x + sgn * 0.15, shn.y + 0.3, shn.z - 0.8))
            A.fingers(rig, near, dict(Index=(0, 2, 1, 0), Middle=(72, 82, 46, 0), Ring=(76, 84, 48, -2), Pinky=(78, 86, 50, -6), Thumb=(28, 34, 24, -6)))
            A.face(rig, look_at=None, smile=0.0, lids=0.10, brows=-0.75, jaw_deg=9.0, sneer=0.5, brow_in=-0.6)
        elif MODE == 'hug':
            LEAN = float(os.environ.get('LV_LEAN', '11'))
            H.turn(rig, 'FK-Spine', yaw=0.0); f0 = Wi.to_3x3() @ Vector(HR.head_axes(rig)[2])
            H.turn(rig, 'FK-Spine', roll=LEAN); H.turn(rig, 'FK-RibCage', roll=LEAN); H.upd(); f1 = Wi.to_3x3() @ Vector(HR.head_axes(rig)[2])                 # she leans to him (cast2: 7 -> 11 degrees)
            if (f1.x - f0.x) * toward < 0: H.turn(rig, 'FK-Spine', roll=-2 * LEAN); H.turn(rig, 'FK-RibCage', roll=-2 * LEAN); H.upd()
            f0 = Wi.to_3x3() @ Vector(HR.head_axes(rig)[2]); H.turn(rig, 'FK-Neck', roll=5.0); H.turn(rig, 'FK-Head', roll=10.0); H.upd(); f1 = Wi.to_3x3() @ Vector(HR.head_axes(rig)[2])
            if (f1.x - f0.x) * toward < 0: H.turn(rig, 'FK-Neck', roll=-10.0); H.turn(rig, 'FK-Head', roll=-20.0); H.upd()
            shr = cp(rig, H, 'DEF-Upperarm1.R'); shl = cp(rig, H, 'DEF-Upperarm1.L'); shn = shl if near == 'L' else shr; shf = shr if near == 'L' else shl
            hims = Wi @ Vector(st['him_near_shoulder']); himc = Wi @ Vector(st['him_chest'])
            HG = json.loads(os.environ.get('LV_HUGN', '[0.010, -0.085, -0.120]'))
            wn = PO.reach(shn, tuple(hims + Vector((-sgn * HG[0], HG[1], HG[2]))), 0.96, R['arm'])                                        # (v2) her near hand on the FRONT of his near upper arm: in view (it went behind him)
            H.hand(rig, near, wn, (sgn * 0.75, -0.25, -0.60), (0, 0.5, 0.85), (shn.x + sgn * 0.10, shn.y + 0.30, shn.z - 0.70))
            A.fingers(rig, near, dict(Index=(22, 30, 18, 3), Middle=(24, 32, 20, 0), Ring=(26, 34, 20, -3), Pinky=(28, 36, 22, -7), Thumb=(10, 14, 10, 10)))
            wf = PO.reach(shf, tuple(himc + Vector((-sgn * 0.055, -0.060, 0.0))), 0.97, R['arm'])                                         # her far hand across to the front of his chest
            H.hand(rig, far, wf, (sgn * 0.92, 0.25, -0.05), (0, -0.85, 0.5), (shf.x - sgn * 0.1, shf.y - 0.5, shf.z - 0.5))
            A.fingers(rig, far, dict(Index=(16, 22, 12, 3), Middle=(18, 24, 14, 0), Ring=(20, 26, 14, -3), Pinky=(22, 28, 16, -7), Thumb=(8, 12, 8, 10)))
            A.face(rig, look_at=None, smile=0.95, lids=0.95, brows=0.40, lids_low=0.55, brow_in=0.3)          # (cast2) eyes closed, a happy squeeze: reads as a hug, not a pose
        elif MODE in ('shocked', 'pleased'):                                   # hands to her cheeks: palms a finger's width off her face, fingers up, elbows in and down
            hd = cp(rig, H, 'DEF-Head'); ht = cp(rig, H, 'DEF-Head', True); up = (ht - hd).normalized()
            for s_, sg in (('L', 1), ('R', -1)):
                # (cast2) the hands were behind her cheeks at the ears, hidden by her raised sleeves: now the palms lie ON the cheeks, a little lower and forward
                hx, hy, hz = json.loads(os.environ.get('LV_HANDS', '[0.088, -0.072, -0.030]'))
                sh = cp(rig, H, 'DEF-Upperarm1.' + s_); w = PO.reach(sh, tuple(hd + Vector((sg * hx, hy, 0.0)) + up * hz), 0.98, R['arm'])
                H.hand(rig, s_, w, (-sg * 0.10, 0.06, 1.0), (sg * 1.0, -0.22, 0.05), (sh.x + sg * 0.10, sh.y - 0.55, sh.z - 0.60))
                A.fingers(rig, s_, dict(Index=(4, 8, 5, 4), Middle=(5, 9, 6, 0), Ring=(6, 10, 6, -3), Pinky=(8, 12, 7, -8), Thumb=(4, 8, 6, 18)))
            if MODE == 'shocked': A.face(rig, look_at=None, smile=0.0, lids=0.0, brows=0.95, wide=0.95, jaw_deg=15.0, pucker=0.55, brow_in=0.2)
            else: H.turn(rig, 'FK-Head', roll=4.0); A.face(rig, look_at=None, smile=0.85, lids=0.30, brows=0.30, lids_low=0.42, brow_in=0.25)      # (cast2) 0.42 read as a pout under her hands: the smile of the hug pose
        elif MODE == 'flat':                                                   # hands in her lap, a flat look
            for s_, sg in (('L', 1), ('R', -1)):
                sh = cp(rig, H, 'DEF-Upperarm1.' + s_); w = PO.reach(sh, (sg * 0.075, kn.y + 0.19, kn.z + 0.105), 0.95, R['arm'])
                H.hand(rig, s_, w, (-sg * 0.25, -0.95, -0.22), (0, 0.15, 1.0), (sh.x + sg * 0.6, sh.y + 0.4, sh.z - 0.4))
                A.fingers(rig, s_, dict(Index=(10, 14, 8, 3), Middle=(12, 16, 9, 0), Ring=(14, 18, 10, -3), Pinky=(16, 20, 11, -7), Thumb=(8, 12, 8, 8)))
            A.face(rig, look_at=None, smile=0.0, lids=0.26, brows=-0.05, lids_low=0.12)
        st['toward'] = toward

    region = lambda P: (P[:, 0] > .80) & (P[:, 2] < seat + .25)
    sup = AH0.rest_on(seat, region=region)
    hr = HB.build(pose, (xh, yh, 0.0), 90.0, winter=False, fuzzK=int(os.environ.get('BN_FUZZK', '100')), support=sup, look_at=None, floor_z=K.get('floor', 0.008))
    hr['st'] = st; return hr, st


def laptop_on_knees(hr):
    A = C._load('blrl4_act'); H = hr['H']; rig = hr['rig']; kn = [Vector(H.wpos(rig, 'DEF-Shin1.' + s)) for s in 'LR']; jeans = hr['O'].get('jeans'); top = max(kn[0].z, kn[1].z) + .05
    if jeans is not None:
        co, _, _ = H.eval_mesh(jeans); m = (co[:, 0] < max(kn[0].x, kn[1].x) + .06) & (co[:, 0] > min(kn[0].x, kn[1].x) - .14) & (np.abs(co[:, 1] - (kn[0].y + kn[1].y) / 2) < .12)
        if m.any(): top = float(co[m][:, 2].max())
    base = Vector(((kn[0].x + kn[1].x) / 2 + .04, (kn[0].y + kn[1].y) / 2, top + .001)); lp = A.laptop('LV_laptop', base - Vector((.03, 0, 0)), 90.0, open_deg=114)
    FACTS['laptop'] = dict(base=[round(v, 3) for v in base]); return lp


def open_present(hr):
    """the unwrapped present in her lap: the red box open, its lid tipped against it, cream tissue, a warm glow from inside"""
    H = hr['H']; rig = hr['rig']; kn = [Vector(H.wpos(rig, 'DEF-Shin1.' + s)) for s in 'LR']; th = [Vector(H.wpos(rig, 'DEF-Thigh1.' + s)) for s in 'LR']; jeans = hr['O'].get('jeans')
    c = (kn[0] + kn[1]) / 2 * 0.62 + (th[0] + th[1]) / 2 * 0.38; top = c.z + .05
    if jeans is not None:
        co, _, _ = H.eval_mesh(jeans); m = (np.abs(co[:, 0] - c.x) < .09) & (np.abs(co[:, 1] - c.y) < .10)
        if m.any(): top = float(co[m][:, 2].max())
    w, d, h = .20, .17, .095; z0 = top + .0015; paper = wb.mat('LV_op_paper', (.50, .020, .028), rough=.42, spec=.4); inner = wb.mat('LV_op_inner', (.80, .74, .62), rough=.7); lil = wb.mat('LV_op_ribbon', (.48, .36, .78), rough=.35, spec=.5)
    t = .006; parts = [wb.box('LV_op_floor', (d, w, t), (c.x, c.y, z0 + t / 2), paper, .001)]
    for nm, size, loc in (('f', (t, w, h), (c.x - d / 2 + t / 2, c.y, z0 + h / 2)), ('b', (t, w, h), (c.x + d / 2 - t / 2, c.y, z0 + h / 2)), ('l', (d, t, h), (c.x, c.y + w / 2 - t / 2, z0 + h / 2)), ('r', (d, t, h), (c.x, c.y - w / 2 + t / 2, z0 + h / 2))):
        parts.append(wb.box('LV_op_wall_' + nm, size, loc, paper, .001))
    tis = wb.box('LV_op_tissue', (d - 2 * t - .004, w - 2 * t - .004, .05), (c.x, c.y, z0 + t + .030), inner, .01); ss = tis.modifiers.new('ss', 'SUBSURF'); ss.levels = 3; ss.render_levels = 3
    tx = D.textures.new('LV_op_tis', 'CLOUDS'); tx.noise_scale = .03; dm = tis.modifiers.new('cr', 'DISPLACE'); dm.texture = tx; dm.strength = .03; parts.append(tis)
    lid = wb.box('LV_op_lid', (d + .012, w + .012, .030), (c.x + d / 2 + .020, c.y + .012, z0 + h * .62), paper, .003, rot=(0, rad(-62), rad(4))); parts.append(lid)
    rb = wb.box('LV_op_lid_ribbon', (d + .016, .026, .034), (c.x + d / 2 + .020, c.y + .012, z0 + h * .62), lil, .002, rot=(0, rad(-62), rad(4))); parts.append(rb)
    wb.light('LV_op_glow', 'POINT', (c.x - .01, c.y, z0 + .075), 3.2, (1.0, .78, .46), .05)
    FACTS['open_present'] = dict(c=[round(v, 3) for v in c], top=round(top, 3)); return parts


def fixups(info):
    """after the room file is open (so the 8-minute room build is not repeated): the tree at a living-room size, the calendar on the clear wall between
    her and Claude (the gallery frames hang where it was first put), the folded throw off the seat where Claude sits"""
    tx, ty = K['tree']; base = Vector((tx, ty, 0.20)); k = 0.56; M = Matrix.Translation(base) @ Matrix.Scale(k, 4) @ Matrix.Translation(-base)
    for o in D.objects:
        if o.name.startswith(('LV_tree_', 'LV_bauble', 'LV_star')) and o.type == 'MESH': o.matrix_world = M @ o.matrix_world
        if o.name.startswith('APT7_throw'): o.hide_render = True; o.hide_viewport = True
        if o.name.startswith(('RL4_mirror', 'RL4_olive')): o.hide_render = True; o.hide_viewport = True   # cast3: they sat inside the Christmas tree
    info['dress']['tree_top'] = 0.20 + (info['dress'].get('tree_top', 3.0) - 0.20) * k
    for o in D.objects:                                                        # the lobby's parcel wall stands between this lens and the sofa: out; the tree a little further right
        if o.name.startswith(('TR_pw', 'TR_pf', 'TR_ticket')): o.hide_render = True; o.hide_viewport = True
        if o.name.startswith(('LV_tree', 'LV_bauble', 'LV_star', 'LV_basket', 'LV_gift')): o.location = o.location + Vector((0, -0.25, 0))
    wx = K['wall_x']; c_old = Vector((wx - .010, -1.20, 1.52)); c_new = Vector((wx - .010, -1.55, 1.80)); Mc = Matrix.Translation(c_new) @ Matrix.Scale(0.80, 4) @ Matrix.Translation(-c_old)
    for o in D.objects:
        if o.name.startswith('LV_cal_'): o.matrix_world = Mc @ o.matrix_world
    cal = info['dress']['calendar']
    for key in ('page', 'band', 'card'): cal[key] = [list(Mc @ Vector(p)) for p in cal[key]]
    cam = D.objects['LV_cam']; wb.look_at(cam, (K['aim'][0], K['aim'][1], K['aim'][2] + 0.06))
    # (cast2, 14:35) the coffee-table candles stood against her shin (collision HER_pants x RL4_cnd1) and the bud vase's twig read as a stick in front of
    # her legs: the table set moves 14 cm toward the lens and 10 cm away from her knees; the bud vase goes
    CT = ('RL4_ct', 'RL4_tray', 'RL4_cnd', 'RL4_flame', 'RL4_wick', 'RL4_book', 'RL4_budvase', 'RL4_bud_')
    if not CLOSE:
        cnd = [o.matrix_world.translation.copy() for o in D.objects if o.name.startswith('RL4_cnd')]
        mv = [o for o in D.objects if o.name.startswith(CT) or (o.type == 'LIGHT' and cnd and min((o.matrix_world.translation - c).length for c in cnd) < 0.15)]
        T = Matrix.Translation(Vector((-0.14, 0.10, 0.0)))
        for o in mv:
            if o.parent is None or o.parent not in mv: o.matrix_world = T @ o.matrix_world
        for o in D.objects:
            if o.name.startswith(('RL4_budvase', 'RL4_bud_')): o.hide_render = True; o.hide_viewport = True
        FACTS['coffee_table_moved'] = sorted(o.name for o in mv)
    upd()


def render_one(sc, path):
    sc.render.filepath = path
    if C.DRY: log('DRY: no render', path); return
    t = time.time(); bpy.ops.render.render(write_still=True); log('wrote', path, f'{time.time() - t:.0f}s')


def boxes(sc, cam, info, hr=None, arm=None):
    BX = {}
    try:
        cal = info['dress']['calendar']; BX['calendar_page_blank'] = C.pt_box(sc, cam, cal['page']); BX['calendar_header_blank'] = C.pt_box(sc, cam, cal['band']); BX['calendar'] = C.pt_box(sc, cam, cal['card'])
        wx = K['wall_x']; BX['clear_wall'] = C.pt_box(sc, cam, [(wx, -2.62, 2.00), (wx, -3.05, 1.50)])
        if CLOSE: BX.pop('clear_wall', None); BX['clear_right'] = [int(RES[0] * .56), int(RES[1] * .06), int(RES[0] * .97), int(RES[1] * .62)]
        if arm is not None: BX['claude_face'] = C.obj_box(sc, cam, C.named('visor')); BX['claude'] = C.obj_box(sc, cam, C.named('skull', 'torso', 'spike_??', 'palm_?', 'foot_?', 'thigh_?', 'shin_?', 'forearm_?', 'upperarm_?', 'ear_?'))
        if hr is not None:
            import herlib as HB
            BX.update(HB.boxes(sc, cam, hr)); BX['laptop'] = C.obj_box(sc, cam, C.named('LV_laptop*'))
        BX['tree'] = C.obj_box(sc, cam, C.named('LV_tree_?', 'LV_basket', 'LV_star')); BX['stockings'] = C.obj_box(sc, cam, C.named('STOCKING_*', 'STOCKCUFF_*'))
    except Exception: traceback.print_exc()
    return BX


# ================================================================================================ v2 (Dec 20, her notes on the FINAL)
COVERS = os.path.join(V2, 'covers')
WALLX = K['wall_x']


def gallery_frame(name, y, z, img_path, iw, ih, mat_w=.055, mould=.032, depth=.030):
    """a real gallery frame on the wall (x = wall): black lacquered moulding with a thin gilt lip, a white bevelled mat, the print (the song's own cover)"""
    wx = WALLX - .004; out = []
    blk = X.pbr('V2_frame_black', (.012, .011, .010), rough=.32, coat=.6); gilt = X.pbr('V2_frame_gilt', (.80, .58, .26), rough=.28, metal=1.0); mat = X.pbr('V2_mat_white', (.80, .78, .74), rough=.85)
    W_ = iw + 2 * mat_w; H_ = ih + 2 * mat_w; A = X.Acc(); Bm = X.Acc(); G = X.Acc()
    def bx(acc, y0, y1, z0, z1, x0, x1, mi=0):
        V = [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]
        acc.add(V, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mi)
    yo, zo = W_ / 2 + mould, H_ / 2 + mould
    for (y0, y1, z0, z1) in ((-yo, yo, H_ / 2, zo), (-yo, yo, -zo, -H_ / 2), (-yo, -W_ / 2, -H_ / 2, H_ / 2), (W_ / 2, yo, -H_ / 2, H_ / 2)):
        bx(A, y + y0, y + y1, z + z0, z + z1, wx - depth, wx)
    lip = .006
    for (y0, y1, z0, z1) in ((-W_ / 2, W_ / 2, H_ / 2 - lip, H_ / 2), (-W_ / 2, W_ / 2, -H_ / 2, -H_ / 2 + lip), (-W_ / 2, -W_ / 2 + lip, -H_ / 2, H_ / 2), (W_ / 2 - lip, W_ / 2, -H_ / 2, H_ / 2)):
        bx(G, y + y0, y + y1, z + z0, z + z1, wx - depth + .004, wx - .004)
    # the mat: a board with a window, its cut edge bevelled (a light strip round the print)
    md = wx - .010; bev = .004
    for (y0, y1, z0, z1) in ((-W_ / 2, W_ / 2, ih / 2 + bev, H_ / 2), (-W_ / 2, W_ / 2, -H_ / 2, -ih / 2 - bev), (-W_ / 2, -iw / 2 - bev, -ih / 2 - bev, ih / 2 + bev), (iw / 2 + bev, W_ / 2, -ih / 2 - bev, ih / 2 + bev)):
        bx(Bm, y + y0, y + y1, z + z0, z + z1, md - .003, md)
    o1 = A.make(name + '_mould', [blk], smooth=False); m1 = o1.modifiers.new('bev', 'BEVEL'); m1.width = .004; m1.segments = 3
    o2 = G.make(name + '_lip', [gilt], smooth=False); o3 = Bm.make(name + '_mat', [mat], smooth=False)
    # the print, a hair behind the mat
    img = D.images.load(img_path); pm = D.materials.new(name + '_print'); pm.use_nodes = True; nt = pm.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'; nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55
    px = md - .0005 + .0008
    me = D.meshes.new(name + '_print'); me.from_pydata([(px, y + iw / 2 + bev, z - ih / 2 - bev), (px, y - iw / 2 - bev, z - ih / 2 - bev), (px, y - iw / 2 - bev, z + ih / 2 + bev), (px, y + iw / 2 + bev, z + ih / 2 + bev)], [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new(); 
    for i, l in enumerate(me.loops): uv.data[i].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][l.vertex_index]
    me.materials.append(pm); o4 = D.objects.new(name + '_print', me); X.coll().objects.link(o4)
    # a small brass picture light over it, its glow on the print (the light hidden from the lens)
    L = D.lights.new(name + '_pl', 'AREA'); L.energy = float(os.environ.get('LV_PICL', '6')); L.size = max(iw, .2); L.color = (1.0, .86, .68)
    lo = D.objects.new(name + '_pl', L); X.coll().objects.link(lo); lo.location = (wx - .28, y, z + H_ / 2 + .18); lo.rotation_euler = (Vector((wx, y, z)) - Vector(lo.location)).to_track_quat('-Z', 'Y').to_euler(); lo.visible_camera = False; lo.visible_glossy = False
    return [o1, o2, o3, o4], [(px, y + iw / 2, z + ih / 2), (px, y - iw / 2, z - ih / 2)]


def fixups2(info, sc):
    """her Dec 20 notes: the stray stocking off the wall; the gallery prints become her top songs' covers in real frames; a lavish tree with presents piled under it"""
    out = {}
    for o in D.objects:
        if o.name.startswith(('STOCKING_', 'STOCKCUFF_', 'STOCKHOOK_', 'STOCKLET', 'ST_let', 'STOCK', 'LETTER', 'let_')) or o.name.startswith('APT7_mc_'): o.hide_render = True; o.hide_viewport = True
        if o.name.startswith(('LV_tree', 'LV_bauble', 'LV_star', 'LV_basket', 'LV_gift')): o.hide_render = True; o.hide_viewport = True
        if o.type == 'LIGHT' and o.name.startswith('LV_tree_glow'): o.hide_render = True
    gone_letters = [o.name for o in D.objects if 'STOCK' in o.name.upper() or o.name.startswith('ST_')]
    for nm in gone_letters:
        o = D.objects.get(nm)
        if o and o.type in ('MESH', 'CURVE', 'FONT'): o.hide_render = True; o.hide_viewport = True
    F = {}
    # fix7 (Dec 20, her top songs OVERALL): four frames, Look What I Can Do the biggest (right of Claude, under the chandelier, left of the tree),
    # Run It! over OMG! We Found Other Agents left of the calendar, LGTM (its YouTube cover, landscape) above Claude. Layout knobs: LV_COVERS (json).
    # final2 (Dec 20 08:27, her approval note): LGTM -> "AI Slop? You're Absolutely Right" (its YouTube thumbnail, M6K-TuGXqAY), and OMG! We Found
    # Other Agents -> her YouTube thumbnail for the full video (Call Us Swarm, 13zltZJznuo), its frame now landscape, a slimmer mat to fit the column. ih .154: the print quad incl. its 4 mm bevel lip is (.288 x .162) = exactly 16:9, so nothing is stretched.
    LAY = dict(runit=(-1.14, 1.877, 'runit.jpg', .22, .22), omg=(-1.14, float(os.environ.get('LV_OMGZ', '1.46')), 'omg_yt.jpg', .28, .154, .04),
               aislop=(-2.13, 1.937, 'aislop_yt.jpg', .28, .154), lwicd=(-2.987, 1.42, 'lwicd_sp.jpg', .30, .30))
    LAY.update({k: tuple(v) for k, v in json.loads(os.environ.get('LV_COVERS', '{}')).items()})
    for key, (y, z, img, iw, ih, *mw) in LAY.items():
        objs, corners = gallery_frame('V2_cover_' + key, y, z, os.path.join(COVERS, img), iw, ih, *mw); F[key] = corners
    out['covers'] = F
    # the tree: a full fir, lavishly dressed, the star under the ceiling; presents piled under it
    fz = K.get('floor', 0.008); tx, ty = float(os.environ.get('LV_TX', '1.30')), float(os.environ.get('LV_TY', '-3.50'))
    T = X.big_fir('V2_tree', (tx, ty, fz), h=2.08, rbase=.56, seed=21, n_orn=170, n_bulbs=360, k_orn=1.35, bulb_es=float(os.environ.get('LV_TREE_ES', '26')),
                  orn_cols=[((.55, .012, .02), 0.0, .14, 1.0), ((.85, .60, .20), 1.0, .20, .0), ((.78, .78, .80), 1.0, .10, .0), ((.55, .012, .02), 0.0, .14, 1.0), ((.85, .60, .20), 1.0, .32, .0), ((.06, .20, .10), 0.0, .2, 1.0)])
    L = D.lights.new('V2_tree_L', 'POINT'); L.energy = 22; L.color = (1.0, .66, .34); L.shadow_soft_size = .3; lo = D.objects.new('V2_tree_L', L); X.coll().objects.link(lo); lo.location = (tx - .75, ty + .15, 1.0); lo.visible_camera = False
    sofa = lambda p: (p.y > -3.08 and p.x > 0.85) or p.x > WALLX - .30 or p.y < -3.85
    avoid = sofa
    if MODE == 'wide':
        cx, cy = COOPER_GIFT['at']; avoid = lambda p: sofa(p) or (p - Vector((cx, cy, p.z))).length < .62
    objs, placed = X.pile('V2_gift', (tx - .05, ty + .05, fz), 1.05, 24, seed=31, hmax=.36, ring=True, avoid=avoid)
    if MODE == 'wide':                                                          # and a few in front of Cooper, so he is half lost in them
        cd_ = (Vector((K['cam'][0], K['cam'][1], 0)) - Vector((cx, cy, 0))).normalized(); pp = Vector((-cd_.y, cd_.x, 0)); c0 = Vector((cx, cy, fz))
        f = cd_; lat = pp                                                         # in front of him along the lens's line of sight: they hide his body, his head and tail stay up
        for i, (a_, l_, w, d, h, idx) in enumerate(((.22, .27, .34, .28, .40, 0), (.46, -.04, .30, .26, .34, 3), (.64, -.32, .24, .22, .16, 5), (.08, .64, .26, .24, .28, 7), (.0, -.68, .24, .22, .22, 2))):
            X.present2(f'V2_gift_c{i}', c0 + f * a_ + lat * l_, (w, d, h), .3 * i + .2, idx)
    out['gifts'] = len(placed); out['tree'] = dict(c=[tx, ty], h=2.08)
    info['dress']['v2'] = out; log('v2 room', out); return out


COOPER_GIFT = dict(at=(0.40, -3.05), face=(-0.60, 0.80))
COOPER_COUCH = dict(at=(1.48, -0.84), face=(-0.72, -0.69))


def cooper_v2(pose, at, face, on, name='V2_cooper'):
    ad = os.path.join(C.ROOT, 'characters', 'adita')
    if ad not in sys.path: sys.path.insert(0, ad)
    import adita_build, adita_bl
    npz = os.path.join(V2, 'cooper_pose', pose + '.npz'); rz = math.atan2(face[0], -face[1])
    root = adita_bl.add(parts=adita_build.load(npz), loc=(at[0], at[1], 0.0), rot_z=rz, scale=0.82, name=name); upd()
    lo = min((c.matrix_world @ c.data.vertices[i].co).z for c in root.children if c.type == 'MESH' for i in range(0, len(c.data.vertices), 3))
    root.location.z += on - lo; upd()
    try:
        sys.path.insert(0, os.path.join(C.ROOT, 'characters', 'rain_her_r2')); import fur as FR
        kids = {c.name.split('_', 2)[-1]: c for c in root.children if c.type == 'MESH'}; coat = kids.get('coat')
        parts = [kids[k] for k in ('eyes', 'eye_whites', 'nose', 'mouth', 'lids', 'tongue', 'brows') if k in kids]
        fur = FR.fleece(coat, face_parts=parts, n=int(float(os.environ.get('LV_FURK', '120')) * 1000), length=0.024, name=name + '_fur', log=log)
    except Exception: traceback.print_exc(); fur = None
    pts = [c.matrix_world @ Vector(cn) for c in root.children if c.type == 'MESH' for cn in c.bound_box]
    FACTS[name] = dict(loc=[round(v, 3) for v in root.location], lo=[round(min(p[i] for p in pts), 3) for i in range(3)], hi=[round(max(p[i] for p in pts), 3) for i in range(3)])
    return root, fur


def main():
    if MODE == 'room': build_room(); return
    bpy.ops.wm.open_mainfile(filepath=BLEND); info = json.load(open(RJSON)); sc = bpy.context.scene; cam = D.objects['LV_cam']; sc.camera = cam
    K.update({k: v for k, v in info['K'].items() if k not in json.loads(os.environ.get('BN_K', '{}'))}); K['floor'] = info['floor']
    sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = PCT; sc.cycles.samples = SPP; gpu(sc); seat = float(info['seat']['top'])
    try: fixups(info)
    except Exception: traceback.print_exc()
    if MODE == 'wide':
        K['cam'] = tuple(json.loads(os.environ.get('LV_WCAM', '[-1.95, -2.55, 1.02]'))); K['aim'] = tuple(json.loads(os.environ.get('LV_WAIM', '[1.55, -2.42, 1.0]'))); K['lens'] = float(os.environ.get('LV_WLENS', '24'))
        cam.location = K['cam']; wb.look_at(cam, K['aim']); cam.data.lens = K['lens']; upd()
    fixups2(info, sc)
    if MODE == 'probe':
        FACTS['boxes'] = boxes(sc, cam, info); json.dump(FACTS, open(C.OUT[:-4] + '.json', 'w'), indent=1, default=str); render_one(sc, C.OUT); return
    arm = D.objects[info['arm']]
    if CLOSE:
        loc, aim, lens, fst = CAMS[MODE]; cam.location = loc; wb.look_at(cam, aim); cam.data.lens = lens; cam.data.dof.aperture_fstop = fst; upd()
        for o in [arm] + list(arm.children_recursive): o.hide_render = True
        R = None; him_head = Vector((K['her'][0], K['her'][1] - 1.0, 1.0)); arm = None
    else:
        R = claude_on_sofa(arm, seat, 'hugged' if MODE == 'hug' else 'camera', cam=cam)
        sk = D.objects['skull']; him_head = sk.matrix_world @ (sum((Vector(c) for c in sk.bound_box), Vector()) / 8)
    hr, st = None, {}
    st0 = {} if CLOSE else dict(him_near_shoulder=list(R.world('shoulder_L').translation), him_chest=list(D.objects['chest_panel'].matrix_world @ (sum((Vector(c) for c in D.objects['chest_panel'].bound_box), Vector()) / 8)))
    if C.DO_HER:
        hr, st = her_on_sofa(seat, cam, him_head, st0)
        AH = hr['AH']; hp = AH.head_pt(hr)
        if MODE in ('neutral', 'shocked', 'pleased', 'flat', 'hug'): AH.aim_eyes(hr, Vector(cam.location))
        elif MODE in ('hope', 'point'): AH.aim_eyes(hr, Vector(him_head) + Vector((-.2, 0, .03)), side_max=30.0)
        try: FACTS['earrings'] = {k: v for k, v in ER.add(hr, hr['H'], size=float(os.environ.get('LV_EAR', '1.35')), log=log).items() if k != 'objs'}
        except Exception: traceback.print_exc()
        if MODE in ('shocked', 'pleased'):
            try: open_present(hr)
            except Exception: traceback.print_exc()
        elif MODE not in ('hug', 'flat'):
            try: laptop_on_knees(hr)
            except Exception: traceback.print_exc()
        cam.data.dof.focus_distance = (Vector(hp) - Vector(cam.location)).length
        try: C._load('blrl4_act').her_lights(dict(), hr, k=1.0 if CLOSE else 0.8)
        except Exception: traceback.print_exc()
    coop = None
    if not CLOSE and os.environ.get('LV_COOPER', '1') == '1':
        if MODE == 'wide': coop = cooper_v2('gift_w1', COOPER_GIFT['at'], COOPER_GIFT['face'], K.get('floor', 0.008))
        else:
            for o in D.objects:
                if o.name.startswith('RL4_pil_kilim'): o.hide_render = True; o.hide_viewport = True      # the kilim cushion sat where Cooper lounges
            coop = cooper_v2('couch', COOPER_COUCH['at'], COOPER_COUCH['face'], seat + .004)
    FACTS['boxes'] = boxes(sc, cam, info, hr, arm); FACTS['mode'] = MODE; FACTS['K'] = dict(K)
    try:
        if coop: FACTS['boxes']['cooper'] = C.obj_box(sc, cam, [c for c in coop[0].children if c.type == 'MESH'])
        cv = info['dress'].get('v2', {}).get('covers', {})
        for k_, cn in cv.items(): FACTS['boxes']['cover_' + k_] = C.pt_box(sc, cam, cn)
        FACTS['boxes']['tree'] = C.obj_box(sc, cam, C.named('V2_tree', 'V2_tree_star'))
        FACTS['boxes']['gifts'] = C.obj_box(sc, cam, C.named('V2_gift*'))
        FACTS['boxes'].pop('stockings', None)
    except Exception: traceback.print_exc()
    os.makedirs(os.path.dirname(C.OUT), exist_ok=True); json.dump(FACTS, open(C.OUT[:-4] + '.json', 'w'), indent=1, default=str); log('FACTS', json.dumps(FACTS, default=str))
    if os.environ.get('LV_SAVE'):                                              # build on the CPU now, render later on the GPU (render_saved.py): the queue's GPU time goes to rendering only
        for img in D.images:
            try:
                if img.type == 'IMAGE' and img.has_data and (img.source == 'GENERATED' or not img.filepath or not os.path.exists(bpy.path.abspath(img.filepath))) and not img.packed_file: img.pack()
            except Exception as ex: log('pack', img.name, ex)
        sc.render.filepath = C.OUT; bpy.ops.wm.save_as_mainfile(filepath=os.environ['LV_SAVE'], compress=False); log('scene saved', os.environ['LV_SAVE']); return
    render_one(sc, C.OUT)
    if MODE == 'wide' and coop and os.environ.get('LV_WAG', '1') == '1':          # the tail wag: the same frame, Cooper's other three tail positions, rendered as a crop round him
        bx = FACTS['boxes']['cooper']; pad = 40; x0, y0, x1, y1 = max(0, bx[0] - pad), max(0, bx[1] - pad), min(RES[0], bx[2] + pad), min(RES[1], bx[3] + pad)
        sc.render.use_border = True; sc.render.use_crop_to_border = True; sc.render.border_min_x = x0 / RES[0]; sc.render.border_max_x = x1 / RES[0]; sc.render.border_min_y = 1 - y1 / RES[1]; sc.render.border_max_y = 1 - y0 / RES[1]
        FACTS['wag_crop'] = [x0, y0, x1, y1]; json.dump(FACTS, open(C.OUT[:-4] + '.json', 'w'), indent=1, default=str)
        for w in ('gift_w0', 'gift_w2', 'gift_w3'):
            for o in [coop[0]] + list(coop[0].children_recursive) + ([coop[1]] if coop[1] else []): 
                try: D.objects.remove(o, do_unlink=True)
                except Exception: pass
            coop = cooper_v2(w, COOPER_GIFT['at'], COOPER_GIFT['face'], K.get('floor', 0.008)); render_one(sc, C.OUT.replace('.png', '_' + w + '.png'))
        sc.render.use_border = False
    if MODE == 'neutral' and hr is not None:                                   # the same build, Claude's head turned to her: living_deadpan
        head_pose(R, 'her', hr['AH'].head_pt(hr) + Vector((-.06, 0, .0)), cam); FACTS['boxes'] = boxes(sc, cam, info, hr, arm); FACTS['mode'] = 'deadpan'
        out2 = C.OUT.replace('neutral', 'deadpan'); json.dump(FACTS, open(out2[:-4] + '.json', 'w'), indent=1, default=str)
        if out2 != C.OUT: render_one(sc, out2)


try: main()
except Exception:
    traceback.print_exc(); sys.exit(3)
