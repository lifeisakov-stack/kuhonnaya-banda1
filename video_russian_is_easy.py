# Видео «Кухонная банда — Russian is easy» (9:16, 1080x1920, 30 к/с).
#
# Герои и кухня — из grafika/geroi.py (точная графика по серии 1, формы не меняем).
# Берёт озвучку audio/V01.wav … audio/V17.wav (ozvuchka.py, серия russian_is_easy),
# рисует кадры в SVG, переводит в PNG через rsvg-convert, добавляет эмодзи,
# сочиняет фоновую «польку» и собирает video/russian_is_easy.mp4.
#
# Нужно: rsvg-convert (librsvg2-bin), ffmpeg, шрифт Open Sans, Noto Color Emoji,
#        python: numpy, soundfile, pillow.

import hashlib
import math
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "grafika"))
import geroi  # noqa: E402
from geroi import (COL, CY, H, OUT, SUBFONT, W, camera, esc, floor_room, frame,  # noqa: E402
                   kipish, kitchen, palych, puzya, subtitle, tosha, toast_slice)

AUDIO_DIR = "audio"
OUT_DIR = "video"
OUT_FILE = os.path.join(OUT_DIR, "russian_is_easy.mp4")
WORK = os.path.join(OUT_DIR, "_frames")
FPS = 30
BPM = 112

GREEN = "#2E7D32"
ORANGE = "#EF6C00"

# шрифт для замеров текста в subtitle(): на сервере нет google-fonts, берём системный Open Sans
for _p in ["/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf", geroi.SUBFONT_FILE,
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
    if os.path.exists(_p):
        geroi.SUBFONT_FILE = _p
        break
EMOJI_FILE = next((p for p in ["/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
                               "/usr/share/fonts/noto/NotoColorEmoji.ttf"] if os.path.exists(p)), None)

KX, TX, PX = 150, 482, 805  # места героев на столешнице, как в сериях
FR = (215, 265)             # холодильник Палыч в своей комнате

# ------------------------------------------------------------------ сценарий
# kind: line — реплика в белой карточке (как в сериях), слова подсвечиваются цветом героя
#       ru — фраза-загадка (карточка) + внизу что она значит
#       vocab — крупно: сначала значение (зелёным), потом слово (оранжевым) + карточка с эмодзи
#       header — крупная надпись
#       karaoke — финальная скороговорка
SEGMENTS = [
    dict(f="V01", who="tosha", shot="wide", kind="line", text="Русский — это легко, да?"),
    dict(f="V02", who="tosha", shot="close", kind="line", text="Что значит «есть»?"),
    dict(f="V03", who="kipish", shot="close", kind="vocab", en="Кушать", ru="Есть", card=("🍴", "кушать", "есть")),
    dict(f="V04", who="tosha", shot="close", kind="vocab", en="Имеется", ru="Есть", card=("👉", "имеется", "есть")),
    dict(f="V05", who="puzya", shot="close", kind="vocab", en="Так точно!", ru="Есть!", card=("🫡", "так точно", "есть")),
    dict(f="V06", who="palych", shot="close", kind="vocab", en="Моё", ru="Мой", card=("🙋", "моё", "мой")),
    dict(f="V07", who="puzya", shot="close", kind="vocab", en="Помой!", ru="Мой!", card=("🧽", "помой", "мой")),
    dict(f="V08", who="palych", shot="close", kind="vocab", en="Не мыть", ru="Не мой", card=("🙅", "не мыть", "не мой")),
    dict(f="V09", who="tosha", shot="close", kind="vocab", en="Батон", ru="Хлеб", card=("🍞", "батон", "хлеб")),
    dict(f="V10", who="tosha", shot="wide", kind="header", text="А теперь попробуй"),
    dict(f="V11", who="kipish", shot="close", kind="ru", text="Есть есть есть?", sub="(есть что поесть?)"),
    dict(f="V12", who="tosha", shot="close", kind="ru", text="Есть! Есть есть есть!", sub="(так точно! есть что поесть!)"),
    dict(f="V13", who="palych", shot="close", kind="ru", text="Хлеб — мой.", sub="(это моё)"),
    dict(f="V14", who="puzya", shot="close", kind="ru", text="Мой? Мою!", sub="(помыть? помою!)"),
    dict(f="V15", who="palych", shot="close", kind="ru", text="Мой — не мой!", sub="(он мой — не мой его!)"),
    dict(f="V16", who="kipish", shot="karaoke", kind="karaoke",
         text="Есть есть есть? Есть! Есть есть есть! Хлеб мой? Мой! Мой — не мой!",
         lines=["Есть есть есть?", "Есть! Есть есть есть!", "Хлеб мой? Мой!", "Мой — не мой!"],
         subs=["(есть что поесть? так точно, есть!)", "(хлеб мой? помой!)", "(он мой — не мой его!)"]),
    dict(f="V17", who="puzya", shot="close", kind="line", text="Ой… я его опять впитала."),
]
PAD = {"line": (0.2, 0.4), "ru": (0.15, 0.4), "vocab": (0.55, 0.35), "header": (0.2, 0.3), "karaoke": (0.3, 0.6)}
INTRO = 0.6
END_CARD = 3.0

# выражение лица говорящего в каждой реплике
FACE = {
    "V01": dict(eyes="half", brows="smug", mouth="smirk"),
    "V02": dict(eyes="half", brows="smug", mouth="smirk"),
    "V03": dict(eyes="happy", mouth="smile"),
    "V04": dict(eyes="half", brows="smug", mouth="smirk"),
    "V05": dict(eyes="open", brows="arch", mouth="smile"),
    "V06": dict(eyes="half", brows="arch", mouth="smirk"),
    "V07": dict(eyes="happy", mouth="smile"),
    "V08": dict(eyes="half", brows="angry", mouth="frown"),
    "V09": dict(eyes="half", brows="smug", mouth="smirk"),
    "V10": dict(eyes="half", brows="smug", mouth="smile"),
    "V11": dict(eyes="open", brows="arch", mouth="o", look=(1, -0.3)),
    "V12": dict(eyes="wink", brows="smug", mouth="smile"),
    "V13": dict(eyes="half", brows="arch", mouth="smirk"),
    "V14": dict(eyes="happy", mouth="smile"),
    "V15": dict(eyes="open", brows="angry", mouth="frown", vein=True),
    "V16": dict(eyes="open", brows="arch", mouth="smile"),
    "V17": dict(eyes="wide", brows="worried", mouth="wavy", sweat=True),
}


# ------------------------------------------------------------------ звук
def load_voice(name):
    a, sr = sf.read(os.path.join(AUDIO_DIR, f"{name}.wav"), dtype="float32")
    if a.ndim > 1:
        a = a.mean(1)
    env = np.abs(a)
    thr = max(0.02, env.max() * 0.04)
    idx = np.where(env > thr)[0]
    if len(idx):
        a = a[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.06 * sr)]
    return a / max(0.05, np.abs(a).max()) * 0.85, sr


def rms_track(a, sr):
    hop = sr // FPS
    n = max(1, len(a) // hop)
    r = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    return r / max(1e-6, r.max())


def pluck(freq, dur, sr, bright=0.5):
    """Щипок струны (Карплус-Стронг) — похоже на балалайку."""
    n = int(dur * sr)
    period = max(2, int(sr / freq))
    buf = np.random.default_rng(int(freq * 1000)).uniform(-1, 1, period).astype(np.float32)
    out = np.empty(n, dtype=np.float32)
    for i in range(n):
        j = i % period
        out[i] = buf[j]
        buf[j] = 0.996 * (bright * buf[j] + (1 - bright) * buf[(j + 1) % period])
    return out * np.linspace(1, 0.2, n, dtype=np.float32)


def kick(sr):
    t = np.arange(int(0.18 * sr)) / sr
    f = 50 + 90 * np.exp(-t * 30)
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 18)).astype(np.float32)


def hat(sr):
    n = int(0.05 * sr)
    x = np.diff(np.random.default_rng(7).uniform(-1, 1, n).astype(np.float32), prepend=0)
    return x * np.exp(-np.arange(n) / sr * 70).astype(np.float32)


def bell(sr, f0=1568, length=0.8):
    t = np.arange(int(length * sr)) / sr
    x = np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 2.76 * t) + 0.25 * np.sin(2 * np.pi * f0 * 5.4 * t)
    return (x * np.exp(-t * 6) / 1.75).astype(np.float32)


def add(dst, src, at, gain=1.0):
    i = int(at)
    if 0 <= i < len(dst):
        src = src[: len(dst) - i]
        dst[i: i + len(src)] += src * gain


def note(name):
    semis = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]] + (1 if "#" in name else 0)
    return 440.0 * 2 ** ((semis - 9 + 12 * (int(name[-1]) - 4)) / 12)


def make_music(total, sr):
    """Весёлая «полька»: бас на 1 и 3, аккорд на 2 и 4, подголосок."""
    out = np.zeros(int(total * sr) + sr, dtype=np.float32)
    beat = 60 / BPM
    prog = [("A2", ["A3", "C4", "E4"]), ("D2", ["D4", "F4", "A4"]),
            ("E2", ["E3", "G#3", "B3"]), ("A2", ["A3", "C4", "E4"])]
    melody = ["E5", "E5", "D5", "C5", "D5", "D5", "C5", "B4", "B4", "C5", "D5", "B4", "C5", "A4", "A4", "A4"]
    k, hh, cache = kick(sr), hat(sr), {}

    def pl(n, d, b):
        if (n, d, b) not in cache:
            cache[(n, d, b)] = pluck(note(n), d, sr, b)
        return cache[(n, d, b)]

    for i in range(int(total / beat) + 2):
        t = i * beat * sr
        bass, chord = prog[(i // 4) % 4]
        if i % 2 == 0:
            add(out, pl(bass, 0.45, 0.6), t, 0.55)
            add(out, k, t, 0.5)
        else:
            for c in chord:
                add(out, pl(c, 0.3, 0.4), t, 0.22)
        add(out, hh, t + beat * sr / 2, 0.08)
        add(out, pl(melody[i % 16], beat * 0.9, 0.5), t, 0.16)
    return out


# ------------------------------------------------------------------ временная шкала
def word_times(text, v0, v1):
    """Начало каждого слова — по числу гласных, с паузами на знаках препинания."""
    words = text.split()
    wts, pauses = [], []
    for w in words:
        wts.append(max(1, len(re.findall(r"[аеёиоуыэюя]", w.lower()))))
        pauses.append(0.8 if re.search(r"[?!.…—]$", w) else 0.0)
    total = sum(wts) + sum(pauses[:-1])
    unit = (v1 - v0) / max(total, 1e-9)
    out, t = [], v0
    for w, p in zip(wts, pauses):
        out.append(t)
        t += (w + p) * unit
    return words, out


def build_timeline():
    segs, t, sr = [], INTRO, 24000
    for s in SEGMENTS:
        a, sr = load_voice(s["f"])
        pre, post = PAD[s["kind"]]
        seg = dict(s, a=a, rms=rms_track(a, sr), start=t, v0=t + pre, v1=t + pre + len(a) / sr)
        seg["end"] = seg["v1"] + post
        segs.append(seg)
        t = seg["end"]
    return segs, sr, t + END_CARD


# ------------------------------------------------------------------ кадр
def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def blink(t, ex, ph=0.0):
    if ex.get("eyes", "open") in ("open", "half", "wide") and ((t + ph) % 3.1) < 0.1:
        return dict(ex, eyes="closed")
    return ex


def beat_bob(t, ph=0.0, amp=8):
    return -abs(math.sin(math.pi * (t * BPM / 60) + ph)) * amp


def bunting():
    """Гирлянда флажков над кухней — примета тренда."""
    cols = ["#E04A3A", "#F5C842", "#2B7BD0", "#4CAF50"]
    y0 = 560
    path = " ".join(f"{'M' if i == 0 else 'L'}{x},{y0 + 30 * math.sin(x / 170):.1f}" for i, x in enumerate(range(-40, W + 41, 30)))
    s = f'<path d="{path}" fill="none" stroke="{OUT}" stroke-width="5"/>'
    for i, x in enumerate(range(0, W + 1, 72)):
        y = y0 + 30 * math.sin(x / 170)
        s += f'<path d="M{x-26},{y:.1f} L{x+26},{y:.1f} L{x},{y+62:.1f} Z" fill="{cols[i % 4]}" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
    return s


def kitchen_world(t, talk_who, talk, seg_f, extra=None):
    """Кухня с Кипишем, Тошей и Пузей. talk_who — кто говорит, talk — открыт ли рот."""
    base = {"kipish": dict(eyes="open", mouth="smile", look=(1, 0)),
            "tosha": dict(eyes="half", brows="flat", mouth="line", look=(-1, 0)),
            "puzya": dict(eyes="open", mouth="smile", look=(-1, 0))}
    if seg_f in FACE and talk_who in base:
        base[talk_who] = dict(FACE[seg_f])
    if seg_f == "END":
        base = {"kipish": dict(eyes="happy", mouth="smile"), "tosha": dict(eyes="wink", brows="smug", mouth="smile"),
                "puzya": dict(eyes="happy", mouth="smile")}
    ex = {}
    for i, w in enumerate(("kipish", "tosha", "puzya")):
        e = blink(t, base[w], ph=i * 1.1)
        if w == talk_who and talk:
            e = dict(e, mouth="open")
        ex[w] = e
    dy = {w: beat_bob(t, i * 0.7, 14 if w == talk_who else 6) for i, w in enumerate(("kipish", "tosha", "puzya"))}
    toast_up = 50 if (seg_f in ("V09", "V12") and talk) else 0  # тосты подпрыгивают на «хлеб»
    extra = extra or {}
    w = kitchen() + bunting()
    w += kipish(KX, CY, ex["kipish"], dy["kipish"], steam=3 if seg_f in ("V11", "V16") else 1)
    w += tosha(TX, CY, ex["tosha"], dy["tosha"], toast_up=toast_up, shine=seg_f in ("V12", "END"))
    w += puzya(PX, CY, ex["puzya"], dy["puzya"], s=1.22 if extra.get("puffed") else 1.0)
    if extra.get("toast"):
        w += toast_slice(PX - 260, CY - 175, 90, 175)
    return w


def palych_world(t, talk, seg_f, z=1.15):
    e = blink(t, dict(FACE.get(seg_f, dict(eyes="half", brows="arch", mouth="smirk"))))
    if talk:
        e = dict(e, mouth="open")
    shake = math.sin(t * 60) * 5 if (talk and seg_f == "V15") else 0
    w = floor_room() + f'<g transform="translate({shake:.1f},0)">' + palych(*FR, e) + '</g>'
    return camera(w, 540, 0, z, ay=0)  # прижато к верху: лицо ниже карточек


def big_word(text, color, y=300, size=130):
    return (f'<text x="{W/2}" y="{y}" font-family="{SUBFONT}" font-weight="800" font-size="{size}" text-anchor="middle" '
            f'fill="{color}" stroke="#fff" stroke-width="18" paint-order="stroke" stroke-linejoin="round">{esc(text)}</text>')


def card(en, ru, k):
    """Белая карточка «кушать = есть» (эмодзи добавляется потом, PIL-ом). k — анимация появления 0..1."""
    s = 0.6 + 0.4 * (1 - (1 - k) ** 3) + 0.06 * math.sin(k * math.pi)
    cw, ch, cx, cy = 520 * s, 230 * s, W / 2, 480
    g = f'<rect x="{cx-cw/2+6:.1f}" y="{cy-ch/2+10:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="{30*s:.1f}" fill="#000" opacity="0.12"/>'
    g += f'<rect x="{cx-cw/2:.1f}" y="{cy-ch/2:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="{30*s:.1f}" fill="#fff" stroke="{OUT}" stroke-width="6"/>'
    fs = 52 * s
    if ru:
        line = f'<tspan fill="#2B2B2B">{esc(en)} = </tspan><tspan fill="{ORANGE}">{esc(ru)}</tspan>'
    else:
        line = f'<tspan fill="#2B2B2B">{esc(en)} =</tspan>'
    g += f'<text x="{cx}" y="{cy+ch*0.36:.1f}" font-family="{SUBFONT}" font-weight="800" font-size="{fs:.1f}" text-anchor="middle" xml:space="preserve">{line}</text>'
    return g, (cx, cy - ch * 0.16, 95 * s)


def karaoke_block(lines, hi, y=120, fs=74):
    """Скороговорка: каждая фраза — своей строкой, текущее слово оранжевым, спетые — тёмные."""
    f = geroi._font(fs)
    space = f.getlength(" ")
    lh = fs * 1.32
    widths = [sum(f.getlength(w) for w in ln.split()) + space * (len(ln.split()) - 1) for ln in lines]
    cw, ch = max(widths) + 90, len(lines) * lh + 46
    x0 = W / 2 - cw / 2
    s = f'<rect x="{x0+5:.1f}" y="{y+8}" width="{cw:.1f}" height="{ch:.1f}" rx="22" fill="#000" opacity="0.12"/>'
    s += f'<rect x="{x0:.1f}" y="{y}" width="{cw:.1f}" height="{ch:.1f}" rx="22" fill="#fff" stroke="#E6E6E6" stroke-width="3"/>'
    idx = 0
    for li, ln in enumerate(lines):
        x = W / 2 - widths[li] / 2
        ty = y + 23 + fs * 1.05 + li * lh
        for w in ln.split():
            c = ORANGE if idx == hi else ("#2B2B2B" if idx < hi else "#B0B0B0")
            s += f'<text x="{x:.1f}" y="{ty:.1f}" font-family="{SUBFONT}" font-weight="700" font-size="{fs}" fill="{c}">{esc(w)}</text>'
            x += f.getlength(w) + space
            idx += 1
    return s


def bottom_note(text):
    return (f'<text x="{W/2}" y="1790" font-family="{SUBFONT}" font-weight="800" font-size="54" text-anchor="middle" '
            f'fill="#fff" stroke="{OUT}" stroke-width="12" paint-order="stroke" stroke-linejoin="round">{esc(text)}</text>')


def build_frame(segs, t):
    """Возвращает (svg, эмодзи-или-None)."""
    seg = next((s for s in segs if s["start"] <= t < s["end"]), None)
    emo = None
    if seg is None:  # заставка в начале и финал
        is_end = t >= segs[-1]["end"]
        t_end = t - segs[-1]["end"]
        w = kitchen_world(t, None, False, "END" if is_end else "")
        world = camera(w, 540, CY, 1.0 + (0.03 * ease(t_end / 3) if is_end else 0), ay=1470)
        ov = ""
        if is_end:
            k = ease(t_end / 0.35)
            size = int(150 * (0.7 + 0.3 * k))
            ov = big_word("RUSSIAN", GREEN, 300, size) + big_word("IS EASY", GREEN, 460, size)
            ov += bottom_note("#кухоннаябанда  #russianiseasy")
            emo = ("🙂", W / 2, 610, int(150 * (0.7 + 0.3 * k)))
        return frame(world, ov), emo

    who, f = seg["who"], seg["f"]
    talk = False
    if seg["v0"] <= t < seg["v1"]:
        k = int((t - seg["v0"]) * FPS)
        r = seg["rms"][min(k, len(seg["rms"]) - 1)]
        talk = (r > 0.18 and (k // 3) % 2 == 0) or r > 0.6
    p = (t - seg["start"]) / max(0.1, seg["end"] - seg["start"])
    extra = {"toast": f == "V14" and t < seg["v1"], "puffed": f == "V17" and t >= seg["v0"]}

    # --- камера
    if who == "palych":
        world = palych_world(t, talk, f, 1.42 + 0.06 * ease(p))
    else:
        w = kitchen_world(t, who, talk, f, extra)
        fx = {"kipish": KX + 80, "tosha": TX, "puzya": PX - 60}[who]
        shot = seg["shot"]
        if shot == "karaoke":
            phrase = int((t - seg["v0"]) / max(0.1, (seg["v1"] - seg["v0"]) / 4)) if t >= seg["v0"] else 0
            shot = "close" if phrase % 2 == 1 else "wide"
        if shot == "wide":
            world = camera(w, 540, CY, 1.0 + 0.04 * ease(p), ay=1470)
        else:
            world = camera(w, fx, CY, 1.9 * (1 + 0.05 * ease(p)), ay=1470)

    # --- надписи
    ov = ""
    kind = seg["kind"]
    if kind in ("line", "ru", "karaoke"):
        ws, wt = word_times(seg["text"], seg["v0"], seg["v1"])
        hi = -1
        for i, w0 in enumerate(wt):
            if t >= w0:
                hi = i
        if t >= seg["v1"]:
            hi = len(ws) - 1
        color = COL[who] if kind == "line" else ORANGE
        if kind == "karaoke":
            ov += karaoke_block(seg["lines"], hi)
        else:
            ov += subtitle(ws, hi, color, 150, fs=66)
        if kind == "ru":
            ov += bottom_note(seg["sub"])
        if kind == "karaoke":
            part = int((t - seg["v0"]) / max(0.1, seg["v1"] - seg["v0"]) * len(seg["subs"]))
            ov += bottom_note(seg["subs"][max(0, min(len(seg["subs"]) - 1, part))])
    elif kind == "header":
        ov += big_word("А теперь", GREEN, 300) + big_word("попробуй!", GREEN, 450)
    elif kind == "vocab":
        ch_, en, ru = seg["card"]
        if t < seg["v0"]:
            ov += big_word(seg["en"], GREEN)
            c, pos = card(en, "", ease((t - seg["start"]) / 0.25))
        else:
            ov += big_word(seg["ru"], ORANGE)
            c, pos = card(en, ru, 1.0)
        ov += c
        emo = (ch_, pos[0], pos[1], int(pos[2]))
    return frame(world, ov), emo


# ------------------------------------------------------------------ эмодзи поверх PNG
_emo_cache = {}


def paste_emoji(png_path, emo):
    if not EMOJI_FILE or emo is None:
        return
    ch, cx, cy, size = emo
    key = (ch, size)
    if key not in _emo_cache:
        f = ImageFont.truetype(EMOJI_FILE, 109)
        im = Image.new("RGBA", (180, 180))
        ImageDraw.Draw(im).text((20, 20), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox())
        k = size / max(im.width, im.height)  # вписываем в квадрат size x size
        _emo_cache[key] = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    e = _emo_cache[key]
    img = Image.open(png_path).convert("RGB")
    img.paste(e, (int(cx - e.width / 2), int(cy - e.height / 2)), e)
    img.save(png_path)


# ------------------------------------------------------------------ сборка
def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if os.path.exists(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK)
    segs, sr, total = build_timeline()
    print(f"Длительность: {total:.1f} c", flush=True)

    # --- звук
    n = int(total * sr) + sr
    voice = np.zeros(n, dtype=np.float32)
    for s in segs:
        add(voice, s["a"], s["v0"] * sr)
    music = make_music(total, sr)[:n]
    duck = np.convolve(np.abs(voice), np.ones(int(0.15 * sr)) / (0.15 * sr), mode="same")
    duck = 1 - 0.55 * np.clip(duck * 8, 0, 1)
    fx = np.zeros(n, dtype=np.float32)
    add(fx, bell(sr, 2093, 0.6), 0.1 * sr, 0.35)  # «дзынь» тостера в начале
    for s in segs:
        if s["kind"] == "vocab":
            add(fx, bell(sr, 1568, 0.5), (s["v0"] - 0.05) * sr, 0.12)
    add(fx, bell(sr, 2093, 1.2), segs[-1]["end"] * sr, 0.45)
    mix = np.tanh((voice + music * duck * 0.55 + fx) * 1.1) * 0.9
    wav_path = os.path.join(WORK, "mix.wav")
    sf.write(wav_path, mix[: int(total * sr)], sr)

    # --- кадры: одинаковые SVG рисуем один раз
    n_frames = int(total * FPS)
    uniq, order, emos = {}, [], {}
    for fi in range(n_frames):
        svg, emo = build_frame(segs, fi / FPS)
        h = hashlib.md5((svg + repr(emo)).encode()).hexdigest()
        if h not in uniq:
            uniq[h] = len(uniq)
            with open(os.path.join(WORK, f"u{uniq[h]:05d}.svg"), "w") as fh:
                fh.write(svg)
            emos[uniq[h]] = emo
        order.append(uniq[h])
    print(f"Кадров: {n_frames}, разных: {len(uniq)}. Рисую...", flush=True)
    cpus = os.cpu_count() or 2
    subprocess.run(f"ls {WORK}/*.svg | xargs -P {cpus} -I{{}} sh -c 'rsvg-convert -w {W} -h {H} \"$0\" -o \"${{0%.svg}}.png\"' {{}}",
                   shell=True, check=True)
    for i, emo in emos.items():
        paste_emoji(os.path.join(WORK, f"u{i:05d}.png"), emo)

    with open(os.path.join(WORK, "list.txt"), "w") as lst:
        for i in order:
            lst.write(f"file 'u{i:05d}.png'\nduration {1 / FPS:.6f}\n")
        lst.write(f"file 'u{order[-1]:05d}.png'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "list.txt"),
                    "-i", wav_path, "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT_FILE],
                   check=True)
    shutil.rmtree(WORK)
    print(f"Готово: {OUT_FILE}", flush=True)


if __name__ == "__main__":
    main()
