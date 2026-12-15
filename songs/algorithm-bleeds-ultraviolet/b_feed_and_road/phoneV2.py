"""v2_phone (Dec 14, the 9+ pass): readable posts 1-4 in her phone shots. A copy-by-import of notes_B's phoneB.py (unchanged on disk):
everything of hers (the Cycles hand + phone, the Instagram screen warped onto the glass, the her-layer dimming) is reused; only the
feed, the timing and the framing of my frames change.
  SHOT X (2163-2313), posts 3+4, the Christmas pair, ONE carousel post by @seasonaldownforce:
     2163-2170  cut on beat 115 into her phone mid-scroll (the phone and her hands in frame), the post scrolls in and the camera crops in
     2170-2229  stop dead: slide 1 (a04, the car in coloured lights) fills ~92 % of the frame width: I MEANT ON THE HOUSE.
     2230-2237  the swipe (8 frames, horizontal motion blur), landing on beat 119
     2237-2296  slide 2 (v2_art p4 / a01 placeholder, the car hoisted onto the house): BETTER?
     2297-2313  match cut: a push into the hanging car's wheel that becomes the film's own wheel macro (2313 = the original frame)
    python phoneV2.py --frames a-b [--out dir] | --list a,b,c"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
NBD = '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/cut2/work/notesB'
sys.path.insert(0, NBD)
_argv = sys.argv; sys.argv = [sys.argv[0]]
import phoneB as NB
sys.argv = _argv
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import uniform_filter1d
P, U, T, CB = NB.P, NB.U, NB.T, NB.CB
W, H = CB.W, CB.H
ART = os.path.join(HERE, 'art')
AW, AH = 2640, 3300

def ease_out3(u): u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3
def ease_in2(u): u = min(max(u, 0.0), 1.0); return u * u

# ================================================================ SHOT X: the Christmas carousel
X_A, X_B = 2163, 2313
IN_END = 2170                     # scroll-in lands (8 frames from the cut)
SW_A, SW_B = 2229, 2237           # the swipe: frames 2230..2237 move, 2237 lands (beat 119 = 2237.6)
HOLD2_END = 2296                  # last frame of slide 2's hold
WIN_C = float(os.environ.get('V2_WINC', '1550'))      # art px: the media row at the frame centre in the holds
HOLDY = 480.0                     # UI row the 2D camera centres on (any mid-screen row)
W_IN0 = float(os.environ.get('V2_WIN0', '1050'))     # px: the screen's width at the cut (phone + her hands in frame)
W_HOLD = float(os.environ.get('V2_WHOLD', '1760'))   # px: the screen's (= the photo's) width at the hold: 92 % of the frame
PUSH = 0.03                       # slow camera push across both holds
XCARD = dict(h='seasonaldownforce', cap='He said he could fix it. Technically, yes.', n=('486K', '6,214', '27.9K', '131K'), ago='2 days ago',
             clip='v2xmas', why='Suggested for you', carousel=2)
POSTSX = [dict(h=NB.CARD2['b07'][0], cap=NB.CARD2['b07'][1], n=NB.CARD2['b07'][2], ago=NB.CARD2['b07'][3], clip='b07', why='Suggested for you'),
          XCARD,
          dict(h=P.uiB1.CARD['c04'][0], cap=P.uiB1.CARD['c04'][1], n=P.uiB1.CARD['c04'][2], ago=P.uiB1.CARD['c04'][3], clip='c04', why='Suggested for you')]
def media_top(i): return U.STATUS + U.TOP + i * U.PITCH + U.HEADER
OFF_HOLD = media_top(1) + WIN_C / 6.0 - HOLDY
STATE = dict(swipe=0.0, swv=0.0, fr=X_A)

def swipe_of(fr):
    return ease_out3((fr - SW_A) / float(SW_B - SW_A)) if fr > SW_A else 0.0
def offX(fr):
    if fr < IN_END: return OFF_HOLD - 150.0 * (1 - ease_out3((fr - (X_A - 1)) / float(IN_END - X_A + 1)))
    return OFF_HOLD
def widthX(fr):
    if fr <= IN_END:
        k = ease_out3((fr - (X_A - 1)) / float(IN_END - X_A + 1)); return W_IN0 * (W_HOLD / W_IN0) ** k
    return W_HOLD * (1 + PUSH * min((fr - IN_END) / float(HOLD2_END - IN_END), 1.0))

_art = {}
def art(name):
    if name not in _art:
        a = np.asarray(Image.open(os.path.join(ART, name + '.png')).convert('RGB'), np.float32).copy()
        if os.environ.get('V2_MARK') and name == 'p4':          # measuring run: markers at the wheel's centre and rim (see measure_wheel.py)
            yy, xx = np.mgrid[0:AH, 0:AW]
            a[(xx - WHEEL['x']) ** 2 + (yy - WHEEL['y']) ** 2 < 14 ** 2] = (0, 255, 0)
            a[(xx - WHEEL['x'] - WHEEL['r']) ** 2 + (yy - WHEEL['y']) ** 2 < 14 ** 2] = (0, 0, 255)
        _art[name] = a
    return _art[name]
_mx = {}
BLINK_T0, BLINK_P = 2162.6, 18.75 / 2          # the bulbs' blink: two states (3 of 7 groups dim) alternating on the eighth notes
def slide_name(name, fr):
    if os.environ.get('V2_NOBLINK'): return name
    b = int(np.floor((fr - BLINK_T0) / BLINK_P)) % 2
    return name + 'b' if b and os.path.exists(os.path.join(ART, name + 'b.png')) else name
def media_x(clip, j, big=False):
    if clip != 'v2xmas': return NB._media_b1(clip, j, big)
    s = STATE['swipe']; na, nb = slide_name('p3', STATE['fr']), slide_name('p4', STATE['fr'])
    key = ('x', round(s, 5), round(STATE['swv'], 3), na, nb)
    if key in _mx: return _mx[key]
    a, b = art(na), art(nb)
    if s <= 0: out = a
    elif s >= 1: out = b
    else:
        x = int(round(s * AW)); out = np.empty_like(a)
        out[:, :AW - x] = a[:, x:]; out[:, AW - x:] = b[:, :x]
        L = int(round(STATE['swv'] * 0.35))               # 126-degree shutter: a clean, readable swipe
        if L >= 3: out = uniform_filter1d(out, size=L, axis=1, mode='nearest')
    if len(_mx) > 6: _mx.clear()
    _mx[key] = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); return _mx[key]
_av = {}
AVSRC = {'v2xmas': ('p3_clean', (900, 1250, 1700, 2050)), 'v2p2': ('p2_clean', (1000, 750, 1800, 1550))}
def avatar_x(clip, size):
    if clip not in AVSRC: return NB.P.uiB1.avatar(clip, size)
    k = (clip, size)
    if k not in _av:
        nm, box = AVSRC[clip]; im = Image.open(os.path.join(ART, nm + '.png')).convert('RGB')
        c = im.crop(box).resize((size, size), Image.LANCZOS)
        m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255); _av[k] = (c, m)
    return _av[k]
_post_nb = U.post
def post_x(img, ss, i, top, fr, play0):
    _post_nb(img, ss, i, top, fr, play0)
    p = U.POSTS[i % len(U.POSTS)]
    if not p.get('carousel'): return
    d = ImageDraw.Draw(img); Pp = lambda v: int(round(v * ss))
    y_media = top + U.HEADER; mh = U.MEDIA
    if y_media + mh < 0 or top > U.H: return
    cur = 1 if STATE['swipe'] < 0.5 else 2
    # Instagram's carousel: the "1/2" counter top right of the media, the dots centred in the action row
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(U.FONTS, 'Inter-SemiBold.otf'), max(1, int(12.5 * ss)))
    lab = f'{cur}/{p["carousel"]}'; tw = d.textlength(lab, font=f) / ss
    x1 = U.W - 12; x0 = x1 - tw - 18; y0 = y_media + 12; y1 = y0 + 25
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    do.rounded_rectangle((Pp(x0), Pp(y0), Pp(x1), Pp(y1)), radius=Pp(12.5), fill=(18, 18, 20, 175))
    img.paste(Image.alpha_composite(img.convert('RGBA').crop((Pp(x0), Pp(y0), Pp(x1) + 1, Pp(y1) + 1)), ov.crop((Pp(x0), Pp(y0), Pp(x1) + 1, Pp(y1) + 1))).convert('RGB'), (Pp(x0), Pp(y0)))
    d.text((Pp((x0 + x1) / 2), Pp((y0 + y1) / 2)), lab, font=f, fill=(255, 255, 255), anchor='mm')
    cy = y_media + mh + 23
    for k in range(p['carousel']):
        cx = U.W / 2 + (k - (p['carousel'] - 1) / 2) * 11
        r = 3.1
        d.ellipse((Pp(cx - r), Pp(cy - r), Pp(cx + r), Pp(cy + r)), fill=(0, 149, 246) if k + 1 == cur else (200, 200, 204))

def screenX(uf, ss=4.0):
    fr = int(round(uf)); off = offX(fr)
    s = swipe_of(fr); STATE['swipe'] = s
    STATE['swv'] = abs(swipe_of(fr + 0.5) - swipe_of(fr - 0.5)) * AW if SW_A < fr < SW_B + 1 else 0.0
    STATE['fr'] = fr
    im = U.home(fr, ss, off=off)
    sp = abs(offX(fr + 0.5) - offX(fr - 0.5)) if fr >= X_A else 0.0
    L = int(round(sp * NB.BLUR_SHUTTER * ss))
    if L >= 3:
        a = uniform_filter1d(np.asarray(im, np.float32), size=L, axis=0, mode='nearest'); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im

def frameX_phone(fr, width=None):
    """her phone at frame fr with the carousel post (the 2D camera holds the screen at `width` px, centred on HOLDY)"""
    saved = dict(POSTS=U.POSTS, screen=U.screen, media=U.media, avatar=U.avatar, post=U.post, HR=(P.HR_A, P.HR_B), NT=(P.NT_A, P.NT_B),
                 HC=(P.HOLDC_W, P.HOLDC_Y), CZ=(P.CZ_A, P.CZ_B))
    try:
        U.POSTS = POSTSX; U.screen = screenX; U.media = media_x; U.avatar = avatar_x; U.post = post_x
        P.HR_A, P.HR_B = -100, 10 ** 6; P.NT_A, P.NT_B = 0, 10 ** 6; P.CZ_A, P.CZ_B = 47.0, 47.5
        P.HOLDC_W = widthX(fr) if width is None else width
        P.HOLDC_Y = HOLDY
        NB.NB_CENTER[0] = np.array([W / 2.0, H / 2.0])
        NB.NB_DARK[0] = NB.DARK; NB.NB_BLURK[0] = 1.0
        u = (min(fr, HOLD2_END) - X_A) / float(X_B - X_A); hf = 1431.0 + 48.0 * (0.5 - 0.5 * np.cos(np.pi * u))   # her hands: one slow drift
        img = NB.phone_nb(fr, hf=hf, uf=fr, ts=48.5)
    finally:
        U.POSTS = saved['POSTS']; U.screen = saved['screen']; U.media = saved['media']; U.avatar = saved['avatar']; U.post = saved['post']
        P.HR_A, P.HR_B = saved['HR']; P.NT_A, P.NT_B = saved['NT']; P.HOLDC_W, P.HOLDC_Y = saved['HC']; P.CZ_A, P.CZ_B = saved['CZ']
    return img

# ---------------------------------------------------------------- the out: match cut into the wheel macro
WHEEL = json.load(open(os.path.join(ART, 'p4_wheel.json'))) if os.path.exists(os.path.join(ART, 'p4_wheel.json')) else dict(x=1180.0, y=1830.0, r=95.0)
HUB = np.array([920.0, 610.0]); R_MAC = 860.0       # the 3D macro's hub and rim radius (frames 2306-2313, notes_B)
OUT_A = HOLD2_END                 # the push starts after the last hold frame
DISS_A = 2303                     # the macro comes in (scaled to the photo wheel) from here; 2313 = the original
def wheel_frame_pos(width):
    """slide 2's wheel (art px) -> frame px at the hold framing (the screen centred, `width` px wide; HOLDY at the frame centre)"""
    k = width / 440.0
    if 'fx' in WHEEL: return np.array([WHEEL['fx'], WHEEL['fy']]), WHEEL['fr']        # measured on the rendered hold frame (measure_wheel.py)
    x = W / 2.0 + (WHEEL['x'] / 6.0 - 220.0) * k
    y = H / 2.0 + (WHEEL['y'] - WIN_C) / 6.0 * k
    return np.array([x, y]), WHEEL['r'] / 6.0 * k
def zoom_affine(img, c_from, c_to, s):
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    # output p = c_to + s (q - c_from)  ->  q = c_from + (p - c_to) / s
    return np.asarray(im.transform(im.size, Image.AFFINE, (1 / s, 0, c_from[0] - c_to[0] / s, 0, 1 / s, c_from[1] - c_to[1] / s), Image.BICUBIC), np.float32)
def zoom_blur(img, c, amt, n=10):
    if amt < 0.004: return img
    acc = np.zeros_like(img); im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    for i in range(n):
        s = 1.0 + amt * i / (n - 1)
        acc += np.asarray(im.transform(im.size, Image.AFFINE, (1 / s, 0, c[0] - c[0] / s, 0, 1 / s, c[1] - c[1] / s), Image.BILINEAR), np.float32)
    return acc / n
Z_END = None
def out_scale(fr):
    """the push: 1 at OUT_A, reaching R_MAC / r_photo at X_B (log space, accelerating)"""
    _, r0 = wheel_frame_pos(widthX(HOLD2_END))
    z_end = R_MAC / r0
    u = min(max((fr - OUT_A) / float(Z_LAND - OUT_A), 0.0), 1.0)
    return z_end ** (u ** ZPOW), r0
ZPOW = float(os.environ.get('V2_ZPOW', '1.25'))
Z_LAND = X_B - 2                  # the photo wheel reaches the macro's size here; the last frames finish the dissolve on the unscaled macro
_base = {}
def frameX(fr):
    if fr <= OUT_A: return frameX_phone(fr)
    if 'hold' not in _base: _base['hold'] = frameX_phone(OUT_A)           # the phone frozen at the end of the hold; her drift is at rest there
    base = _base['hold']
    c0, r0 = wheel_frame_pos(widthX(HOLD2_END))
    z, _ = out_scale(fr); zp, _ = out_scale(fr - 1)
    u = min(max((fr - OUT_A) / float(Z_LAND - OUT_A), 0.0), 1.0); m = 1 - (1 - u) ** 2
    c_to = c0 * (1 - m) + HUB * m
    img = zoom_affine(base, c0, c_to, z)
    img = zoom_blur(img, c_to, min(0.35, (z / zp - 1) * 0.5))
    if fr >= DISS_A:
        mac = NB.orig_frame(fr)
        sm = min(1.0, r0 * z / R_MAC)                                      # the macro scaled so its rim matches the photo wheel's
        macw = zoom_affine(mac, HUB, c_to, sm) if sm < 0.999 else mac
        macw = zoom_blur(macw, c_to, min(0.35, (z / zp - 1) * 0.5) * (1 - T.smooth(X_B - 3, X_B, fr)))
        # the macro's wheel takes over the photo's wheel inside a soft disc (never past the scaled macro frame's own edges: no box),
        # then the whole frame dissolves to the macro by X_B (2313 = the original frame)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        if sm < 0.999:                                                     # outside the scaled macro frame: the photo (never black)
            qx = HUB[0] + (xx - c_to[0]) / sm; qy = HUB[1] + (yy - c_to[1]) / sm
            inb = np.clip(np.minimum(np.minimum(qx, W - 1 - qx), np.minimum(qy, H - 1 - qy)) / 220.0, 0, 1)[..., None]
            macw = macw * inb + img * (1 - inb)
        rr = np.hypot(xx - c_to[0], yy - c_to[1]); R = r0 * z
        Rd = min(R * 1.05, sm * 450.0)
        disc = 1 - CB.sstep(Rd * 0.6, Rd, rr)
        a = T.smooth(DISS_A - 1, X_B - 2, fr); a2 = T.smooth(X_B - 6, X_B, fr)
        k = np.clip(np.maximum(disc * min(1.0, 0.45 + 0.7 * a), a2), 0, 1)[..., None]
        if fr >= X_B: k = np.ones_like(k)
        img = img * (1 - k) + macw * k
    return img

# ================================================================ SHOT 1 (1356-1497): post 1 (the Reel's clock) and post 2 (the credit check)
#   1356-1418  the wheel Reel as before (camera, timing, the join from A unchanged); its label is now ONE MORE REEL. / 11:58 PM in Anton,
#              and at 1389 ONLY the clock changes to 3:07 AM; @onefinalreel.rs, caption "The wheel has done 47 miles. I haven't moved."
#   1419-1427  one flick (8 frames) that stops dead on post 2 while the camera crops in to the photo (~92 % of the frame width)
#   1427-1489  post 2: b05's dealership photo punched in on the purple car under a black meme band: I TYPED 'PURPLE.' / IT RAN MY CREDIT.
#   1490-1497  no fling and no Santa headline: post 2 itself folds into one Explore cell while the camera pulls back to the original
#              framing; 1498 on (the accelerating grid) is untouched
S1_A, S1_B = 1356, 1497
FLICK_A, P2_LAND = 1418, 1427
P2_HOLD_END = 1489
CLOCK_FR = int(os.environ.get('V2_CLOCK', '1389'))
P2_MH = 478.0
P2_WIN_C = float(os.environ.get('V2_P2WIN', '850'))   # art px: the media row at the frame centre on the hold (band text + the whole car)
P2_W = float(os.environ.get('V2_P2W', '1760'))
HOLDY1 = 535.0
ANTON = '~/Projects/deadletter-studio/assets/fonts/Anton-Regular.ttf'
REEL_PT = 24.5                     # 108 px at the Reel hold (screen 1940 px = 4.41 px/pt)
REEL_YC = float(os.environ.get('V2_REELYC', '400'))   # pt in the media: the label block's centre (the old sticker's place, on the dark road)
REEL = dict(U.POSTS[0]); REEL.pop('sticker', None); REEL.update(h='onefinalreel.rs', cap="The wheel has done 47 miles. I haven't moved.", myreel=True)
def _card(pid): h_, c_, n_, a_ = P.uiB1.CARD[pid]; return dict(h=h_, cap=c_, n=n_, ago=a_, clip=pid, why='Suggested for you')
P2POST = dict(h='accidentallyapproved', cap='I was describing a garage.', n=('231K', '4,906', '19.2K', '77.4K'), ago='3 days ago', clip='v2p2',
              why='Suggested for you', mh=P2_MH)
POSTS1 = [REEL, P2POST, _card('b07'), _card('c04'), _card('c03')]

def anton_on(img, ss, lines, cx_pt, yc_pt, size_pt, alpha=1.0, lead=1.06):
    """white Anton lines (block centred at yc_pt) with the posts' soft dark halo + shadow, drawn on the UI image at ss px/pt"""
    from PIL import ImageFont
    if alpha <= 0: return
    f = ImageFont.truetype(ANTON, max(1, int(round(size_pt * ss)))); ct, cb = f.getbbox('H')[1], f.getbbox('H')[3]
    ld = size_pt * ss * lead; block = (len(lines) - 1) * ld + (cb - ct)
    tw = max(f.getlength(l) for l in lines); pad = int(40 * ss / 6.0 * 3)
    x0 = int(cx_pt * ss - tw / 2 - pad); y0 = int(yc_pt * ss - block / 2 - pad); x1 = int(cx_pt * ss + tw / 2 + pad); y1 = int(yc_pt * ss + block / 2 + pad)
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, img.size[0]), min(y1, img.size[1])
    if X1 <= X0 or Y1 <= Y0: return
    m = Image.new('L', (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(m)
    for k, ln in enumerate(lines):
        d.text((cx_pt * ss - x0 - f.getlength(ln) / 2, yc_pt * ss - block / 2 - ct + k * ld - y0), ln, font=f, fill=255)
    k6 = ss / 6.0
    A = np.asarray(m, np.float32) / 255.0
    wide = np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(70 * k6)), np.float32) / 255.0 * 3.0, 0, 1)
    tight = np.asarray(m.transform(m.size, Image.AFFINE, (1, 0, 0, 0, 1, -5 * k6)).filter(ImageFilter.GaussianBlur(10 * k6)), np.float32) / 255.0
    reg = np.asarray(img.crop((x0, y0, x1, y1)), np.float32)
    out = reg * (1 - 0.42 * wide[..., None]); out = out * (1 - 0.85 * np.clip(tight * 1.6, 0, 1)[..., None]); out = out * (1 - A[..., None]) + 250.0 * A[..., None]
    out = reg * (1 - alpha) + out * alpha
    img.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((X0 - x0, Y0 - y0, X1 - x0, Y1 - y0)), (X0, Y0))

def post_1(img, ss, i, top, fr, play0):
    post_x(img, ss, i, top, fr, play0)
    p = U.POSTS[i % len(U.POSTS)]
    if p.get('myreel'):
        al = T.smooth(T.F0 + 3, T.F0 + 8, fr)                       # as the old label: on 0.1 s into the Reel (never in the matched 1356)
        anton_on(img, ss, ['ONE MORE REEL.', '11:58 PM' if fr < CLOCK_FR else '3:07 AM'], U.W / 2, top + U.HEADER + REEL_YC, REEL_PT, al)

def media_1(clip, j, big=False):
    if clip == 'v2p2':
        if 'p2' not in _art: _art['p2'] = Image.open(os.path.join(ART, 'p2.png')).convert('RGB')
        return _art['p2']
    return media_x(clip, j, big)
def p2_media_top(): return U.STATUS + U.post_top(1) + U.HEADER       # with U.POSTS = POSTS1 (the Reel is a full 550 pt post)
def off1(fr, off_p2):
    if fr <= FLICK_A: return 0.0
    if fr < P2_LAND: return off_p2 * ease_out3((fr - FLICK_A) / float(P2_LAND - FLICK_A))
    return off_p2
def fold1(fr): return T.smooth(P2_HOLD_END + 0.5, 1498.0, fr)          # the home feed folds into an Explore cell (1498: a = 1, the original)

def screen1(uf, ss=4.0):
    fr = int(round(uf)); off_p2 = p2_media_top() + P2_WIN_C / 6.0 - HOLDY1
    off = off1(fr, off_p2)
    hm = U.home(fr, ss, off=off)
    sp = abs(off1(fr, off_p2) - off1(fr - 1, off_p2)) if fr > FLICK_A else 0.0   # the Reel's last frame (1418) stays sharp
    L = int(round(sp * NB.BLUR_SHUTTER * ss))
    if L >= 3:
        a_ = uniform_filter1d(np.asarray(hm, np.float32), size=L, axis=0, mode='nearest'); hm = Image.fromarray(np.clip(a_, 0, 255).astype(np.uint8))
    a = fold1(fr)
    if a <= 0: return hm
    t = fr / T.FPS; chrome_on = 1 - T.smooth(T.V(2.3), T.V(2.7), t)
    ex = U.explore(fr, ss, chrome_on)
    if a >= 1: return ex
    Wp, Hp = hm.size
    s_h = 1 - 0.62 * a; s_e = 2.2 - 1.2 * a                           # uiB.screen's fold, on my clock
    def scaled(im, s):
        out = Image.new('RGB', (Wp, Hp), (255, 255, 255)); r = im.resize((max(1, int(Wp * s)), max(1, int(Hp * s))), Image.BILINEAR)
        out.paste(r, (int((Wp - r.size[0]) / 2), int((Hp - r.size[1]) * 0.42))); return out
    r = ex.resize((int(Wp * s_e), int(Hp * s_e)), Image.BILINEAR); x0 = (r.size[0] - Wp) // 2; y0 = int((r.size[1] - Hp) * 0.42); e2 = r.crop((x0, y0, x0 + Wp, y0 + Hp))
    return Image.blend(scaled(hm, s_h), e2, T.smooth(0.15, 0.85, a))

def clocks1(fr):
    if fr <= P2_LAND: return dict(hf=fr, uf=fr, ts=fr / T.FPS)
    if fr <= P2_HOLD_END:                                              # the hold: her drift stretched (as notes_B), the camera before its pull-out
        return dict(hf=P2_LAND + (fr - P2_LAND) * (1479.0 - P2_LAND) / (P2_HOLD_END - P2_LAND), uf=fr, ts=min(fr, 1479.0) / T.FPS)
    u = (fr - P2_HOLD_END) / float(1497 - P2_HOLD_END)                # the out: the post-hold pull-out (49.32 -> 49.66 s) in 8 frames
    return dict(hf=1479.0 + u * (1497.0 - 1479.0), uf=fr, ts=49.32 + u * (49.66 - 49.32))
def width1(fr):
    if fr <= P2_LAND: return P2_W
    return P2_W * (1 + PUSH * min((fr - P2_LAND) / float(P2_HOLD_END - P2_LAND), 1.0))

def frame1(fr):
    saved = dict(POSTS=U.POSTS, screen=U.screen, media=U.media, avatar=U.avatar, post=U.post, HR=(P.HR_A, P.HR_B, P.HR_REF), NT=(P.NT_A, P.NT_B),
                 HC=(P.HOLDC_W, P.HOLDC_Y), CZ=(P.CZ_A, P.CZ_B))
    try:
        U.POSTS = POSTS1; U.screen = screen1; U.media = media_1; U.avatar = avatar_x; U.post = post_1
        P.HR_A, P.HR_B, P.HR_REF = 1412, 1496, 1460
        P.NT_A, P.NT_B = 1385, 1497
        P.CZ_A, P.CZ_B = (FLICK_A + 0.5) / T.FPS, P2_LAND / T.FPS
        P.HOLDC_W = width1(fr); P.HOLDC_Y = HOLDY1
        NB.NB_CENTER[0] = np.array([W / 2.0, H / 2.0])
        NB.NB_DARK[0] = NB.DARK * T.smooth(1417, 1428, fr) * (1 - T.smooth(P2_HOLD_END, 1497, fr)); NB.NB_BLURK[0] = 1.0
        img = NB.phone_nb(fr, **clocks1(fr))
    finally:
        U.POSTS = saved['POSTS']; U.screen = saved['screen']; U.media = saved['media']; U.avatar = saved['avatar']; U.post = saved['post']
        P.HR_A, P.HR_B, P.HR_REF = saved['HR']; P.NT_A, P.NT_B = saved['NT']; P.HOLDC_W, P.HOLDC_Y = saved['HC']; P.CZ_A, P.CZ_B = saved['CZ']
    return img

def frame(fr):
    if X_A <= fr <= X_B: return frameX(fr)
    if S1_A <= fr <= S1_B: return frame1(fr)
    return NB.frame(fr)

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(HERE, 'frames')
    os.makedirs(out, exist_ok=True)
    if '--list' in sys.argv: frs = [int(x) for x in sys.argv[sys.argv.index('--list') + 1].split(',')]
    else:
        a, b = map(int, sys.argv[sys.argv.index('--frames') + 1].split('-')); frs = range(a, b + 1)
    for fr in frs:
        P.MISSING.clear(); img = frame(fr)
        if P.MISSING: print('MISSING', fr, sorted(set(P.MISSING))[:4], flush=True)
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(out, f'{fr:05d}.jpg'), quality=95)
    print('phoneV2 wrote', len(frs), 'frames to', out, flush=True)
