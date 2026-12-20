"""Scene 8, window 8, verse 2 (114.16 - 144.24 s): her X profile and the new titles, "it's official", "Google it!" (the real
capture), twelve framed months, the tree trimmed to a twig, the card from me to me. Ivory ground, B lettering.
  JJ_J=5 python render.py scene s08_official        python scenes/s08_official.py checks
Word onsets below are measured on build/vocals16.wav (the aligner runs about 0.1 s late here, and is wrong for "VP of ... Year")."""
import os, sys, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core as C, pipe as P, parcel as PC, official as O

SID = "s08_official"; T0 = 114.16; T_IN = 114.56; T_END = 144.24
U = 1.27                                   # footage px -> frame px: titles 38.6 * 1.27 = 49 px type (1/22)
O.CARD_W = 812                             # the card's own width in footage px (text ends at 767; the first film's card had 83 px more blank on the right)
TITLES = O.TITLES
# measured vocal onsets (s)
WORDS = [[("Principal", 114.68), (" Slopcore", 115.57), (" Architect", 116.44)],
         [("Head", 120.75), (" of", 120.95), (" Tinsel", 121.30)],          # measured on the stem: sung 120.75-122.0, under the Google capture; the title is on the card when we come back (121.65)
         [("Chief", 122.33), (" of", 122.75), (" Cheer", 123.02)],
         [("VP", 124.30), (" of", 125.00), (" “Ships", 126.12), (" Before", 126.40), (" New", 126.80), (" Year”", 127.42)],
         [("Chief", 130.90), (" Elf", 131.16), (" Officer", 131.64)]]
T_ITS, T_OFFICIAL = 117.21, 117.43
T_GOOGLE, T_OVERVIEW, T_IT = 118.87, 119.49, 119.70          # "Google" (cut), the bar line (results land), "it!"
T_BACK = 121.65                                             # back on the profile on the beat: the Overview has been up 2.16 s (119.49-121.65)
SWEEPS = [(1, 128.48), (2, 128.89), (3, 129.34)]            # the vocal gap: the highlighter goes over the new titles on the beats
T_ROW5 = 129.75                                             # bar line: the fifth row opens and waits
T_TEAM = [("team", 132.30), ("of", 132.65), ("one", 133.27)]
T_MONTHS = 134.03; T_AGAIN = 136.54
MONTH_HITS = [134.03, 134.24, 134.44, 134.66, 134.88, 135.10, 135.32, 135.53, 135.74, 135.95, 136.16]   # eighth notes: JAN..NOV; DEC drops on "again"
T_EMP = [("employee", 134.03), ("of", 134.66), ("the", 134.90), ("month", 135.10)]
T_TREE = 137.88; T_TWELVE = 138.00; SNIPS = [138.74 + k * 0.1055 for k in range(12)]; T_TWIG = 139.96
T_CARD = 140.85; T_WRITE = 141.04; T_SIGN = [("from:", 142.10), ("me", 142.54), ("to:", 143.08), ("me", 143.62)]
SHOTS = [("enter window 8", T0, T_IN), ("profile: Principal Slopcore Architect / it's official", T_IN, T_GOOGLE), ("Google it!", T_GOOGLE, T_BACK),
         ("profile: the titles type in", T_BACK, T_MONTHS), ("employee of the month, twelve times", T_MONTHS, T_TREE),
         ("the tree, trimmed to a twig", T_TREE, T_CARD), ("the card from me to me", T_CARD, T_END)]
_K = {}
SHADOW = (70, 46, 22)

# ------------------------------------------------------------------ helpers (this module's own)
def place(canvas, layer, x, y, shadow=0.24, blur=26, off=(0, 20)):
    """paste an RGBA layer on the RGB canvas with a soft shadow under it (shadow computed at 1/4 size: cheap per frame)."""
    x, y = int(round(x)), int(round(y))
    if shadow:
        a = np.asarray(layer.split()[3]); m = int(blur * 2.5 / 4) * 4 + 8; q = 4
        big = np.zeros((a.shape[0] + 2 * m, a.shape[1] + 2 * m), np.uint8); big[m:-m, m:-m] = a
        sm = cv2.GaussianBlur(cv2.resize(big, (big.shape[1] // q, big.shape[0] // q), interpolation=cv2.INTER_AREA), (0, 0), blur / q)
        sh = cv2.resize(sm, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR); sh = (sh.astype(np.float32) * shadow).astype(np.uint8)
        s = Image.new("RGBA", (big.shape[1], big.shape[0]), SHADOW + (0,)); s.putalpha(Image.fromarray(sh)); canvas.paste(s, (x - m + off[0], y - m + off[1]), s)
    canvas.paste(layer, (x, y), layer); return (x, y, x + layer.width, y + layer.height)
def scaled(im, k): return im if abs(k - 1) < 0.004 else im.resize((max(2, int(round(im.width * k))), max(2, int(round(im.height * k)))), Image.BILINEAR)
def base():
    if "base" not in _K:
        g = C.ground("ivory", seed=4); prof = P.sugar_snow(g, y=1042, seed=6, amp=7); _K["base"] = (g, prof)
    return _K["base"][0].copy(), _K["base"][1]
def static_bg(key, avoid, n=9, seed=5, present_x=1840, region=None):
    """the shot's still background: ivory, sugar snow, the small red present hidden on the snow, coloured flakes off everything in avoid."""
    if key not in _K:
        g, prof = base(); pb = PC.tiny_present(g, present_x, int(prof[present_x]) + 7, S=40)
        C.static_flakes(g, list(avoid) + [pb], n=n, seed=seed, region=region or (50, 40, C.W - 50, 990)); _K[key] = (g, pb)
    return _K[key][0].copy()
def fall(canvas, t, n=8, seed=0, colors=("red", "green", "blue", "lilac"), sizes=(18, 32), avoid=(), fade=70):
    """coloured asterisk flakes drifting down BEHIND whatever is drawn after them; near a box in avoid (lettering) a flake fades out
    smoothly instead of popping (core.flakefall drops it from one frame to the next)."""
    w, h = canvas.size
    for i in range(n):
        r_ = random.Random(seed * 613 + i); sz = r_.uniform(*sizes); x0 = r_.uniform(40, w - 40); y0 = r_.uniform(0, h + 160); sp = r_.uniform(34, 70); ph = r_.uniform(0, 6.28)
        y = (y0 + sp * t) % (h + 160) - 80; x = x0 + 18 * math.sin(t * 0.6 + ph); a = 1.0
        for b in avoid:
            dx = max(b[0] - (x + sz), (x - sz) - b[2], 0); dy = max(b[1] - (y + sz), (y - sz) - b[3], 0); a = min(a, math.hypot(dx, dy) / fade)
        a = min(a, C.clamp((1040 - y) / 60))                                   # and melts into the sugar snow at the bottom
        if a <= 0.02: continue
        fl = C.flake_sprite(round(sz), P.PAL[colors[i % len(colors)]], seed=i).rotate((t * r_.uniform(8, 20) + ph * 57) % 360, resample=Image.BICUBIC)
        if a < 1: arr = np.asarray(fl, np.float32).copy(); arr[..., 3] *= a; fl = Image.fromarray(arr.astype(np.uint8), "RGBA")
        canvas.paste(fl, (int(x - fl.width / 2), int(y - fl.height / 2)), fl)
def hand_c(canvas, cx, cy, s, size, fill=C.INK): return C.text_c(ImageDraw.Draw(canvas), cx, cy, s, C.hand(size), fill)

# ------------------------------------------------------------------ the profile card, in pieces (so typing and growing cost nothing per frame)
def pieces():
    if "pc" not in _K:
        lay, info = O.profile_card(n_titles=5, u=U, hl_first=False); L = lay.resize((lay.width // 2, lay.height // 2), Image.LANCZOS)   # final: row 0 gets the same whole-title highlighter as rows 1-3 (card_state)
        c = [v / 2 for v in info["card"]]; cx0, cy0 = int(round(c[0])), int(round(c[1])); cw = int(round(c[2] - c[0]))
        yy = lambda units: cy0 + int(round(units * U)); ys = [yy(334.5)] + [yy(O.ROW0 + (i + 0.5) * O.PITCH) for i in range(5)]
        head = L.crop((0, 0, L.width, ys[0])); rows = [L.crop((cx0, ys[i], cx0 + cw, ys[i + 1])).convert("RGB") for i in range(5)]
        tail = L.crop((cx0, ys[5], cx0 + cw, yy(748))).convert("RGB")                 # bio line + location row (23 footage px of bottom padding trimmed)
        tb = L.crop((cx0, ys[5], cx0 + cw, yy(708))).convert("RGB"); ImageDraw.Draw(tb).rectangle((0, yy(674) - ys[5], cw, tb.height), fill=(255, 255, 255))      # bio line only (shot D: the card is framed above its location row)
        f1 = O.font(O.F_BOLD, O.TFS * U); hb = [v / 2 for v in info["hat"]]; av = [v / 2 for v in info["avatar"]]
        _K["pc"] = dict(L=L, head=head, rows=rows, tail=tail, tail_bio=tb, cx0=cx0, cy0=cy0, cw=cw, hh=ys[0] - cy0, rh=[ys[i + 1] - ys[i] for i in range(5)], f1=f1, hat=hb, av=av, hat_top=cy0 - hb[1])
    return _K["pc"]
def chars_typed(i, t):
    n = 0; ws = WORDS[i]
    for j, (w, on) in enumerate(ws):
        nxt = ws[j + 1][1] if j + 1 < len(ws) else on + 0.6; n += int(round(len(w) * C.prog(t, on, min(0.30, 0.8 * (nxt - on)))))
    return n
def card_layer(nf, typed, hl=(), tail="tail"):
    """the profile card as an RGBA layer. nf: how many title rows are open (float while one slides open); typed[i]: characters of title i
    shown (None = all); hl: [(row, 0..1)] the highlighter swept over a whole title. -> layer, (cx0, cy0) of the card inside it, card height."""
    pc = pieces(); cx0, cy0, cw = pc["cx0"], pc["cy0"], pc["cw"]; n_open = int(math.ceil(nf - 1e-6)); y = pc["hh"]; x_t = 99 * U
    rows_px = sum(pc["rh"][:int(nf)]) + (nf - int(nf)) * (pc["rh"][int(nf)] if int(nf) < 5 else 0); hc = int(round(pc["hh"] + rows_px + pc[tail].height))
    img = Image.new("RGB", (pc["L"].width, cy0 + hc + 4), (255, 255, 255))
    for i in range(n_open):
        strip = pc["rows"][i]; s = TITLES[i]; nch = len(s) if typed[i] is None else typed[i]
        for (r, u_) in hl:
            if r == i and u_ > 0:
                a = np.asarray(strip, np.float32).copy(); x0 = int(x_t - 6); x1 = int(x_t + pc["f1"].getlength(s) * u_ + 6); y0, y1 = int(strip.height * 0.12), int(strip.height * 0.90)
                a[y0:y1, x0:x1] *= np.array(O.HILITE, np.float32) / 255; strip = Image.fromarray(a.astype(np.uint8))
        if nch < len(s):
            wx = 0 if nch <= 0 else int(x_t + pc["f1"].getlength(s[:nch]) + 2); part = Image.new("RGB", strip.size, (255, 255, 255))
            if wx > 0: part.paste(strip.crop((0, 0, wx, strip.height)), (0, 0))
            strip = part
        img.paste(strip, (cx0, cy0 + y)); y += pc["rh"][i]
    img.paste(pc[tail], (cx0, cy0 + int(round(pc["hh"] + rows_px))))
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((cx0, cy0, cx0 + cw - 1, cy0 + hc - 1), radius=30, fill=255)
    hd = pc["head"]; img.paste(hd, (0, 0), hd); ha = Image.new("L", img.size, 0); ha.paste(hd.split()[3], (0, 0))
    a = np.maximum(np.asarray(m), np.asarray(ha)); a[cy0 + 34:, :] = np.asarray(m)[cy0 + 34:, :]         # below the top corners only the card's own shape counts
    out = img.convert("RGBA"); out.putalpha(Image.fromarray(a)); return out, (cx0, cy0), hc
def card_state(t):
    """rows open, characters typed and highlighter sweeps at time t."""
    opens = [WORDS[0][0][1] - 0.10, WORDS[1][0][1] - 0.08, WORDS[2][0][1] - 0.08, WORDS[3][0][1] - 0.08, T_ROW5]
    nf = sum(C.ease(C.prog(t, o, 0.16)) for o in opens); typed = [chars_typed(i, t) for i in range(5)]
    typed = [None if typed[i] >= len(TITLES[i]) else typed[i] for i in range(5)]
    hl = [(0, 1.0)] + [(r, C.ease_out(C.prog(t, ts, 0.22), 2)) for r, ts in SWEEPS if t >= ts]
    return nf, typed, hl

# ------------------------------------------------------------------ shot B: the profile, "it's official"
B_PX = 44
def b_layout():
    if "bl" not in _K:
        pc = pieces(); col = (B_PX + pc["cw"] + 34, 70, C.W - 46, 1000)
        off, xh = C.fit_word("official", (col[2] - col[0]) * 0.88, 112, seed=5, colors=["green", "red", "lilac", "blue", "orange", "green", "red", "blue"])
        its = C.word("it's", xh, seed=11, colors=["red", "blue", "lilac", "green"]); gap = int(xh * 0.30); tot = its.h + gap + off.h
        cx = (col[0] + col[2]) / 2; top = (col[1] + col[3]) / 2 - tot / 2
        _K["bl"] = dict(col=col, its=its, off=off, xh=xh, cx=cx, y1=top + its.h / 2, y2=top + its.h + gap + off.h / 2,
                        b1=(cx - its.w / 2, top, cx + its.w / 2, top + its.h), b2=(cx - off.w / 2, top + its.h + gap, cx + off.w / 2, top + tot))
    return _K["bl"]
def b_card_y(hc):                      # the card (with the hat above it) sits centred between the top of the frame and the snow
    pc = pieces(); return int((1020 - (hc + pc["hat_top"])) / 2 + pc["hat_top"] + 6)
def shot_b(t, cam=True):
    pc = pieces(); bl = b_layout(); nf, typed, hl = card_state(t); nf = min(nf, 1.0); lay, (cx0, cy0), hc = card_layer(nf, typed, hl)
    full_h = pc["hh"] + pc["rh"][0] + pc["tail"].height; py = b_card_y(full_h)
    card_box = (B_PX, py - pc["hat_top"], B_PX + pc["cw"], py + full_h)
    c = static_bg("B", [card_box, bl["b1"], bl["b2"]], n=10, seed=21)
    fall(c, t, n=9, seed=8, avoid=[bl["b1"], bl["b2"]])
    place(c, lay, B_PX - cx0, py - cy0)
    bl["its"].draw(c, bl["cx"], bl["y1"], p=C.prog(t, T_ITS, 0.20)); bl["off"].draw(c, bl["cx"], bl["y2"], p=C.prog(t, T_OFFICIAL, 0.55))
    if not cam: return c
    return C.cam(c, t, T_IN, hits=[w[1] for w in WORDS[0]] + [T_ITS, T_OFFICIAL + 0.5], push=0.004, sway=0.18, kick=0.009)

# ------------------------------------------------------------------ shot C: "Google it!" (the real search bar and the real AI Overview, only cropped and scaled)
G_CARD = (30, 18, 1960, 1024); G_BAND = (222, 40, 1568, 258); G_BS = 1.41; G_SCALE = 1.47       # the page bleeds off the frame's right edge on purpose (the capture's bar has no right end)
def c_assets():
    if "ca" not in _K:
        sb = Image.open(os.path.join(C.ROOT, "refs", "google", "search_bar_light_2x.png")).convert("RGB"); a = np.asarray(sb).astype(np.int32)
        ink = (a[78:122, 300:780].min(-1) < 150).any(0); xs = np.where(ink)[0]; x_first, x_last = 300 + xs.min(), 300 + xs.max() + 1
        runs = []; on = False
        for x in range(x_first, x_last + 1):
            v = x < x_last and ink[x - 300]
            if v and not on: s = x; on = True
            if not v and on: runs.append((s, x)); on = False
        fill = tuple(int(v) for v in a[98, x_last + 40])                       # the bar's own white, right of the query
        band = sb.crop(G_BAND); bw, bh = int(round(band.width * G_BS)), int(round(band.height * G_BS))
        ov = Image.open(os.path.join(C.ROOT, "refs", "google", O.G_FILE)).convert("RGB").crop(O.G_CROP)       # the 13:22 capture: names her in its first sentence
        ov = ov.resize((int(round(ov.width * G_SCALE)), int(round(ov.height * G_SCALE))), Image.LANCZOS)
        q_x = G_CARD[0] + (runs[0][0] - G_BAND[0]) * G_BS; ov_x = int(round(q_x - (32 - O.G_CROP[0]) * G_SCALE)); ov_y = G_CARD[1] + 10 + bh + 4
        nb = tuple(ov_x + (v - O.G_CROP[0]) * G_SCALE if i % 2 == 0 else ov_y + (v - O.G_CROP[1]) * G_SCALE for i, v in enumerate(O.G_NAMING))
        ay = (nb[1] + nb[3]) / 2; x1 = ov_x - 4; x0 = G_CARD[0] + 22                               # the arrow: in the page's blank left margin, hooking up to the line with her name
        arrow, aoff = P.bead_layer([("s", [(x0 + 14, ay + 176), (x0 + 6, ay + 84), (x0 + 30, ay + 18), (x1 - 8, ay)]), ("p", [(x1 - 42, ay - 28), (x1 - 6, ay), (x1 - 46, ay + 24)])], 9, C.RED, shadow=0.3)
        abox = (x0, ay - 36, x1, ay + 186)
        _K["ca"] = dict(sb=sb, runs=runs, fill=fill, bw=bw, bh=bh, ov=ov, ov_x=ov_x, ov_y=ov_y, nb=nb, arrow=arrow, aoff=aoff, abox=abox, q_last=x_last)
    return _K["ca"]
def shot_c(t, cam=True):
    ca = c_assets(); c = static_bg("C", [G_CARD], n=0, present_x=1846)
    card = Image.new("RGBA", (G_CARD[2] - G_CARD[0], G_CARD[3] - G_CARD[1]), (255, 255, 255, 255))
    # the search bar: the query typed letter by letter (the untyped part covered with the bar's own white)
    nrun = int(len(ca["runs"]) * C.prog(t, T_GOOGLE + 0.04, 0.46) + 1e-6); sb = ca["sb"]
    if nrun < len(ca["runs"]):
        sb = sb.copy(); x_from = ca["runs"][nrun][0] - 1 if nrun > 0 else ca["runs"][0][0] - 2; ImageDraw.Draw(sb).rectangle((x_from, 72, ca["q_last"] + 4, 126), fill=ca["fill"])
    band = sb.crop(G_BAND).resize((ca["bw"], ca["bh"]), Image.LANCZOS); card.paste(band, (0, 10))
    m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=30, fill=255); card.putalpha(m)
    place(c, card, G_CARD[0], G_CARD[1], shadow=0.20)
    u = C.prog(t, T_OVERVIEW, 0.14)
    if u > 0:
        ov = ca["ov"]; dy = int((1 - C.ease_out(u)) * 26)
        if u < 1: c.paste(Image.blend(Image.new("RGB", ov.size, (255, 255, 255)), ov, u), (ca["ov_x"], ca["ov_y"] + dy))
        else: c.paste(ov, (ca["ov_x"], ca["ov_y"]))
    ua = t - T_IT
    if ua > 0:
        k = C.pop(ua, 14, 16); ar = scaled(ca["arrow"], k); ab = ca["abox"]; cxa, cya = (ab[0] + ab[2]) / 2, (ab[1] + ab[3]) / 2
        ox, oy = ca["aoff"]; c.paste(ar, (int(cxa + (ox - cxa) * k), int(cya + (oy - cya) * k)), ar)
    if not cam: return c
    nb = ca["nb"]; return C.cam(c, t, T_IT if t >= T_IT else t, hits=[T_OVERVIEW, T_IT], push=0.009, sway=0.0, base=1.0, kick=0.005, cx=900, cy=(nb[1] + nb[3]) / 2 - 240)

# ------------------------------------------------------------------ shot D: the titles type in, one per line
def d_layout():
    if "dl" not in _K:
        pc = pieces(); px = int((C.W - pc["cw"]) / 2); gl = (40, 60, px - 30, 1000); gr = (px + pc["cw"] + 30, 60, C.W - 40, 1000)
        nums = [C.word(str(k), 150, seed=60 + k, colors=[["red"], ["green"], ["blue"], ["orange"], ["red"]][k - 1]) for k in range(1, 6)]
        team = [C.word(w, 62, seed=71 + j * 3) for j, (w, _) in enumerate(T_TEAM)]; gap = 26; tot = sum(s.h for s in team) + gap * 2; top = 540 - tot / 2; ty = []
        for s in team: ty.append(top + s.h / 2); top += s.h + gap
        lab = [C.word("title", 54, seed=65), C.word("titles", 54, seed=66)]
        _K["dl"] = dict(px=px, gl=gl, gr=gr, nums=nums, team=team, ty=ty, lab=lab, ncx=(gl[0] + gl[2]) / 2, tcx=(gr[0] + gr[2]) / 2, ncy=540)
    return _K["dl"]
def shot_d(t, cam=True):
    pc = pieces(); dl = d_layout(); nf, typed, hl = card_state(t); nf = max(1.0, nf); typed[0] = None
    lay, (cx0, cy0), hc = card_layer(nf, typed, hl, tail="tail_bio"); sD = 1.0
    tot = hc + pc["hat_top"]; py = (C.H - tot) / 2 + pc["hat_top"]; pxc = (C.W - pc["cw"]) / 2
    card_box = (dl["px"], 30, dl["px"] + pc["cw"], 1050)
    nb = (dl["ncx"] - 130, dl["ncy"] - 190, dl["ncx"] + 130, dl["ncy"] + 190); tb = (dl["gr"][0], 330, dl["gr"][2], 750)
    c = static_bg("D", [card_box, nb, tb], n=10, seed=33, present_x=1836)
    fall(c, t, n=9, seed=4, avoid=[nb, tb])
    place(c, lay, pxc - cx0 * sD, py - cy0 * sD)
    # left gutter: the count of titles (the numeral pops on each new title)
    k = 1 + sum(1 for i in range(1, 5) if t >= WORDS[i][0][1]); on = max(T_BACK, WORDS[k - 1][0][1])
    dl["nums"][k - 1].draw(c, dl["ncx"], dl["ncy"], scale=C.pop(t - on, 13, 17))
    la = 1 - C.prog(t, T_TEAM[0][1] - 0.30, 0.22)                 # "titles" makes room for "team of one"
    if la > 0.02: dl["lab"][0 if k == 1 else 1].draw(c, dl["tcx"], dl["ncy"], alpha=la)
    # right gutter: "team of one", piped on the words
    for s, y, (_, on_) in zip(dl["team"], dl["ty"], T_TEAM): s.draw(c, dl["tcx"], y, p=C.prog(t, on_, 0.26))
    if not cam: return c
    hits = [w[0][1] for w in WORDS[1:]] + [ts for _, ts in SWEEPS] + [T_ROW5] + [o for _, o in T_TEAM]
    return C.cam(c, t, T_BACK, hits=hits, push=0.0006, sway=0.08, base=1.0, kick=0.004)

# ------------------------------------------------------------------ shot E: employee of the month, twelve times
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
FW, FH, PW, PH_ = 236, 262, 206, 80; E_COLS = 6; E_X0, E_DX = 190, 308; E_Y = [238, 626]; M_PX = 70         # JetBrains Mono Bold 70: capitals 51 px
def e_assets():
    if "ea" not in _K:
        pc = pieces(); L = pc["L"]; av, hb = pc["av"], pc["hat"]
        x0, x1 = min(av[0], hb[0]) - 14, max(av[2], hb[2]) + 14; y0, y1 = hb[1] - 10, av[3] + 12
        w = x1 - x0; h = y1 - y0; asp = (FW - 44) / (FH - 44)
        if w / h < asp: d_ = (h * asp - w) / 2; x0 -= d_; x1 += d_
        else: d_ = (w / asp - h) / 2; y0 -= d_; y1 += d_
        crop = L.crop((int(x0), int(y0), int(x1), int(y1))); ph = Image.new("RGB", crop.size, (255, 255, 255)); ph.paste(crop, (0, 0), crop); ph = ph.resize((FW - 44, FH - 44), Image.LANCZOS)
        # r2 (her f4094 note: only December gets the Santa hat): JAN..NOV are the plain photo, the same avatar framed a little closer (no hat to make room for)
        lay0, _ = O.profile_card(n_titles=5, u=U, hl_first=False, hat_on=False); L0 = lay0.resize((lay0.width // 2, lay0.height // 2), Image.LANCZOS)
        aw, ah = av[2] - av[0], av[3] - av[1]; pcx, pcy = (av[0] + av[2]) / 2, (av[1] + av[3]) / 2; ph_h = ah * 1.16; ph_w = ph_h * asp
        crop0 = L0.crop((int(pcx - ph_w / 2), int(pcy - ph_h / 2), int(pcx + ph_w / 2), int(pcy + ph_h / 2))); ph0 = Image.new("RGB", crop0.size, (255, 255, 255)); ph0.paste(crop0, (0, 0), crop0); ph0 = ph0.resize((FW - 44, FH - 44), Image.LANCZOS)
        frames = []; plates = []; cols = [(196, 150, 70), C.RED, C.GREEN, C.LILAC, C.BLUE, C.ORANGE]
        for i, mname in enumerate(MONTHS):
            col = cols[i % len(cols)]; fr = Image.new("RGBA", (FW, FH), col + (255,)); d = ImageDraw.Draw(fr); lt = tuple(min(255, int(v * 1.22 + 14)) for v in col); dk = tuple(int(v * 0.70) for v in col)
            d.rectangle((0, 0, FW - 1, FH - 1), outline=dk + (255,), width=3); d.line([(3, FH - 4), (3, 3), (FW - 4, 3)], fill=lt + (255,), width=3)
            d.rectangle((16, 16, FW - 17, FH - 17), outline=dk + (255,), width=3); d.line([(19, FH - 20), (FW - 20, FH - 20), (FW - 20, 19)], fill=lt + (255,), width=2)
            fr.paste(ph if mname == "DEC" else ph0, (22, 22)); d.rectangle((22, 22, FW - 23, FH - 23), outline=(206, 198, 186, 255), width=1)
            m = Image.new("L", (FW, FH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, FW - 1, FH - 1), radius=5, fill=255); fr.putalpha(m); frames.append(fr)
            pl = Image.new("RGBA", (PW, PH_), (0, 0, 0, 0)); d = ImageDraw.Draw(pl); d.rounded_rectangle((0, 0, PW - 1, PH_ - 1), radius=9, fill=(206, 164, 84, 255), outline=(150, 112, 48, 255), width=2)
            d.line([(7, 5), (PW - 8, 5)], fill=(240, 212, 150, 255), width=2); bb = C.text_c(d, PW / 2, PH_ / 2, mname, C.mono(M_PX, True), (82, 54, 18, 255))
            for sx in (13, PW - 14): d.ellipse((sx - 4, PH_ / 2 - 4, sx + 4, PH_ / 2 + 4), fill=(150, 112, 48, 255))
            plates.append((pl, bb))
        ew = [C.word(w, 66, seed=80 + j * 3) for j, (w, _) in enumerate(T_EMP)]; pos, span = C.line_of(ew, 960, 172, 40)
        _K["ea"] = dict(frames=frames, plates=plates, ew=ew, epos=pos, espan=span)
    return _K["ea"]
def e_cell(i): return (E_X0 + (i % E_COLS) * E_DX, E_Y[i // E_COLS])        # centre x, top y of frame i
def shot_e(t, cam=True):
    ea = e_assets(); boxes = [(e_cell(i)[0] - FW / 2, e_cell(i)[1], e_cell(i)[0] + FW / 2, e_cell(i)[1] + FH + 14 + PH_) for i in range(12)]
    c = static_bg("E", boxes + [(ea["espan"][0], 40, ea["espan"][1], 232)], n=7, seed=47, present_x=1850)
    fall(c, t, n=9, seed=27, avoid=[(ea["espan"][0], 40, ea["espan"][1], 232)])
    for s, (x, y), (_, on) in zip(ea["ew"], ea["epos"], T_EMP): s.draw(c, x, y, p=C.prog(t, on, 0.30), anchor="base")
    for i in range(12):
        on = MONTH_HITS[i] if i < 11 else T_AGAIN; u = t - on
        if u < 0: continue
        cx, y0 = e_cell(i); fr = ea["frames"][i]; pl, _ = ea["plates"][i]
        if i < 11:
            k = C.pop(u, 16, 18); f2 = scaled(fr, k); place(c, f2, cx - f2.width / 2, y0 + FH / 2 - f2.height / 2, shadow=0.26, blur=14, off=(0, 10))
            if u > 0.06: c.paste(pl, (int(cx - PW / 2), y0 + FH + 14), pl)
        else:                                               # DEC slides in from the right on "again" (it never crosses another frame) and settles
            t_in = 0.20
            if u < t_in: dx = 640 * (1 - u / t_in) ** 2; rot = -7 * (1 - u / t_in)
            else: v = u - t_in; dx = -20 * math.exp(-v * 9) * math.sin(v * 18); rot = 3.0 * math.exp(-v * 7) * math.sin(v * 16)
            f2 = fr.rotate(rot, resample=Image.BICUBIC, expand=True); place(c, f2, cx - f2.width / 2 + dx, y0 + FH / 2 - f2.height / 2, shadow=0.26, blur=14, off=(0, 10))
            if u > t_in: c.paste(pl, (int(cx - PW / 2), y0 + FH + 14), pl)
    if not cam: return c
    return C.cam(c, t, T_MONTHS, hits=MONTH_HITS[::2] + [T_AGAIN + 0.20], push=0.004, sway=0.15, kick=0.008)

# ------------------------------------------------------------------ shot F: my twelve agents trimmed the tree
TREE_X, TREE_TOP, TREE_BASE = 960, 286, 1046; F_LEFT = (60, 140, 960 - 396 - 40, 980); F_RIGHT = (960 + 396 + 40, 140, 1860, 980); F_LCX = (F_LEFT[0] + F_LEFT[2]) / 2; F_RCX = (F_RIGHT[0] + F_RIGHT[2]) / 2
def f_assets():
    if "fa" not in _K:
        q = 2; chunks = []; rs = random.Random(12); orn = [C.RED, C.YELLOW, C.LILAC, C.BLUE, C.ORANGE]
        for k in range(6):
            top = TREE_TOP + k * 104; bot = top + 158; w = 96 + k * 60; wt = w * 0.30
            for side in (-1, 1):
                Wc, Hc = int(w + 30), int(bot - top + 30); im = Image.new("RGBA", (Wc * q, Hc * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                def X(x): return ((x if side == 1 else w - x) + 15) * q
                def Y(y): return (y + 10) * q
                n = 3 + k // 2; pts = [(X(0), Y(0)), (X(wt), Y(6))]
                pts += [(X(w - j * (w / n) + (0 if j % 2 == 0 else w / n * 0.25)), Y((bot - top) - (0 if j % 2 == 0 else 26) - j * 3)) for j in range(0, 2 * n + 1)][::1][: 2 * n + 1]
                pts = [p for p in pts if X(0) * side <= p[0] * side or True] + [(X(0), Y(bot - top - 20))]
                g0 = (26 + k * 2, 112 - k * 3, 64); d.polygon(pts, fill=g0 + (255,))
                a = np.asarray(im, np.float32).copy(); yy_ = np.linspace(0, 1, im.height, dtype=np.float32)[:, None]; a[..., :3] *= (1.16 - 0.34 * yy_)[..., None]
                im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
                import s03_streak as _S3; im = _S3.fuzzy(im.split()[3], (22 + (5 - k) * 3, 96 + (5 - k) * 6, 56 + (5 - k) * 4), k=20, seed=20 + k * 2 + (side > 0)); d = ImageDraw.Draw(im)      # the same felt tree as verse 1's (s03)
                for j in range(2 + k // 2):                                           # ornaments
                    ox_ = rs.uniform(0.18, 0.80) * w; oy_ = (bot - top) * rs.uniform(0.50, 0.80) - (w - ox_) * 0.0; r_ = rs.uniform(9, 13); col = orn[rs.randrange(len(orn))]
                    if im.getpixel((int(X(ox_)), int(Y(oy_))))[3] < 200: continue
                    d.ellipse((X(ox_) - r_ * q, Y(oy_) - r_ * q, X(ox_) + r_ * q, Y(oy_) + r_ * q), fill=col + (255,)); d.ellipse((X(ox_) - r_ * q * 0.55, Y(oy_) - r_ * q * 0.6, X(ox_) - r_ * q * 0.05, Y(oy_) - r_ * q * 0.1), fill=tuple(min(255, v + 90) for v in col) + (255,))
                im = im.resize((Wc, Hc), Image.LANCZOS)
                chunks.append(dict(im=im, x=(TREE_X if side == 1 else TREE_X - w) - 15, y=top - 10, side=side, k=k, cx=TREE_X + side * w * 0.5, cy=(top + bot) / 2))
        order = sorted(range(12), key=lambda i: (-chunks[i]["k"], chunks[i]["side"]))           # bottom tier first, the top last
        for n_, i in enumerate(order): chunks[i]["snip"] = SNIPS[n_]
        twig, toff = P.bead_layer([("s", [(TREE_X + 4, TREE_BASE), (TREE_X - 6, 820), (TREE_X + 5, 610), (TREE_X - 2, 450), (TREE_X + 3, TREE_TOP + 34)]),
                                   ("s", [(TREE_X - 3, 690), (TREE_X - 50, 650), (TREE_X - 84, 598)]), ("s", [(TREE_X + 4, 570), (TREE_X + 60, 520), (TREE_X + 104, 502)]),
                                   ("s", [(TREE_X, 470), (TREE_X - 36, 432)])], 6.5, (122, 84, 52), shadow=0.3)
        ob = Image.new("RGBA", (80, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(ob); d.line([(40, 0), (40, 44)], fill=(150, 130, 96, 255), width=3); d.rounded_rectangle((32, 40, 48, 54), radius=3, fill=(216, 178, 108, 255))
        d.ellipse((6, 50, 74, 118), fill=C.RED + (255,)); d.ellipse((18, 60, 40, 80), fill=(244, 150, 150, 255))
        star = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(star)
        d.polygon([(60 + (52 if j % 2 == 0 else 22) * math.sin(j * math.pi / 5), 60 - (52 if j % 2 == 0 else 22) * math.cos(j * math.pi / 5)) for j in range(10)], fill=C.YELLOW + (255,), outline=(212, 160, 30, 255))
        star = P.flake(96, P.PAL["yellow"], seed=3).resize((84, 84), Image.LANCZOS)          # the same piped star as verse 1's tree
        ag, axh = C.fit_word("agents", 420, 74, seed=93); w12 = [C.word("12", 118, seed=91, colors=["red", "green"]), ag]; gap = 44; tot = w12[0].h + gap + ag.h; top = 540 - tot / 2
        pos = [(F_LCX, top + w12[0].h / 2), (F_LCX, top + w12[0].h + gap + ag.h / 2)]
        _K["fa"] = dict(chunks=chunks, twig=twig, toff=toff, orn=ob, star=star, w12=w12, pos=pos, axh=axh, lbox=(F_LCX - max(w.w for w in w12) / 2, top, F_LCX + max(w.w for w in w12) / 2, top + tot))
    return _K["fa"]
THOROUGH = [("they were", 420, 139.10), ("very", 540, 139.42), ("thorough.", 660, 139.62)]          # (line, centre y, onset)
FLOOR = 1036                                                                          # where things come to rest on the sugar snow (snow line about y 1042)
def chunk_pose(ch, u):
    dx = ch["side"] * 40 * u - 30 * u if ch["k"] == 0 else ch["side"] * 150 * u; y = ch["y"] + 2600 * u * u * 0.5 - 180 * u
    im = ch["im"].rotate(-ch["side"] * 150 * u, resample=Image.BILINEAR, expand=True)
    return im, int(ch["x"] + dx - (im.width - ch["im"].width) / 2), int(y - (im.height - ch["im"].height) / 2)
def top_land(ch):
    key = ("land", ch["side"])
    if key not in _K:
        u = 0.0
        while u < 3:
            im, px, py = chunk_pose(ch, u); bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
            if bb and u > 0.15 and py + bb[3] >= FLOOR: break
            u += 1 / 240
        _K[key] = u
    return _K[key]
def star_land():
    if "sland" not in _K:
        u = 0.0
        while u < 3 and TREE_TOP - 62 + 2600 * u * u * 0.5 - 220 * u + 84 - 8 < FLOOR: u += 1 / 240
        _K["sland"] = u
    return _K["sland"]
def shot_f(t, cam=True):
    fa = f_assets(); tree_box = (TREE_X - 420, TREE_TOP - 70, TREE_X + 420, 1010); wb = fa["lbox"]; nb_ = (F_RCX - 250, 420, F_RCX + 250, 650)
    c = static_bg("F", [tree_box, wb, nb_], n=9, seed=58, present_x=TREE_X + 150)
    fall(c, t, n=8, seed=39, avoid=[tree_box, wb, nb_])
    c.paste(fa["twig"], fa["toff"], fa["twig"])
    sw = 0 if t < T_TWIG else 16 * math.exp(-(t - T_TWIG) * 1.6) * math.sin((t - T_TWIG) * 7.5)          # the one ornament left swings
    ob = fa["orn"].rotate(sw, resample=Image.BICUBIC, center=(40, 0)); c.paste(ob, (TREE_X + 104 - 40, 502), ob)
    for ch in sorted(fa["chunks"], key=lambda ch: -ch["k"]):
        u = t - ch["snip"]
        if u < 0: c.paste(ch["im"], (int(ch["x"]), int(ch["y"])), ch["im"]); continue
        if ch["k"] == 0: u = min(u, top_land(ch))                                     # final: the treetop lands on the snow and lies there whole
        im, px, py = chunk_pose(ch, u)
        if py > C.H: continue
        c.paste(im, (px, py), im)
        if u < 0.09:                                                                  # the snip: three short ink strokes where it was cut
            d = ImageDraw.Draw(c); x0 = TREE_X + ch["side"] * 18; y0 = ch["cy"] - 30
            for a_ in (-35, 0, 35): d.line([(x0 + ch["side"] * 20 * math.cos(math.radians(a_)), y0 + 20 * math.sin(math.radians(a_))), (x0 + ch["side"] * 52 * math.cos(math.radians(a_)), y0 + 52 * math.sin(math.radians(a_)))], fill=C.INK, width=5)
    us = t - SNIPS[-1]; st = fa["star"]
    if us < 0: c.paste(st, (TREE_X - 42, TREE_TOP - 62), st)
    else:                                                                             # final: the star lands on the snow by the fallen top
        us = min(us, star_land()); s2 = st.rotate(200 * us, resample=Image.BILINEAR); c.paste(s2, (int(TREE_X - 42 + 90 * us), int(TREE_TOP - 62 + 2600 * us * us * 0.5 - 220 * us)), s2)
    for s, (x, y), on in zip(fa["w12"], fa["pos"], (T_TWELVE, 138.65)): s.draw(c, x, y, p=C.prog(t, on, 0.28))
    for txt, y_, on in THOROUGH:                                                      # r2 (her f4225 note): much bigger (126 px, was 84) and on from 139.10 (was 140.21)
        if t < on: continue
        a = C.prog(t, on, 0.16); lay = Image.new("RGBA", (470, 170), (0, 0, 0, 0)); C.text_c(ImageDraw.Draw(lay), 235, 85, C.typed(txt, t, on, on + 0.22), C.hand(126), C.INK + (int(255 * a),)); c.paste(lay, (int(F_RCX - 235), int(y_ - 85)), lay)
    if not cam: return c
    return C.cam(c, t, T_TREE, hits=[T_TWELVE] + SNIPS[::3] + [T_TWIG], push=0.004, sway=0.15, kick=0.008)

# ------------------------------------------------------------------ shot G: and signed a card from me to me
CARD_BOX = (300, 150, 1620, 900)
def g_assets():
    if "ga" not in _K:
        w, h = CARD_BOX[2] - CARD_BOX[0], CARD_BOX[3] - CARD_BOX[1]; rs = np.random.RandomState(8)
        n1 = cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2); n2 = cv2.GaussianBlur(rs.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 9)
        tex = 1 + 0.010 * n1 / n1.std() + 0.012 * n2 / n2.std(); xx = np.arange(w, dtype=np.float32)[None, :]
        fold = 1 - 0.10 * np.exp(-((xx - w / 2) / 9.0) ** 2) - 0.035 * np.clip((xx - w / 2) / (w / 2), 0, 1) + 0.02 * np.clip((w / 2 - xx) / (w / 2), 0, 1)
        a = np.array((248, 242, 230), np.float32)[None, None] * (tex * fold)[..., None]; card = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(card)
        for (x0, x1) in ((26, w // 2 - 22), (w // 2 + 22, w - 26)): d.rounded_rectangle((x0, 26, x1, h - 26), radius=16, outline=C.RED + (235,), width=4)
        lx = w / 4 + 2; ltext = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dl_ = ImageDraw.Draw(ltext)
        bbs = [C.text_c(dl_, lx, 250 + i * 104, s, C.hand(92), (C.GREEN if i == 0 else C.INK) + (255,)) for i, s in enumerate(("Merry Christmas", "to my favorite", "colleague,"))]
        for j, (fx, fy, col) in enumerate(((lx - 190, 120, C.RED), (lx, 100, C.GREEN), (lx + 190, 120, C.LILAC), (lx - 120, 620, C.BLUE), (lx + 120, 620, C.RED))):
            fl = C.flake_sprite(40, col, seed=j + 3); card.alpha_composite(fl, (int(fx - fl.width / 2), int(fy - fl.height / 2)))
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=20, fill=255); card.putalpha(m)
        rcx = CARD_BOX[0] + w * 0.75 - 2; panel = (CARD_BOX[0] + w // 2 + 22, CARD_BOX[1] + 26, CARD_BOX[2] - 26, CARD_BOX[3] - 26)
        ws = [C.word("from:", 60, seed=101), C.word("me", 60, seed=103), C.word("to:", 60, seed=105), C.word("me", 60, seed=107)]
        p1, s1 = C.line_of(ws[:2], rcx, CARD_BOX[1] + 300, 34); p2, s2 = C.line_of(ws[2:], rcx, CARD_BOX[1] + 500, 34)
        _K["ga"] = dict(card=card, ltext=ltext, ws=ws, pos=p1 + p2, s1=s1, s2=s2, rcx=rcx, panel=panel, left_bbs=bbs, lx=CARD_BOX[0] + lx)
    return _K["ga"]
def shot_g(t, cam=True):
    ga = g_assets(); c = static_bg("G", [CARD_BOX], n=10, seed=66, present_x=1790)
    fall(c, t, n=9, seed=14)
    k = C.pop(t - T_CARD + 0.02, 15, 17); card = scaled(ga["card"], k); place(c, card, 960 - card.width / 2, (CARD_BOX[1] + CARD_BOX[3]) / 2 - card.height / 2, shadow=0.26, blur=30, off=(0, 24))
    for i, bb in enumerate(ga["left_bbs"]):                                   # the greeting writes itself, a line at a time ("signed", 141.04)
        u = C.prog(t, T_WRITE + i * 0.25, 0.25)
        if u > 0: box = (int(bb[0] - 6), int(bb[1] - 8), int(bb[0] - 6 + (bb[2] - bb[0] + 12) * u), int(bb[3] + 8)); part = ga["ltext"].crop(box); c.paste(part, (CARD_BOX[0] + box[0], CARD_BOX[1] + box[1]), part)
    for s, (x, y), (_, on) in zip(ga["ws"], ga["pos"], T_SIGN): s.draw(c, x, y, p=C.prog(t, on, 0.28), anchor="base")
    if t >= 143.95:
        a = C.prog(t, 143.95, 0.12); lay = Image.new("RGBA", (560, 110), (0, 0, 0, 0)); C.text_c(ImageDraw.Draw(lay), 280, 55, "(and 12 agents)", C.hand(72), C.GREY + (int(255 * a),)); c.paste(lay, (int(ga["rcx"] - 280), CARD_BOX[1] + 590), lay)
    if not cam: return c
    return C.cam(c, t, T_CARD, hits=[T_CARD, T_WRITE, 141.80] + [o for _, o in T_SIGN], push=0.005, sway=0.15, kick=0.008)

# ------------------------------------------------------------------ the scene
def inner(t, cam=True):
    if t < T_GOOGLE: return shot_b(t, cam)
    if t < T_BACK: return shot_c(t, cam)
    if t < T_MONTHS: return shot_d(t, cam)
    if t < T_TREE: return shot_e(t, cam)
    if t < T_CARD: return shot_f(t, cam)
    return shot_g(t, cam)
def render(t):
    if t < T_IN:
        if "in" not in _K: _K["in"] = inner(T_IN)
        return C.enter(t, T0, 8, _K["in"])
    return inner(t)

def checks():
    P.CHECKS.clear(); pc = pieces(); F = (0, 0, C.W, C.H)
    def note(s): P.CHECKS.append(s); print(s, flush=True)
    tpx = O.TFS * U; note(f"{'PASS' if tpx >= 49 else 'FAIL'}  profile titles {tpx:.1f} px type = 1/{C.H / tpx:.1f} of the frame height (bar 49 px); name {58 * U:.0f} px, handle and link row {40.5 * U:.0f} px")
    bl = b_layout(); blk = (min(bl["b1"][0], bl["b2"][0]), bl["b1"][1], max(bl["b1"][2], bl["b2"][2]), bl["b2"][3])
    C.check("B: \"it's\" on the column axis", bl["b1"], bl["col"]); C.check("B: \"official\" on the column axis", bl["b2"], bl["col"]); C.check("B: \"it's official\" block in the clear column", blk, bl["col"], "xy")
    note(f"INFO  B: piped x-height {bl['xh']} px, block {int(blk[2] - blk[0])}x{int(blk[3] - blk[1])} px; gap to the card {int(blk[0] - (B_PX + pc['cw']))} px")
    ca = c_assets(); ovb = (ca["ov_x"], ca["ov_y"], ca["ov_x"] + ca["ov"].width, ca["ov_y"] + ca["ov"].height)
    note(f"{'PASS' if ovb[0] >= G_CARD[0] + 40 and ovb[2] <= C.W - 40 and ovb[3] <= G_CARD[3] - 4 else 'FAIL'}  C: AI Overview capture at {G_SCALE}x (body type {34 * G_SCALE:.0f} px = 1/{C.H / (34 * G_SCALE):.0f}), inside the page card: {tuple(int(v) for v in ovb)} in {G_CARD}; cropped and scaled only")
    note(f"{'PASS' if T_BACK - T_OVERVIEW >= 2.0 else 'FAIL'}  C: the Overview is on screen {T_BACK - T_OVERVIEW:.2f} s ({T_OVERVIEW}-{T_BACK}); the page card bleeds off the frame's right edge on purpose, so the search bar (cut in the capture) never ends inside the frame")
    note(f"INFO  C: search bar capture at {G_BS}x (query type about {40 * G_BS:.0f} px); the query's left edge and the overview's text share x = {int(G_CARD[0] + (ca['runs'][0][0] - G_BAND[0]) * G_BS)}")
    note(f"{'PASS' if ca['abox'][2] <= ca['ov_x'] and ca['abox'][0] >= G_CARD[0] else 'FAIL'}  C: the piped arrow sits in the page's blank left margin, outside the capture's pixels (arrow x {int(ca['abox'][0])}-{int(ca['abox'][2])}, capture from x {ca['ov_x']}); it points at the line y {int(ca['nb'][1])}-{int(ca['nb'][3])} (\"and creator Aditazzz on Instagram\", in the first paragraph)")
    tr = ca["ov_x"] + (1158 - O.G_CROP[0]) * G_SCALE; note(f"{'PASS' if C.W - tr >= 70 else 'FAIL'}  C: the capture's text ends at x {tr:.0f} ({C.W - tr:.0f} px to the frame edge); capture {O.G_FILE}, rows {O.G_CROP[1]}-{O.G_CROP[3]}")
    dl = d_layout(); C.check("D: profile card on the frame axis", (dl["px"], 0, dl["px"] + pc["cw"], 10), F)
    tot5 = pc["hat_top"] + pc["hh"] + sum(pc["rh"]) + pc["tail_bio"].height
    note(f"{'PASS' if (C.H - tot5) / 2 >= 40 else 'FAIL'}  D: with all five titles on at scale 1.0 (titles {O.TFS * U:.1f} px throughout) there are {(C.H - tot5) / 2:.0f} px clear above the hat and below the card (the card is framed above its location row in this shot); the camera's own zoom there is at most 1.2%, i.e. 6 px at the edge")
    for k, s in enumerate(dl["nums"]): C.check(f"D: numeral {k + 1} in the left gutter", (dl["ncx"] - s.w / 2, dl["ncy"] - s.h / 2, dl["ncx"] + s.w / 2, dl["ncy"] + s.h / 2), dl["gl"])
    for j, s in enumerate(dl["lab"]): C.check(f"D: '{('title', 'titles')[j]}' in the right gutter, on the numeral's line", (dl["tcx"] - s.w / 2, dl["ncy"] - s.h / 2, dl["tcx"] + s.w / 2, dl["ncy"] + s.h / 2), (dl["gr"][0], dl["ncy"] - 190, dl["gr"][2], dl["ncy"] + 190), "xy")
    note(f"{'PASS' if abs((960 - dl['ncx']) - (dl['tcx'] - 960)) <= 2 else 'FAIL'}  D: the numeral (left gutter) and the word (right gutter) sit the same distance from the card's axis: {960 - dl['ncx']:.0f} px and {dl['tcx'] - 960:.0f} px, both on y {dl['ncy']}")
    note(f"INFO  D: 'Head of Tinsel' is sung 120.75-122.0 on the vocal stem, under the Google capture (up 119.49-{T_BACK}); the title is complete on the card at the return ({T_BACK}), the numeral 2 pops on that frame; the later titles type on their own onsets")
    for s, y, (w, _) in zip(dl["team"], dl["ty"], T_TEAM): C.check(f"D: \"{w}\" in the right gutter", (dl["tcx"] - s.w / 2, y - s.h / 2, dl["tcx"] + s.w / 2, y + s.h / 2), dl["gr"])
    ea = e_assets(); C.check("E: \"employee of the month\" as one line on the frame axis", (ea["espan"][0], 60, ea["espan"][1], 230), F)
    C.check("E: the grid of twelve frames on the frame axis", (e_cell(0)[0] - FW / 2, E_Y[0], e_cell(5)[0] + FW / 2, E_Y[1] + FH + 14 + PH_), F)
    for i in (0, 11): bb = ea["plates"][i][1]; C.check(f"E: {MONTHS[i]} centred on its brass plate", bb, (0, 0, PW, PH_), "xy")
    caph = ea["plates"][0][1][3] - ea["plates"][0][1][1]
    note(f"{'PASS' if caph >= 49 else 'FAIL'}  E: month capitals are {caph:.0f} px tall on screen (JetBrains Mono Bold {M_PX}; bar 49 px); frames {FW}x{FH}, plates {PW}x{PH_}, column pitch {E_DX}; grid bottom y {E_Y[1] + FH + 14 + PH_}")
    fa = f_assets(); C.check("F: the tree on the frame axis", (TREE_X - 396, TREE_TOP, TREE_X + 396, TREE_TOP + 5 * 104 + 158), F)
    note(f"PASS  F: the trunk runs down to y {TREE_BASE}, into the sugar snow (snow line about y 1042): the tree and the twig stand on the ground")
    for s, (x, y), w in zip(fa["w12"], fa["pos"], ("12", "agents")): C.check(f"F: \"{w}\" on the axis of the clear left third", (x - s.w / 2, y - s.h / 2, x + s.w / 2, y + s.h / 2), F_LEFT)
    hb_ = C.hand(126).getbbox("they were"); C.check("F: the handwritten aside (126 px) on the axis of the clear right third", (F_RCX - (hb_[2] - hb_[0]) / 2, 420 - 60, F_RCX + (hb_[2] - hb_[0]) / 2, 660 + 60), F_RIGHT, "xy", 3.0)
    note(f"INFO  F: \"12\" x-height 118, \"agents\" x-height {fa['axh']}; handwriting 126 px; the tree spans x {TREE_X - 396}-{TREE_X + 396}")
    ga = g_assets(); C.check("G: the card on the frame axis", CARD_BOX, F)
    C.check("G: \"from: me\" on the right panel's axis", (ga["s1"][0], 0, ga["s1"][1], 10), ga["panel"]); C.check("G: \"to: me\" on the right panel's axis", (ga["s2"][0], 0, ga["s2"][1], 10), ga["panel"])
    lp = (CARD_BOX[0] + 26, 0, CARD_BOX[0] + (CARD_BOX[2] - CARD_BOX[0]) // 2 - 22, 10)
    for bb, s in zip(ga["left_bbs"], ("Merry Christmas", "to my favorite", "colleague,")): C.check(f"G: \"{s}\" on the left panel's axis", (CARD_BOX[0] + bb[0], 0, CARD_BOX[0] + bb[2], 10), lp)
    C.save_checks(SID)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
