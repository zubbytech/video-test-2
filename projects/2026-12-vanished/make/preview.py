"""Fast QA: draw chosen moments of build.py into a contact sheet."""
import sys
sys.path.insert(0, '.')
import build as BD
BD.board()
from stage import draw_shot
from PIL import Image, ImageDraw
S = sorted(BD.F.shots, key=lambda x: x.t)
times = [float(x) for x in sys.argv[1:-1]]
tag = sys.argv[-1]
cols = 4
tiles = []
for t in times:
    s = max([x for x in S if x.t <= t + 1e-6] or [S[0]], key=lambda x: x.t)
    nxt = next((x.t for x in S if x.t > s.t), BD.END)
    im = draw_shot(s, min(t, nxt - .001), nxt, BD.F.sp, (1920, 1080)).resize((470, 264))
    tiles.append((t, im))
rows = (len(tiles) + cols - 1) // cols
sh = Image.new('RGB', (cols * 474, rows * 288), (0, 0, 0))
d = ImageDraw.Draw(sh)
for i, (t, im) in enumerate(tiles):
    x, y = (i % cols) * 474, (i // cols) * 288
    sh.paste(im, (x, y + 18))
    d.text((x + 6, y + 3), f'{t:.1f}', fill=(255, 200, 120))
sh.save(f'/tmp/prev-{tag}.jpg', quality=86)
print('wrote', f'/tmp/prev-{tag}.jpg', len(tiles), 'frames')
