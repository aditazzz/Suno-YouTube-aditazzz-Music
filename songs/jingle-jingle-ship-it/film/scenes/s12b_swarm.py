"""s12b_swarm (207.44 - 219.18): "Look what I can do!" The city's windows lift off their buildings, swarm, and settle into
JINGLE / JINGLE / SHIP IT (the title_sky_v2 picture); then the last chant plays over the title with the windows flashing on the beat,
the small red present does its four states on the snow, and Claude as Santa glides in at the top left.

The motion is the first film's (Look What I Can Do, web/js/s1/main.js, planRooms() + poseOf() + placeGlow()):
  - every room flies slot -> letter on easeIO (x^3 (6x^2 - 15x + 10)) in 0.6 s, with an arc toward the lens (it swells a little mid-flight)
  - a group's rooms land on the SUNG word: t0 = word - 0.5 + 0.12 * (1 - d) - 0.06 * h   (d = how far it travels, 0..1; h = its own random).
    Here the 0.5 is 0.66 (LEAD): the last room is home 0.06 s after the word, so the letter's neon lights on the word itself.
  - a glow flashes behind a room as it lands: sstep(0.82, 1, u) * env(t, landing, rise 0.04, fall 0.4)
  - rooms are paired to letter cells group by group, nearest first (here: in x order), so paths do not cross more than they must
What is new here: the rooms start as the lit windows of the towers (so there is a lift-off first, in five waves on Look / what / I / can /
do, centre of the city first), they hold as one turning flock in the sky until their word, and the windows that do not become rooms fly
with them as small lights and become each letter's neon tube.
All of it is a pure function of t.  Needs title_sky.plates() (cached in title_sky_work/plates.pkl).
"""
import os, sys, math, glob
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core as C, pipe as P
import title_sky as TS

SID = "s12b_swarm"; T0, T1 = 207.44, 219.18; W, H = C.W, C.H
CH = C.CHANT3
try: LW = list(C.line("Look what I can do")["wt"])[:5]            # Look, what, I, can, do
except Exception: LW = [207.44, 207.76, 208.00, 208.16, 208.32]
IT_LAG = 0.30                                                     # "it!" after "ship" (chant 1: 94.88 -> 95.20)
LAND = [CH["j1"], CH["j2"], CH["s1"], CH["s1"] + IT_LAG]          # the sung word each group lands on: JINGLE, JINGLE, SHIP, IT
FLY = 0.6                                                         # the first film's flight time
LEAD = 0.66                                                       # a flight starts this long before its word (the first film: 0.5, so its rooms land
                                                                  # 0.04-0.22 s AFTER the word; here the last room is home at word + 0.06 and the neon lights ON the word)
SETTLED = LAND[3] + 0.20                                          # every room is home (latest landing = word + 0.06)
T_OPEN = 209.05                                                   # until here the camera is close on the city and pulling back (2x plates, screen space)
# fireworks low over the roofs and under Santa (Run It's, over the city): (time, x, y, colour, size). They stay under the title and off Santa.
AX, TY0, PITCH = float(TS.AX), float(TS.TOP), TS.PY                # the title's own axis, its top, the room pitch (title_sky v3)
LY = [TY0 + (li * 11 + 4.5) * PITCH for li in range(3)]            # the three lines' centres (146, 366, 586)
TX0, TX1, TY1 = AX - 16.5 * TS.PX, AX + 16.5 * TS.PX, TY0 + 31 * PITCH   # the title block
BURSTS = [(CH["n"], 300, 770, "lilac", 0.9), (CH["n"], 1330, 885, "green", 1.0),
          (CH["r"], 300, 760, "yellow", 0.95), (CH["r"], 700, 890, "red", 1.3), (CH["r"], 1180, 895, "blue", 1.3), (CH["r"] + 0.12, 1620, 880, "orange", 1.0),
          (CH["j5"], 1690, 890, "red", 1.35), (CH["j5"], 240, 880, "green", 1.1), (CH["j5"] + 0.10, 960, 890, "white", 1.0), (CH["j6"], 600, 885, "yellow", 1.1), (CH["j6"], 1330, 890, "lilac", 1.35),
          (CH["s3"], 240, 870, "orange", 1.1), (CH["s3"], 960, 895, "green", 1.35), (CH["s3"], 1690, 875, "blue", 1.1),
          (CH["s3"] + IT_LAG, 600, 890, "red", 1.35), (CH["s3"] + IT_LAG, 1330, 895, "yellow", 1.35), (CH["s3"] + IT_LAG, 300, 765, "lilac", 0.9), (CH["s3"] + IT_LAG, 1690, 880, "green", 1.0)]
SHOTS = [("the lit city, close: the windows lift off on Look what I can do!", T0, 208.70), ("pull back with the swarm; the lines land on Jingle! Jingle! Ship it!", 208.70, CH["j3"]),
         ("close on JINGLE, the others dark", CH["j3"], CH["j4"]), ("close on the second JINGLE", CH["j4"], CH["s2"]), ("close on SHIP IT", CH["s2"], CH["w"]),
         ("wide: wrapped / broke / fixed / shipped, the present's four states along the roofs, a line flashing on each; Claude as Santa glides in", CH["w"], CH["g"]),
         ("gift it! the presents ship off; push in on Santa and the title", CH["g"], CH["r"]),
         ("receipt!: thumbs-up, fireworks, the letters chase", CH["r"], CH["j5"]), ("wide: the last Jingle! Jingle! Ship it!, fireworks, the sleigh ships", CH["j5"], T1)]
PRES_S, PRES_GY, PRES_GAP = 170, 1044, 150                        # the present's four states in a row on the snow, in front of the roofs (S, ground y, gap between them)
TC = np.array([AX, (TY0 + TY1) / 2], np.float32)                  # the title's centre
CF = np.array([AX, (TY0 + TY1) / 2 + 24], np.float32)              # where the flock holds
SANTA_T0, SANTA_T1 = CH["w"] - 0.05, CH["f"] + 0.15               # he glides in on "wrapped it! broke it!" (the first wide of the chant) and has stopped by "fixed it!"

def easeIO(u): u = np.clip(u, 0, 1); return u * u * u * (u * (6 * u - 15) + 10)
def sstep(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def env(t, t0, rise=0.05, fall=0.35):
    x = np.asarray(t - t0, np.float32); return np.where(x < 0, 0.0, np.minimum(1, x / rise) * np.exp(-np.maximum(0, x - rise) / fall))

_S = {}
def S():
    if _S: return _S
    pl = TS.plates(); rg = np.random.default_rng(1207)
    rooms = pl["rooms"]; n = len(rooms); L = pl["letters"]
    tgt = np.array([[r["x"] + r["w"] / 2, r["y"] + r["h"] / 2] for r in rooms], np.float32); rsz = np.array([[r["w"], r["h"]] for r in rooms], np.float32)
    let = np.array([r["letter"] for r in rooms]); grp = np.array([r["line"] for r in rooms]); grp[let >= 16] = 3
    wl = pl["windows"]; wc = wl[:, :2] + wl[:, 2:4] / 2; band = np.minimum(4, (np.abs(wc[:, 0] - 960) / 960 * 5).astype(int))
    # ---- which windows become rooms: 301 of the nearer towers' windows, all over the city; the centre of the city feeds line 1, the edges line 3
    near = np.nonzero(wl[:, 7] >= 1)[0]
    if len(near) < n + 40: near = np.argsort(-wl[:, 7] - rg.random(len(wl)) * 0.5)[:max(n + 40, len(near))]      # (the bigger city has fewer windows: take far ones too if needed)
    pick = rg.choice(near, n, replace=False); pick = pick[np.lexsort((rg.random(n), band[pick]))]
    slot_i = np.zeros(n, int); k0 = 0
    for g_ in (0, 1, 2, 3):                                           # pair in x order inside each group (the first film pairs nearest first)
        ri = np.nonzero(grp == g_)[0]; wi = pick[k0:k0 + len(ri)]; k0 += len(ri)
        slot_i[ri[np.argsort(tgt[ri, 0], kind="stable")]] = wi[np.argsort(wc[wi, 0], kind="stable")]
    is_room = np.zeros(len(wl), bool); is_room[slot_i] = True; sp_i = np.nonzero(~is_room)[0]; ns = len(sp_i)
    # ---- sparks: every other lit window. Each flies to a point on a letter's neon tube and becomes it.
    na = pl["neon_rgba"]; lab = pl["lab"]; tube = (na[..., 3] > 200) & (na[..., :3].max(axis=2) > 150)
    tp = [np.argwhere(tube & (lab == k))[:, ::-1].astype(np.float32) for k in range(len(L))]                      # (x, y) tube points per letter
    sgrp_cut = np.argsort(np.lexsort((rg.random(ns), band[sp_i])))                                                 # rank by band (centre first)
    line_of_spark = np.minimum(2, (sgrp_cut / ns * 3).astype(int)); s_let = np.zeros(ns, int); s_tgt = np.zeros((ns, 2), np.float32)
    for li in range(3):
        ks = [k for k in range(len(L)) if L[k]["line"] == li]; wts = np.array([len(tp[k]) for k in ks], np.float64); m = np.nonzero(line_of_spark == li)[0]
        ch = rg.choice(len(ks), len(m), p=wts / wts.sum())
        for j, c in zip(m, ch): s_let[j] = ks[c]; s_tgt[j] = tp[ks[c]][rg.integers(len(tp[ks[c]]))]
    sgrp = np.array([L[k]["line"] for k in s_let]); sgrp[s_let >= 16] = 3

    def plan(slot, target, group, bnd, spread, jit, late):
        """spread, jit: (x, y)"""
        """per-sprite constants of the flight (the first film's fly = {t0, d, arc}, plus the lift-off and the flock)"""
        m = len(slot); h = rg.random(m).astype(np.float32); z = rg.uniform(0.6, 1.15, m).astype(np.float32)
        base = (target - TC) * np.array(spread, np.float32) + (rg.normal(0, 1, (m, 2)) * np.array(jit)).astype(np.float32); hov0 = CF + base
        d = np.linalg.norm(hov0 - slot, axis=1); dn = np.zeros(m, np.float32)
        for b in range(5):
            q = bnd == b
            if q.any(): dn[q] = d[q] / d[q].max()
        tdep = np.array(LW, np.float32)[bnd] + 0.03 + 0.12 * (1 - dn) - 0.03 * h                                   # lift-off: far ones first, as in the first film; the first leave ON "Look"
        dA = 0.75 + 0.25 * rg.random(m).astype(np.float32)
        arc = (40 + 130 * rg.random(m).astype(np.float32)) * np.where(slot[:, 0] < 960, -1, 1)                      # the lift curls outward, then in
        dB = np.zeros(m, np.float32); d2 = np.linalg.norm(target - hov0, axis=1)
        for g_ in range(4):
            q = group == g_
            if q.any(): dB[q] = d2[q] / d2[q].max()
        tB = np.array(LAND, np.float32)[group] - LEAD + 0.12 * (1 - dB) - 0.06 * h + (rg.uniform(0, late, m).astype(np.float32) if late else 0)
        ph = rg.uniform(0, 6.28, (m, 2)).astype(np.float32)
        return dict(slot=slot.astype(np.float32), tgt=target.astype(np.float32), base=base, h=h, z=z, tdep=tdep, dA=dA, arc=arc, tB=tB, ph=ph)
    RM = plan(wc[slot_i], tgt, grp, band[slot_i], (0.62, 0.80), (60, 36), 0.0)
    SK = plan(wc[sp_i], s_tgt, sgrp, band[sp_i], (0.72, 0.86), (105, 58), 0.20)
    RM.update(size=rsz, wsz=wl[slot_i, 2:4], wcol=wl[slot_i, 4:7].astype(np.float32), let=let, glow=np.array([r["glow"] for r in rooms], np.float32) * 255,
              spr=[r["img"] for r in rooms], rect=[(int(math.floor(r["x"])), int(math.floor(r["y"])), int(math.ceil(r["x"] + r["w"])), int(math.ceil(r["y"] + r["h"]))) for r in rooms])
    SK.update(col=np.clip(wl[sp_i, 4:7] * 1.05, 0, 255).astype(np.float32), px=(wl[sp_i, 7] + 2).astype(int), let=s_let, wsz=wl[sp_i, 2:4])
    # ---- the city: when each lit window goes dark
    dep = np.full((H, W), -1e9, np.float32); tw = np.zeros(len(wl), np.float32); tw[slot_i] = RM["tdep"]; tw[sp_i] = SK["tdep"]
    for (x, y, w_, h_), td in zip(wl[:, :4], tw):
        dep[max(0, int(y) - 1):int(math.ceil(y + h_)) + 2, max(0, int(x) - 1):int(math.ceil(x + w_)) + 1] = td
    # ---- the title's neon as an overlay, the letter map, the settled picture, the light the title adds (for the flashes)
    RX0, RY0, RX1, RY1 = int(max(0, TX0 - 120)) // 2 * 2, 0, int(min(W, TX1 + 120)) // 2 * 2, int(min(H, TY1 + 140)) // 2 * 2    # the title's region (everything it lights)
    nrgb = na[RY0:RY1, RX0:RX1, :3].astype(np.float32); nal = na[RY0:RY1, RX0:RX1, 3].astype(np.float32) / 255
    off = pl["city_off"].astype(np.float32); lit = pl["lit_off"].astype(np.float32); litp = pl["lit_off"]
    tlight = np.clip(lit[RY0:RY1, RX0:RX1] - off[RY0:RY1, RX0:RX1], 0, 255); dlit = lit[RY0:RY1, RX0:RX1] - off[RY0:RY1, RX0:RX1]
    YB = 1400; dep2 = np.full((2 * H - YB, 2 * W), -1e9, np.float32)                                                # the same departure map at 2x (the city band only)
    for (x, y, w_, h_), td in zip(wl[:, :4] * 2, tw):
        dep2[max(0, int(y) - 2 - YB):int(math.ceil(y + h_)) + 3 - YB, max(0, int(x) - 2):int(math.ceil(x + w_)) + 2] = td
    lab2 = cv2.resize(lab, (2 * W, 2 * H), interpolation=cv2.INTER_NEAREST)
    lm = cv2.GaussianBlur((na[..., 3] > 128).astype(np.float32), (0, 0), 1.2)                                        # the letters' shapes (plate + tube): what a flash fills
    lm2 = (cv2.resize(lm, (2 * W, 2 * H), interpolation=cv2.INTER_LINEAR) * 255).astype(np.uint8)
    gcol = np.array([np.array(l["glow"], np.float32) * 255 * 0.82 + 255 * 0.18 for l in L], np.float32)             # each letter's own light, a little lifted
    import parcel as PC
    bbs = [PC.parcel(st_, PRES_S) for st_ in (1, 2, 3, 4)]; ws = [r[2][2] - r[2][0] for r in bbs]; x = 960 - (sum(ws) + 3 * PRES_GAP) / 2; pres_x = []
    for r, w_ in zip(bbs, ws): pres_x.append(x + (r[1][0] - r[2][0])); x += w_ + PRES_GAP                           # anchors, so the row of four is centred on the frame
    tland = np.array([float((RM["tB"][let == k] + FLY).max()) for k in range(len(L))], np.float32)                 # when each letter's last room is home
    fr = pl["front"].astype(np.float32); fa = fr[..., 3:] / 255
    # ---- asterisk flakes round the title (the still's), as one overlay
    ast = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (x, y, r_) in AST:
        f = C.flake_sprite(int(r_ * 2.3), P.PAL["white"], seed=x); P.paste(ast, f, int(x - f.width / 2), int(y - f.height / 2))
    asta = np.asarray(ast, np.float32)
    _S.update(lm=lm[RY0:RY1, RX0:RX1], lm2=lm2, gcol=gcol, fillc=gcol[lab[RY0:RY1, RX0:RX1]], pres_x=pres_x)
    _S.update(litp=litp, dlit=dlit, dep2=dep2, YB=YB, lab2=lab2, on2=pl["on2x"], off2=pl["off2x"], lit2=pl["lit2x"], front2=pl["front2x"], front8=pl["front"])
    _S.update(pl=pl, RM=RM, SK=SK, dep=dep, on=pl["city_on"], off8=pl["city_off"], off=off, lit=lit, nrgb=nrgb, nal=nal, lab=lab[RY0:RY1, RX0:RX1], reg=(RX0, RY0, RX1, RY1), tlight=tlight,
              tland=tland, front_rgb=fr[..., :3] * fa, front_a=fa, L=L, n=n, ast_rgb=asta[..., :3], ast_a=asta[..., 3:] / 255, last_dep=float(tw.max()), santa={})
    return _S

# ------------------------------------------------------------------ where a sprite is at time t (vectorised over all sprites)
def pose(M, t):
    """-> pos (m, 2), eA, eB, uB.  F = slot -> flock (lift-off);  pos = F -> letter on the first film's easeIO over 0.6 s."""
    eA = sstep(0.0, 1.0, (t - M["tdep"]) / M["dA"]); uB = np.clip((t - M["tB"]) / FLY, 0, 1); eB = easeIO(uB)
    th = -0.85 * (1 - C.ease((t - 207.7) / 1.5)); br = 1 + 0.10 * math.sin(2 * math.pi * (t - 207.5) / 1.1); ca, sa = math.cos(th), math.sin(th)
    b = M["base"] * (0.82 + 0.18 * (M["z"][:, None] - 0.6) / 0.55); hov = CF + br * np.stack([b[:, 0] * ca - b[:, 1] * sa, b[:, 0] * sa + b[:, 1] * ca], 1)
    hov = hov + 13 * np.stack([np.sin(5.1 * t + M["ph"][:, 0]), np.cos(4.3 * t + M["ph"][:, 1])], 1)                   # each one's own small wander inside the flock
    v = hov - M["slot"]; nrm = np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-3); perp = np.stack([-v[:, 1], v[:, 0]], 1) / nrm
    F = M["slot"] + v * eA[:, None] + perp * (M["arc"] * np.sin(np.pi * eA))[:, None]
    return F + (M["tgt"] - F) * eB[:, None], eA, eB, uB

def letter_gain(s, t):
    """how lit each letter's neon is (0..1): it lights when its last room is home, with the landing flash on top."""
    tl = s["tland"]; return sstep(tl - 0.06, tl + 0.16, t) * (1 + 0.55 * env(t, tl, 0.04, 0.35))

LN = [list(range(0, 6)), list(range(6, 12)), list(range(12, 16)), [16, 17]]; ALL = list(range(18))
def _events():
    ev = [(CH["j3"], LN[0], 1.0), (CH["j4"], LN[1], 1.0), (CH["s2"], LN[2], 1.0), (CH["s2"] + IT_LAG, LN[3], 1.0),
          (CH["w"], LN[0], 1.0), (CH["b"], LN[1], 1.0), (CH["f"], LN[2] + LN[3], 1.0), (CH["sh"], ALL, 1.1),          # wrapped / broke / fixed: a line each; shipped: all of it
          (CH["g"], ALL, 1.0), (CH["n"], LN[0] + LN[1], 1.0), (CH["r"], ALL, 1.25),
          (CH["j5"], LN[0], 1.25), (CH["j6"], LN[1], 1.25), (CH["s3"], LN[2], 1.25), (CH["s3"] + IT_LAG, ALL, 1.25)]
    for b in C.beats_in(CH["r"] + 0.30, CH["j5"] - 0.15):                # the held bar: a chase runs along every line on each beat
        for k in ALL: ev.append((b + 0.045 * (k % 6 if k < 12 else (k - 12)), [k], 0.9))
    return ev
EV = _events(); HITS = [CH[k] for k in ("j3", "j4", "s2", "w", "b", "f", "sh", "g", "n", "r", "j5", "j6", "s3")]
def flash(t):
    f = np.zeros(18, np.float32)
    for (te, ks, a) in EV:
        if te <= t < te + 1.6: f[ks] += a * float(env(t, te, 0.03, 0.28))
    return f

def _gain_map(s, g, sig=5.0): return cv2.GaussianBlur(g[s["lab"]], (0, 0), sig)

# ------------------------------------------------------------------ the camera: the world rect the frame sees, shot by shot
def rc(cx, cy, z): w = W / z; h = H / z; return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
def about(px, py, z): return (px - px / z, py - py / z, px - px / z + W / z, py - py / z + H / z)          # zoom z keeping the world point (px, py) where it is
def lerp_rect(r0, r1, e): return tuple(r0[i] + (r1[i] - r0[i]) * e for i in range(4))
def cam_rect(t):
    if t < T_OPEN:                                                         # the lit city, large in frame (it is 1.8x bigger now: 1.5x is enough); then back and up with the swarm
        z = C.lerp(1.5, Z_OPEN, float(easeIO((t - 207.52) / (T_OPEN - 207.52)))); w = W / z; h = H / z; return ((W - w) / 2, H - h, (W + w) / 2, float(H))
    if t < CH["j3"]: return lerp_rect(((W - W / Z_OPEN) / 2, H - H / Z_OPEN, (W + W / Z_OPEN) / 2, float(H)), rc(AX, LY[1], 1.5), float(easeIO((t - T_OPEN) / (SETTLED - 0.05 - T_OPEN))))   # push in on the title as the lines land: it ends centred in frame
    if t < CH["j4"]: return rc(AX, LY[0] + 26, 1.60 + 0.05 * C.prog(t, CH["j3"], CH["j4"] - CH["j3"]))    # cut: close on the line being sung
    if t < CH["s2"]: return rc(AX, LY[1] - 8, 1.50 + 0.04 * C.prog(t, CH["j4"], CH["s2"] - CH["j4"]))
    if t < CH["w"]: return rc(AX, LY[2] - 5, 1.60 + 0.05 * C.prog(t, CH["s2"], CH["w"] - CH["s2"]))       # SHIP IT, with the present on its roof under it
    zw = lambda tt: 1.0 + 0.012 * (min(tt, CH["g"]) - CH["w"]) + 0.022 * C.pulse(tt, [CH["w"], CH["b"], CH["f"], CH["sh"]], 8)
    if t < CH["g"]: return about(960, 1040, zw(t) * Z_WIDE)                          # cut: wide, kicking on wrapped / broke / fixed / shipped (the row of presents under the title)
    if t < CH["r"]: return lerp_rect(about(960, 1040, zw(t) * Z_WIDE), R_PUSH_END, float(easeIO((t - CH["g"] - 0.42) / (CH["r"] - CH["g"] - 0.50))))   # the presents ship off (gone by g + 0.57), then push in as Santa glides in
    if t < CH["j5"]: return lerp_rect(R_PUSH_END, R_DRIFT, C.prog(t, CH["r"], CH["j5"] - CH["r"]))                    # a slow drift closer through the held bar
    return rc(960, 540, min(1.0, 0.955 + 0.006 * (t - CH["j5"]) + 0.020 * C.pulse(t, [CH["j5"], CH["j6"], CH["s3"], CH["s3"] + IT_LAG], 9)))   # cut: everything, kicking on the chant
# final (FILM_QA_FIXES 4): 4%+ of the frame clear above JINGLE (and its snow caps, world y 38) in every wide: the wides ease back a touch,
# anchored low; the two pushes sit a few px higher (were (87, 4, 1832, 985.6) and (110, 10, 1809, 965.7); the open ended at z 1.0)
Z_OPEN = 0.99; Z_WIDE = 0.954
R_PUSH_END = (87.0, -5.0, 1832.0, 976.6)                                    # Santa and the whole title as a group, 1.10x (58 px of sky either side)
R_DRIFT = (110.0, -3.0, 1809.0, 952.7)                                     # 1.13x
def warp(src, rect, sc=1.0, off=(0, 0), border=cv2.BORDER_REFLECT_101):
    """the camera: rect (world px) of src (sc x world; off = src's own top-left in its px) -> the 1920x1080 frame."""
    x0, y0, x1, y1 = rect; k = W / (x1 - x0) / sc
    if abs(k - 1) < 1e-6 and abs(x0 * sc - off[0]) < 1e-6 and abs(y0 * sc - off[1]) < 1e-6 and src.shape[:2] == (H, W): return src
    M = np.float32([[k, 0, -(x0 * sc - off[0]) * k], [0, k, -(y0 * sc - off[1]) * k]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR if k <= 1.0 else cv2.INTER_CUBIC, borderMode=border)

def gains(t):
    """how lit each letter is: during the three closes only the line being sung is on, the others go dark."""
    g = np.ones(18, np.float32)
    if CH["j3"] <= t < CH["w"]:
        g[:] = 0.10
        if t < CH["j4"]: g[LN[0]] = 1
        elif t < CH["s2"]: g[LN[1]] = 1
        else:
            g[LN[2]] = 1
            if t >= CH["s2"] + IT_LAG: g[LN[3]] = 1
    return g

# ------------------------------------------------------------------ Claude as Santa (the cast plates; drawn at the size he is shown)
def _santa_files():
    fs = sorted(glob.glob(os.path.join(C.CAST, "claude_santa_sleigh*.png")))
    if not fs: return None, None
    stem = lambda f: os.path.splitext(os.path.basename(f))[0].lower()
    a = [f for f in fs if "thumb" in stem(f)] or [f for f in fs if stem(f).endswith(("_a", "-a"))] or fs
    b = [f for f in fs if "rail" in stem(f) or "hands" in stem(f)] or [f for f in fs if stem(f).endswith(("_b", "-b"))] or a
    return a[0], b[0]
def _santa_sprite(s, f):
    """the plate at twice his box (720 px), with a rim of the J's red light on his lower right -> premultiplied rgb, alpha, halo (float)."""
    if f not in s["santa"]:
        p = Image.open(f).convert("RGBA"); p = p.crop(p.getbbox())
        if TS.SANTA_FLIP: p = p.transpose(Image.FLIP_LEFT_RIGHT)
        b = TS.SANTA_BOX; k = 2 * min((b[2] - b[0]) / p.width, (b[3] - b[1]) / p.height); p = p.resize((max(2, int(p.width * k)), max(2, int(p.height * k))), Image.LANCZOS)
        a = np.asarray(p, np.float32); al = a[..., 3] / 255; rgb = a[..., :3] * np.array((0.94, 0.96, 1.0), np.float32)
        sh = np.zeros_like(al); d = 14; sh[:-d, :-d] = al[d:, d:]; rim = cv2.GaussianBlur(al * (1 - sh), (0, 0), 3.0)
        rgb = np.clip(rgb + rim[..., None] * np.array((1.0, 0.80, 0.50), np.float32) * 255 * 0.70, 0, 255)                # a warm rim on the side of the sign
        big = cv2.copyMakeBorder(al, 160, 160, 160, 160, cv2.BORDER_CONSTANT, value=0)
        if "thumb" in os.path.basename(f).lower(): cv2.circle(big, (160 + int(0.650 * al.shape[1]), 160 + int(0.439 * al.shape[0])), int(0.075 * al.shape[1]), 1.3, -1, cv2.LINE_AA)
        halo = cv2.GaussianBlur(big, (0, 0), 46) * 0.30                                                                   # a soft warm glow round him
        s["santa"][f] = (rgb * al[..., None], al, halo)
    return s["santa"][f]
def santa_world(t, w, h):
    """top-left of his sprite in the world at time t: glides in from beyond the left edge, eases to a stop in his box, bobs a little, hops on the thumbs-up."""
    b = TS.SANTA_BOX; ex = b[0] + ((b[2] - b[0]) - w) / 2; ey = b[1] + ((b[3] - b[1]) - h) / 2; u = C.prog(t, SANTA_T0, SANTA_T1 - SANTA_T0); e = C.ease_out(u, 3)
    x = C.lerp(-w - 60, ex, e); y = C.lerp(ey - 54, ey, e) + 16 * math.sin(math.pi * e) * (1 - e) + 4 * math.sin(2 * math.pi * (t - SANTA_T0) / 1.7) * min(1, max(0, t - SANTA_T0)) * (1 - 0.6 * e)
    return x, y - C.hop(t, CH["r"], 9, 0.26)
def draw_santa(s, fr, t, z, x0, y0):
    if t < SANTA_T0: return None
    fa_, fb_ = _santa_files()
    if fa_ is None: return None
    rgb, al, halo = _santa_sprite(s, fa_ if t >= CH["r"] else fb_); k = z / 2          # hands on the rail while he glides; the thumbs-up lands on "receipt!"
    w1, h1 = al.shape[1] / 2, al.shape[0] / 2; wx, wy = santa_world(t, w1, h1); sx, sy = (wx - x0) * z, (wy - y0) * z; w, h = max(2, int(round(w1 * z))), max(2, int(round(h1 * z)))
    if sx > W or sy > H or sx + w < 0 or sy + h < 0: return None
    itp = cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR; rgb = cv2.resize(rgb, (w, h), interpolation=itp); al = cv2.resize(al, (w, h), interpolation=itp)[..., None]
    pd = int(round(80 * z)); hl = cv2.resize(halo, (w + 2 * pd, h + 2 * pd), interpolation=cv2.INTER_AREA); X, Y = int(round(sx)), int(round(sy))
    hx0, hy0 = X - pd, Y - pd; X0, Y0, X1, Y1 = max(hx0, 0), max(hy0, 0), min(hx0 + hl.shape[1], W), min(hy0 + hl.shape[0], H)
    if X1 > X0 and Y1 > Y0:                                                # a cool backlight so he parts from the night
        q = np.clip(hl[Y0 - hy0:Y1 - hy0, X0 - hx0:X1 - hx0, None], 0, 0.6) * np.array((1.0, 0.84, 0.62), np.float32); r = fr[Y0:Y1, X0:X1]; r[:] = 255 - (255 - r) * (1 - q)
    X0, Y0, X1, Y1 = max(X, 0), max(Y, 0), min(X + w, W), min(Y + h, H)
    if X1 > X0 and Y1 > Y0:
        r = fr[Y0:Y1, X0:X1]; a_ = al[Y0 - Y:Y1 - Y, X0 - X:X1 - X]; r[:] = r * (1 - a_) + rgb[Y0 - Y:Y1 - Y, X0 - X:X1 - X]
    return (sx, sy, sx + w, sy + h)

# ------------------------------------------------------------------ the present: its four states in a row on the snow, drawn at the size they are shown
def presents(s, t):
    """-> [(state, anchor x, ground y, scale)] in the world at time t.
    The wrapped one sits small in its place from the first frame and pops big on "wrapped it!"; broke / fixed pop in beside it on their words; the fourth
    slides in on the PROD sleigh on "shipped it!". On "gift it!" all four hop and ship off to the right. On the last chant the sleigh crosses once more."""
    X = s["pres_x"]; out = []; g = CH["g"]
    def gone(i):                                                           # after "gift it!": a hop, then away to the right, the sleigh first
        u = (t - (g + 0.12 + 0.03 * (3 - i))) / 0.36; return (2300 * C.ease_in(u, 2.2) if u > 0 else 0.0), -C.hop(t, g, 30, 0.20)
    if t < g + 0.60:
        rp = s["pl"]["present"]; k0 = rp["S"] / PRES_S; tj = CH["w"] - 0.30                 # on its roof (title_sky's place) until it jumps down into the first place
        if t < tj: out.append((1, rp["x"], rp["y"], k0))
        elif t < CH["w"]:
            u = (t - tj) / 0.30; e = C.ease(u); out.append((1, C.lerp(rp["x"], X[0], e), C.lerp(rp["y"], PRES_GY, u * u) - 170 * math.sin(math.pi * u) * (1 - u * 0.5), C.lerp(k0, 1.0, e)))
        else:
            dx, dy = gone(0); v = t - CH["w"]; out.append((1, X[0] + dx, PRES_GY + dy, 1 + 0.15 * math.exp(-v * 13) * math.cos(v * 21)))
        for i, key in ((1, "b"), (2, "f")):
            if t >= CH[key]: dx, dy = gone(i); out.append((i + 1, X[i] + dx, PRES_GY + dy, C.pop(t - CH[key], 13, 20)))
        if t >= CH["sh"] - 0.24:                                           # arrives from the right and stops on the word (nothing is crossed on the way: its place is the last)
            dx, dy = gone(3); u = C.prog(t, CH["sh"] - 0.24, 0.24); out.append((4, X[3] + 520 * (1 - C.ease_out(u, 3)) + dx, PRES_GY + dy - C.hop(t, CH["sh"], 14, 0.2), 1.0))
    if t >= CH["j6"] - 0.05: out.append((4, -260 + (t - CH["j6"] + 0.05) * 1750, PRES_GY - 6 * abs(math.sin((t - CH["j6"]) * 9)), 1.0))   # "ship it!": it ships
    return out
def draw_presents(s, img, t, z, x0, y0):
    import parcel as PC
    boxes = []
    for (st, x, gy, sc) in presents(s, t):
        if sc <= 0.03: continue
        Sn = 323 if z > 1.3 else PRES_S; res = PC.parcel(st, Sn); im, (ax, ay), bb = res[0], res[1], res[2]; k = z * PRES_S / Sn * sc
        sx, sy = (x - x0) * z - ax * k, (gy - y0) * z - ay * k
        if sx > W or sy > H or sx + im.width * k < 0 or sy + im.height * k < 0: continue
        if abs(k - 1) > 0.004: im = im.resize((max(2, int(round(im.width * k))), max(2, int(round(im.height * k)))), Image.LANCZOS if k < 1 else Image.BILINEAR)
        P.paste(img, im, int(round(sx)), int(round(sy))); boxes.append((sx + bb[0] * k, sy + bb[1] * k, sx + bb[2] * k, sy + bb[3] * k))
    return boxes

AST = [(72, 200, 13), (86, 470, 12), (300, 640, 14), (560, 662, 11), (735, 118, 10), (738, 612, 10), (1848, 150, 15), (1840, 420, 12), (1856, 640, 14)]   # the still's
def draw_asterisks(img, z, x0, y0):
    for (x, y, r_) in AST:
        f = C.flake_sprite(int(r_ * 4.6), P.PAL["white"], seed=x); n = max(4, int(round(f.width * z / 2))); sx, sy = (x - x0) * z, (y - y0) * z
        if -n < sx < W + n and -n < sy < H + n: P.paste(img, f.resize((n, n), Image.LANCZOS), int(round(sx - n / 2)), int(round(sy - n / 2)))

def fireworks(fr, t, z, x0, y0):
    """bursts of piped-palette sparks in the empty sky beside the title and low over the roofs: on "no gift receipt!" and all through the last Jingle! Jingle! Ship it!"""
    act = [b for b in BURSTS if b[0] <= t < b[0] + 1.3]
    if not act: return
    acc = np.zeros((H, W, 3), np.float32); core = np.zeros((H // 4, W // 4, 3), np.float32)
    for (tb, cx, cy, cn, size) in act:
        r = np.random.default_rng(int(tb * 100) + int(cx)); n = int(200 * size); n1 = int(n * 0.68); ang = r.uniform(0, 2 * np.pi, n); ph = r.uniform(0, 6.28, n)
        v = np.where(np.arange(n) < n1, r.uniform(360, 580, n), r.uniform(70, 320, n)) * size; px = max(2, int(round(3 * z * min(1.35, size))))
        col = np.where((np.arange(n) >= n1)[:, None] | (r.random((n, 1)) < 0.15), 255.0, np.array(TS.glowcol(cn), np.float32)[None] * 255).astype(np.float32)   # a ring in the colour, a white heart
        for dt, wgt in ((0.0, 1.0), (0.022, 0.65), (0.044, 0.42), (0.066, 0.25)):
            u = t - dt - tb
            if u <= 0: continue
            d = v * (1 - math.exp(-3.2 * u)) / 3.2; x = np.round((cx + np.cos(ang) * d - x0) * z).astype(int); y = np.round((cy + np.sin(ang) * d + 60 * u * u - y0) * z).astype(int)
            al = max(0.0, 1 - u / 1.25) ** 1.3 * (0.7 + 0.3 * np.sin(38 * u + ph)) * wgt; ok = (x >= 0) & (x < W - px) & (y >= 0) & (y < H - px)
            for dy in range(px):
                for dx in range(px): np.add.at(acc, (y[ok] + dy, x[ok] + dx), (col * al[:, None])[ok] * (1.0 if (dx == px // 2 and dy == px // 2) else 0.6))
        u = t - tb
        if u < 0.16:                                                       # the pop of light at its heart
            sx, sy = int((cx - x0) * z), int((cy - y0) * z)
            if 0 <= sx < W and 0 <= sy < H: cv2.circle(core, (sx // 4, sy // 4), max(2, int(9 * size * z)), tuple(float(c) * 255 * 1.1 * (1 - u / 0.16) for c in (np.array(TS.glowcol(cn)) * 0.6 + 0.4)), -1, cv2.LINE_AA)
    half = cv2.GaussianBlur(cv2.resize(acc, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.0 * z)        # the glow, at half size (it is soft anyway)
    fr += acc * 1.5 + cv2.resize(half, (W, H), interpolation=cv2.INTER_LINEAR) * 3.2
    if core.max() > 1: fr += cv2.resize(cv2.GaussianBlur(core, (0, 0), 4.5 * z), (W, H), interpolation=cv2.INTER_LINEAR)

# ------------------------------------------------------------------ the swarm's sprites (rooms and small lights), drawn through a camera (z, x0, y0)
def draw_swarm(s, fr, t, z=1.0, x0=0.0, y0=0.0):
    RM, SK = s["RM"], s["SK"]; ident = abs(z - 1) < 1e-6 and abs(x0) < 1e-6 and abs(y0) < 1e-6; org = np.array([x0, y0], np.float32)
    acc = np.zeros((H, W, 3), np.float32)
    for dt, wgt in ((0.0, 1.0), (1 / 60, 0.55)):                             # the other windows, as small lights (two samples a sixtieth apart = a short streak)
        p, eA, eB, uB = pose(SK, t - dt); vis = (t - dt >= SK["tdep"]) & (uB < 1); p = (p - org) * z
        al = (1 - sstep(0.72, 1.0, uB)) * (0.75 + 0.25 * np.sin(11 * t + SK["ph"][:, 0])) * wgt * (1 + 0.35 * env(t - dt, SK["tdep"], 0.02, 0.14))
        xi = np.round(p[:, 0]).astype(int); yi = np.round(p[:, 1]).astype(int)
        shr = 1 - 0.68 * sstep(0.25, 0.95, eA)                               # a whole window tile as it lets go, a small light once it is up in the flock
        tw_ = np.maximum(1, np.round(SK["wsz"][:, 0] * z * shr)).astype(int); th_ = np.maximum(1, np.round(SK["wsz"][:, 1] * z * shr)).astype(int)
        xi = xi - tw_ // 2; yi = yi - th_ // 2; ca = SK["col"] * (al / np.sqrt(np.maximum(1.0, tw_ * th_ / 9.0)) ** 0.5)[:, None]
        for dy in range(int(th_[vis].max()) if vis.any() else 0):
            for dx in range(int(tw_[vis].max())):
                q = vis & (tw_ > dx) & (th_ > dy); X = xi[q] + dx; Y = yi[q] + dy; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
                np.add.at(acc, (Y[ok], X[ok]), ca[q][ok])
    p, eA, eB, uB = pose(RM, t); left = t >= RM["tdep"]                      # the rooms: a lit window that grows into a room with her footage in it
    fs = RM["size"] * (0.72 + 0.50 * (RM["z"] - 0.6) / 0.55)[:, None]; sz = RM["wsz"] + (fs - RM["wsz"]) * np.clip(eA * 2.6, 0, 1)[:, None]; sz = sz + (RM["size"] - sz) * eB[:, None]
    sz = sz * (1 + 0.12 * RM["h"] * np.sin(np.pi * eB))[:, None] * z; mix = sstep(0.04, 0.30, eA); ps = (p - org) * z      # they grow to room size early: tiles with pictures, not confetti
    flare = 1 + 0.8 * env(t, RM["tdep"], 0.02, 0.14)                           # a window flares as it lets go
    kg = sstep(0.82, 1.0, uB) * env(t, RM["tB"] + FLY, 0.04, 0.4)                                                   # the first film's landing glow
    for i in np.argsort(sz[:, 0], kind="stable"):
        if not left[i]: continue
        if uB[i] >= 1 and ident:
            ax0, ay0, ax1, ay1 = RM["rect"][i]; fr[ay0:ay1, ax0:ax1] = s["litp"][ay0:ay1, ax0:ax1]
        else:
            w_, h_ = max(2, int(round(sz[i, 0]))), max(2, int(round(sz[i, 1]))); X, Y = int(round(ps[i, 0] - w_ / 2)), int(round(ps[i, 1] - h_ / 2))
            if X < 0 or Y < 0 or X + w_ > W or Y + h_ > H: continue
            im = cv2.resize(RM["spr"][i], (w_, h_), interpolation=cv2.INTER_AREA).astype(np.float32)
            if mix[i] < 1: wc = np.minimum(RM["wcol"][i] * flare[i], 255); im = wc + (im - wc) * mix[i]
            fr[Y:Y + h_, X:X + w_] = im
            cx, cy = int(ps[i, 0]), int(ps[i, 1])
            if 2 <= cx < W - 2 and 2 <= cy < H - 2: acc[cy - 1:cy + 2, cx - 1:cx + 2] += RM["wcol"][i] * (0.22 + 0.5 * (flare[i] - 1)) * (1 - mix[i]) + RM["glow"][i] * 0.10 * mix[i]
        if kg[i] > 0.01:
            cx, cy = int((RM["tgt"][i, 0] - x0) * z), int((RM["tgt"][i, 1] - y0) * z)
            if 10 <= cx < W - 10 and 7 <= cy < H - 7: acc[cy - 6:cy + 7, cx - 9:cx + 10] += RM["glow"][i] * (0.16 * kg[i])
    acc = np.minimum(acc, 232)                                               # a tile is a lit window, never a white-out
    half = cv2.GaussianBlur(cv2.resize(acc, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 1.6 * z)
    fr += acc * 0.9 + cv2.resize(half, (W, H), interpolation=cv2.INTER_LINEAR) * 1.2

# ------------------------------------------------------------------ the three kinds of frame
def frame_open(s, t, rect):
    """207.44-209.05: the lit city, close (from the 3840 px plates so the windows are sharp), the windows lifting off, the camera pulling back."""
    z = W / (rect[2] - rect[0]); going = t < s["last_dep"] + 0.02
    if z >= 1.3:
        st = s["off2"]
        if going:
            st = st.copy(); band = st[s["YB"]:]; sel = s["dep2"] > t; band[sel] = s["on2"][s["YB"]:][sel]
        fr = warp(st, rect, 2.0).astype(np.float32); f = warp(s["front2"], rect, 2.0).astype(np.float32)
    else:
        st = np.where((s["dep"] > t)[..., None], s["on"], s["off8"]) if going else s["off8"]
        fr = warp(st, rect, 1.0).astype(np.float32); f = warp(s["front8"], rect, 1.0).astype(np.float32)
    draw_swarm(s, fr, t, z, rect[0], rect[1]); al = f[..., 3:] / 255
    return fr * (1 - al) + f[..., :3] * al
def frame_title(s, t, rect, g=None):
    """the title over the dark city, each letter at its own gain g[k] (0 = unlit, 1 = lit, more = flashing; default: the chant's gains and flashes).
    Wide shots from the 1920 px plates, closes from the 3840 px ones."""
    z = W / (rect[2] - rect[0]); g = (gains(t) * (1 + flash(t))) if g is None else g.astype(np.float32); RX0, RY0, RX1, RY1 = s["reg"]
    if z <= 1.12:
        fr = s["off"].copy()
        if g.max() > 0.004:
            gm = _gain_map(s, g); reg = fr[RY0:RY1, RX0:RX1]
            reg += s["dlit"] * np.minimum(gm, 1)[..., None] + s["tlight"] * (np.clip(gm - 1, 0, 3) * 0.7)[..., None]
            fb = (np.clip(gm - 1, 0, 1) * 0.80 * s["lm"])[..., None]; reg[:] = reg * (1 - fb) + s["fillc"] * fb       # the flash fills the whole letter with its colour
        fr = fr * (1 - s["front_a"]) + s["front_rgb"]
        return warp(np.clip(fr, 0, 255), rect, 1.0)
    cx0 = int(max(0, math.floor(rect[0] * 2) - 2)); cy0 = int(max(0, math.floor(rect[1] * 2) - 2)); cx1 = int(min(2 * W, math.ceil(rect[2] * 2) + 2)); cy1 = int(min(2 * H, math.ceil(rect[3] * 2) + 2))
    out = s["off2"][cy0:cy1, cx0:cx1].astype(np.float32)
    if g.max() > 0.004:
        D = s["lit2"][cy0:cy1, cx0:cx1].astype(np.float32) - out; gm = cv2.GaussianBlur(g[s["lab2"][cy0:cy1, cx0:cx1]], (0, 0), 10.0)
        out = out + D * np.minimum(gm, 1)[..., None] + np.clip(D, 0, 255) * (np.clip(gm - 1, 0, 3) * 0.7)[..., None]
        if gm.max() > 1.01:
            fb = (np.clip(gm - 1, 0, 1) * 0.80 * (s["lm2"][cy0:cy1, cx0:cx1].astype(np.float32) / 255))[..., None]; out = out * (1 - fb) + s["gcol"][s["lab2"][cy0:cy1, cx0:cx1]] * fb
    fc = s["front2"][cy0:cy1, cx0:cx1].astype(np.float32); al = fc[..., 3:] / 255; out = out * (1 - al) + fc[..., :3] * al
    return warp(np.clip(out, 0, 255), rect, 2.0, off=(cx0, cy0), border=cv2.BORDER_REPLICATE if rect[1] < 0 else cv2.BORDER_REFLECT_101)
def frame_settle(s, t, rect):
    """209.05-210.48: the lines land. A letter's neon (and its dark plate, glow and snow) comes on when its last room is home; the rooms and
    the small lights are drawn through the camera at the size they are shown."""
    fr = np.array(frame_title(s, t, rect, g=letter_gain(s, t)), np.float32); draw_swarm(s, fr, t, W / (rect[2] - rect[0]), rect[0], rect[1])
    return fr

KNEE = 200.0
def rolloff(fr):
    """final (FILM_QA_FIXES 8): the neon must not pin a channel at 255 and wash to white. Above the knee the brightest channel is
    compressed smoothly (asymptote 248) and the other two are scaled with it, so each letter keeps its hue."""
    m = fr.max(2); hi = m > KNEE
    if not hi.any(): return fr
    mm = m[hi]; tgt = KNEE + (248.0 - KNEE) * (1 - np.exp(-(mm - KNEE) / (248.0 - KNEE))); fr = fr.copy(); fr[hi] *= (tgt / mm)[:, None]
    return fr
def render(t):
    s = S(); rect = cam_rect(t); z, x0, y0 = W / (rect[2] - rect[0]), rect[0], rect[1]
    if t < T_OPEN: fr = frame_open(s, t, rect)
    elif t < SETTLED: fr = frame_settle(s, t, rect)
    else:
        fr = frame_title(s, t, rect).astype(np.float32); fireworks(fr, t, z, x0, y0)
    draw_santa(s, fr, t, z, x0, y0)
    fr = rolloff(fr)
    img = Image.fromarray(np.clip(fr + 0.5, 0, 255).astype(np.uint8), "RGB")
    if t >= CH["j3"]: draw_asterisks(img, z, x0, y0)
    draw_presents(s, img, t, z, x0, y0)
    return C.snow(img, t, n=80, seed=12, fluffy=True)

def checks():
    s = S(); P.CHECKS.clear(); frame = (0, 0, W, H); RM = s["RM"]; names = ["JINGLE (line 1)", "JINGLE (line 2)", "SHIP IT (line 3)"]
    line = np.array([s["L"][k]["line"] for k in RM["let"]]); rects = np.array(RM["rect"], np.float32)
    for li in range(3):
        r = rects[line == li]; C.check(f"{SID}: {names[li]} of rooms on the title's axis (x {AX:.0f}), settled", (r[:, 0].min(), r[:, 1].min(), r[:, 2].max(), r[:, 3].max()), (AX - 700, 0, AX + 700, H))
    tb = (rects[:, 0].min(), rects[:, 1].min(), rects[:, 2].max(), rects[:, 3].max())
    import parcel as PC
    bx = []
    for st_, x in zip((1, 2, 3, 4), s["pres_x"]):
        res = PC.parcel(st_, PRES_S); (ax, ay), bb = res[1], res[2]; bx.append((x - ax + bb[0], PRES_GY - ay + bb[1], x - ax + bb[2], PRES_GY - ay + bb[3]))
    row = (bx[0][0], min(b_[1] for b_ in bx), bx[3][2], max(b_[3] for b_ in bx)); C.check(f"{SID}: the row of four presents (wrapped, broke, fixed, shipped) on the frame axis", row, frame)
    gaps = [bx[i + 1][0] - bx[i][2] for i in range(3)]; top = min(PRES_GY - (PRES_GY - b_[1]) * 1.16 for b_ in bx)
    P.CHECKS.append(f"{'PASS' if max(gaps) - min(gaps) < 2 and min(gaps) > 60 else 'FAIL'}  {SID}: equal gaps between the four presents: {[round(g_) for g_ in gaps]} px; margins {row[0]:.0f} / {W - row[2]:.0f} px")
    P.CHECKS.append(f"{'PASS' if top - tb[3] >= 12 else 'FAIL'}  {SID}: the presents never reach the title: their highest point at the top of a pop is y {top:.0f}, the title's rooms end at y {tb[3]:.0f} ({top - tb[3]:.0f} px)")
    for nm, a_, b_ in SHOTS:
        r0, r1 = cam_rect(a_ + 0.001), cam_rect(b_ - 0.001); P.CHECKS.append(f"INFO  {SID}: shot {a_:.2f}-{b_:.2f} '{nm}': camera x {r0[0]:.0f}-{r0[2]:.0f}, y {r0[1]:.0f}-{r0[3]:.0f} ({W / (r0[2] - r0[0]):.2f}x) -> x {r1[0]:.0f}-{r1[2]:.0f}, y {r1[1]:.0f}-{r1[3]:.0f} ({W / (r1[2] - r1[0]):.2f}x)")
    zmax = max(W / (cam_rect(tt)[2] - cam_rect(tt)[0]) for tt in np.arange(CH["j5"], T1, 1 / 30)); sb = TS.SANTA_BOX
    P.CHECKS.append(f"{'PASS' if zmax <= 1.0 else 'FAIL'}  {SID}: last wide shot never closer than 1.00x (max {zmax:.3f}x): Santa (x {sb[0]}-{sb[2]}) and the present are never cut by the frame on the kicks")
    lastland = float((RM["tB"] + FLY).max()); firstdep = float(min(RM["tdep"].min(), s["SK"]["tdep"].min()))
    P.CHECKS.append(f"INFO  {SID}: lift-off {firstdep:.2f}-{s['last_dep']:.2f} s on Look/what/I/can/do {[round(x, 2) for x in LW]}; rooms land on the sung words (last room at word + 0.06): JINGLE {LAND[0]:.2f}, JINGLE {LAND[1]:.2f}, SHIP {LAND[2]:.2f}, IT {LAND[3]:.2f}; last room home {lastland:.2f} s (settled picture from {SETTLED:.2f})")
    P.CHECKS.append(f"{'PASS' if lastland <= 210.6 else 'FAIL'}  {SID}: the swarm is settled by 210.60 s (last landing {lastland:.2f})")
    fa_, fb_ = _santa_files(); b = TS.SANTA_BOX
    if fa_:
        P.CHECKS.append(f"{'PASS' if tb[0] - b[2] >= 40 and b[2] - b[0] >= 480 else 'FAIL'}  {SID}: Claude as Santa ({os.path.basename(fb_)} gliding, {os.path.basename(fa_)} stopped) rests in x {b[0]}-{b[2]}, y {b[1]}-{b[3]}: {b[2] - b[0]} px wide, {tb[0] - b[2]:.0f} px clear of the title's rooms; every room is home {SANTA_T0 - lastland:.1f} s before he enters")
        grp = (b[0] + tb[2]) / 2; P.CHECKS.append(f"{'PASS' if abs(grp - W / 2) <= 0.01 * W else 'FAIL'}  {SID}: Santa + the title as one group: x {b[0]}-{tb[2]:.0f}, centre x {grp:.0f} ({grp - W / 2:+.0f} px from the frame axis); sky left of Santa {b[0]} px, right of the title {W - tb[2]:.0f} px")
    else: P.CHECKS.append(f"INFO  {SID}: Claude as Santa: the cast plate has not landed (build/cast_v1/claude_santa_sleigh*.png); his place x {b[0]}-{b[2]}, y {b[1]}-{b[3]} is empty sky")
    C.save_checks(SID)

if __name__ == "__main__":
    checks()
