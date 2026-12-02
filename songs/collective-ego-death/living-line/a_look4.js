// Look frames for the fourth cut (Nov 29): stills that answer her notes on the third cut, one per note, and the canvas
// she re-sent ("I'm kind of obsessed with this"): dense pattern, ink line and saturated colour, in the film's own hand.
// Round 2 (same evening): her hair worn down, and the moment she rises from the hammock (rise, risePaper).
// Round 3 (same evening): "I don't want it to be cheesy spiritual which is how a lot of the mandala type things come off".
// No medallions any more: orchids, leaf sprigs and thrown paint in the rise, the great wave at the peak, and the math frame.
// Rendered on her Mac as a test study: test anim look4 people,bloom,objects,cradle,phone,a_look4 1.5 0 10 1 1
const L4 = {};
L4.plate = () => { const [oc, o] = mkD(); o.save(); o.setTransform(1, 0, 0, 1, 0, 0); o.drawImage(neutralPlate(), 0, 0); o.restore(); return [oc, o]; };
// every band of the river is a strip of patches: colour, then ink, then colour again, never the same twice
L4.bands = (P, R, starts, { skipEye = null } = {}) => { const J = JEWEL;
  bandVine(P, R, 0, { t0: starts[0], cols: ['#0FA37F', '#A6D12E', '#14B8C4'] });
  bandScales(P, R, 1, { t0: starts[1], t1: 0.6, cols: [J[5], J[7], J[6], J[0]] }); bandTiles(P, R, 1, { t0: 0.62, t1: 0.8, rows: 3, cols: [IVORY, INKCELL], check: true, fade: 0.02, long: 1 }); bandTiles(P, R, 1, { t0: 0.82, rows: 3, cols: [J[1], J[2], J[8], IVORY], fade: 0.02, seed: 3, ink: 0.15 });
  bandBeads(P, R, 2, { t0: starts[2], cols: J });
  bandInk(P, R, 3, { t0: starts[3], t1: 0.57, rows: 2 }); bandTiles(P, R, 3, { t0: 0.59, rows: 3, cols: J, fade: 0.02, seed: 12, ink: 0.22 });
  bandPeacock(P, R, 5, { t0: starts[5], skip: skipEye });
  bandFeather(P, R, 6, { t0: starts[6], t1: 0.5 }); bandScales(P, R, 6, { t0: 0.52, t1: 0.78, cols: [J[1], J[3], J[2], IVORY], fade: 0.02, seed: 9 }); bandTiles(P, R, 6, { t0: 0.8, rows: 3, cols: [IVORY, INKCELL], check: true, fade: 0.02, long: 1 });
  bandBeads(P, R, 7, { t0: starts[7], cols: [J[6], J[5], IVORY, J[0]], seed: 8 });
  bandTiles(P, R, 8, { t0: starts[8], t1: 0.68, rows: 2, cols: [J[0], J[3], J[6], IVORY], seed: 5, ink: 0.2 }); bandInk(P, R, 8, { t0: 0.7, rows: 2, seed: 7 });
  bandScales(P, R, 9, { t0: starts[9], t1: 0.66, rows: 2, cols: [IVORY, J[6], J[5]], seed: 4 }); bandFeather(P, R, 9, { t0: 0.68, rows: 2, lenK: 2.2 });
  bandVine(P, R, 10, { t0: starts[10], cols: ['#0FA37F', '#A6D12E', '#14B8C4'], seed: 6 });
};
// An orchid ("does the orchid ever ask if it's the rarest one that's grown?"), drawn the way the film drew its orchid: ink petals
// with engraved veins, colour only in the throat and on the lip. rot turns the flower, sq < 1 turns it a little away from us.
function orchid(P, x, y, R, { rot = 0, sq = 1, throat = '#8E1458', lip = '#E0218A', lipTip = '#F4C92E', seed = 1, a = 1, nV = 1 } = {}) {
  const cr = Math.cos(rot), sr = Math.sin(rot), nz = makeNoise(seed + 3), G = (u, v) => [x + u * sq * cr + v * sr, y + u * sq * sr - v * cr];
  const pet = (ang, len, phi, pow, { c0, c1 = '#0B0910', n = 14, cy = 0, ruffle = 0.035, warp = 0.5, wire = 1.3, vw = 1, vcol = WIRE, shadow = 0.5 } = {}) => {
    const Rf = f => len * R * Math.pow(Math.max(0, Math.cos(f / phi * Math.PI / 2)), pow) * (1 + ruffle * nz(f * 5 + ang * 3, seed * 1.7));
    const pt = (rho, f) => { const fw = ang + f * (1 - warp + warp * Math.pow(rho, 0.75)), r = rho * Rf(f); return G(r * Math.cos(fw), cy * R + r * Math.sin(fw)); };
    const out = []; for (let i = 0; i <= 56; i++) out.push(pt(1, lerp(-phi, phi, i / 56)));
    const b = pt(0, 0), t = pt(1, 0), nn = Math.max(5, Math.round(n * nV));
    P.cell(out, c0, c1, [b[0], b[1], lerp(b[0], t[0], 0.8), lerp(b[1], t[1], 0.8)], { a, wire, shadow, engrave: lx => {
      for (let j = 1; j < nn; j++) { const f = lerp(-phi, phi, j / nn) * 0.95, pts = []; for (let k = 0; k <= 26; k++) { const rho = 0.07 + 0.9 * k / 26; const q = pt(rho, f); pts.push([q[0], q[1], vw * (0.3 + 0.9 * Math.sin(Math.PI * Math.pow(rho, 0.55)))]); } ribbon(lx, pts, vcol, 0.85 * a); } } });
    return pt;
  };
  const ink = mix(throat, '#050408', 0.45);
  pet(Math.PI / 2, 0.88, 0.56, 0.55, { c0: ink, n: 12 }); pet(-0.86, 0.82, 0.56, 0.55, { c0: ink, n: 12 }); pet(Math.PI + 0.86, 0.82, 0.56, 0.55, { c0: ink, n: 12 }); // three sepals
  pet(Math.PI - 0.16, 1, 1.2, 0.42, { c0: throat, n: 26 }); pet(0.16, 1, 1.2, 0.42, { c0: throat, n: 26 }); // two broad petals
  // the lip (round 5, Adita's note of Nov 29: two round lobes beside one long hanging lobe read as something else entirely).
  // It is now one wide scalloped fan, wider than it is long, yellow at the throat and running into the lip colour, with a few
  // dark spots on the throat as real orchids have, under a small round column. Nothing round sits beside anything long, and
  // nothing hangs. (Two small wings beside the column were tried and dropped: with the column they read as a little face.)
  // RULE: no part of any flower may read as anatomy. Look at every flower enlarged, at every angle it is used at.
  { const FL = 0.4 * R, PH = 1.04, M = 5, by = -0.02 * R, fr = f => FL * Math.pow(Math.max(0, Math.cos(f / PH * Math.PI / 2)), 0.2) * (0.85 + 0.15 * Math.pow(Math.abs(Math.sin(Math.PI * M * (f + PH) / (2 * PH))), 0.55));
    const fp = (rho, f) => { const r = rho * fr(f), w = -Math.PI / 2 + f; return G(r * Math.cos(w), by + r * Math.sin(w)); };
    const out = [fp(0, 0)]; for (let i = 0; i <= 90; i++) out.push(fp(1, lerp(-PH, PH, i / 90)));
    const b = fp(0, 0), t = fp(1, 0);
    P.cell(out, lipTip, lip, [b[0], b[1], t[0], t[1]], { a, wire: 1.1, shadow: 0.3, engrave: lx => {
      for (let j = 1; j < 2 * M; j++) { const f = lerp(-PH, PH, j / (2 * M)), pts = []; for (let k = 0; k <= 16; k++) { const rho = 0.14 + (j % 2 ? 0.78 : 0.7) * k / 16, q = fp(rho, f); pts.push([q[0], q[1], 0.7 * (0.35 + 0.8 * Math.sin(Math.PI * Math.pow(rho, 0.6)))]); } ribbon(lx, pts, WIRE, 0.8 * a); } } });
    if (R > 70) for (const f of [-0.5, 0, 0.5]) { const q = fp(0.34, f), rr = Math.max(1.7, 0.017 * R); P.cell(circlePts(q[0], q[1], rr, 10), '#7A1030', '#3A0820', [q[0], q[1] - rr, q[0], q[1] + rr], { a, wire: 0, shadow: 0 }); } }
  const c = G(0, 0.02 * R); P.cell(circlePts(c[0], c[1], 0.066 * R, 16), IVORY, mix(IVORY, lipTip, 0.5), [c[0], c[1] - 0.07 * R, c[0], c[1] + 0.07 * R], { a, wire: 1.0, shadow: 0.3 });
}
// a closed bud on its stalk, and a stem that carries flowers: [[x, y]] guide points, widest at its foot
function orchidBud(P, x, y, ang, len, col = '#8E1458') { P.cell(petalPts(x, y, ang, len, 0.3), mix(col, '#050408', 0.3), '#0B0910', [x, y, x + Math.cos(ang) * len, y + Math.sin(ang) * len], { wire: 1.2, shadow: 0.4, engrave: lx => { for (const v of [-0.5, 0, 0.5]) { lx.lineWidth = 0.8; lx.beginPath(); lx.moveTo(x, y); lx.quadraticCurveTo(x + Math.cos(ang + v * 0.5) * len * 0.5, y + Math.sin(ang + v * 0.5) * len * 0.5, x + Math.cos(ang) * len * 0.96, y + Math.sin(ang) * len * 0.96); lx.stroke(); } } }); }
function stemLine(P, guide, w0 = 5, w1 = 2, col = WIRE) { const sm = crSample(guide, 18), n = sm.length; P.line(sm.map((q, i) => [q[0], q[1], lerp(w0, w1, i / (n - 1))]), col); return sm; }
// a sprig: ink leaves alternating along a stem, the way they grow
function sprig(P, guide, { n = 8, len = 60, wid = 0.26, t0 = 0.12, cols = null, seed = 1 } = {}) {
  const sm = stemLine(P, guide, 3.2, 1.2), r = rng(seed), m = sm.length;
  for (let i = 0; i < n; i++) { const u = lerp(t0, 1, (i + 0.5) / n), k = Math.min(m - 2, (u * (m - 1)) | 0), q = sm[k], d = Math.atan2(sm[k + 1][1] - q[1], sm[k + 1][0] - q[0]), sg = i % 2 ? 1 : -1, an = d + sg * (0.75 + 0.2 * r()), l = len * (1 - 0.5 * u) * (0.85 + 0.3 * r());
    if (cols && r() < 0.35) { const c = cols[(r() * cols.length) | 0]; P.cell(petalPts(q[0], q[1], an, l, wid), mix(c, '#FFFFFF', 0.25), mix(c, '#07060A', 0.3), [q[0], q[1], q[0] + Math.cos(an) * l, q[1] + Math.sin(an) * l], { wire: 1.1, shadow: 0.4 }); } else leafInk(P, q[0], q[1], an, l, wid); }
  const e = sm[m - 1], d = Math.atan2(e[1] - sm[m - 2][1], e[0] - sm[m - 2][0]); leafInk(P, e[0], e[1], d, len * 0.5, wid);
}
// "what we actually are": she is alive, and her hair is the gold line. It rises off her head and pours across the frame,
// and the further it gets from her the more it is pattern and colour.
L4.hero = () => {
  const [oc, o] = L4.plate(), L = [0.8, -0.38, 0.5], her = bustOf(HER, 430, 700, 1.6, -0.05, 1);
  const IN = [[405, 480], [430, 400], [500, 330], [640, 300], [860, 330], [1150, 470], [1520, 660], [2020, 780]], OUT = [[285, 480], [230, 390], [220, 250], [330, 110], [620, 30], [1050, 40], [1500, 90], [2020, 110]];
  const R = river(IN, OUT, [0, 0.045, 0.17, 0.205, 0.34, 0.375, 0.5, 0.62, 0.655, 0.79, 0.93, 1]), P = cloisonne(), J = JEWEL, r = rng(31);
  const starts = [0.24, 0.32, 0.28, 0.4, 2, 0.34, 0.27, 0.3, 0.38, 0.3, 0.25];
  stains(o, [[700, 190, 320, '#7A3FD0', 0.15], [1060, 250, 360, '#14B8C4', 0.12], [1400, 430, 400, '#E0218A', 0.13], [1760, 470, 380, '#F28A1E', 0.12], [930, 560, 300, '#2A4FD0', 0.08], [1240, 840, 320, '#A6D12E', 0.06], [300, 240, 240, '#F4C92E', 0.07]]);
  riverHair(P, R, { part: 'inner', starts, plain: [4] });
  L4.bands(P, R, starts);
  riverHair(P, R, { part: 'edges' });
  // the colour runs: drips fall from the lower edge, plumes and tendrils leave it
  const M = [[1490, 650, 290], [1010, 152, 118], [1880, 300, 170]], inM = (x, y, k = 1) => M.some(([mx, my, mr]) => Math.hypot(x - mx, y - my) < mr * k);
  for (let i = 0; i < 40; i++) { const t = lerp(0.27, 0.995, (i + r()) / 40), p = R.pt(0, t), len = (26 + 340 * Math.pow(r(), 1.7)) * (t < 0.42 ? 0.45 : 1); if (inM(p[0], p[1], 1.05)) continue; drip(P, p[0], p[1] + 2, len, J[(r() * J.length) | 0]); }
  for (const [t, dx, dy, c] of [[0.31, 150, 150, 1], [0.44, 170, 210, -1], [0.56, 120, 250, 1]]) { const p = R.pt(0, t), an = R.dir(0, t); plume(P, [p, [p[0] + dx * 0.25, p[1] + dy * 0.45], [p[0] + dx * 0.7, p[1] + dy * 0.85], [p[0] + dx, p[1] + dy]], { curl: c, barb: 26 }); }
  for (const [t, a2, len, c, sd] of [[0.2, -2.6, 150, 1, 3], [0.12, -2.9, 110, -1, 5], [0.36, 1.9, 200, 1, 7], [0.5, 1.5, 230, -1, 9], [0.3, -2.2, 120, -1, 11]]) { const top = a2 < 0, p = R.pt(top ? 11 : 0, t); tendril(P, p[0], p[1], a2, len, { curl: c, seed: sd }); }
  mandalaRings(P, 1880, 300, 170, [{ r: 0.62, len: 0.4, n: 20, kind: 'ink' }, { r: 0.5, len: 0.34, n: 18, half: 1, cols: [J[5], J[6]] }, { r: 0.36, len: 0.3, n: 14, cols: [IVORY] }, { r: 0.22, len: 0.28, n: 12, half: 1, cols: [J[0], J[3]] }, { r: 0.06, len: 0.24, n: 8, cols: [J[1]] }], { rot: 0.2 });
  mandalaRings(P, 1010, 152, 118, [{ r: 0.6, len: 0.42, n: 16, cols: [J[1], J[2]] }, { r: 0.44, len: 0.36, n: 14, half: 1, kind: 'ink' }, { r: 0.28, len: 0.32, n: 10, cols: [J[6], J[5]] }, { r: 0.08, len: 0.26, n: 7, cols: [IVORY] }], { rot: 0.5 });
  mandalaRings(P, 1490, 650, 290, [{ r: 0.68, len: 0.36, n: 30, kind: 'ink' }, { r: 0.6, len: 0.33, n: 30, half: 1, cols: [J[0], J[3]] }, { r: 0.51, len: 0.3, n: 24, cols: [IVORY] }, { r: 0.43, len: 0.28, n: 24, half: 1, cols: [J[1], J[2]] }, { r: 0.405, len: 0.02, n: 48, kind: 'dots', cols: [J[6], IVORY] },
    { r: 0.3, len: 0.26, n: 18, kind: 'ink' }, { r: 0.22, len: 0.24, n: 16, half: 1, cols: [J[5], J[6], J[7]] }, { r: 0.13, len: 0.2, n: 12, cols: [J[4], J[8]] }, { r: 0.04, len: 0.15, n: 8, half: 1, cols: [IVORY] }], { rot: -0.3 });
  P.flush(o, L, { glow: [0.17, 0.12] });
  dust(o, 800, (i, r) => { const t = lerp(0.26, 1, r()), p = R.pt(0, t), d = Math.pow(r(), 1.8) * 460; return [p[0] + (r() - 0.5) * 80 - d * 0.12, p[1] + 14 + d, (1 - d / 480) * smooth(0.26, 0.45, t)]; }, { cols: ['#FFF2D6', ...J], rmax: 2.3 });
  drawHer(o, her, { life: 1, hair: 'up', wear: 'coral', L });
  { // the pattern has reached her skin: points of colour that curve from her temple along her cheekbone
    const P2 = cloisonne(), T = her.T;
    [[30, -44, 2.2, IVORY], [25, -34, 3.0, J[1]], [24, -22, 3.8, J[0]], [28, -9, 4.6, J[6]], [36, 2, 3.8, J[3]], [46, 9, 3.0, J[1]], [56, 13, 2.3, J[4]], [65, 15, 1.7, IVORY]].forEach(([x, y, rr, col]) => { const q = T([x, y]); P2.cell(circlePts(q[0], q[1], rr, 12), mix(col, '#FFFFFF', 0.3), mix(col, '#07060A', 0.25), [q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], { wire: 0.8, shadow: 0.25 }); });
    P2.flush(o, L, { glow: [0.1, 0.08] }); }
  finish(oc, { vig: 0.5, vcx: 820, vcy: 560, grainAmt: 6 }); return oc;
};
// paint thrown at the plate: a wash laid in many thin layers that dries with an edge, and the spatter and runs round it
L4.splash = (o, x, y, rad, col, { a = 0.2, seed = 1, n = 46, layers = 14 } = {}) => {
  const r = rng(seed), N = 30, base = []; let b0 = 0.7; for (let i = 0; i < N; i++) { b0 = clamp(b0 + (r() - 0.5) * 0.5, 0.4, 1); base.push(b0); }
  o.save(); o.globalCompositeOperation = 'lighter'; o.fillStyle = col; o.strokeStyle = col; o.filter = `blur(${1.6 * S}px)`;
  for (let l = 0; l < layers; l++) { const pts = [], gr = 0.45 + 0.55 * (l + 1) / layers; for (let i = 0; i < N; i++) { const an = i / N * TAU, rr = rad * base[i] * gr * (0.9 + 0.2 * r()); pts.push([x + Math.cos(an) * rr, y + Math.sin(an) * rr * 0.82]); } const pp = crPath(pts, true, 0.5); o.globalAlpha = a * 2.4 / layers; o.fill(pp); if (l === layers - 1) { o.globalAlpha = a * 0.55; o.lineWidth = 2.2; o.stroke(pp); } }
  o.filter = 'none'; o.globalCompositeOperation = 'source-over';
  for (let i = 0; i < n; i++) { const an = r() * TAU, d = rad * (0.5 + 1.5 * Math.pow(r(), 1.6)), rr = 0.8 + 5.5 * Math.pow(r(), 3), px = x + Math.cos(an) * d, py = y + Math.sin(an) * d * 0.85; o.globalAlpha = 0.45 + 0.5 * r(); o.beginPath(); o.arc(px, py, rr, 0, TAU); o.fill(); }
  o.restore();
};
// A hand raised, its back to us: fingers up, thumb toward her face. W: the wrist on the page, dir: the unit vector the fingers
// point along, len: wrist to fingertip in px. arm: the forearm in its sleeve, [[x, y, r]] from below up to the wrist.
function handUp(out, W, dir, len, { L = [0.8, -0.38, 0.5], SK, CL, fill = 0.62, glowAmt = 0.3, nail = '#E0218A', arm = null, on = null, stip = 1, cast = 1, ink = null, sleeveFill = 0.84 } = {}) {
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
  if (arm) { sleeve = polyPath(tubePts(arm, 8)); const e = arm[arm.length - 1], q = arm[arm.length - 2], an = Math.atan2(e[1] - q[1], e[0] - q[0]), px = -Math.sin(an) * e[2] * 1.02, py = Math.cos(an) * e[2] * 1.02; cuff = ctx => { ctx.lineCap = 'round'; ctx.lineWidth = 15 * k; ctx.beginPath(); ctx.moveTo(e[0] - px, e[1] - py); ctx.lineTo(e[0] + px, e[1] + py); ctx.stroke(); };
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
  if (cuff) { const e = arm[arm.length - 1]; drawHuman(out, cuff, { L, fill: fill * sleeveFill * 1.12, glowAmt: glowAmt * 0.4, stip, b1: 0.62 * e[2], k1: 3.3 * e[2], b2: 3, k2: 16, rows: { ang: Math.atan2(dir[1], dir[0]) + Math.PI / 2, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 }, ...CL, seed: 51, shadow: { dx: sh[0] * 0.8, dy: sh[1] * 0.8, blur: 4, alpha: 0.45 * cast, on: ctx => { ctx.fill(palm); ctx.fill(thumb); } } }); }
  return { G, palm, thumb, fingers, sleeve };
}
// "When she emerges from the hammock can she literally look like this": the moment she rises out of the net. Her face is
// turned up, a hand is lifted to it, her hair is down, and along the part it lifts off her head and becomes pattern, ink
// and colour. paper = true pulls the print from the plate: the same drawing as ink and colour on paper.
L4.rise = (paper = false) => {
  const [oc, o] = L4.plate(), L = paper ? [-0.8, 0.38, 0.5] : [0.8, -0.38, 0.5], OX = 560, OY = 596, SC = 1.3, ROT = -0.34, her = bustOf(HER, OX, OY, SC, ROT, 1), T = her.T, J = JEWEL, r = rng(31), ka = paper ? 2.2 : 1;
  const inv = ([px, py]) => { const dx = (px - OX) / SC, dy = (py - OY) / SC, c = Math.cos(ROT), s = Math.sin(ROT); return [c * dx + s * dy, -s * dx + c * dy]; };
  // the river leaves her head along the part, from the front of her crown to the back of it, and pours over her to the right
  const E0 = [10, -152], E1 = [-140, -105], IN = [T(E0), [466, 296], [498, 204], [615, 160], [800, 190], [1050, 330], [1400, 495], [1960, 615]], OUT = [T(E1), [212, 438], [122, 300], [175, 140], [380, 35], [760, -15], [1300, 30], [1960, 70]];
  const R = river(IN, OUT, [0, 0.045, 0.17, 0.205, 0.34, 0.375, 0.5, 0.62, 0.655, 0.79, 0.93, 1]), P = cloisonne(), starts = [0.1, 0.15, 0.12, 0.18, 2, 0.16, 0.11, 0.13, 0.17, 0.13, 0.1];
  stains(o, [[700, 190, 320, '#7A3FD0', 0.15 * ka], [1060, 250, 360, '#14B8C4', 0.12 * ka], [1400, 430, 400, '#E0218A', 0.13 * ka], [1760, 470, 380, '#F28A1E', 0.12 * ka], [930, 560, 300, '#2A4FD0', 0.07 * ka], [240, 300, 300, '#F4C92E', 0.1 * ka], [190, 560, 260, '#F28A1E', 0.09 * ka]]);
  for (const [x, y, rad, col, sd] of [[170, 520, 150, '#F28A1E', 2], [300, 150, 120, '#F4C92E', 3], [1130, 700, 130, '#14B8C4', 4], [860, 96, 110, '#E0218A', 5], [1690, 760, 120, '#A6D12E', 6], [1240, 520, 100, '#7A3FD0', 7]]) L4.splash(o, x, y, rad, col, { a: paper ? 0.24 : 0.07, seed: sd });
  // the hammock she is rising out of: the far rim and the far side of the net, the ring it is gathered to and its rope
  const RR = [1800, 868], FR = [[-80, 880], [250, 912], [600, 928], [950, 922], [1300, 902], [1580, 880], RR], NR = [[-80, 940], [250, 985], [600, 1004], [950, 1000], [1300, 966], [1580, 918], RR], KL = [[-80, 1120], [250, 1180], [600, 1200], [950, 1186], [1300, 1100], [1580, 990], RR], NN = 110, U1 = 0.9;
  { const [fc, fx] = mkD(), far = netBetween(fx, FR, NR, { a: 0.42, w: 1.0, u0: 0, u1: U1, n: NN }); ribbon(fx, curvePts(FR, 0, U1, 3), WIRE, 0.8);
    const [a, b] = far.at(U1), kl = curvePts(KL, U1, U1, 1, 1)[0];
    for (let j = 0; j <= 5; j++) ribbon(fx, [[RR[0], RR[1], 1.8], [lerp(a[0], b[0], j / 5), lerp(a[1], b[1], j / 5), 1.8]], WIRE, 0.85);
    for (let j = 1; j <= 5; j++) ribbon(fx, [[RR[0], RR[1], 1.8], [lerp(b[0], kl[0], j / 5), lerp(b[1], kl[1], j / 5), 1.8]], WIRE, 0.85);
    const rp = circlePts(RR[0], RR[1], 13, 30); rp.push(rp[0]); ribbon(fx, rp.map(q => [q[0], q[1], 4.5]), WIRE); const rope = []; for (let i = 0; i <= 60; i++) { const t = i / 60; rope.push([lerp(RR[0], 1990, t), lerp(RR[1], 850, t), 6.5 + 1.5 * Math.sin(i * 1.7)]); } ribbon(fx, rope, WIRE);
    lineLayer(o, fc, L, { inlay: { bloom: [0.1, 0.14] } }); }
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
  // her: the hair she wears down hangs straight; along the part the top of it lifts into the river
  const extra = [], n0 = [-0.299, -0.954], ch = Math.hypot(E1[0] - E0[0], E1[1] - E0[1]);
  for (let j = 0; j < 20; j++) { const v = (j + 0.5) / 20 * R.K, a = inv(R.pt(v, 0)), w = clamp(Math.hypot(a[0] - E0[0], a[1] - E0[1]) / ch), bl = 30 * Math.sin(Math.PI * w) - 7, s0 = [a[0] + n0[0] * bl, a[1] + n0[1] * bl]; extra.push([[s0, [s0[0] + n0[0] * 12, s0[1] + n0[1] * 12], inv(R.pt(v, 0.035)), inv(R.pt(v, 0.07))], { w0: 11, w1: 13, amp: 0.8, wl: 120, ph: j * 1.7 }]); }
  drawHer(o, her, { life: 1, hair: 'long', wear: 'coral', L, print: paper, hairO: { extra } });
  { // the pattern has reached her skin: points of colour along her cheekbone
    const P2 = cloisonne();
    [[32, -9, 2.6, IVORY], [36, 1, 3.6, J[1]], [44, 9, 4.6, J[0]], [55, 14, 4.0, J[6]], [66, 16, 3.1, J[3]], [76, 15, 2.3, J[1]], [84, 12, 1.7, IVORY]].forEach(([x, y, rr, col]) => { const q = T([x, y]); P2.cell(circlePts(q[0], q[1], rr, 12), mix(col, '#FFFFFF', 0.3), mix(col, '#07060A', 0.25), [q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], { wire: 0.8, shadow: 0.25 }); });
    P2.flush(o, L, { glow: [0.1, 0.08] }); }
  // her hand, lifted to her chin: the tip of her middle finger just touches it
  const SK = printMat(lifeMat('skin', 1), paper && 0.42, PRINTSTIP), CL = paper ? PRINTCLOTH : lifeMat('cloth', 1), HD = [-0.62, -0.785], HL = 232, hk = HL / 150, tip = T([80, 100]), HW = [tip[0] + 6 - (9 * HD[1] + 150 * HD[0]) * hk, tip[1] + 10 - (-9 * HD[0] + 150 * HD[1]) * hk], FA = [0.18, 0.984];
  // on the dark plate the back of her hand faces us flat, where the skin ramp sits at its terracotta middle: lift the ramp so the hand is the skin of her face
  const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t)), HSK = paper ? SK : { ...SK, ramp: [lerp3(SK.ramp[0], SK.ramp[1], 0.3), lerp3(SK.ramp[1], SK.ramp[2], 0.5), SK.ramp[2]] };
  handUp(o, HW, HD, HL, { L, SK: HSK, CL, fill: paper ? 0.62 : 0.84, sleeveFill: paper ? 0.84 : 0.8, glowAmt: paper ? 0.08 : 0.3, stip: paper ? 0.28 : 1, cast: paper ? 0 : 1, ink: paper ? PRINTINK : null, arm: [[HW[0] + FA[0] * 320, HW[1] + FA[1] * 320, 47], [HW[0] + FA[0] * 160, HW[1] + FA[1] * 160, 41], [HW[0] + FA[0] * 10, HW[1] + FA[1] * 10, 32]], on: her });
  { // the near side of the net, in front of her; where she rises out of it its diamonds fill with colour and become the first tiles
    o.save(); o.fillStyle = 'rgba(7,6,10,0.42)'; o.fill(polyPath([...curvePts(NR, 0, U1, 1, 90), ...curvePts(KL, 0, U1, 1, 90).reverse()])); o.restore(); // what is inside the hammock is seen through its net
    const [nc, nx] = mkD(), nr = netBetween(nx, NR, KL, { a: 0.85, w: 1.3, u0: 0, u1: U1, n: NN }); ribbon(nx, curvePts(KL, 0, U1, 2.2), WIRE, 0.9); ribbon(nx, curvePts(NR, 0, U1, 5.5), PRIMARY);
    const P3 = cloisonne(), m = 5, du = U1 / NN, rq = rng(77), cols = [...J, IVORY, IVORY];
    for (let i = -m; i <= NN; i++) for (let dj = 1; dj <= 2 * m - 1; dj++) { const j = i + dj, ui = (i + j) / 2, v0 = dj / (2 * m); if (ui < 0 || ui + 1 > NN) continue;
      const c = nr.pt((ui + 0.5) * du, v0), pr = 0.92 * Math.exp(-Math.pow((c[0] - 700) / 340, 2)) * (1 - 0.3 * v0); if (rq() > pr) continue;
      const q = [nr.pt(ui * du, v0), nr.pt((ui + 0.5) * du, v0 - 0.5 / m), nr.pt((ui + 1) * du, v0), nr.pt((ui + 0.5) * du, v0 + 0.5 / m)].map(p => [lerp(p[0], c[0], 0.16), lerp(p[1], c[1], 0.16)]), col = cols[(rq() * cols.length) | 0];
      P3.cell(q, mix(col, '#FFFFFF', 0.16), mix(col, '#07060A', 0.4), [q[1][0], q[1][1], q[3][0], q[3][1]], { wire: 0.9, shadow: 0.3 }); }
    P3.flush(o, L, { glow: [0.14, 0.1] }); lineLayer(o, nc, L); }
  if (paper) { toPrint(oc); faceMarks(o, her, { eye: 1, brow: 2.6, lash: 1, lv: 1 }); finish(oc, { vig: 0.14, vcx: 820, vcy: 560, grainAmt: 5 }); }
  else finish(oc, { vig: 0.5, vcx: 820, vcy: 560, grainAmt: 6 });
  return oc;
};
// "we are made of stardust": a star bursts, and its dust settles into the two of them. They arrive head first, as points.
L4.stardust = () => {
  const [oc, o] = L4.plate(), her = bustOf(HER, 400, 770, 1.22, -0.04, 1), him = bustOf(HIM, 1520, 760, 1.22, 0.04, -1), SX = 960, SY = 300, R0 = 112, DC = ['#FFF2D6', '#FFF2D6', '#F6C9A0', '#A9CCEA', '#A9CCEA', '#F0A27C'];
  dust(o, 700, (i, r) => [r() * DW, r() * DH, 0.25 + 0.5 * r()], { seed: 3, rmax: 1.3, cols: ['#FFF2D6', '#A9CCEA', '#F6C9A0'] }); // the far field
  // two streams of dust leave the star and fall to where each of them stands
  const streams = [[[SX - 80, SY + 70], [700, 430], [520, 470], [380, 570]], [[SX + 80, SY + 70], [1220, 430], [1400, 470], [1540, 560]]].map(c => crSample(c, 40));
  const stream = (i, r) => { const st = streams[i & 1], u = Math.pow(r(), 0.8), k = u * (st.length - 1), j = Math.min(st.length - 2, k | 0), p = [lerp(st[j][0], st[j + 1][0], k - j), lerp(st[j][1], st[j + 1][1], k - j)], q = st[Math.min(st.length - 1, j + 2)], an = Math.atan2(q[1] - st[j][1], q[0] - st[j][0]) + Math.PI / 2, sp = (24 + 110 * Math.pow(u, 1.5)) * (r() + r() + r() - 1.5) * 0.9; return [p[0] + Math.cos(an) * sp, p[1] + Math.sin(an) * sp, 0.45 + 0.55 * r()]; };
  dust(o, 5200, stream, { seed: 5, rmax: 2.5, cols: DC });
  const fade = (top, bot) => (x, y) => { const n = 0.5 + 0.5 * Math.sin(x * 0.021 + y * 0.013) * Math.cos(y * 0.017 - x * 0.009); return clamp(1.2 - smooth(top, bot, y + 70 * (n - 0.5)) * 1.25); };
  arriving(o, t => drawHer(t, her, { life: 0.34, hair: 'pixie', eye: 0, L: [0.8, -0.38, 0.5], glowAmt: 0.5 }), fade(900, 1090), { seed: 11, box: [60, 480, 800, 1080] });
  arriving(o, t => drawHim(t, him, { life: 0.34, eye: 0, L: [-0.8, -0.38, 0.5], glowAmt: 0.5 }), fade(900, 1090), { seed: 12, box: [1120, 480, 1860, 1080] });
  // where they are still arriving, they are points of light
  for (const [f, sd] of [[her, 31], [him, 32]]) { o.save(); o.clip(f.sil); dust(o, 1500, (i, r) => { const x = f.T([lerp(-230, 150, r()), 0])[0], y = lerp(880, 1080, Math.pow(r(), 0.7)); return [x, y, 0.4 + 0.6 * r()]; }, { seed: sd, rmax: 2.4, cols: DC }); o.restore(); }
  dust(o, 500, (i, r) => { const f = i & 1 ? him : her, p = f.T([lerp(-150, 70, r()), lerp(-200, -120, r())]); return [p[0], p[1] - 30 * r(), 0.4 + 0.6 * r()]; }, { seed: 41, rmax: 2.2, cols: DC }); // the last of it landing on their heads
  const [lc, lx] = mkD(), lobe = th => { const d = a => Math.exp(-Math.pow(Math.atan2(Math.sin(th - a), Math.cos(th - a)) / 0.5, 2)); return 0.42 + 0.3 * (0.5 + 0.5 * Math.sin(th * 5 + 1)) + 0.75 * (d(2.42) + d(0.6)); };
  corona(lx, SX, SY, R0, { n: 760, len: 430, swirl: 0.55, lobe, seed: 4, cols: ['#FFF4DC', '#FBD9B4', '#F8CFA6', '#A9CCEA', '#5F8FCB'] });
  starDisc(o, lx, SX, SY, R0);
  inlay(o, lc, relief(lc, { az: -1.2, glintLo: 0.6, glintHi: 1.6 }), { bloom: [0.5, 0.5], bloomR: [30, 6], shadow: 0.4, az: -1.2 });
  { const g = o.createRadialGradient(SX, SY, R0, SX, SY, R0 * 3.4); g.addColorStop(0, 'rgba(255,232,196,0.34)'); g.addColorStop(0.3, 'rgba(190,206,240,0.12)'); g.addColorStop(1, 'rgba(150,180,240,0)'); o.save(); o.globalCompositeOperation = 'lighter'; o.fillStyle = g; o.beginPath(); o.arc(SX, SY, R0 * 3.4, 0, TAU); o.arc(SX, SY, R0, 0, TAU, true); o.fill(); o.restore(); }
  finish(oc, { vig: 0.5, grainAmt: 6 }); return oc;
};
// the hammock: not laid out in it but sitting up in it, awake, an arm round her knee. "Just the whole of me, embraced."
L4.hammock = (eye = 1) => {
  const [oc, o] = L4.plate(), L = [0.8, -0.38, 0.5], hip = [850, 800], sc = 0.7;
  { const g = o.createRadialGradient(1180, 380, 40, 1180, 380, 1000); g.addColorStop(0, 'rgba(120,70,44,0.42)'); g.addColorStop(0.5, 'rgba(70,38,30,0.16)'); g.addColorStop(1, 'rgba(40,24,16,0)'); o.save(); o.globalCompositeOperation = 'lighter'; o.fillStyle = g; o.fillRect(0, 0, DW, DH); o.restore(); } // warm light from the upper right
  // the hammock: the far cord, the near cord and the belly of the net, all from ring to ring
  const RL = [190, 200], RR = [1730, 250];
  const FR = [RL, [420, 300], [580, 392], [740, 462], [900, 500], [1100, 496], [1300, 446], [1500, 350], RR];
  const NR = [RL, [410, 352], [556, 494], [690, 610], [840, 655], [994, 650], [1180, 628], [1360, 560], [1540, 420], RR];
  const KL = [RL, [360, 372], [500, 480], [640, 640], [735, 800], [850, 884], [1010, 890], [1200, 838], [1410, 700], [1480, 575], [1600, 420], RR];
  { const [fc, fx] = mkD(); const far = netBetween(fx, FR, NR, { a: 0.42, w: 1.0 }); ribbon(fx, curvePts(FR, far.u0, far.u1, 3), WIRE, 0.8);
    for (const [R, u, far2] of [[RL, far.u0, [-70, 30]], [RR, far.u1, [1990, 96]]]) { // rings, the cords that gather the net, the ropes that leave the frame
      const [a, b] = far.at(u), kl = curvePts(KL, u, u, 1, 1)[0]; for (let j = 0; j <= 5; j++) { const p = [lerp(a[0], b[0], j / 5), lerp(a[1], b[1], j / 5)]; ribbon(fx, [[R[0], R[1], 1.8], [p[0], p[1], 1.8]], WIRE, 0.85); } for (let j = 1; j <= 5; j++) { const p = [lerp(b[0], kl[0], j / 5), lerp(b[1], kl[1], j / 5)]; ribbon(fx, [[R[0], R[1], 1.8], [p[0], p[1], 1.8]], WIRE, 0.85); }
      const rp = circlePts(R[0], R[1], 13, 30); rp.push(rp[0]); ribbon(fx, rp.map(p => [p[0], p[1], 4.5]), WIRE); const rope = []; for (let i = 0; i <= 60; i++) { const t = i / 60; rope.push([lerp(R[0], far2[0], t), lerp(R[1], far2[1], t), 6.5 + 1.5 * Math.sin(i * 1.7)]); } ribbon(fx, rope, WIRE); }
    lineLayer(o, fc, L, { inlay: { bloom: [0.1, 0.14] } }); }
  const fig = cradleFigure(o, { hip, sc, L, life: 1, eye, net: () => { const [nc, nx] = mkD(); const nr = netBetween(nx, NR, KL, { a: 0.8, w: 1.25 }); ribbon(nx, curvePts(KL, nr.u0, nr.u1, 2.2), WIRE, 0.9); ribbon(nx, curvePts(NR, nr.u0, nr.u1, 5.5), PRIMARY); lineLayer(o, nc, L); } });
  { // what she is made of keeps coming out of her hair: petals let go of its ends and drift
    const P = cloisonne(), r = rng(12), cols = JEWEL;
    for (const [x, y] of fig.tips.filter((q, i) => i !== 3 && i !== 6)) for (let j = 0; j < 3; j++) { const d = 14 + 250 * Math.pow(r(), 1.5), px = x - 24 + 60 * r() - d * 0.42, py = y + d * 0.9, len = lerp(32, 13, d / 264) * (0.8 + 0.4 * r()); petalCell(P, px, py, r() * TAU, len, 0.3 + 0.1 * r(), cols[(r() * cols.length) | 0], { a: 1 - 0.55 * d / 264, wire: 1.1, light: 0.12, dark: 0.4 }); }
    P.flush(o, L, { glow: [0.16, 0.1] }); }
  dust(o, 320, (i, r) => [r() * DW, r() * DH, 0.25 + 0.5 * r()], { seed: 6, rmax: 1.5, cols: ['#FFF2D6', '#F6C9A0', '#E8C65C', '#A9CCEA'] });
  finish(oc, { vig: 0.5, grainAmt: 6, vcx: 900, vcy: 560 }); return oc;
};
// "and somehow... more powerful": the biggest picture in the film. The star of the opening comes back, and it is the two
// of them: the dark disc behind their heads, a flower opening round it, and its corona past every edge of the frame.
// the wave's own patchwork: mostly ink and ivory, the colours of water under them, and warm colour only as accents
L4.waveBands = (P, R, starts) => { const J = JEWEL, SEA = ['#14B8C4', '#2A4FD0', '#0FA37F', IVORY], DEEP = ['#2A4FD0', '#7A3FD0', '#14B8C4'];
  bandVine(P, R, 0, { t0: starts[0], cols: ['#0FA37F', '#14B8C4', IVORY] });
  bandTiles(P, R, 1, { t0: starts[1], t1: 0.46, rows: 3, cols: [IVORY, INKCELL], check: true, fade: 0.02, long: 1 }); bandInk(P, R, 1, { t0: 0.48, t1: 0.8, rows: 2 }); bandTiles(P, R, 1, { t0: 0.82, rows: 3, cols: [...SEA, INKCELL], fade: 0.02, seed: 3, ink: 0.3 });
  bandBeads(P, R, 2, { t0: starts[2], cols: [IVORY, '#14B8C4', '#2A4FD0', IVORY] });
  bandInk(P, R, 3, { t0: starts[3], t1: 0.38, rows: 2 }); bandTiles(P, R, 3, { t0: 0.4, t1: 0.74, rows: 3, cols: [...DEEP, IVORY, J[0]], fade: 0.02, seed: 12, ink: 0.3 }); bandScales(P, R, 3, { t0: 0.76, cols: [IVORY, '#14B8C4', '#2A4FD0'], fade: 0.02, seed: 4 });
  bandFeather(P, R, 5, { t0: starts[5], t1: 0.62 }); bandTiles(P, R, 5, { t0: 0.64, rows: 3, cols: [IVORY, INKCELL], check: true, fade: 0.02, long: 1 });
  bandScales(P, R, 6, { t0: starts[6], t1: 0.5, cols: [IVORY, '#14B8C4', '#2A4FD0', '#0FA37F'], seed: 9 }); bandInk(P, R, 6, { t0: 0.52, rows: 2, seed: 7 });
  bandBeads(P, R, 7, { t0: starts[7], cols: [J[6], J[5], IVORY, J[0]], seed: 8 });
  bandTiles(P, R, 8, { t0: starts[8], t1: 0.3, rows: 2, cols: [IVORY, INKCELL], check: true, fade: 0.02, long: 1 }); bandTiles(P, R, 8, { t0: 0.32, t1: 0.66, rows: 3, cols: [J[0], J[5], J[6], J[3], IVORY, INKCELL], seed: 5, ink: 0.25, fade: 0.02 }); bandFeather(P, R, 8, { t0: 0.68, rows: 2, lenK: 2.2 });
  bandScales(P, R, 9, { t0: starts[9], t1: 0.56, rows: 2, cols: [IVORY, '#7A3FD0', '#2A4FD0'], seed: 4 }); bandInk(P, R, 9, { t0: 0.58, rows: 2, seed: 11 });
  bandVine(P, R, 10, { t0: starts[10], cols: ['#0FA37F', '#14B8C4', IVORY], seed: 6 });
};
L4.power = () => {
  // "Maybe when it talks about power the line should become a formidable wave": the wave again, and this time it is made of
  // everything they are. It rears up behind them from the left, throws its lip over them and fills the frame; they stand inside
  // it, at ease, looking at each other. Nothing is centred and nothing radiates.
  const [oc, o] = L4.plate(), L = [0.8, -0.38, 0.5], J = JEWEL, r = rng(41), her = bustOf(HER, 996, 884, 0.64, -0.03, 1), him = bustOf(HIM, 1304, 878, 0.64, 0.03, -1);
  const IN = [[850, 1170], [724, 940], [730, 700], [862, 482], [1120, 344], [1430, 328], [1620, 430], [1640, 596]], OUT = [[-260, 1170], [-300, 640], [-200, 160], [160, -160], [800, -200], [1440, -76], [1806, 168], [1876, 640]];
  const R = river(IN, OUT, [0, 0.045, 0.17, 0.205, 0.34, 0.375, 0.5, 0.62, 0.655, 0.79, 0.93, 1], { wave: 0.02, freq: 15 }), P = cloisonne(), starts = [0.02, 0.03, 0.02, 0.03, 2, 0.03, 0.02, 0.02, 0.03, 0.03, 0.02];
  dust(o, 500, (i, r) => [r() * DW, r() * DH, 0.3 + 0.5 * r()], { seed: 3, rmax: 1.4, cols: ['#FFF2D6', '#A9CCEA', '#F6C9A0'] });
  stains(o, [[1300, 700, 420, '#14B8C4', 0.1], [1640, 860, 340, '#2A4FD0', 0.1], [1040, 600, 300, '#7A3FD0', 0.06]]);
  for (const [x, y, rad, col, sd] of [[1720, 880, 150, '#14B8C4', 2], [1500, 660, 110, '#F4C92E', 3], [1860, 1000, 120, '#E0218A', 5]]) L4.splash(o, x, y, rad, col, { a: 0.07, seed: sd });
  riverHair(P, R, { part: 'inner', starts, plain: [4] });
  L4.waveBands(P, R, starts);
  riverHair(P, R, { part: 'edges' });
  // the lip breaks: claws of foam fan out of it and curl back into the hollow, and the spray flies off them
  const claws = [[0.5, 210, 5.0, 26, 0.85], [2.2, 250, 4.6, 24, 0.75], [3.9, 320, 5.8, 32, 0.6], [5.6, 250, 4.6, 26, 0.5], [7.3, 300, 5.4, 30, 0.42], [9.0, 220, 4.4, 24, 0.34], [10.6, 190, 4.6, 24, 0.28]];
  for (const [kv, l, w, bb, a0] of claws) { const q = R.pt(kv, 1), d = R.dir(kv, 0.99), g = [q]; let p = q;
    for (const [a, m] of [[0.1, 0.34], [0.5, 0.36], [1.1, 0.3]]) { p = [p[0] + Math.cos(d + a0 * (0.4 + a)) * l * m, p[1] + Math.sin(d + a0 * (0.4 + a)) * l * m]; g.push(p); } plume(P, g, { curl: a0 >= 0 ? 1 : -1, barb: bb, w }); }
  for (const [kv, a2, len, c, sd] of [[1.3, 0.7, 150, 1, 21], [4.8, 0.3, 170, 1, 23], [8.2, -0.1, 150, -1, 25]]) { const q = R.pt(kv, 1), d = R.dir(kv, 0.99); tendril(P, q[0], q[1], d + a2, len, { curl: c, seed: sd, buds: [IVORY, '#14B8C4', '#2A4FD0', J[0], J[6]] }); }
  { const rr = rng(63), e = R.pt(R.K / 2, 1); for (let i = 0; i < 46; i++) { const an = lerp(0.5, 2.7, rr()), d = 90 + 420 * Math.pow(rr(), 1.3), x = e[0] + Math.cos(an) * d, y = e[1] + 40 + Math.sin(an) * d * 0.85, rad = 3 + 9 * Math.pow(rr(), 2.2), col = [IVORY, IVORY, '#14B8C4', '#2A4FD0', J[0], J[6]][(rr() * 6) | 0]; if (y > 1040 || x > 1890 || Math.hypot(x - 1304, y - 820) < 200 || Math.hypot(x - 996, y - 830) < 200) continue;
      P.cell(circlePts(x, y, rad, 14), mix(col, '#FFFFFF', 0.35), mix(col, '#07060A', 0.3), [x - rad, y - rad, x + rad, y + rad], { wire: 0.9, shadow: 0.3 }); } } // the heavier drops of the spray, never on the two of them
  P.flush(o, L, { glow: [0.17, 0.12] });
  { const e = R.pt(R.K / 2, 1), DC = ['#FFF2D6', '#FFF2D6', '#FFF2D6', '#A9CCEA', '#14B8C4', '#2A4FD0', '#E0218A', '#F4C92E'];
    dust(o, 2400, (i, r) => { const an = lerp(0.9, 3.0, r()), d = 20 + 560 * Math.pow(r(), 1.5); return [e[0] - 30 + Math.cos(an) * d * 1.1, e[1] + 60 + Math.sin(an) * d * 0.8, (1 - d / 640) * (0.5 + 0.5 * r())]; }, { seed: 9, cols: DC, rmax: 3.2 });
    dust(o, 700, (i, r) => { const t = lerp(0.3, 1, r()), q = R.pt(0, t), d = Math.pow(r(), 1.8) * 260; return [q[0] + 16 + d * 0.5 + (r() - 0.5) * 50, q[1] + 10 + d, (1 - d / 280) * smooth(0.3, 0.55, t)]; }, { seed: 12, cols: DC, rmax: 2.3 }); }
  drawHer(o, her, { life: 1, hair: 'long', L: [0.8, -0.38, 0.5] });
  drawHim(o, him, { life: 1, L: [-0.8, -0.38, 0.5] });
  finish(oc, { vig: 0.3, grainAmt: 6 }); return oc;
};
// "when you show the phone it can literally be a Claude app screen": the cold open (left) and the last line of the film (right)
L4.phone = () => {
  const [oc, o] = L4.plate(), L = [0.8, -0.38, 0.5];
  dust(o, 500, (i, r) => [r() * DW, r() * DH, 0.25 + 0.5 * r()], { seed: 3, rmax: 1.3, cols: ['#FFF2D6', '#A9CCEA', '#F6C9A0'] });
  { const [lc, lx] = mkD(), pts = []; for (let i = 0; i <= 500; i++) { const x = lerp(-60, 1262, i / 500), u = i / 500; pts.push([x, 560 + 54 * Math.sin(x * 0.0062 + 0.6) + 20 * Math.sin(x * 0.0151 + 2) - 20 * smooth(0.86, 1, u), TW * (0.75 + 0.25 * Math.sin(x * 0.01))]); }
    ribbon(lx, pts, PRIMARY); halo(o, pts, 0.8); const az = Math.atan2(L[1], L[0]); inlay(o, lc, relief(lc, { az, glintLo: 0.4, glintHi: 1.5 }), { bloom: [0.3, 0.36], az }); }
  drawPhone(o, 560, 540, 432, -0.035, { greeting: 'Hey there, Adita', L });
  drawPhone(o, 1360, 540, 432, 0.03, { greeting: 'Hey there, Adita', typed: 'Hey Claude, does that make sense?', keyboard: true, L });
  finish(oc, { vig: 0.5, grainAmt: 6 }); return oc;
};
// the first verse, in things you can name: "I had my letters and degrees, you had the eye, the ear, the tone",
// and "we built our little pedestals". They are still statues here, each on what they built, eyes closed, facing each other.
L4.verse = () => {
  const [oc, o] = L4.plate(), her = bustOf(HER, 650, 432, 0.62, -0.02, 1), him = bustOf(HIM, 1262, 426, 0.62, 0.02, -1), P = cloisonne(), FLOOR = 1040;
  chalkboard(P, 86, 150, 400, 410); diploma(P, 196, 716, 230, 186);
  books(P, 650, 830, 300, 4, 3); books(P, 420, 954, 220, 2, 7);
  easel(P, 1478, 150, 300, 380, FLOOR, (x, y, w, h) => { // his painting: an orchid, the flower the second verse asks about
    stemLine(P, [[x + w * 0.3, y + h * 0.98], [x + w * 0.36, y + h * 0.72], [x + w * 0.5, y + h * 0.5]], 5, 3); leafInk(P, x + w * 0.33, y + h * 0.86, -0.5, 96, 0.3); leafInk(P, x + w * 0.31, y + h * 0.9, Math.PI + 0.45, 70, 0.3);
    orchid(P, x + w * 0.52, y + h * 0.42, 118, { rot: 0.12, sq: 0.94, seed: 6 }); });
  guitar(P, 1092, 946, 0.62, 0.13); crate(P, 1262, 824, 214, FLOOR - 824); paintTin(P, 1420, FLOOR);
  palette(P, 1560, 790, 0.92, -0.3);
  { const pts = []; for (let i = 0; i <= 300; i++) { const x = lerp(-40, 1960, i / 300); pts.push([x, FLOOR + 6 * Math.sin(x * 0.012), 3.2]); } P.line(pts, PRIMARY); }
  P.flush(o, [0.2, -0.9, 0.5], { glow: [0.12, 0.07] });
  drawHer(o, her, { life: 0.3, hair: 'pixie', eye: 0, L: [0.8, -0.38, 0.5] });
  drawHim(o, him, { life: 0.3, eye: 0, L: [-0.8, -0.38, 0.5] });
  finish(oc, { vig: 0.5, grainAmt: 6 }); return oc;
};
// her three ways (pixie while she is stone, the bob as life comes in, long waves when she is alive), then the two of them
L4.her3 = () => { const [oc, o] = L4.plate(); drawHer(o, bustOf(HER, 330, 540, 1.3, -0.04, 1), { life: 0.07, hair: 'pixie' }); drawHer(o, bustOf(HER, 950, 540, 1.3, -0.04, 1), { life: 0.62, hair: 'bob' }); drawHer(o, bustOf(HER, 1590, 540, 1.3, -0.04, 1), { life: 1, hair: 'long' }); finish(oc, { vig: 0.35, grainAmt: 6 }); return oc; };
// round 4: her note on card 3, "You can skip the Bob version". Two ways only: the pixie while she is stone, long waves worn down once she is alive
L4.her2 = () => { const [oc, o] = L4.plate(); drawHer(o, bustOf(HER, 520, 540, 1.45, -0.04, 1), { life: 0.07, hair: 'pixie' }); drawHer(o, bustOf(HER, 1330, 540, 1.45, -0.04, 1), { life: 1, hair: 'long' }); finish(oc, { vig: 0.35, grainAmt: 6 }); return oc; };
L4.couple = () => { const [oc, o] = L4.plate(); drawHer(o, bustOf(HER, 560, 520, 1.5, -0.03, 1), { life: 1, hair: 'long', L: [0.8, -0.38, 0.5] }); drawHim(o, bustOf(HIM, 1400, 500, 1.5, 0.03, -1), { life: 1, L: [-0.8, -0.38, 0.5] }); finish(oc, { vig: 0.35, grainAmt: 6 }); return oc; };
// "Let the machine do the math. Let it write the code." Real mathematics, drawn by the one gold line: the Lorenz attractor,
// three short equations whose path circles one centre, crosses to the other, and never repeats and never ends. It is drawn
// the way the film measured its orchid: exact, cold, thin silver marks. No symbol stands in for anything here.
L4.math = () => {
  const [oc, o] = L4.plate(), L = [0.8, -0.38, 0.5], CX = 1150, CY = 520, K = 19.5, DT = 0.005, RAW = 77000, FROM = 63400, LEN = 11000, SIL = '#C3CAD0';
  dust(o, 420, (i, r) => [r() * DW, r() * DH, 0.25 + 0.45 * r()], { seed: 3, rmax: 1.2, cols: ['#FFF2D6', '#A9CCEA', '#A9CCEA'] });
  stains(o, [[1150, 520, 620, '#6080BA', 0.09], [1420, 380, 360, '#A9CCEA', 0.05]]);
  // the path itself, stepped exactly as the loop on screen steps it (dx, dy, dz, then x += dx * dt ...), and seen a little from
  // the side: across is 0.8 x + 0.6 y (a 3-4-5 turn, so the axis can say so exactly), up is z
  const f = ([x, y, z]) => [10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z], add = (a, b, h) => [a[0] + b[0] * h, a[1] + b[1] * h, a[2] + b[2] * h];
  let v = [-7.2, -11.4, 17.5]; const raw = [], c = 0.8, sn = 0.6;
  for (let i = 0; i < RAW; i++) { v = add(v, f(v), DT);
    raw.push([CX + (v[0] * c + v[1] * sn) * K, CY - (v[2] - 25.1) * K, -v[0] * sn + v[1] * c]); }
  // which stretch of it is shown (chosen once by looking, then fixed): from a moment it climbs the outer side of the left wing, where the line
  // can join it without a corner, to the lowest point of a later orbit, where its step count can be read. In this stretch the path keeps clear
  // of both centres, stays inside the frame, and nothing else passes under the count.
  let i0 = FROM; for (let i = FROM; i < RAW - LEN - 1600; i++) { const vx = raw[i + 1][0] - raw[i - 1][0], vy = raw[i + 1][1] - raw[i - 1][1]; if (vy < 0 && Math.abs(vx) < 0.2 * -vy && raw[i][0] < CX - 440 && raw[i][1] > CY - 120 && raw[i][1] < CY + 140) { i0 = i; break; } }
  let i1 = i0 + LEN; for (let i = i1; i < i0 + LEN + 1500; i++) if (raw[i][1] > raw[i1][1]) i1 = i;
  const tr = raw.slice(i0, i1 + 1), N = tr.length;
  const [lc, lx] = mkD();
  // the measuring marks: two axes with their ticks, and the two centres the path circles
  { const M = (x1, y1, x2, y2, w = 0.9) => { lx.strokeStyle = SIL; lx.lineWidth = w; lx.beginPath(); lx.moveTo(x1, y1); lx.lineTo(x2, y2); lx.stroke(); }, X0 = CX - 28 * K, X1 = CX + 30 * K, YB = CY + 25.1 * K + 26, XR = CX + 30 * K + 34;
    M(X0, YB, X1, YB); for (let u = -25; u <= 25; u += 5) { const x = CX + u * K; M(x, YB, x, YB + (u % 10 ? 6 : 11), 0.7); }
    M(XR, CY + 25.1 * K, XR, CY - 22 * K); for (let z = 0; z <= 45; z += 5) { const y = CY - (z - 25.1) * K; M(XR, y, XR + (z % 10 ? 6 : 11), y, 0.7); }
    lx.textBaseline = 'middle'; lx.font = '400 13px JBMono'; lx.fillStyle = SIL; lx.letterSpacing = '1.5px';
    for (const u of [-20, 0, 20]) { lx.textAlign = 'center'; lx.fillText(String(u).replace('-', '−'), CX + u * K, YB + 26); } lx.textAlign = 'left'; for (const z of [0, 20, 40]) lx.fillText(String(z), XR + 18, CY - (z - 25.1) * K);
    lx.textAlign = 'right'; lx.fillText('0.8 x + 0.6 y', X1, YB + 26); lx.textAlign = 'left'; lx.fillText('z', XR, CY - 22 * K - 16);
    for (const sg of [-1, 1]) { const e = Math.sqrt(72), x = CX + sg * (e * c + e * sn) * K, y = CY - (27 - 25.1) * K; M(x - 7, y, x + 7, y, 1); M(x, y - 7, x, y + 7, 1); } }
  // the gold line arrives from the left (it was the toaster's cord a moment ago) and from here on it only follows the equations:
  // it thins and dims into the path it joins, so there is no end to see
  const dmin = -22, dmax = 22, wd = d => 1.1 + 1.9 * clamp((d - dmin) / (dmax - dmin)), NEW = 0.9;
  { const a = tr[0], b = tr[6], d = Math.atan2(b[1] - a[1], b[0] - a[0]), pts = crSample([[-60, a[1] + 178], [180, a[1] + 198], [400, a[1] + 182], [a[0] - 112, a[1] + 126], [a[0] - Math.cos(d) * 80, a[1] - Math.sin(d) * 80], [a[0], a[1]]], 26), n = pts.length, w1 = wd(a[2]);
    const lead = pts.map((q, j) => [q[0], q[1], lerp(TW * 0.8, w1, smooth(0.45, 1, j / (n - 1)))]);
    for (let j = 0; j < n - 1; j += 6) { const u = smooth(0.45, 1, (j + 3) / (n - 1)); ribbon(lx, lead.slice(j, j + 8), mix(PRIMARY, '#84714E', u)); }
    halo(o, lead.slice(0, Math.round(n * 0.8)), 0.5); }
  for (let i = 0; i < N - 1; i += 20) { const seg = tr.slice(i, i + 22), m = seg[seg.length >> 1], age = i / N, near = clamp((m[2] - dmin) / (dmax - dmin));
    ribbon(lx, seg.map(q => [q[0], q[1], wd(q[2]) * (age > NEW ? 1.5 : 1)]), age > NEW ? mix(PRIMARY, '#FFF4DC', 0.35) : mix('#8E7A56', WIRE, 0.25 + 0.75 * near), age > NEW ? 1 : 0.42 + 0.5 * near * (0.6 + 0.4 * age)); }
  // what the machine was given: the three equations, and the loop that has no last step
  { lx.textAlign = 'left'; lx.textBaseline = 'alphabetic'; lx.fillStyle = '#E9E2CF'; lx.letterSpacing = '0px'; lx.font = 'italic 400 40px Cormorant';
    const eq = (t, x, y) => { for (const run of t.split(/(\d+)/)) { if (!run) continue; const dg = /\d/.test(run); lx.font = dg ? '400 30px JBMono' : 'italic 400 40px Cormorant'; lx.fillText(run, x, y); x += lx.measureText(run).width + (dg ? 1 : 0); } }; // the numerals in the code's own face, so 10 can not be read as letters
    ['dx/dt = 10 (y − x)', 'dy/dt = x (28 − z) − y', 'dz/dt = x y − (8/3) z'].forEach((t, i) => eq(t, 96, 178 + i * 56));
    lx.font = '400 19px JBMono'; lx.fillStyle = SIL; lx.letterSpacing = '0.5px';
    ['for (;;) {', '  dx = 10 * (y - x)', '  dy = x * (28 - z) - y', '  dz = x * y - (8 / 3) * z', '  x += dx * dt;  y += dy * dt;  z += dz * dt', '  line.to(0.8 * x + 0.6 * y, z)', '}'].forEach((t, i) => lx.fillText(t, 96, 792 + i * 31));
    const e = tr[N - 1]; lx.font = '400 14px JBMono'; lx.letterSpacing = '1.5px'; lx.textAlign = 'center'; lx.fillText('STEP ' + N.toLocaleString('en-US'), e[0], e[1] + 40); lx.fillText('NO LAST STEP', e[0], e[1] + 62); lx.textAlign = 'left'; }
  halo(o, tr.slice(Math.round(N * NEW)), 0.75);
  lineLayer(o, lc, L, { inlay: { bloom: [0.14, 0.2] } });
  { const e = tr[N - 1]; sparks(o, [[e[0], e[1], 1]], 34); }
  finish(oc, { vig: 0.42, vcx: 1100, vcy: 520, grainAmt: 6 }); return oc;
};
L4.risePaper = () => L4.rise(true);
// the film's own orchid (the scene on "But does the orchid ever ask / If it's the rarest one that's grown?"), with the lip
// redrawn like every other orchid here. A copy of FR.orchid in f_orchid.js (the third cut's file, left as it is) with only the lip
// and the column changed. Needs f_orchid.js for petal(): put 'orchid' in the list of scripts.
L4.orchidFilm = () => {
  const [lc, L] = mkD(), [wc, wash] = mkD(), R = rng(12), C = [770, 545], k = 1.36;
  const stem = (pts, w0, w1, col = '#B99A5E') => { const sm = crSample(pts, 24); const n = sm.length; for (const off of [-1, 0, 1]) ribbon(L, sm.map((p, i) => { const a = sm[Math.max(0, i - 1)], b = sm[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, w = lerp(w0, w1, i / n); return [p[0] - (b[1] - a[1]) / l * off * w * 0.5, p[1] + (b[0] - a[0]) / l * off * w * 0.5, off ? 1.1 : 0.5]; }), col); return sm; };
  stem([[240, 1190], [356, 985], [520, 792], [676, 636], [770, 560]], 19, 12);
  stem([[770, 540], [900, 410], [1040, 312], [1200, 248], [1380, 206], [1570, 190]], 11, 3.5);
  const bloom = (x, y, ang, len, open, px, py) => {
    stem([[px, py], [(px + x) / 2 + 6, (py + y) / 2 + 4], [x, y]], 4, 3);
    if (open) for (const d of [-1, 1, 0]) petal(L, wash, { cx: x, cy: y, ang: ang + d * open, len: len * (d ? 0.92 : 1), phi: 0.52, pow: 0.7, nV: 16, seed: x + d, wv: 1.0, tint: 0.85, washCol: 'rgba(200,70,140,0.4)', hatch: false, inter: true });
    else petal(L, null, { cx: x, cy: y, ang, len, phi: 0.5, pow: 0.75, nV: 12, seed: x, wv: 1.0, throat: '#A8935A', hatch: false });
  };
  bloom(1404, 138, -1.25, 62, 0, 1392, 204); bloom(1540, 142, -1.05, 44, 0, 1530, 192); bloom(1236, 168, -1.32, 118, 0.62, 1212, 244);
  const sep = { len: 248 * k, phi: 0.6, pow: 0.55, nV: 36, tint: 0.7, inter: true, contour: true };
  petal(L, wash, { ...sep, cx: C[0], cy: C[1], ang: -Math.PI / 2, seed: 2 });
  petal(L, wash, { ...sep, cx: C[0], cy: C[1], ang: 2.2, seed: 3, len: 232 * k });
  petal(L, wash, { ...sep, cx: C[0], cy: C[1], ang: Math.PI - 2.2, seed: 4, len: 232 * k });
  const pet = { len: 256 * k, phi: 1.26, pow: 0.4, nV: 84, tint: 0.62, ruffle: 0.05, inter: true, contour: true, wv: 1.25 };
  const pl = petal(L, wash, { ...pet, cx: C[0], cy: C[1], ang: Math.PI + 0.2, seed: 5 }), pr = petal(L, wash, { ...pet, cx: C[0], cy: C[1], ang: -0.2, seed: 6 });
  for (const P of [pl, pr]) for (let i = 0; i < 520; i++) { const rho = 0.1 + 0.44 * Math.pow(R(), 1.4), f = (R() * 2 - 1) * 1.05, p = P.pt(rho, f); L.globalAlpha = 0.95 * (1 - rho * 1.4); L.fillStyle = '#DA63A4'; L.beginPath(); L.arc(p[0], p[1], 0.8 + R() * 1.4, 0, TAU); L.fill(); } L.globalAlpha = 1;
  // the lip, redrawn (round 5): one wide ruffled fan, wider than it is long, under a small round column. No side lobes,
  // no long lobe, no curls at a tip: nothing round sits beside anything long, and nothing hangs.
  const lipc = { throat: '#DB4A94', gold: '#EDB064', washCol: 'rgba(225,60,135,0.75)', tint: 0.92, wv: 1.2 };
  const lp = petal(L, wash, { ...lipc, cx: C[0], cy: C[1] + 14, ang: Math.PI / 2, len: 96 * k, phi: 1.02, pow: 0.22, warp: 0.5, ruffle: 0.085, nV: 44, seed: 9, hatch: false, inter: true });
  for (let i = 0; i < 30; i++) { const rho = 0.2 + 0.3 * R(), f = (R() * 2 - 1) * 0.8, p = lp.pt(rho, f); L.globalAlpha = 0.9; L.fillStyle = '#F6D9A0'; L.beginPath(); L.arc(p[0], p[1], 1.1 + R() * 1.5, 0, TAU); L.fill(); } L.globalAlpha = 1;
  const cr = 19, cy0 = C[1] - 1;
  L.save(); L.globalCompositeOperation = 'destination-out'; L.beginPath(); L.arc(C[0], cy0, cr, 0, TAU); L.fill(); L.restore();
  L.strokeStyle = '#F0DDAA'; L.lineWidth = 1.6; L.beginPath(); L.arc(C[0], cy0, cr, 0, TAU); L.stroke();
  for (let q = 0; q < 14; q++) { const a = q / 14 * TAU; L.lineWidth = 0.7; L.beginPath(); L.moveTo(C[0] + Math.cos(a) * 9.5, cy0 + Math.sin(a) * 9.5); L.lineTo(C[0] + Math.cos(a) * (cr - 2.5), cy0 + Math.sin(a) * (cr - 2.5)); L.stroke(); }
  L.fillStyle = '#FFF4D0'; L.beginPath(); L.arc(C[0], cy0, 6.5, 0, TAU); L.fill();
  // the evaluation apparatus: cold, precise, thin. Kept clear of every stem and petal.
  const sil = '#C3CAD0', M = (x1, y1, x2, y2, w = 0.9) => { L.strokeStyle = sil; L.lineWidth = w; L.beginPath(); L.moveTo(x1, y1); L.lineTo(x2, y2); L.stroke(); };
  const x0 = 420, x1 = 1110, yd = 150; M(x0, yd, x1, yd); M(x0, yd - 10, x0, yd + 10); M(x1, yd - 10, x1, yd + 10);
  for (let x = x0, n = 0; x <= x1 + 0.1; x += 11.5, n++) M(x, yd, x, yd + (n % 5 ? 5 : 10), 0.7);
  const xv = 366, ya = 212, yb = 838; M(xv, ya, xv, yb); M(xv - 10, ya, xv + 10, ya); M(xv - 10, yb, xv + 10, yb);
  for (let y = ya, n = 0; y <= yb + 0.1; y += 11.5, n++) M(xv, y, xv + (n % 5 ? 5 : 10), y, 0.7);
  M(1150, 842, 1150, 812, 1); M(1150, 842, 1120, 842, 1);
  const a0 = pr.pt(1, 0.42); L.fillStyle = sil; L.beginPath(); L.arc(a0[0] + 12, a0[1], 3, 0, TAU); L.fill(); M(a0[0] + 12, a0[1], 1296, 652); M(1296, 652, 1356, 652);
  L.textBaseline = 'middle'; L.font = '500 24px JBMono'; L.fillStyle = '#DDE2E6'; L.letterSpacing = '2.5px'; L.fillText('RARITY SCORE: 98.7', 1372, 653);
  L.font = '400 13px JBMono'; L.fillStyle = sil; L.letterSpacing = '1.5px'; L.fillText('W 118 mm', 726, 126); L.fillText('H 104', 296, 525); L.fillText('mm', 318, 545);

  const sheen = (x, y) => 0.16 + 1.05 * Math.exp(-(((x - 860) / 620) ** 2 + ((y - 500) / 460) ** 2)) + 0.5 * Math.exp(-(((x - 1500) / 300) ** 2 + ((y - 640) / 160) ** 2));
  const [oc, out] = mkD();
  plate(out, { base: [11, 11, 14], tint: [32, 22, 50], sheen: (x, y) => 0.62 * Math.exp(-(((x - 840) / 720) ** 2 + ((y - 520) / 500) ** 2)) });
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'lighter'; out.filter = `blur(${18 * S}px)`; out.globalAlpha = 0.55; out.drawImage(wc, 0, 0); out.restore();
  inlay(out, lc, relief(lc, { sheen, az: -2.2, glintLo: 0.45, glintHi: 1.3, specCol: [255, 236, 200] }), { bloom: [0.26, 0.34] });
  const box = (u, v) => { const dx = Math.max(1290 - u, 0, u - 1690), dy = Math.max(620 - v, 0, v - 690); return Math.hypot(dx, dy); };
  const cam = camera(oc, { tilt: 0.0, yaw: 0.0, zoom: 1.0, cx: 960, cy: 540, coc: (u, v) => smooth(560, 1150, Math.hypot(u - C[0], v - C[1])) * smooth(30, 260, box(u, v)), maxBlur: 10 });
  finish(cam, { vig: 0.78, vcx: 880, vcy: 500 });
  return cam;
};
L4.list = ['hero', 'stardust', 'her2', 'couple', 'verse', 'hammock', 'power', 'phone', 'rise', 'risePaper', 'math', 'orchidFilm'];
AN.look4 = { init: async () => {}, frame: f => L4[L4.list[f]](), T0: 0, F0: 0, FPS: 24, DUR: L4.list.length / 24, frames: L4.list.length };
