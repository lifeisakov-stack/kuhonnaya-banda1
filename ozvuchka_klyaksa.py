# Озвучка «Ластик, Точилка и Клякса — Серия 1. Знакомство» через Qwen3-TTS.
# Запускается в GitHub Actions (workflow «Озвучка Qwen — Клякса»), результат — папка audio_klyaksa/ с WAV.
#
# Мультфильм почти без слов: персонажи издают звуки, междометия и короткие возгласы.
#
# Как получаются голоса:
#   1) Модель VoiceDesign создаёт по описанию образец голоса каждого героя
#      (сохраняется как audio_klyaksa/obrazec_<герой>.wav — пригодится для следующих серий).
#   2) Модель Base клонирует голос с этого образца и озвучивает все реплики серии,
#      поэтому тембр у героя одинаковый во всех репликах.

import gc
import os

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

OUT_DIR = "audio_klyaksa"
LANG = "Russian"

# ---------------------------------------------------------------- голоса героев
# герой: (описание голоса, текст образца, seed)
VOICES = {
    "lastik": (
        "Мужской мультяшный голос среднего тона, немного гнусавый и ворчливый. "
        "Педантичный аккуратист-чистюля: говорит отрывисто, часто недовольно хмыкает.",
        "Хм! Вжик-вжик. Ну вот, опять пятно. Хм-м! Вжик-вжик-вжик. Идеально.",
        201,
    ),
    "tochilka": (
        "Звонкий высокий женский мультяшный голос, очень быстрый и энергичный. "
        "Гиперактивная изобретательница: тараторит, восторженно взвизгивает.",
        "Щёлк-щёлк! О! Идея! Вз-з-з-зинь! Сейчас будет острее и лучше! Ура!",
        202,
    ),
    "klyaksa": (
        "Детский мягкий мультяшный голос, булькающий и смешливый, как у малыша. "
        "Весёлая неуклюжая клякса: часто хихикает, говорит протяжно и ласково.",
        "Плюх! Хи-хи-хи! Бль-бль-бль! Привет-привет! Обнимашки! Хи-хи!",
        203,
    ),
}

# ---------------------------------------------------------------- реплики серии 1
# (имя файла, герой, текст) — по раскадровке серии «Знакомство»
LINES = [
    ("01_L_dovolno",     "lastik",   "Вжик-вжик-вжик. Хм!"),
    ("02_K_plyukh",      "klyaksa",  "Плюх! Хи-хи! Бль-бль-бль!"),
    ("03_L_shok",        "lastik",   "А?! Э-э-э… Ы-ы-ы!"),
    ("04_L_tret",        "lastik",   "Вжик-вжик-вжик-вжик-вжик!"),
    ("05_T_ideya",       "tochilka", "Щёлк-щёлк! О! Вз-з-з-зинь!"),
    ("06_L_ostryi",      "lastik",   "Ой. Ой-ой-ой!"),
    ("07_L_krik",        "lastik",   "А-а-а-а-а!"),
    ("08_T_krik",        "tochilka", "А-а-а-а-а!"),
    ("09_K_krik",        "klyaksa",  "А-а-а-а-а!"),
    ("10_K_geroi",       "klyaksa",  "Хоп! Э-э-эх! Держу!"),
    ("11_L_ustal",       "lastik",   "Фу-у-ух…"),
    ("12_T_ustala",      "tochilka", "Фу-у-ух…"),
    ("13_K_obnimashki",  "klyaksa",  "Бль-бль-бль! Мм-м-м!"),
    ("14_L_o_net",       "lastik",   "О нет!"),
    ("15_T_o_net",       "tochilka", "О нет!"),
    ("16_K_o_net",       "klyaksa",  "О нет!"),
]


def save(name, wav, sr):
    path = os.path.join(OUT_DIR, f"{name}.wav")
    sf.write(path, np.asarray(wav, dtype=np.float32), sr)
    print(f"   готово: {name}.wav", flush=True)
    return path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)

    # 1) Образцы голосов — по описанию
    print("Загружаю модель VoiceDesign (создание голосов)...", flush=True)
    design = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
                                           device_map="cpu", dtype=torch.float32)
    samples = {}
    for who, (instruct, sample_text, seed) in VOICES.items():
        print(f"-> образец голоса: {who}", flush=True)
        torch.manual_seed(seed)
        wavs, sr = design.generate_voice_design(text=sample_text, language=LANG, instruct=instruct)
        samples[who] = save(f"obrazec_{who}", wavs[0], sr)
    del design
    gc.collect()

    # 2) Все реплики — клонированием с образцов
    print("Загружаю модель Base (клонирование голосов)...", flush=True)
    clone = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",
                                          device_map="cpu", dtype=torch.float32)
    prompts = {
        who: clone.create_voice_clone_prompt(ref_audio=samples[who], ref_text=VOICES[who][1])
        for who in VOICES
    }
    for name, who, text in LINES:
        print(f"-> {name}: {text}", flush=True)
        wavs, sr = clone.generate_voice_clone(text=text, language=LANG, voice_clone_prompt=prompts[who])
        save(name, wavs[0], sr)

    print("Готово! Скачай архив ozvuchka-klyaksa-audio внизу страницы запуска.", flush=True)


if __name__ == "__main__":
    main()
