"""s01_letter (3.00-12.30 s): window 1, the letter to Santa in the real Claude Code terminal.
Night blue, string lights, snow. The terminal is Rate Limited's (session.cc_window), composed closer than the look frame so its type is
49 px; the transcript scrolls like a real terminal. Left column: "dear santa," piped as Claude starts the letter, the candy-cane usage
bar under it. The bar reads 100% on "Ultra" (8.72) and snaps like a candy cane on "again." (11.60).

  python render.py still 8.9          JJ_J=5 python render.py scene s01_letter          python scenes/s01_letter.py checks
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, cv2
from PIL import Image, ImageDraw
import core as C, pipe as P, session as S

T0, T1 = 3.00, 12.30
FS, COLS, VIEW = 49, 40, 13.3                      # terminal type 49 px (1/22 of 1080), 40 columns, 13.3 lines visible
WY0 = 100                                          # the window's top
PUSH = 1.024                                       # zoom at the end of the shot
XH, GAP = 70, 62                                   # piped x-height in the left column; clear space between the column's ink and the terminal
SNOW_Y = 1026
# measured times (core.SPOKEN and the aligner's word onsets for the two lines Claude speaks)
SP = C.SPOKEN
T_WRITE = (SP["write_letter"][0], SP["write_letter"][1]); T_SUB1 = T_WRITE[1] + 0.02
T_OF = [4.88, 5.04, 5.36, 5.52, 5.60, 5.76]                                   # Of course. What would you like?
T_ASUB = (SP["a_sub"][0], SP["a_sub"][1]); T_SUB2 = T_ASUB[1] + 0.02
T_TOOL = T_SUB2 + 0.04
T_ALREADY = [7.68, 7.84, 8.08, 8.24, 8.72]                                    # You already have Claude Ultra.
T_DONE = 9.34                                                                 # his turn ends, the spinner stops
T_FIN = (SP["finished"][0], SP["finished"][1]); T_AGAIN = (SP["again"][0], SP["again"][1]); T_SNAP = 11.60; T_SUB3 = 11.84
T_FULL = 8.72                                                                 # the bar reads 100% on "Ultra"
SETTLED = [3.05, 6.0, 7.45, 9.6, 11.3, 12.25]            # frames where everything has landed (for text-fit and spelling checks)
SHOTS = [("the letter: she asks, he starts 'dear santa,'", 3.00, 7.54), ("you already have Claude Ultra: the bar reads 100%", 7.54, 9.94), ("I finished it... again: the bar snaps", 9.94, 12.30)]

def _stream(words_text, onsets, t):
    """the reply streamed word by word on the measured onsets."""
    ws = words_text.split(" "); n = sum(1 for o in onsets if t >= o); return " ".join(ws[:n])
SPIN = "·✢✳✶✻✽✻✶✳✢"
def rows_at(t, phantom=False):
    """the transcript at time t, as a real session would have it. phantom: keep the spinner's two rows after it stops (only to work out
    how far the window has scrolled: a terminal never scrolls back when a line goes away)."""
    r = [("head", 0, [("Claude Code", "fg", True), (" " + S.CC_VERSION, "dim")]), ("head", 1, [("Fable 5.2 · Claude Ultra", "dim")]), ("head", 2, [("~/north-pole", "dim")]), ("blank",),
         ("user", "Hey Claude?"), ("blank",), ("text", [("⏺", "fg"), " Yes?"]), ("blank",)]
    if t >= T_SUB1: r += [("user", "Can you write my letter to Santa?"), ("blank",)]
    if t >= T_OF[0]: r += [("text", [("⏺", "fg"), " " + _stream("Of course. What would you like?", T_OF, t)]), ("blank",)]
    if t >= T_SUB2: r += [("user", "A Claude subscription."), ("blank",)]
    if t >= T_TOOL: r += [("text", [("⏺", "green"), (" "), ("Write", "fg", True), ("(letter_to_santa_FINAL_v2.md)",)]), ("blank",)]
    if t >= T_ALREADY[0]: r += [("text", [("⏺", "fg"), " " + _stream("You already have Claude Ultra.", T_ALREADY, t)]), ("blank",)]
    if t >= T_SUB3: r += [("user", "I finished it… again."), ("blank",)]
    work0 = T_TOOL if T_TOOL <= t < T_DONE else (T_SUB3 if t >= T_SUB3 else None)
    if work0 is not None:
        g = SPIN[int((t - work0) * 9) % len(SPIN)]; r += [("text", [(g + " Checking it twice…", "mascot"), (" (esc to interrupt)", "dim")]), ("blank",)]
    elif phantom and t >= T_DONE: r += [("blank",), ("blank",)]
    # the prompt box: what she is typing right now
    typing = ""
    if T_WRITE[0] <= t < T_SUB1: typing = C.typed("Can you write my letter to Santa?", t, *T_WRITE)
    elif T_ASUB[0] <= t < T_SUB2: typing = C.typed("A Claude subscription.", t, *T_ASUB)
    elif T_FIN[0] <= t < T_SUB3: typing = C.typed("I finished it…", t, *T_FIN) + (C.typed(" again.", t, *T_AGAIN) if t >= T_AGAIN[0] else "")
    caret_on = bool(typing) and t < T_SUB3 or (int(t * 2) % 2 == 0)             # solid while she types, blinking when idle
    r += [("rule",), ("text", [("❯", "fg", True), (" " + typing, "fg")] + ([("█", "caret")] if caret_on else [])), ("rule",), ("text", [("  "), ("⏵⏵ auto mode on", "amber"), (" (shift+tab to cycle)", "dim")])]
    return r

# ------------------------------------------------------------------ everything that does not move, once per process
def _s01_base(glow_k):
    """night, sugar snow and the string of lights with its halos at glow_k times their strength (a dim and a bright version make the twinkle)."""
    im = P.backdrop("night", seed=2).convert("RGB"); P.sugar_snow(im, y=SNOW_Y, seed=4)
    g0 = P.glow; P.glow = lambda c, x, y, r, col, st=0.6: g0(c, x, y, r, col, st * glow_k)
    try: bulbs = P.string_lights(im, (-30, 22), (C.W + 30, 30), sag=36, n=17, seed=5)
    finally: P.glow = g0
    return im, bulbs
_S = {}
def static():
    if _S: return _S
    win, info = S.cc_window(rows_at(T0), COLS, FS, view_rows=VIEW); ww, wh = win.size; ty = WY0
    # the left column is as wide as its widest ink; the outer margins (left of the column's ink, right of the terminal) are EQUAL
    xh = XH; dear = C.word("dear", xh, seed=3, on_light=False); santa = C.word("santa,", xh, seed=8, on_light=False); barw, barh = 400, 44
    inkw = max(dear.w, santa.w, barw); M = int(round((C.W - ww - GAP - inkw) / 2)); tx = C.W - M - ww; tbox = (tx, ty, tx + ww, ty + wh)
    colbox = (M, ty, M + inkw, ty + wh); cx = (colbox[0] + colbox[2]) / 2; colw = inkw
    fl = S.mono(50); gap = 26; bgap = 80; lgap = 54
    lb0 = fl.getbbox("100% used"); lab_h = lb0[3] - lb0[1]
    total = dear.h + gap + santa.h + bgap + barh + lgap + lab_h; y0 = (ty + ty + wh) / 2 - total / 2
    cy_dear = y0 + dear.h / 2; cy_santa = y0 + dear.h + gap + santa.h / 2; by = round(y0 + dear.h + gap + santa.h + bgap); bx = round(cx - barw / 2)
    bbar = (bx, by, bx + barw, by + barh); ly = by + barh + lgap
    dear_box = (cx - dear.w / 2, cy_dear - dear.h / 2, cx + dear.w / 2, cy_dear + dear.h / 2); santa_box = (cx - santa.w / 2, cy_santa - santa.h / 2, cx + santa.w / 2, cy_santa + santa.h / 2)
    lab_box = (cx - 150, ly, cx + 150, ly + lab_h)
    # background: night, sugar snow, the string of lights (a dim and a bright version, for the twinkle), the window's shadow, flakes, the hidden present
    (dim, bulbs), (bright, _) = P.cached(_s01_base, 0.50), P.cached(_s01_base, 1.45); dim, bright = dim.copy(), bright.copy()
    for im in (dim, bright): S.drop_shadow(im, tbox, radius=round(10 * FS / 17))
    pad = lambda b, m: (b[0] - m, b[1] - m, b[2] + m, b[3] + m)
    avoid = [pad(tbox, 16), pad(dear_box, 14), pad(santa_box, 14), pad(bbar, 40), pad(lab_box, 20), (0, 0, C.W, 118), (0, SNOW_Y - 60, C.W, C.H)]
    fl_boxes = []
    for j in range(7):                                 # white asterisk flakes round the lettering, the same on both versions
        got = P.flakes(dim, n=1, seed=30 + j * 3, avoid=avoid + fl_boxes, color=P.PAL["white"], sizes=(22, 38), region=(40, 124, tx - 30, SNOW_Y - 70), margin=22)
        if got:
            b = got[0]; s_ = (b[2] - b[0]) / 2; x_, y_ = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; fk = P.flake(s_, P.PAL["white"], seed=j * 7 + 3)
            # P.flakes drew its own flake on dim; draw the same picture on bright by copying the patch
            bright.paste(dim.crop((int(b[0] - 12), int(b[1] - 12), int(b[2] + 12), int(b[3] + 12))), (int(b[0] - 12), int(b[1] - 12))); fl_boxes += got
    present_box = None
    try:
        import parcel as PC
        for im in (dim, bright): present_box = PC.tiny_present(im, 210, SNOW_Y + 22, 62)
    except Exception as e: print("s01_letter: hidden present skipped:", e, flush=True)
    band_h = 190; d0 = np.asarray(dim, np.float32)[:band_h]; d1 = np.asarray(bright, np.float32)[:band_h]
    yy, xx = np.mgrid[0:band_h, 0:C.W].astype(np.float32); g = np.stack([np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * 70.0 ** 2)) for x, y in bulbs], 0); g /= g.sum(0, keepdims=True) + 1e-6
    _S.update(tbox=tbox, colbox=colbox, cx=cx, margin=M, dear=dear, santa=santa, xh=xh, cy_dear=cy_dear, cy_santa=cy_santa, bbar=bbar, barw=barw, barh=barh, ly=ly, fl=fl, lab_h=lab_h,
              dim=dim, band0=d0, band_diff=d1 - d0, wts=g.astype(np.float32), nb=len(bulbs), info=info, flakes=fl_boxes, present=present_box, dear_box=dear_box, santa_box=santa_box)
    return _S

# ------------------------------------------------------------------ the candy-cane bar: filling, then snapped
_B = {}
def bar_img(pct):
    k = round(pct, 1)
    if k not in _B: _B[k] = P.candy_bar(static()["barw"], static()["barh"], k)
    return _B[k]
BREAK = 0.56
def snapped(u):
    """the 100% bar broken in two at BREAK, u seconds after the snap: the inner ends sag, the halves drop a little. RGBA layer + its offset from the bar's top-left."""
    st = static(); w, h = st["barw"], st["barh"]; full = bar_img(100.0); pad = 70; xs = int(w * BREAK)
    zig = [(xs - 5, 0), (xs + 6, h * 0.34), (xs - 6, h * 0.66), (xs + 4, h)]
    mL = Image.new("L", (w, h), 0); ImageDraw.Draw(mL).polygon([(0, 0)] + zig + [(0, h)], fill=255); mR = Image.eval(mL, lambda v: 255 - v)
    spring = 1 - math.exp(-u * 11) * math.cos(u * 26); ang = 5.5 * spring; drop = 6 * spring; gap = 5 * min(1.0, u * 12)
    lay = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    for m, pivot, sgn, dx in ((mL, (pad + h / 2, pad + h / 2), -1, -gap), (mR, (pad + w - h / 2, pad + h / 2), 1, gap)):
        piece = Image.new("RGBA", lay.size, (0, 0, 0, 0)); half = full.copy(); a = np.asarray(half).copy(); a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(m, np.float32) / 255).astype(np.uint8)
        piece.paste(Image.fromarray(a, "RGBA"), (pad, pad)); piece = piece.rotate(sgn * ang, resample=Image.BICUBIC, center=pivot, translate=(dx, drop)); lay.alpha_composite(piece)
    return lay, (-pad, -pad)
def crumbs(d, u, bx, by, ground):
    """candy crumbs thrown from the break, falling to the snow. Drawn before the label so nothing crosses a letter."""
    st = static(); x0 = bx + st["barw"] * BREAK; y0 = by + st["barh"] / 2
    for i in range(18):
        r_ = random.Random(900 + i); vx = r_.uniform(-190, 190); vy = r_.uniform(-330, -60); sz = r_.uniform(2.5, 6.5); col = (250, 246, 240) if i % 3 else (214, 44, 52)
        x = x0 + vx * u; y = y0 + vy * u + 0.5 * 1500 * u * u; gy = ground + r_.uniform(2, 16)
        if y > gy: y = gy; x = x0 + vx * ((-vy + math.sqrt(vy * vy + 2 * 1500 * (gy - y0))) / 1500)       # it lands and stays on the snow
        d.rounded_rectangle((x - sz, y - sz * 0.7, x + sz, y + sz * 0.7), radius=2, fill=col)
def crack(canvas, u, bx, by):
    """a white starburst at the break for the first tenth of a second."""
    if not (0 <= u < 0.12): return
    st = static(); x0 = bx + st["barw"] * BREAK; y0 = by + st["barh"] / 2; lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); k = u / 0.12
    for j, a in enumerate((-78, -38, -110, 62, 118, 90)):
        r0 = 26 + 14 * k; r1 = r0 + 16 * (1 - 0.4 * k); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.line([(x0 + ca * r0, y0 + sa * r0), (x0 + ca * r1, y0 + sa * r1)], fill=(255, 250, 240, int(255 * (1 - k))), width=5)
    canvas.paste(lay, (0, 0), lay)

# ------------------------------------------------------------------ the frame
def left_column(im, t, measure=None):
    st = static(); cx = st["cx"]; bx, by = st["bbar"][0], st["bbar"][1]
    b1 = st["dear"].draw(im, cx, st["cy_dear"], p=C.prog(t, T_OF[0], 0.50)); b2 = st["santa"].draw(im, cx, st["cy_santa"], p=C.prog(t, T_OF[2], 0.70))
    pct = 97 + 3 * C.ease(C.prog(t, T_ALREADY[0], T_FULL - T_ALREADY[0])); d = ImageDraw.Draw(im)
    if t < T_SNAP:
        b = bar_img(100.0 if pct >= 99.95 else pct); k = 1 + 0.07 * math.exp(-(t - T_FULL) * 9) * (1 if t >= T_FULL else 0)        # a small swell as it hits 100%
        if k > 1.004: b = b.resize((int(b.width * k), int(b.height * k)), Image.BILINEAR)
        im.paste(b, (int(bx - (b.width - st["barw"]) / 2), int(by - (b.height - st["barh"]) / 2)), b)
    else:
        u = t - T_SNAP; lay, (ox, oy) = snapped(u); im.paste(lay, (bx + ox, by + oy), lay); crack(im, u, bx, by); d = ImageDraw.Draw(im); crumbs(d, u, bx, by, SNOW_Y)
    label = f"{int(pct + 0.001)}% used"; jx = 3 * math.exp(-(t - T_SNAP) * 12) * math.sin((t - T_SNAP) * 70) if t >= T_SNAP else 0
    bb = st["fl"].getbbox(label); lx = cx - (bb[0] + bb[2]) / 2 + jx; d.text((lx, st["ly"] - bb[1]), label, font=st["fl"], fill=(238, 241, 248)); lb = (lx + bb[0], st["ly"], lx + bb[2], st["ly"] + bb[3] - bb[1])
    if measure is not None: measure.update(dear=b1, santa=b2, bar=st["bbar"], label=lb)

def frame(t, measure=None):
    st = static(); im = st["dim"].copy()
    # the string of lights twinkles a little
    a = sum(st["wts"][i] * (0.5 + 0.5 * math.sin(2 * math.pi * t / (1.5 + 0.13 * (i * 7 % 9)) + i * 2.4)) for i in range(st["nb"]))
    band = np.clip(st["band0"] + st["band_diff"] * a[..., None], 0, 255).astype(np.uint8); im.paste(Image.fromarray(band, "RGB"), (0, 0))
    im = C.snow(im, t, n=64, seed=1, strength=0.8)                                        # snow behind the window
    left_column(im, t, measure)
    win, info = S.cc_window(rows_at(t), COLS, FS, view_rows=VIEW, scroll_n=S.scroll_count(rows_at(t, True), VIEW)); tb = st["tbox"]; im.paste(win, (tb[0], tb[1]), win)
    front = C.snow(im, t, n=9, seed=7, strength=0.55, speed=1.5, big=True)                # a few soft flakes close to the lens ...
    front.paste(win, (tb[0], tb[1]), win)                                                 # ... but never across the terminal's type
    # camera: a slow push about the frame centre (so the two outer margins stay equal), a small jolt on the snap
    u = C.prog(t, T0, T1 - T0); z = C.lerp(1.0, PUSH, u); fx, fy = 0.50, 0.50; sh = 5 * math.exp(-(t - T_SNAP) * 13) if t >= T_SNAP else 0
    M = np.float32([[z, 0, (1 - z) * fx * C.W + sh * math.sin((t - T_SNAP) * 55)], [0, z, (1 - z) * fy * C.H + sh * math.cos((t - T_SNAP) * 47)]])
    return Image.fromarray(cv2.warpAffine(np.asarray(front), M, (C.W, C.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))

def render(t): return frame(t)

def checks():
    P.CHECKS.clear(); st = static(); m = {}; left_column(Image.new("RGB", (C.W, C.H)), 9.6, m); col = st["colbox"]; tb = st["tbox"]
    C.check("s01: 'dear' on the left column axis", m["dear"], col); C.check("s01: 'santa,' on the left column axis", m["santa"], col)
    C.check("s01: candy bar on the left column axis", m["bar"], col); C.check("s01: '100% used' on the bar's axis", m["label"], (col[0], m["bar"][1], col[2], m["bar"][3]))
    stack = (min(m["dear"][0], m["santa"][0], m["bar"][0]), m["dear"][1], max(m["dear"][2], m["santa"][2], m["bar"][2]), m["label"][3])
    C.check("s01: left stack (dear santa, + bar + label) centred on the column and on the terminal's height", stack, col, axis="xy")
    C.check("s01: terminal + left column as one block centred in the frame", (col[0], tb[1], tb[2], tb[3]), (0, 0, C.W, C.H))
    hit = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    ink_l = min(m["dear"][0], m["santa"][0], m["bar"][0], m["label"][0])
    for nm, z in (("at the cut in", 1.0), ("at the end of the push", PUSH)):
        L = (ink_l - C.W / 2) * z + C.W / 2; R = C.W - ((tb[2] - C.W / 2) * z + C.W / 2)
        P.CHECKS.append(f"{'PASS' if abs(L - R) <= 2 and min(L, R) >= 40 else 'FAIL'}  s01: outer margins {nm}: {L:.0f} px left of the column's ink, {R:.0f} px right of the terminal (equal within 2 px); {tb[0] - max(m['dear'][2], m['santa'][2], m['bar'][2]):.0f} px between the column and the terminal")
    things = dict(terminal=tb, dear=m["dear"], santa=m["santa"], bar=m["bar"], label=m["label"]); pairs = [(a, b) for a in things for b in things if a < b and hit(things[a], things[b])]
    P.CHECKS.append(f"{'PASS' if not pairs else 'FAIL'}  s01: terminal, lettering, bar and label overlap each other: {pairs or 'none'}")
    fh = [f for f in st["flakes"] for b in things.values() if hit((f[0] - 8, f[1] - 8, f[2] + 8, f[3] + 8), b)]
    P.CHECKS.append(f"{'PASS' if not fh else 'FAIL'}  s01: {len(st['flakes'])} asterisk flakes, {len(fh)} touching a word, the bar, the label or the terminal")
    inside = all(b[0] >= 30 and b[1] >= 30 and b[2] <= C.W - 30 and b[3] <= C.H - 30 for b in things.values())
    P.CHECKS.append(f"{'PASS' if inside else 'FAIL'}  s01: everything at least 30 px inside the frame before the push (terminal {tb}, column {tuple(int(v) for v in col)})")
    # the widest transcript line must fit the terminal's columns
    longest = max(len("".join((s if isinstance(s, str) else s[0]) for s in r[1])) if r[0] == "text" else (len(r[1]) + 2 if r[0] == "user" else 0) for tt in (4.0, 6.0, 8.0, 9.0, 11.0, 12.2) for r in rows_at(tt))
    P.CHECKS.append(f"{'PASS' if longest <= COLS else 'FAIL'}  s01: longest terminal line {longest} characters in {COLS} columns")
    P.CHECKS.append(f"INFO  s01: terminal type {FS} px, line {st['info']['lh']:.1f} px = 1/{C.H / st['info']['lh']:.1f} of frame height; window {tb[2] - tb[0]}x{tb[3] - tb[1]} px; bar label 50 px type; piped x-height {st['xh']} px ('dear' {int(m['dear'][2] - m['dear'][0])}x{int(m['dear'][3] - m['dear'][1])}, 'santa,' {int(m['santa'][2] - m['santa'][0])}x{int(m['santa'][3] - m['santa'][1])} px)")
    P.CHECKS.append("INFO  s01: on-screen copy: Hey Claude? / Yes? / Can you write my letter to Santa? / Of course. What would you like? / A Claude subscription. / Write(letter_to_santa_FINAL_v2.md) / You already have Claude Ultra. / I finished it… again. / Checking it twice… / dear santa, / N% used")
    C.save_checks("s01_letter")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
