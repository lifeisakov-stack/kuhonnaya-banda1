import React from "react";
import { useCurrentFrame } from "remotion";

// Персонажи «Ластик, Точилка и Клякса» — те же рисунки, что в Figma.
// Каждый рисунок в системе координат 300×360; size — высота на экране в пикселях.

const K = "#1A1A1A";

type Base = {
  size?: number;
  style?: React.CSSProperties;
  blinkOffset?: number;
};

// Моргание: раз в ~3 секунды глаза закрываются на 4 кадра.
const useBlink = (offset = 0) => {
  const frame = useCurrentFrame();
  return (frame + offset) % 95 < 4;
};

const Eye: React.FC<{
  cx: number;
  cy: number;
  rx: number;
  ry: number;
  pupil: number;
  dx?: number;
  dy?: number;
  closed: boolean;
  lid?: string;
}> = ({ cx, cy, rx, ry, pupil, dx = 5, dy = 5, closed, lid = K }) =>
  closed ? (
    <path
      d={`M${cx - rx} ${cy} Q${cx} ${cy + ry * 0.5} ${cx + rx} ${cy}`}
      stroke={lid}
      strokeWidth={5}
      fill="none"
      strokeLinecap="round"
    />
  ) : (
    <>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="#FFFFFF" stroke={K} strokeWidth={5} />
      <circle cx={cx + dx} cy={cy + dy} r={pupil} fill={K} />
      <circle cx={cx + dx + pupil * 0.35} cy={cy + dy - pupil * 0.4} r={pupil * 0.35} fill="#FFFFFF" />
    </>
  );

export const Lastik: React.FC<
  Base & { ink?: number; sharp?: boolean; shocked?: boolean }
> = ({ size = 360, style, ink = 0, sharp = false, shocked = false, blinkOffset = 0 }) => {
  const blink = useBlink(blinkOffset) && !shocked;
  return (
    <svg width={(size * 300) / 360} height={size} viewBox="0 0 300 360" style={{ overflow: "visible", ...style }}>
      <ellipse cx={150} cy={345} rx={110} ry={10} fill="#000" fillOpacity={0.08} />
      <path d="M105 255 V320 H80" stroke={K} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M195 255 V320 H220" stroke={K} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M42 170 Q15 160 12 130" stroke={K} strokeWidth={8} fill="none" strokeLinecap="round" />
      <path d="M258 170 Q285 185 288 215" stroke={K} strokeWidth={8} fill="none" strokeLinecap="round" />
      {sharp && <path d="M95 62 L150 -40 L205 62 Z" fill="#F7A1B8" stroke={K} strokeWidth={6} strokeLinejoin="round" />}
      <path d="M70 60 H175 V265 H70 Q40 265 40 235 V90 Q40 60 70 60 Z" fill="#F7A1B8" stroke={K} strokeWidth={6} />
      <path d="M70 60 H175 V265 H70 Q40 265 40 235 V90 Q40 60 70 60 Z" fill="#1F3A8A" opacity={ink * 0.75} />
      <path d="M175 60 H230 Q260 60 260 90 V235 Q260 265 230 265 H175 Z" fill="#4A7FD4" stroke={K} strokeWidth={6} />
      <path d="M60 80 Q60 72 70 72 H110" stroke="#FFFFFF" strokeOpacity={0.6} strokeWidth={6} fill="none" strokeLinecap="round" />
      <Eye cx={85} cy={150} rx={shocked ? 24 : 20} ry={shocked ? 30 : 24} pupil={shocked ? 5 : 9} closed={blink} />
      <Eye cx={140} cy={150} rx={shocked ? 24 : 20} ry={shocked ? 30 : 24} pupil={shocked ? 5 : 9} closed={blink} />
      {shocked ? (
        <>
          <path d="M62 102 L105 96" stroke={K} strokeWidth={10} strokeLinecap="round" />
          <path d="M120 96 L162 102" stroke={K} strokeWidth={10} strokeLinecap="round" />
          <ellipse cx={112} cy={215} rx={14} ry={18} fill={K} />
        </>
      ) : (
        <>
          <path d="M62 112 L105 120" stroke={K} strokeWidth={10} strokeLinecap="round" />
          <path d="M120 120 L162 110" stroke={K} strokeWidth={10} strokeLinecap="round" />
          <path d="M90 205 Q112 222 135 205" stroke={K} strokeWidth={6} fill="none" strokeLinecap="round" />
        </>
      )}
      <circle cx={64} cy={190} r={9} fill="#F06C8F" fillOpacity={0.6} />
      <circle cx={160} cy={190} r={9} fill="#F06C8F" fillOpacity={0.6} />
    </svg>
  );
};

export const Tochilka: React.FC<Base & { shavings?: number }> = ({ size = 360, style, blinkOffset = 30 }) => {
  const blink = useBlink(blinkOffset);
  return (
    <svg width={(size * 300) / 360} height={size} viewBox="0 0 300 360" style={{ overflow: "visible", ...style }}>
      <ellipse cx={150} cy={345} rx={110} ry={10} fill="#000" fillOpacity={0.08} />
      <path d="M115 290 V325 H92" stroke={K} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M185 290 V325 H208" stroke={K} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M60 175 Q25 150 30 110" stroke={K} strokeWidth={8} fill="none" strokeLinecap="round" />
      <path d="M240 175 Q275 150 270 110" stroke={K} strokeWidth={8} fill="none" strokeLinecap="round" />
      <path d="M95 70 L120 18 L135 62 L152 10 L168 62 L185 18 L205 70 Z" fill="#D9DEE5" stroke={K} strokeWidth={5} strokeLinejoin="round" />
      <rect x={55} y={65} width={190} height={150} rx={40} fill="#B8C3D1" stroke={K} strokeWidth={6} />
      <path d="M75 85 Q80 75 95 75 H140" stroke="#FFFFFF" strokeOpacity={0.7} strokeWidth={6} fill="none" strokeLinecap="round" />
      <circle cx={110} cy={135} r={34} fill="#3B4452" stroke={K} strokeWidth={5} />
      <circle cx={190} cy={135} r={34} fill="#3B4452" stroke={K} strokeWidth={5} />
      {blink ? (
        <>
          <path d="M88 135 H132" stroke="#FFFFFF" strokeWidth={6} strokeLinecap="round" />
          <path d="M168 135 H212" stroke="#FFFFFF" strokeWidth={6} strokeLinecap="round" />
        </>
      ) : (
        <>
          <circle cx={110} cy={135} r={22} fill="#FFFFFF" />
          <circle cx={190} cy={135} r={22} fill="#FFFFFF" />
          <circle cx={116} cy={138} r={10} fill={K} />
          <circle cx={196} cy={138} r={10} fill={K} />
          <circle cx={119} cy={134} r={3.5} fill="#FFFFFF" />
          <circle cx={199} cy={134} r={3.5} fill="#FFFFFF" />
        </>
      )}
      <path d="M135 185 Q150 197 165 185" stroke={K} strokeWidth={6} fill="none" strokeLinecap="round" />
      <rect x={70} y={208} width={160} height={88} rx={24} fill="#CFEFFF" fillOpacity={0.85} stroke={K} strokeWidth={6} />
      <path d="M95 270 q10 -18 22 -4 q10 12 20 -2" stroke="#C8843E" strokeWidth={7} fill="none" strokeLinecap="round" />
      <path d="M150 255 q12 -16 24 -2 q10 12 22 0" stroke="#E0A060" strokeWidth={7} fill="none" strokeLinecap="round" />
      <path d="M110 240 q8 -10 18 -2" stroke="#E0A060" strokeWidth={6} fill="none" strokeLinecap="round" />
      <circle cx={185} cy={280} r={5} fill="#C8843E" />
    </svg>
  );
};

export const Klyaksa: React.FC<Base & { stretch?: number }> = ({ size = 360, style, blinkOffset = 60 }) => {
  const blink = useBlink(blinkOffset);
  return (
    <svg width={(size * 300) / 360} height={size} viewBox="0 0 300 360" style={{ overflow: "visible", ...style }}>
      <ellipse cx={150} cy={345} rx={120} ry={10} fill="#000" fillOpacity={0.08} />
      <path
        d="M150 50 C195 50 215 85 232 110 C262 120 275 160 258 190 C285 215 272 265 235 275 C225 320 165 335 140 315 C100 335 50 315 52 275 C18 255 22 205 50 192 C30 160 50 118 85 112 C95 75 115 50 150 50 Z"
        fill="#1F3A8A"
        stroke={K}
        strokeWidth={6}
        strokeLinejoin="round"
      />
      <path d="M95 125 Q110 100 135 95" stroke="#7FA2F0" strokeOpacity={0.8} strokeWidth={8} fill="none" strokeLinecap="round" />
      <Eye cx={118} cy={175} rx={30} ry={36} pupil={13} dx={7} dy={7} closed={blink} lid="#FFFFFF" />
      <Eye cx={190} cy={175} rx={30} ry={36} pupil={13} dx={7} dy={7} closed={blink} lid="#FFFFFF" />
      <path d="M120 240 Q155 275 190 240 Q155 255 120 240 Z" fill="#FF8FA3" stroke={K} strokeWidth={5} strokeLinejoin="round" />
      <path d="M30 220 C10 215 8 190 22 182 C30 196 40 205 30 220 Z" fill="#1F3A8A" stroke={K} strokeWidth={5} />
      <path d="M272 220 C292 215 294 190 280 182 C272 196 262 205 272 220 Z" fill="#1F3A8A" stroke={K} strokeWidth={5} />
      <circle cx={30} cy={110} r={10} fill="#1F3A8A" />
      <circle cx={270} cy={95} r={13} fill="#1F3A8A" />
      <circle cx={285} cy={300} r={8} fill="#1F3A8A" />
      <circle cx={20} cy={300} r={6} fill="#1F3A8A" />
      <circle cx={245} cy={45} r={6} fill="#1F3A8A" />
    </svg>
  );
};
