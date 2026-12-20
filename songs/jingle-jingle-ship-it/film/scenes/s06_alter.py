"""s06_alter (86.40-93.60 s): "One for me, and one for my alter ego / You've met her. / She has a slop empire to build!"
The alter_ego cast plate is the picture: her in the bow sweater and her alter ego (pink bob, leather jacket, thigh-high boots) by the mantel,
stockings ME and ALSO ME. "You've met her." is a STOP: a cut to the nod variant, dead still. Grey cards until the plate lands
(build/hero_v4/alter_ego.png is NOT used: the chat did not accept it).

TO DROP THE PLATES IN: edit SHOTS (file names from build/cast_v1/MANIFEST.md) and the three lettering anchors under it (plate pixels, in the
plate's clear area, from the manifest's boxes). Set an anchor to None to leave that lettering out.

  python render.py still 93.3        JJ_J=5 python render.py scene s06_alter        python scenes/s06_alter.py checks
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw
import core as C, pipe as P, stops as ST

T0, T1 = 86.40, 93.60
MAIN, NOD = ["alter_ego.png", "alter_ego_a*", "alter_ego_main*"], ["alter_ego_nod*", "alter_ego_b*", "alter_ego*nod*"]
FX, FY = 0.50, 0.45                                           # the push is about this point in every shot, so lettering stays put across the cuts
SHOTS = [
    (86.40, MAIN, "alter_ego",       'her (bow sweater, the present) and her alter ego (pink bob, leather) by the mantel', (1.000, 1.030, FX, FY)),
    (90.34, NOD,  "alter_ego (nod)", 'STOP. "You\'ve met her.": the alter ego gives the camera a small nod. Dead still.',   (1.030, 1.030, FX, FY)),
    (91.40, MAIN, "alter_ego",       '"She has a slop empire to build!"',                                                   (1.030, 1.044, FX, FY)),
]
# lettering anchors in PLATE pixels. PROVISIONAL (grey card): replace with points in the plate's clear area once MANIFEST.md lists its boxes.
PROVISIONAL = False   # film3 15:15: anchors from MANIFEST section 3 (alter_ego / alter_ego_b). FIXES1 16:45: new plates (full figure, 45 mm): me / also me moved to the centres of the new side clear areas (258..660 and 1258..1667 x 232..348)
ME_AT = (459, 290)  # film3: in the clear wall left of her head (25..562 x 264..418): the beat needs it (5 s of a still plate otherwise)            # centre of "me", above her head              (pipes on "me", 87.20)
ALSO_AT = (1620, 301) if 'cast_r2' not in C.CAST and 'cast_v2' not in C.CAST else (1165, 150)  # r2: on the v2 plate the tree stands there: in the clear top band (600..1330 x 0..205) above the alter ego; centre of "also me", above the alter ego    (pipes on "ego", 89.68)
EMPIRE_AT = None; EMP_XH = 58   # r2: "slop empire" is its own shot now (scenes/slop_empire.py from 91.44); was (1230, 170)  # in the clear wall above their heads (0..213); her pom-pom tops out at y 216         # centre of "slop empire" (baseline row)      ("slop" 91.92, "empire" 92.48); "est. tonight" under it at 92.96
ON_LIGHT = False               # True if the plate's clear area is a light wall (then no white letters)
T_ME, T_ALSO, T_SLOP, T_EMPIRE, T_EST = 87.20, 89.68, 91.92, 92.48, 92.96
SETTLED = [88.5, 90.2, 91.0, 93.4]
EST = ""   # film3 15:40: dropped: under the push it would sit on the alter ego's head, and the words needed the room to clear the frame top

def zoom_at(t):
    i, row, a, b = ST.shot(SHOTS, t, T1); z0, z1 = row[4][0], row[4][1]; return C.lerp(z0, z1, C.prog(t, a, b - a))
def scr(pt, z): return ((pt[0] - FX * C.W) * z + FX * C.W, (pt[1] - FY * C.H) * z + FY * C.H)
def lettering(im, t, measure=None):
    z = zoom_at(t); out = {}
    if ME_AT:
        w = C.word("me", 62, seed=11, on_light=ON_LIGHT, colors=("red", "green")); x, y = scr(ME_AT, z); out["me"] = w.draw(im, x, y, p=C.prog(t, T_ME, 0.30))
    if ALSO_AT:
        w = C.word("also me", 62, seed=14, on_light=ON_LIGHT, colors=("lilac", "blue", "red", "green", "lilac", "blue")); x, y = scr(ALSO_AT, z); out["also me"] = w.draw(im, x, y, p=C.prog(t, T_ALSO, 0.50))
    if EMPIRE_AT and t >= T_SLOP:
        ws = [C.word("slop", EMP_XH, seed=22, on_light=ON_LIGHT), C.word("empire", EMP_XH, seed=27, on_light=ON_LIGHT)]; x, y = scr(EMPIRE_AT, z)
        pos, (bx0, bx1) = C.line_of(ws, x, y, 40); b1 = ws[0].draw(im, pos[0][0], pos[0][1], p=C.prog(t, T_SLOP, 0.42), anchor="base"); b2 = ws[1].draw(im, pos[1][0], pos[1][1], p=C.prog(t, T_EMPIRE, 0.46), anchor="base")
        full = [(cx - w.w / 2, cy - (w.base - w.ink[1]), cx + w.w / 2, cy + (w.ink[3] - w.base)) for w, (cx, cy) in zip(ws, pos)]; out["slop empire"] = (full[0][0], min(f[1] for f in full), full[1][2], max(f[3] for f in full))
        out["axis"] = x
        if not EST: return measure.update(out) if measure is not None else None
        f = C.mono(50); bb = f.getbbox(EST); ly = out["slop empire"][3] + 18; lx = x - (bb[0] + bb[2]) / 2; out["est"] = (lx + bb[0], ly, lx + bb[2], ly + bb[3] - bb[1]); out["axis"] = x
        if t >= T_EST: ImageDraw.Draw(im).text((lx, ly - bb[1]), C.typed(EST, t, T_EST, T_EST + 0.30), font=f, fill=(228, 234, 246) if not ON_LIGHT else C.INK)
    if measure is not None: measure.update(out)

T_EMPIRE_SHOT = 91.44          # r2 (her f2800 note): "She has a slop empire to build!" is its own shot: the empire built of her YouTube thumbnails
def render(t):
    if t >= T_EMPIRE_SHOT:
        import slop_empire; return slop_empire.render(t)
    i, row, a, b = ST.shot(SHOTS, t, T1); im, real = ST.plate(row[1], row[2], row[3]); im = with_fire(im, t)
    dr = row[4]; im = C.drift(im, C.prog(t, a, b - a), *dr) if dr else im.copy(); lettering(im, t); return im
_FIRE = {}
def with_fire(im, t):
    """r2: set3d's fire loop (build/cast_v2/alter_ego_fire: 16 crops of the plate, 12 fps, seamless) pasted at its crop, under the drift."""
    d = os.path.join(C.CAST, "alter_ego_fire")
    if not os.path.isdir(d): return im
    if "cfg" not in _FIRE:
        import json; _FIRE["cfg"] = json.load(open(os.path.join(d, "loop.json"))); _FIRE["fr"] = {}
    cfg = _FIRE["cfg"]; k = int(math.floor(t * cfg["fps"])) % cfg["frames"]
    if k not in _FIRE["fr"]: _FIRE["fr"][k] = Image.open(os.path.join(d, f"fire_{k:02d}.png")).convert("RGB")
    im = im.copy(); im.paste(_FIRE["fr"][k], tuple(cfg["crop"][:2])); return im

def checks():
    P.CHECKS.clear(); m = {}; lettering(Image.new("RGB", (C.W, C.H)), 93.5, m); hit = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
    if "slop empire" in m:
        ax = m["axis"]; C.check("s06: 'slop empire' centred on its anchor", m["slop empire"], (ax - 900, 0, ax + 900, C.H)); (C.check("s06: 'est. tonight' centred under 'slop empire'", m["est"], (m["slop empire"][0], m["est"][1], m["slop empire"][2], m["est"][3])) if "est" in m else None)
    boxes = {k: v for k, v in m.items() if k != "axis" and v}
    inside = all(b[0] >= 40 and b[1] >= 40 and b[2] <= C.W - 40 and b[3] <= C.H - 40 for b in boxes.values())
    P.CHECKS.append(f"{'PASS' if inside else 'FAIL'}  s06: all lettering at least 40 px inside the frame at the end of the push: " + ", ".join(f"{k} {tuple(int(v) for v in b)}" for k, b in boxes.items()))
    pairs = [(a, b) for a in boxes for b in boxes if a < b and hit(boxes[a], boxes[b])]; P.CHECKS.append(f"{'PASS' if not pairs else 'FAIL'}  s06: lettering blocks overlapping each other: {pairs or 'none'}")
    P.CHECKS.append(f"{'PASS' if max(abs(r[4][1] - r[4][0]) for r in SHOTS) <= 0.04 else 'FAIL'}  s06: the largest push in a shot is {max(abs(r[4][1] - r[4][0]) for r in SHOTS) * 100:.1f}% (limit 4%); the nod shot does not move")
    P.CHECKS.append(f"INFO  s06: lettering anchors are {'PROVISIONAL (grey card): not yet measured against the plate' if PROVISIONAL else 'from the plate manifest'}; 'me' / 'also me' x-height 62 px, 'slop empire' {EMP_XH} px")
    gc = ST.cards(SHOTS); P.CHECKS.append(f"INFO  s06: {len(SHOTS)} shots, {len(gc)} still on grey cards: " + "; ".join(f"{a:.2f} {l}" for a, l, n in gc))
    P.CHECKS.append("INFO  s06: on-screen copy: me / also me / slop empire (plus ME / ALSO ME on the plate's stockings)")
    C.save_checks("s06_alter")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "checks": checks()
