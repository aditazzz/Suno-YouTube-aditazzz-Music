// Fifth cut (Dec 1, 2026). Written by make_wonder5.py from L5.wonder (a_look5.js), the portrait frame Adita approved on
// Nov 30: the same drawing, with one switch. flow: false leaves out everything that pours out of her (the river from her
// crown, the orchids, the thrown colour, the pattern in her hair and on her skin); the film shows her so first, in wonder,
// and then lets it pour. flow: true is the approved frame, before its vignette and grain. Needs what a_look5.js needs.
function wonder5({ flow = true } = {}) {
  const H = wonderHead(), G = wonderGeo(H), { pg, PG, K } = H, HP = H.P, L = [-0.8, 0.38, 0.5], sh = [-L[0] * 5, -L[1] * 5], J = JEWEL, ka = 2.2, r = rng(31);
  const [oc, o] = L4.plate(), clear = path => { o.save(); o.clip(path); o.setTransform(1, 0, 0, 1, 0, 0); o.drawImage(neutralPlate(), 0, 0); o.restore(); };
  // the river leaves her head along the part, from the front of her crown to the back of it, and pours over her to the right
  const E0 = HP([10, 136, 30]), E1 = HP([-45, 116, -60]), IN = [E0, [E0[0] + 16, E0[1] - 74], [750, 110], [900, 100], [1090, 215], [1380, 400], [1660, 500], [1960, 560]], OUT = [E1, [E1[0] - 84, E1[1] - 70], [300, 130], [400, 15], [680, -56], [1100, -40], [1500, 10], [1960, 50]];
  const R = river(IN, OUT, [0, 0.045, 0.17, 0.205, 0.34, 0.375, 0.5, 0.62, 0.655, 0.79, 0.93, 1]), P = cloisonne(), starts = [0.1, 0.15, 0.12, 0.18, 2, 0.16, 0.11, 0.13, 0.17, 0.13, 0.1];
  if (flow) stains(o, [[700, 150, 320, '#7A3FD0', 0.15 * ka], [1060, 200, 360, '#14B8C4', 0.12 * ka], [1400, 380, 400, '#E0218A', 0.13 * ka], [1760, 440, 380, '#F28A1E', 0.12 * ka], [1130, 560, 300, '#2A4FD0', 0.07 * ka], [240, 260, 300, '#F4C92E', 0.1 * ka], [190, 600, 260, '#F28A1E', 0.09 * ka]]);
  if (flow) for (const [x, y, rad, col, sd] of [[170, 560, 150, '#F28A1E', 2], [250, 110, 120, '#F4C92E', 3], [1250, 780, 130, '#14B8C4', 4], [900, 60, 110, '#E0218A', 5], [1690, 830, 120, '#A6D12E', 6], [1290, 500, 100, '#7A3FD0', 7]]) L4.splash(o, x, y, rad, col, { a: 0.24, seed: sd });
  { const OR = [[1432, 563, 158, -0.22, 0.95, 1, '#8E1458', '#E0218A'], [1662, 551, 126, 0.2, 0.86, 2, '#5A2AA0', '#F28A1E'], [1812, 663, 94, 0.45, 0.76, 3, '#8E1458', '#E0218A'], [1796, 262, 108, -0.5, 0.84, 4, '#0E6F86', '#E0218A']];
    const M = OR.map(q => [q[0], q[1], q[2]]), inM = (x, y, k = 1) => M.some(([mx, my, mr]) => Math.hypot(x - mx, y - my) < mr * k);
    riverHair(P, R, { part: 'inner', starts, plain: [4] }); L4.bands(P, R, starts, { skipEye: (x, y) => inM(x, y, 1.3) }); riverHair(P, R, { part: 'edges' });
    // the colour runs: drips fall from the lower edge (never onto her), plumes and tendrils leave it
    const floor = x => x < 870 ? 290 : x < 1100 ? 590 : 860;
    for (let i = 0; i < 44; i++) { const t = lerp(0.3, 0.995, (i + r()) / 44), q = R.pt(0, t), len = Math.min((26 + 340 * Math.pow(r(), 1.7)) * (t < 0.45 ? 0.5 : 1), floor(q[0]) - q[1] - 24); if (len < 14 || inM(q[0], q[1], 1.05)) continue; drip(P, q[0], q[1] + 2, len, J[(r() * J.length) | 0]); }
    for (const [t, dx, dy, c] of [[0.37, 120, 120, 1], [0.47, 170, 200, -1], [0.6, 120, 230, 1]]) { const q = R.pt(0, t); plume(P, [q, [q[0] + dx * 0.25, q[1] + dy * 0.45], [q[0] + dx * 0.7, q[1] + dy * 0.85], [q[0] + dx, q[1] + dy]], { curl: c, barb: 26, w: 4.6 }); }
    for (const [kv, t, a2, len, c, sd] of [[11, 0.05, 2.75, 130, 1, 3], [11, 0.1, 3.3, 110, -1, 5], [11, 0.02, 2.3, 90, -1, 11], [0, 0.53, 1.5, 190, -1, 9]]) { const q = R.pt(kv, t); tendril(P, q[0], q[1], a2, len, { curl: c, seed: sd }); }
    const s0 = R.pt(0, 0.74); stemLine(P, [[s0[0], s0[1] - 6], [1262, 478], [1370, 560], [1520, 590], [1680, 572], [1800, 600], [1868, 566], [1898, 512]], 5.5, 2.2);
    stemLine(P, [[1796, 262], [1846, 180], [1892, 116], [1950, 70]], 3.6, 2); orchidBud(P, 1846, 180, -0.25, 46, '#0E6F86'); orchidBud(P, 1890, 118, -1.0, 34, '#0E6F86'); orchidBud(P, 1868, 566, 0.5, 52); orchidBud(P, 1898, 512, -0.9, 40);
    for (const [x, y, rad, rot, sq, seed, throat, lip] of OR) orchid(P, x, y, rad, { rot, sq, seed, throat, lip, nV: clamp(rad / 150, 0.6, 1) });
    sprig(P, [[322, 200], [262, 150], [214, 84], [190, 10]], { n: 8, len: 66, cols: J, seed: 5 }); sprig(P, [[352, 262], [280, 330], [236, 420], [224, 520]], { n: 7, len: 58, cols: J, seed: 8 });
    if (flow) P.flush(o, L, { glow: [0.17, 0.12] });
    if (flow) dust(o, 800, (i, r) => { const t = lerp(0.3, 1, r()), q = R.pt(0, t), d = Math.pow(r(), 1.8) * Math.min(460, floor(q[0]) - q[1]); return [q[0] + (r() - 0.5) * 80 - d * 0.12, q[1] + 14 + d, (1 - d / 480) * smooth(0.3, 0.5, t)]; }, { cols: ['#FFF2D6', ...J], rmax: 2.3 }); }
  // her grey sweater: a crew neck, relaxed
  const ink = (path, w = 3.2) => { o.save(); o.strokeStyle = PRINTINK; o.lineWidth = w; o.lineJoin = 'round'; o.stroke(path); o.restore(); }, knit = { pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 };
  ink(G.sweater); drawHuman(o, ctx => ctx.fill(G.sweater), { L, fill: 0.53, glowAmt: 0.03, ...PRINTGREY, rows: { ang: 0.12, ...knit }, b1: 70, k1: 340, b2: 4, k2: 14, seed: 47,
    folds: ctx => { ctx.save(); ctx.clip(G.sweater); strokeLine(ctx, G.cS.map(q => [q[0], q[1] + 5 * K]), 10 * K, 0.9); for (const st of [[[110, 178], [100, 215], [104, 252]], [[10, 190], [0, 222], [6, 252]], [[-120, 180], [-128, 216], [-124, 252]]]) strokeLine(ctx, crSample(PG(st), 8), 14, 0.26); ctx.restore(); }, kf: 9, bf: 5 });
  // her hair, worn down: the back of it and the far side first
  const HRo = { L, glowAmt: 0, stip: 0, ...PRINTHAIR, rows: { pitch: 2.0, step: 2.0, amp: 34, ampF: 6, rmax: 0.62, jit: 0.25, gamma: 1.5 }, seed: 31, b1: 66, k1: 150, b2: 8, k2: 14 }, HC = ['#E6C89A', '#C89E60'], rib = LK => LK.map(([g, lo]) => wonderLock(g, lo));
  { const back = rib([...G.LKBASE, ...G.LKB, ...G.LKFAR]); drawHuman(o, ctx => { ctx.fill(G.cap); for (const l of back) ribbon(ctx, l, '#fff'); }, { ...HRo, fill: 0.57, shadow: { dx: sh[0] * 0.9, dy: sh[1] * 0.9, blur: 5, alpha: 0.5, on: ctx => ctx.fill(G.sweater) } });
    const [lc, lx] = mkD(), extra = [], far = G.LKTOP, cl = Math.hypot(E1[0] - E0[0], E1[1] - E0[1]), nx = (E1[1] - E0[1]) / cl, ny = -(E1[0] - E0[0]) / cl;
    // along the part the top of her hair lifts into the river
    for (let j = 0; j < 46; j++) { const v = (j + 0.2 + 0.6 * r()) / 46 * R.K, a = R.pt(v, 0); const d0 = 44 + 70 * r(), t1 = 0.035 + 0.05 * r(); extra.push([[[a[0] - nx * d0, a[1] - ny * d0], [a[0] - nx * d0 * 0.4, a[1] - ny * d0 * 0.4], R.pt(v, t1 * 0.5), R.pt(v, t1)], { w0: 3, w1: 3, amp: 1, wl: 150, ph: j * 1.7, open: 0.01, start: 0 }]); }
    if (flow) wonderHairLines(lx, extra, { per: 1, curl: 0, skip: 0.2, w: 2.4, cols: HC, seed: 9, thin: 0.02 }); wonderHairLines(lx, G.LKBASE, { cols: HC, seed: 25, per: 22, curl: 0, w: 2.8, thin: 0.12, start: 0.1 }); wonderHairLines(lx, [...G.LKB, ...G.LKFAR, ...far], { cols: HC, seed: 5, per: 12, curl: 0.5, w: 2.8, thin: 0.12, mask: true, start: 0.05 }); lineLayer(o, lc, L); }
  { // as it falls her hair turns into the river's own pattern: scales and tiles down one lock, feathers and ink down another.
    // The pieces begin small and few among her hair and close up as they go; a lock that lies in front of them hides them.
    const band = ([g, lo], i0) => { const l = wonderLock(g, lo, 90), IN = [], OUT = []; for (let j = 0; j < 8; j++) { const i = Math.round(lerp(i0, 90, j / 7)), p0 = l[Math.max(0, i - 2)], p1 = l[Math.min(90, i + 2)], an = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]), hw = l[i][2] * 0.47; IN.push([l[i][0] + Math.sin(an) * hw, l[i][1] - Math.cos(an) * hw]); OUT.push([l[i][0] - Math.sin(an) * hw, l[i][1] + Math.cos(an) * hw]); } return river(IN, OUT, [0, 0.5, 1], { wob: 0, wave: 0 }); };
    const under = (k, draw) => { const P5 = cloisonne(); draw(growing(P5, 61 + k)); o.save(); for (const lk of G.LKB.slice(k + 1)) { const ex = new Path2D(); ex.rect(0, 0, DW, DH); ex.addPath(polyPath(ribbonOutline(wonderLock(...lk, 150)))); o.clip(ex, 'evenodd'); } P5.flush(o, L, { glow: [0.12, 0.08] }); o.restore(); };
    if (flow) under(0, P5 => { const Rb = band(G.LKB[0], 36); bandFeather(P5, Rb, 0, { t0: 0.04, fade: 0.34, rows: 1, lenK: 2.4 }); bandInk(P5, Rb, 1, { t0: 0.1, rows: 2, fade: 0.34, seed: 27 }); });
    if (flow) under(2, P5 => { const Ra = band(G.LKB[2], 32); bandScales(P5, Ra, 0, { t0: 0.02, rows: 2, cols: [J[5], J[7], J[6], J[0]], fade: 0.36, seed: 21 }); bandTiles(P5, Ra, 1, { t0: 0.08, rows: 2, cols: [J[1], J[2], J[8], IVORY], fade: 0.36, seed: 23, ink: 0.18 }); }); }
  // her face and her throat are the paper. The lock beside her face lies over the near edge of both, so nothing of them is ever cleared to the left of the middle of that lock
  const lockF = wonderLock(...G.LKF[0], 150), rightOf = polyPath([...lockF.map(q => [q[0], q[1]]), [DW + 80, lockF[150][1]], [DW + 80, lockF[0][1]]]), lockPath = polyPath(ribbonOutline(wonderLock(...G.LKF[0]).slice(16)));
  { o.save(); o.clip(rightOf); clear(G.face); clear(G.neck); o.restore(); }
  { // the pattern grows out of her: tiles along her brow and temple, a band of them under her jaw that runs down her throat in drips, points of colour on her cheekbone
    const P2 = cloisonne(), rq = rng(77), cols = [...J, IVORY, IVORY], l3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
    const S3 = cr3([[-48, -52, 12], [-57, -36, 26], [-62, -12, 36], [-64, 16, 40], [-62, 44, 46], [-50, 70, 60], [-30, 86, 74], [0, 88, 80], [30, 86, 74]], 10), n3 = S3.length, Fc = [6, 14, 100];
    const A = (i, v) => { const q = l3(S3[clamp(i, 0, n3 - 1)], Fc, v), b = 1 + 0.1 * Math.sin(Math.PI * v); return HP([q[0] * b, 20 + (q[1] - 20) * b, q[2] * b]); };
    const off = [...crSample(H.PP([[-56, 36.6, 67], [-54.5, 37.4, 68.5], [-43, 43.4, 79.5], [-31, 45.2, 86.5], [-19, 42, 89.5]]), 6), HP([-47, 19.6, 69]), HP([-49.5, 22, 69]), HP([-44, 24.5, 75]), HP([-42, 14, 75])]; // her brow, and the outer corner of her eye
    for (let rr = 0; rr < 4; rr++) for (let i = 14; i + 3 < n3; i += 3) { const t = i / (n3 - 1), v0 = 0.05 + rr * 0.07, pr = (1 - rr * 0.2) * smooth(0.2, 0.4, t) * (1 - smooth(0.58, 0.8, t)); if (rq() > pr) continue;
      const q0 = [A(i, v0), A(i + 3, v0), A(i + 3, v0 + 0.06), A(i, v0 + 0.06)], c = [(q0[0][0] + q0[2][0]) / 2, (q0[0][1] + q0[2][1]) / 2], q = q0.map(p => [lerp(p[0], c[0], 0.14), lerp(p[1], c[1], 0.14)]), col = cols[(rq() * cols.length) | 0], kind = rq(), clr = Math.min(...off.map(p => Math.hypot(p[0] - c[0], p[1] - c[1])));
      if (clr < 6.6 * K) continue;
      if (kind < 0.2) inkTile(P2, q, (rq() * 5) | 0); else P2.cell(q, mix(col, '#FFFFFF', 0.16), mix(col, '#07060A', 0.4), [q[0][0], q[0][1], q[2][0], q[2][1]], { wire: 0.9, shadow: 0.3 }); }
    // where her hair meets her throat the pattern lets go: tiles slip down her skin, fewer and smaller as they fall, and the colour runs
    const JB = crSample(H.PP(G.JAW.slice(0, 6)), 6).sort((a, b) => a[0] - b[0]), jawY = x => { let i = 0; while (i < JB.length - 2 && JB[i + 1][0] < x) i++; const t = clamp((x - JB[i][0]) / ((JB[i + 1][0] - JB[i][0]) || 1)); return lerp(JB[i][1], JB[i + 1][1], t); }, yc = pg(0, 138)[1];
    for (let gy = 0; gy < 9; gy++) for (let gx = 0; gx < 11; gx++) { const u = -34 + gx * 7.3 + (rq() - 0.5) * 4, pr = Math.exp(-Math.pow((u + 24) / 30, 2)) * (1 - gy / 9.6); if (rq() > pr) continue;
      const cx = pg(u, 0)[0], cy = jawY(cx) + (5 + gy * 7.4 + rq() * 3.4) * K, hw = (3.2 - 0.16 * gy) * K, an = (rq() - 0.5) * 0.36 * (0.4 + gy / 5), c = Math.cos(an), sn = Math.sin(an), q = [[-hw, -hw], [hw, -hw], [hw, hw], [-hw, hw]].map(([x, y]) => [cx + x * c - y * sn, cy + x * sn + y * c]), col = [J[1], J[2], J[3], J[0], IVORY, J[8], J[6], J[5]][(rq() * 8) | 0];
      if (cy + hw > yc - 8 * K || u > -4 + 12 * Math.exp(-gy / 2)) continue;
      if (rq() < 0.22) inkTile(P2, q, (rq() * 5) | 0); else P2.cell(q, mix(col, '#FFFFFF', 0.16), mix(col, '#07060A', 0.4), [q[0][0], q[0][1], q[2][0], q[2][1]], { wire: 0.9, shadow: 0.3 });
      if (rq() < 0.36) { const len = Math.min(yc - (cy + hw) - 4 * K, 16 + 150 * Math.pow(rq(), 1.5)); if (len > 14) drip(P2, cx, cy + hw, len, J[(rq() * J.length) | 0]); } }
    for (let i = 0; i < 17; i++) { const t = Math.pow(rq(), 0.8), y = lerp(4, -7, t) + (rq() - 0.5) * 15 * (1 - 0.45 * t), x = lerp(-52, -11, t), z = lerp(56, 89, Math.pow(t, 0.7)), rr = (3.1 - 2.2 * t) * (0.6 + 0.6 * rq()), q = HP([x, Math.min(y, 5.5), z]), col = [IVORY, J[1], J[0], J[6], J[3], J[2], J[5]][(rq() * 7) | 0];
      P2.cell(circlePts(q[0], q[1], rr * K / 2.3 * 1.5, 12), mix(col, '#FFFFFF', 0.3), mix(col, '#07060A', 0.25), [q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6], { wire: 0.8, shadow: 0.25 }); }
    if (flow) P2.flush(o, L, { glow: [0.1, 0.08] }); }
  { // the lock beside her face
    const front = rib(G.LKF).map(l => l.slice(5).map((q, i) => [q[0], q[1], q[2] * smooth(0, 11, i)])); drawHuman(o, ctx => { for (const l of front) ribbon(ctx, l, '#fff'); }, { ...HRo, fill: 0.6, seed: 33, b1: 34, k1: 84 }); const [lc, lx] = mkD(); wonderHairLines(lx, G.LKF, { cols: HC, seed: 15, per: 12, curl: 0.5, w: 2.8, thin: 0.12, start: 0.075, skip: 0.03 }); lineLayer(o, lc, L); }
  { // her sleeve and its cuff
    const an = Math.atan2(G.ax[1], G.ax[0]); ink(G.sleeve); drawHuman(o, ctx => ctx.fill(G.sleeve), { L, fill: 0.53, glowAmt: 0.03, ...PRINTGREY, rows: { ang: an + Math.PI / 2 + 0.12, ...knit }, b1: 44, k1: 190, b2: 5, k2: 14, seed: 49 });
    ink(G.cuff, 2.6); drawHuman(o, ctx => ctx.fill(G.cuff), { L, fill: 0.6, glowAmt: 0.03, ...PRINTGREY, rows: { ang: an, ...knit }, b1: 38, k1: 170, b2: 3, k2: 16, seed: 51 }); }
  { // the vine has reached her: it comes up into the picture at its lower corners
    const P4 = cloisonne();
    vineShoot(P4, [[168, 1100], [118, 990], [140, 880], [96, 786]], { n: 7, len: 66, seed: 3, curl: -1 }); vineShoot(P4, [[40, 1100], [56, 1010], [20, 930]], { n: 4, len: 52, seed: 5, curl: 1, w0: 2.8 });
    vineShoot(P4, [[1500, 1100], [1566, 990], [1544, 880], [1602, 800]], { n: 7, len: 64, seed: 7, curl: 1 }); vineShoot(P4, [[1660, 1100], [1700, 1020], [1680, 950]], { n: 4, len: 50, seed: 9, curl: -1, w0: 2.8 });
    P4.flush(o, L, { glow: [0.14, 0.1] }); }
  toPrint(oc);
  // ---- on the print: her skin is the paper; her face, her throat and her hand are washes and an inked line
  const [snap, snx] = mk(); snx.drawImage(oc, 0, 0); // the print before her skin is painted: the lock beside her face is put back from it afterwards, so no wash and no line of her face lies on her hair
  const [pc] = L4.plate(); toPrint(pc); const erase = path => { o.save(); o.clip(path); o.setTransform(1, 0, 0, 1, 0, 0); o.drawImage(pc, 0, 0); o.restore(); }, k = K / 2.3;
  { const excl = new Path2D(); excl.rect(0, 0, DW, DH); excl.addPath(G.face); o.save(); o.clip(rightOf); o.clip(excl, 'evenodd'); o.clip(G.neck); o.globalCompositeOperation = 'multiply'; o.fillStyle = 'rgba(244,206,182,0.34)'; o.fill(G.neck); // her throat: in the shadow of her jaw
    const JS = crSample(H.PP(G.JAW.slice(0, 6)), 6), shp = polyPath([...JS.map(q => [q[0], q[1] - 6 * K]), ...JS.slice().reverse().map(q => [q[0] - 4 * K, q[1] + 30 * K])]); o.filter = `blur(${7 * S}px)`; o.fillStyle = 'rgba(84,62,104,0.5)'; o.fill(shp); o.filter = `blur(${3 * S}px)`; o.fillStyle = 'rgba(70,50,92,0.34)'; o.fill(polyPath([...JS.map(q => [q[0], q[1] - 4 * K]), ...JS.slice().reverse().map(q => [q[0] - 2 * K, q[1] + 12 * K])])); o.filter = 'none';
    const q = pg(-40, 96), g2 = o.createRadialGradient(q[0], q[1], 0, q[0], q[1], 40 * K); g2.addColorStop(0, 'rgba(96,74,112,0.4)'); g2.addColorStop(1, 'rgba(96,74,112,0)'); o.fillStyle = g2; o.fill(G.neck);
    o.filter = `blur(${4 * S}px)`; ribbon(o, lockF.map(q2 => [q2[0] + 11 * K, q2[1] + 3 * K, q2[2] * 0.62]), '#5A4470', 0.3); o.filter = 'none'; o.restore(); // the shadow her hair lays on her throat
    { const excl = new Path2D(); excl.rect(0, 0, DW, DH); excl.addPath(G.face); o.save(); o.clip(excl, 'evenodd'); inkLine(o, G.nfS, 2.4 * k, 0.85, { e0: 0.5, e1: 0.6 }); o.restore(); } }
  wonderFace(o, H, G);
  { // the shadow her hair lays on her face, and the rib of her collar and cuff
    o.save(); o.clip(G.face); o.filter = `blur(${4 * S}px)`; ribbon(o, wonderLock(...G.LKF[0]).map(q => [q[0] + 12 * K, q[1] + 3 * K, q[2] * 0.6]), '#6A5078', 0.22); o.restore();
    o.save(); o.clip(G.collar); o.strokeStyle = 'rgba(30,26,34,0.34)'; o.lineCap = 'butt'; for (let i = 1; i < G.cS.length - 1; i += 1) { const q = G.cS[i]; if (i % 2) strokeLine(o, [[q[0], q[1] + 1.5 * K], [q[0] + (q[0] - pg(-6, 0)[0]) * 0.03, q[1] + 9 * K]], 1.4 * k, 1); } o.restore();
    o.save(); o.clip(G.cuff); o.strokeStyle = 'rgba(30,26,34,0.32)'; for (let c = -29; c <= 29; c += 3.4) strokeLine(o, [G.cuffAt(-7, c), G.cuffAt(16, c * 1.04)], 1.4 * k, 1); o.restore(); }
  { o.save(); o.clip(lockPath); o.setTransform(1, 0, 0, 1, 0, 0); o.drawImage(snap, 0, 0); o.restore(); } // the lock beside her face, clean again
  wonderHand(o, H, G, erase);
  if (flow) { // on the back of her hand the line has begun to draw: a fine vine, the blue of the river
    const m = G.FG[1][0], w = G.wc, at = (t, c) => [lerp(w[0], m[0], t) + G.pe[0] * c * K, lerp(w[1], m[1], t) + G.pe[1] * c * K], C1 = '#1C86A8';
    o.save(); o.clip(G.palm); inkLine(o, [at(0.06, -4), at(0.3, 5), at(0.52, -3), at(0.72, 4), at(0.86, 0)], 1.5 * k, 0.75, { col: C1 }); inkLine(o, [at(0.4, 2), at(0.52, 12), at(0.7, 16)], 1.2 * k, 0.7, { col: C1 }); inkLine(o, [at(0.2, 2), at(0.3, -9), at(0.46, -14)], 1.2 * k, 0.7, { col: C1 });
    for (const [t, c, an, len] of [[0.18, -1, -0.9, 9], [0.3, 5, 0.9, 10], [0.44, 0, -1.0, 9], [0.56, -2, 0.9, 9], [0.68, 3, -0.9, 8], [0.8, 2, 0.8, 7], [0.7, 16, 0.2, 9], [0.46, -14, -0.3, 9]]) { const q = at(t, c), d = Math.atan2(m[1] - w[1], m[0] - w[0]) + an; o.fillStyle = 'rgba(40,170,196,0.5)'; o.fill(polyPath(petalPts(q[0], q[1], d, len * K * 0.56, 0.3))); o.strokeStyle = C1; o.lineWidth = 0.9 * k; o.globalAlpha = 0.7; o.stroke(polyPath(petalPts(q[0], q[1], d, len * K * 0.56, 0.3))); o.globalAlpha = 1; }
    for (const [t, c, rr] of [[0.12, 8, 1.3], [0.36, -14, 1.5], [0.6, 12, 1.2], [0.9, -6, 1.3], [0.5, 20, 1.1]]) { const q = at(t, c); o.fillStyle = 'rgba(224,33,138,0.6)'; o.beginPath(); o.arc(q[0], q[1], rr * K * 0.6, 0, TAU); o.fill(); } o.restore(); }
  oc.river = R; oc.head = H.C || [596, 592];
  return oc; // (not finished: the film adds the vignette and the grain to every frame)
}
