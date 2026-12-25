"""Films a list of moments from build2.py into one contact sheet, so you can look at the
style without waiting for a whole render.  Run: python3 preview.py 4 12.5 27 ...  name"""
import sys, os
B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B)
sys.path.insert(0, B + '/../../../brand/cartoon')
import build2 as BD
from stage import draw_shot
from PIL import Image, ImageDraw

S = sorted(BD.F.shots, key=lambda x: x.t)
END = BD.END
times = [float(a) for a in sys.argv[1:-1]] or [2.0, 6.0, 10.0]
tag = sys.argv[-1] if not sys.argv[-1].replace('.', '').isdigit() else 'prev'
cols = min(4, len(times))
rows = (len(times) + cols - 1) // cols
CW, CH = 640, 360
sheet = Image.new('RGB', (CW * cols, CH * rows), (0, 0, 0))
for i, t in enumerate(times):
    s = max([x for x in S if x.t <= t + 1e-6] or [S[0]], key=lambda x: x.t)
    nxt = next((x.t for x in S if x.t > s.t), END)
    im = draw_shot(s, min(t, nxt - .001), nxt, BD.F.sp, (CW * 2, CH * 2)).resize((CW, CH), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.text((10, 8), f'{t:.2f}s  shot@{s.t:.2f}', fill=(255, 210, 120))
    r, c = divmod(i, cols)
    sheet.paste(im, (c * CW, r * CH))
out = f'/tmp/prev-{tag}.jpg'
sheet.save(out, quality=88)
print('wrote', out, len(times), 'frames')
