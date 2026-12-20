"""Frame 6 of the look round: title_sky.png. The city at night in snow; its lit rooms spell JINGLE JINGLE SHIP IT the way the
first film's 256 rooms spelled LOOK WHAT I CAN DO on its cover (songs/lwicd-916/.../web/js/s1/main.js: FONT9 room-font,
letterPixels() line layout; city.js: blue-hour sky, towers with window atlases; make_thumb_v3.py neon(): a tube traced round
each letter). New here: every letter's tube and glow is its own colour, snow on every roof, sill and letter, falling snow with
bokeh, sugar snow along the bottom.
  PY film_v5/title_sky.py            -> build/look_v6/title_sky_v3.png + build/look_v6/checks/title_sky_v3.txt   (v2 is kept as it was: title_sky_work/title_sky_v2_backup.py made it)
  PY film_v5/title_sky.py tiles      -> rebuilds the clean footage set (title_sky_work/clean_tiles.npz + clean_sheet.jpg)
v2 (look round 2): footage is only real film frames with no big type in them (OCR + edge filter, near-duplicates dropped),
no frame twice in one letter; Claude as Santa on his sleigh at the top left (the cast plate, the moment it exists).
For the film (scene 12): plates() gives the city without the title, the lit title, the overlays and every room's sprite + target.
"""
import os, sys, glob, math, subprocess, tempfile
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "title_sky_work")
SONG = os.path.dirname(HERE); OUT = os.path.join(SONG, "build", os.environ.get("JJ_OUT", "look_v6")); STUDIO = os.path.dirname(os.path.dirname(SONG))
W, H, S = 1920, 1080, 2; WW, HH = W * S, H * S
R = np.random.default_rng(1224)

PAL = dict(red=(214, 44, 52), green=(34, 122, 78), lilac=(196, 168, 236), blue=(104, 146, 238), white=(250, 250, 252), orange=(246, 142, 44), yellow=(250, 206, 76))
try:
    sys.path.insert(0, HERE); import pipe as P
    for k in PAL:
        if k in getattr(P, "PAL", {}): PAL[k] = tuple(int(v) for v in P.PAL[k][:3])
except Exception as e:
    P = None


def glowcol(name):
    """the light a letter gives off: its palette colour, lifted so it reads as light on a night sky"""
    c = np.array(PAL[name], np.float32); m = c.max(); lift = {"green": 190, "red": 235, "blue": 245}.get(name, 252)
    return np.clip(c * (lift / m) if m < lift else c, 0, 255) / 255.0


# ------------------------------------------------------------------ the first film's room-font (FONT9), plus J G E S P drawn to match
FONT9 = {
    'L': ['X....', 'X....', 'X....', 'X....', 'X....', 'X....', 'X....', 'X....', 'XXXXX'],
    'H': ['X...X', 'X...X', 'X...X', 'X...X', 'XXXXX', 'X...X', 'X...X', 'X...X', 'X...X'],
    'T': ['XXXXX', '..X..', '..X..', '..X..', '..X..', '..X..', '..X..', '..X..', '..X..'],
    'I': ['XXX', '.X.', '.X.', '.X.', '.X.', '.X.', '.X.', '.X.', 'XXX'],
    'N': ['X...X', 'XX..X', 'X.X.X', 'X.X.X', 'X..XX', 'X...X', 'X...X', 'X...X', 'X...X'],
    'J': ['..XXX', '....X', '....X', '....X', '....X', '....X', 'X...X', 'X...X', '.XXX.'],
    'G': ['.XXX.', 'X...X', 'X....', 'X....', 'X.XXX', 'X...X', 'X...X', 'X...X', '.XXX.'],
    'E': ['XXXXX', 'X....', 'X....', 'X....', 'XXXX.', 'X....', 'X....', 'X....', 'XXXXX'],
    'S': ['.XXX.', 'X...X', 'X....', 'X....', '.XXX.', '....X', '....X', 'X...X', '.XXX.'],
    'P': ['XXXX.', 'X...X', 'X...X', 'X...X', 'XXXX.', 'X....', 'X....', 'X....', 'X....'],
}
LINES = [['JINGLE'], ['JINGLE'], ['SHIP', 'IT']]
COLS = [['red', 'green', 'lilac', 'blue', 'white', 'orange'], ['green', 'lilac', 'blue', 'red', 'yellow', 'white'], ['red', 'green', 'lilac', 'blue', 'white', 'orange']]
PX, PY = 30, 20            # room pitch (1x px). v3: a little smaller than the cover's 33 x 22, to make room for Santa
TOP = 56                   # top of the first line (1x px)
AX = 1280                  # the title's own axis (1x px). Santa (540 px) + a 100 px gap + the title (990 px) are centred on the frame as a group: 145 px of sky left and right
CITY = 1.8                 # the city's scale (v3: fewer, larger buildings, so the windows, the roofs' snow, the strings of lights and the present can be seen)
PRESENT_S = 108            # the present on its roof: parcel.py's wrapped box, 135 px wide at 1920, with its tag
HERO = (845, 250, 900)     # the roof it stands on: a tower of the front row near the centre (x, width, roof y)


def letters():
    """-> [{ch, line, colour, cells: [(x0, y0) 1x px of each room]}] : main.js letterPixels(), three lines"""
    out = []
    lineCols = [sum(sum(len(FONT9[ch][0]) for ch in w) + (len(w) - 1) for w in ws) + 3 * (len(ws) - 1) for ws in LINES]
    for li, ws in enumerate(LINES):
        col = -lineCols[li] / 2; k = 0
        for w in ws:
            for ci, ch in enumerate(w):
                G = FONT9[ch]; gw = len(G[0]); cells = []
                for r, row in enumerate(G):
                    for cc, c in enumerate(row):
                        if c == 'X': cells.append((AX + (col + cc) * PX, TOP + (li * 11 + r) * PY))
                out.append(dict(ch=ch, line=li, colour=COLS[li][k], cells=cells)); k += 1
                col += gw + (1 if ci < len(w) - 1 else 0)
            col += 3
    return out


# ------------------------------------------------------------------ footage for the rooms: frames of her films, no type in them
FILMS = ["rate-limited", "run-it", "you-said-you-needed-space", "ai-slop-city-fable", "prompt-engineer", "algorithm-bleeds-ultraviolet",
         "collective-ego-death", "its-written-one-grain"]            # posted films only (keyframes + their 1 fps sheets); covers, animatics and v3 are out
CLEAN = os.path.join(WORK, "clean_tiles.npz"); PER_FILM = 60; EDGE_MAX = 0.09
BANF = os.path.join(WORK, "ban_hashes.txt")                          # frames struck by eye (md5 of the 160x90 frame): type the OCR missed
PORTRAIT = ["look-what-i-can-do", "asking-for-a-friend"]             # only 9:16 cuts on disk: the middle band of each 1 fps frame
def _ban():
    return set(l.strip() for l in open(BANF) if l.strip() and not l.startswith("#")) if os.path.exists(BANF) else set()


def _big_type(im):
    """True if tesseract reads a word of big type in the frame (letters >= 10% of the frame height)."""
    big = cv2.resize(im, (640, 360), interpolation=cv2.INTER_CUBIC)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f: name = f.name
    cv2.imwrite(name, big)
    try:
        out = subprocess.run(["tesseract", name, "-", "--psm", "11", "tsv"], capture_output=True, text=True, timeout=30).stdout
    except Exception: out = ""
    finally: os.unlink(name)
    for ln in out.splitlines()[1:]:
        p = ln.split("\t")
        if len(p) < 12: continue
        try: conf = float(p[10]); hh = int(p[9])
        except ValueError: continue
        w = "".join(ch for ch in p[11] if ch.isalnum())
        if conf >= 35 and len(w) >= 3 and hh >= 30: return True      # 30 px of 360 = 8% of the frame
        if conf >= 70 and len(w) >= 2 and hh >= 60: return True
    return False


def make_clean():
    from concurrent.futures import ThreadPoolExecutor
    films = []; names = []
    for film in FILMS + PORTRAIT:
        cand = [cv2.imread(f) for f in sorted(glob.glob(os.path.join(WORK, "tiles", film, "*.jpg")))] if film in FILMS else []
        f = os.path.join(STUDIO, "library", "universe", "sheets", film + ".jpg")
        if os.path.exists(f):
            sh = cv2.imread(f)
            if film in PORTRAIT and sh.shape[1] == 1600:                                      # 16 frames per row, 100 px wide: take the 100x56 middle band
                chh = [c for c in (176, 178) if sh.shape[0] % c == 0][0]
                for y in range(0, sh.shape[0] - chh + 1, chh):
                    for x in range(0, 1600, 100):
                        c = sh[y + chh // 2 - 28:y + chh // 2 + 28, x:x + 100]; cand.append(cv2.resize(c, (160, 90), interpolation=cv2.INTER_CUBIC))
            if sh.shape[1] == 1600 and sh.shape[0] % 90 == 0 and sh.shape[0] > 900:          # a 1 fps sheet of the film (16:9, 160x90 cells), not a cover
                for y in range(0, sh.shape[0] - 89, 90):
                    for x in range(0, 1600 - 159, 160): cand.append(sh[y:y + 90, x:x + 160])
        scored = []
        for im in cand:
            if im is None: continue
            if im.shape[:2] != (90, 160): im = cv2.resize(im, (160, 90), interpolation=cv2.INTER_AREA)
            fl = im.astype(np.float32) / 255; lum = fl.mean(axis=2); sat = (fl.max(axis=2) - fl.min(axis=2)).mean()
            edge = np.abs(cv2.Laplacian(lum, cv2.CV_32F)).mean()
            if 0.09 < lum.mean() < 0.70 and lum.std() > 0.055 and (lum > 0.92).mean() < 0.10 and edge < EDGE_MAX:
                scored.append((sat + lum.std() - 14.0 * edge, im))
        scored.sort(key=lambda t: -t[0]); keep = []; th = []
        for _, im in scored:                                                                  # most colourful, calmest first; drop near-duplicates (same shot)
            t = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (16, 9), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            if any(np.abs(t - u).mean() < 0.065 for u in th): continue
            keep.append(im); th.append(t)
            if len(keep) >= PER_FILM * 2: break
        with ThreadPoolExecutor(12) as ex: flags = list(ex.map(_big_type, keep))
        keep = [im for im, fl_ in zip(keep, flags) if not fl_][:PER_FILM]
        print(f"  {film}: {len(cand)} frames -> {len(scored)} pass tone -> {sum(flags)} with big type dropped -> {len(keep)} kept", flush=True)
        films.append(keep); names.append(film)
    arr = np.stack([im for g in films for im in g]); idx = np.array([fi for fi, g in enumerate(films) for _ in g], np.int16)
    np.savez_compressed(CLEAN, tiles=arr, film=idx, names=np.array(names))
    return arr, idx


def footage(raw=False):
    """-> list of (film index, k, 90x160 BGR frame), dealt out film by film so neighbours differ; every frame is in the list once."""
    if not os.path.exists(CLEAN): make_clean()
    z = np.load(CLEAN); arr, idx = z["tiles"], z["film"]; r = np.random.default_rng(77); groups = []
    for fi in range(int(idx.max()) + 1):
        g = [(fi, k, arr[j]) for k, j in enumerate(np.nonzero(idx == fi)[0])]; r.shuffle(g); groups.append(g)
    out = []; i = 0
    while any(groups):
        g = groups[i % len(groups)]
        if g: out.append(g.pop())
        i += 1
    if raw: return out
    import hashlib; ban = _ban()
    return [t for t in out if hashlib.md5(t[2].tobytes()).hexdigest() not in ban]


def clean_sheet(tiles, path, n=None):
    n = n or len(tiles); cols = 20; rows = (n + cols - 1) // cols; sh = np.zeros((rows * 45, cols * 80, 3), np.uint8)
    for i in range(n):
        fi, k, im = tiles[i % len(tiles)]; sh[(i // cols) * 45:(i // cols) * 45 + 45, (i % cols) * 80:(i % cols) * 80 + 80] = cv2.resize(im, (80, 45), interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, sh, [cv2.IMWRITE_JPEG_QUALITY, 86])


def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def over(dst, rgb, a): dst *= (1 - a[..., None]); dst += np.asarray(rgb, np.float32) * a[..., None] if np.ndim(rgb) == 1 else rgb * a[..., None]
def noise1d(n, scale, seed):
    r = np.random.default_rng(seed); k = max(4, int(n / scale) + 3); v = r.random(k).astype(np.float32)
    return np.interp(np.arange(n), np.linspace(0, n, k), v)


def lumpy_cap(M, tmin, tmax, scale, seed):
    """snow lying on every upward-facing edge of mask M (bool, HHxWW): -> (alpha, depth 0 top .. 1 at the contact)"""
    n = M.shape[1]; th = (tmin + (tmax - tmin) * noise1d(n, scale, seed)).astype(np.int32)
    Sn = np.zeros(M.shape, bool); jm = np.full(M.shape, 99, np.int16)
    for j in range(1, tmax + 1):
        hit = np.zeros(M.shape, bool); hit[:-j] = M[j:]; hit &= (th >= j)[None, :] & ~M & ~Sn
        jm[hit] = j; Sn |= hit
    a = blur(Sn.astype(np.float32), 2.2); a = np.clip((a - 0.42) * 6, 0, 1)
    d = np.clip(1 - (jm.astype(np.float32) - 1) / np.maximum(th[None, :] - 1, 1), 0, 1); d[jm == 99] = 0.5
    return a, blur(d, 1.5)


# ------------------------------------------------------------------ Claude as Santa on his sleigh, top left (the cast plate)
SANTA_BOX = (145, 36, 685, 576)     # 1x px: his place in the sky, top left, 100 px clear of the title. The plate is square: he is 540 px wide
SANTA_FLIP = False                  # mirror the plate if its gaze runs away from the title (the 429 paddle would mirror too: avoid)


def santa_plate():
    fs = sorted(glob.glob(os.path.join(SONG, "build", "cast_v1", "claude_santa_sleigh*.png")))
    if not fs: return None
    stem = lambda f: os.path.splitext(os.path.basename(f))[0].lower()
    pref = [f for f in fs if "thumb" in stem(f)] or [f for f in fs if stem(f).endswith(("_a", "-a"))] or fs      # (a) is the thumbs-up
    return pref[0]


def place_santa(im, flip=False, box=None):
    """Drops the cast plate into his place on the 2x float canvas: fitted to SANTA_BOX, a cool backlight so he parts from the night,
    a rim of the J's red light on his lower right. Falling snow is drawn after this, so it falls in front of him.
    -> his box in 1x px, or None when the plate has not landed (his place stays clean sky)."""
    f = santa_plate()
    if f is None: return None
    p = Image.open(f).convert("RGBA"); p = p.crop(p.getbbox())
    if flip: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    b = box or SANTA_BOX; bw, bh = (b[2] - b[0]) * S, (b[3] - b[1]) * S; k = min(bw / p.width, bh / p.height)
    p = p.resize((max(2, int(p.width * k)), max(2, int(p.height * k))), Image.LANCZOS); a = np.asarray(p, np.float32) / 255
    x0 = int(b[0] * S + (bw - p.width) / 2); y0 = int(b[1] * S + (bh - p.height) / 2); h, w = a.shape[:2]
    rgb, al = a[..., :3] * np.array((0.94, 0.96, 1.0), np.float32), a[..., 3]
    pad = 160; big = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); big[pad:pad + h, pad:pad + w] = al
    if "thumb" in os.path.basename(f).lower(): cv2.circle(big, (pad + int(0.650 * w), pad + int(0.439 * h)), int(0.075 * w), 1.3, -1, cv2.LINE_AA)   # a little more glow behind the thumbs-up, so it reads small
    Y0, X0 = max(y0 - pad, 0), max(x0 - pad, 0); reg = im[Y0:y0 + h + pad, X0:x0 + w + pad]; halo = blur(big, 46)[Y0 - (y0 - pad):, X0 - (x0 - pad):][:reg.shape[0], :reg.shape[1]]
    reg[:] = 1 - (1 - np.clip(reg, 0, 1)) * (1 - np.clip(halo * 0.30, 0, 0.6)[..., None] * np.array((1.0, 0.84, 0.62), np.float32))          # a soft warm glow round him
    sh = np.zeros_like(al); d = 14; sh[:-d, :-d] = al[d:, d:]; rim = blur(al * (1 - sh), 3.0)                    # his lower-right edge, toward the sign
    rgb = np.clip(rgb + rim[..., None] * np.array((1.0, 0.80, 0.50), np.float32) * 0.70, 0, 1)                                              # a warm rim on the side of the sign
    over(im[y0:y0 + h, x0:x0 + w], rgb, al)
    return (x0 / S, y0 / S, (x0 + w) / S, (y0 + h) / S)


# ================================================================== the picture
def build(title=True, draw_rooms=True, santa=True, weather=True, front=True, base=None, out_name="title_sky_v3.png", check=True, windows=True, present_on=True, ret2x=False):
    """the picture, or parts of it (plates() uses the flags). -> (1920x1080 uint8 RGB, info dict with rooms, santa box)"""
    global R, LAMPS, WINDOWS; R = np.random.default_rng(1224); WINDOWS = []
    yy = np.linspace(0, 1, HH, dtype=np.float32)[:, None]
    # ---- sky: the first film's blue hour, turned down to Christmas Eve night; its dawn line stays as a low lilac haze
    stops = [(0.0, (9, 14, 40)), (0.42, (18, 30, 82)), (0.70, (40, 52, 122)), (0.84, (92, 84, 150)), (0.93, (138, 108, 158)), (1.0, (120, 96, 150))]
    sky = np.zeros((HH, 1, 3), np.float32)
    for c in range(3): sky[:, 0, c] = np.interp(yy[:, 0], [s[0] for s in stops], [s[1][c] for s in stops]) / 255
    im = np.repeat(sky, WW, axis=1).copy()
    xx = np.linspace(-1, 1, WW, dtype=np.float32)[None, :]
    im *= (1 - 0.16 * (xx ** 2))[..., None]                                                           # a little darker to the sides
    # ---- clouds: soft dusk-lavender puffs low in the sky (city.js puffs, night tint)
    cl = np.zeros((HH // 4, WW // 4), np.float32)
    for (cx, cy, sx, sy, a) in [(180, 700, 190, 26, 0.5), (300, 672, 110, 30, 0.45), (1640, 640, 210, 24, 0.5), (1760, 610, 120, 30, 0.42), (1500, 668, 120, 18, 0.35),
                                (900, 760, 330, 18, 0.30), (520, 742, 150, 16, 0.3), (1250, 748, 170, 14, 0.28)]:
        cv2.ellipse(cl, (int(cx * S / 4), int(cy * S / 4)), (int(sx * S / 4), int(sy * S / 4)), 0, 0, 360, a, -1)
        for _ in range(7):
            ox, oy = R.uniform(-sx, sx) * 0.7, R.uniform(-sy, 0); r = R.uniform(0.5, 1.1) * sy
            cv2.circle(cl, (int((cx + ox) * S / 4), int((cy + oy) * S / 4)), int(r * S / 4), a, -1)
    cl = cv2.resize(blur(cl, 9), (WW, HH), interpolation=cv2.INTER_CUBIC)
    over(im, np.array((126, 122, 176), np.float32) / 255, np.clip(cl, 0, 1) * 0.55)

    # ---- the skyline: towers with window grids (city.js windowAtlas), back to front, snow on every roof
    CS = CITY
    def layer(top_lo, top_hi, wall, warm, cellx, celly, wx, wy, haze, seed, sills=False, lights=0.0, hero=None):
        r = np.random.default_rng(seed); x = -40.0 * CS; roofs = np.zeros((HH, WW), bool); body = np.zeros((HH, WW), bool)
        cellx, celly, wx, wy = cellx * CS, celly * CS, wx * CS, wy * CS
        def tower(x, bw, top, is_hero=False):
            x0, x1, y0 = int(x * S), int((x + bw) * S), int(top * S); X0, X1 = max(x0, 0), min(x1, WW)
            if X1 <= X0: return
            wc = np.array(wall, np.float32) / 255 * r.uniform(0.85, 1.1)
            im[y0:, X0:X1] = wc; body[y0:, X0:X1] = True
            ws_ = r.uniform(warm * 0.7, warm * 1.25)
            for wyy in range(y0 + int(7 * CS * S), HH - 40, int(celly * S)):
                for wxx in range(x0 + int(5 * CS * S), x1 - int((wx + 3 * CS) * S), int(cellx * S)):
                    q = r.random()
                    if q < ws_: c = (255, 214 + r.random() * 22, 150 + r.random() * 50)
                    elif q < ws_ + 0.07: c = (150 + r.random() * 40, 200 + r.random() * 30, 255)
                    elif q < ws_ + 0.11: c = PAL['red'] if r.random() < 0.5 else glowcol('green') * 255
                    else: c = (26 + r.random() * 10, 30 + r.random() * 10, 54 + r.random() * 14)
                    a0, a1 = max(wxx, 0), min(wxx + int(wx * S), WW)
                    if a1 > a0:
                        lit = q < ws_ + 0.11; br = (0.50 + 0.45 * r.random() ** 0.6) if lit else 1
                        if lit and not windows: c = (30, 34, 60); br = 1                             # the light has left this window (the film's swarm)
                        im[wyy:wyy + int(wy * S), a0:a1] = np.array(c, np.float32) / 255 * br
                        if lit: WINDOWS.append((a0, wyy, a1 - a0, int(wy * S), seed))
                        if sills and lit: im[wyy + int(wy * S):wyy + int(wy * S) + int(3 * CS), max(a0 - 3, 0):min(a1 + 3, WW)] = (0.90, 0.93, 1.0)
            roofs[y0:y0 + int(4 * CS), max(x0 - 5, 0):min(x1 + 5, WW)] = True                       # a parapet line, then the roof mask the snow will lie on
            q1, q2, q3 = r.random(), r.random(), r.random()
            if q1 < 0.35 and bw > 80 * CS and not is_hero:                                         # a stair bulkhead / tank on the roof
                bx = x0 + int(r.uniform(0.15, 0.6) * (x1 - x0)); bw2 = int(r.uniform(18, 34) * CS * S); bh2 = int(r.uniform(10, 22) * CS * S)
                a0, a1 = max(bx, 0), min(bx + bw2, WW)
                if a1 > a0: im[y0 - bh2:y0, a0:a1] = wc * 0.85; body[y0 - bh2:y0, a0:a1] = True; roofs[y0 - bh2:y0 - bh2 + int(4 * CS), max(a0 - 3, 0):min(a1 + 3, WW)] = True
            elif q2 < 0.3 and not is_hero:                                                         # an antenna with a red lamp
                ax = x0 + int(r.uniform(0.2, 0.8) * (x1 - x0)); ah = int(r.uniform(22, 46) * CS * S)
                if 4 < ax < WW - 4: im[y0 - ah:y0, ax - 2:ax + 3] = wc * 0.8; LAMPS.append((ax, y0 - ah, (1.0, 0.25, 0.22), int(5 * CS)))
            if lights and (q3 < lights or is_hero):                                                # a string of Christmas lights under the roof edge
                names = ['red', 'yellow', 'green', 'blue', 'lilac', 'orange']; k0 = int(r.integers(0, 6))
                for i, lx in enumerate(range(x0 + int(8 * CS), x1 - int(6 * CS), int(9 * CS * S))):
                    if 4 < lx < WW - 4: LAMPS.append((lx, y0 + int(6 * CS * S) + int(3 * CS * math.sin(i * 1.3)), tuple(glowcol(names[(i + k0) % 6])), int(4 * CS)))
        while x < W + 40 * CS:
            bw = r.uniform(58, 150) * CS; top = r.uniform(top_lo, top_hi) if r.random() > 0.25 else r.uniform(top_lo + (top_hi - top_lo) * 0.5, top_hi + 30 * CS)
            tower(x, bw, top)
            x += bw + (r.uniform(4, 26) * CS if r.random() < 0.3 else -r.uniform(0, 12) * CS)
        present = None
        if hero: tower(hero[0], hero[1], hero[2], True); present = (int((hero[0] + hero[1] * 0.5) * S), int(hero[2] * S))     # the roof the present stands on, in front of its row
        if haze:
            hz = np.array((70, 72, 138), np.float32) / 255
            im[body] = im[body] * (1 - haze) + hz * haze
        a, d = lumpy_cap(roofs | body, int(7 * CS), int(17 * CS), 60 * CS * S, seed + 5)
        a[int(1012 * S):] = 0
        snow = np.array((240, 245, 255), np.float32) / 255 * (1 - 0.20 * d[..., None]) * (1 - 0.35 * haze)
        over(im, snow, a)
        return present

    LAMPS = []
    layer(715, 800, (30, 36, 78), 0.40, 7, 9, 4, 5, 0.42, 11)
    layer(770, 880, (22, 26, 58), 0.46, 9, 11, 5.5, 6.5, 0.16, 23, lights=0.3)
    present = layer(840, 965, (15, 18, 40), 0.52, 11, 13.5, 6.5, 8, 0.0, 37, sills=True, lights=0.5, hero=HERO)
    # lamps: antenna lights and the strings of lights, each a small bulb with a glow
    g = np.zeros((HH, WW, 3), np.float32); core = np.zeros((HH, WW, 3), np.float32)
    for (lx, ly, c, rad) in LAMPS:
        cv2.circle(g, (int(lx), int(ly)), rad * 2, tuple(float(v) for v in c), -1); cv2.circle(core, (int(lx), int(ly)), rad, tuple(float(min(1, v * 0.6 + 0.45)) for v in c), -1)
    im += blur(g, 9 * CS) * 0.9; cm = blur(core, 1.0); im = np.maximum(im, cm)
    # the warm windows bloom a little (the first film's bloom)
    low = int(690 * S); band = im[low:]; br = np.clip(band - 0.72, 0, 1) * 1.6
    band += blur(br, 7) * 0.55

    # ---- the present on its roof: the film's own wrapped present (parcel.py), tag and all, standing in the roof's snow
    if present and present_on:
        import parcel as PCL
        pim, (pax, pay), pbb = PCL.box(1, int(PRESENT_S * S))[:3]; pa = np.asarray(pim.convert("RGBA"), np.float32) / 255; px, py = present
        x0, y0 = int(px - pax), int(py + 5 * S - pay); h_, w_ = pa.shape[:2]; reg = im[y0:y0 + h_, x0:x0 + w_]; al = pa[..., 3:]
        reg[:] = reg * (1 - al) + pa[..., :3] * np.array((0.95, 0.96, 1.0), np.float32) * al
        cv2.ellipse(im, (int(px + 12 * S), int(py + 6 * S)), (int(PRESENT_S * 0.80 * S), int(7 * S)), 0, 180, 360, (0.94, 0.96, 1.0), -1, cv2.LINE_AA)   # snow banked against it

    ROOMS = []; roomM = np.zeros((HH, WW), np.uint8); sbox = None
    if base is not None: im = base.astype(np.float32).copy()
    if title:
        # ---- the title: rooms with footage, a neon tube round every letter in its own colour (make_thumb_v3 neon(), per letter)
        L = letters(); tiles = footage(); nt = sum(len(l['cells']) for l in L); print("rooms", nt, "frames of footage", len(tiles), flush=True)
        cw, ch = PX * S, PY * S; ins = 3; ti = 0
        glow = np.zeros((HH, WW, 3), np.float32); tubeA = np.zeros((HH, WW), np.float32); tubeC = np.zeros((HH, WW, 3), np.float32); Mall = np.zeros((HH, WW), bool)
        for li_, l in enumerate(L):
            gc = glowcol(l['colour']); xs = [c[0] for c in l['cells']]; ys = [c[1] for c in l['cells']]
            bx0, by0 = int(min(xs) * S) - 260, int(min(ys) * S) - 260; bx1, by1 = int(max(xs) * S) + cw + 260, int(max(ys) * S) + ch + 260
            bx0, by0, bx1, by1 = max(bx0, 0), max(by0, 0), min(bx1, WW), min(by1, HH)
            m = np.zeros((by1 - by0, bx1 - bx0), np.uint8)
            for (x, y) in l['cells']: m[int(y * S) - by0:int(y * S) - by0 + ch, int(x * S) - bx0:int(x * S) - bx0 + cw] = 255
            k = (blur(m, 5) > 118).astype(np.uint8) * 255
            k = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
            edge = cv2.morphologyEx(k, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32) / 255
            kf = k.astype(np.float32) / 255
            # a dark plate behind the rooms, so the gaps between them are night, not sky
            reg = im[by0:by1, bx0:bx1]; over(reg, np.array((0.035, 0.045, 0.11), np.float32), blur(kf, 1.5) * 0.86)
            glow[by0:by1, bx0:bx1] += (blur(edge, 16) * 1.5 + blur(kf, 70) * 0.50)[..., None] * gc
            a = np.clip(blur(edge, 1.3) * 1.25, 0, 1); hot = np.clip(blur(edge, 2.2), 0, 1) ** 2.2
            tc = gc[None, None, :] * (1 - 0.62 * hot[..., None]) + 0.62 * hot[..., None]
            ta = tubeA[by0:by1, bx0:bx1]; sel = a > ta; tubeC[by0:by1, bx0:bx1][sel] = tc[sel]; ta[sel] = a[sel]
            Mall[by0:by1, bx0:bx1] |= cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
            # the rooms
            for (x, y) in l['cells']:
                fi_, k_, t = tiles[ti % len(tiles)]; ti += 1; x0, y0 = int(x * S) + ins, int(y * S) + ins; w_, h_ = cw - 2 * ins, ch - 2 * ins
                fw, fh = w_ - 4, h_ - 4; crop = int((160 - 90 * fw / fh) / 2); f = cv2.resize(t[:, crop:160 - crop], (fw, fh), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255
                lum = f.mean(axis=2, keepdims=True); f = f * 0.80 + (gc * (0.25 + lum * 1.0)) * 0.20                                 # a wash of the letter's light
                f = np.clip(f * 1.10 + 0.02, 0, 1); f[:2] = f[:2] * 0.8 + 0.2 * gc                                                   # lit from the tube above
                patch = np.zeros((h_, w_, 3), np.float32) + np.array((0.03, 0.035, 0.07), np.float32); patch[2:2 + fh, 2:2 + fw] = f
                if draw_rooms: im[y0:y0 + h_, x0:x0 + w_] = patch
                roomM[y0:y0 + h_, x0:x0 + w_] = l['line'] + 1
                ROOMS.append(dict(x=x0 / S, y=y0 / S, w=w_ / S, h=h_ / S, img=(patch * 255 + 0.5).astype(np.uint8), letter=li_, ch=l['ch'], line=l['line'], colour=l['colour'], glow=tuple(float(v) for v in gc), src=(int(fi_), int(k_))))
        im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(glow * 0.62, 0, 0.92))                                                      # the light of the letters on the night (screen)
        over(im, tubeC, tubeA)
        # snow lying on every letter (on the tubes and on the ledges inside the letters), tinted by the light under it
        a, d = lumpy_cap(Mall, 9, 22, 46 * S, 99)
        tint = blur(np.clip(glow, 0, 1.5), 6); tint = tint / np.maximum(tint.max(axis=2, keepdims=True), 1e-3)
        snow = np.array((246, 249, 255), np.float32) / 255 * (1 - 0.16 * d[..., None]); snow = snow * (1 - 0.30 * d[..., None]) + tint * 0.30 * d[..., None]
        over(im, np.clip(snow, 0, 1), a)

    sbox = place_santa(im, flip=SANTA_FLIP) if santa else None
    if weather:
        # ---- falling snow: far, middle, and out-of-focus flakes close to the lens
        tb = (int((AX - 17 * PX) * S), int(TOP * S), int((AX + 17 * PX) * S), int((TOP + 31 * PY) * S))
        far = np.zeros((HH, WW), np.float32)
        for _ in range(1500): cv2.circle(far, (int(R.uniform(0, WW)), int(R.uniform(0, HH))), int(R.integers(2, 5)), float(R.uniform(0.35, 0.85)), -1, cv2.LINE_AA)
        far = blur(far, 1.2); far[tb[1]:tb[3], tb[0]:tb[2]] *= 0.55
        mid = np.zeros((HH, WW), np.float32)
        for _ in range(190): cv2.circle(mid, (int(R.uniform(0, WW)), int(R.uniform(0, HH))), int(R.integers(6, 12)), float(R.uniform(0.3, 0.6)), -1, cv2.LINE_AA)
        mid = blur(mid, 4.5); mid[tb[1]:tb[3], tb[0]:tb[2]] *= 0.45
        over(im, np.array((0.93, 0.95, 1.0), np.float32), np.clip(far, 0, 1)); over(im, np.array((0.95, 0.97, 1.0), np.float32), np.clip(mid, 0, 1) * 0.8)
        bok = np.zeros((HH, WW), np.float32)
        for _ in range(46):
            x, y, r = R.uniform(0, WW), R.uniform(0, HH), R.uniform(34, 120); a = R.uniform(0.07, 0.17)
            if tb[0] - r < x < tb[2] + r and tb[1] - r < y < tb[3] + r: a *= 0.35; r *= 0.7
            d_ = np.zeros((int(2 * r) + 40, int(2 * r) + 40), np.float32); c0 = d_.shape[0] // 2
            cv2.circle(d_, (c0, c0), int(r), a, -1, cv2.LINE_AA); cv2.circle(d_, (c0, c0), int(r), a * 1.5, max(2, int(r * 0.07)), cv2.LINE_AA); d_ = blur(d_, max(1.5, r * 0.06))
            x0, y0 = int(x) - c0, int(y) - c0; X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + d_.shape[1], WW), min(y0 + d_.shape[0], HH)
            if X1 > X0 and Y1 > Y0: bok[Y0:Y1, X0:X1] = np.maximum(bok[Y0:Y1, X0:X1], d_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]) + 0.3 * np.minimum(bok[Y0:Y1, X0:X1], d_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0])
        over(im, np.array((0.86, 0.91, 1.0), np.float32), np.clip(bok, 0, 0.4))

        # ---- small white asterisk snowflakes dotted round the words (her glassware), piped: a bead with a highlight and a contact shadow
        ast = np.zeros((HH, WW), np.float32)
        for (x, y, r, rot) in [(72, 200, 13, 0.2), (86, 470, 12, 0.6), (300, 640, 14, 0.1), (560, 662, 11, 0.9), (735, 118, 10, 0.5), (738, 612, 10, 0.0), (1848, 150, 15, 0.3), (1840, 420, 12, 0.7), (1856, 640, 14, 0.2)]:
            for kk in range(3):
                an = rot + kk * math.pi / 3; dx, dy = math.cos(an) * r * S, math.sin(an) * r * S
                cv2.line(ast, (int(x * S - dx), int(y * S - dy)), (int(x * S + dx), int(y * S + dy)), 1.0, int(r * S * 0.30), cv2.LINE_AA)
                for sgn in (-1, 1): cv2.circle(ast, (int(x * S + sgn * dx), int(y * S + sgn * dy)), int(r * S * 0.15), 1.0, -1, cv2.LINE_AA)
        sh = np.zeros_like(ast); sh[6:, 4:] = ast[:-6, :-4]; over(im, np.array((0.02, 0.03, 0.10), np.float32), blur(sh, 4) * 0.45)
        dome = blur(ast, 3.0); hi = np.zeros_like(ast); hi[:-3, :-2] = dome[3:, 2:]; shade = np.clip(0.80 + 0.25 * (hi - dome) * 6 + 0.2 * dome, 0.72, 1.0)
        over(im, np.array((0.97, 0.98, 1.0), np.float32)[None, None, :] * shade[..., None], np.clip(blur(ast, 0.8), 0, 1))

    if front:
        # ---- sugar snow along the bottom: a soft drift close to the lens, with loose grains and sparkle
        x = np.arange(WW, dtype=np.float32)
        xn = x / WW * 2 - 1
        prof = (1034 - 30 * np.abs(xn) ** 2.2 + 12 * np.sin(x / WW * 5.2 + 0.6) + 7 * np.sin(x / WW * 13.0 + 2.0) + 22 * (noise1d(WW, 300, 5) - 0.5)) * S
        ya = np.arange(HH, dtype=np.float32)[:, None]; dr = np.clip((ya - prof[None, :]) / (5.0 * S), 0, 1)
        dr = blur(dr, 3.0); depth = np.clip((ya - prof[None, :]) / (70 * S), 0, 1)
        grain = R.random((HH // 2, WW // 2)).astype(np.float32); grain = cv2.resize(grain, (WW, HH), interpolation=cv2.INTER_LINEAR); fine = R.random((HH - int(960 * S), WW)).astype(np.float32)
        col = np.array((244, 247, 255), np.float32) / 255 * (1 - 0.17 * depth[..., None]) - np.array((0.05, 0.035, 0.0), np.float32) * depth[..., None]
        bump = cv2.resize(blur(R.random((HH // 16, WW // 16)).astype(np.float32), 2.2), (WW, HH), interpolation=cv2.INTER_CUBIC); bump = (bump - bump.mean()) / (bump.std() + 1e-6)
        rim = np.clip(1 - (ya - prof[None, :]) / (9.0 * S), 0, 1) * (ya >= prof[None, :])
        col = col * (0.95 + 0.07 * grain[..., None]) * (1 + 0.045 * bump[..., None]) + 0.05 * rim[..., None]
        over(im, np.clip(col, 0, 1), dr)
        sp = np.zeros((HH, WW), np.float32); sub = sp[int(960 * S):]; yy0 = int(960 * S)
        sub[(fine > 0.9965) & (dr[yy0:] > 0.5)] = 1.0; sp = blur(sp, 1.1) * 3.2
        im += np.clip(sp, 0, 1)[..., None] * 0.55
        loose = np.zeros((HH, WW), np.float32)                                                                                   # grains scattered just above the drift
        for _ in range(900):
            gx = int(R.uniform(0, WW)); gy = int(prof[gx] - abs(R.normal(0, 16 * S)) * 0.6)
            if 0 < gy < HH: cv2.circle(loose, (gx, gy), int(R.integers(1, 4)), float(R.uniform(0.5, 1.0)), -1, cv2.LINE_AA)
        over(im, np.array((0.95, 0.97, 1.0), np.float32), np.clip(blur(loose, 1.0), 0, 1))

        # ---- finish: a soft vignette, down to 1920x1080
        vx = np.linspace(-1, 1, WW, dtype=np.float32)[None, :]; vy = np.linspace(-1, 1, HH, dtype=np.float32)[:, None]
        im *= (1 - 0.20 * np.clip((vx ** 2 + vy ** 2) - 0.55, 0, 1))[..., None]
    im2x = (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8) if ret2x else None
    out = cv2.resize(np.clip(im, 0, 1), (W, H), interpolation=cv2.INTER_AREA)
    out = (np.clip(out + (R.random((H, W, 1)).astype(np.float32) - 0.5) / 255 * 1.5, 0, 1) * 255 + 0.5).astype(np.uint8)
    if out_name: os.makedirs(OUT, exist_ok=True); Image.fromarray(out).save(os.path.join(OUT, out_name))
    info = dict(rooms=ROOMS, santa=sbox, im2x=im2x)

    if title and check:
        # ---- checks: measured on the lit rooms as rendered
        rm = cv2.resize(roomM, (W, H), interpolation=cv2.INTER_NEAREST); lines = []
        names = ["JINGLE (line 1)", "JINGLE (line 2)", "SHIP IT (line 3)"]; okall = True
        for li in range(3):
            ys_, xs_ = np.nonzero(rm == li + 1); x0, x1, y0, y1 = xs_.min(), xs_.max() + 1, ys_.min(), ys_.max() + 1
            off = (x0 + x1) / 2 - AX; pct = abs(off) / W * 100; hfrac = (y1 - y0) / H; ok = pct <= 2.0 and hfrac >= 1 / 22 and x0 > 0 and x1 < W and y0 > 0
            okall &= ok
            lines.append(f"title_sky_v3 | {names[li]} | box x {x0}-{x1}, y {y0}-{y1} | offset from the title's axis (x {AX}) {off:+.1f} px = {pct:.2f}% of frame width | letter height {y1 - y0} px = 1/{1 / hfrac:.1f} of frame height (need >= 1/22) | inside frame: yes | {'PASS' if ok else 'FAIL'}")
        ys_, xs_ = np.nonzero(rm > 0); tx0, tx1, ty0, ty1 = int(xs_.min()), int(xs_.max() + 1), int(ys_.min()), int(ys_.max() + 1)
        lines.append(f"title_sky_v3 | whole title block | x {tx0}-{tx1}, y {ty0}-{ty1} ({tx1 - tx0} x {ty1 - ty0} px; v2 was 1086 x 679) | its axis is x {(tx0 + tx1) / 2:.0f}, {(tx0 + tx1) / 2 - W / 2:+.0f} px right of the frame's | {'PASS' if okall else 'FAIL'}")
        lines.append(f"title_sky_v3 | at 640 px wide a letter is {int(9 * PY * 640 / W)} px tall, a room {PX * 640 / W:.1f} x {PY * 640 / W:.1f} px | spelling: JINGLE / JINGLE / SHIP IT | rooms {nt}, footage frames {len(tiles)}")
        from collections import Counter
        per = {}
        for r_ in ROOMS: per.setdefault(r_['letter'], []).append(r_['src'])
        inl = sum(len(v) - len(set(v)) for v in per.values()); cnt = Counter(r_['src'] for r_ in ROOMS); rep = sum(c - 1 for c in cnt.values())
        lines.append(f"title_sky_v3 | footage | {nt} rooms, {len(tiles)} clean film frames (posted films only, big type filtered by OCR + by eye), {len(cnt)} used | a frame twice inside one letter: {inl} | frames used twice in the whole title: {rep} | {'PASS' if inl == 0 else 'FAIL'}")
        if sbox:
            sw = sbox[2] - sbox[0]; gapL = sbox[0]; gapR = W - tx1; grp = (sbox[0] + tx1) / 2
            lines.append(f"title_sky_v3 | Claude as Santa (cast plate {os.path.basename(santa_plate())}) | x {sbox[0]:.0f}-{sbox[2]:.0f}, y {sbox[1]:.0f}-{sbox[3]:.0f}: {sw:.0f} px wide (need >= 480; v2 was 310) | {tx0 - sbox[2]:.0f} px clear of the title's rooms | {'PASS' if sw >= 480 and tx0 - sbox[2] >= 40 and min(sbox[0], sbox[1]) >= 20 else 'FAIL'}")
            lines.append(f"title_sky_v3 | composition | Santa + the title as one group: x {sbox[0]:.0f}-{tx1}, its centre x {grp:.0f} = {grp - W / 2:+.0f} px from the frame axis; sky left of Santa {gapL:.0f} px, right of the title {gapR} px | {'PASS' if abs(grp - W / 2) <= 0.01 * W and abs(gapL - gapR) <= 12 else 'FAIL'}")
            k_ = sw / 2295.0; lines.append(f"title_sky_v3 | Santa's details at 1920 | the 429 disc {408 * k_:.0f} px across (the number {249 * k_:.0f} px wide), the thumbs-up hand {105 * k_:.0f} x {201 * k_:.0f} px, his head and hat {915 * k_:.0f} px wide | at 640 px wide: disc {408 * k_ / 3:.0f} px, hand {201 * k_ / 3:.0f} px tall | INFO")
        else: lines.append(f"title_sky_v3 | Claude as Santa | cast plate not landed (build/cast_v1/claude_santa_sleigh*.png): his place x {SANTA_BOX[0]}-{SANTA_BOX[2]}, y {SANTA_BOX[1]}-{SANTA_BOX[3]} is clean sky | INFO")
        if present and present_on:
            import parcel as PCL
            bb_ = PCL.box(1, int(PRESENT_S * S))[2]; pw_ = (bb_[2] - bb_[0]) / S; pcx = present[0] / S + ((bb_[0] + bb_[2]) / 2 - PCL.box(1, int(PRESENT_S * S))[1][0]) / S
            lines.append(f"title_sky_v3 | the present on its roof | {pw_:.0f} px wide at 1920 (need >= 110; v2 was 30), centre x {pcx:.0f} ({pcx - W / 2:+.0f} px from the frame axis), standing on the roof at y {present[1] / S:.0f}, {present[1] / S - PRESENT_S * 1.05 - ty1:.0f} px below the title | tag to: me / from: me (parcel.py's) | {'PASS' if pw_ >= 110 and abs(pcx - W / 2) < 120 else 'FAIL'}")
        lines.append(f"title_sky_v3 | the city | scale {CITY}x of v2: towers {58 * CITY:.0f}-{150 * CITY:.0f} px wide (were 58-150), front-row windows {6.5 * CITY:.1f} x {8 * CITY:.1f} px (were 6.5 x 8), {len(WINDOWS)} lit windows drawn (v2: about 3,000) | INFO")
        os.makedirs(os.path.join(OUT, "checks"), exist_ok=True); open(os.path.join(OUT, "checks", "title_sky_v3.txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
    return out, info


# ================================================================== for the film (scene 12)
def plates(cache=True):
    """-> dict for the swarm, all 1920x1080 (cached in title_sky_work/plates.pkl; rebuilt when this file or the ban list changes):
      city   uint8 RGB: the night city, no title, no falling snow, no sugar snow, no vignette
      lit    uint8 RGB: the same with the whole title lit (plates, rooms, tubes, glow, snow on the letters)
      neon   uint8 RGB: the lit title WITHOUT the rooms' footage (dark plates + tubes + glow): fade this in, rooms land on it
      front  uint8 RGBA: sugar snow + vignette as an overlay (out = dst * (1 - a) + rgb * a)
      rooms  list of dict(x, y, w, h in px at 1920; img uint8 RGB sprite at 2x; letter, ch, line, colour, glow, src)
      santa  his box (SANTA_BOX), place_santa() drops the plate in
      city_on / city_off  the city without the roof present, windows lit / every lit window dark;  windows  Nx8 float (x, y, w, h, r, g, b, layer 0 far..2 near)
      neon_rgba  the title without footage as an overlay;  lab  uint8 map: nearest letter (0..17);  letters  [{ch, line, colour, glow, box}]
      lit_off  the lit title over the dark city;  on2x / off2x / lit2x / front2x  the same plates at 3840x2160 (for shots closer than the full frame)
    Falling snow and the asterisks are left to the film (they move)."""
    import pickle; pk = os.path.join(WORK, "plates.pkl"); deps = [os.path.abspath(__file__), CLEAN] + ([BANF] if os.path.exists(BANF) else [])
    if cache and os.path.exists(pk) and os.path.getmtime(pk) > max(os.path.getmtime(d) for d in deps): return pickle.load(open(pk, "rb"))
    kw = dict(santa=False, weather=False, front=False, out_name=None, check=False)
    city, _ = build(title=False, **kw); lit, info = build(title=True, **kw); neon, _ = build(title=True, draw_rooms=False, **kw)
    z = np.zeros((HH, WW, 3), np.float32); kw2 = dict(title=False, santa=False, weather=False, front=True, out_name=None, check=False)
    r0 = build(base=z, ret2x=True, **kw2); r1 = build(base=z + 1, ret2x=True, **kw2)
    b0 = r0[0].astype(np.float32) / 255; b1 = r1[0].astype(np.float32) / 255
    a = np.clip(1 - (b1 - b0).mean(axis=2), 0, 1); rgb = np.where(a[..., None] > 1e-3, b0 / np.maximum(a[..., None], 1e-3), 0)
    front = (np.dstack([np.clip(rgb, 0, 1), a]) * 255 + 0.5).astype(np.uint8)
    c0 = r0[1]['im2x'].astype(np.float32) / 255; c1 = r1[1]['im2x'].astype(np.float32) / 255; a2 = np.clip(1 - (c1 - c0).mean(axis=2), 0, 1)
    front2x = (np.dstack([np.clip(np.where(a2[..., None] > 1e-3, c0 / np.maximum(a2[..., None], 1e-3), 0), 0, 1), a2]) * 255 + 0.5).astype(np.uint8); del c0, c1, r0, r1
    # for the swarm: the city with every lit window dark, the lit windows themselves (visible ones, 1x px), the title as an overlay, a letter map
    kc = dict(title=False, santa=False, weather=False, front=False, out_name=None, check=False, present_on=False)
    city_np, i_on = build(ret2x=True, **kc); wins2x = list(WINDOWS); city_off, i_off = build(windows=False, ret2x=True, **kc)
    lit_off, i_lit = build(title=True, santa=False, weather=False, front=False, out_name=None, check=False, windows=False, present_on=False, ret2x=True)
    wl = []
    for (x, y, w, h, lay) in wins2x:
        x0, y0, x1, y1 = x // S, y // S, max(x // S + 1, (x + w) // S), max(y // S + 1, (y + h) // S)
        if y1 >= H or x1 >= W: continue
        a = city_np[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0); b = city_off[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0)
        if np.abs(a - b).max() > 28: wl.append((x / S, y / S, w / S, h / S, a[0], a[1], a[2], {11: 0, 23: 1, 37: 2}[lay]))       # still visible (not behind a nearer tower)
    kt = dict(title=True, draw_rooms=False, santa=False, weather=False, front=False, out_name=None, check=False)
    n0 = build(base=z, **kt)[0].astype(np.float32) / 255; n1 = build(base=z + 1, **kt)[0].astype(np.float32) / 255
    na = np.clip(1 - (n1 - n0).mean(axis=2), 0, 1); nrgb = np.where(na[..., None] > 1e-3, n0 / np.maximum(na[..., None], 1e-3), 0)
    neon_rgba = (np.dstack([np.clip(nrgb, 0, 1), na]) * 255 + 0.5).astype(np.uint8)
    Ls = letters(); dist = np.full((len(Ls), H, W), 1e9, np.float32); meta = []
    for k, l in enumerate(Ls):
        m = np.ones((H, W), np.uint8)
        for (x, y) in l['cells']: m[int(y):int(y) + PY, int(x):int(x) + PX] = 0
        dist[k] = cv2.distanceTransform(m, cv2.DIST_L2, 3)
        xs = [c[0] for c in l['cells']]; ys = [c[1] for c in l['cells']]
        meta.append(dict(ch=l['ch'], line=l['line'], colour=l['colour'], glow=tuple(float(v) for v in glowcol(l['colour'])), box=(min(xs), min(ys), max(xs) + PX, max(ys) + PY)))
    lab = dist.argmin(axis=0).astype(np.uint8)
    res = dict(city=city, lit=lit, neon=neon, front=front, rooms=info['rooms'], santa=SANTA_BOX, axis=AX, top=TOP, pitch=(PX, PY), present=dict(x=HERO[0] + HERO[1] * 0.5, y=HERO[2] + 5, S=PRESENT_S), hero=HERO,
               city_on=city_np, city_off=city_off, windows=np.array(wl, np.float32), neon_rgba=neon_rgba, lab=lab, letters=meta,
               lit_off=lit_off, on2x=i_on['im2x'], off2x=i_off['im2x'], lit2x=i_lit['im2x'], front2x=front2x, wins2x=np.array(wins2x, np.int32))
    pickle.dump(res, open(pk, "wb")); return res


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    if "tiles" in sys.argv: make_clean()
    if "sheet" in sys.argv: clean_sheet(footage(raw=True), os.path.join(WORK, "clean_sheet.jpg")); sys.exit()
    out, info = build(); im = Image.fromarray(out)
    im.resize((640, 360), Image.LANCZOS).save(os.path.join(WORK, "view_640.jpg"), quality=90)
    c = [im.crop(b) for b in [(60, 0, 860, 450), (660, 630, 1460, 1080)]]
    sh = Image.new("RGB", (1600, 450)); [sh.paste(ci, (i * 800, 0)) for i, ci in enumerate(c)]; sh.save(os.path.join(WORK, "crops_v3.jpg"), quality=88)
