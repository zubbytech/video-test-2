"""Places: 1920x1080 pictures. The floor line is at 800 unless noted."""
from props import *
import random
def P(x,y,k,s,f=1): return f'<g transform="translate({x} {y}) scale({k*f} {k})" filter="url(#paper)">{s}</g>'
def room(wall='#7FA8A3',floor='#B5835A',trim='#6B4A33'): return f'<rect width="1920" height="1080" fill="{wall}"/><rect y="800" width="1920" height="280" fill="{floor}"/><rect y="784" width="1920" height="18" fill="{trim}"/>'
board='<rect x="-250" y="-190" width="500" height="340" fill="#C98F55"/><rect x="-200" y="-150" width="120" height="140" fill="#FFFDF4"/><rect x="60" y="-120" width="150" height="110" fill="#FFFDF4"/><rect x="-60" y="20" width="110" height="90" fill="#FFFDF4"/><path d="M-140 -80L135 -65L-5 65Z" fill="none" stroke="#D9483B" stroke-width="6"/>'
def office(): return room()+P(960,300,1.25,board)+P(1690,430,1,cabinet())+P(230,330,.9,clock())
def lockers(): return room('#D9A94E','#8A5A3C','#6B4426')+''.join(P(x,430,1,cabinet('#7A6A4A','#94835C')) for x in (190,470,1450,1730))
def dataroom(): return room('#2F5F66','#22444A','#18343A')+'<rect y="640" width="1920" height="60" fill="#8A5A3C"/><rect y="700" width="1920" height="100" fill="#6B4426"/>'
def corridor(): return room('#C9B27C','#8C6B4A','#6B4A33')+''.join(f'<rect x="{x}" y="230" width="230" height="556" fill="#9A6B45"/><rect x="{x+26}" y="260" width="178" height="150" fill="#D8E6E4"/><circle cx="{x+196}" cy="530" r="13" fill="{YEL}"/>' for x in (110,560,1010))
def hills(sky='#A9D3D6',a='#8DB56B',b='#6E9A52',sun=True):
    s=f'<rect width="1920" height="1080" fill="{sky}"/>'+('<circle cx="1560" cy="210" r="90" fill="#F6D27A"/>' if sun else '')
    return s+f'<path d="M0 700Q420 520 900 680T1920 640V1080H0Z" fill="{a}"/><path d="M0 800Q600 740 1100 800T1920 780V1080H0Z" fill="{b}"/>'
def park(): return hills()+''.join(P(x,y,k,treep()) for x,y,k in ((130,560,1.3),(420,640,.8),(1500,600,1),(1780,540,1.4)))
def road(night=False):
    if night:
        random.seed(4); s='<rect width="1920" height="1080" fill="#1C2A4A"/>'+''.join(f'<circle cx="{random.randint(0,1920)}" cy="{random.randint(0,420)}" r="{random.choice((2,3,4))}" fill="#F2E9D0" opacity=".8"/>' for _ in range(60))+'<circle cx="420" cy="210" r="86" fill="#F2E9D0"/><circle cx="458" cy="188" r="76" fill="#1C2A4A"/>'
        s+='<path d="M0 640Q500 560 1000 640T1920 600V1080H0Z" fill="#16213A"/>'+''.join(f'<path transform="translate({x} {y}) scale({k})" d="M0 -190L110 -10H64L140 190H-140L-64 -10H-110Z" fill="#101A2E"/>' for x,y,k in ((140,540,1.7),(400,600,1.1),(700,620,1),(1300,600,1.2),(1600,560,1.6),(1830,520,1.9)))
        return s+'<rect y="780" width="1920" height="300" fill="#2A2F3C"/>'+''.join(f'<rect x="{x}" y="1000" width="170" height="16" fill="#8C8A7C"/>' for x in range(-40,1920,330))
    return hills(sun=False)+''.join(P(x,y,k,treep()) for x,y,k in ((120,520,1.7),(420,560,1.2),(1340,560,1.3),(1640,520,1.6),(1860,540,1.3)))+'<rect y="780" width="1920" height="300" fill="#7C7D80"/><rect y="768" width="1920" height="16" fill="#C9BE9A"/>'+''.join(f'<rect x="{x}" y="1000" width="170" height="16" fill="{PAPER}"/>' for x in range(-40,1920,330))
def farm(): return hills('#F3D9A0','#C9B458','#A8923F')+'<path d="M0 860H1920" stroke="#7A4A2E" stroke-width="12"/>'+''.join(f'<rect x="{x}" y="820" width="20" height="110" fill="#7A4A2E"/>' for x in range(60,1920,260))
def burst(c,d):
    import math
    r=''.join(f'<path d="M0 0L{1500*math.cos(a):.0f} {1500*math.sin(a):.0f}L{1500*math.cos(a+math.pi/18):.0f} {1500*math.sin(a+math.pi/18):.0f}Z" fill="{d}"/>' for a in [i*math.pi/9 for i in range(18)])
    return c,r
DEFS='''<defs><filter id="paper" x="-20%" y="-20%" width="140%" height="140%"><feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d"/><feFlood flood-color="#FBF6E6"/><feComposite in2="d" operator="in" result="o"/><feDropShadow in="o" dx="5" dy="7" stdDeviation="4" flood-color="#000" flood-opacity=".4" result="sh"/><feMerge><feMergeNode in="sh"/><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'''
