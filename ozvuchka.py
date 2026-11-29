# Озвучка «Кухонной банды» через Qwen3-TTS.
# Запускается в GitHub Actions (workflow «Озвучка Qwen»), результат — папка audio/ с WAV.
# Какую серию озвучить, задаёт переменная EPISODE (по умолчанию seriya1):
#   seriya1          — «Серия 1. Последний ломтик»
#   russian_is_easy         — тренд «Russian is easy», песенка-скороговорка + видео
#                             (сценарий в russian_is_easy.md, видео собирает video_russian_is_easy.py)
#   russian_is_easy_scenki  — первая версия: сценки-диалоги
#
# Голоса:
#   Тоша, Пузя, Палыч — клонируются с образцов tosha.mp3, puzya.mp3, palych.mp3 (модель Base).
#   Кипиш — создаётся по описанию (модель VoiceDesign), его образец сохраняется
#           в audio/kipish_obrazec.wav, чтобы в следующих сериях клонировать и его.

import gc
import os
import subprocess

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

OUT_DIR = "audio"
REF_DIR = "."  # образцы лежат в корне репозитория
LANG = "Russian"

# ---------------------------------------------------------------- образцы голосов
# Файл в golosa/ и точный текст, который в нём звучит (нужен для клонирования).
REFS = {
    "tosha": ("tosha.mp3", "Спокойно. У меня план. Я делаю тост. Ты — чай. Делим поровну. "
                           "Потому что я гений. Нет!"),
    "puzya": ("puzya.mp3", "Ребята, не ссорьтесь! Можно я помогу? Ой… кажется, я его впитала. "
                           "Ура! Теперь хватит всем!"),
    "palych": ("palych.mp3", "Хлеб был у меня. Вы не спрашивали."),
}

# Голос Кипиша, вырезанный из серии 1: начиная со второй серии Кипиш клонируется с него,
# как остальные (в серии 1 — по описанию, как было).
KIPISH_REF = ("golosa_obrazcy/kipish.wav", "Последний хлеб. Он МОЙ! А почему хлеб у тебя?!")

KIPISH_VOICE = ("Молодой мужской голос мультяшного персонажа, высокий, звонкий и очень эмоциональный. "
                "Вспыльчивый паникёр: говорит быстро, легко срывается на крик.")
KIPISH_SEED = 101

# ---------------------------------------------------------------- реплики
# (имя файла, персонаж, эмоция для Кипиша, текст)
EPISODES = {
    "seriya1": [
        ("K1", "kipish", "возбуждённо и громко, с напором", "Последний хлеб. Он МОЙ!"),
        ("T1", "tosha", None, "Спокойно. У меня план."),
        ("T2", "tosha", None, "Я делаю тост. Ты — чай. Делим поровну."),
        ("K2", "kipish", "подозрительно, с возмущением", "А почему хлеб у тебя?!"),
        ("T3", "tosha", None, "Потому что я гений."),
        ("K3", "kipish", "в ярости, срываясь на крик", "Всё. Я ЗАКИПАЮ!"),
        ("P1", "puzya", None, "Ребята, не ссорьтесь! Можно я помогу?"),
        ("K4", "kipish", "громко кричит", "НЕТ!"),
        ("T4", "tosha", None, "НЕТ!"),
        ("P2", "puzya", None, "Ой… кажется, я его впитала."),
        ("PAL", "palych", None, "Хлеб был у меня. Вы не спрашивали."),
        ("P3", "puzya", None, "Ура! Теперь хватит всем!"),
    ],
    "russian_is_easy_scenki": [
        ("RE_T1", "tosha", None, "Русский язык — это легко."),
        ("RE_T2", "tosha", None, "Я делаю тост."),
        ("RE_T3", "tosha", None, "А теперь — тост! За нас!"),
        ("RE_K1", "kipish", "гордо и торжественно", "Я — чайник!"),
        ("RE_T4", "tosha", None, "Ты — чайник."),
        ("RE_K2", "kipish", "в ярости, срываясь на крик", "Всё. Я ЗАКИПАЮ!"),
        ("RE_T5", "tosha", None, "Пузя, ты поможешь?"),
        ("RE_P1", "puzya", None, "Да нет, наверное…"),
        ("RE_PAL1", "palych", None, "Хлеб — мой."),
        ("RE_P2", "puzya", None, "Мой? Хорошо, мою!"),
        ("RE_P3", "puzya", None, "Ой… кажется, я его опять впитала."),
        ("RE_PAL2", "palych", None, "Я сказал — мой. А не мой."),
        ("RE_T6", "tosha", None, "Ну что, русский — это легко?"),
        ("RE_K3", "kipish", "саркастично, с усталым вздохом", "Ну да, конечно."),
    ],
    "russian_is_easy": [
        # вступление
        ("V01", "tosha", None, "Русский — это легко, да?"),
        ("V02", "tosha", None, "Что значит «есть»?"),
        # словарик
        ("V03", "kipish", "радостно и звонко, одним словом", "Есть!"),
        ("V04", "tosha", None, "Есть!"),
        ("V05", "puzya", None, "Есть!"),
        ("V06", "palych", None, "Мой."),
        ("V07", "puzya", None, "Мой!"),
        ("V08", "palych", None, "Не мой."),
        ("V09", "tosha", None, "Хлеб."),
        # попробуй
        ("V10", "tosha", None, "А теперь попробуй!"),
        ("V11", "kipish", "с любопытством, быстро", "Есть есть есть?"),
        ("V12", "tosha", None, "Есть! Есть есть есть!"),
        ("V13", "palych", None, "Хлеб — мой."),
        ("V14", "puzya", None, "Мой? Мою!"),
        ("V15", "palych", None, "Мой — не мой!"),
        # финальная скороговорка
        ("V16", "kipish", "весело и ритмично, нараспев, как скороговорку под музыку, с чёткими паузами между фразами",
         "Есть есть есть? Есть! Есть есть есть! Хлеб мой? Мой! Мой — не мой!"),
        # концовка
        ("V17", "puzya", None, "Ой… я его опять впитала."),
    ],
}
EPISODE = os.environ.get("EPISODE", "seriya1")
LINES = EPISODES[EPISODE]
KIPISH_CLONE = EPISODE != "seriya1" and os.path.exists(KIPISH_REF[0])
if KIPISH_CLONE:
    REFS["kipish"] = KIPISH_REF
KIPISH_SAMPLE_TEXT = "Последний хлеб. Он мой! А почему хлеб у тебя? Всё, я закипаю!"


def to_wav(src, dst):
    """mp3 -> wav 24 кГц моно (так образец надёжно читается)."""
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", "24000", dst], check=True)
    return dst


def save(name, wav, sr):
    sf.write(os.path.join(OUT_DIR, f"{name}.wav"), np.asarray(wav, dtype=np.float32), sr)
    print(f"   готово: {name}.wav", flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"Серия: {EPISODE}, реплик: {len(LINES)}", flush=True)
    torch.set_num_threads(os.cpu_count() or 4)

    # 1) Кипиш — по описанию (только в серии 1; дальше — клон с golosa_obrazcy/kipish.wav)
    if not KIPISH_CLONE:
        design_kipish()

    clone_others()

    print(f"Готово! Скачай архив ozvuchka-audio-{EPISODE} внизу страницы запуска.", flush=True)


def design_kipish():
    print("Загружаю модель VoiceDesign (для Кипиша)...", flush=True)
    design = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
                                           device_map="cpu", dtype=torch.float32)
    for name, who, emotion, text in LINES:
        if who != "kipish":
            continue
        print(f"-> {name}: {text}", flush=True)
        torch.manual_seed(KIPISH_SEED)
        wavs, sr = design.generate_voice_design(text=text, language=LANG,
                                                instruct=f"{KIPISH_VOICE} Сейчас говорит {emotion}.")
        save(name, wavs[0], sr)
    torch.manual_seed(KIPISH_SEED)
    wavs, sr = design.generate_voice_design(text=KIPISH_SAMPLE_TEXT, language=LANG,
                                            instruct=f"{KIPISH_VOICE} Говорит эмоционально.")
    save("kipish_obrazec", wavs[0], sr)
    del design
    gc.collect()


def clone_others():
    # 2) Тоша, Пузя, Палыч (и Кипиш, если есть его образец) — клонирование с образцов
    print("Загружаю модель Base (клонирование голосов)...", flush=True)
    clone = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",
                                          device_map="cpu", dtype=torch.float32)
    prompts = {}
    for who, (fname, ref_text) in REFS.items():
        wav_path = to_wav(os.path.join(REF_DIR, fname), os.path.join(OUT_DIR, f"_ref_{who}.wav"))
        prompts[who] = clone.create_voice_clone_prompt(ref_audio=wav_path, ref_text=ref_text)
    for name, who, _, text in LINES:
        if who not in prompts:
            continue
        print(f"-> {name}: {text}", flush=True)
        wavs, sr = clone.generate_voice_clone(text=text, language=LANG, voice_clone_prompt=prompts[who])
        save(name, wavs[0], sr)
    for who in REFS:
        os.remove(os.path.join(OUT_DIR, f"_ref_{who}.wav"))


if __name__ == "__main__":
    main()
