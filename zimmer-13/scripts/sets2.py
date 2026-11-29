"""Episode 2 sets: basement with stairs, old chest, photos (front/back), photo album, key in door."""
import os
from engine import *
from sets import *
from PIL import Image, ImageDraw, ImageFont

HAND = os.path.join(os.path.dirname(__file__), "fonts", "Caveat-600.woff")

# ------------------------------------------------------------------ basement (front view, flat stage)
FLOOR_Y = 1420
def stairs_pts():
    """step outlines from floor (x 560) up to landing (x 1100, y 520)"""
    n = 9; out = []
    for k in range(n):
        x0 = 560 + k * 60; y0 = FLOOR_Y - k * 100; out.append((x0, y0))
    return out
def stair_pos(k):
    """feet position on step k (0 = floor)"""
    return 560 + k * 60 + 30, FLOOR_Y - k * 100
def basement(img, door=0.0, bulb=0.0):
    poly(img, rect(-400, -400, 1500, FLOOR_Y), (92, 84, 82))
    # bricks
    for r, y in enumerate(range(-400, FLOOR_Y, 70)):
        pline(img, [(-400, y), (1500, y)], (70, 62, 62), 2)
        for x in range(-400 + (r % 2) * 80, 1500, 160): pline(img, [(x, y), (x, y + 70)], (70, 62, 62), 2)
    # damp stain
    poly(img, smooth([(80, 200), (260, 160), (300, 420), (170, 620), (60, 460)]), (80, 78, 74), None, 0)
    poly(img, rect(-400, FLOOR_Y, 1500, 2400), (74, 72, 76))
    for k in range(6): pline(img, [(-400 + k * 380, FLOOR_Y), (-1200 + k * 600, 2400)], (64, 62, 66), 2)
    # shelves left
    for y in (520, 820, 1120):
        poly(img, rect(-80, y, 330, y + 26), (110, 82, 60))
    pline(img, [(-60, 380), (-60, FLOOR_Y)], (90, 66, 50), 14); pline(img, [(310, 380), (310, FLOOR_Y)], (90, 66, 50), 14)
    for (x, y, w, h, c) in ((0, 520, 70, 90, (120, 150, 120)), (90, 520, 60, 70, (170, 120, 80)), (180, 520, 110, 120, (150, 120, 90)), (10, 820, 130, 100, (160, 130, 96)),
                            (160, 820, 50, 80, (110, 140, 160)), (220, 820, 60, 90, (130, 150, 110)), (20, 1120, 250, 160, (150, 118, 84))):
        poly(img, rect(x, y - h, x + w, y), c)
    # stairs (side view) + railing + upstairs door
    poly(img, rect(980, -400, 1500, 560), (60, 54, 54))
    q = shade((236, 210, 160), 0.4 + 0.6 * door)
    poly(img, rect(1010, 120, 1260, 520), mix((40, 34, 32), (255, 226, 170), door))
    poly(img, rect(1000, 110, 1270, 130), (90, 70, 56))
    st = stairs_pts(); pts = [(560, FLOOR_Y)]
    for k, (x, y) in enumerate(st): pts += [(x, y - 100), (x + 60, y - 100)]
    pts += [(1500, st[-1][1] - 100), (1500, FLOOR_Y)]
    poly(img, pts, (104, 78, 58))
    for k, (x, y) in enumerate(st): pline(img, [(x, y - 100), (x + 60, y - 100)], (150, 116, 84), 6)
    pline(img, [(520, FLOOR_Y - 520), (1060, FLOOR_Y - 1420)], (80, 60, 46), 12)
    for k in range(0, 9, 2):
        x, y = stair_pos(k); pline(img, [(x - 30, y - 100), (x - 30 - 10, y - 560)], (80, 60, 46), 6)
    # hanging bulb
    pline(img, [(420, -400), (420, 120)], (30, 28, 30), 4)
    ell(img, 420, 150, 34, 40, mix((120, 116, 100), (255, 240, 200), bulb))
    # chest on floor
    poly(img, rect(250, FLOOR_Y - 140, 520, FLOOR_Y + 20), (110, 74, 50)); poly(img, rect(240, FLOOR_Y - 170, 530, FLOOR_Y - 120), (96, 62, 42))
    for x in (290, 480): poly(img, rect(x, FLOOR_Y - 170, x + 20, FLOOR_Y + 20), (150, 140, 120), OL, 2)

def door_light(img_light_list, k=1.0, z=1.0):
    p = cur().P([(1135, 330)])[0]; q = cur().P([(860, 1000)])[0]
    img_light_list += [dict(x=p[0], y=p[1], r=420 * cur().z, I=1.1 * k, c=(1.0, 0.82, 0.55)), dict(x=q[0], y=q[1], r=700 * cur().z, I=0.6 * k, c=(1.0, 0.8, 0.55), sy=0.7)]
    return img_light_list

# ------------------------------------------------------------------ chest close-up
def chest_cu(img, lid):
    poly(img, rect(-300, -300, 1400, 2300), (62, 60, 64))
    for k in range(9): pline(img, [(-300, 900 + k * 160), (1400, 860 + k * 170)], (54, 52, 56), 2)
    # inside visible when open
    open_ = eout(lid)
    poly(img, rect(120, 900, 960, 1500), (110, 74, 50))                                   # front
    poly(img, rect(140, 760, 940, 900), (40, 26, 20))                                     # inner cavity (top view)
    if open_ > 0.05:
        # photos & album in the cavity
        for k, (x, y, a, c) in enumerate(((260, 820, -8, (236, 232, 222)), (420, 800, 6, (230, 226, 214)), (600, 830, -3, (236, 232, 222)), (760, 810, 9, (226, 222, 210)))):
            cx, cy = x, y; w, h = 120, 90; r = math.radians(a)
            P = [(cx + dx * math.cos(r) - dy * math.sin(r), cy + dx * math.sin(r) + dy * math.cos(r)) for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
            poly(img, P, c, OL, 2)
        poly(img, rect(330, 840, 640, 900), (120, 40, 40), OL, 2)
    # lid: hinge at back edge (y=760); closed it covers cavity, opening rotates up
    hy = 760; L_ = 160; ang = open_ * math.radians(100)
    top = hy - L_ * math.sin(ang) * 3.6 + (1 - math.cos(ang)) * 0
    ytop = lerp(900, hy - 520, open_)                                                      # front edge moves up
    poly(img, [(110, ytop), (970, ytop), (960, hy), (120, hy)] if open_ > 0.02 else rect(110, hy, 970, 900), (122, 82, 56))
    for x in (230, 820):
        poly(img, rect(x, 900, x + 40, 1500), (150, 140, 120), OL, 3)
        if open_ > 0.02: poly(img, [(x, ytop), (x + 40, ytop), (x + 40, hy), (x, hy)], (150, 140, 120), OL, 3)
        else: poly(img, rect(x, hy, x + 40, 900), (150, 140, 120), OL, 3)
    poly(img, rect(500, 960, 580, 1060), (170, 150, 90), OL, 3); ell(img, 540, 1010, 10, 16, (30, 22, 18), None, 0)

# ------------------------------------------------------------------ photo textures
_TEX = {}
def _room_bg(im, wall, floor):
    im[:] = wall; im[480:] = floor
def photo_tex(kind):
    if kind in _TEX: return _TEX[kind]
    PW, PH = 600, 720
    if kind == "back":
        pil = Image.new("RGB", (PW, PH), (232, 226, 210)); d = ImageDraw.Draw(pil)
        for k in range(30): d.line([(0, k * 26 + 10), (PW, k * 26 + 14)], fill=(226, 220, 204), width=1)
        f = ImageFont.truetype(HAND, 92); txt = pil.copy(); lay = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        dd.multiline_text((PW / 2, PH / 2 - 10), "Mia –\nverschwunden\nseit 2014.", font=f, fill=(34, 40, 92, 235), anchor="mm", align="center", spacing=14)
        lay = lay.rotate(-6, resample=Image.BICUBIC, center=(PW / 2, PH / 2))
        pil = Image.alpha_composite(pil.convert("RGBA"), lay).convert("RGB")
        t = np.asarray(pil).copy()
    else:
        t = np.full((PH, PW, 3), (240, 236, 226), np.uint8); inner = np.zeros((540, 540, 3), np.uint8)
        save = cur(); setview(View())
        if kind == "kid":
            _room_bg(inner, (206, 186, 150), (150, 110, 84))
            poly(inner, rect(330, 70, 500, 260), (170, 210, 236)); pline(inner, [(415, 70), (415, 260)], (240, 240, 240), 6); poly(inner, rect(330, 70, 500, 260), None, (240, 240, 240), 8)
            char(inner, dict(who="mom", x=330, y=600, s=520, expr="smile", turn=-0.2, look=(-0.4, 0.2)))
            char(inner, dict(who="mia", x=165, y=580, s=300, scale_h=False, headscale=1.45, expr="smile", turn=0.25, look=(0.3, -0.2)))
        elif kind == "mom":
            _room_bg(inner, (160, 190, 200), (110, 150, 100)); char(inner, dict(who="mom", x=270, y=700, s=560, expr="smile"))
        elif kind == "house":
            inner[:] = (150, 196, 226); inner[380:] = (100, 150, 90)
            poly(inner, rect(150, 220, 400, 420), (220, 210, 196)); poly(inner, [(130, 230), (275, 110), (420, 230)], (150, 60, 50))
            poly(inner, rect(250, 320, 300, 420), (110, 80, 60)); poly(inner, rect(180, 260, 230, 300), (170, 210, 236))
        elif kind == "sea":
            inner[:] = (176, 210, 236); inner[300:] = (60, 120, 170); inner[420:] = (220, 200, 160); ell(inner, 420, 120, 50, 50, (250, 230, 170), None, 0)
        setview(save)
        inner = (inner.astype(np.float32) * np.array([1.06, 0.98, 0.86]) + 10).clip(0, 255).astype(np.uint8)   # aged print
        t[30:570, 30:570] = inner
        if kind == "kid":
            pil = Image.fromarray(t); ImageDraw.Draw(pil).text((548, 548), "14.06.2014", font=ImageFont.truetype(FONT, 26), fill=(255, 140, 40), anchor="rb"); t = np.asarray(pil).copy()
    _TEX[kind] = t
    return t

def place(img, tex, cx, cy, w, ang=0.0, flip=1.0, alpha=1.0, shade_=1.0):
    """paste texture centred at screen (cx,cy), width w px, rotated ang deg, horizontally squashed by flip (cos of flip angle)"""
    th, tw = tex.shape[:2]; sc = w / tw; fx = max(abs(flip), 0.01)
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    M = np.array([[sc * fx * ca, -sc * sa, 0], [sc * fx * sa, sc * ca, 0]], np.float32)
    c0 = M[:, :2] @ np.array([tw / 2, th / 2]); M[:, 2] = (cx, cy) - c0
    warped = cv2.warpAffine(tex, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    mask = cv2.warpAffine(np.ones((th, tw), np.float32), M, (W, H), flags=cv2.INTER_LINEAR) * alpha
    # drop shadow
    sh = cv2.GaussianBlur(cv2.warpAffine(np.ones((th, tw), np.float32), M + np.array([[0, 0, 14], [0, 0, 18]], np.float32), (W, H)), (0, 0), 12) * 0.55 * alpha
    img[:] = (img * (1 - sh[..., None])).astype(np.uint8)
    img[:] = (img * (1 - mask[..., None]) + warped.astype(np.float32) * shade_ * mask[..., None]).clip(0, 255).astype(np.uint8)
    # outline
    corners = np.array([[0, 0], [tw, 0], [tw, th], [0, th]], np.float32) @ M[:, :2].T + M[:, 2]
    cv2.polylines(img, [np.round(corners * 8).astype(np.int32).reshape(-1, 1, 2)], True, (30, 26, 26), 2, cv2.LINE_AA, 3)

def album(img):
    """open album on the floor, world coords"""
    poly(img, rect(-300, -300, 1400, 2300), (54, 52, 56))
    poly(img, smooth([(40, 420), (530, 380), (540, 1560), (50, 1600)], 3), (96, 30, 34))
    poly(img, smooth([(550, 380), (1040, 420), (1030, 1600), (540, 1560)], 3), (96, 30, 34))
    poly(img, [(70, 440), (530, 405), (535, 1530), (75, 1570)], (226, 214, 190))
    poly(img, [(550, 405), (1010, 440), (1005, 1570), (545, 1530)], (222, 210, 186))
    pline(img, [(540, 400), (540, 1545)], (150, 130, 110), 4)
