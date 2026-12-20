"""The candy-cane usage bar in motion (terminal fork): filled, and snapped in two. Used by s13_outro (s01_letter has its own copy of the same moves).
    bar(w, h, pct) -> RGBA          snapped(w, h, u) -> RGBA layer, (ox, oy)          crumbs(draw, u, x0, y0, ...)          crack(canvas, u, x0, y0)"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import pipe as P
BREAK = 0.56; _B = {}
def bar(w, h, pct):
    k = (w, h, round(pct, 1))
    if k not in _B: _B[k] = P.candy_bar(w, h, k[2])
    return _B[k]
def snapped(w, h, u, ang=5.5, drop=6):
    """the full bar broken in two at BREAK, u seconds after the snap: the inner ends sag and settle. RGBA layer + its offset from the bar's top-left."""
    full = bar(w, h, 100.0); pad = 70; xs = int(w * BREAK); zig = [(xs - 5, 0), (xs + 6, h * 0.34), (xs - 6, h * 0.66), (xs + 4, h)]
    mL = Image.new("L", (w, h), 0); ImageDraw.Draw(mL).polygon([(0, 0)] + zig + [(0, h)], fill=255); mR = Image.eval(mL, lambda v: 255 - v)
    spring = 1 - math.exp(-u * 11) * math.cos(u * 26); a_ = ang * spring; dr = drop * spring; gap = 5 * min(1.0, u * 12)
    lay = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    for m, pivot, sgn, dx in ((mL, (pad + h / 2, pad + h / 2), -1, -gap), (mR, (pad + w - h / 2, pad + h / 2), 1, gap)):
        piece = Image.new("RGBA", lay.size, (0, 0, 0, 0)); a = np.asarray(full).copy(); a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(m, np.float32) / 255).astype(np.uint8)
        piece.paste(Image.fromarray(a, "RGBA"), (pad, pad)); lay.alpha_composite(piece.rotate(sgn * a_, resample=Image.BICUBIC, center=pivot, translate=(dx, dr)))
    return lay, (-pad, -pad)
def crumbs(lay, u, x0, y0, seed=0, n=14, life=0.55, g=1500, spread=170, up=280):
    """candy crumbs thrown from the break at (x0, y0) on an RGBA layer; they fade out within `life` seconds, so they never reach what is below."""
    if not (0 <= u < life): return
    d = ImageDraw.Draw(lay); a = int(255 * (1 - (u / life) ** 2))
    for i in range(n):
        r_ = random.Random(seed * 131 + i); vx = r_.uniform(-spread, spread); vy = r_.uniform(-up, -50); sz = r_.uniform(2.5, 6.0); col = (250, 246, 240) if i % 3 else (214, 44, 52)
        x = x0 + vx * u; y = y0 + vy * u + 0.5 * g * u * u; d.rounded_rectangle((x - sz, y - sz * 0.7, x + sz, y + sz * 0.7), radius=2, fill=col + (a,))
def crack(lay, u, x0, y0):
    """a white starburst at the break for the first tenth of a second (on an RGBA layer)."""
    if not (0 <= u < 0.12): return
    d = ImageDraw.Draw(lay); k = u / 0.12
    for a in (18, 52, 90, 128, 162):                                  # rays to the sides and down only: never into the label above the bar
        r0 = 26 + 14 * k; r1 = r0 + 16 * (1 - 0.4 * k); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.line([(x0 + ca * r0, y0 + sa * r0), (x0 + ca * r1, y0 + sa * r1)], fill=(255, 250, 240, int(255 * (1 - k))), width=5)
