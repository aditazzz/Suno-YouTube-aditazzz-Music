// SUBT: seconds added to a frame's time while the renderer samples inside its exposure (motion blur); 0 for a plain frame
var SUBT = 0;
// Shared sketch toolkit: one line, variable width, gold on obsidian.
const S = +(new URLSearchParams(location.search).get('s') || 1.5), DW = 1920, DH = 1080, W = Math.round(DW * S), H = Math.round(DH * S); // render scale: 1.5 for stills, 1.25 for motion studies
const PAL = { obs: '#101114', ivory: '#E5DFD1', gold: '#C4A05C', goldHi: '#F5DFA6', emerald: '#164F3B', jade: '#70A98D', amber: '#E9A552', night: '#0A0F1E' };
const TAU = Math.PI * 2;
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

function makeNoise(seed) {
  const r = rng(seed), p = new Uint8Array(512), g = [];
  const base = Array.from({ length: 256 }, (_, i) => i);
  for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [base[i], base[j]] = [base[j], base[i]]; }
  for (let i = 0; i < 512; i++) p[i] = base[i & 255];
  for (let i = 0; i < 256; i++) { const a = r() * TAU; g.push([Math.cos(a), Math.sin(a)]); }
  const f = t => t * t * t * (t * (t * 6 - 15) + 10);
  return (x, y) => {
    const X = Math.floor(x), Y = Math.floor(y), xf = x - X, yf = y - Y, u = f(xf), v = f(yf);
    const d = (ix, iy, dx, dy) => { const q = g[p[(p[ix & 255] + iy) & 255]]; return q[0] * dx + q[1] * dy; };
    return lerp(lerp(d(X, Y, xf, yf), d(X + 1, Y, xf - 1, yf), u), lerp(d(X, Y + 1, xf, yf - 1), d(X + 1, Y + 1, xf - 1, yf - 1), u), v) * 1.5;
  };
}

function mk(w = W, h = H) { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d', { willReadFrequently: true })]; }
function mkD(scale = S) { const [c, x] = mk(DW * scale, DH * scale); x.scale(scale, scale); return [c, x]; }

function sampler(canvas) {
  const w = canvas.width, h = canvas.height, d = canvas.getContext('2d').getImageData(0, 0, w, h).data;
  return (x, y) => {
    let px = clamp(x * w / DW, 0, w - 1.001), py = clamp(y * h / DH, 0, h - 1.001);
    const x0 = px | 0, y0 = py | 0, fx = px - x0, fy = py - y0, i = (y0 * w + x0) * 4;
    return (lerp(lerp(d[i], d[i + 4], fx), lerp(d[i + w * 4], d[i + w * 4 + 4], fx), fy)) / 255;
  };
}

// Variable width stroke. pts = [[x,y,w],...] in design units.
function ribbon(ctx, pts, color, alpha = 1) {
  const n = pts.length; if (n < 2) return;
  const L = [], R = [];
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
    const hw = pts[i][2] / 2;
    L.push([pts[i][0] - ty * hw, pts[i][1] + tx * hw]); R.push([pts[i][0] + ty * hw, pts[i][1] - tx * hw]);
  }
  ctx.beginPath(); ctx.moveTo(L[0][0], L[0][1]);
  for (let i = 1; i < n; i++) ctx.lineTo(L[i][0], L[i][1]);
  for (let i = n - 1; i >= 0; i--) ctx.lineTo(R[i][0], R[i][1]);
  ctx.closePath(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.fill(); ctx.globalAlpha = 1;
}
// ribbon with colour changing along its length
function ribbonC(ctx, pts, colorFn, chunk = 40) {
  for (let i = 0; i < pts.length - 1; i += chunk) {
    const seg = pts.slice(i, i + chunk + 1), m = seg[seg.length >> 1];
    ribbon(ctx, seg, colorFn(m[0], m[1], (i + chunk / 2) / pts.length));
  }
}

function mix(c1, c2, t) {
  const h = c => c[0] === '#' ? [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)] : c.match(/[\d.]+/g).slice(0, 3).map(Number);
  const a = h(c1), b = h(c2); t = clamp(t);
  return `rgb(${Math.round(lerp(a[0], b[0], t))},${Math.round(lerp(a[1], b[1], t))},${Math.round(lerp(a[2], b[2], t))})`;
}

// One continuous back-and-forth line whose weight carries the picture.
function engraveRaster(ctx, tone, o) {
  const { x0, y0, x1, y1, pitch = 7, wmin = 0.5, wmax = 5, gamma = 1, step = 2, colorFn, wave = 0 } = o;
  const rows = Math.floor((y1 - y0) / pitch);
  for (let r = 0; r <= rows; r++) {
    const y = y0 + r * pitch, dir = r % 2 ? -1 : 1, pts = [];
    const n = Math.floor((x1 - x0) / step);
    for (let i = 0; i <= n; i++) {
      const x = dir > 0 ? x0 + i * step : x1 - i * step;
      const yy = y + (wave ? wave(x, y) : 0);
      const t = Math.pow(clamp(tone(x, yy)), gamma);
      pts.push([x, yy, wmin + (wmax - wmin) * t]);
    }
    // U-turn into next row
    if (r < rows) { const ex = dir > 0 ? x1 : x0; for (let k = 1; k < 8; k++) { const a = k / 8 * Math.PI; pts.push([ex + dir * Math.sin(a) * pitch * 0.5, y + (1 - Math.cos(a)) * pitch * 0.5, wmin]); } }
    if (colorFn) ribbonC(ctx, pts, colorFn, 24); else ribbon(ctx, pts, PAL.gold);
  }
}

// Glow composite of a line layer onto the output.
function glow(out, layer, { blur = [22, 6], alpha = [0.35, 0.5], sharp = 1 } = {}) {
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'lighter';
  blur.forEach((b, i) => { out.filter = `blur(${b * S}px)`; out.globalAlpha = alpha[i]; out.drawImage(layer, 0, 0); });
  out.filter = 'none'; out.globalAlpha = sharp; out.globalCompositeOperation = 'source-over'; out.drawImage(layer, 0, 0); out.restore();
}
function vignette(out, strength = 0.7, cx = DW / 2, cy = DH / 2) {
  const g = out.createRadialGradient(cx, cy, DH * 0.25, cx, cy, DW * 0.72);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${strength})`);
  out.fillStyle = g; out.fillRect(0, 0, DW, DH);
}
function grain(out, amt = 10, seed = 7) {
  const r = rng(seed), im = out.getImageData(0, 0, W, H), d = im.data;
  for (let i = 0; i < d.length; i += 4) { const n = (r() - 0.5) * amt * 2; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
  out.putImageData(im, 0, 0);
}
function bg(out, color = PAL.obs) { out.fillStyle = color; out.fillRect(0, 0, DW, DH); }

// tapered limb + helpers for sculptural figures
function limb(ctx, x1, y1, x2, y2, w1, w2) {
  const a = Math.atan2(y2 - y1, x2 - x1), nx = -Math.sin(a), ny = Math.cos(a);
  ctx.beginPath();
  ctx.moveTo(x1 + nx * w1 / 2, y1 + ny * w1 / 2); ctx.lineTo(x2 + nx * w2 / 2, y2 + ny * w2 / 2);
  ctx.arc(x2, y2, w2 / 2, a + Math.PI / 2, a - Math.PI / 2, true);
  ctx.lineTo(x1 - nx * w1 / 2, y1 - ny * w1 / 2); ctx.arc(x1, y1, w1 / 2, a - Math.PI / 2, a + Math.PI / 2, true);
  ctx.closePath(); ctx.fill();
}
// Catmull-Rom closed/open path through points
function crPath(pts, closed = false, tension = 0.5) {
  const p = new Path2D(), n = pts.length; if (!n) return p;
  const g = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  p.moveTo(pts[0][0], pts[0][1]);
  const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    p.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3, p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3, p2[0], p2[1]);
  }
  if (closed) p.closePath(); return p;
}
function crSample(pts, per = 12, closed = false) {
  const out = [], n = pts.length, g = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    for (let k = 0; k < per; k++) {
      const t = k / per, t2 = t * t, t3 = t2 * t;
      const f = (a, b, c, d) => 0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      const q = [f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])];
      if (p1.length > 2) q.push(lerp(p1[2], p2[2], t));
      out.push(q);
    }
  }
  if (!closed) out.push(pts[n - 1].slice());
  return out;
}
function leaf(ctx, x, y, ang, len, color, alpha = 1, wid = 0.36) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.globalAlpha = alpha;
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(len * 0.5, -len * wid, len, 0); ctx.quadraticCurveTo(len * 0.5, len * wid, 0, 0);
  ctx.fillStyle = color; ctx.fill();
  ctx.restore();
}
function textOnPath(ctx, text, pts, startDist, font, color, spacing = 0) {
  ctx.save(); ctx.font = font; ctx.fillStyle = color; ctx.textBaseline = 'middle';
  let d = startDist, acc = 0, i = 0;
  for (const ch of text) {
    const w = ctx.measureText(ch).width + spacing, target = d + w / 2;
    while (i < pts.length - 1) { const l = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]); if (acc + l >= target) break; acc += l; i++; }
    if (i >= pts.length - 1) break;
    const l = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) || 1, t = (target - acc) / l;
    const x = lerp(pts[i][0], pts[i + 1][0], t), y = lerp(pts[i][1], pts[i + 1][1], t), a = Math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]);
    ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillText(ch, -w / 2 + spacing / 2, 0); ctx.restore();
    d += w;
  }
  ctx.restore();
}
// warm human material: the one thing in the film that is not made of line.
function human(out, drawFn, { lx = 0.5, ly = 0.2, R = 620, light = [1, -0.25], rim = 20, stops = ['#F0C49A', '#A2583A', '#2A1012'], rimCol = '#FFEBD0', rimA = 0.85, alpha = 1, glowAmt = 0.3 } = {}) {
  const [c, x] = mkD(); x.fillStyle = '#fff'; x.strokeStyle = '#fff'; drawFn(x);
  const [b, bx] = mk(); bx.drawImage(c, 0, 0); bx.globalCompositeOperation = 'source-in';
  const rg = bx.createRadialGradient(lx * S, ly * S, 0, lx * S, ly * S, R * S); rg.addColorStop(0, stops[0]); rg.addColorStop(0.38, stops[1]); rg.addColorStop(1, stops[2]);
  bx.fillStyle = rg; bx.fillRect(0, 0, W, H);
  const [r, rx] = mk(); rx.drawImage(c, 0, 0); rx.globalCompositeOperation = 'destination-out'; rx.filter = `blur(${rim * 0.45 * S}px)`; rx.drawImage(c, -light[0] * rim * S, -light[1] * rim * S);
  rx.filter = 'none'; rx.globalCompositeOperation = 'source-in'; rx.fillStyle = rimCol; rx.fillRect(0, 0, W, H);
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0);
  out.globalCompositeOperation = 'lighter'; out.filter = `blur(${30 * S}px)`; out.globalAlpha = glowAmt * alpha; out.drawImage(b, 0, 0);
  out.filter = 'none'; out.globalCompositeOperation = 'source-over'; out.globalAlpha = alpha; out.drawImage(b, 0, 0);
  out.globalCompositeOperation = 'lighter'; out.globalAlpha = rimA * alpha; out.filter = `blur(${1.2 * S}px)`; out.drawImage(r, 0, 0);
  out.restore(); return c;
}
window.FR = {}; window.AN = {};

// ---- film helpers: the travelling primary line, scene hand-offs, the burin spark ----
const PRIMARY = '#E8BE7A';
const hash1 = x => { const v = Math.sin(x * 12.9898) * 43758.5453; return v - Math.floor(v); };
// resample a polyline to n points evenly by arc length
function resample(pts, n) {
  const s = [0]; for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = s[s.length - 1], out = []; let j = 0;
  for (let i = 0; i < n; i++) { const d = L * i / (n - 1); while (j < pts.length - 2 && s[j + 1] < d) j++; const t = clamp((d - s[j]) / ((s[j + 1] - s[j]) || 1)); out.push([lerp(pts[j][0], pts[j + 1][0], t), lerp(pts[j][1], pts[j + 1][1], t)]); }
  return out;
}
// the first part (0..u) of a polyline by arc length, ending exactly at the cut; returns [points, tip]
function drawOn(pts, u) {
  if (u >= 1) return [pts, pts[pts.length - 1]]; if (u <= 0) return [[], pts[0]];
  const s = [0]; for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const d = s[s.length - 1] * u; let j = 0; while (j < pts.length - 2 && s[j + 1] < d) j++;
  const t = clamp((d - s[j]) / ((s[j + 1] - s[j]) || 1)), tip = pts[j].map((v, c) => lerp(v, pts[j + 1][c], t));
  return [pts.slice(0, j + 1).concat([tip]), tip];
}
// the primary line when it travels between compositions: a slow wave across the whole frame (screen space, song time)
function travelWave(ts, y0 = 540, amp = 1, n = 400, xa = -160, xb = 2080) {
  const pts = []; for (let i = 0; i < n; i++) { const x = lerp(xa, xb, i / (n - 1)); pts.push([x, y0 + amp * (34 * Math.sin(x * 0.0052 - ts * 1.5) + 14 * Math.sin(x * 0.0127 + ts * 0.9 + 1))]); }
  return pts;
}
// the neutral plate every scene starts from and returns to at a hand-off
let _neutral = null;
function neutralPlate() { if (!_neutral) { const [c, x] = mkD(); plate(x, { base: [11, 11, 14], tint: [27, 23, 25], sheen: (u, v) => 0.5 * Math.exp(-(((u - 960) / 900) ** 2 + ((v - 540) / 560) ** 2)), seed: 11 }); _neutral = c; } return _neutral; }
// burin sparks: the bright point where a line is being cut. tips = [[x, y, strength]] in design units
function sparks(out, tips, r = 15, col = '255,236,190') {
  out.save(); out.globalCompositeOperation = 'lighter';
  for (const [x, y, a] of tips) { if (!(a > 0.01)) continue; const g = out.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${col},${0.95 * a})`); g.addColorStop(0.25, `rgba(${col},${0.4 * a})`); g.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g; out.fillRect(x - r, y - r, 2 * r, 2 * r); }
  out.restore();
}
// box smoothing of a polyline with prefix sums (the window shrinks at the ends)
function smoothFast(pts, r) {
  const n = pts.length, cx = new Float64Array(n + 1), cy = new Float64Array(n + 1), out = new Array(n);
  for (let i = 0; i < n; i++) { cx[i + 1] = cx[i] + pts[i][0]; cy[i + 1] = cy[i] + pts[i][1]; }
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - r), b = Math.min(n - 1, i + r), m = b - a + 1; out[i] = [(cx[b + 1] - cx[a]) / m, (cy[b + 1] - cy[a]) / m]; }
  return out;
}
// soft light around the primary line when it travels alone, so the eye never loses it
function halo(out, pts, a = 1, col = '236,180,96') {
  if (!(a > 0.01) || pts.length < 2) return;
  out.save(); out.globalCompositeOperation = 'lighter'; out.lineCap = 'round'; out.lineJoin = 'round';
  out.beginPath(); out.moveTo(pts[0][0], pts[0][1]); for (const p of pts) out.lineTo(p[0], p[1]);
  for (const [b, w, al] of [[26, 10, 0.2], [7, 5, 0.4]]) { out.filter = `blur(${b * S}px)`; out.lineWidth = w; out.strokeStyle = `rgba(${col},${al * a})`; out.stroke(); }
  out.restore();
}

// ---- second cut: the music (beats and loudness measured from the master), light that travels, and a view for every scene ----
const BEATS = [5.76,6.29,6.83,7.38,7.94,8.52,9.1,9.66,10.22,10.91,11.49,12.05,12.61,13.17,13.75,14.3,14.86,15.44,16.0,16.56,17.14,17.69,18.25,18.83,19.39,19.97,20.53,21.08,21.66,22.22,22.78,23.29,23.8,24.43,25.01,25.59,26.15,26.7,27.26,27.82,28.4,28.95,29.51,30.07,30.63,31.18,31.77,32.3,32.88,33.46,34.02,34.58,35.13,35.69,36.25,36.83,37.38,37.94,38.5,39.06,39.64,40.19,40.75,41.35,41.96,42.52,43.0,43.51,44.07,44.63,45.19,45.74,46.3,46.84,47.39,47.95,48.51,49.06,49.62,50.18,50.74,51.29,51.83,52.38,52.97,53.5,54.06,54.61,55.17,55.73,56.28,56.84,57.4,57.93,58.49,59.02,59.56,60.12,60.7,61.25,61.81,62.37,62.9,63.46,64.02,64.58,65.13,65.67,66.22,66.78,67.31,67.87,68.43,68.99,69.54,70.08,70.64,71.17,71.73,72.28,72.84,73.38,73.93,74.49,75.05,75.58,76.11,76.67,77.23,77.79,78.34,78.88,79.44,79.97,80.53,81.08,81.64,82.17,82.73,83.29,83.85,84.38,84.94,85.47,86.03,86.59,87.12,87.68,88.24,88.77,89.33,89.91,90.47,91.02,91.58,92.16,92.72,93.3,93.86,94.44,94.99,95.48,96.06,96.62,97.18,97.73,98.29,98.82,99.38,99.94,100.5,101.03,101.59,102.14,102.68,103.24,103.79,104.33,104.89,105.44,106.0,106.53,107.09,107.65,108.2,108.74,109.3,109.83,110.39,110.94,111.5,112.04,112.57,113.1,113.64,114.15,114.71,115.26,115.84,116.4,116.96,117.49,118.05,118.58,119.12,119.68,120.23,120.77,121.3,121.86,122.42,122.97,123.51,124.06,124.6,125.16,125.71,126.25,126.8,127.34,127.9,128.45,128.99,129.54,130.1,130.63,131.19,131.73,132.28,132.82,133.38,133.93,134.47,135.02,135.58,136.12,136.65,137.21,137.76,138.3,138.85,139.41,139.95,140.5,141.04,141.59,142.13,142.69,143.22,143.78,144.31,144.87,145.4,145.96,146.52,147.05,147.61,148.14,148.7,149.24,149.79,150.33,150.88,151.42,151.97,152.51,153.07,153.6,154.13,154.72,155.27,155.85,156.43,157.01,157.62,158.2,158.75,159.27,159.85,160.45,161.03,161.61,162.17,162.68,163.19,163.79,164.35,164.91,165.58,166.16,166.74,167.32,167.9,168.46,169.02,169.57,170.16,170.69,171.27,171.87,172.48,173.01,173.59,174.1,174.66,175.22,175.78,176.33,176.89,177.42,177.98,178.54,179.07,179.63,180.19,180.74,181.23,181.84,182.28,182.79,183.37,183.95,184.57,185.13,185.69,186.25,186.78,187.34,187.87,188.43,188.99,189.52,190.08,190.61,191.17,191.7,192.26,192.82,193.35,193.91,194.44,195.0,195.53,196.09,196.63,197.16,197.72,198.28,198.81,199.37,199.92,200.46,201.01,201.55,202.11,202.64,203.2,203.73,204.29,204.82,205.38,205.91,206.47,207.01,207.56,208.1,208.66,209.19,209.75,210.28,210.84,211.37,211.93,212.46,213.02,213.58,214.11,214.69,215.27,215.83,216.39,216.94,217.5,218.06,218.62,219.17,219.73,220.31,220.87,221.43,221.98,222.54,223.12,223.66,224.21,224.79,225.35,225.91,226.46,227.02,227.58,228.16,228.72,229.27,229.83,230.39,230.97,231.53,232.08,232.64,233.2,233.78,234.36,234.94,235.52,236.1,236.66,237.24,237.8,238.35,238.93,239.51,240.07,240.65,241.28,241.81,242.37,242.9,243.44,243.97,244.48,245.02,245.57,246.18,246.76,247.34,247.92,248.52,249.13,249.66,250.22,250.78,251.33,251.89,252.47,253.05,253.63,254.19,254.72,255.3,255.88,256.46,257.05,257.65,258.18,258.76,259.34,259.95,260.55,261.13,261.69,262.25,262.8,263.36,263.92,264.48,265.06,265.61,266.17,266.73,267.29,267.84,268.4,268.98,269.54,270.1,270.65,271.21,271.77,272.3,272.81,273.3,273.79,274.32,274.83];
const LOUD = [-29,-19,-24,-30,-17,-17,-22,-29,-23,-18,-14,-10,-12,-12,-12,-9,-11,-15,-10,-9,-8,-7,-8,-14,-15,-14,-19,-10,-12,-11,-19,-14,-11,-14,-10,-11,-11,-12,-12,-13,-12,-12,-11,-9,-12,-10,-9,-9,-13,-10,-11,-10,-10,-12,-8,-11,-9,-11,-10,-15,-12,-10,-9,-8,-9,-9,-11,-8,-8,-9,-10,-8,-9,-8,-9,-12,-8,-8,-8,-7,-8,-7,-7,-8,-8,-8,-8,-8,-8,-7,-11,-13,-13,-11,-17,-15,-7,-12,-7,-9,-8,-10,-9,-10,-8,-9,-13,-8,-9,-9,-11,-12,-21,-15,-16,-18,-20,-17,-16,-18,-10,-11,-9,-10,-8,-8,-7,-10,-10,-7,-6,-8,-10,-8,-8,-7,-10,-9,-7,-7,-8,-10,-7,-8,-8,-10,-7,-6,-7,-10,-9,-8,-7,-8,-10,-10,-15,-24,-19,-14,-16,-23,-21,-17,-23,-23,-25,-14,-22,-19,-18,-25,-23,-26,-19,-9,-13,-14,-8,-8,-11,-15,-9,-13,-10,-8,-8,-8,-6,-8,-8,-6,-6,-7,-8,-7,-7,-6,-6,-6,-6,-6,-7,-7,-7,-7,-6,-7,-8,-7,-6,-6,-7,-18,-13,-15,-13,-20,-14,-12,-15,-15,-14,-12,-12,-18,-12,-9,-17,-13,-9,-12,-13,-16,-20,-34,-28,-13,-18,-24,-21,-22,-18,-22,-13,-17,-17,-14,-21,-14,-15,-20,-21,-30,-19,-26,-33,-24,-20,-22,-13,-9,-8,-10,-5,-8,-16,-6,-7,-4,-6,-5,-17,-28,-18,-23]; // dB, one value a second
const beatAt = ts => { if (ts < BEATS[0]) return -1; let a = 0, b = BEATS.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (BEATS[m] <= ts) a = m; else b = m; } return BEATS[b] <= ts ? b : a; };
const beatPulse = (ts, d = 0.14) => { const i = beatAt(ts); return i < 0 ? 0 : Math.exp(-(ts - BEATS[i]) / d); };
const loudAt = ts => { const i = clamp(Math.floor(ts), 0, LOUD.length - 2), v = lerp(LOUD[i], LOUD[i + 1], clamp(ts - i)); return clamp((v + 26) / 20); }; // 0 quiet .. 1 as loud as the song gets
const TW = 6; // width of the primary line when it travels alone between compositions (it was a hairline in the first cut)
// monotone cubic through keys [[t, v], ...]: every camera move eases in and out and never overshoots
function pchip(K, m0 = null) {
  const n = K.length, h = [], d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) { h.push(K[i + 1][0] - K[i][0]); d.push((K[i + 1][1] - K[i][1]) / h[i]); }
  m[0] = m0 === null ? d[0] : m0; m[n - 1] = 0;
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (h[i - 1] + h[i]) * 3 / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]);
  return t => { if (t <= K[0][0]) return K[0][1]; if (t >= K[n - 1][0]) return K[n - 1][1]; let i = 0; while (t > K[i + 1][0]) i++; const x = (t - K[i][0]) / h[i], x2 = x * x, x3 = x2 * x;
    return (2 * x3 - 3 * x2 + 1) * K[i][1] + (x3 - 2 * x2 + x) * h[i] * m[i] + (-2 * x3 + 3 * x2) * K[i + 1][1] + (x3 - x2) * h[i] * m[i + 1]; };
}
// the light is never still: its direction drifts slowly, so the glint walks along every curve
const azDrift = ts => 0.3 * Math.sin(ts * 0.21 + 0.4) + 0.12 * Math.sin(ts * 0.53 + 1.7);
// raking light: every eight seconds a soft band of light crosses the plate (one in four is strong; the strong ones fall
// where the line travels alone). -> { f(x, y): added light at a design point, paint(out): the same band on the plate, a }
function rake(ts, { amp = 1, width = 250, ang = 0.42, cross = 3.2 } = {}) {
  const n = Math.floor((ts + 3.5) / 8), u = (ts + 3.5 - 8 * n) / cross, c = Math.cos(ang), s = Math.sin(ang), p = lerp(-520, 2720, u);
  const a = u < 1 ? amp * [1, 0.55, 0.8, 0.4][((n % 4) + 4) % 4] * Math.sqrt(Math.sin(Math.PI * u)) : 0;
  const f = a > 0.002 ? (x, y) => { const q = ((x * c + y * s) - p) / width; return a * Math.exp(-q * q); } : () => 0;
  const paint = (out, k = 0.06) => { if (a <= 0.002) return; out.save(); out.globalCompositeOperation = 'screen'; const e = 2.2 * width, g = out.createLinearGradient(c * (p - e), s * (p - e), c * (p + e), s * (p + e));
    for (let i = 0; i <= 10; i++) { const q = (i / 10 - 0.5) * 4.4; g.addColorStop(i / 10, `rgba(255,224,168,${(k * a * Math.exp(-q * q)).toFixed(4)})`); } out.fillStyle = g; out.fillRect(0, 0, DW, DH); out.restore(); };
  return { f, paint, a };
}
// the camera every scene shares where the line travels alone between two compositions: close, oblique, shallow focus,
// so the line is a landscape and not a hairline
const handCam = ts => ({ tilt: 0.05, yaw: 0.3, roll: 0.015, zoom: 1.6, cx: 960 + 50 * Math.sin(ts * 0.33), cy: 548, focus: 0, range: 520, maxBlur: 11 });
// and the light they share there: across the line, so it shines along its whole length
const azHand = ts => -1.35 + 0.5 * azDrift(ts), HAND = { glintLo: 0.3, glintHi: 1.75, specCol: [255, 232, 180], bloom: [0.36, 0.42] };
// circular box smoothing of a closed polyline
function smoothClosed(pts, r) { const n = pts.length, out = new Array(n); let sx = 0, sy = 0; for (let k = -r; k <= r; k++) { const p = pts[((k % n) + n) % n]; sx += p[0]; sy += p[1]; } for (let i = 0; i < n; i++) { out[i] = [sx / (2 * r + 1), sy / (2 * r + 1)]; const a = pts[(((i - r) % n) + n) % n], b = pts[(i + r + 1) % n]; sx += b[0] - a[0]; sy += b[1] - a[1]; } return out; }
const camMix = (a, b, w) => { const o = { ...a }; for (const k in b) o[k] = typeof a[k] === 'number' && typeof b[k] === 'number' ? lerp(a[k], b[k], w) : (k in a ? a[k] : b[k]); return o; };
// a layer drawn through a view: V.z = magnification, (V.cx, V.cy) = the design point at the centre of the frame
function mkV(V) { const [c, x] = mk(); x.setTransform(S * V.z, 0, 0, S * V.z, S * (960 - V.cx * V.z), S * (540 - V.cy * V.z)); return [c, x]; }
const viewX = (V, p) => [(p[0] - V.cx) * V.z + 960, (p[1] - V.cy) * V.z + 540];
// low relief for the camera's parallax: the alpha of a canvas blurred into a smooth hill. -> (x, y) design units -> height
function heightField(canvas, { blur = 28, gain = 70, q = 4, dh = DH } = {}) { // dh: how many design units tall the canvas is
  const w = Math.ceil(DW / q), h = Math.ceil(dh / q), [c, x] = mk(w, h); x.drawImage(canvas, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data; let f = new Float32Array(w * h); for (let i = 0; i < w * h; i++) f[i] = d[i * 4 + 3] / 255;
  const r = Math.max(1, Math.round(blur / q * 0.62)); f = boxBlurF(boxBlurF(boxBlurF(f, w, h, r), w, h, r), w, h, r);
  return (px, py) => { const gx = px / q - 0.5, gy = py / q - 0.5; if (!(gx >= 0 && gy >= 0 && gx < w - 1 && gy < h - 1)) return 0; const ix = gx | 0, iy = gy | 0, fx = gx - ix, fy = gy - iy, i = iy * w + ix; return gain * ((f[i] * (1 - fx) + f[i + 1] * fx) * (1 - fy) + (f[i + w] * (1 - fx) + f[i + w + 1] * fx) * fy); };
}
// her bust drawn 1780 design units tall (the first cut never looked below 1080): the upper picture as it always was, the
// lower one drawn again 700 lower and joined across a soft seam at her shoulders. -> a canvas W x round(1780 S)
const BUST_H = 1780;
function tallBust(ox = 1120, oy = 436, sc = 1.72, rot = -0.12, opts = {}) {
  const [h, hx] = mkD(); drawBust(hx, bustShape2(ox, oy, sc, rot), opts);
  const [h2, hx2] = mkD(); drawBust(hx2, bustShape2(ox, oy - 700, sc, rot), opts);
  hx2.globalCompositeOperation = 'destination-in'; const g = hx2.createLinearGradient(0, 150, 0, 200); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, '#000'); hx2.fillStyle = g; hx2.fillRect(0, 0, DW, DH);
  const [t, tx] = mk(W, Math.round(BUST_H * S)); tx.drawImage(h, 0, 0); tx.drawImage(h2, 0, Math.round(700 * S)); return t;
}
// the plate's own surface: fine tooling scratches and pits that travel with the view, so the eye can feel the camera move
// over the metal even where there is only one line. V = { z, cx, cy } as for mkV; a = strength
let _gtile = null; const GT = 1024, GD = 1500; // tile pixels, and the design units one tile covers
function groundTile() {
  if (_gtile) return _gtile; const [c, x] = mk(GT, GT), r = rng(77), wrap = fn => { for (const ox of [-GT, 0, GT]) for (const oy of [-GT, 0, GT]) { x.save(); x.translate(ox, oy); fn(); x.restore(); } };
  x.lineCap = 'round';
  for (let i = 0; i < 170; i++) { const px = r() * GT, py = r() * GT, a = (r() - 0.5) * 0.3 + (r() < 0.12 ? 0.9 + r() : 0), l = 14 + 110 * r() * r(), al = 0.03 + 0.11 * r() * r(), w = 0.45 + 0.7 * r() * r(); wrap(() => { x.strokeStyle = `rgba(222,196,152,${al.toFixed(3)})`; x.lineWidth = w; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); }); }
  for (let i = 0; i < 620; i++) { const px = r() * GT, py = r() * GT, rad = 0.35 + 1.1 * r() * r(), al = 0.05 + 0.24 * r() * r(); wrap(() => { x.fillStyle = `rgba(230,204,160,${al.toFixed(3)})`; x.beginPath(); x.arc(px, py, rad, 0, TAU); x.fill(); }); }
  _gtile = c; return c;
}
function ground(out, V, a = 1, pool = [960, 540, 1250], Vp = null) { // Vp: the view half a frame earlier; the surface is smeared between the two (a shutter), so fast travel streaks instead of strobing
  if (!(a > 0.004)) return; const [c, x] = mk(), pat = x.createPattern(groundTile(), 'repeat');
  const d = Vp ? Math.hypot((V.cx - Vp.cx) * V.z, (V.cy - Vp.cy) * V.z) + 600 * Math.abs(Math.log(V.z / Vp.z)) : 0, n = clamp(Math.ceil(d / 5), 1, 10);
  for (let i = 0; i < n; i++) { const u = n > 1 ? i / (n - 1) : 1, z = Vp ? lerp(Vp.z, V.z, u) : V.z, vx = Vp ? lerp(Vp.cx, V.cx, u) : V.cx, vy = Vp ? lerp(Vp.cy, V.cy, u) : V.cy, k = S * z * GD / GT;
    pat.setTransform(new DOMMatrix([k, 0, 0, k, S * (960 - vx * z), S * (540 - vy * z)])); x.globalAlpha = 1 / n; x.globalCompositeOperation = 'lighter'; x.fillStyle = pat; x.fillRect(0, 0, W, H); }
  x.globalAlpha = 1;
  x.globalCompositeOperation = 'destination-in'; const g = x.createRadialGradient(pool[0] * S, pool[1] * S, 0, pool[0] * S, pool[1] * S, pool[2] * S); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(0.55, 'rgba(0,0,0,0.6)'); g.addColorStop(1, 'rgba(0,0,0,0.12)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'lighter'; out.globalAlpha = Math.min(1, a); out.drawImage(c, 0, 0); out.restore();
}
// the specimen plate of the build and the first seconds of the final chorus share one lens (a slow push toward her
// outline, the plate turned a little) and one width for the gold line while it is her outline
const BW0 = 4.6;
const buildLens = ts => { const b = smooth(174.9, 178, ts), tl = 0.05 * b, yw = (-0.045 + 0.012 * Math.sin(ts * 0.5)) * b; return { tilt: tl, yaw: yw, roll: 0, zoom: (1 + (0.03 + 0.9 * Math.abs(tl) + 0.62 * Math.abs(yw)) * b) * (1 + 0.06 * smooth(175, 184.5, ts)), cx: 960, cy: 540, focus: 0, range: 460, maxBlur: 9 }; };
