"""The style demo, version 3: the same 1 minute 44 seconds, now with the owner's own
character as host, the redrawn cast, and the browser-free renderer (brand/cartoon/stage.py).

Run:  python3 prep_assets.py        (once)
      python3 build2.py             (builds and films to /tmp/demo3.mp4)

V(t) turns a time in the recording into a time in this film (it starts at 317.7 s; 9.6 s
are added after "officially unsolved" so the answer can be read).
"""
import sys, os, json
B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B + '/../../../brand/cartoon')
from stage import *      # Film, Layer, colours, pl, qcurve
CR, GR, TEAL, RED, PAPER = '#F2E9D0', '#9C9789', '#2F7F79', '#E2553D', '#FBF6E6'
GREEN, PK, DARK, INKC = '#6E9A52', '#FF93BE', '#24262A', '#101113'

A0, CUT, GAP = 317.7, 402.65, 9.6
V = lambda t: t - A0 + (GAP if t > CUT else 0)
R = lambda x: CUT - A0 + x
END = V(409.2) + 3.2
F = Film(B + '/../edit2')
H, W, T = F.host, F.who, F.thing
for n in ('office', 'lockers', 'data', 'corridor', 'park', 'day', 'night', 'farm', 'map', 'map-dark'):
    F.place(n)
m = json.load(open(B + '/../../2026-12-uncaptured-killers/make/maps.json'))['va']
mp = lambda k: (m['p'][k][0] * 1.16 - 610, m['p'][k][1] * 1.16 - 40)
g = lambda pose='down', **k: W('shadow', pose, 'none', 'none', **k)

# ---- 1. Opening title and the hook
s = F.shot(V(317.7))
for w, t, y in (('Colonial', 317.8, 300), ('Parkway', 318.2, 500)):
    s.text(w, 0, y, 220, '#4A4D53', w=1920, align='center', weight=900)
    s.text(w, 0, y, 220, CR, V(t), 'cut', w=1920, align='center', weight=900)
s.text('Virginia, 1986 to 1989', 0, 760, 60, GR, V(318.2), 'cut', w=1920, align='center', weight=600)
s = F.shot(V(319.35)); s.disc(TEAL)
s.swap([(V(319.35), H('open', 'talk', 'flat')), (V(320.35), H('point', 'talk', 'raise'))], 960, 690, 2.3)
s = F.shot(V(321.05), ('#2F7F79', '#3A8E87'))
s.put(g('open'), 960, 640, 2.1)
s.put(T('gradcap'), 960, 232, 2, V(322.35), 'drop')
s.put(T('no', 170), 960, 540, 2.3, V(323.0), 'stamp', top=True)
s = F.shot(V(323.6)); s.disc(TEAL, 960, 560, 430); s.put(H('chin', 'smirk', 'raise'), 960, 980, 3.6)
s = F.shot(V(324.75)); s.disc(TEAL); s.put(H('hold', 'talk', 'raise'), 960, 640, 2.3)
s.put(T('mapsheet'), 960, 840, 1.35, V(325.75), 'pop', top=True)
s = F.shot(V(326.35), 'map', (1, 1.05))
s.arrow(pl(m['lines']), RED, 7, V(326.75), .18)
s.tag('Too many borders', 500, 900, 92, V(326.55), 'pop', -3)

# ---- 2. Four years, four couples. No jokes here.
s = F.shot(V(327.75), ('#E9C46A', '#F0D084'))
Y = [(327.75, '1986'), (328.65, '1987'), (329.0, '1988'), (329.35, '1989')]
for i, (t, y) in enumerate(Y):
    s.put(T('calendar', y), 960, 560, 1.75, V(t), 'pop' if i == 0 else 'snap',
          until=V(Y[i + 1][0]) if i < 3 else None)
s = F.shot(V(330.2), 'park', (1.03, 1))
COUP = [('man_a', 'woman_t'), ('man_r', 'woman_b'), ('man_b', 'woman_c'), ('man_g', 'woman_t')]
for i, (a, b) in enumerate(COUP):
    x = 270 + i * 460; t = V(330.3 + i * .33)
    s.put(W(a, 'down', 'smile', 'flat'), x - 72, 690, .98, t, 'pop')
    s.put(W(b, 'down', 'smile', 'flat'), x + 92, 680, 1.02, t + .06, 'pop', flip=True)
s = F.shot(V(331.95)); s.quiet = True
s.put(H('hip', 'flat', 'worry'), 960, 720, 2.5)          # hat stays on; everything is still
s = F.shot(V(333.45)); s.photo('parkway', 200, 90, 1520, 860, rot=-1.5)
s.src('Photo: National Park Service'); s.tag('23 miles', 1400, 250, 130, V(334.2), 'pop', 4)
s = F.shot(V(335.65), 'map', (1.12, 1.18))
pts = [mp(k) for k in ('james', 'a', 'will', 'b', 'c', 'd', 'york')]
s.arrow(pts, RED, 16, V(335.8), 2.2)
for k, l, t, dx, dy in (('james', 'Jamestown', 336.0, -190, 40), ('will', 'Williamsburg', 337.05, -150, -80),
                        ('york', 'Yorktown', 337.85, 190, 40)):
    x, y = mp(k)
    s.disc(RED, x, y, 22, V(t), 'pop'); s.ring(PAPER, x, y, 26, V(t), 'pop', lw=8)
    s.tag(l, x + dx, y + dy, 54, V(t) + .05, 'pop', 0)
s = F.shot(V(338.7)); s.disc('#C98F3C', 600)
s.put(H('point', 'talk', 'flat'), 600, 700, 2.35)
s.text('Different\nevery\ntime', 1160, 350, 140, CR, V(338.8), 'fade', w=700)
s = F.shot(V(340.4), 'office', (1, 1.04))
s.put(W('cop', 'chin', 'flat', 'raise'), 640, 640, 1.7)
s.put(W('sheriff', 'hip', 'flat', 'worry'), 1300, 640, 1.7)
s.put(T('bubble-_text_x_0_y_60_font-family_sc08c128'), 900, 230, .95, V(340.9), 'pop')
s.put(T('bubble-_text_x_0_y_60_font-family_sc7c7178'), 1560, 220, .95, V(341.1), 'pop')
s = F.shot(V(341.85), 'night', (1, 1.06)); s.quiet = True
s.put(T('car', '#5E3A44', False, True), 1120, 800, 1.5)
s.tag('1986', 1560, 220, 96, V(341.95), 'fade', -3)
s = F.shot(V(344.05), 'day', (1, 1.04)); s.quiet = True
s.put(T('car', '#4E7C9A', True), 1240, 800, 1.45)
s.put(T('outline2'), 520, 690, 1.55, V(344.3), 'fade')
s.tag('1988', 300, 200, 96)
s = F.shot(V(346.4), 'day'); s.quiet = True
s.put(T('car', '#4E7C9A', True), 1240, 740, 2.5)
s.dim(V(346.95), 8, .55)
s.put(T('car', '#4E7C9A', True), 1240, 740, 2.5, V(346.95), 'cut', top=True, clip=(960, 720, 280))
s.ring(RED, 960, 720, 280, V(346.95), 'pop', lw=22)
s.tag('Found abandoned', 960, 320, 84, V(347.1), 'pop', -2)

# ---- 3. The blind spot
s = F.shot(V(347.85)); s.disc(TEAL)
s.swap([(V(347.85), H('open', 'talk', 'flat')), (V(348.85), H('fwd', 'talk', 'raise'))], 960, 690, 2.3)
s = F.shot(V(349.65), ('#3E5C8A', '#4A6A9B'))
s.put(T('microscope'), 620, 600, 1.7, V(349.75), 'pop')
s.put(T('flask'), 1300, 640, 1.8, V(350.1), 'pop')
s.put(T('no', 170), 960, 560, 2.2, V(350.9), 'stamp', top=True)
s = F.shot(V(352.0)); s.disc(TEAL, 960, 560, 430); s.put(H('chin', 'talk', 'flat'), 960, 980, 3.6)
s = F.shot(V(352.85), 'office', (1, 1.03))
s.walk(g(leg='walk1'), g(leg='walk2'), 200, 690, 1.55, V(352.85), V(354.65), 620, step=.17)
s.put(W('cop', 'hip', 'flat', 'flat'), 1180, 680, 1.9)
s.put(T('binoculars'), 1180, 484, 1.7, V(352.95), 'pop', top=False)
s.tag('Blind spot', 960, 960, 92, V(353.15), 'pop', -2)
s = F.shot(V(354.65), 'map-dark', (1.05, 1.12))
for (k, c, r_, dx, dy), t in zip((('will', '#26396B', 230, -120, -60), ('york', '#3F7A46', 230, 60, -60),
                                 ('c', '#5F86B0', 230, -20, 130), ('ragged', '#A2703F', 230, -110, -90)),
                                (354.75, 355.0, 355.25, 355.5)):
    x, y = mp(k); x += dx; y += dy
    s.disc(c, x, y, r_, V(t), 'pop'); s.ring(PAPER, x, y, r_, V(t), 'pop', lw=9)
s = F.shot(V(356.35), INKC)
for i, (t, c, n, l) in enumerate(((356.5, GREEN, 'treep', 'Federal park'), (358.45, '#C98F3C', 'roadsign', 'State highway'),
                                  (359.55, '#3E7F8A', 'court', 'Local counties'))):
    x = 40 + i * 626
    s.rect(x, 60, 588, 960, DARK)
    s.rect(x, 60, 588, 960, c, V(t), 'fade')
    s.put(T(n), x + 294, 480, 1.7 if n == 'treep' else 1.45, V(t), 'pop')
    s.tag(l, x + 294, 880, 62, V(t) + .08, 'pop', (-2, 2, -1)[i])

# ---- 4. Turf wars, silos, computers
s = F.shot(V(361.0), ('#B5533C', '#C2604A'))
s.put(T('folder-1-case_file'), 960, 620, 2.5, until=V(361.5))
s.put(T('half', -1), 944, 620, 2.5, V(361.5), 'cut', move=[(V(361.5), .35, -300, 60, 'power3.out')])
s.put(T('half', 1), 976, 620, 2.5, V(361.5), 'cut', move=[(V(361.5), .35, 300, -40, 'power3.out')])
s.tag('Who is in charge?', 960, 170, 100, V(361.15), 'pop', -2)
AG = [('fbi', 'FBI', 363.55), ('ranger', 'Park Service', 364.55), ('trooper', 'State Police', 365.8), ('sheriff', 'Sheriffs', 367.05)]
s = F.shot(V(362.95), 'lockers')
for i, (n, l, t) in enumerate(AG):
    s.put(W(n, 'cross' if i % 2 == 0 else 'hip', 'flat', 'flat'), 270 + i * 460, 590, 1.5, V(t), 'up', until=V(367.6))
    s.tag(l, 270 + i * 460, 1005, 54, V(t) + .1, 'pop', 0)
for i, (n, fl) in enumerate((('fbi', False), ('ranger', False), ('trooper', True), ('sheriff', True))):
    s.put(W(n, 'point', 'talk', 'angry'), 270 + i * 460, 590, 1.5, V(367.6), 'snap', flip=fl)
s = F.shot(V(368.1)); s.disc('#C98F3C', 960, 560, 430)
s.put(H('hip', 'flat', 'flat'), 960, 980, 3.6, until=V(368.75))
s.put(H('hip', 'talk', 'raise'), 960, 980, 3.6, V(368.75), 'snap')
s = F.shot(V(369.2), 'farm', (1, 1.03))
for i, (n, l, c) in enumerate((('fbi', 'FBI', '#C9B27C'), ('ranger', 'Park|Service', '#B7C08A'),
                               ('trooper', 'State|Police', '#A9BBC4'), ('sheriff', 'County|sheriffs', '#D3A878'))):
    x = 300 + i * 440
    s.put(T('silo', c, l), x, 520, 1.2, V(369.35 + i * .27), 'up')
    s.put(W(n, 'down', 'flat', ('flat', 'flat', 'angry', 'flat')[i]), x, 600, .95, V(370.5) + i * .06,
          'peek', clipr=(x - 190, 240, x + 190, 520))
s = F.shot(V(371.45), 'lockers')
s.put(W('ranger', 'hold', 'grit', 'angry'), 960, 640, 2.3)
s.put(T('folders'), 960, 770, 1.75, top=False)
s.tag('Mine.', 1500, 330, 120, V(371.95), 'pop', 5)
s = F.shot(V(372.7), 'data', (1, 1.03))
for i, (l, c) in enumerate((('FBI', '#26396B'), ('PARKS', '#3F5A3C'), ('STATE', '#5F86B0'), ('COUNTY', '#A2703F'))):
    s.put(T('crt', c, l), 270 + i * 460, 440, 1.2, V(372.75 + i * .14), 'pop')
s = F.shot(V(374.1), 'day', (1, 1.04))
s.put(T('sign', 0), 1300, 560, 1.5, V(374.3), 'drop')
s.put(W('trooper', 'chin', 'flat', 'worry'), 560, 660, 1.9)
s = F.shot(V(376.0), 'corridor')
for i in range(8):
    s.put(T('foot'), 250 + i * 190, (890, 950)[i % 2], 1.25, V(376.1) + i * .16, 'fade', rot=90)
s.walk(W('cop', 'fwd', 'smile', 'raise', leg='walk1'), W('cop', 'fwd', 'smile', 'raise', leg='walk2'),
       260, 620, 1.75, V(376.5), V(379.3), 980, step=.15)
s.put(T('lensprop'), 500, 590, 1.05, V(376.5), 'cut', move=[(V(376.5), 2.8, 980, 0)])
s.tag('A new lead', 520, 180, 84, V(377.75), 'pop', -2)
s = F.shot(V(379.25), 'corridor')
s.put(T('wall'), 1420, 540, 1.12)
s.put(W('cop', 'fwd', 'smile', 'raise', leg='run'), 300, 620, 1.75,
      move=[(V(379.25), .68, 700, 0, 'power1.in')], until=V(379.95))
s.put(W('cop', 'up', 'oh', 'shut'), 1010, 640, 1.75, V(379.95), 'cut', rot=-6)
s.put(T('stars'), 1000, 170, 1.3, V(380.1), 'pop', wob=(V(380.4), 1.8))
s.shake(V(379.95), 34)
s = F.shot(V(381.0), 'corridor', (1.0, 1.03))
s.put(T('wall'), 960, 600, 2.05)
s.put(H('open', 'flat', 'raise'), 1600, 860, 1.25, V(381.3), 'up', top=True)
s = F.shot(V(382.4), ('#3E5C8A', '#4A6A9B'))
s.put(T('evidence'), 960, 600, 2.0)
s.stamp('LOST', 960, 330, 230, V(383.0))
s = F.shot(V(383.65), INKC)
s.rect(0, 0, 1000, 1080, GREEN); s.rect(1040, 0, 880, 1080, '#C98F3C')
s.put(W('man_g', 'point', 'talk', 'flat'), 380, 680, 1.9)
s.put(W('woman_c', 'point', 'talk', 'flat'), 1540, 680, 1.9, flip=True)
s.put(T('cross'), 960, 420, 1.9, V(384.6), 'stamp', top=True)
s.tag('Never compared', 960, 960, 84, V(384.75), 'pop', -2)
s = F.shot(V(385.8), 'map-dark', (1.0, 1.03))
s.put(T('cabinet'), 300, 480, .95, V(385.95), 'drop')
s.put(T('cabinet-_7a6a4a-_94835c'), 1640, 480, .95, V(386.9), 'drop')
s.arrow(qcurve((470, 560), (960, 300), (1470, 560)), RED, 14, V(387.9), .9, dash=True)
s.tag('Miles apart', 960, 330, 92, V(388.7), 'pop', -2)

# ---- 5. He just keeps walking
s = F.shot(V(389.25), 'map-dark', (1.0, 1.05))
s.arrow(pl(m['lines']), PAPER, 5, dash=True)
s.walk(g(leg='walk1'), g(leg='walk2'), 260, 600, 1.7, V(389.25), V(393.0), 1320, step=.19)
s = F.shot(V(393.0)); s.disc('#B5533C', 960, 560, 430); s.put(H('hip', 'flat', 'angry'), 960, 980, 3.6)
s = F.shot(V(394.4), 'park')
s.put(W('fbi', 'pull', 'grit', 'angry'), 430, 690, 1.7, wob=(V(395.1), 1.8))
s.put(W('sheriff', 'pull', 'grit', 'angry'), 1490, 690, 1.7, flip=True, wob=(V(395.16), 1.8))
s.put(T('folder-1-case'), 960, 730, 1.15, wob=(V(395.1), 1.8), until=V(396.95))
s.put(T('half', -1), 955, 730, 1.15, V(396.95), 'cut', move=[(V(396.95), .3, -70, -20, 'power3.out')])
s.put(T('half', 1), 965, 730, 1.15, V(396.95), 'cut', move=[(V(396.95), .3, 70, -20, 'power3.out')])
s.tag('Turf wars', 960, 200, 100, V(396.4), 'pop', -2)
CP = (('1986', 'Cathleen Thomas and Rebecca Dowski'), ('1987', 'David Knobling and Robin Edwards'),
      ('1988', 'Keith Call and Cassandra Hailey'), ('1989', 'Annamaria Phelps and Daniel Lauer'))


def names(s, t=None):
    for i, (y, n) in enumerate(CP):
        yy = 150 + i * 200; tt = t + i * .42 if t is not None else None
        s.text(y, 150, yy, 64, GR, tt, 'cut' if t is None else 'fade', w=220, weight=600, top=False)
        s.text(n, 370, yy, 66, CR, tt, 'cut' if t is None else 'fade', w=1520, weight=750, top=False)


s = F.shot(V(397.8)); s.quiet = True; names(s, V(397.95))
s = F.shot(V(401.05), ('#7A6A4A', '#87764F'))
s.put(T('folder-1-'), 960, 580, 3.0)
s.stamp('UNSOLVED', 960, 600, 200, V(401.75))

# ---- 6. The reveal: everything stops
s = F.shot(R(0))
s.swap([(R(0), H('hip', 'flat', 'flat')), (R(.55), H('hip', 'flat', 'raise'))], 960, 980, 3.6)
s = F.shot(R(1.1), '#F0B43C')
s.text('Not any more.', 0, 400, 230, INKC, R(1.1), 'cut', w=1920, align='center', weight=900)
s = F.shot(R(2.65))
s.photo('wilmer', 610, 70, 640, 770, R(2.65), 'cut', pos='50% 20%')
s.put(W('wilmer', 'down', 'flat', 'flat'), 1390, 700, 1.7, R(4.9), 'peek')
s.layers.insert(0, s.layers.pop())
s.tag('Alan Wade Wilmer Sr.', 930, 905, 84, R(3.1), 'pop', -1)
s.put(T('arrow'), 400, 640, 1.5, R(3.35), 'pop', flip=True)
s.text('Police say\nit was him\nin three of\nthe four.', 80, 130, 68, CR, R(3.35), 'fade', w=500, weight=750)
s.src('Photo: FBI and Virginia State Police')
s = F.shot(R(6.9)); s.quiet = True; names(s)
for i, (c, l) in enumerate(((GREEN, 'Solved by DNA'), (GREEN, 'Solved by DNA'),
                            (PK, 'Allegedly him: no DNA'), (RED, 'Still unsolved'))):
    s.text(l, 372, 212 + i * 200, 42, c, R(7.1) + i * .4, 'fade', w=1000, weight=750)
s.src('He died in 2017 and was never tried. Sources: Virginia State Police, 2024; FBI, 2026')
s = F.shot(V(405.4), 'lockers')
for i, (n, l, t) in enumerate(AG):
    s.put(W(n, 'cross', 'flat', 'angry'), 270 + i * 460, 590, 1.5, flip=i % 2 == 0)
s = F.shot(V(406.6), ('#2F7F79', '#3A8E87'))
s.put(g('down'), 960, 560, 2.0)
s.put(T('shield'), 960, 810, 1.35, V(407.2), 'up', top=True)
s = F.shot(V(408.0), 'night', (1.02, 1.0))
s.put(g('down'), 960, 640, 1.7)
s.rect(0, 0, 1920, 1080, INKC, V(408.7), 'fade', top=True)
s.disc(CR, 902, 463, 17, V(408.7), 'cut', top=True, until=V(409.15))
s.disc(CR, 1018, 463, 17, V(408.7), 'cut', top=True, until=V(409.15))

# ---- end card
s = F.shot(V(409.35)); s.disc(TEAL, 560, 560, 400)
s.put(H('explain', 'smirk', 'raise'), 470, 745, 1.72, V(409.45), 'up')
s.text('Case closed?\nAlmost.', 1010, 372, 124, CR, V(409.75), 'fade', w=860, weight=900)
s.text('Style demo', 1014, 686, 54, GR, V(409.75), 'fade', w=700, weight=600)

if __name__ == '__main__':
    ffmpeg = sys.argv[1] if len(sys.argv) > 1 else None
    out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/demo3.mp4'
    audio = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
    print(len(F.shots), 'shots,', round(len(F.shots) / END * 60, 1), 'a minute')
    if ffmpeg:
        F.render(END, out, ffmpeg, audio)
    json.dump(dict(end=END, voice_end=V(409.18), a0=A0, cut=CUT - A0, gap=GAP,
                   quiet=[(s.t, (sorted(x.t for x in F.shots if x.t > s.t) + [END])[0])
                          for s in F.shots if s.quiet], sfx=sorted(F.sfx, key=lambda x: x[1])),
              open(B + '/sound-cues.json', 'w'))
    json.dump([round(s.t, 2) for s in F.shots], open(B + '/shots.json', 'w'))
