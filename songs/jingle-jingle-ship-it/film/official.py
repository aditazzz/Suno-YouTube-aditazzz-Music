"""Frame 4 · official_v3.png (look round 2, with the 13:22 Google capture; official_v2.png was made by this script with the 07:05 capture and is kept as it is; verse 2: "Principal Slopcore Architect / It's official / Google it!").
v2: ivory ground; Google capture down to the bullet that names her at 1.2x; name, handle, location/link rows and bio emoji rebuilt
sharp; card composed closer (titles 49 px); reusable profile_card(n_titles, typing), google_card(scale), piped_official(col).
Her real X profile (the first film's card: avatar, name, badge, handle, bio emoji and location row are the first
film's own pixels; the titles are retyped in the first film's title font), the real Google capture (cropped and
scaled only), "it's official" piped where v3 had a blue stamp, on the cream backdrop.

  PY=python3 ; $PY look_v5/official.py
"""
import os, sys, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import pipe as P

W, H = 1920, 1080
WORK = os.path.join(HERE, "official_work"); os.makedirs(WORK, exist_ok=True)
OUT = os.path.join(ROOT, "build", os.environ.get("JJ_OUT", "look_v6")); os.makedirs(OUT, exist_ok=True)
F_BOLD = os.path.join(P.FONTS, "InterDisplay-Bold.otf"); F_HAND = os.path.join(P.FONTS, "Caveat-Medium.ttf")
X_INK = (15, 20, 25); HILITE = (255, 225, 77)
def font(p, s): return ImageFont.truetype(p, int(round(s)))

# ------------------------------------------------------------------ the first film's profile card, cleaned to white
LW_CARD = os.path.join(ROOT, "build", "fx", "lw_0078.60.png")          # the first film's 9:16 cut at 78.6 s (v3's source)
LW_BOX = (16, 503, 933, 1415)                                          # the card in that frame (v3: profile_assets()["bbox"])
def lw_card_white():
    """The first film's card, as it is in its frame (dimmed by that film's exposure and vignette)."""
    a = np.asarray(Image.open(LW_CARD).convert("RGB").crop(LW_BOX)).astype(np.float32)
    return a, float(np.median(a.max(-1)))

U = 1.10; S2 = 2                      # footage px -> frame px; the card is built at 2x and rotated before it is scaled down
TITLES = ["Principal Slopcore Architect", "Head of Tinsel", "Chief of Cheer", "VP of “Ships Before New Year”", "Chief Elf Officer"]
ROW0, PITCH, TFS = 357.5, 53.3, 38.6      # first title row centre, row pitch, title size: all measured on the first film's card
BULLET_ROWS = [357.5, 413.0, 464.5, 517.5]   # sun, moon, notes, laptop (her real bio emoji, in her order)
CARD_W = 850

def crop_up(n, box, k, flat=None):
    """A piece of the first film's card with its exposure divided out (background back to white), scaled by k."""
    c = n[box[1]:box[3], box[0]:box[2]]
    if flat: c = np.clip(c * (255.0 / flat), 0, 255)
    else:
        bg = np.percentile(c, 96, axis=0); bg = cv2.GaussianBlur(bg[None].astype(np.float32), (0, 0), 9)[0]      # per column: text never fills a whole column
        c = np.clip(c * (253.0 / np.maximum(bg, 1))[None], 0, 255)
    c = Image.fromarray(c.astype(np.uint8)); c = c.resize((int(round(c.width * k)), int(round(c.height * k))), Image.LANCZOS)
    return c.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))

def white_clean(im, thr=236):
    a = np.asarray(im).astype(np.int32); m = a.min(-1) >= thr; a[m] = 255; return Image.fromarray(a.astype(np.uint8))

def santa_hat(D):
    """Soft felt hat with a fuzzy trim and pom, D = avatar diameter in px. RGBA, plus the trim centre inside it."""
    q = 2; u = D * 0.78 * q; Wc, Hc = int(u * 1.62), int(u * 1.34); rs = np.random.RandomState(7)
    def bez(p0, p1, p2, n=40): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]
    ox, oy = 0.10, 0.06
    cone = bez((0.16, 0.90), (0.26, 0.30), (0.70, 0.10)) + bez((0.70, 0.10), (1.12, 0.06), (1.30, 0.62)) + bez((1.22, 0.66), (1.04, 0.40), (0.96, 0.56)) + [(1.06, 0.92)]
    cone = [((x + ox) * u, (y + oy) * u) for x, y in cone]
    body = Image.new("L", (Wc, Hc), 0); ImageDraw.Draw(body).polygon(cone, fill=255); body = body.filter(ImageFilter.GaussianBlur(q * 1.2))
    yy, xx = np.mgrid[0:Hc, 0:Wc].astype(np.float32); xn, yn = xx / u - ox, yy / u - oy
    shade = 1.10 - 0.30 * np.clip((xn - 0.25) / 0.9, 0, 1) - 0.16 * np.clip((yn - 0.2) / 0.7, 0, 1)
    fold = np.clip((xn - 0.92) / 0.10, 0, 1) * np.clip((yn - 0.18) / 0.2, 0, 1); shade = shade - 0.22 * fold          # the tip that droops over
    crease = np.exp(-((xn - (0.96 + 0.10 * (yn - 0.56))) ** 2) / 0.0012) * np.clip((yn - 0.36) / 0.2, 0, 1) * np.clip((0.95 - yn) / 0.1, 0, 1); shade = shade - 0.16 * crease
    felt = cv2.GaussianBlur(rs.uniform(-1, 1, (Hc, Wc)).astype(np.float32), (0, 0), 1.2 * q) * 0.10
    red = np.array(P.PAL["red"], np.float32)[None, None] * (shade + felt)[..., None]
    rgb = np.clip(red, 0, 255); al = np.asarray(body, np.float32) / 255
    # fuzzy trim and pom: many soft tufts
    fz = Image.new("L", (Wc, Hc), 0); d = ImageDraw.Draw(fz); tcx, tcy, thh = 0.61, 0.955, 0.125
    for _ in range(900):
        x = rs.uniform(0.07, 1.15); y = tcy + rs.uniform(-1, 1) * thh * (1 - 0.55 * abs((x - 0.61) / 0.54) ** 6); r = rs.uniform(0.022, 0.05)
        d.ellipse([(x + ox - r) * u, (y + oy - r) * u, (x + ox + r) * u, (y + oy + r) * u], fill=255)
    pcx, pcy, pr = 1.27, 0.69, 0.125
    for _ in range(420):
        a_, rr = rs.uniform(0, 6.283), pr * math.sqrt(rs.uniform(0, 1)); r = rs.uniform(0.022, 0.045)
        d.ellipse([(pcx + rr * math.cos(a_) + ox - r) * u, (pcy + rr * math.sin(a_) + oy - r) * u, (pcx + rr * math.cos(a_) + ox + r) * u, (pcy + rr * math.sin(a_) + oy + r) * u], fill=255)
    fa = np.asarray(fz.filter(ImageFilter.GaussianBlur(q * 0.9)), np.float32) / 255
    tuft = cv2.GaussianBlur(rs.uniform(-1, 1, (Hc, Wc)).astype(np.float32), (0, 0), 2.0 * q) * 0.9
    lit = 1.0 - 0.13 * np.clip((yn - (tcy - thh)) / (2 * thh), 0, 1) - 0.05 * np.clip((xn - 0.3) / 0.9, 0, 1) + 0.05 * tuft
    pomlit = 1.0 - 0.16 * np.clip((yn - (pcy - pr)) / (2 * pr), 0, 1) + 0.05 * tuft
    ispom = (xn > 1.10) & (yn < 0.86); lit = np.where(ispom, pomlit, lit)
    fur = np.array((250, 247, 241), np.float32)[None, None] * np.clip(lit, 0.7, 1.03)[..., None]
    # soft contact shadow of the trim on the felt
    sh = cv2.GaussianBlur(fa, (0, 0), 5 * q); sh = np.roll(sh, int(-0.03 * u), axis=0); rgb = rgb * (1 - 0.30 * np.clip(sh - fa, 0, 1))[..., None]
    out_rgb = rgb * (1 - fa[..., None]) + fur * fa[..., None]; out_a = np.clip(al + fa, 0, 1)
    im = Image.fromarray(np.dstack([np.clip(out_rgb, 0, 255), out_a * 255]).astype(np.uint8), "RGBA")
    im = im.resize((Wc // q, Hc // q), Image.LANCZOS)
    return im, ((tcx + ox) * u / q, (tcy + oy) * u / q)

EMOJI_FONT = "/System/Library/Fonts/Apple Color Emoji.ttc"
BULLETS = ["☀️", "\U0001F319", "\U0001F3B6", "\U0001F4BB"]          # sun, moon, notes, laptop (her real bio emoji, in her order)
X_GREY = (83, 100, 113); X_BLUE = (29, 155, 240)
_EM = {}
def emoji(ch, px):
    """Apple Color Emoji glyph, trimmed to its ink, px tall-ish (RGBA)."""
    if ch not in _EM:
        f = ImageFont.truetype(EMOJI_FONT, 160); t = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(t).text((30, 30), ch, font=f, embedded_color=True)
        _EM[ch] = t.crop(t.getbbox())
    g = _EM[ch]; k = px / max(g.size); return g.resize((max(1, int(round(g.width * k))), max(1, int(round(g.height * k)))), Image.LANCZOS)

def x_badge(px):
    """X's blue verified seal with the white check, drawn as shapes."""
    q = 4; n = int(px * q); m = Image.new("L", (n, n), 0); d = ImageDraw.Draw(m); c = n / 2
    d.ellipse([c - 0.405 * n, c - 0.405 * n, c + 0.405 * n, c + 0.405 * n], fill=255)
    for i in range(8):
        a_ = math.radians(22.5 + i * 45); x, y = c + 0.335 * n * math.cos(a_), c + 0.335 * n * math.sin(a_); r = 0.165 * n; d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    im = Image.new("RGBA", (n, n), X_BLUE + (0,)); im.putalpha(m); d = ImageDraw.Draw(im)
    pts = [(0.295 * n, 0.515 * n), (0.435 * n, 0.655 * n), (0.705 * n, 0.360 * n)]; w = int(0.105 * n)
    d.line(pts, fill=(255, 255, 255, 255), width=w, joint="curve")
    for p in pts: d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=(255, 255, 255, 255))
    return im.resize((int(px), int(px)), Image.LANCZOS)

def pin_icon(w, h, color=X_GREY):
    """map pin outline (X's location icon)."""
    q = 4; Wc, Hc = int(w * q), int(h * q); st = max(2, int(0.105 * Wc)); R = Wc * 0.5 - 1; cy = R + 1
    m = np.zeros((Hc, Wc), np.uint8); cv2.circle(m, (Wc // 2, int(cy)), int(R), 255, -1, cv2.LINE_AA)
    a_ = math.radians(38); pts = np.array([[Wc / 2 - R * math.cos(a_), cy + R * math.sin(a_)], [Wc / 2 + R * math.cos(a_), cy + R * math.sin(a_)], [Wc / 2, Hc - 2]], np.int32); cv2.fillPoly(m, [pts], 255, cv2.LINE_AA)
    inner = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * st + 1, 2 * st + 1))); ring = cv2.subtract(m, inner)
    r2 = int(Wc * 0.20); dot = np.zeros_like(m); cv2.circle(dot, (Wc // 2, int(cy)), r2, 255, -1, cv2.LINE_AA); din = np.zeros_like(m); cv2.circle(din, (Wc // 2, int(cy)), max(1, r2 - int(st * 0.9)), 255, -1, cv2.LINE_AA)
    al = np.maximum(ring, cv2.subtract(dot, din)); im = Image.new("RGBA", (Wc, Hc), tuple(color) + (0,)); im.putalpha(Image.fromarray(al))
    return im.resize((int(w), int(h)), Image.LANCZOS)

def link_icon(s, color=X_GREY):
    """two interlocking chain links on the diagonal (X's link icon)."""
    q = 4; n = int(s * q); L, Wd, st = 0.50 * n, 0.30 * n, max(2, int(0.085 * n)); al = np.zeros((n, n), np.uint8)
    for sg in (-1, 1):
        t = Image.new("L", (n, n), 0); d = ImageDraw.Draw(t); cx, cy = n / 2 + sg * 0.185 * n, n / 2
        d.rounded_rectangle([cx - L / 2, cy - Wd / 2, cx + L / 2, cy + Wd / 2], radius=Wd / 2, outline=255, width=st)
        al = np.maximum(al, np.asarray(t))
    im = Image.new("RGBA", (n, n), tuple(color) + (0,)); im.putalpha(Image.fromarray(al)); im = im.rotate(45, resample=Image.BICUBIC)
    return im.resize((int(s), int(s)), Image.LANCZOS)

def profile_card(n_titles=5, typing=None, u=None, card_rows=None, caret=False, hl_first=True, hat_on=True):
    """Her X profile -> RGBA layer (2x), with boxes. n_titles: how many title rows are on (1..5); typing: 0..1 progress of the LAST shown
    title being typed (None = finished); u: footage px -> frame px (1.27 puts the titles at 49 px); card_rows: reserve the card's height for
    this many title rows (default = n_titles, the bio flows up under the last title like a real profile)."""
    u = U if u is None else u
    n, med = lw_card_white(); k = u * S2
    n_rows = max(1, min(len(TITLES), n_titles)); cy_bio = ROW0 + n_rows * PITCH + 18; cy_loc = cy_bio + 63
    card_h = int(ROW0 + max(n_rows, card_rows or 0) * PITCH + 18 + 63 + 26 + 40)
    mx, mt, mb = 60, 190, 60                                   # margins of the layer around the card (room for the hat and the tilt)
    cw, ch = int(CARD_W * k), int(card_h * k); lay = Image.new("RGBA", (cw + 2 * mx * S2, ch + (mt + mb) * S2), (0, 0, 0, 0))
    card = Image.new("RGB", (cw, ch), (255, 255, 255)); d = ImageDraw.Draw(card)
    # avatar: her real photo, as it is in the first film
    D = int(round(156 * k)); av = crop_up(n, (43, 36, 199, 192), k, flat=med).resize((D, D), Image.LANCZOS)
    m = Image.new("L", (D * 2, D * 2), 0); ImageDraw.Draw(m).ellipse([6, 6, D * 2 - 7, D * 2 - 7], fill=255); m = m.resize((D, D), Image.LANCZOS)
    ax, ay = int(43 * k), int(36 * k); card.paste(av, (ax, ay), m)
    # name, badge, handle: retyped sharp at the first film's measured sizes and positions (name 58 px, baseline 268; handle 40.5 px, baseline 321)
    fn = font(F_BOLD, 58 * k); d.text((39 * k, 268 * k), "aditazzz", font=fn, fill=X_INK, anchor="ls"); name_bb = d.textbbox((39 * k, 268 * k), "aditazzz", font=fn, anchor="ls")
    bd = x_badge(44 * k); card.paste(bd, (int(282 * k), int(225 * k)), bd); badge_bb = (282 * k, 225 * k, 326 * k, 269 * k)
    fh_ = font(F_BOLD, 40.5 * k); d.text((39 * k, 321 * k), "@adita_zzz", font=fh_, fill=X_GREY, anchor="ls"); handle_bb = d.textbbox((39 * k, 321 * k), "@adita_zzz", font=fh_, anchor="ls")
    # titles: her real bio emoji (Apple Color Emoji, sharp), the first film's title font
    f = font(F_BOLD, TFS * k); boxes = []
    def bullet(i, cy):
        e = emoji(BULLETS[i % 4], 45 * k); card.paste(e, (int(64.5 * k - e.width / 2), int(cy * k - e.height / 2)), e)
    for i, s in enumerate(TITLES[:n_rows]):
        cy = ROW0 + i * PITCH; bullet((0, 1, 2, 3, 0, 1, 2)[i], cy)
        x = 99 * k; y = (cy + 1) * k; shown = s
        if typing is not None and i == n_rows - 1: shown = s[: int(round(max(0.0, min(1.0, typing)) * len(s)))]
        if i == 0 and shown and hl_first:                       # the promotion, in the first film's highlighter
            wd = f.getlength("Principal"[: len(shown)]); d.rounded_rectangle([x - 5 * S2, y - TFS * k * 0.60, x + wd + 5 * S2, y + TFS * k * 0.62], radius=5 * S2, fill=HILITE)
        d.text((x, y), shown, font=f, fill=X_INK, anchor="lm"); bb = d.textbbox((x, y), s, font=f, anchor="lm"); boxes.append(bb)
        if caret and typing is not None and i == n_rows - 1 and typing < 1:
            cx_ = x + f.getlength(shown) + 3 * S2; d.rectangle([cx_, y - TFS * k * 0.52, cx_ + 2.2 * k, y + TFS * k * 0.52], fill=X_BLUE)
    bullet(3, cy_bio)
    d.text((99 * k, (cy_bio + 1) * k), "No video editor. Just Claude Code.", font=f, fill=X_INK, anchor="lm")
    bio_bb = d.textbbox((99 * k, (cy_bio + 1) * k), "No video editor. Just Claude Code.", font=f, anchor="lm")
    # location + link row: retyped sharp (40.2 px, baseline = row centre + 14), icons redrawn as shapes
    fl = font(F_BOLD, 40.2 * k); by_ = (cy_loc + 14) * k
    pn = pin_icon(37 * k, 44 * k); card.paste(pn, (int(44 * k), int((cy_loc - 23) * k)), pn)
    d.text((96 * k, by_), "SoCal", font=fl, fill=X_GREY, anchor="ls")
    lk = link_icon(41 * k); card.paste(lk, (int(238 * k), int((cy_loc - 22) * k)), lk)
    d.text((292 * k, by_), "youtube.com/@adita_zzz", font=fl, fill=X_BLUE, anchor="ls"); link_bb = d.textbbox((292 * k, by_), "youtube.com/@adita_zzz", font=fl, anchor="ls")
    loc_bb = (44 * k, (cy_loc - 23) * k, link_bb[2], max(link_bb[3], (cy_loc + 21) * k))
    msk = Image.new("L", (cw, ch), 0); ImageDraw.Draw(msk).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=int(30 * S2), fill=255)
    x0, y0 = mx * S2, mt * S2; lay.paste(card, (x0, y0), msk)
    # the Santa hat on her photo (v3's gag), sitting on the top of her head, never on her face
    hat0, (hx, hy) = santa_hat(D); hat = hat0.rotate(13, expand=True, resample=Image.BICUBIC, center=None)
    hw0, hh0 = hat0.size; a_ = math.radians(13); dx, dy = hx - hw0 / 2, hy - hh0 / 2
    rx = hat.width / 2 + dx * math.cos(a_) + dy * math.sin(a_); ry = hat.height / 2 - dx * math.sin(a_) + dy * math.cos(a_)
    tx, ty = x0 + ax + D * 0.47, y0 + ay + D * 0.035
    if hat_on: P.shadow_under(lay, hat, int(tx - rx), int(ty - ry), blur=7 * S2, off=(0, 5 * S2), strength=0.32, color=(40, 20, 10))      # r2: hat_on=False for the plain months
    ha = np.asarray(hat)[..., 3]; hx0, hy0 = int(tx - rx), int(ty - ry); c0, c1 = int(x0 + ax + D * 0.30 - hx0), int(x0 + ax + D * 0.70 - hx0)
    rows_ = np.where((ha[:, max(0, c0):c1] > 128).any(1))[0]; hat_cover = (hy0 + rows_.max() - (y0 + ay)) / D if len(rows_) else 0.0
    hb = hat.getbbox(); off = lambda bb: (x0 + bb[0], y0 + bb[1], x0 + bb[2], y0 + bb[3])
    info = dict(hat_cover=hat_cover, name=(x0 + name_bb[0], y0 + name_bb[1], x0 + badge_bb[2], y0 + max(name_bb[3], badge_bb[3])), handle=off(handle_bb), loc=off(loc_bb),
                card=(x0, y0, x0 + cw, y0 + ch), avatar=(x0 + ax, y0 + ay, x0 + ax + D, y0 + ay + D), title_px=TFS * u, u=u,
                title_bb=[off(bb) for bb in boxes], bio_bb=off(bio_bb), hat=(hx0 + hb[0], hy0 + hb[1], hx0 + hb[2], hy0 + hb[3]))
    return lay, info

def soft_place(canvas, layer, x, y, blur=18, off=(0, 14), strength=0.45, color=(0, 0, 0)):
    """P.shadow_under on a padded copy, so the blurred shadow is never cut at the layer's own edge."""
    m = int(blur * 3 + max(abs(off[0]), abs(off[1])) + 4); big = Image.new("RGBA", (layer.width + 2 * m, layer.height + 2 * m), (0, 0, 0, 0)); big.paste(layer, (m, m))
    P.shadow_under(canvas, big, x - m, y - m, blur=blur, off=off, strength=strength, color=color)

def rot_pt(p, size, ang):
    """where a point of a layer lands after layer.rotate(ang, expand=False) about the centre."""
    cx, cy = size[0] / 2, size[1] / 2; a = math.radians(ang); dx, dy = p[0] - cx, p[1] - cy
    return (cx + dx * math.cos(a) + dy * math.sin(a), cy - dx * math.sin(a) + dy * math.cos(a))

def rot_box(b, size, ang):
    pts = [rot_pt(p, size, ang) for p in [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])]]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))

# ------------------------------------------------------------------ the real Google capture (cropped and scaled only)
G_FILE = "ai_overview_light_2x_1322.png"   # the chat's capture of Dec 19, 13:22 PT (1213 x 980): it names her in its first sentence and says "self-aware"
G_CROP = (22, 12, 1166, 452)         # "AI Overview", the first paragraph with its source chip (rows 102-254), What is "Slopcore"? (298-331) and the first bullet (364-435); cut in the gap before the second bullet (468)
G_PARA1 = (30, 102, 1158, 254)       # the first paragraph (capture px)
G_NAMING = (30, 143, 1158, 172)      # its second line, the one with her name: "and creator Aditazzz on Instagram" (capture px)
def google_card(scale=1.2, pad=24, crop=G_CROP):
    """The real AI Overview capture, only cropped and scaled, on a white rounded card. -> (RGBA card, capture box inside it, naming-bullet box inside it)."""
    ov = Image.open(os.path.join(ROOT, "refs", "google", G_FILE)).convert("RGB"); crop_ = ov.crop(crop)
    w, h = int(round(crop_.width * scale)), int(round(crop_.height * scale)); crop_ = crop_.resize((w, h), Image.LANCZOS)
    card = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=28, fill=(255, 255, 255, 255))
    card.paste(crop_, (pad, pad)); nb = tuple(pad + (v - crop[i % 2]) * scale for i, v in enumerate(G_NAMING))
    return card, (pad, pad, pad + w, pad + h), nb

def piped_official(col, seed1=11, seed2=5, wfrac=0.84, hfrac=0.95, xh0=130):
    """"it's" over "official", piped for a light ground, the biggest that fits the clear box col. -> (img1, ink1, img2, ink2, xh, gap)."""
    xh = xh0
    while True:
        i2, k2 = P.piped("official", xh=xh, seed=seed2, on_light=True, colors=["green", "red", "lilac", "blue", "orange", "green", "red", "blue"])
        i1, k1 = P.piped("it's", xh=xh, seed=seed1, on_light=True, colors=["red", "blue", "lilac", "green"])
        gap = int(xh * 0.30); tot = (k1[3] - k1[1]) + gap + (k2[3] - k2[1]); wmax = max(k1[2] - k1[0], k2[2] - k2[0])
        if (tot <= (col[3] - col[1]) * hfrac and wmax <= (col[2] - col[0]) * wfrac) or xh < 30: return i1, k1, i2, k2, xh, gap
        xh = int(xh * min(0.97, max(0.80, min((col[3] - col[1]) * hfrac / tot, (col[2] - col[0]) * wfrac / wmax))))

# ------------------------------------------------------------------ the small present, "to: me / from: me"
def present(s=92):
    q = 4; Wc, Hc = int(s * 2.1 * q), int(s * 1.7 * q); im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bx0, by0, bw, bh = 0.18 * s * q, 0.62 * s * q, s * q, 0.78 * s * q; green = (198, 30, 40); dk = tuple(int(c * 0.78) for c in green); cream = P.PAL["lilac"]      # the film's present: red paper, lilac ribbon
    d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=5 * q, fill=green)
    d.rectangle([bx0 + bw * 0.62, by0, bx0 + bw, by0 + bh], fill=dk); d.rounded_rectangle([bx0 - 5 * q, by0 - 0.20 * s * q, bx0 + bw + 5 * q, by0 + 0.04 * s * q], radius=5 * q, fill=tuple(min(255, int(c * 1.16)) for c in green))
    d.rectangle([bx0 + bw * 0.40, by0 - 0.20 * s * q, bx0 + bw * 0.56, by0 + bh], fill=cream)                       # ribbon
    cx, cy = bx0 + bw * 0.48, by0 - 0.20 * s * q
    for sg in (-1, 1):                                                                                                 # bow: two soft loops and a knot
        lp = Image.new("RGBA", (int(0.34 * s * q), int(0.22 * s * q)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lp)
        ld.ellipse([0, 0, lp.width - 1, lp.height - 1], fill=cream, outline=(150, 128, 196), width=max(1, q // 2))
        ld.ellipse([lp.width * 0.30, lp.height * 0.30, lp.width * 0.72, lp.height * 0.70], fill=(168, 144, 214))
        lp = lp.rotate(sg * 24, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(lp, (int(cx + sg * 0.16 * s * q - lp.width / 2), int(cy - 0.13 * s * q - lp.height / 2)))
    d = ImageDraw.Draw(im); d.ellipse([cx - 0.065 * s * q, cy - 0.15 * s * q, cx + 0.065 * s * q, cy - 0.02 * s * q], fill=(206, 186, 240), outline=(150, 128, 196), width=max(1, q // 2))
    # the tag
    tw_, th_ = int(0.96 * s * q), int(0.54 * s * q); tag = Image.new("RGBA", (tw_, th_), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
    td.polygon([(0.16 * tw_, 0), (tw_ - 1, 0), (tw_ - 1, th_ - 1), (0.16 * tw_, th_ - 1), (0, th_ * 0.5)], fill=(250, 245, 234), outline=(190, 176, 154))
    td.ellipse([0.07 * tw_, th_ * 0.5 - 2.4 * q, 0.07 * tw_ + 4.8 * q, th_ * 0.5 + 2.4 * q], fill=(120, 100, 86))
    fh = font(F_HAND, 0.20 * s * q); mx_ = 0.16 * tw_ + (tw_ - 0.16 * tw_) / 2
    td.text((mx_, th_ * 0.29), "to: me", font=fh, fill=(150, 30, 36), anchor="mm"); td.text((mx_, th_ * 0.70), "from: me", font=fh, fill=(24, 84, 52), anchor="mm")
    tag = tag.rotate(-9, expand=True, resample=Image.BICUBIC)
    txp, typ = int(bx0 + bw * 0.80), int(by0 + bh * 0.24)
    d.line([(cx, cy - 0.06 * s * q), (txp + 0.06 * tw_, typ + tag.height * 0.42)], fill=(120, 100, 86), width=max(1, int(0.6 * q)))
    im.alpha_composite(tag, (txp, typ))
    return im.resize((Wc // q, Hc // q), Image.LANCZOS), (int(0.18 * s), int((0.62 + 0.78) * s))      # layer, (box left, box bottom) inside it

# ------------------------------------------------------------------ the frame
U_FILM = 1.27          # titles 38.6 * 1.27 = 49 px type at 1080 (1/22 of the frame height)
G_SCALE = 1.18         # the capture's body type (34 px in the 2x capture) lands at 40 px
def build(name="official_v3.png"):
    """The moment at about 119.5 s: the first title is on the profile, "it's official" is piped, Google confirms it."""
    P.CHECKS.clear()
    im = P.backdrop("ivory", seed=4).convert("RGB")
    prof = P.sugar_snow(im, y=1036, seed=6, amp=9)
    # --- the profile card, composed closer (one title on, as at this point of the song), tilted a little
    lay, info = profile_card(n_titles=1, u=U_FILM); ANG = 1.5
    layr = lay.rotate(ANG, resample=Image.BICUBIC, expand=False); small = layr.resize((lay.width // S2, lay.height // S2), Image.LANCZOS)
    def to_frame(b, ox, oy):
        rb = rot_box(b, lay.size, ANG); return tuple(int(round(v / S2)) + (ox if i % 2 == 0 else oy) for i, v in enumerate(rb))
    c = info["card"]; cwf, chf = (c[2] - c[0]) / S2, (c[3] - c[1]) / S2
    PX, PY = 40, int(996 - chf)                                  # the card's top-left in the frame (its bottom edge sits just above the snow)
    ox, oy = int(PX - c[0] / S2), int(PY - c[1] / S2)
    soft_place(im, small, ox, oy, blur=30, off=(0, 24), strength=0.24, color=(70, 46, 22))
    card_box = to_frame(c, ox, oy); hat_box = to_frame(info["hat"], ox, oy); av_box = to_frame(info["avatar"], ox, oy)
    name_box = to_frame(info["name"], ox, oy); handle_box = to_frame(info["handle"], ox, oy); loc_box = to_frame(info["loc"], ox, oy)
    tb = [to_frame(b, ox, oy) for b in info["title_bb"]] + [to_frame(info["bio_bb"], ox, oy)]
    # --- the Google capture, down to the end of the bullet that names her: over the profile's empty top-right corner only
    g, gin, gname = google_card(G_SCALE, 22); GX1, GY0 = 1894, 26; gx, gy = GX1 - g.width, GY0
    soft_place(im, g, gx, gy, blur=26, off=(0, 20), strength=0.22, color=(70, 46, 22))
    g_box = (gx, gy, gx + g.width, gy + g.height); cap_box = (gx + gin[0], gy + gin[1], gx + gin[2], gy + gin[3])
    P.check("Google capture in its card", cap_box, g_box, axis="xy")
    # --- "it's official", piped: the clear box right of the profile, under the capture
    col = (card_box[2] + 30, g_box[3] + 24, W - 104, 1018)          # clear of the hidden present in the bottom right corner
    cxm, cym = (col[0] + col[2]) / 2, (col[1] + col[3]) / 2
    i1, k1, i2, k2, xh, gap = piped_official(col)
    h1, h2 = k1[3] - k1[1], k2[3] - k2[1]; tot = h1 + gap + h2; top = cym - tot / 2
    b1 = P.put(im, i1, k1, cxm, top + h1 / 2); b2 = P.put(im, i2, k2, cxm, top + h1 + gap + h2 / 2)
    blk = (min(b1[0], b2[0]), b1[1], max(b1[2], b2[2]), b2[3])
    P.check("\"it's\" on the column axis", b1, col, axis="x"); P.check("\"official\" on the column axis", b2, col, axis="x")
    P.check("\"it's official\" block in the clear box", blk, col, axis="xy")
    # --- the small present on the sugar snow, bottom right (hidden)
    pr, (pbl, pbb) = present(40); px = W - 26 - pr.width; py = int(prof[px + pr.width // 2] + 8 - pbb)
    soft_place(im, pr, px, py, blur=8, off=(0, 5), strength=0.22, color=(60, 40, 20)); pr_box = (px, py, px + pr.width, py + pr.height)
    # --- asterisk flakes, a different colour each, off everything we read
    avoid = [card_box, hat_box, g_box, b1, b2, pr_box]; placed = []
    for j, cn in enumerate(["red", "green", "blue", "lilac", "orange", "green", "blue", "red", "lilac"]):
        region = (col[0] + 4, col[1] + 4, col[2] - 4, col[3] - 24) if j < 5 else (36, 30, g_box[0] - 30, card_box[1] - 30)
        placed += P.flakes(im, n=1, seed=40 + j * 3, avoid=avoid + placed, color=P.PAL[cn], sizes=(20, 36), region=region, margin=18)
    # --- numbers for CHECKS.md
    def note(s): P.CHECKS.append(s); print(s, flush=True)
    def inside(b, m=0): return b[0] >= m and b[1] >= m and b[2] <= W - m and b[3] <= H - m
    def hit(a, b, m=0): return a[0] < b[2] + m and a[2] > b[0] - m and a[1] < b[3] + m and a[3] > b[1] - m
    tpx = info["title_px"]; fb = font(F_BOLD, tpx).getbbox("Principal Slopcore Architect"); th_ = fb[3] - fb[1]
    note(f"{'PASS' if tpx >= 49 else 'FAIL'}  profile titles: InterDisplay Bold {tpx:.1f} px type = 1/{H / tpx:.1f} of the frame height (bar: 49 px = 1/22); ink height of \"Principal Slopcore Architect\" {th_} px")
    note(f"INFO  profile name {58 * U_FILM:.0f} px, handle {40.5 * U_FILM:.0f} px, location and link row {40.2 * U_FILM:.0f} px: retyped (Inter Display Bold) at the first film's measured sizes and positions x {U_FILM}; badge, pin and link icons redrawn as shapes; bio emoji from Apple Color Emoji")
    body = 34 * G_SCALE
    note(f"{'PASS' if G_SCALE >= 1.0 else 'FAIL'}  Google capture {G_FILE} shown at {G_SCALE}x, rows {G_CROP[1]}-{G_CROP[3]} (AI Overview, the first paragraph with its source chip, What is \"Slopcore\"?, the first bullet), cropped between paragraphs and scaled only: body type about {body:.0f} px = 1/{H / body:.0f} of the frame height ({body / 3:.1f} px at 640 wide)")
    nb = tuple(int(round(v)) + (gx if i % 2 == 0 else gy) for i, v in enumerate(gname))
    note(f"{'PASS' if inside(nb, 20) else 'FAIL'}  the line that names her (\"and creator Aditazzz on Instagram\", second line of the first paragraph) is on the card at {nb}")
    note(f"INFO  piped x-height {xh} px; \"it's\" {b1[2]-b1[0]}x{b1[3]-b1[1]} px, \"official\" {b2[2]-b2[0]}x{b2[3]-b2[1]} px; block {blk[2]-blk[0]}x{blk[3]-blk[1]} px = 1/{H / (blk[3]-blk[1]):.1f} of the frame height")
    for nm, b in [("profile card", card_box), ("Santa hat", hat_box), ("Google card", g_box), ("piped block", blk), ("present", pr_box)]:
        note(f"{'PASS' if inside(b, 20) else 'FAIL'}  {nm} inside the frame with 20 px to spare: {tuple(int(v) for v in b)}")
    texts = [("name + badge", name_box), ("handle", handle_box), ("location + link row", loc_box)] + [("title/bio row", b) for b in tb] + [("her photo", av_box), ("Santa hat", hat_box)]
    worst = min((max(g_box[0] - b[2], b[1] - g_box[3]), nm) for nm, b in texts)
    note(f"{'PASS' if not any(hit(g_box, b, 12) for _, b in texts) else 'FAIL'}  Google card covers no profile text, photo or hat (it lies over the card's empty top-right corner only; closest: {worst[1]}, {int(worst[0])} px clear)")
    note(f"{'PASS' if not hit(blk, card_box, 20) and not hit(blk, g_box, 14) and not hit(blk, pr_box, 14) else 'FAIL'}  piped words clear of the profile card ({blk[0] - card_box[2]} px), the Google card ({blk[1] - g_box[3]} px) and the present")
    note(f"{'PASS' if info['hat_cover'] < 0.22 else 'FAIL'}  Santa hat: over the middle of her photo the trim covers the top {info['hat_cover'] * 100:.0f}% (her hairline; her face starts at about 30%)")
    P.save_checks(os.path.splitext(name)[0])
    im.save(os.path.join(OUT, name))
    im.resize((640, 360), Image.LANCZOS).save(os.path.join(WORK, os.path.splitext(name)[0] + "_640.jpg"), quality=90)
    return im, dict(card=card_box, hat=hat_box, g=g_box, blk=blk, pr=pr_box, av=av_box, name=name_box, naming=nb)

if __name__ == "__main__":
    im, bx = build()
    if "crops" in sys.argv:
        g = bx["g"]; c = bx["card"]
        cs = [im.crop((c[0], c[1] - 150, c[0] + 960, c[1] - 150 + 540)), im.crop((g[2] - 960, g[1], g[2], g[1] + 540)), im.crop((c[0], c[3] - 480, c[0] + 960, c[3] + 60)), im.crop((960, 540, 1920, 1080))]
        sh = Image.new("RGB", (1920, 1080)); [sh.paste(c_, ((i % 2) * 960, (i // 2) * 540)) for i, c_ in enumerate(cs)]
        sh.save(os.path.join(WORK, "_v2_crops.jpg"), quality=90)
    print("saved", os.path.join(OUT, "official_v3.png"))
