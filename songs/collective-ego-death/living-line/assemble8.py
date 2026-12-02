#!/usr/bin/env python3
"""Collective Ego Death: assemble the EIGHTH CUT into film8/. A copy of assemble7.py (the seventh cut's, which stays as
it is). The eighth cut (Dec 1, 2026) is the seventh cut with her face redrawn for the close-ups (f_people8.js) and
three passages rebuilt with it:
  shell8    the shell lets her go: her lid really lifts, the new face (film frames 2037 to 2269 are new; 1217 to 2036
            are copies of shell6's frames)
  connect8  the whole final chorus: a true close-up of her, petals let go by the blossoms, a smile, one tear of light
            (film frames 4409 to 5329 are all new)
  toaster8  under the great wave both of them have the new faces, and the Claude app comes up over a second (film
            frames 6168 to 6542 are new; 5330 to 6167 and 6543 to 6713 are copies of toaster6's frames)
Every chunk that holds no new frame is the same encode as the seventh cut's, and "reuse" copies it from film7/chunks
instead of encoding it again (nothing in film7/ is changed).

Run from songs/collective-ego-death/build (the Mac's Linux VM is fine; every step is short):
  python3 ../living-line/assemble8.py plan            # print the chunks (film frame ranges and where they come from)
  python3 ../living-line/assemble8.py reuse           # copy the chunks that hold no new frame from film7/chunks
  python3 ../living-line/assemble8.py enc <k> [...]   # encode chunk k (video only) into film8/chunks/c<kk>.mp4
  python3 ../living-line/assemble8.py mux <name>      # join the chunks, add the cleaned audio -> film8/<name>.mp4
  python3 ../living-line/assemble8.py qa              # frame-to-frame differences over the whole film (finds jumps)

Scenes come from build/<SRC>/<scene>/f_<film frame>.jpg (SRC defaults to "test").
Joins: every scene starts on the picture the one before it ends on, so they are straight cuts. Toaster is the film's
one hard cut. The film runs 3.79 s past the end of the song (the cursor waits in silence): the audio is padded with
silence to the film's length.
"""
import os, subprocess, sys
import numpy as np

SRC = os.environ.get('SRC', 'test')
FPS = 24
TOTAL = 6714
# The sound: the cleaned master unless AUDIO names another file. Adita, Dec 1, 3:20 PM PT: "The video will need the mastered song too".
# The Mixea master (same length, 44.1 kHz, about 5 ms later than the clean one all the way through, 5.4 dB louder) goes under it with
#   AUDIO="$HOME/mnt/Original Music/Mixea_MediumNeutral_Collective Ego Death downloaded (clean).wav" python3 ../living-line/assemble8.py mux "<a NEW name>"
AUDIO = os.environ.get('AUDIO') or os.path.expanduser('~/mnt/Original Music/Collective Ego Death downloaded (clean).wav')
SCENES = [('open4', 0, 1217), ('shell8', 1217, 2270), ('orchid4', 2270, 3024), ('weave6', 3024, 3750),
          ('scale5', 3750, 4409), ('connect8', 4409, 5330), ('toaster8', 5330, 6714)]
NEW = [(2037, 2270), (4409, 5330), (6168, 6543)]   # film frames that differ from the seventh cut's (first, one past last)
MAXLEN = int(os.environ.get('MAXLEN', '420'))   # frames per chunk, so one encode stays well inside a 3-minute call
OUT = 'film8'
PREV = 'film7'   # the seventh cut: a chunk with no new frame in it is copied from there


def src(scene, f):
    return f'{SRC}/{scene}/f_{f:05d}.jpg'


def chunks():
    """-> [(dir pattern, first frame, count)] covering 0..TOTAL in order."""
    spans = []
    for name, a, b in SCENES:
        spans.append((f'{SRC}/{name}/f_%05d.jpg', a, b - a))
    out = []
    for pat, a, n in spans:
        k = max(1, -(-n // MAXLEN))
        step = -(-n // k)
        for i in range(0, n, step):
            out.append((pat, a + i, min(step, n - i)))
    assert sum(c[2] for c in out) == TOTAL
    return out


VF = ('scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt601:in_range=full:'
      'out_color_matrix=bt709:out_range=tv,format=yuv420p')
X264 = ['-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'slow'), '-crf', os.environ.get('CRF', '18'), '-profile:v', 'high', '-level:v', '4.2',
        '-g', '48', '-keyint_min', '24', '-bf', '3', '-pix_fmt', 'yuv420p', '-x264-params', 'aq-mode=3:aq-strength=0.8:deblock=-1,-1:open-gop=0',
        '-maxrate', '30M', '-bufsize', '60M',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']


def enc(k):
    pat, a, n = chunks()[k]
    os.makedirs(f'{OUT}/chunks', exist_ok=True)
    dst = f'{OUT}/chunks/c{k:02d}.mp4'
    tmp = dst + '.part.mp4'
    cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-start_number', str(a), '-i', pat, '-frames:v', str(n),
           '-vf', VF, '-r', str(FPS), *X264, '-an', '-video_track_timescale', '24000', tmp]
    subprocess.run(cmd, check=True)
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets',
                              '-of', 'csv=p=0', tmp], capture_output=True, text=True).stdout.strip())
    assert got == n, (got, n)
    os.replace(tmp, dst)
    print(f'chunk {k}: frames {a}-{a + n - 1} ({n}) -> {dst} {os.path.getsize(dst) / 1e6:.1f} MB', flush=True)


def reuse():
    """Copy the chunks that hold no new frame from the cut before (same frames, same encoder settings, same chunking)."""
    import shutil
    os.makedirs(f'{OUT}/chunks', exist_ok=True)
    for k, (pat, a, n) in enumerate(chunks()):
        scene = pat.split('/')[1]
        if any(a < n1 and a + n > n0 for n0, n1 in NEW):
            print(f'chunk {k}: {scene} frames {a}-{a + n - 1} hold new frames, encode it'); continue
        s, dst = f'{PREV}/chunks/c{k:02d}.mp4', f'{OUT}/chunks/c{k:02d}.mp4'
        got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets',
                                  '-of', 'csv=p=0', s], capture_output=True, text=True).stdout.strip())
        assert got == n, (k, got, n)
        if not os.path.exists(dst):
            shutil.copyfile(s, dst + '.part'); os.replace(dst + '.part', dst)
        assert os.path.getsize(dst) == os.path.getsize(s)
        print(f'chunk {k}: frames {a}-{a + n - 1} ({n}) copied from {s} {os.path.getsize(dst) / 1e6:.1f} MB', flush=True)


def mux(name):
    cs = chunks()
    lst = f'{OUT}/chunks/list.txt'
    with open(lst, 'w') as fh:
        for k in range(len(cs)):
            p = f'c{k:02d}.mp4'
            assert os.path.exists(f'{OUT}/chunks/{p}'), p
            fh.write(f"file '{p}'\n")
    dst = f'{OUT}/{name}.mp4'
    assert os.path.exists(AUDIO), AUDIO
    assert not os.path.exists(dst), 'there is a film of that name already: ' + dst   # a film is never written over
    dur = TOTAL / FPS
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', AUDIO, '-map', '0:v:0', '-map', '1:a:0',
           '-c:v', 'copy', '-af', 'apad', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-ac', '2', '-t', f'{dur:.5f}', '-movflags', '+faststart', dst + '.part.mp4']
    subprocess.run(cmd, check=True)
    os.replace(dst + '.part.mp4', dst)
    print(dst, f'{os.path.getsize(dst) / 1e6:.1f} MB', 'sound:', AUDIO)


def qa():
    """Mean and peak difference between neighbouring frames, from the encoded chunks (small grey frames)."""
    cs = chunks(); prev = None; f = 0; rows = []
    for k in range(len(cs)):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{OUT}/chunks/c{k:02d}.mp4', '-vf', 'scale=320:180:flags=area,format=gray',
                              '-f', 'rawvideo', '-'], capture_output=True).stdout
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 180, 320).astype(np.float32)
        for im in a:
            if prev is not None:
                d = np.abs(im - prev); rows.append((f, float(d.mean()), float(d.max())))
            prev = im; f += 1
    np.save(f'{OUT}/qa_diffs.npy', np.array(rows, dtype=np.float32))
    m = np.array([r[1] for r in rows]); med = np.median(m)
    print(f'frames {f}, median step {med:.3f}')
    for fr, mean, mx in rows:
        lo = max(0, fr - 13); loc = np.median(m[lo:fr + 12])
        if mean > 4 * max(loc, 0.15) and mean > 1.0:
            print(f'  jump at film frame {fr} ({fr / FPS:.2f} s): step {mean:.2f} (local median {loc:.2f}, peak {mx:.0f})')


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else 'plan'
    if c == 'plan':
        for k, (pat, a, n) in enumerate(chunks()):
            print(k, pat, a, a + n - 1, n)
    elif c == 'enc':
        for k in sys.argv[2:]:
            enc(int(k))
    elif c == 'reuse':
        reuse()
    elif c == 'mux':
        mux(sys.argv[2])
    elif c == 'qa':
        qa()
