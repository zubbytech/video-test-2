"""The four individuals this film follows, plus two extra faces for crowd variety.

Drawn with the same cast2 machinery, so they match every other figure on screen.
Run:  python3 brand/cartoon/people.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast2
from cast2 import person, PEOPLE, OUTD

NEW = {
    # key: coat, trousers, hat, skin, hair, detail
    'v_mall':     dict(coat=(72, 116, 134, 255),  tr=(58, 62, 70, 255),  hat=None, hc=None, skin='light', hair='blond', hstyle='long'),
    'v_commuter': dict(coat=(104, 116, 88, 255),  tr=(52, 56, 62, 255),  hat=None, hc=None, skin='mid',   hair='dark'),
    'v_festival': dict(coat=(178, 96, 62, 255),   tr=(64, 66, 74, 255),  hat=None, hc=None, skin='light', hair='brown'),
    'v_cafe':     dict(coat=(186, 152, 84, 255),  tr=(70, 70, 78, 255),  hat=None, hc=None, skin='deep',  hair='dark', hstyle='long'),
    'woman_d':    dict(coat=(132, 122, 148, 255), tr=(62, 62, 68, 255),  hat=None, hc=None, skin='mid',   hair='brown', hstyle='long'),
    'man_h':      dict(coat=(96, 108, 118, 255),  tr=(70, 68, 66, 255),  hat='cap', hc=(72, 82, 94, 255), skin='light', hair='dark'),
    'teen':       dict(coat=(150, 132, 96, 255),  tr=(80, 76, 70, 255),  hat=None, hc=None, skin='mid',   hair='dark', hstyle='short'),
    'elder':      dict(coat=(120, 110, 100, 255), tr=(78, 74, 70, 255),  hat=None, hc=None, skin='light', hair='grey'),
}
PEOPLE.update(NEW)

if __name__ == '__main__':
    made = 0
    for k in NEW:
        for pose, arms, mood in [('stand', 'down', 'flat'), ('walk', 'down', 'flat'),
                                 ('stand', 'up', 'worry'), ('stand', 'chest', 'angry')]:
            n = f'{k}-{pose}-{arms}-{mood}'
            person(k, mood=mood, pose=pose, arms=arms).save(f'{OUTD}/{n}.png')
            made += 1
    print('new figures', made, '->', OUTD)
