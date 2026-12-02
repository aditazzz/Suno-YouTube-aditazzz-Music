// Sixth cut (Dec 1, 2026): the world of the bridge, with the fraying of the fourth cut. Written by make_bridge6.py from
// f_bridge5.js (B5), which is not touched and is still what the scene after this one uses.
// Adita on the fifth cut: "I liked the dramatic way the hammock frayed before more right now the fraying is very subtle.
// Can you keep the fraying the way it was but maybe keep some of the green sprouting too. The scene just isn't dramatic
// enough and the old fraying was stunning."
//   she lies curled on her side in the net, asleep, and breathes; the hammock sways; her hair hangs over its edge
//   the net is made of threads. They are pulled taut and hum; the far side is drawn in toward her; her breath quickens
//   seven threads snap on the beats ("Not one damn thing I clung to stayed")
//   then every thread lets go ("The tighter I held, the more it frayed"): each parts into fibres that stream across the
//   whole frame, over her and under her, and turn from gold to green; she is the still centre, and breathes out
//   after the release the gold line becomes the vine, and it flourishes over her ("But it wasn't life it took from me")
//   the ring and the ropes fall away; the gold line holds her "like a really well fit mattress"; what let go comes back
//   under her; the gold tree grows (no sheet of paper, no rectangle)
// Coordinates: as in the fifth cut. Needs rest, wonder, a_look5 and what they need.
const B6 = (() => {
  const L = [0.45, -0.55, 0.7], AT = [520, 650], SCF = 1.5, Pg = fuPage(AT, SCF), PG = pts => pts.map(Pg);
  const RL = [-40, 150], RR = [1800, 240], ROPE_R = [1990, 150], ROPE_L = [-230, 60], U1 = 0.93, U0 = 0.1, hold = HOLD.map(Pg);
  const HV = { z: 0.6, cx: 960 - 4 / 0.6, cy: 540 + 46 / 0.6 }, Hp = p => [(p[0] - 960) / HV.z + HV.cx, (p[1] - 540) / HV.z + HV.cy]; // the held frame's page -> the plate
  const NRC = [RL, [113, 322], [267, 493], ...hold, [1600, 553], [1700, 397], RR]; // the near rim of the hammock: the gold line
  const FRC = [RL, [150, 322], [300, 420], [520, 404], [760, 388], [1000, 390], [1200, 392], [1400, 398], [1560, 372], [1700, 306], RR]; // its far rim
  const LINEC = [...[[-220, 448], [40, 474], [280, 512], [470, 548]].map(Hp), ...hold, ...[[1390, 566], [1560, 520], [1760, 478], [2140, 420]].map(Hp)]; // the line that holds her, once the hammock is gone
  // when the net gives (the fourth cut's times): seven threads snap one by one on the beats while it is still held tight,
  // then all the rest go in a cascade, then the far cord and the cords of the ring
  const EARLY = [139.41, 140.5, 141.04, 141.59, 142.13, 142.41, 142.69], CAS0 = 142.95, CASD = 3.3;
  const CORDT = { 1: 146.78, 3: 147.05, 4: 147.33, 6: 147.61, 8: 147.87 }, FART = 146.52; // the ring cords that part, and the far cord
  // the net: NTH threads, each a zigzag between the far rim (t = 1) and the gold line (t = -1). 22 of them with 104 / 22
  // turns are the diamond mesh of the look frames, line for line. A thread is NF fibres (CORE is the one seen while it holds)
  const NTH = 22, KZ = 104 / 22, NF = 7, CORE = 3, STEPS = 520;
  const tri = u => Math.asin(0.965 * Math.sin(TAU * u)) / Math.asin(0.965);
  const colAt = f => f < 0.5 ? mix('#C48E52', '#B9B08A', f * 2) : mix('#B9B08A', '#8FE0BE', (f - 0.5) * 2); // what lets go turns from gold to green
  const WB = [126.8, 127.34, 127.9, 128.45, 128.99];
  const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); }, eo = x => { x = clamp(x); return 1 - (1 - x) ** 3; }, eo2 = x => { x = clamp(x); return 1 - (1 - x) * (1 - x); };
  const hash = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const setV = (x, V) => x.setTransform(S * V.z, 0, 0, S * V.z, S * (960 - V.cx * V.z), S * (540 - V.cy * V.z));
  const mkP = V => { const P = cloisonne(); setV(P.cx, V); setV(P.lx, V); return P; };
  const cumLen = A => { const c = [0]; for (let i = 1; i < A.length; i++) c.push(c[i - 1] + Math.hypot(A[i][0] - A[i - 1][0], A[i][1] - A[i - 1][1])); return c; };
  const nearest = (A, p) => { let b = 0, bd = 1e18; for (let i = 0; i < A.length; i++) { const d = (A[i][0] - p[0]) ** 2 + (A[i][1] - p[1]) ** 2; if (d < bd) { bd = d; b = i; } } return b; };

  // ---- the gold line as one row of points with a fixed spacing: NT points of tail to the left of her (index NT-1 is
  // where the line reaches her head), NM points under her, NT points of tail beyond her feet. A point keeps its index
  // whatever the line does, so a leaf stays where it grew when the ropes let go and the line settles.
  const DS = 6, NT = 246; let NM, TL0, TL1, TR0, TR1, MID, iH0, iH1, NN, restPts, uIdx, iRL, iU1;
  const tailS = (T) => { const c = cumLen(T), e = T.length - 1, o = []; let j = 0;
    for (let k = 0; k < NT; k++) { const d = k * DS;
      if (d >= c[e]) { const p = T[e - 4], q = T[e], l = Math.hypot(q[0] - p[0], q[1] - p[1]); o.push([q[0] + (q[0] - p[0]) / l * (d - c[e]), q[1] + (q[1] - p[1]) / l * (d - c[e])]); continue; }
      while (c[j + 1] < d) j++; const t = (d - c[j]) / (c[j + 1] - c[j]); o.push([lerp(T[j][0], T[j + 1][0], t), lerp(T[j][1], T[j + 1][1], t)]); }
    return o; };
  const initLine = () => {
    const split = C => { const D = resample(crSample(C, 14), 3000), a = nearest(D, hold[0]), b = nearest(D, hold[hold.length - 1]); return { left: D.slice(0, a + 1).reverse(), mid: D.slice(a, b + 1), right: D.slice(b) }; };
    const A0 = split(NRC), A1 = split(LINEC), lm = cumLen(A0.mid), Lmid = lm[lm.length - 1], Ll = cumLen(A0.left).pop(), Lr = cumLen(A0.right).pop();
    NM = Math.round(Lmid / DS) + 1; MID = resample(A0.mid, NM); TL0 = tailS(A0.left); TL1 = tailS(A1.left); TR0 = tailS(A0.right); TR1 = tailS(A1.right);
    iH0 = NT - 1; iH1 = iH0 + NM - 1; NN = iH1 + NT; const Ltot = Ll + Lmid + Lr, dm = Lmid / (NM - 1);
    iRL = iH0 - Ll / DS; // where the left ring was
    uIdx = u => { const s = u * Ltot; return s <= Ll ? iRL + s / DS : s <= Ll + Lmid ? iH0 + (s - Ll) / dm : iH1 + (s - Ll - Lmid) / DS; }; // a place on the rim as the look frames count it (0 at the left ring, 1 at the right) -> index
    iU1 = uIdx(U1); restPts = linePts(0, null);
  };
  // how much a point of the hammock moves with her: nothing at the rings, fully where she lies
  const wOf = x => smooth(-40, 400, x) * (1 - smooth(1489, 1800, x));
  // the line at morph m (0 the rim of the hammock, 1 the line that holds her), moved by D = { x, y } (the sway)
  function linePts(m, D) {
    const o = new Array(NN), put = (i, a, b) => { let x = lerp(a[0], b[0], m), y = lerp(a[1], b[1], m); if (D) { const w = lerp(wOf(a[0]), 1, m); x += D.x * w; y += D.y * w; } o[i] = [x, y]; };
    for (let k = 0; k < NT; k++) { put(iH0 - k, TL0[k], TL1[k]); put(iH1 + k, TR0[k], TR1[k]); }
    for (let k = 1; k < NM - 1; k++) put(iH0 + k, MID[k], MID[k]);
    return o;
  }
  const atI = (A, i) => { i = clamp(i, 0, A.length - 1.001); const j = i | 0, t = i - j; return [lerp(A[j][0], A[j + 1][0], t), lerp(A[j][1], A[j + 1][1], t)]; };
  const angI = (A, i) => { const a = atI(A, i - 1.5), b = atI(A, i + 1.5); return Math.atan2(b[1] - a[1], b[0] - a[0]); };
  const seg = (A, i0, i1, w) => { const o = []; i0 = clamp(i0, 0, A.length - 1); i1 = clamp(i1, 0, A.length - 1); if (i1 - i0 < 0.01) return o; o.push([...atI(A, i0), w]); for (let i = Math.ceil(i0 + 1e-6); i < i1; i++) o.push([A[i][0], A[i][1], w]); o.push([...atI(A, i1), w]); return o; };

  // ---- what grows: every leaf, shoot and tendril of the look frames, with the random numbers drawn in the same order,
  // so that fully grown they are those pictures. g: 0 not there yet .. 1 as in the look frame
  const leafSpec = (r, colored, cols = VINEC) => (r() < colored ? cols[(r() * cols.length) | 0] : null);
  const drawLeaf = (P, q, an, len, wid, col, g, a = 1) => { if (g < 0.04) return; const k = Math.sqrt(g), b = [q[0] + Math.cos(an) * 5 * k, q[1] + Math.sin(an) * 5 * k]; P.line([[q[0], q[1], 1.4 * k], [b[0], b[1], 1.1 * k]], PRIMARY, a);
    if (col) petalCell(P, b[0], b[1], an, len * g, wid, col, { wire: 1.1, light: 0.18, dark: 0.42, a }); else leafInk(P, b[0], b[1], an, len * g, wid, { a }); };
  // a shoot: the same as vineShoot (a_look5.js), kept as numbers. Its stem is drawn on from its root; a pair of leaves
  // opens as the tip of the stem passes it; the tendril at its tip comes last
  const mkShoot = (guide, { n = 7, len = 60, wid = 0.34, seed = 1, w0 = 3.6, w1 = 1.2, colored = 0.7, t0 = 0.14, curl = 1, spread = 0.95, t = [0, 1], breath = 0 } = {}) => {
    const r = rng(seed), lv = [];
    for (let i = 0; i < n; i++) { const u = lerp(t0, 0.96, (i + 0.5) / n), l = len * (1 - 0.55 * u) * (0.85 + 0.3 * r());
      for (const sg of [1, -1]) { const da = sg * (spread + 0.3 * (r() - 0.5)), ll = l * (0.88 + 0.24 * r()); lv.push({ u, da, len: ll, col: leafSpec(r, colored) }); } }
    return { guide, lv, tl: curl ? 54 + 40 * r() : 0, curl, seed, w0, w1, wid, t, breath };
  };
  const drawShoot = (P, sh, g, off, a = 1) => { if (g <= 0.005) return;
    const sm = crSample(off ? sh.guide.map(off) : sh.guide, 18), m = sm.length, full = sm.map((q, i) => [q[0], q[1], lerp(sh.w0, sh.w1, i / (m - 1))]), gs = clamp(g * 1.18), [st] = drawOn(full, gs);
    if (st.length > 1) { const e = st.length - 1; st[e] = [st[e][0], st[e][1], st[e][2] * (gs < 1 ? 0.5 : 1)]; P.line(st, PRIMARY, a); }
    for (const lf of sh.lv) { const lg = eo(clamp((g * 1.18 - lf.u * 0.92) / 0.24)); if (lg < 0.04) continue; const k = Math.min(m - 2, (lf.u * (m - 1)) | 0), q = sm[k], d = Math.atan2(sm[k + 1][1] - q[1], sm[k + 1][0] - q[0]); drawLeaf(P, q, d + lf.da, lf.len, sh.wid, lf.col, lg, a); }
    const tg = clamp((g - 0.84) / 0.16); if (sh.tl && tg > 0.02) { const e = sm[m - 1], d = Math.atan2(e[1] - sm[m - 3][1], e[0] - sm[m - 3][0]); tendril(P, e[0], e[1], d, sh.tl * eo(tg), { curl: sh.curl, buds: null, seed: sh.seed, w: sh.w1, a }); }
  };
  const growT = (ts, [a, b]) => ss((ts - a) / (b - a));
  let LIANA, BEHIND, FRONT, LVB, LVN, TEND, TREE, bodyC, hairC, bodyH, FR0, lightC, ENV, TH, POPS, BRT;
  const initGrow = () => {
    LIANA = []; // (the fifth cut's three lianas from above are gone: she asked to keep some of the green sprouting)
    BEHIND = [ // behind her: it arches over her head and over her legs, and climbs both ends
      mkShoot(PG([[-64, 10], [-116, -56], [-110, -132], [-58, -176], [18, -192], [92, -184], [146, -170], [182, -150]]), { n: 13, len: 70, seed: 11, w0: 4.6, t0: 0.2, t: [145.2, 149.0] }),
      mkShoot(PG([[628, 46], [612, -44], [556, -126], [488, -176], [428, -198], [378, -204]]), { n: 11, len: 72, seed: 12, w0: 4.6, curl: -1, t: [145.5, 149.2] }),
      mkShoot(PG([[-90, 14], [-170, -30], [-236, -110], [-250, -196]]), { n: 6, len: 60, seed: 14, w0: 3.6, curl: -1, t: [144.8, 148.2] }),
      mkShoot(PG([[660, 26], [716, -40], [744, -124], [730, -200]]), { n: 6, len: 58, seed: 15, w0: 3.6, t: [145.0, 148.4] })];
    FRONT = [ // in front of her: a shoot over her waist, one over her shins, a small one between
      mkShoot(PG([[236, 9], [262, -24], [286, -74], [297, -118], [285, -152], [257, -172]]), { n: 7, len: 52, seed: 21, w0: 3.8, t: [146.6, 149.2], breath: 1 }),
      mkShoot(PG([[420, 76], [444, 40], [464, -2], [496, -30], [536, -38]]), { n: 6, len: 44, seed: 22, w0: 3.4, curl: -1, t: [147.0, 149.4] }),
      mkShoot(PG([[350, 80], [372, 48], [398, 30], [428, 26]]), { n: 3, len: 38, seed: 23, w0: 3, curl: 1, t: [147.4, 149.6] })];
    const rimX = k => atI(restPts, uIdx(U1 * k / 220))[0];
    { LVB = []; const r = rng(5); // the leaves that come up under her like bedding (behind her)
      for (let i = 0; i < 38; i++) { const k = Math.round(lerp(60, 184, (i + r()) / 38)), an = -Math.PI / 2 + (r() - 0.5) * 1.7, len = (40 + 32 * r()) * (k > 160 ? 0.72 : 1), x = rimX(k); if (x > Pg([-76, 0])[0] && x < Pg([200, 0])[0]) continue;
        LVB.push({ x, i: uIdx(U1 * k / 220), an, len, col: leafSpec(r, 0.85), t: 144.9 + 2.8 * (1 - Math.abs(k - 122) / 62) + 0.5 * hash(i) }); } }
    { const fa = Pg([484, 0])[0], fb = Pg([626, 0])[0]; LVB = LVB.filter(lf => !(lf.x > fa && lf.x < fb)); } // not behind her feet
    { LVN = []; const r = rng(8); // the leaves of the line itself (in front of her)
      for (let i = 0; i < 34; i++) { const k = Math.round(lerp(8, 214, (i + r() * 0.8) / 34)), x = rimX(k), up = k > 60 && k < 200 ? 0.25 : 0.5, sg = r() < up && !(x > Pg([462, 0])[0] && x < Pg([616, 0])[0]) && !(x > Pg([-80, 0])[0] && x < Pg([176, 0])[0]) ? -1 : 1; if (x > Pg([-72, 0])[0] && x < Pg([12, 0])[0]) continue;
        const da = sg * Math.PI / 2 + (r() - 0.5) * 1.0, len = 28 + 26 * r(); LVN.push({ i: uIdx(U1 * k / 220), da, len, col: leafSpec(r, 0.6), t: 144.6 + 3.2 * (1 - Math.abs(k - 111) / 103) + 0.5 * hash(i + 50) }); } }
    TEND = [[52, 80, 1, 3], [112, 70, -1, 5], [150, 90, 1, 7], [196, 76, -1, 9]].map(([k, len, c, sd], j) => ({ i: uIdx(U1 * k / 220), len, c, sd, t: [146.6 + 0.35 * j, 148.6 + 0.25 * j] }));
    // the tree of the held frame: recorded once as it is drawn there (goldBranch, the same seed), then drawn on branch by branch
    { TREE = []; const r = rng(41), line = curvePts([[-220, 448], [40, 474], [280, 512], [470, 548], ...HOLD.map(fuPage([700, 560], 0.9)), [1390, 566], [1560, 520], [1760, 478], [2140, 420]], 0, 1, 6, 420), N = line.length, iAt = x => { let i = 0; while (i < N - 1 && line[i][0] < x) i++; return i; };
      const orig = goldBranch; let cur = null, dep = 0;
      const rec = { line(pts, col, a) { cur.items.push({ kind: 'line', pts, col, a, dep }); }, cell(...args) { cur.items.push({ kind: 'cell', args, dep }); } };
      goldBranch = (P, x, y, ang, len, w, depth, rr, o) => { const d0 = dep; dep = depth; orig(P, x, y, ang, len, w, depth, rr, o); dep = d0; }; // (the branch calls itself by this name: every fork is recorded with its depth)
      try { let j = 0;
        for (const [x, up, len, lf] of [[90, 1, 250, 0], [250, -1, 210, 0], [380, 1, 230, 0.6], [520, -1, 150, 0], [1330, -1, 160, 0], [1430, 1, 240, 0.7], [1560, -1, 220, 0], [1690, 1, 250, 0], [1840, -1, 200, 0], [760, -1, 150, 0], [1010, -1, 170, 0], [1180, -1, 140, 0]]) {
          const i = iAt(x), q = line[i], d = Math.atan2(line[i + 1][1] - q[1], line[i + 1][0] - q[0]), under = x > 560 && x < 1300; cur = { items: [], under, at: [q[0], q[1]], idx: nearest(restLine1(), Hp(q)), j: j++ };
          goldBranch(rec, q[0], q[1] + (under ? 62 : 0), under ? d + Math.PI / 2 + 0.7 * (r() - 0.5) : d - up * (0.75 + 0.5 * r()) * (x < 900 ? -1 : 1) + (x < 900 ? Math.PI : 0), under ? len * 0.8 : len, under ? 2.6 : 4.6, 0, r, { leafy: lf });
          TREE.push(cur); }
      } finally { goldBranch = orig; }
      // outward from her on both sides ("And underneath the architecture"), then the roots under her ("Underneath the name and face")
      // (the roots under her wait for the bed: they hang from its lowest line, and would float without it)
      const order = [3, 4, 2, 5, 1, 6, 0, 7, 8]; order.forEach((j, q) => { TREE[j].t = 148.7 + 0.2 * q; TREE[j].d = 2.0; }); [9, 10, 11].forEach((j, q) => { TREE[j].t = 149.9 + 0.15 * q; TREE[j].d = 1.6; });
    }
  };
  let _l1 = null; const restLine1 = () => _l1 || (_l1 = linePts(1, null));
  // ---- her: drawn once, exactly as in the look frames (restFigure), as two layers: her body, and her hair (which lies over
  // the near side of the hammock). She breathes: her chest and the arm that lies across it rise and fall, from what she
  // lies on. Her hair hangs over the edge and swings a little behind the hammock's sway.
  const initFig = () => {
    const [bc, bx] = mkD(); try { restFigure(bx, { at: AT, sc: SCF, L, net: () => { throw 'body'; } }); } catch (e) { if (e !== 'body') throw e; } bodyC = bc;
    const [hc, hx] = mkD(); restFigure(hx, { at: AT, sc: SCF, L, ground: 0, net: () => { hx.save(); hx.setTransform(1, 0, 0, 1, 0, 0); hx.clearRect(0, 0, W, H); hx.restore(); } }); hairC = hc;
    bodyH = heightField(bodyC, { blur: 22, gain: 1 });
    // her outline (body and hair) as a top and a bottom edge per column, so that what lets go can be led over or under her
    { const [mc, mx] = mk(DW, DH); mx.imageSmoothingQuality = 'high'; mx.drawImage(bodyC, 0, 0, DW, DH); mx.drawImage(hairC, 0, 0, DW, DH);
      const px = mx.getImageData(0, 0, DW, DH).data, top = new Float32Array(DW).fill(NaN), bot = new Float32Array(DW).fill(NaN); let x0 = -1, x1 = -1;
      for (let x = 0; x < DW; x++) { let a = -1, b = -1; for (let y = 0; y < DH; y += 2) if (px[(y * DW + x) * 4 + 3] > 60) { if (a < 0) a = y; b = y; } if (a >= 0) { top[x] = a; bot[x] = b; if (x0 < 0) x0 = x; x1 = x; } }
      for (let x = 0; x < DW; x++) if (isNaN(top[x])) { const k = clamp(x, x0, x1); top[x] = top[k]; bot[x] = bot[k]; }
      const widen = (a, f) => { const o = new Float32Array(DW), o2 = new Float32Array(DW), r = 120; for (let x = 0; x < DW; x++) { let v = a[x]; for (let j = Math.max(0, x - r); j <= Math.min(DW - 1, x + r); j++) v = f(v, a[j]); o[x] = v; } for (let x = 0; x < DW; x++) { let acc = 0, n = 0; for (let j = Math.max(0, x - r); j <= Math.min(DW - 1, x + r); j++) { acc += o[j]; n++; } o2[x] = acc / n; } return o2; };
      ENV = { x0, x1, top: widen(top, Math.min), bot: widen(bot, Math.max) }; }
  };
  const holdY = xu => { let i = 1; while (i < HOLD.length - 1 && HOLD[i][0] < xu) i++; return lerp(HOLD[i - 1][1], HOLD[i][1], clamp((xu - HOLD[i - 1][0]) / (HOLD[i][0] - HOLD[i - 1][0]))); };
  const brW = xu => smooth(105, 165, xu) * (1 - 0.78 * smooth(240, 365, xu)) * (1 - smooth(365, 432, xu)), BR = 0.032; // where she breathes, and how much
  // her breath: slow while she rests; quicker and shallower as the net is pulled tight; when it has let go, one long deep breath
  const brShape = p => { p = ((p % 1) + 1) % 1; return p < 0.42 ? ss(p / 0.42) : 1 - ss((p - 0.42) / 0.58); };
  const breathAt = ts => { const i = clamp((ts - 126) * 48, 0, BRT.length - 1.001), j = i | 0, ph = lerp(BRT[j], BRT[j + 1], i - j), Tg = Tn0(ts) * (1 - relAt(ts)), deep = smooth(144.6, 146.4, ts) * (1 - smooth(149.4, 151.6, ts));
    return brShape(ph) * (lerp(1, 0.6, Tg) + 0.7 * deep); };
  const bodyNow = br => { const [c, x] = mk(), xa = Math.floor((AT[0] + 100 * SCF) * S), xb = Math.ceil((AT[0] + 434 * SCF) * S);
    x.drawImage(bodyC, 0, 0, xa, H, 0, 0, xa, H); x.drawImage(bodyC, xb, 0, W - xb, H, xb, 0, W - xb, H);
    for (let px = xa; px < xb; px += 2) { const xu = ((px + 1) / S - AT[0]) / SCF, s = 1 + BR * brW(xu) * br, yb = (AT[1] + holdY(xu) * SCF) * S; x.drawImage(bodyC, px, 0, 2, H, px, yb * (1 - s), 2, H * s); }
    return c; };
  const hairNow = hs => { if (Math.abs(hs) < 0.05) return hairC; const [c, x] = mk(), x0 = Math.floor((AT[0] - 66 * SCF) * S), x1 = Math.ceil((AT[0] - 4 * SCF) * S), y0 = Math.floor((AT[1] + 2 * SCF) * S), y1 = Math.ceil((AT[1] + 74 * SCF) * S);
    x.drawImage(hairC, 0, 0); x.clearRect(x0 - 30, y0, x1 - x0 + 60, y1 - y0);
    x.drawImage(hairC, 0, y0, x0 - 30, y1 - y0, 0, y0, x0 - 30, y1 - y0); x.drawImage(hairC, x1 + 30, y0, W - x1 - 30, y1 - y0, x1 + 30, y0, W - x1 - 30, y1 - y0);
    for (let py = y0; py < y1; py++) { const v = (py - y0) / (y1 - y0), sh = hs * S * Math.pow(v, 1.3); x.drawImage(hairC, x0 - 30, py, x1 - x0 + 60, 1, x0 - 30 + sh, py, x1 - x0 + 60, 1); }
    return c; };

  // ---- the hammock: when it is woven, how hard it is pulled, when it tears, when it falls away ----
  const Tn0 = ts => 0.3 * smooth(130.6, 134.6, ts) + 0.7 * smooth(134.4, 141.8, ts); // how hard it is pulled. It never slackens: it gives
  const relAt = ts => smooth(143.2, 147.0, ts); // how much of it has let go
  const snapTimes = [...EARLY, FART, ...Object.values(CORDT)];
  const state = ts => {
    const fa = smooth(147.9, 150.2, ts), m = ss((ts - 148.3) / 2.4), T0 = Tn0(ts), rel = relAt(ts), T = T0 * (1 - rel), free = smooth(147.9, 151.0, ts), still = smooth(142.9, 144.3, ts);
    // she is shaken a little while it holds; from the moment it lets go she is still
    let jx = 0, jy = 0, kick = 0; for (const t of snapTimes) { const dt = ts - t; if (dt < 0 || dt > 3) continue; const J = t < 141 ? 3.2 : 5; jy += J * Math.exp(-dt / 0.32) * Math.sin(TAU * 2.1 * dt); jx += 0.5 * J * Math.exp(-dt / 0.45) * Math.sin(TAU * 1.3 * dt + 1); kick += Math.exp(-dt / 0.12); }
    if (POPS) for (const t of POPS) { const dt = ts - t; if (t >= CAS0 && dt >= 0 && dt < 1) kick += 0.3 * Math.exp(-dt / 0.12); }
    let sink = 7.85 * smooth(CAS0, 146.6, ts); for (const t of EARLY) sink += 0.45 * ss((ts - t) / 1.2); // (11 in all, as in the fifth cut: the held frame is the same)
    const A = lerp(lerp(13, 5, T0), 2.4, free), sw = t => A * Math.sin(TAU * 0.185 * t + 1.0), sh = (1 - free) * (1 - still);
    const D = { x: sw(ts) + jx * sh, y: 0.22 * A * Math.sin(TAU * 0.37 * ts + 0.6) - 9 * T + sink + jy * sh };
    const pb = 0.85 * smooth(142.9, 146.2, ts) * (1 - smooth(147.9, 150.4, ts)); // the dark turns to deep blue while it lets go
    return { ts, fa, m, T, T0, rel, D, kick: kick * (1 - free), lit: smooth(126.6, 129.6, ts), her: smooth(126.9, 129.2, ts), br: breathAt(ts), hs: (sw(ts - 0.4) - sw(ts)) * 1.15 + 1.2 * Math.sin(ts * 1.9) * (1 - free) - 0.6 * jx * sh,
      vine: smooth(144.4, 148.0, ts), liana: 0, bed: smooth(148.5, 150.3, ts), stains: 0, pb, warm: 1 - 0.6 * pb / 0.85 };
  };
  const END = () => ({ ...state(170), D: { x: 0, y: 0 }, hs: 0, kick: 0 }); // everything grown, nothing left of the hammock, the line at rest

  // ---- drawing. out: a full canvas in design units (mkD). V: the view of the plate ----
  // lead a freed fibre over her (side -1) or under her (side +1): a smooth, monotonic remap of its height, so that lines
  // flow round her like water round a stone. Nothing is torn and nothing piles up into an outline. -> [y, nearness 0..1]
  const clearHer = (x, y, k, side, m, D) => {
    const xe = x - D.x, w = smooth(ENV.x0 - 460, ENV.x0 + 60, xe) * smooth(ENV.x1 + 360, ENV.x1 - 40, xe); if (w <= 0 || k <= 0) return [y, 1];
    const xi = clamp(Math.round(xe), 0, DW - 1), Ws = 64, edge = (side < 0 ? ENV.top[xi] - m : ENV.bot[xi] + m) + D.y, hgt = side < 0 ? edge - y : y - edge;
    const h2 = Ws * Math.log1p(Math.exp(clamp(hgt / Ws, -30, 30))), yy = lerp(y, side < 0 ? edge - h2 : edge + h2, w * k);
    return [yy, lerp(1, smooth(10, 95, (side < 0 ? edge - yy : yy - edge) + m), w)];
  };
  // the far side: the net of threads, its rim, the ring and the ropes
  function far(out, V, st, cur) {
    const { ts, fa, T, T0, D, lit } = st; if (fa >= 0.995 || lit <= 0.002) return [];
    const [fc, fx] = mkV(V), dsp = p => { const w = wOf(p[0]); return [p[0] + D.x * w, p[1] + D.y * w]; }, FRd = FR0.map(dsp), sparks0 = [], tips = [];
    const atN = u => atI(cur, uIdx(clamp(u))), bw = x => smooth(300, 560, x) * smooth(1640, 1380, x);
    // pulled tight, the far side is drawn in toward her
    const atF = u => { const p = atI(FRd, clamp(u) * (FRd.length - 1)); if (T < 0.004) return p; const q = atN(u), k = 0.12 * T * bw(p[0]); return [lerp(p[0], q[0], k), lerp(p[1], q[1], k)]; };
    const pre = ts < 130, n = 104, du = (U1 - U0) / n, hum = 9 * Math.pow(T0, 1.5), hot = mix(WIRE, '#FFE6B4', 0.55 * T0 * T0), aB = (0.46 + 0.3 * T0) * lit;
    const emb = smooth(147.9, 150.9, ts), outUp = 1 - smooth(148.3, 149.9, ts), outDn = 1 - smooth(149.1, 150.6, ts), calm = 1 - 0.25 * st.vine, gone = 1 - smooth(0.55, 0.95, fa);
    if (outDn > 0.004) {
      const Fp = new Array(STEPS + 1), Np = new Array(STEPS + 1); for (let i = 0; i <= STEPS; i++) { const u = U0 + (i / STEPS) * (U1 - U0); Fp[i] = atF(u); Np[i] = atN(u); }
      const XA = (Fp[0][0] + Np[0][0]) / 2 - D.x, XB = (Fp[STEPS][0] + Np[STEPS][0]) / 2 - D.x;
      for (const th of TH) {
        const vis = pre ? 1.12 * eo2((ts - th.wb) / 0.85) : 9; if (vis <= 0) continue;
        const dt = ts - th.tr, pfT = smooth(th.tr - 3.4, th.tr - 0.15, ts), tS = tri(KZ * th.s0 + th.phase);
        if (dt >= 0 && dt < 0.6) { const i = Math.round(th.s0 * STEPS), v = (1 - tS) / 2; sparks0.push([lerp(Fp[i][0], Np[i][0], v), lerp(Fp[i][1], Np[i][1], v), Math.exp(-dt / 0.16)]); } // the flash where it parts
        for (let q = 0; q < NF + 2; q++) {
          // q below NF: the thread's fibres (CORE is the thread while it holds). The last two are the two extremes of a taut
          // thread's vibration, drawn faint: a string that hums looks like a spindle
          const ghost = q >= NF, gs = q === NF ? 1 : -1;
          if (ghost && (T0 < 0.2 || dt > 4)) continue;
          if (!ghost && q !== CORE && pfT <= 0) continue;
          const fb = th.fib[ghost ? CORE : q], s0 = th.s0 + (ghost || q === CORE ? 0 : fb.ds);
          const eb = fb.back ? smooth(0, 2.0, ts - 147.7 - fb.eb * 1.2) : 0, away = fb.back ? 1 : lerp(1, 0.25, emb), outK = (fb.side < 0 ? outUp : outDn) * calm; // which of them come back to her at the end, and when
          let run = [], lastF = 0, lastA = 1, prevS = -1;
          const flush = () => { if (run.length > 1) ribbon(fx, run, lastF > 0 ? mix(hot, colAt(lastF * (1 - 0.7 * eb)), smooth(0, 0.2, lastF)) : hot, lastA); run = []; };
          for (let i = 0; i <= STEPS; i++) {
            const s = i / STEPS; if (s > vis) break;
            const a = dt - Math.abs(s - s0) / th.v, fr = smooth(0, 1.5, a), ex = Math.max(0, a - 0.6);
            const pf = !ghost && q !== CORE && fr < 0.004 ? pfT * Math.exp(-(((s - s0) / 0.06) ** 2)) : 0; // before it gives, its fibres part where it will break
            if (ghost ? fr >= 0.004 : (q !== CORE && fr < 0.004 && pf < 0.04)) { flush(); prevS = -1; continue; }
            if (prevS >= 0 && (prevS - s0) * (s - s0) < 0 && fr > 0) { flush(); prevS = -1; } // the break
            const fade = fr > 0 ? lerp(1, smooth(fb.e0, fb.e0 + 0.05, s) * smooth(fb.e1, fb.e1 - 0.07, s), fr) : 1; if (fade < 0.02) { flush(); prevS = -1; continue; }
            const tw = tri(KZ * s + th.phase), v0 = (1 - (tw + fb.lane * 0.22 * pf)) / 2;
            let x = lerp(Fp[i][0], Np[i][0], v0), y = lerp(Fp[i][1], Np[i][1], v0), near = 1;
            y += (1 - fr) * hum * Math.sin(Math.PI * th.vm * s) * (ghost ? gs : Math.sin(TAU * th.vf * ts + th.vp));
            if (fr > 0) {
              // freed, the zigzag straightens into one long strand (longer than the hammock: it runs out of the frame both
              // ways), and its fibres leave in every direction round her
              const go = smooth(0, 0.5, a), su = s0 + (s - s0) * lerp(1, fb.K, fr), z = 2 * su - 1, tf = clamp(tS + fb.lane * 0.9 * fr, -1.25, 1.25);
              x = lerp(x, lerp(XA, XB, su) + D.x, go); y = lerp(y, 585 - 90 * z * z - tf * (150 - 40 * Math.min(z * z, 2)) + D.y, go);
              const d = (Math.pow(fr, 1.9) + 0.1 * ex) * fb.A * lerp(1, 0.16, eb), nk = lerp(1, 0.45, eb), cut = 70 * fr * Math.exp(-Math.abs(s - s0) / 0.05) * Math.sign(s - s0);
              x += Math.cos(fb.ang) * d + cut + Math.sin(s * 34 + fb.ph + ts * 0.5) * fb.wob * fr * 0.4 + 52 * nk * fr * fr * NZ(s * 3 + q + ts * 0.06, th.phase * 9 + ts * 0.05);
              y += Math.sin(fb.ang) * d + Math.cos(s * 27 + fb.ph + ts * 0.4) * fb.wob * fr + 52 * nk * fr * fr * NZ(s * 3 + 50 + ts * 0.05, th.phase * 9 + q - ts * 0.06);
              [y, near] = clearHer(x, y, smooth(0.3, 0.9, fr), fb.side, fb.m * (1 + 0.25 * NZ(q * 3.1 + ts * 0.1, th.phase * 17)), D);
              near = lerp(near, 1, 0.85 * eb);
            }
            const bound = fr < 0.004;
            const ww = ghost ? th.w * 0.8 : q !== CORE && bound ? th.w * 0.6 : th.w * lerp(1, 0.85 * fb.wf, fr) * lerp(1, 1.5, eb) * (0.25 + 0.75 * fade) * (1 + 0.15 * T0 * (1 - fr));
            const al = ghost ? 0.2 * smooth(0.2, 0.6, T0) * lit : q !== CORE && bound ? 0.85 * Math.sqrt(pf) * aB : lerp(aB, lit, smooth(0, 0.4, fr)) * lerp(lerp(1, 0.3, smooth(2.5, 8.5, a)), 0.9, eb) * lerp(0.3, 1, near) * (fr > 0 ? lerp(1, away * outK, smooth(0, 0.4, fr)) : gone);
            if (run.length && (Math.abs(fr - lastF) > 0.08 || Math.abs(al - lastA) > 0.1)) { run.push([x, y, ww]); flush(); }
            lastF = fr; lastA = al; run.push([x, y, ww]); prevS = s;
            // a short glint at a freed end, gone within a few seconds: nothing is left floating
            if (!ghost && fb.tip > 0.86 && fr > 0.3 && Math.abs(s - s0) < 0.6 / STEPS) tips.push([x, y, fb.tip * smooth(0.3, 0.8, fr) * (1 - smooth(0.5, 1.7, a)) * near]);
          }
          flush();
        }
      }
    }
    // its far rim. It is woven first; it is the last of the net to go: it parts near her feet, one end springs back, the other hangs from the ring
    const fall = p => [p[0] + 30 * fa * fa, p[1] + 900 * fa * fa * (0.3 + 0.7 * smooth(-40, 1700, p[0]))], aF = (1 - smooth(0.35, 0.9, fa)) * lit, uF = pre ? U1 * eo2((ts - 126.7) / 1.2) : U1;
    const frPts = (u0, u1, w, n2 = 160) => { const o = []; for (let i = 0; i <= n2; i++) { const u = lerp(u0, u1, i / n2), p = fall(atF(u)); o.push([p[0], p[1], w]); } return o; };
    const ea = atF(U1), eb = atN(U1), cords = []; for (let j = 0; j <= 9; j++) cords.push([lerp(ea[0], eb[0], j / 9), lerp(ea[1], eb[1], j / 9)]);
    const fp = ts - FART;
    if (fp < 0) { if (uF > 0.01) ribbon(fx, frPts(0, uF, 3), WIRE, 0.8 * aF); }
    else { const sp = 1 - Math.exp(-fp / 0.28) * Math.cos(TAU * 1.5 * fp); // it springs
      ribbon(fx, frPts(0, 0.62, 3), WIRE, 0.8 * aF);
      const a = frPts(0.62, 0.66, 3, 12); ribbon(fx, a.map((q, i) => [q[0], q[1] + 26 * sp * (i / 12) ** 2, 3 * (1 - 0.5 * i / 12)]), WIRE, 0.8 * aF);
      const c0 = fall(cords[0]), sw = Math.exp(-fp / 1.4) * Math.sin(TAU * 0.7 * fp), q2 = eo(fp / 0.7), hang = [];
      for (let k = 0; k <= 30; k++) { const t = k / 30, was = fall(atF(lerp(U1, 0.66, t))), x = lerp(c0[0], c0[0] - 46, t) + 12 * Math.sin(t * 7) + 60 * sw * t * t, y = c0[1] + 210 * t; hang.push([lerp(was[0], x, q2), lerp(was[1], y, q2), 3 * (1 - 0.6 * t)]); }
      ribbon(fx, hang, WIRE, 0.8 * aF);
      if (fp < 0.3) sparks0.push([...atF(0.64), Math.exp(-fp / 0.07)]); }
    // the cords from the ring, the ring, and the rope it hangs from
    const cv = pre ? eo2((ts - 127.3) / 1.0) : 1, RRf = fall(RR);
    if (cv > 0) cords.forEach((p0, j) => { const p = fall(p0), tb = CORDT[j], dt = tb ? ts - tb : -1;
      if (dt >= 0) { const q2 = eo(dt / 0.5), sw = Math.exp(-dt / 1.2) * Math.sin(TAU * 0.9 * dt), pts = []; for (let k = 0; k <= 16; k++) { const t = k / 16, x = lerp(RRf[0], p[0], t * 0.55) + 7 * Math.sin(t * 6 + j) + 30 * sw * t * t, y = lerp(RRf[1], p[1], t * 0.55) + 70 * t * t; pts.push([lerp(lerp(RRf[0], p[0], t), x, q2), lerp(lerp(RRf[1], p[1], t), y, q2), 1.8 * (1 - 0.5 * t * q2)]); } ribbon(fx, pts, WIRE, 0.8 * aF); if (dt < 0.3) sparks0.push([p[0], p[1], 0.8 * Math.exp(-dt / 0.07)]); }
      else ribbon(fx, [[RRf[0], RRf[1], 1.8], [lerp(RRf[0], p[0], cv), lerp(RRf[1], p[1], cv), 1.8]], WIRE, 0.85 * aF); });
    if (cv > 0) for (const [R0, ex] of [[RRf, ROPE_R], [fall(RL), ROPE_L]]) { const rp = circlePts(R0[0], R0[1], 13, 30); rp.push(rp[0]); ribbon(fx, rp.map(p => [p[0], p[1], 4.5]), WIRE, aF); const rope = []; for (let i = 0; i <= 60; i++) { const t = i / 60; rope.push([lerp(R0[0], ex[0], t), lerp(R0[1], ex[1], t), 6.5 + 1.5 * Math.sin(i * 1.7)]); } ribbon(fx, rope, WIRE, aF); }
    { out.save(); setV(out, V); out.fillStyle = `rgba(96,62,40,${0.13 * lit * (1 - 0.9 * smooth(CAS0, 146.4, ts)) * (1 - smooth(0.2, 0.8, fa))})`; const a = [], b = []; for (let i = 0; i <= 120; i++) { a.push(atF(U1 * i / 120)); b.push(atN(U1 * i / 120)); } out.fill(polyPath([...a, ...b.reverse()])); out.restore(); } // the cloth of it, faintly
    const glowK = smooth(CAS0, 145.0, ts) * (1 - fa);
    lineLayer(out, fc, L, { inlay: { bloom: [0.1 + 0.08 * T + 0.1 * glowK, 0.14 + 0.08 * T + 0.12 * glowK] } });
    if (glowK > 0.01) { out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'lighter'; out.globalAlpha = 0.42 * glowK * gone; out.filter = `blur(${7 * S * V.z}px)`; out.drawImage(fc, 0, 0); out.restore(); } // what has let go glows softly
    if (T > 0.03) { // under load the knots along the far rim glow
      out.save(); setV(out, V); out.globalCompositeOperation = 'lighter';
      for (let i = 0; i <= n; i += 2) { const p = atF(U0 + i * du), a2 = Math.pow(T, 1.5) * (0.5 + 0.5 * Math.sin(ts * 5.3 + i * 1.7)), rr = 3 + 5 * a2; if (a2 < 0.03) continue; const g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], rr); g.addColorStop(0, `rgba(255,236,196,${0.8 * a2})`); g.addColorStop(0.35, `rgba(255,196,120,${0.3 * a2})`); g.addColorStop(1, 'rgba(255,170,90,0)'); out.fillStyle = g; out.fillRect(p[0] - rr, p[1] - rr, 2 * rr, 2 * rr); }
      out.restore(); }
    if (tips.length) { out.save(); setV(out, V); out.globalCompositeOperation = 'lighter';
      for (const [x, y, fz] of tips) { if (fz < 0.03) continue; const rr = 3 + 4 * fz; out.globalAlpha = clamp(0.25 + fz) * lit; const g = out.createRadialGradient(x, y, 0, x, y, rr); g.addColorStop(0, 'rgba(225,255,242,1)'); g.addColorStop(0.14, 'rgba(150,245,205,0.6)'); g.addColorStop(0.4, 'rgba(90,220,175,0.16)'); g.addColorStop(1, 'rgba(60,200,160,0)'); out.fillStyle = g; out.beginPath(); out.arc(x, y, rr, 0, TAU); out.fill(); }
      out.restore(); }
    return sparks0;
  }
  // behind her: the bed the line makes, the tree, and the vine that has climbed up behind her
  function behind(out, V, st, cur) {
    const { ts, D, m } = st, P = mkP(V), off = p => [p[0] + D.x, p[1] + D.y]; let any = false;
    if (st.bed > 0.004) { any = true; // under the line, the bed it makes for her: each line a little flatter than the one above
      const K = 1 / HV.z, step = 9.5, a0 = iH0 - Math.round((628 - 330) * K / DS), a1 = iH1 + Math.round((1560 - 1281.4) * K / DS), i0 = a0 - 72 * step / DS, i1 = a1 + 72 * step / DS, n = Math.round((i1 - i0) * DS / step), line = []; for (let i = 0; i <= n; i++) line.push(atI(cur, lerp(i0, i1, i / n)));
      let ys = line.map(q => q[1]); const A0 = Math.round((a0 - i0) * DS / step), A1 = Math.round((a1 - i0) * DS / step);
      for (let k = 1; k <= 7; k++) { for (let it = 0; it < 2; it++) ys = ys.map((_, i) => { let sm = 0, c = 0; for (let j = -7; j <= 7; j++) { const q = i + j; if (q >= 0 && q <= n) { sm += ys[q]; c++; } } return sm / c; });
        const b0 = Math.max(0, A0 - 10 * k), b1 = Math.min(n, A1 + 10 * k), g = clamp(st.bed * 1.5 - 0.07 * k), pts = []; if (g <= 0.01) continue;
        for (let i = b0; i <= b1; i++) { const u = (i - b0) / (b1 - b0); if (Math.abs(u - 0.5) > 0.5 * g) continue; const e = smooth(0.5 * g, 0.5 * g - 0.08, Math.abs(u - 0.5)); pts.push([line[i][0], ys[i] + 8.5 * K * k * Math.pow(Math.sin(Math.PI * u), 0.5), 1.7 * K * (1 - k / 9) * Math.pow(Math.sin(Math.PI * u), 0.6) * (g < 1 ? e : 1)]); }
        if (pts.length > 2) P.line(pts, PRIMARY, 0.8 - 0.07 * k); } }
    for (const br of TREE) { const g = clamp((ts - br.t) / br.d); if (g <= 0) continue; any = true; // the tree: shoots above the line, roots below it
      const q = atI(cur, br.idx), h = Hp(br.at), dx = q[0] - h[0], dy = q[1] - h[1], k = V.z / HV.z, tx = S * (960 - V.cx * V.z + V.z * (HV.cx + dx) - k * 960), ty = S * (540 - V.cy * V.z + V.z * (HV.cy + dy) - k * 540);
      for (const x of [P.cx, P.lx]) x.setTransform(S * k, 0, 0, S * k, tx, ty); // the held frame's own page, where the tree was recorded
      for (const it of br.items) { const g0 = [0, 0.3, 0.52, 0.68][Math.min(3, it.dep)], gl = clamp((g - g0) / (it.kind === 'line' ? 0.42 : 0.3)); if (gl <= 0) continue;
        if (it.kind === 'line') { const [pp] = drawOn(it.pts, eo2(gl)); if (pp.length > 1) P.line(pp, it.col, it.a); }
        else if (gl > 0.5) { const c = it.args[0][0], s = eo((gl - 0.5) / 0.5); for (const x of [P.cx, P.lx]) { x.save(); x.translate(c[0], c[1]); x.scale(s, s); x.translate(-c[0], -c[1]); } P.cell(...it.args); for (const x of [P.cx, P.lx]) x.restore(); } }
      setV(P.cx, V); setV(P.lx, V); }
    if (st.vine > 0) {
      if (st.liana > 0.01) for (const sh of LIANA) { const g = growT(ts, sh.t); if (g > 0) { any = true; drawShoot(P, sh, g, p => [p[0] + 5 * Math.sin(ts * 0.7 + p[0] * 0.01) * smooth(0, 300, p[1]), p[1]], st.liana); } }
      for (const sh of BEHIND) { const g = growT(ts, sh.t); if (g > 0) { any = true; drawShoot(P, sh, g, off); } }
      for (const lf of LVB) { const g = eo((ts - lf.t) / 1.1); if (g < 0.04) continue; any = true; const q = atI(cur, lf.i); drawLeaf(P, [q[0], q[1] - 2], lf.an, lf.len, 0.38, lf.col, g); }
    }
    if (any) P.flush(out, L, { glow: [0.14, 0.1] });
  }
  // in front of her: the gold line itself. It is the near rim of the hammock; then it is the vine
  function front(out, V, st, cur, { relief: ro = null, inlay: io = null, from = null, to = null } = {}) {
    const { ts, D, m, vine } = st, P = mkP(V), off = p => [p[0] + D.x, p[1] + D.y];
    const iA = from ?? lerp(iRL, 0, m), iB = to ?? lerp(iU1, NN - 1, m), w = lerp(5.5, 6.5, vine), rim = seg(cur, iA, iB, w);
    if (rim.length > 1) P.line(rim, PRIMARY, 1);
    if (vine > 0) { // a second strand winds round it the way a liana is twisted: it runs in from both ends
      const mid = (iH0 + iH1) / 2, tw = 2.0, amp = 4.2 * vine, wl = 120;
      for (const [a, b] of [[iA, lerp(iA, mid, vine)], [lerp(iB, mid, vine), iB]]) { const o = []; for (let i = Math.ceil(a); i <= b; i++) { const an = angI(cur, i), s = amp * Math.sin(i * DS / wl * TAU), e = Math.min(1, (i - a) / 6, (b - i) / 6); o.push([cur[i][0] - Math.sin(an) * s, cur[i][1] + Math.cos(an) * s, tw * clamp(e, 0.2, 1)]); } if (o.length > 1) P.line(o, mix(PRIMARY, '#FFF4D6', 0.25), 0.9); }
      for (const lf of LVN) { const g = eo((ts - lf.t) / 1.1); if (g < 0.04) continue; const q = atI(cur, lf.i); drawLeaf(P, q, angI(cur, lf.i) + lf.da, lf.len, 0.36, lf.col, g); }
      for (const t of TEND) { const g = growT(ts, t.t); if (g > 0.02) { const q = atI(cur, t.i); tendril(P, q[0], q[1], Math.PI / 2 + 0.3 * t.c, t.len * g, { curl: t.c, buds: null, seed: t.sd, w: 1.6 }); } }
      for (const sh of FRONT) { const g = growT(ts, sh.t); if (g > 0) drawShoot(P, sh, g, sh.breath ? p => { const xu = (p[0] - AT[0]) / SCF, yu = (p[1] - AT[1]) / SCF, b = holdY(xu); return [p[0] + D.x, AT[1] + (b + (yu - b) * (1 + BR * brW(xu) * st.br * (yu < 0 ? 1 : 0))) * SCF + D.y]; } : off); }
    }
    const f = vine; P.flush(out, L, { glow: [0.14, 0.1], relief: { glintHi: lerp(1.45, 1.5, f), ...ro }, inlay: { bloom: [lerp(0.16, 0.2, f), lerp(0.22, 0.26, f)], ...io } });
  }
  function figure(out, V, st, part) { if (st.her <= 0.003) return; out.save(); setV(out, V); out.imageSmoothingQuality = 'high'; out.globalAlpha = st.her; out.drawImage(part === 'hair' ? hairNow(st.hs) : bodyNow(st.br), st.D.x, st.D.y, DW, DH); out.restore(); }
  // the light on her (from the upper right in the hammock; closer round her once the line holds her), and what floats in it
  function light(out, V, st) { const a = st.lit * (st.warm ?? 1); if (a <= 0.003) return; const c = [lerp(1180, Hp([900, 520])[0], st.m), lerp(380, Hp([900, 520])[1], st.m)], R = lerp(1000, 900 / HV.z, st.m);
    out.save(); setV(out, V); out.globalCompositeOperation = 'lighter'; const g = out.createRadialGradient(c[0], c[1], 40, c[0], c[1], R); g.addColorStop(0, `rgba(120,70,44,${0.42 * a})`); g.addColorStop(0.5, `rgba(70,38,30,${0.16 * a})`); g.addColorStop(1, 'rgba(40,24,16,0)'); out.fillStyle = g; out.fillRect(c[0] - R, c[1] - R, 2 * R, 2 * R);
    if (st.stains > 0.003) for (const [x, y, rad, col, al] of [[620, 420, 300, '#7A3FD0', 0.06], [960, 400, 340, '#14B8C4', 0.05], [1240, 520, 300, '#E0218A', 0.05], [800, 700, 280, '#F28A1E', 0.04]]) { const q = Hp([x, y]), rr = rad / HV.z, g2 = out.createRadialGradient(q[0], q[1], 0, q[0], q[1], rr); g2.addColorStop(0, rgba(col, al * st.stains)); g2.addColorStop(0.5, rgba(col, al * 0.4 * st.stains)); g2.addColorStop(1, rgba(col, 0)); out.fillStyle = g2; out.fillRect(q[0] - rr, q[1] - rr, 2 * rr, 2 * rr); } // what she saw is still in the air round her
    out.restore(); }
  const MOTES = []; { const r = rng(6), cols = ['#FFF2D6', '#F6C9A0', '#E8C65C', '#A9CCEA']; for (let i = 0; i < 900; i++) MOTES.push({ x: lerp(-700, 2600, r()), y: lerp(-340, 1560, r()), s: 0.25 + 0.5 * r(), rad: 1.5 * Math.pow(r(), 2.2), col: cols[(r() * cols.length) | 0], ph: r() * 40 }); }
  function motes(out, V, st) { const a = st.lit; if (a <= 0.003) return; out.save(); setV(out, V); const k = 1 / Math.max(0.6, V.z) ** 0.5;
    for (const mo of MOTES) { const x = mo.x + 24 * Math.sin(st.ts * 0.13 + mo.ph) + 9 * Math.sin(st.ts * 0.41 + mo.ph * 2), y = mo.y + 16 * Math.sin(st.ts * 0.1 + mo.ph * 1.7) - 2.2 * (st.ts - 140), rad = (mo.rad * mo.s + 0.35) * k;
      out.globalCompositeOperation = 'lighter'; const g = out.createRadialGradient(x, y, 0, x, y, rad * 4.5); g.addColorStop(0, rgba(mo.col, 0.32 * mo.s * a)); g.addColorStop(1, rgba(mo.col, 0)); out.fillStyle = g; out.fillRect(x - rad * 4.5, y - rad * 4.5, rad * 9, rad * 9);
      out.globalCompositeOperation = 'source-over'; out.globalAlpha = clamp(0.5 + 0.5 * mo.s) * a; out.fillStyle = mo.col; out.beginPath(); out.arc(x, y, rad, 0, TAU); out.fill(); }
    out.restore(); }
  // all of it, in order, on a plate that is already painted. o.front: options for the gold line's own relief (the hand-over)
  function compose(out, V, st, o = {}) {
    const cur = linePts(st.m, st.D); light(out, V, st);
    const sp = far(out, V, st, cur); if (sp.length) sparks(out, sp.map(h => [...viewX(V, h), h[2]]), 17 * V.z + 9, '255,246,220'); // the flash where a thread parts is behind her
    behind(out, V, st, cur); figure(out, V, st, 'body'); if (!o.noLine) front(out, V, st, cur, o.front); figure(out, V, st, 'hair'); motes(out, V, st);
    return cur;
  }
  // ---- the portrait: what she sees inside (the approved wonder frame, as a print). Two prints of the same drawing: in the
  // first nothing has left her yet; the second is the frame itself. It pours out of her along the river, from her crown.
  // The dark picture gives way to bare paper first, and she appears on the paper behind that front (so that she is never
  // seen through herself asleep); before the picture returns to her asleep, the drawing leaves the paper again.
  let PR = null; const TW0 = 152.0, TW1 = 153.5, TI0 = 152.8, TI1 = 153.7, TQ0 = 153.85, TQ1 = 156.1, TO0 = 157.95, TO1 = 158.75;
  const portraitInit = () => { if (!PR) PR = { A: wonder5({ flow: false }), B: wonder5({}), P: (() => { const [pc] = L4.plate(); toPrint(pc); return pc; })(), dk: mk(), mk: mk(), tmp: [mk(), mk()] }; };
  const portrait = ts => {
    portraitInit(); const [vc, v] = mk(), u = clamp((ts - TQ0) / (TQ1 - TQ0)), z = lerp(1.06, 1.0, ss((ts - TW0) / (156.6 - TW0))), [dc, d] = PR.dk;
    d.setTransform(1, 0, 0, 1, 0, 0); d.globalCompositeOperation = 'source-over'; d.globalAlpha = 1;
    if (u >= 1) d.drawImage(PR.B, 0, 0);
    else { d.drawImage(PR.A, 0, 0);
      if (u > 0) { const [mc, m] = PR.mk, R = PR.B.river, hd = PR.B.head, tf = 1.06 * Math.pow(u, 0.85), path = new Path2D();
        for (let t = 0; t <= Math.min(1, tf); t += 0.004) { const a = R.pt(0, t), b = R.pt(R.K, t), wl = Math.hypot(b[0] - a[0], b[1] - a[1]) / (2 * R.K), rad = 12 + wl * 1.3 + 640 * smooth(0, 0.55, tf - t); for (let k = 0; k <= R.K; k += 0.5) { const p = R.pt(k, t); path.moveTo(p[0] + rad, p[1]); path.arc(p[0], p[1], rad, 0, TAU); } }
        const rh = 1500 * smooth(0.04, 1, u); path.moveTo(hd[0] + rh, hd[1] - 60); path.arc(hd[0], hd[1] - 60, rh, 0, TAU);
        m.setTransform(1, 0, 0, 1, 0, 0); m.globalCompositeOperation = 'source-over'; m.globalAlpha = 1; m.clearRect(0, 0, W, H); m.filter = `blur(${30 * S}px)`; m.fillStyle = '#000'; m.setTransform(S, 0, 0, S, 0, 0); m.fill(path);
        const all = smooth(0.84, 1, u); if (all > 0) { m.globalAlpha = all; m.fillRect(0, 0, DW, DH); m.globalAlpha = 1; }
        m.filter = 'none'; m.setTransform(1, 0, 0, 1, 0, 0); m.globalCompositeOperation = 'source-in'; m.drawImage(PR.B, 0, 0); d.drawImage(mc, 0, 0); } }
    const ink = ss((ts - TI0) / (TI1 - TI0)) * (1 - ss((ts - TO0) / (TO1 - TO0)));
    v.setTransform(z, 0, 0, z, W / 2 * (1 - z), H / 2 * (1 - z)); v.imageSmoothingQuality = 'high'; if (ink < 1) v.drawImage(PR.P, 0, 0); if (ink > 0) { v.globalAlpha = ink; v.drawImage(dc, 0, 0); v.globalAlpha = 1; } return vc;
  };
  let NZ = null, ready = false;
  const init = () => { if (ready) return; ready = true; NZ = makeNoise(77); FR0 = resample(crSample(FRC, 14), 400); initLine(); initGrow(); initFig();
    { // the threads: when each gives (tr), where along it (s0), how fast the break runs along it (v), and its fibres
      const R = rng(77), earlyJ = [4, 16, 9, 20, 6, 13, 1], rest = [...Array(NTH).keys()].filter(j => !earlyJ.includes(j)).sort((a, b) => ((a * 7919) % 31) - ((b * 7919) % 31));
      const at0 = (c, t) => { const u = U0 + c * (U1 - U0), a = atI(FR0, u * (FR0.length - 1)), b = atI(restPts, uIdx(u)), v = (1 - t) / 2; return [lerp(a[0], b[0], v), lerp(a[1], b[1], v)]; };
      const clear = p => { const xi = clamp(Math.round(p[0]), 0, DW - 1); return p[0] < ENV.x0 - 50 || p[0] > ENV.x1 + 50 || p[1] < ENV.top[xi] - 6; };
      const seen = (s, ph) => { for (let k = 0; k < 110; k++) for (const sg of [1, -1]) { const c = s + sg * k * 0.003, t = tri(KZ * c + ph); if (c > 0.05 && c < 0.95 && t > 0.3 && t < 0.92 && clear(at0(c, t))) return c; } return s; }; // near s, a place where the thread is in view and clear of her (nothing that lets go lands on her)
      TH = [];
      for (let j = 0; j < NTH; j++) { const e = earlyJ.indexOf(j), ph = (j + 5.5) / NTH; let tr, s0, v;
        if (e >= 0) { tr = EARLY[e]; s0 = [0.6, 0.3, 0.78, 0.44, 0.16, 0.7, 0.52][e] + 0.04 * (R() - 0.5); v = 0.2 + 0.1 * R(); }
        else { const i = rest.indexOf(j); tr = CAS0 + CASD * Math.pow((i + 1) / rest.length, 0.85); s0 = 0.2 + 0.62 * R(); v = 0.75 + 0.45 * R(); }
        const th = { j, phase: ph, w: 1.05, tr, s0: seen(s0, ph), v, wb: WB[j % 5] + 0.035 * Math.floor(j / 5), vm: 3 + Math.floor(R() * 5), vf: 3.1 + 2.6 * R(), vp: R() * TAU, fib: [] };
        for (let q = 0; q < NF; q++) { // freed fibres leave in every direction round her (most rise, about a quarter sink), so she is the still centre
          const up = R() > 0.26, ang = (up ? -Math.PI / 2 : Math.PI / 2) + (R() - 0.5) * (up ? 2.5 : 1.5) + (up ? 0.2 : 0);
          th.fib.push({ lane: R() * 2 - 1, A: 30 + 520 * Math.pow(R(), 1.6), ang, ph: R() * TAU, wob: 8 + 16 * R(), ds: (R() - 0.5) * 0.05, tip: 0.5 + R(), side: up ? -1 : 1, m: 26 + 60 * R(), back: R() < 0.64, eb: R(), K: 1.35 + 0.5 * R(), e0: 0.1 * R(), e1: 1 - 0.14 * R(), wf: 0.75 + 1.1 * Math.pow(R(), 2.2) }); }
        TH.push(th); }
      POPS = TH.map(t => t.tr).sort((a, b) => a - b); }
    { BRT = [0]; for (let k = 1; k <= 40 * 48; k++) { const ts = 126 + k / 48, Tg = Tn0(ts) * (1 - relAt(ts)), deep = smooth(144.6, 146.4, ts) * (1 - smooth(149.4, 151.6, ts)); BRT.push(BRT[k - 1] + (1 + 0.9 * Tg) * (1 - 0.3 * deep) / 4.7 / 48); } const o = BRT[Math.round(0.4 * 48)]; for (let k = 0; k < BRT.length; k++) BRT[k] -= o; } }; // (the phase of her breath; at 126.4 it starts, as in the fifth cut)
  return { init, state, END, compose, breathAt, Tn0, relAt, env: () => ENV, threads: () => TH, pops: () => POPS, portrait, portraitInit, TW0, TW1, wipeTmp: () => PR.tmp, RL, RR, ROPE_L, ROPE_R, U1, wOf, far, behind, front, figure, light, motes, linePts, atI, seg, HV, Hp, AT, SCF, L, hold, uIdx: u => uIdx(u), idx: () => ({ iH0, iH1, NN, iRL, iU1, DS }), tree: () => TREE, body: () => bodyC, bodyH: () => bodyH, setV, mkP };
})();
