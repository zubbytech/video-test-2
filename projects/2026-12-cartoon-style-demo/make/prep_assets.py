"""One-time: copy the demo's sets, photos and props into edit2/assets, with the props and
sets nudged toward the host's muted palette (less saturation, a touch warmer).
Run: python3 brand/... make/prep_assets.py"""
import os, json, shutil
import numpy as np
from PIL import Image

B = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(B, '..', 'edit', 'assets')
DST = os.path.join(B, '..', 'edit2', 'assets')
SAT, WARM, VAL = 0.78, 6.0, 0.97


def tint(im, sat=SAT, warm=WARM, val=VAL):
    a = np.array(im.convert('RGBA')).astype(np.float32)
    m = a[..., 3] > 8
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    a[..., 0] = np.where(m, lum + (r - lum) * sat + warm, r)
    a[..., 1] = np.where(m, lum + (g - lum) * sat + warm * .4, g)
    a[..., 2] = np.where(m, lum + (b - lum) * sat - warm * .5, b)
    a[..., :3] = np.where(m[..., None], a[..., :3] * val, a[..., :3])
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)), 'RGBA')


os.makedirs(DST + '/sprites', exist_ok=True)
for sub in ('sets', 'photos'):
    os.makedirs(f'{DST}/{sub}', exist_ok=True)
    for f in os.listdir(f'{SRC}/{sub}'):
        im = Image.open(f'{SRC}/{sub}/{f}')
        if f.endswith('.jpg'):
            im.convert('RGB').save(f'{DST}/{sub}/{f}', quality=90)
        else:
            shutil.copy(f'{SRC}/{sub}/{f}', f'{DST}/{sub}/{f}')
n = 0
for f in sorted(os.listdir(SRC + '/sprites')):
    if not f.endswith('.png'):
        continue
    tint(Image.open(SRC + '/sprites/' + f)).save(DST + '/sprites/' + f)
    n += 1
shutil.copy(SRC + '/sprites.json', DST + '/sprites.json')
os.makedirs(DST + '/fonts', exist_ok=True)
for f in ('/tmp/schibsted.ttf',):
    if os.path.exists(f):
        shutil.copy(f, DST + '/fonts/schibsted-800.ttf')
# sets: same mute, saved as jpg
for f in os.listdir(DST + '/sets'):
    im = Image.open(DST + '/sets/' + f).convert('RGB')
    tint(im).convert('RGB').save(DST + '/sets/' + f, quality=90)
print('props', n, '->', DST)
