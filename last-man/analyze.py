import sys, numpy as np, librosa
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
for f in sys.argv[1:]:
    y, sr = librosa.load(f, sr=16000)
    f0, vf, _ = librosa.pyin(y, fmin=60, fmax=400, sr=sr)
    f0 = f0[~np.isnan(f0)]
    rms = librosa.feature.rms(y=y)[0]
    segs, _ = m.transcribe(y, beam_size=1)
    txt = " ".join(s.text.strip() for s in segs)
    words = len(txt.split()); dur = len(y)/sr
    print(f"{f}: dur={dur:.1f}s wpm={words/dur*60:.0f} f0_med={np.median(f0):.0f}Hz f0_std={np.std(f0):.0f} rms_cv={rms.std()/rms.mean():.2f}\n   {txt}")
