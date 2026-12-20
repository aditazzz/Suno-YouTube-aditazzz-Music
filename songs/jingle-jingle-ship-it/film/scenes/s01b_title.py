"""12.30-25.70 s. Back outside in the quiet (the bar has just snapped): out of window 1 to the whole building under its title; the windows
count 1..12 on the sleigh-bell build-up (17.0-18.7); on the kick (18.78) the camera goes through window 2 into the ivory: the TITLE NUMBER,
four loud bars: jingle / jingle / ship it, the small red present lands as its full stop; her wish in her handwriting; then it clears for the list."""
import math
import core as C, pipe as P, ext, parcel as PC
from PIL import Image, ImageDraw
T0, TK, T1 = 12.30, 18.78, 25.70
BT = C.beats_in(18.70, 26.0)                 # 18.78, 19.25, 19.69, 20.13 | 20.57 ... (bars of four from the kick)
BELLS = [17.00 + 0.152 * k for k in range(12)]
SHOTS = [("out of window 1, the building in the quiet", T0, 17.0), ("the windows count to twelve, through window 2", 17.0, TK), ("the title number", TK, T1)]
WISH = "all I want for Christmas is another Claude subscription"
_S = {}
def S():
    if not _S:
        _S["j1"] = C.word("jingle", 120, seed=41, on_light=True, colors=("red", "green", "blue", "lilac", "red", "orange")); _S["j2"] = C.word("jingle", 120, seed=47, on_light=True, colors=("blue", "lilac", "green", "red", "orange", "green"))
        _S["sh"] = C.word("ship", 120, seed=53, on_light=True, colors=("green", "red", "lilac", "blue")); _S["it"] = C.word("it", 120, seed=59, on_light=True, colors=("orange", "red"))
        _S["par"] = PC.hero_present(400);          # r2 (her f702 note): set3d's hero present, bigger, its tag lettered to: me / from: me
        _S["wish"], _S["wish_xh"] = C.fit_word(WISH.lower(), 1640, 35, seed=71, on_light=True, colors=("green",), thick=0.118)
    return _S
L1Y, L2Y, GAP, WY = 300, 756, 90, 968            # baselines of the two lines
def layout():
    s = S(); (p1, p2), _ = C.line_of([s["j1"], s["j2"]], C.W / 2, L1Y, GAP)
    im, (ax, ay), bb = s["par"]; pw = bb[2] - bb[0]; tot = s["sh"].w + 70 + s["it"].w + 60 + pw; x = C.W / 2 - tot / 2
    ps = (x + s["sh"].w / 2, L2Y); x += s["sh"].w + 70; pi = (x + s["it"].w / 2, L2Y); x += s["it"].w + 60; pp = (x + pw / 2, L2Y + 6)
    return p1, p2, ps, pi, pp
def title_number(t):
    s = S(); c = C.ground("ivory", seed=2); p1, p2, ps, pi, pp = layout(); b = BT
    out_u = C.ease_in(C.prog(t, b[14], 0.42), 2.2); lift = -1300 * out_u                                # the lockup leaves upward on the last half bar
    hopk = lambda k: sum(C.hop(t, bb_, 14, 0.26) for i, bb_ in enumerate(b[5:14]) if i % 2 == k)       # the lines take turns hopping on the beat
    boxes = []
    for key, pos, on, dur, k in (("j1", p1, b[0], 0.46, 0), ("j2", p2, b[2], 0.46, 1), ("sh", ps, b[4], 0.36, 0), ("it", pi, b[5], 0.22, 1)):
        bx = s[key].draw(c, pos[0], pos[1] - (hopk(k) if t > on + dur else 0) + lift, p=C.prog(t, on, dur), anchor="base")
        if bx: boxes.append(bx)
    # the present drops in as the full stop (lands on beat 8), then hops with the lines; at the end it stays behind and hops off to the corner
    im, (ax, ay), bb = s["par"]; land = b[7]; u = t - (land - 0.34)
    if u > 0:
        if t < land: y = pp[1] - 900 * (1 - C.ease_in(u / 0.34, 2)); k = 1.0
        else: y = pp[1] - 46 * abs(math.sin((t - land) * 9)) * math.exp(-(t - land) * 5) - hopk(1) * 0.8; k = 1.0
        x = pp[0]
        if t > b[14]:                                       # hop to the bottom-left corner, where it waits beside the list
            v = C.ease(C.prog(t, b[14], 0.50)); x = C.lerp(pp[0], 190, v); y = C.lerp(pp[1], 1036, v) - 220 * math.sin(math.pi * v); k = C.lerp(1.0, 0.78, v)          # r2: it waits beside the list at 78% (312 px tall)
        im2 = im if k == 1.0 else im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); P.paste(c, im2, int(x - (bb[0] + bb[2]) / 2 * k), int(y - ay * k))
    # her wish, piped small in one colour, on bar 3; it leaves with the lockup
    if t >= b[8] and out_u < 1: s["wish"].draw(c, C.W / 2, WY + lift * 1.7, p=C.prog(t, b[8], 1.5))
    C.flakefall(c, t, n=10, seed=4, avoid=[(150, 60, 1770, 1010)])
    return C.cam(c, t, TK, hits=b[:14], push=0.004)
def render(t):
    if t >= TK: return title_number(t)
    plate = C._plate_cfg() is not None; bld, wins = C.building(title=not plate); cal = C.framing("cal"); T_OUT, T_IN = 13.45, 17.80
    if t < T_OUT:                                           # out of window 1, back to the twelve windows
        out = C.through_window(bld, wins[0], ext.scene_frame("s01_letter", T0 - 0.04), 1 - C.ease_out(C.prog(t, T0, T_OUT - T0), 2.4), reveal=0.08, start=cal)
    else:
        dim = C.ease(C.prog(t, 15.9, 0.9))                                                                # the windows dim, then count 1..12 on the bells
        fl = {i: (C.pulse(t, [BELLS[i]], 6) * 1.0 + (0.0 if t >= BELLS[i] else -0.55 * dim)) for i in range(12)}
        bld = ext.flash(bld, wins, fl, colors=ext.WCOL)
        rect = ext.shrink(cal, 1 - 0.03 * C.prog(t, T_OUT, T_IN - T_OUT))                                 # a slow push while it is quiet
        if t < T_IN: out = C.crop_rect(bld, rect)
        else: out = C.through_window(bld, wins[1], title_number(TK), C.prog(t, T_IN, TK - T_IN) ** 1.5, start=rect)
    return C.snow(out, t, n=80, seed=1, fluffy=True)
def checks():
    s = S(); c = C.ground("ivory", seed=2); p1, p2, ps, pi, pp = layout(); im, (ax, ay), bb = s["par"]
    b1 = s["j1"].draw(c, *p1, anchor="base"); b2 = s["j2"].draw(c, *p2, anchor="base"); b3 = s["sh"].draw(c, *ps, anchor="base"); b4 = s["it"].draw(c, *pi, anchor="base")
    pb = (pp[0] - (bb[2] - bb[0]) / 2, pp[1] - (ay - bb[1]), pp[0] + (bb[2] - bb[0]) / 2, pp[1] + (bb[3] - ay))
    C.check("s01b title number: 'jingle jingle' as one line on the frame axis", (b1[0], min(b1[1], b2[1]), b2[2], max(b1[3], b2[3])), (0, 0, C.W, C.H))
    C.check("s01b title number: 'ship it' + the present as one line on the frame axis", (b3[0], min(b3[1], b4[1], pb[1]), pb[2], max(b3[3], b4[3], pb[3])), (0, 0, C.W, C.H))
    wb = s["wish"].draw(c, C.W / 2, WY); C.check("s01b title number: her wish (piped, one colour) on the frame axis", wb, (0, 0, C.W, C.H))
    P.CHECKS.append(f"INFO  s01b: the wish is piped at x-height {s['wish_xh']} px, ink {int(wb[2] - wb[0])}x{int(wb[3] - wb[1])} px; gap 'ship it' to the wish {int(wb[1] - max(b3[3], b4[3]))} px; line 1 to line 2 gap {int(min(b3[1], b4[1]) - max(b1[3], b2[3]))} px; bottom margin {int(C.H - wb[3])} px")
    C.save_checks("s01b_title"); return c
if __name__ == "__main__":
    checks().save(C.HERE + "/_s01b_check.png")
