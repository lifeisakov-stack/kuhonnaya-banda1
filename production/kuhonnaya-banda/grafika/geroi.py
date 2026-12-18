# Кухонная банда — точная графика по серии 1 (kuhonnaya_banda_ep1.mp4). 1080x1920
import math, subprocess, html

W, H = 1080, 1920
OUT = "#1e1e1e"
LW = 10
SUBFONT = "Open Sans"
SUBFONT_FILE = next((f for f in ("/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf",
                                  "/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf")  # apt: fonts-open-sans
                     if __import__("os").path.exists(f)), "/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf")
import os as _os
if not _os.path.exists(SUBFONT_FILE):  # на чистом сервере: apt install fonts-open-sans
    SUBFONT_FILE = next((p for p in ("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf",
                                     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if _os.path.exists(p)), SUBFONT_FILE)
CY = 1460          # линия столешницы
BLUSH = "#F7A9A8"

COL = {"kipish": "#E04A3A", "tosha": "#4A6278", "puzya": "#2E9E44", "palych": "#2B7BD0"}
BODY = {"kipish": "#E7473B", "tosha": "#CBD3DA", "puzya": "#F4D154", "palych": "#E6EDF3"}


def esc(s):
    return html.escape(s, quote=True)


# ------------------------------------------------------------ лицо (общий стиль серии 1)
def eye(cx, cy, r, st, look, lid):
    o = OUT
    if st == "closed":
        return f'<path d="M{cx-r},{cy} Q{cx},{cy+r*0.7} {cx+r},{cy}" fill="none" stroke="{o}" stroke-width="{LW*0.9}" stroke-linecap="round"/>'
    if st == "heart":  # влюблённые глаза
        k = r / 30
        return (f'<path transform="translate({cx},{cy}) scale({k})" d="M0,26 C-52,-6 -40,-52 0,-24 C40,-52 52,-6 0,26 Z" '
                f'fill="#E8344E" stroke="{o}" stroke-width="{LW*0.7/k}" stroke-linejoin="round"/>'
                f'<ellipse cx="{cx-r*0.4}" cy="{cy-r*0.45}" rx="{r*0.22}" ry="{r*0.14}" fill="#fff" opacity="0.8"/>')
    if st == "spiral":  # глаза-спирали (серия «Кофеин»): look[0] — угол поворота в градусах
        pts = []
        for i in range(60):
            a = i / 59 * 3.2 * 2 * math.pi
            rr = r * 0.9 * i / 59
            pts.append(f"{rr*math.cos(a):.1f},{rr*math.sin(a):.1f}")
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{o}" stroke-width="{LW*0.75}"/>'
                f'<polyline transform="translate({cx},{cy}) rotate({look[0]:.0f})" points="{" ".join(pts)}" fill="none" stroke="{o}" stroke-width="{LW*0.45}" stroke-linecap="round"/>')
    if st == "happy":  # ^ ^
        return f'<path d="M{cx-r},{cy+r*0.35} Q{cx},{cy-r*0.9} {cx+r},{cy+r*0.35}" fill="none" stroke="{o}" stroke-width="{LW*0.9}" stroke-linecap="round"/>'
    px, py = cx + look[0] * r * 0.35, cy + look[1] * r * 0.35
    pr = r * (0.5 if st != "wide" else 0.36)
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{o}" stroke-width="{LW*0.75}"/>'
    if st == "half":
        py = cy + r * 0.25
    s += f'<circle cx="{px}" cy="{py}" r="{pr}" fill="{o}"/><circle cx="{px-pr*0.3}" cy="{py-pr*0.35}" r="{pr*0.3}" fill="#fff"/>'
    if st == "half":  # тяжёлое веко, как у Тоши и Палыча
        s += f'<path d="M{cx-r-6},{cy-r-8} L{cx+r+6},{cy-r-8} L{cx+r+6},{cy-r*0.05} L{cx-r-6},{cy-r*0.05} Z" fill="{lid}"/>'
        s += f'<line x1="{cx-r-4}" y1="{cy-r*0.05}" x2="{cx+r+4}" y2="{cy-r*0.05}" stroke="{o}" stroke-width="{LW*1.1}" stroke-linecap="round"/>'
    return s


def brows(lx, rx, y, r, mood):
    if mood == "none":
        return ""
    o = OUT
    s = ""
    for cx, side in ((lx, 1), (rx, -1)):
        xi, xo = cx + side * r * 0.95, cx - side * r * 0.95
        if mood == "arch":   # дуги (Палыч, удивление)
            s += f'<path d="M{cx-r*1.15},{y+r*0.35} Q{cx},{y-r*0.6} {cx+r*1.15},{y+r*0.35}" fill="none" stroke="{o}" stroke-width="{LW*1.8}" stroke-linecap="round"/>'
            continue
        a = {"angry": (0.55, -0.2), "worried": (-0.45, 0.2), "flat": (0, 0), "smug": (0.15, -0.15)}[mood]
        s += f'<line x1="{xo}" y1="{y+a[1]*r}" x2="{xi}" y2="{y+a[0]*r}" stroke="{o}" stroke-width="{LW*1.2}" stroke-linecap="round"/>'
    return s


def mouth(cx, cy, w, kind):
    o = OUT
    if kind == "line":
        return f'<line x1="{cx-w*0.45}" y1="{cy}" x2="{cx+w*0.45}" y2="{cy}" stroke="{o}" stroke-width="{LW*0.85}" stroke-linecap="round"/>'
    if kind == "smile":
        return f'<path d="M{cx-w*0.5},{cy-w*0.1} Q{cx},{cy+w*0.45} {cx+w*0.5},{cy-w*0.1}" fill="none" stroke="{o}" stroke-width="{LW*0.85}" stroke-linecap="round"/>'
    if kind == "smirk":
        return f'<path d="M{cx-w*0.5},{cy+w*0.1} Q{cx+w*0.1},{cy+w*0.35} {cx+w*0.55},{cy-w*0.2}" fill="none" stroke="{o}" stroke-width="{LW*0.85}" stroke-linecap="round"/>'
    if kind == "frown":
        return f'<path d="M{cx-w*0.45},{cy+w*0.2} Q{cx},{cy-w*0.25} {cx+w*0.45},{cy+w*0.2}" fill="none" stroke="{o}" stroke-width="{LW*0.85}" stroke-linecap="round"/>'
    if kind == "o":
        return f'<ellipse cx="{cx}" cy="{cy+w*0.08}" rx="{w*0.17}" ry="{w*0.22}" fill="#9B1C1C" stroke="{o}" stroke-width="{LW*0.6}"/>'
    if kind == "open":
        return (f'<path d="M{cx-w*0.38},{cy-w*0.05} Q{cx},{cy-w*0.12} {cx+w*0.38},{cy-w*0.05} Q{cx+w*0.3},{cy+w*0.55} {cx},{cy+w*0.55} Q{cx-w*0.3},{cy+w*0.55} {cx-w*0.38},{cy-w*0.05} Z" fill="#9B1C1C" stroke="{o}" stroke-width="{LW*0.7}" stroke-linejoin="round"/>'
                f'<ellipse cx="{cx}" cy="{cy+w*0.38}" rx="{w*0.18}" ry="{w*0.1}" fill="#F28B82"/>')
    if kind == "lsmile":  # улыбка с помадой
        return (f'<path d="M{cx-w*0.42},{cy-w*0.06} Q{cx},{cy+w*0.42} {cx+w*0.42},{cy-w*0.06} Q{cx},{cy+w*0.12} {cx-w*0.42},{cy-w*0.06} Z" '
                f'fill="#D6455D" stroke="{o}" stroke-width="{LW*0.6}" stroke-linejoin="round"/>')
    if kind == "lopen":  # открытый рот с помадой
        return (f'<path d="M{cx-w*0.32},{cy-w*0.04} Q{cx},{cy-w*0.16} {cx+w*0.32},{cy-w*0.04} Q{cx+w*0.24},{cy+w*0.44} {cx},{cy+w*0.44} Q{cx-w*0.24},{cy+w*0.44} {cx-w*0.32},{cy-w*0.04} Z" '
                f'fill="#9B1C1C" stroke="#D6455D" stroke-width="{LW*0.9}" stroke-linejoin="round"/>')
    if kind == "lkiss":  # бантик-поцелуй
        return (f'<path d="M{cx},{cy-w*0.02} q{-w*0.16},{-w*0.14} {-w*0.2},{w*0.04} q{w*0.04},{w*0.12} {w*0.2},{w*0.12} q{w*0.16},0 {w*0.2},{-w*0.12} q{-w*0.04},{-w*0.18} {-w*0.2},{-w*0.04} Z" '
                f'fill="#D6455D" stroke="{o}" stroke-width="{LW*0.55}" stroke-linejoin="round"/>')
    if kind == "whistle":
        return f'<circle cx="{cx}" cy="{cy+w*0.05}" r="{w*0.12}" fill="#9B1C1C" stroke="{o}" stroke-width="{LW*0.6}"/>'
    if kind == "wavy":
        return f'<path d="M{cx-w*0.45},{cy} q{w*0.11},{-w*0.14} {w*0.225},0 t{w*0.225},0 t{w*0.225},0 t{w*0.225},0" fill="none" stroke="{o}" stroke-width="{LW*0.8}" stroke-linecap="round"/>'
    if kind == "whisper":
        return f'<ellipse cx="{cx+w*0.12}" cy="{cy}" rx="{w*0.14}" ry="{w*0.09}" fill="#9B1C1C" stroke="{o}" stroke-width="{LW*0.55}"/>'
    if kind == "snore":
        return f'<ellipse cx="{cx}" cy="{cy+w*0.1}" rx="{w*0.3}" ry="{w*0.22}" fill="#9B1C1C" stroke="{o}" stroke-width="{LW*0.7}"/>'
    return ""


def face(cx, cy, r, gap, ex, lid, mw=None, mdy=None, blush_dx=None, brow_k=1.7):
    lx, rx = cx - gap, cx + gap
    st, look = ex.get("eyes", "open"), ex.get("look", (0, 0))
    s = ""
    if st == "wink":
        s += eye(lx, cy, r, "happy", look, lid) + eye(rx, cy, r, "open", look, lid)
    elif st == "oneopen":
        s += eye(lx, cy, r, "closed", look, lid) + eye(rx, cy, r, "half", look, lid)
    else:
        s += eye(lx, cy, r, st, look, lid) + eye(rx, cy, r, st, look, lid)
    if ex.get("lashes") and st not in ("heart",):
        for ecx, side in ((lx, -1), (rx, 1)):
            for i, a in enumerate((-35, -10, 15)):
                ang = math.radians(a - 90 + side * 40)
                x1, y1 = ecx + side * abs(math.cos(ang)) * r * 0.95, cy - abs(math.sin(ang)) * r * 0.95
                x2, y2 = ecx + side * abs(math.cos(ang)) * r * 1.45, cy - abs(math.sin(ang)) * r * 1.45
                if st in ("closed", "happy"):
                    y1, y2 = y1 + r * 0.7, y2 + r * 0.6
                s += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{OUT}" stroke-width="{LW*0.7}" stroke-linecap="round"/>'
    s += brows(lx, rx, cy - r * brow_k, r, ex.get("brows", "none"))
    bd = blush_dx if blush_dx is not None else gap + r * 0.9
    for x in (cx - bd, cx + bd):
        s += f'<ellipse cx="{x}" cy="{cy+r*1.35}" rx="{r*0.62}" ry="{r*0.36}" fill="{BLUSH}"/>'
    s += mouth(cx, cy + (mdy if mdy is not None else r * 2.1), mw or r * 2.2, ex.get("mouth", "line"))
    if ex.get("vein"):  # знак злости
        vx, vy = cx + gap + r * 1.6, cy - r * 2.4
        s += (f'<g transform="translate({vx},{vy}) rotate(20)"><path d="M-14,-4 L-4,-4 L-4,-14 M4,-14 L4,-4 L14,-4 M14,4 L4,4 L4,14 M-4,14 L-4,4 L-14,4" '
              f'fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></g>')
    if ex.get("sweat"):
        sx, sy = cx - gap - r * 1.7, cy - r * 1.2
        s += f'<path d="M{sx},{sy-22} Q{sx+14},{sy} {sx},{sy+8} Q{sx-14},{sy} {sx},{sy-22} Z" fill="#9CCFF0" stroke="{OUT}" stroke-width="4"/>'
    return s


# ------------------------------------------------------------ герои (точные формы из серии 1)
def kipish(cx, base, ex, dy=0, steam=0, s=1.0):
    """Красный круглый чайник: купол, чёрная ручка-дуга, носик слева, крышка с шариком."""
    g = f'<g transform="translate({cx},{base+dy}) scale({s})">'
    # ручка-дуга
    arc = "M-62,-185 L-62,-250 Q-62,-330 0,-330 Q62,-330 62,-250 L62,-185"
    g += f'<path d="{arc}" fill="none" stroke="{OUT}" stroke-width="34" stroke-linecap="round"/>'
    g += f'<path d="{arc}" fill="none" stroke="#3B3B3B" stroke-width="16" stroke-linecap="round"/>'
    # носик
    g += f'<path d="M-112,-70 L-185,-170 Q-192,-182 -178,-190 L-166,-196 Q-152,-200 -146,-188 L-92,-118 Z" fill="#E7473B" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
    # корпус-купол
    g += f'<path d="M-135,0 C-142,-120 -95,-190 0,-190 C95,-190 142,-120 135,0 Z" fill="#E7473B" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
    # блик
    g += f'<path d="M-95,-40 Q-102,-105 -70,-145" fill="none" stroke="#F7B4AE" stroke-width="15" stroke-linecap="round"/>'
    # крышка
    g += f'<ellipse cx="0" cy="-178" rx="72" ry="20" fill="#C0392B" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    g += f'<path d="M-16,-192 Q-16,-215 0,-215 Q16,-215 16,-192 Z" fill="{OUT}"/>'
    g += face(0, -95, 25, 42, ex, "#E7473B", mw=58, mdy=50, blush_dx=80)
    g += '</g>'
    for i in range(steam):  # пар — волнистые линии, как в серии 1
        x = cx + (-150 - i * 36) * s
        y = base + dy - 230 * s
        g += f'<path d="M{x},{y} q-14,-25 0,-50 t0,-50" fill="none" stroke="#9AAFB8" stroke-width="7" stroke-linecap="round"/>'
    return g


def toast_slice(x, y, w, h, burnt=False):
    crust, inner = ("#D9944E", "#F3D9A4") if not burnt else ("#3E2A1E", "#5A3A26")
    return (f'<path d="M{x},{y+h} L{x},{y+w*0.45} Q{x},{y} {x+w/2},{y} Q{x+w},{y} {x+w},{y+w*0.45} L{x+w},{y+h} Z" fill="{crust}" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
            f'<path d="M{x+14},{y+h} L{x+14},{y+w*0.5} Q{x+14},{y+16} {x+w/2},{y+16} Q{x+w-14},{y+16} {x+w-14},{y+w*0.5} L{x+w-14},{y+h} Z" fill="{inner}"/>')


def tosha(cx, base, ex, dy=0, s=1.0, toast_up=0, shine=False):
    """Серебристый тостер: два вертикальных тоста, рычаг справа, ручка-регулятор снизу справа."""
    g = f'<g transform="translate({cx},{base+dy}) scale({s})">'
    g += toast_slice(-92, -355 - toast_up, 80, 160)
    g += toast_slice(8, -355 - toast_up, 80, 160)
    g += f'<rect x="-148" y="-215" width="296" height="215" rx="58" fill="#CBD3DA" stroke="{OUT}" stroke-width="{LW}"/>'
    g += f'<rect x="-122" y="-185" width="14" height="120" rx="7" fill="#fff" opacity="0.9"/>'
    # рычаг
    g += f'<rect x="132" y="-160" width="26" height="100" rx="12" fill="#9AA3AB" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    g += f'<rect x="128" y="-142" width="36" height="22" rx="6" fill="#2F2F2F" stroke="{OUT}" stroke-width="{LW*0.5}"/>'
    # регулятор
    g += f'<circle cx="98" cy="-45" r="22" fill="#B4BCC4" stroke="{OUT}" stroke-width="{LW*0.7}"/><line x1="98" y1="-45" x2="98" y2="-62" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>'
    g += face(-12, -100, 26, 43, ex, "#CBD3DA", mw=60, mdy=60, blush_dx=74)
    g += '</g>'
    if shine:
        for (sx, sy, r) in ((-180, -300, 30), (185, -270, 24), (150, -360, 16)):
            g += sparkle(cx + sx * s, base + dy + sy * s, r * s)
    return g


def sparkle(x, y, r):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.32
        pts.append(f"{x+rr*math.cos(a):.1f},{y+rr*math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="#FFF3A0" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'


def puzya(cx, base, ex, dy=0, s=1.0, bubbles=True, milk=0.0, coffee=0.0):
    """Губка-брусок: жёлтая пористая часть, зелёный абразивный слой с зигзагом, боковая грань, пена сверху."""
    g = f'<g transform="translate({cx},{base+dy}) scale({s})">'
    L, R, D = -120, 120, 40       # перед: x от L до R; глубина D
    yt, yg = -170, -115           # верх зелёного, граница зелёный/жёлтый
    # боковая грань
    g += f'<path d="M{R},{yg} L{R+D},{yg-D} L{R+D},{-D} L{R},0 Z" fill="#E2B33A" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
    g += f'<path d="M{R},{yt} L{R+D},{yt-D} L{R+D},{yg-D} L{R},{yg} Z" fill="#2E8B3A" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
    for (hx, hy) in ((R+20, -60), (R+18, -25)):
        g += f'<ellipse cx="{hx}" cy="{hy}" rx="7" ry="11" fill="#C99A22"/>'
    # верхняя грань
    g += f'<path d="M{L},{yt} L{L+D},{yt-D} L{R+D},{yt-D} L{R},{yt} Z" fill="#5CB860" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
    g += f'<path d="M{L+40},{yt-12} l18,-14 l18,14 l18,-14 l18,14 l18,-14 l18,14 l18,-14 l18,14 l18,-14 l18,14" fill="none" stroke="#2E7D32" stroke-width="4"/>'
    # перед: зелёный слой
    g += f'<rect x="{L}" y="{yt}" width="{R-L}" height="{yg-yt}" fill="#4CAF50" stroke="{OUT}" stroke-width="{LW}"/>'
    zz = " ".join(f"l{12},{-26 if i%2==0 else 26}" for i in range(18))
    g += f'<path d="M{L+12},{yg-14} {zz}" fill="none" stroke="#2E7D32" stroke-width="4" stroke-linejoin="round"/>'
    # перед: жёлтая губка
    g += f'<rect x="{L}" y="{yg}" width="{R-L}" height="{-yg}" fill="#F4D154" stroke="{OUT}" stroke-width="{LW}"/>'
    for (hx, hy, rx, ry) in ((-95, -92, 10, 7), (-60, -22, 8, 6), (85, -95, 9, 6), (95, -30, 11, 8), (-100, -45, 6, 5), (10, -100, 6, 4), (55, -15, 6, 5)):
        g += f'<ellipse cx="{hx}" cy="{hy}" rx="{rx}" ry="{ry}" fill="#D9A92E"/>'
    if bubbles:
        for (bx, by, br) in ((-80, -205, 26), (-38, -222, 34), (2, -238, 22), (8, -200, 26), (62, -215, 30), (100, -200, 20)):
            g += f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#fff" stroke="#7FB2DB" stroke-width="7"/>'
    if milk > 0:  # Пузя впитала молоко: белая, с подтёками и лужицей (серия «Новенькая 2»)
        g += f'<rect x="{L}" y="{yg}" width="{R-L}" height="{-yg}" fill="#FFFFFF" opacity="{0.7*milk:.2f}"/>'
        g += f'<path d="M{R},{yg} L{R+D},{yg-D} L{R+D},{-D} L{R},0 Z" fill="#FFFFFF" opacity="{0.6*milk:.2f}"/>'
        for (dx, ln) in ((-90, 40), (-30, 62), (40, 34), (95, 55)):
            g += (f'<path d="M{dx-11},-8 L{dx-11},{ln*milk-8:.0f} Q{dx},{ln*milk+12:.0f} {dx+11},{ln*milk-8:.0f} L{dx+11},-8 Z" '
                  f'fill="#fff" stroke="#9FB8C8" stroke-width="4" opacity="{milk:.2f}"/>')
        g += f'<ellipse cx="10" cy="8" rx="{170*milk:.0f}" ry="{20*milk:.0f}" fill="#fff" stroke="#9FB8C8" stroke-width="5" opacity="{milk:.2f}"/>'
    if coffee > 0:  # Пузя впитала эспрессо: кофейная, с подтёками (серия «Кофеин»)
        g += f'<rect x="{L}" y="{yg}" width="{R-L}" height="{-yg}" fill="#8D5B3E" opacity="{0.55*coffee:.2f}"/>'
        g += f'<path d="M{R},{yg} L{R+D},{yg-D} L{R+D},{-D} L{R},0 Z" fill="#6D4C41" opacity="{0.5*coffee:.2f}"/>'
        for (dx, ln) in ((-80, 34), (-10, 52), (70, 40)):
            g += (f'<path d="M{dx-9},-8 L{dx-9},{ln*coffee-8:.0f} Q{dx},{ln*coffee+10:.0f} {dx+9},{ln*coffee-8:.0f} L{dx+9},-8 Z" '
                  f'fill="#6D4C41" stroke="{OUT}" stroke-width="3" opacity="{coffee:.2f}"/>')
    lid = "#F4D154" if milk < 0.5 else "#FBF3D9"
    if coffee > 0.5:
        lid = "#C9A46E"
    g += face(0, -60, 22, 40, ex, lid, mw=50, mdy=40, blush_dx=70)
    g += '</g>'
    return g


def palych(x0, y0, ex, open_door=False, s=1.0, cream=False, cake=False, lock=False):
    """Холодильник Палыч (отдельный план, как в серии 1). x0,y0 — левый верх."""
    w, h, fz = 650, 1480, 585
    g = f'<g transform="translate({x0},{y0}) scale({s})">'
    g += f'<rect x="0" y="0" width="{w}" height="{h}" rx="60" fill="#E6EDF3" stroke="{OUT}" stroke-width="{LW*1.1}"/>'
    g += f'<line x1="0" y1="{fz}" x2="{w}" y2="{fz}" stroke="{OUT}" stroke-width="{LW*1.1}"/>'
    g += f'<rect x="38" y="70" width="14" height="430" rx="7" fill="#fff"/>'
    for (dx, dy) in ((95, 95), (505, 85), (115, 535)):
        g += f'<circle cx="{dx}" cy="{dy}" r="11" fill="none" stroke="#9CC3DA" stroke-width="5"/>'
    # ручка морозилки
    g += f'<rect x="555" y="215" width="34" height="225" rx="17" fill="#AEB7BF" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    # лицо
    g += face(255, 305, 40, 92, ex, "#E6EDF3", mw=70, mdy=200, blush_dx=145, brow_k=2.6)
    # серые усы
    my = 432
    must = (f'<path d="M255,{my} Q215,{my-30} 160,{my-12} Q118,{my+2} 128,{my+34} Q170,{my+44} 215,{my+30} Q240,{my+22} 255,{my+12} '
            f'Q270,{my+22} 295,{my+30} Q340,{my+44} 382,{my+34} Q392,{my+2} 350,{my-12} Q295,{my-30} 255,{my} Z" fill="#9AA0A6" stroke="{OUT}" stroke-width="{LW*0.9}" stroke-linejoin="round"/>')
    g += must
    if cream:
        g += f'<path d="M150,{my-8} q18,-26 36,-2 q18,-26 36,-2 q18,-26 36,-2 q18,-26 36,-2 q18,-26 36,-2 q18,-26 36,-2" fill="#fff" stroke="{OUT}" stroke-width="6"/>'
        g += f'<circle cx="180" cy="{my-34}" r="12" fill="#E7473B" stroke="{OUT}" stroke-width="5"/>'
        g += f'<path d="M370,{my+40} q8,22 0,36 q-8,-14 0,-36" fill="#fff" stroke="{OUT}" stroke-width="5"/>'
    if not open_door:
        g += f'<rect x="555" y="655" width="34" height="335" rx="17" fill="#AEB7BF" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
        # магниты: губы и стикер
        g += f'<path d="M140,1110 Q170,1085 200,1110 Q170,1135 140,1110 Z" fill="#E04A3A" stroke="{OUT}" stroke-width="5"/>'
        g += f'<g transform="rotate(4 400 1100)"><rect x="335" y="1030" width="140" height="140" fill="#FFF3A0" stroke="{OUT}" stroke-width="{LW*0.7}"/></g>'
        if lock:
            g += f'<path d="M20,820 Q325,900 630,820" fill="none" stroke="#7A7A7A" stroke-width="22" stroke-dasharray="34 12" stroke-linecap="round"/>'
            g += f'<path d="M285,880 L285,825 Q325,770 365,825 L365,880" fill="none" stroke="{OUT}" stroke-width="24"/>'
            g += f'<path d="M285,880 L285,825 Q325,770 365,825 L365,880" fill="none" stroke="#C7C7C7" stroke-width="10"/>'
            g += f'<rect x="255" y="870" width="140" height="125" rx="20" fill="#FFC53D" stroke="{OUT}" stroke-width="{LW}"/>'
            g += f'<circle cx="325" cy="918" r="14" fill="{OUT}"/><rect x="319" y="920" width="12" height="38" fill="{OUT}"/>'
    else:
        g += f'<rect x="38" y="{fz+38}" width="{w-76}" height="{h-fz-80}" rx="22" fill="#FFF5CC" stroke="{OUT}" stroke-width="{LW}"/>'
        for sy in (fz + 360, fz + 620):
            g += f'<line x1="40" y1="{sy}" x2="{w-40}" y2="{sy}" stroke="{OUT}" stroke-width="{LW}"/>'
        if cake:
            cy = fz + 360
            # лучики
            for a in range(-70, 71, 28):
                r1, r2 = 175, 225
                ax, ay = math.sin(math.radians(a)), -math.cos(math.radians(a))
                g += f'<line x1="{325+ax*r1}" y1="{cy-60+ay*r1}" x2="{325+ax*r2}" y2="{cy-60+ay*r2}" stroke="#F5C842" stroke-width="10" stroke-linecap="round"/>'
            g += f'<ellipse cx="325" cy="{cy-6}" rx="170" ry="18" fill="#fff" stroke="{OUT}" stroke-width="6"/>'
            g += f'<path d="M185,{cy-12} L185,{cy-150} L400,{cy-150} L465,{cy-95} L465,{cy-12} Z" fill="#F8BBD0" stroke="{OUT}" stroke-width="{LW*0.8}" stroke-linejoin="round"/>'
            g += f'<path d="M400,{cy-150} q-8,40 15,62 q25,-12 50,-7" fill="none" stroke="{OUT}" stroke-width="6"/>'
            g += f'<rect x="187" y="{cy-90}" width="276" height="16" fill="#8D5B3E"/>'
            g += f'<path d="M185,{cy-150} q27,30 54,0 q27,30 54,0 q27,30 54,0 q27,30 54,0" fill="#fff" stroke="{OUT}" stroke-width="5"/>'
            g += f'<circle cx="250" cy="{cy-170}" r="17" fill="#E04A3A" stroke="{OUT}" stroke-width="5"/>'
        # молоко и йогурт, яблоко
        b = fz + 620
        g += f'<path d="M110,{b} L110,{b-150} L140,{b-185} L170,{b-150} L170,{b} Z" fill="#fff" stroke="{OUT}" stroke-width="{LW*0.7}" stroke-linejoin="round"/><path d="M110,{b-150} L140,{b-185} L170,{b-150} Z" fill="#5B9BD5" stroke="{OUT}" stroke-width="5"/>'
        g += f'<path d="M250,{b} L262,{b-95} L338,{b-95} L350,{b} Z" fill="#fff" stroke="{OUT}" stroke-width="{LW*0.7}"/><rect x="256" y="{b-112}" width="88" height="20" rx="4" fill="#E04A3A" stroke="{OUT}" stroke-width="5"/>'
        g += f'<text x="300" y="{b-38}" font-family="{SUBFONT}" font-weight="800" font-size="22" text-anchor="middle" fill="#E04A3A">КИПИШ</text>'
        g += f'<circle cx="480" cy="{b-45}" r="45" fill="#E04A3A" stroke="{OUT}" stroke-width="{LW*0.8}"/><path d="M480,{b-88} q6,-20 18,-26" fill="none" stroke="{OUT}" stroke-width="6"/>'
        # открытая дверь справа
        g += f'<path d="M{w},{fz+10} L{w+170},{fz-40} L{w+170},{h+40} L{w},{h-10} Z" fill="#DDE6EE" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
        g += f'<rect x="{w+50}" y="{fz+160}" width="40" height="130" rx="10" fill="#4CAF50" stroke="{OUT}" stroke-width="6"/>'
        g += f'<line x1="{w+15}" y1="{fz+300}" x2="{w+160}" y2="{fz+270}" stroke="{OUT}" stroke-width="7"/>'
    g += '</g>'
    return g


# ------------------------------------------------------------ фоны
def stripes(y0, y1, night=False):
    c = "#F2E1C5" if not night else "#2A3150"
    return "".join(f'<rect x="{x}" y="{y0}" width="12" height="{y1-y0}" fill="{c}"/>' for x in range(40, W, 95))


def cabinet(x, y, w, h, doors, night=False):
    base, door = ("#F2C597", "#F6CAA2") if not night else ("#5A4A44", "#64524B")
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{base}" stroke="{OUT}" stroke-width="{LW}"/>'
    dw = (w - 30) / doors
    for i in range(doors):
        dx = x + 15 + i * dw
        s += f'<rect x="{dx+6}" y="{y+16}" width="{dw-12}" height="{h-32}" rx="12" fill="{door}" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
        hx = dx + (dw - 32 if i % 2 == 0 else 26)
        s += f'<circle cx="{hx}" cy="{y+h-60 if h < 300 else y+h*0.3}" r="9" fill="{OUT}"/>'
    return s


def kitchen(night=False):
    wall = "#FFF1D8" if not night else "#323A5C"
    s = f'<rect x="0" y="0" width="{W}" height="{H}" fill="{wall}"/>' + stripes(0, 1195, night)
    # полка с банками слева
    s += f'<rect x="-10" y="455" width="310" height="22" rx="6" fill="#C98A59" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    for (jx, lc, fc) in ((10, "#E04A3A", "#BFE0F3"), (85, "#4CAF50", "#FCE9A8")):
        s += f'<rect x="{jx}" y="355" width="62" height="100" rx="10" fill="{fc}" stroke="{OUT}" stroke-width="{LW*0.7}"/><rect x="{jx-4}" y="340" width="70" height="24" rx="6" fill="{lc}" stroke="{OUT}" stroke-width="{LW*0.6}"/>'
    # полка с цветком справа
    s += f'<rect x="830" y="640" width="260" height="22" rx="6" fill="#C98A59" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    s += f'<path d="M960,560 Q930,450 990,380" fill="none" stroke="#3E8E41" stroke-width="22" stroke-linecap="round"/>'
    s += f'<path d="M985,560 Q1040,470 1075,420 Q1060,500 1000,560 Z" fill="#4CAF50" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    s += f'<path d="M945,560 Q880,470 900,420 Q930,480 965,560 Z" fill="#4CAF50" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    s += f'<path d="M915,520 L1060,520 L1040,640 L935,640 Z" fill="#E06A3A" stroke="{OUT}" stroke-width="{LW*0.8}" stroke-linejoin="round"/>'
    # верхние шкафы
    s += cabinet(-20, 670, 410, 240, 2, night) + cabinet(740, 670, 360, 240, 2, night)
    # окно
    wx, wy, ww, wh = 440, 720, 250, 225
    s += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="10" fill="{"#BDE0F3" if not night else "#101A3C"}" stroke="{OUT}" stroke-width="{LW}"/>'
    if not night:
        sx, sy = wx + 60, wy + 55
        for i in range(8):
            a = i * math.pi / 4
            s += f'<line x1="{sx+math.cos(a)*30:.1f}" y1="{sy+math.sin(a)*30:.1f}" x2="{sx+math.cos(a)*44:.1f}" y2="{sy+math.sin(a)*44:.1f}" stroke="#F5B82E" stroke-width="6" stroke-linecap="round"/>'
        s += f'<circle cx="{sx}" cy="{sy}" r="22" fill="#FFD43B" stroke="#F5A623" stroke-width="4"/>'
        s += f'<g fill="#fff" stroke="#7FB2DB" stroke-width="4"><circle cx="{wx+180}" cy="{wy+62}" r="16"/><circle cx="{wx+200}" cy="{wy+52}" r="18"/><circle cx="{wx+218}" cy="{wy+64}" r="14"/></g>'
    else:
        s += f'<circle cx="{wx+185}" cy="{wy+60}" r="30" fill="#FFF3A0" stroke="{OUT}" stroke-width="5"/><circle cx="{wx+200}" cy="{wy+50}" r="27" fill="#101A3C"/>'
        for (a, b) in ((60, 50), (90, 150), (180, 170), (40, 180)):
            s += sparkle(wx + a, wy + b, 9)
    s += f'<line x1="{wx+ww/2}" y1="{wy}" x2="{wx+ww/2}" y2="{wy+wh}" stroke="{OUT}" stroke-width="{LW}"/><line x1="{wx}" y1="{wy+wh/2+10}" x2="{wx+ww}" y2="{wy+wh/2+10}" stroke="{OUT}" stroke-width="{LW}"/>'
    cur = "#E04A3A" if not night else "#7A2A2A"
    s += f'<path d="M{wx-25},{wy-12} L{wx+12},{wy-12} L{wx+8},{wy+wh+20} L{wx-25},{wy+wh+30} Z" fill="{cur}" stroke="{OUT}" stroke-width="{LW*0.8}" stroke-linejoin="round"/>'
    s += f'<path d="M{wx+ww+25},{wy-12} L{wx+ww-12},{wy-12} L{wx+ww-8},{wy+wh+20} L{wx+ww+25},{wy+wh+30} Z" fill="{cur}" stroke="{OUT}" stroke-width="{LW*0.8}" stroke-linejoin="round"/>'
    # лампа
    s += f'<line x1="540" y1="0" x2="540" y2="10" stroke="{OUT}" stroke-width="6"/>'
    s += f'<path d="M415,82 Q420,-10 540,-12 Q660,-10 665,82 Z" fill="{"#3FA34D" if not night else "#2B5E33"}" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
    s += f'<ellipse cx="540" cy="88" rx="38" ry="18" fill="{"#FFF3A0" if not night else "#6D6D6D"}" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    # часы
    s += f'<circle cx="300" cy="1030" r="46" fill="#fff" stroke="{OUT}" stroke-width="{LW}"/>'
    hh = 2.4 if night else 4.3
    s += f'<line x1="300" y1="1030" x2="{300+math.sin(hh/12*2*math.pi)*28:.1f}" y2="{1030-math.cos(hh/12*2*math.pi)*28:.1f}" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
    s += f'<line x1="300" y1="1030" x2="300" y2="996" stroke="{OUT}" stroke-width="6" stroke-linecap="round"/>'
    # плитка-фартук
    tile, grout = ("#DDEEF5", "#BCD8E3") if not night else ("#3A4868", "#2F3A55")
    s += f'<rect x="-10" y="1195" width="{W+20}" height="{CY-1195}" fill="{tile}" stroke="{OUT}" stroke-width="{LW}"/>'
    for x in range(55, W, 95):
        s += f'<line x1="{x}" y1="1200" x2="{x}" y2="{CY}" stroke="{grout}" stroke-width="4"/>'
    for y in (1290, 1385):
        s += f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{grout}" stroke-width="4"/>'
    # кран и тарелка справа
    fp = f"M1055,{CY-30} L1055,1120 Q1055,1060 1010,1060 Q965,1060 965,1110 L965,1125"
    s += f'<path d="{fp}" fill="none" stroke="{OUT}" stroke-width="40" stroke-linecap="round"/><path d="{fp}" fill="none" stroke="#C9D3DB" stroke-width="22" stroke-linecap="round"/>'
    s += f'<path d="M985,{CY-14} Q990,1385 1060,1380 Q1120,1385 1125,{CY-14} Z" fill="#fff" stroke="{OUT}" stroke-width="{LW*0.8}"/><path d="M1005,{CY-30} Q1015,1405 1060,1402" fill="none" stroke="#9CC3DA" stroke-width="6"/>'
    s += f'<rect x="970" y="{CY-22}" width="140" height="18" rx="6" fill="#DDE3E8" stroke="{OUT}" stroke-width="{LW*0.6}"/>'
    # столешница и нижние шкафы
    top, front = ("#C98A59", "#F0B887") if not night else ("#5C4433", "#5A463B")
    s += f'<rect x="-10" y="{CY}" width="{W+20}" height="110" fill="{top}" stroke="{OUT}" stroke-width="{LW}"/>'
    s += f'<rect x="-10" y="{CY+110}" width="{W+20}" height="{H-CY-100}" fill="{front}" stroke="{OUT}" stroke-width="{LW}"/>'
    door = "#F6CAA2" if not night else "#64524B"
    for i, x in enumerate((0, 290, 660, 950)):
        s += f'<rect x="{x}" y="{CY+135}" width="{270 if i in (0,2) else 270}" height="250" rx="12" fill="{door}" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
        s += f'<circle cx="{x+(240 if i%2==0 else 30)}" cy="{CY+260}" r="9" fill="{OUT}"/>'
    return s


def floor_room(night=False):
    """План Палыча: стена в полоску и деревянный пол."""
    wall = "#FFF1D8" if not night else "#323A5C"
    s = f'<rect x="0" y="0" width="{W}" height="{H}" fill="{wall}"/>' + stripes(0, 1740, night)
    fl, ln = ("#D9A77A", "#B9875C") if not night else ("#5A4636", "#47372B")
    s += f'<rect x="-10" y="1740" width="{W+20}" height="200" fill="{fl}" stroke="{OUT}" stroke-width="{LW}"/>'
    for x in range(60, W, 140):
        s += f'<line x1="{x}" y1="1745" x2="{x-40}" y2="{H}" stroke="{ln}" stroke-width="5"/>'
    return s


# ------------------------------------------------------------ эффекты
def sfx(x, y, text, color, size=70, rot=-8):
    return (f'<text x="{x}" y="{y}" font-family="{SUBFONT}" font-weight="800" font-size="{size}" text-anchor="middle" transform="rotate({rot} {x} {y})" '
            f'fill="{color}" stroke="{OUT}" stroke-width="10" paint-order="stroke" stroke-linejoin="round">{esc(text)}</text>')


def zzz(x, y, s=1.0):
    return "".join(sfx(x + i * 42 * s, y - i * 52 * s, "z", "#BFE0F3", int((44 + i * 14) * s), -12) for i in range(3))


def heart(x, y, s):
    return f'<path transform="translate({x},{y}) scale({s})" d="M0,30 C-60,-10 -40,-60 0,-30 C40,-60 60,-10 0,30 Z" fill="#E04A3A" stroke="{OUT}" stroke-width="{6/s}"/>'


def phone(x, y, w, h, rot=0, stand=True, screen="#BDE0F3"):
    g = f'<g transform="translate({x},{y}) rotate({rot})">'
    if stand:
        g += f'<path d="M{-w*0.32},0 L{w*0.32},0 L{w*0.18},-50 L{-w*0.18},-50 Z" fill="#4E5A62" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    g += f'<rect x="{-w/2}" y="{-h-35}" width="{w}" height="{h}" rx="30" fill="#2F3438" stroke="{OUT}" stroke-width="{LW}"/>'
    g += f'<rect x="{-w/2+13}" y="{-h-22}" width="{w-26}" height="{h-26}" rx="20" fill="{screen}"/>'
    g += '</g>'
    return g


# ------------------------------------------------------------ субтитры (как в серии 1)
_F = {}


def _font(fs):
    from PIL import ImageFont
    if fs not in _F:
        f = ImageFont.truetype(SUBFONT_FILE, fs)
        try:
            f.set_variation_by_axes([700, 100])
        except Exception:
            pass
        _F[fs] = f
    return _F[fs]


def subtitle(words, hi, color, y=150, fs=58, extra=None):
    """Белая карточка с тенью. Сказанные слова — тёмные, текущее — цветом героя, будущие — серые."""
    space = _font(fs).getlength(" ")
    maxw = 860
    lines, cur, cw = [], [], 0
    for i, w in enumerate(words):
        lw = _font(fs).getlength(w)
        if cur and cw + space + lw > maxw:
            lines.append(cur); cur, cw = [], 0
        cur.append((i, w, lw)); cw += (space if len(cur) > 1 else 0) + lw
    if cur:
        lines.append(cur)
    lh = fs * 1.38
    widest = max(sum(l for _, _, l in ln) + space * (len(ln) - 1) for ln in lines)
    cw_ = widest + 80
    ch = len(lines) * lh + 40 + (60 if extra else 0)
    x0 = W / 2 - cw_ / 2
    s = f'<rect x="{x0+5}" y="{y+8}" width="{cw_}" height="{ch}" rx="20" fill="#000" opacity="0.12"/>'
    s += f'<rect x="{x0}" y="{y}" width="{cw_}" height="{ch}" rx="20" fill="#fff" stroke="#E6E6E6" stroke-width="3"/>'
    for li, ln in enumerate(lines):
        tw = sum(l for _, _, l in ln) + space * (len(ln) - 1)
        x = W / 2 - tw / 2
        ty = y + 20 + fs * 1.05 + li * lh
        for i, w, lw in ln:
            if isinstance(hi, dict):
                c = hi.get(i, "#2B2B2B")
            else:
                c = color if i == hi else ("#2B2B2B" if i < hi else "#8A8A8A")
            s += f'<text x="{x:.1f}" y="{ty:.1f}" font-family="{SUBFONT}" font-weight="700" font-size="{fs}" fill="{c}">{esc(w)}</text>'
            x += lw + space
    if extra:
        s += f'<text x="{W/2}" y="{y+ch-28}" font-family="{SUBFONT}" font-weight="700" font-size="40" text-anchor="middle" fill="#8A8A8A">{esc(extra)}</text>'
    return s


# ------------------------------------------------------------ сборка
def camera(content, fx=540, fy=1250, zoom=1.0, ay=1250):
    s = zoom
    tx = 540 - s * fx
    ty = ay - s * fy
    tx = min(0, max(W - s * W, tx))
    ty = min(0, max(H - s * H, ty))
    return f'<g transform="translate({tx:.1f},{ty:.1f}) scale({s})">{content}</g>'


def frame(world, overlay="", night=False):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + world
    if night:
        svg += f'<rect width="{W}" height="{H}" fill="#0B1030" opacity="0.22"/>'
    return svg + overlay + '</svg>'


def render(svg, path):
    tmp = path[:-4] + ".svg"
    open(tmp, "w").write(svg)
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), tmp, "-o", path], check=True)


# ------------------------------------------------------------ новогоднее (серия «Тайный Санта»)
def garland(t, y0=600, n=12, sag=55):
    """Гирлянда-провод с лампочками поперёк кадра; лампочки мигают по очереди."""
    cols = ("#FF5A4E", "#FFD43B", "#4CD964", "#5AC8FA")
    pts = []
    s = ""
    for seg in range(3):
        x0, x1 = -20 + seg * 380, 360 + seg * 380
        s += f'<path d="M{x0},{y0} Q{(x0+x1)/2},{y0+sag*2} {x1},{y0}" fill="none" stroke="{OUT}" stroke-width="5"/>'
        for i in range(1, 5):
            u = i / 5
            x = (1-u)**2*x0 + 2*u*(1-u)*(x0+x1)/2 + u*u*x1
            y = (1-u)**2*y0 + 2*u*(1-u)*(y0+sag*2) + u*u*y0
            pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        c = cols[i % 4]
        on = (int(t * 3) + i) % 3 != 0
        if on:
            s += f'<circle cx="{x:.1f}" cy="{y+22:.1f}" r="26" fill="{c}" opacity="0.35"/>'
        s += f'<rect x="{x-7:.1f}" y="{y-4:.1f}" width="14" height="12" rx="3" fill="#555" stroke="{OUT}" stroke-width="3"/>'
        s += f'<ellipse cx="{x:.1f}" cy="{y+22:.1f}" rx="11" ry="16" fill="{c if on else "#8A8A8A"}" stroke="{OUT}" stroke-width="4"/>'
    return s


def gift(x, base, w, h, color="#E04A3A", ribbon="#FFD43B", opened=False):
    """Коробка с лентой и бантом; opened — крышка сдвинута вбок, коробка пустая."""
    g = ""
    if not opened:
        g += f'<rect x="{x-w/2}" y="{base-h}" width="{w}" height="{h}" rx="8" fill="{color}" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
        g += f'<rect x="{x-w/2-8}" y="{base-h-22}" width="{w+16}" height="28" rx="6" fill="{color}" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
        g += f'<rect x="{x-12}" y="{base-h-22}" width="24" height="{h+22}" fill="{ribbon}" stroke="{OUT}" stroke-width="4"/>'
        by = base - h - 24
        g += f'<path d="M{x},{by} C{x-50},{by-45} {x-62},{by+10} {x},{by} C{x+62},{by+10} {x+50},{by-45} {x},{by} Z" fill="{ribbon}" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
    else:
        g += f'<rect x="{x-w/2}" y="{base-h*0.6}" width="{w}" height="{h*0.6}" rx="8" fill="{color}" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
        g += f'<rect x="{x-12}" y="{base-h*0.6}" width="24" height="{h*0.6}" fill="{ribbon}" stroke="{OUT}" stroke-width="4"/>'
    return g


def ribbon_bow(x, y, s=1.0, color="#E04A3A"):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M0,0 C-60,-50 -75,15 0,0 C75,15 60,-50 0,0 Z" fill="{color}" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-6,4 L-30,60 M6,4 L30,60" stroke="{color}" stroke-width="16" stroke-linecap="round"/><path d="M-6,4 L-30,60 M6,4 L30,60" stroke="{OUT}" stroke-width="3" fill="none"/>'
            f'<circle cx="0" cy="0" r="13" fill="{color}" stroke="{OUT}" stroke-width="5"/></g>')


def santa_hat(x, y, s=1.0, rot=18):
    """Колпак Деда Мороза; (x, y) — середина отворота."""
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
            f'<path d="M-120,0 Q-60,-210 70,-230 Q150,-230 165,-150 Q110,-190 80,-160 Q100,-80 120,0 Z" fill="#E04A3A" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
            f'<circle cx="168" cy="-140" r="34" fill="#fff" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
            f'<rect x="-140" y="-25" width="280" height="55" rx="27" fill="#fff" stroke="{OUT}" stroke-width="{LW}"/></g>')


# ------------------------------------------------------------ Капа — кофемашина (новая героиня, с серии «Новенькая»)
COL["kapa"] = "#C2185B"
BODY["kapa"] = "#F6C1CF"


def kapa(cx, base, ex, dy=0, s=1.0, steam=0, cup=True):
    """Розовая кофемашина: колба с зёрнами и бантиком сверху, панель-«лицо», носик и чашка с сердечком."""
    ex = dict(ex, lashes=True)
    g = f'<g transform="translate({cx},{base+dy}) scale({s})">'
    # колба с зёрнами
    g += f'<path d="M-85,-355 L-100,-440 L100,-440 L85,-355 Z" fill="#E9DDD5" stroke="{OUT}" stroke-width="{LW*0.8}" stroke-linejoin="round"/>'
    g += f'<path d="M-88,-370 L-96,-412 L96,-412 L88,-370 Z" fill="#6D4C41"/>'
    for (bx, by) in ((-60, -392), (-25, -400), (12, -390), (48, -398), (75, -388), (-42, -378), (30, -377)):
        g += f'<ellipse cx="{bx}" cy="{by}" rx="11" ry="7" fill="#8D6E63" stroke="#4E342E" stroke-width="2"/>'
    g += f'<rect x="-112" y="-462" width="224" height="28" rx="12" fill="#C2185B" stroke="{OUT}" stroke-width="{LW*0.8}"/>'
    g += ribbon_bow(-78, -458, 0.55, "#FF4F81")
    # корпус
    g += f'<rect x="-140" y="-360" width="280" height="360" rx="46" fill="#F6C1CF" stroke="{OUT}" stroke-width="{LW}"/>'
    g += f'<rect x="-118" y="-335" width="14" height="150" rx="7" fill="#fff" opacity="0.8"/>'
    # панель-лицо
    g += f'<rect x="-100" y="-335" width="200" height="150" rx="30" fill="#FFF1F5" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    g += face(0, -272, 21, 44, ex, "#FFF1F5", mw=46, mdy=44, blush_dx=72, brow_k=2.5)
    # кнопки
    for i, c in enumerate(("#FF4F81", "#FFD43B", "#7ED1F2")):
        g += f'<circle cx="{-30 + i * 30}" cy="-170" r="9" fill="{c}" stroke="{OUT}" stroke-width="4"/>'
    # ниша с носиком и чашкой
    g += f'<rect x="-100" y="-150" width="200" height="132" rx="16" fill="#4A3A3F" stroke="{OUT}" stroke-width="{LW*0.7}"/>'
    g += f'<rect x="-22" y="-150" width="44" height="30" rx="6" fill="#B0B7BE" stroke="{OUT}" stroke-width="4"/>'
    g += f'<rect x="-110" y="-24" width="220" height="16" rx="6" fill="#B0B7BE" stroke="{OUT}" stroke-width="5"/>'
    if cup:
        g += f'<path d="M-38,-92 L38,-92 L32,-26 Q30,-22 24,-22 L-24,-22 Q-30,-22 -32,-26 Z" fill="#fff" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
        g += f'<path d="M36,-80 q26,0 22,22 q-4,16 -26,12" fill="none" stroke="{OUT}" stroke-width="5"/>'
        g += f'<path transform="translate(0,-60) scale(0.32)" d="M0,30 C-60,-10 -40,-60 0,-30 C40,-60 60,-10 0,30 Z" fill="#E8344E"/>'
    g += '</g>'
    for i in range(steam):
        x = cx + (-10 + i * 22) * s
        y = base + dy - 120 * s
        g += f'<path d="M{x},{y} q-10,-18 0,-36 t0,-36" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="0.8"/>'
    return g


def light_rays(cx, cy, t, n=14, r0=160, r1=900, color="#FFF3A0", op=0.35):
    s = ""
    for i in range(n):
        a = 2 * math.pi * i / n + t * 0.4
        a2 = a + math.pi / n * 0.8
        s += (f'<path d="M{cx+math.cos(a)*r0:.0f},{cy+math.sin(a)*r0:.0f} L{cx+math.cos(a)*r1:.0f},{cy+math.sin(a)*r1:.0f} '
              f'L{cx+math.cos(a2)*r1:.0f},{cy+math.sin(a2)*r1:.0f} L{cx+math.cos(a2)*r0:.0f},{cy+math.sin(a2)*r0:.0f} Z" fill="{color}" opacity="{op}"/>')
    return s


def float_hearts(x, y, t, n=3, spread=90, seed=0):
    s = ""
    for i in range(n):
        ph = (t * 0.9 + i / n + seed * 0.13) % 1
        hx = x + math.sin(i * 2.1 + seed + t * 2) * spread * 0.5 + (i - n / 2) * spread / n
        hy = y - ph * 220
        sc = (0.6 + 0.35 * math.sin(math.pi * ph)) * (1 - ph * 0.3)
        s += f'<g opacity="{max(0, 1 - ph):.2f}">' + heart(hx, hy, sc) + '</g>'
    return s


# ------------------------------------------------------------ серия «Новенькая 2»: тост-сердечко, пузыри-сердечки, тучка, латте
def toast_heart(x, y, w=110, h=150, rot=0):
    """Тост с выжженным сердечком; (x, y) — центр."""
    g = f'<g transform="translate({x},{y}) rotate({rot})">' + toast_slice(-w / 2, -h / 2, w, h)
    g += f'<path transform="translate(0,{h*0.12:.0f}) scale({w/150:.2f})" d="M0,30 C-60,-10 -40,-60 0,-30 C40,-60 60,-10 0,30 Z" fill="#7A4524" opacity="0.9"/>'
    return g + '</g>'


def bubble_heart(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
            f'<path d="M0,30 C-60,-10 -40,-60 0,-30 C40,-60 60,-10 0,30 Z" fill="#E8F6FF" fill-opacity="0.55" stroke="#7FB2DB" stroke-width="6"/>'
            f'<path d="M-30,-22 Q-34,-36 -20,-40" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></g>')


def rain_cloud(x, y, t, w=260):
    """Грустная тучка с дождиком над головой."""
    g = ""
    for i in range(6):
        dx = -w * 0.35 + i * w * 0.14
        ph = (t * 1.6 + i * 0.37) % 1
        g += f'<line x1="{x+dx:.0f}" y1="{y+40+ph*170:.0f}" x2="{x+dx-6:.0f}" y2="{y+70+ph*170:.0f}" stroke="#6FA8DC" stroke-width="8" stroke-linecap="round" opacity="{1-ph:.2f}"/>'
    g += (f'<path d="M{x-w/2},{y+40} Q{x-w/2-30},{y} {x-w/2+20},{y-20} Q{x-w/4},{y-80} {x},{y-50} Q{x+w/4},{y-90} {x+w/2-10},{y-25} '
          f'Q{x+w/2+40},{y+5} {x+w/2},{y+40} Z" fill="#8E9AA6" stroke="{OUT}" stroke-width="{LW*0.8}" stroke-linejoin="round"/>')
    return g


def big_cup(cx, cy, s=1.0, fill=0.0, art=0.0):
    """Крупная чашка Капы: fill 0..1 — уровень кофе с пенкой, art 0..1 — проявляется латте-сердечко."""
    g = f'<g transform="translate({cx},{cy}) scale({s})">'
    g += f'<ellipse cx="0" cy="250" rx="330" ry="50" fill="#fff" stroke="{OUT}" stroke-width="{LW}"/>'
    g += f'<path d="M260,-20 q150,0 130,130 q-20,100 -170,80" fill="none" stroke="{OUT}" stroke-width="56"/>'
    g += f'<path d="M260,-20 q150,0 130,130 q-20,100 -170,80" fill="none" stroke="#fff" stroke-width="34"/>'
    g += f'<path d="M-270,-80 L270,-80 L230,200 Q222,232 190,232 L-190,232 Q-222,232 -230,200 Z" fill="#fff" stroke="{OUT}" stroke-width="{LW}" stroke-linejoin="round"/>'
    g += f'<ellipse cx="0" cy="-80" rx="270" ry="58" fill="#5D3A22" stroke="{OUT}" stroke-width="{LW}"/>'
    if fill > 0:
        g += f'<ellipse cx="0" cy="-80" rx="{250*min(1, fill*1.3):.0f}" ry="{50*min(1, fill*1.3):.0f}" fill="#C89F74"/>'
    if art > 0:
        g += f'<path transform="translate(0,-82) scale({1.6*art:.2f},{0.55*art:.2f})" d="M0,30 C-60,-10 -40,-60 0,-30 C40,-60 60,-10 0,30 Z" fill="#fff" stroke="#C9A27E" stroke-width="4"/>'
    g += f'<path transform="translate(0,90) scale(1.4)" d="M0,30 C-60,-10 -40,-60 0,-30 C40,-60 60,-10 0,30 Z" fill="#E8344E" stroke="{OUT}" stroke-width="5"/>'
    return g + '</g>'
