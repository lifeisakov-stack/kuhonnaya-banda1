# Озвучка «Кухонная банда — Серия 1» через Qwen3-TTS (VoiceDesign)
# Запускается в GitHub Actions, результат — папка audio/ с WAV-файлами.

import os

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

MODEL_ID = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"
OUT_DIR = "audio"

# Постоянное описание голоса каждого персонажа.
# Одинаковое описание + одинаковый seed помогают голосу звучать похоже во всех репликах.
VOICES = {
    "bulk": {
        "seed": 101,
        "desc": "Низкий хрипловатый мужской голос пожилого ворчуна, гордый и важный, "
                "говорит неторопливо и с напором.",
    },
    "hrust": {
        "seed": 202,
        "desc": "Высокий молодой мужской голос, нервный и дрожащий, говорит очень быстро, "
                "тараторит, легко срывается на панику.",
    },
    "pena": {
        "seed": 303,
        "desc": "Мягкий звонкий женский голос милого мультяшного персонажа, "
                "добрый, наивный и ласковый.",
    },
}

# (имя файла, персонаж, эмоция, текст)
LINES = [
    ("01_bulk", "bulk", "сонно и довольно", "Ну наконец-то. Работа для настоящих профессионалов."),
    ("02_hrust", "hrust", "в панике, очень быстро", "Огонь! Там огонь! Бульк, ты перегреешься! Ты взорвёшься! Мы все сгорим!"),
    ("03_pena", "pena", "сонно, зевая", "М-м... кто сгорел?"),
    ("04_bulk", "bulk", "возмущённо и ворчливо", "Я? Взорвусь? Да я кипятил воду, когда ты ещё был коробкой из-под хлеба!"),
    ("05_hrust", "hrust", "обиженно", "Я не был коробкой! Я был... в коробке!"),
    ("06_bulk", "bulk", "закипая от злости, всё громче, срываясь на крик", "Я сейчас... за-ки-плю-у-у!"),
    ("07_pena", "pena", "испуганно и жалобно", "Ой, только не ругайтесь... мне от этого плохо..."),
    ("08_hrust", "hrust", "истошный испуганный крик", "А-а-а-а!"),
    ("09_bulk", "bulk", "глухо, как с набитым ртом", "М-м-мф."),
    ("10_hrust", "hrust", "шёпотом, неуверенно", "Я... спас нас?"),
    ("11_pena", "pena", "радостно и восторженно", "Ура! Давайте все обнимемся!"),
    ("13_hrust", "hrust", "гордо и важно", "Видите? Я же говорил, что всё будет хорошо."),
    ("14_bulk", "bulk", "возмущённо", "Ты говорил, что мы все сгорим!"),
]

# Реплика хором: генерируем двумя голосами и смешиваем
CHORUS = ("12_both", ["bulk", "hrust"], "возмущённо, протяжно", "Пена-а-а!")


def speak(model, voice_key, emotion, text):
    voice = VOICES[voice_key]
    torch.manual_seed(voice["seed"])
    instruct = f"{voice['desc']} Сейчас говорит {emotion}."
    wavs, sr = model.generate_voice_design(text=text, language="Russian", instruct=instruct)
    return np.asarray(wavs[0], dtype=np.float32), sr


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)

    print("Загружаю модель (первый раз скачивается несколько ГБ)...", flush=True)
    model = Qwen3TTSModel.from_pretrained(MODEL_ID, device_map="cpu", dtype=torch.float32)

    for name, voice_key, emotion, text in LINES:
        print(f"-> {name}: {text}", flush=True)
        wav, sr = speak(model, voice_key, emotion, text)
        sf.write(os.path.join(OUT_DIR, f"{name}.wav"), wav, sr)

    name, voice_keys, emotion, text = CHORUS
    print(f"-> {name} (хор): {text}", flush=True)
    parts = []
    for key in voice_keys:
        wav, sr = speak(model, key, emotion, text)
        sf.write(os.path.join(OUT_DIR, f"{name}_{key}.wav"), wav, sr)
        parts.append(wav)
    length = max(len(p) for p in parts)
    mix = sum(np.pad(p, (0, length - len(p))) for p in parts) / len(parts)
    sf.write(os.path.join(OUT_DIR, f"{name}.wav"), mix, sr)

    print("Готово! Все файлы в папке audio/", flush=True)


if __name__ == "__main__":
    main()
