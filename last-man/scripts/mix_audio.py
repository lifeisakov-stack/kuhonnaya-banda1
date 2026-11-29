# Mixes narration + music + sfx exactly as Video.tsx places them -> out/mix.wav
import json, numpy as np, soundfile as sf, librosa
SR=44100; FPS=30; LEAD=4
E={'s02':.3,'s13':.5,'s22':.4,'s30':.2,'s38':.3,'s46':.5,'s47':2.5}
T=json.load(open('src/timings.json'))
acc=0; st=[]
for t in T:
    st.append(acc); acc+=int(np.ceil((t['dur']+.35+E.get(t['id'],0))*FPS))+LEAD
N=int(acc/FPS*SR)
vo=np.zeros(N)
for t,s in zip(T,st):
    y,_=librosa.load(f"public/audio/{t['id']}.wav",sr=SR)
    i=int((s+LEAD)/FPS*SR); y=y[:N-i]; vo[i:i+len(y)]+=y
def load(p):
    y,_=librosa.load(p,sr=SR,mono=True); y=np.pad(y,(0,max(0,N-len(y))))[:N]; return y
music=load('public/music.wav'); sfx=load('public/sfx.wav')
# duck music under voice
envv=np.convolve(np.abs(vo),np.ones(SR//10)/(SR//10),'same')
duck=np.where(envv>0.01,0.75,1.0); duck=np.convolve(duck,np.ones(SR//4)/(SR//4),'same')
mix=vo+music*0.11*duck+sfx*0.5
mix/=max(1,np.abs(mix).max()/0.98)
sf.write('out/mix.wav',np.stack([mix,mix],1).astype(np.float32),SR)
print('frames',acc,'sec',acc/FPS)
