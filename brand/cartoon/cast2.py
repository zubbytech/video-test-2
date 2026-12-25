"""
cast2.py - the rest of the people, redrawn to match the owner's host.

Same soft side shading, same warm dark outline (#3A3431), same muted palette as his
drawing. Flat bright shapes and cream outlines are retired - see brand/CARTOON-STYLE.md.

Run:  python3 brand/cartoon/cast2.py     -> writes sprites + brand/characters/cast-sheet.jpg
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from hero import (layer, ring, soft, poly_mask, ell_mask, bar, stroke, tapered,
                  maxfilter, PAPER, INK, SHOE, TROUS)

FONT = os.path.join(os.path.dirname(__file__), '..', '..', 'brand',
                    'fonts', 'schibsted-grotesk', 'schibsted-grotesk-latin-wght-normal.woff2')
# Pillow cannot read woff2; fonttools converts it once, see make_fonts() below
TTF = '/tmp/schibsted.ttf'

W, H = 300, 430            # sprite canvas: waist-up figures are cropped by the shot


def make_fonts():
    """woff2 -> ttf so Pillow can draw lettering (fonttools is a pure-python install)"""
    if os.path.exists(TTF):
        return True
    try:
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
        f = TTFont(FONT)
        try:
            instantiateVariableFont(f, {'wght': 800})
        except Exception:
            pass
        f.save(TTF)
        return True
    except Exception as e:
        print('font fallback (DejaVu):', e)
        return False


def font(px):
    try:
        return ImageFont.truetype(TTF, px)
    except Exception:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', px)


def shade(img, mask, colour=(0, 0, 0, 46), dx=-9, dy=-9, blur=0):
    """soft side shading: the mask minus an up-left copy of itself"""
    a = np.array(mask, dtype=int)
    b = np.array(mask.transform(mask.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy)), dtype=int)
    m = Image.fromarray(np.clip(a - b, 0, 255).astype('uint8'), 'L')
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    layer(img, m, colour)


def body(img, x, top, bot, w_top, w_bot, fill, ow=6):
    pts = [(x - w_top, top), (x + w_top, top), (x + w_bot, bot), (x - w_bot, bot)]
    m = soft(poly_mask(img.size, pts), 0.7)
    layer(img, m, fill)
    shade(img, m)
    layer(img, ring(m, ow // 3), INK)
    return m


def limb(img, a, b, w, fill, ow=6):
    m = soft(stroke(img.size, [a, b], w), 0.6)
    layer(img, m, fill)
    shade(img, m)
    layer(img, ring(m, ow // 3), INK)
    return m


def head(img, cx, cy, rx, ry, skin, ow=6):
    m = soft(ell_mask(img.size, (cx - rx, cy - ry, cx + rx, cy + ry)), 0.7)
    layer(img, m, skin)
    a = np.array(m, dtype=int)
    b = np.array(m.transform(m.size, Image.AFFINE, (1, 0, 8, 0, 1, 7)), dtype=int)
    layer(img, Image.fromarray(np.clip(a - b, 0, 255).astype('uint8'), 'L'), (0, 0, 0, 40))
    layer(img, ring(m, ow // 3), INK)
    return m


BROWS = {
    'flat': ((-34, -14), (-2, -18)),
    'angry': ((-36, -22), (-4, -10)),
    'worry': ((-36, -12), (-4, -22)),
    'sad': ((-36, -20), (-4, -12)),
    'talk': ((-34, -18), (-2, -22)),
}
MOUTH = {
    'flat': ((-16, 26), (2, 24), (18, 26)),
    'talk': None,
    'worry': ((-14, 28), (2, 22), (18, 28)),
    'sad': ((-16, 30), (2, 22), (18, 30)),
    'angry': ((-14, 24), (2, 28), (18, 24)),
    'smirk': ((-14, 28), (2, 24), (18, 20)),
}


def face(img, cx, cy, s, mood='flat', talk=False, eyes='dots'):
    """eyes are short dark lids like the host's; expression lives in brows and mouth"""
    er = 4.4 * s
    for dx in (-11 * s, 11 * s):
        if eyes == 'dots':
            m = ell_mask(img.size, (cx + dx - er, cy - er * .8, cx + dx + er, cy + er * 1.1))
        else:                                     # hollow eyes for the dark figure
            m = ell_mask(img.size, (cx + dx - er, cy - er, cx + dx + er, cy + er))
        layer(img, m, INK if eyes != 'hollow' else PAPER)
    bx, by = cx - 20 * s, cy - 17 * s
    p0, p1 = BROWS.get(mood, BROWS['flat'])
    m = stroke(img.size, [(bx + p0[0] * s, by + p0[1] * s), (bx + p1[0] * s, by + p1[1] * s)], 5 * s)
    layer(img, maxfilter(m, 1), INK)
    mp = MOUTH.get(mood, MOUTH['flat'])
    if mp is None or talk:
        m = ell_mask(img.size, (cx - 7 * s, cy + 18 * s, cx + 7 * s, cy + 30 * s))
        layer(img, m, (34, 30, 29, 255))
    else:
        m = stroke(img.size, [(cx + a * s, cy + b * s) for a, b in mp], 4.2 * s)
        layer(img, m, INK)


def legs(img, cx, top, n=2, spread=26, col=TROUS, stance='stand', ln=96):
    offs = [-spread * .55, spread * .55] if n == 2 else [0]
    if stance == 'walk':
        ends = [(cx - spread * 1.15, top + ln), (cx + spread * .95, top + ln - 6)]
    elif stance == 'crouch':
        ends = [(cx - spread * 1.3, top + ln * .7), (cx + spread * 1.1, top + ln * .7)]
    else:
        ends = [(cx + o * 1.05, top + ln) for o in offs]
    for sx, ex in zip([cx + o for o in offs], ends):
        exx, exy = ex
        limb(img, (sx, top - 6), ex, 26, col)
        sm = poly_mask(img.size, [(exx - 20, exy - 13), (exx + 14, exy - 13),
                                  (exx + 28, exy + 1), (exx + 26, exy + 11), (exx - 21, exy + 11)])
        layer(img, sm, SHOE)
        layer(img, ring(sm, 2), INK)


# ------------------------------------------------------------------ hats
def cap(img, cx, cy, col, band=None, brim=None):
    m = poly_mask(img.size, [(cx - 42, cy - 2), (cx - 38, cy - 26), (cx + 34, cy - 28),
                             (cx + 42, cy - 2)])
    layer(img, m, col)
    shade(img, m)
    layer(img, ring(m, 2), INK)
    bm = poly_mask(img.size, [(cx - 44, cy - 2), (cx + 46, cy - 4), (cx + 52, cy + 6), (cx - 42, cy + 8)])
    layer(img, bm, brim or col)
    layer(img, ring(bm, 2), INK)
    if band:
        layer(img, poly_mask(img.size, [(cx - 42, cy - 12), (cx + 44, cy - 14),
                                        (cx + 45, cy - 4), (cx - 43, cy - 2)]), band)


def brimhat(img, cx, cy, col, crown=26):
    cm = poly_mask(img.size, [(cx - 26, cy - crown), (cx - 20, cy - crown - 18),
                              (cx + 20, cy - crown - 18), (cx + 26, cy - crown)])
    layer(img, cm, col)
    shade(img, cm)
    layer(img, ring(cm, 2), INK)
    bm = ell_mask(img.size, (cx - 56, cy - crown - 4, cx + 56, cy - crown + 22))
    layer(img, bm, col)
    shade(img, bm)
    layer(img, ring(bm, 2), INK)


def cowboy(img, cx, cy, col):
    cm = poly_mask(img.size, [(cx - 24, cy - 22), (cx - 18, cy - 44), (cx + 18, cy - 44), (cx + 24, cy - 22)])
    layer(img, cm, col)
    shade(img, cm)
    layer(img, ring(cm, 2), INK)
    bm = poly_mask(img.size, [(cx - 62, cy - 20), (cx - 30, cy - 24), (cx + 30, cy - 24), (cx + 62, cy - 20),
                              (cx + 58, cy - 10), (cx - 58, cy - 10)])
    layer(img, bm, col)
    shade(img, bm)
    layer(img, ring(bm, 2), INK)


def hair(img, cx, cy, col, style='short'):
    """drawn after the head, so it sits on the crown and frames the face"""
    if style == 'short':
        m = poly_mask(img.size, [(cx - 42, cy - 34), (cx - 38, cy - 56), (cx - 18, cy - 64), (cx + 18, cy - 64),
                                 (cx + 38, cy - 56), (cx + 42, cy - 34), (cx + 30, cy - 42), (cx + 8, cy - 34),
                                 (cx - 10, cy - 34), (cx - 30, cy - 42)])
    elif style == 'bald':
        m = poly_mask(img.size, [(cx - 30, cy - 42), (cx - 12, cy - 52), (cx + 12, cy - 52), (cx + 30, cy - 42),
                                 (cx + 18, cy - 47), (cx - 18, cy - 47)])
    else:                                   # long, for a woman
        m = poly_mask(img.size, [(cx - 54, cy + 42), (cx - 52, cy - 40), (cx - 20, cy - 66), (cx + 20, cy - 66),
                                 (cx + 52, cy - 40), (cx + 54, cy + 42), (cx + 34, cy + 30), (cx + 40, cy - 34),
                                 (cx + 6, cy - 40), (cx - 6, cy - 40), (cx - 40, cy - 34), (cx - 34, cy + 30)])
    layer(img, m, col)
    shade(img, m)
    layer(img, ring(m, 2), INK)


def star(img, cx, cy, r, col):
    pts = []
    for i in range(10):
        a = np.pi * (i / 5 - .5)
        rr = r if i % 2 == 0 else r * .45
        pts.append((cx + np.cos(a) * rr, cy + np.sin(a) * rr))
    m = soft(poly_mask(img.size, pts), 0.6)
    layer(img, m, col)
    layer(img, ring(m, 1.5), INK)


def patch(img, cx, cy, col, txt=None):
    m = poly_mask(img.size, [(cx - 16, cy - 16), (cx + 16, cy - 16), (cx + 16, cy + 8), (cx, cy + 18), (cx - 16, cy + 8)])
    layer(img, m, col)
    layer(img, ring(m, 1.5), INK)
    if txt:
        d = ImageDraw.Draw(img)
        f = font(13)
        d.text((cx, cy - 4), txt, font=f, fill=(242, 233, 208, 255), anchor='mm')


# ------------------------------------------------------------------ people
SKIN = {'light': (228, 201, 168, 255), 'mid': (192, 138, 94, 255), 'deep': (138, 92, 59, 255)}
HAIRC = {'dark': (46, 40, 38, 255), 'brown': (110, 90, 68, 255), 'grey': (150, 146, 140, 255),
         'blond': (196, 168, 116, 255)}

PEOPLE = {
    # key: coat, trousers, hat kind, hat colour, skin, hair, detail
    'fbi':      dict(coat=(60, 78, 99, 255),  tr=(46, 55, 66, 255),  hat='cap',    hc=(44, 58, 76, 255), skin='light', hair='dark',  tag='FBI'),
    'ranger':   dict(coat=(85, 112, 79, 255), tr=(62, 72, 58, 255),  hat='brim',   hc=(70, 96, 63, 255), skin='light', hair='brown', badge=(217, 178, 76, 255)),
    'trooper':  dict(coat=(74, 92, 112, 255), tr=(52, 62, 74, 255),  hat='brim',   hc=(56, 70, 86, 255), skin='mid',   hair='dark',  badge=(217, 178, 76, 255)),
    'sheriff':  dict(coat=(151, 132, 95, 255), tr=(94, 84, 66, 255), hat='cowboy', hc=(126, 106, 74, 255), skin='deep', hair='dark', badge=(217, 178, 76, 255)),
    'cop':      dict(coat=(62, 85, 112, 255),  tr=(44, 58, 76, 255), hat='cap',    hc=(40, 54, 70, 255), skin='deep',  hair='dark',  badge=(217, 178, 76, 255)),
    'wilmer':   dict(coat=(111, 106, 82, 255), tr=(74, 78, 85, 255), hat=None,     hc=None, skin='light', hair='brown', scruff=True),
    'woman_t':  dict(coat=(78, 122, 120, 255), tr=(60, 66, 70, 255), hat=None,     hc=None, skin='light', hair='dark',  hstyle='long'),
    'man_a':    dict(coat=(165, 121, 63, 255), tr=(66, 70, 78, 255), hat=None,     hc=None, skin='mid',   hair='dark'),
    'man_r':    dict(coat=(122, 96, 138, 255), tr=(60, 64, 72, 255), hat=None,     hc=None, skin='light', hair='blond'),
    'witness':  dict(coat=(122, 116, 106, 255), tr=(70, 68, 66, 255), hat=None,    hc=None, skin='mid',   hair='grey'),
    'shadow':   dict(dark=True),
    # victims and witnesses: calm civilian colours from the host's palette
    'man_b':    dict(coat=(108, 118, 96, 255),  tr=(66, 68, 72, 255),  hat=None, hc=None, skin='light', hair='brown'),
    'man_g':    dict(coat=(140, 128, 108, 255), tr=(72, 70, 68, 255),  hat=None, hc=None, skin='mid',   hair='dark'),
    'woman_b':  dict(coat=(176, 122, 96, 255),  tr=(64, 62, 66, 255),  hat=None, hc=None, skin='light', hair='blond', hstyle='long'),
    'woman_c':  dict(coat=(124, 106, 140, 255), tr=(62, 64, 70, 255),  hat=None, hc=None, skin='deep',  hair='dark',  hstyle='long'),
}


def person(kind, mood='flat', pose='stand', arms='down', talk=False, h=1.0):
    cfg = PEOPLE[kind]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if cfg.get('dark'):
        col = (26, 25, 25, 255)
        legs(img, W // 2, 296, col=(20, 20, 20, 255), stance=pose)
        body(img, W // 2, 150, 300, 52, 44, col)
        limb(img, (W // 2 - 44, 178), (W // 2 - 62, 262), 22, col)
        limb(img, (W // 2 + 44, 178), (W // 2 + 62, 262), 22, col)
        head(img, W // 2, 108, 46, 52, col)
        face(img, W // 2, 108, 1.0, mood='flat', eyes='hollow')
        return img
    coat, tr = cfg['coat'], cfg['tr']
    skin, hairc = SKIN[cfg['skin']], HAIRC[cfg['hair']]
    cx = W // 2
    legs(img, cx, 300, col=tr, stance=pose)
    body(img, cx, 152, 304, 56, 46, coat)
    # shirt + tie or collar
    layer(img, poly_mask(img.size, [(cx - 15, 152), (cx + 15, 152), (cx + 12, 214), (cx - 12, 214)]), (232, 207, 168, 255))
    if cfg.get('tag'):
        patch(img, cx - 34, 190, (40, 52, 68, 255), 'FBI')
    if cfg.get('badge'):
        star(img, cx + 32, 192, 14, cfg['badge'])
    if cfg.get('scruff'):
        m = poly_mask(img.size, [(cx - 40, 128), (cx - 34, 152), (cx, 162), (cx + 34, 152), (cx + 40, 128),
                                 (cx + 26, 140), (cx - 26, 140)])
        layer(img, m, hairc)
        layer(img, ring(m, 1.5), INK)
    head(img, cx, 108, 46, 52, skin)
    if cfg['hat'] is None:
        hair(img, cx, 108, hairc, cfg.get('hstyle', 'short'))
    face(img, cx, 108, 1.0, mood=mood, talk=talk)
    if cfg['hat'] == 'cap':
        cap(img, cx, 74, cfg['hc'], band=(34, 44, 58, 255), brim=(34, 44, 58, 255))
    elif cfg['hat'] == 'brim':
        brimhat(img, cx, 78, cfg['hc'])
    elif cfg['hat'] == 'cowboy':
        cowboy(img, cx, 78, cfg['hc'])
    # arms
    hy = 262 if arms == 'down' else (196 if arms == 'chest' else 150)
    for sgn in (-1, 1):
        if arms == 'up':
            limb(img, (cx + sgn * 48, 176), (cx + sgn * 78, 120), 24, coat)
            hand(img, cx + sgn * 82, 112, skin)
        elif arms == 'chest':
            limb(img, (cx + sgn * 48, 178), (cx + sgn * 22, 232), 24, coat)
            hand(img, cx + sgn * 18, 238, skin)
        elif arms == 'point':
            limb(img, (cx + sgn * 48, 178), (cx + sgn * 96, 196), 24, coat)
            hand(img, cx + sgn * 102, 198, skin)
        else:
            limb(img, (cx + sgn * 48, 178), (cx + sgn * 60, hy), 24, coat)
            hand(img, cx + sgn * 62, hy + 8, skin)
    if h != 1.0:
        img = img.resize((int(W * h), int(H * h)), Image.LANCZOS)
    return img


def hand(img, x, y, skin):
    m = ell_mask(img.size, (x - 13, y - 13, x + 13, y + 15))
    layer(img, m, skin)
    shade(img, m)
    layer(img, ring(m, 2), INK)


LIST = ['fbi', 'ranger', 'trooper', 'sheriff', 'cop', 'wilmer', 'woman_t', 'man_a', 'man_r',
        'witness', 'shadow', 'man_b', 'man_g', 'woman_b', 'woman_c']
OUTD = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'characters', 'cast-sprites'))


def main():
    os.makedirs(OUTD, exist_ok=True)
    make_fonts()
    made = []
    for k in LIST:
        for pose, arms, mood in [('stand', 'down', 'flat'), ('walk', 'down', 'flat'),
                                 ('stand', 'up', 'worry'), ('stand', 'chest', 'angry')]:
            n = f'{k}-{pose}-{arms}-{mood}'
            im = person(k, mood=mood, pose=pose, arms=arms)
            im.save(os.path.join(OUTD, n + '.png'))
            made.append((n, im))
    cw, ch = 260, 300
    cols = 8
    rows = (len(made) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * cols, ch * rows), (10, 11, 13))
    d = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(made):
        r, c = divmod(i, cols)
        bg = Image.new('RGB', (cw, ch), (12, 13, 15) if i % 2 else (32, 36, 42))
        sc = min((cw - 14) / im.width, (ch - 34) / im.height)
        im2 = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        bg.paste(im2, (int(cw / 2 - im2.width / 2), ch - im2.height - 4), im2)
        d.text((c * cw + 8, r * ch + 6), n, fill=(242, 233, 208))
        sheet.paste(bg, (c * cw, r * ch))
    sheet.save(os.path.join(os.path.dirname(OUTD), 'cast-sheet.jpg'), quality=88)
    print('cast sprites:', len(made))


if __name__ == '__main__':
    main()
