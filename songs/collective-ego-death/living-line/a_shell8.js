// Movement II: the architecture of being someone. Pre-chorus, chorus 1 and post-chorus, 50.7 s to 94.6 s.
// Her own outline is redrawn again and again until it is a shell (each ring is cut on screen); it cinches on every beat,
// trembles at its tightest, gives on "Nothing human laid to rest", lets go all the way round in the post-chorus while the
// credentials come off as dust, and the one line that was her outline lifts off and travels on.
// FOURTH CUT (Nov 30): a copy of a_shell.js (the third cut's scene, left as it is) with the new her (f_people.js). While the shell
// holds her she is the statue of approved look card 3: the pixie, her striped turtleneck, eyes closed. When it lets go
// (86.6 s on) life comes into her from the crown down: warm skin, open eyes, her hair down in long loose waves, and the stripes
// give way to her plain grey sweater (her note of Nov 29: "more modern jeans and grey sweater"). Needs people and cut4.
// SIXTH CUT (Dec 1, 2026). Written by make_shell6.py from a_shell4.js, which is not touched. Adita asked for every scene to
// be watched for emotion and effect; here the shell let her go and she was alive for two seconds before the picture left
// her, and the line lifted off across her face. From 85.0 s on (nothing before that is changed):
//   85.47  life comes into her from the crown down, a little earlier; her eyes are still closed
//   88.24  on the beat, she opens her eyes. The camera stays with her and comes slowly closer; she blinks once (90.4)
//   91.0   "...so much more": the line lifts off her. It passes BEHIND her (she is cut out of the line layer), and it
//          loses the shape of her face as it leaves, so no second profile hangs in front of her
//   91.6   the camera rises with the line; she leaves the frame below it; the line travels on alone from 93.6
// Request (only the frames that change): test anim shell6 people,cut4,a_shell6 1.25 820 1052 10 1
// EIGHTH CUT (Dec 1, 2026). Written by make_shell8.py from a_shell6.js, which is not touched. Needs people8 (her face redrawn) and cut4.
// Every frame before 85.0 s is the sixth cut's. From there: alive, she has the new face; at 88.2 her lid lifts (it was a dissolve
// between two drawings); from 88.9 the beginning of a smile.
// Request (only the frames that change): test anim shell8 people8,cut4,a_shell8 1.25 820 1052 10 1
const CREDS_A6 = 'MAGNA CUM LAUDE  ·  FIRST IN CLASS  ·  SENIOR VICE PRESIDENT  ·  AWARD-WINNING  ·  TOP ONE PERCENT  ·  GIFTED  ·  VERIFIED  ·  BEST IN SHOW  ·  DISTINGUISHED FELLOW  ·  EXCEEDS EXPECTATIONS  ·  RANKED No. 1  ·  ';
AN.shell8 = (() => {
  const F0 = 1217, FPS = 24, T0 = F0 / FPS /* 50.71 s */, DUR = 43.875 /* to film frame 2270 = 94.58 s */, TCH = 1423 / FPS /* chorus 1 */, TR = TCH + 18.2 /* shell released */, TEND = T0 + DUR, K = 66, yB = 1460, TC = 70.84;
  const CINCH = [60.12, 60.7, 61.25, 61.81, 62.37, 62.9, 63.46, 64.02, 64.58, 65.13, 65.67, 66.22, 66.78, 67.31, 67.87, 68.43, 68.99, 69.54, 70.08];
  const STEP = CINCH.map((b, i) => (i < 14 ? 0.0245 : 0.019) * (i % 4 === 0 ? 1.35 : 0.9));
  const eoc = x => { x = clamp(x); return 1 - (1 - x) ** 3; }, ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
  const tauPre = ts => { let v = 1 + 0.012 * Math.sin(ts * TAU * 0.27) * smooth(61.5, 59.5, ts) + 0.04 * Math.sin(Math.PI * clamp((ts - 62.15) / 1.25)) ** 2; for (let i = 0; i < CINCH.length; i++) v -= STEP[i] * (1.35 * eoc((ts - CINCH[i]) / 0.16) - 0.35 * eoc((ts - CINCH[i] - 0.16) / 0.3)); return v; };
  const tauC = tauPre(TC), tauMin = 1 - STEP.reduce((a, b) => a + b, 0);
  const tauAt = ts => { if (ts <= TC) return tauPre(ts); const x = clamp((ts - TC) / (TR - TC)); return tauC + (1.07 - tauC) * (0.1 * eoc(x / 0.05) + 0.9 * ss(x)); };
  // when each ring is cut: two slow ones for the two "I said" lines, a quickening, then the flood on "etched another one in steel"
  const tStart = k => k === 0 ? -1e9 : k === 1 ? 51.29 : k === 2 ? 53.5 : k < 9 ? 55.17 + (k - 3) * 0.278 : 56.84 + 2.66 * Math.pow((k - 9) / 56, 0.6), tDur = k => lerp(1.45, 0.42, smooth(2, 30, k));
  let prim = null, drawSil, fld, nz, levels0, Hc, pc, hc, hcW, hcC, fH8, hf, sheen, tmpW, tmpE, mS, mW, advCache = {};
  const M0A = 91.0, M0B = 93.5, SL0 = 91.58, WARM0 = 85.47, WARMD = 2.77; // the line lifts off; the camera rises with it; life comes in
  // the view (second cut). M = how large the picture is drawn, (GX, GY) = the point of the plate at the centre of the screen.
  // Close on her while the first rings are cut, closer still on the burin as they quicken, then far back as the shell floods out
  // into a whole arch around her; in on every cinch of the chorus until it presses at her face; out again as it lets go.
  const VM = pchip([[T0, Math.log(1.38)], [54.6, Math.log(1.5)], [56.6, Math.log(2.0)], [58.2, Math.log(1.05)], [59.8, Math.log(0.52)], [62.0, Math.log(0.53)], [66.6, Math.log(0.58)], [68.2, Math.log(0.7)], [70.5, Math.log(1.18)], [72.6, Math.log(1.0)], [77.5, Math.log(0.6)], [85.0, Math.log(0.74)], [89.0, Math.log(0.92)], [92.8, 0], [94.7, 0]], 0);
  const GX = pchip([[T0, 1110], [54.6, 1150], [56.6, 1300], [58.2, 1150], [59.8, 1040], [66.6, 1060], [68.2, 1090], [70.5, 1165], [72.6, 1120], [77.5, 1040], [85, 1090], [89, 1080], [92.8, 960], [94.7, 960]], 0);
  const GY = pchip([[T0, 422], [54.6, 400], [56.6, 300], [58.2, 320], [59.8, 257], [66.6, 330], [68.2, 360], [70.5, 400], [72.6, 380], [77.5, 300], [85, 360], [89, 440], [92.8, 540], [94.7, 540]], 0);
  // the camera moves slowly around her through the chorus and back as the shell lets go
  const TL = pchip([[T0, 0.12], [56.6, 0.2], [59.8, 0.05], [64, 0.1], [70.4, 0.16], [77.5, 0.08], [85, 0.1], [90.5, 0.04], [94.7, 0.04]], 0);
  const YW = pchip([[T0, -0.11], [56.6, -0.22], [59.8, 0], [61, -0.1], [70.4, 0.2], [77.5, -0.06], [85, 0.1], [90.5, 0], [94.7, 0]], 0);
  // SIXTH CUT: from 85 s the camera stays with her and comes a little closer while she is alive, then rises with the line.
  // Written as a difference from the fourth cut's camera that is zero up to 85 s, so every frame before that is unchanged.
  const dK = (P, keys) => { const d = pchip([[85.0, 0], ...keys.map(([t, v]) => [t, v - P(t)]), [93.6, 0], [94.7, 0]], 0); return ts => P(ts) + (ts > 85 ? d(ts) : 0); };
  const VM6 = dK(VM, [[88.3, Math.log(0.95)], [91.5, Math.log(1.07)]]), GX6 = dK(GX, [[88.3, 1084], [91.5, 1086]]), GY6 = dK(GY, [[88.3, 428], [91.5, 424]]);
  // her picture as a mask with a hard edge (the soft light round her is not her): what the line passes behind
  const hardMask = img => { const [c, x] = mk(img.width, img.height); x.drawImage(img, 0, 0); const id = x.getImageData(0, 0, c.width, c.height), d = id.data; for (let i = 3; i < d.length; i += 4) { const a = (d[i] - 150) / 80; d[i] = a <= 0 ? 0 : a >= 1 ? 255 : Math.round(255 * a); d[i - 1] = d[i - 2] = d[i - 3] = 255; } x.putImageData(id, 0, 0); return c; };
  const init = async () => {
    drawSil = stoneSil(1120, 436, 1.72, -0.12); fld = makeField(drawSil, { x0: -900, y0: -1010, x1: 2900, y1: 1500 }); nz = makeNoise(21);
    levels0 = []; { let d = 6; for (let k = 0; k <= K; k++) { levels0.push(d); d += 6.4 + 0.25 * k; } }
    Hc = drawSil.T([-10, -20]);
    sheen = (x, y) => 0.1 + 1.15 * Math.exp(-(((x - 1240) / 640) ** 2 + ((y - 450) / 500) ** 2)) + 0.3 * Math.exp(-(((x - 640) / 420) ** 2 + ((y - 330) / 330) ** 2));
    const [p, px] = mkD(); plate(px, { base: [12, 11, 14], tint: [50, 20, 26], sheen: (x, y) => 0.62 * Math.exp(-(((x - 1150) / 680) ** 2 + ((y - 520) / 480) ** 2)) }); pc = p;
    hc = tallHer(1120, 436, 1.72, -0.12, { life: STONE, hair: 'pixie', eye: 0 }); hcW = tallHer(1120, 436, 1.72, -0.12, { life: 0.8, hair: 'long', wear: 'sweater', fx: { noEye: true, noMouth: true } }); fH8 = bustOf(HER, 1120, 436, 1.72, -0.12, 1); /* EIGHTH CUT: alive, without her eye and her mouth: they are drawn frame by frame */ tmpW = [mk(hc.width, hc.height), mk(hc.width, hc.height)]; // she is rendered twice: the statue she is while the shell holds her, and the first warmth when it lets go
    tmpE = mk(hc.width, hc.height); mS = hardMask(hc); mW = hardMask(hcW); // and a third time alive with her eyes still closed, so that she can open them
    hf = heightField(hc, { blur: 30, gain: 80, dh: BUST_H }); // she stands a little proud of the plate: as the camera turns she moves against the rings
  };
  const Rw = (x, y) => { const c = Math.cos(Math.atan2(y - Hc[1], x - Hc[0]) + 0.62); return Math.pow(clamp((c + 0.30) / 1.30), 1.1); };
  const pattern = ['rule', 'gui', 'rule', 'chain', 'rule', 'tick', 'text', 'rule', 'gui', 'dots', 'rule', 'text', 'chain', 'tick'];
  // text laid at absolute arc positions, so it stays put on its ring while the ring moves
  const textAbs = (ctx, base, s, font, color, phase, lam, k) => {
    ctx.save(); ctx.font = font; ctx.fillStyle = color; ctx.textBaseline = 'middle';
    const adv = advCache[font] || (advCache[font] = (() => { const a = []; let x = 0; for (const ch of CREDS_A6) { const w = ctx.measureText(ch).width + (parseFloat(font.split(' ')[1]) * 0.126); a.push([ch, x + w / 2, w]); x += w; } a.P = x; return a; })());
    const n = base.length, s0 = s[0], s1 = s[n - 1]; let i = 0;
    for (let m = Math.floor((s0 - phase) / adv.P); m <= Math.ceil((s1 - phase) / adv.P); m++) for (const [ch, mid] of adv) {
      const pos = phase + m * adv.P + mid; if (pos < s0 + 2 || pos > s1 - 2 || ch === ' ') continue;
      while (i < n - 2 && s[i + 1] < pos) i++; while (i > 0 && s[i] > pos) i--;
      const lm = lam[i]; if (lm > 0.74) continue;
      const l = (s[i + 1] - s[i]) || 1, t = (pos - s[i]) / l; let x = lerp(base[i][0], base[i + 1][0], t), y = lerp(base[i][1], base[i + 1][1], t), a = Math.atan2(base[i + 1][1] - base[i][1], base[i + 1][0] - base[i][0]);
      if (lm > 0.001) { // the ring is letting go here: the letter lifts off outward, turns and thins to nothing
        const h1 = hash1(m * 7.13 + mid * 0.731 + k * 3.7), h2 = hash1(m * 3.31 + mid * 1.37 + k * 9.1), tx = Math.cos(a), ty = Math.sin(a), q = Math.pow(lm, 1.2), o = q * (26 + 150 * h1), v = q * 90 * (h2 - 0.5);
        x += ty * o + tx * v; y += -tx * o + ty * v; a += q * 3 * (h2 - 0.5); ctx.globalAlpha = 1 - smooth(0.06, 0.74, lm);
      } else ctx.globalAlpha = 1;
      ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.textAlign = 'center'; ctx.fillText(ch, 0, 0); ctx.restore();
    }
    ctx.restore();
  };
  // the opening of the shell: as first drawn up to 80% of the release, then it eases to the same end instead of stopping
  // on one frame; and "fully open" is approached softly, so the last of it does not stop on one frame either
  const R0 = 0.8, G0 = Math.pow(R0, 1.5), gOf = ts => { const r = (ts - TC) / (TR - TC); return r <= 0 ? 0 : 1.3 * (r <= R0 ? Math.pow(r, 1.5) : G0 + (1 - G0) * (1 - Math.exp(-(r - R0) * 1.5 * Math.sqrt(R0) / (1 - G0)))); };
  const sat1 = q => { const x = q - 1, k = 0.08; return Math.max(0, q - (x > 30 * k ? x : k * Math.log1p(Math.exp(x / k)))); };
  const buildLines = (L, ts, wx, wy, tips, V) => {
    const gb = smooth(76.5, 84.5, ts), khMin = lerp(1.3, -10.5, smooth(82.5, 88.5, ts)), dr = 1500 * Math.pow(clamp((ts - TR) / 14), 1.7), m0 = smooth(M0A, M0B, ts);
    const vz = V.z, wk = clamp(Math.pow(vz, -0.55), 1, 1.5), XS = p => [(p[0] + wx - V.cx) * vz + 960, (p[1] + wy - V.cy) * vz + 540], w0 = lerp(1.5, Math.max(1.5, 2.6 / vz), smooth(T0, T0 + 2.5, ts));
    L.save(); L.translate(960, 540); L.scale(vz, vz); L.translate(wx - V.cx, wy - V.cy); prim = null; let primPts = null;
    const rho = clamp((ts - TC) / (TR - TC)), g = gOf(ts), tau = tauAt(ts), tens = clamp((1 - tau) / (1 - tauMin)), trem = 1.15 * tens * tens * smooth(0.25, 0.05, rho);
    const dOf = k => levels0[k] * tauAt(ts - k * 0.005);
    for (let k = 0; k < K; k++) {
      const u = ts >= TCH + 0.7 ? 1 : ss((ts - tStart(k)) / tDur(k)); if (u <= 0 || (k && ts > 90.6)) continue;
      const fade = k ? clamp((ts - (85.2 + (K - k) * 0.05)) / 3.6) : 0;
      const keep = k % 3 === 0 || k === K - 1, d = dOf(k), inc = dOf(k + 1) - d, inc0 = levels0[k + 1] - levels0[k], A = 0.41 * inc, A0 = 0.41 * inc0;
      let sx = null, pf = fld.F(fld.x0 + 12, yB);
      if (pf <= d) continue;
      for (let x = fld.x0 + 14; x < 1100; x += 2) { const fv = fld.F(x, yB); if (fv <= d) { sx = x - 2 + 2 * (pf - d) / ((pf - fv) || 1); break; } pf = fv; }
      if (sx === null) continue;
      let raw = traceLevel(fld, d, [sx, yB], { stopY: yB + 6 });
      if (raw.length < 40) continue;
      raw = smoothPts(smoothPts(raw, Math.round(3 + Math.min(k, 46) * 0.8), 4), Math.round(2 + Math.min(k, 46) * 0.5), 4);
      let base = [], lam = [], spMax = 0;
      for (let i = 0; i < raw.length; i++) {
        const p = raw[i], kh = lerp(K + 6, khMin, sat1(lerp(Rw(p[0], p[1]), 1, gb) * g)), l = k ? smooth(kh, kh + 10, k) : 0, nl = Math.hypot(p[2], p[3]) || 1, nx = p[2] / nl, ny = p[3] / nl;
        const over = Math.max(0, k - kh), sp = Math.pow(l, 1.5) * Math.pow(over, 1.32) * 4.4 + l * dr * (0.35 + over / 40) + (l > 0 ? 44 * l * nz(i * 0.003 + k * 0.31, ts * 0.2) : 0) + trem * (1 - l) * Math.sin(i * 0.33 + k * 1.3 - ts * TAU * 5.2);
        if (sp > spMax) spMax = sp; let x = p[0] + nx * sp, y = p[1] + ny * sp;
        const a = -0.34 * l * l * clamp(over / 26), ca = Math.cos(a), sa = Math.sin(a), dx = x - Hc[0], dy = y - Hc[1];
        base.push([Hc[0] + dx * ca - dy * sa, Hc[1] + dx * sa + dy * ca]); lam.push(l);
      }
      if (g > 0.02) { const rs = Math.round(clamp(26 + 0.3 * spMax, 26, 170)), sm = smoothFast(smoothFast(base, rs), rs); // the further a ring has gone, the calmer its curve: no folds, no tangles
        for (let i = 0; i < base.length; i++) { const t = Math.pow(lam[i], 0.8); if (t > 0) base[i] = [lerp(base[i][0], sm[i][0], t), lerp(base[i][1], sm[i][1], t)]; } }
      let n = base.length, s = arcLen(base);
      { let i0 = 0, best = 1e9; for (let i = 0; i < n; i++) if (base[i][1] < Hc[1]) { const dd = Math.abs(base[i][0] - Hc[0]); if (dd < best) { best = dd; i0 = i; } } const o = s[i0]; for (let i = 0; i < n; i++) s[i] -= o; } // arc length measured from the crown: ornament stays put
      if (k === 0 && m0 > 0) { // the primary line opens like a lifted necklace and becomes the travelling wave; she slides out of frame below it
        const EX = 110, N = 400 + 2 * EX, O0 = resample(base, 400).map(XS), sp0 = Math.hypot(O0[1][0] - O0[0][0], O0[1][1] - O0[0][1]), on = (p, q, j) => { const l = Math.hypot(p[0] - q[0], p[1] - q[1]) || 1; return [p[0] + (p[0] - q[0]) / l * sp0 * j, p[1] + (p[1] - q[1]) / l * sp0 * j]; };
        const O = []; for (let i = 0; i < N; i++) { const j = i - EX; O.push(j < 0 ? on(O0[0], O0[5], -j) : j > 399 ? on(O0[399], O0[394], j - 399) : O0[j]); }
        const Om = smoothFast(O, 30), sx = 2240 / 399, Wv = travelWave(ts, lerp(118, 540, ss((ts - 91.5) / (TEND - 91.5))), m0, N, -160 - EX * sx, 2080 + EX * sx), pts = [];
        for (let i = 0; i < N; i++) { const mi = ss(clamp(m0 * 1.55 - 0.5 * (Math.hypot(2 * (i - EX) / 399 - 1.04, 0.16) - 0.16))), me = smooth(0, 0.3, mi), ox = lerp(O[i][0], Om[i][0], me), oy = lerp(O[i][1], Om[i][1], me); pts.push([lerp(ox, Wv[i][0], mi), lerp(oy, Wv[i][1], mi), lerp(w0 * vz, TW, m0)]); }
        primPts = pts; prim = pts.map(q => [q[0], q[1]]); prim.a = m0; continue; // drawn in screen space after the view is put away
      }
      if (u < 1) { // the ring is still being cut: odd rings run the other way round her head
        const nv = Math.max(2, Math.round(u * n)), a0 = k & 1 ? n - nv : 0; base = base.slice(a0, a0 + nv); lam = lam.slice(a0, a0 + nv); s = s.slice(a0, a0 + nv); n = nv;
        const tp = base[k & 1 ? 0 : nv - 1]; tips.push([...XS(tp), smooth(1, 0.9, u) * smooth(0, 0.05, u)]);
      }
      const frame = i => { const a = base[Math.max(0, i - 1)], b = base[Math.min(n - 1, i + 1)]; let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; return [tx / l, ty / l]; };
      const wT = 1 + 0.2 * tens, hot = 0.25 * tens;
      const curve = (offFn, w, aMul = 1, col0 = '#D09A52') => {
        let chunk = [], cl = 0;
        const flush = () => { if (chunk.length > 1) { const m = cl / chunk.length, al = aMul * lerp(1, 0.82, m) * (1 - fade * Math.min(1, m * 2.5)) * (keep ? 1 : 1 - smooth(0.12, 0.6, m)); if (al > 0.01) ribbon(L, chunk, mix(mix(col0, '#F2D699', hot), '#F2D699', m), al); } };
        for (let i = 0; i < n; i++) {
          const [tx, ty] = frame(i), o = offFn ? offFn(i) : [0, 0], orn = (1 - lam[i]) ** 2;
          chunk.push([base[i][0] + ty * o[0] * orn + tx * o[1] * orn, base[i][1] - tx * o[0] * orn + ty * o[1] * orn, w * wT * wk * (keep ? lerp(1, Math.max(1, 4.2 / (vz * w * wk)), Math.pow(lam[i], 0.7)) : lerp(1, 0.8, lam[i]))]); cl += lam[i];
          if (chunk.length >= 36) { flush(); chunk = [chunk[chunk.length - 1]]; cl = lam[i]; }
        }
        flush();
      };
      const type = k < 3 ? 'rule' : pattern[(k - 3) % pattern.length];
      if (k === 0) curve(null, w0 / (wT * wk), 1, '#E8BE7A'); // the primary filament: her own outline, the line the film follows
      else if (k >= 12 && (k % 12 === 0 || k === K - 1)) { curve(null, k === K - 1 ? 3.4 : 2.8, 1, '#E2B467'); curve(() => [A * 0.95, 0], 0.7); curve(() => [-A * 0.95, 0], 0.7); } // hoops: heavy bands the eye can follow as the shell cinches, and its outer rim
      else if (type === 'rule') curve(null, k < 3 ? 1.05 : 1.6);
      else if (type === 'gui') { const wl = Math.max(16, A0 * 4.2); for (let j = 0; j < 3; j++) curve(i => [A * Math.sin(TAU * s[i] / wl + j * TAU / 3), 0], 0.85, 0.8); }
      else if (type === 'chain') { const om = TAU / (A0 * 2.3); curve(i => [A * 0.9 * Math.cos(om * s[i]), A * 1.25 * Math.sin(om * s[i])], 0.8); }
      else if (type === 'dots') {
        curve(null, 0.75);
        for (let i = 1; i < n; i++) if (Math.floor(s[i] / 5.2) !== Math.floor(s[i - 1] / 5.2)) { const orn = (1 - lam[i]) ** 2; if (orn < 0.1) continue; L.globalAlpha = orn; L.fillStyle = '#E2B467'; L.beginPath(); L.arc(base[i][0], base[i][1], Math.min(2.1, A * 0.42), 0, TAU); L.fill(); } L.globalAlpha = 1;
      } else if (type === 'tick') {
        curve(null, 1.15); L.beginPath();
        for (let i = 1; i < n; i++) { const c = Math.floor(s[i] / 4.6); if (c !== Math.floor(s[i - 1] / 4.6)) { const orn = (1 - lam[i]) ** 2; if (orn < 0.25) continue; const [tx, ty] = frame(i), len = (((c % 5) + 5) % 5 ? A * 1.0 : A * 1.9); L.moveTo(base[i][0], base[i][1]); L.lineTo(base[i][0] + ty * len, base[i][1] - tx * len); } }
        L.lineWidth = 0.65 * wT * wk; L.strokeStyle = '#D9A55C'; L.stroke();
      } else if (type === 'text') {
        curve(() => [A, 0], 0.6); curve(() => [-A, 0], 0.6);
        textAbs(L, base, s, `600 ${Math.max(6.5, A0 * 1.75).toFixed(1)}px Cormorant`, '#E4B870', (k * 37) % 211, lam, k);
      }
    }
    L.restore();
    if (primPts) ribbon(L, primPts, PRIMARY);
    let pulse = 0; if (ts < TC) for (const b of CINCH) if (ts >= b) pulse = Math.max(pulse, Math.exp(-(ts - b) / 0.13));
    return [tens, pulse];
  };
  const frame = async (f) => {
    const ts = T0 + f / FPS + SUBT, sl = ss((ts - SL0) / (TEND - SL0)), wx = -160 * sl, wy = 1250 * sl, tips = [];
    // the scene opens on the camera the first movement ends on (a lens zoom); within three seconds that becomes the view
    const a0 = ss((ts - T0) / 3), tl = TL(ts), yw = YW(ts) + 0.015 * a0 * Math.sin(ts * 0.4), rl = 0.01 * (1 - smooth(59, 62, ts));
    const zc = lerp(1.38, 1.01 + 0.9 * Math.abs(tl) + 0.62 * Math.abs(yw) + 2 * Math.abs(rl), a0), ccx = lerp(1110, 960, a0), ccy = lerp(422, 540, a0);
    const vz = Math.exp(VM6(ts)) / zc, V = { z: vz, cx: GX6(ts) - (ccx - 960) / vz, cy: GY6(ts) - (ccy - 540) / vz };
    const hs = [(1099 + wx - V.cx) * vz + 960, (404 + wy - V.cy) * vz + 540]; // where her head is on the plate as drawn
    const [lc, L] = mkD(), [tens, pulse] = buildLines(L, ts, wx, wy, tips, V), [oc, out] = mkD();
    // she: the statue, then alive from the crown down; her eyes open on the beat at 88.24 and she blinks once
    const ho = 1 - smooth(92.4, 93.6, ts), warm = ss((ts - WARM0) / WARMD), eo = smooth(88.2, 88.52, ts) * (1 - smooth(90.36, 90.45, ts) * (1 - smooth(90.5, 90.66, ts))), ov = smooth(WARM0, 86.6, ts);
    let live = hcW; if (warm > 0) { const [c, x] = tmpE, sm = 0.4 * smooth(88.9, 90.8, ts); // EIGHTH CUT: her lid lifts, and the beginning of a smile comes
      x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.clearRect(0, 0, c.width, c.height); x.drawImage(hcW, 0, 0);
      x.setTransform(S, 0, 0, S, 0, 0); eye8(x, fH8, { open: eo }); mouth8(x, fH8, { smile: sm });
      const pk = 1 - smooth(91.3, 91.62, ts); if (pk > 0) { x.save(); x.globalCompositeOperation = 'destination-over'; x.globalAlpha = pk; x.fillStyle = 'rgb(150,106,90)'; const p = fH8.T([93.9, 35.2]); // under her nose, behind her: skin in shadow where the line bridges the hollow
        x.beginPath(); x.ellipse(p[0], p[1], 5 * fH8.sc, 9 * fH8.sc, fH8.rot, 0, TAU); x.fill(); x.restore(); }
      x.setTransform(1, 0, 0, 1, 0, 0); live = c; }
    const herOn = (ctx, a, b, al) => { ctx.setTransform(S * vz, 0, 0, S * vz, S * (960 + (wx - V.cx) * vz), S * (540 + (wy - V.cy) * vz)); ctx.imageSmoothingQuality = 'high';
      if (warm <= 0 || warm >= 1) { ctx.globalAlpha = al; ctx.drawImage(warm <= 0 ? a : b, 0, 0, DW, BUST_H); ctx.globalAlpha = 1; } else wipePair(ctx, a, b, warm * 0.9, tmpW, { dw: DW, dh: BUST_H, alpha: al, dir: [0.1, 1], soft: 0.13, lag: 0.05 }); };
    if (ov > 0 && sl < 1 && ho > 0) { L.save(); L.globalCompositeOperation = 'destination-out'; herOn(L, mS, mW, ov * ho); L.restore(); } // the lines pass behind her
    const pa = smooth(T0, 58.5, ts) * (1 - smooth(87.6, 89.8, ts)); // burgundy is earned as the shell is built and goes when it has gone
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(neutralPlate(), 0, 0); if (pa > 0) { out.globalAlpha = pa; out.drawImage(pc, 0, 0); out.globalAlpha = 1; }
    out.restore();
    if (prim) halo(out, prim, prim.a); // the line's own light, behind her
    if (sl < 1) { out.save(); herOn(out, hc, live, ho); out.restore(); } // the light leaves her before the frame's edge reaches her head
    const rk = rake(ts); rk.paint(out);
    const lift = Math.max(sl, smooth(M0A, M0B, ts)), sq = Math.pow(vz, 0.6), rel = 0.85 * smooth(TC, TC + 7, ts), sh = (x, y) => lerp(Math.max(sheen(1099 + (x - hs[0]) / sq, 404 + (y - hs[1]) / sq), rel), 1.1, lift) * (1 + rk.f(x, y)); // once it gives, the rings carry their own light out to the edge of the frame
    const hand = smooth(91.6, 94.3, ts), az = lerp(-0.55 + azDrift(ts), azHand(ts), hand);
    inlay(out, lc, relief(lc, { sheen: sh, az, glintLo: lerp(0.22, HAND.glintLo, hand), glintHi: lerp(1.45 + 0.3 * tens, HAND.glintHi, hand), specCol: [255, lerp(226, HAND.specCol[1], hand), lerp(168, HAND.specCol[2], hand)] }), { bloom: [lerp(0.3 + 0.1 * tens + 0.12 * pulse, HAND.bloom[0], hand), lerp(0.36 + 0.08 * pulse, HAND.bloom[1], hand)], az });
    sparks(out, tips, 15 * clamp(Math.sqrt(vz), 0.8, 1.5));
    const mac = smooth(55.0, 56.4, ts) * (1 - smooth(57.0, 58.6, ts)); // the close pass while the rings are etched; the hand-off
    const own = { tilt: tl, yaw: yw, roll: rl, zoom: zc, cx: ccx, cy: ccy, focus: lerp(10, 0, a0), range: lerp(560, 380, mac), maxBlur: lerp(9, 13, mac) };
    const cam = camera(oc, { ...camMix(own, handCam(ts), hand), bgColor: [9, 8, 10], height: sl < 1 && a0 > 0 ? (u, v) => a0 * vz * hf((u - 960) / vz + V.cx - wx, (v - 540) / vz + V.cy - wy) : null });
    finish(cam, { vig: lerp(0.82 + 0.08 * tens, 0.8, sl), vcx: lerp(lerp(1100, clamp(hs[0], 700, 1220), a0), 960, Math.max(sl, hand)), vcy: lerp(lerp(520, clamp(hs[1], 400, 640), a0), 540, Math.max(sl, hand)), seed: F0 + f });
    return cam;
  };
  return { init, frame, T0, F0, FPS, DUR, frames: Math.round(DUR * FPS) };
})();
