"""The film's lettering + component system for the piped look (look_v5).
Piped lettering = strokes along a centreline, round nozzle, shaded bead (dome, small highlight, contact shadow).
  img, ink = piped("to: me", xh=90, seed=1)      box = put(canvas, img, ink, cx, cy)      check(label, box, container)
Also: chenille(), flake(), flakes(), candy_bar(), gift_tag(), rope(), backdrop(), sugar_snow(), string_lights(), shadow_under().
"""
import os, math, random
import numpy as np, cv2
from scipy.spatial import cKDTree as _KD
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "build", os.environ.get("JJ_OUT", "look_v6")); STUDIO = os.path.dirname(os.path.dirname(ROOT)); FONTS = os.path.join(STUDIO, "assets", "fonts")
W, H = 1920, 1080
PAL = dict(red=(210, 36, 44), green=(28, 110, 64), lilac=(192, 168, 234), blue=(82, 124, 224), white=(249, 246, 240), orange=(240, 126, 36), yellow=(246, 198, 54))
SS = 2
LIGHT = np.array([-0.50, -0.62, 0.60]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF = HALF / np.linalg.norm(HALF)

def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name) if not os.path.isabs(name) else name, int(size))

# ------------------------------------------------------------------ glyphs: strokes in x-height units (baseline y=0, x-height y=1, y up)
def A(cx, cy, rx, ry, a0, a1, step=22.5):
    n = max(2, int(abs(a1 - a0) / step) + 1)
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
def _flat(parts):
    out = []
    for p in parts:
        if isinstance(p, list): out += p
        else: out.append(p)
    res = [out[0]]
    for q in out[1:]:
        if abs(q[0] - res[-1][0]) + abs(q[1] - res[-1][1]) > 1e-4: res.append(q)
    return res
def S(*parts): return ("s", _flat(parts))
def Pl(*pts): return ("p", list(pts))
def D(x, y): return ("d", [(x, y)])
G = {}
def g(ch, w, *strokes): G[ch] = (w, strokes)
g("a", 1.06, S(A(.42, .5, .40, .5, 40, 330), (.84, .6), (.84, .98), (.84, .55), (.84, .14), (.91, .03), (1.0, .07)))
g("b", .98, S((.1, 1.9), (.1, 1.2), (.1, .5), (.1, .04), (.1, .45), A(.48, .5, .38, .5, 180, -150)))
g("c", .9, S(A(.45, .5, .41, .5, 48, 318)))
g("d", 1.06, S(A(.42, .5, .40, .5, 40, 330), (.84, .7), (.84, 1.3), (.84, 1.9), (.84, 1.2), (.84, .5), (.84, .14), (.91, .03), (1.0, .07)))
g("e", .95, S((.1, .44), (.48, .5), (.8, .66), A(.45, .5, .40, .5, 62, 318)))
g("f", .78, S(A(.56, 1.52, .3, .36, 25, 180), (.26, 1.0), (.26, .5), (.26, 0.0)), S((.02, 1.0), (.3, 1.0), (.62, 1.0)))
g("g", 1.04, S(A(.42, .5, .40, .5, 40, 330), (.84, .6), (.84, .98), (.84, .4), (.84, -.2), A(.47, -.42, .37, .4, 0, -165)))
g("h", 1.0, S((.1, 1.9), (.1, 1.2), (.1, .5), (.1, 0.0), (.1, .5), A(.46, .58, .36, .42, 165, 0), (.82, .3), (.82, 0.0)))
g("i", .42, S((.16, 1.0), (.16, .5), (.16, 0.0)), D(.16, 1.48))
g("j", .62, S((.42, 1.0), (.42, .3), (.42, -.4), A(.14, -.42, .28, .38, 0, -150)), D(.42, 1.48))
g("k", .95, S((.1, 1.9), (.1, 1.2), (.1, .5), (.1, 0.0)), S((.76, 1.0), (.42, .66), (.16, .45), (.44, .3), (.8, 0.0)))
g("l", .46, S((.16, 1.9), (.16, 1.2), (.16, .5), (.16, .14), (.23, .03), (.34, .06)))
g("m", 1.42, S((.1, 1.0), (.1, .5), (.1, 0.0), (.1, .5), A(.38, .62, .28, .38, 165, 0), (.66, .3), (.66, 0.0), (.66, .5), A(.94, .62, .28, .38, 165, 0), (1.22, .3), (1.22, 0.0)))
g("n", 1.0, S((.1, 1.0), (.1, .5), (.1, 0.0), (.1, .5), A(.46, .58, .36, .42, 165, 0), (.82, .3), (.82, 0.0)))
g("o", 1.0, S(A(.47, .5, .42, .5, 62, 442)))
g("p", .98, S((.1, 1.0), (.1, .3), (.1, -.4), (.1, -.85), (.1, -.2), (.1, .45), A(.48, .5, .38, .5, 180, -150)))
g("q", 1.0, S(A(.42, .5, .40, .5, 40, 330), (.84, .6), (.84, .98), (.84, .3), (.84, -.3), (.84, -.85)))
g("r", .86, S((.1, 1.0), (.1, .5), (.1, 0.0), (.1, .5), A(.45, .56, .35, .44, 165, 35)))
g("s", .84, S(A(.42, .75, .31, .25, 35, 270, 30), A(.42, .25, .33, .25, 90, -145, 30)))
g("t", .8, S((.3, 1.62), (.3, 1.0), (.3, .4), A(.52, .24, .22, .22, 180, 290)), S((.02, 1.0), (.34, 1.0), (.66, 1.0)))
g("u", 1.06, S((.1, 1.0), (.1, .6), A(.45, .4, .35, .4, 180, 360), (.8, .7), (.8, 1.0), (.8, .6), (.8, .14), (.87, .03), (.97, .07)))
g("v", .86, Pl((.06, 1.0), (.43, 0.0), (.8, 1.0)))
g("w", 1.24, Pl((.06, 1.0), (.33, 0.0), (.61, .85), (.89, 0.0), (1.16, 1.0)))
g("x", .86, Pl((.08, 1.0), (.78, 0.0)), Pl((.78, 1.0), (.08, 0.0)))
g("y", .9, Pl((.08, 1.0), (.46, .05)), S((.84, 1.0), (.6, .4), (.4, -.2), (.22, -.8)))
g("z", .9, Pl((.08, 1.0), (.8, 1.0), (.08, 0.0), (.82, 0.0)))
g("0", 1.04, S(A(.5, .85, .42, .85, 80, 445)))
g("1", .72, Pl((.12, 1.28), (.46, 1.7), (.46, 0.0)))
g("2", 1.0, S(A(.48, 1.25, .4, .45, 165, -45), (.42, .6), (.08, .02)), Pl((.08, 0.0), (.9, 0.0)))
g("3", .98, S(A(.44, 1.28, .36, .42, 150, -90, 30)), S(A(.44, .44, .42, .44, 90, -150, 30)))
g("4", 1.06, Pl((.66, 1.7), (.06, .55), (1.0, .55)), Pl((.72, 1.15), (.72, 0.0)))
g("5", 1.0, Pl((.84, 1.7), (.24, 1.7), (.18, .95)), S(A(.44, .52, .42, .52, 128, -150, 30)))
g("6", 1.0, S((.76, 1.68), (.4, 1.3), (.14, .75), A(.48, .5, .38, .5, 190, 560, 30)))
g("7", .96, Pl((.08, 1.7), (.88, 1.7), (.36, 0.0)))
g("8", 1.0, S(A(.48, 1.28, .32, .42, -90, 270, 30), A(.48, .43, .4, .43, 90, -270, 30)))
g("9", 1.0, S(A(.46, 1.2, .38, .5, 10, 370, 30), (.8, .8), (.62, .3), (.34, 0.0)))
g(",", .46, S((.2, .14), (.22, -.02), (.1, -.3)))
g(".", .44, D(.17, .07))
g("!", .46, S((.18, 1.85), (.18, 1.2), (.18, .55)), D(.18, .07))
g(":", .44, D(.17, .8), D(.17, .07))
g("?", .86, S(A(.4, 1.42, .32, .4, 160, -80, 30), (.4, .8), (.4, .52)), D(.4, .07))
g("'", .36, S((.2, 1.9), (.17, 1.65), (.12, 1.42)))
g("-", .72, S((.08, .52), (.36, .52), (.62, .52)))
g("/", .82, Pl((.72, 1.8), (.06, -.1)))
g("%", 1.3, S(A(.26, 1.3, .2, .32, 90, 455, 45)), Pl((1.0, 1.7), (.24, 0.0)), S(A(.98, .38, .2, .32, 90, 455, 45)))
g("…", 1.36, D(.17, .07), D(.62, .07), D(1.07, .07))
g("(", .56, S(A(.62, .7, .42, 1.25, 125, 235)))
g(")", .56, S(A(-.06, .7, .42, 1.25, 55, -55)))
g(" ", .55)

def _cr(pts, per=10):
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = [np.array(P[i + k - 1], float) for k in range(4)]
        for s in np.linspace(0, 1, per, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3))
    out.append(np.array(P[-2], float)); return np.array(out)
def _dense(poly, step=0.6):
    poly = np.asarray(poly, float); seg = np.diff(poly, axis=0); L = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0], np.cumsum(L)])
    n = max(2, int(cum[-1] / step) + 1); s = np.linspace(0, cum[-1], n)
    return np.stack([np.interp(s, cum, poly[:, 0]), np.interp(s, cum, poly[:, 1])], 1), float(cum[-1])

# ------------------------------------------------------------------ the bead
def _bead(strokes, r, color, extra=0.0, stripe=None):
    """strokes: [(kind, ndarray Nx2 px)] ; returns premult rgb, alpha, shadow alpha, (ox, oy). stripe=(period_px, color2) for twine/candy."""
    allp = np.concatenate([p for _, p in strokes]); pad = int(r * 1.5 + 4 + extra)
    ox, oy = int(math.floor(allp[:, 0].min())) - pad, int(math.floor(allp[:, 1].min())) - pad
    w, h = int(math.ceil(allp[:, 0].max())) + pad - ox, int(math.ceil(allp[:, 1].max())) + pad - oy
    mask = np.zeros((h, w), np.uint8); dots = np.zeros((h, w), np.uint8); run = 0.0; LP = []; CP = []; nd = 0
    for kind, p in strokes:
        q = p - np.array([ox, oy])
        if kind == "d": cv2.circle(dots, (int(round(q[0, 0])), int(round(q[0, 1]))), max(1, int(round(r * 0.32))), 255, -1, cv2.LINE_8); nd += 1
        else:
            cv2.polylines(mask, [np.round(q * 16).astype(np.int32)], False, 255, 1, cv2.LINE_8, 4); LP.append(q)
            seg = np.hypot(*np.diff(q, axis=0).T); cum = run + np.concatenate([[0], np.cumsum(seg)]); run = float(cum[-1]); CP.append(cum)
    d = np.full((h, w), 1e6, np.float32); pm = np.zeros((h, w), np.float32)
    if LP:                                             # exact distance to the centreline (no raster staircase, so the bead is smooth)
        coarse = cv2.distanceTransform(255 - mask, cv2.DIST_L2, 5); ys, xs = np.where(coarse < r + 4); allq = np.concatenate(LP)
        dist, idx = _KD(allq).query(np.stack([xs, ys], 1).astype(np.float64)); d[ys, xs] = dist
        if stripe is not None: pm[ys, xs] = np.concatenate(CP)[idx]
    if nd: d = np.minimum(d, cv2.distanceTransform(255 - dots, cv2.DIST_L2, cv2.DIST_MASK_PRECISE))
    u = np.clip(d / r, 0, 1); hh = np.sqrt(1 - u * u); alpha = np.clip((r - d) / 1.3 + 0.5, 0, 1).astype(np.float32)
    z = cv2.GaussianBlur((r * 0.95 * hh).astype(np.float32), (0, 0), max(1.0, r * 0.10))
    zy, zx = np.gradient(z); nrm = np.sqrt(zx * zx + zy * zy + 1); nx, ny, nz = -zx / nrm, -zy / nrm, 1 / nrm
    diff = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
    sp = np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1); spec = 0.85 * sp ** 70 + 0.10 * sp ** 10
    base = np.zeros((h, w, 3), np.float32) + np.array(color, np.float32) / 255
    if stripe is not None:
        per, c2 = stripe; yy, xx = np.mgrid[0:h, 0:w]; ph = ((pm + 0.9 * (xx + yy) * 0) / per) % 1.0
        base = np.where((ph < 0.5)[..., None], base, np.array(c2, np.float32) / 255)
    lum = float(np.dot(np.array(color) / 255, [0.3, 0.59, 0.11])); amb = 0.56 + 0.24 * lum
    shade = amb + (1.10 - amb) * diff ** 0.9; shade *= 0.86 + 0.14 * np.clip(hh * 1.6, 0, 1)
    rgb = np.clip(base * shade[..., None] + spec[..., None], 0, 1)
    sig = max(1.0, r * 0.55); sh = cv2.GaussianBlur(alpha, (0, 0), sig)
    M = np.float32([[1, 0, r * 0.22], [0, 1, r * 0.36]]); sh = cv2.warpAffine(sh, M, (w, h))
    return rgb * alpha[..., None], alpha, sh, (ox, oy)

def _over(RGB, AL, rgb, al, ox, oy):
    h, w = al.shape; H_, W_ = AL.shape; x0, y0 = max(0, ox), max(0, oy); x1, y1 = min(W_, ox + w), min(H_, oy + h)
    if x1 <= x0 or y1 <= y0: return
    s = (slice(y0 - oy, y1 - oy), slice(x0 - ox, x1 - ox)); dsl = (slice(y0, y1), slice(x0, x1)); a = al[s]
    RGB[dsl] = rgb[s] + RGB[dsl] * (1 - a[..., None]); AL[dsl] = a + AL[dsl] * (1 - a)

def _finish(RGB, AL):
    h, w = AL.shape; RGB = cv2.resize(RGB, (w // SS, h // SS), interpolation=cv2.INTER_AREA); AL = cv2.resize(AL, (w // SS, h // SS), interpolation=cv2.INTER_AREA)
    st = np.where(AL[..., None] > 1e-4, RGB / np.maximum(AL[..., None], 1e-4), 0)
    return Image.fromarray(np.dstack([np.clip(st * 255 + 0.5, 0, 255), np.clip(AL * 255 + 0.5, 0, 255)]).astype(np.uint8), "RGBA")

def pick_colors(n, seed=0, on_light=False, colors=None):
    if colors: return [PAL[colors[i % len(colors)]] if isinstance(colors[i % len(colors)], str) else colors[i % len(colors)] for i in range(n)]
    rnd = random.Random(seed * 7919 + 13); main = ["red", "green", "lilac", "blue"] + ([] if on_light else ["white"]); out = []; last = None; prev2 = None
    for i in range(n):
        pool = [c for c in main if c != last and c != prev2]
        c = rnd.choice(["orange", "yellow"]) if (rnd.random() < 0.10 and last not in ("orange", "yellow")) else rnd.choice(pool)
        out.append(PAL[c]); prev2 = last; last = c
    return out

def layout(text, xh, seed=0, jitter=1.0, track=0.16):
    """-> list of letters: dict(ch, strokes=[(kind, pts px at SS)], len) in text-local SS px (baseline y=0, y down)."""
    rnd = random.Random(seed * 104729 + 7); u = xh * SS; x = 0.0; out = []
    for ch in text.lower():
        if ch not in G: ch = " "
        w, strokes = G[ch]
        if not strokes: x += w * u; continue
        sc = 1 + rnd.uniform(-0.05, 0.05) * jitter; rot = math.radians(rnd.uniform(-5, 5) * jitter); bob = rnd.uniform(-0.07, 0.07) * jitter * u
        ca, sa = math.cos(rot), math.sin(rot); L = []
        for kind, pts in strokes:
            p = _cr(pts) if kind == "s" else np.array(pts, float)
            px = (p[:, 0] - w / 2); py = (p[:, 1] - 0.5)
            X = x + (w / 2 + (px * ca - py * sa) * sc) * u; Y = -(0.5 + (px * sa + py * ca) * sc) * u + bob
            q = np.stack([X, Y], 1)
            if kind != "d": q, ln = _dense(q)
            else: ln = 0.3 * u
            L.append((kind, q, ln))
        out.append(dict(ch=ch, strokes=L)); x += (w * sc + track) * u
    return out

def piped(text, xh=90, seed=0, colors=None, on_light=False, progress=None, thick=0.105, jitter=1.0, shadow=None, track=0.16):
    """RGBA layer (lettering + contact shadow) and the ink bbox (x0, y0, x1, y1) inside it. progress 0..1 pipes it on in stroke order."""
    letters = layout(text, xh, seed, jitter, track); r = thick * xh * SS; cols = pick_colors(len(letters), seed, on_light, colors)
    if shadow is None: shadow = 0.30 if on_light else 0.46
    allp = np.concatenate([q for L in letters for _, q, _ in L["strokes"]]); pad = int(r * 4 + 8)
    mnx, mny = allp[:, 0].min() - pad, allp[:, 1].min() - pad; Wc = int(allp[:, 0].max() + pad - mnx); Hc = int(allp[:, 1].max() + pad - mny)
    Wc += Wc % 2; Hc += Hc % 2; RGB = np.zeros((Hc, Wc, 3), np.float32); AL = np.zeros((Hc, Wc), np.float32)
    total = sum(ln for L in letters for _, _, ln in L["strokes"]); budget = total if progress is None else max(0.0, min(1.0, progress)) * total
    ink = [1e9, 1e9, -1e9, -1e9]; scol = np.array((40, 30, 24) if on_light else (4, 8, 22), np.float32) / 255
    for L, col in zip(letters, cols):
        st = []
        for kind, q, ln in L["strokes"]:
            if budget <= 0: break
            if kind != "d" and ln > budget: q = q[: max(2, int(len(q) * budget / ln))]
            st.append((kind, q - np.array([mnx, mny]))); budget -= ln
        if not st: break
        rgb, al, sh, (ox, oy) = _bead(st, r, col, extra=r * 2.2)
        _over(RGB, AL, scol[None, None, :] * (sh * shadow)[..., None], sh * shadow, ox, oy); _over(RGB, AL, rgb, al, ox, oy)
        ys, xs = np.where(al > 0.5)
        if len(xs): ink = [min(ink[0], ox + xs.min()), min(ink[1], oy + ys.min()), max(ink[2], ox + xs.max() + 1), max(ink[3], oy + ys.max() + 1)]
    if ink[2] < 0: ink = [0, 0, 2, 2]
    return _finish(RGB, AL), tuple(int(round(v / SS)) for v in ink)

def full_ink(text, xh=90, seed=0, thick=0.105, jitter=1.0, track=0.16):
    """ink bbox of the finished word (same layer geometry as piped(...progress=x)), for placing a word that is still piping on."""
    return piped(text, xh, seed, thick=thick, jitter=jitter, track=track)[1]

def rope(pts, r=5, color=PAL["white"], color2=PAL["red"], period=None, shadow=0.35):
    """a twisted twine / piped line through pts (px). RGBA layer + offset (ox, oy) to paste at."""
    q, _ = _dense(_cr(pts) * SS); rgb, al, sh, (ox, oy) = _bead([("s", q)], r * SS, color, extra=r * SS * 2.2, stripe=(period or r * 3.2) * SS and ((period or r * 3.2) * SS, color2))
    h, w = al.shape; h += h % 2; w += w % 2; RGB = np.zeros((h, w, 3), np.float32); AL = np.zeros((h, w), np.float32)
    _over(RGB, AL, np.zeros(3, np.float32)[None, None] + (sh * shadow)[..., None] * 0.05, sh * shadow, 0, 0); _over(RGB, AL, rgb, al, 0, 0)
    return _finish(RGB, AL), (ox // SS, oy // SS)

def flake(size=40, color=PAL["white"], seed=0, arms=3):
    rnd = random.Random(seed); R = size * SS / 2; r = max(1.6, size * SS * 0.075); c = R + r * 4 + 6; st = []
    a0 = rnd.uniform(0, 60)
    for k in range(arms):
        a = math.radians(a0 + k * 180 / arms + rnd.uniform(-5, 5)); l = R * rnd.uniform(0.86, 1.0)
        st.append(("p", _dense(np.array([[c - l * math.cos(a), c - l * math.sin(a)], [c + l * math.cos(a), c + l * math.sin(a)]]))[0]))
    rgb, al, sh, (ox, oy) = _bead(st, r, color, extra=r * 2.2); n = int(2 * c); n += n % 2
    RGB = np.zeros((n, n, 3), np.float32); AL = np.zeros((n, n), np.float32)
    _over(RGB, AL, np.zeros((1, 1, 3), np.float32) + (sh * 0.3)[..., None] * 0.03, sh * 0.3, ox, oy); _over(RGB, AL, rgb, al, ox, oy)
    return _finish(RGB, AL)

def flakes(canvas, n=14, seed=0, avoid=(), color=PAL["white"], sizes=(22, 46), region=None, margin=26):
    rnd = random.Random(seed * 31 + 5); x0, y0, x1, y1 = region or (40, 40, canvas.width - 40, canvas.height - 40); placed = []; tries = 0
    while len(placed) < n and tries < 4000:
        tries += 1; s = rnd.uniform(*sizes); x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); b = (x - s, y - s, x + s, y + s)
        if any(b[0] < a[2] + margin and b[2] > a[0] - margin and b[1] < a[3] + margin and b[3] > a[1] - margin for a in list(avoid) + placed): continue
        f = flake(s, color, seed=rnd.randint(0, 9999)); paste(canvas, f, int(x - f.width / 2), int(y - f.height / 2)); placed.append(b)
    return placed

def paste(canvas, img, x, y):
    if canvas.mode == "RGBA":
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); lay.paste(img, (int(x), int(y))); canvas.alpha_composite(lay)
    else: canvas.paste(img, (int(x), int(y)), img)

def put(canvas, img, ink, cx, cy):
    x = int(round(cx - (ink[0] + ink[2]) / 2)); y = int(round(cy - (ink[1] + ink[3]) / 2)); paste(canvas, img, x, y)
    return (x + ink[0], y + ink[1], x + ink[2], y + ink[3])

def fit_piped(text, max_w, xh, **kw):
    """piped() with the x-height reduced until the ink fits max_w."""
    while True:
        img, ink = piped(text, xh, **kw)
        if ink[2] - ink[0] <= max_w or xh < 24: return img, ink, xh
        xh = int(xh * min(0.97, max_w / (ink[2] - ink[0])))

# ------------------------------------------------------------------ checks
CHECKS = []
def check(label, box, cont, axis="x", tol=2.0):
    bx, by = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; cx, cy = (cont[0] + cont[2]) / 2, (cont[1] + cont[3]) / 2
    dx = (bx - cx) / max(1, cont[2] - cont[0]) * 100; dy = (by - cy) / max(1, cont[3] - cont[1]) * 100
    inside = box[0] >= cont[0] and box[2] <= cont[2] and box[1] >= cont[1] - (1e9 if axis == "x" else 0) and box[3] <= cont[3] + (1e9 if axis == "x" else 0)
    ok = abs(dx) <= tol and (axis == "x" or abs(dy) <= tol) and inside
    line = f"{'PASS' if ok else 'FAIL'}  {label}: dx {dx:+.2f}%" + (f", dy {dy:+.2f}%" if axis == "xy" else "") + f"  (block {int(box[2]-box[0])}x{int(box[3]-box[1])} px, height = 1/{1080/max(1,box[3]-box[1]):.1f} of frame; container {int(cont[2]-cont[0])}x{int(cont[3]-cont[1])}; inside: {inside})"
    CHECKS.append(line); print(line, flush=True); return ok
def save_checks(name):
    os.makedirs(os.path.join(OUT, "checks"), exist_ok=True)
    with open(os.path.join(OUT, "checks", name + ".txt"), "w") as f: f.write("\n".join(CHECKS) + "\n")

# ------------------------------------------------------------------ backdrops, snow, lights
BACK = dict(ivory=((250, 246, 238), (239, 231, 217)), night=((22, 40, 86), (6, 12, 34)), green=((58, 92, 68), (22, 42, 32)), taupe=((178, 156, 138), (120, 100, 86)), cream=((243, 237, 225), (212, 201, 184)), red=((176, 36, 40), (104, 14, 22)))
def backdrop(kind="night", seed=0, size=(W, H), bokeh=None, centre=(0.5, 0.44)):
    w, h = size; rs = np.random.RandomState(seed + 11); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w * centre[0]) / (w * 0.72)) ** 2 + ((yy - h * centre[1]) / (h * 0.86)) ** 2); k = np.clip(d, 0, 1) ** 1.5
    c0, c1 = [np.array(c, np.float32) for c in BACK[kind]]; im = c0[None, None] * (1 - k[..., None]) + c1[None, None] * k[..., None]
    if bokeh is None: bokeh = kind == "night"
    if bokeh:
        lay = np.zeros((h, w), np.float32)
        for i in range(46):
            r = rs.uniform(14, 74); x, y = rs.uniform(0, w), rs.uniform(0, h * 0.92); a = rs.uniform(0.035, 0.13) * (1.25 if r < 30 else 1)
            one = np.zeros((h, w), np.float32); cv2.circle(one, (int(x), int(y)), int(r), 1.0, -1, cv2.LINE_AA); lay = lay + one * a * (1 - lay * 0.5)
        lay = cv2.GaussianBlur(lay, (0, 0), 3.2); im = im + (np.array([225, 236, 255], np.float32)[None, None] - im) * np.clip(lay, 0, 0.5)[..., None]
        dots = np.zeros((h, w), np.float32)
        for i in range(150):
            x, y = rs.randint(0, w), rs.randint(0, h); cv2.circle(dots, (x, y), int(rs.choice([1, 1, 2, 2, 3])), float(rs.uniform(0.25, 0.8)), -1, cv2.LINE_AA)
        dots = cv2.GaussianBlur(dots, (0, 0), 1.1); im = im + (255 - im) * dots[..., None]
    if kind == "ivory":                                   # the faintest warm paper tooth (her "clean but fun" ground)
        n1 = cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1); n2 = cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 7.0)
        fib = cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=0.7)
        tooth = 1.1 * n1 / (n1.std() + 1e-6) + 0.9 * n2 / (n2.std() + 1e-6) + 0.7 * fib / (fib.std() + 1e-6)
        im = im + 0.8 * tooth[..., None] * np.array([1.0, 1.05, 1.25], np.float32)[None, None]          # stays under luma 250 (the studio's exposure check)
    else: im += rs.normal(0, 1.6, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), "RGB")

def sugar_snow(canvas, y=900, seed=0, tint=(236, 242, 252), amp=20):
    w, h = canvas.size; rs = np.random.RandomState(seed + 3); xs = np.arange(w, dtype=np.float32)
    prof = y + amp * (np.sin(xs / 310.0 + rs.uniform(0, 6)) * 0.9 + np.sin(xs / 127.0 + rs.uniform(0, 6)) * 0.45 + np.sin(xs / 53.0 + rs.uniform(0, 6)) * 0.16)
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32); m = np.clip((yy - prof[None, :]) / 7.0, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 2.2)
    grain = rs.uniform(0, 1, (h, w)).astype(np.float32); spark = (grain > 0.985).astype(np.float32)
    edge = np.clip(1 - np.abs(yy - prof[None, :] + 6) / 16.0, 0, 1) * (grain > 0.80)          # loose grains above the drift
    m = np.clip(m + edge * 0.85, 0, 1)
    depth = np.clip((yy - prof[None, :]) / max(1, h - y), 0, 1); col = np.array(tint, np.float32)[None, None] * (1.0 - 0.20 * depth[..., None]) * (0.955 + 0.06 * grain[..., None]) + spark[..., None] * 30
    top = np.clip(1 - (yy - prof[None, :]) / 26.0, 0, 1) * (yy > prof[None, :]); col = col + top[..., None] * 10
    a = np.asarray(canvas.convert("RGB"), np.float32); out = a * (1 - m[..., None]) + np.clip(col, 0, 255) * m[..., None]
    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")
    if canvas.mode == "RGBA": res = res.convert("RGBA")
    canvas.paste(res); return prof

def glow(canvas, x, y, r, color, strength=0.6):
    w, h = canvas.size; x0, y0, x1, y1 = max(0, int(x - r * 3)), max(0, int(y - r * 3)), min(w, int(x + r * 3)), min(h, int(y + r * 3))
    if x1 <= x0 or y1 <= y0: return
    reg = np.asarray(canvas.crop((x0, y0, x1, y1)).convert("RGB"), np.float32); yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g_ = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)) * strength
    out = 255 - (255 - reg) * (1 - g_[..., None] * np.array(color, np.float32)[None, None] / 255)
    canvas.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB"), (x0, y0))

def string_lights(canvas, p0, p1, sag=40, n=14, seed=0, size=13, wire=(18, 26, 34), colors=("red", "yellow", "green", "blue", "lilac", "orange")):
    rnd = random.Random(seed + 77); d = ImageDraw.Draw(canvas); pts = []
    for i in range(81):
        t = i / 80; pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t + sag * 4 * t * (1 - t)))
    d.line(pts, fill=wire, width=3, joint="curve"); out = []
    for i in range(n):
        t = (i + 0.5) / n; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t + sag * 4 * t * (1 - t); c = PAL[colors[i % len(colors)]]
        by = y + size * 1.25; glow(canvas, x, by, size * 2.6, c, 0.55); d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((x - size * 0.34, y - 2, x + size * 0.34, y + size * 0.55), radius=2, fill=(30, 52, 40))
        d.ellipse((x - size * 0.62, by - size * 0.85, x + size * 0.62, by + size * 0.95), fill=tuple(int(v + (255 - v) * 0.30) for v in c))
        d.ellipse((x - size * 0.36, by - size * 0.55, x + size * 0.02, by - size * 0.05), fill=tuple(int(v + (255 - v) * 0.78) for v in c)); out.append((x, by))
    return out

def shadow_under(canvas, layer, x, y, blur=18, off=(0, 14), strength=0.45, color=(0, 0, 0)):
    """soft drop shadow of an RGBA layer (padded, so the blur is never cut at the layer's edge), then the layer itself."""
    pad = int(blur * 3) + 2; a = Image.new("L", (layer.width + 2 * pad, layer.height + 2 * pad), 0); a.paste(layer.split()[3], (pad, pad))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * strength)); sh = Image.new("RGBA", a.size, tuple(color) + (0,)); sh.putalpha(a)
    paste(canvas, sh, x + off[0] - pad, y + off[1] - pad); paste(canvas, layer, x, y)

# ------------------------------------------------------------------ candy-cane usage bar
def candy_bar(w=520, h=34, pct=97, stripe=None):
    s = SS; Wp, Hp = w * s, h * s; R = Hp / 2; yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
    def pill(x0, x1):
        cx = np.clip(xx, x0 + R, max(x0 + R, x1 - R)); return np.sqrt((xx - cx) ** 2 + (yy - R) ** 2)
    d = pill(0, Wp); al = np.clip((R - d) / 1.3 + 0.5, 0, 1); fw = max(Hp, Wp * pct / 100.0); dfill = pill(0, fw); fa = np.clip((R - dfill) / 1.3 + 0.5, 0, 1) if pct > 0 else np.zeros_like(al)
    u = np.clip(d / R, 0, 1); hh = np.sqrt(1 - u * u); z = cv2.GaussianBlur((R * 0.8 * hh).astype(np.float32), (0, 0), 1.2); zy, zx = np.gradient(z); nrm = np.sqrt(zx * zx + zy * zy + 1)
    nx, ny, nz = -zx / nrm, -zy / nrm, 1 / nrm; diff = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1); sp = np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1)
    per = stripe or Hp * 1.15; ph = ((xx + (yy - R) * 0.9) / per) % 1.0; sw = np.clip((np.abs(ph - 0.5) - 0.25) * per / 1.6 + 0.5, 0, 1)      # 1 = white band, 0 = red
    red = np.array(PAL["red"], np.float32) / 255; wht = np.array((250, 247, 242), np.float32) / 255
    fill = red[None, None] * (1 - sw[..., None]) + wht[None, None] * sw[..., None]; track = np.array((226, 230, 240), np.float32)[None, None] / 255 * np.ones((Hp, Wp, 1), np.float32)
    base = track * (1 - fa[..., None]) + fill * fa[..., None]; shade = 0.70 + 0.42 * diff ** 0.9
    shade = np.where(fa > 0.5, shade, 0.80 + 0.2 * diff)                                   # empty track: flatter, frosted
    rgb = np.clip(base * shade[..., None] + (0.75 * sp ** 60 + 0.08 * sp ** 8)[..., None] * (0.35 + 0.65 * fa[..., None]), 0, 1)
    return _finish((rgb * al[..., None]).astype(np.float32), al.astype(np.float32))

# ------------------------------------------------------------------ gift tag
def gift_tag(w=760, h=380, color=(247, 241, 229), seed=0, border=PAL["red"], corner=None, hole_side="left", hole_at=None):
    """A real gift tag (paper grain, clipped corners, reinforced hole, inset rule). -> (RGBA incl. no shadow, area box for text, hole centre)."""
    s = SS; Wp, Hp = w * s, h * s; rs = np.random.RandomState(seed + 5); c = (corner or h * 0.30) * s
    poly = [(c, 0), (Wp - 1, 0), (Wp - 1, Hp - 1), (c, Hp - 1), (0, Hp - 1 - c), (0, c)]
    if hole_side == "top": c = (corner or h * 0.22) * s; poly = [(c, 0), (Wp - 1 - c, 0), (Wp - 1, c), (Wp - 1, Hp - 1), (0, Hp - 1), (0, c)]
    m = Image.new("L", (Wp, Hp), 0); d = ImageDraw.Draw(m); d.polygon(poly, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(5 * s)).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(0.8 * s))       # softly rounded corners
    hd = hole_at or (h * 0.19 if hole_side == "left" else h * 0.12); hx, hy = (int(hd * s), Hp // 2) if hole_side == "left" else (Wp // 2, int(hd * s)); hr = int(min(w, h) * 0.045 * s)
    n1 = cv2.GaussianBlur(rs.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), 1.2 * s); n2 = cv2.GaussianBlur(rs.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), 9 * s)
    fib = cv2.GaussianBlur(rs.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), sigmaX=7 * s, sigmaY=0.6 * s)
    tex = 1 + 0.011 * n1 / (n1.std() + 1e-6) + 0.012 * n2 / (n2.std() + 1e-6) + 0.010 * fib / (fib.std() + 1e-6)
    yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32); lightfall = 1.03 - 0.07 * (xx / Wp * 0.5 + yy / Hp * 0.5)
    rgb = np.array(color, np.float32)[None, None] * (tex * lightfall)[..., None]
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(im)
    ins = int(min(w, h) * 0.055 * s); ci = c * 0.78
    if border:
        if hole_side == "left": ip = [(c + ins * 0.55, ins), (Wp - ins, ins), (Wp - ins, Hp - ins), (c + ins * 0.55, Hp - ins), (ins, Hp - c - ins * 0.4), (ins, c + ins * 0.4)]
        else: ip = [(c + ins * 0.4, ins), (Wp - c - ins * 0.4, ins), (Wp - ins, c + ins * 0.55), (Wp - ins, Hp - ins), (ins, Hp - ins), (ins, c + ins * 0.55)]
        d.line(ip + [ip[0]], fill=tuple(border) + (235,), width=max(2, int(2.2 * s)), joint="curve")
    ring = tuple(int(v * 0.80) for v in color)
    d.ellipse((hx - hr * 1.85, hy - hr * 1.85, hx + hr * 1.85, hy + hr * 1.85), fill=(216, 178, 108, 255), outline=(168, 130, 70, 255), width=max(1, s))
    d.ellipse((hx - hr * 1.5, hy - hr * 1.5, hx + hr * 1.5, hy + hr * 1.5), outline=(236, 206, 146, 255), width=max(1, int(1.5 * s)))
    a = np.asarray(m, np.float32) / 255; hole = np.zeros((Hp, Wp), np.float32); cv2.circle(hole, (hx, hy), hr, 1.0, -1, cv2.LINE_AA); a = a * (1 - hole)
    edge = cv2.GaussianBlur(a, (0, 0), 1.4 * s); arr = np.asarray(im, np.float32).copy(); arr[..., :3] *= (0.90 + 0.10 * np.clip(edge * 1.0, 0, 1))[..., None] ** 1.0
    arr[..., 3] = a * 255; out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS)
    if hole_side == "left": area = (int((c / s) * 0.55 + h * 0.19 + ins / s), int(ins / s * 1.6), int(w - ins / s * 1.6), int(h - ins / s * 1.6))
    else: area = (int(ins / s * 1.6), int(hd + hr / s * 2.4 + ins / s * 0.4), int(w - ins / s * 1.6), int(h - ins / s * 1.6))
    return out, area, (hx // s, hy // s)

# ------------------------------------------------------------------ chenille
CHEN_FONT = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
def chenille(text, h=260, seed=0, colors=("orange", "yellow", "green", "blue", "lilac", "red"), track=0.04):
    rs = np.random.RandomState(seed + 21); rnd = random.Random(seed + 9); s = SS; f = ImageFont.truetype(CHEN_FONT if os.path.exists(CHEN_FONT) else os.path.join(FONTS, "Anton-Regular.ttf"), int(h * s * 1.36))
    pad = int(h * s * 0.22); tiles = []; x = pad
    for i, ch in enumerate(text):
        if ch == " ": x += int(h * s * 0.36); continue
        bb = f.getbbox(ch); gw, gh = bb[2] - bb[0], bb[3] - bb[1]; m = Image.new("L", (gw + 2 * pad, gh + 2 * pad), 0); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), ch, font=f, fill=255)
        m = m.rotate(rnd.uniform(-3.5, 3.5), resample=Image.BICUBIC); a = np.asarray(m, np.float32) / 255
        nz1 = cv2.GaussianBlur(rs.normal(0, 1, a.shape).astype(np.float32), (0, 0), 1.3 * s); nz1 /= nz1.std() + 1e-6; nz2 = cv2.GaussianBlur(rs.normal(0, 1, a.shape).astype(np.float32), (0, 0), 0.55 * s); nz2 /= nz2.std() + 1e-6
        soft = cv2.GaussianBlur(a, (0, 0), 2.2 * s); al = np.clip((soft + 0.085 * nz1 + 0.05 * nz2 - 0.5) * 5.0 + 0.5, 0, 1)
        dt = cv2.distanceTransform((al > 0.5).astype(np.uint8), cv2.DIST_L2, 5); k = h * s * 0.075; z = (1 - np.exp(-dt / k)) * k * 1.5 + (0.9 * nz1 + 0.8 * nz2) * s * 0.9
        z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 0.7 * s); zy, zx = np.gradient(z); nrm = np.sqrt(zx * zx + zy * zy + 1); diff = np.clip((-zx * LIGHT[0] - zy * LIGHT[1] + LIGHT[2]) / nrm, 0, 1)
        col = np.array(PAL[colors[i % len(colors)]], np.float32) / 255; shade = 0.60 + 0.62 * diff; shade *= 0.93 + 0.07 * nz2; shade *= 0.80 + 0.20 * np.clip(dt / (k * 0.8), 0, 1)
        rgb = np.clip(col[None, None] * shade[..., None] + 0.05 * np.clip(nz2, 0, 3)[..., None], 0, 1)
        sh = cv2.GaussianBlur(al, (0, 0), h * s * 0.03); sh = cv2.warpAffine(sh, np.float32([[1, 0, h * s * 0.016], [0, 1, h * s * 0.028]]), (a.shape[1], a.shape[0]))
        tiles.append((x - pad, int(rnd.uniform(-0.03, 0.03) * h * s), rgb * al[..., None], al, sh, gw)); x += gw + int(h * s * track)
    Wc = x + pad; Hc = max(t[3].shape[0] for t in tiles) + int(h * s * 0.14); Wc += Wc % 2; Hc += Hc % 2; RGB = np.zeros((Hc, Wc, 3), np.float32); AL = np.zeros((Hc, Wc), np.float32); ink = [1e9, 1e9, -1e9, -1e9]
    for tx, ty, rgb, al, sh, gw in tiles:
        oy = int(h * s * 0.07) + ty; _over(RGB, AL, np.zeros((1, 1, 3), np.float32) + (sh * 0.34)[..., None] * 0.04, sh * 0.34, tx, oy); _over(RGB, AL, rgb, al, tx, oy)
        ys, xs = np.where(al > 0.5); ink = [min(ink[0], tx + xs.min()), min(ink[1], oy + ys.min()), max(ink[2], tx + xs.max() + 1), max(ink[3], oy + ys.max() + 1)]
    return _finish(RGB, AL), tuple(int(round(v / s)) for v in ink)

def text_centered(d, cx, y, s, f, fill):
    """PIL text centred on cx by its real ink box; returns the ink box."""
    bb = d.textbbox((0, 0), s, font=f); x = cx - (bb[0] + bb[2]) / 2; d.text((x, y), s, font=f, fill=fill); return (x + bb[0], y + bb[1], x + bb[2], y + bb[3])

def bead_layer(strokes, r, color, shadow=0.4, smooth=True):
    """strokes: [(kind, [(x, y), ...] px)] -> RGBA layer + (ox, oy) to paste at. kind 's' smooth, 'p' polyline, 'd' dot."""
    st = []
    for kind, pts in strokes:
        q = np.array(pts, float) * SS
        if kind == "s": q = _dense(_cr([tuple(v) for v in q]))[0]
        elif kind == "p": q = _dense(q)[0]
        st.append((kind, q))
    rgb, al, sh, (ox, oy) = _bead(st, r * SS, color, extra=r * SS * 2.2); h, w = al.shape; h += h % 2; w += w % 2
    RGB = np.zeros((h, w, 3), np.float32); AL = np.zeros((h, w), np.float32)
    _over(RGB, AL, np.zeros((1, 1, 3), np.float32) + (sh * shadow)[..., None] * 0.04, sh * shadow, 0, 0); _over(RGB, AL, rgb, al, 0, 0)
    return _finish(RGB, AL), (ox // SS, oy // SS)


# ====================================================================== WONK (look round 2, her note: "A little wonkier")
# One dial for the whole film: WONK = 0 (A, as it was in look_v5), 1 (B, a little wonkier: the film's setting), 2 (C, wonkier still).
# Set it with the environment variable JJ_WONK or pass wonk= to piped(). Everything below redefines _bead/layout/piped from above;
# the API is unchanged, so a different setting is a re-render, never a rebuild.
WONK = float(os.environ.get("JJ_WONK", "1"))
GLYPHVER = "w4"
GL1, GL2 = {}, {}
def g1(ch, w, *strokes): GL1[ch] = (w, strokes)
def g2(ch, w, *strokes): GL2[ch] = (w, strokes)
# --- B: loops where a hand makes loops (l, k, h, g, y, f, e), bowls that overshoot (a, d, o), bars that overshoot (t, f)
g1("l", .60, S((.00, .46), (.22, .92), (.42, 1.46), (.45, 1.80), (.32, 1.94), (.17, 1.78), (.14, 1.2), (.14, .5), (.18, .14), (.30, .03), (.46, .10)))
g1("e", .97, S((.02, .34), (.34, .44), (.70, .60), (.82, .74), A(.46, .52, .40, .5, 55, 322)))
g1("k", .98, S((.02, .5), (.2, .95), (.38, 1.48), (.40, 1.80), (.28, 1.93), (.14, 1.76), (.12, 1.2), (.12, .5), (.12, 0.0)),
   S((.14, .40), (.44, .74), (.68, .98), (.80, .84), (.64, .62), (.34, .50), (.56, .30), (.88, 0.0)))
g1("h", 1.02, S((.00, .5), (.18, .95), (.38, 1.48), (.40, 1.80), (.28, 1.93), (.13, 1.76), (.11, 1.2), (.11, .5), (.11, 0.0), (.11, .5), A(.47, .58, .36, .42, 165, 0), (.83, .3), (.83, 0.0)))
g1("g", 1.08, S(A(.42, .5, .41, .5, 30, 332), (.84, .6), (.86, 1.02), (.84, .4), (.84, -.22), (.72, -.70), (.42, -.86), (.16, -.66), (.30, -.34), (.66, -.12), (1.04, .08)))
g1("y", 1.0, S((.06, 1.0), (.10, .52), (.28, .13), (.54, .14), (.76, .55), (.83, 1.04), (.82, .4), (.80, -.24), (.66, -.72), (.38, -.86), (.14, -.64), (.30, -.32), (.66, -.10), (1.0, .10)))
g1("f", .82, S((.74, 1.50), (.62, 1.84), (.42, 1.90), (.28, 1.62), (.27, 1.0), (.27, .5), (.27, 0.0)), S((-.04, .96), (.3, 1.03), (.72, 1.0)))
g1("a", 1.08, S(A(.42, .5, .41, .5, 22, 334), (.84, .6), (.86, 1.06), (.84, .55), (.84, .14), (.91, .03), (1.02, .08)))
g1("d", 1.08, S(A(.42, .5, .41, .5, 22, 334), (.84, .7), (.84, 1.3), (.86, 1.94), (.84, 1.2), (.84, .5), (.84, .14), (.91, .03), (1.02, .08)))
g1("o", 1.0, S(A(.47, .5, .42, .5, 66, 452)))          # a clean overshoot at the top (an inner start read as a tick in "ho")
g1("t", .84, S((.30, 1.66), (.30, 1.0), (.30, .4), A(.52, .24, .22, .22, 180, 300)), S((-.04, .97), (.34, 1.03), (.74, 1.0)))
g1("i", .44, S((.16, 1.04), (.16, .5), (.16, .12), (.24, .02), (.36, .08)), D(.18, 1.5))
g1("p", 1.0, S((.1, 1.06), (.1, .3), (.1, -.4), (.1, -.88), (.1, -.2), (.1, .45), A(.48, .5, .39, .5, 180, -160)))
g1("s", .86, S((.74, .86), A(.42, .75, .31, .25, 50, 270, 30), A(.42, .25, .33, .25, 90, -150, 30)))
g1("r", .88, S((.1, 1.04), (.1, .5), (.1, 0.0), (.1, .5), A(.45, .56, .35, .44, 165, 28)))
g1("u", 1.06, S((.1, 1.04), (.1, .6), A(.45, .4, .35, .4, 180, 360), (.8, .7), (.82, 1.05), (.8, .6), (.8, .14), (.87, .03), (.99, .08)))
g1("c", .9, S((.70, .70), A(.45, .5, .41, .5, 56, 318)))
g1("b", 1.0, S((.1, 1.94), (.1, 1.2), (.1, .5), (.1, .02), (.1, .45), A(.48, .5, .39, .5, 180, -165)))
g1("!", .46, S((.20, 1.88), (.18, 1.2), (.17, .55)), D(.18, .07))
g1("'", .36, S((.22, 1.92), (.18, 1.66), (.10, 1.40)))
# --- C: wonkier still: loops on b, j and the stems of d and p, a curl on o (plus more wander, lean, wobble and swell)
g2("b", 1.04, S((.00, .5), (.18, .95), (.38, 1.48), (.40, 1.80), (.28, 1.93), (.13, 1.76), (.11, 1.2), (.11, .5), (.11, .02), (.11, .45), A(.49, .5, .39, .5, 180, -165)))
g2("j", .70, S((.44, 1.04), (.44, .3), (.44, -.28), (.32, -.72), (.06, -.84), (-.14, -.62), (.02, -.32), (.36, -.12), (.72, .08)), D(.46, 1.52))
g2("d", 1.12, S(A(.42, .5, .41, .5, 22, 334), (.80, .7), (.66, 1.3), (.72, 1.80), (.86, 1.94), (.94, 1.74), (.88, 1.2), (.86, .5), (.86, .14), (.93, .03), (1.06, .08)))
g2("o", 1.02, S((.66, .62), (.70, .86), A(.47, .5, .42, .5, 82, 425), (.74, .84), (.96, .96)))
g2("i", .46, S((.04, .70), (.16, 1.04), (.17, .5), (.17, .12), (.25, .02), (.40, .10)), D(.20, 1.52))
g2("p", 1.04, S((.1, 1.06), (.1, .3), (.1, -.4), (.02, -.80), (-.10, -.60), (.04, -.30), (.1, .45), A(.48, .5, .39, .5, 180, -160)))
g2("s", .88, S((.80, .90), A(.42, .75, .31, .25, 50, 270, 30), A(.42, .25, .33, .25, 90, -160, 30), (.02, .30)))

def glyph(ch, wonk):
    if wonk >= 1.5 and ch in GL2: return GL2[ch]
    if wonk >= 0.5 and ch in GL1: return GL1[ch]
    return G[ch]

def _bead(strokes, r, color, extra=0.0, stripe=None, rmul=None, order=False):
    """strokes: [(kind, ndarray Nx2 px)] ; returns premult rgb, alpha, shadow alpha, (ox, oy)[, order map: path length (px) at the
    nearest point of the centreline, for piping a word on]. rmul: per stroke, an array of radius multipliers (swell/thin) or None."""
    allp = np.concatenate([p for _, p in strokes]); rmax = r * (max([float(np.max(m)) for m in rmul if m is not None] + [1.0]) if rmul else 1.0)
    pad = int(rmax * 1.5 + 4 + extra)
    ox, oy = int(math.floor(allp[:, 0].min())) - pad, int(math.floor(allp[:, 1].min())) - pad
    w, h = int(math.ceil(allp[:, 0].max())) + pad - ox, int(math.ceil(allp[:, 1].max())) + pad - oy
    mask = np.zeros((h, w), np.uint8); run = 0.0; LP = []; CP = []; RM = []; DOTS = []
    for si, (kind, p) in enumerate(strokes):
        q = p - np.array([ox, oy])
        if kind == "d": DOTS.append((float(q[0, 0]), float(q[0, 1]), run)); run += 0.3 * r / 0.105
        else:
            cv2.polylines(mask, [np.round(q * 16).astype(np.int32)], False, 255, 1, cv2.LINE_8, 4); LP.append(q)
            seg = np.hypot(*np.diff(q, axis=0).T); cum = run + np.concatenate([[0], np.cumsum(seg)]); run = float(cum[-1]); CP.append(cum)
            RM.append(np.ones(len(q), np.float32) if (rmul is None or rmul[si] is None) else np.asarray(rmul[si], np.float32))
    d = np.full((h, w), 1e6, np.float32); pm = np.zeros((h, w), np.float32); reach = rmax + 4 + (rmax * 2.6 if order else 0)
    if LP:                                             # exact distance to the centreline (no raster staircase, so the bead is smooth)
        coarse = cv2.distanceTransform(255 - mask, cv2.DIST_L2, 5); ys, xs = np.where(coarse < reach); allq = np.concatenate(LP)
        dist, idx = _KD(allq).query(np.stack([xs, ys], 1).astype(np.float64)); d[ys, xs] = dist / np.concatenate(RM)[idx]
        pm[ys, xs] = np.concatenate(CP)[idx]
    if DOTS:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        for (dx_, dy_, at) in DOTS:
            dd = np.maximum(0, np.hypot(xx - dx_, yy - dy_) - r * 0.32); near = dd < d; d = np.where(near, dd, d); pm = np.where(near & (dd < reach), at, pm)
    u = np.clip(d / r, 0, 1); hh = np.sqrt(1 - u * u); alpha = np.clip((r - d) / 1.3 + 0.5, 0, 1).astype(np.float32)
    z = cv2.GaussianBlur((r * 0.95 * hh).astype(np.float32), (0, 0), max(1.0, r * 0.10))
    zy, zx = np.gradient(z); nrm = np.sqrt(zx * zx + zy * zy + 1); nx, ny, nz = -zx / nrm, -zy / nrm, 1 / nrm
    diff = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
    sp = np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1); spec = 0.85 * sp ** 70 + 0.10 * sp ** 10
    base = np.zeros((h, w, 3), np.float32) + np.array(color, np.float32) / 255
    if stripe is not None:
        per, c2 = stripe; ph = (pm / per) % 1.0
        base = np.where((ph < 0.5)[..., None], base, np.array(c2, np.float32) / 255)
    lum = float(np.dot(np.array(color) / 255, [0.3, 0.59, 0.11])); amb = 0.56 + 0.24 * lum
    shade = amb + (1.10 - amb) * diff ** 0.9; shade *= 0.86 + 0.14 * np.clip(hh * 1.6, 0, 1)
    rgb = np.clip(base * shade[..., None] + spec[..., None], 0, 1)
    sig = max(1.0, r * 0.55); sh = cv2.GaussianBlur(alpha, (0, 0), sig)
    M = np.float32([[1, 0, r * 0.22], [0, 1, r * 0.36]]); sh = cv2.warpAffine(sh, M, (w, h))
    if order: return rgb * alpha[..., None], alpha, sh, (ox, oy), pm
    return rgb * alpha[..., None], alpha, sh, (ox, oy)

def layout(text, xh, seed=0, jitter=1.0, track=0.16, wonk=None):
    """-> list of letters: dict(ch, strokes=[(kind, pts px at SS, length, radius multipliers or None)]) in text-local SS px (baseline y=0, y down)."""
    wk = WONK if wonk is None else float(wonk); k = min(wk, 2.0)
    rnd = random.Random(seed * 104729 + 7); wr = random.Random(seed * 7907 + 101); u = xh * SS; x = 0.0; out = []
    A_SC, A_ROT, A_BOB = 0.05 + 0.035 * k, 5 + 2.6 * k, 0.07 + 0.035 * k          # size, tilt (deg), bob (x-heights)
    wave_a = 0.035 * k * u; wave_l = (4.2 + wr.uniform(-0.6, 0.6)) * u; wave_p = wr.uniform(0, 6.28)     # the line wanders, slowly
    for ch in text.lower():
        if ch not in G: ch = " "
        w, strokes = glyph(ch, wk)
        if not strokes: x += w * u * (1 + 0.10 * k * wr.uniform(-1, 1)); continue
        sc = 1 + rnd.uniform(-1, 1) * A_SC * jitter; rot = math.radians(rnd.uniform(-1, 1) * A_ROT * jitter); bob = rnd.uniform(-1, 1) * A_BOB * jitter * u
        lean = 0.0; sx = 1.0
        if k > 0:
            if wr.random() < 0.16 + 0.06 * k: lean = wr.choice([-1, 1]) * wr.uniform(0.10, 0.16 + 0.05 * k) * jitter      # the odd letter leans
            sx = 1 + wr.uniform(-0.07, 0.07) * k * jitter                                                       # some letters wider, some narrower
            bob += wave_a * math.sin(wave_p + 6.283 * x / wave_l) * jitter
        ca, sa = math.cos(rot), math.sin(rot); L = []
        for kind, pts in strokes:
            p = _cr(pts) if kind == "s" else np.array(pts, float)
            px = (p[:, 0] - w / 2) * sx; py = (p[:, 1] - 0.5); px = px + lean * py
            X = x + (w * sx / 2 + (px * ca - py * sa) * sc) * u; Y = -(0.5 + (px * sa + py * ca) * sc) * u + bob
            q = np.stack([X, Y], 1); rm = None
            if kind != "d":
                q, ln = _dense(q)
                if k > 0 and len(q) > 3:
                    s_ = np.linspace(0, ln, len(q)); a_ = 0.014 * k * u                                          # the hand wobbles
                    q = q + np.stack([a_ * (0.6 * np.sin(6.283 * s_ / (1.5 * u) + wr.uniform(0, 6.28)) + 0.4 * np.sin(6.283 * s_ / (0.62 * u) + wr.uniform(0, 6.28))),
                                      a_ * (0.6 * np.sin(6.283 * s_ / (1.3 * u) + wr.uniform(0, 6.28)) + 0.4 * np.sin(6.283 * s_ / (0.55 * u) + wr.uniform(0, 6.28)))], 1)
                    t_ = s_ / max(ln, 1e-6); sw = 0.075 * k                                                      # the line swells and thins
                    rm = 1 + sw * (0.7 * np.sin(6.283 * s_ / (1.9 * u) + wr.uniform(0, 6.28)) + 0.3 * np.sin(6.283 * s_ / (0.8 * u) + wr.uniform(0, 6.28)))
                    rm = rm * (1 + 0.10 * k * np.exp(-s_ / (0.16 * u))) * (1 - 0.13 * k * np.exp(-(ln - s_) / (0.20 * u)))    # a fat start, a thinner tail
            else:
                ln = 0.3 * u
                if k > 0: q = q + np.array([[wr.uniform(-0.05, 0.05) * k * u, wr.uniform(-0.05, 0.05) * k * u]])
            L.append((kind, q, ln, rm))
        out.append(dict(ch=ch, strokes=L)); x += (w * sx * sc + track * (1 + (0.22 * k * wr.uniform(-1, 1) if k > 0 else 0))) * u
    return out

def piped(text, xh=90, seed=0, colors=None, on_light=False, progress=None, thick=0.105, jitter=1.0, shadow=None, track=0.16, wonk=None, order=False):
    """RGBA layer (lettering + contact shadow) and the ink bbox (x0, y0, x1, y1) inside it. progress 0..1 pipes it on in stroke order.
    order=True also returns a float32 map (0..1, the moment each pixel is piped; 2 = never) for reveal()."""
    letters = layout(text, xh, seed, jitter, track, wonk); r = thick * xh * SS; cols = pick_colors(len(letters), seed, on_light, colors)
    if shadow is None: shadow = 0.30 if on_light else 0.46
    allp = np.concatenate([q for L in letters for _, q, _, _ in L["strokes"]]); pad = int(r * 4.6 + 8)
    mnx, mny = allp[:, 0].min() - pad, allp[:, 1].min() - pad; Wc = int(allp[:, 0].max() + pad - mnx); Hc = int(allp[:, 1].max() + pad - mny)
    Wc += Wc % 2; Hc += Hc % 2; RGB = np.zeros((Hc, Wc, 3), np.float32); AL = np.zeros((Hc, Wc), np.float32); ORD = np.full((Hc, Wc), 2.0, np.float32)
    total = sum(ln for L in letters for _, _, ln, _ in L["strokes"]); budget = total if progress is None else max(0.0, min(1.0, progress)) * total
    ink = [1e9, 1e9, -1e9, -1e9]; scol = np.array((40, 30, 24) if on_light else (4, 8, 22), np.float32) / 255; done = 0.0
    for L, col in zip(letters, cols):
        st = []; rmul = []
        for kind, q, ln, rm in L["strokes"]:
            if budget <= 0: break
            if kind != "d" and ln > budget:
                n_ = max(2, int(len(q) * budget / ln)); q = q[:n_]; rm = None if rm is None else rm[:n_]
            st.append((kind, q - np.array([mnx, mny]))); rmul.append(rm); budget -= ln
        if not st: break
        res = _bead(st, r, col, extra=r * 2.2, rmul=rmul, order=order); rgb, al, sh, (ox, oy) = res[:4]
        _over(RGB, AL, scol[None, None, :] * (sh * shadow)[..., None], sh * shadow, ox, oy); _over(RGB, AL, rgb, al, ox, oy)
        if order:
            pm = (done + res[4] * (0.3 * xh * SS / (0.3 * r / 0.105) if False else 1.0)) / max(total, 1e-6); cover = np.maximum(al, sh * shadow) > 0.004
            h_, w_ = al.shape; x0, y0 = max(0, ox), max(0, oy); x1, y1 = min(Wc, ox + w_), min(Hc, oy + h_)
            s_ = (slice(y0 - oy, y1 - oy), slice(x0 - ox, x1 - ox)); dsl = (slice(y0, y1), slice(x0, x1))
            top = (al[s_] > 0.5) | (cover[s_] & (ORD[dsl] > 1.5)); ORD[dsl] = np.where(top, pm[s_], ORD[dsl])
        done += sum(ln for _, _, ln, _ in L["strokes"])
        ys, xs = np.where(al > 0.5)
        if len(xs): ink = [min(ink[0], ox + xs.min()), min(ink[1], oy + ys.min()), max(ink[2], ox + xs.max() + 1), max(ink[3], oy + ys.max() + 1)]
    if ink[2] < 0: ink = [0, 0, 2, 2]
    img = _finish(RGB, AL); inkf = tuple(int(round(v / SS)) for v in ink)
    if order: return img, inkf, cv2.resize(ORD, (Wc // SS, Hc // SS), interpolation=cv2.INTER_NEAREST)
    return img, inkf

def full_ink(text, xh=90, seed=0, thick=0.105, jitter=1.0, track=0.16, wonk=None):
    return piped(text, xh, seed, thick=thick, jitter=jitter, track=track, wonk=wonk)[1]

def baseline_of(text, xh=90, seed=0, thick=0.105, jitter=1.0, track=0.16, wonk=None):
    """y of the nominal baseline inside the layer piped() returns (so sibling words can share one baseline whatever their descenders)."""
    letters = layout(text, xh, seed, jitter, track, wonk); r = thick * xh * SS
    allp = np.concatenate([q for L in letters for _, q, _, _ in L["strokes"]]); pad = int(r * 4.6 + 8); mny = allp[:, 1].min() - pad
    return (0 - mny) / SS

def reveal(img, order, p, soft=0.035):
    """the layer from piped(..., order=True) with only the first p (0..1) of the piping shown; cheap, for animation."""
    if p >= 1: return img
    a = np.asarray(img, np.float32).copy(); k = np.clip((p - order) / soft + 0.5, 0, 1); a[..., 3] *= k
    return Image.fromarray(a.astype(np.uint8), "RGBA")

# ---------------------------------------------------------------- disk cache for sprites (the film renders in many processes)
import hashlib, pickle
CACHE = os.path.join(HERE, "cache")
def cached(fn, *a, **kw):
    """cached(P.piped, "text", 90, seed=1, order=True) -> same result as the call, stored in film_v5/cache/ (keyed by the arguments, WONK and GLYPHVER)."""
    key = hashlib.md5(repr((fn.__name__, a, sorted(kw.items()), kw.get("wonk", WONK), GLYPHVER, SS)).encode()).hexdigest(); f = os.path.join(CACHE, key + ".pkl")
    if key in _MEM: return _MEM[key]
    if os.path.exists(f):
        try:
            with open(f, "rb") as fh: res = pickle.load(fh)
            _MEM[key] = res; return res
        except Exception: pass
    res = fn(*a, **kw); os.makedirs(CACHE, exist_ok=True); tmp = f + f".{os.getpid()}.tmp"
    with open(tmp, "wb") as fh: pickle.dump(res, fh, protocol=4)
    os.replace(tmp, f); _MEM[key] = res; return res
_MEM = {}
