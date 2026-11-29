import React from 'react';
import { interpolate } from 'remotion';
import { Hero, Person, Woman, rnd } from '../lib/Person';
import { Crowd } from '../lib/Crowd';
import {
  W, H, P, FONT, clamp, ease, Sky, Moon, Buildings, Ground, StreetLamp, Room, Window, Lamp, TV, Badge, BigText, Counter,
  Car, Spot, Table, Door, Plant, fmt,
} from '../lib/World';
import type { SceneProps } from './A';

const Worker: React.FC<{ x: number; y: number; s?: number; color?: string; op?: number; helmet?: string }> = ({ x, y, s = 1, color = '#d9d4c8', op = 1, helmet = '#f5b82e' }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={op}>
    <rect x={-22} y={-90} width={44} height={60} rx={12} fill={color} />
    <circle cx={0} cy={-115} r={26} fill="#15131c" />
    <path d="M -30 -118 Q 0 -160 30 -118 Z" fill={helmet} />
    <rect x={-16} y={-30} width={10} height={32} fill="#15131c" />
    <rect x={6} y={-30} width={10} height={32} fill="#15131c" />
  </g>
);

// ---------------------------------------------------------------- s14 workforce
export const Workforce: React.FC<SceneProps> = ({ f, d }) => {
  const cols = 10;
  const rows = 4;
  return (
    <g>
      <rect width={W} height={H} fill="#2f3550" />
      <rect x={260} y={230} width={1400} height={720} rx={30} fill="#262b42" />
      {Array.from({ length: cols * rows }).map((_, i) => {
        const c = i % cols;
        const r = Math.floor(i / cols);
        const male = rnd(i * 7) < 0.6;
        const k = male ? 1 - ease(f, d * 0.35 + rnd(i) * d * 0.3, d * 0.35 + rnd(i) * d * 0.3 + 8) : 1;
        return <Worker key={i} x={380 + c * 130} y={380 + r * 165} s={0.95} color={male ? '#7ea6d9' : '#e89a6a'} op={0.15 + 0.85 * k} helmet={male ? '#f5b82e' : '#f5b82e'} />;
      })}
      <Counter x={960} y={120} title="WORKFORCE GONE" from={0} to={60} suffix="%" frame={f} start={d * 0.35} dur={d * 0.35} color="#e2453a" />
    </g>
  );
};

// ---------------------------------------------------------------- s15 power grid
export const PowerGrid: React.FC<SceneProps> = ({ f, d }) => {
  const off = ease(f, d * 0.35, d * 0.75);
  const flash = (f % 50 < 3 && f > d * 0.5) ? 1 : 0;
  return (
    <g>
      <Sky colors={['#1a1a33', '#2a2a4a', '#3a3354']} id="pgSky" />
      {flash > 0 && <rect width={W} height={H} fill="#fff" opacity={0.25} />}
      {flash > 0 && <path d="M 1500 0 L 1440 200 L 1500 210 L 1420 420" stroke="#fff" strokeWidth={8} fill="none" />}
      <Buildings y={820} color="#262440" seed={12} lit={0.55 * (1 - off)} />
      <Ground y={820} color="#1f1d33" />
      {[260, 960, 1660].map((x, i) => (
        <g key={i} transform={`translate(${x} 900)`}>
          <rect x={-10} y={-520} width={20} height={520} fill="#4a3a30" />
          <rect x={-120} y={-480} width={240} height={14} fill="#4a3a30" />
          {[-100, 0, 100].map((dx) => (
            <rect key={dx} x={dx - 8} y={-500} width={16} height={24} rx={4} fill="#9fb3c8" />
          ))}
        </g>
      ))}
      {[-100, 0, 100].map((dx) => (
        <path key={dx} d={`M ${-100} ${410 - dx * 0.1} Q 610 ${470} ${260 + dx} 420 Q 610 480 ${960 + dx} 420 Q 1310 480 ${1660 + dx} 420 Q 1900 470 2100 420`} stroke="#15131c" strokeWidth={4} fill="none" />
      ))}
      <Badge x={960} y={110} title="POWER LINE WORKERS WHO ARE MEN" value="95%" frame={f} start={4} color="#f5b82e" />
      {off > 0.5 && <BigText x={960} y={620} text="GONE" frame={f} start={d * 0.55} size={130} color="#e2453a" />}
    </g>
  );
};

// ---------------------------------------------------------------- s16 9 of 10
export const NineOfTen: React.FC<SceneProps> = ({ f, d }) => {
  const labels = ['CONSTRUCTION', 'TRUCKING', 'MINING'];
  const li = Math.min(2, Math.floor((f / d) * 3));
  return (
    <g>
      <rect width={W} height={H} fill="#3d3550" />
      <BigText x={960} y={230} text="9 OF 10" frame={f} start={2} size={160} color="#f5b82e" />
      {Array.from({ length: 10 }).map((_, i) => {
        const k = i < 9 ? 1 - ease(f, d * 0.3 + i * 4, d * 0.3 + i * 4 + 8) : 1;
        return <Worker key={i} x={330 + i * 140} y={760} s={1.3} color={i < 9 ? '#7ea6d9' : '#e89a6a'} op={0.12 + 0.88 * k} />;
      })}
      <Badge x={960} y={900} title={labels[li]} frame={f} start={0} />
    </g>
  );
};

// ---------------------------------------------------------------- s17 blackout / empty shelves
export const EmptyShelves: React.FC<SceneProps> = ({ f, d }) => {
  const flick = (f % 37 < 3) ? 0.5 : 0;
  return (
    <g>
      <rect width={W} height={H} fill="#4a5a5a" />
      {[0, 1, 2].map((i) => (
        <g key={i} transform={`translate(${200 + i * 560} 0)`}>
          <rect x={0} y={240} width={460} height={600} fill="#c9c2b2" />
          {[0, 1, 2, 3].map((r) => (
            <g key={r}>
              <rect x={0} y={380 + r * 140} width={460} height={14} fill="#8a8272" />
              {rnd(i * 10 + r) > 0.7 && <rect x={40 + rnd(r + i) * 300} y={330 + r * 140} width={40} height={50} fill="#e8673a" />}
            </g>
          ))}
        </g>
      ))}
      <Ground y={840} color="#7a8080" />
      <Woman seed={14} x={900} y={950} frame={f} walk={1} arms="hold" eyes="wide" mouth="sad" />
      <g transform="translate(1010 950)">
        <rect x={0} y={-110} width={150} height={80} fill="none" stroke="#ccc" strokeWidth={6} />
        <circle cx={20} cy={-10} r={12} fill="#333" />
        <circle cx={130} cy={-10} r={12} fill="#333" />
      </g>
      <rect width={W} height={H} fill="#000" opacity={0.25 + flick} />
      <Counter x={960} y={110} title="DAYS WITHOUT POWER" from={1} to={4} frame={f} start={10} dur={d * 0.6} />
    </g>
  );
};

// ---------------------------------------------------------------- s18 training
export const Training: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#4f6b7a" floor="#6b5a4a" />
    <rect x={520} y={180} width={880} height={360} rx={10} fill="#2f4a3a" stroke="#7a5236" strokeWidth={16} />
    <text x={960} y={260} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={48} fill="#f2f2e8">GRID REPAIR 101</text>
    <path d="M 640 420 l 60 -60 l 40 40 l 60 -80 l 80 60 l 60 -40" stroke="#f2f2e8" strokeWidth={6} fill="none" />
    <circle cx={1200} cy={400} r={70} fill="none" stroke="#f2f2e8" strokeWidth={5} />
    <path d="M 1190 350 l -20 50 l 30 0 l -20 50" stroke="#f5b82e" strokeWidth={8} fill="none" />
    <Woman seed={21} x={420} y={900} frame={f} arms="point" facing={1} hair="bun" shirt="#e8673a" helmet="#f5b82e" />
    {Array.from({ length: 6 }).map((_, i) => (
      <g key={i}>
        <Woman seed={30 + i} x={700 + (i % 3) * 330 + (i > 2 ? 60 : 0)} y={i > 2 ? 1060 : 960} frame={f} scale={i > 2 ? 1.05 : 0.9} helmet="#f5b82e" arms={(f + i * 13) % 80 < 20 ? 'up' : 'down'} look={-1} />
        <rect x={620 + (i % 3) * 330 + (i > 2 ? 60 : 0)} y={i > 2 ? 980 : 880} width={160} height={20} fill="#7a5236" />
      </g>
    ))}
    <Counter x={1650} y={130} title="NEW WORKERS / WEEK" from={0} to={25000} frame={f} start={d * 0.3} dur={d * 0.5} color="#5fb36b" />
  </g>
);

// ---------------------------------------------------------------- s19 recovery
export const Recovery: React.FC<SceneProps> = ({ f, d }) => {
  const on = ease(f, 6, d * 0.4);
  return (
    <g>
      <Sky colors={P.dusk} id="recSky" />
      <Buildings y={760} color="#3b3157" seed={21} lit={0.6 * on} />
      <Ground y={760} color="#4a3f5e" />
      <rect y={820} width={W} height={160} fill="#3c3446" />
      <Car x={((f * 8) % 2600) - 400} y={920} truck color="#d9a441" />
      <Car x={((f * 11 + 1000) % 2600) - 400} y={960} color="#4fa3a5" />
      <Badge x={960} y={110} title="6 MONTHS LATER" frame={f} start={4} />
      <Counter x={1560} y={300} title="CRIME" from={0} to={-90} suffix="%" frame={f} start={d * 0.62} dur={d * 0.25} color="#5fb36b" />
    </g>
  );
};

// ---------------------------------------------------------------- s20 one problem
export const OneProblem: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <rect width={W} height={H} fill="#1d1a2a" />
    <Spot x={960} y={900} w={300} opacity={0.22} />
    <Hero x={960} y={900} frame={f} eyes="normal" mouth="flat" look={0} />
    <BigText x={960} y={220} text="ONE PROBLEM" frame={f} start={d * 0.4} size={110} color="#e8673a" />
  </g>
);

// ---------------------------------------------------------------- s21 population collapse
export const Extinction: React.FC<SceneProps> = ({ f, d }) => {
  const cols = 16;
  const rows = 6;
  const year = Math.round(interpolate(f, [d * 0.2, d * 0.8], [2026, 2126], clamp));
  const pop = interpolate(f, [d * 0.2, d * 0.8], [4000000000, 0], clamp);
  const gone = interpolate(f, [d * 0.2, d * 0.8], [0, 1], clamp);
  return (
    <g>
      <rect width={W} height={H} fill="#2a2240" />
      {Array.from({ length: cols * rows }).map((_, i) => {
        const vis = rnd(i * 3) > gone;
        return (
          <g key={i} opacity={vis ? 1 : 0.08}>
            <Person x={300 + (i % cols) * 88} y={420 + Math.floor(i / cols) * 105} frame={f} scale={0.3} shirt={WOMAN(i)} hair={['bun', 'pony', 'long', 'bob'][i % 4] as any} dress={i % 2 === 0} phase={i} bob={false} />
          </g>
        );
      })}
      <Badge x={660} y={130} title="YEAR" value={`${year}`} frame={f} start={4} />
      <Badge x={1260} y={130} title="HUMANS ON EARTH" value={fmt(pop)} frame={f} start={4} color="#e2453a" />
      <rect x={0} y={1000} width={W} height={80} fill="#1d1a2a" />
      <rect x={0} y={1000} width={W * gone} height={80} fill="#e2453a" opacity={0.6} />
      <text x={960} y={1052} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={30} fill="#fff">BABIES BORN THIS YEAR: 0</text>
    </g>
  );
};
const WOMAN = (i: number) => ['#e8a33d', '#4fa3a5', '#c95f7d', '#7c6fd6', '#e07a4f', '#5fb36b'][i % 6];

// ---------------------------------------------------------------- s22 unless they find the last man
export const FindHim: React.FC<SceneProps> = ({ f, d }) => {
  const sx = interpolate(f, [0, d * 0.6], [300, 960], clamp);
  return (
    <g>
      <rect width={W} height={H} fill="#141220" />
      <Crowd frame={f} count={16} x0={100} x1={1820} y={1060} rows={2} scale={0.7} seed={41} eyes="wide" mouth="o" look={0} />
      <Spot x={sx} y={880} w={240} opacity={0.3} />
      <Hero x={960} y={880} frame={f} eyes="wide" mouth="o" opacity={ease(f, d * 0.4, d * 0.6) * 0.9 + 0.1} />
    </g>
  );
};

// ---------------------------------------------------------------- s23 knock
export const Knock: React.FC<SceneProps> = ({ f, d }) => {
  const shake = f < d * 0.5 && f % 14 < 6 ? Math.sin(f * 3) * 5 : 0;
  const open = ease(f, d * 0.55, d * 0.7);
  return (
    <g>
      <Room wall="#6b5a7a" floor="#5a4033" />
      <Window x={250} y={260} w={240} h={300} sky="#f2b880" />
      <g transform={`translate(${shake} 0)`}>
        <Door x={1100} y={840} open={open} />
      </g>
      {open > 0.3 && (
        <g opacity={open}>
          <Woman seed={51} x={1180} y={860} frame={f} shirt="#1d1d24" hair="bun" mouth="flat" scale={0.95} />
          <rect x={1150} y={638} width={60} height={14} rx={6} fill="#000" />
        </g>
      )}
      {f < d * 0.5 && (
        <>
          <BigText x={1180 + shake} y={420} text="KNOCK" frame={f} start={4} size={80} color="#fff" />
          <BigText x={1180 - shake} y={520} text="KNOCK" frame={f} start={14} size={80} color="#fff" />
        </>
      )}
      <Hero x={700} y={900} frame={f} eyes="wide" mouth="o" look={1} />
      <Badge x={960} y={110} title="WEDNESDAY" value="6:00 AM" frame={f} start={4} />
    </g>
  );
};

// ---------------------------------------------------------------- lab background
export const LabBg: React.FC<{ f: number; children?: React.ReactNode; wall?: string }> = ({ f, children, wall = '#cfc4b0' }) => (
  <g>
    <Room wall={wall} floor="#8a7a66" trim="#00000022" />
    <g transform="translate(1520 260)">
      <circle r={80} fill="#e9e2d4" stroke="#6a7fa8" strokeWidth={8} />
      <path d="M -30 20 Q 0 -60 30 20 Z" fill="#6a7fa8" />
      <circle cx={0} cy={-16} r={14} fill="#6a7fa8" />
    </g>
    <Lamp x={700} y={200} />
    {children}
  </g>
);

// ---------------------------------------------------------------- s24 doctor
export const Doctor: React.FC<SceneProps> = ({ f, d }) => (
  <LabBg f={f}>
    <Table x={400} y={860} w={420} color="#a89a86" />
    <rect x={460} y={680} width={80} height={60} rx={6} fill="#4f7fc9" />
    <rect x={600} y={700} width={40} height={40} rx={20} fill="#e8673a" />
    <Woman seed={60} x={1000} y={900} frame={f} coat hair="bun" shirt="#4f7fc9" holding="clipboard" arms="hold" scale={1.15} mouth={f % 16 < 8 && f > d * 0.6 ? 'o' : 'smile'} />
    <g transform="translate(1000 1000)">
      <rect x={-260} y={-60} width={520} height={110} rx={14} fill="#1c1a28" opacity={0.92} />
      <rect x={-260} y={-60} width={520} height={8} rx={4} fill="#4fa3a5" />
      <text x={0} y={-6} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#fff" opacity={ease(f, 6, 16)}>DR. NADIA BROOKS</text>
      <text x={0} y={34} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={22} fill="#9fd3d4" opacity={ease(f, 10, 20)} letterSpacing={2}>DEPT. OF HUMAN SURVIVAL</text>
    </g>
    {f > d * 0.65 &&
      ['?', '?', '?'].map((q, i) => (
        <text key={i} x={1120 + i * 70} y={560 - i * 30} fontFamily={FONT} fontWeight={900} fontSize={70} fill="#4f7fc9" opacity={ease(f, d * 0.65 + i * 5, d * 0.7 + i * 5)}>
          {q}
        </text>
      ))}
  </LabBg>
);

// ---------------------------------------------------------------- s25 tests
export const Tests: React.FC<SceneProps> = ({ f, d }) => {
  const items = ['BLOOD TYPE', 'DNA', 'HEART RATE', 'EVERYTHING'];
  const done = d * 0.62;
  return (
    <LabBg f={f} wall="#bfcfc8">
      <g>
        <rect x={420} y={640} width={200} height={200} rx={30} fill="#e8a33d" />
        <rect x={400} y={460} width={70} height={260} rx={30} fill="#e8a33d" />
        <Hero x={540} y={900} frame={f} eyes="wide" mouth="flat" look={1} arms="down" />
      </g>
      {/* scanner beam */}
      <rect x={400} y={300 + ((f * 8) % 600)} width={300} height={8} fill="#5fd3ff" opacity={0.6} />
      <Woman seed={61} x={900} y={900} frame={f} coat hair="pony" holding="clipboard" arms="hold" facing={-1} />
      <rect x={1100} y={250} width={600} height={470} rx={16} fill="#1c1a28" opacity={0.9} />
      {items.map((it, i) => {
        const t0 = 10 + i * (d * 0.12);
        const k = ease(f, t0, t0 + 8);
        return (
          <g key={it} opacity={k} transform={`translate(1160 ${330 + i * 95})`}>
            <rect x={0} y={-36} width={54} height={54} rx={10} fill="#5fb36b" />
            <path d="M 12 -10 l 12 14 l 20 -26" stroke="#fff" strokeWidth={8} fill="none" />
            <text x={80} y={4} fontFamily={FONT} fontWeight={800} fontSize={38} fill="#fff">{it}</text>
          </g>
        );
      })}
      {f > done && <Badge x={1400} y={820} title="YOUR VALUE" value="PRICELESS" frame={f} start={done} color="#f5b82e" scale={1.2} />}
    </LabBg>
  );
};

// ---------------------------------------------------------------- s26 new job
export const NewJob: React.FC<SceneProps> = ({ f, d }) => (
  <LabBg f={f} wall="#c9b8a8">
    <rect x={620} y={180} width={680} height={420} rx={8} fill="#f4efe6" stroke="#7a5236" strokeWidth={14} />
    <text x={960} y={260} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={44} fill="#2a2638">JOB DESCRIPTION</text>
    <line x1={700} y1={290} x2={1220} y2={290} stroke="#2a2638" strokeWidth={4} />
    <text x={960} y={390} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={64} fill="#e2453a" opacity={ease(f, 10, 20)}>SAVE THE</text>
    <text x={960} y={470} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={64} fill="#e2453a" opacity={ease(f, 14, 24)}>SPECIES</text>
    <text x={960} y={560} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} fill="#555" opacity={ease(f, d * 0.55, d * 0.6)}>ROMANCE: NOT INCLUDED</text>
    <Hero x={420} y={920} frame={f} eyes="normal" mouth={f > d * 0.55 ? 'flat' : 'smile'} look={1} />
    <Woman seed={60} x={1500} y={920} frame={f} coat hair="bun" shirt="#4f7fc9" arms="point" facing={-1} />
  </LabBg>
);

// ---------------------------------------------------------------- s27 daily routine
export const Routine: React.FC<SceneProps> = ({ f, d }) => {
  const days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];
  const di = Math.min(6, Math.floor((f / (d * 0.45)) * 7));
  const back = f > d * 0.6;
  const hx = back ? interpolate(f, [d * 0.6, d], [1500, 300], clamp) : interpolate(f, [d * 0.15, d * 0.58], [300, 1500], clamp);
  return (
    <LabBg f={f} wall="#b8c4c8">
      <g transform="translate(320 320)">
        <rect x={-90} y={-110} width={180} height={190} rx={10} fill="#fff" />
        <rect x={-90} y={-110} width={180} height={50} rx={10} fill="#e2453a" />
        <text x={0} y={30} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={70} fill="#2a2638">{days[di]}</text>
      </g>
      <Door x={1560} y={840} color="#6a7fa8" />
      <text x={1640} y={470} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={26} fill="#fff">PRIVATE</text>
      {[700, 900, 1100].map((x, i) => (
        <Woman key={i} seed={70 + i} x={x} y={1020} frame={f} coat holding="clipboard" arms="hold" scale={1.05} look={hx > x ? 1 : -1} mouth="flat" />
      ))}
      <Hero x={hx} y={880} frame={f} walk={1} facing={back ? -1 : 1} arms="hold" holding="cup" eyes={back ? 'closed' : 'normal'} mouth="flat" scale={0.9} />
      {back && <text x={hx} y={560} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={60} fill="#2a2638">...</text>}
    </LabBg>
  );
};

// ---------------------------------------------------------------- s28 baby lottery
export const Lottery: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#c98aa0" floor="#8a6a6a" />
    <rect x={200} y={170} width={500} height={90} rx={10} fill="#fff" />
    <text x={450} y={232} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={48} fill="#c9475a">MATERNITY</text>
    {/* lottery machine */}
    <g transform="translate(1350 560)">
      <circle r={210} fill="#e9f4f8" opacity={0.85} stroke="#fff" strokeWidth={10} />
      {Array.from({ length: 16 }).map((_, i) => {
        const a = f / 6 + i * 1.7;
        return <circle key={i} cx={Math.cos(a * (1 + (i % 3) * 0.3)) * 140 * rnd(i)} cy={Math.sin(a) * 140 * rnd(i + 2)} r={26} fill={['#e8673a', '#4fa3a5', '#f5b82e', '#c95f7d'][i % 4]} />;
      })}
      <rect x={-60} y={200} width={120} height={140} fill="#7a5236" />
      <rect x={-200} y={330} width={400} height={30} fill="#5b3a2a" />
    </g>
    <Crowd frame={f} count={9} x0={150} x1={1000} y={1000} rows={1} scale={0.85} seed={81} facing={1} mouth="smile" look={1} />
    <Counter x={960} y={110} title="WAITING LIST" from={0} to={4800000} frame={f} start={d * 0.4} dur={d * 0.5} color="#c95f7d" />
  </g>
);

// ---------------------------------------------------------------- s29 fame
const Portrait: React.FC<{ x: number; y: number; s?: number; f: number; bg?: string; label?: string }> = ({ x, y, s = 1, f, bg = '#f5b82e', label }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-150} y={-190} width={300} height={380} fill="#fff" />
    <rect x={-135} y={-175} width={270} height={300} fill={bg} />
    <svg x={-135} y={-175} width={270} height={300} viewBox="0 0 270 300" overflow="hidden">
      <Hero x={135} y={480} frame={f} scale={1.5} mouth="grin" look={0} />
    </svg>
    {label && (
      <text x={0} y={170} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#2a2638">
        {label}
      </text>
    )}
  </g>
);

export const Fame: React.FC<SceneProps> = ({ f, d }) => {
  const cult = f > d * 0.62;
  return !cult ? (
    <g>
      <Sky colors={P.nightSky} id="fameSky" />
      <Buildings y={880} color="#3b3157" seed={31} lit={0.5} />
      <Ground y={880} color="#4a3f5e" />
      <rect x={560} y={160} width={800} height={460} fill="#1c1a28" />
      <svg x={580} y={180} width={760} height={420} viewBox="0 0 760 420">
        <rect width={760} height={420} fill="#e8673a" />
        <Hero x={230} y={760} frame={f} scale={2.4} mouth="grin" look={1} />
        <text x={540} y={180} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={64} fill="#fff">THE LAST</text>
        <text x={540} y={260} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={64} fill="#fff">MAN</text>
      </svg>
      <Portrait x={300} y={700} s={0.7} f={f} label="WANTED" />
      <Portrait x={1620} y={700} s={0.7} f={f} bg="#4fa3a5" label="OUR HERO" />
      {/* merch */}
      {f > d * 0.35 && (
        <g opacity={ease(f, d * 0.35, d * 0.42)}>
          <g transform="translate(760 900)">
            <path d="M -80 -100 L -30 -120 L 30 -120 L 80 -100 L 100 -50 L 60 -40 L 60 60 L -60 60 L -60 -40 L -100 -50 Z" fill="#fff" />
            <circle cx={0} cy={-30} r={30} fill="#15131c" />
            <polygon points="-24,-50 -30,-74 -10,-58 0,-80 10,-58 30,-74 24,-50" fill="#15131c" />
          </g>
          <g transform="translate(1160 900)">
            <rect x={-60} y={-90} width={120} height={140} rx={14} fill="#f2efe8" />
            <path d="M 60 -60 q 50 0 50 40 q 0 40 -50 40" stroke="#f2efe8" strokeWidth={16} fill="none" />
            <circle cx={0} cy={-20} r={30} fill="#15131c" />
          </g>
        </g>
      )}
    </g>
  ) : (
    <g>
      <rect width={W} height={H} fill="#3a2a4a" />
      {Array.from({ length: 8 }).map((_, i) => (
        <circle key={i} cx={260 + i * 200} cy={760} r={10} fill="#ffcf6b" opacity={0.6 + 0.4 * Math.sin(f / 4 + i)} />
      ))}
      <Portrait x={960} y={430} s={1.1} f={f} />
      {Array.from({ length: 10 }).map((_, i) => {
        const bow = Math.sin(f / 8 + i * 0.3) > 0 ? 25 : 0;
        return (
          <g key={i} transform={`translate(${220 + i * 165} 1000) rotate(${bow} 0 -80)`}>
            <path d="M -45 0 L -30 -130 L 30 -130 L 45 0 Z" fill="#8a4a9a" />
            <circle cx={0} cy={-160} r={34} fill="#15131c" />
            <path d="M -40 -160 Q 0 -230 40 -160 L 40 -140 L -40 -140 Z" fill="#6a3a7a" />
          </g>
        );
      })}
      <Badge x={960} y={110} title="NEW RELIGION" value="FOLLOWERS: 12M" frame={f} start={d * 0.64} color="#b55fb3" />
    </g>
  );
};

// ---------------------------------------------------------------- s30 danger
export const Danger: React.FC<SceneProps> = ({ f }) => {
  const pulse = 0.35 + 0.25 * Math.sin(f / 3);
  return (
    <g>
      <rect width={W} height={H} fill="#2a1418" />
      <Hero x={960} y={940} frame={f} eyes="wide" mouth="o" look={Math.sin(f / 6)} scale={1.2} />
      <rect width={W} height={H} fill="#e2453a" opacity={pulse * 0.5} />
      <BigText x={960} y={260} text="DANGER" frame={f} start={2} size={170} color="#fff" />
      {[0, 1].map((i) => (
        <g key={i} transform={`translate(${i ? 1700 : 220} 200) rotate(${Math.sin(f / 2) * 10})`}>
          <path d="M 0 -60 L 60 50 L -60 50 Z" fill="#f5b82e" />
          <text x={0} y={36} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={60} fill="#2a1418">!</text>
        </g>
      ))}
    </g>
  );
};
