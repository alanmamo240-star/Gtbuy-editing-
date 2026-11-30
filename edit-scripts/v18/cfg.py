NAME = 'v18 "Klarna & PayPal bei Litbuy"'
BRAND = "litbuy"
END_CHIP = "1. LINK IN BIO  ·  40% AUF SHIPPING"
START = 0.5
SIL = [(11.35, 11.81), (14.13, 14.57), (15.73, 16.44), (22.02, 22.54)]
END = 24.85
FREEZE = 1.8
NCH = 6
SHOTS = """
SHOTS = [(0.5, 1.1, None), (3.48, 1.0, None), (5.96, 1.28, None), (9.16, 1.05, None), (11.71, 1.3, None), (14.47, 1.0, None),
         (17.54, 1.26, None), (19.86, 1.05, None), (22.44, 1.3, None)]
"""
YFORM = "Y = 690 - (z - 1) * 280"
TITLES = """
TITLE_P, TITLE_S = title_sprite("KLARNA & PAYPAL", "GUTE NEUIGKEITEN", size=120)
T1_P, T1_S = title_sprite("LIMIT", "ABER ES GIBT EIN", size=230)
HEADS = [(TITLE_P, TITLE_S, 0.55, 3.42), (T1_P, T1_S, 12.5, 13.72)]
"""
REP = '"Klaner": "Klarna", "Paypal": "PayPal",'
KEY = """KEY = {"klarna", "paypal", "versandkosten", "überall", "produktbestellung", "versand", "limit", "uhrzeit", "schnell", "neuigkeiten"}"""
SECTIONS = "SECTIONS = []"
CARDS = r'''
PINK = (255, 179, 199)
def pill(d, cx, cy, txt, k, col=GREEN, fcol=(10, 30, 10), size=32):
    f = T.font("interb", size); tw = f.getlength(txt); kk = clamp(k)
    d.rounded_rectangle([cx - tw / 2 - 26, cy - size * 0.85, cx + tw / 2 + 26, cy + size * 0.85], int(size * 0.85), fill=col + (int(255 * kk),))
    d.text((cx, cy), txt, font=f, fill=fcol + (int(255 * kk),), anchor="mm")
def klarna_badge(d, cx, cy, s=1.0):
    if s < 0.08: return
    f = T.font("interb", max(4, int(46 * s))); tw = f.getlength("Klarna."); h = 46 * s * 1.6
    d.rounded_rectangle([cx - tw / 2 - 26 * s, cy - h / 2, cx + tw / 2 + 26 * s, cy + h / 2], int(18 * s), fill=PINK + (255,))
    d.text((cx, cy + 2 * s), "Klarna.", font=f, fill=(10, 10, 12, 255), anchor="mm")
def paypal_badge(d, cx, cy, s=1.0):
    if s < 0.08: return
    f = T.font("interb", max(4, int(46 * s))); w1 = f.getlength("Pay"); w2 = f.getlength("Pal"); tw = w1 + w2; h = 46 * s * 1.6
    d.rounded_rectangle([cx - tw / 2 - 26 * s, cy - h / 2, cx + tw / 2 + 26 * s, cy + h / 2], int(18 * s), fill=(255, 255, 255, 255))
    d.text((cx - tw / 2, cy + 2 * s), "Pay", font=f, fill=(0, 48, 135, 255), anchor="lm")
    d.text((cx - tw / 2 + w1, cy + 2 * s), "Pal", font=f, fill=(0, 156, 222, 255), anchor="lm")
def klarna_card(ts):
    w, h = 820, 300; im, d = card_base(w, h)
    klarna_badge(d, w / 2, 90, 1.3 * clamp(back((ts - 3.6) / 0.4, 1.8), 0, 1.1))
    if ts > 4.58: pill(d, w / 2, 215, "✓  VERSANDKOSTEN BEZAHLEN", back((ts - 4.58) / 0.4, 1.7), size=34)
    return T.shadow(pil2np(im), 24, 0, 18, 0.45)
def paypal_card(ts):
    w, h = 820, 360; im, d = card_base(w, h)
    paypal_badge(d, w / 2, 80, 1.3 * clamp(back((ts - 6.3) / 0.4, 1.8), 0, 1.1))
    if ts > 8.14: d.text((w / 2, 160), "ÜBERALL BEZAHLEN", font=T.font("unb", 34), fill=OR + (int(255 * eo((ts - 8.14) / 0.3)),), anchor="mm")
    if ts > 9.78: pill(d, w / 2 - 190, 270, "✓ PRODUKTE", back((ts - 9.78) / 0.4, 1.7), size=32)
    if ts > 10.92: pill(d, w / 2 + 200, 270, "✓ VERSAND", back((ts - 10.92) / 0.4, 1.7), size=32)
    return T.shadow(pil2np(im), 24, 0, 18, 0.45)
def clock_card(ts):
    w, h = 820, 420; im, d = card_base(w, h)
    cx, cy, R = 190, 210, 130
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(245, 245, 245, 255), outline=(255, 255, 255, 255), width=6)
    on = eo((ts - 17.9) / 0.5)
    if on > 0: d.pieslice([cx - R + 10, cy - R + 10, cx + R - 10, cy + R - 10], -90 + 60, -90 + 60 + 70 * on, fill=GREEN + (220,))
    for k in range(12):
        a = np.pi * 2 * k / 12; d.line([(cx + (R - 22) * np.sin(a), cy - (R - 22) * np.cos(a)), (cx + (R - 8) * np.sin(a), cy - (R - 8) * np.cos(a))], fill=(40, 40, 46, 255), width=5)
    hm = (ts - 14.4) * 2.2; mm = (ts - 14.4) * 26
    d.line([(cx, cy), (cx + 60 * np.sin(hm), cy - 60 * np.cos(hm))], fill=(20, 20, 24, 255), width=10)
    d.line([(cx, cy), (cx + 95 * np.sin(mm), cy - 95 * np.cos(mm))], fill=OR + (255,), width=6)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(20, 20, 24, 255))
    paypal_badge(d, 560, 70, 0.9)
    if ts > 14.88: pill(d, 560, 165, "✗ NICHT IMMER", back((ts - 14.88) / 0.4, 1.7), (230, 60, 50), (255, 255, 255), 30)
    if ts > 17.9: pill(d, 560, 255, "✓ NUR ZU BESTIMMTEN ZEITEN", back((ts - 17.9) / 0.4, 1.7), size=24)
    if ts > 20.32: pill(d, 560, 345, "SCHNELL SEIN!", back((ts - 20.32) / 0.4, 1.8), OR, (30, 15, 0), 32)
    return T.shadow(pil2np(im), 24, 0, 18, 0.45)
CARDS = [(klarna_card, 3.5, 5.98, 390), (paypal_card, 6.1, 11.42, 400), (clock_card, 13.75, 22.08, 420)]
'''
OPENING = """    if 0.6 <= ts <= 3.42:                                              # big Litbuy logo over the title
        k = back((ts - 0.6) / 0.5, 1.8); a = win(ts, 0.6, 3.42, 0.15, 0.25)
        comp = over(comp, place(LOGO_P, 540, 300, 0.7 + 0.6 * clamp(k, 0, 1.15), a, rx=(1 - clamp(k)) * 30))
    if 3.42 <= ts <= 24.8:                                             # small Litbuy logo top-left for the rest
        k = back((ts - 3.42) / 0.45, 1.6); a = win(ts, 3.42, 24.8, 0.2, 0.3)
        comp = over(comp, place(LOGO_P, 175, 95, 0.55 * clamp(k, 0, 1.1) + 0.01, a))
    return comp
"""
SFX = """
place(whoosh(0.5, 0.4, 600, 6000), 0.0, -21, 0.0, out=True); place(impact(1.2, 46), 0.42, -14); place(riser(0.5), 0.75, -27, 0.5); place(impact(0.9, 60), 0.78, -17); place(chime(), 1.5, -27)
place(whoosh(0.3, 0.5, 1100, 7000), 3.5, -27, 0.15); place(pop(620), 3.6, -18); place(tick(2600), 4.58, -23)
place(whoosh(0.45, 0.55, 500, 5000), 6.1, -26, 0.24); place(pop(480), 6.3, -18); place(riser(0.6), 8.14, -28, 0.6)
place(tick(2300), 9.78, -24); place(tick(2700), 10.92, -24)
place(whoosh(0.5, 0.7, 300, 4000), 12.92, -24, 0.35); place(impact(1.0, 52), 12.94, -15)                # LIMIT
place(whoosh(0.35, 0.55, 800, 6000), 13.75, -27, 0.19)
for t_ in np.arange(13.9, 14.85, 0.5): place(tick(1700, 0.05), float(t_), -29)
place(impact(0.7, 70), 14.88, -20); place(chime(), 17.95, -25); place(riser(0.6), 20.32, -26, 0.6); place(pop(760), 20.36, -18)
"""
