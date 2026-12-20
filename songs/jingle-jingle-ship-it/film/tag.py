"""Frame 5: the money shot. A real gift tag on wrapping paper: to: me / from: me / with insufficient supervision!"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pipe as P
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

def wrapping_paper(seed=2, kind="green"):
    """matte wrapping paper with a small printed snowflake pattern, soft light, a faint fold."""
    c = P.backdrop(kind, seed=seed, bokeh=False, centre=(0.46, 0.40)); d = ImageDraw.Draw(c, "RGBA"); rnd = random.Random(seed)
    for row in range(-1, 12):
        for col in range(-1, 18):
            x = col * 118 + (59 if row % 2 else 0) + 30; y = row * 102 + 34; r = 13; a0 = rnd.uniform(0, 60)
            if (row + col) % 2 == 0:
                for k in range(3):
                    a = math.radians(a0 + k * 60); d.line((x - r * math.cos(a), y - r * math.sin(a), x + r * math.cos(a), y + r * math.sin(a)), fill=(226, 240, 226, 44), width=3)
            else: d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(226, 240, 226, 50))
    a = np.asarray(c, np.float32); yy, xx = np.mgrid[0:P.H, 0:P.W].astype(np.float32)
    fold = np.exp(-((xx * 0.18 + yy - 1010) / 3.0) ** 2) * 9 - np.exp(-((xx * 0.18 + yy - 1017) / 5.0) ** 2) * 7          # one soft crease low in the frame
    rs = np.random.RandomState(seed); fib = cv2.GaussianBlur(rs.normal(0, 1, (P.H, P.W)).astype(np.float32), (0, 0), sigmaX=10, sigmaY=0.8) * 6
    return Image.fromarray(np.clip(a + fold[..., None] + fib[..., None], 0, 255).astype(np.uint8), "RGB")

def ribbon(canvas, box, vertical, color=P.PAL["red"]):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; t = np.linspace(0, 1, w if vertical else h, dtype=np.float32)
    prof = 0.80 + 0.34 * np.exp(-((t - 0.34) / 0.16) ** 2) - 0.16 * np.exp(-((t - 0.92) / 0.10) ** 2) - 0.10 * np.exp(-((t - 0.04) / 0.05) ** 2)
    band = np.array(color, np.float32)[None, None] * (prof[None, :, None] if vertical else prof[:, None, None]) * np.ones((h, w, 1), np.float32)
    rs = np.random.RandomState(w + h); band += cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=(0.6 if vertical else 14), sigmaY=(14 if vertical else 0.6))[..., None] * 9
    lay = Image.fromarray(np.clip(band, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); P.shadow_under(canvas, lay, x0, y0, blur=12, off=(5, 9), strength=0.42)


_C = {}
def base():
    if "bg" not in _C:
        c = wrapping_paper(); ribbon(c, (1596, 0, 1700, 1080), True)
        tw_, th_ = 1120, 800; tag, area, hole = P.gift_tag(tw_, th_, seed=3, hole_side="top", corner=150, hole_at=84); tx, ty = (P.W - tw_) // 2, 176
        P.shadow_under(c, tag, tx, ty, blur=26, off=(10, 24), strength=0.55); hx, hy = tx + hole[0], ty + hole[1]
        for pts in ([(hx - 6, hy + 4), (hx - 30, hy - 70), (hx - 78, 150), (hx - 96, 96), (hx - 70, 50)], [(hx + 6, hy + 4), (hx + 34, hy - 64), (hx + 86, 156), (hx + 100, 100), (hx + 66, 48)]):
            tw, (ox, oy) = P.rope(pts, r=5.5); P.paste(c, tw, ox, oy)
        ribbon(c, (0, 36, 1920, 132), False)                       # over the twine: the twine is tied round the ribbon
        P.flakes(c, n=9, seed=4, avoid=[(tx - 30, 0, tx + tw_ + 30, P.H), (0, 0, P.W, 150), (1570, 0, 1730, P.H)], sizes=(26, 50))
        _C["bg"] = (c, (tx, ty, tx + tw_, ty + th_), (tx + area[0], ty + area[1], tx + area[2], ty + area[3]), (hx, hy))
    c, TAG, AREA, hole = _C["bg"]; return c.copy(), TAG, AREA, hole
def line(text, xh, seed, max_w):
    k = (text, xh, seed)
    if k not in _C: _C[k] = P.fit_piped(text, max_w, xh, seed=seed, on_light=True)
    return _C[k]

def make(path=None, lines=("to: me", "from: me"), hand="with insufficient supervision!", prog=(None, None), hand_reveal=1.0, seeds=(5, 12), xh=92, checks=True, label="tag"):
    c, TAG, AREA, (hx, hy) = base(); cx = (AREA[0] + AREA[2]) / 2; mw = AREA[2] - AREA[0] - 150
    (i1, k1, x1), (i2, k2, x2) = line(lines[0], xh, seeds[0], mw), line(lines[1], xh, seeds[1], mw)
    d = ImageDraw.Draw(c); fs = 92
    while True:
        f = P.font("Caveat-Medium.ttf", fs); bb = d.textbbox((0, 0), hand, font=f)
        if bb[2] - bb[0] <= AREA[2] - AREA[0] - 80 or fs < 50: break
        fs -= 2
    h3 = bb[3] - bb[1]
    h1, h2 = k1[3] - k1[1], k2[3] - k2[1]; g1, g2 = 30, 40; total = h1 + g1 + h2 + g2 + h3; y = (AREA[1] + AREA[3]) / 2 - total / 2
    if prog[0] is not None: i1 = P.piped(lines[0], x1, seed=seeds[0], on_light=True, progress=prog[0])[0]
    if prog[1] is not None: i2 = P.piped(lines[1], x2, seed=seeds[1], on_light=True, progress=prog[1])[0]
    b1 = P.put(c, i1, k1, cx, y + h1 / 2); b2 = P.put(c, i2, k2, cx, y + h1 + g1 + h2 / 2); y3 = y + h1 + g1 + h2 + g2
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); b3 = P.text_centered(ImageDraw.Draw(lay), cx, y3 - bb[1], hand, f, (52, 48, 62, 255))
    if hand_reveal < 1: lay.paste((0, 0, 0, 0), (int(b3[0] - 6 + (b3[2] - b3[0] + 12) * max(0, hand_reveal)), 0, c.width, c.height))
    c.paste(lay, (0, 0), lay)
    if checks:
        P.check(f"{label}: the tag on the frame axis", TAG, (0, 0, P.W, P.H), "x"); P.check(f"{label}: '{lines[0]}' on the tag", b1, TAG); P.check(f"{label}: '{lines[1]}' on the tag", b2, TAG)
        P.check(f"{label}: '{hand}' (handwriting) on the tag", b3, TAG); P.check(f"{label}: the three lines as one block in the tag's text area", (min(b1[0], b2[0], b3[0]), b1[1], max(b1[2], b2[2], b3[2]), b3[3]), AREA, "xy")
        P.check(f"{label}: hole on the tag axis", (hx - 20, hy - 20, hx + 20, hy + 20), TAG)
    full = prog[0] is None and prog[1] is None
    for (fx, fy, col, sz, sd) in [(AREA[0] + 80, y + 70, "red", 40, 1), (AREA[2] - 80, y + 56, "green", 46, 2), (AREA[0] + 56, y + h1 + g1 + h2 - 20, "blue", 34, 3), (AREA[2] - 52, y + h1 + g1 + h2 - 36, "lilac", 38, 4)]:
        if not any(fx - sz < b[2] + 14 and fx + sz > b[0] - 14 and fy - sz < b[3] + 14 and fy + sz > b[1] - 14 for b in ((b1, b2) if full else (line(lines[0], xh, seeds[0], mw)[1],))) or True:
            kb = [(cx - (k[2] - k[0]) / 2, 0, cx + (k[2] - k[0]) / 2, 0) for k in (k1, k2)]
            if fx + sz / 2 + 16 < min(kb[0][0], kb[1][0]) or fx - sz / 2 - 16 > max(kb[0][2], kb[1][2]):
                fl = P.flake(sz, P.PAL[col], seed=sd); P.paste(c, fl, int(fx - fl.width / 2), int(fy - fl.height / 2))
    if path: c.save(path)
    return c

if __name__ == "__main__":
    c = make(os.path.join(P.OUT, "tag.png")); P.save_checks("tag"); c.resize((640, 360), Image.LANCZOS).save(os.path.join(P.HERE, "_tag_640.jpg"), quality=88)
    c.crop((400, 180, 1200, 640)).save(os.path.join(P.HERE, "_tag_crop.png"))
