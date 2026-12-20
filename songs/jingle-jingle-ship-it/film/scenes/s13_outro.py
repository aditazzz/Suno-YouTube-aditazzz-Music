"""s13_outro (219.18-233.00 s): the bench. "You've reached your usage limit. Again." / "On both?" / "On both." / "...Hey Santa?" / "Ho, ho, ho."
The cast plate is the picture (build/cast_v1/bench_wide, bench_santa, bench_present; until they land the hero_v4 stills stand in: she
wears her old coat and scarf there). The real terminal strip and the two candy-cane bars sit in the plate's clear sky, measured against
the heads. One continuous slow push runs through the whole scene, so on the cut to Santa only the gag changes.

HO: "sky"  = "ho, ho, ho." pipes on in the sky above Claude-as-Santa, the line under it, held to the end (default: the laugh stays on his face)
    "card" = the approved full frame (outro_ho.png): the words alone on night blue, then back to the bench for the last second (JJ_HO=card)

  python render.py still 226.3        JJ_J=5 python render.py scene s13_outro        python scenes/s13_outro.py checks
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import core as C, pipe as P, session as S, candy as K

T0, T1 = 219.18, 236.20          # r2: the film runs on 3.2 s past the song for the Happy Holidays card (was 233.00)
HO = os.environ.get("JJ_HO", "sky")
SP = C.SPOKEN
FS, COLS, VIEW = 49, 38, 3.4
T_UI_IN = 222.40; T_LIMIT = [222.56, 222.76, 223.06, 223.22, 223.60]; T_AGAIN = SP["again2"][0]      # You've reached your usage limit. / Again.
T_Q = SP["on_both_q"]; T_A = [SP["on_both"][0], 226.00]; T_SNAP1 = T_AGAIN + 0.03; T_SNAP2 = 226.04; T_UI_OUT = 226.95
T_SANTA = SP["sting"][0]; T_HO = [SP["ho1"][0], SP["ho2"][0], SP["ho3"][0]]; T_LINE = 230.56; T_LAST = 231.30
T_CARD = (229.20, 232.00)                                                                             # card mode only
LINE = "Santa is at capacity. Try again Dec 26."          # (r2: no longer drawn; the rate-limit banner below replaces it)
# r2 (her f6989 note: "the try again etc font is too small. We can do something that drives the joke home more. Also for an end screen we can
# also say Happy Holidays!"): once "ho, ho, ho." is piped it lifts away and the real Claude Code terminal (the one from "usage limit") drops into
# the sky, big (64 px mono): "429 · Santa is rate limited." / "Resets Dec 26."; then the film dissolves to a Happy Holidays! card in her lettering.
T_HO_OUT = 230.76; T_BAN = 230.90; T_BAN1 = (231.00, 231.46); T_BAN2 = (231.56, 231.84); T_HH = 233.10; HH_FADE = 0.35
BAN_FS, BAN_COLS, BAN_Y = 74, 32, 22          # (v2 bench plates: the skyline starts at y 358, clear sky 0..345)
BAN1, BAN2 = "429 \u00b7 Santa is rate limited.", "Resets Dec 26."
# the plates' clear sky and heads, in plate pixels, from build/cast_v1/MANIFEST.md (bench_wide and bench_santa; the hero_v4 stand-ins share the camera)
SKY_WIDE, SKY_SANTA = 394, 409                           # nothing but sky and falling snow above these rows, edge to edge
HEADS = dict(her=(764, 532, 866, 709), claude=(1004, 427, 1220, 709)); SANTA = dict(hat=(957, 442, 1220, 593), paddle=(1210, 515, 1344, 648), her=(764, 532, 864, 709))
TAG_BOX, TAG_TILT = (912, 844, 991, 894), 3.8            # the present's blank cream tag in the cast plates (same camera in all of them) and its lean in degrees
SETTLED = [221.0, 224.5, 225.55, 226.8, 228.2, 229.1, 232.5]      # frames where everything has landed (for text-fit and spelling checks)
SHOTS = [("the bench: Claude? / Can we make one more?", 219.18, 222.40), ("usage limit, again: the terminal, both bars at 100%", 222.40, 227.25),
         ("...Hey Santa?", 227.25, 228.40), ("Claude is Santa: ho, ho, ho.", 228.40, 231.30), ("the last frame: the bench and the present", 231.30, 233.00)]

def plates():
    """each bench plate is the cast plate if it has landed, else its hero_v4 stand-in (old coat and scarf)."""
    wide, r1 = C.plate_or_card("bench_wide", standin=os.path.join(C.HERO, "outro_wide.png")); santa, r2 = C.plate_or_card("bench_santa", standin=os.path.join(C.HERO, "outro_santa.png"))
    last = None   # film3 14:58: the brief ends on the two of them with the present between them, so bench_present (the empty bench) is not used; the Santa plate holds to the end
    return wide, santa, (last.convert("RGB").resize((C.W, C.H), Image.LANCZOS) if last is not None else None), (r1, r2, last is not None)
def zoom(t):
    """a slow 4% push toward the bench while they talk (219.18-222.40), held through the dialogue, so her face reads at phone size; the camera
    does not jump on the cut to Santa (only the gag changes) and then creeps on another 1.2% to the end."""
    if t < T_SANTA: return 1.0 + 0.040 * C.ease(C.prog(t, T0, T_UI_IN - T0))
    return 1.040 + 0.012 * C.prog(t, T_SANTA, 233.00 - T_SANTA)          # (the creep keeps its approved speed; the bench is gone by 233.10)
FX, FY = 0.502, 0.593                                    # the push is about the point between their faces
def cam(img, t):
    z = zoom(t); a = np.asarray(img.convert("RGB")); M = np.float32([[z, 0, (1 - z) * FX * C.W], [0, z, (1 - z) * FY * C.H]])
    return Image.fromarray(cv2.warpAffine(a, M, (C.W, C.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
def on_screen(box, t):
    """a box of the plate, where the camera puts it at time t."""
    z = zoom(t); return ((box[0] - FX * C.W) * z + FX * C.W, (box[1] - FY * C.H) * z + FY * C.H, (box[2] - FX * C.W) * z + FX * C.W, (box[3] - FY * C.H) * z + FY * C.H)

# ------------------------------------------------------------------ the terminal strip and the two bars (in the sky)
def _stream(text, onsets, t): ws = text.split(" "); return " ".join(ws[:sum(1 for o in onsets if t >= o)])
def rows_at(t):
    r = [("user", "Can we make one more?")]
    if t >= T_LIMIT[0]: r += [("text", [("  ⎿  ", "dim"), (_stream("You've reached your usage limit.", T_LIMIT, t), "err")])]
    if t >= T_AGAIN: r += [("text", [("     Again.", "err")])]
    if t >= T_Q[0]: r += [("blank",), ("user", C.typed("On both?", t, T_Q[0], T_Q[0] + 0.40))]
    if t >= T_A[0]: r += [("blank",), ("text", [("⏺", "fg"), " " + _stream("On both.", T_A, t)])]
    return r
_G = {}
def geo():
    if _G: return _G
    win, info = S.cc_window(rows_at(T_UI_IN), COLS, FS, view_rows=VIEW); ww, wh = win.size; fl = S.mono(50)
    lw = int(math.ceil(fl.getlength("Ultra #1 · 100%"))); barw, barh = lw + (lw % 2) + 2, 44; gapx = 60; blockw = ww + gapx + barw; x0 = round((C.W - blockw) / 2); y0 = 52
    tbox = (x0, y0, x0 + ww, y0 + wh); bx = tbox[2] + gapx; lb = fl.getbbox("Ultra #1 · 100%"); lh = lb[3] - lb[1]; lgap = 18; ggap = 46
    group = lh + lgap + barh; total = 2 * group + ggap; gy = (y0 + y0 + wh) / 2 - total / 2
    bars = [(bx, round(gy + i * (group + ggap)) + lh + lgap, bx + barw, round(gy + i * (group + ggap)) + lh + lgap + barh) for i in range(2)]
    labs = [round(gy + i * (group + ggap)) for i in range(2)]
    _G.update(tbox=tbox, bars=bars, labs=labs, fl=fl, lh=lh, barw=barw, barh=barh, bx=bx, block=(x0, y0, bx + barw, y0 + wh), info=info); return _G
def ui_layer(t, measure=None):
    """strip + bars on a transparent layer (so the block can fade in and out as one)."""
    g = geo(); lay = Image.new("RGBA", (C.W, 470), (0, 0, 0, 0)); tb = g["tbox"]
    # soft shadow under the terminal strip
    sh = Image.new("L", lay.size, 0); ImageDraw.Draw(sh).rounded_rectangle((tb[0] + 6, tb[1] + 22, tb[2] - 6, tb[3] + 24), radius=28, fill=120); sh = sh.filter(ImageFilter.GaussianBlur(26))
    lay.paste(Image.new("RGBA", lay.size, (4, 8, 22, 255)), (0, 0), sh)
    rows = rows_at(t); win, info = S.cc_window(rows, COLS, FS, view_rows=VIEW, scroll_n=S.scroll_count(rows, VIEW)); lay.paste(win, (tb[0], tb[1]), win)
    out = []; texts = []
    for i in range(2):
        b = g["bars"][i]; snap_t = (T_SNAP1, T_SNAP2)[i]
        if i == 1 and t < T_Q[0]: continue                                        # the second account turns up on "On both?"
        pct = 100.0 if i == 0 else 100.0 * C.ease_out(C.prog(t, T_Q[0], 0.75), 2.2)
        k = C.prog(t, T_Q[0], 0.18) if i == 1 else 1.0
        if t < snap_t:
            bi = K.bar(g["barw"], g["barh"], pct)
            if k < 1: a = np.asarray(bi, np.float32).copy(); a[..., 3] *= k; bi = Image.fromarray(a.astype(np.uint8), "RGBA")
            lay.alpha_composite(bi, (b[0], b[1]))
        else:
            u = t - snap_t; sl, (ox, oy) = K.snapped(g["barw"], g["barh"], u); lay.alpha_composite(sl, (b[0] + ox, b[1] + oy)); x0 = b[0] + g["barw"] * K.BREAK; y0 = b[1] + g["barh"] / 2
            K.crack(lay, u, x0, y0); K.crumbs(lay, u, x0, y0, seed=i + 1, life=0.34, up=170, spread=150)
        label = f"Ultra #{i + 1} · {int(pct + 0.001)}%"; full = g["fl"].getbbox(f"Ultra #{i + 1} · 100%")
        lx = (b[0] + b[2]) / 2 - (full[0] + full[2]) / 2; jx = 3 * math.exp(-(t - snap_t) * 12) * math.sin((t - snap_t) * 70) if t >= snap_t else 0
        texts.append((lx + jx, g["labs"][i] - full[1], label, k)); out.append((lx + full[0], g["labs"][i], lx + full[2], g["labs"][i] + full[3] - full[1]))
    if measure is not None: measure.update(labels=out)
    return lay, texts
def ui(im, t, measure=None):
    if not (T_UI_IN <= t < T_UI_OUT + 0.30): return
    a = C.ease(C.prog(t, T_UI_IN, 0.16)) * (1 - C.ease(C.prog(t, T_UI_OUT, 0.30))); lay, texts = ui_layer(t, measure); dy = int(round(-12 * (1 - C.ease(C.prog(t, T_UI_IN, 0.16)))))
    if a < 0.999: arr = np.asarray(lay, np.float32).copy(); arr[..., 3] *= a; lay = Image.fromarray(arr.astype(np.uint8), "RGBA")
    im.paste(lay, (0, dy), lay); g = geo()
    for (x, y, s_, k) in texts:                                    # the bar labels, drawn on the picture itself (clean edges), faded with the block
        bb = g["fl"].getbbox(s_); box = (int(x + bb[0]) - 4, int(y + dy + bb[1]) - 4, int(x + bb[2]) + 5, int(y + dy + bb[3]) + 5); patch = im.crop(box); p2 = patch.copy()
        ImageDraw.Draw(p2).text((x - box[0], y + dy - box[1]), s_, font=g["fl"], fill=(236, 240, 248)); im.paste(Image.blend(patch, p2, a * k), box[:2])

# ------------------------------------------------------------------ ho, ho, ho.
HO_COLS = (("orange", "white", "lilac"), ("blue", "green", "red"), ("yellow", "lilac", "green"))
def ho_words(xh): return [C.word(s, xh, seed=5 + i * 6, on_light=False, colors=HO_COLS[i]) for i, s in enumerate(("ho,", "ho,", "ho."))]
def ho_block(im, t, xh, top, gap_line, measure=None, line_px=56, line=True):
    """the three syllables on ONE baseline, the block centred on the frame axis with its top at `top`; the line under it. Returns the boxes."""
    ws = ho_words(xh); gap = int(xh * 0.62); cap = max(w.base - w.ink[1] for w in ws); desc = max(w.ink[3] - w.base for w in ws); base_y = top + cap
    pos, (bx0, bx1) = C.line_of(ws, C.W / 2, base_y, gap); boxes = []
    for i, (w, (cx, cy)) in enumerate(zip(ws, pos)):
        u = t - T_HO[i]
        if u < 0: boxes.append(None); continue
        hopy = -0.05 * xh * math.exp(-u * 9) * math.cos(u * 22) if u > 0.36 else 0          # a small settle once the syllable is piped
        boxes.append(w.draw(im, cx, cy + hopy, p=C.prog(t, T_HO[i], 0.36), anchor="base"))
    f = S.mono(line_px, True); bb = f.getbbox(LINE); ly = base_y + desc + gap_line; lx = C.W / 2 - (bb[0] + bb[2]) / 2; lb = (lx + bb[0], ly, lx + bb[2], ly + bb[3] - bb[1])
    if line and t >= T_LINE: ImageDraw.Draw(im).text((lx, ly - bb[1]), C.typed(LINE, t, T_LINE, T_LINE + 0.45), font=f, fill=(228, 234, 246))
    if measure is not None:
        full = [(cx - w.w / 2, cy - (w.base - w.ink[1]), cx + w.w / 2, cy + (w.ink[3] - w.base)) for w, (cx, cy) in zip(ws, pos)]
        measure.update(ho=(full[0][0], min(b[1] for b in full), full[2][2], max(b[3] for b in full)), line=lb, syll=full)
    return boxes, lb
SKY_XH, SKY_TOP, SKY_GAP = 104, 48, 18                     # final (FILM_QA_FIXES 5): top 48 (was 40) so 4%+ is clear above the h, line gap 18 (was 26) so the line stays in the clear sky's
def _s13_card_bg():
    im = P.backdrop("night", seed=12, centre=(0.5, 0.46)).convert("RGB"); P.sugar_snow(im, y=1000, seed=14)
    for i, (fx, fy, fsz) in enumerate([(150, 190, 40), (1766, 168, 34), (1590, 96, 22), (96, 610, 26), (1826, 590, 30), (392, 890, 26), (1508, 894, 30), (930, 92, 26)]):
        fk = P.flake(fsz, seed=80 + i); P.paste(im, fk, fx - fk.width // 2, fy - fk.height // 2)
    try:
        import parcel as PC; PC.tiny_present(im, 1740, 1046)
    except Exception as e: print("s13_outro: hidden present skipped:", e, flush=True)
    return im
def card(t, measure=None):
    """the approved full frame (outro_ho.png): the words alone on night blue."""
    im = P.cached(_s13_card_bg).copy(); xh = 250
    def wide(x):                                                   # ink width from the layout alone (no rendering)
        tot = 2 * int(x * 0.62)
        for i, s_ in enumerate(("ho,", "ho,", "ho.")):
            pts = np.concatenate([q for L in P.layout(s_, x, 5 + i * 6) for _, q, _, _ in L["strokes"]]); tot += (pts[:, 0].max() - pts[:, 0].min()) / P.SS + 2 * 0.105 * x
        return tot
    while wide(xh) > 1500: xh -= 4
    ws = ho_words(xh); cap = max(w.base - w.ink[1] for w in ws); desc = max(w.ink[3] - w.base for w in ws); total = cap + desc + 96 + 40; top = (1000 - 40) / 2 - total / 2
    ho_block(im, t, xh, top, 96, measure); return C.snow(im, t, n=50, seed=4, strength=0.7)

# ------------------------------------------------------------------ the present's tag (cast plates: a blank cream card, lettered here)
_T = {}
def tag(im, t):
    """to: me / from: me in the present's own handwriting (as on the chorus parcel's tag), leaning with the card."""
    b = on_screen(TAG_BOX, t); w, h = b[2] - b[0], b[3] - b[1]; k = round(w, 0)
    if k not in _T:
        q = 4; lay = Image.new("RGBA", (int(w * q), int(h * q)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = P.font("Caveat-Medium.ttf", int(h * q * 0.40))
        for i, (s_, col) in enumerate((("to: me", (176, 30, 40)), ("from: me", (24, 100, 60)))): C.text_c(d, lay.width * 0.53, lay.height * (0.33 + 0.36 * i), s_, f, col + (255,))
        _T[k] = lay.rotate(TAG_TILT, resample=Image.BICUBIC, expand=True).resize((max(2, int(round(w * 1.06))), max(2, int(round(h * 1.16)))), Image.LANCZOS)
    lay = _T[k]; im.paste(lay, (int(round((b[0] + b[2]) / 2 - lay.width / 2)), int(round((b[1] + b[3]) / 2 - lay.height / 2))), lay)

# ------------------------------------------------------------------ the frame
_P = {}
def banner_rows(t):
    r = []
    s1 = C.typed(BAN1, t, *T_BAN1) if t < T_BAN1[1] else BAN1
    if t >= T_BAN1[0]: r.append(("text", [("\u23bf  ", "dim"), (s1, "err")]))
    else: r.append(("blank",))
    if t >= T_BAN2[0]: r.append(("text", [("   " + (C.typed(BAN2, t, *T_BAN2) if t < T_BAN2[1] else BAN2), "err")]))
    else: r.append(("blank",))
    return r
def banner(im, t, measure=None):
    """the rate-limit banner: the film's real Claude Code window, big, centred in the clear sky."""
    win, info = S.cc_window(banner_rows(t), BAN_COLS, BAN_FS, view_rows=2); x = (C.W - win.width) // 2; u = C.ease_out(C.prog(t, T_BAN, 0.20), 3); y = int(round(BAN_Y - 60 * (1 - u)))
    if u < 0.999: a_ = np.asarray(win, np.float32).copy(); a_[..., 3] *= u; win = Image.fromarray(a_.astype(np.uint8), "RGBA")
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((x + 8, y + 24, x + win.width - 8, y + win.height + 22), radius=28, fill=int(130 * u)); sh = sh.filter(ImageFilter.GaussianBlur(24))
    im.paste(Image.new("RGB", im.size, (4, 8, 22)), (0, 0), sh); im.paste(win, (x, y), win)
    if measure is not None:
        f = S.mono(BAN_FS); measure.update(banner=(x, y, x + win.width, y + win.height), ban1_w=f.getlength("\u23bf  " + BAN1), ban_room=win.width - 2 * info["padX"])
# the end card of the film itself: Happy Holidays! in her piped lettering with aditazzz (as on the cold-open title card), on the night-blue snow card
HH_XH, HH_MAXW = 150, 1560
HH_ACOLS = ["red", "yellow", "lilac", "orange", "blue", "white", (236, 112, 164), "green"]
def hh_words():
    if "hh" not in _T:
        xh = HH_XH
        while True:
            w1 = C.word("happy", xh, seed=41, on_light=False, colors=("red", "green", "yellow", "lilac", "blue")); w2 = C.word("holidays!", xh, seed=43, on_light=False, colors=("orange", "white", "green", "red", "lilac", "blue", "yellow", "red", "green"))
            if w1.w + w2.w + 0.55 * xh <= HH_MAXW or xh < 60: break
            xh -= 6
        _T["hh"] = ([w1, w2], C.word("aditazzz", round(xh * 0.45), seed=11, on_light=False, colors=HH_ACOLS), xh)
    return _T["hh"]
def holidays(t, measure=None):
    """one block (as the cold-open title card): 'happy holidays!' piped on one line, 'aditazzz' under it at 45% of its x-height, centred above the snow."""
    im = P.cached(_s13_card_bg).copy(); ws, ad, xh = hh_words(); gap = 44; th = max(w.h for w in ws); tot = th + gap + ad.h; top = (990 - tot) / 2
    base = top + max(w.base - w.ink[1] for w in ws); pos, (x0, x1) = C.line_of(ws, C.W / 2, base, int(0.55 * xh))
    ws[0].draw(im, *pos[0], p=C.prog(t, T_HH + 0.10, 0.45), anchor="base"); ws[1].draw(im, *pos[1], p=C.prog(t, T_HH + 0.50, 0.65), anchor="base")
    ad.draw(im, C.W / 2, top + th + gap + ad.h / 2, p=C.prog(t, T_HH + 1.20, 0.60))
    if measure is not None: measure.update(title=(x0, top, x1, top + th), aditazzz=(C.W / 2 - ad.w / 2, top + th + gap, C.W / 2 + ad.w / 2, top + tot), xh=xh)
    return C.snow(im, t, n=50, seed=4, strength=0.7)
def render(t):
    if t >= T_HH:
        hh = holidays(t)
        if t >= T_HH + HH_FADE: return hh
        return Image.blend(bench(t), hh, C.ease(C.prog(t, T_HH, HH_FADE)))
    return bench(t)
def bench(t):
    if not _P: _P["p"] = plates()
    wide, santa, last, real = _P["p"]
    if HO == "card" and T_CARD[0] <= t < T_CARD[1]: return card(t)
    if t < T_SANTA: pl = wide
    elif last is not None and t >= (T_LAST if HO == "sky" else T_CARD[1]): pl = last
    else: pl = santa
    im = C.snow(cam(pl, t), t, n=58, seed=3, strength=0.7, speed=0.9, fluffy=True)
    ui(im, t)
    if HO == "sky" and T_HO[0] <= t < T_HO_OUT + 0.22:
        if t < T_HO_OUT: ho_block(im, t, SKY_XH, SKY_TOP, SKY_GAP, line=False)
        else:                                                      # r2: the ho's lift away as the banner comes in
            v = C.ease(C.prog(t, T_HO_OUT, 0.20)); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ho_block(lay, t, SKY_XH, SKY_TOP, SKY_GAP, line=False)
            a_ = np.asarray(lay, np.float32).copy(); a_[..., 3] *= (1 - v); lay = Image.fromarray(a_.astype(np.uint8), "RGBA"); im.paste(lay, (0, int(-40 * v)), lay)
    if t >= T_BAN: banner(im, t)
    is_real = real[2] if pl is last else (real[0] if pl is wide else real[1])
    if is_real and TAG_BOX: tag(im, t)                            # the cast plates' blank tag: to: me / from: me
    return im

def checks():
    P.CHECKS.clear(); g = geo(); m = {}; ui_layer(226.6, m); tb = g["tbox"]; hit = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    C.check("s13: terminal strip + usage bars as one block centred in the frame", g["block"], (0, 0, C.W, C.H))
    for i in range(2): C.check(f"s13: label 'Ultra #{i + 1} · 100%' centred on its bar", m["labels"][i], (g["bars"][i][0], m["labels"][i][1], g["bars"][i][2], m["labels"][i][3]))
    C.check("s13: the two bars + labels centred on the strip's height", (g["bx"], m["labels"][0][1], g["bx"] + g["barw"], g["bars"][1][3]), (g["bx"], tb[1], g["bx"] + g["barw"], tb[3]), axis="xy")
    things = [("terminal strip", tb)] + [(f"bar {i + 1}", g["bars"][i]) for i in range(2)] + [(f"label {i + 1}", m["labels"][i]) for i in range(2)]
    pairs = [(a, b) for a, x in things for b, y in things if a < b and hit(x, y)]
    P.CHECKS.append(f"{'PASS' if not pairs else 'FAIL'}  s13: strip, bars and labels overlap each other: {pairs or 'none'}")
    for name, hb in HEADS.items():                                 # at the end of the UI's time, when the push has brought the heads closest
        hs = on_screen(hb, T_UI_OUT + 0.3); clear = hs[1] - max(b[3] for _, b in things) - 34                # 34 px: how far a snapped bar sags
        P.CHECKS.append(f"{'PASS' if clear >= 30 and not any(hit(hs, b) for _, b in things) else 'FAIL'}  s13: {name}'s head is clear of the strip and the bars: {clear:.0f} px of sky between the lowest panel edge (a snapped bar included) and the top of the head")
    sky = on_screen((0, SKY_WIDE, C.W, SKY_WIDE), T_UI_OUT)[1]; low = max(b[3] for _, b in things)
    P.CHECKS.append(f"{'PASS' if low <= sky else 'FAIL'}  s13: the whole block sits in the plate's clear sky (lowest edge y {low:.0f}, sky ends y {sky:.0f})")
    m2 = {}; ho_block(Image.new("RGB", (C.W, C.H)), 232.5, SKY_XH, SKY_TOP, SKY_GAP, m2)
    C.check("s13: 'ho, ho, ho.' on the frame axis (sky)", m2["ho"], (0, 0, C.W, C.H)); C.check("s13: 'Santa is at capacity. Try again Dec 26.' on the frame axis (sky)", m2["line"], (0, 0, C.W, C.H))
    for name, hb in SANTA.items():
        hs = on_screen(hb, T1); clear = hs[1] - m2["line"][3]; touching = hit(hs, m2["ho"]) or hit(hs, m2["line"])
        P.CHECKS.append(f"{'PASS' if clear >= 30 and not touching else 'FAIL'}  s13: Santa plate, {name}: {clear:.0f} px of sky between the line and its top (at the last frame, the tightest)")
    P.CHECKS.append(f"{'PASS' if m2['line'][3] <= on_screen((0, SKY_SANTA, 0, SKY_SANTA), T1)[1] else 'FAIL'}  s13: ho block and line inside the clear sky (line ends y {m2['line'][3]:.0f}, sky ends y {on_screen((0, SKY_SANTA, 0, SKY_SANTA), T1)[1]:.0f}); top margin {m2['ho'][1]:.0f} px")
    m3 = dict(ho=(0, 0, 0, 0))
    if HO == "card":
        card(232.0, m3); C.check("s13: 'ho, ho, ho.' on the frame axis (card)", m3["ho"], (0, 0, C.W, C.H)); C.check("s13: the line on the frame axis (card)", m3["line"], (0, 0, C.W, C.H))
        C.check("s13: both lines as one block, centred in the sky above the snow (card)", (min(m3["ho"][0], m3["line"][0]), m3["ho"][1], max(m3["ho"][2], m3["line"][2]), m3["line"][3]), (0, 0, C.W, 960), axis="xy")
    P.CHECKS.append(f"INFO  s13: terminal type {FS} px (line {g['info']['lh']:.1f} px = 1/{C.H / g['info']['lh']:.1f} of frame); bar labels 50 px type; the line 56 px bold mono; piped x-height {SKY_XH} px in the sky ('ho, ho, ho.' {m2['ho'][2] - m2['ho'][0]:.0f}x{m2['ho'][3] - m2['ho'][1]:.0f} px), {int((m3['ho'][3] - m3['ho'][1]))} px tall on the card; zoom {zoom(T0):.3f} to {zoom(T1):.3f}")
    P.CHECKS.append(f"INFO  s13: plates real? wide {_P.get('p', plates())[3][0]}, santa {_P.get('p', plates())[3][1]}, present {_P.get('p', plates())[3][2]} (True = the cast plate; False = hero_v4 stand-in / not landed); HO mode '{HO}'")
    P.CHECKS.append("INFO  s13: on-screen copy: Can we make one more? / You've reached your usage limit. / Again. / On both? / On both. / Ultra #1 · 100% / Ultra #2 · 100% / ho, ho, ho. / Santa is at capacity. Try again Dec 26.")
    C.save_checks("s13_outro")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
