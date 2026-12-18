import React from 'react';
import { interpolate } from 'remotion';
import { Hero, Person, Woman, rnd } from '../lib/Person';
import { Crowd } from '../lib/Crowd';
import {
  W, H, P, FONT, ease, Sky, Sun, Buildings, Ground, StreetLamp, Room, Window, Bed, Lamp, Badge, BigText, Counter, Table, Door, Plant, Car,
} from '../lib/World';
import { hand, Linda, WifiOff, Bike, Newspaper, Envelope, Box, Question, SpeechBubble, Zzz, PaperMap } from '../lib/Props';
import type { SceneProps } from './A';

// ---------------------------------------------------------------- s18 neighbour at the door
export const Neighbor: React.FC<SceneProps> = ({ f, d }) => {
  const open = ease(f, 6, 22);
  return (
    <g>
      <Room wall="#6b5a7a" floor="#5b4334" />
      <rect x={1080} y={500} width={190} height={340} fill="#a8c8d8" opacity={open} />
      <Door x={1100} y={840} open={open} />
      <Hero x={760} y={900} frame={f} scale={0.8} eyes="wide" mouth={f > d * 0.6 ? 'smile' : 'o'} />
      <g opacity={open}>
        <Linda x={1180} y={900} frame={f} scale={0.8} facing={-1} arms="hold" mouth="smile" />
        {(() => {
          const [hx, hy] = hand(1180, 900, 0.8, -1);
          return (
            <g transform={`translate(${hx} ${hy})`}>
              <path d="M -50 -10 Q -60 70 0 80 Q 60 70 50 -10 Z" fill="#b08a5a" />
              {[-25, 0, 25].map((dx) => (
                <ellipse key={dx} cx={dx} cy={-14} rx={18} ry={14} fill="#c9a06a" />
              ))}
              <text x={0} y={50} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={16} fill="#5a3a2a">POTATOES</text>
            </g>
          );
        })()}
      </g>
      <Badge x={500} y={100} title="WAVED AT" value="6 YEARS" frame={f} start={d * 0.35} />
      <Badge x={1400} y={100} title="CONVERSATIONS" value="0" frame={f} start={d * 0.45} color="#ff5a4a" />
    </g>
  );
};

// ---------------------------------------------------------------- s19 meet Linda
export const MeetLinda: React.FC<SceneProps> = ({ f, d }) => {
  const items = [
    { t: 'VEGETABLES', at: 0.3, x: 1250, y: 330 },
    { t: 'A BIKE', at: 0.45, x: 1450, y: 520 },
    { t: 'FIXES EVERYTHING', at: 0.6, x: 1300, y: 720 },
  ];
  return (
    <g>
      <Sky colors={['#8cc0c9', '#c8dccc', '#f1dcc0']} id="lindaSky" />
      <Ground y={820} color="#6a8a4a" line="#7a9a5a" />
      {Array.from({ length: 5 }).map((_, r) => (
        <g key={r}>
          <rect x={80} y={860 + r * 40} width={700} height={14} rx={7} fill="#5a3a2a" />
          {Array.from({ length: 8 }).map((_, i) => (
            <ellipse key={i} cx={120 + i * 90} cy={850 + r * 40} rx={16} ry={26} fill="#4fa36b" />
          ))}
        </g>
      ))}
      <Bike x={1600} y={880} s={1.1} f={0} color="#4f9a5f" />
      <Linda x={700} y={880} frame={f} scale={1.05} arms="hips" mouth="grin" hat />
      <g transform="translate(700 400)">
        <rect x={-130} y={-40} width={260} height={80} rx={14} fill="#f2efe8" />
        <rect x={-130} y={-40} width={260} height={26} rx={10} fill="#d9452b" />
        <text x={0} y={-20} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={16} fill="#fff">HELLO MY NAME IS</text>
        <text x={0} y={28} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={36} fill="#2b2838">LINDA</text>
      </g>
      {items.map((it) => (
        <Badge key={it.t} x={it.x} y={it.y} title={`✓ ${it.t}`} frame={f} start={d * it.at} color="#5fd37a" />
      ))}
    </g>
  );
};

// ---------------------------------------------------------------- s20 hospital paper
export const HospitalPaper: React.FC<SceneProps> = ({ f, d }) => {
  const open = ease(f, d * 0.3, d * 0.45);
  return (
    <g>
      <Room wall="#cfe0dc" floor="#9fb0ae" />
      <rect x={180} y={190} width={240} height={90} rx={8} fill="#fff" />
      <text x={300} y={250} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#d9452b">✚ ER</text>
      <rect x={1280} y={240} width={420} height={260} rx={10} fill="#1b1a24" />
      <WifiOff x={1490} y={360} s={1} />
      {/* cabinet */}
      <g transform="translate(900 840)">
        <rect x={-120} y={-420} width={240} height={420} fill="#7a8a7a" />
        {[0, 1, 2].map((i) => (
          <rect key={i} x={-105} y={-400 + i * 135 + (i === 1 ? 0 : 0)} width={210} height={120} fill="#8c9c8c" transform={i === 1 ? `translate(${open * 90} 0)` : undefined} />
        ))}
        {/* dust */}
        {Array.from({ length: 18 }).map((_, i) => (
          <circle key={i} cx={-100 + rnd(i) * 300 + open * 40} cy={-300 - open * rnd(i + 2) * 200} r={6 + rnd(i) * 10} fill="#d8d2c2" opacity={open * (1 - open * 0.6)} />
        ))}
        <text x={0} y={-440} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={30} fill="#5a6a5a">1994</text>
      </g>
      <Person x={600} y={960} frame={f} scale={0.8} coat hair="none" mouth="o" eyes="wide" />
      <Woman seed={31} x={1250} y={960} frame={f} scale={0.8} facing={-1} coat holding="clipboard" arms="hold" />
      {Array.from({ length: 10 }).map((_, i) => {
        const k = ease(f, d * 0.45 + i * 2, d * 0.45 + i * 2 + 30);
        return <rect key={i} x={980 + k * (rnd(i) * 600 - 300)} y={500 - k * (100 + rnd(i + 1) * 200) + k * k * 300} width={40} height={52} fill="#f2efe8" transform={`rotate(${k * 200 * (rnd(i) - 0.5)} ${1000} 500)`} opacity={k > 0 ? 1 : 0} />;
      })}
      <Badge x={960} y={90} title="DAYS OFFLINE" value="5" frame={f} start={4} />
    </g>
  );
};

// ---------------------------------------------------------------- s21 old nurse
export const Nurse: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#d8e6e2" floor="#a6b4b2" />
    <rect x={260} y={180} width={760} height={470} rx={12} fill="#f4f1ea" stroke="#9fb0ae" strokeWidth={8} />
    <text x={640} y={240} textAnchor="middle" fontFamily="'Comic Sans MS', cursive" fontWeight={700} fontSize={36} fill="#2b4a8a">MEDICINE LIST</text>
    {Array.from({ length: 6 }).map((_, i) => {
      const k = ease(f, 6 + i * 8, 14 + i * 8);
      return <path key={i} d={`M 320 ${300 + i * 55} q 60 -14 120 0 t 120 0 t 120 0 t 120 0`} stroke="#2b4a8a" strokeWidth={5} fill="none" strokeDasharray="600" strokeDashoffset={600 * (1 - k)} />;
    })}
    <Woman seed={40} x={1180} y={960} frame={f} scale={0.9} facing={-1} old hair="bun" shirt="#f2efe8" dress arms="point" mouth="smile" />
    <Crowd frame={f} count={4} x0={1400} x1={1850} y={980} rows={1} scale={0.62} seed={44} look={-1} facing={-1} eyes="wide" mouth="o" />
    <Badge x={1500} y={300} title="MOST VALUABLE" value="★ NURSE" frame={f} start={d * 0.55} color="#f0b63a" />
  </g>
);

// ---------------------------------------------------------------- s22 office gone
export const Office: React.FC<SceneProps> = ({ f, d }) => {
  const walk = f > d * 0.5;
  const hx = walk ? interpolate(f, [d * 0.5, d], [900, 1500]) : 900;
  return (
    <g>
      <Room wall="#9aa6b0" floor="#6c737a" />
      {[0, 1, 2].map((i) => (
        <g key={i}>
          <Table x={150 + i * 560} y={880} w={420} color="#cfd3d6" />
          <rect x={250 + i * 560} y={600} width={220} height={150} rx={8} fill="#1b1a24" />
          <rect x={262 + i * 560} y={612} width={196} height={110} fill="#26344d" />
          <WifiOff x={360 + i * 560} y={660} s={0.45} />
          <rect x={350 + i * 560} y={750} width={20} height={14} fill="#1b1a24" />
        </g>
      ))}
      <Hero x={hx} y={960} frame={f} scale={0.8} walk={walk ? 1 : 0} arms="hold" mouth="sad" />
      {(() => {
        const [bx, by] = hand(hx, 960, 0.8, 1);
        return <Box x={bx - 20} y={by + 30} s={1} />;
      })()}
      {['EMAILS', 'SPREADSHEETS', 'VIDEO CALLS'].map((t, i) => (
        <g key={t}>
          <Badge x={420 + i * 540} y={220} title={t} frame={f} start={6 + i * 10} color="#7fd3ff" />
          {f > 20 + i * 10 && <line x1={300 + i * 540} y1={220} x2={540 + i * 540} y2={220} stroke="#ff4d4d" strokeWidth={8} opacity={ease(f, 20 + i * 10, 26 + i * 10)} />}
        </g>
      ))}
      <Badge x={960} y={90} title="DAYS OFFLINE" value="7" frame={f} start={2} />
      <Badge x={1650} y={420} title="YOUR JOB" value="?" frame={f} start={d * 0.35} color="#ff5a4a" />
    </g>
  );
};

// ---------------------------------------------------------------- s23 trades
export const Trades: React.FC<SceneProps> = ({ f, d }) => {
  const jobs = [
    { t: 'PLUMBER', c: '#4f7fc9', h: '#f0b63a' },
    { t: 'ELECTRICIAN', c: '#e8673a', h: '#f2efe8' },
    { t: 'FARMER', c: '#5fb36b', h: '' },
    { t: 'MECHANIC', c: '#7c6fd6', h: '#e8673a' },
  ];
  return (
    <g>
      <Sky colors={P.day} id="trdSky" />
      <Buildings y={640} color="#9aa6b0" seed={14} lit={0} h={0.7} />
      <Ground y={700} color="#8c8478" />
      {jobs.map((j, i) => {
        const x = 270 + i * 460;
        const q = Math.floor(ease(f, 10 + i * 6, d * 0.8) * 5);
        return (
          <g key={j.t}>
            {Array.from({ length: q }).map((_, k) => (
              <Woman key={k} seed={i * 10 + k} x={x + 90 + k * 50} y={960 - k * 22} frame={f} scale={0.42} facing={-1} />
            ))}
            <Person x={x} y={990} frame={f} scale={0.72} shirt={j.c} helmet={j.h || undefined} cap={j.h ? undefined : '#c9a06a'} arms={i % 2 ? 'hips' : 'wave'} mouth="grin" phase={i} />
            <Badge x={x} y={560} title={j.t} frame={f} start={4 + i * 6} color={j.c} />
          </g>
        );
      })}
      <BigText x={960} y={170} text="BUSIEST PEOPLE ON EARTH" frame={f} start={d * 0.45} size={62} color="#fff" />
    </g>
  );
};

// ---------------------------------------------------------------- s24 teen boredom
export const Teen: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#7a5a8a" floor="#5b4334" />
    <rect x={260} y={220} width={200} height={260} fill="#2b2838" />
    <text x={360} y={360} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#e8673a" transform="rotate(-8 360 360)">ROCK</text>
    <Bed x={600} y={900} color="#c95f7d" />
    {/* teen face-down */}
    <g transform={`translate(700 780) rotate(${88 + Math.sin(f / 15) * 2})`}>
      <rect x={-28} y={-150} width={56} height={90} rx={14} fill="#4fa3a5" />
      <circle cx={0} cy={-205} r={44} fill="#15131c" />
      <polygon points="-40,-230 -30,-270 -10,-240 5,-280 15,-240 35,-268 40,-228" fill="#15131c" />
    </g>
    <rect x={1150} y={810} width={40} height={66} rx={6} fill="#2b2b38" />
    <rect x={1156} y={818} width={28} height={50} rx={3} fill="#111" />
    <text x={1170} y={800} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={18} fill="#ff5a4a">0%</text>
    <Zzz x={900} y={620} f={f} />
    <BigText x={960} y={170} text="BOREDOM" frame={f} start={d * 0.45} size={110} color="#f0b63a" />
    <Badge x={1600} y={300} title="SCREEN TIME" value="0 h" frame={f} start={6} color="#5fd37a" />
  </g>
);

// ---------------------------------------------------------------- s25 kids outside
export const KidsOut: React.FC<SceneProps> = ({ f, d }) => {
  const bx = 960 + Math.sin(f / 12) * 420;
  const by = 760 - Math.abs(Math.sin(f / 6)) * 220;
  return (
    <g>
      <Sky colors={P.day} id="kidSky" />
      <Sun x={1650} y={170} r={70} />
      <Buildings y={620} color="#b5a08c" seed={6} lit={0} h={0.6} />
      <Ground y={700} color="#6a9a5a" line="#7aaa6a" />
      <Person x={500} y={950} frame={f} scale={0.55} run walk={1} arms="run" shirt="#e8673a" hair="spiky" mouth="grin" />
      <Woman seed={3} x={1350} y={960} frame={f} scale={0.55} facing={-1} arms="cheer" mouth="grin" />
      <Person x={1050} y={1000} frame={f} scale={0.55} arms="up" shirt="#4f7fc9" hair="afro" mouth="o" eyes="wide" />
      <circle cx={bx} cy={by} r={30} fill="#f2efe8" stroke="#1b1a24" strokeWidth={5} />
      <g transform={`translate(${(f * 7) % 2400 - 300} 0)`}>
        <Bike x={0} y={1040} s={0.7} f={f} color="#c95f7d" />
        <Person x={-5} y={955} frame={f} scale={0.5} arms="forward" shirt="#f0b63a" hair="pony" mouth="grin" bob={false} />
      </g>
      <BigText x={960} y={200} text="GO OUTSIDE" frame={f} start={d * 0.4} size={90} color="#fff" />
    </g>
  );
};

// ---------------------------------------------------------------- s26 lost
export const Lost: React.FC<SceneProps> = ({ f, d }) => {
  const spin = Math.sin(f / 14) > 0 ? 1 : -1;
  return (
    <g>
      <Sky colors={['#9ab8c8', '#d6d8cc', '#e8d0b0']} id="lostSky" />
      {[0, 1].map((s) => (
        <g key={s} transform={s ? 'translate(1920 0) scale(-1 1)' : undefined}>
          {[0, 1, 2].map((i) => (
            <rect key={i} x={i * 250} y={300 + i * 30} width={220} height={500} fill={['#a89a8c', '#b5a698', '#9c8e80'][i]} />
          ))}
        </g>
      ))}
      <path d="M 760 1080 L 900 640 L 1020 640 L 1160 1080 Z" fill="#7a7468" />
      <rect x={0} y={760} width={W} height={130} fill="#7a7468" />
      {[0, 1, 2, 3].map((i) => (
        <rect key={i} x={i * 520 + 60} y={818} width={140} height={12} fill="#f2efe8" opacity={0.6} />
      ))}
      <g transform="translate(1200 760)">
        <rect x={-6} y={-330} width={12} height={330} fill="#3b4652" />
        {[0, 1, 2].map((i) => (
          <g key={i} transform={`translate(0 ${-310 + i * 60}) rotate(${(i - 1) * 25 + Math.sin(f / 9 + i) * 5})`}>
            <rect x={0} y={-20} width={170} height={40} fill="#3f8a5a" />
            <text x={85} y={8} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={20} fill="#fff">{['THIS WAY', 'THAT WAY', 'NO WAY'][i]}</text>
          </g>
        ))}
      </g>
      <Hero x={960} y={980} frame={f} scale={0.75} facing={spin as 1 | -1} eyes="wide" mouth="o" />
      <Question x={960} y={640} f={f} start={8} />
      <Badge x={960} y={90} title="DAYS OFFLINE" value="10" frame={f} start={2} />
      <Badge x={400} y={260} title="DISTANCE FROM HOME" value="20 MIN" frame={f} start={d * 0.45} color="#7fd3ff" />
    </g>
  );
};

// ---------------------------------------------------------------- s27 blue dot
export const BlueDot: React.FC<SceneProps> = ({ f, d }) => {
  const away = ease(f, d * 0.2, d * 0.9);
  return (
    <g>
      <rect width={W} height={H} fill="#e8e2d4" />
      {Array.from({ length: 14 }).map((_, i) => (
        <rect key={i} x={i * 150 - 40} y={0} width={30} height={H} fill="#f7f4ec" />
      ))}
      {Array.from({ length: 8 }).map((_, i) => (
        <rect key={i} x={0} y={i * 150 - 20} width={W} height={30} fill="#f7f4ec" />
      ))}
      <rect x={300} y={520} width={1300} height={40} fill="#f0c96a" />
      <rect x={880} y={0} width={40} height={H} fill="#f0c96a" />
      <g transform={`translate(${900 + away * 700} ${540 - away * 380}) scale(${1 - away * 0.4})`}>
        <circle r={120} fill="#4f8ff0" opacity={0.2} />
        <circle r={50} fill="#4f8ff0" stroke="#fff" strokeWidth={10} />
      </g>
      <Hero x={820} y={1000} frame={f} scale={0.8} arms="forward" eyes="wide" mouth="o" look={1} />
      <Badge x={500} y={140} title="FOLLOWING THE BLUE DOT" value="15 YEARS" frame={f} start={6} color="#4f8ff0" />
      <BigText x={1250} y={980} text="COME BACK!" frame={f} start={d * 0.6} size={70} color="#1c1a28" stroke={false} />
    </g>
  );
};

// ---------------------------------------------------------------- s28 sunrise
export const Sunrise: React.FC<SceneProps> = ({ f, d }) => {
  const k = ease(f, 0, d * 0.8);
  const sy = interpolate(k, [0, 1], [900, 420]);
  return (
    <g>
      <rect width={W} height={H} fill="#2a2850" />
      <rect width={W} height={H} fill="#e8a27a" opacity={k * 0.75} />
      <rect y={H * 0.45} width={W} height={H} fill="#f3c98a" opacity={k * 0.5} />
      <circle cx={960} cy={sy} r={150} fill="#ffd27a" />
      <circle cx={960} cy={sy} r={260} fill="#ffd27a" opacity={0.15} />
      <Buildings y={820} color="#3b3157" seed={9} lit={0.1} windowColor="#ffd27a" />
      <Ground y={820} color="#352c4c" />
      <Badge x={960} y={90} title="DAYS OFFLINE" value="14" frame={f} start={2} />
      <BigText x={960} y={960} text="A NEW WORLD" frame={f} start={d * 0.4} size={90} color="#fff" />
    </g>
  );
};

// ---------------------------------------------------------------- s29 paper economy
export const PaperEconomy: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#c9b896" floor="#7a5a42" />
    <rect x={120} y={600} width={760} height={240} fill="#7a5236" />
    <rect x={100} y={580} width={800} height={30} fill="#8a6246" />
    <Woman seed={52} x={480} y={600} frame={f} scale={0.72} shirt="#2b4a8a" hair="bun" />
    {/* ledger */}
    <g transform="translate(500 560)">
      <rect x={-140} y={-20} width={280} height={30} fill="#5a2a2a" />
      <rect x={-130} y={-30} width={125} height={20} fill="#f2efe8" />
      <rect x={5} y={-30} width={125} height={20} fill="#f2efe8" />
    </g>
    <text x={500} y={470 - 300} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={38} fill="#5a3a2a">BANK — CASH ONLY</text>
    {/* cardboard prices */}
    {[
      { t: 'BREAD $3', x: 1150, at: 0.3 },
      { t: 'EGGS $5', x: 1450, at: 0.4 },
      { t: '2 FISH = 1 HAMMER', x: 1300, at: 0.62, y: 560 },
    ].map((p) => {
      const k = ease(f, d * p.at, d * p.at + 10);
      return (
        <g key={p.t} transform={`translate(${p.x} ${(p.y ?? 330)}) rotate(${(p.x % 7) - 3}) scale(${k})`} opacity={k}>
          <rect x={-150} y={-55} width={300} height={110} fill="#c9a06a" />
          <text x={0} y={14} textAnchor="middle" fontFamily="'Comic Sans MS', cursive" fontWeight={700} fontSize={p.t.length > 10 ? 28 : 40} fill="#2b2838">{p.t}</text>
        </g>
      );
    })}
    <BigText x={1300} y={800} text="BARTER IS BACK" frame={f} start={d * 0.75} size={60} color="#fff" />
    <Crowd frame={f} count={5} x0={950} x1={1800} y={1010} rows={1} scale={0.55} seed={61} facing={-1} />
  </g>
);

// ---------------------------------------------------------------- s30 couriers / post office / library
export const Couriers: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={P.day} id="courSky" />
    <rect x={160} y={300} width={620} height={420} fill="#cfc3aa" />
    <rect x={160} y={260} width={620} height={60} fill="#d9452b" />
    <text x={470} y={302} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={38} fill="#fff">POST OFFICE</text>
    <rect x={1100} y={300} width={680} height={420} fill="#b5a698" />
    <rect x={1100} y={260} width={680} height={60} fill="#4f7fc9" />
    <text x={1440} y={302} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={38} fill="#fff">LIBRARY</text>
    {[0, 1, 2, 3].map((i) => (
      <rect key={i} x={1150 + i * 160} y={360} width={30} height={360} fill="#d6ccbc" />
    ))}
    <Ground y={720} color="#8c8478" line="#a39b8e" />
    <Crowd frame={f} count={9} x0={180} x1={760} y={800} rows={1} scale={0.45} seed={70} facing={1} />
    <Crowd frame={f} count={9} x0={1120} x1={1760} y={800} rows={1} scale={0.45} seed={80} facing={-1} />
    {[0, 1].map((i) => {
      const x = ((f * (9 + i * 3) + i * 900) % 2400) - 240;
      return (
        <g key={i} transform={`translate(${x} 0)`}>
          <Bike x={0} y={1030 - i * 60} s={0.8} f={f} color={i ? '#4fa3a5' : '#e8673a'} />
          <Person x={-5} y={930 - i * 60} frame={f} scale={0.55} arms="forward" cap="#f0b63a" shirt="#2b4a8a" bob={false} />
          <Envelope x={-70} y={820 - i * 60} s={0.6} rot={-10} />
        </g>
      );
    })}
    <Counter x={960} y={110} title="LETTERS SENT" from={0} to={4000} frame={f} start={d * 0.6} dur={d * 0.3} prefix="▲ " suffix="%" color="#5fd37a" />
  </g>
);

// ---------------------------------------------------------------- s31 newspapers
export const Press: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#4a4458" floor="#3a3446" />
    {/* press machine */}
    <g transform="translate(560 820)">
      <rect x={-320} y={-380} width={640} height={380} rx={14} fill="#6a7480" />
      {[-180, 0, 180].map((x, i) => (
        <g key={x} transform={`translate(${x} -230) rotate(${f * 12 * (i % 2 ? -1 : 1)})`}>
          <circle r={80} fill="#3b4652" />
          <rect x={-80} y={-6} width={160} height={12} fill="#9aa6b0" />
        </g>
      ))}
    </g>
    {Array.from({ length: 6 }).map((_, i) => {
      const t = ((f / 18 + i / 6) % 1);
      return <rect key={i} x={880 + t * 300} y={520 + t * 260} width={120} height={20} fill="#efe9dc" transform={`rotate(25 ${880 + t * 300} ${520 + t * 260})`} />;
    })}
    <Person x={1420} y={960} frame={f} scale={0.8} facing={-1} cap="#4f7fc9" shirt="#f2efe8" arms="up" mouth="grin" />
    {(() => {
      const [hx, hy] = hand(1420, 960, 0.8, -1, 'up');
      return <Newspaper x={hx - 30} y={hy - 40} s={0.65} rot={-8} head="EXTRA! EXTRA!" />;
    })()}
    <BigText x={960} y={160} text="NEWSPAPERS ARE BACK" frame={f} start={d * 0.25} size={70} color="#f0b63a" />
  </g>
);
