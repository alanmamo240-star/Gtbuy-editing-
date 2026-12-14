"""v28: All-Black Fitcheck (Litbuy). Logo intro, FIT CHECK behind head, tracked product tags,
ALL BLACK behind head, Litbuy end card. Subtle natural grade. 1080x1920 @30."""
import subprocess, numpy as np, cv2, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = "/tmp/claude-0/-home-user-Gtbuy-editing-/499d4040-da55-5886-af69-febbdd1532ae/scratchpad"
FD = S + "/work/fonts/"; AS = S + "/kit/litbuy_assets/"
W, H = 1080, 1920; NSRC = 362; HOLD = 60; N = NSRC + HOLD
Y1 = (248, 220, 76); OR = (238, 138, 58); BK = (12, 12, 12); WH = (255, 255, 255)

def font(name, size, wt=None):
    f = ImageFont.truetype(FD + name + ".ttf", size)
    if wt: f.set_variation_by_axes([wt])
    return f

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x):
    x = min(max(x, 0), 1); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- grade (subtle) ----------
lut = np.arange(256) / 255.0
lut = np.clip(lut ** 0.93, 0, 1)                      # tiny lift
lut = lut + 0.05 * np.sin(np.pi * lut) * (lut - 0.5)   # gentle S
LUT = (np.clip(lut, 0, 1) * 255).astype(np.uint8)
def grade(f):
    g = cv2.LUT(f, LUT).astype(np.float32)
    m = g.mean(2, keepdims=True); g = m + (g - m) * 1.04
    g[..., 0] *= 1.012; g[..., 2] *= 0.99
    b = cv2.GaussianBlur(g, (0, 0), 1.2); g = g + 0.35 * (g - b)
    return np.clip(g, 0, 255).astype(np.uint8)

# ---------- text sprites ----------
def gradient_text(txt, size, fnt, stroke=0):
    F = fnt; tw = int(F.getlength(txt)) + 40; th = int(size * 1.35) + 40
    m = Image.new("L", (tw, th), 0); ImageDraw.Draw(m).text((20, 10), txt, font=F, fill=255)
    g = np.zeros((th, tw, 3), np.float32); t = np.linspace(0, 1, th)[:, None]
    for c in range(3): g[..., c] = Y1[c] * (1 - t) + OR[c] * t
    im = Image.fromarray(g.astype(np.uint8)).convert("RGBA"); im.putalpha(m)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); a = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .55))
    sh.putalpha(a); out = Image.new("RGBA", (tw, th + 12), (0, 0, 0, 0)); out.alpha_composite(sh, (0, 10)); out.alpha_composite(im, (0, 0))
    return out.crop(out.getbbox())

FT = font("Unbounded", 200, 900)
T_FIT = gradient_text("FIT", 260, font("Unbounded", 260, 900))
T_CHECK = gradient_text("CHECK", 150, font("Unbounded", 150, 900))
T_ALL = gradient_text("ALL", 190, font("Unbounded", 190, 900))
T_BLACK = gradient_text("BLACK", 150, font("Unbounded", 150, 900))

ICON = Image.open(AS + "litbuy_icon.png").convert("RGBA")
PILL = Image.open(AS + "litbuy_pill.png").convert("RGBA")

def tag_sprite(label, brand):
    fl = font("Montserrat", 30, 800); fb = font("Unbounded", 46, 800)
    w = int(max(fl.getlength(label), fb.getlength(brand))) + 70; h = 128
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 14, w + 10, h + 14), 26, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, w + 10, h + 10), 26, fill=(14, 14, 14, 232))
    d.rounded_rectangle((10, 10, 22, h + 10), 6, fill=Y1)
    d.text((42, 22), label, font=fl, fill=OR); d.text((40, 56), brand, font=fb, fill=WH)
    return im

TAGS = [  # (start, end, label, brand, anchor fraction of body height, side)
    (44, 128, "JACKE", "Maison Margiela", 0.28, "L"),
    (138, 180, "T-SHIRT", "Zara", 0.26, "R"),
    (190, 236, "HOSE", "Zara", 0.66, "L"),
    (244, 271, "SCHUHE", "Dior", 0.97, "R"),
]
TAGS = [(a, b, l, br, fr, sd, tag_sprite(l, br)) for a, b, l, br, fr, sd in TAGS]

# ---------- end card ----------
def end_card():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1 = font("Montserrat", 38, 800); d.text((W // 2, 430), "BESTELLT ÜBER", font=f1, fill=WH, anchor="mm")
    p = PILL.resize((int(PILL.width * 1.45), int(PILL.height * 1.45)), Image.LANCZOS); im.alpha_composite(p, ((W - p.width) // 2, 480))
    items = [("Jacke", "Maison Margiela"), ("T-Shirt", "Zara"), ("Hose", "Zara"), ("Schuhe", "Dior")]
    fa = font("Montserrat", 44, 800); fb = font("Montserrat", 44, 500)
    y = 790
    for a, b in items:
        d.rounded_rectangle((150, y, W - 150, y + 96), 24, fill=(20, 20, 20, 225))
        d.ellipse((182, y + 34, 210, y + 62), fill=Y1)
        d.text((240, y + 48), a, font=fa, fill=WH, anchor="lm"); d.text((W - 190, y + 48), b, font=fb, fill=(235, 235, 235), anchor="rm")
        y += 116
    y += 30
    d.rounded_rectangle((120, y, W - 120, y + 200), 34, fill=Y1)
    d.text((W // 2, y + 70), "40 % auf Shipping", font=font("Unbounded", 60, 900), fill=BK, anchor="mm")
    d.text((W // 2, y + 145), "mit dem ersten Link in meiner Bio", font=font("Montserrat", 38, 700), fill=(40, 30, 10), anchor="mm")
    return im, y
CARD, CARD_Y = end_card()
CARD_A = np.asarray(CARD).astype(np.float32)

# ---------- helpers ----------
def paste(base, spr, x, y, alpha=1.0):
    if alpha <= 0: return
    if alpha < 1:
        spr = spr.copy(); a = np.asarray(spr.getchannel("A")).astype(np.float32) * alpha; spr.putalpha(Image.fromarray(a.astype(np.uint8)))
    base.alpha_composite(spr, (int(x), int(y)))

def scaled(spr, s):
    s = max(s, 0.02); return spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.LANCZOS)

# ---------- read source ----------
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "input_cfr.mov", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
mdec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "mask.mkv", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
box = None; last = None; lastm = None
for i in range(N):
    if i < NSRC:
        b = dec.stdout.read(W * H * 3); mb = mdec.stdout.read(W * H)
        if len(b) == W * H * 3: last = np.frombuffer(b, np.uint8).reshape(H, W, 3); lastm = np.frombuffer(mb, np.uint8).reshape(H, W)
    f = grade(last); m = lastm.astype(np.float32) / 255
    # body box (smoothed, reset on cuts)
    rows = np.where((m > .5).sum(1) > 15)[0]
    if len(rows):
        top, bot = rows.min(), rows.max(); band = m[top:bot + 1] > .5
        cols = np.where(band.any(0))[0]; cx = cols.mean()
        nb = np.array([top, bot, cx], np.float32)
        cut = i in (36, 77, 132, 182, 239, 273, 337)
        box = nb if (box is None or cut) else 0.75 * box + 0.25 * nb
    top, bot, cx = box
    canvas = Image.fromarray(f).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))      # behind-head layer
    # FIT CHECK behind head
    if 16 <= i < 77:
        k = back((i - 16) / 9); a = min(1, (77 - i) / 5)
        s1 = scaled(T_FIT, 0.6 + 0.4 * k); s2 = scaled(T_CHECK, 0.6 + 0.4 * ease((i - 20) / 9))
        paste(over, s1, (W - s1.width) / 2, 150 - (s1.height - T_FIT.height) / 2, a * ease((i - 16) / 4))
        if i >= 20: paste(over, s2, (W - s2.width) / 2, 150 + T_FIT.height - 20, a * ease((i - 20) / 4))
    if 282 <= i < 337:
        k = back((i - 282) / 9); a = min(1, (337 - i) / 5)
        s1 = scaled(T_ALL, 0.6 + 0.4 * k); s2 = scaled(T_BLACK, 0.6 + 0.4 * ease((i - 287) / 9))
        paste(over, s1, (W - s1.width) / 2, 70 - (s1.height - T_ALL.height) / 2, a * ease((i - 282) / 4))
        if i >= 287: paste(over, s2, (W - s2.width) / 2, 70 + T_ALL.height - 14, a * ease((i - 287) / 4))
    canvas.alpha_composite(over)
    arr = np.asarray(canvas.convert("RGB")).astype(np.float32)
    mm = m[..., None] if i < 337 else 0
    arr = arr * (1 - mm) + f.astype(np.float32) * mm      # person in front of titles
    canvas = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    # tags (in front)
    for a0, a1, lab, br, fr, sd, spr in TAGS:
        if a0 <= i < a1:
            ay = top + fr * (bot - top); ax = cx
            rows_y = int(np.clip(ay, 0, H - 1)); xs = np.where(m[rows_y] > .5)[0]
            if len(xs): ax = xs.min() + 20 if sd == "L" else xs.max() - 20
            if fr > .9: ay = bot - 30
            k = ease((i - a0) / 7); out = min(1, (a1 - i) / 5)
            tx = (ax - spr.width - 90) if sd == "L" else (ax + 90)
            tx = np.clip(tx, 30, W - spr.width - 30); ty = np.clip(ay - spr.height / 2 - 120, 260, H - 420)
            dd = ImageDraw.Draw(canvas, "RGBA"); al = int(255 * min(k, out))
            ex = tx + (spr.width - 10 if sd == "L" else 10); ey = ty + spr.height / 2
            px = ex + (ax - ex) * k; py = ey + (ay - ey) * k
            dd.line((ex, ey, px, py), fill=Y1 + (al,), width=5)
            r = 11 * k; dd.ellipse((ax - r - 5, ay - r - 5, ax + r + 5, ay + r + 5), fill=(255, 255, 255, al)); dd.ellipse((ax - r, ay - r, ax + r, ay + r), fill=Y1 + (al,))
            paste(canvas, spr, tx + (1 - k) * (-40 if sd == "L" else 40), ty, min(k, out))
    # Litbuy intro (big)
    if i < 26:
        a = min(1, (26 - i) / 6); dim = Image.new("RGBA", (W, H), (0, 0, 0, int(120 * a))); canvas.alpha_composite(dim)
        k = back(i / 8); ic = scaled(ICON, 1.25 * k); pl = scaled(PILL, 1.7 * back((i - 3) / 8)) if i >= 3 else None
        paste(canvas, ic, (W - ic.width) / 2, 640 - ic.height / 2, a)
        if pl: paste(canvas, pl, (W - pl.width) / 2, 900, a * ease((i - 3) / 4))
    # end card
    if i >= 337:
        t = i - 337
        bl = cv2.GaussianBlur(np.asarray(canvas.convert("RGB")), (0, 0), 3 + 22 * ease(t / 8)).astype(np.float32) * (1 - 0.45 * ease(t / 8))
        canvas = Image.fromarray(bl.astype(np.uint8)).convert("RGBA")
        k = ease(t / 9); c = CARD
        if k < 1:
            c = CARD.copy(); c.putalpha(Image.fromarray((np.asarray(CARD.getchannel("A")).astype(np.float32) * k).astype(np.uint8)))
        canvas.alpha_composite(c, (0, int(60 * (1 - k))))
        # gentle pulse on coupon
        if t > 20:
            p = 0.5 + 0.5 * np.sin((t - 20) / 30 * 2 * np.pi)
            dd = ImageDraw.Draw(canvas, "RGBA"); dd.rounded_rectangle((116, CARD_Y - 4, W - 116, CARD_Y + 204), 36, outline=OR + (int(200 * p),), width=6)
    enc.stdin.write(np.asarray(canvas.convert("RGB")).tobytes())
    if i % 60 == 0: print(i, flush=True)
enc.stdin.close(); enc.wait(); print("done")
