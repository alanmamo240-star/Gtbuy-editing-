"""Episode 2 – 'Das Foto von 2014': timeline, cues, shots."""
import json, math, numpy as np
from engine import *
from sets import *
from sets2 import *
from lines2 import LINES

META = json.load(open("build/ep2/lines.json"))
START = dict(n1=0.5, f1=13.9, n2=20.3, n3=25.2, mia1=32.0, mia2=35.1, m1=43.8, mia3=48.0, m2=52.4, f2=61.0)
END_BLACK, CARD, DUR = 64.3, 65.1, 68.6
SLAM, LOCK, BUZZ1, MSG1 = 10.05, 10.9, 12.4, 13.4
LID = (23.9, 25.0); FLIP = (31.4, 31.95); STEPS = (39.3, 39.8, 40.3); DOOR_OPEN = 40.6; RING, MSG2 = 60.2, 60.6
OLD = ["Geh nicht rein. Ich bin du. Aus der Zukunft.", "Deine Mutter ist nicht die, für die du sie hältst."]
NEW1 = "Du musst das Fotoalbum im Keller finden. Schau dir das Bild von 2014 an."
NEW2 = "Sie lügt. Ich bin deine echte Mutter."

def mouth(key, t):
    a = t - START[key]; e = META[key]["env"]; i = int(a * 30)
    return e[i] if 0 <= i < len(e) else 0.0
def talking(keys, t): return max(mouth(k, t) for k in keys)
def blink(t, seed=0.0): ph = (t + seed * 1.7) % 3.7; return clamp(1 - abs(ph - 0.08) / 0.08)
def cu(who, hx, hy, s): return dict(who=who, x=hx, y=hy + 0.865 * s * CH[who]["h"], s=s)
def nz(t, f=7.0, seed=0): return 0.5 + 0.5 * math.sin(t * f + seed) * math.sin(t * f * 1.73 + 2 * seed)
_BG = {}
def cached(key, fn):
    if key not in _BG: _BG[key] = fn()
    return _BG[key].copy()
def shake(t, t0, amp=10, dur=0.25): return amp * math.sin(t * 95) * clamp(1 - (t - t0) / dur) if t >= t0 else 0.0

# ------------------------------------------------------------------ 1 hook: album under flashlight
PHOTOS = [("mom", 300, 720, 330, -4), ("house", 300, 1260, 330, 3), ("sea", 785, 700, 330, 5), ("kid", 785, 1250, 350, -2)]
def sh_album(t):
    img = np.zeros((H, W, 3), np.uint8); z = kf(t, [(0, 1.0), (4.6, 1.15), (7.9, 1.75)]); cx, cy = kf(t, [(0, (540, 960)), (4.6, (600, 1050)), (7.9, (785, 1250))])
    setview(View(cx, cy, z)); album(img)
    for k, x, y, w, a in PHOTOS:
        p = cur().P([(x, y)])[0]; place(img, photo_tex(k), p[0], p[1], w * cur().z, a)
    fx, fy = kf(t, [(0, (240, 600)), (1.6, (330, 780)), (2.8, (300, 1250)), (4.0, (790, 700)), (5.2, (785, 1250))])
    fx += 14 * math.sin(t * 2.3); fy += 10 * math.sin(t * 1.7); q = cur().P([(fx, fy)])[0]
    img = light(img, (0.1, 0.1, 0.15), [dict(x=q[0], y=q[1], r=380 * cur().z, I=1.6, c=(1.0, 0.97, 0.88), p=1.2)], vig=0.7)
    return img, dict(grain=8, ca=4 if 6.55 < t < 6.8 else 0)

# ------------------------------------------------------------------ 2 run (hallway, mother at the entrance behind her)
def sh_run(t):
    a = (t - 7.9) / 2.1; img = np.zeros((H, W, 3), np.uint8)
    setview(View(540 + 8 * math.sin(t * 31), 920 + 6 * math.sin(t * 27), 1.05))
    hallway(img, "night", "entrance", front_glow=0.7)
    emis = []
    x, y, s = feet(0.0, 4.7); char(img, dict(who="mom", x=x, y=y, s=s, expr="creepy", dark=0.12, tilt=-6), emis)
    z = lerp(3.4, 0.95, ein(a) * 0.4 + a * 0.6); x, y, s = feet(-0.1 + 0.15 * math.sin(t * 6), z)
    char(img, dict(who="mia", x=x, y=y, s=s, expr="scared", walk=t * 2 * math.pi * 1.6, bob=-0.012 * abs(math.sin(t * math.pi * 3.2)), look=(0, 0.2)))
    q = cur().P([(540, 900)])[0]
    img = light(img, (0.22, 0.25, 0.42), [dict(x=q[0], y=q[1] + 40, r=420, I=1.0, c=(1.0, 0.72, 0.42))])
    emissive(img, emis, 1.0)
    return img, dict(grain=9)

# ------------------------------------------------------------------ 3 locked in her room
def sh_lock(t):
    img = np.zeros((H, W, 3), np.uint8); setview(View(540 + shake(t, SLAM, 14), 1000, kf(t, [(10.0, 1.0), (13.2, 1.1)])))
    door_cu(img, under=0.5)
    key = cur().P([(820, 1130)])[0]
    ph = t > BUZZ1
    look = (0.85, 0.3) if t < LOCK + 0.5 else ((0, 0.8) if ph else (-0.3, -0.1))
    char(img, dict(cu("mia", 520, 800, 1900), expr="scared", look=look, turn=0.35 if t < LOCK + 0.5 else 0.0, pose="phone" if ph else "clutch",
                   bob=0.006 * math.sin(t * 9), screen=ph))
    poly(img, rect(812, 1150, 828, 1210), (190, 170, 100), OL, 2); ell(img, 820, 1225, 22, 18, (190, 170, 100))   # key in lock
    L = [dict(x=540, y=300, r=1100, I=0.45, c=(0.55, 0.65, 1.0)), dict(x=540, y=1900, r=900, I=0.35, c=(0.75, 0.85, 1.0), sy=2.5)]
    if ph: L.append(dict(x=600, y=1450, r=900, I=0.9, c=(0.7, 0.82, 1.0)))
    img = light(img, (0.16, 0.18, 0.32), L)
    return img, dict(grain=9)

# ------------------------------------------------------------------ 4 / 15 phone
def bg_phone_room():
    img = np.zeros((H, W, 3), np.uint8); setview(View(540, 1000, 1.2)); door_cu(img, under=0.5); return blur(img, 14)
def bg_phone_cellar():
    img = np.zeros((H, W, 3), np.uint8); setview(View(540, 900, 1.3)); basement(img, door=1.0); return blur(img, 14)
def sh_phone(t):
    late = t > 55
    img = cached("pc" if late else "pr", bg_phone_cellar if late else bg_phone_room)
    setview(View(540 + 8 * math.sin(t * 0.7) + (shake(t, RING, 6, 0.4) + shake(t, RING + 0.6, 6, 0.4) if late else 0), 900 + 10 * math.sin(t * 0.5), 1.0 + 0.015 * (t - (60.2 if late else 13.2))))
    phone_cu(img, t, [])
    img = light(img, (0.16, 0.18, 0.3) if not late else (0.24, 0.2, 0.2), [dict(x=540, y=900, r=900, I=0.9, c=(0.7, 0.8, 1.0))], vig=0.4)
    if late:
        msgs = [(OLD[1], 99), (NEW1, 99)] + ([(NEW2, t - MSG2)] if t > MSG2 else [])
        phone_ui(img, t, msgs, clock="03:41")
    else:
        msgs = [(OLD[0], 99), (OLD[1], 99)] + ([(NEW1, t - MSG1)] if t > MSG1 else [])
        phone_ui(img, t, msgs, clock="03:24")
    return img, dict(grain=7)

# ------------------------------------------------------------------ 5 down the stairs
def flash_spot(L, x, y, r=330, I=1.4): L.append(dict(x=x, y=y, r=r, I=I, c=(1.0, 0.97, 0.9), p=1.1)); return L
def sh_stairs(t):
    a = clamp((t - 20.0) / 3.4); k = lerp(8.2, 0.0, a); k0 = int(k); fr = k - k0
    x0, y0 = stair_pos(min(k0, 8)); x1, y1 = stair_pos(max(0, min(k0 + 1, 8)))
    fx, fy = x0 + (x1 - x0) * fr, y0 + (y1 - y0) * fr - 18 * math.sin(fr * math.pi)
    img = np.zeros((H, W, 3), np.uint8); setview(View(lerp(860, 560, a), lerp(820, 1100, a), 1.15))
    basement(img, door=0.35)
    char(img, dict(who="mia", x=fx, y=fy, s=760, expr="worried", pose="phone", walk=k * math.pi, look=(-0.6, 0.4), turn=-0.3))
    p = cur().P([(fx - 180, fy - 60)])[0]; q = cur().P([(fx + 30, fy - 440)])[0]
    L = flash_spot([dict(x=q[0], y=q[1], r=160, I=0.7, c=(0.75, 0.85, 1.0))], p[0], p[1], 340)
    door_light(L, 0.35); f = cur().P([(fx, fy - 650)])[0]; L.append(dict(x=f[0], y=f[1], r=260, I=0.8, c=(0.8, 0.88, 1.0)))
    img = light(img, (0.13, 0.13, 0.19), L)
    return img, dict(grain=9)

# ------------------------------------------------------------------ 6 chest
def sh_chest(t):
    img = np.zeros((H, W, 3), np.uint8); setview(View(540, 1000, kf(t, [(23.6, 1.0), (27.0, 1.18)])))
    lid = clamp((t - LID[0]) / (LID[1] - LID[0])); chest_cu(img, lid)
    q = cur().P([(kf(t, [(23.6, 400), (25.2, 540)]), kf(t, [(23.6, 1100), (25.2, 840)]))])[0]
    img = light(img, (0.08, 0.08, 0.12), flash_spot([], q[0] + 10 * math.sin(t * 2), q[1], 520))
    return img, dict(grain=9)

# ------------------------------------------------------------------ 7/8 the photo
def photo_bg():
    img = np.zeros((H, W, 3), np.uint8); setview(View(540, 900, 1.8)); chest_cu(img, 1.0); return blur(img, 16)
def thumbs(img, cx, cy, w):
    h = w * 1.2
    for sx in (-1, 1):
        x, y = cx + sx * w * 0.46, cy + h * 0.44
        cv2.ellipse(img, (int(x * 8), int(y * 8)), (int(w * 0.075 * 8), int(w * 0.11 * 8)), sx * 25, 0, 360, (232, 192, 166), -1, cv2.LINE_AA, 3)
        cv2.ellipse(img, (int(x * 8), int(y * 8)), (int(w * 0.075 * 8), int(w * 0.11 * 8)), sx * 25, 0, 360, OL, 3, cv2.LINE_AA, 3)
def sh_photo(t):
    img = cached("pbg", photo_bg); setview(View())
    w, cx, cy, ang = kf(t, [(27.0, (760, 540, 960, -3)), (28.4, (1100, 723, 840, -1)), (29.4, (1100, 723, 840, -1)), (30.4, (1100, 430, 1094, 0)), (31.2, (1120, 430, 1094, 0))])
    place(img, photo_tex("kid"), cx, cy, w, ang)
    fl = 1.35 + 0.15 * nz(t, 11)
    img = light(img, (0.1, 0.1, 0.14), [dict(x=cx - (cx - 540) * 0.6, y=cy - (cy - 900) * 0.6, r=700, I=fl, c=(1.0, 0.97, 0.9), p=1.1)], vig=0.6)
    return img, dict(grain=8)
def sh_flip(t):
    img = cached("pbg", photo_bg); setview(View())
    u = clamp((t - FLIP[0]) / (FLIP[1] - FLIP[0])); f = math.cos(math.pi * ease(u)); w = kf(t, [(31.2, 760), (34.8, 860)])
    place(img, photo_tex("kid" if f > 0 else "back"), 540, 930, w, -2 + 4 * ease(u), flip=f, shade_=0.75 + 0.25 * abs(f))
    if u >= 1: thumbs(img, 540, 930, w)
    img = light(img, (0.1, 0.1, 0.14), [dict(x=540, y=920, r=760, I=1.4 + 0.12 * nz(t, 11), c=(1.0, 0.97, 0.9), p=1.1)], vig=0.6)
    gl = START["mia1"] - 0.1 < t < START["mia1"] + 0.35 and int(t * 20) % 2 == 0
    return img, dict(grain=8, ca=5 if gl else 0)

# ------------------------------------------------------------------ 9 panic
def cellar_bg(cx=540, cy=900, z=1.4, k=12, door=0.0):
    img = np.zeros((H, W, 3), np.uint8); setview(View(cx, cy, z)); basement(img, door=door); return blur(img, k)
def sh_panic(t):
    img = cached("cb", lambda: cellar_bg(400, 900, 1.5)); setview(View(540 + 3 * math.sin(t * 40), 960, kf(t, [(34.8, 1.0), (40.4, 1.28)])))
    heard = t > STEPS[0] + 0.15
    char(img, dict(cu("mia", 540, 800, 2300), expr="scared", pose="photo", mouth=talking(("mia2",), t), look=(0.9, -0.1) if heard else (0, 0.5), turn=0.3 if heard else 0.0,
                   bob=0.005 * math.sin(t * 8), tears=kf(t, [(36.5, 0.0), (38.5, 0.7)]), tearph=t * 0.7, blink=0 if heard else blink(t, 0.2)))
    img = light(img, (0.1, 0.1, 0.16), [dict(x=540, y=1500, r=1000, I=1.1, c=(1.0, 0.95, 0.85)), dict(x=1000, y=300, r=700, I=0.25 * heard, c=(1.0, 0.8, 0.55))])
    return img, dict(grain=9)

# ------------------------------------------------------------------ 10 mother on the stairs
def sh_reveal(t):
    op = clamp((t - DOOR_OPEN) / 0.45); push = ease((t - 42.0) / 1.6)
    img = np.zeros((H, W, 3), np.uint8); setview(View(lerp(700, 870, push), lerp(900, 760, push), lerp(1.0, 1.7, push)))
    basement(img, door=op)
    x, y = stair_pos(6)
    if op > 0.05: char(img, dict(who="mom", x=x, y=y, s=760, expr="cold", dark=lerp(0.1, 0.45, op), look=(-0.6, 0.4), turn=-0.3))
    img = blur(img, lerp(6, 0, ease((t - 41.0) / 0.8)))
    L = door_light([], op)
    setview(View()); tr = kf(t, [(40.9, 0.0), (41.6, 0.85)])
    char(img, dict(cu("mia", lerp(260, 120, push), lerp(980, 1150, push), lerp(2400, 2900, push)), pose="photo", expr="scared", turn=tr, look=(0.9, -0.2)))
    L.append(dict(x=lerp(300, 150, push), y=1600, r=800, I=0.55, c=(1.0, 0.95, 0.85)))
    img = light(img, (0.1, 0.1, 0.16), L)
    return img, dict(grain=9)

# ------------------------------------------------------------------ 11-14 confrontation
def stairs_bg():
    img = np.zeros((H, W, 3), np.uint8); setview(View(900, 600, 1.9, r=-3)); basement(img, door=1.0); return blur(img, 10)
def mom_light(t, k=1.0): return [dict(x=900, y=200, r=900, I=0.95 * k, c=(1.0, 0.8, 0.55)), dict(x=540, y=1900, r=900, I=0.3, c=(1.0, 0.95, 0.85))]
def sh_mom_stairs(t):
    img = cached("sb", stairs_bg); setview(View(540, 960, kf(t, [(43.6, 1.0), (47.8, 1.15)]), r=-3))
    char(img, dict(cu("mom", 560, 780, 2300), expr="cold" if t < 46 else "sad", look=(-0.2, 0.5), mouth=talking(("m1",), t), blink=blink(t, 0.5)))
    img = light(img, (0.27, 0.22, 0.23), mom_light(t))
    return img, dict(grain=8)
def sh_mia_holds(t):
    img = cached("cb2", lambda: cellar_bg(300, 1000, 1.6)); setview(View(540 + 4 * math.sin(t * 37), 960, kf(t, [(47.8, 1.0), (50.0, 1.1)]), r=3))
    up = eout((t - 47.85) / 0.35)
    char(img, dict(cu("mia", 540, 800 + 60 * (1 - up), 2300), expr="scared", pose="photo", mouth=talking(("mia3",), t), look=(0.5, -0.5), turn=0.2, tears=0.8, tearph=t * 0.7))
    img = light(img, (0.12, 0.11, 0.16), [dict(x=800, y=300, r=900, I=0.7, c=(1.0, 0.8, 0.55)), dict(x=540, y=1600, r=900, I=0.7, c=(1.0, 0.95, 0.85))])
    return img, dict(grain=9)
def sh_mom_cry(t):
    img = cached("sb", stairs_bg); setview(View(540, 940, kf(t, [(50.0, 1.1), (52.2, 1.25)]), r=-3))
    tr = kf(t, [(50.2, 0.0), (51.6, 1.0)])
    char(img, dict(cu("mom", 560, 780, 2300), expr="sad", look=(0.0, 0.7), tilt=kf(t, [(50, 0), (52.2, 5)]), tears=tr, tearph=t * 0.6, blink=blink(t, 0.1)))
    img = light(img, (0.27, 0.22, 0.23), mom_light(t))
    return img, dict(grain=8)
def sh_mom_whisper(t):
    img = cached("sb", stairs_bg); sw = 1.0 + 0.12 * math.sin(t * 1.3)
    setview(View(540, 900, kf(t, [(52.2, 1.35), (60.2, 1.75)]), r=-3))
    char(img, dict(cu("mom", 550, 800, 2300), expr="sad", look=(0.0, -0.1) if t > 56 else (0, 0.4), tilt=5, mouth=talking(("m2",), t), tears=1.0, tearph=t * 0.6, blink=blink(t, 0.7)))
    img = light(img, (0.25 * sw, 0.2 * sw, 0.22 * sw), mom_light(t, sw))
    return img, dict(grain=9, ca=3 if t > 58.6 and int(t * 15) % 4 == 0 else 0)

SHOTS = [(0, 7.9, sh_album), (7.9, 10.0, sh_run), (10.0, 13.2, sh_lock), (13.2, 20.0, sh_phone), (20.0, 23.6, sh_stairs), (23.6, 27.0, sh_chest),
         (27.0, 31.2, sh_photo), (31.2, 34.8, sh_flip), (34.8, 40.4, sh_panic), (40.4, 43.6, sh_reveal), (43.6, 47.8, sh_mom_stairs),
         (47.8, 50.0, sh_mia_holds), (50.0, 52.2, sh_mom_cry), (52.2, 60.2, sh_mom_whisper), (60.2, END_BLACK, sh_phone)]
CUTS = [a for a, b, f in SHOTS[1:]]

def capy(a): return 1700 if a in (13.2, 60.2) else (1640 if a in (27.0, 31.2) else 1520)
CAPCOL = dict(narr=(255, 238, 205), future=(170, 225, 255), panic=(220, 230, 255), mom_c=(255, 255, 255), mia_c=(255, 255, 255), mom_cry=(255, 214, 200), stranger=(255, 120, 120))
def chunks(text):
    out, cur_ = [], ""
    for w in text.split():
        if cur_ and (len(cur_) + len(w) > 15 or cur_.count(" ") >= 2 or cur_[-1] in ".?!,…"): out.append(cur_); cur_ = w
        else: cur_ = (cur_ + " " + w).strip()
    if cur_: out.append(cur_)
    return out
def caption(t):
    for k, st in START.items():
        sp, tx, cap = LINES[k]; d = META[k]["dur"]
        if st <= t <= st + d + 0.2:
            ch = chunks(cap or tx); tot = sum(len(x) + 3 for x in ch); u = (t - st) / d; acc = 0.0
            for x in ch:
                w = (len(x) + 3) / tot
                if acc <= u < acc + w or (x is ch[-1] and u >= acc): return x, CAPCOL[sp], clamp((u - acc) * d / 0.1)
                acc += w
    return None

def overlay(img, t):
    if 0.3 < t < 7.6:
        al = min(clamp((t - 0.3) / 0.5), clamp((7.6 - t) / 0.5))
        text(img, "DAS MÄDCHEN AUS ZIMMER 13", 540, 150, 40, (240, 234, 220), al, stroke=3)
        text(img, "FOLGE 2 · DAS FOTO VON 2014", 540, 205, 28, (220, 70, 64), al, stroke=3)
    if END_BLACK - 0.08 < t < END_BLACK: img[:] = 0

def card(img, t):
    if t < CARD: return
    a = clamp((t - CARD) / 0.6); pulse = 1.0 + 0.04 * math.sin((t - CARD) * 2 * math.pi * 1.1) ** 8
    text(img, "Teil 3?", 540, 900, int(140 * pulse), (236, 228, 214), a)
    text(img, "DAS MÄDCHEN AUS ZIMMER 13", 540, 1060, 40, (190, 50, 50), a * 0.9)
    text(img, "Wer ist Mias echte Mutter?", 540, 1150, 30, (170, 170, 180), clamp((t - CARD - 1.0) / 0.6), bold=False)
