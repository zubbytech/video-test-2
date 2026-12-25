"""
hero.py - the host rig.

Your drawing (brand/characters/main-character.png) is the source art. This file
does NOT redraw him. It cuts him into parts (hat, head, torso, glove hand) and
moves those parts around, then draws only the pieces your drawing does not have
(legs, a second arm, the bald crown under the hat) using colours measured from
your file.

Measured from your art (489 x 468 px working space):
    head egg      centre (200, 212), rx 124, ry 100
    hat brim      ellipse centre (197, 133), rx 192, ry 38
    brow line     y 164..196
    lenses        x 155..255, y 185..232   <- never touched
    mouth line    y 240..272
    torso top     y 270 (cut at y 468)
    right arm     everything at x >= 326, y >= 250
    glove hand    crop (392, 258) - (489, 362)

Run:  python3 brand/cartoon/hero.py            -> writes sprites + a contact sheet
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'brand', 'characters', 'main-character-cutout.png')
OUT = os.path.join(ROOT, 'brand', 'characters', 'hero-sprites')

def silhouette(img, colour=(0, 0, 0, 120), dx=18, dy=22, blur=16):
    """soft drop shadow for colour-set use; returns an image with room around it"""
    m = img.split()[3].point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.GaussianBlur(blur))
    pad = blur * 3
    canvas = Image.new('RGBA', (img.width + pad * 2 + dx, img.height + pad * 2 + dy), (0, 0, 0, 0))
    sh = Image.new('RGBA', img.size, colour[:3])
    sh.putalpha(m)
    canvas.alpha_composite(sh, (pad + dx, pad + dy))
    canvas.alpha_composite(img, (pad, pad))
    return canvas


# ---------------------------------------------------------------- palette
# sampled from your file
INK = (58, 52, 49, 255)        # outline / dark shapes
TAN = (162, 144, 124, 255)     # hat
TAN_L = (184, 166, 145, 255)   # hat, lit side
BAND = (74, 70, 66, 255)       # hat band
SKIN = (253, 253, 253, 255)    # face
STUB = (216, 216, 214, 255)    # stubble
SUIT = (94, 88, 84, 255)       # jacket grey
SUIT_L = (112, 106, 100, 255)  # jacket, lit side
TROUS = (78, 74, 70, 255)      # legs (invented)
SHOE = (42, 39, 36, 255)       # shoes (invented)
VEST = (137, 97, 79, 255)      # vest / straps
CREAM = (232, 207, 168, 255)   # shirt
TIE = (140, 63, 61, 255)       # tie
PAPER = (242, 233, 208, 255)   # brand cream, used for the sticker edge

def paper_edge(img, w=6, colour=PAPER):
    m = img.split()[3].point(lambda v: 255 if v > 40 else 0)
    out = soft(maxfilter(m, w), 1.3)
    r = np.clip(np.array(out, dtype=int) - np.array(m, dtype=int), 0, 255).astype('uint8')
    base = img.copy()
    img = img.copy()
    layer(img, Image.fromarray(r, 'L'), colour)
    img.alpha_composite(base)
    return img


GEO = dict(
    head=(200, 212, 124, 100),          # cx, cy, rx, ry
    brim=(197, 133, 192, 38),
    hat_top=172,                        # hat pixels live above this
    torso_top=268,
    arm_cut_x=326, arm_cut_y=250,
    hand_box=(392, 258, 489, 362),
    shoulder_r=(312, 404), shoulder_l=(120, 402),
    cuff=(418, 340),                    # where glove meets sleeve in your art
    wrist=(412, 348),                   # wrist point inside hand_box, in part pixels
    brow_box=(148, 166, 258, 191),
    mouth_box=(172, 240, 244, 270),
)

# ---------------------------------------------------------------- small tools
def maxfilter(m, r):
    if r <= 0:
        return m
    k = int(round(r)) * 2 + 1
    return m.filter(ImageFilter.MaxFilter(max(3, k)))


def minfilter(m, r):
    if r <= 0:
        return m
    return m.filter(ImageFilter.MinFilter(r * 2 + 1))


def soft(m, r=0.8):
    return m.filter(ImageFilter.GaussianBlur(r)) if r else m


def ring(mask, width, ss=3):
    """outline ring around a mask, anti-aliased by supersampling"""
    big = mask.resize((mask.width * ss, mask.height * ss), Image.NEAREST)
    out = maxfilter(big, width * ss)
    out = out.filter(ImageFilter.GaussianBlur(ss * 0.7))
    inner = big.filter(ImageFilter.GaussianBlur(ss * 0.7))
    o = np.array(out, dtype=int)
    i = np.array(inner, dtype=int)
    r = np.clip(o - i * 0.92, 0, 255).astype(np.uint8)
    return Image.fromarray(r, 'L').resize(mask.size, Image.LANCZOS)


def layer(canvas, mask, colour):
    """paint a mask onto an RGBA canvas"""
    a = mask if mask.mode == 'L' else mask.convert('L')
    if a.size != canvas.size:
        a = a.resize(canvas.size, Image.LANCZOS)
    if colour[3] != 255:
        a = Image.fromarray((np.array(a, dtype=int) * colour[3] // 255).astype('uint8'), 'L')
    paint = Image.new('RGBA', canvas.size, colour[:3])
    paint.putalpha(a)
    canvas.alpha_composite(paint)


def poly_mask(size, pts, ss=3):
    m = Image.new('L', (size[0] * ss, size[1] * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return m.resize(size, Image.LANCZOS)


def ell_mask(size, box, ss=3):
    m = Image.new('L', (size[0] * ss, size[1] * ss), 0)
    ImageDraw.Draw(m).ellipse([c * ss for c in box], fill=255)
    return m.resize(size, Image.LANCZOS)


def bar(size, box, radius):
    m = Image.new('L', (size[0] * 3, size[1] * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle([c * 3 for c in box], radius=radius * 3, fill=255)
    return m.resize(size, Image.LANCZOS)


def stroke(size, pts, w, ss=3, close=False):
    m = Image.new('L', (size[0] * ss, size[1] * ss), 0)
    d = ImageDraw.Draw(m)
    p = [(x * ss, y * ss) for x, y in pts]
    (d.line if not close else d.polygon)(p, fill=255, width=int(w * ss), joint='curve')
    if close:
        pass
    return m.resize(size, Image.LANCZOS)


def tapered(a, b, w0, w1, n=14):
    """polygon for an arm/leg that gets thinner from a to b"""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    nx, ny = -dy / L, dx / L
    pts = []
    for t in np.linspace(0, 1, n):
        pts.append((ax + dx * t + nx * w0 * (1 - t) + nx * w1 * t,
                    ay + dy * t + ny * w0 * (1 - t) + ny * w1 * t))
    for t in np.linspace(1, 0, n):
        pts.append((ax + dx * t - nx * w0 * (1 - t) - nx * w1 * t,
                    ay + dy * t - ny * w0 * (1 - t) - ny * w1 * t))
    return pts

# ---------------------------------------------------------------- part cache
_A = None


def art():
    global _A
    if _A is None:
        _A = np.array(Image.open(SRC).convert('RGBA'))
    return _A


def head_group(bare=False):
    """hat + head, or head only; returns (RGBA image, paste box left,top)"""
    a = art()
    g = a[0:GEO['torso_top'] + 40, :].copy()          # head incl. neck shadow
    H, W = g.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy, rx, ry = GEO['head']
    egg = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
    if bare:
        g[:GEO['hat_top'] - 6] = 0                    # throw the hat away
        fill = egg & (g[..., 3] == 0)                 # only the crown he hides
        g[..., 3] = np.where(fill, 255, g[..., 3])
        g[..., :3] = np.where(fill[..., None], SKIN[:3], g[..., :3])
        # his own head has a soft grey rim - copy it onto the crown
        rim = fill & ((((xx - cx) / (rx * .93)) ** 2 + ((yy - cy) / (ry * .93)) ** 2) > 1)
        g[..., :3] = np.where(rim[..., None], np.array((226, 226, 225)), g[..., :3])
        band = fill & (yy < GEO['hat_top'] + 10) & (xx > cx - rx * .8) & (xx < cx + rx * .8)
        g[..., :3] = np.where(band[..., None], np.array((238, 238, 237)), g[..., :3])
    return Image.fromarray(g, 'RGBA')


def hat_sprite():
    a = art()
    box = (2, 0, 396, GEO['hat_top'])
    g = a[box[1]:box[3], box[0]:box[2]].copy()
    # cut away the forehead that the brim overlaps: keep pixels above the brim arc
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    cx, cy, rx, ry = GEO['brim'][0] - box[0], GEO['brim'][1] - box[1], GEO['brim'][2], GEO['brim'][3]
    in_brim = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    keep = in_brim | (yy < cy - ry * .55) | (g[..., 3] == 0)
    g[..., 3] = np.where(keep, g[..., 3], 0)
    return Image.fromarray(g, 'RGBA'), box[:2]


def torso_group(strip_arm=True, strip_left=False):
    a = art()
    g = a[GEO['torso_top']:468, :].copy()
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    if strip_arm:
        off = (xx >= GEO['arm_cut_x']) & (yy + GEO['torso_top'] >= GEO['arm_cut_y'])
        g[..., 3] = np.where(off, 0, g[..., 3])
    if strip_left:
        off = (xx <= 124) & (yy + GEO['torso_top'] >= 404)
        g[..., 3] = np.where(off, 0, g[..., 3])
    return Image.fromarray(g, 'RGBA')


def rot_about(im, angle, pivot):
    """rotate a part around a chosen point (in the part's own pixels) and report
    where that point lands in the returned image"""
    a = np.deg2rad(angle)          # PIL rotates counter-clockwise for positive angles
    ca, sa = np.cos(a), np.sin(a)
    W, H = im.size
    px, py = pivot
    pts = [(0, 0), (W, 0), (0, H), (W, H), (px, py)]
    out = []
    for x, y in pts:
        dx, dy = x - px, y - py
        out.append((px + dx * ca + dy * sa, py - dx * sa + dy * ca))   # PIL sign convention
    xs = [o[0] for o in out]; ys = [o[1] for o in out]
    corners = out[:4]
    mnx = min(c[0] for c in corners); mny = min(c[1] for c in corners)
    img = im.rotate(angle, Image.BICUBIC, expand=True)
    return img, (int(round(out[4][0] - mnx)), int(round(out[4][1] - mny)))


def hand_sprite(mirror=False):
    x0, y0, x1, y1 = GEO['hand_box']
    a = art()[y0:y1, x0:x1].copy()
    im = Image.fromarray(a, 'RGBA')
    wx, wy = x0 + 20, y0 + 90          # wrist, in full-art coordinates
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        wx = im.width - (wx - x0)
    return im, (x0, y0), (wx - x0, wy - y0)


# ---------------------------------------------------------------- face work
_BLUR = [None]


def blur_art():
    """a soft, feature-free copy of his face: brows and mouth can be painted out
    of this, then new ones drawn on top. fast, and keeps the head's shading."""
    if _BLUR[0] is None:
        im = Image.fromarray(art(), 'RGBA').filter(ImageFilter.GaussianBlur(15))
        _BLUR[0] = np.array(im)
    return _BLUR[0]


def erase_features(img):
    """remove his brows and mouth. only dark ink is replaced (with the blurred
    colour underneath), so the skin, stubble and the lenses stay exactly as drawn"""
    a = np.array(img).copy()
    b = blur_art()[:a.shape[0]]
    boxes = [(148, 168, 210, 190), (206, 164, 258, 186), (174, 242, 242, 268)]
    lum = a[..., :3].sum(2)
    ink = (lum < 430) & (a[..., 3] > 200)
    ink = np.array(Image.fromarray(ink.astype('uint8') * 255, 'L').filter(ImageFilter.MaxFilter(7))) > 40
    zone = np.zeros_like(ink)
    for x0, y0, x1, y1 in boxes:
        zone[y0:y1, x0:x1] = True
    hit = ink & zone
    a[hit] = b[hit]
    return Image.fromarray(a, 'RGBA')


BROWS = {
    'flat': [((158, 182), (206, 176)), ((214, 176), (252, 180))],
    'raise': [((158, 172), (206, 168)), ((214, 168), (252, 170))],
    'worry': [((156, 178), (204, 166)), ((216, 166), (254, 176))],
    'angry': [((156, 168), (204, 186)), ((216, 188), (252, 170))],
    'smirk': [((158, 180), (206, 178)), ((214, 166), (252, 172))],
    'sad': [((156, 168), (204, 182)), ((216, 184), (252, 168))],
}
MOUTH = {
    'flat': ((180, 255), (212, 250), (238, 257)),
    'talk': None,          # open oval
    'small': ((194, 253), (220, 253)),
    'smirk': ((180, 259), (214, 250), (240, 245)),
    'worry': ((182, 250), (212, 260), (238, 250)),
    'grim': ((178, 252), (206, 260), (240, 252)),
    'open': None,          # wider oval
}


def draw_face(img, brow='flat', mouth='flat'):
    img = erase_features(img)
    size = img.size
    for pts in BROWS[brow]:
        m = stroke(size, pts, 15)
        m = maxfilter(m, 2)
        layer(img, m, INK)
    mw = MOUTH[mouth]
    if mw is None:
        box = (184, 240, 234, 270) if mouth == 'open' else (190, 244, 230, 266)
        m = ell_mask(size, box)
        layer(img, m, INK)
        m2 = ell_mask(size, (box[0] + 5, box[1] + 4, box[2] - 5, box[3] - 5))
        layer(img, m2, (30, 26, 26, 255))
    else:
        m = stroke(size, mw, 13)
        layer(img, m, INK)
    return img

# ---------------------------------------------------------------- limbs
def build_arm(img, shoulder, hand_xy, flip=False, w0=38, w1=29):
    """sleeve as one smooth round-jointed stroke: shoulder -> elbow -> wrist"""
    sx, sy = shoulder
    hx, hy = hand_xy
    mx, my = (sx + hx) / 2 + 4, (sy + hy) / 2 + 30
    up = stroke(img.size, [(sx, sy), (mx, my)], w0)
    fo = stroke(img.size, [(mx, my), (hx, hy)], w1)
    m = soft(Image.fromarray(np.maximum(np.array(up), np.array(fo)), 'L'), 0.7)
    rr = ring(m, 5)
    light = m.transform(m.size, Image.AFFINE, (1, 0, -7, 0, 1, -9))
    a = np.array(light, dtype=int)
    b = np.array(m, dtype=int)
    shade = Image.fromarray(np.clip(b - a, 0, 255).astype(np.uint8), 'L')
    layer(img, m, SUIT)
    layer(img, shade, (66, 61, 58, 255))
    layer(img, rr, INK)


def build_legs(img, stance='stand', hip=None):
    """invented legs: trousers + shoes, same outline colour as his art"""
    W = img.size[0]
    hip = img.size[1] - 6 if hip is None else hip
    cx = W * 0.455
    if stance == 'walk':
        pairs = [((cx - 34, hip), (cx - 52, hip + 118)), ((cx + 30, hip), (cx + 46, hip + 112))]
    elif stance == 'walk2':
        pairs = [((cx - 34, hip), (cx - 26, hip + 120)), ((cx + 30, hip), (cx + 30, hip + 120))]
    else:
        pairs = [((cx - 32, hip), (cx - 34, hip + 120)), ((cx + 28, hip), (cx + 30, hip + 120))]
    for a1, a2 in pairs:
        m = soft(poly_mask(img.size, tapered(a1, a2, 24, 19)), 0.6)
        layer(img, m, TROUS)
        light = m.transform(m.size, Image.AFFINE, (1, 0, -6, 0, 1, 0))
        b = np.array(m, dtype=int) - np.array(light, dtype=int)
        layer(img, Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'L'), (62, 58, 55, 255))
        layer(img, ring(m, 4), INK)
        # shoe
        sx, sy = a2
        sm = poly_mask(img.size, [(sx - 16, sy - 14), (sx + 12, sy - 14), (sx + 26, sy + 2),
                                 (sx + 24, sy + 12), (sx - 18, sy + 12)])
        layer(img, sm, SHOE)
        layer(img, ring(sm, 4), INK)
    return img


def torso_bottom():
    """stretch the last rows of your crop so the body can continue into legs"""
    a = art()[456:468, :, :].copy()
    out = Image.fromarray(a, 'RGBA').resize((a.shape[1], 26), Image.BILINEAR)
    o = np.array(out).astype(int)
    g = np.linspace(1.0, 0.82, o.shape[0])[:, None, None]
    o[..., :3] = (o[..., :3] * g).astype(int)
    return Image.fromarray(np.uint8(o), 'RGBA')


def jacket_hem(img, y):
    """his crop ends mid-torso; close it off with a hem so the legs can start"""
    m = bar(img.size, (134, y + 4, 310, y + 18), 6)
    layer(img, m, (74, 69, 65, 255))
    layer(img, ring(m, 3), INK)
    bm = bar(img.size, (196, y + 4, 226, y + 18), 4)
    layer(img, bm, (112, 96, 70, 255))
    return img

# ---------------------------------------------------------------- poses
def hero(pose='base', brow='flat', mouth='flat', hat=True, full=False, legs='stand'):
    """returns an RGBA image of the host in this pose"""
    A = art()
    W = 489
    top_h = GEO['torso_top'] + 40
    torso = torso_group(strip_arm=pose not in ('base',))
    if pose == 'base':
        torso = torso_group(strip_arm=False)
    ttop = GEO['torso_top']
    cont = torso_bottom() if full else None
    H = ttop + torso.size[1] + (54 + 140 if full else 0)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    img.alpha_composite(torso, (0, ttop))

    # ---- head block
    hd = head_group(bare=not hat)
    hx, hy = 0, 0
    tilt = 0.0
    if pose == 'think':
        tilt, hx, hy = -3, 4, 10
    elif pose == 'worry':
        tilt, hy = 4, 8
    elif pose in ('lean', 'sneak'):
        tilt, hx = 7, 12
    elif pose == 'proud':
        hy = -8
    if pose == 'base':
        head = draw_face(hd, brow, mouth)
        img.alpha_composite(head, (hx, hy))
    else:
        head = draw_face(hd, brow, mouth)
        if tilt:
            head = head.rotate(tilt, Image.BICUBIC, expand=False, center=(200, 300))
        img.alpha_composite(head, (hx, hy))

    # ---- arms: drawn sleeves + your glove hand
    hand, (hox, hoy), wrist = hand_sprite()
    if pose == 'base':
        pass                                    # your own arm stays as drawn
    else:
        if pose in ('explain',):                # shrug, both hands up
            build_arm(img, GEO['shoulder_r'], (400, 322))
            r, piv = rot_about(hand, -26, wrist)
            img.alpha_composite(r, (372 - piv[0], 300 - piv[1]))
            hL, _, wristL = hand_sprite(mirror=True)
            build_arm(img, GEO['shoulder_l'], (108, 322), w0=34)
            r, piv = rot_about(hL, 26, wristL)
            img.alpha_composite(r, (112 - piv[0], 300 - piv[1]))
        elif pose in ('down', 'walk', 'point', 'think', 'worry', 'hatoff', 'sneak', 'lean', 'proud'):
            if pose == 'hatoff':
                build_arm(img, GEO['shoulder_r'], (344, 400), w0=36, w1=27)
                r, piv = rot_about(hand, -74, wrist)
                img.alpha_composite(r, (348 - piv[0], 396 - piv[1]))
            elif pose == 'point':
                build_arm(img, GEO['shoulder_r'], (406, 344), w0=36, w1=28)
                r, piv = rot_about(hand, -34, wrist)
                img.alpha_composite(r, (406 - piv[0], 340 - piv[1]))
            elif pose in ('lean', 'sneak'):
                build_arm(img, GEO['shoulder_r'], (418, 424))
                r, piv = rot_about(hand, -22, wrist)
                img.alpha_composite(r, (416 - piv[0], 420 - piv[1]))
            else:
                build_arm(img, GEO['shoulder_r'], (404, 440))
                r, piv = rot_about(hand, -18, wrist)
                img.alpha_composite(r, (404 - piv[0], 434 - piv[1]))
            if pose in ('down', 'walk', 'hatoff', 'sneak'):
                # his other arm already sits low in your art - keep it
                pass
        if pose == 'hatoff':
            hs, (lx, ly) = hat_sprite()
            hs = hs.resize((int(hs.width * .50), int(hs.height * .50)), Image.LANCZOS).rotate(-10, expand=True)
            img.alpha_composite(hs, (226, 386))
    hip = ttop + torso.size[1]
    if full:
        img.alpha_composite(cont, (0, hip))
        img = jacket_hem(img, hip + 20)
        img = build_legs(img, legs, hip=hip + 30)
    return img


POSES = [
    ('base-flat', dict(pose='base', brow='flat', mouth='flat')),
    ('base-talk', dict(pose='base', brow='flat', mouth='talk')),
    ('base-smirk', dict(pose='base', brow='smirk', mouth='smirk')),
    ('base-angry', dict(pose='base', brow='angry', mouth='grim')),
    ('explain', dict(pose='explain', brow='raise', mouth='talk')),
    ('worry', dict(pose='worry', brow='worry', mouth='worry')),
    ('think', dict(pose='think', brow='raise', mouth='small')),
    ('point', dict(pose='point', brow='flat', mouth='flat')),
    ('down', dict(pose='down', brow='flat', mouth='flat')),
    ('hatoff', dict(pose='hatoff', brow='sad', mouth='flat', hat=False)),
    ('lean', dict(pose='lean', brow='smirk', mouth='smirk')),
    ('sneak', dict(pose='sneak', brow='worry', mouth='small')),
    ('full-stand', dict(pose='down', brow='flat', mouth='flat', full=True, legs='stand')),
    ('full-walk', dict(pose='down', brow='flat', mouth='flat', full=True, legs='walk')),
    ('full-walk2', dict(pose='down', brow='flat', mouth='talk', full=True, legs='walk2')),
    ('sneak-full', dict(pose='sneak', brow='worry', mouth='small', full=True, legs='walk')),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []
    for name, kw in POSES:
        im = hero(**kw)
        im.save(os.path.join(OUT, f'hero-{name}.png'))
        paper_edge(im).save(os.path.join(OUT, f'hero-{name}-edge.png'))
        made.append((name, im))
    cell_w, cell_h = 520, 620
    cols = 6
    rows = (len(made) + cols - 1) // cols
    sheet = Image.new('RGB', (cell_w * cols, cell_h * rows), (10, 11, 13))
    d = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(made):
        r, c = divmod(i, cols)
        on_set = i % 2 == 1 and i < 6
        bg = Image.new('RGB', (cell_w, cell_h), (24, 26, 30) if on_set else (10, 11, 13))
        if on_set:
            bg = Image.open(os.path.join(ROOT, 'projects', '2026-12-cartoon-style-demo',
                                         'edit', 'assets', 'sets', 'office.jpg')).resize((cell_w, cell_h)).convert('RGB')
        shown = paper_edge(silhouette(im)) if on_set else im
        sc = min(cell_w * .92 / shown.width, cell_h * .88 / shown.height)
        im2 = shown.resize((int(shown.width * sc), int(shown.height * sc)), Image.LANCZOS)
        bg.paste(im2, (int(cell_w / 2 - im2.width / 2), int(cell_h * .93 - im2.height)), im2)
        d.text((c * cell_w + 14, r * cell_h + 10), name, fill=(242, 233, 208))
        sheet.paste(bg, (c * cell_w, r * cell_h))
    sheet.save(os.path.join(ROOT, 'brand', 'characters', 'hero-sheet.jpg'), quality=88)
    print('sprites:', len(made), '->', OUT)
    print('sheet:', os.path.join(ROOT, 'brand', 'characters', 'hero-sheet.jpg'))


if __name__ == '__main__':
    main()
