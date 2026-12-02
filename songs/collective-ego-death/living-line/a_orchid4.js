// Movement III: the orchid. Verse 2, the short pre-chorus and the start of the half-chorus, 94.58 s to 126.0 s.
// The travelling line tilts and becomes a stem. A flower opens from it. A cold, thin apparatus measures it and reads out
// a score; the flower keeps opening past its measurement and the apparatus chases it in little mechanical steps. On
// "It was never zero-sum" the readout gives up, and a second bloom opens exactly where the number was. Colour arrives in
// the petals. In the half-chorus the contour rings of the shell come back as ripples, and on "take a breath" both blooms
// open past themselves into light while the line travels on. Needs f_orchid.js for petal().
// FOURTH CUT (Nov 30): a copy of a_orchid.js (the third cut's scene, left as it is) with one change, after Adita's note of
// Nov 29 ("can you make them different"): the heart of every bloom. The lip is one wide ruffled fan, wider than it is long from
// the moment it starts to grow, under a small round column. No side lobes, no long lobe, no curls at a tip: nothing round sits
// beside anything long, and nothing hangs. RULE: no part of any flower may read as anatomy, at any size or moment of its growth.
AN.orchid4 = (() => {
  const F0 = 2270, FPS = 24, T0 = F0 / FPS /* 94.58 s */, TEND = 3024 / FPS /* 126.0 s */, DUR = TEND - T0;
  const C = [770, 545], K1 = 1.36, C2 = [1436, 604], K2 = 0.6;
  const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); }, eo = x => { x = clamp(x); return 1 - (1 - x) ** 3; }, gr = (ts, t0, d) => eo((ts - t0) / d);
  const ST = [108.9, 109.9, 110.6, 111.3, 111.9, 112.5], VAL = ['98.7', '99.1', '99.4', '99.8', '100.3', '101.1', '102.6'];
  const stemPts = [[130, 1360], [240, 1190], [356, 985], [520, 792], [676, 636], [770, 556], [900, 410], [1040, 312], [1200, 248], [1380, 206], [1570, 190], [1760, 205], [1940, 170], [2090, 96]];
  let PR, iC = 0, pcV, fld, sheen;
  // the view (second cut): in on the first bloom as it opens, back as it is measured, across to the readout and close on the number
  // while the apparatus chases it, closer still on the second bloom opening where the number was, back for the half-chorus
  const ZT = pchip([[T0, 0], [97.2, 0], [101.6, Math.log(1.5)], [104.3, Math.log(1.12)], [107.8, Math.log(1.25)], [110.6, Math.log(1.9)], [113.4, Math.log(1.9)], [116.2, Math.log(2.05)], [118.4, Math.log(2.0)], [121.2, 0], [124.3, Math.log(1.07)], [126.1, 0]], 0);
  const VX = pchip([[T0, 960], [97.2, 960], [101.6, 790], [104.3, 900], [107.8, 1080], [110.6, 1440], [113.4, 1450], [116.2, 1436], [118.4, 1430], [121.2, 960], [126.1, 960]], 0);
  const VY = pchip([[T0, 540], [97.2, 540], [101.6, 525], [104.3, 520], [107.8, 580], [110.6, 665], [113.4, 650], [116.2, 598], [118.4, 600], [121.2, 540], [126.1, 540]], 0);
  const wS = i => i < iC ? lerp(19, 12, i / iC) : lerp(11, 3, clamp((i - iC) / 133));
  // three parallel strands, drawn on by arc length
  const stem3 = (ctx, pts, w0, w1, u = 1, col = '#B99A5E', tips = null) => {
    if (u <= 0) return; const [sm, tip] = drawOn(crSample(pts, 24), u), n = sm.length; if (n < 2) return;
    for (const off of [-1, 0, 1]) ribbon(ctx, sm.map((p, i) => { const a = sm[Math.max(0, i - 1)], b = sm[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, w = lerp(w0, w1, i / n); return [p[0] - (b[1] - a[1]) / l * off * w * 0.5, p[1] + (b[0] - a[0]) / l * off * w * 0.5, off ? 1.1 : 0.5]; }), col);
    if (tips && u < 1) tips.push([tip[0], tip[1], 0.8]);
  };
  // one bloom. g = growth 0..1 of [sepal top, sepal left, sepal right, petal left, petal right, (unused), lip, column]
  const bloomOn = (ctx, wash, [cx, cy], k, g, o = {}) => {
    const { over = 1, ex = 0, colT = 1, seed = 0, spots = 0, tend = 0, rot = 0 } = o, paths = [], q = k / 1.36, ws = Math.sqrt(q);
    const sz = x => (0.04 + 0.96 * x) * over * (1 + 0.5 * ex), ph = x => (0.3 + 0.7 * x) * (1 + 0.2 * ex), wvk = x => (0.55 + 0.45 * x) * (1 - 0.6 * ex) * ws;
    const thr = mix('#B8935A', o.throat || '#C2548F', colT), W = colT > 0.02 ? wash : null, wa = a => `rgba(${o.washRGB || '190,70,140'},${(a * colT).toFixed(3)})`;
    const P = (gi, oo) => { if (gi <= 0) return null; const r = petal(ctx, W, { ...oo, cx, cy: cy + (oo.dy || 0) * q, ang: oo.ang + rot, len: oo.len * k * sz(gi), phi: oo.phi * ph(gi), wv: (oo.wv || 1.15) * wvk(gi), throat: oo.throat || thr, washCol: wa(oo.wa || 0.5) }); paths.push(r.path); return r; };
    const sep = { phi: 0.6, pow: 0.55, nV: 36, tint: 0.7, inter: true, contour: true };
    P(g[0], { ...sep, ang: -Math.PI / 2, len: 248, seed: seed + 2 }); P(g[1], { ...sep, ang: 2.2, len: 232, seed: seed + 3 }); P(g[2], { ...sep, ang: Math.PI - 2.2, len: 232, seed: seed + 4 });
    const pet = { len: 256, phi: 1.26, pow: 0.4, nV: 84, tint: 0.62, ruffle: 0.05, inter: true, contour: true, wv: 1.25 };
    const pl = P(g[3], { ...pet, ang: Math.PI + 0.2, seed: seed + 5 }), pr = P(g[4], { ...pet, ang: -0.2, seed: seed + 6 });
    if (spots > 0) { const R = rng(12 + seed), col = mix('#C9A25E', '#DA63A4', colT); for (const Pp of [pl, pr]) for (let i = 0; i < 520; i++) { const rho = 0.1 + 0.44 * Math.pow(R(), 1.4), f = (R() * 2 - 1) * 1.05, rr = (0.8 + R() * 1.4) * ws; if (!Pp) continue; const p = Pp.pt(rho, f); ctx.globalAlpha = 0.95 * (1 - rho * 1.4) * spots * (1 - ex); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(p[0], p[1], rr, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1; }
    const lipc = { throat: mix('#B8935A', '#DB4A94', colT), gold: mix('#D9B36A', '#EDB064', colT), wa: 0.75, tint: 0.92, wv: 1.2, hatch: false };
    const gl = g[6], lp = P(gl, { ...lipc, dy: 14, ang: Math.PI / 2, len: 96, phi: 1.02 * (0.8 + 0.2 * gl) / (0.3 + 0.7 * gl), pow: 0.22, warp: 0.5, ruffle: 0.085, nV: 44, seed: seed + 9, inter: true });
    if (lp && gl > 0.5) { const R = rng(21 + seed), a = smooth(0.5, 0.9, gl) * (1 - ex); for (let i = 0; i < 30; i++) { const rho = 0.2 + 0.3 * R(), f = (R() * 2 - 1) * 0.8, rr = (1.1 + R() * 1.5) * ws, p = lp.pt(rho, f); ctx.globalAlpha = 0.9 * a; ctx.fillStyle = mix('#D9B36A', '#F6D9A0', colT); ctx.beginPath(); ctx.arc(p[0], p[1], rr, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1; } // the spots of the throat
    if (g[7] > 0) { // the column: a small round button at the heart of the flower
      const c = g[7] * q, cr = 19 * c, yy = cy - 1 * q;
      ctx.save(); ctx.globalCompositeOperation = 'destination-out'; ctx.beginPath(); ctx.arc(cx, yy, cr, 0, TAU); ctx.fill(); ctx.restore();
      ctx.strokeStyle = '#F0DDAA'; ctx.lineWidth = 1.6 * ws; ctx.beginPath(); ctx.arc(cx, yy, cr, 0, TAU); ctx.stroke();
      for (let j = 0; j < 14; j++) { const a = j / 14 * TAU + rot; ctx.lineWidth = 0.7 * ws; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * 9.5 * c, yy + Math.sin(a) * 9.5 * c); ctx.lineTo(cx + Math.cos(a) * (cr - 2.5 * c), yy + Math.sin(a) * (cr - 2.5 * c)); ctx.stroke(); }
      ctx.fillStyle = '#FFF4D0'; ctx.beginPath(); ctx.arc(cx, yy, 6.5 * c, 0, TAU); ctx.fill();
    }
    return { paths, pl, pr };
  };
  const budOn = (ctx, wash, x, y, ang, len, open, g, colT) => {
    if (g <= 0) return [];
    if (!open) return [petal(ctx, null, { cx: x, cy: y, ang, len: len * (0.1 + 0.9 * g), phi: 0.5 * (0.5 + 0.5 * g), pow: 0.75, nV: 12, seed: x, wv: 1.0, throat: '#A8935A', hatch: false }).path];
    return [-1, 1, 0].map(d => petal(ctx, colT > 0.02 ? wash : null, { cx: x, cy: y, ang: ang + d * open * g, len: len * (d ? 0.92 : 1) * (0.1 + 0.9 * g), phi: 0.52, pow: 0.7, nV: 16, seed: x + d, wv: 1.0, tint: 0.85, throat: mix('#B8935A', '#C2548F', colT), washCol: `rgba(200,70,140,${(0.4 * colT).toFixed(3)})`, hatch: false, inter: true }).path);
  };
  const BUDS = [[1404, 138, -1.25, 62, 0, 1392, 204, 98.8], [1540, 142, -1.05, 44, 0, 1530, 192, 99.6], [1236, 168, -1.32, 118, 0.62, 1212, 244, 100.4]];
  const init = async () => {
    PR = resample(crSample(stemPts, 24), 400);
    let best = 1e9; PR.forEach((p, i) => { const d = Math.hypot(p[0] - C[0], p[1] - 556); if (d < best) { best = d; iC = i; } });
    sheen = (x, y) => 0.16 + 1.05 * Math.exp(-(((x - 860) / 620) ** 2 + ((y - 500) / 460) ** 2)) + 0.5 * Math.exp(-(((x - 1500) / 300) ** 2 + ((y - 640) / 160) ** 2));
    const [p, px] = mkD(); plate(px, { base: [11, 11, 14], tint: [32, 22, 50], sheen: (x, y) => 0.62 * Math.exp(-(((x - 840) / 720) ** 2 + ((y - 520) / 500) ** 2)) }); pcV = p;
    // the silhouette of both blooms fully open: the ripples of the half-chorus are its contour lines
    const [sc, sx] = mkD(0.25), one = [1, 1, 1, 1, 1, 1, 1, 1], paths = [...bloomOn(sx, null, C, K1, one, { over: 1.14 }).paths, ...bloomOn(sx, null, C2, K2, one, { rot: 0.1 }).paths];
    for (const [x, y, ang, len, open] of BUDS) paths.push(...budOn(sx, null, x, y, ang, len, open, 1, 0));
    fld = makeField(ctx => { for (const q of paths) ctx.fill(q); });
  };
  const loops = d => {
    const out = [];
    for (const [sx0, sy, dir, xe] of [[fld.x0 + 12, C[1], 1, C[0]], [fld.x1 - 12, C2[1], -1, C2[0]]]) {
      let sx = null; for (let x = sx0; dir > 0 ? x < xe : x > xe; x += 2 * dir) if (fld.F(x, sy) <= d) { sx = x; break; }
      if (sx === null || (out.length && out[0].some(p => Math.abs(p[0] - sx) < 6 && Math.abs(p[1] - sy) < 6))) continue;
      const raw = traceLevel(fld, d, [sx, sy], { maxSteps: 4000 }), cut = []; for (let i = 0; i < raw.length; i++) { cut.push(raw[i]); if (i > 80 && Math.hypot(raw[i][0] - raw[0][0], raw[i][1] - raw[0][1]) < 3.5) break; }
      out.push(smoothClosed(cut, 6));
    }
    return out;
  };
  const frame = async (f) => {
    const ts = T0 + f / FPS + SUBT, tips = [], stips = [];
    const m1 = ss((ts - T0 - 0.15) / 3.2), m2 = ss((ts - 124.3) / (TEND - 0.05 - 124.3)), mw = clamp(1 - m1 + m2); // 1 = the travelling wave, 0 = the stem
    const hand = Math.max(1 - smooth(T0, 98, ts), smooth(124.3, TEND, ts)), hw = Math.max(1 - smooth(T0 + 0.3, 98.2, ts), smooth(124.2, 125.8, ts)); // hw: how much the camera is the one both neighbours share
    const adj = smooth(108.2, 113.2, ts), over = 1 + 0.13 * adj + 0.008 * Math.sin(TAU * (ts - 100) / 5.5), ex = ss((ts - 123.76) / 2.0), colT = smooth(107.5, 117, ts);
    let nst = 0, adjS = 0, tick = 0; for (const t of ST) { if (ts >= t) { nst++; tick += 0.022 * Math.exp(-(ts - t) / 0.22); } adjS += eo((ts - t) / 0.18) / ST.length; }
    // camera and view: the lens zoom covers the tilt, the view gives the rest
    const kk = smooth(96.5, 99, ts) * (1 - smooth(123.6, 125.4, ts)), tl = (0.08 + 0.05 * Math.sin((ts - 97) * 0.21)) * kk, yw = 0.11 * Math.sin((ts - 97) * 0.17 + 0.6) * kk, zcam = 1 + 0.9 * Math.abs(tl) + 0.62 * Math.abs(yw);
    const V = { z: Math.exp(ZT(ts) + tick) / zcam, cx: VX(ts), cy: VY(ts) }, vz = V.z, inv = (x, y) => [(x - 960) / vz + V.cx, (y - 540) / vz + V.cy], wk = Math.pow(vz, 0.8);
    const [lc, L] = mkV(V), [wc, wash] = mkV(V), [fc1, F1] = mkV(V), paths1 = [];
    // the primary line and the two strands that grow out of it to make the stem (laid in screen space: as a wave it belongs to the frame, as a stem to the plate)
    const Wv = travelWave(ts, 540, mw), prim = PR.map((p, i) => { const q = viewX(V, p); return [lerp(q[0], Wv[i][0], mw), lerp(q[1], Wv[i][1], mw)]; });
    const gS = gr(ts, 96.6, 3.0) * (1 - smooth(124.0, 125.3, ts));
    L.save(); L.setTransform(S, 0, 0, S, 0, 0);
    if (gS > 0.01) for (const off of [-1, 1]) { const pts = []; for (let i = 0; i < 400; i++) { const a = prim[Math.max(0, i - 1)], b = prim[Math.min(399, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, w = wS(i) * vz * gS * 0.5 * off; pts.push([prim[i][0] - (b[1] - a[1]) / l * w, prim[i][1] + (b[0] - a[0]) / l * w, 1.3 * wk]); } ribbon(L, pts, '#B99A5E', gS); }
    ribbon(L, prim.map(p => [p[0], p[1], lerp(2.7 * wk, TW, mw)]), PRIMARY);
    L.restore();
    // the half-chorus: the contour bands of the shell come back around both blooms, heavy and ornamented as they were, and let go
    // outward on every beat with the stem running through them
    if (ts > 121.2 && m2 < 1) for (const b of [121.3, 121.86, 122.42, 122.97, 123.51, 124.06]) { const a = ts - b; if (a <= 0) continue; const al = Math.exp(-a / 2.6) * smooth(0, 0.08, a) * (1 - m2); if (al < 0.02) continue;
      for (const lp of loops(14 + 430 * (1 - Math.exp(-a / 2.1)))) { const n = lp.length, wob = 10 * smooth(0.4, 2.5, a), pts = lp.map((p, i) => { const q = lp[(i + 3) % n], r = lp[(i - 3 + n) % n], l = Math.hypot(q[0] - r[0], q[1] - r[1]) || 1, nx = -(q[1] - r[1]) / l, ny = (q[0] - r[0]) / l, o = wob * Math.sin(i * 0.035 + b * 3 + ts * 1.3); return [p[0] + nx * o, p[1] + ny * o, nx, ny]; });
        pts.push(pts[0], pts[1], pts[2]); // closed
        ribbon(L, pts.map(p => [p[0], p[1], 3.6]), '#E2B467', al); for (const sg of [-1, 1]) ribbon(L, pts.map(p => [p[0] + p[2] * 8 * sg, p[1] + p[3] * 8 * sg, 1.0]), '#D09A52', al * 0.9); } }
    // buds along the raceme, the flower, then the second bloom: all on one layer so they can let go together
    for (const [x, y, ang, len, open, px, py, t0] of BUDS) { stem3(F1, [[px, py], [(px + x) / 2 + 6, (py + y) / 2 + 4], [x, y]], 4, 3, gr(ts, t0, 1.0), '#B99A5E', tips); paths1.push(...budOn(F1, wash, x, y, ang, len, open, gr(ts, t0 + 0.6, open ? 3.0 : 2.2), colT)); }
    const g1 = [gr(ts, 97.7, 4.2), gr(ts, 98.2, 4.2), gr(ts, 98.6, 4.2), gr(ts, 99.4, 4.6), gr(ts, 99.9, 4.6), gr(ts, 101.6, 3.2), gr(ts, 102.4, 3.4), gr(ts, 103.0, 2.0)];
    const b1 = bloomOn(F1, wash, C, K1, g1, { over, ex, colT, seed: 0, spots: gr(ts, 104.2, 2.5), tend: gr(ts, 104.6, 1.6) }); paths1.push(...b1.paths);
    stem3(F1, [[1290, 227], [1298, 312], [1334, 412], [1402, 498], [1436, 584]], 4.5, 3, gr(ts, 114.4, 1.8), '#B99A5E', tips);
    const t2 = 115.5, g2 = [gr(ts, t2, 3.6), gr(ts, t2 + 0.3, 3.6), gr(ts, t2 + 0.6, 3.6), gr(ts, t2 + 0.9, 3.8), gr(ts, t2 + 1.2, 3.8), gr(ts, t2 + 1.9, 2.6), gr(ts, t2 + 2.2, 2.8), gr(ts, t2 + 2.0, 1.8)];
    const b2 = bloomOn(F1, wash, C2, K2, g2, { over: 1 + 0.008 * Math.sin(TAU * (ts - 101) / 5.5), ex, colT: 1, seed: 40, spots: gr(ts, t2 + 2.6, 2), tend: gr(ts, t2 + 3.4, 1.4), throat: '#D64C97', washRGB: '215,70,150', rot: 0.1 }); paths1.push(...b2.paths);
    const fa = 1 - ex;
    if (fa > 0.004) { L.save(); L.globalCompositeOperation = 'destination-out'; L.globalAlpha = fa; for (const p of paths1) L.fill(p); L.restore(); L.save(); L.setTransform(1, 0, 0, 1, 0, 0); L.globalAlpha = fa; L.drawImage(fc1, 0, 0); L.restore(); }
    // the evaluation apparatus: cold, precise, thin, and kept clear of every stem and petal
    const aOut = 1 - smooth(113.3, 115.6, ts);
    if (ts > 100 && aOut > 0.004) {
      const sil = '#C3CAD0', M = (x1, y1, x2, y2, w = 1.2) => { L.beginPath(); L.moveTo(x1, y1); L.lineTo(x2, y2); L.lineWidth = w; L.stroke(); };
      L.save(); L.globalAlpha = aOut; L.strokeStyle = sil; L.fillStyle = sil;
      const yd = 150 - 36 * adjS, xa = 420 - 46 * adjS, xb = 1110 + 54 * adjS, u1 = ss((ts - 100.0) / 2.2), xh = lerp(xa, xb, u1);
      M(xa, yd, xh, yd); M(xa, yd - 10, xa, yd + 10); if (u1 >= 1) M(xb, yd - 10, xb, yd + 10);
      for (let x = xa, n = 0; x <= xh + 0.1; x += 11.5, n++) M(x, yd, x, yd + (n % 5 ? 5 : 10), 0.9);
      if (u1 < 1) stips.push([xh, yd, 0.7]);
      const xv = 366 - 44 * adjS, ya = 212 - 48 * adjS, yb = 838 + 40 * adjS, u2 = ss((ts - 101.2) / 2.2), yh = lerp(ya, yb, u2);
      if (u2 > 0) { M(xv, ya, xv, yh); M(xv - 10, ya, xv + 10, ya); if (u2 >= 1) M(xv - 10, yb, xv + 10, yb); for (let y = ya, n = 0; y <= yh + 0.1; y += 11.5, n++) M(xv, y, xv + (n % 5 ? 5 : 10), y, 0.9); if (u2 < 1) stips.push([xv, yh, 0.7]); }
      const u3 = ss((ts - 103.2) / 0.6), bx = 1150 + 42 * adjS, by = 842 + 40 * adjS; if (u3 > 0) { M(bx, by, bx, by - 30 * u3, 1.3); M(bx, by, bx - 30 * u3, by, 1.3); }
      const u4 = ss((ts - 103.8) / 0.8);
      if (u4 > 0 && b1.pr) { const a0 = b1.pr.pt(1, 0.42), A = [a0[0] + 12, a0[1]], [cl] = drawOn([A, [1296, 652], [1352, 652]], u4); L.beginPath(); L.arc(A[0], A[1], 3.4, 0, TAU); L.fill(); if (cl.length > 1) { L.beginPath(); L.moveTo(cl[0][0], cl[0][1]); for (const q of cl) L.lineTo(q[0], q[1]); L.lineWidth = 1.2; L.stroke(); } }
      // the readout: a label and one large number, legible on a phone
      const label = 'RARITY SCORE'.slice(0, Math.round(clamp((ts - 104.4) / 0.9) * 12));
      L.textBaseline = 'middle'; L.fillStyle = '#DDE2E6'; L.font = '500 46px JBMono'; L.letterSpacing = '3px'; if (label) L.fillText(label, 1372, 608);
      if (ts >= 105.2) { const cnt = eo((ts - 105.2) / 2.1), num = ts >= 113.4 ? '--.-' : cnt < 1 ? (98.7 * cnt).toFixed(1) : VAL[nst]; L.font = '500 92px JBMono'; L.letterSpacing = '2px'; L.fillText(num, 1367, 694); }
      L.letterSpacing = '0px'; L.restore();
    }
    const [oc, out] = mkD(), pv = smooth(95.5, 104, ts) * (1 - smooth(123.2, 125.6, ts)), rk = rake(ts), bp = ts > 121.2 ? beatPulse(ts) * (1 - m2) : 0;
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(neutralPlate(), 0, 0); if (pv > 0) { out.globalAlpha = pv; out.drawImage(pcV, 0, 0); } out.restore();
    ground(out, V, 0.8 * kk); rk.paint(out);
    const wa = 0.55 * Math.pow(1 - ex, 0.6); if (wa > 0.01) { out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'lighter'; out.filter = `blur(${18 * S * vz}px)`; out.globalAlpha = wa; out.drawImage(wc, 0, 0); out.restore(); }
    if (hand > 0.01) halo(out, prim, hand);
    const az = lerp(azHand(ts), -2.2 + azDrift(ts), 1 - hand), sh = (x, y) => { const q = inv(x, y); return lerp(sheen(q[0], q[1]), 1.1, hand) * (1 + rk.f(x, y)); };
    inlay(out, lc, relief(lc, { sheen: sh, az, glintLo: lerp(0.45, HAND.glintLo, hand), glintHi: lerp(1.3, HAND.glintHi, hand) + 0.25 * bp, specCol: [255, lerp(236, HAND.specCol[1], hand), lerp(200, HAND.specCol[2], hand)] }), { bloom: [lerp(0.26, HAND.bloom[0], hand) + 0.12 * bp, lerp(0.34, HAND.bloom[1], hand) + 0.06 * bp], az });
    sparks(out, tips.map(t => [...viewX(V, t), t[2]])); sparks(out, stips.map(t => [...viewX(V, t), t[2]]), 12, '215,228,245');
    const box = (u, v) => Math.hypot(Math.max(1290 - u, 0, u - 1690), Math.max(600 - v, 0, v - 730));
    const own = { tilt: tl, yaw: yw, roll: 0, zoom: zcam, cx: 960, cy: 540, focus: 0, range: 520, maxBlur: 10 };
    const cam = camera(oc, { ...camMix(own, handCam(ts), hw), bgColor: [9, 8, 10], coc: (u, v, d) => { const q = inv(u, v); return lerp(Math.max((1 - hand) * smooth(560, 1150, Math.hypot(q[0] - C[0], q[1] - C[1])) * smooth(30, 260, box(q[0], q[1])), Math.abs(d) / 520), Math.abs(d) / 520, hw); } });
    finish(cam, { vig: lerp(0.78, 0.8, hand), vcx: 960, vcy: 540, seed: F0 + f });
    return cam;
  };
  return { init, frame, T0, F0, FPS, DUR, frames: Math.round(DUR * FPS) };
})();
