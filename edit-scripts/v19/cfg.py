NAME = 'v19 "3 Tipps für eure nächste Haul" (Litbuy, Stil B: flat/marker, helle Karten)'
BRAND = "litbuy"
END_CHIP = "1. LINK IN BIO  ·  1× 40% AUF SHIPPING"
SIL = [(7.61, 8.07), (11.23, 11.64), (14.51, 14.94), (21.48, 21.94), (25.54, 25.97), (28.93, 30.30), (33.66, 34.54), (38.03, 38.44),
       (41.92, 42.34), (46.88, 47.86), (49.44, 49.88), (52.19, 52.62), (56.15, 56.72), (57.91, 58.45)]
END = 59.75
FREEZE = 2.0
NCH = 12
ENH = "hqdn3d=1.4:1.1:3:3,cas=0.5,eq=contrast=1.08:brightness=0.03:saturation=1.1:gamma=1.12"
SHOTS = """
SHOTS = [(0.0, 1.1, None), (2.14, 1.0, None), (2.8, 1.38, 345), (7.97, 1.0, None), (11.54, 1.28, None), (14.84, 1.0, None),
         (18.16, 1.25, None), (21.84, 1.05, None), (25.87, 1.3, None), (30.2, 1.0, None), (32.06, 1.25, None), (34.44, 1.0, None),
         (36.38, 1.22, None), (38.34, 1.0, None), (42.24, 1.28, None), (47.76, 1.05, None), (49.78, 1.3, None), (52.52, 1.0, None),
         (53.4, 1.38, 345)]
"""
YFORM = "Y = 690 - (z - 1) * 280"
TITLES = r"""
YEL, BLK = (255, 214, 50), (12, 12, 14)
def title_sprite(big, small=None, size=170, **kw):            # style B: flat Anton + yellow offset shadow, small line on a marker box
    m = T.text_mask(big.upper(), "anton", size, 0.01)
    if m.shape[1] > 1000: m = cv2.resize(m, (1000, int(m.shape[0] * 1000 / m.shape[1])), interpolation=cv2.INTER_AREA)
    face = T.over(T.solid(m, WHITE, pad=14), T.outline(m, 6, BLK, pad=14))
    h_, w_ = face.shape[:2]; L = np.zeros((h_ + 16, w_ + 16, 4), np.float32)
    sh = T.solid(T.pad_mask(m, 14), YEL); L[16:16 + h_, 16:16 + w_] = sh                      # hard yellow offset shadow
    sub = L[:h_, :w_]; a = face[..., 3:4]; sub[..., :3] = sub[..., :3] * (1 - a) + face[..., :3] * a; sub[..., 3] = np.maximum(sub[..., 3], face[..., 3])
    L = T.shadow(L, 18, 0, 14, 0.45)
    S = None
    if small:
        f = T.font("anton", 64); tw = int(f.getlength(small.upper()) + 2 * 0.06 * 64 * len(small)); im = Image.new("RGBA", (tw + 60, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 6, tw + 59, 94], 14, fill=YEL + (255,)); x = 30
        for c in small.upper(): d.text((x, 50), c, font=f, fill=BLK + (255,), anchor="lm"); x += f.getlength(c) + 0.06 * 64
        S = T.shadow(pil2np(im.rotate(-3, expand=True, resample=Image.BICUBIC)), 12, 0, 8, 0.4)
    return L, S
TITLE_P, TITLE_S = title_sprite("3 Tipps", "für eure nächste Haul", size=250)
T1_P, T1_S = title_sprite("Neuer Account", "Tipp 1", size=170)
T2_P, T2_S = title_sprite("Vakuum Seals", "Tipp 2", size=180)
T3_P, T3_S = title_sprite("Kartons raus", "Tipp 3", size=180)
T4_P, T4_S = title_sprite("Link in Bio", "Vergesst nicht", size=200)
HEADS = [(TITLE_P, TITLE_S, 0.1, 1.95), (T1_P, T1_S, 2.14, 2.82), (T2_P, T2_S, 14.94, 18.1), (T3_P, T3_S, 34.44, 36.36), (T4_P, T4_S, 52.52, 53.45)]
"""
WORDRULES = """    if tok == "Lit" and i + 1 < len(raw) and raw[i + 1]["w"].startswith("Bay"):
        words.append(dict(w="Litbuy" + raw[i + 1]["w"][3:], s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
    if tok == "1x40": words.append(dict(w="1× 40 %", s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
    if tok == "Vakuum" and i + 1 < len(raw) and raw[i + 1]["w"].startswith("Seals"):
        words.append(dict(w="Vakuum-Seals" + raw[i + 1]["w"][5:], s=w["s"], e=raw[i + 1]["e"])); i += 2; continue
"""
REP = '"Büro": "Bio", "erhält": "erhaltet", "meziehungsweise": "beziehungsweise", "preisen": "fressen", "kombiniert": "vakuumiert",'
KEY = """KEY = {"litbuy", "account", "account,", "40 %", "1× 40 %", "coupon", "shipping", "mehrfach", "vakuum-seals", "luft", "platz",
       "leichter", "billiger", "sparen", "schuhkartons", "schwerer", "steigen", "zahlen", "bio", "link", "jetzt", "tipps"}"""
SECTIONS = "SECTIONS = []"
PH_MAP = """PH_MAP = ([2.8, 3.3, 3.9, 4.1, 4.3, 4.56, 4.85, 6.0, 6.6, 7.0, 7.1, 7.25, 7.6],
          [6.0, 6.5, 6.98, 7.22, 7.62, 7.9, 8.2, 8.76, 9.66, 11.3, 11.6, 12.2, 12.55])"""
CARDS = r'''
CREAM, DARK = (250, 247, 238), (20, 20, 24)
def lcard(w, h):                                                     # style B: light cards with a yellow top bar
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, fill=CREAM + (250,))
    d.rounded_rectangle([0, 0, w - 1, 18], 9, fill=YEL + (255,)); d.rectangle([0, 9, w - 1, 18], fill=YEL + (255,))
    return im, d
def lpill(d, cx, cy, txt, k, col=DARK, fcol=WHITE, size=32):
    f = T.font("anton", size + 6); tw = f.getlength(txt); kk = clamp(k)
    d.rounded_rectangle([cx - tw / 2 - 24, cy - size * 0.9, cx + tw / 2 + 24, cy + size * 0.9], 12, fill=col + (int(255 * kk),))
    d.text((cx, cy + 1), txt, font=f, fill=fcol + (int(255 * kk),), anchor="mm")
def ltitle(d, w, txt): d.text((w / 2, 62), txt, font=T.font("anton", 44), fill=DARK + (255,), anchor="mm")
def repeat_card(ts):
    w, h = 860, 420; im, d = lcard(w, h); ltitle(d, w, "WIEDERHOLEN = MEHR COUPONS")
    for j, t0 in enumerate((8.2, 9.62, 12.24)):
        if ts < t0: continue
        k = back((ts - t0) / 0.4, 1.7); y = 140 + j * 92
        d.rounded_rectangle([50, y - 34, 330, y + 34], 12, fill=DARK + (int(255 * clamp(k)),))
        d.text((190, y), f"ACCOUNT {j + 1}", font=T.font("anton", 40), fill=(255, 255, 255, int(255 * clamp(k))), anchor="mm")
        d.text((380, y), "→", font=T.font("interb", 44), fill=DARK + (int(255 * clamp(k)),), anchor="mm")
        lpill(d, 590, y, "40% SHIPPING", clamp(k), YEL, DARK, 34)
    return T.shadow(pil2np(im), 22, 0, 16, 0.4)
def vac_card(ts):
    w, h = 860, 420; im, d = lcard(w, h); ltitle(d, w, "VAKUUM SEAL")
    k = eio((ts - 23.84) / 0.9); cx, cy = 280, 245; bw, bh = 330 - 50 * k, 240 - 150 * k
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(40 - 20 * k), fill=(150, 175, 215, 255), outline=DARK + (255,), width=5)
    if ts > 19.56:
        for j in range(8):
            q = ((ts - 19.56) * 0.9 + j / 8) % 1.0; ang = -0.8 + 1.6 * j / 7
            x = cx + bw / 2 + 20 + 230 * q * np.cos(ang * 0.5); y = cy + 110 * np.sin(ang) * q; r = 9 + 7 * (1 - q)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(80, 120, 190, int(230 * (1 - q) * (1 - 0.7 * k))), width=4)
    if ts > 26.46: lpill(d, 660, 200, "MEHR PLATZ", back((ts - 26.46) / 0.4, 1.7), YEL, DARK, 36)
    if ts > 28.58: lpill(d, 660, 310, "LEICHTER", back((ts - 28.58) / 0.4, 1.7), DARK, WHITE, 36)
    return T.shadow(pil2np(im), 22, 0, 16, 0.4)
def cost_card(ts):
    w, h = 820, 380; im, d = lcard(w, h); ltitle(d, w, "VERSANDPREIS")
    for j, (lab, val, col) in enumerate((("OHNE VAKUUM", 0.95, (220, 60, 50)), ("MIT VAKUUM", 0.45, (60, 170, 70)))):
        y = 150 + j * 110; k = eio((ts - 30.4 - j * 0.9) / 0.7)
        d.text((50, y - 30), lab, font=T.font("anton", 34), fill=DARK + (255,), anchor="lm")
        d.rounded_rectangle([50, y, w - 50, y + 46], 10, fill=(225, 222, 212, 255))
        x1 = 50 + (w - 100) * val * k
        if x1 > 64: d.rounded_rectangle([50, y, x1, y + 46], 10, fill=col + (255,))
    if ts > 32.96: lpill(d, w / 2, 345, "MAXIMAL SPAREN", back((ts - 32.96) / 0.35, 1.7), YEL, DARK, 30)
    return T.shadow(pil2np(im), 22, 0, 16, 0.4)
def shoe_card(ts):
    w, h = 860, 430; im, d = lcard(w, h); ltitle(d, w, "MIT SCHUHKARTON")
    box_icon(d, 220, 250, 1.3, col=(235, 150, 70), edge=(120, 60, 20))
    if ts > 36.6:
        k = eo((ts - 36.6) / 0.25); L = 95; d.line([(220 - L, 250 - L * 0.8), (220 - L + 2 * L * k, 250 - L * 0.8 + 1.6 * L * k)], fill=(220, 40, 40, 255), width=14)
        k2 = eo((ts - 36.78) / 0.25)
        if k2 > 0: d.line([(220 + L, 250 - L * 0.8), (220 + L - 2 * L * k2, 250 - L * 0.8 + 1.6 * L * k2)], fill=(220, 40, 40, 255), width=14)
    for j, (lab, t0, col, fc) in enumerate((("FRISST PLATZ", 39.14, DARK, WHITE), ("VIEL SCHWERER", 41.42, DARK, WHITE), ("PREISE STEIGEN", 43.08, (220, 60, 50), WHITE), ("MEHR ZAHLEN", 44.94, YEL, DARK))):
        if ts > t0: lpill(d, 630, 135 + j * 78, lab, back((ts - t0) / 0.35, 1.7), col, fc, 28)
    return T.shadow(pil2np(im), 22, 0, 16, 0.4)
def recap_card(ts):
    w, h = 820, 330; im, d = lcard(w, h); ltitle(d, w, "ALSO IMMER:")
    if ts > 50.44: lpill(d, w / 2, 160, "SCHUHKARTONS RAUS", back((ts - 50.44) / 0.35, 1.7), YEL, DARK, 38)
    if ts > 51.66: lpill(d, w / 2, 260, "VAKUUM SEALS", back((ts - 51.66) / 0.35, 1.7), DARK, WHITE, 38)
    return T.shadow(pil2np(im), 22, 0, 16, 0.4)
CARDS = [(repeat_card, 8.0, 14.5, 400), (vac_card, 18.16, 29.0, 405), (cost_card, 30.2, 33.7, 400), (shoe_card, 36.38, 49.5, 410),
         (recap_card, 49.9, 52.2, 400)]
# style B captions: chunky Anton capitals, the spoken word sits on a yellow box
CAPF = T.font("anton", 92)
def caption(ts, canvas):
    ch = next((c for c in CH if c["t0"] <= ts < c["t1"]), None)
    if ch is None: return
    toks = [clean(w["w"]).upper() for w in ch["words"]]; sp = 26; wd = [CAPF.getlength(x) for x in toks]
    total = sum(wd) + sp * (len(toks) - 1); sc0 = min(1.0, 960 / max(total, 1))
    a = (1.0 if ch["prev_adj"] else eo((ts - ch["t0"]) / 0.12)) * (1.0 if ch["adj"] else eio((ch["t1"] - ts) / 0.12))
    lay = Image.new("RGBA", (int(total) + 100, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = 50
    for w, tok, wdt in zip(ch["words"], toks, wd):
        active = w["s"] - 0.03 <= ts <= w["e"] + 0.02; spoken = ts > w["e"]
        pop = 1 - abs(2 * eo((ts - w["s"] + 0.03) / 0.14) - 1) if active else 0
        if active: d.rounded_rectangle([x - 14, 34 - 6 * pop, x + wdt + 14, 156 + 6 * pop], 14, fill=YEL + (int(255 * a),))
        col = BLK if active else ((255, 214, 50) if spoken and tok.lower() in KEY else WHITE)
        d.text((x, 95), tok, font=CAPF, fill=col + (int(255 * a * (1.0 if active or spoken else 0.6)),), anchor="lm",
               stroke_width=0 if active else 6, stroke_fill=BLK + (int(235 * a),))
        x += wdt + sp
    if sc0 < 1: lay = lay.resize((int(lay.width * sc0), int(lay.height * sc0)), Image.LANCZOS)
    canvas.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(1470 - lay.height / 2)))
'''
OPENING = """    for tf in (2.14, 14.94, 34.44, 52.52):                         # style B: quick white flash on every new tip
        if tf <= ts < tf + 0.16: q = 1 - (ts - tf) / 0.16; comp = comp + (1 - comp) * 0.55 * q
    if 57.72 <= ts <= 59.75:
        k = back((ts - 57.72) / 0.45, 1.8); a = win(ts, 57.72, 59.75, 0.12, 0.2)
        comp = over(comp, place(LOGO_P, 300, 470, 0.45 + 0.4 * clamp(k, 0, 1.2), a, rx=(1 - clamp(k)) * 30))
    return comp
"""
# end card variation: different headline, the big 40 % ticket instead of the flame icon
POST = """
_phone_once = phone_layer
PH_MAPS = [PH_MAP, ([53.4, 53.7, 54.0, 54.2, 54.5, 54.75, 55.0, 55.1, 56.0, 57.6, 57.75, 59.2, 59.6],
                    [6.0, 6.5, 6.98, 7.22, 7.62, 7.9, 8.2, 8.76, 9.66, 11.3, 11.6, 12.2, 12.55])]
def phone_layer(comp, ts):                      # phone walkthrough twice: tip 1 and again at the end
    global PH_MAP
    for m_ in PH_MAPS:
        if m_[0][0] <= ts <= m_[0][-1]: PH_MAP = m_; return _phone_once(comp, ts)
    return comp
FUN = T.shadow(T.over(T.solid(T.text_mask("MELDET EUCH JETZT AN!", "anton", 96, 0.02), WHITE, pad=10), T.outline(T.text_mask("MELDET EUCH JETZT AN!", "anton", 96, 0.02), 5, (12, 12, 14), pad=10)), 18, 0, 12, 0.6)
MASC = ticket("40%", 420)
"""
SFX = """
place(whoosh(0.45, 0.35, 700, 6500), 0.0, -21, 0.0, out=True); place(impact(0.9, 62), 0.3, -15)
for t_, f0 in ((2.14, 52), (14.94, 46), (34.44, 58), (52.52, 42)): place(impact(0.8, f0), t_, -16); place(tick(3400, 0.05), t_, -25)   # flash + tip
place(whoosh(0.4, 0.5, 600, 5200), 2.8, -24, 0.2); place(tick(2900), 3.9, -24); place(tick(3200), 4.56, -24); place(pop(600), 6.0, -18)
for k_, t_ in enumerate((8.2, 9.62, 12.24)): place(pop(500 + 120 * k_), t_, -20)
place(whoosh(0.3, 0.5, 1200, 7500), 18.16, -27, 0.15); place(hiss(), 23.84, -19); place(tick(2500), 26.46, -24); place(chime(), 28.62, -27)
place(riser(0.7), 30.4, -28, 0.0); place(coin(), 32.96, -21)
place(scratch(), 36.62, -21); place(scratch(), 36.8, -24)
for k_, t_ in enumerate((39.14, 41.42, 43.08, 44.94)): place(tick(1900 + 250 * k_, 0.06), t_, -23)
place(chime(), 50.5, -26); place(pop(720), 51.66, -20)
place(whoosh(0.4, 0.5, 600, 5200), 53.4, -24, 0.2); place(tick(2900), 54.0, -24); place(tick(3200), 54.75, -24); place(pop(660), 55.1, -17)
place(impact(0.9, 56), 57.72, -17); place(chime(), 57.8, -26)
"""
