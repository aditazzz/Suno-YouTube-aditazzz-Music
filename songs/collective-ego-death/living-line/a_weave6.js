// Sixth cut — Movement IV, the bridge, with the fraying of the fourth cut (Dec 1, 2026). Written by make_weave6.py from
// a_weave5.js, which is not touched. Adita on the fifth cut: "I liked the dramatic way the hammock frayed before more right
// now the fraying is very subtle. Can you keep the fraying the way it was but maybe keep some of the green sprouting too.
// The scene just isn't dramatic enough and the old fraying was stunning." 126.0 s to 156.25 s, film frames 3024 to 3749.
//   126.0  the travelling gold line sags into the near rim of a hammock; the net's threads are woven on the beats, and
//          the light comes up on her: asleep, curled on her side
//   130.3  "A bitter vine, a hammock bed / Ten nights convinced that I was dead": she rests. She breathes, the hammock sways
//   134.6  "I fought to keep my world intact": the net is pulled taut and hums; its far side closes in on her; her
//          breath quickens; the camera comes close
//   139.4  "Not one damn thing I clung to stayed": seven threads snap, one on each beat
//   142.95 "...the more it frayed": every thread lets go. Each parts into fibres that stream across the whole frame,
//          over her and under her, and turn from gold to green; the dark turns to deep blue; she is the still centre
//   144.6  "But it wasn't life it took from me": she breathes out; the gold line becomes the vine and flourishes over her
//   147.9  "And underneath the architecture": the ring and the ropes fall away; the picture pulls back; what let go
//          comes back under her; the line holds her like a mattress, and roots and branches grow from it
//   152.0  "There wasn't some improved edition": bare paper, and on it herself, in wonder (as in the fifth cut)
//   154.4  "Just the whole of me, embraced": the river and its orchids pour from her crown (as in the fifth cut)
// Request: test anim weave6 dep6,a_weave6 1.25 0 725 10 1
AN.weave6 = (() => {
  const F0 = 3024, FPS = 24, T0 = F0 / FPS /* 126.0 s */, DUR = 30.25, lg = Math.log, HV = B6.HV, L = B6.L, AZL = Math.atan2(L[1], L[0]);
  const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
  // the camera: total magnification, the point of the plate at the centre of the frame, and how the plate is turned
  const KM = pchip([[126.0, lg(1.6)], [129.8, lg(1.0)], [134.4, lg(1.08)], [138.6, lg(1.36)], [141.2, lg(1.3)], [143.4, lg(1.06)], [146.0, lg(0.98)], [147.9, lg(1.02)], [151.2, lg(HV.z)], [156.25, lg(HV.z)]], 0);
  const KX = pchip([[126.0, 960], [129.8, 960], [134.4, 940], [138.6, 850], [141.2, 880], [143.4, 955], [146.0, 960], [147.9, 972], [151.2, HV.cx], [156.25, HV.cx]], 0);
  const KY = pchip([[126.0, 520], [129.8, 540], [134.4, 548], [138.6, 572], [141.2, 560], [143.4, 530], [146.0, 520], [147.9, 536], [151.2, HV.cy], [156.25, HV.cy]], 0);
  const KT = pchip([[126.0, 0.05], [129.8, 0.07], [134.4, 0.075], [139.0, 0.09], [143.6, 0.07], [147.9, 0.06], [149.8, 0.03], [151.0, 0], [156.25, 0]], 0);
  const KW = pchip([[126.0, 0.3], [129.8, 0.07], [134.4, 0.02], [139.0, -0.06], [143.6, 0.0], [147.9, 0.06], [149.8, 0.03], [151.0, 0], [156.25, 0]], 0);
  const KR = pchip([[126.0, 0.015], [129.8, -0.004], [139.0, -0.008], [143.6, 0], [147.9, 0.006], [151.0, 0], [156.25, 0]], 0);
  const camAt = ts => {
    const ci = smooth(126.0, 129.8, ts), flat = smooth(149.8, 151.0, ts), tl = KT(ts), yw = KW(ts) + 0.012 * ci * (1 - flat) * Math.sin(ts * 0.43), rl = KR(ts), h = handCam(ts);
    const zl = lerp(1.6, 1 + (0.03 + 0.9 * Math.abs(tl) + 0.62 * Math.abs(yw) + 2 * Math.abs(rl)) * (1 - flat), ci); // the lens only covers the turn of the plate; the view gives the rest
    return { V: { z: Math.exp(KM(ts)) / zl, cx: KX(ts), cy: KY(ts) }, ci, flat, lens: { tilt: tl, yaw: yw, roll: rl, zoom: zl, cx: lerp(h.cx, 960, ci), cy: lerp(h.cy, 540, ci), focus: 0, range: lerp(520, 470, ci), maxBlur: 11 } };
  };
  let nz, pcB;
  const init = async () => { nz = makeNoise(51); B6.init();
    const lightP = (x, y) => 0.6 * Math.exp(-(((x - 1050) / 760) ** 2 + ((y - 520) / 470) ** 2));
    const [b, bx] = mkD(); plate(bx, { base: [8, 9, 15], tint: (x, y) => { const u = smooth(300, 1700, x); return [lerp(24, 20, u), lerp(22, 30, u), lerp(58, 70, u)]; }, sheen: lightP }); pcB = b; }; // surrender: indigo (the fourth cut's plate)
  const frame = async (f) => {
    const ts = T0 + f / FPS + SUBT, pk = ss((ts - B6.TW0) / (B6.TW1 - B6.TW0)); let cam = null, ci = 1, m = 1;
    if (pk < 1) {
      const C = camAt(ts), V = C.V, st = B6.state(ts), [oc, out] = mkD(), hand = 1 - smooth(126.0, 128.0, ts), rk = rake(ts, { amp: 1 - smooth(149.2, 151.0, ts) }); ci = C.ci; m = st.m;
      out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(neutralPlate(), 0, 0); if (st.pb > 0.003) { out.globalAlpha = st.pb; out.drawImage(pcB, 0, 0); } out.restore(); // while it lets go the dark turns to deep blue
      ground(out, V, 0.6 * smooth(126.4, 129.5, ts) * smooth(0.3, 0.8, V.z)); rk.paint(out);
      // the gold line's own light: at the hand-over it is lit as it was while it travelled alone (HAND), then as in the look frames
      const az = lerp(AZL, azHand(ts), hand), sh = (x, y) => lerp(1, 1.1, hand) * (1 + rk.f(x, y));
      const ro = { sheen: sh, az, glintLo: lerp(0.5, HAND.glintLo, hand), specCol: [255, lerp(244, HAND.specCol[1], hand), lerp(214, HAND.specCol[2], hand)] }, io = { shadow: lerp(0.6, 0.75, hand), az };
      if (ts < 127.3) { // the travelling line sags into the near rim of the hammock, its last cord, its rings and its ropes
        const mm = smooth(126.1, 127.28, ts), Wv = travelWave(ts, 540, 1 - mm, 400), cur = B6.linePts(0, st.D), ix = B6.idx(), parts = [];
        { const a = []; for (let i = 0; i <= 20; i++) a.push([lerp(B6.ROPE_L[0], B6.RL[0], i / 20), lerp(B6.ROPE_L[1], B6.RL[1], i / 20)]); parts.push([a, 6.5]); }
        { const a = B6.seg(cur, ix.iRL, ix.iU1, 0).map(p => [p[0], p[1]]); parts.push([a, 5.5]); const e = a[a.length - 1], b = []; for (let i = 0; i <= 20; i++) b.push([lerp(e[0], B6.RR[0], i / 20), lerp(e[1], B6.RR[1], i / 20)]); parts.push([b, 1.8]); }
        { const a = []; for (let i = 0; i <= 20; i++) a.push([lerp(B6.RR[0], B6.ROPE_R[0], i / 20), lerp(B6.RR[1], B6.ROPE_R[1], i / 20)]); parts.push([a, 6.5]); }
        const len = a => { let l = 0; for (let i = 1; i < a.length; i++) l += Math.hypot(a[i][0] - a[i - 1][0], a[i][1] - a[i - 1][1]); return l; }, Ls = parts.map(p => len(p[0])), Lt = Ls.reduce((a, b) => a + b, 0), Tg = resample(parts.flatMap(p => p[0]), 400);
        const wAt = s => { let c = 0; for (let k = 0; k < parts.length; k++) { c += Ls[k]; if (s <= c + 1) { const e = smooth(c - 30, c + 30, s); return k < parts.length - 1 ? lerp(parts[k][1], parts[k + 1][1], e) : parts[k][1]; } } return 6.5; };
        const prim = Tg.map((p, i) => { const q = viewX(V, p); return [lerp(Wv[i][0], q[0], mm), lerp(Wv[i][1], q[1], mm), lerp(TW, wAt(i / 399 * Lt) * V.z, mm)]; });
        B6.compose(out, V, st, { noLine: true }); halo(out, prim, hand);
        const [pc, px] = mkD(); ribbon(px, prim, PRIMARY); inlay(out, pc, relief(pc, { ...ro, glintHi: lerp(1.45, HAND.glintHi, hand) }), { ...io, bloom: [lerp(0.16, HAND.bloom[0], hand), lerp(0.22, HAND.bloom[1], hand)] });
      } else {
        if (hand > 0.01) { const cur = B6.linePts(st.m, st.D), ix = B6.idx(); halo(out, B6.seg(cur, ix.iRL, ix.iU1, 0).filter((p, i) => i % 3 === 0).map(p => viewX(V, p)), hand); }
        B6.compose(out, V, st, { front: { relief: hand > 0 ? { ...ro, glintHi: lerp(1.45, HAND.glintHi, hand) } : { sheen: sh }, inlay: hand > 0 ? { ...io, bloom: [lerp(0.16, HAND.bloom[0], hand), lerp(0.22, HAND.bloom[1], hand)] } : null } });
      }
      if (C.flat >= 1) cam = oc;
      else { const kick = clamp(st.kick, 0, 2), T = st.T; cam = camera(oc, { ...C.lens, cy: C.lens.cy + 3 * kick + 1.6 * T * nz(ts * 6.1, 3.3), cx: C.lens.cx + 1.2 * T * nz(ts * 5.3, 7.7), roll: C.lens.roll + 0.002 * kick + 0.0016 * T * nz(ts * 4.7, 1.1), bgColor: [9, 8, 10] }); }
    }
    if (pk > 0) { const pv = B6.portrait(ts); if (cam) { const [tc, tx] = mk(); wipePair(tx, cam, pv, pk, B6.wipeTmp(), { dir: [1, 0.18], soft: 0.15, lag: 0.05, dw: W, dh: H }); cam = tc; } else cam = pv; }
    finish(cam, { vig: lerp(lerp(lerp(0.8, 0.5, ci), 0.55, m), 0.14, pk), vcx: lerp(lerp(960, 900, ci), 820, pk), vcy: lerp(540, 560, ci), grainAmt: lerp(lerp(7, 6, ci), 5, pk), seed: F0 + f });
    return cam;
  };
  return { init, frame, T0, F0, FPS, DUR, frames: Math.round(DUR * FPS) };
})();
