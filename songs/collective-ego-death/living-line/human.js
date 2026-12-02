// soft relief shading + stipple for the human: flesh in engraving is made of points, not lines.
// The figure is built in layers (skin, hair, cloth), each its own low relief with a contact shadow on the layer below.
const SKIN = { ramp: [[22, 9, 11], [122, 62, 42], [238, 196, 150]], stipCols: ['#F6CFA2', '#A9623E'] };
const CLOTH = { ramp: [[14, 11, 13], [92, 74, 62], [222, 198, 164]], stipCols: ['#F1DDB8', '#8E7A66'] };
const HAIR = { ramp: [[7, 5, 6], [40, 23, 17], [150, 98, 60]], stipCols: ['#D9A06A', '#6B4029'] };
// The same figure three ways: cold stone (life 0), as first engraved (0.5), and alive (1), tinted by hand like a coloured plate.
const LIFE = {
  skin: [{ ramp: [[17, 16, 19], [104, 100, 98], [216, 211, 200]], stipCols: ['#E4DFD2', '#8A8682'] }, SKIN, { ramp: [[46, 13, 18], [190, 98, 76], [255, 216, 182]], stipCols: ['#FFDDBB', '#C8684A'] }],
  hair: [{ ramp: [[9, 9, 11], [58, 56, 56], [150, 146, 138]], stipCols: ['#C9C5BA', '#66635F'] }, HAIR, { ramp: [[16, 6, 6], [90, 40, 20], [228, 150, 78]], stipCols: ['#F2B272', '#80442A'] }],
  cloth: [{ ramp: [[14, 13, 15], [86, 84, 82], [208, 204, 194]], stipCols: ['#DAD6CA', '#807C76'] }, CLOTH, { ramp: [[36, 8, 16], [178, 50, 62], [255, 168, 146]], stipCols: ['#FFCDB8', '#B8434E'] }],
};
const lifeMat = (k, life) => { if (life === 0.5) return LIFE[k][1]; const [a, b, t] = life < 0.5 ? [LIFE[k][0], LIFE[k][1], life * 2] : [LIFE[k][1], LIFE[k][2], life * 2 - 1]; return { ramp: a.ramp.map((c, i) => c.map((v, j) => lerp(v, b.ramp[i][j], t))), stipCols: [mix(a.stipCols[0], b.stipCols[0], t), mix(a.stipCols[1], b.stipCols[1], t)] }; };
const BLOOM = ['226,84,160', '168,112,232', '240,150,96'], STONE = 0.07; // STONE: how alive the figure is while she is still a statue
function drawHuman(out, drawSil, { L = [0.8, -0.38, 0.5], k1 = 300, k2 = 34, b1 = 58, b2 = 11, seed = 9, ramp = SKIN.ramp, stipCols = SKIN.stipCols, fill = 0.4, stip = 1, glowAmt = 0.25, form = null, folds = null, kf = 12, bf = 5, shadow = null, rows = {} } = {}) {
  const ll = Math.hypot(...L), Lx = L[0] / ll, Ly = L[1] / ll, Lz = L[2] / ll;
  const maskOf = fn => { const [mc, mx] = mkD(); mx.fillStyle = '#fff'; mx.strokeStyle = '#fff'; mx.lineCap = 'round'; mx.lineJoin = 'round'; fn(mx); return [mc, mx.getImageData(0, 0, W, H).data]; };
  const toF = d => { const f = new Float32Array(W * H); for (let i = 0; i < W * H; i++) f[i] = d[i * 4 + 3] / 255; return f; };
  const blur3 = (f, b) => { const r = Math.max(1, Math.round(b * S * 0.62)); return boxBlurF(boxBlurF(boxBlurF(f, W, H, r), W, H, r), W, H, r); }; // float precision: no terracing
  const [mc, m] = maskOf(drawSil), m0 = toF(m);
  const h1 = blur3(form ? toF(maskOf(form)[1]) : m0, b1), h2 = blur3(m0, b2), h3 = folds ? blur3(toF(maskOf(folds)[1]), bf) : null, e = 3;
  const toneI = (xi, yi) => {
    xi = clamp(xi, e, W - e - 1); yi = clamp(yi, e, H - e - 1); const i = yi * W + xi;
    let gx = k1 * (h1[i + e] - h1[i - e]) + k2 * (h2[i + e] - h2[i - e]), gy = k1 * (h1[i + e * W] - h1[i - e * W]) + k2 * (h2[i + e * W] - h2[i - e * W]);
    if (h3) { gx += kf * (h3[i + e] - h3[i - e]); gy += kf * (h3[i + e * W] - h3[i - e * W]); }
    const nx = -gx / (2 * e), ny = -gy / (2 * e), inv = 1 / Math.hypot(nx, ny, 1);
    return clamp((nx * Lx + ny * Ly + Lz) * inv * 1.08);
  };
  if (shadow) { // contact shadow of this layer, only where it lies on the layer below
    const [sc, sx] = mk(); sx.filter = `blur(${(shadow.blur ?? 5) * S}px)`; sx.drawImage(mc, (shadow.dx ?? 0) * S, (shadow.dy ?? 0) * S); sx.filter = 'none';
    sx.globalCompositeOperation = 'source-in'; sx.fillStyle = '#000'; sx.fillRect(0, 0, W, H);
    if (shadow.on) { sx.globalCompositeOperation = 'destination-in'; sx.drawImage(maskOf(shadow.on)[0], 0, 0); }
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = shadow.alpha ?? 0.5; out.drawImage(sc, 0, 0); out.restore();
  }
  const [c, x] = mk(), im = x.createImageData(W, H), d = im.data;
  for (let y = 0; y < H; y++) for (let xx = 0; xx < W; xx++) {
    const p = (y * W + xx) * 4, a = m[p + 3]; if (a < 2) continue;
    const t = toneI(xx, y), u = Math.pow(t, 1.15) * 2, i0 = Math.min(1, u | 0), f = u - i0, A = ramp[i0], B = ramp[i0 + 1];
    d[p] = lerp(A[0], B[0], f) * fill; d[p + 1] = lerp(A[1], B[1], f) * fill; d[p + 2] = lerp(A[2], B[2], f) * fill; d[p + 3] = a;
  }
  x.putImageData(im, 0, 0);
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0);
  if (glowAmt) { out.globalCompositeOperation = 'lighter'; out.filter = `blur(${36 * S}px)`; out.globalAlpha = glowAmt; out.drawImage(c, 0, 0); }
  out.filter = 'none'; out.globalAlpha = 1; out.globalCompositeOperation = 'source-over'; out.drawImage(c, 0, 0);
  out.restore();
  if (stip) {
    // Copperplate stipple: dots laid in rows that ride over the relief (rows crowd on the lit side), dot size carries the tone.
    const { ang = Math.atan2(Lx, -Ly), pitch = 3.3, step = 3.3, amp = 44, ampF = 7, rmax = 1.5, rmin = 0.22, gamma = 1.2, jit = 0.16 } = rows;
    const r = rng(seed), dx = Math.cos(ang), dy = Math.sin(ang), nx = -dy, ny = dx;
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let y = 0; y < H; y += 4) for (let xx = 0; xx < W; xx += 4) if (m[(y * W + xx) * 4 + 3] > 127) { if (xx < x0) x0 = xx; if (xx > x1) x1 = xx; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    if (x1 >= x0) {
      x0 = x0 / S - amp - 8; y0 = y0 / S - amp - 8; x1 = x1 / S + amp + 8; y1 = y1 / S + amp + 8;
      const cs = [[x0, y0], [x1, y0], [x0, y1], [x1, y1]], us = cs.map(c => c[0] * dx + c[1] * dy), vs = cs.map(c => c[0] * nx + c[1] * ny);
      const j0 = Math.floor(Math.min(...vs) / pitch), j1 = Math.ceil(Math.max(...vs) / pitch), i0 = Math.floor(Math.min(...us) / step), i1 = Math.ceil(Math.max(...us) / step);
      const cols = []; for (let k = 0; k <= 8; k++) cols.push(mix(stipCols[1], stipCols[0], k / 8));
      out.save(); out.globalCompositeOperation = 'source-over';
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const u = (i + (j & 1 ? 0.5 : 0)) * step, v = j * pitch, bx = u * dx + v * nx, by = u * dy + v * ny; let px = bx, py = by, ok = true;
        for (let it = 0; it < 3; it++) { const xi = clamp(Math.round(px * S), 0, W - 1), yi = clamp(Math.round(py * S), 0, H - 1), ii = yi * W + xi, hd = amp * h1[ii] + (h3 ? ampF * h3[ii] : 0); px = bx - nx * hd; py = by - ny * hd; }
        const q1 = r(), q2 = r(); if (!ok) continue;
        px += (q1 - 0.5) * jit * step; py += (q2 - 0.5) * jit * pitch;
        const xi = Math.round(px * S), yi = Math.round(py * S); if (xi < 0 || yi < 0 || xi >= W || yi >= H || m[(yi * W + xi) * 4 + 3] < 128) continue;
        const t = toneI(xi, yi), rad = rmax * Math.pow(t, gamma); if (rad < rmin) continue;
        const rp = Math.ceil(rad * S) + 1; if (m[(yi * W + Math.min(W - 1, xi + rp)) * 4 + 3] < 128 || m[(yi * W + Math.max(0, xi - rp)) * 4 + 3] < 128 || m[(Math.min(H - 1, yi + rp) * W + xi) * 4 + 3] < 128 || m[(Math.max(0, yi - rp) * W + xi) * 4 + 3] < 128) continue; // keep dots inside the outline: clean edges
        out.globalAlpha = stip * (0.55 + 0.45 * t); out.fillStyle = cols[Math.min(8, (t * 8.99) | 0)];
        out.beginPath(); out.arc(px, py, rad, 0, TAU); out.fill();
      }
      out.restore();
    }
  }
}
const polyPath = (pts, close = true) => { const p = new Path2D(); p.moveTo(pts[0][0], pts[0][1]); for (const q of pts) p.lineTo(q[0], q[1]); if (close) p.closePath(); return p; };
const strokeLine = (ctx, pts, w, a = 1) => { ctx.globalAlpha = a; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (const q of pts) ctx.lineTo(q[0], q[1]); ctx.stroke(); ctx.globalAlpha = 1; };
// tapered capsule outline (local coords), optionally flat at either end
function capsule(a, b, ra, rb, capA = true, capB = true, n = 10) {
  const ang = Math.atan2(b[1] - a[1], b[0] - a[0]), nx = -Math.sin(ang), ny = Math.cos(ang), pts = [[a[0] + nx * ra, a[1] + ny * ra], [b[0] + nx * rb, b[1] + ny * rb]];
  if (capB) for (let i = 1; i < n; i++) { const t = ang + Math.PI / 2 - Math.PI * i / n; pts.push([b[0] + Math.cos(t) * rb, b[1] + Math.sin(t) * rb]); }
  pts.push([b[0] - nx * rb, b[1] - ny * rb], [a[0] - nx * ra, a[1] - ny * ra]);
  if (capA) for (let i = 1; i < n; i++) { const t = ang - Math.PI / 2 - Math.PI * i / n; pts.push([a[0] + Math.cos(t) * ra, a[1] + Math.sin(t) * ra]); }
  return pts;
}


const BUST2 = [[62, -100], [82, -66], [87, -40], [80, -24], [96, -3], [116, 16], [104, 26], [92, 27], [95, 37], [102, 43], [94, 48], [99, 56], [89, 66], [93, 82], [82, 97], [52, 104], [26, 110], [18, 150], [22, 196], [40, 226], [84, 258], [112, 320], [122, 420], [124, 640], [-212, 640], [-214, 420], [-200, 320], [-170, 256], [-112, 214], [-76, 172], [-72, 112], [-98, 84], [-126, 48], [-142, 0], [-142, -52], [-122, -102], [-82, -136], [-30, -150], [22, -140], [52, -120]];
function bustShape2(ox, oy, sc, rot) {
  const c = Math.cos(rot), s = Math.sin(rot), T = ([x, y]) => [ox + (x * c - y * s) * sc, oy + (x * s + y * c) * sc];
  const sil = crPath(BUST2.map(T), true, 0.5), bun = T([-148, -34]);
  const drawBun = ctx => { ctx.beginPath(); ctx.ellipse(bun[0], bun[1], 47 * sc, 42 * sc, rot, 0, TAU); ctx.fill(); };
  const f = ctx => { ctx.fill(sil); drawBun(ctx); };
  f.T = T; f.sil = sil; f.sc = sc; f.rot = rot; f.drawBun = drawBun; return f;
}
// The bust, dressed: skin, then hair swept back into the bun, then a plain crew-neck top. Same points of light, three materials.
function drawBust(out, f, { L = [0.8, -0.38, 0.5], fill = 0.55, glowAmt = 0.36, hair = true, top = true, features = true, skin = {}, life = 0.5, sprig = 0, chest = 0 } = {}) {
  const T = f.T, sc = f.sc, box = 900, sh = [-L[0] * 5, -L[1] * 5], lv = clamp(life * 2 - 1), SK = lifeMat('skin', life), HR = lifeMat('hair', life), CL = lifeMat('cloth', life);
  fill *= 1 + 0.14 * lv;
  drawHuman(out, f, { L, fill, glowAmt, rows: { pitch: 2.1, step: 2.1, amp: 40, rmax: 0.9, jit: 0.7, gamma: 1.3 }, ...SK, ...skin });
  if (lv > 0) { // blood under the skin: a blush on the cheek, colour in the lips
    out.save(); out.clip(f.sil); for (const [x, y, r, col, a] of [[56, 36, 50, '236,86,98', 0.3], [99, 50, 15, '210,52,74', 0.5]]) { const p = T([x, y]), g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * sc); g.addColorStop(0, `rgba(${col},${a * lv})`); g.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g; out.fillRect(p[0] - r * sc, p[1] - r * sc, 2 * r * sc, 2 * r * sc); } out.restore(); }
  if (features) { // the only feature: a closed eyelid, one quiet engraved arc
    const lid = crSample([[40, -23], [50, -17], [63, -16], [74, -23]], 8).map(T); out.save(); out.lineCap = 'round'; out.strokeStyle = 'rgba(52,20,12,0.62)'; out.filter = `blur(${0.5 * S}px)`; strokeLine(out, lid, 2.1 * sc, 1); out.restore();
  }
  if (hair) { // hair swept back over the ear into the bun: one soft mass lit with the head, with fine strands in low relief
    const HL = crSample([[92, -114], [64, -98], [46, -88], [32, -70], [24, -48], [21, -26], [13, -6], [-3, 10], [-24, 22], [-44, 42], [-58, 70], [-70, 100], [-82, 122], [-112, 134]], 10);
    const hp = polyPath([...HL, [-box, 134], [-box, -box], [box, -box], [box, -114]].map(T));
    const drawHair = ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(hp); ctx.restore(); f.drawBun(ctx); };
    const strands = ctx => {
      const r = rng(12), B = [-148, -34], C = [-36, -24], N = 54, core = HL.slice(10, HL.length - 10);
      for (let i = 0; i < N; i++) {
        const u = clamp((i + 0.5) / N + (r() - 0.5) * 0.03), a = core[Math.min(core.length - 1, (u * core.length) | 0)], ph = lerp(-1.75, 1.75, u), e = [B[0] + 40 * Math.cos(ph), B[1] + 40 * Math.sin(ph)];
        const m = [(a[0] + e[0]) / 2, (a[1] + e[1]) / 2], k = 0.42 + 0.1 * (r() - 0.5), c = [m[0] + (m[0] - C[0]) * k, m[1] + (m[1] - C[1]) * k], A = T(a), Cc = T(c), E = T(e);
        ctx.globalAlpha = 0.3 + 0.6 * r(); ctx.lineWidth = (1.5 + 2.4 * r()) * sc; ctx.beginPath(); ctx.moveTo(A[0], A[1]); ctx.quadraticCurveTo(Cc[0], Cc[1], E[0], E[1]); ctx.stroke();
      }
      for (let k = 0; k < 5; k++) { ctx.globalAlpha = 0.45 + 0.4 * r(); ctx.lineWidth = (2 + 2 * r()) * sc; ctx.beginPath(); const p = T(B); for (let i = 0; i <= 40; i++) { const uu = i / 40, an = uu * TAU * 0.7 + k * TAU / 5 + f.rot, rr = (10 + 30 * uu) * sc; ctx.lineTo(p[0] + Math.cos(an) * rr, p[1] + Math.sin(an) * rr * 0.9); } ctx.stroke(); }
      ctx.globalAlpha = 1;
    };
    drawHuman(out, drawHair, { L, fill: fill * 0.85, glowAmt: 0, ...HR, rows: { pitch: 2.0, step: 2.0, amp: 40, ampF: 5, rmax: 0.82, jit: 0.7, gamma: 1.25 }, form: f, b2: 4, k2: 8, folds: strands, kf: 9, bf: 2.2, seed: 31, shadow: { dx: sh[0] * 0.6, dy: sh[1] * 0.6, blur: 4, alpha: 0.4, on: f } });
  }
  if (top) {
    const NK = crSample([[72, 211], [40, 225], [12, 241], [-22, 249], [-56, 245], [-84, 229], [-104, 207], [-142, 186]], 10);
    const gp = polyPath([...NK, [-box, 186], [-box, box], [box, box], [box, 211]].map(T));
    const drawTop = ctx => { ctx.save(); ctx.clip(f.sil); ctx.fill(gp); ctx.restore(); };
    const folds = ctx => {
      ctx.save(); ctx.clip(f.sil);
      strokeLine(ctx, NK.map(([x, y]) => T([x, y + 9])), 9 * sc, 0.9); // collar band
      ctx.restore();
    };
    drawHuman(out, drawTop, { L, fill: fill * 0.8, glowAmt: glowAmt * 0.35, ...CL, rows: { ang: f.rot + 0.12, pitch: 2.9, step: 1.7, amp: 40, ampF: 8, rmax: 1.0, jit: 0.3, gamma: 1.5 }, form: f, b2: 4, k2: 14, folds, kf: 9, bf: 5, seed: 47, shadow: { dx: sh[0], dy: sh[1], blur: 5, alpha: 0.55, on: f } });
  }
  if (chest > 0) { // a light in her chest
    const p = T([-46, 350]), r = 190 * sc, g = out.createRadialGradient(p[0], p[1], 0, p[0], p[1], r); g.addColorStop(0, `rgba(255,170,120,${0.6 * chest})`); g.addColorStop(0.35, `rgba(255,120,104,${0.26 * chest})`); g.addColorStop(1, 'rgba(255,110,100,0)');
    out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = g; out.save(); out.clip(f.sil); out.fillRect(p[0] - r, p[1] - r, 2 * r, 2 * r); out.restore(); out.globalAlpha = 0.3; out.fillRect(p[0] - r, p[1] - r, 2 * r, 2 * r); out.restore(); }
  if (sprig > 0) for (const [x, y, R, rot, k3] of [[-126, -78, 24, 0.4, 0], [-166, -58, 18, 1.3, 1], [-102, -48, 15, 2.2, 2]]) { // blossoms from the garden, tucked into her hair: drawn like the ones on the boughs (engraved petals, a wash of light)
    const p = T([x, y]), l = R * sc * sprig, col = BLOOM[k3]; out.save(); out.translate(p[0], p[1]); out.rotate(rot + f.rot); out.lineJoin = 'round'; out.lineCap = 'round';
    const pet = []; for (const k of [0, 2, 4, 1, 3]) { const wd = k % 2 ? 0.46 : 0.36, q = new Path2D(); q.moveTo(0, 0); q.bezierCurveTo(l * 0.3, -l * wd * 1.25, l * 0.98, -l * wd, l, 0); q.bezierCurveTo(l * 0.98, l * wd, l * 0.3, l * wd * 1.25, 0, 0); pet.push([k, wd, q]); }
    for (const [k, wd, q] of pet) { out.save(); out.rotate(k * TAU / 5); out.fillStyle = 'rgba(14,8,12,0.78)'; out.fill(q); out.restore(); } // the petals open a dark window in her hair, as the garden's do in the night
    out.save(); out.globalCompositeOperation = 'lighter'; { const g = out.createRadialGradient(0, 0, 0, 0, 0, l * 1.05); g.addColorStop(0, `rgba(${col},0.95)`); g.addColorStop(0.55, `rgba(${col},0.4)`); g.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g; for (const [k, wd, q] of pet) { out.save(); out.rotate(k * TAU / 5); out.fill(q); out.restore(); }
      const h = out.createRadialGradient(0, 0, 0, 0, 0, l * 1.7); h.addColorStop(0, `rgba(${col},0.3)`); h.addColorStop(1, `rgba(${col},0)`); out.fillStyle = h; out.beginPath(); out.arc(0, 0, l * 1.7, 0, TAU); out.fill(); } out.restore();
    for (const [k, wd, q] of pet) { out.save(); out.rotate(k * TAU / 5); out.strokeStyle = 'rgba(0,0,0,0.45)'; out.lineWidth = 1.5 * sc; out.save(); out.translate(0.5 * sc, 0.7 * sc); out.stroke(q); out.restore(); out.strokeStyle = '#F6E3BC'; out.lineWidth = 0.85 * sc; out.stroke(q);
      out.clip(q); out.lineWidth = 0.42 * sc; out.globalAlpha = 0.85; out.beginPath(); for (const v of [-0.55, -0.2, 0.2, 0.55]) { out.moveTo(l * 0.12, 0); out.quadraticCurveTo(l * 0.45, v * l * wd * 0.9, l * 0.92, v * l * wd * 1.5); } out.stroke(); out.restore(); }
    out.fillStyle = '#FFF1CC'; out.beginPath(); out.arc(0, 0, l * 0.13, 0, TAU); out.fill(); out.globalCompositeOperation = 'lighter'; { const g = out.createRadialGradient(0, 0, 0, 0, 0, l * 0.5); g.addColorStop(0, 'rgba(255,240,204,0.7)'); g.addColorStop(1, 'rgba(255,240,204,0)'); out.fillStyle = g; out.beginPath(); out.arc(0, 0, l * 0.5, 0, TAU); out.fill(); } out.restore(); }
}
