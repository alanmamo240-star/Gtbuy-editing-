NAME = 'v12 "Top 5 Anzüge" brand list (Litbuy, mit Bildern)'
BRAND = "litbuy"
SIL = [(1.19, 1.65), (5.04, 5.46), (5.74, 6.44)]
END = 7.6
FREEZE = 1.8
NCH = 3
SHOTS = """
SHOTS = [(0.0, 1.05, None), (SEGS[1][0], 1.16, None), (2.98, 1.0, None), (4.3, 1.18, None), (SEGS[2][0], 1.05, None),
         (6.9, 1.16, None)]
"""
YFORM = "Y = 690 - (z - 1) * 280"
TITLES = """
TITLE_P, TITLE_S = title_sprite("TOP 5 ANZÜGE", "FÜR EURE NÄCHSTE HAUL", size=160)
HEADS = [(TITLE_P, TITLE_S, 0.1, 7.55)]
"""
WORDRULES = """    if tok == "Nike" and i + 1 < len(raw) and raw[i + 1]["w"] == "Miller":
        words.append(dict(w="Nike Miler", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
    if tok == "A" and i + 1 < len(raw) and raw[i + 1]["w"].startswith("-Law"):
        words.append(dict(w="Alo", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
    if tok == "Under" and i + 1 < len(raw): words.append(dict(w="Under Armour", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
    if tok == "Encloth": words.append(dict(w="On Cloud", s=7.0, e=7.4)); i += 1; continue
"""
REP = '"Lululeven": "Lululemon",'
KEY = """KEY = {"lululemon", "under armour", "nike miler", "alo", "on cloud"}"""
SECTIONS = "SECTIONS = []"
CARDS = r'''
BRANDS = [("Lululemon", 0.05, "lululemon"), ("Under Armour", 1.64, "underarmour"), ("Nike Miler", 2.98, "nike"), ("Alo", 4.3, "alo"), ("On Cloud", 7.03, "oncloud")]
PW, PH = 250, 300
def _panel(key, name):
    p = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle([0, 0, PW - 1, PH - 1], 24, fill=(245, 245, 245, 255))
    im = Image.open(f"img/suits/{key}.png").convert("RGB"); ih = PH - 50
    s_ = max(PW / im.width, ih / im.height); im = im.resize((int(im.width * s_), int(im.height * s_)), Image.LANCZOS)
    l, t = (im.width - PW) // 2, max(0, (im.height - ih) // 3); im = im.crop((l, t, l + PW, t + ih))
    m = Image.new("L", (PW, ih), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, PW - 1, ih + 40], 24, fill=255); p.paste(im, (0, 0), m)
    d.rectangle([0, ih, PW, PH - 24], fill=(20, 20, 24, 255)); d.rounded_rectangle([0, ih, PW - 1, PH - 1], 24, fill=(20, 20, 24, 255)); d.rectangle([0, ih, PW, ih + 20], fill=(20, 20, 24, 255))
    d.text((PW / 2, ih + 25), name.upper(), font=T.font("interb", 24), fill=(255, 214, 50, 255), anchor="mm")
    return p
PANELS = [_panel(k, n) for n, _, k in BRANDS]
def list_card(ts):
    w, h = 800, 360; im, d = card_base(w, h)
    d.text((240, 40), "TRAININGSANZÜGE", font=T.font("grotesk", 26), fill=(255, 255, 255, 170), anchor="mm")
    cur = max([j for j, b in enumerate(BRANDS) if ts >= b[1]] or [-1])
    for j, (name, t0, _) in enumerate(BRANDS):
        if ts < t0 - 0.02: continue
        k = back((ts - t0) / 0.4, 1.7); y = 66 + j * 55; act = j == cur
        x0 = 24 + (1 - clamp(k)) * 50
        d.rounded_rectangle([x0, y, 470, y + 46], 23, fill=(OR if act else (40, 40, 46)) + (int(255 * clamp(k)),))
        d.ellipse([x0 + 14, y + 15, x0 + 34, y + 35], fill=(255, 255, 255, int(255 * clamp(k))) if act else OR + (int(255 * clamp(k)),))
        d.text((x0 + 48, y + 26), name.upper(), font=T.font("interb", 28), fill=((20, 16, 8) if act else (255, 255, 255)) + (int(255 * clamp(k)),), anchor="lm")
        if not act: d.text((446, y + 26), "✓", font=T.font("interb", 28), fill=GREEN + (int(255 * clamp(k)),), anchor="mm")
    if cur >= 0:
        t0 = BRANDS[cur][1]; k = back((ts - t0) / 0.45, 1.6); sc = 0.8 + 0.2 * clamp(k, 0, 1.1)
        p = PANELS[cur].resize((max(1, int(PW * sc)), max(1, int(PH * sc))), Image.LANCZOS)
        a = clamp(eo((ts - t0) / 0.2)); pa = np.asarray(p).copy(); pa[..., 3] = (pa[..., 3] * a).astype(np.uint8)
        im.alpha_composite(Image.fromarray(pa), (int(520 + PW / 2 - p.width / 2 + (1 - clamp(k)) * 50), int(30 + PH / 2 - p.height / 2)))
    return T.shadow(pil2np(im), 24, 0, 18, 0.45)
CARDS = [(list_card, 0.05, 7.58, 222)]
'''
SFX = """
place(whoosh(0.5, 0.4, 600, 6000), 0.0, -21, 0.0, out=True); place(impact(), 0.4, -14)
for k, t_ in enumerate((0.05, 1.64, 2.98, 4.3)): place(pop(480 + 70 * k), t_, -17); place(tick(2400 + 150 * k), t_ + 0.02, -27)
place(riser(0.8), 7.03, -24, 0.8); place(impact(1.0, 55), 7.03, -15); place(pop(800), 7.03, -17)
"""

OPENING = """    if 0.1 <= ts <= 1.5:                                             # big Litbuy logo up front
        k = back((ts - 0.1) / 0.45, 1.8); a = win(ts, 0.1, 1.5, 0.12, 0.25)
        comp = over(comp, place(LOGO_P, 540, 1270, 0.7 + 0.55 * clamp(k, 0, 1.15), a, rx=(1 - clamp(k)) * 30))
    return comp
"""
