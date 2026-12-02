// Shared by the scenes of the fourth cut (Nov 30). Needs f_people.js.
// Her bust drawn 1780 design units tall, as tallBust() does for the third cut's bust: the upper picture, and the lower one
// drawn again 700 lower and joined across a soft seam at her shoulders. -> a canvas W x round(1780 S)
function tallHer(ox = 1120, oy = 436, sc = 1.72, rot = -0.12, opts = {}) {
  const [h, hx] = mkD(); drawHer(hx, bustOf(HER, ox, oy, sc, rot, 1), opts);
  const [h2, hx2] = mkD(); drawHer(hx2, bustOf(HER, ox, oy - 700, sc, rot, 1), opts);
  hx2.globalCompositeOperation = 'destination-in'; const g = hx2.createLinearGradient(0, 150, 0, 200); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, '#000'); hx2.fillStyle = g; hx2.fillRect(0, 0, DW, DH);
  const [t, tx] = mk(W, Math.round(BUST_H * S)); tx.drawImage(h, 0, 0); tx.drawImage(h2, 0, Math.round(700 * S)); return t;
}
// the outline of her as stone (the pixie, swept up) as one fill function with .T, for distance fields and outlines
function stoneSil(ox, oy, sc, rot) { const f = bustOf(HER, ox, oy, sc, rot, 1), H = herHair(f, 'pixie'), d = ctx => { ctx.fill(f.sil); H.drawHair(ctx); }; d.T = f.T; d.sil = f.sil; d.sc = sc; d.rot = rot; d.f = f; return d; }
// One picture takes the place of another along a soft front that travels across it (a wipe). a, b: canvases of the same size;
// u: 0 (all a) .. 1 (all b); dir: the unit vector the front travels along; soft: the width of the front as a fraction of the
// travel; lag: how far behind the front the old picture is still whole (so that the new one is opaque before the old one goes).
// tmp: two scratch canvases of that size. Draws into ctx with the transform it already has, at (0, 0, dw, dh).
function wipePair(ctx, a, b, u, tmp, { dir = [0.12, 1], soft = 0.16, lag = 0.07, dw, dh, alpha = 1 } = {}) {
  const w = a.width, h = a.height, l = Math.hypot(dir[0], dir[1]), dx = dir[0] / l, dy = dir[1] / l, ext = Math.abs(dx) * w + Math.abs(dy) * h, x0 = dx < 0 ? w : 0, y0 = dy < 0 ? h : 0;
  const grad = (x, e0, e1, inv) => { const g = x.createLinearGradient(x0, y0, x0 + dx * ext, y0 + dy * ext), c0 = clamp(e0), c1 = clamp(Math.max(e1, e0 + 1e-4)); g.addColorStop(0, inv ? 'rgba(0,0,0,0)' : '#000'); g.addColorStop(c0, inv ? 'rgba(0,0,0,0)' : '#000'); g.addColorStop(c1, inv ? '#000' : 'rgba(0,0,0,0)'); g.addColorStop(1, inv ? '#000' : 'rgba(0,0,0,0)'); return g; };
  const e = lerp(-soft, 1 + lag + soft, u);
  { const [c, x] = tmp[0]; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, w, h); x.drawImage(a, 0, 0); x.globalCompositeOperation = 'destination-in'; x.fillStyle = grad(x, e - lag - soft, e - lag, true); x.fillRect(0, 0, w, h); ctx.globalAlpha = alpha; ctx.drawImage(c, 0, 0, dw, dh); }
  { const [c, x] = tmp[1]; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, w, h); x.drawImage(b, 0, 0); x.globalCompositeOperation = 'destination-in'; x.fillStyle = grad(x, e - soft, e, false); x.fillRect(0, 0, w, h); ctx.globalAlpha = alpha; ctx.drawImage(c, 0, 0, dw, dh); }
  ctx.globalAlpha = 1;
}
// the outline of her alive (her hair down in long waves) as one fill function with .T, for distance fields and outlines.
// Its locks are filled in white: use it for masks and for cutting things out, and fill .sil where a colour is wanted.
function aliveSil(ox, oy, sc, rot) { const f = bustOf(HER, ox, oy, sc, rot, 1), H = herHair(f, 'long'), d = ctx => { ctx.fill(f.sil); H.drawHair(ctx); }; d.T = f.T; d.sil = f.sil; d.sc = sc; d.rot = rot; d.f = f; return d; }
