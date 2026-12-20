"""The plain stand-in for a scene that has not been built yet: the right ground, the window number, the scene's title, the lyric lines on their onsets."""
import core as C, pipe as P, timeline as TL
from PIL import ImageDraw
def render(t):
    sid, t0, t1, title, gk, win = TL.scene_at(t)
    c = C.ground(gk, seed=3); d = ImageDraw.Draw(c); light = gk == "ivory"
    if win:
        w = C.word(str(win), 150, seed=win, on_light=light); w.draw(c, 960, 300, p=C.prog(t, t0, 0.5))
    C.text_c(d, 960, 520, title, C.hand(54), C.INK if light else (236, 240, 250))
    C.text_c(d, 960, 600, f"(stub: {sid})", C.mono(30), C.GREY if light else (150, 160, 190))
    cur = [l for l in C.LINES if l["s"] <= t < l["e"] + 0.4]
    if cur: C.text_c(d, 960, 820, cur[-1]["text"], C.mono(46), C.INK if light else (236, 240, 250))
    return c if light else C.snow(c, t)
