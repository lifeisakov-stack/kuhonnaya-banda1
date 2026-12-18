import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate, delayRender, continueRender } from 'remotion';
import timings from './timings.json';
import { MONTSERRAT_B64 } from './fontData';
import { Vignette, W, H } from './lib/World';
import * as A from './scenes/A';
import * as B from './scenes/B';
import * as C from './scenes/C';
import type { SceneProps } from './scenes/A';

const fontHandle = delayRender('Montserrat', { timeoutInMilliseconds: 120000 });
const fontBytes = Uint8Array.from(atob(MONTSERRAT_B64), (c) => c.charCodeAt(0));
const face = new FontFace('Montserrat', fontBytes.buffer, { weight: '100 900' });
face
  .load()
  .then(() => {
    document.fonts.add(face);
    continueRender(fontHandle);
  })
  .catch(() => continueRender(fontHandle));

export const FPS = 30;
const XFADE = 6; // frames of crossfade into each scene
const LEAD = 4; // narration starts this many frames into a scene

import EXTRA_JSON from './extra.json';
const MAP: Record<string, React.FC<SceneProps>> = {
  s01: A.Market, s02: A.Rewind, s03: A.Wake, s04: A.RouterRage, s05: A.GlobeLights, s06: A.Infra, s07: A.Coffee, s08: A.Money,
  s09: A.BankLine, s10: A.Airport, s11: A.Outage2024, s12: A.RadioRoom, s13: A.RadioTalk, s14: A.Trucks, s15: A.Orders,
  s16: A.EmptyShelves, s17: A.Quiet,
  s18: B.Neighbor, s19: B.MeetLinda, s20: B.HospitalPaper, s21: B.Nurse, s22: B.Office, s23: B.Trades, s24: B.Teen,
  s25: B.KidsOut, s26: B.Lost, s27: B.BlueDot, s28: B.Sunrise, s29: B.PaperEconomy, s30: B.Couriers, s31: B.Press,
  s32: (p) => <A.Market {...p} wide />, s33: (p) => <A.Market {...p} close />,
  s34: C.Courtyard, s35: C.SleepBooks, s36: C.But, s37: C.Letter, s38: C.SlowScience, s39: C.Influencer, s40: C.Rebuild,
  s41: C.Islands, s42: C.Skills, s43: C.Alarm365, s44: C.Buzz, s45: (p) => <A.GlobeLights {...p} back />, s46: C.Avalanche,
  s47: C.Frozen, s48: C.WindowView, s49: C.Choice, s50: C.DisasterDetox, s51: C.EndCard, s52: C.Goodbye,
};

// extra hold (seconds) after narration for scenes that need a beat
export const EXTRA: Record<string, number> = EXTRA_JSON;

type T = { id: string; dur: number; audio: boolean };
export const SCENES = (timings as T[]).map((t) => ({ ...t, frames: Math.ceil((t.dur + 0.35 + (EXTRA[t.id] ?? 0)) * FPS) + LEAD }));
let acc = 0;
export const STARTS = SCENES.map((s) => {
  const st = acc;
  acc += s.frames;
  return st;
});
export const totalFrames = acc;

const Shot: React.FC<{ id: string; frames: number; idx: number; first: boolean }> = ({ id, frames, idx, first }) => {
  const fr = useCurrentFrame();
  const f = first ? fr : fr - XFADE; // local scene frame
  const Comp = MAP[id];
  const opacity = first ? 1 : interpolate(fr, [0, XFADE], [0, 1], { extrapolateRight: 'clamp' });
  const z = interpolate(f, [0, frames], [1.0, 1.06]);
  const dir = idx % 2 ? 1 : -1;
  const px = interpolate(f, [0, frames], [0, dir * 25]);
  return (
    <AbsoluteFill style={{ opacity }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: 'absolute', inset: 0 }}>
        <g transform={`translate(${W / 2 + px} ${H / 2}) scale(${z}) translate(${-W / 2} ${-H / 2})`}>
          <Comp f={Math.max(0, f)} d={frames} />
        </g>
        <Vignette />
      </svg>
    </AbsoluteFill>
  );
};

export const Video: React.FC = () => (
  <AbsoluteFill style={{ background: '#15131c' }}>
    {SCENES.map((s, i) => {
      const first = i === 0;
      return (
        <Sequence key={s.id} from={STARTS[i] - (first ? 0 : XFADE)} durationInFrames={s.frames + (first ? 0 : XFADE)} name={s.id}>
          <Shot id={s.id} frames={s.frames} idx={i} first={first} />
        </Sequence>
      );
    })}
    {SCENES.map((s, i) =>
      s.audio ? (
        <Sequence key={`a${s.id}`} from={STARTS[i] + LEAD} durationInFrames={s.frames} name={`vo-${s.id}`}>
          <Audio src={staticFile(`audio/${s.id}.wav`)} />
        </Sequence>
      ) : null
    )}
    <Audio src={staticFile('music.wav')} volume={0.11} />
    <Audio src={staticFile('sfx.wav')} volume={0.5} />
  </AbsoluteFill>
);
