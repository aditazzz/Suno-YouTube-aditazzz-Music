"""Window 2, verse 1, 25.70-45.40 s. Her list on cream letter paper: one line, "1. a claude subscription". Each "No ..." item is piped on
and struck with a red pen on the beat, with the aside in her handwriting. "No puppy": COOPER (cast plate) crosses it out himself."""
import os, math, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import core as C, pipe as P, parcel as PC
T0, T1 = 25.70, 45.40
PW, PH, PX = 1540, 1400, 190                    # the paper (its own coordinates), and its left edge on screen
SCROLL = 412; T_SCROLL = 31.75                  # one scroll, between the header and line 1, just before the first "No"
HEAD_Y, L1_Y = 250, 544; ROWS_Y = [784, 949, 1114, 1279]; XL = 170; XH_ROW = 52
PEN = (196, 34, 44)
L = {k: C.line(k, "V1") for k in ("I wrote", "It felt", "No diamond", "Insurance", "No flowers", "No chocolates", "No puppy")}
def beat_after(t): return next(b for b in C.BEATS if b >= t)
ITEMS = [  # text, pipe-on start, pipe-on duration, strike time, aside, aside start, aside duration
    ("diamond ring", L["No diamond"]["wt"][0], 0.95, beat_after(L["No diamond"]["wt"][2] + 0.40), "insurance hassle", L["Insurance"]["wt"][0], 1.25),
    ("flowers", L["No flowers"]["wt"][0], 0.80, beat_after(L["No flowers"]["wt"][1] + 0.55), "they die", L["No flowers"]["wt"][2], 0.60),
    ("chocolates", L["No chocolates"]["wt"][0], 0.85, beat_after(L["No chocolates"]["wt"][1] + 0.55), "I prefer gluten", L["No chocolates"]["wt"][2], 1.10),
    ("puppy", L["No puppy"]["wt"][0], 1.25, None, None, None, None)]
T_COOPER = beat_after(L["No puppy"]["wt"][1] + 0.38); T_NICE = L["No puppy"]["wt"][2]          # the cut to Cooper; "nice try"
NOTE_T = [30.00, 30.80, 31.36]
SHOTS = [("the paper rises: my list, one line", T0, T_SCROLL), ("no diamond ring, no flowers, no chocolates: struck in red pen", T_SCROLL, T_COOPER), ("no puppy: Cooper crosses it out (cast plate; until it lands the pen strikes it and a paw print signs it)", T_COOPER, T1)]
P.g("♪", .95, P.S(P.A(.30, .20, .27, .19, 15, 385), (.56, .5), (.56, 1.0), (.57, 1.62), (.76, 1.42), (.92, 1.08)))
_S = {}
def S():
    if _S: return _S
    rs = np.random.RandomState(9); a = np.zeros((PH, PW, 3), np.float32) + np.array((246, 237, 217), np.float32)          # cream letter paper
    n1 = cv2.GaussianBlur(rs.normal(0, 1, (PH, PW)).astype(np.float32), (0, 0), 1.2); n2 = cv2.GaussianBlur(rs.normal(0, 1, (PH, PW)).astype(np.float32), (0, 0), 10)
    a *= (1 + 0.010 * n1 / n1.std() + 0.005 * n2 / n2.std())[..., None]; yy = np.linspace(0, 1, PH, dtype=np.float32)[:, None, None]; a *= 1.012 - 0.03 * yy
    paper = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(paper)
    for y in [L1_Y + 34] + [r + 32 for r in ROWS_Y]: d.line([(70, y), (PW - 70, y)], fill=(176, 198, 224, 255), width=3)           # ruled lines under each row
    d.line([(118, 40), (118, PH - 40)], fill=(226, 150, 150, 255), width=3)                                                        # the red margin line
    m = Image.new("L", (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH - 1), radius=18, fill=255); d.rounded_rectangle((1, 1, PW - 2, PH - 2), radius=18, outline=(222, 208, 182, 255), width=3); paper.putalpha(m)
    _S["paper"] = paper
    pad = 90; sh = Image.new("L", (PW + 2 * pad, PH + 2 * pad), 0); sh.paste(m, (pad, pad)); sh = sh.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.38))
    shl = Image.new("RGBA", sh.size, (70, 46, 22, 0)); shl.putalpha(sh); _S["shadow"] = shl; _S["pad"] = pad
    _S["head"] = C.word("my list", 90, seed=12, on_light=True, colors=("red", "green", "blue", "orange", "green", "red", "blue"))
    _S["l1"], _S["l1xh"] = C.fit_word("1. a claude subscription", PW - XL - 110, 58, seed=21, on_light=True, colors=("red", "green", "blue", "orange", "green", "blue", "red", "orange", "blue", "green", "red"))
    for i, it in enumerate(ITEMS): _S["it%d" % i] = C.word(it[0], XH_ROW, seed=30 + i * 7, on_light=True, colors=(("green", "blue", "orange", "red"), ("blue", "red", "green", "orange"), ("orange", "green", "red", "blue"), ("red", "blue", "green", "orange"))[i])
    for i in range(3): _S["n%d" % i] = C.word("♪", 96, seed=60 + i, on_light=True, colors=(("green",), ("red",), ("blue",))[i], thick=0.125)
    _S["par"] = PC.hero_present(312)          # r2 (her f865 note): the same hero present, as big as it was when it hopped here
    return _S
def left(sp, x, y):
    """position (cx, baseline) that puts a sprite's ink left edge at x."""
    return x + sp.w / 2, y
def strike(d, x0, x1, y, u, seed=0):
    """a red pen line through a word, drawn left to right as u goes 0..1 (a little wobble, like a hand)."""
    if u <= 0: return
    n = 40; pts = []
    for i in range(int(n * min(1, u)) + 1):
        f = i / n; pts.append((x0 + (x1 - x0) * f, y + 5 * math.sin(f * 7.0 + seed) + 3 * math.sin(f * 19.0 + seed * 2) - 6 * f))
    if len(pts) > 1: d.line(pts, fill=PEN + (255,), width=10, joint="curve"); r = 5; d.ellipse((pts[0][0] - r, pts[0][1] - r, pts[0][0] + r, pts[0][1] + r), fill=PEN + (255,)); d.ellipse((pts[-1][0] - r, pts[-1][1] - r, pts[-1][0] + r, pts[-1][1] + r), fill=PEN + (255,))
def paper_at(t, full=False, blank=False, puppy=None):
    """the paper with everything written on it by time t (paper coordinates). full=True: everything, for checks.
    blank=True: only the writing, on a transparent sheet (for the Cooper plate's blank paper). puppy=(pipe-on 0..1, strike 0..1) overrides row 4."""
    s = S(); p = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)) if blank else s["paper"].copy(); boxes = {}
    boxes["head"] = s["head"].draw(p, PW / 2, HEAD_Y, p=1 if full else C.prog(t, L["I wrote"]["wt"][2], 0.62), anchor="base")
    boxes["l1"] = s["l1"].draw(p, *left(s["l1"], XL, L1_Y), p=1 if full else C.prog(t, L["I wrote"]["wt"][4], 1.75), anchor="base")
    if not full:
        for i, tn in enumerate(NOTE_T):                      # "I made this song": three piped notes hop on the empty lines, then hop off before the first "No"
            if tn <= t < T_SCROLL + 0.1:
                k = C.pop(t - tn) * (1 - C.ease_in(C.prog(t, T_SCROLL - 0.30 + 0.06 * i, 0.24), 2))
                if k > 0.03: s["n%d" % i].draw(p, 440 + i * 330, 860 - 40 * abs(math.sin((t - tn) * 6.9)) - (40 if i == 1 else 0), scale=k, rot=10 * math.sin((t - tn) * 6.9 + i))
    d = ImageDraw.Draw(p); f = C.hand(96)
    for i, (txt, ton, dur, tst, aside, ta, da) in enumerate(ITEMS):
        sp = s["it%d" % i]; cx, by = left(sp, XL, ROWS_Y[i]); pp = 1 if full else C.prog(t, ton, dur)
        if i == 3 and puppy is not None: pp = puppy[0]
        b = sp.draw(p, cx, by, p=pp, anchor="base"); boxes["it%d" % i] = b
        if i == 3 and puppy is not None and puppy[1] > 0: strike(d, XL - 22, XL + sp.w + 22, by - XH_ROW * 0.50, puppy[1], seed=i)
        if tst is not None:
            strike(d, XL - 22, XL + sp.w + 22, by - XH_ROW * 0.50, 1 if full else C.prog(t, tst, 0.16), seed=i)
            sa = aside if full else C.typed(aside, t, ta, ta + da)
            if sa:
                bb = d.textbbox((0, 0), aside, font=f); ax = XL + sp.w + 58; ay = by - XH_ROW * 0.5 - (bb[1] + bb[3]) / 2; d.text((ax, ay), sa, font=f, fill=PEN + (255,)); boxes["as%d" % i] = (ax + bb[0], ay + bb[1], ax + bb[2], ay + bb[3])
    return p, boxes
def paw_print(p, cx, cy, k=1.0, size=110):
    """a paw print in red pen ink, pressed onto the paper (the stand-in's signature: Cooper did it)."""
    if k <= 0.03: return
    q = 3; n = int(size * 2.2 * q); lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); u = size * q / 2; c0 = n / 2
    d.ellipse((c0 - 0.62 * u, c0 - 0.10 * u, c0 + 0.62 * u, c0 + 0.86 * u), fill=PEN + (235,))                       # the pad
    for dx, dy, rx, ry in ((-0.74, -0.46, 0.25, 0.33), (-0.27, -0.84, 0.25, 0.35), (0.27, -0.84, 0.25, 0.35), (0.74, -0.46, 0.25, 0.33)):
        d.ellipse((c0 + (dx - rx) * u, c0 + (dy - ry) * u, c0 + (dx + rx) * u, c0 + (dy + ry) * u), fill=PEN + (235,))
    rs = np.random.RandomState(4); a = np.asarray(lay, np.float32).copy(); a[..., 3] *= np.clip(0.80 + 0.5 * cv2.GaussianBlur(rs.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 5 * q), 0.35, 1)   # uneven ink
    lay = Image.fromarray(a.astype(np.uint8), "RGBA").rotate(-14, resample=Image.BICUBIC).resize((max(2, int(n / q * k)), max(2, int(n / q * k))), Image.LANCZOS)
    P.paste(p, lay, int(cx - lay.width / 2), int(cy - lay.height / 2))
def cooper_plates():
    fs = sorted(glob.glob(os.path.join(C.CAST, "cooper_list*.png"))); return fs
# ---- the Cooper plate (build/cast_v1/cooper_list_cross / _look, MANIFEST section 5; film2 14:40) ----
# The plate's paper is blank and seen in perspective: "puppy" is lettered onto it on a flat sheet, warped to the paper's four corners,
# and shaded by the plate's own light. His pen tip touches the paper at (1092, 554) in the cross variant: the strike ends there.
QUAD = np.float32([(523.1, 494.7), (1396.9, 494.7), (1463.0, 985.6), (457.0, 985.6)]); FW, FH = 1100, 850; PEN_TIP = (1092.0, 554.0)
_HM = {}; _PL = {}; PUP_XH = 84
def _homs():
    if not _HM:
        src = np.float32([(0, 0), (FW, 0), (FW, FH), (0, FH)]); _HM["f2p"] = cv2.getPerspectiveTransform(src, QUAD); _HM["p2f"] = cv2.getPerspectiveTransform(QUAD, src)
        tip = cv2.perspectiveTransform(np.float32([[PEN_TIP]]), _HM["p2f"])[0, 0]; _HM["tip"] = (float(tip[0]), float(tip[1]))
        _HM["pup"] = C.word("puppy", PUP_XH, seed=30 + 3 * 7, on_light=True, colors=("red", "blue", "green", "orange"))
    return _HM
def cooper_sheet(u_strike):
    """the flat sheet: 'puppy' piped so the red strike through it ends on the pen tip; returns RGBA (FW, FH) and the word's box."""
    hm = _homs(); sp = hm["pup"]; tx, ty = hm["tip"]; sheet = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    by = ty + PUP_XH * 0.50 + 6                                   # the strike runs at x-height/2 above the baseline and rises 6 px: it ends on the tip
    x0 = tx - 22 - sp.w; b = sp.draw(sheet, x0 + sp.w / 2, by, p=1, anchor="base")
    strike(ImageDraw.Draw(sheet), x0 - 22, tx, by - PUP_XH * 0.50, u_strike, seed=3); return sheet, b
def cooper_frame(t, fs):
    look = t >= T_NICE
    pick = [f for f in fs if "look" in os.path.basename(f)] if look else [f for f in fs if "cross" in os.path.basename(f)]
    key = (pick or fs)[0]
    if key not in _PL: _PL[key] = np.asarray(Image.open(key).convert("RGB").resize((C.W, C.H), Image.LANCZOS), np.float32)
    base = _PL[key]; hm = _homs()
    sheet, _ = cooper_sheet(1.0 if look else C.ease_out(C.prog(t, T_COOPER + 0.04, 0.26), 2))
    a = cv2.warpPerspective(np.asarray(sheet, np.float32), hm["f2p"], (C.W, C.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    lum = base.mean(axis=2, keepdims=True) / 236.0                                    # the paper's own light and shade (236 = the lit paper)
    occ = cv2.dilate(((base[..., 0] > 120) & (base[..., 0] > base[..., 1] * 1.6)).astype(np.uint8), np.ones((3, 3), np.uint8))   # his red pen stays in front of the ink
    al = a[..., 3:4] / 255.0 * 0.96 * (1 - occ[..., None]); ink = np.clip(a[..., :3] * np.clip(lum, 0.55, 1.08), 0, 255)
    im = Image.fromarray(np.clip(base * (1 - al) + ink * al, 0, 255).astype(np.uint8), "RGB")
    return C.drift(im, C.prog(t, T_COOPER, T1 - T_COOPER), 1.0, 1.03, 0.5, 0.45)
def render(t):
    s = S()
    fs = cooper_plates()
    if t >= T_COOPER and fs: return cooper_frame(t, fs)      # Cooper crosses out "puppy" with the red pen, then the slow look to camera (cast plate)
    c = C.ground("ivory", seed=5)
    C.flakefall(c, t, n=8, seed=7, avoid=[(PX - 30, 0, PX + PW + 30, C.H)])
    rise = 1100 * (1 - C.ease_out(C.prog(t, T0, 0.42), 3)); cam_y = SCROLL * C.ease(C.prog(t, T_SCROLL, 0.55)); py = 60 - cam_y + rise          # the paper's top on screen
    pup = None if t < T_COOPER else (1.0, C.prog(t, T_COOPER + 0.06, 0.22))          # STAND-IN until the cooper_list plate lands: the pen strikes 'puppy', a paw print signs it
    p, _ = paper_at(t, puppy=pup)
    if t >= T_NICE: paw_print(p, XL + s["it3"].w + 190, ROWS_Y[3] - 44, C.pop(t - T_NICE, 16, 20))
    P.paste(c, s["shadow"], PX - s["pad"], int(py - s["pad"] + 18)); P.paste(c, p, PX, int(py))
    im, (ax, ay), bb = s["par"]; P.paste(c, im, int(190 - (bb[0] + bb[2]) / 2), int(1036 - ay))                                             # the small present waits beside the list
    hits = [L["I wrote"]["wt"][2], L["I wrote"]["wt"][4]] + [it[3] for it in ITEMS if it[3]] + [T_COOPER + 0.06, T_NICE]
    return C.cam(c, t, T0, hits=hits, push=0.0025, sway=0.22, kick=0.016)
def checks():
    s = S(); p, bx = paper_at(0, full=True); paper = (0, 0, PW, PH)
    C.check("s02 list: header 'my list' on the paper's axis", bx["head"], paper)
    P.CHECKS.append(f"INFO  s02 list: paper {PW}x{PH} at x {PX}..{PX + PW} (frame margins {PX} / {C.W - PX - PW} px: equal); line 1 x-height {s['l1xh']} px, rows x-height {XH_ROW} px, asides Caveat 96 px")
    for i in range(4):
        b = bx["it%d" % i]; P.CHECKS.append(f"{'PASS' if abs(b[0] - XL) <= 3 else 'FAIL'}  s02 list: row {i + 1} '{ITEMS[i][0]}' starts on the left margin (x {b[0]:.0f}, margin {XL}); baseline y {ROWS_Y[i]}")
        if "as%d" % i in bx:
            a = bx["as%d" % i]; P.CHECKS.append(f"{'PASS' if a[2] <= PW - 60 and a[0] - b[2] >= 40 else 'FAIL'}  s02 list: aside '{ITEMS[i][4]}' inside the paper (right edge {a[2]:.0f} of {PW}), {a[0] - b[2]:.0f} px clear of its word, ink height {a[3] - a[1]:.0f} px")
    b = bx["l1"]; P.CHECKS.append(f"{'PASS' if b[2] <= PW - 80 else 'FAIL'}  s02 list: line 1 inside the paper (right edge {b[2]:.0f} of {PW})")
    rows = [bx["l1"]] + [bx["it%d" % i] for i in range(4)]; gaps = [rows[i + 1][1] - rows[i][3] for i in range(4)]; P.CHECKS.append(f"{'PASS' if min(gaps) >= 6 else 'FAIL'}  s02 list: rows do not touch (gaps {[int(g) for g in gaps]} px); header to line 1 {int(bx['l1'][1] - bx['head'][3])} px")
    C.save_checks("s02_list"); return p
if __name__ == "__main__":
    checks().convert("RGB").resize((720, 700)).save(C.HERE + "/_s02_paper.jpg", quality=88)
