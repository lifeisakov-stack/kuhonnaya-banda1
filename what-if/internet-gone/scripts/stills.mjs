// renders one still per scene at a given fraction of the scene: node scripts/stills.mjs 0.6 [ids...]
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import fs from 'fs';
const frac = parseFloat(process.argv[2] || '0.6');
const only = process.argv.slice(3);
const timings = JSON.parse(fs.readFileSync('src/timings.json'));
const serveUrl = await bundle({ entryPoint: 'src/index.ts' });
const comp = await selectComposition({ serveUrl, id: 'InternetGone', browserExecutable: process.env.CHROME });
const FPS = 30, LEAD = 4;
const EXTRA = JSON.parse(fs.readFileSync('src/extra.json'));
let acc = 0;
fs.mkdirSync('stills', { recursive: true });
for (const t of timings) {
  const frames = Math.ceil((t.dur + 0.35 + (EXTRA[t.id] ?? 0)) * FPS) + LEAD;
  if (!only.length || only.includes(t.id)) {
    const frame = acc + Math.floor(frames * frac);
    await renderStill({ composition: comp, serveUrl, output: `stills/${t.id}_${Math.round(frac*100)}.jpg`, frame, imageFormat: 'jpeg', scale: 0.5, browserExecutable: process.env.CHROME });
    console.log(t.id, frame);
  }
  acc += frames;
}
