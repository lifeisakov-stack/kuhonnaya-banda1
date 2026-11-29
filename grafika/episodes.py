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


if __name__ == "__main__":
    for e in sys.argv[1:]:
        {"dieta": dieta, "gromche": gromche, "selfi": selfi}[e]()
