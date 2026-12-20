"""r2 (her f2800 note: "Slop empire should be funnier with covers from all my YouTube videos thumbnails"): 91.44-93.60 s,
"She has a slop empire to build!". A night skyline whose buildings are made of her real YouTube thumbnails (all 47 published videos,
build/r2_thumbs/<id>.jpg, fetched from i.ytimg.com, shown exactly as they are: no crop, no recolour, no distortion; only placed and moved).
The steel skeletons stand; thumbnails drop into their slots floor by floor on the words, the camera pulls back from the street to the whole
empire, "slop empire" is piped in the sky on its words, "est. tonight" under it, and the last thumbnail (Look What I Can Do, her biggest)
lands as the billboard on the tallest tower on "build". Pure function of t.
"""
import os, math, glob, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import core as C, pipe as P

T0, T1 = 91.44, 93.60
T_SLOP, T_EMPIRE, T_EST, T_BUILD = 91.92, 92.48, 92.96, 93.12
WW, WH = 3840, 2160; GROUND = 1975
TW, TH = 340, 191; MUL = 10; BORDER = 16; TGAP = 26
THUMBS = os.path.join(C.BUILD, "r2_thumbs")
HERO = "SpaSjbRM8nQ"                                     # Look What I Can Do: the billboard on the tallest tower
TOWERS = [(1, 4), (2, 3), (1, 6), (2, 5), (1, 6), (2, 3), (1, 5)]       # (thumbnails across, floors)
BILL = [(0, "bill"), (1, "bill"), (3, "hero"), (5, "bill")]              # rooftop billboards: tower index
_S = {}

def thumbs():
    if "th" not in _S:
        ids = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(THUMBS, "*.jpg")))
        ims = {i: Image.open(os.path.join(THUMBS, i + ".jpg")).convert("RGB").resize((TW, TH), Image.LANCZOS) for i in ids}
        _S["th"] = ims
    return _S["th"]

def layout():
    """-> slots [(x, y, id, land_time, kind)], tower rects, billboard rects. Deterministic."""
    if "lay" in _S: return _S["lay"]
    ims = thumbs(); ids = sorted(ims); rnd = random.Random(7); rest = [i for i in ids if i != HERO]; rnd.shuffle(rest)
    widths = [c * TW + (c - 1) * MUL + 2 * BORDER for c, _ in TOWERS]; x = (WW - sum(widths) - TGAP * (len(TOWERS) - 1)) / 2
    towers = []; slots = []
    for k, ((cols, rows), w) in enumerate(zip(TOWERS, widths)):
        h = rows * TH + (rows - 1) * MUL + 2 * BORDER; towers.append((x, GROUND - h, x + w, GROUND))
        for r in range(rows):
            for c in range(cols): slots.append(dict(x=x + BORDER + c * (TW + MUL), y=GROUND - BORDER - (r + 1) * TH - r * MUL, row=r, tower=k, kind="slot"))
        x += w + TGAP
    bills = []
    for k, kind in BILL:
        tx0, ty0, tx1, _ = towers[k]; cx = (tx0 + tx1) / 2; bw, bh = TW + 2 * 18, TH + 2 * 18; by = ty0 - 54 - bh
        bills.append(dict(x=cx - TW / 2, y=by + 18, frame=(cx - bw / 2, by, cx + bw / 2, by + bh), legs=(cx, by + bh, ty0), tower=k, kind=kind))
    # who goes where: bottom floors first; the hero is the last, on the tallest tower's billboard
    order = sorted(slots, key=lambda s: (s["row"], (s["tower"] * 5) % 7)); n = len(order)
    pre = int(n * 0.42)                                            # already standing when the shot opens
    drop_t = np.linspace(T0 + 0.02, T_EST - 0.06, n - pre)
    for j, s in enumerate(order): s["land"] = (T0 - 1.0) if j < pre else float(drop_t[j - pre])
    for b, tl in zip([b for b in bills if b["kind"] == "bill"], (T_EMPIRE - 0.10, T_EMPIRE + 0.12, T_EST + 0.02)): b["land"] = tl
    for b in bills:
        if b["kind"] == "hero": b["land"] = T_BUILD
    allp = order + [b for b in bills if b["kind"] == "bill"]; ids_for = rest[:len(allp)]
    for s, i in zip(allp, ids_for): s["id"] = i
    for b in bills:
        if b["kind"] == "hero": b["id"] = HERO
    _S["lay"] = (order, towers, bills); return _S["lay"]

def static_world():
    """sky, far skyline, snowy ground, the steel skeletons with empty dark slots, billboard frames (bulbs) and legs."""
    if "w" in _S: return _S["w"]
    order, towers, bills = layout()
    sky = P.backdrop("night", seed=21, centre=(0.5, 0.40)).convert("RGB").resize((WW, WH), Image.BICUBIC); im = sky.copy(); d = ImageDraw.Draw(im)
    rs = random.Random(3)
    for k in range(36):                                            # a far, dim skyline (no detail: it is behind the empire)
        w = rs.randint(120, 260); h = rs.randint(260, 760); x = rs.randint(-60, WW - 60); d.rectangle((x, GROUND - h, x + w, GROUND), fill=(22, 32, 66))
        for wy in range(GROUND - h + 30, GROUND - 40, 46):
            for wx in range(x + 18, x + w - 18, 38):
                if rs.random() < 0.22: d.rectangle((wx, wy, wx + 14, wy + 20), fill=(96, 92, 70))
    # the ground: snow, with the street's warm glow
    g = np.asarray(im, np.float32).copy(); yy = np.arange(WH)[:, None].astype(np.float32)
    snow = np.clip((yy - GROUND) / 18 + 0.5, 0, 1); col = np.array((214, 224, 242), np.float32) * (1.0 - 0.18 * np.clip((yy - GROUND) / (WH - GROUND), 0, 1))
    g = g * (1 - snow[..., None]) + col[:, None, :] * snow[..., None]; im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "RGB"); d = ImageDraw.Draw(im)
    P.sugar_snow(im, y=GROUND + 6, seed=5, amp=10) if hasattr(P, "sugar_snow") else None; d = ImageDraw.Draw(im)
    steel, slot = (34, 38, 52), (10, 12, 20)
    for (x0, y0, x1, y1) in towers:
        d.rectangle((x0, y0, x1, y1), fill=steel); d.rectangle((x0 - 10, y0 - 14, x1 + 10, y0 + 6), fill=(46, 52, 70))          # the cornice
        d.rounded_rectangle((x0 - 16, y0 - 34, x1 + 16, y0 - 6), radius=14, fill=(238, 244, 252))                                # snow on the roof
        for k in range(int((x1 - x0) / 46)): ix = x0 + 10 + k * 46 + rs.randint(-8, 8); d.polygon([(ix, y0 + 4), (ix + 10, y0 + 4), (ix + 5, y0 + 26 + rs.randint(0, 22))], fill=(222, 234, 250))
    for s in order: d.rectangle((s["x"], s["y"], s["x"] + TW - 1, s["y"] + TH - 1), fill=slot)
    for b in bills:
        cx, yb, yt = b["legs"]; fx0, fy0, fx1, fy1 = b["frame"]
        for lx in (cx - TW * 0.30, cx + TW * 0.30): d.rectangle((lx - 7, yb, lx + 7, yt), fill=(52, 56, 70))
        d.rectangle((fx0, fy0, fx1, fy1), fill=(28, 30, 40)); d.rectangle((b["x"], b["y"], b["x"] + TW - 1, b["y"] + TH - 1), fill=slot)
    # the antenna on the tallest tower
    x0, y0, x1, _ = towers[3]; ax = (x0 + x1) / 2 + 150; d.rectangle((ax - 5, y0 - 330, ax + 5, y0 - 30), fill=(60, 64, 80))
    _S["w"] = (im, (ax, y0 - 336)); return _S["w"]

def bulbs(d, b, t, on):
    fx0, fy0, fx1, fy1 = b["frame"]; per = list(np.linspace(0, 1, 60, endpoint=False))
    for k, u in enumerate(per):
        L = 2 * ((fx1 - fx0) + (fy1 - fy0)); s = u * L; w, h = fx1 - fx0, fy1 - fy0
        if s < w: x, y = fx0 + s, fy0
        elif s < w + h: x, y = fx1, fy0 + s - w
        elif s < 2 * w + h: x, y = fx1 - (s - w - h), fy1
        else: x, y = fx0, fy1 - (s - 2 * w - h)
        lit = on and ((k + int(t * 12)) % 3 != 0); c = (255, 226, 150) if lit else (90, 78, 54); r = 6 if lit else 5
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)

def world(t):
    base, ant = static_world(); im = base.copy(); order, towers, bills = layout(); ims = thumbs()
    mask = Image.new("L", (WW, WH), 0); md = ImageDraw.Draw(mask); glow = Image.new("RGB", (WW, WH), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    def drop(s, kind="slot"):
        u = t - s["land"]
        if u < -0.30: return
        if u < 0: y = s["y"] - 1400 * (-u / 0.30) ** 2                                  # falls in (ease-in) over its last 0.30 s
        else: y = s["y"] - 26 * math.exp(-u * 14) * abs(math.sin(u * 22))              # a small bounce as it seats
        x = s["x"]; th = ims[s["id"]]; im.paste(th, (int(round(x)), int(round(y)))); md.rectangle((x, y, x + TW - 1, y + TH - 1), fill=255)
        mean = tuple(int(v) for v in np.asarray(th).reshape(-1, 3).mean(0)); gd.rectangle((x, y, x + TW, y + TH), fill=mean)
    for s in order: drop(s)
    d = ImageDraw.Draw(im)
    for b in bills:
        on = t >= b["land"] - 0.02; bulbs(d, b, t, on); drop(b)
    # the antenna's red light blinks
    if int((t - T0) * 2.2) % 2 == 0: r = 14; d.ellipse((ant[0] - r, ant[1] - r, ant[0] + r, ant[1] + r), fill=(255, 60, 60))
    # glow of the screens on the snow and in the air (added only outside the thumbnails, which stay exactly as they are)
    gl = np.asarray(glow.resize((WW // 8, WH // 8), Image.BILINEAR), np.float32); gl = cv2.GaussianBlur(gl, (0, 0), 9); gl = cv2.resize(gl, (WW, WH), interpolation=cv2.INTER_LINEAR)
    a = np.asarray(im, np.float32); m = np.asarray(mask, np.float32)[..., None] / 255; a = a + gl * 0.28 * (1 - m)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")

TXH = 80
def title(fr, t):
    """'slop empire' piped in the sky of the frame (frame px, after the camera), 'est. tonight' after it on the same baseline; 4%+ headroom."""
    ws = [C.word("slop", TXH, seed=22, on_light=False, colors=("lilac", "yellow", "green", "red")), C.word("empire", TXH, seed=27, on_light=False, colors=("orange", "blue", "red", "white", "green", "lilac"))]
    f = C.mono(46, True); s = "est. tonight"; bb = f.getbbox(s); ew = bb[2] - bb[0]; gap, egap = 44, 48
    asc = max(w.base - w.ink[1] for w in ws); base = 52 + asc; tot = ws[0].w + gap + ws[1].w + egap + ew; x = C.W / 2 - tot / 2
    pos = [(x + ws[0].w / 2, base), (x + ws[0].w + gap + ws[1].w / 2, base)]
    for w, (cx, cy), on, dur in zip(ws, pos, (T_SLOP, T_EMPIRE), (0.40, 0.46)):
        if t >= on: w.draw(fr, cx, cy, p=C.prog(t, on, dur), anchor="base")
    full = [(cx - w.w / 2, cy - (w.base - w.ink[1]), cx + w.w / 2, cy + (w.ink[3] - w.base)) for w, (cx, cy) in zip(ws, pos)]; tb = (full[0][0], min(f_[1] for f_ in full), full[1][2], max(f_[3] for f_ in full))
    lx = tb[2] + egap - bb[0]; ly = base - bb[3]; eb = (lx + bb[0], ly + bb[1], lx + bb[2], base)
    if t >= T_EST: ImageDraw.Draw(fr).text((lx, ly), C.typed(s, t, T_EST, T_EST + 0.24), font=f, fill=(236, 240, 250))
    return tb, eb, (tb[0], tb[1], eb[2], max(tb[3], eb[3]))

def cam_rect(t):
    close = (900, 1110, 2700, 2122.5); wide = (0, 0, WW, WH); u = C.ease(C.prog(t, T0, 0.70))
    s0, s1 = math.log(close[2] - close[0]), math.log(wide[2] - wide[0]); w = math.exp(C.lerp(s0, s1, u)); cx = C.lerp((close[0] + close[2]) / 2, WW / 2, u); cy = C.lerp((close[1] + close[3]) / 2, WH / 2, u)
    w *= 1 - 0.035 * C.prog(t, T0 + 0.70, T1 - T0 - 0.70); h = w * 9 / 16; cy = min(cy, WH - h / 2); cy = max(cy, h / 2)
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

def render(t):
    fr = C.crop_rect(world(t), cam_rect(t)); fr = C.snow(fr, t, n=60, seed=9, strength=0.75, fluffy=True)
    title(fr, t); return fr

def checks():
    order, towers, bills = layout(); ids = [s["id"] for s in order] + [b["id"] for b in bills]
    P.CHECKS.append(f"{'PASS' if len(set(ids)) == len(ids) == len(thumbs()) else 'FAIL'}  slop empire: every one of her {len(thumbs())} published videos' thumbnails is in it once ({len(ids)} placed, {len(set(ids))} distinct)")
    fr = Image.new("RGB", (C.W, C.H)); tb, eb, blk = title(fr, T1); C.check("slop empire: 'slop empire est. tonight' as one block on the frame axis", blk, (0, 0, C.W, C.H))
    P.CHECKS.append(f"{'PASS' if blk[1] >= 0.04 * C.H else 'FAIL'}  slop empire: title headroom {blk[1]:.0f} px ({blk[1] / C.H * 100:.1f}%); 'est. tonight' JBMono bold 46 px")
    r = cam_rect(T1); k = C.W / (r[2] - r[0]); tallest = min(b["frame"][1] for b in bills); top_on = (tallest - r[1]) * k
    P.CHECKS.append(f"{'PASS' if top_on > blk[3] + 12 else 'FAIL'}  slop empire: the tallest billboard (top at y {top_on:.0f} in the last frame) is clear below the title (ends y {blk[3]:.0f}); thumbnails {TW * k:.0f} px wide in the wide")
