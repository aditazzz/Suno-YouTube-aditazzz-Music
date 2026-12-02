// Real things for the first verse, so it reads at a glance: her world is a chalkboard of mathematics, a stack of books and
// a framed degree; his is an easel with a painting on it, a palette and a guitar. Each is drawn in the gold line and
// filled with enamel like everything else that has colour in the fourth cut. P is the cloisonne painter (f_bloom.js).
const CHALK = '#F3EBD8';
const rectPts = (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
const rrPts = (x, y, w, h, r, n = 5) => { const p = []; for (const [cx, cy, a0] of [[x + w - r, y + r, -Math.PI / 2], [x + w - r, y + h - r, 0], [x + r, y + h - r, Math.PI / 2], [x + r, y + r, Math.PI]]) for (let i = 0; i <= n; i++) { const a = a0 + i / n * Math.PI / 2; p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } return p; };
const xf = (ox, oy, s = 1, rot = 0) => { const c = Math.cos(rot), sn = Math.sin(rot); return ([x, y]) => [ox + (x * c - y * sn) * s, oy + (x * sn + y * c) * s]; };
const lineW = (pts, w) => pts.map(p => [p[0], p[1], w]);
function chalkboard(P, x, y, w, h) {
  P.cell(rrPts(x - 16, y - 16, w + 32, h + 32, 8), '#7A5630', '#3E2A16', [x, y, x, y + h], { wire: 2.2 });
  P.cell(rectPts(x, y, w, h), '#24463C', '#122822', [x, y, x + w, y + h], { wire: 1.6, shadow: 0 });
  P.cell(rectPts(x - 26, y + h + 16, w + 52, 14), '#8A6238', '#4A321A', [x, y + h + 16, x, y + h + 30], { wire: 1.8 });
  P.cell(rrPts(x + w * 0.62, y + h + 3, 62, 13, 3), '#E9E2CF', '#B9B19C', [x, y + h, x, y + h + 16], { wire: 1.1, shadow: 0.2 }); P.cell(rrPts(x + w * 0.2, y + h + 9, 34, 7, 2), '#FFFFFF', '#D9D2C0', [x, y + h, x, y + h + 16], { wire: 0.9, shadow: 0.2 });
  const lx = P.lx, T = xf(x, y, w / 400), ch = (pts, wd = 2) => P.line(lineW(pts.map(T), wd * w / 400), CHALK, 0.95), tx = (s, px, py, f = 34, it = true) => { const p = T([px, py]); lx.save(); lx.font = `${it ? 'italic ' : ''}600 ${f * w / 400}px Cormorant`; lx.fillStyle = CHALK; lx.textBaseline = 'middle'; lx.fillText(s, p[0], p[1]); lx.restore(); };
  // a right triangle and its theorem
  ch([[34, 150], [34, 44], [150, 150], [34, 150]]); ch([[34, 136], [48, 136], [48, 150]], 1.4); tx('a', 12, 98, 28); tx('b', 84, 172, 28); tx('c', 100, 84, 28); tx('a² + b² = c²', 186, 60, 36);
  tx('E = mc²', 214, 128, 42);
  // an integral
  ch(crSample([[40, 216], [46, 206], [52, 212], [47, 250], [42, 288], [48, 294], [54, 284]], 8), 2.2); tx('f(x) dx', 64, 252, 34); tx('= F(b) − F(a)', 168, 252, 30);
  // axes, a parabola and a wave
  ch([[40, 384], [372, 384]], 1.6); ch([[196, 304], [196, 394]], 1.6); ch([[366, 379], [372, 384], [366, 389]], 1.4); ch([[191, 310], [196, 304], [201, 310]], 1.4);
  { const pa = [], wv = []; for (let i = 0; i <= 40; i++) { const u = i / 40, xx = lerp(120, 272, u); pa.push([xx, 384 - Math.pow((xx - 196) / 76, 2) * 72]); wv.push([lerp(44, 368, u), 356 + 20 * Math.sin(u * 13)]); } ch(pa, 2); ch(wv, 1.4); }
  tx('y = x²', 286, 318, 28);
}
function books(P, x, y, w, n = 4, seed = 3) { // a stack with its top at y, growing downward; returns the y of its foot
  const r = rng(seed), cols = ['#2B4E8E', '#8E2B36', '#2F6E58', '#B8862E', '#5B3F84'];
  for (let i = 0; i < n; i++) { const h = 44 + 16 * r(), bw = w * (0.86 + 0.14 * r()), bx = x - bw / 2 + (r() - 0.5) * 26, col = cols[(i + seed) % cols.length], pages = i % 3 === 1;
    P.cell(rrPts(bx, y, bw, h, 6), mix(col, '#FFFFFF', 0.16), mix(col, '#07060A', 0.5), [bx, y, bx, y + h], { wire: 1.8 });
    if (pages) { const px = bx + 20, pw = bw - 28; P.cell(rectPts(px, y + 7, pw, h - 14), '#E9DDBE', '#B5A680', [px, y, px, y + h], { wire: 1.1, shadow: 0, veins: q => { q.strokeStyle = 'rgba(90,70,40,0.4)'; q.lineWidth = 0.7; q.beginPath(); for (let k = 1; k < 6; k++) { q.moveTo(px, y + 7 + k * (h - 14) / 6); q.lineTo(px + pw, y + 7 + k * (h - 14) / 6); } q.stroke(); } }); }
    else { for (const f of [0.1, 0.16, 0.84, 0.9]) P.line([[bx + bw * f, y + 3, 1.5], [bx + bw * f, y + h - 3, 1.5]]); P.cell(rrPts(bx + bw * 0.3, y + h * 0.28, bw * 0.4, h * 0.44, 3), '#E9C582', '#9A6A2E', [bx, y, bx, y + h], { wire: 1, shadow: 0 }); }
    y += h; }
  return y;
}
function diploma(P, x, y, w, h) {
  P.cell(rectPts(x, y, w, h), '#B98A44', '#6A4A22', [x, y, x + w, y + h], { wire: 2.4 });
  P.cell(rectPts(x + 14, y + 14, w - 28, h - 28), '#EFE6C8', '#D2C49C', [x, y, x, y + h], { wire: 1.4, shadow: 0, veins: q => {
    q.fillStyle = 'rgba(60,40,20,0.85)'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.font = `600 ${h * 0.115}px Cormorant`; q.fillText('DEGREE', x + w / 2, y + h * 0.27);
    q.strokeStyle = 'rgba(60,40,20,0.5)'; q.lineWidth = 1.1; q.beginPath(); for (const [f, a, b] of [[0.42, 0.2, 0.8], [0.5, 0.26, 0.74], [0.58, 0.2, 0.8], [0.66, 0.3, 0.7]]) { q.moveTo(x + w * a, y + h * f); q.lineTo(x + w * b, y + h * f); } q.moveTo(x + w * 0.2, y + h * 0.82); q.quadraticCurveTo(x + w * 0.3, y + h * 0.76, x + w * 0.42, y + h * 0.82); q.stroke(); } });
  const sx = x + w * 0.72, sy = y + h * 0.78, R = h * 0.1; for (const d of [-0.5, 0.5]) P.cell([[sx + d * R - R * 0.4, sy], [sx + d * R + R * 0.4, sy], [sx + d * R * 1.6 + R * 0.5, sy + R * 2.3], [sx + d * R * 1.6, sy + R * 1.9], [sx + d * R * 1.6 - R * 0.5, sy + R * 2.3]], '#E0563E', '#8E2B36', [sx, sy, sx, sy + R * 2], { wire: 1.1, shadow: 0.3 });
  { const pts = []; for (let i = 0; i < 32; i++) { const a = i / 32 * TAU, rr2 = R * (i % 2 ? 0.86 : 1.08); pts.push([sx + Math.cos(a) * rr2, sy + Math.sin(a) * rr2]); } P.cell(pts, '#F6A27A', '#C8432E', [sx, sy - R, sx, sy + R], { wire: 1.2, shadow: 0.3 }); P.cell(circlePts(sx, sy, R * 0.5, 16), '#F6C06A', '#C88A2C', [sx, sy - R, sx, sy + R], { wire: 1, shadow: 0 }); }
  P.line([[x + w / 2 - 40, y - 30, 1.6], [x + w / 2, y - 62, 1.6], [x + w / 2 + 40, y - 30, 1.6]]); P.line([[x + w / 2 - 40, y - 30, 1.6], [x + w / 2 - 40, y, 1.6]]); P.line([[x + w / 2 + 40, y - 30, 1.6], [x + w / 2 + 40, y, 1.6]]); // it hangs from a nail
}
function easel(P, x, y, w, h, foot, paint) { // the canvas sits at (x, y, w, h); the legs reach down to `foot`
  const cx = x + w / 2, leg = (a, b) => P.line([[a[0], a[1], 9], [b[0], b[1], 11]], '#D9AE6A');
  leg([cx, y - 64], [cx + 34, foot - 30]); leg([cx - 12, y - 70], [x - 46, foot]); leg([cx + 12, y - 70], [x + w + 46, foot]);
  P.line([[x - 28, y + h + 150, 7], [x + w + 28, y + h + 150, 7]], '#D9AE6A');
  P.cell(rectPts(x, y, w, h), '#F2EAD2', '#D9CCA8', [x, y, x + w, y + h], { wire: 2 });
  if (paint) paint(x, y, w, h);
  P.cell(rectPts(x - 34, y + h, w + 68, 16), '#C99A58', '#7A5630', [x, y + h, x, y + h + 16], { wire: 1.8 }); P.cell(rectPts(cx - 22, y - 26, 44, 30), '#C99A58', '#7A5630', [x, y - 26, x, y], { wire: 1.6 });
}
function palette(P, x, y, s = 1, rot = 0) {
  const T = xf(x, y, s, rot), sh = crSample([[-96, 6], [-84, -44], [-30, -66], [38, -62], [90, -30], [100, 18], [70, 52], [30, 44], [10, 26], [-12, 34], [-24, 58], [-58, 60]], 8, true).map(T);
  P.cell(sh, '#D9AE6A', '#8A6238', [T([-96, -60])[0], T([-96, -60])[1], T([100, 60])[0], T([100, 60])[1]], { wire: 2 });
  { const c = T([4, 46]); P.cell(circlePts(c[0], c[1], 11 * s, 14), '#0B0A0E', '#15131C', [c[0], c[1] - 10, c[0], c[1] + 10], { wire: 1.2, shadow: 0 }); }
  [[-66, -8, '#2B56A6'], [-42, -38, '#2A8CA6'], [-6, -46, '#58AE7E'], [32, -40, '#E8C65C'], [64, -16, '#F0885C'], [70, 20, '#E76C8E'], [-52, 28, '#F7E7CB']].forEach(([px, py, col], i) => { const c = T([px, py]), pts = []; for (let k = 0; k < 14; k++) { const a = k / 14 * TAU, rr2 = (12 + 3 * Math.sin(a * 3 + i)) * s; pts.push([c[0] + Math.cos(a) * rr2, c[1] + Math.sin(a) * rr2]); } P.cell(pts, mix(col, '#FFFFFF', 0.25), mix(col, '#07060A', 0.3), [c[0], c[1] - 12 * s, c[0], c[1] + 12 * s], { wire: 1, shadow: 0.35 }); });
  for (const [a, b, col] of [[[-20, 10], [118, -84], '#F0885C'], [[0, 22], [140, -40], '#2A8CA6']]) { const p = T(a), q = T(b), m = [lerp(p[0], q[0], 0.86), lerp(p[1], q[1], 0.86)]; P.line([[p[0], p[1], 4.5 * s], [m[0], m[1], 5.5 * s]], '#D9AE6A'); P.line([[m[0], m[1], 7 * s], [q[0], q[1], 2 * s]], col); }
}
function guitar(P, x, y, s = 1, rot = 0) { // origin at the middle of the body; the neck runs up (negative y)
  const T = xf(x, y, s, rot), half = [[0, 150], [64, 142], [104, 104], [108, 56], [84, 14], [74, -14], [84, -50], [74, -92], [40, -116], [0, -122]], body = crSample([...half, ...half.slice(1, -1).reverse().map(([a, b]) => [-a, b])], 8, true).map(T), g = (a, b) => { const p = T(a), q = T(b); return [p[0], p[1], q[0], q[1]]; };
  P.cell(body, '#E0A85C', '#8A4E22', g([-100, -120], [100, 150]), { wire: 2.2 });
  P.cell(rectPts(-17, -330, 34, 250).map(T), '#5A3A22', '#2E1C10', g([0, -330], [0, -80]), { wire: 1.6 });
  for (let i = 0; i < 9; i++) { const yy = -322 + i * (22 + i * 1.3); P.line([[...T([-17, yy]), 1.3 * s], [...T([17, yy]), 1.3 * s]]); }
  P.cell([[-20, -330], [-26, -396], [-14, -414], [14, -414], [26, -396], [20, -330]].map(T), '#7A5630', '#3E2A16', g([0, -414], [0, -330]), { wire: 1.8 });
  for (let i = 0; i < 3; i++) for (const d of [-1, 1]) { const c = T([d * 34, -396 + i * 24]); P.cell(circlePts(c[0], c[1], 6 * s, 10), '#F3E2B4', '#B9954C', [c[0], c[1] - 6, c[0], c[1] + 6], { wire: 0.9, shadow: 0.2 }); P.line([[...T([d * 22, -396 + i * 24]), 1.6 * s], [c[0], c[1], 1.6 * s]]); }
  { const c = T([0, -30]); P.cell(circlePts(c[0], c[1], 34 * s, 28), '#0B0A0E', '#1A1210', [c[0], c[1] - 30, c[0], c[1] + 30], { wire: 1.6, shadow: 0 }); for (const R of [41, 47]) { const ring = circlePts(c[0], c[1], R * s, 48); ring.push(ring[0]); P.line(lineW(ring, 1.2 * s)); } }
  P.cell(rrPts(-46, 78, 92, 16, 4).map(T), '#3E2A16', '#1E130A', g([0, 78], [0, 94]), { wire: 1.3, shadow: 0.3 });
  for (let i = 0; i < 6; i++) { const u = (i - 2.5) / 2.5; P.line([[...T([u * 30, 86]), (1.5 - 0.12 * i) * s], [...T([u * 12, -330]), (1.2 - 0.1 * i) * s]], CHALK, 0.9); }
}
function crate(P, x, y, w, h) { // a wooden crate with its top at y; returns the y of its foot
  const n = 4, ph = h / n; for (let i = 0; i < n; i++) P.cell(rectPts(x - w / 2, y + i * ph, w, ph), ['#C99A58', '#B98A4C', '#C39252', '#B48446'][i], '#6E4C26', [x, y + i * ph, x, y + (i + 1) * ph], { wire: 1.5, shadow: 0 });
  for (const d of [-1, 1]) P.cell(rectPts(x + d * (w / 2 - 13) - 13, y - 4, 26, h + 8), '#D2A462', '#7A5630', [x, y, x, y + h], { wire: 1.6, shadow: 0.3 });
  P.line([[x - w / 2 + 28, y + h - 6, 13], [x + w / 2 - 28, y + 6, 13]], '#A87C42'); P.line([[x - w / 2 + 28, y + h - 6, 1.5], [x + w / 2 - 28, y + 6, 1.5]], '#6E4C26');
  [[-0.24, 0.3, '#F0885C'], [0.2, 0.62, '#2A8CA6'], [-0.06, 0.8, '#E8C65C'], [0.3, 0.2, '#E76C8E']].forEach(([fx, fy, col], i) => { const cx = x + fx * w, cy = y + fy * h, pts = []; for (let k = 0; k < 12; k++) { const a = k / 12 * TAU, rr2 = 9 + 4 * Math.sin(a * 3 + i * 2); pts.push([cx + Math.cos(a) * rr2 * 1.3, cy + Math.sin(a) * rr2]); } P.cell(pts, mix(col, '#FFFFFF', 0.2), mix(col, '#07060A', 0.25), [cx, cy - 10, cx, cy + 10], { wire: 0.9, shadow: 0.2 }); });
  return y + h;
}
function paintTin(P, x, foot, col = '#2A8CA6', w = 86, h = 92) { // stands on `foot`; a brush leans in it
  const y = foot - h; P.line([[x + 4, y + 4, 5], [x + 46, y - 96, 5.5]], '#D9AE6A'); P.line([[x + 46, y - 96, 9], [x + 58, y - 124, 3]], col);
  P.cell(rectPts(x - w / 2, y, w, h), '#C9C6BE', '#6A6864', [x - w / 2, y, x + w / 2, y], { wire: 1.8 });
  P.cell(rectPts(x - w / 2, y + h * 0.3, w, h * 0.42), mix(col, '#FFFFFF', 0.15), mix(col, '#07060A', 0.3), [x, y, x, y + h], { wire: 1.1, shadow: 0 });
  const el = []; for (let i = 0; i < 24; i++) { const a = i / 24 * TAU; el.push([x + Math.cos(a) * w / 2, y + Math.sin(a) * 9]); } P.cell(el, mix(col, '#FFFFFF', 0.3), mix(col, '#07060A', 0.2), [x, y - 9, x, y + 9], { wire: 1.5, shadow: 0 });
  P.cell([[x - w / 2 + 8, y + 2], [x - w / 2 + 12, y + 34], [x - w / 2 + 20, y + 42], [x - w / 2 + 28, y + 30], [x - w / 2 + 30, y + 4]], mix(col, '#FFFFFF', 0.2), mix(col, '#07060A', 0.2), [x, y, x, y + 40], { wire: 1, shadow: 0.2 });
  const hd = []; for (let i = 0; i <= 20; i++) { const a = Math.PI * i / 20; hd.push([x + Math.cos(a) * (w / 2 + 2), y + 6 + Math.sin(a) * 44, 1.6]); } P.line(hd);
}
