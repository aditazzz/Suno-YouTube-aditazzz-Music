// The orchid: drawn by the freed line, measured by a system it has no interest in.
function petal(L, wash, o) {
  const { cx, cy, ang, len, phi, pow = 0.4, warp = 0.62, nV = 36, gold = '#D9B36A', throat = '#C2548F', ruffle = 0.035, seed = 1, bend = 0, wv = 1.15, washCol = 'rgba(190,70,140,0.5)', tint = 0.62, hatch = true } = o;
  const c = Math.cos(ang), s = Math.sin(ang), nz = makeNoise(seed);
  const Rf = f => len * Math.pow(Math.max(0, Math.cos(f / phi * Math.PI / 2)), pow) * (1 + ruffle * nz(f * 6, seed * 1.7));
  const pt = (rho, f) => { const fw = f * (1 - warp + warp * Math.pow(rho, 0.75)), r = rho * Rf(f); let x = r * Math.cos(fw), y = r * Math.sin(fw); y += bend * len * (x / len) ** 2; return [cx + x * c - y * s, cy + x * s + y * c]; };
  const outline = []; for (let i = 0; i <= 160; i++) outline.push(pt(1, lerp(-phi, phi, i / 160)));
  const path = new Path2D(); path.moveTo(outline[0][0], outline[0][1]); for (const p of outline) path.lineTo(p[0], p[1]); path.closePath();
  L.save(); L.globalCompositeOperation = 'destination-out'; L.fill(path); L.restore();
  if (wash) { const g = wash.createRadialGradient(cx, cy, 0, cx, cy, len * 0.95); g.addColorStop(0, washCol); g.addColorStop(1, 'rgba(0,0,0,0)'); wash.fillStyle = g; wash.fill(path); }
  for (let j = 1; j < nV; j++) {
    const f = lerp(-phi, phi, j / nV), pts = [];
    for (let k = 0; k <= 60; k++) { const rho = 0.05 + 0.95 * k / 60, sh = 0.22 + 0.78 * Math.pow(rho, 1.25) * (0.75 + 0.25 * Math.cos(f / phi * Math.PI * 0.9)) + 0.12 * nz(rho * 4 + j, seed + f * 3); const p = pt(rho, f); pts.push([p[0], p[1], wv * clamp(sh, 0.15, 1.2)]); }
    ribbonC(L, pts, (x, y, u) => mix(throat, gold, smooth(0.08, tint, u)), 8);
  }
  if (o.inter) for (let j = 0; j < nV; j++) {
    const f = lerp(-phi, phi, (j + 0.5) / nV), pts = [];
    for (let k = 0; k <= 40; k++) { const rho = 0.46 + 0.54 * k / 40, p = pt(rho, f), sh = Math.sin((rho - 0.46) / 0.54 * Math.PI * 0.5); pts.push([p[0], p[1], wv * 0.8 * sh * (0.8 + 0.3 * nz(rho * 5 + j, seed))]); }
    ribbon(L, pts, gold, 0.95);
  }
  if (o.contour) for (let r = 0.56; r < 0.99; r += 0.075) { const pts = []; for (let i = 0; i <= 120; i++) { const f = lerp(-phi * 0.97, phi * 0.97, i / 120), p = pt(r + 0.02 * nz(f * 3, r * 9), f); pts.push([p[0], p[1], 0.42]); } ribbon(L, pts, gold, 0.5); }
  if (hatch) for (let r = 0.12; r < 0.5; r += 0.045) { const pts = []; for (let i = 0; i <= 80; i++) { const p = pt(r, lerp(-phi * 0.96, phi * 0.96, i / 80)); pts.push([p[0], p[1], 0.55 * (1 - r / 0.55)]); } ribbon(L, pts, mix(throat, gold, 0.25), 0.9); }
  ribbon(L, outline.map(p => [p[0], p[1], 1.5]), gold);
  return { pt, path };
}
FR.orchid = async () => {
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
  const lipc = { throat: '#DB4A94', gold: '#EDB064', washCol: 'rgba(225,60,135,0.75)', tint: 0.92, wv: 1.2 };
  petal(L, wash, { ...lipc, cx: C[0], cy: C[1] + 18, ang: 0.42, len: 66 * k, phi: 0.95, pow: 0.5, nV: 22, seed: 7, hatch: false });
  petal(L, wash, { ...lipc, cx: C[0], cy: C[1] + 18, ang: Math.PI - 0.42, len: 66 * k, phi: 0.95, pow: 0.5, nV: 22, seed: 8, hatch: false });
  petal(L, wash, { ...lipc, cx: C[0], cy: C[1] + 20, ang: Math.PI / 2, len: 112 * k, phi: 0.62, pow: 0.6, nV: 26, seed: 9, hatch: false, inter: true });
  const T = [C[0], C[1] + 20 + 112 * k];
  for (const sg of [-1, 1]) { const pts = []; for (let i = 0; i <= 60; i++) { const u = i / 60, a = u * 4.4; pts.push([T[0] + sg * (u * 26 + 13 * Math.sin(a)), T[1] - 2 + u * 10 + 13 * (1 - Math.cos(a)) * 0.9 - u * u * 26, 1.5 * (1 - u * 0.65)]); } ribbon(L, pts, '#EDB064'); }
  const cr = [26, 34];
  L.save(); L.globalCompositeOperation = 'destination-out'; L.beginPath(); L.ellipse(C[0], C[1] - 4, cr[0], cr[1], 0, 0, TAU); L.fill(); L.restore();
  L.strokeStyle = '#F0DDAA'; L.lineWidth = 1.6; L.beginPath(); L.ellipse(C[0], C[1] - 4, cr[0], cr[1], 0, 0, TAU); L.stroke();
  for (let q = -4; q <= 4; q++) { L.lineWidth = 0.7; L.beginPath(); L.moveTo(C[0] + q * 4.9, C[1] - 4 - cr[1] + 3 + Math.abs(q) * 2.6); L.quadraticCurveTo(C[0] + q * 6.6, C[1] - 6, C[0] + q * 3.6, C[1] + 24 - Math.abs(q) * 2); L.stroke(); }
  L.fillStyle = '#FFF4D0'; L.beginPath(); L.ellipse(C[0], C[1] + 17, 8, 5.6, 0, 0, TAU); L.fill();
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
