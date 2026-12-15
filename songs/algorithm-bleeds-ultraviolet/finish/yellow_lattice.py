"""Her note on v3 (frame 556): "Why isn't yellow one of the colors here?"

The dive into "purple" shows the display's sub-pixels as red / green / blue. This recolours them to her three
colours (purple, yellow, red), in 2D on the finished seg/A frames (all earlier comps kept):

  2D macro stripes (546-565):  green -> yellow, blue -> violet   (the pill stays purple: red + violet lit)
  3D sub-pixel set (562-812):  blue diamonds and the small green dots -> yellow, red stays
                               (the display is yellow + red; the one burning pixel is the violet one, and its bleed)

Each pixel = white part (min channel) + chroma part; only the chroma's direction changes, gated by hue and
saturation, so white cores, the hero pixel's white-violet glow, the purple pill, the iMessage blue and the
cyan bar are untouched.

usage: yellow_lattice.py <src dir> <dst dir> <f0> <f1> [--gain 0.85]
"""
import sys, os, argparse
import numpy as np
import cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('f0', type=int); ap.add_argument('f1', type=int)
ap.add_argument('--gain', type=float, default=0.85)
a = ap.parse_args()

YEL = np.array([1.0, 0.78, 0.10], np.float32)   # golden yellow (the caliper's yellow); red leads so dim reads amber, not olive
VIO = np.array([0.62, 0.28, 1.0], np.float32)   # violet, hue ~268 (3D dots)
VIO2 = np.array([0.40, 0.16, 1.0], np.float32)  # indigo-violet for the 2D stripes, so the pill stays purple, not magenta


def ramp(x, a0, a1):
    return float(np.clip((x - a0) / (a1 - a0), 0, 1))


def sstep(x, e0, e1):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def hue_w(h, c, full, zero):
    d = np.abs(((h - c + 180) % 360) - 180)
    return 1 - sstep(d, full, zero)


def measure(im, sig, s0=0.10, s1=0.25):
    """hue, and a saturation/chroma gate, measured on a softened copy (JPEG chroma noise made ragged blotches)."""
    sm = cv2.GaussianBlur(im, (0, 0), sig)
    r, g, b = sm[..., 0], sm[..., 1], sm[..., 2]
    smx = sm.max(2); smn = sm.min(2); sch = smx - smn
    d = sch + 1e-6
    h = np.where(smx == r, ((g - b) / d) % 6, np.where(smx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = sch / (smx + 1e-6)
    return h, sstep(s, s0, s1) * sstep(sch, 0.05, 0.14)


DIL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


def remap(im, f):
    mx = im.max(2); mn = im.min(2); ch = mx - mn
    w2 = ramp(f, 545, 552) * (1 - ramp(f, 562, 570))       # 2D stripe phase
    w3 = ramp(f, 559, 563) * (1 - ramp(f, 806, 812))       # 3D sub-pixel set: yellow while the diamonds are still faint under the stripes
    # 2D stripes: measured sharp (the stripes are only a few px wide)
    h2, g2 = measure(im, 2.5)
    wb2 = hue_w(h2, 240, 10, 22) * g2 * w2                 # pure blue stripes (not the 211 bubble / 190 bar)
    wg2 = hue_w(h2, 120, 30, 50) * g2 * w2
    # 3D set: during the 2D->3D dissolve (556-570) measured on a soft copy, where the fine stripes average to purple
    # and only the emerging diamonds stay blue (v3.1 first pass faded blue->white->yellow on screen at 564-569);
    # the rack-focus frames (~602-636) are dim bokeh whose hue drifts 235-260 inside each blob: softer still
    sig3 = 2.5 + 3.5 * ramp(f, 552, 556) * (1 - ramp(f, 566, 572)) + 5.5 * ramp(f, 598, 606) * (1 - ramp(f, 632, 640))
    k = ramp(f, 564, 568)                                   # stricter saturation gate while the white letter is on screen
    h3, g3 = measure(im, sig3, 0.25 - 0.15 * k, 0.40 - 0.15 * k)
    wb3 = hue_w(h3, 226, 12, 26) * g3 * w3                 # blue diamonds incl. their cyan-white motion streaks (violet sits at 255+)
    wg3 = hue_w(h3, 150, 48, 60) * g3 * w3                 # small green dots, incl. their cyan rims
    wb3 = cv2.dilate(wb3.astype(np.float32), DIL)          # take the thin blue fringe round each diamond too

    blur = lambda w: np.clip(cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.5), 0, 1)
    wy3 = blur(wb3); wd = blur(wg3) * (1 - wy3)           # diamonds; small dots (dimmed: unlit sub-pixels, not olive)
    wy2 = blur(wg2) * (1 - wy3) * (1 - wd)
    wv2 = blur(wb2) * (1 - wy3) * (1 - wd) * (1 - wy2)     # the 3D yellow wins over the 2D stripe recolour
    tot = np.clip(wy3 + wd + wy2 + wv2, 0, 1)
    base = mn[..., None]
    cc = ch[..., None]
    yel = base + cc * a.gain * YEL
    dot = 0.55 * yel
    vio2 = base + cc * VIO2
    out = (im * (1 - tot)[..., None] + yel * (wy3 + wy2)[..., None] + dot * wd[..., None] + vio2 * wv2[..., None])
    return np.clip(out, 0, 1)


os.makedirs(a.dst, exist_ok=True)
for f in range(a.f0, a.f1 + 1):
    p = os.path.join(a.src, f'{f:05d}.jpg')
    if not os.path.exists(p):
        continue
    im = np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
    out = remap(im, f)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(os.path.join(a.dst, f'{f:05d}.jpg'), quality=95)
print('done', a.f0, a.f1)
