// Living intaglio pipeline: line layer -> metal relief with orientation glint -> plate -> camera (tilt + depth of field).

function boxBlurF(src, w, h, r) {
  const tmp = new Float32Array(src.length), out = new Float32Array(src.length), n = 2 * r + 1;
  for (let y = 0; y < h; y++) { let s = 0; const o = y * w; for (let x = -r; x <= r; x++) s += src[o + clamp(x, 0, w - 1)]; for (let x = 0; x < w; x++) { tmp[o + x] = s / n; s += src[o + Math.min(w - 1, x + r + 1)] - src[o + Math.max(0, x - r)]; } }
  for (let x = 0; x < w; x++) { let s = 0; for (let y = -r; y <= r; y++) s += tmp[clamp(y, 0, h - 1) * w + x]; for (let y = 0; y < h; y++) { out[y * w + x] = s / n; s += tmp[Math.min(h - 1, y + r + 1) * w + x] - tmp[Math.max(0, y - r) * w + x]; } }
  return out;
}

// Shade a line layer as inlaid metal. light = azimuth in radians (direction light travels from).
function relief(layer, o = {}) {
  const { az = -2.2, lz = 0.4, k = 3.0, sheen = null, glintLo = 0.3, glintHi = 1.55, noiseAmt = 0.2, seed = 3, edge = 1.0, specCol = [255, 244, 214] } = o;
  const lx = Math.cos(az), ly = Math.sin(az);
  const [hc, hx] = mk(); hx.filter = `blur(${1.0 * S}px)`; hx.drawImage(layer, 0, 0);
  const hd = hx.getImageData(0, 0, W, H).data, sd = layer.getContext('2d').getImageData(0, 0, W, H).data;
  const N = W * H, h = new Float32Array(N), gx = new Float32Array(N), gy = new Float32Array(N);
  for (let i = 0; i < N; i++) h[i] = hd[i * 4 + 3] / 255;
  let jxx = new Float32Array(N), jyy = new Float32Array(N), jxy = new Float32Array(N);
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const i = y * W + x, a = (h[i + 1] - h[i - 1]) * 0.5, b = (h[i + W] - h[i - W]) * 0.5; gx[i] = a; gy[i] = b; jxx[i] = a * a; jyy[i] = b * b; jxy[i] = a * b; }
  const R = Math.round(2.2 * S); jxx = boxBlurF(jxx, W, H, R); jyy = boxBlurF(jyy, W, H, R); jxy = boxBlurF(jxy, W, H, R);
  const [oc, ox] = mk(), out = ox.createImageData(W, H), od = out.data, nz = makeNoise(seed);
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
    const i = y * W + x, p = i * 4, a = sd[p + 3]; if (a < 2) continue;
    const tr = jxx[i] + jyy[i] + 1e-7;
    let gl = (lx * lx * jxx[i] + 2 * lx * ly * jxy[i] + ly * ly * jyy[i]) / tr; // 1 when line runs across the light
    gl = Math.pow(clamp(gl), 1.4);
    const nx = -gx[i] * k * 2, ny = -gy[i] * k * 2, inv = 1 / Math.hypot(nx, ny, 1), ndl = (nx * lx + ny * ly + lz) * inv - lz;
    let sh = lerp(glintLo, glintHi, gl) + edge * ndl * 1.3;
    const sv = sheen ? sheen(x / S, y / S) : 1;
    const n = 1 + noiseAmt * (nz(x * 0.45 / S, y * 0.09 / S) * 0.7 + nz(x * 0.035 / S, y * 0.035 / S) * 0.9);
    sh = clamp(sh, 0.06, 2.4) * sv * n;
    const sp = Math.pow(clamp(gl * 0.75 + ndl * 1.6), 4) * 0.55 * sv;
    od[p] = clamp(sd[p] * sh + specCol[0] * sp, 0, 255); od[p + 1] = clamp(sd[p + 1] * sh + specCol[1] * sp, 0, 255); od[p + 2] = clamp(sd[p + 2] * sh + specCol[2] * sp, 0, 255); od[p + 3] = a;
  }
  ox.putImageData(out, 0, 0); return oc;
}

// The plate: near-black metal with pooled light and fine tooling texture.
function plate(out, { base = [16, 17, 20], tint = [30, 26, 22], sheen = null, seed = 11, tex = 5 } = {}) {
  const im = out.getImageData(0, 0, W, H), d = im.data, nz = makeNoise(seed), r = rng(seed);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const p = (y * W + x) * 4, sv = sheen ? clamp(sheen(x / S, y / S)) : 0.3;
    const t = nz(x * 0.6 / S, y * 0.035 / S) * tex * (0.4 + sv) + (r() - 0.5) * 3;
    const tn = typeof tint === 'function' ? tint(x / S, y / S) : tint;
    d[p] = base[0] + (tn[0] - base[0]) * sv + t; d[p + 1] = base[1] + (tn[1] - base[1]) * sv + t; d[p + 2] = base[2] + (tn[2] - base[2]) * sv + t; d[p + 3] = 255;
  }
  out.putImageData(im, 0, 0);
}

// lay shaded lines on the plate with a cast shadow and bloom
function inlay(out, layer, shaded, { shadow = 0.75, bloom = [0.32, 0.4], bloomR = [24, 5], az = -2.2 } = {}) {
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0);
  // shadow: silhouette of the layer in black, offset away from light
  const [sc, sx] = mk(); sx.drawImage(layer, 0, 0); sx.globalCompositeOperation = 'source-in'; sx.fillStyle = '#000'; sx.fillRect(0, 0, W, H);
  out.filter = `blur(${1.1 * S}px)`; out.globalAlpha = shadow; out.drawImage(sc, -Math.cos(az) * 1.6 * S, -Math.sin(az) * 1.6 * S);
  out.filter = 'none'; out.globalAlpha = 1; out.drawImage(shaded, 0, 0);
  out.globalCompositeOperation = 'lighter';
  bloomR.forEach((b, i) => { out.filter = `blur(${b * S}px)`; out.globalAlpha = bloom[i]; out.drawImage(shaded, 0, 0); });
  out.restore();
}

// Camera: tilt the plate in space and focus on a plane. src is a full canvas; returns a new canvas.
function camera(src, { tilt = 0, yaw = 0, roll = 0, zoom = 1, cx = DW / 2, cy = DH / 2, D = 2200, focus = 0, range = 420, maxBlur = 16, coc = null, bgColor = [8, 8, 10], height = null } = {}) {
  // height(u, v): low relief above the plate in design units. The ray is met with that surface (three fixed-point steps), so raised forms shift against the plate as the camera turns: parallax
  // blur levels for depth of field; the source is padded by edge replication first so the blur never pulls darkness in from outside the canvas
  const pad = Math.ceil(maxBlur * S * 2.6), [pc, px] = mk(W + 2 * pad, H + 2 * pad);
  px.drawImage(src, pad, pad); px.drawImage(src, 0, 0, 1, H, 0, pad, pad, H); px.drawImage(src, W - 1, 0, 1, H, W + pad, pad, pad, H);
  px.drawImage(pc, 0, pad, W + 2 * pad, 1, 0, 0, W + 2 * pad, pad); px.drawImage(pc, 0, H + pad - 1, W + 2 * pad, 1, 0, H + pad, W + 2 * pad, pad);
  const levels = [0, maxBlur * 0.18, maxBlur * 0.45, maxBlur].map(b => { const [c, x] = mk(); if (b > 0) x.filter = `blur(${b * S}px)`; x.drawImage(pc, -pad, -pad); return x.getImageData(0, 0, W, H).data; });
  const [oc, ox] = mk(), out = ox.createImageData(W, H), od = out.data;
  const cxr = Math.cos(tilt), sxr = Math.sin(tilt), cyr = Math.cos(yaw), syr = Math.sin(yaw), cz = Math.cos(roll), sz = Math.sin(roll);
  // R = Rx(tilt) * Ry(yaw) * Rz(roll)
  const Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], Ry = [[cyr, 0, syr], [0, 1, 0], [-syr, 0, cyr]], Rx = [[1, 0, 0], [0, cxr, -sxr], [0, sxr, cxr]];
  const mul = (A, B) => A.map((r, i) => r.map((_, j) => A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j]));
  const Rm = mul(Rx, mul(Ry, Rz)), f = D * zoom;
  // local ray: R^T * v
  const T = (v) => [Rm[0][0] * v[0] + Rm[1][0] * v[1] + Rm[2][0] * v[2], Rm[0][1] * v[0] + Rm[1][1] * v[1] + Rm[2][1] * v[2], Rm[0][2] * v[0] + Rm[1][2] * v[1] + Rm[2][2] * v[2]];
  const O = T([0, 0, -D]);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const dx = (x / S - DW / 2) / f, dy = (y / S - DH / 2) / f, dl = T([dx, dy, 1]);
    let t = -O[2] / dl[2], ud = O[0] + t * dl[0] + cx, vd = O[1] + t * dl[1] + cy; const p = (y * W + x) * 4;
    if (height && t > 0) { const sx = dl[0] / dl[2], sy = dl[1] / dl[2]; let hh = height(ud, vd); hh = height(ud - hh * sx, vd - hh * sy); hh = height(ud - hh * sx, vd - hh * sy); ud -= hh * sx; vd -= hh * sy; t -= hh / dl[2]; }
    const u = ud * S, v = vd * S;
    if (!(t > 0) || u < 0 || v < 0 || u >= W - 1 || v >= H - 1) { od[p] = bgColor[0]; od[p + 1] = bgColor[1]; od[p + 2] = bgColor[2]; od[p + 3] = 255; continue; }
    const depth = t - D; let c = coc ? coc(u / S, v / S, depth) : Math.abs(depth - focus) / range; c = clamp(c) * 3;
    const l0 = Math.min(2, c | 0), fr = Math.min(1, c - l0), A = levels[l0], B = levels[l0 + 1];
    const u0 = u | 0, v0 = v | 0, fu = u - u0, fv = v - v0, q = (v0 * W + u0) * 4, w00 = (1 - fu) * (1 - fv), w10 = fu * (1 - fv), w01 = (1 - fu) * fv, w11 = fu * fv;
    for (let ch = 0; ch < 3; ch++) {
      const a = A[q + ch] * w00 + A[q + 4 + ch] * w10 + A[q + W * 4 + ch] * w01 + A[q + W * 4 + 4 + ch] * w11;
      const b = B[q + ch] * w00 + B[q + 4 + ch] * w10 + B[q + W * 4 + ch] * w01 + B[q + W * 4 + 4 + ch] * w11;
      od[p + ch] = a + (b - a) * fr;
    }
    od[p + 3] = 255;
  }
  ox.putImageData(out, 0, 0); return oc;
}

function finish(canvas, { vig = 0.75, grainAmt = 7, vcx = DW / 2, vcy = DH / 2, tint = null, seed = 5 } = {}) {
  const x = canvas.getContext('2d'); x.save(); x.setTransform(S, 0, 0, S, 0, 0);
  if (tint) { x.globalCompositeOperation = 'soft-light'; x.fillStyle = tint; x.fillRect(0, 0, DW, DH); x.globalCompositeOperation = 'source-over'; }
  vignette(x, vig, vcx, vcy); x.restore(); grain(x, grainAmt, seed);
}

// --- ornament: guilloche bands -------------------------------------------------
// returns arrays of points for a woven band around a closed centre curve r(theta)
function guillocheBand(cx, cy, rx, ry, { n = 48, amp = 14, strands = 3, steps = 1400, harmonics = 1, rot = 0 } = {}) {
  const lines = [];
  for (let s = 0; s < strands; s++) {
    const pts = [], ph = s / strands * TAU;
    for (let i = 0; i <= steps; i++) {
      const th = i / steps * TAU, w = Math.sin(n * th + ph) * amp + (harmonics > 1 ? Math.sin(n * harmonics * th + ph * 2) * amp * 0.35 : 0);
      const c = Math.cos(th + rot), sn = Math.sin(th + rot);
      pts.push([cx + c * (rx + w), cy + sn * (ry + w), th]);
    }
    lines.push(pts);
  }
  return lines;
}
function rosette(cx, cy, R, { petals = 12, loops = 5, amp = 0.35, steps = 1800 } = {}) {
  const pts = [];
  for (let i = 0; i <= steps; i++) { const th = i / steps * TAU * loops, r = R * (1 - amp + amp * Math.cos(petals / loops * th)); pts.push([cx + Math.cos(th) * r, cy + Math.sin(th) * r]); }
  return pts;
}
function strokePts(ctx, pts, w, color, alpha = 1) {
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.lineWidth = w; ctx.strokeStyle = color; ctx.globalAlpha = alpha; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.stroke(); ctx.globalAlpha = 1;
}
