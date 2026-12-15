"""cut1 (Dec 10): room frames from cut1/work/D/frames/room (Cycles base look), out cut1/seg/D, skips done frames and frames whose
room render is missing (resumable, safe to run behind the render chain).
V3 section D compositor (room, f4150-4730): V2's room render (A2/work/D/frames/room, unchanged, read only) + the display (ui_room.py, V3 copy).
    .venv/bin/python compRoom.py [a b] [--out dir] [--jobs 8]      default: 4150 4731 -> A3/seg/D"""
import os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d2, ui_room
OUT = os.environ.get('D3_OUT') or os.path.abspath(os.path.join(d2.HERE, '..', '..', 'seg', 'D'))
ROOM = os.environ.get('D3_ROOM') or os.path.abspath(os.path.join(d2.HERE, '..', '..', '..', 'cut1', 'work', 'D', 'frames', 'room'))   # CUT 2: Cut 1's room renders (read only)


def render(fr):
    o = os.path.join(OUT, f'{fr:05d}.jpg')
    if os.path.exists(o) or not os.path.exists(os.path.join(ROOM, f'{min(fr, 4730):05d}.jpg')): return None
    d2.save(os.path.join(OUT, f'{fr:05d}.jpg'), ui_room.frame(fr, ROOM)); return fr


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--') and not (sys.argv[sys.argv.index(x) - 1] in ('--out', '--jobs'))]
    lo, hi = (int(a[0]), int(a[1])) if len(a) >= 2 else (4150, 4731)
    if '--out' in sys.argv: OUT = os.path.abspath(sys.argv[sys.argv.index('--out') + 1]); os.environ['D3_OUT'] = OUT
    os.makedirs(OUT, exist_ok=True)
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 6
    with Pool(jobs) as p: n = sum(1 for r in p.imap_unordered(render, range(lo, hi), chunksize=4) if r is not None)
    print('composited', n, 'frames', lo, hi, '->', OUT)
