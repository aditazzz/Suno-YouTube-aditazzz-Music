"""refine_B2 compositor (venv python): section B 1611-2426 for Cut 2 -> build/cut2/seg/B (only the frames this worker re-makes; 2427-2480 stay Cut 1's,
which already match C's town). Built on cut1_B's compB_cut (V3's compB underneath), with two moments redone (ChatGPT #7, "pasted on"):
  - the story ring (65.15-66.25): the ring round the wheel is now REAL light in the render (cutB2.py); the wheel still shrinks into the first circle
    of the stories row, but there is no white band: the live drive stays behind, darkened and softened, and the next four stories (the new posts
    a04 b03 a05 b05) sit in it with the same gradient ring, their light spilling softly onto the frame
  - the carousel (69.62-70.40): no white card or gap: the salt flat and the coast are full frames swiped sideways with real horizontal motion
    blur at the swipe speed; three small light dots on the road line mark the carousel
    python compB2.py [--frames a-b] [--force] [--sheet a,b,c...]"""
import os, sys, math
CUT = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/cut1/work/B'
B2 = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/cut2/work/B2'
SEG = os.environ.get('B2_SEG') or '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/cut2/seg/B'
POSTS = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/feed2/posts'
sys.path.insert(0, CUT)
_argv = sys.argv; sys.argv = [sys.argv[0]]
import compB_cut as CC
sys.argv = _argv
CB = CC.CB; T = CB.T
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = CB.W, CB.H
_load = CC._load
FR2 = os.environ.get('B2_FR') or os.path.join(B2, 'frames')
def main(fr, env=None):
    c = []
    if env: c += [os.path.join(FR2, 'main_' + env, f'{fr:05d}.jpg')]
    elif not (2420 <= fr <= 2426): c += [os.path.join(FR2, 'main', f'{fr:05d}.jpg')]      # 2420-2426 main = the town (Cut 1's)
    for p in c:
        if os.path.exists(p) and os.path.getsize(p) > 1000: return _load(p)
    if '--strict' in sys.argv and not (env == 'town' or 2420 <= fr <= 2426 or fr >= 2427): raise FileNotFoundError(f'B2 frame {fr} {env}')
    return CC.main(fr, env)
CB.main = main

# ------------------------------------------------------------------ the stories row
def _ring_img(r_out, width, gap, rot_deg, ss=4):
    """an RGBA ring: angular gradient orange -> pink -> violet (as the 3D ring), outer radius r_out px"""
    n = int(2 * r_out * ss + 4); c = n / 2.0
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); d = np.hypot(xx - c, yy - c) / ss
    ang = (np.degrees(np.arctan2(yy - c, xx - c)) + rot_deg) % 360.0 / 360.0
    f = np.abs((ang + 0.125) % 1.0 * 2.0 - 1.0)[..., None]
    A = np.array([1.0, 0.62, 0.12]); P = np.array([1.0, 0.10, 0.42]); V = np.array([0.62, 0.10, 1.0])
    col = np.where(f < 0.5, A + (P - A) * (f / 0.5), P + (V - P) * ((f - 0.5) / 0.5))
    a = ((d <= r_out) & (d >= r_out - width)).astype(np.float32)
    rgba = np.concatenate([col * 255.0, a[..., None] * 255.0], -1).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA').resize((int(2 * r_out + 1), int(2 * r_out + 1)), Image.LANCZOS)
_POST_CACHE = {}
def _post_disc(pid, r, ss=4):
    k = (pid, r)
    if k in _POST_CACHE: return _POST_CACHE[k]
    im = Image.open(os.path.join(POSTS, pid + '.png')).convert('RGB'); w, h = im.size; s = int(w * 0.86); cx, cy = w // 2, int(h * {'a04': 0.60, 'b03': 0.72, 'a05': 0.52, 'b05': 0.66}.get(pid, 0.55))
    crop = im.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((2 * r * ss, 2 * r * ss), Image.LANCZOS)
    m = Image.new('L', (2 * r * ss, 2 * r * ss), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r * ss - 1, 2 * r * ss - 1), fill=255)
    out = Image.new('RGBA', (2 * r * ss, 2 * r * ss)); out.paste(crop, (0, 0), m)
    out = out.resize((2 * r, 2 * r), Image.LANCZOS); _POST_CACHE[k] = out; return out
ROW = ['a04', 'b03', 'a05', 'b05']
def ring(fr, M):
    t = fr / T.FPS; a = T.smooth(T.T_RING0, T.T_RING0 + 0.47, t) - T.smooth(T.T_RING1 - 0.40, T.T_RING1, t)
    if a <= 0.001: return M
    a = T.ease_io(a); r0 = float(os.environ.get('B2_R0', '520')); r1 = float(os.environ.get('B2_R1', '124'))   # r0 inside the frame's half-height: no straight frame edge in the circle
    slot = np.array([288.0, H / 2.0]); sp = float(os.environ.get('B2_SP', '330'))
    s = (r1 / r0) ** a; P = np.array([W / 2, H / 2]) * (1 - a) + slot * a
    Aff = np.array([[s, 0, P[0] - s * W / 2], [0, s, P[1] - s * H / 2], [0, 0, 1.0]])
    Ms, u, v = CB.warp(M, Aff)
    inrect = ((u >= 0) & (u < W) & (v >= 0) & (v < H)).astype(np.float32)
    d = np.hypot(CB.XX - P[0], CB.YY - P[1]); circ = 1 - CB.sstep(r0 * s - 2, r0 * s + 2, d)
    aw = T.smooth(0.0, 0.55, a); keep = (inrect * circ)[..., None]
    # the live drive stays behind: the same frame, softening and darkening as the wheel shrinks (no white band, no rectangle edge)
    pil = Image.fromarray(np.clip(M, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=2 + 16 * aw))
    bg = M * (1 - aw) + np.asarray(pil, np.float32) * (1 - 0.58 * aw) * aw
    out = bg * (1 - keep) + Ms * keep
    ta = T.smooth(0.45, 0.95, a)
    if ta > 0:
        rr = int(r1 * 0.86); ring_r = r1; img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        rot = math.degrees(T.macro_angle(t)) * 0.0
        rg0 = _ring_img(ring_r, 7, 0, rot); lay.alpha_composite(rg0, (int(slot[0] - ring_r), int(slot[1] - ring_r))); glow.alpha_composite(rg0, (int(slot[0] - ring_r), int(slot[1] - ring_r)))
        for k, pid in enumerate(ROW):
            cx = slot[0] + (k + 1) * sp + (1 - ta) * 60.0 * (k + 1); cy = slot[1]
            rg = _ring_img(ring_r, 7, 0, rot)
            lay.alpha_composite(rg, (int(cx - ring_r), int(cy - ring_r)))
            disc = _post_disc(pid, rr); lay.alpha_composite(disc, (int(cx - rr), int(cy - rr)))
            glow.alpha_composite(rg, (int(cx - ring_r), int(cy - ring_r)))
        la = np.asarray(lay, np.float32); al = la[..., 3:4] / 255.0 * ta
        g = np.asarray(glow.filter(ImageFilter.GaussianBlur(28)), np.float32); ga = g[..., 3:4] / 255.0
        base = np.asarray(img, np.float32)[..., :3] + g[..., :3] * ga * 0.55 * ta              # the rings' light on the frame behind
        out = base * (1 - al) + la[..., :3] * al
    return out

# ------------------------------------------------------------------ the carousel: a full-frame swipe with real motion blur
def _hblur(img, L):
    L = int(round(L))
    if L < 2: return img
    h = L // 2; pad = np.pad(img, ((0, 0), (h, L - h), (0, 0)), mode='edge')
    c0 = np.concatenate([np.zeros((img.shape[0], 1, img.shape[2])), np.cumsum(pad, axis=1, dtype=np.float64)], axis=1)
    return ((c0[:, L:L + W] - c0[:, 0:W]) / L).astype(np.float32)
def carousel(fr):
    t = fr / T.FPS; uu = lambda tt: T.ease_io((tt - 69.70) / 0.51)
    u = uu(t); du = (uu(t + 0.5 / T.FPS) - uu(t - 0.5 / T.FPS))                     # swipe per frame (of the width)
    dip = math.sin(math.pi * T.clamp((t - T.T_CAR0) / (T.T_CAR1 - T.T_CAR0)))
    A = main(fr, 'salt' if fr >= 2100 else None); B = main(fr, None if fr >= 2100 else 'coast')
    off = u * W; xs = np.arange(W, dtype=np.float32)
    srcA = np.clip(xs + off, 0, W - 1).astype(np.int32); srcB = np.clip(xs + off - W, 0, W - 1).astype(np.int32)
    out = np.where((xs + off < W)[None, :, None], A[:, srcA], B[:, srcB]).astype(np.float32)
    out = _hblur(out, abs(du) * W * 0.5)                                            # shutter 0.5 of the swipe's travel
    if dip > 0.02:                                                                  # three small lights on the road line: the carousel's dots
        img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); gl = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(gl)
        cy = int(H * 0.935)
        for k in range(3):
            act = (k == 0 and u < 0.5) or (k == 1 and u >= 0.5); r = 7 if act else 5; cx = W / 2 + (k - 1) * 26
            col = (170, 120, 255) if act else (150, 150, 158); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
        g = np.asarray(gl, np.float32); gb = np.asarray(gl.filter(ImageFilter.GaussianBlur(6)), np.float32)
        out = np.maximum(out, g * dip) + gb * 0.6 * dip
    return out
CB.ring = ring; CB.carousel = carousel

def have(fr):
    try:
        if 2089 <= fr <= 2112:
            main(fr, 'salt' if fr >= 2100 else None); main(fr, None if fr >= 2100 else 'coast')
        elif 2414 <= fr <= 2426:
            main(fr, None if fr <= 2419 else 'coast'); main(fr, 'town' if fr <= 2419 else None)
        else: main(fr)
        return True
    except FileNotFoundError: return False
def mine(fr):
    """True when this worker's own render exists for the frame (only those frames go to cut2/seg)"""
    if 2089 <= fr <= 2112: need = [('salt' if fr >= 2100 else None), (None if fr >= 2100 else 'coast')]
    elif 2420 <= fr <= 2426: need = ['coast']
    else: need = [None]
    return all(os.path.exists(os.path.join(FR2, 'main_' + e if e else 'main', f'{fr:05d}.jpg')) for e in need)

if __name__ == '__main__':
    os.makedirs(SEG, exist_ok=True)
    a, b = 1611, 2426
    if '--frames' in sys.argv: a, b = map(int, sys.argv[sys.argv.index('--frames') + 1].split('-'))
    force = '--force' in sys.argv; n = skip = miss = 0
    if '--sheet' not in sys.argv:
        for fr in range(a, b + 1):
            out = os.path.join(SEG, f'{fr:05d}.jpg')
            if os.path.exists(out) and not force: skip += 1; continue
            if not mine(fr) or not have(fr): miss += 1; continue
            Image.fromarray(np.clip(CB.world(fr), 0, 255).astype(np.uint8)).save(out, quality=92); n += 1
        print('compB2', a, b, 'written', n, 'skipped (exist)', skip, 'not ready', miss, flush=True)
    else:
        fs = [int(x) for x in sys.argv[sys.argv.index('--sheet') + 1].split(',')]; cols = 4; tw = 1600 // cols; th = tw * 9 // 16; rows = (len(fs) + cols - 1) // cols
        S = Image.new('RGB', (tw * cols, th * rows), (20, 20, 20)); d = ImageDraw.Draw(S)
        for i, f in enumerate(fs):
            p = os.path.join(SEG, f'{f:05d}.jpg')
            if os.path.exists(p): S.paste(Image.open(p).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
            d.text(((i % cols) * tw + 4, (i // cols) * th + 2), f'{f} {f / 30:.1f}', fill=(255, 230, 80))
        o = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(B2, 'B2_sheet.jpg'); S.save(o, quality=86); print('sheet', o, S.size)
