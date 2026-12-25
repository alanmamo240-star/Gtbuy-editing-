import numpy as np, cv2, json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = "/tmp/claude-0/s/846641564116/scratchpad"; D = S + "/v31/"; FD = S + "/fonts/"
U = "/root/.claude/uploads/499d4040-da55-5886-af69-febbdd1532ae/7be4207f-3b4d4e5d2eb94b72a8b7df5fbd0a448f.mp4"
W, H, FPS = 1080, 1920, 30
N = 1519; DUR = N / FPS
Y, O = (248, 220, 76), (238, 138, 58)
OUT = sys.argv[1] if len(sys.argv) > 1 else D + "video.mp4"

def font(name, size, wght=None):
    f = ImageFont.truetype(FD + name, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
ANTON = lambda s: font("Anton-Regular.ttf", s)
MONT = lambda s, w=800: font("Montserrat%5Bwght%5D.ttf", s, w)
ARCH = lambda s: font("ArchivoBlack-Regular.ttf", s)

ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def back(x, k=1.7):
    x = min(max(x, 0), 1); x -= 1; return 1 + x * x * ((k + 1) * x + k)
clamp = lambda x: min(max(x, 0.0), 1.0)

# ---------- watermark removal ----------
BL = (560, 715, 0, 150); BR = (945, 1100, 570, 720)
mL = np.load(D + "maskL.npy").astype(np.uint8); mR = np.load(D + "maskR2.npy").astype(np.uint8)
boxL = np.load(D + "boxL.npy"); boxR = np.load(D + "boxR.npy")
plateL = np.median(boxL[105:], 0).astype(np.float32)
medR = np.median(boxR[105:], 0).astype(np.uint8)
plateR = np.load(D + "plateR2.npy").astype(np.float32)
plateR = plateR.mean(2, keepdims=True) + (plateR - plateR.mean(2, keepdims=True)) * 0.35
mR = cv2.dilate(mR, np.ones((5, 5), np.uint8))
refR = np.load(D + "refR.npy").astype(np.float32); coreR = np.load(D + "coreR.npy")
_g = refR.mean(2); _nc = (coreR == 0).astype(np.float32)
hfR = cv2.GaussianBlur(np.abs(_g - cv2.GaussianBlur(_g, (0, 0), 2)) * _nc, (0, 0), 5) / np.maximum(cv2.GaussianBlur(_nc, (0, 0), 5), 1e-3)
ringR = (cv2.dilate(mR, np.ones((15, 15), np.uint8)) - mR) > 0
featL = cv2.GaussianBlur(mL.astype(np.float32), (9, 9), 0)[..., None]
featR = cv2.GaussianBlur(mR.astype(np.float32), (9, 9), 0)[..., None]
ringL = (cv2.dilate(mL, np.ones((17, 17), np.uint8)) - mL) > 0
del boxL, boxR

def dewm(a, i):
    if i < 105:
        y0, y1, x0, x1 = BL; c = a[y0:y1, x0:x1].astype(np.float32)
        off = (c[ringL] - plateL[ringL]).mean(0)
        fill = plateL + off
        a[y0:y1, x0:x1] = np.clip(c * (1 - featL) + fill * featL, 0, 255).astype(np.uint8)
    else:
        y0, y1, x0, x1 = BR; c = a[y0:y1, x0:x1].copy()
        cf = c.astype(np.float32)
        nc = (coreR == 0).astype(np.float32)
        res = (cf - refR) * nc[..., None]
        den = np.maximum(cv2.GaussianBlur(nc, (0, 0), 5), 1e-3)[..., None]
        resL = cv2.GaussianBlur(res, (0, 0), 5) / den
        mag = np.abs(resL).max(2)
        g_c = cf.mean(2); hf_c = np.abs(g_c - cv2.GaussianBlur(g_c, (0, 0), 2)) * nc
        hf_c = cv2.GaussianBlur(hf_c, (0, 0), 5) / den[..., 0]
        w = np.maximum(np.clip((mag - 22) / 12, 0, 1), np.clip((hfR - hf_c - 4) / 4, 0, 1))
        w = cv2.GaussianBlur(cv2.dilate(w, np.ones((5, 5), np.uint8)), (0, 0), 2)[..., None]
        if w.max() > 0.02:
            inp = cv2.inpaint(c, mR, 5, cv2.INPAINT_TELEA).astype(np.float32)
        else: inp = plateR
        fill = (plateR + resL) * (1 - w) + inp * w
        a[y0:y1, x0:x1] = np.clip(cf * (1 - featR) + fill * featR, 0, 255).astype(np.uint8)
    return a

# ---------- grade (subtle) ----------
xs = np.arange(256) / 255.0
curve = xs + 0.06 * np.sin(2 * np.pi * (xs - 0.5)) * 0.5 * (1 - np.abs(2 * xs - 1)) * 2
lut = np.stack([np.clip((curve * 1.01) * 255, 0, 255), np.clip(curve * 255, 0, 255), np.clip((curve * 0.985) * 255, 0, 255)], 1).astype(np.uint8)
def grade(f):
    g = np.empty_like(f)
    for k in range(3): g[..., k] = lut[f[..., k], k]
    gf = g.astype(np.float32); m = gf.mean(2, keepdims=True)
    gf = m + (gf - m) * 1.05
    return np.clip(gf, 0, 255).astype(np.uint8)

# ---------- sprites ----------
def text_sprite(txt, fnt, fill, stroke=0, sc=(0, 0, 0), shadow=0.55, track=0, grad=None):
    pad = 40
    if track:
        widths = [fnt.getlength(ch) for ch in txt]; tw = int(sum(widths) + track * (len(txt) - 1))
    else: tw = int(fnt.getlength(txt))
    asc, desc = fnt.getmetrics(); th = asc + desc
    img = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
    def draw_on(im, col, st=0):
        d = ImageDraw.Draw(im)
        if track:
            x = pad
            for ch, wd in zip(txt, widths):
                d.text((x, pad), ch, font=fnt, fill=col, stroke_width=st, stroke_fill=col); x += wd + track
        else: d.text((pad, pad), txt, font=fnt, fill=col, stroke_width=st, stroke_fill=col)
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); draw_on(sh, (0, 0, 0, int(255 * shadow)), stroke + 2)
        sh = sh.filter(ImageFilter.GaussianBlur(9)); img.alpha_composite(sh, (0, 6))
    if stroke:
        st = Image.new("RGBA", img.size, (0, 0, 0, 0)); draw_on(st, sc + (255,), stroke); img.alpha_composite(st)
    if grad:
        m = Image.new("L", img.size, 0); draw_on(m, 255)
        g = np.zeros((img.size[1], img.size[0], 4), np.uint8)
        t = np.clip((np.arange(img.size[1]) - pad - th * 0.15) / (th * 0.75), 0, 1)[:, None]
        for k in range(3): g[..., k] = (grad[0][k] * (1 - t) + grad[1][k] * t).astype(np.uint8)
        g[..., 3] = np.asarray(m); img.alpha_composite(Image.fromarray(g))
    else:
        fl = Image.new("RGBA", img.size, (0, 0, 0, 0)); draw_on(fl, fill + (255,)); img.alpha_composite(fl)
    return img

ICON = Image.open(D + "litbuy_icon.png").convert("RGBA")

def paste(base, spr, cx, cy, alpha=1.0, scale=1.0, anchor="c"):
    if alpha <= 0.003: return
    s = spr
    if abs(scale - 1) > 0.002:
        s = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.LANCZOS)
    if alpha < 0.999:
        a = s.getchannel("A").point(lambda v: int(v * alpha)); s = s.copy(); s.putalpha(a)
    x = int(cx - s.width / 2) if anchor == "c" else int(cx)
    base.alpha_composite(s, (x, int(cy - s.height / 2)))

# intro pieces
I_SUB = text_sprite("PAKET VON", MONT(42, 800), (255, 255, 255), track=10, shadow=0.7)
I_BIG = text_sprite("LITBUY", ARCH(128), Y, grad=(Y, O), stroke=0, shadow=0.75)
I_TAG = text_sprite("UNBOXING", MONT(36, 700), (255, 255, 255), track=16, shadow=0.7)

# piece chips
def chip(num, name):
    f1 = MONT(30, 800); f2 = ANTON(64)
    t1 = f"PIECE {num}"; w = int(max(f1.getlength(t1) + 40, f2.getlength(name)) + 90)
    h = 150; im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + w, 38 + h), 30, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), 30, fill=(16, 16, 18, 235))
    d.rounded_rectangle((30, 30, 30 + 12, 30 + h), 6, fill=Y)
    d.rounded_rectangle((72, 50, 72 + int(f1.getlength(t1)) + 28, 50 + 42), 21, fill=Y)
    d.text((86, 53), t1, font=f1, fill=(20, 20, 20))
    d.text((72, 92), name, font=f2, fill=(255, 255, 255))
    return im
CHIPS = [(19.35, 25.0, chip(1, "NIKE TN")), (35.75, 41.2, chip(2, "PURPLE JEANS")), (42.4, 45.6, chip(3, "???"))]

# captions
words = json.load(open(D + "words.json"))
FIX = {"LitBuy.": "Litbuy.", "T": "", "-Hands.": "TNs.", "-Hands": "TNs"}
ws = []
for w in words:
    t = w["w"].strip(); t = FIX.get(t, t)
    if not t: continue
    ws.append(dict(t=t, s=w["s"], e=w["e"]))
for k, w in enumerate(ws):
    if w["t"] == "Nike" and k + 1 < len(ws) and ws[k + 1]["t"].startswith("TN"): pass
chunks = []; cur = []
for w in ws:
    cur.append(w)
    txt = " ".join(x["t"] for x in cur)
    if len(cur) >= 3 or len(txt) > 16 or w["t"][-1] in ".,?!":
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
CAP = []
for k, c in enumerate(chunks):
    s = c[0]["s"]; e = c[-1]["e"] + 0.25
    if k + 1 < len(chunks): e = min(e, chunks[k + 1][0]["s"])
    txt = " ".join(x["t"] for x in c).upper().rstrip(".,")
    CAP.append((s, e, txt))
CF = MONT(68, 900)
cap_cache = {}
def cap_sprite(txt, hl):
    key = (txt, hl)
    if key in cap_cache: return cap_cache[key]
    parts = txt.split(" "); imgs = []
    for j, p in enumerate(parts):
        col = Y if j == hl else (255, 255, 255)
        imgs.append(text_sprite(p, CF, col, stroke=7, sc=(10, 10, 10), shadow=0.5))
    sp = int(CF.getlength(" ")) - 80
    wd = sum(i.width for i in imgs) + sp * (len(imgs) - 1); ht = max(i.height for i in imgs)
    im = Image.new("RGBA", (wd, ht), (0, 0, 0, 0)); x = 0
    for i in imgs: im.alpha_composite(i, (x, 0)); x += i.width + sp
    cap_cache[key] = im; return im

# end card
END0 = DUR - 5.0
def end_card():
    w, h = 900, 520; im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 52, 40 + w, 52 + h), 44, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((40, 40, 40 + w, 40 + h), 44, fill=(14, 14, 16, 238))
    ic = ICON.resize((120, 120), Image.LANCZOS); im.alpha_composite(ic, (90, 85))
    d.text((235, 92), "LITBUY", font=ARCH(70), fill=(255, 255, 255))
    d.text((238, 172), "DER LINK IN MEINER BIO", font=MONT(30, 700), fill=(200, 200, 200))
    big = text_sprite("LINK IN BIO", ANTON(132), Y, grad=(Y, O), shadow=0)
    im.alpha_composite(big, (40 + (w - big.width) // 2 + 0, 205))
    d.rounded_rectangle((90, 430, 40 + w - 50, 520), 26, fill=Y)
    f = MONT(36, 800); t = "1. Link  ›  40 % auf Shipping"
    d.text((40 + (w - f.getlength(t)) / 2, 452), t, font=f, fill=(18, 18, 18))
    return im
UP = "/root/.claude/uploads/499d4040-da55-5886-af69-febbdd1532ae/"
SW = 560; SC = SW / 1179; SH = int(2556 * SC); SX0 = (W - SW) // 2; SY0 = 350
def load_shot(f):
    return Image.open(UP + f).convert("RGBA").resize((SW, SH), Image.LANCZOS)
SHOT1 = load_shot("f220dba8-image.png"); SHOT2 = load_shot("092e6eac-image.png")
def splash():
    im = Image.new("RGBA", (SW, SH), Y + (255,)); d = ImageDraw.Draw(im)
    g = np.zeros((SH, SW, 4), np.uint8); tt = np.linspace(0, 1, SH)[:, None]
    for k in range(3): g[..., k] = (Y[k] * (1 - tt * 0.5) + O[k] * tt * 0.5).astype(np.uint8)
    g[..., 3] = 255; im = Image.fromarray(g)
    ic = ICON.resize((230, 230), Image.LANCZOS); im.alpha_composite(ic, ((SW - 230) // 2, 400))
    d = ImageDraw.Draw(im); f = ARCH(84); d.text(((SW - f.getlength("LITBUY")) / 2, 650), "LITBUY", font=f, fill=(15, 15, 15))
    f2 = MONT(26, 700); t2 = "Best China Shopping Agent"; d.text(((SW - f2.getlength(t2)) / 2, 760), t2, font=f2, fill=(40, 30, 10))
    return im
SHOT3 = splash()
smask = Image.new("L", (SW * 2, SH * 2), 0); ImageDraw.Draw(smask).rounded_rectangle((0, 0, SW * 2 - 1, SH * 2 - 1), 120, fill=255)
SMASK = smask.resize((SW, SH), Image.LANCZOS)
B = 18
def bezel():
    im = Image.new("RGBA", (SW + 2 * B + 120, SH + 2 * B + 120), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((60, 75, 60 + SW + 2 * B, 75 + SH + 2 * B), 80, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((60, 60, 60 + SW + 2 * B, 60 + SH + 2 * B), 80, fill=(22, 22, 24), outline=(70, 70, 76), width=3)
    return im
BEZ = bezel()
ISL = Image.new("RGBA", (150, 42), (0, 0, 0, 0)); ImageDraw.Draw(ISL).rounded_rectangle((0, 0, 149, 41), 21, fill=(0, 0, 0, 255))
def lbl(txt, sub):
    f1 = MONT(40, 900); f2 = MONT(28, 700)
    w = int(max(f1.getlength(txt), f2.getlength(sub)) + 80); im = Image.new("RGBA", (w + 40, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); d.rounded_rectangle((20, 10, 20 + w, 140), 32, fill=(14, 14, 16, 235))
    d.rounded_rectangle((20, 10, 20 + w, 140), 32, outline=Y, width=3)
    d.text((20 + (w - f1.getlength(txt)) / 2, 26), txt, font=f1, fill=Y)
    d.text((20 + (w - f2.getlength(sub)) / 2, 88), sub, font=f2, fill=(235, 235, 235))
    return im
LBLS = [(0.0, 1.3, lbl("1. LINK IN MEINER BIO", "auf meinem TikTok-Profil")),
        (1.3, 2.55, lbl("LITBUY · 40 % AUF SHIPPING", "Mit dem ersten Link in meiner Bio")),
        (2.55, 3.4, lbl("+ MEIN SPREADSHEET", "über 10.000 Finds zum Bestellen")),
        (3.4, 9, lbl("ACCOUNT ERSTELLEN", "und einmal 40 % auf Shipping sichern"))]
H_SM = text_sprite("SO BESTELLST DU", MONT(38, 800), (255, 255, 255), track=8, shadow=0.7)
H_BIG = text_sprite("LINK IN BIO", ANTON(118), Y, grad=(Y, O), shadow=0.7)
def scr2(y): return SY0 + y * SC   # screenshot px -> output y
def scrx(x): return SX0 + x * SC
TAPS = [(0.85, scrx(330), scr2(951)), (1.95, scrx(590), scr2(1194)), (2.75, scrx(590), scr2(1690)), ]
HILITE = [(0.75, 1.35, (35, 912, 640, 992)), (1.8, 2.6, (60, 868, 1119, 1522)), (2.6, 3.4, (60, 1596, 1119, 1790))]
def phone_layer(base, tl):
    k = ease(tl / 0.45)
    # screen content
    def slide(a_img, b_img, u):
        u = ease(u); scr = Image.new("RGBA", (SW, SH), (255, 255, 255, 255))
        scr.alpha_composite(a_img, (int(-SW * u), 0)); scr.alpha_composite(b_img, (int(SW * (1 - u)), 0)); return scr
    if tl < 1.3: scr = SHOT1.copy()
    elif tl < 1.65: scr = slide(SHOT1, SHOT2, (tl - 1.3) / 0.35)
    elif tl < 3.4: scr = SHOT2.copy()
    elif tl < 3.75: scr = slide(SHOT2, SHOT3, (tl - 3.4) / 0.35)
    else: scr = SHOT3.copy()
    d = ImageDraw.Draw(scr)
    for h0, h1, (x0, y0, x1, y1) in HILITE:
        if h0 <= tl < h1:
            a = min(clamp((tl - h0) / 0.15), clamp((h1 - tl) / 0.15))
            ov = Image.new("RGBA", scr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.rounded_rectangle((x0 * SC, y0 * SC, x1 * SC, y1 * SC), 18, outline=Y + (int(255 * a),), width=5, fill=Y + (int(45 * a),))
            scr.alpha_composite(ov)
    scr.putalpha(SMASK)
    ph = BEZ.copy(); ph.alpha_composite(scr, (60 + B, 60 + B)); ph.alpha_composite(ISL, (60 + B + (SW - 150) // 2, 60 + B + 16))
    # taps (in phone coords)
    for t0, x, y in TAPS:
        u = (tl - t0) / 0.5
        if 0 <= u < 1:
            dd = ImageDraw.Draw(ph); px = x - SX0 + 60 + B; py = y - SY0 + 60 + B
            r = 26 + 40 * ease(u); al = int(200 * (1 - u))
            dd.ellipse((px - r, py - r, px + r, py + r), outline=(255, 255, 255, al), width=6)
            if u < 0.45: dd.ellipse((px - 22, py - 22, px + 22, py + 22), fill=(255, 255, 255, int(170 * (1 - u / 0.45))))
    paste(base, ph, W / 2, SY0 - B - 60 + ph.height / 2 + 140 * (1 - k), k, 0.94 + 0.06 * k)
    paste(base, H_SM, W / 2, 175, clamp((tl - 0.2) / 0.3))
    paste(base, H_BIG, W / 2, 265, clamp((tl - 0.3) / 0.3))
    for l0, l1, sp in LBLS:
        if l0 <= tl < l1:
            a = clamp((tl - l0) / 0.2) if l0 > 0 else clamp((tl - 0.4) / 0.3)
            paste(base, sp, W / 2, 1790 + 20 * (1 - a), a)

# ---------- main loop ----------
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", U, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "16", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(N):
    b = dec.stdout.read(720 * 1280 * 3)
    if len(b) < 720 * 1280 * 3: break
    t = i / FPS
    a = np.frombuffer(b, np.uint8).reshape(1280, 720, 3).copy()
    a = dewm(a, i)
    a = grade(a)
    f = cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(f, (0, 0), 1.2); f = cv2.addWeighted(f, 1.35, bl, -0.35, 0)
    # end: darken lower part softly for the card
    if t > END0:
        k = ease((t - END0) / 0.5)
        bl2 = cv2.GaussianBlur(f, (0, 0), 22)
        f = (f.astype(np.float32) * (1 - k) + bl2.astype(np.float32) * k * 0.55 + f.astype(np.float32) * 0 ).clip(0, 255).astype(np.uint8)
    # intro: soft top gradient behind logo
    if t < 3.0:
        k = 1 - ease((t - 2.4) / 0.6)
        g = np.clip(1 - np.arange(H) / 820, 0, 1)[:, None, None] ** 1.6 * 0.5 * k
        f = (f * (1 - g)).astype(np.uint8)
    base = Image.fromarray(f).convert("RGBA")
    # intro logo
    if t < 3.0:
        out = 1 - ease((t - 2.45) / 0.45)
        sc = back(t / 0.45) * 0.5; paste(base, ICON, W / 2, 175 - (1 - out) * 30, out, sc)
        paste(base, I_SUB, W / 2, 330, clamp((t - 0.35) / 0.3) * out)
        paste(base, I_BIG, W / 2, 415 + 25 * (1 - ease((t - 0.45) / 0.4)), clamp((t - 0.45) / 0.3) * out)
        paste(base, I_TAG, W / 2, 505, clamp((t - 0.75) / 0.3) * out)
    # piece chips
    for s0, e0, sp in CHIPS:
        if s0 <= t < e0:
            a_in = ease((t - s0) / 0.35); a_out = 1 - ease((t - (e0 - 0.35)) / 0.35)
            paste(base, sp, 70 - 60 * (1 - a_in), 250, a_in * a_out, anchor="l")
    # captions
    if 2.9 < t < END0:
        for s0, e0, txt in CAP:
            if s0 <= t < e0:
                c = [x for x in chunks if " ".join(y["t"] for y in x).upper().rstrip(".,") == txt]
                hl = 0
                if c:
                    for j, w in enumerate(c[0]):
                        if t >= w["s"]: hl = j
                sp = cap_sprite(txt, hl)
                pop = back((t - s0) / 0.16, 2.0); sc = 0.88 + 0.12 * pop
                paste(base, sp, W / 2, 1390, clamp((t - s0) / 0.08), sc)
    elif t < 2.9:
        for s0, e0, txt in CAP:
            if s0 <= t < e0:
                paste(base, cap_sprite(txt, -1), W / 2, 1390, clamp((t - s0) / 0.08), 0.9)
    # end card
    if t > END0:
        phone_layer(base, t - END0)
    enc.stdin.write(np.asarray(base.convert("RGB")).tobytes())
    if i % 150 == 0: print("frame", i, flush=True)
enc.stdin.close(); enc.wait(); print("done", i + 1)
