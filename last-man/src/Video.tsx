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

const MAP: Record<string, React.FC<SceneProps>> = {
  s01: A.Chase, s02: A.Rewind, s03: A.Wake, s04: A.GlobeVanish, s05: A.Wedding, s06: A.Highway, s07: A.PlaneScene,
  s08: A.ArmyBase, s09: A.SleptThrough, s10: A.News, s11: A.LastMan, s12: A.King, s13: A.Reality,
  s14: B.Workforce, s15: B.PowerGrid, s16: B.NineOfTen, s17: B.EmptyShelves, s18: B.Training, s19: B.Recovery,
  s20: B.OneProblem, s21: B.Extinction, s22: B.FindHim, s23: B.Knock, s24: B.Doctor, s25: B.Tests, s26: B.NewJob,
  s27: B.Routine, s28: B.Lottery, s29: B.Fame, s30: B.Danger,
  s31: C.CampOut, s32: C.Governments, s33: C.Island, s34: C.GoldenCage, s35: C.Escape, s36: C.DinoParty, s37: C.HeadOff,
  s38: (p) => <A.Chase {...p} turn />, s39: C.Rescue, s40: C.YearsLater, s41: C.Nursery, s42: C.FamilyTree,
  s43: C.Genetics, s44: C.Climb, s45: C.Cafe, s46: C.Statue, s47: C.EndCard,
};

// extra hold (seconds) after narration for scenes that need a beat
const EXTRA: Record<string, number> = { s02: 0.3, s13: 0.5, s22: 0.4, s30: 0.2, s38: 0.3, s46: 0.5, s47: 2.5 };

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
