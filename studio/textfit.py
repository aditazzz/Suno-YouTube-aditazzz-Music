"""Text that fits its box, for anything baked with PIL (screen inserts, plates, textures, covers).

The studio rule: text never spills over, is cut by, or touches the edge of the box it belongs to.
Remotion/HTML frames are checked in the DOM by tools/textfit/FitProbe.tsx; PIL-drawn text goes through here:

    from studio import textfit
    # 1. draw text that must fit a box: wraps, then shrinks down to min_px, else raises TextDoesNotFit
    textfit.fit_text(draw, "DO NOT DISTURB", (x0, y0, x1, y1), font, min_px=34, pad=12)
    # 2. or leave your drawing code as is and record/verify every draw.text(...) call:
    with textfit.Recorder(image_size=(w, h), name="board") as rec:
        with rec.container((x0, y0, x1, y1), "price tag"):      # text drawn inside must stay inside (minus pad)
            d.text(...)
    rec.assert_ok()                                            # raises with the list of problems
    rec.save(build_dir)                                        # textfit_<name>.json, read by tools/text_fit_check.py

Boxes are (x0, y0, x1, y1) in image pixels. pad defaults to 12 px at 1440p height and scales with image height.
"""
from __future__ import annotations
import json, os
from PIL import ImageDraw, ImageFont

__all__ = ["TextDoesNotFit", "default_pad", "wrap_lines", "measure_block", "fit_text", "Recorder", "check_records", "load_reports"]


class TextDoesNotFit(Exception):
    pass


def default_pad(image_h: int = 1440) -> int:
    return max(2, round(12 * image_h / 1440))


def _variant(font, size):
    if isinstance(font, ImageFont.FreeTypeFont):
        return font.font_variant(size=size)
    raise TypeError("fit_text needs a FreeTypeFont (ImageFont.truetype) so it can shrink it")


def wrap_lines(draw, text, font, max_w, spacing_px=0):
    """Greedy word wrap to max_w; an unbreakable word wider than max_w stays on its own line (the caller then sees it overflow)."""
    out = []
    for para in str(text).split("\n"):
        cur = ""
        for w in para.split(" "):
            t = (cur + " " + w).strip() if cur else w
            if cur and draw.textlength(t, font=font) > max_w:
                out.append(cur); cur = w
            else:
                cur = t
        out.append(cur)
    return out


def measure_block(draw, lines, font, line_gap=1.12, anchor_x="l"):
    """Tight ink bbox (x0,y0,x1,y1) of lines drawn from (0,0) top-left at font.size*line_gap pitch, and the pitch."""
    pitch = round(font.size * line_gap)
    x0 = y0 = 1e9; x1 = y1 = -1e9
    for i, ln in enumerate(lines):
        if not ln:
            continue
        w = draw.textlength(ln, font=font)
        ox = {"l": 0, "m": -w / 2, "r": -w}[anchor_x]
        b = draw.textbbox((ox, i * pitch), ln, font=font, anchor="la")
        x0 = min(x0, b[0]); y0 = min(y0, b[1]); x1 = max(x1, b[2]); y1 = max(y1, b[3])
    if x0 > x1:
        return (0, 0, 0, 0), pitch
    return (x0, y0, x1, y1), pitch


def fit_text(draw, text, box, font, min_px=34, pad=None, fill=(0, 0, 0, 255), align="l", valign="m", line_gap=1.12, draw_it=True, recorder=None):
    """Fit `text` inside `box` minus `pad`: wrap to the width, shrink the font one px at a time down to min_px.
    Raises TextDoesNotFit when even min_px does not fit (shorten the copy or enlarge the box). Returns
    dict(size, lines, bbox) where bbox is the tight ink box in image pixels. align l/m/r, valign t/m/b."""
    x0, y0, x1, y1 = box
    if pad is None:
        pad = default_pad(getattr(getattr(draw, "_image", None), "size", (0, 1440))[1])
    iw, ih = (x1 - x0) - 2 * pad, (y1 - y0) - 2 * pad
    if iw <= 0 or ih <= 0:
        raise TextDoesNotFit(f"box {box} is smaller than the padding {pad}")
    start = int(font.size)
    for size in range(start, int(min_px) - 1, -1):
        f = _variant(font, size) if size != start else font
        lines = wrap_lines(draw, text, f, iw)
        bb, pitch = measure_block(draw, lines, f, line_gap, align)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        if w <= iw + 0.5 and h <= ih + 0.5:
            oy = {"t": y0 + pad, "m": y0 + (y1 - y0 - h) / 2, "b": y1 - pad - h}[valign] - bb[1]
            ox = {"l": x0 + pad - bb[0], "m": (x0 + x1) / 2, "r": x1 - pad}[align]
            anc = {"l": "la", "m": "ma", "r": "ra"}[align]
            ink = None
            for i, ln in enumerate(lines):
                if not ln:
                    continue
                if draw_it:
                    draw.text((ox, oy + i * pitch), ln, font=f, fill=fill, anchor=anc)
                b = draw.textbbox((ox, oy + i * pitch), ln, font=f, anchor=anc)
                ink = b if ink is None else (min(ink[0], b[0]), min(ink[1], b[1]), max(ink[2], b[2]), max(ink[3], b[3]))
            rec = {"text": str(text)[:60], "box": list(box), "pad": pad, "size": size, "bbox": [round(v, 1) for v in ink]}
            r = recorder or Recorder.active
            if r is not None:
                r.records.append({**rec, "container": list(box), "container_name": "fit_text", "via": "fit_text"})
            return {"size": size, "lines": lines, "bbox": ink, "pad": pad}
    raise TextDoesNotFit(f"{str(text)[:40]!r} does not fit {box} with pad {pad} even at {min_px}px: shorten the copy or enlarge the box")


class Recorder:
    """Context manager that logs every ImageDraw.text / multiline_text call (ink bbox, container) so the output can be checked."""
    active = None

    def __init__(self, image_size, name="image", pad=None):
        self.size = tuple(image_size); self.name = name; self.pad = pad if pad is not None else default_pad(self.size[1])
        self.records = []; self._stack = []; self._orig = None; self.paused = False

    def container(self, box, name="box"):
        rec = self

        class _C:
            def __enter__(s):
                rec._stack.append((tuple(box), name)); return rec

            def __exit__(s, *a):
                rec._stack.pop()
        return _C()

    def skip(self):
        """with rec.skip(): draw on a scratch image (a rotated tape, a decal) whose pixels are not this image's; then record its
        final placed ink box yourself with rec.add(text, bbox, container)."""
        rec = self

        class _S:
            def __enter__(s):
                rec.paused = True

            def __exit__(s, *a):
                rec.paused = False
        return _S()

    def add(self, text, bbox, container=None, name="box"):
        self.records.append({"text": str(text)[:60], "bbox": [round(v, 1) for v in bbox], "container": list(container) if container else None,
                             "container_name": name, "size": None, "via": "add"})

    def __enter__(self):
        Recorder.active = self
        rec = self
        self._orig = (ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.multiline_text)
        orig_text, orig_multi = self._orig

        def text(d, xy, text, fill=None, font=None, anchor=None, *a, **k):
            r = orig_text(d, xy, text, fill, font, anchor, *a, **k)
            try:
                if str(text).strip() and not rec.paused:
                    kk = {x: k[x] for x in ("stroke_width", "features", "language", "embedded_color") if x in k}
                    bb = d.textbbox(xy, str(text), font=font, anchor=anchor, **{x: v for x, v in kk.items() if x in ("stroke_width",)})
                    c = rec._stack[-1] if rec._stack else None
                    rec.records.append({"text": str(text)[:60], "bbox": [round(v, 1) for v in bb], "container": list(c[0]) if c else None,
                                        "container_name": c[1] if c else None, "size": getattr(font, "size", None), "via": "draw.text"})
            except Exception as e:  # never break drawing because of the recorder
                rec.records.append({"text": str(text)[:60], "error": str(e)})
            return r
        ImageDraw.ImageDraw.text = text
        return self

    def __exit__(self, *a):
        ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.multiline_text = self._orig
        Recorder.active = None

    def problems(self):
        return check_records(self.records, self.size, self.pad)

    def assert_ok(self):
        p = self.problems()
        if p:
            raise TextDoesNotFit(f"{self.name}: {len(p)} text blocks do not fit: " + "; ".join(f"{x['text']!r} {x['kind']}" for x in p[:6]))

    def save(self, folder):
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"textfit_{self.name}.json")
        json.dump({"name": self.name, "image_size": list(self.size), "pad": self.pad, "records": self.records}, open(path, "w"))
        return path


def check_records(records, image_size, pad):
    """Re-measure from the recorded ink boxes: inside the image (minus pad), inside the declared container (minus pad), not overlapping."""
    W, H = image_size; bad = []
    for r in records:
        if "bbox" not in r:
            continue
        x0, y0, x1, y1 = r["bbox"]; p = r.get("pad", pad)
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H:
            bad.append({**r, "kind": "offimage"})
        elif x0 < p or y0 < p or x1 > W - p or y1 > H - p:
            bad.append({**r, "kind": "image-edge"})
        c = r.get("container")
        if c:
            cx0, cy0, cx1, cy1 = c
            if x0 < cx0 - 0.5 or y0 < cy0 - 0.5 or x1 > cx1 + 0.5 or y1 > cy1 + 0.5:
                bad.append({**r, "kind": "outside"})
            elif x0 < cx0 + p or y0 < cy0 + p or x1 > cx1 - p or y1 > cy1 - p:
                bad.append({**r, "kind": "tight"})
    ink = [r for r in records if "bbox" in r]
    for i in range(len(ink)):
        for j in range(i + 1, len(ink)):
            a, b = ink[i]["bbox"], ink[j]["bbox"]
            w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
            if w > 4 and h > 4:
                bad.append({"text": ink[i]["text"] + "  x  " + ink[j]["text"], "bbox": [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])], "kind": "overlap"})
    return bad


def load_reports(folder):
    out = []
    for dp, _, fs in os.walk(folder):
        for f in fs:
            if f.startswith("textfit_") and f.endswith(".json"):
                out.append(json.load(open(os.path.join(dp, f))))
    return out
