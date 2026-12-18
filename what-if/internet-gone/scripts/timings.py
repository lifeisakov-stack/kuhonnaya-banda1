# Builds src/timings.json from public/audio/*.wav (falls back to word-count estimate)
import json, os, wave
s = json.load(open('script.json'))
out = []
for x in s:
    p = f"public/audio/{x['id']}.wav"
    if os.path.exists(p):
        with wave.open(p) as w: dur = w.getnframes() / w.getframerate()
        has = True
    else:
        dur = len(x['text'].split()) / 2.6; has = False
    out.append({"id": x['id'], "dur": round(dur, 3), "audio": has})
json.dump(out, open('src/timings.json', 'w'), indent=1)
print(sum(o['dur'] for o in out), sum(o['audio'] for o in out))
