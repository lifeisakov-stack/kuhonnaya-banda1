import React from 'react';
import { interpolate } from 'remotion';
import { Hero, Person, Woman, rnd } from '../lib/Person';
import { Crowd } from '../lib/Crowd';
import {
  W, H, P, FONT, clamp, ease, Sky, Moon, Sun, Buildings, Ground, StreetLamp, Room, Window, Lamp, Badge, BigText, Counter,
  Globe, Spot, Table, Door, Plant, Palm, fmt,
} from '../lib/World';
import type { SceneProps } from './A';

// ---------------------------------------------------------------- s31 crowds outside clinic
export const CampOut: React.FC<SceneProps> = ({ f, d }) => {
  const signs = ['PICK ME!', 'MARRY ME', 'I ♥ YOU', 'MY TURN!', 'CALL ME'];
  return (
    <g>
      <Sky colors={P.nightSky} id="campSky" stars frame={f} />
      <Moon x={300} y={160} />
      <rect x={660} y={240} width={600} height={600} fill="#cfc4b0" />
      <rect x={760} y={180} width={400} height={80} fill="#e9e2d4" />
      <text x={960} y={235} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#4f7fc9">CLINIC</text>
      {[0, 1, 2].map((c) =>
        [0, 1].map((r) => <rect key={`${c}${r}`} x={720 + c * 180} y={320 + r * 180} width={120} height={120} fill={c === 1 && r === 0 ? '#ffd27a' : '#3a4a6a'} />)
      )}
      {c1(f)}
      <Ground y={840} color="#3d3550" />
      {[180, 1600, 1350].map((x, i) => (
        <path key={i} d={`M ${x - 110} 860 L ${x} 720 L ${x + 110} 860 Z`} fill={['#e8673a', '#4fa3a5', '#c95f7d'][i]} />
      ))}
      {Array.from({ length: 12 }).map((_, i) => {
        const x = 120 + i * 150 + (rnd(i) - 0.5) * 40;
        const y = 1000 + (i % 2) * 40;
        const up = Math.sin(f / 7 + i) * 10;
        return (
          <g key={i}>
            <Woman seed={90 + i} x={x} y={y} frame={f} scale={0.75} arms="up" look={0} mouth="grin" />
            <g transform={`translate(${x} ${y - 255 + up})`}>
              <rect x={-4} y={0} width={8} height={70} fill="#7a5236" />
              <rect x={-70} y={-50} width={140} height={56} rx={4} fill="#f4efe6" />
              <text x={0} y={-12} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={22} fill="#c9475a">{signs[i % signs.length]}</text>
            </g>
          </g>
        );
      })}
      <Badge x={960} y={110} title="DAY 37 OF THE CAMP-OUT" frame={f} start={d * 0.5} />
    </g>
  );
};
const c1 = (f: number) => (
  <g transform="translate(960 410)">
    <Hero x={0} y={60} frame={f} scale={0.38} eyes="wide" mouth="o" look={0} />
  </g>
);

// ---------------------------------------------------------------- s32 governments
export const Governments: React.FC<SceneProps> = ({ f, d }) => {
  const flags = ['#c9475a', '#4f7fc9', '#5fb36b', '#f5b82e', '#7c6fd6'];
  return (
    <g>
      <Room wall="#3d4560" floor="#2f3448" />
      <rect x={560} y={150} width={800} height={240} rx={14} fill="#1c1a28" />
      <text x={960} y={215} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={30} fill="#cfc8e0" letterSpacing={3}>HIGHEST OFFER</text>
      <text x={960} y={320} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={76} fill="#5fb36b">
        ${fmt(interpolate(f, [d * 0.25, d * 0.55], [1000000000, 10000000000000], { ...clamp }))}
      </text>
      <path d="M 200 860 Q 960 700 1720 860 L 1720 900 Q 960 740 200 900 Z" fill="#5b3a2a" />
      {flags.map((c, i) => {
        const x = 330 + i * 315;
        const angry = f > d * 0.6;
        return (
          <g key={i}>
            <rect x={x - 2} y={500} width={6} height={200} fill="#aaa" />
            <rect x={x + 4} y={500} width={90} height={60} fill={c} />
            <rect x={x + 4} y={520} width={90} height={18} fill="#fff" opacity={0.6} />
            <Woman seed={110 + i} x={x} y={960} frame={f} shirt="#2a2a38" arms={angry ? 'point' : 'down'} facing={i < 2 ? 1 : -1} eyes={angry ? 'angry' : 'normal'} mouth={angry ? 'o' : 'flat'} />
          </g>
        );
      })}
      {f > d * 0.62 && <BigText x={960} y={620} text="WAR?!" frame={f} start={d * 0.62} size={120} color="#e2453a" />}
    </g>
  );
};

// ---------------------------------------------------------------- s33 island
export const Island: React.FC<SceneProps> = ({ f, d }) => {
  const chart = f > d * 0.55;
  return (
    <g>
      <Sky colors={['#f2b880', '#e88a6a', '#9a5a7e']} id="islSky" />
      <Sun x={1500} y={480} r={110} />
      <rect y={560} width={W} height={520} fill="#3a7fa0" />
      {Array.from({ length: 10 }).map((_, i) => (
        <rect key={i} x={((i * 260 + f * 2) % 2200) - 200} y={600 + (i % 4) * 90} width={120} height={6} rx={3} fill="#fff" opacity={0.25} />
      ))}
      <ellipse cx={800} cy={760} rx={560} ry={120} fill="#e9c98a" />
      <ellipse cx={800} cy={730} rx={480} ry={90} fill="#5fa36b" />
      <rect x={640} y={560} width={300} height={140} fill="#f4efe6" />
      <path d="M 610 570 L 790 470 L 970 570 Z" fill="#c9475a" />
      <Palm x={480} y={730} s={0.6} color="#2b4a3a" frame={f} />
      <Palm x={1120} y={730} s={0.7} color="#2b4a3a" frame={f} />
      {Array.from({ length: 9 }).map((_, i) => {
        const a = (i / 9) * Math.PI * 2;
        return <Person key={i} x={800 + Math.cos(a) * 380} y={760 + Math.sin(a) * 70} frame={f} scale={0.28} shirt="#1d1d24" hair="bun" dress={false} phase={i} />;
      })}
      <Badge x={500} y={130} title="LOCATION" value="CLASSIFIED" frame={f} start={4} />
      {chart && (
        <g opacity={ease(f, d * 0.55, d * 0.62)}>
          <rect x={1260} y={180} width={560} height={360} rx={16} fill="#1c1a28" opacity={0.92} />
          <text x={1540} y={235} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={28} fill="#fff">SECURITY LEVEL</text>
          <text x={1300} y={330} fontFamily={FONT} fontWeight={700} fontSize={24} fill="#cfc8e0">PRESIDENT</text>
          <rect x={1460} y={305} width={160 * ease(f, d * 0.6, d * 0.7)} height={36} fill="#4f7fc9" />
          <text x={1300} y={430} fontFamily={FONT} fontWeight={700} fontSize={24} fill="#cfc8e0">YOU</text>
          <rect x={1460} y={405} width={320 * ease(f, d * 0.65, d * 0.85)} height={36} fill="#e8673a" />
        </g>
      )}
    </g>
  );
};

// ---------------------------------------------------------------- s34 golden cage
export const GoldenCage: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={['#7fb6c9', '#b7d7d6', '#f1dcc0']} id="cageSky" />
    <Palm x={200} y={700} s={0.9} color="#3f6b4a" frame={f} />
    <Palm x={1750} y={700} s={0.8} color="#3f6b4a" frame={f} />
    <Ground y={700} color="#e9dcc0" />
    <rect x={200} y={800} width={900} height={200} rx={20} fill="#5fc3d9" />
    <rect x={200} y={800} width={900} height={24} fill="#8fe0ef" />
    <g transform="translate(1250 860)">
      <path d="M -160 0 L 160 -60 L 170 -40 L -150 20 Z" fill="#f4efe6" />
      <rect x={-140} y={10} width={10} height={60} fill="#7a5236" />
      <rect x={140} y={-40} width={10} height={100} fill="#7a5236" />
    </g>
    <Hero x={1230} y={830} frame={f} mouth="sad" eyes="normal" arms="hold" holding="phone" look={0.5} />
    {[1600, 900].map((x, i) => (
      <g key={i}>
        <Woman seed={130 + i} x={x} y={i ? 1060 : 860} frame={f} shirt="#1d1d24" hair="bun" mouth="flat" scale={i ? 1.1 : 1} />
        <rect x={x - 32} y={(i ? 1060 : 860) - 222 * (i ? 1.1 : 1)} width={64} height={16} rx={6} fill="#000" />
      </g>
    ))}
    {/* bars of the cage */}
    {Array.from({ length: 14 }).map((_, i) => (
      <rect key={i} x={i * 145} y={0} width={14} height={H} fill="#f5b82e" opacity={ease(f, d * 0.12, d * 0.25) * 0.85} />
    ))}
    {f > d * 0.6 && (
      <g opacity={ease(f, d * 0.6, d * 0.66)}>
        <rect x={1360} y={280} width={420} height={300} rx={20} fill="#1c1a28" opacity={0.93} />
        <text x={1570} y={340} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#fff">PIZZA ORDER 🍕</text>
        {['SECURITY CHECK 1', 'SECURITY CHECK 2', 'SECURITY CHECK 3'].map((s, i) => (
          <text key={s} x={1400} y={400 + i * 50} fontFamily={FONT} fontWeight={700} fontSize={24} fill={f > d * 0.66 + i * 8 ? '#f5b82e' : '#666'}>
            {f > d * 0.66 + i * 8 ? '⏳ ' : '• '}{s}
          </text>
        ))}
      </g>
    )}
  </g>
);

// ---------------------------------------------------------------- s35 escape
export const Escape: React.FC<SceneProps> = ({ f, d }) => {
  const sweep = Math.sin(f / 20) * 500;
  const climbing = f > d * 0.5;
  const climb = ease(f, d * 0.5, d * 0.9);
  return (
    <g>
      <Sky colors={['#141433', '#232046', '#3a2f5c']} id="escSky" stars frame={f} />
      <Moon x={1600} y={160} />
      <rect x={0} y={420} width={W} height={420} fill="#2d2747" />
      {Array.from({ length: 20 }).map((_, i) => (
        <rect key={i} x={i * 100} y={420} width={4} height={420} fill="#00000044" />
      ))}
      <Ground y={840} color="#1f1b33" />
      <path d={`M 960 200 L ${960 + sweep - 200} 900 L ${960 + sweep + 200} 900 Z`} fill="#fff6c0" opacity={0.15} />
      <rect x={930} y={150} width={60} height={60} fill="#3a3354" />
      {!climbing ? (
        <Hero x={interpolate(f, [0, d * 0.5], [300, 900], clamp)} y={940} frame={f} walk={0.7} arms="down" eyes="wide" mouth="flat" look={-0.5} />
      ) : (
        <Hero x={900 + climb * 60} y={940 - climb * 520} frame={f} walk={1} arms="up" eyes="wide" mouth="flat" look={1} />
      )}
      <Badge x={960} y={110} title={f < d * 0.45 ? 'MONTHS LATER' : 'OPERATION: ESCAPE'} frame={f} start={4} color={f < d * 0.45 ? '#e8673a' : '#e2453a'} />
    </g>
  );
};

// ---------------------------------------------------------------- festival + dino
const Lights: React.FC<{ f: number; y: number }> = ({ f, y }) => (
  <g>
    <path d={`M 0 ${y} Q 480 ${y + 80} 960 ${y} Q 1440 ${y + 80} 1920 ${y}`} stroke="#2a2638" strokeWidth={3} fill="none" />
    {Array.from({ length: 30 }).map((_, i) => {
      const x = i * 66 + 20;
      const t = (x % 960) / 960;
      const yy = y + Math.sin(t * Math.PI) * 60;
      return <circle key={i} cx={x} cy={yy} r={9} fill={['#ffd27a', '#ff7a6a', '#7fd3ff', '#9cf08a'][i % 4]} opacity={(f + i * 5) % 30 < 20 ? 1 : 0.4} />;
    })}
  </g>
);

const Dino: React.FC<{ x: number; y: number; f: number; headOff?: number; dance?: boolean }> = ({ x, y, f, headOff = 0, dance }) => {
  const b = dance ? Math.sin(f / 4) * 10 : 0;
  return (
    <g transform={`translate(${x} ${y + b})`}>
      <path d="M -60 -40 Q -170 -20 -220 -70 Q -150 0 -60 10 Z" fill="#5fb36b" />
      <ellipse cx={0} cy={-120} rx={90} ry={120} fill="#5fb36b" />
      <ellipse cx={10} cy={-100} rx={50} ry={80} fill="#bfe6a8" />
      <rect x={-50} y={-20} width={30} height={30} rx={10} fill="#4c9a58" />
      <rect x={20} y={-20} width={30} height={30} rx={10} fill="#4c9a58" />
      {[-60, -30, 0].map((yy, i) => (
        <path key={i} d={`M -88 ${-150 + yy} l -24 12 l 24 12 Z`} fill="#3f8a4a" />
      ))}
      {headOff < 1 ? (
        <g transform={`translate(${headOff * 500} ${-headOff * 400}) rotate(${headOff * 260} 20 -270)`}>
          <ellipse cx={20} cy={-270} rx={80} ry={64} fill="#5fb36b" />
          <ellipse cx={70} cy={-250} rx={56} ry={36} fill="#5fb36b" />
          <circle cx={40} cy={-296} r={14} fill="#fff" />
          <circle cx={44} cy={-296} r={7} fill="#15131c" />
          <path d="M 60 -232 l 10 12 l 10 -12 l 10 12 l 10 -12" stroke="#fff" strokeWidth={4} fill="none" />
        </g>
      ) : null}
      {headOff > 0 && (
        <g transform="translate(0 -40)">
          <Hero x={0} y={0} frame={f} scale={0.95} eyes="wide" mouth="o" look={0} arms="down" opacity={1} />
        </g>
      )}
    </g>
  );
};

const Festival: React.FC<{ f: number; children?: React.ReactNode }> = ({ f, children }) => (
  <g>
    <Sky colors={P.nightSky} id="festSky" stars frame={f} />
    <Buildings y={760} color="#4a3a5e" seed={44} lit={0.5} />
    <g transform="translate(330 760)">
      <rect x={-200} y={-260} width={400} height={260} fill="#c95f7d" />
      <rect x={-220} y={-300} width={440} height={60} fill="#e9e2d4" />
      <text x={0} y={-258} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={38} fill="#c95f7d">COSTUMES</text>
      {[0, 1, 2, 3, 4].map((i) => (
        <rect key={i} x={-180 + i * 75} y={-210} width={50} height={190} fill={i % 2 ? '#fff' : '#e2453a'} opacity={0.85} />
      ))}
    </g>
    <g transform="translate(1590 760)">
      <rect x={-220} y={-250} width={440} height={250} fill="#e8a33d" />
      <rect x={-240} y={-290} width={480} height={60} fill="#e9e2d4" />
      <text x={0} y={-248} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={38} fill="#e8673a">STREET FOOD</text>
    </g>
    <Ground y={760} color="#5a4a6a" />
    <Lights f={f} y={240} />
    <Lights f={f + 7} y={420} />
    {children}
  </g>
);

export const DinoParty: React.FC<SceneProps> = ({ f, d }) => {
  const boat = f < d * 0.28;
  if (boat) {
    return (
      <g>
        <Sky colors={['#141433', '#232046', '#3a2f5c']} id="boatSky" stars frame={f} />
        <Moon x={400} y={180} />
        <Buildings y={620} color="#2d2747" seed={50} lit={0.45} />
        <rect y={620} width={W} height={460} fill="#24315a" />
        <g transform={`translate(${interpolate(f, [0, d * 0.28], [300, 1300], clamp)} ${700 + Math.sin(f / 8) * 6})`}>
          <path d="M -260 0 L 260 0 L 200 90 L -200 90 Z" fill="#c9475a" />
          <rect x={-180} y={-100} width={140} height={100} fill="#e9e2d4" />
          <rect x={-10} y={-80} width={110} height={80} fill="#7a5236" />
          <rect x={110} y={-80} width={110} height={80} fill="#7a5236" />
          <Hero x={60} y={-80} frame={f} scale={0.4} eyes="normal" mouth="smile" look={1} />
        </g>
        <Badge x={960} y={110} title="SUPPLY BOAT" frame={f} start={4} />
      </g>
    );
  }
  return (
    <Festival f={f}>
      <Crowd frame={f} count={10} x0={100} x1={1820} y={1000} rows={2} scale={0.75} seed={140} arms={f % 40 < 20 ? 'cheer' : 'up'} mouth="grin" />
      <Dino x={960} y={940} f={f} dance />
      <Badge x={960} y={110} title="DISGUISE" value="DINOSAUR" frame={f} start={d * 0.45} color="#5fb36b" />
    </Festival>
  );
};

export const HeadOff: React.FC<SceneProps> = ({ f, d }) => {
  const gust = d * 0.55;
  const k = ease(f, gust, gust + 25);
  return (
    <Festival f={f}>
      {f > gust - 10 &&
        Array.from({ length: 8 }).map((_, i) => {
          const xx = ((f - gust + 10) * 50 + i * 120) % 2400 - 300;
          return <path key={i} d={`M ${xx} ${300 + i * 60} q 80 -30 160 0 q 60 20 120 0`} stroke="#fff" strokeWidth={5} fill="none" opacity={0.5} />;
        })}
      <Crowd frame={f} count={10} x0={100} x1={1820} y={1000} rows={2} scale={0.75} seed={140} arms={k > 0.2 ? 'down' : f % 40 < 20 ? 'cheer' : 'up'} mouth={k > 0.2 ? 'o' : 'grin'} eyes={k > 0.2 ? 'wide' : 'normal'} />
      <Dino x={960} y={940} f={f} dance={k === 0} headOff={k} />
      {f < gust && <g transform="translate(1250 860)"><rect x={-30} y={-30} width={60} height={30} rx={10} fill="#e8a33d" /></g>}
    </Festival>
  );
};

// ---------------------------------------------------------------- s38: heads turn (uses Festival) handled in Video with Chase turn

// ---------------------------------------------------------------- s39 helicopter rescue
export const Rescue: React.FC<SceneProps> = ({ f, d }) => {
  const lift = ease(f, d * 0.45, d);
  const hx = interpolate(f, [0, d * 0.4], [2300, 1000], clamp);
  return (
    <g>
      <Sky colors={P.nightSky} id="resSky" stars frame={f} />
      <Buildings y={800} color="#3b3157" seed={8} lit={0.45} />
      <Ground y={800} color="#4a3f5e" />
      <Crowd frame={f} count={30} x0={-100} x1={800} y={980} rows={3} scale={0.6} seed={5} arms="up" eyes="hearts" mouth="grin" />
      <g transform={`translate(${hx} ${220 - lift * 300})`}>
        <path d="M -180 -20 Q -180 -100 -60 -100 L 120 -100 Q 200 -90 200 -20 Q 200 40 120 40 L -120 40 Q -180 40 -180 -20 Z" fill="#1d1d24" />
        <path d="M 60 -90 L 160 -90 Q 190 -60 180 -20 L 60 -20 Z" fill="#7fb2cc" />
        <rect x={-420} y={-50} width={260} height={24} fill="#1d1d24" />
        <rect x={-440} y={-110} width={20} height={100} fill="#1d1d24" />
        <ellipse cx={0} cy={-120} rx={320 * Math.abs(Math.cos(f / 1.5))} ry={10} fill="#333" />
        <rect x={-6} y={-120} width={12} height={20} fill="#1d1d24" />
        <path d={`M -400 -60 L -900 300`} stroke="#fff6c0" strokeWidth={0} />
        <line x1={-20} y1={40} x2={-20} y2={360} stroke="#c9a46a" strokeWidth={5} />
        <line x1={20} y1={40} x2={20} y2={360} stroke="#c9a46a" strokeWidth={5} />
        {Array.from({ length: 8 }).map((_, i) => (
          <line key={i} x1={-20} y1={80 + i * 40} x2={20} y2={80 + i * 40} stroke="#c9a46a" strokeWidth={4} />
        ))}
        {f > d * 0.4 && <Hero x={0} y={560} frame={f} scale={0.8} arms="up" eyes="closed" mouth="grin" />}
      </g>
      {f <= d * 0.4 && <Hero x={1000} y={960} frame={f} scale={0.8} arms="up" eyes="wide" mouth="o" look={1} />}
      <path d={`M ${hx - 60} ${260 - lift * 300} L ${hx - 400} 1000 L ${hx + 200} 1000 Z`} fill="#fff6c0" opacity={0.12} />
    </g>
  );
};

// ---------------------------------------------------------------- s40 years go by
export const YearsLater: React.FC<SceneProps> = ({ f, d }) => {
  const year = Math.round(interpolate(f, [6, d * 0.8], [2027, 2031], clamp));
  return (
    <g>
      <Sky colors={P.day} id="ylSky" />
      <Sun x={1500} y={260} r={80} />
      <rect y={620} width={W} height={460} fill="#4aa0c0" />
      <ellipse cx={960} cy={760} rx={700} ry={140} fill="#e9c98a" />
      <ellipse cx={960} cy={730} rx={600} ry={100} fill="#6fbf7a" />
      <rect x={760} y={540} width={400} height={180} fill="#f4efe6" />
      <path d="M 720 550 L 960 430 L 1200 550 Z" fill="#c9475a" />
      <Palm x={560} y={730} s={0.6} color="#3f6b4a" frame={f} />
      <Palm x={1380} y={730} s={0.65} color="#3f6b4a" frame={f} />
      <Badge x={960} y={150} title="YEAR" value={`${year}`} frame={f} start={2} />
      <Counter x={960} y={960} title="BABIES BORN" from={0} to={38000000} frame={f} start={d * 0.35} dur={d * 0.55} color="#5fb36b" />
    </g>
  );
};

// ---------------------------------------------------------------- s41 nursery
const Baby: React.FC<{ x: number; y: number; boy: boolean; f: number; i: number }> = ({ x, y, boy, f, i }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-60} y={-20} width={120} height={60} rx={10} fill="#e9e2d4" />
    <rect x={-60} y={-60} width={8} height={100} fill="#c9b8a0" />
    <rect x={52} y={-60} width={8} height={100} fill="#c9b8a0" />
    <rect x={-40} y={-30} width={90} height={30} rx={14} fill={boy ? '#7fb6e6' : '#f2a0b8'} />
    <circle cx={-34} cy={-30} r={22} fill="#15131c" />
    {boy && <polygon points="-56,-40 -60,-62 -46,-48 -40,-68 -32,-50 -20,-62 -16,-40" fill="#15131c" />}
    {!boy && <circle cx={-34} cy={-56} r={8} fill="#15131c" />}
    <circle cx={-40} cy={-32} r={4} fill="#fff" />
    <circle cx={-28} cy={-32} r={4} fill="#fff" opacity={(f + i * 9) % 70 < 4 ? 0 : 1} />
  </g>
);

export const Nursery: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#bcd4d0" floor="#9ab0aa" />
    <rect x={460} y={120} width={1000} height={70} rx={10} fill="#fff" />
    <text x={960} y={170} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={42} fill="#4f7fc9">NURSERY</text>
    {Array.from({ length: 18 }).map((_, i) => {
      const c = i % 6;
      const r = Math.floor(i / 6);
      return (
        <g key={i} opacity={ease(f, i * 2, i * 2 + 8)}>
          <Baby x={300 + c * 265} y={420 + r * 200} boy={i % 2 === 0} f={f} i={i} />
        </g>
      );
    })}
    <Badge x={450} y={1000} title="BOYS" value="50%" frame={f} start={d * 0.2} color="#7fb6e6" />
    <Badge x={1470} y={1000} title="SAME DAD" value="MOST OF THEM" frame={f} start={d * 0.7} color="#e8673a" />
  </g>
);

// ---------------------------------------------------------------- s42 family tree
export const FamilyTree: React.FC<SceneProps> = ({ f, d }) => {
  const nodes: React.ReactNode[] = [];
  const levels = [1, 4, 12];
  levels.forEach((n, li) => {
    for (let i = 0; i < n; i++) {
      const x = 960 + (i - (n - 1) / 2) * (1500 / Math.max(n, 2)) * (li === 1 ? 0.8 : 1);
      const y = 330 + li * 220;
      const k = ease(f, li * 12 + i, li * 12 + i + 10);
      if (li > 0) {
        const pn = levels[li - 1];
        const pi = Math.floor((i / n) * pn);
        const px = 960 + (pi - (pn - 1) / 2) * (1500 / Math.max(pn, 2)) * (li - 1 === 1 ? 0.8 : 1);
        nodes.push(<line key={`l${li}${i}`} x1={px} y1={y - 220 + 50} x2={x} y2={y - 50} stroke="#cfc8e0" strokeWidth={3} opacity={k} />);
      }
      nodes.push(
        <g key={`n${li}${i}`} opacity={k}>
          <circle cx={x} cy={y} r={li === 0 ? 60 : 44} fill={li === 0 ? '#e8673a' : i % 2 ? '#f2a0b8' : '#7fb6e6'} />
          <circle cx={x} cy={y - 4} r={li === 0 ? 34 : 24} fill="#15131c" />
          {(li === 0 || i % 2 === 0) && <polygon points={`${x - 20},${y - 16} ${x - 24},${y - 36} ${x - 10},${y - 24} ${x},${y - 42} ${x + 10},${y - 24} ${x + 24},${y - 36} ${x + 20},${y - 16}`} fill="#15131c" />}
        </g>
      );
    }
  });
  const check = f > d * 0.6;
  return (
    <g>
      <rect width={W} height={H} fill="#2f3550" />
      {nodes}
      <Counter x={960} y={120} title="HALF SIBLINGS" from={0} to={12000000} frame={f} start={d * 0.2} dur={d * 0.4} color="#f5b82e" />
      {check && (
        <g opacity={ease(f, d * 0.6, d * 0.66)}>
          <rect x={560} y={860} width={800} height={150} rx={20} fill="#1c1a28" />
          <text x={960} y={920} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#fff">PRE-WEDDING DNA CHECK</text>
          <text x={960} y={980} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill={f % 30 < 15 ? '#5fb36b' : '#e2453a'}>{f % 30 < 15 ? '✓ NOT RELATED' : '✗ SAME DAD!'}</text>
        </g>
      )}
    </g>
  );
};

// ---------------------------------------------------------------- s43 sperm bank / genetics
export const Genetics: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <rect width={W} height={H} fill="#24364a" />
    {[0, 1, 2].map((i) => (
      <g key={i} transform={`translate(${200 + i * 300} 200)`}>
        <rect x={0} y={0} width={240} height={640} rx={10} fill="#d9e6ee" />
        <rect x={16} y={16} width={208} height={608} fill="#a9c8d9" />
        {Array.from({ length: 8 }).map((_, r) => (
          <g key={r}>
            <rect x={16} y={80 + r * 72} width={208} height={6} fill="#d9e6ee" />
            {Array.from({ length: 6 }).map((_, c) => (
              <rect key={c} x={30 + c * 32} y={44 + r * 72} width={14} height={34} rx={6} fill={['#7fb6e6', '#f2a0b8', '#f5b82e'][(r + c + i) % 3]} />
            ))}
          </g>
        ))}
        <rect x={16} y={16} width={208} height={608} fill="#fff" opacity={0.15} />
      </g>
    ))}
    <text x={500} y={900} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={38} fill="#cfe6f2">FROZEN · BEFORE THE VANISHING</text>
    {/* DNA helix */}
    <g transform="translate(1450 540)">
      {Array.from({ length: 22 }).map((_, i) => {
        const a = i * 0.5 + f / 10;
        const y = (i - 11) * 34;
        const x1 = Math.sin(a) * 120;
        const x2 = -Math.sin(a) * 120;
        const front = Math.cos(a) > 0;
        return (
          <g key={i}>
            <line x1={x1} y1={y} x2={x2} y2={y} stroke="#cfe6f2" strokeWidth={4} opacity={0.5} />
            <circle cx={x1} cy={y} r={front ? 14 : 9} fill="#e8673a" />
            <circle cx={x2} cy={y} r={front ? 9 : 14} fill="#4fa3a5" />
          </g>
        );
      })}
    </g>
    <Badge x={1450} y={110} title="GENETIC VARIETY" value="RESTORED" frame={f} start={d * 0.55} color="#5fb36b" />
  </g>
);

// ---------------------------------------------------------------- s44 population climbing
export const Climb: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={['#0f1030', '#1b1d4a', '#2a2350']} id="space2" stars frame={f} />
    <Globe x={960} y={600} r={320} frame={f} lights={ease(f, 0, d * 0.7)} id="g2" />
    <Badge x={480} y={130} title="50 YEARS LATER" frame={f} start={2} />
    <Counter x={1400} y={130} title="WORLD POPULATION" from={2100000000} to={5600000000} frame={f} start={8} dur={d * 0.8} color="#5fb36b" />
  </g>
);

// ---------------------------------------------------------------- s45 cafe
export const Cafe: React.FC<SceneProps> = ({ f }) => (
  <g>
    <Room wall="#3f6b66" floor="#5a3f33" />
    <rect x={160} y={160} width={560} height={420} fill="#1c1a28" />
    <Window x={180} y={180} w={520} h={380} sky="#2a2a55" frameColor="#2a1d18" moon />
    <rect x={1360} y={180} width={380} height={300} rx={10} fill="#1c1a28" />
    <text x={1550} y={240} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={34} fill="#f2ead8">MENU</text>
    {['COFFEE  2', 'TEA  2', 'CAKE  3', 'PIE  3'].map((m, i) => (
      <text key={m} x={1550} y={300 + i * 44} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={26} fill="#cfc8b8">{m}</text>
    ))}
    {[400, 800, 1200, 1600].map((x, i) => (
      <g key={i}>
        <line x1={x} y1={0} x2={x} y2={120} stroke="#1d1a2a" strokeWidth={3} />
        <circle cx={x} cy={130} r={22} fill="#ffe3a0" />
        <circle cx={x} cy={130} r={60} fill="#ffe3a0" opacity={0.12} />
      </g>
    ))}
    <Table x={760} y={880} w={300} color="#7a5236" />
    <Hero x={720} y={900} frame={f} old arms="hold" holding="coffee" mouth="smile" look={1} scale={0.95} />
    <Woman seed={160} x={1500} y={900} frame={f} hair="pony" scarf="#e8a33d" arms="hold" holding="cup" look={-1} />
    <Plant x={1800} y={840} s={1.1} />
  </g>
);

// ---------------------------------------------------------------- s46 statue
export const Statue: React.FC<SceneProps> = ({ f, d }) => {
  const reveal = ease(f, d * 0.25, d * 0.5);
  return (
    <g>
      <Sky colors={['#3a2f5c', '#c96a6e', '#f2b880']} id="stSky" />
      <Buildings y={880} color="#4a3a6a" seed={60} lit={0.35} />
      <g transform={`translate(960 ${880 - 40 * (1 - reveal)})`} opacity={0.3 + 0.7 * reveal}>
        <rect x={-200} y={-120} width={400} height={120} fill="#8a7a6a" />
        <rect x={-230} y={-140} width={460} height={30} fill="#9a8a7a" />
        <rect x={-150} y={-90} width={300} height={60} fill="#2a2638" />
        <text x={0} y={-62} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={22} fill="#f5b82e">FATHER OF</text>
        <text x={0} y={-38} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={22} fill="#f5b82e">HUMANITY</text>
        <g transform="translate(0 -140) scale(1.75)">
          <Person x={0} y={0} frame={0} hair="spiky" skin="#c98a12" shirt="#e8b23a" pants="#b07a10" arms="wave" mouth="smile" bob={false} eyes="normal" />
        </g>
      </g>
      <Ground y={880} color="#5a4a5e" />
      <rect x={180} y={920} width={260} height={20} fill="#5b3a2a" />
      <rect x={200} y={940} width={12} height={60} fill="#5b3a2a" />
      <rect x={410} y={940} width={12} height={60} fill="#5b3a2a" />
      <Hero x={310} y={1000} frame={f} old scale={0.7} look={1} mouth="smile" />
    </g>
  );
};

// ---------------------------------------------------------------- s47 end card
export const EndCard: React.FC<SceneProps> = ({ f, d }) => {
  const pulse = 1 + Math.sin(f / 6) * 0.04;
  return (
    <g>
      <Sky colors={['#232046', '#4a3a6b', '#c96a6e']} id="endSky" stars frame={f} />
      <Buildings y={900} color="#2d2747" seed={70} lit={0.4} />
      <Ground y={900} color="#3d3550" />
      <Hero x={330} y={1010} frame={f} scale={1.25} arms="wave" mouth="grin" look={1} />
      <Woman seed={160} x={1600} y={1010} frame={f} scale={1.2} hair="pony" scarf="#e8a33d" arms="wave" facing={-1} look={-1} />
      <BigText x={960} y={260} text="DREAM OR NIGHTMARE?" frame={f} start={4} size={92} color="#f5b82e" />
      <BigText x={960} y={380} text="THE LAST MAN ON EARTH" frame={f} start={d * 0.25} size={64} color="#fff" />
      {f > d * 0.5 && (
        <g transform={`translate(960 520) scale(${pulse * ease(f, d * 0.5, d * 0.56)})`}>
          <rect x={-220} y={-50} width={440} height={100} rx={50} fill="#e2453a" />
          <text x={0} y={16} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={44} fill="#fff">SUBSCRIBE</text>
        </g>
      )}
      {f > d * 0.6 && (
        <g transform={`translate(${interpolate(f, [d * 0.6, d * 0.7], [1500, 1180], clamp)} ${interpolate(f, [d * 0.6, d * 0.7], [800, 560], clamp)})`}>
          <path d="M 0 0 L 0 60 L 16 46 L 28 72 L 38 66 L 26 42 L 46 42 Z" fill="#fff" stroke="#15131c" strokeWidth={3} />
        </g>
      )}
    </g>
  );
};
