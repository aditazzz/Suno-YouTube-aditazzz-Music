"""93.60-107.80 s. Window 7: chant 1, then the first stop.
  93.60  through window 7 into the ivory
  94.00  jingle! jingle! ship it! piped across the top, the present bouncing on the chant; line 2 in chenille capitals (JINGLE / JINGLE / SHIP IT)
  97.28  wrapped it! broke it! fixed it! shipped it!: ONE present in four states; the PROD sleigh backs in from the right, the taped present lands on it
  99.20  the tag on its green paper: gift it! / no gift receipt! / "no returns. no refunds. no rollbacks."   (cut on the word "gift")
 102.56  jingle! jingle! ship it!: the row hops, the sleigh leaves to the right                              (cut on the word "jingle")
 104.26  the music stops (night blue): "Who approved it?" a release sign-off sheet: approved by: me / reviewed by: also me / blamed: Claude,
         each written in on the line; 105.98 "ship it!": the SHIPPED stamp comes down. Hold to 107.80.
The look is film_v5/chorus.py + motion.py (look round 2) ported to core sprites; shared pieces are in scenes/chant_kit.py."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import core as C, pipe as P, parcel as PC, chant_kit as CK
T0, TB, TSTOP, T1 = 93.60, 94.00, 104.26, 108.74          # r2: the SHIPPED sheet holds to the beat at 108.74 (was 107.80; her f3228 note)
K = C.CHANT1; HITS = sorted(K.values()); SL_IN, SL_DUR = K["f"] + 0.10, 0.30
HIT = C.SPOKEN["ship_it1"][0]                                   # 105.98: the stamp
WRITE = [(104.40, 0.40), (104.90, 0.44), (105.48, 0.40)]        # approved by: me (on "approved") / reviewed by: also me / blamed: Claude (on "Never mind,")
SHOTS = [("through window 7", T0, TB), ("jingle! jingle! ship it! (the present, the chenille words)", TB, K["w"]), ("wrapped it! broke it! fixed it! shipped it!", K["w"], K["g"]),
         ("the tag: gift it! no gift receipt!", K["g"], K["j5"]), ("jingle! jingle! ship it! the sleigh leaves", K["j5"], TSTOP), ("Who approved it? the sign-off sheet", TSTOP, HIT), ("Never mind, ship it! SHIPPED", HIT, T1)]
_S = {}
def extras():
    if "big" not in _S:
        _S["big"] = PC.parcel(1, 400)
        _S["chen"] = [C.chen("JINGLE", h=220, seed=3, colors=("red", "green", "blue", "lilac", "orange", "green")), C.chen("JINGLE", h=220, seed=7, colors=("green", "lilac", "red", "orange", "blue", "red")),
                      C.chen("SHIP IT", h=220, seed=5, colors=("red", "blue", "green", "lilac", "green", "orange", "red"))]
        k = CK.kit(); _S["sdx"] = C.W - (k["x"][3] + k["sl"][2][0]) + 60          # how far right of its spot the sleigh starts: fully off the frame
    return _S

def chant(t):
    k = CK.kit(); e = extras(); c = k["bg"].copy()
    if t < K["g"]:
        CK.draw_title(c, t, K, True, lift=(C.hop(t, K["j3"], 18), C.hop(t, K["j4"], 18), C.hop(t, K["s2"], 18)))
        us = [t - K[x] for x in ("w", "b", "f", "sh")]
        for i in range(3):
            if us[i] >= 0: CK.draw_box(c, i, scale=C.pop(us[i]), dy=(-C.hop(t, K["b"] + 0.02, 14, 0.2) if i == 1 else 0))
        u_s = (t - SL_IN) / SL_DUR
        if u_s > 0:                                              # the empty sleigh backs in from the right; the deck gives when the present lands
            u4 = max(0.0, us[3]); dip = 11 * math.exp(-u4 * 9) * math.sin(u4 * 21) if us[3] >= 0 else 0.0
            CK.draw_sleigh(c, dx=e["sdx"] * (1 - C.clamp(u_s)) ** 3, dy=dip)
            if us[3] >= 0: CK.draw_on_deck(c, scale=C.pop(us[3]), dy=dip)
        CK.draw_words(c, t, K)
        if K["j1"] < t < K["j3"] - 0.03:                         # line 1: the present itself, big, bouncing on the chant; it is gone before the chenille word lands
            im, (ax, ay), bb = e["big"]; u = t - K["j1"]; kk = C.pop(u) * (1 + 0.05 * sum(math.exp(-(t - h) * 10) for h in (K["j2"], K["s1"]) if h <= t)) * C.clamp(1 - (t - (K["j3"] - 0.17)) / 0.13)
            if kk > 0.03:
                im2 = im.resize((max(2, int(im.width * kk)), max(2, int(im.height * kk))), Image.BILINEAR); P.paste(c, im2, int(C.W / 2 - (bb[0] + bb[2]) / 2 * kk), int(846 - ay * kk))
        for kx, (ta, tb) in enumerate(((K["j3"], K["j4"]), (K["j4"], K["s2"]), (K["s2"], K["w"]))):      # line 2: the loud words in chenille
            if ta <= t < tb + (0.12 if kx == 2 else 0):
                u = t - ta; s = 1 - 0.42 * math.exp(-u * 13) * math.cos(u * 17)
                if kx == 2 and t > tb: s *= C.clamp(1 - (t - tb) / 0.12)
                if s > 0.03: e["chen"][kx].draw(c, C.W / 2, 600, scale=s)
    else:
        CK.draw_title(c, t, K, False, lift=(C.hop(t, K["j5"], 18), C.hop(t, K["j6"], 18), C.hop(t, K["s3"], 18)))
        u3 = max(0.0, t - K["s3"] - 0.10); out = 2600 * u3 * u3 + 60 * u3; h4 = -C.hop(t, K["s3"] - 0.16, 20, 0.26)        # the sleigh leaves to the right
        dys = (-C.hop(t, K["j5"], 34, 0.32), -C.hop(t, K["j6"], 34, 0.32), -C.hop(t, K["j5"] + 0.26, 26, 0.3) - C.hop(t, K["j6"] + 0.26, 26, 0.3))
        for i in range(3): CK.draw_box(c, i, dy=dys[i])
        CK.draw_sleigh(c, dx=out, dy=h4, lines=out > 1); CK.draw_on_deck(c, dx=out, dy=h4)
        CK.draw_words(c, t, K, done=True)
    return c
def loud(t):
    if K["g"] <= t < K["j5"]: c = CK.tagshot(t, K["g"], K["n"], K["g"] + 1.75); t0 = K["g"]; ivory = False
    else: c = chant(t); t0 = K["j5"] if t >= K["j5"] else TB; ivory = True
    return CK.soft_snow(C.cam(c, t, t0, hits=HITS, push=0.006, sway=0.32), t, ivory)

# ------------------------------------------------------------------ the stop: the release sign-off sheet
BOARD = (500, 74, 1420, 958); PAPER = (540, 118, 1380, 918); ROWS = (236, 370, 504); MARK_Y = 668; MX = 56
LABELS = ["approved by:", "reviewed by:", "blamed:"]; VALUES = ["me", "also me", "Claude"]; HEAD = "RELEASE SIGN-OFF"
PEN = (30, 48, 132); PRINT = (66, 58, 56)
def sheet_layout():
    px0, py0, px1, py1 = PAPER; fl = C.mono(50); cw = fl.getlength("M"); lx = px0 + MX + 44 + 22; vx0 = lx + 12 * cw + 26; vx1 = px1 - MX
    return dict(lx=lx, vx0=vx0, vx1=vx1, box=(px0 + MX, 44), cw=cw)
def stage():
    if "bg" in _S: return _S
    L = sheet_layout(); px0, py0, px1, py1 = PAPER; pcx = (px0 + px1) / 2
    c, prof, pb = CK.stop_stage(seed=7, parcel_at=1652, parcel_s=214, parcel_state=3, avoid=[(BOARD[0] - 40, 0, BOARD[2] + 40, C.H)])
    from session import drop_shadow
    drop_shadow(c, BOARD, radius=26, blur=44, dy=26, alpha=130)
    # the clipboard: hardboard, a steel clip
    bw, bh = BOARD[2] - BOARD[0], BOARD[3] - BOARD[1]; rs = np.random.RandomState(4); v, u = np.mgrid[0:bh, 0:bw].astype(np.float32); u /= bw; v /= bh
    import cv2
    fib = cv2.GaussianBlur(rs.normal(0, 1, (bh, bw)).astype(np.float32), (0, 0), sigmaX=1.2, sigmaY=26); fib /= fib.std() + 1e-6; mot = cv2.GaussianBlur(rs.normal(0, 1, (bh, bw)).astype(np.float32), (0, 0), 30); mot /= mot.std() + 1e-6
    wood = np.array((156, 108, 70), np.float32)[None, None] * (1.05 - 0.12 * v + 0.04 * (1 - u) + 0.022 * fib + 0.03 * mot)[..., None]
    m = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=26, fill=255)
    c.paste(Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8), "RGB"), (BOARD[0], BOARD[1]), m)
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle(BOARD, radius=26, outline=(108, 70, 42, 255), width=3)
    # the paper, with a soft shadow on the board
    sh = Image.new("L", c.size, 0); ImageDraw.Draw(sh).rectangle((px0 + 4, py0 + 8, px1 + 8, py1 + 12), fill=150); sh = sh.filter(ImageFilter.GaussianBlur(9)); c.paste(Image.new("RGB", c.size, (60, 34, 16)), (0, 0), sh)
    pw, ph = px1 - px0, py1 - py0; n1 = cv2.GaussianBlur(rs.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 1.1); n2 = cv2.GaussianBlur(rs.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 12)
    vv, uu = np.mgrid[0:ph, 0:pw].astype(np.float32); pap = np.array((248, 243, 231), np.float32)[None, None] * (1.0 + 0.010 * n1 / (n1.std() + 1e-6) + 0.012 * n2 / (n2.std() + 1e-6) - 0.035 * (vv / ph))[..., None]
    c.paste(Image.fromarray(np.clip(pap, 0, 255).astype(np.uint8), "RGB"), (px0, py0)); d = ImageDraw.Draw(c, "RGBA")
    # printed: the header, a rule, three rows (a box to tick, the label, a line to write on)
    fh = C.mono(54, True); hb = C.text_c(d, pcx, py0 + 84, HEAD, fh, PRINT); d.line((px0 + MX, py0 + 140, px1 - MX, py0 + 140), fill=PRINT + (255,), width=3); d.line((px0 + MX, py0 + 148, px1 - MX, py0 + 148), fill=PRINT + (120,), width=1)
    fl = C.mono(50); rows = []
    for y, lab in zip(ROWS, LABELS):
        yc = py0 + y; bx = L["box"][0]; d.rounded_rectangle((bx, yc - 22, bx + 44, yc + 22), radius=5, outline=PRINT + (255,), width=3)
        bb = d.textbbox((0, 0), lab, font=fl); d.text((L["lx"] - bb[0], yc - (bb[1] + bb[3]) / 2 + 2), lab, font=fl, fill=PRINT)
        d.line((L["vx0"], yc + 34, L["vx1"], yc + 34), fill=PRINT + (200,), width=2); rows.append((bx, yc - 34, L["vx1"], yc + 36))
    # the clip (over the paper's top edge)
    cx0, cx1, cy0, cy1 = pcx - 150, pcx + 150, BOARD[1] - 24, BOARD[1] + 70; ch = int(cy1 - cy0); cwid = int(cx1 - cx0); tt = np.linspace(0, 1, ch, dtype=np.float32)
    prof_ = 0.80 + 0.30 * np.exp(-((tt - 0.28) / 0.16) ** 2) - 0.20 * np.exp(-((tt - 0.96) / 0.10) ** 2); met = np.array((198, 202, 210), np.float32)[None, None] * prof_[:, None, None] * np.ones((ch, cwid, 1), np.float32)
    cm = Image.new("L", (cwid, ch), 0); ImageDraw.Draw(cm).rounded_rectangle((0, 0, cwid - 1, ch - 1), radius=16, fill=255)
    sh = Image.new("L", c.size, 0); ImageDraw.Draw(sh).rounded_rectangle((cx0 + 2, cy0 + 8, cx1 + 4, cy1 + 12), radius=16, fill=140); sh = sh.filter(ImageFilter.GaussianBlur(7)); c.paste(Image.new("RGB", c.size, (40, 26, 16)), (0, 0), sh)
    c.paste(Image.fromarray(np.clip(met, 0, 255).astype(np.uint8), "RGB"), (int(cx0), int(cy0)), cm); d = ImageDraw.Draw(c, "RGBA")
    d.rounded_rectangle((cx0, cy0, cx1, cy1), radius=16, outline=(120, 124, 134, 255), width=2); d.rounded_rectangle((pcx - 44, cy0 + 14, pcx + 44, cy0 + 40), radius=13, fill=(14, 24, 54, 255), outline=(120, 124, 134, 255), width=2)
    # what the pen writes: one layer per row (a tick in the box, then the name on the line)
    fv = C.hand(100); lays = []; vboxes = []
    for y, val in zip(ROWS, VALUES):
        yc = py0 + y; lay = Image.new("RGBA", (pw, 150), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); bx = L["box"][0] - px0
        ld.line([(bx + 8, 78), (bx + 20, 94), (bx + 46, 46)], fill=PEN + (255,), width=7, joint="curve")
        vb = C.text_c(ld, (L["vx0"] + L["vx1"]) / 2 - px0, 62, val, fv, PEN + (255,)); lays.append((lay, yc - 75)); vboxes.append((vb[0] + px0, vb[1] + yc - 75, vb[2] + px0, vb[3] + yc - 75))
    _S.update(bg=c, lays=lays, vboxes=vboxes, rows=rows, head=hb, parcel=pb, mark=(pcx, py0 + MARK_Y), L=L, clip=(cx0, cy0, cx1, cy1)); return _S
def stop(t):
    s = stage(); c = s["bg"].copy(); px0 = PAPER[0]; L = s["L"]
    for (lay, y), (tw, dur) in zip(s["lays"], WRITE):
        rv = C.prog(t, tw, dur)
        if rv > 0:
            x1 = int(L["box"][0] - px0 + (L["vx1"] - L["box"][0] + 8) * rv); P.paste(c, lay if rv >= 1 else lay.crop((0, 0, max(1, x1), lay.height)), px0, int(y))
    CK.stamp_on(c, t, HIT, s["mark"][0], s["mark"][1], w=500)
    img = C.cam(c, t, TSTOP, hits=[HIT], push=0.0, sway=0.0, kick=0.020)
    return C.snow(img, t, n=28, seed=3, strength=0.8, speed=0.45, big=False)

def render(t):
    if t < TB: return C.enter(t, T0, 7, loud(TB))
    if t < TSTOP: return loud(t)
    return stop(t)

def checks():
    k = CK.kit(); c = k["bg"].copy(); tb = CK.draw_title(c, 200.0, K, False); wb = CK.draw_words(c, 200.0, K, done=True); pb = k["boxes"]
    for i in range(3): CK.draw_box(c, i)
    CK.draw_sleigh(c, load=3)
    def note(ok, s): P.CHECKS.append(f"{'PASS' if ok else 'FAIL'}  {s}")
    C.check("s07 chant: 'jingle! jingle! ship it!' as one block on the frame axis", (tb[0][0], min(b[1] for b in tb), tb[2][2], max(b[3] for b in tb)), (0, 0, C.W, C.H))
    C.check("s07 chant: the visible group of four presents (the fourth on its sleigh) on the frame axis", (pb[0][0], min(b[1] for b in pb), pb[3][2], max(b[3] for b in pb)), (0, 0, C.W, C.H), tol=0.5)
    note(True, f"s07 chant: column axes {[round(a, 1) for a in k['axes']]} ({CK.PITCH} px apart), margins left {pb[0][0]:.0f} / right {C.W - pb[3][2]:.0f} px; clear gaps between the presents {[int(pb[i + 1][0] - pb[i][2]) for i in range(3)]} px")
    for i in range(4): C.check(f"s07 chant: '{CK.WORDS[i]}' on the axis of present {i + 1}", wb[i], (k["axes"][i] - 320, 0, k["axes"][i] + 320, C.H))
    C.check("s07 chant: the four words as one row on the frame axis", (wb[0][0], min(b[1] for b in wb), wb[3][2], max(b[3] for b in wb)), (0, 0, C.W, C.H), tol=0.5)
    note(True, f"s07 chant: the four words share x-height {CK.WXH} px and baseline y {CK.WBASE}; the title's three words share x-height {CK.TXH} px and baseline y {CK.TBASE}")
    gw = [wb[i + 1][0] - wb[i][2] for i in range(3)]; note(min(gw) >= 24, f"s07 chant: gaps between the four words {[int(v) for v in gw]} px")
    m = min(min(b[0], b[1], C.W - b[2], C.H - b[3]) for b in tb + pb + wb); note(m >= 40, f"s07 chant: every block at least 40 px inside the frame (closest {int(m)} px)")
    fc = PC.box(2, CK.S)[0].info["frag_cap"]; pc = k["sl"][0].info["prod_cap"]; note(fc >= 49 and pc >= 49, f"s07 chant: FRAGILE capitals {fc:.0f} px, PROD capitals {pc:.0f} px (bar 49)")
    e = extras(); r3 = pb[2][2]; sl0 = k["x"][3] + k["sl"][2][0]; note(sl0 - r3 >= 40, f"s07 chant: the sleigh is never left of its spot (it backs in from {e['sdx']:.0f} px to the right, leaves to the right): smallest gap to the third present {sl0 - r3:.0f} px")
    note(True, f"s07 cuts: to the tag at {K['g']:.2f} s (onset of 'gift'), back at {K['j5']:.2f} s (onset of 'jingle'), to the stop at {TSTOP:.2f} s (onset of 'Who approved it?'); nearest tracked beats {C.beat_near(K['g']):.2f}, {C.beat_near(K['j5']):.2f}, {C.beat_near(TSTOP):.2f}")
    tk = CK.tagkit(); TAGB = tk["TAG"]; c2 = CK.tagshot(200.0, 0, 0, 0)
    C.check("s07 tag: the tag on the frame axis", TAGB, (0, 0, C.W, C.H)); C.check("s07 tag: the handwritten aside on the tag axis", tk["hb"], TAGB)
    note(tk["fs"] >= 49, f"s07 tag: aside in handwriting {tk['fs']} px; piped lines x-height {tk['xh'][0]} / {tk['xh'][1]} px")
    s = stage(); c3 = stop(107.5)
    C.check("s07 stop: the clipboard on the frame axis", BOARD, (0, 0, C.W, C.H)); C.check("s07 stop: the paper on the clipboard", PAPER, BOARD, "xy", tol=1.0); C.check("s07 stop: the clip on the board axis", s["clip"], BOARD)
    C.check("s07 stop: the header on the paper axis", s["head"], PAPER)
    L = s["L"]; note(abs((L["box"][0] - PAPER[0]) - (PAPER[2] - L["vx1"])) <= 1, f"s07 stop: form margins left {L['box'][0] - PAPER[0]:.0f} / right {PAPER[2] - L['vx1']:.0f} px; rows {ROWS} px down the paper (even pitch {ROWS[1] - ROWS[0]})")
    for vb, val in zip(s["vboxes"], VALUES): C.check(f"s07 stop: '{val}' (handwriting) centred on its line", vb, (L["vx0"], 0, L["vx1"], C.H))
    mk = CK.stamp_mark("SHIPPED", 500); mb = (s["mark"][0] - mk.width / 2, s["mark"][1] - mk.height / 2, s["mark"][0] + mk.width / 2, s["mark"][1] + mk.height / 2)
    C.check("s07 stop: the SHIPPED stamp on the paper axis", mb, PAPER); note(mb[1] > max(v[3] for v in s["vboxes"]) and mb[3] < PAPER[3], f"s07 stop: the stamp sits below the last written line (gap {mb[1] - max(v[3] for v in s['vboxes']):.0f} px) and inside the paper (gap {PAPER[3] - mb[3]:.0f} px)")
    note(mk.info["cap"] >= 49, f"s07 stop: type sizes: header mono 54 px, labels mono 50 px, handwriting 100 px, SHIPPED capitals {mk.info['cap']:.0f} px")
    note(s["parcel"][0] - BOARD[2] >= 40, f"s07 stop: the present sits {s['parcel'][0] - BOARD[2]:.0f} px right of the clipboard, on the snow")
    C.save_checks("s07_chant1"); return c, c2, c3
if __name__ == "__main__":
    a, b, c3 = checks(); a.save(C.HERE + "/_s07_chant.png"); c3.save(C.HERE + "/_s07_stop.png")
