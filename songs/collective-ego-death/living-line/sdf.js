// Distance fields and level-set tracing: "the boundary, redrawn again and again".
function edt1d(f, d, v, z, n) {
  let k = 0; v[0] = 0; z[0] = -1e20; z[1] = 1e20;
  for (let q = 1; q < n; q++) {
    let s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]);
    while (s <= z[k]) { k--; s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]); }
    k++; v[k] = q; z[k] = s; z[k + 1] = 1e20;
  }
  k = 0;
  for (let q = 0; q < n; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) * (q - v[k]) + f[v[k]]; }
}
function edt2d(inside, w, h) { // inside: Uint8Array (1 = source). returns distance in cells to nearest source
  const out = new Float32Array(w * h), n = Math.max(w, h), f = new Float64Array(n), d = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1);
  for (let x = 0; x < w; x++) { for (let y = 0; y < h; y++) f[y] = inside[y * w + x] ? 0 : 1e20; edt1d(f, d, v, z, h); for (let y = 0; y < h; y++) out[y * w + x] = d[y]; }
  for (let y = 0; y < h; y++) { for (let x = 0; x < w; x++) f[x] = out[y * w + x]; edt1d(f, d, v, z, w); for (let x = 0; x < w; x++) out[y * w + x] = Math.sqrt(d[x]); }
  return out;
}
// Build signed-ish fields for a silhouette drawn by drawFn(ctx) in design units over a padded domain.
function makeField(drawFn, { x0 = -520, y0 = -420, x1 = 2440, y1 = 1500, cell = 2, blur = 2 } = {}) {
  const w = Math.ceil((x1 - x0) / cell), h = Math.ceil((y1 - y0) / cell);
  const [c, x] = mk(w, h); x.scale(1 / cell, 1 / cell); x.translate(-x0, -y0); x.fillStyle = '#fff'; drawFn(x);
  const d = x.getImageData(0, 0, w, h).data, ins = new Uint8Array(w * h), outs = new Uint8Array(w * h);
  for (let i = 0; i < w * h; i++) { ins[i] = d[i * 4 + 3] > 127 ? 1 : 0; outs[i] = 1 - ins[i]; }
  let dout = edt2d(ins, w, h), din = edt2d(outs, w, h);
  if (blur) { dout = boxBlurF(boxBlurF(dout, w, h, blur), w, h, blur); din = boxBlurF(din, w, h, 1); }
  const samp = (A) => (px, py) => {
    let gx = clamp((px - x0) / cell - 0.5, 0, w - 1.001), gy = clamp((py - y0) / cell - 0.5, 0, h - 1.001);
    const ix = gx | 0, iy = gy | 0, fx = gx - ix, fy = gy - iy, i = iy * w + ix;
    return (lerp(lerp(A[i], A[i + 1], fx), lerp(A[i + w], A[i + w + 1], fx), fy)) * cell;
  };
  const F = samp(dout), G = samp(din);
  const grad = (px, py, fn = F, e = 3) => { const gx = fn(px + e, py) - fn(px - e, py), gy = fn(px, py + e) - fn(px, py - e), l = Math.hypot(gx, gy) || 1; return [gx / l, gy / l]; };
  return { F, G, grad, x0, y0, x1, y1 };
}
// Trace the level set F = d starting from a seed, keeping the shape on the right-hand side.
function traceLevel(fld, d, seed, { h = 2.2, maxSteps = 9000, stopY = 1e9 } = {}) {
  let [x, y] = seed; const pts = [];
  for (let i = 0; i < maxSteps; i++) {
    for (let k = 0; k < 2; k++) { const g = fld.grad(x, y), e = d - fld.F(x, y); x += g[0] * e; y += g[1] * e; }
    const g = fld.grad(x, y); pts.push([x, y, g[0], g[1]]);
    x += -g[1] * -h * -1; y += g[0] * -h * -1; // tangent = (-gy, gx) rotated to travel with shape on the right
    if (i > 60 && y > stopY) break;
    if (x < fld.x0 + 8 || x > fld.x1 - 8 || y < fld.y0 + 8 || y > fld.y1 - 8) break;
  }
  return pts;
}
function arcLen(pts) { const s = [0]; for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); return s; }
function smoothPts(pts, r = 3, dims = 2) { return pts.map((p, i) => { const q = p.slice(); for (let c = 0; c < dims; c++) { let s = 0, n = 0; for (let k = -r; k <= r; k++) { const j = i + k; if (j >= 0 && j < pts.length) { s += pts[j][c]; n++; } } q[c] = s / n; } return q; }); }
