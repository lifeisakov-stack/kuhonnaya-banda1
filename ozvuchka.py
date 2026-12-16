# Озвучка «Кухонной банды» через Qwen3-TTS.
# Запускается в GitHub Actions (workflow «Озвучка Qwen»), результат — папка audio/.
#
# Реплики серии лежат в serii/NN.json (код для новой серии править не нужно).
# Запуск:  python ozvuchka.py --seriya 2 --dubli 3
#
# Что получается в audio/:
#   K1.wav, T1.wav, ...          — реплики (при --dubli 1)
#   K1_v1.wav, K1_v2.wav, ...    — несколько дублей на выбор (при --dubli > 1)
#   seriya_02.wav                — все реплики подряд (по первому дублю) — черновая дорожка для монтажа
#   seriya_02.srt                — субтитры с таймкодами к этой дорожке
#   kipish.wav                   — образец голоса Кипиша (только если его ещё нет в репозитории)
#
# Голоса:
#   Тоша, Пузя, Палыч — клонируются с образцов tosha.mp3, puzya.mp3, palych.mp3 (модель Base).
#   Кипиш — если в корне репозитория есть kipish.wav, клонируется с него (голос одинаковый во всех сериях).
#           Если нет — создаётся по описанию (модель VoiceDesign), а его образец сохраняется
#           в audio/kipish.wav. Положите этот файл в корень репозитория — и со следующего запуска
#           Кипиш будет звучать одинаково.

import argparse
import gc
import json
import os
import subprocess

import numpy as np
import soundfile as sf

OUT_DIR = "audio"
REF_DIR = "."      # образцы голосов лежат в корне репозитория
SERII_DIR = "serii"
LANG = "Russian"
PAUSE_SEC = 0.25   # пауза между репликами в общей дорожке серии
BASE_SEED = 101

# ---------------------------------------------------------------- образцы голосов
# Файл образца и точный текст, который в нём звучит (нужен для клонирования).
REFS = {
    "tosha": ("tosha.mp3", "Спокойно. У меня план. Я делаю тост. Ты — чай. Делим поровну. "
                           "Потому что я гений. Нет!"),
    "puzya": ("puzya.mp3", "Ребята, не ссорьтесь! Можно я помогу? Ой… кажется, я его впитала. "
                           "Ура! Теперь хватит всем!"),
    "palych": ("palych.mp3", "Хлеб был у меня. Вы не спрашивали."),
}

KIPISH_REF = "kipish.wav"
KIPISH_SAMPLE_TEXT = "Последний хлеб. Он мой! А почему хлеб у тебя? Всё, я закипаю!"
KIPISH_VOICE = ("Молодой мужской голос мультяшного персонажа, высокий, звонкий и очень эмоциональный. "
                "Вспыльчивый паникёр: говорит быстро, легко срывается на крик.")

KNOWN = set(REFS) | {"kipish"}


# ---------------------------------------------------------------- вспомогательное
def load_seriya(num):
    path = os.path.join(SERII_DIR, f"{num:02d}.json")
    if not os.path.exists(path):
        raise SystemExit(f"Нет файла серии {path}. Есть: {sorted(os.listdir(SERII_DIR))}")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    lines = data["repliki"]
    ids = [r["id"] for r in lines]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"В {path} повторяются id реплик: {ids}")
    for r in lines:
        if r["kto"] not in KNOWN:
            raise SystemExit(f"Неизвестный персонаж «{r['kto']}» в реплике {r['id']}. Допустимо: {sorted(KNOWN)}")
    return data


def to_wav(src, dst):
    """Любой аудиофайл -> wav 24 кГц моно (так образец надёжно читается)."""
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", "24000", dst], check=True)
    return dst


def take_name(line_id, take, dubli):
    return line_id if dubli == 1 else f"{line_id}_v{take}"


def save(name, wav, sr):
    wav = np.asarray(wav, dtype=np.float32)
    sf.write(os.path.join(OUT_DIR, f"{name}.wav"), wav, sr)
    print(f"   готово: {name}.wav ({len(wav) / sr:.1f} с)", flush=True)
    return wav


def resample(wav, sr_from, sr_to):
    if sr_from == sr_to:
        return wav
    n = int(round(len(wav) * sr_to / sr_from))
    return np.interp(np.linspace(0, len(wav), n, endpoint=False), np.arange(len(wav)), wav).astype(np.float32)


def srt_time(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_track(num, lines, first_takes):
    """Склеивает первые дубли в одну дорожку и пишет субтитры к ней."""
    sr = max(s for _, s in first_takes.values())
    pause = np.zeros(int(PAUSE_SEC * sr), dtype=np.float32)
    parts, subs, t = [], [], 0.0
    for i, r in enumerate(lines):
        wav, wsr = first_takes[r["id"]]
        wav = resample(wav, wsr, sr)
        dur = len(wav) / sr
        subs.append((t, t + dur, r["tekst"]))
        parts += [wav, pause]
        t += dur + PAUSE_SEC
    track = np.concatenate(parts[:-1]) if parts else np.zeros(0, dtype=np.float32)
    sf.write(os.path.join(OUT_DIR, f"seriya_{num:02d}.wav"), track, sr)
    with open(os.path.join(OUT_DIR, f"seriya_{num:02d}.srt"), "w", encoding="utf-8") as f:
        for i, (a, b, text) in enumerate(subs, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{text}\n\n")
    print(f"Дорожка серии: seriya_{num:02d}.wav ({len(track) / sr:.1f} с) + seriya_{num:02d}.srt", flush=True)


# ---------------------------------------------------------------- основная работа
def main():
    ap = argparse.ArgumentParser(description="Озвучка серии «Кухонной банды»")
    ap.add_argument("--seriya", type=int, default=int(os.environ.get("SERIYA", 1)), help="номер серии (файл serii/NN.json)")
    ap.add_argument("--dubli", type=int, default=int(os.environ.get("DUBLI", 1)), help="сколько дублей на реплику (1–5)")
    args = ap.parse_args()
    dubli = max(1, min(5, args.dubli))

    data = load_seriya(args.seriya)
    lines = data["repliki"]
    print(f"Серия {args.seriya}: «{data.get('nazvanie', '')}», реплик: {len(lines)}, дублей: {dubli}", flush=True)

    # Тяжёлые библиотеки грузим только после проверки файла серии — ошибки в JSON видны сразу.
    import torch
    from qwen_tts import Qwen3TTSModel

    os.makedirs(OUT_DIR, exist_ok=True)
    torch.set_num_threads(os.cpu_count() or 4)

    kipish_ref = os.path.join(REF_DIR, KIPISH_REF)
    kipish_cloned = os.path.exists(kipish_ref)
    first_takes = {}  # id -> (wav, sr) первого дубля

    # 1) Кипиш по описанию — только если его образца ещё нет
    if not kipish_cloned and any(r["kto"] == "kipish" for r in lines):
        print("Образца kipish.wav нет — создаю голос Кипиша по описанию (VoiceDesign)...", flush=True)
        design = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
                                               device_map="cpu", dtype=torch.float32)
        for r in lines:
            if r["kto"] != "kipish":
                continue
            emotion = r.get("emociya") or "эмоционально"
            print(f"-> {r['id']}: {r['tekst']}", flush=True)
            for take in range(1, dubli + 1):
                torch.manual_seed(BASE_SEED + take - 1)
                wavs, sr = design.generate_voice_design(text=r["tekst"], language=LANG,
                                                        instruct=f"{KIPISH_VOICE} Сейчас говорит {emotion}.")
                wav = save(take_name(r["id"], take, dubli), wavs[0], sr)
                if take == 1:
                    first_takes[r["id"]] = (wav, sr)
        torch.manual_seed(BASE_SEED)
        wavs, sr = design.generate_voice_design(text=KIPISH_SAMPLE_TEXT, language=LANG,
                                                instruct=f"{KIPISH_VOICE} Говорит эмоционально.")
        save("kipish", wavs[0], sr)
        print("!!! Положите audio/kipish.wav в корень репозитория — тогда в следующих сериях "
              "голос Кипиша будет тем же самым.", flush=True)
        del design
        gc.collect()

    # 2) Клонирование: Тоша, Пузя, Палыч (+ Кипиш, если есть его образец)
    refs = dict(REFS)
    if kipish_cloned:
        refs["kipish"] = (KIPISH_REF, KIPISH_SAMPLE_TEXT)
        print("Найден kipish.wav — Кипиш клонируется с образца "
              "(поле «emociya» в этом режиме не используется).", flush=True)
    to_clone = [r for r in lines if r["kto"] in refs and r["id"] not in first_takes]
    if to_clone:
        print("Загружаю модель Base (клонирование голосов)...", flush=True)
        clone = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",
                                              device_map="cpu", dtype=torch.float32)
        prompts = {}
        for who in sorted({r["kto"] for r in to_clone}):
            fname, ref_text = refs[who]
            wav_path = to_wav(os.path.join(REF_DIR, fname), os.path.join(OUT_DIR, f"_ref_{who}.wav"))
            prompts[who] = clone.create_voice_clone_prompt(ref_audio=wav_path, ref_text=ref_text)
            os.remove(wav_path)
        for r in to_clone:
            print(f"-> {r['id']}: {r['tekst']}", flush=True)
            for take in range(1, dubli + 1):
                torch.manual_seed(BASE_SEED + take - 1)
                wavs, sr = clone.generate_voice_clone(text=r["tekst"], language=LANG,
                                                      voice_clone_prompt=prompts[r["kto"]])
                wav = save(take_name(r["id"], take, dubli), wavs[0], sr)
                if take == 1:
                    first_takes[r["id"]] = (wav, sr)
        del clone
        gc.collect()

    # 3) Общая дорожка серии + субтитры
    build_track(args.seriya, lines, first_takes)
    print("Готово! Скачай архив с аудио внизу страницы запуска.", flush=True)


if __name__ == "__main__":
    main()
