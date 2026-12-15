"""CUT 2 refine_O compositor: every master frame 5931..6714 -> cut2/seg/O/#####.jpg (1920x1080, q92).
  path A (<= 6452): the Cycles set (she is IN it now: no layer) + the Claude Code session on the laptop + her phone's post (wakes 6041)
  inside   (6453..6534): the frame is the session; the 911's own vertices leave the tool output, fly to where the path-B camera sees
            them, and the car's edges join them (rear to nose)
  path B (>= 6535): the reveal, built to read as a deliberate render pass (ChatGPT: f6540 must not read as draft noise): the path
            tracer's coarse first samples arrive block by block, refine to per-pixel noise, then a denoise sweep runs along the car
            from its rear to its nose and leaves the finished frame behind it; the wireframe clears with the sweep.
            Claude's correction is a small pane (clears 6623-6631); the classifier card lands 6632, the final hit 6658; fade 6708-6714.
    .venv/bin/python comp4.py [a b] [--jobs 8] [--outdir dir] [--set set] [--proj proj.json]"""
import os, sys, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d2, ui4
from d2 import Dr, warp_onto, over, ease, clamp, lerp, font
def arg(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
PJ = json.load(open(os.path.join(HERE, 'data', arg('--proj', 'proj.json')))); PF = PJ['frames']; FA = PJ['FA']
SETD = os.path.join(HERE, 'frames', arg('--set', 'set'))
OUT = arg('--outdir') or os.path.abspath(os.path.join(HERE, '..', '..', 'seg', 'O'))       # = cut2/seg/O
F_RES = ui4.F_RES
W, H = 1920, 1080
_C = np.load(os.path.join(HERE, 'data', 'car_pts.npz')); CV = _C['v'].astype(np.float64); CE = _C['e']; CN = _C['n'].astype(np.float64)
_rs = np.random.RandomState(911)
SHOWN = json.load(open(os.path.join(HERE, 'data', 'car_pts_shown.json')))['idx']
_vox = np.unique(np.floor(CV / 0.034).astype(np.int64), axis=0, return_index=True)[1]
PI = _rs.choice(_vox, min(7000, len(_vox)), replace=False); PU = np.sort(_rs.rand(len(PI))) ** 0.85; PROW = _rs.randint(0, 4, len(PI)); PX = _rs.rand(len(PI))
_len = np.linalg.norm(CV[CE[:, 0]] - CV[CE[:, 1]], axis=1); _ok = np.where(_len > 0.03)[0]
EI = _rs.choice(_ok, min(30000, len(_ok)), replace=False); EMID = (CV[CE[EI, 0]] + CV[CE[EI, 1]]) / 2
ERANK = np.argsort(np.argsort(EMID[:, 1])) / float(len(EI))          # rear (y small) to nose
P_START, P_SPAN, P_FLY = 6457, 34, 18; W_START, W_SPAN = 6500, 33
THR = np.random.RandomState(7).rand(H // 16 + 1, W // 16)
SW0, SW1 = 6549, 6571                                                  # the denoise sweep (frames)


def cam_px(f, pts):
    pf = PF[str(f)]; c = np.array(pf['cam']); w, x, y, z = pf['q']
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    pc = (pts - c) @ R; fpx = pf['lens'] / 36.0 * W; d = np.maximum(-pc[:, 2], 1e-3)
    return np.stack([W / 2 + fpx * pc[:, 0] / d, H / 2 - fpx * pc[:, 1] / d], 1), c


def rd(folder, f):
    p = os.path.join(folder, f'{f:05d}.jpg')
    if not os.path.exists(p): return None
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    if im is None: return None
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    if im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    return im


def world(f):
    img = rd(SETD, f)
    if img is None: img = np.zeros((H, W, 3), np.uint8); img[:] = (255, 0, 255)          # a missing render shows as magenta, never as a quiet black
    pf = PF[str(f)]
    if f <= FA and all(p[2] > 0 for p in pf['screen']): img = warp_onto(img, ui4.canvas(f), pf['screen'])
    if 6041 <= f <= FA and all(p[2] > 0 for p in pf['phone']):
        img = warp_onto(img, ui4.phone_screen(), pf['phone'], alpha=clamp((f - 6040) / 3.0))
    return img


def cloud(f, fade=1.0):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, 'RGBA')
    if fade <= 0.01: return lay
    px, c = cam_px(f, CV[PI]); s = P_START + P_SPAN * PU; e = np.clip((f - s) / P_FLY, 0, 1); e = e * e * (3 - 2 * e)
    rx, _ = ui4.row_xy(min(f, P_START), 0)
    ys = np.array([ui4.row_xy(min(f, P_START), r)[1] for r in range(4)])
    sx, sy = ui4.c2f(rx + PX * 900, ys[PROW] + 30)
    x = sx + (px[:, 0] - sx) * e; y = sy + (px[:, 1] - sy) * e - 60 * np.sin(np.pi * e) * (1 - e)
    if f >= W_START:
        ex, _ = cam_px(f, CV[CE[EI].reshape(-1)]); ex = ex.reshape(-1, 2, 2)
        vis = (np.einsum('ij,ij->i', CN[EI], c - EMID) > 0) & (f >= W_START + W_SPAN * ERANK)
        al = np.clip((f - (W_START + W_SPAN * ERANK)) / 3.0, 0, 1) * fade
        for k in np.where(vis)[0]:
            d.line([tuple(ex[k, 0]), tuple(ex[k, 1])], fill=(150, 112, 255, int(120 * al[k])), width=1)
    for k in np.where(f >= s)[0]:
        r = 1.3 + 0.9 * (1 - e[k]); a = int(255 * min(1.0, e[k] / 0.35) * (0.6 + 0.4 * e[k]) * fade)
        d.ellipse([x[k] - r, y[k] - r, x[k] + r, y[k] + r], fill=(208, 184, 255, a))
    S = ui4.session()['v']; cw = ui4.char_w() * ui4.INS
    for j, i in enumerate(SHOWN[:ui4.NV]):
        a0 = int(math.ceil(ui4.V0 + j * ui4.VSTEP)) + ui4.LIFT; u = (f - a0) / 14.0
        if u < 0: continue
        tgt, _ = cam_px(f, CV[i:i + 1]); tx, ty = tgt[0]; ee = ease(u)
        if u >= 1: d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=(240, 228, 255, int(255 * fade))); continue
        rx2, ry2 = ui4.row_xy(a0, 3 if j % 2 else 2)
        for k, num in enumerate(S[j].split()[1:4]):
            x0, y0 = ui4.c2f(rx2 + ui4.char_w() * (4 + 9 * k + 3), ry2 + 30)
            xx = lerp(x0, tx, ee); yy = lerp(y0, ty, ee) - 70 * math.sin(math.pi * ee) * (1 - ee)
            d.text((xx, yy), num, font=font('mono', lerp(58, 8, ease(u * 1.5))), fill=(236, 222, 255, int(255 * fade * (1 - 0.55 * ee))), anchor='mm')
    return lay


def sweep_mask(f):
    """0 = still sampling, 1 = denoised: a soft front running along the 911 from its rear to its nose (in this frame's projection)"""
    if f < SW0: return np.zeros((H, W), np.float32), None
    if f >= SW1 + 4: return np.ones((H, W), np.float32), None
    a, _ = cam_px(f, np.array([[1.45, 4.55, 0.6]])); b, _ = cam_px(f, np.array([[1.45, -0.05, 0.6]]))     # the 911's rear, its nose
    a, b = a[0], b[0]; dv = b - a; L = np.linalg.norm(dv) + 1e-6; dv /= L
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = ((xx - a[0]) * dv[0] + (yy - a[1]) * dv[1])
    lo = min(t[0, 0], t[0, -1], t[-1, 0], t[-1, -1]); hi = max(t[0, 0], t[0, -1], t[-1, 0], t[-1, -1])
    edge = lerp(lo - 140, hi + 140, ease((f - SW0) / float(SW1 - SW0)))
    m = np.clip((edge - t) / 140.0 + 0.5, 0, 1)
    return m * m * (3 - 2 * m), (edge, t)


def sampling(f, img, under):
    """the path tracer's early passes of this frame: coarse blocks first (the viewport's first passes), then per-pixel noise that
    thins as samples accumulate (1 -> ~24 spp equivalent). Luminance noise mostly, a little chroma, rare fireflies."""
    k = f - F_RES
    spp = min(2.0 ** (k / 5.0), 3.0); b = 16 if k < 2 else 8 if k < 4 else 4 if k < 6 else 2 if k < 8 else 1     # grain holds until the sweep clears it
    rs = np.random.RandomState(f); lin = (img.astype(np.float32) / 255.0) ** 2.2
    sm = cv2.resize(lin, (W // b, H // b), interpolation=cv2.INTER_AREA) if b > 1 else lin
    kk = max(0.5, spp); g = 0.88 * rs.gamma(kk, 1.0 / kk, sm.shape[:2] + (1,)) + 0.12 * rs.gamma(kk, 1.0 / kk, sm.shape)
    fl = rs.rand(*sm.shape[:2]) < (0.004 / spp); g[fl] *= 4.0
    out = np.clip(sm * g, 0, 1) ** (1 / 2.2) * 255.0
    if b > 1: out = cv2.resize(out, (W, H), interpolation=cv2.INTER_NEAREST)
    cov = clamp((k + 1) / 5.0)
    if cov < 1:
        m = cv2.resize((THR < cov).astype(np.float32), (W, (H // 16 + 1) * 16), interpolation=cv2.INTER_NEAREST)[:H, :, None]
        out = out * m + under.astype(np.float32) * (1 - m)
    return out


def frame(f):
    if f <= FA: return world(f)
    dark = np.zeros((H, W, 3), np.uint8); dark[:] = ui4.BG
    if f <= FA + 8:                                                     # the last of the push: the screen's quad becomes the frame
        q0 = PF[str(FA)]['screen']; u = ease((f - FA) / 8.0)
        r = [ui4.c2f(0, 0), ui4.c2f(ui4.TW, 0), ui4.c2f(ui4.TW, ui4.TH), ui4.c2f(0, ui4.TH)]
        dark = warp_onto(world(FA), ui4.canvas(f), [[lerp(a[0], b[0], u), lerp(a[1], b[1], u)] for a, b in zip(q0, r)])
    if f >= F_RES:
        clean = world(f).astype(np.float32)
        m, _ = sweep_mask(f)
        if m.min() < 1.0:
            noisy = sampling(f, clean.astype(np.uint8), dark) if f < SW1 + 4 else clean
            wire = np.array(Image.alpha_composite(Image.fromarray(noisy.astype(np.uint8)).convert('RGBA'), cloud(f, 1.0)).convert('RGB')).astype(np.float32)
            img = clean * m[..., None] + wire * (1 - m[..., None])
        else: img = clean
        img = np.clip(img, 0, 255).astype(np.uint8)
    else:
        img = np.array(Image.alpha_composite(Image.fromarray(dark).convert('RGBA'), cloud(f)).convert('RGB'))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if f > FA + 8:
        lay = ui4.inside_layer(f)
        if f >= 6488:                                                    # the session's rows are gone by the reveal (they scrolled away)
            la = np.array(lay); la[..., 3] = (la[..., 3] * (1 - ease((f - 6488) / 12.0))).astype(np.uint8); lay = Image.fromarray(la)
    dr = Dr(lay); ui4.reply(dr, f); ui4.card(dr, f)
    img = np.array(Image.alpha_composite(Image.fromarray(img).convert('RGBA'), lay).convert('RGB'))
    if f >= 6708: img = (img.astype(np.float32) * (1 - ease((f - 6707) / 7.0))).astype(np.uint8)
    return img


def job(f):
    cv2.imwrite(os.path.join(OUT, f'{f:05d}.jpg'), cv2.cvtColor(frame(f), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); return f


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    nums = []
    for x in sys.argv[1:]:
        if not x.isdigit(): break
        nums.append(int(x))
    fl = arg('--list'); fs = [int(x) for x in fl.split(',')] if fl else list(range(nums[0], nums[1] + 1)) if len(nums) == 2 else list(range(5931, 6715))
    with Pool(int(arg('--jobs', '8'))) as p:
        for i, f in enumerate(p.imap_unordered(job, fs, chunksize=4)):
            if i % 100 == 0: print('comp', i, '/', len(fs), flush=True)
    print('COMP DONE', len(fs), 'frames ->', OUT)
