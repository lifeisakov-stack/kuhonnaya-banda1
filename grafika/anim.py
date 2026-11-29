# Анимация серий «Кухонной банды»: SVG-кадры -> PNG -> MP4
import os, sys, math, json, hashlib, subprocess, shutil
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from geroi import *

FPS = 30
SR = 24000
AUD = "/home/claude/tts/audio"


# ------------------------------------------------------------ аудио-утилиты
def load(name):
    a, sr = sf.read(f"{AUD}/{name}.wav", dtype="float32")
    if a.ndim > 1:
        a = a.mean(1)
    if sr != SR:
        import scipy.signal as ss
        a = ss.resample_poly(a, SR, sr).astype(np.float32)
    # обрезать тишину по краям
    env = np.abs(a)
    thr = max(0.02, env.max() * 0.04)
    idx = np.where(env > thr)[0]
    if len(idx):
        a = a[max(0, idx[0] - 600): idx[-1] + 1200]
    return a / max(0.05, np.abs(a).max()) * 0.85


def rms_track(a):
    hop = SR // FPS
    n = int(math.ceil(len(a) / hop))
    r = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop] ** 2) + 1e-9) for i in range(n)])
    return r / max(1e-6, r.max())


def tone_sweep(f0, f1, dur, vol=0.3):
    t = np.linspace(0, dur, int(SR * dur), False)
    f = np.linspace(f0, f1, len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, np.minimum(t / 0.05, (dur - t) / 0.1))
    return (np.sin(ph) * env * vol).astype(np.float32)


def whistle(dur=1.4):
    t = np.linspace(0, dur, int(SR * dur), False)
    f = 1800 + 250 * np.sin(2 * np.pi * 3 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, np.minimum(t / 0.2, (dur - t) / 0.3))
    noise = np.random.RandomState(1).randn(len(t)) * 0.03
    return ((np.sin(ph) * 0.18 + noise) * env).astype(np.float32)


def click(vol=0.6):
    n = int(SR * 0.06)
    rs = np.random.RandomState(2)
    e = np.exp(-np.linspace(0, 12, n))
    return (rs.randn(n) * e * vol).astype(np.float32)


def bang():
    n = int(SR * 0.45)
    rs = np.random.RandomState(3)
    t = np.linspace(0, 0.45, n)
    low = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9)
    return ((rs.randn(n) * np.exp(-t * 18) * 0.5 + low * 0.8) * 0.8).astype(np.float32)


def snore(dur=2.4):
    t = np.linspace(0, dur, int(SR * dur), False)
    rs = np.random.RandomState(4)
    n = rs.randn(len(t))
    # грубый низкочастотный «хрррр»: шум, модулированный 28 Гц, плюс гул
    mod = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t))) * (0.4 + 0.6 * np.sin(np.pi * (t % 1.2) / 1.2) ** 2)
    k = np.ones(40) / 40
    lowpass = np.convolve(n, k, mode="same")
    s = lowpass * mod * 3 + np.sin(2 * np.pi * 90 * t) * mod * 0.25
    return (s / np.abs(s).max() * 0.55).astype(np.float32)


def pop(f=900):
    return tone_sweep(f, f * 1.6, 0.12, 0.25)


def whoosh(dur=0.35):
    n = int(SR * dur)
    rs = np.random.RandomState(5)
    t = np.linspace(0, 1, n)
    e = np.sin(np.pi * t) ** 2
    s = np.convolve(rs.randn(n), np.ones(8) / 8, mode="same") * e * 0.4
    return s.astype(np.float32)


# ------------------------------------------------------------ движок
class Shot:
    def __init__(self, build, line=None, who=None, text=None, hi_words=None, dur=None, sfx=(), lead=0.15, tail=0.4, sub_pos="top", sub_text=None):
        self.build, self.line, self.who, self.text = build, line, who, text
        self.sfx, self.lead, self.tail, self.sub_pos = list(sfx), lead, tail, sub_pos
        self.sub_text = sub_text  # (text, word, who) для немой реплики
        if line:
            self.a = load(line)
            self.rms = rms_track(self.a)
            self.speech = len(self.a) / SR
            self.dur = dur or (lead + self.speech + tail)
        else:
            self.a, self.rms, self.speech = None, None, 0
            self.dur = dur


def word_times(text, start, speech):
    ws = text.split()
    wts = [max(2, len(w.strip(".,!?…—«»-"))) + 1.5 for w in ws]
    tot = sum(wts)
    t, out = start, []
    for w in wts:
        out.append(t)
        t += speech * w / tot
    return ws, out


def build_episode(name, shots, end_text, end_hi, end_build):
    outdir = f"/home/claude/work/render/{name}"
    if os.path.exists(outdir):
        shutil.rmtree(outdir)
    os.makedirs(outdir + "/png")
    shots = shots + [Shot(end_build, dur=3.6, sfx=[(0.0, pop(700))])]
    total = sum(s.dur for s in shots)
    audio = np.zeros(int(SR * (total + 0.5)), np.float32)
    frames_svg = []
    t0 = 0.0
    for si, sh in enumerate(shots):
        if sh.line:
            st = int((t0 + sh.lead) * SR)
            audio[st: st + len(sh.a)] += sh.a
        for (off, clip) in sh.sfx:
            st = int((t0 + off) * SR)
            audio[st: st + len(clip)] += clip[: max(0, len(audio) - st)]
        nf = int(round(sh.dur * FPS))
        if sh.line:
            ws, wt = word_times(sh.text, sh.lead, sh.speech)
        for f in range(nf):
            t = f / FPS
            talk = False
            if sh.line:
                k = int((t - sh.lead) * FPS)
                if 0 <= k < len(sh.rms):
                    # рот открыт при громкости и «мигает» для живости
                    talk = sh.rms[k] > 0.18 and (k // 3) % 2 == 0 or sh.rms[k] > 0.6
            st = dict(t=t, p=t / sh.dur, talk=talk, speaking=bool(sh.line) and sh.lead <= t <= sh.lead + sh.speech, last=si == len(shots) - 1)
            world = sh.build(st)
            ov = ""
            if sh.line:
                hi = 0
                for i, w0 in enumerate(wt):
                    if t >= w0:
                        hi = i
                if t >= sh.lead + sh.speech:
                    hi = len(ws) - 1
                ov = subtitle(ws, hi, COL[sh.who], 1580 if sh.sub_pos == "bottom" else (195 if sh.sub_pos == "top" else sh.sub_pos))
            elif sh.sub_text:
                tx, wd, wh = sh.sub_text
                w_ = tx.split()
                ov = subtitle(w_, next((i for i, x in enumerate(w_) if wd in x), 0), COL[wh], 1580 if sh.sub_pos == "bottom" else 195)
            if st["last"]:
                ov = subtitle(end_text.split(), end_hi, "", 195, extra="Пишите в комментариях ↓")
            frames_svg.append(world_wrap(world) + ov + "</svg>" if False else frame(world, ov, NIGHT.get(name, False) and not st.get("noTint")))
        t0 += sh.dur
    # рендер с пропуском одинаковых кадров
    uniq, order = {}, []
    for s in frames_svg:
        h = hashlib.md5(s.encode()).hexdigest()
        if h not in uniq:
            uniq[h] = len(uniq)
            open(f"{outdir}/png/u{uniq[h]:05d}.svg", "w").write(s)
        order.append(uniq[h])
    print(name, "frames", len(order), "unique", len(uniq), flush=True)
    subprocess.run(f"ls {outdir}/png/*.svg | xargs -P 2 -I{{}} sh -c 'rsvg-convert -w {W} -h {H} \"{{}}\" -o \"${{0%.svg}}.png\"' {{}}", shell=True, check=True)
    lst = open(f"{outdir}/list.txt", "w")
    for i in order:
        lst.write(f"file 'png/u{i:05d}.png'\nduration {1/FPS:.6f}\n")
    lst.write(f"file 'png/u{order[-1]:05d}.png'\n")
    lst.close()
    audio = np.clip(audio[: int(SR * total)], -1, 1)
    sf.write(f"{outdir}/audio.wav", audio, SR)
    out = f"/home/claude/work/{name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{outdir}/list.txt", "-i", f"{outdir}/audio.wav",
                    "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print("done", out, flush=True)


def world_wrap(w):
    return w


NIGHT = {}
