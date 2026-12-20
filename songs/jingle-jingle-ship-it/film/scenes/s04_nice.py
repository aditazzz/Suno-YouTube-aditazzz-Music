"""s04_nice (54.60-67.93 s): the stop. "Have I been nice?" ... "Stay in your lane!" Her living room, by the tree: cast plates, cut on the lines.
Until the cast session delivers living_room, every shot is a grey card that names the pose (film_v5/stops.py). ONE cutaway, on "ChatGPT.":
a night-blue card in the approved outro_ho.png look ("my therapist:" small in mono, "chatgpt." piped big), or the optional plate of the
white robot on a couch with a notepad if it ever lands.

TO DROP THE PLATES IN: edit SHOTS (the file name or glob of each pose, from build/cast_v1/MANIFEST.md). Nothing else.

  python render.py still 65.6        JJ_J=5 python render.py scene s04_nice        python scenes/s04_nice.py checks
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw
import core as C, pipe as P, stops as ST

T0, T1 = 54.60, 67.93
A, B_, C_, D_, E_ = (["living_room_a*", "living*neutral*"], ["living_room_b*", "living*hope*"], ["living_room_c*", "living*deadpan*"],
                     ["living_room_d*", "living*hug*"], ["living_room_e*", "living*point*"])
THERAPIST = ["therapist*", "white_robot*", "couch*"]          # the optional plate 9; None of these exist -> the night-blue card
# start (measured on the mix and the vocal stem), plate, card label, note (pose + the line), drift (z0, z1, focus x, focus y)
SHOTS = [
    (54.60, B_, "living_room (b)", 'she looks at Claude, hopeful: "Have I been nice?"',                  (1.000, 1.010, 0.40, 0.45)),
    (55.74, C_, "living_room (c)", 'Claude looks at her, deadpan: "You have!"',                           (1.000, 1.006, 0.60, 0.45)),
    (56.42, ["living_wide*"] + B_, "living_room (b)", 'she looks at Claude, hopeful: "Have I been naughty?" (r2: the wider shot with Cooper in the presents, her f1692 note, if set3d delivers living_wide)', (1.010, 1.018, 0.40, 0.45)),
    (57.32, C_, "living_room (c)", 'Claude, deadpan: "When would you have had time? You\'re in a codependent…"', (1.006, 1.030, 0.60, 0.45)),
    (60.34, D_, "living_room (d)", 'she hugs him: "…situationship. With me." / "True."',                 (1.000, 1.012, 0.50, 0.50)),
    (61.58, B_, "living_room (b)", 'she looks at Claude: "Can you help me fix that next year?"',          (1.018, 1.030, 0.40, 0.45)),
    (63.08, C_, "living_room (c)", 'Claude, deadpan: "I\'d recommend a therapist."',                      (1.000, 1.012, 0.60, 0.45)),
    (64.34, A,  "living_room (a)", 'both to camera, neutral: "I have one."',                              None),
    (64.74, THERAPIST, "therapist cutaway", "CUTAWAY",                                                    (1.000, 1.020, 0.50, 0.45)),
    (66.00, C_, "living_room (c)", 'Claude, deadpan: "...How\'s that going?"',                            None),
    (66.66, E_, "living_room (e)", 'she points at him: "Stay in your lane!"',                             (1.000, 1.020, 0.45, 0.45)),
]
SETTLED = [55.2, 59.0, 61.0, 64.5, 65.95, 66.3, 67.5]
T_CHAT = (64.78, 65.80)                                        # "Chat-G-P-T." (syllables at 64.78, 65.02, 65.32 on the mix)

# ------------------------------------------------------------------ the cutaway card
def _s04_card_bg():
    im = P.backdrop("night", seed=21, centre=(0.5, 0.46)).convert("RGB"); P.sugar_snow(im, y=1004, seed=23)
    for i, (fx, fy, fsz) in enumerate([(170, 210, 38), (1748, 180, 32), (1580, 110, 22), (110, 640, 26), (1822, 620, 30), (420, 880, 24), (1500, 884, 28)]):
        fk = P.flake(fsz, seed=120 + i); P.paste(im, fk, fx - fk.width // 2, fy - fk.height // 2)
    try:
        import parcel as PC; PC.tiny_present(im, 250, 1040, 62)
    except Exception as e: print("s04_nice: hidden present skipped:", e, flush=True)
    return im
LABEL = "my therapist:"
def card(t, measure=None):
    im = C.snow(P.cached(_s04_card_bg).copy(), t, n=46, seed=6, strength=0.7)                    # the snow falls behind the words
    w, xh = C.fit_word("chatgpt.", 1240, 190, seed=17, on_light=False); f = C.mono(54); bb = f.getbbox(LABEL); lh = bb[3] - bb[1]; gap = 70
    total = lh + gap + w.h; sky = (0, 0, C.W, 964); top = (sky[1] + sky[3]) / 2 - total / 2
    d = ImageDraw.Draw(im); lx = C.W / 2 - (bb[0] + bb[2]) / 2; d.text((lx, top - bb[1]), LABEL, font=f, fill=(228, 234, 246)); lb = (lx + bb[0], top, lx + bb[2], top + lh)
    wb = w.draw(im, C.W / 2, top + lh + gap + w.h / 2, p=C.prog(t, T_CHAT[0], T_CHAT[1] - T_CHAT[0]))
    if measure is not None: measure.update(label=lb, word=(C.W / 2 - w.w / 2, top + lh + gap, C.W / 2 + w.w / 2, top + lh + gap + w.h), sky=sky, xh=xh)
    return im

def render(t):
    i, row, a, b = ST.shot(SHOTS, t, T1)
    if row[3] == "CUTAWAY" and not ST.find(row[1]): return C.drift(card(t), C.prog(t, a, b - a), *row[4])
    f = ST.find(row[1])
    if f and "living_wide" in os.path.basename(f):                 # r2: the wide shot, Cooper's tail wags (set3d's four crops, 0 1 2 3 2 1 at 11 fps)
        im, real = ST.plate(row[1], row[2], row[3]); k = (0, 1, 2, 3, 2, 1)[int(math.floor(t * 11)) % 6]; w = os.path.join(C.CAST, f"living_wide_wag{k}.png")
        if os.path.exists(w):
            im = im.copy(); im.paste(Image.open(w).convert("RGB"), (1013, 741))
        dr = row[4]; return C.drift(im, C.prog(t, a, b - a), *dr) if dr else im
    return ST.cast_frame(row, t, a, b)[0]

def checks():
    P.CHECKS.clear(); m = {}; card(65.95, m); hit = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    C.check("s04 cutaway: 'my therapist:' on the frame axis", m["label"], (0, 0, C.W, C.H)); C.check("s04 cutaway: 'chatgpt.' on the frame axis", m["word"], (0, 0, C.W, C.H))
    C.check("s04 cutaway: both lines as one block, centred in the sky above the snow", (min(m["label"][0], m["word"][0]), m["label"][1], max(m["label"][2], m["word"][2]), m["word"][3]), m["sky"], axis="xy")
    P.CHECKS.append(f"{'PASS' if not hit(m['label'], m['word']) and m['word'][1] - m['label'][3] >= 30 else 'FAIL'}  s04 cutaway: the label is clear of the piped word by {m['word'][1] - m['label'][3]:.0f} px")
    P.CHECKS.append(f"INFO  s04 cutaway: label 54 px mono; piped x-height {m['xh']} px ('chatgpt.' {m['word'][2] - m['word'][0]:.0f}x{m['word'][3] - m['word'][1]:.0f} px); on-screen copy: my therapist: / chatgpt.")
    gc = ST.cards(SHOTS); P.CHECKS.append(f"INFO  s04: {len(SHOTS)} shots, {len(gc)} still on grey cards (or the 2D cutaway): " + "; ".join(f"{a:.2f} {l}" for a, l, n in gc))
    drifts = [abs(r[4][1] - r[4][0]) for r in SHOTS if r[4]]; P.CHECKS.append(f"{'PASS' if max(drifts) <= 0.04 else 'FAIL'}  s04: the largest push in a shot is {max(drifts) * 100:.1f}% (limit 4%)")
    C.save_checks("s04_nice")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
