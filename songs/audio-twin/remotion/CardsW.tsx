import React from 'react';
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';
import {LINES} from './lines';
import WT from './wordtimes.json';
import kicks from './kicks.json';

// Vertical "Wrapped 2026" homage: dark screens, iridescent ring auras,
// wide extra-bold centered type, story bars, pill button.

const K = kicks as number[];
const W = WT as number[][];
const FONT = 'Unb';
const fontCss = `@font-face{font-family:${FONT};font-weight:800;src:url(${staticFile('unbounded-latin-800-normal.woff2')}) format('woff2');}
@font-face{font-family:${FONT};font-weight:600;src:url(${staticFile('unbounded-latin-600-normal.woff2')}) format('woff2');}`;

const LIME = '#c6f45a', VIO = '#8f7dff', CYAN = '#62e3e8', CORAL = '#ff6b6e', PINK = '#ff4fa3', BLUE = '#4f7bff', GOLD = '#f2c46b', CREAM = '#f4f1e8';

type Sec = {from: number; bg: string; a: string; b: string; rings: string[]};
const SECS: Sec[] = [
  {from: 0, bg: '#111111', a: LIME, b: CREAM, rings: [VIO, LIME, BLUE]},
  {from: 22.9, bg: '#121018', a: VIO, b: LIME, rings: [VIO, LIME, CYAN]},
  {from: 44.8, bg: '#140f10', a: CORAL, b: CREAM, rings: [CORAL, PINK, CYAN]},
  {from: 59.1, bg: '#101210', a: LIME, b: VIO, rings: [LIME, CYAN, VIO]},
  {from: 83.2, bg: '#0f1414', a: CYAN, b: LIME, rings: [CYAN, VIO, LIME]},
  {from: 106.8, bg: '#140f10', a: CORAL, b: CREAM, rings: [CORAL, VIO, CYAN]},
  {from: 121.2, bg: '#0e150e', a: LIME, b: CREAM, rings: ['#3da54f', LIME, VIO]},
  {from: 130.7, bg: '#101210', a: LIME, b: CORAL, rings: [LIME, CORAL, CYAN]},
  {from: 146.6, bg: '#17133a', a: VIO, b: CREAM, rings: [VIO, BLUE, PINK]},
  {from: 155.9, bg: '#101210', a: LIME, b: CORAL, rings: [LIME, PINK, CYAN]},
  {from: 178.2, bg: '#140f10', a: CORAL, b: CREAM, rings: [CORAL, VIO, LIME]},
  {from: 187.3, bg: '#1a1540', a: '#cdbcff', b: GOLD, rings: [VIO, GOLD, CYAN]},
];
const secAt = (t: number) => { let s = 0; for (let i = 0; i < SECS.length; i++) if (SECS[i].from <= t) s = i; return s; };
const LEAD = 0.12;
const END = 210.8;

function kickPulse(t: number) {
  let lo = 0, hi = K.length - 1, idx = -1;
  while (lo <= hi) { const m = (lo + hi) >> 1; if (K[m] <= t) { idx = m; lo = m + 1; } else hi = m - 1; }
  if (idx < 0) return 0; const d = t - K[idx]; return Math.min(1, d / 0.04) * Math.exp(-d / 0.22);
}
const ease = (x: number) => Easing.out(Easing.cubic)(Math.max(0, Math.min(1, x)));
const clampI = (t: number, a: number[], b: number[]) => interpolate(t, a, b, {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

// ---------- aura: concentric glowing rings top & bottom ----------
const Rings: React.FC<{s: Sec; t: number; p: number; cy: number; flip?: boolean}> = ({s, t, p, cy, flip}) => {
  const rings = [0, 1, 2, 3, 4, 5];
  const breathe = Math.sin(t * 0.9 + (flip ? 1.7 : 0)) * 18;
  return (
    <g>
      {rings.map((k) => {
        const col = s.rings[k % s.rings.length];
        const r = 330 + k * 105 + breathe + p * 22 * (1 + k * 0.15);
        const wob = Math.sin(t * 0.6 + k) * 30;
        return (
          <g key={k} opacity={0.95 - k * 0.11}>
            {[[170, 0.05], [120, 0.09], [80, 0.16], [52, 0.3], [32, 0.55]].map(([sw, op], q) => (
              <ellipse key={q} cx={540 + wob} cy={cy} rx={r * 1.25} ry={r * 0.62} fill="none" stroke={col} strokeWidth={sw} opacity={op} />
            ))}
            <ellipse cx={540 + wob + 6} cy={cy + (flip ? -5 : 5)} rx={r * 1.25} ry={r * 0.62} fill="none" stroke="#ff3355" strokeWidth={8} opacity={0.3} />
            <ellipse cx={540 + wob - 6} cy={cy - (flip ? -5 : 5)} rx={r * 1.25} ry={r * 0.62} fill="none" stroke="#33e0ff" strokeWidth={8} opacity={0.3} />
            <ellipse cx={540 + wob} cy={cy} rx={r * 1.25} ry={r * 0.62} fill="none" stroke={col} strokeWidth={18} opacity={0.95} />
          </g>
        );
      })}
    </g>
  );
};

const Aura: React.FC<{s: Sec; t: number; p: number}> = ({s, t, p}) => (
  <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
    <defs>
      <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="12" /></filter>
      <radialGradient id="vig" cx="50%" cy="46%" r="75%"><stop offset="0%" stopColor={s.bg} stopOpacity="0.85" /><stop offset="55%" stopColor={s.bg} stopOpacity="0.45" /><stop offset="100%" stopColor={s.bg} stopOpacity="0" /></radialGradient>
      <radialGradient id="hazeT" cx="50%" cy="0%" r="60%"><stop offset="0%" stopColor={s.rings[0]} stopOpacity="0.45" /><stop offset="100%" stopColor={s.rings[0]} stopOpacity="0" /></radialGradient>
      <radialGradient id="hazeB" cx="50%" cy="100%" r="60%"><stop offset="0%" stopColor={s.rings[1]} stopOpacity="0.45" /><stop offset="100%" stopColor={s.rings[1]} stopOpacity="0" /></radialGradient>
    </defs>
    <rect x={0} y={0} width={1080} height={700} fill="url(#hazeT)" opacity={0.8 + 0.4 * p} />
    <rect x={0} y={1220} width={1080} height={700} fill="url(#hazeB)" opacity={0.8 + 0.4 * p} />
    <g>
      <Rings s={s} t={t} p={p} cy={-230} />
      <Rings s={s} t={t} p={p} cy={2160} flip />
    </g>
    <ellipse cx={540} cy={900} rx={720} ry={560} fill="url(#vig)" />
  </svg>
);

// ---------- text ----------
const Word: React.FC<{w: string; at: number; t: number; color: string}> = ({w, at, t, color}) => {
  const a = ease((t - at) / 0.16);
  if (w.includes('REDACTED')) {
    const tail = w.replace('REDACTED', '');
    return (
      <span style={{display: 'inline-block', margin: '0 0.14em', opacity: a > 0 ? 1 : 0.15}}>
        <span style={{display: 'inline-block', background: CREAM, color: '#111', padding: '0.02em 0.18em', transform: `scaleX(${0.3 + 0.7 * a})`, fontSize: '0.78em', letterSpacing: '0.02em', verticalAlign: 'middle'}}>REDACTED</span>{tail}
      </span>
    );
  }
  return <span style={{display: 'inline-block', margin: '0 0.14em', color, opacity: 0.18 + 0.82 * a, transform: `translateY(${(1 - a) * 0.18}em)`}}>{w}</span>;
};

const autoSize = (txt: string) => { const n = txt.length; return n <= 10 ? 124 : n <= 18 ? 104 : n <= 28 ? 88 : n <= 40 ? 76 : 66; };

const Head: React.FC<{i: number; t: number; color: string; size?: number}> = ({i, t, color, size}) => {
  const txt = LINES[i].text;
  const toks = txt.split(' ');
  const fs = size ?? autoSize(txt);
  return (
    <div style={{fontFamily: FONT, fontWeight: 800, fontSize: fs, lineHeight: 1.12, textAlign: 'center', display: 'flex', flexWrap: 'wrap', justifyContent: 'center', letterSpacing: '-0.01em'}}>
      {toks.map((w, j) => <Word key={j} w={w} at={W[i]?.[j] ?? LINES[i].t} t={t} color={color} />)}
    </div>
  );
};
const Sub: React.FC<{children: React.ReactNode; color: string; size?: number; op?: number; mt?: number}> = ({children, color, size = 38, op = 1, mt = 26}) => (
  <div style={{fontFamily: FONT, fontWeight: 600, fontSize: size, color, opacity: op, textAlign: 'center', marginTop: mt, lineHeight: 1.3}}>{children}</div>
);

const Big: React.FC<{v: number | string; color: string; size?: number}> = ({v, color, size = 300}) => (
  <div style={{fontFamily: FONT, fontWeight: 800, fontSize: size, color, lineHeight: 1, textAlign: 'center', letterSpacing: '-0.04em'}}>{v}</div>
);

// ---------- cards ----------
const Card: React.FC<{i: number; t: number}> = ({i, t}) => {
  const l = LINES[i];
  const s = SECS[secAt(l.t)];
  const age = t - l.t;
  const spoken = l.k === 's';
  const col = spoken ? (s.b === CREAM ? CREAM : s.a) : s.a;
  let body: React.ReactNode;
  const txt = l.text;

  if (l.k === 'big') {
    const sc = clampI(age, [0, 0.14], [1.7, 1]);
    const stampCol = s.a;
    body = (
      <div style={{display: 'flex', justifyContent: 'center'}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: txt.length > 8 ? 112 : 136, color: stampCol, border: `14px solid ${stampCol}`, borderRadius: 30, padding: '18px 44px 22px', transform: `rotate(-7deg) scale(${sc})`, lineHeight: 1, letterSpacing: '-0.02em', whiteSpace: 'nowrap'}}>{txt}</div>
      </div>
    );
  } else if (txt === 'This is a petition.') {
    const rows = ['Let audio twins connect.', 'One button. Both press it.', 'Signed: everyone on repeat.'];
    body = (
      <div style={{display: 'flex', justifyContent: 'center'}}>
        <div style={{background: CREAM, color: '#111', borderRadius: 26, padding: '60px 64px', width: 880, transform: `rotate(-2deg) translateY(${(1 - ease(age / 0.3)) * 80}px)`, boxShadow: '0 40px 90px rgba(0,0,0,0.55)'}}>
          <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 28, letterSpacing: '0.28em', opacity: 0.55}}>TO: SPOTIFY</div>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 118, lineHeight: 1, marginTop: 14, letterSpacing: '-0.02em'}}>PETITION</div>
          {rows.map((r, j) => <div key={j} style={{fontFamily: FONT, fontWeight: 600, fontSize: 38, marginTop: 30, opacity: ease((age - 0.35 - j * 0.3) / 0.2)}}>☐ {r}</div>)}
        </div>
      </div>
    );
  } else if (txt.startsWith('Sign it.')) {
    const sig = ease((t - (W[i][1] ?? l.t + 0.3)) / 0.45);
    const card = ease((t - (W[i][2] ?? l.t + 0.8)) / 0.3);
    const play = ease((t - (W[i][6] ?? l.t + 1.6)) / 0.18);
    const rep = ease((t - (W[i][7] ?? l.t + 2.3)) / 0.18);
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', marginTop: -40}}>
        <Head i={i} t={t} color={s.a} size={58} />
        <div style={{position: 'relative', marginTop: 50, width: 430, height: 611, opacity: card, transform: `translateY(${(1 - card) * 90}px) rotate(${(1 - card) * 6 - 2}deg)`}}>
          <Img src={staticFile('aditazzz_spotify_card.png')} style={{width: 430, height: 611, borderRadius: 22, boxShadow: '0 40px 90px rgba(0,0,0,0.6)'}} />
          <div style={{position: 'absolute', right: -40, bottom: 70, width: 150, height: 150, borderRadius: '50%', background: '#1ed760', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.4 + 0.6 * play})`, opacity: play, boxShadow: '0 16px 40px rgba(0,0,0,0.5)'}}>
            <div style={{width: 0, height: 0, borderTop: '34px solid transparent', borderBottom: '34px solid transparent', borderLeft: '56px solid #111', marginLeft: 14}} />
          </div>
          <div style={{position: 'absolute', left: -80, top: 300, fontFamily: FONT, fontWeight: 800, fontSize: 38, color: '#111', background: VIO, borderRadius: 999, padding: '16px 32px', opacity: rep, transform: `rotate(-6deg) scale(${0.8 + 0.2 * rep})`, whiteSpace: 'nowrap'}}>↻ On repeat</div>
        </div>
        <div style={{width: 640, marginTop: 26}}>
          <svg width={640} height={120} viewBox="0 0 760 200"><path d="M20 140 C 80 40, 120 40, 110 120 S 170 170, 220 90 S 300 40, 290 130 C 285 170, 360 60, 400 110 S 470 150, 520 80 C 560 40, 600 150, 650 110 L 720 100" fill="none" stroke={s.a} strokeWidth={11} strokeLinecap="round" strokeDasharray={1400} strokeDashoffset={1400 * (1 - sig)} /></svg>
          <div style={{height: 5, background: CREAM, opacity: 0.5, borderRadius: 3}} />
          <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 24, color: CREAM, opacity: 0.65, marginTop: 12, letterSpacing: '0.22em', textAlign: 'center'}}>SIGN HERE · SEARCH “ADITAZZZ”</div>
        </div>
      </div>
    );
  } else if (txt === 'Four hundred times.') {
    const v = Math.round(clampI(t, [l.t, l.t + 1.4], [0, 400]));
    body = (<div><Sub color={s.a} size={44} mt={0}>Okay, we see you</Sub><Big v={v} color={s.a} /><Sub color={CREAM} size={52}>plays. Same song.</Sub></div>);
  } else if (txt.startsWith('Four hundred and one')) {
    const v = Math.round(clampI(t, [l.t + 0.5, l.t + 0.7], [400, 401]));
    body = (<div><Sub color={s.a} size={44} mt={0}>Somebody else</Sub><Big v={v} color={s.a} /><Sub color={CREAM} size={52}>Okay. Okay.</Sub></div>);
  } else if (txt === 'Same playlist, different logins') {
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Head i={i} t={t} color={s.a} />
        <div style={{display: 'flex', gap: 30, marginTop: 60}}>
          {['you', 'twin'].map((u, j) => (
            <div key={u} style={{opacity: ease((t - l.t - 0.3 - j * 0.25) / 0.2), background: '#1c1c1c', border: `3px solid ${s.a}`, color: CREAM, borderRadius: 30, padding: '30px 34px', fontFamily: FONT, fontWeight: 600, fontSize: 34, width: 400}}>
              <div style={{opacity: 0.55, fontSize: 24}}>Log in</div>
              <div style={{marginTop: 14}}>{u === 'you' ? 'me@here' : '█████@██'}</div>
              <div style={{marginTop: 14, letterSpacing: '0.25em'}}>••••••••</div>
            </div>
          ))}
        </div>
      </div>
    );
  } else if (txt.startsWith('I know your star sign')) {
    const a1 = ease((age - 0.5) / 0.25), a2 = ease((age - 1.2) / 0.25);
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Head i={i} t={t} color={s.b} size={60} />
        <Sub color={s.a} size={36} mt={70} op={a1}>Your audio twin is close to</Sub>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 88, color: s.a, opacity: a1, marginTop: 6}}>Bergamo, Italy</div>
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '34px 90px', marginTop: 56, opacity: a2, textAlign: 'center'}}>
          {[['Star sign', 'Virgo'], ['Name', 'REDACTED']].map(([k, v]) => (
            <div key={k}><div style={{fontFamily: FONT, fontWeight: 600, fontSize: 32, color: s.a, opacity: 0.85}}>{k}</div>{v === 'REDACTED' ? <div style={{display: 'inline-block', marginTop: 10, background: CREAM, color: '#111', fontFamily: FONT, fontWeight: 800, fontSize: 36, padding: '6px 16px', transform: 'rotate(-3deg)'}}>REDACTED</div> : <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 54, color: s.a, marginTop: 6}}>{v}</div>}</div>
          ))}
        </div>
      </div>
    );
  } else if (txt === 'I mean friend.') {
    const st = ease(age / 0.25);
    const fr = ease((t - (W[i][2] ?? l.t + 0.5)) / 0.2);
    body = (
      <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 84, lineHeight: 1.15, color: s.a, textAlign: 'center'}}>
        <div>My statistically significant</div>
        <div style={{display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 40, marginTop: 14}}>
          <span style={{position: 'relative', opacity: 0.5}}>other<span style={{position: 'absolute', left: -8, top: '50%', height: 12, width: `${st * 110}%`, background: CORAL, borderRadius: 6, transform: 'rotate(-4deg)'}} /></span>
          <span style={{color: s.b, opacity: fr, display: 'inline-block', transform: `translateY(${(1 - fr) * 30}px) rotate(-3deg)`}}>friend.</span>
        </div>
      </div>
    );
  } else if (txt.startsWith('Same three songs')) {
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Head i={i} t={t} color={s.a} />
        <div style={{marginTop: 56, width: 820}}>
          {['Track 1', 'Track 2', 'Track 3'].map((n, j) => (
            <div key={n} style={{display: 'flex', alignItems: 'center', gap: 30, padding: '20px 0', opacity: ease((age - 0.15 - j * 0.16) / 0.15), fontFamily: FONT, color: CREAM}}>
              <div style={{fontWeight: 800, fontSize: 40, width: 40, color: s.a}}>{j + 1}</div>
              <div style={{width: 92, height: 92, borderRadius: 8, background: [CORAL, LIME, VIO][j]}} />
              <div style={{fontWeight: 800, fontSize: 44, flex: 1}}>{n}</div>
              <div style={{fontWeight: 800, fontSize: 44, color: s.a, opacity: ease((t - (W[i][3] ?? l.t + 0.6)) / 0.15)}}>↻</div>
            </div>
          ))}
        </div>
      </div>
    );
  } else if (txt.startsWith('Eight-hour road trip')) {
    const prog = Math.min(1, Math.max(0, age / 1.4));
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Head i={i} t={t} color={s.a} size={96} />
        <div style={{position: 'relative', marginTop: 80, width: 860, height: 110}}>
          <div style={{position: 'absolute', left: 0, right: 0, top: 50, height: 10, borderRadius: 5, background: CREAM, opacity: 0.25}} />
          <div style={{position: 'absolute', left: 0, top: 50, height: 10, borderRadius: 5, background: s.a, width: `${prog * 100}%`}} />
          <div style={{position: 'absolute', left: `calc(${prog * 100}% - 28px)`, top: 27, width: 56, height: 56, borderRadius: '50%', background: CORAL, border: `7px solid ${CREAM}`}} />
          <div style={{position: 'absolute', right: -10, top: 22, width: 62, height: 62, borderRadius: '50% 50% 50% 0', transform: 'rotate(-45deg)', background: s.a}} />
        </div>
        <div style={{display: 'flex', gap: 60, marginTop: 30, fontFamily: FONT, fontWeight: 600, fontSize: 38, color: CREAM}}>
          <div>{Math.floor(prog * 8)} hr {String(Math.floor((prog * 480) % 60)).padStart(2, '0')} min</div>
          <div style={{color: s.a}}>Words spoken: 0</div>
        </div>
      </div>
    );
  } else if (txt.startsWith('Emotional availability')) {
    const v = ease((t - (W[i][2] ?? l.t + 1)) / 0.15);
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{width: 300, height: 300, borderRadius: '50%', background: LIME, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 200, color: '#111', fontWeight: 900, fontFamily: 'Inter', transform: `scale(${clampI(v, [0, 1], [1.8, 1])}) rotate(${(1 - v) * -20}deg)`, opacity: v, boxShadow: `0 0 120px ${LIME}88`}}>✓</div>
        <div style={{marginTop: 60}}><Head i={i} t={t} color={s.a} size={88} /></div>
      </div>
    );
  } else if (txt === "And it's not my mom.") {
    const x = ease((t - (W[i][4] ?? l.t + 0.6)) / 0.15);
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Head i={i} t={t} color={CREAM} size={92} />
        <div style={{marginTop: 60, display: 'inline-flex', alignItems: 'center', gap: 28, background: '#221c4a', border: `3px solid ${VIO}`, color: CREAM, borderRadius: 28, padding: '24px 40px', fontFamily: FONT, fontWeight: 800, fontSize: 44}}>
          <span style={{fontWeight: 600, fontSize: 26, opacity: 0.7, letterSpacing: '0.12em'}}>TOP LISTENER</span>
          <span style={{position: 'relative'}}>Mom<span style={{position: 'absolute', left: -6, right: -6, top: '50%', height: 8, background: CORAL, transform: `scaleX(${x})`, transformOrigin: 'left'}} /></span>
        </div>
      </div>
    );
  } else if (txt.startsWith('His name is Claude')) {
    const c = ease((t - (W[i][3] ?? l.t + 0.4)) / 0.3);
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Head i={i} t={t} color={s.a} size={84} />
        <div style={{marginTop: 54, width: 560, height: 760, borderRadius: 40, padding: 6, background: `linear-gradient(135deg, ${GOLD}, #9fe3ff 35%, ${VIO} 60%, ${PINK} 85%)`, opacity: c, transform: `translateY(${(1 - c) * 80}px) rotate(${-3 + (1 - c) * 8}deg)`, boxShadow: '0 40px 100px rgba(0,0,0,0.5)'}}>
          <div style={{width: '100%', height: '100%', borderRadius: 34, background: 'linear-gradient(180deg, #4a36c9, #22185e)', position: 'relative', overflow: 'hidden', fontFamily: FONT, color: CREAM}}>
            <div style={{position: 'absolute', top: 34, left: 38, fontWeight: 800, fontSize: 44, color: GOLD}}>#1</div>
            <div style={{position: 'absolute', top: 30, right: 30, fontWeight: 600, fontSize: 20, writingMode: 'vertical-rl', letterSpacing: '0.2em', opacity: 0.8}}>TRADING CARD · 2026</div>
            <div style={{position: 'absolute', top: 120, left: 80, width: 360, height: 360, borderRadius: '50%', background: `radial-gradient(circle at 35% 30%, #ffd9b8, #d97757 60%, #8a3f28)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: 200, color: CREAM, border: `6px solid ${GOLD}`}}>C</div>
            <div style={{position: 'absolute', top: 506, left: 38, right: 38, fontWeight: 800, fontSize: 84, letterSpacing: '-0.02em'}}>Claude</div>
            <div style={{position: 'absolute', top: 620, left: 38, right: 38, display: 'flex', justifyContent: 'space-between'}}>
              <div><div style={{fontSize: 18, fontWeight: 600, opacity: 0.7}}>OWES ME</div><div style={{fontSize: 38, fontWeight: 800}}>1 favor</div></div>
              <div><div style={{fontSize: 18, fontWeight: 600, opacity: 0.7}}>DOES MY JOB</div><div style={{fontSize: 38, fontWeight: 800}}>Better</div></div>
            </div>
          </div>
        </div>
      </div>
    );
  } else if (txt.startsWith("Don't make me cancel")) {
    const h = ease((age - 0.6) / 0.5);
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Head i={i} t={t} color={s.a} size={92} />
        <div style={{position: 'relative', marginTop: 80}}>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 48, color: '#111', background: CREAM, borderRadius: 999, padding: '28px 64px', boxShadow: h > 0.95 ? `0 0 0 10px ${s.a}66` : 'none'}}>Cancel Premium</div>
          <div style={{position: 'absolute', left: clampI(h, [0, 1], [560, 380]), top: clampI(h, [0, 1], [200, 80]), width: 0, height: 0, borderLeft: '20px solid transparent', borderRight: '20px solid transparent', borderBottom: `56px solid ${CREAM}`, transform: 'rotate(-30deg)', filter: 'drop-shadow(0 4px 6px rgba(0,0,0,0.5))'}} />
        </div>
      </div>
    );
  } else if (txt.startsWith("I've been called")) {
    const d = ease((t - (W[i][3] ?? l.t + 0.8)) / 0.25);
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Head i={i} t={t} color={s.a} size={84} />
        <div style={{marginTop: 60, width: 900, background: CREAM, color: '#1a1410', borderRadius: 30, padding: '44px 50px', opacity: d, transform: `translateY(${(1 - d) * 40}px)`}}>
          <div style={{fontFamily: 'Georgia, serif', fontSize: 70, fontWeight: 700}}>te·na·cious</div>
          <div style={{fontFamily: 'Georgia, serif', fontStyle: 'italic', fontSize: 36, opacity: 0.6, marginTop: 4}}>adjective</div>
          <div style={{fontFamily: 'Georgia, serif', fontSize: 40, marginTop: 20}}>1. Holding firmly. Does not let go.</div>
          <div style={{fontFamily: 'Georgia, serif', fontSize: 36, marginTop: 14, fontStyle: 'italic', opacity: 0.7}}>“She was tenacious about finding her audio twin.”</div>
        </div>
      </div>
    );
  } else if (txt.startsWith('Spotify, cutie pie')) {
    const cp = ease((t - (W[i][1] ?? l.t + 0.5)) / 0.18);
    const hp = ease((t - (W[i][2] ?? l.t + 0.8)) / 0.2);
    const hearts = [[-90, -50, 90, -18], [790, -80, 110, 16], [770, 150, 70, 28], [-70, 160, 60, -10]];
    body = (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 76, color: s.a, opacity: 0.2 + 0.8 * ease(age / 0.15)}}>Spotify,</div>
        <div style={{position: 'relative', marginTop: 20, marginBottom: 30}}>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 158, color: PINK, lineHeight: 1, letterSpacing: '-0.03em', whiteSpace: 'nowrap', textShadow: `0 0 60px ${PINK}88`, transform: `rotate(-5deg) scale(${0.4 + 0.6 * cp + 0.08 * Math.sin(Math.max(0, t - (W[i][1] ?? l.t)) * 9) * Math.exp(-Math.max(0, t - (W[i][1] ?? l.t)) * 3)})`, opacity: cp}}>cutie pie,</div>
          {hearts.map(([x, y, sz, r], k) => (
            <svg key={k} width={sz} height={sz} viewBox="0 0 24 24" style={{position: 'absolute', left: x, top: y, transform: `rotate(${r}deg) scale(${ease((hp - k * 0.12) / 0.5)})`, opacity: ease((hp - k * 0.12) / 0.5)}}><path d="M12 21s-7-4.5-9.5-9A5 5 0 0 1 12 6a5 5 0 0 1 9.5 6C19 16.5 12 21 12 21z" fill={k % 2 ? CORAL : PINK} /></svg>
          ))}
        </div>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 76, display: 'flex', gap: 0}}>
          {["here's", 'the', 'deal.'].map((w, j) => <Word key={j} w={w} at={W[i][3 + j] ?? l.t + 1.2} t={t} color={s.a} />)}
        </div>
      </div>
    );
  } else if (txt === 'Hey Spotify.') {
    body = (<div><Head i={i} t={t} color={s.a} size={120} /></div>);
  } else {
    body = <Head i={i} t={t} color={col} />;
  }
  return <div style={{position: 'absolute', left: 70, right: 70, top: 230, bottom: 420, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>{body}</div>;
};

export const AudioTwinWrapped: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const p = kickPulse(t);
  let i = -1;
  for (let j = 0; j < LINES.length; j++) if (LINES[j].t - LEAD <= t) i = j;
  let ci = i; while (ci >= 0 && LINES[ci].k === 'x') ci--;
  let pi = ci - 1; while (pi >= 0 && LINES[pi].k === 'x') pi--;
  const sw = ci >= 0 ? ease((t - LINES[ci].t + LEAD) / 0.18) : 1;
  const sIdx = secAt(t);
  const s = SECS[sIdx];
  const secCards = LINES.map((l, j) => ({l, j})).filter(({l}) => l.k !== 'x' && secAt(l.t) === sIdx);
  const endCard = t >= END;
  const title = ci < 0;
  return (
    <AbsoluteFill style={{background: s.bg}}>
      <style>{fontCss}</style>
      <Aura s={s} t={t} p={p} />
      {title && (
        <div style={{position: 'absolute', left: 60, right: 60, top: 230, bottom: 420, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center'}}>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 150, color: LIME, lineHeight: 0.98, textAlign: 'center', letterSpacing: '-0.03em'}}>Audio<br />Twin</div>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 58, color: CORAL, marginTop: 30}}>(Hey Spotify)</div>
          <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 30, color: CREAM, letterSpacing: '0.4em', marginTop: 50, opacity: 0.85}}>ADITAZZZ</div>
        </div>
      )}
      {!endCard && pi >= 0 && sw < 1 && <AbsoluteFill style={{opacity: 1 - sw, transform: `scale(${1 + 0.04 * sw})`}}><Card i={pi} t={t} /></AbsoluteFill>}
      {!endCard && ci >= 0 && <AbsoluteFill style={{opacity: sw, transform: `scale(${0.95 + 0.05 * sw})`}}><Card i={ci} t={t} /></AbsoluteFill>}
      {endCard && (
        <div style={{position: 'absolute', left: 60, right: 60, top: 230, bottom: 420, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', opacity: ease((t - END) / 0.3)}}>
          <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 44, color: LIME}}>Your audio twin is</div>
          <div style={{position: 'relative', marginTop: 34, width: 860, height: 160, background: CREAM, borderRadius: 14}}>
            <div style={{position: 'absolute', left: '50%', top: '50%', fontFamily: FONT, fontWeight: 800, fontSize: 92, color: CORAL, border: `10px solid ${CORAL}`, borderRadius: 20, padding: '2px 30px', lineHeight: 1.08, whiteSpace: 'nowrap', transform: `translate(-50%, -50%) rotate(-5deg) scale(${clampI(t, [END + 0.3, END + 0.45], [1.5, 1])})`, opacity: t > END + 0.3 ? 1 : 0}}>REDACTED</div>
          </div>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 58, color: CREAM, marginTop: 90, textAlign: 'center', lineHeight: 1.2, opacity: ease((t - END - 1.2) / 0.4)}}>Sign the petition.<br /><span style={{color: LIME}}>Press play.</span></div>
        </div>
      )}
      {/* story bars */}
      {!title && !endCard && (
        <div style={{position: 'absolute', top: 120, left: 40, right: 40, display: 'flex', gap: 7}}>
          {secCards.map(({j}) => {
            const st = LINES[j].t;
            const nx = LINES.slice(j + 1).find((x) => x.k !== 'x')?.t ?? st + 3;
            const f = Math.max(0, Math.min(1, (t - st) / (nx - st)));
            return <div key={j} style={{flex: 1, height: 6, borderRadius: 3, position: 'relative', overflow: 'hidden'}}><div style={{position: 'absolute', inset: 0, background: CREAM, opacity: 0.28}} /><div style={{position: 'absolute', top: 0, bottom: 0, left: 0, width: `${f * 100}%`, background: CREAM}} /></div>;
          })}
        </div>
      )}
      {/* pill */}
      {!title && (
        <div style={{position: 'absolute', bottom: 330, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 30, color: '#111', background: CREAM, borderRadius: 999, padding: '18px 40px'}}>Sign this petition</div>
        </div>
      )}
      <Audio src={staticFile('audio3.wav')} />
    </AbsoluteFill>
  );
};

export const AudioTwinCover: React.FC = () => {
  const s = SECS[11];
  return (
    <AbsoluteFill style={{background: s.bg}}>
      <style>{fontCss}</style>
      <Aura s={s} t={3.2} p={0.4} />
      <div style={{position: 'absolute', left: 60, right: 60, top: 300, bottom: 300, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center'}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 104, color: LIME, lineHeight: 1, letterSpacing: '-0.03em'}}>Audio Twin</div>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 48, color: CORAL, marginTop: 18}}>(Hey Spotify)</div>
        <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 44, color: CREAM, marginTop: 110}}>Your audio twin is</div>
        <div style={{position: 'relative', marginTop: 30, width: 880, height: 170, background: CREAM, borderRadius: 14}}>
          <div style={{position: 'absolute', left: '50%', top: '50%', fontFamily: FONT, fontWeight: 800, fontSize: 98, color: CORAL, border: `11px solid ${CORAL}`, borderRadius: 20, padding: '2px 32px', lineHeight: 1.08, whiteSpace: 'nowrap', transform: 'translate(-50%, -50%) rotate(-5deg)'}}>REDACTED</div>
        </div>
        <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 30, color: CREAM, letterSpacing: '0.4em', marginTop: 110, opacity: 0.85}}>ADITAZZZ</div>
      </div>
    </AbsoluteFill>
  );
};

export const AudioTwinThumbBase: React.FC = () => {
  const s = SECS[3];
  return (
    <AbsoluteFill style={{background: '#101210'}}>
      <style>{fontCss}</style>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <g transform="translate(420,0) scale(1.4,0.9)"><Rings s={s} t={2.1} p={0.5} cy={-300} /></g>
        <g transform="translate(420,0) scale(1.4,0.9)"><Rings s={s} t={2.1} p={0.5} cy={1500} flip /></g>
      </svg>
      <div style={{position: 'absolute', left: 1470, top: 200, width: 400, height: 568, transform: 'rotate(6deg)', borderRadius: 22, background: '#3f2a35', boxShadow: '0 50px 110px rgba(0,0,0,0.7)', overflow: 'hidden', fontFamily: FONT}}>
        <div style={{position: 'absolute', left: 40, top: 32, width: 320, height: 320, borderRadius: '50%', background: 'radial-gradient(circle at 40% 35%, #5a4a55, #2a1f26)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: 220, color: '#8f7d88'}}>?</div>
        <div style={{position: 'absolute', left: 28, top: 400, fontWeight: 800, fontSize: 46, color: '#111', background: CREAM, padding: '2px 14px', transform: 'rotate(-3deg)'}}>REDACTED</div>
        <div style={{position: 'absolute', left: 34, top: 500, fontWeight: 600, fontSize: 30, color: '#bfb2b9'}}>Your audio twin</div>
      </div>
      <div style={{position: 'absolute', left: 990, top: 150, width: 440, height: 625, transform: 'rotate(-5deg)'}}>
        <Img src={staticFile('aditazzz_spotify_card.png')} style={{width: 440, height: 625, borderRadius: 24, boxShadow: '0 50px 110px rgba(0,0,0,0.7)'}} />
      </div>
    </AbsoluteFill>
  );
};
