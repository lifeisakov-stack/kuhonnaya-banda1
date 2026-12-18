# Графика «Кухонной банды»

Эталон внешности — видео серии 1 (kuhonnaya_banda_ep1.mp4). Формы героев менять нельзя.

- `geroi.py` — герои (Кипиш, Тоша, Пузя, Палыч), кухня, комната Палыча, субтитры. Кадр 1080x1920.
- `anim.py` — движок: кадры по озвучке, рот по громкости, подсветка слов, звуки, сборка MP4.
- `episodes.py` — серии «Диета», «Кто громче», «Селфи» (пример, как описывать новые).

Нужно: python3, Pillow, numpy, soundfile, scipy, rsvg-convert, ffmpeg, шрифт Open Sans.
Озвучка: `ozvuchka_lokalno.py` (Qwen3-TTS, клонирование с образцов; голос Кипиша — golosa_obrazcy/kipish.wav, вырезан из серии 1).
Капа (с серии «Новенькая») — golosa_obrazcy/kapa.wav, создан `golos_kapy.py` (VoiceDesign). `SEED=…` даёт другой дубль — делайте 2 и выбирайте по Whisper.
- Серия «Тайный Санта» (`episodes.py santa`) — ночная кухня с гирляндой, снег в окне; новогодние `garland`, `gift`, `ribbon_bow`, `santa_hat` в `geroi.py`.
- Серия «Пароль от Wi-Fi» (`episodes.py wifi`, 04.12.2026) — пример немого кадра с экраном телефона и двойного поворота в финале.

- Серия «Новенькая 2» (`episodes.py novenkaya2`, 07.12.2026) — Капа выбирает Пузю; в `geroi.py`: `puzya(milk=…)`, `toast_heart`, `bubble_heart`, `rain_cloud`, `big_cup`.

Запуск на чистом сервере: `apt-get update && apt-get install -y librsvg2-bin fonts-open-sans && pip install soundfile scipy pillow numpy`.
Озвучка на CPU: `pip install "torch==2.11.*" "torchaudio==2.11.*" --index-url https://download.pytorch.org/whl/cpu && pip install qwen-tts openai-whisper` — версии torch и torchaudio должны совпадать, иначе qwen_tts падает на `_torchaudio.so`. 14 реплик ≈ 3 мин на 4 ядрах.
Пути к озвучке и рабочей папке — переменные `KB_AUDIO` и `KB_WORK` (по умолчанию /home/claude/...).

- Серия «Кофеин» (`episodes.py kofein`, 18.12.2026) — Пузя выпила эспрессо Капы; в `geroi.py`: `puzya(coffee=…)`, глаза `eyes="spiral"` (угол — `look[0]`). Звуки серии: `squeak`, `bubbles_sfx`, `jitter_sfx`, `yawn`.
