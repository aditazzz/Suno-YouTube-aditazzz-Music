"""Shared by the quiet cast-plate scenes (s04_nice, s06_alter, s09_second, s11_applepay): the shot table, the plate or its grey card, the slow drift.
A shot table row is (start time, plate file or glob (or a list of them) in build/cast_v1, card label, note, drift):
    (54.60, "living_room_b*", "living_room (b)", 'she looks at Claude, hopeful: "Have I been nice?"', (1.00, 1.012, 0.42, 0.45))
drift = (zoom at the start, zoom at the end, focus x, focus y as fractions of the frame), or None to hold dead still.
Until the cast session delivers the plate, the shot is a grey card that says CAST PLATE: <label> and the note; the moment a file matches, it is the picture."""
import os, glob
from PIL import Image
import core as C
_C = {}
def find(spec):
    """the first file in build/cast_v1 that matches spec (a file name, a glob, or a list of them); None if nothing has landed."""
    for s in ([spec] if isinstance(spec, str) else spec):
        hits = sorted(glob.glob(os.path.join(C.CAST, s if s.endswith(".png") else s + ".png")))
        if hits: return hits[0]
    return None
def plate(spec, label, note):
    """-> (RGB 1920x1080, is_real)."""
    f = find(spec); k = (f, label, note)
    if k not in _C:
        if f:
            im = Image.open(f).convert("RGB"); im = im if im.size == (C.W, C.H) else im.resize((C.W, C.H), Image.LANCZOS)
            if os.path.basename(f).startswith("living"): im = letter_calendar(im) if "wide" not in os.path.basename(f) else letter_calendar(im, (649, 229, 732, 253), (649, 256, 732, 343))   # r2: living_wide's own calendar boxes (cast_v2 MANIFEST)
            _C[k] = (im, True)
        else: _C[k] = (C.grey_card(label, note), False)
    return _C[k]
def shot(table, t, t_end):
    """the row on screen at t -> (index, row, its start, its end)."""
    i = max(j for j, r in enumerate(table) if r[0] <= t + 1e-6); return i, table[i], table[i][0], (table[i + 1][0] if i + 1 < len(table) else t_end)
HEADER, PAGE = (686, 95, 808, 129), (685, 134, 807, 260)          # build/cast_v1/MANIFEST.md (living_neutral; the same on every living plate)
def letter_calendar(im, HEADER=HEADER, PAGE=PAGE):          # r2: boxes as arguments (the wide plate's calendar is smaller; offsets scale with it)
    """final (FILM_QA_FIXES 1): the blank wall calendar above the sofa gets her piped lettering: "nice list" on the red header,
    "1. me" and a tick on the page. Built at 4x, scaled down into the boxes, toned to the room's light, pasted on the plate."""
    import numpy as np
    import pipe as P
    k = 4; s_ = (PAGE[2] - PAGE[0]) / 122.0; x0, y0 = HEADER[0], HEADER[1]; Wd, Hd = (PAGE[2] - x0) * k, (PAGE[3] - y0) * k
    lay = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    def put(sp, cx, cy, max_w, max_h):
        sc = min(max_w / sp.w, max_h / sp.h); sp.draw(lay, cx, cy, scale=sc); return (cx - sp.w * sc / 2, cy - sp.h * sc / 2, cx + sp.w * sc / 2, cy + sp.h * sc / 2)
    hcx, hcy = ((HEADER[0] + HEADER[2]) / 2 - x0) * k, ((HEADER[1] + HEADER[3]) / 2 - y0) * k
    put(C.word("nice list", 90, seed=5, on_light=False, colors=["white", "yellow", "white", "yellow", "white", "yellow", "white", "yellow"]), hcx, hcy, (HEADER[2] - HEADER[0] - 20 * s_) * k, (HEADER[3] - HEADER[1] - 12 * s_) * k)
    pcx = ((PAGE[0] + PAGE[2]) / 2 - x0) * k
    put(C.word("1. me", 90, seed=8, colors=["green", "green", "red", "red"]), pcx, (PAGE[1] + 34 * s_ - y0) * k, (PAGE[2] - PAGE[0] - 44 * s_) * k, 30 * s_ * k)
    tk, (ox, oy) = P.bead_layer([("s", [(0, 40), (22, 66), (74, 0)])], 9, P.PAL["green"], shadow=0.3)
    sc = (34 * s_ * k) / max(tk.width, tk.height); tk = tk.resize((int(tk.width * sc), int(tk.height * sc)), Image.LANCZOS)
    P.paste(lay, tk, int(pcx - tk.width / 2), int((PAGE[1] + 80 * s_ - y0) * k - tk.height / 2))
    lay = lay.resize((PAGE[2] - x0, PAGE[3] - y0), Image.LANCZOS)
    a = np.asarray(lay, np.float32); page = np.asarray(im.crop((PAGE[0] + 10, PAGE[1] + 10, PAGE[2] - 10, PAGE[3] - 10)), np.float32).reshape(-1, 3).mean(0)
    light = np.clip(page / np.array(C.IVORY, np.float32), 0.3, 1.0); a[..., :3] *= light          # the room's light on the page
    lay = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"); out = im.copy(); out.paste(lay, (x0, y0), lay); return out
def cast_frame(row, t, t0, t1):
    """the row's plate (or grey card) with its slow drift at time t -> (RGB image, is_real)."""
    im, real = plate(row[1], row[2], row[3]); dr = row[4]
    if dr: z0, z1, fx, fy = dr; return C.drift(im, C.prog(t, t0, t1 - t0), z0, z1, fx, fy), real
    return im.copy(), real
def cards(table):
    """for the notes: which rows are still grey cards -> [(start, label, note)]."""
    return [(r[0], r[2], r[3]) for r in table if r[1] and not find(r[1])]
