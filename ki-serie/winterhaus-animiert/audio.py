"""Ton für 'Winterhaus' Folge 1: Stimmen (Piper TTS), synthetische Musik, Geräusche, Mix.

usage: VOICES=<ordner mit de_DE-*.onnx> python3 audio.py <out_dir>
Schreibt <out_dir>/audio.wav und <out_dir>/timeline.json (Untertitel-Zeiten).
"""
import io, json, os, subprocess, sys, wave
import numpy as np
from piper import PiperVoice
try:
    from piper import SynthesisConfig
except ImportError:
    from piper.config import SynthesisConfig

SR = 48000
TOTAL = 45.0
VOICES = os.environ.get("VOICES", "voices")
rng = np.random.default_rng(7)

# Sprecher: Stimme, Tonhöhe (Halbtöne), Tempo-Faktor (length_scale)
SPK = {
    "marco": ("thorsten-high", -0.5, 1.02),
    "julian": ("thorsten-high", -2.6, 1.3),
    "elena": ("kerstin-low", 0.0, 1.05),
}
# (start, sprecher, text, effekt)
LINES = [
    (9.0, "marco", "Sie kommen gleich. Du bist die Beste.", "room"),
    (None, "elena", "Ich weiss.", "near"),
    (18.4, "marco", "Das ist bestimmt Julian. Mein alter Freund aus München.", "off"),
    (27.0, "marco", "Julian! Komm rein, es ist eiskalt!", "room"),
    (35.2, "julian", "Elena?", "whisper"),
    (38.4, "elena", "Hallo, Julian.", "near"),
]
FX = {
    "near": "highpass=f=90,acompressor=threshold=-20dB:ratio=3:makeup=3,aecho=0.8:0.4:25:0.10",
    "room": "highpass=f=100,acompressor=threshold=-20dB:ratio=3:makeup=3,aecho=0.8:0.6:45|90:0.18|0.10",
    "off": "highpass=f=160,lowpass=f=4200,acompressor=threshold=-20dB:ratio=3:makeup=3,aecho=0.8:0.7:70|140:0.3|0.18",
    "whisper": "highpass=f=120,acompressor=threshold=-24dB:ratio=3:makeup=4,aecho=0.8:0.5:30:0.12",
}
GAIN = {"near": 1.0, "room": 0.85, "off": 0.6, "whisper": 0.75}

_cache = {}


def synth(text, spk):
    vname, semis, length = SPK[spk]
    if vname not in _cache:
        _cache[vname] = PiperVoice.load(f"{VOICES}/de_DE-{vname}.onnx")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        _cache[vname].synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=length, noise_scale=0.6, noise_w_scale=0.8))
    return buf.getvalue(), semis


def voice(text, spk, fx):
    raw, semis = synth(text, spk)
    af = f"aresample={SR},rubberband=pitch={2 ** (semis / 12):.4f},{FX[fx]},silenceremove=start_periods=1:start_threshold=-45dB"
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         input=raw, capture_output=True, check=True).stdout
    a = np.frombuffer(out, np.float32).copy()
    nz = np.where(np.abs(a) > 0.004)[0]
    if len(nz):
        a = a[: nz[-1] + int(0.3 * SR)]
    return a / (np.abs(a).max() + 1e-6) * 0.62 * GAIN[fx]


# ---------- Klang-Bausteine ----------
def t_(dur):
    return np.arange(int(dur * SR)) / SR


def lowpass(x, fc, hp=0):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / np.sqrt(1 + (f / fc) ** 4)
    if hp:
        g *= 1 - 1 / np.sqrt(1 + (f / hp) ** 4)
    return np.fft.irfft(X * g, len(x))


def place(buf, start, x, gain=1.0):
    i = int(start * SR)
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += x * gain


def piano(f, dur=3.0, vel=0.25):
    t = t_(dur)
    s = sum((0.6 ** k) * np.sin(2 * np.pi * f * (k + 1) * t * (1 + 0.0004 * k)) * np.exp(-t * (1.3 + 0.9 * k)) for k in range(6))
    att = np.clip(t / 0.004, 0, 1)
    return s * att * vel


def strings(freqs, dur, vel=0.12, swell=2.0):
    t = t_(dur)
    s = np.zeros_like(t)
    for f in freqs:
        for d in (-0.25, 0.0, 0.25):
            ph = rng.uniform(0, 1)
            s += 2 * ((f * (1 + d / 100) * t + ph) % 1) - 1
    s = lowpass(s, 900)
    env = np.clip(t / swell, 0, 1) * np.clip((dur - t) / 1.5, 0, 1)
    vib = 1 + 0.05 * np.sin(2 * np.pi * 5.2 * t)
    return s * env * vib * vel / (3 * len(freqs))


def doorbell():
    out = np.zeros(int(2.4 * SR))

    def bell(f, d):
        t = t_(1.8)
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) + 0.1 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t * d)
    place(out, 0.0, bell(659.3, 3.0), 0.35)
    place(out, 0.62, bell(523.3, 2.2), 0.35)
    return out


def noise(dur, fc, hp=0):
    return lowpass(rng.standard_normal(int(dur * SR)), fc, hp)


def creak(dur=1.3):
    t = t_(dur)
    f = 180 + 90 * np.sin(2 * np.pi * 0.9 * t) + 40 * np.sin(2 * np.pi * 7 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
    return lowpass(s, 1500, 200) * np.clip(t / 0.1, 0, 1) * np.clip((dur - t) / 0.3, 0, 1) * 0.08


def heartbeat():
    t = t_(0.9)
    th = lambda: np.sin(2 * np.pi * 52 * t_(0.25)) * np.exp(-t_(0.25) * 18)
    out = np.zeros(len(t))
    place(out, 0, th(), 0.6)
    place(out, 0.28, th(), 0.4)
    return out


NOTE = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def nf(name, octv):
    return NOTE[name] * 2 ** (octv - 4)


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)
    n = int(TOTAL * SR)
    vox = np.zeros(n)
    mus = np.zeros(n)
    sfx = np.zeros(n)

    # Stimmen + Untertitel-Zeitplan
    subs, prev_end = [], 0.0
    for start, spk, text, fx in LINES:
        a = voice(text, spk, fx)
        if start is None:
            start = prev_end + 0.45
        place(vox, start, a)
        end = start + len(a) / SR
        subs.append({"t0": round(start, 2), "t1": round(end + 0.35, 2), "spk": spk, "text": text})
        prev_end = end
        print(f"{start:6.2f}-{end:6.2f}  {spk:7s} {text}")

    # Musik: sanftes Klavier (0-17 s): Am - F - C - G
    prog = [("A", "C", "E"), ("F", "A", "C"), ("C", "E", "G"), ("G", "B", "D")]
    t = 0.6
    bar = 0
    while t < 16.6:
        ch = prog[bar % 4]
        place(mus, t, piano(nf(ch[0], 2), 3.5, 0.22))
        for k, idx in enumerate([0, 1, 2, 1, 2, 1, 0, 2]):
            octv = 4 if idx else 3
            place(mus, t + k * 0.25, piano(nf(ch[idx], octv), 2.2, 0.10 + 0.03 * (k == 0)))
        t += 2.0
        bar += 1
    # Spannung ab Türklingel / Erstarren
    place(mus, 19.6, strings([nf("A", 2), nf("E", 3)], 6.0, 0.20, 3.0))
    place(mus, 19.8, heartbeat(), 0.9)
    place(mus, 21.0, heartbeat(), 0.8)
    place(mus, 22.2, heartbeat(), 0.7)
    place(mus, 25.2, strings([nf("D", 3), nf("A", 3)], 7.4, 0.14, 2.5))
    place(mus, 32.4, strings([nf("A", 2), nf("C", 3), nf("E", 3)], 10.0, 0.20, 5.0))
    place(mus, 32.6, strings([nf("G#", 4)], 9.0, 0.06, 6.0))
    place(mus, 42.05, piano(nf("A", 1), 3.0, 0.5))
    place(mus, 42.05, piano(nf("A", 2), 3.0, 0.3))

    # Geräusche
    wind = noise(6.4, 700, 120) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t_(6.4)))
    place(sfx, 0, wind * np.clip(t_(6.4) / 1.0, 0, 1) * np.clip((6.4 - t_(6.4)) / 0.5, 0, 1), 0.05)
    room = noise(36, 400, 60)
    place(sfx, 6.0, room * np.clip((36 - t_(36)) / 1.0, 0, 1), 0.012)
    for k in range(14):  # Rühren
        tt = 6.4 + k * 0.62
        if tt > 18.9:
            break
        sw = noise(0.35, 2500, 600) * np.sin(np.pi * t_(0.35) / 0.35)
        place(sfx, tt, sw, 0.03)
    bubble = noise(12.5, 900, 150) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t_(12.5)))
    place(sfx, 6.2, bubble * np.clip(t_(12.5) / 0.5, 0, 1) * np.clip((12.5 - t_(12.5)) / 0.5, 0, 1), 0.01)
    place(sfx, 17.0, doorbell(), 1.0)
    place(sfx, 25.6, creak(), 1.0)
    place(sfx, 25.6, noise(7, 900, 150) * np.clip(t_(7) / 0.4, 0, 1) * np.clip((7 - t_(7)) / 1.0, 0, 1), 0.06)  # Wind von draußen
    for k in range(4):  # Schritte
        th = np.sin(2 * np.pi * 70 * t_(0.15)) * np.exp(-t_(0.15) * 30) + noise(0.15, 600) * np.exp(-t_(0.15) * 35) * 0.4
        place(sfx, 29.0 + k * 0.55, th, 0.25)

    # Ducking der Musik unter Stimmen
    env = np.convolve(np.abs(vox), np.ones(4800) / 4800, "same")
    duck = 1 - 0.45 * np.clip(env / 0.05, 0, 1)
    mix = vox + mus * 0.9 * duck + sfx
    mix = np.tanh(mix * 1.3) / np.tanh(1.3)
    mix *= 0.89 / (np.abs(mix).max() + 1e-6)
    st = np.stack([mix, mix], 1)
    with wave.open(f"{out_dir}/audio.wav", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    with open(f"{out_dir}/timeline.json", "w") as f:
        json.dump({"subs": subs}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
