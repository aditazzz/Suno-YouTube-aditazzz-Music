"""r2 (her f4830 note: "This looks poorly made. The inscription overlaps the white part of the stocking. This whole thing could be cooler and less
cheap looking"): the stocking rebuilt as a premium hand-made piece, drawn at 2x and scaled down:
- a deep crimson stockinette knit (every V stitch modelled as two raised yarn loops, lit, with fibre fuzz and a round form shading),
  a forest-green knit heel and toe edged with a cream blanket stitch,
- a thick faux-fur cuff (thousands of fine strands over a soft volume, its own shadow on the knit), a velvet hanging loop,
  a sprig of holly and a gold jingle bell on the cuff,
- the inscription as tackle-twill appliqué (cream twill letters on a gold border, zigzag-stitched round every letter, raised, casting a soft
  shadow on the knit), every line on the leg and below the cuff with a clear gap (checked).
Same sprite size and anchors as the old stocking (SW x SH_+30, hang point, leg axis), so the scene's framing is unchanged.

    st = build()  -> dict(im=RGBA, parts=[[(Sprite, x, y)]], hang=(x, y), cuff_bottom=y, foot_h=px)
"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import core as C, pipe as P

SW, SH_ = 940, 1070; LEG = (40, 640); LEG_AX = 340; CUFF = (16, 24, 664, 176)
Q = 2                                                     # supersampling
CRIMSON = np.array((168, 18, 34), np.float32); GREEN = np.array((22, 88, 52), np.float32); CREAM = np.array((246, 238, 218), np.float32)
GOLD = np.array((214, 170, 76), np.float32)
LINES = [("ONE (1)", 1.0), ("CLAUDE", 1.0), ("ULTRA.", 1.0), ("NO", 1.0), ("SUBSTITUTIONS.", None)]
ANTON = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "assets", "fonts", "Anton-Regular.ttf")

def silhouette(W, H, q):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    pts = [(40, 120), (640, 120), (640, 640), (700, 706), (800, 736), (872, 796), (894, 876), (862, 956), (780, 996), (400, 1006), (160, 996), (70, 936), (40, 846)]
    d.polygon([(x * q, (y + 30) * q) for x, y in pts], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(16 * q)).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(1.0 * q))
    return np.asarray(m, np.float32) / 255

def knit_height(H, W, cw, ch, rs):
    """stockinette: per cell two slanted loops (the legs of the V). -> height field 0..1 and a per-stitch tone jitter."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    col = np.floor(xx / cw); row = np.floor(yy / ch); u = xx / cw - col; v = yy / ch - row
    hgt = np.zeros((H, W), np.float32)
    for cx_, sgn in ((0.29, 1), (0.71, -1)):
        du = u - cx_; dv = v - 0.52; a = math.radians(28) * sgn
        x1 = du * math.cos(a) - dv * math.sin(a); y1 = du * math.sin(a) + dv * math.cos(a)
        e = (x1 / 0.20) ** 2 + (y1 / 0.62) ** 2; hgt = np.maximum(hgt, np.clip(1 - e, 0, 1) ** 0.6)
    jit = rs.uniform(0.92, 1.06, (int(H / ch) + 2, int(W / cw) + 2)).astype(np.float32); tone = jit[row.astype(int), col.astype(int)]
    return hgt, tone

def shade_height(hgt, strength=3.0):
    gy, gx = np.gradient(cv2.GaussianBlur(hgt, (0, 0), 1.0) * strength); n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.45, -0.60, 0.66], np.float32); L /= np.linalg.norm(L); return np.clip((n * L).sum(2), 0, 1)

def fibre(H, W, rs, sigma=0.7, k=0.08):
    n = cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigma); return 1 + k * n / (n.std() + 1e-6)

def fur(W, H, box, rs, q):
    """the cuff: a soft volume plus thousands of fine strands -> (rgb, alpha)."""
    x0, y0, x1, y1 = [v * q for v in box]; y0 += 30 * q; y1 += 30 * q
    base = Image.new("L", (W, H), 0); d = ImageDraw.Draw(base); d.rounded_rectangle((x0 + 10 * q, y0 + 8 * q, x1 - 10 * q, y1 - 6 * q), radius=50 * q, fill=255)
    for _ in range(700):                                   # an irregular fluffy outline
        side = rs.randint(0, 4); r = rs.uniform(10, 22) * q
        if side < 2: x = rs.uniform(x0, x1); y = (y0 if side == 0 else y1) + rs.uniform(-4, 4) * q
        else: x = (x0 if side == 2 else x1) + rs.uniform(-4, 4) * q; y = rs.uniform(y0, y1)
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    a = np.asarray(base.filter(ImageFilter.GaussianBlur(3 * q)), np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vy = np.clip((yy - y0) / (y1 - y0), 0, 1)
    vol = 1.05 - 0.36 * (vy - 0.32) ** 2 * 2.2 - 0.05 * (xx / W)                                   # a tube lit from above
    hair = np.zeros((H, W), np.float32); hl = Image.new("L", (W, H), 0); hd = ImageDraw.Draw(hl); dl = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(dl)
    n = int(26000 * (W / (940 * q)))
    xs = rs.uniform(x0 - 6 * q, x1 + 6 * q, n); ys = rs.uniform(y0 - 8 * q, y1 + 8 * q, n)
    keep = a[np.clip(ys.astype(int), 0, H - 1), np.clip(xs.astype(int), 0, W - 1)] > 0.25; xs, ys = xs[keep], ys[keep]
    for x, y in zip(xs, ys):
        ang = rs.normal(math.pi / 2 + 0.3 * (x - (x0 + x1) / 2) / (x1 - x0), 0.65); L = rs.uniform(7, 18) * q; bend = rs.normal(0, 0.25)
        pts = [(x + L * f * math.cos(ang + bend * f), y + L * f * math.sin(ang + bend * f)) for f in (0, 0.5, 1)]
        if rs.rand() < 0.62: hd.line(pts, fill=int(rs.uniform(150, 255)), width=max(1, int(q * rs.uniform(0.8, 1.6))))
        else: dd.line(pts, fill=int(rs.uniform(90, 200)), width=max(1, int(q * rs.uniform(0.8, 1.4))))
    hi = np.asarray(hl, np.float32) / 255; lo = np.asarray(dl, np.float32) / 255
    tone = np.clip(vol * (0.95 + 0.14 * hi - 0.17 * lo), 0.58, 0.985)          # (top end kept under 245: the fur keeps its detail, no clipped whites)
    col = np.array((248, 244, 236), np.float32)[None, None] * tone[..., None]
    # strands escaping past the outline
    edge = np.clip((hi + lo) * (1 - a) * 1.2, 0, 1) * (cv2.dilate(a, np.ones((int(18 * q), int(18 * q)), np.uint8)) > 0.1)
    return col, np.clip(a + edge * 0.85, 0, 1)

def holly_and_bell(lay, q, at):
    """a sprig of holly (two leaves, three berries) and a gold jingle bell, pinned on the cuff at `at` (1x px of the layer)."""
    d = ImageDraw.Draw(lay); ax, ay = at[0] * q, at[1] * q
    for sgn, ang in ((-1, -0.35), (1, 0.45)):
        leaf = Image.new("RGBA", (int(150 * q), int(70 * q)), (0, 0, 0, 0)); ld = ImageDraw.Draw(leaf); w, h = leaf.size
        pts = []
        for k in range(41):
            f = k / 40; x = f * w; yh = h / 2 - (h * 0.42) * math.sin(math.pi * f) * (1 + 0.16 * math.sin(f * math.pi * 6)); pts.append((x, yh))
        for k in range(40, -1, -1):
            f = k / 40; x = f * w; yh = h / 2 + (h * 0.42) * math.sin(math.pi * f) * (1 + 0.16 * math.sin(f * math.pi * 6 + 1.2)); pts.append((x, yh))
        ld.polygon(pts, fill=(20, 92, 50, 255)); ld.line([(6 * q, h / 2), (w - 10 * q, h / 2)], fill=(80, 150, 90, 255), width=max(1, int(2 * q)))
        g = np.asarray(leaf, np.float32).copy(); yy = np.linspace(0, 1, h)[:, None]; g[..., :3] *= (1.25 - 0.45 * yy)[..., None]; leaf = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "RGBA")
        leaf = leaf.rotate(math.degrees(ang) + (180 if sgn < 0 else 0), resample=Image.BICUBIC, expand=True)
        lay.alpha_composite(leaf, (int(ax - leaf.width / 2 + sgn * 62 * q), int(ay - leaf.height / 2 - 6 * q)))
    for (dx, dy) in ((-14, -10), (12, -14), (0, 10)):
        r = 15 * q; cx, cy = ax + dx * q, ay + dy * q; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(186, 16, 30, 255)); d.ellipse((cx - r * 0.55, cy - r * 0.62, cx - r * 0.05, cy - r * 0.14), fill=(250, 150, 150, 255))
    bx, by, r = ax + 70 * q, ay + 54 * q, 30 * q                                                   # the bell, hanging from the sprig on a red cord
    d.line([(ax + 10 * q, ay + 8 * q), (bx, by - r)], fill=(150, 14, 26, 255), width=int(4 * q))
    bell = np.zeros((int(2 * r + 4), int(2 * r + 4), 4), np.float32); yy, xx = np.mgrid[0:bell.shape[0], 0:bell.shape[1]].astype(np.float32) - (r + 2)
    rr = np.sqrt(xx ** 2 + yy ** 2) / r; m = rr < 1; nz = np.sqrt(np.clip(1 - rr ** 2, 0, 1)); dif = np.clip((-0.5 * xx / r - 0.6 * yy / r + 0.62 * nz) / 1.0, 0, 1); spec = np.clip(dif, 0, 1) ** 18
    colb = GOLD[None, None] * (0.40 + 0.75 * dif)[..., None] + 255 * spec[..., None] * 0.9
    bell[..., :3] = np.clip(colb, 0, 255); bell[..., 3] = m * 255
    slot = (np.abs(yy - r * 0.32) < r * 0.07) & (np.abs(xx) < r * 0.62); bell[slot, :3] *= 0.25
    lay.alpha_composite(Image.fromarray(bell.astype(np.uint8), "RGBA"), (int(bx - r - 2), int(by - r - 2)))

def appliqué(text, size, q, rs):
    """one tackle-twill line: cream twill letters on a gold border, zigzag-stitched, raised. -> RGBA (1x) with its ink box."""
    f = ImageFont.truetype(ANTON, int(size * q)); bb = f.getbbox(text); pad = int(26 * q)
    W, H = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255); M = np.asarray(m, np.float32) / 255
    r = int(7 * q); B = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))); B = cv2.GaussianBlur(B, (0, 0), 0.8 * q)
    def raised(mask, colr, k):
        dt = cv2.distanceTransform((mask > 0.5).astype(np.uint8), cv2.DIST_L2, 5); hgt = 1 - np.exp(-dt / (k * q)); sh = shade_height(hgt, 6.0)
        twill = 1 + 0.018 * np.sin((np.mgrid[0:H, 0:W][1] + np.mgrid[0:H, 0:W][0]) * (2 * math.pi / (5.0 * q)))           # the diagonal twill weave
        tone = (0.62 + 0.52 * sh) * twill * fibre(H, W, rs, 0.6 * q, 0.06)
        return np.clip(colr[None, None] * tone[..., None], 0, 255)
    rgb = raised(B, GOLD, 4) * B[..., None]; cr = raised(M, CREAM, 5); rgb = rgb * (1 - M[..., None]) + cr * M[..., None]
    # zigzag stitch round each letter, just inside its edge, in a warm cream thread (darker than the twill so it reads)
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st); inner = (M > 0.5).astype(np.uint8)          # the satin zigzag straddles the letter's edge (cream onto gold)
    cs, _ = cv2.findContours(inner, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); step = 3.6 * q; amp = 2.0 * q
    for c in cs:
        c = c[:, 0, :].astype(np.float32)
        if len(c) < 12: continue
        seg = np.sqrt(((np.roll(c, -1, 0) - c) ** 2).sum(1)); s = np.concatenate([[0], np.cumsum(seg)[:-1]]); L = s[-1] + seg[-1]; n = max(6, int(L / step))
        ts = np.linspace(0, L, n, endpoint=False); px = np.interp(ts, s, c[:, 0]); py = np.interp(ts, s, c[:, 1]); tx = np.gradient(px); ty = np.gradient(py); nn = np.hypot(tx, ty) + 1e-6
        nx, ny = -ty / nn, tx / nn; zz = [(px[i] + nx[i] * amp * (1 if i % 2 else -1), py[i] + ny[i] * amp * (1 if i % 2 else -1)) for i in range(n)] + [(px[0] - nx[0] * amp, py[0] - ny[0] * amp)]
        sd.line(zz, fill=(226, 210, 172, 255), width=max(1, int(1.1 * q)))
    out = np.dstack([rgb, B * 255]).astype(np.uint8); im = Image.fromarray(out, "RGBA"); im.alpha_composite(st)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sa = cv2.GaussianBlur(B, (0, 0), 5 * q) * 0.62; sa = np.roll(np.roll(sa, int(5 * q), 0), int(3 * q), 1)
    sh = Image.fromarray(np.dstack([np.zeros((H, W, 3)) + (30, 4, 10), sa * 255]).astype(np.uint8), "RGBA"); sh.alpha_composite(im)
    im = sh.resize((W // q, H // q), Image.LANCZOS); ink = np.argwhere(np.asarray(im)[..., 3] > 100); y0, x0 = ink.min(0); y1, x1 = ink.max(0)
    return im, (int(x0), int(y0), int(x1) + 1, int(y1) + 1)

def build(seed=10, ver=1):
    rs = np.random.RandomState(seed); q = Q; W, H = SW * q, (SH_ + 30) * q
    a = silhouette(W, H, q); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hgt, tone = knit_height(H, W, 24 * q, 21 * q, rs); dif = shade_height(hgt, 2.4)
    knit = (0.50 + 0.62 * dif) * (0.80 + 0.20 * hgt) * tone * fibre(H, W, rs, 0.7 * q, 0.07)
    dt = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5); form = 0.62 + 0.42 * (1 - np.exp(-dt / (70.0 * q)))
    light = 1.10 - 0.20 * (xx / W) - 0.10 * (yy / H)
    heel = ((xx - 10 * q) ** 2 + (yy - 1040 * q) ** 2 < (150 * q) ** 2); toe = ((xx - 930 * q) ** 2 + (yy - 910 * q) ** 2 < (150 * q) ** 2)
    patch = (heel | toe).astype(np.float32); patch = cv2.GaussianBlur(patch, (0, 0), 1.0 * q)
    base = CRIMSON[None, None] * (1 - patch[..., None]) + GREEN[None, None] * patch[..., None]
    rgb = np.clip(base * (knit * form * light)[..., None], 0, 255)
    # blanket stitch along the heel and toe edges
    lay = Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(lay)
    for (cx, cy, r) in ((10, 1040, 150), (930, 910, 150)):
        for k in range(0, 360, 7):
            t_ = math.radians(k); px, py = (cx + (r - 4) * math.cos(t_)) * q, (cy + (r - 4) * math.sin(t_)) * q
            if a[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] < 0.9: continue
            px2, py2 = (cx + (r - 22) * math.cos(t_)) * q, (cy + (r - 22) * math.sin(t_)) * q; d.line([(px, py), (px2, py2)], fill=(238, 226, 200, 255), width=int(2.4 * q))
        pts = [((cx + (r - 4) * math.cos(math.radians(k))) * q, (cy + (r - 4) * math.sin(math.radians(k))) * q) for k in range(0, 361, 3)]
        pts = [p for p in pts if a[int(np.clip(p[1], 0, H - 1)), int(np.clip(p[0], 0, W - 1))] > 0.9]
        for i in range(len(pts) - 1):
            if math.dist(pts[i], pts[i + 1]) < 20 * q: d.line([pts[i], pts[i + 1]], fill=(238, 226, 200, 255), width=int(2.2 * q))
    # fuzz on the silhouette (yarn halo)
    arr = np.asarray(lay, np.float32).copy(); halo = np.clip(cv2.GaussianBlur(a, (0, 0), 1.6 * q) - a, 0, 1) * (rs.uniform(0, 1, (H, W)) > 0.6); arr[..., 3] = np.clip(arr[..., 3] + halo * 255 * 0.8, 0, 255)
    arr[..., :3] = np.where((halo > 0)[..., None] & (a < 0.5)[..., None], (CRIMSON * 0.85)[None, None], arr[..., :3]); lay = Image.fromarray(arr.astype(np.uint8), "RGBA")
    # the cuff: its shadow on the knit, then the fur
    fcol, fa = fur(W, H, CUFF, rs, q); sh = np.roll(cv2.GaussianBlur(fa, (0, 0), 10 * q), int(12 * q), 0); A = np.asarray(lay, np.float32).copy()
    A[..., :3] *= (1 - 0.5 * np.clip(sh - fa, 0, 1))[..., None]; A[..., :3] = A[..., :3] * (1 - fa[..., None]) + fcol * fa[..., None]; A[..., 3] = np.clip(A[..., 3] + fa * 255, 0, 255)
    lay = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8), "RGBA")
    # the velvet loop
    lp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lp); ld.arc((70 * q, 0 * q, 140 * q, 90 * q), 180, 360, fill=(120, 10, 24, 255), width=int(16 * q)); ld.line([(70 * q, 45 * q), (74 * q, 70 * q)], fill=(120, 10, 24, 255), width=int(16 * q)); ld.line([(140 * q, 45 * q), (136 * q, 70 * q)], fill=(120, 10, 24, 255), width=int(16 * q))
    ld.arc((76 * q, 6 * q, 134 * q, 84 * q), 200, 300, fill=(196, 60, 76, 255), width=int(4 * q)); lp.alpha_composite(lay); lay = lp
    holly_and_bell(lay, q, (590, 96))
    cuff_bottom = int(np.argwhere(fa[:, int(LEG_AX * q)] > 0.5).max() / q) if (fa[:, int(LEG_AX * q)] > 0.5).any() else 210
    lay = lay.resize((SW, SH_ + 30), Image.LANCZOS)
    # the inscription: one line per sung word, all on the leg, under the cuff with a clear gap, above the foot
    rs2 = np.random.RandomState(seed + 1); Y0, Y1 = cuff_bottom + 34, 740; maxw = (LEG[1] - LEG[0]) - 90
    def line_sprite(txt, size):
        while True:
            im, ink = appliqué(txt, size, q, rs2)
            if ink[2] - ink[0] <= maxw or size < 40: return im, ink, size
            size = int(size * min(0.96, maxw / (ink[2] - ink[0])))
    size = 104
    while True:                                                                   # one size for every line (the long one only as wide as the leg allows), the biggest that fits
        sprites = [line_sprite(t_, size) for t_, _ in LINES]; hh = [s_[1][3] - s_[1][1] for s_ in sprites]; g = (Y1 - Y0 - sum(hh)) / 4
        if g >= 16 or size <= 50: break
        size -= 4
    placed = []; top = Y0
    for (im, ink, size), h in zip(sprites, hh):
        sp = C.Sprite(im, ink, None, ink[3]); cy = top + h / 2; placed.append([(sp, LEG_AX, cy)]); top += h + g
    return dict(im=lay, parts=placed, hang=(104, 16), foot_h=sprites[4][2], cuff_bottom=cuff_bottom, sizes=[s[2] for s in sprites], gap=g)

if __name__ == "__main__":
    import sys, time
    t = time.time(); st = build(); print("built in", round(time.time() - t, 1), "s; cuff bottom", st["cuff_bottom"], "sizes", st["sizes"], "gap", round(st["gap"], 1))
    im = st["im"].copy()
    for p in st["parts"]:
        for sp, x, y in p: sp.draw(im, x, y)
    bg = Image.new("RGB", im.size, (40, 46, 70)); bg.paste(im, (0, 0), im); bg.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/stocking2.png")
