def _st7_mats():
    """fix7 materials: cream tackle twill (a fine diagonal twill weave in the bump), gold satin-stitch border (metallic thread, fine bands), cream
    embroidery thread, velvet, holly leaf, berry, the bell's brass"""
    def mk(name, col, rough, metal=0.0, sheen=0.0, coat=0.0, wave=None):
        m = D.materials.get(name)
        if m: return m
        m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Coat Weight'].default_value = coat
        if wave:
            scale, prof, strength = wave
            tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
            wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 0.6; wv.inputs['Detail'].default_value = 1.0
            nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
            bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = strength; bm.inputs['Distance'].default_value = 0.0006
            nt.links.new(wv.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
        return m
    return dict(
        twill=mk('ST7_twill_cream', (0.80, 0.73, 0.58), 0.78, sheen=0.35, wave=(900.0, 0, 0.35)),
        gold=mk('ST7_gold_satin', (0.70, 0.47, 0.13), 0.34, metal=0.75, wave=(1600.0, 0, 0.45)),
        thread=mk('ST7_thread_cream', (0.78, 0.72, 0.58), 0.70, sheen=0.4),
        velvet=mk('ST7_velvet', (0.10, 0.003, 0.008), 0.55, sheen=1.0),
        leaf=mk('ST7_holly', (0.010, 0.060, 0.022), 0.30, coat=0.6),
        berry=mk('ST7_berry', (0.50, 0.006, 0.012), 0.22, coat=1.0),
        brass=mk('ST7_bell_gold', (0.85, 0.60, 0.20), 0.20, metal=1.0),
        slot=mk('ST7_bell_slot', (0.010, 0.008, 0.006), 0.6))


def stocking7_finish(tag, cx, toe_sg, words, body, cuff, pile, hook, front, Wd, TOP, y, h, rng):
    """fix7: the rest of the premium stocking (matches film_v5/stocking2.py): the names as cream tackle-twill applique on a gold satin-stitched border
    (two thin layers lying on the knit, cream raised over gold), a cream blanket stitch round the green heel and toe, a velvet loop, a holly sprig with
    berries and a small gold jingle bell on the fur cuff. Everything is parented to the body (the yaw/roll after this moves it all together)."""
    import bmesh, xmaslib as X
    from mathutils.bvhtree import BVHTree
    M = _st7_mats(); bpy.context.view_layer.update()
    Vb = [body.matrix_world @ v.co for v in body.data.vertices]; TB = BVHTree.FromPolygons(Vb, [tuple(p.vertices) for p in body.data.polygons])
    def hit(x, z):
        r = TB.ray_cast(Vector((x, y - 0.6, z)), Vector((0, 1, 0))); return r[0].y if r[0] is not None else None
    W2 = lambda xs, zl: (cx + toe_sg * xs, TOP + zl)                        # sock frame (xs toward the toe, z down from the hang point) -> world x, z
    # the loop: velvet
    for o in [hook]:
        for i, m_ in enumerate(o.data.materials):
            if m_ and m_.name.startswith('ST_cuff'): o.data.materials[i] = M['velvet']
    # ---- the names: cream twill over a gold border, lying on the knit
    font = D.fonts.load(os.path.join(ROOT, 'assets/fonts/InterDisplay-Black.otf'), check_existing=True)
    nl = len(words); Z_TOP, Z_BOT = float(E('ST7_ZTOP', '-0.150')), float(E('ST7_ZBOT', '-0.330'))
    cap = 0.118 if nl == 1 else 0.080; gap_l = 0.024; GOFF = float(E('ST7_BORDER', '0.050')); SPACE = 1.10
    def line_obj(word, off, name):
        cu = D.curves.new(name, 'FONT'); cu.body = word; cu.font = font; cu.size = 1.0; cu.offset = off; cu.space_character = SPACE; cu.resolution_u = 10
        t = D.objects.new(name, cu); sc.collection.objects.link(t); t.rotation_euler = (rad(90), 0, 0); return t
    # measure (cream at size 1) to fit the leg: 3.6 cm of knit each side, the gold border included
    meas = []
    for li, word in enumerate(words):
        t = line_obj(word, GOFF, f'st7m_{tag}_{li}'); bpy.context.view_layer.update(); lo, hi = wbox(t)
        c2 = line_obj(word, 0.0, f'st7c_{tag}_{li}'); bpy.context.view_layer.update(); lo2, hi2 = wbox(c2)
        meas.append((hi.x - lo.x, hi2.z - lo2.z)); D.objects.remove(t, do_unlink=True); D.objects.remove(c2, do_unlink=True)
    hcap = max(m_[1] for m_ in meas); s = cap / hcap
    kfit = min([1.0] + [(Wd - 0.072) / (w_ * s) for w_, _ in meas]); s *= kfit; cap *= kfit; gap_l *= kfit
    total = nl * cap + (nl - 1) * gap_l; zc = (Z_TOP + Z_BOT) / 2
    layers = []; facts = []
    for li, word in enumerate(words):
        zb = zc + total / 2 - li * (cap + gap_l) - cap                        # baseline (local z) of this line's cream caps
        for off, lift, mat in ((GOFF, 0.0022, M['gold']), (0.0, 0.0040, M['twill'])):
            t = line_obj(word, off, f'st7_{tag}_{li}_{"g" if off else "c"}'); t.scale = (s, s, s); bpy.context.view_layer.update()
            lo, hi = wbox(t); ref = line_obj(word, 0.0, 'st7ref'); ref.scale = (s, s, s); bpy.context.view_layer.update(); lr, hr = wbox(ref); D.objects.remove(ref, do_unlink=True)
            wx_, wz_ = W2(0.0, zb); dx = (cx - (lr.x + hr.x) / 2); dz = wz_ - lr.z           # centre on the leg by the cream letters' box; caps sit on the baseline
            t.location += Vector((dx, 0, dz)); t.data.materials.append(mat); m_ = to_mesh(t)
            m_.data.transform(m_.matrix_world); m_.matrix_world = Matrix.Identity(4)
            bm = bmesh.new(); bm.from_mesh(m_.data); bmesh.ops.triangulate(bm, faces=bm.faces[:])
            for _ in range(4): bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
            for v in bm.verts:
                yy = hit(v.co.x, v.co.z)
                v.co.y = (yy if yy is not None else y - 0.045) - lift
            bm.to_mesh(m_.data); bm.free()
            for p_ in m_.data.polygons: p_.use_smooth = True
            so = m_.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.0016; so.offset = 0.0
            layers.append(m_)
            if off == 0.0:
                bpy.context.view_layer.update(); l2, h2 = wbox(m_)
                facts.append(dict(word=word, x0=round(l2.x, 4), x1=round(h2.x, 4), z0=round(l2.z, 4), z1=round(h2.z, 4), cap_mm=round(cap * 1000, 1),
                                  below_cuff_mm=round(((TOP - 0.120) - h2.z) * 1000, 1)))
    lt = join(layers, 'LETTERS_' + tag)
    # ---- blanket stitch round the heel and the toe (cream thread on the green, legs into the patch)
    A = X.Acc(); R_ = 0.0015; LIFT = 0.0020
    def onsurf(xs, zl):
        x, z = W2(xs, zl); yy = hit(x, z)
        if yy is None or any(hit(x + ex, z + ez) is None for ex, ez in ((.012, 0), (-.012, 0), (0, .012), (0, -.012))): return None
        return Vector((x, yy - LIFT, z))
    def stitch(curve):                                                       # curve: [(xs, z, nxs, nz)] along the patch edge, n into the patch
        run = []
        def flush():
            if len(run) >= 2: X.tube_into(A, run[:], R_, 6)
            run.clear()
        acc = 0.0; prev = None
        for xs, zl, nx, nz in curve:
            p = onsurf(xs, zl)
            if p is None: flush(); prev = None; continue
            run.append(p)
            if prev is not None: acc += (p - prev).length
            prev = p
            if acc >= 0.013:
                acc = 0.0; q = onsurf(xs + nx * 0.011, zl + nz * 0.011)
                if q is not None: X.tube_into(A, [p, q], R_, 6)
        flush()
    tz = np.linspace(-0.30, -0.56, 160)
    toe = []
    for zl in tz:
        xs = TOE_X0 - TOE_K * (zl - TOE_Z) ** 2; d = -2 * TOE_K * (zl - TOE_Z)
        tvec = Vector((d, 1.0)).normalized(); nn = Vector((tvec.y, -tvec.x))
        if nn.x < 0: nn = -nn
        toe.append((xs, zl, nn.x, nn.y))
    stitch(toe)
    heel = []
    for a in np.linspace(0, 2 * math.pi, 420):
        heel.append((HEEL_C[0] + HEEL_R * math.cos(a), HEEL_C[1] + HEEL_R * math.sin(a), -math.cos(a), -math.sin(a)))
    stitch(heel)
    st = A.make('STOCKSTITCH_' + tag, [M['thread']], smooth=True)
    # ---- holly sprig, berries and a small gold jingle bell on the cuff's front (the hook side)
    bpy.context.view_layer.update()
    Vc = [cuff.matrix_world @ v.co for v in cuff.data.vertices]; TC = BVHTree.FromPolygons(Vc, [tuple(p.vertices) for p in cuff.data.polygons])
    hx, hz = W2(float(E('ST7_HOLLYX', '-0.070')), float(E('ST7_HOLLYZ', '-0.052')))
    r = TC.ray_cast(Vector((hx, y - 0.6, hz)), Vector((0, 1, 0))); yf = (r[0].y if r[0] is not None else y - 0.06) - 0.014     # on the fur
    deco = []
    def leaf(name, ang, L, Wl, tilt):
        n = 13; pts = []
        for i in range(n + 1):                                               # spiny outline: 4 spines a side
            u = i / n; wdt = Wl / 2 * math.sin(math.pi * u) ** 0.8
            spike = 1.0 + (0.30 if (i % 3 == 1) else -0.05)
            pts.append((u * L, wdt * spike))
        outline = pts + [(u, -w) for u, w in reversed(pts[1:-1])]
        bm = bmesh.new(); vs = [bm.verts.new((u, w, 0.0)) for u, w in outline]; f = bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=[f])
        for _ in range(2): bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
        ca, sa = math.cos(rad(ang)), math.sin(rad(ang))
        for v in bm.verts:                                                   # into the world: along the leaf at angle ang in the wall plane, folded along the midrib toward the lens (-y), the tip lifting
            u, w = v.co.x, v.co.y; fold = 0.004 * abs(w) / (Wl / 2) + 0.007 * (u / L) ** 2
            v.co = Vector((hx + u * ca - w * sa, yf - fold - 0.002, hz + u * sa + w * ca))
        me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(M['leaf'])
        so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.0012
        for p_ in me.polygons: p_.use_smooth = True
        return o
    for i, (ang, L) in enumerate(((200, 0.060), (340, 0.058), (105, 0.048))):
        deco.append(leaf(f'STOCKHOLLY_{tag}_{i}', ang if toe_sg > 0 else 180 - ang, L, 0.026, 8))
    for i, (dx, dz) in enumerate(((0.0, 0.006), (0.011, -0.002), (-0.010, -0.003))):
        deco.append(wb.sph(f'STOCKBERRY_{tag}_{i}', 0.0085, (hx + dx, yf - 0.006, hz + dz), M['berry'], seg=24))
    bx_, bz_ = hx + toe_sg * 0.004, hz - 0.030
    deco.append(wb.sph(f'STOCKBELL_{tag}', 0.0145, (bx_, yf - 0.010, bz_), M['brass'], seg=32))
    deco.append(wb.box(f'STOCKBELLSLOT_{tag}', (0.0175, 0.0060, 0.0030), (bx_, yf - 0.0215, bz_ - 0.004), M['slot'], 0.0008))
    deco.append(wb.torus(f'STOCKBELLRING_{tag}', 0.0042, 0.0012, (bx_, yf - 0.010, bz_ + 0.0160), M['brass'], rot=(rad(90), 0, 0)))
    deco = [to_mesh(o) if o.modifiers else o for o in deco]
    for o in [lt, cuff, pile, hook, st] + deco: o.parent = body; o.matrix_parent_inverse = body.matrix_world.inverted()
    STOCK_FACTS[tag] = dict(leg_x=[round(cx - h, 3), round(cx + h, 3)], words=facts, holly=[round(hx, 3), round(yf, 3), round(hz, 3)])
    log('stocking7', tag, STOCK_FACTS[tag]); return body, lt, cuff
