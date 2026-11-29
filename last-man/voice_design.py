import sys, time, torch, soundfile as sf, numpy as np
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
INSTRUCT = ("Gender: male. Age: about 30 years old, an adult man. Voice: deep, rich, warm male baritone, low pitch. "
            "Style: charismatic, high-energy American YouTube narrator telling an exciting 'What If' story; confident, playful, "
            "dynamic intonation with punchy emphasis, enthusiastic and fast-paced, like a movie trailer host who is having fun. Clean studio microphone.")
TEXT = ("Because overnight, every single man on planet Earth has vanished. All four billion of them. "
        "Every last one... except you! And for about five minutes, that sounds like the greatest thing that has ever happened to you.")
t=time.time()
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
print("load", time.time()-t, flush=True)
for seed in [int(x) for x in sys.argv[1:]]:
    t=time.time(); torch.manual_seed(seed)
    w, sr = m.generate_voice_design(text=TEXT, language="English", instruct=INSTRUCT)
    a=np.asarray(w[0],dtype=np.float32); sf.write(f"tts_out/male_{seed}.wav", a, sr)
    print(seed, "gen", round(time.time()-t,1), "dur", round(len(a)/sr,1), flush=True)
