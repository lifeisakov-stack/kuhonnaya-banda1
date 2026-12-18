# Procedural background score + SFX, synced to src/timings.json. Output: public/music.wav, public/sfx.wav
import json, numpy as np, soundfile as sf

SR = 44100
FPS = 30
LEAD = 4
EXTRA = json.load(open('src/extra.json'))
T = json.load(open('src/timings.json'))
starts, acc = {}, 0
for t in T:
    fr = int(np.ceil((t['dur'] + 0.35 + EXTRA.get(t['id'], 0)) * FPS)) + LEAD
    starts[t['id']] = (acc / FPS, fr / FPS)
    acc += fr
TOTAL = acc / FPS + 0.5
N = int(TOTAL * SR)
rng = np.random.default_rng(7)

def env(n, a=0.005, d=0.3, s=0.0, r=0.05):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * (s + (1 - s) * np.exp(-t / max(d, 1e-4)))
    rel = int(r * SR)
    if rel and n > rel: e[-rel:] *= np.linspace(1, 0, rel)
    return e

def tone(freq, dur, kind='sine', **kw):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == 'ep':  # electric piano-ish
        w = np.sin(2*np.pi*freq*t) + 0.35*np.sin(2*np.pi*2*freq*t)*np.exp(-t*3) + 0.12*np.sin(2*np.pi*3*freq*t)*np.exp(-t*6)
    elif kind == 'pluck':
        w = np.sin(2*np.pi*freq*t) + 0.5*np.sin(2*np.pi*4*freq*t)*np.exp(-t*20)
    elif kind == 'bass':
        w = np.sin(2*np.pi*freq*t) + 0.25*np.sin(2*np.pi*2*freq*t)
    elif kind == 'pad':
        w = sum(np.sin(2*np.pi*freq*(1+dt)*t) for dt in (-0.004, 0, 0.004)) / 3
    else:
        w = np.sin(2*np.pi*freq*t)
    return w * env(n, **kw)

def add(buf, x, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    x = x[: len(buf) - i]
    buf[i:i+len(x)] += x * gain

def midi(m): return 440 * 2 ** ((m - 69) / 12)

BPM = 112
beat = 60 / BPM
bar = 4 * beat
# C major I-vi-IV-V  /  tense: Am - F - Dm - E
PROG = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
TENSE = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]

def section_of(t):
    for sid, (st, du) in starts.items():
        if st <= t < st + du: return sid
    return 's52'

calm = {'s02', 's12', 's13', 's17', 's28', 's34', 's35', 's36', 's37', 's48', 's52'}
tense = {'s04', 's05', 's06', 's07', 's09', 's10', 's11', 's14', 's15', 's16', 's38', 's44', 's46'}
nodrums = calm | {'s03', 's37', 's47'}

music = np.zeros(N)
nbars = int(TOTAL / bar) + 1
for b in range(nbars):
    t0 = b * bar
    sid = section_of(t0 + 0.01)
    chords = TENSE if sid in tense else PROG
    ch = chords[b % 4]
    soft = sid in calm
    # pad chord
    for m in ch:
        add(music, tone(midi(m), bar + 0.3, 'pad', a=0.4, d=9, s=0.6, r=0.4), t0, 0.05 if soft else 0.04)
    # EP stabs on off-beats
    if not soft:
        for k in (0.5, 1.5, 2.5, 3.5):
            for m in ch:
                add(music, tone(midi(m + 12), 0.35, 'ep', d=0.18, r=0.05), t0 + k * beat, 0.035)
    # bass
    root = ch[0] - 24
    for k in ((0, 1, 2, 3) if not soft else (0, 2)):
        add(music, tone(midi(root + (7 if k == 3 and not soft else 0)), beat * 0.9, 'bass', d=0.5, s=0.3, r=0.06), t0 + k * beat, 0.16 if not soft else 0.1)
    # marimba arpeggio 8ths
    arp = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0] + 12, ch[2]]
    for k, m in enumerate(arp):
        if soft and k % 2: continue
        add(music, tone(midi(m + 12), 0.4, 'pluck', d=0.12, r=0.05), t0 + k * beat / 2, 0.05)
    # drums
    if sid not in nodrums:
        for k in range(4):
            tt = t0 + k * beat
            n = int(0.25 * SR); t = np.arange(n) / SR
            if k in (0, 2):  # kick
                f = 110 * np.exp(-t * 25) + 45
                add(music, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14), tt, 0.32)
            else:  # clap
                cl = rng.standard_normal(n) * np.exp(-t * 28)
                add(music, np.convolve(cl, np.ones(6) / 6, 'same'), tt, 0.09)
            for h in (0, 0.5):  # shaker
                m = int(0.06 * SR)
                hh = rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 70)
                hh = hh - np.convolve(hh, np.ones(3) / 3, 'same')
                add(music, hh, tt + h * beat, 0.05)

# simple reverb
ir_n = int(1.6 * SR)
ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 3.2)
ir /= np.sqrt((ir ** 2).sum())
from numpy.fft import rfft, irfft
L = 1 << int(np.ceil(np.log2(N + ir_n)))
wet = irfft(rfft(music, L) * rfft(ir, L), L)[:N]
music = music + 0.25 * wet
# fade in/out
fi = int(1.0 * SR); fo = int(3.0 * SR)
music[:fi] *= np.linspace(0, 1, fi); music[-fo:] *= np.linspace(1, 0, fo)
music /= np.max(np.abs(music)) + 1e-9
music *= 0.9
sf.write('public/music.wav', np.stack([music, music], 1).astype(np.float32), SR)

# ---------------- SFX
sfx = np.zeros(N)
def whoosh(dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    # sweeping lowpass via moving average of varying width
    out = np.zeros(n); k = np.linspace(40, 4, n).astype(int)
    cs = np.cumsum(np.concatenate([[0], x]))
    for i in range(n):
        a = max(0, i - k[i]); out[i] = (cs[i + 1] - cs[a]) / (i + 1 - a)
    return out * np.sin(np.pi * t / dur) ** 2
W = whoosh()
for i, t in enumerate(T):
    if i == 0: continue
    add(sfx, W, starts[t['id']][0] - 0.2, 0.5)

def knock():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 180 * t) + 0.5 * rng.standard_normal(n) * np.exp(-t * 80)) * np.exp(-t * 40)
st = starts['s18'][0] + 4 / FPS
for dt in [0.05, 0.3, 0.5]:
    add(sfx, knock(), st + dt, 0.8)

def scratch():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 300 + 900 * np.abs(np.sin(2 * np.pi * 3.5 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + rng.standard_normal(n) * 0.3
    return x * env(n, a=0.01, d=1, s=1, r=0.1)
add(sfx, scratch(), starts['s02'][0] + 0.05, 0.6)

def beep(dur=0.12, fr=1800):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * fr * t)) * 0.3 * env(n, a=0.002, d=9, s=1, r=0.01)
for sid in ('s03', 's43'):
    for k in range(6):
        add(sfx, beep(), starts[sid][0] + 0.15 + k * 0.27, 0.35)

def err(fr=220):
    n = int(0.3 * SR); t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * fr * t)) * 0.25 * env(n, a=0.005, d=9, s=1, r=0.05)
s7, d7 = starts['s07']
for k in range(5):
    add(sfx, err(), s7 + d7 * 0.4 + k * 6 / FPS, 0.3)

def buzz(dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 150 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 30 * t))) * env(n, a=0.01, d=9, s=1, r=0.05)
s44, d44 = starts['s44']
for k in range(4):
    add(sfx, buzz(), s44 + 0.1 + k * 0.7, 0.4)

def ping(m):
    return tone(midi(m), 0.25, 'pluck', d=0.1, r=0.05)
s46, d46 = starts['s46']
for k in range(40):
    add(sfx, ping(84 + (k * 5) % 12), s46 + 0.15 + k * d46 * 0.85 / 40, 0.18)

def rise(dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(200 + 600 * t / dur) / SR) * (t / dur) ** 2 * 0.5
add(sfx, rise(), starts['s05'][0] + 0.1, 0.4)
add(sfx, rise(), starts['s45'][0] + 0.1, 0.4)

def chime(m):
    return tone(midi(m), 0.8, 'pluck', d=0.4, r=0.1)
for k, m in enumerate([72, 76, 79, 84]):
    add(sfx, chime(m), starts['s19'][0] + 0.25 + k * 0.08, 0.25)
    add(sfx, chime(m), starts['s28'][0] + 0.25 + k * 0.08, 0.25)
    add(sfx, chime(m), starts['s51'][0] + starts['s51'][1] * 0.5 + k * 0.08, 0.25)

sfx /= np.max(np.abs(sfx)) + 1e-9
sfx *= 0.8
sf.write('public/sfx.wav', np.stack([sfx, sfx], 1).astype(np.float32), SR)
print('music+sfx', round(TOTAL, 1), 's')
