"""The chorus parcel: ONE present in four states (wrapped, broke, fixed, shipped), lit like a small product photo:
a soft key from the top left, a rim on the far edges, sheen on the paper, a ribbon with thickness, a bow with volume,
a contact shadow and a soft cast shadow.
  box(state 1..3, S)   -> the present alone        (RGBA layer, anchor = (x of its front-bottom centre, ground y), visible bbox)
  sleigh(S)            -> the red sleigh marked PROD, empty (same canvas and origin as parcel(4, S), so both paste at one spot)
  parcel(state 1..4, S)-> as box(); state 4 = the taped present on the sleigh (+ speed lines), for stills
  on_sleigh(S)         -> offsets to draw box(3) on sleigh() by hand (animation): (dx, dy) of the box layer inside the sleigh canvas
If build/cast_v1/parcel_*.png (the cast session's 3D parcel set) exist, plate() loads them instead (see PLATES below).
"""
import sys, os, math, random, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pipe as P
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
BH, BD, KX, KY = 0.78, 0.62, 0.40, 0.27
PAPER = (202, 30, 42); RIB = P.PAL["lilac"]; T = 600           # T: texture px for a face one unit wide
SHC = (64, 42, 30)                                              # shadow colour: warm, reads on ivory and on night blue
OYB, OYS, DECK = 1.70, 1.28, 0.42                               # canvas origin (in S) of the box alone / on the sleigh; deck height
FRAG_W = 0.86                                                   # FRAGILE sticker width as a share of the front face

def _paper(w, h, seed):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3), np.float32) + np.array(PAPER, np.float32); k = T / 300
    a += cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 26)[..., None] * 15          # soft mottling
    a += cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0)[..., None] * 2.2        # paper tooth
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(im)
    for r_ in range(-1, int(h / (34 * k)) + 2):
        for c_ in range(-1, int(w / (40 * k)) + 2):
            x = (c_ * 40 + (20 if r_ % 2 else 0) + 12) * k; y = (r_ * 34 + 10) * k; d.ellipse((x - 4.6 * k, y - 4.6 * k, x + 4.6 * k, y + 4.6 * k), fill=(251, 242, 234, 255))
    return im

def _band(im, box, vertical=True):
    """a satin ribbon lying on the paper: raised (it throws a small shadow down-right), a sheen along it, a lit and a shaded edge."""
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0; o = int(T * 0.013)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rectangle((x0 + o, y0 + o, x1 + o, y1 + o), fill=255); sh = sh.filter(ImageFilter.GaussianBlur(T * 0.009))
    dark = Image.new("RGBA", im.size, (70, 4, 14, 0)); dark.putalpha(sh.point(lambda v: int(v * 0.55))); im.alpha_composite(dark)
    n = w if vertical else h; t = np.linspace(0, 1, n, dtype=np.float32)
    prof = 0.88 + 0.16 * np.exp(-((t - 0.30) / 0.22) ** 2) - 0.24 * np.exp(-((t - 1.0) / 0.06) ** 2) + 0.12 * np.exp(-((t - 0.0) / 0.03) ** 2)
    spec = 0.40 * np.exp(-((t - 0.27) / 0.06) ** 2) + 0.10 * np.exp(-((t - 0.62) / 0.05) ** 2)
    ax = (prof[None, :, None], spec[None, :, None]) if vertical else (prof[:, None, None], spec[:, None, None])
    band = np.array(RIB, np.float32)[None, None] * ax[0] * np.ones((h, w, 1), np.float32) + 255 * 0.55 * ax[1]
    rs = np.random.RandomState(w * 7 + h); band += cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=(0.7 if vertical else 16), sigmaY=(16 if vertical else 0.7))[..., None] * 7
    im.paste(Image.fromarray(np.clip(band, 0, 255).astype(np.uint8), "RGB"), (x0, y0))

def _strip(w, h, color=(226, 202, 158), alpha=228, seed=0):
    """a strip of packing tape with a soft sheen and torn zigzag ends."""
    s = Image.new("RGBA", (w, h), color + (alpha,)); a = np.asarray(s, np.float32).copy(); t = np.linspace(0, 1, h, dtype=np.float32)
    a[..., :3] *= (0.92 + 0.16 * np.exp(-((t - 0.3) / 0.2) ** 2))[:, None, None]; a[..., :3] += (40 * np.exp(-((t - 0.26) / 0.07) ** 2))[:, None, None]
    s = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(s); z = max(4, h // 4)
    for y in range(0, h, z):
        d.polygon([(0, y), (z * 0.6, y + z / 2), (0, y + z)], fill=(0, 0, 0, 0)); d.polygon([(w, y), (w - z * 0.6, y + z / 2), (w, y + z)], fill=(0, 0, 0, 0))
    return s
def _stick(im, lay, cx, cy, ang, shadow=True):
    r = lay.rotate(ang, expand=True, resample=Image.BICUBIC); x, y = int(cx - r.width / 2), int(cy - r.height / 2)
    full = Image.new("RGBA", im.size, (0, 0, 0, 0)); full.paste(r, (x, y))
    if shadow:
        a = full.split()[3].filter(ImageFilter.GaussianBlur(T * 0.006)); sh = Image.new("RGBA", im.size, (60, 4, 12, 0)); sh.putalpha(a.point(lambda v: int(v * 0.45)))
        im.alpha_composite(sh, (int(T * 0.006), int(T * 0.008)))
    im.alpha_composite(full)
def _fragile(w):
    """the FRAGILE sticker, w px wide: cream paper, red rule, Anton capitals filling it."""
    h = int(w * 0.36); s = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(s); bw = max(4, int(h * 0.075))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(h * 0.12), fill=(252, 249, 242, 255), outline=(204, 28, 36, 255), width=bw)
    fs = int(h * 0.74)
    while True:
        f = P.font("Anton-Regular.ttf", fs); bb = d.textbbox((0, 0), "FRAGILE", font=f)
        if bb[2] - bb[0] <= w - 2 * bw - h * 0.24 or fs < 12: break
        fs -= 2
    d.text(((w - (bb[2] + bb[0])) / 2, (h - (bb[3] + bb[1])) / 2), "FRAGILE", font=f, fill=(204, 28, 36, 255)); s.info["cap"] = bb[3] - bb[1]; return s

def _faces(state):
    fh, td = int(T * BH), int(T * BD); front = _paper(T, fh, 1); top = _paper(T, td, 2); right = _paper(td, fh, 3); bw = int(T * 0.15); k = T / 300; info = {}
    def over(im):                                             # draw on a clear overlay, then lay it on (drawing straight on RGBA would punch holes)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); return ov, ImageDraw.Draw(ov)
    ov, d = over(right); m = fh * 0.5                         # the end of the parcel: paper folded in two flaps
    d.polygon([(0, 0), (td, 0), (td * 0.5, m * 0.90)], fill=(255, 255, 255, 22)); d.polygon([(0, fh), (td, fh), (td * 0.5, m * 1.10)], fill=(0, 0, 0, 34))
    for a_, b_ in [((0, 0), (td * .5, m * .90)), ((td, 0), (td * .5, m * .90)), ((0, fh), (td * .5, m * 1.10)), ((td, fh), (td * .5, m * 1.10))]:
        d.line([a_, b_], fill=(84, 6, 14, 120), width=max(2, int(T * 0.007))); d.line([(a_[0], a_[1] + T * 0.008), (b_[0], b_[1] + T * 0.008)], fill=(255, 160, 160, 70), width=max(1, int(T * 0.004)))
    right.alpha_composite(ov.filter(ImageFilter.GaussianBlur(0.8)))
    _band(front, (T / 2 - bw / 2, 0, T / 2 + bw / 2, fh)); _band(top, (0, td / 2 - bw * 0.3, T, td / 2 + bw * 0.3), False); _band(top, (T / 2 - bw / 2, 0, T / 2 + bw / 2, td)); _band(right, (td / 2 - bw * 0.31, 0, td / 2 + bw * 0.31, fh))
    if state >= 2:
        ov, d = over(front)
        for (a, b) in [((196, 0), (300, 96)), ((232, 0), (262, 70)), ((300, 40), (236, 110)), ((204, 44), (300, 150)), ((60, fh / k), (20, 150)), ((0, 176), (58, 206))]:
            a = (a[0] * k, a[1] * k); b = (b[0] * k, b[1] * k)
            d.line([a, b], fill=(104, 8, 18, 235), width=int(4 * k)); d.line([(a[0] + 3 * k, a[1] + 3 * k), (b[0] + 3 * k, b[1] + 3 * k)], fill=(244, 120, 122, 190), width=int(2 * k))
        d.polygon([(232 * k, 0), (300 * k, 0), (300 * k, 70 * k)], fill=(96, 6, 16, 110)); front.alpha_composite(ov.filter(ImageFilter.GaussianBlur(0.7)))
        st = _fragile(int(T * FRAG_W)); info["frag_cap_tex"] = st.info["cap"]; _stick(front, st, T * 0.455, T * 0.20, 5)
        ov, d = over(top); d.line([(210 * k, td), (300 * k, td - 70 * k)], fill=(104, 8, 18, 235), width=int(4 * k)); d.line([(170 * k, td), (240 * k, td - 40 * k)], fill=(244, 120, 122, 190), width=int(2 * k)); top.alpha_composite(ov)
    if state >= 3:
        _stick(front, _strip(int(118 * k), int(30 * k), seed=1), 281 * k, 44 * k, -44); _stick(front, _strip(int(120 * k), int(30 * k), seed=3), 34 * k, 196 * k, -30)
        _stick(top, _strip(int(150 * k), int(32 * k), seed=4), 240 * k, td - 34 * k, -24); _stick(right, _strip(int(120 * k), int(30 * k), seed=5), 50 * k, 40 * k, 20)
    return front, top, right, info

def _lit(tex, kind):
    """the key (top left, a little in front) on one face, in texture space: a gradient, a broad soft sheen, a darker crease at the far edges."""
    a = np.asarray(tex.convert("RGBA"), np.float32).copy(); h, w = a.shape[:2]; v, u = np.mgrid[0:h, 0:w].astype(np.float32); u /= w; v /= h
    if kind == "front":
        L = 1.00 + 0.07 * (1 - u) * (1 - v) - 0.13 * u * v - 0.05 * v; sheen = 0.17 * np.exp(-((u * 0.55 + v - 0.50) / 0.17) ** 2) + 0.05 * np.exp(-((u * 0.55 + v - 1.02) / 0.07) ** 2)
        L -= 0.10 * np.exp(-((1 - u) / 0.03) ** 2) + 0.07 * np.exp(-((1 - v) / 0.03) ** 2); L += 0.07 * np.exp(-(v / 0.02) ** 2)
    elif kind == "top":
        L = 1.16 + 0.07 * (1 - u) - 0.05 * (1 - v); sheen = 0.20 * np.exp(-((u - 0.30 - 0.25 * (1 - v)) / 0.20) ** 2)
        L -= 0.07 * np.exp(-((1 - u) / 0.03) ** 2)
    else:                                                # the side away from the key: shade, bounce from the ground, a rim on the far edge
        L = 0.56 + 0.12 * v ** 2 + 0.05 * u; sheen = 0.30 * np.exp(-((1 - u) / 0.045) ** 2) * (1 - 0.5 * v) + 0.05 * np.exp(-((v - 0.86) / 0.10) ** 2)
        L -= 0.06 * np.exp(-(u / 0.035) ** 2)
    a[..., :3] = np.clip(a[..., :3] * L[..., None] + sheen[..., None] * np.array([255, 236, 226], np.float32)[None, None], 0, 255); return a

def _closed(pts, per=8):
    q = P._cr(list(pts) + [pts[0]], per); return q
def _puff(mask, k, color, spec=0.45, amb=0.62):
    """a soft raised satin shape from a mask: dome from the distance to its edge, the film's light, a small highlight."""
    dt = cv2.distanceTransform((mask > 0.5).astype(np.uint8), cv2.DIST_L2, 5); z = (1 - np.exp(-dt / k)) * k * 1.7; z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), max(1.0, k * 0.3))
    zy, zx = np.gradient(z); nrm = np.sqrt(zx * zx + zy * zy + 1); nx, ny, nz = -zx / nrm, -zy / nrm, 1 / nrm
    diff = np.clip(nx * P.LIGHT[0] + ny * P.LIGHT[1] + nz * P.LIGHT[2], 0, 1); sp = np.clip(nx * P.HALF[0] + ny * P.HALF[1] + nz * P.HALF[2], 0, 1)
    shade = amb + (1.16 - amb) * diff; rgb = np.clip(np.array(color, np.float32)[None, None] / 255 * shade[..., None] + (spec * sp ** 46 + 0.06 * sp ** 8)[..., None], 0, 1)
    return rgb
def _bow(S, ang=0.0, ss=2):
    """the bow: two standing loops (you see into them), two tails with notched ends, a knot. -> RGBA at 1x, its centre inside the layer."""
    u = S * ss; n = int(u * 1.1); c = n / 2; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def tr(pts): return np.array([(c + (x * ca - y * sa) * u, c + (x * sa + y * ca) * u) for x, y in pts], np.float32)
    def mask(poly, smooth=True):
        m = np.zeros((n, n), np.uint8); q = _closed([tuple(p) for p in tr(poly)]) if smooth else tr(poly); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255
    RGB = np.zeros((n, n, 3), np.float32); AL = np.zeros((n, n), np.float32)
    def over(rgb, al): RGB[:] = rgb * al[..., None] + RGB * (1 - al[..., None]); AL[:] = al + AL * (1 - al)
    dark = tuple(v * 0.50 for v in RIB); mid = tuple(v * 0.80 for v in RIB)
    loopL = [(0, 0), (-.07, -.105), (-.19, -.185), (-.32, -.17), (-.375, -.07), (-.30, .02), (-.15, .04)]; inL = [(-.085, -.035), (-.17, -.115), (-.27, -.125), (-.315, -.07), (-.27, -.018), (-.16, -.008)]
    tailL = [(-.03, 0), (-.10, .07), (-.19, .165), (-.135, .16), (-.10, .205), (-.03, .09), (.03, 0)]; tailR = [(.03, 0), (.105, .075), (.185, .17), (.13, .165), (.092, .21), (.022, .09), (-.03, 0)]
    for tl in (tailL, tailR):
        m = mask(tl, False); m = cv2.GaussianBlur(m, (0, 0), 0.6 * ss); over(_puff(m, u * 0.012, RIB, spec=0.30, amb=0.70), m)
    for sg in (1, -1):
        lo = [(sg * x, y) for x, y in loopL]; li = [(sg * x, y) for x, y in inL]; m = mask(lo); over(_puff(m, u * 0.030, RIB), m)
        mi = mask(li); yy = np.mgrid[0:n, 0:n][0].astype(np.float32); g_ = np.clip((yy - (c - 0.14 * u)) / (0.14 * u), 0, 1)       # inside the loop: the back of the ribbon, in shade
        inner = (np.array(dark, np.float32)[None, None] * (1 - g_[..., None]) + np.array(mid, np.float32)[None, None] * g_[..., None]) / 255
        edge = cv2.GaussianBlur(mi, (0, 0), u * 0.008); inner = inner * (0.72 + 0.28 * edge[..., None]); over(inner, mi)
    kn = mask([(-.052, -.03), (0, -.05), (.052, -.03), (.06, .02), (0, .05), (-.06, .02)]); over(_puff(kn, u * 0.022, tuple(min(255, v * 1.04) for v in RIB), spec=0.6), kn)
    st = np.where(AL[..., None] > 1e-4, RGB / np.maximum(AL[..., None], 1e-4), 0)
    im = Image.fromarray(np.dstack([np.clip(st * 255, 0, 255), np.clip(AL * 255, 0, 255)]).astype(np.uint8), "RGBA").resize((n // ss, n // ss), Image.LANCZOS)
    return im, n // ss / 2

def _ground_shadow(Wc, Hc, poly, S, soft=0.05, strength=0.34, contact=None):
    sh = Image.new("L", (Wc, Hc), 0); ImageDraw.Draw(sh).polygon(poly, fill=255); sh = sh.filter(ImageFilter.GaussianBlur(S * soft)); a = np.asarray(sh, np.float32) * strength
    if contact:
        ct = Image.new("L", (Wc, Hc), 0); d = ImageDraw.Draw(ct)
        for seg in contact: d.line(seg, fill=255, width=max(2, int(S * 0.024)))
        a = np.maximum(a, np.asarray(ct.filter(ImageFilter.GaussianBlur(S * 0.013)), np.float32) * 0.62)
    lay = Image.new("RGBA", (Wc, Hc), SHC + (0,)); lay.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); return lay

def _tag(S, state):
    tg, area, hole = P.gift_tag(int(S * 0.42), int(S * 0.265), seed=2, border=None); d2 = ImageDraw.Draw(tg); f = P.font("Caveat-Medium.ttf", max(9, int(S * 0.105))); cxa = (area[0] + area[2]) / 2
    for k, sline in enumerate(("to: me", "from: me")):
        bbx = d2.textbbox((0, 0), sline, font=f); d2.text((cxa - (bbx[0] + bbx[2]) / 2, tg.height * (0.27 + 0.42 * k) - (bbx[1] + bbx[3]) / 2), sline, font=f, fill=((176, 30, 40, 255), (24, 100, 60, 255))[k])
    return tg.rotate({1: -7, 2: 10, 3: 8}[state], expand=True, resample=Image.BICUBIC)

_CACHE = {}
def box(state=1, S=260):
    """the present alone (state 1 wrapped, 2 broke, 3 fixed) -> RGBA layer, anchor (x of its front-bottom centre, ground y), visible bbox."""
    key = ("box", state, S)
    if key in _CACHE: return _CACHE[key]
    pl = plate(state, S)
    if pl: _CACHE[key] = pl; return pl
    Wc, Hc = int(S * 2.5), int(S * 2.4); ox, oy = S * 0.55, S * OYB; ss = 2
    def pr(x, y, z): return ((ox + (x + KX * z) * S) * ss, (oy - (y + KY * z) * S) * ss)
    V = {k: np.array(k, float) for k in [(0, 0, 0), (1, 0, 0), (1, BH, 0), (0, BH, 0), (0, BH, BD), (1, BH, BD), (1, 0, BD)]}
    if state >= 2: V[(1, BH, 0)] = np.array((0.90, BH - 0.21, 0.0)); V[(1, BH, BD)] = np.array((0.96, BH - 0.09, BD)); V[(0, 0, 0)] = np.array((0.02, 0.0, 0)); V[(0, BH, 0)] = np.array((-0.02, BH + 0.01, 0))
    q = lambda *ks: np.float32([pr(*V[k]) for k in ks]); p1 = lambda k: tuple(v / ss for v in pr(*V[k]))
    front, top, right, finfo = _faces(state); lay = np.zeros((Hc * ss, Wc * ss, 4), np.float32)
    def warp(t, quad):
        h, w = t.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), quad)
        o = cv2.warpPerspective(t, M, (Wc * ss, Hc * ss), flags=cv2.INTER_AREA if w > S * ss else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); a = o[..., 3:4] / 255
        lay[..., :3] = o[..., :3] * a + lay[..., :3] * (1 - a); lay[..., 3:4] = a * 255 + lay[..., 3:4] * (1 - a)
    warp(_lit(right, "right"), q((1, BH, 0), (1, BH, BD), (1, 0, BD), (1, 0, 0))); warp(_lit(top, "top"), q((0, BH, BD), (1, BH, BD), (1, BH, 0), (0, BH, 0))); warp(_lit(front, "front"), q((0, BH, 0), (1, BH, 0), (1, 0, 0), (0, 0, 0)))
    al = lay[..., 3] / 255; rb = cv2.GaussianBlur(al, (0, 0), S * 0.016 * ss); lay[..., 3] = np.minimum(al, np.clip((rb - 0.5) * 9 + 0.5, 0, 1)) * 255       # softly rounded corners
    bx = Image.fromarray(np.clip(lay, 0, 255).astype(np.uint8), "RGBA").resize((Wc, Hc), Image.LANCZOS)
    # the edges catch the key (a folded paper edge is a small bevel); a rim along the far edges
    ed = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(ed); wl = max(2, int(S * 0.012))
    d.line([p1((0, BH, 0)), p1((1, BH, 0))], fill=(255, 222, 214, 150), width=wl); d.line([p1((1, BH, 0)), p1((1, 0, 0))], fill=(255, 176, 170, 105), width=wl); d.line([p1((1, BH, 0)), p1((1, BH, BD))], fill=(255, 206, 198, 120), width=wl)
    d.line([p1((0, BH, 0)), p1((0, BH, BD))], fill=(255, 232, 226, 120), width=wl); d.line([p1((0, BH, 0)), p1((0, 0, 0))], fill=(255, 214, 206, 80), width=wl)
    ri = max(2, int(S * 0.016)); d.line([p1((1, BH, BD)), p1((1, 0, BD))], fill=(255, 226, 210, 190), width=ri); d.line([p1((0, BH, BD)), p1((1, BH, BD))], fill=(255, 236, 226, 150), width=ri)
    ed = ed.filter(ImageFilter.GaussianBlur(max(0.8, S * 0.004))); ea = np.asarray(ed, np.float32).copy(); ea[..., 3] *= np.asarray(bx.split()[3], np.float32) / 255
    bx.alpha_composite(Image.fromarray(ea.astype(np.uint8), "RGBA"))
    out = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    a_, b_, c_, e_ = (ox, oy), (ox + S, oy), (ox + S * (1 + KX * BD), oy - S * KY * BD), (ox + S * KX * BD, oy - S * KY * BD); sx, sy = S * 0.17, S * 0.045
    out.alpha_composite(_ground_shadow(Wc, Hc, [(a_[0] - S * 0.03, a_[1] + sy), (b_[0] + sx * 0.5, b_[1] + sy), (c_[0] + sx, c_[1] + sy * 0.6), (e_[0] + sx, e_[1])], S,
                                       contact=[[(a_[0] + S * 0.01, a_[1] + 1), (b_[0], b_[1] + 1)], [(b_[0], b_[1] + 1), (c_[0] - S * 0.01, c_[1] + 1)]]))
    out.alpha_composite(bx)
    # the bow, sitting on the crossing of the ribbons, with its shadow on the paper
    c = np.array([v / ss for v in pr(*((V[(0, BH, 0)] + V[(1, BH, BD)]) / 2))]); ang, off = {1: (0, (0, 0)), 2: (33, (0.27 * S, 0.03 * S)), 3: (-6, (0, 0))}[state]; c = c + np.array(off)
    bow, bc = _bow(S, ang); bxy = (int(round(c[0] - bc)), int(round(c[1] - bc + S * 0.015)))
    bsh = Image.new("L", (Wc, Hc), 0); bsh.paste(bow.split()[3], (bxy[0] + int(S * 0.035), bxy[1] + int(S * 0.05))); bsh = bsh.filter(ImageFilter.GaussianBlur(S * 0.022))
    sa = np.asarray(bsh, np.float32) * 0.50 * (np.asarray(bx.split()[3], np.float32) / 255); shl = Image.new("RGBA", (Wc, Hc), (60, 4, 14, 0)); shl.putalpha(Image.fromarray(sa.astype(np.uint8))); out.alpha_composite(shl)
    P.paste(out, bow, *bxy)
    if state >= 3:
        tp = _strip(int(S * 0.5), int(S * 0.11)).rotate(14, expand=True, resample=Image.BICUBIC); out.alpha_composite(tp, (int(c[0] - tp.width / 2), int(c[1] - tp.height / 2)))
    if state == 2:
        for (fx, fy, col, sz) in [(1.10, -1.00, "orange", 0.19), (1.30, -0.82, "blue", 0.13), (1.25, -1.10, "green", 0.10)]:
            fl = P.flake(sz * S, P.PAL[col], seed=int(fx * 100)); P.paste(out, fl, int(ox + fx * S - fl.width / 2), int(oy + fy * S - fl.height / 2))
    tg = _tag(S, state); tx_, ty_ = int(ox + S * (0.535 if state == 1 else 0.50)), int(oy - S * (0.44 if state == 1 else 0.335))
    P.shadow_under(out, tg, tx_, ty_, blur=max(2, int(S * 0.014)), off=(int(S * 0.012) + 1, int(S * 0.018) + 1), strength=0.45, color=(60, 4, 14))
    bb = out.split()[3].point(lambda v: 255 if v > 170 else 0).getbbox(); out.info.update(finfo); out.info["frag_cap"] = finfo.get("frag_cap_tex", 0) * S / T
    res = (out, (ox + S * 0.5, oy), bb); _CACHE[key] = res; return res

def sleigh(S=260, lines=False, lo=0.12, ro=1.27, back=0.05, curl=1.0):
    """the red sleigh marked PROD, empty. Canvas and origin match parcel(4, S). -> RGBA, anchor (x of the box's centre, ground y), bbox. info: prod, panel.
    lo / ro: where the side panel starts and ends (in S, from the present's front-left corner); back: how far the runner sticks out behind; curl: size of the nose."""
    key = ("sleigh", S, lines, lo, ro, back, curl)
    if key in _CACHE: return _CACHE[key]
    Wc, Hc = int(S * 2.5), int(S * 2.4); ox, oy = S * 0.55, S * OYS; base_y = oy + S * DECK; out = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    x0, x1 = ox - S * lo, ox + S * ro; y0, y1 = oy - 2, oy + S * 0.31; ry = base_y - S * 0.03
    out.alpha_composite(_ground_shadow(Wc, Hc, [(x0 - S * 0.02, base_y - S * 0.02), (x1 + S * 0.16 * curl, base_y - S * 0.02), (x1 + S * (0.10 + 0.16 * curl), base_y + S * 0.045), (x0 + S * 0.08, base_y + S * 0.05)], S, soft=0.04, strength=0.36,
                                       contact=[[(x0 - S * 0.02, base_y + 1), (x1 + S * 0.02, base_y + 1)]]))
    ss = 2; pw, ph = int((x1 - x0) * ss), int((y1 - y0) * ss); v, u = np.mgrid[0:ph, 0:pw].astype(np.float32); u /= pw; v /= ph
    L = 1.08 - 0.30 * v + 0.05 * (1 - u); sheen = 0.16 * np.exp(-((v - 0.20 + 0.10 * u) / 0.13) ** 2) + 0.22 * np.exp(-((1 - u) / 0.012) ** 2) + 0.10 * np.exp(-(v / 0.05) ** 2)
    pan = np.clip(np.array((168, 22, 32), np.float32)[None, None] * L[..., None] + sheen[..., None] * 255, 0, 255)
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=int(S * 0.07 * ss), fill=255)
    pim = Image.fromarray(np.dstack([pan, np.asarray(m, np.float32)]).astype(np.uint8), "RGBA").resize((pw // ss, ph // ss), Image.LANCZOS); out.alpha_composite(pim, (int(x0), int(y0)))
    d = ImageDraw.Draw(out); cap = S * 0.20; f = P.font("Anton-Regular.ttf", int(round(cap / 0.875))); bb = d.textbbox((0, 0), "PROD", font=f)
    tx = (x0 + x1) / 2 - (bb[0] + bb[2]) / 2; ty = (y0 + y1) / 2 - (bb[1] + bb[3]) / 2; d.text((tx + 1, ty + 2), "PROD", font=f, fill=(96, 8, 16, 255)); d.text((tx, ty), "PROD", font=f, fill=(252, 246, 234, 255))
    info = dict(prod=(tx + bb[0], ty + bb[1], tx + bb[2], ty + bb[3]), panel=(x0, y0, x1, y1), prod_cap=bb[3] - bb[1])
    run = [(x0 - S * back, ry), (x0 + S * 0.5, ry + 1), (x1 - S * 0.04, ry), (x1 + S * 0.13 * curl, ry - S * 0.07), (x1 + S * 0.17 * curl, ry - S * 0.21), (x1 + S * 0.07 * curl, ry - S * 0.26), (x1 + S * 0.02 * curl, ry - S * 0.18)]
    st = [("s", run)] + [("p", [(x, y1 - 2), (x, ry)]) for x in (x0 + S * 0.16, (x0 + x1) / 2, x1 - S * 0.16)]
    bl, (bx, by) = P.bead_layer(st, S * 0.027, P.PAL["yellow"], shadow=0.3); P.paste(out, bl, bx, by)
    if lines:
        st = [("p", [(ox - S * (0.25 + 0.02 * (i % 2)), oy - S * (0.14 + 0.19 * i)), (ox - S * 0.07, oy - S * (0.14 + 0.19 * i))]) for i in range(3)]
        bl, (bx, by) = P.bead_layer(st, S * 0.02, P.PAL["blue"], shadow=0.25); P.paste(out, bl, bx, by)
    bb2 = out.split()[3].point(lambda v: 255 if v > 170 else 0).getbbox(); out.info.update(info)
    res = (out, (ox + S * 0.5, base_y), bb2); _CACHE[key] = res; return res

def on_sleigh(S):
    """(dx, dy): where box(3, S)'s layer goes inside sleigh(S)'s canvas so the present stands on the deck."""
    return (0, int(round(S * (OYS - OYB))))

def parcel(state=1, S=260):
    """-> RGBA layer, anchor (x of the box's front-bottom centre, ground y), visible bbox. state 4 = the fixed present on the PROD sleigh."""
    if state < 4: return box(state, S)
    key = ("parcel4", S)
    if key in _CACHE: return _CACHE[key]
    pl = plate(4, S)
    if pl: _CACHE[key] = pl; return pl
    sl, an, _ = sleigh(S, lines=True); out = sl.copy(); out.info.update(sl.info); b3 = box(3, S)[0]; dx, dy = on_sleigh(S)
    lay = Image.new("RGBA", out.size, (0, 0, 0, 0)); lay.paste(b3, (dx, dy)); out.alpha_composite(lay); out.info["frag_cap"] = b3.info.get("frag_cap", 0)
    bb = out.split()[3].point(lambda v: 255 if v > 170 else 0).getbbox(); res = (out, an, bb); _CACHE[key] = res; return res

# ------------------------------------------------------------------ the cast session's 3D parcel set, if it has landed
PLATE_DIR = os.path.join(P.ROOT, "build", "cast_v1"); PLATE_KEYS = {1: ("wrapped", "wrap"), 2: ("dented", "dent", "broke"), 3: ("taped", "tape", "fixed"), 4: ("sleigh", "shipped", "ship")}
def plate(state, S):
    """build/cast_v1/parcel_<state>.png (transparent, one camera) scaled so the present is as wide as the drawn one. None if the set is not complete.
    Its labels are blank there: FRAGILE / PROD still need lettering in 2D from the boxes in MANIFEST.md (not wired: no plate has landed yet)."""
    if os.environ.get("JJ_PARCEL_PLATES", "0") == "0": return None   # film2 14:45: OFF by default: she approved the chorus with these parcels in look round 2 ("keep exactly as they are")
    files = sorted(glob.glob(os.path.join(PLATE_DIR, "parcel_*.png"))); pick = {}
    for st, keys in PLATE_KEYS.items():
        for f in files:
            if any(k in os.path.basename(f).lower() for k in keys): pick.setdefault(st, f)
    if len(pick) < 4: return None
    im = Image.open(pick[state]).convert("RGBA"); ref = Image.open(pick[1]).convert("RGBA"); rb = ref.split()[3].point(lambda v: 255 if v > 60 else 0).getbbox()
    k = S * (1 + KX * BD) / max(1, rb[2] - rb[0]); im = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.LANCZOS)
    bb = im.split()[3].point(lambda v: 255 if v > 60 else 0).getbbox(); return (im, ((bb[0] + bb[2]) / 2, bb[3]), bb)

def tiny_present(canvas, x, y, S=62):
    """the small present tagged to: me / from: me, hidden in a scene: its front-bottom centre at (x, y)."""
    im, (ax, ay), bb = parcel(1, S); P.paste(canvas, im, int(x - ax), int(y - ay)); return (int(x - ax + bb[0]), int(y - ay + bb[1]), int(x - ax + bb[2]), int(y - ay + bb[3]))

if __name__ == "__main__":
    c = P.backdrop("ivory", seed=1); S = 300
    for i in range(4):
        im, an, bb = parcel(i + 1, S); P.paste(c, im, int(30 + i * 470 - (0 if i < 3 else 40)), 160 if i < 3 else 160 + int(S * (OYB - OYS - DECK)))
        if i == 1: print("FRAGILE cap height px at S", S, ":", round(im.info["frag_cap"], 1))
        if i == 3: print("PROD cap height px:", im.info["prod_cap"])
    c.crop((0, 150, 1920, 900)).save(os.path.join(P.HERE, "_parcels.png")); c.crop((480, 250, 1440, 790)).save(os.path.join(P.HERE, "_parcels_crop.png"))

# ------------------------------------------------------------------ r2: set3d's hero present (build/cast_v2/present_hero.png, 2400 px RGBA, Cycles) with its blank tag
# lettered "to: me / from: me" in perspective (corners from present_hero.json), for the title number (f702) and beside the list (f865), bigger.
def _hero_present(H, tag_k=1.55, ver=2):
    """tag_k: the gift tag is redrawn tag_k times the plate's (same perspective, hung from the same corner) so its words read at phone size."""
    import json, cv2
    cast = os.environ.get("JJ_HERO_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "cast_v2")
    im = Image.open(os.path.join(cast, "present_hero.png")).convert("RGBA"); js = json.load(open(os.path.join(cast, "present_hero.json")))
    tw, th = 1000, 640; tag = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
    yy = np.linspace(0, 1, th, dtype=np.float32)[:, None]; xx = np.linspace(0, 1, tw, dtype=np.float32)[None, :]
    card = np.zeros((th, tw, 4), np.float32); card[..., :3] = np.array((250, 246, 236), np.float32) * (1.0 - 0.07 * yy - 0.05 * xx)[..., None]
    m = Image.new("L", (tw, th), 0); ImageDraw.Draw(m).rounded_rectangle((4, 4, tw - 5, th - 5), radius=46, fill=255); card[..., 3] = np.asarray(m, np.float32)
    tag = Image.fromarray(np.clip(card, 0, 255).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(tag)
    d.rounded_rectangle((4, 4, tw - 5, th - 5), radius=46, outline=(206, 194, 170, 255), width=6); d.ellipse((50, th / 2 - 26, 102, th / 2 + 26), fill=(150, 120, 80, 255)); d.ellipse((60, th / 2 - 16, 92, th / 2 + 16), fill=(70, 40, 30, 0))
    f = P.font("Caveat-Medium.ttf", 240)
    for k, (s_, col) in enumerate((("to: me", (176, 30, 40, 255)), ("from: me", (24, 100, 60, 255)))):
        bb = d.textbbox((0, 0), s_, font=f); d.text((tw * 0.545 - (bb[0] + bb[2]) / 2, th * (0.28 + 0.45 * k) - (bb[1] + bb[3]) / 2), s_, font=f, fill=col)
    q = js["tag_corners_TL_TR_BR_BL"]; ax_, ay_ = q[0]
    dst = np.float32([[ax_ + (p[0] - ax_) * tag_k, ay_ + (p[1] - ay_) * tag_k] for p in q])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [tw, 0], [tw, th], [0, th]]), dst)
    w = cv2.warpPerspective(np.asarray(tag), M, im.size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); lay = Image.fromarray(w, "RGBA")
    sh = np.asarray(lay, np.float32)[..., 3]; sh = cv2.GaussianBlur(sh, (0, 0), 14); sh = np.roll(np.roll(sh, 16, 0), 10, 1)
    shl = Image.fromarray(np.dstack([np.zeros(sh.shape + (3,)) + (60, 10, 14), sh * 0.45]).astype(np.uint8), "RGBA"); im.alpha_composite(shl); im.alpha_composite(lay)
    x0, y0, x1, y1 = js["present"]; k = H / (y1 - y0); out = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.LANCZOS)
    bb = out.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    return out, ((x0 + x1) / 2 * k, y1 * k), bb, [tuple(v * k for v in p) for p in dst]
def hero_present(H=420):
    """-> (RGBA, (ax, ay) the front-bottom centre, ink bbox), the same shape as parcel(); falls back to parcel() if the plate is not there."""
    try: im, anc, bb, _ = P.cached(_hero_present, int(H), 1.55, 3); return im, anc, bb
    except Exception as e:
        print("hero_present: fallback to the drawn parcel:", e, flush=True); return parcel(1, int(H * 0.5))
