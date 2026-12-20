"""Shared by the exterior shots (the advent building at night): window flashes, cached neighbours' frames for the through-window moves."""
import os, importlib
import numpy as np
from PIL import Image
import core as C, pipe as P, timeline as TL
_I = {}
def scene_frame(sid, t):
    """another scene's frame at time t (cached per process): what is seen inside a window as the camera flies in or out."""
    k = (sid, round(t, 3))
    if k not in _I:
        try:
            m = importlib.import_module(sid if os.path.exists(os.path.join(C.HERE, "scenes", sid + ".py")) else "stub"); _I[k] = m.render(t).convert("RGB")
        except Exception: _I[k] = C.ground(TL.get(sid)[4], seed=3)
    return _I[k]
WCOL = [(255, 214, 206), (206, 246, 214), (210, 226, 255), (232, 220, 255), (255, 226, 190), (255, 244, 190)]      # the lettering colours, as light
def flash(img, wins, amounts, color=(255, 246, 206), colors=None):
    """flashes on window panes: amounts = {window index 0..11: 0..1}; negative = the pane dims. colors: per window index (default warm white)."""
    if not any(abs(v) > 0.01 for v in amounts.values()): return img
    a = np.asarray(img, np.float32).copy()
    for i, v in amounts.items():
        if abs(v) <= 0.01: continue
        x0, y0, x1, y1 = [int(q) for q in wins[i]]
        if v < 0: a[y0:y1, x0:x1] *= (1 + max(v, -0.9)); continue
        col = np.array(colors[i % len(colors)] if colors else color, np.float32); v = min(1.0, v)
        a[y0:y1, x0:x1] += (col - a[y0:y1, x0:x1]) * v * 0.80
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
def sleigh_sprite(S=120):
    import parcel as PC
    k = ("sleigh", S)
    if k not in _I: _I[k] = PC.parcel(4, S)
    return _I[k]
def shrink(rect, k):
    """a 16:9 rect scaled by k about its centre (k < 1 = the camera a little closer)."""
    cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2; w, h = (rect[2] - rect[0]) * k, (rect[3] - rect[1]) * k; return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
def break_shot(t, t0, t1, target, next_sid, launch=None, push_dur=1.5, title=True):
    """An instrumental break outside: the advent windows of the building on the beat ('cal' framing). The PROD sleigh with the present leaves
    window `launch` (1..12) and flies off between the roofs, the windows chase on the beats in the lettering colours, the target window answers,
    and the camera ends close on window `target`, exactly where core.enter() of the next scene (next_sid, starting at t1) picks up."""
    import math
    if abs(t0 - 185.40) < 0.01 and os.path.exists(os.path.join(C.HERE, "scenes", "brk2.py")):          # break 2 has its own picture (the deliveries arrive)
        return importlib.import_module("brk2").render(t)
    plate = C._plate_cfg() is not None; bld, wins = C.building(title=False); k = C.bu(); cal = C.framing("cal"); beats = C.beats_in(t0 - 0.05, t1); fl = {}
    for j_, b in enumerate(beats):                                  # a chase round the calendar: three windows a beat, the target answering every beat
        for j in range(3):
            i = (j_ * 5 + 2 + j * 4) % 12
            if i != target - 1: fl[i] = max(fl.get(i, 0), C.pulse(t, [b], 5))
    fl[target - 1] = C.pulse(t, beats, 4)
    tp = t1 - push_dur; fade = 1 - C.prog(t, tp - 0.2, 0.5); fl = {i: v * fade for i, v in fl.items()}
    img = flash(bld, wins, fl, colors=WCOL)
    cfg = C._plate_cfg()
    if cfg and "sign" in cfg:                                       # the SHIP IT! roof sign blinks on the beat
        sx0, sy0, sx1, sy1 = cfg["sign"]; a_ = np.asarray(img, np.float32).copy(); v = min(1.0, C.pulse(t, beats, 4.5)) * fade
        a_[sy0:sy1, sx0:sx1] = np.clip(a_[sy0:sy1, sx0:sx1] * (1 + 0.55 * v) + 18 * v, 0, 255); img = Image.fromarray(a_.astype(np.uint8), "RGB")
    if title and not plate:                                         # (stand-in building only: its title is in this framing and hops on every beat)
        xh, seed, cy = C.title_spec(); C.title_sprite().draw(img, C.W / 2, cy - sum(C.hop(t, b, 12, 0.22) for b in beats) * fade)
    if launch:                                                      # shipped: the sleigh climbs out of its window and away between the roofs
        im, (ax, ay), bb = sleigh_sprite(int(110 * k)); u = C.prog(t, t0 + 0.25, 2.6)
        if 0 < u < 1:
            w0 = wins[launch - 1]; p0 = ((w0[0] + w0[2]) / 2, (w0[1] + w0[3]) / 2); p1 = (p0[0] + 300 * k, p0[1] - 150 * k); p2 = (cal[2] + 260 * k, cal[1] + 0.34 * (cal[3] - cal[1])); e = C.ease_in(u, 1.6)
            x = (1 - e) ** 2 * p0[0] + 2 * (1 - e) * e * p1[0] + e * e * p2[0]; y = (1 - e) ** 2 * p0[1] + 2 * (1 - e) * e * p1[1] + e * e * p2[1]; kk = C.lerp(0.22, 1.15, e)
            im2 = im.resize((max(2, int(im.width * kk)), max(2, int(im.height * kk))), Image.LANCZOS).rotate(6 + 8 * (1 - e), resample=Image.BICUBIC, expand=True)
            for j in range(1, 7):                                   # a few flakes in its wake
                ee = max(0.0, e - 0.035 * j); xx = (1 - ee) ** 2 * p0[0] + 2 * (1 - ee) * ee * p1[0] + ee * ee * p2[0]; yy = (1 - ee) ** 2 * p0[1] + 2 * (1 - ee) * ee * p1[1] + ee * ee * p2[1]
                f = C.flake_sprite(int((22 - 2 * j) * k), P.PAL[("white", "lilac", "yellow")[j % 3]], seed=j); P.paste(img, f, int(xx - 60 * k * kk - f.width / 2), int(yy + 10 * k * math.sin(j * 2.1) - f.height / 2))
            P.paste(img, im2, int(x - im2.width / 2), int(y - im2.height / 2))
    bump = 0.022 * min(1.2, C.pulse(t, beats, 7)) * fade                        # the frame bumps in on every beat
    if t < tp: out = C.crop_rect(img, shrink(cal, 1 - bump))
    else: out = C.through_window(img, wins[target - 1], scene_frame(next_sid, t1 + TL.ENTER), C.ENTER_U0 * C.ease(C.prog(t, tp, push_dur)), reveal=0.22, start=shrink(cal, 1 - bump))
    return C.snow(out, t, n=80, seed=1, fluffy=True)
