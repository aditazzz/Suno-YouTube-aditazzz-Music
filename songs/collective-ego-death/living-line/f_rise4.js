// Fourth cut: the rise out of the hammock, for the film. The same picture as look frames 9 and 1 (L4.rise in a_look4.js,
// which is the review page's file and stays as it is), with three differences: she wears her grey sweater (Adita's note of
// Nov 29: "Maybe her clothes more modern jeans and grey sweater"), flow = false leaves out everything that pours out of her
// (the river and its colour), so that the film can let it pour, and the picture comes back raw: the scene finishes it.
// Needs f_people, f_bloom, f_cradle, a_look4 (orchid, sprig, handUp, L4.bands, L4.splash).
function rise4({ paper = false, flow = true } = {}) {
  const [oc, o] = L4.plate(), L = paper ? [-0.8, 0.38, 0.5] : [0.8, -0.38, 0.5], OX = 560, OY = 596, SC = 1.3, ROT = -0.34, her = bustOf(HER, OX, OY, SC, ROT, 1), T = her.T, J = JEWEL, r = rng(31), ka = paper ? 2.2 : 1;
  const inv = ([px, py]) => { const dx = (px - OX) / SC, dy = (py - OY) / SC, c = Math.cos(ROT), s = Math.sin(ROT); return [c * dx + s * dy, -s * dx + c * dy]; };
  // the river leaves her head along the part, from the front of her crown to the back of it, and pours over her to the right
  const E0 = [10, -152], E1 = [-140, -105], IN = [T(E0), [466, 296], [498, 204], [615, 160], [800, 190], [1050, 330], [1400, 495], [1960, 615]], OUT = [T(E1), [212, 438], [122, 300], [175, 140], [380, 35], [760, -15], [1300, 30], [1960, 70]];
  const R = river(IN, OUT, [0, 0.045, 0.17, 0.205, 0.34, 0.375, 0.5, 0.62, 0.655, 0.79, 0.93, 1]), P = cloisonne(), starts = [0.1, 0.15, 0.12, 0.18, 2, 0.16, 0.11, 0.13, 0.17, 0.13, 0.1];
  if (flow) stains(o, [[700, 190, 320, '#7A3FD0', 0.15 * ka], [1060, 250, 360, '#14B8C4', 0.12 * ka], [1400, 430, 400, '#E0218A', 0.13 * ka], [1760, 470, 380, '#F28A1E', 0.12 * ka], [930, 560, 300, '#2A4FD0', 0.07 * ka], [240, 300, 300, '#F4C92E', 0.1 * ka], [190, 560, 260, '#F28A1E', 0.09 * ka]]);
  if (flow) for (const [x, y, rad, col, sd] of [[170, 520, 150, '#F28A1E', 2], [300, 150, 120, '#F4C92E', 3], [1130, 700, 130, '#14B8C4', 4], [860, 96, 110, '#E0218A', 5], [1690, 760, 120, '#A6D12E', 6], [1240, 520, 100, '#7A3FD0', 7]]) L4.splash(o, x, y, rad, col, { a: paper ? 0.24 : 0.07, seed: sd });
  // the hammock she is rising out of: the far rim and the far side of the net, the ring it is gathered to and its rope
  const RR = [1800, 868], FR = [[-80, 880], [250, 912], [600, 928], [950, 922], [1300, 902], [1580, 880], RR], NR = [[-80, 940], [250, 985], [600, 1004], [950, 1000], [1300, 966], [1580, 918], RR], KL = [[-80, 1120], [250, 1180], [600, 1200], [950, 1186], [1300, 1100], [1580, 990], RR], NN = 110, U1 = 0.9;
  { const [fc, fx] = mkD(), far = netBetween(fx, FR, NR, { a: 0.42, w: 1.0, u0: 0, u1: U1, n: NN }); ribbon(fx, curvePts(FR, 0, U1, 3), WIRE, 0.8);
    const [a, b] = far.at(U1), kl = curvePts(KL, U1, U1, 1, 1)[0];
    for (let j = 0; j <= 5; j++) ribbon(fx, [[RR[0], RR[1], 1.8], [lerp(a[0], b[0], j / 5), lerp(a[1], b[1], j / 5), 1.8]], WIRE, 0.85);
    for (let j = 1; j <= 5; j++) ribbon(fx, [[RR[0], RR[1], 1.8], [lerp(b[0], kl[0], j / 5), lerp(b[1], kl[1], j / 5), 1.8]], WIRE, 0.85);
    const rp = circlePts(RR[0], RR[1], 13, 30); rp.push(rp[0]); ribbon(fx, rp.map(q => [q[0], q[1], 4.5]), WIRE); const rope = []; for (let i = 0; i <= 60; i++) { const t = i / 60; rope.push([lerp(RR[0], 1990, t), lerp(RR[1], 850, t), 6.5 + 1.5 * Math.sin(i * 1.7)]); } ribbon(fx, rope, WIRE);
    lineLayer(o, fc, L, { inlay: { bloom: [0.1, 0.14] } }); }
  if (flow) {
  // where the pattern leaves the river it flowers: a spray of orchids on an arching stem (the orchid of the second verse)
  const OR = [[1412, 650, 158, -0.22, 0.95, 1, '#8E1458', '#E0218A'], [1642, 604, 126, 0.2, 0.86, 2, '#5A2AA0', '#F28A1E'], [1800, 716, 94, 0.45, 0.76, 3, '#8E1458', '#E0218A'], [1796, 300, 108, -0.5, 0.84, 4, '#0E6F86', '#E0218A']];
  const M = OR.map(q => [q[0], q[1], q[2]]), inM = (x, y, k = 1) => M.some(([mx, my, mr]) => Math.hypot(x - mx, y - my) < mr * k);
  riverHair(P, R, { part: 'inner', starts, plain: [4] });
  L4.bands(P, R, starts, { skipEye: (x, y) => inM(x, y, 1.3) });
  riverHair(P, R, { part: 'edges' });
  // the colour runs: drips fall from the lower edge (never onto her), plumes and tendrils leave it
  const floor = x => x < 630 ? 360 : x < 730 ? 415 : x < 900 ? 590 : 860;
  for (let i = 0; i < 44; i++) { const t = lerp(0.3, 0.995, (i + r()) / 44), q = R.pt(0, t), len = Math.min((26 + 340 * Math.pow(r(), 1.7)) * (t < 0.45 ? 0.5 : 1), floor(q[0]) - q[1] - 24); if (len < 14 || inM(q[0], q[1], 1.05)) continue; drip(P, q[0], q[1] + 2, len, J[(r() * J.length) | 0]); }
  for (const [t, dx, dy, c] of [[0.37, 120, 120, 1], [0.47, 170, 200, -1], [0.6, 120, 230, 1]]) { const q = R.pt(0, t); plume(P, [q, [q[0] + dx * 0.25, q[1] + dy * 0.45], [q[0] + dx * 0.7, q[1] + dy * 0.85], [q[0] + dx, q[1] + dy]], { curl: c, barb: 26, w: 4.6 }); }
  for (const [kv, t, a2, len, c, sd] of [[11, 0.05, 2.75, 130, 1, 3], [11, 0.1, 3.3, 110, -1, 5], [11, 0.02, 2.3, 90, -1, 11], [0, 0.53, 1.5, 190, -1, 9]]) { const q = R.pt(kv, t); tendril(P, q[0], q[1], a2, len, { curl: c, seed: sd }); }
  { const s0 = R.pt(0, 0.74); stemLine(P, [[s0[0], s0[1] - 6], [1262, 548], [1370, 640], [1520, 668], [1680, 640], [1800, 662], [1868, 622], [1898, 566]], 5.5, 2.2);
    stemLine(P, [[1796, 300], [1846, 216], [1892, 150], [1950, 100]], 3.6, 2); orchidBud(P, 1846, 216, -0.25, 46, '#0E6F86'); orchidBud(P, 1890, 152, -1.0, 34, '#0E6F86');
    orchidBud(P, 1868, 622, 0.5, 52); orchidBud(P, 1898, 566, -0.9, 40);
    for (const [x, y, rad, rot, sq, seed, throat, lip] of OR) orchid(P, x, y, rad, { rot, sq, seed, throat, lip, nV: clamp(rad / 150, 0.6, 1) });
    // and on the far side of her, a sprig of leaves grows from the turn of the river
    sprig(P, [[168, 318], [112, 246], [74, 160], [58, 66]], { n: 8, len: 66, cols: J, seed: 5 }); sprig(P, [[150, 372], [92, 452], [60, 548], [52, 650]], { n: 7, len: 58, cols: J, seed: 8 }); }
  P.flush(o, L, { glow: [0.17, 0.12] });
  dust(o, 800, (i, r) => { const t = lerp(0.3, 1, r()), q = R.pt(0, t), d = Math.pow(r(), 1.8) * Math.min(460, floor(q[0]) - q[1]); return [q[0] + (r() - 0.5) * 80 - d * 0.12, q[1] + 14 + d, (1 - d / 480) * smooth(0.3, 0.5, t)]; }, { cols: ['#FFF2D6', ...J], rmax: 2.3 });
  }
  // her: the hair she wears down hangs straight; along the part the top of it lifts into the river
  const extra = [], n0 = [-0.299, -0.954], ch = Math.hypot(E1[0] - E0[0], E1[1] - E0[1]);
  for (let j = 0; j < 20; j++) { const v = (j + 0.5) / 20 * R.K, a = inv(R.pt(v, 0)), w = clamp(Math.hypot(a[0] - E0[0], a[1] - E0[1]) / ch), bl = 30 * Math.sin(Math.PI * w) - 7, s0 = [a[0] + n0[0] * bl, a[1] + n0[1] * bl]; extra.push([[s0, [s0[0] + n0[0] * 12, s0[1] + n0[1] * 12], inv(R.pt(v, 0.035)), inv(R.pt(v, 0.07))], { w0: 11, w1: 13, amp: 0.8, wl: 120, ph: j * 1.7 }]); }
  drawHer(o, her, { life: 1, hair: 'long', wear: 'sweater', L, print: paper, hairO: flow ? { extra } : {} });
  if (flow) { // the pattern has reached her skin: points of colour along her cheekbone
    const P2 = cloisonne();
    [[32, -9, 2.6, IVORY], [36, 1, 3.6, J[1]], [44, 9, 4.6, J[0]], [55, 14, 4.0, J[6]], [66, 16, 3.1, J[3]], [76, 15, 2.3, J[1]], [84, 12, 1.7, IVORY]].forEach(([x, y, rr, col]) => { const q = T([x, y]); P2.cell(circlePts(q[0], q[1], rr, 12), mix(col, '#FFFFFF', 0.3), mix(col, '#07060A', 0.25), [q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], { wire: 0.8, shadow: 0.25 }); });
    P2.flush(o, L, { glow: [0.1, 0.08] }); }
  // her hand, lifted to her chin: the tip of her middle finger just touches it
  const SK = printMat(lifeMat('skin', 1), paper && 0.42, PRINTSTIP), CL = paper ? PRINTGREY : GREYKNIT, HD = [-0.62, -0.785], HL = 232, hk = HL / 150, tip = T([80, 100]), HW = [tip[0] + 6 - (9 * HD[1] + 150 * HD[0]) * hk, tip[1] + 10 - (-9 * HD[0] + 150 * HD[1]) * hk], FA = [0.18, 0.984];
  // on the dark plate the back of her hand faces us flat, where the skin ramp sits at its terracotta middle: lift the ramp so the hand is the skin of her face
  const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t)), HSK = paper ? SK : { ...SK, ramp: [lerp3(SK.ramp[0], SK.ramp[1], 0.3), lerp3(SK.ramp[1], SK.ramp[2], 0.5), SK.ramp[2]] };
  handUp4(o, HW, HD, HL, { L, SK: HSK, CL, fill: paper ? 0.62 : 0.84, sleeveFill: paper ? 0.84 : 0.8, glowAmt: paper ? 0.08 : 0.3, stip: paper ? 0.28 : 1, cast: paper ? 0 : 1, ink: paper ? PRINTINK : null, arm: [[HW[0] + FA[0] * 320, HW[1] + FA[1] * 320, 47], [HW[0] + FA[0] * 160, HW[1] + FA[1] * 160, 41], [HW[0] + FA[0] * 10, HW[1] + FA[1] * 10, 32]], on: her });
  { // the near side of the net, in front of her; where she rises out of it its diamonds fill with colour and become the first tiles
    o.save(); o.fillStyle = 'rgba(7,6,10,0.42)'; o.fill(polyPath([...curvePts(NR, 0, U1, 1, 90), ...curvePts(KL, 0, U1, 1, 90).reverse()])); o.restore(); // what is inside the hammock is seen through its net
    const [nc, nx] = mkD(), nr = netBetween(nx, NR, KL, { a: 0.85, w: 1.3, u0: 0, u1: U1, n: NN }); ribbon(nx, curvePts(KL, 0, U1, 2.2), WIRE, 0.9); ribbon(nx, curvePts(NR, 0, U1, 5.5), PRIMARY);
    if (flow) { const P3 = cloisonne(), m = 5, du = U1 / NN, rq = rng(77), cols = [...J, IVORY, IVORY];
    for (let i = -m; i <= NN; i++) for (let dj = 1; dj <= 2 * m - 1; dj++) { const j = i + dj, ui = (i + j) / 2, v0 = dj / (2 * m); if (ui < 0 || ui + 1 > NN) continue;
      const c = nr.pt((ui + 0.5) * du, v0), pr = 0.92 * Math.exp(-Math.pow((c[0] - 700) / 340, 2)) * (1 - 0.3 * v0); if (rq() > pr) continue;
      const q = [nr.pt(ui * du, v0), nr.pt((ui + 0.5) * du, v0 - 0.5 / m), nr.pt((ui + 1) * du, v0), nr.pt((ui + 0.5) * du, v0 + 0.5 / m)].map(p => [lerp(p[0], c[0], 0.16), lerp(p[1], c[1], 0.16)]), col = cols[(rq() * cols.length) | 0];
      P3.cell(q, mix(col, '#FFFFFF', 0.16), mix(col, '#07060A', 0.4), [q[1][0], q[1][1], q[3][0], q[3][1]], { wire: 0.9, shadow: 0.3 }); }
    P3.flush(o, L, { glow: [0.14, 0.1] }); } lineLayer(o, nc, L); }
  if (paper) { toPrint(oc); faceMarks(o, her, { eye: 1, brow: 2.6, lash: 1, lv: 1 }); }
  oc.river = R; oc.head = [OX, OY]; oc.SC = SC; oc.ROT = ROT; return oc; // no finish(): the scene adds vignette and grain itself
};
// Her raised hand for the film: handUp() of the look frames with a new cuff. Adita circled the old one on Nov 29 (a round-ended
// bar lying across her wrist, wider than the sleeve): here the cuff is the end of the sleeve itself, ribbed, going round her wrist.
function handUp4(out, W, dir, len, { L = [0.8, -0.38, 0.5], SK, CL, fill = 0.62, glowAmt = 0.3, nail = '#E0218A', arm = null, on = null, stip = 1, cast = 1, ink = null, sleeveFill = 0.84 } = {}) {
  const k = len / 150, vd = [dir[1], -dir[0]], G = ([v, u, r]) => { const q = [W[0] + (v * vd[0] + u * dir[0]) * k, W[1] + (v * vd[1] + u * dir[1]) * k]; return r === undefined ? q : [q[0], q[1], r * k]; }, sh = [-L[0] * 5, -L[1] * 5];
  const tube = pts => polyPath(tubePts(pts.map(G), 8));
  const F = [ // little, ring, middle, index: from the knuckle to the tip, each curled a little toward the thumb
    [[-27, 66, 8], [-28.5, 90, 7.4], [-27.5, 108, 6.6], [-25, 117, 5.6]],
    [[-11, 76, 8.8], [-12.5, 108, 8.2], [-11, 131, 7.2], [-8, 141, 6]],
    [[6, 80, 9.2], [5.5, 114, 8.6], [7.5, 138, 7.6], [11, 148, 6.2]],
    [[22, 76, 9], [24, 104, 8.4], [26.5, 124, 7.4], [30, 133, 6]]], TH = [[23, 20, 12], [35, 44, 10.6], [40.5, 66, 9], [43, 84, 7.4]];
  const palm = crPath([[-22, -10], [-27, 20], [-33, 50], [-35, 70], [-27, 82], [-11, 89], [6, 92], [22, 88], [32, 78], [34, 56], [30, 28], [24, -10]].map(G), true, 0.5), thumb = tube(TH), fingers = F.map(tube);
  const rowsS = { pitch: 2.1, step: 2.1, amp: 40, rmax: 0.9, jit: 0.7, gamma: 1.3 }, skin = (draw, r, o = {}) => drawHuman(out, draw, { L, fill, glowAmt, stip, b1: 0.62 * r * k, k1: 3.3 * r * k, b2: 4, k2: 12, rows: rowsS, ...SK, ...o });
  let sleeve = null, cuff = null; const line = (...ps) => { if (!ink) return; out.save(); out.strokeStyle = ink; out.lineWidth = 2.4 * k; out.lineJoin = 'round'; for (const q of ps) out.stroke(q); out.restore(); };
  let cuffAt = null;
  if (arm) { // the sleeve ends square at her wrist (no round end), and its cuff is a band of the sleeve itself: as wide as the sleeve, its two edges curved the same way, so that it goes round her wrist
    const tp = tubePts(arm, 8), n = crSample(arm, 8).length; tp.splice(n, 9); sleeve = polyPath(tp);
    const e = arm[arm.length - 1], q = arm[arm.length - 2], an = Math.atan2(e[1] - q[1], e[0] - q[0]), ax = Math.cos(an), ay = Math.sin(an), hw = e[2] * 1.08, cl = 19 * k, bl = 0.22 * hw;
    cuffAt = (c, s) => [e[0] + ax * (s + bl * (1 - (c / hw) ** 2)) - ay * c, e[1] + ay * (s + bl * (1 - (c / hw) ** 2)) + ax * c]; // c: across the arm, s: along it toward her hand
    const cp = []; for (let i = 0; i <= 20; i++) cp.push(cuffAt(lerp(-hw, hw, i / 20), 2)); for (let i = 20; i >= 0; i--) cp.push(cuffAt(lerp(-hw, hw, i / 20), -cl)); const cuffP = crPath(cp, true, 0.3); cuff = ctx => ctx.fill(cuffP); cuff.path = cuffP; cuff.hw = hw; cuff.cl = cl;
    line(sleeve); drawHuman(out, ctx => ctx.fill(sleeve), { L, fill: fill * sleeveFill, glowAmt: glowAmt * 0.4, stip, b1: 0.62 * e[2] * 1.3, k1: 3.3 * e[2] * 1.3, b2: 5, k2: 14, rows: { ang: an + Math.PI / 2 + 0.12, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 }, ...CL, seed: 49, shadow: on ? { dx: sh[0] * 2.4, dy: sh[1] * 2.4, blur: 11, alpha: 0.62 * cast, on } : null }); }
  line(thumb); skin(ctx => ctx.fill(thumb), 11, { seed: 19, shadow: on ? { dx: sh[0] * 1.6, dy: sh[1] * 1.6, blur: 7, alpha: 0.5 * cast, on } : null });
  line(palm, ...fingers); skin(ctx => { ctx.fill(palm); for (const f of fingers) ctx.fill(f); }, 12, { seed: 17, shadow: { dx: sh[0] * 1.6, dy: sh[1] * 1.6, blur: 7, alpha: 0.5 * cast, on: ctx => { if (on) on(ctx); ctx.fill(thumb); if (sleeve) ctx.fill(sleeve); } } });
  { out.save(); out.lineCap = 'round'; out.strokeStyle = 'rgba(52,20,12,0.55)'; // the creases between her fingers, and a hint of each knuckle
    for (let i = 0; i < 3; i++) { const a = F[i], b = F[i + 1], mid = j => G([(a[j][0] + b[j][0]) / 2, (a[j][1] + b[j][1]) / 2]); strokeLine(out, crSample([mid(0), mid(1), mid(2)], 6), 1.5 * k, 0.75); }
    out.strokeStyle = 'rgba(52,20,12,0.28)'; for (const f of F) { const c = G([f[0][0], f[0][1] + 5]), d = 5 * k; strokeLine(out, [[c[0] - vd[0] * d, c[1] - vd[1] * d], [c[0] + dir[0] * 2 * k, c[1] + dir[1] * 2 * k], [c[0] + vd[0] * d, c[1] + vd[1] * d]], 1.3 * k, 1); }
    out.restore(); }
  for (const [f, wk] of [...F.map(f => [f, 0.74]), [TH, 0.5]]) { // her nails, in colour
    const a = f[2], b = f[3], an = Math.atan2(...((p, q) => [q[1] - p[1], q[0] - p[0]])(G([a[0], a[1]]), G([b[0], b[1]]))), c = G([b[0], b[1]]), rx = b[2] * wk * k, ry = 7.6 * k, cx = c[0] - Math.cos(an) * 1.5 * k, cy = c[1] - Math.sin(an) * 1.5 * k;
    const g = out.createLinearGradient(cx - Math.cos(an) * ry, cy - Math.sin(an) * ry, cx + Math.cos(an) * ry, cy + Math.sin(an) * ry); g.addColorStop(0, mix(nail, '#3A0820', 0.3)); g.addColorStop(0.55, nail); g.addColorStop(1, mix(nail, '#FFFFFF', 0.35));
    out.save(); out.fillStyle = g; out.beginPath(); out.ellipse(cx, cy, ry, rx, an, 0, TAU); out.fill(); out.strokeStyle = 'rgba(52,20,12,0.45)'; out.lineWidth = 0.9 * k; out.stroke(); out.restore(); }
  if (cuff) { const e = arm[arm.length - 1]; line(cuff.path); drawHuman(out, cuff, { L, fill: fill * sleeveFill * 1.12, glowAmt: glowAmt * 0.4, stip, b1: 0.62 * e[2], k1: 3.3 * e[2], b2: 3, k2: 16, rows: { ang: Math.atan2(dir[1], dir[0]) + Math.PI / 2, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 }, ...CL, seed: 51, shadow: { dx: sh[0] * 0.8, dy: sh[1] * 0.8, blur: 4, alpha: 0.45 * cast, on: ctx => { ctx.fill(palm); ctx.fill(thumb); } } });
    out.save(); out.clip(cuff.path); out.strokeStyle = 'rgba(12,12,18,0.3)'; out.lineWidth = 1.5 * k; out.lineCap = 'round'; for (let c = -cuff.hw + 4 * k; c < cuff.hw - 2 * k; c += 5.2 * k) { const a = cuffAt(c, -cuff.cl + 2.5 * k), b = cuffAt(c, -1.5 * k); out.beginPath(); out.moveTo(a[0], a[1]); out.lineTo(b[0], b[1]); out.stroke(); } out.restore(); } // the ribbing of the cuff
  return { G, palm, thumb, fingers, sleeve };
}
