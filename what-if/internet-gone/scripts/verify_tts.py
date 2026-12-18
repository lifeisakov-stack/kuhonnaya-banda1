# Transcribes every narration clip with Whisper and flags clips that don't match the script.
import json, re, sys, difflib
from faster_whisper import WhisperModel
import librosa
m = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("-", " ")).split()
NUM = {"4":"four","5":"five","95":"ninety five","90":"ninety","30,000":"thirty thousand","6":"six","7:12":"seven twelve","50":"fifty","100":"hundred","24/7":"twenty four seven","10":"ten"}
bad = []
for ln in json.load(open("script.json")):
    y, _ = librosa.load(f"public/audio/{ln['id']}.wav", sr=16000)
    segs, _ = m.transcribe(y, beam_size=3)
    txt = " ".join(s.text for s in segs)
    a, b = norm(ln["text"]), norm(txt)
    r = difflib.SequenceMatcher(None, a, b).ratio()
    flag = "  <-- CHECK" if r < 0.85 else ""
    if flag: bad.append(ln["id"])
    print(f"{ln['id']} {r:.2f} {len(y)/16000:.1f}s{flag}\n   {txt.strip()}", flush=True)
print("BAD:", " ".join(bad))
