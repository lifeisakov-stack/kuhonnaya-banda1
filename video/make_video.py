# Мультик «Кухонная банда — Серия 1. Последний ломтик».
# Рисует кадры (Pillow), сводит звук из образцов голосов (numpy) и склеивает всё в MP4 (ffmpeg).
#
#   python video/make_video.py            -> video/kuhonnaya_banda_s1.mp4
#
# Голоса: tosha.mp3, puzya.mp3, palych.mp3, kipish.mp3 из корня репозитория.
import math
import os
import random
import shutil
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "video", "kuhonnaya_banda_s1.mp4")
TMP = os.environ.get("KB_TMP", "/tmp/kb_frames")

W, H = 1280, 720
SS = 2                      # суперсэмплинг для сглаживания
FPS = 25
SR = 44100
DUR = 50.0

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ------------------------------------------------------------------ реплики
# id: (файл, начало, конец в файле, персонаж, текст, время в мультике)
LINES = {
    "K1": ("kipish.mp3", 0.00, 3.60, "kipish", "Последний хлеб. Он МОЙ!", 4.5),
    "T1": ("tosha.mp3", 0.00, 2.55, "tosha", "Спокойно. У меня план.", 8.4),
    "T2": ("tosha.mp3", 3.50, 7.42, "tosha", "Я делаю тост. Ты — чай. Делим поровну.", 11.2),
    "K2": ("kipish.mp3", 4.40, 6.80, "kipish", "А почему хлеб у тебя?!", 15.5),
    "T3": ("tosha.mp3", 8.30, 10.70, "tosha", "Потому что я гений.", 18.1),
    "K3": ("kipish.mp3", 7.10, 10.45, "kipish", "Всё. Я ЗАКИПАЮ!", 20.7),
    "P1": ("puzya.mp3", 0.00, 3.10, "puzya", "Ребята, не ссорьтесь! Можно я помогу?", 25.0),
    "K4": ("kipish.mp3", 10.95, 11.84, "kipish", "НЕТ!", 28.4),
    "T4": ("tosha.mp3", 11.50, 12.43, "tosha", "НЕТ!", 28.9),
    "P2": ("puzya.mp3", 4.10, 6.97, "puzya", "Ой… кажется, я его впитала.", 32.6),
    "PAL": ("palych.mp3", 0.00, 4.44, "palych", "Хлеб был у меня. Вы не спрашивали.", 36.6),
    "P3": ("puzya.mp3", 7.95, 11.07, "puzya", "Ура! Теперь хватит всем!", 41.6),
}
NAMES = {"kipish": "Кипиш", "tosha": "Тоша", "puzya": "Пузя", "palych": "Палыч"}
NAME_COL = {"kipish": (235, 70, 60), "tosha": (150, 200, 235), "puzya": (255, 220, 60), "palych": (215, 160, 95)}

# ключевые моменты сюжета
T_SCENE = 3.5           # конец заставки
T_INTO_TOASTER = 13.6   # ломтик прыгает в тостер
T_BOIL = (21.5, 25.0)   # Кипиш закипает
T_POP = 30.2            # тост вылетает
T_LAND = 31.3           # тост падает на Пузю
T_LID = 36.0            # Палыч открывает крышку
T_PARTY = 42.0          # конфетти
T_END = 45.8            # финальная заставка


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


# ------------------------------------------------------------------ звук
def build_audio():
    n = int(DUR * SR)
    voice = np.zeros(n, np.float32)
    env = {c: np.zeros(int(DUR * FPS) + 2, np.float32) for c in NAMES}
    cache = {}
    for lid, (f, a, b, who, _, t0) in LINES.items():
        if f not in cache:
            cache[f] = decode(os.path.join(ROOT, f))
        seg = cache[f][int(a * SR):int(b * SR)].copy()
        fade = int(0.02 * SR)
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
        seg /= max(1e-6, np.abs(seg).max())
        seg *= 0.85
        s = int(t0 * SR)
        voice[s:s + len(seg)] += seg[:n - s]
        # огибающая для движения рта
        hop = SR // FPS
        for i in range(len(seg) // hop):
            rms = float(np.sqrt(np.mean(seg[i * hop:(i + 1) * hop] ** 2)))
            fi = int(round(t0 * FPS)) + i
            if fi < len(env[who]):
                env[who][fi] = max(env[who][fi], rms)
    for c in env:
        e = env[c]
        m = e.max() or 1
        env[c] = np.clip((e / m) * 1.6, 0, 1)

    t = np.arange(n) / SR
    sfx = np.zeros(n, np.float32)

    def add(start, sig, vol=1.0):
        s = int(start * SR)
        sfx[s:s + len(sig)] += vol * sig[:n - s]

    def tone(freq, dur, decay=6.0, kind="sin"):
        tt = np.arange(int(dur * SR)) / SR
        ph = 2 * np.pi * np.cumsum(np.broadcast_to(freq, tt.shape)) / SR if np.ndim(freq) else 2 * np.pi * freq * tt
        w = np.sin(ph) if kind == "sin" else np.sign(np.sin(ph)) * 0.5
        return (w * np.exp(-decay * tt)).astype(np.float32)

    def boing(dur=0.35, f0=180, f1=520):
        tt = np.arange(int(dur * SR)) / SR
        f = f0 + (f1 - f0) * (tt / dur) + 40 * np.sin(2 * np.pi * 18 * tt)
        return tone(f, dur, decay=7)

    # прыжок ломтика в тостер, щелчок рычага
    add(T_INTO_TOASTER, boing(0.3, 300, 700), 0.35)
    add(T_INTO_TOASTER + 0.55, tone(1800, 0.06, 60, "sq"), 0.3)
    # свисток чайника
    tt = np.arange(int(3.2 * SR)) / SR
    wh = np.sin(2 * np.pi * (2300 + 120 * np.sin(2 * np.pi * 6 * tt)) * tt)
    wh *= np.clip(tt / 0.6, 0, 1) * np.clip((3.2 - tt) / 0.4, 0, 1)
    wh += 0.15 * np.random.default_rng(1).standard_normal(len(tt))
    add(T_BOIL[0] + 0.3, wh.astype(np.float32), 0.10)
    # тостер: дзинь + выстрел
    add(T_POP - 0.15, tone(2637, 1.2, 3) + 0.6 * tone(3951, 1.2, 4), 0.25)
    add(T_POP, boing(0.4, 200, 900), 0.4)
    # шлёп по губке + хлюп
    add(T_LAND, boing(0.25, 400, 120), 0.4)
    tt = np.arange(int(0.6 * SR)) / SR
    slurp = np.sin(2 * np.pi * (500 - 350 * tt / 0.6) * tt) * np.exp(-3 * tt)
    add(T_LAND + 0.25, slurp.astype(np.float32), 0.3)
    # скрип крышки Палыча
    tt = np.arange(int(0.7 * SR)) / SR
    creak = np.sign(np.sin(2 * np.pi * (90 + 60 * np.sin(2 * np.pi * 3 * tt)) * tt)) * np.exp(-1.5 * tt) * 0.3
    add(T_LID, creak.astype(np.float32), 0.25)
    # ура! — фанфары
    for i, f in enumerate([523, 659, 784, 1047]):
        add(T_PARTY + i * 0.12, tone(f, 0.6, 4, "sq"), 0.12)

    # фоновая музыка: весёлый «бум-чик» + мелодия в до мажоре
    music = np.zeros(n, np.float32)
    bpm = 120
    beat = 60 / bpm
    chords = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    melody = [392, 440, 392, 330, 349, 392, 330, 262]
    k = 0
    while k * beat < DUR:
        st = k * beat
        ch = chords[(k // 4) % 4]
        s = int(st * SR)
        if k % 2 == 0:
            b = tone(ch[0] / 2, beat * 0.9, 5)
        else:
            b = 0.6 * (tone(ch[1], beat * 0.5, 12) + tone(ch[2], beat * 0.5, 12))
        music[s:s + len(b)] += b[:n - s] * 0.5
        if k % 2 == 0:
            m = tone(melody[(k // 2) % len(melody)], beat * 1.8, 3)
            music[s:s + len(m)] += m[:n - s] * 0.25
        k += 1
    # музыка тише под голосами
    duck = np.ones(n, np.float32)
    act = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same")
    duck -= 0.65 * np.clip(act * 4, 0, 1)
    music *= duck * 0.16
    music *= np.clip(t / 1.0, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)

    mix = voice + sfx + music
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    return mix, env


# ------------------------------------------------------------------ утилиты рисования
def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return a + (b - a) * x


def seg01(t, a, b):
    return min(1, max(0, (t - a) / (b - a)))


class Pen:
    """Рисование в координатах 1280x720 на холсте с суперсэмплингом."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    def _b(self, box):
        return [v * SS for v in box]

    def ellipse(self, cx, cy, rx, ry, fill, outline=(40, 30, 30), w=3):
        self.d.ellipse(self._b([cx - rx, cy - ry, cx + rx, cy + ry]), fill=fill,
                       outline=outline, width=int(w * SS) if outline else 0)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=(40, 30, 30), w=3):
        self.d.rounded_rectangle(self._b([x0, y0, x1, y1]), radius=r * SS, fill=fill,
                                 outline=outline, width=int(w * SS) if outline else 0)

    def poly(self, pts, fill, outline=(40, 30, 30), w=3):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=int(w * SS), joint="curve")

    def line(self, pts, fill=(40, 30, 30), w=3):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=fill, width=int(w * SS), joint="curve")

    def arc(self, cx, cy, rx, ry, a0, a1, fill=(40, 30, 30), w=3):
        self.d.arc(self._b([cx - rx, cy - ry, cx + rx, cy + ry]), a0, a1, fill=fill, width=int(w * SS))

    def text(self, x, y, s, size, fill, font=FONT_B, anchor="mm", stroke=0, stroke_fill=(0, 0, 0)):
        f = ImageFont.truetype(font, int(size * SS))
        self.d.text((x * SS, y * SS), s, font=f, fill=fill, anchor=anchor,
                    stroke_width=int(stroke * SS), stroke_fill=stroke_fill)


def rot(pts, cx, cy, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def eyes(p, x, y, sep, r, look, blink, angry=0.0, sleepy=0.0, brow_col=(40, 30, 30), cute=False, lid_col=(200, 190, 180)):
    for side in (-1, 1):
        ex = x + side * sep
        p.ellipse(ex, y, r, r * 1.15, (255, 255, 255))
        lid = max(blink, sleepy)
        pr = r * (0.62 if cute else 0.5)
        p.ellipse(ex + look[0] * r * 0.35, y + look[1] * r * 0.3 + r * 0.1, pr, pr * 1.1, (30, 25, 25), outline=None)
        p.ellipse(ex + look[0] * r * 0.35 - pr * 0.35, y + look[1] * r * 0.3 - pr * 0.25, pr * 0.3, pr * 0.3,
                  (255, 255, 255), outline=None)
        if lid > 0.02:
            # веко сверху
            p.rrect(ex - r - 1, y - r * 1.2, ex + r + 1, y - r * 1.15 + 2.3 * r * 1.15 * lid, r * 0.6,
                    lid_col, w=2)
        # бровь
        by = y - r * 1.45
        tilt = angry * 9 * side
        p.line([(ex - r * 0.9, by - tilt * (-1)), (ex + r * 0.9, by + tilt * (-1))], brow_col, 5)


def mouth(p, x, y, wdt, open_, smile=0.5, col=(120, 20, 30)):
    if open_ < 0.08:
        p.arc(x, y - wdt * 0.25 * smile, wdt * 0.5, wdt * 0.3 * max(0.2, smile), 20, 160, w=4)
    else:
        h = wdt * 0.15 + open_ * wdt * 0.45
        p.ellipse(x, y + h * 0.3, wdt * 0.42 + open_ * 4, h * 0.55, col, w=3)
        p.ellipse(x, y + h * 0.55, wdt * 0.22, h * 0.18, (230, 90, 100), outline=None)


# ------------------------------------------------------------------ фон
def make_background():
    img = Image.new("RGB", (W * SS, H * SS), (250, 236, 205))
    p = Pen(img)
    # плитка
    for i in range(0, 1280, 64):
        for j in range(250, 520, 64):
            c = (205, 232, 228) if ((i // 64 + j // 64) % 2) else (232, 245, 242)
            p.rrect(i + 2, j + 2, i + 62, j + 62, 6, c, outline=(190, 215, 210), w=1)
    # окно
    p.rrect(80, 40, 420, 230, 8, (150, 205, 245), outline=(120, 85, 60), w=10)
    p.ellipse(340, 90, 30, 30, (255, 230, 120), outline=None)
    for cx, cy in [(160, 120), (230, 100), (380, 170)]:
        p.ellipse(cx, cy, 36, 16, (255, 255, 255), outline=None)
        p.ellipse(cx + 25, cy - 8, 26, 16, (255, 255, 255), outline=None)
    p.line([(250, 40), (250, 230)], (120, 85, 60), 8)
    p.line([(80, 135), (420, 135)], (120, 85, 60), 8)
    # полка с банками
    p.rrect(760, 160, 1180, 176, 3, (150, 105, 70), w=3)
    jars = [(800, (240, 150, 80), "СОЛЬ"), (880, (120, 180, 110), "ЧАЙ"), (960, (230, 200, 120), "МУКА"),
            (1050, (200, 120, 160), "ВАРЕНЬЕ")]
    for x, c, lbl in jars:
        p.rrect(x - 30, 90, x + 30, 160, 10, (235, 240, 245), w=3)
        p.rrect(x - 32, 82, x + 32, 96, 4, c, w=3)
        p.rrect(x - 24, 110, x + 24, 140, 4, (255, 250, 235), w=2)
        p.text(x, 125, lbl, 9 if len(lbl) > 4 else 11, (90, 60, 50))
    # половник и лопатка на крючках
    p.line([(560, 60), (560, 200)], (130, 130, 140), 6)
    p.ellipse(560, 210, 24, 16, (170, 170, 180), w=3)
    p.line([(640, 60), (640, 180)], (150, 100, 60), 6)
    p.rrect(625, 180, 655, 230, 6, (150, 100, 60), w=3)
    p.line([(530, 55), (680, 55)], (110, 110, 120), 5)
    # столешница и шкафчики
    p.rrect(-10, 520, 1290, 548, 4, (196, 140, 90), w=4)
    p.rrect(-10, 548, 1290, 730, 0, (240, 215, 175), w=4)
    for x in range(0, 1280, 320):
        p.rrect(x + 14, 565, x + 306, 715, 10, (250, 228, 190), w=3)
        p.rrect(x + 140, 580, x + 180, 590, 5, (150, 110, 80), w=2)
    return img


# ------------------------------------------------------------------ персонажи
def draw_bread_slice(p, x, y, s=1.0, ang=0.0, soggy=0.0):
    # x, y — низ ломтика
    pts = [(x - 38 * s, y), (x - 38 * s, y - 55 * s), (x - 46 * s, y - 72 * s), (x - 30 * s, y - 90 * s),
           (x, y - 94 * s), (x + 30 * s, y - 90 * s), (x + 46 * s, y - 72 * s), (x + 38 * s, y - 55 * s), (x + 38 * s, y)]
    cx, cy = x, y - 47 * s
    crust = (int(lerp(190, 150, soggy)), int(lerp(120, 120, soggy)), int(lerp(60, 90, soggy)))
    p.poly(rot(pts, cx, cy, ang), crust, w=3)
    inner = [(px - (px - cx) * 0.18, py - (py - cy) * 0.18) for px, py in pts]
    p.poly(rot(inner, cx, cy, ang), (250, 225, 170), outline=None)
    for dx, dy in [(-12, -40), (10, -60), (15, -25), (-18, -70)]:
        ox, oy = rot([(x + dx * s, y + dy * s)], cx, cy, ang)[0]
        p.ellipse(ox, oy, 3 * s, 2 * s, (220, 190, 130), outline=None)


def draw_toast(p, x, y, ang=0.0, s=1.0):
    draw_bread_slice(p, x, y, s, ang)
    pts = [(x - 30 * s, y - 8 * s), (x + 30 * s, y - 8 * s), (x + 34 * s, y - 70 * s), (x - 34 * s, y - 70 * s)]
    p.poly(rot(pts, x, y - 47 * s, ang), (215, 150, 70), outline=None)


def draw_palych(p, t, st):
    x, base = 175, 520
    breath = math.sin(t * 1.3) * 2
    # корпус хлебницы
    p.rrect(x - 115, base - 130 + breath, x + 115, base, 18, (178, 118, 68), w=4)
    for i in range(4):
        p.line([(x - 105, base - 100 + i * 25 + breath), (x + 105, base - 100 + i * 25 + breath)], (160, 104, 58), 2)
    # открытие крышки
    lid_open = ease(seg01(t, T_LID, T_LID + 0.8))
    hinge = (x + 110, base - 128 + breath)
    # буханка внутри
    if lid_open > 0.05:
        ly = base - 130 + breath - 40 * lid_open
        p.ellipse(x - 5, ly + 20, 85, 38, (200, 135, 65), w=3)
        for k in (-40, -10, 20, 50):
            p.line([(x + k - 12, ly + 2), (x + k + 4, ly + 30)], (240, 200, 130), 4)
    lid = [(x - 118, base - 128), (x - 112, base - 160), (x - 70, base - 182), (x + 70, base - 182),
           (x + 112, base - 160), (x + 118, base - 128)]
    lid = [(a, b + breath) for a, b in lid]
    lid = rot(lid, hinge[0], hinge[1], lid_open * 1.1)
    p.poly(lid, (196, 132, 78), w=4)
    lc = rot([(x, base - 165 + breath)], hinge[0], hinge[1], lid_open * 1.1)[0]
    p.ellipse(lc[0], lc[1], 16, 7, (120, 80, 45), w=2)
    # лицо
    fy = base - 78 + breath
    sleepy = 0.55 if t < T_LID - 0.3 else 0.15
    eyes(p, x, fy - 10, 30, 14, st["look"]("palych"), st["blink"]("palych"), sleepy=sleepy, brow_col=(230, 230, 230), lid_col=(178, 118, 68))
    # усы
    talk = st["mouth"]("palych")
    mouth(p, x, fy + 30, 38, talk, 0.3)
    for side in (-1, 1):
        pts = [(x, fy + 14), (x + side * 22, fy + 8), (x + side * 48, fy + 22 + talk * 3), (x + side * 40, fy + 30),
               (x + side * 18, fy + 24)]
        p.poly(pts, (225, 225, 225), outline=(120, 120, 120), w=2)


def draw_tosha(p, t, st):
    x, base = 440, 520
    hop = st["hop"]("tosha")
    y0 = base - hop
    sx = 1 + 0.04 * math.sin(t * 2.0)
    p.rrect(x - 95, y0 - 140, x + 95, y0, 30, (200, 208, 218), w=4)
    p.rrect(x - 80, y0 - 128, x - 40, y0 - 40, 14, (225, 232, 240), outline=None)  # блик
    # слоты
    p.rrect(x - 60, y0 - 146, x - 10, y0 - 134, 5, (60, 60, 70), w=2)
    p.rrect(x + 10, y0 - 146, x + 60, y0 - 134, 5, (60, 60, 70), w=2)
    # хлеб в тостере
    if st["in_toaster"]:
        p.d.rectangle(p._b([x - 56, y0 - 160, x - 14, y0 - 140]), fill=(215, 160, 90))
    # рычаг
    lever = 30 if st["in_toaster"] else 0
    p.rrect(x + 95, y0 - 110 + lever, x + 118, y0 - 98 + lever, 4, (60, 60, 70), w=2)
    # ножки
    p.rrect(x - 85, y0 - 4, x - 65, y0 + 4, 3, (60, 60, 70), w=2)
    p.rrect(x + 65, y0 - 4, x + 85, y0 + 4, 3, (60, 60, 70), w=2)
    # лицо: уверенный, одна бровь приподнята
    fy = y0 - 85
    look = st["look"]("tosha")
    eyes(p, x, fy, 26, 15, look, st["blink"]("tosha"), angry=st["angry"]("tosha"), brow_col=(50, 50, 60), lid_col=(200, 208, 218))
    talk = st["mouth"]("tosha")
    mouth(p, x + 6, fy + 42, 40, talk, 0.7)
    if talk < 0.08:
        p.line([(x + 18, fy + 36), (x + 30, fy + 30)], (40, 30, 30), 4)  # ухмылка


def draw_kipish(p, t, st):
    x, base = 860, 520
    boil = st["boil"]
    shake = (math.sin(t * 70) * 5 * boil) + st["hop_x"]("kipish")
    hop = st["hop"]("kipish")
    x += shake
    y0 = base - hop
    col = (int(lerp(220, 250, boil)), int(lerp(70, 40, boil)), int(lerp(60, 30, boil)))
    # носик (смотрит влево, на тарелку)
    p.poly([(x - 70, y0 - 60), (x - 140, y0 - 120), (x - 128, y0 - 132), (x - 60, y0 - 95)], col, w=4)
    # ручка
    p.arc(x + 80, y0 - 85, 45, 55, 270, 90, fill=(40, 30, 30), w=16)
    p.arc(x + 80, y0 - 85, 45, 55, 270, 90, fill=(80, 60, 60), w=10)
    # корпус
    p.poly([(x - 85, y0), (x + 85, y0), (x + 70, y0 - 140), (x - 70, y0 - 140)], col, w=4)
    p.ellipse(x, y0 - 2, 85, 10, col, w=4)
    p.poly([(x - 65, y0 - 20), (x - 55, y0 - 120), (x - 40, y0 - 120), (x - 48, y0 - 20)],
           (255, 150, 140), outline=None)  # блик
    # крышка, подпрыгивает при кипении
    lid_j = abs(math.sin(t * 25)) * 8 * boil
    p.ellipse(x, y0 - 142 - lid_j, 72, 14, col, w=4)
    p.ellipse(x, y0 - 158 - lid_j, 14, 10, (60, 50, 50), w=3)
    # лицо
    fy = y0 - 90
    eyes(p, x - 5, fy, 26, 15, st["look"]("kipish"), st["blink"]("kipish"), angry=st["angry"]("kipish"), lid_col=col)
    mouth(p, x - 5, fy + 40, 40, st["mouth"]("kipish"), -0.4 if st["angry"]("kipish") > 0.3 else 0.4)
    # пар
    rnd = random.Random(int(t * 7))
    puffs = 1 + int(boil * 7)
    for i in range(puffs):
        ph = (t * (1.2 + boil) + i / puffs) % 1.0
        sx_, sy_ = x - 134, y0 - 130
        px_ = sx_ - 30 * ph + math.sin(ph * 6 + i) * 10
        py_ = sy_ - 90 * ph
        r = 8 + 22 * ph * (0.5 + boil)
        a = int(255 * (1 - ph))
        if boil > 0.1 or i == 0:
            p.ellipse(px_, py_, r, r * 0.8, (int(lerp(255, 225, ph)),) * 3, outline=None)
    if boil > 0.2:
        for i in range(int(boil * 4)):
            ph = (t * 1.5 + i / 4) % 1.0
            p.ellipse(x + (i - 1.5) * 25, y0 - 165 - 80 * ph, 12 + 18 * ph, 10 + 14 * ph, (255, 255, 255), outline=None)


def draw_puzya(p, t, st):
    x, base = 1100, 520
    hop = st["hop"]("puzya")
    squash = st["squash"]
    w2 = 70 * (1 + 0.12 * squash)
    h = 120 * (1 - 0.12 * squash) * (1 + 0.15 * st["fat"])
    w2 *= 1 + 0.15 * st["fat"]
    y0 = base - hop
    yel = (255, 215, 70)
    p.rrect(x - w2, y0 - h, x + w2, y0, 16, yel, w=4)
    p.rrect(x - w2, y0 - h - 22, x + w2, y0 - h + 10, 10, (90, 180, 90), w=4)
    rnd = random.Random(3)
    for _ in range(14):
        hx = x + rnd.uniform(-w2 + 12, w2 - 12)
        hy = y0 - rnd.uniform(10, h - 15)
        if abs(hx - x) < 45 and hy < y0 - h * 0.25:
            continue
        p.ellipse(hx, hy, rnd.uniform(3, 6), rnd.uniform(3, 5), (230, 180, 40), outline=None)
    # впитанный тост виден как пятно
    if st["fat"] > 0:
        p.ellipse(x + 25, y0 - h * 0.35, 18 * st["fat"], 14 * st["fat"], (225, 170, 90), outline=None)
    fy = y0 - h * 0.62
    eyes(p, x, fy, 24, 18, st["look"]("puzya"), st["blink"]("puzya"), cute=True, brow_col=(150, 110, 20), lid_col=yel)
    p.ellipse(x - 44, fy + 28, 11, 7, (255, 150, 140), outline=None)
    p.ellipse(x + 44, fy + 28, 11, 7, (255, 150, 140), outline=None)
    mouth(p, x, fy + 38, 32, st["mouth"]("puzya"), 0.9)


def draw_plate(p, t, st):
    x, base = 650, 520
    p.ellipse(x, base - 6, 85, 14, (245, 245, 250), w=3)
    p.ellipse(x, base - 8, 55, 8, (225, 228, 235), outline=None)


# ------------------------------------------------------------------ состояние кадра
ENV = None
CONF = None


def state(t, fi):
    def mouth_of(c):
        v = float(ENV[c][fi]) if fi < len(ENV[c]) else 0
        return v

    def speaking(c):
        for lid, (_, a, b, who, _, t0) in LINES.items():
            if who == c and t0 - 0.05 <= t <= t0 + (b - a):
                return True
        return False

    def current_speaker():
        for lid, (_, a, b, who, _, t0) in LINES.items():
            if t0 <= t <= t0 + (b - a) + 0.4:
                return who
        return None

    POS = {"palych": 175, "tosha": 440, "kipish": 850, "puzya": 1100, "plate": 650}

    def look(c):
        sp = current_speaker()
        target = None
        if T_POP <= t <= T_LAND + 0.6:
            target = "flying"
        elif sp and sp != c:
            target = POS[sp]
        elif sp == c:
            # говорящий смотрит на хлеб или на оппонента
            target = POS["plate"] if t < T_INTO_TOASTER else POS["tosha" if c != "tosha" else "kipish"]
        elif t < T_INTO_TOASTER:
            target = POS["plate"]
        if target == "flying":
            fx = lerp(POS["tosha"], POS["puzya"], seg01(t, T_POP, T_LAND))
            return (max(-1, min(1, (fx - POS[c]) / 200)), -0.6)
        if target is None:
            return (0, 0)
        return (max(-1, min(1, (target - POS[c]) / 200)), 0)

    def blink(c):
        period = {"palych": 3.7, "tosha": 4.3, "kipish": 2.9, "puzya": 3.3}[c]
        ph = (t + hash(c) % 10 * 0.37) % period
        return 1.0 if ph < 0.12 else 0.0

    def angry(c):
        if c == "kipish":
            return 1.0 if 4.4 < t < 30 else 0.0
        if c == "tosha":
            return 0.6 if 28.6 < t < 30.5 else 0.0
        return 0.0

    def hop(c):
        v = 0.0
        if c == "kipish":
            for s in (4.5, 15.5, 28.4):
                v += 22 * max(0, math.sin(min(math.pi, (t - s) / 0.35 * math.pi))) if s <= t <= s + 0.35 else 0
        if c == "tosha":
            for s in (28.9,):
                v += 18 * max(0, math.sin((t - s) / 0.35 * math.pi)) if s <= t <= s + 0.35 else 0
        if c == "puzya":
            for s in (25.0, 25.6, 41.6, 42.2, 42.8, 43.4, 44.0):
                v += 26 * math.sin((t - s) / 0.4 * math.pi) if s <= t <= s + 0.4 else 0
        if t > T_PARTY and c in ("tosha", "kipish"):
            v += 14 * abs(math.sin((t - T_PARTY) * 4 + (1 if c == "tosha" else 0)))
        return v

    def hop_x(c):
        return 0.0

    boil = ease(seg01(t, T_BOIL[0] - 0.5, T_BOIL[0] + 0.5)) * (1 - ease(seg01(t, T_BOIL[1], T_BOIL[1] + 1.5)))
    squash = 0.0
    if T_LAND <= t <= T_LAND + 0.5:
        squash = math.sin((t - T_LAND) / 0.5 * math.pi)
    for s in (25.0, 25.6, 41.6, 42.2, 42.8, 43.4, 44.0):
        if s + 0.38 <= t <= s + 0.5:
            squash = 0.6
    fat = ease(seg01(t, T_LAND + 0.2, T_LAND + 1.0)) * (1 - 0.6 * ease(seg01(t, 40, 42)))

    return {
        "mouth": mouth_of, "look": look, "blink": blink, "angry": angry, "hop": hop, "hop_x": hop_x,
        "boil": boil, "squash": squash, "fat": fat,
        "in_toaster": T_INTO_TOASTER + 0.5 <= t < T_POP,
        "speaker": current_speaker(),
    }


def camera(t):
    """(зум, центр x, центр y)"""
    keys = [
        (3.5, 1.0, 640, 360),
        (4.3, 1.0, 640, 360),
        (4.8, 1.35, 780, 380),   # Кипиш
        (8.0, 1.35, 780, 380),
        (8.6, 1.35, 520, 380),   # Тоша
        (15.0, 1.35, 520, 380),
        (15.6, 1.2, 650, 380),   # оба
        (20.5, 1.2, 650, 380),
        (21.6, 1.7, 840, 370),   # ЗАКИПАЮ — наезд
        (24.6, 1.7, 840, 370),
        (25.4, 1.4, 1040, 380),  # Пузя
        (28.1, 1.4, 1040, 380),
        (28.6, 1.15, 700, 380),  # НЕТ!
        (30.0, 1.0, 640, 360),   # общий план, полёт тоста
        (32.3, 1.0, 640, 360),
        (32.9, 1.5, 1060, 390),  # «впитала»
        (35.6, 1.5, 1060, 390),
        (36.3, 1.45, 260, 380),  # Палыч
        (41.0, 1.45, 260, 380),
        (41.8, 1.0, 640, 360),   # финал
        (99, 1.0, 640, 360),
    ]
    for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = ease((t - t0) / (t1 - t0))
            return lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k)
    return 1.0, 640, 360


BG = None


def render_scene(t, fi):
    img = BG.copy()
    p = Pen(img)
    st = state(t, fi)
    draw_palych(p, t, st)
    draw_plate(p, t, st)
    draw_tosha(p, t, st)
    draw_puzya(p, t, st)

    # ломтик хлеба
    if t < T_INTO_TOASTER:
        wob = math.sin(t * 3) * 0.03
        draw_bread_slice(p, 650, 512, 1.0, wob)
    elif t < T_INTO_TOASTER + 0.55:
        k = seg01(t, T_INTO_TOASTER, T_INTO_TOASTER + 0.55)
        x = lerp(650, 405, k)
        y = lerp(512, 380, k) - 140 * math.sin(k * math.pi)
        if k < 0.85:
            draw_bread_slice(p, x, y, lerp(1, 0.8, k), -k * 2 * math.pi)
    # летящий тост
    if T_POP <= t < T_LAND + 0.6:
        k = seg01(t, T_POP, T_LAND)
        x = lerp(405, 1100, k)
        y = lerp(370, 420, k) - 300 * math.sin(k * math.pi)
        sink = seg01(t, T_LAND, T_LAND + 0.6)
        sc = 0.8 * (1 - sink)
        if sc > 0.05:
            draw_toast(p, x, y + sink * 40, k * 3 * math.pi, sc)

    draw_kipish(p, t, st)

    # конфетти
    if t > T_PARTY:
        for (cx, cy, vx, vy, c, ph) in CONF:
            dt = t - T_PARTY
            x = cx + vx * dt
            y = cy + vy * dt + 160 * dt * dt
            if y < 740:
                a = (dt * 6 + ph)
                pts = rot([(x - 6, y - 3), (x + 6, y - 3), (x + 6, y + 3), (x - 6, y + 3)], x, y, a)
                p.poly(pts, c, outline=None)

    # камера
    z, cx, cy = camera(t)
    if z > 1.001:
        cw, ch = W * SS / z, H * SS / z
        x0 = min(max(cx * SS - cw / 2, 0), W * SS - cw)
        y0 = min(max(cy * SS - ch / 2, 0), H * SS - ch)
        img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)

    # субтитры
    d = ImageDraw.Draw(img)
    for lid, (_, a, b, who, text, t0) in LINES.items():
        if t0 - 0.1 <= t <= t0 + (b - a) + 0.3:
            f = ImageFont.truetype(FONT_B, 30)
            fn = ImageFont.truetype(FONT_B, 24)
            name = NAMES[who] + ":  "
            wn = d.textlength(name, font=fn)
            wt = d.textlength(text, font=f)
            tot = wn + wt
            x0 = (W - tot) / 2
            yb = 660 if lid != "T4" else 610
            d.rounded_rectangle([x0 - 20, yb - 28, x0 + tot + 20, yb + 26], 14, fill=(20, 15, 15))
            d.text((x0, yb), name, font=fn, fill=NAME_COL[who], anchor="lm")
            d.text((x0 + wn, yb), text, font=f, fill=(255, 255, 255), anchor="lm")
    return img


def render_title(t, end=False):
    img = Image.new("RGB", (W * SS, H * SS), (250, 190, 70))
    p = Pen(img)
    # лучи
    for i in range(16):
        a0 = i * math.pi / 8 + t * 0.3
        a1 = a0 + math.pi / 16
        p.poly([(640, 360), (640 + 1200 * math.cos(a0), 360 + 1200 * math.sin(a0)),
                (640 + 1200 * math.cos(a1), 360 + 1200 * math.sin(a1))], (255, 210, 100), outline=None)
    pop = ease(min(1, t / 0.6))
    s = 0.6 + 0.4 * pop + 0.03 * math.sin(t * 5)
    if not end:
        p.text(640, 250, "КУХОННАЯ", 96 * s, (230, 60, 50), stroke=6, stroke_fill=(60, 30, 20))
        p.text(640, 360, "БАНДА", 120 * s, (255, 255, 255), stroke=7, stroke_fill=(60, 30, 20))
        if t > 0.9:
            p.text(640, 480, "Серия 1. Последний ломтик", 40, (60, 30, 20))
    else:
        p.text(640, 300, "КОНЕЦ", 120 * s, (255, 255, 255), stroke=7, stroke_fill=(60, 30, 20))
        p.text(640, 420, "Кухонная банда вернётся!", 40, (60, 30, 20))
    img = img.resize((W, H), Image.LANCZOS)
    return img


def render_frame(fi):
    t = fi / FPS
    if t < T_SCENE:
        img = render_title(t)
        if t > T_SCENE - 0.4:   # шторка
            k = (t - (T_SCENE - 0.4)) / 0.4
            sc = render_scene(T_SCENE, int(T_SCENE * FPS))
            img = Image.blend(img, sc, k)
    elif t >= T_END:
        img = render_title(t - T_END, end=True)
        if t < T_END + 0.4:
            k = (t - T_END) / 0.4
            img = Image.blend(render_scene(T_END, fi), img, k)
        if t > DUR - 1.0:
            img = Image.blend(img, Image.new("RGB", (W, H), 0), (t - (DUR - 1.0)))
    else:
        img = render_scene(t, fi)
    img.save(os.path.join(TMP, f"f{fi:05d}.jpg"), quality=92)
    return fi


def init(env, conf, bg_bytes):
    global ENV, CONF, BG
    ENV, CONF = env, conf
    BG = Image.frombytes("RGB", (W * SS, H * SS), bg_bytes)


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    print("Свожу звук...", flush=True)
    mix, env = build_audio()
    wav = os.path.join(TMP, "audio.wav")
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())

    rng = random.Random(7)
    conf = [(rng.uniform(100, 1180), rng.uniform(-80, -10), rng.uniform(-60, 60), rng.uniform(-50, 80),
             rng.choice([(230, 60, 60), (60, 160, 230), (250, 210, 60), (90, 190, 90), (220, 100, 220)]),
             rng.uniform(0, 6)) for _ in range(120)]
    bg = make_background()
    n = int(DUR * FPS)
    print(f"Рисую {n} кадров...", flush=True)
    only = [int(a) for a in sys.argv[1:]]
    frames = only or list(range(n))
    with Pool(os.cpu_count(), initializer=init, initargs=(env, conf, bg.tobytes())) as pool:
        for i, _ in enumerate(pool.imap_unordered(render_frame, frames, chunksize=8)):
            if i % 100 == 0:
                print(f"  {i}/{len(frames)}", flush=True)
    if only:
        return
    print("Собираю MP4...", flush=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(TMP, "f%05d.jpg"),
                    "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print("Готово:", OUT, flush=True)


if __name__ == "__main__":
    main()
