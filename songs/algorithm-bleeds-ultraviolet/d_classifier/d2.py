"""Segment D 2D layer: fonts, an affine-aware drawing wrapper, perspective warp onto a frame, easing. (studio venv python)"""
import os, math, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
FONTS = os.path.join(ROOT, 'assets', 'fonts')
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'animatic2', 'common'))
import tl  # noqa
FPATH = dict(light='Inter-Light.otf', reg='Inter-Regular.otf', med='Inter-Medium.otf', semi='Inter-SemiBold.otf',
             dlight='InterDisplay-Light.otf', dbold='InterDisplay-Bold.otf', dblack='InterDisplay-Black.otf',
             mono='JBMono-400.ttf', monob='JBMono-700.ttf')
_fc = {}


def font(kind, size):
    size = max(4, int(round(size)))
    k = (kind, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FONTS, FPATH[kind]), size)
    return _fc[k]


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def ease_in(u): u = clamp(u); return u ** 3
def smooth(a, b, t): return ease((t - a) / (b - a)) if b != a else float(t >= a)
def lerp(a, b, u): return a + (b - a) * u
def back_out(u, s=1.6):
    u = clamp(u); u -= 1; return u * u * ((s + 1) * u + s) + 1


class Dr:
    """draw in canvas coordinates; output pixel = canvas * s + (ox, oy). Works on an RGBA PIL image."""
    def __init__(self, img, s=1.0, ox=0.0, oy=0.0):
        self.img = img; self.d = ImageDraw.Draw(img, 'RGBA'); self.s = s; self.ox = ox; self.oy = oy

    def P(self, x, y): return (x * self.s + self.ox, y * self.s + self.oy)

    # V3 fix (Dec 6): on an RGBA canvas PIL REPLACES pixels with a translucent fill instead of blending, so every fading
    # element punched see-through holes (the faded words showed as the room's screen colour over the transcript, f4366-4378).
    # Translucent fills are now drawn opaque on a scratch layer and alpha-composited.
    def _a(self, fill):
        return fill is not None and len(fill) == 4 and fill[3] < 255

    def _over(self, fn, fill, **kw):
        if fill[3] <= 0: return
        tmp = Image.new('RGBA', self.img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(tmp, 'RGBA')
        fn(d, (*fill[:3], 255), **kw)
        a = tmp.getchannel('A').point(lambda v: v * fill[3] // 255); tmp.putalpha(a)
        self.img.alpha_composite(tmp)

    def text(self, x, y, s, size, kind='reg', fill=(255, 255, 255, 255), anchor='la', spacing=0):
        f = font(kind, size * self.s)
        if self._a(fill): return self._over(lambda d, c: d.text(self.P(x, y), s, font=f, fill=c, anchor=anchor), fill)
        self.d.text(self.P(x, y), s, font=f, fill=fill, anchor=anchor)

    def tlen(self, s, size, kind='reg'):
        return font(kind, size * self.s).getlength(s) / self.s

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1, r=0):
        a = self.P(x0, y0); b = self.P(x1, y1)
        if r: self.d.rounded_rectangle([a, b], radius=r * self.s, fill=fill, outline=outline, width=max(1, int(round(width * self.s))))
        else: self.d.rectangle([a, b], fill=fill, outline=outline, width=max(1, int(round(width * self.s))))

    def line(self, pts, fill, width=1):
        if self._a(fill): return self._over(lambda d, c: d.line([self.P(*p) for p in pts], fill=c, width=max(1, int(round(width * self.s)))), fill)
        self.d.line([self.P(*p) for p in pts], fill=fill, width=max(1, int(round(width * self.s))))

    def poly(self, pts, fill=None, outline=None):
        if self._a(fill) and outline is None: return self._over(lambda d, c: d.polygon([self.P(*p) for p in pts], fill=c), fill)
        self.d.polygon([self.P(*p) for p in pts], fill=fill, outline=outline)

    def circle(self, x, y, r, fill=None, outline=None, width=1):
        a = self.P(x - r, y - r); b = self.P(x + r, y + r)
        if self._a(fill) and outline is None: return self._over(lambda d, c: d.ellipse([a, b], fill=c), fill)
        self.d.ellipse([a, b], fill=fill, outline=outline, width=max(1, int(round(width * self.s))))

    def arc(self, x, y, r, a0, a1, fill, width=1):
        a = self.P(x - r, y - r); b = self.P(x + r, y + r)
        if self._a(fill): return self._over(lambda d, c: d.arc([a, b], a0, a1, fill=c, width=max(1, int(round(width * self.s)))), fill)
        self.d.arc([a, b], a0, a1, fill=fill, width=max(1, int(round(width * self.s))))


def warp_onto(frame, layer, quad, alpha=1.0):
    """frame: HxWx3 uint8 (BGR or RGB, same as layer); layer: hxwx4 RGBA uint8 canvas; quad: 4 [x,y] TL TR BR BL in frame pixels"""
    h, w = layer.shape[:2]; H, W = frame.shape[:2]
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); dst = np.float32([q[:2] for q in quad])
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(layer, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4].astype(np.float32) / 255.0 * alpha
    out = frame.astype(np.float32) * (1 - a) + warped[..., :3].astype(np.float32) * a
    return out.astype(np.uint8)


def over(frame, layer, alpha=1.0):
    """frame HxWx3 uint8, layer HxWx4 uint8 same size"""
    a = layer[..., 3:4].astype(np.float32) / 255.0 * alpha
    return (frame.astype(np.float32) * (1 - a) + layer[..., :3].astype(np.float32) * a).astype(np.uint8)


def load(path, W=1920, H=1080):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    if im is None: return np.zeros((H, W, 3), np.uint8)
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    if im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    return im


def save(path, rgb):
    cv2.imwrite(path, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])


def typed(s, t0, t1, t):
    """characters of s revealed linearly between t0 and t1"""
    if t <= t0: return ''
    n = int(round(len(s) * clamp((t - t0) / max(t1 - t0, 1e-3))))
    return s[:n]


def words_typed(words, t):
    """words = [(t_start, t_end, 'word')]: each word types across its own spoken time; returns the visible string"""
    out = []
    for i, (a, b, w) in enumerate(words):
        if t < a: break
        sp = (' ' if i < len(words) - 1 else '')
        out.append(typed(w, a, min(b, a + 0.06 * len(w) + 0.05), t) + (sp if t >= b else ''))
    return ''.join(out)
