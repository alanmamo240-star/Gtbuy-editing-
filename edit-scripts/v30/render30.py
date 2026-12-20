"""v30: Foamy ad in a calm Nike-spot look. Mirrored selfie footage flipped, cool desaturated grade, minimal centred type, black end card."""
import subprocess, numpy as np, cv2, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = "/tmp/claude-0/-home-user-Gtbuy-editing-/499d4040-da55-5886-af69-febbdd1532ae/scratchpad"
FD = S + "/work/fonts/"; W, H, FPS = 1080, 1920, 30
LAV = (207, 198, 244); LIME = (214, 226, 26); WH = (245, 245, 242)
SEGS = [(9.25, 10.90), (10.95, 12.45), (12.45, 13.35), (17.10, 18.40), (19.70, 21.60), (22.35, 23.60), (24.90, 27.80),
        (27.90, 29.20), (30.25, 31.70), (31.80, 32.50), (32.55, 33.60), (34.40, 36.80), (40.00, 41.00), (41.30, 42.40), (42.50, 44.30)]
END = 2.4
starts = np.cumsum([0] + [b - a for a, b in SEGS]); TV = float(starts[-1]); N = int(round((TV + END) * FPS))
json.dump(dict(starts=list(map(float, starts)), segs=SEGS, total=(TV + END)), open("tl.json", "w"))
def T(k): return float(starts[k])

def font(n, s, w=None):
    f = ImageFont.truetype(FD + n + ".ttf", int(s))
    if w: f.set_variation_by_axes([w])
    return f
def spaced(txt, fn, sp):
    w = sum(fn.getlength(c) for c in txt) + sp * (len(txt) - 1)
    return w
def line_sprite(txt, size, wt=700, sp=6, italic=False, col=WH):
    fn = font("Montserrat-Italic" if italic else "Montserrat", size, wt)
    w = int(spaced(txt, fn, sp)) + 60; h = int(size * 1.6) + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for c in txt: d.text((x, 20), c, font=fn, fill=col); x += fn.getlength(c) + sp
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .8)))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(sh, (0, 3)); out.alpha_composite(im)
    out = out.crop(out.getbbox())
    if out.width > 980: out = out.resize((980, int(out.height * 980 / out.width)), Image.LANCZOS)
    return out

# text cues: (t_in, t_out, sprite, y_center)
SMALL, BIG = 40, 76
C = []
def cue(t0, t1, txt, y, size=SMALL, wt=700, sp=7, italic=False, col=WH):
    C.append((t0, t1, line_sprite(txt, size, wt, sp, italic, col), y))
v0 = 0.35  # VO1 start in output
cue(v0, 3.85, "ALS FUSSBALLER DENKST DU NUR AN", 780)
cue(v0 + 1.40, 3.85, "TRAINING.", 880, BIG, 900, 4, True)
cue(v0 + 1.90, 3.85, "ERNÄHRUNG.", 985, BIG, 900, 4, True)
cue(v0 + 2.52, 3.85, "REGENERATION.", 1090, BIG, 900, 4, True, LIME)
cue(3.95, T(4) - 0.1, "ABER WAS IST EIGENTLICH", 860)
cue(4.35, T(4) - 0.1, "MIT DEINEN FÜSSEN?", 960, BIG, 900, 4, True)
cue(T(4) + 0.15, T(6) - 0.1, "SIE BRINGEN DICH DURCH", 760)
cue(T(4) + 0.70, T(6) - 0.1, "JEDES TRAINING.", 860, BIG, 900, 4, True)
cue(T(5) + 0.15, T(6) - 0.1, "JEDES SPIEL.", 965, BIG, 900, 4, True)
VO2 = T(6) + 0.5
cue(VO2 + 0.70, T(7) - 0.05, "DESHALB ACHTE ICH AUF MEINEN KOMFORT.", 1460, 34, 600, 5)
cue(T(7) + 0.10, T(8) - 0.05, "FOAMY", 900, 150, 900, 2, True, LAV)
cue(T(8) + 0.15, T(11) - 0.1, "FOAMY", 690, 44, 800, 10, True, LAV)
cue(T(8) + 0.35, T(11) - 0.1, "MEHR KOMFORT", 800, BIG, 900, 4, True)
cue(T(8) + 0.75, T(11) - 0.1, "BEI JEDEM SCHRITT.", 905, BIG, 900, 4, True, LIME)
cue(T(11) + 0.40, T(12) - 0.1, "POLSTERWABEN  ·  STRICKBEZUG  ·  FERSENKISSEN", 1500, 30, 600, 5)
cue(T(13) + 0.10, TV - 0.05, "DEINE FÜSSE", 820, BIG, 900, 4, True)
cue(T(13) + 0.55, TV - 0.05, "VERDIENEN AUFMERKSAMKEIT.", 925, 62, 900, 4, True, LIME)
# end card
LOGO = line_sprite("FOAMY", 170, 900, 2, True, LAV)
URL = line_sprite("get-foamy.de", 40, 600, 3, False, LIME)
TAG = line_sprite("DER BODEN WIRD WEICHER.", 30, 600, 8, False, WH)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def put(base, spr, cx, cy, a, blur=0, scale=1.0):
    if a <= 0.01: return
    if scale != 1: spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.LANCZOS)
    if blur > 0.3: spr = spr.filter(ImageFilter.GaussianBlur(blur))
    if a < 1:
        spr = spr.copy(); spr.putalpha(Image.fromarray((np.asarray(spr.getchannel("A")).astype(np.float32) * a).astype(np.uint8)))
    base.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))

# grade: cool, slightly desaturated, gentle contrast; vignette; fine grain
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - 0.22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 1.7)) ** 2)).clip(0.6, 1)[..., None].astype(np.float32)
x = np.arange(256) / 255.0; curve = np.clip(x + 0.10 * np.sin(np.pi * x) * (x - 0.5) * 2 - 0.02 * (1 - x) ** 3, 0, 1)
LUT = (curve * 255).astype(np.uint8); rng = np.random.default_rng(30)
def grade(f):
    g = cv2.LUT(f, LUT).astype(np.float32)
    l = g.mean(2, keepdims=True); g = l + (g - l) * 0.74
    sh = np.clip(1 - l / 140, 0, 1); g += sh * np.array([-4, 2, 7], np.float32)          # teal shadows
    hi = np.clip((l - 150) / 105, 0, 1); g += hi * np.array([3, 1, -2], np.float32)
    b = cv2.GaussianBlur(g, (0, 0), 1.3); g = g + 0.45 * (g - b)
    g = g * VIG + rng.normal(0, 2.2, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    return np.clip(g, 0, 255).astype(np.uint8)

def src_frames(a, b, flip):
    n = int(round((b - a) * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", "src.mov", "-frames:v", str(n), "-vf", ("hflip," if flip else "") + f"scale={W}:{H}:flags=lanczos",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        bb = p.stdout.read(W * H * 3)
        if len(bb) == W * H * 3: last = np.frombuffer(bb, np.uint8).reshape(H, W, 3)
        yield last
    p.wait()

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
def gen():
    for k, (a, b) in enumerate(SEGS):
        for f in src_frames(a, b, k in (3, 6, 12, 13, 14)): yield f
    while True: yield None
G = gen(); last = None
for i in range(N):
    t = i / FPS; f = next(G)
    if f is not None: last = grade(f); img = Image.fromarray(last).convert("RGBA")
    else: img = Image.new("RGBA", (W, H), (6, 6, 7, 255))
    # dip to black into end card
    if TV - 0.25 <= t < TV: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ease((t - (TV - 0.25)) / 0.25)))))
    for t0, t1, spr, y in C:
        if t0 <= t < t1:
            k = ease((t - t0) / 0.22); o = min(1, (t1 - t) / 0.15)
            put(img, spr, W / 2, y + (1 - k) * 14, k * o, blur=(1 - k) * 6)
    if t >= TV:
        te = t - TV; fo = min(1, (TV + END - t) / 0.4)
        k = ease((te - 0.15) / 0.5); put(img, LOGO, W / 2, 900, k * fo, blur=(1 - k) * 8, scale=0.94 + 0.06 * k)
        k2 = ease((te - 0.55) / 0.4); put(img, TAG, W / 2, 1030, k2 * fo)
        k3 = ease((te - 0.8) / 0.4); put(img, URL, W / 2, 1110, k3 * fo)
    enc.stdin.write(np.asarray(img.convert("RGB")).tobytes())
enc.stdin.close(); enc.wait(); print("done", N, TV)
