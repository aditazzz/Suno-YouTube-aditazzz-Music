"""Shared by the two chant scenes (s07_chant1, s10b_chant2): the chorus fork's own helpers. Everything static is built once per process.
  kit()                 sprites + layout of the 4-up on ivory (title, four column axes, the presents, the sleigh, the four words)
  tagkit(...) / tagshot the tag insert on its green paper ("gift it!" / "no gift receipt!" + a handwritten aside)
  stop_stage(...)       the night-blue ground of a stop (sugar snow, white flakes, the present on the snow)
  stamp_mark / stamp_on the SHIPPED rubber stamp: the ink mark, and the wooden stamp coming down, hitting on its word and lifting away
"""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import core as C, pipe as P, parcel as PC, tag as TG

S = 256; PITCH = 440; GROUND = 778; WXH = 40; WBASE = 942; TXH = 72; TBASE = 214; TGAP = 64
WORDS = ["wrapped it!", "broke it!", "fixed it!", "shipped it!"]; WSEED = [18, 8, 14, 40]; WTRACK = [0.15, 0.16, 0.16, 0.17]; TITLE = ["jingle!", "jingle!", "ship it!"]; TSEED = [41, 47, 53]
LIGHT_COLS = ["red", "green", "blue", "lilac"]
# Both rows have to read as centred (the visible group of presents AND the row of words), each word under its own present. The fourth object
# (present + sleigh) is wider than the first and "wrapped it!" is wider than "shipped it!", which pull the two rows apart. So: the sleigh's
# overhang is trimmed (a short tail, a smaller nose), the two outer words use seeds (and a hair of tracking) that make them nearly equal, and
# the column axes are set half-way between the two centring conditions. checks() logs what is left (both rows within 0.5%).
SLEIGH = dict(lo=0.045, ro=1.27, back=-0.03, curl=0.55)
def cols(n, seed):
    """letter colours for ivory: no white, no yellow, the odd orange (same sequence as the look round's chorus.py)."""
    rnd = random.Random(seed * 131 + 5); out = []; last = prev = None
    for i in range(n):
        c = "orange" if (rnd.random() < 0.10 and last != "orange" and i) else rnd.choice([c for c in LIGHT_COLS if c not in (last, prev)]); out.append(c); prev = last; last = c
    return out
def paste_k(c, im, ax, ay, px, py, k=1.0):
    """im with its anchor (ax, ay) at (px, py), scaled by k about the anchor."""
    if abs(k - 1) > 0.004: im = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.BILINEAR)
    else: k = 1.0
    P.paste(c, im, int(round(px - ax * k)), int(round(py - ay * k)))
def bbox_of(im, thr=170): return im.split()[3].point(lambda v: 255 if v > thr else 0).getbbox()

_K = {}
def kit():
    """the 4-up: column axes evenly spaced (PITCH), shifted so the VISIBLE group of four (three presents + the present on its sleigh) is centred on the frame."""
    if _K: return _K
    k = _K; k["title"] = [C.word(w, TXH, seed=s, on_light=True, colors=cols(len(w), s)) for w, s in zip(TITLE, TSEED)]
    k["words"] = [C.word(w, WXH, seed=s, on_light=True, colors=cols(len(w), s), **({} if tr == 0.16 else dict(track=tr))) for w, s, tr in zip(WORDS, WSEED, WTRACK)]
    k["tpos"], _ = C.line_of(k["title"], C.W / 2, TBASE, TGAP)
    k["par"] = [PC.box(i, S) for i in (1, 2, 3)]; k["sl"] = PC.sleigh(S, False, **SLEIGH); k["sll"] = PC.sleigh(S, True, **SLEIGH); odx, ody = PC.on_sleigh(S); k["on"] = (odx, ody)
    comp = {}
    for st in (1, 2, 3):                                     # the present (in any state) standing on the sleigh: one sprite each, same canvas as the sleigh
        im = k["sl"][0].copy(); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); lay.paste(k["par"][st - 1][0], (odx, ody)); im.alpha_composite(lay); comp[st] = (im, k["sl"][1], bbox_of(im))
    k["comp"] = comp; cb = comp[3][2]; w1 = k["par"][0][2][2] - k["par"][0][2][0]; w4 = cb[2] - cb[0]
    sp = C.W + (w1 - w4) / 2; sw = C.W + (k["words"][0].w - k["words"][3].w) / 2           # a1 + a4 that centres the presents / the words
    a1 = ((sp + sw) / 2 - 3 * PITCH) / 2; k["axes"] = [a1 + i * PITCH for i in range(4)]; k["centring"] = (sp, sw)
    k["x"] = [k["axes"][i] - (k["par"][i][2][0] + k["par"][i][2][2]) / 2 for i in range(3)] + [k["axes"][3] - (cb[0] + cb[2]) / 2]      # each sprite's canvas left
    k["y"] = [GROUND - k["par"][i][1][1] for i in range(3)] + [GROUND - k["sl"][1][1]]
    k["boxes"] = [(k["x"][i] + b[0], k["y"][i] + b[1], k["x"][i] + b[2], k["y"][i] + b[3]) for i, b in enumerate([p[2] for p in k["par"]] + [cb])]
    c = C.ground("ivory", seed=1); av = [(x - 300, 30, x + 300, 300) for x, _ in k["tpos"]] + [(b[0] - 60, 400, b[2] + 70, GROUND + 70) for b in k["boxes"][:3]] + [(k["boxes"][3][0] - 110, 320, C.W, GROUND + 70)]
    av += [(x - 260, WBASE - 120, x + 260, WBASE + 70) for x in k["axes"]] + [(330, 300, 1590, 790)]
    placed = []
    for j, cn in enumerate(["red", "green", "lilac", "blue"] * 3 + ["red", "green"]):
        placed += P.flakes(c, n=1, seed=60 + j * 7, avoid=av + placed, color=P.PAL[cn], sizes=(22, 40), region=(46, 46, 1874, 1034), margin=40)
    k["bg"] = c; return k

def draw_title(c, t, K, piped=True, lift=(0, 0, 0)):
    """the three title words on one baseline; piped on at j1/j2/s1 when piped, else finished. lift: px each word is hopped up. -> ink boxes."""
    k = kit(); ps = (C.prog(t, K["j1"], 0.40), C.prog(t, K["j2"], 0.36), C.prog(t, K["s1"], 0.56)) if piped else (1, 1, 1); out = []
    for i in range(3):
        b = k["title"][i].draw(c, k["tpos"][i][0], TBASE - lift[i], p=ps[i], anchor="base")
        if b: out.append(b)
    return out
def draw_words(c, t, K, done=False):
    k = kit(); out = []
    for i, (key, dur) in enumerate((("w", 0.46), ("b", 0.38), ("f", 0.38), ("sh", 0.40))):
        b = k["words"][i].draw(c, k["axes"][i], WBASE, p=1 if done else C.prog(t, K[key] + 0.03, dur), anchor="base")
        if b: out.append(b)
    return out
def draw_box(c, i, state=None, scale=1.0, dx=0.0, dy=0.0):
    """present number i (0..2) at its column (state: which of the three states to draw there; default its own)."""
    k = kit(); im, (ax, ay), bb = k["par"][i if state is None else state - 1]; im0, (ax0, ay0), bb0 = k["par"][i]
    cx = k["axes"][i] - (bb[0] + bb[2]) / 2 + ax; paste_k(c, im, ax, ay, cx + dx, GROUND + dy, scale)
def draw_sleigh(c, dx=0.0, dy=0.0, lines=False, col=3, load=None, scale=1.0):
    """the sleigh at column col (default the fourth). load: None = empty, or 1..3 = the present in that state standing on it."""
    k = kit(); x0 = k["x"][3] + (col - 3) * PITCH; y0 = k["y"][3]
    if load is None: im = (k["sll"] if lines else k["sl"])[0]
    else: im = k["comp"][load][0]
    ax, ay = k["sl"][1]
    if abs(scale - 1) > 0.004: paste_k(c, im, ax, ay, x0 + ax + dx, y0 + ay + dy, scale)
    else:
        P.paste(c, im, int(round(x0 + dx)), int(round(y0 + dy)))
        if load is not None and lines: pass
def draw_on_deck(c, scale=1.0, dx=0.0, dy=0.0, state=3, col=3):
    """the present standing on the deck of the sleigh at column col, scaled about its own base (for the landing pop)."""
    k = kit(); im, (ax, ay), bb = k["par"][state - 1]; x0 = k["x"][3] + (col - 3) * PITCH + k["on"][0]; y0 = k["y"][3] + k["on"][1]
    paste_k(c, im, ax, ay, x0 + ax + dx, y0 + ay + dy, scale)

def soft_snow(img, t, ivory=True, n=46):
    """the soft out-of-focus snow of the look round's motion test: cool flakes on ivory, white on the dark tag shot. Returns a new RGB image."""
    a = np.asarray(img.convert("RGB"), np.float32); ov = np.zeros((540, 960), np.float32)
    for i in range(n):
        x0, y0, sp, r, al, ph = random.Random(i).uniform(0, 960), random.Random(i + 99).uniform(0, 615), random.Random(i + 7).uniform(19, 52), random.Random(i + 3).uniform(1.9, 6), random.Random(i + 5).uniform(0.10, 0.34), random.Random(i + 11).uniform(0, 6.28)
        y = (y0 + sp * t * 2.2) % 615 - 37; x = (x0 + 12 * math.sin(t * 0.9 + ph)) % 960; cv2.circle(ov, (int(x), int(y)), max(1, int(r)), al, -1, cv2.LINE_AA)
    ov = cv2.resize(cv2.GaussianBlur(ov, (0, 0), 2.0), (C.W, C.H), interpolation=cv2.INTER_LINEAR)[..., None]
    a = a + (np.array([214, 226, 244], np.float32)[None, None] - a) * ov * 0.55 if ivory else a + (255 - a) * ov * 0.8
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")

# ------------------------------------------------------------------ the tag insert (the approved tag.png look: cream tag on green wrapping paper)
def chant_tag_base(): return TG.base()
def tagkit(lines=("gift it!", "no gift receipt!"), seeds=(31, 36), hand="no returns. no refunds. no rollbacks.", xh=92):
    key = ("tag", lines, seeds, hand)
    if key in _K: return _K[key]
    c, TAGB, AREA, hole = P.cached(chant_tag_base); c = c.copy(); cx = (AREA[0] + AREA[2]) / 2; mw = AREA[2] - AREA[0] - 150
    w1, x1 = C.fit_word(lines[0], mw, xh, seed=seeds[0], on_light=True); w2, x2 = C.fit_word(lines[1], mw, xh, seed=seeds[1], on_light=True)
    d = ImageDraw.Draw(c); fs = 92
    while True:
        f = P.font("Caveat-Medium.ttf", fs); bb = d.textbbox((0, 0), hand, font=f)
        if bb[2] - bb[0] <= AREA[2] - AREA[0] - 80 or fs < 50: break
        fs -= 2
    h3 = bb[3] - bb[1]; g1, g2 = 30, 40; total = w1.h + g1 + w2.h + g2 + h3; y = (AREA[1] + AREA[3]) / 2 - total / 2; y3 = y + w1.h + g1 + w2.h + g2
    lay = Image.new("RGBA", (int(bb[2] - bb[0]) + 16, int(h3) + 16), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((8 - bb[0], 8 - bb[1]), hand, font=f, fill=(52, 48, 62, 255))
    hb = (cx - (bb[2] - bb[0]) / 2, y3, cx + (bb[2] - bb[0]) / 2, y3 + h3)
    for (fx, fy, col, sz, sd) in [(AREA[0] + 80, y + 70, "red", 40, 1), (AREA[2] - 80, y + 56, "green", 46, 2), (AREA[0] + 56, y + w1.h + g1 + w2.h - 20, "blue", 34, 3), (AREA[2] - 52, y + w1.h + g1 + w2.h - 36, "lilac", 38, 4)]:
        if fx + sz / 2 + 16 < cx - max(w1.w, w2.w) / 2 or fx - sz / 2 - 16 > cx + max(w1.w, w2.w) / 2:
            fl = P.flake(sz, P.PAL[col], seed=sd); P.paste(c, fl, int(fx - fl.width / 2), int(fy - fl.height / 2))
    _K[key] = dict(bg=c, TAG=TAGB, AREA=AREA, hole=hole, cx=cx, w1=w1, w2=w2, y1=y + w1.h / 2, y2=y + w1.h + g1 + w2.h / 2, hand=lay, hb=hb, fs=fs, xh=(x1, x2)); return _K[key]
def tagshot(t, t1, t2, t_hand, d2=1.25, **kw):
    """the tag: line 1 piped from t1, line 2 from t2 over d2 seconds, the handwritten aside written from t_hand. -> RGB canvas (no camera)."""
    k = tagkit(**kw); c = k["bg"].copy(); k["w1"].draw(c, k["cx"], k["y1"], p=C.prog(t, t1, 0.42)); k["w2"].draw(c, k["cx"], k["y2"], p=C.prog(t, t2, d2))
    rv = C.clamp((t - t_hand) / 0.7)
    if rv > 0:
        lay = k["hand"] if rv >= 1 else k["hand"].crop((0, 0, max(1, int(k["hand"].width * rv)), k["hand"].height)); P.paste(c, lay, int(round(k["hb"][0] - 8)), int(round(k["hb"][1] - 8)))
    return c

# ------------------------------------------------------------------ the stops: night blue, sugar snow, the present on the snow
def stop_stage(seed=7, parcel_at=None, parcel_s=200, parcel_state=1, avoid=(), nflakes=11):
    """-> (RGB canvas, snow profile, present box). The quiet ground of a stop."""
    c = C.ground("night", seed=seed); prof = P.sugar_snow(c, y=1014, seed=seed + 2, amp=12); pb = None
    if parcel_at is not None:
        im, (ax, ay), bb = PC.box(parcel_state, parcel_s); gy = float(prof[int(parcel_at)]) + 10; P.paste(c, im, int(round(parcel_at - ax)), int(round(gy - ay)))
        pb = (parcel_at - ax + bb[0], gy - ay + bb[1], parcel_at - ax + bb[2], gy - ay + bb[3])
    P.flakes(c, n=nflakes, seed=seed, avoid=list(avoid) + ([pb] if pb else []) + [(0, 960, C.W, C.H)], color=P.PAL["white"], sizes=(22, 44), region=(50, 46, C.W - 50, 940), margin=30)
    return c, prof, pb

# ------------------------------------------------------------------ the SHIPPED rubber stamp
STAMP_RED = (190, 26, 40); STAMP_ANG = 7.0
def stamp_mark(text="SHIPPED", w=520, seed=3):
    """the ink a rubber stamp leaves: a double rule, condensed capitals, uneven ink. RGBA, rotated STAMP_ANG; .info['cap'] = capital height."""
    key = ("mark", text, w, seed)
    if key in _K: return _K[key]
    q = 2; h = int(w * 0.33); W2, H2 = w * q, h * q; m = Image.new("L", (W2, H2), 0); d = ImageDraw.Draw(m); b = int(h * 0.055 * q)
    d.rounded_rectangle((b // 2, b // 2, W2 - 1 - b // 2, H2 - 1 - b // 2), radius=int(h * 0.16 * q), outline=255, width=b)
    d.rounded_rectangle((b * 2.2, b * 2.2, W2 - 1 - b * 2.2, H2 - 1 - b * 2.2), radius=int(h * 0.11 * q), outline=255, width=max(2, b // 2))
    fs = int(h * 0.72 * q)
    while True:
        f = P.font("Anton-Regular.ttf", fs); bb = d.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= W2 - b * 9 or fs < 20: break
        fs -= 4
    d.text(((W2 - (bb[0] + bb[2])) / 2, (H2 - (bb[1] + bb[3])) / 2), text, font=f, fill=255); cap = (bb[3] - bb[1]) / q
    rs = np.random.RandomState(seed); a = np.asarray(m, np.float32) / 255
    n1 = cv2.GaussianBlur(rs.normal(0, 1, a.shape).astype(np.float32), (0, 0), 1.6 * q); n1 /= n1.std() + 1e-6; n2 = cv2.GaussianBlur(rs.normal(0, 1, a.shape).astype(np.float32), (0, 0), 16 * q); n2 /= n2.std() + 1e-6
    dens = np.clip(0.93 + 0.10 * n2, 0.72, 1.0) * np.clip((n1 + 1.9 + 0.5 * n2) * 2.2, 0, 1)          # patchy pressure + small dry specks
    a = cv2.GaussianBlur(a * dens, (0, 0), 0.5 * q); rgb = np.zeros(a.shape + (3,), np.float32) + np.array(STAMP_RED, np.float32)
    im = Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS).rotate(STAMP_ANG, expand=True, resample=Image.BICUBIC)
    im.info["cap"] = cap; im.info["size"] = (w, h); _K[key] = im; return im
def stamp_tool(w=520):
    """the stamp itself, seen from above: a wooden mount with a turned handle. RGBA, rotated like the mark."""
    key = ("tool", w)
    if key in _K: return _K[key]
    q = 2; bw, bh = int(w * 1.10 * q), int(w * 0.33 * 1.28 * q); im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); rs = np.random.RandomState(5)
    v, u = np.mgrid[0:bh, 0:bw].astype(np.float32); u /= bw; v /= bh
    grain = cv2.GaussianBlur(rs.normal(0, 1, (bh, bw)).astype(np.float32), (0, 0), sigmaX=40, sigmaY=1.4); grain /= grain.std() + 1e-6
    wood = np.array((168, 112, 62), np.float32)[None, None] * (1.06 - 0.20 * v + 0.05 * (1 - u) + 0.05 * grain)[..., None]
    msk = Image.new("L", (bw, bh), 0); ImageDraw.Draw(msk).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=int(bh * 0.10), fill=255)
    im = Image.fromarray(np.dstack([np.clip(wood, 0, 255), np.asarray(msk, np.float32)]).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, bw - 4, bh - 4), radius=int(bh * 0.10), outline=(120, 76, 40, 255), width=4 * q); d.rounded_rectangle((8 * q, 8 * q, bw - 8 * q, bh - 8 * q), radius=int(bh * 0.08), outline=(206, 150, 96, 140), width=2 * q)
    r = bh * 0.40; cx, cy = bw / 2, bh / 2; yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32); dd = np.hypot(xx - cx, yy - cy) / r
    knob = np.array((196, 138, 84), np.float32)[None, None] * (1.12 - 0.34 * np.clip(dd, 0, 1) ** 2 + 0.05 * grain)[..., None] + (np.exp(-(((xx - cx + r * 0.32) / (r * 0.30)) ** 2 + ((yy - cy + r * 0.34) / (r * 0.26)) ** 2)) * 70)[..., None]
    ka = np.clip((1 - dd) * r / 1.5 + 0.5, 0, 1); sh = np.clip((1 - np.hypot(xx - cx - r * 0.10, yy - cy - r * 0.16) / (r * 1.16)) * 4, 0, 1) * 0.40 * (1 - ka)
    arr = np.asarray(im, np.float32).copy(); arr[..., :3] = arr[..., :3] * (1 - sh[..., None]); arr[..., :3] = arr[..., :3] * (1 - ka[..., None]) + np.clip(knob, 0, 255) * ka[..., None]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(out); d.ellipse((cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55), outline=(150, 100, 58, 150), width=2 * q)
    out = out.resize((bw // q, bh // q), Image.LANCZOS).rotate(STAMP_ANG, expand=True, resample=Image.BICUBIC); _K[key] = out; return out
def stamp_on(c, t, hit, cx, cy, w=520, text="SHIPPED", from_=(430, -900), to=(560, -1000)):
    """the stamp comes down from the upper right, hits (cx, cy) at `hit`, holds two frames, lifts away up and out; the ink stays and settles.
    Draws onto c (RGB). Returns the mark's box once it is on the paper, else None."""
    mark = stamp_mark(text, w); tool = stamp_tool(w); t_in = hit - 0.26; t_up = hit + 0.066; box = None
    if t >= hit:                                                              # the ink: wet at first, then it settles into the paper
        u = t - hit; al = 0.86 + 0.14 * math.exp(-u * 2.4); m = mark
        if al < 0.995: a = np.asarray(mark, np.float32).copy(); a[..., 3] *= al; m = Image.fromarray(a.astype(np.uint8), "RGBA")
        P.paste(c, m, int(round(cx - mark.width / 2)), int(round(cy - mark.height / 2))); box = (cx - mark.width / 2, cy - mark.height / 2, cx + mark.width / 2, cy + mark.height / 2)
    if t_in <= t < t_up + 0.36:
        if t < hit: e = ((t - t_in) / 0.26) ** 2; k = 1.55 - 0.55 * e; px, py = cx + from_[0] * (1 - e), cy + from_[1] * (1 - e)
        elif t < t_up: k = 1.0; px, py = cx, cy
        else: e = C.ease_in((t - t_up) / 0.36, 2.2); k = 1.0 + 0.5 * e; px, py = cx + to[0] * e, cy + to[1] * e
        tl = tool if abs(k - 1) < 0.004 else tool.resize((int(tool.width * k), int(tool.height * k)), Image.BILINEAR)
        if k > 1.01:                                                         # its shadow on the paper, further away the higher it is
            sa = tl.split()[3].filter(ImageFilter.GaussianBlur(6 + 26 * (k - 1))); sh = Image.new("RGBA", tl.size, (8, 10, 24, 0)); sh.putalpha(sa.point(lambda v: int(v * 0.38)))
            P.paste(c, sh, int(round(px - tl.width / 2 + (k - 1) * 90)), int(round(py - tl.height / 2 + (k - 1) * 170)))
        P.paste(c, tl, int(round(px - tl.width / 2)), int(round(py - tl.height / 2)))
    return box
