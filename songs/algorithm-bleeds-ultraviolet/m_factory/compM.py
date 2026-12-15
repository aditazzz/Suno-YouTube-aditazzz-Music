"""cut1 (Dec 10): copy of animatic3/work/M/compM.py; HERE = cut1/work/M, so frames/m<tag> and data/ are cut1's and OUT defaults to
cut1/seg/M; done frames are skipped (resumable, safe behind the render chain); JPG q92.
Section M composite: frames/m<tag>/#####.jpg (Blender, any size) -> A3/seg/M/#####.jpg (1920x1080), every frame 4731-5236.
    python compM.py [a b] [--tag x] [--out dir] [--jobs n]
The only 2D layer is the first third of a second: section D ends (f4730) on the display's tach hub, centred, 352 px in radius, needle up
to the right on a (13,14,18) field. Here that hub sits on this engine's crank pulley (projected from the render camera), in the display's
own colours; on rev 1 the needle falls back to zero and the hub closes into the pulley's centre while the lights come up. No dissolve:
the hub and needle are drawn opaque and change shape, they never fade."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); A3 = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[1:]
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
nums = [int(x) for x in argv if x.isdigit()][:2]
A, B = (nums + [4731, 5236])[:2] if len(nums) == 2 else (4731, 5236)
SRC = os.path.join(HERE, 'frames', 'm' + arg('--tag', '')); OUT = arg('--out', os.path.join(A3, 'seg', 'M')); os.makedirs(OUT, exist_ok=True)
ST = json.load(open(os.path.join(HERE, 'data', 'm_state.json'))); CUES = json.load(open(os.path.join(HERE, 'data', 'm_cues.json')))['cues']
T_REV1 = CUES['rev1']; W, H = 1920, 1080; SS = 2
BG = (13, 14, 18); RINGS = ((1.0, (150, 150, 154)), (0.86, (205, 205, 209)), (0.55, (170, 170, 174)), (0.25, (40, 40, 44))); NEEDLE = (226, 228, 232)
CAP_R = 0.06                      # metres on the pulley: 360 px at the macro distance
HUB_DUR = 0.30
def ease5(u): u = min(max(u, 0.0), 1.0); return u * u * u * (u * (u * 6 - 15) + 10)
def proj(st, p):
    c = np.array(st['cam']); f = np.array(st['look']) - c; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1.0)); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = np.array(p) - c; d = v.dot(f); fpx = st['lens'] / 36.0 * W
    return W / 2 + v.dot(r) / d * fpx, H / 2 - v.dot(u) / d * fpx, fpx / d
def hub_layer(fr):
    """RGBA layer with the display's hub + needle for this frame, or None once it has closed"""
    t = fr / 30.0; u = (t - T_REV1) / HUB_DUR
    if u >= 1.0: return None, 0.0
    u = max(u, 0.0); k = 1 - ease5(u); st = ST[str(fr)]; x, y, ppm = proj(st, st['puls'])
    R = CAP_R * ppm * k; s = R / 40.0
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    v = 0.88 * (1 - ease5(u))                                   # the needle falls from 8.8 back to 0 as the hub closes
    ang = math.pi + math.pi * v; ca, sa = math.cos(ang), math.sin(ang); tip = 270 * s; nx, ny = -sa, ca
    P = lambda px, py: ((x + px) * SS, (y + py) * SS)
    dr.polygon([P(nx * 9 * s, ny * 9 * s), P(ca * tip, sa * tip), P(-nx * 9 * s, -ny * 9 * s)], fill=(*NEEDLE, 255))
    for rr, col in RINGS:
        dr.ellipse([(x - R * rr) * SS, (y - R * rr) * SS, (x + R * rr) * SS, (y + R * rr) * SS], fill=(*col, 255))
    return lay.resize((W, H), Image.LANCZOS), u
def one(fr):
    if os.path.exists(os.path.join(OUT, '%05d.jpg' % fr)): return fr, True
    p = os.path.join(SRC, '%05d.jpg' % fr)
    if not os.path.exists(p): return fr, False
    im = Image.open(p).convert('RGB')
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    lay, u = hub_layer(fr)
    if lay is not None:
        a = np.array(im).astype(np.float32); lift = np.array(BG, np.float32) * (1 - u)            # the display's own dark field under the first frames
        a = np.maximum(a, lift); im = Image.fromarray(a.astype(np.uint8)); im.paste(lay, (0, 0), lay)
    im.save(os.path.join(OUT, '%05d.jpg' % fr), quality=92); return fr, True
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(int(arg('--jobs', '8'))) as pool: res = pool.map(one, range(A, B + 1), chunksize=8)
    miss = [f for f, ok in res if not ok]
    print('compM', A, B, 'written', sum(ok for _, ok in res), 'missing', len(miss), miss[:12])
