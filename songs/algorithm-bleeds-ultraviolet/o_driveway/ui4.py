"""CUT 2 refine_O 2D: the laptop's Claude Code session (canvas 1920x1200, 16:10), the same session once the camera is inside it, her
phone (the approved post b02), Claude's correction pane, and the final card as the classifier's own output (section D's SIGNAL
CLASSIFIER: graphite panel, grey caps header, the session dot, Ultraviolet confidence meter).
Against the notes: real interface (a macOS terminal window running Claude Code: welcome box, '>' prompts, white reply bullets, the
green Bash tool bullet with its output under a corner mark, the spinner with 'esc to interrupt', the ruled input line and '? for
shortcuts'); every session line is genuine studio activity (the queue job that exported the 911's vertices, its log lines, the
vertices); the session's type is >= 44 px in the delivered frame (viewer: ~20 px before); the per-frame render logs are gone and the
pronunciation joke sits in a small pane that clears before the card (ChatGPT f6600: nothing competes with the reveal or the card).
Cues: "Hey Claude?" 6263 | "Yes?" 6308 | her request 6337-6390 | "Of course." 6438 | "By the way," 6493 | "it's pr" 6512 |
"it's pronounced" 6564 | "Porsh" 6600 "-uh." 6609 | card 6632, final hit 6658 | fade 6708-6714."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from d2 import Dr, font, clamp, ease, ease_out, lerp, back_out
TW, TH = 1920, 1200
BG = (21, 21, 23); FG = (232, 232, 228); GREY = (150, 150, 156); DIM = (98, 98, 104); USR = (178, 178, 184)
ORANGE = (217, 119, 87); GREEN = (92, 186, 110); BAR = (38, 38, 42); TITLE = (46, 46, 49)
INS = 1.0                                        # inside the screen: frame = (canvas - (960, 600)) * INS + (960, 540)
F_IN = 6453; F_RES = 6535; F_CARD = 6632; F_STAMP = 6658
def c2f(x, y): return (x - 960) * INS + 960, (y - 600) * INS + 540
X = 64                                           # the terminal's left text column
S_MAIN, S_TOOL, S_OUT, S_HINT = 56, 50, 48, 44   # canvas px; x ~0.85 on the laptop push (6290-6437) = 48 / 42 / 41 / 37 px in frame
_S = None
def session():
    global _S
    if _S is None: _S = json.load(open(os.path.join(HERE, 'data', 'session_lines.json')))
    return _S
HEY = 'hey claude?'; ASK = 'can we get me a 911?'
TOOL_CMD = 'tools/gpuq.sh abu3O_t1 Blender -P outro3.py --pts'       # the real job that exported the car's vertices (logs/gpuq ... abu3O_t1)
V0 = 6455; VSTEP = 2.0; NV = 14; LIFT = 2
SPIN = 'Manifesting'                             # one of Claude Code's own spinner words


def typedf(s, f0, f1, f):
    if f < f0: return ''
    return s[:max(1, int(round(len(s) * clamp((f - f0) / max(f1 - f0, 1)))))]


def star(dr, x, y, r, col, w=5):
    for k in range(4):
        a = math.pi * k / 4; dr.line([(x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))], col, w)


def corner(dr, x, y, size, col):                 # the tool-output corner mark (a hooked L), drawn: no font has it at this weight
    h = size * 0.62; dr.line([(x, y + size * 0.18), (x, y + h)], col, 3); dr.line([(x, y + h), (x + size * 0.42, y + h)], col, 3)


def out_lines(f):
    """the tool's output rows: (row 0..3, text, lifted?, frame it appeared)"""
    S = session(); rows = []
    if f >= 6449: rows.append((0, S['gpuq'], False, 6449))
    if f >= 6452: rows.append((1, S['o'].split(' from ')[0], False, 6452))
    shown = [(int(math.ceil(V0 + j * VSTEP)), v) for j, v in enumerate(S['v'][:NV]) if V0 + j * VSTEP <= f]
    for k, (a, s) in enumerate(shown[-2:]): rows.append((2 + k, s, f >= a + LIFT, a))
    return rows


# ---- the transcript, top to bottom: (kind, first frame, pitch)
ITEMS = [('u1', 6290, 96), ('a1', 6308, 84), ('u2', 6396, 96), ('a2', 6402, 84), ('tool', 6446, 78)] + [('o%d' % i, (6449, 6452, V0, V0 + 2)[i], 64) for i in range(4)]
Y0 = 392; BOTTOM = 992


def _bottom(f):
    y = Y0
    for k, a, p in ITEMS:
        if f >= a: y += p
    return y


def scroll(f):
    """how far the transcript has scrolled up (eased: a new line pushes it over 6 frames)"""
    acc = 0.0
    for d in range(6):
        g = f - d; acc += max(0.0, _bottom(g) - BOTTOM)
    s = acc / 6.0
    if f >= 6484: s += 900 * ease((f - 6484) / 13.0)               # the work scrolls away once the car is made of it
    return s


def item_y(f, key):
    y = Y0 - scroll(f)
    for k, a, p in ITEMS:
        if k == key: return y
        if f >= a: y += p
    return y


def row_xy(f, pos):
    """canvas (x, y) of output row pos's text start (for the numbers that leave it)"""
    return X + 92, item_y(f, 'o%d' % pos)


def char_w(size=S_OUT): return font('mono', size).getlength('0')


def term(dr, f, inside=False, rec=None):
    """the session in canvas coordinates. inside: no window chrome, a bar behind each line (they sit on the world once it resolves)"""
    if not inside: dr.rect(0, 0, TW, TH, fill=(*BG, 255))
    sc_ = scroll(f)
    def vis(y): return clamp((y - 80) / 70.0)                     # lines fade before they reach the title bar
    def line(y, s, size=S_MAIN, col=FG, kind='mono', bullet=None, ind=0, barw=None, a=1.0):
        k = vis(y) * a
        if k < 0.03 or not s: return
        tx = X + (44 if bullet else 0) + ind
        if inside: dr.rect(X - 22, y - 10, tx + (barw or dr.tlen(s, size, kind)) + 22, y + size * 1.28 + 6, fill=(*BG, int(222 * k)), r=12)
        if bullet: dr.circle(X + 14, y + size * 0.62, size * 0.17, fill=(*bullet, int(255 * k)))
        dr.text(tx, y, s, size, kind, (*col, int(255 * k)))
    def user(y, s):
        k = vis(y)
        if k < 0.03: return
        dr.rect(X - 22, y - 12, TW - 50, y + S_MAIN * 1.28 + 8, fill=(*BAR, int((255 if not inside else 225) * k)), r=10)
        dr.text(X, y, '> ' + s, S_MAIN, 'mono', (*USR, int(255 * k)))
    # the welcome box (Claude Code's own banner), scrolls with the transcript
    wy = 96 - sc_
    if wy > -300:
        k = clamp((wy + 200) / 200.0)
        if not inside and k > 0.02:
            dr.rect(X - 8, wy, TW - 56, wy + 252, outline=(*ORANGE, int(255 * k)), width=3, r=18)
            star(dr, X + 34, wy + 62, 17, (*ORANGE, int(255 * k)), 5)
            dr.text(X + 70, wy + 30, 'Welcome to Claude Code!', 50, 'monob', (*FG, int(255 * k)))
            dr.text(X + 70, wy + 112, '/help for help, /status for your current setup', S_HINT, 'mono', (*GREY, int(255 * k)))
            dr.text(X + 70, wy + 176, 'cwd: ~/Projects/deadletter-studio', S_HINT, 'mono', (*GREY, int(255 * k)))
    if f >= 6290: user(item_y(f, 'u1'), HEY)
    if f >= 6308: line(item_y(f, 'a1'), typedf('Yes?', 6308, 6312, f), bullet=FG)
    if f >= 6396: user(item_y(f, 'u2'), ASK)
    y = item_y(f, 'a2')
    if 6402 <= f < 6438:
        ph = (f // 4) % 4; r = (10, 14, 18, 14)[ph]
        star(dr, X + 14, y + 36, r, (*ORANGE, 255), 5)
        s = SPIN + '…'; dr.text(X + 44, y, s, S_MAIN, 'mono', (*ORANGE, 255))
        dr.text(X + 44 + dr.tlen(s + ' ', S_MAIN, 'mono'), y + 8, '(esc to interrupt)', S_HINT, 'mono', (*GREY, 255))
    if f >= 6438: line(y, typedf('Of course.', 6438, 6447, f), bullet=FG)
    if f >= 6446:
        yt = item_y(f, 'tool'); k = vis(yt)
        if k > 0.03:
            bw = dr.tlen('Bash(' + TOOL_CMD + ')', S_TOOL, 'mono')
            if inside: dr.rect(X - 22, yt - 10, X + 44 + bw + 22, yt + S_TOOL * 1.28 + 6, fill=(*BG, int(222 * k)), r=12)
            dr.circle(X + 14, yt + S_TOOL * 0.62, S_TOOL * 0.17, fill=(*GREEN, int(255 * k)))
            dr.text(X + 44, yt, 'Bash', S_TOOL, 'monob', (*FG, int(255 * k)))
            dr.text(X + 44 + dr.tlen('Bash', S_TOOL, 'monob'), yt, '(' + TOOL_CMD + ')', S_TOOL, 'mono', (*FG, int(255 * k)))
        for pos, s, lifted, _a in out_lines(f):
            yo = item_y(f, 'o%d' % pos); k = vis(yo)
            if k < 0.03: continue
            tx = X + 92
            if inside: dr.rect(X + 24, yo - 8, tx + dr.tlen(s, S_OUT, 'mono') + 22, yo + S_OUT * 1.28 + 4, fill=(*BG, int(222 * k)), r=10)
            if pos == 0: corner(dr, X + 52, yo, S_OUT, (*GREY, int(255 * k)))
            if lifted:
                dr.text(tx, yo, s[:1], S_OUT, 'mono', (*GREY, int(255 * k)))
                dr.text(tx + dr.tlen(s[:1], S_OUT, 'mono'), yo, s[1:], S_OUT, 'mono', (*DIM, int(150 * k)))
            else: dr.text(tx, yo, s, S_OUT, 'mono', (*GREY, int(255 * k)))
    if inside: return
    # the input line (ruled above and below), '? for shortcuts'; it leaves as the camera goes through the screen
    ia = 1.0 - ease((f - 6440) / 10.0) if f >= 6440 else 1.0
    if ia > 0.02:
        A = int(255 * ia)
        dr.rect(0, 1000, TW, TH, fill=(*BG, 255))
        dr.line([(X - 22, 1014), (TW - 50, 1014)], (*DIM, A), 2); dr.line([(X - 22, 1110), (TW - 50, 1110)], (*DIM, A), 2)
        s = typedf(HEY, 6263, 6284, f) if f < 6290 else typedf(ASK, 6337, 6391, f) if 6337 <= f < 6396 else ''
        dr.text(X, 1030, '> ' + s, S_MAIN, 'mono', (*FG, A))
        if (f // 8) % 2 == 0:
            w = dr.tlen('> ' + s, S_MAIN, 'mono'); dr.rect(X + w + 2, 1032, X + w + 30, 1032 + S_MAIN * 1.2, fill=(*FG, int(200 * ia)))
        dr.text(X, 1128, '? for shortcuts', S_HINT, 'mono', (*DIM, A))
    # the window's title bar masks what scrolled up
    dr.rect(0, 0, TW, 68, fill=(*TITLE, 255))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))): dr.circle(40 + i * 40, 34, 12, fill=(*c, 255))
    dr.text(TW / 2, 34, 'deadletter-studio — claude', 42, 'med', (*GREY, 255), anchor='mm')
    dr.line([(0, 68), (TW, 68)], (16, 16, 18, 255), 2)


def canvas(f):
    img = Image.new('RGBA', (TW, TH), (*BG, 255)); term(Dr(img), min(f, 6470)); return np.array(img)


def inside_layer(f):
    img = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); term(Dr(img, INS, 960 - 960 * INS, 540 - 600 * INS), f, inside=True); return img


# ---- Claude's correction: a small pane, lower left, frame space; clears before the card
RX, RY, RS = 70, 790, 52


def reply_lines(f):
    out = []
    if f >= 6493: out.append(('By the way,' if f >= 6508 else typedf('By the way,', 6493, 6508, f), 'mono', True))
    if f >= 6512:
        if f < 6527: s = typedf("it's pr", 6512, 6521, f)
        elif f < 6543: s = "it's pr"[:int(round(7 * (1 - clamp((f - 6527) / 16.0))))]
        elif f < 6564: s = ''
        else: s = typedf("it's pronounced", 6564, 6582, f)
        out.append((s, 'mono', False))
    if f >= 6600: out.append(('Porsh' + ('-uh.' if f >= 6609 else ''), 'monob', False))
    return out


def reply_alpha(f):
    if f < 6490 or f >= 6632: return 0.0
    return min(clamp((f - 6489) / 4.0), 1.0 - ease((f - 6623) / 8.0) if f >= 6623 else 1.0)


def reply(dr, f):
    a = reply_alpha(f)
    if a <= 0.01: return None
    L = reply_lines(f); n = max(1, len(L)) if f < 6600 else 3
    wmax = max([dr.tlen(s, RS, k) for s, k, _ in L] + [dr.tlen("it's pronounced", RS, 'mono')])
    x0, y0 = RX, RY + (3 - n) * 0 ; x1 = RX + 44 + wmax + 64; y1 = RY + 34 + 3 * (RS * 1.36) + 18
    dr.rect(x0, y0, x1, y1, fill=(*BG, int(214 * a)), outline=(*DIM, int(200 * a)), width=2, r=16)
    for i, (s, kind, bul) in enumerate(L):
        y = y0 + 26 + i * RS * 1.36
        if bul: dr.circle(x0 + 34, y + RS * 0.62, RS * 0.17, fill=(*FG, int(255 * a)))
        if s: dr.text(x0 + 66, y, s, RS, kind, (*FG, int(255 * a)))
        if i == len(L) - 1 and f < 6600 and (f // 7) % 2 == 0:
            cx = x0 + 66 + dr.tlen(s, RS, kind); dr.rect(cx + 4, y + 4, cx + 30, y + RS * 1.2, fill=(*FG, int(200 * a)))
    return (x0, y0, x1, y1)


# ---- the final card: the classifier's own output (section D's SIGNAL CLASSIFIER)
CG = (13, 14, 17); CFG = (236, 236, 232); CGREY = (138, 140, 146); CDIM = (70, 72, 78); UV = (150, 84, 255); RED = (232, 64, 52)
LABEL = 'NOT PURCHASE INTENT'


def card_conf(f):
    if f < F_CARD + 2: return 0.0
    if f >= F_STAMP: return 0.999
    return 0.999 * ease_out((f - (F_CARD + 2)) / float(F_STAMP - F_CARD - 2))


def card(dr, f):
    """the classifier's verdict, top right over the garage door: clear of her (x ~900, head y ~215-260) and of the 911 (y >= 337)"""
    if f < F_CARD - 3: return None
    u = clamp((f - (F_CARD - 3)) / 4.0); a = int(255 * u)
    s = 1.0 + 0.035 * (1 - ease_out(u))
    LS = 64; lw = dr.tlen(LABEL, LS, "dbold"); w = lw + 100; h = 254
    x1 = 1890; x0 = x1 - w; y0 = 44; y1 = y0 + h; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d = Dr(dr.img, s, cx - cx * s, cy - cy * s)
    d.rect(x0, y0, x1, y1, fill=(*CG, int(a * 0.93)), outline=(*CDIM, a), width=2, r=16)
    d.text(x0 + 50, y0 + 22, 'SIGNAL CLASSIFIER', 34, 'med', (*CGREY, a))
    d.text(x1 - 50, y0 + 22, 'SESSION 0042', 34, 'reg', (*CGREY, a), anchor='ra')
    live = 0.55 + 0.45 * math.sin(f * 0.21) if f < F_STAMP else 1.0
    d.circle(x1 - 50 - dr.tlen('SESSION 0042', 34, 'reg') - 24, y0 + 42, 8, fill=(int(232 * live + 20), 64, 52, a))
    d.line([(x0 + 50, y0 + 78), (x1 - 50, y0 + 78)], (*CDIM, a), 2)
    d.text(x0 + 50, y0 + 98, LABEL, LS, "dbold", (*CFG, a))
    c = card_conf(f); by = y0 + 214; bx0 = x0 + 50 + dr.tlen('CONFIDENCE', 34, 'med') + 28; bx1 = x1 - 50 - dr.tlen('100.0%', 52, 'dbold') - 28
    d.text(x0 + 50, by - 19, 'CONFIDENCE', 34, 'med', (*CGREY, a))
    d.rect(bx0, by - 6, bx1, by + 7, fill=(*CDIM, a), r=6)
    if c > 0.002: d.rect(bx0, by - 6, bx0 + (bx1 - bx0) * c, by + 7, fill=(*UV, a), r=6)
    pz = 1.0 + (0.10 * (1 - ease_out((f - F_STAMP) / 7.0)) if f >= F_STAMP else 0.0)
    vx, vy = x1 - 50, by - 32
    dv = Dr(dr.img, s * pz, vx - vx * s * pz, vy - vy * s * pz)
    dv.text(vx, vy, f'{c * 100:.1f}%', 52, 'dbold', (*CFG, a), anchor='ra')
    return (x0, y0, x1, y1)


# ---- her phone: status bar, the approved post b02 in the feed, the app's own nav
_PH = None
POST = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'feed2', 'cards', 'b02.png'))
POST2 = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'feed2', 'cards', 'c09.png'))


def phone_screen():
    global _PH
    if _PH is None:
        B = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'animatic2', 'work', 'B')); sys.path.insert(0, B)
        import ig_ui as G
        img = Image.new('RGB', (G.P(G.W), G.P(G.H)), (255, 255, 255)); d = ImageDraw.Draw(img)
        top = G.P(G.UI['status']); Wp = G.P(G.W)
        c1 = Image.open(POST).convert('RGB'); c1 = c1.resize((Wp, int(c1.height * Wp / c1.width)), Image.LANCZOS); img.paste(c1, (0, top))
        c2 = Image.open(POST2).convert('RGB'); c2 = c2.resize((Wp, int(c2.height * Wp / c2.width)), Image.LANCZOS); img.paste(c2, (0, top + c1.height))
        G.status_bar(img, d)
        d.rectangle((0, 0, G.P(92), G.P(G.UI['status']) - 1), fill=(255, 255, 255))
        d.text((G.P(46), G.P(28)), '5:47', font=G.F_B(16.5), fill=G.BLACK, anchor='mm')
        G.nav(img)
        _PH = np.array(img.resize((G.W * 2, G.H * 2), Image.LANCZOS).convert('RGBA'))
    return _PH


if __name__ == '__main__':                          # key frames -> logs/textfit (records for tools/text_fit_check.py) + pngs
    sys.path.insert(0, '~/Projects/deadletter-studio')
    from studio.textfit import Recorder
    out = os.path.join(HERE, 'logs', 'textfit'); os.makedirs(out, exist_ok=True)
    for f in (6262, 6284, 6312, 6388, 6420, 6447, 6452, 6460):
        with Recorder((TW, TH), 'O4_term_%d' % f) as rec:
            img = Image.new('RGBA', (TW, TH), (*BG, 255))
            with rec.container((0, 0, TW, TH), 'laptop screen'): term(Dr(img), f)
        rec.save(out); img.convert('RGB').save(os.path.join(out, 'term_%d.png' % f))
    for f in (6456, 6470, 6490, 6500, 6521, 6540, 6570, 6590, 6605, 6615, 6630, 6640, 6658, 6662, 6700):
        img = Image.new('RGBA', (1920, 1080), (*BG, 255)); dr = Dr(img)
        bx = reply(Dr(Image.new('RGBA', (1920, 1080))), f); cb = card(Dr(Image.new('RGBA', (1920, 1080))), f)
        with Recorder((1920, 1080), 'O4_frame_%d' % f) as rec:
            with rec.container((0, 0, 1920, 1080), 'frame'): term(Dr(img, INS, 960 - 960 * INS, 540 - 600 * INS), f, inside=True)
            if bx:
                with rec.container(bx, 'reply pane'): reply(dr, f)
            if cb:
                with rec.container(cb, 'classifier card'): card(dr, f)
        rec.save(out); img.convert('RGB').save(os.path.join(out, 'frame_%d.png' % f))
    print('ui4 key frames written to', os.path.relpath(out, HERE))
