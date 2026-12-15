"""v2_phone: the readable post artwork (Dec 14, the 9+ pass). Each post's media at 2640x3300 (= the phone UI's 440x550 pt media at
6 px/pt, so the comp pastes it 1:1 and the hold shows it at ~4 px/pt): the photograph (hi-res render) + the punchline ON the image in
Anton, white with a soft dark shadow over a dark part of the photo (BRIEF_V2 "the readable post look"). Font 162 art px = 108 px at the
1080p hold (1760 px media width); max two lines; the text block inside the central 1620 art px (= the central 1080 frame px).
    python make_art.py [names...]      -> art/<name>.png (+ art/<name>_text.json: the text boxes, for the text-fit check)"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = '~/Projects/deadletter-studio'
BUILD = STUDIO + '/songs/algorithm-bleeds-ultraviolet/build'
ANTON = STUDIO + '/assets/fonts/Anton-Regular.ttf'
AW, AH = 2640, 3300                     # art px (6 px/pt)
FS = 162                                # 108 px at the hold scale (1.5 art px per frame px)
OUT = os.path.join(HERE, 'art'); os.makedirs(OUT, exist_ok=True)

def photo(src, scale=1.0, cx=0.5, cy=0.5, dy=None):
    """the photo covering the 4:5 media: fit width, then zoom by scale about (cx, cy) of the photo. dy (art px): instead, the photo's top
    row sits dy px down the media (the strip above it, never on screen at the hold or the swipe, repeats the top row)"""
    im = Image.open(src).convert('RGB'); w, h = im.size
    s = AW / w * scale; nw, nh = w * s, h * s
    x0 = cx * nw - AW / 2; y0 = cy * nh - AH / 2
    x0 = min(max(x0, 0), nw - AW); y0 = min(max(y0, 0), nh - AH)
    if dy is not None: y0 = -float(dy)
    out = im.transform((AW, AH), Image.AFFINE, (1 / s, 0, x0 / s, 0, 1 / s, y0 / s), Image.BICUBIC)
    if dy:
        a = np.asarray(out).copy(); k = int(np.ceil(dy)) + 1; a[:k] = a[k]; out = Image.fromarray(a)
    return out

def text_layer(lines, y_top, fs=FS, lead=1.04):
    """white Anton lines centred at y_top (art px, top of the first line's cap); returns (rgba white text, alpha, boxes)"""
    f = ImageFont.truetype(ANTON, fs)
    a = Image.new('L', (AW, AH), 0); d = ImageDraw.Draw(a); boxes = []
    cap_top = f.getbbox('H')[1]
    for k, ln in enumerate(lines):
        y = y_top - cap_top + k * fs * lead
        wl = f.getlength(ln); x = (AW - wl) / 2
        d.text((x, y), ln, font=f, fill=255)
        bb = d.textbbox((x, y), ln, font=f); boxes.append([int(v) for v in bb])
    return a, boxes

def compose(base, lines, y_top, halo=0.42, halo_r=70, sh=0.85, sh_r=10, dy=5):
    a, boxes = text_layer(lines, y_top)
    A = np.asarray(a, np.float32) / 255.0
    img = np.asarray(base, np.float32)
    # a wide soft darkening around the words (separates them from branches / stars), then a tight soft shadow, then the white type
    wide = np.asarray(a.filter(ImageFilter.GaussianBlur(halo_r)), np.float32) / 255.0
    wide = np.clip(wide * 3.0, 0, 1)
    img = img * (1 - halo * wide[..., None])
    tight = np.asarray(a.transform(a.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy)).filter(ImageFilter.GaussianBlur(sh_r)), np.float32) / 255.0
    img = img * (1 - sh * np.clip(tight * 1.6, 0, 1)[..., None])
    img = img * (1 - A[..., None]) + 250.0 * A[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), boxes

def band_post(src, band_h, s, cx_ph, top_ph, lines, yc, top_art=None, ah=AH):
    """the classic meme-page layout: a solid black band at the top of the media with the white Anton lines (block centred at yc art px),
    the photo under it, scaled s (art px per photo px), photo column cx_ph at the media's centre, photo row top_ph at art row top_art"""
    im = Image.open(src).convert('RGB'); w, h = im.size
    top_art = band_h if top_art is None else top_art
    x0 = cx_ph - (AW / 2) / s; y0 = top_ph - (top_art - band_h) / s            # photo px at the art's (0, band_h)
    ph = im.transform((AW, ah - band_h), Image.AFFINE, (1 / s, 0, x0, 0, 1 / s, y0), Image.BICUBIC)
    base = Image.new('RGB', (AW, ah), (0, 0, 0)); base.paste(ph, (0, band_h))
    f = ImageFont.truetype(ANTON, FS); capt, capb = f.getbbox('H')[1], f.getbbox('H')[3]
    lead = FS * 1.06; block = (len(lines) - 1) * lead + (capb - capt)
    a, boxes = text_layer(lines, yc - block / 2, lead=1.06)
    a = a.crop((0, 0, AW, ah))
    A = np.asarray(a, np.float32)[..., None] / 255.0
    img = np.asarray(base, np.float32) * (1 - A) + 250.0 * A
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), boxes, base

def hires(name, fallback):
    p = os.path.join(HERE, 'hires', name + '.png')
    return p if os.path.exists(p) else fallback

# window: the hold shows media rows WIN_C +/- 810 art px (270 pt at 4 px/pt), the same for every slide of the carousel
WIN_C = float(os.environ.get('V2_WINC', '1550'))
SPECS = {
    # post 2: b05's dealership photo punched in 1.5x on the purple car, under a black meme band: I TYPED 'PURPLE.' / IT RAN MY CREDIT.
    # (the bright facade above the car can't carry white type: the band is the readable layout here). Hold window ~rows 40-1660.
    'p2': dict(layout='band', src=lambda: hires('b05', BUILD + '/feed2/work/feed2_b/renders/final/b05.png'), band_h=560,
               s=AW / 2160.0 * 1.42, cx_ph=1110.0, top_ph=1370.0, top_art=560, lines=['I TYPED \u2018PURPLE.\u2019', 'IT RAN MY CREDIT.'], yc=300, ah=2868),   # media 440x478 pt (the photo ends at ~2874)
    # post 3: a04, the car in coloured lights. Text over the dark trees just above the roofline
    'p3': dict(src=lambda: hires('a04', BUILD + '/feed2/work/feed2_a/r/a04.png'), scale=1.0, cx=0.5, cy=0.5,
               lines=['I MEANT ON THE HOUSE.'], y_top=1010),
    # slide 1's second blink state: a04 re-rendered with 3 of its 7 bulb materials at 6 % (blink_a04.py)
    'p3b': dict(src=lambda: os.environ.get('V2_P3B_SRC') or os.path.join(HERE, 'hires', 'a04b.png'), scale=1.0, cx=0.5, cy=0.5,
               lines=['I MEANT ON THE HOUSE.'], y_top=1010),
    # post 4: the car on the house (v2_art p4.png when it lands, else a01 re-framed). Text in the night sky above the rig
    'p4': dict(src=lambda: os.path.join(BUILD, 'cut2', 'v2', 'art', 'p4.png'), scale=1.0, cx=0.5, cy=0.5, dy=95,
               lines=['BETTER?'], y_top=1010),
    'p4b': dict(src=lambda: os.path.join(BUILD, 'cut2', 'v2', 'art', 'p4_b.png'), scale=1.0, cx=0.5, cy=0.5, dy=95,
               lines=['BETTER?'], y_top=1010),
    # the a01 placeholder (used until v2_art's p4 landed at 02:18): kept for reference
    'p4_a01': dict(src=lambda: hires('a01', BUILD + '/feed2/work/feed2_a/r/a01.png'), scale=1.12, cx=0.50, cy=0.405,
               lines=['BETTER?'], y_top=1010),
}

def build(name, **over):
    sp = dict(SPECS[name]); sp.update(over)
    if sp.get('layout') == 'band':
        src = sp['src']() if callable(sp['src']) else sp['src']
        img, boxes, base = band_post(src, sp['band_h'], sp['s'], sp['cx_ph'], sp['top_ph'], sp['lines'], sp['yc'], sp.get('top_art'), sp.get('ah', AH))
        img.save(os.path.join(OUT, name + '.png')); base.save(os.path.join(OUT, name + '_clean.png'))
        json.dump(dict(src=src, boxes=boxes, lines=sp['lines'], band_h=sp['band_h']), open(os.path.join(OUT, name + '_text.json'), 'w'), indent=1)
        print('art', name, src, boxes, flush=True); return img
    src = sp['src']() if callable(sp['src']) else sp['src']
    base = photo(src, sp['scale'], sp['cx'], sp['cy'], sp.get('dy'))
    img, boxes = compose(base, sp['lines'], sp['y_top'])
    img.save(os.path.join(OUT, name + '.png'))
    base.save(os.path.join(OUT, name + '_clean.png'))
    json.dump(dict(src=src, boxes=boxes, lines=sp['lines'], win_c=WIN_C), open(os.path.join(OUT, name + '_text.json'), 'w'), indent=1)
    print('art', name, src, boxes, flush=True)
    return img

if __name__ == '__main__':
    names = sys.argv[1:] or list(SPECS)
    for n in names: build(n)
