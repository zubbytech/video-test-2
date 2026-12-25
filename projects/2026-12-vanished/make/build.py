"""Vanished In Plain Sight - the film.

No narrator character: every shot is its own drawing. People are drawn individually
(brand/cartoon/people.py), places are drawn individually (brand/cartoon/places.py), and
the title of each beat is lettered in Schibsted.

Run:  python3 build.py <ffmpeg> <out.mp4> <audio.m4a>
"""
import sys, os, json, math
B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B + '/../../../brand/cartoon')
from stage import *          # Film, Layer, qcurve, pl
from stage import TTF, DEJAVU
from PIL import ImageFont, ImageDraw


def text_w(txt, size):
    try:
        f = ImageFont.truetype(TTF, size)
    except Exception:
        f = ImageFont.truetype(DEJAVU, size)
    d = ImageDraw.Draw(__import__('PIL').Image.new('RGBA', (8, 8)))
    return max([sum(d.textlength(ch, font=f) for ch in l) - .035 * size * (len(l) - 1)
                for l in str(txt).split('\n')] or [0])


def fit(txt, size, maxw=1740, floor=40):
    while size > floor and text_w(txt, size) > maxw:
        size = int(size * .94)
    return size

INKC, CREAM, PINK, GREY = '#101113', '#F2E9D0', '#FF93BE', '#9C9789'
TEAL, RUST, AMBER, GREEN = '#2F7F79', '#B65A3C', '#E9C46A', '#6E9A52'
RED = '#E2553D'
T = json.load(open(B + '/timings.json'))
SENT = T['sentences']
END = T['end']
F = Film(B + '/../edit')
for n in ('mall', 'vestibule', 'platform', 'festival', 'plaza', 'street', 'cafe', 'blueprint',
          'citymap', 'parking', 'tunnel'):
    F.place(n)
W = F.who
H = lambda n: n            # people are placed by name, not by a host rig

CROWD = ['man_a', 'man_b', 'man_g', 'woman_b', 'woman_c', 'woman_t', 'teen', 'elder', 'man_h',
         'woman_d', 'witness']
VIC = {'mall': 'v_mall', 'transit': 'v_commuter', 'fest': 'v_festival', 'cafe': 'v_cafe'}


def who(kind, pose='down', mood='flat'):
    return W(kind, pose, mood)


def head_y(k):
    return -62.7 * k


def ring_at(s, kind, x, y, k, t, colour=RED, w=16):
    s.ring(colour, x, y + head_y(k), 74 * k, t, 'pop', w=w)


# ---------------------------------------------------------------- shot kinds
def T_title(t, big, small=None):
    s = F.shot(t)
    rows = big.split('\n')
    y = 300 if len(rows) > 1 else 380
    size = min([fit(r, 200) for r in rows])
    for i, r in enumerate(rows):
        s.text(r, 0, y + i * 225, size, CREAM, t + i * .16, 'cut', w=1920, align='center', weight=900)
    if small:
        s.text(small, 0, y + len(rows) * 225 + 40, 58, GREY, t + .45, 'fade', w=1920, align='center', weight=600)
    return s


def T_word(t, big, sub=None, colour=CREAM, bg=INKC, size=230):
    s = F.shot(t, bg)
    rows = big.split('\n')
    y = 420 - (len(rows) - 1) * 110
    size = min([fit(r, size) for r in rows])
    for i, r in enumerate(rows):
        s.text(r, 0, y + i * 205, size, colour, t + i * .1, 'cut', w=1920, align='center', weight=900)
    if sub:
        s.text(sub, 0, y + len(rows) * 205 + 30, 60, GREY, t + .35, 'fade', w=1920, align='center', weight=600)
    return s


def T_crowd(t, setname, n=10, v=None, ring=True, tag=None, vanish=None, k=1.15, feet=1060,
            seed=3, zoom=(1.0, 1.05), mood='flat'):
    y = feet                # the caller gives the floor line, the figures stand on it
    """a crowd with depth: far figures smaller and higher, near ones large and overlapping"""
    s = F.shot(t, setname, zoom)
    r = __import__('numpy').random.default_rng(seed)
    people = []
    for i in range(n):
        depth = r.random()                       # 0 = near, 1 = far
        kk = k * (1.32 - .58 * depth) * (0.97 + r.random() * .06)
        yy = int(y - 396 * kk + depth * 120)
        x = int(60 + (i + .5 + r.uniform(-.4, .4)) * (1800 / max(1, n)))
        if v and abs(x - 960) < 260:
            x = 960 + (180 if x >= 960 else -180)
        people.append((yy, x, kk, i))
    people.sort()
    for yy, x, kk, i in people:
        s.put(who(CROWD[i % len(CROWD)]), x, yy, kk)
    if v:
        vy = int(y - 396 * k * 1.05 + 30)
        if vanish:
            s.put(who(VIC[v], 'down', mood), 960, vy, k * 1.05, t, 'cut', until=t + (vanish or 0))
        else:
            s.put(who(VIC[v], 'down', mood), 960, vy, k * 1.05, t, 'cut')
        if ring:
            ring_at(s, v, 960, vy, k * 1.05, t + (vanish or .55))
    if tag:
        s.tag(tag, 250, 994, 52, t + .45, 'pop', -1)
    return s


def T_solo(t, kind, label=None, mood='flat', bg=TEAL, k=3.3, x=960, arms='down', disc=True,
           sub=None):
    s = F.shot(t, INKC)
    if disc:
        s.disc(bg, x, 450, 470)
    s.put(who(kind, 'down', mood), x, 450 + 62.7 * k, k)
    if label:
        s.tag(label, x, 905, 74, t + .35, 'pop', -1)
    if sub:
        s.text(sub, 0, 985, 46, GREY, t + .5, 'fade', w=1920, align='center', weight=600)
    return s


def T_cctv(t, setname, cam='CAM 04', clock='15:14', kind=None, k=1.5, x=960, y=1010, ring=False,
           note=None):
    s = F.shot(t, setname, (1.0, 1.04))
    kk = k * .92
    if kind:
        s.put(who(kind), x, int(y - 396 * kk), kk)
    s.rect(0, 0, 1920, 96, INKC, t, 'cut', top=True)
    s.rect(0, 984, 1920, 96, INKC, t, 'cut', top=True)
    s.rect(0, 0, 96, 1080, INKC, t, 'cut', top=True)
    s.rect(1824, 0, 96, 1080, INKC, t, 'cut', top=True)
    s.text(cam, 130, 22, 46, CREAM, t + .05, 'cut', w=600, weight=700)
    s.text(clock, 130, 1002, 46, GREY, t + .05, 'cut', w=600, weight=700)
    s.disc(RED, 1770, 48, 14, t, 'cut', top=True)
    s.text('REC', 1660, 22, 40, RED, t + .05, 'cut', w=200, weight=700)
    if ring:
        ring_at(s, None, x, int(y - 396 * kk), kk, t + .5)
    if note:
        s.tag(note, 960, 108, 54, t + .5, 'pop', 0)
    return s


def T_timeline(t, a='3:14 PM', b='3:18 PM', note='four minutes'):
    s = F.shot(t, '#14161A')
    s.rect(180, 540, 1560, 8, GREY, t + .1, 'cut', top=True)
    s.disc(CREAM, 300, 544, 26, t + .2, 'pop')
    s.disc(RED, 1620, 544, 30, t + 1.1, 'pop')
    s.text(a, 300, 380, fit(a, 120, 460), CREAM, t + .25, 'cut', w=520, align='center', weight=900)
    s.text(b, 1560, 380, fit(b, 120, 460), CREAM, t + 1.1, 'cut', w=520, align='center', weight=900)
    s.text(note, 0, 700, 64, GREY, t + .4, 'fade', w=1920, align='center', weight=600)
    return s


def T_map(t, pts, label=None, lab_at=(1200, 300), pin=None, colour=RED, dash=False):
    s = F.shot(t, 'citymap', (1.0, 1.06))
    if pts:
        s.arrow(pts, colour, 12, t + .1, 1.4, dash=dash)
    if pin:
        s.put('pin', pin[0], pin[1], .34, t + 1.2, 'drop')
        s.ring(PAPER, pin[0], pin[1] - 60, 22, t + 1.2, 'pop', w=5)
    if label:
        s.tag(label, lab_at[0], lab_at[1], 58, t + 1.1, 'pop', -2)
    return s


def T_bp(t, tags=(), note=None, arrow_to=None):
    s = F.shot(t, 'blueprint', (1.0, 1.03))
    for i, (txt, x, y, c) in enumerate(tags):
        s.tag(txt, x, y, 52, t + .3 + i * .3, 'pop', -2, color=INKC if c is None else INKC, bg=c)
    if arrow_to:
        s.arrow([(760, 620), arrow_to], RED, 10, t + .8, .5)
    if note:
        s.text(note, 0, 960, 56, CREAM, t + .6, 'fade', w=1920, align='center', weight=700)
    return s


OBJBG = {'#FF93BE': '#3A3340', 'PINK': '#3A3340'}


def T_obj(t, prop, caption=None, bg=TEAL, k=.95, x=960, y=None, size=64, maxh=700):
    bg = OBJBG.get(bg, bg)
    s = F.shot(t, bg)
    path, ax, ay, upp = F.sp.meta[prop]
    from PIL import Image as _Im
    native_h = _Im.open(path).size[1] * upp          # stage units at k = 1
    k = min(k, maxh / native_h)
    h = native_h * k
    y = (1080 - h) / 2 - 40 if y is None else y
    s.put(prop, x, y, k, t + .05, 'pop')
    if caption:
        s.text(caption, 0, 930, fit(caption, size), CREAM, t + .4, 'fade', w=1920, align='center', weight=750)
    return s


def T_num(t, big, sub=None, colour=CREAM, bg=INKC, size=340):
    s = F.shot(t, bg)
    s.text(big, 0, 330, fit(big, size), colour, t, 'cut', w=1920, align='center', weight=900)
    if sub:
        s.text(sub, 0, 720, 64, GREY, t + .3, 'fade', w=1920, align='center', weight=600)
    return s


def T_heads(t, n=34, gap=None, seed=7, bg=INKC, k=.62, sub=None):
    s = F.shot(t, bg)
    r = __import__('numpy').random.default_rng(seed)
    for i in range(n):
        x = int(60 + r.random() * 1800)
        y = int(300 + r.random() * 760)
        if gap and abs(x - gap[0]) < 120 and abs(y - gap[1]) < 150:
            continue
        s.put(who('shadow' if i % 3 else CROWD[i % len(CROWD)]), x, y, k * (.9 + r.random() * .3))
    if gap:
        s.ring(PINK, gap[0], gap[1], 130, t + .6, 'pop', w=12)
    if sub:
        s.text(sub, 0, 980, 56, GREY, t + .7, 'fade', w=1920, align='center', weight=600)
    return s


def T_end(t, head='Case closed?', sub='No.', tail=None):
    s = F.shot(t, INKC)
    s.disc(TEAL, 420, 620, 330)
    s.text(head, 760, 300, 110, CREAM, t, 'cut', w=1100, weight=900)
    s.text(sub, 760, 620, 120, PINK, t + .2, 'cut', w=1100, weight=900)
    if tail:
        s.text(tail, 760, 800, 54, GREY, t + .45, 'fade', w=1100, weight=600)
    return s


# ---------------------------------------------------------------- the board
# (kind, args) per sentence; a sentence with two entries gets two shots.
BOARD = {
    0: [('title', 'THE PEOPLE WHO\nVANISHED', 'in plain sight')],
    1: [('crowd', 'festival', 13, None, False, 'the festival', None, 5), ('word', 'GONE', 'no struggle, no scream')],
    2: [('crowd', 'street', 12, None, False, None, None, 3)],
    3: [('word', 'NO STRUGGLE', 'no scream · no witnesses', CREAM)],
    4: [('heads', 40, None, 7, INKC, .62, 'a thousand eyes'), ('word', 'A BLINDFOLD', 'worn by everyone', CREAM)],
    5: [('word', 'LOGIC FAILS', 'reality blurs', CREAM)],
    6: [('solo', 'v_festival', 'Walked into the light', 'smirk', AMBER)],
    7: [('word', 'ORDINARY', 'routines · total absence', CREAM)],
    8: [('crowd', 'street', 14, None, False, None, None, 4), ('obj', 'cup', 'grocery run · commute · the park', TEAL)],
    9: [('cctv', 'mall', 'CAM 02', 'NORMAL', None, 1.4), ('word', "UNTIL IT ISN'T", None, PINK)],
    10: [('word', 'DISSECT', 'how the impossible happens', CREAM)],
    11: [('crowd', 'mall', 12, None, False, None, None, 5, (1.0, 1.08)),
         ('bp', (), 'surveillance · perception · the map', None)],
    12: [('crowd', 'mall', 11, None, False, 'the concourse', None, 6, (1.0, 1.06), 'flat'),
         ('cctv', 'mall', 'CAM 04', '15:14', None, 1.6, 700, 1020, False)],
    13: [('word', 'THIN AIR', 'a busy corridor, four cameras', CREAM)],
    14: [('timeline', '3:14 PM', '3:18 PM', 'four minutes, no room for error'),
         ('solo', 'v_mall', 'The mall case', 'worry', '#3A4A57')],
    15: [('cctv', 'vestibule', 'CAM 04', '15:14', None, 1.55, 960, 1030, False, 'north vestibule')],
    16: [('cctv', 'vestibule', 'CAM 04', '15:18', None, 1.55, 960, 1030, False, 'no one')],
    17: [('crowd', 'street', 12, None, False, None, None, 8), ('obj', 'bag', 'no vehicle matched', RUST)],
    18: [('solo', 'v_mall', 'Unsolved', 'worry', '#4A4048')],
    19: [('cctv', 'mall', 'CAM 07', '15:12', None, 1.3, 1180, 1040)],
    20: [('word', 'PHYSICS', 'or at least probability', CREAM)],
    21: [('cctv', 'mall', 'CAM 11', '15:16', None, 1.4, 960, 1010, False, 'an empty patch of floor'),
         ('num', 'ZERO', 'frames of her leaving', CREAM)],
    22: [('tunnel', None), ('word', 'NO PURSUIT', 'no force · a seamless exit', CREAM)],
    23: [('word', 'THE BLIND SPOT', 'technology, or the brain', PINK),
         ('solo', 'v_mall', 'Still missing', 'sad', '#3A3A48')],
    24: [('map', [(300, 780), (900, 500), (1500, 300)], 'not on the grid', (1500, 250), (960, 470)),
         ('word', 'DIGITAL EYES', 'and still no trace', CREAM)],
    25: [('parking', None), ('word', 'THE PERIMETER', 'locked down in minutes', CREAM)],
    26: [('obj', 'door', 'one place they never looked', '#7A5A44')],
    27: [('bp', (('PUBLIC', 520, 200, TEAL), ('RESTRICTED', 1400, 700, PINK)), 'the search area, drawn', (1280, 520))],
    28: [('word', 'A RUNAWAY', 'the story they assumed', PINK)],
    29: [('map', [(400, 300), (1500, 830)], 'the trail, gone cold', (1180, 780), None, RED, True),
         ('pool',)],
    30: [('heads', 46, (960, 560), 11, INKC, .58, "'someone' · but no face")],
    31: [('word', 'PUBLIC VIGILANCE', 'the least reliable shield', CREAM)],
    32: [('heads', 50, None, 13, INKC, .55, 'nobody reports it')],
    33: [('crowd', 'street', 13, None, False, None, None, 14),
         ('b', 'PUBLIC', 'RESTRICTED')],
    34: [('word', 'MISINFORMATION', 'conflicting accounts', CREAM)],
    35: [('word', 'A CASCADE', 'procedure over the trail', CREAM)],
    36: [('map', [(200, 760), (960, 640), (1700, 420)], 'the pattern travels', (1420, 360), (960, 640))],
    37: [('solo', 'v_commuter', 'The transit case', 'worry', '#42506B')],
    38: [('cctv', 'platform', 'CAM 12', '17:52', None, 1.4, 900, 1010, False)],
    39: [('heads', 40, None, 17, '#1A2030', .6, 'eyes on the phones')],
    40: [('crowd', 'platform', 11, None, False, 'the platform', None, 19)],
    41: [('cctv', 'platform', 'CAM 12', '17:53', None, 1.5, 620, 1010, False, 'the pillar'),
         ('timeline', '17:53:10', '17:53:50', 'forty seconds')],
    42: [('num', '40', 'seconds behind the pillar', CREAM)],
    43: [('word', 'NO SCREAM', 'not over the noise of the train', CREAM)],
    44: [('word', 'SWALLOWED', 'the station took them whole', CREAM)],
    45: [('cctv', 'platform', 'CAM 12', '17:54', None, 1.4, 960, 1010, False, 'a shifting sea of commuters')],
    46: [('crowd', 'platform', 14, None, False, None, None, 23)],
    47: [('word', 'ALONE', 'surrounded, and alone', CREAM)],
    48: [('solo', 'shadow', 'known rhythms', 'flat', '#2A2A30'),
         ('word', 'KNOWN RHYTHMS', 'the fatigue of the crowd', CREAM)],
    49: [('cctv', 'platform', 'CAM 12', '17:54', None, 1.4, 960, 1010, False, 'grainy, obstructed')],
    50: [('heads', 44, (1240, 500), 29, '#161B26', .6, 'weeks of ghosts')],
    51: [('word', 'OR A BLINDFOLD?', 'who is responsible', PINK)],
    52: [('crowd', 'street', 12, None, False, None, None, 31)],
    53: [('bp', ()), ('num', '155', 'stimuli a second, filtered', CREAM)],
    54: [('cctv', 'street', 'CAM 01', '18:02', None, 1.3, 960, 1010, False, 'background noise')],
    55: [('word', 'THEY BLEND', 'they do not run', PINK),
         ('solo', 'shadow', 'The unseen observer', 'flat', '#241E28')],
    56: [('crowd', 'cafe', 11, None, False, None, None, 33), ('word', 'NORMALCY', 'performed perfectly', CREAM)],
    57: [('word', 'THE UNSEEN OBSERVER', None, PINK)],
    58: [('num', '10', 'minutes beside them', CREAM), ('heads', 40, None, 37, INKC, .58, 'no one remembers the face')],
    59: [('word', 'TOO MUCH', 'to process in a crowd', CREAM)],
    60: [('crowd', 'street', 13, None, False, None, None, 39)],
    61: [('heads', 40, None, 41, INKC, .56, 'walking blind'), ('word', 'NOT WATCHING', None, GREY)],
    62: [('bp', (('HIDDEN PERIMETER', 560, 300, AMBER),), 'invisible lines we cross')],
    63: [('bp', (('3 FEET', 900, 640, PINK),), 'just off the path', (1280, 520))],
    64: [('word', 'A TRAP', 'drawn into the plan', CREAM)],
    65: [('bp', (('FLOW', 500, 220, TEAL), ('EFFICIENCY', 1150, 220, TEAL), ('NO SURVEILLANCE', 900, 880, PINK)))],
    66: [('plaza', None), ('obj', 'door', 'unlocked', '#5E6B5A')],
    67: [('plaza', 'zoom'), ('word', 'A WORLD APART', 'in the middle of the plaza', CREAM)],
    68: [('bp', (('PUBLIC', 460, 300, CREAM), ('RESTRICTED', 1500, 700, PINK)), 'no alarm triggered', (1300, 520))],
    69: [('bp', (('SOFT SPOTS', 900, 200, AMBER),), 'dozens per building')],
    70: [('word', 'TRUST', 'how much do you have left', CREAM)],
    71: [('crowd', 'plaza', 12, None, False, None, None, 43)],
    72: [('bp', (('ONE DECISION', 900, 420, PINK),)), ('obj', 'keys', 'behind the wall', RUST)],
    73: [('map', [(300, 800), (1500, 260)], 'the gap', (1200, 240), (900, 520))],
    74: [('num', 'A PATTERN', 'aggregated', CREAM)],
    75: [('map', [(240, 300), (600, 700), (1100, 400), (1700, 760)], 'frequency', (1300, 700), None),
         ('nums', '×3', 'the same environment')],
    76: [('word', 'THE PLACE', 'not the person', CREAM)],
    77: [('crowd', 'cafe', 12, None, False, None, None, 47)],
    78: [('map', [(300, 800), (900, 600), (1500, 300), (1760, 820)], 'complexity up', (1300, 260), None)],
    79: [('bp', (('LABYRINTH', 900, 500, AMBER),), 'denser every year')],
    80: [('word', 'UNDERSTOOD', 'only beginning', GREY)],
    81: [('word', 'A SHIFT', 'in personal security', CREAM)],
    82: [('crowd', 'street', 14, None, False, None, None, 51), ('word', 'NOT A SHIELD', 'a crowd', PINK)],
    83: [('bp', (('TACTICAL', 900, 460, TEAL),), 'navigated on purpose')],
    84: [('cctv', 'street', 'CAM 01', '18:20', None, 1.3, 960, 1010, False, 'focus lost')],
    85: [('nums', 'CHANCE', 'no longer in your favour')],
    86: [('word', 'THE NEXT ONE', 'walking into the same void', CREAM)],
    87: [('bp', (('BUILT TO PROTECT', 900, 400, CREAM),), 'and failing', (1280, 480))],
    88: [('crowd', 'cafe', 13, None, False, 'in line for coffee', None, 53)],
    89: [('heads', 44, (960, 560), 55, INKC, .58, 'lose track of someone')],
    90: [('map', [(1600, 700), (1800, 980)], 'around the corner', (1180, 880), None),
         ('word', 'NEVER BACK', None, CREAM)],
    91: [('crowd', 'street', 13, None, False, None, None, 57)],
    92: [('word', 'SUBSCRIBE', 'more of the details others skip', CREAM),
         ('obj', 'play', 'deep-dives', TEAL)],
    93: [('word', 'YOU BELONG HERE', 'we keep the details', CREAM)],
    94: [('t_end', 'Support', 'keeps the digging going')],
    95: [('word', 'STAY AWARE', 'a crowd is not a safe space', CREAM)],
    96: [('word', 'RAZOR-THIN', 'routine and mystery', CREAM)],
    97: [('heads', 42, (960, 520), 59, INKC, .56, 'who watches the gaps')],
    98: [('title', 'BE SAFE\nOUT THERE', 'next deep-dive')],
}


# ---- second shots, for pace: one more picture inside the longer sentences
AUX = {
    4: [('num', '1,000', 'people looking straight at it', CREAM)],
    7: [('crowd', 'cafe', 11, None, False, None, None, 71)],
    8: [('word', 'NOT ALLEYS', 'your grocery run', CREAM),
        ('obj', 'ticket', 'your commute', '#3A4A57')],
    11: [('oid', 'cctv', 'the gaps in the cameras', TEAL)],
    12: [('cctv', 'mall', 'CAM 04', '15:14', None, 1.5, 960, 1040, False)],
    18: [('word', 'HAUNTED', 'four cameras, no exit', CREAM)],
    19: [('crowd', 'mall', 12, None, False, None, None, 73)],
    20: [('word', 'PROBABILITY', 'not physics this time', CREAM)],
    23: [('solo', 'v_mall', 'The unknown', 'sad', '#3A3A48')],
    26: [('parking', None), ('word', 'SLIPPED THROUGH', 'the net', PINK)],
    27: [('heads', 40, None, 75, INKC, .58, 'every inch but one')],
    28: [('word', 'ASSUMED', 'a runaway story', PINK)],
    30: [('heads', 46, (960, 560), 11, INKC, .58, None),
         ('word', 'SOMEONE', 'no face to place', GREY)],
    34: [('obj', 'phone', 'a sea of accounts', '#2E3540')],
    35: [('word', 'SYSTEMIC', 'procedure first', CREAM)],
    36: [('crowd', 'platform', 12, None, False, None, None, 77)],
    38: [('obj', 'ticket', 'in · and never out', TEAL)],
    41: [('cctv', 'platform', 'CAM 12', '17:53', None, 1.5, 620, 1010, False)],
    42: [('word', 'FORTY', 'seconds', CREAM)],
    43: [('cctv', 'platform', 'CAM 12', '17:53', None, 1.4, 960, 1010, False)],
    45: [('word', 'GRAIN', 'and a sea of commuters', GREY)],
    46: [('obj', 'phone', 'more cover than an empty street', '#2E3540')],
    47: [('solo', 'shadow', 'Alone in a crowd', 'flat', '#26262C')],
    49: [('heads', 44, (1240, 500), 29, '#161B26', .6, None),
         ('word', 'CONTRADICTED', 'memory against footage', CREAM)],
    50: [('word', 'GHOSTS', 'for weeks', CREAM)],
    51: [('crowd', 'street', 12, None, False, None, None, 79)],
    59: [('num', 'TOO HIGH', 'for a bystander', CREAM)],
    60: [('crowd', 'cafe', 12, None, False, None, None, 81)],
    62: [('bp', (('LINES', 900, 300, AMBER),), 'crossed without knowing')],
    63: [('map', [(960, 700), (1140, 620)], 'three feet', (1300, 620), (1140, 620))],
    65: [('word', 'NO CONTAINMENT', 'nothing designed to hold you', CREAM)],
    68: [('plaza', 'zoom'), ('obj', 'door', 'restricted', PINK)],
    69: [('bp', (('SOFT SPOTS', 900, 860, PINK),), 'dozens, everywhere')],
    71: [('crowd', 'plaza', 12, None, False, None, None, 83)],
    73: [('word', 'THE GAP', 'assumption against statistics', CREAM)],
    77: [('crowd', 'mall', 12, None, False, None, None, 85)],
    78: [('num', 'CORRELATION', 'density and complexity', CREAM)],
    79: [('bp', (('LABYRINTH', 900, 760, AMBER),), 'each new layer a new gap')],
    83: [('obj', 'phone', 'intentional, always', '#2E3540')],
    84: [('cctv', 'street', 'CAM 01', '18:21', None, 1.3, 960, 1010, False)],
    85: [('num', 'NO', 'longer in your favour', PINK)],
    86: [('heads', 40, (960, 560), 87, INKC, .58, 'the next person')],
    87: [('word', 'DENIABLE', 'the data is clear', CREAM)],
    88: [('obj', 'cup', 'in line, right next to you', TEAL),
         ('crowd', 'cafe', 12, None, False, None, None, 53)],
    91: [('solo', 'v_cafe', 'Just like you', 'worry', '#4A4038')],
    92: [('word', 'SUBSCRIBE', None, CREAM)],
}
for _i, _v in AUX.items():
    BOARD[_i] = list(BOARD.get(_i, [])) + list(_v)

AUX2 = {
    76: [('crowd', 'mall', 12, None, False, None, None, 91)],
    80: [('bp', (('PATTERN', 900, 640, AMBER),), None)],
    81: [('obj', 'phone', 'your own security', '#2E3540')],
    86: [('crowd', 'street', 12, None, False, None, None, 93)],
    93: [('solo', 'v_cafe', 'You belong here', 'smirk', '#3A4A57')],
    94: [('obj', 'play', 'keep digging', TEAL)],
    95: [('crowd', 'cafe', 12, None, False, None, None, 95)],
    96: [('obj', 'cup', 'everyday routine', '#3A3340')],
    97: [('bp', (('THE GAP', 900, 820, PINK),), None)],
}
for _i, _v in AUX2.items():
    BOARD[_i] = list(BOARD.get(_i, [])) + list(_v)

AUX3 = {
    14: [('num', '48', 'hours to a dead end', CREAM)],
    15: [('num', '4', 'cameras, four minutes', CREAM)],
    17: [('word', 'NO CAMERA', 'saw her leave', CREAM)],
    21: [('obj', 'cctv', 'an absolute record', '#2E3540')],
    23: [('cctv', 'mall', 'CAM 11', '15:16', None, 1.4, 960, 1010, False)],
    25: [('obj', 'car' if False else 'door', 'minutes · locked down', '#3A4A57')],
    30: [('word', 'NOBODY', 'could place the face', GREY)],
    34: [('cctv', 'street', 'CAM 01', '16:40', None, 1.3, 960, 1010, False)],
    35: [('bp', (('PROCEDURE', 900, 300, AMBER),), None)],
    41: [('num', '40', 'seconds', CREAM)],
    45: [('cctv', 'platform', 'CAM 12', '17:54', None, 1.4, 960, 1010, False)],
    49: [('word', 'GHOSTS', 'chased for weeks', CREAM)],
    53: [('num', '1000s', 'of signals, filtered', CREAM)],
    58: [('cctv', 'platform', 'CAM 12', '17:44', None, 1.4, 960, 1010, False)],
    63: [('num', '3', 'feet off the path', CREAM)],
    68: [('word', 'NO ALARM', 'public to restricted', CREAM)],
    72: [('num', '1', 'decision', CREAM)],
    79: [('map', [(300, 700), (960, 500), (1600, 800)], 'denser', (1300, 760), (960, 500))],
    85: [('num', '50/50', 'and sliding', PINK)],
    91: [('crowd', 'cafe', 11, None, False, None, None, 97)],
    96: [('num', 'THIN', 'the margin', CREAM)],
}
for _i, _v in AUX3.items():
    BOARD[_i] = list(BOARD.get(_i, [])) + list(_v)

DEFAULT = {3: ('cctv', 'mall', 'CAM 04', '15:16', None, 1.4, 960, 1010, False, None),
           4: ('crowd', 'street', 12, None, False, None, None, 61),
           5: ('crowd', 'platform', 12, None, False, None, None, 63),
           6: ('heads', 38, None, 65, INKC, .58, None),
           7: ('bp', (), None, None),
           8: ('map', [(300, 700), (1400, 400)], None, (1400, 360), (860, 540)),
           9: ('crowd', 'cafe', 12, None, False, None, None, 67)}


# a few lines of lettering are better said by a drawing instead
REPLACE = {
    'PHYSICS': ('cctv', 'mall', 'CAM 11', '15:16', None, 1.4, 960, 1010, False, 'the empty patch'),
    'THE BLIND SPOT': ('heads', 40, (960, 540), 21, INKC, .6, None),
    'PUBLIC VIGILANCE': ('crowd', 'street', 13, None, False, None, None, 23),
    'SWALLOWED': ('crowd', 'platform', 12, None, False, None, None, 25),
    'ALONE': ('heads', 44, (960, 540), 17, INKC, .56, 'alone in a crowd'),
    'THE UNSEEN OBSERVER': ('heads', 46, (960, 520), 23, '#161B26', .58, 'the unseen observer'),
    'A TRAP': ('bp', (('A TRAP', 900, 620, PINK),), None, (1280, 560)),
    'TRUST': ('crowd', 'plaza', 12, None, False, None, None, 27),
    'THE PLACE': ('plaza', 'zoom'),
    'THE NEXT ONE': ('crowd', 'cafe', 13, None, False, None, None, 29),
    'RAZOR-THIN': ('obj', 'cup', 'routine, and a mystery', '#3A3340'),
    'STAY AWARE': ('crowd', 'cafe', 12, None, False, None, None, 31),
}


# No main character: the labelled portrait plates are gone. Each one is replaced by the
# place, the object or the lettering that was doing the same job in the earlier films.
SOLO_MAP = {
    'Walked into the light': ('crowd', 'festival', 12, None, False, None, None, 5),
    'The mall case': ('cctv', 'mall', 'CAM 04', '15:14', None, 1.5, 960, 1010, False, 'the concourse'),
    'North vestibule': ('cctv', 'vestibule', 'CAM 04', '15:14', None, 1.5, 960, 1010, False, 'north vestibule'),
    'Unsolved': ('word', 'UNSOLVED', 'four minutes, then nothing', GREY),
    'Still missing': ('cctv', 'mall', 'CAM 07', '15:15', None, 1.4, 960, 1010, False, 'still missing'),
    'The unknown': ('heads', 42, (960, 540), 12, INKC, .58, None),
    'The transit case': ('crowd', 'platform', 12, None, False, None, None, 15),
    'the pillar': ('cctv', 'platform', 'CAM 12', '17:53', None, 1.45, 620, 1010, False, 'the pillar'),
    'alone in a crowd': ('heads', 44, (960, 540), 17, INKC, .56, 'surrounded, and alone'),
    'Alone in a crowd': ('heads', 44, (960, 540), 19, INKC, .56, None),
    'known rhythms': ('bp', (('THE RHYTHMS', 900, 520, AMBER),), None, (1240, 600)),
    'The unseen observer': ('heads', 46, (960, 520), 23, '#161B26', .58, 'the unseen observer'),
    'the unseen observer': ('word', 'UNSEEN', 'observer', PINK),
    'Just like you': ('obj', 'cup', 'just like you', '#3A3340'),
    'You belong here': ('crowd', 'cafe', 12, None, False, None, None, 27),
}


def run_spec(t, spec):
    k = spec[0]
    a = spec[1:]
    if k == 'solo':
        spec = SOLO_MAP.get(spec[2], ('word', str(spec[2]).upper(), None))
        k, a = spec[0], spec[1:]
    if k == 'word' and spec[1] in REPLACE:
        k, a = REPLACE[spec[1]][0], REPLACE[spec[1]][1:]
    if k == 'title':
        return T_title(t, *a)
    if k == 'word':
        return T_word(t, *a)
    if k == 'crowd':
        setname, n = a[0], a[1]
        v = a[2] if len(a) > 2 else None
        ring = a[3] if len(a) > 3 else False
        tag = a[4] if len(a) > 4 else None
        vanish = a[5] if len(a) > 5 else None
        seed = a[6] if len(a) > 6 else 3
        zoom = a[7] if len(a) > 7 else (1.0, 1.05)
        return T_crowd(t, setname, n, v, ring, tag, vanish, 1.15, 1020, seed, zoom)
    if k == 'solo':
        return T_solo(t, *a)
    if k == 'cctv':
        return T_cctv(t, *a)
    if k == 'timeline':
        return T_timeline(t, *a)
    if k == 'map':
        return T_map(t, *a)
    if k == 'bp':
        tags = a[0] if a and a[0] else ()
        note = a[1] if len(a) > 1 else None
        arrow = a[2] if len(a) > 2 else None
        return T_bp(t, tags, note, arrow)
    if k == 'obj':
        return T_obj(t, *a)
    if k == 'oid':
        return T_obj(t, *a)
    if k == 'num':
        return T_num(t, *a)
    if k == 'nums':
        return T_num(t, *a)
    if k == 'heads':
        n = a[0]; gap = a[1]; seed = a[2]; bg = a[3]; kk = a[4]; sub = a[5] if len(a) > 5 else None
        return T_heads(t, n, gap, seed, bg, kk, sub)
    if k == 't_end':
        return T_end(t, *a)
    if k == 'plaza':
        s = F.shot(t, 'plaza', (1.0, 1.06))
        if len(a) and a[0] == 'zoom':
            s.zoom = (1.0, 1.12)
        return s
    if k == 'parking':
        return F.shot(t, 'parking', (1.0, 1.06))
    if k == 'tunnel':
        return F.shot(t, 'tunnel', (1.0, 1.08))
    if k == 'pool':
        return F.shot(t, 'parking', (1.0, 1.06))
    if k == 'b':
        s = F.shot(t, 'blueprint')
        s.tag(a[0], 620, 420, 64, t + .3, 'pop', -2, bg=CREAM)
        s.tag(a[1], 1280, 700, 64, t + .6, 'pop', 2, bg=PINK)
        return s
    raise SystemExit('unknown shot kind ' + k)


def board():
    F.shots.clear(); F.sfx.clear()
    for i, (p, txt, a, b) in enumerate(SENT):
        specs = BOARD.get(i)
        if not specs:
            d = DEFAULT.get(p)
            if d is None:
                # last resort: a drawn place for this paragraph
                d = ('crowd', 'street', 12, None, False, None, None, 70 + i)
            specs = [d]
        specs = [x for x in specs if x]
        n = len(specs)
        d = b - a
        for j, spec in enumerate(specs):
            t = a + d * j / n
            run_spec(round(t, 3), spec)
    return F


def main():
    board()
    print(len(F.shots), 'shots,', round(len(F.shots) / END * 60, 1), 'a minute')
    json.dump(dict(end=END, voice_end=END - .2, a0=0, cut=0, gap=0, quiet=[],
                   sfx=sorted(F.sfx, key=lambda x: x[1])), open(B + '/sound-cues.json', 'w'))
    json.dump([round(s.t, 2) for s in F.shots], open(B + '/shots.json', 'w'))
    if len(sys.argv) > 1:
        F.render(END, sys.argv[2], sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)


if __name__ == '__main__':
    main()
