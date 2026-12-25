"""
stage.py - the cartoon-style renderer. Replaces kit.py.

Why: kit.py turned shots into HTML and needed a browser to film them. The browser can no
longer be installed in this sandbox, so this file draws the same shots directly with
Pillow and pipes frames to ffmpeg. Same commands as before:

    F = Film('/path/to/edit')
    F.place('office', 'office')            # a set from assets/sets
    s = F.shot(12.0, 'office', (1, 1.04))  # start time, background, slow zoom
    s.put(F.host('hip', 'talk', 'raise'), 960, 640, 2.1, anim='pop', t=None)
    s.text('Not any more.', 960, 400, 200, CREAM, t=13.2, anim='pop', align='center', w=1920)
    F.build(end, 'assets/audio/mix.m4a', '/tmp/out.mp4', ffmpeg='/path/to/ffmpeg')

Times are seconds on the film clock. A shot runs until the next shot starts.
See brand/CARTOON-STYLE.md for the look, and brand/cartoon/hero.py for the host.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

STAGE = (1920, 1080)
FR = 30
INK = '#101113'
CREAM = '#F2E9D0'
PAPER = '#FBF6E6'
RED = '#E2553D'
PINK = '#FF93BE'
GREY = '#9C9789'
DARK = '#24262A'
HERE = os.path.dirname(os.path.abspath(__file__))
TTF = os.path.join(HERE, '..', 'build', 'schibsted-800.ttf')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

# anchor conventions. Every sprite is placed so that its anchor point lands on the
# (x, y) of the shot, at scale k. "uspp" = stage units per sprite pixel.
# upp = stage units per sprite pixel. anchor (ax, ay) is in sprite pixels.
FAMILY = {
    'host': dict(upp=0.963, ax=200, ay=300),      # hero: head-centre x, shoulder line y
    'cast': dict(upp=1.426, ax=150, ay=152),      # cast: centre x, shoulder line y
}
ROLES = {
    'fbi': 'cast-fbi', 'ranger': 'cast-ranger', 'trooper': 'cast-trooper', 'sheriff': 'cast-sheriff',
    'cop': 'cast-cop', 'wilmer': 'cast-wilmer', 'shadow': 'cast-shadow', 'witness': 'cast-witness',
    'woman_t': 'cast-woman_t', 'man_a': 'cast-man_a', 'man_r': 'cast-man_r',
}
# old pose names -> new sprite names (hero)
HOST_POSE = {
    ('open', True): 'base-flat', ('fwd', True): 'base-flat', ('hip', True): 'down', ('down', True): 'down',
    ('chin', True): 'think', ('point', True): 'point', ('wave', True): 'point', ('hold', True): 'point',
    ('up', True): 'explain', ('walk', True): 'down', ('hold', False): 'hatoff',
}
CAST_POSE = {   # (kind, pose, arms)
    'down': ('stand', 'down'), 'hip': ('stand', 'down'), 'fwd': ('stand', 'down'), 'chin': ('stand', 'chest'),
    'pull': ('stand', 'chest'), 'walk1': ('walk', 'down'), 'walk2': ('walk', 'down'), 'run': ('walk', 'down'),
    'up': ('stand', 'up'), 'point': ('stand', 'point'),
}
CAST_MOOD = {'flat': 'flat', 'talk': 'flat', 'smile': 'smirk', 'smirk': 'smirk', 'grit': 'angry',
             'angry': 'angry', 'oh': 'worry', 'worry': 'worry', 'sad': 'sad', 'shut': 'worry'}


def _ease(name, p):
    p = min(1.0, max(0.0, p))
    if name in ('none', None):
        return p
    if name.startswith('power2'):
        return 1 - (1 - p) ** 2
    if name.startswith('power3'):
        return 1 - (1 - p) ** 3
    if name.startswith('power1.inOut') or name == 'power1.inOut':
        return p * p * (3 - 2 * p)
    if name.startswith('back.out'):
        c = float(name[name.index('(') + 1:-1]) if '(' in name else 1.6
        c3 = c + 1
        return 1 + c3 * (p - 1) ** 3 + c * (p - 1) ** 2
    return p


class Sprites:
    """sprite files, their anchor point and their size in stage units"""

    def __init__(self, assets):
        self.assets = assets
        self.meta = {}
        self.cache = {}

    def register(self, name, path, ox, oy, ppu):
        self.meta[name] = (path, ox, oy, ppu)

    def load(self, name, k, us=1.0):
        """size a sprite for this shot. zoom (us) is continuous, so it is applied after
        the cache - caching it would keep thousands of full-size copies in memory."""
        key = (name, round(k, 4))
        if key not in self.cache:
            path, ax, ay, upp = self.meta[name]
            im = Image.open(path).convert('RGBA')
            sc = upp * k
            if len(self.cache) > 900:
                self.cache.clear()
            self.cache[key] = (im, (ax, ay), sc)
        im, (ax, ay), sc = self.cache[key]
        if us != 1.0:
            sc = sc * us
        w, h = max(1, int(round(im.width * sc))), max(1, int(round(im.height * sc)))
        return (im.resize((w, h), Image.BILINEAR) if abs(sc - 1.0) > .001 else im), (ax * sc, ay * sc)


class Layer:
    def __init__(self, kind, **kw):
        self.kind = kind
        self.t = kw.get('t')                 # appears at (absolute), None = shot start
        self.until = kw.get('until')         # disappears at (absolute)
        for a in ('t', 'until'):
            v = getattr(self, a)
            if isinstance(v, str):
                raise TypeError(f'layer {self.kind} has {a}={v!r} - a string where a time was expected')
        self.anim = kw.get('anim', 'cut')
        self.x = kw.get('x', 0)
        self.y = kw.get('y', 0)
        self.k = kw.get('k', 1)
        self.rot = kw.get('rot', 0)
        self.flip = kw.get('flip', False)
        self.top = kw.get('top', False)
        self.move = kw.get('move') or []     # [(t0, dur, dx, dy, ease)]
        self.wob = kw.get('wob')
        self.clip = kw.get('clip')
        self.__dict__.update({k: v for k, v in kw.items() if k not in self.__dict__})


def state(L, t):
    """where a layer is at time t: (visible, dx, dy, scale, rot, alpha)"""
    t0 = L.t if L.t is not None else -1e9
    if t < t0 - 0.0005:
        return None
    if L.until and t >= L.until:
        return None
    dx = dy = 0.0
    sc = 1.0
    al = 1.0
    rot = L.rot
    a = L.anim
    p = (t - t0)
    if a == 'pop':
        q = _ease('back.out(1.6)', p / .27)
        sc, rot, al = q, L.rot + (1 - q) * -8, min(1, p / .04)
    elif a == 'stamp':
        q = _ease('power2', p / .1)
        sc, al = 2.4 - 1.4 * q, min(1, p / .03)
    elif a == 'drop':
        q = _ease('power2.out', p / .2)
        dy, al = -1100 * (1 - q), 1
    elif a == 'up':
        q = _ease('back.out(1.1)', p / .3)
        dy, al = 1100 * (1 - q), 1
    elif a in ('left', 'right', 'slide'):
        q = _ease('power3.out', p / .33)
        dx, al = (-1700 if a == 'left' else 1700) * (1 - q), 1
    elif a == 'peek':
        q = _ease('back.out(1.3)', p / .4)
        dx, al = -430 * (1 - q), 1
    elif a == 'fade':
        al = min(1, p / .12)
        rot = L.rot
    elif a == 'snap':
        q = _ease('power2.out', p / .14)
        sc = 0.965 + .035 * q
        al = 1
    else:                                     # cut
        al = 1
    for mv in L.move:
        mt, md, mx, my = mv[:4]
        me = mv[4] if len(mv) > 4 else None
        m0 = mt if mt is not None else t0
        if t >= m0:
            q = _ease(me or 'none', (t - m0) / max(.001, md))
            dx += mx * q
            dy += my * q
    if L.wob:
        wt, wd = L.wob
        if t0 <= wt <= t:
            n = int((t - wt) / .12)
            rot += (2.5 if n % 2 else -2.5) * (1 if n * .12 + wt < t else 0)
    return dx, dy, sc, rot, al


SFX = {'pop': ('pop', 0), 'up': ('swish', -4), 'left': ('swish', -2), 'right': ('swish', -2),
       'peek': ('swish', -2), 'drop': ('thud', 0), 'stamp': ('stamp', 0)}


class Shot:
    def __init__(self, film, t, bg='ink', zoom=None, ease='none'):
        self.f = film
        self.t = t
        self.bg = bg
        self.zoom = zoom
        self.ease = ease
        self.layers = []
        self.dimfx = None
        self.shakefx = None
        self.quiet = False

    def add(self, L):
        self.layers.append(L)
        return L

    def put(self, name, x, y, k=1, t=None, anim='cut', flip=False, top=False, until=None,
            move=None, wob=None, clip=None, rot=0, clipr=None, snd=None, **kw):
        self.click(anim, t, snd)
        return self.add(Layer('img', name=name, x=x, y=y, k=k, t=t, anim=anim, flip=flip,
                              top=top, until=until, move=move, wob=wob, clip=clip, rot=rot, clipr=clipr))

    def click(self, anim, t, snd=None):
        """keep the sound cue list in step with what appears on screen"""
        tt = t if t is not None else self.t
        if snd:
            self.f.snd(snd, tt)
        elif anim in SFX:
            self.f.snd(SFX[anim][0], tt + (.18 if anim == 'drop' else .06 if anim == 'stamp' else 0), SFX[anim][1])

    def host(self, p='open', m='talk', b='raise', hat=True, **kw):
        return self.put(self.f.host(p, m, b, hat), self.f.hx, self.f.hy, self.f.hk, **kw)

    def swap(self, seq, x, y, k, top=False, flip=False):
        for j, (t, n) in enumerate(seq):
            self.put(n, x, y, k, t=t, anim='cut' if j == 0 else 'snap', flip=flip, top=top,
                     until=seq[j + 1][0] if j + 1 < len(seq) else None)

    def walk(self, a, b, x, y, k, t0, t1, dx, flip=False, step=.15, top=False, dy=0):
        self.add(Layer('img', name=a, x=x, y=y, k=k, t=t0, anim='cut', flip=flip, top=top,
                       move=[(t0, t1 - t0, dx, dy, 'none')], alt=(t0, t1, step, b)))

    def text(self, txt, x, y, size=120, color=CREAM, t=None, anim='cut', w=1700, align='left',
             weight=850, top=True, lh=1.02, rot=0, snd=None, **kw):
        self.click(anim, t, snd)
        return self.add(Layer('text', txt=txt, x=x, y=y, size=size, color=color, t=t, anim=anim,
                              wbox=w, align=align, weight=weight, lh=lh, top=top, rot=rot, **kw))

    def tag(self, txt, x, y, size=56, t=None, anim='pop', rot=-2, color=INK, bg=PAPER, top=True, snd=None, **kw):
        self.click(anim, t, snd)
        return self.add(Layer('tag', txt=txt, x=x, y=y, size=size, t=t, anim=anim, rot=rot,
                              color=color, fill=bg, top=top))

    def stamp(self, txt, x, y, size=150, t=None, color=RED, rot=-8, top=True, snd=None, **kw):
        self.click(anim := 'stamp', t, snd)
        return self.add(Layer('stamp', txt=txt, x=x, y=y, size=size, t=t, anim='stamp', rot=rot,
                              color=color, top=top))

    def photo(self, name, x, y, w, h, t=None, anim='cut', cap=None, rot=0, pos='50% 40%', top=True, snd=None, **kw):
        return self.add(Layer('photo', name=name, x=x, y=y, wbox=w, hbox=h, t=t, anim=anim,
                              cap=cap, rot=rot, pos=pos, top=top))

    def src(self, txt, t=None, **kw):
        return self.add(Layer('srcline', txt=txt, t=t, anim='fade', top=True))

    def disc(self, color, x=960, y=560, r=430, t=None, anim='cut', **kw):
        return self.add(Layer('circle', fill=color, x=x, y=y, r=r, t=t, anim=anim, **kw))

    def rect(self, x, y, w, h, fill, t=None, anim='cut', top=False, r=0, **kw):
        return self.add(Layer('rect', x=x, y=y, wbox=w, hbox=h, fill=fill, t=t, anim=anim, top=top, r=r))

    def ring(self, color=RED, x=960, y=560, r=200, t=None, anim='cut', w=22, top=True, **kw):
        return self.add(Layer('ring', x=x, y=y, r=r, color=color, lw=w, t=t, anim=anim, top=top))

    def arrow(self, pts, color=RED, w=14, t=None, dur=0.3, dash=False, head=True, top=True, **kw):
        return self.add(Layer('path', pts=pts, color=color, lw=w, t=t, anim='draw', dur=dur,
                              dash=dash, head=head, top=top))

    def dim(self, t, blur=9, bright=.5, d=.18):
        self.dimfx = (t, blur, bright, d)

    def shake(self, t, a=26, d=.45):
        self.shakefx = (t, a, d)


class Film:
    def __init__(self, edit, hx=960, hy=640, hk=2.1):
        self.edit = edit
        self.shots = []
        self.sfx = []
        self.sets = set()
        self.sp = Sprites(os.path.join(edit, 'assets'))
        self.hx, self.hy, self.hk = hx, hy, hk
        self._load_registry()

    # ---- sprite registry
    def _load_registry(self):
        A = os.path.join(self.edit, 'assets') + os.sep
        import json
        for f in sorted(os.listdir(os.path.join(HERE, '..', 'characters', 'hero-sprites'))):
            if f.endswith('.png'):
                c = FAMILY['host']
                self.sp.meta['hero-' + f[5:-4]] = (os.path.join(HERE, '..', 'characters', 'hero-sprites', f),
                                                   c['ax'], c['ay'], c['upp'])
        for f in sorted(os.listdir(os.path.join(HERE, '..', 'characters', 'cast-sprites'))):
            if f.endswith('.png'):
                c = FAMILY['cast']
                self.sp.meta['cast-' + f[:-4]] = (os.path.join(HERE, '..', 'characters', 'cast-sprites', f),
                                                  c['ax'], c['ay'], c['upp'])
        M = json.load(open(A + 'sprites.json')) if os.path.exists(A + 'sprites.json') else {}
        for n, d in M.items():
            p = A + 'sprites/' + n + '.png'
            if not os.path.exists(p):
                continue
            phh = Image.open(p).size[1] / d['h']
            upp = d['w'] / Image.open(p).size[0]
            # props: the box top-left sits at (d[x], d[y]) units from the anchor
            self.sp.meta[n] = (p, -d['x'] / upp, -d['y'] / upp, upp)

    def host(self, p='open', m='talk', b='raise', hat=True, leg=None, **kw):
        if not hat:
            return 'hero-hatoff'
        if leg:
            return 'hero-full-walk' if leg in ('walk1', 'run') else 'hero-full-stand'
        q = HOST_POSE.get((p, True), 'base-flat')
        if q.startswith('base'):
            q = {'talk': 'base-talk', 'open': 'base-talk', 'oh': 'base-talk', 'grit': 'base-angry',
                 'angry': 'base-angry', 'smirk': 'base-smirk', 'smile': 'base-smirk',
                 'flat': 'base-flat', 'worry': 'base-flat'}.get(m, 'base-flat')
        return 'hero-' + q

    def who(self, kind, p='down', m='flat', b='flat', leg='stand', **kw):
        pose, arms = CAST_POSE.get(p, ('stand', 'down'))
        mood = CAST_MOOD.get(m, 'flat')
        n = f'cast-{kind}-{pose}-{arms}-{mood}'
        if n not in self.sp.meta:
            n = f'cast-{kind}-stand-down-{mood}'
        if n not in self.sp.meta:
            n = f'cast-{kind}-stand-down-flat'
        return n

    def thing(self, name, *a, **kw):
        import re, hashlib
        n = '-'.join([name] + [str(x).lower() for x in a])
        n = re.sub(r'[^a-z0-9-]+', '_', n)
        if len(n) > 48:
            n = n[:36] + hashlib.md5(n.encode()).hexdigest()[:6]
        if n in self.sp.meta:
            return n
        pre = [k for k in self.sp.meta if k.startswith(name)]
        return pre[0] if pre else name

    def place(self, name, svg=None):
        self.sets.add(name)
        return name

    def shot(self, t, bg='ink', zoom=None, ease='none'):
        s = Shot(self, t, bg, zoom, ease)
        self.shots.append(s)
        return s

    def snd(self, name, t, db=0):
        self.sfx.append((name, round(t, 3), db))

    # ---- render
    def render(self, end, out, ffmpeg, audio=None, fps=FR, size=STAGE, only=None):
        import subprocess
        os.makedirs(os.path.dirname(out), exist_ok=True)
        cmd = [ffmpeg, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
               f'{size[0]}x{size[1]}', '-r', str(fps), '-i', '-']
        if audio:
            cmd += ['-i', audio, '-c:a', 'aac', '-b:a', '192k', '-shortest']
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart', out]
        P = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        S = sorted(self.shots, key=lambda x: x.t)
        n = int(round(end * fps))
        for i in range(n):
            t = i / fps
            if only and not (only[0] <= t <= only[1]):
                continue
            s = max([x for x in S if x.t <= t + 1e-6] or [S[0]], key=lambda x: x.t)
            nxt = next((x.t for x in S if x.t > s.t), end)
            img = draw_shot(s, min(t, nxt - .001), nxt, self.sp, size)
            P.stdin.write(img.tobytes())
            if i % 300 == 0:
                print(' frame', i, 'of', n, flush=True)
        P.stdin.close()
        err = P.stderr.read().decode()
        P.wait()
        print('rendered', out, P.returncode, err[-400:] if P.returncode else '')
        return P.returncode == 0


def qcurve(a, b, c, n=26):
    """a quadratic curve as points, for dashed arcs"""
    return [( (1-t)**2*a[0] + 2*(1-t)*t*b[0] + t*t*c[0], (1-t)**2*a[1] + 2*(1-t)*t*b[1] + t*t*c[1])
            for t in [i / (n - 1) for i in range(n)]]


def pl(d):
    """the points of a simple M/L svg path"""
    import re
    n = [float(v) for v in re.findall(r'-?\d+\.?\d*', d)]
    return [(n[i], n[i + 1]) for i in range(0, len(n) - 1, 2)]


def _bg(film, s, size):
    W, H = size
    b = s.bg
    if b == 'ink' or b is None:
        return Image.new('RGBA', size, INK)
    if isinstance(b, tuple):                       # sunburst
        base = Image.new('RGBA', size, b[0])
        d = ImageDraw.Draw(base)
        import math
        cx, cy = W / 2, H / 2
        for i in range(18):
            a0 = i * math.pi / 9
            d.polygon([(cx, cy)] + [(cx + math.cos(a0 + k * .045) * 2400, cy + math.sin(a0 + k * .045) * 2400)
                                    for k in range(3)], fill=b[1])
        return base
    if b.startswith('#'):
        return Image.new('RGBA', size, b)
    p = os.path.join(film, 'assets', 'sets', b + '.jpg')
    return Image.open(p).convert('RGBA').resize(size, Image.LANCZOS)


def text_image(txt, size, color, weight=850, wbox=1700, align='left', lh=1.02, pad=40):
    try:
        f = ImageFont.truetype(TTF, size)
    except Exception:
        f = ImageFont.truetype(DEJAVU, size)
    lines = str(txt).split('\n')
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    ws = [d.textlength(l, font=f) for l in lines]
    w = int(max(ws)) + pad * 2
    hh = int(size * lh * len(lines)) + pad * 2
    track = -0.035 * size                       # the brand lettering is tight
    ws = [sum(d.textlength(ch, font=f) for ch in l) + track * (len(l) - 1) for l in lines]
    w = int(max(ws)) + pad * 2
    hh = int(size * lh * len(lines)) + pad * 2
    im = Image.new('RGBA', (w, hh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x0 = {'center': (w - ws[i]) / 2, 'right': w - pad - ws[i]}.get(align, pad)
        x = x0
        for ch in l:
            dr.text((x, pad + i * size * lh), ch, font=f, fill=color)
            x += d.textlength(ch, font=f) + track
    return im


def tag_image(txt, size, color, bg, rot=0):
    try:
        f = ImageFont.truetype(TTF, size)
    except Exception:
        f = ImageFont.truetype(DEJAVU, size)
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    w = int(sum(d.textlength(ch, font=f) for ch in txt) - .035 * size * len(txt)) + int(size * 1.0)
    h = int(size * 1.5)
    im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((10, 10, 10 + w, 10 + h), radius=int(size * .1), fill=bg)
    dr.text((10 + w / 2, 10 + h / 2), txt, font=f, fill=color, anchor='mm')
    return im


def stamp_image(txt, size, color):
    try:
        f = ImageFont.truetype(TTF, int(size * .9))
    except Exception:
        f = ImageFont.truetype(DEJAVU, int(size * .9))
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    w = int(sum(d.textlength(ch, font=f) for ch in txt) - .035 * size * len(txt)) + int(size * .8)
    h = int(size * 1.25)
    im = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((12, 12, 12 + w, 12 + h), radius=int(size * .12), fill=PAPER,
                         outline=color, width=max(4, int(size * .07)))
    dr.text((12 + w / 2, 12 + h / 2), txt, font=f, fill=color, anchor='mm')
    return im


_TC = {}


def draw_shot(s, t, tend, sp: Sprites, size):
    W, H = size
    zoom = 1.0
    if s.zoom:
        z0, z1 = s.zoom
        p = _ease(s.ease, (t - s.t) / max(.001, tend - s.t))
        zoom = z0 + (z1 - z0) * p
    base = _bg(s.f.edit, s, size)
    if zoom != 1.0:
        bw, bh = int(W * zoom), int(H * zoom)
        base = base.resize((bw, bh), Image.LANCZOS).crop(
            ((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
    order = sorted(s.layers, key=lambda L: (L.top, L.t if L.t is not None else -1))
    for L in order:
        st = state(L, t)
        if st is None:
            continue
        dx, dy, sc, rot, al = st
        if L.kind == 'img':
            name = L.name
            if getattr(L, 'alt', None):                  # walk cycle: flip between two sprites
                t0, t1, step, other = L.alt
                if t >= t0 and int((t - t0) / step) % 2:
                    name = other
            im, anchor = sp.load(name, L.k, zoom)
            if L.flip:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
                anchor = (im.width - anchor[0], anchor[1])
            if sc != 1.0:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
                anchor = (anchor[0] * sc, anchor[1] * sc)
            if abs(rot) > .2:
                im = im.rotate(-rot, Image.BICUBIC, expand=True)
            if al < 1:
                im = im.copy()
                im.putalpha(im.split()[3].point(lambda v: int(v * al)))
            if getattr(L, 'clipr', None):
                rx0, ry0, rx1, ry1 = L.clipr
                m = Image.new('L', im.size, 0)
                ImageDraw.Draw(m).rectangle((rx0 * zoom - anchor[0], ry0 * zoom - anchor[1],
                                             rx1 * zoom - anchor[0], ry1 * zoom - anchor[1]), fill=255)
                im = Image.composite(im, Image.new('RGBA', im.size, (0, 0, 0, 0)), m)
            if L.clip:
                cx, cy, r = L.clip
                m = Image.new('L', im.size, 0)
                ImageDraw.Draw(m).ellipse((cx - anchor[0] - r * zoom, cy - anchor[1] - r * zoom,
                                           cx - anchor[0] + r * zoom, cy - anchor[1] + r * zoom), fill=255)
                im = Image.composite(im, Image.new('RGBA', im.size, (0, 0, 0, 0)), m)
            base.alpha_composite(im, (int(L.x * zoom + dx - anchor[0] + (W * (zoom - 1) * -.5 * 0)),
                                      int(L.y * zoom + dy - anchor[1])))
            continue
        if L.kind in ('text', 'tag', 'stamp'):
            key = (L.kind, L.txt, L.size, str(L.color), getattr(L, 'fill', None), getattr(L, 'align', None))
            if key not in _TC:
                if L.kind == 'text':
                    _TC[key] = text_image(L.txt, L.size, L.color, align=L.align, wbox=L.wbox)
                elif L.kind == 'tag':
                    _TC[key] = tag_image(L.txt, L.size, L.color, L.fill)
                else:
                    _TC[key] = stamp_image(L.txt, L.size, L.color)
            im = _TC[key]
            if sc != 1.0:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
            if abs(rot + (L.rot if L.kind != 'text' else 0)) > .2:
                im = im.rotate(-(rot if L.kind != 'text' else L.rot), Image.BICUBIC, expand=True)
            if al < 1:
                im = im.copy()
                im.putalpha(im.split()[3].point(lambda v: int(v * al)))
            if L.kind == 'text':
                ox = {'left': L.x, 'center': L.x + L.wbox / 2, 'right': L.x + L.wbox}[L.align]
                pos = (ox - im.width / 2 if L.align != 'left' else L.x, L.y)
                pos = (int(pos[0] * zoom + dx), int(pos[1] * zoom + dy))
            else:
                pos = (int(L.x * zoom + dx - im.width / 2), int(L.y * zoom + dy - im.height / 2))
            base.alpha_composite(im, pos)
            continue
        if L.kind == 'srcline':
            f = ImageFont.truetype(DEJAVU, 30)
            base.alpha_composite(Image.new('RGBA', (W, 92), (16, 17, 19, 215)), (0, H - 92))
            ImageDraw.Draw(base).text((60, H - 66), L.txt, font=f, fill=GREY)
            continue
        d = ImageDraw.Draw(base)
        if L.kind == 'circle':
            r = L.r * zoom
            d.ellipse((L.x * zoom - r, L.y * zoom - r, L.x * zoom + r, L.y * zoom + r), fill=L.fill)
        elif L.kind == 'ring':
            r = L.r * zoom * sc
            d.ellipse((L.x * zoom - r, L.y * zoom - r, L.x * zoom + r, L.y * zoom + r),
                      outline=L.color, width=int(L.lw * zoom))
        elif L.kind == 'rect':
            d.rounded_rectangle((L.x * zoom, L.y * zoom, (L.x + L.wbox) * zoom, (L.y + L.hbox) * zoom),
                                radius=L.r, fill=L.fill)
        elif L.kind == 'photo':
            pw, ph = int(L.wbox * zoom), int(L.hbox * zoom)
            try:
                ph0 = Image.open(os.path.join(sp.assets, 'photos', L.name + '.jpg')).convert('RGBA').resize((pw, ph), Image.LANCZOS)
            except Exception:
                ph0 = Image.new('RGBA', (pw, ph), DARK)
            fr = int(16 * zoom)
            card = Image.new('RGBA', (pw + fr * 2, ph + fr * 2), PAPER)
            card.paste(ph0, (fr, fr), ph0)
            if abs(L.rot) > .2:
                card = card.rotate(-L.rot, Image.BICUBIC, expand=True)
            base.alpha_composite(card, (int(L.x * zoom + dx), int(L.y * zoom + dy)))
        elif L.kind == 'path':
            p = _ease('power1.inOut', (t - (L.t or s.t)) / L.dur) if L.anim == 'draw' else 1
            pts = [(x * zoom, y * zoom) for x, y in L.pts]
            k = max(2, int(len(pts) * p))
            if k > 1:
                if L.dash:
                    for i in range(1, k):
                        d.line((pts[i - 1], pts[i]), fill=L.color, width=int(L.lw * zoom))
                else:
                    d.line(pts[:k], fill=L.color, width=int(L.lw * zoom), joint='curve')
    if s.dimfx:
        dt, blur, bright, dd = s.dimfx
        if t >= dt:
            q = min(1, (t - dt) / dd)
            base = base.filter(ImageFilter.GaussianBlur(blur * q))
            a = np.array(base).astype(np.float32)
            a[..., :3] *= (1 - (1 - bright) * q)
            base = Image.fromarray(a.astype('uint8'), 'RGBA')
    if s.shakefx:
        st, amp, sd = s.shakefx
        if st <= t < st + sd:
            w = [1, -.8, .6, -.45, .3, -.15, 0]
            i = min(6, int((t - st) / (sd / 7)))
            v = w[i]
            ox, oy = int(v * amp), int(-v * amp * .5)
            base = base.transform(size, Image.AFFINE, (1, 0, -ox, 0, 1, -oy))
    out = Image.new('RGB', size, INK)
    out.paste(base, (0, 0), base)
    return out
