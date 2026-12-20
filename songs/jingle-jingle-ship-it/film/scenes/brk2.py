"""Break 2 (185.40 - 195.12 s): the six loud bars after "I have Apple Pay." She has just paid by double click, so the deliveries arrive.
Outside, the building at night ('street' framing: the twelve windows down to the door and the snow). On every beat a present drops out of the
sky and lands on the snow with a thump and a squash: two heaps grow left and right of the door's path (the door, its wreath, the marquee
and the two small trees stay clear), fourteen in all, the last two dropped by the small PROD sleigh as it swoops past above the windows; the
windows answer on the beats. In the last 1.5 s the camera tilts up from the street to the calendar and closes on window 12, ending exactly
where s12_tag's entrance picks up (C.through_window(..., C.ENTER_U0, start=C.framing("cal"))); the heaps leave by the bottom edge on their own.
Everything is placed from C.geom() / C.bu() / C.framing(), so it works on the cast plate (3840 px world) and on the 1920 stand-in.
Called by s11_applepay through ext.break_shot (which hands break 2 to this file).  Pure function of t.   python scenes/brk2.py -> build/cut5/checks/brk2.txt
"""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core as C, pipe as P, ext
import parcel as PC

T0, T1 = 185.40, 195.12; PUSH = 1.5; TP = T1 - PUSH                 # the tilt up and the push to window 12 start at 193.62
BEATS = C.beats_in(T0, T1)                                          # 23 tracked beats: 185.43 ... 194.77
SHOTS = [("the deliveries arrive: a present on every beat", T0, TP), ("tilt up to the calendar, push to window 12", TP, T1)]
FALL = 0.42; DROP = 0.44                                            # seconds from the top of the frame / from the sleigh's deck to the snow
LAST = BEATS[17]                                                    # 192.66: the last beat with the heaps: every window, one last bounce

# The two heaps, in design px relative to the door (dx from the door's centre, dy below the ground line, S), back row first. x on the plate = 1920 + 2 dx.
# A row's ground strip is behind the next row's, and in a row the front faces do not overlap: nothing stands inside anything (checked).
# (dx, dy, S, hue shift, state); the last two are the sleigh's (taped: fixed it!).
HEAP = [(-204, 16, 55, 0, 1), (142, 16, 55, 74, 1), (-146, 16, 55, 108, 1), (200, 16, 55, 0, 1),
        (-233, 36, 61, 0, 1), (165, 36, 61, 132, 1), (-169, 36, 61, 74, 1), (229, 36, 61, 0, 1),
        (-237, 58, 50, 132, 1), (232.5, 58, 50, 108, 1), (-182, 58, 50, 0, 1), (177.5, 58, 50, 0, 1),
        (-127, 58, 50, 0, 3), (122.5, 58, 50, 0, 3)]
LAND = [BEATS[i] for i in range(1, 13)] + [BEATS[14], BEATS[16]]    # twelve on the beats 185.85 ... 190.54, the sleigh's two on 191.38 and 192.21
SLEIGH_S = 56; SLEIGH_V = 620.0                                     # design px; design px per second

def world():
    """the exterior world and where things are in it (plate or stand-in) -> dict."""
    g = C.geom(); k = C.bu(); st = C.framing("street"); cal = C.framing("cal"); dx, gy = g["door"][0], g["ground_y"]
    keep = dict(door=(dx - 38 * k, gy - 87 * k, dx + 38 * k, gy), wreath=(dx - 23 * k, gy - 65 * k, dx + 23 * k, gy - 12 * k),
                marquee=(dx - 80 * k, gy - 174 * k, dx + 80 * k, gy - 92 * k), tree_l=(dx - 102 * k, gy - 75 * k, dx - 42 * k, gy + 2 * k), tree_r=(dx + 42 * k, gy - 75 * k, dx + 102 * k, gy + 2 * k))
    return dict(k=k, street=st, cal=cal, door_x=dx, gy=gy, keep=keep, sky_y=st[1] + 44 * k)

def recolor(im, hue_shift):
    """the wrapping paper in another of her colours (as s03_streak.recolor: only the strongly red pixels turn)."""
    if not hue_shift: return im
    a = np.asarray(im.convert("RGBA")).copy(); hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(np.float32); strong = (hsv[..., 1] > 150) & ((hsv[..., 0] < 12) | (hsv[..., 0] > 168))
    hsv[..., 0] = np.where(strong, (hsv[..., 0] + hue_shift) % 180, hsv[..., 0]); hsv[..., 1] = np.where(strong, hsv[..., 1] * (0.80 if hue_shift > 100 else 0.9), hsv[..., 1])
    if 60 < hue_shift < 90: hsv[..., 2] = np.where(strong, hsv[..., 2] * 0.74, hsv[..., 2])          # forest green, not lime
    a[..., :3] = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB); return Image.fromarray(a, "RGBA")
_K = {}
def sprite(state, S, hue=0):
    k = ("box", state, S, hue)
    if k not in _K:
        im, an, bb = (PC.box(state, S) if state < 4 else PC.parcel(4, S))[:3]; _K[k] = (recolor(im, hue), an, bb)
    return _K[k]
def empty_sleigh(S):
    k = ("sl", S)
    if k not in _K: r = PC.sleigh(S, lines=True); _K[k] = (r[0], r[1], r[2])
    return _K[k]
def items(wd):
    """the fourteen presents in the world: (x, ground y, S, hue, state, landing time), back row first."""
    k = wd["k"]; return [(wd["door_x"] + dx * k, wd["gy"] + dy * k, int(round(S * k)), hue, st, tl) for (dx, dy, S, hue, st), tl in zip(HEAP, LAND)]

def put(img, spr, x, y, sx=1.0, sy=1.0):
    """paste a sprite with its anchor (front-bottom centre, ground) at (x, y), squashed about the ground. -> its visible box."""
    im, (ax, ay), bb = spr
    if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004: im = im.resize((max(2, int(round(im.width * sx))), max(2, int(round(im.height * sy)))), Image.BILINEAR)
    P.paste(img, im, int(round(x - ax * sx)), int(round(y - ay * sy)))
    return (x - (ax - bb[0]) * sx, y - (ay - bb[1]) * sy, x + (bb[2] - ax) * sx, y + (bb[3] - ay) * sy)
def squash(v):
    """v seconds after landing -> (sx, sy): a thump that settles."""
    if v < 0: return 1.0, 1.0
    q = math.exp(-v * 11) * math.cos(v * 26); return 1 + 0.13 * q, 1 - 0.24 * q
def puff(d, x, y, S, v, k):
    """snow kicked up where a present lands (v seconds after the thump)."""
    if not 0 <= v < 0.30: return
    u = v / 0.30; a = int(215 * (1 - u) ** 1.5)
    for j, sg in enumerate((-1, -0.55, 0.55, 1)):
        px = x + sg * (S * 0.55 + 46 * k * u * (1.2 - 0.3 * (j % 2))); py = y - 4 * k - 30 * k * u * (1 - u) * 4 * (0.6 + 0.4 * (j % 2)); r = S * 0.10 + 12 * k * u
        d.ellipse((px - r, py - r * 0.7, px + r, py + r * 0.7), fill=(244, 248, 255, a))
def bounce(t):
    """the heaps answer the last beat: a small squash."""
    v = t - LAST
    if v < 0: return 1.0, 1.0
    q = math.exp(-v * 9) * math.cos(v * 22); return 1 + 0.05 * q, 1 - 0.09 * q
def sleigh_pos(wd, t, t_drop, x_drop):
    """the sleigh crosses left to right above the windows and is lowest right over the drop."""
    k = wd["k"]; x = x_drop + (t - t_drop) * SLEIGH_V * k; return x, wd["sky_y"] - 70 * k * min(1.0, ((x - x_drop) / (520.0 * k)) ** 2)

def flashes(t):
    """the windows answer: two windows chase on every beat, the whole calendar joins from the kicks (187.99 on), all twelve on the last beat."""
    fl = {i: 0.0 for i in range(12)}
    for j, b in enumerate(BEATS):
        if b > TP or t < b: continue
        p = C.pulse(t, [b], 7)
        if p < 0.01: continue
        for i in ((j * 5 + 2) % 12, (j * 7 + 9) % 12): fl[i] = max(fl[i], 0.85 * p)
        if b >= BEATS[6] - 0.01:
            for i in range(12): fl[i] = max(fl[i], (0.30 if b < LAST - 0.01 else 0.9) * p)
    fade = 1 - C.prog(t, TP - 0.50, 0.42)                                                           # dark and still before the camera moves
    return {i: v * fade for i, v in fl.items()}
def flash_panes(img, wins, amounts):
    """ext.flash's formula on the panes only (the world is 3840 px: no need to touch the rest of it)."""
    cols = getattr(ext, "WCOL", None)
    for i, v in amounts.items():
        if v <= 0.01: continue
        box = tuple(int(q) for q in wins[i]); a = np.asarray(img.crop(box), np.float32); col = np.array(cols[i % len(cols)] if cols else (255, 246, 206), np.float32)
        img.paste(Image.fromarray(np.clip(a + (col - a) * min(1.0, v) * 0.80, 0, 255).astype(np.uint8), "RGB"), box[:2])

def picture(t):
    """the world with the deliveries in it (before the camera) -> (image, windows, world dict, shake in world px)."""
    wd = world(); k = wd["k"]; bld, wins = C.building(title=False); img = bld.convert("RGB") if bld.mode != "RGB" else bld
    flash_panes(img, wins, flashes(t)); its = items(wd); bx, by = bounce(t); shake = 0.0
    over = Image.new("RGBA", (int(1100 * k), int(330 * k)), (0, 0, 0, 0)); ox, oy = int(wd["door_x"] - 550 * k), int(wd["gy"] - 200 * k); d = ImageDraw.Draw(over)   # the snow puffs' layer (the street only)
    S_s = int(round(SLEIGH_S * k))
    for (x, gy, S, hue, st, tl) in its[12:]:                                                       # the two sleigh passes (behind the falling presents, in front of the wall above the windows)
        td = tl - DROP; sx_, sy_ = sleigh_pos(wd, t, td, x)
        if wd["street"][0] - 200 * k < sx_ < wd["street"][2] + 200 * k:
            im = (sprite(4, S_s) if t < td else empty_sleigh(S_s))[0]; r = im.rotate(-7 * math.tanh((sx_ - x) / (260.0 * k)), resample=Image.BICUBIC, expand=True)
            for j in range(1, 5):                                                                 # a few flakes in its wake
                f = C.flake_sprite(int((20 - 3 * j) * k), P.PAL[("white", "lilac", "yellow", "white")[j - 1]], seed=j); P.paste(img, f, int(sx_ - (70 + 46 * j) * k * 0.8 - f.width / 2), int(sy_ - 24 * k + 9 * k * math.sin(j * 2.1 + t * 9) - f.height / 2))
            P.paste(img, r, int(round(sx_ - r.width / 2)), int(round(sy_ - r.height / 2)))
    for n, (x, gy, S, hue, st, tl) in enumerate(its):                                              # back row first, so nearer presents cover farther ones
        dur = DROP if n >= 12 else FALL; y_from = (sleigh_pos(wd, tl - DROP, tl - DROP, x)[1] + 10 * k) if n >= 12 else wd["street"][1] - 160 * k
        u = (t - (tl - dur)) / dur
        if u <= 0: continue
        spr = sprite(st, S, hue)
        if u < 1: put(img, spr, x + 5 * k * math.sin(u * 9 + x), y_from + (gy - y_from) * u * u)   # falling: gravity (u squared)
        else:
            v = t - tl; sx, sy = squash(v); put(img, spr, x, gy, sx * bx, sy * by); puff(d, x - ox, gy - oy, S, v, k)
            shake += 3.2 * k * math.exp(-v * 16) * math.cos(v * 44) * (S / (100.0 * k))
    img.paste(over, (ox, oy), over)
    return img, wins, wd, shake

def render(t):
    img, wins, wd, shake = picture(t); st, cal = wd["street"], wd["cal"]
    if t < TP: out = C.crop_rect(img, (st[0], st[1] - shake, st[2], st[3] - shake))               # the thump: the frame gives a little
    else:                                                                                         # tilt up from the street to the calendar while closing on window 12
        p = C.ease(C.prog(t, TP, PUSH)); start = tuple(C.lerp(a, b, p) for a, b in zip(st, cal))
        out = C.through_window(img, wins[11], ext.scene_frame("s12_tag", T1 + 0.40), C.ENTER_U0 * p, reveal=0.22, start=start)
    return C.snow(out, t, n=80, seed=1, fluffy=True)

def checks():
    P.CHECKS.clear(); hit = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    wd = world(); k = wd["k"]; img = Image.new("RGB", (64, 64)); boxes = []
    for (x, gy, S, hue, st, tl) in items(wd): boxes.append((x, gy, S, put(img, sprite(st, S, hue), x, gy)))
    for nm, kb in wd["keep"].items():
        bad = [b for b in boxes if hit(b[3], kb)]
        P.CHECKS.append(f"{'PASS' if not bad else 'FAIL'}  brk2: no landed present covers the {nm} ({', '.join(str(int(v)) for v in kb)} in the world){'' if not bad else ' ' + str([(int(b[0]), int(b[1])) for b in bad])}")
    ov = []                                                                                        # a present's footprint: a strip S wide, 0.17 S deep, leaning 0.25 S to the right at the back
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            (xa, ga, Sa, _), (xb, gb, Sb, _) = boxes[i], boxes[j]; y0 = max(ga - 0.17 * Sa, gb - 0.17 * Sb); y1 = min(ga, gb)
            if y1 - y0 <= 0.5: continue
            ym = (y0 + y1) / 2; a0 = xa - Sa / 2 + (ga - ym) * 1.47; b0 = xb - Sb / 2 + (gb - ym) * 1.47
            if a0 < b0 + Sb - 1 and b0 < a0 + Sa - 1: ov.append((int(xa), int(xb)))
    P.CHECKS.append(f"{'PASS' if not ov else 'FAIL'}  brk2: no present stands inside another: the {len(boxes)} ground strips do not overlap (side by side in a row, row behind row){'' if not ov else ' ' + str(ov)}")
    wins = C.building(title=False)[1]; wx0, wx1 = min(w[0] for w in wins), max(w[2] for w in wins)
    cross = [b for b in boxes if b[3][0] < wx1 and b[3][2] > wx0]
    P.CHECKS.append(f"{'PASS' if not cross else 'FAIL'}  brk2: no present falls through the columns of the window numbers (x {wx0:.0f}-{wx1:.0f}): the heaps are at x {min(b[3][0] for b in boxes):.0f}-{max(b[3][2] for b in boxes if b[0] < wd['door_x']):.0f} and {min(b[3][0] for b in boxes if b[0] > wd['door_x']):.0f}-{max(b[3][2] for b in boxes):.0f}")
    lo = max(b[1] for b in boxes); st = wd["street"]; span = (min(b[3][0] for b in boxes), 0, max(b[3][2] for b in boxes), 1)
    P.CHECKS.append(f"{'PASS' if lo <= st[3] - 8 * k and min(b[3][0] for b in boxes) > st[0] and max(b[3][2] for b in boxes) < st[2] else 'FAIL'}  brk2: the heaps are inside the street framing (lowest ground line {lo:.0f}, frame bottom {st[3]:.0f}); the two heaps together sit {((span[0] + span[2]) / 2 - wd['door_x']) / k:+.1f} design px off the door's axis")
    top = min(b[3][1] for b in boxes); p_out = None
    for q in np.linspace(0, 1, 201):
        sr = tuple(C.lerp(a, b, q) for a, b in zip(st, wd["cal"]))
        if sr[3] < top: p_out = q; break
    P.CHECKS.append(f"{'PASS' if p_out is not None and p_out < 0.9 else 'FAIL'}  brk2: the heaps (highest point y {top:.0f}) have left by the bottom edge at {(p_out or 1) * 100:.0f}% of the tilt up; the last frame is the entrance's first: through_window(u = C.ENTER_U0 = {C.ENTER_U0}, start = cal)")
    P.CHECKS.append(f"INFO  brk2: world {'cast plate' if k > 1 else 'stand-in'} (unit {k}); 12 presents land on the beats {LAND[0]:.2f} ... {LAND[11]:.2f}, the PROD sleigh's two on {LAND[12]:.2f} and {LAND[13]:.2f}; last bounce {LAST:.2f}; windows dark and heaps still from {TP - 0.08:.2f}; tilt and push {TP:.2f}-{T1:.2f}")
    C.save_checks("brk2")

if __name__ == "__main__":
    checks()
