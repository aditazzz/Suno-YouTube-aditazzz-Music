"""final (FILM_QA_FIXES 8): the building's signs crisp and at full strength, composited in 2D on the 4K plate (building_lit_4k.png, front on,
so no perspective). Called once by core.building() when it builds the cached world.
  - the SHIP IT! roof neon: the letters were translucent tubes (the roof railing showed through, so they read grey): filled solid warm white,
    crisp edges; the two cursor neons saturated.
  - the storefront light box: the grey SHIP IT! and the pale cursors pulled away from the box white (darker type, saturated cursors).
  - WE SHIP WORLDWIDE: a little more colour and contrast. All of them: a light unsharp mask.
Boxes are world px of the 4K plate (measured from it)."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import os
ANTON = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "assets", "fonts", "Anton-Regular.ttf")

ROOF_LET = (1862, 748, 2150, 864); ROOF_INK = (1874, 784, 2138, 856); ROOF_CUR = (1688, 748, 1856, 864)
TUBE_T = 150
BOX = (1766, 1676, 2074, 1766); TEAL = (1752, 1768, 2088, 1842)

def _sat(a, k):
    g = a.mean(2, keepdims=True); return g + (a - g) * k
def _unsharp(a, r=1.4, amt=0.6):
    return a + (a - cv2.GaussianBlur(a, (0, 0), r)) * amt

def crisp(img):
    if img.size != (3840, 2160): return img
    a = np.asarray(img, np.float32).copy()
    # roof letters: redrawn as solid neon type (Anton) fitted to the plate letters' box; the plate's own glow stays round them
    x0, y0, x1, y1 = ROOF_INK; k = 4
    f = ImageFont.truetype(ANTON, 400); tmp = Image.new("L", (2400, 700), 0); d = ImageDraw.Draw(tmp); d.text((40, 40), "SHIP IT!", font=f, fill=255)
    bb = tmp.getbbox(); W_, H_ = (x1 - x0) * k, (y1 - y0) * k; ml = tmp.crop(bb).resize((W_, H_), Image.LANCZOS)
    pad = 24; big = Image.new("L", (W_ + 2 * pad * k, H_ + 2 * pad * k), 0); big.paste(ml, (pad * k, pad * k))
    m = np.asarray(big.resize((big.width // k, big.height // k), Image.LANCZOS), np.float32) / 255
    X0, Y0 = x0 - pad, y0 - pad; r = a[Y0:Y0 + m.shape[0], X0:X0 + m.shape[1]]
    glow = cv2.GaussianBlur(m, (0, 0), 7.0)[..., None]; r[:] = r + (np.array((255, 236, 205), np.float32) - r) * np.clip(glow * 0.55, 0, 0.5)
    edge = np.clip(m - cv2.GaussianBlur(m, (0, 0), 1.6) * 0, 0, 1)
    yy = np.linspace(0, 1, m.shape[0], dtype=np.float32)[:, None, None]; cream = np.array((255, 248, 232), np.float32) * (1.0 - 0.07 * yy)
    inner = np.clip(cv2.GaussianBlur(m, (0, 0), 1.3), 0, 1)[..., None]; body = cream * (0.93 + 0.07 * inner)            # a faint tube edge
    r[:] = r * (1 - m[..., None]) + body * m[..., None]
    # roof cursors
    x0, y0, x1, y1 = ROOF_CUR; c = a[y0:y1, x0:x1]; warm = ((c[..., 0] > c[..., 2] + 40)).astype(np.float32)
    wm = cv2.GaussianBlur(warm, (0, 0), 1.0)[..., None]; c[:] = c * (1 - wm) + np.clip(_sat(c, 1.35) * 1.02, 0, 255) * wm
    # storefront light box
    x0, y0, x1, y1 = BOX; b = a[y0:y1, x0:x1]; white = np.percentile(b.reshape(-1, 3), 90, axis=0)
    d = white - b; ink = np.clip(d.max(2) / 40.0, 0, 1)[..., None]                                # only what differs from the box white
    nb = white - d * 1.9; nb = _sat(nb, 1.0 + 0.9 * ink[..., 0:1]); b[:] = b * (1 - ink) + np.clip(nb, 0, 255) * ink
    # WE SHIP WORLDWIDE
    x0, y0, x1, y1 = TEAL; t = a[y0:y1, x0:x1]; mu = t.reshape(-1, 3).mean(0); t[:] = np.clip(_sat(mu + (t - mu) * 1.15, 1.22), 0, 255)
    for (x0, y0, x1, y1) in (ROOF_CUR, BOX, TEAL):
        p = 6; s = a[y0 - p:y1 + p, x0 - p:x1 + p]; s[:] = _unsharp(s)
    return Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8), "RGB")
