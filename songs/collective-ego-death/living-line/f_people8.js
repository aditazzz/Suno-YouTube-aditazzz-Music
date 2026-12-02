// EIGHTH CUT copy of f_people.js, written by make_people8.py: do not edit by hand. Her face is redrawn (see the end of the file).
// The two people, redrawn after her notes on the third cut (Nov 29): "the woman can be more feminine and the man more
// masculine. Hair down loose curls." She keeps her profile and wears her hair down in loose curls; he is a second head,
// not her mirror: heavier brow, nose and jaw, a thick neck, broad shoulders, short hair and a short beard.
// Both get real eyes: closed lids while they are stone (eye 0), open when life has come in (eye 1).
const HER = [[62, -100], [82, -66], [87, -40], [80, -24], [94, -4], [111, 14], [103, 25], [92, 27], [95, 37], [102, 43], [94, 48], [99, 56], [89, 66], [93, 82], [82, 97], [52, 104], [26, 110],
  [14, 150], [16, 196], [34, 228], [78, 262], [104, 322], [114, 420], [116, 640], [-196, 640], [-198, 430], [-186, 330], [-158, 262], [-104, 216], [-66, 174], [-62, 116],
  [-92, 86], [-126, 48], [-142, 0], [-142, -52], [-122, -102], [-82, -136], [-30, -150], [22, -140], [52, -120]];
const HIM = [[58, -108], [80, -76], [97, -46], [86, -26], [104, -2], [128, 22], [113, 32], [100, 34], [102, 44], [106, 50], [98, 55], [103, 63], [96, 72], [105, 90], [93, 108], [58, 117], [36, 122],
  [34, 160], [44, 184], [36, 206], [44, 226], [80, 246], [128, 288], [148, 372], [152, 640], [-236, 640], [-238, 410], [-222, 320], [-190, 262], [-140, 226], [-100, 196], [-92, 130],
  [-110, 96], [-134, 56], [-148, 4], [-148, -52], [-130, -104], [-90, -140], [-34, -156], [20, -146], [48, -126]];
const HIMCLOTH = [{ ramp: [[14, 13, 15], [86, 84, 82], [208, 204, 194]], stipCols: ['#DAD6CA', '#807C76'] }, { ramp: [[12, 12, 15], [70, 72, 78], [196, 196, 190]], stipCols: ['#D8D6CC', '#70727A'] }, { ramp: [[6, 10, 20], [30, 62, 94], [118, 160, 192]], stipCols: ['#B5D2E4', '#2E5E80'] }];
// for a print (see toPrint): the plate is cut darker, so that turned over it is light paper with soft shadows
const printMat = (M, k, stipCols = M.stipCols) => k ? { ramp: M.ramp.map(c => c.map(v => v * k)), stipCols } : M, PRINTSTIP = ['#B89684', '#9C7466'], PRINTINK = 'rgba(255,238,220,0.8)';
// cut so that, turned over, the dress is coral on the paper and her hair is fair: [the side toward the light, the middle, the shadow]
const PRINTCLOTH = { ramp: [[186, 39, 20], [347, 80, 92], [429, 225, 257]], stipCols: ['#E16978', '#B8434E'] }, PRINTHAIR = { ramp: [[184, 140, 26], [281, 211, 70], [342, 263, 149]], stipCols: ['#D8B068', '#B08840'] };
// her grey sweater (Adita's note of Nov 29 on the look frames: "Maybe her clothes more modern jeans and grey sweater"): a cool heather grey,
// so that beside warm skin and fair hair it reads as wool and not as the stone she was. PRINTGREY: the same, cut for a print.
const GREYKNIT = { ramp: [[16, 17, 23], [132, 136, 147], [224, 227, 234]], stipCols: ['#E6E8EE', '#767A86'] }, PRINTGREY = { ramp: [[70, 70, 76], [128, 128, 136], [196, 196, 204]], stipCols: ['#8E8E98', '#6E6E78'] };
const DENIM = { ramp: [[6, 10, 22], [36, 62, 104], [128, 164, 206]], stipCols: ['#B4CCE6', '#30507E'] };
const matMix = (a, b, t) => ({ ramp: a.ramp.map((c, i) => c.map((v, j) => lerp(v, b.ramp[i][j], t))), stipCols: [mix(a.stipCols[0], b.stipCols[0], t), mix(a.stipCols[1], b.stipCols[1], t)] });
const mat3 = (M, life) => life === 0.5 ? M[1] : life < 0.5 ? matMix(M[0], M[1], life * 2) : matMix(M[1], M[2], life * 2 - 1);
function bustOf(PTS, ox, oy, sc, rot = 0, mir = 1) {
  const c = Math.cos(rot), s = Math.sin(rot), T = ([x, y]) => { x *= mir; return [ox + (x * c - y * s) * sc, oy + (x * s + y * c) * sc]; };
  const sil = crPath(PTS.map(T), true, 0.5), f = ctx => ctx.fill(sil); f.T = T; f.sil = sil; f.sc = sc; f.rot = rot; f.mir = mir; return f;
}
// one lock of hair: a guide curve with a wave that grows toward the end. Returns [[x, y, w]] in the bust's own coordinates.
function lockPts(guide, { w0 = 40, w1 = 22, amp = 19, wl = 150, ph = 0, n = 90, from = 0.16, full = 0.75 } = {}) {
  const g = crSample(guide, 24), len = [0]; for (let i = 1; i < g.length; i++) len.push(len[i - 1] + Math.hypot(g[i][0] - g[i - 1][0], g[i][1] - g[i - 1][1]));
  const Ltot = len[len.length - 1], at = d => { let i = 1; while (i < len.length - 1 && len[i] < d) i++; const t = (d - len[i - 1]) / Math.max(1e-6, len[i] - len[i - 1]); return [lerp(g[i - 1][0], g[i][0], t), lerp(g[i - 1][1], g[i][1], t), Math.atan2(g[i][1] - g[i - 1][1], g[i][0] - g[i - 1][0])]; };
  const out = []; for (let k = 0; k <= n; k++) { const u = k / n, [x, y, a] = at(u * Ltot), A = amp * smooth(from, full, u), o = A * Math.sin(u * Ltot / wl * TAU + ph), tip = smooth(1, 0.9, u); out.push([x - Math.sin(a) * o, y + Math.cos(a) * o, lerp(w0, w1, u) * (0.35 + 0.65 * tip)]); }
  return out;
}
// Hair as engraving: fine gold lines that run along the locks, some ending in a small curl. Drawn into a line layer (lx).
function hairLines(lx, T, sc, locks, { per = 8, w = 2.1, cols = ['#FFF0C4', '#D2A050'], seed = 3, curl = 0.5, skip = 0.1, spread = 0.92 } = {}) {
  const r = rng(seed);
  for (const [g, o] of locks) for (let j = 0; j < (o.per ?? per); j++) {
    const off = ((j + 0.5) / (o.per ?? per) - 0.5) * spread, l = lockPts(g, { ...o, n: 150, ph: (o.ph || 0) + (r() - 0.5) * 0.45, amp: (o.amp ?? 19) * (0.85 + 0.3 * r()) });
    const n = l.length, k0 = Math.round(n * skip * (0.5 + r())), k1 = n - 1 - Math.round(n * 0.06 * r()), pts = [];
    for (let k = k0; k <= k1; k++) { const [x, y, wd] = l[k], q = l[Math.min(n - 1, k + 1)], p0 = l[Math.max(0, k - 1)], an = Math.atan2(q[1] - p0[1], q[0] - p0[0]), u = (k - k0) / (k1 - k0), p = T([x - Math.sin(an) * off * wd, y + Math.cos(an) * off * wd]); pts.push([p[0], p[1], w * sc * (0.3 + 0.7 * Math.sin(Math.PI * Math.pow(u, 0.65)))]); }
    if (r() < (o.curl ?? curl) && pts.length > 4) { // the end of the line turns in on itself
      const a = pts[pts.length - 3], b = pts[pts.length - 1]; let h = Math.atan2(b[1] - a[1], b[0] - a[0]), x = b[0], y = b[1]; const sg = r() < 0.5 ? -1 : 1, rc = (7 + 9 * r()) * sc, N = 46;
      for (let i = 1; i <= N; i++) { const t = i / N; h += sg * (2.2 / rc) * (0.5 + 2.6 * t) * 1.0; x += Math.cos(h) * 2.2; y += Math.sin(h) * 2.2; pts.push([x, y, w * sc * 0.55 * (1 - 0.75 * t)]); } }
    ribbon(lx, pts, mix(cols[1], cols[0], r()), 0.7 + 0.3 * r());
  }
}
const lineLayer = (out, lc, L, o = {}) => { const az = Math.atan2(L[1], L[0]); inlay(out, lc, relief(lc, { az, glintLo: 0.5, glintHi: 1.45, ...o.relief }), { bloom: [0.16, 0.22], shadow: 0.6, az, ...o.inlay }); };
// Her long hair, worn down. Each lock: a guide in her own coordinates with her head upright, the index of the point where
// it leaves her head (from there on it hangs straight down, however she holds her head), and its options.
// Back of the head first; the lock that falls beside her face is drawn last, on top.
const DOWNLOCKS = [
  [[[-112, -96], [-150, -52], [-168, 4], [-172, 66], [-166, 132], [-172, 200], [-184, 266], [-186, 332], [-172, 396], [-172, 456]], 3, { w0: 52, w1: 30, ph: 0.2, amp: 27, wl: 136, from: 0.14, full: 0.5 }],
  [[[-88, -118], [-124, -80], [-142, -22], [-144, 40], [-138, 104], [-134, 168], [-148, 232], [-152, 296], [-138, 358], [-136, 420], [-146, 468]], 3, { w0: 52, w1: 30, ph: 1.5, amp: 27, wl: 144, from: 0.14, full: 0.5 }],
  [[[-60, -130], [-88, -92], [-102, -36], [-104, 24], [-98, 86], [-92, 148], [-104, 210], [-112, 272], [-98, 334], [-92, 396], [-102, 448]], 3, { w0: 52, w1: 30, ph: 2.6, amp: 27, wl: 132, from: 0.14, full: 0.5 }],
  [[[-76, -124], [-110, -84], [-124, -28], [-124, 30], [-118, 90], [-112, 150], [-122, 208], [-128, 262], [-116, 310]], 3, { w0: 40, w1: 22, ph: 5.6, amp: 24, wl: 118, from: 0.16, full: 0.5 }],
  [[[-30, -136], [-48, -98], [-62, -42], [-64, 16], [-58, 76], [-50, 136], [-60, 198], [-72, 260], [-58, 322], [-50, 384], [-62, 436]], 3, { w0: 50, w1: 28, ph: 3.7, amp: 26, wl: 140, from: 0.14, full: 0.5 }],
  [[[0, -134], [-6, -98], [-18, -46], [-24, 8], [-20, 64], [-8, 118], [-14, 176], [-30, 236], [-18, 296], [-4, 356], [-16, 412]], 3, { w0: 46, w1: 26, ph: 4.8, amp: 24, wl: 134, from: 0.16, full: 0.5 }],
  [[[-14, -134], [-26, -96], [-40, -44], [-44, 10], [-38, 66], [-28, 120], [-36, 172], [-44, 220], [-34, 268]], 3, { w0: 38, w1: 20, ph: 1.0, amp: 22, wl: 114, from: 0.18, full: 0.5 }],
  [[[34, -118], [40, -96], [28, -60], [10, -24], [2, 26], [10, 76], [24, 126], [22, 184], [8, 242], [18, 302], [34, 358], [26, 408]], 3, { w0: 38, w1: 22, ph: 5.9, amp: 17, wl: 126, from: 0.3, full: 0.6 }],
];
// the hair underneath, at the back: it closes the gaps that open between the back locks when their waves swing apart
const UNDERLOCK = [[[-110, -80], [-142, -24], [-152, 50], [-148, 130], [-152, 210], [-148, 290], [-152, 370], [-150, 430]], 2, { w0: 84, w1: 60, ph: 0.9, amp: 9, wl: 150, from: 0.2, full: 0.6 }];
const hangLock = (g, piv, rot) => { if (!rot) return g; const c = Math.cos(-rot), s = Math.sin(-rot), p = g[piv]; return g.map((q, i) => i <= piv ? q : [p[0] + (q[0] - p[0]) * c - (q[1] - p[1]) * s, p[1] + (q[0] - p[0]) * s + (q[1] - p[1]) * c]); };
// Her hair changes through the film, as it has in her life: a pixie cut swept up, an asymmetrical bob, long loose waves.
// Each style is a soft dark mass in low relief, with the hair itself engraved over it in fine lines.
function herHair(f, style, flow = null, o = {}) {
  const T = f.T, sc = f.sc, box = 900, TL = pts => pts.map(T);
  if (style === 'long') { // worn down, as in her photos: a soft part on top, loose waves round her face, over her ear and onto her shoulders
    const LK = flow || (o.pick ? o.pick.map(i => (o.old8 ? DOWNLOCKS : DL8)[i]) : [UNDERLOCK, ...(o.old8 ? DOWNLOCKS : DL8)]).map(([g, piv, lo]) => [hangLock(g, piv, o.rot ?? f.rot), lo]), nU = flow || o.pick ? 0 : 1;
    const HL = crSample([[70, -108], [54, -94], [42, -76], [34, -54], [28, -30], [20, -6], [10, 18], [2, 48], [-2, 80], [-4, 116]], 10);
    const cap = polyPath(TL([...HL, [-box, 116], [-box, -box], [box, -box], [box, -110]]));
    const crown = crPath(TL([...(o.old8 ? [[65, -104], [59, -128], [32, -151]] : CROWN8), [-4, -161], [-38, -163], [-72, -157], [-106, -141], [-136, -113], [-156, -70], [-164, -14], [-152, 40], [-100, 30], [-30, -20], [30, -70]]), true, 0.5); // a little lift over the part: it is not combed flat
    const locks = LK.map(([g, lo]) => lockPts(g, lo).map(([x, y, w]) => { const q = T([x, y]); return [q[0], q[1], w * sc]; }));
    const LL = flow ? LK : LK.map(([g, lo]) => { const [x, y] = g[0], ux = g[1][0] - x, uy = g[1][1] - y, d = Math.hypot(ux, uy) || 1; return [[[x - ux / d * 50, y - uy / d * 50], [x - ux / d * 25, y - uy / d * 25], ...g], lo]; }); // the engraved hairs start higher, at the part itself
    return { ear: false, topMask: true, roots: crown, tips: locks.slice(nU).map(l => l[l.length - 1]), drawHair: ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(cap); ctx.restore(); ctx.fill(crown); for (const l of locks) ribbon(ctx, l, '#fff'); }, lines: [...(o.extra ? [[o.extra, { per: 3, curl: 0, skip: 0.02, w: 1.8 }]] : []), ...(flow ? [] : [[FRONT8.map(([g, lo]) => [hangLock(g, 5, o.rot ?? f.rot), lo]), { per: 5, curl: 0, skip: 0.01, w: 1.8 }]]), [LL, { per: 10, curl: 0.6, skip: 0.02 }]], o: { b1: 40, k1: 160, b2: 8, k2: 14 } };
  }
  if (style === 'up') { // gathered high on the crown: every hair runs up from the hairline to one point, where the river of it leaves her head
    const GP = [-46, -150], C = [-40, -30], HLp = [[68, -112], [52, -94], [42, -72], [34, -54], [26, -34], [20, -12], [14, 8], [6, -4], [-2, -22], [-14, -32], [-30, -28], [-40, -6], [-44, 22], [-54, 46], [-70, 64], [-90, 76], [-112, 82]];
    const HL = crSample(HLp, 10), cap = polyPath(TL([...HL, [-box, 82], [-box, -box], [box, -box], [box, -112]]));
    const top = crPath(TL([[66, -108], [44, -140], [6, -160], [-40, -166], [-84, -158], [-122, -132], [-148, -92], [-158, -40], [-154, 10], [-136, 52], [-110, 76], [-60, -10], [10, -70]]), true, 0.5);
    const G = []; for (let i = 0; i < 36; i++) { const u = (i + 0.5) / 36, k = u * (HL.length - 1), j = Math.min(HL.length - 2, k | 0), a0 = [lerp(HL[j][0], HL[j + 1][0], k - j), lerp(HL[j][1], HL[j + 1][1], k - j)], e0 = [GP[0] + lerp(40, -40, u), GP[1] + 6 - 8 * Math.sin(Math.PI * u)];
      const dx = e0[0] - a0[0], dy = e0[1] - a0[1], dl = Math.hypot(dx, dy) || 1, bl = lerp(10, -10, u), mid = t => [lerp(a0[0], e0[0], t) - dy / dl * bl * Math.sin(Math.PI * t), lerp(a0[1], e0[1], t) + dx / dl * bl * Math.sin(Math.PI * t)]; // a fan: every hair runs almost straight to the gather
      G.push([[a0, mid(0.33), mid(0.66), e0], { w0: 8, w1: 6, amp: 0.8, wl: 120, curl: 0, ph: i * 1.7 }]); }
    for (let j = 0; j < 11; j++) { const v = (j + 0.5) / 11; G.push([[[-108 - 16 * v, 80 - 8 * v], [lerp(-120, -156, v), 22], [lerp(-112, -158, v), -48], [lerp(-96, -134, v), -108], [-84 - 10 * v, -146 + 8 * v]], { w0: 8, w1: 6, amp: 0.8, wl: 120, curl: 0, ph: j * 1.3 }]); }
    return { ear: true, mask: true, drawHair: ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(cap); ctx.restore(); ctx.save(); ctx.clip(cap); ctx.fill(top); ctx.restore(); }, lines: [[G, { skip: 0.02, w: 1.45, per: 2 }]], o: { b2: 4, k2: 9 } };
  }
  if (style === 'bob') { // an asymmetrical bob: one clean cut line, short at the nape and long toward her chin
    const HL = crSample([[72, -110], [58, -94], [50, -74], [46, -50], [47, -24], [48, 4], [47, 34], [43, 64], [38, 92], [34, 116]], 10), cap = polyPath(TL([...HL, [-box, 116], [-box, -box], [box, -box], [box, -110]]));
    const arc = crSample([[52, -74], [62, -106], [26, -152], [-30, -164], [-90, -150], [-134, -112], [-156, -56], [-161, -4], [-158, 36]], 12).slice(12);
    const mass = polyPath(TL([...arc, [-155, 56], [-148, 66], [-136, 70], [30, 146], [44, 150], [52, 142], [53, 124], [49, 60], [46, -20], [49, -60]]));
    const st = []; for (let i = 0; i < 15; i++) { const u = (i + 0.5) / 15, x1 = lerp(46, -146, u), y1 = lerp(141, 60, u); st.push([[[lerp(40, -44, u), lerp(-140, -158, u)], [lerp(50, -124, u), lerp(-84, -100, u)], [lerp(50, -156, u), lerp(30, -6, u)], [x1, y1 - 4]], { w0: 13, w1: 12, amp: 1.6, wl: 190, per: 3, curl: 0, ph: i }]); }
    return { ear: false, mask: true, drawHair: ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(cap); ctx.restore(); ctx.fill(mass); }, lines: [[st, { skip: 0.03, w: 1.8 }]], o: { b1: 44, k1: 200, b2: 6, k2: 16 } };
  }
  // pixie: short all over, close at the side and the nape, the top swept up and back
  const HL = crSample([[68, -112], [52, -94], [42, -72], [34, -54], [26, -34], [20, -12], [14, 8], [6, -4], [-2, -22], [-14, -32], [-30, -28], [-40, -6], [-44, 22], [-54, 50], [-74, 72], [-104, 84]], 10), cap = polyPath(TL([...HL, [-box, 84], [-box, -box], [box, -box], [box, -112]]));
  const top = crPath(TL([[66, -108], [76, -132], [66, -156], [40, -170], [6, -178], [-32, -177], [-70, -168], [-102, -152], [-130, -126], [-150, -90], [-158, -38], [-152, 12], [-130, 52], [-104, 70], [-60, -10], [10, -70]]), true, 0.5);
  const st = []; for (let i = 0; i < 13; i++) { const u = (i + 0.5) / 13; st.push([[[lerp(70, 36, u), lerp(-110, -62, u)], [lerp(62, -22, u), lerp(-158, -100, u)], [lerp(-24, -92, u), lerp(-176, -84, u)], [lerp(-122, -128, u), lerp(-138, -6, u)]], { w0: 15, w1: 13, amp: 2.4, wl: 120, per: 3, curl: 0, ph: i * 1.7 }]); }
  // the sides and back are cropped close: short strokes combed down from under the top, all round the head
  const side = []; for (let i = 0; i < 20; i++) { const u = (i + 0.5) / 20, a0 = [lerp(30, -132, u), lerp(-60, -92, u) + 14 * Math.sin(Math.PI * u)], e0 = [lerp(2, -126, u), u < 0.25 ? -30 : lerp(-30, 74, (u - 0.25) / 0.75)]; side.push([[a0, [lerp(a0[0], e0[0], 0.4) - 8, lerp(a0[1], e0[1], 0.4)], [lerp(a0[0], e0[0], 0.75) - 6, lerp(a0[1], e0[1], 0.75)], e0], { w0: 9, w1: 8, amp: 1.0, wl: 100, per: 2, curl: 0, ph: i * 2.3 }]); }
  return { ear: true, mask: true, drawHair: ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(cap); ctx.restore(); ctx.save(); ctx.clip(cap); ctx.fill(top); ctx.restore(); }, lines: [[st, { skip: 0.03, w: 1.8 }], [side, { skip: 0.04, w: 1.4 }]], o: { b2: 4, k2: 9 } };
}
const BLONDE = { ramp: [[22, 12, 6], [128, 88, 40], [226, 186, 112]], stipCols: ['#F2D69A', '#8E6230'] }, DARKHAIR = { ramp: [[6, 5, 7], [44, 30, 28], [150, 118, 100]], stipCols: ['#C9A792', '#4A3430'] }, BROWNHAIR = { ramp: [[8, 5, 5], [62, 36, 22], [160, 104, 62]], stipCols: ['#C8966A', '#4A2C1E'] };
function drawHer(out, f, { L = [0.8, -0.38, 0.5], fill = 0.55, glowAmt = 0.36, life = 0.5, eye = null, chest = 0, hair = 'long', wear = null, flow = null, hairO = {}, print = false, fx = {} } = {}) {
  const T = f.T, sc = f.sc, box = 900, sh = [-L[0] * 5, -L[1] * 5], lv = clamp(life * 2 - 1), SK = printMat(lv > 0 && !print ? matMix(LIFE.skin[1], SKIN8, lv) : lifeMat('skin', life), print && 0.42, PRINTSTIP); if (eye === null) eye = smooth(0.3, 0.6, life); const fair = hair === 'long' || hair === 'up'; if (!wear) wear = fair ? 'sweater' : 'stripes';
  const CL = wear === 'sweater' ? (print ? PRINTGREY : life <= 0.5 ? lifeMat('cloth', life) : matMix(LIFE.cloth[1], GREYKNIT, lv)) : print ? PRINTCLOTH : lifeMat('cloth', life);
  const HR = print ? PRINTHAIR : life <= 0.5 ? lifeMat('hair', life) : matMix(LIFE.hair[1], fair ? BLONDE : DARKHAIR, lv), H = herHair(f, hair, flow, hairO); if (print) glowAmt *= 0.25;
  fill *= 1 + 0.14 * lv;
  if (print) { out.save(); out.strokeStyle = PRINTINK; out.lineWidth = 2.6 * sc; out.lineJoin = 'round'; out.stroke(f.sil); out.restore(); } // on a print she has an ink contour
  drawHuman(out, f, { L, fill: fill * (print ? 1 : 1 + (fx.fillUp ?? 0.24) * lv), stip: print ? 1 : lerp(1, fx.stip ?? 0.5, lv), glowAmt, b1: 58 * sc / 1.3, k1: 300 * sc / 1.3, rows: { pitch: 2.1, step: 2.1, amp: 40, rmax: 0.9, jit: 0.7, gamma: 1.3 }, ...SK });
  if (lv > 0 && !print) skin8(out, f, lv, fx); else if (lv > 0) { out.save(); out.clip(f.sil); for (const [x, y, r, col, a] of [[52, 34, 52, '236,86,98', 0.3], [98, 50, 16, '206,44,70', 0.62]]) { const p = T([x, y]), g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * sc); g.addColorStop(0, `rgba(${col},${a * lv})`); g.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g; out.fillRect(p[0] - r * sc, p[1] - r * sc, 2 * r * sc, 2 * r * sc); } out.restore(); }
  if (!print) faceMarks(out, f, { eye, brow: 2.6, lash: 1, lv, ...fx }); // on a print the marks are inked afterwards
  if (wear === 'sweater') { // a plain grey crew-neck sweater, relaxed: a ribbed collar at the base of her neck, a dropped shoulder, soft folds
    const NK = crSample([[92, 256], [56, 243], [22, 232], [-14, 225], [-48, 214], [-80, 200], [-110, 190], [-200, 186]], 10);
    const gp = polyPath([...NK, [-box, 186], [-box, box], [box, box], [box, 256]].map(T)), drawTop = ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(gp); ctx.restore(); };
    const folds = ctx => { ctx.save(); ctx.clip(f.sil); strokeLine(ctx, NK.map(([x, y]) => T([x, y + 11])), 15 * sc, 0.9); // the collar band
      strokeLine(ctx, crSample([[-100, 262], [-70, 340], [-62, 460], [-70, 660]], 10).map(T), 100 * sc, 0.45); // her arm at her side
      for (const st of [[[66, 318], [44, 420], [50, 580]], [[-10, 300], [-28, 420], [-20, 600]], [[-150, 300], [-164, 420], [-160, 600]]]) strokeLine(ctx, crSample(st, 8).map(T), 11 * sc, 0.26); ctx.restore(); };
    drawHuman(out, drawTop, { L, fill: fill * 0.84, glowAmt: glowAmt * 0.35, ...CL, rows: { ang: f.rot + 0.12, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 }, form: f, b1: 58 * sc / 1.3, k1: 300 * sc / 1.3, b2: 4, k2: 14, folds, kf: 9, bf: 5, seed: 47, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.55, on: f } });
    { out.save(); out.clip(f.sil); out.clip(gp); out.lineCap = 'butt'; out.strokeStyle = print ? 'rgba(255,244,230,0.5)' : `rgba(8,9,13,${0.3 + 0.12 * lv})`; // the rib of the collar: short marks across the band
      for (let i = 2; i < NK.length - 14; i += 1) { const a = NK[i - 1], b = NK[i + 1], an = Math.atan2(b[1] - a[1], b[0] - a[0]), nx = -Math.sin(an), ny = Math.cos(an), q = NK[i], s0 = nx * ny < 0 ? 1 : 1; strokeLine(out, [T([q[0] + nx * 3 * s0, q[1] + Math.abs(ny) * 3]), T([q[0] + nx * 19 * s0, q[1] + Math.abs(ny) * 19])], 1.5 * sc, 1); }
      out.restore(); }
  } else if (wear === 'dress') { // a wide soft neckline; the dress keeps its coral
    const NK = crSample([[110, 300], [70, 306], [26, 300], [-18, 284], [-58, 262], [-96, 244], [-136, 232], [-200, 228]], 10);
    const gp = polyPath([...NK, [-box, 228], [-box, box], [box, box], [box, 300]].map(T)), drawTop = ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(gp); ctx.restore(); };
    const folds = ctx => { ctx.save(); ctx.clip(f.sil); strokeLine(ctx, NK.map(([x, y]) => T([x, y + 8])), 8 * sc, 0.9); for (const st of [[[60, 330], [40, 420], [44, 560]], [[-20, 316], [-40, 430], [-34, 600]]]) strokeLine(ctx, crSample(st, 8).map(T), 9 * sc, 0.3); ctx.restore(); };
    drawHuman(out, drawTop, { L, fill: fill * 0.8, glowAmt: glowAmt * 0.35, ...CL, rows: { ang: f.rot + 0.12, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 }, form: f, b1: 58 * sc / 1.3, k1: 300 * sc / 1.3, b2: 4, k2: 14, folds, kf: 9, bf: 5, seed: 47, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.55, on: f } });
  } else { // her striped turtleneck: ivory with black bands that follow her form ('coral': the same cut in the dress's colour, no bands)
    const plain = wear === 'coral', NK = crSample([[40, 132], [16, 142], [-14, 148], [-44, 146], [-76, 136]], 10), IV = plain || life <= 0.5 ? CL : matMix(LIFE.cloth[1], { ramp: [[20, 18, 20], [150, 142, 130], [250, 244, 230]], stipCols: ['#FFFBEF', '#A39C90'] }, lv);
    const gp = polyPath([...NK, [-box, 136], [-box, box], [box, box], [box, 132]].map(T)), drawTop = ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(gp); ctx.restore(); };
    const bands = []; for (let i = 0; i < 4; i++) bands.push(NK.map(([x, y]) => [x * 1.02, y + 13 + i * 21])); for (let i = 0; i < 20; i++) { const y = 232 + i * 24; bands.push(crSample([[190, y - 26], [60, y + 4], [-70, y + 6], [-250, y - 22]], 12)); }
    const folds = ctx => { ctx.save(); ctx.clip(f.sil); for (const b of (plain ? bands.slice(0, 4) : bands)) strokeLine(ctx, b.map(T), 6 * sc, 0.5); strokeLine(ctx, crSample([[-96, 250], [-66, 330], [-58, 450], [-66, 660]], 10).map(T), 96 * sc, 0.45); ctx.restore(); };
    drawHuman(out, drawTop, { L, fill: fill * 0.82, glowAmt: glowAmt * 0.35, ...IV, rows: { ang: f.rot + 0.12, pitch: 2.9, step: 1.7, amp: 40, ampF: 5, rmax: 1.0, jit: 0.3, gamma: 1.5 }, form: f, b1: 58 * sc / 1.3, k1: 300 * sc / 1.3, b2: 4, k2: 14, folds, kf: 5, bf: 4, seed: 47, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.55, on: f } });
    if (!plain) { out.save(); out.clip(f.sil); out.clip(gp); out.lineCap = 'butt'; out.strokeStyle = life <= 0.5 ? `rgba(8,8,10,${0.34 + 0.3 * life})` : `rgba(9,8,11,${lerp(0.5, 0.9, lv)})`; for (const b of bands) strokeLine(out, b.map(T), 10.5 * sc, 1); out.restore(); }
  }
  drawHuman(out, H.drawHair, { L, fill: fill * 0.9, glowAmt: 0, ...HR, rows: { pitch: 2.0, step: 2.0, amp: 34, ampF: 6, rmax: 0.86, jit: 0.7, gamma: 1.2 }, form: H.ear ? f : null, seed: 31, shadow: { dx: sh[0] * 0.9, dy: sh[1] * 0.9, blur: 5, alpha: 0.5, on: f }, ...H.o, b1: (H.o.b1 || 58) * sc / 1.3, k1: (H.o.k1 || 300) * sc / 1.3 });
  { const [lc, lx] = mkD(), cols = print ? ['#E6C89A', '#C89E60'] : life <= 0.5 ? [mix('#D8D4C8', '#E8C89A', life * 2), mix('#77746E', '#9A6A3E', life * 2)] : fair ? [mix('#E8C89A', '#FFF0C4', lv), mix('#9A6A3E', '#D2A050', lv)] : [mix('#E8C89A', '#E6C6A2', lv), mix('#9A6A3E', '#8A6444', lv)];
    for (const [LK, o] of H.lines) hairLines(lx, T, sc, LK, { cols, seed: 5, ...o });
    if (H.topMask && !flow) { const [mc, mx] = mkD(); mx.fillStyle = '#fff'; H.drawHair(mx); mx.fill(polyPath([[-900, -70], [900, -70], [900, 900], [-900, 900]].map(T))); lx.save(); lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalCompositeOperation = 'destination-in'; lx.drawImage(mc, 0, 0); lx.restore(); }
    if (H.mask) { const [mc, mx] = mkD(); mx.fillStyle = '#fff'; H.drawHair(mx); lx.save(); lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalCompositeOperation = 'destination-in'; lx.drawImage(mc, 0, 0); lx.restore(); }
    lineLayer(out, lc, L); }
  if (H.roots && lv > 0 && !print) { const q = T([-24, -168]), g = out.createRadialGradient(q[0], q[1], 20 * sc, q[0], q[1], 120 * sc); g.addColorStop(0, `rgba(30,16,8,${0.62 * lv})`); g.addColorStop(0.5, `rgba(30,16,8,${0.3 * lv})`); g.addColorStop(1, 'rgba(30,16,8,0)'); out.save(); out.clip(H.roots); out.fillStyle = g; out.fillRect(q[0] - 130 * sc, q[1] - 130 * sc, 260 * sc, 260 * sc); out.restore(); } // darker at the roots, along the part
  if (H.ear) drawEar(out, f, { L, fill, SK, sh, d: [0, 4, 0.8] });
  if (chest > 0) { const p = T([-46, 350]), r = 190 * sc, g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], r); g.addColorStop(0, `rgba(255,170,120,${0.6 * chest})`); g.addColorStop(0.35, `rgba(255,120,104,${0.26 * chest})`); g.addColorStop(1, 'rgba(255,110,100,0)'); out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = g; out.save(); out.clip(f.sil); out.fillRect(p[0] - r, p[1] - r, 2 * r, 2 * r); out.restore(); out.globalAlpha = 0.3; out.fillRect(p[0] - r, p[1] - r, 2 * r, 2 * r); out.restore(); }
}
function drawEar(out, f, { L, fill, SK, sh, d = [0, 0, 1] }) { // an ear in its own low relief
  const T = f.T, sc = f.sc, D = pts => pts.map(([x, y]) => T([d[0] + x * d[2], d[1] + y * d[2]]));
  const ear = crPath(D([[-28, -13], [-21, -24], [-9, -26], [0, -17], [2, -3], [-3, 13], [-10, 25], [-18, 30], [-25, 23], [-27, 6]]), true, 0.5), inner = ctx => strokeLine(ctx, D(crSample([[-21, -14], [-11, -17], [-6, -7], [-9, 6], [-16, 12], [-15, 21]], 8)), 3.2 * sc * d[2], 0.9);
  drawHuman(out, ctx => ctx.fill(ear), { L, fill: fill * 1.3, glowAmt: 0, ...SK, b1: 9 * sc / 1.3, k1: 46 * sc / 1.3, b2: 3, k2: 8, folds: inner, kf: -5, bf: 1.6, seed: 61, rows: { pitch: 2.1, step: 2.1, amp: 8, rmax: 0.9, jit: 0.7, gamma: 1.3 }, shadow: { dx: sh[0] * 0.5, dy: sh[1] * 0.5, blur: 3, alpha: 0.28, on: f } });
}
// eye, brow, nostril and mouth: a few engraved marks. Coordinates are her face; `d` moves and scales them onto his.
function faceMarks0(out, f, { eye = 1, brow = 2.6, lash = 1, lv = 0, d = [0, 0, 1], ink = '52,20,12' } = {}) {
  const sc = f.sc, P = pts => crSample(pts.map(([x, y]) => [d[0] + x * d[2], d[1] + y * d[2]]), 8).map(f.T), St = (pts, w, a) => strokeLine(out, P(pts), w * sc, a);
  out.save(); out.lineCap = 'round'; out.lineJoin = 'round'; out.strokeStyle = `rgba(${ink},0.7)`; out.filter = `blur(${0.4 * S}px)`;
  if (eye < 1) St([[40, -23], [50, -17], [63, -16], [74, -23]], 2.1, 0.9 * (1 - eye)); // the closed lid of the statue
  if (eye > 0) {
    const up = [[42, -21], [50, -27.5], [60, -30], [68, -27], [71, -22.5]], lo = [[42, -21], [52, -17.5], [62, -17], [71, -22.5]];
    const op = polyPath([...P(up), ...P(lo).reverse()]); out.save(); out.globalAlpha = eye; out.fillStyle = lv > 0 ? 'rgba(250,240,228,0.9)' : 'rgba(226,222,212,0.7)'; out.fill(op);
    out.clip(op); const c = f.T([d[0] + 63.5 * d[2], d[1] - 23.4 * d[2]]); out.fillStyle = lv > 0 ? 'rgba(74,40,22,0.96)' : 'rgba(40,36,34,0.9)'; out.beginPath(); out.ellipse(c[0], c[1], 4.6 * sc * d[2], 6.6 * sc * d[2], f.rot, 0, TAU); out.fill();
    out.fillStyle = 'rgba(8,4,4,0.95)'; out.beginPath(); out.ellipse(c[0] + 0.8 * sc * f.mir, c[1], 2.1 * sc * d[2], 3.2 * sc * d[2], f.rot, 0, TAU); out.fill(); out.restore();
    out.save(); out.filter = 'none'; out.globalAlpha = eye * 0.9; out.fillStyle = '#FFF6E4'; const hl = f.T([d[0] + 65.4 * d[2], d[1] - 26 * d[2]]); out.beginPath(); out.arc(hl[0], hl[1], 1.15 * sc * d[2], 0, TAU); out.fill(); out.restore();
    St(up, 2.3, eye); St(lo, 1.0, 0.55 * eye); St([[40, -27], [50, -34], [61, -36.5], [71, -33]], 1.0, 0.5 * eye);
    if (lash) for (const [a, b, c2] of [[[62, -30], [66, -35], [71.5, -37]], [[66, -28.4], [71, -32], [76.5, -33]], [[69.5, -25.4], [74, -27.5], [79, -27.6]]]) St([a, b, c2], 1.3 * lash, 0.85 * eye);
  }
  { const b = P([[42, -40], [54, -47.5], [68, -49], [80, -46], [87, -41]]), n = b.length; out.fillStyle = `rgba(${ink},0.72)`; const rb = b.map((p, i) => [p[0], p[1], brow * sc * (0.5 + 1.1 * Math.sin(Math.PI * Math.pow(i / (n - 1), 0.8)))]); out.globalAlpha = 0.85; ribbon(out, rb, `rgba(${ink},0.85)`, 0.85); }
  St([[96, 24], [99.5, 21], [103, 22]], 1.5, 0.6); St([[95.5, 48.5], [88, 49.6], [80, 47.6]], 1.6, 0.7);
  out.restore();
}
function drawHim(out, f, { L = [0.8, -0.38, 0.5], fill = 0.55, glowAmt = 0.36, life = 0.5, eye = null, fx = {} } = {}) {
  const T = f.T, sc = f.sc, box = 900, sh = [-L[0] * 5, -L[1] * 5], lv = clamp(life * 2 - 1), SK0 = lv > 0 ? matMix(LIFE.skin[1], SKIN8, lv) : lifeMat('skin', life), CL = mat3(HIMCLOTH, life); if (eye === null) eye = smooth(0.3, 0.6, life);
  const HR = life <= 0.5 ? lifeMat('hair', life) : matMix(LIFE.hair[1], BROWNHAIR, lv), lcols = life <= 0.5 ? [mix('#D8D4C8', '#E8C89A', life * 2), mix('#77746E', '#9A6A3E', life * 2)] : [mix('#E8C89A', '#B08050', lv), mix('#9A6A3E', '#5A3A24', lv)];
  const SK = { ramp: SK0.ramp.map(c => [c[0] * (1 - 0.08 * lv), c[1] * (1 - 0.12 * lv), c[2] * (1 - 0.16 * lv)]), stipCols: SK0.stipCols }; // a shade darker and less rosy than hers
  fill *= 1 + 0.14 * lv;
  drawHuman(out, f, { L, fill: fill * (1 + 0.2 * lv), stip: lerp(1, 0.55, lv), glowAmt, b1: 58 * sc / 1.3, k1: 300 * sc / 1.3, rows: { pitch: 2.1, step: 2.1, amp: 40, rmax: 0.9, jit: 0.7, gamma: 1.3 }, ...SK });
  if (lv > 0) skin8(out, f, lv, { him: true, d: [10, -4, 1], shade: 0.8 });
  if (false) { out.save(); out.clip(f.sil); for (const [x, y, r, col, a] of [[104, 57, 13, '170,60,60', 0.4]]) { const p = T([x, y]), g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * sc); g.addColorStop(0, `rgba(${col},${a * lv})`); g.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g; out.fillRect(p[0] - r * sc, p[1] - r * sc, 2 * r * sc, 2 * r * sc); } out.restore(); }
  { // a plain crew neck; the arm hangs at his side
    const NK = crSample([[86, 250], [58, 242], [26, 236], [-14, 230], [-54, 218], [-94, 200], [-138, 194], [-200, 198]], 10);
    const gp = polyPath([...NK, [-box, 198], [-box, box], [box, box], [box, 250]].map(T)), drawTop = ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(gp); ctx.restore(); };
    const folds = ctx => { ctx.save(); ctx.clip(f.sil); strokeLine(ctx, NK.map(([x, y]) => T([x, y + 9])), 10 * sc, 0.9); strokeLine(ctx, crSample([[-78, 262], [-52, 330], [-44, 450], [-52, 660]], 10).map(T), 112 * sc, 0.5); for (const st of [[[62, 300], [78, 420], [74, 600]]]) strokeLine(ctx, crSample(st, 8).map(T), 10 * sc, 0.25); ctx.restore(); };
    drawHuman(out, drawTop, { L, fill: fill * 0.8, glowAmt: glowAmt * 0.35, ...CL, rows: { ang: f.rot + 0.12, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 }, form: f, b1: 58 * sc / 1.3, k1: 300 * sc / 1.3, b2: 4, k2: 14, folds, kf: 10, bf: 7, seed: 47, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.55, on: f } });
  }
  const lines = (drawMask, fn) => { const [lc, lx] = mkD(); fn(lx); const [mc, mx] = mkD(); mx.fillStyle = '#fff'; drawMask(mx); lx.save(); lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalCompositeOperation = 'destination-in'; lx.drawImage(mc, 0, 0); lx.restore(); lineLayer(out, lc, L, { inlay: { bloom: [0.1, 0.16], shadow: 0.55 } }); };
  { // a short beard: along the jaw from the sideburn, round the chin and over the lip
    const bp = crPath([[-4, 6], [10, 40], [34, 62], [62, 66], [84, 54], [92, 42], [98, 36], [118, 36], [122, 44], [108, 47], [100, 52], [96, 55], [104, 60], [112, 66], [100, 70], [112, 92], [100, 118], [60, 126], [28, 126], [4, 110], [-18, 70], [-22, 20]].map(T), true, 0.5);
    const drawBeard = ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(bp); ctx.restore(); };
    drawHuman(out, drawBeard, { L, fill: fill * 0.82, glowAmt: 0, ...HR, rows: { pitch: 1.9, step: 1.9, amp: 40, ampF: 4, rmax: 0.8, jit: 0.8, gamma: 1.25 }, form: f, b2: 3, k2: 7, seed: 23, shadow: { dx: sh[0] * 0.4, dy: sh[1] * 0.4, blur: 3, alpha: 0.35, on: f } });
    lines(drawBeard, lx => { const r = rng(5); for (let i = 0; i < 300; i++) { const x = lerp(-20, 118, r()), y = lerp(6, 126, r()), a = 1.15 + 0.7 * r() + (x - 40) * 0.007, l = 9 + 12 * r(), pts = []; for (let k = 0; k <= 6; k++) { const u = k / 6, p = T([x + Math.cos(a + 0.5 * u) * l * u, y + Math.sin(a + 0.5 * u) * l * u]); pts.push([p[0], p[1], 1.5 * sc * (0.35 + 0.65 * Math.sin(Math.PI * u))]); } ribbon(lx, pts, mix(lcols[1], lcols[0], r()), 0.55 + 0.45 * r()); } });
  }
  drawEar(out, f, { L, fill, SK, sh, d: [0, 2, 0.9] });
  { // short hair: cropped close at the side and the nape, a little longer on top
    const HL = crSample([[64, -116], [54, -98], [50, -78], [36, -64], [18, -58], [6, -44], [4, -22], [6, -2], [0, 6], [-6, -8], [-10, -30], [-26, -36], [-40, -22], [-44, 4], [-46, 34], [-56, 62], [-76, 84], [-112, 100]], 10);
    const cap = polyPath([...HL, [-box, 100], [-box, -box], [box, -box], [box, -116]].map(T));
    const topP = crPath([[60, -112], [30, -150], [-34, -166], [-92, -150], [-136, -110], [-156, -52], [-154, 6], [-136, 60], [-110, 70], [-60, -20], [20, -80]].map(T), true, 0.5);
    const drawHair = ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(cap); ctx.restore(); ctx.save(); ctx.clip(cap); ctx.fill(topP); ctx.restore(); };
    drawHuman(out, drawHair, { L, fill: fill * 0.85, glowAmt: 0, ...HR, rows: { pitch: 2.0, step: 2.0, amp: 40, ampF: 4, rmax: 0.82, jit: 0.7, gamma: 1.25 }, form: f, b2: 4, k2: 9, seed: 31, shadow: { dx: sh[0] * 0.5, dy: sh[1] * 0.5, blur: 3.5, alpha: 0.4, on: f } });
    // one combed field: every hair leaves the front hairline and runs back to the crown or the nape
    const along = (P, u) => { const g = crSample(P, 10), k = clamp(u) * (g.length - 1), i = Math.min(g.length - 2, k | 0), t = k - i; return [lerp(g[i][0], g[i + 1][0], t), lerp(g[i][1], g[i + 1][1], t)]; };
    const SP = [[62, -114], [50, -82], [36, -64], [12, -52], [4, -24], [-8, -36], [-28, -40], [-42, -20], [-46, 30], [-60, 64], [-80, 88]], EP = [[-10, -160], [-76, -152], [-130, -112], [-155, -56], [-155, 4], [-142, 54], [-118, 98]], C = [-50, -40];
    const G = []; for (let i = 0; i < 30; i++) { const u = (i + 0.5) / 30, a0 = along(SP, u), e0 = along(EP, Math.pow(u, 0.9)), mid = t => { const m = [lerp(a0[0], e0[0], t), lerp(a0[1], e0[1], t)], d = Math.hypot(m[0] - C[0], m[1] - C[1]) || 1, bl = 20 * Math.sin(Math.PI * t) * (1 - 0.6 * u); return [m[0] + (m[0] - C[0]) / d * bl, m[1] + (m[1] - C[1]) / d * bl]; };
      G.push([[a0, mid(0.33), mid(0.66), e0], { w0: 11, w1: 10, amp: 1.3, wl: 90, per: 3, curl: 0, ph: i * 1.7 }]); }
    lines(drawHair, lx => hairLines(lx, T, sc, G, { cols: lcols, seed: 9, skip: 0.02, w: 1.5 }));
  }
  faceMarks(out, f, { eye, brow: 4.2, lash: 0, lv, d: [10, -4, 1], ink: '40,18,12', him: true, ...fx });
}

// ---- EIGHTH CUT (Dec 1): her face redrawn for the close-ups. ----
// Her note: "make it spectacular". The weak spot named to her was her face, "a simple drawing held in close-up": an almond
// eye seen from the front on a head seen from the side, one round patch of pink for a cheek, a line for a mouth.
// Here the same profile (HER is not changed, so every outline and every line that runs round her still fits) gets a face
// drawn as a profile is seen: the eye as a wedge that opens toward the front, a lid with weight and lashes that leave it
// forward, an iris seen from the side with the light in it, lips with their own form and colour, the wing of the nose,
// and skin that is modelled (the socket of the eye, the cheekbone, the shadow the hair lays on the temple) instead of tinted.
// While she is stone (lv 0) nothing changes: the old marks are drawn exactly as before.
const SKIN8 = { ramp: [[88, 42, 40], [208, 140, 112], [255, 229, 204]], stipCols: ['#FFE9D2', '#CB8E72'] };
// fine strands from her part, along her hairline, down to her temple and cheek (guides in her own coordinates, as DOWNLOCKS)
const FRONT8 = [
  [[[50, -146], [55, -128], [58.5, -112], [57, -100], [50, -87], [43, -72], [36, -56], [30, -33], [23, -9], [14, 15], [6, 45], [2, 77], [0, 109]], { w0: 12, w1: 8, amp: 1.2, wl: 150, ph: 0.4, from: 0.4, full: 0.85, per: 4 }],
  [[[10, -168], [16, -140], [22, -112], [20, -84], [12, -52], [2, -16], [-4, 24], [-4, 60]], { w0: 17, w1: 10, amp: 2, wl: 150, ph: 1.9, from: 0.5, full: 0.9, per: 5 }], // between the lock beside her face and the next one back: it was a bare wedge
];
// the front of her hair, where it leaves her brow: one soft curve up and back (it stood out in front of her forehead like the brim of a cap)
const CROWN8 = [[62, -101], [62.5, -116], [54, -135], [32, -151]];
// Two of her locks hung in front of her throat, so that under her jaw there was hair where her neck should be. They fall just
// behind the line of her throat now: the one beside her face still comes down over the corner of her jaw, then rests back on her shoulder.
const DL8 = DOWNLOCKS.map((l, i) => i === 5 ? [[[0, -134], [-6, -98], [-18, -46], [-24, 8], [-25, 64], [-27, 118], [-30, 176], [-34, 236], [-20, 296], [-4, 356], [-16, 412]], l[1], l[2]]
  : i === 7 ? [[[34, -118], [40, -96], [28, -60], [10, -24], [2, 26], [7, 70], [0, 110], [-14, 150], [-20, 196], [-10, 246], [14, 302], [34, 358], [26, 408]], l[1], { ...l[2], amp: 13 }] : l);
const HL8 = [[70, -108], [54, -94], [42, -76], [34, -54], [28, -30], [20, -6], [10, 18], [2, 48], [-2, 80], [-4, 116]];
// a soft elliptical patch of colour in the coordinates of a face (x, y, radii and tilt), for modelling skin
function ell8(out, f, x, y, rx, ry, rot, col, a, mode = 'source-over', d = [0, 0, 1]) {
  if (a <= 0) return; const p = f.T([d[0] + x * d[2], d[1] + y * d[2]]), an = Math.atan2(Math.sin(rot), f.mir * Math.cos(rot)) + f.rot, k = f.sc * d[2];
  out.save(); out.globalCompositeOperation = mode; out.translate(p[0], p[1]); out.rotate(an); out.scale(rx * k, ry * k);
  const g = out.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(0.35, `rgba(${col},${a * 0.74})`); g.addColorStop(0.7, `rgba(${col},${a * 0.24})`); g.addColorStop(1, `rgba(${col},0)`);
  out.fillStyle = g; out.fillRect(-1, -1, 2, 2); out.restore();
}
// the modelling of her skin, over the relief and under the marks: lv is how alive she is (0..1)
function skin8(out, f, lv, { blush = 1, d = [0, 0, 1], him = false, shade = 1 } = {}) {
  const sc = f.sc * d[2], E = (x, y, rx, ry, rot, col, a, mode) => ell8(out, f, x, y, rx, ry, rot, col, a * lv, mode, d);
  out.save(); out.clip(f.sil);
  if (!him) { // her hair seats on her skin: the soft shadow it lays along her temple and cheek
    out.save(); out.globalCompositeOperation = 'multiply'; out.filter = `blur(${6 * sc * S}px)`; out.lineCap = 'round'; out.lineJoin = 'round'; out.strokeStyle = `rgba(150,92,74,${0.55 * lv * shade})`;
    strokeLine(out, crSample(HL8.map(([x, y]) => [x + 2, y]), 8).map(f.T), 15 * sc, 1); out.restore(); }
  E(60, -31, 25, 11.5, -0.1, '150,92,78', 0.34 * shade, 'multiply'); // the socket of the eye, under the brow
  E(49, -22, 10, 8, 0, '150,92,78', 0.16 * shade, 'multiply'); // and where it turns back toward the temple
  E(91.5, 9, 6.5, 15, -0.42, '160,98,82', 0.16 * shade, 'multiply'); // the side of the nose
  E(97, 31.5, 7, 4.2, 0.15, '150,84,72', 0.3 * shade, 'multiply'); // under the nose
  E(91.5, 64.5, 9.5, 4.2, 0.3, '150,84,72', 0.26 * shade, 'multiply'); // under her lower lip
  E(40, 58, 46, 20, 0.5, '168,98,84', 0.15 * shade, 'multiply'); // the hollow under the cheekbone, toward the jaw
  if (!him) E(22, 132, 34, 30, 0.2, '128,70,62', 0.42 * shade, 'multiply'); // the shadow of her jaw on her throat
  if (!him) { E(60, 21, 33, 17, -0.3, '236,112,112', 0.25 * blush); E(72, 15, 15, 9, -0.3, '240,120,112', 0.14 * blush); // the colour in her cheek, along the cheekbone
    E(106, 12, 8, 7, 0, '236,120,110', 0.16 * blush); E(90, 86, 10, 8, 0, '236,124,112', 0.1 * blush); } // a little in the tip of her nose and her chin
  E(79, -72, 11, 26, 0.12, '255,240,220', 0.14, 'lighter'); // light on the brow
  E(92, -6, 3.6, 13, -0.45, '255,242,224', 0.2, 'lighter'); // down the bridge of the nose
  E(106.5, 11.5, 3.4, 3.2, 0, '255,244,230', 0.22, 'lighter'); // on its tip
  E(70, 3, 17, 7, -0.28, '255,236,214', 0.15, 'lighter'); // on the cheekbone
  E(91, 81, 6, 6, 0, '255,236,214', 0.1, 'lighter'); // on the chin
  out.restore();
}
// Her eye, in profile. open: 1 open .. 0 closed (the lid comes down, the lashes turn about their roots and lie on her cheek).
function eye8(out, f, { open = 1, lv = 1, d = [0, 0, 1], lash = 1, ink = '46,22,16', iris = [[176, 124, 66], [118, 74, 40], [56, 32, 20]], gaze = [0, 0] } = {}) {
  const sc = f.sc * d[2], D = ([x, y]) => [d[0] + x * d[2], d[1] + y * d[2]], P = (pts, per = 8) => crSample(pts.map(D), per).map(f.T), Pt = p => f.T(D(p));
  const Rb = (pts, wf, col, a = 1, per = 8) => { const q = P(pts, per), n = q.length; ribbon(out, q.map((p, i) => [p[0], p[1], Math.max(0.05, wf(i / (n - 1))) * sc]), col, a); };
  const c = 1 - clamp(open), mixP = (A, B, t) => A.map((p, i) => [lerp(p[0], B[i][0], t), lerp(p[1], B[i][1], t)]);
  const UPo = [[50, -20.6], [54, -26], [60.6, -29.8], [67.2, -29.4], [72.4, -26]], UPc = [[49.4, -20.6], [55, -17.4], [62.4, -16.3], [68.8, -17.2], [73.6, -20]], LO = [[50, -20.6], [57, -17.8], [64.6, -17.3], [71.6, -19.6]];
  const up = mixP(UPo, UPc, c), upE = up[up.length - 1], loE = LO[LO.length - 1], oa = (1 - smooth(0.8, 0.98, c)) * lv;
  out.save(); out.lineCap = 'round'; out.lineJoin = 'round';
  if (oa > 0) { // the eye itself: the white, the iris seen from the side, the pupil, the light in it
    const op = polyPath([...P(up), Pt([(upE[0] + loE[0]) / 2 + 2.0 * (1 - c), (upE[1] + loE[1]) / 2]), ...P(LO).reverse()]);
    out.save(); out.clip(op); out.globalAlpha = oa; out.fillStyle = 'rgb(236,226,216)'; out.fill(op); ell8(out, f, 52, -21, 9, 7, 0, '150,104,96', 0.6, 'multiply', d); // the white, in shadow toward its corner
    { const ic = Pt([67.2 + gaze[0], -23.3 + gaze[1]]); out.save(); out.translate(ic[0], ic[1]); out.rotate(f.rot); out.scale(3.9 * sc, 6.3 * sc);
      const g = out.createRadialGradient(0.2 * f.mir, 0.3, 0.05, 0, 0, 1); g.addColorStop(0, `rgb(${iris[0]})`); g.addColorStop(0.55, `rgb(${iris[1]})`); g.addColorStop(0.88, `rgb(${iris[2]})`); g.addColorStop(1, 'rgb(34,20,16)');
      out.fillStyle = g; out.beginPath(); out.arc(0, 0, 1, 0, TAU); out.fill();
      out.fillStyle = 'rgba(10,6,6,0.97)'; out.beginPath(); out.ellipse(0.3 * f.mir, 0, 0.42, 0.5, 0, 0, TAU); out.fill(); out.restore(); }
    out.globalAlpha = 1; out.filter = `blur(${1.5 * sc * S}px)`; out.strokeStyle = `rgba(70,36,34,${0.62 * oa})`; strokeLine(out, P(up), 5.2 * sc, 1); // the lid's shadow on the eye
    out.filter = 'none'; out.globalAlpha = oa * 0.96; out.fillStyle = '#FFF8EA'; { const h = Pt([68.3 + gaze[0], -26.4 + gaze[1]]); out.beginPath(); out.arc(h[0], h[1], 1.05 * sc, 0, TAU); out.fill(); }
    out.globalAlpha = oa * 0.4; { const h = Pt([66.3 + gaze[0], -20.6 + gaze[1]]); out.beginPath(); out.arc(h[0], h[1], 0.55 * sc, 0, TAU); out.fill(); }
    out.restore();
  }
  out.filter = `blur(${0.35 * S}px)`;
  if (c > 0) ell8(out, f, 60, -23.2, 11.5, 5, -0.05, '255,238,218', 0.13 * c * lv, 'lighter', d); // the light on her closed lid
  out.strokeStyle = 'rgba(124,70,56,0.8)';
  strokeLine(out, P(mixP([[47, -25], [52, -32.6], [61, -35.8], [70.6, -33.4]], [[45.4, -25.2], [53, -29.6], [62, -31.2], [71.2, -28.8]], c)), 1.0 * sc, lerp(0.5, 0.3, c) * lv); // the fold of the lid
  strokeLine(out, P(LO), 0.9 * sc, 0.42 * (1 - c) * lv); // the lower lid
  Rb(up, u => (1.3 + 2.0 * smooth(0.1, 0.9, u)) * (1 - 0.3 * smooth(0.92, 1, u)), `rgba(${ink},0.94)`, lv); // the upper lid: a dark line that gains weight toward the lashes
  if (lash) { // her lashes leave the lid forward; as it closes they turn about their roots and come to lie on her cheek
    const rad = Math.PI / 180;
    const LA = [[0.46, -82, 62, 4.2], [0.58, -68, 54, 5.4], [0.7, -54, 45, 6.4], [0.8, -42, 37, 7.0], [0.9, -30, 28, 6.8], [0.97, -19, 19, 6.2], [1, -8, 10, 5.0]];
    for (const [u, a0, a1, len] of LA) {
            const root = crAt8(up, u), th = lerp(a0, a1, c) * rad, L = len * lash * (0.9 + 0.1 * c), bow = 0.16 * L * (1 - 1.6 * c);
      const dx = Math.cos(th), dy = Math.sin(th), mid = [root[0] + 0.5 * L * dx - dy * bow, root[1] + 0.5 * L * dy + dx * bow], tip = [root[0] + L * dx, root[1] + L * dy];
      Rb([root, mid, tip], v => 1.25 - 1.05 * v, `rgba(${ink},0.9)`, 0.92 * lv, 6);
    }
  }
  out.restore();
}
// a point at u (0..1) along the smooth curve through pts
function crAt8(pts, u) { const s = crSample(pts, 16), k = clamp(u) * (s.length - 1), i = Math.min(s.length - 2, k | 0), t = k - i; return [lerp(s[i][0], s[i + 1][0], t), lerp(s[i][1], s[i + 1][1], t)]; }
// The marks of her face when she is alive. smile: 0..1, the corner of her mouth lifts. noEye: leave the eye out (a scene draws it itself, frame by frame).
function faceMarks8(out, f, { eye = 1, brow = 2.6, lash = 1, lv = 1, d = [0, 0, 1], ink = '52,20,12', smile = 0, him = false, noEye = false, noMouth = false, browCol = null, gaze = [0, 0] } = {}) {
  const sc = f.sc * d[2], D = ([x, y]) => [d[0] + x * d[2], d[1] + y * d[2]], P = (pts, per = 8) => crSample(pts.map(D), per).map(f.T), Pt = p => f.T(D(p));
  const Rb = (pts, wf, col, a = 1, per = 8) => { const q = P(pts, per), n = q.length; ribbon(out, q.map((p, i) => [p[0], p[1], Math.max(0.05, wf(i / (n - 1))) * sc]), col, a); };
  if (!noEye) eye8(out, f, { open: eye, lv, d, lash, gaze });
  out.save(); out.lineCap = 'round'; out.lineJoin = 'round'; out.filter = `blur(${0.35 * S}px)`;
  // her brow: full where it begins over the bridge of her nose, a fine tail toward her temple
  Rb([[44, -40.4], [53, -46.2], [64, -49.6], [75, -49.2], [84.6, -44.4]], u => brow * (0.32 + 1.2 * smooth(0, 0.62, u)) * (1 - 0.5 * smooth(0.86, 1, u)), browCol || (him ? `rgba(${ink},0.85)` : 'rgba(104,62,36,0.86)'), lv);
  // her nose: the nostril, and the wing that closes round it
  Rb([[96, 24.8], [99.6, 22.2], [103.2, 22.8]], u => 0.5 + 2.1 * Math.sin(Math.PI * Math.pow(u, 0.8)), 'rgba(74,26,26,0.82)', lv);
  out.strokeStyle = `rgba(${ink},0.7)`; strokeLine(out, P([[93.6, 15.4], [90.2, 20.4], [91.6, 26], [95.6, 28.2]]), 1.0 * sc, 0.4 * lv);
  out.restore();
  if (!noMouth) mouth8(out, f, { smile, lv, d, him, ink });
}
// Her mouth. smile: 0..1, the corner lifts and a small fold comes beside it.
function mouth8(out, f, { smile = 0, lv = 1, d = [0, 0, 1], him = false, ink = '52,20,12' } = {}) {
  const sc = f.sc * d[2], D = ([x, y]) => [d[0] + x * d[2], d[1] + y * d[2]], P = (pts, per = 8) => crSample(pts.map(D), per).map(f.T), Pt = p => f.T(D(p));
  const Rb = (pts, wf, col, a = 1, per = 8) => { const q = P(pts, per), n = q.length; ribbon(out, q.map((p, i) => [p[0], p[1], Math.max(0.05, wf(i / (n - 1))) * sc]), col, a); };
  out.save(); out.lineCap = 'round'; out.lineJoin = 'round'; out.filter = `blur(${0.35 * S}px)`;
  { // her lips: the upper one in half shadow, the lower one full, with the light on it
    const cx = 80 - 1.6 * smile, cy = 48.6 - 2.1 * smile, my = 49.5 - 0.7 * smile, a = (him ? 0.42 : 0.86) * lv;
    const upL = polyPath([...P([[cx, cy], [85.6, 46 - 0.5 * smile], [91, 43.4], [95.4, 41.9], [98.6, 40.2]]), Pt([106, 39]), Pt([107, 48.4]), ...P([[96, 48.3], [88, my], [cx, cy]])]);
    const loL = polyPath([...P([[cx, cy], [88, my], [96, 48.3]]), Pt([107, 48.4]), Pt([107, 60.4]), ...P([[97.6, 59.6], [91, 58.7], [84.8, 54.6 - 0.8 * smile], [cx, cy]])]);
    out.save(); out.clip(f.sil); out.fillStyle = him ? `rgba(150,74,70,${a})` : `rgba(180,74,88,${a})`; out.fill(upL); out.fillStyle = him ? `rgba(168,88,80,${a})` : `rgba(210,98,106,${a})`; out.fill(loL);
    out.save(); out.clip(loL); ell8(out, f, 95, 54, 5, 2.5, 0.45, '255,216,208', (him ? 0.25 : 0.55) * lv, 'source-over', d); out.restore();
    out.restore();
    Rb([[97.4, 48.25], [92, 49.1 - 0.3 * smile], [86, my - 0.1], [cx, cy], [cx - 1.5, cy - 0.3 - 1.0 * smile]], u => 0.5 + 1.3 * Math.sin(Math.PI * Math.pow(u, 0.7)), 'rgba(88,26,36,0.86)', lv); // the line between them, to the corner of her mouth
    if (smile > 0) { out.strokeStyle = `rgba(${ink},0.7)`; strokeLine(out, P([[cx - 4.6, cy - 6], [cx - 6.2, cy - 1.2], [cx - 5, cy + 3.6]]), 0.9 * sc, 0.22 * smile * lv); } // and the small fold a smile makes beside it
  }
  out.restore();
}
function faceMarks(out, f, o = {}) {
  const lv = o.lv || 0; if (lv <= 0 || o.old) return faceMarks0(out, f, o);
  const k = smooth(0, 0.4, lv); if (k >= 1) return faceMarks8(out, f, { ...o, lv: 1 }); // once life is well into her the new marks stand alone, at full strength
  const lay = (fn, a) => { const [c, x] = mkD(); fn(x); out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = a; out.drawImage(c, 0, 0); out.restore(); }; // between stone and alive: one set of marks gives way to the other
  lay(x => faceMarks0(x, f, { ...o, lv: 0, eye: Math.min(o.eye ?? 1, 0) }), 1 - k); lay(x => faceMarks8(x, f, { ...o, lv: 1 }), k);
}
// The edge of her profile, brow to chin, caught by a light in front of her. Draw it over her, in the same coordinates.
function rim8(out, f, { a = 0.5, col = '255,242,220', w = 7, from = 0, to = 15, zoom = 1 } = {}) {
  if (a <= 0) return; const pts = crSample(HER.slice(from, to + 1), 10).map(f.T);
  out.save(); out.clip(f.sil); out.globalCompositeOperation = 'lighter'; out.lineCap = 'round'; out.lineJoin = 'round'; out.strokeStyle = `rgba(${col},1)`;
  out.filter = `blur(${0.9 * f.sc * S * zoom}px)`; strokeLine(out, pts, w * f.sc, a); out.filter = `blur(${3.2 * f.sc * S * zoom}px)`; strokeLine(out, pts, w * 2.6 * f.sc, a * 0.45); out.restore();
}
