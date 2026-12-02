// Her in the rise, redrawn after Adita's note of Nov 30 on the fourth cut ("I don't like the praying hands here this
// should be more in wonder like my reference canvas. I need you to more closely draw this canvas"). Until now she was a
// profile everywhere. Here, for the first time, she turns toward us: her head tipped back, her eyes lifted, her lips
// parted, and the loose, bent fingers of one hand at her lips. An original drawing of her (her fair hair worn down, her
// grey sweater), in the manner of the painting she loves: ink line and watercolour on paper, the pattern growing out of
// her. Nothing of that painting is traced or copied.
// The head is laid out from points in space (X toward her left, Y up, Z toward her face, in millimetres from the middle of
// her head) and turned: yaw toward our right, pitch back, a little roll. Everything else is laid out on the page in the
// same millimetres (u to the right, v down, from the middle of her head): pg(u, v).
function wonderHead({ C = [596, 592], K = 2.6, yaw = 0.56, pitch = 0.3, roll = -0.06 } = {}) {
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll);
  const P = ([X, Y, Z]) => { const x1 = X * cy + Z * sy, z1 = -X * sy + Z * cy, y2 = Y * cp + z1 * sp, u = x1, v = -y2; return [C[0] + K * (u * cr - v * sr), C[1] + K * (u * sr + v * cr)]; };
  const pg = (u, v) => [C[0] + K * u, C[1] + K * v], PG = pts => pts.map(q => q.length > 2 ? [C[0] + K * q[0], C[1] + K * q[1], K * q[2]] : pg(q[0], q[1]));
  return { P, K, C, yaw, pitch, roll, PP: pts => pts.map(P), pg, PG };
}
const WINK = '#2A1710';
// an inked line: thin at both ends, full in the middle (pts: page points)
function inkLine(o, pts, w, a = 1, { col = WINK, per = 10, e0 = 0.3, e1 = 0.3, pw = 0.7 } = {}) {
  const s = crSample(pts, per), n = s.length; ribbon(o, s.map((q, i) => { const u = i / (n - 1), t = Math.pow(Math.sin(Math.PI * u), pw); return [q[0], q[1], w * (u < 0.5 ? lerp(e0, 1, t) : lerp(e1, 1, t))]; }), col, a);
}
// a wash: a soft-edged patch of thin colour, laid the way watercolour dries (multiply)
function wash(o, path, col, a, blur = 6) { o.save(); o.globalCompositeOperation = 'multiply'; o.filter = `blur(${blur * S}px)`; o.globalAlpha = a; o.fillStyle = col; o.fill(path); o.restore(); }
function hull2(pts) {
  const p = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), cx = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cx(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cx(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  lo.pop(); up.pop(); return lo.concat(up);
}
const cr3 = (pts, per = 8) => { const a = crSample(pts.map(p => [p[0], p[1]]), per), b = crSample(pts.map(p => [p[2], 0]), per); return a.map((q, i) => [q[0], q[1], b[i][0]]); };
// Where everything is: her face, her skull and hair, her neck and sweater, her hand (hand: how it is held, see wonderHand3).
function wonderGeo(H, { hs = 0.84, hand = {} } = {}) {
  const { P, PP, pg, PG, K } = H;
  // the outline of her face on the far side, from her hairline to her chin; her jaw on the near side; where her hair lies along her face
  const FAR = [[42, 96, 50], [54, 80, 56], [60, 60, 62], [63, 42, 64], [59, 22, 60], [63, 4, 62], [58, -16, 62], [48, -38, 64], [37, -56, 68], [26, -70, 76], [15, -80, 82], [4, -87, 86]];
  const JAW = [[4, -87, 86], [-6, -88, 83], [-17, -84.5, 75], [-29, -76, 58], [-40, -64.5, 34], [-48, -52, 12]];
  const HAIRN = [[-30, 86, 74], [-50, 70, 60], [-62, 44, 46], [-64, 16, 40], [-62, -12, 36], [-57, -36, 26], [-48, -52, 12]], HLINE = [[-30, 86, 74], [0, 88, 80], [30, 86, 74], [40, 96, 50]];
  const faceP = [...PP(HLINE), ...PP(FAR).slice(1), ...PP(JAW).slice(1), ...PP(HAIRN).reverse().slice(1)], face = crPath(faceP, true, 0.5);
  // her skull with her hair on it: the outline of an egg
  const sk = []; for (let i = 0; i <= 24; i++) for (let j = 0; j < 48; j++) { const th = Math.PI * i / 24, ph = TAU * j / 48; sk.push(P([82 * Math.sin(th) * Math.cos(ph), 44 + 106 * Math.cos(th), -8 + 106 * Math.sin(th) * Math.sin(ph)])); }
  const capP = hull2(sk), cap = polyPath(capP);
  // her neck, the collar of her sweater and her shoulders
  const NN = PG([[-50, 30], [-50, 70], [-52, 110], [-60, 136], [-70, 148]]), NF = PG([[52, 55], [44, 66], [35, 80], [30, 96], [30, 114], [36, 134], [47, 147]]), CO = PG([[-70, 148], [-44, 158], [-10, 164], [23, 159], [47, 147]]); // the near edge of her neck lies under her hair (it is never shown: see L5.wonder); the far edge leaves her chin and runs back under her jaw before it goes down
  const cS = crSample(CO, 12), nfS = crSample(NF, 10), nnS = crSample(NN, 10), neck = polyPath([...nnS, ...cS.slice(1), ...nfS.slice().reverse().slice(1), pg(20, 20), pg(-30, 20)]);
  const SWp = PG([[86, 156], [142, 170], [190, 188], [224, 252], [-252, 252], [-224, 196], [-170, 172], [-110, 157]]), sweater = polyPath([...cS, ...SWp]);
  const collar = polyPath([...cS, ...cS.slice().reverse().map(q => [q[0], q[1] + 10 * K])]);
  // her hair worn down: every lock starts at her part. Back of her head first; the lock beside her face is drawn last
  const part = (th, rd = 104) => { const q = P([0, 44 + rd * Math.sin(th), -8 + rd * Math.cos(th)]); return [(q[0] - H.C[0]) / K, (q[1] - H.C[1]) / K]; }, lip = P([0, -52, 101]), lipU = [(lip[0] - H.C[0]) / K, (lip[1] - H.C[1]) / K];
  const lk = (g, o, th, rd) => { if (th !== undefined) { const q = part(th, rd), d = [q[0] - g[0][0], q[1] - g[0][1]]; g = g.map((p, i) => i === 0 ? q : i === 1 ? [p[0] + d[0] * 0.6, p[1] + d[1] * 0.6] : i === 2 ? [p[0] + d[0] * 0.25, p[1] + d[1] * 0.25] : p); } return [PG(g), { w0: 30 * K, w1: 21 * K, amp: 11 * K, wl: 100 * K, from: 0.32, full: 0.62, ...o }]; };
  const LKB = [
    lk([[-30, -128], [-62, -112], [-84, -78], [-92, -30], [-92, 30], [-88, 90], [-94, 150], [-98, 200], [-92, 252]], { ph: 0.2 }, 2.1),
    lk([[-18, -130], [-50, -116], [-74, -84], [-82, -36], [-80, 22], [-76, 82], [-82, 140], [-86, 196], [-80, 252]], { ph: 1.6 }, 1.75),
    lk([[-6, -130], [-38, -118], [-62, -88], [-70, -40], [-68, 16], [-64, 74], [-70, 130], [-74, 186], [-68, 252]], { ph: 2.9 }, 1.42),
    lk([[8, -126], [-22, -118], [-48, -92], [-58, -46], [-58, 8], [-54, 64], [-60, 118], [-64, 172], [-58, 230], [-60, 252]], { ph: 4.1, w1: 19 * K }, 1.1)];
  const LKBASE = [lk([[-12, -130], [-44, -116], [-68, -86], [-77, -38], [-75, 20], [-71, 80], [-75, 140], [-79, 196], [-75, 252]], { ph: 2.2, w0: 44 * K, w1: 62 * K, amp: 3 * K }, 1.6)]; // a broad lock under the others: no paper shows between them beside her neck
  const LKFAR = []; // no lock on the far side: nothing shows between her fingers
  const LKF = [lk([[24, -117], [0, -113], [-24, -93], [-37, -58], [-40, -14], [-39, 30], [-38, 70], [-44, 112], [-52, 156], [-46, 200], [-50, 252]], { ph: 5.3, w0: 26 * K, w1: 18 * K, amp: 9 * K, wl: 92 * K }, 0.72, 90)];
  // on the far side of her part her hair falls away from us: a few thin locks over the top of her head
  const LKTOP = []; for (const th of [0.72, 0.98, 1.24, 1.5, 1.78]) LKTOP.push([[0, 0.3, 0.6, 0.9].map(ph => P([82 * Math.sin(ph), 44 + 103 * Math.cos(ph) * Math.sin(th), -8 + 103 * Math.cos(ph) * Math.cos(th)])), { w0: 15 * K, w1: 13 * K, amp: 1, wl: 300, per: 5, curl: 0, open: 0.3, start: 0 }]);
  // her left hand, laid out in space and turned the way we see it (wonderHand3), its first finger at her lower lip
  const HN = wonderHand3(H, { anchor: [lipU[0] + 7.5, lipU[1] + 2.9], hs, ...hand }), { wc, ax, pe } = HN; // ax: along her forearm, away from her fingers
  const at = (s, c) => [wc[0] + ax[0] * s * K + pe[0] * c * K, wc[1] + ax[1] * s * K + pe[1] * c * K];
  const sleeveP = [at(12, -30), at(60, -34), at(130, -40), at(130, 40), at(60, 34), at(12, 30)], cuffP = [at(-8, -26), at(4, -28.5), at(16, -30), at(16, 30), at(4, 28.5), at(-8, 26)];
  const handFill = ctx => { ctx.fill(HN.palm); for (const f of HN.fingers) ctx.fill(f); };
  return { FAR, JAW, HAIRN, HLINE, faceP, face, capP, cap, NN, NF, CO, cS, nfS, nnS, neck, sweater, collar, LKB, LKBASE, LKFAR, LKF, LKTOP, lipU, HN, FG: HN.FG, PALM: HN.PALM, fingers: HN.fingers, palm: HN.palm, hand: handFill, sleeve: polyPath(sleeveP), cuff: crPath(cuffP, true, 0.25), cuffAt: at, wc, ax, pe };
}
// Her face, on the finished paper: thin washes and an inked line. The paper itself is her skin.
function wonderFace(o, H, G) {
  const P = H.P, PP = H.PP, K = H.K, k = K / 2.3, m = s => pts => pts.map(([x, y, z]) => [s * x, y, z]);
  const tint = (fn) => { o.save(); o.clip(G.face); o.globalCompositeOperation = 'multiply'; fn(); o.restore(); }, blob = (c3, r, col, a) => { const q = P(c3), g = o.createRadialGradient(q[0], q[1], 0, q[0], q[1], r * K); g.addColorStop(0, rgba(col, a)); g.addColorStop(0.55, rgba(col, a * 0.45)); g.addColorStop(1, rgba(col, 0)); o.fillStyle = g; o.fillRect(q[0] - r * K, q[1] - r * K, 2 * r * K, 2 * r * K); };
  // her skin: a breath of warm colour, a flush on her cheeks, cool shadow where her face turns away and under her brow, nose and lip
  tint(() => { o.fillStyle = 'rgba(244,206,182,0.34)'; o.fill(G.face);
    blob([-38, -17, 80], 25, '#E8607A', 0.27); blob([42, -16, 72], 18, '#E8607A', 0.23); blob([0, -12, 118], 11, '#E8607A', 0.14);
    blob([-60, 20, 40], 34, '#7C6C9A', 0.3); blob([-52, -50, 30], 30, '#7C6C9A', 0.3); blob([-34, 80, 70], 26, '#7C6C9A', 0.16);
    blob([-13, 26, 84], 9, '#8A6A8E', 0.3); blob([13, 26, 84], 8, '#8A6A8E', 0.22); blob([-14, -6, 100], 12, '#8A6A8E', 0.2); blob([0, -27, 103], 9, '#8A6A8E', 0.3); blob([0, -63, 92], 9, '#8A6A8E', 0.26);
    // colour painted round her eyes, the way watercolour is dropped in wet
    o.save(); o.filter = `blur(${2.4 * S}px)`; o.fillStyle = 'rgba(112,84,116,0.3)'; o.fill(polyPath(PP([[-6, -14.5, 113.5], [2, -12.5, 116], [9, -14.5, 111.5], [15, -21, 98.5], [0, -25, 103.5], [-16, -22.5, 97]]))); o.restore();
    blob([-36, 31, 80], 15, '#14B8C4', 0.34); blob([-50, 22, 64], 11, '#7A3FD0', 0.22); blob([34, 31, 80], 12, '#F28A1E', 0.36); blob([46, 23, 68], 9, '#F4C92E', 0.3); blob([-28, 8, 80], 9, '#E0218A', 0.12); });
  o.save(); o.lineCap = 'round'; o.lineJoin = 'round';
  inkLine(o, PP(G.FAR), 2.7 * k, 0.9, { e0: 0.2, e1: 0.6 }); inkLine(o, PP(G.JAW), 2.9 * k, 0.9, { e0: 0.6, e1: 0.2 });
  for (const s of [-1, 1]) { const M = m(s), far = s > 0;
    const up = PP(M([[14, 15.5, 78], [19.5, 22.2, 81], [29, 25.8, 82], [38.5, 24.4, 79], [47, 19.6, 69]])), lo = PP(M([[14, 15.5, 78], [21.5, 12.6, 79], [31, 11.6, 79.5], [40.5, 13.6, 76], [47, 19.6, 69]]));
    const upS = crSample(up, 10), loS = crSample(lo, 10), eye = polyPath([...upS, ...loS.slice().reverse()]);
    o.save(); o.fillStyle = '#FCF8EF'; o.fill(eye); o.clip(eye); const ic = P([s * 31 + 2.6, 20.6, 82]), ir = 6.6 * K, ex = far ? 0.82 : 0.95;
    o.fillStyle = '#58808E'; o.beginPath(); o.ellipse(ic[0], ic[1], ir * ex, ir, H.roll, 0, TAU); o.fill();
    { const g = o.createRadialGradient(ic[0], ic[1], ir * 0.2, ic[0], ic[1], ir); g.addColorStop(0, 'rgba(186,220,224,0.8)'); g.addColorStop(0.7, 'rgba(70,112,130,0.2)'); g.addColorStop(1, 'rgba(18,30,40,0.8)'); o.fillStyle = g; o.beginPath(); o.ellipse(ic[0], ic[1], ir * ex, ir, H.roll, 0, TAU); o.fill(); }
    o.fillStyle = '#0C0808'; o.beginPath(); o.ellipse(ic[0], ic[1], ir * 0.4 * (far ? 0.86 : 1), ir * 0.42, H.roll, 0, TAU); o.fill();
    o.fillStyle = 'rgba(60,30,24,0.3)'; o.filter = `blur(${1.8 * S}px)`; o.fill(polyPath([...upS, ...upS.map(q => [q[0], q[1] + 4.2 * K]).reverse()])); o.filter = 'none'; // the shadow of her upper lid
    o.fillStyle = '#FFFDF6'; o.beginPath(); o.arc(ic[0] - ir * 0.3, ic[1] - ir * 0.3, ir * 0.18, 0, TAU); o.fill(); o.restore();
    inkLine(o, up, 3.5 * k, 1, { e0: 0.45, e1: 0.8, pw: 0.5 }); inkLine(o, lo, 1.0 * k, 0.5);
    inkLine(o, PP(M([[13.5, 19, 80], [21.5, 26.6, 83], [31, 29.6, 84], [41.5, 27.8, 80], [49.5, 22, 69]])), 1.2 * k, 0.5); // the fold of her lid
    for (let i = 0; i < 6; i++) { const u = 0.46 + 0.52 * i / 5, q = upS[Math.round(u * (upS.length - 1))], out = s * (0.3 + 0.9 * u), L = (2.0 + 2.3 * Math.sin(Math.PI * Math.pow(u, 1.4))) * K; inkLine(o, [q, [q[0] + out * L * 0.4, q[1] - L * 0.62], [q[0] + out * L * 1.0, q[1] - L * 0.86]], 1.35 * k, 0.85, { e0: 1, e1: 0.12 }); }
    { const b = crSample(PP(M([[9, 35.5, 89], [19, 42, 89.5], [31, 45.2, 86.5], [43, 43.4, 79.5], [54.5, 37.4, 68.5]])), 10), n = b.length; ribbon(o, b.map((q, i) => { const u = i / (n - 1); return [q[0], q[1], (far ? 4.6 : 5.4) * k * smooth(0, 0.14, u) * (1 - 0.82 * Math.pow(u, 1.6))]; }), '#70502E', 0.8); }
    // the wing of her nose and her nostril, seen from below
    if (!far) inkLine(o, PP(M([[12.6, -24, 100], [17.2, -20.4, 96.5], [17, -14.6, 96.6], [13.6, -10.6, 99]])), 1.5 * k, 0.5, { e0: 0.5, e1: 0.12 });
    o.save(); o.fillStyle = `rgba(52,24,26,${far ? 0.4 : 0.58})`; o.filter = `blur(${0.8 * S}px)`; o.fill(crPath(PP(M([[4.2, -22.2, 106.4], [7.4, -20.4, 106], [11.2, -21.2, 103], [11.4, -23, 101.4], [7.6, -24, 103.4]])), true, 0.5)); o.restore();
  }
  // the far side of her nose: down from under her eye, round the tip, down the far wing and under it
  inkLine(o, PP([[7.8, -1, 107.5], [7, -6, 113.5], [8, -10.5, 115], [9.5, -14.5, 111], [13, -17.5, 104], [15.5, -21, 98.5], [11.5, -24.2, 100.5]]), 1.7 * k, 0.62, { e0: 0.1, e1: 0.5, pw: 0.6 });
  inkLine(o, PP([[-7.5, -17, 110.5], [-4.5, -13, 115], [0.5, -11.2, 117]]), 1.1 * k, 0.26, { e0: 0.2, e1: 0.1 }); // the roundness of its tip
  { // her mouth: lips parted
    const UT = [[-23, -45.5, 89], [-14, -41, 98], [-5.5, -37.2, 104], [0, -38.4, 104.5], [5.5, -37.2, 104], [14, -41, 98], [23, -45.5, 89]], UB = [[-23, -45.5, 89], [-11, -44.9, 99], [0, -44.6, 102.5], [11, -44.9, 99], [23, -45.5, 89]];
    const LT = [[-23, -45.5, 89], [-11, -47.4, 98.5], [0, -48.2, 101.5], [11, -47.4, 98.5], [23, -45.5, 89]], LB = [[-23, -45.5, 89], [-13, -53.6, 96], [0, -57, 100], [13, -53.6, 96], [23, -45.5, 89]];
    const S2 = pts => crSample(PP(pts), 10), upper = polyPath([...S2(UT), ...S2(UB).reverse()]), lower = polyPath([...S2(LT), ...S2(LB).reverse()]), gap = polyPath([...S2(UB), ...S2(LT).reverse()]);
    o.save(); o.fillStyle = '#34121A'; o.fill(gap); o.globalAlpha = 0.9; o.fillStyle = '#BC4C66'; o.fill(upper); o.fillStyle = '#D0607A'; o.fill(lower);
    o.clip(lower); o.globalAlpha = 1; { const q = P([-4, -51.5, 101.5]), g = o.createRadialGradient(q[0], q[1], 0, q[0], q[1], 7 * K); g.addColorStop(0, 'rgba(255,214,214,0.6)'); g.addColorStop(1, 'rgba(255,214,214,0)'); o.fillStyle = g; o.fillRect(q[0] - 8 * K, q[1] - 8 * K, 16 * K, 16 * K); } o.restore();
    inkLine(o, PP(UT), 1.5 * k, 0.7); inkLine(o, PP(UB), 1.7 * k, 0.9); inkLine(o, PP(LT), 1.1 * k, 0.5); inkLine(o, PP(LB), 1.4 * k, 0.55);
    inkLine(o, PP([[-9, -63, 94], [0, -64.5, 93], [9, -63, 94]]), 1.2 * k, 0.3);
  }
  o.restore();
}
// Her left hand, laid out in space so that it holds together as a hand: four knuckles, three bones to a finger, every
// joint bent toward her palm and nowhere else, then turned the way we see it. We see it from its little-finger side with
// the back of it toward us (rho: how far it is turned from flat), its fingers pointing up to her lips (alpha) and a
// little away from us (tau). Millimetres: along her fingers, toward her little finger, out of the back of her hand.
// flex: for each finger (first to little), how far each of its three joints is bent, in degrees.
function wonderHand3(H, { anchor, hs = 0.84, rho = 1.15, alpha = 0.4, tau = 0.3, flex = [[6, 16, 12], [12, 30, 16], [20, 48, 26], [28, 62, 30]], fLen = 1, fRad = 1 } = {}) { // fLen, fRad: her fingers a little shorter or fuller
  const K = H.K, sc = K * hs, D = Math.PI / 180, cR = Math.cos(rho), sR = Math.sin(rho), cT = Math.cos(tau), sT = Math.sin(tau), cA = Math.cos(alpha), sA = Math.sin(alpha);
  const rot = ([x, y, z]) => [x * cA + y * sA, -x * sA + y * cA, z], fS = rot([0, -cT, -sT]), wS = rot([-cR, -sR * sT, sR * cT]), nS = rot([sR, -cR * sT, cR * cT]);
  const V = ([a, b, c]) => [a * fS[0] + b * wS[0] + c * nS[0], a * fS[1] + b * wS[1] + c * nS[1], a * fS[2] + b * wS[2] + c * nS[2]]; // to the page: right, down, toward us
  const DEF = [{ m: [92, -28, -6], len: [42, 25, 15], r: [8.0, 7.2, 6.5, 5.5], ab: -4 }, { m: [96, -9, -4], len: [46, 29, 16], r: [8.2, 7.4, 6.7, 5.7], ab: 0 }, { m: [91, 9, -5], len: [43, 27, 16], r: [7.7, 7.0, 6.3, 5.4], ab: 3 }, { m: [82, 26, -8], len: [33, 19, 14], r: [6.8, 6.1, 5.6, 4.8], ab: 8 }];
  const add = (p, d, l) => [p[0] + d[0] * l, p[1] + d[1] * l, p[2] + d[2] * l];
  const fin = DEF.map((d0_, i) => { const d = { ...d0_, len: d0_.len.map(v => v * fLen), r: d0_.r.map(v => v * fRad) }, ab = d.ab * D, d0 = [Math.cos(ab), Math.sin(ab), 0], lat = [-Math.sin(ab), Math.cos(ab), 0], J = [d.m], dir = [], nor = []; let ph = 0;
    for (let j = 0; j < 3; j++) { ph += flex[i][j] * D; const c = Math.cos(ph), sn = Math.sin(ph); dir.push([c * d0[0], c * d0[1], -sn]); nor.push([sn * d0[0], sn * d0[1], c]); J.push(add(J[j], dir[j], d.len[j])); }
    return { J, dir, nor, lat, r: d.r, len: d.len, flex: flex[i] }; });
  const tip = V(fin[0].J[3]), q0 = H.pg(anchor[0], anchor[1]), S2 = v => { const q = V(v); return [q0[0] + (q[0] - tip[0]) * sc, q0[1] + (q[1] - tip[1]) * sc, q[2]]; };
  // a point on the skin of a finger: finger i, bone j, how far along it (0 to 1), how far round it from the middle of its back (toward her little finger). [x, y, how far that skin is turned toward us]
  const surf = (i, j, t, phi) => { const f = fin[i], a = add(f.J[j], f.dir[j], f.len[j] * t), r = lerp(f.r[j], f.r[j + 1], clamp(t)), n = [0, 1, 2].map(q => Math.sin(phi) * f.lat[q] + Math.cos(phi) * f.nor[j][q]), q = S2(add(a, n, r)); return [q[0], q[1], V(n)[2]]; };
  const FG = fin.map(f => { const J = f.J.map(S2), r = f.r.map(v => v * sc), mid = (a, b, ra, rb) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (ra + rb) / 2 * 0.95]; return [[J[0][0], J[0][1], r[0]], mid(J[0], J[1], r[0], r[1]), [J[1][0], J[1][1], r[1] * 1.04], mid(J[1], J[2], r[1], r[2]), [J[2][0], J[2][1], r[2] * 1.03], [J[3][0], J[3][1], r[3]]]; });
  const order = fin.map((f, i) => [i, f.J.reduce((a, q) => a + V(q)[2], 0)]).sort((a, b) => a[1] - b[1]).map(q => q[0]); // the finger furthest from us first
  const tubes = FG.map(f => tubePts(f, 6)), nSide = FG.map(f => crSample(f, 6).length), fingers = tubes.map(t => polyPath(t));
  const PALM = hull2([[0, -24, 0], [0, 24, 0], [40, -30, 2], [40, 30, 0], [88, -35, 0], [96, -9, 3], [91, 9, 2], [80, 32, -2], [0, 17, -19], [22, 22, -27], [50, 26, -27], [70, 30, -24], [84, 31, -18], [0, -17, -19], [40, -25, -26], [85, -29, -15]].map(S2)), palm = crPath(PALM, true, 0.5);
  const w0 = S2([0, 0, -10]), fl = Math.hypot(fS[0], fS[1]), ax = [-fS[0] / fl, -fS[1] / fl], pe = [ax[1], -ax[0]];
  return { fin, FG, order, tubes, nSide, fingers, PALM, palm, surf, S2, V, wc: [w0[0], w0[1]], ax, pe, sc };
}
// Her hand in wonder, on the finished paper: the back of it toward us, her first two fingers at her lip, the others folding
// away below them. One line runs round the whole hand; between two fingers a line starts only where they part (WEB), the
// way fingers leave a hand. erase(path) gives clean paper back inside a path.
function wonderHand(o, H, G, erase, { nail = '#E0218A' } = {}) {
  const K = H.K, k = K / 2.3, HN = G.HN, lw = 1.7 * k, dk = [-0.77, 0.64], WEB = 5, shapes = [G.palm, ...G.fingers]; // dk: the side of a form that is turned from the light
  const area = pts => { let a = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; a += p[0] * q[1] - q[0] * p[1]; } return a; }, same = pts => polyPath(area(pts) < 0 ? pts.slice().reverse() : pts);
  const all = new Path2D(); for (const p of [crSample(G.PALM, 8, true), ...HN.tubes]) all.addPath(same(p)); // every part wound the same way, so that where two overlap they do not cancel
  const put = (c, a = 1, op = 'source-over') => { o.save(); o.setTransform(1, 0, 0, 1, 0, 0); o.globalAlpha = a; o.globalCompositeOperation = op; o.drawImage(c, 0, 0); o.restore(); };
  const fore = HN.order.map(i => HN.tubes[i].slice(WEB, 2 * HN.nSide[i] + 9 - WEB)); // each finger from where it leaves her hand to its tip, the furthest finger first
  // the shadow her hand lays on her chin and throat
  o.save(); o.clip(G.face, 'nonzero'); o.translate(-5 * k, 7 * k); wash(o, all, '#6A5078', 0.3, 5); o.restore(); o.save(); o.clip(G.neck); o.translate(-5 * k, 9 * k); wash(o, all, '#6A5078', 0.3, 6); o.restore();
  const ex = new Path2D(); ex.rect(0, 0, DW, DH); ex.addPath(G.cuff); o.save(); o.clip(ex, 'evenodd'); // her cuff lies over her wrist
  // the lines
  const [lc, lx] = mkD(); lx.lineJoin = 'round'; lx.lineCap = 'round'; lx.strokeStyle = WINK; lx.fillStyle = WINK; lx.lineWidth = 2 * lw;
  for (const p of shapes) { lx.fill(p); lx.stroke(p); } lx.save(); lx.globalCompositeOperation = 'destination-out'; lx.fillStyle = '#000'; for (const p of shapes) lx.fill(p); lx.restore();
  HN.order.forEach((i, q) => { const path = G.fingers[i], fn = HN.fin[i], pts = fore[q], m = pts.length;
    ribbon(lx, pts.map((p, e) => [p[0], p[1], 2 * lw * smooth(0, 0.12, e / (m - 1)) * (1 - smooth(0.88, 1, e / (m - 1)))]), WINK, 1);
    lx.save(); lx.globalCompositeOperation = 'destination-out'; lx.fillStyle = '#000'; lx.fill(path); lx.restore(); lx.save(); lx.clip(path);
    for (const [j, t, a] of [[0, 0.93, 0.42], [1, 0.1, 0.42], [1, 0.97, 0.36]]) { const cs = []; for (let e = -5; e <= 5; e++) { const p = HN.surf(i, j, t + 0.03 * (1 - (e / 5) ** 2) * (t < 0.5 ? -1 : 1), e / 5 * 0.8); if (p[2] > 0.1) cs.push(p); } if (cs.length > 3) inkLine(lx, cs, 1.1 * k, a * clamp(1.3 - fn.flex[t > 0.5 ? j + 1 : j] / 70, 0.3, 1)); } // the creases of her joints, where the back of her finger is turned toward us
    if (HN.surf(i, 2, 0.6, 0)[2] > 0.12) { // her nail lies on the back of the last bone, and follows it round
      const L3 = fn.len[2], t0 = 0.2, t1 = 1 + 0.5 * fn.r[3] / L3, pt = (t, ph) => { let p = HN.surf(i, 2, t, ph); for (let it = 0; it < 14 && p[2] < 0; it++) { ph *= 0.8; p = HN.surf(i, 2, t, ph); } return p; }, sq = v => Math.sign(v) * Math.pow(Math.abs(v), 0.62);
      const ring = (ta, tb, pa, pb) => { const r2 = []; for (let e = 0; e < 36; e++) { const th = e / 36 * TAU; r2.push(pt((ta + tb) / 2 + (tb - ta) / 2 * sq(Math.cos(th)), (pa + pb) / 2 + (pb - pa) / 2 * sq(Math.sin(th)))); } return r2; };
      const np = polyPath(ring(t0, t1, -0.86, 0.86)), a0 = HN.surf(i, 2, t0, 0), a1 = HN.surf(i, 2, 1, 0), g = lx.createLinearGradient(a0[0], a0[1], a1[0], a1[1]); g.addColorStop(0, mix(nail, '#5A0C30', 0.22)); g.addColorStop(0.55, nail); g.addColorStop(1, mix(nail, '#FFFFFF', 0.36));
      lx.fillStyle = g; lx.fill(np); lx.globalAlpha = 0.5; lx.strokeStyle = WINK; lx.lineWidth = 0.9 * k; lx.stroke(np); lx.globalAlpha = 0.6; lx.fillStyle = '#FFF4F8'; lx.fill(polyPath(ring(0.42, 0.84, -0.56, -0.26))); }
    lx.restore(); });
  // her skin: the paper, a breath of warm colour, and the shadows
  for (const p of shapes) erase(p);
  { const [tc, tx] = mkD(); tx.fillStyle = 'rgb(244,206,182)'; for (const p of shapes) tx.fill(p); put(tc, 0.36, 'multiply'); }
  { const [sc2, sx] = mkD(), blur = v => `blur(${v * S}px)`;
    { sx.save(); sx.clip(all); const c = HN.S2([50, 4, 0]), R = 34 * HN.sc, g = sx.createLinearGradient(c[0] - dk[0] * R, c[1] - dk[1] * R, c[0] + dk[0] * R, c[1] + dk[1] * R); g.addColorStop(0, 'rgba(124,108,154,0)'); g.addColorStop(0.5, 'rgba(124,108,154,0.05)'); g.addColorStop(1, 'rgba(124,108,154,0.42)'); sx.fillStyle = g; sx.fillRect(0, 0, DW, DH); sx.restore(); }
    const seen = new Path2D();
    HN.order.forEach((i, q) => { const f = G.FG[i], fp = polyPath(fore[q]), c = crSample(f, 6).slice(WEB), n = c.length;
      if (q) { const g = sx.createLinearGradient(f[0][0], f[0][1], f[2][0], f[2][1]); g.addColorStop(0.35, 'rgba(106,80,120,0)'); g.addColorStop(0.8, 'rgba(106,80,120,0.42)'); sx.save(); sx.clip(seen); sx.filter = blur(2.6); sx.translate(-dk[0] * 3.4 * k, -dk[1] * 3.4 * k); sx.fillStyle = g; sx.fill(G.fingers[i]); sx.restore(); } // the shadow it lays on the fingers behind it
      { const g3 = sx.createLinearGradient(c[0][0], c[0][1], c[Math.min(n - 1, 7)][0], c[Math.min(n - 1, 7)][1]); g3.addColorStop(0, 'rgba(0,0,0,0)'); g3.addColorStop(1, 'rgba(0,0,0,1)'); sx.save(); sx.globalCompositeOperation = 'destination-out'; sx.fillStyle = g3; sx.fill(fp); sx.restore(); } sx.save(); sx.clip(fp);
      sx.filter = blur(2.2); ribbon(sx, c.map((p, e) => [p[0] + dk[0] * p[2] * 0.72, p[1] + dk[1] * p[2] * 0.72, p[2] * smooth(0, 0.25, e / (n - 1))]), '#8A6A8E', 0.3); sx.filter = 'none';
      const t = f[5], g2 = sx.createRadialGradient(t[0], t[1], 0, t[0], t[1], t[2] * 1.7); g2.addColorStop(0, 'rgba(232,96,122,0.26)'); g2.addColorStop(1, 'rgba(232,96,122,0)'); sx.fillStyle = g2; sx.fillRect(t[0] - 30 * k, t[1] - 30 * k, 60 * k, 60 * k); sx.restore(); seen.addPath(same(fore[q])); });
    sx.save(); sx.clip(all); for (const f of HN.fin) { const m0 = HN.S2(f.J[0]), g2 = sx.createRadialGradient(m0[0], m0[1], 0, m0[0], m0[1], 8 * K); g2.addColorStop(0, 'rgba(232,96,122,0.16)'); g2.addColorStop(1, 'rgba(232,96,122,0)'); sx.fillStyle = g2; sx.fillRect(m0[0] - 9 * K, m0[1] - 9 * K, 18 * K, 18 * K); } sx.restore(); // a flush on her knuckles
    put(sc2, 1, 'multiply'); }
  put(lc, 0.86); o.restore();
}

// the outline of a ribbon, as points: what ribbon() fills
function ribbonOutline(pts) { const n = pts.length, A = [], B = []; for (let i = 0; i < n; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)]; let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l; const hw = pts[i][2] / 2; A.push([pts[i][0] - ty * hw, pts[i][1] + tx * hw]); B.push([pts[i][0] + ty * hw, pts[i][1] - tx * hw]); } return [...A, ...B.reverse()]; }
// a cloisonne painter whose pieces grow instead of fading: where a band asks for a piece at less than full strength, the
// piece is smaller, and some are left out, so a pattern begins as a few small pieces among her hair and closes up
function growing(P, seed = 1, { s0 = 0.34, keep0 = 0.3 } = {}) { const r = rng(seed); return { ...P, cell(pts, c0, c1, axis, o = {}) { const g = o.a ?? 1; if (g >= 0.995) return P.cell(pts, c0, c1, axis, o); if (r() > lerp(keep0, 1, g)) return; const c = pts.reduce((a, q) => [a[0] + q[0] / pts.length, a[1] + q[1] / pts.length], [0, 0]), k2 = lerp(s0, 1, g); P.cell(pts.map(q => [c[0] + (q[0] - c[0]) * k2, c[1] + (q[1] - c[1]) * k2]), c0, c1, axis, { ...o, a: 1 }); } }; }
// one lock of her hair that opens from a point at her part (lockPts() of the film, with a narrow start)
const wonderLock = (g, o, n = 90) => lockPts(g, { ...o, n }).map((q, i) => [q[0], q[1], q[2] * (0.16 + 0.84 * smooth(0, o.open ?? 0.17, i / n))]);
// her hair as engraving, on the page (hairLines() of the film, for locks that open from her part)
function wonderHairLines(lx, locks, { per = 12, w = 2.8, cols = ['#E6C89A', '#C89E60'], seed = 3, curl = 0.5, skip = 0.02, spread = 0.92, thin = 0.3, mask = false, start = 0 } = {}) {
  const r = rng(seed);
  for (const [g, o] of locks) { const st = o.start ?? start; if (mask) { lx.save(); lx.globalCompositeOperation = 'destination-out'; ribbon(lx, wonderLock(g, o, 150).slice(Math.round(150 * st)), '#000', 1); lx.restore(); } // a lock hides the lines of the locks beneath it
   for (let j = 0; j < (o.per ?? per); j++) {
    const off = ((j + 0.5) / (o.per ?? per) - 0.5) * spread, l = wonderLock(g, { ...o, ph: (o.ph || 0) + (r() - 0.5) * 0.45, amp: (o.amp ?? 19) * (0.85 + 0.3 * r()) }, 150);
    const n = l.length, k0 = Math.round(n * (st + skip * (0.5 + r()))), k1 = n - 1 - Math.round(n * 0.06 * r()), pts = [];
    for (let k = k0; k <= k1; k++) { const [x, y, wd] = l[k], q = l[Math.min(n - 1, k + 1)], p0 = l[Math.max(0, k - 1)], an = Math.atan2(q[1] - p0[1], q[0] - p0[0]), u = (k - k0) / (k1 - k0); pts.push([x - Math.sin(an) * off * wd, y + Math.cos(an) * off * wd, w * (thin + (1 - thin) * Math.sin(Math.PI * Math.pow(u, 0.65)))]); }
    if (r() < (o.curl ?? curl) && pts.length > 4) { const a = pts[pts.length - 3], b = pts[pts.length - 1]; let h = Math.atan2(b[1] - a[1], b[0] - a[0]), x = b[0], y = b[1]; const sg = r() < 0.5 ? -1 : 1, rc = 12 + 14 * r(), N = 46;
      for (let i = 1; i <= N; i++) { const t = i / N; h += sg * (2.2 / rc) * (0.5 + 2.6 * t); x += Math.cos(h) * 2.2; y += Math.sin(h) * 2.2; pts.push([x, y, w * 0.55 * (1 - 0.75 * t)]); } }
    ribbon(lx, pts, mix(cols[1], cols[0], r()), 0.7 + 0.3 * r());
  } }
}
