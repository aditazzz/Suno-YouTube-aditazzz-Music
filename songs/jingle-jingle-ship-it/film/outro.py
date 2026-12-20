"""Frame 7: the ending's layout (outro.png) and the last card (outro_ho.png).
  PY look_v5/outro.py   -> build/look_v5/outro.png, build/look_v5/outro_ho.png (+ checks/outro.txt)
The terminal strip is the same real Claude Code window as session.py (cc_window)."""
import os, sys, math, glob
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pipe as P
from session import cc_window, drop_shadow, mono, W, H, OUT, ROOT

FS = 40; COLS = 44
INKW = (236, 240, 248)

def dashed_line(d, p0, p1, fill, width=3, dash=16, gap=11):
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0); n = max(1, int((L + gap) // (dash + gap)))
    step = (L + gap) / n; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for i in range(n):
        a = i * step; b = a + step - gap
        d.line([(x0 + ux * a, y0 + uy * a), (x0 + ux * b, y0 + uy * b)], fill=fill, width=width)
def dashed_box(d, box, fill, r=26, width=3):
    x0, y0, x1, y1 = box
    dashed_line(d, (x0 + r, y0), (x1 - r, y0), fill, width); dashed_line(d, (x0 + r, y1), (x1 - r, y1), fill, width)
    dashed_line(d, (x0, y0 + r), (x0, y1 - r), fill, width); dashed_line(d, (x1, y0 + r), (x1, y1 - r), fill, width)
    for cx, cy, a in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)):
        d.arc([cx - r, cy - r, cx + r, cy + r], a + 12, a + 78, fill=fill, width=width)
def dashed_ellipse(d, box, fill, width=3, n=22):
    for i in range(n): d.arc(box, i * 360 / n, i * 360 / n + 360 / n * 0.58, fill=fill, width=width)
def ctext(d, cx, y, s, f, fill):
    b = f.getbbox(s); x = round(cx - (b[0] + b[2]) / 2); d.text((x, y - b[1]), s, font=f, fill=fill); return d.textbbox((x, y - b[1]), s, font=f)
def overlaps(a, b): return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])

def outro_rows():
    return [
        ("user", "Can we make one more?"),
        ("text", [("  ⎿  ", "dim"), ("You've reached your usage limit. Again.", "err")]),
        ("blank",),
        ("user", "On both?"),
        ("blank",),
        ("text", [("⏺", "fg"), " On both."]),
    ]

def build_outro():
    im = P.backdrop("night", seed=6, centre=(0.5, 0.62)).convert("RGB")
    snow_y = 1004; P.sugar_snow(im, y=snow_y, seed=9)
    win, info = cc_window(outro_rows(), COLS, FS, title="~ — ✳ Claude Code — claude — 44×6", pad_rows=0.3)
    ww, wh = win.size
    # ---- top band: the terminal strip (left) + the two usage bars (right), one block centred in the frame
    barw, barh = 470, 44; colgap = 76
    blockw = ww + colgap + barw; bx0 = round((W - blockw) / 2); ty = 60
    tbox = (bx0, ty, bx0 + ww, ty + wh)
    drop_shadow(im, tbox, radius=round(10 * FS / 17), blur=38, dy=22, alpha=105)
    im.paste(win, (tbox[0], tbox[1]), win)
    d = ImageDraw.Draw(im)
    fl = mono(50); colx0 = tbox[2] + colgap; colbox = (colx0, ty, colx0 + barw, ty + wh); ccx = colx0 + barw / 2
    lab_h = fl.getbbox("Ultra #1 · 100%"); lh_ = lab_h[3] - lab_h[1]; lgap = 20; ggap = 62
    group = lh_ + lgap + barh; total = 2 * group + ggap; gy = (ty + ty + wh) / 2 - total / 2
    bars = []; labels = []
    for i, name in enumerate(("Ultra #1 · 100%", "Ultra #2 · 100%")):
        y = round(gy + i * (group + ggap))
        lb = ctext(d, ccx, y, name, fl, INKW); labels.append(lb)
        bar = P.candy_bar(barw, barh, 100); by = y + lh_ + lgap; im.paste(bar, (colx0, by), bar); bars.append((colx0, by, colx0 + barw, by + barh))
    # ---- the marked empty areas (the cast comes from the hero stills session: build/hero_v4)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov); DASH = (255, 255, 255, 150); FILL = (255, 255, 255, 14)
    f34 = mono(34)
    bench = (300, 548, 1120, 992); santa = (1300, 548, 1700, 992)
    heads = [("her head", (455, 572, 625, 762)), ("Claude's head", (795, 572, 965, 762)), ("Santa's head", (1415, 572, 1585, 762))]
    for z in (bench, santa):
        od.rounded_rectangle(z, radius=26, fill=FILL); dashed_box(od, z, DASH)
    for name, hb in heads:
        od.ellipse(hb, fill=(255, 255, 255, 18)); dashed_ellipse(od, hb, (255, 214, 120, 210))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    NOTE = (214, 222, 240); HEAD = (255, 222, 150)
    zl = []
    zl.append(ctext(d, (bench[0] + bench[2]) / 2, 806, "the bench: her + Claude", f34, NOTE))
    zl.append(ctext(d, (bench[0] + bench[2]) / 2, 856, "(hero still goes here)", f34, NOTE))
    zl.append(ctext(d, (santa[0] + santa[2]) / 2, 806, "Santa", f34, NOTE))
    zl.append(ctext(d, (santa[0] + santa[2]) / 2, 856, "paddle reads 429", f34, NOTE))
    zl.append(ctext(d, (santa[0] + santa[2]) / 2, 906, "(hero still)", f34, NOTE))
    hl = [ctext(d, (hb[0] + hb[2]) / 2, (hb[1] + hb[3]) / 2 - 17, "head", f34, HEAD) for _, hb in heads]
    # a few flakes in the open sky between the blocks (never on a head zone, the strip or a bar)
    pad = lambda b_, m: (b_[0] - m, b_[1] - m, b_[2] + m, b_[3] + m)
    fl_boxes = []
    for i, (fx, fy, fsz) in enumerate([(150, 610, 38), (212, 842, 26), (1210, 640, 30), (1206, 900, 24), (1800, 640, 34), (1782, 880, 26), (52, 300, 24), (1846, 478, 22)]):
        fk = P.flake(fsz, seed=60 + i); P.paste(im, fk, fx - fk.width // 2, fy - fk.height // 2)
        fl_boxes.append((fx - fk.width // 2, fy - fk.height // 2, fx + fk.width // 2, fy + fk.height // 2))
    # ---- checks
    P.check("outro: top block (terminal strip + usage bars) centred in frame", (tbox[0], ty, colbox[2], ty + wh), (0, 0, W, H), axis="x")
    for i in range(2):
        P.check(f"outro: label 'Ultra #{i + 1} · 100%' centred on its bar", labels[i], (bars[i][0], labels[i][1], bars[i][2], labels[i][3]), axis="x")
    P.check("outro: the two usage bars + labels centred on the strip's height", (colx0, labels[0][1], colx0 + barw, bars[1][3]), colbox, axis="xy")
    P.check("outro: bench note centred in the bench area", (min(zl[0][0], zl[1][0]), zl[0][1], max(zl[0][2], zl[1][2]), zl[1][3]), (bench[0], zl[0][1], bench[2], zl[1][3]), axis="x")
    P.check("outro: Santa note centred in Santa's area", (min(z[0] for z in zl[2:]), zl[2][1], max(z[2] for z in zl[2:]), zl[4][3]), (santa[0], zl[2][1], santa[2], zl[4][3]), axis="x")
    everything = [("terminal strip", tbox)] + [(f"usage bar {i + 1}", b) for i, b in enumerate(bars)] + [(f"bar label {i + 1}", b) for i, b in enumerate(labels)]
    for hname, hb in heads:
        clear = min(hb[1] - b[3] for _, b in everything); hit = [n for n, b in everything if overlaps(pad(hb, 40), b)]
        P.CHECKS.append(f"{'PASS' if not hit and clear >= 60 else 'FAIL'}  outro: {hname} zone is clear: nearest panel edge is {clear:.0f} px above it; touching: {hit or 'nothing'}")
    hit = [n for n, b in everything for m, c in everything if n < m and overlaps(b, c)]
    P.CHECKS.append(f"{'PASS' if not hit else 'FAIL'}  outro: strip, bars and labels overlap each other: {hit or 'none'}")
    hitf = [fb for fb in fl_boxes for _, ob in everything + [(n, hb) for n, hb in heads] if overlaps(pad(fb, 8), ob)] + [fb for fb in fl_boxes for ob in zl if overlaps(pad(fb, 8), ob)]
    P.CHECKS.append(f"{'PASS' if not hitf else 'FAIL'}  outro: {len(fl_boxes)} snowflakes, {len(hitf)} touching a panel, a note or a head zone")
    P.CHECKS.append(f"INFO  outro: terminal type {FS} px (line {info['lh']:.0f} px = 1/{H / info['lh']:.1f} of frame); bar labels 50 px type; notes for the build (not in the film) 34 px")
    im.save(os.path.join(OUT, "outro.png")); print("outro.png", "strip", tbox, "bars", bars, "labels", labels)

def build_ho():
    im = P.backdrop("night", seed=12, centre=(0.5, 0.46)).convert("RGB")
    snow_y = 1000; P.sugar_snow(im, y=snow_y, seed=14)
    a, ia, xh = P.fit_piped("ho, ho, ho.", 1500, 250, seed=5)
    f = mono(52); line = "Santa is at capacity. Try again Dec 26."
    lb0 = f.getbbox(line); lh_ = lb0[3] - lb0[1]; ha = ia[3] - ia[1]; gap = 96
    total = ha + gap + lh_; sky = (0, 0, W, snow_y - 40); cy = (sky[1] + sky[3]) / 2; y0 = cy - total / 2
    ba = P.put(im, a, ia, W / 2, y0 + ha / 2)
    d = ImageDraw.Draw(im); lb = ctext(d, W / 2, round(y0 + ha + gap), line, f, (226, 232, 246))
    pad = lambda b_, m: (b_[0] - m, b_[1] - m, b_[2] + m, b_[3] + m)
    fl_boxes = []
    for i, (fx, fy, fsz) in enumerate([(150, 190, 40), (1766, 168, 34), (1590, 96, 22), (96, 610, 26), (1826, 590, 30), (392, 890, 26), (1508, 894, 30), (930, 92, 26)]):
        fk = P.flake(fsz, seed=80 + i); P.paste(im, fk, fx - fk.width // 2, fy - fk.height // 2)
        fl_boxes.append((fx - fk.width // 2, fy - fk.height // 2, fx + fk.width // 2, fy + fk.height // 2))
    P.check("outro_ho: 'ho, ho, ho.' centred in frame (x)", ba, (0, 0, W, H), axis="x")
    P.check("outro_ho: 'Santa is at capacity. Try again Dec 26.' centred in frame (x)", lb, (0, 0, W, H), axis="x")
    P.check("outro_ho: both lines as one block, centred in the sky above the snow", (min(ba[0], lb[0]), ba[1], max(ba[2], lb[2]), lb[3]), sky, axis="xy")
    hitf = [fb for fb in fl_boxes for ob in (ba, lb) if overlaps(pad(fb, 10), ob)]
    P.CHECKS.append(f"{'PASS' if not hitf else 'FAIL'}  outro_ho: {len(fl_boxes)} snowflakes, {len(hitf)} touching the words")
    P.CHECKS.append(f"INFO  outro_ho: piped x-height {xh} px; small line 52 px type = 1/{H / 52:.1f} of frame height, {lb[2] - lb[0]:.0f} px wide")
    import parcel as _PC; _PC.tiny_present(im, *(1740, 1046))      # the hidden present (added by the lead)
    im.save(os.path.join(OUT, "outro_ho.png")); print("outro_ho.png", "ho", ba, "line", lb, "xh", xh)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build_outro(); build_ho(); P.save_checks("outro")
    a = Image.open(os.path.join(OUT, "outro.png")).convert("RGB").resize((800, 450), Image.LANCZOS); b = Image.open(os.path.join(OUT, "outro_ho.png")).convert("RGB").resize((800, 450), Image.LANCZOS)
    sh = Image.new("RGB", (1600, 450)); sh.paste(a, (0, 0)); sh.paste(b, (800, 0)); sh.save(os.path.join(HERE, "term_work", "outro_pair.jpg"), quality=88)
