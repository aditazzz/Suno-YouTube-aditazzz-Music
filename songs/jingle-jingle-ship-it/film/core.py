"""film_v5 core: what every scene of "Jingle Jingle Ship It" shares.

A scene is a module film_v5/scenes/<id>.py with
    def render(t): -> PIL RGB image, 1920x1080, for the absolute song time t (seconds)
    SHOTS = [("name", t0, t1), ...]            (optional, for PARTS.json)
Scenes are pure functions of t (no state between frames), so any frame can be rendered alone and in any process.
Design space is 1920x1080; the rough cut is scaled to 1280x720 by render.py, the final is the same code at full size.

    import core as C, pipe as P
    w = C.word("jingle!", 120, seed=3, on_light=True)        # cached sprite (lettering + shadow + piping order)
    box = w.draw(canvas, cx, cy, p=C.prog(t, 94.0, 0.4))      # p: 0..1 piped on; returns the ink box (for checks)
    C.snow(canvas, t)                                         # falling snow (night scenes)        C.flakefall(canvas, t)  (ivory scenes)
    img = C.cam(img, t, t0, hits=[...])                       # the little zoom pulse on each hit + slow push
    img = C.through_window(building_img, win_box, inner_img, u)   # u 0..1: from the building through a window into the scene
"""
import os, sys, math, json, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); STUDIO = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, HERE)
import pipe as P

FPS = 30; W, H = 1920, 1080
BUILD = os.path.join(ROOT, "build"); CUT = os.path.join(BUILD, "cut6"); CAST = os.environ.get("JJ_CAST") or os.path.join(BUILD, "cast_v1"); HERO = os.path.join(BUILD, "hero_v4")
AUDIO = os.path.join(ROOT, "audio", "All I Want for Christmas (clean).wav"); DUR = 236.2; NFRAMES = int(round(DUR * FPS))
IVORY = (251, 247, 239); NIGHT = (14, 26, 62); INK = (62, 50, 44); GREY = (128, 110, 94)
RED, GREEN, LILAC, BLUE, WHITE, ORANGE, YELLOW = (P.PAL[k] for k in ("red", "green", "lilac", "blue", "white", "orange", "yellow"))

# ------------------------------------------------------------------ time
LINES = json.load(open(os.path.join(BUILD, "timed.json")))            # [{sec, text, s, e, wt:[word onsets]}]
BEATS = json.load(open(os.path.join(BUILD, "beats.json")))["beats"]  # tracked beats (the tempo drifts 137-142 bpm, so there is no fixed grid)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u, k=3): u = clamp(u); return 1 - (1 - u) ** k
def ease_in(u, k=3): return clamp(u) ** k
def prog(t, t0, dur): return clamp((t - t0) / max(dur, 1e-6))
def pop(u, k=15, w=19): return 0.0 if u < 0 else max(0.04, 1 - math.exp(-u * k) * math.cos(u * w))          # scale: 0 -> overshoot -> 1 (u in seconds)
def hop(t, th, amp=30, dur=0.30): u = (t - th) / dur; return amp * math.sin(math.pi * u) if 0 < u < 1 else 0.0
def pulse(t, hits, k=9, a=1.0): return sum(a * math.exp(-(t - h) * k) for h in hits if h <= t)
def beat_near(t): return min(BEATS, key=lambda b: abs(b - t))
def beats_in(a, b): return [x for x in BEATS if a <= x < b]
def bars_from(anchor, a, b):
    """bar lines between a and b: every 4th tracked beat, counted from the beat nearest to anchor."""
    i0 = min(range(len(BEATS)), key=lambda i: abs(BEATS[i] - anchor)); return [BEATS[i] for i in range(i0 % 4, len(BEATS), 4) if a <= BEATS[i] < b]
def line(text_start, sec=None, nth=0):
    """the timed lyric line whose text starts with text_start (optionally in section sec, nth match) -> dict."""
    hits = [l for l in LINES if l["text"].lower().startswith(text_start.lower()) and (sec is None or l["sec"] == sec)]
    return hits[nth]
# Measured by the film session from the audio (the aligner is wrong or silent here; see film_v5/STATE.md):
#   chant 1 from the look session's motion test; chant 2 and the last chant by fitting chant 1's vocal envelope (corr 0.81 / 0.78).
CHANT1 = dict(j1=94.00, j2=94.48, s1=94.88, j3=95.60, j4=96.16, s2=96.56, w=97.28, b=97.84, f=98.32, sh=98.80, g=99.20, n=99.76, r=100.56, j5=102.56, j6=103.12, s3=103.52)
CHANT2 = dict(j1=168.34, j2=168.81, s1=169.20, j3=169.91, j4=170.46, s2=170.86, w=171.56, b=172.12, f=172.59, sh=173.06, g=173.45, n=174.00, r=174.79, j5=176.76, j6=177.31, s3=177.70)
CHANT3 = dict(j1=209.12, j2=209.59, s1=209.98, j3=210.68, j4=211.23, s2=211.62, w=212.33, b=212.88, f=213.35, sh=213.82, g=214.21, n=214.76, r=215.54, j5=217.50, j6=218.05, s3=218.45)
SPOKEN = dict(   # speech spans measured on the vocal stem / the mix (start, end)
    hey_claude=(1.46, 2.18), yes=(2.50, 2.96), write_letter=(3.18, 4.80), of_course=(4.88, 6.00), a_sub=(6.08, 7.52), already=(7.68, 9.22), finished=(9.94, 10.62),
    band_in=(10.75, 12.20), again=(11.58, 11.78), build_up=(17.00, 18.70), kick=(18.78, 19.25),
    who_approved=(104.26, 105.38), never_mind1=(105.52, 105.86), ship_it1=(105.98, 107.04), break1=(107.80, 114.56),
    second_for=(144.32, 145.34), check_first=(145.48, 146.92), who_checks=(147.08, 148.04), birthday=(148.68, 150.02), valentines=(151.10, 152.94),
    did_we_test=(178.54, 179.42), never_mind2=(179.66, 180.02), ship_it2=(180.14, 181.20), apple_pay=(183.92, 185.20), break2=(185.40, 195.52),
    claude=(219.18, 219.88), yes2=(220.22, 220.66), one_more=(220.94, 222.06), usage_limit=(222.56, 223.90), again2=(223.95, 224.20), on_both_q=(224.66, 225.26),
    on_both=(225.60, 226.56), hey_santa=(227.56, 228.28), sting=(228.40, 229.20), ho1=(229.24, 229.60), ho2=(229.68, 230.04), ho3=(230.12, 230.50))

# ------------------------------------------------------------------ fonts for small secondary text (display text is always piped or chenille)
def mono(size, bold=False): return P.font("JBMono-700.ttf" if bold else "JBMono-400.ttf", size)
def hand(size): return P.font("Caveat-Medium.ttf", size)
def text_c(d, cx, cy, s, f, fill):
    """text centred on (cx, cy) by its real ink box; returns the ink box."""
    bb = d.textbbox((0, 0), s, font=f); x = cx - (bb[0] + bb[2]) / 2; y = cy - (bb[1] + bb[3]) / 2; d.text((x, y), s, font=f, fill=fill); return (x + bb[0], y + bb[1], x + bb[2], y + bb[3])
def typed(s, t, t0, t1):
    """s typed on between t0 and t1 (characters appear evenly)."""
    return s[: int(len(s) * prog(t, t0, t1 - t0) + 1e-6)] if t < t1 else s

# ------------------------------------------------------------------ sprites
class Sprite:
    """a piped word: .img (RGBA), .ink (x0, y0, x1, y1 inside img), .order (piping order map), .base (baseline y inside img), .w/.h of the ink."""
    def __init__(self, img, ink, order=None, base=None): self.img, self.ink, self.order, self.base = img, ink, order, base; self.w = ink[2] - ink[0]; self.h = ink[3] - ink[1]
    def at(self, p=1.0): return self.img if (p is None or p >= 1 or self.order is None) else P.reveal(self.img, self.order, p * 1.06)
    def draw(self, canvas, cx, cy, p=1.0, scale=1.0, rot=0.0, alpha=1.0, anchor="ink"):
        """paste with the ink box centred on (cx, cy) (anchor="base": cx = ink centre, cy = the baseline). Returns the ink box on the canvas."""
        if p is not None and p <= 0: return None
        im = self.at(p); ix0, iy0, ix1, iy1 = self.ink; ax = (ix0 + ix1) / 2; ay = (iy0 + iy1) / 2 if anchor == "ink" else self.base
        if alpha < 1: a = np.asarray(im, np.float32).copy(); a[..., 3] *= alpha; im = Image.fromarray(a.astype(np.uint8), "RGBA")
        if abs(scale - 1) > 0.003 or abs(rot) > 0.05:
            if abs(rot) > 0.05:                     # rotate about the anchor
                M = cv2.getRotationMatrix2D((ax, ay), rot, scale); cs, sn = abs(M[0, 0]), abs(M[0, 1]); nw = int(im.height * sn + im.width * cs) + 2; nh = int(im.height * cs + im.width * sn) + 2
                M[0, 2] += nw / 2 - ax; M[1, 2] += nh / 2 - ay; arr = cv2.warpAffine(np.asarray(im), M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
                im = Image.fromarray(arr, "RGBA"); x, y = cx - nw / 2, cy - nh / 2
            else:
                im = im.resize((max(2, int(round(im.width * scale))), max(2, int(round(im.height * scale)))), Image.BILINEAR); x, y = cx - ax * scale, cy - ay * scale
        else: x, y = cx - ax, cy - ay
        P.paste(canvas, im, int(round(x)), int(round(y)))
        return (cx - (ax - ix0) * scale, cy - (ay - iy0) * scale, cx + (ix1 - ax) * scale, cy + (iy1 - ay) * scale)

def word(text, xh=90, seed=0, on_light=True, colors=None, **kw):
    """cached piped word with its piping order. colors: list of palette names or rgb, one per letter (cycled)."""
    img, ink, order = P.cached(P.piped, text, xh, seed=seed, on_light=on_light, colors=tuple(colors) if colors else None, order=True, **kw)
    base = P.baseline_of(text, xh, seed, thick=kw.get("thick", 0.105), jitter=kw.get("jitter", 1.0), track=kw.get("track", 0.16), wonk=kw.get("wonk"))
    return Sprite(img, ink, order, base)
def fit_word(text, max_w, xh, **kw):
    """word() with the x-height reduced until the ink fits max_w."""
    while True:
        s = word(text, xh, **kw)
        if s.w <= max_w or xh < 24: return s, xh
        xh = int(xh * min(0.97, max_w / s.w))
def chen(text, h=220, seed=0, colors=("orange", "yellow", "green", "blue", "lilac", "red")):
    img, ink = P.cached(P.chenille, text, h=h, seed=seed, colors=tuple(colors)); return Sprite(img, ink, None, ink[3])
def flake_sprite(size, color, seed=0): return P.cached(P.flake, size, tuple(color), seed=seed)

def line_of(words, cx, cy, gap, anchor="base"):
    """centres for a row of Sprites laid out as ONE line centred on cx: -> [(cx_i, cy)], total box. Draw each with anchor='base' so they share the baseline."""
    tot = sum(s.w for s in words) + gap * (len(words) - 1); x = cx - tot / 2; out = []
    for s in words: out.append((x + s.w / 2, cy)); x += s.w + gap
    return out, (cx - tot / 2, cx + tot / 2)

# ------------------------------------------------------------------ grounds
_G = {}
def _backdrop_v2(kind, seed=0): return P.backdrop(kind, seed=seed)          # v2: ivory a touch lower (no clipped whites)
def ground(kind="ivory", seed=1):
    """a fresh copy of the backdrop: 'ivory' for the loud lettering numbers, 'night' for the quiet and outdoor scenes."""
    k = (kind, seed)
    if k not in _G: _G[k] = P.cached(_backdrop_v2, kind, seed=seed)
    return _G[k].copy()
def static_flakes(canvas, boxes_to_avoid, n=10, seed=5, colors=("red", "green", "blue", "lilac"), sizes=(20, 36), region=None):
    """small coloured asterisk flakes scattered off everything in boxes_to_avoid (ivory scenes). Deterministic for a given seed."""
    placed = []
    for j in range(n): placed += P.flakes(canvas, n=1, seed=seed + j * 3, avoid=list(boxes_to_avoid) + placed, color=P.PAL[colors[j % len(colors)]], sizes=sizes, region=region or (50, 40, W - 50, H - 50), margin=24)
    return placed

# ------------------------------------------------------------------ snow (pure functions of t)
_SL = {}
def snow_loop_frame(t, seed, size):
    """r2 (her "the snow could be fluffier throughout the film"): set3d's falling-snow loop (build/cast_v2/snow_loop: 72 RGBA frames, 24 fps, seamless:
    round soft flakes in three depths and a few big bokeh discs). Each scene starts at its own phase (seed); odd seeds are mirrored. -> float RGBA or None."""
    d = os.path.join(CAST, "snow_loop")
    if not os.path.isdir(d) or os.environ.get("JJ_SNOWLOOP", "1") == "0": return None
    k = (int(math.floor(t * 24)) + seed * 17) % 72; key = (k, seed % 2, size)
    if key not in _SL:
        if len(_SL) > 6: _SL.clear()
        im = Image.open(os.path.join(d, f"snow_{k:03d}.png")).convert("RGBA")
        if seed % 2: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if im.size != size: im = im.resize(size, Image.BILINEAR)
        _SL[key] = np.asarray(im, np.float32) / 255
    return _SL[key]
def snow(img, t, n=70, seed=0, strength=0.85, speed=1.0, big=True, fluffy=False):
    """falling snow over a night scene: soft flakes at three depths. img: PIL RGB (returned as a new image).
    fluffy=True (r2, the exterior plates): set3d's snow loop instead, when it is there."""
    if fluffy:
        fr = snow_loop_frame(t, seed, img.size)
        if fr is not None:
            a = np.asarray(img.convert("RGB"), np.float32); al = fr[..., 3:4] * min(1.0, strength / 0.85)
            return Image.fromarray(np.clip(a * (1 - al) + fr[..., :3] * 255 * al, 0, 255).astype(np.uint8), "RGB")
    a = np.asarray(img.convert("RGB"), np.float32); h, w = a.shape[:2]; ov = np.zeros((h, w), np.float32); far = np.zeros((h, w), np.float32)
    for i in range(n):
        r_ = random.Random(seed * 977 + i); x0 = r_.uniform(0, w); y0 = r_.uniform(0, h + 120); z = r_.random(); sp = (40 + 130 * z) * speed; rad = 1.6 + 6.5 * z * z; al = 0.22 + 0.5 * z; ph = r_.uniform(0, 6.28)
        y = (y0 + sp * t) % (h + 120) - 60; x = (x0 + (14 + 22 * z) * math.sin(t * (0.5 + 0.6 * z) + ph)) % w
        cv2.circle(far if z < 0.45 else ov, (int(x), int(y)), max(1, int(rad)), al, -1, cv2.LINE_AA)
    if big:
        for i in range(max(3, n // 12)):                       # a few big out-of-focus flakes close to the lens
            r_ = random.Random(seed * 31 + 500 + i); x0 = r_.uniform(0, w); y0 = r_.uniform(0, h + 300); sp = 260 * speed * r_.uniform(0.8, 1.2); ph = r_.uniform(0, 6.28)
            y = (y0 + sp * t) % (h + 300) - 150; x = (x0 + 40 * math.sin(t * 0.7 + ph)) % w; one = np.zeros((h, w), np.float32); cv2.circle(one, (int(x), int(y)), int(r_.uniform(16, 30)), 0.16, -1, cv2.LINE_AA); ov = np.maximum(ov, cv2.GaussianBlur(one, (0, 0), 7))
    ov = cv2.GaussianBlur(ov, (0, 0), 1.6) + cv2.GaussianBlur(far, (0, 0), 0.8) * 0.8
    a = a + (np.array([244, 248, 255], np.float32)[None, None] - a) * np.clip(ov * strength, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
def flakefall(canvas, t, n=9, seed=0, colors=("red", "green", "blue", "lilac"), sizes=(18, 34), speed=1.0, avoid=()):
    """a few small coloured asterisk flakes drifting down an ivory scene, turning slowly. Skips any that would touch a box in avoid."""
    w, h = canvas.size
    for i in range(n):
        r_ = random.Random(seed * 613 + i); s = r_.uniform(*sizes); x0 = r_.uniform(40, w - 40); y0 = r_.uniform(0, h + 160); sp = r_.uniform(34, 70) * speed; ph = r_.uniform(0, 6.28)
        y = (y0 + sp * t) % (h + 160) - 80; x = x0 + 18 * math.sin(t * 0.6 + ph); b = (x - s, y - s, x + s, y + s)
        if any(b[0] < a[2] + 14 and b[2] > a[0] - 14 and b[1] < a[3] + 14 and b[3] > a[1] - 14 for a in avoid): continue
        f = flake_sprite(round(s), P.PAL[colors[i % len(colors)]], seed=i).rotate((t * r_.uniform(8, 20) + ph * 57) % 360, resample=Image.BICUBIC)
        P.paste(canvas, f, int(x - f.width / 2), int(y - f.height / 2))

# ------------------------------------------------------------------ camera
def cam(img, t, t0=0.0, hits=(), push=0.006, sway=0.3, base=1.012, kick=0.013, cx=W / 2, cy=H / 2, border=cv2.BORDER_REFLECT):
    """the loud scenes' camera: a slow push from t0, a small zoom pulse on every hit, a slight sway. Returns a PIL RGB 1920x1080."""
    a = np.asarray(img.convert("RGB")); z = base + push * (t - t0) + pulse(t, hits, 9, kick); ang = sway * math.sin(2 * math.pi * (t - t0) / 2.13)
    M = cv2.getRotationMatrix2D((cx, cy + 6 * math.sin(2 * math.pi * (t - t0) / 1.065) * (1 if sway else 0)), ang, z)
    return Image.fromarray(cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border))
def drift(img, u, z0=1.0, z1=1.035, fx=0.5, fy=0.5, dx=0.0, dy=0.0):
    """life for a still plate: a slow push (never more than 4% over a shot) about (fx, fy) of the frame, plus a pan of (dx, dy) px. u: 0..1 through the shot."""
    z = lerp(z0, z1, u); a = np.asarray(img.convert("RGB")); h, w = a.shape[:2]; k = W / w; z *= k
    M = np.float32([[z, 0, (1 - z / k) * fx * W + dx * u], [0, z, (1 - z / k) * fy * H + dy * u]])
    return Image.fromarray(cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA if z < 0.8 else (cv2.INTER_LINEAR if z < 1.5 else cv2.INTER_CUBIC), borderMode=cv2.BORDER_REPLICATE))
def crop_rect(img, rect):
    """the camera looking at rect (x0, y0, x1, y1) of img, scaled to 1920x1080 (rect should be 16:9)."""
    a = np.asarray(img.convert("RGB")); x0, y0, x1, y1 = rect; M = np.float32([[W / (x1 - x0), 0, -x0 * W / (x1 - x0)], [0, H / (y1 - y0), -y0 * H / (y1 - y0)]])
    return Image.fromarray(cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC if (x1 - x0) < W else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE))
def win_rect(win, k=0.94):
    """the 16:9 rect inside a window box that the camera ends on when it goes through it."""
    cx, cy = (win[0] + win[2]) / 2, (win[1] + win[3]) / 2; w = min((win[2] - win[0]) * k, (win[3] - win[1]) * k * 16 / 9); return (cx - w / 2, cy - w * 9 / 32, cx + w / 2, cy + w * 9 / 32)
def through_window(bg, win, inner, u, fill=None, k=0.94, reveal=0.22, start=None):
    """u 0..1: the camera flies from the whole of bg (the building, 1920x1080; or from the 16:9 rect `start`) through the window box `win`
    into `inner` (the scene's own frame, 1920x1080). The scene fades up inside the window over the first `reveal` of the move (so at u=0
    the building is untouched, number and all), then the move is one continuous push that ends exactly on `inner`. Use 1-u to come back out."""
    inner = inner.convert("RGB")
    if fill is None:                                       # the colour round the scene inside the window: the median of the scene's own border
        a_ = np.asarray(inner); edge = np.concatenate([a_[:8].reshape(-1, 3), a_[-8:].reshape(-1, 3), a_[:, :8].reshape(-1, 3), a_[:, -8:].reshape(-1, 3)]); fill = tuple(int(v) for v in np.median(edge, axis=0))
    R0 = start or (0, 0, W, H); R1 = win_rect(win, k); e = ease(u); s0 = W / (R0[2] - R0[0]); s1 = W / (R1[2] - R1[0])
    s = math.exp(lerp(math.log(s0), math.log(s1), e)); rw = W / s; rh = H / s
    f = 0 if s <= s0 else (1 / s0 - 1 / s) / (1 / s0 - 1 / s1); x0 = lerp(R0[0], R1[0], f); y0 = lerp(R0[1], R1[1], f); rect = (x0, y0, x0 + rw, y0 + rh)
    out = crop_rect(bg, rect); a = clamp(u / max(reveal, 1e-6))
    if a <= 0: return out
    lay = out.copy() if a < 1 else out; d = ImageDraw.Draw(lay)
    def mp(x, y): return ((x - x0) * s, (y - y0) * s)
    wx0, wy0 = mp(win[0], win[1]); wx1, wy1 = mp(win[2], win[3]); d.rectangle((wx0, wy0, wx1, wy1), fill=fill)
    ix0, iy0 = mp(R1[0], R1[1]); ix1, iy1 = mp(R1[2], R1[3]); iw, ih = max(2, int(round(ix1 - ix0))), max(2, int(round(iy1 - iy0)))
    lay.paste(inner.resize((iw, ih), Image.LANCZOS if iw < W else Image.BILINEAR), (int(round(ix0)), int(round(iy0))))
    return lay if a >= 1 else Image.blend(out, lay, a)
def enter(t, t0, window_no, inner, dur=0.40, u0=None):
    """The standard entrance of a loud scene. For t0 <= t < t0+dur: the camera, already close on the advent windows of the building,
    goes through window `window_no` (1..12) into `inner` (the scene's own frame at t0+dur, so the first word / bar line lands as the ivory
    fills the frame). Returns the frame, or None once t >= t0+dur (then the scene draws itself)."""
    if t >= t0 + dur: return None
    bld, wins = building(title=False); u = prog(t, t0, dur); u0 = ENTER_U0 if u0 is None else u0
    return snow(through_window(bld, wins[window_no - 1], inner, lerp(u0, 1.0, u ** 0.8), start=framing("cal")), t, n=80, seed=1, strength=0.85 * (1 - u))

# ------------------------------------------------------------------ cast plates
def plate(name):
    """build/cast_v1/<name>.png if the cast session has delivered it, else None. (Read build/cast_v1/MANIFEST.md for its boxes.)"""
    f = os.path.join(CAST, name if name.endswith(".png") else name + ".png")
    if not os.path.exists(f): return None
    if f not in _G: _G[f] = Image.open(f); _G[f].load()
    return _G[f]
def grey_card(name, note=""):
    """the stand-in for a cast plate that has not landed: a grey card that says CAST PLATE: <name>. Listed in the report."""
    k = ("grey", name, note)
    if k not in _G:
        im = Image.new("RGB", (W, H), (126, 130, 138)); d = ImageDraw.Draw(im); d.rectangle((40, 40, W - 40, H - 40), outline=(92, 96, 104), width=4)
        text_c(d, W / 2, H / 2 - 30, "CAST PLATE: " + name, mono(64, True), (246, 246, 248))
        if note: text_c(d, W / 2, H / 2 + 60, note, mono(36), (226, 228, 232))
        _G[k] = im
    return _G[k].copy()
def plate_or_card(name, standin=None, note=""):
    """-> (image RGB 1920x1080, is_real). standin: a path to use until the plate lands (e.g. build/hero_v4/outro_wide.png); still counts as not real."""
    p = plate(name)
    if p is not None: return p.convert("RGB").resize((W, H), Image.LANCZOS) if p.size != (W, H) else p.convert("RGB"), True
    if standin and os.path.exists(standin):
        if standin not in _G: _G[standin] = Image.open(standin).convert("RGB").resize((W, H), Image.LANCZOS)
        return _G[standin].copy(), False
    return grey_card(name, note), False

# ------------------------------------------------------------------ the building (the exterior "world")
# The cast session's plate (build/cast_v1/building_lit_4k.png, the Rate Limited building with the SHIP IT! roof sign) is the world: its own
# 3840x2160 pixels, with the twelve window numbers piped on in 2D. Scenes look at it through 16:9 framings (framing("wide" | "cal" | "street"))
# with crop_rect / through_window, so a push-in stays sharp. film_v5/building_plate.json (written by building_plate.py) holds the window boxes;
# without it the look round's 2D building (film_v5/building.py, 1920x1080) stands in and every framing is the whole picture.
NUMC = ["red", "green", "blue", (150, 116, 222)]
_CFG = {}
def _plate_cfg():
    if "c" not in _CFG:
        f = os.environ.get("JJ_PLATECFG") or os.path.join(HERE, "building_plate.json"); _CFG["c"] = json.load(open(f)) if os.path.exists(f) else None
    return _CFG["c"]
def bu():
    """world pixels per design pixel (2.0 on the 4K plate, 1.0 on the stand-in): scale sprite sizes drawn INTO the world by this."""
    cfg = _plate_cfg(); return cfg["size"][0] / W if cfg else 1.0
def framing(name="cal"):
    """a 16:9 rect of the world: 'wide' (whole street and sky), 'cal' (roof sign + the twelve windows, numbers at reading size), 'street' (windows to the door)."""
    cfg = _plate_cfg(); return tuple(cfg["framings"][name]) if cfg else (0, 0, W, H)
def geom():
    """where things are in the world: door (x, ground y), ground_y, roof_y, facade (x0, x1), unit (= bu())."""
    cfg = _plate_cfg()
    if cfg: return dict(door=tuple(cfg["door"]), ground_y=cfg["ground_y"], roof_y=cfg["roof_y"], facade=tuple(cfg["facade"]), unit=bu(), size=tuple(cfg["size"]))
    import building as B; return dict(door=(960, B.GY), ground_y=B.GY, roof_y=B.RY, facade=(B.BX0, B.BX1), unit=1.0, size=(W, H))
def title_spec():
    """(x-height, seed, centre y) of 'jingle jingle ship it' in the world's sky."""
    cfg = _plate_cfg()
    if cfg: return cfg.get("title_xh", 150), 3, cfg.get("title_cy", 372)
    import building as B; return B.TITLE_XH, B.TITLE_SEED, B.TITLE_CY
def title_sprite(): xh, seed, cy = title_spec(); return word("jingle jingle ship it", xh, seed=seed, on_light=False)
def building(title=False, numbers=True):
    """-> (the world as PIL RGB, [12 window boxes in world px]). title: 'jingle jingle ship it' piped in the sky; numbers: 1..12 piped on the glass.
    On the plate the world is 3840x2160: look at it with crop_rect(world, framing(...)) / through_window(world, win, inner, u, start=framing(...))."""
    cfg = _plate_cfg(); k = ("bld", title, numbers, bool(cfg))
    if cfg:
        wins = [tuple(w) for w in cfg["windows"]]
        if k not in _G:
            f = os.path.join(P.CACHE, f"world_{int(title)}{int(numbers)}_{P.GLYPHVER}_{P.WONK}_{int(os.path.getmtime(os.path.join(CAST, cfg['file'])))}_signs{int(os.path.getmtime(os.path.join(HERE, 'signs.py')))}{os.environ.get('JJ_SIGNS', '1')}_{__import__('hashlib').md5(CAST.encode()).hexdigest()[:6]}.png")
            if not os.path.exists(f):
                import signs; im = Image.open(os.path.join(CAST, cfg["file"])).convert("RGB")
                if os.environ.get("JJ_SIGNS", "1") != "0": im = signs.crisp(im)          # final: the signs crisp (FILM_QA_FIXES 8); r2: JJ_SIGNS=0 when the plate's own signs are already right
                if numbers:
                    probe = P.piped("8", xh=40, seed=1, on_light=True)[1]; xh0 = 40 * cfg.get("number_h", 50) / (probe[3] - probe[1])
                    for i, wb in enumerate(wins):
                        s_ = str(i + 1); r, cc = divmod(i, 4); cols = [NUMC[(cc + r + j * 2) % 4] for j in range(len(s_))]; xh = xh0; maxw = (wb[2] - wb[0]) * 0.86
                        while True:
                            img, ink = P.piped(s_, xh, seed=40 + i, on_light=True, colors=cols, jitter=0.6, shadow=0.42, thick=0.13)
                            if ink[2] - ink[0] <= maxw or xh < 10: break
                            xh *= 0.94
                        P.put(im, img, ink, (wb[0] + wb[2]) / 2, (wb[1] + wb[3]) / 2)
                if title: xh, seed, cy = title_spec(); title_sprite().draw(im, cfg["size"][0] / 2, cy)
                os.makedirs(P.CACHE, exist_ok=True); tmp = f + f".{os.getpid()}.png"; im.save(tmp, compress_level=1); os.replace(tmp, f)
            _G[k] = Image.open(f).convert("RGB")
        return _G[k].copy(), wins
    import building as B
    f = os.path.join(P.CACHE, f"building_{int(title)}{int(numbers)}_{P.GLYPHVER}_{P.WONK}.png")
    if k not in _G:
        if not os.path.exists(f):
            os.makedirs(P.CACHE, exist_ok=True); im = B.letter(os.path.join(B.WORK, "base.png"), title=title, numbers=numbers, save=False); tmp = f + f".{os.getpid()}.png"; im.save(tmp); os.replace(tmp, f)
        _G[k] = Image.open(f).convert("RGB")
    return _G[k].copy(), [B.win_box(i) for i in range(12)]
ENTER_U0 = 0.34          # where on the way from the 'cal' framing to the window a loud scene's entrance starts (break_shot ends there)

# ------------------------------------------------------------------ checks log (measured centring etc. -> build/cut5/checks/<scene>.txt)
def check(label, box, cont, axis="x", tol=2.0): return P.check(label, box, cont, axis, tol)
def save_checks(scene):
    os.makedirs(os.path.join(CUT, "checks"), exist_ok=True)
    with open(os.path.join(CUT, "checks", scene + ".txt"), "w") as f: f.write("\n".join(P.CHECKS) + "\n")
    P.CHECKS.clear()
