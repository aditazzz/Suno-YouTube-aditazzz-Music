"""epic_open comp (Dec 13): section A frames 0-480 -> a staging folder (1920x1080 JPEG q92, same as comp_c2). CPU only.
  0-225    the garage: epic_open/frames (the new opening 0-150, Cut 2's move 151-160 re-rendered without the jack handle, 161-240 Cut 2's own PNGs linked)
  226-446  unchanged from Cut 2 (not written unless asked: same sources, same picture)
  447-480  the message with the three colour windows snapped to the SUNG words: measured on the vocal stem, "purple" 15.17 s (f455),
           "yellow" 15.50 (f465), "red" 15.83 (f475). Cut 2 had 447/461/480 (447 is her breath, 461 the second syllable of purple, 480 the
           "an" after red). The windows' footage stays Cut 2's garage frames on Cut 2's clock, and "red" swells into Cut 2's own pop, so
           film frame 481 on (epic_pixel's range) is Cut 2's picture exactly: nothing to re-make there.
    venv python comp_epic.py a b [--force]      frames a..b-1 -> seg_new/        venv python comp_epic.py --frames f,f"""
import os, sys, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OLD_G = os.path.join(B, 'cut2', 'work', 'A', 'garage', 'frames'); NEW_G = os.path.join(HERE, 'frames'); OUT = os.path.join(HERE, 'seg_new')
_argv = sys.argv; sys.argv = [_argv[0], '--gdir', NEW_G, '--out', OUT]
sys.path.insert(0, os.path.join(B, 'cut2', 'work', 'A'))
import comp_c2 as CC
sys.argv = _argv
K = CC.K; C2 = K.C2; MU = C2.MU
from PIL import Image, ImageDraw
C2.GARAGE = OLD_G                                   # window crops and the glass reflections keep reading Cut 2's garage
OLDF = dict(MU.WORD_F); NEWF = {'purple': 455, 'yellow': 465, 'red': 475}
if '--oldkeys' in sys.argv: NEWF = dict(OLDF)       # (check: with Cut 2's keys this comp must reproduce Cut 2's frames)
MU.WORD_F = dict(NEWF)
def _red_s(fr): return max(0.0, (fr - 476) / 6.0)   # 0 at ui 476 (film 475), 1 at ui 482 (film 481), where Cut 2's own pop takes over
def window_img(word, fr, size):
    W_ = C2.WIN[word]; t = W_['f0'] + (fr - OLDF[word]) * 0.5; t = min(W_['f1'], max(W_['f0'], t)); a = int(math.floor(t)); b = min(W_['f1'], a + 1)
    ia = C2.garage_crop(word, a)
    if b != a and t - a > 0.01: ia = Image.blend(ia, C2.garage_crop(word, b), t - a)
    return ia.resize(size, Image.LANCZOS)
def bubble_canvas(fr):
    h = C2.hires(); S = h['scale']; cv = h['fill'].copy()
    for word, (x0, y0, x1, y1) in C2.WB.items():
        k = (fr - NEWF[word]) / 6.0
        if k <= 0: continue
        ko = (fr - OLDF[word]) / 6.0
        if word == 'red' and NEWF[word] != OLDF[word]:
            grow = (1 + 0.16 * math.sin(min(1, ko) * math.pi) * (1 if ko < 1 else 0)) if fr >= 482 else 1 + 0.16 * math.sin(_red_s(fr) / 3.0 * math.pi)
        else: grow = 1 + 0.16 * math.sin(min(1, k) * math.pi) * (1 if k < 1 else 0)
        cxp, cyp = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * grow, (y1 - y0) / 2 * grow
        bx = [int(round((cxp - hw - h['x0']) * S)), int(round((cyp - hh - h['y0']) * S)), int(round((cxp + hw - h['x0']) * S)), int(round((cyp + hh - h['y0']) * S))]
        size = (bx[2] - bx[0], bx[3] - bx[1]); wi = window_img(word, fr, size)
        m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=int(9 * S), fill=int(255 * min(1, k * 3)))
        cv.paste(wi, (bx[0], bx[1]), m)
        ed = ImageDraw.Draw(cv); ed.rounded_rectangle((bx[0], bx[1], bx[2] - 1, bx[3] - 1), radius=int(9 * S), outline=(255, 255, 255, int(150 * min(1, k * 3))), width=max(2, int(0.5 * S)))
    cv.alpha_composite(h['shadow']); cv.alpha_composite(h['text'])
    return cv, (h['x0'], h['y0'], h['x0'] + cv.width / S, h['y0'] + cv.height / S)
def word_pills(fr):
    out = {}
    for w_, c in (('purple', MU.UV), ('yellow', MU.YEL), ('red', MU.RED)):
        k = (fr - NEWF[w_]) / 5.0
        if w_ == 'red' and NEWF[w_] != OLDF[w_]: k = (fr - OLDF[w_]) / 5.0 if fr >= 482 else (max(1e-3, _red_s(fr) * 0.4) if fr > NEWF[w_] else 0.0)
        out[w_] = (c, k)
    return out
C2.window_img = window_img; C2.bubble_canvas = bubble_canvas; MU.word_pills = word_pills
def render(a, b, force=False): return CC.render(a, b, force)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if '--frames' in sys.argv:
        fs = [int(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]; print('comp_epic frames', sum(CC.render(f, f + 1, True) for f in fs)); sys.exit(0)
    args = [x for x in sys.argv[1:] if not x.startswith('--')]; a, b = int(args[0]), int(args[1])
    from multiprocessing import Pool
    ch = [(s, min(b, s + 6), '--force' in sys.argv) for s in range(a, b, 6)]
    with Pool(6) as P: n = sum(P.starmap(render, ch))
    print('comp_epic', a, b, 'wrote', n, '->', OUT, flush=True)
