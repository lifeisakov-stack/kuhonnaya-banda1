import React from 'react';
import { Woman, rnd, PersonProps } from './Person';

export const Crowd: React.FC<{
  frame: number;
  count: number;
  x0: number;
  x1: number;
  y: number;
  rows?: number;
  scale?: number;
  run?: boolean;
  walk?: number;
  facing?: 1 | -1;
  arms?: PersonProps['arms'];
  eyes?: PersonProps['eyes'];
  mouth?: PersonProps['mouth'];
  seed?: number;
  dx?: number; // global x offset (movement)
  depth?: number; // row y spacing
  holding?: PersonProps['holding'];
  look?: number;
}> = ({ frame, count, x0, x1, y, rows = 3, scale = 0.6, run, walk = 0, facing = 1, arms = 'down', eyes, mouth, seed = 1, dx = 0, depth = 40, holding, look }) => {
  const people: React.ReactNode[] = [];
  const perRow = Math.ceil(count / rows);
  for (let r = rows - 1; r >= 0; r--) {
    for (let i = 0; i < perRow; i++) {
      const id = r * perRow + i;
      if (id >= count) continue;
      const jitter = (rnd(id * 3 + seed) - 0.5) * ((x1 - x0) / perRow) * 0.8;
      const px = x0 + ((i + 0.5) / perRow) * (x1 - x0) + jitter + (r % 2) * 20 + dx;
      const s = scale * (1 - r * 0.12) * (0.92 + rnd(id + seed * 11) * 0.16);
      people.push(
        <Woman
          key={id}
          seed={id + seed * 100}
          x={px}
          y={y - r * depth}
          frame={frame}
          scale={s}
          walk={walk}
          run={run}
          facing={facing}
          arms={arms}
          eyes={eyes}
          mouth={mouth}
          holding={holding}
          look={look}
        />
      );
    }
  }
  return <g>{people}</g>;
};
