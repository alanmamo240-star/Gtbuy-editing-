import numpy as np, wave
SR=48000; N=422; DUR=N/30; n=int(DUR*SR); rng=np.random.default_rng(28); out=np.zeros((n,2))
def lp(x,fc):
    a=np.exp(-2*np.pi*fc/SR); y=np.empty_like(x); z=0.0
    for i in range(len(x)): z=(1-a)*x[i]+a*z; y[i]=z
    return y
def place(sig,t,db):
    s=int(t*SR); g=10**(db/20); e=min(n,s+len(sig)); out[s:e]+=np.stack([sig[:e-s]]*2,1)*g
def pop(f):
    m=int(.16*SR); t=np.arange(m)/SR; y=np.sin(2*np.pi*np.cumsum(f*(1+1.3*np.exp(-t*40)))/SR)*np.exp(-t*24); return y/np.abs(y).max()
def click():
    m=int(.05*SR); t=np.arange(m)/SR; y=rng.standard_normal(m)*np.exp(-t*160); y=y-lp(y,1500.); return y/np.abs(y).max()
def impact(f):
    m=int(.8*SR); t=np.arange(m)/SR; y=np.sin(2*np.pi*np.cumsum(f+50*np.exp(-t*18))/SR)*np.exp(-t*5); return y/np.abs(y).max()
def swish(d=.35):
    m=int(d*SR); t=np.linspace(0,1,m); y=rng.standard_normal(m); y=lp(y-lp(y,500.),5000.)*np.sin(np.pi*t)**2; return y/np.abs(y).max()
def chime():
    m=int(1.4*SR); t=np.arange(m)/SR; y=sum(np.sin(2*np.pi*f*np.clip(t-d,0,None))*np.exp(-np.clip(t-d,0,None)*4.5)*(t>=d) for f,d in ((880,0),(1108.7,.07),(1318.5,.14),(1760,.21))); return y/np.abs(y).max()
place(pop(520),0.02,-16); place(impact(50),0.55,-17)
place(click(),44/30,-20); place(pop(760),138/30,-21); place(click(),190/30,-19); place(pop(980),244/30,-22)
place(swish(),280/30-0.25,-24); place(impact(44),282/30,-18)
place(chime(),337/30,-19)
w=wave.open("audio.wav"); 
import subprocess
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","audio.wav","-f","s16le","-ac","2","-ar","48000","-"],capture_output=True).stdout,np.int16).reshape(-1,2).astype(np.float32)/32768
L=len(a); fade=np.ones(L); fs=int(11.3*SR); fade[fs:]=np.linspace(1,0,L-fs)**1.5
mix=out.copy(); mix[:L]+=a*fade[:,None]*0.95
mix=np.clip(mix,-1,1)
with wave.open("mix.wav","wb") as w2: w2.setnchannels(2); w2.setsampwidth(2); w2.setframerate(SR); w2.writeframes((mix*32767).astype(np.int16).tobytes())
print("ok",L/SR)
