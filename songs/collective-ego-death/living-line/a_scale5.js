// Fifth cut — Movement V: the scalable experience (Dec 1, 2026). Written by make_scale5.py from a_scale4.js, which is not
// touched. Adita's note on the fourth cut: "This shouldn't be a rectangle like this… the line should just hold her like a
// really well fit mattress". So there is no sheet of paper any more:
//   156.25 it opens on what the bridge ended on: her portrait in wonder (the approved frame), and holds it
//   157.95 the drawing leaves the paper (so that she is never seen through herself asleep)
//   158.3  the picture returns to her, asleep, held by the gold line (the approved "held" frame: no paper, no rectangle)
//   158.9  the camera leaves her: the line that holds her runs on both ways, and the small tree that grew from it grows
//          on outward, fork after fork. She is the one warm point in it.
//   167.84 the phone, "Hey", the specimen plate: as in the fourth cut, unchanged.
// Needs dep5 (which loads everything). Request: test anim scale5 dep5,a_scale5 1.25 0 658 10 1
AN.scale5 = (() => {
  const F0 = 3750, FPS = 24, T0 = F0 / FPS /* 156.25 s */, FE = 4409 /* 183.71 s */, DUR = (FE - F0) / FPS, T1 = 158.3, TW = 1.4 /* the wipe back to her */, TZ = 158.9 /* the camera starts to leave */, TP = 167.84, ZP = 0.045, PW = 4.32;
  const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); }, eo = x => { x = clamp(x); return 1 - (1 - x) ** 3; };
  const HER = [960, 540] /* the middle of the sheet */, KS = 5.3, PLT = { x0: 210, y0: 90, x1: 1710, y1: 990 }, CUT = 790, GOLD = '#D9B068', INK = '#EBCF94';
  const FLAT = { tilt: 0, yaw: 0, roll: 0, zoom: 1, cx: 960, cy: 540, focus: 0, range: 460, maxBlur: 11 };
  const inHer = (x, y, m = 1) => ((x - 955) / (480 * m)) ** 2 + ((y - 525) / (225 * m)) ** 2 < 1; // her, and what has grown round her
  let nz, lines = [], primL, primR, primM, bust, gridC, fB, apps, heldB, heldF, stEnd, wtmp;
  const kB = ts => ts < TP ? KS : 1 + (KS - 1) * Math.pow(1 - clamp((ts - TP) / 0.42), 3);
  const init = async () => {
    nz = makeNoise(41); B5.init(); stEnd = { ...B5.END(), stains: 1 }; wtmp = [mk(), mk()];
    // what has grown round her by now, as the bridge left it, drawn once as it is in the held frame: what is behind her (the
    // bed the line makes, the small tree, the vine) and what is in front of her (the line itself and its leaves)
    { const cur = B5.linePts(1, null), [bc, bx] = mkD(), [fc, fx] = mkD(); B5.behind(bx, B5.HV, stEnd, cur); B5.front(fx, B5.HV, stEnd, cur); heldB = bc; heldF = fc; }
    const toW = p => [(p[0] - B5.HV.cx) * B5.HV.z + 960, (p[1] - B5.HV.cy) * B5.HV.z + 540]; // the plate of the bridge -> this scene's world (the held frame's page)
    apps = [null, 'H', 'He', 'Hey'].map(t => appScreen4({ typed: t, caret: false })); // the Claude app, as "Hey" is typed into it
    const R = rng(2026), colOf = r => mix('#E8BC6C', '#DDBE86', smooth(900, 26000, r)), rOf = (x, y) => Math.hypot(x - HER[0], y - HER[1]);
    const add = (pts, ra, rb, lead) => { let bx0 = 1e9, by0 = 1e9, bx1 = -1e9, by1 = -1e9, len = 0, w = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i]; if (p[0] < bx0) bx0 = p[0]; if (p[0] > bx1) bx1 = p[0]; if (p[1] < by0) by0 = p[1]; if (p[1] > by1) by1 = p[1]; if (p[2] > w) w = p[2]; if (i) len += Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]); } lines.push({ pts, w, ra, dr: Math.max(rb - ra, 0.06 * rb, 30), bx0, by0, bx1, by1, len, col: colOf((ra + rb) / 2), lead }); };
    // one tree, grown outward from the loose lines that hold her: every fork has one parent, so nothing closes into a net.
    // Forks are scattered evenly in log-radius, so it is as dense at every distance the camera pulls back to
    const nodes = [], r0 = 1300, r1 = 80000, NN = 545;
    for (const br of B5.tree()) { const ln = br.items.find(it => it.kind === 'line' && it.dep === 0).pts, e = ln[ln.length - 1], p = ln[ln.length - 4], d = Math.hypot(e[0] - p[0], e[1] - p[1]); nodes.push({ x: e[0], y: e[1], r: rOf(e[0], e[1]), dx: (e[0] - p[0]) / d, dy: (e[1] - p[1]) / d, par: -1, sub: 1, w0: e[2] }); } // the tree grows on from the tips of the small tree that grew from the line
    const NR = nodes.length;
    const bez = (A, B) => { const dx = B.x - A.x, dy = B.y - A.y, len = Math.hypot(dx, dy), c1 = [A.x + A.dx * len * 0.38, A.y + A.dy * len * 0.38], c2 = [B.x - B.dx * len * 0.32, B.y - B.dy * len * 0.32], pts = [], n = 26, ph = R() * 100;
      for (let k = 0; k <= n; k++) { const t = k / n, v = 1 - t, o = len * 0.022 * Math.sin(Math.PI * t) * (nz(t * 3 + ph, 1.7) * 1.2 + nz(t * 9 + ph, 5.1) * 0.5);
        pts.push([v * v * v * A.x + 3 * v * v * t * c1[0] + 3 * v * t * t * c2[0] + t * t * t * B.x - dy / len * o, v * v * v * A.y + 3 * v * v * t * c1[1] + 3 * v * t * t * c2[1] + t * t * t * B.y + dx / len * o]); } return pts; };
    for (let i = 0; i < NN; i++) { const rr = r0 * Math.pow(r1 / r0, (i + 0.5) / NN);
      for (let t = 0; t < 30; t++) { const th = R() * TAU, x = HER[0] + rr * Math.cos(th), y = HER[1] + rr * Math.sin(th); if (inHer(x, y, 1.25) || nodes.some(n => Math.hypot(n.x - x, n.y - y) < 0.2 * rr)) continue;
        // its parent: the nearest earlier fork it can leave without doubling back
        let best = -1, bd = 1e18; for (let j = 0; j < nodes.length; j++) { const a = nodes[j], dx = x - a.x, dy = y - a.y, d = Math.hypot(dx, dy), al = (dx * a.dx + dy * a.dy) / d, sc = d * (1 + 0.7 * (1 - al)); if (sc < bd) { bd = sc; best = j; } }
        const A = nodes[best], dx = x - A.x, dy = y - A.y, len = Math.hypot(dx, dy), ox = (x - HER[0]) / rr, oy = (y - HER[1]) / rr, ux = 0.65 * dx / len + 0.35 * ox, uy = 0.65 * dy / len + 0.35 * oy, ul = Math.hypot(ux, uy);
        const B = { x, y, r: rr, dx: ux / ul, dy: uy / ul, par: best, sub: 1, m: R() }, pts = bez(A, B); if (pts.some((p, k) => k > 3 && inHer(p[0], p[1], 1))) continue; // nothing crosses her
        B.pts = pts; nodes.push(B); break; } }
    for (let i = nodes.length - 1; i >= NR; i--) nodes[nodes[i].par].sub += nodes[i].sub;
    const twig = (p, ang, len, w, r, depth) => {
      const pts = [], n = 10, cv = (R() - 0.5) * 1.4 / n; let a = ang, x = p[0], y = p[1];
      for (let k = 0; k <= n; k++) { if (inHer(x, y, 0.93)) break; pts.push([x, y, w * (1 - 0.8 * k / n)]); a += cv + 0.08 * (R() - 0.5); x += Math.cos(a) * len / n; y += Math.sin(a) * len / n; }
      if (pts.length < 4) return; add(pts, r, r + len * 0.5, 0);
      if (depth < 2 && pts.length > 8) twig(pts[5 + (R() * 3 | 0)], a + (R() < 0.5 ? -1 : 1) * (0.5 + 0.6 * R()), len * 0.55, w * 0.6, r + len * 0.3, depth + 1);
    };
    const fS = k => 0.6 + 0.5 * Math.min(1, Math.log2(1 + k) / 5); // a branch that carries more of the tree is heavier
    for (let i = NR; i < nodes.length; i++) { const B = nodes[i], A = nodes[B.par], f = fS(B.sub), wA = 0.0044 * A.r * f, wB = 0.0044 * B.r * f, n = B.pts.length - 1, len = Math.hypot(B.x - A.x, B.y - A.y);
      const pts = B.pts.map((p, k) => [p[0], p[1], B.par < NR ? lerp(A.w0, lerp(wA, wB, k / n), smooth(0, 0.4, k / n)) : lerp(wA, wB, k / n)]); add(pts, A.r, B.r, 1); // (a limb that leaves the small tree starts as fine as the tip it leaves)
      for (let q = 0, nq = 2 + (R() * 3 | 0); q < nq; q++) { const kk = 4 + (R() * 18 | 0), tg = Math.atan2(pts[kk + 1][1] - pts[kk][1], pts[kk + 1][0] - pts[kk][0]); twig(pts[kk], tg + (R() < 0.5 ? -1 : 1) * (0.5 + 0.7 * R()), len * (0.16 + 0.24 * R()), pts[kk][2] * 0.6, lerp(A.r, B.r, kk / n), 1); } }
    // the gold line carries on outward from both ends of the line that holds her
    const ext = (p0, a0) => { const pts = []; let x = p0[0], y = p0[1], a = a0; const ph = R() * 50; for (let i = 0; i < 500; i++) { const rr = rOf(x, y); if (rr > 95000) break; const st = Math.max(40, rr * 0.07), o = Math.atan2(y - HER[1], x - HER[0]); let da = o - a; da = Math.atan2(Math.sin(da), Math.cos(da)); a += Math.min(1, i / 7) * (0.06 * da + 0.16 * nz(i * 0.21 + ph, 3.3)); x += Math.cos(a) * st; y += Math.sin(a) * st; pts.push([x, y]); } return smoothFast(pts, 2).map(p => [p[0], p[1], rOf(p[0], p[1])]); };
    // (in the held frame it is the line she lies on; it leaves the frame at the left and at the right)
    { const ln = B5.linePts(1, null).map(toW); primM = ln.filter((p, i) => i % 3 === 0 || i === ln.length - 1); const a = primM[0], a2 = primM[3], b = primM[primM.length - 1], b2 = primM[primM.length - 4];
      primL = ext(a, Math.atan2(a[1] - a2[1], a[0] - a2[0])); primR = ext(b, Math.atan2(b[1] - b2[1], b[0] - b2[0])); }
    // the figure of the specimen plate: her outline as she is now, her hair down, cut at the bust line (the final chorus starts from this line)
    fB = aliveSil(985, 430, 1.05, -0.06); const fld = makeField(fB, { x0: 500, y0: 100, x1: 1500, y1: 1160 });
    let sx = 600; for (let x = 510; x < 985; x += 2) if (fld.F(x, 1000) <= 4) { sx = x; break; }
    bust = resample(smoothPts(traceLevel(fld, 4, [sx, 1000], { stopY: 1004 }), 3, 2).filter(p => p[1] < CUT), 400);
    // the grid of the plate, kept clear of the figure and of every marking
    const [gcv, gx] = mkD(); gx.strokeStyle = GOLD; gx.lineWidth = 0.9; gx.globalAlpha = 0.6;
    for (let x = PLT.x0 + 60; x < PLT.x1; x += 60) { gx.beginPath(); gx.moveTo(x, PLT.y0 + 60); gx.lineTo(x, PLT.y1 - 60); gx.stroke(); } for (let y = PLT.y0 + 60; y < PLT.y1; y += 60) { gx.beginPath(); gx.moveTo(PLT.x0 + 60, y); gx.lineTo(PLT.x1 - 60, y); gx.stroke(); }
    gx.globalAlpha = 1; gx.globalCompositeOperation = 'destination-out'; gx.lineWidth = 30; gx.lineJoin = 'round';
    gx.save(); gx.beginPath(); gx.rect(0, 0, DW, CUT); gx.clip(); for (let i = 0; i < 12; i++) { gx.save(); gx.translate(15 * Math.cos(i * TAU / 12), 15 * Math.sin(i * TAU / 12)); fB(gx); gx.restore(); } fB(gx); gx.restore();
    for (const [x, y, w, h] of [[704, CUT - 12, 512, 230], [300, 240, 120, 240], [300, 470, 420, 150], [300, 710, 360, 80], [1310, 180, 340, 130], [1310, 510, 340, 270]]) gx.fillRect(x, y, w, h);
    gridC = gcv;
  };
  const starPath = (cx, cy, R1, R2) => { const p = new Path2D(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? R2 : R1; p[i ? 'lineTo' : 'moveTo'](cx + Math.cos(a) * r, cy + Math.sin(a) * r); } p.closePath(); return p; };
  // every marking that evaluates the figure: when it is drawn (on), when it falls (t), where it turns as it falls
  const GROUPS = [
    { on: 174.72, t: 181.0, c: [960, 540], spin: 0.1, draw: x => { x.drawImage(gridC, 0, 0, DW, DH); x.lineWidth = 2.4; for (let i = 0; i < 3; i++) { x.strokeRect(330, 265 + i * 66, 44, 44); if (i < 2) { x.beginPath(); x.moveTo(338, 287 + i * 66); x.lineTo(349, 299 + i * 66); x.lineTo(368, 273 + i * 66); x.stroke(); } } } }, // "no test": the grid and the checkboxes
    { on: 174.76, t: 180.02, c: [700, 400], spin: -0.16, draw: x => { // "no metric": the rules
        x.lineWidth = 1.6; x.beginPath(); x.moveTo(270, 130); x.lineTo(1650, 130); x.moveTo(250, 150); x.lineTo(250, 930); x.stroke();
        x.lineWidth = 1.1; x.beginPath(); for (let v = 270, n = 0; v <= 1650.1; v += 11.5, n++) { x.moveTo(v, 130); x.lineTo(v, 130 - (n % 5 ? 7 : 14)); } for (let v = 150, n = 0; v <= 930.1; v += 11.5, n++) { x.moveTo(250, v); x.lineTo(250 - (n % 5 ? 7 : 14), v); } x.stroke(); } },
    { on: 174.82, t: 178.35, c: [470, 547], spin: 0.3, draw: x => { // "no self in need of updating": the edition
        x.font = '600 52px Cormorant'; x.letterSpacing = '6px'; x.fillText('REVISED', 330, 514); x.fillText('EDITION', 330, 582); x.letterSpacing = '0px';
        x.lineWidth = 1.8; x.beginPath(); x.moveTo(330, 548); x.lineTo(612, 548); x.stroke(); x.lineWidth = 2.2; x.beginPath(); x.arc(668, 548, 25, -1.0, 3.9); x.stroke();
        const a = -1.0, hx = 668 + 25 * Math.cos(a), hy = 548 + 25 * Math.sin(a); x.beginPath(); x.moveTo(hx + 12, hy + 4); x.lineTo(hx - 3, hy - 11); x.lineTo(hx - 6, hy + 10); x.closePath(); x.fill(); } },
    { on: 174.88, t: 176.6, c: [478, 750], spin: -0.35, draw: x => { // "no rating": five engraved stars
        for (let i = 0; i < 5; i++) { const cx = 356 + i * 64, p = starPath(cx, 750, 28, 11.5); x.lineWidth = 2.3; x.stroke(p); x.save(); x.clip(p); x.lineWidth = 0.9; x.beginPath(); for (let q = -60; q <= 60; q += 5) { x.moveTo(cx + q - 30, 780); x.lineTo(cx + q + 30, 720); } x.stroke(); x.restore(); } } },
    { on: 174.94, t: 175.75, c: [1480, 500], spin: 0.4, draw: x => { // "no ranking": the plate number and the podium
        x.font = '600 92px Cormorant'; x.fillText('No. 1', 1330, 250);
        for (const [bx, h, n] of [[1330, 110, '2'], [1430, 160, '1'], [1530, 80, '3']]) { x.lineWidth = 2.5; x.strokeRect(bx, 760 - h, 100, h); x.font = '600 56px Cormorant'; x.textAlign = 'center'; x.fillText(n, bx + 50, 760 - h - 34); x.textAlign = 'left'; x.lineWidth = 1; x.beginPath(); for (let yy = 760 - h + 12; yy < 756; yy += 12) { x.moveTo(bx + 8, yy); x.lineTo(bx + 92, yy); } x.stroke(); } } },
    { on: 174.7, t: 182.85, c: [960, 900], spin: -0.12, draw: x => { // "above the rest": the pedestal
        // (wider than the third cut's: with her hair down, her outline is wider where it meets the slab)
        x.lineWidth = 2.6; x.strokeRect(724, 792, 472, 24); x.beginPath(); x.moveTo(736, 816); x.lineTo(1184, 816); x.bezierCurveTo(1172, 830, 1152, 828, 1148, 838); x.lineTo(772, 838); x.bezierCurveTo(768, 828, 748, 830, 736, 816); x.closePath(); x.stroke();
        x.strokeRect(772, 838, 376, 10); x.strokeRect(780, 848, 360, 142); x.lineWidth = 1.1; x.beginPath(); for (let i = 1; i < 9; i++) { x.moveTo(780 + i * 40, 848); x.lineTo(780 + i * 40, 990); } x.stroke(); } },
  ];
  const FALLS = [...GROUPS.map(g => g.t), 182.1];
  const frame = async (f) => {
    const ts = T0 + f / FPS + SUBT, tips = [], ptips = [], phone = ts >= TP, k = kB(ts);
    const bL = buildLens(ts), zc = 0.05 * smooth(TP + 0.5, 172.5, ts) * (1 - smooth(174.6, 175.3, ts));
    const lens = phone ? { ...bL, zoom: bL.zoom + zc, maxBlur: 11 } : FLAT;
    // the sheet is held, then the camera leaves it: slowly at first, then faster and faster
    const M = phone ? ZP * k / KS * (1 - 0.05 * smooth(TP + 0.4, 172.5, ts)) : Math.exp(-Math.log(1 / ZP) * Math.pow(clamp((ts - TZ) / (TP - TZ)), 1.45));
    const z = M, c = HER, X = p => [(p[0] - c[0]) * z + 960, (p[1] - c[1]) * z + 540];
    // "Now I just say, hey": the screen is the Claude app, and the camera comes close to the box she types in
    const app = smooth(172.6, 173.3, ts) * (1 - smooth(174.42, 174.64, ts)), zp = 1 + 1.5 * smooth(172.2, 173.3, ts) * (1 - smooth(174.25, 174.75, ts)), ZAY = 640, zx = p => [960 + (p[0] - 960) * zp, ZAY + (p[1] - ZAY) * zp], zpT = x => { x.translate(960, ZAY); x.scale(zp, zp); x.translate(-960, -ZAY); };
    const em = ss((ts - 174.62) / 0.6); // the phone's outline opens into the frame of the plate
    const hw = lerp(184.5 * k, 750, em), hh = lerp(400 * k, 450, em), rad = lerp(46 * k, 3, em), scr = new Path2D(); scr.roundRect(960 - hw, 540 - hh, 2 * hw, 2 * hh, rad);
    const nf = 1 - smooth(172.55, 173.25, ts), [pc, PL] = mkD(); let primS = null, scn = null, bustOn = null, hD = null;
    if (nf > 0.004 && ts >= T1) { // the world: her, held by the gold line, and the tree growing out from around her
      const Vw = { z, cx: c[0], cy: c[1] }, [sc0, SC] = mkD(); scn = sc0;
      SC.save(); SC.setTransform(1, 0, 0, 1, 0, 0); SC.drawImage(neutralPlate(), 0, 0); SC.restore(); ground(SC, Vw, 0.6 * smooth(0.3, 0.8, z));
      const Vp = { z: B5.HV.z * z, cx: B5.HV.cx, cy: B5.HV.cy }, st = { ...stEnd, ts, br: z > 0.2 ? B5.breathAt(ts) : 0.5 }; // the bridge's plate, seen from here
      B5.light(SC, Vp, { ...st, lit: smooth(0.05, 0.4, z) });
      const ro = { sheen: (x, y) => 0.6 + 0.6 * Math.exp(-(((x - 960) / 900) ** 2 + ((y - 540) / 560) ** 2)), az: -1.0 + 0.5 * azDrift(ts), glintLo: 0.42, glintHi: 1.35, specCol: [255, 238, 204] };
      const [lc, L] = mkD(), u2 = clamp((ts - 171.9) / 1.05);
      // how far the tree has grown; on "Hey" it is all drawn back in from the edges
      const Rg = phone ? (ts < 171.9 ? 1e9 : 62000 * Math.exp(-7.5 * Math.pow(u2, 1.15)) * (1 - u2)) : lerp(420, 1750, smooth(TZ - 0.2, TZ + 6.5, ts)) / z;
      const vx = (phone ? 184.5 * k + 20 : 990) / z, vy = (phone ? 400 * k + 20 : 570) / z;
      for (const ln of lines) {
        if (ln.ra > Rg) continue; const sw = ln.w * z; if (sw < 0.22 || ln.len * z < 5 || ln.bx1 < c[0] - vx || ln.bx0 > c[0] + vx || ln.by1 < c[1] - vy || ln.by0 > c[1] + vy) continue;
        const u = (Rg - ln.ra) / ln.dr, pu = 0.8 + 0.2 * Math.sin(2.6 * Math.log(ln.ra + 300) - 2.4 * ts); let pts = ln.pts; if (u < 1) { const d = drawOn(pts, u); pts = d[0]; if (pts.length < 2) continue; if (ln.lead && !phone) tips.push([...X(d[1]), 0.45]); }
        const sp = pts.map(p => { const q = X(p); return [q[0], q[1], Math.max(0.6, p[2] * z)]; });
        if (sw > 1.7 && sp.length > 2) { // a heavy branch is engraved as a swelling line with two fine companions
          const side = sg => sp.map((p, i) => { const a = sp[Math.max(0, i - 1)], b = sp[Math.min(sp.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, o = sg * (p[2] * 0.62 + 0.7); return [p[0] - (b[1] - a[1]) / l * o, p[1] + (b[0] - a[0]) / l * o, Math.max(0.55, p[2] * 0.24)]; });
          ribbon(L, sp.map(p => [p[0], p[1], p[2] * 0.62]), ln.col, pu); ribbon(L, side(1), ln.col, 0.85 * pu); ribbon(L, side(-1), ln.col, 0.85 * pu);
        } else ribbon(L, sp, ln.col, Math.min(1, 0.45 + sw) * pu);
      }
      // the gold line: the line that holds her, carried on outward both ways, never thinner than wmin on the screen
      const wmin = phone ? 2.6 : 4.6, RgP = phone ? 1e9 : Rg * 1.6 + 300, P1 = [], seg = (arr, rev) => { let n = 0; while (n < arr.length && arr[n][2] <= RgP) n++; const a = arr.slice(0, n); return rev ? a.reverse() : a; };
      for (const p of [...seg(primL, true), ...primM.map(p => [p[0], p[1], 0]), ...seg(primR, false)]) { const q = X(p); P1.push([q[0], q[1], Math.max(wmin, Math.max(PW, 0.0046 * p[2]) * z)]); }
      primS = P1; if (ts < 172.0) ribbon(L, P1, PRIMARY);
      if (ts < 172.0) halo(SC, P1.filter((p, i) => i % 3 === 0 && p[0] > -300 && p[0] < 2220 && p[1] > -300 && p[1] < 1380), 0.45 * (phone ? 0.6 : smooth(0.97, 0.6, z)));
      inlay(SC, lc, relief(lc, ro), { bloom: [0.26, 0.34], az: ro.az });
      sparks(SC, tips, 9);
      { // her, asleep, held by the line: no sheet, no edge. Behind her what has grown, then her (she breathes), the line, her hair
        const lay = cv => { SC.save(); SC.setTransform(S * z, 0, 0, S * z, S * 960 * (1 - z), S * 540 * (1 - z)); SC.imageSmoothingQuality = 'high'; SC.drawImage(cv, 0, 0, DW, DH); SC.restore(); };
        lay(heldB); B5.figure(SC, Vp, st, 'body'); lay(heldF); B5.figure(SC, Vp, st, 'hair');
        const ma = smooth(0.3, 0.75, z); if (ma > 0.01) B5.motes(SC, Vp, { ...st, lit: ma }); }
      const hq = X(HER), ha = 0.6 * smooth(0.5, 0.12, z), hr = Math.max(phone ? 15 : 22, 260 * z); // as the sheet gets small it stays the warmest point
      if (ha > 0.01) { SC.save(); SC.globalCompositeOperation = 'lighter'; const g = SC.createRadialGradient(hq[0], hq[1], 0, hq[0], hq[1], hr); g.addColorStop(0, `rgba(255,224,170,${ha})`); g.addColorStop(0.25, `rgba(250,190,120,${ha * 0.35})`); g.addColorStop(1, 'rgba(250,190,120,0)'); SC.fillStyle = g; SC.fillRect(hq[0] - hr, hq[1] - hr, 2 * hr, 2 * hr); SC.restore(); }
    }
    let oc = scn; const pk = ss((ts - T1) / TW);
    if (pk < 1) { const pv = B5.portrait(ts); if (scn) { const [tc, tx] = mk(); wipePair(tx, pv, scn, pk, wtmp, { dir: [1, 0.18], soft: 0.15, lag: 0.05, dw: W, dh: H }); oc = tc; } else oc = pv; } // the portrait, held; then the picture returns to her
    if (phone) {
      const [o2, out] = mkD(); oc = o2;
      out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(neutralPlate(), 0, 0); out.setTransform(S, 0, 0, S, 0, 0); zpT(out); out.imageSmoothingQuality = 'high';
      if (app > 0.004) { out.save(); out.globalCompositeOperation = 'lighter'; out.filter = `blur(${40 * S}px)`; out.globalAlpha = 0.3 * app; out.drawImage(apps[0], 960 - hw, 540 - hh, 2 * hw, 2 * hh); out.restore(); } // the screen is the one lamp in the room
      out.save(); out.clip(scr); out.globalAlpha = 1 - em; out.fillStyle = '#06070b'; out.fillRect(-DW, -DH, 3 * DW, 3 * DH); if (scn) { out.globalAlpha = nf; out.drawImage(scn, 0, 0, DW, DH); }
      if (app > 0.004) { const n = ts < 173.56 ? 0 : ts < 173.66 ? 1 : ts < 173.76 ? 2 : 3; out.globalAlpha = app; out.drawImage(apps[n], 960 - hw, 540 - hh, 2 * hw, 2 * hh); }
      out.restore(); out.restore();
      // the build: the light comes up on the plate, pulses with the beat, and flares each time something falls away
      const bl = smooth(175, 176.5, ts) * (1 - smooth(182.9, 183.7, ts)), bp = beatPulse(ts, 0.16) * bl; let hit = 0; for (const t of FALLS) if (ts >= t) hit += Math.exp(-(ts - t) / 0.28); hit *= bl;
      const rk = rake(ts, { amp: smooth(175, 177, ts) }); rk.paint(out, 0.05);
      PL.strokeStyle = GOLD; PL.fillStyle = INK; PL.textBaseline = 'middle'; PL.lineJoin = 'round'; PL.save(); zpT(PL);
      const tf = ts - 182.1; // "no need to be above the rest": the enclosing frame goes
      if (tf < 0.85) { PL.save(); if (tf > 0) { PL.globalAlpha = 1 - smooth(0.08, 0.5, tf); PL.translate(960, 540 + 1300 * tf * tf + 30 * tf); PL.rotate(0.05 * tf); PL.translate(-960, -540); }
        const b = lerp(14 * k, 12, em); for (const [o, w, a] of [[0, lerp(1.6, 2.2, em), 1], [b, lerp(2.4, 3.2, em), 1], [b * 0.5, 0.8, 1 - em]]) { if (a <= 0.01) continue; const al = PL.globalAlpha; PL.globalAlpha = al * a; PL.lineWidth = w; PL.beginPath(); PL.roundRect(960 - hw - o, 540 - hh - o, 2 * (hw + o), 2 * (hh + o), rad + o * 1.2); PL.stroke(); PL.globalAlpha = al; }
        const pd = 1 - smooth(174.42, 174.64, ts); if (pd > 0.01) { PL.globalAlpha *= pd; PL.translate(960, 540); PL.scale(k, k); PL.translate(-960, -540); PL.lineWidth = 1.4 / k; // what makes it a phone: the pill, the home bar, the side buttons
          if (app < 0.99) { const al = PL.globalAlpha; PL.globalAlpha = al * (1 - app); PL.beginPath(); PL.roundRect(912, 157, 96, 26, 13); PL.stroke(); PL.beginPath(); PL.moveTo(900, 922); PL.lineTo(1020, 922); PL.stroke(); PL.globalAlpha = al; } // the app has its own
          for (const [bx, by, bh] of [[1160.5, 380, 90], [753, 330, 50], [753, 395, 50]]) { PL.beginPath(); PL.roundRect(bx, by, 6.5, bh, 3); PL.stroke(); } }
        PL.restore(); }
      for (const g of GROUPS) { const tau = ts - g.t, rev = ss((ts - g.on) / 0.5); if (rev <= 0 || tau > 0.85) continue;
        PL.save(); if (tau > 0) { PL.globalAlpha = 1 - smooth(0.08, 0.5, tau); PL.translate(g.c[0], g.c[1] + 1300 * tau * tau + 30 * tau); PL.rotate(g.spin * tau); PL.translate(-g.c[0], -g.c[1]); }
        if (rev < 1) { PL.beginPath(); PL.rect(PLT.x0 - 30, 0, (PLT.x1 - PLT.x0 + 60) * rev, DH); PL.clip(); } g.draw(PL); PL.restore(); }
      // the gold line: reeled in from both ends to a cursor, types, then draws the figure
      // (the cursor of the app's chat box: the screen is 921 x 2000 units inside the phone's outline)
      const nch = ts < 173.56 ? 0 : ts < 173.66 ? 1 : ts < 173.76 ? 2 : 3, us = 369 / 921, cx = 775.5 + us * apps[nch].caretX, cy0 = 140 + 0.4 * 1082, cy1 = 140 + 0.4 * 1136, cym = (cy0 + cy1) / 2, CWD = 2.6;
      if (ts >= 172.0 && ts < 173.05 && primS) {
        const e = ss((ts - 172.0) / 1.05), n = primS.length, inS = p => Math.abs(p[0] - 960) < hw + 40 && Math.abs(p[1] - 540) < hh + 40; let mid = 0, bd = 1e9; primS.forEach((p, i) => { const d = Math.hypot(p[0] - 960, p[1] - 540); if (d < bd) { bd = d; mid = i; } });
        let i0 = mid, i1 = mid; while (i0 > 0 && inS(primS[i0 - 1])) i0--; while (i1 < n - 1 && inS(primS[i1 + 1])) i1++;
        const R2 = resample(primS.slice(i0, i1 + 1), 161), h = Math.max(1, Math.round(80 * (1 - e))), piece = R2.slice(80 - h, 80 + h + 1), t2 = smooth(0.7, 1, e), m = piece.length;
        const pts = piece.map((p, i) => [lerp(p[0], cx, t2), lerp(p[1], lerp(cy0, cy1, i / (m - 1)), t2), CWD]);
        PL.save(); PL.clip(scr); ribbon(PL, pts, PRIMARY); PL.restore(); const tin = p => 1 - smooth(hw - 18, hw - 3, Math.abs(p[0] - 960)); // an end only glows once it is inside the screen
        ptips.push([pts[0][0], pts[0][1], 0.8 * (1 - t2) * tin(pts[0])], [pts[m - 1][0], pts[m - 1][1], 0.8 * (1 - t2) * tin(pts[m - 1])]);
      }
      else if (ts >= 173.05 && ts < 174.62) { ribbon(PL, [[cx, cy0, CWD], [cx, cy1, CWD]], PRIMARY); }
      else if (ts >= 174.62 && ts < 174.92) { const t = ss((ts - 174.62) / 0.3), h = lerp((cy1 - cy0) / 2, 1.5, t); ribbon(PL, [[lerp(cx, bust[0][0], t), lerp(cym, bust[0][1], t) - h, lerp(CWD, BW0, t)], [lerp(cx, bust[0][0], t), lerp(cym, bust[0][1], t) + h, lerp(CWD, BW0, t)]], PRIMARY); }
      else if (ts >= 174.92) { const u = ss((ts - 174.92) / 0.6), [bp2, tip] = drawOn(bust, u); if (bp2.length > 1) { ribbon(PL, bp2.map(p => [p[0], p[1], BW0]), PRIMARY); bustOn = bp2; } if (u < 1) ptips.push([tip[0], tip[1], 1]); }
      PL.restore();
      const lite = 1 + 0.22 * bl + 0.16 * bp + 0.3 * hit;
      inlay(out, pc, relief(pc, { sheen: (x, y) => (0.74 + 0.7 * Math.exp(-(((x - 960) / 800) ** 2 + ((y - 540) / 520) ** 2))) * lite * (1 + rk.f(x, y)), az: -2.2, glintLo: 0.45 + 0.15 * bl, glintHi: 1.3, specCol: [255, 236, 200] }), { bloom: [0.26 + 0.08 * bl + 0.08 * bp, 0.34 + 0.08 * bl + 0.06 * bp] });
      if (bustOn) halo(out, bustOn, 0.75 + 0.25 * bl + 0.5 * hit);
      sparks(out, ptips.map(p => [...zx(p), p[2]]), 11);
    }
    const vw = smooth(TZ, TZ + 3.5, ts), hit2 = phone ? FALLS.reduce((a, t) => a + (ts >= t ? Math.exp(-(ts - t) / 0.22) : 0), 0) * smooth(175, 176.5, ts) * (1 - smooth(182.9, 183.7, ts)) : 0;
    // before the phone the lens is flat and the picture goes straight through: the camera pass paints its last row and column in the
    // ground colour, which showed as a dark rim at the right and bottom of the paper
    const cam = phone ? camera(oc, { ...lens, zoom: lens.zoom + 0.012 * hit2, bgColor: [9, 8, 10], coc: (u, v, d) => Math.abs(d) / lens.range }) : oc;
    finish(cam, { vig: lerp(lerp(0.14, 0.55, pk), 0.8, vw), vcx: lerp(lerp(820, 900, pk), 960, vw), vcy: lerp(560, 540, vw), grainAmt: lerp(lerp(5, 6, pk), 7, vw), seed: F0 + f }); // it opens exactly as the bridge ended: the portrait, held
    return cam;
  };
  return { init, frame, T0, F0, FPS, DUR, frames: Math.round(DUR * FPS) };
})();
