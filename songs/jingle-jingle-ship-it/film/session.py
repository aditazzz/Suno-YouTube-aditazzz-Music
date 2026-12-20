"""Frame 2, window 1: the real Claude Code terminal (Rate Limited's, rebuilt from her screenshot: songs/rate-limited/remotion/src/blocks/real/ClaudeCode.tsx
and refs/claude_code_terminal*.png) sitting in the new look. Also the shared terminal renderer (cc_window) that outro.py uses.

  PY look_v5/session.py            -> build/look_v5/session.png (+ checks/session.txt)
  PY look_v5/session.py term       -> look_v5/term_work/term_only.png (the window alone, no pipe.py needed)
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); STUDIO = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(ROOT, "build", os.environ.get("JJ_OUT", "look_v6")); WORK = os.path.join(HERE, "term_work")
W, H = 1920, 1080
SS = 2                                                     # supersample; everything is drawn at 2x and reduced once

# sampled from her real terminal (Rate Limited's tokens)
C = dict(bg=(255, 255, 255), title=(89, 89, 89), titleRule=(230, 230, 230), edge=(174, 174, 174), fg=(0, 0, 0), dim=(153, 153, 153), rule=(189, 189, 189),
         ph=(169, 169, 169), caret=(146, 146, 146), mascot=(213, 119, 91), eye=(0, 0, 0), amber=(254, 192, 47), green=(83, 185, 104), err=(171, 43, 63),
         userBg=(240, 240, 240), red=(255, 95, 87), yellow=(249, 199, 45), greenL=(61, 197, 94), folder=(183, 228, 247), link=(177, 186, 247))
CC_VERSION = "v2.1.318"

_fc = {}
def mono(px, bold=False):
    k = ("m", px, bold)
    if k not in _fc:
        f = ImageFont.truetype("/System/Library/Fonts/SFNSMono.ttf", px)
        try: f.set_variation_by_name("Bold" if bold else "Regular")
        except Exception: pass
        _fc[k] = f
    return _fc[k]
def sans(px, weight="Semibold"):
    k = ("s", px, weight)
    if k not in _fc:
        try:
            f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", px); f.set_variation_by_name(weight)
        except Exception:
            f = ImageFont.truetype(os.path.join(STUDIO, "assets/fonts/Inter-SemiBold.otf"), px)
        _fc[k] = f
    return _fc[k]
def dingbat(px):
    k = ("d", px)
    if k not in _fc: _fc[k] = ImageFont.truetype("/System/Library/Fonts/ZapfDingbats.ttf", px)
    return _fc[k]

SPECIAL = set("⏺❯✻✳✢✶✽⎿─⏵█")

def cc_window(rows, cols, fs, title=None, pad_rows=0, view_rows=None, scroll_n=None):
    """rows: list of
         ("head", i, segs)     header row i (0..2): the mascot slice + text at column 11
         ("text", segs)        segs = [(string, colour key or rgb, bold)]
         ("user", string)      her message: the grey band, "> " + text
         ("rule",) ("blank",)
       view_rows: the window is this many lines tall whatever the content; when the transcript is longer, whole rows scroll off the top
       (the way a real terminal does), the header and mascot included.
       Returns (RGBA window at 1x, info) ; info['rows'] = [(y0, y1)] per row in window px, info['cw'], info['lh'], info['padX']."""
    s = SS; f = fs * s
    fr, fb = mono(f), mono(f, True)
    cw = fr.getlength("M"); lh = 1.2 * f; ui = f / 17.0
    padX = round(cw * 1.6); padY = round(lh * 0.15); bar = round(28 * ui)
    heights = [lh * 1.3 if r[0] == "user" else lh for r in rows]
    content_h = sum(heights) + pad_rows * lh; view_h = content_h if view_rows is None else view_rows * lh; scroll = 0.0
    if scroll_n is not None: scroll = sum(heights[:scroll_n])                 # rows already scrolled off (a terminal never scrolls back)
    elif content_h > view_h + 0.5:
        for hh in heights:
            if scroll >= content_h - view_h - 0.5: break
            scroll += hh
    ww = round(cols * cw + 2 * padX); wh = round(bar + 2 * padY + view_h)
    rad = round(10 * ui)
    im = Image.new("RGBA", (ww, wh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, ww - 1, wh - 1], radius=rad, fill=C["bg"] + (255,), outline=C["edge"] + (255,), width=max(1, round(0.6 * ui)))
    # title bar
    d.line([(1, bar), (ww - 2, bar)], fill=C["titleRule"], width=max(1, round(0.6 * ui)))
    for i, c in enumerate([C["red"], C["yellow"], C["greenL"]]):
        x0 = (9 + i * 20) * ui; y0 = 8 * ui
        d.ellipse([x0, y0, x0 + 12 * ui, y0 + 12 * ui], fill=c, outline=tuple(int(v * 0.86) for v in c), width=max(1, round(0.5 * ui)))
    rowsN = (len(rows) + pad_rows) if view_rows is None else int(round(view_rows))
    ttl = title or f"~ — ✳ Claude Code — claude — {cols}×{rowsN}"
    ft = sans(round(13 * ui)); fd = dingbat(round(12 * ui))
    parts = ttl.split("✳"); gap = 5 * ui; fw = 16 * ui
    tw = sum(ft.getlength(p) for p in parts) + (len(parts) - 1) * fd.getlength("✳")
    x = (ww - (fw + gap + tw)) / 2; ym = bar / 2
    # folder icon (the ref's light-blue folder)
    fx, fy, k = x, ym - 6.5 * ui, ui
    d.polygon([(fx + 0.5 * k, fy + 2 * k), (fx + 1.7 * k, fy + 0.8 * k), (fx + 5.6 * k, fy + 0.8 * k), (fx + 7 * k, fy + 2.4 * k), (fx + 15.5 * k, fy + 2.4 * k), (fx + 15.5 * k, fy + 5 * k), (fx + 0.5 * k, fy + 5 * k)], fill=C["folder"])
    d.rounded_rectangle([fx + 0.5 * k, fy + 2.4 * k, fx + 15.5 * k, fy + 12.4 * k], radius=1.2 * k, fill=C["folder"])
    x += fw + gap
    for i, p in enumerate(parts):
        d.text((x, ym), p, font=ft, fill=C["title"], anchor="lm"); x += ft.getlength(p)
        if i < len(parts) - 1: d.text((x, ym), "✳", font=fd, fill=C["title"], anchor="lm"); x += fd.getlength("✳")
    info = dict(rows=[], cw=cw / s, lh=lh / s, padX=padX / s, bar=bar / s, scroll=scroll / s, size=(round(ww / s), round(wh / s)))
    win_im, win_d = im, d; top0 = bar + padY
    im = Image.new("RGBA", (ww, int(math.ceil(max(content_h, scroll + view_h))) + 4), C["bg"] + (255,)); d = ImageDraw.Draw(im)      # the transcript layer

    def col(c): return C[c] if isinstance(c, str) else tuple(c)
    def glyph(ch, x, y0, h, c):
        """the handful of glyphs SF Mono has no drawing for, drawn as Terminal shows them; cell = (x, y0, cw, h)"""
        cy = y0 + h / 2
        if ch == "⏺":
            r = f * 0.27; cx = x + cw / 2; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        elif ch == "─":
            t = max(1, round(f * 0.055)); d.rectangle([x - 1, cy - t / 2, x + cw + 1, cy + t / 2], fill=c)
        elif ch == "⎿":
            t = max(1, round(f * 0.055)); x1 = x + cw * 0.22
            d.rectangle([x1, y0 + h * 0.08, x1 + t, cy + h * 0.16], fill=c); d.rectangle([x1, cy + h * 0.16 - t, x + cw, cy + h * 0.16], fill=c)
        elif ch == "⏵":
            d.polygon([(x + cw * 0.15, cy - h * 0.185), (x + cw * 0.75, cy), (x + cw * 0.15, cy + h * 0.185)], fill=c)
        elif ch == "█":
            d.rectangle([x, y0, x + cw, y0 + h], fill=c)
        elif ch in "✻✳✢✶✽":
            g = dingbat(round(f * 0.86)); d.text((x + cw / 2, cy), ch, font=g, fill=c, anchor="mm")
        elif ch == "❯":
            g = dingbat(round(f * 0.9)); d.text((x + cw / 2, cy), ch, font=g, fill=c, anchor="mm")
    def segs_draw(segs, x, y0, h):
        base = y0 + h / 2 + f * 0.355
        for seg in segs:
            seg = (seg,) if isinstance(seg, str) else tuple(seg)
            st = seg[0]; c = col(seg[1] if len(seg) > 1 else "fg"); b = seg[2] if len(seg) > 2 else False; fnt = fb if b else fr
            run = ""; rx = x
            for ch in st:
                if ch in SPECIAL:
                    if run: d.text((rx, base), run, font=fnt, fill=c, anchor="ls")
                    glyph(ch, x, y0, h, c); x += cw; run = ""; rx = x
                else:
                    run += ch; x += cw
            if run: d.text((rx, base), run, font=fnt, fill=c, anchor="ls")
        return x

    y = 0; head_top = None
    for r, hh in zip(rows, heights):
        kind = r[0]
        if kind == "head":
            if r[1] == 0: head_top = y
            segs_draw(r[2], padX + 11 * cw, y, hh)
        elif kind == "text": segs_draw(r[1], padX, y, hh)
        elif kind == "user":
            d.rectangle([1, y, ww - 2, y + hh], fill=C["userBg"]); segs_draw([("> " + r[1], "fg", False)], padX, y, hh)
        elif kind == "rule": segs_draw([("─" * cols, "rule", False)], padX, y, hh)
        info["rows"].append(((y - scroll + top0) / s, (y + hh - scroll + top0) / s)); y += hh
    if head_top is not None:                                # the mascot, in character cells, measured off her screenshot
        def R(x0, x1, y0, y1, c): d.rectangle([padX + x0 * cw, head_top + y0 * lh, padX + x1 * cw - 1, head_top + y1 * lh - 1], fill=c)
        R(1.1, 8.1, 0, 2.0, C["mascot"]); R(0.46, 1.1, 0.57, 0.96, C["mascot"]); R(8.1, 8.74, 0.57, 0.96, C["mascot"])
        R(2.56, 3.13, 0.57, 0.96, C["eye"]); R(6.07, 6.64, 0.57, 0.96, C["eye"])
        for x0 in (1.1, 2.1, 6.53, 7.53): R(x0, x0 + 0.57, 2.0, 2.57, C["mascot"])
    vis = im.crop((2, int(round(scroll)), ww - 2, int(round(scroll)) + int(round(view_h)))); im = win_im; im.paste(vis, (2, int(round(top0))))
    # the corners: clip to the rounded window
    m = Image.new("L", (ww, wh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, ww - 1, wh - 1], radius=rad, fill=255)
    im.putalpha(m)
    import numpy as _np, cv2 as _cv2                      # an exact 2x box reduction (4x faster than LANCZOS; the film renders this every frame)
    a = _np.asarray(im).copy(); a[..., :3][a[..., 3] == 0] = 255
    out = Image.fromarray(_cv2.resize(a, (round(ww / s), round(wh / s)), interpolation=_cv2.INTER_AREA), "RGBA")
    return out, info

def scroll_count(rows, view_rows):
    """how many leading rows a window of view_rows lines has scrolled off to show the end of rows (whole rows only)."""
    hs = [1.3 if r[0] == "user" else 1.0 for r in rows]; over = sum(hs) - view_rows; n = 0; acc = 0.0
    while acc < over - 0.01 and n < len(hs): acc += hs[n]; n += 1
    return n

def drop_shadow(canvas, box, radius=24, blur=46, dy=30, alpha=120, spread=-6):
    """soft product-photo shadow under a window"""
    x0, y0, x1, y1 = box
    sh = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([x0 - spread, y0 + dy - spread, x1 + spread, y1 + dy + spread], radius=radius, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    tight = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(tight).rounded_rectangle([x0 + 4, y0 + 8, x1 - 4, y1 + 10], radius=radius, fill=90)
    tight = tight.filter(ImageFilter.GaussianBlur(9))
    dark = Image.new("RGB", canvas.size, (4, 8, 22))
    canvas.paste(dark, (0, 0), sh); canvas.paste(dark, (0, 0), tight)

FS = 40; COLS = 44
def session_rows(spin="Checking it twice…"):
    return [
        ("head", 0, [("Claude Code", "fg", True), (" " + CC_VERSION, "dim")]),
        ("head", 1, [("Fable 5.2 · Claude Ultra", "dim")]),
        ("head", 2, [("~/north-pole", "dim")]),
        ("blank",),
        ("user", "Can you write my letter to Santa?"),
        ("blank",),
        ("text", [("⏺", "green"), (" "), ("Write", "fg", True), ("(letter_to_santa_FINAL_v2.md)",)]),
        ("blank",),
        ("user", "A Claude subscription."),
        ("blank",),
        ("text", [("✻ " + spin, "mascot"), (" (3s · esc to interrupt)", "dim")]),
        ("blank",),
        ("rule",),
        ("text", [("❯", "fg", True), (" "), ("█", "caret")]),
        ("rule",),
        ("text", [("  "), ("⏵⏵ auto mode on", "amber"), (" (shift+tab to cycle)", "dim")]),
    ]

def build():
    sys.path.insert(0, HERE); import pipe as P
    im = P.backdrop("night", seed=2).convert("RGB")
    win, info = cc_window(session_rows(), COLS, FS)
    ww, wh = win.size
    tx = W - 84 - ww; ty = round((H - wh) / 2)
    tbox = (tx, ty, tx + ww, ty + wh)
    P.sugar_snow(im, y=1012, seed=4)
    # a string of lights across the top, above the window
    P.string_lights(im, (-30, 22), (W + 30, 30), sag=40, n=17, seed=5)
    drop_shadow(im, tbox, radius=round(10 * FS / 17))
    im.paste(win, (tx, ty), win)
    # the left column: "dear santa," piped in two lines, the candy-cane usage bar and its label under it
    colbox = (60, ty, tx - 40, ty + wh); cx = (colbox[0] + colbox[2]) / 2
    XH = 86
    a, ia = P.piped("dear", xh=XH, seed=3); b, ib = P.piped("santa,", xh=XH, seed=8)
    ha = ia[3] - ia[1]; hb = ib[3] - ib[1]; gap = 30
    barw, barh = 420, 44; fl = mono(50); label = "97% used"
    lb0 = fl.getbbox(label); lw = lb0[2] - lb0[0]; lh_ = lb0[3] - lb0[1]; lgap = 26; bgap = 84
    total = ha + gap + hb + bgap + barh + lgap + lh_
    y0 = (ty + ty + wh) / 2 - total / 2
    ba = P.put(im, a, ia, cx, y0 + ha / 2); bb = P.put(im, b, ib, cx, y0 + ha + gap + hb / 2)
    by = round(y0 + ha + gap + hb + bgap); bx = round(cx - barw / 2)
    bar = P.candy_bar(barw, barh, 97); im.paste(bar, (bx, by), bar)
    bbar = (bx, by, bx + barw, by + barh)
    d = ImageDraw.Draw(im)
    ly = by + barh + lgap - lb0[1]; lx = round(cx - lw / 2 - lb0[0])
    d.text((lx, ly), label, font=fl, fill=(238, 241, 248))
    lb = d.textbbox((lx, ly), label, font=fl)
    pad = lambda b_, m: (b_[0] - m, b_[1] - m, b_[2] + m, b_[3] + m)
    # asterisk flakes placed by hand around the lettering (none touching a word, the bar or the window)
    fl_boxes = []
    for i, (fx, fy, fsz) in enumerate([(100, 196, 40), (584, 226, 30), (52, 668, 32), (606, 690, 26), (372, 916, 34), (128, 872, 24), (340, 150, 22)]):
        fk = P.flake(fsz, seed=30 + i); P.paste(im, fk, fx - fk.width // 2, fy - fk.height // 2)
        fl_boxes.append((fx - fk.width // 2, fy - fk.height // 2, fx + fk.width // 2, fy + fk.height // 2))
    hit = [fb for fb in fl_boxes for ob in (pad(tbox, 8), pad(ba, 8), pad(bb, 8), pad(bbar, 8), pad(lb, 8)) if not (fb[2] < ob[0] or fb[0] > ob[2] or fb[3] < ob[1] or fb[1] > ob[3])]
    P.CHECKS.append(f"{'PASS' if not hit else 'FAIL'}  session: {len(fl_boxes)} snowflakes, {len(hit)} touching a word, the bar, the label or the window")
    # checks
    P.check("session: 'dear' on the left column axis", ba, colbox, axis="x")
    P.check("session: 'santa,' on the left column axis", bb, colbox, axis="x")
    P.check("session: candy bar 97% on the left column axis", bbar, colbox, axis="x")
    P.check("session: '97% used' label on the bar's axis", lb, (colbox[0], bbar[1], colbox[2], bbar[3]), axis="x")
    stack = (min(ba[0], bb[0], bx), ba[1], max(ba[2], bb[2], bx + barw), lb[3])
    P.check("session: left stack (dear santa, + bar + label) centred on the column and the terminal's height", stack, colbox, axis="xy")
    P.check("session: terminal window vertical centre in frame", tbox, (tbox[0], 0, tbox[2], H), axis="xy")
    P.check("session: terminal + left column block centred in frame (x)", (colbox[0], ty, tbox[2], ty + wh), (0, 0, W, H), axis="x")
    P.CHECKS.append(f"INFO  session: terminal type {FS} px, line {info['lh']:.1f} px = 1/{H / info['lh']:.1f} of frame height; '97% used' label 50 px type; piped x-height {XH} px")
    P.save_checks("session")
    import parcel as _PC; _PC.tiny_present(im, *(330, 1046))      # the hidden present (added by the lead)
    os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, "session.png"))
    print("session.png", "term", tbox, "col", colbox, "dear", ba, "santa", bb, "bar", bbar, "label", lb)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "term":
        os.makedirs(WORK, exist_ok=True); win, info = cc_window(session_rows(), COLS, FS)
        bg = Image.new("RGB", (win.width + 120, win.height + 120), (22, 34, 66)); drop_shadow(bg, (60, 60, 60 + win.width, 60 + win.height)); bg.paste(win, (60, 60), win)
        bg.save(os.path.join(WORK, "term_only.png")); print(win.size, info["cw"], info["lh"])
    else: build()
