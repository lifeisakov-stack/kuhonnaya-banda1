import React from 'react';
import { interpolate } from 'remotion';
import { Hero, Person, Woman, rnd } from '../lib/Person';
import { Crowd } from '../lib/Crowd';
import {
  W, H, P, FONT, clamp, ease, Sky, Moon, Buildings, Ground, StreetLamp, Room, Window, Bed, Lamp, TV, Badge, BigText, Counter,
  Globe, Car, Plane, Spot, Table, Door, Plant,
} from '../lib/World';

export type SceneProps = { f: number; d: number };

// ---------------------------------------------------------------- s01 / s38 chase
export const Chase: React.FC<SceneProps & { turn?: boolean }> = ({ f, d, turn }) => {
  const scroll = f * 9;
  const turnK = turn ? ease(f, d * 0.05, d * 0.3) : 1;
  const running = !turn || f > d * 0.35;
  return (
    <g>
      <Sky colors={P.nightSky} id="chaseSky" stars frame={f} />
      <Moon x={1500} y={170} />
      <g transform={`translate(${-(scroll * 0.2) % 600} 0)`}>
        <Buildings y={720} color="#2d2747" seed={3} lit={0.25} />
        <g transform="translate(600 0)">
          <Buildings y={720} color="#2d2747" seed={3} lit={0.25} />
        </g>
      </g>
      <g transform={`translate(${running ? -(scroll * 0.6) % 700 : 0} 0)`}>
        <Buildings y={800} color="#3b3157" seed={8} lit={0.45} h={0.8} />
        <g transform="translate(700 0)">
          <Buildings y={800} color="#3b3157" seed={8} lit={0.45} h={0.8} />
        </g>
      </g>
      <Ground y={800} color="#4a3f5e" line="#5a4e70" />
      <rect x={0} y={900} width={W} height={180} fill="#3e3550" />
      {[0, 1, 2, 3].map((i) => (
        <StreetLamp key={i} x={((i * 620 - (running ? scroll : 0)) % 2480 + 2480) % 2480 - 300} y={800} />
      ))}
      <Crowd
        frame={f}
        count={42}
        x0={-260}
        x1={running ? 950 : 1200}
        y={960}
        rows={4}
        scale={0.62}
        run={running}
        walk={running ? 1 : 0}
        arms={running ? 'forward' : 'down'}
        eyes={turn && !running ? 'wide' : 'hearts'}
        mouth={running ? 'grin' : 'o'}
        dx={running ? Math.sin(f / 15) * 20 : 0}
        seed={5}
        depth={34}
      />
      <Hero
        x={running ? 1330 + Math.sin(f / 9) * 25 : 1450}
        y={960}
        frame={f}
        scale={0.72}
        run={running}
        walk={running ? 1 : 0}
        arms={running ? 'bat' : 'down'}
        eyes="wide"
        mouth="o"
        look={turn && !running ? -1 : 1}
        facing={running ? 1 : -1}
      />
      {turn && !running && f > d * 0.1 && (
        <>
          <text x={1460} y={700} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={70} fill="#fff" opacity={turnK}>!</text>
        </>
      )}
      <Badge x={960} y={130} title="STILL BEHIND YOU" value="2,000" frame={f} start={turn ? d * 0.4 : 6} />
    </g>
  );
};

// ---------------------------------------------------------------- s02 rewind
export const Rewind: React.FC<SceneProps> = ({ f, d }) => {
  const ang = -f * 24;
  return (
    <g>
      <rect width={W} height={H} fill="#1e1b30" />
      {Array.from({ length: 14 }).map((_, i) => (
        <rect key={i} x={0} y={((i * 90 + f * 30) % 1200) - 60} width={W} height={6} fill="#fff" opacity={0.05} />
      ))}
      <g transform="translate(960 520)">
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
      <rect width={W} height={H} fill="#8a6cff" opacity={0.08 + 0.05 * Math.sin(f)} />
    </g>
  );
};

// ---------------------------------------------------------------- bedroom
const Bedroom: React.FC<{ f: number; day?: boolean; children?: React.ReactNode }> = ({ f, day = true, children }) => (
  <g>
    <Room wall={day ? '#4d7c78' : '#2f4b55'} floor="#6b4a3a" />
    <Window x={1180} y={210} w={300} h={300} sky={day ? '#a8d4e6' : '#1d2246'} moon={!day} />
    <rect x={250} y={250} width={150} height={110} fill="#d9c79c" />
    <rect x={262} y={262} width={126} height={86} fill="#e08b5a" />
    <circle cx={325} cy={300} r={22} fill="#f2d16b" />
    <rect x={1620} y={640} width={150} height={190} rx={6} fill="#5b3a2a" />
    <rect x={1660} y={600} width={70} height={40} rx={6} fill="#2a2638" />
    <text x={1695} y={630} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={22} fill="#ff6b4a">7:12</text>
    {children}
  </g>
);

const InBed: React.FC<{ f: number; x: number; y: number; eyes?: 'closed' | 'normal' | 'wide'; snore?: boolean }> = ({ f, x, y, eyes = 'closed', snore }) => (
  <g>
    <Bed x={x} y={y} />
    <g transform={`translate(${x + 90} ${y - 90})`}>
      <polygon points="-30,-6 -50,-34 -12,-24 0,-50 12,-24 50,-34 30,-6" fill="#15131c" transform="rotate(-90) translate(-6 -38)" />
      <circle r={40} fill="#15131c" />
      {eyes === 'closed' ? (
        <>
          <path d="M 2 -16 q 8 6 16 0" stroke="#fff" strokeWidth={4} fill="none" />
          <path d="M 2 12 q 8 6 16 0" stroke="#fff" strokeWidth={4} fill="none" />
        </>
      ) : (
        <>
          <ellipse cx={10} cy={-14} rx={10} ry={11} fill="#fff" />
          <ellipse cx={10} cy={14} rx={10} ry={11} fill="#fff" />
          <circle cx={14} cy={-14} r={4} fill="#15131c" />
          <circle cx={14} cy={14} r={4} fill="#15131c" />
        </>
      )}
    </g>
    {snore &&
      [0, 1, 2].map((i) => {
        const k = ((f + i * 20) % 60) / 60;
        return (
          <text key={i} x={x + 120 + k * 120} y={y - 150 - k * 140} fontFamily={FONT} fontWeight={900} fontSize={40 + k * 30} fill="#fff" opacity={1 - k}>
            Z
          </text>
        );
      })}
  </g>
);

export const Wake: React.FC<SceneProps> = ({ f, d }) => {
  const up = f > d * 0.32;
  return (
    <Bedroom f={f}>
      {!up ? (
        <InBed f={f} x={420} y={840} eyes={f > d * 0.15 ? 'normal' : 'closed'} />
      ) : (
        <>
          <Bed x={420} y={840} />
          <Hero x={1000} y={900} frame={f} arms={f < d * 0.55 ? 'up' : 'hold'} holding={f < d * 0.55 ? 'none' : 'phone'} mouth={f < d * 0.55 ? 'o' : 'flat'} eyes={f > d * 0.7 ? 'wide' : 'normal'} look={f > d * 0.7 ? 1 : 0} />
        </>
      )}
      <Badge x={960} y={110} title="TUESDAY" value="7:12 AM" frame={f} start={4} />
      {f > d * 0.7 && <text x={1330} y={330} fontFamily={FONT} fontWeight={900} fontSize={80} fill="#fff" opacity={ease(f, d * 0.7, d * 0.75)}>?</text>}
    </Bedroom>
  );
};

// ---------------------------------------------------------------- globe vanish
export const GlobeVanish: React.FC<SceneProps> = ({ f, d }) => {
  const n = 28;
  return (
    <g>
      <Sky colors={['#0f1030', '#1b1d4a', '#2a2350']} id="space" stars frame={f} />
      <Globe x={960} y={560} r={300} frame={f} id="gv" />
      {Array.from({ length: n }).map((_, i) => {
        const a = (i / n) * Math.PI * 2 + f / 200;
        const vanishAt = d * 0.15 + (i / n) * d * 0.55;
        const k = 1 - ease(f, vanishAt, vanishAt + 8);
        const last = i === 0;
        const op = last ? 1 : k;
        if (op <= 0) return null;
        const px = 960 + Math.cos(a) * 380;
        const py = 560 + Math.sin(a) * 380;
        return (
          <g key={i} opacity={op} transform={`translate(${px} ${py}) rotate(${(a * 180) / Math.PI + 90})`}>
            <Person x={0} y={40} frame={f} scale={0.22} shirt={last ? '#d9452b' : '#d9d4c8'} hair={last ? 'spiky' : 'none'} phase={i} />
            {!last && k < 1 && <circle r={40 * (1 - k)} fill="#fff" opacity={k} />}
          </g>
        );
      })}
      <Counter x={960} y={120} title="MEN ON EARTH" from={4000000000} to={1} frame={f} start={d * 0.12} dur={d * 0.65} />
    </g>
  );
};

// ---------------------------------------------------------------- wedding
export const Wedding: React.FC<SceneProps> = ({ f, d }) => {
  const turned = f > d * 0.35;
  return (
    <g>
      <rect width={W} height={H} fill="#5b3e5e" />
      <path d={`M 0 0 L ${W} 0 L ${W} 160 Q ${W / 2} 220 0 160 Z`} fill="#7b4b6a" />
      {Array.from({ length: 12 }).map((_, i) => (
        <path key={i} d={`M ${i * 170} 0 q 85 120 170 0`} fill="none" stroke="#f2b7c6" strokeWidth={6} opacity={0.6} />
      ))}
      <Ground y={840} color="#8a5a4a" />
      <rect x={800} y={840} width={320} height={260} fill="#c9475a" />
      <g>
        <path d="M 720 840 L 720 420 Q 960 220 1200 420 L 1200 840" fill="none" stroke="#f4efe6" strokeWidth={26} />
        {Array.from({ length: 16 }).map((_, i) => {
          const a = Math.PI + (i / 15) * Math.PI;
          return <circle key={i} cx={960 + Math.cos(a) * 250} cy={470 + Math.sin(a) * 200} r={20} fill={i % 2 ? '#f29bb0' : '#fff'} />;
        })}
      </g>
      <Table x={1300} y={840} w={260} color="#f4efe6" />
      <rect x={1370} y={600} width={120} height={60} fill="#fff" />
      <rect x={1385} y={545} width={90} height={55} fill="#fbe9ee" />
      <rect x={1400} y={500} width={60} height={45} fill="#fff" />
      <Crowd frame={f} count={10} x0={100} x1={640} y={1030} rows={2} scale={0.55} seed={9} eyes={turned ? 'wide' : 'normal'} mouth={turned ? 'o' : 'smile'} />
      <Woman seed={2} x={880} y={860} frame={f} shirt="#ffffff" hair="long" dress facing={turned ? 1 : -1} eyes={turned ? 'wide' : 'normal'} mouth={turned ? 'o' : 'smile'} arms={turned ? 'up' : 'hold'} />
      {/* veil */}
      <path d="M 870 660 Q 830 720 840 800 L 900 800 Q 890 720 890 660 Z" fill="#fff" opacity={0.6} transform="translate(-10 0)" />
      {/* empty tux */}
      <g transform="translate(1050 860)">
        <path d="M -40 0 L -30 -30 L 70 -30 L 80 0 Z" fill="#15131c" />
        <path d="M 0 -30 L 20 -14 L 40 -30 Z" fill="#fff" />
        <path d="M 14 -30 L 20 -22 L 26 -30 Z" fill="#c9475a" />
        <rect x={80} y={-10} width={90} height={10} rx={5} fill="#15131c" />
      </g>
      <Badge x={960} y={110} title="CHICAGO, USA" frame={f} start={4} />
      {turned && <Badge x={1060} y={720} title="GROOM: MISSING" frame={f} start={d * 0.45} color="#e2453a" />}
    </g>
  );
};

// ---------------------------------------------------------------- highway
export const Highway: React.FC<SceneProps> = ({ f }) => (
  <g>
    <Sky colors={P.dusk} id="hwSky" />
    <circle cx={1500} cy={560} r={120} fill="#ffd39a" opacity={0.6} />
    <path d="M 0 640 Q 300 560 600 620 T 1200 600 T 1920 610 L 1920 700 L 0 700 Z" fill="#6a4a6e" />
    <Ground y={680} color="#b07a5a" />
    <rect y={760} width={W} height={180} fill="#3c3446" />
    {Array.from({ length: 12 }).map((_, i) => (
      <rect key={i} x={((i * 220 - f * 14) % 2640 + 2640) % 2640 - 300} y={846} width={110} height={10} fill="#f2e3a8" />
    ))}
    <g transform="translate(1500 680)">
      <rect x={-6} y={-200} width={12} height={200} fill="#2a2638" />
      <rect x={-130} y={-320} width={260} height={130} rx={8} fill="#3f8a5a" stroke="#fff" strokeWidth={5} />
      <text x={0} y={-262} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#fff">DRIVE SAFE</text>
      <text x={0} y={-220} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={22} fill="#fff">NEXT EXIT 2 MI</text>
    </g>
    <Car x={((f * 7) % 2600) - 400} y={850} truck color="#d9a441" />
    <Car x={((f * 10 + 1300) % 2600) - 400} y={920} color="#4fa3a5" />
    <Car x={((f * 5 + 700) % 2600) - 400} y={800} truck color="#c95f7d" s={0.8} />
    <Badge x={960} y={110} title="DRIVERS ON BOARD" value="0" frame={f} start={6} color="#e2453a" />
  </g>
);

// ---------------------------------------------------------------- plane
export const PlaneScene: React.FC<SceneProps> = ({ f, d }) => {
  const zoom = f > d * 0.55;
  const wob = Math.sin(f / 10) * 6 + (zoom ? 0 : 0);
  return (
    <g>
      <Sky colors={['#1b1d4a', '#3a2f5c', '#5a3f6b']} id="plSky" stars frame={f} />
      {Array.from({ length: 6 }).map((_, i) => (
        <ellipse key={i} cx={((i * 400 - f * 6) % 2400 + 2400) % 2400 - 200} cy={700 + (i % 3) * 120} rx={220} ry={50} fill="#fff" opacity={0.08} />
      ))}
      {!zoom ? (
        <Plane x={960 + Math.sin(f / 30) * 40} y={480 + Math.sin(f / 13) * 20} s={1.6} rot={wob} />
      ) : (
        <g>
          <rect x={300} y={200} width={1320} height={700} rx={60} fill="#e9e2d4" />
          <path d="M 460 260 L 1460 260 L 1380 560 L 540 560 Z" fill="#1f2b4a" />
          {Array.from({ length: 20 }).map((_, i) => (
            <circle key={i} cx={560 + rnd(i) * 800} cy={290 + rnd(i + 4) * 240} r={2} fill="#fff" />
          ))}
          <rect x={560} y={640} width={260} height={240} rx={30} fill="#3a3446" />
          <rect x={1100} y={640} width={260} height={240} rx={30} fill="#3a3446" />
          <rect x={700} y={580} width={520} height={60} rx={10} fill="#2a2638" />
          {Array.from({ length: 10 }).map((_, i) => (
            <circle key={i} cx={740 + i * 48} cy={610} r={9} fill={i % 3 ? '#7fd36b' : '#ff6b4a'} opacity={(f + i * 7) % 20 < 10 ? 1 : 0.3} />
          ))}
          <path d="M 660 760 l 30 0 m -15 -15 l 0 30" stroke="#fff" strokeWidth={0} />
          <Badge x={960} y={120} title="COCKPIT" value="EMPTY" frame={f} start={d * 0.58} color="#e2453a" />
        </g>
      )}
      {!zoom && <Badge x={960} y={110} title="ALTITUDE" value="30,000 FT" frame={f} start={4} />}
    </g>
  );
};

// ---------------------------------------------------------------- army base
export const ArmyBase: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <rect width={W} height={H} fill="#38423a" />
    <path d={`M 0 0 L ${W} 0 L ${W} 140 Q ${W / 2} 40 0 140 Z`} fill="#2b332d" />
    <Lamp x={560} y={240} />
    <Lamp x={1360} y={240} />
    <Ground y={820} color="#555046" />
    {Array.from({ length: 7 }).map((_, i) => {
      const x = 300 + i * 220;
      return (
        <g key={i} transform={`translate(${x} 860)`}>
          <path d="M -60 0 L -50 -30 L 60 -30 L 70 0 Z" fill="#5d6b44" />
          <path d="M -40 -30 Q 5 -90 50 -30 Z" fill="#4c5838" />
          <rect x={-46} y={-34} width={100} height={8} rx={4} fill="#3c4630" />
          <rect x={60} y={-8} width={50} height={14} rx={6} fill="#2a2620" />
        </g>
      );
    })}
    <rect x={720} y={260} width={480} height={240} rx={10} fill="#1d2420" />
    <rect x={740} y={280} width={440} height={200} fill="#203a2a" />
    <circle cx={960} cy={380} r={80} fill="none" stroke="#5fd36b" strokeWidth={3} opacity={0.6} />
    <line x1={960} y1={380} x2={960 + Math.cos(f / 8) * 80} y2={380 + Math.sin(f / 8) * 80} stroke="#5fd36b" strokeWidth={4} />
    <Counter x={960} y={110} title="SOLDIERS LEFT" from={100} to={10} suffix="%" frame={f} start={d * 0.45} dur={d * 0.3} color="#e2453a" />
  </g>
);

// ---------------------------------------------------------------- sleeping through
export const SleptThrough: React.FC<SceneProps> = ({ f }) => (
  <Bedroom f={f} day={false}>
    <InBed f={f} x={600} y={840} snore />
    <Badge x={960} y={110} title="MEANWHILE, YOU" frame={f} start={4} />
  </Bedroom>
);

// ---------------------------------------------------------------- TV news
export const News: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#3d4f6b" floor="#5a4033" />
    <rect x={560} y={760} width={800} height={80} fill="#5b3a2a" />
    <TV x={620} y={280} w={680} h={400}>
      <rect width={680} height={400} fill="#3b6ea5" />
      <rect y={0} width={680} height={400} fill="url(#newsG)" />
      <defs>
        <linearGradient id="newsG" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#5b8ec5" />
          <stop offset="1" stopColor="#24456e" />
        </linearGradient>
      </defs>
      <Woman seed={4} x={340} y={430} frame={f} scale={1.1} hair="bob" shirt="#e8673a" eyes="wide" mouth={f % 12 < 6 ? 'o' : 'flat'} />
      <rect x={0} y={300} width={680} height={80} fill="#c9302c" />
      <rect x={0} y={300} width={170} height={80} fill="#fff" />
      <text x={85} y={350} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={26} fill="#c9302c">BREAKING</text>
      <text x={430} y={354} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={38} fill="#fff">WHERE ARE THE MEN?</text>
      <text x={630} y={40} fontFamily={FONT} fontWeight={800} fontSize={22} fill="#fff" textAnchor="end">LIVE</text>
      <circle cx={560} cy={33} r={8} fill="#ff3b3b" opacity={f % 30 < 15 ? 1 : 0.2} />
    </TV>
    <Hero x={330} y={960} frame={f} scale={1.05} facing={1} eyes="wide" mouth="o" arms="hold" holding="none" look={1} />
    <Plant x={1600} y={840} s={1.2} />
    <Badge x={1640} y={150} title="CHANNELS" value={`${Math.min(500, Math.round(ease(f, 10, d * 0.8) * 500))}/500`} frame={f} start={6} />
  </g>
);

// ---------------------------------------------------------------- realization close-up
export const LastMan: React.FC<SceneProps> = ({ f, d }) => {
  const z = interpolate(f, [0, d], [1, 1.15], clamp);
  return (
    <g>
      <rect width={W} height={H} fill="#2a2240" />
      {Array.from({ length: 24 }).map((_, i) => (
        <path key={i} d={`M 960 560 L ${960 + Math.cos((i / 24) * Math.PI * 2) * 1400} ${560 + Math.sin((i / 24) * Math.PI * 2) * 1400} L ${960 + Math.cos(((i + 0.5) / 24) * Math.PI * 2) * 1400} ${560 + Math.sin(((i + 0.5) / 24) * Math.PI * 2) * 1400} Z`} fill="#3a2f5c" opacity={i % 2 ? 0.9 : 0} transform={`rotate(${f / 6} 960 560)`} />
      ))}
      <g transform={`translate(960 1300) scale(${3.2 * z}) translate(-960 -1080)`}>
        <Hero x={960} y={1080} frame={f} eyes="wide" mouth={f > d * 0.5 ? 'o' : 'flat'} look={0} />
      </g>
      <Badge x={960} y={120} title="MEN LEFT ON EARTH" value="1" frame={f} start={d * 0.45} color="#f5b82e" />
    </g>
  );
};

// ---------------------------------------------------------------- king
export const King: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#6b4a7a" floor="#7a4a3a" />
    <rect x={700} y={140} width={520} height={60} fill="#c9475a" />
    {Array.from({ length: 9 }).map((_, i) => (
      <path key={i} d={`M ${720 + i * 60} 200 l 30 50 l 30 -50 Z`} fill={i % 2 ? '#f5b82e' : '#e2453a'} />
    ))}
    {/* gifts and treasure */}
    {Array.from({ length: 10 }).map((_, i) => (
      <g key={i} transform={`translate(${250 + (i % 5) * 70 + (i > 4 ? 30 : 0)} ${840 - (i > 4 ? 70 : 0)})`}>
        <rect x={-30} y={-70} width={60} height={70} fill={['#e8673a', '#4fa3a5', '#c95f7d', '#7c6fd6', '#f5b82e'][i % 5]} />
        <rect x={-5} y={-70} width={10} height={70} fill="#fff" opacity={0.7} />
      </g>
    ))}
    {Array.from({ length: 22 }).map((_, i) => (
      <ellipse key={i} cx={1300 + (i % 8) * 50 + (i > 15 ? 50 : 0)} cy={840 - Math.floor(i / 8) * 26} rx={26} ry={13} fill="#f5b82e" stroke="#c98a12" strokeWidth={3} />
    ))}
    <rect x={820} y={640} width={280} height={200} rx={20} fill="#c9475a" />
    <rect x={800} y={460} width={320} height={200} rx={30} fill="#e2453a" />
    <Hero x={960} y={760} frame={f} crown={f > 8} arms="cheer" mouth="grin" eyes={f > d * 0.5 ? 'hearts' : 'normal'} />
    {Array.from({ length: 14 }).map((_, i) => {
      const k = ((f * 1.5 + i * 23) % 120) / 120;
      return <path key={i} d="M 0 -14 L 4 -4 L 14 0 L 4 4 L 0 14 L -4 4 L -14 0 L -4 -4 Z" fill="#ffe08a" transform={`translate(${300 + rnd(i) * 1300} ${200 + rnd(i + 8) * 500}) scale(${Math.sin(k * Math.PI) * 1.6})`} />;
    })}
    <Badge x={960} y={110} title="NEW TITLE" value="KING OF EARTH" frame={f} start={d * 0.3} color="#f5b82e" />
  </g>
);

// ---------------------------------------------------------------- reality kicks in
export const Reality: React.FC<SceneProps> = ({ f, d }) => {
  const fall = ease(f, 4, 22);
  return (
    <g>
      <rect width={W} height={H} fill="#2a2a33" />
      <Ground y={840} color="#3a3a44" />
      <Hero x={960} y={900} frame={f} mouth="sad" eyes="normal" look={0.6} />
      <g transform={`translate(${960 + fall * 120} ${640 + fall * 240}) rotate(${fall * 120})`}>
        <path d="M -32 22 L -36 -14 L -18 4 L 0 -22 L 18 4 L 36 -14 L 32 22 Z" fill="#9a8a5a" />
      </g>
      <BigText x={960} y={220} text="REALITY" frame={f} start={2} size={150} color="#e2453a" />
      <rect width={W} height={H} fill="#000" opacity={0.15 * Math.abs(Math.sin(f / 2)) * (f < 10 ? 1 : 0)} />
    </g>
  );
};
