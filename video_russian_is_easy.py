# Видео «Кухонная банда — Russian is easy» (9:16, 720x1280, 30 к/с).
#
# Берёт озвучку из audio/V01.wav … audio/V17.wav (её делает ozvuchka.py, серия russian_is_easy),
# рисует героев, подписи, карточки и караоке, сочиняет фоновую «польку» и собирает
# video/russian_is_easy.mp4 через ffmpeg.
#
# Запуск: python video_russian_is_easy.py

import math
import os
import re
import subprocess

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

AUDIO_DIR = "audio"
OUT_DIR = "video"
OUT_FILE = os.path.join(OUT_DIR, "russian_is_easy.mp4")

W, H, FPS = 720, 1280, 30
SS = 2  # рисуем в 2 раза крупнее и уменьшаем — так линии гладкие
BPM = 112

# ------------------------------------------------------------------ цвета
BG = (251, 236, 212)
INK = (43, 37, 34)
GREEN = (46, 104, 43)
ORANGE = (232, 112, 38)
ORANGE_FADED = (241, 196, 160)
WOOD = (186, 122, 70)
GZHEL = (38, 84, 170)
WHITE = (255, 255, 255)
BLUSH = (247, 160, 160)

# ------------------------------------------------------------------ шрифты
FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
]
EMOJI_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
    "/usr/share/fonts/noto/NotoColorEmoji.ttf",
]
FONT_FILE = next(p for p in FONT_PATHS if os.path.exists(p))
EMOJI_FILE = next((p for p in EMOJI_PATHS if os.path.exists(p)), None)
_fonts = {}


def font(size):
    size = int(size * SS)
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT_FILE, size)
    return _fonts[size]


_emoji = {}


def emoji(ch, size):
    """Цветной эмодзи как RGBA-картинка (или None, если шрифта нет)."""
    if not EMOJI_FILE:
        return None
    key = (ch, size)
    if key not in _emoji:
        f = ImageFont.truetype(EMOJI_FILE, 109)
        im = Image.new("RGBA", (160, 160))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox())
        s = int(size * SS)
        _emoji[key] = im.resize((s, int(s * im.height / im.width)), Image.LANCZOS)
    return _emoji[key]


# ------------------------------------------------------------------ сценарий
# Герои стоят на столе слева направо.
CHAR_X = {"tosha": -450, "kipish": -150, "puzya": 150, "palych": 450}

# Каждый сегмент: файл, кто говорит, кадр, тип подписи и её данные.
#   kind="line"  : top — английская подпись (проявляется по словам), sub — русская внизу
#   kind="ru"    : top — русская фраза (по словам, оранжевым), sub — английский перевод внизу
#   kind="vocab" : en — английское слово, ru — русское, card — (эмодзи, «eat», «есть»)
#   kind="header": крупная надпись без перевода
#   kind="karaoke": финальная скороговорка
SEGMENTS = [
    dict(f="V01", who="tosha", shot="wide", kind="line",
         top="Russian is easy, right?", sub="Русский — это легко, да?"),
    dict(f="V02", who="tosha", shot="close", kind="line",
         top='How do you say "to eat" in Russian?', sub="Как сказать «есть» по-русски?"),
    dict(f="V03", who="kipish", shot="close", kind="vocab", en="Eat", ru="Есть", card=("🍴", "eat", "есть")),
    dict(f="V04", who="tosha", shot="close", kind="vocab", en="There is", ru="Есть", card=("👉", "there is", "есть")),
    dict(f="V05", who="puzya", shot="close", kind="vocab", en="Yes, sir!", ru="Есть!", card=("🫡", "yes, sir", "есть")),
    dict(f="V06", who="palych", shot="close", kind="vocab", en="Mine", ru="Мой", card=("🙋", "mine", "мой")),
    dict(f="V07", who="puzya", shot="close", kind="vocab", en="Wash it!", ru="Мой!", card=("🧽", "wash", "мой")),
    dict(f="V08", who="palych", shot="close", kind="vocab", en="Don't wash", ru="Не мой", card=("🙅", "don't wash", "не мой")),
    dict(f="V09", who="tosha", shot="close", kind="vocab", en="Bread", ru="Хлеб", card=("🍞", "bread", "хлеб")),
    dict(f="V10", who="tosha", shot="wide", kind="header", top="Try this"),
    dict(f="V11", who="kipish", shot="close", kind="ru", top="Есть есть есть?", sub="Is there anything to eat?"),
    dict(f="V12", who="tosha", shot="close", kind="ru", top="Есть! Есть есть есть!",
         sub="Yes, sir! There is something to eat!"),
    dict(f="V13", who="palych", shot="close", kind="ru", top="Хлеб — мой.", sub="The bread is mine."),
    dict(f="V14", who="puzya", shot="close", kind="ru", top="Мой? Мою!", sub="Wash it? I'll wash it!"),
    dict(f="V15", who="palych", shot="close", kind="ru", top="Мой — не мой!", sub="It's MINE — don't wash it!"),
    dict(f="V16", who="kipish", shot="karaoke", kind="karaoke",
         lines=["Есть есть есть?", "Есть! Есть есть есть!", "Хлеб мой? Мой!", "Мой — не мой!"],
         subs=["Anything to eat? Yes, sir! There is!", "Is the bread mine? Wash it!", "It's mine — don't wash it!"]),
    dict(f="V17", who="puzya", shot="close", kind="line",
         top="Oops… I absorbed it again.", sub="Ой… я его опять впитала."),
]
PAD = {"line": (0.25, 0.35), "ru": (0.15, 0.35), "vocab": (0.55, 0.35),
       "header": (0.2, 0.3), "karaoke": (0.3, 0.6)}
END_CARD = 2.2


# ------------------------------------------------------------------ звук
def load_voice(name):
    wav, sr = sf.read(os.path.join(AUDIO_DIR, f"{name}.wav"), dtype="float32", always_2d=False)
    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    # обрезаем тишину по краям
    thr = 0.02 * (np.abs(wav).max() + 1e-9)
    idx = np.where(np.abs(wav) > thr)[0]
    if len(idx):
        wav = wav[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.06 * sr)]
    return wav, sr


def pluck(freq, dur, sr, bright=0.5):
    """Щипок струны (алгоритм Карплуса-Стронга) — звучит как балалайка."""
    n = int(dur * sr)
    period = max(2, int(sr / freq))
    rng = np.random.default_rng(int(freq * 1000))
    buf = rng.uniform(-1, 1, period).astype(np.float32)
    out = np.empty(n, dtype=np.float32)
    decay = 0.996
    for i in range(n):
        j = i % period
        out[i] = buf[j]
        buf[j] = decay * (bright * buf[j] + (1 - bright) * buf[(j + 1) % period])
    return out * np.linspace(1, 0.2, n, dtype=np.float32)


def kick(sr):
    t = np.arange(int(0.18 * sr)) / sr
    f = 50 + 90 * np.exp(-t * 30)
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 18)).astype(np.float32)


def hat(sr, length=0.05):
    n = int(length * sr)
    rng = np.random.default_rng(7)
    x = rng.uniform(-1, 1, n).astype(np.float32)
    x = np.diff(x, prepend=0)  # грубый фильтр верхних частот
    return x * np.exp(-np.arange(n) / sr * 70).astype(np.float32)


def bell(sr, f0=1568, length=0.8):
    t = np.arange(int(length * sr)) / sr
    x = np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 2.76 * t) + 0.25 * np.sin(2 * np.pi * f0 * 5.4 * t)
    return (x * np.exp(-t * 6) / 1.75).astype(np.float32)


def add(dst, src, at, gain=1.0):
    i = int(at)
    if i >= len(dst):
        return
    src = src[: len(dst) - i]
    dst[i: i + len(src)] += src * gain


def note(name):
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    semis = names[name[0]] + (1 if "#" in name else 0)
    octave = int(name[-1])
    return 440.0 * 2 ** ((semis - 9 + 12 * (octave - 4)) / 12)


def make_music(total, sr):
    """Весёлая «полька»: бас на 1 и 3, аккорд-щипок на 2 и 4, тарелочка на восьмых."""
    out = np.zeros(int(total * sr) + sr, dtype=np.float32)
    beat = 60 / BPM
    prog = [("A2", ["A3", "C4", "E4"]), ("D2", ["D4", "F4", "A4"]),
            ("E2", ["E3", "G#3", "B3"]), ("A2", ["A3", "C4", "E4"])]
    melody = ["E5", "E5", "D5", "C5", "D5", "D5", "C5", "B4", "B4", "C5", "D5", "B4", "C5", "A4", "A4", "A4"]
    k, hh = kick(sr), hat(sr)
    cache = {}

    def pl(n, d, b):
        key = (n, d, b)
        if key not in cache:
            cache[key] = pluck(note(n), d, sr, b)
        return cache[key]

    n_beats = int(total / beat) + 2
    for i in range(n_beats):
        t = i * beat * sr
        bass, chord = prog[(i // 4) % 4]
        if i % 2 == 0:
            add(out, pl(bass, 0.45, 0.6), t, 0.55)
            add(out, k, t, 0.5)
        else:
            for c in chord:
                add(out, pl(c, 0.3, 0.4), t, 0.22)
        add(out, hh, t + beat * sr / 2, 0.08)
        add(out, pl(melody[i % 16], beat * 0.9, 0.5), t, 0.16)  # мелодия-подголосок
    return out


# ------------------------------------------------------------------ временная шкала
def build_timeline():
    segs, voices, sr = [], {}, None
    t = 0.6  # в начале — «дзынь» тостера
    for s in SEGMENTS:
        wav, sr = load_voice(s["f"])
        pre, post = PAD[s["kind"]]
        seg = dict(s, start=t, v0=t + pre, v1=t + pre + len(wav) / sr)
        seg["end"] = seg["v1"] + post
        segs.append(seg)
        voices[s["f"]] = wav
        t = seg["end"]
    return segs, voices, sr, t + END_CARD


def envelope(wav, sr):
    """Громкость по кадрам (0..1) — чтобы рот открывался в такт речи."""
    hop = sr // FPS
    n = max(1, len(wav) // hop)
    env = np.array([np.sqrt(np.mean(wav[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    ref = np.percentile(env, 90) + 1e-9
    return np.clip(env / ref, 0, 1)


def word_times(text, v0, v1):
    """Примерное время начала каждого слова — по числу гласных и паузам на знаках препинания."""
    words = text.split()
    weights, pauses = [], []
    for w in words:
        weights.append(max(1, len(re.findall(r"[аеёиоуыэюяaeiouy]", w.lower()))))
        pauses.append(0.8 if re.search(r"[?!.…—]$", w) else 0.0)
    total = sum(weights) + sum(pauses[:-1])
    unit = (v1 - v0) / max(total, 1e-9)
    times, t = [], v0
    for w, p in zip(weights, pauses):
        times.append(t)
        t += (w + p) * unit
    return words, times


# ------------------------------------------------------------------ камера и рисование
class Cam:
    def __init__(self, cx, z, ground_y):
        self.cx, self.z, self.gy = cx, z, ground_y

    def T(self, x, y):
        return ((x - self.cx) * self.z + W / 2) * SS, (y * self.z + self.gy) * SS

    def S(self, v):
        return v * self.z * SS


class Body:
    """Локальные координаты персонажа: (0,0) — середина низа, вверх — минус."""

    def __init__(self, d, cam, x, sx=1.0, sy=1.0, dy=0.0):
        self.d, self.cam, self.x, self.sx, self.sy, self.dy = d, cam, x, sx, sy, dy

    def P(self, lx, ly):
        return self.cam.T(self.x + lx * self.sx, ly * self.sy + self.dy)

    def w(self, v=6):
        return max(1, round(self.cam.S(v)))

    def box(self, x0, y0, x1, y1):
        (a, b), (c, e) = self.P(x0, y0), self.P(x1, y1)
        return [min(a, c), min(b, e), max(a, c), max(b, e)]

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, ow=6):
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1), radius=self.cam.S(r) * min(self.sx, self.sy),
                                 fill=fill, outline=outline, width=self.w(ow) if outline else 0)

    def ell(self, cx, cy, rx, ry, fill, outline=INK, ow=6):
        self.d.ellipse(self.box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
                       outline=outline, width=self.w(ow) if outline else 0)

    def poly(self, pts, fill, outline=INK, ow=6):
        p = [self.P(*q) for q in pts]
        self.d.polygon(p, fill=fill, outline=outline, width=self.w(ow) if outline else 0)

    def line(self, pts, fill=INK, ow=6):
        self.d.line([self.P(*q) for q in pts], fill=fill, width=self.w(ow), joint="curve")

    def arc(self, cx, cy, rx, ry, a0, a1, fill=INK, ow=6):
        self.d.arc(self.box(cx - rx, cy - ry, cx + rx, cy + ry), a0, a1, fill=fill, width=self.w(ow))


def face(b, fy, mouth, blink, eye_dx=34, sleepy=False, glasses=False, moustache=False):
    """Глаза, щёчки и рот. mouth — насколько открыт рот (0..1)."""
    for s in (-1, 1):
        ex = s * eye_dx
        if blink:
            b.line([(ex - 11, fy - 22), (ex + 11, fy - 22)], ow=5)
        else:
            b.ell(ex, fy - 24, 13, 15, WHITE, ow=5)
            b.ell(ex + 2, fy - 22, 6, 7, INK, outline=None)
            if sleepy:
                b.poly([(ex - 15, fy - 40), (ex + 15, fy - 40), (ex + 15, fy - 24), (ex - 15, fy - 24)],
                       fill=b.d._bodycolor, outline=None)
                b.line([(ex - 14, fy - 24), (ex + 14, fy - 24)], ow=5)
        b.ell(s * (eye_dx + 26), fy + 4, 15, 9, BLUSH, outline=None)
    if glasses:
        for s in (-1, 1):
            b.ell(s * eye_dx, fy - 24, 24, 24, None, ow=5)
        b.line([(-eye_dx + 24, fy - 26), (eye_dx - 24, fy - 26)], ow=5)
    if mouth > 0.08:
        b.ell(0, fy + 10, 9 + 7 * mouth, 4 + 17 * mouth, (150, 40, 50), ow=5)
    else:
        b.arc(0, fy + 2, 11, 9, 20, 160, ow=5)
    if moustache:
        b.ell(-16, fy - 2, 20, 9, (92, 52, 28), outline=None)
        b.ell(16, fy - 2, 20, 9, (92, 52, 28), outline=None)


def draw_tosha(b, mouth, blink, t):
    col = (214, 220, 226)
    b.d._bodycolor = col
    b.rrect(-118, -28, -88, 0, 6, INK, outline=None)
    b.rrect(88, -28, 118, 0, 6, INK, outline=None)
    b.rrect(118, -132, 142, -108, 6, (90, 90, 95))  # рычажок
    b.rrect(-80, -238, -20, -200, 8, (226, 168, 90))  # ломтик тоста торчит
    b.rrect(-125, -215, 125, -14, 42, col)
    b.rrect(-84, -212, -16, -198, 6, (70, 70, 75), outline=None)
    b.rrect(16, -212, 84, -198, 6, (70, 70, 75), outline=None)
    b.line([(-100, -50), (100, -50)], fill=(170, 176, 184), ow=4)
    face(b, -110, mouth, blink, glasses=True)


def draw_kipish(b, mouth, blink, t, angry=False):
    col = (232, 87, 60)
    b.d._bodycolor = col
    b.arc(-100, -115, 72, 70, 90, 270, fill=INK, ow=22)  # ручка
    b.arc(-100, -115, 72, 70, 90, 270, fill=(190, 60, 45), ow=11)
    b.poly([(80, -140), (172, -200), (186, -186), (100, -80)], (210, 70, 50))  # носик
    b.ell(0, -105, 120, 105, col)
    b.rrect(-90, -22, 90, 0, 10, (180, 60, 45))
    b.ell(0, -205, 62, 18, (190, 60, 45))
    b.ell(0, -228, 15, 14, INK, outline=None)
    for i in range(3):  # пар из носика
        ph = (t * 1.3 + i / 3) % 1
        r = 8 + 14 * ph + (8 if angry else 0)
        b.ell(186 + 20 * ph + 10 * math.sin(ph * 6 + i), -205 - 90 * ph, r, r, (255, 255, 255), ow=4)
    face(b, -100, mouth, blink)


def draw_puzya(b, mouth, blink, t):
    col = (247, 210, 74)
    b.d._bodycolor = col
    b.rrect(-112, -175, 112, 0, 30, col)
    b.rrect(-112, -210, 112, -160, 22, (91, 171, 79))
    for (hx, hy, r) in [(-80, -30, 10), (70, -40, 12), (-60, -140, 7), (85, -125, 8), (-90, -95, 6), (40, -18, 7)]:
        b.ell(hx, hy, r, r * 0.8, (220, 172, 40), outline=None)
    face(b, -88, mouth, blink)


def draw_palych(b, mouth, blink, t):
    col = (168, 105, 58)
    b.d._bodycolor = col
    b.rrect(-135, -205, 135, 0, 28, col)
    b.rrect(-125, -200, 125, -140, 22, (196, 132, 80))
    for y in (-185, -170, -155):
        b.line([(-112, y), (112, y)], fill=(150, 92, 50), ow=4)
    b.rrect(-30, -150, 30, -136, 6, (110, 66, 36), outline=None)  # ручка крышки
    face(b, -75, mouth, blink, sleepy=True, moustache=True)


def draw_loaf(b, x, y, s=1.0):
    b.ell(x, y - 34 * s, 62 * s, 36 * s, (214, 150, 74))
    for i in (-1, 0, 1):
        b.line([(x + i * 26 * s - 8 * s, y - 56 * s), (x + i * 26 * s + 8 * s, y - 34 * s)], ow=4)


DRAW = {"tosha": draw_tosha, "kipish": draw_kipish, "puzya": draw_puzya, "palych": draw_palych}


def draw_world(d, cam, t, talk, state):
    """Фон, гирлянда, стол, герои."""
    # гирлянда флажков
    flag_cols = [(214, 48, 49), (240, 196, 25), (38, 84, 170)]
    y0 = -450
    pts = [cam.T(x, y0 + 25 * math.sin(x / 260)) for x in range(-1400, 1401, 40)]
    d.line(pts, fill=INK, width=max(1, round(cam.S(4))))
    for i, x in enumerate(range(-1400, 1401, 90)):
        yy = y0 + 25 * math.sin(x / 260)
        tri = [cam.T(x - 30, yy), cam.T(x + 30, yy), cam.T(x, yy + 70)]
        d.polygon(tri, fill=flag_cols[i % 3], outline=INK, width=max(1, round(cam.S(4))))
    # табличка «В ЭФИРЕ»
    bx, by = -560, -360
    d.rounded_rectangle([*cam.T(bx, by), *cam.T(bx + 220, by + 70)], radius=cam.S(14),
                        fill=(200, 60, 50) if int(t * 2) % 2 else (170, 50, 40), outline=INK,
                        width=max(1, round(cam.S(5))))
    fz = max(8, int(cam.S(34) / SS))
    d.text(cam.T(bx + 110, by + 35), "В ЭФИРЕ", font=font(fz), fill=WHITE, anchor="mm")
    # стол
    d.rectangle([*cam.T(-2000, 0), W * SS, H * SS], fill=WOOD)
    d.line([cam.T(-2000, 0), (W * SS, cam.T(0, 0)[1])], fill=INK, width=max(1, round(cam.S(6))))
    # полоса «гжель»
    ty0, ty1 = 40, 110
    d.rectangle([*cam.T(-2000, ty0), W * SS, cam.T(0, ty1)[1]], fill=WHITE)
    for x in range(-2000, 2000, 70):
        cx, cy = x + 35, (ty0 + ty1) / 2
        dia = [cam.T(cx, cy - 26), cam.T(cx + 26, cy), cam.T(cx, cy + 26), cam.T(cx - 26, cy)]
        d.polygon(dia, fill=GZHEL)
        d.ellipse([*cam.T(cx - 7, cy - 7), *cam.T(cx + 7, cy + 7)], fill=WHITE)
    d.line([cam.T(-2000, ty0), (W * SS, cam.T(0, ty0)[1])], fill=GZHEL, width=max(1, round(cam.S(5))))
    d.line([cam.T(-2000, ty1), (W * SS, cam.T(0, ty1)[1])], fill=GZHEL, width=max(1, round(cam.S(5))))

    phase = t * BPM / 60
    for who, x in CHAR_X.items():
        amp = talk.get(who, 0.0)
        bob = -abs(math.sin(math.pi * phase)) * (5 + 10 * (amp > 0.05))
        sy = 1 + 0.05 * amp
        sx = 1 - 0.02 * amp
        if who == "puzya" and state["puffed"]:
            sx, sy = sx * 1.28, sy * 1.18
        # микрофон на верёвочке перед говорящим
        mx = x + 150
        if who in ("tosha", "kipish", "puzya", "palych"):
            d.line([cam.T(mx, -2600), cam.T(mx, -150)], fill=INK, width=max(1, round(cam.S(4))))
            d.rounded_rectangle([*cam.T(mx - 14, -150), *cam.T(mx + 14, -90)], radius=cam.S(10),
                                fill=(120, 124, 130), outline=INK, width=max(1, round(cam.S(4))))
        blink = (t * 0.9 + x / 777) % 3.1 < 0.12
        b = Body(d, cam, x, sx, sy, bob)
        if who == "kipish":
            draw_kipish(b, amp, blink, t, angry=state["angry"])
        else:
            DRAW[who](b, amp, blink, t)
        if who == "palych" and state["bread"]:
            draw_loaf(Body(d, cam, x, 1, 1, bob), 0, -203)


# ------------------------------------------------------------------ надписи поверх кадра
def text_w(s, f):
    l, _, r, _ = f.getbbox(s)
    return r - l


def wrap(words, f, maxw):
    lines, cur = [], []
    for i, w in enumerate(words):
        test = " ".join([x for _, x in cur] + [w])
        if cur and text_w(test, f) > maxw * SS:
            lines.append(cur)
            cur = []
        cur.append((i, w))
    if cur:
        lines.append(cur)
    return lines


def draw_words(d, words, revealed, y, size, col, faded, stroke=0, stroke_col=WHITE, maxw=640, current=None,
               cur_col=None):
    """Текст по центру с переносами; слова с индексом >= revealed — бледные."""
    f = font(size)
    space = text_w(" ", f)
    line_h = size * 1.22 * SS
    for li, line in enumerate(wrap(words, f, maxw)):
        widths = [text_w(w, f) for _, w in line]
        total = sum(widths) + space * (len(line) - 1)
        x = (W * SS - total) / 2
        yy = y * SS + li * line_h
        for (i, w), ww in zip(line, widths):
            c = col if i < revealed else faded
            if current is not None and i == current:
                c = cur_col
            d.text((x, yy), w, font=f, fill=c, stroke_width=int(stroke * SS), stroke_fill=stroke_col)
            x += ww + space
    return y + len(wrap(words, f, maxw)) * size * 1.22


def draw_sub(d, text, y=1170, size=36):
    f = font(size)
    lines = [l.split() for l in [text]]
    draw_words(d, lines[0], 999, y, size, WHITE, WHITE, stroke=3, stroke_col=INK, maxw=660)


def paste_emoji(img, ch, cx, cy, size):
    e = emoji(ch, size)
    if e is not None:
        img.paste(e, (int(cx * SS - e.width / 2), int(cy * SS - e.height / 2)), e)


def draw_card(img, d, card, t_in, t):
    """Белая карточка: эмодзи + «eat = есть». Выпрыгивает с пружинкой."""
    ch, en, ru = card
    k = min(1.0, max(0.0, (t - t_in) / 0.25))
    s = 0.6 + 0.4 * (1 - (1 - k) ** 3) + 0.06 * math.sin(k * math.pi)
    cw, chh = 330 * s, 140 * s
    cx, cy = W / 2, 300
    d.rounded_rectangle([(cx - cw / 2) * SS, (cy - chh / 2) * SS, (cx + cw / 2) * SS, (cy + chh / 2) * SS],
                        radius=22 * SS * s, fill=WHITE, outline=INK, width=int(4 * SS))
    paste_emoji(img, ch, cx, cy - 22 * s, 52 * s)
    f = font(28 * s)
    a, eq = en + " = ", ru
    total = text_w(a, f) + text_w(eq, f)
    x = cx * SS - total / 2
    y = (cy + 34 * s) * SS
    d.text((x, y), a, font=f, fill=INK, anchor="lm")
    d.text((x + text_w(a, f), y), eq, font=f, fill=ORANGE, anchor="lm")


def draw_overlay(img, d, seg, t):
    kind = seg["kind"]
    if kind in ("line", "ru"):
        words, times = word_times(seg["top"], seg["v0"], seg["v1"])
        if kind == "line":
            # английская подпись проявляется чуть раньше голоса
            times = [seg["start"] + (tt - seg["v0"]) * 0.9 for tt in times]
        rev = sum(1 for tt in times if t >= tt)
        col, faded = (GREEN, (190, 205, 180)) if kind == "line" else (ORANGE, ORANGE_FADED)
        draw_words(d, words, rev, 110, 54, col, faded, maxw=620)
        draw_sub(d, seg["sub"])
    elif kind == "header":
        draw_words(d, seg["top"].split(), 999, 140, 78, GREEN, GREEN)
    elif kind == "vocab":
        if t < seg["v0"]:
            draw_words(d, [seg["en"]], 1, 120, 84, GREEN, GREEN)
            draw_card(img, d, (seg["card"][0], seg["card"][1], ""), seg["start"], t)
        else:
            draw_words(d, [seg["ru"]], 1, 120, 84, ORANGE, ORANGE)
            draw_card(img, d, seg["card"], seg["start"], t)
            draw_sub(d, seg["en"])
    elif kind == "karaoke":
        text = " ".join(seg["lines"])
        words, times = word_times(text, seg["v0"], seg["v1"])
        cur = max([i for i, tt in enumerate(times) if t >= tt], default=-1)
        y, idx = 70, 0
        for line in seg["lines"]:
            lw = line.split()
            loc_cur = cur - idx if 0 <= cur - idx < len(lw) else None
            loc_rev = max(0, min(len(lw), cur - idx))
            y = draw_words(d, lw, loc_rev, y, 46, (176, 80, 22), ORANGE_FADED, current=loc_cur,
                           cur_col=ORANGE, maxw=660)
            idx += len(lw)
        # английский перевод — по частям, в такт
        part = min(len(seg["subs"]) - 1, int((t - seg["v0"]) / max(0.1, (seg["v1"] - seg["v0"])) * len(seg["subs"])))
        draw_sub(d, seg["subs"][max(0, part)])


def draw_end_card(img, d, t, t0):
    k = min(1.0, (t - t0) / 0.3)
    s = 0.7 + 0.3 * k
    draw_words(d, "RUSSIAN IS EASY".split(), 999, 120, 70 * s, GREEN, GREEN, maxw=660)
    paste_emoji(img, "🙂", W / 2, 360, 90 * s)
    draw_sub(d, "#кухоннаябанда  #russianiseasy", y=1180, size=28)


# ------------------------------------------------------------------ сборка
def shot_cam(seg, t):
    """Камера: общий план или крупный план говорящего, с лёгким наездом."""
    k = (t - seg["start"]) / max(0.1, seg["end"] - seg["start"])
    if seg["shot"] == "wide":
        return Cam(0, 0.62 + 0.03 * k, 800)
    if seg["shot"] == "karaoke":
        # общий план, а на каждую фразу — врезка крупного плана Кипиша
        phase = int((t - seg["v0"]) / max(0.1, (seg["v1"] - seg["v0"]) / 4)) if t >= seg["v0"] else 0
        if phase % 2 == 1:
            return Cam(CHAR_X[seg["who"]], 1.25 + 0.04 * k, 1010)
        return Cam(0, 0.62 + 0.03 * k, 830)
    return Cam(CHAR_X[seg["who"]], 1.25 + 0.05 * k, 990)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    segs, voices, sr, total = build_timeline()
    print(f"Длительность: {total:.1f} c, сегментов: {len(segs)}", flush=True)

    # --- звук
    n = int(total * sr) + sr
    voice = np.zeros(n, dtype=np.float32)
    envs = {}
    for s in segs:
        wav = voices[s["f"]]
        wav = wav / (np.abs(wav).max() + 1e-9) * 0.85
        add(voice, wav, s["v0"] * sr)
        envs[s["f"]] = envelope(wav, sr)
    music = make_music(total, sr)[:n]
    # музыка тише, когда кто-то говорит
    duck = np.convolve(np.abs(voice), np.ones(int(0.15 * sr)) / (0.15 * sr), mode="same")
    duck = 1 - 0.55 * np.clip(duck * 8, 0, 1)
    fx = np.zeros(n, dtype=np.float32)
    add(fx, bell(sr, 2093, 0.6), 0.1 * sr, 0.35)  # «дзынь» тостера в начале
    for s in segs:
        if s["kind"] == "vocab":
            add(fx, bell(sr, 1568, 0.5), s["v0"] * sr - 0.05 * sr, 0.12)
    add(fx, bell(sr, 2093, 1.2), (total - END_CARD) * sr, 0.45)
    mix = voice + music * duck * 0.55 + fx
    mix = np.tanh(mix * 1.1) * 0.9
    wav_path = os.path.join(OUT_DIR, "_mix.wav")
    sf.write(wav_path, mix[: int(total * sr)], sr)

    # --- картинка
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", wav_path,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT_FILE,
    ], stdin=subprocess.PIPE)

    n_frames = int(total * FPS)
    for fi in range(n_frames):
        t = fi / FPS
        seg = next((s for s in segs if s["start"] <= t < s["end"]), None)
        talk = {}
        if seg and seg["v0"] <= t < seg["v1"]:
            e = envs[seg["f"]]
            talk[seg["who"]] = float(e[min(len(e) - 1, int((t - seg["v0"]) * FPS))])
        idx = segs.index(seg) if seg else len(segs)
        state = {
            "bread": idx >= 8 and not (idx == len(segs) - 1 and t >= seg["v0"]) and idx < len(segs),
            "puffed": seg is not None and seg["f"] == "V17" and t >= seg["v0"] or seg is None,
            "angry": seg is not None and seg["f"] in ("V11", "V16"),
        }
        if seg is None:
            cam = Cam(0, 0.64, 800)
        elif t < segs[0]["start"]:
            cam = Cam(0, 0.62, 800)
        else:
            cam = shot_cam(seg, t)
        if t < segs[0]["start"]:
            seg_draw = None
        else:
            seg_draw = seg

        img = Image.new("RGB", (W * SS, H * SS), BG)
        d = ImageDraw.Draw(img)
        draw_world(d, cam, t, talk, state)
        if seg_draw is not None:
            draw_overlay(img, d, seg_draw, t)
        elif t >= segs[-1]["end"]:
            draw_end_card(img, d, t, segs[-1]["end"])
        frame = img.resize((W, H), Image.LANCZOS)
        ff.stdin.write(frame.tobytes())
        if fi % (FPS * 5) == 0:
            print(f"   кадр {fi}/{n_frames}", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(wav_path)
    if ff.returncode != 0:
        raise SystemExit("ffmpeg не смог собрать видео")
    print(f"Готово: {OUT_FILE}", flush=True)


if __name__ == "__main__":
    main()
