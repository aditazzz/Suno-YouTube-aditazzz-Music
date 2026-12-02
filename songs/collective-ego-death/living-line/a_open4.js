// Movement I, FOURTH CUT (Nov 30): the cold open and verse 1, 0 s to 50.71 s. A new file: a_open.js (the third cut) stays as it is.
//   0.0   the blinking cursor in darkness, the flight line, the canopy, the hammock, all of it on a phone: as before
//   7.9   "Couldn't wait for the app": the phone's screen lights up as the Claude app
//   10.75 the groove: the gold line leaves the phone, flies up and winds itself into a point
//   13.75 the point bursts into a star. Its dust falls in two streams and settles into the two of them, as stone, from the
//         crown down ("we are made of stardust"); what is not yet stone stays points of light
//   21.4  the last thread of the star comes down as the gold line again, and verse 1 is drawn in things you can name: her
//         chalkboard ("the clever one at school"), his easel and palette ("the artist in the room"), a crate and a stack of
//         books under them ("our little pedestals"), her outline, the degree and more books ("letters and degrees"), the
//         guitar and the paint ("the eye, the ear, the tone"). Each thing comes into colour behind the line's tip
//   46.4  a small phone between them: it draws all of it again in a second and a half ("the cloud outdid us both by lunch alone")
//   49.2  everything but her lets go of the light and the camera goes to her: the shell scene (a_shell4.js) starts on this frame
// Needs people, bloom, objects, phone, orchid, cut4, a_look4 (the orchid on the easel), phone4.
AN.open4 = (() => {
  const F0 = 0, FPS = 24, T0 = 0, FE = 1217, DUR = FE / FPS, TEND = FE / FPS;
  const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); }, eo = x => { x = clamp(x); return 1 - (1 - x) ** 3; };
  const PX = -640, PY = 540, SEC = '#D09A52', SEC2 = '#E2B467';
  const ZE = 1.72 / 0.62, PH = [650, 432], HMW = [1262, 426], HO = [960, 250], HK = 0.62, FLOOR = 1040, flY = x => FLOOR + 6 * Math.sin(x * 0.012), fp = x => [x, flY(x)];
  // where his guitar, the paint tin and the palette stand: the guitar clear of his bust and crate, the tin between her books and the guitar
  // (it stood on the easel's foot before), the palette clear of the easel's left leg
  const GX = 1068, GY = 961, GS = 0.52, GB = GX - 150 * Math.sin(0.13) * GS /* where its body meets the floor */, TX = 905, PLX = 1602; // the guitar is small enough to stay clear of the small phone above it
  const GC = [PX + 20, PY - 232], GR = 56, CUR = [PX - 120, PY - 300];
  const SX = 956, SY = 204, SR = 59, TB = 13.75, SC = [960, 470], SR0 = 112; // the star, the beat it bursts on, and how it is drawn once (larger)
  const MC = [958, 580], MW = 300, MH = MW * 9 / 16, MSC = MW / 1920, TM0 = 47.0, TMD = 1.6; // the small phone, the scale of the copy in it, when it draws
  const DC = ['#FFF2D6', '#FFF2D6', '#F6C9A0', '#A9CCEA', '#A9CCEA', '#F0A27C'], RF0 = 15.4, RFD = 6.4, PED = [34.6, 31.5]; // dust; when stone forms; when each pedestal is drawn
  const ph = ([u, v]) => [PX + u, PY + v];
  const hW = p => [PH[0] + (p[0] - 1120) / ZE, PH[1] + (p[1] - 436) / ZE], hmW = p => [HMW[0] + (p[0] - HO[0]) * HK, HMW[1] + (p[1] - HO[1]) * HK]; // the shell scene's plate, and his picture -> this scene's world
  let PTH, SA, tipS, zPh, CXk, CYk, ZD, kC, pwK, FA, FB, hc, him, APPC, starC, farC, NA, NB, OBJ = [], OUTL, tmpB, tmpO, CR = [], SPR = [], NP = 0, PA = {}, ND = 0, DB = {}, FS = [], LV = [], BR = [];
  const IDX = {};
  const idxS = s => { let a = 0, b = SA.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (SA[m] <= s) a = m; else b = m; } return a; };
  const tipAt = t => { const s = tipS(t), a = idxS(s), b = Math.min(a + 1, SA.length - 1), u = clamp((s - SA[a]) / ((SA[b] - SA[a]) || 1)); return [lerp(PTH[a][0], PTH[b][0], u), lerp(PTH[a][1], PTH[b][1], u), a]; };
  const trackC = t => { let x = 0, y = 0, n = 0; for (let d = -0.3; d <= 0.451; d += 0.05) { const p = tipAt(t + d); x += p[0]; y += p[1]; n++; } return [x / n, y / n]; };
  const tOf = s => { let a = 0, b = TEND; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (tipS(m) < s) a = m; else b = m; } return b; };
  const bookRects = (x, y, w, n, seed) => { const r = rng(seed), o = []; for (let i = 0; i < n; i++) { const h = 44 + 16 * r(), bw = w * (0.86 + 0.14 * r()), bx = x - bw / 2 + (r() - 0.5) * 26; o.push([bx, y, bw, h]); y += h; } return o; }; // the same numbers books() draws

  const init = async () => {
    // ---- the two of them, as stone. Hers is the very picture the shell scene opens on ----
    hc = tallHer(1120, 436, 1.72, -0.12, { life: STONE, hair: 'pixie', eye: 0 });
    const himF = bustOf(HIM, HO[0], HO[1], 1, 0.02, -1); { const [h, hx] = mkD(); drawHim(hx, himF, { life: STONE, eye: 0, L: [-0.8, -0.38, 0.5] }); him = h; }
    const herS = stoneSil(1120, 436, 1.72, -0.12); CR = [hW(herS.T([-30, -140])), hmW(himF.T([-40, -150]))];
    { // her outline exactly as the shell scene cuts its first ring, followed on down to where her books will be
      const fld = makeField(herS, { x0: -900, y0: -1010, x1: 2900, y1: 1700 }), d = 5.933, yB = 1536; let sx = null, pf = fld.F(fld.x0 + 12, yB);
      for (let x = fld.x0 + 14; x < 1100; x += 2) { const fv = fld.F(x, yB); if (fv <= d) { sx = x - 2 + 2 * (pf - d) / ((pf - fv) || 1); break; } pf = fv; }
      let raw = traceLevel(fld, d, [sx, yB], { stopY: yB + 6 }); raw = smoothPts(smoothPts(raw, 3, 4), 2, 4); OUTL = raw.map(p => hW(p)); }
    tmpB = mk(); tmpO = mk(Math.round(500 * S), Math.round(1010 * S));

    // ---- the things of verse 1, drawn once in two layers (the second lies over the first) ----
    const mkLayer = fn => { const P = cloisonne(), [c, x] = mkD(); fn(P); P.flush(x, [0.2, -0.9, 0.5], { glow: [0, 0] }); return c; };
    NA = mkLayer(P => { chalkboard(P, 86, 150, 400, 410); diploma(P, 196, 716, 230, 186); books(P, 650, 830, 300, 4, 3);
      easel(P, 1478, 150, 300, 380, FLOOR, (x, y, w, h) => { stemLine(P, [[x + w * 0.3, y + h * 0.98], [x + w * 0.36, y + h * 0.72], [x + w * 0.5, y + h * 0.5]], 5, 3); leafInk(P, x + w * 0.33, y + h * 0.86, -0.5, 96, 0.3); leafInk(P, x + w * 0.31, y + h * 0.9, Math.PI + 0.45, 70, 0.3); orchid(P, x + w * 0.52, y + h * 0.42, 118, { rot: 0.12, sq: 0.94, seed: 6 }); });
      crate(P, 1262, 824, 214, FLOOR - 824); });
    NB = mkLayer(P => { books(P, 420, 954, 220, 2, 7); guitar(P, GX, GY, GS, 0.13); paintTin(P, TX, FLOOR); palette(P, PLX, 790, 0.92, -0.3); });

    // ---- the gold line's tip: one path from the cursor to the small phone ----
    const pts = [], put = arr => { for (const p of arr) { const l = pts[pts.length - 1]; if (!l || Math.hypot(p[0] - l[0], p[1] - l[1]) > 0.005) pts.push([p[0], p[1]]); } }, last = () => pts.length - 1, mark = k => { IDX[k] = last(); };
    const seg = (a, b, st = 6) => { const n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / st)), o = []; for (let k = 0; k <= n; k++) o.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); return o; };
    const poly = (P, st = 6) => { const o = []; for (let i = 0; i < P.length - 1; i++) o.push(...seg(P[i], P[i + 1], st)); return o; };
    const floorRun = (xa, xb) => { const o = [], n = Math.max(1, Math.round(Math.abs(xb - xa) / 6)); for (let k = 0; k <= n; k++) o.push(fp(lerp(xa, xb, k / n))); return o; };
    const nearI = (p, i0 = 0) => { let b = 0, d = 1e9; for (let i = i0; i < pts.length; i++) { const dd = Math.hypot(pts[i][0] - p[0], pts[i][1] - p[1]); if (dd < d) { d = dd; b = i; } } return b; };
    const CP = [[-122.4, -300], [-117.6, -300], [-98, -300], [-72, -296], [-48, -282], [-25.9, -264.1], [4, -258], [34, -243], [54, -222], [62.9, -196], [90, -168], [120, -132], [140, -95], [138, -55], [110, -20], [60, 10], [0, 35], [-60, 62], [-115, 92], [-142, 118], [-125, 158], [-80, 196], [-20, 214], [40, 208], [95, 182], [128, 148], [142, 116]].map(ph);
    put(crSample(CP, 50)); IDX.s0 = nearI(CP[1]); IDX.in = nearI(CP[5]); IDX.out = nearI(CP[9]); IDX.turn = nearI(CP[13]); IDX.a1 = nearI(CP[19]); mark('a2');
    // out of the phone, up, and round into a point
    put(crSample([ph([128, 148]), ph([142, 116]), ph([165, 104]), ph([198.5, 98]), [-380, 646], [-270, 676], [-120, 664], [80, 596], [320, 478], [560, 372], [760, 304], [880, 280], [SX, SY + 72], [SX + 40, SY + 62]], 30).slice(30, -30)); IDX.edge = nearI(ph([198.5, 98])); mark('sp0');
    { const o = []; for (let i = 1; i <= 90; i++) { const k = i / 90, th = Math.PI / 2 - k * 1.6 * TAU, r = 72 * Math.pow(1 - k, 0.9); o.push([SX + r * Math.cos(th), SY + r * Math.sin(th)]); } put(o); } mark('star');
    // the last thread of the star comes down to her chalkboard
    put(crSample([[SX + 40, SY - 30], [SX, SY], [SX - 70, SY + 42], [820, 262], [700, 236], [600, 178], [540, 142], [502, 134], [460, 134]], 16).slice(16, -16)); mark('cb0');
    put(poly([[502, 134], [70, 134], [70, 576], [60, 576], [60, 590], [512, 590]])); mark('cb1');
    // down to the floor and along it to his easel; up its leg and round the canvas
    put(crSample([[512, 500], [512, 590], [516, 720], [530, 900], [560, 1010], fp(620), fp(700)], 12).slice(12, -12)); mark('fl0');
    put(floorRun(620, 1432)); mark('e0');
    put(poly([fp(1432), [1526.7, 546], [1478, 546], [1478, 150], [1778, 150], [1778, 546]])); mark('e1');
    // his palette, and down the easel's other leg to the floor
    const TP = xf(PLX, 790, 0.92, -0.3), palL = crSample([[-96, 6], [-84, -44], [-30, -66], [38, -62], [90, -30], [100, 18], [70, 52], [30, 44], [10, 26], [-12, 34], [-24, 58], [-58, 60]], 8, true).map(TP), palLoop = [...palL.slice(40), ...palL.slice(0, 41)];
    put(crSample([[1778, 440], [1778, 546], [1768, 640], [1724, 730], palLoop[0], palLoop[4]], 12).slice(12, -12)); mark('p0'); put(palLoop); mark('p1');
    put(crSample([palLoop[palLoop.length - 5], palLoop[palLoop.length - 1], [1726, 806], [1784, 858], [1805, 940], [1821, 1026], fp(1790), fp(1740)], 12).slice(12, -12)); mark('f2');
    // "our little pedestals": back along the floor, round his crate, on along the floor under where her books will stand, up their side
    put(floorRun(1790, 1369)); mark('c0');
    put(poly([fp(1369), [1369, 822], [1155, 822], fp(1155)])); mark('c1');
    const BK = bookRects(650, 830, 300, 4, 3), bl = BK[BK.length - 1], oE = OUTL[OUTL.length - 1];
    put(floorRun(1155, bl[0])); mark('k0');
    { const o = []; for (let i = BK.length - 1; i >= 0; i--) { o.push([BK[i][0], BK[i][1] + BK[i][3]]); o.push([BK[i][0], BK[i][1]]); } o.push([oE[0], BK[0][1]]); put(poly(o)); } mark('k1');
    put(OUTL.slice().reverse()); mark('h1'); // her outline, from her front, over her head, down her back
    // "letters and degrees": the degree, the small pile of books
    put(crSample([OUTL[8], OUTL[0], [504, 800], [456, 744], [426, 716], [380, 716]], 12).slice(12, -12)); mark('d0');
    put(poly([[426, 716], [196, 716], [196, 902], [426, 902]])); mark('d1');
    const BS = bookRects(420, 954, 220, 2, 7), st = BS[0], sb = BS[1];
    put(crSample([[380, 902], [426, 902], [476, 910], [st[0] + st[2] + 8, 934], [st[0] + st[2], st[1]], [st[0] + st[2] - 40, st[1]]], 10).slice(10, -10)); mark('m0');
    put(poly([[st[0] + st[2], st[1]], [st[0], st[1]], [st[0], st[1] + st[3]], [sb[0], sb[1]], fp(sb[0])])); mark('m1');
    // "the eye, the ear, the tone": along the floor to his guitar and round it, on to the paint and up the brush
    put(floorRun(sb[0], GB)); mark('g0');
    { const TG = xf(GX, GY, GS, 0.13), gl = crSample([[0, 150], [-64, 142], [-104, 104], [-108, 56], [-84, 14], [-74, -14], [-84, -50], [-74, -92], [-40, -116], [-17, -122]], 8), gn = [[-17, -122], [-17, -330], [-26, -396], [-14, -414], [14, -414], [26, -396], [17, -330], [17, -122]];
      put([...gl, ...poly(gn, 5), ...gl.slice().reverse().map(([a, b]) => [-a, b])].map(TG)); } mark('g1');
    put(floorRun(GB, TX + 43)); mark('t0');
    put(poly([fp(TX + 43), [TX + 43, 948]])); { const o = []; for (let i = 0; i <= 10; i++) { const a = Math.PI * 0.53 * i / 10; o.push([TX + 43 * Math.cos(a), 948 + 9 * Math.sin(a)]); } put(o); }
    put(poly([[TX + 4, 955], [TX + 46, 852], [TX + 58, 824]], 5)); mark('t1');
    // the small phone between them
    { const mo = rrPts(MC[0] - MW / 2 - 8, MC[1] - MH / 2 - 8, MW + 16, MH + 16, 26, 6), lp = poly([mo[0], ...mo.slice().reverse()], 4); let k0 = 0, d0 = 1e9; lp.forEach((q, i) => { const dd = Math.hypot(q[0] - (TX + 58), q[1] - (MC[1] + MH / 2 + 8)); if (dd < d0) { d0 = dd; k0 = i; } });
      const ml = [...lp.slice(k0), ...lp.slice(1, k0 + 1)];
      put(crSample([[TX + 46, 852], [TX + 58, 824], [TX + 59, 752], ml[0], ml[6]], 12).slice(12, -12)); mark('q0'); put(ml); mark('q1'); }
    PTH = pts; SA = arcLen(pts); const s = k => SA[IDX[k]];
    tipS = pchip([[0, s('s0')], [3.55, s('s0')], [4.25, s('in')], [4.9, s('out')], [5.5, s('turn')], [6.6, s('a1')], [7.55, s('a2')], [10.75, s('a2')], [10.95, s('edge')], [12.7, s('sp0')], [13.7, s('star')], [21.35, s('star')],
      [22.6, s('cb0')], [25.15, s('cb1')], [25.6, s('fl0')], [26.25, s('e0')], [28.55, s('e1')], [28.85, s('p0')], [29.75, s('p1')], [30.3, s('f2')], [31.4, s('c0')], [33.5, s('c1')], [34.55, s('k0')], [36.4, s('k1')], [39.7, s('h1')],
      [40.3, s('d0')], [41.6, s('d1')], [41.8, s('m0')], [42.6, s('m1')], [43.4, s('g0')], [44.85, s('g1')], [45.2, s('t0')], [46.15, s('t1')], [46.45, s('q0')], [47.0, s('q1')]], 0);
    zPh = pchip([[0, Math.log(24)], [3.3, Math.log(14)], [4.1, Math.log(8.5)], [4.8, Math.log(6.3)], [5.6, Math.log(5.8)], [7.45, Math.log(5.6)], [8.96, Math.log(1.13)], [10.75, 0]], 0);
    // the camera: with the tip out of the phone and up; under the star while the two of them form; then to each thing as it is drawn;
    // in on the small phone so that its copy can be read; and to her
    CXk = pchip([[12.2, 900], [13.2, 956], [21.4, 956], [23.0, 660], [25.2, 620], [26.7, 1320], [28.6, 1370], [29.9, 1420], [31.4, 1180], [33.5, 1090], [34.6, 820], [36.4, 720], [38.0, 665], [39.7, 630], [41.0, 500], [42.6, 520], [43.5, 880], [44.7, 1080], [46.2, 962], [47.0, 958], [49.3, 958]], 0);
    CYk = pchip([[12.2, 300], [13.2, 325], [13.75, 330], [17, 345], [21.4, 360], [23.0, 400], [25.2, 440], [26.7, 430], [28.6, 450], [29.9, 600], [31.4, 660], [33.5, 700], [34.6, 720], [36.4, 660], [38.0, 480], [39.7, 540], [41.0, 760], [42.6, 830], [43.5, 820], [44.7, 800], [46.2, 790], [47.0, 606], [48.6, 580], [49.3, 580]], 0);
    ZD = pchip([[10.75, 0], [11.9, Math.log(2.0)], [12.9, Math.log(1.8)], [13.75, Math.log(1.9)], [17, Math.log(1.82)], [21.4, Math.log(1.7)], [23.0, Math.log(1.3)], [28.6, Math.log(1.32)], [29.9, Math.log(1.25)], [31.4, Math.log(1.08)], [33.5, Math.log(1.2)], [34.6, Math.log(1.15)], [36.4, Math.log(1.35)], [38.0, Math.log(1.6)], [39.7, Math.log(1.5)], [42.6, Math.log(1.5)], [43.5, Math.log(1.3)], [44.7, Math.log(1.5)], [46.2, Math.log(1.4)], [47.0, Math.log(1.3)], [48.7, Math.log(3.25)], [49.3, Math.log(3.3)]], 0);
    kC = pchip([[0, 0], [3.3, 0], [4.5, 0.45], [7.4, 0.45], [8.96, 0.15], [10.75, 0.15], [12.3, 0.35], [13.4, 0.12], [21, 0.1], [24, 0], [60, 0]], 0);
    pwK = pchip([[0, TW], [7.5, TW], [8.96, 2.6], [10.75, 2.6], [12.2, TW], [21.5, TW], [24.5, 4.6], [31.4, 3.8], [60, 3.8]], 0);
    FB = pchip([[25.6, 620], [26.25, 1432], [29.9, 1432], [30.4, 1830], [31.2, 1990]], 0); FA = pchip([[25.6, 620], [26.3, 604], [34.4, 600], [34.55, bl[0]], [41.8, bl[0] - 8], [42.6, sb[0]], [43.4, sb[0] - 10], [46.0, -60]], 0);

    // ---- when each thing comes into colour: while the tip runs its outline ----
    const iK = (() => { let b = IDX.c1, d = 1e9; for (let i = IDX.c1; i <= IDX.k0; i++) { const dd = Math.abs(PTH[i][0] - (BK[0][0] + BK[0][2])); if (dd < d) { d = dd; b = i; } } return b; })();
    for (const [lay, box, a, b] of [[NA, [46, 110, 536, 616], IDX.cb0, IDX.cb1], [NA, [1404, 60, 1852, 1058], IDX.e0, IDX.e1], [NA, [1135, 800, 1390, 1062], IDX.c0, IDX.c1], [NA, [468, 808, 834, 1064], iK, IDX.k1], [NA, [176, 638, 446, 926], IDX.d0, IDX.d1],
      [NB, [PLX - 88, 674, PLX + 144, 880], IDX.p0, IDX.p1], [NB, [288, 934, 556, 1078], IDX.m0, IDX.m1], [NB, [GX - 92, 668, GX + 90, 1062], IDX.g0, IDX.g1], [NB, [TX - 64, 804, TX + 64, 1062], IDX.t0, IDX.t1]]) {
      const [x0, y0, x1, y1] = box, bw = x1 - x0, bh = y1 - y0, [gc, gx] = mk(Math.round((bw + 112) * S), Math.round((bh + 112) * S));
      for (const [bl2, al] of [[22, 0.13], [6, 0.08]]) { gx.filter = `blur(${bl2 * S}px)`; gx.globalAlpha = al; gx.drawImage(lay, x0 * S, y0 * S, bw * S, bh * S, 56 * S, 56 * S, bw * S, bh * S); }
      OBJ.push({ lay, box, i0: a, i1: b, t0: tOf(SA[a]), t1: tOf(SA[b]), glow: gc }); }

    // ---- what the line passes inside the phone: where it crosses the globe, branches and leaves (as in the third cut) ----
    for (let i = IDX.in - 30; i <= IDX.out + 30; i += 8) FS.push([PTH[i][0], PTH[i][1], tOf(SA[i])]);
    { const r = rng(5), near = (x, y, dmin) => { for (let i = 0; i <= IDX.a2; i += 5) if (Math.hypot(PTH[i][0] - x, PTH[i][1] - y) < dmin) return true; return false; }, tipT = []; for (let t = 3.6; t < 7.7; t += 0.05) tipT.push([t, tipAt(t)]);
      for (const bc of [[[-184, -150], [-130, -140], [-80, -118], [-30, -95], [20, -70], [60, -52]], [[-184, -60], [-140, -58], [-95, -40], [-60, -18], [-25, 2]], [[-184, 10], [-150, 18], [-120, 38], [-95, 52]], [[184, 0], [150, 8], [110, 30], [75, 58], [40, 78]], [[184, 48], [160, 56], [135, 74], [112, 88]], [[184, -150], [170, -138], [160, -118]]]) {
        const st2 = crSample(bc.map(ph), 16), sl = arcLen(st2); let tb = 7.6; // the canopy is there before the line reaches it
        for (const [t, p] of tipT) { let ok = false; for (let i = 0; i < st2.length; i += 4) if (Math.hypot(st2[i][0] - p[0], st2[i][1] - p[1]) < 125) { ok = true; break; } if (ok) { tb = t; break; } }
        BR.push({ st: st2, tb });
        for (let d = 8; d < sl[sl.length - 1] + 1; d += 8.5) { let j = 0; while (j < st2.length - 2 && sl[j + 1] < d) j++; const p = st2[j], q = st2[j + 1], ta = Math.atan2(q[1] - p[1], q[0] - p[0]);
          for (const sgn of [1, -1]) { const len = 12 + 9 * r(), a = ta + sgn * (0.7 + 0.35 * r()), tx = p[0] + Math.cos(a) * len, ty = p[1] + Math.sin(a) * len, mx = p[0] + Math.cos(a) * len * 0.55, my = p[1] + Math.sin(a) * len * 0.55;
            if (near(tx, ty, 8) || near(mx, my, 9) || Math.abs(tx - PX) > 176 || Math.hypot(tx - GC[0], ty - GC[1]) < GR + 7 || Math.hypot(mx - GC[0], my - GC[1]) < GR + 7) continue;
            LV.push({ x: p[0], y: p[1], a, len, tr: tb + 0.1 + 0.55 * d / sl[sl.length - 1] }); } } } }
    APPC = appScreen4({ greeting: 'Hey there, Adita', keyboard: false, caret: false, q: 1.25 });

    // ---- the star, drawn once: its corona leans toward the two of them ----
    { const [oc, o] = mkD(), [lc, lx] = mkD(), lobe = th => { const d = a => Math.exp(-Math.pow(Math.atan2(Math.sin(th - a), Math.cos(th - a)) / 0.5, 2)); return 0.42 + 0.3 * (0.5 + 0.5 * Math.sin(th * 5 + 1)) + 0.75 * (d(2.42) + d(0.6)); };
      corona(lx, SC[0], SC[1], SR0, { n: 760, len: 430, swirl: 0.55, lobe, seed: 4, cols: ['#FFF4DC', '#FBD9B4', '#F8CFA6', '#A9CCEA', '#5F8FCB'] }); starDisc(o, lx, SC[0], SC[1], SR0);
      inlay(o, lc, relief(lc, { az: -1.2, glintLo: 0.6, glintHi: 1.6 }), { bloom: [0.5, 0.5], bloomR: [30, 6], shadow: 0.4, az: -1.2 }); starC = oc; }
    { const [c, x] = mkD(); dust(x, 760, (i, r) => [r() * DW, r() * DH, 0.25 + 0.5 * r()], { seed: 3, rmax: 1.3, cols: ['#FFF2D6', '#A9CCEA', '#F6C9A0'] }); farC = c; }
    for (const col of DC) { const [c, x] = mk(48, 48), g = x.createRadialGradient(24, 24, 0, 24, 24, 24), [r, gg, b] = hx(col); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.16, `rgba(${r},${gg},${b},0.95)`); g.addColorStop(0.45, `rgba(${r},${gg},${b},0.22)`); g.addColorStop(1, `rgba(${r},${gg},${b},0)`); x.fillStyle = g; x.fillRect(0, 0, 48, 48); SPR.push(c); }

    // ---- the dust: every grain is flung out of the star, waits in its cloud, then falls along its own curve to its own place
    // in one of the two of them, a moment before the stone forms there ----
    { const amap = (canvas, dw, dh, q = 8) => { const w = Math.ceil(dw / q), h = Math.ceil(dh / q), [c, x] = mk(w, h); x.drawImage(canvas, 0, 0, w, h); const d = x.getImageData(0, 0, w, h).data; return (px, py) => { const ix = (px / q) | 0, iy = (py / q) | 0; return ix < 0 || iy < 0 || ix >= w || iy >= h ? 0 : d[(iy * w + ix) * 4 + 3]; }; };
      const NPB = 5200, r = rng(77), F = k => new Float32Array(2 * NPB); for (const k of ['tx', 'ty', 'ta', 'tn', 'td', 'x0', 'y0', 'cx', 'cy', 'an', 'om', 'R', 'fl', 'sz', 'ph', 'fr']) PA[k] = F(k); PA.col = new Uint8Array(2 * NPB);
      for (const b of [0, 1]) { const am = b ? amap(him, DW, DH) : amap(hc, DW, BUST_H), toW = b ? hmW : hW, bb = b ? [640, 60, 1280, 930] : [690, 150, 1560, 1570], cr = CR[b], lobeA = b ? 0.6 : 2.42; let n = 0, guard = 0;
        while (n < NPB && guard++ < 600000) { const px = lerp(bb[0], bb[2], r()), py = lerp(bb[1], bb[3], r()); if (am(px, py) < 150) continue; const T = toW([px, py]); if (T[1] > 828) continue;
          const i = NP++, d = Math.hypot(T[0] - cr[0], T[1] - cr[1]), rad = RF0 + RFD * (d + 25) / 560 + 0.25 * (r() - 0.5), low = T[1] > 700; n++;
          PA.tx[i] = T[0]; PA.ty[i] = T[1]; PA.tn[i] = low ? Math.max(rad, PED[b] + 0.15 + 1.8 * clamp((T[1] - 690) / 280) * 1.9 + 0.3 * r()) : rad;
          const ta = Math.min(rad, 22.6) - (0.25 + 0.9 * r()), fd = 1.5 + 1.7 * r(), td = Math.max(TB + 0.75 + 0.5 * r(), ta - fd); PA.ta[i] = Math.max(ta, td + 0.5); PA.td[i] = td;
          const an = r() < 0.62 ? lobeA + 0.5 * (r() + r() + r() - 1.5) : r() * TAU, R = SR * (1.3 + 4.4 * Math.pow(r(), 1.4)), om = 0.04 + 0.09 * r(), fl = 0.6 + 0.6 * r(), e = td - TB, a2 = an + om * e, w = eo(e / fl);
          PA.an[i] = an; PA.om[i] = om; PA.R[i] = R; PA.fl[i] = fl; PA.x0[i] = SX + R * w * Math.cos(a2); PA.y0[i] = SY + R * w * Math.sin(a2);
          const side = T[0] < cr[0] ? -1 : 1, k = smooth(40, 240, T[1] - cr[1]); PA.cx[i] = T[0] + side * k * (70 + 130 * r()); PA.cy[i] = lerp(SY + 70, T[1], 0.35) - 40 * r();
          PA.sz[i] = Math.pow(r(), 2.2); PA.ph[i] = r() * TAU; PA.fr[i] = 2 + 5 * r(); PA.col[i] = (r() * DC.length) | 0; } }
      ND = 1500; for (const k of ['an', 'v', 'life', 'sz']) DB[k] = new Float32Array(ND); DB.col = new Uint8Array(ND);
      for (let i = 0; i < ND; i++) { DB.an[i] = r() * TAU; DB.v[i] = 220 + 950 * Math.pow(r(), 1.6); DB.life[i] = 1.0 + 2.2 * r(); DB.sz[i] = Math.pow(r(), 2); DB.col[i] = (r() * DC.length) | 0; } }
  };

  // the view: p (world) -> screen. Limits on the view's centre are soft: a hard clamp stops and starts the camera in a single frame
  const sp = (x, k) => x > 30 * k ? x : k * Math.log1p(Math.exp(x / k)), sclamp = (v, lo, hi, k) => v - sp(v - hi, k) + sp(lo - v, k);
  const viewAt = (t, pp, zk = 1) => {
    if (t <= 10.75) {
      const z = Math.exp(zPh(t)), tr = trackC(t); let u = tr[0] - PX, v = tr[1] - PY;
      const hu = 184.5 - 960 / z - 3; u = hu > 0 ? sclamp(u, -hu, hu, Math.min(10, hu / 3)) : 0; const lo = -352 + 540 / z, hi = 376 - 540 / z; v = lo < hi ? sclamp(v, lo, hi, Math.min(14, (hi - lo) / 6)) : (lo + hi) / 2;
      const w0 = smooth(3.3, 4.2, t), w1 = smooth(7.5, 8.9, t); u = lerp(lerp(-120 + 628 / z, u, w0), 0, w1); v = lerp(lerp(-300, v, w0), 0, w1);
      return { cx: PX + u, cy: PY + v, z, ox: 960, oy: 540 };
    }
    if (t <= 49.2) { const tr = trackC(t - 0.1 * smooth(10.9, 11.6, t)), a = smooth(10.75, 11.8, t), w = smooth(12.1, 13.3, t);
      return { cx: lerp(lerp(PX, tr[0], a), CXk(t), w), cy: lerp(lerp(PY, tr[1], a), CYk(t), w), z: Math.exp(ZD(t)) / zk, ox: 960, oy: 540 }; }
    const V0 = viewAt(49.2, 0, 1), z0 = V0.z, z = Math.exp(lerp(Math.log(z0), Math.log(ZE), pp)), p0 = [(PH[0] - V0.cx) * z0 + 960, (PH[1] - V0.cy) * z0 + 540], pT = [lerp(p0[0], 1120, pp), lerp(p0[1], 436, pp)];
    return { cx: PH[0] - (pT[0] - 960) / z, cy: PH[1] - (pT[1] - 540) / z, z, ox: 960, oy: 540 };
  };
  const tf = (L, V) => { L.save(); L.translate(V.ox, V.oy); L.scale(V.z, V.z); L.translate(-V.cx, -V.cy); };

  // the phone of the cold open. part 0: its outline; part 1: what the line passes inside it (the globe, the canopy, the hammock's net)
  const phoneLines = (L, t, V, part) => {
    const px = w => 1.8 * w / V.z, s = tipS(t); tf(L, V);
    L.strokeStyle = '#C9A05A'; L.lineJoin = 'round'; L.lineCap = 'round';
    if (!part) {
      for (const [o, w, a] of [[0, 1.3, 1], [14, 2.0, 1], [7, 0.7, 0.8]]) { L.globalAlpha = a; L.lineWidth = px(w); L.beginPath(); L.roundRect(PX - 184.5 - o, PY - 400 - o, 2 * (184.5 + o), 2 * (400 + o), 46 + o * 1.2); L.stroke(); }
      L.globalAlpha = 1; L.lineWidth = px(1.1); L.beginPath(); L.roundRect(PX - 48, PY - 383, 96, 26, 13); L.stroke(); L.beginPath(); L.moveTo(PX - 60, PY + 382); L.lineTo(PX + 60, PY + 382); L.stroke();
      for (const [bx, by, bh] of [[200.5, -160, 90], [-207, -210, 50], [-207, -145, 50]]) { L.beginPath(); L.roundRect(PX + bx, PY + by, 6.5, bh, 3); L.stroke(); }
      L.restore(); return; }
    L.save(); L.beginPath(); L.roundRect(PX - 184.5, PY - 400, 369, 800, 46); L.clip();
    if (t > 4.0) { // the globe: only as much of it as the flight needs
      const lam0 = 0.5 + 0.09 * t, ca = Math.cos(-0.42), sa = Math.sin(-0.42);
      const P3 = (lat, lon) => { const cl = Math.cos(lat), x = cl * Math.sin(lon + lam0), y = Math.sin(lat), z = cl * Math.cos(lon + lam0), y2 = y * ca - z * sa, z2 = y * sa + z * ca; return [GC[0] + GR * x, GC[1] - GR * y2, z2]; };
      const rev = (p, dA, dB) => { let dm = 1e9, tj = 0; for (const q of FS) { const d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (d < dm) { dm = d; tj = q[2]; } } return clamp((t - tj + 0.15 - dm * 0.006) / 0.25) * (1 - smooth(dA, dB, dm)); };
      const run = (P, w, dA, dB, col) => { let ch = [], aa = 0; const flush = () => { if (ch.length > 1 && aa / ch.length > 0.02) ribbon(L, ch, col, aa / ch.length); }; for (const p of P) { if (p[2] <= 0.02) { flush(); ch = []; aa = 0; continue; } const a = rev(p, dA, dB); ch.push([p[0], p[1], px(w)]); aa += a; if (ch.length >= 5) { flush(); ch = [ch[ch.length - 1]]; aa = a; } } flush(); };
      for (let k = 0; k < 18; k++) { const o = []; for (let la = -88; la <= 88; la += 4) o.push(P3(la * Math.PI / 180, k * TAU / 18)); run(o, 1.0, 30, 60, SEC2); }
      for (let la = -60; la <= 60; la += 20) { const o = []; for (let lo = 0; lo <= 360; lo += 5) o.push(P3(la * Math.PI / 180, lo * Math.PI / 180)); run(o, la ? 1.0 : 1.3, 30, 60, SEC2); }
      { const o = []; for (let a = 0; a <= 360; a += 3) o.push([GC[0] + GR * Math.cos(a * Math.PI / 180), GC[1] + GR * Math.sin(a * Math.PI / 180), 1]); run(o, 1.4, 58, 100, SEC2); }
    }
    for (const b of BR) { const u = ss((t - b.tb) / 0.7); if (u > 0) { const q = drawOn(b.st, u)[0]; if (q.length > 1) ribbon(L, q.map(p => [p[0], p[1], px(1.1)]), SEC, 0.9); } }
    for (const lf of LV) { const g = eo((t - lf.tr) / 0.5); if (g <= 0) continue; const len = lf.len * g, c = Math.cos(lf.a), sn = Math.sin(lf.a), P = (u, o) => [lf.x + c * len * u - sn * len * o, lf.y + sn * len * u + c * len * o], wd = 0.17;
      const e1 = [], e2 = []; for (let i = 0; i <= 12; i++) { const u = i / 12, o = wd * 4 * u * (1 - u) * (1 - 0.25 * u); e1.push([...P(u, o), px(0.85)]); e2.push([...P(u, -o), px(0.85)]); }
      ribbon(L, e1, SEC2, 0.95); ribbon(L, e2, SEC2, 0.95); ribbon(L, [[...P(0, 0), px(0.7)], [...P(0.94, 0), px(0.7)]], SEC2, 0.9);
      L.strokeStyle = SEC; L.lineWidth = px(0.55); L.globalAlpha = 0.8 * g; L.beginPath(); for (let k = 1; k <= 4; k++) { const u = 0.16 * k + 0.06, o = wd * 4 * (u + 0.1) * (1 - u - 0.1) * 0.8; for (const sg of [1, -1]) { const a = P(u, 0), b = P(u + 0.12, sg * o); L.moveTo(a[0], a[1]); L.lineTo(b[0], b[1]); } } L.stroke(); L.globalAlpha = 1; }
    { const i0 = IDX.a1, i1 = IDX.a2, fr = clamp((s - SA[i0]) / (SA[i1] - SA[i0])); // the hammock's net hangs from the line
      if (fr > 0.02) { const sw = 2.6 * smooth(8.8, 10, t), sph = Math.sin(TAU * 0.32 * (t - 9)), m = 64, C = k => { const o = []; for (let j = 0; j <= m; j++) { const f = j / m; if (f > fr) break; const p = PTH[Math.round(lerp(i0, i1, f))], sn = Math.sin(Math.PI * f); o.push([p[0], p[1] + k * 5.2 * Math.pow(sn, 0.9) + sw * (1 + 0.15 * k) * sn * sph]); } return o; };
        const all = [C(0)]; for (let k = 1; k <= 6; k++) { const o = C(k); all.push(o); if (o.length > 1) ribbon(L, o.map(p => [p[0], p[1], px(0.7)]), SEC, 0.8); }
        L.strokeStyle = SEC; L.lineWidth = px(0.5); L.globalAlpha = 0.6; L.beginPath(); for (let k = 0; k < 6; k++) for (let j = k & 1; j + 2 < all[k].length; j += 2) { L.moveTo(all[k][j][0], all[k][j][1]); L.lineTo(all[k + 1][j + 1][0], all[k + 1][j + 1][1]); L.lineTo(all[k][j + 2][0], all[k][j + 2][1]); } L.stroke(); L.globalAlpha = 1; } }
    if (t > 3.55) { // a clear margin round the line itself: nothing crosses it
      let n = 0; while (n < IDX.a2 && SA[n + 1] <= s) n++; L.globalCompositeOperation = 'destination-out'; L.lineWidth = px(4 + 6 * smooth(1.5, 5, V.z)); L.beginPath(); L.moveTo(PTH[0][0], PTH[0][1]); for (let i = 2; i <= n; i += 2) L.lineTo(PTH[i][0], PTH[i][1]); L.stroke(); L.globalCompositeOperation = 'source-over'; }
    L.restore(); L.restore();
  };

  // the gold line. In the phone it stays where it was drawn; outside, its tip travels like a comet and what stays behind it is
  // the floor and her outline (her outline goes to its own layer: it is the one thing that is still there at the end)
  const floorLine = (L, tv, V, wmin) => { const xa = FA(tv), xb = FB(tv); if (tv < 25.6 || xb - xa < 4) return; const o = [], w = Math.max(3.2, wmin / V.z), n = Math.ceil((xb - xa) / 8); for (let k = 0; k <= n; k++) { const x = lerp(xa, xb, k / n); o.push([x, flY(x), w]); } ribbon(L, o, PRIMARY); };
  const herLine = (L, tv, n, w) => { if (n <= IDX.k1) return; const e = Math.min(n, IDX.h1), o = []; for (let i = IDX.k1; i < e; i += 2) o.push([PTH[i][0], PTH[i][1], w]); o.push(e < IDX.h1 ? (() => { const p = tipAt(tv); return [p[0], p[1], w]; })() : [PTH[e][0], PTH[e][1], w]); if (o.length > 1) ribbon(L, o, PRIMARY); };
  const drawPrim = (Lo, Lh, tv, V, pwv, ea) => {
    const w = pwv / V.z;
    if (tv < 3.55) { // the cursor; on "I" it lies down
      if (!(tv >= 2.64 || (tv % 0.88) < 0.5)) return { tip: null, bar: null };
      const r = ss((tv - 3.2) / 0.35), phi = (Math.PI / 2) * (1 - r), hl = 33 / 14, ax = -Math.cos(phi) * hl, ay = -Math.sin(phi) * hl, wv = lerp(6 * V.z / 14, pwv, r) / V.z, bar = [[CUR[0] + ax, CUR[1] + ay, wv], [CUR[0] - ax, CUR[1] - ay, wv]];
      tf(Lo, V); ribbon(Lo, bar, PRIMARY); Lo.restore(); return { tip: null, bar };
    }
    const s = tipS(tv), tp = tipAt(tv), n = tp[2], tip = [tp[0], tp[1]];
    const sw = 2.6 * smooth(8.8, 10, tv), sph = Math.sin(TAU * 0.32 * (tv - 9));
    const piece = (i0, i1) => { const o = []; for (let i = i0; i <= Math.min(i1, n); i++) { let y = PTH[i][1]; if (sw && i > IDX.a1 && i < IDX.a2) y += sw * Math.sin(Math.PI * (i - IDX.a1) / (IDX.a2 - IDX.a1)) * sph; o.push([PTH[i][0], y, w]); } if (n >= i0 && n < i1) o.push([tip[0], tip[1], w]); return o; };
    tf(Lo, V); if (ea > 0.01) { const A = piece(0, IDX.a2); if (A.length > 1) ribbon(Lo, A, PRIMARY, ea); }
    if (tv > 7.6) { const s0 = Math.max(0, Math.min(tipS(tv - 0.5), s - 64 * (1 - smooth(10.75, 11.1, tv)))), ca = tv < 14.4 ? 1 - smooth(13.6, 13.74, tv) : 1; // the comet: half a second of the path behind the tip, thinning and fading (in the phone: a short stroke that waits)
      if (s - s0 > 0.5 && ca > 0.01) { const P = []; for (let i = idxS(s0) + 1; i <= n; i++) P.push(PTH[i]); P.push(tip); const m = P.length, C = 12;
        if (m > 1) for (let c = 0; c < C; c++) { const a = Math.floor(c * (m - 1) / C), b = Math.floor((c + 1) * (m - 1) / C); if (b <= a) continue; const sg = []; for (let i = a; i <= b; i++) sg.push([P[i][0], P[i][1], w * (0.2 + 0.8 * i / (m - 1))]); ribbon(Lo, sg, PRIMARY, ca * Math.pow((c + 1) / C, 1.3)); } } }
    floorLine(Lo, tv, V, 2.6); Lo.restore();
    tf(Lh, V); herLine(Lh, tv, n, w); Lh.restore();
    return { tip, n, bar: null };
  };

  // one of the two of them through a view. b: 0 her, 1 him. The stone forms from the crown outward; below the shoulders it waits
  // (as points of light) until the pedestal is drawn under it
  const figXf = (b, V) => { const k = b ? V.z * HK : V.z / ZE, wx = b ? HMW[0] - HO[0] * HK : PH[0] - 1120 / ZE, wy = b ? HMW[1] - HO[1] * HK : PH[1] - 436 / ZE; return [k, ((wx - V.cx) * V.z + V.ox) * S, ((wy - V.cy) * V.z + V.oy) * S]; };
  const fig = (out, b, V, al) => { if (al <= 0.003) return; const [k, tx, ty] = figXf(b, V); out.save(); out.setTransform(k, 0, 0, k, tx, ty); out.globalAlpha = al; out.imageSmoothingQuality = 'high'; out.drawImage(b ? him : hc, 0, 0); out.restore(); };
  const bust = (out, b, V, tv, al) => {
    const rr0 = 560 * (tv - RF0) / RFD; if (rr0 <= 0 || al <= 0.003) return; const pd = PED[b];
    if (rr0 > 640 && tv > pd + 1.95) { fig(out, b, V, al); return; }
    const [tc, t] = tmpB, [k, tx, ty] = figXf(b, V); t.setTransform(1, 0, 0, 1, 0, 0); t.globalCompositeOperation = 'source-over'; t.globalAlpha = 1; t.clearRect(0, 0, W, H); t.setTransform(k, 0, 0, k, tx, ty); t.imageSmoothingQuality = 'high'; t.drawImage(b ? him : hc, 0, 0);
    t.setTransform(S, 0, 0, S, 0, 0); t.globalCompositeOperation = 'destination-in';
    if (rr0 <= 640) { const c = CR[b], cx = (c[0] - V.cx) * V.z + V.ox, cy = (c[1] - V.cy) * V.z + V.oy, r1 = rr0 * V.z, g = t.createRadialGradient(cx, cy, Math.max(0, r1 - 56 * V.z), cx, cy, Math.max(1, r1)); g.addColorStop(0, '#000'); g.addColorStop(1, 'rgba(0,0,0,0)'); t.fillStyle = g; t.fillRect(0, 0, DW, DH); }
    if (tv <= pd + 1.95) { const yl = 690 + 280 * ss((tv - pd) / 1.9), y0 = (yl - V.cy) * V.z + V.oy, y1 = (yl + 80 - V.cy) * V.z + V.oy, g = t.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, '#000'); g.addColorStop(1, 'rgba(0,0,0,0)'); t.fillStyle = g; t.fillRect(0, 0, DW, DH); }
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = al; out.drawImage(tc, 0, 0); out.restore();
  };
  // one thing of the verse through a view, as much of it as the tip has earned by time tv
  const drawObj = (out, o, tv, V, al) => {
    if (tv <= o.t0 || al <= 0.003) return; const [x0, y0, x1, y1] = o.box, bw = x1 - x0, bh = y1 - y0, dx = (x0 - V.cx) * V.z + V.ox, dy = (y0 - V.cy) * V.z + V.oy, tE = o.t1 + 0.45;
    out.save(); out.imageSmoothingQuality = 'high';
    if (tv >= tE) { out.globalAlpha = al; out.drawImage(o.lay, x0 * S, y0 * S, bw * S, bh * S, dx, dy, bw * V.z, bh * V.z); }
    else { const [tc, tx] = tmpO, tp = tipAt(tv), e = Math.min(tp[2], o.i1), w = 46 + 2.3 * Math.max(bw, bh) * Math.pow(ss((tv - o.t0 - 0.25 * (o.t1 - o.t0)) / (0.75 * (o.t1 - o.t0) + 0.45)), 1.4), pw = Math.ceil(bw * S), phh = Math.ceil(bh * S);
      tx.setTransform(1, 0, 0, 1, 0, 0); tx.globalCompositeOperation = 'source-over'; tx.globalAlpha = 1; tx.filter = 'none'; tx.clearRect(0, 0, pw + 2, phh + 2); tx.save(); tx.beginPath(); tx.rect(0, 0, pw, phh); tx.clip();
      tx.filter = `blur(${14 * S}px)`; tx.setTransform(S, 0, 0, S, -x0 * S, -y0 * S); tx.lineWidth = w; tx.lineCap = 'round'; tx.lineJoin = 'round'; tx.strokeStyle = '#000'; tx.beginPath(); tx.moveTo(PTH[o.i0][0], PTH[o.i0][1]); for (let i = o.i0 + 1; i <= e; i++) tx.lineTo(PTH[i][0], PTH[i][1]); if (e < o.i1) tx.lineTo(tp[0], tp[1]); else tx.lineTo(PTH[e][0] + 0.01, PTH[e][1]); tx.stroke(); tx.restore();
      tx.filter = 'none'; tx.setTransform(1, 0, 0, 1, 0, 0); tx.globalCompositeOperation = 'source-in'; tx.drawImage(o.lay, x0 * S, y0 * S, bw * S, bh * S, 0, 0, bw * S, bh * S);
      out.globalAlpha = al; out.drawImage(tc, 0, 0, bw * S, bh * S, dx, dy, bw * V.z, bh * V.z); }
    out.globalCompositeOperation = 'lighter'; out.globalAlpha = al * Math.pow(clamp((tv - o.t0) / (tE - o.t0)), 2.2); out.drawImage(o.glow, dx - 56 * V.z, dy - 56 * V.z, (bw + 112) * V.z, (bh + 112) * V.z); out.restore();
  };
  // the star through a view
  const star = (out, ts, V) => {
    const e = ts - TB, cx = (SX - V.cx) * V.z + V.ox, cy = (SY - V.cy) * V.z + V.oy, z = V.z;
    if (e < 0) { const ch = smooth(12.7, 13.7, ts); if (ch <= 0) return; const R = (26 + 70 * ch + 36 * beatPulse(ts)) * z, g = out.createRadialGradient(cx, cy, 0, cx, cy, R); g.addColorStop(0, `rgba(255,244,220,${0.75 * ch})`); g.addColorStop(0.2, `rgba(255,214,160,${0.36 * ch})`); g.addColorStop(1, 'rgba(160,190,240,0)'); out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = g; out.fillRect(cx - R, cy - R, 2 * R, 2 * R); out.restore(); return; }
    const dim = 1 - smooth(20.6, 23.6, ts); if (dim <= 0.002) return;
    const grow = (1 - Math.exp(-e / 0.16)) * (1 + 0.16 * Math.exp(-e / 0.7)) * lerp(0.3, 1, Math.pow(dim, 0.7)), ks = z * SR / SR0 * grow, rm = SR * z * grow * (1.02 + 11 * (1 - Math.exp(-e / 0.5))) * lerp(0.12, 1, dim), masked = e < 3.2 || dim < 1;
    const put = (c, a, rot, k2, op) => { c.save(); c.globalCompositeOperation = op; c.globalAlpha = a; c.translate(cx, cy); c.rotate(rot); c.scale(ks * k2, ks * k2); c.imageSmoothingQuality = 'high'; c.drawImage(starC, -SC[0], -SC[1], DW, DH); c.restore(); };
    const sh = 0.5 + 0.5 * Math.sin(ts * 1.9), bp = beatPulse(ts, 0.2);
    if (masked) { const [tc, t] = tmpB; t.setTransform(1, 0, 0, 1, 0, 0); t.globalCompositeOperation = 'source-over'; t.globalAlpha = 1; t.clearRect(0, 0, W, H); t.setTransform(S, 0, 0, S, 0, 0); put(t, 1, 0.02 * Math.sin(ts * 0.7), 1, 'source-over'); put(t, 0.3 + 0.2 * sh + 0.2 * bp, -0.03 * Math.sin(ts * 0.53 + 1), 1.03, 'lighter');
      t.globalCompositeOperation = 'destination-in'; const g = t.createRadialGradient(cx, cy, rm * 0.6, cx, cy, Math.max(1, rm)); g.addColorStop(0, '#000'); g.addColorStop(1, 'rgba(0,0,0,0)'); t.fillStyle = g; t.fillRect(0, 0, DW, DH);
      out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = dim; out.drawImage(tc, 0, 0); out.restore(); }
    else { put(out, 1, 0.02 * Math.sin(ts * 0.7), 1, 'source-over'); put(out, 0.3 + 0.2 * sh + 0.2 * bp, -0.03 * Math.sin(ts * 0.53 + 1), 1.03, 'lighter'); }
    out.save(); out.globalCompositeOperation = 'lighter';
    { const R0 = SR * z * grow, R1 = R0 * 3.4, g = out.createRadialGradient(cx, cy, R0, cx, cy, R1); g.addColorStop(0, `rgba(255,232,196,${(0.34 + 0.12 * bp) * dim})`); g.addColorStop(0.3, `rgba(190,206,240,${0.12 * dim})`); g.addColorStop(1, 'rgba(150,180,240,0)'); out.fillStyle = g; out.beginPath(); out.arc(cx, cy, R1, 0, TAU); out.arc(cx, cy, R0, 0, TAU, true); out.fill(); }
    if (e < 1.6) { const a = Math.exp(-e / 0.24), R = (160 + 1100 * e) * z, g = out.createRadialGradient(cx, cy, 0, cx, cy, R); g.addColorStop(0, `rgba(255,250,236,${a})`); g.addColorStop(0.12, `rgba(255,236,200,${0.8 * a})`); g.addColorStop(0.5, `rgba(190,206,240,${0.22 * a})`); g.addColorStop(1, 'rgba(150,180,240,0)'); out.fillStyle = g; out.fillRect(cx - R, cy - R, 2 * R, 2 * R); } // the flash
    out.restore();
  };
  const dustDraw = (out, ts, V) => {
    if (ts < TB || ts > 37.5) return; const e = ts - TB, zf = clamp(Math.sqrt(V.z), 0.85, 1.5), P = PA; out.save(); out.globalCompositeOperation = 'lighter';
    for (let i = 0; i < NP; i++) { const tn = P.tn[i]; if (ts > tn + 0.35) continue; let px, py, a; const td = P.td[i], ta = P.ta[i];
      if (ts >= ta) { px = P.tx[i]; py = P.ty[i]; a = 0.6 + 0.4 * Math.sin(ts * P.fr[i] + P.ph[i]); if (ts > tn) a *= 1 - (ts - tn) / 0.35; }
      else if (ts >= td) { const u = (ts - td) / (ta - td), q = Math.pow(u * u * (3 - 2 * u), 1.25), m = 1 - q; px = m * m * P.x0[i] + 2 * m * q * P.cx[i] + q * q * P.tx[i]; py = m * m * P.y0[i] + 2 * m * q * P.cy[i] + q * q * P.ty[i]; a = 0.9; }
      else { const w = eo(e / P.fl[i]), an = P.an[i] + P.om[i] * e, R = P.R[i] * w; px = SX + R * Math.cos(an); py = SY + R * Math.sin(an); a = (0.55 + 0.35 * Math.sin(ts * P.fr[i] + P.ph[i])) * Math.min(1, e / 0.08); }
      const sx = (px - V.cx) * V.z + V.ox, sy = (py - V.cy) * V.z + V.oy; if (sx < -20 || sx > DW + 20 || sy < -20 || sy > DH + 20) continue;
      const d = (3.2 + 7.5 * P.sz[i]) * zf; out.globalAlpha = a * (0.55 + 0.45 * P.sz[i]); out.drawImage(SPR[P.col[i]], sx - d / 2, sy - d / 2, d, d); }
    if (e < 3.3) for (let i = 0; i < ND; i++) { const lf = DB.life[i]; if (e > lf) continue; const R = SR * 0.6 + DB.v[i] * 0.9 * (1 - Math.exp(-e / 0.9)), an = DB.an[i] + 0.12 * e, sx = (SX + R * Math.cos(an) - V.cx) * V.z + V.ox, sy = (SY + R * Math.sin(an) - V.cy) * V.z + V.oy; if (sx < -20 || sx > DW + 20 || sy < -20 || sy > DH + 20) continue;
      const d = (3 + 8 * DB.sz[i]) * zf; out.globalAlpha = Math.pow(1 - e / lf, 1.5) * (0.5 + 0.5 * DB.sz[i]); out.drawImage(SPR[DB.col[i]], sx - d / 2, sy - d / 2, d, d); } // what the burst throws clear
    out.restore();
  };

  const frame = async (f) => {
    const ts = f / FPS + SUBT, x = (ts - 49.15) / (TEND - 49.15), pp = eo(x) * ss(x / 0.3);
    // the camera: flat over the phone; once the line is out it leans over the plate a little and swings slowly. The lens zoom always
    // covers the tilt, and the view gives the rest (zk)
    const e1 = smooth(3.3, 6, ts), gv = smooth(10.75, 12.6, ts) * (1 - smooth(44, 47.5, ts)), gq = gv * (1 - 0.5 * smooth(21, 24.5, ts));
    const tl0 = 0.06 * e1 + gq * (0.07 + 0.03 * Math.sin(ts * 0.31)), yw0 = -0.04 * e1 + gv * 0.09 * Math.sin((ts - 10.75) * 0.42) + 0.12 * smooth(11.1, 12.1, ts) * (1 - smooth(13.0, 14.0, ts)), rl0 = 0.004 * e1;
    const zn = (a, b, c) => 1 + 0.9 * Math.abs(a) + 0.62 * Math.abs(b) + 2 * Math.abs(c), zc0 = zn(tl0, yw0, rl0), zk = zc0 / zn(0.06 * e1, 0.04 * e1, 0.004 * e1);
    const V = viewAt(ts, pp, zk), X = p => [(p[0] - V.cx) * V.z + V.ox, (p[1] - V.cy) * V.z + V.oy];
    const [lo, Lo] = mkD(), [lm, Lm] = mkD(), [lc, L] = mkD(), [oc, out] = mkD(), tips = [], fo = 1 - smooth(49.25, 50.45, ts), pwv = ts > 49.2 ? lerp(pwK(49.2), 1.5, pp) : pwK(ts) * lerp(1, Math.max(1, V.z / 2.0), smooth(10.75, 11.6, ts) * (1 - smooth(12.6, 13.6, ts)));
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(neutralPlate(), 0, 0); out.restore();
    const sky = smooth(12.0, 13.4, ts) * (1 - smooth(21.5, 24.5, ts)), gOn = 0.9 * smooth(8.4, 11.5, ts) * (1 - pp) * (1 - 0.7 * sky), xp = (ts - 1 / 48 - 49.15) / (TEND - 49.15), Vp = viewAt(ts - 1 / 48, eo(xp) * ss(xp / 0.3), zk);
    const tpw = ts > 3.6 ? tipAt(ts) : CUR, t0 = X(tpw), moving = ts > 3.6 && tipS(ts + 0.03) - tipS(ts) > 0.01;
    if (ts > 3.6) { const gk = gv * (1 - smooth(12.8, 13.6, ts)) + 0.3 * smooth(21.6, 23, ts) * (1 - smooth(46.6, 47.4, ts)), pl = [lerp(960, t0[0], gk), lerp(540, t0[1], gk), 1250 - 350 * gk]; ground(out, V, gOn * (1 + 0.5 * gk), pl, Vp); // the plate's surface travels with the view, lit most where the tip is
      if (gk > 0.01) { const lg = out.createRadialGradient(t0[0], t0[1], 0, t0[0], t0[1], 560); lg.addColorStop(0, `rgba(150,104,58,${0.26 * gk})`); lg.addColorStop(0.4, `rgba(120,80,46,${0.1 * gk})`); lg.addColorStop(1, 'rgba(90,60,40,0)'); out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = lg; out.fillRect(0, 0, DW, DH); out.restore(); } }
    else ground(out, V, gOn, [960, 540, 1250], Vp);
    { const dk = 1 - smooth(2.2, 5.4, ts); if (dk > 0) { const cp = X(CUR), g = out.createRadialGradient(cp[0], cp[1], 0, cp[0], cp[1], 700); // darkness, but for a pool of light on the plate where the cursor waits
        g.addColorStop(0, `rgba(0,0,0,${0.3 * dk})`); g.addColorStop(0.4, `rgba(0,0,0,${0.78 * dk})`); g.addColorStop(1, `rgba(0,0,0,${dk})`); out.fillStyle = g; out.fillRect(0, 0, DW, DH);
        const on = ts >= 2.64 || (ts % 0.88) < 0.5, lg = out.createRadialGradient(cp[0], cp[1], 0, cp[0], cp[1], 520); lg.addColorStop(0, `rgba(150,104,58,${(on ? 0.2 : 0.11) * dk})`); lg.addColorStop(0.35, `rgba(120,80,46,${(on ? 0.09 : 0.05) * dk})`); lg.addColorStop(1, 'rgba(90,60,40,0)');
        out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = lg; out.fillRect(0, 0, DW, DH); out.restore(); } }
    { const fa = smooth(10.9, 13.2, ts) * (1 - smooth(22.3, 25.5, ts)); if (fa > 0.003) { out.save(); out.globalCompositeOperation = 'lighter'; out.globalAlpha = 0.95 * fa; out.translate(960 - 0.05 * (V.cx - 956), 540 - 0.05 * (V.cy - 330)); out.scale(1.14, 1.14); out.drawImage(farC, -960, -540, DW, DH); out.restore(); } } // the far field of stars
    const appA = smooth(7.9, 8.9, ts);
    if (appA > 0 && ts < 13.2) { const a = X([PX - 184.5, PY - 400]); out.save(); out.beginPath(); out.roundRect(a[0], a[1], 369 * V.z, 800 * V.z, 46 * V.z); out.clip(); out.globalAlpha = appA; out.imageSmoothingQuality = 'high'; out.drawImage(APPC, a[0], a[1], 369 * V.z, 800 * V.z); out.restore(); } // "the app"
    // the small copy: all of verse 1 again, drawn by the phone in a second and a half. As it is drawn the large one loses its light
    const q = clamp((ts - TM0) / TMD), tau = q >= 1 ? 47 : lerp(21.4, 46.7, q), dimQ = smooth(0.04, 0.85, q), VM = { cx: 960, cy: 540, z: MSC * V.z, ox: (MC[0] - V.cx) * V.z + V.ox, oy: (MC[1] - V.cy) * V.z + V.oy };
    if (ts > 12.6 && ts < 24) star(out, ts, V);
    if (ts > RF0) { bust(out, 0, V, ts, 1); bust(out, 1, V, ts, fo); }
    if (ts > 22.5) { const al = fo * lerp(1, 0.4, dimQ); for (const o of OBJ) if (o.lay === NA) drawObj(out, o, ts, V, al); for (const o of OBJ) if (o.lay === NB) drawObj(out, o, ts, V, al); }
    dustDraw(out, ts, V);
    const mclip = c => { const a = [(MC[0] - MW / 2 - V.cx) * V.z + V.ox, (MC[1] - MH / 2 - V.cy) * V.z + V.oy]; c.beginPath(); c.roundRect(a[0], a[1], MW * V.z, MH * V.z, 16 * V.z); c.clip(); };
    if (ts > 46.6) { const on = smooth(46.7, 47.05, ts) * fo; out.save(); mclip(out); out.fillStyle = `rgba(7,7,10,${0.92 * on})`; out.fillRect(0, 0, DW, DH); const c = X(MC), g = out.createRadialGradient(c[0], c[1], 0, c[0], c[1], MW * 0.62 * V.z); g.addColorStop(0, `rgba(120,150,210,${0.1 * on})`); g.addColorStop(1, 'rgba(120,150,210,0.02)'); out.globalCompositeOperation = 'lighter'; out.fillStyle = g; out.fillRect(0, 0, DW, DH); out.globalCompositeOperation = 'source-over';
      if (q > 0) { const ba = fo * smooth(0.0, 0.16, q); fig(out, 0, VM, ba); fig(out, 1, VM, ba); for (const o of OBJ) if (o.lay === NA) drawObj(out, o, tau, VM, fo); for (const o of OBJ) if (o.lay === NB) drawObj(out, o, tau, VM, fo); }
      out.restore(); }
    // the lines
    if (ts < 13.2) { phoneLines(Lo, ts, V, 0); if (appA < 1) { const [li, Li] = mkD(); phoneLines(Li, ts, V, 1); Lo.save(); Lo.setTransform(1, 0, 0, 1, 0, 0); Lo.globalAlpha = 1 - appA; Lo.drawImage(li, 0, 0); Lo.restore(); } }
    const pr = drawPrim(Lo, L, ts, V, pwv, 1 - appA);
    if (ts > 46.45) { // the small phone's own outline, its notch and button; then, inside it, the floor, her outline and the cursor that draws
      // once the tip has come round (47.0 s) the outline is closed: the tip's index stops one step short of the path's end, which left a gap in the ring
      const n = tipAt(ts)[2], shut = ts >= 46.999, e = shut ? IDX.q1 : Math.min(n, IDX.q1), o = []; for (let i = IDX.q0; i <= e; i++) o.push([PTH[i][0], PTH[i][1], 2.4]); if (shut) for (let i = IDX.q0 + 1; i <= IDX.q0 + 3; i++) o.push([PTH[i][0], PTH[i][1], 2.4]); tf(Lm, V); if (o.length > 1) ribbon(Lm, o, '#D9B36A');
      const dn = smooth(46.95, 47.2, ts); if (dn > 0) { Lm.globalAlpha = dn; Lm.strokeStyle = '#C9A05A'; Lm.lineWidth = 1.1; Lm.beginPath(); Lm.roundRect(MC[0] - MW / 2 - 13, MC[1] - MH / 2 - 13, MW + 26, MH + 26, 30); Lm.stroke(); Lm.beginPath(); Lm.roundRect(MC[0] - MW / 2 - 4.6, MC[1] - 18, 3, 36, 1.5); Lm.stroke(); Lm.beginPath(); Lm.roundRect(MC[0] - 26, MC[1] - MH / 2 - 16.6, 38, 2.6, 1.3); Lm.stroke(); Lm.globalAlpha = 1; }
      Lm.restore();
      if (q > 0) { Lm.save(); mclip(Lm); tf(Lm, VM); floorLine(Lm, tau, VM, 1.5); const tq = tipAt(tau); herLine(Lm, tau, tq[2], 1.5 / VM.z); Lm.restore(); Lm.restore(); }
      if ((q > 0 && q < 1) || (q <= 0 && ts > 46.98 && ((ts - 46.98) % 0.3) < 0.18)) { const tq = q > 0 ? tipAt(tau) : [960, 540], c = [(tq[0] - 960) * VM.z + VM.ox, (tq[1] - 540) * VM.z + VM.oy], hh = 5 * Math.sqrt(V.z); Lm.save(); mclip(Lm); ribbon(Lm, [[c[0], c[1] - hh, 2.2], [c[0], c[1] + hh, 2.2]], '#F3E3BE'); Lm.restore(); if (q > 0) tips.push([c[0], c[1], 0.7]); } }
    L.save(); L.setTransform(1, 0, 0, 1, 0, 0); L.globalAlpha = fo * lerp(1, 0.4, dimQ); L.drawImage(lo, 0, 0); L.globalAlpha = fo; L.drawImage(lm, 0, 0); L.restore();
    const w1 = smooth(8.9, 12.5, ts), bp = beatPulse(ts) * gv, rk = rake(ts, { amp: w1 }), shS = (u, v) => 0.1 + 1.15 * Math.exp(-(((u - 1240) / 640) ** 2 + ((v - 450) / 500) ** 2)) + 0.3 * Math.exp(-(((u - 640) / 420) ** 2 + ((v - 330) / 330) ** 2));
    rk.paint(out);
    const sheen = (u, v) => { const a = (0.55 + 0.7 * Math.exp(-(((u - 960) / 800) ** 2 + ((v - 540) / 520) ** 2))) * (1 + rk.f(u, v)); return pp > 0 ? lerp(a, shS(u, v), pp) : a; };
    const az = lerp(-2.2, -0.55, w1) + azDrift(ts) * w1;
    inlay(out, lc, relief(lc, { sheen, az, glintLo: lerp(lerp(0.5, 0.34, w1), 0.22, pp), glintHi: lerp(1.3, 1.45, w1) + 0.3 * bp, specCol: [255, lerp(240, 226, w1), lerp(205, 168, w1)] }), { bloom: [lerp(0.24, 0.3, w1) + 0.1 * bp, lerp(0.3, 0.36, w1) + 0.06 * bp], az });
    if (ts > TB - 0.2 && ts < TB + 1.2) { const c = X([SX, SY]), a = Math.exp(-Math.abs(ts - TB) / (ts < TB ? 0.06 : 0.2)), g = out.createRadialGradient(c[0], c[1], 0, c[0], c[1], 1500); g.addColorStop(0, `rgba(255,240,214,${0.5 * a})`); g.addColorStop(0.5, `rgba(200,210,240,${0.16 * a})`); g.addColorStop(1, 'rgba(160,180,230,0)'); out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = g; out.fillRect(0, 0, DW, DH); out.restore(); } // the burst lights the whole plate for a moment
    let tp = [960, 540];
    if (pr.bar) { halo(out, pr.bar.map(X), 1); sparks(out, [[...X(CUR), 0.5]], 60, '255,214,150'); }
    else if (pr.tip) { tp = X(pr.tip); const back = ts < 10.75 ? Math.round(lerp(600, 40, appA)) : 60, n0 = Math.max(ts < 10.75 ? 0 : IDX.a2, pr.n - back), tr = []; for (let i = n0; i <= pr.n; i += ts < 10.75 ? 4 : 2) { const p = X(PTH[i]); if (p[0] > -200 && p[0] < 2120 && p[1] > -200 && p[1] < 1280) tr.push(p); } tr.push(tp);
      if (ts < 10.75 || moving) halo(out, tr, lerp(0.6, 0.45 + 0.25 * gq, w1) * (1 - pp) * (1 - smooth(46.9, 47.1, ts))); if (moving) tips.push([tp[0], tp[1], 0.95]); }
    else tp = X(CUR);
    sparks(out, tips, 13 + 9 * gq + 12 * bp * gq);
    const tl = lerp(tl0, 0.12, pp), yw = lerp(yw0, -0.11, pp), rl = lerp(rl0, 0.01, pp), kc = kC(ts), fc = 10 * pp, rg = lerp(560, 430, gq), fw = Math.max(smooth(12.3, 13.2, ts), 0), fpt = [lerp(tp[0], 960, fw), lerp(tp[1], 540, fw)];
    const cam = camera(oc, { tilt: tl, yaw: yw, roll: rl, zoom: Math.exp(lerp(Math.log(zc0), Math.log(1.38), pp)), cx: lerp(960, 1110, pp), cy: lerp(540, 422, pp), focus: fc, range: rg, maxBlur: lerp(9, 12, gq),
      coc: (u, v, d) => Math.max(kc * smooth(380, 1100, Math.hypot(u - fpt[0], v - fpt[1])), Math.abs(d - fc) / rg), bgColor: [9, 8, 10] });
    finish(cam, { vig: lerp(0.8, 0.82, pp), vcx: lerp(960, 1100, pp), vcy: lerp(540, 520, pp), seed: F0 + f });
    return cam;
  };
  return { init, frame, T0, F0, FPS, DUR, frames: FE };
})();
