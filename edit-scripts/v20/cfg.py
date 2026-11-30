NAME = 'v20 "Vakuumieren im Winter" (Litbuy, Stil C: Serif-Titel, Glas-Karten, Glitch)'
BRAND = "litbuy"
END_CHIP = "1. LINK IN BIO  ·  40% AUF SHIPPING"
SIL = [(3.37, 3.81), (8.18, 8.53), (10.20, 10.65), (13.15, 13.71), (17.53, 18.08), (21.62, 22.12)]
END = 23.05
FREEZE = 1.9
NCH = 6
ENH = "hqdn3d=1.4:1.1:3:3,cas=0.5,eq=contrast=1.07:brightness=0.03:saturation=1.1:gamma=1.12"
SHOTS = """
SHOTS = [(0.0, 1.12, None), (3.71, 1.0, None), (5.68, 1.28, None), (8.43, 1.05, None), (10.55, 1.3, None), (13.61, 1.0, None),
         (15.34, 1.24, None), (17.98, 1.06, None), (19.32, 1.3, None), (22.02, 1.0, None)]
"""
YFORM = "Y = 690 - (z - 1) * 280"
TITLES = r"""
YEL = (255, 214, 50)
def title_sprite(big, small=None, size=230, **kw):            # style C: editorial serif italic, yellow, soft glow
    m = T.text_mask(big, "serifi", size, 0.0)
    if m.shape[1] > 1000: m = cv2.resize(m, (1000, int(m.shape[0] * 1000 / m.shape[1])), interpolation=cv2.INTER_AREA)
    L = T.shadow(T.glow(T.gradient(m, (255, 228, 110), (255, 176, 40), pad=10), (255, 170, 40), 26, 0.55), 20, 0, 12, 0.5)
    S = None
    if small:
        S = T.shadow(T.solid(T.text_mask(small.upper(), "grotesk", 44, 0.28), WHITE, pad=4), 12, 0, 6, 0.55)
    return L, S
TITLE_P, TITLE_S = title_sprite("Vakuumieren", "das Wichtigste im Winter", size=220)
T1_P, T1_S = title_sprite("nur 1 Klick", "also immer", size=210)
HEADS = [(TITLE_P, TITLE_S, 0.1, 3.42), (T1_P, T1_S, 15.34, 16.9)]
"""
REP = '"Vakuminieren.": "Vakuumieren.", "Vakuminieren": "Vakuumieren", "vakuminiert": "vakuumiert",'
KEY = """KEY = {"vakuumieren", "vakuumieren.", "vakuumiert", "draufklicken", "platz", "leichter", "billiger", "klick", "safe", "weniger", "winter"}"""
SECTIONS = "SECTIONS = []"
CARDS = r'''
def gcard(w, h):                                                     # style C: frosted glass card (background is blurred under it)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 44, fill=(255, 255, 255, 46), outline=(255, 255, 255, 140), width=3)
    return im, d
def gpill(d, cx, cy, txt, k, col=YEL, fcol=(20, 16, 8), size=34):
    f = T.font("mont", size); tw = f.getlength(txt); kk = clamp(k)
    d.rounded_rectangle([cx - tw / 2 - 28, cy - size * 0.9, cx + tw / 2 + 28, cy + size * 0.9], int(size * 0.9), fill=col + (int(255 * kk),))
    d.text((cx, cy + 1), txt, font=f, fill=fcol + (int(255 * kk),), anchor="mm")
def toggle(d, x, y, on):
    d.rounded_rectangle([x, y - 36, x + 128, y + 36], 36, fill=tuple(int(90 + (c - 90) * on) for c in YEL) + (255,))
    kx = x + 36 + 56 * on; d.ellipse([kx - 30, y - 30, kx + 30, y + 30], fill=(255, 255, 255, 255))
def click_card(ts):
    w, h = 840, 330; im, d = gcard(w, h)
    d.text((50, 80), "Versand-Optionen", font=T.font("serifi", 54), fill=(255, 255, 255, 235), anchor="lm")
    d.text((50, 180), "Paket vakuumieren", font=T.font("mont", 40), fill=(255, 255, 255, 255), anchor="lm")
    on = eio((ts - 5.0) / 0.25); toggle(d, w - 190, 180, on)
    if 4.96 <= ts <= 5.5: tap(d, w - 190 + 36 + 56 * on, 180, clamp((ts - 4.96) / 0.45), dark=False)
    if ts > 6.32: gpill(d, w / 2, 275, "wird vakuumiert", back((ts - 6.32) / 0.4, 1.7), size=32)
    return T.shadow(pil2np(im), 22, 0, 16, 0.35)
def benefit_card(ts):
    w, h = 860, 420; im, d = gcard(w, h)
    k = eio((ts - 9.34) / 0.9); cx, cy = 250, 210; bw, bh = 310 - 50 * k, 230 - 140 * k
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(40 - 20 * k), fill=(200, 215, 240, 200), outline=(255, 255, 255, 255), width=4)
    for j in range(4): d.line([(cx - bw / 2 + 20, cy - bh / 2 + 18 + j * (bh - 36) / 3), (cx + bw / 2 - 20, cy - bh / 2 + 22 + j * (bh - 36) / 3)], fill=(255, 255, 255, 120), width=2)
    d.text((cx, 370), "vakuumiert", font=T.font("serifi", 50), fill=(255, 255, 255, int(255 * clamp(k * 2))), anchor="mm")
    for j, (lab, t0) in enumerate((("mehr Platz", 10.74), ("leichter", 12.54), ("billiger", 14.04))):
        if ts > t0: gpill(d, 620, 110 + j * 105, lab, back((ts - t0) / 0.4, 1.7), size=36)
    return T.shadow(pil2np(im), 22, 0, 16, 0.35)
def safe_card(ts):
    w, h = 840, 360; im, d = gcard(w, h)
    d.text((50, 80), "Paket vakuumieren", font=T.font("mont", 40), fill=(255, 255, 255, 255), anchor="lm")
    on = eio((ts - 17.3) / 0.25); toggle(d, w - 190, 80, on)
    if 17.22 <= ts <= 17.75: tap(d, w - 190 + 36 + 56 * on, 80, clamp((ts - 17.22) / 0.45), dark=False)
    if ts > 19.96:
        k = back((ts - 19.96) / 0.45, 1.9); r = 62 * clamp(k, 0, 1.15)
        if r > 4: d.ellipse([150 - r, 220 - r, 150 + r, 220 + r], fill=(102, 214, 72, 255)); d.text((150, 222), "✓", font=T.font("interb", max(4, int(70 * clamp(k, 0, 1.15)))), fill=(255, 255, 255, 255), anchor="mm")
        d.text((250, 220), "ihr seid safe", font=T.font("serifi", 64), fill=(255, 255, 255, int(255 * clamp(k))), anchor="lm")
    if ts > 21.58: gpill(d, w / 2, 315, "viel weniger zahlen", back((ts - 21.58) / 0.4, 1.7), size=32)
    return T.shadow(pil2np(im), 22, 0, 16, 0.35)
CARDS = [(click_card, 3.71, 8.2, 400), (benefit_card, 8.43, 15.2, 410), (safe_card, 16.95, 23.0, 400)]
def cards(comp, ts, bgk):                                            # glass: blur what is behind each card
    for fn, t0, t1, cy in CARDS:
        if not (t0 <= ts <= t1): continue
        k = back((ts - t0) / 0.5, 1.3); a = win(ts, t0, t1, 0.25, 0.25)
        L = place(fn(ts), 540, cy + (1 - clamp(k)) * 60, 0.88 + 0.12 * clamp(k), a, rx=(1 - clamp(k)) * 18, ry=-4 + 2 * np.sin(ts * 0.8))
        gm = np.clip(L[..., 3:4] / 0.16, 0, 1) * bgk
        comp = comp * (1 - gm) + cv2.GaussianBlur(comp, (0, 0), 18) * 0.85 * gm
        comp = over(comp, L, bgk)
    return comp
# style C captions: mixed case Montserrat, spoken word yellow with an underline bar, soft dark band behind
CAPF = T.font("mont", 66)
def caption(ts, canvas):
    ch = next((c for c in CH if c["t0"] <= ts < c["t1"]), None)
    if ch is None: return
    toks = [clean(w["w"]) for w in ch["words"]]; sp = CAPF.getlength(" ") * 1.1; wd = [CAPF.getlength(x) for x in toks]
    total = sum(wd) + sp * (len(toks) - 1); sc0 = min(1.0, 960 / max(total, 1))
    a = (1.0 if ch["prev_adj"] else eo((ts - ch["t0"]) / 0.14)) * (1.0 if ch["adj"] else eio((ch["t1"] - ts) / 0.14))
    lay = Image.new("RGBA", (int(total) + 120, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = 60
    for w, tok, wdt in zip(ch["words"], toks, wd):
        active = w["s"] - 0.03 <= ts <= w["e"] + 0.02; spoken = ts > w["e"]
        col = YEL if active or (spoken and tok.lower() in KEY) else WHITE
        d.text((x, 80), tok, font=CAPF, fill=col + (int(255 * a * (1.0 if active or spoken else 0.55)),), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0, int(160 * a)))
        if active:
            u = eo((ts - w["s"] + 0.03) / 0.16); d.rounded_rectangle([x, 122, x + wdt * u, 132], 5, fill=YEL + (int(255 * a),))
        x += wdt + sp
    if sc0 < 1: lay = lay.resize((int(lay.width * sc0), int(lay.height * sc0)), Image.LANCZOS)
    band = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
    for yy in range(260): bd.line([(0, yy), (W, yy)], fill=(0, 0, 0, int(110 * a * np.sin(np.pi * yy / 260))))
    canvas.alpha_composite(band, (0, 1490)); canvas.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(1620 - lay.height / 2)))
'''
OPENING = """    if 0.3 <= ts <= 3.42:                                            # big Litbuy logo up front
        k = back((ts - 0.3) / 0.5, 1.8); a = win(ts, 0.3, 3.42, 0.15, 0.25)
        comp = over(comp, place(LOGO_P, 540, 300, 0.7 + 0.6 * clamp(k, 0, 1.15), a, rx=(1 - clamp(k)) * 30))
    for tg in (3.71, 8.43, 15.34):                                  # style C: short RGB-split glitch on topic changes
        if tg <= ts < tg + 0.2:
            q = 1 - (ts - tg) / 0.2; sh = int(26 * q)
            comp = np.dstack([np.roll(comp[..., 0], sh, 1), comp[..., 1], np.roll(comp[..., 2], -sh, 1)])
    return comp
"""
POST = """
FUN = T.shadow(T.glow(T.gradient(T.text_mask("spart euch das Geld", "serifi", 110, 0.0), (255, 228, 110), (255, 176, 40), pad=10), (255, 170, 40), 22, 0.5), 18, 0, 12, 0.5)
"""
SFX = """
place(whoosh(0.5, 0.4, 500, 5000), 0.0, -22, 0.0, out=True); place(chime(), 0.35, -22); place(impact(1.1, 40), 0.4, -18); place(pop(640), 0.32, -18)
for t_, f in ((3.71, 3600), (8.43, 3000), (15.34, 4200)): place(scratch(0.18), t_, -22); place(tick(f, 0.04), t_ + 0.05, -24)   # glitch
place(tick(3100), 4.96, -21); place(pop(820), 5.0, -22); place(chime(), 6.36, -27)
place(hiss(), 9.34, -19); place(pop(560), 10.74, -21); place(pop(660), 12.54, -21); place(coin(), 14.04, -21)
place(impact(0.8, 66), 15.4, -18); place(tick(3100), 17.22, -21); place(pop(820), 17.3, -22)
place(riser(0.6), 19.96, -27, 0.6); place(chime(), 19.98, -24); place(coin(), 21.58, -22)
"""
