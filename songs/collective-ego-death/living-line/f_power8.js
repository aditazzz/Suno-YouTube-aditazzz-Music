// EIGHTH CUT copy of f_power4.js, written by make_power8.py: do not edit by hand. Needs people8. The two of them smile a little.
// Fourth cut: the great wave of the approved look frame (L4.power in a_look4.js, which stays as it is), drawn once for the film's peak,
// "and somehow more powerful". Not finished (the scene does that), and it hands back its river so the scene can run light up through it.
// -> a canvas with .river (pt(k, t): k across its bands, t from its foot to its lip) and .lip. Needs a_look4.js and what it needs.
function power4() {
  // "Maybe when it talks about power the line should become a formidable wave": the wave again, and this time it is made of
  // everything they are. It rears up behind them from the left, throws its lip over them and fills the frame; they stand inside
  // it, at ease, looking at each other. Nothing is centred and nothing radiates.
  const [oc, o] = L4.plate(), L = [0.8, -0.38, 0.5], J = JEWEL, r = rng(41), her = bustOf(HER, 996, 884, 0.64, -0.03, 1), him = bustOf(HIM, 1304, 878, 0.64, 0.03, -1);
  const IN = [[850, 1170], [724, 940], [730, 700], [862, 482], [1120, 344], [1430, 328], [1620, 430], [1640, 596]], OUT = [[-260, 1170], [-300, 640], [-200, 160], [160, -160], [800, -200], [1440, -76], [1806, 168], [1876, 640]];
  const R = river(IN, OUT, [0, 0.045, 0.17, 0.205, 0.34, 0.375, 0.5, 0.62, 0.655, 0.79, 0.93, 1], { wave: 0.02, freq: 15 }), P = cloisonne(), starts = [0.02, 0.03, 0.02, 0.03, 2, 0.03, 0.02, 0.02, 0.03, 0.03, 0.02];
  dust(o, 500, (i, r) => [r() * DW, r() * DH, 0.3 + 0.5 * r()], { seed: 3, rmax: 1.4, cols: ['#FFF2D6', '#A9CCEA', '#F6C9A0'] });
  stains(o, [[1300, 700, 420, '#14B8C4', 0.1], [1640, 860, 340, '#2A4FD0', 0.1], [1040, 600, 300, '#7A3FD0', 0.06]]);
  for (const [x, y, rad, col, sd] of [[1720, 880, 150, '#14B8C4', 2], [1500, 660, 110, '#F4C92E', 3], [1860, 1000, 120, '#E0218A', 5]]) L4.splash(o, x, y, rad, col, { a: 0.07, seed: sd });
  riverHair(P, R, { part: 'inner', starts, plain: [4] });
  L4.waveBands(P, R, starts);
  riverHair(P, R, { part: 'edges' });
  // the lip breaks: claws of foam fan out of it and curl back into the hollow, and the spray flies off them
  const claws = [[0.5, 210, 5.0, 26, 0.85], [2.2, 250, 4.6, 24, 0.75], [3.9, 320, 5.8, 32, 0.6], [5.6, 250, 4.6, 26, 0.5], [7.3, 300, 5.4, 30, 0.42], [9.0, 220, 4.4, 24, 0.34], [10.6, 190, 4.6, 24, 0.28]];
  for (const [kv, l, w, bb, a0] of claws) { const q = R.pt(kv, 1), d = R.dir(kv, 0.99), g = [q]; let p = q;
    for (const [a, m] of [[0.1, 0.34], [0.5, 0.36], [1.1, 0.3]]) { p = [p[0] + Math.cos(d + a0 * (0.4 + a)) * l * m, p[1] + Math.sin(d + a0 * (0.4 + a)) * l * m]; g.push(p); } plume(P, g, { curl: a0 >= 0 ? 1 : -1, barb: bb, w }); }
  for (const [kv, a2, len, c, sd] of [[1.3, 0.7, 150, 1, 21], [4.8, 0.3, 170, 1, 23], [8.2, -0.1, 150, -1, 25]]) { const q = R.pt(kv, 1), d = R.dir(kv, 0.99); tendril(P, q[0], q[1], d + a2, len, { curl: c, seed: sd, buds: [IVORY, '#14B8C4', '#2A4FD0', J[0], J[6]] }); }
  { const rr = rng(63), e = R.pt(R.K / 2, 1); for (let i = 0; i < 46; i++) { const an = lerp(0.5, 2.7, rr()), d = 90 + 420 * Math.pow(rr(), 1.3), x = e[0] + Math.cos(an) * d, y = e[1] + 40 + Math.sin(an) * d * 0.85, rad = 3 + 9 * Math.pow(rr(), 2.2), col = [IVORY, IVORY, '#14B8C4', '#2A4FD0', J[0], J[6]][(rr() * 6) | 0]; if (y > 1040 || x > 1890 || Math.hypot(x - 1304, y - 820) < 200 || Math.hypot(x - 996, y - 830) < 200) continue;
      P.cell(circlePts(x, y, rad, 14), mix(col, '#FFFFFF', 0.35), mix(col, '#07060A', 0.3), [x - rad, y - rad, x + rad, y + rad], { wire: 0.9, shadow: 0.3 }); } } // the heavier drops of the spray, never on the two of them
  P.flush(o, L, { glow: [0.17, 0.12] });
  { const e = R.pt(R.K / 2, 1), DC = ['#FFF2D6', '#FFF2D6', '#FFF2D6', '#A9CCEA', '#14B8C4', '#2A4FD0', '#E0218A', '#F4C92E'];
    dust(o, 2400, (i, r) => { const an = lerp(0.9, 3.0, r()), d = 20 + 560 * Math.pow(r(), 1.5); return [e[0] - 30 + Math.cos(an) * d * 1.1, e[1] + 60 + Math.sin(an) * d * 0.8, (1 - d / 640) * (0.5 + 0.5 * r())]; }, { seed: 9, cols: DC, rmax: 3.2 });
    dust(o, 700, (i, r) => { const t = lerp(0.3, 1, r()), q = R.pt(0, t), d = Math.pow(r(), 1.8) * 260; return [q[0] + 16 + d * 0.5 + (r() - 0.5) * 50, q[1] + 10 + d, (1 - d / 280) * smooth(0.3, 0.55, t)]; }, { seed: 12, cols: DC, rmax: 2.3 }); }
  drawHer(o, her, { life: 1, hair: 'long', L: [0.8, -0.38, 0.5], fx: { smile: 0.6 } }); // EIGHTH CUT: a small smile on each of them
  drawHim(o, him, { life: 1, L: [-0.8, -0.38, 0.5], fx: { smile: 0.5 } });
  oc.river = R; oc.lip = R.pt(R.K / 2, 1); return oc;
}
