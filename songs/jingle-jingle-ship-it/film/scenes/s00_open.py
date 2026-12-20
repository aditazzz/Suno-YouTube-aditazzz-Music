"""Cold open, 0.00-3.00 s. The first frame is her building at blue hour, the whole street in the snow (the cast plate: the Rate Limited
building with the SHIP IT! roof sign, twelve windows lit). 'jingle jingle ship it' pipes big across the sky in the first second as the sleigh
bells start. "Hey Claude?" (1.46) / "Yes?" (2.50) are heard as the camera pushes in to window 1 and through it into the terminal (s01_letter)."""
import core as C, pipe as P, ext
SHOTS = [("the building, the title pipes across the sky, push in to window 1", 0.0, 3.0)]
T1 = 3.0; T_PUSH = 2.20          # final: the push starts later (was 1.45) so the title card reads; it overlaps "Hey Claude?" (1.46) as her note allows
# final (FILM_QA_FIXES 7): the title card. 'jingle jingle ship it' (lettering B) part-piped on the first frame, whole by 1.1 s; 'aditazzz' under it at
# 45% of its x-height, each letter its own colour, piped 1.15-1.75 s; one block centred in the sky (world px of the 4K plate), 4%+ headroom, clear of the roof sign.
TXH = 134; AXH = round(TXH * 0.45); GAP = 30; BLOCK_TOP = 94
ACOLS = ["red", "yellow", "lilac", "orange", "blue", "white", (236, 112, 164), "green"]
_T = {}
def card():
    if "c" not in _T:
        _, seed, _ = C.title_spec(); ti = C.word("jingle jingle ship it", TXH, seed=seed, on_light=False); ad = C.word("aditazzz", AXH, seed=11, on_light=False, colors=ACOLS)
        _T["c"] = (ti, ad, BLOCK_TOP + ti.h / 2, BLOCK_TOP + ti.h + GAP + ad.h / 2)
    return _T["c"]
def draw_card(bld, t):
    ti, ad, ty, ay = card(); a = 1 - C.prog(t, T_PUSH, 0.24); cx = bld.width / 2
    if a <= 0: return None, None
    b1 = ti.draw(bld, cx, ty, p=0.12 + 0.88 * C.prog(t, 0.0, 1.10), alpha=a)
    b2 = ad.draw(bld, cx, ay, p=C.prog(t, 1.15, 0.60), alpha=a)
    return b1, b2
def start_rect(t):
    """the opening framing: the whole plate (stand-in building: the sky and the top two rows), creeping in a little before the push."""
    w = C.framing("wide") if C._plate_cfg() else (249, 0, 1671, 800); return ext.shrink(w, 1 - 0.012 * min(t, T_PUSH) / T_PUSH) if C._plate_cfg() else w
def render(t):
    bld, wins = C.building(title=False); draw_card(bld, t)                                                       # the title card, gone before the push crops it
    bld = ext.flash(bld, wins, {0: 0.8 * (C.pulse(t, [1.46, 1.70], 5) + C.pulse(t, [2.50], 6))})              # her window answers when they speak
    inner = ext.scene_frame("s01_letter", T1); u = 0.0 if t < T_PUSH else ((t - T_PUSH) / (T1 - T_PUSH)) ** 2.3
    out = C.through_window(bld, wins[0], inner, u, reveal=0.10, start=start_rect(t))
    return C.snow(out, t, n=80, seed=1, fluffy=True)
def checks():
    bld, wins = C.building(title=False); title = C.title_sprite(); g = C.geom(); r = start_rect(0)
    b = title.draw(bld, bld.width / 2, C.title_spec()[2]); C.check("s00: title 'jingle jingle ship it' on the axis of the opening framing", b, r)
    P.CHECKS.append(f"{'PASS' if b[1] >= r[1] + 16 and b[3] <= g['roof_y'] - 30 * g['unit'] and b[0] > r[0] + 40 and b[2] < r[2] - 40 else 'FAIL'}  s00: title sits in the sky, inside the opening framing and clear of the roof sign (title x {int(b[0])}-{int(b[2])}, y {int(b[1])}-{int(b[3])}; framing x {int(r[0])}-{int(r[2])}; roof y {g['roof_y']})")
    P.CHECKS.append(f"INFO  s00: on screen the title's letters are {int((b[3] - b[1]) * C.W / (r[2] - r[0]))} px tall and the title is {int((b[2] - b[0]) * C.W / (r[2] - r[0]))} px wide (1920 frame)")
    C.save_checks("s00_open")
