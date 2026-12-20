"""s11_applepay (183.84-195.12 s): the stop "I have Apple Pay." (183.92-185.20), then the instrumental break outside.
One deadpan beat: the her_deadpan cast plate (medium close, a flat look to camera; a grey card until it lands) and a single small "ding":
a receipt prints in from the top edge, real receipt paper, mono type, a torn zigzag end: "paid: / by a double click". No logo, no brand mark.
From 185.40 the scene is the lead's break shot (film_v5/scenes/ext.py): the building on the beat, the sleigh leaves window 10, into window 12.

TO DROP THE PLATE IN: edit SHOTS (file name from build/cast_v1/MANIFEST.md), then FACE and RECEIPT_CX from the manifest's face box and clear area.

  python render.py still 185.2        JJ_J=5 python render.py scene s11_applepay        python scenes/s11_applepay.py checks
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, cv2
from PIL import Image, ImageDraw
import core as C, pipe as P, stops as ST

T0, T1 = 183.84, 195.12
T_BREAK = C.SPOKEN["break2"][0]                                   # 185.40: the band is back; the lead's exterior takes over
SHOTS = [
    (183.84, ["her_deadpan*"], "her_deadpan", 'medium close on her, a flat look to camera: "I have Apple Pay."', (1.000, 1.012, 0.50, 0.42)),
]
# PROVISIONAL (grey card): her face in the plate and where the receipt hangs, to be set from MANIFEST.md (face box, clear area)
PROVISIONAL = False
FACE = (1001, 0, 1467, 708)           # head + hat box from MANIFEST section 7 (face 1103,253,1407,574)                                      # plate pixels; the receipt never touches this box
RECEIPT_CX = 690                                                  # the receipt's centre line, in the plate's clear area
T_PRINT = (184.00, 184.80); T_DING = 184.82                       # it prints through "have Apple Pay" and dings on "Pay" (184.72)
SETTLED = [185.2, 190.0]
RW, RL = 600, 286                                                 # receipt paper: width, printed length
LINES = ["paid:", "by a double click"]

def _s11_receipt():
    """the receipt, bottom end torn: RGBA RW x RL, and the two text boxes inside it."""
    q = 2; w, h = RW * q, RL * q; rs = np.random.RandomState(11)
    n1 = cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.6); xx = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    tex = (1 + 0.006 * n1 / (n1.std() + 1e-6)) * (1.0 - 0.045 * xx ** 4 - 0.015 * xx)                    # thermal paper: almost smooth, the edges curl away a little
    im = Image.fromarray(np.clip(np.array((252, 251, 247), np.float32)[None, None] * tex[..., None], 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(im)
    ink = (52, 48, 54); f = P.font("JBMono-400.ttf", 50 * q); boxes = []; y = 34 * q
    for x in range(40 * q, w - 40 * q, 22 * q): d.line([(x, y), (x + 12 * q, y)], fill=(150, 146, 152), width=3 * q)                 # a dashed rule
    for i, s_ in enumerate(LINES):
        b = C.text_c(d, w / 2, (96 + i * 70) * q, s_, f, ink); boxes.append(tuple(v / q for v in b))
    m = Image.new("L", (w, h), 255); md = ImageDraw.Draw(m); tooth = 14 * q                                                          # the torn zigzag end
    for k in range(-1, w // tooth + 2): md.polygon([(k * tooth, h), ((k + 0.5) * tooth, h - 9 * q), ((k + 1) * tooth, h)], fill=0)
    md.rectangle([0, h - 1, w, h], fill=0); im.putalpha(m)
    return im.resize((RW, RL), Image.LANCZOS), boxes
def feed(t):
    """how much paper is out: it comes in jerks, a line feed at a time, the way a receipt printer does."""
    u = C.prog(t, T_PRINT[0], T_PRINT[1] - T_PRINT[0]); n = 4; k = min(n - 1, int(u * n)); f = u * n - k; return RL * (k + C.ease_out(min(1.0, f * 1.5), 2)) / n if u < 1 else RL
def receipt(im, t, measure=None):
    L = feed(t)
    if L <= 2: return
    lay, boxes = P.cached(_s11_receipt); x = int(RECEIPT_CX - RW / 2); y = int(round(L - RL)); bob = 0
    P.shadow_under(im, lay, x, y, blur=12, off=(5, 9), strength=0.34, color=(10, 12, 24))
    if t >= T_DING:                                                # the ding: one small yellow flake pops under the torn end
        u = t - T_DING; k = C.pop(u, 14, 20); f = C.flake_sprite(34, P.PAL["yellow"], seed=3)
        if k > 0.05: f2 = f.resize((max(2, int(f.width * k)), max(2, int(f.height * k))), Image.BILINEAR); P.paste(im, f2, int(x + RW - 74 - f2.width / 2), int(RL + 40 - f2.height / 2))
    if measure is not None: measure.update(paper=(x, y, x + RW, y + RL), text=[(b[0] + x, b[1] + y, b[2] + x, b[3] + y) for b in boxes], ding=(x + RW - 74 - 26, RL + 40 - 26, x + RW - 74 + 26, RL + 40 + 26))

# r2 (her f5558 note): the receipt is replaced by the real iOS Apple Pay sheet on an iPhone, big (15 pt type = 34.5 px) and crisp, on the left
# clear of her face; it holds into the break to the beat at 186.27 (the first delivery lands on 185.85 off screen; break_shot keeps its own clock).
T_CUT = 186.27; PH_S = 2.3; PH_X = 34; PH_BOTTOM = 1056
T_UP = (183.86, 184.24); T_CLICKS = (184.60, 184.74); T_FACE = (184.84, 185.22); T_DONE = (185.22, 185.56)
def phone_state(t):
    click = sum(max(0.0, 1 - abs(t - (c + 0.05)) / 0.07) for c in T_CLICKS); face = C.prog(t, T_FACE[0], T_FACE[1] - T_FACE[0]) if T_FACE[0] <= t < T_FACE[1] else 0.0
    done = C.prog(t, T_DONE[0], T_DONE[1] - T_DONE[0]) if t >= T_DONE[0] else 0.0
    return min(1.0, click), (face if done == 0 else 0.0), done
def phone_over(im, t, measure=None):
    import applepay_ui as AP
    st = phone_state(t); key = ("phone", round(st[0], 2), round(st[1], 2), round(st[2], 2)); lay, info = P.cached(AP.phone, PH_S, *st) if False else AP.phone(PH_S, *st)
    u = C.prog(t, T_UP[0], T_UP[1] - T_UP[0]); e = C.ease_out(u, 3); over = 18 * math.sin(math.pi * min(1, u * 1.0)) * (1 - u)
    y = int(round(PH_BOTTOM - lay.height + (1 - e) * 1100 - over)); x = PH_X
    if u <= 0: return
    P.shadow_under(im, lay, x, y, blur=26, off=(0, 16), strength=0.55, color=(4, 6, 14))
    if measure is not None: measure.update(phone=(x, max(0, y), x + lay.width, min(C.H, y + lay.height)), item=tuple(v + o for v, o in zip(info["item"], (x, y, x, y))), total=tuple(v + o for v, o in zip(info["total"], (x, y, x, y))), pay=tuple(v + o for v, o in zip(info["pay"], (x, y, x, y))), type_px=info["smallest_type_px"])
def render(t):
    if t >= T_CUT:
        import ext; return ext.break_shot(t, T_BREAK, T1, 12, "s12_tag", launch=10)
    i, row, a, b = ST.shot(SHOTS, t, T_CUT); im, real = ST.cast_frame(row, t, a, b); phone_over(im, t); return im

def checks():
    """r2: the iPhone Apple Pay sheet: type sizes, inside the frame, clear of her face box."""
    P.CHECKS.clear(); m = {}; im = Image.new("RGB", (C.W, C.H)); phone_over(im, 185.9, m); hit = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    z = SHOTS[0][4][1]; fx, fy = SHOTS[0][4][2], SHOTS[0][4][3]; face = ((1103 - fx * C.W) * z + fx * C.W, (253 - fy * C.H) * z + fy * C.H, (1407 - fx * C.W) * z + fx * C.W, (574 - fy * C.H) * z + fy * C.H)
    ph = m["phone"]; P.CHECKS.append(f"{'PASS' if not hit(ph, face) else 'FAIL'}  s11: the iPhone (x {ph[0]:.0f}-{ph[2]:.0f}) is clear of her face (x {face[0]:.0f}-{face[2]:.0f}), {face[0] - ph[2]:.0f} px between")
    P.CHECKS.append(f"{'PASS' if m['type_px'] >= 34 else 'FAIL'}  s11: the sheet's smallest type (15 pt: the line item, the card number, Confirm with Side Button) is {m['type_px']:.1f} px; 'Pay Anthropic' 17 pt = {17 * PH_S:.1f} px")
    for nm in ("pay", "item", "total"):
        b = m[nm]; P.CHECKS.append(f"{'PASS' if 0 <= b[0] and b[2] <= C.W and 0 <= b[1] and b[3] <= C.H else 'FAIL'}  s11: '{nm}' text inside the frame at {[round(v) for v in b]}")
    P.CHECKS.append(f"INFO  s11: on screen {T_UP[0]:.2f}-{T_CUT:.2f} s ({T_CUT - T_UP[0]:.2f} s): Pay / Slop Empire Business •••• 1225 / Claude Ultra (another one) $200.00 / Pay Anthropic $200.00 / Confirm with Side Button -> Face ID -> Done")
    C.save_checks("s11_applepay")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
