import React from 'react';
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';
import {LINES, L} from './lines';
import WT from './wordtimes.json';
import kicks from './kicks.json';

const K = kicks as number[];
const W = WT as number[][];
const fontCss = `@font-face{font-family:Anton;src:url(${staticFile('anton.woff2')}) format('woff2');}`;

type Sec = {from: number; bg: string; fg: string; acc: string; name: string};
const SECS: Sec[] = [
  {from: 0, bg: '#0b0c0a', fg: '#d4f57a', acc: '#8a55ff', name: 'intro'},
  {from: 22.9, bg: '#6b3fe0', fg: '#f4f1e8', acc: '#d4f57a', name: 'v1'},
  {from: 44.8, bg: '#ff5c82', fg: '#0b0c0a', acc: '#f4f1e8', name: 'pre'},
  {from: 59.1, bg: '#d4f57a', fg: '#0b0c0a', acc: '#6b3fe0', name: 'chorus'},
  {from: 83.2, bg: '#1f4a17', fg: '#f4f1e8', acc: '#ff5c82', name: 'v2'},
  {from: 106.8, bg: '#ff5c82', fg: '#0b0c0a', acc: '#f4f1e8', name: 'pre'},
  {from: 121.2, bg: '#0b0c0a', fg: '#d4f57a', acc: '#ff5c82', name: 'rule'},
  {from: 130.7, bg: '#d4f57a', fg: '#0b0c0a', acc: '#6b3fe0', name: 'chorus'},
  {from: 146.6, bg: '#16163a', fg: '#f4f1e8', acc: '#8a55ff', name: 'bridge'},
  {from: 155.9, bg: '#d4f57a', fg: '#0b0c0a', acc: '#ff5c82', name: 'chorus'},
  {from: 178.2, bg: '#0b0c0a', fg: '#f4f1e8', acc: '#ff5c82', name: 'outro'},
  {from: 187.3, bg: '#d97757', fg: '#1a1410', acc: '#f4f1e8', name: 'claude'},
];
const secAt = (t: number) => { let s = 0; for (let i = 0; i < SECS.length; i++) if (SECS[i].from <= t) s = i; return s; };

function kickPulse(t: number) {
  let lo = 0, hi = K.length - 1, idx = -1;
  while (lo <= hi) { const m = (lo + hi) >> 1; if (K[m] <= t) { idx = m; lo = m + 1; } else hi = m - 1; }
  if (idx < 0) return 0; const d = t - K[idx]; return Math.min(1, d / 0.04) * Math.exp(-d / 0.2);
}

const LEAD = 0.15;
const VCtx = React.createContext(false);
const SC = 0.75;
const Stage: React.FC<{children: React.ReactNode}> = ({children}) => {
  const v = React.useContext(VCtx);
  if (!v) return <div style={{position: 'absolute', left: 140, top: 0, bottom: 0, right: 140, display: 'flex', alignItems: 'center'}}>{children}</div>;
  return <div style={{position: 'absolute', left: 64, top: 210, bottom: 360, right: 110, display: 'flex', alignItems: 'center'}}><div style={{width: 1200, flexShrink: 0, transform: `scale(${SC})`, transformOrigin: 'left center'}}>{children}</div></div>;
};
const END = 210.8;
const ease = (x: number) => Easing.out(Easing.cubic)(Math.max(0, Math.min(1, x)));

// One word that pops in at its sung time
const Word: React.FC<{w: string; at: number; t: number; color: string; s: Sec}> = ({w, at, t, color, s}) => {
  const a = ease((t - at) / 0.14);
  if (w.includes('REDACTED')) {
    const tail = w.replace('REDACTED', '');
    return (
      <span style={{display: 'inline-block', marginRight: '0.22em', opacity: a > 0 ? 1 : 0.0}}>
        <span style={{display: 'inline-block', background: '#0b0c0a', color: '#ff5c82', padding: '0 0.18em', transform: `scaleX(${0.2 + 0.8 * a}) rotate(-2deg)`, transformOrigin: 'left center', fontSize: '0.8em', lineHeight: 1.25, verticalAlign: 'middle', letterSpacing: '0.04em'}}>REDACTED</span>{tail}
      </span>
    );
  }
  return <span style={{display: 'inline-block', marginRight: '0.22em', color, opacity: 0.16 + 0.84 * a, transform: `translateY(${(1 - a) * 0.25}em) scale(${0.9 + 0.1 * a})`}}>{w}</span>;
};

const Words: React.FC<{i: number; t: number; color: string; s: Sec; size: number; font?: string}> = ({i, t, color, s, size, font}) => {
  const toks = LINES[i].text.split(' ');
  return (
    <div style={{fontFamily: font || 'Anton', fontSize: size, lineHeight: 1.08, maxWidth: 1560}}>
      {toks.map((w, j) => <Word key={j} w={w} at={W[i][j] ?? LINES[i].t} t={t} color={color} s={s} />)}
    </div>
  );
};

const Counter: React.FC<{from: number; to: number; t0: number; t: number; dur: number; s: Sec; label: string}> = ({from, to, t0, t, dur, s, label}) => {
  const v = Math.round(interpolate(t, [t0, t0 + dur], [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}));
  return (
    <div>
      <div style={{fontFamily: 'Anton', fontSize: 400, lineHeight: 0.9, color: s.fg}}>{v}</div>
      <div style={{fontFamily: 'Inter', fontWeight: 700, fontSize: 64, color: s.fg, opacity: 0.85, marginTop: 20}}>{label}</div>
    </div>
  );
};

const Card: React.FC<{i: number; t: number; p: number}> = ({i, t, p}) => {
  const l = LINES[i];
  const s = SECS[secAt(l.t)];
  const v = React.useContext(VCtx);
  const DW = v ? 1200 : 1640;
  const age = t - l.t;
  let body: React.ReactNode;
  if (l.k === 'big') {
    const sc = interpolate(age, [0, 0.12], [1.6, 1], {extrapolateRight: 'clamp'});
    body = <div style={{alignSelf: 'center', margin: '0 auto', fontFamily: 'Anton', fontSize: v ? 210 : 300, color: s.bg === '#ff5c82' ? '#0b0c0a' : '#ff5c82', border: `22px solid ${s.bg === '#ff5c82' ? '#0b0c0a' : '#ff5c82'}`, borderRadius: 36, padding: '6px 70px 20px', transform: `rotate(-6deg) scale(${sc})`, lineHeight: 1}}>{l.text}</div>;
  } else if (l.text === 'Four hundred times.') {
    body = <Counter from={0} to={400} t0={l.t} t={t} dur={1.6} s={s} label="plays. Same song." />;
  } else if (l.text.startsWith('Four hundred and one')) {
    body = <div><Counter from={400} to={401} t0={l.t + 0.5} t={t} dur={0.2} s={s} label="Somebody else. Okay. Okay." /></div>;
  } else if (l.text === 'Same playlist, different logins') {
    body = (
      <div>
        <Words i={i} t={t} color={s.fg} s={s} size={120} />
        <div style={{display: 'flex', gap: 40, marginTop: 50}}>
          {['you', 'twin'].map((u, j) => (
            <div key={u} style={{opacity: ease((t - l.t - 0.3 - j * 0.25) / 0.2), background: '#0b0c0a', color: '#f4f1e8', borderRadius: 28, padding: '26px 40px', fontFamily: 'Inter', fontWeight: 600, fontSize: 44, width: 520}}>
              <div style={{opacity: 0.6, fontSize: 30}}>Log in</div>
              <div style={{marginTop: 10}}>{u === 'you' ? 'me@here' : '██████@██'}</div>
              <div style={{marginTop: 10, letterSpacing: '0.3em'}}>••••••••</div>
            </div>
          ))}
        </div>
      </div>
    );
  } else if (l.text.startsWith('I know your star sign')) {
    body = (
      <div>
        <Words i={i} t={t} color={s.fg} s={s} size={110} />
        <div style={{display: 'flex', gap: 40, marginTop: 50}}>
          {[['Star sign', '✓ known'], ['City', '✓ known'], ['Name', '██████']].map(([k, v], j) => (
            <div key={k} style={{opacity: ease((t - l.t - 0.6 - j * 0.35) / 0.2), background: s.fg, color: s.bg, borderRadius: 24, padding: '24px 36px', fontFamily: 'Inter', fontWeight: 700, fontSize: 46, minWidth: 360}}>
              <div style={{fontSize: 28, opacity: 0.7}}>{k}</div>{v}
            </div>
          ))}
        </div>
      </div>
    );
  } else if (l.text === 'This is a petition.') {
    const rows = ['Let audio twins connect.', 'One button. Both press it.', 'Signed: everyone on repeat.'];
    body = (
      <div style={{background: '#f4f1e8', color: '#0b0c0a', borderRadius: 18, padding: '56px 70px', width: Math.min(1250, DW - 40), transform: `rotate(-1.5deg) translateY(${(1 - ease(age / 0.3)) * 60}px)`, boxShadow: '0 30px 80px rgba(0,0,0,0.45)'}}>
        <div style={{fontFamily: 'Inter', fontWeight: 700, fontSize: 30, letterSpacing: '0.3em', opacity: 0.55}}>TO: SPOTIFY</div>
        <div style={{fontFamily: 'Anton', fontSize: 170, lineHeight: 1, marginTop: 10}}>PETITION</div>
        {rows.map((r, j) => <div key={j} style={{fontFamily: 'Inter', fontWeight: 600, fontSize: 48, marginTop: 22, opacity: ease((age - 0.35 - j * 0.3) / 0.2)}}>☐ {r}</div>)}
      </div>
    );
  } else if (l.text.startsWith('Sign it.')) {
    const sig = ease((t - (W[i][1] ?? l.t + 0.3)) / 0.45);
    const play = ease((t - (W[i][6] ?? l.t + 1.6)) / 0.18);
    const rep = ease((t - (W[i][7] ?? l.t + 2.3)) / 0.18);
    const card = ease((t - (W[i][2] ?? l.t + 0.8)) / 0.3);
    body = (
      <div>
        <Words i={i} t={t} color={s.fg} s={s} size={78} />
        <div style={{display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 70, rowGap: 50, marginTop: 36}}>
          <div style={{width: 700}}>
            <svg width={700} height={170} viewBox="0 0 760 200"><path d="M20 140 C 80 40, 120 40, 110 120 S 170 170, 220 90 S 300 40, 290 130 C 285 170, 360 60, 400 110 S 470 150, 520 80 C 560 40, 600 150, 650 110 L 720 100" fill="none" stroke={s.fg} strokeWidth={10} strokeLinecap="round" strokeDasharray={1400} strokeDashoffset={1400 * (1 - sig)} /></svg>
            <div style={{height: 6, background: s.fg, opacity: 0.6, borderRadius: 3}} />
            <div style={{fontFamily: 'Inter', fontWeight: 700, fontSize: 32, color: s.fg, opacity: 0.7, marginTop: 14, letterSpacing: '0.2em'}}>SIGN HERE</div>
          </div>
          <div style={{flexShrink: 0, position: 'relative', width: 340, height: 483, opacity: card, transform: `translateY(${(1 - card) * 70}px) rotate(${(1 - card) * 6 - 2}deg)`}}>
            <Img src={staticFile('aditazzz_spotify_card.png')} style={{width: 340, height: 483, borderRadius: 18, boxShadow: '0 30px 70px rgba(0,0,0,0.6)'}} />
            <div style={{position: 'absolute', right: -34, bottom: 56, width: 124, height: 124, borderRadius: '50%', background: '#1ed760', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.4 + 0.6 * play})`, opacity: play}}>
              <div style={{width: 0, height: 0, borderTop: '28px solid transparent', borderBottom: '28px solid transparent', borderLeft: '46px solid #111', marginLeft: 12}} />
            </div>
          </div>
          <div style={{fontFamily: 'Inter', fontWeight: 700, fontSize: 54, color: s.bg, background: s.acc, borderRadius: 999, padding: '20px 44px', opacity: rep, transform: `scale(${0.8 + 0.2 * rep})`, whiteSpace: 'nowrap'}}>↻ On repeat</div>
        </div>
      </div>
    );
  } else if (l.text === 'I mean friend.') {
    const st = ease(age / 0.25);
    const fr = ease((t - (W[i][2] ?? l.t + 0.5)) / 0.2);
    body = (
      <div style={{fontFamily: 'Anton', fontSize: 132, lineHeight: 1.1, color: s.fg}}>
        <div>My statistically significant</div>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 50, marginTop: 10}}>
          <span style={{position: 'relative', opacity: 0.55}}>other<span style={{position: 'absolute', left: -10, top: '52%', height: 16, width: `${st * 108}%`, background: '#ff5c82', borderRadius: 8, transform: 'rotate(-4deg)'}} /></span>
          <span style={{color: s.acc, opacity: fr, transform: `translateY(${(1 - fr) * 30}px) rotate(-3deg)`, display: 'inline-block'}}>friend.</span>
        </div>
        <div style={{fontFamily: 'Inter', fontWeight: 700, fontSize: 48, opacity: 0.75 * ease(age / 0.2), marginTop: 30}}>I mean friend.</div>
      </div>
    );
  } else if (l.text.startsWith('Same three songs')) {
    body = (
      <div>
        <Words i={i} t={t} color={s.fg} s={s} size={110} />
        <div style={{marginTop: 46, width: 900, background: '#0b0c0a', borderRadius: 28, padding: '18px 34px'}}>
          {['Track 1', 'Track 2', 'Track 3'].map((n, j) => (
            <div key={n} style={{display: 'flex', alignItems: 'center', gap: 28, padding: '16px 0', borderBottom: j < 2 ? '2px solid rgba(244,241,232,0.12)' : 'none', opacity: ease((age - 0.15 - j * 0.18) / 0.15), fontFamily: 'Inter', color: '#f4f1e8'}}>
              <div style={{width: 64, height: 64, borderRadius: 10, background: ['#ff5c82', '#d4f57a', '#8a55ff'][j]}} />
              <div style={{fontWeight: 700, fontSize: 42, flex: 1}}>{n}</div>
              <div style={{fontWeight: 700, fontSize: 40, color: '#d4f57a', opacity: ease((t - (W[i][3] ?? l.t + 0.6)) / 0.15)}}>↻</div>
            </div>
          ))}
        </div>
      </div>
    );
  } else if (l.text.startsWith('Eight-hour road trip')) {
    const prog = Math.min(1, Math.max(0, age / 1.4));
    body = (
      <div>
        <Words i={i} t={t} color={s.fg} s={s} size={140} />
        <div style={{position: 'relative', marginTop: 70, width: Math.min(1300, DW - 60), height: 120}}>
          <div style={{position: 'absolute', left: 0, right: 0, top: 54, height: 12, borderRadius: 6, background: s.fg, opacity: 0.3}} />
          <div style={{position: 'absolute', left: 0, top: 54, height: 12, borderRadius: 6, background: s.fg, width: `${prog * 100}%`}} />
          <div style={{position: 'absolute', left: `calc(${prog * 100}% - 30px)`, top: 30, width: 60, height: 60, borderRadius: '50%', background: s.acc, border: `8px solid ${s.fg}`}} />
          <div style={{position: 'absolute', right: -10, top: 26, width: 68, height: 68, borderRadius: '50% 50% 50% 0', transform: 'rotate(-45deg)', background: s.fg}} />
        </div>
        <div style={{display: 'flex', gap: 60, marginTop: 20, fontFamily: 'Inter', fontWeight: 700, fontSize: 46, color: s.fg}}>
          <div>{Math.floor(prog * 8)} hr {String(Math.floor((prog * 480) % 60)).padStart(2, '0')} min</div>
          <div style={{opacity: 0.7}}>Words spoken: 0</div>
        </div>
      </div>
    );
  } else if (l.text === "And it's not my mom.") {
    const x = ease((t - (W[i][4] ?? l.t + 0.6)) / 0.15);
    body = (
      <div>
        <div style={{background: s.fg, color: s.bg, borderRadius: '48px 48px 48px 12px', padding: '36px 56px', display: 'inline-block', fontFamily: 'Inter', fontWeight: 700, fontSize: 96}}>
          <Words i={i} t={t} color={s.bg} s={s} size={96} font="Inter" />
        </div>
        <div style={{marginTop: 46, display: 'inline-flex', alignItems: 'center', gap: 30, background: '#f4f1e8', color: '#0b0c0a', borderRadius: 24, padding: '22px 40px', fontFamily: 'Inter', fontWeight: 700, fontSize: 46, marginLeft: 0}}>
          <span style={{opacity: 0.6, fontSize: 32}}>TOP LISTENER</span>
          <span style={{position: 'relative'}}>Mom<span style={{position: 'absolute', left: -6, right: -6, top: '50%', height: 8, background: '#ff5c82', transform: `scaleX(${x})`, transformOrigin: 'left'}} /></span>
          <span style={{opacity: x}}>██████</span>
        </div>
      </div>
    );
  } else if (l.text.startsWith("I've been called")) {
    const d = ease((t - (W[i][3] ?? l.t + 0.8)) / 0.25);
    body = (
      <div>
        <Words i={i} t={t} color={s.fg} s={s} size={120} />
        <div style={{marginTop: 50, width: 1150, background: '#f4f1e8', color: '#1a1410', borderRadius: 28, padding: '36px 50px', opacity: d, transform: `translateY(${(1 - d) * 40}px)`}}>
          <div style={{fontFamily: 'Georgia, serif', fontSize: 72, fontWeight: 700}}>te·na·cious <span style={{fontStyle: 'italic', fontWeight: 400, fontSize: 40, opacity: 0.6}}>adjective</span></div>
          <div style={{fontFamily: 'Georgia, serif', fontSize: 44, marginTop: 14}}>1. Holding firmly. Does not let go.</div>
          <div style={{fontFamily: 'Georgia, serif', fontSize: 40, marginTop: 10, fontStyle: 'italic', opacity: 0.7}}>“She was tenacious about finding her audio twin.”</div>
        </div>
      </div>
    );
  } else if (l.text.startsWith("If you'll share it")) {
    const ok = ease((t - (W[i][4] ?? l.t + 1)) / 0.2);
    body = (
      <div>
        <div style={{background: s.fg, color: s.bg, borderRadius: '48px 48px 48px 12px', padding: '36px 56px', maxWidth: 1450, fontFamily: 'Inter', fontWeight: 700, fontSize: 84, lineHeight: 1.15}}>
          <Words i={i} t={t} color={s.bg} s={s} size={84} font="Inter" />
        </div>
        <div style={{marginTop: 46, display: 'inline-flex', alignItems: 'center', gap: 24, background: '#1db954', color: '#0b0c0a', borderRadius: 999, padding: '20px 44px 20px 26px', fontFamily: 'Inter', fontWeight: 800, fontSize: 52, opacity: ok, transform: `scale(${0.8 + 0.2 * ok})`, transformOrigin: 'left center'}}>
          <span style={{width: 64, height: 64, borderRadius: '50%', background: '#0b0c0a', color: '#1db954', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', fontSize: 44}}>✓</span>Emotionally available
        </div>
      </div>
    );
  } else if (l.text.startsWith('Emotional availability')) {
    const v = ease((t - (W[i][2] ?? l.t + 1)) / 0.15);
    body = (
      <div style={{display: 'flex', alignItems: 'center', gap: 70}}>
        <div style={{flexShrink: 0, width: 300, height: 300, borderRadius: '50%', background: '#1db954', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 210, color: '#0b0c0a', fontWeight: 900, fontFamily: 'Inter', transform: `scale(${interpolate(v, [0, 1], [1.7, 1])}) rotate(${(1 - v) * -20}deg)`, opacity: v}}>✓</div>
        <div>
          <Words i={i} t={t} color={s.fg} s={s} size={120} />
        </div>
      </div>
    );
  } else if (l.text.startsWith('His name is Claude')) {
    const c = ease((t - (W[i][3] ?? l.t + 0.4)) / 0.25);
    body = (
      <div>
        <Words i={i} t={t} color={s.fg} s={s} size={130} />
        <div style={{marginTop: 50, display: 'flex', alignItems: 'center', gap: 36, background: '#f4f1e8', color: '#1a1410', borderRadius: 32, padding: '30px 44px', width: 860, opacity: c, transform: `translateY(${(1 - c) * 40}px)`}}>
          <div style={{width: 120, height: 120, borderRadius: '50%', background: '#1a1410', color: '#d97757', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 70}}>C</div>
          <div style={{fontFamily: 'Inter'}}>
            <div style={{fontWeight: 800, fontSize: 60}}>Claude</div>
            <div style={{fontWeight: 600, fontSize: 36, opacity: 0.6, marginTop: 4}}>Notes: owes me a favor</div>
          </div>
        </div>
      </div>
    );
  } else if (l.text.startsWith("Don't make me cancel")) {
    const h = ease((age - 0.6) / 0.5);
    body = (
      <div>
        <Words i={i} t={t} color={s.fg} s={s} size={120} />
        <div style={{position: 'relative', marginTop: 60, display: 'inline-block'}}>
          <div style={{fontFamily: 'Inter', fontWeight: 800, fontSize: 56, color: '#f4f1e8', background: '#1a1410', borderRadius: 999, padding: '26px 64px', boxShadow: h > 0.95 ? '0 0 0 8px rgba(244,241,232,0.5)' : 'none'}}>Cancel Premium</div>
          <div style={{position: 'absolute', left: interpolate(h, [0, 1], [640, 470]), top: interpolate(h, [0, 1], [190, 92]), width: 0, height: 0, borderLeft: '22px solid transparent', borderRight: '22px solid transparent', borderBottom: '60px solid #f4f1e8', transform: 'rotate(-30deg)', filter: 'drop-shadow(0 4px 6px rgba(0,0,0,0.4))'}} />
        </div>
      </div>
    );
  } else if (l.text.startsWith('Spotify, cutie pie')) {
    const cp = ease((t - (W[i][1] ?? l.t + 0.5)) / 0.18);
    const hp = ease((t - (W[i][2] ?? l.t + 0.8)) / 0.2);
    const hearts = [[-80, -40, 110, -18], [920, -80, 130, 16], [900, 190, 80, 28], [-70, 220, 70, -10]];
    body = (
      <div>
        <div style={{fontFamily: 'Anton', fontSize: 110, color: s.fg, opacity: 0.2 + 0.8 * ease(age / 0.15)}}>Spotify,</div>
        <div style={{position: 'relative', margin: '10px 0 20px'}}>
          <div style={{fontFamily: 'Anton', fontSize: 260, color: '#fff0f6', lineHeight: 1, whiteSpace: 'nowrap', textShadow: '0 10px 0 #b8336a, 0 0 70px rgba(255,79,163,0.7)', transform: `rotate(-4deg) scale(${0.4 + 0.6 * cp})`, transformOrigin: 'left center', opacity: cp, display: 'inline-block'}}>cutie pie,</div>
          {hearts.map(([x, y, sz, r], k) => (
            <svg key={k} width={sz} height={sz} viewBox="0 0 24 24" style={{position: 'absolute', left: x, top: y, transform: `rotate(${r}deg) scale(${ease((hp - k * 0.12) / 0.5)})`, opacity: ease((hp - k * 0.12) / 0.5)}}><path d="M12 21s-7-4.5-9.5-9A5 5 0 0 1 12 6a5 5 0 0 1 9.5 6C19 16.5 12 21 12 21z" fill={k % 2 ? '#fff0f6' : '#ff4fa3'} /></svg>
          ))}
        </div>
        <div style={{fontFamily: 'Anton', fontSize: 110, display: 'flex'}}>
          {["here's", 'the', 'deal.'].map((w, j) => <Word key={j} w={w} at={W[i][3 + j] ?? l.t + 1.2} t={t} color={s.fg} s={s} />)}
        </div>
      </div>
    );
  } else if (l.k === 's') {
    body = (
      <div style={{background: s.fg, color: s.bg, borderRadius: '48px 48px 48px 12px', padding: '36px 56px', maxWidth: 1400, fontFamily: 'Inter', fontWeight: 700, fontSize: 96, lineHeight: 1.15, transform: `scale(${0.92 + 0.08 * ease(age / 0.18)})`, transformOrigin: 'left bottom'}}>
        <Words i={i} t={t} color={s.bg} s={s} size={96} font="Inter" />
      </div>
    );
  } else {
    const n = l.text.length;
    body = <Words i={i} t={t} color={s.fg} s={s} size={n > 40 ? 112 : n > 28 ? 132 : 160} />;
  }
  return (
    <AbsoluteFill style={{background: s.bg, overflow: 'hidden'}}>
      <div style={{position: 'absolute', right: -260 + (i % 3) * 40, bottom: (v ? 120 : -330) + (i % 2) * 50, width: 640, height: 640, borderRadius: '50%', background: s.acc, opacity: 0.9, transform: `scale(${1 + 0.035 * p})`}} />
      <Stage>{body}</Stage>
    </AbsoluteFill>
  );
};

export const AudioTwinCards: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, width: VW} = useVideoConfig();
  const v = React.useContext(VCtx);
  const t = frame / fps;
  const p = kickPulse(t);
  let i = -1;
  for (let j = 0; j < LINES.length; j++) if (LINES[j].t - LEAD <= t) i = j;
  // skip clear-screen markers: keep previous visible card
  let ci = i; while (ci >= 0 && LINES[ci].k === 'x') ci--;
  let pi = ci - 1; while (pi >= 0 && LINES[pi].k === 'x') pi--;
  const sw = ci >= 0 ? ease((t - LINES[ci].t + LEAD) / 0.22) : 1;
  const sIdx = secAt(t);
  const secCards = LINES.map((l, j) => ({l, j})).filter(({l}) => l.k !== 'x' && secAt(l.t) === sIdx);
  const s = SECS[sIdx];
  const endCard = t >= END;
  return (
    <AbsoluteFill style={{background: '#0b0c0a'}}>
      <style>{fontCss}</style>
      {ci < 0 && (
        <AbsoluteFill style={{background: '#0b0c0a'}}><Stage><div>
          <div style={{fontFamily: 'Anton', fontSize: 260, color: '#d4f57a', lineHeight: 1}}>AUDIO TWIN</div>
          <div style={{fontFamily: 'Inter', fontWeight: 700, fontSize: 44, letterSpacing: '0.42em', color: '#d4f57a', marginTop: 24}}>ADITAZZZ</div>
        </div></Stage></AbsoluteFill>
      )}
      {pi >= 0 && sw < 1 && <AbsoluteFill style={{transform: `translateX(${-sw * VW}px)`}}><Card i={pi} t={t} p={p} /></AbsoluteFill>}
      {ci >= 0 && <AbsoluteFill style={{transform: `translateX(${(1 - sw) * VW}px)`}}><Card i={ci} t={t} p={p} /></AbsoluteFill>}
      {endCard && (
        <AbsoluteFill style={{background: '#0b0c0a', opacity: ease((t - END) / 0.3)}}><Stage><div>
          <div style={{fontFamily: 'Inter', fontWeight: 700, fontSize: 56, color: '#f4f1e8', opacity: 0.8}}>Your audio twin:</div>
          <div style={{position: 'relative', marginTop: 20, background: '#f4f1e8', width: 1100, height: 190, borderRadius: 12}}><div style={{position: 'absolute', left: 260, top: 30, fontFamily: 'Anton', fontSize: 120, color: '#ff5c82', border: '12px solid #ff5c82', borderRadius: 20, padding: '0 40px', lineHeight: 1.05, transform: `rotate(-6deg) scale(${interpolate(t, [END + 0.3, END + 0.45], [1.6, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})})`, opacity: t > END + 0.3 ? 1 : 0}}>REDACTED</div></div>
        </div></Stage></AbsoluteFill>
      )}
      {ci >= 0 && !endCard && (
        <div style={{position: 'absolute', top: v ? 150 : 44, left: v ? 64 : 140, right: v ? 64 : 140, display: 'flex', gap: v ? 8 : 10}}>
          {secCards.map(({j}) => {
            const st = LINES[j].t;
            const nx = LINES.slice(j + 1).find((x) => x.k !== 'x')?.t ?? st + 3;
            const f = Math.max(0, Math.min(1, (t - st) / (nx - st)));
            return <div key={j} style={{flex: 1, height: 8, borderRadius: 4, position: 'relative', overflow: 'hidden'}}><div style={{position: 'absolute', inset: 0, background: s.fg, opacity: 0.25}} /><div style={{position: 'absolute', top: 0, bottom: 0, left: 0, width: `${f * 100}%`, background: s.fg}} /></div>;
          })}
        </div>
      )}
      <Audio src={staticFile('audio3.wav')} />
    </AbsoluteFill>
  );
};

export const AudioTwinCardsV: React.FC = () => (
  <VCtx.Provider value={true}><AudioTwinCards /></VCtx.Provider>
);
