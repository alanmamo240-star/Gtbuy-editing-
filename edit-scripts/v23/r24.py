"""v24 'My Colour My Outfit' trend (based on v23) in the style of the reference: stacked white title, TikTok search bar typing
'01.01.2007 outfit', the found outfit pops in as a picture-in-picture, original cuts kept (they sit on the trend sound)."""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
F = lambda p, s: ImageFont.truetype(p, s)
ANT = "fonts/Anton.ttf"; IN = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x, s=1.6): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
# ---- title (reference: stacked white condensed, "OUTFIT" biggest, soft shadow)
def title_layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = 300
    for txt, size, y in (("MY COLOUR", 70, 470), ("MY OUTFIT", 118, 572), ("TREND", 64, 668)):
        d.text((cx, y), txt, font=F(ANT, size), fill=(255, 255, 255, 255), anchor="mm")
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(7)); base = Image.new("RGBA", (W, H), (0, 0, 0, 0)); base.alpha_composite(sh, (4, 6)); base.alpha_composite(im)
    return base
TITLE = title_layer()
# ---- search bar
QUERY = "my fav colour"
def search_layer(t, t0=1.5, t1=3.55):
    if not (t0 <= t <= t1): return None
    n = int(clamp((t - t0 - 0.2) / 1.4) * len(QUERY) + 0.999) if t > t0 + 0.25 else 0
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 60, W - 60, 920, 1035
    d.rounded_rectangle([x0, y0, x1, y1], 14, fill=(18, 18, 20, 235))
    d.rounded_rectangle([x0 + 22, y0 + 18, x1 - 22, y1 - 18], 12, fill=(38, 38, 42, 255))
    cx, cy = x0 + 70, (y0 + y1) / 2                                  # magnifier
    d.ellipse([cx - 16, cy - 18, cx + 12, cy + 10], outline=(235, 235, 235, 255), width=4); d.line([(cx + 9, cy + 7), (cx + 20, cy + 18)], fill=(235, 235, 235, 255), width=5)
    f = F(IN.format("Medium"), 40); txt = QUERY[:n]; tx = cx + 45
    d.text((tx, cy + 1), txt, font=f, fill=(245, 245, 245, 255), anchor="lm")
    if int(t * 2.2) % 2 == 0 or n < len(QUERY):
        cxr = tx + f.getlength(txt) + 4; d.rectangle([cxr, cy - 24, cxr + 3, cy + 24], fill=(254, 44, 85, 255))
    xc = x1 - 70; d.ellipse([xc - 17, cy - 17, xc + 17, cy + 17], fill=(110, 110, 116, 255))
    d.line([(xc - 7, cy - 7), (xc + 7, cy + 7)], fill=(38, 38, 42, 255), width=4); d.line([(xc - 7, cy + 7), (xc + 7, cy - 7)], fill=(38, 38, 42, 255), width=4)
    a = clamp((t - t0) / 0.12) * clamp((t1 - t) / 0.1)
    if a < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im
# ---- found outfit picture (from the user's screenshot, UI cropped away)
ph = Image.new("RGB", (600, 1080)); _y = np.linspace(0, 1, 1080)[:, None, None]; _x = np.linspace(0, 1, 600)[None, :, None]
_c = np.array([214, 18, 32]) * (1.06 - 0.16 * _y) * (1.0 - 0.06 * np.abs(_x - 0.5)); _c = _c + np.random.default_rng(2).normal(0, 2.5, (1080, 600, 3))
ph = Image.fromarray(np.clip(_c, 0, 255).astype(np.uint8))      # plain red picture ("my fav colour" = red)
PW = 470; PH = int(ph.height * PW / ph.width); PIP = ph.resize((PW, PH), Image.LANCZOS)
def pip_layer(t, t0=3.62, t1=7.05):
    if not (t0 <= t <= t1): return None
    k = back((t - t0) / 0.3, 1.5); s = 0.85 + 0.15 * clamp(k, 0, 1.08)
    p = PIP.resize((max(1, int(PW * s)), max(1, int(PH * s))), Image.LANCZOS)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.paste(p, (int(W / 2 - p.width / 2), int(1330 - p.height / 2)))
    if t > t1 - 0.06: return None
    return im
# ---- render
ENH = "hqdn3d=1.2:1:3:3,cas=0.45,eq=contrast=1.04:saturation=1.05:gamma=1.02"
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", ENH, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", sys.argv[1],
                        "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", sys.argv[3]], stdin=subprocess.PIPE)
want = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
i = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = i / FPS; fr = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3)).convert("RGBA")
    if 0.0 <= t < 1.5:
        a = clamp(t / 0.15) * clamp((1.5 - t) / 0.1)
        T_ = TITLE if a >= 1 else Image.fromarray((np.asarray(TITLE) * np.array([1, 1, 1, a])).astype(np.uint8)); fr.alpha_composite(T_)
    for L in (search_layer(t), pip_layer(t)):
        if L is not None: fr.alpha_composite(L)
    out = fr.convert("RGB")
    if want is not None:
        if any(abs(t - w) < 0.5 / FPS for w in want): out.save(f"p_{t:05.2f}.jpg", quality=88)
    else: enc.stdin.write(out.tobytes())
    i += 1
enc.stdin.close(); enc.wait(); print("done", i)
