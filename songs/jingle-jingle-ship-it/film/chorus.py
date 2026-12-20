"""The chorus 4-up on ivory: Wrapped it! Broke it! Fixed it! Shipped it! as ONE parcel in four states.
  python film_v5/chorus.py  -> build/look_v6/chorus_ivory.png + checks/chorus.txt
frame(...) is the animatable scene (motion.py drives it); row() lays any list of sprites out with equal gaps and margins (chant 2's bigger run)."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pipe as P, parcel as PC
import numpy as np
from PIL import Image
S = 256; PITCH = 440; GROUND = 778; WORDS = ["wrapped it!", "broke it!", "fixed it!", "shipped it!"]; WSEED = [3, 8, 14, 21]; WXH = 40; WBASE = 942
TITLE = ["jingle!", "jingle!", "ship it!"]; TSEED = [41, 47, 53]; TXH = 72; TBASE = 214; TGAP = 64
LIGHT_COLS = ["red", "green", "blue", "lilac"]                       # on ivory: no white, no yellow
_C = {}; EDGE = []
def cols(n, seed):
    rnd = random.Random(seed * 131 + 5); out = []; last = prev = None
    for i in range(n):
        c = "orange" if (rnd.random() < 0.10 and last != "orange" and i) else rnd.choice([c for c in LIGHT_COLS if c not in (last, prev)]); out.append(c); prev = last; last = c
    return out
def word(text, xh, seed):
    """-> (layer, ink box, order map, baseline y inside the layer). Cached on disk (film_v5/cache)."""
    k = (text, xh, seed)
    if k not in _C:
        img, ink, order = P.cached(P.piped, text, xh, seed=seed, on_light=True, colors=cols(len(text), seed), order=True); _C[k] = (img, ink, order, P.baseline_of(text, xh, seed))
    return _C[k]
def put_base(c, w, cx, base_y, prog=None):
    """a piped word centred on cx by its ink, sitting on the baseline base_y. prog: 0..1 pipes it on (None = finished). -> ink box in the frame."""
    img, ink, order, bl = w
    if prog is not None:
        if prog <= 0: return None
        img = P.reveal(img, order, prog)
    x = int(round(cx - (ink[0] + ink[2]) / 2)); y = int(round(base_y - bl)); P.paste(c, img, x, y); return (x + ink[0], y + ink[1], x + ink[2], y + ink[3])
def row(widths, frame_w=1920):
    """left edges for sprites of the given visible widths: equal gaps, and margins equal to the gaps."""
    g = (frame_w - sum(widths)) / (len(widths) + 1); xs = []; x = g
    for w in widths: xs.append(x); x += w + g
    return xs, g
def slots():
    """the four column axes (evenly spaced, symmetric about the frame axis) and each present's left edge (its visible box centred on its axis)."""
    if "slots" not in _C:
        sp = [PC.parcel(i + 1, S) for i in range(4)]; COLS = [960 + (i - 1.5) * PITCH for i in range(4)]; _C["slots"] = (COLS, [cx - (b[2] - b[0]) / 2 for cx, (_, _, b) in zip(COLS, sp)], PITCH)
    return _C["slots"]
def title_layout():
    inks = [word(w, TXH, s)[1] for w, s in zip(TITLE, TSEED)]; ws = [k[2] - k[0] for k in inks]; tot = sum(ws) + TGAP * 2; x = 960 - tot / 2; cxs = []
    for w in ws: cxs.append(x + w / 2); x += w + TGAP
    return cxs
def bg():
    if "bg" not in _C:
        c = P.backdrop("ivory", seed=1); cxs = title_layout(); COLS, xs, g = slots()
        av = [(cx - 300, 30, cx + 300, 290) for cx in cxs] + [(x - 215, 410, x + 225, GROUND + 60) for x in COLS[:3]] + [(COLS[3] - 270, 320, COLS[3] + 270, GROUND + 60)] + [(x - 250, WBASE - 120, x + 250, WBASE + 70) for x in COLS] + [(460, 330, 1460, 760)]
        placed = []
        for j, cn in enumerate(["red", "green", "lilac", "blue", "red", "green", "blue", "lilac", "red", "green", "blue", "lilac", "red", "green"]):
            placed += P.flakes(c, n=1, seed=60 + j * 7, avoid=av + placed, color=P.PAL[cn], sizes=(22, 40), region=(46, 46, 1874, 1034), margin=40)
        _C["bg"] = c
    return _C["bg"].copy()

def frame(tp=(None, None, None), thop=(0, 0, 0), pp=(None,) * 4, pscale=(1,) * 4, pdx=(0,) * 4, pdy=(0,) * 4, show=(True,) * 4, sl=None, checks=False):
    """tp: title word progress (None = finished, <=0 hidden); thop: px each title word is lifted; pp: word progress under each parcel;
    pscale/pdx/pdy/show: each present. sl: None = the fourth is the finished present-on-sleigh (still); or (show, dx, dy, lines) to draw the
    sleigh by itself and the fourth present (the taped one) standing on its deck, each moved on its own."""
    c = bg(); cxs = title_layout(); COLS, xs, g = slots(); tb = []; pb = []; wb = []
    for i, (w, s) in enumerate(zip(TITLE, TSEED)):
        b = put_base(c, word(w, TXH, s), cxs[i], TBASE - thop[i], tp[i])
        if b: tb.append(b)
    for i in range(4):
        im, (ax, ay), bb = PC.parcel(i + 1, S); x0 = xs[i] - bb[0]; y0 = GROUND - ay
        if i == 3 and sl is not None:
            if sl[0]: sim = PC.sleigh(S, lines=sl[3])[0]; P.paste(c, sim, int(round(x0 + sl[1])), int(round(y0 + sl[2])))
            b3, (ax3, ay3), _ = PC.box(3, S); odx, ody = PC.on_sleigh(S); im, ax, ay = b3, ax3, ay3; x0 += odx; y0 += ody
        if show[i]:
            k = pscale[i]; px, py = x0 + ax + pdx[i], y0 + ay + pdy[i]
            if abs(k - 1) > 0.004: im = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.BILINEAR)
            else: k = 1
            P.paste(c, im, int(round(px - ax * k)), int(round(py - ay * k)))
        if checks:
            b = (xs[i], y0 + bb[1], xs[i] + bb[2] - bb[0], y0 + bb[3]); pb.append(b); P.check(f"chorus: parcel {i+1} on its column axis", b, (COLS[i] - 320, 0, COLS[i] + 320, 1080))
            if i == 3: pr, pn = im.info["prod"], im.info["panel"]; P.check("chorus: PROD on the sleigh's side panel", (x0 + pr[0], y0 + pr[1], x0 + pr[2], y0 + pr[3]), (x0 + pn[0], y0 + pn[1], x0 + pn[2], y0 + pn[3]), "xy")
        b = put_base(c, word(WORDS[i], WXH, WSEED[i]), COLS[i], WBASE, pp[i])
        if checks and b: wb.append(b); P.check(f"chorus: '{WORDS[i]}' under parcel {i+1}, on the column axis", b, (COLS[i] - 320, 0, COLS[i] + 320, 1080))
    if checks:
        def note(ok, s): line = f"{'PASS' if ok else 'FAIL'}  {s}"; P.CHECKS.append(line); print(line)
        P.check("chorus: 'jingle! jingle! ship it!' as one block on the frame axis", (tb[0][0], min(b[1] for b in tb), tb[2][2], max(b[3] for b in tb)), (0, 0, 1920, 1080))
        note(True, f"chorus: the three title words sit on one baseline (y {TBASE}, x-height {TXH} px), placed by P.baseline_of, not by their ink boxes")
        note(True, f"chorus: the four words share one x-height ({WXH} px = 1/{1080 / WXH:.1f} of the frame) and one baseline (y {WBASE}); ink boxes top-bottom: {[(int(b[1]), int(b[3])) for b in wb]}")
        nd = [b[3] - WBASE for b, w in zip(wb, WORDS) if not any(ch in w for ch in 'gjpqy')]; note(max(nd) - min(nd) <= 8 if nd else True, f"chorus: words without descenders ('broke it!', 'fixed it!') end {[int(v) for v in nd]} px under the baseline (bead radius + wobble), the same for both")
        row_box = (pb[0][0], min(b[1] for b in pb), pb[3][2], max(b[3] for b in pb)); P.check("chorus: the row of four presents on the frame axis", row_box, (0, 0, 1920, 1080))
        gaps = [pb[i + 1][0] - pb[i][2] for i in range(3)]; note(min(gaps) >= 40, f"chorus: column axes evenly spaced ({PITCH} px apart: {[int(v) for v in COLS]}), symmetric about the frame axis; clear gaps between the presents {[int(v) for v in gaps]} px")
        wrow = (wb[0][0], min(b[1] for b in wb), wb[3][2], max(b[3] for b in wb)); P.check("chorus: the four words as one row on the frame axis", wrow, (0, 0, 1920, 1080))
        gw = [wb[i + 1][0] - wb[i][2] for i in range(3)]; note(min(gw) >= 24, f"chorus: gaps between the four piped words: {[int(v) for v in gw]} px")
        m = min(min(b[0], b[1], 1920 - b[2], 1080 - b[3]) for b in tb + pb + wb); note(m >= 40, f"chorus: every block at least 40 px inside the frame (closest: {int(m)} px)")
        note(min(b[1] for b in pb) - max(b[3] for b in tb) >= 16, f"chorus: title clear of the presents (gap {int(min(b[1] for b in pb) - max(b[3] for b in tb))} px); words clear of the presents (gap {int(min(b[1] for b in wb) - GROUND)} px under the ground line)")
        fc = PC.parcel(2, S)[0].info["frag_cap"]; pc = PC.parcel(4, S)[0].info["prod_cap"]
        note(fc >= 49, f"chorus: FRAGILE capitals {fc:.0f} px tall (1/{1080 / fc:.1f} of the frame; the bar is 49 px)"); note(pc >= 49, f"chorus: PROD capitals {pc:.0f} px tall (1/{1080 / pc:.1f} of the frame)")
        note(True, f"INFO chorus: presents drawn at S = {S} px (front face {S} px wide); the small tag 'to: me / from: me' is {int(S * 0.105)} px handwriting: the hidden detail, the big tag follows in the next shot")
    return c

if __name__ == "__main__":
    c = frame(checks=True); c.save(os.path.join(P.OUT, "chorus_ivory.png")); P.save_checks("chorus"); c.resize((640, 360), Image.LANCZOS).save(os.path.join(P.HERE, "_chorus_640.jpg"), quality=88)
    c.crop((560, 300, 1520, 840)).save(os.path.join(P.HERE, "_chorus_crop.png"))
