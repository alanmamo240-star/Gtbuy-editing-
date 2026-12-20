import numpy as np, wave, json, subprocess
SR=48000; tl=json.load(open("tl.json")); st=tl["starts"]; n=int(tl["total"]*SR); TV=st[-1]
import re; SEGS=eval(re.search(r"SEGS\s*=\s*(\[.*?\])\n",open("render30.py").read(),re.S).group(1))
def r(f):
    w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
a=r("src_a.wav")
def cut(t0,t1): return a[int(t0*SR):int(t1*SR)].copy()
def xf(x,y,k=int(.06*SR)):
    r_=np.linspace(0,1,k); return np.concatenate([x[:-k],x[-k:]*(1-r_)+y[:k]*r_,y[k:]])
out=np.zeros(n); F=int(.015*SR)
for k,(i,o) in enumerate(SEGS):
    if (i,o)==(24.90,27.80):   # Sprache 25.4-27.6 -> mit Bank-Atmo ohne Sprache auffuellen
        seg=xf(xf(cut(24.90,25.38),cut(22.35,23.60)),cut(28.0,29.25))[:int((o-i)*SR)]
    elif (i,o)==(12.45,13.35): seg=cut(12.45,13.25); seg=np.concatenate([seg,np.zeros(int(.1*SR))])
    else: seg=cut(i,o)
    m=min(len(seg),int((st[k+1]-st[k])*SR)+F); seg=seg[:m].copy()
    seg[:F]*=np.linspace(0,1,F); seg[-F:]*=np.linspace(1,0,F)
    s=int(st[k]*SR); e=min(n,s+len(seg)); out[s:e]+=seg[:e-s]
# Atmo leicht ausblenden in die Endkarte
fo=int(.5*SR); s=int(TV*SR); out[s-fo:s]*=np.linspace(1,0.15,fo); out[s:]*=0.15*np.exp(-np.arange(n-s)/SR*3)
with wave.open("amb_raw.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
