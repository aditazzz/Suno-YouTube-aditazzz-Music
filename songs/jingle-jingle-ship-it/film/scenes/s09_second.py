"""s09_second (144.24-153.26 s): the stop. "What's the second one for?" / "To check the first one's work." / "And who checks the second?" /
"...My birthday is next month." / "...and Valentine's Day the month after that".
Living-room cast plates, cut on the lines (grey cards until they land), a beat on her, then the wall calendar FULL FRAME, built in 2D as a
real printed wall calendar page: JANUARY 2027 (weeks start Monday, five full rows) with the WHOLE MONTH circled in red pen and
"my birthday (observed all month)" in handwriting, drawn on with her words; on "Valentine's Day" the page flips to FEBRUARY 2027
(exactly four rows) and the 14 gets a circle and a small heart. FIXES1: her birthday, January 23, is circled (she asked for it).

TO DROP THE PLATES IN: edit SHOTS (file names from build/cast_v1/MANIFEST.md). Nothing else.

  python render.py still 150.8        JJ_J=5 python render.py scene s09_second        python scenes/s09_second.py checks
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, cv2
from PIL import Image, ImageDraw
import core as C, pipe as P, stops as ST

T0, T1 = 144.24, 153.26
A, B_, C_ = ["living_room_a*", "living*neutral*"], ["living_room_b*", "living*hope*"], ["living_room_c*", "living*deadpan*"]
SP = C.SPOKEN
SHOTS = [
    (144.24, C_, "living_room (c)", 'Claude looks at her, deadpan: "What\'s the second one for?"',  (1.000, 1.010, 0.60, 0.45)),
    (145.44, B_, "living_room (b)", 'she looks at Claude: "To check the first one\'s work."',         (1.000, 1.012, 0.40, 0.45)),
    (147.04, C_, "living_room (c)", 'Claude, deadpan: "And who checks the second?"',                  (1.010, 1.020, 0.60, 0.45)),
    (148.10, None, "calendar", "CALENDAR",                                                            (1.000, 1.022, 0.50, 0.50)),      # r2: the calendar comes in at 148.10 (the 0.54 s beat on plate (a) is gone) so January holds longer
]
# FIXES1 (Dec 19, her note on cut5 p07: "My birthday is January 23"): the 23rd is circled with a small heart and labelled "my birthday";
# the joke stays: the whole month is then lightly circled and "(observed all month)" written smaller under the label.
BDAY = 23
T_C23 = (148.74, 149.10); T_H23 = (149.10, 149.30)   # the 23rd circled, then a small heart, on "...My birthday is next month." (148.68-150.02)
T_HAND = (149.30, 149.70)        # "my birthday" is written in, under the 23rd's column
T_ARROW = (149.70, 149.84)       # a short arrow from the label up to the circle
T_CIRC = (149.84, 150.34)        # then the pen goes lightly round the whole month
T_OBS = (149.88, 150.36)         # and "(observed all month)" is written smaller under "my birthday"
T_FLIP = (151.32, 151.68)        # the page turns on "...and Valentine's Day" (151.10-151.70)
T_C14 = (151.80, 152.20); T_HEART = (152.22, 152.52)       # the 14 is circled, then a small heart, on "the month after that"
SETTLED = [144.8, 146.2, 147.6, 148.4, 150.8, 152.9]
NOTE = "my birthday"; OBS = "(observed all month)"; NOTE_PX, OBS_PX = 76, 64                 # r2 (her f4532 note): bigger, and the camera pushes in on the 23rd (ZOOM below)
# r2: the camera pushes in on the 23rd and the notes strip while "my birthday (observed all month)" is written, holds there, and pulls back for the page turn
ZOOM_IN = (148.98, 149.56); ZOOM_OUT = (151.20, 151.62); ZOOM_Z = 1.80; ZOOM_C = (1150, 768)

# ------------------------------------------------------------------ the printed page
PW, PH, TOP = 1120, 878, 56                   # page size; TOP = room inside the layer above the page for the wire hanger and the pin
MX, BIND, HEAD, WK, GRID_H, NOTES = 42, 40, 150, 66, 500, 104
PX0, PY0 = (C.W - PW) // 2, 84                # the page's top-left in the frame
PAPER = (251, 247, 239); RULE = (218, 210, 198); PRINT = (74, 64, 58); FAINT = (198, 190, 180); SUN = (200, 44, 48); PEN = (204, 38, 46)
WEEK = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
def _s09_page(name, year, first, ndays, prev_last, seed, colors, grid_h=GRID_H):
    """a wall calendar page. first: weekday of the 1st (0 = Monday). prev_last: last day of the month before (its days fill the leading cells
    in grey, as printed calendars do). -> (RGBA layer PW x (PH+TOP), geometry in layer pixels)."""
    rs = np.random.RandomState(seed); h, w = PH, PW
    n1 = cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2); fib = cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=8, sigmaY=0.7)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); fall = 1.02 - 0.05 * (xx / w * 0.4 + yy / h * 0.6); edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); eg = 0.965 + 0.035 * np.clip(edge / 7.0, 0, 1)
    tex = (1 + 0.010 * n1 / (n1.std() + 1e-6) + 0.008 * fib / (fib.std() + 1e-6)) * fall * eg
    page = Image.fromarray(np.clip(np.array(PAPER, np.float32)[None, None] * tex[..., None], 0, 255).astype(np.uint8), "RGB"); d = ImageDraw.Draw(page)
    gx0, gx1 = MX, w - MX; hy0 = BIND; wy0 = BIND + HEAD; gy0 = wy0 + WK; gy1 = gy0 + GRID_H; cw = (gx1 - gx0) / 7.0
    GRID_H_ = grid_h; gy1 = gy0 + GRID_H_
    cells = [None] * first + list(range(1, ndays + 1)); rows = int(math.ceil(len(cells) / 7)); cells += [None] * (rows * 7 - len(cells)); ch = GRID_H_ / rows
    # header: the month in chenille capitals and the year, one block centred on the page
    mo = C.chen(name, h=92, seed=seed, colors=colors); fy = C.mono(60, True); yb = fy.getbbox(str(year)); gap = 36; tot = mo.w + gap + (yb[2] - yb[0]); x = w / 2 - tot / 2; hcy = hy0 + HEAD / 2 + 4
    lay = page.convert("RGBA"); mb = mo.draw(lay, x + mo.w / 2, hcy); d = ImageDraw.Draw(lay)
    yx = x + mo.w + gap - yb[0]; yyy = hcy - (yb[1] + yb[3]) / 2; d.text((yx, yyy), str(year), font=fy, fill=PRINT); ybx = (yx + yb[0], yyy + yb[1], yx + yb[2], yyy + yb[3])
    # weekday row and the grid
    fw = C.mono(49, True); fn = C.mono(56, True); wk_boxes = []; day_boxes = {}; grey_boxes = []
    d.line([(gx0, wy0), (gx1, wy0)], fill=PRINT, width=3)
    for c in range(7): wk_boxes.append(C.text_c(d, gx0 + (c + 0.5) * cw, wy0 + WK / 2, WEEK[c], fw, SUN if c == 6 else PRINT))
    for r in range(rows + 1): d.line([(gx0, gy0 + r * ch), (gx1, gy0 + r * ch)], fill=RULE if 0 < r < rows else PRINT, width=2 if 0 < r < rows else 3)
    for c in range(1, 7): d.line([(gx0 + c * cw, gy0), (gx0 + c * cw, gy1)], fill=RULE, width=2)
    for i, day in enumerate(cells):
        r, c = divmod(i, 7); cx, cy = gx0 + (c + 0.5) * cw, gy0 + (r + 0.5) * ch
        if day is None:
            if i < first: grey_boxes.append(C.text_c(d, cx, cy, str(prev_last - first + 1 + i), fn, FAINT))       # the month before, in grey
            else: grey_boxes.append(C.text_c(d, cx, cy, str(i - first - ndays + 1), fn, FAINT))                   # the month after
        else: day_boxes[day] = (C.text_c(d, cx, cy, str(day), fn, SUN if c == 6 else PRINT), (gx0 + c * cw, gy0 + r * ch, gx0 + (c + 1) * cw, gy0 + (r + 1) * ch))
    # the wire binding along the top edge, the hanger and the pin (drawn at 2x)
    q = 2; out = Image.new("RGBA", (w * q, (h + TOP) * q), (0, 0, 0, 0)); out.paste(lay.resize((w * q, h * q), Image.BICUBIC), (0, TOP * q)); d = ImageDraw.Draw(out)
    pitch = 28; n = int((w - 2 * 30) // pitch); x_start = (w - (n - 1) * pitch) / 2
    for k in range(n):
        x = x_start + k * pitch
        if abs(x - w / 2) < 64: continue                                                                  # the gap for the hanger
        d.rounded_rectangle([(x - 5) * q, (TOP + 12) * q, (x + 5) * q, (TOP + 26) * q], radius=3 * q, fill=(58, 54, 60, 255))        # the punched hole
        d.rounded_rectangle([(x - 4) * q, (TOP - 9) * q, (x + 4) * q, (TOP + 21) * q], radius=4 * q, fill=(176, 180, 190, 255), outline=(112, 116, 128, 255), width=q)   # the wire loop
        d.line([((x - 1.5) * q, (TOP - 6) * q), ((x - 1.5) * q, (TOP + 17) * q)], fill=(232, 236, 242, 255), width=q)
    d.arc([(w / 2 - 52) * q, (TOP - 44) * q, (w / 2 + 52) * q, (TOP + 44) * q], 180, 360, fill=(150, 154, 166, 255), width=4 * q)       # the hanger
    d.ellipse([(w / 2 - 13) * q, (TOP - 54) * q, (w / 2 + 13) * q, (TOP - 28) * q], fill=(200, 40, 46, 255), outline=(140, 20, 28, 255), width=q)   # a red pin
    d.ellipse([(w / 2 - 7) * q, (TOP - 50) * q, (w / 2 - 1) * q, (TOP - 44) * q], fill=(244, 150, 150, 255))
    out = out.resize((w, h + TOP), Image.LANCZOS)
    sh = lambda b: (b[0], b[1] + TOP, b[2], b[3] + TOP)
    geo = dict(grid=sh((gx0, gy0, gx1, gy1)), header=sh((gx0, hy0, gx1, wy0)), month=sh(mb), year=sh(ybx), title=sh((mb[0], min(mb[1], ybx[1]), ybx[2], max(mb[3], ybx[3]))),
               week=[sh(b) for b in wk_boxes], days={k: (sh(v[0]), sh(v[1])) for k, v in day_boxes.items()}, grey=[sh(b) for b in grey_boxes], rows=rows, cw=cw, ch=ch,
               notes=sh((gx0, gy1 + 6, gx1, h - 16)), page=(0, TOP, w, TOP + h), empty=sum(1 for i, v in enumerate(cells) if v is None and i >= first))
    return out, geo
def jan(): return P.cached(_s09_page, "JANUARY", 2027, 4, 31, 31, 3, grid_h=462, colors= ("blue", "lilac", "green", "red", "orange", "blue", "lilac"))        # Jan 1 2027 is a Friday
def feb(): return P.cached(_s09_page, "FEBRUARY", 2027, 0, 28, 31, 5, ("red", "lilac", "orange", "red", "lilac", "red", "orange", "lilac"))   # Feb 1 2027 is a Monday

# ------------------------------------------------------------------ the red pen
def _cut(pts, p):
    pts = np.asarray(pts, np.float32); seg = np.hypot(*np.diff(pts, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1] * C.clamp(p); n = int(np.searchsorted(cum, L))
    if n < 1: return None
    out = pts[:n + 1].copy()
    if n < len(pts): k = (L - cum[n - 1]) / max(seg[n - 1], 1e-6); out[n] = pts[n - 1] + (pts[n] - pts[n - 1]) * min(1.0, k)
    return out
def pen(lay, strokes, width=9, alpha=0.94):
    """strokes: [(points in layer px, progress 0..1)] drawn in red pen on the RGBA layer (2x, anti-aliased)."""
    q = 2; a = np.zeros((lay.height * q, lay.width * q), np.uint8); any_ = False
    for pts, p in strokes:
        c = _cut(pts, p)
        if c is None or len(c) < 2: continue
        cv2.polylines(a, [np.round(c * q * 8).astype(np.int32)], False, 255, int(width * q), cv2.LINE_AA, 3); any_ = True
    if not any_: return
    a = cv2.resize(a, (lay.width, lay.height), interpolation=cv2.INTER_AREA); ink = Image.new("RGBA", lay.size, PEN + (0,)); ink.putalpha(Image.fromarray((a * alpha).astype(np.uint8))); lay.alpha_composite(ink)
def month_loop(g, seed=4):
    """one hand-drawn loop round the whole month: just inside the grid's top and bottom rules, in the page's side margins, closing over its own start."""
    x0, y0, x1, y1 = g["grid"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; a = (x1 - x0) / 2 + 17; b = (y1 - y0) / 2 - 10; r_ = random.Random(seed); ph = [r_.uniform(0, 6.28) for _ in range(3)]; pts = []
    for k in range(260):
        u = k / 259; th = math.radians(-128 + 392 * u); wob = 1 + 0.007 * math.sin(3 * th + ph[0]) + 0.005 * math.sin(7 * th + ph[1]); inw = 1 - 0.022 * max(0.0, u - 0.86) / 0.14     # the tail comes in a little
        ct, st = math.cos(th), math.sin(th); n = 13.0; x = cx + a * wob * inw * math.copysign(abs(ct) ** (2 / n), ct); y = cy + b * wob * inw * math.copysign(abs(st) ** (2 / n), st); pts.append((x, y))
    return pts
def day_loop(g, day, seed=9):
    box = g["days"][day][0]; cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; a, b = (box[2] - box[0]) / 2 + 15, (box[3] - box[1]) / 2 + 13; r_ = random.Random(seed); ph = r_.uniform(0, 6.28)
    return [(cx + a * (1 + 0.03 * math.sin(2 * th + ph)) * math.cos(th), cy + b * (1 + 0.03 * math.sin(2 * th + ph)) * math.sin(th) + 2 * (th / 6.5)) for th in [math.radians(-110 + 400 * k / 79) for k in range(80)]]
def heart(g, day, size=24):
    cell = g["days"][day][1]; cx, cy = cell[2] - 20, cell[1] + 20; pts = []
    for k in range(60):
        th = 2 * math.pi * k / 59 + math.pi; x = 16 * math.sin(th) ** 3; y = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th)); pts.append((cx + x * size / 34, cy + y * size / 34 - 1))
    return pts
def _jan_text(n1, n2):
    """the handwriting, as far as it has been written: "my birthday" (70 px) centred under the 23rd's column in the notes strip, "(observed all month)"
    (44 px) under it. -> (RGBA layer the size of the page layer, box of the label, box of the small line)"""
    g = jan()[1]; lay = Image.new("RGBA", (PW, PH + TOP), PEN + (0,)); d = ImageDraw.Draw(lay); nb = g["notes"]; cell = g["days"][BDAY][1]
    f1, f2 = C.hand(NOTE_PX), C.hand(OBS_PX); b1 = d.textbbox((0, 0), NOTE, font=f1); b2 = d.textbbox((0, 0), OBS, font=f2); lg = 4
    hgt = (b1[3] - b1[1]) + lg + (b2[3] - b2[1]); cx = min(max((cell[0] + cell[2]) / 2, nb[0] + (b1[2] - b1[0]) / 2 + 8), nb[2] - max(b1[2] - b1[0], b2[2] - b2[0]) / 2 - 8)
    y1 = (nb[1] + nb[3]) / 2 - hgt / 2 - b1[1]; x1 = cx - (b1[0] + b1[2]) / 2; y2 = y1 + b1[3] + lg - b2[1]; x2 = cx - (b2[0] + b2[2]) / 2
    if n1: d.text((x1, y1), NOTE[:n1], font=f1, fill=PEN + (240,))
    if n2: d.text((x2, y2), OBS[:n2], font=f2, fill=PEN + (225,))
    return lay, (x1 + b1[0], y1 + b1[1], x1 + b1[2], y1 + b1[3]), (x2 + b2[0], y2 + b2[1], x2 + b2[2], y2 + b2[3])
def note_layer(n_chars):
    lay, b1, b2 = _jan_text(n_chars, len(OBS)); return lay, (min(b1[0], b2[0]), b1[1], max(b1[2], b2[2]), b2[3])
def arrow(g):
    """from the label's top left, up between the 30 and the 29 (on the column rule), curling into the circle round the 23rd"""
    _, lb, _ = _jan_text(1, 0); loop = np.array(day_loop(g, BDAY)); cell = g["days"][BDAY][1]; x_rule = cell[0]
    end = loop[np.argmin(np.hypot(loop[:, 0] - (x_rule + 6), loop[:, 1] - cell[3]))]; sx, sy = x_rule + 4, lb[1] - 10
    pts = [(sx + 3 * math.sin(k / 12 * math.pi) , sy + (end[1] + 8 - sy) * k / 12) for k in range(13)]
    pts.append((end[0] - 2, end[1] + 4)); head = [(end[0] - 15, end[1] + 16), (end[0] - 2, end[1] + 4), (end[0] + 5, end[1] + 21)]
    return pts, head
def jan_sheet(t):
    lay = jan()[0].copy(); g = jan()[1]
    pen(lay, [(day_loop(g, BDAY), C.ease(C.prog(t, T_C23[0], T_C23[1] - T_C23[0])))]); pen(lay, [(heart(g, BDAY), C.prog(t, T_H23[0], T_H23[1] - T_H23[0]))], width=6)
    pa = C.prog(t, T_ARROW[0], T_ARROW[1] - T_ARROW[0]); sh, hd = arrow(g); pen(lay, [(sh, min(1.0, pa * 1.4)), (hd, max(0.0, pa * 3.5 - 2.5))], width=5)
    pen(lay, [(month_loop(g), C.ease(C.prog(t, T_CIRC[0], T_CIRC[1] - T_CIRC[0])))], width=5, alpha=0.55)        # the whole month, lightly
    n1 = int(len(NOTE) * C.prog(t, T_HAND[0], T_HAND[1] - T_HAND[0]) + 1e-6); n2 = int(len(OBS) * C.prog(t, T_OBS[0], T_OBS[1] - T_OBS[0]) + 1e-6)
    if n1 or n2: lay.alpha_composite(_jan_text(n1, n2)[0])
    return lay
def feb_sheet(t):
    lay = feb()[0].copy(); g = feb()[1]; pen(lay, [(day_loop(g, 14), C.ease(C.prog(t, T_C14[0], T_C14[1] - T_C14[0])))]); pen(lay, [(heart(g, 14), C.prog(t, T_HEART[0], T_HEART[1] - T_HEART[0]))], width=6)
    return lay
_F = {}
def flipping(t):
    """January's sheet turning up and over the binding (it swings toward the lens, so it foreshortens and widens a little), February under it."""
    if "jan" not in _F: _F["jan"] = jan_sheet(T_FLIP[0])
    f = C.ease(C.prog(t, T_FLIP[0], T_FLIP[1] - T_FLIP[0])); th = f * math.pi / 2; lay = feb_sheet(t); sheet = _F["jan"]; y0 = TOP + BIND - 6; hs = PH + TOP - y0
    hh = hs * math.cos(th); dx = 0.05 * PW * math.sin(th)
    if hh < 3: return lay
    src = np.float32([[0, y0], [PW, y0], [PW, y0 + hs], [0, y0 + hs]]); pad = 80; dst = np.float32([[pad, y0], [pad + PW, y0], [pad + PW + dx, y0 + hh], [pad - dx, y0 + hh]])
    a = np.asarray(sheet).copy(); a[:y0, :, 3] = 0; M = cv2.getPerspectiveTransform(src, dst); wsz = (PW + 2 * pad, PH + TOP)
    wp = cv2.warpPerspective(a, M, wsz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); wp[..., :3] = (wp[..., :3].astype(np.float32) * (1 - 0.30 * math.sin(th))).astype(np.uint8)
    big = Image.new("RGBA", wsz, (0, 0, 0, 0)); big.paste(lay, (pad, 0))
    shd = Image.new("RGBA", wsz, (0, 0, 0, 0)); sd = ImageDraw.Draw(shd)                                 # the turning sheet's shadow on February
    for k in range(40): sd.line([(pad + 8, y0 + hh + k), (pad + PW - 8, y0 + hh + k)], fill=(30, 20, 14, int(70 * (1 - k / 40) * math.sin(th) ** 0.5)))
    m = np.asarray(lay.split()[3]).astype(np.float32) / 255; sa = np.asarray(shd).copy(); sa[:, pad:pad + PW, 3] = (sa[:, pad:pad + PW, 3] * m).astype(np.uint8); sa[:, :pad, 3] = 0; sa[:, pad + PW:, 3] = 0
    big.alpha_composite(Image.fromarray(sa, "RGBA")); big.alpha_composite(Image.fromarray(wp, "RGBA")); return big, pad

def _s09_bg():
    im = P.backdrop("night", seed=31, centre=(0.5, 0.48)).convert("RGB"); P.sugar_snow(im, y=1034, seed=33, amp=12)
    page_box = (PX0 - 40, 0, PX0 + PW + 40, PY0 + PH + 40); placed = []
    for j in range(8): placed += P.flakes(im, n=1, seed=140 + j * 3, avoid=[page_box, (0, 990, C.W, C.H)] + placed, color=P.PAL["white"], sizes=(22, 40), region=(50, 60, C.W - 50, 960), margin=26)
    pb = None
    try:
        import parcel as PC; pb = PC.tiny_present(im, 1752, 1052, 62)
    except Exception as e: print("s09_second: hidden present skipped:", e, flush=True)
    return im, pb, placed
def calendar(t):
    bg, pb, fl = P.cached(_s09_bg); im = C.snow(bg.copy(), t, n=46, seed=8, strength=0.7)               # the snow falls behind the page
    if t < T_FLIP[0]: lay, ox = jan_sheet(t), 0
    elif t < T_FLIP[1]:
        r = flipping(t); lay, ox = (r if isinstance(r, tuple) else (r, 0))
    else: lay, ox = feb_sheet(t), 0
    P.shadow_under(im, lay, PX0 - ox, PY0 - TOP, blur=24, off=(0, 20), strength=0.5, color=(2, 6, 20)); return im

def render(t):
    i, row, a, b = ST.shot(SHOTS, t, T1)
    if row[3] == "CALENDAR":
        u = C.ease(C.prog(t, ZOOM_IN[0], ZOOM_IN[1] - ZOOM_IN[0])) * (1 - C.ease(C.prog(t, ZOOM_OUT[0], ZOOM_OUT[1] - ZOOM_OUT[0])))
        z = C.lerp(1.0, ZOOM_Z, u) * (1 + 0.022 * C.prog(t, a, b - a)); cx, cy = C.lerp(C.W / 2, ZOOM_C[0], u), C.lerp(C.H / 2, ZOOM_C[1], u); w, h = C.W / z, C.H / z
        cx = min(max(cx, w / 2), C.W - w / 2); cy = min(max(cy, h / 2), C.H - h / 2); return C.crop_rect(calendar(t), (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return ST.cast_frame(row, t, a, b)[0]

def checks():
    P.CHECKS.clear(); hit = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]; fr = lambda b: (b[0] + PX0, b[1] + PY0 - TOP, b[2] + PX0, b[3] + PY0 - TOP)
    bg, pb, fl = P.cached(_s09_bg)
    for nm, (lay, g) in (("JANUARY", jan()), ("FEBRUARY", feb())):
        pg = fr(g["page"]); C.check(f"s09 {nm}: the page centred in the frame", pg, (0, 0, C.W, C.H))
        C.check(f"s09 {nm}: month + year as one block centred in the header", g["title"], g["header"], axis="xy", tol=3.0)
        dev = max(abs((b[0] + b[2]) / 2 - (g["grid"][0] + (c + 0.5) * g["cw"])) for c, b in enumerate(g["week"]))
        P.CHECKS.append(f"{'PASS' if dev <= 1.5 else 'FAIL'}  s09 {nm}: weekday labels centred on their columns (largest offset {dev:.1f} px); all 7 share one size (49 px) and one row")
        dv = max(max(abs((b[0] + b[2]) / 2 - (cl[0] + cl[2]) / 2), abs((b[1] + b[3]) / 2 - (cl[1] + cl[3]) / 2)) for b, cl in g["days"].values())
        P.CHECKS.append(f"{'PASS' if dv <= 1.5 else 'FAIL'}  s09 {nm}: all {len(g['days'])} day numbers centred in their cells (largest offset {dv:.1f} px), 56 px type in cells {g['cw']:.0f}x{g['ch']:.0f} px")
        P.CHECKS.append(f"{'PASS' if g['empty'] == 0 else 'FAIL'}  s09 {nm}: {g['rows']} rows, {g['empty']} empty cells after the last day (no empty last row); {len(g['grey'])} leading cells carry the month before in grey")
        C.check(f"s09 {nm}: the grid centred on the page", g["grid"], g["page"])
        P.CHECKS.append(f"{'PASS' if pg[1] >= 60 and pg[3] <= 990 else 'FAIL'}  s09 {nm}: the page (with its pin) sits in the sky: top {pg[1] - 54} px (pin), bottom {pg[3]} px, snow starts about 1022")
    g = jan()[1]; lp = np.array(month_loop(g)); lb = (lp[:, 0].min() - 5, lp[:, 1].min() - 5, lp[:, 0].max() + 5, lp[:, 1].max() + 5)
    ins = lb[0] >= g["page"][0] + 6 and lb[2] <= g["page"][2] - 6
    P.CHECKS.append(f"{'PASS' if ins else 'FAIL'}  s09 JANUARY: the pen loop stays on the page ({lb[0] - g['page'][0]:.0f} px from its left edge, {g['page'][2] - lb[2]:.0f} px from its right)")
    touch = [k for k, (b, cl) in g["days"].items() if any(b[0] - 6 <= x <= b[2] + 6 and b[1] - 6 <= y <= b[3] + 6 for x, y in lp)] + [i for i, b in enumerate(g["week"] + g["grey"]) if any(b[0] - 5 <= x <= b[2] + 5 and b[1] - 5 <= y <= b[3] + 5 for x, y in lp)]
    P.CHECKS.append(f"{'PASS' if not touch else 'FAIL'}  s09 JANUARY: the pen loop crosses no number and no weekday label ({len(touch)} touched)")
    nl, nb = note_layer(len(NOTE)); ins_n = nb[0] >= g["notes"][0] - 1 and nb[2] <= g["notes"][2] + 1 and nb[1] >= g["notes"][1] - 1 and nb[3] <= g["notes"][3] + 1
    P.CHECKS.append(f"{'PASS' if ins_n else 'FAIL'}  s09 JANUARY: 'my birthday' + '(observed all month)' inside the notes strip ({[round(v) for v in nb]} in {[round(v) for v in g['notes']]})")
    d3 = np.array(day_loop(g, BDAY)); h3 = np.array(heart(g, BDAY)); a3 = np.array(arrow(g)[0] + arrow(g)[1]); b3 = (min(d3[:, 0].min(), h3[:, 0].min()) - 5, min(d3[:, 1].min(), h3[:, 1].min()) - 5, max(d3[:, 0].max(), h3[:, 0].max()) + 5, max(d3[:, 1].max(), h3[:, 1].max()) + 5)
    o3 = [k for k, (b, cl) in g["days"].items() if k != BDAY and (hit(b3, b) or any(b[0] - 4 <= x <= b[2] + 4 and b[1] - 4 <= y <= b[3] + 4 for x, y in a3))]
    P.CHECKS.append(f"{'PASS' if not o3 else 'FAIL'}  s09 JANUARY: the circle and heart on the 23rd and the arrow touch no other number ({o3 or 'none'})")
    P.CHECKS.append(f"{'PASS' if nb[1] - lb[3] >= 6 else 'FAIL'}  s09 JANUARY: the handwriting is clear of the pen loop by {nb[1] - lb[3]:.0f} px; {NOTE_PX} px and {OBS_PX} px handwriting")
    g2 = feb()[1]; dl = np.array(day_loop(g2, 14)); hp = np.array(heart(g2, 14)); cell = g2["days"][14][1]; num = g2["days"][14][0]
    hb = (hp[:, 0].min() - 3, hp[:, 1].min() - 3, hp[:, 0].max() + 3, hp[:, 1].max() + 3); db = (dl[:, 0].min() - 5, dl[:, 1].min() - 5, dl[:, 0].max() + 5, dl[:, 1].max() + 5)
    gap = min(np.hypot(dl[:, None, 0] - hp[None, :, 0], dl[:, None, 1] - hp[None, :, 1]).min() - 8, 1e9)
    P.CHECKS.append(f"{'PASS' if gap >= 4 and not hit(hb, num) and hb[2] <= g2['page'][2] - 6 else 'FAIL'}  s09 FEBRUARY: the heart is clear of the circle ({gap:.0f} px) and of the 14, and on the page ({g2['page'][2] - hb[2]:.0f} px from its right edge)")
    others = [k for k, (b, cl) in g2["days"].items() if k != 14 and (hit(db, b) or hit(hb, b))]
    P.CHECKS.append(f"{'PASS' if not others else 'FAIL'}  s09 FEBRUARY: the circle and the heart touch no other number ({others or 'none'}); the circle stays on the page ({g2['page'][2] - db[2]:.0f} px from its right edge)")
    if pb: P.CHECKS.append(f"{'PASS' if pb[0] - fr(g['page'])[2] >= 60 else 'FAIL'}  s09: the small present is hidden on the snow, {pb[0] - fr(g['page'])[2]:.0f} px to the right of the page (not touching it)")
    fh = [f for f in fl if hit((f[0] - 8, f[1] - 8, f[2] + 8, f[3] + 8), (PX0, PY0 - TOP, PX0 + PW, PY0 + PH))]
    P.CHECKS.append(f"{'PASS' if not fh else 'FAIL'}  s09: {len(fl)} asterisk flakes, {len(fh)} touching the page")
    P.CHECKS.append("INFO  s09: on-screen copy: JANUARY 2027 / FEBRUARY 2027 / MON TUE WED THU FRI SAT SUN / day numbers / my birthday / (observed all month). Jan 1 2027 is a Friday (Jan 23 a Saturday), Feb 1 2027 a Monday, Feb 14 a Sunday. Her birthday (Jan 23) circled, as she asked.")
    gc = ST.cards(SHOTS); P.CHECKS.append(f"INFO  s09: {len(SHOTS)} shots, {len(gc)} still on grey cards: " + "; ".join(f"{a:.2f} {l}" for a, l, n in gc) + "; the calendar is built in 2D (not a plate)")
    C.save_checks("s09_second")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
