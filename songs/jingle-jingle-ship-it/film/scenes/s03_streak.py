"""Window 3, 45.40-54.60 s. "I've been so good since half past three": a nice-streak tracker, "nice since 3:30 PM", streak: 1.
"Just leave a login by the tree!": the felt tree, a row of presents, and one tiny one whose tag says "login"."""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import core as C, pipe as P, parcel as PC
T0, TE, T_TREE, T1 = 45.40, 45.80, 49.92, 54.60
LA = C.line("I've been so good", "V1"); LB = C.line("Just leave a login", "V1")
T_SINCE, T_HALF, T_THREE = LA["wt"][4], LA["wt"][5], LA["wt"][7]; T_LOGIN = LB["wt"][3]
SHOTS = [("through window 3: nice since 3:30 PM, streak: 1", T0, T_TREE), ("the tree, the presents, the tiny one tagged login", T_TREE, T1)]
_S = {}
def fuzzy(mask, color, k=10.0, seed=0, grain=1.0):
    """a soft felt / chenille shape from an L mask (same shading as the chenille letters) -> RGBA."""
    rs = np.random.RandomState(seed); a = np.asarray(mask, np.float32) / 255
    nz1 = cv2.GaussianBlur(rs.normal(0, 1, a.shape).astype(np.float32), (0, 0), 2.6); nz1 /= nz1.std() + 1e-6; nz2 = cv2.GaussianBlur(rs.normal(0, 1, a.shape).astype(np.float32), (0, 0), 1.0); nz2 /= nz2.std() + 1e-6
    soft = cv2.GaussianBlur(a, (0, 0), 3.0); al = np.clip((soft + (0.07 * nz1 + 0.045 * nz2) * grain - 0.5) * 5.0 + 0.5, 0, 1)
    dt = cv2.distanceTransform((al > 0.5).astype(np.uint8), cv2.DIST_L2, 5); z = (1 - np.exp(-dt / k)) * k * 1.5 + (0.9 * nz1 + 0.8 * nz2) * 1.6 * grain
    z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.2); zy, zx = np.gradient(z); nrm = np.sqrt(zx * zx + zy * zy + 1); diff = np.clip((-zx * P.LIGHT[0] - zy * P.LIGHT[1] + P.LIGHT[2]) / nrm, 0, 1)
    col = np.array(color, np.float32) / 255; shade = (0.60 + 0.62 * diff) * (0.93 + 0.07 * nz2) * (0.80 + 0.20 * np.clip(dt / (k * 0.8), 0, 1))
    rgb = np.clip(col[None, None] * shade[..., None] + 0.04 * np.clip(nz2, 0, 3)[..., None], 0, 1)
    return Image.fromarray(np.dstack([rgb * 255, al * 255]).astype(np.uint8), "RGBA")
def recolor(im, hue_shift, sat=1.0, val=1.0):
    a = np.asarray(im.convert("RGBA")).copy(); hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(np.float32); strong = hsv[..., 1] > 120
    hsv[..., 0] = np.where(strong, (hsv[..., 0] + hue_shift) % 180, hsv[..., 0]); hsv[..., 1] = np.where(strong, np.clip(hsv[..., 1] * sat, 0, 255), hsv[..., 1]); hsv[..., 2] = np.where(strong, np.clip(hsv[..., 2] * val, 0, 255), hsv[..., 2])
    a[..., :3] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB); return Image.fromarray(a, "RGBA")
TREE_W, TREE_H = 700, 860
def make_tree():
    """the felt tree: four fuzzy tiers, a garland of baker's twine, glossy ornaments, a piped star. -> RGBA (TREE_W x TREE_H), its base centre."""
    q = 2; Wc, Hc = TREE_W * q, TREE_H * q; im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); cx = Wc // 2
    trunk = Image.new("L", (Wc, Hc), 0); ImageDraw.Draw(trunk).rounded_rectangle((cx - 42 * q, Hc - 150 * q, cx + 42 * q, Hc - 8 * q), radius=12 * q, fill=255); im.alpha_composite(fuzzy(trunk, (122, 84, 58), k=14, seed=3))
    tiers = [(510, 770, 330), (370, 630, 280), (230, 480, 215), (110, 330, 150)]          # (apex y, hem y, half width) px at 1x; bottom tier first
    greens = [(22, 96, 56), (28, 108, 64), (30, 116, 68), (36, 124, 74)]
    for i, (ya, yh, hw) in enumerate(tiers):
        m = Image.new("L", (Wc, Hc), 0); d = ImageDraw.Draw(m); n = 5; y_top, y_bot, hwp = ya * q, yh * q, hw * q
        d.polygon([(cx, y_top), (cx + hwp, y_bot - 30 * q), (cx - hwp, y_bot - 30 * q)], fill=255)
        for j in range(n):                                       # a scalloped hem
            x0 = cx - hwp + j * (2 * hwp / n); d.ellipse((x0, y_bot - 62 * q, x0 + 2 * hwp / n, y_bot), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(5 * q)).point(lambda v: 255 if v > 120 else 0)
        sh = Image.new("RGBA", (Wc, Hc), (8, 40, 22, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(10 * q)).point(lambda v: int(v * 0.5))); im.alpha_composite(sh, (0, 14 * q))
        im.alpha_composite(fuzzy(m, greens[i], k=26, seed=10 + i))
    im = im.resize((TREE_W, TREE_H), Image.LANCZOS); rnd = random.Random(4)
    for (xa, ya, xb, yb, sag) in [(262, 268, 438, 290, 22), (212, 418, 488, 446, 30), (158, 566, 542, 600, 36), (110, 708, 590, 742, 40)]:      # garlands of twine
        pts = [(xa + (xb - xa) * f, ya + (yb - ya) * f + sag * 4 * f * (1 - f)) for f in np.linspace(0, 1, 9)]; rp, (ox, oy) = P.rope(pts, r=5, color=P.PAL["white"], color2=P.PAL["red"], shadow=0.4); P.paste(im, rp, ox, oy)
    for k, (x, y) in enumerate([(318, 232), (390, 250), (270, 372), (352, 396), (436, 366), (216, 520), (305, 548), (398, 540), (486, 512), (160, 668), (262, 700), (352, 690), (446, 702), (540, 664), (350, 300), (300, 460)]):     # ornaments
        col = [C.RED, C.LILAC, C.BLUE, C.YELLOW, C.ORANGE, C.WHITE][k % 6]; bl, (ox, oy) = P.bead_layer([("d", [(0, 0)])], 15 + (k % 3) * 2, col, shadow=0.5); P.paste(im, bl, x + ox, y + oy)
    st = P.flake(120, P.PAL["yellow"], seed=3); P.paste(im, st, TREE_W // 2 - st.width // 2, 96 - st.height // 2)
    return im
def S():
    if _S: return _S
    _S["nice"] = C.word("nice since", 104, seed=5, on_light=True); _S["time"] = C.chen("3:30 PM", h=230, seed=4, colors=("red", "green", "blue", "lilac", "orange", "red", "green"))
    _S["check"] = P.bead_layer([("s", [(-26, 2), (-8, 24), (30, -24)])], 8, C.WHITE, shadow=0.3)
    _S["tree"] = make_tree()
    b = PC.box(1, 230)
    _S["gifts"] = [(recolor(PC.box(1, s)[0], hs, sa, va), PC.box(1, s)) for s, hs, sa, va in ((250, 60, 0.85, 0.80), (190, 105, 0.80, 1.0), (300, 0, 1.0, 1.0), (170, 140, 0.55, 1.05), (220, 20, 0.9, 1.05))]
    _t = PC.box(1, 84); _S["tiny"] = (recolor(_t[0], 60, 0.85, 0.85), _t[1], _t[2]); tg, area, hole = P.gift_tag(330, 172, seed=4); lw, xh = C.fit_word("login", (area[2] - area[0]) * 0.80, 60, seed=9, on_light=True, colors=("green", "red", "blue", "lilac", "orange"))
    _S["tag"] = (tg, area, hole); _S["login"] = lw
    return _S
DOTS_Y, DOT_R, DOT_GAP = 826, 44, 128
def streak(t, final=False):
    s = S(); c = C.ground("ivory", seed=6); d = ImageDraw.Draw(c); bx = {}
    bx["nice"] = s["nice"].draw(c, C.W / 2, 226, p=1 if final else C.prog(t, LA["wt"][0], 1.0))
    k = 1 if final else C.pop(t - T_HALF, 13, 17)
    if final or t >= T_HALF: bx["time"] = s["time"].draw(c, C.W / 2, 530, scale=k)
    # the week: seven days, one check (today), streak: 1
    f = C.mono(50, True); x0 = C.W / 2 - 3 * DOT_GAP
    for i, lab in enumerate("MTWTFSS"):
        x = x0 + i * DOT_GAP; today = i == 4; on = today and (final or t >= T_THREE)
        d.ellipse((x - DOT_R, DOTS_Y - DOT_R, x + DOT_R, DOTS_Y + DOT_R), fill=(28, 110, 64) if on else (244, 238, 226), outline=(28, 110, 64) if on else (190, 176, 158), width=4)
        if on:
            kk = 1 if final else C.pop(t - T_THREE, 14, 18); ck, (ox, oy) = s["check"]
            if kk != 1: ck2 = ck.resize((max(2, int(ck.width * kk)), max(2, int(ck.height * kk))), Image.BILINEAR); P.paste(c, ck2, int(x + ox * kk), int(DOTS_Y + oy * kk))
            else: P.paste(c, ck, int(x + ox), int(DOTS_Y + oy))
            d = ImageDraw.Draw(c)
        else: C.text_c(d, x, DOTS_Y, lab, f, (150, 134, 116))
    bx["dots"] = (x0 - DOT_R, DOTS_Y - DOT_R, x0 + 6 * DOT_GAP + DOT_R, DOTS_Y + DOT_R)
    lab = "streak: 1"; s_ = lab if final else C.typed(lab, t, T_THREE + 0.10, T_THREE + 0.55)
    if s_:
        f2 = C.mono(70, True); bb = d.textbbox((0, 0), lab, font=f2); x = C.W / 2 - (bb[0] + bb[2]) / 2; y = 968 - (bb[1] + bb[3]) / 2; d.text((x, y), s_, font=f2, fill=C.INK); bx["label"] = (x + bb[0], y + bb[1], x + bb[2], y + bb[3])
    PC.tiny_present(c, 1740, 1010, 70)
    if not final: C.flakefall(c, t, n=8, seed=11, avoid=[(330, 90, 1590, 1040), (1660, 900, 1830, 1040)])
    return (c, bx) if final else c
GROUND_Y = 930
def tree_shot(t, final=False):
    s = S(); c = C.ground("ivory", seed=8); d = ImageDraw.Draw(c); bx = {}
    # a soft floor shadow under the tree and the presents
    sh = Image.new("L", (C.W, C.H), 0); ImageDraw.Draw(sh).ellipse((250, GROUND_Y - 34, 1690, GROUND_Y + 46), fill=120); shl = Image.new("RGBA", (C.W, C.H), (80, 56, 30, 0)); shl.putalpha(sh.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.5))); c.paste(shl, (0, 0), shl)
    tx = 640; P.paste(c, s["tree"], tx - TREE_W // 2, GROUND_Y - TREE_H + 20); bx["tree"] = (tx - TREE_W // 2 + 30, GROUND_Y - TREE_H + 40, tx + TREE_W // 2 - 30, GROUND_Y + 20)
    xs = [330, 520, 800, 1010, 1180]; order = [2, 0, 4, 1, 3]; beats = C.beats_in(T_TREE + 0.6, T1)
    for j in order:                                             # the row of presents (bigger ones behind); they take turns hopping on the beat
        im, (_, (ax, ay), bb) = s["gifts"][j]; u = 1 if final else C.pop(t - (T_TREE + 0.05 + 0.11 * order.index(j)), 14, 16)
        if u <= 0.03: continue
        hop = 0 if final else sum(C.hop(t, b_, 16, 0.24) for k_, b_ in enumerate(beats) if k_ % 5 == j)
        im2 = im if u == 1 else im.resize((max(2, int(im.width * u)), max(2, int(im.height * u))), Image.BILINEAR); P.paste(c, im2, int(xs[j] - (bb[0] + bb[2]) / 2 * u), int(GROUND_Y + (16 if j in (0, 3) else 30) - ay * u - hop))
    # the tiny one and its tag are there from the first frame (the frame is balanced); "login" is piped on the tag on the word
    tim, (tax, tay), tbb = s["tiny"]; tg, area, hole = s["tag"]; px, py = 1400, GROUND_Y + 30
    kk = 1 if final else C.pop(t - (T_TREE + 0.55), 14, 16); bounce = 0 if final or t < T_LOGIN else -30 * abs(math.sin((t - T_LOGIN) * 10)) * math.exp(-(t - T_LOGIN) * 5)
    if kk > 0.03:
        tim2 = tim if kk == 1 else tim.resize((max(2, int(tim.width * kk)), max(2, int(tim.height * kk))), Image.BILINEAR); P.paste(c, tim2, int(px - (tbb[0] + tbb[2]) / 2 * kk), int(py - tay * kk + bounce)); bx["tiny"] = (px - 46, py - 100, px + 46, py)
        ux = 1 if final else C.ease_out(C.prog(t, T_TREE + 0.60, 0.35)); tgx, tgy = 1486, GROUND_Y - 230
        if ux > 0:
            ang = 0 if final else 7 * math.sin((t - T_TREE) * 4.2) * math.exp(-(t - T_TREE - 0.6) * 0.9) + (9 * math.sin((t - T_LOGIN) * 6) * math.exp(-(t - T_LOGIN) * 2.2) if t >= T_LOGIN else 0)
            lay = Image.new("RGBA", (tg.width + 80, tg.height + 80), (0, 0, 0, 0)); lay.paste(tg, (40, 40)); bxw = s["login"].draw(lay, 40 + (area[0] + area[2]) / 2, 40 + (area[1] + area[3]) / 2, p=1 if final else C.prog(t, T_LOGIN, 0.5))
            if abs(ang) > 0.05: lay = lay.rotate(ang, resample=Image.BICUBIC, center=(40 + hole[0], 40 + hole[1]))
            if ux < 1: aa = np.asarray(lay, np.float32).copy(); aa[..., 3] *= ux; lay = Image.fromarray(aa.astype(np.uint8), "RGBA")
            rp, (ox, oy) = P.rope([(px + 6, py - 92 + bounce), (px + 40, py - 150), (tgx + hole[0] - 30, tgy + hole[1] + 30), (tgx + hole[0], tgy + hole[1])], r=4, shadow=0.3); P.paste(c, rp, ox, oy)
            P.shadow_under(c, lay, tgx - 40, tgy - 40, blur=14, off=(0, 10), strength=0.28, color=(70, 46, 22))
            bx["tag"] = (tgx, tgy, tgx + tg.width, tgy + tg.height); bx["tagarea"] = (tgx + area[0], tgy + area[1], tgx + area[2], tgy + area[3])
            if bxw: bx["login"] = (bxw[0] + tgx - 40, bxw[1] + tgy - 40, bxw[2] + tgx - 40, bxw[3] + tgy - 40)
    PC.tiny_present(c, 150, GROUND_Y + 44, 64)
    if final: return c, bx
    C.flakefall(c, t, n=8, seed=13, avoid=[(240, 60, 1860, 1010)])
    return c
def render(t):
    if t < T_TREE:
        if t < TE: return C.enter(t, T0, 3, _first())
        return C.cam(streak(t), t, TE, hits=[LA["wt"][0], T_HALF, T_THREE], push=0.004)
    return C.cam(tree_shot(t), t, T_TREE, hits=[T_TREE, T_LOGIN], push=0.012, sway=0.25, cx=1150, cy=760)
def _first():
    if "first" not in _S: S(); _S["first"] = C.cam(streak(TE), TE, TE, hits=[], push=0.004)
    return _S["first"]
def checks():
    c, bx = streak(0, final=True); F = (0, 0, C.W, C.H)
    C.check("s03 streak: 'nice since' on the frame axis", bx["nice"], F); C.check("s03 streak: chenille '3:30 PM' on the frame axis", bx["time"], F); C.check("s03 streak: the seven day dots on the frame axis", bx["dots"], F); C.check("s03 streak: 'streak: 1' on the frame axis", bx["label"], F)
    P.CHECKS.append(f"INFO  s03 streak: gaps nice/time {int(bx['time'][1] - bx['nice'][3])} px, time/dots {int(bx['dots'][1] - bx['time'][3])} px, dots/label {int(bx['label'][1] - bx['dots'][3])} px; label ink height {int(bx['label'][3] - bx['label'][1])} px, day letters JBMono 50 px")
    c2, b2 = tree_shot(0, final=True); C.check("s03 tree: 'login' centred on its tag", b2["login"], b2["tagarea"], "xy", 3.0)
    P.CHECKS.append(f"INFO  s03 tree: 'login' ink {int(b2['login'][2] - b2['login'][0])}x{int(b2['login'][3] - b2['login'][1])} px on a {int(b2['tag'][2] - b2['tag'][0])}x{int(b2['tag'][3] - b2['tag'][1])} px tag; tag inside the frame: {b2['tag'][2] < C.W - 40}")
    C.save_checks("s03_streak"); return c, c2
if __name__ == "__main__":
    a, b = checks(); sh = Image.new("RGB", (1920, 540)); sh.paste(a.resize((960, 540)), (0, 0)); sh.paste(b.resize((960, 540)), (960, 0)); sh.save(C.HERE + "/_s03.jpg", quality=88)
