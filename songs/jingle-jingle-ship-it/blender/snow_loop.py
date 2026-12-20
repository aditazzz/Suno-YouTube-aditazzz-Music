"""snow_loop.py: falling snow as soft flakes with depth (her "fluffier snow throughout the film"): a seamless RGBA loop to lay over the street and bench
plates. Three depth layers: near flakes big, soft and out of focus (bokeh discs), mid flakes round and soft, far flakes small; each falls at a speed
that goes with its size and sways a little. Every flake travels a whole number of frame heights per loop, so frame N wraps to frame 0 exactly.
  .venv/bin/python cast_v2_work/snow/snow_loop.py <out dir> [frames=72] [W=1920] [H=1080]
Out: snow_000.png ... (white flakes, straight alpha), preview.jpg (frame 0 over the night blue)."""
import sys, os, math
import numpy as np
from PIL import Image
out = sys.argv[1]; NF = int(sys.argv[2]) if len(sys.argv) > 2 else 72; W = int(sys.argv[3]) if len(sys.argv) > 3 else 1920; H = int(sys.argv[4]) if len(sys.argv) > 4 else 1080
os.makedirs(out, exist_ok=True); rng = np.random.default_rng(12)
layers = [  # count, radius px (core), softness (blur sigma px), alpha, cycles of the frame height per loop, sway px
    (26, (14, 24), (7, 11), (.20, .34), 3, 40),     # near: big out-of-focus discs
    (150, (4.0, 7.0), (1.4, 2.4), (.55, .80), 2, 22),  # mid: round soft flakes
    (420, (1.6, 3.0), (.8, 1.2), (.40, .65), 1, 10),   # far: small flakes
]
F = []
for (n, rr, ss, aa, cyc, sw) in layers:
    for i in range(n):
        F.append(dict(x=rng.uniform(0, W), y0=rng.uniform(0, H), r=rng.uniform(*rr), s=rng.uniform(*ss), a=rng.uniform(*aa), cyc=cyc * (1 if rng.random() < .7 else 2) if cyc > 1 else cyc,
                      sw=rng.uniform(.4, 1.0) * sw, ph=rng.uniform(0, 2 * math.pi), sk=rng.integers(1, 3), drift=rng.uniform(-.25, .25)))
stamps = {}
def stamp(r, s):
    key = (round(r, 1), round(s, 1))
    if key not in stamps:
        R = int(math.ceil(r + 3 * s)) + 1; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; d = np.sqrt(xx ** 2 + yy ** 2)
        a = np.clip((r - d) / max(s, .6) + .5, 0, 1)                                        # a disc with a soft edge
        g = np.exp(-(d ** 2) / (2 * (r * .55 + s) ** 2)); a = np.maximum(a * (.55 + .45 * g), 0)      # fuller in the middle: fluffy, not a ring
        stamps[key] = (a / a.max()).astype(np.float32)
    return stamps[key]
for f in range(NF):
    t = f / NF; A = np.zeros((H, W), np.float32)
    for fl in F:
        y = (fl['y0'] + fl['cyc'] * (H + 80) * t) % (H + 80) - 40
        x = (fl['x'] + fl['sw'] * math.sin(2 * math.pi * (fl['sk'] * t) + fl['ph']) + fl['drift'] * 0) % W
        st = stamp(fl['r'], fl['s']); R = st.shape[0] // 2; xi, yi = int(round(x)), int(round(y))
        x0, x1, y0, y1 = xi - R, xi + R + 1, yi - R, yi + R + 1
        sx0, sy0 = max(0, -x0), max(0, -y0); sx1 = st.shape[1] - max(0, x1 - W); sy1 = st.shape[0] - max(0, y1 - H)
        if sx1 <= sx0 or sy1 <= sy0: continue
        a = st[sy0:sy1, sx0:sx1] * fl['a']; reg = A[max(0, y0):min(H, y1), max(0, x0):min(W, x1)]
        reg[:] = 1 - (1 - reg) * (1 - a)
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., 0] = 242; rgba[..., 1] = 246; rgba[..., 2] = 255; rgba[..., 3] = np.clip(A * 255, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(out, f'snow_{f:03d}.png'), optimize=False, compress_level=3)
    if f == 0:
        bg = np.zeros((H, W, 3), np.float32); bg[:] = (18, 30, 62); al = A[..., None]; pv = bg * (1 - al) + np.array([242, 246, 255]) * al
        Image.fromarray(pv.astype(np.uint8)).resize((W // 2, H // 2)).save(os.path.join(out, 'preview.jpg'), quality=88)
print('snow loop', NF, 'frames', W, 'x', H, '->', out)
