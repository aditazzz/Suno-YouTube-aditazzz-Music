"""Animatic v2 timing helper: everything reads build/animatic2/timeline.json (master seconds, 30 fps, frame = round(t*30)).
    import sys; sys.path.insert(0, '<animatic2>/common'); import tl
    tl.cue('HARD_CUT_1') -> 138.33 ; tl.f('porsh_uh') -> 6600 ; tl.bar(22) -> 52.712 ; tl.beat_phase(t) -> 0..1 within the beat"""
import json, os, bisect
H = os.path.dirname(os.path.abspath(__file__)); A2 = os.path.dirname(H)
T = json.load(open(os.path.join(A2, 'timeline.json'))); FPS = T['fps']; BEATS = T['beats']; BARS = T['bars']
FILM = os.path.abspath(os.path.join(A2, '..', '..')); ROOT = os.path.abspath(os.path.join(FILM, '..', '..'))
MASTER = os.path.join(FILM, T['master'])
def cue(k): return T['frame_overrides'][k] / FPS if k in T['frame_overrides'] else T['cues'][k]
def f(k): return T['frame_overrides'].get(k, round(cue(k) * FPS))
def bar(n, beat=1): return BEATS[4 * (n - 1) + beat - 1]
def beat_index(t): return max(0, bisect.bisect_right(BEATS, t) - 1)
def beat_phase(t):
    i = beat_index(t); return (t - BEATS[i]) / (BEATS[min(i + 1, len(BEATS) - 1)] - BEATS[i] or 0.625)
def seg_dir(name): d = os.path.join(A2, 'seg', name); os.makedirs(d, exist_ok=True); return d
def frame_path(name, fr): return os.path.join(seg_dir(name), f'{fr:05d}.jpg')
