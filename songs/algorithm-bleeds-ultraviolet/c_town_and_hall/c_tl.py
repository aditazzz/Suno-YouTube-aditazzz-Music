"""Segment C timeline (pure math; Blender's Python and the venv both import it). Master seconds throughout, 30 fps, frames 2481..4149.

World: travel is -Y (the car's nose), right is -X. The car drives the right lane (x = -1.9). Town 82.71-115.21, the Explore grid it collapses into,
then chorus 2's feed architecture on the same ground (seg 1), a canyon behind a tile doorway, and seg 2 (her again, tiles face the camera, the rush).
Camera keys are anchored to the car, to her, or to the world; each key's absolute position is evaluated at the current time, then a Catmull-Rom
runs through them, so the camera can hand over between moving anchors without a jump."""
import math, bisect, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '~/Projects/deadletter-studio/songs/algorithm-bleeds-ultraviolet/build/animatic2/common')
import tl
FPS = 30; F0, F1 = 2481, 4150; T0, T1 = F0 / FPS, F1 / FPS
LANE = -1.817; TILE = 10.0; GAP = 0.15; P = TILE + GAP
ROAD_HW = 5.05; FRONT0 = 9.0                    # road half width (the middle column), building fronts before the collapse
COL_X = (P, 0.0, -P)                            # explore columns: left (+x), road, right (-x)
H_REAL = 1.68; H_RIG = 1.39                      # her height in this world / in the rig's world
UV_C = (0.30, 0.04, 0.95)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def smooth(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def ease_io(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def lerp(a, b, u): return a + (b - a) * u

# ------------------------------------------------------------------ cues
C = dict(start=T0, carbon=83.4, track=85.1, colors=87.0, spark=89.3, pause=91.8, respond=94.5, four=96.9, eight8=98.3, thunder=99.5,
         pre2=102.6, want=104.9, horse=107.4, never=109.9, lift=112.714, down=115.213, bleed=119.9, wing=125.1, wheels=127.6, data=129.9,
         dream=132.3, market=134.0, tag=135.214, cut=138.33)
T_HEX = -1.0                                     # V3: no engine-lid dive (the engine is never shown under the car's lid)
T_PIPE = 100.70                                  # out of the tailpipe: world render again
T_P1 = 122.55; T_P2 = 122.55                     # V3: no canyon detour (it confused the viewer, watch 2:02-2:05): one continuous feed corridor
NO_CANYON = True

# ------------------------------------------------------------------ car speed (m/s)
# V3 (Dec 6): inside the reference sheet (reference/gt3rs_991_1_reference_audit.md tier A/D). No accel above ~1.0 g, no braking above ~1.0 g.
# Town: 25 m/s at the hand-over from B (B's last frame), lift and brake to 15 m/s (54 km/h, a town speed) by 84.6, peak 0.8 g.
# The pause: 15 -> 1.3 m/s over 89.95-91.95, peak 0.9 g (V2: 26 -> 1.3 in 1.7 s, 1.8 g). Crawl past the board as V2.
# The launch: rolls off at 94.5, full throttle at 95.8: 1st to 8,800 rpm (tier A max engine speed) at 98.30 = "eighty-eight hundred"
# (2.5 s from the throttle = tier D's 1-2 shift time; 1st at 8,800 ~ 78 km/h = 21.7 m/s, tier D), 2nd to 34.2 m/s (tier D 2nd at 8,800) by 100.9.
T_L0, T_THR, T_S12, T_S23 = 94.5, 95.8, 98.3, 100.9
V1MAX, V2MAX = 21.7, 34.2                       # tier D, choreography only, never printed
def _blend(u):                                   # half linear, half smoothstep: peak rate 1.25x the average, no jerk spike at the ends
    u = clamp(u); return 0.5 * u + 0.5 * u * u * (3 - 2 * u)
def _launch(t):
    if t < T_THR: return lerp(0.55, 1.0, smooth(T_L0, T_THR, t))
    if t < T_S12: u = (t - T_THR) / (T_S12 - T_THR); return 1.0 + (V1MAX - 1.0) * (1 - (1 - u) ** 1.2)
    if t < T_S23: u = (t - T_S12) / (T_S23 - T_S12); return V1MAX + (V2MAX - V1MAX) * (1 - (1 - u) ** 1.15)
    return lerp(V2MAX, 30.0, smooth(101.0, 103.5, t))
V_TOWN = 16.3316                                   # solved below so the car reaches the pause exactly where it did (frames from 2760 on keep their layout)
def car_v_raw(t):
    if t < 84.6: return lerp(15.0, V_TOWN, smooth(83.0, 84.6, t))      # V3: B now ends at 15 m/s (seg/B/HANDOVER.md)
    if t < 89.95: return V_TOWN
    if t < 91.95: return lerp(V_TOWN, 1.3, _blend((t - 89.95) / 2.0))
    if t < 94.5: return lerp(1.3, 0.55, smooth(91.95, 94.4, t))
    if t < 103.5: return _launch(t)
    if t < 115.2: return 30.0
    if t < 116.4: return lerp(30.0, 36.0, smooth(115.2, 116.4, t))
    if t < 118.3: return lerp(36.0, 24.0, _blend((t - 116.4) / 1.9))          # slows past her (V2: 1.8 g)
    if t < 120.4: return 24.0
    if t < 122.4: return lerp(24.0, 32.0, smooth(120.4, 122.4, t))
    if t < 125.2: return 32.0
    if t < 127.0: return lerp(32.0, 18.0, _blend((t - 125.2) / 1.8))
    if t < 130.0: return 18.0
    return lerp(18.0, 42.0, smooth(130.0, 136.0, t))
_DT = 1.0 / 240; _T = []; _S = []; _V = []
def _build():
    s = 0.0; t = T0 - 0.5
    while t <= T1 + 0.6:
        v = car_v_raw(t); _T.append(t); _S.append(s); _V.append(v); s += v * _DT; t += _DT
_build()
def _at(arr, t):
    i = min(max(int((t - _T[0]) / _DT), 0), len(arr) - 2); u = (t - _T[i]) / _DT; return arr[i] + (arr[i + 1] - arr[i]) * u
def car_s(t): return _at(_S, t) - _at(_S, T0)      # metres travelled since 82.71 (car y = -s)
def car_v(t): return _at(_V, t)
def car_x(t): return LANE
def car_y(t): return -car_s(t)
def car_a(t): return (car_v(t + 0.02) - car_v(t - 0.02)) / 0.04
def car_pitch(t):                                  # nose dips under braking, lifts under the launch (body pivot)
    a = car_a(t)
    if 94.2 < t < 101.8: a = (car_v(t + 0.1) - car_v(t - 0.1)) / 0.2      # the springs take ~0.2 s to answer a gear change
    return math.radians(-0.11) * clamp(a, -10, 10)              # V3: road-car pitch, at most ~1.1 deg
def rpm(t):                                        # the tach needle: idle, a short flare at the throttle, then road speed in the gear
    v = car_v(t)
    if t < T_THR: return 950.0
    if t < T_S12: return max(950.0 + 3000.0 * smooth(T_THR, T_THR + 0.25, t) * (1 - smooth(T_THR + 0.4, T_THR + 1.0, t)), 8800.0 * v / V1MAX)
    return lerp(8800.0, 8800.0 * v / V2MAX, smooth(T_S12, T_S12 + 0.10, t))
def gear(t): return 1 if t < T_S12 else 2
B_YAW, B_ROLL = -0.011676, math.radians(-0.4356)   # B's car at f2480 (seg/B/HANDOVER.md, tB.py): eased out over 0.8 s
def _hand(t): return smooth(T0, T0 + 0.8, t)
def car_roll(t): return lerp(B_ROLL, math.radians(0.35) * math.sin(t * 1.9) * smooth(0, 1, car_v(t) / 20), _hand(t))
def car_yaw(t): return B_YAW * (1 - _hand(t))

# ------------------------------------------------------------------ the layout (all derived from the car's path)
Y_PAUSE = car_y(92.6) - 9.0                       # the dwell billboard (right side), where the car crawls past it
Y_GRID0 = 60.0                                    # explore rows start here (row 0 top edge, behind the opening) and run forward to doorway 1
def row_y(k): return Y_GRID0 - k * P - TILE / 2   # centre of grid row k
Y_TOWN_END = car_y(112.0) - 160.0
Y_P1 = car_y(T_P1) - 0.0                          # doorway 1 plane (end wall of seg 1)
Y_P2 = car_y(T_P2)                                # doorway 2 plane (start of seg 2)
Y_END = car_y(T1) - 900.0
Y_BB1 = car_y(83.4) - 26.0; Y_BB2 = car_y(85.1) - 24.0; Y_PAINT = car_y(87.0) - 11.5      # the two cue boards and the paint shop (world y)
WORLD_Y = {'pause': Y_PAUSE, 'bb1': Y_BB1, 'bb2': Y_BB2, 'paint': Y_PAINT}

# ------------------------------------------------------------------ her (walking on the right column, x = -9), two appearances
HER_X = -9.2; HER_V = 1.30
HER1 = dict(t0=117.0, t1=119.6, y0=car_y(118.45) - 2.0)         # the car overtakes her at ~118.45
HER2 = dict(t0=125.5, t1=131.2, y0=car_y(126.2) - 14.0, stop=128.6)
def her_pos(t, h):
    tt = min(t, h.get('stop', 1e9)); w = (tt - h['t0']) * HER_V
    if 'stop' in h and t > h['stop'] - 0.6:                     # she slows to a stop over ~0.6 s
        u = clamp((t - (h['stop'] - 0.6)) / 0.6); w = (h['stop'] - 0.6 - h['t0']) * HER_V + HER_V * 0.6 * (u - u * u / 2) / 0.5 * 0.5
    bob = 0.018 * abs(math.sin(math.pi * 1.9 * t)) * (1 - smooth(h.get('stop', 1e9) - 0.6, h.get('stop', 1e9), t))
    return (HER_X, h['y0'] - w, bob)
def her_active(t):
    if HER1['t0'] - 0.3 <= t <= HER1['t1'] + 0.3: return HER1
    if HER2['t0'] - 0.3 <= t <= HER2['t1'] + 0.3: return HER2
    return None

# ------------------------------------------------------------------ the rush (band tag): a camera path of its own
def rush_s(t):
    u = max(0.0, t - C['tag']); return car_s(C['tag']) + 4.0 + 40.0 * u + 26.0 * u ** 3.1
# ------------------------------------------------------------------ camera keys: (t, anchor, pos (dx, df, dz), look (dx, df, dz), lens)
# car: dx = world x offset from the car, df = metres ahead of the car, dz = height. her1/her2: the same, from her feet. grid: x, df from the car, z abs.
K = [
    (82.71, 'car', (2.2, -7.2, 0.80), (0.0, 8.0, 0.62), 30),                          # = segment B's end state (seg/B/seg.json)
    (83.40, 'car', (2.5, -8.6, 1.15), (-4.8, -3.0, 6.0), 38, 'bb1'),                  # the meme board flips to carbon on the cue, the car under it
    (84.05, 'car', (2.0, -8.5, 1.3), (-5.2, 0.0, 6.1), 30, 'bb1'),
    (84.60, 'car', (-0.6, -7.0, 1.5), (4.5, -2.0, 6.0), 32, 'bb2'),                   # swing to the left board
    (85.10, 'car', (-1.8, -6.5, 1.1), (5.0, 0.0, 6.4), 34, 'bb2'),                    # TRACK DAY flips
    (85.80, 'car', (-0.5, -6.0, 1.2), (5.2, 0.0, 6.4), 30, 'bb2'),
    (86.40, 'car', (2.4, -3.4, 0.55), (0.0, 0.6, 0.5), 32),                           # low rear three-quarter: wheel, caliper, wing
    (87.00, 'car', (2.9, -1.6, 0.9), (-8.9, 0.0, 2.6), 28, 'paint'),                  # the paint shop window: the purple swatch spreads as the car passes
    (87.60, 'car', (3.3, 0.6, 1.0), (-8.9, 0.0, 2.4), 28, 'paint'),
    (88.30, 'car', (2.3, 2.8, 0.5), (0.0, 0.2, 0.55), 30),                            # front three-quarter, low: the street behind has taken the tint
    (89.30, 'car', (-0.8, -10.0, 4.6), (-1.0, 40, 3.0), 26),
    (90.40, 'car', (1.6, -9.0, 2.6), (-2.0, 25, 3.0), 28),
    (91.80, 'car', (-1.75, -1.0, 1.05), (-7.3, 0.0, 2.9), 30, 'pause'),
    (93.60, 'car', (-1.75, -0.8, 1.10), (-7.3, 0.0, 3.0), 31, 'pause'),
    (94.50, 'car', (-1.70, -0.7, 1.15), (-7.2, 0.0, 3.0), 31, 'pause'),
    (95.40, 'car', (2.3, -6.0, 1.0), (0.0, 1.0, 0.6), 30),                            # V3: the launch from a little higher (rear wheel ~15 % of the frame in the strobe band)
    (96.20, 'car', (0.5, -3.9, 1.9), (0.0, -1.2, 0.9), 30),                           # up and over the wing
    (97.20, 'car', (2.6, -1.4, 1.25), (0.0, 0.8, 0.7), 30),                           # V3 (no lid dive: the engine is never shown under the lid): forward along the left flank
    (98.30, 'car', (3.3, 1.2, 0.62), (0.0, 0.3, 0.55), 30),                           # the 1-2 shift on "eighty-eight hundred": front wheel, yellow caliper, low
    (99.50, 'car', (3.0, -0.6, 0.75), (0.0, 0.2, 0.6), 30),                           # "rolling clap of thunder": side-on, the car pulling
    (100.20, 'car', (1.9, -3.4, 0.55), (0.0, 0.6, 0.5), 28),
    (T_PIPE, 'car', (0.0, -3.0, 0.42), (0.0, 1.0, 0.40), 28),                         # low behind: the DKWHEEL plate and the pipes (V2 came out of the tailpipe here)
    (101.10, 'car', (0.2, -4.0, 0.5), (0.0, 1.0, 0.5), 28),
    (101.70, 'car', (0.4, -8.0, 1.2), (0.0, 8, 0.7), 28),
    (103.50, 'car', (1.0, -14.0, 5.0), (0.0, 20, 1.0), 26),
    (106.50, 'car', (2.0, -22.0, 12.0), (0.0, 30, 0.0), 24),
    (110.00, 'car', (1.0, -24.0, 26.0), (0.0, 30, 0.0), 24),
    (112.70, 'grid', (0.0, -6.0, 46.0), (0.0, 32, 0.0), 24),
    (114.60, 'grid', (0.0, 18.0, 78.0), (0.0, 18.5, 0.0), 24),
    (115.50, 'grid', (0.0, 20.0, 78.0), (0.0, 20.2, 0.0), 24),
    (116.35, 'car', (0.8, -16.0, 34.0), (0.0, 10, 0.0), 24),                          # falling into the page as its sides fold up
    (117.10, 'car', (2.0, -9.5, 5.0), (-1.0, 10, 0.8), 26),
    (118.00, 'car', (1.5, -9.0, 4.2), (-2.6, 9, 0.8), 26),                            # she is ahead on the right, small, walking; the car passes her at 118.45
    (118.70, 'car', (2.6, -5.0, 0.9), (-0.6, 3.0, 0.8), 28),
    (119.90, 'car', (3.4, -0.6, 0.55), (0.0, 0.4, 0.5), 32),                          # "bleeding Ultraviolet": side-on at the wheels, the wall behind turns
    (120.90, 'car', (2.2, 3.8, 0.7), (0.0, 0.5, 0.6), 30),                            # front three-quarter: the whole corridor behind the car is violet
    (121.70, 'car', (0.9, 1.0, 3.2), (0.0, 6, 1.0), 28),                              # over the roof, facing the doorway
    (122.35, 'car', (1.2, -6.5, 1.3), (0.0, 10, 1.0), 28),
    (123.40, 'car', (3.6, -2.0, 0.8), (0.0, 5, 0.6), 30),
    (124.40, 'car', (2.6, 4.8, 1.0), (0.0, -1, 0.7), 30),
    (125.80, 'car', (3.0, -1.2, 0.7), (0.0, 3, 0.8), 28),
    (126.60, 'her2', (1.5, -4.6, 1.45), (-0.1, 4, 0.95), 35),                         # V3: back view, whole figure in frame (V2: 2 m, beanie and body cut)
    (127.60, 'her2', (1.7, -4.2, 1.50), (0.1, 3, 1.0), 35),
    (128.70, 'her2', (1.2, -4.0, 3.2), (0.0, 2, 1.1), 32),
    (129.90, 'her2', (0.6, -9.5, 7.6), (0.0, 2.0, 0.9), 26),
    (130.90, 'her2', (0.8, 4.0, 5.0), (2.0, 40, 1.5), 26),
    (132.30, 'car', (1.5, -7.0, 1.4), (0.0, 12, 1.0), 28),
    (134.00, 'car', (2.5, -5.0, 0.9), (0.0, 10, 0.9), 26),
    (135.21, 'car', (0.0, -4.5, 1.8), (0.0, 30, 1.5), 24),
    (136.40, 'rush', (0.0, 0.0, 2.6), (0.0, 30, 1.6), 20),
    (138.40, 'rush', (0.0, 0.0, 3.0), (0.0, 30, 1.4), 16),
]
def anchor(name, t):
    if name == 'car': return (car_x(t), car_y(t), 0.0)
    if name == 'her1': x, y, _ = her_pos(t, HER1); return (x, y, 0.0)
    if name == 'her2': x, y, _ = her_pos(t, HER2); return (x, y, 0.0)
    if name == 'grid': return (0.0, car_y(t), 0.0)
    if name == 'rush': return (0.0, -rush_s(t), 0.0)
    if name in WORLD_Y: return (0.0, WORLD_Y[name], 0.0)
    return (0.0, 0.0, 0.0)
def _abs(key, t, which):
    an = key[5] if (which == 'l' and len(key) > 5) else key[1]
    a = anchor(an, t); o = key[2 if which == 'p' else 3]
    if an in WORLD_Y: return (o[0], a[1] - o[1], o[2])
    if an == 'grid': return (o[0], a[1] - o[1], o[2])
    return (a[0] + o[0], a[1] - o[1], a[2] + o[2])
_KT = [k[0] for k in K]
def _cr(vals, ts, t, i):
    p = [vals[max(min(j, len(vals) - 1), 0)] for j in (i - 1, i, i + 1, i + 2)]
    tt = [ts[max(min(j, len(ts) - 1), 0)] for j in (i - 1, i, i + 1, i + 2)]
    h = tt[2] - tt[1]; u = (t - tt[1]) / h
    u = u * u * (3 - 2 * u) * 0.3 + u * 0.7
    out = []
    for a, b, c, d in zip(*p):
        m1 = (c - a) / max(tt[2] - tt[0], 1e-6) * h; m2 = (d - b) / max(tt[3] - tt[1], 1e-6) * h     # non-uniform Catmull-Rom tangents
        out.append((2 * u ** 3 - 3 * u ** 2 + 1) * b + (u ** 3 - 2 * u ** 2 + u) * m1 + (-2 * u ** 3 + 3 * u ** 2) * c + (u ** 3 - u ** 2) * m2)
    return out
def cam(t):
    """-> pos, look, up, lens (world)"""
    i = max(0, min(bisect.bisect_right(_KT, t) - 1, len(K) - 2))
    P_ = [_abs(k, t, 'p') for k in K]; L_ = [_abs(k, t, 'l') for k in K]; lens = [(k[4],) for k in K]
    tc = min(max(t, _KT[0]), _KT[-1])
    p = _cr(P_, _KT, tc, i); l = _cr(L_, _KT, tc, i); ln = _cr(lens, _KT, tc, i)[0]
    # straight-down section: up vector turns from world z to -y (screen up = forward)
    w = smooth(112.9, 114.4, t) * (1 - smooth(115.4, 116.4, t)); up = (0.0, -w, 1.0 - w)
    sh = shake(t); p = (p[0] + sh[0], p[1], p[2] + sh[1])
    return tuple(p), tuple(l), up, ln
def shake(t):
    v = car_v(t); r = 0.0035 * (math.sin(t * 71.0) + 0.6 * math.sin(t * 113.0 + 1.3)) * clamp(v / 30)
    kick = 0.0
    if C['down'] <= t < C['tag'] + 3.2:
        b = tl.beat_phase(t); kick = 0.014 * math.exp(-b * 0.625 / 0.07)
    return (r * 0.6, r + kick)

# ------------------------------------------------------------------ world states (0..1)
def ease_back(x, k=1.4):
    x = clamp(x) - 1; return x * x * ((k + 1) * x + k) + 1
BEAT = 0.625
T_BURST = C['down']                               # the Explore page bursts sideways out of the phone's frame (tiles pour over the void)
T_FOLD = C['down'] + BEAT                         # beat 2: the plain of posts folds up into walls, a wave running along the road from under the camera
T_ENG = C['down'] + 2.5 * BEAT                    # the standing walls start to stroke: the feed fires like a flat-six
def burst(t, h): return ease_back((t - T_BURST - h / 170.0) / 0.28, 1.1)            # a flat tile h metres out from the page edge appears
def fold(t, dy): return ease_back((t - T_FOLD - abs(dy) / 260.0) / 0.75, 0.9)        # 0 flat on the ground .. 1 standing
def arch_rise(t): return ease_io((t - T_FOLD - 0.6) / 1.2)                           # endless upper walls, towers, the end wall
def crank(t):                                     # crank position in 720-degree cycles: one cylinder fires on every 8th note; it revs out through the band tag
    c = max(0.0, t - T_ENG) / (3 * BEAT)
    if t > C['tag']: c += 0.42 * (t - C['tag']) ** 2
    return c
T_LOCK = C['data'] - 0.12; T_REL = C['dream'] - 0.12
def lock_hold(t): return smooth(T_LOCK, T_LOCK + 0.25, t) * (1 - smooth(T_REL, T_REL + 0.4, t))   # the engine holds its breath while it is locked on
PIST_A = 3.2
def piston(t, j):                                 # wall block j (0, 1, 2 = crank throws 240 degrees apart): 0 = out at the wall (TDC, where it fires), 1 = fully in
    a = smooth(T_ENG - 0.2, T_ENG + 0.8, t) * (1 - lock_hold(t))
    return a * 0.5 * (1 - math.cos(2 * math.pi * (2 * crank(t) - j * 2.0 / 3.0)))
def fire_phase(j, right): return (j / 3.0 + (0.5 if right else 0.0)) % 1.0          # where in the 720 cycle this cylinder fires: order 1-6-2-4-3-5
def face_cam(t, d=0.0):                           # tiles turn to face the camera: the lock (129.9 -> 132.2), then again for the rush
    a = ease_io((t - T_LOCK - 0.0035 * d) / 0.55) * (1 - ease_io((t - T_REL - 0.0012 * d) / 0.5))
    b = ease_io((t - (C['tag'] - 0.15) - 0.002 * d) / 0.6)
    return max(a, b)
def wall_scroll(t):                                                        # metres the wall feeds have scrolled up (speeds up on "bleeding", the dream swipe)
    return 4.0 * max(0, t - C['down']) + 10.0 * max(0, t - C['bleed']) * smooth(C['bleed'], C['bleed'] + 0.8, t) + 30.0 * smooth(C['dream'], C['dream'] + 1.4, t) + 18.0 * max(0, t - C['tag']) ** 2
def sky_feed(t): return smooth(C['down'] - 0.6, C['down'] + 1.2, t)     # dusk -> inside the feed
def verse_look(t): return smooth(82.9, 90.5, t)                         # 0 = segment B's town look (late afternoon), 1 = this segment's dusk
if __name__ == '__main__':
    for t in (82.71, 85.1, 89.3, 91.8, 94.5, 96.9, 101.5, 112.7, 115.21, 118.45, 122.55, 125.0, 129.9, 135.2, 138.3):
        print(f'{t:7.2f} s={car_s(t):7.1f} v={car_v(t):5.1f}  cam={tuple(round(c, 1) for c in cam(t)[0])}')
    print('Y_PAUSE', round(Y_PAUSE, 1), 'Y_GRID0', round(Y_GRID0, 1), 'Y_P1', round(Y_P1, 1), 'Y_P2', round(Y_P2, 1), 'HER1 y0', round(HER1['y0'], 1), 'HER2 y0', round(HER2['y0'], 1))
