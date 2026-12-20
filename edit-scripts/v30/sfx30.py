import numpy as np, wave, json, subprocess, sys
SR=48000; tl=json.load(open("tl.json")); DUR=tl["total"]; n=int(DUR*SR); st=tl["starts"]; TV=st[-1]
rng=np.random.default_rng(30); out=np.zeros(n)
def lp(x,fc):
    a=np.exp(-2*np.pi*fc/SR); y=np.empty_like(x); z=0.
    for i in range(len(x)): z=(1-a)*x[i]+a*z; y[i]=z
    return y
def place(sig,t,db):
    s=int(t*SR); e=min(n,s+len(sig)); out[s:e]+=sig[:e-s]*10**(db/20)
def boom(f=42,d=1.6):
    m=int(d*SR); t=np.arange(m)/SR; y=np.sin(2*np.pi*np.cumsum(f+40*np.exp(-t*14))/SR)*np.exp(-t*3.2); return y/np.abs(y).max()
def swell(d=0.9):
    m=int(d*SR); t=np.linspace(0,1,m); y=rng.standard_normal(m); y=lp(y-lp(y,300.),3500.)*t**2.5; return y/np.abs(y).max()
def load(f):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-f","s16le","-ac","1","-ar","48000","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
if sys.argv[1]=="voice":
    v1=load("vo1_F.wav"); v2=load("vo2_F.wav")
    def fade(v): k=int(.04*SR); v=v.copy(); v[:k]*=np.linspace(0,1,k); v[-k:]*=np.linspace(1,0,k); return v
    place(fade(v1),0.39,-1); place(fade(v2),st[6]+0.5,-1)
place(boom(46),st[7]+0.05,-14)
place(swell(0.7),TV-0.7,-24); place(boom(38,2.2),TV+0.15,-15)
out=np.clip(out,-1,1); o=np.stack([out,out],1)
with wave.open(sys.argv[2],"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*32767).astype(np.int16).tobytes())
