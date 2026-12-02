// Look frames for the rework of the bridge (Adita's notes on the fourth cut, Nov 30, 2026). Stills only: nothing of the
// film is changed by this file. Needs people, bloom, objects, cradle, phone, orchid, cut4, a_look4, rise4, rest.
//   resting   "Do you think she looks too stiff in the hammock…?": she lies curled on her side, asleep, sunk into it
//   vine      "as the hammock is fraying the vine could be flourishing over her … hammock being the manmade structure
//             that held her and the vines (and nature) holding her even better"
//   held      "This shouldn't be a rectangle like this… the line should just hold her like a really well fit mattress"
//   wonder    "I don't like the praying hands here this should be more in wonder like my reference canvas"
const L5 = {};
const fuPage = (at, sc) => ([x, y]) => [at[0] + x * sc, at[1] + y * sc];
// the line that holds her, in her own units: it follows her underside the way a mattress takes the shape of a sleeper
const HOLD = [[-80, 8], [-30, 3], [20, 1], [60, 1.5], [100, 2.5], [140, 4], [180, 6], [228, 8.5], [257, 19], [281, 57], [304, 72], [340, 79], [366, 80], [400, 78], [440, 72], [480, 67], [508, 72], [532, 88], [556, 96], [580, 90], [600, 72], [622, 48], [646, 20]];
const VINEC = ['#0FA37F', '#A6D12E', '#14B8C4', '#1E8C5A', '#0B7A54', '#3FA34D', '#0FA37F', '#7DBB2A'];
// one leaf of the vine on a short stalk: enamel green, or ink with gold veins
function vineLeaf(P, q, an, len, wid, r, { cols = VINEC, colored = 0.7, a = 1 } = {}) {
  const b = [q[0] + Math.cos(an) * 5, q[1] + Math.sin(an) * 5]; P.line([[q[0], q[1], 1.4], [b[0], b[1], 1.1]], PRIMARY, a);
  if (r() < colored) petalCell(P, b[0], b[1], an, len, wid, cols[(r() * cols.length) | 0], { wire: 1.1, light: 0.18, dark: 0.42, a }); else leafInk(P, b[0], b[1], an, len, wid, { a });
}
// a shoot of the vine: a gold stem along a guide, leaves in pairs that get smaller toward the tip, and the tip curls
function vineShoot(P, guide, { n = 7, len = 60, wid = 0.34, cols = VINEC, seed = 1, w0 = 3.6, w1 = 1.2, colored = 0.7, t0 = 0.14, curl = 1, spread = 0.95, a = 1, sides = [1, -1] } = {}) {
  const sm = crSample(guide, 18), m = sm.length, r = rng(seed); P.line(sm.map((q, i) => [q[0], q[1], lerp(w0, w1, i / (m - 1))]), PRIMARY, a);
  for (let i = 0; i < n; i++) { const u = lerp(t0, 0.96, (i + 0.5) / n), k = Math.min(m - 2, (u * (m - 1)) | 0), q = sm[k], d = Math.atan2(sm[k + 1][1] - q[1], sm[k + 1][0] - q[0]), l = len * (1 - 0.55 * u) * (0.85 + 0.3 * r());
    for (const sg of sides) vineLeaf(P, q, d + sg * (spread + 0.3 * (r() - 0.5)), l * (0.88 + 0.24 * r()), wid, r, { cols, colored, a }); }
  if (curl) { const e = sm[m - 1], d = Math.atan2(e[1] - sm[m - 3][1], e[0] - sm[m - 3][0]); tendril(P, e[0], e[1], d, 54 + 40 * r(), { curl, buds: null, seed, w: w1, a }); }
  return sm;
}
// the vine itself: the gold line, and a second strand that winds round it the way a liana is twisted
function vineLine(P, pts, { w = 6.5, tw = 2.0, amp = 4.2, wl = 120, a = 1 } = {}) {
  P.line(pts.map(q => [q[0], q[1], w]), PRIMARY, a); let d = 0; const o = [];
  for (let i = 0; i < pts.length; i++) { const p0 = pts[Math.max(0, i - 1)], p1 = pts[Math.min(pts.length - 1, i + 1)], an = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]); if (i) d += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); const s = amp * Math.sin(d / wl * TAU); o.push([pts[i][0] - Math.sin(an) * s, pts[i][1] + Math.cos(an) * s, tw]); }
  P.line(o, mix(PRIMARY, '#FFF4D6', 0.25), a * 0.9);
}
L5.hammockScene = ({ fray = 0, vine = 0 } = {}) => {
  const [oc, o] = L4.plate(), L = [0.45, -0.55, 0.7], at = [520, 650], sc = 1.5, Pg = fuPage(at, sc), PG = pts => pts.map(Pg);
  { const g = o.createRadialGradient(1180, 380, 40, 1180, 380, 1000); g.addColorStop(0, 'rgba(120,70,44,0.42)'); g.addColorStop(0.5, 'rgba(70,38,30,0.16)'); g.addColorStop(1, 'rgba(40,24,16,0)'); o.save(); o.globalCompositeOperation = 'lighter'; o.fillStyle = g; o.fillRect(0, 0, DW, DH); o.restore(); } // warm light from the upper right
  const RL = [-40, 150], RR = [1800, 240], hold = HOLD.map(Pg), U1 = 0.93;
  const NR = [RL, [113, 322], [267, 493], ...hold, [1600, 553], [1700, 397], RR];
  const FR = [RL, [150, 322], [300, 420], [520, 404], [760, 388], [1000, 390], [1200, 392], [1400, 398], [1560, 372], [1700, 306], RR];
  const nz = makeNoise(77), holes = fray ? [[1560, 470, 150], [1270, 420, 86], [330, 520, 96], [760, 392, 70], [1000, 800, 120], [1480, 640, 90], [560, 700, 60], [170, 330, 80], [1010, 420, 54], [236, 436, 84]] : [];
  const holeR = (h, th, k) => h[2] * (1 + 0.32 * nz(Math.cos(th) * 1.3 + k * 9.1, Math.sin(th) * 1.3 + k * 3.7));
  const inHole = (x, y) => { for (let k = 0; k < holes.length; k++) { const h = holes[k], d = Math.hypot(x - h[0], y - h[1]), rr = holeR(h, Math.atan2(y - h[1], x - h[0]), k); if (d < rr) return rr - d; } return 0; }; // > 0: how deep inside a tear
  { o.save(); o.fillStyle = `rgba(96,62,40,${fray ? 0.07 : 0.13})`; o.fill(polyPath([...curvePts(FR, 0, U1, 1, 120), ...curvePts(NR, 0, U1, 1, 120).reverse()])); o.restore(); } // the cloth of it, faintly
  { const [fc, fx] = mkD(), far = netBetween(fx, FR, NR, { a: 0.46, w: 1.0, n: 104, m: 11, u0: 0.1, u1: U1 }), rq = rng(19);
    const [ea, eb] = far.at(U1), cords = []; for (let j = 0; j <= 9; j++) cords.push([lerp(ea[0], eb[0], j / 9), lerp(ea[1], eb[1], j / 9)]);
    if (fray) { // the net is tearing: whole pieces of it are gone, and the threads at the edges of the tears hang loose
      fx.save(); fx.globalCompositeOperation = 'destination-out'; fx.fillStyle = '#000'; holes.forEach((h, k) => { const pts = []; for (let i = 0; i < 60; i++) { const th = i / 60 * TAU, rr = holeR(h, th, k); pts.push([h[0] + Math.cos(th) * rr, h[1] + Math.sin(th) * rr]); } fx.fill(polyPath(pts)); }); fx.restore();
      for (let i = 0; i < 2600; i++) { const u = lerp(0.1, U1, rq()), v = rq(), p = far.pt(u, v), dp = inHole(p[0], p[1]); if (!(dp > 0 && dp < 7)) continue; // a broken end: it curls as it hangs
        const len = 14 + 70 * Math.pow(rq(), 2), pts = [], sw = (rq() - 0.5) * 16, cu = (rq() - 0.5) * 1.6; for (let k = 0; k <= 14; k++) { const t = k / 14; pts.push([p[0] + sw * t * t + 5 * Math.sin(t * 5 + i) * t + cu * 10 * t * t * t, p[1] + len * t, 1.0 * (1 - 0.6 * t)]); } ribbon(fx, pts, WIRE, 0.75); }
    }
    ribbon(fx, curvePts(FR, 0, fray ? 0.62 : U1, 3), WIRE, 0.8);
    if (fray) { // the far cord has parted near her feet: one end has sprung back, the other hangs from the ring
      const a = curvePts(FR, 0.62, 0.66, 3, 12), e = a[a.length - 1]; ribbon(fx, a.map((q, i) => [q[0], q[1] + 26 * (i / 12) ** 2, 3 * (1 - 0.5 * i / 12)]), WIRE, 0.8); const hang = []; for (let k = 0; k <= 30; k++) { const t = k / 30; hang.push([lerp(cords[0][0], cords[0][0] - 46, t) + 12 * Math.sin(t * 7), cords[0][1] + 210 * t, 3 * (1 - 0.6 * t)]); } ribbon(fx, hang, WIRE, 0.8); }
    cords.forEach((p, j) => { if (fray && [1, 3, 4, 6, 8].includes(j)) { const pts = []; for (let k = 0; k <= 16; k++) { const t = k / 16, x = lerp(RR[0], p[0], t * 0.55), y = lerp(RR[1], p[1], t * 0.55) + 70 * t * t; pts.push([x + 7 * Math.sin(t * 6 + j), y, 1.8 * (1 - 0.5 * t)]); } ribbon(fx, pts, WIRE, 0.8); } else ribbon(fx, [[RR[0], RR[1], 1.8], [p[0], p[1], 1.8]], WIRE, 0.85); });
    { const rp = circlePts(RR[0], RR[1], 13, 30); rp.push(rp[0]); ribbon(fx, rp.map(p => [p[0], p[1], 4.5]), WIRE); const rope = []; for (let i = 0; i <= 60; i++) { const t = i / 60; rope.push([lerp(RR[0], 1990, t), lerp(RR[1], 150, t), 6.5 + 1.5 * Math.sin(i * 1.7)]); } ribbon(fx, rope, WIRE); }
    lineLayer(o, fc, L, { inlay: { bloom: [0.1, 0.14] } }); }
  const rim = curvePts(NR, 0, U1, 5.5, 220);
  if (vine) { // behind her: the vine has climbed both ends of the hammock and arches over her, lianas hang down toward her, and its leaves come up under her like bedding
    const P = cloisonne(), r = rng(5);
    for (const [x, y1, sd, c] of [[396, 330, 3, 1], [1084, 262, 4, -1], [1452, 150, 6, 1]]) vineShoot(P, [[x, -30], [x + 14, y1 * 0.3], [x - 10, y1 * 0.66], [x + 6, y1]], { n: Math.round(y1 / 44), len: 50, seed: sd, w0: 3.2, curl: c, t0: 0.08 });
    vineShoot(P, PG([[-64, 10], [-116, -56], [-110, -132], [-58, -176], [18, -192], [92, -184], [146, -170], [182, -150]]), { n: 13, len: 70, seed: 11, w0: 4.6, t0: 0.2 }); // its first leaves stand clear of her hair
    vineShoot(P, PG([[628, 46], [612, -44], [556, -126], [488, -176], [428, -198], [378, -204]]), { n: 11, len: 72, seed: 12, w0: 4.6, curl: -1 });
    vineShoot(P, PG([[-90, 14], [-170, -30], [-236, -110], [-250, -196]]), { n: 6, len: 60, seed: 14, w0: 3.6, curl: -1 }); vineShoot(P, PG([[660, 26], [716, -40], [744, -124], [730, -200]]), { n: 6, len: 58, seed: 15, w0: 3.6 });
    for (let i = 0; i < 38; i++) { const k = Math.round(lerp(60, 184, (i + r()) / 38)), q = rim[k], an = -Math.PI / 2 + (r() - 0.5) * 1.7, len = (40 + 32 * r()) * (k > 160 ? 0.72 : 1); if (q[0] > Pg([-76, 0])[0] && q[0] < Pg([200, 0])[0]) continue; vineLeaf(P, [q[0], q[1] - 2], an, len, 0.38, r, { colored: 0.85 }); } // none where it would show under her head, or between her hair and her hand
    P.flush(o, L, { glow: [0.14, 0.1] });
  }
  const fig = restFigure(o, { at, sc, L, net: () => {
    if (!vine) { const [nc, nx] = mkD(); ribbon(nx, rim, PRIMARY); lineLayer(o, nc, L); return; }
    // in front of her: the gold line is the vine now. It lies along her underside, and it has put a shoot over her waist and one over her feet
    const P = cloisonne(), r = rng(8); vineLine(P, rim);
    for (let i = 0; i < 34; i++) { const k = Math.round(lerp(8, 214, (i + r() * 0.8) / 34)), q = rim[k], d = Math.atan2(rim[k + 1][1] - q[1], rim[k + 1][0] - q[0]), up = k > 60 && k < 200 ? 0.25 : 0.5, sg = r() < up && !(q[0] > Pg([462, 0])[0] && q[0] < Pg([616, 0])[0]) && !(q[0] > Pg([-80, 0])[0] && q[0] < Pg([176, 0])[0]) ? -1 : 1; if (q[0] > Pg([-72, 0])[0] && q[0] < Pg([12, 0])[0]) continue; vineLeaf(P, q, d + sg * Math.PI / 2 + (r() - 0.5) * 1.0, 28 + 26 * r(), 0.36, r, { colored: 0.6 }); } // no leaf of the line lies over her hand, her cuff or her socks, and none under her hair where it hangs
    for (const [k, len, c, sd] of [[52, 80, 1, 3], [112, 70, -1, 5], [150, 90, 1, 7], [196, 76, -1, 9]]) tendril(P, rim[k][0], rim[k][1], Math.PI / 2 + 0.3 * c, len, { curl: c, buds: null, seed: sd, w: 1.6 });
    vineShoot(P, PG([[236, 9], [262, -24], [286, -74], [297, -118], [285, -152], [257, -172]]), { n: 7, len: 52, seed: 21, w0: 3.8 });
    vineShoot(P, PG([[420, 76], [444, 40], [464, -2], [496, -30], [536, -38]]), { n: 6, len: 44, seed: 22, w0: 3.4, curl: -1 });
    vineShoot(P, PG([[350, 80], [372, 48], [398, 30], [428, 26]]), { n: 3, len: 38, seed: 23, w0: 3, curl: 1 });
    P.flush(o, L, { glow: [0.14, 0.1] }); } });
  dust(o, 320, (i, r) => [r() * DW, r() * DH, 0.25 + 0.5 * r()], { seed: 6, rmax: 1.5, cols: ['#FFF2D6', '#F6C9A0', '#E8C65C', '#A9CCEA'] });
  finish(oc, { vig: 0.5, grainAmt: 6, vcx: 900, vcy: 560 }); return oc;
};
// a branch of the gold tree: it curves, thins, and forks. leafy: how far from its start it still carries leaves
function goldBranch(P, x, y, ang, len, w, depth, r, { leafy = 0, a = 0.9 } = {}) {
  const pts = [], n = Math.max(8, Math.round(len / 9)), cv = (r() - 0.5) * 1.3 / n; let h = ang, px = x, py = y;
  for (let k = 0; k <= n; k++) { pts.push([px, py, w * (1 - 0.72 * k / n)]); h += cv + 0.07 * (r() - 0.5); px += Math.cos(h) * len / n; py += Math.sin(h) * len / n; }
  P.line(pts, PRIMARY, a);
  if (leafy > 0) for (let k = 3; k < n; k += 3) { const q = pts[k], d = Math.atan2(pts[k + 1][1] - q[1], pts[k + 1][0] - q[0]); vineLeaf(P, q, d + (k % 2 ? 1 : -1) * (0.95 + 0.3 * (r() - 0.5)), (20 + 14 * r()) * leafy, 0.36, r, { colored: 0.65, a }); }
  if (depth < 3 && len > 46) for (let q = 0, nq = 2 + (r() < 0.4 ? 1 : 0); q < nq; q++) { const k = Math.round(n * (0.3 + 0.55 * (q + r()) / nq)), tg = Math.atan2(pts[Math.min(n, k + 1)][1] - pts[k - 1][1], pts[Math.min(n, k + 1)][0] - pts[k - 1][0]); goldBranch(P, pts[k][0], pts[k][1], tg + (q % 2 ? 1 : -1) * (0.45 + 0.5 * r()), len * (0.5 + 0.2 * r()), pts[k][2] * 0.75, depth + 1, r, { leafy: leafy * 0.7, a: a * 0.92 }); }
}
// after the rise, when the picture pulls back: no sheet of paper. She is still there, asleep, and the line holds her:
// it has taken her shape the way a mattress takes the shape of a sleeper, and from it the gold tree grows out into the dark.
L5.held = () => {
  const [oc, o] = L4.plate(), L = [0.45, -0.55, 0.7], at = [700, 560], sc = 0.9, Pg = fuPage(at, sc), PG = pts => pts.map(Pg), r = rng(41);
  { const g = o.createRadialGradient(900, 520, 40, 900, 520, 900); g.addColorStop(0, 'rgba(120,70,44,0.4)'); g.addColorStop(0.5, 'rgba(70,38,30,0.15)'); g.addColorStop(1, 'rgba(40,24,16,0)'); o.save(); o.globalCompositeOperation = 'lighter'; o.fillStyle = g; o.fillRect(0, 0, DW, DH); o.restore(); }
  stains(o, [[620, 420, 300, '#7A3FD0', 0.06], [960, 400, 340, '#14B8C4', 0.05], [1240, 520, 300, '#E0218A', 0.05], [800, 700, 280, '#F28A1E', 0.04]]); // what she saw is still in the air round her
  const hold = HOLD.map(Pg), LINE = [[-220, 448], [40, 474], [280, 512], [470, 548], ...hold, [1390, 566], [1560, 520], [1760, 478], [2140, 420]], line = curvePts(LINE, 0, 1, 6, 420), N = line.length;
  const iAt = x => { let i = 0; while (i < N - 1 && line[i][0] < x) i++; return i; }, i0 = iAt(hold[0][0]), i1 = iAt(hold[hold.length - 1][0]);
  { const P = cloisonne();
    // under the line, the bed it makes for her: each line a little flatter than the one above, closest together where she is heaviest
    let ys = line.map(q => q[1]); const a0 = iAt(330), a1 = iAt(1560);
    for (let k = 1; k <= 7; k++) { for (let it = 0; it < 2; it++) ys = ys.map((_, i) => { let sm = 0, n = 0; for (let j = -7; j <= 7; j++) { const q = i + j; if (q >= 0 && q < N) { sm += ys[q]; n++; } } return sm / n; });
      const b0 = Math.max(0, a0 - 10 * k), b1 = Math.min(N - 1, a1 + 10 * k), pts = []; for (let i = b0; i <= b1; i++) { const u = (i - b0) / (b1 - b0); pts.push([line[i][0], ys[i] + 8.5 * k * Math.pow(Math.sin(Math.PI * u), 0.5), 1.7 * (1 - k / 9) * Math.pow(Math.sin(Math.PI * u), 0.6)]); } P.line(pts, PRIMARY, 0.8 - 0.07 * k); }
    // the tree: shoots above the line, roots below it, bare gold further out
    for (const [x, up, len, lf] of [[90, 1, 250, 0], [250, -1, 210, 0], [380, 1, 230, 0.6], [520, -1, 150, 0], [1330, -1, 160, 0], [1430, 1, 240, 0.7], [1560, -1, 220, 0], [1690, 1, 250, 0], [1840, -1, 200, 0], [760, -1, 150, 0], [1010, -1, 170, 0], [1180, -1, 140, 0]]) { const i = iAt(x), q = line[i], d = Math.atan2(line[i + 1][1] - q[1], line[i + 1][0] - q[0]), under = x > 560 && x < 1300;
      goldBranch(P, q[0], q[1] + (under ? 62 : 0), under ? d + Math.PI / 2 + 0.7 * (r() - 0.5) : d - up * (0.75 + 0.5 * r()) * (x < 900 ? -1 : 1) + (x < 900 ? Math.PI : 0), under ? len * 0.8 : len, under ? 2.6 : 4.6, 0, r, { leafy: lf }); } // the roots under her grow down, away from her
    // behind her: the leaves that have come up under her, and the vine over her hip
    vineShoot(P, PG([[628, 46], [612, -44], [556, -126], [488, -176], [428, -198], [378, -204]]), { n: 10, len: 60 * sc / 1.2, seed: 12, w0: 3.6, curl: -1 });
    vineShoot(P, PG([[-64, 10], [-124, -50], [-158, -124], [-150, -196]]), { n: 6, len: 54 * sc / 1.2, seed: 11, w0: 3.4, curl: 1 });
    for (let i = 0; i < 34; i++) { const k = Math.round(lerp(i0 - 6, i1 + 6, (i + r()) / 34)), q = line[k], an = -Math.PI / 2 + (r() - 0.5) * 1.7, len = 26 + 24 * r(); if (q[0] > Pg([-76, 0])[0] && q[0] < Pg([262, 0])[0]) continue; vineLeaf(P, [q[0], q[1] - 2], an, len, 0.38, r, { colored: 0.85 }); } // none behind her head and arm, where it would show under her head or by her hand
    P.flush(o, L, { glow: [0.14, 0.1] }); }
  restFigure(o, { at, sc, L, net: () => { const P = cloisonne(), rr = rng(8); vineLine(P, line, { w: 6, tw: 1.8, amp: 3.6 });
    for (let i = 0; i < 26; i++) { const k = Math.round(lerp(i0 - 40, i1 + 40, (i + rr() * 0.8) / 26)), q = line[k], d = Math.atan2(line[k + 1][1] - q[1], line[k + 1][0] - q[0]), inn = k > i0 && k < i1, sg = rr() < (inn ? 0.2 : 0.5) && !(q[0] > Pg([462, 0])[0] && q[0] < Pg([616, 0])[0]) && !(q[0] > Pg([-80, 0])[0] && q[0] < Pg([176, 0])[0]) ? -1 : 1; if (q[0] > Pg([-72, 0])[0] && q[0] < Pg([12, 0])[0]) continue; vineLeaf(P, q, d + sg * Math.PI / 2 + (rr() - 0.5) * 1.0, 20 + 18 * rr(), 0.36, rr, { colored: 0.6 }); }
    vineShoot(P, PG([[236, 9], [262, -24], [286, -74], [297, -118], [285, -152], [257, -172]]), { n: 6, len: 36, seed: 21, w0: 3 });
    vineShoot(P, PG([[420, 76], [444, 40], [464, -2], [496, -30], [536, -38]]), { n: 5, len: 30, seed: 22, w0: 2.8, curl: -1 });
    P.flush(o, L, { glow: [0.14, 0.1] }); } });
  dust(o, 420, (i, r) => [r() * DW, r() * DH, 0.25 + 0.5 * r()], { seed: 6, rmax: 1.5, cols: ['#FFF2D6', '#F6C9A0', '#E8C65C', '#A9CCEA'] });
  finish(oc, { vig: 0.55, grainAmt: 6, vcx: 900, vcy: 560 }); return oc;
};
// "I don't like the praying hands here this should be more in wonder like my reference canvas. I need you to more closely
// draw this canvas": the rise, redrawn. She turns toward us, her head tipped back and her eyes lifted, the loose fingers of
// one hand at her lips; the pattern grows out of her (along her brow and temple, under her jaw, down her throat, on her
// hand), and the river still leaves her crown and pours over her. Ink and watercolour on paper, as before.
L5.wonder = () => {
  const H = wonderHead(), G = wonderGeo(H), { pg, PG, K } = H, HP = H.P, L = [-0.8, 0.38, 0.5], sh = [-L[0] * 5, -L[1] * 5], J = JEWEL, ka = 2.2, r = rng(31);
  const [oc, o] = L4.plate(), clear = path => { o.save(); o.clip(path); o.setTransform(1, 0, 0, 1, 0, 0); o.drawImage(neutralPlate(), 0, 0); o.restore(); };
  // the river leaves her head along the part, from the front of her crown to the back of it, and pours over her to the right
  const E0 = HP([10, 136, 30]), E1 = HP([-45, 116, -60]), IN = [E0, [E0[0] + 16, E0[1] - 74], [750, 110], [900, 100], [1090, 215], [1380, 400], [1660, 500], [1960, 560]], OUT = [E1, [E1[0] - 84, E1[1] - 70], [300, 130], [400, 15], [680, -56], [1100, -40], [1500, 10], [1960, 50]];
  const R = river(IN, OUT, [0, 0.045, 0.17, 0.205, 0.34, 0.375, 0.5, 0.62, 0.655, 0.79, 0.93, 1]), P = cloisonne(), starts = [0.1, 0.15, 0.12, 0.18, 2, 0.16, 0.11, 0.13, 0.17, 0.13, 0.1];
  stains(o, [[700, 150, 320, '#7A3FD0', 0.15 * ka], [1060, 200, 360, '#14B8C4', 0.12 * ka], [1400, 380, 400, '#E0218A', 0.13 * ka], [1760, 440, 380, '#F28A1E', 0.12 * ka], [1130, 560, 300, '#2A4FD0', 0.07 * ka], [240, 260, 300, '#F4C92E', 0.1 * ka], [190, 600, 260, '#F28A1E', 0.09 * ka]]);
  for (const [x, y, rad, col, sd] of [[170, 560, 150, '#F28A1E', 2], [250, 110, 120, '#F4C92E', 3], [1250, 780, 130, '#14B8C4', 4], [900, 60, 110, '#E0218A', 5], [1690, 830, 120, '#A6D12E', 6], [1290, 500, 100, '#7A3FD0', 7]]) L4.splash(o, x, y, rad, col, { a: 0.24, seed: sd });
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
    P.flush(o, L, { glow: [0.17, 0.12] });
    dust(o, 800, (i, r) => { const t = lerp(0.3, 1, r()), q = R.pt(0, t), d = Math.pow(r(), 1.8) * Math.min(460, floor(q[0]) - q[1]); return [q[0] + (r() - 0.5) * 80 - d * 0.12, q[1] + 14 + d, (1 - d / 480) * smooth(0.3, 0.5, t)]; }, { cols: ['#FFF2D6', ...J], rmax: 2.3 }); }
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
    wonderHairLines(lx, extra, { per: 1, curl: 0, skip: 0.2, w: 2.4, cols: HC, seed: 9, thin: 0.02 }); wonderHairLines(lx, G.LKBASE, { cols: HC, seed: 25, per: 22, curl: 0, w: 2.8, thin: 0.12, start: 0.1 }); wonderHairLines(lx, [...G.LKB, ...G.LKFAR, ...far], { cols: HC, seed: 5, per: 12, curl: 0.5, w: 2.8, thin: 0.12, mask: true, start: 0.05 }); lineLayer(o, lc, L); }
  { // as it falls her hair turns into the river's own pattern: scales and tiles down one lock, feathers and ink down another.
    // The pieces begin small and few among her hair and close up as they go; a lock that lies in front of them hides them.
    const band = ([g, lo], i0) => { const l = wonderLock(g, lo, 90), IN = [], OUT = []; for (let j = 0; j < 8; j++) { const i = Math.round(lerp(i0, 90, j / 7)), p0 = l[Math.max(0, i - 2)], p1 = l[Math.min(90, i + 2)], an = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]), hw = l[i][2] * 0.47; IN.push([l[i][0] + Math.sin(an) * hw, l[i][1] - Math.cos(an) * hw]); OUT.push([l[i][0] - Math.sin(an) * hw, l[i][1] + Math.cos(an) * hw]); } return river(IN, OUT, [0, 0.5, 1], { wob: 0, wave: 0 }); };
    const under = (k, draw) => { const P5 = cloisonne(); draw(growing(P5, 61 + k)); o.save(); for (const lk of G.LKB.slice(k + 1)) { const ex = new Path2D(); ex.rect(0, 0, DW, DH); ex.addPath(polyPath(ribbonOutline(wonderLock(...lk, 150)))); o.clip(ex, 'evenodd'); } P5.flush(o, L, { glow: [0.12, 0.08] }); o.restore(); };
    under(0, P5 => { const Rb = band(G.LKB[0], 36); bandFeather(P5, Rb, 0, { t0: 0.04, fade: 0.34, rows: 1, lenK: 2.4 }); bandInk(P5, Rb, 1, { t0: 0.1, rows: 2, fade: 0.34, seed: 27 }); });
    under(2, P5 => { const Ra = band(G.LKB[2], 32); bandScales(P5, Ra, 0, { t0: 0.02, rows: 2, cols: [J[5], J[7], J[6], J[0]], fade: 0.36, seed: 21 }); bandTiles(P5, Ra, 1, { t0: 0.08, rows: 2, cols: [J[1], J[2], J[8], IVORY], fade: 0.36, seed: 23, ink: 0.18 }); }); }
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
    P2.flush(o, L, { glow: [0.1, 0.08] }); }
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
  { // on the back of her hand the line has begun to draw: a fine vine, the blue of the river
    const m = G.FG[1][0], w = G.wc, at = (t, c) => [lerp(w[0], m[0], t) + G.pe[0] * c * K, lerp(w[1], m[1], t) + G.pe[1] * c * K], C1 = '#1C86A8';
    o.save(); o.clip(G.palm); inkLine(o, [at(0.06, -4), at(0.3, 5), at(0.52, -3), at(0.72, 4), at(0.86, 0)], 1.5 * k, 0.75, { col: C1 }); inkLine(o, [at(0.4, 2), at(0.52, 12), at(0.7, 16)], 1.2 * k, 0.7, { col: C1 }); inkLine(o, [at(0.2, 2), at(0.3, -9), at(0.46, -14)], 1.2 * k, 0.7, { col: C1 });
    for (const [t, c, an, len] of [[0.18, -1, -0.9, 9], [0.3, 5, 0.9, 10], [0.44, 0, -1.0, 9], [0.56, -2, 0.9, 9], [0.68, 3, -0.9, 8], [0.8, 2, 0.8, 7], [0.7, 16, 0.2, 9], [0.46, -14, -0.3, 9]]) { const q = at(t, c), d = Math.atan2(m[1] - w[1], m[0] - w[0]) + an; o.fillStyle = 'rgba(40,170,196,0.5)'; o.fill(polyPath(petalPts(q[0], q[1], d, len * K * 0.56, 0.3))); o.strokeStyle = C1; o.lineWidth = 0.9 * k; o.globalAlpha = 0.7; o.stroke(polyPath(petalPts(q[0], q[1], d, len * K * 0.56, 0.3))); o.globalAlpha = 1; }
    for (const [t, c, rr] of [[0.12, 8, 1.3], [0.36, -14, 1.5], [0.6, 12, 1.2], [0.9, -6, 1.3], [0.5, 20, 1.1]]) { const q = at(t, c); o.fillStyle = 'rgba(224,33,138,0.6)'; o.beginPath(); o.arc(q[0], q[1], rr * K * 0.6, 0, TAU); o.fill(); } o.restore(); }
  finish(oc, { vig: 0.14, vcx: 820, vcy: 560, grainAmt: 5 });
  return oc;
};
L5.resting = () => L5.hammockScene();
L5.vine = () => L5.hammockScene({ fray: 1, vine: 1 });
L5.list = ['resting', 'vine', 'held', 'wonder'];
AN.look5 = { init: async () => {}, frame: f => L5[L5.list[f]](), T0: 0, F0: 0, FPS: 24, DUR: L5.list.length / 24, frames: L5.list.length };
