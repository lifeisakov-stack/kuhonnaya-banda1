import React from 'react';
import { interpolate } from 'remotion';
import { Hero, Person, Woman, rnd } from '../lib/Person';
import { Crowd } from '../lib/Crowd';
import {
  W, H, P, FONT, ease, Sky, Sun, Moon, Buildings, Ground, StreetLamp, Room, Window, Bed, Lamp, Badge, BigText, Counter, Table, Plant, Globe,
} from '../lib/World';
import { hand, Linda, WifiOff, Bike, Envelope, BigPhone, Notif, Zzz, Pole, Steam, Fade, Question } from '../lib/Props';
import { Bedroom } from './A';
import type { SceneProps } from './A';

// ---------------------------------------------------------------- s34 courtyard
export const Courtyard: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={['#f0b88a', '#e8c8a0', '#c8dccc']} id="cySky" />
    <Buildings y={640} color="#a88a7a" seed={12} lit={0.1} h={0.7} />
    <Ground y={700} color="#7a9a5a" line="#8aaa6a" />
    {/* chess table */}
    <Table x={380} y={960} w={240} color="#8a6246" />
    {Array.from({ length: 16 }).map((_, i) => (
      <rect key={i} x={410 + (i % 4) * 45} y={820 - Math.floor(i / 4) * 0} width={45} height={14} fill={(i + Math.floor(i / 4)) % 2 ? '#f2efe8' : '#2b2838'} opacity={i < 4 ? 1 : 0} />
    ))}
    <Person x={300} y={990} frame={f} scale={0.65} old hair="grey" shirt="#7c6fd6" mouth="smile" />
    <Woman seed={8} x={720} y={990} frame={f} scale={0.65} facing={-1} mouth="grin" />
    {/* grill */}
    <g transform="translate(1350 960)">
      <rect x={-90} y={-140} width={180} height={40} rx={8} fill="#2b2838" />
      <rect x={-70} y={-100} width={12} height={100} fill="#2b2838" />
      <rect x={58} y={-100} width={12} height={100} fill="#2b2838" />
      {[-50, 0, 50].map((x) => (
        <ellipse key={x} cx={x} cy={-150} rx={20} ry={10} fill="#a8592e" />
      ))}
      <Steam x={0} y={-170} f={f} />
    </g>
    <Linda x={1560} y={990} frame={f} scale={0.65} facing={-1} arms="wave" mouth="grin" />
    <Person x={1150} y={1000} frame={f} scale={0.65} shirt="#e8673a" hair="afro" mouth="grin" />
    <BigText x={960} y={190} text="KIND OF... OKAY?" frame={f} start={d * 0.45} size={80} color="#fff" />
  </g>
);

// ---------------------------------------------------------------- s35 sleep & books
export const SleepBooks: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#3d4a6a" floor="#5b4334" />
    <Window x={1250} y={220} w={280} h={280} sky="#1d2246" moon />
    <Bed x={300} y={880} color="#4fa3a5" />
    <g transform="translate(390 790)">
      <circle r={40} fill="#15131c" />
      <path d="M -14 -8 q 8 6 16 0 M -14 12 q 8 6 16 0" stroke="#fff" strokeWidth={4} fill="none" />
    </g>
    <Zzz x={420} y={700} f={f} />
    {/* books stack */}
    {Array.from({ length: 6 }).map((_, i) => {
      const k = ease(f, d * 0.3 + i * 5, d * 0.3 + i * 5 + 8);
      return <rect key={i} x={980 - i * 3} y={850 - i * 34 - (1 - k) * 60} width={180} height={30} rx={4} fill={['#e8673a', '#4f7fc9', '#5fb36b', '#f0b63a', '#c95f7d', '#7c6fd6'][i]} opacity={k} />;
    })}
    <Badge x={1500} y={640} title="SLEEP" value="▲ 1.5 h" frame={f} start={10} color="#5fd37a" />
    <Badge x={1500} y={820} title="BOOKS FINISHED" value="6" frame={f} start={d * 0.45} color="#f0b63a" />
  </g>
);

// ---------------------------------------------------------------- s36 but
export const But: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={['#f0b88a', '#e8c8a0', '#c8dccc']} id="butSky" />
    <Ground y={700} color="#7a9a5a" />
    <Fade k={ease(f, 0, d * 0.6) * 0.85} color="#14121f" />
    <BigText x={960} y={580} text="BUT..." frame={f} start={d * 0.3} size={160} color="#ff6b5a" />
  </g>
);

// ---------------------------------------------------------------- s37 letter across the ocean
export const Letter: React.FC<SceneProps> = ({ f, d }) => {
  const t = ease(f, d * 0.3, d);
  return (
    <g>
      <rect width={W} height={H} fill="#1e2a48" />
      {Array.from({ length: 40 }).map((_, i) => (
        <circle key={i} cx={rnd(i) * W} cy={rnd(i + 2) * 420} r={1.5} fill="#fff" opacity={0.5} />
      ))}
      <rect y={620} width={W} height={460} fill="#22507a" />
      {Array.from({ length: 12 }).map((_, i) => (
        <path key={i} d={`M ${i * 170 + ((f * 1.5) % 170) - 170} ${700 + (i % 3) * 120} q 40 -18 80 0`} stroke="#4f7fa8" strokeWidth={5} fill="none" />
      ))}
      {/* house left */}
      <rect x={80} y={340} width={360} height={300} fill="#5a4a6a" />
      <rect x={180} y={420} width={160} height={160} fill="#ffd27a" />
      <Woman seed={90} x={260} y={600} frame={f} scale={0.55} mouth="sad" arms="hold" />
      {/* house far right */}
      <rect x={1640} y={480} width={200} height={160} fill="#4a3a5a" />
      <rect x={1700} y={520} width={80} height={80} fill="#ffd27a" opacity={0.6} />
      <Envelope x={interpolate(t, [0, 1], [380, 1700])} y={480 - Math.sin(t * Math.PI) * 160} s={0.7} rot={Math.sin(f / 10) * 10} />
      <Badge x={960} y={110} title="LETTER DELIVERY" value="3 WEEKS" frame={f} start={8} color="#7fd3ff" />
    </g>
  );
};

// ---------------------------------------------------------------- s38 science / factories
export const SlowScience: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#cfd6dc" floor="#8a9096" />
    <rect x={960} y={0} width={10} height={H} fill="#1c1a28" />
    {/* left: lab waiting by mailbox */}
    <g>
      <rect x={160} y={700} width={140} height={14} fill="#3b4652" />
      <rect x={180} y={580} width={100} height={120} rx={10} fill="#4f7fc9" />
      <rect x={225} y={700} width={10} height={140} fill="#3b4652" />
      <Person x={460} y={960} frame={f} scale={0.65} coat mouth="flat" look={-1} facing={-1} />
      <Woman seed={11} x={640} y={960} frame={f} scale={0.65} coat facing={-1} mouth="flat" look={-1} />
      <Zzz x={560} y={600} f={f} />
      <Badge x={480} y={180} title="RESEARCH" value="DAYS → MONTHS" frame={f} start={6} color="#7fd3ff" scale={0.85} />
    </g>
    {/* right: stopped conveyor */}
    <g>
      <rect x={1060} y={760} width={780} height={40} rx={20} fill="#3b4652" />
      {[0, 1, 2, 3, 4].map((i) => (
        <rect key={i} x={1110 + i * 150} y={690} width={80} height={70} fill="#c9935a" />
      ))}
      <rect x={1060} y={800} width={20} height={150} fill="#3b4652" />
      <rect x={1820} y={800} width={20} height={150} fill="#3b4652" />
      <Badge x={1450} y={180} title="FACTORY" value="STOPPED" frame={f} start={d * 0.45} color="#ff5a4a" scale={0.85} />
      {[0, 1, 2, 3, 4].map((i) => (
        <g key={i} opacity={ease(f, d * 0.5 + i * 3, d * 0.5 + i * 3 + 6)}>
          <circle cx={1150 + i * 150} cy={470} r={34} fill={['#d9452b', '#f0b63a', '#4f7fc9', '#5fb36b', '#7c6fd6'][i]} />
          <text x={1150 + i * 150} y={480} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={24} fill="#fff">✕</text>
        </g>
      ))}
    </g>
  </g>
);

// ---------------------------------------------------------------- s39 influencer & grandma
export const Influencer: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#e0b8c8" floor="#7a5a5a" />
    <g transform="translate(560 860)">
      <rect x={-6} y={-460} width={12} height={460} fill="#2b2838" />
      <circle cx={0} cy={-500} r={90} fill="none" stroke="#fff8e0" strokeWidth={24} />
      <circle cx={0} cy={-500} r={130} fill="#fff8e0" opacity={0.15} />
    </g>
    <Person x={780} y={960} frame={f} scale={0.85} shirt="#f0b63a" hair="spiky" arms={Math.floor(f / 20) % 2 ? 'wave' : 'point'} mouth={Math.floor(f / 5) % 2 ? 'o' : 'grin'} />
    <Woman seed={2} x={1250} y={960} frame={f} scale={0.8} facing={-1} old hair="grey" dress shirt="#7c6fd6" mouth="flat" />
    <Question x={1250} y={600} f={f} start={d * 0.45} />
    <Badge x={960} y={110} title="FOLLOWERS" value={fmtK(interpolate(f, [4, d * 0.4], [2400000, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }))} frame={f} start={2} color="#ff5a4a" />
    <BigText x={1100} y={360} text="'INFLUENCER'?" frame={f} start={d * 0.55} size={60} color="#2b2838" stroke={false} />
  </g>
);
const fmtK = (n: number) => Math.round(n).toLocaleString('en-US');

// ---------------------------------------------------------------- s40 rebuild lines
export const Rebuild: React.FC<SceneProps> = ({ f, d }) => {
  const k = ease(f, 6, d * 0.8);
  return (
    <g>
      <Sky colors={['#7fb6c9', '#b7d7d6', '#f1dcc0']} id="rbSky" />
      <Ground y={800} color="#7a8a5a" />
      {[0, 1, 2, 3].map((i) => (
        <Pole key={i} x={200 + i * 520} y={820} />
      ))}
      {[0, 1, 2].map((i) => {
        const x0 = 200 + i * 520;
        const vis = Math.min(1, Math.max(0, k * 3 - i));
        return <path key={i} d={`M ${x0} 380 Q ${x0 + 260} ${450} ${x0 + 520 * vis} 380`} stroke="#1c1a28" strokeWidth={5} fill="none" opacity={vis > 0 ? 1 : 0} />;
      })}
      <Person x={720} y={440} frame={f} scale={0.5} helmet="#f0b63a" shirt="#e8673a" arms="up" mouth="grin" bob={false} />
      <Woman seed={15} x={1300} y={1000} frame={f} scale={0.65} helmet="#f0b63a" arms="point" />
      <Badge x={960} y={90} title="DAYS OFFLINE" value="100" frame={f} start={2} />
      {['PHONE LINES', 'RADIO', 'TELEGRAPH'].map((t, i) => (
        <Badge key={t} x={420 + i * 540} y={240} title={`✓ ${t}`} frame={f} start={d * (0.3 + i * 0.12)} color="#5fd37a" scale={0.85} />
      ))}
    </g>
  );
};

// ---------------------------------------------------------------- s41 islands
export const Islands: React.FC<SceneProps> = ({ f, d }) => {
  const nodes = [
    [420, 380], [560, 460], [480, 560], [1250, 320], [1380, 420], [1500, 360], [900, 760], [1020, 820], [1400, 780],
  ];
  const groups = [[0, 1, 2], [3, 4, 5], [6, 7], [8]];
  return (
    <g>
      <rect width={W} height={H} fill="#16203a" />
      {Array.from({ length: 60 }).map((_, i) => (
        <circle key={i} cx={rnd(i) * W} cy={rnd(i + 4) * H} r={1.5} fill="#fff" opacity={0.3} />
      ))}
      {groups.map((g, gi) => {
        const k = ease(f, 6 + gi * 12, 18 + gi * 12);
        return (
          <g key={gi} opacity={k}>
            {g.map((a, i) => g.slice(i + 1).map((b) => <line key={`${a}-${b}`} x1={nodes[a][0]} y1={nodes[a][1]} x2={nodes[b][0]} y2={nodes[b][1]} stroke="#7fd3ff" strokeWidth={4} />))}
            {g.map((a) => (
              <g key={a}>
                <circle cx={nodes[a][0]} cy={nodes[a][1]} r={60} fill="#7fd3ff" opacity={0.12 + 0.05 * Math.sin(f / 10 + a)} />
                <circle cx={nodes[a][0]} cy={nodes[a][1]} r={16} fill="#7fd3ff" />
              </g>
            ))}
          </g>
        );
      })}
      <text x={480} y={680} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={26} fill="#cfe8ff">A TOWN</text>
      <text x={1380} y={250} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={26} fill="#cfe8ff">A UNIVERSITY</text>
      <BigText x={960} y={990} text="ISLANDS OF CONNECTION" frame={f} start={d * 0.45} size={66} color="#fff" />
    </g>
  );
};

// ---------------------------------------------------------------- s42 skills
export const Skills: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={['#f0b88a', '#e8c8a0', '#c8dccc']} id="skSky" />
    <Ground y={760} color="#7a9a5a" line="#8aaa6a" />
    <g transform="translate(820 1000)">
      <Bike x={0} y={0} s={1.3} f={f * 0.3} color="#e8673a" />
    </g>
    <Hero x={620} y={1000} frame={f} scale={0.75} arms="forward" mouth="grin" />
    <Linda x={1300} y={1000} frame={f} scale={0.75} facing={-1} arms="up" mouth="grin" />
    {f > d * 0.6 && <BigText x={1300} y={700} text="NICE!" frame={f} start={d * 0.6} size={50} color="#5fd37a" />}
    {['✓ READ A MAP', '✓ COOK WITHOUT VIDEO', '✓ FIX A BIKE CHAIN'].map((t, i) => (
      <Badge key={t} x={420 + i * 540} y={170} title={t} frame={f} start={6 + i * d * 0.15} color="#5fd37a" scale={0.85} />
    ))}
  </g>
);

// ---------------------------------------------------------------- s43 alarm again
export const Alarm365: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Bedroom f={f} clock="7:00">
      <g transform="translate(390 790)">
        <circle r={40} fill="#15131c" />
        <path d="M -14 -8 q 8 6 16 0 M -14 12 q 8 6 16 0" stroke="#fff" strokeWidth={4} fill="none" />
      </g>
      {Math.floor(f / 4) % 2 === 0 && <text x={1695} y={610} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#fff">BEEP</text>}
    </Bedroom>
    <Counter x={960} y={110} title="DAYS OFFLINE" from={300} to={365} frame={f} start={4} dur={d * 0.6} />
  </g>
);

// ---------------------------------------------------------------- s44 buzz
export const Buzz: React.FC<SceneProps> = ({ f }) => {
  const b = Math.sin(f * 3) * (Math.floor(f / 10) % 2 ? 10 : 2);
  return (
    <g>
      <rect width={W} height={H} fill="#3a2f4a" />
      <rect y={760} width={W} height={320} fill="#5b3a2a" />
      <g transform={`translate(${960 + b} 700) rotate(${b})`}>
        <rect x={-200} y={-80} width={400} height={160} rx={30} fill="#16151f" />
        <rect x={-180} y={-62} width={360} height={124} rx={20} fill="#7fd3ff" opacity={0.85} />
      </g>
      {[-1, 1].map((s) => (
        <g key={s}>
          {[0, 1, 2].map((i) => (
            <path key={i} d={`M ${960 + s * (240 + i * 30)} 650 q ${s * 20} 50 0 100`} stroke="#fff" strokeWidth={6} fill="none" opacity={0.5 + 0.5 * Math.sin(f + i)} />
          ))}
        </g>
      ))}
      <BigText x={960} y={300} text="BZZZ!" frame={f} start={2} size={150} color="#f0b63a" />
    </g>
  );
};

// ---------------------------------------------------------------- s46 notification avalanche
export const Avalanche: React.FC<SceneProps> = ({ f, d }) => {
  const n = Math.floor(ease(f, 4, d * 0.85) * 80);
  return (
    <g>
      <Room wall="#4d6f7c" floor="#6b4a3a" />
      <Hero x={960} y={940} frame={f} scale={0.8} arms="up" eyes="wide" mouth="o" />
      {Array.from({ length: n }).map((_, i) => {
        const x = 960 + (rnd(i) - 0.5) * 900;
        const fall = Math.min(1, (f - (4 + i * 0.5)) / 12);
        const stackY = 980 - Math.floor(i / 10) * 55;
        const y = interpolate(Math.max(0, fall), [0, 1], [-100, stackY]);
        return <Notif key={i} x={x} y={y} s={0.75} app={i} rot={(rnd(i + 3) - 0.5) * 30} />;
      })}
      <Counter x={960} y={100} title="NOTIFICATIONS" from={0} to={47000} frame={f} start={4} dur={d * 0.5} color="#ff5a4a" />
      <Badge x={1600} y={260} title="UNREAD EMAILS" value="300" frame={f} start={d * 0.4} color="#7fd3ff" scale={0.8} />
      <Badge x={330} y={260} title="FREE TRIAL" value="EXPIRED" frame={f} start={d * 0.65} color="#f0b63a" scale={0.8} />
    </g>
  );
};

// ---------------------------------------------------------------- s47 frozen scrolling
export const Frozen: React.FC<SceneProps> = ({ f }) => (
  <g>
    <rect width={W} height={H} fill="#1d1b33" />
    {[0, 1, 2].map((r) => (
      <g key={r}>
        {Array.from({ length: 9 }).map((_, i) => {
          const x = 160 + i * 200 + (r % 2) * 100;
          const y = 470 + r * 230;
          const s = 0.48 + r * 0.05;
          const [hx, hy] = hand(x, y, s, 1);
          return (
            <g key={i}>
              <circle cx={hx} cy={hy - 30} r={70} fill="#7fd3ff" opacity={0.08} />
              <Woman seed={r * 20 + i} x={x} y={y} frame={0} scale={s} arms="hold" holding="phone" mouth="flat" bob={false} />
            </g>
          );
        })}
      </g>
    ))}
    <Badge x={960} y={100} title="SCROLLING" value="PAUSED" frame={f} start={4} color="#7fd3ff" />
  </g>
);

// ---------------------------------------------------------------- s48 window to market
export const WindowView: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#3d4a6a" floor="#5b4334" />
    <rect x={520} y={160} width={880} height={560} fill="#e9dcc7" />
    <rect x={540} y={180} width={840} height={520} fill="#2a2850" />
    <svg x={540} y={180} width={840} height={520} viewBox="0 0 840 520">
      <rect width={840} height={520} fill="#3c2f5c" />
      <rect y={360} width={840} height={160} fill="#3d3550" />
      {Array.from({ length: 14 }).map((_, i) => (
        <circle key={i} cx={20 + i * 60} cy={120 + Math.sin(i) * 20} r={7} fill={['#ffd27a', '#ff8a6a', '#8fd6c4'][i % 3]} opacity={0.6 + 0.4 * Math.sin(f / 7 + i)} />
      ))}
      {[150, 420, 690].map((x, i) => (
        <g key={x}>
          <rect x={x - 90} y={200} width={180} height={40} fill={['#4f9a5f', '#e8673a', '#4fa3a5'][i]} />
          <rect x={x - 90} y={300} width={180} height={70} fill="#7a5236" />
        </g>
      ))}
      <Crowd frame={f} count={8} x0={40} x1={800} y={470} rows={1} scale={0.28} seed={99} walk={0.5} />
    </svg>
    <rect x={955} y={180} width={10} height={520} fill="#e9dcc7" />
    <g transform="translate(960 1060) scale(1.4)">
      <Hero x={0} y={0} frame={f} scale={0.9} facing={1} look={0} mouth="smile" />
    </g>
    <BigText x={960} y={960} text="THE OTHER SIDE" frame={f} start={d * 0.5} size={56} color="#fff" />
  </g>
);

// ---------------------------------------------------------------- s49 split choice
export const Choice: React.FC<SceneProps> = ({ f, d }) => {
  const pulse = 1 + 0.03 * Math.sin(f / 6);
  return (
    <g>
      <rect width={960} height={H} fill="#1e2a48" />
      <rect x={960} width={960} height={H} fill="#e8b48a" />
      <BigPhone x={480} y={560} s={0.75 * pulse}>
        {Array.from({ length: 12 }).map((_, i) => (
          <rect key={i} x={30 + (i % 3) * 85} y={80 + Math.floor(i / 3) * 110} width={70} height={70} rx={16} fill={['#e8673a', '#4fa3a5', '#7c6fd6', '#5fb36b', '#c95f7d', '#f0b63a'][i % 6]} />
        ))}
        <circle cx={262} cy={90} r={22} fill="#ff4d4d" />
      </BigPhone>
      <Ground y={860} color="#7a9a5a" />
      <g>
        <rect x={1180} y={500} width={420} height={60} fill="#4f9a5f" />
        <rect x={1180} y={700} width={420} height={160} fill="#7a5236" />
        {[0, 1, 2, 3, 4].map((i) => (
          <circle key={i} cx={1230 + i * 80} cy={685} r={20} fill={['#e8673a', '#5fb36b', '#d9c25a'][i % 3]} />
        ))}
        <Linda x={1400} y={980} frame={f} scale={0.7} arms="wave" mouth="grin" />
      </g>
      <rect x={952} width={16} height={H} fill="#fff" />
      <BigText x={480} y={150} text="OPEN THE APPS?" frame={f} start={6} size={56} color="#7fd3ff" />
      <BigText x={1440} y={150} text="HELP LINDA?" frame={f} start={d * 0.45} size={56} color="#fff" />
    </g>
  );
};

// ---------------------------------------------------------------- s50 question
export const DisasterDetox: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Sky colors={['#211d3d', '#3c2f5c', '#e59a6a']} id="ddSky" stars frame={f} />
    <Buildings y={820} color="#2d2747" seed={3} lit={0.3} />
    <Ground y={820} color="#352c4c" />
    <BigText x={960} y={300} text="DISASTER" frame={f} start={4} size={120} color="#ff5a4a" />
    <BigText x={960} y={430} text="OR" frame={f} start={d * 0.2} size={70} color="#fff" />
    <BigText x={960} y={560} text="DETOX?" frame={f} start={d * 0.3} size={120} color="#5fd37a" />
    <Hero x={500} y={1000} frame={f} scale={0.75} arms="hold" holding="phone" mouth="o" eyes="wide" />
    <Linda x={1420} y={1000} frame={f} scale={0.75} facing={-1} arms="hips" mouth="grin" />
    <Badge x={960} y={760} title="TELL ME IN THE COMMENTS" frame={f} start={d * 0.55} color="#f0b63a" />
  </g>
);

// ---------------------------------------------------------------- s51 subscribe
export const EndCard: React.FC<SceneProps> = ({ f, d }) => {
  const click = ease(f, d * 0.45, d * 0.55);
  return (
    <g>
      <rect width={W} height={H} fill="#1e1b30" />
      <Sky colors={['#211d3d', '#3c2f5c', '#7a4f73']} id="endSky" stars frame={f} />
      <Sun x={960} y={1120} r={260} />
      <BigText x={960} y={240} text="WAKE UP TOMORROW" frame={f} start={2} size={96} color="#f0b63a" />
      <text x={960} y={320} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={34} fill="#cfc8e0" opacity={ease(f, 10, 20)}>
        every week — a brand new world
      </text>
      <g transform={`translate(960 560) scale(${1 + 0.06 * Math.sin(f / 5) * (1 - click)})`}>
        <rect x={-240} y={-60} width={480} height={120} rx={20} fill={click > 0.5 ? '#555' : '#e2312b'} />
        <text x={0} y={18} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={52} fill="#fff">{click > 0.5 ? 'SUBSCRIBED ✓' : 'SUBSCRIBE'}</text>
      </g>
      <g transform={`translate(${interpolate(click, [0, 1], [1300, 1060])} ${interpolate(click, [0, 1], [800, 600])})`}>
        <path d="M 0 0 L 0 70 L 18 54 L 32 84 L 44 78 L 30 48 L 54 48 Z" fill="#fff" stroke="#1c1a28" strokeWidth={4} />
      </g>
      <Hero x={420} y={1000} frame={f} scale={0.7} arms="cheer" mouth="grin" />
      <Linda x={1500} y={1000} frame={f} scale={0.7} facing={-1} arms="cheer" mouth="grin" />
    </g>
  );
};

// ---------------------------------------------------------------- s52 goodbye
export const Goodbye: React.FC<SceneProps> = ({ f, d }) => (
  <g>
    <Room wall="#3d4a6a" floor="#5b4334" />
    <Lamp x={960} y={300} on={f < d * 0.7} />
    <Hero x={960} y={940} frame={f} scale={0.9} arms="wave" mouth="grin" />
    <BigText x={960} y={160} text="SEE YOU TOMORROW" frame={f} start={4} size={80} color="#fff" />
    <Fade k={ease(f, d * 0.7, d * 0.75) * 0.92} />
  </g>
);
