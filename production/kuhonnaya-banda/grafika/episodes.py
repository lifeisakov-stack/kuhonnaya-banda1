import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from anim import *

KX, TX, PX = 150, 482, 805
FR = (215, 265)


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def cam(w, fx, z, st, dz=0.05):
    return camera(w, fx, CY, z * (1 + dz * ease(st["p"])), ay=1470)


def bob(st, amp=12):
    return -abs(math.sin(st["t"] * 11)) * amp if st["talk"] or st["speaking"] else 0


def blink(st, base, period=3.1, ph=0.0):
    """моргание: на 3 кадра глаза закрываются"""
    if base.get("eyes") in ("open", "half", "wide") and ((st["t"] + ph) % period) < 0.1:
        return dict(base, eyes="closed")
    return base


def talkm(st, ex, open_m="open"):
    """рот говорящего"""
    return dict(ex, mouth=open_m) if st["talk"] else ex


def rec_ui():
    s = ""
    for (x, y, dx, dy) in ((70, 470, 1, 1), (1010, 470, -1, 1), (70, 1840, 1, -1), (1010, 1840, -1, -1)):
        s += f'<path d="M{x},{y+dy*80} L{x},{y} L{x+dx*80},{y}" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"/>'
    s += f'<circle cx="120" cy="540" r="18" fill="#E04A3A"/><text x="150" y="556" font-family="{SUBFONT}" font-weight="800" font-size="44" fill="#fff" stroke="{OUT}" stroke-width="6" paint-order="stroke">REC</text>'
    return s


def fixed_overlay(content):
    # «экранный» слой поверх камеры: вставляется в мир с обратной камерой не нужен — возвращаем маркер
    return content


# ================================================================ СЕРИЯ «ДИЕТА»
def dieta():
    def pal_lock(st):
        ex = blink(st, dict(eyes="half", brows="arch", mouth="smirk"))
        return camera(floor_room() + palych(*FR, talkm(st, ex), lock=True), 540, 900, 1.0 + 0.05 * ease(st["p"]), ay=900) if True else ""

    def k_angry(st):
        w = kitchen() + kipish(KX, CY, talkm(st, dict(eyes="open", brows="angry", mouth="line", vein=True)), bob(st, 16), steam=3) \
            + tosha(TX, CY, blink(st, dict(eyes="half", brows="flat", mouth="line", look=(-1, 0)))) \
            + puzya(PX, CY, blink(st, dict(eyes="open", brows="worried", mouth="frown", look=(-1, 0)), ph=1))
        return cam(w, 230, 2.0, st)

    def t_hungry(st):
        w = kitchen() + kipish(KX, CY, blink(st, dict(eyes="open", brows="angry", mouth="frown", look=(1, 0)))) \
            + tosha(TX, CY, talkm(st, dict(eyes="open", brows="worried", mouth="frown")), bob(st)) \
            + puzya(PX, CY, blink(st, dict(eyes="open", brows="worried", mouth="frown", look=(-1, 0)), ph=1))
        return cam(w, 482, 2.0, st)

    def p_code(st):
        w = kitchen() + kipish(KX, CY, dict(eyes="open", brows="arch", mouth="o", look=(1, 0))) \
            + tosha(TX, CY, dict(eyes="open", brows="arch", mouth="o", look=(1, 0))) \
            + puzya(PX, CY, talkm(st, blink(st, dict(eyes="open", brows="arch", mouth="whisper", look=(-1, 0))), "o"), bob(st, 8))
        if st["p"] > 0.45:
            w += sfx(690, 1150, "1-2-3-4", "#4CAF50", 64, -10)
        return cam(w, 760, 2.0, st)

    def click_shot(st):
        ex = dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0), sweat=True)
        w = floor_room() + palych(*FR, ex, open_door=True, cream=True, cake=True)
        w += sfx(860, 900, "ЩЁЛК!", "#FFC53D", 90, -10)
        return camera(w, 560, 1000, 1.3 + 0.06 * ease(st["p"] * 3), ay=1000)

    def pal_cake(st):
        ex = blink(st, dict(eyes="open", brows="worried", mouth="line", look=(-1, 0), sweat=True))
        w = floor_room() + palych(*FR, talkm(st, ex), open_door=True, cream=True, cake=True)
        return camera(w, 560, 1000, 1.36 + 0.04 * ease(st["p"]), ay=1000)

    def end(st):
        w = kitchen() + kipish(KX, CY, dict(eyes="half", brows="angry", mouth="frown", look=(1, 0))) \
            + tosha(TX, CY, dict(eyes="half", brows="flat", mouth="line", look=(1, 0))) \
            + puzya(PX, CY, dict(eyes="happy", mouth="smile"), -abs(math.sin(st["t"] * 6)) * 10)
        return cam(w, 540, 1.0, st, 0.03)

    shots = [
        Shot(pal_lock, "d_pal1", "palych", "С понедельника я на диете!", sub_pos="bottom", sfx=[(0.05, click(0.4))]),
        Shot(k_angry, "d_k1", "kipish", "Палыч, там мой йогурт!"),
        Shot(t_hungry, "d_t1", "tosha", "А мне хлеб нужен! Я без хлеба безработный!"),
        Shot(p_code, "d_p1", "puzya", "Я знаю код… 1-2-3-4."),
        Shot(click_shot, dur=1.1, sfx=[(0.05, click(0.8)), (0.25, whoosh())]),
        Shot(pal_cake, "d_pal2", "palych", "Это… проверка вашей силы воли.", sub_pos="bottom", tail=0.7),
    ]
    build_episode("kuhonnaya_banda_dieta", shots, "А вы держали бы диету, как Палыч?", {4: COL["kipish"], 6: COL["palych"]}, end)


# ================================================================ СЕРИЯ «КТО ГРОМЧЕ»
def gromche():
    NIGHT["kuhonnaya_banda_gromche"] = True
    K = lambda st, ex, dy=0, steam=0: kipish(KX, CY, ex, dy, steam)

    def sleep_all(st):
        w = kitchen(True) + K(st, dict(eyes="closed", mouth="whistle"), 0, 3) + tosha(TX, CY, dict(eyes="closed", mouth="line")) \
            + puzya(PX, CY, dict(eyes="closed", mouth="smile")) + zzz(860, 1150 - 10 * math.sin(st["t"] * 3), 0.9)
        if st["p"] > 0.2:
            w += sfx(150, 1060, "фью-ю-ю", "#BFE0F3", 62, -12)
        return cam(w, 540, 1.0, st, 0.08)

    def t_quiet(st):
        w = kitchen(True) + K(st, dict(eyes="closed", mouth="whistle"), 0, 3) \
            + tosha(TX, CY, talkm(st, dict(eyes="oneopen", brows="angry", mouth="frown", look=(-1, 0))), bob(st, 8)) \
            + puzya(PX, CY, dict(eyes="closed", mouth="smile")) + zzz(860, 1150, 0.9)
        return cam(w, 330, 1.45, st)

    def k_notme(st):
        w = kitchen(True) + K(st, talkm(st, dict(eyes="open", brows="worried", mouth="line", sweat=True, look=(1, 0))), bob(st)) \
            + tosha(TX, CY, blink(st, dict(eyes="half", brows="angry", mouth="line", look=(-1, 0)))) + puzya(PX, CY, dict(eyes="closed", mouth="smile"))
        return cam(w, 230, 2.0, st)

    def p_sponge(st):
        w = kitchen(True) + K(st, dict(eyes="open", brows="worried", mouth="line", look=(1, 0))) \
            + tosha(TX, CY, dict(eyes="half", brows="angry", mouth="line", look=(1, 0))) \
            + puzya(PX, CY, talkm(st, blink(st, dict(eyes="open", brows="worried", mouth="frown", look=(-1, 0)))), bob(st, 10))
        return cam(w, 760, 2.0, st)

    def wide_talk(who, base_k, base_t, base_p, loud=0):
        def b(st):
            jit = lambda s: -abs(math.sin(st["t"] * 13 + s)) * loud
            w = kitchen(True)
            w += K(st, talkm(st, base_k) if who == "k" else base_k, bob(st, 16) if who == "k" else jit(0), 3 if loud else 0)
            w += tosha(TX, CY, talkm(st, base_t) if who == "t" else base_t, bob(st, 16) if who == "t" else jit(1))
            w += puzya(PX, CY, talkm(st, base_p) if who == "p" else base_p, bob(st, 16) if who == "p" else jit(2))
            if loud:
                w += sfx(170, 1020, "ФЬЮ-Ю!", "#BFE0F3", 70, -12)
            if loud > 12:
                w += sfx(480, 1010, "ЩЁЛК!", "#FFE08A", 70, 8)
            if loud > 20:
                w += sfx(820, 1120, "ПИ-И-И!", "#C5E8A8", 62, -6)
            return cam(w, 540, 1.08, st, 0.04)
        return b

    A = dict(eyes="open", brows="angry", mouth="line")

    def chaos(st):
        j = lambda s: -abs(math.sin(st["t"] * 16 + s)) * 35
        w = kitchen(True) + K(st, dict(eyes="wide", brows="angry", mouth="whistle"), j(0), 3) \
            + tosha(TX, CY, dict(eyes="open", brows="angry", mouth="open", look=(-1, 0)), j(1)) \
            + puzya(PX, CY, dict(eyes="open", brows="worried", mouth="open", look=(-1, 0)), j(2))
        w += sfx(170, 1020, "ФЬЮ-Ю!", "#BFE0F3", 74, -12) + sfx(480, 1010, "ЩЁЛК!", "#FFE08A", 74, 8) + sfx(820, 1120, "ПИ-И-И!", "#C5E8A8", 64, -6)
        return cam(w, 540, 1.0, st, 0.1)

    def pal_shout(st):
        ex = talkm(st, dict(eyes="open", brows="angry", mouth="line"))
        sh = (math.sin(st["t"] * 60) * 6) if st["talk"] else 0
        return camera(floor_room(True) + f'<g transform="translate({sh},0)">' + palych(*FR, ex) + '</g>', 540, 700, 1.15 + 0.1 * ease(st["p"] * 2), ay=700)

    def silence(st):
        w = kitchen(True) + K(st, dict(eyes="wide", brows="worried", mouth="line", look=(1, -0.3))) \
            + tosha(TX, CY, dict(eyes="wide", brows="worried", mouth="line", look=(1, -0.3))) \
            + puzya(PX, CY, dict(eyes="wide", brows="worried", mouth="wavy", look=(1, -0.3)))
        return cam(w, 540, 1.0, st, 0.02)

    def snoring(st):
        breathe = math.sin(st["t"] * 2.6)
        w = floor_room(True) + palych(*FR, dict(eyes="closed", brows="arch", mouth="snore" if breathe > -0.2 else "line"))
        w += sfx(760, 230 - 10 * breathe, "ХР-Р-Р!", "#BFE0F3", int(90 + 12 * breathe), -10)
        return camera(w, 540, 900, 1.0, ay=900)

    def end(st):
        w = kitchen(True) + K(st, dict(eyes="half", brows="angry", mouth="frown", look=(1, 0))) \
            + tosha(TX, CY, dict(eyes="half", brows="angry", mouth="frown", look=(1, 0))) \
            + puzya(PX, CY, dict(eyes="half", brows="worried", mouth="wavy", look=(1, 0))) + zzz(980, 1050 - 10 * math.sin(st["t"] * 3), 0.8)
        return cam(w, 540, 1.0, st, 0.03)

    shots = [
        Shot(sleep_all, dur=2.0, sfx=[(0.3, whistle(1.6))]),
        Shot(t_quiet, "g_t1", "tosha", "Кипиш, потише!", sfx=[(0.0, whistle(0.8) * 0.5)]),
        Shot(k_notme, "g_k1", "kipish", "Это не я, это Пузя булькает!"),
        Shot(p_sponge, "g_p1", "puzya", "Я губка, я не умею булькать!"),
        Shot(wide_talk("k", A, dict(eyes="half", brows="angry", mouth="line", look=(-1, 0)), dict(eyes="open", brows="worried", mouth="line", look=(-1, 0)), 6),
             "g_k2", "kipish", "Я вообще тише всех!", sfx=[(0.1, whistle(1.0) * 0.6)], tail=0.15),
        Shot(wide_talk("t", dict(eyes="open", brows="angry", mouth="line", look=(1, 0)), A, dict(eyes="open", brows="worried", mouth="line", look=(-1, 0)), 14),
             "g_t2", "tosha", "Нет, я тише!", sfx=[(0.1, whistle(0.9) * 0.6), (0.2, click()), (0.5, click())], tail=0.15),
        Shot(wide_talk("p", dict(eyes="open", brows="angry", mouth="line", look=(1, 0)), dict(eyes="open", brows="angry", mouth="line", look=(1, 0)), dict(eyes="open", brows="worried", mouth="line"), 22),
             "g_p2", "puzya", "Ш-ш-ш! Тише!", sfx=[(0.0, whistle(1.2) * 0.6), (0.1, click()), (0.4, click()), (0.3, tone_sweep(2000, 2600, 0.6, 0.12))], tail=0.1),
        Shot(chaos, dur=1.3, sfx=[(0.0, whistle(1.3) * 0.8), (0.1, click()), (0.35, click()), (0.6, click()), (0.85, click()), (0.0, tone_sweep(2100, 2800, 1.2, 0.15))]),
        Shot(pal_shout, "g_pal1", "palych", "ТИ-ХО!", sub_pos="bottom", lead=0.05, tail=0.3),
        Shot(silence, dur=1.0),
        Shot(snoring, dur=2.6, sfx=[(0.1, snore(2.4))], sub_pos="bottom", sub_text=("Хр-р-р…", "Хр", "palych")),
    ]
    build_episode("kuhonnaya_banda_gromche", shots, "Кто у вас дома храпит громче всех?", {3: COL["tosha"], 4: COL["palych"]}, end)


# ================================================================ СЕРИЯ «СЕЛФИ»
def selfi():
    def overlay_world(w):
        return w

    def t_pose(st):
        w = kitchen() + kipish(KX, CY, blink(st, dict(eyes="half", brows="angry", mouth="line", look=(1, 0)))) \
            + puzya(PX, CY, blink(st, dict(eyes="open", brows="arch", mouth="smile", look=(-1, 0)), ph=1)) \
            + tosha(TX, CY, talkm(st, dict(eyes="wink", brows="smug", mouth="smile")), -15 + bob(st, 10), shine=(int(st["t"] * 4) % 2 == 0))
        return cam(w, 482, 1.9, st) + rec_ui()

    def k_push(st):
        q = ease(st["t"] / 0.35)
        kx = -150 + (345 + 150) * q
        rot = 14 * q
        tx = 482 + (640 - 482) * q
        w = kitchen() + f'<g transform="rotate({rot} {tx} {CY})">' + tosha(tx, CY, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0))) + '</g>'
        w += puzya(PX + 100 * q, CY, dict(eyes="open", brows="worried", mouth="frown", look=(-1, 0)))
        w += kipish(kx, CY, talkm(st, dict(eyes="open", brows="smug", mouth="smile")), -20 + bob(st, 10))
        if q < 1:
            w += "".join(f'<line x1="{kx-160}" y1="{1250+i*45}" x2="{kx-240}" y2="{1240+i*45}" stroke="{OUT}" stroke-width="8" stroke-linecap="round"/>' for i in range(3))
        return cam(w, 470, 1.6, st) + rec_ui()

    def p_peek(st):
        up = 150 - 60 * ease(st["t"] / 0.4)
        w = kitchen() + f'<g transform="rotate(14 640 {CY})">' + tosha(640, CY, dict(eyes="half", brows="angry", mouth="frown", look=(1, 0))) + '</g>'
        w += kipish(345, CY, dict(eyes="half", brows="smug", mouth="smile", look=(1, 0)), -20)
        w += f'<g transform="translate(0,{up})">' + puzya(560, CY, talkm(st, dict(eyes="open", brows="arch", mouth="smile", look=(0, -1)), "o"), bob(st, 10)) + '</g>'
        return cam(w, 520, 1.6, st, 0.02) + rec_ui()

    def fall(st):
        q = ease(st["t"] / 0.9)
        j = lambda s: -abs(math.sin(st["t"] * 14 + s)) * 30
        WOW = dict(eyes="wide", brows="arch", mouth="o", look=(0, 1))
        w = kitchen() + kipish(KX, CY, talkm(st, WOW) if False else WOW, j(0)) + tosha(TX, CY, WOW, j(1)) \
            + puzya(PX, CY, talkm(st, dict(eyes="wide", brows="worried", mouth="line", look=(0, 1))), j(2) + bob(st, 10))
        px, py, rot = 480, 1380 + 320 * q, 35 * q * 3
        w += phone(px, py, 200, 380, rot, stand=False)
        if st["t"] > 0.85:
            w += sfx(800, 1690, "БАЦ!", "#FFC53D", 100, 10)
        return cam(w, 540, 1.0, st, 0.03)

    def pal_views(st):
        ex = blink(st, dict(eyes="open", brows="arch", mouth="smile", look=(1, 1)))
        p = floor_room() + palych(*FR, talkm(st, ex))
        p += phone(900, 1760, 260, 440, -6, screen="#ECEFF1")
        g = '<g transform="translate(906,1812) rotate(-6) scale(0.95)">'
        g += f'<rect x="-115" y="-510" width="230" height="220" rx="14" fill="#FFF1D8" stroke="{OUT}" stroke-width="5"/>'
        g += f'<path d="M-75,-340 l35,-60 l35,60 Z M5,-340 l30,-85 l30,85 Z" fill="#E7473B" stroke="{OUT}" stroke-width="5"/>'
        g += f'<circle cx="0" cy="-400" r="34" fill="#fff" opacity="0.85" stroke="{OUT}" stroke-width="5"/><polygon points="-10,-418 18,-400 -10,-382" fill="{OUT}"/>'
        views = int(100000 * ease(min(1, st["t"] / 2.2)))
        g += f'<text x="0" y="-235" font-family="{SUBFONT}" font-weight="800" font-size="40" text-anchor="middle" fill="{OUT}">{views:,}</text>'.replace(",", " ")
        g += f'<text x="0" y="-195" font-family="{SUBFONT}" font-weight="700" font-size="24" text-anchor="middle" fill="#6B7780">просмотров</text>'
        g += heart(-60, -125, 0.5 + 0.06 * math.sin(st["t"] * 8)) + f'<text x="-20" y="-110" font-family="{SUBFONT}" font-weight="800" font-size="32" fill="{OUT}">25K</text></g>'
        return p + g

    def end(st):
        w = kitchen() + kipish(KX, CY, dict(eyes="happy", mouth="smile"), -abs(math.sin(st["t"] * 6)) * 10) \
            + tosha(TX, CY, dict(eyes="wink", brows="smug", mouth="smile"), -abs(math.sin(st["t"] * 6 + 1)) * 10, shine=True) \
            + puzya(PX, CY, dict(eyes="happy", mouth="smile"), -abs(math.sin(st["t"] * 6 + 2)) * 10)
        return cam(w, 540, 1.0, st, 0.03)

    shots = [
        Shot(t_pose, "s_t1", "tosha", "Я самый блестящий, я первый!", sfx=[(0.05, pop(1200))]),
        Shot(k_push, "s_k1", "kipish", "Подвинься, у меня красный — это стиль!", lead=0.35, sfx=[(0.0, whoosh()), (0.3, bang() * 0.3)]),
        Shot(p_peek, "s_p0", "puzya", "А меня видно?", lead=0.3, sfx=[(0.05, pop(800))]),
        Shot(fall, "s_p1", "puzya", "Ой-ой-ой! Телефон!", lead=0.25, sfx=[(0.0, whoosh(0.8)), (0.85, bang())], tail=0.5),
        Shot(pal_views, "s_pal1", "palych", "Сто тысяч просмотров. Подпись: «Кухня сошла с ума».", sub_pos=1030, tail=0.7),
    ]
    build_episode("kuhonnaya_banda_selfi", shots, "Кто из троих вышел лучше всех?", {1: COL["kipish"], 3: COL["tosha"], 5: COL["puzya"]}, end)


# ================================================================ СЕРИЯ «ПАРОЛЬ ОТ WI-FI»
def ding():
    t = np.linspace(0, 0.9, int(SR * 0.9), False)
    return ((np.sin(2 * np.pi * 1760 * t) * 0.5 + np.sin(2 * np.pi * 2637 * t) * 0.25) * np.exp(-t * 6) * 0.35).astype(np.float32)


def buzz(dur=0.45):
    t = np.linspace(0, dur, int(SR * dur), False)
    sq = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 116 * t)) * 0.5
    env = np.minimum(1, np.minimum(t / 0.01, (dur - t) / 0.05))
    return (sq * env * 0.16).astype(np.float32)


def tick():
    return click(0.25)


def wifi_screen(x, y, w, h, st, mode, dots=0, shake=0):
    """Содержимое экрана телефона phone(x, y, w, h): mode = load | pass | wrong."""
    cx, cy = x + shake, y - 35 - h / 2
    k = (w - 26) / 250  # рисуем в координатах экрана шириной 250
    g = f'<g transform="translate({cx},{cy}) scale({k})">'
    if mode == "load":
        a = st["t"] * 360
        for i in range(8):
            ang = math.radians(a + i * 45)
            op = 0.15 + 0.85 * i / 7
            g += f'<circle cx="{math.cos(ang)*55:.1f}" cy="{math.sin(ang)*55 - 40:.1f}" r="13" fill="#4A6278" opacity="{op:.2f}"/>'
        g += f'<text x="0" y="90" font-family="{SUBFONT}" font-weight="800" font-size="38" text-anchor="middle" fill="#E04A3A">Нет сети</text>'
    else:
        # иконка Wi-Fi
        for r in (70, 46, 22):
            g += f'<path d="M{-r},{-130 + 0.0} A{r},{r} 0 0 1 {r},-130" fill="none" stroke="#4A6278" stroke-width="12" stroke-linecap="round" transform="translate(0,{r*0.55})"/>'
        g += f'<circle cx="0" cy="-88" r="9" fill="#4A6278"/>'
        g += f'<text x="0" y="-20" font-family="{SUBFONT}" font-weight="800" font-size="34" text-anchor="middle" fill="#2B2B2B">«Кухня»</text>'
        col = "#E04A3A" if mode == "wrong" else "#4A6278"
        g += f'<rect x="-105" y="15" width="210" height="70" rx="14" fill="#fff" stroke="{col}" stroke-width="6"/>'
        g += f'<text x="0" y="66" font-family="{SUBFONT}" font-weight="800" font-size="40" text-anchor="middle" fill="#2B2B2B">{"•" * dots}</text>'
        if mode == "wrong":
            for i, wd in enumerate(("Неверный", "пароль")):
                g += f'<text x="0" y="{135 + i * 40}" font-family="{SUBFONT}" font-weight="800" font-size="36" text-anchor="middle" fill="#E04A3A">{wd}</text>'
    return g + '</g>'


def wifi():
    PH = (308, CY + 45, 104, 200)  # узкий телефон на краю столешницы, в щели между Кипишем и Тошей (лица не закрывает)

    def ph(st, mode="load", dots=0, shake=0):
        x, y, w, h = PH
        return phone(x + shake, y, w, h) + wifi_screen(x, y, w, h, st, mode, dots, shake)

    def k_panic(st):
        sh = math.sin(st["t"] * 50) * 5
        w = kitchen() + tosha(TX, CY, blink(st, dict(eyes="open", brows="worried", mouth="o", look=(-1, 0)))) \
            + puzya(PX, CY, blink(st, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), ph=1)) \
            + f'<g transform="translate({sh},0)">' + kipish(KX, CY, talkm(st, dict(eyes="wide", brows="worried", mouth="open")), bob(st, 18), steam=3) + '</g>' \
            + ph(st)
        return cam(w, 250, 1.9, st, 0.08)

    def t_smug(st):
        w = kitchen() + kipish(KX, CY, blink(st, dict(eyes="open", brows="worried", mouth="frown", look=(1, 0)))) \
            + puzya(PX, CY, blink(st, dict(eyes="open", brows="arch", mouth="o", look=(-1, 0)), ph=1)) \
            + tosha(TX, CY, talkm(st, dict(eyes="half", brows="smug", mouth="smirk")), -10 + bob(st, 8), shine=(int(st["t"] * 4) % 2 == 0)) \
            + ph(st)
        return cam(w, 420, 1.8, st)

    def screen(st):
        t = st["t"]
        dots = min(8, int(t / 0.11))
        wrong = t > 1.15
        shake = math.sin(t * 70) * 14 if 1.15 < t < 1.5 else 0
        x, y, w, h = 540, 1560, 560, 1000
        bg = kitchen() + '<rect width="1080" height="1920" fill="#000" opacity="0.45"/>'
        g = bg + phone(x + shake, y, w, h, stand=False) + wifi_screen(x, y, w, h, st, "wrong" if wrong else "pass", dots, shake)
        if wrong:
            g += sfx(540, 470, "БЗЗ!", "#E04A3A", 110, -6)
        return g

    def t_drop(st):
        w = kitchen() + kipish(KX, CY, blink(st, dict(eyes="open", brows="worried", mouth="line", look=(1, 0)))) \
            + puzya(PX, CY, blink(st, dict(eyes="open", brows="worried", mouth="frown", look=(-1, 0)), ph=1)) \
            + tosha(TX, CY, talkm(st, dict(eyes="wide", brows="worried", mouth="wavy", sweat=True), "o"), 8) \
            + ph(st, "wrong", 8)
        return cam(w, 440, 2.0, st, 0.1)

    def k_rage(st):
        sh = math.sin(st["t"] * 60) * 7
        w = kitchen() + tosha(TX, CY, blink(st, dict(eyes="wide", brows="worried", mouth="line", look=(-1, 0)))) \
            + puzya(PX, CY, blink(st, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), ph=1)) \
            + f'<g transform="translate({sh},0)">' + kipish(KX, CY, talkm(st, dict(eyes="open", brows="angry", mouth="line", vein=True)), bob(st, 20), steam=3) + '</g>' \
            + ph(st, "wrong", 8)
        if st["p"] > 0.45:
            w += sfx(260, 1020, "ФЬЮ-Ю!", "#BFE0F3", 74, -12)
        return cam(w, 240, 2.0, st, 0.12)

    def p_guilty(st):
        w = kitchen() + kipish(KX, CY, dict(eyes="open", brows="angry", mouth="line", look=(1, 0))) \
            + tosha(TX, CY, dict(eyes="open", brows="worried", mouth="line", look=(1, 0))) \
            + puzya(PX, CY, talkm(st, blink(st, dict(eyes="open", brows="worried", mouth="wavy", look=(-1, 0), sweat=True)), "o"), bob(st, 10))
        if st["p"] > 0.6:
            w += sfx(720, 1080, "буль", "#BFE0F3", 58, 8)
        return cam(w, 760, 2.0, st)

    def turn(st):
        q = st["t"] > 0.35
        lk = (1, 0) if q else (0, 0)
        w = kitchen() + kipish(KX, CY, dict(eyes="half", brows="angry", mouth="line", look=lk)) \
            + tosha(TX, CY, dict(eyes="half", brows="angry", mouth="line", look=lk)) \
            + puzya(PX, CY, dict(eyes="wide", brows="worried", mouth="wavy", look=(-1, 0), sweat=True), -abs(math.sin(st["t"] * 14)) * (6 if q else 0)) \
            + ph(st, "wrong", 8)
        return cam(w, 540, 1.05, st, 0.04)

    def pal1(st):
        ex = blink(st, dict(eyes="half", brows="arch", mouth="smirk"))
        return camera(floor_room() + palych(*FR, talkm(st, ex)), 540, 900, 1.0 + 0.05 * ease(st["p"]), ay=900)

    def pal2(st):
        ex = blink(st, dict(eyes="half", brows="arch", mouth="line"))
        return camera(floor_room() + palych(*FR, talkm(st, ex)), 470, 640, 1.3 + 0.12 * ease(st["p"]), ay=760)

    def stare(st):
        q = ease(st["t"] / 0.4)
        w = kitchen() + kipish(KX, CY, dict(eyes="wide", brows="worried", mouth="line", look=(1, -0.6), sweat=st["t"] > 0.6)) \
            + tosha(TX, CY, dict(eyes="half", brows="angry", mouth="line", look=(-1, 0) if q > 0.5 else (0, 0))) \
            + puzya(PX, CY, dict(eyes="half", brows="angry", mouth="line", look=(-1, 0) if q > 0.5 else (0, 0)))
        return camera(w, 380 - 120 * ease(st["p"]), CY, 1.15 + 0.6 * ease(st["p"]), ay=1470)

    def k_quiet(st):
        w = kitchen() + tosha(TX, CY, dict(eyes="half", brows="angry", mouth="line", look=(-1, 0))) \
            + puzya(PX, CY, dict(eyes="half", brows="angry", mouth="line", look=(-1, 0))) \
            + kipish(KX, CY, talkm(st, dict(eyes="open", brows="worried", mouth="wavy", look=(1, -0.7), sweat=True), "whisper"), 6)
        return cam(w, 220, 2.2, st, 0.05)

    def end(st):
        w = kitchen() + kipish(KX, CY, dict(eyes="open", brows="worried", mouth="wavy", look=(1, -0.6), sweat=True)) \
            + tosha(TX, CY, dict(eyes="half", brows="smug", mouth="smirk", look=(-1, 0)), -abs(math.sin(st["t"] * 6 + 1)) * 8) \
            + puzya(PX, CY, dict(eyes="happy", mouth="smile"), -abs(math.sin(st["t"] * 6 + 2)) * 10) \
            + ph(st, "wrong", 8)
        return cam(w, 540, 1.0, st, 0.03)

    shots = [
        Shot(k_panic, "W01", "kipish", "А-а-а! Интернет пропал!", lead=0.1, sfx=[(0.0, whistle(1.4) * 0.6)]),
        Shot(t_smug, "W02", "tosha", "Спокойно. Я знаю пароль.", sfx=[(0.05, ding())]),
        Shot(screen, dur=1.9, sfx=[(0.11 * i, click(0.2)) for i in range(8)] + [(1.15, buzz())]),
        Shot(t_drop, "W03", "tosha", "…Его поменяли.", lead=0.3, tail=0.3),
        Shot(k_rage, "W04", "kipish", "Кто посмел?! Я ЗАКИПАЮ!", lead=0.1, sfx=[(0.3, whistle(1.6) * 0.8)], tail=0.25),
        Shot(p_guilty, "W05", "puzya", "Я ничего не трогала! Я только помыла роутер…", sfx=[(1.6, pop(300))], tail=0.3),
        Shot(turn, dur=1.2, sfx=[(0.3, whoosh(0.4))]),
        Shot(pal1, "W06", "palych", "Роутер в порядке. Пароль сменил я.", sub_pos="bottom", sfx=[(0.05, click(0.4))]),
        Shot(pal2, "W07", "palych", "Новый пароль: «Кто съел мой сыр».", sub_pos="bottom", tail=0.5),
        Shot(stare, dur=1.7, sfx=[(0.1 + 0.5 * i, tick()) for i in range(4)]),
        Shot(k_quiet, "W08", "kipish", "…А это с пробелами?", lead=0.2, tail=0.7),
    ]
    build_episode("kuhonnaya_banda_wifi", shots, "А у вас дома кто главный по Wi-Fi?", {5: COL["kipish"], 7: COL["palych"]}, end)


# ================================================================ СЕРИЯ «ТАЙНЫЙ САНТА»
def bells(dur=1.2, vol=0.22):
    """бубенцы: серия звонких «динь» + шорох"""
    n = int(SR * dur)
    out = np.zeros(n, np.float32)
    rs = np.random.RandomState(9)
    for k in range(9):
        st = int(k * n / 10 + rs.randint(0, 600))
        L = min(n - st, int(SR * 0.35))
        t = np.arange(L) / SR
        f = 2600 + rs.randint(-300, 300)
        out[st:st + L] += (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 14) * vol
        out[st:st + L] += rs.randn(L).astype(np.float32) * np.exp(-t * 40) * vol * 0.5
    return out


def sad_horn():
    return np.concatenate([tone_sweep(392, 370, 0.35, 0.14), tone_sweep(370, 349, 0.35, 0.14), tone_sweep(349, 262, 0.8, 0.14)])


def snow_window(t):
    """снежинки в окне кухни (окно 440..690 x 720..945)"""
    s = ""
    for i in range(14):
        x = 450 + (i * 37) % 230 + 6 * math.sin(t * 2 + i)
        y = 725 + ((i * 53 + t * 60) % 215)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4 + i % 3}" fill="#fff" opacity="0.9"/>'
    return s


def pack_descaler(x, base):
    """пачка «АНТИНАКИПИН» лёжа на столешнице перед Кипишем"""
    w, h = 210, 96
    g = f'<rect x="{x-w/2}" y="{base-h}" width="{w}" height="{h}" rx="10" fill="#5AC8FA" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    g += f'<rect x="{x-w/2+10}" y="{base-h+12}" width="{w-20}" height="40" rx="6" fill="#fff"/>'
    g += f'<text x="{x}" y="{base-h+42}" font-family="{SUBFONT}" font-weight="800" font-size="23" text-anchor="middle" fill="#E04A3A">АНТИНАКИПИН</text>'
    g += f'<text x="{x}" y="{base-14}" font-family="{SUBFONT}" font-weight="800" font-size="22" text-anchor="middle" fill="#fff" stroke="{OUT}" stroke-width="3" paint-order="stroke">для чайников</text>'
    return g


def pack_sponge(x, base):
    """новая губка в прозрачной упаковке"""
    w, h = 190, 80
    g = f'<rect x="{x-w/2+20}" y="{base-h+18}" width="{w-40}" height="{h-26}" fill="#F4D154" stroke="{OUT}" stroke-width="5"/>'
    g += f'<rect x="{x-w/2+20}" y="{base-h+18}" width="{w-40}" height="18" fill="#4CAF50" stroke="{OUT}" stroke-width="5"/>'
    g += f'<rect x="{x-w/2}" y="{base-h}" width="{w}" height="{h}" rx="14" fill="#DFF3FF" opacity="0.45" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    g += f'<rect x="{x+20}" y="{base-h-14}" width="70" height="30" rx="5" fill="#E04A3A" stroke="{OUT}" stroke-width="4"/>'
    g += f'<text x="{x+55}" y="{base-h+9}" font-family="{SUBFONT}" font-weight="800" font-size="20" text-anchor="middle" fill="#fff">NEW</text>'
    g += f'<path d="M{x-w/2+12},{base-h+12} L{x-w/2+40},{base-12}" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity="0.8"/>'
    return g


def breadbox(x, base, t=0):
    """открытая пустая хлебница (крышка-рулон поднята)"""
    w, h = 230, 100
    g = f'<path d="M{x-w/2},{base} L{x-w/2},{base-h+30} Q{x-w/2},{base-h} {x-w/2+30},{base-h} L{x+w/2-30},{base-h} Q{x+w/2},{base-h} {x+w/2},{base-h+30} L{x+w/2},{base} Z" fill="#B97A4A" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    g += f'<rect x="{x-w/2+16}" y="{base-h+30}" width="{w-32}" height="{h-42}" rx="6" fill="#3B2A20"/>'
    g += f'<path d="M{x-w/2+6},{base-h+28} Q{x},{base-h-26} {x+w/2-6},{base-h+28}" fill="#C98A59" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    # крошка и паутинка — «пусто»
    g += f'<circle cx="{x+40}" cy="{base-18}" r="5" fill="#D9944E"/>'
    g += f'<path d="M{x-w/2+16},{base-h+30} l40,0 M{x-w/2+16},{base-h+30} l0,40 M{x-w/2+16},{base-h+30} l30,30 M{x-w/2+36},{base-h+30} q-6,14 -20,20 M{x-w/2+46},{base-h+30} q-14,24 -30,30" stroke="#9E9E9E" stroke-width="2.5" fill="none"/>'
    return g


def santa():
    NIGHT["kuhonnaya_banda_santa"] = True
    GB = CY + 100  # линия «переднего края» столешницы для предметов (ниже ртов героев)
    G0 = dict(k=0, p=0, t=0)

    def bg(st):
        return kitchen(True) + snow_window(st["t"]) + garland(st["t"], 600)

    def items(st, opened):
        """opened: множество героев, уже открывших подарок"""
        w = ""
        w += pack_descaler(KX + 40, GB) if "k" in opened else gift(KX + 40, GB, 140, 70, "#4CAF50", "#FFD43B")
        w += breadbox(TX, GB) if "t" in opened else gift(TX, GB, 150, 70, "#E04A3A", "#FFD43B")
        w += pack_sponge(PX, GB) if "p" in opened else gift(PX, GB, 140, 70, "#5AC8FA", "#E04A3A")
        return w

    def opening(st):
        j = lambda s_: -abs(math.sin(st["t"] * 7 + s_)) * 12
        w = bg(st) + kipish(KX, CY, blink(st, dict(eyes="happy", mouth="smile")), j(0)) \
            + tosha(TX, CY, talkm(st, dict(eyes="open", brows="arch", mouth="smile")), bob(st, 10)) \
            + puzya(PX, CY, blink(st, dict(eyes="happy", mouth="smile")), j(2)) + items(st, set())
        return cam(w, 540, 1.0, st, 0.06)

    def k_gift(st):
        sh = math.sin(st["t"] * 55) * 5 if st["p"] > 0.35 else 0
        w = bg(st) + tosha(TX, CY, blink(st, dict(eyes="open", brows="worried", mouth="o", look=(-1, 0)))) \
            + f'<g transform="translate({sh},0)">' + kipish(KX, CY, talkm(st, dict(eyes="open", brows="angry", mouth="line", vein=st["p"] > 0.4)), bob(st, 16), steam=3 if st["p"] > 0.35 else 0) + '</g>' \
            + items(st, {"k"})
        return cam(w, 230, 1.95, st, 0.08)

    def p_gift(st):
        w = bg(st) + tosha(TX, CY, dict(eyes="open", brows="worried", mouth="line", look=(1, 0))) \
            + puzya(PX, CY, talkm(st, blink(st, dict(eyes="open", brows="worried", mouth="frown", sweat=True, look=(-1, 0.6))), "wavy"), bob(st, 8), bubbles=False) \
            + items(st, {"k", "p"})
        return cam(w, 770, 2.0, st, 0.06)

    def t_gift(st):
        w = bg(st) + kipish(KX, CY, dict(eyes="half", brows="angry", mouth="frown", look=(1, 0))) \
            + puzya(PX, CY, dict(eyes="open", brows="worried", mouth="frown", look=(-1, 0)), bubbles=False) \
            + tosha(TX, CY, talkm(st, blink(st, dict(eyes="half", brows="flat", mouth="line", look=(0, 0.7)))), 0) \
            + items(st, {"k", "p", "t"})
        if st["p"] > 0.55:
            w += sfx(600, 1200, "…", "#BFE0F3", 90, 0)
        return cam(w, 482, 1.9, st, 0.05)

    def k_who(st):
        sh = math.sin(st["t"] * 60) * 8
        w = bg(st) + tosha(TX, CY, dict(eyes="half", brows="angry", mouth="line", look=(-1, 0))) \
            + puzya(PX, CY, dict(eyes="open", brows="worried", mouth="line", look=(-1, 0)), bubbles=False) \
            + f'<g transform="translate({sh},0)">' + kipish(KX, CY, talkm(st, dict(eyes="open", brows="angry", mouth="line", vein=True)), bob(st, 20), steam=3) + '</g>' \
            + items(st, {"k", "p", "t"})
        w += sfx(300, 1010, "ФЬЮ-Ю!", "#BFE0F3", 70, -12)
        return cam(w, 420, 1.35, st, 0.12)

    def pal_room(lock=False, ex=None):
        def b(st):
            e = blink(st, ex)
            r = floor_room(True) + garland(st["t"], 160, sag=40)
            r += palych(*FR, talkm(st, e), lock=lock) + santa_hat(FR[0] + 470, FR[1] + 20, 0.9, 20)
            if lock:
                r += ribbon_bow(FR[0] + 325, FR[1] + 860, 0.9)
            return r
        return b

    def pal1(st):
        return camera(pal_room(False, dict(eyes="half", brows="arch", mouth="smirk"))(st), 540, 900, 1.0 + 0.05 * ease(st["p"]), ay=900)

    def p_sly(st):
        w = bg(st) + kipish(KX, CY, dict(eyes="half", brows="angry", mouth="line", look=(1, 0))) \
            + tosha(TX, CY, dict(eyes="half", brows="angry", mouth="line", look=(1, 0))) \
            + puzya(PX, CY, talkm(st, dict(eyes="half", brows="smug", mouth="smirk", look=(-1, 0)), "o"), bob(st, 8), bubbles=False) \
            + items(st, {"k", "p", "t"})
        return cam(w, 760, 1.9, st, 0.05)

    def pal_lock(st):
        b = pal_room(True, dict(eyes="half", brows="worried", mouth="line", sweat=st["p"] > 0.5))(st)
        if st["p"] > 0.62:  # наезд на замок с бантом
            q = ease((st["p"] - 0.62) / 0.3)
            return camera(b, 540 + (FR[0] + 325 - 540) * q, 900 + (FR[1] + 870 - 900) * q, 1.0 + 0.6 * q, ay=900 + 100 * q)
        return camera(b, 540, 900, 1.0, ay=900)

    def k_final(st):
        j = lambda s_: -abs(math.sin(st["t"] * 6 + s_)) * 10
        w = bg(st) + tosha(TX, CY, dict(eyes="half", brows="smug", mouth="smirk", look=(-1, 0)), j(1)) \
            + puzya(PX, CY, dict(eyes="happy", mouth="smile"), j(2)) \
            + kipish(KX, CY, talkm(st, dict(eyes="wink", brows="smug", mouth="smile")), bob(st, 12)) \
            + items(st, {"k", "p", "t"})
        return cam(w, 380, 1.4, st, 0.05)

    def end(st):
        j = lambda s_: -abs(math.sin(st["t"] * 6 + s_)) * 10
        w = bg(st) + kipish(KX, CY, dict(eyes="wink", brows="smug", mouth="smile"), j(0)) \
            + tosha(TX, CY, dict(eyes="half", brows="smug", mouth="smirk"), j(1)) \
            + puzya(PX, CY, dict(eyes="happy", mouth="smile"), j(2)) + items(st, {"k", "p", "t"})
        return cam(w, 540, 1.0, st, 0.03)

    shots = [
        Shot(opening, "N01", "tosha", "Тайный Санта! Открываем подарки!", sfx=[(0.0, bells(1.4))]),
        Shot(k_gift, "N02", "kipish", "Средство от накипи?! Это что, намёк?!", sfx=[(0.0, whoosh(0.3)), (1.0, whistle(1.4) * 0.6)], tail=0.3),
        Shot(p_gift, "N03", "puzya", "Новая губка… Меня что, заменяют?", sfx=[(0.0, whoosh(0.3))], tail=0.2),
        Shot(t_gift, "N04", "tosha", "А мне — хлебница. Пустая.", sfx=[(0.0, whoosh(0.3)), (0.4, sad_horn())], tail=0.7),
        Shot(k_who, "N05", "kipish", "Кто это подарил?!", lead=0.05, sfx=[(0.0, whistle(1.2) * 0.8)], tail=0.25),
        Shot(pal1, "N06", "palych", "Я. Подарки должны быть полезными.", sub_pos="bottom", sfx=[(0.0, bells(0.9, 0.15))], tail=0.4),
        Shot(p_sly, "N07", "puzya", "Палыч, а тебе что подарили?"),
        Shot(pal_lock, "N08", "palych", "Замок. На мою дверь. От вас.", sub_pos="bottom", sfx=[(0.0, click(0.6))], tail=0.8),
        Shot(k_final, "N09", "kipish", "Подарки должны быть полезными!", sfx=[(0.0, pop(1000))], tail=0.4),
    ]
    build_episode("kuhonnaya_banda_santa", shots, "А что самое «полезное» вам дарили на Новый год?", {3: COL["kipish"], 4: COL["kipish"]}, end)


# ================================================================ СЕРИЯ «НОВЕНЬКАЯ» (Капа, ч. 1)
def alarm(n=3):
    out = []
    for i in range(n):
        out.append(tone_sweep(880, 1320, 0.28, 0.14))
        out.append(np.zeros(int(SR * 0.06), np.float32))
    return np.concatenate(out)


def heartbeat(n=2, gap=0.75):
    t = np.arange(int(SR * 0.16)) / SR
    th = (np.sin(2 * np.pi * 55 * t) * np.exp(-t * 28) * 0.7).astype(np.float32)
    out = np.zeros(int(SR * gap * n + SR * 0.4), np.float32)
    for i in range(n):
        for off in (0, 0.22):
            st = int(SR * (i * gap + off))
            out[st:st + len(th)] += th * (1 if off == 0 else 0.7)
    return out


def crickets(dur=1.6):
    t = np.arange(int(SR * dur)) / SR
    gate = ((t * 18) % 1 < 0.45) * ((t % 0.55) < 0.3)
    return (np.sin(2 * np.pi * 4300 * t) * gate * 0.06).astype(np.float32)


def scratch():
    t = np.arange(int(SR * 0.45)) / SR
    f = 300 + 900 * np.abs(np.sin(2 * np.pi * 2.2 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    n = np.random.RandomState(4).randn(len(t)) * 0.4
    return ((np.sin(ph) * 0.5 + n * np.sin(ph * 0.5) ** 2) * np.exp(-t * 3) * 0.35).astype(np.float32)


def gliss(up=True):
    out = np.zeros(int(SR * 1.3), np.float32)
    notes = [60, 64, 67, 71, 72, 76, 79, 83, 84, 88]
    for i, n in enumerate(notes if up else notes[::-1]):
        t = np.arange(int(SR * 0.8)) / SR
        f = 440 * 2 ** ((n - 69) / 12)
        c = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4) * 0.07
        st = int(SR * i * 0.05)
        out[st:st + len(c)] += c.astype(np.float32)
    return out


def chime():
    return np.concatenate([tone_sweep(2093, 2093, 0.15, 0.1), tone_sweep(2637, 2637, 0.35, 0.1)])


def title(text, y=520, size=150, color="#FFD43B", rot=-6, k=1.0):
    """крупная надпись поверх кадра (экранные координаты)"""
    return f'<g transform="translate(540,{y}) scale({k}) translate(-540,{-y})">' + sfx(540, y, text, color, size, rot) + '</g>'


def novenkaya():
    import anim
    anim.FX.update(anim.FX_DEFAULT)
    K_, T_, KA, P_ = 120, 390, 690, 960   # места: Кипиш, Тоша, Капа, Пузя
    HEART = dict(eyes="heart", mouth="smile")

    def all4(st, k, t, ka=None, p=None, kdy=0, tdy=0, kady=0, pdy=0, ksteam=0, kax=None, tshine=False, toast=0):
        w = kitchen() + kipish(K_, CY, k, kdy, ksteam) + tosha(T_, CY, t, tdy, shine=tshine, toast_up=toast)
        if ka is not None:
            w += kapa(KA if kax is None else kax, CY, ka, kady)
        w += puzya(P_, CY, p if p is not None else dict(eyes="open", mouth="line"), pdy)
        return w

    def hook(st):
        z = 2.9 - 0.5 * ease(st["t"] / 0.5)
        sh = math.sin(st["t"] * 55) * 6
        w = all4(st, talkm(st, dict(eyes="wide", brows="worried", mouth="open")),
                 dict(eyes="closed", mouth="line"), None, dict(eyes="closed", mouth="smile"), kdy=bob(st, 16))
        out = f'<g transform="translate({sh},0)">' + camera(w, 170, CY - 60, z, ay=1300) + '</g>'
        if int(st["t"] * 4) % 2 == 0:  # мигает тревога
            out += '<rect width="1080" height="1920" fill="#FF2A2A" opacity="0.16"/>'
        if st["p"] < 0.62:
            out += title("ТРЕВОГА!", 1700, 150, "#FF4F81", -6, 0.9 + 0.1 * abs(math.sin(st["t"] * 8)))
        else:  # «ОНА» звучит в последней трети реплики
            q = min(1, (st["p"] - 0.62) / 0.06)
            out += title("ОНА?!", 1700, 200, "#FF4F81", -8, 0.5 + 0.5 * q)
        return out

    def t_who(st):
        w = all4(st, dict(eyes="wide", brows="worried", mouth="o", look=(1, 0)),
                 talkm(st, blink(st, dict(eyes="open", brows="arch", mouth="o", look=(-1, 0)))), None, dict(eyes="open", brows="arch", mouth="o", look=(-1, 0)), tdy=bob(st, 8))
        return cam(w, 330, 2.1, st, 0.06)

    def entrance(st):
        q = ease(st["t"] / 0.9)
        x = 1350 + (KA - 1350) * q
        love = st["t"] > 1.0
        k = HEART if love else dict(eyes="wide", brows="arch", mouth="o", look=(1, 0))
        t = dict(HEART, brows="smug", mouth="smirk") if love else dict(eyes="wide", brows="arch", mouth="o", look=(1, 0))
        p = dict(eyes="heart", mouth="o") if love else dict(eyes="wide", brows="arch", mouth="o", look=(-1, 0))
        j = lambda s_: -abs(math.sin(st["t"] * 9 + s_)) * (10 if love else 0)
        w = kitchen() + light_rays(x, CY - 220, st["t"], op=0.3 * q) + kipish(K_, CY, k, j(0)) + tosha(T_, CY, t, j(1)) \
            + kapa(x, CY, dict(eyes="closed" if st["t"] < 1.1 else "open", brows="arch", mouth="lsmile", look=(-1, 0)), -abs(math.sin(st["t"] * 5)) * 6 * (1 - q)) \
            + puzya(P_, CY, p, j(2))
        if st["t"] > 0.8:
            w += sparkle(x - 170, CY - 420, 30) + sparkle(x + 175, CY - 330, 22) + sparkle(x + 120, CY - 500, 16)
        if love:
            w += float_hearts(K_, CY - 300, st["t"], seed=1) + float_hearts(T_, CY - 360, st["t"], seed=2) + float_hearts(P_, CY - 260, st["t"], seed=3)
        return cam(w, 540, 1.0, st, 0.07)

    def ka_close(base_ex, lead_wink=False, extra=None):
        def b(st):
            ex = blink(st, base_ex)
            if st["talk"]:
                ex = dict(ex, mouth="lopen")
            if lead_wink and st["p"] > 0.82:
                ex = dict(ex, eyes="wink", mouth="lkiss")
            w = kitchen() + light_rays(KA, CY - 220, st["t"], op=0.18) + kipish(K_, CY, HEART) + tosha(T_, CY, dict(HEART, brows="smug", mouth="smirk")) \
                + kapa(KA, CY, ex, -abs(math.sin(st["t"] * 4)) * 4 if st["speaking"] else 0, steam=2) + puzya(P_, CY, dict(eyes="heart", mouth="o"))
            if extra:
                w += extra(st)
            return cam(w, KA, 2.0, st, 0.06)
        return b

    def t_show(st):
        toast = 60 * ease(st["t"] / 0.3) if st["t"] < 1.6 else 60
        w = all4(st, dict(eyes="half", brows="angry", mouth="line", look=(1, 0)),
                 talkm(st, dict(eyes="wink", brows="smug", mouth="smile")), dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0)), None,
                 tdy=-12 + bob(st, 8), tshine=(int(st["t"] * 5) % 2 == 0), toast=toast)
        return cam(w, T_ + 40, 2.0, st, 0.06)

    def k_show(st):
        w = all4(st, talkm(st, dict(eyes="heart", mouth="wavy")), dict(eyes="half", brows="angry", mouth="line", look=(-1, 0)),
                 dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0)), None, kdy=bob(st, 12), ksteam=3)
        w += float_hearts(K_ - 150, CY - 330, st["t"], 4, 120, 5)
        if st["p"] > 0.5:
            w += f'<ellipse cx="{K_-55}" cy="{CY-62}" rx="30" ry="16" fill="#FF6B81" opacity="0.6"/><ellipse cx="{K_+55}" cy="{CY-62}" rx="30" ry="16" fill="#FF6B81" opacity="0.6"/>'
        return cam(w, K_ + 80, 2.0, st, 0.08)

    def p_show(st):
        w = all4(st, dict(eyes="half", brows="flat", mouth="line", look=(1, 0)), dict(eyes="half", brows="flat", mouth="line", look=(1, 0)),
                 dict(eyes="open", brows="arch", mouth="lsmile", look=(1, 0)), talkm(st, dict(eyes="happy", mouth="smile"), "open"), pdy=bob(st, 14))
        return cam(w, P_ - 90, 2.0, st, 0.06)

    def awkward(st):
        lk = (1, 0) if st["t"] > 0.25 else (0, 0)
        w = all4(st, dict(eyes="half", brows="flat", mouth="line", look=lk), dict(eyes="half", brows="flat", mouth="line", look=lk),
                 dict(eyes="half", brows="flat", mouth="line", look=(1, 0)), dict(eyes="open", mouth="smile", sweat=st["t"] > 0.8))
        return cam(w, 640, 1.15, st, 0.05)

    def k_shock(st):
        z = 1.0 + 1.3 * ease(st["t"] / 0.25)
        W_ = dict(eyes="wide", brows="worried", mouth="o", look=(1, 0))
        w = all4(st, talkm(st, dict(W_, sweat=True), "open"), W_, dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0)), dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), kdy=bob(st, 10))
        out = camera(w, K_ + 120, CY - 40, z, ay=1300)
        if st["t"] < 0.12:
            out += '<rect width="1080" height="1920" fill="#fff" opacity="0.85"/>'
        return out

    def milk_extra(st):
        return f'<path transform="translate({KA},{CY-150})" d="M0,0 q-8,-14 0,-28" fill="none" stroke="#fff" stroke-width="5"/>'

    def pal_milk(st):
        opened = st["t"] > 0.45
        e = blink(st, dict(eyes="half", brows="arch", mouth="smirk"))
        r = floor_room() + palych(*FR, talkm(st, e), open_door=opened)
        if opened:
            q = ease((st["t"] - 0.45) / 0.4)
            r = floor_room() + light_rays(FR[0] + 325, FR[1] + 1100, st["t"], 16, 120, 800, "#FFF6C8", 0.35 * q) + palych(*FR, talkm(st, e), open_door=True)
            # молоко — крупным планом сияет на полке
            mx, my = FR[0] + 140, FR[1] + 1205
            r += f'<circle cx="{mx}" cy="{my-80}" r="{110 + 8 * math.sin(st["t"] * 6):.0f}" fill="#FFF6C8" opacity="0.7"/>'
            r += f'<g transform="translate({mx},{my}) scale(1.6) translate({-mx},{-my})">' + \
                 f'<path d="M{mx-30},{my} L{mx-30},{my-150} L{mx},{my-185} L{mx+30},{my-150} L{mx+30},{my} Z" fill="#fff" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>' + \
                 f'<path d="M{mx-30},{my-150} L{mx},{my-185} L{mx+30},{my-150} Z" fill="#5B9BD5" stroke="{OUT}" stroke-width="5"/>' + \
                 f'<text x="{mx}" y="{my-60}" font-family="{SUBFONT}" font-weight="800" font-size="20" text-anchor="middle" fill="#5B9BD5">МОЛОКО</text></g>'
            r += sparkle(mx - 70, my - 300, 28) + sparkle(mx + 75, my - 240, 18) + sparkle(mx + 50, my - 330, 12)
            r += float_hearts(FR[0] + 330, FR[1] + 260, st["t"], 4, 260, 7)
        return camera(r, 540, 900, 1.0 + 0.07 * ease(st["p"]), ay=900)

    def t_angry(st):
        sh = math.sin(st["t"] * 50) * 5
        w = kitchen() + kipish(K_, CY, dict(eyes="wide", brows="worried", mouth="line", look=(1, 0))) \
            + f'<g transform="translate({sh},0)">' + tosha(T_, CY, talkm(st, dict(eyes="open", brows="angry", mouth="line", vein=True)), bob(st, 16)) + '</g>' \
            + kapa(KA, CY, dict(eyes="open", brows="arch", mouth="o", look=(-1, 0))) + puzya(P_, CY, dict(eyes="open", brows="worried", mouth="o", look=(-1, 0)))
        return cam(w, T_ + 60, 1.9, st, 0.1)

    def k_boil(st):
        p = st["p"]
        sh = math.sin(st["t"] * 70) * (4 + 14 * p)
        w = kitchen() + f'<g transform="translate({sh},0)">' + kipish(K_, CY, talkm(st, dict(eyes="open", brows="angry", mouth="line", vein=True)), bob(st, 22), steam=3) + '</g>' \
            + tosha(T_, CY, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0))) \
            + kapa(KA, CY, dict(eyes="wide", brows="arch", mouth="o", look=(-1, 0))) + puzya(P_, CY, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)))
        out = cam(w, 400, 1.3, st, 0.25)
        if p > 0.55:  # кухню заволакивает паром
            for i in range(9):
                out += f'<circle cx="{(i * 157) % 1080}" cy="{1700 - (p - 0.55) * 2400 + (i % 3) * 120}" r="{260 + 40 * (i % 4)}" fill="#fff" opacity="{min(0.9, (p - 0.55) * 2.6):.2f}"/>'
        return out

    def end(st):
        j = lambda s_: -abs(math.sin(st["t"] * 6 + s_)) * 10
        w = kitchen() + light_rays(KA, CY - 220, st["t"], op=0.15) + kipish(K_, CY, dict(eyes="heart", mouth="smile"), j(0)) \
            + tosha(T_, CY, dict(eyes="heart", brows="smug", mouth="smirk"), j(1)) \
            + kapa(KA, CY, dict(eyes="wink", brows="arch", mouth="lkiss"), steam=2) + puzya(P_, CY, dict(eyes="heart", mouth="o"), j(2))
        w += float_hearts(KA, CY - 480, st["t"], 4, 200, 9)
        return cam(w, 540, 1.0, st, 0.03) + title("ЧАСТЬ 2?", 1760, 120, "#FF4F81", -5, 1 + 0.05 * math.sin(st["t"] * 6))

    shots = [
        Shot(hook, "H01", "kipish", "Тревога! К нам переезжает… ОНА!", lead=0.05, tail=0.25, sfx=[(0.0, alarm(3)), (0.05, heartbeat(2))], music="none"),
        Shot(t_who, "H02", "tosha", "Кто — она?", lead=0.1, tail=0.15),
        Shot(entrance, dur=2.2, sfx=[(0.0, whoosh(0.6)), (0.6, gliss()), (1.0, pop(900)), (1.1, pop(1100)), (1.2, pop(1300))], music="romance"),
        Shot(ka_close(dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0)), lead_wink=True), "H03", "kapa", "Привет, мальчики. Я — Капа.", tail=0.6, sfx=[(2.2, chime())]),
        Shot(t_show, "H04", "tosha", "Меня зовут Тоша. Я самый блестящий на этой кухне.", sfx=[(0.05, pop(1200))], tail=0.25, music="play"),
        Shot(k_show, "H05", "kipish", "А я… я закипаю, когда тебя вижу!", sfx=[(0.3, whistle(1.2) * 0.4)], tail=0.25),
        Shot(p_show, "H06", "puzya", "А я могу тебя помыть!", tail=0.1, sfx=[(0.1, pop(700))]),
        Shot(awkward, dur=1.5, sfx=[(0.0, crickets(1.5))], music="none"),
        Shot(ka_close(dict(eyes="half", brows="arch", mouth="lsmile", look=(-1, 0))), "H07", "kapa", "Мило. А кто из вас Палыч?", tail=0.2, music="romance"),
        Shot(k_shock, "H08", "kipish", "П-Палыч?!", lead=0.2, tail=0.3, sfx=[(0.0, scratch())], music="none"),
        Shot(ka_close(dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0)), extra=milk_extra), "H09", "kapa", "Я делаю капучино. Мне нужно молоко.", tail=0.3, music="drama"),
        Shot(pal_milk, "H10", "palych", "Молоко есть. Для тебя — всегда.", lead=0.6, sub_pos="top", tail=0.6, sfx=[(0.4, click(0.6)), (0.5, gliss())], music="romance"),
        Shot(t_angry, "H11", "tosha", "Он мне два года корку хлеба не давал!", lead=0.05, tail=0.15, music="play"),
        Shot(k_boil, "H12", "kipish", "Всё. Я ЗАКИПАЮ!", lead=0.1, tail=0.6, sfx=[(0.2, whistle(2.0))]),
    ]
    build_episode("kuhonnaya_banda_novenkaya", shots, "Кого выберет Капа: Тошу, Кипиша или Палыча?", {4: COL["tosha"], 5: COL["kipish"], 7: COL["palych"]}, end)


# ================================================================ СЕРИЯ «НОВЕНЬКАЯ 2» (07.12.2026): кого выбрала Капа
def drumroll(dur=1.8):
    """барабанная дробь с ускорением и тарелкой в конце"""
    out = np.zeros(int(SR * (dur + 1.2)), np.float32)
    rs = np.random.RandomState(11)
    t, k = 0.0, 0
    while t < dur:
        n = int(SR * 0.05)
        e = np.exp(-np.linspace(0, 10, n))
        out[int(t * SR): int(t * SR) + n] += (rs.randn(n) * e * (0.12 + 0.18 * t / dur)).astype(np.float32)
        t += max(0.035, 0.09 - 0.05 * t / dur)
    n = int(SR * 1.1)
    tt = np.arange(n) / SR
    crash = np.convolve(rs.randn(n), [1, -0.9], mode="same") * np.exp(-tt * 3.5) * 0.3
    out[int(dur * SR): int(dur * SR) + n] += crash.astype(np.float32)
    return out


def dun_dun():
    """драматичное «дун-дун-ДУУН»"""
    out = np.zeros(int(SR * 2.4), np.float32)
    for i, (f, d, v) in enumerate(((98, 0.35, 0.35), (92, 0.35, 0.35), (73, 1.4, 0.5))):
        tt = np.arange(int(SR * d)) / SR
        c = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2 * tt) + 0.25 * np.sin(2 * np.pi * f * 3 * tt)) * np.exp(-tt * (2 if i == 2 else 6)) * v
        st = int(SR * i * 0.4)
        out[st: st + len(c)] += c.astype(np.float32)
    return out


def bad_whistle(dur=1.6):
    """фальшивая серенада из носика чайника"""
    t = np.linspace(0, dur, int(SR * dur), False)
    mel = np.array([72, 76, 79, 84, 83, 88, 86, 91])
    nt = mel[np.minimum(len(mel) - 1, (t / dur * len(mel)).astype(int))]
    f = 440 * 2 ** ((nt - 69) / 12) * (1 + 0.04 * np.sin(2 * np.pi * 7 * t)) * (1 + 0.03 * np.sin(2 * np.pi * 1.3 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, np.minimum(t / 0.05, (dur - t) / 0.15))
    w = np.sign(np.sin(ph)) * 0.25 + np.sin(ph) * 0.6 + np.random.RandomState(9).randn(len(t)) * 0.05
    return (w * env * 0.2).astype(np.float32)


def boing():
    t = np.arange(int(SR * 0.5)) / SR
    f = 180 + 260 * np.exp(-t * 6) * (1 + 0.5 * np.sin(2 * np.pi * 14 * t))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.35).astype(np.float32)


def squish(n=3, gap=0.5):
    out = np.zeros(int(SR * (gap * n + 0.4)), np.float32)
    for i in range(n):
        c = tone_sweep(500, 260, 0.18, 0.16) + np.random.RandomState(i).randn(int(SR * 0.18)).astype(np.float32) * 0.04
        st = int(SR * i * gap)
        out[st: st + len(c)] += c
    return out


def pour(dur=1.4):
    n = int(SR * dur)
    rs = np.random.RandomState(12)
    t = np.arange(n) / SR
    s = np.convolve(rs.randn(n), np.ones(4) / 4, mode="same") * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t) ** 2)
    env = np.minimum(1, np.minimum(t / 0.1, (dur - t) / 0.3))
    return (s * env * 0.12).astype(np.float32)


def novenkaya2():
    import anim
    anim.FX.update(anim.FX_DEFAULT)
    K_, T_, KA, P_ = 120, 390, 690, 960
    HEART = dict(eyes="heart", mouth="smile")
    MILK = {"m": 0.0}   # с момента «впитала» Пузя белая

    def all4(k, t, ka, p, kdy=0, tdy=0, kady=0, pdy=0, ksteam=0, tshine=False, toast=0, kasteam=0, milk=None):
        return kitchen() + kipish(K_, CY, k, kdy, ksteam) + tosha(T_, CY, t, tdy, shine=tshine, toast_up=toast) \
            + kapa(KA, CY, ka, kady, steam=kasteam) + puzya(P_, CY, p, pdy, milk=MILK["m"] if milk is None else milk)

    def hook(st):
        z = 3.0 - 0.6 * ease(st["t"] / 0.6)
        ex = blink(st, dict(eyes="half", brows="arch", mouth="lsmile", look=(-1, 0)))
        if st["talk"]:
            ex = dict(ex, mouth="lopen")
        w = kitchen() + light_rays(KA, CY - 260, st["t"] * 3, 16, 120, 1100, "#FFE07A", 0.45) \
            + kapa(KA, CY, ex, -abs(math.sin(st["t"] * 5)) * 5 if st["speaking"] else 0, steam=2)
        w += sparkle(KA - 190, CY - 430, 30) + sparkle(KA + 185, CY - 360, 22)
        out = camera(w, KA, CY - 250, z, ay=1150)
        q = min(1, st["t"] / 0.15)
        out += title("ОНА ВЫБРАЛА?!", 1700, 104, "#FF4F81", -6, 0.6 + 0.4 * q + 0.04 * math.sin(st["t"] * 9))
        return out

    def roll(st):
        # быстрые наезды на каждого: Кипиш → Тоша → Пузя → все трое
        i = min(3, int(st["t"] / 0.42))
        W_ = dict(eyes="wide", brows="worried", mouth="o", look=(1, 0), sweat=True)
        sh = math.sin(st["t"] * 60) * 4
        w = all4(dict(W_), dict(W_), dict(eyes="closed", brows="arch", mouth="lsmile"), dict(W_, look=(-1, 0)), kdy=-abs(math.sin(st["t"] * 30)) * 6,
                 tdy=-abs(math.sin(st["t"] * 30 + 1)) * 6, pdy=-abs(math.sin(st["t"] * 30 + 2)) * 6)
        fx, z = [(K_ + 60, 2.6), (T_, 2.6), (P_ - 60, 2.6), (540, 1.0)][i]
        out = f'<g transform="translate({sh},0)">' + cam(w, fx, z, st, 0.0) + '</g>'
        out += title("ТРРРРР…", 1720, 110, "#FFD43B", -4, 1 + 0.06 * math.sin(st["t"] * 20))
        return out

    def ka_close(base_ex, wink=False, extra=None, z=2.0, others=None, rays=0.15):
        def b(st):
            ex = blink(st, base_ex)
            if st["talk"]:
                ex = dict(ex, mouth="lopen")
            if wink and st["p"] > 0.8:
                ex = dict(ex, eyes="wink", mouth="lkiss")
            o = others or (dict(eyes="open", brows="arch", mouth="o", look=(1, 0)), dict(eyes="open", brows="arch", mouth="o", look=(1, 0)), dict(eyes="open", brows="arch", mouth="o", look=(-1, 0)))
            w = kitchen() + light_rays(KA, CY - 220, st["t"], op=rays) + kipish(K_, CY, o[0]) + tosha(T_, CY, o[1]) \
                + kapa(KA, CY, ex, -abs(math.sin(st["t"] * 4)) * 4 if st["speaking"] else 0, steam=2) + puzya(P_, CY, o[2], milk=MILK["m"])
            if extra:
                w += extra(st)
            return cam(w, KA, z, st, 0.06)
        return b

    def challenge_title(st):
        return ""

    def t_trick(st):
        w = all4(dict(eyes="half", brows="angry", mouth="line", look=(1, 0)), talkm(st, dict(eyes="wink", brows="smug", mouth="smirk")),
                 dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0)), dict(eyes="open", brows="arch", mouth="o", look=(-1, 0)),
                 tdy=bob(st, 10), tshine=(int(st["t"] * 5) % 2 == 0))
        return cam(w, T_ + 40, 2.0, st, 0.06)

    def toast_fly(st):
        q = min(1, st["t"] / 0.75)
        x = T_ + (KA - 200 - T_) * q
        y = CY - 330 - 520 * math.sin(math.pi * q) + 270 * q
        rot = 720 * q
        w = all4(dict(eyes="open", brows="arch", mouth="o", look=(1, -1)), dict(eyes="happy", brows="smug", mouth="smile"),
                 dict(eyes="wide", brows="arch", mouth="o", look=(-1, -1)), dict(eyes="open", brows="arch", mouth="o", look=(-1, -1)), toast=80 * (1 - q))
        w += toast_heart(x, y, 110 - 30 * q, 150 - 40 * q, rot)
        if q >= 1:
            w += sparkle(KA - 110, CY - 230, 26) + sparkle(KA + 120, CY - 200, 18)
        return cam(w, 540, 1.0 + 0.6 * ease((st["t"] - 0.7) / 0.5), st, 0.0) if st["t"] < 0.7 else cam(w, KA - 60, 1.0 + 0.9 * ease((st["t"] - 0.7) / 0.4), st, 0.0)

    def toast_on_counter(st):
        return toast_heart(KA - 200, CY - 60, 80, 110, 0)

    def k_sing(st):
        w = all4(talkm(st, dict(eyes="happy", brows="smug", mouth="smile")), dict(eyes="half", brows="angry", mouth="line", look=(-1, 0)),
                 dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0)), dict(eyes="open", mouth="smile", look=(-1, 0)), kdy=bob(st, 12), ksteam=1)
        w += toast_heart(KA - 200, CY - 60, 80, 110, 0)
        return cam(w, K_ + 80, 2.0, st, 0.06)

    def k_whistle(st):
        sh = math.sin(st["t"] * 80) * 12
        SQ = dict(eyes="closed", brows="worried", mouth="frown")
        w = kitchen() + kipish(K_, CY, dict(eyes="closed", brows="arch", mouth="whistle"), -abs(math.sin(st["t"] * 14)) * 14, steam=3) \
            + tosha(T_, CY, SQ, -abs(math.sin(st["t"] * 25)) * 5) + kapa(KA, CY, dict(SQ, mouth="lsmile"), -abs(math.sin(st["t"] * 25 + 1)) * 5) \
            + puzya(P_, CY, SQ, -abs(math.sin(st["t"] * 25 + 2)) * 5) + toast_heart(KA - 200, CY - 60 - abs(math.sin(st["t"] * 30)) * 20, 80, 110, 0)
        for i in range(4):  # ноты летят из носика
            ph = (st["t"] * 1.3 + i * 0.25) % 1
            w += sfx(K_ - 170 + ph * 380, CY - 290 - ph * 320 + 30 * math.sin(i + st["t"] * 8), "♪" if i % 2 else "♫", "#FFD43B", 90, -10)
        out = f'<g transform="translate({sh},{sh * 0.6:.1f})">' + cam(w, 420, 1.15, st, 0.04) + '</g>'
        out += title("ФЬЮЮЮЮЮ!", 520, 140, "#E04A3A", -8, 1 + 0.08 * math.sin(st["t"] * 25))
        return out

    def p_bubbles(st, talk_who="puzya"):
        k = dict(eyes="half", brows="flat", mouth="line", look=(1, 0))
        w = all4(k, k, dict(eyes="heart" if st["t"] > 0.5 or talk_who == "kapa" else "open", brows="arch", mouth="lsmile" if talk_who != "kapa" or not st["talk"] else "lopen", look=(1, 0)),
                 talkm(st, dict(eyes="happy", mouth="smile"), "open") if talk_who == "puzya" else dict(eyes="happy", mouth="smile"),
                 pdy=bob(st, 12) if talk_who == "puzya" else 0)
        for i in range(9):
            ph = (st["t"] * 0.35 + i / 9) % 1
            x = P_ - 60 - ph * 520 + 60 * math.sin(i * 1.7 + st["t"] * 2)
            y = CY - 260 - ph * 900
            w += f'<g opacity="{min(1, (1 - ph) * 3):.2f}">' + bubble_heart(x, y, 0.8 + 0.5 * (i % 3) / 2) + '</g>'
        return cam(w, 820 if talk_who == "puzya" else KA, 2.0 if talk_who == "puzya" else 1.6, st, 0.06)

    def pal_empty(st):
        e = blink(st, dict(eyes="half", brows="worried", mouth="frown", sweat=st["t"] > 0.8))
        r = floor_room() + palych(*FR, talkm(st, e), open_door=True)
        b = FR[1] + 585 + 620
        # стираем полный пакет — вместо него пустой, лежит на боку
        r += f'<rect x="{FR[0]+100}" y="{b-195}" width="85" height="190" fill="#FFF5CC"/>'
        r += (f'<g transform="translate({FR[0]+150},{b-28}) rotate(-90)"><path d="M-28,0 L-28,-140 L0,-172 L28,-140 L28,0 Z" fill="#fff" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
              f'<path d="M-28,-140 L0,-172 L28,-140 Z" fill="#5B9BD5" stroke="{OUT}" stroke-width="5"/></g>')
        r += f'<circle cx="{FR[0]+60}" cy="{b-10}" r="6" fill="#fff" stroke="#9FB8C8" stroke-width="3"/>'
        if st["t"] > 0.4:
            r += sfx(FR[0] + 170, b - 120, "0%", "#5B9BD5", 70, -8)
        out = camera(r, 540, 900, 1.0 + 0.08 * ease(st["p"]), ay=900)
        return out + '<rect width="1080" height="1920" fill="#0B1030" opacity="0.15"/>'

    def ka_shock(st):
        z = 1.3 + 1.1 * ease(st["t"] / 0.2)
        ex = dict(eyes="wide", brows="worried", mouth="lopen" if st["talk"] else "o", look=(0, 0))
        k = dict(eyes="wide", brows="worried", mouth="o", look=(1, 0))
        w = all4(k, k, ex, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), kady=bob(st, 10))
        out = cam(w, KA, z, st, 0.0)
        if st["t"] < 0.1:
            out += '<rect width="1080" height="1920" fill="#fff" opacity="0.8"/>'
        return out

    def turn(st):
        MILK["m"] = 1.0
        lk = (1, 0) if st["t"] > 0.35 else (0, 0)
        N = dict(eyes="half", brows="flat", mouth="line", look=lk)
        w = all4(N, N, dict(eyes="half", brows="arch", mouth="line", look=lk), dict(eyes="open", brows="worried", mouth="smile", look=(-1, 0), sweat=st["t"] > 0.9))
        q = ease((st["t"] - 0.6) / 1.2)
        return cam(w, 540 + (P_ - 80 - 540) * q, 1.0 + 1.3 * q, st, 0.0)

    def p_milk(st):
        w = all4(dict(eyes="half", brows="flat", mouth="line", look=(1, 0)), dict(eyes="half", brows="flat", mouth="line", look=(1, 0)),
                 dict(eyes="half", brows="arch", mouth="line", look=(1, 0)), talkm(st, dict(eyes="happy", brows="worried", mouth="smile", sweat=True), "o"), pdy=bob(st, 8))
        if st["p"] > 0.85:
            w += f'<circle cx="{P_+60}" cy="{CY-260}" r="{24 + 30 * (st["p"] - 0.85) * 6:.0f}" fill="#fff" stroke="#7FB2DB" stroke-width="6"/>'
        return cam(w, P_ - 80, 2.3, st, 0.05)

    def ka_genius(st):
        ex = dict(eyes="heart", brows="arch", mouth="lopen" if st["talk"] else "lsmile", look=(1, 0))
        k = dict(eyes="half", brows="flat", mouth="line", look=(1, 0))
        w = all4(k, k, ex, dict(eyes="wide", brows="arch", mouth="o", look=(-1, 0)), kady=bob(st, 12))
        return cam(w, (KA + P_) / 2, 1.7, st, 0.08)

    def squeeze(st):
        # крупно: Пузя над чашкой выжимает молоко, пенка, латте-сердечко
        t = st["t"]
        sq = 1 - 0.28 * max(0, math.sin(t * 2 * math.pi / 0.5)) if t < 1.5 else 1
        bg = f'<rect width="1080" height="1920" fill="#FFF1D8"/>' + stripes(0, 1920)
        bg += light_rays(540, 1100, t, 16, 200, 1200, "#FFE7A0", 0.35 * ease((t - 1.4) / 0.4))
        fill = ease((t - 0.25) / 1.2)
        art = ease((t - 1.5) / 0.4)
        bg += big_cup(540, 1350, 1.05, fill, art)
        if t < 1.55:  # струйка молока
            bg += f'<path d="M520,770 Q530,900 530,1270 L550,1270 Q550,900 560,770 Z" fill="#fff" stroke="#9FB8C8" stroke-width="5"/>'
        px, py = 540, 760
        ex = dict(eyes="closed" if t < 1.5 else "happy", brows="angry" if t < 1.5 else "none", mouth="line" if t < 1.5 else "smile")
        bg += f'<g transform="translate({px},{py}) scale({1.7 + (1 - sq) * 0.8:.2f},{1.7 * sq:.2f}) translate({-px},{-py})">' + puzya(px, py, ex, milk=max(0, 1 - t / 1.6), bubbles=False) + '</g>'
        if t > 1.5:
            bg += sparkle(300, 1040, 34) + sparkle(800, 1000, 26) + sparkle(740, 1120, 16)
            bg += sfx(540, 330, "КАПУЧИНО!", "#C2185B", 120, -6)
        return bg

    def besties(st):
        j = lambda s_: -abs(math.sin(st["t"] * 6 + s_)) * 12
        sad = dict(eyes="half", brows="worried", mouth="frown", look=(1, 0))
        ex = dict(eyes="happy", brows="arch", mouth="lopen" if st["talk"] else "lsmile")
        w = kitchen() + light_rays(800, CY - 250, st["t"], op=0.2) + kipish(K_, CY, dict(eyes="wide", brows="worried", mouth="o", look=(1, 0))) \
            + tosha(T_ - 20, CY, dict(eyes="wide", brows="worried", mouth="o", look=(1, 0))) \
            + kapa(KA, CY, ex, j(0), steam=2) + puzya(P_ - 80, CY, dict(eyes="happy", mouth="smile"), j(1.5), s=0.95)
        w += float_hearts(820, CY - 470, st["t"], 5, 260, 4)
        w += toast_heart(K_ + 140, CY - 40, 70, 95, -80)
        return cam(w, 740, 1.55, st, 0.06)

    def friendzone(st):
        D = dict(eyes="half", brows="worried", mouth="frown", look=(0, 1))
        w = kitchen() + kipish(K_ + 30, CY, D) + tosha(T_, CY, talkm(st, D), bob(st, 6)) + kapa(KA + 60, CY, dict(eyes="happy", mouth="lsmile"))
        w += rain_cloud(K_ + 30, CY - 470, st["t"], 230) + rain_cloud(T_, CY - 520, st["t"] + 0.5, 230)
        return cam(w, (K_ + T_) / 2 + 40, 1.8, st, 0.05)

    def pal_welcome(st):
        e = blink(st, dict(eyes="half", brows="arch", mouth="smirk"))
        r = floor_room() + palych(*FR, talkm(st, e))
        x0, y0 = FR
        r += (f'<g transform="rotate(4 {x0+405} {y0+1100})"><rect x="{x0+335}" y="{y0+1030}" width="140" height="140" fill="#FFF3A0" stroke="{OUT}" stroke-width="7"/>'
              f'<text x="{x0+405}" y="{y0+1088}" font-family="{SUBFONT}" font-weight="800" font-size="27" text-anchor="middle" fill="#E04A3A">КЛУБ</text>'
              f'<text x="{x0+405}" y="{y0+1122}" font-family="{SUBFONT}" font-weight="800" font-size="27" text-anchor="middle" fill="#E04A3A">ФРЕНД-</text>'
              f'<text x="{x0+405}" y="{y0+1154}" font-family="{SUBFONT}" font-weight="800" font-size="27" text-anchor="middle" fill="#E04A3A">ЗОНЫ</text></g>')
        z = 1.0 + 0.9 * ease((st["t"] - 0.9) / 0.6)
        return camera(r, x0 + 380, y0 + 1000, z, ay=1100)

    def end(st):
        j = lambda s_: -abs(math.sin(st["t"] * 6 + s_)) * 10
        w = kitchen() + light_rays(800, CY - 250, st["t"], op=0.15) + kipish(K_, CY, dict(eyes="half", brows="worried", mouth="frown", look=(1, 0))) \
            + tosha(T_, CY, dict(eyes="half", brows="worried", mouth="frown", look=(1, 0))) \
            + kapa(KA, CY, dict(eyes="wink", brows="arch", mouth="lkiss"), j(0), steam=2) + puzya(P_ - 80, CY, dict(eyes="happy", mouth="smile"), j(1.5), s=0.95)
        w += rain_cloud(K_, CY - 470, st["t"], 230) + rain_cloud(T_, CY - 520, st["t"] + 0.5, 230) + float_hearts(820, CY - 470, st["t"], 4, 220, 9)
        return cam(w, 540, 1.0, st, 0.03) + title("ЧАСТЬ 3?", 1760, 120, "#FF4F81", -5, 1 + 0.05 * math.sin(st["t"] * 6))

    OPEN_L = dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0))
    shots = [
        Shot(hook, "J01", "kapa", "Мальчики… я сделала выбор!", lead=0.05, tail=0.15, sfx=[(0.0, gliss()), (0.05, heartbeat(2))], music="none"),
        Shot(roll, dur=1.75, sfx=[(0.0, drumroll(1.65))]),
        Shot(ka_close(OPEN_L, wink=True, rays=0.25), "J02", "kapa", "Но сначала — испытание. Удивите меня!", tail=0.35, sfx=[(0.1, pop(900))], music="play"),
        Shot(t_trick, "J03", "tosha", "Смотри, что я умею!", tail=0.1, sfx=[(0.05, pop(1200))]),
        Shot(toast_fly, dur=1.25, sfx=[(0.0, boing()), (0.75, chime())]),
        Shot(ka_close(dict(eyes="heart", brows="arch", mouth="lsmile", look=(-1, 0)), extra=toast_on_counter,
                      others=(dict(eyes="half", brows="angry", mouth="line", look=(1, 0)), dict(eyes="happy", brows="smug", mouth="smirk"), dict(eyes="open", mouth="smile", look=(-1, 0)))),
             "J04", "kapa", "Ой! Тост с сердечком!", tail=0.25, sfx=[(0.1, pop(1400))]),
        Shot(k_sing, "J05", "kipish", "А я спою тебе серенаду!", tail=0.1),
        Shot(k_whistle, dur=1.7, sfx=[(0.0, bad_whistle(1.65))], music="none"),
        Shot(lambda st: p_bubbles(st, "puzya"), "J06", "puzya", "А у меня — пузырики-сердечки!", tail=0.3, sfx=[(0.3, pop(900)), (0.6, pop(1100)), (0.9, pop(1300))], music="romance"),
        Shot(lambda st: p_bubbles(st, "kapa"), "J07", "kapa", "Какая прелесть! Палыч, а ты?", tail=0.25),
        Shot(pal_empty, "J08", "palych", "Молоко… закончилось.", lead=0.35, tail=0.5, sub_pos="top", sfx=[(0.0, scratch()), (0.2, click(0.5))], music="none"),
        Shot(ka_shock, "J09", "kapa", "Как — закончилось?!", lead=0.15, tail=0.2, music="drama"),
        Shot(turn, dur=2.0, sfx=[(0.3, dun_dun())], music="none"),
        Shot(p_milk, "J10", "puzya", "Ой… кажется, я его впитала.", tail=0.45, sfx=[(0.0, crickets(0.6))]),
        Shot(ka_genius, "J11", "kapa", "Пузя, ты гений! Выжимай!", lead=0.1, tail=0.15, sfx=[(0.1, chime())], music="play"),
        Shot(squeeze, dur=2.3, sfx=[(0.0, squish(3, 0.5)), (0.25, pour(1.3)), (1.5, gliss()), (1.55, chime())]),
        Shot(besties, "J12", "kapa", "Я выбираю Пузю. Она моя лучшая подружка!", tail=0.35, music="romance"),
        Shot(friendzone, "J13", "tosha", "Мы что… во френдзоне?", lead=0.2, tail=0.3, sfx=[(0.0, tone_sweep(400, 180, 0.7, 0.2))], music="none"),
        Shot(pal_welcome, "J14", "palych", "Добро пожаловать.", lead=0.25, tail=0.9, sub_pos="top", sfx=[(1.0, pop(600))]),
    ]
    build_episode("kuhonnaya_banda_novenkaya2", shots, "Кого позвать на кухню следующим?", {0: "#FF4F81", 4: "#FF4F81"}, end)


# ================================================================ СЕРИЯ «КОФЕИН» (18.12.2026): Пузя выпила эспрессо Капы
def squeak(n=6, gap=0.22):
    """скрип губки по металлу: «шррк-шррк»"""
    out = np.zeros(int(SR * (n * gap + 0.3)), np.float32)
    for i in range(n):
        c = tone_sweep(1700 + 300 * (i % 2), 2600 + 300 * (i % 2), 0.16, 0.12)
        nz = np.random.RandomState(20 + i).randn(len(c)).astype(np.float32) * 0.05 * np.hanning(len(c)).astype(np.float32)
        st = int(i * gap * SR)
        out[st:st + len(c)] += c + nz
    return out


def bubbles_sfx(n=8, gap=0.12, f0=500):
    out = np.zeros(int(SR * (n * gap + 0.3)), np.float32)
    rs = np.random.RandomState(31)
    for i in range(n):
        c = tone_sweep(f0 * rs.uniform(0.8, 1.4), f0 * 2.4, 0.07, 0.16)
        st = int(i * gap * SR)
        out[st:st + len(c)] += c
    return out


def jitter_sfx(dur=1.0):
    """нервная дрожь: быстрый тремолирующий писк"""
    t = np.arange(int(SR * dur)) / SR
    s = np.sin(2 * np.pi * (900 + 80 * np.sin(2 * np.pi * 23 * t)) * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * t)))
    return (s * 0.06 * np.minimum(1, (dur - t) / 0.1)).astype(np.float32)


def yawn():
    return tone_sweep(420, 220, 0.9, 0.12)


def kofein():
    import anim
    anim.FX.update(anim.FX_DEFAULT)
    anim.FX["puzya"] = 1.17          # Пузя на кофеине — тараторит
    NIGHT["kuhonnaya_banda_kofein"] = True
    K_, T_, KA, P_ = 120, 390, 690, 960
    SL = dict(eyes="half", brows="flat", mouth="line")

    def hyper(st, ph=0.0):
        """выражение Пузи на кофеине: глаза-спирали крутятся"""
        return dict(eyes="spiral", brows="arch", mouth="open" if st["talk"] else "smile", look=(st["t"] * 720 + ph, 0))

    def jit(st, a=7):
        return math.sin(st["t"] * 90) * a

    def speed_lines(x, y, st, n=6, ln=160):
        s = ""
        for i in range(n):
            yy = y - 160 + i * 60 + 10 * math.sin(st["t"] * 30 + i)
            s += f'<line x1="{x-150-ln}" y1="{yy:.0f}" x2="{x-150}" y2="{yy:.0f}" stroke="{OUT}" stroke-width="8" stroke-linecap="round" opacity="0.6"/>'
        return s

    def foam(cx, cy, st, n=10, spread=160, rise=520, seed=0):
        s = ""
        for i in range(n):
            ph = (st["t"] * 0.9 + i / n) % 1
            x = cx + math.sin(i * 2.3 + seed) * spread * (0.3 + ph)
            y = cy - ph * rise
            r = 14 + (i % 4) * 9
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" stroke="#7FB2DB" stroke-width="6" opacity="{min(1, (1 - ph) * 2.5):.2f}"/>'
        return s

    def all4(k, t, ka, p, kdy=0, tdy=0, kady=0, pdy=0, px=None, ksteam=0, tshine=False, toast=-150, kasteam=1):
        return kitchen(True) + kipish(K_, CY, k, kdy, ksteam) + tosha(T_, CY, t, tdy, shine=tshine, toast_up=toast) \
            + kapa(KA, CY, ka, kady, steam=kasteam) + puzya(P_ if px is None else px, CY, p, pdy, coffee=1.0)

    # 1. ХУК: сверхкрупно кофейная Пузя, дрожит, глаза-спирали
    def hook(st):
        z = 3.1 - 0.5 * ease(st["t"] / 0.5)
        w = kitchen(True) + kapa(KA, CY, dict(eyes="wide", brows="worried", mouth="o", look=(1, 0), sweat=True)) \
            + puzya(P_, CY, hyper(st), -abs(math.sin(st["t"] * 24)) * 10, coffee=1.0)
        w += foam(P_, CY - 230, st, 5, 80, 300)
        out = f'<g transform="translate({jit(st, 9):.1f},0)">' + camera(w, P_ - 70, CY - 120, z, ay=1150) + '</g>'
        out += title("ПУЗЯ НА КОФЕИНЕ?!", 1700, 80, "#8D5B3E", -6, 0.6 + 0.4 * min(1, st["t"] / 0.15) + 0.05 * math.sin(st["t"] * 12))
        return out

    # 2. Тоша сонный
    def t_sleepy(st):
        w = all4(dict(eyes="closed", mouth="whistle"), talkm(st, blink(st, dict(eyes="half", brows="worried", mouth="frown", look=(1, 0)))),
                 dict(eyes="half", brows="worried", mouth="lsmile", look=(1, 0)), hyper(st), pdy=-abs(math.sin(st["t"] * 24)) * 8, tdy=bob(st, 6))
        w += zzz(K_ + 60, CY - 380, 0.7)
        return cam(w, T_ + 20, 2.1, st, 0.05)

    # 3. Капа виновата: пустая чашка «x2»
    def ka_guilty(st):
        ex = blink(st, dict(eyes="half", brows="worried", mouth="lsmile", look=(1, 0), sweat=True))
        if st["talk"]:
            ex = dict(ex, mouth="lopen")
        w = all4(dict(eyes="closed", mouth="whistle"), dict(SL, look=(1, 0)), ex, hyper(st), kady=bob(st, 6), pdy=-abs(math.sin(st["t"] * 24)) * 8)
        w += sfx(KA - 10, CY - 520, "ЭСПРЕССО ×2", "#8D5B3E", 62, -6)
        return cam(w, (KA + P_) / 2 - 40, 1.75, st, 0.06)

    # 4. Пузя целится в Тошу
    def p_target(st):
        q = ease(st["t"] / 0.6)
        px = P_ - (P_ - 620) * q
        w = all4(dict(eyes="closed", mouth="whistle"), dict(eyes="wide", brows="worried", mouth="o", look=(1, 0), sweat=True),
                 dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), hyper(st), px=px, pdy=-abs(math.sin(st["t"] * 24)) * 14 + bob(st, 6))
        w += speed_lines(px + 150, CY - 60, st) if st["t"] < 0.7 else ""
        return cam(w, (T_ + px) / 2, 1.7, st, 0.05)

    # 5. Немой кадр: «ШРРК-ШРРК!» — Пузя трёт Тошу
    def scrub(st):
        t = st["t"]
        px = T_ + 70 * math.sin(t * 2 * math.pi * 3.5)
        py = CY - 120 - 60 * abs(math.cos(t * 2 * math.pi * 1.75))
        w = kitchen(True) + kipish(K_, CY, dict(eyes="closed", mouth="whistle")) \
            + tosha(T_, CY, dict(eyes="closed", brows="worried", mouth="frown"), shine=t > 0.8, toast_up=-150) \
            + kapa(KA, CY, dict(eyes="wide", brows="arch", mouth="o", look=(-1, 0))) \
            + f'<g transform="rotate({20 * math.sin(t * 22):.1f} {px:.0f} {py - 80:.0f})">' + puzya(px, py, hyper(st), coffee=1.0, s=0.8) + '</g>'
        w += foam(T_, CY - 120, st, 12, 220, 480, 1)
        out = f'<g transform="translate({jit(st, 6):.1f},0)">' + cam(w, T_ + 40, 1.6, st, 0.0) + '</g>'
        out += title("ШРРК-ШРРК!", 520, 130, "#7FB2DB", -6, 1 + 0.07 * math.sin(t * 25))
        return out

    # 6. Тоша ослепительно блестит
    def t_shiny(st):
        t = st["t"]
        w = kitchen(True) + light_rays(T_, CY - 120, t * 2, 18, 140, 1100, "#FFFFFF", 0.55)
        w += kipish(K_, CY, dict(eyes="closed", brows="worried", mouth="frown")) \
            + tosha(T_, CY, talkm(st, dict(eyes="closed", brows="worried", mouth="frown")), bob(st, 6), shine=True, toast_up=-150) \
            + kapa(KA, CY, dict(eyes="closed", brows="worried", mouth="lsmile")) + puzya(620, CY, hyper(st), -abs(math.sin(t * 24)) * 10, coffee=1.0)
        w += sparkle(T_ - 170, CY - 330, 40 + 8 * math.sin(t * 9)) + sparkle(T_ + 180, CY - 280, 30) + sparkle(T_ + 40, CY - 420, 22)
        return cam(w, T_ + 40, 1.9, st, 0.05)

    # 7. Кипиш пятится: «Не трогай меня!»
    def k_back(st):
        t = st["t"]
        w = all4(talkm(st, dict(eyes="open", brows="angry", mouth="frown", vein=True, look=(1, 0))), dict(eyes="closed", brows="worried", mouth="frown"),
                 dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), hyper(st), kdy=bob(st, 14), px=K_ + 330 - 40 * ease(t / 1.2),
                 pdy=-abs(math.sin(t * 24)) * 12, ksteam=3, tshine=True)
        return cam(w, K_ + 160, 1.8, st, 0.06)

    # 8. Немой кадр: Пузя прыгает в Кипиша — «БУЛЬ-БУЛЬ!», пена из носика и из-под крышки
    def k_foam(st):
        t = st["t"]
        q = min(1, t / 0.4)
        px = K_ + 290 - 290 * q
        py = CY - 200 * q - 260 * math.sin(math.pi * q)
        w = kitchen(True) + tosha(T_, CY, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), shine=True, toast_up=-150)
        sh = math.sin(t * 60) * 8 * (t > 0.4)
        w += f'<g transform="translate({sh:.1f},0)">' + kipish(K_, CY, dict(eyes="wide", brows="worried", mouth="o"), -abs(math.sin(t * 20)) * 10 * (t > 0.4)) + '</g>'
        if t < 0.45:
            w += puzya(px, py, hyper(st), s=0.7, coffee=1.0)
        else:
            w += foam(K_ - 170, CY - 190, st, 10, 90, 520, 2) + foam(K_, CY - 200, st, 8, 110, 480, 5)
        out = cam(w, K_ + 120, 1.55, st, 0.0)
        if t > 0.45:
            out += title("БУЛЬ-БУЛЬ!", 520, 130, "#7FB2DB", 6, 1 + 0.07 * math.sin(t * 25))
        return out

    # 9. Кипиш весь в пене, Пузя выпрыгивает
    def k_inside(st):
        t = st["t"]
        ex = talkm(st, dict(eyes="wide", brows="worried", mouth="wavy", look=(0, 0)), "o")
        w = all4(ex, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), dict(eyes="wide", brows="arch", mouth="o", look=(-1, 0)),
                 hyper(st), px=K_ + 300, pdy=-abs(math.sin(t * 24)) * 12, tshine=True)
        w += foam(K_ - 170, CY - 190, st, 8, 80, 500, 2) + foam(K_, CY - 200, st, 6, 90, 420, 5)
        return cam(w, K_ + 120, 2.0, st, 0.05)

    # 10. План Тоши: тост выпрыгивает
    def t_plan(st):
        up = -150 + 230 * ease(st["t"] / 0.25) if st["t"] < 0.6 else 80 - 230 * ease((st["t"] - 0.6) / 0.3)
        w = all4(dict(eyes="half", brows="worried", mouth="wavy", look=(1, 0)), talkm(st, blink(st, dict(eyes="half", brows="smug", mouth="smirk"))),
                 dict(eyes="half", brows="arch", mouth="lsmile", look=(-1, 0)), hyper(st), px=P_, tdy=bob(st, 8), tshine=True, toast=max(-150, up),
                 pdy=-abs(math.sin(st["t"] * 24)) * 10)
        w += foam(K_ - 170, CY - 190, st, 4, 60, 380, 2)
        return cam(w, T_ + 30, 2.0, st, 0.05)

    # 11. Кипиш кричит Палычу
    def k_shout(st):
        w = all4(talkm(st, dict(eyes="open", brows="angry", mouth="frown", look=(1, -0.4))), dict(SL, look=(-1, 0)),
                 dict(eyes="open", brows="arch", mouth="lsmile", look=(-1, 0)), hyper(st), kdy=bob(st, 16), pdy=-abs(math.sin(st["t"] * 24)) * 10, tshine=True)
        return cam(w, K_ + 140, 2.0, st, 0.06)

    # 12. Палыч рассказывает самую скучную историю
    def pal_story(st):
        e = blink(st, dict(eyes="half", brows="arch", mouth="line", look=(-0.5, 0.3)), 4.0)
        r = floor_room(True) + palych(*FR, talkm(st, e))
        if st["t"] > 0.6:
            r += sfx(FR[0] + 520, FR[1] + 120, "♪ скука ♪", "#BFE0F3", 56, 8)
        return camera(r, 540, 700, 1.1 + 0.25 * ease(st["p"]), ay=900)

    # 13. Немой кадр: все засыпают по очереди, Пузя — первой
    def domino(st):
        t = st["t"]
        a = [t > 0.15, t > 0.75, t > 1.2, t > 1.6]   # Пузя, Капа, Тоша, Кипиш
        Z = dict(eyes="closed", mouth="snore")
        p_ex = Z if a[0] else dict(eyes="half", brows="flat", mouth="o")
        rot = -24 * ease((t - 0.15) / 0.35) if a[0] else 0
        w = kitchen(True) + kipish(K_, CY, Z if a[3] else dict(eyes="half", brows="flat", mouth="line")) \
            + tosha(T_, CY, Z if a[2] else dict(eyes="half", brows="flat", mouth="line"), shine=True, toast_up=-150) \
            + kapa(KA, CY, Z if a[1] else dict(eyes="half", brows="flat", mouth="lsmile"))
        w += f'<g transform="rotate({rot:.1f} {P_-120} {CY})">' + puzya(P_, CY, p_ex, coffee=1.0) + '</g>'
        for i, (on, x) in enumerate(zip(a, (P_ + 40, KA + 40, T_ + 40, K_ + 40))):
            if on:
                w += zzz(x, CY - 420 - 10 * math.sin(t * 3 + i), 0.75)
        return cam(w, 540, 1.0 + 0.05 * ease(st["p"]), st, 0.0) + title("ХР-Р-Р…", 520, 120, "#BFE0F3", -5, 1 + 0.05 * math.sin(t * 6))

    # 14. Палыч доволен — и засыпает сам
    def pal_works(st):
        e = blink(st, dict(eyes="half", brows="arch", mouth="smirk"))
        if st["t"] > st_len["E11"] + 0.25:
            e = dict(eyes="closed", brows="arch", mouth="snore")
        r = floor_room(True) + palych(*FR, talkm(st, e))
        if st["t"] > st_len["E11"] + 0.4:
            r += zzz(FR[0] + 480, FR[1] + 160, 1.0)
        return camera(r, 540, 650, 1.25 + 0.1 * ease(st["p"]), ay=900)

    def end(st):
        Z = dict(eyes="closed", mouth="snore")
        w = kitchen(True) + kipish(K_, CY, Z) + tosha(T_, CY, Z, shine=True, toast_up=-150) + kapa(KA, CY, dict(eyes="closed", mouth="lsmile"))
        w += f'<g transform="rotate(-24 {P_-120} {CY})">' + puzya(P_, CY, Z, coffee=1.0) + '</g>'
        w += zzz(K_ + 40, CY - 420 - 10 * math.sin(st["t"] * 3), 0.7) + zzz(T_ + 40, CY - 420, 0.7) + zzz(P_ + 20, CY - 300, 0.7)
        return cam(w, 540, 1.0, st, 0.03)

    st_len = {}
    E11 = Shot(pal_works, "E11", "palych", "Работает. Каждый раз.", lead=0.2, tail=1.3, sub_pos="top", sfx=[])
    st_len["E11"] = E11.lead + E11.speech
    E11.sfx = [(st_len["E11"] + 0.35, snore(1.2) * 0.8)]

    shots = [
        Shot(hook, "E01", "puzya", "Я не сплю! Я всё помыла! Два раза!", lead=0.05, tail=0.2, sfx=[(0.0, jitter_sfx(2.2)), (0.0, pop(1300))], music="play"),
        Shot(t_sleepy, "E02", "tosha", "Пузя… сейчас три часа ночи.", tail=0.25, sfx=[(0.1, tick()), (0.6, tick())]),
        Shot(ka_guilty, "E03", "kapa", "Ой… она выпила мой двойной эспрессо.", tail=0.25, sfx=[(0.1, chime())]),
        Shot(p_target, "E04", "puzya", "Тоша! Ты грязный! Сейчас отмою!", lead=0.1, tail=0.1, sfx=[(0.0, whoosh())]),
        Shot(scrub, dur=1.7, sfx=[(0.0, squeak(7, 0.22)), (0.6, bubbles_sfx(6))]),
        Shot(t_shiny, "E05", "tosha", "Я слишком блестящий. Я ничего не вижу.", tail=0.25, sfx=[(0.0, chime()), (0.3, gliss())]),
        Shot(k_back, "E06", "kipish", "Не трогай меня! Я и так закипаю!", tail=0.1, sfx=[(0.2, whistle(1.2) * 0.5)]),
        Shot(k_foam, dur=1.5, sfx=[(0.0, boing()), (0.4, bubbles_sfx(10, 0.1, 350)), (0.45, bang() * 0.4)], music="none"),
        Shot(t_plan, "E08", "tosha", "Спокойно. У меня план. Её надо усыпить.", tail=0.2, sfx=[(0.05, ding())], music="play"),
        Shot(k_shout, "E09", "kipish", "Палыч! Расскажи что-нибудь скучное!", tail=0.15),
        Shot(pal_story, "E10", "palych", "В девяносто восьмом году… я заморозил пельмени.", lead=0.25, tail=0.5, sub_pos="top", sfx=[(0.0, crickets(1.4))], music="none"),
        Shot(domino, dur=2.2, sfx=[(0.1, yawn()), (0.3, snore(2.1) * 0.7)]),
        E11,
    ]
    build_episode("kuhonnaya_banda_kofein", shots, "А что вас усыпляет быстрее всего?", {2: COL["palych"], 4: COL["palych"]}, end)



# ================================================================ СЕРИЯ «ПОКА ХОЗЯИН СПИТ» (ночная вечеринка → «Замри!»)
def thump(vol=0.55):
    t = np.arange(int(SR * 0.3)) / SR
    return (np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t * 14) * vol).astype(np.float32)


def steps(n=3, gap=0.42):
    out = np.zeros(int(SR * (gap * n + 0.4)), np.float32)
    for i in range(n):
        c = thump(0.4 + 0.15 * i)
        st = int(SR * i * gap)
        out[st:st + len(c)] += c
    return out


def boom():
    t = np.arange(int(SR * 0.9)) / SR
    f = 110 * np.exp(-t * 3) + 40
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5) * 0.6).astype(np.float32)


def crunch(n=3, gap=0.16):
    rs = np.random.RandomState(9)
    out = np.zeros(int(SR * (gap * n + 0.3)), np.float32)
    for i in range(n):
        k = int(SR * 0.09)
        e = np.exp(-np.linspace(0, 7, k))
        c = (rs.randn(k) * e * 0.35).astype(np.float32)
        st = int(SR * i * gap)
        out[st:st + k] += c
    return out


def record_scratch():
    t = np.arange(int(SR * 0.35)) / SR
    f = 900 * np.exp(-t * 6) + 120
    n = np.random.RandomState(6).randn(len(t)) * 0.25
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + n) * np.exp(-t * 4) * 0.45).astype(np.float32)


def disco_ball(x, y, t, r=58):
    s = f'<line x1="{x}" y1="0" x2="{x}" y2="{y-r}" stroke="{OUT}" stroke-width="6"/>'
    s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#B8C4CE" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    for i in range(-3, 4):
        yy = y + i * r / 4
        hw = math.sqrt(max(0, r * r - (yy - y) ** 2))
        s += f'<line x1="{x-hw:.0f}" y1="{yy:.0f}" x2="{x+hw:.0f}" y2="{yy:.0f}" stroke="#7D8A96" stroke-width="3"/>'
    for i in range(6):
        a = (i / 6 + t * 0.35) % 1
        xx = x + r * math.sin((a - 0.5) * math.pi) * 0.95
        s += f'<line x1="{xx:.0f}" y1="{y-r*0.95:.0f}" x2="{xx:.0f}" y2="{y+r*0.95:.0f}" stroke="#7D8A96" stroke-width="3"/>'
    for i in range(4):
        a = t * 3 + i * 1.7
        s += sparkle(x + r * 0.6 * math.cos(a), y + r * 0.5 * math.sin(a * 1.3), 12 + 6 * abs(math.sin(a * 2)))
    return s


def disco_light(t, x=540, y=210):
    s = ""
    cols = ("#FF4F81", "#FFD43B", "#4FC3F7", "#7CFF6B", "#B388FF")
    for i in range(5):
        a = math.sin(t * 1.6 + i * 1.3) * 0.75 + (i - 2) * 0.32
        ln, wd = 1500, 0.16
        x1, y1 = x + ln * math.sin(a - wd), y + ln * math.cos(a - wd)
        x2, y2 = x + ln * math.sin(a + wd), y + ln * math.cos(a + wd)
        s += f'<polygon points="{x},{y} {x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f}" fill="{cols[i]}" opacity="0.22"/>'
    return s


def host_hand(x, y, rot=0, grab=0.0):
    """рука хозяина в полосатой пижаме, тянется сверху; (x, y) — кончики пальцев"""
    g = f'<g transform="translate({x},{y}) rotate({rot})">'
    g += f'<rect x="-62" y="-1400" width="124" height="1290" rx="40" fill="#5B7FC4" stroke="{OUT}" stroke-width="{LW}"/>'
    for yy in range(-1360, -140, 70):
        g += f'<rect x="-54" y="{yy}" width="108" height="26" fill="#9DB8E8"/>'
    g += f'<rect x="-70" y="-160" width="140" height="44" rx="16" fill="#3F5FA0" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    g += f'<ellipse cx="0" cy="-70" rx="74" ry="62" fill="#F2C29B" stroke="{OUT}" stroke-width="{LW}"/>'
    fl = 70 * (1 - 0.55 * grab)
    for i, fx in enumerate((-45, -15, 15, 45)):
        g += f'<rect x="{fx-14}" y="-40" width="28" height="{fl + (8 if i in (1, 2) else 0):.0f}" rx="14" fill="#F2C29B" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    g += f'<path d="M62,-80 Q110,-60 {100 - 40*grab:.0f},-10" fill="none" stroke="{OUT}" stroke-width="40" stroke-linecap="round"/>'
    g += f'<path d="M62,-80 Q110,-60 {100 - 40*grab:.0f},-10" fill="none" stroke="#F2C29B" stroke-width="22" stroke-linecap="round"/>'
    return g + '</g>'


def nochnaya():
    import anim
    anim.FX.update({"kipish": 1.06, "tosha": 1.0, "puzya": 1.03, "palych": 0.97, "kapa": 1.0})
    NAME = "kuhonnaya_banda_poka_hozyain_spit"
    NIGHT[NAME] = True
    K_, T_, KA, P_ = 150, 420, 700, 960

    def dance(st, ph, amp=24):
        return -abs(math.sin(st["t"] * 7.5 + ph)) * amp

    def sway(st, ph, a=7):
        return math.sin(st["t"] * 7.5 / 2 + ph) * a

    def rot(content, ang, cx, cy):
        return f'<g transform="rotate({ang:.1f} {cx} {cy})">{content}</g>'

    def party_bg(st, night=True):
        return kitchen(night) + disco_light(st["t"]) + disco_ball(540, 210, st["t"])

    def flying_toasts(st, t0=0.0, n=4):
        s = ""
        for i in range(n):
            q = (st["t"] - t0 - i * 0.28) / 1.1
            if 0 <= q <= 1:
                x = T_ - 40 + (i - 1.5) * 190 * q
                y = CY - 330 - 700 * q + 760 * q * q
                s += f'<g transform="rotate({q*540*(1 if i%2 else -1):.0f} {x+40:.0f} {y+70:.0f})">' + toast_slice(x, y, 80, 140) + '</g>'
        return s

    def foam(cx, cy, st, n=10, spread=220, rise=700, seed=0):
        s = ""
        for i in range(n):
            ph = (st["t"] * 0.8 + i / n) % 1
            x = cx + math.sin(i * 2.3 + seed) * spread * (0.3 + ph)
            y = cy - ph * rise
            r = 16 + (i % 4) * 11
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" stroke="#7FB2DB" stroke-width="6" opacity="{min(1, (1 - ph) * 2.5):.2f}"/>'
        return s

    HAPPY = dict(eyes="happy", brows="arch", mouth="smile")

    def gang(st, k=None, t=None, ka=None, p=None, toast=-150, ksteam=0, kasteam=0):
        return kipish(K_, CY, k or HAPPY, dance(st, 0), ksteam) + tosha(T_, CY, t or HAPPY, dance(st, 1.2), toast_up=toast) \
            + kapa(KA, CY, ka or dict(eyes="wink", mouth="lsmile"), dance(st, 2.1), steam=kasteam) + puzya(P_, CY, p or HAPPY, dance(st, 0.6))

    # 1. ХУК: сверхкрупно Кипиш-диджей → отъезд на всю вечеринку
    def hook(st):
        t = st["t"]
        loud = t > 1.25
        k = talkm(st, dict(eyes="wide" if not loud else "happy", brows="arch", mouth="whistle" if t < 0.2 else "smile"))
        w = party_bg(st) + gang(st, k=k, ksteam=3 if loud else 0)
        z = 2.6 - 1.55 * ease((t - 1.15) / 0.5)
        out = camera(w, K_ + 120 + 300 * ease((t - 1.15) / 0.5), CY - 140, z, ay=1250)
        if loud:
            out = f'<g transform="translate({math.sin(t*70)*6*(t<1.6):.1f},0)">' + out + '</g>'
            out += title("ВЕЧЕРИНКА!", 1720, 120, "#FFD43B", -6, 1 + 0.08 * math.sin(t * 16))
        else:
            out += title("КОГДА ХОЗЯИН УСНУЛ…", 1720, 74, "#BFE0F3", -4, 1)
        return out

    # 2. Тоша стреляет тостами
    def t_toasts(st):
        t = st["t"]
        up = -150 + 260 * ease(t / 0.15) if t < 0.35 else -150
        w = party_bg(st) + gang(st, t=talkm(st, dict(eyes="wink", brows="smug", mouth="smirk")), toast=up)
        w += flying_toasts(st, 0.1)
        return cam(w, T_ + 60, 1.45, st, 0.06)

    # 3. Пузя — пенная вечеринка
    def p_foam(st):
        t = st["t"]
        w = party_bg(st) + gang(st, p=talkm(st, dict(eyes="happy", brows="arch", mouth="smile")))
        w += foam(P_ - 40, CY - 220, st, 12, 260, 900) + foam(T_ + 120, CY - 200, st, 8, 300, 800, 3)
        return cam(w, P_ - 140, 1.5, st, 0.06)

    # 4. Капа раздаёт эспрессо: чашки едут по столешнице
    def ka_espresso(st):
        t = st["t"]
        ka = talkm(st, blink(st, dict(eyes="wink", brows="arch", mouth="lsmile")), "lopen")
        w = party_bg(st) + gang(st, ka=ka, kasteam=3)
        for i, (tx, d) in enumerate(((K_ + 150, 0.3), (T_ + 150, 0.6), (P_ - 150, 0.9))):
            q = ease((t - d) / 0.5)
            x = KA + (tx - KA) * q
            w += f'<g transform="translate({x:.0f},{CY-4})"><path d="M-30,-60 L30,-60 L25,-6 Q23,0 18,0 L-18,0 Q-23,0 -25,-6 Z" fill="#fff" stroke="{OUT}" stroke-width="5"/>' \
                 f'<ellipse cx="0" cy="-58" rx="26" ry="6" fill="#6D4C41"/></g>'
        w += float_hearts(KA, CY - 470, t, 3, 90, 2)
        return cam(w, KA - 60, 1.4, st, 0.05)

    # 5. Немой: шаги в коридоре — все застыли посреди танца
    def footsteps(st):
        t = st["t"]
        Wd = dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0), sweat=True)
        w = party_bg(st) + kipish(K_, CY, Wd) + tosha(T_, CY, Wd, toast_up=-150) + kapa(KA, CY, Wd) + puzya(P_, CY, Wd)
        out = cam(w, 540, 1.0, st, 0.04)
        for i in range(3):
            if t > 0.1 + i * 0.42:
                out += sfx(230 + i * 300, 640 + (i % 2) * 90, "ТОП", "#fff", 74 + i * 16, -10 + i * 8)
        return out

    # 6. ЩЁЛК — свет! Все «замерли» в нелепых позах
    FREEZE_K = dict(eyes="closed", brows="none", mouth="line")

    def frozen(st, k_ex=None, t_ex=None, ka_ex=None, p_ex=None, toast_on_k=True):
        w = kitchen(False)
        w += rot(kipish(K_, CY, k_ex or dict(eyes="oneopen", brows="none", mouth="line", look=(1, 0))), -12, K_, CY)
        if toast_on_k:
            w += rot(toast_slice(K_ - 34, CY - 370, 80, 140), 18, K_, CY - 240)
        w += rot(tosha(T_, CY, t_ex or FREEZE_K, toast_up=-150), 180, T_, CY - 108)
        w += kapa(KA, CY, ka_ex or dict(eyes="closed", mouth="lsmile"))
        w += rot(puzya(KA + 20, CY - 462, p_ex or dict(eyes="closed", mouth="wavy"), s=0.75), 14, KA, CY - 462)
        return w

    def freeze(st):
        st["noTint"] = True
        t = st["t"]
        out = cam(frozen(st), 540, 1.0, st, 0.03)
        out += title("ЗАМРИ!", 560, 150, "#FFD43B", -6, 1 + 0.25 * max(0, 1 - t / 0.2))
        return out

    # 7. Немой: рука хозяина снимает тост с Кипиша и съедает его
    def hand(st):
        st["noTint"] = True
        t = st["t"]
        tipY = CY - 330
        if t < 0.6:
            y = -60 + (tipY + 60) * ease(t / 0.6)
            grab = 0
        elif t < 0.85:
            y, grab = tipY, ease((t - 0.6) / 0.2)
        else:
            y, grab = tipY - 1500 * ease((t - 0.85) / 0.7), 1
        has_toast = t < 0.7
        w = frozen(st, toast_on_k=has_toast)
        if not has_toast:
            w += f'<g transform="translate({K_+40},{y+20})">' + rot(toast_slice(-40, -70, 80, 140), 18, 0, 0) + '</g>'
        w += host_hand(K_ + 40, y, 0, grab)
        out = cam(w, 540, 1.0, st, 0.0)
        if t > 1.35:
            out += title("ХРУМ!", 620, 140, "#F3D9A4", 6, 1 + 0.06 * math.sin(t * 20))
        if t > 2.1 - 0.25:
            out += f'<rect width="{W}" height="{H}" fill="#000" opacity="0.55"/>'
        return out

    # 8. Свет погас — Кипиш (шёпотом)
    def k_phew(st):
        e = talkm(st, dict(eyes="half", brows="worried", mouth="line", sweat=True, look=(1, 0)), "whisper")
        w = kitchen(True) + rot(kipish(K_, CY, e), -12 + 10 * ease(st["t"] / 0.8), K_, CY) \
            + rot(tosha(T_, CY, FREEZE_K, toast_up=-150), 180, T_, CY - 108) + kapa(KA, CY, dict(eyes="half", mouth="lsmile")) \
            + rot(puzya(KA + 20, CY - 462, dict(eyes="half", brows="worried", mouth="wavy"), s=0.75), 14, KA, CY - 462)
        return cam(w, K_ + 140, 2.0, st, 0.05)

    # 9. Тоша — вверх ногами — «он ничего не заметил»
    def t_calm(st):
        e = talkm(st, blink(st, dict(eyes="half", brows="smug", mouth="smirk")), "whisper")
        w = kitchen(True) + kipish(K_, CY, dict(eyes="half", brows="worried", mouth="line", look=(1, 0))) \
            + rot(tosha(T_, CY, e, toast_up=-150), 180, T_, CY - 108) + kapa(KA, CY, dict(eyes="half", mouth="lsmile", look=(-1, 0))) \
            + rot(puzya(KA + 20, CY - 462, dict(eyes="half", mouth="smile", look=(-1, 0)), s=0.75), 14, KA, CY - 462)
        w += sfx(T_ + 10, CY + 60, "(вверх ногами)", "#BFE0F3", 40, 0)
        return cam(w, T_ + 40, 1.9, st, 0.05)

    # 10. Палыч — главный твист
    def pal(st):
        e = blink(st, dict(eyes="half", brows="arch", mouth="line", look=(-0.6, 0.2)), 4.0)
        r = floor_room(True) + palych(*FR, talkm(st, e))
        return camera(r, 540, 700, 1.15 + 0.3 * ease(st["p"]), ay=900)

    # 11. «ЧТО?!» — все подпрыгивают
    def what(st):
        t = st["t"]
        jump = -160 * math.sin(math.pi * min(1, t / 0.5))
        Wd = dict(eyes="wide", brows="worried", mouth="open", sweat=True)
        w = kitchen(True) + kipish(K_, CY, Wd, jump, 3) + tosha(T_, CY, Wd, jump * 0.9, toast_up=200) \
            + kapa(KA, CY, Wd, jump * 0.8) + puzya(P_, CY, Wd, jump * 1.1)
        out = f'<g transform="translate({math.sin(t*80)*10*(t<0.6):.1f},{math.cos(t*70)*6*(t<0.6):.1f})">' + cam(w, 540, 1.0, st, 0.0) + '</g>'
        out += title("ЧТО?!", 560, 190, "#E04A3A", -6, 1 + 0.2 * max(0, 1 - t / 0.25))
        return out

    # 12. Экран телефона: видео «Моя кухня ночью», просмотры летят к миллиону
    def phone_shot(st):
        t = st["t"]
        out = f'<g opacity="0.35">' + cam(kitchen(True), 540, 1.0, st, 0.0) + '</g>'
        out += f'<rect width="{W}" height="{H}" fill="#0B1030" opacity="0.5"/>'
        out += phone(540, 1880, 680, 1330, 0, stand=False, screen="#FFFFFF")
        # превью ролика — мини-кухня с «замершей» бандой
        cx0, cy0, sw, sh = 540 - 314, 545, 628, 520
        out += f'<clipPath id="pv"><rect x="{cx0}" y="{cy0}" width="{sw}" height="{sh}" rx="16"/></clipPath>'
        mini = frozen(st)
        out += f'<g clip-path="url(#pv)"><g transform="translate({cx0 - 0.62*40},{cy0 - 0.62*1060}) scale(0.62)">{mini}</g>'
        out += f'<rect x="{cx0}" y="{cy0}" width="{sw}" height="{sh}" fill="#0B1030" opacity="0.25"/></g>'
        out += f'<circle cx="540" cy="{cy0+sh/2}" r="62" fill="#fff" opacity="0.9" stroke="{OUT}" stroke-width="6"/><polygon points="520,{cy0+sh/2-32} 572,{cy0+sh/2} 520,{cy0+sh/2+32}" fill="{OUT}"/>'
        out += f'<text x="{cx0+10}" y="{cy0+sh+80}" font-family="{SUBFONT}" font-weight="800" font-size="54" fill="{OUT}">Моя кухня ночью…</text>'
        views = int(1000000 * ease(min(1, t / 2.0)))
        out += f'<text x="{cx0+10}" y="{cy0+sh+160}" font-family="{SUBFONT}" font-weight="800" font-size="76" fill="#E04A3A">{views:,}</text>'.replace(",", " ")
        out += f'<text x="{cx0+10}" y="{cy0+sh+215}" font-family="{SUBFONT}" font-weight="700" font-size="40" fill="#6B7780">просмотров</text>'
        likes = int(250 * ease(min(1, t / 2.0)))
        out += heart(cx0 + 60, cy0 + sh + 300, 0.9 + 0.1 * math.sin(t * 9)) + f'<text x="{cx0+120}" y="{cy0+sh+320}" font-family="{SUBFONT}" font-weight="800" font-size="54" fill="{OUT}">{likes}K</text>'
        if t > 2.0:
            out += title("1 000 000!", 1700, 120, "#FFD43B", -6, 1 + 0.08 * math.sin(t * 14))
        return out

    # 13. Капа прихорашивается
    def ka_pose(st):
        t = st["t"]
        e = talkm(st, dict(eyes="heart", brows="arch", mouth="lkiss"), "lopen")
        Dd = dict(eyes="half", brows="flat", mouth="line", look=(1, 0))
        w = kitchen(True) + light_rays(KA, CY - 250, t, 14, 160, 900, "#FFB3C8", 0.3)
        w += kipish(K_, CY, Dd) + tosha(T_, CY, Dd, toast_up=-150) + kapa(KA, CY, e, bob(st, 6)) + puzya(P_, CY, dict(Dd, look=(-1, 0)))
        w += float_hearts(KA, CY - 480, t, 4, 110, 5)
        return cam(w, KA - 40, 1.7, st, 0.06)

    # 14. Кипиш ЗАКИПАЕТ
    def k_boil(st):
        t = st["t"]
        e = talkm(st, dict(eyes="open", brows="angry", mouth="frown", vein=True))
        w = kitchen(True) + kipish(K_, CY, e, bob(st, 14), 5) + tosha(T_, CY, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), toast_up=-150) \
            + kapa(KA, CY, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0))) + puzya(P_, CY, dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)))
        sh = math.sin(t * 60) * 9 * (t > 0.5)
        return f'<g transform="translate({sh:.1f},0)">' + cam(w, K_ + 150, 2.1, st, 0.1) + '</g>'

    # финал: снова вечеринка (зацикливается с началом)
    def end(st):
        w = party_bg(st) + gang(st, ksteam=2)
        return cam(w, 540, 1.0, st, 0.02)

    FX_ = dict(lead=0.1, tail=0.2)
    shots = [
        Shot(hook, "L01", "kipish", "Хозяин уснул! ВЕЧЕРИНКА!", lead=0.05, tail=0.35, sfx=[(0.0, whistle(0.5) * 0.6), (1.3, boom())], music="play"),
        Shot(t_toasts, "L02", "tosha", "Тосты — в зал!", tail=0.55, sfx=[(0.1, boing()), (0.4, pop(700)), (0.7, pop(900))]),
        Shot(p_foam, "L03", "puzya", "Пенная вечеринка! Уи-и-и!", **FX_, sfx=[(0.2, bubbles_sfx(14, 0.15))]),
        Shot(ka_espresso, "L04", "kapa", "Эспрессо всем! За счёт заведения!", **FX_, sfx=[(0.3, whoosh()), (0.6, whoosh()), (0.9, whoosh())]),
        Shot(footsteps, dur=1.45, sfx=[(0.0, record_scratch()), (0.1, steps(3))], music="none"),
        Shot(freeze, dur=1.5, sfx=[(0.0, click(0.9)), (0.25, crickets(1.25))]),
        Shot(hand, dur=2.1, sfx=[(0.0, whoosh(0.5)), (0.65, pop(400)), (0.9, whoosh(0.5)), (1.35, crunch()), (2.0, click(0.8))]),
        Shot(k_phew, "L05", "kipish", "Фух… пронесло.", lead=0.2, tail=0.15),
        Shot(t_calm, "L06", "tosha", "Спокойно. Он ничего не заметил.", tail=0.25),
        Shot(pal, "L07", "palych", "Он всё снял. На телефон.", lead=0.25, tail=0.35, music="drama"),
        Shot(what, "L08", "kipish", "ЧТО?!", lead=0.05, tail=0.35, sfx=[(0.0, bang() * 0.5)]),
        Shot(phone_shot, "L09", "puzya", "Ой… Мы что, теперь знаменитости?", lead=0.45, tail=0.3, sfx=[(0.0, ding()), (0.2, gliss())], music="play"),
        Shot(ka_pose, "L10", "kapa", "Мальчики… а я там хорошо получилась?", **FX_, sfx=[(0.0, chime())]),
        Shot(k_boil, "L11", "kipish", "Всё. Я ЗАКИПАЮ!", lead=0.1, tail=0.4, sfx=[(0.9, whistle(1.2) * 0.9)]),
    ]
    build_episode(NAME, shots, "А что ваша кухня делает ночью?", {3: COL["kipish"], 5: COL["kapa"]}, end)


# ================================================================ СЕРИЯ «ГУДЗИЛЛА ВЕРНУЛСЯ» (робот-пылесос)
COL["gudzilla"] = "#5E6A75"


def gudzilla(cx, base, mood="angry", s=1.0, mouth=0.0, t=0.0, blush=False, rot=0.0, puff=0.0):
    """Робот-пылесос Гудзилла: тёмная шайба, визор с LED-глазами, щётки по бокам, пасть-заборник снизу.
    mood: angry | heart | spiral | happy | closed; puff — раздутость после «обеда»."""
    sy = 1 + 0.18 * puff
    g = f'<g transform="translate({cx},{base}) rotate({rot:.1f}) scale({s * (1 + 0.08 * puff):.3f},{s * sy:.3f})">'
    g += f'<ellipse cx="0" cy="44" rx="160" ry="22" fill="#000" opacity="0.25"/>'
    # щётки
    for bx in (-125, 125):
        for k in range(3):
            a = t * 18 * (1 if bx > 0 else -1) + k * 2.09
            g += f'<line x1="{bx}" y1="34" x2="{bx + 52*math.cos(a):.0f}" y2="{34 + 14*math.sin(a):.0f}" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
    g += f'<path d="M-150,-70 L-150,0 A150,40 0 0 0 150,0 L150,-70 Z" fill="#3A3F47" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
    g += f'<path d="M-148,-28 A150,40 0 0 0 148,-28" fill="none" stroke="#24282D" stroke-width="18"/>'
    g += f'<ellipse cx="0" cy="-70" rx="150" ry="40" fill="#59616C" stroke="{OUT}" stroke-width="{LW}"/>'
    g += f'<ellipse cx="-40" cy="-80" rx="70" ry="14" fill="#7A838E" opacity="0.7"/>'
    # башенка-датчик с мигалкой
    g += f'<path d="M-42,-78 L-42,-98 A42,14 0 0 1 42,-98 L42,-78 A42,14 0 0 1 -42,-78 Z" fill="#2F3439" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    on = (t * 3) % 1 < 0.5
    g += f'<circle cx="0" cy="-104" r="10" fill="{"#FF3B30" if on else "#7A1E1A"}" stroke="{OUT}" stroke-width="4"/>'
    # визор
    g += f'<rect x="-88" y="-30" width="176" height="44" rx="20" fill="#111418" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    for ex_ in (-42, 42):
        if mood == "angry":
            sgn = 1 if ex_ < 0 else -1
            g += f'<path d="M{ex_-24},{-18 + 8*sgn*(-1)} L{ex_+24},{-18 - 8*sgn*(-1)} L{ex_+20},4 L{ex_-20},4 Z" fill="#FF3B30"/>'
            g += f'<ellipse cx="{ex_}" cy="-7" rx="30" ry="18" fill="#FF3B30" opacity="0.25"/>'
        elif mood == "heart":
            g += f'<path transform="translate({ex_},-6) scale(0.42)" d="M0,30 C-60,-10 -40,-60 0,-30 C40,-60 60,-10 0,30 Z" fill="#FF4F81"/>'
        elif mood == "spiral":
            pts = " ".join(f"{ex_ + 18*i/40*math.cos(i/40*12 + t*20):.1f},{-8 + 14*i/40*math.sin(i/40*12 + t*20):.1f}" for i in range(41))
            g += f'<polyline points="{pts}" fill="none" stroke="#4FC3F7" stroke-width="4"/>'
        elif mood == "happy":
            g += f'<path d="M{ex_-18},-2 Q{ex_},-24 {ex_+18},-2" fill="none" stroke="#4FC3F7" stroke-width="7" stroke-linecap="round"/>'
        else:
            g += f'<line x1="{ex_-18}" y1="-6" x2="{ex_+18}" y2="-6" stroke="#4FC3F7" stroke-width="7" stroke-linecap="round"/>'
    if blush:
        for bx in (-112, 112):
            g += f'<ellipse cx="{bx}" cy="-4" rx="20" ry="10" fill="#FF7A9C" opacity="0.85"/>'
    # пасть-заборник
    g += f'<rect x="-62" y="{22 - 16*mouth:.0f}" width="124" height="{8 + 30*mouth:.0f}" rx="{4 + 10*mouth:.0f}" fill="#0A0B0D" stroke="{OUT}" stroke-width="5"/>'
    return g + '</g>'


def suction(cx, cy, t, n=7, r=320):
    s = ""
    for i in range(n):
        a = math.pi * (0.55 + 0.9 * i / (n - 1))
        ph = (t * 2.2 + i * 0.37) % 1
        rr = r * (1 - ph)
        x1, y1 = cx + rr * math.cos(a) * 1.2, cy - rr * math.sin(a) * 0.6
        x2, y2 = cx + (rr - 70) * math.cos(a) * 1.2, cy - (rr - 70) * math.sin(a) * 0.6
        if rr > 80:
            s += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity="0.7"/>'
    return s


def dust_coat(cx, base, s=1.0, k=1.0, seed=3):
    """Пузя в пыли: серая шуба из комочков"""
    rs = __import__("random").Random(seed)
    g = f'<g transform="translate({cx},{base}) scale({s})">'
    g += f'<rect x="-120" y="-170" width="240" height="170" fill="#8E9499" opacity="{0.72*k:.2f}"/>'
    for i in range(int(26 * k)):
        side = rs.random()
        if side < 0.45:
            x, y = rs.uniform(-130, 160), rs.uniform(-225, -175)
        elif side < 0.6:
            x, y = rs.choice((-125, 155)) + rs.uniform(-8, 8), rs.uniform(-160, -20)
        else:
            x, y = rs.uniform(-120, 160), rs.uniform(-170, -10)
            if -70 < x < 70 and -110 < y < -20:
                continue
        r = rs.uniform(14, 30)
        g += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="#A7ADB2" stroke="{OUT}" stroke-width="4"/>'
    return g + '</g>'


def vacuum_sfx(dur=1.5, vol=0.12):
    t = np.arange(int(SR * dur)) / SR
    n = np.convolve(np.random.RandomState(12).randn(len(t)), np.ones(6) / 6, mode="same")
    hum = np.sin(2 * np.pi * 140 * t) * 0.5 + np.sin(2 * np.pi * 280 * t) * 0.25
    env = np.minimum(1, np.minimum(t / 0.15, (dur - t) / 0.2))
    return ((n * 0.8 + hum) * env * vol).astype(np.float32)


def slurp():
    t = np.arange(int(SR * 0.45)) / SR
    f = 300 + 1400 * t / 0.45
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-((t - 0.3) / 0.15) ** 2) * 0.3).astype(np.float32)


def spit():
    t = np.arange(int(SR * 0.35)) / SR
    f = 1500 * np.exp(-t * 8) + 150
    n = np.random.RandomState(7).randn(len(t)) * 0.3
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + n) * np.exp(-t * 9) * 0.6).astype(np.float32)


def beeps(n=3):
    out = []
    for i in range(n):
        out.append(tone_sweep(1600 + 300 * (i % 2), 1600 + 300 * (i % 2), 0.09, 0.12))
        out.append(np.zeros(int(SR * 0.05), np.float32))
    return np.concatenate(out)


def gudzilla_ep():
    import anim
    anim.FX.update({"kipish": 1.06, "tosha": 1.0, "puzya": 1.03, "palych": 0.97, "kapa": 1.0, "gudzilla": 0.94})
    NAME = "kuhonnaya_banda_gudzilla"
    NIGHT[NAME] = True
    K_, T_, KA, P_ = 150, 420, 700, 960
    GB = CY + 95          # Гудзилла едет по переднему краю столешницы (ближе к зрителю)
    SC = dict(eyes="wide", brows="worried", mouth="o", sweat=True)

    def shake(t, a=8, on=True):
        return f'translate({math.sin(t*70)*a*on:.1f},{math.cos(t*55)*a*0.6*on:.1f})'

    def red_beam(t, x0=1150, y0=GB - 40):
        a = math.sin(t * 2.2) * 0.5
        x1, y1 = x0 - 1500 * math.cos(a - 0.12), y0 - 1500 * math.sin(a - 0.12) * 0.5
        x2, y2 = x0 - 1500 * math.cos(a + 0.12), y0 - 1500 * math.sin(a + 0.12) * 0.5
        return f'<polygon points="{x0},{y0} {x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f}" fill="#FF3B30" opacity="0.18"/>'

    def gang(k=SC, t_=SC, ka=SC, p=SC, toast=-150, pshow=True, kst=0, kdy=0, tdy=0, kady=0, pdy=0, dusty=0.0, px=None):
        s = kipish(K_, CY, k, kdy, kst) + tosha(T_, CY, t_, tdy, toast_up=toast) + kapa(KA, CY, ka, kady)
        if pshow:
            x = P_ if px is None else px
            s += puzya(x, CY, p, pdy)
            if dusty:
                s += dust_coat(x, CY + pdy, 1.0, dusty)
        return s

    # 1. ХУК: темнота, красный луч, все дрожат
    def hook(st):
        t = st["t"]
        loud = t > 1.45
        k = talkm(st, dict(SC, mouth="whisper") if not loud else dict(eyes="wide", brows="worried", mouth="open", sweat=True), "open")
        w = kitchen(True) + red_beam(t) + gang(k=k, kdy=-abs(math.sin(t * 30)) * 4)
        w += gudzilla(1200 - 120 * ease((t - 1.4) / 0.8), GB, "angry", 1.35, 0, t)
        if not loud:
            out = camera(w, K_ + 160, CY - 120, 2.2 - 0.3 * ease(t / 1.4), ay=1250)
            out += title("ОН ВЕРНУЛСЯ…", 1720, 90, "#FF6B5E", -4, 1)
        else:
            out = f'<g transform="{shake(t, 7, t < 2.2)}">' + camera(w, 640, CY - 100, 1.35, ay=1250) + '</g>'
            out += title("ГУДЗИЛЛА!", 1720, 130, "#FF3B30", -6, 1 + 0.08 * math.sin(t * 16))
        return out

    # 2. Немой: Гудзилла заезжает, Тоша от страха выстреливает тост — ШЛЮП!
    def g_enter(st):
        t = st["t"]
        gx = 1250 - 600 * ease(t / 0.9)
        tq = (t - 0.7) / 0.9
        toast_x = T_ - 40 + 380 * ease(tq)
        toast_y = CY - 360 - 300 * math.sin(math.pi * min(1, max(0, tq))) + 380 * max(0, tq - 0.5) * 2
        eaten = t > 1.55
        w = kitchen(True) + red_beam(t) + gang(t_=dict(SC, mouth="open"), toast=110 if 0.7 < t < 0.85 else -150)
        if 0.7 < t and not eaten:
            w += f'<g transform="rotate({tq*500:.0f} {toast_x+40:.0f} {toast_y+70:.0f})">' + toast_slice(toast_x, toast_y, 80, 140) + '</g>'
        mouth = 1.0 if 1.1 < t < 1.7 else 0.2
        if 1.1 < t < 1.7:
            w += suction(gx, GB, t)
        w += gudzilla(gx, GB, "angry", 1.35, mouth, t, puff=0.3 * eaten)
        out = cam(w, 600, 1.35, st, 0.0)
        out += title("ВЖЖЖЖ!", 520, 110, "#BFE0F3", -6, 1) if t < 1.4 else title("ШЛЮП!", 520, 140, "#FFD43B", 6, 1 + 0.2 * max(0, 1 - (t - 1.55) / 0.2))
        return out

    # 3. Тоша грустит: пустые слоты
    def t_sad(st):
        t = st["t"]
        e = talkm(st, blink(st, dict(eyes="half", brows="worried", mouth="frown")))
        w = kitchen(True) + gang(k=dict(SC, look=(1, 0)), t_=e, toast=-150, tdy=bob(st, 5))
        w += gudzilla(650, GB, "happy", 1.35, 0.1, t, puff=0.3)
        return cam(w, T_ + 60, 1.85, st, 0.05)

    # 4. Пузя-героиня
    def p_brave(st):
        t = st["t"]
        e = talkm(st, dict(eyes="open", brows="angry", mouth="smirk"))
        w = kitchen(True) + gang(p=e, px=P_ - 40, pdy=bob(st, 10) - 20 * abs(math.sin(t * 6)))
        w += gudzilla(560, GB, "angry", 1.35, 0.15, t, puff=0.3)
        w += sparkle(P_ + 120, CY - 260, 26 + 6 * math.sin(t * 9))
        return cam(w, P_ - 160, 1.6, st, 0.05)

    # 5. Немой: Пузю засасывает
    def p_suck(st):
        t = st["t"]
        gx = 560
        q = ease((t - 0.3) / 0.7)
        px = (P_ - 40) + (gx - (P_ - 40)) * q
        pyb = CY + (GB + 10 - CY) * q
        sx = 1 - 0.85 * q
        w = kitchen(True) + gang(pshow=False, k=dict(SC, mouth="open", look=(1, 0)), t_=dict(SC, look=(1, 0)), ka=dict(SC, look=(-1, 0)))
        if t < 1.0:
            w += f'<g transform="translate({px:.0f},{pyb:.0f}) scale({sx*0.8+0.2:.2f},{sx:.2f}) translate({-px:.0f},{-pyb:.0f})">' + puzya(px, pyb, dict(eyes="wide", brows="worried", mouth="o")) + '</g>'
        w += suction(gx, GB, t, 9, 420) if t < 1.05 else ""
        w += gudzilla(gx, GB, "angry", 1.35, 1.0 if t < 1.05 else 0.1, t, puff=0.3 + 0.5 * (t > 1.0))
        out = f'<g transform="{shake(t, 6, t < 1.0)}">' + cam(w, 680, 1.3, st, 0.0) + '</g>'
        if t > 1.0:
            out += title("ШЛЮП!", 560, 170, "#FFD43B", -6, 1 + 0.25 * max(0, 1 - (t - 1.0) / 0.2))
        return out

    # 6. Кипиш в ужасе
    def k_scream(st):
        t = st["t"]
        e = talkm(st, dict(eyes="wide", brows="worried", mouth="open", sweat=True, look=(1, 0)))
        w = kitchen(True) + gang(k=e, pshow=False, kst=3, kdy=bob(st, 14))
        w += gudzilla(560, GB, "happy", 1.35, 0.1, t, puff=0.8)
        z = 1.9 + 0.6 * ease(st["p"])
        return f'<g transform="{shake(t, 5)}">' + camera(w, K_ + 90, CY - 110, z, ay=1250) + '</g>'

    # 7. План Тоши
    def t_plan(st):
        e = talkm(st, blink(st, dict(eyes="half", brows="smug", mouth="smirk")))
        w = kitchen(True) + gang(k=dict(SC, look=(1, 0)), t_=e, pshow=False, tdy=bob(st, 6))
        w += gudzilla(560, GB, "happy", 1.35, 0.1, st["t"], puff=0.8)
        return cam(w, T_ + 20, 1.9, st, 0.05)

    # 8. Немой: Кипиш свистит — Гудзиллу колбасит — ТЬФУ!
    def whistle_shot(st):
        t = st["t"]
        spat = t > 1.45
        k = dict(eyes="closed", brows="angry", mouth="whistle")
        w = kitchen(True) + gang(k=k, pshow=False, kst=6, kdy=-abs(math.sin(t * 20)) * 8, t_=dict(SC, look=(1, 0)), ka=dict(SC, look=(-1, 0)))
        for i in range(4):
            r = 60 + ((t * 2.5 + i / 4) % 1) * 380
            w += f'<path d="M{K_-170},{CY-230} m{-r*0.2:.0f},{-r:.0f} a{r:.0f},{r:.0f} 0 0 1 {r*0.9:.0f},{r*0.6:.0f}" fill="none" stroke="#BFE0F3" stroke-width="8" opacity="{1-((t*2.5+i/4)%1):.2f}"/>'
        gx = 560
        mood = "spiral" if t > 0.5 else "angry"
        wob = math.sin(t * 40) * 12 * (0.4 < t < 1.5)
        w += gudzilla(gx, GB, mood, 1.35, 1.0 if 1.4 < t < 1.7 else 0.2, t, rot=wob, puff=0.8 * (not spat) + 0.6 * max(0, 1 - (t - 1.45) / 0.2) * spat)
        if spat:
            q = min(1, (t - 1.45) / 0.55)
            px = gx + 400 * q
            py = GB - 520 * math.sin(math.pi * q) + (CY - GB) * q
            w += puzya(px, py, dict(eyes="spiral", mouth="wavy", look=(t * 900, 0))) + dust_coat(px, py, 1.0, 1.0)
            tx_ = gx + (T_ - 40 - gx) * q
            ty_ = GB - 600 * math.sin(math.pi * q) - 220 * q
            if q < 1:
                w += f'<g transform="rotate({q*720:.0f} {tx_+40:.0f} {ty_+70:.0f})">' + toast_slice(tx_, ty_, 80, 140) + '</g>'
        out = cam(w, 560, 1.1, st, 0.0)
        out += title("ФЬЮ-Ю-Ю-ИТЬ!", 520, 100, "#BFE0F3", -6, 1) if not spat else title("ТЬФУ!", 520, 170, "#A7ADB2", 6, 1 + 0.25 * max(0, 1 - (t - 1.45) / 0.2))
        return out

    # 9. Пузя в пыли
    def p_dusty(st):
        t = st["t"]
        e = talkm(st, dict(eyes="half", brows="worried", mouth="wavy"))
        w = kitchen(True) + gang(p=e, dusty=1.0, k=dict(SC, look=(1, 0)), t_=dict(eyes="happy", mouth="smile"), toast=-150, pdy=bob(st, 6))
        w += gudzilla(540, GB, "happy", 1.35, 0.1, t, puff=0.0)
        for i in range(3):
            ph = (t * 1.2 + i / 3) % 1
            w += f'<circle cx="{P_ - 60 + i*30 + ph*40:.0f}" cy="{CY - 120 - ph*160:.0f}" r="{20 + ph*30:.0f}" fill="#B0B6BB" opacity="{(1-ph)*0.8:.2f}"/>'
        return cam(w, P_ - 40, 1.75, st, 0.05)

    # 10. Гудзилла благодарит
    def g_thanks(st):
        t = st["t"]
        mood = "happy" if (t % 1.2) > 0.12 else "closed"
        w = kitchen(True) + gang(p=dict(eyes="half", mouth="line"), dusty=1.0, k=dict(SC, look=(0, 1)), t_=dict(SC, look=(0, 1)), ka=dict(eyes="open", brows="arch", mouth="lsmile", look=(0, 1)))
        w += gudzilla(540, GB, mood, 1.35, 0.25 + 0.5 * st["talk"], t)
        return cam(w, 540, 1.9, st, 0.05)

    # 11. Капа влюбилась — Гудзилла краснеет
    def ka_love(st):
        t = st["t"]
        e = talkm(st, dict(eyes="heart", brows="arch", mouth="lkiss"), "lopen")
        w = kitchen(True) + light_rays(KA, CY - 250, t, 14, 160, 900, "#FFB3C8", 0.25)
        w += gang(ka=e, kady=bob(st, 6), k=dict(eyes="half", brows="flat", mouth="line", look=(1, 0)), t_=dict(eyes="half", brows="flat", mouth="line", look=(1, 0)),
                  p=dict(eyes="half", mouth="line", look=(-1, 0)), dusty=1.0)
        hearty = t > 1.4
        w += gudzilla(560, GB, "heart" if hearty else "happy", 1.35, 0.1, t, blush=hearty)
        w += float_hearts(KA, CY - 480, t, 4, 110, 5)
        if hearty:
            w += float_hearts(560, GB - 200, t, 3, 80, 2)
        return cam(w, 640, 1.6, st, 0.05)

    # 12. Кипиш ЗАКИПАЕТ
    def k_boil(st):
        t = st["t"]
        e = talkm(st, dict(eyes="open", brows="angry", mouth="frown", vein=True))
        w = kitchen(True) + gang(k=e, kst=5, kdy=bob(st, 14), t_=dict(SC, look=(-1, 0)), ka=dict(eyes="heart", mouth="lsmile"),
                                 p=dict(SC, look=(-1, 0)), dusty=1.0)
        w += gudzilla(560, GB, "heart", 1.35, 0.1, t, blush=True)
        sh = math.sin(t * 60) * 9 * (t > 0.5)
        return f'<g transform="translate({sh:.1f},0)">' + cam(w, K_ + 150, 2.1, st, 0.1) + '</g>'

    def end(st):
        t = st["t"]
        w = kitchen(True) + gang(k=dict(eyes="half", brows="angry", mouth="frown", vein=True), kst=3, t_=dict(eyes="half", brows="smug", mouth="smirk"),
                                 ka=dict(eyes="heart", mouth="lsmile"), p=dict(eyes="happy", mouth="smile"), dusty=1.0)
        w += gudzilla(560, GB, "heart", 1.35, 0.1, t, blush=True) + float_hearts(620, CY - 400, t, 4, 140, 1)
        return cam(w, 540, 1.0, st, 0.02)

    FX_ = dict(lead=0.1, tail=0.2)
    shots = [
        Shot(hook, "G01", "kipish", "Вы это слышали?.. ГУДЗИЛЛА ВЕРНУЛСЯ!", lead=0.05, tail=0.5,
             sfx=[(0.0, vacuum_sfx(1.4, 0.05)), (0.2, heartbeat(2)), (1.4, boom()), (1.5, vacuum_sfx(1.5, 0.12))], music="drama"),
        Shot(g_enter, dur=2.1, sfx=[(0.0, vacuum_sfx(2.1, 0.13)), (0.7, boing()), (1.4, slurp()), (1.6, pop(500))], music="none"),
        Shot(t_sad, "G02", "tosha", "Мой тост… Он съел мой тост.", **FX_, music="none"),
        Shot(p_brave, "G03", "puzya", "Не бойтесь! Я его отвлеку!", **FX_, sfx=[(0.0, chime())], music="play"),
        Shot(p_suck, dur=1.6, sfx=[(0.0, vacuum_sfx(1.1, 0.16)), (0.6, slurp()), (1.0, pop(400)), (1.1, beeps(2))], music="none"),
        Shot(k_scream, "G04", "kipish", "ПУЗЯ-А-А!", lead=0.05, tail=0.3, sfx=[(0.0, whistle(1.2) * 0.4)], music="drama"),
        Shot(t_plan, "G05", "tosha", "Спокойно. У меня план. Кипиш — свисти!", **FX_, sfx=[(0.05, ding())], music="play"),
        Shot(whistle_shot, dur=2.4, sfx=[(0.0, whistle(1.5) * 1.1), (0.5, beeps(4)), (1.45, spit()), (2.05, thump())], music="none"),
        Shot(p_dusty, "G06", "puzya", "Ой… кажется, я впитала всю пыль.", **FX_, music="play"),
        Shot(g_thanks, "G07", "gudzilla", "Спа-си-бо. Бы-ло. Вкус-но.", lead=0.15, tail=0.2, sfx=[(0.0, beeps(2))]),
        Shot(ka_love, "G08", "kapa", "Мальчики… а он ничего такой.", **FX_, sfx=[(0.0, chime()), (1.4, beeps(3))], music="romance"),
        Shot(k_boil, "G09", "kipish", "Всё. Я ЗАКИПАЮ!", lead=0.1, tail=0.4, sfx=[(0.9, whistle(1.2) * 0.9)], music="play"),
    ]
    build_episode(NAME, shots, "Капа и Гудзилла — пара? Да или нет?", {0: COL["kapa"], 2: COL["gudzilla"]}, end)


# ================================================================ СЕРИЯ «ЖЕЛАНИЕ ПОД БОЙ КУРАНТОВ» (Новый год)
def bong(vol=0.35):
    t = np.arange(int(SR * 1.6)) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((196, 1.0, 1.6), (392, 0.5, 2.2), (523, 0.35, 3.0), (741, 0.25, 4.0), (1047, 0.12, 6.0)))
    return (s * vol / 2.2).astype(np.float32)


def firework_sfx():
    t = np.arange(int(SR * 1.4)) / SR
    rs = np.random.RandomState(14)
    whistle_up = np.sin(2 * np.pi * np.cumsum(800 + 1600 * t / 0.5) / SR) * (t < 0.5) * 0.12
    crack = rs.randn(len(t)) * np.exp(-np.maximum(0, t - 0.5) * 6) * (t >= 0.5) * 0.5
    boomlow = np.sin(2 * np.pi * 55 * t) * np.exp(-np.maximum(0, t - 0.5) * 5) * (t >= 0.5) * 0.8
    return (whistle_up + crack + boomlow).astype(np.float32)


def firework(cx, cy, r, color, k=1.0):
    s = ""
    for i in range(14):
        a = i / 14 * 2 * math.pi
        x1, y1 = cx + r * 0.45 * math.cos(a), cy + r * 0.45 * math.sin(a)
        x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a)
        s += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{color}" stroke-width="{7*k:.1f}" stroke-linecap="round" opacity="{min(1,k):.2f}"/>'
        s += f'<circle cx="{x2:.0f}" cy="{y2:.0f}" r="{6*k:.1f}" fill="#fff" opacity="{min(1,k):.2f}"/>'
    return s


def window_fireworks(t, big=False):
    """салют в окне (окно 440..690 x 720..945)"""
    s = '<clipPath id="win"><rect x="440" y="720" width="250" height="225" rx="10"/></clipPath><g clip-path="url(#win)">'
    for i, (x, y, c, ph) in enumerate(((500, 790, "#FFD43B", 0.0), (620, 820, "#FF4F81", 0.45), (560, 880, "#4FC3F7", 0.8))):
        q = ((t * (1.6 if big else 0.9)) + ph) % 1
        s += firework(x, y, 30 + 90 * q * (1.4 if big else 1), c, 1.2 - q)
    return s + '</g>'


def wrapped_garland(cx, base, t, s=1.0):
    """гирлянда, намотанная на Кипиша"""
    cols = ("#FF5A4E", "#FFD43B", "#4CD964", "#5AC8FA")
    g = f'<g transform="translate({cx},{base}) scale({s})">'
    swags = (((-150, -150), (0, -70), (150, -165)), ((-150, -60), (0, 30), (150, -90)), ((-130, -185), (-20, -230), (90, -200)))
    k = 0
    for (p0, pc, p1) in swags:
        g += f'<path d="M{p0[0]},{p0[1]} Q{pc[0]},{pc[1]} {p1[0]},{p1[1]}" fill="none" stroke="#1F5F2A" stroke-width="9"/>'
        for i in range(1, 6):
            u = i / 6
            x = (1-u)**2*p0[0] + 2*u*(1-u)*pc[0] + u*u*p1[0]
            y = (1-u)**2*p0[1] + 2*u*(1-u)*pc[1] + u*u*p1[1]
            c = cols[k % 4]
            on = (int(t * 4) + k) % 3 != 0
            if on:
                g += f'<circle cx="{x:.0f}" cy="{y+12:.0f}" r="22" fill="{c}" opacity="0.4"/>'
            g += f'<ellipse cx="{x:.0f}" cy="{y+12:.0f}" rx="9" ry="13" fill="{c if on else "#8A8A8A"}" stroke="{OUT}" stroke-width="4"/>'
            k += 1
    return g + '</g>'


def big_clock(cx, cy, r, minute, t):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r+18}" fill="#C98A59" stroke="{OUT}" stroke-width="{LW}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFF8E7" stroke="{OUT}" stroke-width="{LW}"/>'
    for i in range(12):
        a = i / 12 * 2 * math.pi
        s += f'<line x1="{cx + r*0.82*math.sin(a):.0f}" y1="{cy - r*0.82*math.cos(a):.0f}" x2="{cx + r*0.94*math.sin(a):.0f}" y2="{cy - r*0.94*math.cos(a):.0f}" stroke="{OUT}" stroke-width="{12 if i % 3 == 0 else 6}" stroke-linecap="round"/>'
    s += f'<text x="{cx}" y="{cy - r*0.55:.0f}" font-family="{SUBFONT}" font-weight="800" font-size="{r*0.28:.0f}" text-anchor="middle" fill="{OUT}">12</text>'
    ha = (11 + minute / 60) / 12 * 2 * math.pi
    ma = minute / 60 * 2 * math.pi
    s += f'<line x1="{cx}" y1="{cy}" x2="{cx + r*0.5*math.sin(ha):.0f}" y2="{cy - r*0.5*math.cos(ha):.0f}" stroke="{OUT}" stroke-width="22" stroke-linecap="round"/>'
    s += f'<line x1="{cx}" y1="{cy}" x2="{cx + r*0.78*math.sin(ma):.0f}" y2="{cy - r*0.78*math.cos(ma):.0f}" stroke="#E04A3A" stroke-width="14" stroke-linecap="round"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="20" fill="{OUT}"/>'
    return s


def thought(x, y, w, h, content=""):
    s = f'<circle cx="{x - w*0.35:.0f}" cy="{y + h*0.75:.0f}" r="14" fill="#fff" stroke="{OUT}" stroke-width="5"/>'
    s += f'<circle cx="{x - w*0.25:.0f}" cy="{y + h*0.58:.0f}" r="22" fill="#fff" stroke="{OUT}" stroke-width="5"/>'
    s += f'<ellipse cx="{x}" cy="{y}" rx="{w/2}" ry="{h/2}" fill="#fff" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    return s + content


def novyi_god():
    import anim
    anim.FX.update({"kipish": 1.06, "tosha": 1.0, "puzya": 1.03, "palych": 0.97, "kapa": 1.0})
    NAME = "kuhonnaya_banda_novyi_god"
    NIGHT[NAME] = True
    K_, T_, KA, P_ = 150, 420, 700, 960
    GB = CY + 95
    N = dict(eyes="open", mouth="smile")

    def bg(st, fw=False, big=False):
        w = kitchen(True) + snow_window(st["t"]) + garland(st["t"], 600)
        if fw:
            w += window_fireworks(st["t"], big)
        return w

    def kip(ex, dy=0, steam=0, t=0.0):
        return kipish(K_, CY, ex, dy, steam) + wrapped_garland(K_, CY + dy, t) + santa_hat(K_ + 10, CY - 190 + dy, 0.55, 14)

    def others(t_=N, ka=N, p=N, tdy=0, kady=0, pdy=0, toast=-150):
        return tosha(T_, CY, t_, tdy, toast_up=toast) + kapa(KA, CY, ka, kady) + puzya(P_, CY, p, pdy)

    def bom_title(st, n):
        t = st["t"]
        k = 1 + 0.35 * max(0, 1 - t / 0.18)
        return title(f"БОМ! {n}", 1720, 110, "#FFD43B", -5, k) if t < 1.0 else ""

    def small_clock(n):
        return big_clock(960, 560, 70, 60, 0) + sfx(960, 690, f"{n}/12", "#FFD43B", 40, 0)

    # 1. ХУК: Кипиш-ёлка
    def hook(st):
        t = st["t"]
        e = talkm(st, dict(eyes="open", brows="angry", mouth="frown", vein=True))
        w = bg(st) + kip(e, bob(st, 10), 2, t) + others(dict(eyes="happy", mouth="smile"), dict(eyes="wink", mouth="lsmile"), dict(eyes="happy", mouth="smile"))
        z = 2.4 - 0.5 * ease(t / 2.0)
        out = camera(w, K_ + 120, CY - 150, z, ay=1200)
        out += title("КИПИШ-ЁЛКА", 1720, 100, "#4CD964", -5, 1 + 0.05 * math.sin(t * 8))
        return out

    # 2. Капа хихикает
    def ka_giggle(st):
        t = st["t"]
        ka = talkm(st, dict(eyes="happy", brows="arch", mouth="lsmile"), "lopen")
        w = bg(st) + kip(dict(eyes="half", brows="angry", mouth="frown", look=(1, 0)), 0, 1, t) + others(dict(eyes="happy", mouth="smile"), ka, dict(eyes="happy", mouth="smile"), kady=bob(st, 8))
        return cam(w, (K_ + KA) / 2, 1.35, st, 0.05)

    # 3. Тоша: куранты! — крупно часы
    def t_clock(st):
        t = st["t"]
        e = talkm(st, dict(eyes="wide", brows="arch", mouth="open", look=(1, -1)))
        w = bg(st) + kip(dict(eyes="wide", brows="arch", mouth="o", look=(1, -1)), 0, 0, t) + others(e, dict(eyes="wide", mouth="o", look=(-1, -1)), dict(eyes="wide", mouth="o", look=(-1, -1)), tdy=bob(st, 8))
        out = cam(w, T_ + 80, 1.3, st, 0.04)
        m = 59 + min(1, max(0, (t - 0.4) / 1.6))
        out += f'<rect x="0" y="380" width="{W}" height="700" fill="#0B1030" opacity="0.35"/>' + big_clock(540, 740, 240, m, t)
        out += title("23:59", 1180, 110, "#FFD43B", -4, 1)
        return out

    # 4. БОМ 1 — Пузя мечтает о сковородке без неё
    def p_wish(st):
        t = st["t"]
        e = talkm(st, dict(eyes="happy", brows="arch", mouth="smile"))
        w = bg(st) + kip(dict(eyes="open", mouth="line", look=(1, 0)), 0, 0, t) + others(dict(eyes="open", mouth="line", look=(1, 0)), dict(eyes="open", mouth="lsmile", look=(1, 0)), e, pdy=bob(st, 8))
        pan = f'<ellipse cx="{P_-150}" cy="{CY-560}" rx="90" ry="60" fill="#2F3438" stroke="{OUT}" stroke-width="8"/><rect x="{P_-70}" y="{CY-572}" width="120" height="24" rx="10" fill="#6D4C41" stroke="{OUT}" stroke-width="6"/>'
        pan += sparkle(P_ - 190, CY - 590, 22 + 5 * math.sin(t * 9)) + sparkle(P_ - 110, CY - 540, 16)
        pan += f'<g transform="translate({P_-60},{CY-610}) rotate(-20)"><rect x="-30" y="-20" width="60" height="40" fill="#F4D154" stroke="{OUT}" stroke-width="5"/><line x1="-40" y1="-30" x2="40" y2="30" stroke="#E04A3A" stroke-width="10" stroke-linecap="round"/><line x1="40" y1="-30" x2="-40" y2="30" stroke="#E04A3A" stroke-width="10" stroke-linecap="round"/></g>'
        w += thought(P_ - 130, CY - 570, 300, 200, pan)
        return cam(w, P_ - 160, 1.6, st, 0.05) + small_clock(1) + bom_title(st, 1)

    # 5. БОМ 2 — Тоша не хочет подгорать (из него выскакивает подгорелый тост с дымом)
    def t_wish(st):
        t = st["t"]
        e = talkm(st, blink(st, dict(eyes="half", brows="worried", mouth="frown")))
        up = 120 * ease((t - 0.3) / 0.25)
        w = bg(st) + kip(dict(eyes="open", mouth="line", look=(1, 0)), 0, 0, t)
        w += toast_slice(T_ - 92, CY - 355 - up, 80, 160, burnt=True) + toast_slice(T_ + 8, CY - 355 - up, 80, 160, burnt=True)
        w += tosha(T_, CY, e, bob(st, 5), toast_up=-150) + kapa(KA, CY, dict(eyes="open", mouth="o", look=(-1, 0))) + puzya(P_, CY, dict(eyes="open", mouth="o", look=(-1, 0)))
        for i in range(4):
            ph = (t * 0.8 + i / 4) % 1
            w += f'<circle cx="{T_ - 20 + 40*math.sin(i*2 + t*2):.0f}" cy="{CY - 400 - up - ph*300:.0f}" r="{20 + ph*40:.0f}" fill="#5B5F66" opacity="{(1-ph)*0.7:.2f}"/>'
        return cam(w, T_ + 20, 1.75, st, 0.05) + small_clock(2) + bom_title(st, 2)

    # 6. БОМ 3 — Капа хочет поцелуй, сердечки летят к Кипишу, он краснеет и парит
    def ka_wish(st):
        t = st["t"]
        e = talkm(st, dict(eyes="heart", brows="arch", mouth="lkiss"), "lopen")
        k = dict(eyes="wide", brows="worried", mouth="wavy", look=(1, 0))
        w = bg(st) + kip(k, 0, int(2 + 4 * ease((t - 1.0) / 1.0)), t) + others(dict(eyes="half", brows="smug", mouth="smirk", look=(-1, 0)), e, dict(eyes="happy", mouth="smile", look=(-1, 0)), kady=bob(st, 6))
        for i in range(4):
            q = ((t * 0.7) + i / 4) % 1
            x = KA - (KA - K_) * q
            y = CY - 380 - 120 * math.sin(math.pi * q)
            w += heart(x, y, 0.55 + 0.2 * math.sin(t * 8 + i))
        if t > 1.0:
            w += f'<ellipse cx="{K_-55}" cy="{CY-80}" rx="38" ry="20" fill="#FF7A9C" opacity="0.8"/><ellipse cx="{K_+55}" cy="{CY-80}" rx="38" ry="20" fill="#FF7A9C" opacity="0.8"/>'
        return cam(w, (K_ + KA) / 2, 1.35, st, 0.05) + small_clock(3) + bom_title(st, 3)

    # 7. БОМ 4 — Кипиш хочет тишины
    def k_wish(st):
        t = st["t"]
        e = talkm(st, dict(eyes="closed", brows="arch", mouth="smile"))
        w = bg(st) + kip(e, 0, 0, t) + others(dict(eyes="open", mouth="line", look=(-1, 0)), dict(eyes="heart", mouth="lsmile", look=(-1, 0)), dict(eyes="open", mouth="line", look=(-1, 0)))
        w += thought(K_ + 230, CY - 560, 260, 150, sfx(K_ + 230, CY - 545, "тссс…", "#BFE0F3", 52, 0))
        return cam(w, K_ + 170, 1.8, st, 0.05) + small_clock(4) + bom_title(st, 4)

    # 8. Немой: БАБАХ! — салют
    def boom_shot(st):
        t = st["t"]
        J = dict(eyes="wide", brows="worried", mouth="open", sweat=True)
        jump = -150 * math.sin(math.pi * min(1, t / 0.5))
        w = bg(st, True, True) + kipish(K_, CY, J, jump, 4) + wrapped_garland(K_, CY + jump, t) + santa_hat(K_ + 10, CY - 190 + jump - 60 * min(1, t / 0.3), 0.55, 14 + 40 * t)
        w += tosha(T_, CY, J, jump * 0.8, toast_up=200) + kapa(KA, CY, J, jump * 0.9) + puzya(P_, CY, J, jump * 1.1)
        out = f'<g transform="translate({math.sin(t*80)*10*(t<0.6):.1f},{math.cos(t*70)*7*(t<0.6):.1f})">' + cam(w, 540, 1.0, st, 0.0) + '</g>'
        if t < 0.15:
            out += f'<rect width="{W}" height="{H}" fill="#FFF3A0" opacity="{0.7*(1 - t/0.15):.2f}"/>'
        out += title("БАБАХ!", 560, 180, "#FF4F81", -6, 1 + 0.25 * max(0, 1 - t / 0.25))
        return out

    # 9. Кипиш ЗАКИПАЕТ (салют продолжается)
    def k_boil(st):
        t = st["t"]
        e = talkm(st, dict(eyes="open", brows="angry", mouth="frown", vein=True))
        w = bg(st, True) + kipish(K_, CY, e, bob(st, 14), 5) + wrapped_garland(K_, CY + bob(st, 14), t)
        w += others(dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)))
        sh = math.sin(t * 60) * 9 * (t > 0.5)
        return f'<g transform="translate({sh:.1f},0)">' + cam(w, K_ + 150, 2.0, st, 0.1) + '</g>'

    # 10. Немой: рука хозяина ставит подарок; подарок шевелится — ТУК-ТУК
    def gift_box(x, base, t, shake_=0.0):
        a = math.sin(t * 40) * 6 * shake_
        g = f'<g transform="rotate({a:.1f} {x} {base}) translate({x},{base}) scale(1.45) translate({-x},{-base})">' + gift(x, base, 220, 200, "#2E7D32", "#E04A3A")
        g += f'<g transform="translate({x+70},{base-120}) rotate(10)"><rect x="-75" y="-30" width="150" height="60" rx="8" fill="#FFF8E7" stroke="{OUT}" stroke-width="4"/>'
        g += f'<text x="0" y="-5" font-family="{SUBFONT}" font-weight="800" font-size="19" text-anchor="middle" fill="#E04A3A">НЕ ОТКРЫВАТЬ</text>'
        g += f'<text x="0" y="20" font-family="{SUBFONT}" font-weight="800" font-size="19" text-anchor="middle" fill="#E04A3A">ДО УТРА!</text></g>'
        return g + '</g>'

    def gift_shot(st):
        t = st["t"]
        st["noTint"] = False
        Q = dict(eyes="wide", brows="arch", mouth="o", look=(0, 1))
        if t < 0.8:
            gy = -200 + (GB + 200) * ease(t / 0.8)
        else:
            gy = GB
        hy = gy - 200 - (1400 * ease((t - 1.0) / 0.6) if t > 1.0 else 0)
        w = bg(st, True) + kip(Q, 0, 0, t) + others(Q, Q, Q)
        w += gift_box(540, gy, t, 1.0 if t > 1.6 else 0)
        w += host_hand(540, hy, 0, 0.0 if t > 0.85 else 1.0)
        out = cam(w, 540, 1.0, st, 0.0)
        if t > 1.6:
            out += title("ТУК-ТУК!", 560, 120, "#FFD43B", -6, 1 + 0.08 * math.sin(t * 20))
        return out

    # 11. Палыч в колпаке
    def pal(st):
        e = blink(st, dict(eyes="half", brows="arch", mouth="smirk", look=(-0.6, 0.2)), 4.0)
        r = floor_room(True) + palych(*FR, talkm(st, e)) + santa_hat(FR[0] + 330, FR[1] + 20, 1.3, 12)
        r += garland(st["t"], 140)
        return camera(r, 540, 700, 1.1 + 0.25 * ease(st["p"]), ay=900)

    # 12. «НОВЕНЬКИЙ?!»
    def what(st):
        t = st["t"]
        jump = -150 * math.sin(math.pi * min(1, t / 0.5))
        J = dict(eyes="wide", brows="worried", mouth="open", sweat=True)
        w = bg(st, True) + kipish(K_, CY, J, jump, 3) + wrapped_garland(K_, CY + jump, t) + tosha(T_, CY, J, jump * 0.9, toast_up=200) \
            + kapa(KA, CY, dict(eyes="heart", brows="arch", mouth="lopen"), jump * 0.8) + puzya(P_, CY, J, jump * 1.1)
        w += gift_box(540, GB, t, 1.0)
        out = f'<g transform="translate({math.sin(t*80)*10*(t<0.6):.1f},{math.cos(t*70)*6*(t<0.6):.1f})">' + cam(w, 540, 1.0, st, 0.0) + '</g>'
        out += title("НОВЕНЬКИЙ?!", 560, 140, "#FFD43B", -6, 1 + 0.2 * max(0, 1 - t / 0.25))
        return out

    def end(st):
        t = st["t"]
        Q = dict(eyes="wide", brows="arch", mouth="o", look=(0, 1))
        w = bg(st, True) + kip(Q, 0, 0, t) + others(Q, dict(eyes="heart", mouth="lsmile", look=(0, 1)), Q)
        w += gift_box(540, GB, t, 1.0 if (t % 1.2) < 0.5 else 0)
        w += sfx(380, GB - 560, "?", "#FFD43B", 130, -10) + sfx(560, GB - 620, "?", "#FFD43B", 150, 6) + sfx(740, GB - 560, "?", "#FFD43B", 110, 14)
        return cam(w, 540, 1.0, st, 0.02)

    FX_ = dict(lead=0.1, tail=0.2)
    shots = [
        Shot(hook, "N01", "kipish", "Кто. Меня. Нарядил?!", lead=0.05, tail=0.3, sfx=[(0.0, bells(1.0, 0.15))], music="play"),
        Shot(ka_giggle, "N02", "kapa", "Ты наша ёлочка, Кипиш!", **FX_),
        Shot(t_clock, "N03", "tosha", "Тихо! Куранты! Загадываем желания!", lead=0.1, tail=0.5, sfx=[(0.0, tick()), (0.5, tick()), (1.0, tick()), (1.5, tick())], music="none"),
        Shot(p_wish, "N04", "puzya", "Хочу, чтобы сковородку мыли без меня!", lead=0.45, tail=0.2, sfx=[(0.0, bong())], music="romance"),
        Shot(t_wish, "N05", "tosha", "Хочу… никогда не подгорать.", lead=0.45, tail=0.2, sfx=[(0.0, bong()), (0.3, pop(500))]),
        Shot(ka_wish, "N06", "kapa", "А я хочу… поцелуй!", lead=0.45, tail=0.4, sfx=[(0.0, bong()), (1.2, whistle(0.8) * 0.4)]),
        Shot(k_wish, "N07", "kipish", "А я хочу… просто тишины.", lead=0.45, tail=0.15, sfx=[(0.0, bong())]),
        Shot(boom_shot, dur=1.6, sfx=[(0.0, firework_sfx()[int(SR*0.5):]), (0.0, boom()), (0.6, firework_sfx()[int(SR*0.4):] * 0.6)], music="none"),
        Shot(k_boil, "G09", "kipish", "Всё. Я ЗАКИПАЮ!", lead=0.05, tail=0.35, sfx=[(0.8, whistle(1.2) * 0.9), (0.3, firework_sfx() * 0.4)], music="play"),
        Shot(gift_shot, dur=2.6, sfx=[(0.0, whoosh(0.5)), (0.8, thump(0.5)), (1.0, whoosh(0.5)), (1.6, thump(0.4)), (1.9, thump(0.4)), (2.2, thump(0.45))], music="none"),
        Shot(pal, "N08", "palych", "С Новым годом. Кажется… у нас новенький.", lead=0.25, tail=0.35, sfx=[(0.0, bells(0.8, 0.1))], music="drama"),
        Shot(what, "N09", "kipish", "НОВЕНЬКИЙ?!", lead=0.05, tail=0.4, sfx=[(0.0, bang() * 0.5), (0.5, thump(0.4))]),
    ]
    COL["all"] = "#1e1e1e"
    shots[-1].who = "kipish"
    build_episode(NAME, shots, "Кто в коробке? Ваши версии!", {0: COL["kapa"], 2: COL["tosha"]}, end)


# ================================================================ СЕРИЯ «КТО В КОРОБКЕ?» (аэрогриль Гриша)
COL["grisha"] = "#E67E22"


def grisha(cx, base, ex, dy=0, s=1.0, shades=True, glow=1.0, t=0.0, tiny=False, shake=0.0):
    """Аэрогриль Гриша: графитовый корпус, серебристая панель-лицо, дисплей «200°», круглое окно с оранжевым жаром.
    shades — чёрные очки «крутого парня»; tiny — без очков крошечные испуганные глазки."""
    sx = math.sin(t * 70) * 5 * shake
    g = f'<g transform="translate({cx + sx:.1f},{base + dy}) scale({s})">'
    g += f'<ellipse cx="0" cy="6" rx="160" ry="18" fill="#000" opacity="0.2"/>'
    for fx in (-100, 100):
        g += f'<rect x="{fx-22}" y="-14" width="44" height="20" rx="8" fill="#1e1e1e"/>'
    g += f'<rect x="-150" y="-420" width="300" height="410" rx="80" fill="#3D4148" stroke="{OUT}" stroke-width="{LW}"/>'
    g += f'<path d="M-120,-380 Q-128,-250 -122,-120" fill="none" stroke="#6B7079" stroke-width="14" stroke-linecap="round"/>'
    # дисплей сверху
    g += f'<rect x="-62" y="-408" width="124" height="42" rx="10" fill="#151719" stroke="{OUT}" stroke-width="5"/>'
    g += f'<text x="0" y="-376" font-family="{SUBFONT}" font-weight="800" font-size="30" text-anchor="middle" fill="#FF9F43">200°</text>'
    # панель-лицо
    g += f'<rect x="-112" y="-358" width="224" height="140" rx="34" fill="#D5DAE0" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    if tiny:
        e2 = dict(ex)
        g += face(0, -292, 10, 34, e2, "#D5DAE0", mw=30, mdy=34, blush_dx=70)
    else:
        g += face(0, -295, 22, 44, ex, "#D5DAE0", mw=54, mdy=46, blush_dx=80)
    if shades:
        for ex_ in (-44, 44):
            g += f'<rect x="{ex_-40}" y="-322" width="80" height="50" rx="16" fill="#111" stroke="{OUT}" stroke-width="5"/>'
            g += f'<line x1="{ex_-24}" y1="-310" x2="{ex_-6}" y2="-292" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="0.7"/>'
        g += f'<path d="M-6,-305 Q0,-312 6,-305" fill="none" stroke="#111" stroke-width="7"/>'
        g += f'<line x1="-84" y1="-305" x2="-112" y2="-300" stroke="#111" stroke-width="7"/><line x1="84" y1="-305" x2="112" y2="-300" stroke="#111" stroke-width="7"/>'
    # окно с жаром
    g += f'<circle cx="0" cy="-112" r="88" fill="#2A1A10" stroke="{OUT}" stroke-width="{LW}"/>'
    g += f'<circle cx="0" cy="-112" r="70" fill="#FF8C2B" opacity="{0.55*glow:.2f}"/><circle cx="0" cy="-112" r="40" fill="#FFC371" opacity="{0.5*glow:.2f}"/>'
    for k in (-40, -15, 10, 35):
        g += f'<line x1="-60" y1="{-112+k}" x2="60" y2="{-112+k}" stroke="#7A4A22" stroke-width="4" opacity="0.8"/>'
    g += f'<path d="M-50,-160 Q-30,-185 0,-188" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="0.6"/>'
    # ручка-регулятор
    g += f'<circle cx="118" cy="-60" r="18" fill="#6B7079" stroke="{OUT}" stroke-width="5"/>'
    return g + '</g>'


def gift_box2(x, base, t, shake_=0.0, open_=False, lid_fly=0.0, sc=1.45):
    if not open_:
        sc = 1.05
    a = math.sin(t * 40) * 6 * shake_
    g = f'<g transform="rotate({a:.1f} {x} {base}) translate({x},{base}) scale({sc}) translate({-x},{-base})">'
    if not open_:
        g += gift(x, base, 220, 200, "#2E7D32", "#E04A3A")
        g += f'<g transform="translate({x+70},{base-120}) rotate(10)"><rect x="-75" y="-30" width="150" height="60" rx="8" fill="#FFF8E7" stroke="{OUT}" stroke-width="4"/>'
        g += f'<text x="0" y="-5" font-family="{SUBFONT}" font-weight="800" font-size="19" text-anchor="middle" fill="#E04A3A">НЕ ОТКРЫВАТЬ</text>'
        g += f'<text x="0" y="20" font-family="{SUBFONT}" font-weight="800" font-size="19" text-anchor="middle" fill="#E04A3A">ДО УТРА!</text></g>'
    else:
        g += f'<rect x="{x-110}" y="{base-120}" width="220" height="120" rx="8" fill="#2E7D32" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
        g += f'<rect x="{x-12}" y="{base-120}" width="24" height="120" fill="#E04A3A" stroke="{OUT}" stroke-width="4"/>'
    g += '</g>'
    if lid_fly > 0:
        lx, ly = x + 200 * lid_fly, base - 330 - 900 * lid_fly + 900 * lid_fly * lid_fly
        g += f'<g transform="rotate({lid_fly*500:.0f} {lx} {ly})"><rect x="{lx-170}" y="{ly-20}" width="340" height="40" rx="8" fill="#2E7D32" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
        g += f'<rect x="{lx-17}" y="{ly-20}" width="34" height="40" fill="#E04A3A" stroke="{OUT}" stroke-width="4"/></g>'
    return g


def cat_head(x, y, s=1.0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-60,-20 L-55,-80 L-20,-50 Z M60,-20 L55,-80 L20,-50 Z" fill="#F5A623" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
    g += f'<circle cx="0" cy="0" r="62" fill="#F5A623" stroke="{OUT}" stroke-width="6"/>'
    g += f'<circle cx="-22" cy="-8" r="8" fill="{OUT}"/><circle cx="22" cy="-8" r="8" fill="{OUT}"/><path d="M-8,12 L8,12 L0,22 Z" fill="#E8344E"/>'
    for sy_ in (-1, 1):
        g += f'<line x1="-30" y1="{20+sy_*6}" x2="-80" y2="{16+sy_*16}" stroke="{OUT}" stroke-width="4"/><line x1="30" y1="{20+sy_*6}" x2="80" y2="{16+sy_*16}" stroke="{OUT}" stroke-width="4"/>'
    return g + '</g>'


def kto_v_korobke():
    import anim
    anim.FX.update({"kipish": 1.06, "tosha": 1.0, "puzya": 1.03, "palych": 0.97, "kapa": 1.0, "grisha": 0.98})
    NAME = "kuhonnaya_banda_kto_v_korobke"
    K_, T_, KA, P_ = 150, 420, 700, 960
    GB = CY + 95
    Q = dict(eyes="wide", brows="arch", mouth="o", look=(0, 1))

    def bg(st):
        return kitchen(False) + garland(st["t"], 600)

    def gang(k=Q, t_=Q, ka=Q, p=Q, kdy=0, tdy=0, kady=0, pdy=0, kst=0, toast=-150):
        return kipish(K_, CY, k, kdy, kst) + tosha(T_, CY, t_, tdy, toast_up=toast) + kapa(KA, CY, ka, kady) + puzya(P_, CY, p, pdy)

    def smoke(cx, cy, t, k=1.0, n=9):
        s = ""
        for i in range(n):
            a = i / n * 2 * math.pi
            r = (60 + 220 * k) * (0.6 + 0.4 * math.sin(i * 1.7))
            s += f'<circle cx="{cx + r*math.cos(a):.0f}" cy="{cy + r*math.sin(a)*0.6 - 60*k:.0f}" r="{110 + 90*k:.0f}" fill="#ECEFF1" stroke="#B0BEC5" stroke-width="6" opacity="{max(0, 1.1 - k*0.9):.2f}"/>'
        return s

    # 1. ХУК: коробка ходит ходуном
    def hook(st):
        t = st["t"]
        e = talkm(st, dict(eyes="wide", brows="arch", mouth="smile"))
        w = bg(st) + gang(k=e, kdy=bob(st, 12)) + gift_box2(540, GB, t, 1.0)
        out = cam(w, 540, 1.05, st, 0.05)
        out += sfx(540 + 240 * math.sin(t * 7), 1180, "ТУК!", "#fff", 70, -10) if (t * 3) % 1 < 0.5 else ""
        out += title("КТО В КОРОБКЕ?", 1720, 100, "#FFD43B", -5, 1 + 0.05 * math.sin(t * 10))
        return out

    # 2. Тоша боится конкурента
    def t_nerv(st):
        e = talkm(st, blink(st, dict(eyes="half", brows="worried", mouth="wavy", sweat=True, look=(1, 1))))
        w = bg(st) + gang(t_=e, tdy=bob(st, 6)) + gift_box2(540, GB, st["t"], 0.6)
        w += thought(T_ + 40, CY - 580, 240, 160, tosha(T_ + 40, CY - 530, dict(eyes="happy", mouth="smile"), s=0.33) + sfx(T_ + 110, CY - 610, "NEW", "#E04A3A", 34, 10))
        return cam(w, T_ + 70, 1.7, st, 0.05)

    # 3. Пузя мечтает о котике
    def p_cat(st):
        e = talkm(st, dict(eyes="heart", brows="arch", mouth="smile"))
        w = bg(st) + gang(p=e, pdy=bob(st, 10)) + gift_box2(540, GB, st["t"], 0.6)
        w += thought(P_ - 120, CY - 580, 240, 190, cat_head(P_ - 120, CY - 580, 0.95))
        return cam(w, P_ - 160, 1.6, st, 0.05)

    # 4. Капа: хоть бы симпатичный
    def ka_dream(st):
        e = talkm(st, dict(eyes="closed", brows="arch", mouth="lsmile"), "lopen")
        w = bg(st) + gang(ka=e, kady=bob(st, 6)) + gift_box2(540, GB, st["t"], 0.6) + float_hearts(KA, CY - 480, st["t"], 3, 90, 3)
        return cam(w, KA - 60, 1.7, st, 0.05)

    # 5. Немой: ПФФФ! — крышка улетает, дым, в дыму горит окошко
    def burst(st):
        t = st["t"]
        opened = t > 0.5
        w = bg(st) + gang(dict(Q, mouth="open", sweat=True), dict(Q, mouth="open", sweat=True), dict(Q, mouth="open"), dict(Q, mouth="open"))
        if opened:
            w += gift_box2(540, GB, t, 0.0, True, min(1, (t - 0.5) / 0.8))
            w += smoke(540, GB - 320, t, ease((t - 0.5) / 0.6))
            gl = 0.5 + 0.5 * math.sin(t * 12)
            w += f'<circle cx="540" cy="{GB-280}" r="70" fill="#FF8C2B" opacity="{0.5*gl:.2f}"/><circle cx="510" cy="{GB-420}" r="12" fill="#FF8C2B"/><circle cx="570" cy="{GB-420}" r="12" fill="#FF8C2B"/>'
        else:
            w += gift_box2(540, GB, t, 2.0)
        out = f'<g transform="translate({math.sin(t*70)*8*(0.4<t<0.9):.1f},0)">' + cam(w, 540, 1.0, st, 0.0) + '</g>'
        if opened:
            out += title("ПФФФ!", 560, 170, "#ECEFF1", -6, 1 + 0.25 * max(0, 1 - (t - 0.5) / 0.2))
        return out

    # 6. Гриша — крутой выход
    def g_intro(st):
        t = st["t"]
        e = talkm(st, dict(eyes="open", brows="smug", mouth="smirk"))
        w = bg(st) + light_rays(540, GB - 260, t, 16, 200, 1100, "#FFD08A", 0.35)
        w += gang(dict(Q, mouth="open"), dict(Q, sweat=True), dict(eyes="wide", brows="arch", mouth="o", look=(-1, 1)), dict(Q, mouth="open"))
        w += gift_box2(540, GB, t, 0.0, True)
        w += grisha(540, GB - 40, e, -60 * ease(t / 0.4), 0.9, True, 1.0, t)
        w += smoke(540, GB - 320, t, 1.0 + 0.3 * t)
        out = cam(w, 540, 1.35 + 0.2 * ease(st["p"]), st, 0.0)
        out += title("НОВЕНЬКИЙ: ГРИША", 1740, 80, "#FF9F43", -4, 1)
        return out

    # 7. Капа — «а он горячий», Кипиш ревнует
    def ka_hot(st):
        t = st["t"]
        e = talkm(st, dict(eyes="heart", brows="arch", mouth="lkiss"), "lopen")
        k = dict(eyes="half", brows="angry", mouth="frown", vein=True, look=(1, 0))
        w = bg(st) + gang(k=k, ka=e, kst=2, kady=bob(st, 6), t_=dict(Q, look=(1, 0)), p=dict(eyes="happy", mouth="smile", look=(-1, 0)))
        w += gift_box2(540, GB, t, 0.0, True) + grisha(540, GB - 40, dict(eyes="open", brows="smug", mouth="smirk"), -60, 0.9, True, 1.0, t)
        w += float_hearts(KA - 60, CY - 460, t, 4, 120, 4)
        return cam(w, 470, 1.3, st, 0.05)

    # 8. Гриша делает идеальный тост за 3 секунды
    def g_toast(st):
        t = st["t"]
        e = talkm(st, dict(eyes="open", brows="smug", mouth="smirk"))
        w = bg(st) + gang(dict(Q, look=(1, 1)), dict(eyes="wide", brows="worried", mouth="o", look=(1, 1), sweat=True), dict(eyes="heart", mouth="lsmile", look=(-1, 1)), dict(Q, look=(-1, 1)))
        w += gift_box2(540, GB, t, 0.0, True) + grisha(540, GB - 40, e, -60, 0.9, True, 1.0 + 0.5 * math.sin(t * 10), t)
        q = ease((t - 1.6) / 0.5)
        if q > 0:
            tx_, ty_ = 540 + 230 * q, GB - 330 - 260 * math.sin(math.pi * min(1, q * 0.9))
            w += toast_slice(tx_ - 50, ty_, 100, 170) + sparkle(tx_ + 70, ty_ + 10, 28) + sparkle(tx_ - 70, ty_ + 60, 20)
        out = cam(w, 600, 1.3, st, 0.05)
        out += title("3:00", 1740, 90, "#FF9F43", -4, 1) if t < 1.6 else title("ДЗЫНЬ!", 1740, 110, "#FFD43B", 6, 1 + 0.2 * max(0, 1 - (t - 1.6) / 0.2))
        return out

    # 9. Тоша в шоке
    def t_shock(st):
        t = st["t"]
        e = talkm(st, dict(eyes="wide", brows="worried", mouth="open", sweat=True, look=(1, 0)))
        w = bg(st) + gang(t_=e, tdy=bob(st, 8), toast=-150) + gift_box2(540, GB, t, 0.0, True) + grisha(540, GB - 40, dict(eyes="open", brows="smug", mouth="smirk"), -60, 0.9, True, 1.0, t)
        w += toast_slice(800, GB - 190, 100, 170) + sparkle(920, GB - 190, 26)
        return f'<g transform="translate({math.sin(t*50)*4:.1f},0)">' + cam(w, T_ + 60, 1.9, st, 0.1) + '</g>'

    # 10. Кипиш ЗАКИПАЕТ — свист на всю кухню
    def k_boil(st):
        t = st["t"]
        e = talkm(st, dict(eyes="open", brows="angry", mouth="frown", vein=True))
        w = bg(st) + gang(k=e, kdy=bob(st, 14), kst=6, t_=dict(Q, look=(-1, 0)), ka=dict(Q, look=(-1, 0))) + gift_box2(540, GB, t, 0.0, True)
        w += grisha(540, GB - 40, dict(eyes="open", brows="worried", mouth="o"), -60, 0.9, True, 1.0, t, shake=1.0 if t > 0.9 else 0)
        sh = math.sin(t * 60) * 9 * (t > 0.5)
        return f'<g transform="translate({sh:.1f},0)">' + cam(w, K_ + 150, 1.6, st, 0.1) + '</g>'

    # 11. Поворот: очки слетают — крошечные испуганные глазки — «Ой, мамочки…» — и прячется в коробку
    def g_scared(st):
        t = st["t"]
        sp_end = st_len["R10"]
        e = dict(eyes="open", brows="worried", mouth="o" if st["talk"] else "wavy", sweat=True)
        sink = 330 * ease((t - sp_end - 0.15) / 0.5)
        w = bg(st) + gang(dict(eyes="half", brows="angry", mouth="o"), dict(Q, look=(1, 0)), dict(eyes="wide", brows="worried", mouth="o", look=(-1, 0)), dict(Q, look=(-1, 0)))
        clip = f'<clipPath id="boxclip"><rect x="0" y="0" width="{W}" height="{GB-120*1.45+5:.0f}"/></clipPath>'
        w += clip + f'<g clip-path="url(#boxclip)">' + grisha(540, GB - 40, e, -60 + sink, 0.9, False, 0.4, t, tiny=True, shake=1.0) + '</g>'
        w += gift_box2(540, GB, t, 0.0, True)
        fq = ease(t / 0.45)
        w += f'<g transform="translate({540 + 160*fq:.0f},{GB - 345 + 400*fq:.0f}) rotate({fq*200:.0f})"><rect x="-90" y="-25" width="80" height="50" rx="16" fill="#111" stroke="{OUT}" stroke-width="5"/><rect x="10" y="-25" width="80" height="50" rx="16" fill="#111" stroke="{OUT}" stroke-width="5"/></g>'
        out = cam(w, 540, 1.6 - 0.25 * ease((t - sp_end) / 0.6), st, 0.0)
        if t < 0.5:
            out += title("ДЗЫНЬ…", 560, 100, "#BFE0F3", -6, 1)
        return out

    # 12. Палыч
    def pal(st):
        e = blink(st, dict(eyes="happy", brows="arch", mouth="smile"), 4.0)
        if st["talk"]:
            e = dict(e, mouth="open")
        r = floor_room(False) + palych(*FR, e)
        return camera(r, 540, 700, 1.1 + 0.25 * ease(st["p"]), ay=900)

    def end(st):
        t = st["t"]
        peek = 90 + 30 * math.sin(t * 3)
        w = bg(st) + gang(dict(eyes="half", brows="flat", mouth="line", look=(1, 1)), dict(eyes="half", brows="worried", mouth="line", look=(1, 1)),
                          dict(eyes="heart", mouth="lsmile", look=(-1, 1)), dict(eyes="happy", mouth="smile", look=(-1, 1)))
        clip = f'<clipPath id="boxclip2"><rect x="0" y="0" width="{W}" height="{GB-120*1.45+5:.0f}"/></clipPath>'
        w += clip + f'<g clip-path="url(#boxclip2)">' + grisha(540, GB - 40, dict(eyes="open", brows="worried", mouth="wavy"), 330 - peek - 160, 0.9, False, 0.4, t, tiny=True) + '</g>'
        w += gift_box2(540, GB, t, 0.0, True)
        return cam(w, 540, 1.0, st, 0.02)

    st_len = {}
    R10 = Shot(g_scared, "R10", "grisha", "Ой, мамочки…", lead=0.5, tail=1.0, sfx=[(0.0, tone_sweep(1200, 300, 0.4, 0.12)), (0.2, pop(300))])
    st_len["R10"] = R10.lead + R10.speech
    R10.sfx.append((st_len["R10"] + 0.15, whoosh(0.4)))

    FX_ = dict(lead=0.1, tail=0.2)
    shots = [
        Shot(hook, "R01", "kipish", "Утро! Открываем подарок!", lead=0.05, tail=0.3, sfx=[(0.0, thump(0.5)), (0.35, thump(0.45)), (0.7, thump(0.5)), (1.05, thump(0.45)), (1.4, thump(0.5))], music="play"),
        Shot(t_nerv, "R02", "tosha", "Только бы не новый тостер…", **FX_),
        Shot(p_cat, "R03", "puzya", "А вдруг там котик?!", **FX_, sfx=[(0.6, tone_sweep(900, 1400, 0.25, 0.08))]),
        Shot(ka_dream, "R04", "kapa", "Хоть бы симпатичный…", **FX_, sfx=[(0.0, chime())]),
        Shot(burst, dur=1.5, sfx=[(0.0, thump(0.5)), (0.25, thump(0.5)), (0.5, bang() * 0.6), (0.5, whoosh(0.6))], music="none"),
        Shot(g_intro, "R05", "grisha", "Всем привет. Я — Гриша. Аэрогриль.", lead=0.3, tail=0.3, sfx=[(0.0, gliss())], music="romance"),
        Shot(ka_hot, "R06", "kapa", "Ого… а он горячий.", **FX_),
        Shot(g_toast, "R07", "grisha", "Тосты? Три минуты. Без масла.", lead=0.1, tail=0.6, sfx=[(1.6, ding()), (1.65, pop(800))], music="play"),
        Shot(t_shock, "R08", "tosha", "Он что… лучше меня?!", **FX_, sfx=[(0.0, sad_horn() * 0.8)]),
        Shot(k_boil, "G09", "kipish", "Всё. Я ЗАКИПАЮ!", lead=0.05, tail=0.35, sfx=[(0.8, whistle(1.4) * 1.1)]),
        R10,
        Shot(pal, "R11", "palych", "Не бойся, сынок. Тут все такие.", lead=0.25, tail=0.35, music="romance"),
    ]
    build_episode(NAME, shots, "Оставляем Гришу? Да или нет?", {1: COL["grisha"]}, end)


# ================================================================ СЕРИЯ «ГРИША ПРОТИВ ТОШИ» (битва тостов)
def vs_bg(t, c1="#4A6278", c2="#E67E22"):
    s = f'<rect x="0" y="0" width="{W}" height="1920" fill="{c1}"/>'
    s += f'<polygon points="600,0 {W},0 {W},1920 480,1920" fill="{c2}"/>'
    for i in range(18):
        a = i / 18 * 2 * math.pi + t * 0.6
        s += f'<polygon points="540,960 {540+1600*math.cos(a):.0f},{960+1600*math.sin(a):.0f} {540+1600*math.cos(a+0.12):.0f},{960+1600*math.sin(a+0.12):.0f}" fill="#fff" opacity="0.08"/>'
    j = [(600, 0), (560, 300), (620, 520), (540, 800), (600, 1050), (520, 1350), (560, 1600), (480, 1920)]
    pts = " ".join(f"{x + 10*math.sin(t*30+i):.0f},{y}" for i, (x, y) in enumerate(j))
    s += f'<polyline points="{pts}" fill="none" stroke="#FFF3A0" stroke-width="22" stroke-linejoin="round"/>'
    s += f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round"/>'
    s += f'<rect x="0" y="1560" width="{W}" height="360" fill="#000" opacity="0.18"/>'
    return s


def name_tag(x, y, text, color, rot=-4):
    return (f'<g transform="translate({x},{y}) rotate({rot})"><rect x="-150" y="-42" width="300" height="84" rx="20" fill="#fff" stroke="{OUT}" stroke-width="6"/>'
            f'<text x="0" y="18" font-family="{SUBFONT}" font-weight="900" font-size="54" text-anchor="middle" fill="{color}">{text}</text></g>')


def grisha_vs_tosha():
    import anim
    anim.FX.update({"kipish": 1.06, "tosha": 1.0, "puzya": 1.03, "palych": 0.97, "kapa": 1.0, "grisha": 0.98})
    NAME = "kuhonnaya_banda_grisha_vs_tosha"
    K_, T_, G_, KA = 120, 370, 715, 965
    GS = 0.85
    Q = dict(eyes="wide", brows="arch", mouth="o", look=(0, 1))
    COOL = dict(eyes="open", brows="smug", mouth="smirk")

    def bg(st):
        return kitchen(False) + garland(st["t"], 600)

    def gang(k=Q, t_=Q, g=COOL, ka=Q, kdy=0, tdy=0, gdy=0, kady=0, kst=0, shades=True, gtiny=False, glow=1.0, tshine=False, st=None):
        t = st["t"] if st else 0
        return (kipish(K_, CY, k, kdy, kst) + tosha(T_, CY, t_, tdy, toast_up=-150, shine=tshine)
                + grisha(G_, CY, g, gdy, GS, shades, glow, t, tiny=gtiny) + kapa(KA, CY, ka, kady))

    def puff(cx, cy, t, k=1.0, col="#6D6D6D"):
        s = ""
        for i in range(6):
            yy = cy - (t * 160 + i * 70) % 420
            op = max(0, 0.75 - ((t * 160 + i * 70) % 420) / 520)
            s += f'<circle cx="{cx + 40*math.sin(t*3+i):.0f}" cy="{yy:.0f}" r="{(50 + i*8)*k:.0f}" fill="{col}" opacity="{op:.2f}"/>'
        return s

    # 1. ХУК: экран VS
    def hook(st):
        t = st["t"]
        z = 1.05 + 0.04 * math.sin(t * 8)
        w = vs_bg(t)
        w += tosha(305, 1500, dict(eyes="open", brows="angry", mouth="smirk", look=(1, 0)), bob(st, 6), 1.65, -150, True)
        w += grisha(800, 1500, dict(eyes="open", brows="smug", mouth="smirk"), bob(st, 6), 1.3, True, 1.0, t)
        w += name_tag(280, 1640, "ТОША", "#4A6278", -5) + name_tag(800, 1640, "ГРИША", "#E67E22", 5)
        out = f'<g transform="translate(540,960) scale({z:.3f}) translate(-540,-960)">' + w + '</g>'
        out += title("VS", 800, 230, "#FFF3A0", -8, 1 + 0.15 * max(0, 1 - t / 0.25))
        out += title("БИТВА ТОСТОВ!", 520, 120, "#FFD43B", -5, 1 + 0.05 * math.sin(t * 10))
        return out

    # 2. Тоша — ветеран
    def t_proud(st):
        e = talkm(st, blink(st, dict(eyes="open", brows="smug", mouth="smirk")))
        w = bg(st) + gang(t_=e, tdy=bob(st, 8), g=dict(COOL, look=(-1, 0)), tshine=True, st=st)
        out = cam(w, T_ + 40, 1.8, st, 0.05)
        out += title("30 ЛЕТ СТАЖА", 1720, 90, "#FFD43B", -4, 1)
        return out

    # 3. Гриша — «со вторника»
    def g_cool(st):
        e = talkm(st, COOL)
        w = bg(st) + gang(t_=dict(eyes="half", brows="angry", mouth="frown", look=(1, 0)), g=e, gdy=bob(st, 5), st=st)
        out = cam(w, G_ - 20, 1.8, st, 0.05)
        out += title("СО ВТОРНИКА", 1720, 90, "#FF9F43", 4, 1)
        return out

    # 4. Палыч — судья
    def pal_start(st):
        t = st["t"]
        e = blink(st, dict(eyes="open", brows="flat", mouth="line"), 4.0)
        if st["talk"]:
            e = dict(e, mouth="open")
        late = t > st_len["B04"] - 0.6
        if late:
            e = dict(eyes="wide", brows="angry", mouth="open")
        r = floor_room(False) + palych(*FR, e)
        out = camera(r, 540, 700, 1.1 + 0.25 * ease(st["p"]), ay=900)
        out += title("СУДЬЯ", 1700, 110, "#2B7BD0", -5, 1)
        if late:
            out += title("МАРШ!", 600, 190, "#E04A3A", 6, 1 + 0.3 * max(0, 1 - (t - st_len["B04"] + 0.6) / 0.2))
        return out

    # 5. Немая гонка: оба греются, тикает таймер
    def race(st):
        t = st["t"]
        sh = math.sin(t * 60) * 4
        w = bg(st)
        tz = 0.5 + 0.5 * math.sin(t * 14)
        w += f'<rect x="{T_-120}" y="{CY-235}" width="200" height="30" rx="10" fill="#FF4D2E" opacity="{0.5+0.5*tz:.2f}"/>'
        w += gang(dict(Q, look=(1, 0)), dict(eyes="open", brows="angry", mouth="line", sweat=True), dict(eyes="open", brows="angry", mouth="line"),
                  dict(eyes="wide", mouth="lopen", look=(-1, 0)), glow=1.0 + 0.6 * tz, st=st)
        w += puff(T_ - 20, CY - 260, t, 0.7, "#B0BEC5") + puff(G_, CY - 400 * GS, t + 1, 0.6, "#FFD8A8")
        out = f'<g transform="translate({sh:.1f},0)">' + cam(w, 540, 1.25, st, 0.08) + '</g>'
        sec = max(0, 3 - int(t / st["dur"] * 3.0))
        out += title(f"0:0{sec}", 1720, 140, "#E04A3A", -4, 1 + 0.12 * ((t * 3 / (st["dur"] / 1.0)) % 1 < 0.2))
        return out

    # 6. Капа болеет за Гришу
    def ka_cheer(st):
        e = talkm(st, dict(eyes="heart", brows="arch", mouth="lsmile"), "lopen")
        w = bg(st) + gang(t_=dict(Q, look=(1, 0)), ka=e, kady=bob(st, 14), st=st) + float_hearts(KA - 120, CY - 480, st["t"], 4, 120, 5)
        return cam(w, (G_ + KA) / 2, 1.6, st, 0.05)

    # 7. Тоша: «Капа?!»
    def t_capa(st):
        t = st["t"]
        e = talkm(st, dict(eyes="wide", brows="worried", mouth="open", sweat=True, look=(1, 0)))
        w = bg(st) + gang(t_=e, tdy=-20 * ease(t / 0.2), ka=dict(eyes="heart", mouth="lsmile", look=(-1, 0)), st=st)
        return f'<g transform="translate({math.sin(t*50)*6:.1f},0)">' + cam(w, T_ + 40, 2.0, st, 0.1) + '</g>'

    # 8. Немой: ДЗЫНЬ — тосты Тоши улетают в потолок и падают углями
    def t_pop(st):
        t = st["t"]
        w = bg(st)
        q = min(1.0, t / 1.4)
        y = CY - 380 - 1100 * 4 * q * (1 - q)
        burnt = t > 0.7
        w += gang(dict(Q, look=(0, -1)), dict(eyes="wide", brows="worried", mouth="o", look=(0, -1)), dict(COOL, look=(-1, -1)), dict(Q, look=(-1, -1)), st=st)
        if t < 1.4:
            w += f'<g transform="rotate({t*400:.0f} {T_-40} {y+80:.0f})">' + toast_slice(T_ - 92, y, 80, 160, burnt) + '</g>'
            w += f'<g transform="rotate({-t*380:.0f} {T_+50} {y+80:.0f})">' + toast_slice(T_ + 8, y - 40, 80, 160, burnt) + '</g>'
        else:
            w += toast_slice(T_ - 92, CY - 355, 80, 160, True) + toast_slice(T_ + 8, CY - 355, 80, 160, True)
            w += puff(T_ - 10, CY - 380, t, 0.9)
        out = cam(w, 540, 1.05, st, 0.0)
        out += title("ДЗЫНЬ!", 560, 160, "#FFD43B", -6, 1 + 0.25 * max(0, 1 - t / 0.2))
        if t > 1.4:
            out += sfx(T_ + 160, 900, "ПШШ…", "#6D6D6D", 70, 8)
        return out

    # 9. Тоша оправдывается, весь в дыму
    def t_crust(st):
        t = st["t"]
        e = talkm(st, blink(st, dict(eyes="half", brows="worried", mouth="wavy", sweat=True, look=(-1, 0))))
        w = bg(st) + gang(t_=e, tdy=bob(st, 5), st=st)
        w += toast_slice(T_ - 92, CY - 355, 80, 160, True) + toast_slice(T_ + 8, CY - 355, 80, 160, True) + puff(T_ - 10, CY - 380, t, 1.0)
        out = cam(w, T_ + 40, 1.9, st, 0.05)
        out += title("УГОЛЬКИ", 1720, 110, "#3E2A1E", -4, 1)
        return out

    # 10. Гриша: окошко открывается — там крошечный сухарик
    def g_tiny(st):
        t = st["t"]
        e = dict(eyes="open", brows="worried", mouth="o" if st["talk"] else "wavy", sweat=True)
        w = bg(st) + gang(dict(Q, look=(1, 0)), dict(eyes="happy", brows="smug", mouth="smirk", look=(1, 0)), e, dict(Q, look=(-1, 0)), glow=0.4, st=st)
        q = ease(t / 0.35)
        cx, cy = G_ + 30 * q, CY - 112 * GS - 70 * q
        w += toast_slice(cx - 14, cy - 12, 28, 30) + (sparkle(cx + 26, cy - 10, 10) if t > 0.35 else "")
        w += f'<circle cx="{cx}" cy="{cy+4}" r="{60 + 6*math.sin(t*8):.0f}" fill="none" stroke="#E04A3A" stroke-width="8" opacity="{q:.2f}"/>'
        out = cam(w, G_ - 30, 2.1, st, 0.1)
        out += title("СУХАРИК", 1720, 120, "#FF9F43", 5, 1)
        return out

    # 11. Палыч пробует и выносит вердикт
    def pal_judge(st):
        t = st["t"]
        e = blink(st, dict(eyes="half", brows="flat", mouth="wavy"), 4.0)
        if st["talk"]:
            e = dict(e, mouth="open")
        late = t > st_len["B09"] - 0.7
        if late:
            e = dict(eyes="happy", brows="arch", mouth="smile")
        r = floor_room(False) + palych(*FR, e)
        out = camera(r, 540, 700, 1.15, ay=900)
        if late:
            out += title("НИЧЬЯ!", 1700, 170, "#FFD43B", -6, 1 + 0.3 * max(0, 1 - (t - st_len["B09"] + 0.7) / 0.2))
        return out

    # 12. Гриша снимает очки и просит научить
    def g_ask(st):
        t = st["t"]
        e = talkm(st, blink(st, dict(eyes="open", brows="worried", mouth="smile", look=(-1, 0))))
        w = bg(st) + gang(t_=dict(eyes="wide", brows="arch", mouth="o", look=(1, 0)), g=e, shades=False, gtiny=False, glow=0.7, st=st)
        w += toast_slice(T_ - 92, CY - 355, 80, 160, True) + toast_slice(T_ + 8, CY - 355, 80, 160, True)
        return cam(w, (T_ + G_) / 2, 1.55, st, 0.05)

    # 13. Тоша: «Ладно, малой» — дружба
    def t_ok(st):
        t = st["t"]
        e = talkm(st, blink(st, dict(eyes="half", brows="smug", mouth="smile", look=(1, 0))))
        g = dict(eyes="happy", brows="arch", mouth="smile")
        w = bg(st) + gang(dict(eyes="happy", mouth="smile"), e, g, dict(eyes="heart", mouth="lsmile"), shades=False, tshine=True, st=st)
        w += toast_slice(T_ - 92, CY - 355, 80, 160, True) + toast_slice(T_ + 8, CY - 355, 80, 160, True)
        w += sparkle((T_ + G_) / 2, CY - 470, 34 + 6 * math.sin(t * 6)) + float_hearts((T_ + G_) / 2, CY - 420, t, 3, 90, 7)
        return cam(w, (T_ + G_) / 2, 1.4 - 0.15 * ease(st["p"]), st, 0.0)

    def end(st):
        t = st["t"]
        w = vs_bg(t * 0.3)
        w += tosha(305, 1500, dict(eyes="happy", brows="arch", mouth="smile", look=(1, 0)), bob(st, 6), 1.65, -150, True)
        w += grisha(800, 1500, dict(eyes="happy", brows="arch", mouth="smile"), bob(st, 6), 1.3, False, 1.0, t)
        w += name_tag(280, 1640, "ТОША", "#4A6278", -5) + name_tag(800, 1640, "ГРИША", "#E67E22", 5)
        return w + title("VS", 800, 200, "#FFF3A0", -8, 1)

    st_len = {}
    B04 = Shot(pal_start, "B04", "palych", "Судить буду я. На старт… внимание… МАРШ!", lead=0.2, tail=0.4, music="drama")
    st_len["B04"] = B04.lead + B04.speech
    B04.sfx.append((st_len["B04"] - 0.6, bang() * 0.5))
    B09 = Shot(pal_judge, "B09", "palych", "Хм. Угольки… и сухарик. Ничья!", lead=0.2, tail=0.5, sfx=[(0.1, crunch())], music="play")
    st_len["B09"] = B09.lead + B09.speech
    B09.sfx.append((st_len["B09"] - 0.7, ding()))

    race_dur = 2.4

    def race_w(st):
        st["dur"] = race_dur
        return race(st)

    FX_ = dict(lead=0.1, tail=0.25)
    shots = [
        Shot(hook, "B01", "kipish", "БИТВА ТОСТОВ! Тоша против Гриши!", lead=0.05, tail=0.3, sfx=[(0.0, bang() * 0.6), (0.05, whoosh(0.4))], music="drama"),
        Shot(t_proud, "B02", "tosha", "Я тосты жарю тридцать лет!", **FX_, music="play"),
        Shot(g_cool, "B03", "grisha", "А я — со вторника.", lead=0.1, tail=0.45, sfx=[(0.0, gliss())]),
        B04,
        Shot(race_w, dur=race_dur, sfx=[(0.0, tick()), (0.8, tick()), (1.6, tick())]),
        Shot(ka_cheer, "B05", "kapa", "Гриша, давай!", **FX_, sfx=[(0.0, chime())]),
        Shot(t_capa, "B06", "tosha", "Капа?!", lead=0.05, tail=0.35, sfx=[(0.0, record_scratch())]),
        Shot(t_pop, dur=2.3, sfx=[(0.0, ding()), (0.05, pop(600)), (0.1, whoosh(0.5)), (1.4, thump(0.5)), (1.45, tone_sweep(2000, 400, 0.6, 0.06))], music="none"),
        Shot(t_crust, "B07", "tosha", "Это… такая хрустящая корочка.", **FX_, sfx=[(0.0, tone_sweep(600, 200, 0.5, 0.1))], music="play"),
        Shot(g_tiny, "B08", "grisha", "Ой… он усох.", lead=0.45, tail=0.5, sfx=[(0.0, ding()), (0.1, pop(1400))]),
        B09,
        Shot(g_ask, "B10", "grisha", "Тоша… научишь меня?", lead=0.2, tail=0.3, music="romance"),
        Shot(t_ok, "B11", "tosha", "Ладно, малой. Смотри и учись.", lead=0.1, tail=0.6, sfx=[(0.0, chime())]),
    ]
    build_episode(NAME, shots, "Кто лучше: Тоша или Гриша?", {2: COL["tosha"], 4: COL["grisha"]}, end)

if __name__ == "__main__":
    for e in sys.argv[1:]:
        {"dieta": dieta, "gromche": gromche, "selfi": selfi, "wifi": wifi, "santa": santa, "novenkaya": novenkaya, "novenkaya2": novenkaya2, "kofein": kofein, "nochnaya": nochnaya, "gudzilla": gudzilla_ep, "novyi_god": novyi_god, "korobka": kto_v_korobke, "vs": grisha_vs_tosha}[e]()
