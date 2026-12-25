"""Places and props for "Vanished In Plain Sight".

Every set is drawn here, in the same muted palette the cast uses, at 2x and downsampled
once - so the film is built from drawn places and drawn people, with no recurring host.

Run:  python3 brand/cartoon/places.py <asset-dir>
"""
import os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
S = 2
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/places'
INK = (58, 52, 49)
CREAM = (242, 233, 208)
TEAL = (47, 127, 121)
RUST = (182, 90, 60)
GREY = (156, 151, 137)


def canvas(c):
    return Image.new('RGB', (W * S, H * S), c)


def D(im):
    return ImageDraw.Draw(im)


def box(im, b, col, r=0, ow=0, ink=INK):
    d = D(im)
    bb = [v * S for v in b]
    if r:
        d.rounded_rectangle(bb, radius=r * S, fill=col, outline=ink if ow else None, width=ow * S)
    else:
        d.rectangle(bb, fill=col, outline=ink if ow else None, width=ow * S)


def poly(im, pts, col, ow=0, ink=INK):
    d = D(im)
    d.polygon([(x * S, y * S) for x, y in pts], fill=col, outline=ink if ow else None, width=ow * S)


def ell(im, b, col, ow=0, ink=INK):
    d = D(im)
    d.ellipse([v * S for v in b], fill=col, outline=ink if ow else None, width=ow * S)


def line(im, pts, col, w=3):
    D(im).line([(x * S, y * S) for x, y in pts], fill=col, width=max(1, int(w * S)))


def shade(im, b, col, light, dark=None):
    """flat plate plus a lit top edge and a shaded bottom edge"""
    box(im, b, col)
    x0, y0, x1, y1 = b
    box(im, (x0, y0, x1, y0 + max(4, (y1 - y0) * .06)), light)
    if dark:
        box(im, (x0, y1 - max(6, (y1 - y0) * .08), x1, y1), dark)


def glow(img, xy, r, col, a=110):
    g = Image.new('RGBA', img.size, (0, 0, 0, 0))
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).ellipse([(xy[0] - r) * S, (xy[1] - r) * S, (xy[0] + r) * S, (xy[1] + r) * S], fill=a)
    m = m.filter(ImageFilter.GaussianBlur(r * S * .55))
    g.paste(Image.new('RGBA', img.size, col + (255,)), (0, 0), m)
    return Image.alpha_composite(img.convert('RGBA'), g).convert('RGB')


def vignette(img, k=.5):
    im = img.resize((W, H), Image.LANCZOS).convert('RGBA').convert('RGB')
    a = np.array(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2) / (W * .72)
    v = np.clip(1 - k * d ** 2.2, 0, 1)[..., None]
    return Image.fromarray(np.uint8(np.clip(a * v, 0, 255)), 'RGB')


def grain(img, amt=6, seed=1):
    a = np.array(img).astype(np.int16)
    n = np.random.default_rng(seed).normal(0, amt, (a.shape[0], a.shape[1], 1))
    return Image.fromarray(np.uint8(np.clip(a + n, 0, 255)), 'RGB')


# --- sets --------------------------------------------------------------------
def mall(night=False):
    wall = (196, 190, 176) if not night else (88, 86, 82)
    im = canvas(wall)
    box(im, (0, 0, W, 180), (222, 216, 200) if not night else (74, 74, 70))
    for x in range(120, W, 420):
        box(im, (x, 80, x + 250, 106), (250, 246, 232), r=12)
    # shopfronts
    for x, col in ((60, TEAL), (560, RUST), (1320, (96, 102, 122))):
        shade(im, (x, 220, x + 440, 700), (212, 204, 186) if not night else (98, 96, 90),
              (228, 222, 204) if not night else (110, 108, 102), (176, 170, 154))
        box(im, (x, 220, x + 440, 700), None, ow=0) if False else None
        box(im, (x + 26, 300, x + 414, 660), (238, 240, 236) if not night else (44, 50, 58), ow=4)
        box(im, (x + 26, 248, x + 414, 300), col, ow=4)
        box(im, (x + 40, 188, x + 270, 260), CREAM, r=8, ow=4)
    # floor
    shade(im, (0, 700, W, H), (188, 178, 156) if not night else (72, 70, 66),
          (206, 196, 174) if not night else (84, 82, 78))
    for i in range(-6, 22):
        line(im, [(i * 120, 700), (i * 120 - 260, H)], (162, 152, 132) if not night else (60, 58, 55), 3)
    for j in range(700, H, 74):
        line(im, [(0, j), (W, j)], (168, 158, 138) if not night else (62, 60, 56), 2)
    # balustrade + pillar
    box(im, (0, 556, W, 590), (222, 226, 222) if not night else (90, 96, 104))
    shade(im, (1150, 300, 1250, 760), (168, 161, 146), (200, 194, 178), (138, 132, 120))
    box(im, (1150, 300, 1250, 760), None) if False else None
    im = glow(im, (960, 96), 300, (255, 246, 220), 60)
    return grain(vignette(im, .42), 5, 2)


def vestibule():
    im = canvas((100, 96, 88))
    box(im, (0, 0, W, 150), (72, 70, 64))
    box(im, (0, 760, W, H), (152, 144, 126))
    box(im, (620, 240, 1300, 790), (40, 46, 58), ow=8)
    for x in (640, 960, 1280):
        box(im, (x - 6, 250, x + 6, 780), (150, 150, 144), r=4)
    box(im, (640, 596, 1280, 616), (196, 196, 190), r=4)
    box(im, (620, 206, 1300, 262), CREAM, r=6, ow=5)
    box(im, (1560, 118, 1700, 176), (58, 60, 64), r=18, ow=5)
    box(im, (1622, 176, 1658, 250), (72, 74, 78))
    im = glow(im, (1600, 150), 80, (255, 110, 100), 150)
    return grain(vignette(im, .48), 6, 3)


def platform():
    im = canvas((74, 78, 90))
    box(im, (0, 470, W, 640), (46, 50, 60))
    box(im, (1180, 170, W + 40, 700), (206, 212, 214), r=26, ow=6)
    box(im, (1220, 230, 1880, 640), (250, 232, 190), r=10, ow=4)
    for x in (1360, 1560, 1760):
        box(im, (x, 240, x + 14, 630), (150, 140, 120))
    im = glow(im, (1550, 430), 380, (255, 238, 196), 110)
    box(im, (0, 640, W, H), (142, 142, 144))
    box(im, (0, 700, W, 726), (226, 190, 74))
    for i in range(-8, 20):
        line(im, [(i * 160, 760), (i * 160 - 220, H)], (120, 120, 122), 3)
    shade(im, (500, 180, 700, 900), (100, 104, 114), (146, 150, 160), (66, 70, 80))
    box(im, (760, 118, 1180, 198), (30, 34, 44), r=8, ow=5)
    return grain(vignette(im, .55), 6, 4)


def festival():
    im = canvas((44, 40, 62))
    for i, c in enumerate([(58, 52, 78), (88, 66, 84), (128, 84, 84), (170, 104, 86)]):
        box(im, (0, 300 + i * 60, W, 362 + i * 60), c)
    im = glow(im, (960, 540), 640, (255, 194, 118), 150)
    box(im, (620, 556, 1300, 660), (30, 28, 38), r=10)
    for y in (240, 300):
        for x in range(80, W, 120):
            im = glow(im, (x, y + 18 * math.sin(x / 240)), 22, (255, 226, 160), 210)
    box(im, (0, 700, W, H), (56, 54, 68))
    r = np.random.default_rng(3)
    for _ in range(150):
        x = int(r.integers(0, W)); y = int(700 + r.integers(0, 60)); hh = int(r.integers(60, 110))
        ww = int(hh * .55)
        box(im, (x, y - hh, x + ww, y), (34, 32, 42), r=int(hh * .3))
        box(im, (x + 6, y - hh - int(hh * .3), x + ww - 8, y - hh + 4), (34, 32, 42), r=int(hh * .2))
    return grain(vignette(im, .58), 8, 5)


def plaza():
    im = canvas((176, 188, 184))
    box(im, (0, 0, W, 120), (150, 168, 168))
    shade(im, (0, 120, W, 700), (204, 196, 178), (224, 218, 200), (176, 170, 154))
    shade(im, (1180, 300, 1420, 700), (128, 130, 126), (156, 158, 154), (98, 100, 96))
    box(im, (1206, 330, 1394, 690), (110, 114, 110), ow=4)
    box(im, (1372, 500, 1394, 540), (206, 198, 180), r=8)
    box(im, (0, 700, W, H), (196, 188, 170))
    for i in range(-8, 26):
        line(im, [(i * 110, 700), (i * 110 - 240, H)], (178, 170, 152), 3)
    for j in range(700, H, 66):
        line(im, [(0, j), (W, j)], (180, 172, 154), 2)
    for x in (200, 640):
        shade(im, (x, 560, x + 300, 706), (150, 144, 128), (170, 164, 146), (124, 118, 104))
        ell(im, (x + 20, 462, x + 280, 574), (110, 146, 96), ow=5)
    return grain(vignette(im, .38), 5, 6)


def street():
    im = canvas((150, 170, 172))
    box(im, (0, 0, W, 120), (120, 140, 150))
    cols = [(96, 100, 108), (120, 112, 104), (108, 116, 120), (126, 118, 108), (100, 106, 112)]
    for i, (x, w, h) in enumerate([(0, 420, 660), (440, 380, 720), (860, 420, 600), (1300, 360, 700), (1680, 240, 640)]):
        shade(im, (x, 120 + (720 - h), x + w, 760), cols[i], tuple(min(255, c + 26) for c in cols[i]),
              tuple(max(0, c - 22) for c in cols[i]))
        for wx in range(x + 40, x + w - 60, 100):
            box(im, (wx, 300, wx + 56, 400), (240, 226, 186), r=4)
            box(im, (wx, 440, wx + 56, 540), (238, 222, 180), r=4)
    box(im, (0, 760, W, 830), (200, 196, 186))
    box(im, (0, 830, W, H), (86, 88, 92))
    for x in range(-40, W, 240):
        box(im, (x, 950, x + 130, 966), (226, 220, 196))
    box(im, (1720, 560, 1760, 780), (60, 62, 66))
    box(im, (1690, 500, 1790, 610), (50, 52, 56), r=12, ow=4)
    im = glow(im, (1740, 540), 40, (232, 90, 70), 200)
    return grain(vignette(im, .42), 5, 7)


def cafe():
    im = canvas((118, 104, 92))
    box(im, (0, 0, W, 140), (94, 82, 72))
    im = glow(im, (1500, 300), 440, (255, 214, 150), 120)
    shade(im, (0, 420, W, 760), (150, 118, 88), (186, 152, 118), (112, 86, 64))
    box(im, (0, 378, W, 424), (206, 176, 138), ow=4)
    box(im, (200, 170, 900, 360), (54, 48, 44), r=10, ow=5)
    for i in range(4):
        box(im, (240, 210 + i * 38, 660 - i * 40, 226 + i * 38), (198, 188, 168), r=4)
    for x in (300, 1500):
        box(im, (x, 640, x + 26, 900), (120, 120, 124), r=10, ow=4)
    box(im, (300, 686, 1520, 706), (140, 140, 144), r=6)
    box(im, (0, 900, W, H), (96, 84, 72))
    return grain(vignette(im, .5), 5, 8)


def blueprint():
    im = canvas((24, 32, 40))
    for x in range(0, W, 60):
        line(im, [(x, 0), (x, H)], (38, 50, 60), 2)
    for y in range(0, H, 60):
        line(im, [(0, y), (W, y)], (38, 50, 60), 2)
    for x in range(0, W, 300):
        line(im, [(x, 0), (x, H)], (52, 68, 80), 3)
    for y in range(0, H, 300):
        line(im, [(0, y), (W, y)], (52, 68, 80), 3)
    box(im, (220, 200, 1180, 880), None, ow=8, ink=(214, 226, 222))
    line(im, [(700, 200), (700, 520)], (214, 226, 222), 8)
    line(im, [(700, 520), (1180, 520)], (214, 226, 222), 8)
    box(im, (1180, 420, 1420, 560), None, ow=8, ink=(255, 147, 190))
    line(im, [(1280, 560), (1280, 700)], (255, 147, 190), 8)
    box(im, (1420, 420, 1700, 880), None, ow=6, ink=(122, 132, 140))
    return grain(vignette(im, .3), 4, 9)


def citymap():
    im = canvas((232, 226, 208))
    r = np.random.default_rng(9)
    for i in range(90):
        x = int(r.integers(0, W - 90)); y = int(r.integers(0, H - 90))
        w = int(r.integers(40, 120)); h = int(r.integers(40, 110))
        box(im, (x, y, x + w, y + h), [(206, 198, 180), (198, 190, 172), (214, 206, 188)][i % 3], r=4)
    pts = [(0, 700)] + [(x, 700 + 90 * math.sin(x / 260)) for x in range(0, W + 1, 120)] + [(W, H), (0, H)]
    poly(im, pts, (150, 190, 200))
    for x in range(0, W, 240):
        line(im, [(x, 0), (x, H)], (214, 208, 190), 14)
    for y in range(0, H, 220):
        line(im, [(0, y), (W, y)], (214, 208, 190), 14)
    return grain(vignette(im, .26), 4, 10)


def parking():
    im = canvas((26, 30, 40))
    box(im, (0, 620, W, H), (44, 48, 58))
    for x in range(-60, W, 240):
        poly(im, [(x, 660), (x + 30, 620), (x + 210, 620), (x + 200, 660)], (70, 74, 84))
    for i in range(3):
        x = 260 + i * 520
        im = glow(im, (x + 180, 120), 170, (255, 232, 180), 150)
        box(im, (x + 172, 120, x + 188, 660), (60, 62, 70))
        box(im, (x + 120, 92, x + 240, 140), (78, 82, 92), r=16, ow=4)
    shade(im, (1180, 468, 1560, 592), (92, 74, 70), (116, 94, 88), (66, 52, 50))
    shade(im, (1230, 392, 1500, 490), (78, 62, 60), (100, 80, 76), (56, 44, 42))
    box(im, (1250, 412, 1480, 470), (36, 40, 48), r=8)
    for x in (1230, 1500):
        box(im, (x, 536, x + 70, 610), (30, 30, 32), r=20)
    return grain(vignette(im, .58), 8, 11)


def tunnel():
    im = canvas((52, 56, 64))
    poly(im, [(0, 0), (620, 300), (620, 780), (0, H)], (78, 82, 90))
    poly(im, [(W, 0), (1300, 300), (1300, 780), (W, H)], (78, 82, 90))
    box(im, (620, 300, 1300, 780), (30, 34, 42), ow=4)
    for i in range(4):
        y = 200 + i * 200
        box(im, (700 + i * 60, y, 860 + i * 40, y + 24), (240, 226, 190), r=10)
    box(im, (0, 880, W, H), (66, 70, 78))
    return grain(vignette(im, .6), 6, 12)


SETS = dict(mall=mall, vestibule=vestibule, platform=platform, festival=festival, plaza=plaza,
            street=street, cafe=cafe, blueprint=blueprint, citymap=citymap, parking=parking,
            tunnel=tunnel)


# --- props -------------------------------------------------------------------
def prop(fn):
    im = Image.new('RGBA', (400 * S, 400 * S), (0, 0, 0, 0))
    fn(im)
    im = im.resize((400, 400), Image.LANCZOS)
    bb = im.split()[3].getbbox()
    return im.crop(bb) if bb else im


def p_cctv(im):
    d = D(im)
    d.rounded_rectangle([60 * S, 150 * S, 300 * S, 240 * S], radius=26 * S, fill=(58, 60, 66), outline=INK, width=8 * S)
    d.polygon([(300 * S, 190 * S), (352 * S, 160 * S), (352 * S, 228 * S)], fill=(44, 46, 52), outline=INK)
    d.rectangle([150 * S, 240 * S, 210 * S, 300 * S], fill=(70, 72, 78), outline=INK, width=6 * S)
    d.rounded_rectangle([90 * S, 300 * S, 270 * S, 330 * S], radius=10 * S, fill=(80, 82, 88), outline=INK, width=6 * S)
    d.ellipse([84 * S, 168 * S, 132 * S, 216 * S], fill=(255, 120, 110), outline=INK, width=6 * S)


def p_phone(im):
    d = D(im)
    d.rounded_rectangle([140 * S, 40 * S, 260 * S, 360 * S], radius=26 * S, fill=(40, 44, 52), outline=INK, width=8 * S)
    d.rounded_rectangle([154 * S, 66 * S, 246 * S, 330 * S], radius=14 * S, fill=(226, 232, 236))
    for i in range(4):
        d.rounded_rectangle([168 * S, (96 + i * 60) * S, 232 * S, (126 + i * 60) * S], radius=8 * S, fill=(180, 190, 198))


def p_cup(im):
    d = D(im)
    d.polygon([(120 * S, 120 * S), (280 * S, 120 * S), (258 * S, 330 * S), (142 * S, 330 * S)], fill=(238, 232, 216), outline=INK)
    d.rectangle([112 * S, 96 * S, 288 * S, 136 * S], fill=(176, 122, 96), outline=INK, width=8 * S)
    d.rectangle([136 * S, 208 * S, 264 * S, 268 * S], fill=(176, 122, 96))


def p_bag(im):
    d = D(im)
    d.rounded_rectangle([90 * S, 150 * S, 310 * S, 360 * S], radius=18 * S, fill=(92, 110, 130), outline=INK, width=8 * S)
    d.arc([150 * S, 70 * S, 250 * S, 210 * S], 180, 360, fill=INK, width=12 * S)


def p_keys(im):
    d = D(im)
    d.ellipse([80 * S, 110 * S, 200 * S, 230 * S], outline=(196, 190, 170), width=16 * S)
    d.line([(180 * S, 220 * S), (320 * S, 330 * S)], fill=(196, 190, 170), width=16 * S)
    d.line([(280 * S, 300 * S), (300 * S, 340 * S)], fill=(196, 190, 170), width=12 * S)


def p_ticket(im):
    d = D(im)
    d.rounded_rectangle([80 * S, 140 * S, 330 * S, 260 * S], radius=14 * S, fill=(226, 214, 186), outline=INK, width=8 * S)
    d.line([(150 * S, 170 * S), (150 * S, 230 * S)], fill=INK, width=4 * S)
    for i in range(3):
        d.line([(180 * S, (175 + i * 22) * S), (300 * S, (175 + i * 22) * S)], fill=(150, 142, 124), width=6 * S)


def p_clock(im):
    d = D(im)
    d.ellipse([90 * S, 90 * S, 310 * S, 310 * S], fill=(242, 233, 208), outline=INK, width=10 * S)
    d.line([(200 * S, 200 * S), (200 * S, 126 * S)], fill=INK, width=10 * S)
    d.line([(200 * S, 200 * S), (264 * S, 226 * S)], fill=INK, width=10 * S)


def p_door(im):
    d = D(im)
    d.rectangle([120 * S, 60 * S, 290 * S, 360 * S], fill=(128, 130, 126), outline=INK, width=8 * S)
    d.rectangle([146 * S, 88 * S, 264 * S, 330 * S], fill=(112, 116, 112), outline=INK, width=4 * S)
    d.ellipse([240 * S, 198 * S, 264 * S, 222 * S], fill=(226, 214, 186), outline=INK, width=3 * S)


def p_pin(im):
    d = D(im)
    d.polygon([(200 * S, 380 * S), (152 * S, 232 * S), (248 * S, 232 * S)], fill=(226, 85, 61), outline=INK)
    d.ellipse([140 * S, 90 * S, 260 * S, 230 * S], fill=(226, 85, 61), outline=INK, width=8 * S)
    d.ellipse([178 * S, 138 * S, 222 * S, 182 * S], fill=(242, 233, 208))


def p_hat(im):
    d = D(im)
    d.ellipse([70 * S, 206 * S, 330 * S, 300 * S], fill=(150, 140, 124), outline=INK, width=8 * S)
    d.rounded_rectangle([140 * S, 118 * S, 260 * S, 250 * S], radius=40 * S, fill=(160, 150, 134), outline=INK, width=8 * S)
    d.rectangle([140 * S, 198 * S, 260 * S, 232 * S], fill=(70, 66, 62))


def p_play(im):
    d = D(im)
    d.polygon([(140 * S, 90 * S), (300 * S, 200 * S), (140 * S, 310 * S)], fill=(242, 233, 208), outline=INK)


def p_cam(im):
    d = D(im)
    d.rounded_rectangle([70 * S, 150 * S, 250 * S, 260 * S], radius=16 * S, fill=(72, 74, 80), outline=INK, width=8 * S)
    d.ellipse([230 * S, 160 * S, 340 * S, 250 * S], fill=(40, 44, 52), outline=INK, width=8 * S)
    d.ellipse([252 * S, 182 * S, 300 * S, 230 * S], fill=(160, 190, 200))
    d.rectangle([120 * S, 100 * S, 180 * S, 152 * S], fill=(72, 74, 80), outline=INK, width=6 * S)


PROPS = dict(cctv=p_cctv, phone=p_phone, cup=p_cup, bag=p_bag, keys=p_keys, ticket=p_ticket,
             clock=p_clock, door=p_door, pin=p_pin, hat=p_hat, play=p_play, cam=p_cam)


def main():
    os.makedirs(OUT + '/sets', exist_ok=True)
    os.makedirs(OUT + '/sprites', exist_ok=True)
    for name, fn in SETS.items():
        fn().save(f'{OUT}/sets/{name}.jpg', quality=90)
    meta = {}
    for name, fn in PROPS.items():
        im = prop(fn)
        im.save(f'{OUT}/sprites/{name}.png')
        meta[name] = dict(x=0, y=0, w=520, h=int(520 * im.height / im.width))
    j = f'{OUT}/sprites.json'
    old = json.load(open(j)) if os.path.exists(j) else {}
    old.update(meta)
    json.dump(old, open(j, 'w'))
    print('sets', len(SETS), 'props', len(PROPS), '->', OUT)


if __name__ == '__main__':
    main()
