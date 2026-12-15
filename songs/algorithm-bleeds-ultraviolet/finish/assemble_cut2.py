"""Assemble Cut 2: for every master frame, cut2/seg/<S>/#####.jpg (the refine pass, 1920x1080 native) where it exists, else Cut 1's
cut1/seg/<S>/#####.jpg (which holds feed3_C's re-rendered C frames too) -> out/ABU cut 2.mp4 with the released master audio and the grain.
    python3 assemble_cut2.py [--check] [--partial]
--check    list per section how many frames come from Cut 2 vs Cut 1 (logs/sources.txt) and stop.
--partial  assemble even if a refine chain hasn't finished (its missing frames fall back to Cut 1); the sources list says which.
--f2       the final chorus from seg/F2 (Astra's rebuild, Dec 13) instead of seg/F; every F frame must be in seg/F2.
--out NAME output file name in out/ (default 'ABU cut 2.mp4')."""
import os, sys, subprocess
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H)
sys.path.insert(0, os.path.join(B, 'animatic2', 'common')); import tl
N = tl.T['frames']
SEGS = [('A', 0, 1356), ('B', 1356, 2481), ('C', 2481, 4150), ('D', 4150, 4731), ('M', 4731, 5237), ('F', 5237, 5931), ('O', 5931, N)]
seq = os.path.join(H, 'work', 'seq'); os.makedirs(seq, exist_ok=True); src = {}; missing = []
for s, a, b in SEGS:
    for fr in range(a, b):
        p2 = os.path.join(H, 'seg', 'F2' if (s == 'F' and '--f2' in sys.argv) else s, f'{fr:05d}.jpg'); p1 = os.path.join(B, 'cut1', 'seg', s, f'{fr:05d}.jpg')
        p = p2 if os.path.exists(p2) else None if (s == 'F' and '--f2' in sys.argv) else p1 if os.path.exists(p1) else None
        if p is None: missing.append(fr); continue
        src.setdefault(s, {'cut2': 0, 'cut1': 0})['cut2' if p == p2 else 'cut1'] += 1
        l = os.path.join(seq, f'{fr:05d}.jpg')
        if os.path.lexists(l): os.unlink(l)
        os.symlink(p, l)
os.makedirs(os.path.join(H, 'logs'), exist_ok=True)
rep = ''.join(f'{s}: cut2 {v["cut2"]}, cut1 {v["cut1"]}\n' for s, v in src.items()) + f'missing: {len(missing)}\n'
open(os.path.join(H, 'logs', 'sources.txt'), 'w').write(rep); print(rep, end='')
if '--check' in sys.argv: sys.exit()
if missing: sys.exit('missing frames: not assembling')
out = os.path.join(H, 'out', sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'ABU cut 2.mp4'); os.makedirs(os.path.dirname(out), exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-start_number', '0', '-i', os.path.join(seq, '%05d.jpg'), '-i', tl.MASTER,
    '-map', '0:v', '-map', '1:a', '-vf', 'scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,noise=c0s=5:c0f=t+u,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709',
    '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '320k', '-frames:v', str(N), '-movflags', '+faststart', out], check=True)
print('wrote', out)
