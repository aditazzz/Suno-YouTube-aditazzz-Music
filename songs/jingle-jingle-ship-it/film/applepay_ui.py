"""r2 (her f5558 note: "Apple Pay thing looks cheap. Just small white text. We can use the actual Apple Pay interface"):
an iPhone (Pro, titanium) showing the real iOS Apple Pay sheet in dark mode, built to Apple's layout in SF Pro (the system font):
 Pay mark + close button, the card row (card art, card name, last four, chevron), the line item and the "Pay Anthropic" total,
and the confirm area ("Confirm with Side Button" -> Face ID -> Done). Drawn at 2x and scaled down, so it is crisp at 1080p.

    lay, info = phone(S, click, face, done)     S = frame px per iOS point; the three states 0..1
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SF = "/System/Library/Fonts/SFNS.ttf"
SCR_W, SCR_H, SCR_R = 393, 852, 55            # iPhone 15/16 Pro screen, points
BEZ, RIM = 9.0, 2.6                           # black border and the titanium rim, points
SHEET_H = 440                                 # the Apple Pay sheet's height from the bottom of the screen, points
ITEM, MERCHANT, AMOUNT = "Claude Ultra (another one)", "Anthropic", "$200.00"
CARD_NAME, CARD_NUM = "Slop Empire Business", "•••• 1225"
WHITE, GREY, GREY2, SEP, BG = (255, 255, 255), (152, 152, 159), (99, 99, 104), (58, 58, 61), (28, 28, 30)
_F = {}
def sf(pt, weight=400, k=1.0):
    key = (round(pt * k, 2), weight)
    if key not in _F:
        f = ImageFont.truetype(SF, max(4, int(round(pt * k))))
        try: f.set_variation_by_axes([100, max(17, min(96, pt)), 400, weight])
        except Exception: pass
        _F[key] = f
    return _F[key]

def card_art(w, h):
    """a festive business card: deep red with a gold foil snowflake pattern and an EMV chip (no bank, no network logo)."""
    q = 4; W, H = int(w * q), int(h * q); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(0.55 + 0.45 * (1 - (xx / W * 0.7 + yy / H * 0.3)), 0, 1)
    col = np.stack([150 + 70 * g, 14 + 16 * g, 30 + 18 * g], -1)
    im = Image.fromarray(col.astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(im)
    for (cx, cy, r) in [(0.78, 0.30, 0.20), (0.62, 0.78, 0.12), (0.92, 0.80, 0.10)]:
        cx, cy, r = cx * W, cy * H, r * H
        for a in range(6):
            t = a * math.pi / 3; d.line([(cx, cy), (cx + r * math.cos(t), cy + r * math.sin(t))], fill=(232, 196, 120, 200), width=max(1, q))
    d.rounded_rectangle([W * 0.10, H * 0.36, W * 0.27, H * 0.62], radius=q * 1.5, fill=(214, 182, 112, 255), outline=(170, 136, 70, 255), width=max(1, q // 2))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], radius=int(0.10 * H), fill=255); im.putalpha(m)
    return im.resize((int(round(w)), int(round(h))), Image.LANCZOS)

def faceid_glyph(d, cx, cy, size, k, color, spin=0.0):
    """the Face ID glyph (four corner brackets, eyes, nose, smile), stroke in points * k; spin 0..1 turns the brackets into a ring of dashes."""
    s = size * k; r = s / 2; lw = max(2, int(round(2.6 * k))); c = 0.30 * s
    if spin > 0:
        n = 24
        for i in range(n):
            a = 2 * math.pi * i / n + spin * 4.0; on = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(a * 2 - spin * 12))
            x0, y0 = cx + r * 0.80 * math.cos(a), cy + r * 0.80 * math.sin(a); x1, y1 = cx + r * 1.0 * math.cos(a), cy + r * 1.0 * math.sin(a)
            d.line([(x0, y0), (x1, y1)], fill=tuple(int(v * on) for v in color), width=lw)
        return
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ax, ay = cx + sx * r, cy + sy * r
        d.line([(ax, ay - sy * c), (ax, ay - sy * 0.06 * s)], fill=color, width=lw); d.line([(ax - sx * c, ay), (ax - sx * 0.06 * s, ay)], fill=color, width=lw)
        d.arc([min(ax, ax - sx * 0.14 * s), min(ay, ay - sy * 0.14 * s), max(ax, ax - sx * 0.14 * s), max(ay, ay - sy * 0.14 * s)], 0, 360, fill=None)
    for ex in (-0.17, 0.17): d.line([(cx + ex * s, cy - 0.14 * s), (cx + ex * s, cy - 0.04 * s)], fill=color, width=lw)
    d.line([(cx + 0.01 * s, cy - 0.12 * s), (cx + 0.01 * s, cy + 0.05 * s), (cx - 0.05 * s, cy + 0.05 * s)], fill=color, width=lw, joint="curve")
    d.arc([cx - 0.20 * s, cy - 0.06 * s, cx + 0.20 * s, cy + 0.24 * s], 30, 150, fill=color, width=lw)

def check_glyph(d, cx, cy, size, k, color, u):
    """the Done check: a circle, then the tick drawn in (u 0..1)."""
    s = size * k; r = s / 2; lw = max(2, int(round(3.0 * k)))
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * min(1, u * 1.6), fill=color, width=lw)
    pts = [(cx - 0.22 * s, cy + 0.01 * s), (cx - 0.06 * s, cy + 0.17 * s), (cx + 0.24 * s, cy - 0.15 * s)]; v = max(0.0, u * 1.6 - 0.6)
    if v > 0:
        L1 = math.dist(pts[0], pts[1]); L2 = math.dist(pts[1], pts[2]); L = (L1 + L2) * min(1, v)
        if L <= L1: d.line([pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * L / L1, pts[0][1] + (pts[1][1] - pts[0][1]) * L / L1)], fill=color, width=lw)
        else:
            f = (L - L1) / L2; d.line([pts[0], pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * f, pts[1][1] + (pts[2][1] - pts[1][1]) * f)], fill=color, width=lw, joint="curve")

def side_button_icon(d, cx, cy, k, color, glow):
    """iOS's 'Confirm with Side Button' glyph: the phone's outline with its side button lit, chevrons pointing at it."""
    w, h = 20 * k, 34 * k; lw = max(2, int(round(2.0 * k)))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=4.5 * k, outline=color, width=lw)
    bc = tuple(int(c1 + (c2 - c1) * glow) for c1, c2 in zip(color, (10, 132, 255)))
    d.rounded_rectangle([cx + w / 2 + 2.2 * k, cy - 9 * k, cx + w / 2 + 5.0 * k, cy + 1 * k], radius=1.4 * k, fill=bc)

def phone(S, click=0.0, face=0.0, done=0.0, q=2):
    """-> (RGBA layer of the whole phone, info). S: frame px per point."""
    k = S * q; bw = BEZ + RIM; Wp, Hp = int((SCR_W + 2 * bw) * k), int((SCR_H + 2 * bw) * k); ox, oy = bw * k, bw * k
    im = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # titanium rim (a vertical brushed gradient), the black border, the screen
    rim = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); yy = np.linspace(0, 1, Hp, dtype=np.float32)[:, None]; xx = np.linspace(0, 1, Wp, dtype=np.float32)[None, :]
    g = 0.78 + 0.18 * np.cos(xx * 9.0) * 0.3 + 0.12 * (1 - yy) ; base = np.array((128, 124, 120), np.float32)
    ra = np.dstack([np.clip(base[None, None] * g[..., None] * np.ones((Hp, Wp, 1)), 0, 255), np.zeros((Hp, Wp, 1))]).astype(np.uint8)
    m = Image.new("L", (Wp, Hp), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, Wp - 1, Hp - 1], radius=(SCR_R + bw) * k, fill=255); rim = Image.fromarray(ra, "RGBA"); rim.putalpha(m); im.alpha_composite(rim)
    d.rounded_rectangle([RIM * k, RIM * k, Wp - 1 - RIM * k, Hp - 1 - RIM * k], radius=(SCR_R + BEZ) * k, fill=(6, 6, 8, 255))
    # side buttons on the rim (right: the side button; left: action + volume)
    for (x0, y0, y1) in [(Wp - 1, 236, 318)]: d.rounded_rectangle([x0 - 0.6 * k, (y0 + bw) * k, x0 + 0.1 * k, (y1 + bw) * k], radius=k, fill=(96, 92, 88, 255))
    scr = Image.new("RGBA", (int(SCR_W * k), int(SCR_H * k)), (0, 0, 0, 255)); sd = ImageDraw.Draw(scr)
    # behind the sheet: the merchant's checkout page, dimmed by the sheet's scrim
    sd.rectangle([0, 0, scr.width, scr.height], fill=(245, 242, 236, 255))
    for i, (y, w) in enumerate([(70, 210), (110, 300), (150, 260), (230, 330), (270, 300), (310, 180), (360, 330)]):
        sd.rounded_rectangle([20 * k, y * k, (20 + w) * k, (y + (22 if i == 0 else 12)) * k], radius=4 * k, fill=(200, 194, 184, 255) if i else (60, 56, 52, 255))
    sd.rounded_rectangle([20 * k, 300 * k + 120 * k, 373 * k, 352 * k + 120 * k], radius=12 * k, fill=(204, 120, 92, 255))
    scr = Image.alpha_composite(scr, Image.new("RGBA", scr.size, (0, 0, 0, 150))); sd = ImageDraw.Draw(scr)
    # the sheet
    y0 = SCR_H - SHEET_H; P = lambda x, y: (x * k, (y0 + y) * k)
    sd.rounded_rectangle([0, y0 * k, scr.width, scr.height + 60 * k], radius=38 * k, fill=BG + (255,))
    # header:  Pay, close button
    fl = sf(25, 600, k); sd.text(P(20, 38), "Pay", font=fl, fill=WHITE, anchor="lm"); pay_bb = sd.textbbox(P(20, 38), "Pay", font=fl, anchor="lm")
    cx, cy = P(SCR_W - 20 - 15, 38); r = 15 * k; sd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(48, 48, 51, 255))
    for sgn in (-1, 1): sd.line([(cx - 4.6 * k, cy - sgn * 4.6 * k), (cx + 4.6 * k, cy + sgn * 4.6 * k)], fill=(168, 168, 174, 255), width=max(2, int(2.2 * k)))
    # the card row
    ca = card_art(54 * k, 34 * k); scr.alpha_composite(ca, (int(20 * k), int((y0 + 104 - 17) * k)))
    sd.text(P(88, 94), CARD_NAME, font=sf(17, 590, k), fill=WHITE, anchor="ls"); sd.text(P(88, 117), CARD_NUM, font=sf(15, 400, k), fill=GREY, anchor="ls")
    vx, vy = P(SCR_W - 26, 104); sd.line([(vx - 4 * k, vy - 7 * k), (vx + 2.5 * k, vy), (vx - 4 * k, vy + 7 * k)], fill=GREY2, width=max(2, int(2.4 * k)), joint="curve")
    sd.line([P(20, 146), P(SCR_W, 146)], fill=SEP, width=max(1, int(0.8 * k)))
    # the summary: the line item, then the total
    sd.text(P(20, 180), ITEM, font=sf(15, 400, k), fill=GREY, anchor="ls"); sd.text(P(SCR_W - 20, 180), AMOUNT, font=sf(15, 400, k), fill=GREY, anchor="rs")
    sd.text(P(20, 216), "Pay " + MERCHANT, font=sf(17, 590, k), fill=WHITE, anchor="ls"); sd.text(P(SCR_W - 20, 216), AMOUNT, font=sf(17, 590, k), fill=WHITE, anchor="rs")
    item_bb = sd.textbbox(P(20, 180), ITEM, font=sf(15, 400, k), anchor="ls"); tot_bb = sd.textbbox(P(20, 216), "Pay " + MERCHANT, font=sf(17, 590, k), anchor="ls")
    sd.line([P(20, 240), P(SCR_W, 240)], fill=SEP, width=max(1, int(0.8 * k)))
    # the confirm area
    gx, gy = P(SCR_W / 2, 300)
    if done > 0:
        check_glyph(sd, gx, gy, 50, k, (10, 132, 255), done); sd.text(P(SCR_W / 2, 360), "Done", font=sf(15, 590, k), fill=WHITE, anchor="ms")
    elif face > 0:
        faceid_glyph(sd, gx, gy, 50, k, WHITE, spin=face); sd.text(P(SCR_W / 2, 360), "Face ID", font=sf(15, 400, k), fill=GREY, anchor="ms")
    else:
        side_button_icon(sd, gx, gy - 4 * k, k, WHITE, click); sd.text(P(SCR_W / 2, 360), "Confirm with Side Button", font=sf(15, 400, k), fill=WHITE, anchor="ms")
    sd.rounded_rectangle([(SCR_W / 2 - 67) * k, (SCR_H - 13) * k, (SCR_W / 2 + 67) * k, (SCR_H - 8) * k], radius=3 * k, fill=(240, 240, 244, 255))     # home indicator
    sm = Image.new("L", scr.size, 0); ImageDraw.Draw(sm).rounded_rectangle([0, 0, scr.width - 1, scr.height - 1], radius=SCR_R * k, fill=255); scr.putalpha(sm)
    im.alpha_composite(scr, (int(ox), int(oy)))
    # the glass: a faint diagonal sheen
    sh = np.zeros((Hp, Wp), np.float32); yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32); band = (xx / Wp * 0.9 + yy / Hp * 0.45); sh = np.exp(-((band - 0.62) / 0.10) ** 2) * 5
    a = np.asarray(im, np.float32).copy(); inside = np.asarray(m, np.float32) / 255; a[..., :3] = np.clip(a[..., :3] + (sh * inside)[..., None], 0, 255); im = Image.fromarray(a.astype(np.uint8), "RGBA")
    # the side button pressed twice: a soft blue glow on the rim
    if click > 0:
        gl = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle([Wp - 7 * k, (236 + bw) * k, Wp + 2 * k, (318 + bw) * k], radius=3 * k, fill=(10, 132, 255, int(200 * click)))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(4 * k)))
    out = im.resize((Wp // q, Hp // q), Image.LANCZOS)
    sc = lambda b: tuple(v / q for v in (b[0] + ox, b[1] + oy, b[2] + ox, b[3] + oy))
    info = dict(size=out.size, screen=(ox / q, oy / q, ox / q + SCR_W * S, oy / q + SCR_H * S), sheet_top=(oy / q + y0 * S), pay=sc(pay_bb), item=sc(item_bb), total=sc(tot_bb),
                px_per_pt=S, smallest_type_px=15 * S)
    return out, info

if __name__ == "__main__":
    import sys
    outs = []
    for st in ((0.6, 0, 0), (0, 0.5, 0), (0, 0, 1)):
        lay, info = phone(2.3, *st); outs.append(lay.crop((0, lay.height - 1060, lay.width, lay.height)))
    bg = Image.new("RGB", (sum(o.width for o in outs) + 40, 1100), (30, 40, 70))
    for i, o in enumerate(outs): bg.paste(o, (10 + i * (o.width + 10), 20), o)
    bg.resize((bg.width // 3, bg.height // 3), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/phone.jpg", quality=88); print(info)
