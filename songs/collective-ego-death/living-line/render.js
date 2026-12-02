#!/usr/bin/env node
// The Living Line renderer: Canvas 2D drawn in headless Chromium, one browser per worker. It calls no model.
//
//   node render.js anim  <name> <scripts,comma> <S> <frame0> <frame1> [workers] [step]
//        -> ../build/anim/<name>/f_%05d.jpg  1920x1080, numbered by FILM frame (24 fps), plus meta.json and status.json
//           (test renders, SOFT=1, go to ../build/test/<name>/ instead and always overwrite)
//        <frame0>..<frame1> are the study's own frames (0 = its first); the file number is the study's F0 + frame.
//        <scripts> are loaded after the core: "a_shell" loads a_shell.js, "weave" loads f_weave.js.
//        <S> is the supersampling scale (1.25 for motion, 1.5 for stills; small values like 0.5 for quick tests).
//   node render.js still <S> <frame> [frame ...]
//        -> ../build/stills/<frame>.jpg  1920x1080 (frames: shell weave orchid star toaster)
//
// Env: OUT=<dir>      output folder instead of ../build/...
//      WORKERS=<n>    default worker count for anim when not given (default: cores - 2, at most 10)
//      CHANNEL=chrome use the installed Chrome instead of Playwright's Chromium (tried automatically as a fallback)
//      GPU=1          let Chromium use the GPU. Off by default: this pipeline reads pixels back all the time, so the
//                     CPU rasteriser is faster, and it draws the same picture on every machine.
//      FORCE=1        re-render frames that already exist (anim resumes by default; a different S or script list also re-renders)
//      SOFT=1         always exit 0 (test renders: errors go to status.json and the log, not to the queue's alerts)
const path = require('path'), fs = require('fs'), os = require('os');
const HERE = __dirname, BUILD = path.join(HERE, '..', 'build');
// Motion blur: living-line/mblur.json {"shutter":0.5,"thr":6,"tail":0.001,"maxLevel":6} turns it on for anim renders.
// Each frame is sampled at several times inside its exposure (shutter = fraction of a frame, 0.5 = a 180 degree shutter)
// and the samples are averaged in linear light. The number of samples doubles until one more doubling changes no more than
// `tail` of the pixels by more than `thr` levels, so still frames cost two samples and fast travel gets up to 2^maxLevel - 1.
const MB = (() => { try { return JSON.parse(fs.readFileSync(path.join(HERE, 'mblur.json'), 'utf8')); } catch (e) { return null; } })();
const FONTS = ['400 20px Cormorant', '600 20px Cormorant', 'italic 400 20px Cormorant', '400 20px JBMono', '500 20px JBMono'];

function loadPlaywright() {
  const cands = ['playwright', path.join(HERE, 'node_modules/playwright'), path.join(HERE, '../../great-idea-ted-v3/web/node_modules/playwright'),
    path.join(HERE, '../../please-hold/web/node_modules/playwright'), '/opt/node-tools/node_modules/playwright'];
  for (const c of cands) { try { return require(c); } catch (e) { /* next */ } }
  throw new Error('playwright not found (tried ' + cands.join(', ') + ')');
}
const { chromium } = loadPlaywright();

let launchOpt = null;
// never wait on a browser that will not shut down: the frames are on disk, the process exit takes the browsers with it
const closeSoon = b => Promise.race([b.close().catch(() => {}), new Promise(r => setTimeout(r, 4000))]);
// if nothing has been rendered for 3 minutes, stop here instead of holding the studio queue
let lastProgress = Date.now();
setInterval(() => { if (Date.now() - lastProgress > 180000) { console.log('[ERR] no frame finished for 3 minutes, giving up'); process.exit(process.env.SOFT ? 0 : 1); } }, 5000).unref();
async function launch() {
  const args = process.env.GPU ? ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] : ['--disable-gpu'];
  // the first launch finds out which browser works here; every later launch uses the same one straight away
  const tries = launchOpt ? [launchOpt] : process.env.CHANNEL ? [{ channel: process.env.CHANNEL }] : [{}, { channel: 'chrome' }];
  let err;
  for (const t of tries) { try { const b = await chromium.launch({ headless: true, args, ...t }); if (!launchOpt) { launchOpt = t; console.log('[launch] using', JSON.stringify(t)); } return b; } catch (e) { err = e; console.log('[launch] failed with', JSON.stringify(t), String(e && e.message || e).split('\n')[0].slice(0, 200)); } }
  throw err;
}

async function openPage(browser, scripts, S, errors) {
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => { errors.push(String(e.message)); console.log('[ERR]', e.message); });
  p.on('console', m => { if (m.type() === 'error') console.log('[page]', m.text()); });
  await p.goto('file://' + path.join(HERE, 'index.html') + `?f=${scripts}&s=${S}`);
  await p.evaluate(async fonts => { await Promise.all(fonts.map(f => document.fonts.load(f))); }, FONTS);
  return p;
}

const jpegOf = url => Buffer.from(url.split(',')[1], 'base64');

async function anim(name, scripts, S, f0, f1, nw, step) {
  // test renders (SOFT=1) go to build/test/<name>/ and always overwrite, so a small-scale look never passes for a real frame
  const test = !!process.env.SOFT;
  const dir = process.env.OUT || path.join(BUILD, test ? 'test' : 'anim', name); fs.mkdirSync(dir, { recursive: true });
  let force = test || !!process.env.FORCE;
  try { const m0 = JSON.parse(fs.readFileSync(path.join(dir, 'meta.json'), 'utf8')); if (m0.S !== S || m0.scripts !== scripts) force = true; } catch (e) { /* first render here */ }
  const errors = [], t0 = Date.now(), kHist = {}; let done = 0, skipped = 0, meta = null, samples = 0;
  const want = []; for (let f = f0; f <= f1; f += step) want.push(f);
  const fileOf = (F0, f) => path.join(dir, `f_${String(F0 + f).padStart(5, '0')}.jpg`);
  const status = extra => fs.writeFileSync(path.join(dir, 'status.json'), JSON.stringify({ name, ok: !errors.length, done, skipped, total: want.length,
    seconds: +((Date.now() - t0) / 1000).toFixed(1), errors: errors.slice(0, 20), mblur: MB, samples, kHist, ...extra }, null, 1));
  const first = await launch().catch(e => { errors.push('launch: ' + String(e && e.message || e)); return null; });
  await Promise.all([...Array(nw)].map(async (_, w) => {
    let b;
    try {
      b = w === 0 && first ? first : await launch(); const p = await openPage(b, scripts, S, errors);
      const m = await p.evaluate(async n => { const a = AN[n]; await a.init(); return { T0: a.T0, F0: a.F0 || 0, FPS: a.FPS, DUR: a.DUR, frames: a.frames }; }, name);
      if (!meta) { meta = m; fs.writeFileSync(path.join(dir, 'meta.json'), JSON.stringify({ name, scripts, S, ...m, rendered: [f0, f1], step, mblur: MB }, null, 1)); }
      for (let i = w; i < want.length; i += nw) {
        const f = want[i], out = fileOf(m.F0, f);
        if (!force && fs.existsSync(out) && fs.statSync(out).size > 1000) { skipped++; continue; }
        const { url, k } = await p.evaluate(async ([n, f, mb]) => {
          const a = AN[n], o = document.createElement('canvas'); o.width = 1920; o.height = 1080;
          const x = o.getContext('2d', { willReadFrequently: !!mb }); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high';
          const shot = async u => { SUBT = u / a.FPS; const c = await a.frame(f); SUBT = 0; x.drawImage(c, 0, 0, 1920, 1080); return x.getImageData(0, 0, 1920, 1080).data; };
          if (!mb) { SUBT = 0; const c = await a.frame(f); x.drawImage(c, 0, 0, 1920, 1080); return { url: o.toDataURL('image/jpeg', 0.97), k: 1 }; }
          const SH = mb.shutter, N = 1920 * 1080, d1 = await shot(SH / 2), keep = new ImageData(new Uint8ClampedArray(d1), 1920, 1080), d2 = await shot(SH / 4);
          let same = true; for (let i = 0; i < d1.length; i += 4) if (d1[i] !== d2[i] || d1[i + 1] !== d2[i + 1] || d1[i + 2] !== d2[i + 2]) { same = false; break; }
          if (same) { x.putImageData(keep, 0, 0); return { url: o.toDataURL('image/jpeg', 0.97), k: 1 }; } // nothing moved during the exposure
          const lin = new Float32Array(256); for (let i = 0; i < 256; i++) lin[i] = Math.pow(i / 255, 2.2);
          const acc = new Float32Array(N * 3), prev = new Uint8Array(N * 3), od = keep.data; let k = 0;
          const add = d => { for (let p = 0, q = 0; q < acc.length; p += 4, q += 3) { acc[q] += lin[d[p]]; acc[q + 1] += lin[d[p + 1]]; acc[q + 2] += lin[d[p + 2]]; } k++; };
          for (let p = 0, q = 0; q < prev.length; p += 4, q += 3) { prev[q] = d1[p]; prev[q + 1] = d1[p + 1]; prev[q + 2] = d1[p + 2]; }
          add(d1); add(d2); add(await shot(SH * 3 / 4));
          // the average so far, as a picture; returns how far it moved from the previous average (all but `tail` of the pixels moved less)
          const develop = () => { const h = new Uint32Array(256), g = 1 / 2.2;
            for (let p = 0, q = 0; q < acc.length; p += 4, q += 3) { let m = 0; for (let c = 0; c < 3; c++) { const v = Math.pow(acc[q + c] / k, g) * 255 + 0.5 | 0, e = Math.abs(v - prev[q + c]); if (e > m) m = e; prev[q + c] = v; od[p + c] = v; } h[m]++; }
            let over = 0, lim = N * mb.tail, D = 255; while (D > 0 && over + h[D] <= lim) { over += h[D]; D--; } return D; };
          let D = develop();
          for (let lv = 3; D > mb.thr && lv <= mb.maxLevel; lv++) { const n2 = 1 << lv; for (let j = 1; j < n2; j += 2) add(await shot(SH * j / n2)); D = develop(); }
          x.putImageData(keep, 0, 0); return { url: o.toDataURL('image/jpeg', 0.97), k };
        }, [name, f, MB]);
        fs.writeFileSync(out + '.part', jpegOf(url)); fs.renameSync(out + '.part', out); lastProgress = Date.now();
        done++; samples += k; kHist[k] = (kHist[k] || 0) + 1;
        if (done % 8 === 0 || done + skipped === want.length) { console.log(`${done + skipped}/${want.length} frames, ${((Date.now() - t0) / Math.max(done, 1) / 1000).toFixed(2)} s/frame effective`); status({ running: true }); }
      }
    } catch (e) { errors.push('worker ' + w + ': ' + String(e && e.message || e)); console.log('[ERR] worker', w, e && e.message || e); }
    finally { if (b) await closeSoon(b); }
  }));
  status({ running: false });
  console.log(`total ${((Date.now() - t0) / 1000).toFixed(0)} s, ${done} rendered, ${skipped} already there, ${errors.length} errors -> ${dir}`);
  return errors.length;
}

async function stills(S, names) {
  const dir = process.env.OUT || path.join(BUILD, 'stills'); fs.mkdirSync(dir, { recursive: true });
  const errors = []; const b = await launch();
  try {
    const p = await openPage(b, names.join(','), S, errors);
    for (const n of names) {
      const t = Date.now();
      try {
        const url = await p.evaluate(async n => {
          const c = await FR[n](), o = document.createElement('canvas'); o.width = 1920; o.height = 1080;
          const x = o.getContext('2d'); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, 1920, 1080);
          return o.toDataURL('image/jpeg', 0.97);
        }, n);
        fs.writeFileSync(path.join(dir, n + '.jpg'), jpegOf(url));
        console.log(n, 'done in', ((Date.now() - t) / 1000).toFixed(1), 's');
      } catch (e) { errors.push(n + ': ' + String(e && e.message || e)); console.log('[ERR]', n, e && e.message || e); }
    }
  } finally { await closeSoon(b); }
  fs.writeFileSync(path.join(dir, 'status.json'), JSON.stringify({ ok: !errors.length, names, errors }, null, 1));
  return errors.length;
}

(async () => {
  const [mode, ...a] = process.argv.slice(2); let bad = 0;
  if (mode === 'anim' && a.length >= 5) {
    const cores = os.cpus().length, dflt = +process.env.WORKERS || Math.max(1, Math.min(10, cores - 2));
    bad = await anim(a[0], a[1], +a[2], +a[3], +a[4], Math.max(1, +(a[5] || dflt)), Math.max(1, +(a[6] || 1)));
  } else if (mode === 'still' && a.length >= 2) {
    bad = await stills(+a[0], a.slice(1));
  } else {
    console.log('usage: node render.js anim <name> <scripts> <S> <frame0> <frame1> [workers] [step] | node render.js still <S> <frame> [frame ...]');
    process.exit(2);
  }
  process.exit(bad && !process.env.SOFT ? 1 : 0);
})().catch(e => { console.log('[ERR]', e && e.stack || e); process.exit(process.env.SOFT ? 0 : 1); });
