#!/bin/bash
# Renders the video silently in resumable chunks to out/chunks/, then concatenates to out/video_only.mp4
set -e
CHROME=${CHROME:-$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | head -1)}
TOTAL=$(node -e "const t=require('./src/timings.json');const E=require('./src/extra.json');console.log(t.reduce((a,x)=>a+Math.ceil((x.dur+.35+(E[x.id]||0))*30)+4,0))")
STEP=1500
mkdir -p out/chunks
npx remotion bundle src/index.ts --out-dir out/bundle --log=error >/dev/null 2>&1 || true
SRC=out/bundle; [ -f out/bundle/index.html ] || SRC=src/index.ts
for ((s=0; s<TOTAL; s+=STEP)); do
  e=$((s+STEP-1)); [ $e -ge $TOTAL ] && e=$((TOTAL-1))
  f=$(printf "out/chunks/c%05d.mp4" $s)
  [ -f "$f" ] && continue
  npx remotion render $SRC InternetGone "$f.tmp.mp4" --frames=$s-$e --muted --concurrency=4 --crf=17 --timeout=120000 \
     --browser-executable=$CHROME --log=error > out/chunk.log 2>&1
  mv "$f.tmp.mp4" "$f"; echo "chunk $s-$e done"
done
ls out/chunks/c*.mp4 | sed "s/^/file '..\//;s/$/'/" | sed "s#'../out/#'../#" > out/chunks/list.txt
(cd out/chunks && ls c*.mp4 | sed "s/.*/file '&'/" > list.txt)
ffmpeg -v error -y -f concat -safe 0 -i out/chunks/list.txt -c copy out/video_only.mp4
echo "TOTAL $TOTAL frames -> video_only.mp4"
