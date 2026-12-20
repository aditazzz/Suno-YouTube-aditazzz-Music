"""Scene 12, window 12, the last pre-chorus (195.12 - 207.44 s): "All I got for Christmas / Is another Claude subscription! (Two Ultras!)",
THE TAG ("to: me / from: me / with insufficient supervision!", the approved money shot from tag.py), the reprise in chenille,
"I wrapped it up" (the ribbon goes round the present, the bow pops) "and acted shocked" (cast plate her_shocked).
  JJ_J=5 python render.py scene s12_tag        python scenes/s12_tag.py checks
Word onsets are measured on build/vocals16.wav (the aligner is right for the first two lines and up to 0.5 s late in the reprise)."""
import os, sys, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core as C, pipe as P, parcel as PC, tag as TG

SID = "s12_tag"; T0 = 195.12; T_IN = 195.52; T_END = 207.44
A_ON = dict(all=195.54, i=195.72, got=195.84, land=195.98, land2=196.28, christmas=196.28); A_FOR = 196.00
T_B = 196.84; B_ON = [196.84, 197.12, 197.56, 197.84]                 # is / another / claude / subscription!
T_U = 198.30; U_ON = [198.32, 198.50]                                  # (Two Ultras!): one ULTRA! on each word
T_TAG = 199.00; TO_ON = (198.86, 0.40); FROM_ON = [(199.22, 0.26, 0.62), (199.68, 0.22, 1.0)]     # "to: me" / "from" then "me"
HAND = [("with ", 200.08, 0.16), ("insufficient ", 200.26, 0.50), ("supervision!", 200.78, 0.40)]; T_TAG_DONE = 201.19          # written from "With" (200.08), ahead of the voice, so it can be read
T_R = 202.41                                                           # bar line: the tag has been complete for 0.6 s
R_ON = dict(ALL=202.41, I=202.41, GOT=202.41, FOR=202.50, CHRISTMAS=202.78, line=[203.48, 203.66, 204.12, 204.48])
T_W = 204.86; W_ON = dict(wrapped=205.16, it=205.36, up=205.60)
T_P = 206.04; P_ON = dict(acted=206.08, shocked=206.44)
SHOTS = [("enter window 12", T0, T_IN), ("all i got / for christmas", T_IN, T_B), ("is another / claude / subscription!", T_B, T_U), ("ULTRA! ULTRA!", T_U, T_TAG),
         ("THE TAG: to: me / from: me / with insufficient supervision!", T_TAG, T_R), ("ALL I GOT / FOR CHRISTMAS / is another claude account!", T_R, T_W),
         ("I wrapped it up", T_W, T_P), ("and acted shocked (cast plate her_shocked)", T_P, T_END)]
PLATE = "her_shocked"; PLATE_NOTE = "close on her, hands to her cheeks, the present in her lap"
_K = {}; F = (0, 0, C.W, C.H)

def row_x(widths, cx, gap):
    tot = sum(widths) + gap * (len(widths) - 1); x = cx - tot / 2; out = []
    for w in widths: out.append(x + w / 2); x += w + gap
    return out, (cx - tot / 2, cx + tot / 2)
def box_of(bs): bs = [b for b in bs if b]; return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
def present(c, cx, ground, S, lift=0.0, squash=1.0):
    """the present with its visible box centred on cx, standing on y = ground (lifted by `lift` px). -> its box."""
    im, (ax, ay), bb = PC.parcel(1, S)
    if abs(squash - 1) > 0.004:
        im = im.resize((int(round(im.width * (2 - squash))), int(round(im.height * squash))), Image.BILINEAR); kx, ky = 2 - squash, squash
    else: kx = ky = 1.0
    x = cx - (bb[0] + bb[2]) / 2 * kx; y = ground - ay * ky - lift; c.paste(im, (int(round(x)), int(round(y))), im)
    return (x + bb[0] * kx, y + bb[1] * ky, x + bb[2] * kx, y + bb[3] * ky)
def bg(key, avoid, seed, n=9):
    if key not in _K:
        g = C.ground("ivory", seed=seed); C.static_flakes(g, avoid, n=n, seed=seed * 7 + 1, region=(50, 40, C.W - 50, C.H - 50)); _K[key] = g
    return _K[key].copy()
def hopsq(t, on, amp=34, dur=0.26):
    """(lift, squash) of the present for a hop that starts on `on`: up and down, with a little squash as it lands."""
    u = (t - on) / dur
    if u <= 0: return 0.0, 1.0
    if u < 1: return amp * math.sin(math.pi * u), 1.0 + 0.05 * math.sin(math.pi * u)
    v = t - on - dur; return 0.0, 1.0 - 0.10 * math.exp(-v * 16) * math.cos(v * 26)

def last_hop(t, ons, amp):
    past = [o for o in ons if o <= t]; return hopsq(t, max(past), amp) if past else (0.0, 1.0)

def cam_z(t, t0, hits, push=0.006, base=1.012, kick=0.013): return base + push * (t - t0) + C.pulse(t, hits, 9, kick)
def edge_margin(fn, t0, t1, zfn):
    """the smallest distance of any lettering or present to a frame edge over every frame of a shot, pops and the camera's zoom included."""
    worst = (1e9, 0.0)
    for i in range(int(round(t0 * C.FPS)), int(round(t1 * C.FPS))):
        t = i / C.FPS; z = zfn(t)
        for b in [b for b in fn(t, raw=True)[1] if b]:
            m = min(960 + (b[0] - 960) * z, C.W - (960 + (b[2] - 960) * z), 540 + (b[1] - 540) * z, C.H - (540 + (b[3] - 540) * z)) - 4      # 4 px for the sway
            if m < worst[0]: worst = (m, t)
    return worst
PGAP = 34                                                     # between the two presents (this pre-chorus she has two: "Two Ultras")

# ------------------------------------------------------------------ A: all i got [present] / for christmas
def a_kit():
    if "a" not in _K:
        w = dict(all=C.word("all", 128, seed=3, colors=("red", "green", "blue")), i=C.word("i", 128, seed=4, colors=("lilac",)), got=C.word("got", 128, seed=24, colors=("green", "orange", "red")),
                 **{"for": C.word("for", 128, seed=6, colors=("blue", "lilac", "red")), "christmas": C.word("christmas", 128, seed=7, colors=("red", "green", "lilac", "blue", "orange", "green", "red", "blue", "green"))})
        pim, (pax, pay), pbb = PC.parcel(1, A_PS); pw = pbb[2] - pbb[0]
        xs, span1 = row_x([w["all"].w, w["i"].w, w["got"].w, 2 * pw + PGAP], 960, 84); xs2, span2 = row_x([w["for"].w, w["christmas"].w], 960, 110)
        _K["a"] = dict(w=w, xs=xs, span1=span1, xs2=xs2, span2=span2, pw=pw, y1=430, y2=850)
    return _K["a"]
A_PS = 168
def shot_a(t, final=False, raw=False):
    k = a_kit(); w = k["w"]; avoid = [(k["span1"][0], 150, k["span1"][1], 500), (k["span2"][0], 580, k["span2"][1], 930)]
    c = bg("A", avoid, seed=31); bx = []
    for key, x in zip(("all", "i", "got"), k["xs"]): bx.append(w[key].draw(c, x, k["y1"], p=1 if final else C.prog(t, A_ON[key], 0.26 if key != "i" else 0.12), anchor="base"))
    for key, x, on in zip(("for", "christmas"), k["xs2"], (A_FOR, A_ON["christmas"])): bx.append(w[key].draw(c, x, k["y2"], p=1 if final else C.prog(t, on, 0.40), anchor="base"))
    for j, (land, px) in enumerate(((A_ON["land"], k["xs"][3] - (k["pw"] + PGAP) / 2), (A_ON["land2"] + 0.10, k["xs"][3] + (k["pw"] + PGAP) / 2))):     # two presents drop in: "all i got [these]"
        if final: bx.append(present(c, px, k["y1"], A_PS)); continue
        if t < land - 0.22: continue
        u = C.prog(t, land - 0.22, 0.22); lift = 620 * (1 - u * u); sq = 1.0
        if u >= 1:
            v = t - land; sq = 1.0 - 0.12 * math.exp(-v * 14) * math.cos(v * 24); lift = 0.0
            if j == 0 and t >= A_ON["christmas"]: lift, sq = hopsq(t, A_ON["christmas"], 44)
        b_ = present(c, px, k["y1"], A_PS, lift=lift, squash=sq)
        if not (raw and u < 1): bx.append(b_)                 # while it is still dropping in from above the frame it is not measured against the edge
    if raw: return c, bx
    return (c, bx) if final else C.cam(c, t, T_IN, hits=A_HITS)
A_HITS = [A_ON["all"], A_ON["got"], A_ON["land"], A_ON["christmas"]]

# ------------------------------------------------------------------ B: is another / claude / subscription!
B_PS = 150
def b_kit():
    if "b" not in _K:
        w = [C.word("is", 90, seed=8), C.word("another", 90, seed=9), C.word("claude", 132, seed=10, colors=("orange", "red", "green", "blue", "lilac", "red")), C.word("subscription!", 100, seed=11)]
        pim, _, pbb = PC.parcel(1, B_PS); pw = pbb[2] - pbb[0]; xs, span = row_x([w[0].w, w[1].w], 960, 70); xc, span2 = row_x([pw, w[2].w, pw], 960, 96)
        _K["b"] = dict(w=w, xs=xs, span=span, xc=xc, span2=span2, ys=(278, 606, 890))
    return _K["b"]
def shot_b(t, final=False, raw=False):
    k = b_kit(); w = k["w"]; avoid = [(k["span"][0], 70, k["span"][1], 340), (k["span2"][0] - 20, 340, k["span2"][1] + 20, 690), (960 - w[3].w / 2, 690, 960 + w[3].w / 2, 1000)]
    c = bg("B", avoid, seed=32); bx = []
    for j in range(2): bx.append(w[j].draw(c, k["xs"][j], k["ys"][0], p=1 if final else C.prog(t, B_ON[j], 0.26), anchor="base"))
    bx.append(w[2].draw(c, k["xc"][1], k["ys"][1], p=1 if final else C.prog(t, B_ON[2], 0.26), anchor="base")); bx.append(w[3].draw(c, 960, k["ys"][2], p=1 if final else C.prog(t, B_ON[3], 0.44), anchor="base"))
    for j, ons in enumerate((B_ON[0::2], B_ON[1::2])):             # the two presents stand either side of "claude" and take the words in turn
        lift, sq = (0.0, 1.0) if final else last_hop(t, ons, 34); bx.append(present(c, k["xc"][2 * j], k["ys"][1], B_PS, lift=lift, squash=sq))
    if raw: return c, bx
    return (c, bx) if final else C.cam(c, t, T_B, hits=B_ON)

# ------------------------------------------------------------------ U: ULTRA! ULTRA!
def u_kit():
    if "u" not in _K: _K["u"] = [C.chen("ULTRA!", h=236, seed=2, colors=("red", "green", "blue", "lilac", "orange", "red")), C.chen("ULTRA!", h=236, seed=9, colors=("green", "orange", "lilac", "red", "blue", "green"))]
    return _K["u"]
U_Y = (322, 742)
U_KICK = 0.014
def shot_u(t, final=False, raw=False):
    us = u_kit(); c = bg("U", [(200, 150, 1720, 930), (1620, 880, 1860, 1010)], seed=33, n=6); bx = []
    for j in range(2):
        if final or t >= U_ON[j]: bx.append(us[j].draw(c, 960, U_Y[j], scale=1 if final else C.pop(t - U_ON[j], 22, 20)))
    bx.append(present(c, 1690, 990, 62)); bx.append(present(c, 1780, 990, 62))
    if final or raw: return c, bx
    for j in range(12):                                        # a burst of flakes from each ULTRA! as it lands
        on = U_ON[j % 2]
        if t < on: continue
        a = j * 0.5236 + 0.2; r = 420 + 560 * C.ease_out(C.prog(t, on, 0.42)); f = C.flake_sprite(32 + 4 * (j % 3), P.PAL[("red", "green", "blue", "lilac")[j % 4]], seed=j)
        x, y = 960 + r * 1.3 * math.cos(a), U_Y[j % 2] + r * 0.40 * math.sin(a)
        if abs(x - 960) > 800 and 40 < y < C.H - 40 and 40 < x < C.W - 40: c.paste(f, (int(x - f.width / 2), int(y - f.height / 2)), f)
    return C.cam(c, t, T_U, hits=U_ON, kick=U_KICK)

# ------------------------------------------------------------------ THE TAG (tag.py's approved frame, piped on with the words)
def tag_kit():
    if "t" not in _K:
        c, TAG, AREA, (hx, hy) = TG.base(); cx = (AREA[0] + AREA[2]) / 2; mw = AREA[2] - AREA[0] - 150
        x1 = TG.line("to: me", 92, 5, mw)[2]; x2 = TG.line("from: me", 92, 12, mw)[2]
        s1 = C.word("to: me", x1, seed=5, on_light=True); s2 = C.word("from: me", x2, seed=12, on_light=True)
        hand = "with insufficient supervision!"; d = ImageDraw.Draw(c); fs = 92
        while True:
            f = P.font("Caveat-Medium.ttf", fs); bb = d.textbbox((0, 0), hand, font=f)
            if bb[2] - bb[0] <= AREA[2] - AREA[0] - 80 or fs < 50: break
            fs -= 2
        h3 = bb[3] - bb[1]; h1, h2 = s1.h, s2.h; g1, g2 = 30, 40; total = h1 + g1 + h2 + g2 + h3; y = (AREA[1] + AREA[3]) / 2 - total / 2; y3 = y + h1 + g1 + h2 + g2
        lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); b3 = P.text_centered(ImageDraw.Draw(lay), cx, y3 - bb[1], hand, f, (52, 48, 62, 255))
        fr = [f.getlength(hand[:len("with ")]) / f.getlength(hand), f.getlength(hand[:len("with insufficient ")]) / f.getlength(hand), 1.0]
        flakes = []; kb = [(cx - s.w / 2, cx + s.w / 2) for s in (s1, s2)]
        for (fx, fy, col, sz, sd) in [(AREA[0] + 80, y + 70, "red", 40, 1), (AREA[2] - 80, y + 56, "green", 46, 2), (AREA[0] + 56, y + h1 + g1 + h2 - 20, "blue", 34, 3), (AREA[2] - 52, y + h1 + g1 + h2 - 36, "lilac", 38, 4)]:
            if fx + sz / 2 + 16 < min(kb[0][0], kb[1][0]) or fx - sz / 2 - 16 > max(kb[0][1], kb[1][1]): fl = P.flake(sz, P.PAL[col], seed=sd); flakes.append((fl, int(fx - fl.width / 2), int(fy - fl.height / 2)))
        for fl, fx, fy in flakes: P.paste(c, fl, fx, fy)
        final = TG.make(checks=False)                          # the approved frame itself, shown once everything is on
        _K["t"] = dict(bg=c, s1=s1, s2=s2, cx=cx, y1=y + h1 / 2, y2=y + h1 + g1 + h2 / 2, lay=lay, b3=b3, fr=fr, fs=fs, final=final, TAG=TAG, AREA=AREA)
    return _K["t"]
def tag_frame(t):
    k = tag_kit()
    if t >= T_TAG_DONE: return k["final"].copy()
    c = k["bg"].copy(); k["s1"].draw(c, k["cx"], k["y1"], p=C.prog(t, *TO_ON))
    p2 = 0.0; prev = 0.0
    for on, dur, upto in FROM_ON: p2 = max(p2, prev + (upto - prev) * C.prog(t, on, dur)) if t >= on else p2; prev = upto
    k["s2"].draw(c, k["cx"], k["y2"], p=p2)
    hr = 0.0; prev = 0.0
    for (seg, on, dur), upto in zip(HAND, k["fr"]): hr = max(hr, prev + (upto - prev) * C.prog(t, on, dur)) if t >= on else hr; prev = upto
    if hr > 0:
        b3 = k["b3"]; box = (int(b3[0] - 6), int(b3[1] - 10), int(b3[0] - 6 + (b3[2] - b3[0] + 12) * hr), int(b3[3] + 10)); part = k["lay"].crop(box); c.paste(part, (box[0], box[1]), part)
    return c
def shot_tag(t):
    return C.cam(tag_frame(t), t, T_TAG, hits=(), push=0.0085, sway=0.0, base=1.0, kick=0.0, cx=960, cy=560)

# ------------------------------------------------------------------ R: ALL I GOT / FOR CHRISTMAS (chenille), is another claude account!
def r_kit():
    if "r" not in _K:
        MAXW = 1540                                             # every row keeps 190 px to the frame's sides when settled
        def fit(build, size, gap_k):
            while True:
                row = build(size); wd = sum(s.w for s in row) + gap_k * size * (len(row) - 1)
                if wd <= MAXW: return row, size
                size = int(size * min(0.97, MAXW / wd))
        top, h1 = fit(lambda h: [C.chen(x, h=h, seed=20 + i, colors=cs) for i, (x, cs) in enumerate((("ALL", ("red", "green", "blue")), ("I", ("lilac",)), ("GOT", ("green", "orange", "red"))))], 250, 0.42)
        mid, h2 = fit(lambda h: [C.chen(x, h=h, seed=30 + i, colors=cs) for i, (x, cs) in enumerate((("FOR", ("blue", "red", "green")), ("CHRISTMAS", ("red", "green", "lilac", "blue", "orange", "green", "red", "blue", "lilac"))))], 160, 0.48)
        pim, _, pbb = PC.parcel(1, 100); pw = pbb[2] - pbb[0]
        ws, xh3 = fit(lambda xh: [C.word(x, xh, seed=40 + i) for i, x in enumerate(("is", "another", "claude", "account!"))] + [type("B", (), dict(w=2 * pw + PGAP - 0.33 * xh))()], 58, 0.62); ws = ws[:4]
        x1, sp1 = row_x([s.w for s in top], 960, 0.42 * h1); x2, sp2 = row_x([s.w for s in mid], 960, 0.48 * h2); x3, sp3 = row_x([s.w for s in ws] + [2 * pw + PGAP], 960, 0.62 * xh3)
        _K["r"] = dict(top=top, mid=mid, ws=ws, x1=x1, x2=x2, x3=x3, sp1=sp1, sp2=sp2, sp3=sp3, y1=258, y2=566, y3=930, sizes=(h1, h2, xh3), pw=pw)
    return _K["r"]
R_KICK = 0.012
def shot_r(t, final=False, raw=False):
    k = r_kit(); avoid = [(k["sp1"][0], 90, k["sp1"][1], 430), (k["sp2"][0], 450, k["sp2"][1], 690), (k["sp3"][0], 760, k["sp3"][1], 1000)]; c = bg("R", avoid, seed=34, n=8); bx = []
    for j, (s, x) in enumerate(zip(k["top"], k["x1"])):           # sung under the tag (202.04-202.5): the three slam in together on the bar line
        if final or t >= T_R + j * 0.04: bx.append(s.draw(c, x, k["y1"], scale=1 if final else C.pop(t - T_R - j * 0.04, 22, 20)))
    for s, x, key in zip(k["mid"], k["x2"], ("FOR", "CHRISTMAS")):
        if final or t >= R_ON[key]: bx.append(s.draw(c, x, k["y2"], scale=1 if final else C.pop(t - R_ON[key], 22, 20)))
    for s, x, on in zip(k["ws"], k["x3"], R_ON["line"]): bx.append(s.draw(c, x, k["y3"], p=1 if final else C.prog(t, on, 0.24), anchor="base"))
    hops = [R_ON["CHRISTMAS"]] + R_ON["line"]
    for j in range(2):
        lift, sq = (0.0, 1.0) if final else last_hop(t, hops[j::2], 26); bx.append(present(c, k["x3"][4] + (j - 0.5) * (k["pw"] + PGAP), k["y3"], 100, lift=lift, squash=sq))
    if raw: return c, bx
    return (c, bx) if final else C.cam(c, t, T_R, hits=R_HITS, kick=R_KICK)
R_HITS = [R_ON["ALL"], R_ON["CHRISTMAS"]] + R_ON["line"]

# ------------------------------------------------------------------ W: I wrapped it up (the ribbon goes round the present, the bow pops)
W_CX, W_GROUND, W_S = 960, 900, 360
def w_kit():
    if "w" not in _K:
        ws = [C.word(x, 92, seed=50 + i) for i, x in enumerate(("wrapped", "it", "up!"))]; xs, span = row_x([s.w for s in ws], 960, 70)
        im, (ax, ay), bb = PC.parcel(1, W_S); bcx = W_CX; bcy = W_GROUND - (ay - (bb[1] + bb[3]) / 2); rx, ry = (bb[2] - bb[0]) * 0.74, (bb[3] - bb[1]) * 0.30
        pts = [(bcx + rx * math.cos(a), bcy + 20 + ry * math.sin(a) + 0.10 * rx * math.cos(a)) for a in np.linspace(-math.pi, math.pi, 49)]
        hoop, hoff = P.bead_layer([("s", pts)], 13, P.PAL["lilac"], shadow=0.28)
        yy, xx = np.mgrid[0:hoop.height, 0:hoop.width].astype(np.float32); ang = np.arctan2((yy + hoff[1] - bcy - 20) / ry, (xx + hoff[0] - bcx) / rx)        # -pi..pi; front half = positive (lower on screen)
        u = 0.26
        def loop(sg): return [(0, 0), (sg * 0.40 * u, -0.44 * u), (sg * 1.0 * u, -0.60 * u), (sg * 1.2 * u, -0.12 * u), (sg * 0.68 * u, 0.16 * u), (0, 0)]
        st = [("s", [(x * W_S, y * W_S) for x, y in loop(-1)]), ("s", [(x * W_S, y * W_S) for x, y in loop(1)]), ("s", [(0, 0), (-0.07 * W_S, 0.10 * W_S), (-0.13 * W_S, 0.24 * W_S)]), ("s", [(0, 0), (0.08 * W_S, 0.11 * W_S), (0.12 * W_S, 0.25 * W_S)]), ("d", [(0, 0)])]
        bow, boff = P.bead_layer(st, 15, P.PAL["lilac"], shadow=0.40)
        _K["w"] = dict(ws=ws, xs=xs, span=span, hoop=hoop, hoff=hoff, ang=ang, bow=bow, boff=boff, pbox=(bcx - (bb[2] - bb[0]) / 2, W_GROUND - (ay - bb[1]), bcx + (bb[2] - bb[0]) / 2, W_GROUND), top=(bcx - 0.06 * W_S, W_GROUND - (ay - bb[1]) + 0.20 * W_S))
    return _K["w"]
def shot_w(t, final=False):
    k = w_kit(); pb = k["pbox"]; avoid = [(k["span"][0], 60, k["span"][1], 330), (pb[0] - 190, pb[1] - 150, pb[2] + 190, pb[3] + 40)]; c = bg("W", avoid, seed=35, n=8); bx = []
    for s, x, key in zip(k["ws"], k["xs"], ("wrapped", "it", "up")): bx.append(s.draw(c, x, 250, p=1 if final else C.prog(t, W_ON[key], 0.22), anchor="base"))
    p = 1.0 if final else C.prog(t, W_ON["wrapped"], 0.40); fade = 1.0 if final else 1 - C.prog(t, W_ON["up"] + 0.30, 0.25)
    def hoop_part(front):
        if p <= 0 or fade <= 0: return
        a = np.asarray(k["hoop"], np.float32).copy(); ang = k["ang"]; fr = (ang + math.pi) / (2 * math.pi)             # the ribbon runs once round, starting at the back left
        a[..., 3] *= ((fr <= p) & ((ang > 0) == front)) * fade; im = Image.fromarray(a.astype(np.uint8), "RGBA"); c.paste(im, k["hoff"], im)
    hoop_part(False)
    v = t - T_W; sc = 1.0 if final else C.pop(v + 0.02, 15, 18); lift, sq = (0.0, 1.0) if final else hopsq(t, W_ON["up"] - 0.26, 40, 0.26)
    im, (ax, ay), bb = PC.parcel(1, W_S)
    if abs(sc - 1) > 0.004: im = im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.BILINEAR)
    c.paste(im, (int(W_CX - (bb[0] + bb[2]) / 2 * sc), int(W_GROUND - ay * sc - lift)), im); bx.append(pb)
    hoop_part(True)
    if final or t >= W_ON["up"]:                              # the bow pops on "up"
        kb = 1.0 if final else C.pop(t - W_ON["up"], 14, 19); bow = k["bow"]
        if abs(kb - 1) > 0.004: bow = bow.resize((max(2, int(bow.width * kb)), max(2, int(bow.height * kb))), Image.BILINEAR)
        tx, ty = k["top"]; ox, oy = k["boff"]; c.paste(bow, (int(tx + ox * kb), int(ty + oy * kb - lift)), bow)
    return (c, bx) if final else C.cam(c, t, T_W, hits=[T_W, W_ON["wrapped"], W_ON["up"]], kick=0.014)

# ------------------------------------------------------------------ P: and acted shocked (the cast plate is the picture)
P_CX, P_YS = 495, (700, 880)                                  # real plate: centre line and the two baselines (sofa back, plate px)
P_AREA = (120, 60, 1800, 380)                                 # where the two words go on the grey card; on the real plate use MANIFEST.md's clear area
def p_kit(real):
    key = ("p", real)
    if key not in _K:
        ws = [C.word("acted", 104, seed=61, on_light=False, colors=("white", "red", "lilac", "green", "white")), C.word("shocked!", 104, seed=63, on_light=False, colors=("red", "white", "green", "lilac", "white", "red", "green", "white"))]
        xs, span = row_x([s.w for s in ws], (P_AREA[0] + P_AREA[2]) / 2, 80); asc = max(s.base - s.ink[1] for s in ws); desc = max(s.ink[3] - s.base for s in ws)
        _K[key] = dict(ws=ws, xs=xs, span=span, y=(P_AREA[1] + P_AREA[3]) / 2 + (asc - desc) / 2)
        if real:   # film3 15:20: on the real plate the one line ran across her face; two lines on the white sofa at the left, clear of her hands and bow (x >= 1049)
            ws = [C.word("acted", 84, seed=61, on_light=True, colors=("red", "green", "lilac", "blue", "orange")), C.word("shocked!", 84, seed=63, on_light=True, colors=("red", "blue", "green", "lilac", "orange", "red", "green", "blue"))]
            _K[key] = dict(ws=ws, xs=[P_CX, P_CX], ys=P_YS, span=max(w.w for w in ws), y=P_YS[0])
    return _K[key]
def shot_p(t, final=False):
    img, real = C.plate_or_card(PLATE, note=PLATE_NOTE); k = p_kit(real)
    c = img if final else C.drift(img, C.prog(t, T_P, T_END - T_P), 1.0, 1.03, 0.5, 0.42)
    bx = [s.draw(c, x, y, p=1 if final else C.prog(t, on, 0.26), anchor="base") for s, x, y, on in zip(k["ws"], k["xs"], k.get("ys", (k["y"], k["y"])), (P_ON["acted"], P_ON["shocked"]))]
    return (c, bx) if final else c

# ------------------------------------------------------------------ the scene
def inner(t):
    if t < T_B: return shot_a(t)
    if t < T_U: return shot_b(t)
    if t < T_TAG: return shot_u(t)
    if t < T_R: return shot_tag(t)
    if t < T_W: return shot_r(t)
    if t < T_P: return shot_w(t)
    return shot_p(t)
def render(t):
    if t < T_IN:
        if "in" not in _K: _K["in"] = inner(T_IN)
        return C.enter(t, T0, 12, _K["in"])
    return inner(t)

def checks():
    P.CHECKS.clear()
    def note(s): P.CHECKS.append(s); print(s, flush=True)
    c, bx = shot_a(0, True); C.check("A: 'all i got' + the two presents as one line on the frame axis", box_of(bx[:3] + bx[5:]), F); C.check("A: 'for christmas' on the frame axis", box_of(bx[3:5]), F)
    ak = a_kit(); bases = [round(b[1] + (ak["w"][key].base - ak["w"][key].ink[1])) for b, key in zip(bx[:3], ("all", "i", "got"))]
    note(f"{'PASS' if max(bases) - min(bases) <= 1 and abs(bx[5][3] - ak['y1']) <= 2 and abs(bx[6][3] - ak['y1']) <= 2 else 'FAIL'}  A: all, i, got share one baseline (y {bases}) and both presents stand on it (ground y {bx[5][3]:.0f}, {bx[6][3]:.0f})")
    c, bx = shot_b(0, True); C.check("B: 'is another' on the frame axis", box_of(bx[:2]), F); C.check("B: present, 'claude', present as one line on the frame axis", box_of([bx[2], bx[4], bx[5]]), F); C.check("B: 'subscription!' on the frame axis", bx[3], F)
    c, bx = shot_u(0, True); C.check("U: first ULTRA! on the frame axis", bx[0], F); C.check("U: second ULTRA! on the frame axis", bx[1], F); C.check("U: the two ULTRA! as one block in the frame", box_of(bx[:2]), F, "xy", 3.0)
    k = tag_kit(); TG.make(checks=True, label="TAG")
    a = np.asarray(tag_frame(T_TAG_DONE - 0.001).convert("RGB"), np.int32); b = np.asarray(k["final"].convert("RGB"), np.int32); d = np.abs(a - b); bad = int((d.max(-1) > 24).sum())
    note(f"{'PASS' if bad < 400 else 'FAIL'}  TAG: the animated build ends on tag.py's own frame (pixels differing by more than 24/255 just before the hand-over: {bad} of {a.shape[0] * a.shape[1]})")
    note(f"{'PASS' if T_R - T_TAG_DONE >= 1.2 else 'FAIL'}  TAG: handwriting Caveat {k['fs']} px, written {HAND[0][1]}-{T_TAG_DONE}; on screen {T_R - T_TAG:.2f} s ({T_TAG}-{T_R}), complete for the last {T_R - T_TAG_DONE:.2f} s; slow push 0.85%/s")
    c, bx = shot_r(0, True); C.check("R: chenille 'ALL I GOT' on the frame axis", box_of(bx[:3]), F); C.check("R: chenille 'FOR CHRISTMAS' on the frame axis", box_of(bx[3:5]), F); C.check("R: 'is another claude account!' + the two presents on the frame axis", box_of(bx[5:]), F, tol=2.5)
    for nm, fn, a_, b_, zf in (("A", shot_a, T_IN, T_B, lambda t: cam_z(t, T_IN, A_HITS)), ("B", shot_b, T_B, T_U, lambda t: cam_z(t, T_B, B_ON)), ("ULTRA! ULTRA!", shot_u, T_U, T_TAG, lambda t: cam_z(t, T_U, U_ON, kick=U_KICK)), ("R (chenille reprise)", shot_r, T_R, T_W, lambda t: cam_z(t, T_R, R_HITS, kick=R_KICK))):
        m, tm = edge_margin(fn, a_, b_, zf); note(f"{'PASS' if m >= 70 else 'FAIL'}  {nm}: at least {m:.0f} px to every frame edge on every frame, pops and camera pulses included (tightest at {tm:.2f} s)")
    note(f"INFO  ULTRA! ULTRA!: the second one is up from {U_ON[1]} to the bar-line cut at {T_TAG} ({T_TAG - U_ON[1]:.2f} s)")
    note(f"INFO  R: chenille heights {r_kit()['sizes'][0]} and {r_kit()['sizes'][1]} px, piped x-height {r_kit()['sizes'][2]} px; rows span {[int(v) for v in r_kit()['sp1']]}, {[int(v) for v in r_kit()['sp2']]}, {[int(v) for v in r_kit()['sp3']]}")
    c, bx = shot_w(0, True); C.check("W: 'wrapped it up!' on the frame axis", box_of(bx[:3]), F); C.check("W: the present on the frame axis", bx[3], F)
    c, bx = shot_p(0, True); C.check("P: 'acted shocked!' centred on its line, on the sofa left of her (her hands and bow start at x 1049)", box_of(bx), (P_CX - 420, box_of(bx)[1], P_CX + 420, box_of(bx)[3]) if C.plate(PLATE) is not None else P_AREA, "x" if C.plate(PLATE) is not None else "xy", 8.0); note(f"{'PASS' if box_of(bx)[2] < 1049 - 60 else 'FAIL'}  P: the lettering ends at x {box_of(bx)[2]:.0f}, clear of her (1049)")
    note(f"INFO  P: cast plate '{PLATE}': {'REAL plate' if C.plate(PLATE) is not None else 'GREY CARD (plate not landed)'}")
    C.save_checks(SID)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
