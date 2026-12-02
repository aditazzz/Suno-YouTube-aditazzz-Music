// Colour for the fourth cut, after the references she sent on Nov 29: her canvas (a head overflowing with pattern), the
// layered petals, and the video where everything opens out of the thing before it. Nothing here is copied from them:
// the film keeps its own hand. Colour is laid as enamel in cells, and every cell is closed by the gold line (cloisonne).
const PETALS = ['#2B56A6', '#2A8CA6', '#58AE7E', '#E8C65C', '#F0885C', '#E76C8E', '#F7E7CB']; // from the heart out: blue, teal, green, yellow, coral, pink, cream
const WING = ['#0B0A0E', '#F6EAD2', '#A9CCEA', '#F08A3C'], VIOLET = '#8C78C8', WIRE = '#E9C582';
// after she re-sent the canvas ("I'm kind of obsessed with this"): saturated colour, laid in patches between engraved, uncoloured ones
const JEWEL = ['#E0218A', '#14B8C4', '#2A4FD0', '#7A3FD0', '#A6D12E', '#F28A1E', '#F4C92E', '#E23A2E', '#0FA37F'], IVORY = '#F4EAD2', INKCELL = '#0D0B12';
const hx = c => c[0] === '#' ? [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)] : c.match(/[\d.]+/g).slice(0, 3).map(Number);
const rgba = (c, a = 1) => { const [r, g, b] = hx(c); return `rgba(${r},${g},${b},${a})`; };
const circlePts = (x, y, r, n = 28) => { const p = []; for (let i = 0; i < n; i++) p.push([x + Math.cos(i / n * TAU) * r, y + Math.sin(i / n * TAU) * r]); return p; };
// a petal: a point at its base, fullest past the middle, a soft point at the tip
function petalPts(x, y, ang, len, wid, n = 14) {
  const c = Math.cos(ang), s = Math.sin(ang), h = u => wid * len * Math.pow(Math.sin(Math.PI * Math.pow(u, 1.4)), 0.8), pts = [];
  for (let i = 0; i <= n; i++) pts.push([i / n * len, -h(i / n)]); for (let i = n - 1; i >= 1; i--) pts.push([i / n * len, h(i / n)]);
  return pts.map(([px, py]) => [x + px * c - py * s, y + px * s + py * c]);
}
// The painter: a colour layer and a wire layer. A new cell hides the wires it covers, so things can be laid over one another.
function cloisonne() {
  const [cc, cx] = mkD(), [lc, lx] = mkD(); lx.lineJoin = 'round'; lx.lineCap = 'round'; cx.lineJoin = 'round'; cx.lineCap = 'round';
  return {
    cc, cx, lc, lx,
    cell(pts, c0, c1, axis, { a = 1, wire = 1.5, wcol = WIRE, shadow = 0.5, veins = null, engrave = null } = {}) {
      const p = polyPath(pts);
      lx.save(); lx.globalCompositeOperation = 'destination-out'; lx.globalAlpha = clamp(a * 1.3); lx.fill(p); lx.restore();
      const g = cx.createLinearGradient(axis[0], axis[1], axis[2], axis[3]); g.addColorStop(0, c0); g.addColorStop(1, c1);
      cx.save(); cx.globalAlpha = a; if (shadow) { cx.shadowColor = `rgba(0,0,0,${shadow})`; cx.shadowBlur = 7 * S; cx.shadowOffsetX = 1.5 * S; cx.shadowOffsetY = 2.5 * S; } cx.fillStyle = g; cx.fill(p); cx.restore();
      if (veins) { cx.save(); cx.clip(p); cx.globalAlpha = a; veins(cx); cx.restore(); }
      if (engrave) { lx.save(); lx.clip(p); lx.globalAlpha = a; lx.strokeStyle = wcol; lx.fillStyle = wcol; engrave(lx); lx.restore(); }
      if (wire) { lx.save(); lx.globalAlpha = a; lx.strokeStyle = wcol; lx.lineWidth = wire; lx.stroke(p); lx.restore(); }
    },
    line(pts, col = WIRE, a = 1) { ribbon(lx, pts, col, a); },
    flush(out, L = [0.8, -0.38, 0.5], { glow = [0.3, 0.2], edge = 0.5, relief: ro = {}, inlay: io = {} } = {}) {
      if (edge) { // enamel sits a little lower than its wire: a soft dark edge inside every cell
        const [sc, sx] = mk(); sx.drawImage(lc, 0, 0); sx.globalCompositeOperation = 'source-in'; sx.fillStyle = '#000'; sx.fillRect(0, 0, W, H);
        cx.save(); cx.setTransform(1, 0, 0, 1, 0, 0); cx.globalCompositeOperation = 'source-atop'; cx.filter = `blur(${2.6 * S}px)`; cx.globalAlpha = edge; cx.drawImage(sc, 0, 0); cx.drawImage(sc, 0, 0); cx.restore(); }
      out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(cc, 0, 0); out.globalCompositeOperation = 'lighter';
      out.filter = `blur(${22 * S}px)`; out.globalAlpha = glow[0]; out.drawImage(cc, 0, 0); out.filter = `blur(${6 * S}px)`; out.globalAlpha = glow[1]; out.drawImage(cc, 0, 0); out.restore();
      const az = Math.atan2(L[1], L[0]); inlay(out, lc, relief(lc, { az, glintLo: 0.5, glintHi: 1.5, ...ro }), { bloom: [0.2, 0.26], shadow: 0.6, az, ...io });
    },
  };
}
// one petal as a cell, with three engraved veins
function petalCell(P, x, y, ang, len, wid, col, o = {}) {
  const c = Math.cos(ang), s = Math.sin(ang), at = (u, v) => [x + c * len * u - s * wid * len * v, y + s * len * u + c * wid * len * v];
  P.cell(petalPts(x, y, ang, len, wid), mix(col, '#07060A', o.dark ?? 0.5), mix(col, '#FFFFFF', o.light ?? 0.22), [x, y, x + c * len, y + s * len], { ...o, veins: q => {
    q.strokeStyle = rgba(mix(col, '#FFFFFF', 0.6), 0.5); q.lineWidth = Math.max(0.5, len * 0.012); q.beginPath();
    for (const v of [-0.55, 0, 0.55]) { const a = at(0.1, 0), m = at(0.5, v * 0.9), b = at(0.93, v * 0.5); q.moveTo(a[0], a[1]); q.quadraticCurveTo(m[0], m[1], b[0], b[1]); } q.stroke(); } });
}
// rings of petals laid from the outside in, each ring a step along the palette: the thing that opens
function mandala(P, x, y, R, { rings = 7, rot = 0, cols = PETALS, a = 1, open = 1 } = {}) {
  for (let k = rings - 1; k >= 0; k--) {
    const u = rings > 1 ? k / (rings - 1) : 0, rb = R * (0.05 + 0.6 * Math.pow(u, 1.05)) * open, len = R * (0.3 + 0.1 * u), n = Math.round(6 + 10 * u), wid = clamp(Math.PI * (rb + 0.6 * len) / n / len * 0.98, 0.16, 0.6);
    const ci = Math.min(cols.length - 1, Math.round(u * (cols.length - 1))), col = cols[ci];
    for (let j = 0; j < n; j++) { const an = rot + (j + (k % 2 ? 0.5 : 0)) / n * TAU; petalCell(P, x + Math.cos(an) * rb, y + Math.sin(an) * rb, an, len, wid, col, { a, light: ci === cols.length - 1 ? 0.05 : 0.22 }); }
  }
  P.cell(circlePts(x, y, R * 0.075), '#FFF6DC', '#F3C96A', [x, y - R * 0.07, x, y + R * 0.07], { a, wire: 1.8 });
  for (let j = 0; j < 8; j++) { const an = rot + j / 8 * TAU; P.line([[x + Math.cos(an) * R * 0.02, y + Math.sin(an) * R * 0.02, 1.2], [x + Math.cos(an) * R * 0.06, y + Math.sin(an) * R * 0.06, 0.4]], '#8A5A22', a); }
}
// the eye of a wing: cream, orange, pale blue, and a dark heart with a point of light
function eyeSpot(P, x, y, r, { a = 1, rot = 0 } = {}) {
  const sc = []; for (let i = 0; i < 40; i++) { const an = i / 40 * TAU + rot, rr = r * (1 + 0.05 * Math.sin(an * 10)); sc.push([x + Math.cos(an) * rr, y + Math.sin(an) * rr]); }
  P.cell(sc, '#FFF3DC', '#E8D2A6', [x, y - r, x, y + r], { a, wire: 1.4 });
  P.cell(circlePts(x, y, r * 0.74), '#F7A04A', '#E0652E', [x, y - r, x, y + r], { a, wire: 1.1, shadow: 0 });
  P.cell(circlePts(x, y, r * 0.52), '#B9DAF2', '#6FA2D8', [x, y - r * 0.5, x, y + r * 0.5], { a, wire: 1.1, shadow: 0 });
  P.cell(circlePts(x, y, r * 0.3), '#15131C', '#050408', [x, y - r * 0.3, x, y + r * 0.3], { a, wire: 1.0, shadow: 0 });
  P.cell(circlePts(x - r * 0.09, y - r * 0.1, r * 0.07, 10), '#FFFFFF', '#FFF2D0', [x, y, x, y + 1], { a, wire: 0, shadow: 0 });
}
// The river: everything between an inner and an outer curve (matched point for point), split into K bands that flow
// side by side. kv runs across (0..K), t along (0..1). Each band carries one pattern, closed by the hair lines themselves.
function river(IN, OUT, splits, { per = 22, wob = 0.008, wave = 0.045, freq = 21, lag = 0.3, ph = 0 } = {}) {
  const K = splits.length - 1, a = crSample(IN, per), b = crSample(OUT, per), n = a.length - 1;
  const frac = kv => { const q = clamp(kv, 0, K), i = Math.min(K - 1, q | 0); return lerp(splits[i], splits[i + 1], q - i) + (kv - q) / K; };
  const pt = (kv, t) => { const x = clamp(t) * n, i = Math.min(n - 1, x | 0), f = x - i, w = frac(kv) + (wob * Math.sin(t * 9 + kv * 1.3) + wave * Math.sin(t * freq + kv * lag + ph) * smooth(0.1, 0.5, t)) * t; return [lerp(lerp(a[i][0], b[i][0], w), lerp(a[i + 1][0], b[i + 1][0], w), f), lerp(lerp(a[i][1], b[i][1], w), lerp(a[i + 1][1], b[i + 1][1], w), f)]; };
  const e = 0.002, speed = (kv, t) => { const p = pt(kv, t - e), q = pt(kv, t + e); return Math.hypot(q[0] - p[0], q[1] - p[1]) / (2 * e); };
  const dir = (kv, t) => { const p = pt(kv, t - e), q = pt(kv, t + e); return Math.atan2(q[1] - p[1], q[0] - p[0]); };
  const width = (k, t) => { const p = pt(k, t), q = pt(k + 1, t); return Math.hypot(q[0] - p[0], q[1] - p[1]); };
  return { pt, speed, dir, width, K };
}
function bandTiles(P, R, k, { t0 = 0.14, t1 = 1, rows = 3, cols = ['#2B56A6', '#2A8CA6', '#A9CCEA', '#F7E7CB'], seed = 1, fade = 0.12, gap = 2.2, check = false, ink = 0, long = 1.15 } = {}) {
  const r = rng(seed); let t = t0, i = 0;
  while (t < t1) { const wd = R.width(k, t), h = wd / rows, sp = R.speed(k + 0.5, t), dt = h * long / sp, a = smooth(t0, t0 + fade, t + dt / 2), g = gap / wd, gt = gap / sp / 2;
    for (let j = 0; j < rows; j++) { const o = (!check && (j & 1)) ? dt / 2 : 0, ta = t + o + gt, tb = t + o + dt - gt, va = k + j / rows + g, vb = k + (j + 1) / rows - g, col = check ? cols[(i + j) % cols.length] : cols[(r() * cols.length) | 0], q = [R.pt(va, ta), R.pt(vb, ta), R.pt(vb, tb), R.pt(va, tb)], isInk = !check && r() < ink;
      if (tb > t1 + 0.02) continue; if (isInk || col === INKCELL) inkTile(P, q, (r() * 5) | 0, { a, plain: col === INKCELL && check }); else P.cell(q, mix(col, '#07060A', 0.4), mix(col, '#FFFFFF', 0.16), [q[0][0], q[0][1], q[2][0], q[2][1]], { a, wire: 1.1, shadow: 0.3 }); }
    t += dt; i++; }
}
function bandScales(P, R, k, { t0 = 0.14, t1 = 1, rows = 2, cols = ['#F0885C', '#E76C8E', '#F7E7CB'], seed = 2, fade = 0.12 } = {}) {
  const r = rng(seed), cells = []; let t = t0;
  while (t < t1) { const wd = R.width(k, t), h = wd / rows, sp = R.speed(k + 0.5, t), dt = h * 0.95 / sp;
    for (let j = 0; j < rows; j++) { const tt = t + ((j & 1) ? dt / 2 : 0); if (tt < t1) cells.push([tt, j, h, sp, cols[(r() * cols.length) | 0]]); } t += dt; }
  cells.sort((p, q) => q[0] - p[0]); // laid from the far end back toward her, like shingles
  for (const [tt, j, h, sp, col] of cells) { const v = k + (j + 0.5) / rows, p = R.pt(v, tt), len = h * 1.9; petalCell(P, p[0], p[1], R.dir(v, tt), len, h * 0.5 / len * 1.04, col, { a: smooth(t0, t0 + fade, tt), wire: 1.2, shadow: 0.45 }); }
}
function bandEyes(P, R, k, { t0 = 0.16, t1 = 1, fade = 0.12, fill = 0.44, gap = 2.2 } = {}) {
  let t = t0 + 0.02, i = 0;
  while (t < t1) { const wd = R.width(k, t), sp = R.speed(k + 0.5, t), rr = wd * fill, dt = (2 * rr + wd * gap) / sp, tc = t + rr / sp; if (tc > t1) break; const p = R.pt(k + 0.5, tc), a = smooth(t0, t0 + fade, tc);
    eyeSpot(P, p[0], p[1], rr, { a, rot: i });
    for (let j = 1; j <= 5; j++) { const tq = tc + (rr + wd * gap * j / 6 + wd * 0.1) / sp, q = R.pt(k + 0.5 + 0.16 * Math.sin(j * 1.9 + i), tq), rb = wd * (0.05 + 0.05 * ((j * 7 + i) % 3)); P.cell(circlePts(q[0], q[1], rb, 12), ['#F7A04A', '#B9DAF2', '#FFF3DC'][(j + i) % 3], ['#E0652E', '#6FA2D8', '#E8D2A6'][(j + i) % 3], [q[0], q[1] - rb, q[0], q[1] + rb], { a: smooth(t0, t0 + fade, tq), wire: 0.9, shadow: 0.2 }); }
    t += dt; i++; }
}
function bandVine(P, R, k, { t0 = 0.12, t1 = 1, cols = ['#58AE7E', '#2A8CA6', '#8FCB8A'], seed = 3, fade = 0.12 } = {}) {
  const r = rng(seed), stem = [], N = 400; let ph = 0, tp = t0;
  for (let i = 0; i <= N; i++) { const t = lerp(t0, t1, i / N), wd = R.width(k, t), sp = R.speed(k + 0.5, t); ph += (t - tp) * sp / (wd * 1.5) * TAU; tp = t; const v = k + 0.5 + 0.2 * Math.sin(ph), p = R.pt(v, t); stem.push([p[0], p[1], 2.3 * smooth(t0, t0 + fade, t) * (0.7 + 0.3 * Math.sin(Math.PI * i / N)), t, ph, wd]); }
  let next = Math.PI / 2;
  for (let i = 2; i < N - 2; i++) { const [x, y, , t, p, wd] = stem[i]; if (p < next) continue; next += Math.PI; const sg = Math.sin(p) > 0 ? 1 : -1, an = Math.atan2(stem[i + 2][1] - stem[i - 2][1], stem[i + 2][0] - stem[i - 2][0]) + sg * 0.75, len = wd * 0.5;
    petalCell(P, x, y, an, len, 0.3, cols[(r() * cols.length) | 0], { a: smooth(t0, t0 + fade, t), wire: 1.2, shadow: 0.4 });
    const b = [x - Math.cos(an) * wd * 0.2 + Math.cos(an - sg * 1.5) * wd * 0.1, y - Math.sin(an) * wd * 0.2 + Math.sin(an - sg * 1.5) * wd * 0.1]; P.cell(circlePts(b[0], b[1], wd * 0.055, 12), '#F6A27A', '#E0563E', [b[0], b[1] - 4, b[0], b[1] + 4], { a: smooth(t0, t0 + fade, t), wire: 0.9, shadow: 0.2 }); }
  P.line(stem.map(p => [p[0], p[1], p[2]]), WIRE);
}
function bandBeads(P, R, k, { t0 = 0.14, t1 = 1, rows = 2, cols = PETALS, seed = 5, fade = 0.12 } = {}) {
  const r = rng(seed); let t = t0;
  while (t < t1) { const wd = R.width(k, t), h = wd / rows, sp = R.speed(k + 0.5, t), dt = h / sp;
    for (let j = 0; j < rows; j++) { const tt = t + ((j & 1) ? dt / 2 : 0) + (r() - 0.5) * dt * 0.2, v = k + (j + 0.5) / rows + (r() - 0.5) * 0.08, rr = h * (0.16 + 0.26 * r()), col = cols[(r() * cols.length) | 0]; if (tt > t1) continue; const p = R.pt(v, tt);
      P.cell(circlePts(p[0], p[1], rr, 18), mix(col, '#FFFFFF', 0.3), mix(col, '#07060A', 0.35), [p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], { a: smooth(t0, t0 + fade, tt), wire: 1.0, shadow: 0.4 }); }
    t += dt; }
}
// the hair itself: strands between the bands for the whole length, and fine lines inside each band that run on until that band's colour comes in
function riverHair(P, R, { starts = null, seed = 7, w = 2.2, cols = ['#FFF0C4', '#D2A050'], inner = 7, N = 420, body = '#6E4C22', part = 'all', plain = [] } = {}) {
  const r = rng(seed), cx = P.cx, st = k => plain.includes(k) ? 1.2 : (starts ? starts[k] : 0.14);
  if (part !== 'edges') for (let k = 0; k < R.K; k++) { const tc = st(k), full = tc > 1;
    if (body) for (let i = 0; i < 70; i++) { const te = Math.min(1, tc + 0.1), ta = lerp(0, te, i / 70), tb = lerp(0, te, (i + 1.4) / 70), a = (full ? 0.5 : 0.8) * (1 - smooth(tc - 0.08, tc + 0.1, ta)); if (a < 0.01) continue; cx.save(); cx.globalAlpha = a; cx.fillStyle = body; cx.fill(polyPath([R.pt(k, ta), R.pt(k + 1, ta), R.pt(k + 1, tb), R.pt(k, tb)])); cx.restore(); }
    for (let j = 0; j < inner; j++) { const v = k + (j + 0.5) / inner, te = Math.min(1, tc + 0.02 + 0.12 * r()), pts = [], M = Math.round(60 + 300 * te); for (let i = 0; i <= M; i++) { const u = i / M, p = R.pt(v + 0.05 * Math.sin(u * te * 30 + j * 2 + k), u * te); pts.push([p[0], p[1], 1.9 * (0.45 + 0.55 * Math.sin(Math.PI * Math.pow(u, 0.5))) * (1 - (full ? 0 : smooth(0.75, 1, u) * 0.9))]); } P.line(pts, mix(cols[1], cols[0], r()), 0.75 + 0.25 * r()); } }
  if (part !== 'inner') for (let k = 0; k <= R.K; k++) for (const d of [-0.05, 0, 0.05]) { if ((k === 0 && d < 0) || (k === R.K && d > 0)) continue; const pts = []; for (let i = 0; i <= N; i++) { const t = i / N, p = R.pt(k + d, t); pts.push([p[0], p[1], (d ? 1.3 : w) * (0.8 + 0.2 * Math.sin(t * 20 + k + d * 40))]); } P.line(pts, mix(cols[1], cols[0], 0.3 + 0.6 * hash1(k * 3 + d * 20 + 3)), d ? 0.8 : 1); }
}
// star dust: points of colour that drift off a form. where(i, r) returns [x, y, strength]
function dust(out, n, where, { seed = 8, cols = ['#FFF2D6', '#F6C9A0', '#A9CCEA', '#F0885C', '#E76C8E', '#E8C65C'], rmax = 2.4 } = {}) {
  const r = rng(seed); out.save();
  for (let i = 0; i < n; i++) { const w = where(i, r); if (!w) continue; const [x, y, s] = w, rad = rmax * Math.pow(r(), 2.2) * s + 0.35, col = cols[(r() * cols.length) | 0];
    out.globalCompositeOperation = 'lighter'; const g = out.createRadialGradient(x, y, 0, x, y, rad * 4.5); g.addColorStop(0, rgba(col, 0.32 * s)); g.addColorStop(1, rgba(col, 0)); out.fillStyle = g; out.fillRect(x - rad * 4.5, y - rad * 4.5, rad * 9, rad * 9);
    out.globalCompositeOperation = 'source-over'; out.globalAlpha = clamp(0.5 + 0.5 * s); out.fillStyle = col; out.beginPath(); out.arc(x, y, rad, 0, TAU); out.fill(); }
  out.restore();
}
// A star, drawn the way the film draws everything: a dark disc, a corona of fine engraved strands, and dust.
// lobe(theta) 0..1 says how far the corona reaches in each direction; strands curl as they leave (swirl).
function corona(lx, x, y, R0, { n = 560, len = 420, swirl = 0.8, seed = 4, cols = ['#FFF4DC', '#F8CFA6', '#A9CCEA', '#5F8FCB'], lobe = null, w = 2.0, meander = 0.9, a = 1 } = {}) {
  const r = rng(seed), nz = makeNoise(seed + 1), tips = [];
  for (let i = 0; i < n; i++) {
    const th = (i + r()) / n * TAU, lb = lobe ? lobe(th) : 0.55 + 0.45 * (0.5 + 0.5 * nz(Math.cos(th) * 1.7 + 5, Math.sin(th) * 1.7 + 5)), L = len * lb * (0.25 + 0.75 * Math.pow(r(), 1.3)), steps = Math.max(8, Math.round(L / 5)), pts = []; if (L < 12) continue;
    let px = x + Math.cos(th) * R0 * 1.01, py = y + Math.sin(th) * R0 * 1.01, hue = clamp(0.5 + 0.9 * nz(Math.cos(th) * 1.1 + 9, Math.sin(th) * 1.1 + 2) + (r() - 0.5) * 0.3);
    for (let k = 0; k <= steps; k++) { const u = k / steps, d = Math.hypot(px - x, py - y), rad = Math.atan2(py - y, px - x), dir = rad + swirl * (1 - Math.exp(-(d - R0) / (len * 0.5))) + meander * nz(px * 0.006 + seed, py * 0.006) * u;
      pts.push([px, py, w * (0.25 + 0.75 * Math.pow(1 - u, 0.8)) * (0.4 + 0.6 * smooth(0, 0.08, u))]); px += Math.cos(dir) * 5; py += Math.sin(dir) * 5; }
    const ci = t => { const q = clamp(t * 0.75 + hue * 0.5) * (cols.length - 1), j = Math.min(cols.length - 2, q | 0); return mix(cols[j], cols[j + 1], q - j); };
    for (let k = 0; k < pts.length - 1; k += 14) { const seg = pts.slice(k, k + 15); lx.globalAlpha = 1; ribbon(lx, seg, ci((k + 7) / pts.length), a * (0.55 + 0.45 * r())); }
    tips.push([px, py, lb]);
  }
  return tips;
}
// the disc itself: black, with a thin rim of light
function starDisc(out, lx, x, y, R0, { rim = '#FFF4DC', a = 1 } = {}) {
  out.save(); const g = out.createRadialGradient(x, y, R0 * 0.2, x, y, R0); g.addColorStop(0, `rgba(3,3,6,${a})`); g.addColorStop(1, `rgba(1,1,3,${a})`); out.fillStyle = g; out.beginPath(); out.arc(x, y, R0, 0, TAU); out.fill(); out.restore();
  const ring = []; for (let i = 0; i <= 200; i++) { const t = i / 200 * TAU; ring.push([x + Math.cos(t) * R0, y + Math.sin(t) * R0, 1.6 + 0.8 * Math.sin(t * 3 + 1)]); } ribbon(lx, ring, rim, a);
}
// a figure that is still arriving: whole where `solid(x, y)` is 1, a scatter of its own points where it is less
function arriving(out, draw, solid, { seed = 21, dot = [1.2, 3.6], n = 26000, box = [0, 0, DW, DH] } = {}) {
  const [tc, tx] = mkD(); draw(tx);
  const [mc, mx] = mkD(), r = rng(seed); mx.fillStyle = '#fff';
  const g = 6; for (let yy = box[1]; yy < box[3]; yy += g) for (let xx = box[0]; xx < box[2]; xx += g) { const s = solid(xx + g / 2, yy + g / 2); if (s >= 0.999) mx.fillRect(xx - 0.5, yy - 0.5, g + 1, g + 1); }
  for (let i = 0; i < n; i++) { const xx = lerp(box[0], box[2], r()), yy = lerp(box[1], box[3], r()), s = solid(xx, yy), q = r(); if (s <= 0.001 || s >= 0.999 || q > s * s) continue; mx.beginPath(); mx.arc(xx, yy, lerp(dot[0], dot[1], s * r()), 0, TAU); mx.fill(); }
  tx.save(); tx.setTransform(1, 0, 0, 1, 0, 0); tx.globalCompositeOperation = 'destination-in'; tx.drawImage(mc, 0, 0); tx.restore();
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(tc, 0, 0); out.restore();
}

// ---- ink: cells that carry no colour, only engraving (her canvas is mostly ink line, with colour in bursts) ----
// one dark tile with a small engraved motif. q: its four corners. kind 0..4
function inkTile(P, q, kind = 0, { a = 1, plain = false } = {}) {
  const B = (u, v) => { const p = [lerp(q[0][0], q[3][0], u), lerp(q[0][1], q[3][1], u)], w = [lerp(q[1][0], q[2][0], u), lerp(q[1][1], q[2][1], u)]; return [lerp(p[0], w[0], v), lerp(p[1], w[1], v)]; };
  const seg = (lx, a0, b0) => { lx.beginPath(); lx.moveTo(a0[0], a0[1]); lx.lineTo(b0[0], b0[1]); lx.stroke(); };
  P.cell(q, '#08070C', '#1A1622', [q[0][0], q[0][1], q[2][0], q[2][1]], { a, wire: 1.1, shadow: 0.3, engrave: plain ? null : lx => { lx.lineWidth = 0.9;
    if (kind === 0) for (let c = 0.2; c < 2; c += 0.2) seg(lx, B(c, 0), B(0, c));
    else if (kind === 1) for (let c = -0.8; c < 1; c += 0.2) seg(lx, B(c, 0), B(c + 1, 1));
    else if (kind === 2) for (const rr of [0.3, 0.55, 0.8, 1.05, 1.3]) { lx.beginPath(); for (let i = 0; i <= 12; i++) { const th = i / 12 * Math.PI / 2, p = B(rr * Math.cos(th), rr * Math.sin(th)); i ? lx.lineTo(p[0], p[1]) : lx.moveTo(p[0], p[1]); } lx.stroke(); }
    else if (kind === 3) for (const u of [0.25, 0.5, 0.75]) for (const v of [0.25, 0.5, 0.75]) { const p = B(u, v); lx.beginPath(); lx.arc(p[0], p[1], 1.25, 0, TAU); lx.fill(); }
    else { for (const rr of [0.2, 0.36]) { lx.beginPath(); for (let i = 0; i <= 16; i++) { const th = i / 16 * TAU, p = B(0.5 + rr * Math.cos(th), 0.5 + rr * Math.sin(th)); i ? lx.lineTo(p[0], p[1]) : lx.moveTo(p[0], p[1]); } lx.stroke(); } const p = B(0.5, 0.5); lx.beginPath(); lx.arc(p[0], p[1], 1.2, 0, TAU); lx.fill(); } } });
}
// a dark leaf with its midrib and barbs engraved: a feather, a fern, a quill
function leafInk(P, x, y, ang, len, wid, o = {}) {
  const c = Math.cos(ang), s = Math.sin(ang), at = (u, v) => [x + c * len * u - s * wid * len * v, y + s * len * u + c * wid * len * v];
  P.cell(petalPts(x, y, ang, len, wid), '#08070C', '#1C1824', [x, y, x + c * len, y + s * len], { wire: 1.2, shadow: 0.45, ...o, engrave: lx => { lx.lineWidth = Math.max(0.8, len * 0.014); let a0 = at(0.04, 0), b0 = at(0.96, 0); lx.beginPath(); lx.moveTo(a0[0], a0[1]); lx.lineTo(b0[0], b0[1]); lx.stroke(); lx.lineWidth = Math.max(0.6, len * 0.009);
    const nb = Math.max(5, Math.round(len / 5.5)); for (let i = 1; i < nb; i++) { const u = i / nb; for (const sg of [-1, 1]) { const p0 = at(u, 0), p1 = at(u + 0.16, sg * 1.2); lx.beginPath(); lx.moveTo(p0[0], p0[1]); lx.lineTo(p1[0], p1[1]); lx.stroke(); } } } });
}
// tiles with no colour: engraved motifs in a row
function bandInk(P, R, k, { t0 = 0.14, t1 = 1, rows = 2, seed = 4, fade = 0.03, gap = 2.2, long = 1.1 } = {}) {
  const r = rng(seed); let t = t0, i = 0;
  while (t < t1) { const wd = R.width(k, t), h = wd / rows, sp = R.speed(k + 0.5, t), dt = h * long / sp, a = smooth(t0, t0 + fade, t + dt / 2), g = gap / wd, gt = gap / sp / 2;
    for (let j = 0; j < rows; j++) { const ta = t + gt, tb = t + dt - gt, va = k + j / rows + g, vb = k + (j + 1) / rows - g; if (tb > t1 + 0.02) continue; inkTile(P, [R.pt(va, ta), R.pt(vb, ta), R.pt(vb, tb), R.pt(va, tb)], (i + j * 2 + ((r() * 2) | 0)) % 5, { a }); }
    t += dt; i++; }
}
// engraved feathers lying along the band, each over the one before
function bandFeather(P, R, k, { t0 = 0.14, t1 = 1, fade = 0.06, rows = 1, lenK = 2.6 } = {}) {
  const cells = []; let t = t0;
  while (t < t1) { const wd = R.width(k, t), h = wd / rows, sp = R.speed(k + 0.5, t), dt = h * 1.1 / sp; for (let j = 0; j < rows; j++) { const tt = t + ((j & 1) ? dt / 2 : 0); if (tt + h * lenK * 0.8 / sp < t1 + 0.03) cells.push([tt, j, h]); } t += dt; }
  cells.sort((p, q) => q[0] - p[0]);
  for (const [tt, j, h] of cells) { const v = k + (j + 0.5) / rows, p = R.pt(v, tt), len = h * lenK; leafInk(P, p[0], p[1], R.dir(v, tt), len, h * 0.5 / len * 1.02, { a: smooth(t0, t0 + fade, tt) }); }
}
// the eye of a peacock feather: bronze, green, blue, a dark heart. No glint: it is a marking, not something that looks back
function peacockEye(P, x, y, r, ang = 0, { a = 1 } = {}) {
  const ov = (k, dx = 0) => { const pts = []; for (let i = 0; i < 30; i++) { const th = i / 30 * TAU, px = Math.cos(th) * r * k * 1.25 + dx * r, py = Math.sin(th) * r * k * (1 - 0.12 * Math.cos(th)); pts.push([x + px * Math.cos(ang) - py * Math.sin(ang), y + px * Math.sin(ang) + py * Math.cos(ang)]); } return pts; };
  const ax = [x - r, y - r, x + r, y + r];
  P.cell(ov(1), '#6A4A12', '#D9A93E', ax, { a, wire: 1.3 }); P.cell(ov(0.78, 0.06), '#0B6E55', '#3FD08E', ax, { a, wire: 1.0, shadow: 0 }); P.cell(ov(0.56, 0.14), '#0C6FA0', '#35C8E0', ax, { a, wire: 1.0, shadow: 0 }); P.cell(ov(0.34, 0.24), '#1A1466', '#3B2FC0', ax, { a, wire: 0.9, shadow: 0 }); P.cell(ov(0.15, 0.3), '#07060A', '#120F1C', ax, { a, wire: 0, shadow: 0 });
}
function bandPeacock(P, R, k, { t0 = 0.16, t1 = 1, fade = 0.1, fill = 0.4, gap = 1.5, skip = null } = {}) {
  let t = t0 + 0.01, i = 0;
  while (t < t1) { const wd = R.width(k, t), sp = R.speed(k + 0.5, t), rr = wd * fill, dt = (2.5 * rr + wd * gap) / sp, tc = t + 1.25 * rr / sp; if (tc > t1) break; const p = R.pt(k + 0.5, tc), a = smooth(t0, t0 + fade, tc), an = R.dir(k + 0.5, tc);
    if (skip && skip(p[0], p[1])) { t += dt; i++; continue; } // something else sits here (a flower): no eye under it
    // the barbs of the feather round its eye
    const fan = []; for (let j = -9; j <= 9; j++) { const b = an + Math.PI + j * 0.16, l = rr * (2.3 - 0.07 * j * j * 0.3); fan.push([[p[0], p[1], 1.0], [p[0] + Math.cos(b) * l * 0.6, p[1] + Math.sin(b) * l * 0.6 * 0.9, 0.9], [p[0] + Math.cos(b + 0.1) * l, p[1] + Math.sin(b + 0.1) * l * 0.9, 0.3]]); }
    for (const f of fan) P.line(crSample(f, 6), WIRE, 0.75 * a);
    peacockEye(P, p[0], p[1], rr, an, { a }); t += dt; i++; }
}
// a mandala whose rings take turns: colour, ivory, ink. rings are given from the outside in:
// { r: where the petals' bases sit (fraction of R), len, n, kind: 'col' | 'ink' | 'dots', cols, half }
function mandalaRings(P, x, y, R, rings, { rot = 0, a = 1 } = {}) {
  for (const g of rings) for (let j = 0; j < g.n; j++) { const an = rot + (j + (g.half ? 0.5 : 0)) / g.n * TAU, bx = x + Math.cos(an) * g.r * R, by = y + Math.sin(an) * g.r * R, len = g.len * R, wid = g.wid ?? clamp(Math.PI * (g.r * R + 0.6 * len) / g.n / len * 0.98, 0.14, 0.62);
    if (g.kind === 'dots') { const rr = g.len * R, col = g.cols[j % g.cols.length]; P.cell(circlePts(bx, by, rr, 14), mix(col, '#FFFFFF', 0.3), mix(col, '#07060A', 0.3), [bx - rr, by - rr, bx + rr, by + rr], { a, wire: 0.9, shadow: 0.3 }); }
    else if (g.kind === 'ink') leafInk(P, bx, by, an, len, wid, { a });
    else { const col = g.cols[j % g.cols.length]; petalCell(P, bx, by, an, len, wid, col, { a, light: col === IVORY ? 0.04 : 0.14, dark: col === IVORY ? 0.3 : 0.42 }); } }
  P.cell(circlePts(x, y, R * 0.06), '#FFF6DC', '#F3C96A', [x, y - R * 0.06, x, y + R * 0.06], { a, wire: 1.8 });
}
// a plume: one long curved quill with fine barbs, leaving the river and curling at its end
function plume(P, guide, { w = 2.4, barb = 30, col = WIRE, a = 1, gap = 4.5, curl = 1 } = {}) {
  const g0 = crSample(guide, 30), e0 = g0[g0.length - 1], e1 = g0[g0.length - 4]; let h = Math.atan2(e0[1] - e1[1], e0[0] - e1[0]), x = e0[0], y = e0[1]; const rc = 26 * Math.abs(curl), sg = Math.sign(curl) || 1;
  if (curl) for (let i = 1; i <= 90; i++) { const t = i / 90; h += sg * (2.6 / rc) * (0.6 + 3.2 * t); x += Math.cos(h) * 2.6; y += Math.sin(h) * 2.6; g0.push([x, y]); }
  let L = 0; for (let i = 1; i < g0.length; i++) L += Math.hypot(g0[i][0] - g0[i - 1][0], g0[i][1] - g0[i - 1][1]);
  const g = resample(g0, Math.max(8, Math.round(L / gap))), n = g.length;
  P.line(g.map((p, i) => [p[0], p[1], w * (0.25 + 0.75 * Math.pow(1 - i / (n - 1), 0.7))]), col, a);
  for (let i = 2; i < n - 2; i++) { const u = i / (n - 1), an = Math.atan2(g[i + 1][1] - g[i - 1][1], g[i + 1][0] - g[i - 1][0]), bl = barb * Math.pow(Math.sin(Math.PI * Math.pow(u, 0.7)), 0.8) * (0.75 + 0.25 * hash1(i * 7.3));
    for (const sd of [-1, 1]) { const b = an + sd * 0.95, pts = []; for (let q = 0; q <= 5; q++) { const v = q / 5, bb = b - sd * 0.5 * v; pts.push([g[i][0] + Math.cos(bb) * bl * v, g[i][1] + Math.sin(bb) * bl * v, 0.95 * (1 - 0.7 * v)]); } P.line(pts, col, a * 0.8); } }
  return g[n - 1];
}
// a tendril: a thin stem that wanders, ends in a spiral and carries small buds of colour
function tendril(P, x, y, ang, len, { w = 1.5, curl = 1, buds = JEWEL, seed = 1, a = 1, wav = 0.5 } = {}) {
  const r = rng(seed), pts = []; let h = ang; const n = Math.round(len / 3), sg = Math.sign(curl) || 1;
  for (let i = 0; i <= n; i++) { const u = i / n; pts.push([x, y, w * (1 - 0.7 * u)]); h += wav * 0.03 * Math.sin(u * 9 + seed) + sg * 0.46 * Math.pow(smooth(0.5, 1, u), 2); x += Math.cos(h) * 3; y += Math.sin(h) * 3;
    if (buds && i % 16 === 8 && u < 0.8) { const sd = (i / 16 | 0) % 2 ? 1 : -1, bx = x + Math.cos(h + sd * 1.4) * 7, by = y + Math.sin(h + sd * 1.4) * 7, rr = 2.4 + 2.4 * r(), col = buds[(r() * buds.length) | 0]; P.cell(circlePts(bx, by, rr, 12), mix(col, '#FFFFFF', 0.25), mix(col, '#07060A', 0.3), [bx - rr, by - rr, bx + rr, by + rr], { a, wire: 0.8, shadow: 0.2 }); } }
  P.line(pts, WIRE, a);
}
// drips: the colour runs. A thin line falls from a point and ends in a drop
function drip(P, x, y, len, col, { a = 1, w = 1.3, sway = 3 } = {}) {
  const pts = []; for (let i = 0; i <= 20; i++) { const u = i / 20; pts.push([x + sway * Math.sin(u * 4 + x * 0.05) * u, y + len * u, w * (1 - 0.45 * u)]); } P.line(pts, WIRE, a * 0.9);
  const e = pts[20], dl = 9 + Math.min(16, len * 0.09); P.cell(petalPts(e[0], e[1] - dl * 0.15, Math.PI / 2, dl, 0.44), mix(col, '#07060A', 0.35), mix(col, '#FFFFFF', 0.3), [e[0], e[1], e[0], e[1] + dl], { a, wire: 1.0, shadow: 0.35 });
}
// soft stains of colour behind the pattern, as when paint is thrown: drawn straight onto the plate, before the cells
function stains(out, list) { out.save(); out.globalCompositeOperation = 'lighter'; for (const [x, y, rad, col, a] of list) { const g = out.createRadialGradient(x, y, 0, x, y, rad); g.addColorStop(0, rgba(col, a)); g.addColorStop(0.5, rgba(col, a * 0.4)); g.addColorStop(1, rgba(col, 0)); out.fillStyle = g; out.fillRect(x - rad, y - rad, 2 * rad, 2 * rad); } out.restore(); }
// The plate becomes the print. Everything in this film is cut as light lines in a dark plate; a print pulled from that plate
// is the reverse: ink on paper. Hue stays, lightness is turned over, and the dark ground comes out as the paper.
function toPrint(canvas, { paper = [248, 241, 228] } = {}) {
  const x = canvas.getContext('2d'), w = canvas.width, h = canvas.height, im = x.getImageData(0, 0, w, h), d = im.data;
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i], g = d[i + 1], b = d[i + 2], mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, l2 = 255 - l, hi = mx - l, lo = l - mn; let k = 1;
    if (hi > 0 && l2 + hi > 255) k = Math.min(k, (255 - l2) / hi); if (lo > 0 && l2 - lo < 0) k = Math.min(k, l2 / lo);
    d[i] = (l2 + (r - l) * k) * paper[0] / 255; d[i + 1] = (l2 + (g - l) * k) * paper[1] / 255; d[i + 2] = (l2 + (b - l) * k) * paper[2] / 255;
  }
  x.putImageData(im, 0, 0);
}
