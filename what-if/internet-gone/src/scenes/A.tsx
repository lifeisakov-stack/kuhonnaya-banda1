import React from 'react';
import { interpolate } from 'remotion';
import { Hero, Person, Woman, rnd } from '../lib/Person';
import { Crowd } from '../lib/Crowd';
import {
  W, H, P, FONT, clamp, ease, Sky, Moon, Buildings, Ground, StreetLamp, Room, Window, Bed, Lamp, Badge, BigText, Counter,
  Globe, Car, Plane, Table, Door, Plant, fmt,
} from '../lib/World';
import {
  hand, Linda, WifiOff, BigPhone, NoSignalScreen, Router, Radio, ATM, Shelf, Bread, Jar, PaperMap, SpeechBubble, Question, Fade,
} from '../lib/Props';

export type SceneProps = { f: number; d: number };

// ---------------------------------------------------------------- market (s01 / s32 / s33)
const Garland: React.FC<{ f: number; y: number }> = ({ f, y }) => (
  <g>
    <path d={`M -50 ${y} Q 480 ${y + 90} 960 ${y} Q 1440 ${y + 90} 1970 ${y}`} stroke="#1d1a2a" strokeWidth={3} fill="none" />
    {Array.from({ length: 26 }).map((_, i) => {
      const t = i / 25;
      const seg = t < 0.5 ? t * 2 : (t - 0.5) * 2;
      const x = -50 + t * 2020;
      const yy = y + Math.sin(seg * Math.PI) * 45;
      const c = ['#ffd27a', '#ff8a6a', '#8fd6c4', '#ffd27a'][i % 4];
      return <circle key={i} cx={x} cy={yy + 10} r={9} fill={c} opacity={0.65 + 0.35 * Math.sin(f / 7 + i)} />;
    })}
  </g>
);

const Stall: React.FC<{ x: number; y: number; color: string; label: string; items?: 'veg' | 'tools' | 'maps' | 'jars' }> = ({ x, y, color, label, items = 'veg' }) => (
  <g>
    <rect x={x - 150} y={y - 330} width={14} height={330} fill="#5b3a2a" />
    <rect x={x + 136} y={y - 330} width={14} height={330} fill="#5b3a2a" />
    {Array.from({ length: 6 }).map((_, i) => (
      <rect key={i} x={x - 160 + i * 53.3} y={y - 360} width={53.3} height={60} fill={i % 2 ? '#f2efe8' : color} />
    ))}
    <rect x={x - 120} y={y - 366} width={240} height={40} rx={6} fill="#1c1a28" opacity={0.85} />
    <text x={x} y={y - 337} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={24} fill="#fff">{label}</text>
    <rect x={x - 160} y={y - 120} width={320} height={120} fill="#7a5236" />
    {Array.from({ length: 7 }).map((_, i) => {
      const cx = x - 120 + i * 40;
      if (items === 'veg') return <circle key={i} cx={cx} cy={y - 135} r={18} fill={['#e8673a', '#5fb36b', '#d9c25a', '#c95f7d'][i % 4]} />;
      if (items === 'jars') return <Jar key={i} x={cx} y={y - 124} s={0.55} />;
      if (items === 'maps') return <rect key={i} x={cx - 16} y={y - 160} width={32} height={40} fill={['#f2e7c9', '#e8dcc0'][i % 2]} />;
      return <rect key={i} x={cx - 6} y={y - 175} width={12} height={55} rx={4} fill={['#9aa3ad', '#c89a5b'][i % 2]} />;
    })}
  </g>
);

export const Market: React.FC<SceneProps & { close?: boolean; wide?: boolean }> = ({ f, d, close, wide }) => {
  const trade = ease(f, d * 0.35, d * 0.55);
  const z = close ? 1.35 : 1;
  return (
    <g>
      <Sky colors={['#211d3d', '#3c2f5c', '#6b4a6b']} id="mkSky" stars frame={f} />
      <Moon x={1600} y={150} r={40} />
      <Buildings y={700} color="#2a2444" seed={11} lit={0.12} />
      <Ground y={760} color="#3d3550" line="#4d4463" />
      {[220, 820, 1420].map((x) => (
        <rect key={x} x={x} y={900} width={260} height={10} fill="#f2efe8" opacity={0.35} />
      ))}
      <Garland f={f} y={170} />
      <g transform={`translate(960 900) scale(${z}) translate(-960 -900)`}>
        <Stall x={300} y={780} color="#4f9a5f" label="LINDA'S" items="veg" />
        <Stall x={960} y={780} color="#e8673a" label="MAPS & PAPER" items="maps" />
        <Stall x={1620} y={780} color="#4fa3a5" label="TOOLS" items="tools" />
        {wide && <Crowd frame={f} count={14} x0={100} x1={1800} y={1000} rows={2} scale={0.5} walk={0.6} seed={21} depth={30} />}
        {/* trade */}
        <Hero x={760} y={990} frame={f} scale={0.72} arms="hold" mouth={trade > 0.9 ? 'grin' : 'smile'} />
        <Person x={1160} y={990} frame={f} scale={0.72} facing={-1} arms="hold" hair="bun" shirt="#c95f7d" mouth="smile" />
        {(() => {
          const [hx, hy] = hand(760, 990, 0.72, 1);
          const [mx, my] = hand(1160, 990, 0.72, -1);
          const jx = interpolate(trade, [0, 1], [hx + 10, mx - 10]);
          const px = interpolate(trade, [0, 1], [mx - 10, hx + 30]);
          return (
            <g>
              <Jar x={jx} y={hy - 4 - Math.sin(trade * Math.PI) * 60} s={0.9} />
              <PaperMap x={px} y={my - 20 + Math.sin(trade * Math.PI) * 50} s={0.55} open={trade > 0.95 ? ease(f, d * 0.6, d * 0.75) : 0} />
            </g>
          );
        })()}
      </g>
      {!wide && <Badge x={960} y={90} title="DAYS OFFLINE" value="30" frame={f} start={4} />}
    </g>
  );
};

// ---------------------------------------------------------------- s02 rewind
export const Rewind: React.FC<SceneProps> = ({ f }) => {
  const ang = -f * 24;
  return (
    <g>
      <rect width={W} height={H} fill="#1e1b30" />
      {Array.from({ length: 14 }).map((_, i) => (
        <rect key={i} x={0} y={((i * 90 + f * 30) % 1200) - 60} width={W} height={6} fill="#fff" opacity={0.05} />
      ))}
      <g transform="translate(960 500)">
        <circle r={230} fill="#f2ead8" />
        <circle r={230} fill="none" stroke="#e8673a" strokeWidth={18} />
        {Array.from({ length: 12 }).map((_, i) => (
          <rect key={i} x={-4} y={-205} width={8} height={26} fill="#2a2638" transform={`rotate(${i * 30})`} />
        ))}
        <rect x={-6} y={-150} width={12} height={150} rx={6} fill="#2a2638" transform={`rotate(${ang / 12})`} />
        <rect x={-4} y={-190} width={8} height={190} rx={4} fill="#e8673a" transform={`rotate(${ang})`} />
        <circle r={14} fill="#2a2638" />
      </g>
      <BigText x={960} y={900} text="◀◀  REWIND" frame={f} start={4} size={90} color="#e8673a" />
      <Badge x={960} y={90} title="DAY" value={String(Math.max(1, 30 - Math.floor(f / 2)))} frame={f} start={0} />
    </g>
  );
};

// ---------------------------------------------------------------- bedroom shared
export const Bedroom: React.FC<{ f: number; clock?: string; children?: React.ReactNode }> = ({ clock = '7:00', children }) => (
  <g>
    <Room wall="#4d6f7c" floor="#6b4a3a" />
    <Window x={1180} y={200} w={300} h={300} sky="#a8d4e6" />
    <rect x={250} y={250} width={150} height={110} fill="#d9c79c" />
    <rect x={262} y={262} width={126} height={86} fill="#e08b5a" />
    <circle cx={325} cy={300} r={22} fill="#f2d16b" />
    <Bed x={200} y={880} />
    <rect x={1620} y={680} width={150} height={150} rx={6} fill="#5b3a2a" />
    <rect x={1655} y={640} width={80} height={40} rx={6} fill="#2a2638" />
    <text x={1695} y={670} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={24} fill="#ff6b4a">{clock}</text>
    {children}
  </g>
);

// ---------------------------------------------------------------- s03 wake
export const Wake: React.FC<SceneProps> = ({ f, d }) => {
  const up = ease(f, 4, 20);
  const phoneK = ease(f, d * 0.45, d * 0.6);
  return (
    <g>
      <Bedroom f={f}>
        <Hero x={760} y={900} frame={f} scale={0.8} arms="hold" holding="phone" eyes={f < 12 ? 'closed' : 'normal'} mouth={phoneK > 0.5 ? 'o' : 'flat'} />
        <rect x={330} y={790} width={600} height={70} rx={16} fill="#3a7f8c" opacity={1 - up * 0.2} />
        {f < 30 && Math.floor(f / 4) % 2 === 0 && (
          <text x={1695} y={610} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#fff">BEEP</text>
        )}
      </Bedroom>
      <g opacity={phoneK}>
        <rect width={W} height={H} fill="#000" opacity={0.45} />
        <BigPhone x={960} y={560} s={0.8 + 0.1 * phoneK}>
          <NoSignalScreen f={f} />
        </BigPhone>
      </g>
      <Badge x={1700} y={100} title="NOTIFICATIONS" value="0" frame={f} start={d * 0.6} />
    </g>
  );
};

// ---------------------------------------------------------------- s04 router rage
export const RouterRage: React.FC<SceneProps> = ({ f, d }) => {
  const shake = f > d * 0.55 ? Math.sin(f * 2.2) * 14 : f > d * 0.25 ? Math.sin(f * 1.4) * 6 : 0;
  const n = f < d * 0.3 ? 1 : f < d * 0.6 ? 2 : 3;
  return (
    <g>
      <Room wall="#5a4a7a" floor="#5b4334" />
      <Table x={1150} y={880} w={400} />
      <Plant x={1700} y={880} />
      <Hero x={820} y={900} frame={f} scale={0.85} arms="up" eyes={n === 3 ? 'angry' : 'wide'} mouth={n === 3 ? 'grin' : 'o'} />
      {(() => {
        const [hx, hy] = hand(820, 900, 0.85, 1, 'up');
        return <Router x={hx - 60 + shake} y={hy - 40} s={1.2} f={f} rot={shake} />;
      })()}
      <BigText x={1350} y={430} text={`RESTART x${n}`} frame={f} start={4} size={80} color={n === 3 ? '#ff5a4a' : '#fff'} />
      {f > d * 0.75 && <BigText x={1350} y={560} text="NOTHING." frame={f} start={d * 0.75} size={64} color="#cfc8e0" />}
    </g>
  );
};

// ---------------------------------------------------------------- s05 / s45 globe
export const GlobeLights: React.FC<SceneProps & { back?: boolean }> = ({ f, d, back }) => {
  const k = back ? ease(f, d * 0.1, d * 0.5) : 1 - ease(f, d * 0.15, d * 0.6);
  return (
    <g>
      <rect width={W} height={H} fill="#12112a" />
      {Array.from({ length: 80 }).map((_, i) => (
        <circle key={i} cx={rnd(i) * W} cy={rnd(i + 3) * H} r={1 + rnd(i + 7) * 2} fill="#fff" opacity={0.3 + 0.3 * Math.sin(f / 15 + i)} />
      ))}
      <Globe x={960} y={560} r={330} frame={f} lights={k} id="gl" />
      {/* little phone signals */}
      {Array.from({ length: 18 }).map((_, i) => {
        const a = (i / 18) * Math.PI * 2 + f / 90;
        const r = 400;
        return <WifiOff key={i} x={960 + Math.cos(a) * r} y={560 + Math.sin(a) * r * 0.9} s={0.32} cross={!back || k < 0.5} color={back && k > 0.5 ? '#9fe8a8' : '#fff'} />;
      })}
      {back ? (
        <Counter x={960} y={90} title="PEOPLE ONLINE" from={0} to={5500000000} frame={f} start={d * 0.1} dur={d * 0.5} color="#5fd37a" />
      ) : (
        <Counter x={960} y={90} title="PEOPLE OFFLINE" from={0} to={5500000000} frame={f} start={8} dur={d * 0.55} />
      )}
    </g>
  );
};

// ---------------------------------------------------------------- s06 infrastructure
export const Infra: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <rect width={W} height={H} fill="#1d3550" />
    <rect y={0} width={W} height={330} fill="#24233f" />
    {Array.from({ length: 30 }).map((_, i) => (
      <circle key={i} cx={rnd(i) * W} cy={rnd(i + 3) * 300} r={1.5} fill="#fff" opacity={0.5} />
    ))}
    {/* ocean surface */}
    <path d={`M 0 330 ${Array.from({ length: 21 }).map((_, i) => `Q ${i * 96 + 48} ${330 + Math.sin(f / 10 + i) * 10} ${(i + 1) * 96} 330`).join(' ')} L ${W} ${H} L 0 ${H} Z`} fill="#22507a" />
    <rect y={900} width={W} height={180} fill="#16324a" />
    {/* cable */}
    <path d="M -20 930 Q 480 860 960 940 T 1940 920" stroke="#f0b63a" strokeWidth={12} fill="none" />
    {Array.from({ length: 8 }).map((_, i) => (
      <circle key={i} cx={((i * 260 + f * 6) % 2000) - 40} cy={920 + Math.sin(i) * 20} r={8} fill="#fff" opacity={f > d * 0.5 ? 0 : 0.8} />
    ))}
    {/* satellite */}
    <g transform={`translate(${380 + Math.sin(f / 30) * 20} 160)`}>
      <rect x={-30} y={-24} width={60} height={48} rx={6} fill="#d9dde2" />
      <rect x={-150} y={-18} width={110} height={36} fill="#4f7fc9" />
      <rect x={40} y={-18} width={110} height={36} fill="#4f7fc9" />
    </g>
    {/* server rack */}
    <g transform="translate(1450 180)">
      <rect x={-110} y={-120} width={220} height={260} rx={10} fill="#2b2838" />
      {Array.from({ length: 6 }).map((_, i) => (
        <g key={i}>
          <rect x={-90} y={-100 + i * 40} width={180} height={30} rx={4} fill="#3d3a50" />
          <circle cx={70} cy={-85 + i * 40} r={5} fill={f > d * 0.5 ? '#ff4d4d' : Math.floor(f / 3 + i) % 2 ? '#5fd37a' : '#1d4a2a'} />
        </g>
      ))}
    </g>
    <text x={960} y={1010} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={26} fill="#f0b63a" letterSpacing={3}>UNDERSEA CABLE</text>
    <Question x={380} y={110} f={f} start={d * 0.35} s={0.8} />
    <Question x={1450} y={40} f={f} start={d * 0.42} s={0.8} />
    <Question x={960} y={820} f={f} start={d * 0.49} s={0.8} />
    <BigText x={960} y={600} text="NOT ANSWERING" frame={f} start={d * 0.62} size={86} color="#ff6b5a" />
    {f > d * 0.8 && <BigText x={960} y={700} text="RESTART: FAILED" frame={f} start={d * 0.8} size={44} color="#cfc8e0" />}
  </g>
);

// ---------------------------------------------------------------- s07 coffee shop
export const Coffee: React.FC<SceneProps> = ({ f, d }) => {
  const declined = f > d * 0.4;
  return (
    <g>
      <Room wall="#8a5a4a" floor="#4a3428" />
      <rect x={200} y={180} width={540} height={150} rx={10} fill="#2b2028" />
      <text x={470} y={240} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={42} fill="#f2e3b3">COFFEE</text>
      <text x={470} y={295} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={30} fill="#ff8a6a">CARD ONLY ✦</text>
      <rect x={1200} y={640} width={700} height={200} fill="#5b3a2a" />
      <rect x={1180} y={620} width={740} height={30} fill="#7a5236" />
      <rect x={1300} y={560} width={110} height={70} rx={8} fill="#2b2838" />
      <rect x={1312} y={572} width={86} height={34} rx={4} fill={declined ? '#ff4d4d' : '#7fd3ff'} />
      <Woman seed={5} x={1650} y={620} frame={f} scale={0.7} facing={-1} shirt="#f2efe8" />
      <Hero x={1100} y={900} frame={f} scale={0.8} arms="forward" eyes={declined ? 'wide' : 'normal'} mouth={declined ? 'o' : 'smile'} />
      <Crowd frame={f} count={6} x0={160} x1={880} y={930} rows={1} scale={0.7} seed={3} eyes={declined ? 'wide' : 'normal'} mouth={declined ? 'o' : 'smile'} />
      {declined &&
        [0, 1, 2, 3, 4].map((i) => {
          const st = d * 0.4 + i * 6;
          const k = ease(f, st, st + 8);
          return (
            <g key={i} opacity={k} transform={`translate(${1350 - i * 240} ${520 - (i % 2) * 60}) scale(${0.6 + 0.4 * k})`}>
              <rect x={-130} y={-36} width={260} height={64} rx={12} fill="#ff4d4d" />
              <text x={0} y={10} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#fff">DECLINED</text>
            </g>
          );
        })}
      <Badge x={1700} y={100} title="CASH IN WALLET" value="$23" frame={f} start={d * 0.65} color="#5fd37a" />
    </g>
  );
};

// ---------------------------------------------------------------- s08 money
export const Money: React.FC<SceneProps> = ({ f, d }) => {
  const dissolve = ease(f, d * 0.6, d * 0.95);
  return (
    <g>
      <rect width={W} height={H} fill="#24213b" />
      <Ground y={860} color="#2f2b48" />
      {/* cash: small pile */}
      {Array.from({ length: 6 }).map((_, i) => (
        <rect key={i} x={330} y={830 - i * 22} width={200} height={20} rx={4} fill={i % 2 ? '#7fbf7a' : '#6aab66'} />
      ))}
      <text x={430} y={940} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={50} fill="#7fbf7a">10%</text>
      <text x={430} y={990} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={24} fill="#cfc8e0">PAPER CASH</text>
      {/* digital: big pile of digits */}
      {Array.from({ length: 140 }).map((_, i) => {
        const row = Math.floor(i / 14);
        const col = i % 14;
        const x = 900 + col * 60 + (row % 2) * 30;
        const y = 840 - row * 60;
        const w = 14 - row;
        if (col >= w + 2) return null;
        const k = ease(f, (i / 140) * d * 0.35, (i / 140) * d * 0.35 + 10);
        const gone = rnd(i) < dissolve;
        return (
          <text key={i} x={x} y={y - (gone ? dissolve * 200 * rnd(i + 1) : 0)} fontFamily={FONT} fontWeight={900} fontSize={46} fill="#7fd3ff" opacity={k * (gone ? 1 - dissolve : 0.9)}>
            {rnd(i + 5) > 0.5 ? '1' : '0'}
          </text>
        );
      })}
      <text x={1290} y={940} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={50} fill="#7fd3ff">90%</text>
      <text x={1290} y={990} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={24} fill="#cfc8e0">JUST NUMBERS IN A COMPUTER</text>
      <BigText x={960} y={140} text="WHERE IS YOUR MONEY?" frame={f} start={4} size={70} color="#f0b63a" />
      {dissolve > 0.2 && <WifiOff x={1290} y={420} s={1.4} />}
    </g>
  );
};

// ---------------------------------------------------------------- s09 bank line
export const BankLine: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={P.day} id="bankSky" />
    <Buildings y={620} color="#8a9aa8" seed={4} lit={0} h={0.7} />
    <rect x={1240} y={260} width={560} height={420} fill="#e2d8c4" />
    {[0, 1, 2, 3].map((i) => (
      <rect key={i} x={1270 + i * 135} y={330} width={36} height={300} fill="#f2efe8" />
    ))}
    <path d="M 1220 260 L 1520 160 L 1820 260 Z" fill="#cfc3aa" />
    <text x={1520} y={240} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#5a4a3a">BANK</text>
    <Ground y={680} color="#9c9486" line="#b5ad9e" />
    <ATM x={1100} y={900} s={0.8} empty={f > d * 0.2} />
    {/* snake line: three rows */}
    {[0, 1, 2].map((r) => (
      <Crowd key={r} frame={f} count={13} x0={-100 + r * 40} x1={1000} y={1060 - r * 110} rows={1} scale={0.48 - r * 0.04} seed={r * 7 + 2} facing={r % 2 ? -1 : 1} walk={0} mouth={r === 0 ? 'sad' : 'flat'} dx={Math.sin(f / 30 + r) * 6} />
    ))}
    <BigText x={560} y={170} text="TWICE AROUND THE BLOCK" frame={f} start={d * 0.5} size={56} color="#fff" />
    <Badge x={1600} y={90} title="HOUR" value="5" frame={f} start={4} />
  </g>
);

// ---------------------------------------------------------------- s10 airport
export const Airport: React.FC<SceneProps> = ({ f, d }) => {
  const rows = ['LONDON', 'TOKYO', 'NEW YORK', 'DUBAI', 'PARIS', 'SYDNEY'];
  return (
    <g>
      <Room wall="#3f5a6e" floor="#565a66" />
      <rect x={0} y={150} width={W} height={20} fill="#2a3a48" />
      <Plane x={1500} y={600} s={0.5} />
      <rect x={1100} y={420} width={800} height={10} fill="#2a3a48" />
      <rect x={240} y={180} width={760} height={470} rx={12} fill="#151a24" />
      <text x={620} y={232} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={30} fill="#f0b63a" letterSpacing={4}>DEPARTURES</text>
      {rows.map((r, i) => {
        const flip = f > 10 + i * 7;
        return (
          <g key={r}>
            <text x={280} y={300 + i * 60} fontFamily="monospace" fontWeight={700} fontSize={32} fill="#f2efe8">{r}</text>
            <rect x={680} y={270 + i * 60} width={290} height={42} rx={4} fill={flip ? '#3a1414' : '#14321e'} />
            <text x={825} y={302 + i * 60} textAnchor="middle" fontFamily="monospace" fontWeight={800} fontSize={28} fill={flip ? '#ff5a4a' : '#5fd37a'}>
              {flip ? 'CANCELLED' : 'ON TIME'}
            </text>
          </g>
        );
      })}
      <Crowd frame={f} count={10} x0={150} x1={1800} y={1000} rows={2} scale={0.55} seed={9} mouth="sad" />
      {[300, 700, 1300].map((x, i) => (
        <rect key={i} x={x} y={930} width={70} height={60} rx={8} fill={['#c95f7d', '#4fa3a5', '#f0b63a'][i]} />
      ))}
      <Counter x={1500} y={90} title="FLIGHTS GROUNDED" from={0} to={100000} frame={f} start={d * 0.3} dur={d * 0.5} suffix="+" />
    </g>
  );
};

// ---------------------------------------------------------------- s11 2024 outage
export const Outage2024: React.FC<SceneProps> = ({ f, d }) => {
  const forever = f > d * 0.72;
  return (
    <g>
      <rect width={W} height={H} fill={forever ? '#14121f' : '#1c2238'} />
      {!forever && (
        <g>
          {Array.from({ length: 24 }).map((_, i) => {
            const x = 220 + (i % 8) * 200;
            const y = 300 + Math.floor(i / 8) * 190;
            const k = ease(f, i * 1.5, i * 1.5 + 8);
            return (
              <g key={i} opacity={k}>
                <rect x={x - 80} y={y - 60} width={160} height={110} rx={8} fill="#1b1a24" />
                <rect x={x - 70} y={y - 50} width={140} height={90} fill="#2a58c9" />
                <text x={x - 55} y={y - 5} fontFamily={FONT} fontWeight={900} fontSize={34} fill="#fff">:(</text>
                <rect x={x - 6} y={y + 50} width={12} height={20} fill="#1b1a24" />
              </g>
            );
          })}
          <Badge x={480} y={120} title="YEAR" value="2024" frame={f} start={2} color="#7fd3ff" />
          <Counter x={1440} y={120} title="COMPUTERS FROZEN" from={0} to={8500000} frame={f} start={6} dur={d * 0.35} color="#7fd3ff" />
          <BigText x={960} y={950} text="A FEW HOURS" frame={f} start={d * 0.55} size={70} color="#f0b63a" />
        </g>
      )}
      {forever && <BigText x={960} y={600} text="THIS IS FOREVER." frame={f} start={d * 0.72} size={130} color="#ff5a4a" />}
    </g>
  );
};

// ---------------------------------------------------------------- s12 / s13 radio
export const RadioRoom: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#3b3152" floor="#4a3428" />
    <Window x={1350} y={220} w={280} h={300} sky="#25204a" moon />
    <Lamp x={700} y={260} />
    <Table x={500} y={880} w={420} />
    <Radio x={720} y={760} s={0.9} f={f} waves={f > d * 0.4} />
    <Hero x={1150} y={900} frame={f} scale={0.8} facing={-1} eyes="normal" mouth={f > d * 0.4 ? 'o' : 'smile'} look={-1} />
    {f < d * 0.4 &&
      Array.from({ length: 10 }).map((_, i) => (
        <circle key={i} cx={620 + rnd(i) * 200} cy={640 - ((f * 2 + i * 20) % 120)} r={4} fill="#d9c79c" opacity={0.6} />
      ))}
    <BigText x={960} y={160} text="THE RADIO" frame={f} start={d * 0.5} size={70} color="#f0b63a" />
  </g>
);

export const RadioTalk: React.FC<SceneProps> = ({ f, d }) => {
  const b = ease(f, d * 0.45, d * 0.55);
  return (
    <g>
      <rect width={W} height={H} fill="#2e2742" />
      <circle cx={700} cy={600} r={380} fill="#ffe08a" opacity={0.06} />
      <Radio x={640} y={780} s={1.8} f={f} />
      {[0, 1, 2].map((i) => (
        <text key={i} x={1000 + i * 70} y={420 - i * 40} fontFamily={FONT} fontWeight={900} fontSize={60} fill="#ffe08a" opacity={0.5 + 0.5 * Math.sin(f / 5 + i)}>
          ♪
        </text>
      ))}
      <SpeechBubble x={1420} y={460} w={620} h={360} tail={-1} k={b}>
        <g transform="translate(-140 -30)">
          <path d="M -60 -40 q 30 -40 60 0 l -15 15 q -15 -10 -30 0 z" fill="#2b2838" />
          <rect x={-55} y={-20} width={30} height={90} rx={12} fill="#2b2838" transform="rotate(-25)" />
        </g>
        <WifiOff x={110} y={-40} s={0.9} color="#2b2838" />
        <text x={0} y={130} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#d9452b">PLEASE STOP CALLING</text>
      </SpeechBubble>
      <BigText x={960} y={140} text="STAY HOME. STAY CALM." frame={f} start={6} size={64} color="#fff" />
    </g>
  );
};

// ---------------------------------------------------------------- s14 trucks
export const Trucks: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={['#7fb6c9', '#cfd6c8', '#f1dcc0']} id="trSky" />
    <Ground y={620} color="#8c8478" line="#a39b8e" />
    {[0, 1, 2].map((i) => (
      <Car key={i} x={420 + i * 560} y={760 + (i % 2) * 40} truck s={1.05} color={['#e8673a', '#4fa3a5', '#c95f7d'][i]} />
    ))}
    {[0, 1, 2].map((i) => {
      const x = 330 + i * 560;
      const [hx, hy] = hand(x, 1030, 0.62, 1);
      return (
        <g key={i}>
          <Person x={x} y={1030} frame={f} scale={0.62} arms="hold" cap="#f0b63a" shirt="#4f7fc9" phase={i} mouth="flat" eyes={i === 1 ? 'wide' : 'normal'} />
          <rect x={hx - 30} y={hy - 50} width={60} height={44} rx={6} fill="#2b2838" />
          <text x={hx} y={hy - 22} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={10} fill="#ff6b5a">NO CONNECTION</text>
          <Question x={x} y={hy - 240} f={f} start={d * 0.3 + i * 5} s={0.6} />
        </g>
      );
    })}
    <Badge x={960} y={90} title="DAYS OFFLINE" value="2" frame={f} start={4} />
    <BigText x={960} y={300} text="WHERE TO?" frame={f} start={d * 0.55} size={80} color="#fff" />
  </g>
);

// ---------------------------------------------------------------- s15 warehouse / orders
export const Orders: React.FC<SceneProps> = ({ f, d }) => {
  const cut = d * 0.6;
  return (
    <g>
      <rect width={W} height={H} fill="#1d1b33" />
      {Array.from({ length: 50 }).map((_, i) => (
        <circle key={i} cx={rnd(i) * W} cy={rnd(i + 3) * 400} r={1.5} fill="#fff" opacity={0.5} />
      ))}
      {/* store */}
      <g transform="translate(360 760)">
        <rect x={-200} y={-260} width={400} height={260} fill="#d9c7a8" />
        <rect x={-200} y={-300} width={400} height={50} fill="#e8673a" />
        <text x={0} y={-265} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#fff">STORE</text>
        <rect x={-150} y={-200} width={300} height={200} fill="#2b2838" />
      </g>
      {/* warehouse */}
      <g transform="translate(1560 760)">
        <path d="M -240 0 L -240 -230 L 0 -330 L 240 -230 L 240 0 Z" fill="#7a8a9a" />
        <rect x={-120} y={-170} width={240} height={170} fill="#3b4652" />
        <text x={0} y={-250} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={30} fill="#fff">WAREHOUSE</text>
      </g>
      <Ground y={760} color="#2a2740" />
      {/* order dots */}
      {Array.from({ length: 12 }).map((_, i) => {
        const t = ((f / 40 + i / 12) % 1);
        const x = 560 + t * 760;
        const y = 380 - Math.sin(t * Math.PI) * 180;
        const before = f < cut || x < 560 + ((f - cut) * 0) + 380;
        return (
          <g key={i} opacity={f < cut ? 1 : Math.max(0, 1 - (f - cut) / 10)}>
            <rect x={x - 22} y={y - 14} width={44} height={28} rx={4} fill="#f2efe8" opacity={before ? 1 : 0} />
          </g>
        );
      })}
      <path d="M 560 380 Q 940 20 1320 380" stroke="#7fd3ff" strokeDasharray="14 14" strokeWidth={5} fill="none" opacity={f < cut ? 0.7 : 0.15} />
      {f >= cut && <text x={940} y={240} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={110} fill="#ff4d4d">✕</text>}
      <BigText x={960} y={950} text={f < cut ? 'ORDERS: EVERY NIGHT' : 'LAST NIGHT: NOTHING'} frame={f} start={4} size={60} color={f < cut ? '#7fd3ff' : '#ff6b5a'} />
    </g>
  );
};

// ---------------------------------------------------------------- s16 supermarket
export const EmptyShelves: React.FC<SceneProps> = ({ f, d }) => {
  const fill = 1 - ease(f, 6, d * 0.6);
  const tug = Math.sin(f / 3) * 14;
  return (
    <g>
      <Room wall="#cfd6d2" floor="#9aa0a3" />
      <Shelf x={120} y={840} w={780} fill={fill} seed={1} />
      <Shelf x={1020} y={840} w={780} fill={fill * 0.8} seed={2} />
      {f > d * 0.55 && (
        <g>
          <Woman seed={12} x={800} y={1000} frame={f} scale={0.75} arms="forward" eyes="angry" mouth="grin" />
          <Person x={1120} y={1000} frame={f} scale={0.75} facing={-1} arms="forward" hair="bob" shirt="#4f7fc9" eyes="angry" mouth="grin" />
          <Bread x={960 + tug} y={830} s={1.1} rot={tug} />
        </g>
      )}
      <Badge x={600} y={90} title="DAYS OFFLINE" value="3" frame={f} start={4} />
      <Badge x={1320} y={90} title="SHELVES" value={`${Math.round(fill * 100)}%`} frame={f} start={4} color="#ff5a4a" />
    </g>
  );
};

// ---------------------------------------------------------------- s17 quiet
export const Quiet: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={['#2b3560', '#6a5a8a', '#e8a27a']} id="qSky" />
    <Buildings y={760} color="#3a3557" seed={5} lit={0.05} />
    <Ground y={760} color="#3f3a55" />
    <Hero x={960} y={980} frame={f} scale={0.7} eyes="normal" look={0} mouth="flat" />
    {Array.from({ length: 6 }).map((_, i) => (
      <circle key={i} cx={300 + i * 260 + Math.sin(f / 30 + i) * 20} cy={300 + Math.cos(f / 25 + i) * 20} r={3} fill="#ffe08a" opacity={0.6} />
    ))}
    <BigText x={960} y={300} text="..." frame={f} start={d * 0.3} size={120} color="#fff" />
    <Fade k={1 - ease(f, 0, 12)} />
  </g>
);
