"""Window 5, pre-chorus 1, 67.93-86.40 s. "Stay in your lane!" lands on a hard cut into the ivory: big piped words
(all i want / for christmas / is another / claude subscription!), chenille ULTRA!, then three real-looking documents:
a ticked checkbox "not an addiction", an expense report (business purpose: slop empire), a job posting (Reports to: herself),
and the reprise in chenille: ALL I WANT / FOR CHRISTMAS / is another claude account!"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import core as C, pipe as P, parcel as PC
T0, TE, T1 = 67.93, 68.10, 86.40
LA = C.line("All I want", "PRE1", 0); LB = C.line("Is another Claude subscription", "PRE1"); LU = C.line("(Ultra!)", "PRE1"); LC = C.line("It is not", "PRE1")
LD = C.line("It's technically", "PRE1"); LE = C.line("Look at my job", "PRE1"); LF = dict(C.line("All I want", "PRE1", 1)); LG = dict(C.line("Is another Claude account", "PRE1"))
LF["wt"] = [80.62, 81.60, 82.42, 83.28, 83.78]; LG["wt"] = [84.48, 84.72, 85.44, 85.76]          # read off the vocal envelope (the aligner spaced these evenly)
T_A2, T_U, T_C, T_D, T_E, T_F = LB["s"], LU["s"], LC["s"], LD["s"], 77.70, 82.36          # r2: the job description comes in at 77.70 (was 78.28) and holds to the beat at 82.36 (was 80.62): 4.7 s to read it
T_TICK = LC["wt"][4]; T_CIRC = LD["wt"][4]; T_UL = LE["wt"][4] + 0.05
# r2 (her f2404/f2418 notes: funnier, like an actual AI engineer job description; "12 agents + a goldendoodle" is her line, kept exact)
JOB = [("TITLE", "Principal Slopcore Architect", 77.86), ("REPORTS TO", "herself", LE["wt"][1]), ("DIRECT REPORTS", "12 agents + a goldendoodle", LE["wt"][3]),
       ("REQUIREMENTS", "\u2022 10+ years with a model released in March", 80.10), ("", "\u2022 approves 400 permission prompts a day", 80.66)]
JOB_W, JOB_H, JOB_Y, JOB_PITCH, JOB_LPX, JOB_VPX = 1720, 780, 252, 122, 44, 78
SHOTS = [("all i want / for christmas", T0, T_A2), ("is another / claude / subscription!", T_A2, T_U), ("ULTRA!", T_U, T_C), ("[x] not an addiction", T_C, T_D),
         ("expense report: business purpose, slop empire", T_D, T_E), ("job description: reports to herself, 12 agents + a goldendoodle, 10+ years with a model released in March", T_E, T_F), ("ALL I WANT / FOR CHRISTMAS / is another claude account!", T_F, T1)]
PEN = (196, 34, 44); INTER = "Inter-SemiBold.otf"; INTERR = "Inter-Regular.otf"; INTERB = "InterDisplay-Bold.otf"
P.g("ı", .42, P.S((.16, 1.04), (.16, .5), (.16, .12), (.24, .02), (.36, .08)))          # an i with no dot: the present is its dot
_S = {}
def S():
    if _S: return _S
    w = lambda k, *a, **kw: _S.__setitem__(k, C.word(*a, on_light=True, **kw))
    w("all", "all", 128, seed=3, colors=("red", "green", "blue")); w("i", "ı", 128, seed=4, colors=("lilac",)); w("want", "want", 128, seed=5, colors=("green", "red", "orange", "blue"))
    w("for", "for", 128, seed=6, colors=("blue", "lilac", "red")); w("christmas", "christmas", 128, seed=7, colors=("red", "green", "lilac", "blue", "orange", "green", "red", "blue", "green"))
    w("is", "is", 96, seed=8); w("another", "another", 96, seed=9); w("claude", "claude", 130, seed=10, colors=("orange", "red", "green", "blue", "lilac", "red")); w("sub", "subscription!", 104, seed=11)
    _S["ultra"] = C.chen("ULTRA!", h=296, seed=2, colors=("red", "green", "blue", "lilac", "orange", "red"))
    w("an", "an addiction", 78, seed=12, colors=("lilac",) ); w("not", "not an addiction", 78, seed=13)
    _S["box"] = P.bead_layer([("s", [(-52, -52), (52, -52), (52, 52), (-52, 52), (-52, -52), (-40, -52)])], 7, (92, 78, 68), shadow=0.3)
    _S["tick"] = P.bead_layer([("s", [(-46, 0), (-14, 40), (58, -62)])], 12, C.RED, shadow=0.35)
    w("h_exp", "expense report", 70, seed=14); w("h_job", "job description", 70, seed=15); w("h_job2", "job description", 58, seed=15)          # r2: h_job2 for the taller job card (4%+ headroom)
    _S["allc"] = [C.chen(x, h=196, seed=20 + i, colors=cs) for i, (x, cs) in enumerate((("ALL", ("red", "green", "blue")), ("I", ("lilac",)), ("WANT", ("green", "orange", "red", "blue"))))]
    _S["forc"] = [C.chen(x, h=134, seed=30 + i, colors=cs) for i, (x, cs) in enumerate((("FOR", ("blue", "red", "green")), ("CHRISTMAS", ("red", "green", "lilac", "blue", "orange", "green", "red", "blue", "lilac"))))]
    w("acct", "is another claude account!", 60, seed=16)
    _S["par"] = PC.parcel(1, 96); _S["par_s"] = PC.parcel(1, 62)
    return _S
def row(words, y, gap):
    pos, _ = C.line_of(words, C.W / 2, y, gap); return pos
def box_of(bs): bs = [b for b in bs if b]; return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
def present(c, x, y, key="par_s"):
    im, (ax, ay), bb = _S[key]; P.paste(c, im, int(x - (bb[0] + bb[2]) / 2), int(y - ay)); return (x - (bb[2] - bb[0]) / 2, y - (ay - bb[1]), x + (bb[2] - bb[0]) / 2, y)
def card(w, h, r=30):
    k = ("card", w, h)
    if k not in _S:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=(255, 255, 255, 255), outline=(226, 218, 204, 255), width=2); _S[k] = im
    return _S[k].copy()
def pen_ellipse(d, box, u, width=9):
    if u <= 0: return
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; rx, ry = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
    pts = [(cx + rx * 1.02 * math.cos(a) + 3 * math.sin(3 * a), cy + ry * 1.04 * math.sin(a)) for a in np.linspace(-2.2, -2.2 + (2 * math.pi + 0.5) * min(1, u), 70)]
    if len(pts) > 1: d.line(pts, fill=PEN, width=width, joint="curve")
def pen_line(d, x0, x1, y, u, width=9):
    if u <= 0: return
    pts = [(x0 + (x1 - x0) * f, y + 4 * math.sin(f * 9)) for f in np.linspace(0, min(1, u), 30)]
    if len(pts) > 1: d.line(pts, fill=PEN, width=width, joint="curve")

# ---------------------------------------------------------------- the cards
def a1(t, final=False):
    s = S(); c = C.ground("ivory", seed=11); p1 = row([s["all"], s["i"], s["want"]], 420, 120); p2 = row([s["for"], s["christmas"]], 840, 110); bx = []
    for k, (key, pos) in enumerate(zip(("all", "i", "want", "for", "christmas"), p1 + p2)):
        on = LA["wt"][k]; bx.append(s[key].draw(c, pos[0], pos[1] - C.hop(t, on + 0.5, 14, 0.24), p=1 if final else C.prog(t, on, 0.42 if k != 1 else 0.2), anchor="base"))
    # the present is the dot on the i
    ix, iy = p1[1]; land = LA["wt"][1] + 0.18
    if final or t >= land - 0.25:
        y = iy - 128 * 1.04 - 26 - (0 if final else 500 * (1 - C.ease_in(C.prog(t, land - 0.25, 0.25), 2)) + 30 * abs(math.sin((t - land) * 9)) * math.exp(-(t - land) * 5) * (t > land))
        bx.append(present(c, ix + 4, y, "par"))
    return (c, bx) if final else c
def a2(t, final=False):
    s = S(); c = C.ground("ivory", seed=12); p1 = row([s["is"], s["another"]], 232, 70); bx = []
    for k, (key, pos) in enumerate(zip(("is", "another"), p1)): bx.append(s[key].draw(c, *pos, p=1 if final else C.prog(t, LB["wt"][k], 0.3), anchor="base"))
    bx.append(s["claude"].draw(c, C.W / 2, 590, p=1 if final else C.prog(t, LB["wt"][2], 0.4), anchor="base")); bx.append(s["sub"].draw(c, C.W / 2, 905, p=1 if final else C.prog(t, LB["wt"][3], 0.5), anchor="base"))
    bx.append(present(c, 1760, 1020))
    return (c, bx) if final else c
def ultra(t, final=False):
    s = S(); c = C.ground("ivory", seed=13); k = 1 if final else min(1.03, C.pop(t - T_U, 16, 20)); b = s["ultra"].draw(c, C.W / 2, C.H / 2 - 10, scale=k)          # capped: the word never leaves the frame while it pops
    if not final:
        for j in range(10):                                    # a burst of flakes
            a = j * 0.628 + 0.3; r = 380 + 520 * C.ease_out(C.prog(t, T_U, 0.5)); f = C.flake_sprite(34 + 4 * (j % 3), P.PAL[("red", "green", "blue", "lilac")[j % 4]], seed=j)
            x, y = C.W / 2 + r * 1.25 * math.cos(a), C.H / 2 + r * 0.62 * math.sin(a)
            if abs(y - C.H / 2) > 230 or abs(x - C.W / 2) > 800: P.paste(c, f, int(x - f.width / 2), int(y - f.height / 2))
    return (c, [b]) if final else c
def form(t, final=False):
    s = S(); c = C.ground("ivory", seed=14); bx = []; XB = int(C.W / 2 - (166 + max(s["an"].w, s["not"].w)) / 2 + 56); XT = XB + 110; bl, (ox, oy) = s["box"]
    for k, (key, y) in enumerate((("an", 380), ("not", 690))):
        P.paste(c, bl, XB + ox, y - 40 + oy); sp = s[key]; b = sp.draw(c, XT + sp.w / 2, y, p=1 if (final or k == 0) else C.prog(t, T_C, 0.5), anchor="base"); bx.append((XB - 56, b[1] if b else y - 150, XT + max(s["an"].w, s["not"].w), b[3] if b else y))
    u = 1 if final else C.pop(t - T_TICK, 16, 20) if t >= T_TICK else 0
    if u > 0:
        tk, (tx, ty) = s["tick"]; tk2 = tk if u == 1 else tk.resize((max(2, int(tk.width * u)), max(2, int(tk.height * u))), Image.BILINEAR); P.paste(c, tk2, int(XB + tx * u), int(690 - 40 + ty * u))
    bx.append(present(c, 1760, 1020))
    return (c, bx) if final else c
PAPER_W, PAPER_H, PAPER_Y = 1660, 700, 300
def sheet():
    """a cream paper form (same paper as her list), with its soft shadow."""
    if "sheet" not in _S:
        rs = np.random.RandomState(5); a = np.zeros((PAPER_H, PAPER_W, 3), np.float32) + np.array((246, 237, 217), np.float32)
        import cv2
        n1 = cv2.GaussianBlur(rs.normal(0, 1, (PAPER_H, PAPER_W)).astype(np.float32), (0, 0), 1.2); a *= (1 + 0.010 * n1 / n1.std())[..., None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PAPER_W - 1, PAPER_H - 1), radius=16, fill=255)
        ImageDraw.Draw(im).rounded_rectangle((1, 1, PAPER_W - 2, PAPER_H - 2), radius=16, outline=(222, 208, 182, 255), width=3); im.putalpha(m); _S["sheet"] = im
    return _S["sheet"].copy()
PRINT = (104, 90, 78); PENINK = (34, 42, 92)
def job_sheet():
    """r2: the job description's paper (bigger than the expense report's: six rows)."""
    if "jsheet" not in _S:
        import cv2
        rs = np.random.RandomState(6); a = np.zeros((JOB_H, JOB_W, 3), np.float32) + np.array((246, 237, 217), np.float32)
        n1 = cv2.GaussianBlur(rs.normal(0, 1, (JOB_H, JOB_W)).astype(np.float32), (0, 0), 1.2); a *= (1 + 0.010 * n1 / n1.std())[..., None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, JOB_W - 1, JOB_H - 1), radius=16, fill=255)
        ImageDraw.Draw(im).rounded_rectangle((1, 1, JOB_W - 2, JOB_H - 2), radius=16, outline=(222, 208, 182, 255), width=3); im.putalpha(m); _S["jsheet"] = im
    return _S["jsheet"].copy()
def job(t, final=False):
    """r2: a real-looking AI engineer job posting, filled in by hand on the words; the red pen under her goldendoodle line."""
    s = S(); c = C.ground("ivory", seed=16); bx = {}
    bx["head"] = s["h_job2"].draw(c, C.W / 2, 140, p=1 if final else C.prog(t, T_E, 0.7))
    px0 = (C.W - JOB_W) // 2; sh = job_sheet(); P.shadow_under(c, sh, px0, JOB_Y, blur=26, off=(0, 18), strength=0.30, color=(70, 46, 22)); d = ImageDraw.Draw(c); bx["card"] = (px0, JOB_Y, px0 + JOB_W, JOB_Y + JOB_H)
    fl, fv = C.mono(JOB_LPX, True), C.hand(JOB_VPX); LX = px0 + 70; RX = px0 + JOB_W - 70; y0 = JOB_Y + 96
    VX = LX + max(d.textbbox((0, 0), r[0], font=fl)[2] for r in JOB if r[0]) + 44
    for i, (lab, val, on) in enumerate(JOB):
        y = y0 + i * JOB_PITCH
        if lab: d.text((LX, y - 22), lab, font=fl, fill=PRINT)
        d.line([(VX, y + 34), (RX, y + 34)], fill=(176, 160, 138), width=3)
        if final or t >= on - 0.02:
            v = val if final else C.typed(val, t, on, on + 0.42); bb = d.textbbox((0, 0), val, font=fv); ty = y + 36 - d.textbbox((0, 0), "morale", font=fv)[3]
            d.text((VX + 14, ty), v, font=fv, fill=PENINK); bx["v%d" % i] = (VX + 14 + bb[0], ty + bb[1], VX + 14 + bb[2], ty + bb[3])
    if "v2" in bx: m = bx["v2"]; pen_line(d, m[0] - 6, m[2] + 6, m[3] + 14, 1 if final else C.prog(t, T_UL, 0.28))
    bx["right"] = RX; present(c, 1866, 1046)
    return (c, bx) if final else c
def doc(t, which, final=False):
    """a paper form: printed mono labels, filled in in her handwriting on the words, the red pen on the punchline."""
    s = S(); c = C.ground("ivory", seed=15 + which); bx = {}
    head = s["h_exp" if which == 0 else "h_job"]; t0 = T_D if which == 0 else T_E; bx["head"] = head.draw(c, C.W / 2, 160, p=1 if final else C.prog(t, t0, 0.8))
    px0 = (C.W - PAPER_W) // 2; sh = sheet(); P.shadow_under(c, sh, px0, PAPER_Y, blur=26, off=(0, 18), strength=0.30, color=(70, 46, 22)); d = ImageDraw.Draw(c); bx["card"] = (px0, PAPER_Y, px0 + PAPER_W, PAPER_Y + PAPER_H)
    fl, fv = C.mono(50, True), C.hand(90); LX = px0 + 80; RX = px0 + PAPER_W - 80
    if which == 0: rows = [("ITEM", "Claude Ultra (another one)", LD["wt"][1]), ("BUSINESS PURPOSE", "slop empire", LD["wt"][3]), ("RECEIPT", "under the tree", LD["wt"][4] + 0.55)]; pitch = 196; y0 = PAPER_Y + 112
    else: rows = [("TITLE", "Principal Slopcore Architect", LE["s"] + 0.05), ("REPORTS TO", "herself", LE["wt"][1]), ("DIRECT REPORTS", "12 agents", LE["wt"][3]), ("REQUIREMENTS", "another Claude subscription", LE["wt"][4])]; pitch = 152; y0 = PAPER_Y + 100
    VX = LX + max(d.textbbox((0, 0), r[0], font=fl)[2] for r in rows) + 44
    for i, (lab, val, on) in enumerate(rows):
        y = y0 + i * pitch; d.text((LX, y - 22), lab, font=fl, fill=PRINT); d.line([(VX, y + 34), (RX, y + 34)], fill=(176, 160, 138), width=3)          # the printed label and its rule
        if final or t >= on - 0.02:
            v = val if final else C.typed(val, t, on, on + 0.38); bb = d.textbbox((0, 0), val, font=fv)
            ty = y + 36 - d.textbbox((0, 0), "morale" if val == "slop empire" else val, font=fv)[3]   # "slop empire" sits on the line like "morale" did (its p's descend below it)
            d.text((VX + 14, ty), v, font=fv, fill=PENINK); vb = (VX + 14 + bb[0], ty + bb[1], VX + 14 + bb[2], ty + bb[3]); bx["v%d" % i] = vb
    if which == 0 and "v1" in bx: m = bx["v1"]; pen_ellipse(d, (m[0] - 34, m[1] - 16, m[2] + 34, m[3] + 22), 1 if final else C.prog(t, T_CIRC, 0.28))
    if which == 1 and "v3" in bx: m = bx["v3"]; pen_line(d, m[0] - 6, m[2] + 6, m[3] + 22, 1 if final else C.prog(t, T_UL, 0.25))
    bx["right"] = RX; present(c, 1810, 1046)
    return (c, bx) if final else c
def reprise(t, final=False):
    s = S(); c = C.ground("ivory", seed=18); p1 = row(s["allc"], 262, 100, ); p2 = row(s["forc"], 560, 74); bx = []
    for k, (sp, pos) in enumerate(zip(s["allc"] + s["forc"], p1 + p2)):
        on = LF["wt"][k]; kk = 1 if final else (min(1.05, C.pop(t - on, 14, 18)) if t >= on else 0)          # wide lines: almost no overshoot, they must stay inside the frame
        if kk <= 0.03: continue
        x, y = pos[0], pos[1] - sp.h / 2 + (98 if k < 3 else 67) - C.hop(t, on + 0.9, 12, 0.24)
        if k == 0 and not final:                                   # ALL is held: big on the frame axis, then it steps aside into its line as "I" arrives
            v = C.ease(C.prog(t, LF["wt"][1] - 0.20, 0.42)); x = C.lerp(C.W / 2, x, v); y = C.lerp(430, y, v); kk *= C.lerp(1.55, 1.0, v)
        bx.append(sp.draw(c, x, y, scale=kk))
    im, (ax, ay), pbb = s["par"]; pw = pbb[2] - pbb[0]; tot = s["acct"].w + 56 + pw; x0 = C.W / 2 - tot / 2
    b = s["acct"].draw(c, x0 + s["acct"].w / 2, 900, p=1 if final else C.prog(t, LG["wt"][0], 1.25), anchor="base"); bx.append(b)
    if final or t >= LG["wt"][3] - 0.1:                       # the present hops in along the baseline from the right edge (it never crosses a word)
        tx = x0 + s["acct"].w + 56 + pw / 2; v = 1 if final else C.ease_out(C.prog(t, LG["wt"][3] - 0.1, 0.45), 2); x = C.lerp(C.W + 120, tx, v); y = 906 - (0 if final else 90 * abs(math.sin(v * math.pi * 2)) * (1 - v * 0.6))
        bx.append(present(c, x, y, "par"))
    return (c, bx) if final else c
def frame(t):
    if t < T_A2: return C.cam(a1(t), t, TE, hits=LA["wt"], push=0.006)
    if t < T_U: return C.cam(a2(t), t, T_A2, hits=LB["wt"], push=0.008)
    if t < T_C: return C.cam(ultra(t), t, T_U, hits=[T_U], push=0.02, kick=0.018, base=1.0)
    if t < T_D: return C.cam(form(t), t, T_C, hits=[T_C, T_TICK], push=0.012, kick=0.02)
    if t < T_E: return C.cam(doc(t, 0), t, T_D, hits=[T_D, LD["wt"][1], LD["wt"][3], T_CIRC], push=0.005)
    if t < T_F: return C.cam(job(t), t, T_E, hits=[T_E, LE["wt"][3], T_UL], push=0.003)
    img = reprise(t)
    return C.cam(img, t, T_F, hits=LF["wt"] + LG["wt"], push=0.004, base=1.0, kick=0.012)
def render(t):
    if t < TE:
        if "first" not in _S: S(); _S["first"] = frame(TE)
        return C.enter(t, T0, 5, _S["first"], dur=TE - T0, u0=0.58)
    return frame(t)
def checks():
    F = (0, 0, C.W, C.H); out = []
    c, bx = a1(0, True); out.append(c); C.check("s05 a1: 'all i want' on the frame axis", box_of(bx[:3]), F); C.check("s05 a1: 'for christmas' on the frame axis", box_of(bx[3:5]), F)
    P.CHECKS.append(f"INFO  s05 a1: the present (the i's dot) is {int(bx[2][0] - bx[5][2])} px left of 'want' and {int(bx[5][0] - bx[0][2])} px right of 'all'; line gap {int(box_of(bx[3:5])[1] - box_of(bx[:3])[3])} px")
    c, bx = a2(0, True); out.append(c); C.check("s05 a2: 'is another' on the frame axis", box_of(bx[:2]), F); C.check("s05 a2: 'claude' on the frame axis", bx[2], F); C.check("s05 a2: 'subscription!' on the frame axis", bx[3], F)
    P.CHECKS.append(f"INFO  s05 a2: line gaps {int(bx[2][1] - box_of(bx[:2])[3])} / {int(bx[3][1] - bx[2][3])} px; margins {int(bx[3][0])} / {int(C.W - bx[3][2])} px")
    c, bx = ultra(0, True); out.append(c); C.check("s05: chenille 'ULTRA!' centred in the frame", bx[0], F, "xy", 3.0)
    c, bx = form(0, True); out.append(c); C.check("s05 form: the two checkbox rows as one block on the frame axis", box_of(bx[:2]), F, tol=4.0)
    for which, nm in ((0, "expense report"), (1, "job description")):
        c, bx = doc(0, which, True) if which == 0 else job(0, True); out.append(c); C.check(f"s05 {nm}: piped header on the frame axis", bx["head"], F); C.check(f"s05 {nm}: the paper form on the frame axis", bx["card"], F)
        vals = [bx[k] for k in bx if k.startswith("v")]; ok = all(v[2] <= bx["right"] for v in vals) and bx["card"][1] - bx["head"][3] >= 16
        P.CHECKS.append(f"{'PASS' if ok else 'FAIL'}  s05 {nm}: every handwritten value ends inside its rule (widest ends {int(max(v[2] for v in vals))} of {int(bx['right'])}); header clear of the paper by {int(bx['card'][1] - bx['head'][3])} px; labels JBMono bold {50 if which == 0 else JOB_LPX} px, handwriting Caveat {90 if which == 0 else JOB_VPX} px (ink about {int(vals[0][3] - vals[0][1])} px)")
    c, bx = reprise(0, True); out.append(c); C.check("s05 reprise: chenille 'ALL I WANT' on the frame axis", box_of(bx[:3]), F); C.check("s05 reprise: chenille 'FOR CHRISTMAS' on the frame axis", box_of(bx[3:5]), F); C.check("s05 reprise: 'is another claude account!' + the present on the frame axis", box_of(bx[5:]), F, tol=2.5)
    C.save_checks("s05_prechorus"); return out
if __name__ == "__main__":
    out = checks(); sh = Image.new("RGB", (1600, 900), (20, 20, 24))
    for k, c in enumerate(out): sh.paste(c.convert("RGB").resize((533, 300)), ((k % 3) * 533, (k // 3) * 300))
    sh.save(C.HERE + "/_s05.jpg", quality=88)
