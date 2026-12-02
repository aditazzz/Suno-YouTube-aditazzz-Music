// Her at rest, for the rework of the bridge (Adita's notes on the fourth cut, Nov 30: "Do you think she looks too stiff
// in the hammock…?" and, with a photo of a woman asleep on her side, "the line should just hold her like a really well fit
// mattress"). In the fourth cut she sat bolt upright (cradleFigure), one drawing held for twenty seconds. Here she lies
// curled on her side, facing us, asleep: her head on one arm, the other arm folded with its hand under her chin, knees
// drawn up. Grey sweater, jeans, thick socks. Redrawn twice after her marks on the look frames. Nov 30, round 1 (the hands,
// the feet, "She also look a little chubby"): thick socks, a smaller head against her body, light from above. Nov 30,
// round 2 ("I do think the hair is too big… also I don't see her hands they looks like mental cylinders"): her hair lies
// close to her head and falls from the back of it, two slim locks over the edge; her sleeve is soft wool, not a pipe; and
// her hand is a real hand (the jointed hand of the rise, wonderHand3: needs wonder), lying under her cheek.
// Built in her own units (x from the crown of her head toward her feet, y down, 0 = what she lies on); at: where the
// origin is on the page. net(): draws whatever is in front of her body and behind her hair (the near side of the hammock).
function restFigure(out, { at = [520, 700], sc = 1.5, rot = 0, L = [0.45, -0.55, 0.7], fill = 0.66, glowAmt = 0.3, net = null, hang = 1, ground = 0.5 } = {}) {
  const T = xf(at[0], at[1], sc, rot), G = pts => pts.map(p => T(p)), sh = [-L[0] * 5, -L[1] * 5];
  const blob = pts => crPath(G(pts), true, 0.5), tube = pts => polyPath(tubePts(pts.map(([x, y, r]) => { const q = T([x, y]); return [q[0], q[1], r * sc]; })));
  const l3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t)), SK0 = lifeMat('skin', 1), SK = { ramp: [l3(SK0.ramp[0], SK0.ramp[1], 0.42), l3(SK0.ramp[1], SK0.ramp[2], 0.55), SK0.ramp[2]], stipCols: SK0.stipCols }, CL = { ramp: [l3(GREYKNIT.ramp[0], GREYKNIT.ramp[1], 0.42), GREYKNIT.ramp[1], GREYKNIT.ramp[2]], stipCols: GREYKNIT.stipCols }, DN = DENIM, HR = BLONDE, WOOL = { ramp: [[78, 58, 44], [212, 188, 158], [255, 246, 228]], stipCols: ['#FFF8EA', '#B8A48A'] }, SKF = { ramp: [l3(SK0.ramp[0], SK0.ramp[1], 0.62), l3(SK0.ramp[1], SK0.ramp[2], 0.6), SK0.ramp[2]], stipCols: SK0.stipCols }; // the skin ramp is lifted: lying down she faces us flat, where the plain ramp sits at its terracotta middle
  const kk = clamp(sc / 1.5, 0.5, 1), rw = o => ({ ...o, pitch: o.pitch * kk, step: o.step * kk, rmax: o.rmax * Math.sqrt(kk) }); // the grain of the stipple follows her size: drawn small, she is not made of coarser dots
  const rowsF = rw({ pitch: 1.7, step: 1.7, amp: 20, rmax: 0.68, jit: 0.8, gamma: 1.2 }), rowsS = rw({ pitch: 2.1, step: 2.1, amp: 40, rmax: 0.9, jit: 0.7, gamma: 1.3 }), rowsC = a => rw({ ang: a + rot, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 });
  const skin = (draw, r, o = {}) => drawHuman(out, draw, { L, fill, glowAmt, b1: 0.62 * r * sc, k1: 3.3 * r * sc, b2: 4, k2: 12, rows: rowsS, ...SK, ...o });
  const cloth = (draw, r, ang, folds, o = {}) => drawHuman(out, draw, { L, fill: fill * 0.84, glowAmt: glowAmt * 0.4, b1: 0.62 * r * sc, k1: 3.3 * r * sc, b2: 5, k2: 14, rows: rowsC(ang), folds, kf: 9, bf: 5, ...CL, ...o });
  const sleeve = (draw, r, ang, folds, o = {}) => cloth(draw, r, ang, folds, { k1: 2.3 * r * sc, kf: 7, rows: rw({ ang: ang + rot, pitch: 2.9, step: 1.7, amp: 0.55 * r, ampF: 5, rmax: 1.0, jit: 0.6, gamma: 1.5 }), ...o });
  const denim = (draw, r, ang, folds, o = {}) => drawHuman(out, draw, { L, fill: fill * 0.9, glowAmt: glowAmt * 0.3, b1: 0.62 * r * sc, k1: 3.3 * r * sc, b2: 5, k2: 14, rows: rw({ ang: ang + rot, pitch: 2.5, step: 1.6, amp: 40, ampF: 7, rmax: 0.95, jit: 0.25, gamma: 1.4 }), folds, kf: 9, bf: 4, ...DN, ...o });
  const crease = (list, w, a = 0.35) => ctx => { ctx.strokeStyle = '#fff'; ctx.lineCap = 'round'; for (const st of list) strokeLine(ctx, crSample(G(st), 8), w * sc, a); };
  const fillAll = (...ps) => ctx => { for (const p of ps) ctx.fill(p); };
  // the ribbing at the end of something knitted: short lines along its length, side by side across it. a, b: the middle of the end and a point further in
  const ribs = (path, a, b, half, { step = 3.6, w = 1.1, al = 0.3 } = {}) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / d, ny = (b[0] - a[0]) / d; out.save(); out.clip(path); out.strokeStyle = `rgba(8,9,13,${al})`; out.lineCap = 'butt'; for (let k = -half; k <= half; k += step) strokeLine(out, G([[a[0] + nx * k, a[1] + ny * k], [b[0] + nx * k, b[1] + ny * k]]), w * sc, 1); out.restore(); };
  // her head lies on its side, crown to the left, chin tucked a little. F: a point of her face as if she stood upright
  // (fx toward her left, fy down, d how far it stands out toward us) to her own units
  const HC = [62, -62.5], TAUH = 0.3, HS = 0.97, ch = Math.cos(TAUH), shh = Math.sin(TAUH), F = ([fx, fy, d = 0]) => { const lx = fy * HS, ly = (-fx * 0.88 + d * 0.5) * HS; return [HC[0] + lx * ch - ly * shh, HC[1] + lx * shh + ly * ch]; }, FP = pts => G(pts.map(F));
  const headP = crPath(FP([[0, -54], [20, -51], [34, -40], [40, -22], [41, -4], [38, 13], [31, 29], [20, 43], [8, 52], [0, 54], [-8, 52], [-20, 43], [-31, 29], [-38, 13], [-41, -4], [-40, -22], [-34, -40], [-20, -51]]), true, 0.5), neckP = crPath(G([[100, -95], [113, -80], [121, -63], [123, -46], [118, -32], [100, -34], [84, -52], [82, -74], [90, -90]]), true, 0.5), CO = [[101, -95, 6], [113, -80, 7], [121.5, -63, 7.5], [124, -46, 7.5], [119, -31, 6.5]], collarP = tube(CO);
  const torsoP = blob([[112, -90], [138, -118], [168, -136], [206, -134], [244, -118], [284, -100], [322, -104], [356, -118], [366, -90], [364, -48], [352, -8], [300, 0], [240, 2], [180, -2], [132, -14], [114, -40], [107, -66]]);
  const seatP = blob([[346, -114], [378, -126], [408, -116], [424, -90], [422, -56], [406, -24], [372, -6], [340, -12], [340, -66]]);
  const nThigh = tube([[376, -76, 39], [349, -30, 34], [318, 22, 27]]), nShin = tube([[322, 24, 26], [388, 26, 26], [460, 21, 20.5], [536, 14, 14.5]]);
  const fThigh = tube([[380, -46, 37], [336, 4, 32.5], [296, 40, 25.5]]), fShin = tube([[300, 42, 24.5], [366, 50, 24.5], [438, 47, 19.5], [510, 41, 14]]);
  // her feet, in thick socks: each sock is one shape, slouched in soft rolls round her ankle, then her heel, the hollow of
  // her sole, and her toes. A: her ankle; th: how far her foot hangs from the line of her leg (asleep, her ankles are slack)
  const SOLE = [[-10, -17], [-2, -22], [10, -22], [22, -19], [36, -15.5], [48, -14], [57, -12.5], [64, -9]], INST = [[64, 8.5], [54, 11.5], [40, 13], [26, 14.5], [14, 17]], edge = (E, u) => { const e = E[0][0] < E[E.length - 1][0] ? E : [...E].reverse(); let i = 1; while (i < e.length - 1 && e[i][0] < u) i++; return lerp(e[i - 1][1], e[i][1], clamp((u - e[i - 1][0]) / (e[i][0] - e[i - 1][0]))); };
  const sock = (A, th, k = 1) => { const c = Math.cos(th), s = Math.sin(th), f = ([u, v]) => [A[0] + (u * c - v * s) * k, A[1] + (u * s + v * c) * k], l = ([dx, dy]) => [A[0] + dx * k, A[1] + dy * k];
    const pts = [...[[-34, -16], [-28, -19.5], [-21, -17], [-14, -20.5], [-7, -17.5]].map(l), ...[...SOLE, [68, -3], [68, 3], ...INST].map(f), ...[[-7, 18.5], [-14, 16.5], [-21, 19.5], [-28, 17], [-34, 18]].map(l)];
    return { f, l, pts, th, path: crPath(G(pts), true, 0.5) }; };
  const nSock = sock([540, 14], 0.66, 0.92), fSock = sock([514, 43], 0.76, 0.9);
  // what its slouch does (the rolls round her ankle, as relief), and what is knitted into it: ribs, from its top over the rolls and down her foot to her toes
  const sockRolls = (K, w, a) => crease([[[-28, -20], [-26, 0], [-28, 17]], [[-14, -21], [-12, 0], [-14, 16.5]]].map(st => st.map(K.l)), w, a);
  const sockLines = (K, a = 1) => { out.save(); out.clip(K.path); out.lineCap = 'round'; out.strokeStyle = 'rgb(92,64,44)';
    for (let v = -17; v <= 17; v += 3.1) strokeLine(out, crSample(G([[-36, v], [-28, v * 1.06], [-21, v * 0.96], [-14, v * 1.07], [-7, v * 0.97], [-1, v * 0.92]].map(K.l)), 6), 0.75 * sc, 0.2 * a); // over the rolls
    for (let j = 1; j <= 8; j++) { const w = j / 9, st = []; for (let u = 6; u <= 62; u += 7) st.push([u, lerp(edge(SOLE, u), edge(INST, Math.max(14, u)), w)]); strokeLine(out, crSample(G(st.map(K.f)), 4), 0.7 * sc, 0.17 * a); } // down her foot
    for (const dx of [-21, -7]) strokeLine(out, crSample(G([[dx, -19], [dx + 1.6, 0], [dx, 19]].map(K.l)), 8), 1.0 * sc, 0.26 * a); // the fold between two rolls
    out.restore(); };
  const wool = (K, r, fl, o) => cloth(ctx => ctx.fill(K.path), r, K.th, sockRolls(K, 6, 0.6), { ...WOOL, fill: fl, kf: 10, bf: 3, rows: rw({ ang: K.th + rot, pitch: 2.5, step: 1.6, amp: 30, ampF: 8, rmax: 0.85, jit: 0.3, gamma: 1.0 }), ...o });
  // the arm on top: it hangs from her shoulder down across her chest to its elbow, and her forearm lies along what she lies
  // on, under her head, so that her cheek rests on the back of her hand. Her other arm is under her, out of sight.
  const uArm = tube([[172, -116, 23], [197, -85, 23.5], [223, -49, 22.5], [246, -17, 21]]), fArm = tube([[246, -17, 21], [216, -15.5, 20], [186, -16, 18.4], [160, -16.8, 16.4], [142, -17.2, 14.8]]);
  const tCuff = tube([[156, -16.9, 15.6], [140, -17.3, 13.9]]); // the ribbed end of her sleeve, round her wrist
  // her hand: the jointed hand of the rise, lying on its palm and turned a little toward us, so that we see the back of it
  // from its little-finger side. W: her wrist (page); dir: where her fingers point (page)
  const mkHand = ({ W, dir, hs = 0.92, rho = 0.92, tau = 0.1, flex = [[3, 7, 5], [4, 9, 6], [6, 13, 8], [8, 17, 10]] }) => { const H0 = { K: sc / 2.15, pg: (u, v) => [u, v] }, o = { hs, rho, alpha: Math.atan2(-dir[0], -dir[1]), tau, flex, fLen: 0.88, fRad: 1.1 }, h0 = wonderHand3(H0, { anchor: [0, 0], ...o }); return wonderHand3(H0, { anchor: [W[0] - h0.wc[0], W[1] - h0.wc[1]], ...o }); };
  const HN = mkHand({ W: T([134, -17.4]), dir: [-Math.cos(rot + 0.05), -Math.sin(rot + 0.05)] }), handShapes = [HN.palm, ...HN.fingers], handAll = ctx => { for (const p of handShapes) ctx.fill(p); };
  // one soft form in her skin, a line only where one finger lies over another (the nearest finger is drawn last), a little
  // shade in the hollow between two fingers, and her nails
  const drawHand = (HN, { on = null, nail = '#D9609A', seed = 13 } = {}) => {
    const WEB = 5, lw = 0.62 * sc, INK = 'rgb(84,36,26)', area = pts => { let a = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; a += p[0] * q[1] - q[0] * p[1]; } return a; }, same = pts => polyPath(area(pts) < 0 ? pts.slice().reverse() : pts);
    const all = new Path2D(); for (const p of [crSample(HN.PALM, 8, true), ...HN.tubes]) all.addPath(same(p));
    const fore = HN.order.map(i => HN.tubes[i].slice(WEB, 2 * HN.nSide[i] + 9 - WEB));
    skin(handAll, 10, { seed, ...SKF, fill: fill * 1.2, k1: 1.3 * 10 * sc, b1: 0.5 * 10 * sc, stip: 0.8, rows: rowsF, glowAmt: glowAmt * 0.6, shadow: on && { dx: sh[0], dy: sh[1], blur: 4, alpha: 0.45, on } });
    { const [sc2, sx] = mkD(), seen = new Path2D(); seen.addPath(same(crSample(HN.PALM, 8, true))); sx.lineCap = 'round'; sx.lineJoin = 'round'; sx.strokeStyle = 'rgba(96,30,24,0.55)';
      HN.order.forEach((i, q) => { if (q) { sx.save(); sx.clip(seen); sx.filter = `blur(${1.5 * sc * S}px)`; sx.lineWidth = 5.5 * sc; sx.beginPath(); fore[q].forEach((p, e) => e ? sx.lineTo(p[0], p[1]) : sx.moveTo(p[0], p[1])); sx.stroke(); sx.restore(); } sx.save(); sx.globalCompositeOperation = 'destination-out'; sx.fillStyle = '#000'; sx.fill(HN.fingers[i]); sx.restore(); seen.addPath(same(HN.tubes[i])); });
      out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = 0.8; out.drawImage(sc2, 0, 0); out.restore(); }
    const [lc, lx] = mkD(); lx.lineJoin = 'round'; lx.lineCap = 'round';
    HN.order.forEach((i, q) => { const path = HN.fingers[i], fn = HN.fin[i], pts = fore[q], m = pts.length;
      ribbon(lx, pts.map((p, e) => [p[0], p[1], 2 * lw * smooth(0, 0.14, e / (m - 1)) * (1 - smooth(0.86, 1, e / (m - 1)))]), INK, 1);
      lx.save(); lx.globalCompositeOperation = 'destination-out'; lx.fillStyle = '#000'; lx.fill(path); lx.restore(); lx.save(); lx.clip(path);
      if (HN.surf(i, 2, 0.6, 0)[2] > 0.12) { // her nail lies on the back of the last bone, and follows it round
        const L3 = fn.len[2], t0 = 0.3, t1 = 1 + 0.42 * fn.r[3] / L3, pt = (t, ph) => { let p = HN.surf(i, 2, t, ph); for (let it = 0; it < 14 && p[2] < 0; it++) { ph *= 0.8; p = HN.surf(i, 2, t, ph); } return p; }, sq = v => Math.sign(v) * Math.pow(Math.abs(v), 0.62);
        const ring = (ta, tb, pa, pb) => { const r2 = []; for (let e = 0; e < 36; e++) { const th = e / 36 * TAU; r2.push(pt((ta + tb) / 2 + (tb - ta) / 2 * sq(Math.cos(th)), (pa + pb) / 2 + (pb - pa) / 2 * sq(Math.sin(th)))); } return r2; };
        const np = polyPath(ring(t0, t1, -0.8, 0.8)); lx.globalAlpha = 0.85; lx.fillStyle = nail; lx.fill(np); lx.globalAlpha = 0.5; lx.fillStyle = '#FFE6F0'; lx.fill(polyPath(ring(0.5, 0.85, -0.5, -0.2))); lx.globalAlpha = 1; }
      lx.restore(); });
    lx.save(); lx.globalCompositeOperation = 'destination-in'; lx.fillStyle = '#000'; lx.fill(all); lx.restore(); // nothing of it outside her hand
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = 0.7; out.drawImage(lc, 0, 0); out.restore();
  };
  const body = ctx => { for (const p of [headP, neckP, torsoP, seatP, nThigh, nShin, nSock.path, fShin, fSock.path, fThigh, uArm, fArm, ...handShapes]) ctx.fill(p); };
  if (ground) { out.save(); out.filter = `blur(${14 * S}px)`; out.globalAlpha = ground; out.fillStyle = '#000'; out.translate(-7, 12); body(out); out.restore(); } // she is lying on something: her shadow on it
  // the leg underneath, a shade darker, and its sock
  denim(fillAll(fThigh, fShin), 40, 0.1, null, { fill: fill * 0.66, glowAmt: 0, seed: 23 });
  wool(fSock, 12, fill * 1.16, { glowAmt: 0, seed: 21, shadow: { dx: sh[0], dy: sh[1], blur: 4, alpha: 0.4, on: ctx => ctx.fill(fShin) } }); sockLines(fSock, 0.85);
  // her seat and her sweater
  denim(ctx => ctx.fill(seatP), 62, -0.5, crease([[[352, -104], [386, -98], [418, -76]], [[348, -56], [380, -38], [406, -28]]], 9, 0.3), { seed: 55 });
  { out.save(); out.clip(seatP); out.lineCap = 'round'; out.strokeStyle = 'rgba(214,182,124,0.5)'; strokeLine(out, crSample(G([[350, -110], [384, -121], [410, -108], [424, -82]]), 8), 0.9 * sc, 0.45); out.restore(); } // the side seam of her jeans, over her hip
  cloth(ctx => ctx.fill(torsoP), 74, 0.05, crease([[[176, -128], [196, -90], [226, -50]], [[236, -120], [250, -84], [262, -30]], [[290, -98], [298, -60], [294, -10]], [[330, -102], [338, -62], [332, -14]], [[130, -104], [150, -80], [160, -40]]], 11, 0.32), { seed: 47, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.45, on: ctx => ctx.fill(seatP) } });
  { out.save(); out.clip(torsoP); out.strokeStyle = 'rgba(8,9,13,0.34)'; out.lineCap = 'butt'; // the ribbed hem of her sweater
    const hm = crSample([[355, -120], [367, -90], [365, -48], [353, -6]], 12); for (let i = 1; i < hm.length - 1; i += 1) { const a = hm[i - 1], b = hm[i + 1], an = Math.atan2(b[1] - a[1], b[0] - a[0]), nx = Math.sin(an), ny = -Math.cos(an), q = hm[i]; strokeLine(out, G([[q[0] - nx * 2, q[1] - ny * 2], [q[0] - nx * 15, q[1] - ny * 15]]), 1.4 * sc, 1); }
    out.restore(); }
  // her throat, and the neck of her sweater: a ribbed band where it meets her throat
  skin(ctx => ctx.fill(neckP), 18, { seed: 11, fill: fill * 0.78, glowAmt: 0, stip: 0 });
  { out.save(); out.clip(neckP); out.filter = `blur(${4 * S}px)`; out.fillStyle = 'rgba(70,22,18,0.55)'; out.translate(6 * sc, 0); out.fill(headP); out.restore(); } // her chin is tucked into the neck of her sweater: what shows of her throat is in the shadow of her jaw
  cloth(ctx => ctx.fill(collarP), 8, 1.4, null, { seed: 45, fill: fill * 0.96 });
  { out.save(); out.clip(collarP); out.strokeStyle = 'rgba(8,9,13,0.3)'; out.lineCap = 'butt'; const cm = crSample(CO.map(q => [q[0], q[1]]), 10); for (let i = 1; i < cm.length - 1; i++) { const a = cm[i - 1], b = cm[i + 1], an = Math.atan2(b[1] - a[1], b[0] - a[0]), nx = Math.sin(an), ny = -Math.cos(an), q = cm[i]; strokeLine(out, G([[q[0] - nx * 9, q[1] - ny * 9], [q[0] + nx * 9, q[1] + ny * 9]]), 1.1 * sc, 1); } out.restore(); }
  // her hand, under her cheek
  drawHand(HN, { on: fillAll(torsoP, collarP, neckP) });
  // her head
  skin(ctx => ctx.fill(headP), 52, { seed: 9, ...SKF, k1: 1.1 * 52 * sc, fill: fill * 1.12, rows: rowsF, stip: 0.8, shadow: { dx: sh[0] * 1.2, dy: sh[1] * 1.2, blur: 6, alpha: 0.45, on: ctx => { handAll(ctx); ctx.fill(neckP); } } });
  { out.save(); out.clip(headP); for (const [fx, fy, r, col, a] of [[24, 15, 21, '236,86,98', 0.27], [-24, 17, 18, '236,86,98', 0.22], [0, 16, 8, '226,90,90', 0.16]]) { const p = T(F([fx, fy, 4])), g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * sc); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g; out.fillRect(p[0] - r * sc, p[1] - r * sc, 2 * r * sc, 2 * r * sc); } out.restore(); }
  { // her face, asleep: closed lids and fine lashes, soft brows, the line of her nose, her mouth at rest
    const ink = '62,26,16', P = (pts, d) => crSample(pts.map(([fx, fy]) => T(F([fx, fy, d]))), 8), St = (pts, d, w, a) => strokeLine(out, P(pts, d), w * sc * HS * 1.15, a);
    out.save(); out.lineCap = 'round'; out.lineJoin = 'round'; out.strokeStyle = `rgba(${ink},0.75)`; out.filter = `blur(${0.35 * S}px)`;
    for (const sg of [1, -1]) {
      St([[sg * 9.5, -1.2], [sg * 13.5, 1.5], [sg * 19, 2.7], [sg * 24.5, 1.5], [sg * 28, -2]], 2, 1.25, 0.9);
      for (const [x, y, dx, dy] of [[14.5, 1.9, -0.3, 2.3], [17.5, 2.6, 0.3, 2.7], [20.5, 2.6, 1.0, 2.9], [23, 2.0, 1.7, 2.8], [25.3, 1.0, 2.4, 2.4], [27.3, -0.8, 3.0, 1.7]]) St([[sg * x, y], [sg * (x + dx * 0.6), y + dy * 0.6], [sg * (x + dx), y + dy * 0.9]], 2, 0.55, 0.72);
      St([[sg * 10, -5.5], [sg * 16, -7.3], [sg * 24, -6.3], [sg * 28.5, -4]], 2, 0.5, 0.3); // the crease of the lid
      const b = P([[sg * 7.5, -13], [sg * 14.5, -16.2], [sg * 23, -16.6], [sg * 31, -13]], 4), n = b.length; ribbon(out, b.map((p, i) => [p[0], p[1], 1.75 * sc * HS * (0.4 + 0.9 * Math.sin(Math.PI * Math.pow(i / (n - 1), 0.7)))]), 'rgba(98,62,36,0.85)', 0.78);
    }
    St([[-3.4, 6], [-4.6, 11.5], [-6, 16.5]], 12, 0.7, 0.2); St([[-6, 18.4], [-3.3, 20.3], [0, 19.6], [3.3, 20.3], [6, 18.4]], 13, 0.9, 0.45);
    { const lip = polyPath(P([[-10, 30], [-4.2, 27.2], [0, 28.4], [4.2, 27.2], [10, 30], [5.4, 35.2], [0, 36.6], [-5.4, 35.2]], 8)); out.save(); out.filter = `blur(${0.7 * S}px)`; out.fillStyle = 'rgba(206,64,88,0.55)'; out.fill(lip); out.restore(); }
    St([[-10, 30], [-4.5, 30.9], [0, 30.3], [4.5, 30.9], [10, 30]], 8, 1.15, 0.7); St([[-5, 37], [0, 38], [5, 37]], 8, 0.7, 0.26);
    out.restore(); }
  // her legs: the shin runs back from her knee, the thigh comes toward us; her sock comes up over the end of her jeans
  denim(ctx => ctx.fill(nShin), 28, 0.0, crease([[[344, 2], [350, 18], [346, 40]], [[364, 2], [370, 20], [364, 44]], [[474, 4], [480, 18], [476, 34]]], 5, 0.5), { seed: 57, shadow: { dx: sh[0], dy: sh[1], blur: 6, alpha: 0.5, on: fillAll(seatP, fShin, fSock.path, fThigh, torsoP) } });
  wool(nSock, 13, fill * 1.46, { glowAmt: glowAmt * 0.3, seed: 15, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.5, on: fillAll(nShin, fSock.path, fShin) } }); sockLines(nSock);
  denim(ctx => ctx.fill(nThigh), 42, -1.1, crease([[[396, -100], [368, -54], [334, -4]], [[410, -64], [384, -26], [350, 10]], [[336, -30], [348, -16], [364, -10]], [[298, 8], [314, -2], [334, 0]]], 5, 0.5), { seed: 53, shadow: { dx: sh[0] * 1.2, dy: sh[1] * 1.2, blur: 6, alpha: 0.5, on: fillAll(torsoP, seatP, nShin, fShin, fThigh) } });
  // the arm on top, in the soft sleeve of her sweater: down across her chest to her elbow, then along under her head to her wrist
  sleeve(ctx => ctx.fill(uArm), 26, 0.95, crease([[[184, -112], [198, -94], [216, -86]], [[206, -62], [222, -50], [240, -46]], [[222, -36], [238, -26], [258, -24]]], 8, 0.4), { seed: 49, shadow: { dx: sh[0] * 1.3, dy: sh[1] * 1.3, blur: 8, alpha: 0.4, on: fillAll(torsoP, seatP, nThigh) } });
  sleeve(ctx => ctx.fill(fArm), 22, 0.0, crease([[[228, -34], [234, -17], [228, 0]], [[208, -33], [214, -16], [209, 1]], [[176, -32], [181, -17], [176, -1]], [[164, -31], [168, -17], [164, -3]]], 6, 0.42), { seed: 51, shadow: { dx: sh[0] * 1.3, dy: sh[1] * 1.3, blur: 7, alpha: 0.4, on: fillAll(torsoP, uArm) } });
  sleeve(ctx => ctx.fill(tCuff), 15, 0.0, null, { seed: 39, fill: fill * 0.92, shadow: { dx: sh[0] * 0.6, dy: sh[1] * 0.6, blur: 3, alpha: 0.4, on: handAll } }); ribs(tCuff, [126, -17.6], [157, -16.9], 17, { step: 3.3, w: 1.1, al: 0.3 });
  if (net) net();
  // her hair, worn down, and no bigger than she is: it lies close to her head, falls from the back of it onto what she lies
  // on in loose waves, and slips over the edge in a few slim locks that hang. Along her cheek it goes behind her jaw, into
  // the neck of her sweater; what is under her head runs with the rest
  const LK = [
    [[[32, -93], [12, -98], [-8, -93], [-25, -78], [-37, -56], [-45, -30], [-49, -6], ...(hang ? [[-51, 18], [-48, 42], [-53, 64]] : [[-50, 4]])], { w0: 21, w1: 4, amp: 5, wl: 60, ph: 0.4, from: 0.16, full: 0.55, per: 7, curl: 0.25 }],
    [[[16, -80], [-3, -78], [-21, -65], [-33, -45], [-40, -22], ...(hang ? [[-42, 4], [-39, 28], [-43, 50]] : [[-41, -6]])], { w0: 22, w1: 4, amp: 5, wl: 58, ph: 1.6, from: 0.12, full: 0.5, per: 7, curl: 0.25 }],
    [[[14, -58], [0, -52], [-13, -38], [-23, -18], ...(hang ? [[-27, 4], [-25, 26], [-28, 40]] : [[-26, -6]])], { w0: 21, w1: 3.5, amp: 5, wl: 54, ph: 2.9, from: 0.12, full: 0.5, per: 6, curl: 0.25 }],
    [[[43, -29], [29, -25], [14, -27], [1, -28], [-9, -21], [-16, -8], ...(hang ? [[-19, 8], [-17, 23], [-19, 33]] : [[-18, -3]])], { w0: 14, w1: 3, amp: 2.5, wl: 48, ph: 5.2, from: 0.2, full: 0.6, per: 5, curl: 0.25 }],
  ];
  const capP = crPath(FP([[-43, -10], [-43, -26], [-37, -44], [-22, -56], [0, -60], [22, -57], [38, -46], [47, -26], [49.5, -6], [47, 10], [42, 20], [37.5, 24], [35.5, 14], [33, -6], [26, -22], [14, -31], [0, -34], [-14, -32], [-27, -24], [-36, -12], [-40, -4]]), true, 0.5);
  const locks = LK.map(([g, lo]) => lockPts(g, lo).map(([x, y, w]) => { const q = T([x, y]); return [q[0], q[1], w * sc]; }));
  const drawHair = ctx => { ctx.fill(capP); for (const l of locks) ribbon(ctx, l, '#fff'); };
  drawHuman(out, drawHair, { L, fill: fill * 0.92, glowAmt: 0, ...HR, rows: rw({ pitch: 2.0, step: 2.0, amp: 24, ampF: 6, rmax: 0.86, jit: 0.7, gamma: 1.2 }), seed: 31, shadow: { dx: sh[0] * 1.2, dy: sh[1] * 1.2, blur: 6, alpha: 0.26 }, b1: 15 * sc, k1: 62 * sc, b2: 6, k2: 12 });
  { const [lc, lx] = mkD(), cols = ['#FFF0C4', '#D2A050'];
    hairLines(lx, T, sc, LK, { cols, seed: 5, per: 7, curl: 0.4, skip: 0.03, w: 1.35 });
    // the hair on her head itself: from her parting it lies round her face, down either side of it
    const capL = []; for (const sg of [1, -1]) for (let j = 0; j < 6; j++) { const u = (j + 0.5) / 6, rx = lerp(31, 47, u), ry = lerp(29, 55, u), p1 = sg > 0 ? lerp(1.78, 1.98, u) : lerp(1.25, 1.5, u), g = []; for (let e = 0; e <= 6; e++) { const ph = lerp(0.06, p1, e / 6); g.push(F([sg * rx * Math.sin(ph), -4 - ry * Math.cos(ph)])); } capL.push([g, { w0: 6, w1: 5, amp: 1.1, wl: 50, per: 3, curl: 0, ph: j * 1.7 + sg }]); }
    hairLines(lx, T, sc, capL, { cols, seed: 9, skip: 0.02, w: 1.2 });
    lineLayer(out, lc, L); }
  const tips = hang ? [locks[0][locks[0].length - 1], locks[1][locks[1].length - 1]] : [];
  // where the line that holds her runs: her underside, from her hair to her feet (her own units)
  const under = [[-110, -34], [-74, -8], [-36, -3], [20, -1], [60, 0], [100, 1.5], [140, 3], [180, 5], [228, 7.5], [256, 17], [282, 58], [304, 71], [340, 78], [366, 80], [400, 78], [440, 72], [480, 66], [510, 63], [540, 70], [566, 77], [590, 72], [612, 56], [640, 40]];
  return { T, F, body, tips, under: G(under), hairMask: drawHair, sc };
}
