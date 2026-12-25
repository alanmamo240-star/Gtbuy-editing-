import numpy as np, wave
SR=48000; DUR=1519/30; n=int(DUR*SR); out=np.zeros(n); rng=np.random.default_rng(31)
def lp(x,fc):
    a=np.exp(-2*np.pi*fc/SR); y=np.empty_like(x); z=0.
    for i in range(len(x)): z=(1-a)*x[i]+a*z; y[i]=z
    return y
def place(sig,t,db):
    s=int(t*SR); e=min(n,s+len(sig)); out[s:e]+=sig[:e-s]*10**(db/20)
def env(m,att,dec): t=np.arange(m)/SR; return np.minimum(t/att,1)*np.exp(-t*dec)
def norm(y): return y/np.abs(y).max()
def whoosh(d=0.5):
    m=int(d*SR); y=rng.standard_normal(m); tt=np.linspace(0,1,m); y=lp(y,1800.)-lp(y,250.); return norm(y*np.sin(np.pi*tt)**2)
def pop(f=520,d=0.12):
    m=int(d*SR); t=np.arange(m)/SR; y=np.sin(2*np.pi*np.cumsum(f*(1+1.5*np.exp(-t*60)))/SR)*env(m,.002,40); return norm(y)
def click(d=0.05):
    m=int(d*SR); y=rng.standard_normal(m)*env(m,.0005,120); y=y-lp(y,1500.); return norm(y)
def tick2():
    return np.concatenate([click(),np.zeros(int(.07*SR)),click()*0.7])
def bell(fs=(880,1320,1760),d=1.2):
    m=int(d*SR); t=np.arange(m)/SR; y=sum(np.sin(2*np.pi*f*t)*a for f,a in zip(fs,(1,.5,.25)))*env(m,.003,4.5); return norm(y)
def thump(d=0.35):
    m=int(d*SR); t=np.arange(m)/SR; y=np.sin(2*np.pi*np.cumsum(70+90*np.exp(-t*30))/SR)*env(m,.002,12); return norm(y)
place(whoosh(0.45),0.0,-24); place(pop(600),0.12,-20); place(thump(),0.45,-22)
place(click(),19.35,-20); place(pop(440,0.1),19.45,-24)
place(pop(700,0.14),35.75,-21)
place(tick2(),42.4,-21)
E0=DUR-5.0
place(whoosh(0.45),E0,-25); place(pop(500,0.1),E0+0.35,-25)
place(click(),E0+0.85,-19); place(whoosh(0.35),E0+1.3,-28)
place(click(),E0+1.95,-19); place(pop(820,0.08),E0+2.75,-23)
place(whoosh(0.35),E0+3.4,-28); place(bell(),E0+3.75,-26)
o=np.stack([out,out],1)
with wave.open("sfx.wav","wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes())
