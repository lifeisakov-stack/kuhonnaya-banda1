# Кухонная банда — шорт «Следи за хлебом» (9:16, ~23 с, зацикленный).
# Графика — grafika/geroi.py (эталон серии 1). Голоса — образцы героев из корня репозитория.
#
#   python3 grafika/short_sledi_za_hlebom.py   ->  shorts/kuhonnaya_banda_sledi_za_hlebom.mp4
#
# Нужно: python3, numpy, rsvg-convert (librsvg2-bin), ffmpeg, шрифт Open Sans (fonts-open-sans).
import hashlib
import math
import os
import shutil
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geroi import (W, H, CY, OUT, LW, SUBFONT, esc, kipish, tosha, puzya, palych, kitchen, floor_room,
                   toast_slice, sparkle, sfx, camera, frame)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_MP4 = os.path.join(ROOT, "shorts", "kuhonnaya_banda_sledi_za_hlebom.mp4")
TMP = os.environ.get("KB_TMP", "/tmp/kb_short_sledi")
FPS = 30
SR = 44100

# ------------------------------------------------------------------ сценарий (секунды)
T_PLAN = 3.75        # Тоша: «Спокойно. У меня план.»
T_SHUF = 6.35        # общий план, хлеб прыгает в Тошу
T_JUMP = (6.45, 6.95)
SWAP_DUR = [0.55, 0.5, 0.45, 0.4, 0.37, 0.35]
SWAPS = [(0, 1), (1, 2), (0, 2), (0, 1), (1, 2), (0, 2)]
T_SW0 = 7.05
T_ASK = 9.85         # «1, 2 или 3?» + отсчёт
T_REV = 12.35        # вскрытие
T_PAL = 14.95        # холодильник Палыч
T_DOOR = 16.35
T_BOIL = 19.75       # «Всё. Я ЗАКИПАЮ!»
DUR = 23.45

SLOTX = [190, 540, 890]
SC = 0.9                                    # масштаб героев на общем плане
START = ["kipish", "tosha", "puzya"]        # хлеб у Тоши — он в центре, как напёрсток

# реплики: (файл, начало, конец, кто, время в ролике, [(слово/фраза, время в файле, выделить)])
LINES = [
    ("kipish.mp3", 0.0, 3.62, "kipish", 0.05,
     [("ПОСЛЕДНИЙ", 0.1, 0), ("ХЛЕБ.", 0.85, 0), ("ОН", 2.05, 0), ("МОЙ!", 2.75, 1)]),
    ("tosha.mp3", 0.1, 2.5, "tosha", T_PLAN,
     [("СПОКОЙНО.", 0.2, 0), ("У МЕНЯ", 1.65, 0), ("ПЛАН.", 2.0, 1)]),
    ("tosha.mp3", 11.5, 12.4, "tosha", T_REV + 1.45, [("НЕТ!", 11.55, 1)]),
    ("palych.mp3", 0.1, 4.4, "palych", T_PAL + 0.15,
     [("ХЛЕБ", 0.2, 0), ("БЫЛ", 0.7, 0), ("У МЕНЯ.", 1.2, 1), ("ВЫ НЕ", 3.05, 0), ("СПРАШИВАЛИ.", 3.45, 0)]),
    ("kipish.mp3", 7.3, 10.45, "kipish", T_BOIL + 0.05,
     [("ВСЁ.", 7.4, 0), ("Я", 8.35, 0), ("ЗАКИПАЮ!", 8.6, 1)]),
]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def back_out(x):
    x = max(0.0, min(1.0, x))
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def seg(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a)))


# ------------------------------------------------------------------ напёрстки: кто где
def shuffle_state(t):
    """{герой: (x, подъём, порядок отрисовки)} в момент t."""
    order = list(START)
    ts = T_SW0
    for (a, b), d in zip(SWAPS, SWAP_DUR):
        if t < ts:
            break
        if t < ts + d:
            k = ease((t - ts) / d)
            wa, wb = order[a], order[b]
            pos = {w: (SLOTX[i], 0, 0) for i, w in enumerate(order)}
            # левый идёт вправо дугой сверху, правый скользит влево
            lo, hi = (a, b) if a < b else (b, a)
            wl, wr = order[lo], order[hi]
            jump = 230 if abs(hi - lo) == 2 else 170
            pos[wl] = (SLOTX[lo] + (SLOTX[hi] - SLOTX[lo]) * k, -jump * math.sin(math.pi * k), 2)
            pos[wr] = (SLOTX[hi] + (SLOTX[lo] - SLOTX[hi]) * k, -25 * math.sin(math.pi * k), 1)
            return pos, order
        order[a], order[b] = order[b], order[a]
        ts += d
    return {w: (SLOTX[i], 0, 0) for i, w in enumerate(order)}, order


FINAL = shuffle_state(99)[1]
SLOT_OF = {w: i for i, w in enumerate(FINAL)}
REVEAL = [i for i in (0, 2, 1) if FINAL[i] != "tosha"] + [SLOT_OF["tosha"]]
REV_T = [T_REV, T_REV + 0.65, T_REV + 1.3]
# секретный вылет тоста: посередине свопа, где Тоша летит дугой
_ts = T_SW0
T_SECRET = None
for (a, b), d in zip(SWAPS, SWAP_DUR):
    if T_SECRET is None and abs(a - b) == 2:
        T_SECRET = _ts + d * 0.35
    _ts += d


# ------------------------------------------------------------------ звук
def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def tone(freq, dur, decay=6.0, kind="sin", vol=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = np.broadcast_to(np.asarray(freq, dtype=np.float64), tt.shape) if np.ndim(freq) else np.full(n, float(freq))
    ph = 2 * np.pi * np.cumsum(f) / SR
    if kind == "sin":
        w = np.sin(ph)
    elif kind == "sq":
        w = np.sign(np.sin(ph)) * 0.45
    else:  # saw
        w = (((ph / (2 * np.pi)) % 1.0) * 2 - 1) * 0.5
    return (w * np.exp(-decay * tt) * vol).astype(np.float32)


def noise(dur, seed=0, smooth=1):
    n = np.random.default_rng(seed).standard_normal(int(dur * SR))
    if smooth > 1:
        n = np.convolve(n, np.ones(smooth) / smooth, "same")
    return n.astype(np.float32)


def env_ad(n, a=0.01, d=None):
    tt = np.arange(n) / SR
    e = np.clip(tt / a, 0, 1)
    if d:
        e *= np.exp(-tt / d)
    return e.astype(np.float32)


def whoosh(dur=0.32, seed=5):
    x = noise(dur, seed, 6)
    k = np.linspace(0, 1, len(x))
    return (x * np.sin(np.pi * k) ** 2 * 0.5).astype(np.float32)


def boing(dur=0.3, f0=250, f1=700):
    tt = np.arange(int(dur * SR)) / SR
    f = f0 + (f1 - f0) * tt / dur + 35 * np.sin(2 * np.pi * 20 * tt)
    return tone(f, dur, 6)


def build_audio():
    n = int(DUR * SR)
    voice = np.zeros(n, np.float32)
    sfx_ = np.zeros(n, np.float32)
    music = np.zeros(n, np.float32)
    mouth = {c: np.zeros(int(DUR * FPS) + 2, np.float32) for c in ("kipish", "tosha", "puzya", "palych")}
    cache = {}

    def add(buf, start, sig, vol=1.0):
        s = int(start * SR)
        if s >= n:
            return
        e = min(n, s + len(sig))
        buf[s:e] += vol * sig[:e - s]

    for f, a, b, who, t0, _ in LINES:
        if f not in cache:
            cache[f] = decode(os.path.join(ROOT, f))
        clip = cache[f][int(a * SR):int(b * SR)].copy()
        fd = int(0.015 * SR)
        clip[:fd] *= np.linspace(0, 1, fd)
        clip[-fd:] *= np.linspace(1, 0, fd)
        clip *= 0.9 / max(1e-6, np.abs(clip).max())
        add(voice, t0, clip)
        hop = SR // FPS
        r = np.array([np.sqrt(np.mean(clip[i * hop:(i + 1) * hop] ** 2)) for i in range(len(clip) // hop)])
        r /= max(1e-6, r.max())
        for i, v in enumerate(r):
            fi = int(round(t0 * FPS)) + i
            if fi < len(mouth[who]):
                mouth[who][fi] = max(mouth[who][fi], v)

    # --- звуковые эффекты
    add(sfx_, 0.0, boing(0.25, 500, 180), 0.25)                      # удар на первом кадре
    add(sfx_, T_JUMP[0], boing(0.35, 260, 900), 0.35)                # хлеб прыгает в тостер
    add(sfx_, T_JUMP[1] - 0.04, tone(1900, 0.05, 50, "sq"), 0.35)    # щелчок рычага
    ts = T_SW0
    for i, d in enumerate(SWAP_DUR):
        add(sfx_, ts, whoosh(d, 10 + i), 0.55)
        add(sfx_, ts + d * 0.95, tone(140, 0.12, 25), 0.35)          # приземление
        ts += d
    add(sfx_, T_SECRET, tone(np.linspace(900, 1500, int(0.12 * SR)), 0.12, 8), 0.12)  # тихий «чпок» — для внимательных
    for k in range(3):                                               # отсчёт 3-2-1
        add(sfx_, T_ASK + 0.45 + k * 0.7, tone(1500, 0.05, 40), 0.35)
        add(sfx_, T_ASK + 0.8 + k * 0.7, tone(1100, 0.05, 40), 0.2)
    # сердцебиение под отсчёт
    for k in range(4):
        add(sfx_, T_ASK + 0.3 + k * 0.62, tone(55, 0.18, 14), 0.7)
        add(sfx_, T_ASK + 0.45 + k * 0.62, tone(50, 0.18, 14), 0.5)
    for i, tr in enumerate(REV_T):
        add(sfx_, tr, boing(0.22, 300, 650), 0.3)
        if i < 2:   # мимо — «бззз»
            bz = tone(110, 0.42, 2, "sq") + tone(116, 0.42, 2, "sq")
            add(sfx_, tr + 0.18, bz, 0.22)
    # крошки сыплются из Тоши
    add(sfx_, REV_T[2] + 0.25, noise(0.5, 3, 2) * env_ad(int(0.5 * SR), 0.01, 0.15), 0.12)
    bz = tone(98, 0.6, 1.5, "sq") + tone(104, 0.6, 1.5, "sq")
    add(sfx_, REV_T[2] + 0.35, bz, 0.22)
    # переход к Палычу: вжух + «дун-дун-ДУУН»
    add(sfx_, T_PAL - 0.12, whoosh(0.4, 40), 0.7)
    for k, (f, d) in enumerate([(196, 0.28), (185, 0.28), (147, 1.3)]):
        st = T_PAL + 0.05 + k * 0.3
        s = tone(f, d, 1.2, "saw") + tone(f / 2, d, 1.2, "saw") + tone(f * 1.5, d, 2, "saw") * 0.4
        add(sfx_, st, s, 0.18)
    # дверь холодильника + «ПАЛЫЧ?!» — бум
    add(sfx_, T_DOOR, noise(0.25, 7, 30) * env_ad(int(0.25 * SR), 0.005, 0.08), 0.5)
    tt = np.arange(int(1.2 * SR)) / SR
    boom = np.sin(2 * np.pi * (70 - 25 * tt) * tt) * np.exp(-2.5 * tt)
    add(sfx_, T_DOOR + 0.25, boom.astype(np.float32), 0.9)
    for k in range(5):
        add(sfx_, T_DOOR + 0.3 + k * 0.08, tone(2600 + 400 * k, 0.4, 6), 0.05)   # блеск
    # кипение: бульканье и нарастающий свисток
    rng = np.random.default_rng(9)
    for k in range(40):
        st = T_BOIL + rng.uniform(0, DUR - T_BOIL)
        f = rng.uniform(250, 600)
        add(sfx_, st, tone(np.linspace(f, f * 1.8, int(0.06 * SR)), 0.06, 30), 0.08)
    wd = DUR - (T_BOIL + 1.3)
    tt = np.arange(int(wd * SR)) / SR
    f = 1500 + 1300 * (tt / wd) ** 1.5 + 60 * np.sin(2 * np.pi * 7 * tt)
    wh = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / wd) ** 0.7 + 0.15 * noise(wd, 2, 1) * (tt / wd)
    add(sfx_, T_BOIL + 1.3, wh.astype(np.float32), 0.16)

    # --- музыка: бодрый «бум-чик», 128 bpm
    beat = 60 / 128
    chords = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    mel = [523, 587, 659, 784, 659, 587, 523, 440, 523, 659, 784, 880, 784, 659, 587, 659]
    on = [(0.0, T_ASK), (T_DOOR + 1.6, DUR)]
    for lo, hi in on:
        k = int(math.ceil(lo / (beat / 2)))
        while k * beat / 2 < hi:
            st = k * beat / 2
            b = k // 2
            ch = chords[(b // 4) % 4]
            fast = T_SW0 <= st < T_ASK
            if k % 2 == 0:
                add(music, st, tone(ch[0] / 2, beat * 0.8, 6) + tone(ch[0] / 4, beat * 0.8, 6, "sq") * 0.4, 0.55)
                if b % 2 == 1:   # «чик» — шумовой хлопок
                    add(music, st, noise(0.12, k, 2) * env_ad(int(0.12 * SR), 0.002, 0.04), 0.35)
                add(music, st, tone(mel[b % len(mel)], beat * 0.45, 9, "sq"), 0.16)
            else:
                add(music, st, (tone(ch[1], beat * 0.3, 14) + tone(ch[2], beat * 0.3, 14)), 0.22)
            hat = noise(0.04, 100 + k, 1) * env_ad(int(0.04 * SR), 0.001, 0.01)
            add(music, st, hat, 0.12)
            if fast:   # на перемешивании — шестнадцатые и подъём
                add(music, st + beat / 4, hat, 0.12)
                add(music, st, tone(mel[(k * 3) % len(mel)] * 2, beat * 0.2, 18, "sq"), 0.07)
            k += 1
    # громкость музыки: тише под голосами
    act = np.convolve((np.abs(voice) > 0.03).astype(np.float32), np.ones(SR // 6) / (SR // 6), "same")
    music *= (1 - 0.6 * np.clip(act * 3, 0, 1)) * 0.5

    mix = voice + sfx_ + music
    mix /= max(1.0, np.abs(mix).max() / 0.97)
    for c in mouth:
        m = mouth[c]
        mouth[c] = np.maximum(m, np.concatenate([[0], m[:-1]]) * 0.6)
    return mix, mouth


# ------------------------------------------------------------------ графика: свои элементы
def loaf(x, y, s=1.0):
    """Буханка (низ по центру в x, y)."""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += (f'<path d="M-150,0 C-160,-80 -120,-120 0,-122 C120,-120 160,-80 150,0 Z" fill="#D9944E" '
          f'stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>')
    for dx in (-80, -25, 30, 85):
        g += f'<path d="M{dx-18},-95 Q{dx},-108 {dx+18},-78" fill="none" stroke="#F3D9A4" stroke-width="10" stroke-linecap="round"/>'
    g += f'<path d="M-118,-30 Q-122,-70 -95,-92" fill="none" stroke="#F0B887" stroke-width="9" stroke-linecap="round"/>'
    return g + '</g>'


def bread_slice(x, y, s=1.0, rot=0):
    """Один ломтик (низ по центру)."""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">' + toast_slice(-40, -160, 80, 160) + '</g>')


def big_x(x, y, k):
    if k <= 0:
        return ""
    s = back_out(k)
    g = f'<g transform="translate({x},{y}) scale({s}) rotate(-6)">'
    for a in (45, -45):
        g += f'<rect x="-95" y="-22" width="190" height="44" rx="22" transform="rotate({a})" fill="#E53935" stroke="{OUT}" stroke-width="10"/>'
    return g + '</g>'


def num_badge(x, y, n, k):
    if k <= 0:
        return ""
    s = back_out(k)
    return (f'<g transform="translate({x},{y}) scale({s})"><circle r="62" fill="#FFD43B" stroke="{OUT}" stroke-width="10"/>'
            f'<text y="30" font-family="{SUBFONT}" font-weight="800" font-size="88" text-anchor="middle" fill="{OUT}">{n}</text></g>')


def caption(text, y, k, hi, size=104, shake=0.0):
    """Крупные слова по центру: белые с толстой обводкой, ключевое — жёлтым."""
    s = 0.75 + 0.25 * back_out(min(1.0, k * 1.6))
    col = "#FFD43B" if hi else "#FFFFFF"
    dx = math.sin(k * 90) * shake
    return (f'<g transform="translate({540+dx:.1f},{y}) scale({s:.3f}) rotate({-2 if hi else 0})">'
            f'<text x="0" y="0" font-family="{SUBFONT}" font-weight="800" font-size="{size}" text-anchor="middle" '
            f'fill="{col}" stroke="{OUT}" stroke-width="16" paint-order="stroke" stroke-linejoin="round">{esc(text)}</text></g>')


def banner(t, text, sub=None, y=215):
    pulse = 1 + 0.035 * math.sin(t * 7)
    pop = back_out(min(1.0, t / 0.25)) if t < 0.25 else 1.0
    s = pulse * (0.6 + 0.4 * pop)
    w = 150 + len(text) * 43
    g = f'<g transform="translate(540,{y}) scale({s:.3f}) rotate(-2)">'
    g += f'<rect x="{-w/2+8}" y="-58" width="{w}" height="116" rx="26" fill="{OUT}" opacity="0.35"/>'
    g += f'<rect x="{-w/2}" y="-66" width="{w}" height="116" rx="26" fill="#FFD43B" stroke="{OUT}" stroke-width="10"/>'
    g += f'<text x="0" y="14" font-family="{SUBFONT}" font-weight="800" font-size="74" text-anchor="middle" fill="{OUT}">{esc(text)}</text>'
    g += '</g>'
    if sub:
        g += (f'<text x="540" y="{y+125}" font-family="{SUBFONT}" font-weight="800" font-size="50" text-anchor="middle" '
              f'fill="#fff" stroke="{OUT}" stroke-width="11" paint-order="stroke">{esc(sub)}</text>')
    return g


def steam_cloud(cx, cy, k, seed=1):
    """Белые клубы пара, k: 0..1 (1 = весь экран)."""
    if k <= 0:
        return ""
    rng = np.random.default_rng(seed)
    g = ""
    for i in range(26):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0, 1) * 900 * k
        r = (60 + rng.uniform(0, 120)) * (0.4 + 2.6 * k)
        g += f'<circle cx="{cx + math.cos(a)*d:.0f}" cy="{cy + math.sin(a)*d*1.4:.0f}" r="{r:.0f}" fill="#fff" stroke="#DDE6EE" stroke-width="8"/>'
    return g


# ------------------------------------------------------------------ кадр
MOUTH = None


def talking(who, fi):
    m = MOUTH[who]
    v = m[fi] if fi < len(m) else 0
    return v > 0.2 and (fi // 3) % 2 == 0 or v > 0.62


def ex_talk(ex, who, fi, open_m="open"):
    return dict(ex, mouth=open_m) if talking(who, fi) else ex


def blink(ex, t, period=3.1, ph=0.0):
    if ex.get("eyes") in ("open", "half", "wide") and ((t + ph) % period) < 0.1:
        return dict(ex, eyes="closed")
    return ex


def bob(who, fi, t, amp=12):
    return -abs(math.sin(t * 11)) * amp if talking(who, fi) else 0


def draw_hero(who, x, base, ex, dy=0, s=SC, steam=0, rot=0, rot_c=None):
    if who == "kipish":
        g = kipish(x, base, ex, dy, steam=steam, s=s)
    elif who == "tosha":
        g = tosha(x, base, ex, dy, s=s, toast_up=-150)
    else:
        g = puzya(x, base, ex, dy, s=s)
    if rot:
        cx, cy = rot_c
        g = f'<g transform="rotate({rot:.1f} {cx:.1f} {cy:.1f})">{g}</g>'
    return g


def kitchen_scene(t, fi):
    """Кухня + герои + хлеб. Возвращает (svg-мир, позиции героев)."""
    w = kitchen()
    pos, order = shuffle_state(t)
    faces = {}
    look_c = 0
    sp = None
    if t < T_PLAN:
        sp = "kipish"
    elif t < T_SHUF:
        sp = "tosha"
    # выражения по фазам
    for who in START:
        x = pos[who][0]
        if t < T_SHUF:
            if who == "kipish":
                ex = ex_talk(dict(eyes="open", brows="angry", mouth="frown", vein=True, look=(1, 0.3)), who, fi)
            elif who == "tosha":
                ex = ex_talk(blink(dict(eyes="half", brows="smug", mouth="smirk", look=(-1, 0)), t), who, fi)
            else:
                ex = blink(dict(eyes="open", brows="worried", mouth="wavy", look=(-1, 0)), t, 2.7, 1)
        elif t < T_ASK:
            ex = {"kipish": dict(eyes="open", brows="angry", mouth="frown", look=(0, 0)),
                  "tosha": dict(eyes="half", brows="smug", mouth="smile", look=(0, 0)),
                  "puzya": dict(eyes="wide", brows="worried", mouth="o", look=(0, 0))}[who]
        elif t < T_REV:
            lk = (math.sin(t * 5 + SLOT_OF[who]), 0)
            ex = {"kipish": dict(eyes="open", brows="angry", mouth="frown", look=lk, sweat=True),
                  "tosha": dict(eyes="half", brows="smug", mouth="smirk", look=lk),
                  "puzya": dict(eyes="open", brows="worried", mouth="wavy", look=lk, sweat=True)}[who]
        else:
            ex = dict(eyes="wide", brows="arch", mouth="o", look=(0, 0))
            if who == "tosha" and t > REV_T[2]:
                ex = ex_talk(dict(eyes="wide", brows="worried", mouth="frown"), who, fi)
        faces[who] = ex

    # подъёмы при вскрытии
    lift, rot = {}, {}
    for i, tr in enumerate(REV_T):
        who = FINAL[REVEAL[i]]
        k_up = ease(seg(t, tr, tr + 0.14))
        l = -230 * k_up
        lift[who] = l
        if who == "tosha" and t >= tr:
            rot[who] = 180 * ease(seg(t, tr + 0.1, tr + 0.35)) + (math.sin(t * 45) * 10 if t > tr + 0.35 else 0)
    bread_hidden = T_JUMP[1] <= t
    items = []
    for who in START:
        x, l, z = pos[who]
        dy = l + lift.get(who, 0)
        if t < T_SHUF and who == sp:
            dy += bob(who, fi, t, 14)
        if t >= T_ASK and t < T_REV:
            dy += -abs(math.sin(t * 9 + SLOT_OF[who])) * 6
        stm = 3 if who == "kipish" and t < T_SHUF else 0
        r = rot.get(who, 0)
        g = draw_hero(who, x, CY, faces[who], dy, steam=stm, rot=r, rot_c=(x, CY + dy - 110 * SC))
        items.append((z, g))
    items.sort(key=lambda a: a[0])
    w += "".join(g for _, g in items)

    # хлеб: стоит на столе перед Кипишем -> прыгает в Тошу
    bx0, by0 = 340, CY + 95
    if t < T_JUMP[0]:
        wob = math.sin(t * 6) * 4
        w += bread_slice(bx0, by0, 0.85, wob)
        if t < T_SHUF:
            w += sparkle(bx0 + 55, by0 - 150, 18 + 4 * math.sin(t * 9)) + sparkle(bx0 - 50, by0 - 110, 12)
    elif not bread_hidden:
        k = seg(t, *T_JUMP)
        tx, ty = SLOTX[1], CY - 190 * SC
        x = bx0 + (tx - bx0) * k
        y = by0 + (ty - by0) * k - 260 * math.sin(math.pi * k)
        w += bread_slice(x, y, 0.85 - 0.25 * k, 360 * k)
    # тайный вылет тоста из Тоши (для внимательных)
    if T_SECRET <= t < T_SECRET + 0.45:
        k = seg(t, T_SECRET, T_SECRET + 0.45)
        tx = pos["tosha"][0]
        w += bread_slice(tx + 600 * k, CY - 200 * SC + pos["tosha"][1] - 900 * k, 0.6, 720 * k)
    # крошки из перевёрнутого Тоши
    if t > REV_T[2] + 0.3 and t < T_PAL:
        x = SLOTX[SLOT_OF["tosha"]]
        rng = np.random.default_rng(4)
        for i in range(10):
            ph = ((t - REV_T[2] - 0.3) * 1.6 + i / 10) % 1.0
            w += f'<circle cx="{x + rng.uniform(-60, 60):.0f}" cy="{CY - 120 + 260 * ph:.0f}" r="{rng.uniform(5, 9):.0f}" fill="#D9944E" stroke="{OUT}" stroke-width="3"/>'
    # звуковые слова
    if T_JUMP[1] <= t < T_JUMP[1] + 0.5:
        w += sfx(SLOTX[1] + 40, CY - 420, "ЧПОК!", "#FFD43B", 84, -8)
    if T_SW0 <= t < T_ASK - 0.1:
        k = int((t - T_SW0) / 0.5) % 2
        w += sfx(540, 820, "ВЖУХ!" if k == 0 else "ВЖИХ!", "#BFE0F3", 96, -6 if k == 0 else 6)
    # вскрытие: крестики
    for i, tr in enumerate(REV_T):
        x = SLOTX[REVEAL[i]]
        if i < 2:
            w += big_x(x, CY - 330, seg(t, tr + 0.15, tr + 0.35))
        elif t > tr + 0.3:
            w += big_x(x, CY - 120, seg(t, tr + 0.3, tr + 0.5))
            w += sfx(x, CY - 520, "ПУСТО?!", "#FFFFFF", 80, 6)
    return w


def cam_kitchen(t, w):
    if t < T_PLAN:      # Кипиш крупно, с наездом с первого кадра
        z = 2.35 - 0.35 * ease(t / 0.5) + 0.04 * t
        return camera(w, 300, 1290, z, ay=1180)
    if t < T_SHUF:      # Тоша крупно
        k = ease(seg(t, T_PLAN, T_PLAN + 0.25))
        fx = 300 + (520 - 300) * k
        return camera(w, fx, 1290, 2.0 + 0.05 * (t - T_PLAN), ay=1180)
    if t < T_ASK:       # общий план
        z = 1.25 - 0.13 * ease(seg(t, T_SHUF, T_SHUF + 0.35))
        return camera(w, 540, 1330, z, ay=1200)
    if t < T_REV:       # медленный наезд под отсчёт
        z = 1.12 + 0.05 * ease(seg(t, T_ASK, T_REV))
        return camera(w, 540, 1330, z, ay=1220)
    # вскрытие: толчки камеры к каждому
    i = max(j for j, tr in enumerate(REV_T) if t >= tr) if t >= REV_T[0] else 0
    fx = SLOTX[REVEAL[i]]
    k = ease(seg(t, REV_T[i], REV_T[i] + 0.12))
    z = 1.27 + 0.25 * k
    prev = 540 if i == 0 else SLOTX[REVEAL[i - 1]]
    return camera(w, prev + (fx - prev) * k, 1250, z, ay=1180)


def palych_scene(t, fi):
    w = floor_room()
    opened = t >= T_DOOR
    ex = dict(eyes="half", brows="arch", mouth="smirk", look=(-0.4, 0.2))
    ex = ex_talk(blink(ex, t, 3.4), "palych", fi, "o")
    w += palych(215, 265, ex, open_door=opened)
    if opened:
        k = back_out(seg(t, T_DOOR, T_DOOR + 0.35))
        # лучи и буханка на верхней полке
        sy = 265 + 945
        for a in range(-80, 81, 20):
            ax, ay = math.sin(math.radians(a)), -math.cos(math.radians(a))
            r1, r2 = 150 * k, 230 * k
            w += f'<line x1="{540+ax*r1:.0f}" y1="{sy-90+ay*r1:.0f}" x2="{540+ax*r2:.0f}" y2="{sy-90+ay*r2:.0f}" stroke="#F5C842" stroke-width="12" stroke-linecap="round"/>'
        w += loaf(500, sy - 8, 0.9 * k)
        w += bread_slice(690, sy - 8, 0.8 * k, 8)
        if t > T_DOOR + 0.2:
            w += sparkle(330, sy - 200, 26 + 6 * math.sin(t * 9)) + sparkle(760, sy - 230, 20 + 5 * math.sin(t * 7))
            w += sfx(560, 1650, "ПАЛЫЧ?!", "#FFD43B", int(120 * back_out(seg(t, T_DOOR + 0.25, T_DOOR + 0.5))), -8)
    # камера: лицо крупно -> отъезд на открытую дверь
    if not opened:
        z = 1.55 + 0.05 * (t - T_PAL)
        return camera(w, 470, 600, z, ay=1000)
    k = ease(seg(t, T_DOOR, T_DOOR + 0.3))
    z = 1.55 - 0.45 * k + 0.02 * (t - T_DOOR)
    fy = 600 + (1000 - 600) * k
    return camera(w, 540, fy, z, ay=1000)


def boil_scene(t, fi):
    w = kitchen()
    p = seg(t, T_BOIL, DUR)
    x = SLOTX[SLOT_OF["kipish"]]
    ex = ex_talk(dict(eyes="wide", brows="angry", mouth="frown", vein=True), "kipish", fi)
    sh = math.sin(t * 70) * (4 + 14 * p)
    dy = bob("kipish", fi, t, 18) - abs(math.sin(t * 30)) * 10 * p
    others = [who for who in START if who != "kipish"]
    for who in others:
        ox = SLOTX[SLOT_OF[who]]
        ex2 = dict(eyes="wide", brows="worried", mouth="o", look=(1 if ox < x else -1, 0), sweat=True)
        w += draw_hero(who, ox, CY, ex2)
    w += f'<g transform="translate({sh:.1f},0)">' + kipish(x, CY, ex, dy, steam=3 + int(p * 4), s=SC) + '</g>'
    # пар из-под крышки и носика
    for i in range(int(3 + p * 10)):
        ph = (t * 1.4 + i / 7) % 1.0
        w += (f'<circle cx="{x - 150 + math.sin(i * 2.1) * 60 - 80 * ph:.0f}" cy="{CY - 200 - 260 * ph:.0f}" '
              f'r="{20 + 60 * ph * (0.5 + p):.0f}" fill="#fff" stroke="#DDE6EE" stroke-width="6" opacity="{0.95 - 0.5 * ph:.2f}"/>')
    z = 2.0 + 0.35 * ease(p)
    out = camera(w, x, 1250, z, ay=1150)
    # пар заливает экран -> белый -> (петля) снова начало
    wk = ease(seg(t, DUR - 0.75, DUR - 0.08))
    if wk > 0:
        out += steam_cloud(540, 900, wk, 3)
        out += f'<rect width="{W}" height="{H}" fill="#fff" opacity="{ease(seg(t, DUR - 0.3, DUR - 0.05)):.2f}"/>'
    return out


def overlay(t):
    o = ""
    # хук сверху
    if t < T_ASK:
        o += banner(t, "СЛЕДИ ЗА ХЛЕБОМ!", "спорим, не угадаешь?" if t > 0.6 else None)
    elif t < T_PAL:
        o += banner(t - T_ASK, "ГДЕ ХЛЕБ?", "пиши номер в комменты" if t < T_REV else None)
    # субтитры: 1–2 слова, крупно
    for f, a, b, who, t0, words in LINES:
        end = t0 + (b - a) + 0.25
        if not (t0 <= t <= end):
            continue
        cur = None
        for i, (txt, wt, hi) in enumerate(words):
            st = t0 + (wt - a)
            if t >= st - 0.04:
                cur = (txt, st, hi)
        if cur:
            txt, st, hi = cur
            y = 560 if who != "palych" else 330
            o += caption(txt, y, t - st, hi, 112 if hi else 100, shake=8 if (who == "kipish" and hi) else 0)
    # вопрос + номера + отсчёт
    if T_ASK <= t < T_REV:
        k = seg(t, T_ASK, T_ASK + 0.2)
        o += caption("1, 2 ИЛИ 3?", 500, t - T_ASK, 1, 118)
        for i in range(3):
            # номера в экранных координатах (камера на общем плане ~ zoom 1.12-1.27)
            z = 1.12 + 0.05 * ease(seg(t, T_ASK, T_REV))
            sx = 540 + (SLOTX[i] - 540) * z
            sy = 1220 + (CY - 470 - 1330) * z
            o += num_badge(sx, sy, i + 1, seg(t, T_ASK + 0.1 * i, T_ASK + 0.1 * i + 0.25))
        cd = int((t - T_ASK - 0.45) / 0.7)
        if 0 <= cd < 3:
            kk = ((t - T_ASK - 0.45) % 0.7) / 0.7
            s = 1.6 - 0.6 * back_out(min(1, kk * 3))
            o += (f'<g transform="translate(540,700) scale({s:.2f})"><text y="0" font-family="{SUBFONT}" font-weight="800" '
                  f'font-size="150" text-anchor="middle" fill="#E53935" stroke="{OUT}" stroke-width="16" paint-order="stroke">{3 - cd}</text></g>')
    # первый кадр петли: белая вспышка гаснет
    if t < 0.15:
        o += f'<rect width="{W}" height="{H}" fill="#fff" opacity="{1 - t / 0.15:.2f}"/>'
    return o


def build_frame(fi):
    t = fi / FPS
    if t < T_PAL:
        world = cam_kitchen(t, kitchen_scene(t, fi))
    elif t < T_BOIL:
        world = palych_scene(t, fi)
    else:
        world = boil_scene(t, fi)
    return frame(world, overlay(t))


# ------------------------------------------------------------------ сборка
def main():
    global MOUTH
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP + "/png")
    print("Свожу звук...", flush=True)
    mix, MOUTH = build_audio()
    wav = os.path.join(TMP, "audio.wav")
    with wave.open(wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

    only = [int(a) for a in sys.argv[1:]]
    n = int(DUR * FPS)
    frames = only or list(range(n))
    print(f"Готовлю {len(frames)} кадров...", flush=True)
    uniq, order = {}, []
    for fi in frames:
        svg = build_frame(fi)
        h = hashlib.md5(svg.encode()).hexdigest()
        if h not in uniq:
            uniq[h] = len(uniq)
            with open(f"{TMP}/png/u{uniq[h]:05d}.svg", "w") as f:
                f.write(svg)
        order.append(uniq[h])
    print(f"Рисую {len(uniq)} уникальных кадров...", flush=True)
    jobs = os.cpu_count() or 2
    subprocess.run(f"ls {TMP}/png/*.svg | xargs -P {jobs} -I{{}} sh -c 'rsvg-convert -w {W} -h {H} \"$0\" -o \"${{0%.svg}}.png\"' {{}}",
                   shell=True, check=True)
    if only:
        for fi, u in zip(frames, order):
            shutil.copy(f"{TMP}/png/u{u:05d}.png", f"{TMP}/frame_{fi:05d}.png")
        print("Кадры:", TMP, flush=True)
        return
    with open(f"{TMP}/list.txt", "w") as lst:
        for u in order:
            lst.write(f"file 'png/u{u:05d}.png'\nduration {1 / FPS:.6f}\n")
        lst.write(f"file 'png/u{order[-1]:05d}.png'\n")
    os.makedirs(os.path.dirname(OUT_MP4), exist_ok=True)
    print("Собираю MP4...", flush=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-i", wav,
                    "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                    "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT_MP4], check=True)
    print("Готово:", OUT_MP4, flush=True)


if __name__ == "__main__":
    main()
