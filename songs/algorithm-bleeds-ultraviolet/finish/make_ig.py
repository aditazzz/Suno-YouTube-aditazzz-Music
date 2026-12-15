"""Instagram Reel edit (<3:00) of Algorithm Bleeds Ultraviolet, driven by a cut list (Dec 14 2026, ig_edit worker).
    .venv/bin/python make_ig.py [--film "<clean film .mp4>"] [--plan main|runner] [--check] [--snippets]
Picture comes from the clean film (default: out/ABU v3.1.mp4), sound from the film's lossless master WAV (tl.MASTER, the same
file the assembler muxes), spliced sample-accurately with a short equal-power crossfade just before the downbeat.
If a later film version replaces v3.1, re-run with --film <new.mp4> (same frame count/timing assumed; re-check the joins).

PLAN: picture keeps film frames [a, b) in order; each join's sound leaves the film at out_s and re-enters at in_s
(the bar line, nudged so the drums stay on the grid; see STATUS). The picture cut sits on the frame where the sound joins.
--check     print the plan, sync error per join and join metrics; render nothing.
--snippets  also write a 4 s snippet (2 s each side) of every join from the finished edit, for listening."""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(H); CUT2 = os.path.dirname(OUT); BUILD = os.path.dirname(CUT2)
sys.path.insert(0, os.path.join(BUILD, 'animatic2', 'common')); import tl
FPS = 30
PLANS = {
    # MAIN: keep Verse 1, Pre 1, Chorus 1 and 3 bars of its post-chorus ("I meant on the house", "Better?", the caliper);
    # drop Verse 2 + Pre 2 + Chorus 2 (bars 33-54, 55.0 s); re-enter at bar 55, the band tag that runs into "Dear Meta".
    # Bar 33 and bar 55 are the same chord/groove (chroma 0.99), so the post-chorus simply ends one bar later than in the film.
    # Offset 55.002 s (1650 frames + 2 ms): the out-side's 16ths (79.909/80.067/80.221) meet the in-side's (134.911/135.069/135.231)
    # on the grid; the master's own bridge seam (135.15) shifts the groove ~26 ms half a beat into bar 55, and with this offset the
    # edit plays that exactly as the film does (54.978, the other candidate, flams the first three 16ths by ~27 ms instead).
    # The splice sits 16 ms before the downbeat transient, 10 ms equal-power crossfade.
    'main': dict(keep=[(0, 2406), (4056, 6715)],
                 joins=[dict(out_s=80.205, in_s=135.207, xfade=0.010, film_bar_out=33, film_bar_in=55)]),
    # RUNNER-UP: Chorus 2 instead of Chorus 1 (same-material jump of 25 bars, 62.5 s): Verse 1 and Pre 1 up to its lift bar
    # (bar 21, after "following me around"), then Pre 2's identical lift bar 46 into Chorus 2 (the feed-architecture chorus with
    # "Is my phone listening?" / "Me: not interested" / "How about now?") - loses Chorus 1's first street run of the car. 2:41.
    'runner': dict(keep=[(0, 1506), (3381, 6715)],
                   joins=[dict(out_s=50.200, in_s=112.700, xfade=0.010, film_bar_out=21, film_bar_in=46)]),
}

def arg(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
FILM = arg('--film', os.path.join(OUT, 'ABU v3.1.mp4')); PLAN = PLANS[arg('--plan', 'main')]
WORK = os.path.join(H, 'work'); os.makedirs(WORK, exist_ok=True)

def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', '-show_format', p],
                                  capture_output=True, text=True).stdout); return j

def build_audio():
    y, sr = sf.read(tl.MASTER, dtype='float32'); assert sr == 48000, sr
    keep, joins = PLAN['keep'], PLAN['joins']; parts = []; pos = 0.0; rep = []
    starts = [keep[0][0] / FPS] + [j['in_s'] for j in joins]; ends = [j['out_s'] for j in joins] + [keep[-1][1] / FPS]
    for i, (s, e) in enumerate(zip(starts, ends)):
        seg = y[int(round(s * sr)):int(round(e * sr))].copy()
        if i > 0:   # equal-power crossfade: the outgoing material's next xfade seconds fade out under the incoming material's start
            n = int(round(joins[i - 1]['xfade'] * sr)); th = np.linspace(0, np.pi / 2, n, dtype=np.float32)[:, None]
            o0 = int(round(joins[i - 1]['out_s'] * sr)); tail = y[o0:o0 + n]
            seg[:n] = seg[:n] * np.sin(th) + tail * np.cos(th)
        parts.append(seg)
    a = np.concatenate(parts)
    nfr = sum(b - a_ for a_, b in keep); want = int(round(nfr / FPS * sr))
    a = a[:want] if len(a) >= want else np.concatenate([a, np.zeros((want - len(a), 2), np.float32)])
    return a, sr, nfr

def join_metrics(a, sr, t):
    """Level and spectral continuity around an edit point t (seconds in the edit); compared with the film's natural bar lines."""
    import librosa
    m = a.mean(1); c = int(t * sr); w = int(0.05 * sr)
    rms = lambda u, v: 20 * np.log10(np.sqrt((m[u:v] ** 2).mean()) + 1e-9)
    s = m[c - sr:c + sr]; S = np.log(np.abs(librosa.stft(s, n_fft=1024, hop_length=256)) + 1e-6)
    fl = np.maximum(0, np.diff(S, axis=1)).mean(0); k = sr // 256
    L = lambda u, v: S[:, k + u:k + v].mean(1)
    spec = float(np.abs(L(-40, -2) - L(2, 40)).mean())     # mean |log-spectrum| change, 200 ms before vs after
    return dict(rms_before=round(rms(c - 4 * w, c - w), 1), rms_at=round(rms(c - w, c + w), 1), rms_after=round(rms(c + w, c + 4 * w), 1),
                flux_peak=round(float(fl[k - 6:k + 6].max()), 3), flux_median=round(float(np.median(fl)), 3), spec_change=round(spec, 3))

def main():
    keep, joins = PLAN['keep'], PLAN['joins']
    print('film', FILM); print('keep', keep)
    tpos = 0; edit_cuts = []
    for i, j in enumerate(joins):
        tpos += keep[i][1] - keep[i][0]; edit_cuts.append(tpos)
        pic_off = (keep[i + 1][0] - keep[i][1]) / FPS; aud_off = j['in_s'] - j['out_s']
        print(f"join {i+1}: edit frame {tpos} ({tpos/FPS:.3f} s) | film out frame {keep[i][1]} ({keep[i][1]/FPS:.3f}) bar {j['film_bar_out']} "
              f"-> film in frame {keep[i+1][0]} ({keep[i+1][0]/FPS:.3f}) bar {j['film_bar_in']} | sound {j['out_s']} -> {j['in_s']} "
              f"| A/V offset after join {1000*(aud_off-pic_off):+.1f} ms | sound joins in edit at {j['out_s'] - keep[i][1]/FPS + tpos/FPS:.3f} s")
        assert abs(aud_off - pic_off) < 0.5 / FPS, 'sound and picture joins drift apart by more than half a frame'
        assert abs((j['out_s'] - keep[i][1] / FPS)) < 1 / FPS, 'picture cut not on the frame of the sound join'
    a, sr, nfr = build_audio(); dur = nfr / FPS
    print(f'length {nfr} frames = {dur:.3f} s = {int(dur//60)}:{dur%60:06.3f}')
    assert dur <= 179.5, 'over 2:59.5'
    for i, c in enumerate(edit_cuts):
        t = joins[i]['out_s'] - keep[i][1] / FPS + c / FPS
        print(f'join {i+1} metrics', join_metrics(a, sr, t))
    y, _ = sf.read(tl.MASTER, dtype='float32')
    for b in [joins[0]['film_bar_out'], joins[0]['film_bar_in']]:
        print(f'film natural bar {b} ({tl.bar(b):.3f}) metrics', join_metrics(y, sr, tl.bar(b)))
    if '--check' in sys.argv: return
    wav = os.path.join(WORK, 'ig_audio.wav'); sf.write(wav, a, sr, subtype='PCM_24')
    mm, ss = int(round(dur)) // 60, int(round(dur)) % 60
    name = f'Algorithm Bleeds Ultraviolet - Instagram ({mm}m{ss:02d}s).mp4' if arg('--plan', 'main') == 'main' else \
           f'Algorithm Bleeds Ultraviolet - Instagram runner-up ({mm}m{ss:02d}s).mp4'
    out = os.path.join(H, name)
    vf = ''.join(f'[0:v]trim=start_frame={a_}:end_frame={b},setpts=PTS-STARTPTS[v{i}];' for i, (a_, b) in enumerate(keep))
    vf += ''.join(f'[v{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=1:a=0,' \
          'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p[v]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', FILM, '-i', wav, '-filter_complex', vf, '-map', '[v]', '-map', '1:a',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '30',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                    '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-frames:v', str(nfr), '-movflags', '+faststart', out], check=True)
    print('wrote', out)
    if '--snippets' in sys.argv:
        for i, c in enumerate(edit_cuts):
            sn = os.path.join(H, f'join{i+1}_snippet.mp4')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{c/FPS-2:.3f}', '-i', out, '-t', '4', '-c:v', 'libx264', '-crf', '18',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', sn], check=True)
            print('snippet', sn)

if __name__ == '__main__':
    main()
