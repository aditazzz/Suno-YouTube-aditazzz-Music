// Her in the hammock for the fourth cut. In the third cut she lay flat on her back in a pale dress, hands folded, low in
// the net, and Adita saw "a corpse in a coffin". Here she sits up in it the way you sit in a swing: leaning back a little,
// knees drawn up, a hand on her knee, eyes open, her hair worn down and spilling over the edge. Warm skin.
// Clothes (her note of Nov 29 on the look frames: "Maybe her clothes more modern jeans and grey sweater"): a grey crew-neck
// sweater and jeans, bare feet. wear: 'dress' keeps the coral dress of the first look frames.
// The head is the same profile as everywhere else (HER); the body is built in her own units and leans with her.

// a limb as one soft tapering form along a spline. pts: [[x, y, r]] in page px
function tubePts(pts, per = 10) {
  const c = crSample(pts, per), n = c.length, A = [], B = []; let a0 = 0, a1 = 0;
  for (let i = 0; i < n; i++) { const p = c[Math.max(0, i - 1)], q = c[Math.min(n - 1, i + 1)], an = Math.atan2(q[1] - p[1], q[0] - p[0]), r = c[i][2]; if (!i) a0 = an; a1 = an; A.push([c[i][0] - Math.sin(an) * r, c[i][1] + Math.cos(an) * r]); B.push([c[i][0] + Math.sin(an) * r, c[i][1] - Math.cos(an) * r]); }
  const out = [...A], e = c[n - 1], s0 = c[0];
  for (let k = 1; k < 10; k++) { const t = a1 + Math.PI / 2 - Math.PI * k / 10; out.push([e[0] + Math.cos(t) * e[2], e[1] + Math.sin(t) * e[2]]); }
  for (let i = n - 1; i >= 0; i--) out.push(B[i]);
  for (let k = 1; k < 10; k++) { const t = a0 - Math.PI / 2 - Math.PI * k / 10; out.push([s0[0] + Math.cos(t) * s0[2], s0[1] + Math.sin(t) * s0[2]]); }
  return out;
}
// hip: where her hip joint is on the page. lean: how far she leans back (radians, negative = back). net(): draws the near
// side of the hammock; it is called after her body and before her hair, which falls outside it.
function cradleFigure(out, { hip = [850, 800], sc = 0.7, lean = -0.45, tilt = 0.1, L = [0.8, -0.38, 0.5], life = 1, eye = 1, fill = 0.66, glowAmt = 0.36, net = null, wear = 'jeans' } = {}) {
  const HB = [-70, 780], c = Math.cos(lean), s = Math.sin(lean), T = xf(hip[0] - (HB[0] * c - HB[1] * s) * sc, hip[1] - (HB[0] * s + HB[1] * c) * sc, sc, lean);
  const N = [-25, 185], ct = Math.cos(tilt), st = Math.sin(tilt), TH = ([x, y]) => T([N[0] + (x - N[0]) * ct - (y - N[1]) * st, N[1] + 52 + (x - N[0]) * st + (y - N[1]) * ct]), o0 = TH([0, 0]), ha = lean + tilt, fH = bustOf(HER, o0[0], o0[1], sc, ha, 1);
  const G = ([x, y, r]) => r === undefined ? [hip[0] + x * sc, hip[1] + y * sc] : [hip[0] + x * sc, hip[1] + y * sc, r * sc], tube = pts => polyPath(tubePts(pts.map(G)));
  const lv = clamp(life * 2 - 1), SK = lifeMat('skin', life), jeans = wear === 'jeans', CL = !jeans || life <= 0.5 ? lifeMat('cloth', life) : matMix(LIFE.cloth[1], GREYKNIT, lv), DN = life <= 0.5 ? lifeMat('cloth', life) : matMix(LIFE.cloth[1], DENIM, lv), HR = life <= 0.5 ? lifeMat('hair', life) : matMix(LIFE.hair[1], BLONDE, lv), sh = [-L[0] * 5, -L[1] * 5];
  const rowsS = { pitch: 2.1, step: 2.1, amp: 40, rmax: 0.9, jit: 0.7, gamma: 1.3 }, rowsC = a => ({ ang: a, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 });
  const skin = (draw, r, o = {}) => drawHuman(out, draw, { L, fill, glowAmt, b1: 0.62 * r * sc, k1: 3.3 * r * sc, b2: 4, k2: 12, rows: rowsS, ...SK, ...o });
  const cloth = (draw, r, ang, folds, o = {}) => drawHuman(out, draw, { L, fill: fill * 0.84, glowAmt: glowAmt * 0.4, b1: 0.62 * r * sc, k1: 3.3 * r * sc, b2: 5, k2: 14, rows: rowsC(ang), folds, kf: 9, bf: 5, ...CL, ...o });
  const denim = (draw, r, ang, folds, o = {}) => drawHuman(out, draw, { L, fill: fill * 0.9, glowAmt: glowAmt * 0.3, b1: 0.62 * r * sc, k1: 3.3 * r * sc, b2: 5, k2: 14, rows: { ang, pitch: 2.5, step: 1.6, amp: 40, ampF: 7, rmax: 0.95, jit: 0.25, gamma: 1.4 }, folds, kf: 9, bf: 4, ...DN, ...o });
  const crease = (pts, w, a = 0.35) => ctx => { ctx.strokeStyle = '#fff'; ctx.lineCap = 'round'; for (const st of pts) strokeLine(ctx, crSample(st, 8), w * sc, a); };
  // the shapes
  const headP = crPath([...HER.slice(0, 18), [22, 176], [48, 212], [58, 250], [-10, 278], [-100, 250], [-112, 196], [-74, 152], [-62, 116], ...HER.slice(31)].map(TH), true, 0.5); // head, neck and the skin above her neckline
  const torsoP = crPath([[50, 232], [84, 330], [78, 420], [56, 510], [60, 610], [76, 710], [66, 810], [-30, 884], [-140, 862], [-182, 770], [-152, 650], [-138, 540], [-158, 420], [-150, 310], [-118, 224], [-72, 212], [-10, 222]].map(T), true, 0.5); // a soft high neckline: her shoulders are covered
  const skirtP = crPath([[-60, -190], [60, -215], [150, -290], [240, -385], [300, -448], [356, -452], [398, -420], [450, -392], [500, -372], [478, -318], [452, -262], [426, -130], [350, 0], [180, 88], [-40, 108], [-150, 50], [-120, -100]].map(G), true, 0.5);
  const leg = ([dx, dy]) => [tube([[430 + dx, -339 + dy, 54], [504 + dx, -309 + dy, 56], [626 + dx, -260 + dy, 40], [757 + dx, -207 + dy, 27]]), tube([[772 + dx, -188 + dy, 29], [812 + dx, -256 + dy, 24], [848 + dx, -318 + dy, 22], [876 + dx, -352 + dy, 11]])];
  const Sh = [-193, -440], E = [114, -319], Wr = [352, -446]; // she holds her knee: "the whole of me, embraced"
  const uarm = tube([[...Sh, 52], [-46, -372, 42], [...E, 36]]), farm = tube([[...E, 36], [236, -388, 30], [...Wr, 24]]), hand = tube([[346, -444, 21], [396, -432, 25], [432, -392, 16]]);
  const [nShin, nFoot] = leg([0, 0]), [fShin, fFoot] = leg([30, 18]);
  // jeans: the seat, a thigh drawn up to the knee, and the shin down to a turned hem at the ankle
  const seatP = crPath([[-150, 50], [-130, -90], [-64, -186], [50, -206], [150, -150], [226, -30], [184, 86], [-40, 108]].map(G), true, 0.5);
  const thighOf = ([dx, dy]) => tube([[30 + dx, -70 + dy, 110], [170 + dx, -200 + dy, 95], [308 + dx, -318 + dy, 76], [420 + dx, -366 + dy, 61]]), nThigh = thighOf([0, 0]), fThigh = thighOf([30, 18]);
  const hemOf = ([dx, dy]) => tube([[742 + dx, -213 + dy, 30], [760 + dx, -206 + dy, 30]]), nHem = hemOf([0, 0]), fHem = hemOf([30, 18]);
  const lower = jeans ? [seatP, nThigh, nShin] : [skirtP, nShin];
  const body = ctx => { for (const p of [headP, torsoP, ...lower, nFoot, uarm, farm]) ctx.fill(p); }, arm = ctx => { ctx.fill(uarm); ctx.fill(farm); };
  // far leg, a shade darker: it is on the other side of her
  if (jeans) { denim(ctx => { ctx.fill(fThigh); ctx.fill(fShin); ctx.fill(fHem); }, 60, -0.6, null, { fill: fill * 0.62, glowAmt: 0, seed: 23 }); skin(ctx => ctx.fill(fFoot), 24, { fill: fill * 0.72, glowAmt: 0, seed: 21, shadow: { dx: sh[0], dy: sh[1], blur: 4, alpha: 0.4, on: ctx => ctx.fill(fHem) } }); }
  else skin(ctx => { ctx.fill(fShin); ctx.fill(fFoot); }, 40, { fill: fill * 0.72, glowAmt: 0, seed: 21 });
  // head and neck
  skin(ctx => ctx.fill(headP), 72, { seed: 9 });
  if (lv > 0) { out.save(); out.clip(headP); for (const [x, y, r, col, a] of [[52, 34, 52, '236,86,98', 0.3], [98, 50, 16, '206,44,70', 0.62]]) { const p = TH([x, y]), g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * sc); g.addColorStop(0, `rgba(${col},${a * lv})`); g.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g; out.fillRect(p[0] - r * sc, p[1] - r * sc, 2 * r * sc, 2 * r * sc); } out.restore(); }
  faceMarks(out, fH, { eye, brow: 2.6, lash: 1, lv });
  // her top (the grey sweater, or the bodice of the dress), then her legs: jeans, or the skirt tented over her knees
  cloth(ctx => ctx.fill(torsoP), 84, lean + 0.12, crease([[[-116, 232], [-70, 220], [-10, 230], [48, 240]], [[-110, 350], [-40, 430], [40, 450]], [[-120, 530], [-50, 570], [40, 560]], [[-140, 700], [-40, 690], [50, 650]]].map(st => st.map(T)), 11), { seed: 47, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.5, on: ctx => ctx.fill(headP) } });
  if (jeans) {
    denim(ctx => ctx.fill(seatP), 110, -0.3, crease([[[-120, -60], [-40, -150], [60, -180]], [[-60, 60], [60, 40], [170, -30]]].map(st => st.map(G)), 10, 0.3), { seed: 55, shadow: { dx: sh[0] * 1.2, dy: sh[1] * 1.2, blur: 6, alpha: 0.5, on: ctx => ctx.fill(torsoP) } });
    denim(ctx => ctx.fill(nShin), 48, 0.38, crease([[[450, -372], [600, -306], [744, -246]], [[470, -318], [520, -292], [560, -262]], [[452, -300], [500, -276], [530, -250]]].map(st => st.map(G)), 5, 0.5), { seed: 57, shadow: { dx: sh[0], dy: sh[1], blur: 6, alpha: 0.45, on: ctx => { ctx.fill(fShin); ctx.fill(fFoot); ctx.fill(fThigh); } } });
    denim(ctx => ctx.fill(nThigh), 96, -0.7, crease([[[70, -170], [230, -322], [400, -418]], [[60, -30], [120, -70], [170, -90]], [[110, -40], [170, -84], [214, -100]], [[330, -300], [372, -312], [410, -310]]].map(st => st.map(G)), 5, 0.5), { seed: 53, shadow: { dx: sh[0] * 1.2, dy: sh[1] * 1.2, blur: 6, alpha: 0.5, on: ctx => { ctx.fill(torsoP); ctx.fill(seatP); ctx.fill(nShin); ctx.fill(fShin); ctx.fill(fThigh); } } });
    denim(ctx => ctx.fill(nHem), 30, 0.38, null, { seed: 59, fill: fill * 1.02, shadow: { dx: sh[0] * 0.6, dy: sh[1] * 0.6, blur: 3, alpha: 0.4, on: ctx => ctx.fill(nShin) } });
    skin(ctx => ctx.fill(nFoot), 24, { seed: 15, fill: fill * 1.08, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.5, on: ctx => { ctx.fill(nHem); ctx.fill(fFoot); } } });
  } else {
  skin(ctx => { ctx.fill(nShin); ctx.fill(nFoot); }, 42, { seed: 15, fill: fill * 1.08, shadow: { dx: sh[0], dy: sh[1], blur: 6, alpha: 0.45, on: ctx => { ctx.fill(fShin); ctx.fill(fFoot); } } });
  cloth(ctx => ctx.fill(skirtP), 96, -0.87, crease([[[306, -430], [336, -260], [338, -70]], [[276, -412], [236, -210], [206, 40]], [[232, -374], [134, -190], [44, 60]], [[170, -300], [44, -160], [-80, 40]], [[440, -384], [440, -300], [426, -200]]].map(st => st.map(G)), 12, 0.4), { seed: 53, shadow: { dx: sh[0] * 1.2, dy: sh[1] * 1.2, blur: 6, alpha: 0.5, on: ctx => { ctx.fill(torsoP); ctx.fill(nShin); ctx.fill(fShin); } } }); }
  // near arm in a long sleeve, reaching forward to her knee; the hand rests over it
  // (the forearm lies along the light, where a ramp sits at its dark middle: lift it, so the sleeve is one grey from shoulder to wrist)
  const l3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t)), CLA = jeans ? { ramp: [l3(CL.ramp[0], CL.ramp[1], 0.4), l3(CL.ramp[1], CL.ramp[2], 0.5), CL.ramp[2]], stipCols: CL.stipCols } : CL;
  cloth(arm, 44, -0.1, crease([[[70, -350], [112, -318], [150, -330]], [[52, -326], [110, -296], [170, -318]], [[-150, -470], [-120, -420], [-90, -410]]].map(st => st.map(G)), 9, 0.4), { seed: 49, ...CLA, shadow: { dx: sh[0] * 1.3, dy: sh[1] * 1.3, blur: 7, alpha: 0.55, on: ctx => { ctx.fill(torsoP); for (const p of lower) ctx.fill(p); } } });
  skin(ctx => ctx.fill(hand), 24, { seed: 17, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.5, on: ctx => { for (const p of lower) ctx.fill(p); ctx.fill(farm); } } });
  { out.save(); out.lineCap = 'round'; out.strokeStyle = 'rgba(52,20,12,0.5)'; for (const st of [[[398, -446], [420, -420], [436, -390]], [[388, -436], [410, -410], [426, -384]], [[378, -424], [398, -402], [414, -380]]]) strokeLine(out, crSample(st, 6).map(G), 1.5 * sc, 0.8); out.restore(); } // fingers
  { const p = T([-30, 440]), r = 240 * sc, g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], r); g.addColorStop(0, `rgba(255,176,128,${0.3 * lv})`); g.addColorStop(1, 'rgba(255,120,100,0)'); out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = g; out.fillRect(p[0] - r, p[1] - r, 2 * r, 2 * r); out.restore(); } // warmth in her chest
  if (net) net();
  // her hair, worn down: loose waves that leave her head and hang straight down, over the edge of the hammock
  const H = herHair(fH, 'long', null, { rot: ha });
  drawHuman(out, H.drawHair, { L, fill: fill * 0.92, glowAmt: 0, ...HR, rows: { pitch: 2.0, step: 2.0, amp: 34, ampF: 6, rmax: 0.86, jit: 0.7, gamma: 1.2 }, seed: 31, shadow: { dx: sh[0] * 1.4, dy: sh[1] * 1.4, blur: 7, alpha: 0.45 }, ...H.o, b1: (H.o.b1 || 58) * sc / 1.3, k1: (H.o.k1 || 300) * sc / 1.3 });
  { const [lc, lx] = mkD(), cols = [mix('#E8C89A', '#FFF0C4', lv), mix('#9A6A3E', '#D2A050', lv)]; for (const [LK, o] of H.lines) hairLines(lx, fH.T, sc, LK, { cols, seed: 5, ...o }); lineLayer(out, lc, L); }
  if (lv > 0) { const q = fH.T([-24, -168]), g = out.createRadialGradient(q[0], q[1], 20 * sc, q[0], q[1], 120 * sc); g.addColorStop(0, `rgba(30,16,8,${0.62 * lv})`); g.addColorStop(0.5, `rgba(30,16,8,${0.3 * lv})`); g.addColorStop(1, 'rgba(30,16,8,0)'); out.save(); out.clip(H.roots); out.fillStyle = g; out.fillRect(q[0] - 130 * sc, q[1] - 130 * sc, 260 * sc, 260 * sc); out.restore(); }
  return { T, TH, G, fH, body, tips: H.tips.map(q => [q[0], q[1]]) };
}
// A net between two curves: two families of threads that cross into diamonds. A, B: lists of points from ring to ring.
function netBetween(lx, A, B, { n = 84, m = 5, w = 1.3, col = WIRE, a = 0.9, u0 = 0.09, u1 = 0.91 } = {}) {
  const RA = resample(crSample(A, 14), 400), RB = resample(crSample(B, 14), 400), at = (R, u) => { const k = clamp(u) * (R.length - 1), i = Math.min(R.length - 2, k | 0), t = k - i; return [lerp(R[i][0], R[i + 1][0], t), lerp(R[i][1], R[i + 1][1], t)]; };
  const du = (u1 - u0) / n, pt = (u, v) => { const p = at(RA, u), q = at(RB, u); return [lerp(p[0], q[0], v), lerp(p[1], q[1], v)]; };
  for (const sg of [1, -1]) for (let i = (sg > 0 ? -m : 0); i <= (sg > 0 ? n : n + m); i++) { const pts = []; for (let k = 0; k <= 16; k++) { const v = k / 16, u = u0 + (i + sg * m * v) * du; if (u < u0 - 1e-6 || u > u1 + 1e-6) continue; const p = pt(u, v); pts.push([p[0], p[1], w * (0.8 + 0.2 * Math.sin(i * 1.3 + k))]); } if (pts.length > 1) ribbon(lx, pts, col, a); }
  return { at: u => [at(RA, u), at(RB, u)], pt, u0, u1 };
}
const curvePts = (C, u0, u1, w, n = 160) => { const R = resample(crSample(C, 14), 400), o = []; for (let i = 0; i <= n; i++) { const k = lerp(u0, u1, i / n) * (R.length - 1), j = Math.min(R.length - 2, k | 0), t = k - j; o.push([lerp(R[j][0], R[j + 1][0], t), lerp(R[j][1], R[j + 1][1], t), w]); } return o; };
