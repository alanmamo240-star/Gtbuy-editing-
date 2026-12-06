NAME = 'v27 "Winter-Hauls jetzt bestellen" (Litbuy, Stil G: News-Banner, Lower-Third-Untertitel)'
BRAND = "litbuy"
END_CHIP = "1. LINK IN BIO  ·  1× 40% AUF SHIPPING"
SIL = [(3.61, 4.05), (7.63, 8.21), (13.16, 13.73), (15.18, 16.76), (21.14, 21.59), (22.06, 22.40)]
END = 23.75
FREEZE = 1.8
NCH = 6
ENH = "nlmeans=s=2:p=7:r=13,eq=gamma=1.35:contrast=1.06:saturation=1.08,cas=0.4"
SHOTS = """
SHOTS = [(0.0, 1.12, None), (1.38, 1.0, None), (3.95, 1.28, None), (6.46, 1.04, None), (8.11, 1.3, None), (10.42, 1.05, None),
         (12.32, 1.3, None), (13.63, 1.05, None), (16.66, 1.38, 345), (22.3, 1.2, None)]
"""
YFORM = "Y = 690 - (z - 1) * 280"
TITLES = r"""
YEL, BLK, RED_ = (255, 214, 50), (12, 12, 14), (225, 40, 40)
def title_sprite(big, small=None, size=110, **kw):              # style G: news banner (red tag + yellow bar)
    f = T.font("anton", size); tw = int(f.getlength(big.upper())); h = int(size * 1.35)
    im = Image.new("RGBA", (tw + 80, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 60, tw + 79, 60 + h], fill=YEL + (255,)); d.text((40, 60 + h / 2 + 4), big.upper(), font=f, fill=BLK + (255,), anchor="lm")
    if small:
        g = T.font("interb", 34); sw = int(g.getlength(small.upper())); d.rectangle([0, 0, sw + 40, 60], fill=RED_ + (255,))
        d.text((20, 31), small.upper(), font=g, fill=(255, 255, 255, 255), anchor="lm")
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    return T.shadow(pil2np(im), 16, 0, 12, 0.45), None
TITLE_P, TITLE_S = title_sprite("Winter-Hauls jetzt bestellen", "Achtung", size=96)
T1_P, T1_S = title_sprite("Delays", "Feiertage", size=150)
T2_P, T2_S = title_sprite("Bestellt jetzt", "Deswegen", size=130)
HEADS = [(TITLE_P, TITLE_S, 0.1, 1.36), (T1_P, T1_S, 5.04, 6.4), (T2_P, T2_S, 12.32, 13.2)]
"""
WORDRULES = ""
REP = '"Winterholz": "Winter-Hauls", "LitBuy": "Litbuy", "erhält": "erhaltet",'
KEY = """KEY = {"winter-hauls", "jetzt", "feiertage", "weihnachten", "delays", "verlangsamt", "lange", "link", "bio", "litbuy", "40 %", "shipping"}"""
SECTIONS = "SECTIONS = []"
PH_MAP = """PH_MAP = ([16.74, 17.2, 17.66, 17.86, 18.2, 18.5, 18.8, 20.48, 21.04, 21.75, 21.9, 22.05, 22.3],
          [6.0, 6.5, 6.98, 7.22, 7.62, 7.9, 8.2, 8.76, 9.66, 11.3, 11.6, 12.2, 12.55])"""
CARDS = r'''
def holiday_card(ts):
    w, h = 900, 400; im, d = card_base(w, h)
    d.text((w / 2, 46), "BALD: FEIERTAGE", font=T.font("unb", 34), fill=OR + (255,), anchor="mm")
    for (x, kind, lab, t0) in ((180, "cn", "CHINA", 2.06), (720, "de", "DEUTSCHLAND", 2.4)):
        if ts < t0 - 0.02: continue
        k = back((ts - t0) / 0.4, 1.8); r = int(70 * clamp(k, 0, 1.15))
        if r > 4:
            f, m = flag(d, x, 200, r, kind); im.paste(f, (x - r, 200 - r), m); d.ellipse([x - r, 200 - r, x + r, 200 + r], outline=(255, 255, 255, 230), width=4)
        d.text((x, 315), lab, font=T.font("interx", 30), fill=(255, 255, 255, int(255 * clamp(k))), anchor="mm")
    if ts > 2.96:                                                        # calendar page: Weihnachten
        k = back((ts - 2.96) / 0.45, 1.6); s_ = clamp(k, 0, 1.15); cx, cy = 450, 205
        cw, ch = 190 * s_, 200 * s_
        if cw > 10:
            d.rounded_rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], int(22 * s_), fill=(250, 250, 250, 255))
            d.rounded_rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy - ch / 2 + 56 * s_], int(22 * s_), fill=(220, 40, 40, 255))
            d.rectangle([cx - cw / 2, cy - ch / 2 + 30 * s_, cx + cw / 2, cy - ch / 2 + 56 * s_], fill=(220, 40, 40, 255))
            d.text((cx, cy - ch / 2 + 28 * s_), "DEZ", font=T.font("interx", int(32 * s_) + 1), fill=(255, 255, 255, 255), anchor="mm")
            d.text((cx, cy + 30 * s_), "24", font=T.font("unb", int(84 * s_) + 1), fill=(30, 30, 34, 255), anchor="mm")
        lk = eo((ts - 3.0) / 0.3)
        d.text((cx, 340), "WEIHNACHTEN", font=T.font("interx", 32), fill=(255, 90, 80, int(255 * lk)), anchor="mm")
    return T.shadow(pil2np(im), 24, 0, 18, 0.45)
def delay_card(ts):
    w, h = 900, 360; im, d = card_base(w, h)
    d.text((40, 52), "DEIN PAKET", font=T.font("grotesk", 28), fill=(255, 255, 255, 170), anchor="lm")
    blink = 0.5 + 0.5 * np.sin(ts * 9)
    d.rounded_rectangle([w - 300, 28, w - 40, 78], 25, fill=(230, 50, 45, int(160 + 95 * blink)))
    d.text((w - 170, 53), "VERSPÄTET", font=T.font("interb", 30), fill=(255, 255, 255, 255), anchor="mm")
    xs = [120, 340, 560, 780]; y = 170; labs = ["Bestellt", "Warehouse", "Zoll", "Zuhause"]
    d.line([(xs[0], y), (xs[-1], y)], fill=(255, 255, 255, 60), width=8); d.line([(xs[0], y), (xs[1] + 60, y)], fill=OR + (255,), width=8)
    for j, x in enumerate(xs):
        done = j <= 1; d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(OR if done else (40, 40, 46)) + (255,), outline=(255, 255, 255, 200), width=3)
        d.text((x, y + 55), labs[j], font=T.font("interx", 26), fill=(255, 255, 255, 255 if done else 120), anchor="mm")
    # stalled package with clock
    bx, by = xs[1] + 60, y - 58
    d.rounded_rectangle([bx - 26, by - 22, bx + 26, by + 22], 8, fill=(205, 150, 95, 255), outline=(120, 80, 45, 255), width=3)
    ang = (ts - 4.2) * 4; cx, cy = w - 120, 270
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], outline=(255, 255, 255, 230), width=5)
    d.line([(cx, cy), (cx + 26 * np.sin(ang), cy - 26 * np.cos(ang))], fill=(255, 90, 80, 255), width=5); d.line([(cx, cy), (cx, cy - 18)], fill=(255, 255, 255, 255), width=5)
    k = eo((ts - 7.1) / 0.3)
    d.text((60, 300), "ANKUNFT:", font=T.font("interx", 30), fill=(255, 255, 255, 200), anchor="lm")
    d.text((230, 300), "SPÄTER", font=T.font("interb", 34), fill=(255, 90, 80, int(255 * k)), anchor="lm")
    return T.shadow(pil2np(im), 24, 0, 18, 0.45)

CARDS = [(holiday_card, 1.38, 3.6, 470), (delay_card, 6.46, 12.1, 470)]
# style G captions: lower third, white bar with black text, current word on a yellow box
CAPF = T.font("interb", 60)
def caption(ts, canvas):
    ch = next((c for c in CH if c["t0"] <= ts < c["t1"]), None)
    if ch is None: return
    toks = [clean(w["w"]) for w in ch["words"]]; sp = CAPF.getlength(" "); wd = [CAPF.getlength(x) for x in toks]
    total = sum(wd) + sp * (len(toks) - 1); sc0 = min(1.0, 940 / max(total, 1))
    lay = Image.new("RGBA", (int(total) + 60, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([0, 0, lay.width - 1, 109], fill=(255, 255, 255, 240)); d.rectangle([0, 0, 10, 109], fill=YEL + (255,)); x = 34
    for w, tok, wdt in zip(ch["words"], toks, wd):
        act = w["s"] - 0.03 <= ts <= w["e"] + 0.02
        if act: d.rectangle([x - 8, 14, x + wdt + 8, 96], fill=YEL + (255,))
        d.text((x, 56), tok, font=CAPF, fill=BLK + (255,), anchor="lm"); x += wdt + sp
    if sc0 < 1: lay = lay.resize((int(lay.width * sc0), int(lay.height * sc0)), Image.LANCZOS)
    k = eo((ts - ch["t0"]) / 0.12) if not ch["prev_adj"] else 1.0
    canvas.alpha_composite(lay, (int(W / 2 - lay.width / 2 - (1 - k) * 60), 1560))
'''
OPENING = """    if 0.15 <= ts <= 1.36:
        k = back((ts - 0.15) / 0.4, 1.8); a = win(ts, 0.15, 1.36, 0.12, 0.2)
        comp = over(comp, place(LOGO_P, 540, 200, 0.7 + 0.5 * clamp(k, 0, 1.15), a, rx=(1 - clamp(k)) * 30))
    return comp
"""
POST = """
FUN = T.shadow(T.over(T.solid(T.text_mask("JETZT BESTELLEN!", "anton", 110, 0.02), (255, 214, 50), pad=10), T.outline(T.text_mask("JETZT BESTELLEN!", "anton", 110, 0.02), 6, (12, 12, 14), pad=10)), 16, 0, 12, 0.5)
MASC = ticket("40%", 420)
"""
SFX = """
place(whoosh(0.45, 0.35, 700, 6500), 0.0, -21, 0.0, out=True); place(impact(1.0, 56), 0.15, -15)
place(pop(520), 2.06, -19); place(pop(640), 2.4, -19); place(pop(780), 2.96, -20); place(chime(), 3.05, -25)
place(impact(0.8, 46), 5.22, -16); place(scratch(), 5.25, -22)
for t_ in np.arange(6.6, 12.0, 0.9): place(tick(1800, 0.05), float(t_), -30)
place(impact(0.8, 60), 12.46, -16)
place(whoosh(0.4, 0.5, 600, 5200), 16.74, -24, 0.2); place(tick(2900), 17.66, -24); place(tick(3200), 18.5, -24); place(pop(660), 20.48, -18)
place(impact(0.9, 56), 22.42, -18); place(chime(), 22.5, -26)
"""
