"""Things: each returns SVG around (0,0)."""
from cast import *
def no(r=170): k=r*.707; return f'<circle r="{r}" fill="none" stroke="{RED}" stroke-width="{r*.2}"/><path d="M{-k} {-k}L{k} {k}" stroke="{RED}" stroke-width="{r*.2}"/>'
def tick(): return f'<path d="M-70 4L-22 54L76 -58" fill="none" stroke="{GREEN}" stroke-width="34" stroke-linejoin="round" stroke-linecap="round"/>'
def cross(): return f'<path d="M-52 -52L52 52M52 -52L-52 52" fill="none" stroke="{RED}" stroke-width="34" stroke-linecap="round"/>'
def gradcap(): return f'<path d="M-64 -10V44Q0 78 64 44V-10Z" fill="#33363D"/><path d="M0 -62L140 -14L0 34L-140 -14Z" fill="#454952"/><path d="M0 -14L104 6V60" fill="none" stroke="{YEL}" stroke-width="7"/><rect x="94" y="56" width="20" height="36" fill="{YEL}"/>'
def microscope(): return f'<rect x="-130" y="180" width="260" height="42" rx="12" fill="#33363D"/><path d="M60 186Q170 60 70 -60" fill="none" stroke="#454952" stroke-width="44"/><rect x="-100" y="100" width="170" height="26" rx="6" fill="#454952"/><g transform="rotate(-22)"><rect x="-44" y="-190" width="76" height="200" rx="14" fill="#6B7078"/><rect x="-30" y="-236" width="48" height="56" fill="#33363D"/><rect x="-26" y="6" width="40" height="52" fill="{YEL}"/></g>'
def flask(c='#5DB3A6'): return f'<path d="M-34 -150H34V-60L110 110Q116 140 84 140H-84Q-116 140 -110 110L-34 -60Z" fill="#DCE7E4"/><path d="M-64 14H64L110 110Q116 140 84 140H-84Q-116 140 -110 110Z" fill="{c}"/><rect x="-46" y="-166" width="92" height="24" rx="8" fill="#9FB3B0"/><circle cx="-20" cy="70" r="13" fill="#fff" opacity=".6"/><circle cx="30" cy="100" r="9" fill="#fff" opacity=".6"/>'
def calendar(y): return f'<rect x="-230" y="-210" width="460" height="440" rx="18" fill="{PAPER}"/><path d="M-230 -90V-192Q-230 -210 -212 -210H212Q230 -210 230 -192V-90Z" fill="{RED}"/>'+''.join(f'<rect x="{x}" y="-248" width="26" height="76" rx="12" fill="#33363D"/>' for x in (-140,114))+txt(y,0,124,180)
def folder(w=1,label=''): return f'<rect x="-150" y="-118" width="290" height="60" rx="6" fill="#FFFDF4" transform="rotate(-2)"/><path d="M-170 -96V120Q-170 132 -158 132H158Q170 132 170 120V-76Q170 -88 158 -88H-20L-44 -122H-158Q-170 -122 -170 -110Z" fill="#DDC48A"/><path d="M-170 -52H170" stroke="#C4A768" stroke-width="5"/>'+(txt(label,0,50,58,'#6B4A33') if label else '')
def folders(n=5): return ''.join(f'<g transform="translate({(-8,10,-4,12,0,-10)[i%6]} {90-i*40})"><rect x="-130" y="-18" width="262" height="40" rx="5" fill="{("#DDC48A","#CFB377")[i%2]}"/><rect x="-120" y="-10" width="246" height="7" fill="#FFFDF4"/><rect x="60" y="-26" width="58" height="14" rx="4" fill="{("#DDC48A","#CFB377")[i%2]}"/></g>' for i in range(n))
def car(c='#C24B38',door=False,night=False):
    g='#26323A' if night else '#BFD9DC'
    s=f'<path d="M-330 40Q-332 -26 -270 -34L-190 -46L-112 -128Q-100 -140 -80 -140H96Q116 -140 130 -126L206 -44L292 -30Q330 -22 330 30V62H-330Z" fill="{c}"/><path d="M-160 -48L-92 -116H-14V-48Z M10 -48V-116H88Q102 -116 110 -106L164 -48Z" fill="{g}"/><path d="M-330 34H330V62H-330Z" fill="#00000030"/><rect x="24" y="-26" width="42" height="10" rx="5" fill="#00000060"/><path d="M-2 -120V56" stroke="#00000045" stroke-width="6"/>'
    s+=f'<rect x="-334" y="-12" width="30" height="26" rx="6" fill="{"#6B7078" if night else YEL}"/><rect x="306" y="-14" width="26" height="28" rx="6" fill="#8E2A1E"/>'
    if door: s+=f'<path d="M-160 -48L-92 -116H-6V56H-150Z" fill="#1A1613"/><path d="M-160 -44L-262 -6V104L-150 62Z" fill="{c}"/><path d="M-160 -44L-262 -6V44L-156 10Z" fill="{g}"/><path d="M-160 -44L-262 -6V104L-150 62Z" fill="none" stroke="#00000055" stroke-width="6"/>'
    for x in (-206,212): s+=f'<circle cx="{x}" cy="62" r="60" fill="#1D1F25"/><circle cx="{x}" cy="62" r="28" fill="#B9B4A5"/>'
    return s
def silo(c,label): return f'<path d="M-130 -190Q-130 -320 0 -320Q130 -320 130 -190Z" fill="#8C979C"/><rect x="-130" y="-200" width="260" height="600" fill="{c}"/>'+''.join(f'<path d="M-130 {y}H130" stroke="#00000022" stroke-width="8"/>' for y in range(-100,400,96))+f'<rect x="-94" y="-150" width="188" height="190" rx="94" fill="#1D1F25"/><rect x="-112" y="150" width="224" height="{70 if "|" not in label else 116}" rx="8" fill="{PAPER}"/>'+''.join(txt(l,0,200+i*46,44) for i,l in enumerate(label.split('|')))
def crt(c,label,line='NO MATCH'):
    return f'<path d="M-170 -170H170L186 130H-186Z" fill="#D8CDB0"/><rect x="-138" y="-138" width="276" height="210" rx="22" fill="#12211C"/><rect x="-60" y="130" width="120" height="30" fill="#BBAF90"/><rect x="-150" y="158" width="300" height="34" rx="10" fill="#D8CDB0"/><circle cx="138" cy="102" r="9" fill="{GREEN}"/><rect x="-120" y="88" width="150" height="26" fill="{c}"/>'+''.join(f'<text x="0" y="{-50+i*56}" font-family="DejaVu Sans Mono,monospace" font-weight="700" font-size="{52 if i else 44}" text-anchor="middle" fill="#74E0A0">{l}</text>' for i,l in enumerate((label,line)))
def wall():
    s='<rect x="-190" y="-500" width="380" height="1000" fill="#A8583F"/>'
    for r in range(13): s+=''.join(f'<rect x="{x}" y="{-496+r*77}" width="118" height="69" fill="{("#BD6A4E","#B3614A","#C47556")[(r*3+i)%3]}"/>' for i,x in enumerate(range(-186 if r%2==0 else -248,186,126)) if x>-200 and x+118<200)
    return s+f'<rect x="-168" y="-250" width="336" height="230" rx="10" fill="{PAPER}"/>'+txt('Form 27-B',0,-172,54)+txt('Please wait',0,-104,46,GR)+txt('here.',0,-52,46,GR)
def evidence(): return f'<path d="M-220 -90H220V150H-220Z" fill="#C49A63"/><path d="M-220 -90L-280 -160H-60L0 -90Z M220 -90L280 -160H60L0 -90Z" fill="#D9B077"/><rect x="-170" y="-20" width="340" height="96" fill="{PAPER}"/>'+txt('EVIDENCE',0,48,58,RED)
def cabinet(c='#5E7F8C',d='#7399A6',n=3): return f'<rect x="-130" y="-230" width="260" height="{30+n*190}" fill="{c}"/>'+''.join(f'<rect x="-108" y="{-205+i*190}" width="216" height="168" fill="{d}"/><rect x="-36" y="{-150+i*190}" width="72" height="18" rx="9" fill="{INK}"/><rect x="-46" y="{-108+i*190}" width="92" height="40" fill="{PAPER}"/>' for i in range(n))
def clock(h='4',): return f'<circle r="120" fill="{PAPER}"/><circle r="120" fill="none" stroke="#33363D" stroke-width="16"/><path d="M0 0V-76M0 0L52 30" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
def bubble(inner='',w=1): return f'<path d="M-190 10Q-230 -110 -110 -130Q-60 -210 40 -176Q160 -200 176 -96Q246 -20 160 50Q110 120 10 92Q-120 130 -190 10Z" fill="{PAPER}"/><circle cx="-90" cy="140" r="26" fill="{PAPER}"/><circle cx="-130" cy="196" r="15" fill="{PAPER}"/>'+inner
def ask(c=RED): return txt('?',0,60,230,c)
def lensprop(): return f'<path d="M70 70L190 190" stroke="#7A4A2E" stroke-width="42" stroke-linecap="round"/><circle r="100" fill="#DCE7E4" fill-opacity=".55" stroke="#6B7078" stroke-width="26"/>'
def binoculars(): return '<path d="M-74 -26H74V26H-74Z" fill="#454952"/><circle cx="-40" cy="0" r="36" fill="#33363D"/><circle cx="40" cy="0" r="36" fill="#33363D"/><circle cx="-40" cy="0" r="20" fill="#9FC4CF"/><circle cx="40" cy="0" r="20" fill="#9FC4CF"/>'
def mapsheet(): return f'<path d="M-250 -150L-84 -176L84 -150L250 -176V120L84 146L-84 120L-250 146Z" fill="{PAPER}"/><path d="M-84 -176V120M84 -150V146" stroke="#D8CDB0" stroke-width="6"/><path d="M-210 60Q-120 -40 -40 20T120 -30T214 -110" fill="none" stroke="{RED}" stroke-width="12" stroke-dasharray="26 18"/><path d="M-220 -90Q-120 -60 -100 -150M20 130Q60 40 220 60" fill="none" stroke="{TEAL}" stroke-width="9"/>'
def badge(c,t): return f'<path d="M0 -120L104 -84V20Q104 100 0 140Q-104 100 -104 20V-84Z" fill="{c}"/>'+txt(t,0,34,64,CR)
def shield(): return f'<path d="M0 -330L290 -230V60Q290 270 0 390Q-290 270 -290 60V-230Z" fill="#6B7078"/><path d="M0 -290L254 -202V54Q254 238 0 346Z" fill="#7E858E"/><g transform="translate(-118 -110) scale(.86)">{badge("#26396B","FBI")}</g><g transform="translate(118 -110) scale(.86)">{badge("#3F5A3C","NPS")}</g><g transform="translate(-104 130) scale(.86)">{badge("#5F86B0","VSP")}</g><g transform="translate(104 130) scale(.86)">{badge("#A2703F","CO.")}</g>'
def sign(a):  # four arrows, four theories
    s='<rect x="-14" y="-260" width="28" height="640" fill="#7A4A2E"/>'
    for i,(d,c) in enumerate(((1,'#26396B'),(-1,'#3F5A3C'),(1,'#5F86B0'),(-1,'#A2703F'))):
        y=-250+i*112; s+=f'<path d="M{-110*d} {y}H{200*d}L{256*d} {y+44}L{200*d} {y+88}H{-110*d}Z" fill="{c}"/>'+txt(('This way','That way','Over here','No, here')[i],50*d,y+62,50,CR)
    return s
def treep(k=1): return '<rect x="-16" y="60" width="32" height="130" fill="#7A4A2E"/><path d="M0 -190L110 -10H64L140 110H-140L-64 -10H-110Z" fill="#4F7F55"/>'
def roadsign(): return f'<path d="M0 -170Q60 -150 120 -170Q170 -60 130 40Q100 130 0 180Q-100 130 -130 40Q-170 -60 -120 -170Q-60 -150 0 -170Z" fill="{PAPER}"/><path d="M0 -146Q56 -128 108 -144Q146 -54 112 32Q84 110 0 152Q-84 110 -112 32Q-146 -54 -108 -144Q-56 -128 0 -146Z" fill="{BLUE}"/>'+txt('STATE',0,-60,50,CR)+txt('HWY',0,40,80,CR)
def court(): return f'<path d="M-180 -60L0 -170L180 -60Z" fill="#E6D9B4"/><rect x="-164" y="-60" width="328" height="24" fill="#C9B88C"/>'+''.join(f'<rect x="{x}" y="-36" width="36" height="150" fill="#E6D9B4"/>' for x in (-144,-62,26,108))+f'<rect x="-150" y="-36" width="300" height="150" fill="#8A6F4A" opacity=".35"/><rect x="-186" y="114" width="372" height="34" fill="#C9B88C"/>'
def stars(): return ''.join(star(x,y,r) for x,y,r in ((-120,10,38),(-46,-50,30),(40,-54,42),(120,4,32)))
def outline2(): # two people who are not there any more
    f=lambda x,k:f'<path transform="translate({x} 0) scale({k})" d="M-70 140V10Q-66 -30 -46 -40Q-76 -60 -76 -108Q-76 -186 0 -186Q76 -186 76 -108Q76 -60 46 -40Q66 -30 70 10V140V226H14V160H-14V226H-70Z" fill="#FBF6E622" stroke="{PAPER}" stroke-width="9" stroke-dasharray="26 18" stroke-linejoin="round"/>'
    return f(-110,1)+f(100,.94)
def arrow(): return f'<path d="M150 -90Q20 -110 -70 20" fill="none" stroke="{RED}" stroke-width="24" stroke-linecap="round"/><path d="M-108 74L-116 -18L-28 28Z" fill="{RED}" stroke="{RED}" stroke-width="10" stroke-linejoin="round"/>'
def half(d): # a torn half of one file
    z='L6 -80L-14 -40L10 0L-10 44L12 84L0 124'
    return f'<path d="M0 -124{z}H{158*d}Q{170*d} 124 {170*d} 112V-112Q{170*d} -124 {158*d} -124Z" fill="#DDC48A"/><path d="M{6*d} -52H{170*d}" stroke="#C4A768" stroke-width="5"/>'+txt('CASE' if d<0 else 'FILE',84*d,50,54,'#6B4A33')
def foot(): return '<ellipse cx="0" cy="-10" rx="15" ry="24" fill="#2B2320"/><ellipse cx="0" cy="28" rx="11" ry="12" fill="#2B2320"/>'
def lamp(): return ''
