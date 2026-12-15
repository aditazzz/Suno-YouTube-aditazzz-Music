"""CUT 2 COPY (refine_DM, Dec 11 2026: cut1/work/D/ui_room.py + one joke at a time, see draw()). Segment D, VI: the fictional diagnostic display (canvas 1920x1080), composited onto the room's monitor.
Plain, neutral, unbranded: graphite, off-white, one amber for detections, Ultraviolet only in the meter.
Sync (master seconds, from the vocal-stem word times): Dear 138.52 / Meta 138.81 / A 140.92 / conversation 141.05 / is 143.45 /
not 143.77 / a 144.09 / conversion 144.33; band back 145.0; text 148.81, head 151.37, compliment 152.89, downforce 153.85,
wing 154.57, turn 155.21, harmless 155.77, everything 157.29."""
import math, json, os
import numpy as np
from PIL import Image
from d2 import Dr, font, clamp, ease, ease_out, smooth, lerp, back_out, typed, words_typed, warp_onto, load, HERE
A2D = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'animatic2', 'work', 'D'))  # V3: V2 data, read only
CW, CH = 1920, 1080
BG = (13, 14, 17, 255); FG = (236, 236, 232, 255); GREY = (138, 140, 146, 255); DIM = (70, 72, 78, 255)
AMBER = (255, 178, 52, 255); UV = (150, 84, 255, 255); RED = (232, 64, 52, 255)
HUB = (1420.0, 800.0); RAD = 290.0; HUB_R = 40.0
LINE1 = [(140.92, 141.0, 'A'), (141.05, 141.9, 'conversation')]
LINE2 = [(143.45, 143.7, 'is'), (143.77, 144.0, 'not'), (144.09, 144.3, 'a'), (144.33, 145.0, 'conversion.')]
SIGNALS = [(148.81, '+ TEXT TONE'), (151.37, '+ HEAD POSITION'), (152.89, '+ COMPLIMENT'), (155.77, '+ HARMLESS COMMENT')]
# CUT 2 FIX (fix_DBC, Dec 12 night): the band's return measured on the drum stem = 145.181 s (kick + bass, f4355.4; the mix jumps
# -35 -> -10 dB there). ENGAGEMENT DETECTED is on at full strength on f4355 (no fade, a 5-frame punch-in), and the screen's layout
# change, the meter and the needle's lift start on the same frame. Before f4355 the screen is Cut 1's.
HIT = 4355 / 30.0
SCR = 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789#%/<>='


def scrambled(old, new, ts, t):
    """the signal label swapping on its word: each character turns to random glyphs, then resolves left to right (no crossfade,
    never two labels on top of each other). Returns [(char, resolved)] for a fixed-width (mono) line. Pure function of the frame."""
    n = max(len(old), len(new)); fr = int(round(t * 30)); out = []
    for j in range(n):
        r = ts + 0.05 + 0.016 * j                                   # this character resolves (~0.3 s for the longest label)
        if t >= r: out.append((new[j] if j < len(new) else ' ', True)); continue
        o = old[j] if j < len(old) else ' '; nw = new[j] if j < len(new) else ' '
        if o == ' ' and nw == ' ': out.append((' ', True)); continue
        h = (fr * 7919 + j * 104729 + int(ts * 100) * 31) % 9973
        out.append((SCR[h % len(SCR)], False))
    return out


def confidence(t):
    c = 0.0
    c += 0.86 * ease_out((t - HIT) / 2.1)                        # the 2-bar lift: her complaint counted as engagement (from the hit)
    for ts, inc in ((148.81, 0.035), (151.37, 0.035), (152.89, 0.03), (155.77, 0.025)):
        c += inc * back_out((t - ts) / 0.35)
    return min(c, 0.999)


def cursor(dr, x, y, size, t, on=True):
    if on and (t * 2.0) % 1.0 < 0.6: dr.rect(x + 6, y + size * 0.12, x + 6 + size * 0.07, y + size * 1.02, fill=FG)


def wing_profile(x, y, w, h):
    """a rear-wing aerofoil (side profile) as a polygon"""
    pts = []
    for i in range(21):
        u = i / 20; pts.append((x + u * w, y - h * (0.55 * math.sin(math.pi * u ** 0.7) + 0.12 * (1 - u))))
    for i in range(20, -1, -1):
        u = i / 20; pts.append((x + u * w, y + h * (0.10 * math.sin(math.pi * u) - 0.05 * u)))
    return pts


def draw(dr, t):
    dr.rect(0, 0, CW, CH, fill=BG)
    # chrome: a plain fictional tool
    dr.text(80, 52, 'SIGNAL CLASSIFIER', 36, 'med', GREY)
    dr.text(CW - 80, 52, 'SESSION 0042', 36, 'reg', GREY, anchor='ra')
    live = 0.5 + 0.5 * math.sin(t * 6.0)
    dr.circle(CW - 80 - dr.tlen('SESSION 0042', 36) - 30, 72, 9, fill=(int(232 * live + 60), 64, 52, 255))
    dr.line([(80, 112), (CW - 80, 112)], DIM, 2)
    # ---- the transcript: big while she speaks, then it moves into the left column
    # CUT 2 (refine_DM, Dec 11; ChatGPT #7 "one joke at a time"): once the detection lands the quote steps back (grey, no label),
    # the left column moves in to x 200 (stays in frame through the push-in), COUNTED AS ENGAGEMENT is gone (the header says it),
    # and the signals are ONE line at a time instead of a growing list; the COMPLIMENT -> wing morph (read as a purple blob) is gone.
    # Before 145.45 s (f4364) the screen is exactly Cut 1's.
    # CUT 2 FIX (fix_DBC): the layout snaps on the band's hit (f4355), hard start, settled in ~0.4 s (was a 0.6 s ease from f4364)
    k = ease_out((t - HIT + 1 / 30) / 0.43) if t >= HIT else 0.0   # 0 = full screen, 1 = compact (top left)
    up = smooth(140.80, 141.15, t)                                 # "Dear Meta," makes room for the line
    X0 = lerp(120, 200, k)
    q_ = smooth(HIT + 0.35, HIT + 1.05, t); QC = tuple(int(lerp(FG[i], GREY[i], q_)) for i in range(3)) + (255,)
    a_vi = 255 if t < HIT else 0
    if a_vi > 0: dr.text(X0, lerp(170, 150, k), 'VOICE INPUT', lerp(36, 34, k), 'med', (*GREY[:3], a_vi))
    s_dm = typed('Dear', 138.52, 138.74, t) + ((' ' + typed('Meta,', 138.81, 139.25, t)) if t >= 138.81 else '')
    size_dm = lerp(lerp(220, 110, up), 52, k); y_dm = lerp(lerp(320, 220, up), 170, k)
    if t >= 138.33:
        dr.text(X0, y_dm, s_dm, size_dm, 'dlight', QC)
        if t < 140.92: cursor(dr, X0 + dr.tlen(s_dm, size_dm, 'dlight'), y_dm, size_dm, t)
    if t >= 140.92:
        l1 = words_typed(LINE1, t); l2 = words_typed(LINE2, t)
        sz = lerp(150, 52, k); x0 = X0
        y1 = lerp(420, 240, k); y2 = lerp(600, 306, k)
        dr.text(x0, y1, l1, sz, 'dlight', QC)
        dr.text(x0, y2, l2, sz, 'dlight', QC)
        if t < HIT:
            if l2: cursor(dr, x0 + dr.tlen(l2, sz, 'dlight'), y2, sz, t)
            else: cursor(dr, x0 + dr.tlen(l1, sz, 'dlight'), y1, sz, t)
    if k > 0:
        a = int(255 * smooth(HIT + 0.45, HIT + 0.95, t))
        dr.text(X0, 420, 'SENTIMENT: NEGATIVE', 52, 'med', (*GREY[:3], a))
    # ---- detection header + the confidence meter
    if t >= HIT:
        # CUT 2 FIX (fix_DBC): full strength on the hit frame, a short punch (1.10 -> 1.0 in 5 frames) instead of a 0.25 s fade-in
        pk = 1.0 + 0.10 * (1 - ease_out((t - HIT) / 0.17))
        flip = smooth(155.45, 155.65, t)
        head = ('ENGAGEMENT', 'DETECTED') if flip < 0.5 else ('PURCHASE', 'INTENT')
        col = AMBER if flip < 0.5 else RED
        sq = abs(1 - 2 * flip)                                         # a vertical flip of the two words
        cx = 1010 + dr.tlen('ENGAGEMENT', 104, 'dbold') / 2; cy = 160 + 116 + 52
        for i, w in enumerate(head):
            sz = 104 * max(sq, 0.05) * pk
            dr.text(cx - (cx - 1010) * pk, cy - (cy - (160 + i * 116 + (1 - sq) * 52)) * pk, w, sz, 'dbold', col)
        a_m = smooth(HIT, HIT + 0.25, t)
        tach = smooth(157.29, 157.42, t)
        # the arc: 180 deg (left) .. 360 deg (right), PIL angles clockwise from 3 o'clock
        dr.arc(*HUB, RAD, 180, 360, (*DIM[:3], int(255 * a_m)), 10)
        c = confidence(t); needle_v = c
        if tach > 0:
            rpm = lerp(c * 10.0, 1.0, ease((t - 157.29) / 0.12)) if t < 157.41 else lerp(1.0, 8.8, ease((t - 157.41) / 0.28)); needle_v = rpm / 10.0
            dr.arc(*HUB, RAD, 180 + 180 * 8.8 / 10, 360, (*RED[:3], int(255 * tach)), 14)
        if c > 0.003 and tach < 1:
            dr.arc(*HUB, RAD, 180, 180 + 180 * c, (*UV[:3], int(255 * a_m * (1 - tach))), 14)
        n_t = 10
        for i in range(n_t + 1):
            ang = math.pi + math.pi * i / n_t; ca, sa = math.cos(ang), math.sin(ang)
            r0, r1 = RAD - 26, RAD - 6
            dr.line([(HUB[0] + ca * r0, HUB[1] + sa * r0), (HUB[0] + ca * r1, HUB[1] + sa * r1)], (*GREY[:3], int(255 * a_m)), 4)
            lab = (str(i * 10) if i % 2 == 0 else '') if tach < 0.5 else str(i)
            if lab:
                rl = RAD - 68; dr.text(HUB[0] + ca * rl, HUB[1] + sa * rl, lab, 40, 'reg', (*GREY[:3], int(255 * a_m)), anchor='mm')
        ang = math.pi + math.pi * needle_v
        tipx, tipy = HUB[0] + math.cos(ang) * (RAD - 20), HUB[1] + math.sin(ang) * (RAD - 20)
        nx, ny = -math.sin(ang), math.cos(ang)
        dr.poly([(HUB[0] + nx * 9, HUB[1] + ny * 9), (tipx, tipy), (HUB[0] - nx * 9, HUB[1] - ny * 9)], fill=(226, 228, 232, int(255 * a_m)))
        for r_, cc in ((HUB_R, 150), (HUB_R * 0.86, 205), (HUB_R * 0.55, 170), (HUB_R * 0.25, 40)):       # the silver hub
            dr.circle(*HUB, r_, fill=(cc, cc, cc + 4, int(255 * a_m)))
        lab = 'CONFIDENCE' if tach < 0.5 else 'RPM x1000'
        dr.text(HUB[0], HUB[1] + 66, lab, 40, 'med', (*GREY[:3], int(255 * a_m)), anchor='ma')
        val = f'{c * 100:.1f}%' if tach < 0.5 else f'{rpm * 1000:,.0f}'
        dr.text(HUB[0], HUB[1] + 118, val, 84, 'dbold', (*FG[:3], int(255 * a_m)), anchor='ma')
    # ---- the signal that just bumped the meter: ONE line, the newest; the previous one lifts away as it arrives
    # CUT 2 FIX (fix_DBC): the old label no longer lifts away under the new one (HEAD POSITION / COMPLIMENT printed on top of each
    # other, f4585-4595): one line, and on each signal's word its characters scramble and resolve left to right into the new label.
    cur = [i for i, (ts, _) in enumerate(SIGNALS) if t >= ts]
    if cur:
        i = cur[-1]; ts, s = SIGNALS[i]
        old = SIGNALS[i - 1][1][2:] if i > 0 else ''
        ch = scrambled(old, s[2:], ts, t)
        x = X0; y = 600; xl = x + dr.tlen('+ ', 64, 'monob')
        dr.text(x, y, '+', 64, 'monob', AMBER)
        if all(r for _, r in ch): dr.text(xl, y, s[2:], 64, 'monob', FG)
        else:
            adv = dr.tlen('M', 64, 'monob')
            for j, (c_, r) in enumerate(ch):
                if c_ != ' ': dr.text(xl + j * adv, y, c_, 64, 'monob', FG if r else AMBER)
    dr.line([(80, CH - 70), (CW - 80, CH - 70)], DIM, 2)
    dr.text(80, CH - 56, 'model: interest-v9  ·  fictional', 34, 'reg', DIM)


PROJ = None


def view_affine(quad, t):
    """screen-filling phase: canvas -> frame affine (+ the push into the hub on "everything")"""
    xs = [q[0] for q in quad]; ys = [q[1] for q in quad]
    s0 = (max(xs) - min(xs)) / CW; ox0 = min(xs); oy0 = min(ys)
    u = ease((t - 157.29) / 0.40) if t > 157.29 else 0.0
    sf = 360.0 / HUB_R
    s = s0 ** (1 - u) * sf ** u
    p0 = (HUB[0] * s0 + ox0, HUB[1] * s0 + oy0); p = (lerp(p0[0], 960, ease(u * 1.15)), lerp(p0[1], 540, ease(u * 1.15)))
    return s, p[0] - HUB[0] * s, p[1] - HUB[1] * s


def frame(fr, room_dir):
    global PROJ
    if PROJ is None: PROJ = json.load(open(os.path.join(A2D, 'data', 'room_proj.json')))
    t = fr / 30.0
    q = PROJ[str(min(fr, 4730))]
    base = load(os.path.join(room_dir, f'{min(fr, 4730):05d}.jpg'))
    if t >= 157.0 or fr > 4730:
        s, ox, oy = view_affine(q, t)
        img = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); draw(Dr(img, s, ox, oy), t)
        lay = np.array(img)
        a = lay[..., 3:4].astype(np.float32) / 255
        return (base * (1 - a) + lay[..., :3] * a).astype(np.uint8)
    wpx = math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1])
    S = max(0.5, min(1.6, wpx / CW * 1.3))
    img = Image.new('RGBA', (int(CW * S), int(CH * S)), (0, 0, 0, 0)); draw(Dr(img, S), t)
    return warp_onto(base, np.array(img), q)
