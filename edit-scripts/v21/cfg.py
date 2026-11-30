NAME = 'v21 "5 Tipps für günstigen Versand" (Litbuy, Stil D: Sticker, Riesen-Nummern, gelbe Karten, Karaoke-Untertitel)'
BRAND = "litbuy"
END_CHIP = "1. LINK IN BIO  ·  1× 40% AUF SHIPPING"
SIL = [(2.19, 2.70), (9.38, 9.88), (13.66, 14.16), (16.25, 16.72), (17.85, 18.39), (20.88, 21.34), (22.89, 23.36), (24.75, 25.34),
       (27.27, 27.76), (30.93, 31.39), (39.93, 40.41), (45.53, 45.95), (49.83, 50.39)]
END = 51.4
FREEZE = 1.9
NCH = 12
ENH = "hqdn3d=1.4:1.1:3:3,cas=0.5,eq=contrast=1.06:brightness=0.01:saturation=1.06:gamma=1.04"
SHOTS = """
SHOTS = [(0.0, 1.1, None), (2.6, 1.0, None), (4.97, 1.26, None), (7.05, 1.04, None), (9.78, 1.3, None), (12.51, 1.0, None),
         (14.06, 1.24, None), (16.62, 1.04, None), (18.29, 1.3, None), (21.24, 1.0, None), (23.26, 1.26, None), (25.24, 1.0, None),
         (27.66, 1.28, None), (29.57, 1.05, None), (32.07, 1.38, 345), (37.19, 1.0, None), (40.31, 1.26, None), (42.85, 1.04, None),
         (45.85, 1.3, None), (48.33, 1.05, None)]
"""
YFORM = "Y = 690 - (z - 1) * 280"
TITLES = r"""
YEL, BLK = (255, 214, 50), (14, 14, 16)
def sticker(text, size=110, bg=YEL, fg=BLK, rot=-4, font="unb"):      # style D: die-cut sticker label
    f = T.font(font, size); tw = int(f.getlength(text)); asc, desc = f.getmetrics(); th = asc + desc
    im = Image.new("RGBA", (tw + 90, th + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, tw + 83, th + 63], 26, fill=(255, 255, 255, 255))
    d.rounded_rectangle([16, 16, tw + 73, th + 53], 18, fill=bg + (255,))
    d.text((45, 35 + asc * 0.02), text, font=f, fill=fg + (255,))
    return T.shadow(pil2np(im.rotate(rot, expand=True, resample=Image.BICUBIC)), 16, 0, 12, 0.45)
def title_sprite(big, small=None, size=150, **kw):
    L = sticker(big, size, YEL, BLK, -4); S = sticker(small, 46, BLK, WHITE, 3, "unb6") if small else None
    return L, S
TITLE_P, TITLE_S = title_sprite("5 TIPPS", "für günstigen Versand", size=170)
HEADS = [(TITLE_P, TITLE_S, 0.1, 2.25)]
"""
WORDRULES = """    if tok == "Lit" and i + 2 < len(raw) and raw[i + 2]["w"].startswith("-Account"):
        words.append(dict(w="Litbuy-Account,", s=w["s"], e=raw[i + 2]["e"])); i += 3; continue
    if tok == "1x40": words.append(dict(w="1× 40 %", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
    if tok == "Jacken" and i + 1 < len(raw) and raw[i + 1]["w"].startswith("-Vakum"):
        words.append(dict(w="Jacken-Vakuumieren,", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
    if tok == "3" and i + 1 < len(raw) and raw[i + 1]["w"] == "-5":
        words.append(dict(w="3–5", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
"""
REP = '"vakumiert": "vakuumiert", "erhält": "erhaltet", "meiner": "in meiner",'
KEY = """KEY = {"tipps", "günstigen", "schuhkartons", "schuhkartons,", "platz", "höher", "jacken-vakuumieren", "vakuumiert", "mehr", "zahlen",
       "3–5", "kilogramm", "meisten", "geringsten", "litbuy-account", "1× 40 %", "shipping", "wiederholen", "coupon", "beliebig", "vollen"}"""
SECTIONS = "SECTIONS = []"
PH_MAP = """PH_MAP = ([32.2, 32.9, 33.6, 33.8, 34.0, 34.3, 34.6, 35.67, 36.3, 36.6, 36.7, 36.8, 37.15],
          [6.0, 6.5, 6.98, 7.22, 7.62, 7.9, 8.2, 8.76, 9.66, 11.3, 11.6, 12.2, 12.55])"""
CARDS = r'''
def ycard(w, h):                                                     # style D: solid Litbuy-yellow cards, black type
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=YEL + (255,), outline=BLK + (255,), width=6)
    return im, d
def bpill(d, cx, cy, txt, k, col=BLK, fcol=WHITE, size=30):
    f = T.font("unb", size); tw = f.getlength(txt); kk = clamp(k)
    d.rounded_rectangle([cx - tw / 2 - 24, cy - size * 0.95, cx + tw / 2 + 24, cy + size * 0.95], int(size * 0.95), fill=col + (int(255 * kk),))
    d.text((cx, cy + 1), txt, font=f, fill=fcol + (int(255 * kk),), anchor="mm")
def yhead(d, w, txt): d.text((w / 2, 56), txt, font=T.font("unb", 34), fill=BLK + (255,), anchor="mm")
def jacket(d, cx, cy, s, a=255):
    col = (70, 110, 200, a); dk = (20, 30, 70, a)
    d.rounded_rectangle([cx - 80 * s, cy - 90 * s, cx + 80 * s, cy + 95 * s], int(40 * s), fill=col, outline=dk, width=4)
    d.rounded_rectangle([cx - 150 * s, cy - 80 * s, cx - 70 * s, cy + 60 * s], int(36 * s), fill=col, outline=dk, width=4)
    d.rounded_rectangle([cx + 70 * s, cy - 80 * s, cx + 150 * s, cy + 60 * s], int(36 * s), fill=col, outline=dk, width=4)
    for j in range(1, 4): d.line([(cx - 78 * s, cy - 90 * s + j * 46 * s), (cx + 78 * s, cy - 90 * s + j * 46 * s)], fill=dk, width=4)
def box_card(ts):
    w, h = 860, 400; im, d = ycard(w, h); yhead(d, w, "SCHUHKARTON")
    box_icon(d, 230, 230, 1.35, col=(205, 140, 70), edge=(60, 30, 10))
    if ts > 3.3:
        k = eo((ts - 3.3) / 0.25); L = 100; d.line([(230 - L, 230 - L * 0.8), (230 - L + 2 * L * k, 230 - L * 0.8 + 1.6 * L * k)], fill=(210, 30, 30, 255), width=16)
        k2 = eo((ts - 3.48) / 0.25)
        if k2 > 0: d.line([(230 + L, 230 - L * 0.8), (230 + L - 2 * L * k2, 230 - L * 0.8 + 1.6 * L * k2)], fill=(210, 30, 30, 255), width=16)
    if ts > 5.65: bpill(d, 630, 180, "VIEL PLATZ", back((ts - 5.65) / 0.35, 1.7))
    if ts > 8.19: bpill(d, 630, 290, "PREIS HÖHER", back((ts - 8.19) / 0.35, 1.7), (210, 40, 40), WHITE)
    return T.shadow(pil2np(im), 20, 0, 16, 0.45)
def jacket_card(ts):
    w, h = 860, 420; im, d = ycard(w, h); yhead(d, w, "JACKEN OHNE VAKUUM")
    jacket(d, 230, 245, 0.95)
    for j, (lab, t0, col) in enumerate((("NEHMEN PLATZ", 12.71, BLK), ("PREIS HÖHER", 16.01, (210, 40, 40)), ("MEHR ZAHLEN", 19.25, (210, 40, 40)))):
        if ts > t0: bpill(d, 630, 140 + j * 100, lab, back((ts - t0) / 0.35, 1.7), col, WHITE, 28)
    return T.shadow(pil2np(im), 20, 0, 16, 0.45)
def vac_card(ts):
    w, h = 860, 400; im, d = ycard(w, h); yhead(d, w, "JACKEN VAKUUMIERT")
    k = eio((ts - 21.63) / 0.8); cx, cy = 260, 230
    if k < 1: jacket(d, cx, cy, 0.9 - 0.2 * k, int(255 * (1 - k)))
    bw, bh = 400 - 70 * k, 250 - 160 * k
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(40 - 20 * k), fill=(170, 190, 225, int(90 + 140 * k)), outline=BLK + (255,), width=5)
    if ts > 24.03: bpill(d, 640, 230, "MEHR PLATZ", back((ts - 24.03) / 0.35, 1.7), (40, 150, 60), WHITE, 32)
    return T.shadow(pil2np(im), 20, 0, 16, 0.45)
def kg_card(ts):
    w, h = 860, 400; im, d = ycard(w, h); yhead(d, w, "GEWICHT PRO HAUL")
    x0, x1, y = 70, w - 70, 200; MX = 10
    d.rounded_rectangle([x0, y - 22, x1, y + 22], 22, fill=(255, 245, 200, 255), outline=BLK + (255,), width=4)
    gx0, gx1 = x0 + (x1 - x0) * 3 / MX, x0 + (x1 - x0) * 5 / MX
    d.rounded_rectangle([gx0, y - 22, gx1, y + 22], 10, fill=(60, 170, 70, 255))
    for kg in range(0, MX + 1, 1):
        x = x0 + (x1 - x0) * kg / MX; d.line([(x, y + 26), (x, y + 40)], fill=BLK + (255,), width=3)
        if kg in (0, 3, 5, 10): d.text((x, y + 62), f"{kg} kg", font=T.font("unb6", 24), fill=BLK + (255,), anchor="mm")
    v = float(np.interp(ts, [25.3, 26.2, 27.0], [0.5, 9.0, 4.0])); mx = x0 + (x1 - x0) * v / MX
    d.polygon([(mx, y - 30), (mx - 18, y - 62), (mx + 18, y - 62)], fill=BLK + (255,))
    if ts > 28.39: bpill(d, w / 2 - 180, 335, "AM MEISTEN SPAREN", back((ts - 28.39) / 0.35, 1.7), BLK, WHITE, 24)
    if ts > 30.85: bpill(d, w / 2 + 210, 335, "GÜNSTIGSTER VERSAND", back((ts - 30.85) / 0.35, 1.7), (40, 150, 60), WHITE, 22)
    return T.shadow(pil2np(im), 20, 0, 16, 0.45)
def repeat_card(ts):
    w, h = 860, 440; im, d = ycard(w, h); yhead(d, w, "PRO ACCOUNT 1 COUPON")
    for j, t0 in enumerate((41.03, 42.85, 44.11)):
        if ts < t0: continue
        k = back((ts - t0) / 0.4, 1.7); y = 135 + j * 82
        bpill(d, 230, y, f"ACCOUNT {j + 1}", clamp(k), BLK, WHITE, 28)
        bpill(d, 600, y, "1× 40% SHIPPING", clamp(k), WHITE, BLK, 28)
    if ts > 46.87: bpill(d, w / 2, 395, "BELIEBIG ANWENDEN", back((ts - 46.87) / 0.35, 1.7), (40, 150, 60), WHITE, 28)
    return T.shadow(pil2np(im), 20, 0, 16, 0.45)
def fullprice_card(ts):
    w, h = 820, 300; im, d = ycard(w, h); yhead(d, w, "VERSANDKOSTEN")
    f = T.font("unb", 70); d.text((w / 2, 165), "VOLLER PREIS", font=f, fill=BLK + (255,), anchor="mm")
    if ts > 49.45:
        k = eo((ts - 49.45) / 0.3); tw = f.getlength("VOLLER PREIS"); d.line([(w / 2 - tw / 2 - 10, 170), (w / 2 - tw / 2 - 10 + (tw + 20) * k, 160)], fill=(210, 30, 30, 255), width=14)
    if ts > 50.97: bpill(d, w / 2, 255, "NICHT MIT LITBUY", back((ts - 50.97) / 0.35, 1.7), BLK, WHITE, 26)
    return T.shadow(pil2np(im), 20, 0, 16, 0.45)
CARDS = [(box_card, 2.6, 9.32, 390), (jacket_card, 11.63, 20.9, 395), (vac_card, 21.24, 24.78, 390), (kg_card, 25.24, 31.85, 390),
         (repeat_card, 40.31, 48.3, 400), (fullprice_card, 48.33, 51.38, 380)]
# style D captions: karaoke fill (white -> yellow, left to right), Unbounded, two-line max
CAPF = T.font("unb", 54)
def caption(ts, canvas):
    ch = next((c for c in CH if c["t0"] <= ts < c["t1"]), None)
    if ch is None: return
    toks = [clean(w["w"]) for w in ch["words"]]; sp = CAPF.getlength(" "); wd = [CAPF.getlength(x) for x in toks]
    total = sum(wd) + sp * (len(toks) - 1); sc0 = min(1.0, 960 / max(total, 1))
    a = (1.0 if ch["prev_adj"] else eo((ts - ch["t0"]) / 0.14)) * (1.0 if ch["adj"] else eio((ch["t1"] - ts) / 0.14))
    Wl = int(total) + 100; base = Image.new("RGBA", (Wl, 150), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
    fill = Image.new("RGBA", (Wl, 150), (0, 0, 0, 0)); fd = ImageDraw.Draw(fill); x = 50; fx = 50
    for w, tok, wdt in zip(ch["words"], toks, wd):
        bd.text((x, 75), tok, font=CAPF, fill=(255, 255, 255, int(255 * a)), anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0, int(220 * a)))
        fd.text((x, 75), tok, font=CAPF, fill=YEL + (int(255 * a),), anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0, int(220 * a)))
        p = clamp((ts - w["s"]) / max(w["e"] - w["s"], 0.08))
        if p > 0: fx = x + wdt * p if p < 1 else x + wdt + sp
        x += wdt + sp
    m = Image.new("L", (Wl, 150), 0); ImageDraw.Draw(m).rectangle([0, 0, int(fx), 150], fill=255)
    base.paste(fill, (0, 0), Image.fromarray((np.asarray(m) * (np.asarray(fill)[..., 3] / 255)).astype(np.uint8)))
    if sc0 < 1: base = base.resize((int(base.width * sc0), int(base.height * sc0)), Image.LANCZOS)
    canvas.alpha_composite(base, (int(W / 2 - base.width / 2), int(1560 - base.height / 2)))
'''
OPENING = r"""    if 0.3 <= ts <= 2.5:                                            # big Litbuy logo up front
        k = back((ts - 0.3) / 0.5, 1.8); a = win(ts, 0.3, 2.5, 0.15, 0.25)
        comp = over(comp, place(LOGO_P, 540, 280, 0.7 + 0.6 * clamp(k, 0, 1.15), a, rx=(1 - clamp(k)) * 30))
    for (num, lab, t0, t1) in TIPS:                                 # huge outlined tip number behind the person
        if t0 <= ts <= t1:
            k = back((ts - t0) / 0.5, 1.5); a = win(ts, t0, t1, 0.2, 0.3) * 0.9
            comp = over(comp, place(NUMS[num], 250 if num % 2 else 830, 1000, 0.8 + 0.2 * clamp(k), a, rz=-6 if num % 2 else 6), bgk)
        if t0 <= ts <= t0 + 1.7:                                       # tip sticker pops in at the top
            k = back((ts - t0) / 0.4, 2.0); a = win(ts, t0, t0 + 1.7, 0.1, 0.25)
            comp = over(comp, place(STK[num], 540, 112, 0.45 + 0.4 * clamp(k, 0, 1.2), a, rz=(1 - clamp(k)) * 12))
        if t0 <= ts < t0 + 0.22:                                       # zoom punch on every new tip
            q = 1 - (ts - t0) / 0.22; comp = zoom_blur(comp, 540, 900, 0.07 * q)
    return comp
"""
POST = r"""
TIPS = [(1, "SCHUHKARTONS RAUS", 2.6, 9.32), (2, "JACKEN VAKUUMIEREN", 9.78, 24.78), (3, "3–5 KG PRO HAUL", 25.24, 31.85),
        (4, "LITBUY-ACCOUNT", 32.07, 37.1), (5, "WIEDERHOLEN", 37.19, 51.38)]
def _num(n):
    m = T.text_mask(f"0{n}", "anton", 620, 0.0); o = T.outline(m, 10, YEL, pad=20)
    return T.shadow(o, 12, 0, 10, 0.35)
NUMS = {n: _num(n) for n, *_ in TIPS}
STK = {n: sticker(f"TIPP {n}: {lab}", 52, YEL if n % 2 else WHITE, BLK, -3 if n % 2 else 3) for n, lab, *_ in TIPS}
FUN = sticker("GÜNSTIG VERSENDEN!", 70, YEL, BLK, -3)
"""
SFX = """
place(whoosh(0.5, 0.4, 600, 6000), 0.0, -21, 0.0, out=True); place(pop(520), 0.15, -16); place(impact(0.9, 58), 0.35, -16); place(pop(700), 0.45, -18)
for t_, f0, fp in ((2.6, 50, 560), (9.78, 44, 620), (25.24, 56, 680), (32.07, 48, 740), (37.19, 40, 800)):
    place(whoosh(0.3, 0.6, 400, 4000), t_, -24, 0.18); place(impact(0.7, f0), t_, -18); place(pop(fp), t_ + 0.12, -19)
place(scratch(), 3.32, -21); place(scratch(), 3.5, -24); place(tick(2400), 5.65, -24); place(impact(0.6, 72), 8.19, -21)
for k_, t_ in enumerate((12.71, 16.01, 19.25)): place(tick(2000 + 300 * k_, 0.06), t_, -23)
place(hiss(), 21.63, -19); place(chime(), 24.05, -25)
place(whoosh(0.5, 0.5, 300, 2500), 25.4, -27, 0.1); place(tick(2600), 28.39, -24); place(coin(), 30.85, -21)
place(tick(2900), 33.6, -24); place(tick(3200), 34.3, -24); place(pop(660), 35.67, -17)
for k_, t_ in enumerate((41.03, 42.85, 44.11)): place(coin(), t_, -22 - k_)
place(chime(), 46.9, -26); place(scratch(), 49.47, -21); place(impact(0.8, 60), 50.97, -18)
"""
