"""Video review pages: pause a clip on any frame and leave a note on that exact frame (the way Imaginative
Prompting reviewed video), then approve the clip or mark it Needs changes. Same screening-room look and database
behaviour as studio/review.py's still pages.

  python3 -m studio.review_video songs/<slug> <batch> --clips clips.yaml      # round 1: encode the clips, write the page
  python3 -m studio.review_video songs/<slug> <batch> --answers answers.json  # decisions + frame notes -> REVIEW_round_N.md
  python3 -m studio.review_video songs/<slug> <batch> --next changes.yaml [--clips clips.yaml]   # next round, same page

Out: songs/<slug>/build/review/<batch>/: index.html, video/<id>.mp4, img/<id>.jpg (posters), publish_files.json,
state.json, critique_sheet.jpg, round_N/answers.json, REVIEW_round_N.md.
Publish index.html as an Artifact: files = every path in publish_files.json (mp4s are 1280x720 H.264 High@4.0, faststart, <= 8 MB each:
the 1080p Level 5.0 ~15 MB parts did not play in the phone viewer), capabilities {db: {}}, icon "film". Collections: `round_N` (one doc per clip id:
decision "approve" | "changes", note; and `_overall`: note, done) and `notes_round_N` (one doc per frame note:
{clip, frame, time, clip_time, shot, note, created}).

CLIPS (clips.yaml):
  heading, covers, top_notes: [..], fps (default 24), audio: <wav> (optional: overrides the song's audio, e.g. a guide track), edl: <csv with columns shot,new_frames "a-b"> (shot IDs inside a clip),
  clips: [{id, title, src, start_frame, notes?, shots?: [{id, a, b}]}]
  src is a directory of numbered frames (f01337.png ...; start_frame defaults to the first number) or an mp4 whose first
  frame is `start_frame` of the film. A clip may also list `src_list:` of directories to chain end to end (a scene run).
  listen: {src: <the whole film mp4>, label: ...} (optional): ONE continuous 480p file at the top of the page for sound and flow
  (frame notes stay on the parts). Parts get a 10 ms audio fade in/out at each edge (--audio-fade SEC, 0 = off).
CHANGES (changes.yaml): changed: {clip id: "what changed, one line"}, reopened: {clip id: why}, top_notes: [..]
  Clips in `changed` are re-encoded from clips.yaml; other approved clips stay as they were.
ENCODE CACHE: video/<id>.key.json records each part's source (path + size + mtime; a frame folder's listing hash),
  start_frame, fps, audio and encode settings. A re-run with only notes/top_notes/titles changed reuses the parts and only
  rewrites index.html / publish_files.json / state.json (~1 s instead of ~50 s). Delete a .key.json to force a re-encode.
PORTRAIT / SHORTS / CARDS:
  size: "720x1280" (spec level; default 1280x720) encodes portrait parts and shows a portrait player.
  clip `audio: source` (or spec `clip_audio: source`) keeps the mp4's own soundtrack instead of the song WAV (a Short's own
  mix and fades). clip `trim: [a, b]` takes frames a..b of an mp4 src (one long cut split into <= 8 MB parts); frame numbers
  are then the cut's own (start_frame defaults to a). spec `pos_suffix` (default "in the film"). The listen file follows the
  same audio mode (`listen: {audio: source}` or spec `clip_audio: source`).
SOUNDTRACK GUARD: song.yaml `review_audio: <wav>` (the film's real soundtrack when it differs from `audio`, e.g. a
  replaced vocal) feeds every part and the listen file unless clips.yaml sets `audio:`. song.yaml `review_audio_check:
  {ref: <wav>, window: [a, b]}` measures every page file covering the window against ref and exits before writing the page
  if any correlates below 0.98.
  A clips entry with `img:` instead of `src:` is a still CARD (cover, title, description, pinned comment ...): shown as an
  image with Approve / Needs changes + a note; no player, no frame notes.
"""
import argparse, csv, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile

import yaml

from studio import config
from studio.review import _notes, load_state, save_state, _tc

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 8 * 1024 * 1024   # 1080p L5.0 ~15 MB parts wouldn't play in the phone viewer; 720p High@4.0 <= 8 MB does
VF = "scale=1280:720:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p"
# Audio: every part used to start and stop hard mid-waveform (a click at each edge, and
# 5 parts cut from loud music to digital zero), on ffmpeg's native AAC at 160k. Now: AudioToolbox AAC 192k (nulls ~4 dB
# closer to the WAV than native 160k, no transient smear at part 11's 3:05.5) and a short fade in/out at each part edge.
AUDIO_FADE = 0.010   # s; --audio-fade 0 turns it off
AUDIO_BR = "192k"
W, H = 1280, 720   # spec `size: "720x1280"` for portrait (main() sets these and VF)


def _aac():
    encs = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    return "aac_at" if re.search(r"\baac_at\b", encs) else "aac"


AAC = _aac()
# bump ENC when encode_clip's settings change: every cached part then re-encodes (the key also holds VF and MAX_BYTES)
ENC = f"720p high@4.0 slow crf23-35 g12 {AAC}{AUDIO_BR} 48k fade{{fade}} poster>6 v2"


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def _frames_of(src):
    """-> (printf pattern, first number, count) for a directory of numbered frames."""
    files = sorted(f for f in os.listdir(src) if re.search(r"\d+\.(png|jpg|jpeg)$", f))
    if not files:
        sys.exit(f"review_video: no numbered frames in {src}")
    m = re.match(r"^(.*?)(\d+)\.(png|jpg|jpeg)$", files[0])
    pre, digits, ext = m.group(1), m.group(2), m.group(3)
    first = int(digits)
    nums = [int(re.match(r"^.*?(\d+)\.", f).group(1)) for f in files]
    if nums != list(range(first, first + len(nums))):
        miss = sorted(set(range(first, nums[-1] + 1)) - set(nums))
        sys.exit(f"review_video: {src} has gaps (missing e.g. {miss[:5]}); only complete shots go in a clip")
    return os.path.join(src, f"{pre}%0{len(digits)}d.{ext}"), first, len(nums)


def _edl_shots(edl, fps_lo, fps_hi):
    out = []
    if not edl:
        return out
    for r in csv.DictReader(open(edl, encoding="utf-8")):
        m = re.match(r"^\s*(\d+)\s*-\s*(\d+)\s*$", r.get("new_frames", ""))
        if not m:
            continue
        a, b = int(m.group(1)), int(m.group(2))
        if b >= fps_lo and a <= fps_hi:
            out.append({"id": r["shot"], "a": a, "b": b})
    return sorted(out, key=lambda x: x["a"])


def _probe_frames(mp4):
    r = run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
             "-of", "csv=p=0", mp4])
    return int(r.stdout.strip())


def encode_clip(clip, spec, song, out, fps):
    """Encode one clip (frames or mp4, + the song's audio for that frame range) to 720p High@4.0, <= 8 MB. -> n frames."""
    vid = os.path.join(out, "video", f"{clip['id']}.mp4")
    os.makedirs(os.path.dirname(vid), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="rvclip_")
    try:
        srcs = clip.get("src_list") or [clip["src"]]
        if len(srcs) == 1 and os.path.isfile(srcs[0]):
            if clip.get("trim"):                         # frames a..b of a long cut (the 9:16 edits in parts)
                ta, tb = (int(x) for x in clip["trim"])
                inp = ["-ss", f"{ta / fps:.5f}", "-i", srcs[0]]
                start = int(clip.get("start_frame", ta))
                n = tb - ta + 1
            else:
                inp = ["-i", srcs[0]]
                start = int(clip["start_frame"])
                n = _probe_frames(srcs[0])
        else:
            parts, start, n, expect = [], None, 0, None
            for s in srcs:
                pat, first, cnt = _frames_of(os.path.expanduser(s))
                if start is None:
                    start = int(clip.get("start_frame", first))
                elif first != expect:
                    sys.exit(f"review_video: {clip['id']}: {s} starts at {first}, expected {expect} (a scene run must be contiguous)")
                expect = first + cnt
                parts.append((pat, first, cnt)); n += cnt
            if len(parts) == 1:
                inp = ["-framerate", str(fps), "-start_number", str(parts[0][1]), "-i", parts[0][0]]
            else:                                        # chain with a concat list of frames via symlinks
                d = os.path.join(tmp, "seq"); os.makedirs(d)
                k = 0
                for pat, first, cnt in parts:
                    for j in range(cnt):
                        os.symlink(pat % (first + j), os.path.join(d, f"{k:06d}.png" if pat.endswith("png") else f"{k:06d}.jpg")); k += 1
                inp = ["-framerate", str(fps), "-i", os.path.join(d, "%06d." + ("png" if parts[0][0].endswith("png") else "jpg"))]
        clip["start_frame"], clip["n"] = start, n
        dur = n / fps
        src_audio = _audio_mode(clip, spec) == "source"
        has_audio = src_audio or os.path.exists(song["audio"])
        vf = VF
        for crf in (23, 25, 27, 29, 31, 33, 35):
            cmd = ["ffmpeg", "-y", "-v", "error", *inp]
            if src_audio:                                # the clip's own soundtrack (a Short's mix), same seek as the picture
                cmd += ["-map", "0:v:0", "-map", "0:a:0"]
                if AUDIO_FADE > 0:
                    cmd += ["-af", f"afade=t=in:st=0:d={AUDIO_FADE},afade=t=out:st={max(0.0, dur - AUDIO_FADE):.5f}:d={AUDIO_FADE}"]
                cmd += ["-c:a", AAC, "-b:a", AUDIO_BR, "-ar", "48000", "-ac", "2"]
            elif has_audio:
                cmd += ["-ss", f"{start / fps:.5f}", "-t", f"{dur:.5f}", "-i", song["audio"], "-map", "0:v:0", "-map", "1:a:0"]
                if AUDIO_FADE > 0:                       # the part edges never click (in at 0, out ending exactly at the last frame)
                    cmd += ["-af", f"afade=t=in:st=0:d={AUDIO_FADE},afade=t=out:st={max(0.0, dur - AUDIO_FADE):.5f}:d={AUDIO_FADE}"]
                cmd += ["-c:a", AAC, "-b:a", AUDIO_BR, "-ar", "48000", "-ac", "2"]
            cmd += ["-vf", vf, "-r", str(fps), "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                    "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709:fullrange=off",
                    "-g", "12", "-movflags", "+faststart", "-t", f"{dur:.5f}", vid]
            run(cmd)
            if os.path.getsize(vid) <= MAX_BYTES:
                break
            print(f"  {clip['id']}: {os.path.getsize(vid) / 1e6:.1f} MB at crf {crf}, trying higher")
        else:
            sys.exit(f"review_video: {clip['id']} is still over 8 MB at crf 35; split it into acts (two clips)")
        clip["crf"] = crf
        # poster: first non-black frame (mean luma > 6 of 0..255), never black
        pick = _first_bright(vid, n)
        img = os.path.join(out, "img", f"{clip['id']}.jpg")
        os.makedirs(os.path.dirname(img), exist_ok=True)
        run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-vf", f"select=eq(n\\,{pick}),scale={W}:-2:flags=lanczos", "-frames:v", "1",
             "-q:v", "3", img])
        clip["poster_frame"] = pick
        return n
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------ encode cache: reuse a part whose source, range and settings are unchanged
def _stat(p):
    st = os.stat(p)
    return [st.st_size, st.st_mtime_ns]


def _cache_key(clip, song, fps):
    srcs = []
    for s in clip.get("src_list") or [clip["src"]]:
        p = os.path.abspath(os.path.expanduser(s))
        if os.path.isfile(p):
            srcs.append([p] + _stat(p))
        else:                                        # frame folder: name + size + mtime of every frame
            h = hashlib.sha1()
            for e in sorted(os.scandir(p), key=lambda e: e.name):
                if re.search(r"\d+\.(png|jpg|jpeg)$", e.name):
                    st = e.stat()
                    h.update(f"{e.name}:{st.st_size}:{st.st_mtime_ns};".encode())
            srcs.append([p, h.hexdigest()])
    au = song["audio"]
    k = {"enc": ENC.format(fade=AUDIO_FADE), "vf": VF, "max_bytes": MAX_BYTES, "fps": fps, "start_frame": clip.get("start_frame"), "srcs": srcs,
         "audio": [os.path.abspath(au)] + _stat(au) if os.path.exists(au) else None}
    if clip.get("_audio_mode"):                      # only when set, so existing batches keep their cached parts
        k["audio_mode"] = clip["_audio_mode"]
    if clip.get("trim"):
        k["trim"] = [int(x) for x in clip["trim"]]
    return k


def _audio_mode(clip, spec):
    return clip.get("audio") or spec.get("clip_audio") or ""


ENCODED = []   # ids encoded (not reused) in this run


def _key_path(out, cid):
    return os.path.join(out, "video", f"{cid}.key.json")


def _reuse(clip, song, out, fps):
    """True (and the clip gets start_frame, n, crf, poster_frame, in encode_clip's order) if the part on disk is still good."""
    kp = _key_path(out, clip["id"])
    vid, img = os.path.join(out, "video", f"{clip['id']}.mp4"), os.path.join(out, "img", f"{clip['id']}.jpg")
    try:
        k = json.load(open(kp))
        if k["key"] != json.loads(json.dumps(_cache_key(clip, song, fps))) or k["video"] != _stat(vid) or k["poster"] != _stat(img):
            return False
    except (OSError, ValueError, KeyError):
        return False
    o = k["out"]
    clip["start_frame"], clip["n"] = o["start_frame"], o["n"]
    clip["crf"] = o["crf"]
    clip["poster_frame"] = o["poster_frame"]
    return True


def _save_key(clip, key, out):
    vid, img = os.path.join(out, "video", f"{clip['id']}.mp4"), os.path.join(out, "img", f"{clip['id']}.jpg")
    k = {"key": key, "video": _stat(vid), "poster": _stat(img), "out": {x: clip[x] for x in ("start_frame", "n", "crf", "poster_frame")}}
    json.dump(k, open(_key_path(out, clip["id"]), "w"), indent=1)


def _first_bright(vid, n, thresh=6.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-frames:v", str(min(n, 96)), "-vf", "scale=32:18,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    sz = 32 * 18
    for i in range(len(raw) // sz):
        if sum(raw[i * sz:(i + 1) * sz]) / sz > thresh:
            return i
    return 0


def contact_sheet(out, clips, fps):
    """One sheet <= 1600 px wide: a row of 6 frames per clip, labelled with film frame numbers. For the critique pass."""
    from PIL import Image, ImageDraw
    cols = 6
    w = 260 if W >= H else 150
    h = round(w * H / W)
    rows = []
    for c in clips:
        if c.get("kind") == "card":
            continue
        vid = os.path.join(out, "video", f"{c['id']}.mp4")
        picks = [round((c["n"] - 1) * k / (cols - 1)) for k in range(cols)]
        row = Image.new("RGB", (cols * w, h + 16), (11, 11, 13))
        d = ImageDraw.Draw(row)
        for k, f in enumerate(picks):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"select=eq(n\\,{f}),scale={w}:{h}", "-frames:v", "1",
                                  "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
            import io
            if raw:
                row.paste(Image.open(io.BytesIO(raw)).convert("RGB"), (k * w, 16))
            d.text((k * w + 3, 2), f"{c['id']}  f{c['start_frame'] + f}", fill=(217, 199, 160))
        rows.append(row)
    sheet = Image.new("RGB", (cols * w, sum(r.height for r in rows)), (11, 11, 13))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    p = os.path.join(out, "critique_sheet.jpg")
    sheet.save(p, quality=85)
    return p


LISTEN_MAX = 30_000_000   # bytes (was 14.5 MB = ~300 kbps for a 3:44 film, text unreadable; publish_files takes 32 MiB a file)


def encode_listen(spec, song, out):
    """The whole film as ONE continuous file (sound and flow), 480p H.264 + AAC 192k from the song WAV, faststart, two-pass
    to fit LISTEN_MAX. clips.yaml: listen: {src: <master mp4>, label: ...}. Cached like the parts. -> meta dict or None."""
    L = spec.get("listen")
    if not L:
        return None
    src = os.path.expanduser(L["src"])
    src = src if os.path.isabs(src) else os.path.join(config.ROOT, src)
    vid = os.path.join(out, "video", "listen.mp4")
    # The parts kept the master's own robot-voice track (clip_audio: source) but the listen
    # file always took song.yaml's WAV (the original vocal), so the page played the wrong voice. Same mode as the parts now.
    src_audio = (L.get("audio") or spec.get("clip_audio") or "") == "source"
    has_audio = src_audio or os.path.exists(song["audio"])
    key = {"enc": "listen 854x480 h264 high@3.1 2pass g48 " + f"{AAC}192k fade{AUDIO_FADE} max{LISTEN_MAX} v2", "src": [src] + _stat(src),
           "audio": "source" if src_audio else ([os.path.abspath(song["audio"])] + _stat(song["audio"]) if has_audio else None)}
    kp = os.path.join(out, "video", "listen.key.json")
    try:
        k = json.load(open(kp))
        if k["key"] == json.loads(json.dumps(key)) and k["video"] == _stat(vid):
            print("reusing listen.mp4", flush=True)
            return {"video": "video/listen.mp4", "label": L.get("label", ""), "mb": round(os.path.getsize(vid) / 1e6, 1)}
    except (OSError, ValueError, KeyError):
        pass
    n = _probe_frames(src)
    fps = spec.get("fps", 24)
    dur = n / fps
    tmp = tempfile.mkdtemp(prefix="rvlisten_")
    try:
        abr = 192_000
        vbr = int((LISTEN_MAX * 0.96 * 8) / dur - abr - 8_000)     # 4% headroom + container
        if vbr < 180_000:
            sys.exit(f"review_video: listen file would get only {vbr // 1000} kbps video at 480p; split it")
        print(f"encoding listen.mp4 ({dur:.1f} s, video {vbr // 1000} kbps two-pass, {AAC} 192k) ...", flush=True)
        vf = "scale=854:480:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p"
        v = ["-vf", vf, "-r", str(fps), "-c:v", "libx264", "-profile:v", "high", "-level:v", "3.1", "-preset", "slow", "-b:v", str(vbr),
             "-maxrate", str(int(vbr * 2.2)), "-bufsize", str(int(vbr * 4)), "-g", "48", "-pix_fmt", "yuv420p",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
             "-passlogfile", os.path.join(tmp, "x264")]
        run(["ffmpeg", "-y", "-v", "error", "-i", src, *v, "-pass", "1", "-an", "-f", "mp4", os.devnull])
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", src]
        if has_audio:
            if src_audio:
                cmd += ["-map", "0:v:0", "-map", "0:a:0"]
            else:
                cmd += ["-t", f"{dur:.5f}", "-i", song["audio"], "-map", "0:v:0", "-map", "1:a:0"]
            if AUDIO_FADE > 0:
                cmd += ["-af", f"afade=t=in:st=0:d={AUDIO_FADE},afade=t=out:st={max(0.0, dur - AUDIO_FADE):.5f}:d={AUDIO_FADE}"]
            cmd += ["-c:a", AAC, "-b:a", "192k", "-ar", "48000", "-ac", "2"]
        run(cmd + [*v, "-pass", "2", "-t", f"{dur:.5f}", "-movflags", "+faststart", vid])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    sz = os.path.getsize(vid)
    if sz > LISTEN_MAX:
        sys.exit(f"review_video: listen.mp4 is {sz / 1e6:.1f} MB, over the {LISTEN_MAX / 1e6:.1f} MB publish limit; split it")
    json.dump({"key": key, "video": _stat(vid)}, open(kp, "w"), indent=1)
    return {"video": "video/listen.mp4", "label": L.get("label", ""), "mb": round(sz / 1e6, 1)}


def _pcm(path, t0, dur, sr=8000):
    """Mono float PCM of path from t0 for dur seconds (ffmpeg), or None if it has no audio there."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-t", f"{dur:.4f}", "-i", path, "-vn", "-ac", "1", "-ar", str(sr),
                        "-f", "f32le", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    return a if a.size > sr // 4 else None


def _corr(a, b, sr=8000, max_lag=0.06):
    """Best normalized correlation of a and b within +-max_lag s (AAC priming / fades shift a few ms)."""
    import numpy as np
    n = min(len(a), len(b)); a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    L, best = int(max_lag * sr), -1.0
    for lag in range(-L, L + 1, 2):
        x, y = (a[lag:], b[:n - lag]) if lag >= 0 else (a[:n + lag], b[-lag:])
        d = float(np.sqrt((x * x).sum() * (y * y).sum()))
        if d > 0:
            best = max(best, float((x * y).sum()) / d)
    return best


AUDIO_CHECK_MIN = 0.98


def check_page_audio(song, spec, out, clips, listen):
    """song.yaml
    `review_audio_check: {ref: <wav>, window: [a, b]}` measures every page file that covers the window against the reference
    WAV and refuses to hand the page over if any reads below AUDIO_CHECK_MIN. No one can hear the page; this measures it."""
    chk = song.get("review_audio_check")
    if not chk:
        return
    ref = chk["ref"] if os.path.isabs(chk["ref"]) else os.path.join(song["dir"], chk["ref"])
    w0, w1 = (float(x) for x in chk.get("window", [0, 0]))
    fps = spec.get("fps", 24)
    files = [(c["id"], c["video_path"], c["start_frame"] / fps, c["n"] / fps) for c in clips if c.get("video_path") and c.get("n")]
    if listen:
        lp = os.path.join(out, listen["video"])
        files.append(("listen", lp, 0.0, 1e9))
    bad, done = [], []
    for cid, path, t0, dur in files:
        a, b = max(w0, t0), min(w1, t0 + dur)
        if b - a < 1.0:
            continue
        mine, want = _pcm(path, a - t0, b - a), _pcm(ref, a, b - a)
        r = _corr(mine, want) if mine is not None and want is not None else -1.0
        done.append(f"{cid} {a:.1f}-{b:.1f}s r={r:.3f}")
        if r < AUDIO_CHECK_MIN:
            bad.append(f"{cid} ({a:.1f}-{b:.1f} s): r={r:.3f} vs {os.path.basename(ref)}")
    print("audio check: " + ("; ".join(done) or "no page file covers the window"), flush=True)
    if not done:
        sys.exit(f"review_video: AUDIO CHECK found no page file covering {w0}-{w1} s; nothing was measured")
    if bad:
        sys.exit("review_video: AUDIO CHECK FAILED, page not handed over (wrong soundtrack):\n  " + "\n  ".join(bad))


def base_css():
    t = open(os.path.join(HERE, "review_page.html"), encoding="utf-8").read()
    return re.search(r"<style>(.*?)</style>", t, re.S).group(1)


def write_page(out, meta, shown, carried):
    rel = lambda p: os.path.relpath(p, out)
    clips = [dict({k: v for k, v in c.items() if k not in ("src", "src_list")}, video=rel(c["video_path"]) if c.get("video_path") else None,
                  poster=rel(c["poster_path"])) for c in shown]
    for c in clips:
        c.pop("video_path", None); c.pop("poster_path", None)
    car = [{"id": c["id"], "label": c.get("label", c["id"]), "title": c.get("title", ""), "poster": rel(c["poster_path"])} for c in carried]
    meta = dict(meta, carried=car)
    page = open(os.path.join(HERE, "review_video_page.html"), encoding="utf-8").read()
    js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    page = (page.replace("__BASE_CSS__", base_css()).replace("__TITLE__", meta["title"].replace("<", "&lt;"))
                .replace("__META_JSON__", js(meta)).replace("__CLIPS_JSON__", js(clips)))
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page)
    files = sorted({c["video"] for c in clips if c["video"]} | {c["poster"] for c in clips} | {c["poster"] for c in car}
                   | ({meta["listen"]["video"]} if meta.get("listen") else set()))
    json.dump(files, open(os.path.join(out, "publish_files.json"), "w"), indent=0)
    return files


def prep(spec, song, out, only=None, existing=None):
    """Encode clips (all, or only ids in `only`; others reuse files in `existing` state). -> list of clip dicts."""
    fps = spec.get("fps", 24)
    edl = spec.get("edl")
    edl = os.path.expanduser(edl) if edl else None
    if edl and not os.path.isabs(edl):
        edl = os.path.join(song["dir"], edl)
    res = []
    for raw in spec["clips"]:
        c = dict(raw)
        c["fps"] = fps
        c["label"] = c.get("label") or c["id"].upper()
        c["poster_path"] = os.path.join(out, "img", f"{c['id']}.jpg")
        if c.get("img"):                                 # a still card: no player, no frame notes
            _card_image(c, song)
            res.append(c)
            continue
        c["video_path"] = os.path.join(out, "video", f"{c['id']}.mp4")
        if _audio_mode(c, spec):
            c["_audio_mode"] = _audio_mode(c, spec)
        if only is None or c["id"] in only:
            if _reuse(c, song, out, fps):
                print(f"reusing {c['id']} (source, range and encode settings unchanged)", flush=True)
            else:
                print(f"encoding {c['id']} ...", flush=True)
                key = _cache_key(c, song, fps)        # before encode_clip fills in start_frame; sources stat'd before reading
                encode_clip(c, spec, song, out, fps)
                _save_key(c, key, out)
                ENCODED.append(c["id"])
        else:
            old = existing["items"][c["id"]]
            c["start_frame"], c["n"] = old["start_frame"], old["n"]
        c.setdefault("shots", _edl_shots(edl, c["start_frame"], c["start_frame"] + c["n"] - 1) if not c.get("shots") else c["shots"])
        c["shots"] = c["shots"] or []
        a, b = c["start_frame"], c["start_frame"] + c["n"] - 1
        c["pos"] = c.get("pos") or f"f{a}–f{b} · {c['n']} frames · {_tc(a / fps)}–{_tc((b + 1) / fps)} {spec.get('pos_suffix', 'in the film')}"
        res.append(c)
    return res


def _card_image(c, song):
    """A still card: the image, at most 1600 px wide / 1280 px tall, as img/<id>.jpg."""
    from PIL import Image
    src = os.path.expanduser(c["img"])
    src = src if os.path.isabs(src) else os.path.join(song["dir"], src)
    im = Image.open(src).convert("RGB")
    im.thumbnail((1600, 1280), Image.LANCZOS)
    os.makedirs(os.path.dirname(c["poster_path"]), exist_ok=True)
    im.save(c["poster_path"], quality=90)
    c.update(kind="card", start_frame=0, n=0, shots=[])
    c.setdefault("pos", "")


def meta_for(song, spec, batch, rnd, n):
    heading = spec.get("heading") or song["title"]
    return {"title": spec.get("page_title") or f"{heading} Video Review", "heading": heading, "round": rnd,
            "collection": f"round_{rnd}", "notes_collection": f"notes_round_{rnd}",
            "eyebrow": f"{song['title']} · {batch} · {n} clips", "covers": spec.get("covers", ""),
            "key": f"{song['slug']}:{batch}", "top_notes": _notes(spec.get("top_notes")), "aspect": f"{W} / {H}", "portrait": H > W,
            "where": spec.get("pos_suffix", "in the film")}


def state_item(c):
    return {"label": c["label"], "title": c["title"], "status": "open", "note": "", "frame_notes": [],
            "start_frame": c["start_frame"], "n": c["n"], "video": None if c.get("kind") == "card" else os.path.join("video", f"{c['id']}.mp4"),
            "poster": os.path.join("img", f"{c['id']}.jpg")}


# ---------------------------------------------------------------- the answers
def _flatten(a):
    """Any shape the chat saves: {"round_1": docs, "notes_round_1": docs}, a list of {id, data}, or one flat dict."""
    docs = []

    def add(x, key=None):
        if isinstance(x, list):
            for d in x:
                if isinstance(d, dict):
                    add_doc(d.get("id") or d.get("doc_id") or key, d.get("data") if isinstance(d.get("data"), dict) else d)
        elif isinstance(x, dict):
            if any(isinstance(v, (list,)) for v in x.values()) and not ({"decision", "note", "frame"} & set(x)):
                for k, v in x.items():
                    add(v, k)
            elif "documents" in x:
                add(x["documents"])
            else:
                for k, v in x.items():
                    if isinstance(v, dict):
                        add_doc(k, v)

    def add_doc(i, d):
        docs.append((i, d))
    add(a)
    return docs


def answers(out, st, path):
    rnd = st["round"]
    raw = json.load(open(path))
    docs = _flatten(raw)
    os.makedirs(os.path.join(out, f"round_{rnd}"), exist_ok=True)
    dst = os.path.join(out, f"round_{rnd}", "answers.json")
    if os.path.abspath(path) != os.path.abspath(dst):
        shutil.copyfile(path, dst)
    dec, notes, ov = {}, [], ""
    for i, d in docs:
        if d.get("deleted"):
            continue
        if "frame" in d and "clip" in d:
            notes.append(dict(d, _id=i))
        elif i == "_overall":
            ov = (d.get("note") or "").strip()
        elif i in st["items"]:
            dec[i] = d
    fix, qs, ok_notes, open_ = [], [], [], []
    notes.sort(key=lambda d: (list(st["items"]).index(d["clip"]) if d["clip"] in st["items"] else 99, d["frame"], d.get("created", "")))
    for iid in st["shown"]:
        it, v = st["items"][iid], dec.get(iid) or {}
        d_, note = v.get("decision", ""), (v.get("note") or "").strip()
        it["note"] = note
        it["status"] = {"approve": "approved", "changes": "changes"}.get(d_, "open")
        it["frame_notes"] = [{"frame": n["frame"], "shot": n.get("shot", ""), "note": n["note"]} for n in notes if n["clip"] == iid]
        row = f"- **{it['label']}** {it.get('title', '')}" + (f": {note}" if note else "")
        (fix if d_ == "changes" else ok_notes if (d_ == "approve" and note) else open_ if not d_ else []).append(row)
        if "?" in note:
            qs.append(row)
    st["overall"] = ov
    save_state(out, st)
    n_ok = sum(1 for x in st["items"].values() if x["status"] == "approved")
    md = [f"# Video review round {rnd}", "",
          f"{len(st['items'])} clips: {n_ok} approved, {len(fix)} need changes, {len(open_)} not reviewed; {len(notes)} frame notes.", "",
          "## Frame notes (verbatim)"]
    md += [f"- **{st['items'][n['clip']]['label'] if n['clip'] in st['items'] else n['clip']}**, frame {n['frame']}"
           + (f" ({n['shot']})" if n.get("shot") else "") + f" · {_tc(n['frame'] / 24)}: {n['note']}" for n in notes] or ["- (none)"]
    md += ["", "## Needs changes", *(fix or ["- (none)"]), ""]
    if qs:
        md += ["## Questions to answer", *qs, ""]
    if ok_notes:
        md += ["## Approved, with a note", *ok_notes, ""]
    if open_:
        md += ["## Not reviewed yet", *open_, ""]
    if ov:
        md += ["## Overall", ov, ""]
    p = os.path.join(out, f"REVIEW_round_{rnd}.md")
    open(p, "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md)); print(f"wrote {p}")


# ---------------------------------------------------------------- main
def main():
    global AUDIO_FADE
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("song_dir"); ap.add_argument("batch")
    ap.add_argument("--clips"); ap.add_argument("--answers"); ap.add_argument("--next")
    ap.add_argument("--audio-fade", type=float, default=AUDIO_FADE, help="fade in/out at each part edge, seconds (default 0.010; 0 = off)")
    a = ap.parse_args()
    AUDIO_FADE = max(0.0, a.audio_fade)
    song = config.load_song(a.song_dir)
    out = os.path.join(song["build"], "review", a.batch)
    os.makedirs(os.path.join(out, "video"), exist_ok=True); os.makedirs(os.path.join(out, "img"), exist_ok=True)
    st = load_state(out)

    if a.answers:
        return answers(out, st, a.answers)
    if not a.clips:
        sys.exit("review_video: give --clips <clips.yaml>")
    spec = yaml.safe_load(open(a.clips))
    global W, H, VF
    if spec.get("size"):                                 # "720x1280" for Shorts / Reels
        W, H = (int(x) for x in str(spec["size"]).lower().split("x"))
        VF = f"scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p"
    if spec.get("audio"):                                # a guide track before the real take exists
        song["audio"] = spec["audio"] if os.path.isabs(spec["audio"]) else os.path.join(a.song_dir, spec["audio"])
    elif song.get("review_audio"):                       # the film's real soundtrack when it differs from song.yaml audio
        ra = song["review_audio"]
        song["audio"] = ra if os.path.isabs(ra) else os.path.join(a.song_dir, ra)
    song["dir"] = a.song_dir

    if not a.next:                                       # round 1
        clips = prep(spec, song, out)
        st = {"round": 1, "batch": a.batch, "kind": "video", "shown": [c["id"] for c in clips], "items": {c["id"]: state_item(c) for c in clips}}
        meta = meta_for(song, spec, a.batch, 1, len(clips))
        meta["listen"] = encode_listen(spec, song, out)
        check_page_audio(song, spec, out, clips, meta["listen"])
        files = write_page(out, meta, clips, [])
        save_state(out, st)
        sheet = os.path.join(out, "critique_sheet.jpg")
        if ENCODED or not os.path.exists(sheet):        # every part reused: the sheet on disk already shows them
            sheet = contact_sheet(out, clips, spec.get("fps", 24))
        tot = sum(os.path.getsize(os.path.join(out, f)) for f in files)
        nv = sum(1 for c in clips if c.get("kind") != "card")
        print(f"round 1: {nv} clips ({len(ENCODED)} encoded, {nv - len(ENCODED)} reused) + {len(clips) - nv} cards -> {out}/index.html; "
              f"{len(files)} publish files, {tot / 1e6:.1f} MB total; critique sheet {sheet}")
        return

    if not st:
        sys.exit("review_video: no earlier round here")
    ch = yaml.safe_load(open(a.next)) or {}
    changed, reopened = ch.get("changed") or {}, ch.get("reopened") or {}
    rnd = st["round"] + 1
    for k in changed:
        if k not in {c["id"] for c in spec["clips"]}:
            sys.exit(f"review_video: changes.yaml names {k}, which isn't in clips.yaml")
    clips = prep(spec, song, out, only=set(changed), existing=st)
    shown, carried = [], []
    for c in clips:
        prev = st["items"].get(c["id"], {"status": "open", "note": "", "frame_notes": []})
        if c["id"] in changed or c["id"] in reopened or prev["status"] != "approved":
            if prev["status"] == "changes" and c["id"] not in changed:
                print(f"warning: {c['id']} was marked Needs changes but changes.yaml doesn't say what changed")
            c["changed"] = changed.get(c["id"], "Nothing yet" if prev["status"] == "changes" else "")
            c["reopened"] = reopened.get(c["id"], "")
            c["last"] = "Approved" if prev["status"] == "approved" else (prev["note"] or ("(no note)" if prev["status"] == "changes" else "Not reviewed yet"))
            c["last_frames"] = prev.get("frame_notes", [])
            shown.append(c)
            st["items"][c["id"]] = state_item(c)
        else:
            carried.append(c)
    st.update(round=rnd, shown=[c["id"] for c in shown])
    meta = meta_for(song, spec, a.batch, rnd, len(clips))
    notes = _notes(ch.get("top_notes"))
    if carried:
        notes.insert(0, {"kind": "ok", "text": f"{len(carried)} clips you approved haven't changed and stay approved (listed under the tally)."})
    if reopened:
        notes.insert(1, {"kind": "chg", "text": f"{len(reopened)} approved clips are back up because a change affects them; each card says why."})
    meta["top_notes"] = notes + meta["top_notes"]
    meta["listen"] = encode_listen(spec, song, out)
    check_page_audio(song, spec, out, shown, meta["listen"])
    files = write_page(out, meta, shown, carried)
    save_state(out, st)
    print(f"round {rnd}: {len(shown)} to review, {len(carried)} carried -> {out}/index.html ({len(files)} files)")


if __name__ == "__main__":
    main()
