"""167.94-183.84 s. Chant 2: the same parcel run, BIGGER (a conveyor), then the second stop.
 167.94  a quick push-wipe from the stocking (same window, so no window entrance); the belt is already there
 168.34  jingle! jingle! ship it! piped across the top; THREE presents land on the belt, one per word
 169.91  JINGLE / JINGLE / SHIP IT in chenille capitals, bigger than in chant 1
 171.56  the belt runs left to right through four stations: wrapped it! broke it! fixed it! shipped it!  A new present comes in on every word;
         each one changes state as it arrives at a station, the fourth station puts it on a sleigh marked PROD, the next step sends it off right
 173.45  the tag: gift it! / no gift receipt! / "tests sold separately."                          (cut on the word "gift")
 176.76  jingle! jingle! (two more steps of the belt) ship it!: everything on the belt ships as it is, a row of PROD sleighs leaves to the right
 178.54  the music stops (night blue): "Did we test it?" typed into the real Claude Code terminal; Bash(npm test): "0 tests ran. 0 failed."
 180.14  "ship it!": the SHIPPED stamp comes down on the terminal. Hold to 183.84.
Shared pieces: scenes/chant_kit.py. The terminal is the terminal fork's renderer (film_v5/session.py cc_window), imported, not edited."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import core as C, pipe as P, parcel as PC, chant_kit as CK, ext
T0, TB, TSTOP, T1 = 167.94, 168.34, C.SPOKEN["did_we_test"][0], 183.84
K = C.CHANT2; HITS = sorted(K.values()); HIT = C.SPOKEN["ship_it2"][0]             # 180.14: the stamp
ST = [K["w"], K["b"], K["f"], K["sh"], K["j5"], K["j6"]]; MOVE = 0.20; RUN0 = K["s3"] + 0.16      # the belt's steps (each ends ON its word); the final run
G = CK.GROUND; ASIDE = "tests sold separately."
SHOTS = [("push-wipe from the stocking", T0, TB), ("jingle! jingle! ship it! three presents on the belt", TB, K["j3"]), ("JINGLE JINGLE SHIP IT in chenille", K["j3"], K["w"] - 0.2),
         ("the conveyor: wrapped, broke, fixed, shipped", K["w"] - 0.2, K["g"]), ("the tag: gift it! no gift receipt!", K["g"], K["j5"]), ("the belt again; ship it!: a row of PROD sleighs leaves", K["j5"], TSTOP),
         ("Did we test it? 0 tests ran. 0 failed.", TSTOP, HIT), ("Never mind, ship it! SHIPPED", HIT, T1)]
_S = {}
def extras():
    if "chen" in _S: return _S
    _S["big"] = [PC.parcel(1, 300), PC.parcel(1, 300), PC.parcel(1, 360)]; _S["bigx"] = [470, 1450, 960]
    _S["chen"] = [C.chen("JINGLE", h=280, seed=3, colors=("red", "green", "blue", "lilac", "orange", "green")), C.chen("JINGLE", h=280, seed=7, colors=("green", "lilac", "red", "orange", "blue", "red")),
                  C.chen("SHIP IT", h=280, seed=5, colors=("red", "blue", "green", "lilac", "green", "orange", "red"))]
    _S["chk"] = [min(1.0, 1500 / s.w) for s in _S["chen"]]
    # the belt: a forest-green band on steel rollers, drawn once; the tread and the roller marks move
    st = Image.new("RGBA", (C.W, 96), (0, 0, 0, 0)); sh = Image.new("L", (C.W, 96), 0); ImageDraw.Draw(sh).rectangle((0, 30, C.W, 62), fill=150); sh = sh.filter(ImageFilter.GaussianBlur(9))
    lay = Image.new("RGBA", (C.W, 96), CK.PC.SHC + (0,)); lay.putalpha(sh.point(lambda v: int(v * 0.5))); st.alpha_composite(lay)
    d = ImageDraw.Draw(st); rx = [70 + i * 127 for i in range(15)]
    for x in rx:
        d.ellipse((x - 16, 22, x + 16, 54), fill=(176, 182, 192, 255), outline=(104, 110, 122, 255), width=2); d.ellipse((x - 6, 32, x + 6, 44), fill=(120, 126, 138, 255))
    tt = np.linspace(0, 1, 30, dtype=np.float32); prof = 0.86 + 0.30 * np.exp(-((tt - 0.16) / 0.13) ** 2) - 0.22 * np.exp(-((tt - 1.0) / 0.2) ** 2)
    band = np.array((30, 96, 60), np.float32)[None, None] * prof[:, None, None] * np.ones((30, C.W, 1), np.float32); st.paste(Image.fromarray(np.clip(band, 0, 255).astype(np.uint8), "RGB"), (0, 0))
    _S["belt"] = st; _S["rollers"] = rx; return _S

def pos(t): return sum(C.ease(C.prog(t, s - MOVE, MOVE)) for s in ST)                 # belt travel, in stations
def run(t, delay=0.0): u = max(0.0, t - RUN0 - delay); return 9000 * u * u + 300 * u       # the final run, px (the front sleigh goes first, each one behind a beat later, so gaps only grow)
def xof(idx):
    ax = CK.kit()["axes"]
    if idx <= 1: return ax[0] - (1 - idx) * CK.PITCH * 1.2
    if idx <= 4: return ax[0] + (idx - 1) * CK.PITCH
    return ax[3] + (idx - 4) * CK.PITCH * 1.6
def items(t):
    """what is on the belt at t: [dict(x = column-axis x, st = state 1..3, sl = on a sleigh, k = scale pop, w = visible width)] left to right."""
    k = CK.kit(); out = []
    for j in range(len(ST)):
        idx = sum(C.ease(C.prog(t, ST[m] - MOVE, MOVE)) for m in range(j, len(ST)))
        if idx <= 0 or idx >= 5 - 1e-6: continue
        fl = int(idx + 1e-6); st = 1 if fl < 2 else 2 if fl < 3 else 3; sl = fl >= 4; kk = 1.0
        if fl >= 1:
            u = t - ST[j + fl - 1]
            if u >= 0: kk = 1 + (-0.14 if sl else 0.15) * math.exp(-u * 12) * math.cos(u * 24)                # it lands in its new state on the word (the wide sleigh grows into place, so it never reaches its neighbour)
        if t >= K["s3"]:                                                                                      # "ship it!": everything ships as it is
            u = t - K["s3"]; kk = 0.96 * (1 - 0.14 * math.exp(-u * 12) * math.cos(u * 24)) if not sl else 1.0; sl = True
        bb = k["comp"][st][2] if sl else k["par"][st - 1][2]; out.append(dict(x=xof(idx) + run(t, (4 - fl) * 0.045), st=st, sl=sl, k=kk, w=bb[2] - bb[0]))
    return sorted(out, key=lambda o: o["x"])
def draw_item(c, o):
    k = CK.kit()
    if o["sl"]: im, (ax, ay), bb = k["comp"][o["st"]]
    else: im, (ax, ay), bb = k["par"][o["st"] - 1]
    CK.paste_k(c, im, ax, ay, o["x"] - (bb[0] + bb[2]) / 2 + ax, G, o["k"])
def draw_belt(c, off):
    e = extras(); P.paste(c, e["belt"], 0, G - 2); d = ImageDraw.Draw(c, "RGBA")
    for x in range(-70, C.W + 70, 64):
        xx = x + off % 64; d.line((xx, G + 5, xx + 10, G + 22), fill=(238, 228, 204, 215), width=5)
    for x in e["rollers"]:
        a = off / 16.0; d.ellipse((x + 10 * math.cos(a) - 3, G + 36 + 10 * math.sin(a) - 3, x + 10 * math.cos(a) + 3, G + 36 + 10 * math.sin(a) + 3), fill=(72, 78, 90, 255))

def chant(t):
    k = CK.kit(); e = extras(); c = k["bg"].copy(); late = t >= K["j5"]
    if not late: CK.draw_title(c, t, K, True, lift=(C.hop(t, K["j3"], 18), C.hop(t, K["j4"], 18), C.hop(t, K["s2"], 18)))
    else: CK.draw_title(c, t, K, False, lift=(C.hop(t, K["j5"], 18), C.hop(t, K["j6"], 18), C.hop(t, K["s3"], 18)))
    draw_belt(c, pos(t) * CK.PITCH + run(t))
    if t < K["j3"] - 0.03:                                       # line 1: three presents land on the belt, one per word, and bounce on the chant; gone before the chenille lands
        for i, key in enumerate(("j1", "j2", "s1")):
            u = t - K[key]
            if u <= 0: continue
            im, (ax, ay), bb = e["big"][i]; kk = C.pop(u) * (1 + 0.05 * sum(math.exp(-(t - h) * 10) for h in (K["j2"], K["s1"]) if K[key] < h <= t)) * C.clamp(1 - (t - (K["j3"] - 0.17)) / 0.13)
            if kk > 0.03: CK.paste_k(c, im, ax, ay, e["bigx"][i] - (bb[0] + bb[2]) / 2 + ax, G, kk)
    for kx, (ta, tb) in enumerate(((K["j3"], K["j4"]), (K["j4"], K["s2"]), (K["s2"], K["w"] - 0.30))):      # line 2: chenille, bigger; it clears before the belt starts
        if ta <= t < tb + (0.14 if kx == 2 else 0):
            u = t - ta; s = 1 - 0.42 * math.exp(-u * 13) * math.cos(u * 17)
            if kx == 2 and t > tb: s *= C.clamp(1 - (t - tb) / 0.14)
            if s > 0.03: e["chen"][kx].draw(c, C.W / 2, 560, scale=s * e["chk"][kx])
    for o in items(t): draw_item(c, o)
    CK.draw_words(c, t, K, done=late)
    return c
def loud(t):
    if K["g"] <= t < K["j5"]: c = CK.tagshot(t, K["g"], K["n"], K["g"] + 1.75, hand=ASIDE); t0 = K["g"]; ivory = False
    else: c = chant(t); t0 = K["j5"] if t >= K["j5"] else TB; ivory = True
    return CK.soft_snow(C.cam(c, t, t0, hits=HITS, push=0.006, sway=0.32), t, ivory)

# ------------------------------------------------------------------ the stop: the real Claude Code terminal, a test run
FS, COLS_, VIEW = 50, 44, 12.3; ASK = "Did we test it?"; T_SEND = 179.40; T_BASH = 179.48; T_RES = C.SPOKEN["never_mind2"][0]      # 179.66
def term_rows(n_typed, sent, bash, res):
    import session as SN
    rows = [("head", 0, [("Claude Code", "fg", True), (" " + SN.CC_VERSION, "dim")]), ("head", 1, [("Fable 5.2 · Claude Ultra", "dim")]), ("head", 2, [("~/north-pole", "dim")]), ("blank",)]
    if sent:
        rows += [("user", ASK), ("blank",)]
        if bash: rows.append(("text", [("⏺", "green"), (" "), ("Bash", "fg", True), ("(npm test)",)]))
        if res: rows.append(("text", [("  ⎿  ", "dim"), ("0 tests ran. 0 failed.",)]))
    rows += [("rule",), ("text", [("❯", "fg", True), (" " + (ASK[:n_typed] if not sent else "")), ("█", "caret")]), ("rule",), ("text", [("  "), ("⏵⏵ auto mode on", "amber"), (" (shift+tab to cycle)", "dim")])]
    return rows
def term(t):
    import session as SN
    sent = t >= T_SEND; n = len(C.typed(ASK, t, TSTOP + 0.04, C.SPOKEN["did_we_test"][1] - 0.10)); key = ("term", n if not sent else -1, sent, t >= T_BASH, t >= T_RES)
    if key not in _S: _S[key] = SN.cc_window(term_rows(n, sent, t >= T_BASH, t >= T_RES), COLS_, FS, view_rows=VIEW)
    return _S[key]
def stage():
    if "stop" in _S: return _S["stop"]
    win, info = term(T1); ww, wh = win.size; wx, wy = (C.W - ww) // 2, 96; rows = info["rows"]                    # rows: head x3, blank, user, blank, bash, result, rule, prompt, rule, auto
    c, prof, pb = CK.stop_stage(seed=9, parcel_at=1808, parcel_s=112, parcel_state=1, avoid=[(wx - 40, 0, wx + ww + 40, C.H)], nflakes=9)
    from session import drop_shadow
    drop_shadow(c, (wx, wy, wx + ww, wy + wh))
    res = rows[7]; bash = rows[6]; text_end = wx + info["padX"] + info["cw"] * len("  ⎿  0 tests ran. 0 failed."); right = wx + ww - info["padX"]
    mw = 400; mk = CK.stamp_mark("SHIPPED", mw); mcx = (text_end + right) / 2 + 10; mcy = wy + (bash[0] + res[1]) / 2 - 6
    _S["stop"] = dict(bg=c, wxy=(wx, wy), wbox=(wx, wy, wx + ww, wy + wh), info=info, mark=(mcx, mcy), mw=mw, parcel=pb, text_end=text_end, right=right); return _S["stop"]
def stop(t):
    s = stage(); c = s["bg"].copy(); win, info = term(t); P.paste(c, win, *s["wxy"])
    CK.stamp_on(c, t, HIT, s["mark"][0], s["mark"][1], w=s["mw"], from_=(380, -760), to=(460, -820))
    img = C.cam(c, t, TSTOP, hits=[HIT], push=0.0, sway=0.0, kick=0.020)
    return C.snow(img, t, n=28, seed=5, strength=0.8, speed=0.45, big=False)

def render(t):
    if t < TB:                                                   # same window as the stocking: a quick push-wipe, the new picture comes in from the left
        new = loud(t); old = ext.scene_frame("s10_stocking", T0 - 1 / 30); x = int(round(C.W * C.ease(C.prog(t, T0, TB - T0 - 0.04)))); out = Image.new("RGB", (C.W, C.H))
        out.paste(old, (x, 0)); out.paste(new, (x - C.W, 0)); return out
    if t < TSTOP: return loud(t)
    return stop(t)

def checks():
    k = CK.kit(); e = extras(); c = chant(K["sh"] + 0.3)
    def note(ok, s): P.CHECKS.append(f"{'PASS' if ok else 'FAIL'}  {s}")
    tb = CK.draw_title(k["bg"].copy(), 0, K, False); wb = CK.draw_words(k["bg"].copy(), 0, K, done=True); it = items(K["sh"] + 0.3)
    C.check("s10b chant: 'jingle! jingle! ship it!' as one block on the frame axis", (tb[0][0], min(b[1] for b in tb), tb[2][2], max(b[3] for b in tb)), (0, 0, C.W, C.H))
    C.check("s10b conveyor: the visible group at the four stations on the frame axis", (it[0]["x"] - it[0]["w"] / 2, 400, it[-1]["x"] + it[-1]["w"] / 2, G), (0, 0, C.W, C.H), tol=0.5)
    for i in range(4): C.check(f"s10b conveyor: '{CK.WORDS[i]}' on the axis of station {i + 1}", wb[i], (k["axes"][i] - 320, 0, k["axes"][i] + 320, C.H))
    C.check("s10b conveyor: the four words as one row on the frame axis", (wb[0][0], min(b[1] for b in wb), wb[3][2], max(b[3] for b in wb)), (0, 0, C.W, C.H), tol=0.5)
    for i, s in enumerate(e["chen"]): note(s.w * e["chk"][i] <= 1500 + 1, f"s10b chenille line {i + 1}: {s.w * e['chk'][i]:.0f} px wide x {s.h * e['chk'][i]:.0f} px tall (chant 1: 220 px capitals), centred on the frame axis by its ink box")
    bx = [(e["bigx"][i] - (b[2] - b[0]) / 2, e["bigx"][i] + (b[2] - b[0]) / 2) for i, (_, _, b) in enumerate(e["big"])]; srt = sorted(bx)
    note(min(srt[1][0] - srt[0][1], srt[2][0] - srt[1][1]) >= 30 and abs((srt[0][0]) - (C.W - srt[2][1])) <= 2, f"s10b line 1: three presents on the belt, gaps {srt[1][0] - srt[0][1]:.0f} / {srt[2][0] - srt[1][1]:.0f} px, margins {srt[0][0]:.0f} / {C.W - srt[2][1]:.0f} px")
    # nothing passes through anything: every frame of the belt, the smallest clear gap between neighbours
    worst = (1e9, 0)
    for f in range(int(round((K["w"] - 0.3) * C.FPS)), int(round(TSTOP * C.FPS))):
        t = f / C.FPS
        if K["g"] <= t < K["j5"]: continue
        its = items(t)
        for a, b in zip(its, its[1:]):
            gap = (b["x"] - b["w"] * b["k"] / 2) - (a["x"] + a["w"] * a["k"] / 2)
            if gap < worst[0]: worst = (gap, t)
    note(worst[0] >= 8, f"s10b conveyor: smallest clear gap between neighbours on the belt over every frame: {worst[0]:.0f} px (at {worst[1]:.2f} s); everything only ever moves right")
    last = items(TSTOP - 1 / C.FPS); note(not [o for o in last if o["x"] - o["w"] / 2 < C.W], f"s10b conveyor: the belt is empty at the cut to the stop ({len(last)} sleighs still past the frame edge)")
    note(True, f"s10b cuts: to the tag at {K['g']:.2f} s (onset of 'gift'), back at {K['j5']:.2f} s (onset of 'jingle'), to the stop at {TSTOP:.2f} s (onset of 'Did we test it?'); belt steps end on {[round(s, 2) for s in ST]}")
    tk = CK.tagkit(hand=ASIDE); C.check("s10b tag: the handwritten aside on the tag axis", tk["hb"], tk["TAG"]); note(tk["fs"] >= 49, f"s10b tag: aside '{ASIDE}' in handwriting {tk['fs']} px")
    s = stage(); c3 = stop(T1 - 0.5); wb_ = s["wbox"]; C.check("s10b stop: the terminal window on the frame axis", wb_, (0, 0, C.W, C.H))
    mk = CK.stamp_mark("SHIPPED", s["mw"]); mb = (s["mark"][0] - mk.width / 2, s["mark"][1] - mk.height / 2, s["mark"][0] + mk.width / 2, s["mark"][1] + mk.height / 2)
    note(mb[0] >= s["text_end"] + 8 and mb[2] <= wb_[2] - 12, f"s10b stop: the stamp sits in the clear right part of the window: {mb[0] - s['text_end']:.0f} px after the end of '0 tests ran. 0 failed.', {wb_[2] - mb[2]:.0f} px inside the window edge")
    note(mk.info["cap"] >= 49, f"s10b stop: terminal type {FS} px on a {s['info']['lh']:.0f} px line (1/{1080 / FS:.1f} of the frame), {COLS_} columns; SHIPPED capitals {mk.info['cap']:.0f} px; window {wb_[2] - wb_[0]}x{wb_[3] - wb_[1]} px, top margin {wb_[1]} px")
    C.save_checks("s10b_chant2"); return c, c3
if __name__ == "__main__":
    a, c3 = checks(); a.save(C.HERE + "/_s10b_chant.png"); c3.save(C.HERE + "/_s10b_stop.png")
