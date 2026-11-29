import sys, time, torch, soundfile as sf, numpy as np
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
TEXT = ("Because overnight, every single man on planet Earth has vanished. All four billion of them. "
        "Every last one... except you! And for about five minutes, that sounds like the greatest thing that has ever happened to you.")
INS = "Speak with high energy and charisma, like an excited YouTube storyteller: confident, playful, punchy emphasis, lively and dynamic."
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cpu", dtype=torch.float32)
try: print("speakers:", m.get_supported_speakers())
except Exception as e: print("no list", e)
for spk in sys.argv[1:]:
    t=time.time(); torch.manual_seed(1)
    w, sr = m.generate_custom_voice(text=TEXT, language="English", speaker=spk, instruct=INS)
    a=np.asarray(w[0],dtype=np.float32); sf.write(f"tts_out/cv_{spk}.wav", a, sr)
    print(spk, "gen", round(time.time()-t,1), "dur", round(len(a)/sr,1), flush=True)
