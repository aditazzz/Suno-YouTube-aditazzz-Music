"""Render the film (or part of it) from the scene modules.
  python render.py frames [t0 t1]     -> film_v5/frames/f_%05d.jpg (1280x720) for the whole film or seconds t0..t1
  python render.py scene <id>         -> frames of that scene + build/cut5/scenes/<id>.mp4 (with the song) + a 3-per-second sheet
  python render.py mux                -> build/cut5/rough_720.mp4 (all frames + the song)
  python render.py sheets [step]      -> build/cut5/watch/w_XXX.jpg contact sheets, a frame every step seconds (default 1/3 s), from the frames
  python render.py still <t> [out]    -> one full-size frame (1920x1080 PNG) at t seconds
Env: JJ_J = worker processes (default 12)."""
import os, sys, math, importlib, subprocess, traceback, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes"))
import core as C, timeline as TL
import numpy as np, cv2
from PIL import Image, ImageDraw
FD = os.path.join(C.HERE, "frames"); OW, OH = 1280, 720; _M = {}
def module(sid):
    if sid not in _M:
        f = os.path.join(C.HERE, "scenes", sid + ".py"); _M[sid] = importlib.import_module(sid if os.path.exists(f) else "stub")
    return _M[sid]
def full(t):
    sid = TL.scene_at(t)[0]
    try: im = module(sid).render(t)
    except Exception:
        tb = traceback.format_exc(); open(os.path.join(C.HERE, "render_errors.log"), "a").write(f"--- {sid} t={t:.3f}\n{tb}\n")
        im = Image.new("RGB", (C.W, C.H), (150, 30, 30)); ImageDraw.Draw(im).text((60, 60), f"ERROR in {sid} at {t:.2f}s\n" + tb[-900:], font=C.mono(28), fill=(255, 255, 255))
    if im.size != (C.W, C.H): im = im.resize((C.W, C.H), Image.LANCZOS)
    return im.convert("RGB")
def work(i):
    cv2.setNumThreads(1); a = cv2.resize(np.asarray(full(i / C.FPS)), (OW, OH), interpolation=cv2.INTER_AREA)
    Image.fromarray(a).save(os.path.join(FD, f"f_{i:05d}.jpg"), quality=93, subsampling=0); return i
def frames(f0, f1):
    from multiprocessing import Pool
    os.makedirs(FD, exist_ok=True); t = time.time(); n = 0
    with Pool(int(os.environ.get("JJ_J", "12"))) as pl:
        for i in pl.imap_unordered(work, range(f0, f1), chunksize=4): n += 1
    print(f"frames {f0}..{f1 - 1} ({n}) in {time.time() - t:.0f} s", flush=True)
X264 = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-profile:v", "high", "-level", "4.0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]
def mux(f0, f1, out, crf=20):
    os.makedirs(os.path.dirname(out), exist_ok=True); t0 = f0 / C.FPS; dur = (f1 - f0) / C.FPS
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(C.FPS), "-start_number", str(f0), "-i", os.path.join(FD, "f_%05d.jpg"), "-ss", f"{t0:.4f}", "-t", f"{dur:.4f}", "-i", C.AUDIO,
           "-frames:v", str(f1 - f0)] + X264 + ["-crf", str(crf), "-c:a", "aac", "-b:a", "192k", "-shortest", out]
    subprocess.run(cmd, check=True); print("wrote", out, f"{os.path.getsize(out) / 1e6:.1f} MB", flush=True)
def sheet(f0, f1, out_prefix, step=1 / 3, cols=6, rows=5, tw=266):
    th = int(tw * 9 / 16); idx = [int(round(f0 + k * step * C.FPS)) for k in range(int((f1 - f0) / (step * C.FPS)) + 1) if f0 + k * step * C.FPS < f1]; per = cols * rows; outs = []
    for p in range(0, len(idx), per):
        sh = Image.new("RGB", (cols * tw, rows * (th + 18)), (20, 20, 24)); d = ImageDraw.Draw(sh)
        for k, i in enumerate(idx[p:p + per]):
            f = os.path.join(FD, f"f_{i:05d}.jpg")
            if not os.path.exists(f): continue
            x, y = (k % cols) * tw, (k // cols) * (th + 18); sh.paste(Image.open(f).resize((tw, th), Image.LANCZOS), (x, y)); d.text((x + 4, y + th + 1), f"{i / C.FPS:7.2f}s  f{i}  {TL.scene_at(i / C.FPS)[0]}", font=C.mono(12), fill=(230, 230, 230))
        o = f"{out_prefix}_{p // per:03d}.jpg"; os.makedirs(os.path.dirname(o), exist_ok=True); sh.save(o, quality=84); outs.append(o)
    return outs
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "frames":
        a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, C.DUR); frames(int(round(a * C.FPS)), min(C.NFRAMES, int(round(b * C.FPS))))
    elif cmd == "scene":
        for sid in sys.argv[2:]:
            s = TL.get(sid); f0, f1 = int(round(s[1] * C.FPS)), min(C.NFRAMES, int(round(s[2] * C.FPS))); frames(f0, f1); mux(f0, f1, os.path.join(C.CUT, "scenes", sid + ".mp4")); print("\n".join(sheet(f0, f1, os.path.join(C.CUT, "scenes", sid + "_sheet"))))
    elif cmd == "mux": mux(0, C.NFRAMES, os.path.join(C.CUT, "rough_720.mp4"), crf=int(sys.argv[2]) if len(sys.argv) > 2 else 21)
    elif cmd == "sheets":                      # sheets [step] [t0 t1]: the watch sheets (whole film, or a range into film_v5/_watch_<t0>)
        step = float(sys.argv[2]) if len(sys.argv) > 2 else 1 / 3
        if len(sys.argv) > 4: a, b = float(sys.argv[3]), float(sys.argv[4]); print("\n".join(sheet(int(round(a * C.FPS)), min(C.NFRAMES, int(round(b * C.FPS))), os.path.join(C.HERE, f"_watch_{int(a):03d}"), step=step)))
        else: print("\n".join(sheet(0, C.NFRAMES, os.path.join(C.CUT, "watch", "w"), step=step)))
    elif cmd == "still":
        t = float(sys.argv[2]); out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(C.HERE, f"_still_{t:.2f}.png"); full(t).save(out); print(out)
