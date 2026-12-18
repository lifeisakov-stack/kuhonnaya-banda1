import React from 'react';
import { FONT, ease, W, H } from './World';
import { rnd, Woman, PersonProps } from './Person';

const K = 1.2;
// world position of a person's front hand for a few arm poses
export const hand = (x: number, y: number, s: number, facing: 1 | -1 = 1, arms: 'hold' | 'up' | 'point' | 'forward' = 'hold') => {
  const m = s * K;
  switch (arms) {
    case 'up':
      return [x + facing * 52 * m, y - 210 * m];
    case 'point':
      return [x + facing * 100 * m, y - 146 * m];
    case 'forward':
      return [x + facing * 96 * m, y - 144 * m];
    default:
      return [x + facing * 68 * m, y - 112 * m];
  }
};

// Linda: recurring neighbour
export const Linda: React.FC<Omit<PersonProps, 'hair' | 'shirt'> & { hat?: boolean }> = ({ hat, ...p }) => (
  <Woman seed={77} shirt="#4f9a5f" hair="curly" dress={false} pants="#6b5a3a" helmet={hat ? '#f0b63a' : undefined} {...p} />
);

// ---------- icons
export const WifiOff: React.FC<{ x: number; y: number; s?: number; color?: string; cross?: boolean }> = ({ x, y, s = 1, color = '#fff', cross = true }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[60, 40, 20].map((r, i) => (
      <path key={i} d={`M ${-r} ${-r * 0.2} A ${r} ${r} 0 0 1 ${r} ${-r * 0.2}`} transform={`translate(0 ${r * 0.55})`} stroke={color} strokeWidth={10} fill="none" strokeLinecap="round" opacity={0.85} />
    ))}
    <circle cx={0} cy={34} r={8} fill={color} />
    {cross && <line x1={-60} y1={-40} x2={60} y2={50} stroke="#ff4d4d" strokeWidth={12} strokeLinecap="round" />}
  </g>
);

export const Bars: React.FC<{ x: number; y: number; s?: number; on?: number }> = ({ x, y, s = 1, on = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[0, 1, 2, 3].map((i) => (
      <rect key={i} x={i * 16} y={-12 - i * 10} width={10} height={12 + i * 10} rx={2} fill={i < on ? '#fff' : '#ffffff40'} />
    ))}
  </g>
);

// big phone held up to camera
export const BigPhone: React.FC<{ x: number; y: number; s?: number; children?: React.ReactNode; buzz?: number }> = ({ x, y, s = 1, children, buzz = 0 }) => (
  <g transform={`translate(${x + buzz} ${y}) scale(${s})`}>
    <rect x={-170} y={-320} width={340} height={640} rx={44} fill="#16151f" />
    <rect x={-150} y={-296} width={300} height={592} rx={30} fill="#26344d" />
    <rect x={-40} y={-288} width={80} height={16} rx={8} fill="#16151f" />
    <svg x={-150} y={-296} width={300} height={592} viewBox="0 0 300 592">
      {children}
    </svg>
  </g>
);

export const NoSignalScreen: React.FC<{ f: number }> = ({ f }) => (
  <g>
    <text x={150} y={60} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={26} fill="#fff">7:00</text>
    <WifiOff x={150} y={250} s={1.2} />
    <text x={150} y={400} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#fff">NO SIGNAL</text>
    <text x={150} y={440} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={20} fill="#cfd8ea" opacity={0.6 + 0.4 * Math.sin(f / 6)}>
      searching...
    </text>
  </g>
);

export const Router: React.FC<{ x: number; y: number; s?: number; f: number; rot?: number }> = ({ x, y, s = 1, f, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <line x1={-50} y1={-40} x2={-70} y2={-120} stroke="#2b2838" strokeWidth={8} strokeLinecap="round" />
    <line x1={50} y1={-40} x2={70} y2={-120} stroke="#2b2838" strokeWidth={8} strokeLinecap="round" />
    <rect x={-90} y={-44} width={180} height={50} rx={12} fill="#e9e5dc" />
    {[0, 1, 2, 3].map((i) => (
      <circle key={i} cx={-50 + i * 30} cy={-18} r={6} fill={Math.floor(f / 6 + i) % 2 ? '#ff4d4d' : '#5a2020'} />
    ))}
  </g>
);

export const Radio: React.FC<{ x: number; y: number; s?: number; f: number; waves?: boolean }> = ({ x, y, s = 1, f, waves = true }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <line x1={60} y1={-130} x2={130} y2={-260} stroke="#2b2838" strokeWidth={6} />
    <rect x={-150} y={-140} width={300} height={150} rx={22} fill="#b5603a" />
    <circle cx={-70} cy={-65} r={48} fill="#3a2a22" />
    {Array.from({ length: 5 }).map((_, i) => (
      <line key={i} x1={-110} y1={-95 + i * 15} x2={-30} y2={-95 + i * 15} stroke="#6a4a3a" strokeWidth={4} />
    ))}
    <rect x={10} y={-110} width={110} height={40} rx={6} fill="#f2e3b3" />
    <line x1={30 + ((f * 2) % 70)} y1={-108} x2={30 + ((f * 2) % 70)} y2={-72} stroke="#e8673a" strokeWidth={4} />
    <circle cx={40} cy={-35} r={14} fill="#3a2a22" />
    <circle cx={90} cy={-35} r={14} fill="#3a2a22" />
    {waves &&
      [0, 1, 2].map((i) => {
        const k = ((f / 30 + i / 3) % 1);
        return <path key={i} d={`M ${-160 - k * 80} ${-120} q ${-30 - k * 20} 55 0 110`} stroke="#ffe08a" strokeWidth={6} fill="none" opacity={1 - k} />;
      })}
  </g>
);

export const ATM: React.FC<{ x: number; y: number; s?: number; empty?: boolean; f?: number }> = ({ x, y, s = 1, empty }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-110} y={-380} width={220} height={380} rx={14} fill="#5c6b7c" />
    <rect x={-80} y={-340} width={160} height={110} rx={8} fill={empty ? '#1d2b3a' : '#7fd3ff'} />
    <text x={0} y={-276} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={26} fill="#ff6b5a">{empty ? 'NO CASH' : 'ATM'}</text>
    {Array.from({ length: 9 }).map((_, i) => (
      <rect key={i} x={-60 + (i % 3) * 42} y={-200 + Math.floor(i / 3) * 30} width={32} height={22} rx={4} fill="#d9dde2" />
    ))}
    <rect x={-70} y={-90} width={140} height={14} rx={7} fill="#1b1a24" />
  </g>
);

// grocery shelf; fill 0..1 removes items progressively
export const Shelf: React.FC<{ x: number; y: number; w?: number; fill?: number; seed?: number }> = ({ x, y, w = 600, fill = 1, seed = 1 }) => {
  const cols = ['#e8673a', '#f0b63a', '#4fa3a5', '#c95f7d', '#5fb36b', '#7c6fd6', '#f2efe8'];
  const items: React.ReactNode[] = [];
  for (let r = 0; r < 4; r++) {
    const n = Math.floor(w / 46);
    for (let i = 0; i < n; i++) {
      const id = r * 100 + i + seed * 1000;
      if (rnd(id) > fill) continue;
      const h = 40 + rnd(id + 3) * 30;
      items.push(<rect key={id} x={x + 10 + i * 46} y={y - 30 - r * 130 - h} width={36} height={h} rx={5} fill={cols[Math.floor(rnd(id + 7) * cols.length)]} />);
    }
  }
  return (
    <g>
      <rect x={x - 14} y={y - 560} width={w + 28} height={570} fill="#8b6a55" />
      <rect x={x} y={y - 545} width={w} height={540} fill="#3a2f45" />
      {[0, 1, 2, 3].map((r) => (
        <rect key={r} x={x - 10} y={y - 30 - r * 130} width={w + 20} height={14} fill="#c4a48a" />
      ))}
      {items}
    </g>
  );
};

export const Bread: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <ellipse cx={0} cy={0} rx={60} ry={30} fill="#d99a52" />
    {[-25, 0, 25].map((d) => (
      <line key={d} x1={d - 8} y1={-18} x2={d + 8} y2={-4} stroke="#a8692e" strokeWidth={5} strokeLinecap="round" />
    ))}
  </g>
);

export const Jar: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-26} y={-60} width={52} height={14} rx={4} fill="#e8673a" />
    <rect x={-30} y={-48} width={60} height={60} rx={12} fill="#c9853f" />
    <rect x={-22} y={-34} width={44} height={22} rx={4} fill="#f2e3b3" />
  </g>
);

export const PaperMap: React.FC<{ x: number; y: number; s?: number; open?: number; rot?: number }> = ({ x, y, s = 1, open = 1, rot = 0 }) => {
  const w = 60 + 200 * open;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <rect x={-w / 2} y={-80} width={w} height={150} fill="#f2e7c9" />
      {open > 0.3 && (
        <g opacity={open}>
          <path d={`M ${-w / 2 + 10} 0 Q 0 -60 ${w / 2 - 10} 20`} stroke="#e8673a" strokeWidth={5} fill="none" />
          <path d={`M ${-w / 2 + 20} 40 L ${w / 2 - 20} -50`} stroke="#4fa3a5" strokeWidth={5} fill="none" />
          <circle cx={w * 0.15} cy={-10} r={9} fill="#d9452b" />
          {[-1, 0, 1].map((i) => (
            <line key={i} x1={(i * w) / 3} y1={-80} x2={(i * w) / 3} y2={70} stroke="#00000022" strokeWidth={2} />
          ))}
        </g>
      )}
    </g>
  );
};

export const Newspaper: React.FC<{ x: number; y: number; s?: number; rot?: number; head?: string }> = ({ x, y, s = 1, rot = 0, head = 'STILL OFFLINE' }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-150} y={-190} width={300} height={380} fill="#efe9dc" />
    <text x={0} y={-140} textAnchor="middle" fontFamily="Georgia, serif" fontWeight={900} fontSize={34} fill="#222">THE DAILY</text>
    <line x1={-130} y1={-125} x2={130} y2={-125} stroke="#222" strokeWidth={3} />
    <text x={0} y={-82} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={30} fill="#d9452b">{head}</text>
    <rect x={-130} y={-60} width={120} height={90} fill="#bdb6a8" />
    {Array.from({ length: 9 }).map((_, i) => (
      <rect key={i} x={i < 4 ? 0 : -130} y={-60 + (i < 4 ? i * 22 : 100 + (i - 4) * 18)} width={i < 4 ? 130 : 260} height={8} fill="#9a9488" />
    ))}
  </g>
);

export const Envelope: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-60} y={-40} width={120} height={80} rx={6} fill="#f2efe8" />
    <path d="M -60 -38 L 0 8 L 60 -38" stroke="#c9c2b4" strokeWidth={4} fill="none" />
    <rect x={30} y={-32} width={20} height={24} fill="#e8673a" />
  </g>
);

export const Bike: React.FC<{ x: number; y: number; s?: number; f?: number; color?: string }> = ({ x, y, s = 1, f = 0, color = '#e8673a' }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[-70, 70].map((cx) => (
      <g key={cx}>
        <circle cx={cx} cy={-45} r={45} fill="none" stroke="#1b1a24" strokeWidth={8} />
        <line x1={cx} y1={-45} x2={cx + Math.cos(f / 4) * 40} y2={-45 + Math.sin(f / 4) * 40} stroke="#1b1a24" strokeWidth={3} />
      </g>
    ))}
    <path d="M -70 -45 L -10 -45 L 30 -110 L -30 -110 Z M -10 -45 L -30 -110 M 30 -110 L 70 -45" stroke={color} strokeWidth={9} fill="none" strokeLinejoin="round" />
    <line x1={-30} y1={-110} x2={-40} y2={-130} stroke="#1b1a24" strokeWidth={8} />
    <rect x={-58} y={-138} width={36} height={10} rx={5} fill="#1b1a24" />
    <line x1={30} y1={-110} x2={40} y2={-140} stroke="#1b1a24" strokeWidth={8} />
  </g>
);

export const Notif: React.FC<{ x: number; y: number; s?: number; app?: number; rot?: number }> = ({ x, y, s = 1, app = 0, rot = 0 }) => {
  const cols = ['#e8673a', '#4fa3a5', '#7c6fd6', '#5fb36b', '#c95f7d', '#f0b63a'];
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <rect x={-130} y={-34} width={260} height={68} rx={16} fill="#f4f1ea" />
      <rect x={-118} y={-22} width={44} height={44} rx={10} fill={cols[app % cols.length]} />
      <rect x={-62} y={-18} width={150} height={12} rx={6} fill="#5a5668" />
      <rect x={-62} y={4} width={100} height={10} rx={5} fill="#a8a3b5" />
    </g>
  );
};

export const SpeechBubble: React.FC<{ x: number; y: number; w: number; h: number; tail?: number; children?: React.ReactNode; k?: number }> = ({ x, y, w, h, tail = -1, children, k = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`} opacity={k}>
    <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={30} fill="#f4f1ea" />
    <path d={`M ${tail * w * 0.25 - 20} ${h / 2 - 2} L ${tail * w * 0.35} ${h / 2 + 50} L ${tail * w * 0.25 + 30} ${h / 2 - 2} Z`} fill="#f4f1ea" />
    {children}
  </g>
);

export const Box: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-60} y={-60} width={120} height={70} fill="#c9935a" />
    <path d="M -60 -60 L -40 -80 L 40 -80 L 60 -60" fill="#b07c48" />
    <rect x={-40} y={-100} width={20} height={40} fill="#4fa36b" />
    <rect x={5} y={-90} width={30} height={30} fill="#f2efe8" />
  </g>
);

export const Pole: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g>
    <rect x={x - 9} y={y - 460} width={18} height={460} fill="#5b3a2a" />
    <rect x={x - 60} y={y - 430} width={120} height={14} fill="#5b3a2a" />
    {[-50, 0, 50].map((d) => (
      <circle key={d} cx={x + d} cy={y - 436} r={7} fill="#d9dde2" />
    ))}
  </g>
);

export const Steam: React.FC<{ x: number; y: number; f: number }> = ({ x, y, f }) => (
  <g>
    {[0, 1, 2].map((i) => {
      const k = ((f / 40 + i / 3) % 1);
      return <circle key={i} cx={x + Math.sin(k * 6 + i) * 10} cy={y - k * 80} r={10 + k * 10} fill="#fff" opacity={0.25 * (1 - k)} />;
    })}
  </g>
);

export const Zzz: React.FC<{ x: number; y: number; f: number }> = ({ x, y, f }) => (
  <g>
    {[0, 1, 2].map((i) => {
      const k = ((f + i * 20) % 60) / 60;
      return (
        <text key={i} x={x + k * 60} y={y - k * 90} fontFamily={FONT} fontWeight={900} fontSize={30 + i * 8} fill="#fff" opacity={1 - k}>
          z
        </text>
      );
    })}
  </g>
);

export const Question: React.FC<{ x: number; y: number; f: number; start?: number; s?: number; color?: string }> = ({ x, y, f, start = 0, s = 1, color = '#f0b63a' }) => {
  const k = ease(f, start, start + 10);
  if (k <= 0) return null;
  return (
    <text x={x} y={y + Math.sin(f / 8) * 6} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={90 * s * k} fill={color} stroke="#1c1a28" strokeWidth={8 * s} paintOrder="stroke">
      ?
    </text>
  );
};

export const Fade: React.FC<{ k: number; color?: string }> = ({ k, color = '#000' }) => <rect x={-200} y={-200} width={W + 400} height={H + 400} fill={color} opacity={k} />;
