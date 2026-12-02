// Fourth cut. Movement VII: unexpected feature. Spoken outro, 222.08 s to the end of the song (275.96 s). a_toaster.js is the third cut
// and stays as it is; this is a copy with three things new (her notes of Nov 29):
//   229.2  "Let the machine do the math, let it write the code": no bust of numerals any more. The gold line walks on along the
//          ground, and a thinner line leaves it and does the math: the three Lorenz equations appear, the loop that steps them is
//          typed out, and the line draws their path, which never repeats and has no last step. Real mathematics, no emblem.
//          Then, as before, the gold line itself goes on to the leaf ("dreaming"), the hand, the musical curve, the heart, the wave.
//   257.2  "and somehow more powerful" is the peak of the film: the lone line rears up into the great wave of the approved look frame
//          (f_power4.js), the two of them at ease inside it. It holds through the swell of the music, never still, and subsides
//          without breaking into the one line again (265.3).
//   269.8  the line has become a cursor: the cursor of the Claude app's chat box. "Hey Claude, does that make sense?" is typed there,
//          sent (274.78), and the mark waits. No response. 279.2 black.
//   222.1  hard cut: a toaster on one of the pedestals, engraved like a great invention. Its slots glow.
//   224.95 just after "...better toast than me": the toast pops. Hold.
//   243.2  "to make ourselves more powerful": the line runs on and rears up into one towering wave over the heart
//   248.6  the camera draws back until everything is small on one long line
//   250.5  "less attached to power": one by one the forms let go; the wave subsides without breaking; the heart is last
//   255.9  only one golden line is left, and the camera comes down close beside it.
// Needs: people, bloom, objects, cradle, phone, orchid, cut4, a_look4, phone4, power4.
// SIXTH CUT (Dec 1, 2026). Written by make_toaster6.py from a_toaster4.js, which is not touched. Adita asked for every scene
// to be watched for emotion and effect. The song's last swell runs from 260.5 s to 272.0 s and is the loudest music in it;
// in the fourth and fifth cuts the great wave had gone by 265.3 s and a lone line carried the loudest six seconds.
//   257.2   the wave rises with "and somehow more powerful", as before (nothing before 260.5 s is changed)
//   260.5   the music hits: light runs up through the whole wave at once and spray bursts off its lip; the picture steps closer
//   263-270 it holds, never still, and the camera keeps coming closer, toward the two of them
//   266     the music draws breath, and so does the wave; 267.15: the second surge, and it lifts again
//   269.9   it lets go in one breath: the whole picture closes like an eyelid onto the gold line (to 270.95); the line
//           draws in and stands up as the cursor (271.6), and the Claude app comes up round it as the music stops (272.0).
//           (The fourth cut's way out, the rise run backwards, is too slow for this and leaves their faces floating.)
//   271.96  "Hey Claude, does that make sense?" is typed, as before (nothing from here on is changed)
// Request (only the frames that change): test anim toaster6 people,bloom,objects,cradle,phone,orchid,cut4,a_look4,phone4,power4,a_toaster6 1.25 918 1200 10 1
// EIGHTH CUT (Dec 1, 2026). Written by make_toaster8.py from a_toaster6.js, which is not touched. Needs people8 in the place of people and power8 in the place of power4:
// under the great wave the two of them have the redrawn faces. And the Claude app comes up over a second (271.25 to 272.35 s)
// instead of under half of one. Every frame before 257.2 s and after 272.4 s is the sixth cut's.
// Request (only the frames that change): test anim toaster8 people8,bloom,objects,cradle,phone,orchid,cut4,a_look4,phone4,power8,a_toaster8 1.25 838 1212 10 1
AN.toaster8 = (() => {
  const F0 = 5330, FPS = 24, T0 = F0 / FPS /* 222.08 s */, FE = 6714 /* 279.75 s: the song ends at 275.96, the cursor waits on in silence */, DUR = (FE - F0) / FPS;
  const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
  // the heart's beat: a quick swell on each beat of the song that dies away before the next
  const hbeat = ts => { const i = beatAt(ts); if (i < 0) return 0; const dt = ts - BEATS[i]; return Math.min(1, dt / 0.06) * Math.exp(-dt / 0.24); }, hbAmp = ts => smooth(242.3, 243.1, ts) * (1 - smooth(253.2, 254.0, ts));
  const TPOP = 224.95, YB = 835, X0 = 432.75, YQ = 500, YW = 540, ZW = 0.40, CWX = 4155, CWY = 540, TBLK = 279.18, MSG = 'Hey Claude, does that make sense?', TT = [];
  for (const [w, t, d] of [['Hey', 271.96, 0.08], [' ', 272.3, 0], ['Claude,', 272.4, 0.06], [' ', 273.3, 0], ['does', 273.42, 0.05], [' ', 273.8, 0], ['that', 273.86, 0.03], [' ', 273.97, 0], ['make', 274.0, 0.035], [' ', 274.14, 0], ['sense?', 274.16, 0.05]]) for (let k = 0; k < w.length; k++) TT.push(t + k * d);
  // the Claude app at the end: AQ design px to one of the screen's 921 x 2000 units; its chat box's caret stands at (X0 + 6, YQ)
  const AQ = 1.25, AX = 960 - 460.5 * AQ, AY = YQ - 1109 * AQ, TSEND = 274.78;
  // what the machine is given, and what it writes
  const EQ = ['dx/dt = 10 (y − x)', 'dy/dt = x (28 − z) − y', 'dz/dt = x y − (8/3) z'], CODE = ['for (;;) {', '  dx = 10 * (y - x)', '  dy = x * (28 - z) - y', '  dz = x * y - (8 / 3) * z', '  x += dx * dt', '  y += dy * dt', '  z += dz * dt', '  line.to(0.8 * x + 0.6 * y, z)', '}'], NCODE = CODE.reduce((n, l) => n + l.length, 0);
  // the peak: the great wave rises TW0..TW1, holds, and subsides TS0..TS1
  const TW0 = 257.2, TW1 = 259.5, TS0 = 269.9, TS1 = 270.95, SG = [260.5, 267.15] /* the two surges of the last swell */, TCUR = 271.6 /* the line stands as the cursor */;
  const pchip = (K, m0 = null) => { // monotone cubic through keys [[t, v], ...]
    const n = K.length, h = [], d = [], m = new Array(n);
    for (let i = 0; i < n - 1; i++) { h.push(K[i + 1][0] - K[i][0]); d.push((K[i + 1][1] - K[i][1]) / h[i]); }
    m[0] = m0 === null ? d[0] : m0; m[n - 1] = 0;
    for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (h[i - 1] + h[i]) * 3 / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]);
    return t => { if (t <= K[0][0]) return K[0][1]; if (t >= K[n - 1][0]) return K[n - 1][1]; let i = 0; while (t > K[i + 1][0]) i++; const x = (t - K[i][0]) / h[i], x2 = x * x, x3 = x2 * x;
      return (2 * x3 - 3 * x2 + 1) * K[i][1] + (x3 - 2 * x2 + x) * h[i] * m[i] + (-2 * x3 + 3 * x2) * K[i + 1][1] + (x3 - x2) * h[i] * m[i + 1]; };
  };
  let LTc, LSc, PT, backSlice, slot1, slot2, cut4, LN, SA, SEC, QX, QY, tipS, camX, camY, camZ, riseF, cw = 38.4, FORMS, YL0, ZE, XE, HBI = [0, 0], HC0 = [0, 0], lzTip = null, peak = null, APP = null;

  const init = async () => {
    // ---- the toaster and its pedestal, as in the approved frame, engraved once ----
    const [lc, L] = mkD(), [tcv, T] = mkD(0.75), d = [78, -32], C = [972, 470];
    const P = (f) => { const p = new Path2D(); f(p); return p; };
    const topOutline = (p, dx = 0, dy = 0, rev = false) => { if (!rev) { p.lineTo(760 + dx, 484 + dy); p.bezierCurveTo(760 + dx, 454 + dy, 784 + dx, 430 + dy, 814 + dx, 430 + dy); p.lineTo(1056 + dx, 430 + dy); p.bezierCurveTo(1086 + dx, 430 + dy, 1110 + dx, 454 + dy, 1110 + dx, 484 + dy); } else { p.lineTo(1110 + dx, 484 + dy); p.bezierCurveTo(1110 + dx, 454 + dy, 1086 + dx, 430 + dy, 1056 + dx, 430 + dy); p.lineTo(814 + dx, 430 + dy); p.bezierCurveTo(784 + dx, 430 + dy, 760 + dx, 454 + dy, 760 + dx, 484 + dy); } };
    const front = P(p => { p.moveTo(760, 640); topOutline(p); p.lineTo(1110, 640); p.closePath(); });
    const top = P(p => { p.moveTo(760, 484); topOutline(p); p.lineTo(1110 + d[0], 484 + d[1]); topOutline(p, d[0], d[1], true); p.closePath(); });
    const side = P(p => { p.moveTo(1110, 484); p.lineTo(1110 + d[0], 484 + d[1]); p.lineTo(1110 + d[0], 640 + d[1]); p.lineTo(1110, 640); p.closePath(); });
    const tp = (u, v) => [814 + u * 242 + v * d[0], 430 + v * d[1]];
    const slot = v0 => P(p => { const a = tp(0.08, v0), b = tp(0.92, v0), c = tp(0.92, v0 + 0.17), e = tp(0.08, v0 + 0.17); p.moveTo(...a); p.lineTo(...b); p.lineTo(...c); p.lineTo(...e); p.closePath(); });
    const slice = (v, rise, h) => { const m = tp(0.5, v + 0.085), x0 = m[0] - 92, x1 = m[0] + 92, yb = m[1] - rise, yt = yb - h; return P(p => { p.moveTo(x0, yb); p.lineTo(x0, yt + 34); p.bezierCurveTo(x0 - 13, yt + 30, x0 - 13, yt + 6, x0 + 8, yt + 4); p.bezierCurveTo(x0 + 50, yt - 8, x1 - 50, yt - 8, x1 - 8, yt + 4); p.bezierCurveTo(x1 + 13, yt + 6, x1 + 13, yt + 30, x1, yt + 34); p.lineTo(x1, yb); p.closePath(); }); };
    backSlice = slice(0.2, 34, 150); slot1 = slot(0.2); slot2 = slot(0.62);
    const rectP = (x, y, w, h) => P(p => p.rect(x, y, w, h));
    const slab = rectP(690, 650, 540, 30), mould = P(p => { p.moveTo(706, 680); p.lineTo(1214, 680); p.bezierCurveTo(1200, 700, 1166, 696, 1160, 712); p.lineTo(760, 712); p.bezierCurveTo(754, 696, 720, 700, 706, 680); p.closePath(); }), neck = rectP(760, 712, 400, 13), shaft = rectP(772, 725, 376, 400);
    const feet = [rectP(790, 640, 44, 10), rectP(1036, 640, 44, 10)], knob = rectP(1136, 536, 30, 15);
    cut4 = [slab, front, side, top];
    T.fillStyle = '#000'; T.fillRect(0, 0, DW, DH);
    const G = (x0, y0, x1, y1, stops, c = T) => { const g = c.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, v]) => g.addColorStop(o, `rgb(${v * 255 | 0},${v * 255 | 0},${v * 255 | 0})`)); return g; };
    T.fillStyle = G(0, 725, 0, 1080, [[0, 0.5], [1, 0.12]]); T.fill(shaft);
    for (let i = 0; i < 8; i++) { const x = 772 + i * 47; T.save(); T.clip(shaft); T.globalCompositeOperation = 'multiply'; T.fillStyle = G(x, 0, x + 47, 0, [[0, 0.25], [0.3, 0.6], [0.62, 1], [0.92, 0.5], [1, 0.2]]); T.fillRect(x, 725, 47, 400); T.restore(); }
    T.fillStyle = G(0, 712, 0, 725, [[0, 0.8], [1, 0.45]]); T.fill(neck);
    T.fillStyle = G(0, 680, 0, 712, [[0, 0.3], [0.5, 0.75], [1, 0.4]]); T.fill(mould);
    T.fillStyle = G(690, 0, 1230, 0, [[0, 0.5], [0.35, 0.95], [0.8, 0.6], [1, 0.35]]); T.fill(slab);
    T.fillStyle = '#555'; feet.forEach(f => T.fill(f));
    T.fillStyle = G(0, 400, 0, 500, [[0, 0.95], [1, 0.55]]); T.fill(top);
    T.save(); T.clip(top); T.fillStyle = G(760, 0, 1190, 0, [[0, 0.25], [0.14, 0.8], [0.5, 1], [0.86, 0.75], [1, 0.3]]); T.globalCompositeOperation = 'multiply'; T.fillRect(700, 380, 540, 140); T.restore();
    T.fillStyle = G(0, 450, 0, 620, [[0, 0.4], [0.5, 0.2], [1, 0.12]]); T.fill(side);
    T.fillStyle = G(0, 430, 0, 640, [[0, 0.98], [0.2, 0.72], [0.46, 0.5], [0.5, 0.14], [0.62, 0.2], [0.66, 0.6], [0.86, 0.42], [0.9, 0.1], [1, 0.1]]); T.fill(front);
    T.save(); T.clip(front); T.globalCompositeOperation = 'screen'; T.fillStyle = G(790, 0, 900, 0, [[0, 0], [0.5, 0.55], [1, 0]]); T.fillRect(790, 430, 110, 190); T.fillStyle = G(1020, 0, 1110, 0, [[0, 0], [1, 0.25]]); T.fillRect(1020, 430, 90, 190); T.restore();
    T.fillStyle = '#000'; T.fill(slot1); T.fill(slot2);
    T.fillStyle = '#eee'; T.fill(knob);
    // the glory: radiating lines behind the invention
    for (let a = 0; a < 360; a += 1.5) { const q = Math.round(a / 1.5), r0 = 250 + (q % 2 ? 26 : 0), r1 = (q % 4 === 0 ? 640 : q % 2 ? 520 : 580), c = Math.cos(a * Math.PI / 180), s = Math.sin(a * Math.PI / 180), pts = []; for (let k = 0; k <= 20; k++) { const r = lerp(r0, r1, k / 20); pts.push([C[0] + c * r, C[1] + s * r, 1.5 * (1 - k / 20) + 0.3]); } ribbon(L, pts, '#A8854B', 0.9); }
    for (const r of [236, 244]) { L.strokeStyle = '#A8854B'; L.lineWidth = r === 244 ? 1.4 : 0.7; L.beginPath(); L.arc(C[0], C[1], r, 0, TAU); L.stroke(); }
    const CORD = [[1150, 618], [1215, 636], [1246, 668], [1262, 760], [1330, 868], [1520, 930], [1760, 905], [1960, 860]], cord = crSample(CORD, 20);
    const solids = [shaft, neck, mould, slab, ...feet, front, top, side];
    L.save(); L.globalCompositeOperation = 'destination-out'; L.lineWidth = 22; L.lineJoin = 'round'; solids.forEach(s => { L.fill(s); L.stroke(s); }); L.lineWidth = 16; L.beginPath(); cord.forEach((p, i) => i ? L.lineTo(p[0], p[1]) : L.moveTo(p[0], p[1])); L.stroke(); L.restore();
    engraveRaster(L, sampler(tcv), { x0: 680, y0: 236, x1: 1240, y1: 1080, pitch: 4.4, wmin: 0, wmax: 3.5, gamma: 1.15, step: 2, colorFn: () => '#D9B36A' });
    L.save(); L.globalAlpha = 0.5; L.save(); L.clip(side); L.strokeStyle = '#B58F52'; L.lineWidth = 0.7; for (let k = -40; k < 80; k++) { L.beginPath(); L.moveTo(1090 + k * 5, 400); L.lineTo(1090 + k * 5 - 120, 660); L.stroke(); } L.restore(); L.restore();
    L.strokeStyle = '#F0D699'; L.lineJoin = 'round'; L.lineWidth = 1.7; [front, top, side, slab, mould, neck, shaft].forEach(s => L.stroke(s)); L.lineWidth = 1.1; [slot1, slot2, knob, ...feet].forEach(s => L.stroke(s));
    L.beginPath(); L.moveTo(1151, 500); L.lineTo(1151, 592); L.lineWidth = 2.2; L.stroke();
    for (let i = 1; i < 8; i++) { L.lineWidth = 0.8; L.beginPath(); L.moveTo(772 + i * 47, 725); L.lineTo(772 + i * 47, 1080); L.stroke(); }
    L.font = 'italic 400 46px Cormorant'; L.fillStyle = '#E9CB8C'; L.textBaseline = 'middle'; L.letterSpacing = '3px'; L.fillText('Fig. 1', 250, 972); L.letterSpacing = '0px';
    LTc = lc;
    // the slice of toast, engraved once, raised and lowered as it pops
    const [s2, L2] = mkD(), [t2, T2] = mkD(0.75); T2.fillStyle = '#000'; T2.fillRect(0, 0, DW, DH); T2.fillStyle = G(0, 240, 0, 440, [[0, 0.95], [1, 0.6]], T2); T2.fill(backSlice); T2.strokeStyle = '#6a6a6a'; T2.lineWidth = 9; T2.save(); T2.clip(backSlice); T2.stroke(backSlice); T2.restore();
    engraveRaster(L2, sampler(t2), { x0: 846, y0: 227.2, x1: 1068, y1: 396, pitch: 4.4, wmin: 0, wmax: 3.5, gamma: 1.15, step: 2, colorFn: () => '#E0A050' });
    { const r = rng(3); L2.fillStyle = '#F2C27A'; for (let i = 0; i < 900; i++) { const x = 850 + r() * 280, y = 230 + r() * 210; if (L2.isPointInPath(backSlice, x * S, y * S)) { L2.globalAlpha = 0.5 + 0.5 * r(); L2.beginPath(); L2.arc(x, y, 0.6 + r() * 0.9, 0, TAU); L2.fill(); } } L2.globalAlpha = 1; }
    L2.strokeStyle = '#F0D699'; L2.lineJoin = 'round'; L2.lineWidth = 1.7; L2.stroke(backSlice); LSc = s2;
    const [p0, px0] = mkD(); plate(px0, { base: [12, 12, 14], tint: [44, 36, 24], sheen: (x, y) => 0.7 * Math.exp(-(((x - 960) / 560) ** 2 + ((y - 480) / 420) ** 2)) }); PT = p0;
    riseF = pchip([[0, -150], [0.07, -40], [0.17, 52], [0.28, 8], [0.37, -66], [0.45, -53], [0.54, -66], [0.6, -63], [0.66, -66], [9, -66]]);
    // ---- the line: the cord, two exact steps, a leaf, a hand, a musical curve, an imperfect drawing, and on ----
    const pts = [], idx = {}, put = arr => { for (const p of arr) { const l = pts[pts.length - 1]; if (!l || Math.hypot(p[0] - l[0], p[1] - l[1]) > 0.5) pts.push([p[0], p[1]]); } }, last = () => pts.length - 1;
    const seg = (a, b, st = 6) => { const n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / st)), o = []; for (let k = 0; k <= n; k++) o.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); return o; };
    put(crSample([...CORD, [2070, 836], [2150, 830]], 20)); idx.cord = 7 * 20; idx.st0 = last();
    // fourth cut: where the bust of numerals stood, the gold line only walks on along the ground (the machine's own line does the math above it)
    const BU = [[2176, 828], [2262, 827], [2350, 829], [2440, 830], [2535, 830]];
    put(seg([2150, 830], BU[0])); idx.stA = last(); put(crSample([[2150, 830], ...BU, [2600, 833]], 6).slice(6, -6)); idx.st1 = last();
    const B = [2760, 860], ax = [Math.cos(-1.082), Math.sin(-1.082)], nx = [-ax[1], ax[0]], LL = 300, lw = u => 66 * Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(u, 0.8))), 0.9), lp = (u, o) => [B[0] + ax[0] * LL * u + nx[0] * o, B[1] + ax[1] * LL * u + nx[1] * o];
    put(crSample([BU[BU.length - 1], [2600, 833], [2658, 846], [2714, 872], B, lp(0.12, 2)], 14).slice(0, 4 * 14 + 1)); idx.lf0 = last() - 2 * 14; idx.lfB = last();
    { const lf = []; for (let k = 1; k <= 50; k++) lf.push(lp(k / 50, 8 * Math.sin(Math.PI * k / 50))); for (let k = 49; k >= 0; k--) lf.push(lp(k / 50, lw(k / 50))); for (let k = 1; k <= 50; k++) lf.push(lp(k / 50, -0.92 * lw(k / 50))); put(lf); } idx.lfT = last();
    put(crSample([lp(0.9, -0.92 * lw(0.9)), lp(1, 0), [2985, 560], [3062, 612], [3104, 720], [3150, 820], [3230, 864], [3296, 886], [3329, 868]], 14).slice(14)); idx.lf1 = last() - 2 * 14;
    const HP = [[-50, 0], [-56, 60], [-70, 125], [-80, 185], [-76, 210], [-64, 214], [-54, 196], [-50, 150], [-46, 200], [-44, 240], [-36, 262], [-24, 262], [-18, 240], [-16, 170], [-10, 230], [-6, 278], [4, 296], [16, 292], [20, 268], [22, 172], [30, 225], [36, 260], [46, 272], [56, 262], [58, 236], [56, 160], [60, 118], [80, 138], [104, 158], [120, 166], [128, 154], [118, 130], [92, 96], [72, 56], [58, 0]].map(p => [3385 + p[0] * 1.12, 868 - p[1] * 1.12]);
    idx.hdA = last(); put(crSample([[3296, 886], ...HP, [3478, 892]], 8).slice(8, -8)); idx.hdB = last();
    const CL = [[-6, 130], [-22, 148], [-18, 176], [10, 196], [44, 182], [56, 140], [36, 100], [-10, 86], [-50, 110], [-62, 160], [-40, 215], [4, 270], [36, 330], [40, 372], [22, 396], [0, 372], [-10, 320], [-4, 230], [6, 120], [12, 40], [2, 10], [-24, 0], [-48, 14], [-58, 36], [-78, 44], [-92, 26], [-82, -4], [-46, -28], [20, -38], [110, -20]].map(p => [4180 + p[0] * 0.95, 885 - p[1] * 0.95]);
    { const b = last(); put(crSample([HP[HP.length - 2], HP[HP.length - 1], [3478, 892], [3545, 884], [3640, 852], [3760, 838], [3900, 846], [4020, 850], [4092, 832], [4142, 800], CL[0], CL[1]], 14).slice(14, 9 * 14 + 1)); idx.hd1 = b + 2 * 14; idx.cl0 = b + 6 * 14; idx.clA = last(); }
    put(crSample([[4142, 800], ...CL, [4380, 880]], 10).slice(10, -10)); idx.clB = last();
    // the heart ("how to love it all"): one loop that begins and ends at its point, drawn by hand, a little uneven
    const hz = makeNoise(5), HC = [4770, 872], HT = [];
    for (let k = 0; k <= 96; k++) { const t = Math.PI + TAU * k / 96, x = 16 * Math.sin(t) ** 3, y = 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t), e = Math.sin(Math.PI * k / 96), w = 3.4 * e * hz(k * 0.09, 3.1); HT.push([HC[0] + x * 9.1 * (x < 0 ? 0.96 : 1.03) + w, HC[1] - (y + 17) * 9.1 * (x < 0 ? 1 : 0.985) + 0.6 * w]); }
    { const b = last(); put(crSample([CL[CL.length - 2], CL[CL.length - 1], [4380, 880], [4500, 885], [4640, 887], [4722, 884], HC, HT[3]], 14).slice(14, 6 * 14 + 1)); idx.hs0 = b + 2 * 14; idx.hsA = last(); }
    put(HT.slice(1)); idx.hsB = last(); HBI = [idx.hsA, idx.hsB]; HC0 = HC;
    // the wave ("more powerful"): along the floor of its hollow, up the face and over into the lip that hangs above the heart,
    // four hooked claws of foam, back over the crown and down its long back; one stroke, never crossing itself
    const WS = 1.15, wq = p => [5100 + p[0] * WS, 846 - p[1] * WS]; // the wave is laid out with its foot at 0,0 and up as positive
    const WF = [[0, 0], [130, 6], [245, 40], [330, 105], [385, 195], [410, 300], [402, 400], [368, 490], [310, 560], [230, 604], [140, 618], [60, 600], [-10, 560], [-60, 500], [-95, 440], [-130, 395], [-165, 360]].map(wq);
    const WT = [[-165, 360], [-232, 404], [-290, 462], [-330, 528]], WN = [[-170, 452], [-222, 500], [-268, 556], [-296, 600]]; // claw tips, and the notches between them
    const qb = (a, b, k, n = 9) => { const c = [(a[0] + b[0]) / 2 - (b[1] - a[1]) * k, (a[1] + b[1]) / 2 + (b[0] - a[0]) * k], o = []; for (let j = 1; j <= n; j++) { const t = j / n; o.push([(1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]]); } return o; };
    const WCl = []; for (let k = 0; k < 4; k++) { WCl.push(...qb(WT[k], WN[k], 0.2)); if (k < 3) WCl.push(...qb(WN[k], WT[k + 1], -0.25)); } // each claw bulges on top and hooks down at its tip
    const WO = [[-296, 600], [-226, 662], [-120, 712], [0, 740], [140, 746], [270, 722], [375, 672], [455, 598], [515, 505], [568, 400], [620, 292], [675, 190], [738, 104], [812, 40], [900, 4]].map(wq), TW4 = WT.map(wq);
    { const b = last(); put(crSample([HT[HT.length - 3], HC, [4860, 892], [4980, 876], WF[0], WF[1]], 14).slice(14, 4 * 14 + 1)); idx.hs1 = b + 2 * 14; idx.wv0 = last(); idx.wvA = last(); }
    put(crSample([[4980, 876], ...WF, wq(WN[0])], 10).slice(10, -10)); idx.wvT = last();
    put(WCl.map(wq)); idx.wvC = last();
    put(crSample([TW4[3], ...WO, [6300, 838]], 10).slice(10, -10)); idx.wvB = last();
    { const b = last(); put(crSample([WO[WO.length - 2], WO[WO.length - 1], [6300, 838], [6700, 830], [7400, 838], [8600, 834], [8700, 834]], 14).slice(14, -14)); idx.wv1 = b + 14; }
    LN = pts; SA = arcLen(pts);
    // when a form lets go, each of its points travels to the straight line between where the form began and ended
    SEC = new Array(pts.length).fill(null); QX = new Float64Array(pts.length); QY = new Float64Array(pts.length);
    for (const [a, b, t, d = 1.6] of [[idx.st0, idx.st1, 251.3], [idx.lf0, idx.lf1, 251.7], [idx.lf1, idx.hd1, 252.1], [idx.cl0, idx.clB, 252.5], [idx.wv0, idx.wv1, 252.8, 2.2], [idx.hs0, idx.hs1, 254.0, 1.5]]) for (let i = a + 1; i < b; i++) { const u = (SA[i] - SA[a]) / (SA[b] - SA[a]); SEC[i] = { t, d }; QX[i] = lerp(pts[a][0], pts[b][0], u); QY[i] = lerp(pts[a][1], pts[b][1], u); }
    const s = k => SA[idx[k]];
    tipS = pchip([[T0, s('cord')], [229.0, s('cord')], [230.2, s('stA')], [231.9, s('st1')], [234.3, s('lfB')], [236.1, s('lfT')], [236.7, s('hdA')], [238.5, s('hdB')], [238.95, s('clA')], [240.7, s('clB')], [240.9, s('hsA')], [242.3, s('hsB')], [244.4, s('wvA')], [247.3, s('wvT')], [247.9, s('wvC')], [248.95, s('wvB')], [250.6, SA[SA.length - 1]]], 0);
    // the camera: close on each form as it is drawn, then back until all of them are small on one line, and still creeping in
    camX = pchip([[T0, 960], [229.0, 960], [230.2, 1560], [231.3, 2230], [232.0, 2290], [233.1, 2340], [234.3, 2620], [236.1, 2880], [238.5, 3420], [240.7, 4160], [242.3, 4760], [244.4, 5130], [246.0, 5340], [247.4, 5400], [249.0, 5420], [250.7, CWX], [256, CWX + 70]], 0);
    camY = pchip([[T0, 540], [230.0, 540], [231.3, 575], [233.1, 578], [234.3, 712], [242.6, 712], [244.6, 650], [247.4, 430], [249.0, 430], [250.7, CWY], [256, CWY]], 0);
    camZ = pchip([[T0, 0], [229.8, 0], [231.3, Math.log(1.2)], [233.1, Math.log(1.26)], [234.3, Math.log(1.3)], [242.6, Math.log(1.3)], [245.0, Math.log(1.05)], [247.4, Math.log(0.84)], [249.0, Math.log(0.84)], [250.7, Math.log(ZW)], [256, Math.log(ZW * 1.07)]], 0);
    ZE = Math.exp(camZ(255.9)); XE = camX(255.9); YL0 = (YB - camY(255.9)) * ZE + 540;
    L.font = '500 64px JBMono'; cw = L.measureText('M').width || 38.4;
    // ---- what each form becomes once the line has closed it: a small engraving of its own ----
    const inPoly = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
    const polyPath = P => { const q = new Path2D(); P.forEach((v, i) => i ? q.lineTo(v[0], v[1]) : q.moveTo(v[0], v[1])); q.closePath(); return q; };
    const r5 = rng(51), us = Array.from({ length: 51 }, (_, k) => k / 50);
    const leafPath = polyPath([...us.map(u => lp(u, lw(u))), ...us.map(u => lp(1 - u, -0.92 * lw(1 - u)))]), leafUp = polyPath([...us.map(u => lp(u, lw(u))), ...us.map(u => lp(1 - u, 8 * Math.sin(Math.PI * (1 - u))))]);
    const handPoly = pts.slice(idx.hdA, idx.hdB + 1), handPath = polyPath(handPoly), inH = (x, y) => inPoly(handPoly, x - 4, y) && inPoly(handPoly, x + 4, y) && inPoly(handPoly, x, y - 4) && inPoly(handPoly, x, y + 4), hdots = [];
    for (let i = 0; i < 5200; i++) { const x = lerp(3280, 3540, r5()), y = lerp(520, 900, r5()), sh = smooth(-70, 80, (x - 3385) * 0.9 + (y - 700) * 0.35), k = r5(); if (k > 0.2 + 0.8 * sh || !inH(x, y)) continue; hdots.push([x, y, 0.75 + 0.8 * r5()]); }
    hdots.sort((a, b) => b[1] - a[1]); // the stipple rises from the wrist
    // the machine's own drawing ("let the machine do the math"): the three Lorenz equations, stepped exactly as the loop on screen steps
    // them (dx, dy, dz, then x += dx * dt ...) and seen a little from the side: across is 0.8 x + 0.6 y (a 3-4-5 turn), up is z.
    // A thinner line leaves the gold line, joins the path where it climbs the outer side of the left wing, and from there on it only
    // follows the equations. The path never repeats and has no last step; the gold line walks on along the ground without it.
    const LCX = 2350, LCY = 525, LK = 11, LDT = 0.005, LRAW = 126000, LEN = 11000, SIL = '#C3CAD0', LX = new Float32Array(LRAW), LY = new Float32Array(LRAW), LD = new Float32Array(LRAW);
    { let v = [-7.2, -11.4, 17.5]; for (let i = 0; i < LRAW; i++) { const d0 = 10 * (v[1] - v[0]), d1 = v[0] * (28 - v[2]) - v[1], d2 = v[0] * v[1] - 8 / 3 * v[2]; v = [v[0] + d0 * LDT, v[1] + d1 * LDT, v[2] + d2 * LDT]; LX[i] = LCX + (v[0] * 0.8 + v[1] * 0.6) * LK; LY[i] = LCY - (v[2] - 25.1) * LK; LD[i] = -v[0] * 0.6 + v[1] * 0.8; } }
    let li0 = 63400; for (let i = 63400; i < LRAW - 62000; i++) { const vx = LX[i + 1] - LX[i - 1], vy = LY[i + 1] - LY[i - 1]; if (vy < 0 && Math.abs(vx) < 0.2 * -vy && LX[i] < LCX - 248 && LY[i] > LCY - 68 && LY[i] < LCY + 79) { li0 = i; break; } }
    const la = [LX[li0], LY[li0]], ld = Math.atan2(LY[li0 + 6] - LY[li0], LX[li0 + 6] - LX[li0]), lwd = d => 0.75 + 1.3 * clamp((d + 22) / 44); let lg = idx.cord; while (pts[lg][0] < la[0] - 46) lg++;
    const lead = crSample([pts[lg - 8], pts[lg], [pts[lg][0] + 26, pts[lg][1] - 70], [la[0] - Math.cos(ld) * 96, la[1] - Math.sin(ld) * 96], la, [LX[li0 + 6], LY[li0 + 6]]], 26).slice(26, 4 * 26 + 1);
    let tL = 229.6; { let a = 229.0, b = 230.2; for (let k = 0; k < 40; k++) { const m = (a + b) / 2; if (tipS(m) < SA[lg]) a = m; else b = m; } tL = b; } // when the gold line passes the place where the other line leaves it
    // how many steps the machine has taken: it begins slowly enough to be watched, and is soon far faster than a hand
    const nAt = tau => { if (tau <= 0) return 0; const a = 0.4, b = 2.4, x = clamp((tau - a) / (b - a)); return 230 * tau + 2600 * ((b - a) * (x * x * x - x * x * x * x / 2) + Math.max(0, tau - b)); };
    const ltk = []; for (let u = -25; u <= 25; u += 5) { const x = LCX + u * LK; let j = idx.cord; while (pts[j][0] < x) j++; ltk.push([x, pts[j][1], SA[j], u]); } // the gold line is the axis across: its ticks stand on it
    AN.toaster8.lz = { li0, tL, la, lead, LX, LY }; // (for looking at it while it is being made)
    // the heart: stippled like her skin, shaded on one side, filling from its point upward
    const heartPoly = pts.slice(idx.hsA, idx.hsB + 1), heartPath = polyPath(heartPoly), inHt = (x, y) => inPoly(heartPoly, x - 4, y) && inPoly(heartPoly, x + 4, y) && inPoly(heartPoly, x, y - 4) && inPoly(heartPoly, x, y + 4), htd = [];
    for (let i = 0; i < 5200; i++) { const x = lerp(4610, 4932, r5()), y = lerp(590, 880, r5()), sh = smooth(-110, 120, (x - 4770) * 0.8 + (y - 720) * 0.55), k = r5(); if (k > 0.05 + 0.5 * sh * (1 - 0.55 * sh) * 1.9 || !inHt(x, y)) continue; htd.push([x, y, 0.6 + 0.55 * r5()]); }
    htd.sort((a, b) => b[1] - a[1]);
    // the wave: bands of water that follow its sweep from the foot to the lip and keep moving, foam on the claws, spray thrown off them
    const NW = 90, wIn = resample(pts.slice(idx.wvA, idx.wvT + 1), NW), wOut = resample(pts.slice(idx.wvC, idx.wvB + 1).reverse(), NW), wavePoly = pts.slice(idx.wvA, idx.wvB + 1), wavePath = polyPath(wavePoly), clawPoly = pts.slice(idx.wvT - 34, idx.wvC + 16), clawPath = polyPath(clawPoly);
    const spray = []; for (let i = 0; i < 400; i++) { const an = Math.PI * (0.6 + 0.56 * r5()), d = 40 + 340 * r5() * r5(); spray.push({ o: TW4[i % 4], dx: Math.cos(an) * d, dy: Math.sin(an) * d * 0.8, r: 0.8 + 1.7 * r5() * r5(), ph: r5(), T: 1.25 + 0.7 * r5() }); }
    const FA = clawPoly[0].map((v, c) => (v + clawPoly[clawPoly.length - 1][c]) / 2), FB = TW4[1].map((v, c) => (v + TW4[2][c]) / 2), FL = Math.hypot(FA[0] - FB[0], FA[1] - FB[1]), FD = [(FA[0] - FB[0]) / FL, (FA[1] - FB[1]) / FL]; // from where the foam begins, to the claw tips
    const foam = []; for (let i = 0; i < 9000; i++) { const x = lerp(4700, 5100, r5()), y = lerp(20, 440, r5()); if (!inPoly(clawPoly, x, y) || r5() > 0.05 + 0.95 * smooth(0.15, 0.85, ((FA[0] - x) * FD[0] + (FA[1] - y) * FD[1]) / FL)) continue; foam.push([x, y, 0.7 + 1.2 * r5()]); }
    FORMS = [
      { t0: 229.5, t1: 251.3, draw: (L, Wc, g, a, ts) => { // the machine does the math: exact, cold, thin, and it never stops
          const st = tipS(ts), z = Math.exp(camZ(ts)), aM = a * (1 - smooth(234.4, 235.4, ts)), M = (x1, y1, x2, y2, w = 0.9) => { L.lineWidth = w; L.beginPath(); L.moveTo(x1, y1); L.lineTo(x2, y2); L.stroke(); };
          const tl = ts - tL, tau = tl - 0.35, nf = nAt(tau), n = Math.floor(nf), shr = ss((ts - 250.6) / 0.8), wz = Math.max(1, Math.pow(1 / z, 0.7));
          if (aM > 0.004) {
            // what it was given: three short equations. And the loop that has no last step, typed as she says "let it write the code"
            L.textAlign = 'left'; L.textBaseline = 'alphabetic'; L.fillStyle = '#E9E2CF';
            EQ.forEach((t, i) => { const e = smooth(229.6 + 0.28 * i, 229.95 + 0.28 * i, ts); if (e <= 0) return; L.globalAlpha = aM * e; let x = 1660 + 14 * (1 - e); for (const run of t.split(/(\d+)/)) { if (!run) continue; const dg = /\d/.test(run); L.font = dg ? '400 26px JBMono' : 'italic 400 34px Cormorant'; L.fillText(run, x, 338 + i * 50); x += L.measureText(run).width + (dg ? 1 : 0); } }); // the numerals in the code's own face, so 10 can not be read as letters
            const nc = Math.floor(clamp((ts - 230.7) * 105, 0, 1e4)); L.font = '400 17px JBMono'; L.fillStyle = SIL; L.letterSpacing = '0.5px'; L.globalAlpha = aM; let left = nc, cur = [1660, 548];
            for (let i = 0; i < CODE.length && left > 0; i++) { const t = CODE[i].slice(0, left); L.fillText(t, 1660, 548 + i * 26); cur = [1660 + L.measureText(t).width + 3, 548 + i * 26]; left -= CODE[i].length; }
            if (ts > 230.45 && (nc === 0 ? ((ts - 230.45) % 0.5) < 0.3 : nc < NCODE || ((ts - 230.7) % 0.7) < 0.4)) L.fillRect(cur[0], cur[1] - 14, 9, 17);
            if (tau > 0) { L.font = '400 14px JBMono'; L.letterSpacing = '1.5px'; L.globalAlpha = aM * smooth(0, 0.3, tau); L.fillText('STEP ' + n.toLocaleString('en-US'), 1660, 800); L.globalAlpha = aM * smooth(232.4, 232.9, ts); L.fillText('NO LAST STEP', 1660, 822); }
            // the measuring marks: the gold line itself is the axis across, z stands at the right, and the two centres the path circles
            const am = aM * smooth(230.2, 231.0, ts), XR = LCX + 26.5 * LK + 16, zu = 45 * smooth(230.3, 231.3, ts); L.strokeStyle = SIL; L.fillStyle = SIL; L.font = '400 13px JBMono'; L.letterSpacing = '1.5px'; L.textBaseline = 'middle';
            for (const [x, y, sa, u] of ltk) { const e = smooth(20, 90, st - sa); if (e <= 0) continue; L.globalAlpha = am * e; M(x, y - 8, x, y - 8 - (u % 10 ? 6 : 11), 0.8); if (u % 20 === 0) { L.textAlign = 'center'; L.fillText(String(u).replace('-', '−'), x, y + 25); } }
            { const e = smooth(20, 90, st - ltk[8][2]); if (e > 0) { L.globalAlpha = am * e; L.textAlign = 'center'; L.fillText('0.8 x + 0.6 y', LCX + 10 * LK, ltk[8][1] + 25); } }
            L.globalAlpha = am; if (zu > 0) { M(XR, LCY + 25.1 * LK, XR, LCY - (zu - 25.1) * LK); L.textAlign = 'left'; for (let zz = 0; zz <= zu; zz += 5) { const y = LCY - (zz - 25.1) * LK; M(XR, y, XR + (zz % 10 ? 6 : 11), y, 0.8); if (zz % 20 === 0) L.fillText(String(zz), XR + 18, y); } }
            L.globalAlpha = am * smooth(231.2, 231.6, ts); L.textAlign = 'left'; L.fillText('z', XR - 4, LCY - 19.9 * LK - 16);
            L.globalAlpha = am; for (const sg of [-1, 1]) { const x = LCX + sg * Math.sqrt(72) * 1.4 * LK, y = LCY - 1.9 * LK; M(x - 6, y, x + 6, y, 1); M(x, y - 6, x, y + 6, 1); }
            L.letterSpacing = '0px'; L.textAlign = 'start'; L.textBaseline = 'alphabetic';
          }
          // the thinner line leaves the gold line and joins the path (it dims once the path is running, so there is no end to see)
          if (tl > 0) { const [lp2] = drawOn(lead, tl / 0.35), m = lp2.length, fd = (1 - 0.55 * smooth(1.2, 3.2, tl)) * (1 - shr), w1 = lwd(LD[li0]);
            for (let j = 0; j < m - 1; j += 6) { const u = smooth(0.3, 1, (j + 3) / (lead.length - 1)); ribbon(L, lp2.slice(j, j + 8).map(q => [q[0], q[1], lerp(3.4, w1, u) * wz]), mix(PRIMARY, '#84714E', u), a * fd); }
            if (tl < 0.35 && m) lzTip = [lp2[m - 1][0], lp2[m - 1][1], 0.8 * a]; }
          // the path itself: the newest of it brightest, the nearer side of it heavier, the oldest of it let go as it goes on
          if (tau > 0) { const len = LEN * (1 - shr), first = Math.max(0, Math.ceil((nf - len) / 20) * 20);
            for (let i = first; i < n; i += 20) { const e = Math.min(i + 21, n), seg = []; for (let j = i; j <= e; j++) seg.push([LX[li0 + j], LY[li0 + j], 0]);
              if (e === n) { const q = li0 + n, f2 = nf - n; seg.push([lerp(LX[q], LX[q + 1], f2), lerp(LY[q], LY[q + 1], f2), 0]); }
              const near = clamp((LD[li0 + ((i + e) >> 1)] + 22) / 44), age = Math.max(0, nf - i - 10), hot = Math.exp(-age / 170), old = len > 1 ? smooth(len, len * 0.72, age) : 0, w = lwd(LD[li0 + ((i + e) >> 1)]) * (1 + 0.5 * hot) * wz, base = mix('#8E7A56', WIRE, 0.25 + 0.75 * near); for (const p of seg) p[2] = w;
              ribbon(L, seg, hot > 0.03 ? mix(base, '#FFF1D2', 0.85 * hot) : base, a * old * lerp(0.42 + 0.5 * near, 1, hot)); }
            const q = li0 + n, f2 = nf - n; lzTip = [lerp(LX[q], LX[q + 1], f2), lerp(LY[q], LY[q + 1], f2), (0.75 - 0.4 * smooth(1.2, 2.6, tau)) * a * (1 - shr) * smooth(0.5, 1, z)]; }
          Wc.globalAlpha = a * smooth(230.4, 232.2, ts) * (1 - shr); const bg = Wc.createRadialGradient(LCX, LCY, 0, LCX, LCY, 400); bg.addColorStop(0, 'rgba(96,128,186,0.2)'); bg.addColorStop(0.6, 'rgba(96,128,186,0.08)'); bg.addColorStop(1, 'rgba(96,128,186,0)'); Wc.fillStyle = bg; Wc.fillRect(LCX - 400, LCY - 400, 800, 800); } },
      { t0: 236.1, t1: 251.7, draw: (L, Wc, g, a) => { // the leaf: veins, one half in shade, and green coming into it
          L.globalAlpha = a; L.strokeStyle = '#9FE3B8'; L.lineWidth = 1.3; L.save(); L.clip(leafPath); L.beginPath();
          for (let k = 1; k <= 8 && k <= 8.6 * g; k++) { const u = k / 9.6, m = lp(u, 8 * Math.sin(Math.PI * u)); for (const sg of [1, -0.92]) { const c = lp(u + 0.07, sg * 0.5 * lw(u + 0.07)), e = lp(u + 0.17, sg * 1.15 * lw(Math.min(1, u + 0.17))); L.moveTo(m[0], m[1]); L.quadraticCurveTo(c[0], c[1], e[0], e[1]); } } L.stroke(); L.restore();
          L.save(); L.clip(leafUp); L.globalAlpha = 0.85 * a * g; L.lineWidth = 0.8; L.beginPath(); for (let q = -340; q < 340; q += 5.5) { L.moveTo(B[0] + q, B[1] + 40); L.lineTo(B[0] + q + 340, B[1] - 300); } L.stroke(); L.restore();
          Wc.globalAlpha = a * g; Wc.fillStyle = 'rgba(34,168,112,0.36)'; Wc.fill(leafPath); } },
      { t0: 238.5, t1: 252.1, draw: (L, Wc, g, a) => { // the hand: stippled like her skin, and warm
          L.globalAlpha = a; L.fillStyle = '#F0C79A'; const n = Math.round(hdots.length * g); for (let i = 0; i < n; i++) { const d = hdots[i]; L.beginPath(); L.arc(d[0], d[1], d[2], 0, TAU); L.fill(); }
          Wc.globalAlpha = a * g; Wc.fillStyle = 'rgba(226,128,72,0.27)'; Wc.fill(handPath); } },
      { t0: 240.7, t1: 252.5, draw: (L, Wc, g, a) => { // the musical curve: a stave behind it
          const sg = L.createLinearGradient(4030, 0, 4380, 0); sg.addColorStop(0, 'rgba(201,180,138,0)'); sg.addColorStop(0.3, 'rgba(201,180,138,1)'); sg.addColorStop(0.56, 'rgba(201,180,138,1)'); sg.addColorStop(1, 'rgba(201,180,138,0)'); // the stave fades at both ends
          L.globalAlpha = 0.8 * a; L.strokeStyle = sg; L.lineWidth = 1.1; L.beginPath(); for (let k = 0; k < 5; k++) { const y = 885 - (80 + 60 * k) * 0.95; L.moveTo(4030, y); L.lineTo(4030 + 350 * g, y); } L.stroke();
          Wc.globalAlpha = a * g; const gr = Wc.createRadialGradient(4190, 700, 0, 4190, 700, 230); gr.addColorStop(0, 'rgba(132,108,232,0.34)'); gr.addColorStop(1, 'rgba(132,108,232,0)'); Wc.fillStyle = gr; Wc.fillRect(3940, 450, 500, 500); } },
      { t0: 247.3, t1: 252.8, draw: (L, Wc, g, a, ts) => { // the wave: foam on the claws, then water pours down it behind the line, in bands that never stop moving
          const st = tipS(ts), gf = smooth(247.8, 248.4, ts); let R = null;
          if (st >= SA[idx.wvB]) R = wavePath; else if (st > SA[idx.wvC]) { // only the part the line has already closed
            const iT = (NW - 1) * (1 - (st - SA[idx.wvC]) / (SA[idx.wvB] - SA[idx.wvC])), i0 = Math.min(NW - 1, Math.ceil(iT)), fr = i0 - iT, cut = Q => i0 > 0 ? [lerp(Q[i0][0], Q[i0 - 1][0], fr), lerp(Q[i0][1], Q[i0 - 1][1], fr)] : Q[0];
            R = new Path2D(); const c0 = cut(wIn), c1 = cut(wOut); R.moveTo(c0[0], c0[1]); for (let i = i0; i < NW; i++) R.lineTo(wIn[i][0], wIn[i][1]); for (let j = idx.wvT; j <= idx.wvC; j++) R.lineTo(pts[j][0], pts[j][1]); for (let i = NW - 1; i >= i0; i--) R.lineTo(wOut[i][0], wOut[i][1]); R.lineTo(c1[0], c1[1]); R.closePath(); }
          if (R) { L.save(); L.clip(R);
            for (let k = 1; k <= 15; k++) { const w = k / 16, hv = k % 3 === 1, bd = [];
              for (let i = 0; i < NW; i++) { const e = Math.sin(Math.PI * i / (NW - 1)), ph = i * 0.42 + k * 1.3 - 2.6 * ts; bd.push([lerp(wIn[i][0], wOut[i][0], w) + 6 * e * Math.sin(ph), lerp(wIn[i][1], wOut[i][1], w) + 3 * e * Math.cos(ph * 0.7), (hv ? 3.1 : 1.6) * (0.3 + 0.7 * Math.pow(e, 0.7)) * (1 + 0.25 * Math.sin(ph * 0.5 + k))]); }
              ribbon(L, bd, '#A9CCF0', (hv ? 0.95 : 0.75) * a); }
            if (gf > 0) { L.fillStyle = '#F4EEDC'; L.globalAlpha = a * gf; for (let i = 0, n = Math.round(foam.length * gf); i < n; i++) { const d = foam[i]; L.beginPath(); L.arc(d[0], d[1], d[2], 0, TAU); L.fill(); } }
            const fd = L.createLinearGradient(0, 768, 0, 846); fd.addColorStop(0, 'rgba(0,0,0,0)'); fd.addColorStop(1, 'rgba(0,0,0,1)'); L.globalAlpha = 1; L.globalCompositeOperation = 'destination-out'; L.fillStyle = fd; L.fillRect(5000, 760, 1300, 100); L.globalCompositeOperation = 'source-over'; // its foot melts into the ground
            L.restore();
            Wc.save(); Wc.clip(R); Wc.globalAlpha = a; const wg = Wc.createLinearGradient(0, 846, 0, -12); wg.addColorStop(0, 'rgba(10,40,124,0)'); wg.addColorStop(0.09, 'rgba(10,40,124,0.5)'); wg.addColorStop(0.55, 'rgba(20,74,178,0.46)'); wg.addColorStop(1, 'rgba(62,138,218,0.44)'); Wc.fillStyle = wg; Wc.fillRect(4600, -40, 1700, 900);
            if (gf > 0) { Wc.globalAlpha = a * gf; const fg = Wc.createLinearGradient(FA[0], FA[1], FB[0], FB[1]); fg.addColorStop(0, 'rgba(236,240,232,0)'); fg.addColorStop(0.5, 'rgba(236,240,232,0.3)'); fg.addColorStop(1, 'rgba(240,243,236,0.62)'); Wc.fillStyle = fg; Wc.fill(clawPath); }
            Wc.restore(); }
          if (gf > 0) { L.fillStyle = '#F4EEDC';
            for (const d of spray) { const p = ((((ts - 247.6) / d.T + d.ph) % 1) + 1) % 1, e = 1 - (1 - p) ** 2, x = d.o[0] + d.dx * e, y = d.o[1] + d.dy * e + 110 * p * p, al = a * gf * Math.pow(Math.sin(Math.PI * p), 0.8) * 0.9 * (x > 4560 && x < 4980 ? 1 - smooth(480, 548, y) : 1); if (al < 0.012) continue; L.globalAlpha = al; L.beginPath(); L.arc(x, y, d.r * (1 - 0.4 * p), 0, TAU); L.fill(); } } } }, // spray never reaches the heart
      { t0: 242.2, t1: 254.0, draw: (L, Wc, g, a, ts) => { // the heart: engraved shade on one side, the colour of flesh, and it beats with the song
          const bp = hbeat(ts), sc = 1 + 0.03 * bp * hbAmp(ts); for (const c of [L, Wc]) { c.translate(HC[0], HC[1]); c.scale(sc, sc); c.translate(-HC[0], -HC[1]); }
          L.save(); L.clip(heartPath); L.globalAlpha = 0.85 * a * g; L.lineWidth = 0.95; const hg = L.createLinearGradient(4700, 650, 4872, 822); hg.addColorStop(0, 'rgba(255,184,168,0)'); hg.addColorStop(0.4, 'rgba(255,184,168,0.2)'); hg.addColorStop(1, 'rgba(255,184,168,1)'); L.strokeStyle = hg; L.beginPath(); for (let q = -430; q < 430; q += 6.5) { L.moveTo(4770 + q - 210, 720 + 210); L.lineTo(4770 + q + 210, 720 - 210); } L.stroke(); L.restore();
          L.globalAlpha = 0.8 * a; L.fillStyle = '#FFC8B4'; const n = Math.round(htd.length * g); for (let i = 0; i < n; i++) { const d = htd[i]; L.beginPath(); L.arc(d[0], d[1], d[2], 0, TAU); L.fill(); }
          Wc.globalAlpha = a * g; const gr = Wc.createRadialGradient(4724, 668, 0, 4770, 716, 240); gr.addColorStop(0, `rgba(246,78,98,${0.5 + 0.3 * bp})`); gr.addColorStop(0.5, `rgba(232,50,84,${0.44 + 0.18 * bp})`); gr.addColorStop(1, `rgba(150,22,70,${0.4 + 0.1 * bp})`); Wc.fillStyle = gr; Wc.fill(heartPath);
          const go = Wc.createRadialGradient(4770, 716, 60, 4770, 716, 300); go.addColorStop(0, `rgba(236,70,92,${0.1 + 0.12 * bp})`); go.addColorStop(1, 'rgba(236,70,92,0)'); Wc.fillStyle = go; Wc.fillRect(4420, 400, 700, 640); } },
    ];
  };

  // "and somehow more powerful": the peak of the film. The great wave (f_power4.js) is drawn once; here it is given life: light runs up
  // through it and over its lip, the water glints, spray flies off the lip, and every beat of the song sends a swell up through it.
  const peakInit = () => { if (peak) return; const pic = power4(), R = pic.river, r = rng(88), fl = [], gl = [], sp = [];
    for (let j = 0; j < 30; j++) fl.push({ k: (j + 0.5) * R.K / 30, ph: r(), v: 0.2 + 0.12 * r(), w: 1.4 + 1.8 * r() });
    for (let i = 0; i < 150; i++) gl.push({ p: R.pt(r() * R.K, 0.12 + 0.88 * r()), om: 1.6 + 3 * r(), ph: TAU * r(), rad: 2 + 4 * r() * r() });
    for (let i = 0; i < 180; i++) { const an = lerp(0.9, 2.7, r()), d = 60 + 380 * r() * r(); sp.push({ o: R.pt(r() * R.K, 1), dx: Math.cos(an) * d, dy: Math.sin(an) * d * 0.7, rad: 1 + 2.4 * r() * r(), ph: r(), T: 1.5 + 0.9 * r(), col: ['255,246,224', '255,246,224', '150,226,232', '140,170,255'][(r() * 4) | 0] }); }
    peak = { pic, R, fl, gl, sp, mk: mk(), vw: mk() }; };
  const peakView = ts => {
    peakInit(); const { pic, R, fl, gl, sp } = peak, [vc, v] = peak.vw, [mc, m] = peak.mk, u = clamp((ts - TW0) / (TW1 - TW0)), lid = ss((ts - TS0) / (TS1 - TS0));
    let sd = -1; for (const t0 of SG) if (ts >= t0) sd = ts - t0; // seconds since the last surge of the music began
    const sg = sd < 0 ? 0 : Math.min(1, sd / 0.12) * Math.exp(-sd / 1.1), calm = smooth(265.9, 266.2, ts) * (1 - smooth(266.85, 267.15, ts)), lit = (1 + 0.9 * sg) * (1 - 0.45 * calm);
    const zk = smooth(263.1, 270.5, ts), zp = 1 + 0.07 * smooth(TW0, 265.3, ts) + 0.14 * smooth(263.1, 271.0, ts) + 0.012 * SG.reduce((a, t0) => a + smooth(0, 0.6, ts - t0), 0), ZC = [lerp(1180, 1150, zk), lerp(700, 840, zk)], T = c => c.setTransform(S * zp, 0, 0, S * zp, S * ZC[0] * (1 - zp), S * ZC[1] * (1 - zp)); // it never stops coming closer, and ends on the two of them
    v.setTransform(1, 0, 0, 1, 0, 0); v.globalCompositeOperation = 'source-over'; v.globalAlpha = 1; v.filter = 'none'; v.clearRect(0, 0, W, H); T(v); v.imageSmoothingQuality = 'high'; v.drawImage(pic, 0, 0, DW, DH);
    v.globalCompositeOperation = 'lighter';
    for (const d of fl) for (let q = 0; q < 3; q++) { const tc = (((ts * d.v + d.ph + q / 3) % 1) + 1) % 1, al = Math.min(1, 0.5 * Math.pow(Math.sin(Math.PI * tc), 1.5) * lit); if (al < 0.02) continue; const seg = []; for (let j = 0; j <= 8; j++) { const t = tc - 0.035 + 0.07 * j / 8; if (t < 0 || t > 1) continue; const p = R.pt(d.k, t); seg.push([p[0], p[1], d.w * Math.sin(Math.PI * j / 8) + 0.3]); } if (seg.length > 2) ribbon(v, seg, '#FFF3D8', al); }
    if (sd >= 0 && sd < 1) { const fa = 0.95 * Math.pow(Math.sin(Math.PI * sd), 0.5); // a surge: light runs up through the whole wave at once, from its foot over its lip
      for (const d of fl) { const t0 = sd * 1.1 + (d.ph - 0.5) * 0.1, seg = []; for (let j = 0; j <= 10; j++) { const t = t0 - 0.09 + 0.11 * j / 10; if (t < 0 || t > 1) continue; const p = R.pt(d.k, t); seg.push([p[0], p[1], 1.9 * d.w * Math.sin(Math.PI * j / 10) + 0.3]); } if (seg.length > 2) ribbon(v, seg, '#FFF8E6', fa); } }
    for (const d of gl) { const e = Math.pow(Math.max(0, Math.sin(ts * d.om + d.ph)), 8 / (1 + 1.2 * sg)); if (e < 0.03) continue; const g2 = v.createRadialGradient(d.p[0], d.p[1], 0, d.p[0], d.p[1], d.rad * 4); g2.addColorStop(0, `rgba(255,246,224,${Math.min(1, 0.8 * e * (1 + 1.5 * sg))})`); g2.addColorStop(1, 'rgba(255,246,224,0)'); v.fillStyle = g2; v.fillRect(d.p[0] - d.rad * 4, d.p[1] - d.rad * 4, d.rad * 8, d.rad * 8); }
    for (const d of sp) { const p = ((((ts - TW0) / d.T + d.ph) % 1) + 1) % 1, e = 1 - (1 - p) ** 2, x = d.o[0] + d.dx * e, y = d.o[1] + d.dy * e + 150 * p * p, al = 0.85 * (1 - 0.5 * calm) * Math.pow(Math.sin(Math.PI * p), 0.8) * smooth(150, 250, Math.min(Math.hypot(x - 1304, y - 820), Math.hypot(x - 996, y - 830))); if (al < 0.02) continue; v.fillStyle = `rgba(${d.col},${al})`; v.beginPath(); v.arc(x, y, d.rad * (1 - 0.4 * p), 0, TAU); v.fill(); } // the spray never falls on the two of them
    if (sd >= 0 && sd < 2.6) for (const d of sp) { const p = sd / (d.T * 1.05); if (p >= 1) continue; const e = 1 - (1 - p) ** 2, x = d.o[0] + 1.4 * d.dx * e, y = d.o[1] + 1.4 * d.dy * e + 170 * p * p, al = 0.95 * Math.pow(Math.sin(Math.PI * p), 0.6) * smooth(150, 250, Math.min(Math.hypot(x - 1304, y - 820), Math.hypot(x - 996, y - 830))); if (al < 0.02) continue; v.fillStyle = `rgba(${d.col},${al})`; v.beginPath(); v.arc(x, y, 1.25 * d.rad * (1 - 0.4 * p), 0, TAU); v.fill(); } // and a burst of spray leaves the lip together (never onto the two of them)
    { const bi = beatAt(ts); for (let q = 0; q < 2 && bi - q >= 0; q++) { const dt = ts - BEATS[bi - q]; if (dt > 1.5) continue; const p = R.pt(R.K * 0.5, clamp(0.1 + dt / 1.3)), al = 0.2 * (1 + 0.8 * sg) * Math.exp(-dt / 0.7) * Math.min(1, dt / 0.08), g2 = v.createRadialGradient(p[0], p[1], 0, p[0], p[1], 420); g2.addColorStop(0, `rgba(255,236,200,${al})`); g2.addColorStop(1, 'rgba(255,236,200,0)'); v.fillStyle = g2; v.fillRect(p[0] - 420, p[1] - 420, 840, 840); } }
    if (u < 1) { // it rears up from its foot to its lip, and behind the front it spreads to everything in the picture; it subsides the same way back
      const tf = 1.08 * Math.pow(u, 0.85), path = new Path2D();
      for (let t = 0; t <= Math.min(1, tf); t += 0.005) { const a2 = R.pt(0, t), b2 = R.pt(R.K, t), wl = Math.hypot(b2[0] - a2[0], b2[1] - a2[1]) / (2 * R.K), rad = 14 + wl * 1.3 + 420 * smooth(0, 0.6, tf - t); for (let k = 0; k <= R.K; k += 0.5) { const p = R.pt(k, t); path.moveTo(p[0] + rad, p[1]); path.arc(p[0], p[1], rad, 0, TAU); } }
      { const rc = 700 * smooth(0, 0.55, u); if (rc > 1) { path.moveTo(1150 + rc, 880); path.arc(1150, 880, rc, 0, TAU); } } // the two of them are there first, from the look between them outward, and the wave rises round them
      m.setTransform(1, 0, 0, 1, 0, 0); m.globalCompositeOperation = 'source-over'; m.globalAlpha = 1; m.filter = 'none'; m.clearRect(0, 0, W, H); m.filter = `blur(${34 * S}px)`; m.fillStyle = '#000'; T(m); m.fill(path);
      const all = smooth(0.8, 1, u); if (all > 0) { m.globalAlpha = all; m.fillRect(-DW, -DH, 3 * DW, 3 * DH); m.globalAlpha = 1; } m.filter = 'none';
      v.setTransform(1, 0, 0, 1, 0, 0); v.globalCompositeOperation = 'destination-in'; v.drawImage(mc, 0, 0); }
    if (lid > 0) { // it lets go: the picture closes from above and below onto the line it rose from
      const hh = lerp(760, 0, lid); m.setTransform(1, 0, 0, 1, 0, 0); m.globalCompositeOperation = 'source-over'; m.globalAlpha = 1; m.filter = 'none'; m.clearRect(0, 0, W, H); m.setTransform(S, 0, 0, S, 0, 0); m.filter = `blur(${30 * S}px)`; m.globalAlpha = 1 - smooth(0.86, 1, lid); m.fillStyle = '#000'; m.fillRect(-200, YQ - hh, DW + 400, 2 * hh); m.filter = 'none'; m.globalAlpha = 1;
      v.setTransform(1, 0, 0, 1, 0, 0); v.globalCompositeOperation = 'destination-in'; v.drawImage(mc, 0, 0); }
    v.globalCompositeOperation = 'source-over'; return vc;
  };
  // the Claude app's screen, close: only its chat box and the space above it are in frame. Before anything is typed the box says
  // "Chat with Claude"; the words are set at frame time in the app's own face; once sent, they rise into the conversation and the mark waits.
  const appDraw = (out, L, ts, a, nch, car) => {
    if (!APP) { const o = { greeting: '', caret: false, q: AQ * S }; APP = [appScreen4(o), appScreen4({ ...o, typed: ' ' })]; }
    const sent = ts >= TSEND, ws = 921 * AQ, hs = 2000 * AQ, scr = rr(AX, AY, ws, hs, 62 * AQ);
    out.save(); out.globalCompositeOperation = 'lighter'; out.filter = `blur(${46 * S}px)`; out.globalAlpha = 0.26 * a; out.drawImage(APP[0], AX, AY, ws, hs); out.restore(); // the screen is the one lamp in the room
    out.save(); out.clip(scr); out.globalAlpha = a; out.imageSmoothingQuality = 'high'; out.drawImage(APP[nch && !sent ? 1 : 0], AX, AY, ws, hs);
    if (car && car[1]) { out.fillStyle = '#B9791F'; out.fill(rr(car[0] - 3.2, YQ - 34, 6.4, 68, 3)); } // the app's own caret, under the gold
    out.translate(AX, AY); out.scale(AQ, AQ); out.textBaseline = 'middle'; out.textAlign = 'left'; out.font = `400 43px ${SANS}`;
    if (!sent) { if (nch) { out.fillStyle = '#1F1E1C'; out.fillText(MSG.slice(0, nch), 46, 1108); } }
    else { const tq = ts - TSEND, e = 1 - Math.pow(1 - clamp(tq / 0.42), 3), w = out.measureText(MSG).width, bx = 885 - w - 64, by = 800;
      out.fillStyle = '#FBFAF7'; out.fillRect(34, 1074, 780, 68); out.fill(rr(684, 1162, 210, 90, 44)); // the box is empty again, and it is the machine's turn
      out.font = `400 44px ${SANS}`; out.fillStyle = '#8B8981'; out.fillText('Reply to Claude', 46, 1108); out.fillStyle = '#141413'; out.beginPath(); out.arc(850, 1207, 37, 0, TAU); out.fill(); out.fillStyle = '#FFFFFF'; out.fill(rr(838, 1195, 24, 24, 5));
      out.font = `400 43px ${SANS}`; out.globalAlpha = a * smooth(0.02, 0.22, tq); out.fillStyle = '#E8E4D6'; out.fill(rr(bx, lerp(1060, by, e), w + 64, 96, 40)); out.fillStyle = '#1F1E1C'; out.fillText(MSG, lerp(46, bx + 32, e), lerp(1108, by + 49, e));
      const sa = smooth(0.6, 1.0, tq); if (sa > 0) { out.globalAlpha = a * sa; out.translate(76, 984); out.rotate(0.45 * tq); sparkMark(out, 0, 0, 30 * (1 + 0.1 * Math.sin(TAU * tq / 1.25))); } } // the mark turns and breathes: it is thinking. No response.
    out.restore();
    L.save(); L.globalAlpha = a; L.strokeStyle = WIRE; for (const [o, w] of [[5, 2], [17, 3.2]]) { L.lineWidth = w; L.beginPath(); L.roundRect(AX - o, AY - o, ws + 2 * o, hs + 2 * o, 62 * AQ + o * 1.2); L.stroke(); } L.restore(); // the phone it lies in: the gold line
  };

  const frame = async (f) => {
    const ts = T0 + f / FPS + SUBT;
    if (ts >= TBLK) { const [bc, bx] = mk(); bx.fillStyle = '#000'; bx.fillRect(0, 0, W, H); return bc; }
    const [lc, L] = mkD(), [wc, Wc] = mkD(), [gc, G] = mkD(), [oc, out] = mkD(), tips = [], appA = smooth(271.25, 272.35, ts); let hp = null, ha = 0.6, k0 = 0, sheen, uw = (x, y) => [x, y], car = null; lzTip = null;
    const e = smooth(229.4, 232.6, ts) * (1 - smooth(268.5, 270.3, ts)), rk = rake(ts, { amp: 1.5 * smooth(230, 233, ts) * (1 - smooth(269.5, 270.8, ts)) });
    const mC = smooth(256.2, 260.4, ts) * (1 - smooth(268.6, 270.2, ts)), hand = smooth(256.2, 259.5, ts) * (1 - smooth(268.9, 270.5, ts)); // the camera comes down beside the lone line, and its light with it
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(neutralPlate(), 0, 0); out.restore();
    const pool = (x, y, a, on = true) => { if (a <= 0.004) return; const lg = out.createRadialGradient(x, y, 0, x, y, 540); lg.addColorStop(0, `rgba(150,104,58,${(on ? 0.22 : 0.12) * a})`); lg.addColorStop(0.38, `rgba(120,80,46,${(on ? 0.09 : 0.05) * a})`); lg.addColorStop(1, 'rgba(90,60,40,0)'); out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = lg; out.fillRect(0, 0, DW, DH); out.restore(); };
    if (ts < 255.9) {
      const view = t => ({ z: Math.exp(camZ(t)), cx: camX(t), cy: camY(t) }), V = view(ts), z = V.z, cx = V.cx, cy = V.cy, X = p => [(p[0] - cx) * z + 960, (p[1] - cy) * z + 540];
      const wt = c => c.setTransform(S * z, 0, 0, S * z, S * (960 - cx * z), S * (540 - cy * z)); uw = (x, y) => [(x - 960) / z + cx, (y - 540) / z + cy]; k0 = 1 - smooth(229.2, 232.5, ts);
      const pt = 1 - smooth(229.4, 232.6, ts); if (pt > 0) { out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = pt; out.drawImage(PT, 0, 0); out.restore(); }
      const inToaster = cx - 960 / z < 1660;
      if (inToaster) {
        const tau = ts - TPOP, rise = tau < 0 ? -150 : riseF(tau), dy = 34 - rise;
        L.save(); wt(L); L.drawImage(LTc, 0, 0, DW, DH);
        if (rise > -148) { L.save(); L.beginPath(); L.rect(700, 0, 520, 421); L.clip(); L.translate(0, dy); L.globalCompositeOperation = 'destination-out'; L.fill(backSlice); L.save(); L.beginPath(); L.rect(700, -2000, 520, 2396 - dy); L.clip(); L.lineWidth = 22; L.lineJoin = 'round'; L.stroke(backSlice); L.restore(); L.globalCompositeOperation = 'source-over'; L.drawImage(LSc, 0, 0, DW, DH); L.restore(); }
        L.restore();
        const ga = tau < 0 ? 0.8 + 0.2 * Math.sin(ts * 5.2) : 0.8 * (1 - smooth(0, 0.5, tau));
        if (ga > 0.01) { Wc.save(); wt(Wc); Wc.fillStyle = `rgba(255,128,36,${ga})`; Wc.fill(slot1); Wc.fill(slot2); Wc.restore(); }
        if (tau > 0 && tau < 0.7) { const r = rng(9); for (let i = 0; i < 9; i++) { const vx = (r() - 0.5) * 260, vy = -(220 + 260 * r()), q = X([957 + (r() - 0.5) * 150 + vx * tau, 400 + vy * tau + 900 * tau * tau]), a = 1 - smooth(0.3, 0.7, tau); G.fillStyle = `rgba(250,206,140,${a})`; G.beginPath(); G.arc(q[0], q[1], 1.2 + 1.3 * r(), 0, TAU); G.fill(); } }
      }
      // the line: the cord, and everything it goes on to draw
      const st = tipS(ts), rg = ss((ts - 253.6) / 2.2), wl = lerp(3.2, 4.4, 1 - k0) / z, lp = []; let n = 0; while (n < LN.length - 1 && SA[n + 1] <= st) n++;
      const hsc = 1 + 0.03 * hbeat(ts) * hbAmp(ts);
      for (let i = 0; i <= n; i++) { let x = LN[i][0], y = LN[i][1]; if (hsc !== 1 && i >= HBI[0] && i <= HBI[1]) { x = HC0[0] + (x - HC0[0]) * hsc; y = HC0[1] + (y - HC0[1]) * hsc; } const sc = SEC[i]; if (sc && ts > sc.t) { const r = ss((ts - sc.t) / sc.d); x = lerp(x, QX[i], r); y = lerp(y, QY[i], r); } if (rg > 0) y = lerp(y, YB, rg); lp.push([x, y, wl]); }
      if (n < LN.length - 1) { const u = (st - SA[n]) / (SA[n + 1] - SA[n]); lp.push([lerp(LN[n][0], LN[n + 1][0], u), lerp(LN[n][1], LN[n + 1][1], u), wl]); }
      // the plate's own surface travels under the camera once it has left the toaster, lit most where the line is being cut
      const tp = X(lp[lp.length - 1]), drawing = ts > 229 && ts < 250.6, pc = drawing ? [clamp(tp[0], 300, 1620), clamp(tp[1], 250, 830)] : [960, 600];
      ground(out, V, 0.85 * (1 - pt), [pc[0], pc[1], 1250], view(ts - 0.5 / FPS)); pool(pc[0], pc[1], (1 - pt) * (drawing ? 1 : 0.6));
      rk.paint(out, 0.05);
      // what the closed forms have become
      // (they sink toward the line with their outlines, and are gone before the outline lets go)
      for (const F of FORMS) { const g = ss((ts - F.t0) / 1.4), a = (1 - smooth(F.t1 - 0.35, F.t1 + 0.2, ts)) * (1 - smooth(0.3, 0.72, rg)); if (g <= 0 || a <= 0.004) continue; L.save(); wt(L); L.lineCap = 'round'; Wc.save(); wt(Wc); if (rg > 0) for (const c of [L, Wc]) { c.translate(0, YB); c.scale(1, 1 - rg); c.translate(0, -YB); } F.draw(L, Wc, g, a, ts); L.restore(); Wc.restore(); }
      if (lzTip) { const q = X(lzTip); tips.push([q[0], q[1], lzTip[2]]); }
      const [l2c, L2] = mkD(); L2.save(); wt(L2); ribbon(L2, lp, PRIMARY); if (inToaster) { L2.globalCompositeOperation = 'destination-out'; cut4.forEach(s => L2.fill(s)); } L2.restore();
      L.save(); L.setTransform(1, 0, 0, 1, 0, 0); L.drawImage(l2c, 0, 0); L.restore();
      hp = []; for (let i = inToaster ? 30 : 0; i < lp.length; i += 3) { const q = X(lp[i]); if (q[0] > -120 && q[0] < 2040) hp.push(q); }
      if (drawing) tips.push([tp[0], tp[1], 0.9]);
      const sw = 0.45 * Math.exp(-(((ts - 227.2) / 0.9) ** 2)), xs = lerp(760, 1200, (ts - 226.2) / 2);
      sheen = (x, y) => { const [u, v] = uw(x, y); return lerp((0.62 + 0.7 * Math.exp(-(((x - pc[0]) / 800) ** 2 + ((y - pc[1]) / 520) ** 2))) * (1 + rk.f(x, y)), 0.1 + 1.25 * Math.exp(-(((u - 960) / 430) ** 2 + ((v - 470) / 380) ** 2)) + 0.3 * Math.exp(-(((u - 1560) / 400) ** 2 + ((v - 900) / 200) ** 2)) + 1.0 * Math.exp(-(((u - 305) / 170) ** 2 + ((v - 972) / 70) ** 2)) + sw * Math.exp(-(((u - xs) / 110) ** 2)), k0); };
    } else {
      // one golden line; every beat plucks it; a ripple; then it contracts into the cursor, and the words are typed beside it
      const gA = smooth(255.9, 258, ts) * (1 - smooth(269.9, 271.2, ts)), tg = ts - 255.9, Vg = t => ({ z: lerp(ZE, 1, ss((t - 255.9) / 4.5)), cx: XE + 46 * (t - 255.9), cy: CWY });
      if (ts < TCUR) {
        const mW = ss(tg / 3.4), flat = 1 - smooth(270.0, 270.9, ts), tC = Math.pow(ss((ts - 270.8) / (TCUR - 270.8)), 1.15), y0 = lerp(YL0, YQ, mW), wv = travelWave(ts, y0, mW * flat), xr = lerp(-250, 2250, (ts - 263.55) / 1.5), n = wv.length;
        const pl = [], bi = beatAt(ts); for (let k = 0; k < 3 && bi - k >= 0; k++) { const dt = ts - BEATS[bi - k]; if (dt < 1.6) pl.push([dt, bi - k]); }
        const va = 20 * loudAt(ts) * smooth(257.5, 260.5, ts) * (1 - tC), vib = x => { let v = 0; for (const [dt, i] of pl) v += Math.exp(-dt / 0.42) * Math.sin(x * (0.016 + 0.004 * (i % 3)) + i * 1.7) * Math.cos(dt * 26); return v * va; };
        const tR = ss((tC - 0.8) / 0.2), w0 = lerp(lerp(4.4, TW, smooth(255.9, 258, ts)), 6, tR); // it stays level while it shortens, and stands up into the cursor only at the end
        // "and somehow more powerful": the whole line lifts in one long calm swell that travels toward where the cursor will stand
        const swA = 150 * smooth(256.6, 258.6, ts) * (1 - smooth(261.4, 263.6, ts)), swX = lerp(1820, 380, smooth(256.6, 263.6, ts)), swell = x => swA * Math.exp(-(((x - swX) / 470) ** 2));
        const lp = wv.map((p, i) => [lerp(p[0], X0 + 6, tC), lerp(p[1] + vib(p[0]) - swell(p[0]) - (ts > 1e9 ? 40 * Math.exp(-(((p[0] - xr) / 70) ** 2)) : 0), YQ - 33 + 66 * i / (n - 1), tR), w0 * (1 + 0.5 * swell(p[0]) / 150)]);
        ground(out, Vg(ts), 0.8 * gA, [960, y0, 1250], Vg(ts - 0.5 / FPS)); pool(lerp(960, X0 + 6, tC), y0, 0.6 + 0.4 * tC); rk.paint(out, 0.06);
        ribbon(L, lp, PRIMARY); hp = lp.filter((p, i) => i % 3 === 0); ha = lerp(0.6, 1, Math.max(hand, tR));
        if (ts > 1e9 && xr > -100 && xr < 2020) tips.push([xr, y0 - 40, 0.7]);
        if (tC > 0.02 && tC < 0.97) tips.push([lp[0][0], lp[0][1], 0.6], [lp[n - 1][0], lp[n - 1][1], 0.6]);
      } else {
        const nch = TT.filter(t => ts >= t).length, sent = ts >= TSEND; L.font = `400 ${43 * AQ}px ${SANS}`; const cxp = sent || !nch ? X0 + 6 : AX + AQ * 54.5 + L.measureText(MSG.slice(0, nch)).width, cyp = YQ;
        const on = ts < 271.96 ? ((ts - TCUR) % 0.88) < 0.5 : ts < 274.52 ? true : ts < TSEND + 0.5 ? false : ((ts - TSEND - 0.5) % 0.88) < 0.5;
        pool(cxp, cyp, 1, on);
        if (on) { ribbon(L, [[cxp, cyp - 33, 6], [cxp, cyp + 33, 6]], PRIMARY); hp = [[cxp, cyp - 33], [cxp, cyp + 33]]; ha = 1; tips.push([cxp, cyp, 0.5 * (1 - 0.8 * appA)]); }
        car = [cxp, on];
      }
      if (appA > 0.004) appDraw(out, L, ts, appA, TT.filter(t => ts >= t).length, car);
      sheen = (x, y) => (0.6 + 0.7 * Math.exp(-(((x - 960) / 800) ** 2 + ((y - 540) / 520) ** 2))) * lerp(1, 1.1, hand) * (1 + rk.f(x, y));
    }
    const az = lerp(-2.2 + 0.45 * azDrift(ts) * e, azHand(ts), hand);
    inlay(out, lc, relief(lc, { sheen, az, glintLo: lerp(lerp(0.45, 0.55, k0), HAND.glintLo, hand), glintHi: lerp(lerp(1.3, 1.25, k0), HAND.glintHi, hand), specCol: [255, lerp(240, HAND.specCol[1], hand), lerp(205, HAND.specCol[2], hand)] }), { bloom: [lerp(0.24, HAND.bloom[0], hand), lerp(0.3, HAND.bloom[1], hand)], az });
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'lighter'; out.filter = `blur(${7 * S}px)`; out.drawImage(wc, 0, 0); out.filter = `blur(${2 * S}px)`; out.globalAlpha = 0.7; out.drawImage(wc, 0, 0); out.filter = 'none'; out.globalAlpha = 1; out.drawImage(gc, 0, 0); out.restore();
    if (hp && hp.length > 1) halo(out, hp, ha * (1 - 0.85 * appA));
    sparks(out, tips, ts >= TCUR ? 60 : 10, ts >= TCUR ? '255,214,150' : '255,236,190');
    // the lens: a slow push on the toaster; turned a little while the line draws; down beside the line when it is alone; square on for the words
    const tl = 0.05 * e, yw = 0.045 * Math.sin((ts - 232) * 0.3) * e, base = { tilt: tl, yaw: yw, roll: 0, zoom: 1 + 0.9 * Math.abs(tl) + 0.62 * Math.abs(yw) + 0.015 * e + 0.028 * smooth(T0, 229.2, ts) * (1 - smooth(229.4, 232.5, ts)) + 0.03 * smooth(270.2, 279.2, ts), cx: 960, cy: 540, focus: 0, range: 520, maxBlur: 9 };
    const lens = mC > 0.002 ? camMix(base, handCam(ts), mC) : base;
    const cam = camera(oc, { ...lens, coc: (k0 > 0.01 || mC > 0.01) ? ((u, v, d) => { const [wu, wv2] = uw(u, v); return k0 * smooth(620, 1100, Math.hypot(wu - 960, wv2 - 470)) * (1 - 0.9 * Math.exp(-(((wu - 305) / 160) ** 2 + ((wv2 - 972) / 70) ** 2))) + mC * Math.abs(d) / 520; }) : null, bgColor: [lerp(9, 8, k0), 8, lerp(10, 11, k0)] });
    const pk = smooth(TW0, TW1, ts) * (1 - smooth(TS0, TS1, ts)), cx2 = cam.getContext('2d');
    // the camera pass paints its last row and column in the ground colour when the lens is flat (a dark rim under the app as it comes up):
    // the row and column beside them are copied over
    { const cw = cam.width, ch = cam.height; cx2.save(); cx2.setTransform(1, 0, 0, 1, 0, 0); cx2.globalAlpha = 1; cx2.globalCompositeOperation = 'source-over'; cx2.filter = 'none'; cx2.imageSmoothingEnabled = false; cx2.drawImage(cam, 0, ch - 2, cw, 1, 0, ch - 1, cw, 1); cx2.drawImage(cam, cw - 2, 0, 1, ch, cw - 1, 0, 1, ch); cx2.restore(); }
    if (ts > TW0 && ts < TS1) { const pv = peakView(ts); cx2.save(); cx2.setTransform(1, 0, 0, 1, 0, 0); cx2.globalAlpha = 1; cx2.globalCompositeOperation = 'source-over'; cx2.filter = 'none'; cx2.drawImage(pv, 0, 0, cam.width, cam.height); cx2.restore(); }
    finish(cam, { vig: lerp(lerp(lerp(0.8, 0.86, k0), 0.3, pk), 0.5, appA), vcx: 960, vcy: lerp(540, 470, k0), grainAmt: lerp(7, 6, pk), seed: F0 + f });
    if (ts > 278.5) { cx2.save(); cx2.setTransform(1, 0, 0, 1, 0, 0); cx2.globalAlpha = smooth(278.5, TBLK, ts); cx2.fillStyle = '#000'; cx2.fillRect(0, 0, cam.width, cam.height); cx2.restore(); }
    return cam;
  };
  return { init, frame, T0, F0, FPS, DUR, frames: Math.round(DUR * FPS) };
})();
