NAME = 'v26 "2 Tipps bei jeder Haul" (Litbuy, Stil F: Italic-Gradient-Titel, Ein-Wort-Untertitel, Bar-Waage)'
BRAND = "litbuy"
END_CHIP = "1. LINK IN BIO  ·  1× 40% AUF SHIPPING"
SIL = [(7.74, 8.49), (9.57, 10.23), (13.74, 14.15), (16.25, 16.68)]
END = 18.6
FREEZE = 1.8
NCH = 6
ENH = "nlmeans=s=2:p=7:r=13,eq=gamma=1.3:contrast=1.06:saturation=1.08,cas=0.4"
SHOTS = """
SHOTS = [(0.0, 1.12, None), (2.04, 1.0, None), (2.44, 1.38, 345), (8.36, 1.05, None), (10.13, 1.3, None), (12.02, 1.06, None),
         (14.05, 1.28, None), (15.66, 1.04, None), (16.58, 1.3, None)]
"""
YFORM = "Y = 690 - (z - 1) * 280"
TITLES = r"""
YEL, BLK = (255, 214, 50), (12, 12, 14)
def title_sprite(big, small=None, size=200, **kw):               # style F: black-italic, yellow->orange gradient, thick outline
    m = T.text_mask(big.upper(), "montbi", size, 0.0)
    if m.shape[1] > 980: m = cv2.resize(m, (980, int(m.shape[0] * 980 / m.shape[1])), interpolation=cv2.INTER_AREA)
    L = T.shadow(T.over(T.gradient(m, (255, 236, 90), (255, 140, 30), pad=14), T.outline(m, 8, BLK, pad=14)), 18, 0, 14, 0.5)
    S = None
    if small:
        f = T.font("interb", 40); tw = int(f.getlength(small.upper())); im = Image.new("RGBA", (tw + 56, 72), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, tw + 55, 71], 36, fill=BLK + (235,)); d.text((28, 36), small.upper(), font=f, fill=YEL + (255,), anchor="lm")
        S = T.shadow(pil2np(im), 10, 0, 6, 0.4)
    return L, S
TITLE_P, TITLE_S = title_sprite("2 Tipps", "bei jeder Haul", size=230)
T1_P, T1_S = title_sprite("Account", "Tipp 1", size=200)
T2_P, T2_S = title_sprite("3–10 kg", "Tipp 2", size=210)
HEADS = [(TITLE_P, TITLE_S, 0.1, 1.98), (T1_P, T1_S, 2.04, 2.5), (T2_P, T2_S, 8.36, 9.5)]
"""
WORDRULES = """    if tok == "Lit" and i + 2 < len(raw) and raw[i + 2]["w"].startswith("Account"):
        words.append(dict(w="Litbuy-" + raw[i + 2]["w"], s=w["s"], e=raw[i + 2]["e"])); i += 3; continue
    if tok == "41": words.append(dict(w="1× 40 %", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
    if tok == "3" and i + 1 < len(raw) and raw[i + 1]["w"].startswith("-10kg"):
        words.append(dict(w="3–10 kg", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
"""
REP = '"3kg": "3 kg", "10kg": "10 kg", "erhält": "erhaltet",'
KEY = """KEY = {"tipps", "haul", "link", "bio", "litbuy-account", "1× 40 %", "shipping", "niemals", "3 kg", "10 kg", "3–10 kg", "niedrigsten", "preise"}"""
SECTIONS = """SECTIONS = [("01", "LITBUY-ACCOUNT", 2.04, 7.7), ("02", "3–10 KG PRO HAUL", 8.36, 18.5)]"""
PH_MAP = """PH_MAP = ([2.5, 3.0, 3.42, 3.6, 3.75, 4.0, 4.3, 5.78, 6.52, 7.0, 7.2, 7.4, 7.7],
          [6.0, 6.5, 6.98, 7.22, 7.62, 7.9, 8.2, 8.76, 9.66, 11.3, 11.6, 12.2, 12.55])"""
CARDS = r'''
RED = (230, 60, 50)
def pill(d, cx, cy, txt, k, col=GREEN, fcol=(10, 30, 10), size=30):
    f = T.font("interb", size); tw = f.getlength(txt); kk = clamp(k)
    d.rounded_rectangle([cx - tw / 2 - 24, cy - size * 0.85, cx + tw / 2 + 24, cy + size * 0.85], int(size * 0.85), fill=col + (int(255 * kk),))
    d.text((cx, cy), txt, font=f, fill=fcol + (int(255 * kk),), anchor="mm")
def bar_card(ts):                                                  # style F: black card, yellow border, horizontal weight bar
    w, h = 880, 360; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, fill=(10, 10, 12, 230), outline=YEL + (255,), width=5)
    d.text((40, 52), "GEWICHT PRO HAUL", font=T.font("montbi", 36), fill=YEL + (255,), anchor="lm")
    x0, x1, y = 60, w - 60, 175; MX = 14; X = lambda kg: x0 + (x1 - x0) * kg / MX
    d.rounded_rectangle([x0, y - 26, x1, y + 26], 26, fill=(45, 45, 50, 255))
    if ts > 11.56: d.rounded_rectangle([x0, y - 26, X(3), y + 26], 26, fill=RED + (255,))
    if ts > 12.6: d.rounded_rectangle([X(10), y - 26, x1, y + 26], 26, fill=RED + (255,))
    if ts > 14.56: d.rectangle([X(3), y - 26, X(10), y + 26], fill=GREEN + (255,))
    for kg in (0, 3, 10, 14): d.text((X(kg), y + 58), f"{kg} kg", font=T.font("interb", 26), fill=(255, 255, 255, 220), anchor="mm")
    keys = [(9.0, 0.5), (11.56, 1.5), (12.4, 1.5), (12.8, 12.5), (14.4, 12.5), (15.2, 6.5)]
    v = float(np.interp(ts, [k[0] for k in keys], [k[1] for k in keys])); mx = X(v)
    d.polygon([(mx, y - 34), (mx - 18, y - 66), (mx + 18, y - 66)], fill=(255, 255, 255, 255))
    if 11.56 < ts < 12.6: pill(d, w / 2, 300, "✗ UNTER 3 KG", back((ts - 11.56) / 0.35, 1.7), RED, (255, 255, 255))
    elif 12.6 <= ts < 14.5: pill(d, w / 2, 300, "✗ ÜBER 10 KG", back((ts - 12.6) / 0.35, 1.7), RED, (255, 255, 255))
    elif 14.5 <= ts < 17.1: pill(d, w / 2, 300, "✓ 3–10 KG", back((ts - 14.5) / 0.35, 1.7))
    elif ts >= 17.1: pill(d, w / 2, 300, "€ NIEDRIGSTE PREISE", back((ts - 17.1) / 0.35, 1.7), YEL, BLK)
    return T.shadow(pil2np(im), 22, 0, 16, 0.45)
CARDS = [(bar_card, 9.5, 18.55, 420)]
# style F captions: one word at a time, big, pops; key words yellow
CAPF = T.font("montb", 104)
def caption(ts, canvas):
    w = next((x for x in words if x["s"] - 0.04 <= ts < max(x["e"], x["s"] + 0.22) + 0.04), None)
    if w is None: return
    tok = clean(w["w"]).upper(); k = back((ts - w["s"] + 0.04) / 0.16, 2.2); sc = 0.75 + 0.25 * clamp(k, 0, 1.15)
    col = YEL if tok.lower() in KEY else WHITE
    f = CAPF; tw = f.getlength(tok); lay = Image.new("RGBA", (int(tw) + 60, 170), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((30, 85), tok, font=f, fill=col + (255,), anchor="lm", stroke_width=9, stroke_fill=BLK + (255,))
    s2 = min(sc, 960 / lay.width); lay = lay.resize((max(1, int(lay.width * s2)), max(1, int(lay.height * s2))), Image.LANCZOS)
    canvas.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(1500 - lay.height / 2)))
'''
OPENING = """    if 0.15 <= ts <= 1.98:                                            # big Litbuy logo up front
        k = back((ts - 0.15) / 0.45, 1.8); a = win(ts, 0.15, 1.98, 0.12, 0.25)
        comp = over(comp, place(LOGO_P, 540, 300, 0.7 + 0.55 * clamp(k, 0, 1.15), a, rx=(1 - clamp(k)) * 30))
    for tf in (2.04, 8.36):                                           # quick zoom punch on each tip
        if tf <= ts < tf + 0.2: comp = zoom_blur(comp, 540, 900, 0.06 * (1 - (ts - tf) / 0.2))
    return comp
"""
POST = """
FUN = T.shadow(T.over(T.gradient(T.text_mask("SPART EUCH DAS GELD", "montbi", 86, 0.0), (255, 236, 90), (255, 140, 30), pad=10), T.outline(T.text_mask("SPART EUCH DAS GELD", "montbi", 86, 0.0), 6, (12, 12, 14), pad=10)), 16, 0, 12, 0.5)
MASC = ticket("40%", 420)
"""
SFX = """
place(whoosh(0.45, 0.35, 700, 6500), 0.0, -21, 0.0, out=True); place(impact(1.0, 56), 0.3, -15); place(pop(620), 0.25, -18)
place(impact(0.7, 48), 2.04, -17); place(impact(0.7, 60), 8.36, -17)
place(whoosh(0.4, 0.5, 600, 5200), 2.5, -24, 0.2); place(tick(2900), 3.42, -24); place(tick(3200), 4.0, -24); place(pop(660), 5.78, -18)
place(whoosh(0.35, 0.55, 800, 6000), 9.5, -27, 0.19)
place(impact(0.6, 72), 11.56, -21); place(impact(0.6, 72), 12.6, -21); place(chime(), 14.56, -25); place(coin(), 17.1, -21)
"""
