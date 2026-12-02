// Movement VI: the line learns to connect. Final chorus (key change) and post-chorus, 183.71 s to 222.08 s.
//   183.7  the key change: the line that was her outline lets go of her and unfurls, like a fern, into one long bough
//          arching over her. She was there all along: the light comes up on her as the line leaves.
//   186    colour arrives. Leaves, hanging boughs and blossoms grow along the line as the camera rides it.
//   193    past the last leaves the branches thin into filaments that end in points of light
//   196.0  "We don't need a gold star": the tip of the line draws one small engraved star. The camera approaches.
//   200.0  "We already are one": it is a real star. Its light crosses the whole composition, every tip answers, and the
//          canopy turns into stars: each leaf keeps a point of light as its drawing thins. The camera pulls far back.
//   209.1  "Nothing missing here in me": back to her. No outline, and the same points of light.
//   212    the final harmonies: a slow pull back to the whole of it. (Hard cut to the toaster at 222.08.)
// Depth: a far layer of soft foliage behind the drawing, moving at half the camera's speed.
// World coordinates are the final wide frame. The scene opens on the frame the build left: her outline at (985, 430).
// FOURTH CUT (Nov 30): a copy of a_connect.js (the third cut's scene, left as it is) with the new her (f_people.js): alive, her
// hair down in long loose waves, in her grey sweater. The outline the line lets go of is her outline with her hair down.
// Needs people and cut4.
// SIXTH CUT (Dec 1, 2026). Written by make_connect6.py from a_connect4.js, which is not touched. Adita asked for every scene
// to be watched for emotion and effect. Under "We already are one / Nothing missing here in me" she stood with her eyes
// open, lit flat, and the red of her jaw was the strongest colour in the frame. From 203.0 s (nothing before is changed):
//   203-206   the star's light reaches her: warm on her brow, nose and cheek, the night at the back of her head; the red
//             of her jaw softens to the warm of her cheek
//   209.9     "Nothing missing here in me": she closes her eyes into the light (to 210.5)
//   209.6     light begins to fall from the canopy, slowly, like blossom; some of it settles in her hair and stays
// Look frame (one frame, for Adita to approve before the scene is built): test anim connect6 people,cut4,a_connect6 1.25 713 713 1 1
// EIGHTH CUT (Dec 1, 2026). Written by make_connect8.py from a_connect6.js, which is not touched. Her note after the seventh
// cut: "Why don't you make it spectacular then show it to me again". Needs people8 (her face redrawn) and cut4.
//   all through  her face is the redrawn one; her head and shoulders are drawn a second time, 1.8 times larger (hcHi),
//             over the wide picture of her, so that the camera can come close without the drawing going soft
//   186.6, 205.4  she blinks
//   203.4     the star's light has reached the blossoms: they begin to let their petals go. The petals cross the frame
//             slowly on a breeze toward her; none passes in front of her face
//   209.8     "Nothing missing here in me": her lid comes down (to 210.8); from 210.2 a smile comes
//   209-214.4 the camera comes in to a true close-up; petals come to rest in her hair
//   213.8     a tear of light gathers under her lashes and runs down her cheek (to 219.4)
//   217.4     the camera lets go, back to the whole of it; the canopy dims from 215
// Request (whole scene): test anim connect8 people8,cut4,a_connect8 1.25 0 920 10 1
AN.connect8 = (() => {
  const F0 = 4409, FPS = 24, T0 = F0 / FPS /* 183.71 s */, FE = 5330 /* 222.08 s */, DUR = (FE - F0) / FPS;
  const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); }, eo = x => { x = clamp(x); return 1 - (1 - x) ** 3; };
  const Z0 = 0.7, C0 = [430 - 25 / Z0, 640 + 110 / Z0], HO = 240; // the opening camera; her figure is rendered HO px higher than it sits
  const TIG = 199.95, WV = 1400, V = 250, N = 600; // the star ignites; how fast its light crosses the world; growth speed; points on the line
  const irid = t => { const c = ['#C9A461', '#5FAE7C', '#2E9E78', '#49BFA8', '#7FA6D8', '#A58AD0', '#E6D2B0'], u = clamp(t, 0, 0.999) * 6, i = u | 0; return mix(c[i], c[i + 1], u - i); };
  const pchip = (K, m0 = null) => { // monotone cubic through keys [[t, v], ...]
    const n = K.length, h = [], d = [], m = new Array(n);
    for (let i = 0; i < n - 1; i++) { h.push(K[i + 1][0] - K[i][0]); d.push((K[i + 1][1] - K[i][1]) / h[i]); }
    m[0] = m0 === null ? d[0] : m0; m[n - 1] = 0;
    for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (h[i - 1] + h[i]) * 3 / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]);
    return t => { if (t <= K[0][0]) return K[0][1]; if (t >= K[n - 1][0]) return K[n - 1][1]; let i = 0; while (t > K[i + 1][0]) i++; const x = (t - K[i][0]) / h[i], x2 = x * x, x3 = x2 * x;
      return (2 * x3 - 3 * x2 + 1) * K[i][1] + (x3 - 2 * x2 + x) * h[i] * m[i] + (-2 * x3 + 3 * x2) * K[i + 1][1] + (x3 - x2) * h[i] * m[i + 1]; };
  };
  let nz, O, TH0, DTH, DL0, DL1, Lo, ARCH, TH1, ROOT, TIP, ST, SV, SVP, segs = [], leaves = [], blooms = [], tips = [], dust = [], glints = [], fldH, wB, hc, hglow, hcHi, fbHi, tmpE, tmpW, MOTES = [], FALL = [], PET = [], LAND = [], inFace6, pB, far, camX, camY, camZ, starU;
  const EC0 = 209.8, EC1 = 210.8, KL0 = 203.0, KL1 = 206.0, MT0 = 209.6, PT0 = 203.4, QD0 = 215, QD1 = 221.6; // her eyes close; the star's light reaches her; the first point of light leaves the canopy; the first petal lets go; the canopy dims
  const KH = 1.8, HX = 640, HY = 465, SEAM0 = 880, SEAM1 = 978; // her head drawn larger: by how much, where on its own canvas, and where (world y) it gives way to the wide picture of her
  const TR0 = 213.8, TR1 = 219.4; // the tear // her eyes close; the star's light reaches her; the first point of light leaves the canopy
  const JAW6 = 0.2, LIFT6 = 0.3, KEY6 = 0.4, NGT6 = 0.72, RIM8 = 0.3; // how far her jaw softens; the star's light on her face; the night behind her head
  const tF = u => 186.1 + 6.9 * u; // when the growth that follows the line reaches a point of it

  const init = async () => {
    nz = makeNoise(77); const R = rng(1863);
    // her outline exactly as the build left it, moved into world coordinates
    const fB = (() => { const f = bustOf(HER, 985, 430, 1.05, -0.06, 1), H = herHair(f, 'long', null, { old8: true }), d = ctx => { ctx.fill(f.sil); H.drawHair(ctx); }; d.T = f.T; d.sil = f.sil; return d; })(), f0 = makeField(fB, { x0: 500, y0: 100, x1: 1500, y1: 1160 }); // EIGHTH CUT: her outline with her hair as the scene before drew it (the join stays exact)
    let sx = 600; for (let x = 510; x < 985; x += 2) if (f0.F(x, 1000) <= 4) { sx = x; break; }
    const scr = resample(smoothPts(traceLevel(f0, 4, [sx, 1000], { stopY: 1004 }), 3, 2).filter(p => p[1] < 790), 400);
    O = resample(scr.map(p => [(p[0] - 960) / Z0 + C0[0], (p[1] - 540) / Z0 + C0[1]]), N);
    const plen = P => { let l = 0; for (let i = 1; i < P.length; i++) l += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); return l; };
    Lo = plen(O); const A = O[0];
    // one smooth curve: a root below her, then the bough: up behind her, over her head, out to the right
    const ctl = [[60, 1740], [84, 1560], [118, 1400], [143, 1250], A, [136, 1000], [78, 850], [40, 700], [46, 545], [110, 405], [236, 308], [400, 245], [580, 212], [770, 204], [960, 220], [1130, 260], [1280, 318], [1420, 395], [1540, 480]];
    const all = crSample(ctl, 40), ia = 4 * 40, up = all.slice(ia);
    ROOT = all.slice(0, ia + 1).reverse(); // from A downward
    ARCH = resample(drawOn(up, Lo / plen(up))[0], N);
    const ang = P => { const a = []; for (let i = 0; i < N - 1; i++) a.push(Math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0])); for (let i = 1; i < N - 1; i++) { while (a[i] - a[i - 1] > Math.PI) a[i] -= TAU; while (a[i] - a[i - 1] < -Math.PI) a[i] += TAU; } return a; };
    const chord = P => { const a = []; for (let i = 0; i < N - 1; i++) a.push(Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1])); return a; };
    TH0 = ang(O); TH1 = ang(ARCH); DTH = TH1.map((v, i) => v - TH0[i]); DL0 = chord(O); DL1 = chord(ARCH);
    // the star at the tip of the line: its upper left point is where the line arrives
    TIP = ARCH[N - 1]; const tt = [TIP[0] - ARCH[N - 9][0], TIP[1] - ARCH[N - 9][1]], tl = Math.hypot(tt[0], tt[1]);
    const vv = k => { const a = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 24 : 58; return [Math.cos(a) * r, Math.sin(a) * r]; }, v8 = vv(8);
    ST = [TIP[0] + tt[0] / tl * 14 - v8[0], TIP[1] + tt[1] / tl * 14 - v8[1]];
    SV = []; for (let k = 0; k <= 10; k++) { const v = vv((8 + k) % 10); SV.push([ST[0] + v[0], ST[1] + v[1]]); }
    const raw = [TIP, ...SV]; SVP = []; for (let i = 0; i < raw.length - 1; i++) for (let k = 0; k < 6; k++) SVP.push([lerp(raw[i][0], raw[i + 1][0], k / 6), lerp(raw[i][1], raw[i + 1][1], k / 6)]); SVP.push(raw[raw.length - 1]);
    starU = pchip([[195.95, 0], [197.35, 1]], 0);
    // her: the same bust, in the world, rendered once. Below the frame she fades out softly.
    wB = aliveSil(430, 640, 1.5, -0.06); fldH = makeField(wB, { x0: -200, y0: 200, x1: 1000, y1: 1400, cell: 4 });
    const HOPT = { L: [0.74, -0.52, 0.42], life: 1, hair: 'long', wear: 'sweater' };
    const [h, hx] = mkD(); drawHer(hx, bustOf(HER, 430, 640 - HO, 1.5, -0.06, 1), HOPT); // alive: colour in her skin and hair. The whole of her, at the size of the wide frames
    hx.save(); hx.globalCompositeOperation = 'destination-out'; const gm = hx.createLinearGradient(0, 1085 - HO, 0, 1215 - HO); gm.addColorStop(0, 'rgba(0,0,0,0)'); gm.addColorStop(1, 'rgba(0,0,0,1)'); hx.fillStyle = gm; hx.fillRect(0, 1085 - HO, DW, DH); hx.restore(); hc = h;
    const [g0, gx0] = mk(); gx0.filter = `blur(${14 * S}px)`; gx0.drawImage(hc, 0, 0); hglow = g0;
    { // EIGHTH CUT: her head and shoulders again, KH times larger, without her eye and her mouth (they are drawn frame by frame: a lid that closes, a smile that comes).
      // On its canvas the point (HX, HY) is the world's (430, 640). Below her chin it gives way to the wide picture across a soft seam (in her hair and at her collar).
      const [h2, hx2] = mkD(); fbHi = bustOf(HER, HX, HY, 1.5 * KH, -0.06, 1); drawHer(hx2, fbHi, { ...HOPT, fx: { noEye: true, noMouth: true } });
      hx2.save(); hx2.globalCompositeOperation = 'destination-out'; const y0 = HY + (SEAM0 - 640) * KH, y1 = HY + (SEAM1 - 640) * KH, gs = hx2.createLinearGradient(0, y0, 0, y1); gs.addColorStop(0, 'rgba(0,0,0,0)'); gs.addColorStop(1, 'rgba(0,0,0,1)'); hx2.fillStyle = gs; hx2.fillRect(0, y0, DW, DH); hx2.restore(); hcHi = h2; tmpE = mk(); tmpW = mk(); }
    const inH = (x, y) => x > -200 && x < 1000 && y > 200 && y < 1400, FH = (x, y) => inH(x, y) ? fldH.F(x, y) : 999;
    // growth: everything that grows from the line
    const seg = (pts, o) => { let bx0 = 1e9, by0 = 1e9, bx1 = -1e9, by1 = -1e9, len = 0; pts.forEach((p, i) => { bx0 = Math.min(bx0, p[0]); bx1 = Math.max(bx1, p[0]); by0 = Math.min(by0, p[1]); by1 = Math.max(by1, p[1]); if (i) len += Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]); }); segs.push({ pts, len, bx0, by0, bx1, by1, ...o }); };
    const dST = (x, y) => Math.hypot(x - ST[0], y - ST[1]), skyTips = [];
    const shOf = limb => R() < 0.2 ? (R() * 4) | 0 : [0, 1, 0, 2, 3, 1, 0, 2][(limb + 8) % 8]; // ovate, lanceolate, round, frond: mostly one kind to a limb
    const addLeaf = (x, y, a, len, D, tR, hue, limb = 0) => { const sh = shOf(limb), lk = [1, 1.3, 0.82, 1.5][sh], ex = x + Math.cos(a) * len * lk, ey = y + Math.sin(a) * len * lk; if (dST(ex, ey) < 125 || dST(x, y) < 110 || FH(ex, ey) < 46 || FH(x, y) < 30) return; leaves.push({ x, y, a, len, tb: tR + D / V, hue, ph: R() * TAU, sh, ex, ey }); };
    const addBloom = (x, y, R0, rot, tb) => { if (dST(x, y) < 130 + R0 || FH(x, y) < 70 + R0) return false; blooms.push({ x, y, R: R0, rot, tb, k: (R() * 3) | 0, ph: R() * TAU }); return true; };
    const grow = (x, y, a, len, w, depth, kind, D, tR, hue, limb) => {
      const n = Math.max(6, Math.round(len / 7)), pts = [], st = len / n;
      for (let i = 0; i <= n; i++) {
        pts.push([x, y, Math.max(0.6, w * (1 - 0.3 * i / n))]); if (i === n) break;
        a += 0.05 * nz(x * 0.005 + depth * 3.1, y * 0.005 + hue * 7);
        if (kind === 'sky' && x < 1150) a += 0.09 * Math.sin(0.3 - a); if (kind === 'hang') a += 0.035 * Math.sin(Math.PI / 2 - a); else if (kind === 'twigH') a += 0.018 * Math.sin(Math.PI / 2 - a); else if (kind === 'up') a += 0.03 * Math.sin(-Math.PI / 2 - a);
        const d = dST(x, y); if (d < 190) a += 0.16 * (1 - d / 190) * Math.sin(Math.atan2(y - ST[1], x - ST[0]) - a);
        const fh = FH(x, y); if (fh < 110) { const g = fldH.grad(x, y); a += 0.2 * (1 - fh / 110) * Math.sin(Math.atan2(g[1], g[0]) - a); }
        x += Math.cos(a) * st; y += Math.sin(a) * st;
      }
      seg(pts, { D, tR, depth, kind, hue, limb }); const De = D + len, si = segs.length - 1;
      if (kind === 'sky') {
        if (depth >= 4 || x < -300 || x > DW + 320 || y < -160 || y > DH + 200) { skyTips.push({ x, y, a, D: De, tR, limb, si }); return; }
        const nk = 2, sp = 0.3 + 0.2 * R();
        for (let k = 0; k < nk; k++) { const off = k ? sp : -sp * (0.6 + 0.6 * R()); grow(x, y, a + off, len * (0.8 + 0.15 * R()), w * 0.74, depth + 1, 'sky', De, tR, hue + 0.03 * (k - 0.5), limb); }
        return;
      }
      // canopy: twigs leave the limb on alternate sides and end in a leaf or a blossom
      if (depth < 2) { let side = R() < 0.5 ? 1 : -1; const gap = depth ? 44 : 62;
        for (let d = gap * (0.6 + 0.5 * R()); d < len - 18; d += gap * (0.75 + 0.6 * R())) {
          const i = Math.min(n - 1, Math.round(d / st)), p = pts[i], tg = Math.atan2(pts[i + 1][1] - p[1], pts[i + 1][0] - p[0]); side = -side;
          if (depth === 0 && kind !== 'sprig' || R() < 0.45) grow(p[0], p[1], tg + side * (0.75 + 0.5 * R()), (depth ? 46 : lerp(96, 140, smooth(220, 600, len))) * (0.6 + 0.8 * R()) * (1 - 0.35 * d / len), w * 0.52, depth + 1, kind === 'up' || kind === 'twigU' ? 'twigU' : 'twigH', D + d, tR, hue + 0.05 * R(), limb);
          else addLeaf(p[0], p[1], tg + side * (0.8 + 0.5 * R()), 22 + 30 * R(), D + d, tR, hue, limb);
        } }
      if (!(depth === 0 && kind === 'hang' && addBloom(x, y, 34 + 10 * R(), a + R(), tR + De / V)) && !(depth >= 1 && kind === 'twigH' && y > 380 && R() < 0.3 && addBloom(x, y, 22 + 12 * R(), R() * TAU, tR + De / V)))
        addLeaf(x, y, a + 0.2 * (R() - 0.5), 30 + 32 * R(), De, tR, hue, limb);
    };
    const ix = x => { let b = 0, bd = 1e9; for (let i = (N * 0.4) | 0; i < N; i++) { const d = Math.abs(ARCH[i][0] - x); if (d < bd) { bd = d; b = i; } } return b; };
    let lid = 0; const at = (i, a, len, w, kind, hue) => grow(ARCH[i][0], ARCH[i][1], a, len, w, 0, kind, 0, tF(i / (N - 1)) + 0.1, hue, lid++);
    [[760, 1.5, 340, 2.8], [880, 1.52, 600, 3.4], [1000, 1.4, 500, 3.2], [1110, 1.62, 700, 3.6], [1212, 1.45, 420, 2.8], [1305, 1.52, 310, 2.5], [1385, 1.4, 230, 2.1]].forEach(([x, a, len, w], k) => at(ix(x), a + 0.12 * (R() - 0.5), len, w, 'hang', 0.2 + 0.07 * k));
    [[300, 190], [385, 260], [470, 210], [560, 310], [650, 240], [740, 340], [830, 250], [920, 350], [1010, 230], [1095, 300], [1170, 200], [1255, 250], [1335, 180]].forEach(([x, len], k) => at(ix(x), -Math.PI / 2 + 0.5 * (R() - 0.5), len, len > 280 ? 2.9 : 2.3, 'up', 0.3 + 0.035 * k));
    [[0.07, 250], [0.13, 300], [0.19, 240], [0.25, 300]].forEach(([u, len], k) => at(Math.round(u * (N - 1)), -2.5 + 0.4 * (R() - 0.5), len, 2.6, 'up', 0.42 + 0.06 * k)); // and out to the left, behind her
    [[335, 66], [505, 76], [645, 70]].forEach(([x, len]) => at(ix(x), Math.PI / 2 + 0.3 * (R() - 0.5), len, 1.7, 'sprig', 0.3));
    [[0.88, -1.5, 290], [0.905, -1.2, 250], [0.935, -0.85, 270], [0.95, -0.55, 280], [0.968, 0.9, 290], [0.978, 1.3, 300]].forEach(([u, a, len], k) => at(Math.round(u * (N - 1)), a, len, 3.0, 'sky', 0.55 + 0.1 * k));
    // leaves along the line itself: it has become a vine
    { let side = 1; for (let d = 170; d < Lo - 150; d += 56 + 30 * R()) { const i = Math.round(d / Lo * (N - 1)), p = ARCH[i], tg = TH1[Math.min(i, N - 2)], w = lerp(8.6, 3.6, Math.pow(i / (N - 1), 0.8)); side = -side; addLeaf(p[0] - side * (w / 2 + 1) * Math.sin(tg), p[1] + side * (w / 2 + 1) * Math.cos(tg), tg + side * (0.85 + 0.35 * R()), 34 + 20 * R(), 0, tF(i / (N - 1)) + 0.15, 0.25 + 0.3 * R()); } }
    // interconnection: some filaments curve over and join a neighbour; the rest end in a point of light
    const cand = []; segs.forEach((s, si) => { if (s.kind === 'sky') for (let i = 2; i < s.pts.length; i += 3) cand.push([s.pts[i][0], s.pts[i][1], s.limb, si, s.tR + (s.D + s.len * i / (s.pts.length - 1)) / V]); });
    for (const tp of skyTips) {
      let best = null, bd = 150; if (R() < 0.45) for (const c of cand) { if (c[2] === tp.limb && Math.abs(c[3] - tp.si) < 14) continue; const dx = c[0] - tp.x, dy = c[1] - tp.y, d = Math.hypot(dx, dy); if (d < 34 || d >= bd) continue; if ((dx * Math.cos(tp.a) + dy * Math.sin(tp.a)) / d < 0.25) continue; bd = d; best = c; }
      if (best && dST(best[0], best[1]) > 150 && best[0] > 1100) { const c1 = [tp.x + Math.cos(tp.a) * bd * 0.55, tp.y + Math.sin(tp.a) * bd * 0.55], pts = []; for (let k = 0; k <= 14; k++) { const u = k / 14, v = 1 - u; pts.push([v * v * tp.x + 2 * v * u * c1[0] + u * u * best[0], v * v * tp.y + 2 * v * u * c1[1] + u * u * best[1], 0.7]); }
        seg(pts, { D: tp.D, tR: tp.tR, depth: 7, kind: 'join', hue: 0.8, limb: tp.limb }); tips.push({ x: best[0], y: best[1], tb: Math.max(tp.tR + (tp.D + bd) / V, best[4]), m: 0.3 * R(), ph: R() * TAU });
      } else tips.push({ x: tp.x, y: tp.y, tb: tp.tR + tp.D / V, m: R(), ph: R() * TAU });
    }
    for (const b of blooms) tips.push({ x: b.x, y: b.y, tb: b.tb + 1.2, m: 0.45 + 0.3 * R(), ph: R() * TAU, warm: 1 });
    for (const lf of leaves) tips.push({ x: lf.ex, y: lf.ey, tb: lf.tb + 1.2, m: R(), ph: lf.ph, leaf: 1 }); // the star each leaf becomes
    // dust: the faint stars of an engraved chart, and the same points of light along her lit edge
    for (let i = 0; i < 2600; i++) { const x = lerp(-460, 2180, R()), y = lerp(-220, 1320, R()); if (R() > 0.3 + 0.7 * smooth(500, 1500, x + (540 - y) * 0.5) || FH(x, y) < 26 || dST(x, y) < 100) continue; dust.push({ x, y, r: 0.5 + 1.1 * R() * R(), m: R(), ph: R() * TAU }); }
    for (let i = 0; i < 2600 && glints.length < 70; i++) { const x = lerp(110, 700, R()), y = lerp(415, 1075, R()); if (FH(x, y) > 0.5 || FH(x + 20, y - 13) < 3) continue; glints.push({ x, y, r: 0.6 + 0.9 * R(), ph: R() * TAU }); }
    // colour, earned: a plate that runs from emerald to indigo, and a far, soft layer for depth
    const [p1, px1] = mkD(); plate(px1, { base: [7, 11, 13], tint: (x, y) => { const u = smooth(250, 1750, x * 0.8 + (1080 - y) * 0.6); return [lerp(12, 30, u), lerp(46, 30, u), lerp(40, 80, u)]; }, sheen: (u, v) => 0.3 + 0.5 * Math.exp(-(((u - 960) / 900) ** 2 + ((v - 540) / 560) ** 2)), seed: 23 }); pB = p1;
    const [tc, tx] = mkD(); tx.scale(0.5, 0.5); tx.translate(960, 540); tx.lineCap = 'round';
    for (let i = 0; i < 46; i++) { const x = lerp(-900, 2800, R()), y = lerp(-500, 1600, R()), a = R() * TAU, l = 300 + 600 * R(); tx.strokeStyle = ['#1F8F74', '#2F6FA8', '#6E58B8', '#2A9E8A'][i % 4]; tx.globalAlpha = 0.07 + 0.07 * R(); tx.lineWidth = 8 + 16 * R(); tx.beginPath(); tx.moveTo(x, y); tx.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + (R() - 0.5) * l * 0.6, y + Math.sin(a) * l * 0.5 + (R() - 0.5) * l * 0.6, x + Math.cos(a) * l, y + Math.sin(a) * l); tx.stroke(); }
    for (let i = 0; i < 260; i++) { tx.fillStyle = ['#3FC9A4', '#5A8FE0', '#9A7BE0', '#E0B46A'][i % 4]; tx.globalAlpha = 0.04 + 0.08 * R(); tx.beginPath(); tx.arc(lerp(-900, 2800, R()), lerp(-500, 1600, R()), 4 + 12 * R() * R(), 0, TAU); tx.fill(); }
    for (let i = 0; i < 38; i++) { let x = lerp(-900, 2800, R()), y = lerp(-520, 900, R()), a = Math.PI / 2 + 0.8 * (R() - 0.5); const col = ['#1E8A70', '#2A6FA6', '#6552B4', '#23988A'][i % 4], n = 12 + (R() * 14 | 0); tx.strokeStyle = col; tx.fillStyle = col; tx.globalAlpha = 0.13 + 0.12 * R(); tx.lineWidth = 3;
      for (let k = 0; k < n; k++) { const x2 = x + Math.cos(a) * 36, y2 = y + Math.sin(a) * 36; tx.beginPath(); tx.moveTo(x, y); tx.lineTo(x2, y2); tx.stroke(); const ll = 30 + 26 * R(); tx.save(); tx.translate(x2, y2); tx.rotate(a + (k % 2 ? 1 : -1) * (0.9 + 0.4 * R())); tx.beginPath(); tx.ellipse(ll / 2, 0, ll / 2, ll * 0.21, 0, 0, TAU); tx.fill(); tx.restore(); x = x2; y = y2; a += 0.2 * (R() - 0.5); } }
    const [fc, fx] = mk(); fx.filter = `blur(${7 * S}px)`; fx.drawImage(tc, 0, 0); far = fc;
    // the camera
    const CUX = 618, CUY = 640, CUZ = 1.95; // the close-up: where the camera looks and how close it comes
    const KX = [[T0, C0[0]], [185.6, 415], [187.4, 400], [189.2, 340], [191.0, 660], [193.0, 1000], [195.4, TIP[0] - 60], [197.4, ST[0] - 10], [TIG, ST[0]], [201.5, 1120], [203.6, 870], [206.5, 850], [209.0, 800], [211.4, 664], [214.4, CUX], [217.4, CUX - 6], [222.3, 850]];
    const KY = [[T0, C0[1]], [185.6, 735], [187.4, 560], [189.2, 380], [191.0, 300], [193.0, 330], [195.4, TIP[1] + 40], [197.4, ST[1]], [TIG, ST[1]], [201.5, 500], [203.6, 548], [206.5, 552], [209.0, 570], [211.4, 612], [214.4, CUY], [217.4, CUY + 4], [222.3, 552]];
    const KZ = [[T0, Z0], [185.6, 0.76], [187.4, 1.02], [189.2, 1.5], [191.0, 1.55], [193.0, 1.55], [195.4, 1.7], [197.4, 2.3], [TIG, 3.2], [201.5, 1.25], [203.6, 0.88], [206.5, 0.93], [209.0, 1.0], [211.4, 1.4], [214.4, CUZ], [217.4, CUZ * 1.035], [222.3, 0.9]].map(k => [k[0], Math.log(k[1])]);
    camX = pchip(KX, 0); camY = pchip(KY, 0); camZ = pchip(KZ, 0);
    { const R6 = rng(6021), inFace = (x, y) => x > 446 && x < 640 && y > 512 && y < 850; inFace6 = inFace; // world coordinates: her face and throat stay clear
      for (let i = 0; i < 6000 && MOTES.length < 30; i++) { const x = lerp(170, 545, R6()), y = lerp(418, 1000, R6()); if (R6() > lerp(1, 0.3, smooth(330, 430, x)) || fldH.G(x, y) < 12 || inFace(x - 14, y) || inFace(x, y + 22) || (x > 430 && y > 850)) continue;
        if (MOTES.some(m => Math.hypot(m.x - x, m.y - y) < 40)) continue; const crown = y < 512, u = R6();
        MOTES.push({ x, y, x0: crown ? x + lerp(-30, 150, R6()) : Math.min(426, x + lerp(-60, 20, R6())), y0: y - lerp(250, 470, R6()), t0: MT0 + 0.9 + 2.4 * Math.pow(MOTES.length / 30, 1.1), T: lerp(1.4, 2.0, R6()), r: 1.5 + 2.0 * u * u * u, ph: R6() * TAU, col: R6() > 0.6 ? '226,234,255' : '255,238,206' }); }
      // and the light that falls, slowly, like blossom (the lens turns the ones at the edge of the frame into soft discs)
      for (let i = 0; i < 84; i++) { const u = R6(); FALL.push({ x: lerp(-150, 1560, Math.pow(R6(), 1.9)), y: R6(), v: lerp(58, 118, R6()), r: 1.1 + 1.7 * u * u, a: 0.5 + 0.5 * R6(), ph: R6() * TAU, sw: lerp(8, 24, R6()), near: false, col: R6() > 0.7 ? '222,232,255' : '255,232,188' }); } } // (set up once, here in init: inside a drawing function the list would grow with every call)
    { // EIGHTH CUT: the petals the blossoms let go. Each has one path for the whole scene; a path that would cross her face is not used.
      const R8 = rng(8021), COL = ['236,104,170', '176,124,236', '244,160,110', '255,226,214'], zone = (x, y, m) => x > 438 - m && x < 706 + m && y > 492 - m && y < 868 + m;
      const pos = (p, ts) => { const tau = ts - p.t0, te = tau - 0.9 * (1 - Math.exp(-tau / 0.9)); return [p.x0 + p.vx * te + p.sw * Math.sin(0.8 * tau + p.ph), p.y0 + p.vy * te + 5 * Math.sin(1.7 * tau + p.ph * 2)]; }; PET.pos = pos;
      for (let i = 0; i < 9000 && PET.length < 170; i++) {
        const b = R8() < 0.6 ? blooms[(R8() * blooms.length) | 0] : null, dep = Math.pow(R8(), 1.4), near = dep > 0.72;
        const p = { x0: b ? b.x + (R8() - 0.5) * b.R * 1.2 : lerp(-300, 2200, R8()), y0: b ? b.y + (R8() - 0.5) * b.R * 1.2 : lerp(-300, -70, R8()), vy: lerp(40, 92, dep) * (0.85 + 0.3 * R8()), vx: -lerp(22, 62, dep) * (0.5 + R8()), sw: lerp(8, 26, R8()),
          ph: R8() * TAU, len: lerp(11, 30, dep) * (0.85 + 0.3 * R8()), tu: lerp(0.9, 2.2, R8()), sp: (R8() - 0.5) * 1.1, a0: R8() * TAU, col: COL[(R8() * 4) | 0], near, dep, al: lerp(0.62, 1, dep) };
        p.t0 = b ? Math.max(b.tb + 2.2, PT0 + 17.6 * Math.pow(R8(), 0.72)) : PT0 - 3 + 20 * R8();
        let ok = true; for (let ts = Math.max(p.t0, PT0); ts < 222.4 && ok; ts += 0.2) { const q = pos(p, ts); if (zone(q[0], q[1], p.len)) ok = false; } if (!ok) continue;
        PET.push(p); }
      for (let i = 0; i < 3; i++) { const p = { x0: [1700, 420, 1900][i], y0: [-260, -420, -200][i], vy: 128, vx: -84, sw: 30, ph: i * 2.1, len: [74, 92, 66][i], tu: 0.8, sp: 0.3, a0: i * 1.3, col: COL[i], near: true, dep: 2, al: 0.4, soft: 7, t0: [208.6, 211.0, 215.6][i] }; // three very near the lens, soft: two pass in front of the blossoms, one behind her head. They too keep clear of her face
        let ok = true; for (let ts = p.t0; ts < 222.4 && ok; ts += 0.2) { const q = pos(p, ts); if (zone(q[0], q[1], p.len + 30)) ok = false; } if (ok) PET.push(p); }
      // and the ones that come to rest in her hair. None may cross her face on its way down: every path is walked first, with its sway
      for (let i = 0; i < 20000 && LAND.length < 9; i++) { const x = lerp(150, 440, R8()), y = lerp(428, 900, R8());
        if (fldH.G(x, y) < 16 || inFace6(x + 26, y) || inFace6(x + 26, y - 26) || inFace6(x + 26, y + 26) || LAND.some(m => Math.hypot(m.x - x, m.y - y) < 105)) continue; const k = LAND.length, crown = y < 500;
        const m = { x, y, rest: (crown ? 0.1 : 1.45) + 0.6 * (R8() - 0.5), x0: x + lerp(40, 190, R8()), y0: y - lerp(330, 560, R8()), t0: 209.2 + 6.4 * (k / 9) + 0.5 * R8(), T: lerp(3.6, 4.8, R8()), len: lerp(25, 34, R8()), tu: lerp(1.2, 2.2, R8()), ph: R8() * TAU, col: COL[k % 4] };
        let ok = true; for (let e = 0; e <= 1 && ok; e += 0.02) { const px = lerp(m.x0, m.x, e), py = lerp(m.y0, m.y, e), sw = 20 * (1 - e) + 4; if (zone(px - sw, py, m.len) || zone(px + sw, py, m.len)) ok = false; } if (!ok) continue;
        LAND.push(m); } }
  };
  // the line lets go: its direction at every point turns from her outline to the bough, from the root outward
  const unfurl = U => { if (U <= 0) return O; if (U >= 1) return ARCH; const P = [O[0]]; let x = O[0][0], y = O[0][1];
    for (let i = 0; i < N - 1; i++) { const w = ss(U * 1.25 - 0.25 * i / (N - 1)), th = TH0[i] + w * DTH[i], l = lerp(DL0[i], DL1[i], w); x += Math.cos(th) * l; y += Math.sin(th) * l; P.push([x, y]); } return P; };
  const leafE = (L, Wc, x, y, ang, len, g, col, wcol, al, sh = 0, wa = 1) => {
    if (sh === 3) { // a frond: leaflets in pairs along a fine stem
      const l = len * 1.5 * (0.3 + 0.7 * g), c = Math.cos(ang), s = Math.sin(ang); L.save(); L.globalAlpha = al; L.strokeStyle = col; L.lineWidth = 0.9; L.beginPath(); L.moveTo(x, y); L.lineTo(x + c * l, y + s * l); L.stroke(); L.restore();
      for (let k = 1; k <= 4; k++) for (const sd of [-1, 1]) { const d = l * (k - (sd > 0 ? 0.14 : 0)) / 4.7, gk = clamp(g * 1.7 - k * 0.16); if (gk > 0) leafE(L, Wc, x + c * d, y + s * d, ang + sd * (1.05 - 0.1 * k), len * 0.42 * (1 - 0.1 * k), gk, col, wcol, al, 1, wa); }
      const gt = clamp(g * 1.7 - 0.7); if (gt > 0) leafE(L, Wc, x + c * l, y + s * l, ang, len * 0.4, gt, col, wcol, al, 1, wa); return; }
    const l = len * [1, 1.3, 0.82][sh] * (0.3 + 0.7 * g), wd = [0.33, 0.17, 0.5][sh] * (0.35 + 0.65 * g), p = new Path2D();
    p.moveTo(0, 0); p.bezierCurveTo(l * 0.28, -l * wd * 1.3, l * 0.74, -l * wd * 0.95, l, 0); p.bezierCurveTo(l * 0.72, l * wd * 0.85, l * 0.3, l * wd * 1.15, 0, 0);
    L.save(); L.translate(x, y); L.rotate(ang); L.globalCompositeOperation = 'destination-out'; L.fill(p); L.globalCompositeOperation = 'source-over';
    L.globalAlpha = al; L.strokeStyle = col; L.lineWidth = 1.05; L.stroke(p);
    L.save(); L.clip(p); L.lineWidth = 0.9; L.beginPath(); L.moveTo(0, 0); L.quadraticCurveTo(l * 0.5, -l * 0.035, l, 0); L.stroke();
    L.lineWidth = 0.55; L.beginPath(); for (let k = 1; k <= 6; k++) { const x0 = l * k / 7.4; L.moveTo(x0, 0); L.quadraticCurveTo(x0 + l * 0.08, -l * wd * 0.6, x0 + l * 0.2, -l * wd * 1.3); L.moveTo(x0, 0); L.quadraticCurveTo(x0 + l * 0.08, l * wd * 0.55, x0 + l * 0.2, l * wd * 1.2); } L.stroke();
    L.beginPath(); L.rect(0, 0, l, l); L.clip(); L.lineWidth = 0.4; L.globalAlpha = 0.65 * al; L.beginPath(); for (let q = -l * 0.5; q < l; q += 3) { L.moveTo(q, 0); L.lineTo(q + l * 0.5, l * 0.5); } L.stroke();
    L.restore(); L.restore();
    Wc.save(); Wc.translate(x, y); Wc.rotate(ang); Wc.globalAlpha = al * wa; Wc.fillStyle = wcol; Wc.fill(p); Wc.restore();
  };
  const BW = ['226,84,160', '168,112,232', '240,150,96'];
  const blossom = (L, Wc, x, y, R0, rot, g, k3, al) => {
    L.save(); L.translate(x, y); L.rotate(rot); L.strokeStyle = '#EBD0A8';
    for (const k of [0, 2, 4, 1, 3]) { const gk = eo(g * 1.5 - k * 0.1); if (gk <= 0) continue; const l = R0 * (0.25 + 0.75 * gk), wd = (k % 2 ? 0.46 : 0.34) * (0.4 + 0.6 * gk), p = new Path2D();
      p.moveTo(0, 0); p.bezierCurveTo(l * 0.3, -l * wd * 1.25, l * 0.98, -l * wd, l, 0); p.bezierCurveTo(l * 0.98, l * wd, l * 0.3, l * wd * 1.25, 0, 0);
      L.save(); L.rotate(k * TAU / 5); L.globalCompositeOperation = 'destination-out'; L.fill(p); L.globalCompositeOperation = 'source-over'; L.globalAlpha = al; L.lineWidth = 1; L.stroke(p);
      L.clip(p); L.lineWidth = 0.5; L.beginPath(); for (const v of [-0.55, -0.2, 0.2, 0.55]) { L.moveTo(l * 0.1, 0); L.quadraticCurveTo(l * 0.45, v * l * wd * 0.9, l * 0.92, v * l * wd * 1.5); } L.stroke(); L.restore(); }
    if (g > 0.5) { L.globalAlpha = al; L.fillStyle = '#F4E2B4'; L.beginPath(); L.arc(0, 0, R0 * 0.12 * eo((g - 0.5) * 2), 0, TAU); L.fill(); }
    L.restore();
    const rg = R0 * (0.3 + 0.7 * eo(g)), gr = Wc.createRadialGradient(x, y, 0, x, y, rg); gr.addColorStop(0, `rgba(${BW[k3]},${0.85 * al})`); gr.addColorStop(1, `rgba(${BW[k3]},0)`); Wc.fillStyle = gr; Wc.beginPath(); Wc.arc(x, y, rg, 0, TAU); Wc.fill();
  };

  const petal8 = (c, x, y, len, ang, tum, col, a, soft = 0) => { if (a < 0.02 || x < -120 || x > 2040 || y < -120 || y > 1200) return;
    const wd = 0.09 + 0.3 * Math.abs(Math.cos(tum)), l = len, p = new Path2D(); p.moveTo(0, 0); p.bezierCurveTo(l * 0.3, -l * wd * 1.25, l * 0.98, -l * wd, l, 0); p.bezierCurveTo(l * 0.98, l * wd, l * 0.3, l * wd * 1.25, 0, 0); // the petal of the scene's own blossoms: narrow where it was held, round at its end
    c.save(); c.translate(x, y); c.rotate(ang); if (soft) c.filter = `blur(${soft * S}px)`;
    c.globalCompositeOperation = 'lighter'; const g = c.createRadialGradient(l * 0.5, 0, 0, l * 0.5, 0, l * 1.15); g.addColorStop(0, `rgba(${col},${0.42 * a})`); g.addColorStop(0.5, `rgba(${col},${0.14 * a})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.fillRect(-l * 0.7, -l * 1.2, l * 2.4, l * 2.4);
    c.globalCompositeOperation = 'source-over'; const gb = c.createLinearGradient(0, 0, l, 0); gb.addColorStop(0, `rgba(${col},${0.5 * a})`); gb.addColorStop(0.55, `rgba(${col},${0.72 * a})`); gb.addColorStop(1, `rgba(255,238,226,${0.82 * a})`); c.fillStyle = gb; c.fill(p);
    if (!soft) { c.globalAlpha = 0.9 * a; c.strokeStyle = '#F4E2BC'; c.lineWidth = Math.max(0.55, l * 0.034); c.stroke(p); c.globalAlpha = 0.55 * a; c.lineWidth = Math.max(0.4, l * 0.02); c.beginPath(); c.moveTo(l * 0.06, 0); c.quadraticCurveTo(l * 0.5, -l * 0.04 * Math.cos(tum), l * 0.93, 0); c.stroke(); }
    c.restore(); };
  const frame = async (f) => {
    const ts = T0 + f / FPS + SUBT, q = smooth(QD0, QD1, ts), env = smooth(186.5, 189.5, ts) * (1 - 0.75 * q), ig = ss((ts - TIG) / 0.7), pa = smooth(183.9, 187.4, ts), ca = 1 - 0.5 * q, sl = smooth(202.6, 209.5, ts), bp = beatPulse(ts, 0.18), ec = smooth(EC0, EC1, ts), kl = smooth(KL0, KL1, ts), blink = t0 => smooth(t0, t0 + 0.1, ts) * (1 - smooth(t0 + 0.13, t0 + 0.33, ts)), lid = Math.max(ec, blink(186.6), blink(205.4)), sm = 0.72 * smooth(210.2, 213.2, ts);
    const z = Math.exp(camZ(ts)), cx = camX(ts), cy = camY(ts), zz = Math.pow(z, 0.8), X = p => [(p[0] - cx) * z + 960, (p[1] - cy) * z + 540];
    const dsp = env > 0 ? (x, y) => [7 * env * nz(x * 0.0016 + 0.13 * ts, y * 0.0016 + 3), 7 * env * nz(x * 0.0016 + 40, y * 0.0016 - 0.13 * ts)] : () => [0, 0];
    const wt = c => c.setTransform(S * z, 0, 0, S * z, S * (960 - cx * z), S * (540 - cy * z));
    const vx0 = cx - 960 / z - 90, vx1 = cx + 960 / z + 90, vy0 = cy - 540 / z - 90, vy1 = cy + 540 / z + 90, vis = (x, y) => x > vx0 && x < vx1 && y > vy0 && y < vy1;
    const lit = (x, y) => ss((ts - TIG - Math.hypot(x - ST[0], y - ST[1]) / WV) / 0.5), tw = (ph, sp = 2.6) => 0.82 + 0.18 * Math.sin(ts * sp + ph);
    const [lc, L] = mkD(), [wc, Wc] = mkD(), [gc, G] = mkD(), sp = []; wt(L); wt(Wc); L.lineCap = 'round'; L.lineJoin = 'round';
    // the star's light, engraved: rays behind everything that grows
    if (ig > 0) for (let i = 0; i < 24; i++) { const a = -Math.PI / 2 + i * TAU / 24, lg = i % 2 === 0, r0 = lg ? 76 : 66, len = (lg ? (i % 4 === 0 ? 600 : 420) : 220) * ig * (1 + 0.03 * Math.sin(ts * 2.3 + i)), c = Math.cos(a), sn = Math.sin(a);
      ribbon(L, [[ST[0] + c * r0, ST[1] + sn * r0, lg ? 2.3 : 1.3], [ST[0] + c * (r0 + len * 0.45), ST[1] + sn * (r0 + len * 0.45), lg ? 1.4 : 0.8], [ST[0] + c * (r0 + len), ST[1] + sn * (r0 + len), 0.3]], '#F3DCA4', (lg ? 0.95 : 0.7) * (1 - 0.4 * q)); }
    // everything that has grown from the line
    for (const s of segs) {
      const u = ((ts - s.tR) * V - s.D) / s.len; if (u <= 0 || s.bx1 < vx0 || s.bx0 > vx1 || s.by1 < vy0 || s.by0 > vy1) continue;
      let pts = s.pts; if (u < 1) { pts = drawOn(pts, u)[0]; if (pts.length < 2) continue; }
      const sky = s.kind === 'sky' || s.kind === 'join', col = sky ? mix(irid(0.56 + 0.065 * s.depth + 0.08 * Math.sin(s.hue * 20)), '#F2E4C4', 0.3 * ig) : irid(0.07 + 0.085 * s.depth + 0.5 * (s.hue - 0.2));
      ribbon(L, pts.map(p => { const d = dsp(p[0], p[1]); return [p[0] + d[0], p[1] + d[1], p[2]]; }), col, sky ? 1 - 0.3 * q : ca * (1 - 0.3 * sl));
      if (u < 1 && s.depth < 3) { const e = pts[pts.length - 1]; sp.push([...X(e), 0.5]); }
    }
    for (const lf of leaves) { const g = eo((ts - lf.tb) / 1.3); if (g <= 0 || !vis(lf.x, lf.y)) continue; const d = dsp(lf.x, lf.y); const hv = 0.5 + 0.5 * Math.sin(lf.ph * 3.1); const base = irid(0.17 + 0.72 * clamp(lf.hue - 0.12) + 0.1 * hv), ll = lit(lf.x, lf.y); leafE(L, Wc, lf.x + d[0], lf.y + d[1], lf.a + 0.05 * env * Math.sin(ts * 0.9 + lf.ph), lf.len, g, mix(base, '#EBDDB8', 0.3), mix(base, '#0B3A30', 0.3), (1 - 0.3 * q) * (1 - 0.55 * sl * ll), lf.sh, 0.4 + 0.2 * ll); }
    for (const b of blooms) { const g = clamp((ts - b.tb) / 2.0); if (g <= 0 || !vis(b.x, b.y)) continue; const d = dsp(b.x, b.y); blossom(L, Wc, b.x + d[0], b.y + d[1], b.R, b.rot + 0.04 * env * Math.sin(ts * 0.7 + b.ph), g, b.k, 1 - 0.35 * q); }
    // the line itself: the outline lets go, grows a root, thickens into a bough, and its tip draws the star
    const U = 1 - Math.pow(1 - clamp((ts - T0 - 0.02) / 3.1), 2.2), P = unfurl(U), ur = ss((ts - 183.9) / 1.5), root = ur > 0 ? drawOn(ROOT, ur)[0].slice(1).reverse() : [];
    const bwAt = s => ss((ts - 185.2 - 2.6 * s) / 1.6), prim = [], bws = [];
    for (const p of root) { const d = dsp(p[0], p[1]), b = bwAt(0); prim.push([p[0] + d[0], p[1] + d[1], lerp(BW0 / Z0, 8.6, b)]); bws.push(b); }
    for (let i = 0; i < N; i++) { const s = i / (N - 1), b = bwAt(s), d = dsp(P[i][0], P[i][1]); prim.push([P[i][0] + d[0], P[i][1] + d[1], lerp(BW0 / Z0, lerp(8.6, 3.6, Math.pow(s, 0.8)) - 0.9 * smooth(0.975, 1, s), b)]); bws.push(b * (1 - smooth(0.975, 1, s))); }
    for (const sg of [-1, 1]) for (const [off, w0] of [[2.6, 1.0], [5.2, 0.6]]) { const st = []; for (let i = 0; i < prim.length; i++) { if (bws[i] < 0.02) { if (st.length > 1) ribbon(L, st, '#B18A4E', 0.9); st.length = 0; continue; } const a = prim[Math.max(0, i - 1)], b = prim[Math.min(prim.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, o = sg * (prim[i][2] / 2 + off); st.push([prim[i][0] - (b[1] - a[1]) / l * o, prim[i][1] + (b[0] - a[0]) / l * o, w0 * bws[i]]); } if (st.length > 1) ribbon(L, st, '#B18A4E', 0.9); }
    ribbon(L, prim, PRIMARY);
    const su = starU(ts), dS = dsp(ST[0], ST[1]), ea = smooth(197.2, 198.0, ts) * (1 - 0.6 * smooth(200.3, 203.5, ts));
    if (su > 0) { const [spt, tip] = drawOn(SVP, su); L.save(); L.translate(dS[0], dS[1]); L.lineJoin = 'miter'; L.lineCap = 'round'; L.strokeStyle = mix(PRIMARY, '#FFF4D6', 0.7 * ig); L.lineWidth = 2.7; L.beginPath(); L.moveTo(ARCH[N - 7][0], ARCH[N - 7][1]); L.lineTo(ARCH[N - 3][0], ARCH[N - 3][1]); for (const p of spt) L.lineTo(p[0], p[1]); L.stroke();
      if (ea > 0.01) { L.globalAlpha = ea; L.strokeStyle = '#F2D48E'; L.lineWidth = 0.8; L.beginPath(); for (let k = 0; k < 10; k++) { L.moveTo(ST[0], ST[1]); L.lineTo(SV[k][0], SV[k][1]); } L.stroke();
        for (let k = 0; k < 10; k += 2) { const a = SV[k], b = SV[k + 1], an = Math.atan2(a[1] - ST[1], a[0] - ST[0]) + 0.9; L.save(); L.beginPath(); L.moveTo(ST[0], ST[1]); L.lineTo(a[0], a[1]); L.lineTo(b[0], b[1]); L.closePath(); L.clip(); L.lineWidth = 0.5; L.beginPath(); for (let h = -70; h <= 70; h += 3.2) { L.moveTo(ST[0] + Math.cos(an) * -80 - Math.sin(an) * h, ST[1] + Math.sin(an) * -80 + Math.cos(an) * h); L.lineTo(ST[0] + Math.cos(an) * 80 - Math.sin(an) * h, ST[1] + Math.sin(an) * 80 + Math.cos(an) * h); } L.stroke(); L.restore(); } }
      L.restore(); if (su < 1) sp.push([...X([tip[0] + dS[0], tip[1] + dS[1]]), 1]); }
    // light: the tips, the dust, the points along her edge, and the star itself
    const aH = 0.9 * smooth(184.0, 186.8, ts) - 0.3 * smooth(196, 199, ts) + 0.4 * smooth(205.5, 209.5, ts), sS = X([ST[0] + dS[0], ST[1] + dS[1]]);
    const dot = (x, y, r, col, a) => { if (a < 0.02 || x < -30 || x > 1950 || y < -30 || y > 1110) return; G.fillStyle = `rgba(${col},${Math.min(1, a)})`; G.beginPath(); G.arc(x, y, r, 0, TAU); G.fill(); const g = G.createRadialGradient(x, y, 0, x, y, r * 4.2); g.addColorStop(0, `rgba(${col},${0.6 * a})`); g.addColorStop(0.3, `rgba(${col},${0.18 * a})`); g.addColorStop(1, `rgba(${col},0)`); G.fillStyle = g; G.beginPath(); G.arc(x, y, r * 4.2, 0, TAU); G.fill(); };
    for (const t of tips) { if (ts < t.tb || !vis(t.x, t.y)) continue; const d = dsp(t.x, t.y), p = X([t.x + d[0], t.y + d[1]]), l = lit(t.x, t.y), a = (t.leaf ? l * (0.3 + 0.7 * sl) : 0.3 * smooth(0, 0.6, ts - t.tb) + 0.7 * l) * tw(t.ph) * (1 + 0.25 * bp); if (t.leaf && a < 0.02) continue; dot(p[0], p[1], (t.leaf ? 1.1 + 1.9 * t.m * t.m * t.m : 0.8 + 1.5 * t.m * t.m) * zz * (0.7 + 0.5 * l), t.warm ? '255,226,190' : t.m > 0.7 ? '255,244,220' : t.m > 0.35 ? '214,228,255' : '255,232,196', a); }
    if (ig > 0) for (const t of dust) { if (!vis(t.x, t.y)) continue; const l = lit(t.x, t.y); if (l <= 0) continue; const p = X([t.x, t.y]); G.fillStyle = `rgba(${t.m > 0.5 ? '226,234,255' : '255,238,210'},${l * (0.35 + 0.5 * t.m) * tw(t.ph, 1.7)})`; G.beginPath(); G.arc(p[0], p[1], t.r * Math.pow(z, 0.6), 0, TAU); G.fill(); }
    if (ig > 0 && aH > 0.05) for (const t of glints) { const l = lit(t.x, t.y) * (0.35 + 0.65 * smooth(207.5, 210, ts)) * aH; const p = X([t.x, t.y]); dot(p[0], p[1], t.r * zz, '255,238,206', l * tw(t.ph, 2.1)); }
    if (ig > 0) { const rc = 420 * zz * (0.25 + 0.75 * ig), core = G.createRadialGradient(sS[0], sS[1], 0, sS[0], sS[1], rc); core.addColorStop(0, `rgba(255,252,240,${ig})`); core.addColorStop(0.03, `rgba(255,238,196,${0.8 * ig})`); core.addColorStop(0.09, `rgba(250,214,140,${0.3 * ig})`); core.addColorStop(0.4, `rgba(240,190,110,${0.07 * ig})`); core.addColorStop(1, 'rgba(240,190,110,0)'); G.fillStyle = core; G.beginPath(); G.arc(sS[0], sS[1], rc, 0, TAU); G.fill(); }
    // a celestial chart around it: the rings that once enclosed her, now only measuring distance from a star
    let cc = null; if (ts > TIG) { const [c0, CH] = mkD(); cc = c0; wt(CH); CH.translate(dS[0], dS[1]); CH.strokeStyle = '#8FA2C8';
      for (const r of [150, 300, 470, 660, 880, 1130, 1420]) { const a = ss((ts - TIG - r / WV) / 0.9) * (1 - 0.7 * q); if (a <= 0.01) continue; CH.globalAlpha = 0.5 * a; CH.lineWidth = 0.7; CH.beginPath(); CH.arc(ST[0], ST[1], r, 0, TAU); CH.stroke(); CH.lineWidth = 0.6; CH.beginPath(); for (let d = 0; d < 360; d += (r < 400 ? 5 : 2.5)) { const c = Math.cos(d * Math.PI / 180), s = Math.sin(d * Math.PI / 180), l = d % 15 === 0 ? 9 : 4; CH.moveTo(ST[0] + c * r, ST[1] + s * r); CH.lineTo(ST[0] + c * (r + l), ST[1] + s * (r + l)); } CH.stroke(); }
      CH.globalAlpha = 0.26 * ss((ts - TIG - 0.3) / 1.2) * (1 - 0.7 * q); CH.lineWidth = 0.6; CH.beginPath(); for (let d = 0; d < 360; d += 15) { const c = Math.cos(d * Math.PI / 180), s = Math.sin(d * Math.PI / 180); CH.moveTo(ST[0] + c * 150, ST[1] + s * 150); CH.lineTo(ST[0] + c * 1600, ST[1] + s * 1600); } CH.stroke();
      CH.translate(-dS[0], -dS[1]); CH.globalAlpha = 1; CH.globalCompositeOperation = 'destination-out'; CH.fillStyle = '#000'; CH.lineWidth = 30; CH.strokeStyle = '#000'; CH.stroke(wB.sil); wB(CH); }
    // she is in front of everything that grows
    if (aH > 0.01) for (const c of [L, Wc]) { c.save(); c.globalCompositeOperation = 'destination-out'; c.globalAlpha = Math.min(1, aH * 1.6); c.fillStyle = '#000'; wB(c); c.restore(); }
    // compose
    const m1 = smooth(184.5, 188, ts), hq = X([430, 700]), sxx = lerp(960, sS[0], ig), syy = lerp(540, sS[1], ig), b0 = lerp(0.5, 0.26, ig), b1 = lerp(0.7, 1.1, ig), b2 = 0.3 * ig;
    const sheen = (x, y) => lerp(0.74 + 0.7 * Math.exp(-(((x - 960) / 800) ** 2 + ((y - 540) / 520) ** 2)), b0 + b1 * Math.exp(-(((x - sxx) / 760) ** 2 + ((y - syy) / 620) ** 2)) + b2 * Math.exp(-(((x - hq[0]) / 500) ** 2 + ((y - hq[1]) / 400) ** 2)), m1);
    const az = lerp(-2.2, -0.8, smooth(185, 191, ts)), [oc, out] = mkD();
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(neutralPlate(), 0, 0); if (pa > 0) { out.globalAlpha = pa; out.drawImage(pB, 0, 0); } out.restore();
    if (pa > 0) { const zf = 1 + (z - 1) * 0.5, px = 960 + (cx - 960) * 0.5, py = 540 + (cy - 540) * 0.5; out.save(); out.globalAlpha = 0.9 * pa; out.drawImage(far, (-960 - px) * zf + 960, (-540 - py) * zf + 540, 3840 * zf, 2160 * zf); out.restore(); }
    if (ig > 0) { const ra = 950 * zz, g = out.createRadialGradient(sS[0], sS[1], 0, sS[0], sS[1], ra); g.addColorStop(0, `rgba(255,226,170,${0.2 * ig})`); g.addColorStop(0.4, `rgba(200,170,190,${0.07 * ig})`); g.addColorStop(1, 'rgba(160,150,220,0)'); out.save(); out.globalCompositeOperation = 'lighter'; out.fillStyle = g; out.fillRect(0, 0, DW, DH); out.restore(); }
    if (cc) { out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = 0.75; out.drawImage(relief(cc, { sheen, az, glintLo: 0.5, glintHi: 1.2 }), 0, 0); out.restore(); }
    inlay(out, lc, relief(lc, { sheen, az, glintLo: 0.45, glintHi: lerp(1.3, 1.4, ig), specCol: [255, lerp(236, 246, pa), lerp(200, 224, pa)] }), { bloom: [lerp(0.26, 0.34, ig), lerp(0.34, 0.42, ig)], az });
    out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'lighter'; out.filter = `blur(${3 * S}px)`; out.globalAlpha = 0.5 * (1 - 0.35 * q); out.drawImage(wc, 0, 0); out.filter = `blur(${16 * S}px)`; out.globalAlpha = (0.3 + 0.3 * ig) * (1 - 0.35 * q); out.drawImage(wc, 0, 0); out.filter = 'none'; out.globalAlpha = 1; out.drawImage(gc, 0, 0); out.globalAlpha = 0.45 + 0.2 * bp; out.filter = `blur(${6 * S}px)`; out.drawImage(gc, 0, 0); out.restore();
    { const hp = []; for (let i = 0; i < prim.length; i += 3) hp.push(X(prim[i])); halo(out, hp, lerp(0.75, 0.5, smooth(187, 191, ts))); }
    const petals = front => { if (ts <= PT0 - 3) return; out.save(); out.setTransform(S, 0, 0, S, 0, 0);
      for (const p of PET) { if (ts <= p.t0 || p.near !== front) continue; const w = PET.pos(p, ts), tau = ts - p.t0; if (w[1] > 1320) continue; const s0 = X(w);
        petal8(out, s0[0], s0[1], p.len * (p.dep > 1 ? z : zz), p.a0 + p.sp * tau + 0.5 * Math.sin(0.6 * tau + p.ph), p.tu * tau + p.ph, p.col, p.al * smooth(0, 0.7, tau) * smooth(PT0 - 3, PT0 + 0.6, ts) * (1 - smooth(1180, 1320, w[1])), p.soft || 0); }
      out.restore(); };
    petals(false);
    if (aH > 0.01) { out.save(); wt(out); const gd = out.createLinearGradient(0, 1085, 0, 1215); gd.addColorStop(0, 'rgba(8,9,13,1)'); gd.addColorStop(1, 'rgba(8,9,13,0)'); out.globalAlpha = Math.min(1, aH * 1.4); out.fillStyle = gd; out.fill(wB.sil);
      { // she: the wide picture, and over it her head and shoulders from the large one, with her eye and her mouth as they are now
        const [c, x] = tmpE; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.clearRect(0, 0, c.width, c.height); x.drawImage(hcHi, 0, 0);
        x.setTransform(S, 0, 0, S, 0, 0); eye8(x, fbHi, { open: 1 - lid }); mouth8(x, fbHi, { smile: sm }); x.setTransform(1, 0, 0, 1, 0, 0);
        const [cw, xw] = tmpW; xw.setTransform(1, 0, 0, 1, 0, 0); xw.clearRect(0, 0, cw.width, cw.height); wt(xw); xw.imageSmoothingQuality = 'high'; xw.drawImage(hc, 0, HO, DW, DH); xw.drawImage(c, 430 - HX / KH, 640 - HY / KH, DW / KH, DH / KH);
        out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = Math.min(1, aH); out.drawImage(cw, 0, 0); out.restore(); out.globalAlpha = Math.min(1, aH); out.imageSmoothingQuality = 'high'; }
      if (kl > 0) { const ga0 = out.globalAlpha; out.save(); out.clip(wB.sil); out.globalAlpha = 1; // SIXTH CUT: the star's light on her
        const pj = wB.T([58, 76]), gj = out.createRadialGradient(pj[0], pj[1], 0, pj[0], pj[1], 104); gj.addColorStop(0, `rgba(226,190,170,${JAW6 * kl * ga0})`); gj.addColorStop(0.55, `rgba(226,190,170,${0.62 * JAW6 * kl * ga0})`); gj.addColorStop(1, 'rgba(226,190,170,0)');
        out.globalCompositeOperation = 'color'; out.fillStyle = gj; out.fillRect(pj[0] - 110, pj[1] - 110, 220, 220); // the red of her jaw softens to the warm of her cheek
        const pl = wB.T([62, 90]), gl = out.createRadialGradient(pl[0], pl[1], 0, pl[0], pl[1], 84); gl.addColorStop(0, `rgba(255,238,216,${LIFT6 * kl * ga0})`); gl.addColorStop(0.6, `rgba(255,238,216,${0.5 * LIFT6 * kl * ga0})`); gl.addColorStop(1, 'rgba(255,238,216,0)');
        out.globalCompositeOperation = 'soft-light'; out.fillStyle = gl; out.fillRect(pl[0] - 90, pl[1] - 90, 180, 180); // and light from the blossoms comes up under it
        const gk = out.createLinearGradient(640, 470, 330, 760); gk.addColorStop(0, `rgba(255,238,200,${KEY6 * kl * ga0})`); gk.addColorStop(0.45, `rgba(255,238,200,${0.3 * KEY6 * kl * ga0})`); gk.addColorStop(1, 'rgba(255,238,200,0)');
        out.globalCompositeOperation = 'soft-light'; out.fillStyle = gk; out.fillRect(60, 300, 800, 950); // warm on her brow, nose and cheek
        const gn = out.createLinearGradient(455, 520, 190, 680); gn.addColorStop(0, 'rgba(104,100,140,0)'); gn.addColorStop(0.5, `rgba(104,100,140,${0.55 * NGT6 * kl * ga0})`); gn.addColorStop(1, `rgba(104,100,140,${NGT6 * kl * ga0})`);
        out.globalCompositeOperation = 'multiply'; out.fillStyle = gn; out.fillRect(60, 300, 800, 950); // and the night at the back of her head
        out.restore();
        rim8(out, wB.f, { a: RIM8 * kl * ga0, w: 5, zoom: z }); } // EIGHTH CUT: and it catches the edge of her profile, brow to chin
      const tu = smooth(TR0, TR0 + 1.0, ts); if (tu > 0 && ts < TR1 + 1.4) { // EIGHTH CUT: one tear of light. It gathers under her lashes, runs down her cheek and is gone
        const TP = crSample([[62, -16.4], [63.6, -8], [66, 4], [67.2, 18], [66.2, 32], [63.6, 46], [61, 58]], 16).map(wB.T), n = TP.length, su = pchip([[TR0 + 0.8, 0], [TR0 + 1.9, 0.1], [TR0 + 3.6, 0.5], [TR1, 1]], 0)(ts), k = su * (n - 1), i = Math.min(n - 2, k | 0), hd = [lerp(TP[i][0], TP[i + 1][0], k - i), lerp(TP[i][1], TP[i + 1][1], k - i)], fo = 1 - smooth(TR1 - 0.2, TR1 + 1.2, ts);
        out.save(); out.globalAlpha = 1; out.globalCompositeOperation = 'lighter'; out.lineCap = 'round'; out.lineJoin = 'round';
        if (i > 0) { const gt = out.createLinearGradient(TP[0][0], TP[0][1], hd[0], hd[1]); gt.addColorStop(0, 'rgba(255,240,216,0)'); gt.addColorStop(0.45, `rgba(255,240,216,${0.05 * fo * tu})`); gt.addColorStop(1, `rgba(255,240,216,${0.24 * fo * tu})`); // the wet it leaves: faint, and fainter the further behind
          out.strokeStyle = gt; out.lineWidth = 1.1; out.beginPath(); out.moveTo(TP[0][0], TP[0][1]); for (let j = 1; j <= i; j++) out.lineTo(TP[j][0], TP[j][1]); out.lineTo(hd[0], hd[1]); out.stroke(); }
        const bs = 0.6 + 0.4 * tu, g = out.createRadialGradient(hd[0] + 0.4, hd[1] - 0.2, 0, hd[0], hd[1], 3.6); g.addColorStop(0, `rgba(255,250,238,${0.78 * tu * fo})`); g.addColorStop(0.45, `rgba(255,236,204,${0.36 * tu * fo})`); g.addColorStop(1, 'rgba(255,230,190,0)'); out.fillStyle = g;
        out.beginPath(); out.moveTo(hd[0] - 0.2, hd[1] - 4.6 * bs); out.bezierCurveTo(hd[0] + 0.5, hd[1] - 2.6 * bs, hd[0] + 2.4 * bs, hd[1] - 0.6 * bs, hd[0] + 2.3 * bs, hd[1] + 0.9 * bs); out.bezierCurveTo(hd[0] + 2.2 * bs, hd[1] + 3.3 * bs, hd[0] - 2.2 * bs, hd[1] + 3.3 * bs, hd[0] - 2.3 * bs, hd[1] + 0.9 * bs); out.bezierCurveTo(hd[0] - 2.4 * bs, hd[1] - 0.6 * bs, hd[0] - 0.9, hd[1] - 2.6 * bs, hd[0] - 0.2, hd[1] - 4.6 * bs); out.fill(); // the tear itself: narrow above, round below
        out.fillStyle = `rgba(255,255,250,${0.9 * tu * fo})`; out.beginPath(); out.arc(hd[0] + 0.7, hd[1] + 0.2, 0.6, 0, TAU); out.fill(); out.restore(); }
      { const ga = 0.05 * ig + 0.09 * smooth(207.5, 210.5, ts); /* her skin is lighter now: less of the glow */ if (ga > 0.01) { out.globalCompositeOperation = 'lighter'; out.globalAlpha = ga; out.drawImage(hglow, 0, HO, DW, DH); } } out.restore(); }
    petals(true);
    if (ts > 209.2) { out.save(); out.setTransform(S, 0, 0, S, 0, 0); // the petals that come to rest in her hair
      for (const m of LAND) { const u = (ts - m.t0) / m.T; if (u <= 0) continue; const e = u >= 1 ? 1 : 1 - Math.pow(1 - u, 2.4), p = X([lerp(m.x0, m.x, e) + (1 - e) * 20 * Math.sin(ts * 1.1 + m.ph), lerp(m.y0, m.y, e)]);
        petal8(out, p[0], p[1], m.len * zz, m.rest + (1 - e) * (1.6 * Math.sin(ts * 0.9 + m.ph) + 1.2), u >= 1 ? 0.95 : lerp(m.tu * (ts - m.t0) + m.ph, 0.95, smooth(0.8, 1, u)), m.col, smooth(0, 0.2, u) * (1 - 0.25 * q)); }
      out.restore(); }
    if (ts > MT0) { out.save(); out.setTransform(S, 0, 0, S, 0, 0); out.globalCompositeOperation = 'lighter'; // SIXTH CUT: points of light come down from the canopy and settle in her hair
      const dot6 = (x, y, r, col, a, soft) => { if (a < 0.02 || x < -30 || x > 1950 || y < -30 || y > 1110) return; a = Math.min(1, a); // drawn like the scene's own points of light: a small bright heart and a soft glow, never a flat disc
        const R = r * 4.2, g = out.createRadialGradient(x, y, 0, x, y, R); g.addColorStop(0, `rgba(${col},${0.95 * a})`); g.addColorStop(0.22, `rgba(${col},${0.4 * a})`); g.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g; out.beginPath(); out.arc(x, y, R, 0, TAU); out.fill();
        const R2 = r * 1.5, g2 = out.createRadialGradient(x, y, 0, x, y, R2); g2.addColorStop(0, `rgba(${col},${a})`); g2.addColorStop(0.45, `rgba(${col},${0.7 * a})`); g2.addColorStop(1, `rgba(${col},0)`); out.fillStyle = g2; out.beginPath(); out.arc(x, y, R2, 0, TAU); out.fill(); };
      for (const m of FALL) { const Y0 = 120, Y1 = 1120, yr = Y0 - m.y * 280 + m.v * (ts - MT0); if (yr < Y0) continue; const yy = Y0 + (yr - Y0) % (Y1 - Y0), xx = m.x + m.sw * Math.sin(ts * 0.7 + m.ph) - 0.06 * (yy - Y0); if (!m.near && (inFace6(xx - 16, yy) || inFace6(xx + 16, yy) || inFace6(xx, yy - 16) || inFace6(xx, yy + 16))) continue; if (m.near && xx > 330 && xx < 760 && yy > 380) continue;
        const p = X([xx, yy]); dot6(p[0], p[1], m.r * zz, m.col, smooth(Y0, Y0 + 110, yy) * (1 - smooth(Y1 - 150, Y1, yy)) * m.a * tw(m.ph, 1.9) * (1 - 0.3 * q) * (1 - 0.35 * smooth(380, 900, Math.hypot(p[0] - 960, p[1] - 540))), false); } // a little dimmer toward the edge of the frame
      for (const m of MOTES) { const u = (ts - m.t0) / m.T; if (u <= 0) continue; const e = u >= 1 ? 1 : 1 - Math.pow(1 - u, 2.2), p = X([lerp(m.x0, m.x, e) + (1 - e) * 13 * Math.sin(ts * 1.3 + m.ph), lerp(m.y0, m.y, e)]);
        const a = smooth(0, 0.25, u) * (u < 1 ? 0.7 : 0.85 * (1 + 1.5 * Math.exp(-(ts - m.t0 - m.T) / 0.35))) * tw(m.ph, 2.1) * (1 - 0.3 * q); dot6(p[0], p[1], m.r * zz, m.col, a); }
      out.restore(); }
    sparks(out, sp, 10);
    const e1 = smooth(186, 189, ts) * (1 - 0.45 * smooth(199.6, 203, ts)) * (1 - 0.5 * q);
    const tl = 0.07 * e1, yw = 0.05 * Math.sin((ts - 186) * 0.35) * e1, rl = 0.006 * Math.sin((ts - 185) * 0.23) * e1, own = { tilt: tl, yaw: yw, roll: rl, zoom: 1 + 0.9 * Math.abs(tl) + 0.62 * Math.abs(yw) + 2 * Math.abs(rl) + 0.012 * e1, cx: 960, cy: 540, focus: 0, range: 460, maxBlur: 7 };
    const lens = camMix(buildLens(ts), own, smooth(T0, T0 + 2.6, ts)); // the build's lens hands over
    const cam = camera(oc, { ...lens, coc: e1 > 0.01 ? ((u, v) => smooth(430, 1050, Math.hypot(u - 960, v - 540)) * 0.6 * e1) : null, bgColor: [lerp(9, 8, pa), 8, lerp(10, 11, pa)] });
    finish(cam, { vig: lerp(0.8, 0.64, pa), vcx: 960, vcy: 540, seed: F0 + f });
    return cam;
  };
  return { init, frame, T0, F0, FPS, DUR, frames: Math.round(DUR * FPS) };
})();
