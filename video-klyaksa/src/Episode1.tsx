import React from "react";
import { Audio } from "@remotion/media";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Klyaksa, Lastik, Tochilka } from "./characters";

// «Ластик, Точилка и Клякса» — Серия 1 «Знакомство». 1920×1080, 30 кадров/с, 62 секунды.

export const EPISODE1_DURATION = 1860;

const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const SPRING = Easing.spring({ damping: 12 });
const INK = "#1F3A8A";

// ---------------------------------------------------------------- фон-тетрадь
const Paper: React.FC = () => (
  <AbsoluteFill
    style={{
      backgroundColor: "#FCFCF7",
      backgroundImage:
        "linear-gradient(#B9D6F0 2px, transparent 2px), linear-gradient(90deg, #B9D6F0 2px, transparent 2px)",
      backgroundSize: "60px 60px",
    }}
  >
    <div style={{ position: "absolute", left: 180, top: 0, bottom: 0, width: 5, background: "#E5534B" }} />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- надпись-звук
const Sfx: React.FC<{
  text: string;
  at: number;
  x: number;
  y: number;
  size?: number;
  color?: string;
  rot?: number;
  dur?: number;
}> = ({ text, at, x, y, size = 110, color = "#E5534B", rot = -6, dur = 60 }) => {
  const f = useCurrentFrame();
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        fontFamily: "Inter, Arial Black, sans-serif",
        fontWeight: 900,
        fontSize: size,
        color,
        WebkitTextStroke: "6px #FFFFFF",
        paintOrder: "stroke fill",
        whiteSpace: "nowrap",
        rotate: `${rot}deg`,
        scale: interpolate(f, [at, at + 12], [0, 1], { ...CL, easing: SPRING }),
        opacity: interpolate(f, [at + dur - 10, at + dur], [1, 0], CL),
      }}
    >
      {text}
    </div>
  );
};

const at = (x: number, y: number, extra: React.CSSProperties = {}): React.CSSProperties => ({
  position: "absolute",
  left: x,
  top: y,
  ...extra,
});

const Star: React.FC<{ x: number; y: number; s: number; appear: number }> = ({ x, y, s, appear }) => {
  const f = useCurrentFrame();
  return (
    <svg
      width={s}
      height={s}
      viewBox="0 0 60 60"
      style={at(x, y, {
        scale: interpolate(f, [appear, appear + 10, appear + 40, appear + 50], [0, 1, 1, 0], CL),
        rotate: `${f * 3}deg`,
      })}
    >
      <path d="M30 0 L36 24 L60 30 L36 36 L30 60 L24 36 L0 30 L24 24 Z" fill="#FFD43B" stroke="#1A1A1A" strokeWidth={3} />
    </svg>
  );
};

// ---------------------------------------------------------------- сцены
const S1Intro: React.FC = () => {
  const f = useCurrentFrame();
  const pop = (d: number) => ({
    translate: interpolate(f, [d, d + 18], ["0px 500px", "0px 0px"], { ...CL, easing: SPRING }),
  });
  return (
    <>
      <div
        style={{
          position: "absolute",
          width: "100%",
          top: 130,
          textAlign: "center",
          fontFamily: "Inter, Arial Black, sans-serif",
          fontWeight: 900,
          fontSize: 150,
          color: "#1A1A1A",
          scale: interpolate(f, [4, 20], [0, 1], { ...CL, easing: SPRING }),
        }}
      >
        ТЕТРАДНЫЕ
      </div>
      <div style={at(470, 420, pop(14))}>
        <Lastik size={420} />
      </div>
      <div style={at(820, 420, pop(22))}>
        <Tochilka size={420} />
      </div>
      <div style={at(1170, 420, pop(30))}>
        <Klyaksa size={420} />
      </div>
    </>
  );
};

const S2Polish: React.FC = () => {
  const f = useCurrentFrame();
  const rub = f > 20 && f < 190 ? Math.sin(f / 2.5) * 28 : 0;
  return (
    <>
      <div style={at(780, 300, { translate: `${rub}px 0px` })}>
        <Lastik size={480} />
      </div>
      <Star x={560} y={330} s={110} appear={40} />
      <Star x={1240} y={560} s={80} appear={90} />
      <Star x={620} y={700} s={70} appear={140} />
      <Sfx text="ВЖИК!" at={25} x={1220} y={250} />
      <Sfx text="ВЖИК!" at={115} x={350} y={180} rot={6} />
    </>
  );
};

const Splash: React.FC<{ appear: number }> = ({ appear }) => {
  const f = useCurrentFrame();
  return (
    <svg
      width={1200}
      height={500}
      viewBox="0 0 300 125"
      style={at(360, 300, { scale: interpolate(f, [appear, appear + 8], [0, 1], { ...CL, easing: SPRING }) })}
    >
      <g fill={INK}>
        <circle cx={20} cy={80} r={10} />
        <circle cx={55} cy={40} r={6} />
        <circle cx={250} cy={60} r={11} />
        <circle cx={285} cy={100} r={6} />
        <circle cx={40} cy={112} r={5} />
        <circle cx={225} cy={18} r={6} />
        <circle cx={90} cy={120} r={4} />
      </g>
    </svg>
  );
};

const S3Splat: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <Splash appear={25} />
      <div
        style={at(780, 300, {
          scale: interpolate(f, [24, 30, 42], ["1 1", "1.15 0.8", "1 1"], CL),
          transformOrigin: "50% 100%",
        })}
      >
        <Lastik size={480} ink={f > 25 ? 0.15 : 0} shocked={f > 25} />
      </div>
      <div
        style={at(0, 0, {
          translate: interpolate(
            f,
            [0, 25, 45, 75],
            ["860px -500px", "860px 140px", "1080px 40px", "1260px 380px"],
            { ...CL, easing: Easing.bezier(0.45, 0, 0.55, 1) },
          ),
        })}
      >
        <Klyaksa size={380} />
      </div>
      <Sfx text="ПЛЮХ!" at={25} x={1180} y={110} size={150} color={INK} />
    </>
  );
};

const S4Shock: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <div style={at(470, 330, { translate: `${Math.sin(f * 1.7) * 7}px 0px` })}>
        <Lastik size={460} ink={0.15} shocked />
      </div>
      <svg width={140} height={80} viewBox="0 0 70 40" style={at(540, 220, { opacity: (f % 12) < 8 ? 1 : 0.3 })}>
        <path d="M5 20 L20 5 L35 20 L50 5 L65 20" stroke="#E5534B" strokeWidth={5} fill="none" strokeLinecap="round" />
      </svg>
      <div style={at(1160, 340, { rotate: `${Math.sin(f / 4) * 9}deg`, transformOrigin: "50% 100%" })}>
        <Klyaksa size={440} />
      </div>
      <Sfx text="?!" at={8} x={940} y={200} size={170} rot={0} dur={140} />
    </>
  );
};

const S5Smear: React.FC = () => {
  const f = useCurrentFrame();
  const x = interpolate(f, [10, 220], [420, 1150], CL) + Math.sin(f / 2) * 40;
  return (
    <>
      <svg width={1500} height={320} viewBox="0 0 1500 320" style={at(240, 640)}>
        <path
          d="M30 200 Q330 60 650 180 T1460 150"
          stroke={INK}
          strokeOpacity={0.55}
          strokeWidth={110}
          fill="none"
          strokeLinecap="round"
          strokeDasharray={1700}
          strokeDashoffset={interpolate(f, [10, 220], [1700, 0], CL)}
        />
      </svg>
      <div style={at(x, 300, { rotate: `${Math.sin(f / 2) * 12}deg` })}>
        <Lastik size={440} ink={interpolate(f, [10, 200], [0.15, 0.9], CL)} />
      </div>
      <div style={at(1560, 520)}>
        <Klyaksa size={260} />
      </div>
      <Sfx text="ВЖИК-ВЖИК-ВЖИК!" at={18} x={360} y={120} size={100} dur={200} />
    </>
  );
};

const S6Sharpen: React.FC = () => {
  const f = useCurrentFrame();
  const spinning = f > 58 && f < 110;
  return (
    <>
      <div style={at(0, 300, { translate: interpolate(f, [0, 25], ["-450px 0px", "380px 0px"], { ...CL, easing: SPRING }) })}>
        <Tochilka size={480} />
      </div>
      <svg
        width={110}
        height={150}
        viewBox="0 0 50 70"
        style={at(560, 120, { scale: interpolate(f, [30, 40, 58, 64], [0, 1, 1, 0], { ...CL, easing: SPRING }) })}
      >
        <circle cx={25} cy={25} r={20} fill="#FFE066" stroke="#1A1A1A" strokeWidth={3} />
        <rect x={16} y={45} width={18} height={14} rx={3} fill="#B8C3D1" stroke="#1A1A1A" strokeWidth={3} />
      </svg>
      <div
        style={at(1120, 330, {
          rotate: `${interpolate(f, [58, 110], [0, 1080], CL)}deg`,
          translate: spinning ? `${Math.sin(f * 2) * 10}px 0px` : "0px 0px",
        })}
      >
        <Lastik size={440} ink={0.9} sharp={f >= 100} />
      </div>
      <Sfx text="ЩЁЛК-ЩЁЛК!" at={26} x={300} y={140} size={80} color="#1A1A1A" dur={34} />
      <Sfx text="ВЗ-З-З-ЗИНЬ!" at={60} x={1000} y={140} size={120} color="#4A7FD4" dur={80} />
    </>
  );
};

const S7Poke: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <svg width={420} height={130} viewBox="0 0 120 40" style={at(750, 860, { scale: interpolate(f, [45, 55], [0, 1], { ...CL, easing: SPRING }) })}>
        <ellipse cx={60} cy={20} rx={56} ry={16} fill="#111827" stroke="#1A1A1A" strokeWidth={3} />
      </svg>
      <div
        style={at(800, 330, {
          translate: interpolate(f, [15, 32, 45, 70], ["0px 0px", "0px -260px", "0px 120px", "0px 0px"], {
            ...CL,
            easing: Easing.bezier(0.45, 0, 0.55, 1),
          }),
        })}
      >
        <Lastik size={440} ink={0.9} sharp shocked={f > 45} />
      </div>
      <Sfx text="Ч-ПОК!" at={45} x={1250} y={500} size={140} />
    </>
  );
};

const Wind: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={at(0, 0)}>
      <g stroke="#7FA2F0" strokeWidth={14} fill="none" strokeLinecap="round" strokeDasharray="260 220" strokeDashoffset={-f * 30}>
        <path d="M0 250 Q600 150 1300 300 Q1700 380 1600 500" />
        <path d="M0 520 Q700 420 1920 560" />
        <path d="M0 820 Q600 720 1300 860 Q1650 920 1560 780" />
      </g>
    </svg>
  );
};

const S8Wind: React.FC = () => {
  const f = useCurrentFrame();
  const drift = (base: number) => `${base + interpolate(f, [0, 200], [0, 260], CL) + Math.sin(f / 1.5) * 8}px 0px`;
  return (
    <>
      <Wind />
      <div style={at(0, 380, { translate: drift(340), rotate: "-22deg" })}>
        <Lastik size={380} ink={0.9} shocked />
      </div>
      <div style={at(0, 330, { translate: drift(760), rotate: "-28deg" })}>
        <Tochilka size={380} />
      </div>
      <div style={at(0, 370, { translate: drift(1160), rotate: "-18deg" })}>
        <Klyaksa size={380} />
      </div>
      <Sfx text="У-У-У-У!" at={8} x={260} y={90} size={120} color="#4A7FD4" dur={190} rot={-3} />
    </>
  );
};

const S9Rope: React.FC = () => {
  const f = useCurrentFrame();
  const swing = Math.sin(f / 7) * interpolate(f, [0, 150], [14, 0], CL);
  return (
    <>
      <svg width={1400} height={300} viewBox="0 0 1400 300" style={at(260, 470)}>
        <path d="M60 180 Q350 60 700 150 T1340 120" stroke={INK} strokeWidth={36} fill="none" strokeLinecap="round" />
      </svg>
      <div style={at(720, 330, { scale: interpolate(f, [0, 20], ["1 1", "1.7 0.8"], { ...CL, easing: SPRING }) })}>
        <Klyaksa size={420} />
      </div>
      <div style={at(180, 360, { rotate: `${20 + swing}deg` })}>
        <Lastik size={380} ink={0.9} />
      </div>
      <div style={at(1400, 330, { rotate: `${-20 - swing}deg` })}>
        <Tochilka size={380} />
      </div>
      <Sfx text="ХОП!" at={10} x={830} y={110} size={150} color={INK} rot={0} />
    </>
  );
};

const S10Rest: React.FC = () => {
  const f = useCurrentFrame();
  const breathe = (o: number) => `1 ${1 + Math.sin((f + o) / 6) * 0.03}`;
  const print = (x: number, y: number) => (
    <svg width={90} height={76} viewBox="0 0 30 26" style={at(x, y)}>
      <ellipse cx={15} cy={13} rx={13} ry={11} fill={INK} fillOpacity={0.7} />
    </svg>
  );
  return (
    <>
      <div style={at(380, 420, { scale: breathe(0), transformOrigin: "50% 100%" })}>
        <Lastik size={420} ink={0.9} />
      </div>
      <div style={at(760, 410, { scale: breathe(10), transformOrigin: "50% 100%" })}>
        <Klyaksa size={420} />
      </div>
      <div style={at(1140, 420, { scale: breathe(20), transformOrigin: "50% 100%" })}>
        <Tochilka size={420} />
      </div>
      {f > 70 && print(470, 700)}
      {f > 75 && print(1240, 720)}
      <svg width={130} height={130} viewBox="0 0 40 40" style={at(880, 230, { scale: interpolate(f, [60, 72], [0, 1], { ...CL, easing: SPRING }) })}>
        <path d="M20 36 C-10 14 8 -4 20 10 C32 -4 50 14 20 36 Z" fill="#FF8FA3" stroke="#1A1A1A" strokeWidth={3} />
      </svg>
    </>
  );
};

const S11End: React.FC = () => {
  const f = useCurrentFrame();
  const curlX = interpolate(f, [30, 85], [1920, -260], { ...CL, easing: Easing.bezier(0.6, 0, 0.4, 1) });
  return (
    <>
      <div style={at(380, 430)}>
        <Lastik size={400} ink={0.9} shocked={f > 22} />
      </div>
      <div style={at(770, 420)}>
        <Klyaksa size={400} />
      </div>
      <div style={at(1150, 430)}>
        <Tochilka size={400} />
      </div>
      <Sfx text="О НЕТ!" at={18} x={720} y={150} size={170} rot={-4} dur={60} />
      {/* новая страница наезжает справа */}
      <div style={at(curlX, 0, { width: 2400, height: 1080 })}>
        <AbsoluteFill style={{ left: 260 }}>
          <Paper />
        </AbsoluteFill>
        <svg width={300} height={1080} viewBox="0 0 300 1080" style={at(0, 0)}>
          <defs>
            <linearGradient id="curl" x1="0" x2="1">
              <stop offset="0" stopColor="#FFFFFF" />
              <stop offset="0.7" stopColor="#E8EEF5" />
              <stop offset="1" stopColor="#9FB3C8" />
            </linearGradient>
          </defs>
          <path d="M300 0 Q120 300 140 540 Q160 800 300 1080 Z" fill="url(#curl)" stroke="#1A1A1A" strokeWidth={4} />
        </svg>
      </div>
      <div
        style={{
          position: "absolute",
          width: "100%",
          top: 400,
          textAlign: "center",
          fontFamily: "Inter, Arial Black, sans-serif",
          fontWeight: 900,
          fontSize: 120,
          color: "#1A1A1A",
          opacity: interpolate(f, [95, 110], [0, 1], CL),
        }}
      >
        ТЕТРАДНЫЕ
        <div style={{ fontSize: 56, fontWeight: 600, color: "#E5534B", marginTop: 20 }}>Продолжение следует…</div>
      </div>
    </>
  );
};

// ---------------------------------------------------------------- звук
// [кадр, файл, громкость]
const VOICE: [number, string, number][] = [
  [105, "audio/01_L_dovolno.wav", 1],
  [318, "audio/02_K_plyukh.wav", 1],
  [462, "audio/03_L_shok.wav", 1],
  [618, "audio/04_L_tret.wav", 1],
  [730, "audio/04_L_tret.wav", 0.8],
  [866, "audio/05_T_ideya.wav", 1],
  [1036, "audio/06_L_ostryi.wav", 1],
  [1150, "audio/07_L_krik.wav", 1],
  [1162, "audio/08_T_krik.wav", 1],
  [1174, "audio/09_K_krik.wav", 1],
  [1362, "audio/10_K_geroi.wav", 1],
  [1575, "audio/11_L_ustal.wav", 0.9],
  [1600, "audio/12_T_ustala.wav", 0.9],
  [1625, "audio/13_K_obnimashki.wav", 1],
  [1728, "audio/14_L_o_net.wav", 1],
  [1731, "audio/15_T_o_net.wav", 1],
  [1734, "audio/16_K_o_net.wav", 1],
];
const SFX: [number, string, number][] = [
  [0, "sfx/page-turn.wav", 0.6],
  [315, "sfx/whip.wav", 0.5],
  [866, "sfx/switch.wav", 0.6],
  [872, "sfx/ding.wav", 0.5],
  [1035, "sfx/whip.wav", 0.6],
  [1140, "sfx/whoosh.wav", 0.7],
  [1230, "sfx/whoosh.wav", 0.6],
  [1360, "sfx/whip.wav", 0.4],
  [1740, "sfx/page-turn.wav", 0.8],
];

const SCENES: [number, number, React.FC][] = [
  [0, 90, S1Intro],
  [90, 210, S2Polish],
  [300, 150, S3Splat],
  [450, 150, S4Shock],
  [600, 240, S5Smear],
  [840, 150, S6Sharpen],
  [990, 150, S7Poke],
  [1140, 210, S8Wind],
  [1350, 210, S9Rope],
  [1560, 150, S10Rest],
  [1710, 150, S11End],
];

export const Episode1: React.FC = () => (
  <AbsoluteFill>
    <Paper />
    {SCENES.map(([from, dur, Scene], i) => (
      <Sequence key={i} from={from} durationInFrames={dur} name={`Сцена ${i + 1}`}>
        <Scene />
      </Sequence>
    ))}
    {[...VOICE, ...SFX].map(([from, src, volume], i) => (
      <Sequence key={`a${i}`} from={from} name={src} layout="none">
        <Audio src={staticFile(src)} volume={volume} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
