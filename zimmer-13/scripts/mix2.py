"""Episode 2 sound design + mix -> build/ep2/audio_raw.wav"""
import os
from story2 import START, END_BLACK, CARD, DUR, CUTS, SLAM, LOCK, BUZZ1, LID, FLIP, STEPS, DOOR_OPEN, RING
os.environ["MIX_DUR"] = str(DUR)
from sfx import *

def breath(dur, rate=2.6, g=1.0):
    o = np.zeros(int(dur * SR)); t = 0.0
    while t < dur - 0.4:
        for dt, ln, fc in ((0, 0.32, 1400), (0.38, 0.28, 900)):
            n = int(ln * SR); x = lp(rng.standard_normal(n), fc) * np.sin(np.pi * np.arange(n) / n) ** 2 * 0.35
            i = int((t + dt) * SR); o[i:i + n] += x[:len(o) - i]
        t += 1 / rate * 2
    return o * g
def drip(): return pad(tone(1400, 0.08, 40) * 0.3, tone(2100, 0.05, 60) * 0.15)
def wood_step(): return pad(tone(90, 0.18, 22), noise(0.1, 700, 35) * 0.6) * 0.7
def ringtone(dur):
    o = np.zeros(int(dur * SR)); seq = (987.8, 1318.5, 1174.7, 1568.0)
    for r in range(int(dur / 1.2)):
        for i, f in enumerate(seq):
            x = pad(tone(f, 0.16, 14), tone(f * 2, 0.12, 20) * 0.2) * 0.45; j = int((r * 1.2 + i * 0.14) * SR); o[j:j + len(x)] += x[:len(o) - j]
    return o
def paper(dur=0.35): n = int(dur * SR); return lp(rng.standard_normal(n), 3500) * np.abs(np.sin(np.linspace(0, 7 * np.pi, n))) * np.exp(-np.linspace(0, 3, n)) * 0.4
def sad_pad(t0, t1, g=1.0):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR; y = np.zeros(n)
    for k, ch in enumerate(((220, 261.6, 329.6), (174.6, 220, 261.6), (196, 246.9, 293.7), (164.8, 207.7, 246.9))):
        a, b = int(k * n / 4), int((k + 1) * n / 4); s = tt[a:b]
        seg = sum(np.sin(2 * np.pi * f * s) + 0.3 * np.sin(4 * np.pi * f * s) for f in ch) / 3
        y[a:b] += seg * np.clip((s - s[0]) / 0.6, 0, 1) * np.clip((s[-1] - s) / 0.6, 0, 1)
    return y * np.clip(tt / 1.5, 0, 1) * np.clip((t1 - t0 - tt) / 1.0, 0, 1) * 0.05 * g

# ---- music / ambience
put(drone(0.0, 8.0, 55, 1.1), 0.0)
music_box(0.5, [(0, 659.3), (0.55, 622.3), (1.1, 659.3), (1.65, 493.9), (2.6, 523.3), (3.15, 440), (4.5, 659.3), (5.05, 622.3), (5.6, 659.3), (6.15, 493.9)], 0.32)
put(paper(0.5), 1.0, 0.3); put(paper(0.4), 4.2, 0.25)
put(drone(7.8, 20.2, 46.25, 1.2, 0.05), 7.8)
put(drone(20.0, 34.9, 41.2, 1.0, 0.04), 20.0)
nn = int((END_BLACK - 20.0) * SR); put(lp(rng.standard_normal(nn), 250) * 0.03, 20.0)            # cellar air
for k in range(26): put(drip(), 20.4 + k * 1.63 + rng.uniform(0, 0.5), 0.25, pan=rng.uniform(-0.6, 0.6))
put(drone(34.8, 50.2, 36.7, 1.3, 0.2), 34.8); put(heart(5.0), 34.9, 0.85)
put(sad_pad(49.6, 60.6, 1.3), 49.6); put(drone(49.6, 60.6, 41.2, 0.6), 49.6)
put(drone(60.2, END_BLACK + 0.1, 36.7, 1.3, 0.3), 60.2)
put(drone(CARD - 0.6, DUR, 55, 0.8), CARD - 0.6); put(heart(DUR - CARD), CARD, 0.6)
music_box(CARD + 0.2, [(0, 659.3), (0.6, 622.3), (1.2, 659.3), (1.8, 493.9)], 0.3)

# ---- sfx
put(whoosh(0.7), 0.0, 0.25)
put(sting(), 6.55, db(-6))
for k in range(9): put(pad(noise(0.07, 600, 40) * 0.8, tone(75, 0.1, 30) * 0.6), 7.95 + k * 0.23, 0.55, pan=0.1)   # running
put(breath(2.6, 3.4, 0.9), 7.9)
put(boom()[: int(0.8 * SR)] * 0.8, SLAM); put(knock() * 1.2, SLAM)
put(pad(tone(2100, 0.03, 120) * 0.5, noise(0.04, 3500, 90) * 0.6), LOCK, 0.8); put(pad(tone(2100, 0.03, 120) * 0.5, noise(0.04, 3500, 90) * 0.6, tone(95, 0.12, 30) * 0.6), LOCK + 0.14, 0.9)
put(breath(3.0, 2.4, 0.8), 10.2)
put(buzz(), BUZZ1, db(-2))
for k in range(9): put(wood_step(), 20.15 + k * 0.38, 0.55); put(creak(0.5), 20.2 + k * 0.38, 0.12 * (k % 3 == 0))
put(creak(1.3), LID[0], 0.6); put(noise(0.4, 2000, 6) * 0.15, LID[1] - 0.2)
put(paper(0.45), 27.0, 0.4); put(paper(0.5), FLIP[0], 0.5); put(sting(), FLIP[1], db(-7))
for s in STEPS: put(wood_step(), s, 0.9, pan=0.5)
put(creak(1.1), DOOR_OPEN - 0.1, 0.55, pan=0.5); put(sting(), DOOR_OPEN + 0.4, db(-1))
for c in CUTS: put(whoosh(0.35), c - 0.15, 0.06)
put(ringtone(2.5), RING, 0.6); put(buzz(), RING + 0.4, db(-4))
put(powerdown(), END_BLACK - 0.4, 0.6); put(boom(), END_BLACK, 1.0)

# ---- voices + ducking
duck = np.ones(N)
for k, st in START.items():
    v = rd(f"build/ep2/vo_{k}.wav"); put(v, st, db(2.0 + dict(m2=6.0, mia1=2.0, mia2=2.0).get(k, 0.0)), bus="v")
    i0, i1 = int((st - 0.1) * SR), int((st + len(v) / SR + 0.2) * SR); duck[max(0, i0):min(N, i1)] = 0.6
from scipy.ndimage import uniform_filter1d
duck = uniform_filter1d(duck, int(0.15 * SR))
out = BUS["m"] * db(-3) * duck[:, None] + BUS["v"]
pk = np.abs(out).max(); out = out / pk * 0.89
with wave.open("build/ep2/audio_raw.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("peak", pk)
