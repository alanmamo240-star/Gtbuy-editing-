"""Bild für 'Winterhaus' Folge 1: gezeichnete Silhouetten-Animation im Kino-Look (1080x1920, 30 fps).

usage: python3 render.py <work_dir> <frame_start> <frame_end> <out.mp4>
Liest <work_dir>/timeline.json (von audio.py) für die Untertitel.
"""
import json, math, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
TOTAL = 45.0
SCENES = [("ext", 0.0, 6.0), ("kitchen", 6.0, 16.5), ("close", 16.5, 25.0), ("door", 25.0, 32.5),
          ("face", 32.5, 42.0), ("end", 42.0, 45.0)]
FONT_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def kf(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys[:-1], keys[1:]):
        if t0 <= t < t1:
            u = ease((t - t0) / (t1 - t0))
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def C(r, g, b):
    """RGB 0-255 -> float RGB array"""
    return np.array([r, g, b], np.float32) / 255.0


def vgrad(h, w, top, bot, y0=0, y1=None):
    y1 = h if y1 is None else y1
    t = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    return np.broadcast_to(top * (1 - t) + bot * t, (h, w, 3)).astype(np.float32).copy()


def mask_poly(pts_list, shape=(H, W)):
    m = np.zeros(shape, np.uint8)
    for pts in pts_list:
        p = np.round(np.asarray(pts, np.float64) * 4).astype(np.int32)
        cv2.fillPoly(m, [p], 255, cv2.LINE_AA, shift=2)
    return m


def paint(img, m, color, alpha=1.0):
    a = (m.astype(np.float32) / 255.0 * alpha)[..., None]
    img *= 1 - a
    img += a * np.asarray(color, np.float32)


def glow_add(img, m, color, sigma, strength):
    g = cv2.GaussianBlur(m.astype(np.float32) / 255.0, (0, 0), sigma)
    img += g[..., None] * np.asarray(color, np.float32) * strength


def radial(cx, cy, r, shape=(H, W)):
    yy, xx = np.ogrid[: shape[0], : shape[1]]
    d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / float(r * r)
    return np.exp(-d2).astype(np.float32)


def shift(m, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(m, M, (m.shape[1], m.shape[0]))


def rim(img, m, dx, dy, color, strength=1.0, blur=1.6):
    r = np.clip(m.astype(np.int16) - shift(m, -dx, -dy).astype(np.int16), 0, 255).astype(np.float32) / 255.0
    r = cv2.GaussianBlur(r, (0, 0), blur)
    img += r[..., None] * np.asarray(color, np.float32) * strength


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ellipse_pts(cx, cy, rx, ry, a0=0, a1=360, n=60):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)


def pine(cx, base, h, w):
    pts = []
    tiers = 5
    for k in range(tiers):
        y_top = base - h + k * h / tiers * 0.85
        y_bot = y_top + h / tiers * 1.5
        ww = w * (0.35 + 0.65 * (k + 1) / tiers)
        pts.append([(cx, y_top), (cx + ww / 2, y_bot), (cx - ww / 2, y_bot)])
    pts.append(rect(cx - w * 0.05, base - h * 0.1, cx + w * 0.05, base))
    return pts


# ---------------------------------------------------------------- snow
class Snow:
    def __init__(self, n, seed, size=(2, 5), speed=(60, 160), area=(0, 0, W, H)):
        r = np.random.default_rng(seed)
        self.area = area
        self.x = r.uniform(area[0], area[2], n)
        self.y = r.uniform(area[1], area[3], n)
        self.s = r.uniform(*size, n)
        self.v = r.uniform(*speed, n)
        self.ph = r.uniform(0, 6.28, n)
        self.b = r.uniform(0.5, 1.0, n)

    def draw(self, img, t, color=(0.85, 0.9, 1.0), strength=1.0, clipmask=None):
        x0, y0, x1, y1 = self.area
        layer = np.zeros(img.shape[:2], np.float32)
        ys = y0 + (self.y - y0 + self.v * t) % (y1 - y0)
        xs = x0 + (self.x - x0 + 18 * np.sin(t * 0.9 + self.ph) + 12 * t) % (x1 - x0)
        for x, y, s, b in zip(xs, ys, self.s, self.b):
            cv2.circle(layer, (int(x * 4), int(y * 4)), int(s * 4), float(b), -1, cv2.LINE_AA, shift=2)
        layer = cv2.GaussianBlur(layer, (0, 0), 1.2)
        if clipmask is not None:
            layer *= clipmask
        img += layer[..., None] * np.asarray(color, np.float32) * strength


# ---------------------------------------------------------------- characters (profile, facing=+1 -> looks right)
HEAD = [(0.0, -0.55), (0.25, -0.5), (0.36, -0.32), (0.40, -0.14), (0.38, -0.06), (0.47, 0.08), (0.40, 0.13),
        (0.41, 0.19), (0.385, 0.22), (0.40, 0.26), (0.35, 0.30), (0.33, 0.38), (0.22, 0.45), (0.13, 0.50),
        (0.13, 0.72), (-0.17, 0.72), (-0.20, 0.42), (-0.37, 0.18), (-0.42, -0.14), (-0.30, -0.44)]
HAIR = {
    "elena": [(0.33, -0.36), (0.30, -0.56), (0.10, -0.70), (-0.22, -0.72), (-0.50, -0.52), (-0.64, -0.10),
              (-0.66, 0.50), (-0.62, 1.10), (-0.52, 1.55), (-0.30, 1.62), (-0.20, 1.25), (-0.16, 0.75),
              (-0.10, 0.30), (0.02, -0.12), (0.18, -0.30)],
    "marco": [(0.34, -0.34), (0.28, -0.56), (0.05, -0.68), (-0.28, -0.64), (-0.45, -0.38), (-0.44, -0.05),
              (-0.36, 0.10), (-0.25, -0.18), (0.0, -0.40), (0.22, -0.40)],
    "julian": [(0.36, -0.30), (0.42, -0.42), (0.30, -0.62), (0.10, -0.74), (-0.10, -0.70), (-0.30, -0.70),
               (-0.42, -0.52), (-0.47, -0.25), (-0.40, 0.02), (-0.30, -0.15), (-0.10, -0.38), (0.10, -0.36),
               (0.25, -0.30)],
}
BODY = {
    "elena": [(0.13, 0.66), (0.32, 0.80), (0.48, 0.92), (0.56, 1.35), (0.52, 2.2), (0.48, 4.6), (-0.46, 4.6),
              (-0.50, 2.2), (-0.52, 1.2), (-0.44, 0.88), (-0.17, 0.66)],
    "marco": [(0.14, 0.66), (0.40, 0.80), (0.60, 0.95), (0.66, 1.5), (0.62, 2.4), (0.58, 4.6), (-0.56, 4.6),
              (-0.62, 2.4), (-0.64, 1.2), (-0.52, 0.86), (-0.18, 0.66)],
    "julian": [(0.15, 0.62), (0.40, 0.76), (0.66, 0.92), (0.74, 1.5), (0.70, 2.4), (0.66, 4.6), (-0.62, 4.6),
               (-0.68, 2.4), (-0.70, 1.2), (-0.56, 0.84), (-0.20, 0.62)],
}
COLLAR = [(0.17, 0.60), (0.24, 0.72), (0.15, 0.88), (-0.05, 0.92), (-0.22, 0.78), (-0.18, 0.62)]


def char_masks(kind, x, y, s, facing, tilt=0.0, head_dx=0.0):
    """returns dict of uint8 masks: body, head, hair, (collar)"""
    piv = np.array([0.0, 0.62])
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def tf(pts, rot):
        p = np.asarray(pts, np.float64).copy()
        if rot:
            q = p - piv
            p = np.stack([q[:, 0] * ca - q[:, 1] * sa, q[:, 0] * sa + q[:, 1] * ca], 1) + piv
            p[:, 0] += head_dx
        return np.stack([x + facing * p[:, 0] * s, y + p[:, 1] * s], 1)

    out = {"body": mask_poly([tf(BODY[kind], False)]), "head": mask_poly([tf(HEAD, True)]),
           "hair": mask_poly([tf(HAIR[kind], True)])}
    if kind in ("marco", "julian"):
        out["collar"] = mask_poly([tf(COLLAR, True)])
    return out


def draw_char(img, kind, x, y, s, facing, cols, tilt=0.0, head_dx=0.0, rims=(), extra=None):
    m = char_masks(kind, x, y, s, facing, tilt, head_dx)
    paint(img, m["body"], cols["body"])
    if "collar" in m:
        paint(img, m["collar"], cols.get("collar", cols["body"]))
    paint(img, m["head"], cols["skin"])
    paint(img, m["hair"], cols["hair"])
    if extra is not None:
        extra(img)
    allm = np.maximum(np.maximum(m["body"], m["head"]), m["hair"])
    for dx, dy, col, st in rims:
        rim(img, allm, dx, dy, col, st, blur=max(1.2, s / 160))
    return allm


ELENA = {"body": C(70, 16, 26), "skin": C(62, 38, 32), "hair": C(24, 14, 12)}
MARCO = {"body": C(14, 13, 16), "collar": C(10, 10, 12), "skin": C(52, 34, 28), "hair": C(12, 9, 8)}
JULIAN = {"body": C(120, 86, 54), "collar": C(40, 34, 30), "skin": C(110, 78, 60), "hair": C(150, 120, 72)}
WARM = C(255, 176, 96)
COOL = C(120, 160, 255)


# ---------------------------------------------------------------- backgrounds (static, cached)
def bg_ext():
    img = vgrad(H, W, C(6, 10, 30), C(40, 58, 104), 0, 1220)
    r = np.random.default_rng(3)
    for _ in range(70):
        x, y = r.uniform(0, W), r.uniform(0, 650)
        cv2.circle(img, (int(x), int(y)), 1, (0.7, 0.75, 0.9), -1, cv2.LINE_AA)
    # ferne Bäume
    for k in range(22):
        cx = -40 + k * 55 + r.uniform(-20, 20)
        h = r.uniform(300, 520)
        paint(img, mask_poly(pine(cx, 1240, h, h * 0.42)), C(14, 22, 46))
    # Schnee-Boden
    ground = vgrad(H, W, C(120, 138, 180), C(200, 210, 232), 1220, H)
    gm = mask_poly([[(0, 1250), (300, 1215), (700, 1230), (W, 1205), (W, H), (0, H)]])
    a = (gm.astype(np.float32) / 255)[..., None]
    img = img * (1 - a) + ground * a
    # Haus
    paint(img, mask_poly([rect(140, 760, 940, 1290)]), C(20, 24, 42))
    roof = [(90, 790), (540, 430), (990, 790)]
    paint(img, mask_poly([roof]), C(12, 14, 28))
    paint(img, mask_poly([rect(720, 470, 790, 640)]), C(16, 18, 32))  # Kamin
    snowroof = np.zeros((H, W), np.uint8)
    cv2.polylines(snowroof, [np.int32([(84, 796), (540, 424), (996, 796)])], False, 255, 16, cv2.LINE_AA)
    cv2.line(snowroof, (712, 466), (798, 466), 255, 12, cv2.LINE_AA)
    paint(img, snowroof, C(190, 200, 230))
    # Fenster
    win = np.zeros((H, W), np.uint8)
    wins = []
    for cx in (290, 540, 790):
        for (y0, y1) in ((830, 990), (1070, 1250)):
            if cx == 540 and y0 == 1070:
                continue
            wins.append((cx - 72, y0, cx + 72, y1))
    for (x0, y0, x1, y1) in wins:
        win = np.maximum(win, mask_poly([rect(x0, y0, x1, y1)]))
    wl = vgrad(H, W, C(255, 206, 130), C(230, 130, 60), 820, 1250)
    a = (win.astype(np.float32) / 255)[..., None]
    img = img * (1 - a) + wl * a
    for (x0, y0, x1, y1) in wins:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        cv2.line(img, (cx, y0), (cx, y1), (0.16, 0.1, 0.07), 6)
        cv2.line(img, (x0, cy), (x1, cy), (0.16, 0.1, 0.07), 6)
        cv2.rectangle(img, (x0, y0), (x1, y1), (0.10, 0.08, 0.10), 8)
    glow_add(img, win, WARM, 40, 0.9)
    # Tür + Lampe
    paint(img, mask_poly([rect(490, 1080, 590, 1290)]), C(40, 20, 12))
    lamp = radial(620, 1110, 26)
    img += lamp[..., None] * WARM * 1.4
    img += radial(620, 1150, 160)[..., None] * WARM * 0.25
    # warmes Licht auf dem Schnee
    for (x0, y0, x1, y1) in wins:
        if y1 > 1200:
            img += radial((x0 + x1) / 2, 1330, 110)[..., None] * WARM * 0.22
    # Vordergrund-Bäume
    paint(img, mask_poly(pine(-30, 1700, 1100, 420)), C(6, 9, 18))
    paint(img, mask_poly(pine(1120, 1650, 900, 380)), C(6, 9, 18))
    return img


def kitchen_window(img, x0, y0, x1, y1, seed):
    inner = vgrad(H, W, C(16, 26, 60), C(44, 64, 110), y0, y1)
    m = mask_poly([rect(x0, y0, x1, y1)])
    a = (m.astype(np.float32) / 255)[..., None]
    img[:] = img * (1 - a) + inner * a
    r = np.random.default_rng(seed)
    trees = np.zeros((H, W), np.uint8)
    for k in range(7):
        cx = r.uniform(x0 - 40, x1 + 40)
        h = r.uniform(0.5, 0.95) * (y1 - y0)
        trees = np.maximum(trees, mask_poly(pine(cx, y1 + 20, h, h * 0.45)))
    trees = np.minimum(trees, m)
    paint(img, trees, C(12, 20, 44))
    snowg = np.minimum(mask_poly([[(x0, y1 - 60), (x1, y1 - 90), (x1, y1), (x0, y1)]]), m)
    paint(img, snowg, C(110, 126, 170))
    return m


def window_frame(img, x0, y0, x1, y1, col, thick=16):
    cx = (x0 + x1) // 2
    cv2.rectangle(img, (x0, y0), (x1, y1), col.tolist(), thick)
    cv2.line(img, (cx, y0), (cx, y1), col.tolist(), thick // 2)
    for k in (1, 2):
        yy = y0 + (y1 - y0) * k // 3
        cv2.line(img, (x0, yy), (x1, yy), col.tolist(), thick // 2)


def bg_kitchen():
    img = vgrad(H, W, C(44, 30, 22), C(70, 48, 32))
    w1 = kitchen_window(img, 70, 260, 430, 1180, 11)
    w2 = kitchen_window(img, 650, 260, 1010, 1180, 12)
    for (x0, x1) in ((70, 430), (650, 1010)):
        window_frame(img, x0, 260, x1, 1180, C(150, 128, 100))
    img += radial(540, 120, 260)[..., None] * WARM * 0.55
    img += radial(540, 700, 700)[..., None] * WARM * 0.12
    paint(img, mask_poly([[(510, 0), (570, 0), (560, 110), (520, 110)]]), C(30, 22, 16))
    paint(img, mask_poly([ellipse_pts(540, 120, 70, 30, 180, 360)]), C(60, 40, 24))
    img += radial(540, 140, 50)[..., None] * WARM * 1.2
    return img, np.maximum(w1, w2)


def counter(img):
    paint(img, mask_poly([rect(0, 1400, W, H)]), C(30, 20, 14))
    top = vgrad(H, W, C(196, 184, 168), C(150, 140, 128), 1390, 1440)
    m = mask_poly([rect(0, 1390, W, 1440)])
    a = (m.astype(np.float32) / 255)[..., None]
    img[:] = img * (1 - a) + top * a
    for x in (300, 700):
        cv2.rectangle(img, (x - 160, 1500), (x + 160, 1880), (0.14, 0.09, 0.06), 6)
    img += radial(540, 1415, 500)[..., None] * WARM * 0.06


def pot(img, cx, cy, s=1.0, spoon=None):
    rx, ry = 220 * s, 60 * s
    body = [(cx - rx, cy)] + [(cx + rx * math.cos(a), cy + 190 * s + ry * math.sin(a)) for a in np.linspace(0, math.pi, 30)][::-1][::-1]
    body = [(cx - rx, cy), (cx + rx, cy)] + [(cx + rx * math.cos(a), cy + 190 * s + ry * math.sin(a)) for a in np.linspace(0, math.pi, 30)]
    paint(img, mask_poly([body]), C(120, 56, 26))
    hl = mask_poly([[(cx - rx * 0.75, cy + 20 * s), (cx - rx * 0.55, cy + 20 * s), (cx - rx * 0.6, cy + 200 * s), (cx - rx * 0.8, cy + 190 * s)]])
    glow_add(img, hl, C(255, 170, 110), 10, 0.35)
    paint(img, mask_poly([ellipse_pts(cx, cy, rx, ry)]), C(200, 110, 56))
    paint(img, mask_poly([ellipse_pts(cx, cy + 6 * s, rx * 0.92, ry * 0.8)]), C(150, 52, 22))
    r = np.random.default_rng(5)
    pm = np.zeros((H, W), np.uint8)
    for _ in range(70):
        a, d = r.uniform(0, 6.28), math.sqrt(r.uniform(0, 1))
        px, py = cx + math.cos(a) * d * rx * 0.85, cy + 6 * s + math.sin(a) * d * ry * 0.7
        cv2.ellipse(pm, (int(px), int(py)), (int(14 * s), int(5 * s)), r.uniform(0, 180), 0, 360, 255, -1, cv2.LINE_AA)
    paint(img, pm, C(235, 150, 70), 0.8)
    if spoon is not None:
        (hx, hy), (bx, by) = spoon
        sm = np.zeros((H, W), np.uint8)
        cv2.line(sm, (int(hx), int(hy)), (int(bx), int(by)), 255, int(12 * s), cv2.LINE_AA)
        paint(img, sm, C(150, 108, 66))
    # vorderer Rand über allem
    rimm = np.zeros((H, W), np.uint8)
    cv2.ellipse(rimm, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 180, 255, int(10 * s), cv2.LINE_AA)
    paint(img, rimm, C(220, 130, 70))
    cv2.ellipse(img, (int(cx - rx - 20 * s), int(cy + 40 * s)), (int(30 * s), int(18 * s)), 0, 90, 270, (0.3, 0.14, 0.07), int(10 * s), cv2.LINE_AA)


_steam = None


def steam(img, cx, cy, t, n=9, spread=180, height=520, strength=0.10):
    global _steam
    if _steam is None:
        g = cv2.getGaussianKernel(161, 40)
        _steam = (g @ g.T).astype(np.float32)
        _steam /= _steam.max()
    for k in range(n):
        ph = (t * 0.22 + k / n) % 1.0
        x = cx + math.sin(k * 2.3 + t * 0.8) * spread * 0.5 + (ph * 60 * math.sin(k))
        y = cy - ph * height
        a = math.sin(ph * math.pi) * strength
        sc = 0.6 + ph * 1.4
        sp = cv2.resize(_steam, None, fx=sc, fy=sc)
        h2, w2 = sp.shape
        x0, y0 = int(x - w2 / 2), int(y - h2 / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w2), min(H, y0 + h2)
        if xa >= xb or ya >= yb:
            continue
        img[ya:yb, xa:xb] += sp[ya - y0:yb - y0, xa - x0:xb - x0, None] * a * np.array([1.0, 0.95, 0.9], np.float32)


def bg_close():
    img = vgrad(H, W, C(40, 28, 20), C(64, 42, 28))
    w = kitchen_window(img, 520, -40, 1140, 1500, 21)
    window_frame(img, 520, -40, 1140, 1500, C(150, 128, 100), 22)
    img += radial(80, 300, 520)[..., None] * WARM * 0.45
    return img, w


def bg_door():
    img = vgrad(H, W, C(22, 16, 13), C(34, 24, 18))
    # Boden
    fl = vgrad(H, W, C(40, 26, 16), C(70, 44, 26), 1500, H)
    m = mask_poly([rect(0, 1500, W, H)])
    a = (m.astype(np.float32) / 255)[..., None]
    img = img * (1 - a) + fl * a
    for k in range(-8, 9):
        cv2.line(img, (540 + k * 30, 1500), (540 + k * 170, H), (0.12, 0.08, 0.05), 3, cv2.LINE_AA)
    # Türrahmen
    paint(img, mask_poly([rect(270, 380, 810, 1510)]), C(60, 44, 30))
    paint(img, mask_poly([rect(300, 410, 780, 1505)]), C(0, 0, 0))
    img += radial(860, 600, 70)[..., None] * WARM * 0.9  # Wandlampe
    img += radial(860, 700, 420)[..., None] * WARM * 0.22
    return img


def outside_view(img, t, snow):
    x0, y0, x1, y1 = 300, 410, 780, 1505
    sky = vgrad(H, W, C(10, 16, 40), C(46, 62, 104), y0, y1)
    m = mask_poly([rect(x0, y0, x1, y1)])
    a = (m.astype(np.float32) / 255)[..., None]
    img[:] = img * (1 - a) + sky * a
    r = np.random.default_rng(31)
    tr = np.zeros((H, W), np.uint8)
    for k in range(6):
        cx = r.uniform(x0, x1)
        h = r.uniform(300, 600)
        tr = np.maximum(tr, mask_poly(pine(cx, 1260, h, h * 0.45)))
    paint(img, np.minimum(tr, m), C(14, 22, 46))
    paint(img, np.minimum(mask_poly([rect(x0, 1260, x1, y1)]), m), C(130, 140, 176))
    img += (radial(540, 1250, 260) * (m / 255.0))[..., None] * WARM * 0.25
    snow.draw(img, t, strength=0.9, clipmask=m.astype(np.float32) / 255)
    return m


def door_panel(img, open_amt):
    x0, y0, x1, y1 = 300, 410, 780, 1505
    w = (x1 - x0) * (1 - open_amt) + 40 * open_amt
    grow = 40 * open_amt
    pts = [(x0, y0), (x0 + w, y0 - grow), (x0 + w, y1 + grow), (x0, y1)]
    paint(img, mask_poly([pts]), C(74, 42, 22))
    if w > 120:
        for (fy0, fy1) in ((0.08, 0.45), (0.55, 0.92)):
            p = [(x0 + w * 0.15, y0 + (y1 - y0) * fy0), (x0 + w * 0.85, y0 + (y1 - y0) * fy0 - grow * 0.6),
                 (x0 + w * 0.85, y0 + (y1 - y0) * fy1 + grow * 0.6), (x0 + w * 0.15, y0 + (y1 - y0) * fy1)]
            cv2.polylines(img, [np.int32(p)], True, (0.18, 0.1, 0.05), 6, cv2.LINE_AA)
        cv2.circle(img, (int(x0 + w * 0.88), 980), 12, (0.8, 0.6, 0.3), -1, cv2.LINE_AA)


def bg_face():
    img = vgrad(H, W, C(30, 21, 16), C(46, 32, 22))
    paint(img, mask_poly([rect(0, 1500, W, H)]), C(26, 17, 11))
    # Bilderrahmen
    cv2.rectangle(img, (150, 340), (380, 640), (0.2, 0.14, 0.09), 10)
    cv2.rectangle(img, (700, 360), (930, 600), (0.2, 0.14, 0.09), 10)
    paint(img, mask_poly([[(510, 480), (570, 480), (590, 560), (490, 560)]]), C(200, 150, 90))
    img += radial(540, 540, 60)[..., None] * WARM * 1.0
    img += radial(540, 620, 460)[..., None] * WARM * 0.28
    return img


# ---------------------------------------------------------------- text
def text_img(text, font, size, fill=(255, 255, 255), stroke=0, spacing=0, shadow=True):
    f = ImageFont.truetype(font, size)
    if spacing:
        text = (" " * 0).join(text)
    tmp = Image.new("RGBA", (W, size * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    if spacing:
        widths = [d.textlength(ch, font=f) for ch in text]
        tw = sum(widths) + spacing * (len(text) - 1)
        x = (W - tw) / 2
        for ch, w in zip(text, widths):
            if shadow:
                d.text((x, size * 0.5 + 5), ch, font=f, fill=(0, 0, 0, 150))
            d.text((x, size * 0.5), ch, font=f, fill=fill + (255,))
            x += w + spacing
    else:
        tw = d.textlength(text, font=f)
        x = (W - tw) / 2
        if shadow:
            d.text((x, size * 0.5 + 4), text, font=f, fill=(0, 0, 0, 160))
        d.text((x, size * 0.5), text, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    a = np.asarray(tmp).astype(np.float32) / 255.0
    return a


def blit_text(img, a, y, alpha):
    if alpha <= 0:
        return
    h = a.shape[0]
    y0 = int(y - h / 2)
    ya, yb = max(0, y0), min(H, y0 + h)
    sub = a[ya - y0:yb - y0]
    al = sub[..., 3:4] * alpha
    img[ya:yb] = img[ya:yb] * (1 - al) + sub[..., :3] * al


def wrap(text, font, size, maxw=900):
    f = ImageFont.truetype(font, size)
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        nxt = (cur + " " + w_).strip()
        if f.getlength(nxt) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = nxt
    lines.append(cur)
    return lines


# ---------------------------------------------------------------- scenes
class Renderer:
    def __init__(self, work):
        self.subs = json.load(open(f"{work}/timeline.json", encoding="utf-8"))["subs"]
        for s in self.subs:
            s["text"] = s["text"].replace("weiss", "weiß").replace("Elena?", "Elena…?")
            s["imgs"] = [text_img(l, FONT_SANS_B, 52, stroke=4) for l in wrap(s["text"], FONT_SANS_B, 52)]
        self.bg = {}
        self.snow_ext = Snow(260, 1, (2, 6), (70, 170))
        self.snow_fg = Snow(40, 2, (6, 11), (180, 260))
        self.snow_win = Snow(160, 3, (1.5, 3.5), (50, 120))
        self.snow_close = Snow(120, 4, (2.5, 6), (60, 140))
        self.snow_door = Snow(200, 5, (2, 5), (90, 200))
        self.title = text_img("WINTERHAUS", FONT_SERIF_B, 92, spacing=10)
        self.subtitle = text_img("Folge 1 · Der Gast", FONT_SERIF_I, 62, fill=(232, 210, 166))
        self.end1 = text_img("Fortsetzung folgt…", FONT_SERIF_I, 78)
        self.end2 = text_img("Teil 2", FONT_SERIF_B, 110, fill=(232, 210, 166))
        yy, xx = np.ogrid[:H, :W]
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)
        self.vig = np.clip(1.15 - 0.55 * d ** 2, 0.35, 1.0).astype(np.float32)[..., None]
        r = np.random.default_rng(9)
        self.grain = [cv2.resize(r.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(6)]

    def get_bg(self, name, fn):
        if name not in self.bg:
            self.bg[name] = fn()
        return self.bg[name]

    # --- Szene 1: Haus von außen
    def s_ext(self, t):
        img = self.get_bg("ext", bg_ext).copy()
        smoke_y = 430 - (t * 40) % 200
        img += radial(760 + 15 * math.sin(t), smoke_y, 50)[..., None] * C(90, 100, 130) * 0.25
        self.snow_ext.draw(img, t, strength=0.9)
        self.snow_fg.draw(img, t, strength=0.6)
        a = clamp((t - 1.0) / 1.0) * clamp((5.6 - t) / 0.6)
        blit_text(img, self.title, 1480, a)
        blit_text(img, self.subtitle, 1610, clamp((t - 1.5) / 1.0) * clamp((5.6 - t) / 0.6))
        return img, kf(t, [(0, 1.0), (6, 1.10)]), (0, kf(t, [(0, 30.0), (6, -40.0)]))

    # --- Szene 2: Küche
    def s_kitchen(self, t):
        base, wm = self.get_bg("kitchen", bg_kitchen)
        img = base.copy()
        self.snow_win.draw(img, t, strength=0.7, clipmask=wm.astype(np.float32) / 255)
        # Marco kommt von rechts, bleibt hinter ihr stehen, geht wieder
        mx = kf(t, [(0.0, 1300.0), (1.6, 1300.0), (3.2, 900.0), (6.6, 900.0), (8.4, 1350.0)])
        if mx < 1250:
            step = math.sin(t * 7) * 6 if (1.6 < t < 3.2 or 6.6 < t < 8.4) else 0
            lean = kf(t, [(3.0, 0.0), (3.4, 10.0), (4.2, 10.0), (4.6, 0.0)])
            draw_char(img, "marco", mx, 500 + step, 215, -1, MARCO, tilt=lean,
                      rims=[(-4, 0, WARM, 0.5), (5, 0, COOL, 0.35)])
        # Elena rührt
        stir = t * 2 * math.pi / 1.25
        tilt = kf(t, [(0.0, 0.0), (0.8, 9.0), (2.4, 9.0), (3.2, 0.0), (5.4, 0.0), (5.8, -4.0), (6.6, 0.0)])
        ex, ey, es = 680, 560, 235
        hand = (430 + 28 * math.cos(stir), 1300 + 10 * math.sin(stir))

        def arm(im):
            sh = (ex - 0.30 * es, ey + 1.0 * es)
            el = (ex - 0.25 * es + 10 * math.cos(stir), ey + 2.15 * es)
            am = np.zeros((H, W), np.uint8)
            cv2.line(am, (int(sh[0]), int(sh[1])), (int(el[0]), int(el[1])), 255, 62, cv2.LINE_AA)
            cv2.line(am, (int(el[0]), int(el[1])), (int(hand[0]), int(hand[1])), 255, 50, cv2.LINE_AA)
            paint(im, am, C(84, 20, 30))
            rim(im, am, -4, -2, WARM, 0.6)
        draw_char(img, "elena", ex, ey, es, -1, ELENA, tilt=tilt,
                  rims=[(-5, 0, WARM, 0.9), (5, 0, COOL, 0.45)])
        counter(img)
        arm(img)
        hm = np.zeros((H, W), np.uint8)
        cv2.circle(hm, (int(hand[0]), int(hand[1])), 26, 255, -1, cv2.LINE_AA)
        paint(img, hm, C(90, 58, 46))
        pot(img, 330, 1440, 1.0, spoon=((hand[0], hand[1]), (330 + 60 * math.cos(stir), 1450 + 20 * math.sin(stir))))
        steam(img, 330, 1380, t)
        z = kf(t, [(0, 1.0), (10.5, 1.12)])
        return img, z, (0, kf(t, [(0, 0.0), (10.5, -60.0)]))

    # --- Szene 3: Nahaufnahme, Türklingel, sie erstarrt
    def s_close(self, t):
        base, wm = self.get_bg("close", bg_close)
        img = base.copy()
        self.snow_close.draw(img, t, strength=0.8, clipmask=wm.astype(np.float32) / 255)
        freeze = 3.2  # Marco sagt "Julian"
        moving = t < freeze
        bob = math.sin(t * 2 * math.pi / 1.25) * 8 if moving else math.sin(freeze * 2 * math.pi / 1.25) * 8
        tilt = kf(t, [(0.0, 6.0), (0.6, 6.0), (1.0, -3.0), (freeze, -3.0), (freeze + 0.5, 4.0)])
        head_dx = kf(t, [(0.0, 0.0), (0.6, 0.0), (1.0, 0.05), (freeze, 0.05), (freeze + 0.4, 0.09)])
        draw_char(img, "elena", 560 + bob * 0.5, 640 + bob, 470, -1, ELENA, tilt=tilt, head_dx=head_dx,
                  rims=[(-7, 0, WARM, 1.0), (8, -2, COOL, 0.6)])
        # Auge: geschlossen bis Klingel, dann offen; nach dem Namen groß
        s = 470
        eye_open = kf(t, [(0.0, 0.0), (0.55, 0.0), (0.75, 1.0), (freeze, 1.0), (freeze + 0.3, 1.5)])
        ang = math.radians(tilt)
        px, py = 0.20, -0.10
        q = (px * math.cos(ang) - (py - 0.62) * math.sin(ang) + head_dx, px * math.sin(ang) + (py - 0.62) * math.cos(ang) + 0.62)
        ex_, ey_ = 560 + bob * 0.5 - q[0] * s, 640 + bob + q[1] * s
        em = np.zeros((H, W), np.uint8)
        if eye_open < 0.15:
            cv2.ellipse(em, (int(ex_), int(ey_)), (22, 6), 0, 0, 180, 255, 4, cv2.LINE_AA)
            paint(img, em, C(20, 12, 10))
        else:
            cv2.ellipse(em, (int(ex_), int(ey_)), (20, int(4 + 7 * eye_open)), 0, 0, 360, 255, -1, cv2.LINE_AA)
            paint(img, em, C(170, 150, 140))
            pm = np.zeros((H, W), np.uint8)
            cv2.circle(pm, (int(ex_ - 8), int(ey_)), int(4 + 3 * eye_open), 255, -1, cv2.LINE_AA)
            paint(img, pm, C(20, 12, 10))
        # Kochlöffel-Bewegung unten
        stir = t * 2 * math.pi / 1.25 if moving else freeze * 2 * math.pi / 1.25
        hx, hy = 210 + 30 * math.cos(stir), 1760 + 10 * math.sin(stir)
        am = np.zeros((H, W), np.uint8)
        cv2.line(am, (420, 1300), (int(hx), int(hy)), 255, 110, cv2.LINE_AA)
        paint(img, am, C(80, 18, 28))
        sm = np.zeros((H, W), np.uint8)
        cv2.line(sm, (int(hx), int(hy)), (int(hx - 70), int(hy + 220)), 255, 22, cv2.LINE_AA)
        paint(img, sm, C(150, 108, 66))
        steam(img, 150, 1900, t, n=6, spread=260, height=700, strength=0.08)
        z = kf(t, [(0, 1.0), (freeze, 1.06), (freeze + 2.0, 1.22), (8.5, 1.26)])
        return img, z, (kf(t, [(0, 0.0), (8.5, -40.0)]), kf(t, [(0, 0.0), (freeze, 20.0), (8.5, 140.0)]))

    # --- Szene 4: Die Tür
    def s_door(self, t):
        img = self.get_bg("door", bg_door).copy()
        outside_view(img, t, self.snow_door)
        open_amt = kf(t, [(0.0, 0.0), (0.6, 0.0), (1.8, 1.0)])
        jx = kf(t, [(0.0, 560.0), (2.6, 560.0), (5.0, 650.0)])
        js = kf(t, [(0.0, 190.0), (2.6, 190.0), (5.0, 250.0)])
        jy = kf(t, [(0.0, 820.0), (2.6, 820.0), (5.0, 760.0)])
        if open_amt > 0.3:
            def snowcoat(im):
                r = np.random.default_rng(12)
                for _ in range(30):
                    x = jx + r.uniform(-0.6, 0.7) * js
                    y = jy + r.uniform(0.8, 1.0) * js
                    cv2.circle(im, (int(x), int(y)), int(r.uniform(2, 5)), (0.95, 0.95, 1.0), -1, cv2.LINE_AA)
            draw_char(img, "julian", jx, jy, js, -1, JULIAN, rims=[(-5, 0, WARM, 0.8), (5, -2, COOL, 0.7)], extra=snowcoat)
            # Lichtkegel aus dem Haus auf ihn
            img += radial(jx - 40, jy + 200, 340)[..., None] * WARM * 0.10 * clamp((open_amt - 0.3) / 0.7)
        door_panel(img, open_amt)
        # Marco Vordergrund links (über die Schulter)
        mx = kf(t, [(0.0, 130.0), (2.0, 130.0), (2.6, 230.0), (4.0, 230.0), (5.0, 90.0)])
        draw_char(img, "marco", mx, 900, 360, 1, MARCO, rims=[(6, 0, WARM, 0.7)])
        sh_x = 3 * math.sin(t * 1.7) + 2 * math.sin(t * 3.1)
        sh_y = 3 * math.cos(t * 1.3)
        z = kf(t, [(0, 1.04), (7.5, 1.12)])
        return img, z, (sh_x, sh_y)

    # --- Szene 5: Der Blick
    def s_face(self, t):
        img = self.get_bg("face", bg_face).copy()
        flick = 1 + 0.03 * math.sin(t * 13) * math.sin(t * 3.7)
        img += radial(540, 540, 60)[..., None] * WARM * 0.15 * flick
        breath = math.sin(t * 1.4) * 4
        ex = kf(t, [(0.0, 250.0), (1.4, 350.0)])
        e_tilt = kf(t, [(0.0, 0.0), (1.4, 0.0), (1.8, -3.0), (5.9, -3.0), (6.3, 4.0)])
        draw_char(img, "elena", ex, 760 + breath, 300, 1, ELENA, tilt=e_tilt,
                  rims=[(6, 0, WARM, 1.1), (-4, 0, COOL, 0.25)])
        j_tilt = kf(t, [(0.0, -2.0), (2.5, -2.0), (2.9, 5.0)])
        draw_char(img, "julian", 750, 730 - breath * 0.7, 315, -1, JULIAN, tilt=j_tilt,
                  rims=[(-6, 0, WARM, 1.1), (4, 0, COOL, 0.25)])
        z = kf(t, [(0, 1.0), (9.5, 1.14)])
        return img, z, (0, kf(t, [(0, 0.0), (9.5, 60.0)]))

    def s_end(self, t):
        img = np.zeros((H, W, 3), np.float32) + C(11, 8, 6)
        blit_text(img, self.end1, 900, clamp((t - 0.3) / 0.6))
        blit_text(img, self.end2, 1020, clamp((t - 0.8) / 0.6))
        return img, 1.0, (0, 0)

    def frame(self, i):
        t = i / FPS
        for name, t0, t1 in SCENES:
            if t0 <= t < t1:
                break
        lt = t - t0
        img, zoom, (px, py) = getattr(self, "s_" + name)(lt)
        # Kamera
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, zoom)
        M[0, 2] += px * zoom
        M[1, 2] += py * zoom
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # Look
        if name != "end":
            img = img * self.vig
            img = (img - 0.5) * 1.05 + 0.5
        img += self.grain[i % len(self.grain)][..., None] * 0.022
        # Blenden
        fade = 1.0
        if name == "ext":
            fade = clamp(lt / 0.8)
        fade *= clamp(lt / 0.3) if name not in ("ext",) else 1.0
        fade *= clamp((t1 - t) / 0.3) if name not in ("face", "end") else 1.0
        if name == "face":
            fade *= clamp((t1 - 0.5 - t) / 0.08) if t > t1 - 1 else 1.0
        img *= fade
        # Untertitel
        for s in self.subs:
            if s["t0"] - 0.05 <= t < s["t1"]:
                a = clamp((t - s["t0"] + 0.05) / 0.15) * clamp((s["t1"] - t) / 0.15)
                n = len(s["imgs"])
                for k, ti in enumerate(s["imgs"]):
                    blit_text(img, ti, 1560 + (k - (n - 1) / 2) * 70, a)
        return np.clip(img * 255, 0, 255).astype(np.uint8)


def main():
    work, f0, f1, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    r = Renderer(work)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        p.stdin.write(r.frame(i).tobytes())
        if (i - f0) % 60 == 0:
            print(f"frame {i}", flush=True)
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        r = Renderer(sys.argv[1])
        for ts in sys.argv[3].split(","):
            fr = r.frame(int(float(ts) * FPS))
            cv2.imwrite(f"{sys.argv[1]}/still_{ts}.png", cv2.resize(fr[..., ::-1], (W // 2, H // 2)))
    else:
        main()
