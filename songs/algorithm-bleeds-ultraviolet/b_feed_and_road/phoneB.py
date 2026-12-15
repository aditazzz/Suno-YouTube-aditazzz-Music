"""notes_B (Dec 13, her Cut 2 notes + Astra): the phone shot's readable posts. Built on refine_B1's compB1 (+ fix_DBC), venv python.
  1362-1419  the wheel Reel holds its label "watching it spin is cheaper than buying it" (the first flick moves from 1398 to 1417)
  1419-1494  ONE flick straight to the dealership post (no stop on its header): it lands on the 1431 bar ("purple race car") framed on
             the photo's cars + the action row + the caption, the caption one Dynamic-Type step larger (17 -> 19 pt), held to 1485;
             then the original fling into Explore, compressed into 1486-1494 so 1494 is the original's own state (1495 on untouched)
  The feed scrolls with a vertical motion blur (the UI used to jump 100-500 px a frame in a flick).
    python phoneB.py --frames a-b [--out dir] [--sheet name f,f,...]"""
import os, sys
B1 = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/cut2/work/B1'
sys.path.insert(0, B1)
_argv = sys.argv; sys.argv = [sys.argv[0]]
import compB1 as P
sys.argv = _argv
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import uniform_filter1d
CB, U, T = P.CB, P.U, P.T
W, H = CB.W, CB.H
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- the feed: retimed flicks, larger captions
F1_DOWN = float(os.environ.get('NB_F1', '1417')) / 30.0         # first flick (V3: 46.62 = 1398.6)
F1_DRAG = 0.12; F1_D = 500.0                                    # a longer, quicker drag so the glide settles by the bar (1431)
OFF_C = 938.0                                                   # the dealership post's stop (as fix_DBC's stop C)
FLING = U.UI_FLICKS[2]                                          # (49.32, 49.40, 420, 5884): the original fling
U.UI_FLICKS = [(F1_DOWN, F1_DOWN + F1_DRAG, F1_D, OFF_C), FLING]

CAP_PT = float(os.environ.get("NB_CAP", "19")); CAP_LS = 23.0; TIME_DY = 54.0
# V3's post (uiB.post), compiled again in uiB's own namespace with the caption block one text-size step up (Instagram follows iOS
# Larger Text): 19 pt, 23.5 pt lines, Instagram's grey '... more' when a caption runs past two lines, the time line under it, all inside
# the same 68 pt block (every post sits exactly where it did, so the fling is unchanged)
_usrc = open(os.path.join(P.V3, 'uiB.py')).read()
_pa = _usrc.index('def post(img, ss, i, top, fr, play0):'); _pb = _usrc.index('\ndef chrome(')
_psrc = _usrc[_pa:_pb]
_old_meta = _psrc[_psrc.index("    fb = font('Inter-SemiBold.otf', 17 * ss)"):]
_new_meta = """    fb = font('Inter-SemiBold.otf', NB_CAP_PT * ss); fr_ = font('Inter-Regular.otf', NB_CAP_PT * ss)
    hw = d.textlength(p['h'] + ' ', font=fb) / ss
    d.text((P(14), P(y + 12)), p['h'], font=fb, fill=BLACK, anchor='lm')
    lines = wrap(d, p['cap'], fr_, P(W - 28), P(hw)); NB_FITREC.setdefault(p['h'] + '|' + p['cap'][:20], len(lines))
    if len(lines) > 2:
        ln2, ind2 = lines[1]; more = '\\u2026 more'; mw = d.textlength(' ' + more, font=fr_)
        while ln2 and d.textlength(ln2, font=fr_) + ind2 + mw > P(W - 28): ln2 = ln2.rsplit(' ', 1)[0] if ' ' in ln2 else ln2[:-1]
        lines = [lines[0], (ln2, ind2)]
        d.text((P(14) + ind2 + d.textlength(ln2 + ' ', font=fr_), P(y + 12 + NB_CAP_LS)), more, font=fr_, fill=GREY, anchor='lm')
    for k, (ln, ind) in enumerate(lines[:2]):
        d.text((P(14) + ind, P(y + 12 + k * NB_CAP_LS)), ln, font=fr_, fill=BLACK, anchor='lm')
    d.text((P(14), P(y + NB_TIME_DY)), p['ago'], font=font('Inter-Regular.otf', 13.5 * ss), fill=GREY, anchor='lm')
"""
_psrc = _psrc.replace(_old_meta, _new_meta).replace('def post(img, ss, i, top, fr, play0):', 'def post_nb(img, ss, i, top, fr, play0):', 1)
NB_FIT = {}
U.__dict__.update(NB_CAP_PT=CAP_PT, NB_CAP_LS=CAP_LS, NB_TIME_DY=TIME_DY, NB_FITREC=NB_FIT)
exec(compile(_psrc, 'post_nb', 'exec'), U.__dict__)
U.post = U.post_nb

# ---------------------------------------------------------------- framing (her camera + 2D), as compB1 with notes_B's stops
P.CZ_A, P.CZ_B = F1_DOWN, 1431 / 30.0                           # the camera eases from the Reel hold to the post framing during the flick
P.HOLDC_W = float(os.environ.get('NB_HOLDW', '1100'))           # px: the screen at the post (cars + action row + caption + time line)
P.HOLDC_Y = float(os.environ.get('NB_HOLDY', '535'))            # pt: the UI row at the frame's centre (band ~385-728)
P.HR_A, P.HR_B, P.HR_REF = 1412, 1486, 1460                     # her layer from 1460 (thumb at rest) until the fling
HOLD_END = int(os.environ.get('NB_HOLDEND', '1486'))            # first frame of the (compressed) fling
FL_A0 = 1479.6                                                  # the original fling's first frame (49.32 s)
FL_B = 1494                                                     # the compressed fling meets the original state here

def src_of(fr):
    """output frame -> the original phone-shot frame it shows (only the fling is retimed)"""
    if fr < HOLD_END or fr >= FL_B: return None
    c = (HOLD_END - FL_A0) / float((FL_B - HOLD_END) ** 2)
    s = FL_B - (FL_B - fr) - c * (FL_B - fr) ** 2
    return int(round(max(s, FL_A0)))

# the UI blur: the scroll speed (pt per frame) at the time the UI is drawn
def scroll_speed(t):
    return abs(U.ui_off(t + 0.5 / 60.0) - U.ui_off(t - 0.5 / 60.0)) * 30.0 / 30.0 * 1.0   # pt per 1/60 s around t... (x2 = per frame)
BLUR_SHUTTER = 0.5
NB_BLURK = [1.0]
_screen_v3 = U.screen
def screen_blur(fr, ss=4.0):
    im = _screen_v3(fr, ss); t = fr / T.FPS
    if t >= T.T_MORPH0: return im
    sp = abs(U.ui_off(t + 1 / 120.0) - U.ui_off(t - 1 / 120.0)) * 60.0 / T.FPS       # pt per frame
    L = int(round(sp * BLUR_SHUTTER * ss * NB_BLURK[0]))
    if L < 3: return im
    a = uniform_filter1d(np.asarray(im, np.float32), size=L, axis=0, mode='nearest')
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
U.screen = screen_blur

# ---------------------------------------------------------------- frames
# compB1.phone with three separate clocks: hf = her render frame (float: the glass corners are interpolated), uf = the UI's frame,
# ts = the 2D camera's time; everything else (her-layer swap, thumb-off-the-glass) stays on the output frame
_src = open(os.path.join(B1, 'compB1.py')).read()
_a = _src.index('def phone(fr):'); _b = _src.index('\nFH_T = T.T_HAND')
_ph = _src[_a:_b]
_ph = _ph.replace('def phone(fr):', 'def phone_nb(fr, hf=None, uf=None, ts=None):\n    hf = fr if hf is None else hf; uf = fr if uf is None else uf; hi = int(round(hf))', 1)
_ph = _ph.replace('t = fr / T.FPS;', 't = fr / T.FPS if ts is None else ts;', 1)
_ph = _ph.replace('Q = Ph * (1 - w) + np.array([W / 2, H / 2]) * w', 'Q = Ph * (1 - w) + NB_CENTER[0] * w', 1)
_ph = _ph.replace('    if fr >= T.FH:', '    if T.FH <= fr < 2000:', 1)                    # shot 2 (2163+) is all phone: no hand-off blend into the world
_ph = _ph.replace('    comp = her * (1 - m) + uiw * m', '    her = her * (1.0 - NB_DARK[0]); comp = her * (1 - m) + uiw * m', 1)
_ph = _ph.replace("f'{fr:05d}.png'", "f'{hi:05d}.png'").replace('CB.proj(fr)', 'CB.proj(hf)').replace('U.screen(fr, SS)', 'U.screen(uf, SS)')
assert _ph.count('hi:05d') == 3 and _ph.count('CB.proj(hf)') == 2 and 'U.screen(uf, SS)' in _ph
exec(compile(_ph, 'phone_nb', 'exec'), P.__dict__)
phone_nb = P.__dict__['phone_nb']
_proj0 = CB.proj
def proj_f(x):
    if float(x).is_integer(): return _proj0(int(x))
    a = int(np.floor(x)); u = float(x) - a; pa = _proj0(a); pb = _proj0(a + 1)
    return dict(pa, screen=[[ca * (1 - u) + cb * u for ca, cb in zip(qa, qb)] for qa, qb in zip(pa['screen'], pb['screen'])])
CB.proj = proj_f
P.NT_B = 1491                                                   # thumb kept off the glass through output 1491 (= the original 1490)
HOLD_A = 1431

def clocks(fr):
    s = src_of(fr)
    if s is not None: return dict(hf=s, uf=s, ts=s / T.FPS)    # the compressed fling: the original frames' state
    if HOLD_A <= fr < HOLD_END:                                 # the hold: her drift stretched so it reaches 1479 at the fling; UI + camera before the fling
        hf = HOLD_A + (fr - HOLD_A) * (1479.0 - HOLD_A) / (HOLD_END - HOLD_A)
        u = min(fr, 1479.0); return dict(hf=hf, uf=u, ts=u / T.FPS)
    return dict(hf=fr, uf=fr, ts=fr / T.FPS)
NB_DARK = [0.0]
P.__dict__['NB_DARK'] = NB_DARK
NB_CENTER = [np.array([W / 2.0, H / 2.0])]
P.__dict__['NB_CENTER'] = NB_CENTER
DARK = float(os.environ.get('NB_DARKK', '0.32'))
def dark_of(fr):
    # her hands beside the glass, dimmer while a post is held (the screen is the light); back to the original level by the seam at 1494
    return DARK * T.smooth(1417, 1428, fr) * (1 - T.smooth(1486, 1493, fr))
def frame(fr):
    if fr >= S2_A - 3: return frame2(fr)
    NB_DARK[0] = dark_of(fr)
    s_ = src_of(fr)
    if s_ is not None:
        c = (HOLD_END - FL_A0) / float((FL_B - HOLD_END) ** 2); NB_BLURK[0] = 1 + 2 * c * (FL_B - fr)
    else: NB_BLURK[0] = 1.0
    return phone_nb(fr, **clocks(fr))

# ================================================================ shot 2 (2163-2313): back on her phone, two posts, each a bar
# the orbit and the long wheel close-up are gone; a cut on beat 115 (2163) into her feed mid-scroll, settling on @litupandsideways (a04);
# a flick landing on beat 119 (2238) to @northpoleautonews (a09); a flick to the @calipercore wheel Reel and a push into its wheel that
# dissolves into the film's own wheel macro (2306-2313), so the wheel transition into town (2314 on) is untouched
S2_A, S2_B = 2163, 2313
CARD2 = {'b07': P.uiB1.CARD['b07'], 'a04': P.uiB1.CARD['a04'], 'a09': P.uiB1.CARD['a09']}
POSTS2 = []
for pid in ('b07', 'a04', 'a09'):
    h_, cap_, n_, ago_ = CARD2[pid]; POSTS2.append(dict(h=h_, cap=cap_, n=n_, ago=ago_, clip=pid, why='Suggested for you'))
POSTS2.append(dict(U.POSTS[0]))                                  # the wheel Reel (its label too)
def media_top2(i): return U.STATUS + U.TOP + i * U.PITCH + U.HEADER   # UI y of post i's media top at off 0 (all posts 718 pt)
HOLD2_Y = float(os.environ.get('NB2_HOLDY', '480'))             # UI row at the frame centre in the holds
HOLD2_W = float(os.environ.get('NB2_HOLDW', '1250'))            # px: the screen's width in the holds (the media's joke band fills the frame)
OFF_A04 = media_top2(1) + 215.0 - HOLD2_Y                       # a04: the overlay line (60 pt) down to the lit car (370 pt), centred
OFF_A09 = media_top2(2) + 368.0 - HOLD2_Y                       # a09: the car with its bow (200 pt) down to the headline block (520 pt)
OFF_REEL = media_top2(3) + U.MEDIA / 2 - HOLD2_Y                # the Reel's wheel hub on the hold row
def ease_out3(u): u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3
def ease_in2(u): u = min(max(u, 0.0), 1.0); return u * u
def off2(fr):
    if fr < 2171: return OFF_A04 - 190.0 * (1 - ease_out3((fr - 2162.0) / 8.0))              # mid-scroll at the cut, settled by 2171
    if fr < 2229: return OFF_A04
    if fr < 2241: return OFF_A04 + (OFF_A09 - OFF_A04) * ease_out3((fr - 2229.0) / 12.0)     # 90 % there on the beat (2237.6)
    if fr < 2297: return OFF_A09
    return OFF_A09 + (OFF_REEL - OFF_A09) * ease_out3((fr - 2297.0) / 8.0)
HUB_2314 = np.array([920.0, 610.0])                              # the 3D macro's hub (2314); its rim edge ~860 px out
W_END = float(os.environ.get('NB2_WEND', '5700'))                # px: the screen's width when the Reel's rim matches the macro's
def push2(fr):
    """the out: 0 until 2300, then the push into the Reel's wheel (log-eased, accelerating)"""
    return ease_in2((fr - 2300.0) / 11.0)
DISS_A, DISS_B = 2306, 2313
BACKUP_B = os.path.join(HERE, '..', '..', 'notes', 'backup', 'B')
def orig_frame(fr):
    p = os.path.join(BACKUP_B, f'{fr:05d}.jpg')
    if not os.path.exists(p): p = os.path.join(HERE, '..', '..', 'seg', 'B', f'{fr:05d}.jpg')
    return np.asarray(Image.open(p).convert('RGB'), np.float32)

_S2 = {}
def screen2(uf, ss=4.0):
    fr = int(round(uf)); off = off2(fr)
    pf = 1356 + (fr - S2_A) * 165.0 / (S2_B - S2_A)             # the stills' slow push (uiB1) runs across the shot
    im = U.home(pf, ss, off=off)
    sp = abs(off2(fr + 0.5) - off2(fr - 0.5)) if fr >= S2_A else 0.0
    L = int(round(sp * BLUR_SHUTTER * ss))
    if L >= 3:
        a = uniform_filter1d(np.asarray(im, np.float32), size=L, axis=0, mode='nearest'); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im
_media_b1 = U.media
def media_big_reel(clip, j, big=False): return _media_b1(clip, j, big or clip == 0)

def frame2(fr):
    saved = dict(POSTS=U.POSTS, screen=U.screen, media=U.media, HR=(P.HR_A, P.HR_B), NT=(P.NT_A, P.NT_B), HC=(P.HOLDC_W, P.HOLDC_Y), CZ=(P.CZ_A, P.CZ_B))
    try:
        U.POSTS = POSTS2; U.screen = screen2; U.media = media_big_reel
        P.HR_A, P.HR_B = -100, 10 ** 6; P.NT_A, P.NT_B = 0, 10 ** 6; P.CZ_A, P.CZ_B = 47.0, 47.5
        k = push2(fr)
        P.HOLDC_W = HOLD2_W * (W_END / HOLD2_W) ** k
        P.HOLDC_Y = HOLD2_Y
        NB_CENTER[0] = np.array([W / 2.0, H / 2.0]) * (1 - k) + HUB_2314 * k
        NB_DARK[0] = DARK; NB_BLURK[0] = 1.0
        u = (fr - S2_A) / float(S2_B - S2_A); hf = 1431.0 + 48.0 * (0.5 - 0.5 * np.cos(np.pi * u))   # her hands: one slow handheld drift
        img = phone_nb(fr, hf=hf, uf=fr, ts=48.5)
    finally:
        U.POSTS = saved['POSTS']; U.screen = saved['screen']; U.media = saved['media']; P.HR_A, P.HR_B = saved['HR']; P.NT_A, P.NT_B = saved['NT']
        P.HOLDC_W, P.HOLDC_Y = saved['HC']; P.CZ_A, P.CZ_B = saved['CZ']; NB_CENTER[0] = np.array([W / 2.0, H / 2.0])
    if k > 0.05:                                                 # the push: a radial zoom blur about the hub
        img = zoom_blur(img, NB_CENTER_END(k), 0.10 * k)
    if fr >= DISS_A:
        a = T.smooth(DISS_A - 0.5, DISS_B, fr) if fr < DISS_B else 1.0
        img = img * (1 - a) + orig_frame(fr) * a
    return img
def NB_CENTER_END(k): return np.array([W / 2.0, H / 2.0]) * (1 - k) + HUB_2314 * k
def zoom_blur(img, c, amt, n=8):
    acc = np.zeros_like(img); im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    for i in range(n):
        s = 1.0 + amt * i / (n - 1)
        acc += np.asarray(im.transform(im.size, Image.AFFINE, (1 / s, 0, c[0] - c[0] / s, 0, 1 / s, c[1] - c[1] / s), Image.BILINEAR), np.float32)
    return acc / n

def sheet(name, frames, src, cols=4, tw=399):
    th = tw * 9 // 16; rows = (len(frames) + cols - 1) // cols
    S = Image.new('RGB', (tw * cols, th * rows), (20, 20, 20)); d = ImageDraw.Draw(S)
    for i, f in enumerate(frames):
        p = os.path.join(src, f'{f:05d}.jpg')
        if os.path.exists(p): S.paste(Image.open(p).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
        d.text(((i % cols) * tw + 4, (i // cols) * th + 2), f'{f}', fill=(255, 230, 80))
    o = os.path.join(HERE, 'sheets', name + '.jpg'); S.save(o, quality=86); print('sheet', o, S.size)

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(HERE, 'phone')
    os.makedirs(out, exist_ok=True)
    if '--sheet' in sys.argv:
        i = sys.argv.index('--sheet'); sheet(sys.argv[i + 1], [int(x) for x in sys.argv[i + 2].split(',')], out); sys.exit(0)
    if '--list' in sys.argv: frs = [int(x) for x in sys.argv[sys.argv.index('--list') + 1].split(',')]
    else:
        a, b = map(int, sys.argv[sys.argv.index('--frames') + 1].split('-')); frs = range(a, b + 1)
    for fr in frs:
        P.MISSING.clear(); img = frame(fr)
        if P.MISSING: print('MISSING', fr, sorted(set(P.MISSING))[:4], flush=True)
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(out, f'{fr:05d}.jpg'), quality=92)
    print('phoneB wrote', len(frs), 'frames to', out, 'caption lines', NB_FIT, flush=True)
