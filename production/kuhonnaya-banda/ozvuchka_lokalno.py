import os, sys, time, json
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel

torch.set_num_threads(os.cpu_count() or 2)
MODEL = os.environ.get("M", "Qwen/Qwen3-TTS-12Hz-1.7B-Base")
REFS = {
    "tosha": ("tosha.mp3", "Спокойно. У меня план. Я делаю тост. Ты — чай. Делим поровну. Потому что я гений. Нет!"),
    "puzya": ("puzya.mp3", "Ребята, не ссорьтесь! Можно я помогу? Ой… кажется, я его впитала. Ура! Теперь хватит всем!"),
    "palych": ("palych.mp3", "Хлеб был у меня. Вы не спрашивали."),
    "kipish": ("golosa_obrazcy/kipish.wav", "Последний хлеб. Он МОЙ! А почему хлеб у тебя?!"),
    # Капа (кофемашина) — голос создан golos_kapy.py (VoiceDesign, seed 11)
    "kapa": ("golosa_obrazcy/kapa.wav", "Привет, мальчики. Я — Капа. Я делаю самый вкусный капучино на свете. Мне только нужно немного молока."),
}
SEED = int(os.environ.get("SEED", "7"))  # другой SEED — другой дубль
lines = json.load(open(sys.argv[1]))  # [[file, who, text], ...]
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
m = Qwen3TTSModel.from_pretrained(MODEL, device_map="cpu", dtype=torch.bfloat16)
prompts = {w: m.create_voice_clone_prompt(ref_audio=a, ref_text=t) for w, (a, t) in REFS.items()}
for name, who, text in lines:
    p = f"{out}/{name}.wav"
    if os.path.exists(p):
        continue
    t0 = time.time()
    torch.manual_seed(SEED)
    wavs, sr = m.generate_voice_clone(text=text, language="Russian", voice_clone_prompt=prompts[who])
    sf.write(p, np.asarray(wavs[0], dtype=np.float32), sr)
    print(name, who, f"{time.time()-t0:.0f}s", flush=True)
print("DONE")
