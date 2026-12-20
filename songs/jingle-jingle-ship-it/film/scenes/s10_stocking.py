"""Scene 10, window 10, pre-chorus 2 (153.26 - 167.94 s): the words stacked as a Christmas tree (star on top, the present as its foot),
chenille ULTRA!, then OUTSIDE at night: a knitted stocking as tall as the building unrolls down its front ("I hung a great big stocking")
and, close, its chenille inscription lands a line per sung word ("With a very clear inscription"): ONE (1) / CLAUDE / ULTRA. / NO
SUBSTITUTIONS. Back on ivory: the tree again in chenille, then the lettering clears and the present sets off to the right (lead-in to chant 2).
  JJ_J=5 python render.py scene s10_stocking        python scenes/s10_stocking.py checks
Onsets: the aligner (C.LINES, PRE2) matches the vocal stem burst for burst up to "inscription"; the reprise is measured (the last
pre-chorus' reprise fits this one at -40.81 s with correlation 0.89; the aligner is 0.25 to 0.5 s off there)."""
import os, sys, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core as C, pipe as P, parcel as PC

SID = "s10_stocking"; T0 = 153.26; T_IN = 153.66; T_END = 167.94
ON1 = dict(all=153.68, i=154.24, want=154.80, **{"for": 155.36}, christmas=155.60, **{"is": 155.92}, another=156.24, claude=156.80, sub=157.12)
T_U = 157.42; T_OUT = 157.76; T_HUNG = 158.03; T_CLOSE = 158.62
INS_ON = [159.55, 159.86, 160.16, 160.32, 160.64]                       # With / a / very / clear / inscription -> the five parts of the inscription
T_R = 161.17; ON2 = dict(ALL=161.23, I=161.41, WANT=161.53, FOR=161.69, CHRISTMAS=161.97, line=[162.67, 162.85, 163.31, 163.67])
T_CLEAR = 166.95; T_HOP = 167.20; T_GO = 167.52   # film2 14:35: words hold longer (was 166.28/166.70/167.14: 1.6 s of near-empty ivory in a loud bar)
SHOTS = [("enter window 10", T0, T_IN), ("the words as a tree: all / i want / for christmas / is another claude / subscription!", T_IN, T_U), ("ULTRA!", T_U, T_OUT),
         ("outside: the stocking unrolls down the building, push in: ONE (1) CLAUDE ULTRA. NO SUBSTITUTIONS.", T_OUT, T_R),
         ("the tree in chenille: ALL / I WANT / FOR CHRISTMAS / is another claude account!", T_R, T_CLEAR), ("lead-in: the present sets off to the right", T_CLEAR, T_END)]
_K = {}; F = (0, 0, C.W, C.H); SHADOW = (30, 22, 40)

def row_x(widths, cx, gap):
    tot = sum(widths) + gap * (len(widths) - 1); x = cx - tot / 2; out = []
    for w in widths: out.append(x + w / 2); x += w + gap
    return out, (cx - tot / 2, cx + tot / 2)
def box_of(bs): bs = [b for b in bs if b]; return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
def present(c, cx, ground, S, lift=0.0, squash=1.0):
    im, (ax, ay), bb = PC.parcel(1, S); kx, ky = 1.0, 1.0
    if abs(squash - 1) > 0.004: kx, ky = 2 - squash, squash; im = im.resize((int(round(im.width * kx)), int(round(im.height * ky))), Image.BILINEAR)
    x = cx - (bb[0] + bb[2]) / 2 * kx; y = ground - ay * ky - lift; c.paste(im, (int(round(x)), int(round(y))), im)
    return (x + bb[0] * kx, y + bb[1] * ky, x + bb[2] * kx, y + bb[3] * ky)
def hopsq(t, on, amp=34, dur=0.26):
    u = (t - on) / dur
    if u <= 0: return 0.0, 1.0
    if u < 1: return amp * math.sin(math.pi * u), 1.0 + 0.05 * math.sin(math.pi * u)
    v = t - on - dur; return 0.0, 1.0 - 0.10 * math.exp(-v * 16) * math.cos(v * 26)
def last_hop(t, ons, amp):
    past = [o for o in ons if o <= t]; return hopsq(t, max(past), amp) if past else (0.0, 1.0)
def bg(key, avoid, seed, n=9):
    if key not in _K:
        g = C.ground("ivory", seed=seed); C.static_flakes(g, avoid, n=n, seed=seed * 7 + 1, region=(50, 40, C.W - 50, C.H - 50)); _K[key] = g
    return _K[key].copy()
def place(canvas, layer, x, y, shadow=0.34, blur=22, off=(14, 18)):
    x, y = int(round(x)), int(round(y))
    if shadow:
        a = np.asarray(layer.split()[3]); m = int(blur * 2.5 / 4) * 4 + 8; q = 4; big = np.zeros((a.shape[0] + 2 * m, a.shape[1] + 2 * m), np.uint8); big[m:-m, m:-m] = a
        sm = cv2.GaussianBlur(cv2.resize(big, (big.shape[1] // q, big.shape[0] // q), interpolation=cv2.INTER_AREA), (0, 0), blur / q)
        sh = (cv2.resize(sm, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32) * shadow).astype(np.uint8)
        s = Image.new("RGBA", (big.shape[1], big.shape[0]), SHADOW + (0,)); s.putalpha(Image.fromarray(sh)); canvas.paste(s, (x - m + off[0], y - m + off[1]), s)
    canvas.paste(layer, (x, y), layer)
def star(size=96): return C.flake_sprite(size, C.YELLOW, seed=5)

# ------------------------------------------------------------------ the tree of words (piped)
TREE_CX = 960
def t1_kit():
    if "t1" not in _K:
        xh = 66; w = {k: C.word(txt, xh, seed=sd, colors=cols) for k, txt, sd, cols in (("all", "all", 3, ("red", "green", "blue")), ("i", "i", 4, ("lilac",)), ("want", "want", 5, ("green", "red", "orange", "blue")),
             ("for", "for", 6, ("blue", "lilac", "red")), ("christmas", "christmas", 7, ("red", "green", "lilac", "blue", "orange", "green", "red", "blue", "green")), ("is", "is", 8, None), ("another", "another", 9, None),
             ("claude", "claude", 10, ("orange", "red", "green", "blue", "lilac", "red")))}
        w["sub"] = C.word("subscription!", 98, seed=11)
        rows = [["all"], ["i", "want"], ["for", "christmas"], ["is", "another", "claude"], ["sub"]]; base = [220, 362, 504, 646, 846]; pos = {}; spans = []
        for r, y in zip(rows, base):
            xs, sp = row_x([w[k].w for k in r], TREE_CX, 46); spans.append(sp)
            for k, x in zip(r, xs): pos[k] = (x, y)
        _K["t1"] = dict(w=w, pos=pos, spans=spans, base=base, rows=rows, star_y=50, foot=1046)
    return _K["t1"]
def shot_t1(t, final=False):
    k = t1_kit(); avoid = [(sp[0] - 10, y - 150, sp[1] + 10, y + 50) for sp, y in zip(k["spans"], k["base"])] + [(890, 6, 1030, 94), (880, 930, 1040, 1060)]
    c = bg("T1", avoid, seed=41); bx = {}
    for key, (x, y) in k["pos"].items(): bx[key] = k["w"][key].draw(c, x, y, p=1 if final else C.prog(t, ON1[key], 0.34 if key in ("christmas", "sub", "another") else 0.20), anchor="base")
    st = star(64); sk = 1 if final else C.pop(t - T_IN + 0.02, 14, 18) * (1 + 0.08 * C.pulse(t, list(ON1.values()), 9)); s2 = st.resize((max(2, int(st.width * sk)), max(2, int(st.height * sk))), Image.BILINEAR).rotate(0 if final else 8 * math.sin(t * 2.2), resample=Image.BICUBIC)
    c.paste(s2, (int(TREE_CX - s2.width / 2), int(k["star_y"] - s2.height / 2)), s2)
    lift, sq = (0.0, 1.0) if final else last_hop(t, [ON1["all"], ON1["want"], ON1["christmas"], ON1["another"], ON1["sub"]], 26)
    pb = present(c, TREE_CX, k["foot"], 82, lift=lift, squash=sq)
    return (c, bx, pb) if final else C.cam(c, t, T_IN, hits=[ON1["all"], ON1["want"], ON1["christmas"], ON1["another"], ON1["sub"]])

# ------------------------------------------------------------------ ULTRA!
U_KICK = 0.014; T2_KICK = 0.012; T2_PUSH = 0.003
def cam_z(t, t0, hits, push=0.006, base=1.012, kick=0.013): return base + push * (t - t0) + C.pulse(t, hits, 9, kick)
def edge_margin(fn, t0, t1, zfn):
    """the smallest distance of any lettering to a frame edge over every frame of a shot, pops and the camera's zoom included."""
    worst = (1e9, 0.0)
    for i in range(int(round(t0 * C.FPS)), int(round(t1 * C.FPS))):
        t = i / C.FPS; bs = [b for b in fn(t, raw=True)[1] if b]; z = zfn(t)
        for b in bs:
            m = min(960 + (b[0] - 960) * z, C.W - (960 + (b[2] - 960) * z), 540 + (b[1] - 540) * z, C.H - (540 + (b[3] - 540) * z)) - 4      # 4 px for the sway
            if m < worst[0]: worst = (m, t)
    return worst
def shot_u(t, final=False, raw=False):
    if "u" not in _K: _K["u"] = C.chen("ULTRA!", h=296, seed=4, colors=("green", "red", "lilac", "blue", "orange", "green"))
    c = bg("U", [(120, 280, 1800, 800), (1700, 880, 1860, 1010)], seed=43, n=8); b = _K["u"].draw(c, 960, 530, scale=1 if final else C.pop(t - T_U, 22, 20)); pb = present(c, 1780, 990, 62)
    if raw: return c, [b]
    return (c, b) if final else C.cam(c, t, T_U, hits=[T_U], kick=U_KICK)

# ------------------------------------------------------------------ the stocking (knitted, built once)
SW, SH_ = 940, 1070; LEG = (40, 640); LEG_AX = 340; CUFF = (16, 24, 664, 176)
INS = [("ONE (1)", 78, 272, ("white", "yellow", "lilac", "white", "yellow", "white", "lilac")), ("CLAUDE", 78, 388, ("yellow", "white", "lilac", "white", "yellow", "lilac")),
       ("ULTRA.", 78, 504, ("lilac", "white", "yellow", "white", "lilac", "yellow")), ("NO", 78, 620, ("white", "yellow")), ("SUBSTITUTIONS.", 46, 874, ("yellow", "white", "lilac"))]
FOOT = (78, 780)                                                        # the clear red of the foot, left of the green toe (stocking px)
def stocking():
    if "st" not in _K:                                                    # r2 (her f4830 note): the premium stocking (film_v5/stocking2.py); the old one is stocking_v1()
        import stocking2 as S2; _K["st"] = P.cached(S2.build, 10, ver=2)
    return _K["st"]
def stocking_v1():
    if "st" not in _K:
        rs = np.random.RandomState(10); m = Image.new("L", (SW, SH_), 0); d = ImageDraw.Draw(m)
        d.polygon([(40, 120), (640, 120), (640, 640), (700, 706), (800, 736), (872, 796), (894, 876), (862, 956), (780, 996), (400, 1006), (160, 996), (70, 936), (40, 846)], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(1.2)); a = np.asarray(m, np.float32) / 255
        yy, xx = np.mgrid[0:SH_, 0:SW].astype(np.float32); cw_, ch_ = 18.0, 15.0; u = (xx % cw_) / cw_; v = (yy % ch_) / ch_
        knit = 1 + 0.085 * np.sin(2 * math.pi * (v - np.abs(u - 0.5) * 1.15)) - 0.07 * np.exp(-(np.minimum(u, 1 - u) / 0.09) ** 2)
        n2 = cv2.GaussianBlur(rs.normal(0, 1, (SH_, SW)).astype(np.float32), (0, 0), 22); knit *= 1 + 0.03 * n2 / n2.std()
        dt = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5); pill = 0.70 + 0.36 * (1 - np.exp(-dt / 90.0)); light = 1.06 - 0.16 * (xx / SW) - 0.08 * (yy / SH_)
        red = np.array((204, 36, 46), np.float32); green = np.array((30, 112, 66), np.float32); cream = np.array((246, 240, 228), np.float32)
        toe = ((xx - 912) ** 2 + (yy - 880) ** 2 < 128 ** 2); heel = ((xx - 10) ** 2 + (yy - 1010) ** 2 < 96 ** 2); stripe = np.zeros_like(toe)
        base = np.where((toe | heel)[..., None], green[None, None], red[None, None]); base = np.where(stripe[..., None], cream[None, None], base)
        rgb = np.clip(base * (knit * pill * light)[..., None], 0, 255)
        # the cuff: cream, fluffy (many soft tufts), a soft shadow where it sits on the knit
        fz = Image.new("L", (SW, SH_), 0); d = ImageDraw.Draw(fz); d.rounded_rectangle(CUFF, radius=40, fill=255)
        for _ in range(900):
            side = rs.randint(0, 4); r = rs.uniform(9, 20)
            x = rs.uniform(CUFF[0], CUFF[2]) if side < 2 else (CUFF[0] if side == 2 else CUFF[2]) + rs.uniform(-6, 6); y = (CUFF[1] if side == 0 else CUFF[3]) + rs.uniform(-6, 6) if side < 2 else rs.uniform(CUFF[1], CUFF[3])
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        fa = np.asarray(fz.filter(ImageFilter.GaussianBlur(2.0)), np.float32) / 255; tuft = cv2.GaussianBlur(rs.uniform(-1, 1, (SH_, SW)).astype(np.float32), (0, 0), 5.0)
        lit = 1.02 - 0.14 * np.clip((yy - CUFF[1]) / (CUFF[3] - CUFF[1]), 0, 1) - 0.06 * (xx / SW) + 0.10 * tuft / (np.abs(tuft).max() + 1e-6)
        fur = np.array((250, 247, 240), np.float32)[None, None] * np.clip(lit, 0.72, 1.04)[..., None]
        sh = cv2.GaussianBlur(fa, (0, 0), 12); sh = np.roll(sh, 16, axis=0); rgb = rgb * (1 - 0.34 * np.clip(sh - fa, 0, 1))[..., None]
        rgb = rgb * (1 - fa[..., None]) + fur * fa[..., None]; al = np.clip(a + fa, 0, 1)
        im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), "RGBA")
        # the loop it hangs by
        lp, (lx, ly) = P.bead_layer([("s", [(96, 40), (80, 4), (104, -14), (128, 4), (116, 40)])], 7, (204, 36, 46), shadow=0.0); full = Image.new("RGBA", (SW, SH_ + 30), (0, 0, 0, 0)); full.paste(lp, (lx, ly + 30), lp); full.alpha_composite(im, (0, 30))
        # the inscription. pipe.chenille sets every glyph at the top of the line, so a full stop is made as its own piece and put on the baseline here.
        def part(i, h):
            txt, _, cy, cols = INS[i]; word = txt.rstrip("."); sp = [C.chen(word, h=h, seed=len(txt) + 3, colors=cols)]
            if txt.endswith("."): sp.append(C.chen(".", h=h, seed=7 + i, colors=(cols[len(word) % len(cols)],)))
            return sp
        parts = [part(i, INS[i][1]) for i in range(5)]; h_ = INS[4][1]; width = lambda sp: sum(x.w for x in sp) + 8 * (len(sp) - 1)
        while width(parts[4]) > LEG[1] - LEG[0] - 80 and h_ > 40: h_ -= 2; parts[4] = part(4, h_)        # final (her QA note 3): every line on the leg, none in the foot
        placed = []; Y0, Y1 = 220, 712; hh = [sp[0].h - (18 if i == 0 else 0) for i, sp in enumerate(parts)]     # ONE (1): its brackets reach past the capitals; space by the capitals
        g = (Y1 - Y0 - sum(hh)) / 4; top = Y0                                                                                   # five lines, equal gaps, on the leg axis
        for i, sp in enumerate(parts):
            xs, _ = row_x([x.w for x in sp], LEG_AX, 8); cy = top + hh[i] / 2; top += hh[i] + g
            placed.append([(x_, xs[j], cy if j == 0 else cy + sp[0].h / 2 - x_.h / 2) for j, x_ in enumerate(sp)])
        _K["st"] = dict(im=full, parts=placed, hang=(104, 16), foot_h=h_)
    return _K["st"]
def stocking_layer(n_lines=0, pops=()):
    """the stocking with the first n_lines parts of the inscription on (pops[i]: scale of part i while it lands). -> layer, one box per part."""
    st = stocking(); im = st["im"].copy(); boxes = []
    for i in range(n_lines): boxes.append(box_of([sp.draw(im, x, y, scale=pops[i] if i < len(pops) else 1.0) for sp, x, y in st["parts"][i]]))
    return im, boxes

# ------------------------------------------------------------------ outside: one shot in the building's world. Wide: the stocking unrolls
# from the roof to the ground on "hung"; on the bar line the camera pushes in until the stocking fills the frame height, and the inscription lands.
# Works on the cast plate (4K world, C.geom()) and on the 2D drawing if building_plate.json is absent: everything is derived from C.geom().
T_PUSH = T_CLOSE; PUSH_DUR = 0.85; ST_CX = 455          # ST_CX: the stocking's visible centre inside its sprite
def stage():
    """the world around the building, resampled so 1 stocking px = 1 stage px (the close framing is then 1:1, nothing upscaled on the plate)."""
    if "stg" not in _K:
        g = C.geom(); world, wins = C.building(title=False); ks = (g["ground_y"] - g["roof_y"]) / 1040.0; fx = (g["facade"][0] + g["facade"][1]) / 2
        hW = (g["ground_y"] - g["roof_y"]) * 1.21; wW = hW * 16 / 9; x0 = fx - wW / 2; y0 = g["roof_y"] - hW * 0.105
        x0 = max(0, min(x0, g["size"][0] - wW)); y0 = max(0, min(y0, g["size"][1] - hW))
        sw, sh = int(round(wW / ks)), int(round(hW / ks)); a = np.asarray(world.convert("RGB")); M = np.float32([[1 / ks, 0, -x0 / ks], [0, 1 / ks, -y0 / ks]])
        img = Image.fromarray(cv2.warpAffine(a, M, (sw, sh), flags=cv2.INTER_AREA if ks > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
        sx = (fx - ST_CX * ks - x0) / ks; sy = (g["roof_y"] - 30 * ks - y0) / ks                     # where the stocking sprite goes on the stage (its loop on the roof line)
        cfg = C._plate_cfg() if hasattr(C, "_plate_cfg") else None; sign = (cfg or {}).get("sign"); roof = (g["roof_y"] - y0) / ks; ground = (g["ground_y"] - y0) / ks
        top = ((sign[1] - y0) / ks if sign else roof - 40) - 26; hC = ground + 30 - top; wC = hC * 16 / 9; cxs = sx + ST_CX          # close: the whole roof sign above the cuff, the toe on the ground
        close = (cxs - wC / 2, top, cxs + wC / 2, top + hC); wide = (0, 0, sw, sw * 9 / 16)
        _K["stg"] = dict(img=img, sx=sx, sy=sy, close=close, wide=wide, ks=ks, kc=C.W / wC, facade=((g["facade"][0] - x0) / ks, (g["facade"][1] - x0) / ks), roof=roof, ground=ground, plate=g["size"][0] > C.W, sign=bool(sign))
    return _K["stg"]
def shot_out(t, final=False):
    sg = stage(); st = stocking(); c = sg["img"].copy(); u = 1.0 if final else C.ease_out(C.prog(t, T_HUNG, 0.36), 2); boxes = []
    if u > 0:
        n = 5 if final else sum(1 for on in INS_ON if t >= on); pops = [1.0 if final else C.pop(t - on, 20, 19) for on in INS_ON[:n]]; lay, boxes = stocking_layer(n, pops)
        if u < 1: lay = lay.crop((0, 0, lay.width, int(lay.height * (0.16 + 0.84 * u))))
        else:
            v = t - T_HUNG - 0.36; ang = 0.0 if final else 1.3 * math.exp(-v * 1.1) * math.sin(v * 6.5) + 0.5 * math.sin((t - T_HUNG) * 1.9) + 0.3 * C.pulse(t, INS_ON, 7) * math.sin((t - T_CLOSE) * 9)
            if abs(ang) > 0.02: lay = lay.rotate(ang, resample=Image.BICUBIC, center=st["hang"])
        place(c, lay, sg["sx"], sg["sy"], shadow=0.46, blur=24, off=(16, 20))
        if u < 1:                                               # the roll still to come: a red knit roll at the unrolling edge
            d = ImageDraw.Draw(c); y = sg["sy"] + lay.height; d.rounded_rectangle((sg["sx"] + 30, y - 26, sg["sx"] + 650, y + 26), radius=26, fill=(150, 16, 30), outline=(104, 10, 22), width=3)
    k = 1.0 if final else C.ease(C.prog(t, T_PUSH, PUSH_DUR)); rect = tuple(C.lerp(a_, b_, k) for a_, b_ in zip(sg["wide"], sg["close"]))
    if final: return c, [tuple((v + (sg["sx"] - sg["close"][0] if i % 2 == 0 else sg["sy"] - sg["close"][1])) * sg["kc"] for i, v in enumerate(b)) for b in boxes]
    fr = C.crop_rect(c, rect); return C.snow(fr, t, n=70, seed=3, strength=0.8, fluffy=True)

# ------------------------------------------------------------------ the tree again, in chenille; then it clears and the present sets off
def t2_kit():
    if "t2" not in _K:
        rows = [[("ALL", ("red", "green", "blue"))], [("I", ("lilac",)), ("WANT", ("green", "orange", "red", "blue"))], [("FOR", ("blue", "red", "green")), ("CHRISTMAS", ("red", "green", "lilac", "blue", "orange", "green", "red", "blue", "lilac"))]]
        hs = (150, 150, 134); cy = (212, 400, 580); sp = []; items = []
        for r, h, y in zip(rows, hs, cy):
            ss = [C.chen(x, h=h, seed=50 + len(items) + i, colors=cs) for i, (x, cs) in enumerate(r)]; xs, span = row_x([s.w for s in ss], TREE_CX, 0.40 * h); sp.append(span)
            for s, x, (txt, _) in zip(ss, xs, r): items.append((txt, s, x, y))
        ws = [C.word(x, 60, seed=60 + i) for i, x in enumerate(("is", "another", "claude", "account!"))]; xs3, sp3 = row_x([s.w for s in ws], TREE_CX, 40)
        _K["t2"] = dict(items=items, ws=ws, xs3=xs3, sp=sp, sp3=sp3, cy=cy, y3=828, star_y=60, foot=1046)
    return _K["t2"]
def shot_t2(t, final=False, raw=False):
    k = t2_kit(); avoid = [(sp[0] - 10, y - 100, sp[1] + 10, y + 100) for sp, y in zip(k["sp"], k["cy"])] + [(k["sp3"][0] - 10, k["y3"] - 150, k["sp3"][1] + 10, k["y3"] + 50), (880, 6, 1040, 116), (860, 900, 1060, 1060)]
    c = bg("T2", avoid, seed=44, n=8); bx = []; out = 0.0 if final else C.prog(t, T_CLEAR, 0.50)
    def gone(j, n_): return 1.0 if final else 1 - C.ease(C.clamp((out * (n_ + 2.0) - j) / 2.0))        # the lines leave from the top down
    for j, (txt, s, x, y) in enumerate(k["items"]):
        on = ON2[txt]; g = gone([0, 1, 1, 2, 2][j], 5)
        if (final or t >= on) and g > 0.02: bx.append(s.draw(c, x, y, scale=(1 if final else C.pop(t - on, 22, 20)) * g))
    g3 = gone(3, 5)
    for s, x, on in zip(k["ws"], k["xs3"], ON2["line"]):
        if g3 > 0.02: bx.append(s.draw(c, x, k["y3"], p=1 if final else C.prog(t, on, 0.24), anchor="base", alpha=g3))
    gs = gone(-1, 5); st = star(90)
    if gs > 0.02:
        sk = (1 if final else C.pop(t - T_R + 0.02, 14, 18) * (1 + 0.10 * C.pulse(t, [ON2["ALL"], ON2["CHRISTMAS"]] + ON2["line"], 9))) * gs; s2 = st.resize((max(2, int(st.width * sk)), max(2, int(st.height * sk))), Image.BILINEAR).rotate(0 if final else 8 * math.sin(t * 2.2), resample=Image.BICUBIC)
        c.paste(s2, (int(TREE_CX - s2.width / 2), int(k["star_y"] - s2.height / 2)), s2)
    # the present: the tree's foot, then (lead-in) two hops to the bottom left and off to the right
    px, lift, sq = TREE_CX, 0.0, 1.0
    if not final:
        if t < T_HOP: lift, sq = last_hop(t, [ON2["ALL"], ON2["CHRISTMAS"], ON2["line"][0], ON2["line"][3], 165.42], 26)
        elif t < T_GO:
            u = C.prog(t, T_HOP, T_GO - T_HOP); h = int(u * 2 - 1e-6); v = u * 2 - h; px = TREE_CX + (PX_LEFT - TREE_CX) * (h + C.ease(v)) / 2; lift = 150 * math.sin(math.pi * v)
        else: px = PX_LEFT + GO_V * (t - T_GO); lift, sq = hopsq(t, T_GO - 0.26, 0, 0.26); lift = 10 * abs(math.sin((t - T_GO) * 9))
    pb = present(c, px, k["foot"], 96, lift=lift, squash=sq)
    if raw: return c, bx
    return (c, bx, pb) if final else C.cam(c, t, T_R, hits=T2_HITS, kick=T2_KICK, push=T2_PUSH)
T2_HITS = [ON2["ALL"], ON2["CHRISTMAS"]] + ON2["line"] + [T_GO]
PX_LEFT = 250; GO_V = 230.0

# ------------------------------------------------------------------ the scene
def inner(t):
    if t < T_U: return shot_t1(t)
    if t < T_OUT: return shot_u(t)
    if t < T_R: return shot_out(t)
    return shot_t2(t)
def render(t):
    if t < T_IN:
        if "in" not in _K: _K["in"] = inner(T_IN)
        return C.enter(t, T0, 10, _K["in"])
    return inner(t)

def checks():
    P.CHECKS.clear()
    def note(s): P.CHECKS.append(s); print(s, flush=True)
    c, bx, pb = shot_t1(0, True); k = t1_kit()
    for r in k["rows"]: C.check(f"tree 1: '{' '.join(r).replace('sub', 'subscription!')}' on the frame axis", box_of([bx[x] for x in r]), F)
    C.check("tree 1: the present (the tree's foot) on the frame axis", pb, F); ws = [int(sp[1] - sp[0]) for sp in k["spans"]]
    note(f"{'PASS' if all(ws[i] < ws[i + 1] for i in range(4)) else 'FAIL'}  tree 1: each line is wider than the one above (widths {ws}); x-height 66 px (98 for the last line)")
    c, b = shot_u(0, True); C.check("ULTRA! centred in the frame", b, F, "xy", 3.0)
    sg = stage(); c, bs = shot_out(0, True); st = stocking(); kc = sg["kc"]; fx = lambda v: (sg["sx"] + v - sg["close"][0]) * kc; leg = (fx(LEG[0]), 0, fx(LEG[1]), 1080)
    vis = (sg["sx"] + 16, 0, sg["sx"] + 894, 10); C.check("outside: the stocking (cuff to toe) on the building's axis", vis, (sg["facade"][0] - 200, 0, sg["facade"][1] + 200, 10), tol=1.0)
    C.check("close: the stocking (cuff to toe) on the frame axis", (fx(16), 0, fx(894), 10), F, tol=1.0)
    note(f"INFO  outside: {'cast plate world' if sg['plate'] else '2D drawing (building_plate.json absent)'}; the stocking hangs from the roof line to the ground; the wide framing shows {sg['wide'][2] / (sg['close'][2] - sg['close'][0]):.2f}x the close one; slow push in {T_PUSH}-{T_PUSH + PUSH_DUR:.2f}; the first line lands at {INS_ON[0]}; the close framing keeps the whole roof sign in frame above the cuff ({'sign in plate' if sg['sign'] else 'no sign'})")
    for (txt, h, _, _), b in zip(INS[:4], bs[:4]): C.check(f"close: '{txt}' on the stocking's leg axis", b, leg)
    C.check("close: 'SUBSTITUTIONS.' on the stocking's leg axis", bs[4], leg)
    caps = [round((b[3] - b[1]) * 1) for b in bs]          # r2: measured on screen (appliqué letters incl. their gold border)
    note(f"{'PASS' if min(caps) >= 49 else 'FAIL'}  close: the appliqué lines are {caps} px tall on screen (gold border included); bar 49 px")
    cys = [(b[1] + b[3]) / 2 for b in bs[:4]]; pitch = [round(cys[i + 1] - cys[i]) for i in range(3)]; gaps = [round(bs[i + 1][1] - bs[i][3]) for i in range(3)]
    g5 = [round(bs[i + 1][1] - bs[i][3]) for i in range(4)]; cuff = (sg['sy'] + st['cuff_bottom'] - sg['close'][1]) * kc          # cuff_bottom is in the sprite's own px (its loop margin included)
    note(f"{'PASS' if max(g5) - min(g5) <= 4 and min(g5) >= 12 else 'FAIL'}  close: the five lines sit with equal clear gaps between them ({g5} px)")
    note(f"{'PASS' if bs[0][1] - cuff >= 20 else 'FAIL'}  close: the inscription never touches the fur cuff (first line top y {bs[0][1]:.0f}, cuff bottom y {cuff:.0f}: {bs[0][1] - cuff:.0f} px clear)")
    m, tm = edge_margin(shot_u, T_U, T_OUT, lambda t: cam_z(t, T_U, [T_U], kick=U_KICK)); note(f"{'PASS' if m >= 70 else 'FAIL'}  ULTRA!: at least {m:.0f} px to every frame edge on every frame, pop and camera pulse included (tightest at {tm:.2f} s)")
    m, tm = edge_margin(shot_t2, T_R, T_END, lambda t: cam_z(t, T_R, T2_HITS, push=T2_PUSH, kick=T2_KICK)); note(f"{'PASS' if m >= 70 else 'FAIL'}  tree 2: at least {m:.0f} px to every frame edge on every frame, pops and camera pulses included (tightest at {tm:.2f} s)")
    c, bx, pb = shot_t2(0, True); k = t2_kit()
    C.check("tree 2: chenille 'ALL' on the frame axis", bx[0], F); C.check("tree 2: chenille 'I WANT' on the frame axis", box_of(bx[1:3]), F); C.check("tree 2: chenille 'FOR CHRISTMAS' on the frame axis", box_of(bx[3:5]), F)
    C.check("tree 2: 'is another claude account!' on the frame axis", box_of(bx[5:9]), F); C.check("tree 2: the present on the frame axis", pb, F)
    ws = [int(sp[1] - sp[0]) for sp in k["sp"]] + [int(k["sp3"][1] - k["sp3"][0])]; note(f"{'PASS' if all(ws[i] < ws[i + 1] for i in range(3)) and max(ws) <= 1700 else 'FAIL'}  tree 2: line widths {ws} (each wider than the one above, all inside the frame)")
    note(f"INFO  lead-in: lettering clears from {T_CLEAR}, the present hops to x {PX_LEFT} by {T_GO} and travels right at {GO_V:.0f} px/s: at {T_END} it is at x {PX_LEFT + GO_V * (T_END - T_GO):.0f}, bottom left, on clean ivory")
    C.save_checks(SID)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
