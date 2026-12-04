"""v22 Gewinnspiel / Übergabe (Litbuy) – vlog style E: per-scene grading for very dark night footage, old TikTok in a phone
frame (old #gtbuy caption blurred), white flash between scenes cut, TV-style boxed subtitles, REC/LIVE vlog frame,
Chanel tag, confetti on the handover, Litbuy logo up front + Litbuy end card.  usage: render22.py preview t,t | render"""
import json, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import typo as T
W, H, FPS = 1080, 1920, 30
YEL, BLK, WHITE, OR, RED, GREEN = (255, 214, 50), (12, 12, 14), (255, 255, 255), (255, 184, 40), (235, 50, 45), (102, 214, 72)
# scenes in source time: (start, end, ffmpeg grade)
SC = [(0.0, 6.433, "hqdn3d=1.5:1.2:3:3,eq=contrast=1.04:saturation=1.05"),
      (6.433, 16.40, "hqdn3d=3:2.5:5:5,eq=gamma=1.55:contrast=1.12:brightness=0.0:saturation=1.12,cas=0.35"),
      (17.90, 26.60, "hqdn3d=7:6:9:9,eq=gamma=2.4:contrast=1.2:brightness=0.02:saturation=1.05,colorbalance=rm=0.03:bm=-0.03,cas=0.3"),
      (26.60, 31.60, "hqdn3d=2.5:2:4:4,eq=gamma=1.08:contrast=1.06:saturation=1.08")]
OUT0 = []; acc = 0.0
for a, b, _ in SC: OUT0.append(acc); acc += b - a
DUR_MAIN = acc; FREEZE = 2.2; DUR = DUR_MAIN + FREEZE; N = int(round(DUR * FPS))
def s2o(ts):
    for (a, b, _), o in zip(SC, OUT0):
        if a <= ts < b: return o + ts - a
    return None
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x, s=1.7): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def win(t, t0, t1, fi=0.3, fo=0.25): return min(eo((t - t0) / fi), eio((t1 - t) / fo)) if t0 <= t <= t1 else 0.0
def pil2np(im): return np.asarray(im).astype(np.float32) / 255
def over(base, L): a = L[..., 3:4]; return base * (1 - a) + L[..., :3] * a
def place(layer, cx, cy, s=1.0, a=1.0, rz=0.0, rx=0.0): return T.place_canvas(layer, W, H, cx, cy, s, rot_z=rz, rot_x=rx, alpha=a)

# ---------------------------------------------------------------- graded, cut source (one decode per scene)
def build_graded():
    parts = []
    for k, (a, b, g) in enumerate(SC):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", "input_cfr.mov", "-t", f"{b - a:.3f}", "-vf", g + ",fps=30",
                        "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", f"seg_{k}.mp4"], check=True)
        parts.append(f"file 'seg_{k}.mp4'")
    open("segs.txt", "w").write("\n".join(parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "segs.txt", "-c", "copy", "graded.mp4"], check=True)

# ---------------------------------------------------------------- assets
LOGO_P = T.shadow(pil2np(Image.open("img/litbuy_pill.png").convert("RGBA")), 22, 0, 16, 0.5)
ICON = T.shadow(pil2np(Image.open("img/litbuy_icon.png").convert("RGBA")), 22, 0, 16, 0.5)
def boxed(text, size=46, bg=BLK, fg=WHITE, pad=22, font="interb", r=10):
    f = T.font(font, size); tw = int(f.getlength(text)); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw + 2 * pad, asc + desc + pad)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=bg + (235,)); d.text((pad, pad // 2), text, font=f, fill=fg + (255,))
    return pil2np(im)
TITLE = T.shadow(T.over(T.solid(T.text_mask("GEWINNSPIEL", "anton", 200, 0.02), YEL, pad=10), T.outline(T.text_mask("GEWINNSPIEL", "anton", 200, 0.02), 7, BLK, pad=10)), 20, 0, 14, 0.5)
SUB = boxed("DER GEWINNER WIRD BEKANNTGEGEBEN", 38, BLK, WHITE)
RUECK = boxed("RÜCKBLICK", 40, YEL, BLK)
LIVE = boxed("●  LIVE", 40, RED, WHITE)
WISH = [boxed("SEIN WUNSCH:", 34, BLK, YEL), boxed("CHANEL SNEAKER", 58, YEL, BLK, font="anton"), boxed("GRÖSSE 41", 40, WHITE, BLK)]
BESTELLT = boxed("✓  BESTELLT", 44, GREEN, (10, 30, 10))
BISGLEICH = boxed("BIS GLEICH …", 48, WHITE, BLK)
WINNER = T.shadow(T.over(T.solid(T.text_mask("DER GEWINNER", "anton", 130, 0.02), WHITE, pad=10), T.outline(T.text_mask("DER GEWINNER", "anton", 130, 0.02), 6, BLK, pad=10)), 16, 0, 10, 0.5)
UEBERGABE = boxed("ÜBERGABE", 54, YEL, BLK, font="anton")
GL = T.shadow(T.over(T.solid(T.text_mask("GLÜCKWUNSCH!", "anton", 150, 0.02), YEL, pad=10), T.outline(T.text_mask("GLÜCKWUNSCH!", "anton", 150, 0.02), 7, BLK, pad=10)), 18, 0, 12, 0.5)
CHIP = boxed("1. LINK IN BIO  ·  40% AUF SHIPPING", 34, (240, 140, 50), WHITE, r=30)
rng = np.random.default_rng(3)
CONF = [(rng.uniform(-1, 1), rng.uniform(-1.4, -0.4), rng.choice([0, 1, 2, 3]), rng.uniform(0, 6.28), rng.uniform(10, 22)) for _ in range(90)]
CCOL = [YEL, OR, (255, 255, 255), (102, 214, 72)]
def confetti(t, t0, cx=540, cy=900):
    if not (t0 <= t <= t0 + 2.4): return None
    q = t - t0; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); a = int(255 * clamp((t0 + 2.4 - t) / 0.6))
    for vx, vy, c, ph, s in CONF:
        x = cx + vx * 900 * q; y = cy + vy * 1100 * q + 900 * q * q
        w_ = s * abs(np.cos(ph + q * 9)) + 3
        d.rectangle([x - w_, y - s * 0.4, x + w_, y + s * 0.4], fill=CCOL[c] + (a,))
    return pil2np(im)

# ---------------------------------------------------------------- captions (TV style: white on black boxes)
raw = json.load(open("words.json")); words = []
FIX = {"Neben": "Meine", "Channels": "Chanel", "ihn": "ihm"}
HIDE = {"Jusse.", "Yiraka."}                     # winner's name / handle: not captioned (unclear spelling, young person)
for w in raw:
    if w["w"] in HIDE: continue
    o0, o1 = s2o(w["s"]), s2o(min(w["e"], w["s"] + 1.2))
    if o0 is None: continue
    words.append(dict(w=FIX.get(w["w"], w["w"]), s=o0, e=o1 if o1 is not None else o0 + 0.3))
def clean(s): return s.strip(",.!?")
chunks, cur = [], []
for j, w in enumerate(words):
    cur.append(w); nx = words[j + 1] if j + 1 < len(words) else None
    if nx is None or w["w"][-1] in ",.!?" or len(cur) >= 4 or nx["s"] - w["e"] > 0.4: chunks.append(cur); cur = []
CF = T.font("interb", 50)
def caption(t, canvas):
    ch = next((c for c in chunks if c[0]["s"] - 0.05 <= t < c[-1]["e"] + 0.25), None)
    if ch is None: return
    txt = " ".join(clean(w["w"]) for w in ch); tw = CF.getlength(txt)
    im = Image.new("RGBA", (int(tw) + 50, 86), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, 85], 8, fill=(0, 0, 0, 205)); x = 25
    for w in ch:
        tok = clean(w["w"]); act = w["s"] - 0.03 <= t <= w["e"] + 0.03
        d.text((x, 43), tok, font=CF, fill=(YEL if act else WHITE) + (255,), anchor="lm"); x += CF.getlength(tok + " ")
    canvas.alpha_composite(im, (int(W / 2 - im.width / 2), 1560))

# ---------------------------------------------------------------- frame
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def phone_frame(fr):                                  # scene A: old TikTok inside a phone over a blurred copy of itself
    bg = cv2.GaussianBlur(fr, (0, 0), 30) * 0.45
    f2 = fr.copy(); y0, y1 = int(0.885 * H), int(0.985 * H)      # blur the old caption line (#gtbuy etc.)
    f2[y0:y1, :int(0.84 * W)] = cv2.GaussianBlur(fr[y0:y1, :int(0.84 * W)], (0, 0), 16)
    s = 0.8; pw, ph = int(W * s), int(H * s); sm = cv2.resize(f2, (pw, ph), interpolation=cv2.INTER_AREA)
    X, Y = (W - pw) // 2, (H - ph) // 2 + 40
    m = np.zeros((ph, pw), np.uint8); cv2.rectangle(m, (0, 0), (pw - 1, ph - 1), 255, -1)
    mm = Image.new("L", (pw, ph), 0); ImageDraw.Draw(mm).rounded_rectangle([0, 0, pw - 1, ph - 1], 60, fill=255); mm = np.asarray(mm).astype(np.float32)[..., None] / 255
    out = bg.copy(); border = np.zeros((H, W), np.float32)
    cv2.rectangle(border, (X - 14, Y - 14), (X + pw + 14, Y + ph + 14), 1.0, -1)
    out = out * (1 - border[..., None] * 0.92) + np.array([0.06, 0.06, 0.07]) * border[..., None] * 0.92
    out[Y:Y + ph, X:X + pw] = out[Y:Y + ph, X:X + pw] * (1 - mm) + sm * mm
    return out
def vlog_frame(comp, t):                              # scenes C/D: corner brackets + LIVE dot
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); L, m = 90, 60; c = (255, 255, 255, 200)
    for (x, y, sx, sy) in ((m, m + 40, 1, 1), (W - m, m + 40, -1, 1), (m, H - m - 60, 1, -1), (W - m, H - m - 60, -1, -1)):
        d.line([(x, y), (x + sx * L, y)], fill=c, width=6); d.line([(x, y), (x, y + sy * L)], fill=c, width=6)
    if int(t * 2) % 2 == 0: d.ellipse([m + 30, m + 80, m + 58, m + 108], fill=RED + (255,))
    d.text((m + 72, m + 94), "LIVE", font=T.font("interb", 38), fill=(255, 255, 255, 230), anchor="lm")
    return over(comp, pil2np(im))
def render(o, fr, last):
    t = o / FPS; freeze = t >= DUR_MAIN
    comp = fr.astype(np.float32) / 255
    if t < OUT0[1]: comp = phone_frame(comp)
    s_ = 1.0 + 0.04 * (1 - eo((t - OUT0[1]) / 0.4)) if OUT0[1] <= t < OUT0[1] + 0.4 else 1.0
    if freeze:
        k = eo((t - DUR_MAIN) / 0.4); comp = cv2.GaussianBlur(comp, (0, 0), 4 + 30 * k) * (1 - 0.5 * k)
    elif t >= OUT0[2]: comp = vlog_frame(comp, t)
    if s_ > 1.001: comp = cv2.warpAffine(comp, cv2.getRotationMatrix2D((540, 900), 0, s_), (W, H), borderMode=cv2.BORDER_REFLECT)
    # --- scene A: logo up front, GEWINNSPIEL, RÜCKBLICK, LIVE
    if 0.1 <= t <= 6.4:
        if t <= 2.2: k = back((t - 0.1) / 0.45, 1.8); comp = over(comp, place(LOGO_P, 540, 150, 0.6 + 0.4 * clamp(k, 0, 1.15), win(t, 0.1, 2.2, 0.12, 0.25)))
        k = back((t - 1.6) / 0.5, 1.6); a = win(t, 1.6, 6.35, 0.15, 0.25)
        comp = over(comp, place(TITLE, 540, 175 if t > 2.2 else 175, 0.6 + 0.4 * clamp(k, 0, 1.1), a, rz=-3))
        if t > 3.54: comp = over(comp, place(SUB, 540, 300, 1.0, win(t, 3.54, 6.35, 0.25, 0.25)))
        comp = over(comp, place(RUECK, 230, 1810, 0.9, win(t, 0.4, 6.35, 0.3, 0.25), rz=-4))
        if t > 5.66: comp = over(comp, place(LIVE, 860, 1810, 0.9 + 0.1 * np.sin(t * 8), win(t, 5.66, 6.35, 0.1, 0.2)))
    # --- scene B (out == src here): wish card, bestellt, bis gleich
    for i, (L, t0, y) in enumerate(zip(WISH, (9.86, 10.28, 11.06), (360, 450, 545))):
        if t0 <= t <= 13.3:
            k = back((t - t0) / 0.4, 1.8); comp = over(comp, place(L, 540, y, 0.7 + 0.3 * clamp(k, 0, 1.15), win(t, t0, 13.3, 0.12, 0.25), rz=-2 + i * 2))
    if 12.86 <= t <= 15.3: k = back((t - 12.86) / 0.4, 2.0); comp = over(comp, place(BESTELLT, 540, 660, 0.6 + 0.4 * clamp(k, 0, 1.2), win(t, 12.86, 15.3, 0.1, 0.25)))
    if 15.9 <= t <= 16.4: comp = over(comp, place(BISGLEICH, 540, 450, 1.0, win(t, 15.9, 16.4, 0.12, 0.12)))
    # --- scene C (offset -1.5): DER GEWINNER
    if 17.6 <= t <= 19.8: k = back((t - 17.6) / 0.45, 1.8); comp = over(comp, place(WINNER, 540, 330, 0.6 + 0.4 * clamp(k, 0, 1.15), win(t, 17.6, 19.8, 0.12, 0.3), rz=-3))
    # --- scene D: ÜBERGABE, Chanel tag, confetti on "Bitteschön"
    if OUT0[3] <= t <= DUR_MAIN:
        comp = over(comp, place(UEBERGABE, 540, 230, 1.0, win(t, OUT0[3], DUR_MAIN, 0.2, 0.2), rz=-3))
        if t > OUT0[3] + 0.4: comp = over(comp, place(WISH[1], 540, 340, 0.85, win(t, OUT0[3] + 0.4, DUR_MAIN, 0.25, 0.2), rz=2))
    C_ = confetti(t, 29.62 - 1.5)
    if C_ is not None: comp = over(comp, C_)
    if freeze:
        fz = t - DUR_MAIN; k = back(fz / 0.5, 1.6)
        comp = over(comp, place(LOGO_P, 540, 520, 0.6 + 0.4 * clamp(k, 0, 1.2), clamp(eo(fz / 0.25))))
        comp = over(comp, place(GL, 540, 720, 0.7 + 0.3 * clamp(back((fz - 0.2) / 0.5, 1.6), 0, 1.2), clamp(eo((fz - 0.2) / 0.2))))
        comp = over(comp, place(ICON, 540, 1060, 0.85, clamp(eo((fz - 0.35) / 0.2)), rz=6))
        comp = over(comp, place(CHIP, 540, 1400, 1.0, clamp(eo((fz - 0.5) / 0.3))))
        C2 = confetti(t, DUR_MAIN + 0.1, 540, 700)
        if C2 is not None: comp = over(comp, C2)
        if fz > FREEZE - 0.3: comp *= clamp((FREEZE - fz) / 0.3)
    else:
        if t >= OUT0[1]:                               # scene A already has the old TikTok's own captions
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0)); caption(t, canvas); comp = over(comp, pil2np(canvas))
    return (np.clip(comp, 0, 1) * 255 + 0.5).astype(np.uint8)

def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "graded.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); last = None
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        last = np.frombuffer(b, np.uint8).reshape(H, W, 3); yield last
    while True: yield last

if __name__ == "__main__":
    if sys.argv[1] == "grade": build_graded()
    elif sys.argv[1] == "preview":
        want = [float(x) for x in sys.argv[2].split(",")]; g = frames()
        for o in range(N):
            fr = next(g); t = o / FPS
            for w_ in want:
                if abs(t - w_) < 0.5 / FPS: Image.fromarray(render(o, fr, None)).save(f"frames/p_{w_:05.2f}.jpg", quality=88)
            if t > max(want) + 0.1: break
        print("preview done")
    else:
        g = frames()
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "video_only.mp4"], stdin=subprocess.PIPE)
        for o in range(N):
            enc.stdin.write(render(o, next(g), None).tobytes())
            if o % 60 == 0: print("frame", o, "/", N, flush=True)
        enc.stdin.close(); enc.wait(); print("render done")
