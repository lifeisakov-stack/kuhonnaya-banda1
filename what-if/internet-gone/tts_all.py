# Narration for "What If You Were the Last Man on Earth" via Qwen3-TTS CustomVoice (speaker Aiden)
import json, os, sys, time, torch, soundfile as sf, numpy as np
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
SPK = "aiden"
INS = ("Speak with high energy and charisma, like an excited YouTube storyteller: confident, playful, "
       "punchy emphasis, lively and dynamic.")
only = set(sys.argv[1:])
lines = json.load(open("script.json"))
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cpu", dtype=torch.float32)
for ln in lines:
    out = f"public/audio/{ln['id']}.wav"
    if only and ln['id'] not in only: continue
    if not only and os.path.exists(out): continue
    t = time.time(); torch.manual_seed(int(ln.get('seed', 1)))
    w, sr = m.generate_custom_voice(text=ln['text'], language="English", speaker=SPK, instruct=ln.get('ins', INS))
    sf.write(out, np.asarray(w[0], dtype=np.float32), sr)
    print(ln['id'], round(time.time() - t, 1), round(len(w[0]) / sr, 1), flush=True)
print("ALL DONE", flush=True)
