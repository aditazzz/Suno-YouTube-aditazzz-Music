// The phone, showing the Claude app as she sent it (Nov 29): redrawn by hand in the film's line, never a pasted screenshot.
// Units inside drawPhone are those of her screenshot at 921 x 2000; the body is the gold line in relief, the screen is ivory.
const SANS = '"Helvetica Neue", Helvetica, Arial, "Liberation Sans", sans-serif', INK = '#2E2C28';
function rr(x, y, w, h, r) { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; }
function sparkMark(c, x, y, R, col = '#CC785C') { // a hand-cut burst: twelve uneven rays
  const A = [0.02, 0.5, 1.02, 1.6, 2.1, 2.62, 3.16, 3.7, 4.2, 4.74, 5.26, 5.78], Ln = [1, 0.78, 0.96, 0.84, 1, 0.8, 0.98, 0.82, 0.94, 0.86, 1, 0.8];
  c.save(); c.fillStyle = col; for (let i = 0; i < 12; i++) { const a = A[i] - 0.35, l = R * Ln[i], w = R * 0.085, cs = Math.cos(a), sn = Math.sin(a); c.beginPath(); c.moveTo(x - sn * w * 0.5, y + cs * w * 0.5); c.lineTo(x + cs * l - sn * w, y + sn * l + cs * w); c.lineTo(x + cs * l + sn * w, y + sn * l - cs * w); c.lineTo(x + sn * w * 0.5, y - cs * w * 0.5); c.closePath(); c.fill(); c.beginPath(); c.arc(x + cs * l, y + sn * l, w, 0, TAU); c.fill(); }
  c.beginPath(); c.arc(x, y, R * 0.2, 0, TAU); c.fill(); c.restore();
}
function drawPhone(out, cx, cy, Wp, rot, { greeting = 'Hey there, Adita', typed = null, keyboard = false, time = '7:52', L = [0.8, -0.38, 0.5] } = {}) {
  const k = Wp / 921, Hs = 2000, M = 24, place = c => { c.translate(cx, cy); c.rotate(rot); c.scale(k, k); c.translate(-921 / 2, -Hs / 2); };
  // the body: the gold line, in relief on the plate
  { const [lc, lx] = mkD(); lx.save(); place(lx); lx.strokeStyle = WIRE; lx.lineJoin = 'round'; lx.lineWidth = 9; lx.stroke(rr(-M, -M, 921 + 2 * M, Hs + 2 * M, 150)); lx.lineWidth = 4; lx.stroke(rr(-M - 16, -M - 16, 921 + 2 * M + 32, Hs + 2 * M + 32, 164));
    lx.lineWidth = 8; lx.lineCap = 'round'; for (const [x, y0, y1] of [[-M - 24, 420, 500], [-M - 24, 570, 720], [-M - 24, 760, 910], [921 + M + 24, 640, 880]]) { lx.beginPath(); lx.moveTo(x, y0); lx.lineTo(x, y1); lx.stroke(); } lx.restore();
    const az = Math.atan2(L[1], L[0]); out.save(); place(out); out.fillStyle = '#050506'; out.shadowColor = 'rgba(0,0,0,0.7)'; out.shadowBlur = 40 * S; out.shadowOffsetY = 14 * S; out.fill(rr(-M - 16, -M - 16, 921 + 2 * M + 32, Hs + 2 * M + 32, 164)); out.restore();
    inlay(out, lc, relief(lc, { az, glintLo: 0.5, glintHi: 1.5 }), { bloom: [0.2, 0.26], shadow: 0.6, az }); }
  const [sc, c] = mkD(); c.save(); place(c); const scr = rr(0, 0, 921, Hs, 128); c.save(); c.clip(scr);
  { const g = c.createLinearGradient(0, 0, 0, Hs); g.addColorStop(0, '#F8F6EF'); g.addColorStop(1, '#F1EEE4'); c.fillStyle = g; c.fillRect(0, 0, 921, Hs); }
  c.strokeStyle = 'rgba(90,70,40,0.045)'; c.lineWidth = 2; c.beginPath(); for (let y = 6; y < Hs; y += 9) { c.moveTo(0, y); c.lineTo(921, y); } c.stroke(); // the screen is a plate too: the faintest ruling
  const txt = (s, x, y, font, col, al = 'left') => { c.font = font; c.fillStyle = col; c.textAlign = al; c.textBaseline = 'middle'; c.fillText(s, x, y); };
  const ln = (pts, w = 5, col = INK) => { c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (const p of pts) c.lineTo(p[0], p[1]); c.stroke(); };
  const disc = (x, y, r, fill, sh = 0) => { c.save(); if (sh) { c.shadowColor = 'rgba(60,50,30,0.16)'; c.shadowBlur = 26 * k * S; c.shadowOffsetY = 8 * k * S; } c.fillStyle = fill; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); c.restore(); };
  const mic = (x, y, s = 1, col = INK) => { c.strokeStyle = col; c.lineWidth = 4.2 * s; c.lineCap = 'round'; c.stroke(rr(x - 8 * s, y - 20 * s, 16 * s, 28 * s, 8 * s)); c.beginPath(); c.arc(x, y - 2 * s, 15 * s, 0.12, Math.PI - 0.12); c.stroke(); ln([[x, y + 13 * s], [x, y + 21 * s]], 4.2 * s, col); };
  // status bar
  c.fillStyle = '#050506'; c.fill(rr(336, 30, 250, 72, 36));
  txt(time, 113, 68, `700 36px ${SANS}`, '#0B0B0B');
  for (let i = 0; i < 4; i++) { c.fillStyle = i < 3 ? '#0B0B0B' : '#BDBDBD'; c.fill(rr(654 + i * 12, 76 - i * 6 - 8, 8, 12 + i * 6, 2)); }
  for (const [r0, w] of [[26, 6], [16, 6], [6, 7]]) { c.strokeStyle = '#0B0B0B'; c.lineWidth = w; c.lineCap = 'butt'; c.beginPath(); c.arc(735, 82, r0, -Math.PI * 0.75, -Math.PI * 0.25); c.stroke(); }
  c.strokeStyle = 'rgba(11,11,11,0.45)'; c.lineWidth = 3; c.stroke(rr(772, 53, 58, 28, 9)); c.fillStyle = '#0B0B0B'; c.fill(rr(777, 58, 40, 18, 5)); c.fill(rr(833, 61, 4, 12, 2));
  // the two round buttons
  disc(88, 176, 46, '#FFFFFF', 1); ln([[70, 160], [106, 160]]); ln([[70, 176], [106, 176]]); ln([[70, 192], [92, 192]]);
  disc(833, 176, 46, '#FFFFFF', 1); { const gx = 833, gy = 178; c.strokeStyle = INK; c.lineWidth = 4.6; c.lineJoin = 'round'; c.beginPath(); c.moveTo(gx - 18, gy + 16); c.lineTo(gx - 18, gy - 4); c.arc(gx, gy - 4, 18, Math.PI, 0); c.lineTo(gx + 18, gy + 16); c.quadraticCurveTo(gx + 12, gy + 8, gx + 6, gy + 16); c.quadraticCurveTo(gx, gy + 8, gx - 6, gy + 16); c.quadraticCurveTo(gx - 12, gy + 8, gx - 18, gy + 16); c.stroke(); c.fillStyle = INK; for (const d of [-7, 7]) { c.beginPath(); c.ellipse(gx + d, gy - 2, 2.6, 4, 0, 0, TAU); c.fill(); } }
  // the mark and the greeting
  const gy = keyboard ? 581 : 961; sparkMark(c, 460, gy, 50); txt(greeting, 460, gy + 122, '600 78px Cormorant', '#3A3936', 'center'); c.strokeStyle = '#3A3936'; c.lineWidth = 2.2; c.lineJoin = 'round'; c.strokeText(greeting, 460, gy + 122);
  // the chat box
  if (keyboard) {
    c.save(); c.shadowColor = 'rgba(60,50,30,0.12)'; c.shadowBlur = 30 * k * S; c.shadowOffsetY = 6 * k * S; c.fillStyle = '#FBFAF7'; c.fill(rr(18, 1045, 886, 215, 50)); c.restore(); c.strokeStyle = '#E6E3DA'; c.lineWidth = 2.5; c.stroke(rr(18, 1045, 886, 215, 50));
    if (typed) { txt(typed, 46, 1108, `400 43px ${SANS}`, '#1F1E1C'); const w = c.measureText(typed).width; c.fillStyle = '#C88A2C'; c.fill(rr(46 + w + 6, 1082, 5, 54, 2.5)); } else { txt('Chat with Claude', 46, 1108, `400 44px ${SANS}`, '#8B8981'); c.fillStyle = '#9A9890'; c.fillRect(42, 1080, 3, 56); }
    disc(71, 1207, 37, '#F0EEE6'); ln([[55, 1207], [87, 1207]], 4); ln([[71, 1191], [71, 1223]], 4);
    c.fillStyle = '#F0EEE6'; c.fill(rr(126, 1170, 363, 74, 37)); txt('Opus 5.5', 160, 1208, `500 35px ${SANS}`, '#2B2A27'); const w0 = c.measureText('Opus 5.5 ').width; txt('Medium', 160 + w0, 1208, `400 35px ${SANS}`, '#8B8981');
    disc(638, 1207, 37, '#F0EEE6'); mic(638, 1206, 0.85);
    if (typed) { disc(850, 1207, 37, '#CC785C'); ln([[850, 1224], [850, 1191]], 5, '#FFFFFF'); ln([[836, 1205], [850, 1191], [864, 1205]], 5, '#FFFFFF'); }
    else { c.fillStyle = '#141413'; c.fill(rr(692, 1170, 195, 74, 37)); [10, 22, 34, 20, 8].forEach((h, i) => ln([[732 + i * 9.5, 1207 - h / 2], [732 + i * 9.5, 1207 + h / 2]], 3.6, '#FFFFFF')); txt('Talk', 786, 1208, `700 35px ${SANS}`, '#FFFFFF'); }
    // the keyboard
    c.fillStyle = '#E2E3E8'; c.fill(rr(0, 1280, 921, 760, 60)); for (const [s2, x] of [['I', 153], ['The', 460], ['I’m', 767]]) txt(s2, x, 1332, `400 44px ${SANS}`, '#3C3C3E', 'center'); c.fillStyle = '#C9CAD0'; c.fillRect(305, 1306, 2, 50); c.fillRect(612, 1306, 2, 50);
    const key = (x, y, w, s2, f = 40) => { c.save(); c.shadowColor = 'rgba(0,0,0,0.25)'; c.shadowBlur = 0; c.shadowOffsetY = 2.5 * k * S; c.fillStyle = '#FFFFFF'; c.fill(rr(x, y, w, 92, 13)); c.restore(); if (s2) txt(s2, x + w / 2, y + 47, `500 ${f}px ${SANS}`, '#0B0B0B', 'center'); };
    'QWERTYUIOP'.split('').forEach((ch, i) => key(14 + i * 90.6, 1388, 77, ch)); 'ASDFGHJKL'.split('').forEach((ch, i) => key(59 + i * 90.6, 1505, 77, ch)); 'ZXCVBNM'.split('').forEach((ch, i) => key(150 + i * 90.6, 1622, 77, ch));
    key(14, 1622, 104, ''); { const x = 66, y = 1668; c.fillStyle = '#0B0B0B'; c.beginPath(); c.moveTo(x, y - 22); c.lineTo(x + 24, y + 2); c.lineTo(x + 12, y + 2); c.lineTo(x + 12, y + 20); c.lineTo(x - 12, y + 20); c.lineTo(x - 12, y + 2); c.lineTo(x - 24, y + 2); c.closePath(); c.fill(); }
    key(803, 1622, 104, ''); { const x = 855, y = 1668; ln([[x - 26, y], [x - 8, y - 18], [x + 22, y - 18], [x + 22, y + 18], [x - 8, y + 18], [x - 26, y]], 4.5, '#0B0B0B'); ln([[x - 2, y - 8], [x + 12, y + 8]], 4.5, '#0B0B0B'); ln([[x + 12, y - 8], [x - 2, y + 8]], 4.5, '#0B0B0B'); }
    key(14, 1740, 100, '123', 34); key(127, 1740, 100, ''); { const x = 177, y = 1786; c.strokeStyle = '#0B0B0B'; c.lineWidth = 4.5; c.beginPath(); c.arc(x, y, 19, 0, TAU); c.stroke(); c.beginPath(); c.arc(x, y + 2, 10, 0.25, Math.PI - 0.25); c.stroke(); c.fillStyle = '#0B0B0B'; for (const d of [-7, 7]) { c.beginPath(); c.arc(x + d, y - 6, 2.6, 0, TAU); c.fill(); } }
    key(240, 1740, 440, ''); txt('EN', 658, 1812, `500 22px ${SANS}`, '#B5B6BB', 'center'); key(694, 1740, 213, ''); { const x = 800, y = 1786; ln([[x + 20, y - 14], [x + 20, y + 4], [x - 18, y + 4]], 5, '#0B0B0B'); ln([[x - 6, y - 8], [x - 18, y + 4], [x - 6, y + 16]], 5, '#0B0B0B'); }
    { const x = 90, y = 1916; c.strokeStyle = '#0B0B0B'; c.lineWidth = 4.5; c.beginPath(); c.arc(x, y, 26, 0, TAU); c.stroke(); c.beginPath(); c.ellipse(x, y, 11, 26, 0, 0, TAU); c.stroke(); ln([[x - 26, y], [x + 26, y]], 4, '#0B0B0B'); ln([[x - 22, y - 13], [x + 22, y - 13]], 3.5, '#0B0B0B'); ln([[x - 22, y + 13], [x + 22, y + 13]], 3.5, '#0B0B0B'); } mic(832, 1908, 1.5, '#0B0B0B');
  } else {
    c.save(); c.shadowColor = 'rgba(60,50,30,0.14)'; c.shadowBlur = 36 * k * S; c.shadowOffsetY = 8 * k * S; c.fillStyle = '#FFFFFF'; c.fill(rr(33, 1803, 854, 109, 55)); c.restore();
    disc(88, 1858, 37, '#F0EEE6'); ln([[72, 1858], [104, 1858]], 4); ln([[88, 1842], [88, 1874]], 4); txt('Chat with Claude', 155, 1859, `400 44px ${SANS}`, '#8B8981');
    disc(621, 1858, 37, '#F0EEE6'); mic(621, 1857, 0.85); c.fillStyle = '#141413'; c.fill(rr(676, 1821, 195, 74, 37)); [10, 22, 34, 20, 8].forEach((h, i) => ln([[716 + i * 9.5, 1858 - h / 2], [716 + i * 9.5, 1858 + h / 2]], 3.6, '#FFFFFF')); txt('Talk', 770, 1859, `700 35px ${SANS}`, '#FFFFFF');
  }
  c.restore(); c.restore();
  out.save(); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'lighter'; out.filter = `blur(${46 * S}px)`; out.globalAlpha = 0.3; out.drawImage(sc, 0, 0); out.filter = 'none'; out.globalAlpha = 1; out.globalCompositeOperation = 'source-over'; out.drawImage(sc, 0, 0); out.restore(); // the screen is the one lamp in the room
}
