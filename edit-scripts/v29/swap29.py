"""Swap USFans -> Litbuy in the finished All-Black fit-check (720x1280 source, output 1080x1920@30).
Only the branding is touched: tag pills, 'Jacke · via ...' pill, the two ticker bands, the end card wordmark/badges/link line."""
import sys, glob, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = "/tmp/claude-0/-home-user-Gtbuy-editing-/499d4040-da55-5886-af69-febbdd1532ae/scratchpad"
FD = S + "/work/fonts/"; SRC = sys.argv[1]; OUT = sys.argv[2]; ONLY = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
W, H, K = 1080, 1920, 1.5
Y1 = (248, 220, 76); OR = (238, 138, 58); BK = (14, 14, 14)
def font(n, s, w=None):
    f = ImageFont.truetype(FD + n + ".ttf", int(s))
    if w: f.set_variation_by_axes([w])
    return f

# ---------- small pills ----------
def tag_pills(f7, img):
    """black 'via USFans' pill inside white tag cards -> black pill, yellow 'via Litbuy'"""
    dark = (f7.max(2) < 50).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
    d = ImageDraw.Draw(img); hits = 0
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if not (45 <= w <= 150 and 13 <= h <= 36 and a / (w * h) > 0.6): continue
        above = f7[max(0, y - 7):y - 2, x + 4:x + w - 4]; below = f7[y + h + 2:y + h + 7, x + 4:x + w - 4]
        if above.size == 0 or below.size == 0 or above.min(2).mean() < 190 or below.min(2).mean() < 190: continue
        X0, Y0, X1, Y1_ = x * K - 1, y * K - 1, (x + w) * K + 1, (y + h) * K + 1
        d.rounded_rectangle((X0, Y0, X1, Y1_), int(h * K * 0.18), fill=BK)
        fs = h * K * 0.56; fn = font("Montserrat", fs, 700)
        while fn.getlength("via Litbuy") > (X1 - X0) * 0.86: fs -= 1; fn = font("Montserrat", fs, 700)
        d.text(((X0 + X1) / 2, (Y0 + Y1_) / 2), "via Litbuy", font=fn, fill=Y1, anchor="mm"); hits += 1
    return hits

def jacke_pill(f7, img):
    r = ((f7[..., 0] > 185) & (f7[..., 1] < 90) & (f7[..., 2] < 90)).astype(np.uint8)
    r[460:] = 0
    r = cv2.morphologyEx(r, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(r); d = ImageDraw.Draw(img); hits = 0
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if not (90 <= w <= 470 and 18 <= h <= 70 and a / (w * h) > 0.7 and x < 300): continue
        X0, Y0, X1, Y1_ = x * K - 3, y * K - 3, (x + w) * K + 3, (y + h) * K + 3
        d.rounded_rectangle((X0, Y0, X1, Y1_), (Y1_ - Y0) / 2, fill=Y1)
        fs = (Y1_ - Y0) * 0.5; fn = font("Montserrat", fs, 800)
        while fn.getlength("Jacke · via Litbuy") > (X1 - X0) * 0.84: fs -= 1; fn = font("Montserrat", fs, 800)
        d.text(((X0 + X1) / 2, (Y0 + Y1_) / 2), "Jacke · via Litbuy", font=fn, fill=BK, anchor="mm"); hits += 1
    return hits

# ---------- ticker bands ----------
def band_poly(y0l, y0r, th, m=6):
    return np.array([[-20, (y0l - m) * K], [W + 20, (y0r - m) * K], [W + 20, (y0r + th + m) * K], [-20, (y0l + th + m) * K]], np.float32)
RED = dict(y0l=506, y0r=506 - 0.1214 * 720, th=86); WHT = dict(y0l=626, y0r=626 + 0.0882 * 720, th=86)
def band_sprite(text, bg, fg, length=4200):
    h = int(86 * K + 12); im = Image.new("RGBA", (length, h), bg + (255,)); d = ImageDraw.Draw(im)
    fn = font("Montserrat", 70, 900); x = 0
    while x < length:
        d.text((x, h / 2), text, font=fn, fill=fg, anchor="lm"); x += fn.getlength(text) + 10
    return np.asarray(im).astype(np.float32)
RS = band_sprite("VIA LITBUY  •  MAISON MARGIELA  •  DIOR  •  ", Y1, BK)
WS = band_sprite("VIA LITBUY  •  ", BK, Y1)
def warp_band(spr, b, off):
    th = 86 * K + 12; L = spr.shape[1]
    src = np.float32([[off, 0], [off + W + 40, 0], [off + W + 40, th], [off, th]])
    dst = band_poly(b["y0l"], b["y0r"], b["th"])
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(spr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def band_masks(f7):
    R = ((f7[..., 0] > 160) & (f7[..., 1] < 100) & (f7[..., 2] < 100))
    Wt = f7.min(2) > 200; Dk = f7.max(2) < 70
    out = []
    for b, core in ((RED, R | (Wt & 0)), (WHT, Wt)):
        poly = (band_poly(b["y0l"], b["y0r"], b["th"], m=0) / K).astype(np.int32)
        pm = np.zeros(f7.shape[:2], np.uint8); cv2.fillPoly(pm, [poly], 1)
        if b is RED: core = R | (Wt & (cv2.dilate(R.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0))
        else: core = Wt | (Dk & (cv2.dilate(Wt.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0))
        m = (core & (pm > 0)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
        # column-wise fill inside the strip (band is a full-height strip where present)
        cols = (m.sum(0) > b["th"] * 0.45).astype(np.uint8)
        cols = cv2.morphologyEx(cols[None], cv2.MORPH_CLOSE, np.ones((1, 15), np.uint8))[0]
        mm = (pm * cols[None]).astype(np.float32)
        out.append(mm)
    return out

# ---------- end card ----------
def wordmark():
    fn = font("Unbounded", 190, 900); txt = "LITBUY"
    tw = int(fn.getlength(txt)) + 80; th = 300
    m = Image.new("L", (tw, th), 0); ImageDraw.Draw(m).text((40, 30), txt, font=fn, fill=255)
    M = np.asarray(m).astype(np.float32) / 255
    out = np.zeros((th + 30, tw, 4), np.float32)
    sh = cv2.GaussianBlur(M, (0, 0), 12); out[22:22 + th, :, 3] = sh * 0.55          # shadow
    for dy in range(12, 0, -1):                                                             # extrude
        a = M; ys = dy
        col = np.array([150, 70, 18], np.float32)
        al = out[ys:ys + th, :, 3:4]; out[ys:ys + th, :, :3] = out[ys:ys + th, :, :3] * (1 - a[..., None]) + col * a[..., None]
        out[ys:ys + th, :, 3] = np.maximum(out[ys:ys + th, :, 3], a)
    t = np.linspace(0, 1, th)[:, None, None]; g = np.array(Y1, np.float32) * (1 - t) + np.array(OR, np.float32) * t
    out[:th, :, :3] = out[:th, :, :3] * (1 - M[..., None]) + g * M[..., None]; out[:th, :, 3] = np.maximum(out[:th, :, 3], M)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8) if False else (np.dstack([np.clip(out[..., :3], 0, 255), out[..., 3:] * 255])).astype(np.uint8), "RGBA")
    im = im.crop(im.getbbox()); s = 930 / im.width
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
WM = wordmark()
def badge():
    w, h = int(79 * K), int(28 * K); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 6, fill=Y1); d.text((w / 2, h / 2), "Litbuy", font=font("Montserrat", 25, 800), fill=BK, anchor="mm"); return im
BADGE = badge()

def alpha_img(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(Image.fromarray((np.asarray(im.getchannel("A")).astype(np.float32) * max(a, 0)).astype(np.uint8))); return im

def recolor_red(arr, box):
    x0, y0, x1, y1 = [int(v) for v in box]; R = arr[y0:y1, x0:x1].astype(np.float32)
    k = (np.clip(((R[..., 0] - np.maximum(R[..., 1], R[..., 2])) / (R[..., 0] + 1) - 0.4) / 0.25, 0, 1) * (R[..., 0] > 25))[..., None]
    lum = R[..., :1] / 235; tgt = np.array(Y1, np.float32) * np.clip(lum, 0, 1.1)
    arr[y0:y1, x0:x1] = np.clip(R * (1 - k) + tgt * k, 0, 255).astype(np.uint8)

def end_card(i, f7, arr):
    wm_r = f7[150:270, 40:680]; red = ((wm_r[..., 0] > 150) & (wm_r[..., 1] < 80)).mean()
    fade = 1.0 if i < 452 else np.clip(f7[900:1250].mean() / 38.5, 0, 1)
    a_wm = float(np.clip(red / 0.32, 0, 1)); fade = float(fade)
    if i >= 401: a_wm = 1.0
    # erase old wordmark: inpaint high-pass/red pixels in the box, then re-blur the box
    x0, y0, x1, y1 = int(15 * K), int(135 * K), int(705 * K), int(305 * K)
    reg = arr[y0:y1, x0:x1]
    if a_wm > 0.01 or red > 0.002 or i >= 401:
        rr = reg.astype(np.int16); dr = rr[..., 0] - np.maximum(rr[..., 1], rr[..., 2]); m = ((dr > 45) | ((dr > 14) & (dr > 0.3 * rr[..., 0]))).astype(np.uint8)
        bl = cv2.GaussianBlur(reg, (0, 0), 6); hp = (np.abs(reg.astype(np.int16) - bl).max(2) > 18).astype(np.uint8)
        m = cv2.dilate(m | hp, np.ones((11, 11), np.uint8))
        rep = cv2.inpaint(reg, m * 255, 9, cv2.INPAINT_TELEA); rep = cv2.GaussianBlur(rep, (0, 0), 14)
        mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 4)[..., None]
        arr[y0:y1, x0:x1] = (reg * (1 - mf) + rep * mf).astype(np.uint8)
    # recolor checks, link icon, link outline (red -> Litbuy yellow)
    if i >= 398:
        recolor_red(arr, (60 * K, 400 * K, 125 * K, 650 * K))
    if i >= 420:
        recolor_red(arr, (80 * K, 715 * K, 650 * K, 820 * K))
    img = Image.fromarray(arr).convert("RGBA")
    # link subline: cover "1. Link -> USFans" and rewrite
    sub = f7[780:803, 180:380].astype(np.int16); vis = ((sub[..., 0] - sub[..., 2]) > 60).mean()
    if i >= 432: vis = 1.0
    if vis > 0.01:
        a = np.clip(vis / 0.09, 0, 1) * fade
        bgc = tuple(int(v) for v in np.median(arr[int(781 * K):int(802 * K), int(380 * K):int(420 * K)].reshape(-1, 3), 0))
        d = ImageDraw.Draw(img); d.rectangle((178 * K, 779 * K, 400 * K, 804 * K), fill=bgc + (255,))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.text((182 * K, 791.5 * K), "1. Link  ›  Litbuy  ·  40 % auf Shipping", font=font("Montserrat", 25, 700), fill=Y1, anchor="lm")
        img.alpha_composite(alpha_img(lay, a))
    # badges
    for by in (413, 613):
        b = f7[by:by + 28, 583:662].astype(np.int16); vis = ((b[..., 0] - b[..., 2]) > 90).mean()
        if i >= 420 and by == 413 or i >= 425: vis = 1.0
        if vis > 0.02 and i >= 399:
            a = np.clip(vis / 0.55, 0, 1) * fade
            reg = np.asarray(img)[int((by - 2) * K):int((by + 30) * K), int(578 * K):int(667 * K), :3].astype(np.float32)
            bgm = np.median(np.asarray(img)[int((by - 6) * K):int((by - 3) * K), int(578 * K):int(667 * K), :3].reshape(-1, 3), 0)
            img.paste(Image.fromarray(np.full_like(reg, bgm).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), (int(578 * K), int((by - 2) * K)))
            img.alpha_composite(alpha_img(BADGE, a), (int(583 * K), int(by * K)))
    # wordmark
    if a_wm > 0.01:
        a = a_wm * fade; wm = WM
        if a_wm < 0.95: wm = WM.filter(ImageFilter.GaussianBlur((1 - a_wm) * 10))
        img.alpha_composite(alpha_img(wm, a), ((W - WM.width) // 2, int(205 * K - WM.height / 2)))
    return np.asarray(img.convert("RGB")).copy()

# ---------- main ----------
frames = sorted(glob.glob(S + "/v29/fr/*.png")); N = len(frames)
enc = None
if ONLY is None:
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", SRC,
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
log = {}
for i in (ONLY or range(N)):
    f7 = np.asarray(Image.open(frames[i]).convert("RGB"))
    arr = cv2.resize(f7, (W, H), interpolation=cv2.INTER_LANCZOS4)
    if 130 <= i <= 280:
        img = Image.fromarray(arr); log.setdefault("tag", 0); log["tag"] += tag_pills(f7, img); arr = np.asarray(img).copy()
    if 280 <= i <= 304:
        img = Image.fromarray(arr); log.setdefault("jp", 0); log["jp"] += jacke_pill(f7, img); arr = np.asarray(img).copy()
    if 302 <= i <= 360:
        mr, mw = band_masks(f7); dim = 1.0
        if i >= 350:
            # fade-out: use full strips with alpha from remaining old red at the left edge
            ed = f7[440:600, 0:60].astype(np.int16); rm_ = (ed[..., 0] - ed[..., 1]) > 40; fa = np.clip(rm_.mean() / 0.3, 0, 1); dim = np.clip(np.median(ed[..., 0][rm_]) / 200, 0, 1) if rm_.any() else 1.0
            full = []
            for b in (RED, WHT):
                pm = np.zeros(f7.shape[:2], np.float32); cv2.fillPoly(pm, [(band_poly(b["y0l"], b["y0r"], b["th"], m=0) / K).astype(np.int32)], 1.0); full.append(pm * fa)
            mr, mw = np.maximum(mr, full[0]), np.maximum(mw, full[1])
        for mm, spr, sp in ((mr, RS, -7), (mw, WS, 6)):
            if mm.sum() < 50: continue
            off = 600 + sp * (i - 302) if sp > 0 else 1400 + sp * (i - 302)
            mm = cv2.resize(mm, (W, H)); mm = cv2.GaussianBlur(mm, (0, 0), 1.5)
            band = warp_band(spr, RED if spr is RS else WHT, off)
            a = band[..., 3:4] / 255 * mm[..., None]
            arr = np.clip(arr * (1 - a) + band[..., :3] * dim * a, 0, 255).astype(np.uint8)
    if i >= 386:
        arr = end_card(i, f7, arr)
    if enc: enc.stdin.write(arr.tobytes())
    else: Image.fromarray(arr).save(S + f"/v29/o_{i:04d}.png")
if enc: enc.stdin.close(); enc.wait()
print("done", log)
