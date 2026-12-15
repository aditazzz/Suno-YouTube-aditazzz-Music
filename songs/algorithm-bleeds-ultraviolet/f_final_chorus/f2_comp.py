"""refine_F2 finish: rendered frames (frames/<tag>/) -> build/cut2/seg/F2/<frame>.jpg (1920x1080, q92), with the 2D pieces:
  5237-5249  the hall goes dark: M's last frame (cut2 if landed, else cut1) loses its light banks back to front, into our render
  5293-5311  the feed pull: an ECU of her feed (the approved cards) pulled down; the refresh spinner fills blade by blade
  5330-5342  "FEED": the refresh spinner fills the frame over the wheel (our render) and dissolves into the spokes
  5917-5930  "market": the world recedes into a post: the frame shrinks into the image of a card in the feed (hard cut to O at 5931)
Usage: .venv/bin/python3 f2_comp.py <frames dir> [--out DIR] [--only a-b] [--res W]
"""
import sys, os, math, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
argv = sys.argv[1:]
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
SRC = argv[0]; OUT = arg('--out', os.path.join(B, 'cut2', 'seg', 'F2')); os.makedirs(OUT, exist_ok=True)
W = int(arg('--res', '1920')); H = W * 9 // 16; S = W / 1920.0
CARDS = os.path.join(B, 'feed2', 'cards')
def ss(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def load(p, size=(W, H)): return Image.open(p).convert('RGB').resize(size, Image.LANCZOS)
def src(f): return os.path.join(SRC, f'{f:05d}.jpg')

def m_last():
    for p in (os.path.join(B, 'cut2', 'seg', 'M', '05236.jpg'), os.path.join(B, 'cut1', 'seg', 'M', '05236.jpg')):
        if os.path.exists(p): return p
M_LAST = m_last()
HUB = None                                                        # the rear wheel's hub on screen at 5330-5342 (1920 px), from f2.py --hub
_hp = os.path.join(HERE, 'hub_5336.txt')
if os.path.exists(_hp): HUB = tuple(float(v) for v in open(_hp).read().split()[:2])

def spinner(r, blades_on, alpha=1.0, rot=0.0, col=(142, 142, 147), trail=True):
    """the pull-to-refresh spinner: 10 rounded blades; blades_on (0..10, fractional) show in order; RGBA, size 2r+4"""
    n = 10; sz = int(2 * r + 6); im = Image.new('RGBA', (sz * 4, sz * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = sz * 2
    for i in range(n):
        vis = min(1.0, max(0.0, blades_on - i))
        if vis <= 0: continue
        a = rot + i * 2 * math.pi / n - math.pi / 2
        fade = (0.35 + 0.65 * (i + 1) / n) if trail else 1.0
        w_ = 0.17 * r * 4; r0, r1 = 0.52 * r * 4, r * 4
        p0 = (c + math.cos(a) * r0, c + math.sin(a) * r0); p1 = (c + math.cos(a) * r1, c + math.sin(a) * r1)
        al = int(255 * alpha * vis * fade)
        d.line([p0, p1], fill=(*col, al), width=max(1, int(w_)))
        for p in (p0, p1): d.ellipse([p[0] - w_ / 2, p[1] - w_ / 2, p[0] + w_ / 2, p[1] + w_ / 2], fill=(*col, al))
    return im.resize((sz, sz), Image.LANCZOS)

# ---------------------------------------------------------------------------------------- the feed ECU (shared by the pull and the end)
SCR_W = int(1180 * S); SCR_X = (W - SCR_W) // 2                       # the screen: 860 px wide, centred, taller than the frame
CARD_H = int(SCR_W * 1885 / 1080)
FEED = ['a01', 'b03', 'c07', 'a04', 'b05']
_cards = {}
def card(k):
    if k not in _cards: _cards[k] = Image.open(os.path.join(CARDS, k + '.png')).convert('RGB').resize((SCR_W, CARD_H), Image.LANCZOS)
    return _cards[k]
def land_card(k, img=None):
    """a landscape post: the card's header and footer around a 16:9 image (as the feed shows a landscape post)"""
    c_ = card(k); hy0, hy1 = int(140 / 1885 * CARD_H), int(1490 / 1885 * CARD_H); ih = int(SCR_W * 9 / 16)
    out = Image.new('RGB', (SCR_W, hy0 + ih + (CARD_H - hy1)), (255, 255, 255))
    out.paste(c_.crop((0, 0, SCR_W, hy0)), (0, 0)); out.paste(c_.crop((0, hy1, SCR_W, CARD_H)), (0, hy0 + ih))
    if img is not None: out.paste(img.resize((SCR_W, ih), Image.LANCZOS), (0, hy0))
    return out, hy0, ih
def phone_ecu(pull, blades, backdrop, rot=0.0, first='a01', top=None, img_override=None, land=False):
    """the top of her feed, very close: pull = px the content is dragged down; blades = spinner fill; top = y of the first card's top"""
    canvas = backdrop.copy()
    bez = int(26 * S); rad = int(70 * S)
    body = Image.new('RGBA', (SCR_W + 2 * bez, H * 2), (0, 0, 0, 0)); bd = ImageDraw.Draw(body)
    bd.rounded_rectangle([0, 0, SCR_W + 2 * bez - 1, H * 2 - 1], radius=rad + bez, fill=(10, 10, 12, 255), outline=(58, 58, 62, 255), width=max(1, int(2 * S)))
    y_screen = int(-0.02 * H) if top is None else top - int(150 * S)
    scr = Image.new('RGB', (SCR_W, H * 2), (255, 255, 255)); y0 = int(150 * S) + int(pull)
    order = [first] + [k for k in FEED if k != first]
    y = y0
    for k in order:
        if land and k == first: c_, _, _ = land_card(k, img_override)
        else: c_ = card(k).copy()
        scr.paste(c_, (0, y)); y += c_.height + int(10 * S)
        if y > H * 2: break
    if blades > 0 and pull > 20 * S:
        sp = spinner(30 * S, blades, alpha=min(1.0, pull / (60 * S)), rot=0.0, col=(120, 120, 126))
        cy = int(150 * S) + int(pull) // 2; scr.paste(sp, (SCR_W // 2 - sp.width // 2, cy - sp.height // 2), sp)
    mask = Image.new('L', (SCR_W, H * 2), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, SCR_W - 1, H * 2 - 1], radius=rad, fill=255)
    body.paste(scr, (bez, bez), mask)
    if rot: body = body.rotate(rot, resample=Image.BICUBIC, expand=False)
    canvas.paste(body, (SCR_X - bez, y_screen - bez), body)
    # glass: a soft diagonal sheen and a falloff toward the frame edges (shallow focus)
    g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
    for i in range(0, W + H, max(1, int(6 * S))):
        v = int(14 * math.exp(-((i - 0.62 * (W + H)) / (0.12 * (W + H))) ** 2)); gd.line([(i, 0), (i - H, H)], fill=v, width=max(1, int(6 * S)))
    canvas = Image.composite(Image.new('RGB', (W, H), (255, 255, 255)), canvas, g)
    return canvas, y_screen

def finish_frame(f):
    out = os.path.join(OUT, f'{f:05d}.jpg')
    if 5237 <= f <= 5249 and M_LAST:                             # the hall goes dark
        t = (f - 5237) / 13.0; m = load(M_LAST).astype if False else np.asarray(load(M_LAST)).astype(np.float32)
        r = np.asarray(load(src(f))).astype(np.float32) if os.path.exists(src(f)) else np.asarray(load(src(5250))).astype(np.float32)
        yy = np.linspace(0, 1, H)[:, None, None]; xx = np.abs(np.linspace(-1, 1, W))[None, :, None]
        top = 1 - np.clip((yy - 0.30) / 0.22, 0, 1); side = np.clip((xx - 0.40) / 0.30, 0, 1) * (1 - top)
        rest = np.clip(1 - top - side, 0, 1)
        banks = 1.0 - 0.88 * (ss((t - 0.00) / 0.2) * top + ss((t - 0.2) / 0.2) * side + ss((t - 0.4) / 0.2) * rest)
        banks = np.clip(banks, 0.12, 1.0)
        a = ss((t - 0.45) / 0.55)
        img = m * banks * (1 - a) + r * a
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out, quality=92); return
    if 5293 <= f <= 5311:                                         # the feed pull (the guitar fills the spinner)
        bk = load(src(5292)) if os.path.exists(src(5292)) else Image.new('RGB', (W, H), (6, 6, 8))
        bk = bk.filter(ImageFilter.GaussianBlur(18 * S)).point(lambda v: int(v * 0.55))
        t = (f - 5293) / 18.0
        pull = (300 * S) * ss(t / 0.75) - (300 * S) * 0.6 * ss((t - 0.9) / 0.1)
        blades = 10.0 * ss(t / 0.95)
        im, _ = phone_ecu(pull, blades, bk, rot=-1.2)
        im.save(out, quality=92); return
    if 5330 <= f <= 5342:                                         # FEED: the spinner fills the frame and becomes the wheel
        base = load(src(f)); t = (f - 5330) / 12.0
        r = (220 + 300 * ss(t)) * S; rot = (1 - ss(t)) * 1.6
        sp = spinner(r, 10.0, alpha=1.0 - ss((t - 0.35) / 0.65), rot=rot, col=(236, 236, 240), trail=False)
        hx, hy = HUB if HUB else (W // 2, H // 2)
        base.paste(sp, (int(hx * S) - sp.width // 2, int(hy * S) - sp.height // 2), sp)
        base.save(out, quality=92); return
    if 5917 <= f <= 5930:                                         # market: the world recedes into a (landscape) post in her feed
        t = ss((f - 5917) / 13.0); live = load(src(f))
        bk = Image.new('RGB', (W, H), (4, 4, 6))
        ui, ys = phone_ecu(0, 0, bk, rot=0.0, first='c03', top=int(0.16 * H), land=True)
        _, hy0, ih = land_card('c03'); iy0 = ys + int(150 * S) + hy0
        T = (SCR_X, iy0, SCR_X + SCR_W, iy0 + ih)                  # the post's image rect in the final layout (16:9)
        z = 1.0 / (1 + (SCR_W / W - 1) * t) if False else (W / SCR_W) * (1 - t) + 1.0 * t
        tcx, tcy = (T[0] + T[2]) / 2, (T[1] + T[3]) / 2
        rcx, rcy = W / 2 + (tcx - W / 2) * t, H / 2 + (tcy - H / 2) * t
        rw, rh = SCR_W * z, ih * z; Rr = (rcx - rw / 2, rcy - rh / 2, rcx + rw / 2, rcy + rh / 2)
        crop = live.resize((max(1, int(rw)), max(1, int(rh))), Image.LANCZOS)
        uz = ui.resize((max(1, int(W * z)), max(1, int(H * z))), Image.LANCZOS)
        frame = Image.new('RGB', (W, H), (4, 4, 6)); frame.paste(uz, (int(rcx - tcx * z), int(rcy - tcy * z)))
        frame.paste(crop, (int(Rr[0]), int(Rr[1])))
        frame.save(out, quality=92); return
    Image.open(src(f)).convert('RGB').resize((W, H), Image.LANCZOS).save(out, quality=92)

if __name__ == '__main__':
    a, b = (int(x) for x in arg('--only', '5237-5930').split('-'))
    done = 0; miss = []
    for f in range(a, b + 1):
        need = src(f) if not (5293 <= f <= 5311) else src(5292)
        if not os.path.exists(need) and not (5237 <= f <= 5249 and os.path.exists(src(5250))): miss.append(f); continue
        finish_frame(f); done += 1
    print('F2 comp: wrote', done, 'frames to', OUT, '| missing source', len(miss), (miss[:5], miss[-5:]) if miss else '', '| M join from', M_LAST, flush=True)
