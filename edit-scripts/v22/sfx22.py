"""Few, varied sound effects for v22 (no music): scene changes, cards, confetti."""
import numpy as np, wave
SR = 48000; DUR = 30.1217 + 2.2; n = int(DUR * SR); rng = np.random.default_rng(22); out = np.zeros((n, 2))
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def place(sig, t, db):
    s = int(t * SR); g = 10 ** (db / 20); e = min(n, s + len(sig))
    if e > s: out[s:e] += np.stack([sig[:e - s], sig[:e - s]], 1) * g
def whoosh(d=0.5):
    m = int(d * SR); t = np.linspace(0, 1, m); y = rng.standard_normal(m); y = y - lp(y, 300.0); y = lp(y, 4000.0) * np.sin(np.pi * t) ** 2; return y / np.abs(y).max()
def pop(f=600):
    m = int(0.18 * SR); t = np.arange(m) / SR; y = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.exp(-t * 40))) / SR) * np.exp(-t * 22); return y / np.abs(y).max()
def impact(f=48):
    m = int(1.0 * SR); t = np.arange(m) / SR; y = np.sin(2 * np.pi * np.cumsum(f + 55 * np.exp(-t * 18)) / SR) * np.exp(-t * 4); return y / np.abs(y).max()
def chime():
    m = int(1.2 * SR); t = np.arange(m) / SR; y = sum(np.sin(2 * np.pi * f0 * np.clip(t - d, 0, None)) * np.exp(-np.clip(t - d, 0, None) * 5) * (t >= d) for f0, d in ((1046.5, 0), (1318.5, .08), (1568, .16), (2093, .24)))
    return y / np.abs(y).max()
def crackle(d=1.6):
    m = int(d * SR); y = np.zeros(m); idx = rng.integers(0, m, 260); y[idx] = rng.uniform(-1, 1, 260); y = lp(y, 6000.0); return y / np.abs(y).max()
place(whoosh(0.4), 0.0, -22); place(impact(52), 0.15, -16); place(pop(560), 1.7, -18); place(pop(700), 3.6, -21)
place(whoosh(0.5), 6.2, -22); place(impact(44), 6.43, -18)
for t, f in ((9.86, 520), (10.28, 640), (11.06, 760)): place(pop(f), t, -19)
place(pop(880), 12.86, -18); place(whoosh(0.5), 16.2, -22); place(impact(56), 16.4, -17); place(pop(600), 17.6, -19)
place(whoosh(0.4), 25.0, -23); place(chime(), 28.12, -20); place(crackle(), 28.12, -26)
place(impact(40), 30.12, -16); place(chime(), 30.25, -22); place(crackle(), 30.25, -27)
out = np.clip(out, -1, 1)
with wave.open("sfx.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("sfx ok")
