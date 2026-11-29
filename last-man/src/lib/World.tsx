import React from 'react';
import { interpolate, Easing } from 'remotion';
import { rnd } from './Person';

export const W = 1920;
export const H = 1080;
export const FONT = 'Montserrat, Arial, sans-serif';

export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const ease = (f: number, a: number, b: number, from = 0, to = 1) =>
  interpolate(f, [a, b], [from, to], { ...clamp, easing: Easing.bezier(0.33, 0, 0.2, 1) });
export const pop = (f: number, start: number, dur = 10) => {
  const k = interpolate(f, [start, start + dur], [0, 1], clamp);
  return k === 0 ? 0 : 1 + Math.sin(k * Math.PI) * 0.18 * (1 - k) + (k - 1) * 0;
};

// ---------- palettes
export const P = {
  nightSky: ['#232046', '#4a3a6b', '#7a4f73'],
  dusk: ['#3a2f5c', '#9a5a6e', '#e59a6a'],
  day: ['#7fb6c9', '#b7d7d6', '#f1dcc0'],
  wallTeal: '#3f6f6c',
  wallWarm: '#b98a62',
  wallPurple: '#5a4a7a',
  floor: '#6b4a3a',
};

export const Sky: React.FC<{ colors: string[]; id: string; stars?: boolean; frame?: number }> = ({ colors, id, stars, frame = 0 }) => (
  <g>
    <defs>
      <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
        {colors.map((c, i) => (
          <stop key={i} offset={i / (colors.length - 1)} stopColor={c} />
        ))}
      </linearGradient>
    </defs>
    <rect width={W} height={H} fill={`url(#${id})`} />
    {stars &&
      Array.from({ length: 70 }).map((_, i) => (
        <circle
          key={i}
          cx={rnd(i) * W}
          cy={rnd(i + 99) * H * 0.55}
          r={1 + rnd(i + 5) * 2}
          fill="#fff"
          opacity={0.3 + 0.5 * Math.abs(Math.sin(frame / 20 + i))}
        />
      ))}
  </g>
);

export const Moon: React.FC<{ x: number; y: number; r?: number }> = ({ x, y, r = 46 }) => (
  <g>
    <circle cx={x} cy={y} r={r * 2.4} fill="#fff6d8" opacity={0.08} />
    <circle cx={x} cy={y} r={r * 1.5} fill="#fff6d8" opacity={0.12} />
    <circle cx={x} cy={y} r={r} fill="#fff3cf" />
  </g>
);

export const Sun: React.FC<{ x: number; y: number; r?: number }> = ({ x, y, r = 90 }) => (
  <g>
    <circle cx={x} cy={y} r={r * 2} fill="#ffd39a" opacity={0.15} />
    <circle cx={x} cy={y} r={r} fill="#ffcf86" />
  </g>
);

export const Buildings: React.FC<{ y: number; color: string; seed?: number; lit?: number; h?: number; windowColor?: string }> = ({
  y,
  color,
  seed = 1,
  lit = 0.4,
  h = 1,
  windowColor = '#ffd27a',
}) => {
  const els: React.ReactNode[] = [];
  let x = -40;
  let i = 0;
  while (x < W + 40) {
    const bw = 120 + rnd(seed * 31 + i) * 170;
    const bh = (180 + rnd(seed * 17 + i) * 330) * h;
    els.push(<rect key={`b${i}`} x={x} y={y - bh} width={bw} height={bh + 400} fill={color} />);
    const cols = Math.floor(bw / 44);
    const rows = Math.floor(bh / 60);
    for (let r = 0; r < rows; r++)
      for (let c = 0; c < cols; c++) {
        const on = rnd(seed * 7 + i * 100 + r * 13 + c) < lit;
        els.push(
          <rect key={`w${i}-${r}-${c}`} x={x + 16 + c * 44} y={y - bh + 22 + r * 60} width={20} height={30} fill={on ? windowColor : '#000'} opacity={on ? 0.85 : 0.18} />
        );
      }
    x += bw + 6;
    i++;
  }
  return <g>{els}</g>;
};

export const Ground: React.FC<{ y: number; color: string; line?: string }> = ({ y, color, line }) => (
  <g>
    <rect x={-100} y={y} width={W + 200} height={H - y + 200} fill={color} />
    {line && <rect x={-100} y={y} width={W + 200} height={8} fill={line} />}
  </g>
);

export const StreetLamp: React.FC<{ x: number; y: number; on?: boolean }> = ({ x, y, on = true }) => (
  <g>
    {on && <ellipse cx={x + 40} cy={y} rx={160} ry={30} fill="#ffe3a0" opacity={0.18} />}
    {on && <path d={`M ${x + 40} ${y - 300} L ${x - 60} ${y} L ${x + 140} ${y} Z`} fill="#ffe3a0" opacity={0.1} />}
    <rect x={x - 5} y={y - 310} width={10} height={310} fill="#1d1a2a" />
    <path d={`M ${x} ${y - 310} q 20 -20 40 -6`} stroke="#1d1a2a" strokeWidth={10} fill="none" />
    <rect x={x + 26} y={y - 312} width={30} height={12} rx={4} fill={on ? '#ffe9b0' : '#333'} />
  </g>
);

// ---------- interior
export const Room: React.FC<{ wall: string; floor?: string; trim?: string }> = ({ wall, floor = P.floor, trim = '#00000033' }) => (
  <g>
    <rect width={W} height={H} fill={wall} />
    <rect y={0} width={W} height={H} fill="url(#roomShade)" />
    <defs>
      <radialGradient id="roomShade" cx="0.5" cy="0.35" r="0.8">
        <stop offset="0" stopColor="#fff" stopOpacity={0.12} />
        <stop offset="1" stopColor="#000" stopOpacity={0.25} />
      </radialGradient>
    </defs>
    <rect y={820} width={W} height={20} fill={trim} />
    <rect y={840} width={W} height={260} fill={floor} />
  </g>
);

export const Window: React.FC<{ x: number; y: number; w?: number; h?: number; sky?: string; frameColor?: string; moon?: boolean; blinds?: boolean }> = ({
  x,
  y,
  w = 260,
  h = 300,
  sky = '#2a2a55',
  frameColor = '#e9dcc7',
  moon,
  blinds,
}) => (
  <g>
    <rect x={x - 12} y={y - 12} width={w + 24} height={h + 24} fill={frameColor} />
    <rect x={x} y={y} width={w} height={h} fill={sky} />
    {moon && <circle cx={x + w * 0.7} cy={y + h * 0.3} r={26} fill="#fff3cf" />}
    {blinds
      ? Array.from({ length: Math.floor(h / 22) }).map((_, i) => <rect key={i} x={x} y={y + i * 22} width={w} height={14} fill="#e8dcc4" opacity={0.95} />)
      : null}
    <rect x={x + w / 2 - 5} y={y} width={10} height={h} fill={frameColor} />
    <rect x={x} y={y + h / 2 - 5} width={w} height={10} fill={frameColor} />
  </g>
);

export const Bed: React.FC<{ x: number; y: number; color?: string }> = ({ x, y, color = '#3a7f8c' }) => (
  <g>
    <rect x={x} y={y - 120} width={30} height={130} rx={6} fill="#5b3a2a" />
    <rect x={x + 30} y={y - 60} width={420} height={50} rx={10} fill="#e9e2d4" />
    <rect x={x + 110} y={y - 70} width={340} height={46} rx={14} fill={color} />
    <rect x={x + 40} y={y - 82} width={70} height={30} rx={12} fill="#fff" />
    <rect x={x + 30} y={y - 12} width={430} height={22} fill="#5b3a2a" />
    <rect x={x + 450} y={y - 80} width={20} height={90} rx={6} fill="#5b3a2a" />
  </g>
);

export const Lamp: React.FC<{ x: number; y: number; on?: boolean }> = ({ x, y, on = true }) => (
  <g>
    {on && <path d={`M ${x} ${y} L ${x - 260} ${y + 520} L ${x + 260} ${y + 520} Z`} fill="#fff1c2" opacity={0.12} />}
    <line x1={x} y1={0} x2={x} y2={y - 30} stroke="#1d1a2a" strokeWidth={4} />
    <path d={`M ${x - 40} ${y} L ${x - 20} ${y - 34} L ${x + 20} ${y - 34} L ${x + 40} ${y} Z`} fill="#2b2838" />
    <ellipse cx={x} cy={y} rx={22} ry={6} fill={on ? '#fff3c6' : '#555'} />
  </g>
);

export const TV: React.FC<{ x: number; y: number; w?: number; h?: number; children?: React.ReactNode; glow?: boolean }> = ({ x, y, w = 420, h = 260, children, glow = true }) => (
  <g>
    {glow && <rect x={x - 40} y={y - 40} width={w + 80} height={h + 80} rx={40} fill="#9fd8ff" opacity={0.08} />}
    <rect x={x - 14} y={y - 14} width={w + 28} height={h + 28} rx={12} fill="#1b1a24" />
    <svg x={x} y={y} width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <rect width={w} height={h} fill="#20314a" />
      {children}
    </svg>
    <rect x={x + w / 2 - 50} y={y + h + 14} width={100} height={14} fill="#1b1a24" />
  </g>
);

export const Door: React.FC<{ x: number; y: number; color?: string; open?: number }> = ({ x, y, color = '#5a3b2c', open = 0 }) => (
  <g>
    <rect x={x - 10} y={y - 330} width={180} height={340} fill="#2a1d18" />
    <rect x={x} y={y - 320} width={160 * (1 - open * 0.8)} height={320} fill={color} />
    <circle cx={x + 135 * (1 - open * 0.8)} cy={y - 160} r={8} fill="#e2b453" />
  </g>
);

export const Table: React.FC<{ x: number; y: number; w?: number; color?: string }> = ({ x, y, w = 300, color = '#7a5236' }) => (
  <g>
    <rect x={x} y={y - 120} width={w} height={20} rx={4} fill={color} />
    <rect x={x + 16} y={y - 100} width={14} height={100} fill={color} />
    <rect x={x + w - 30} y={y - 100} width={14} height={100} fill={color} />
  </g>
);

export const Plant: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[-40, -15, 10, 35].map((a, i) => (
      <ellipse key={i} cx={Math.sin((a * Math.PI) / 180) * 50} cy={-110 - Math.cos((a * Math.PI) / 180) * 30} rx={20} ry={60} fill={i % 2 ? '#3f8a5a' : '#4fa36b'} transform={`rotate(${a} ${Math.sin((a * Math.PI) / 180) * 50} ${-110})`} />
    ))}
    <path d="M -36 -60 L 36 -60 L 28 0 L -28 0 Z" fill="#c4643f" />
  </g>
);

export const Palm: React.FC<{ x: number; y: number; s?: number; color?: string; frame?: number }> = ({ x, y, s = 1, color = '#2b2440', frame = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -8 0 Q 10 -200 30 -420 L 46 -420 Q 26 -200 12 0 Z" fill={color} />
    {[0, 50, 110, 170, 230, 300].map((a, i) => (
      <ellipse
        key={i}
        cx={38}
        cy={-420}
        rx={120}
        ry={22}
        fill={color}
        transform={`rotate(${a + Math.sin(frame / 30 + i) * 4} 38 -420) translate(100 0)`}
      />
    ))}
  </g>
);

// ---------- UI
export const Badge: React.FC<{ x: number; y: number; title: string; value?: string; frame: number; start?: number; color?: string; scale?: number; anchor?: 'middle' | 'start' }> = ({
  x,
  y,
  title,
  value,
  frame,
  start = 0,
  color = '#e8673a',
  scale = 1,
}) => {
  const k = ease(frame, start, start + 12);
  if (k <= 0) return null;
  const w = Math.max(title.length * 15 + 60, (value?.length ?? 0) * 34 + 60);
  const h = value ? 120 : 64;
  return (
    <g transform={`translate(${x} ${y}) scale(${scale * (0.6 + 0.4 * k)})`} opacity={k}>
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={14} fill="#1c1a28" opacity={0.92} />
      <rect x={-w / 2} y={-h / 2} width={w} height={8} rx={4} fill={color} />
      <text x={0} y={value ? -12 : 10} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={24} fill={value ? '#cfc8e0' : '#fff'} letterSpacing={2}>
        {title}
      </text>
      {value && (
        <text x={0} y={40} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={52} fill={color}>
          {value}
        </text>
      )}
    </g>
  );
};

export const BigText: React.FC<{ x: number; y: number; text: string; frame: number; start?: number; size?: number; color?: string; stroke?: boolean }> = ({
  x,
  y,
  text,
  frame,
  start = 0,
  size = 110,
  color = '#fff',
  stroke = true,
}) => {
  const k = ease(frame, start, start + 10);
  if (k <= 0) return null;
  return (
    <g transform={`translate(${x} ${y}) scale(${0.7 + 0.3 * k})`} opacity={k}>
      <text
        x={0}
        y={0}
        textAnchor="middle"
        fontFamily={FONT}
        fontWeight={900}
        fontSize={size}
        fill={color}
        stroke={stroke ? '#1c1a28' : 'none'}
        strokeWidth={stroke ? size * 0.12 : 0}
        paintOrder="stroke"
        letterSpacing={2}
      >
        {text}
      </text>
    </g>
  );
};

export const fmt = (n: number) => Math.round(n).toLocaleString('en-US');

export const Counter: React.FC<{ x: number; y: number; title: string; from: number; to: number; frame: number; start: number; dur: number; color?: string; suffix?: string; prefix?: string; scale?: number }> = ({
  x,
  y,
  title,
  from,
  to,
  frame,
  start,
  dur,
  color,
  suffix = '',
  prefix = '',
  scale,
}) => {
  const v = interpolate(frame, [start, start + dur], [from, to], { ...clamp, easing: Easing.out(Easing.cubic) });
  return <Badge x={x} y={y} title={title} value={`${prefix}${fmt(v)}${suffix}`} frame={frame} start={Math.max(0, start - 12)} color={color} scale={scale} />;
};

export const Vignette: React.FC = () => (
  <g pointerEvents="none">
    <defs>
      <radialGradient id="vig" cx="0.5" cy="0.5" r="0.75">
        <stop offset="0.55" stopColor="#000" stopOpacity={0} />
        <stop offset="1" stopColor="#000" stopOpacity={0.55} />
      </radialGradient>
    </defs>
    <rect width={W} height={H} fill="url(#vig)" />
  </g>
);

// ---------- Globe
const CONTINENTS = [
  'M 120 180 C 160 120 260 110 300 150 C 340 190 300 240 260 260 C 230 300 250 340 220 380 C 190 360 170 300 150 270 C 110 250 90 220 120 180 Z',
  'M 260 400 C 300 390 330 430 320 480 C 310 540 280 600 260 640 C 240 600 230 540 240 490 C 230 450 235 410 260 400 Z',
  'M 470 160 C 520 130 600 140 640 170 C 700 160 780 180 800 230 C 790 280 720 300 680 290 C 650 330 600 320 570 300 C 530 290 500 250 480 230 C 460 210 450 180 470 160 Z',
  'M 500 330 C 550 310 600 340 610 390 C 620 450 590 520 560 560 C 530 520 520 470 500 440 C 480 400 480 350 500 330 Z',
  'M 720 470 C 760 450 820 460 830 500 C 820 540 770 550 740 530 C 715 515 705 490 720 470 Z',
];
export const Globe: React.FC<{ x: number; y: number; r: number; frame: number; lights?: number; id?: string }> = ({ x, y, r, frame, lights = 0, id = 'g' }) => {
  const shift = (frame * 1.2) % 900;
  return (
    <g>
      <circle cx={x} cy={y} r={r * 1.18} fill="#7fc8ff" opacity={0.08} />
      <circle cx={x} cy={y} r={r * 1.07} fill="#7fc8ff" opacity={0.12} />
      <defs>
        <clipPath id={`gc-${id}`}>
          <circle cx={x} cy={y} r={r} />
        </clipPath>
        <radialGradient id={`gs-${id}`} cx="0.35" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#fff" stopOpacity={0.25} />
          <stop offset="0.6" stopColor="#000" stopOpacity={0} />
          <stop offset="1" stopColor="#000" stopOpacity={0.45} />
        </radialGradient>
      </defs>
      <circle cx={x} cy={y} r={r} fill="#2f6aa3" />
      <g clipPath={`url(#gc-${id})`}>
        <g transform={`translate(${x - r} ${y - r}) scale(${(2 * r) / 760})`}>
          {[-900, 0].map((off) => (
            <g key={off} transform={`translate(${off + shift} 0)`}>
              {CONTINENTS.map((d, i) => (
                <path key={i} d={d} fill="#5fae6e" />
              ))}
              {lights > 0 &&
                Array.from({ length: 60 }).map((_, i) => (
                  <circle key={i} cx={120 + rnd(i) * 700} cy={150 + rnd(i + 50) * 450} r={4} fill="#ffe08a" opacity={lights * (rnd(i + 9) > 0.4 ? 1 : 0)} />
                ))}
            </g>
          ))}
        </g>
      </g>
      <circle cx={x} cy={y} r={r} fill={`url(#gs-${id})`} />
    </g>
  );
};

export const Spot: React.FC<{ x: number; y: number; w?: number; opacity?: number }> = ({ x, y, w = 260, opacity = 0.25 }) => (
  <g>
    <path d={`M ${x - 30} 0 L ${x + 30} 0 L ${x + w} ${y} L ${x - w} ${y} Z`} fill="#fff6d0" opacity={opacity} />
    <ellipse cx={x} cy={y} rx={w} ry={40} fill="#fff6d0" opacity={opacity * 1.2} />
  </g>
);

export const Car: React.FC<{ x: number; y: number; color?: string; s?: number; truck?: boolean; dir?: 1 | -1 }> = ({ x, y, color = '#d9a441', s = 1, truck, dir = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s * dir} ${s})`}>
    {truck ? (
      <g>
        <rect x={-200} y={-170} width={260} height={140} rx={6} fill="#e9e2d4" />
        <path d="M 70 -120 L 130 -120 L 160 -80 L 160 -30 L 70 -30 Z" fill={color} />
        <path d="M 90 -112 L 126 -112 L 148 -82 L 90 -82 Z" fill="#9fd0e6" />
      </g>
    ) : (
      <g>
        <path d="M -110 -40 L -90 -80 Q -60 -110 0 -110 Q 50 -110 80 -80 L 120 -60 L 120 -30 L -110 -30 Z" fill={color} />
        <path d="M -70 -78 Q -50 -100 -10 -100 L -10 -78 Z M 5 -100 Q 45 -100 66 -78 L 5 -78 Z" fill="#9fd0e6" />
      </g>
    )}
    <circle cx={truck ? -140 : -60} cy={-28} r={24} fill="#1b1a24" />
    <circle cx={truck ? 110 : 70} cy={-28} r={24} fill="#1b1a24" />
    <circle cx={truck ? -140 : -60} cy={-28} r={9} fill="#888" />
    <circle cx={truck ? 110 : 70} cy={-28} r={9} fill="#888" />
  </g>
);

export const Plane: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M -220 0 Q -200 -30 -120 -30 L 180 -30 Q 240 -28 250 0 Q 240 26 180 28 L -120 28 Q -200 28 -220 0 Z" fill="#f2efe8" />
    <path d="M -10 -10 L -90 -140 L -50 -140 L 70 -10 Z" fill="#d7d2c8" />
    <path d="M -10 12 L -80 120 L -40 120 L 70 12 Z" fill="#d7d2c8" />
    <path d="M -200 -10 L -230 -90 L -190 -90 L -150 -20 Z" fill="#e8673a" />
    {[-100, -60, -20, 20, 60, 100, 140].map((wx) => (
      <circle key={wx} cx={wx} cy={-6} r={8} fill="#7fb2cc" />
    ))}
    <path d="M 200 -22 Q 236 -16 242 0 L 200 0 Z" fill="#20314a" />
  </g>
);
