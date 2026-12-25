"""Builds every scene of the video. Run: python3 build.py, then render in ../edit."""
from kit import *
import math
V=[]; END=602.25
SIL='M20 760V600C20 480 120 430 215 408C260 397 270 362 260 334C220 300 198 244 198 184C198 84 262 16 350 16C438 16 502 84 502 184C502 244 480 300 440 334C430 362 440 397 485 408C580 430 680 480 680 600V760Z'
def sil(x,y,h,fill='#33363B',stroke=None,sw=0): k=h/760; return f'<path transform="translate({x-350*k:.1f} {y-h}) scale({k:.4f})" d="{SIL}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw/k:.1f}"' if stroke else '')+'/>'
def foot(x,y,a,k=1,fill=CREAM): return f'<g transform="translate({x:.0f} {y:.0f}) rotate({a}) scale({k})"><ellipse cx="0" cy="-15" rx="11" ry="20" fill="{fill}"/><ellipse cx="0" cy="22" rx="9" ry="11" fill="{fill}"/></g>'
def chute(x,y,k,sewn=False):
    s=f'<g transform="translate({x} {y}) scale({k})" stroke="{CREAM}" stroke-width="{6/k:.1f}">'
    s+='<path d="M-110 0C-110 -150 110 -150 110 0C80 -24 56 -24 37 0C16 -24 -16 -24 -37 0C-56 -24 -80 -24 -110 0Z" fill="#24262A"/><path d="M-110 0L0 150M-37 0L0 150M37 0L0 150M110 0L0 150"/><rect x="-17" y="146" width="34" height="42" fill="#24262A"/>'
    if sewn: s+=''.join(f'<path d="M{q} -58l26 26m0 -26l-26 26"/>' for q in range(-88,80,38))
    return s+'</g>'
def z13(x,y,step,size,parts=False):
    out=[]
    for k,c in enumerate('AENXOKOMOLNAM'):
        cx=x+k*step;r=size*.33;cy=y-size*.35;w=size*.08
        if c in 'XO':
            o=f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{CREAM}" stroke-width="{w}"/>'
            o+=f'<path d="M{cx} {cy-r*1.3}V{cy+r*1.3}M{cx-r*1.3} {cy}H{cx+r*1.3}" stroke="{CREAM}" stroke-width="{w}"/>' if c=='X' else f'<circle cx="{cx}" cy="{cy-r*.42}" r="{r*.27}" fill="{CREAM}"/><circle cx="{cx}" cy="{cy+r*.42}" r="{r*.27}" fill="{CREAM}"/>'
        elif c=='L': o=f'<path d="M{cx-r*.7} {cy+r}H{cx+r*.6}V{cy-r}" stroke="{CREAM}" stroke-width="{w}"/>'
        else: o=svgt(c,cx,y,size,600,'middle')
        out.append(o)
    return out if parts else ''.join(out)
SCRAP='M4 14L58 6 120 12 190 3 262 10 330 4 396 12 404 60 398 118 405 158 340 164 270 158 196 168 118 160 60 168 6 160 10 104 2 60Z'
def scrap(x,y,k,txt=True): return f'<g transform="translate({x} {y}) scale({k})"><path d="{SCRAP}" fill="{CREAM}"/>'+(svgt('Tamám Shud',204,104,58,700,'middle',INK) if txt else '')+'</g>'
def house(x,y,k,win=None):   # section through a farmhouse, base centre at x,y
    s=f'<g transform="translate({x} {y}) scale({k})" stroke="{CREAM}" stroke-width="{6/k:.1f}" fill="#17191C"><path d="M-330 0V-250L0 -470L330 -250V0Z"/><path d="M-330 -250H330M-60 -250V0M180 -250V0"/><path d="M170 -357V-440H215V-327" />'
    return s+'</g>'
def board(x,y,w,h): return f'<path d="M{x+w*.18} {y+h}V{y+h+190}M{x+w*.82} {y+h}V{y+h+190}" stroke="{GREY}" stroke-width="16"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#17191C" stroke="{CREAM}" stroke-width="7"/>'
def finger(x,y,k):
    s=f'<g transform="translate({x} {y}) scale({k})" stroke="{CREAM}" stroke-width="9" stroke-linecap="round">'
    for i in range(1,8):
        rx=i*24;ry=i*31; d=f'M{-rx} {30+i*16}V0A{rx} {ry} 0 0 1 {rx} 0V{30+i*20}'; s+=f'<path d="{d}" stroke-dasharray="{120+i*37} {16+i*2} {60+i*21} 14"/>'
    return s+'</g>'
def dna(x,y,L,amp,n=22):
    s='';a='';b=''
    for i in range(121):
        t=i/120; yy=y+L*t; p=t*math.pi*5; a+=('M' if i==0 else 'L')+f'{x+amp*math.sin(p):.1f} {yy:.1f}'; b+=('M' if i==0 else 'L')+f'{x-amp*math.sin(p):.1f} {yy:.1f}'
    r=''.join(f'M{x+amp*math.sin((i+.5)/n*math.pi*5):.1f} {y+L*(i+.5)/n:.1f}H{x-amp*math.sin((i+.5)/n*math.pi*5):.1f}' for i in range(n)); return a,b,r
def card(sec,t,name,cur,sub=None,subt=None,frm=None):
    s=sec.shot(t); s.text(name,192,340,1540,168 if len(name)<18 else 146,t+.45)
    if sub: s.text(sub,198,560,1400,60,subt or t+1,GREY,450)
    X=lambda n:208+(n-1)*376; f=frm or max(cur-1,1)
    s.svgb.append(f'<path d="M208 800H1712" stroke="{LINE}" stroke-width="6"/>'+''.join(f'<circle cx="{X(n)}" cy="800" r="12" fill="{CREAM if n<cur or cur==1 and frm else "#6B6F76"}"/>' for n in range(1,6)))
    if f>1 and cur>f: s.svgb.append(f'<path d="M208 800H{X(f)}" stroke="{CREAM}" stroke-width="6"/>')
    if frm: s.svgb.append(f'<path d="M208 800H1712" stroke="{CREAM}" stroke-width="6"/>')
    elif cur>1: s.line(f'M{X(f)} 800H{X(cur)}',t+.9,1.2)
    i=s.id(); s.svgb.append(f'<circle id="{i}" cx="{X(f)}" cy="800" r="24" fill="{CREAM}"/>')
    if f!=cur: s.fx.append(['p',i,t+.9,1.2 if not frm else 1.8,X(cur)-X(f),0])
    return s
ARCH='Source: Bavarian State Archives, 2026, from the police file'

# ---------------------------------------------------------------- title and Hinterkaifeck, part 1
S=Section('h1',0,79.0,V)
s=S.shot(0); s.text('Five famous cold cases',192,330,1560,150,0,d=.01); s.text('that remain unsolved.',192,500,1560,150,at('that',1)); 
card(S,3.85,'Hinterkaifeck',1,'Germany, 30 March 1922',6.3)
s=S.shot(8.6); p=s.map('germany'); s.pt(p['munich'],'Munich',9.2,28,40); s.pt(p['farm'],'Hinterkaifeck',at('bavaria',9)-.2,-32,8,'end',54,18); s.text('A lone farm\nin Bavaria',192,360,800,132,at('solitary',9))
s=S.shot(12.95)
s.face('gruber',900,110,840,752,at('andreas',12.5)-.1,pos='50% 50%')
for n,y,t,q in (('Andreas Gruber',250,at('andreas',12.5),92),('His wife',385,at('wife',14),72),('His daughter',500,at('daughter',14),72),('Her two children',615,at('two',15.2),72)): s.g(svgt(n,192,y,q,600),t)
s.src('Thought to be Andreas (right) and his daughter Viktoria, about 1900. Experts are not certain.',14.0,1540)
s=S.shot(17.3); s.art('farm',1.02,1.10,70,62)
s=S.shot(at('set',21.4)-.2); s.art('footprints',1.0,1.09,58,45)
s=S.shot(at('these',24)-.2)
r='';import random; random.seed(4)
for k in range(26): x=130+random.random()*230;y=130+k*31; r+=f'<path d="M{x:.0f} {y:.0f}l-34 58h68Z" stroke="{GREY}" stroke-width="4" fill="#17191C"/>'
s.g(r+svgt('Trees',150,1010,44,450,fill=GREY),24.3); s.g(f'<rect x="1390" y="330" width="330" height="250" fill="{DG}" stroke="{CREAM}" stroke-width="6"/><path d="M1390 420V490" stroke="{INK}" stroke-width="14"/>'+svgt('Engine shed',1555,650,48,500,'middle'),24.5)
t0=at('lead',24.4)
for k in range(17):
    q=k/16; x=430+q*900; y=720-q*265+math.sin(q*3)*36; s.g(foot(x,y+(17 if k%2 else -17),74,1.0),round(t0+k*.19,2),.25)
s.text('He said none led away.',430,110,1400,104,at('no',27)); s.src('What Gruber told his neighbours. '+ARCH.replace('Source: ',''),25.2,1400,430)
s=S.shot(at('he',30.1)-.2); s.art('footprints',1.45,1.62,68,30,label=True)
s=S.shot(at('soon',33.5)-.25)
s.g(house(1290,860,1.25),34.0); s.text('Steps in\nthe attic',192,330,800,132,at('attic',36)-.8)
for k in range(8): s.g(foot(1090+k*58,500+(9 if k%2 else -9),90,.62),round(at('distinct',37.6)+k*.36,2),.2)
s.src('What Gruber told his neighbours. '+ARCH.replace('Source: ',''),37.5)
s=S.shot(at('climbs',40.3)-.3); s.art('attic',1.0,1.08,28,60); s.text('Nobody there.',1010,250,800,112,at('empty',44)-.3)
s=S.shot(at('he',45.9)-.2); s.text('He turned down help.\nHe had a gun.',192,340,1500,140,at('turns',46)); s.src(ARCH)
a=at('then',48.6); s=S.shot(a-.25); s.art('arrival',1.0,1.06,42,55,'topp'); s.text('Maria Baumgartner, the new maid',192,120,1500,92,at('maria',49.5)-.2)
s=S.shot(at('her',52.8)-.2); s.art('arrival',1.35,1.46,45,60,'topp')
i=s.text('Her sister went home.',192,120,1500,92,at('departing',54)-.2)
s=S.shot(at('four',60)-.25); s.timeline([dict(a='31 March 1922',b='The family',c='is last seen alive',t=60.6),dict(a='4 April',b='Neighbours go',c='to the farm',t=at('neighbors',63)-.2)],560); s.src(ARCH)
s=S.shot(at('what',67)-.25); s.art('barn-door',1.0,1.08,85,55); s.text('Six people\nwere dead.',192,330,1000,140,at('nightmare',69)-.3)
s=S.shot(at('tragedy',73.6)-.4); s.art('cows',1.0,1.07,50,45)

# ---------------------------------------------------------------- D.B. Cooper
S=Section('cooper',79.0,159.3,V); FBI='Source: FBI'
card(S,79.0,'D.B. Cooper',2)
s=S.shot(at('mystery',82.4)-.6); s.text('Nobody died.',192,340,1500,150,at('nobody',83)); s.text('At least, not that we know of.',192,540,1500,92,84.1,GREY)
s=S.shot(at('november',86.4)-.3); s.text('24 November 1971',192,430,1600,168,86.8)
a=at('a',88.1); s=S.shot(a-.3); s.photo('cooper-sketch',1180,130,530,800,a); s.text('“Dan Cooper”',192,330,950,132,at('dan',89)); s.text('The name he gave for his ticket',196,500,900,56,at('dan',89)+.8,GREY,450); s.src('FBI artist’s sketch')
t=at('flight',90.5); s=S.shot(t-.3); p=s.map('nw'); s.pt(p['portland'],'Portland',t); s.pt(p['seattle'],'Seattle',at('seattle',92)-.2); s.mline(f'M{p["portland"][0]} {p["portland"][1]-22}Q{p["portland"][0]-60} 560 {p["seattle"][0]-8} {p["seattle"][1]+24}',at('seattle',92)-.4,2); s.text('A short\nflight north',192,360,800,132,at('seattle',92)+.3)
s=S.shot(at('once',95.9)-.2); s.art('cabin',1.0,1.09,48,52,'left'); 
i=s.text('The note said\nhe had a bomb.',150,680,900,88,at('note',96.5)+.3); s.src(FBI,at('note',96.5)+.9,x=154)
s=S.shot(at('his',100)-.2); s.text('$200,000',192,130,900,180,at('200',102)); s.text('and four parachutes',200,335,1000,76,at('and',102.6))
for k in range(4): s.g(chute(330+k*400,640,1.0),round(at('four',103)-.1+k*.14,2),.3)
s.src(FBI)
s=S.shot(at('after',104.8)-.1); p=s.map('nw'); s.pt(p['seattle'],'Seattle',at('seattle',105.5)-.1); s.mline(f'M{p["seattle"][0]} {p["seattle"][1]+24}Q{p["seattle"][0]+20} 620 {p["south"][0]} 1100',at('commands',107.5),2.6); s.text('The passengers\nget off.\nHe doesn’t.',192,340,760,92,at('releases',106.5))
s.src(FBI)
s=S.shot(at('somewhere',109.9)-.2); s.art('jet',1.0,1.10,55,46)
s=S.shot(at('jumping',115.5)-.2); s.art('jump',1.0,1.12,68,60); s.text('He was never\nseen again.',150,420,900,104,at('despite',118)-.1)
b=at('b',121.9); s=S.shot(b-.3); s.text('D.B. Cooper',192,250,1000,160,b,); s.photo('cooper-sketch',1240,130,500,756,b); s.text('He said “Dan Cooper”. A news report got the name wrong.',196,500,920,64,122.6,None,450,lh=1.25); s.src('Sketch and source: FBI',123.2)
s=S.shot(at('was',126.1)-.2); s.text('A skilled parachutist?',192,150,1600,112,126.4)
for k in range(4): s.g(chute(360+k*400,580,1.2,False),126.8+k*.12,.4)
t=at('sewn',131); s.g(f'<g transform="translate(1560 580) scale(1.2)" stroke="{CREAM}" stroke-width="6">'+''.join(f'<path d="M{q} -62l22 22m0 -22l-22 22"/>' for q in range(-86,74,36))+'</g>',t); s.g(svgt('One was a dummy, sewn shut.',1790,875,56,500,'end'),t+.1); s.src(FBI)
s=S.shot(at('years',134)-.3); s.photo('cooper-cash',1040,150,740,704,at('rotting',137.4)-.3); s.text('1980',192,250,800,190,at('1980',134.4)); s.text('A boy finds $5,800 of the ransom by the Columbia River.',198,490,760,64,at('young',135.8),None,450,lh=1.25); s.src('Photo and source: FBI',at('young',135.8)+.6)
s=S.shot(at('a',141.2)-.2); s.photo('cooper-tie',880,170,880,640,at('tie',141.8)-.4,pos='30% 50%'); s.text('The tie\nhe left\nbehind',192,250,640,120,at('tie',141.8)); s.text('It held DNA, but too many people had touched it.',196,680,620,52,at('yielded',143)-.2,None,450,lh=1.25); s.src('Photo: FBI. DNA: former FBI agent Larry Carr, 2026',at('yielded',143)+.4)
a=at('between',147.5); s=S.shot(a-.2); s.photo('cooper-tie',192,250,480,440,at('tie',147.8),pos='30% 50%'); s.photo('cooper-cash',720,250,480,440,at('decaying',148.5)); s.g(f'<rect x="1248" y="250" width="480" height="440" fill="{DG}"/>'+chute(1488,430,1.35),at('discarded',149.5))
for x,w,l in ((192,at('tie',147.8),'A tie'),(720,at('decaying',148.5),'Some of the cash'),(1248,at('discarded',149.5),'A parachute')): s.text(l,x,730,480,52,w+.2,None,500)
s=S.shot(at('walked',151.5)-.6); s.art('jump',1.3,1.45,68,62)

# ---------------------------------------------------------------- Somerton Man
S=Section('somerton',159.3,234.3,V); SAR='Source: State Records of South Australia'
card(S,159.3,'The Somerton Man',3)
s=S.shot(at('begins',162)-.1); p=s.map('australia'); s.pt(p['adelaide'],'Adelaide',at('beach',165.4)); s.text('1 December\n1948',192,360,700,108,at('1st',163)-.1)
s=S.shot(at('a',168.7)-.2); s.art('beach',1.0,1.08,35,60)
s=S.shot(at('looking',171.3)-.2); s.photo('bust',0,0,1620,1080,171.4,folder='people'); s.text('The plaster\ncast police\nmade of him',1150,170,650,108,171.5); s.src('Photo: ABC News Australia',172.2,520,1270)
s=S.shot(at('there',174.1)-.2); s.text('No name.\nNo papers.',192,200,1000,132,at('no',174.4))
t=at('label',176.8)
s.g(f'<path d="M940 210H1780V900H940Z" fill="#17191C"/><path d="M940 210C1120 400 1600 400 1780 210M940 268C1130 460 1590 460 1780 268" stroke="{CREAM}" stroke-width="6"/><path d="M940 900V210M1780 900V210" stroke="{LINE}" stroke-width="4"/>',174.6)
i=s.g(f'<rect x="1140" y="500" width="440" height="200" fill="{DG}" stroke="{CREAM}" stroke-width="5"/>'+svgt('Maker’s name',1360,618,54,600,'middle',GREY),175.0); s.out(i,at('removed',178.5),.6)
s.g(''.join(f'<path d="M{1140+k*62} {500 if k%2 else 486}l{9-k*2} 26M{1140+k*62} {700 if k%2 else 690}l{k*2-7} 26" stroke="{GREY}" stroke-width="4"/>' for k in range(8)),at('removed',178.5)+.3)
s.text('Every label was gone from what he wore.',196,560,680,64,t,None,450,lh=1.25); s.src(SAR)
s=S.shot(at('investigators',180.3)-.2); s.text('Poison was suspected.',192,320,1600,140,at('suspected',182)-.1); s.text('None was found.',192,500,1500,140,at('nothing',185.6)-.6); s.src(SAR)
s=S.shot(at('months',187.4)-.2)
s.g(f'<path d="M1010 130H1760V290H1010Z" fill="{DG}" stroke="{CREAM}" stroke-width="6"/><path d="M1040 290L980 1090M1730 290L1800 1090M1385 290V1090" stroke="{CREAM}" stroke-width="6"/>'+''.join(f'<path d="M{x} 110V310" stroke="{CREAM}" stroke-width="12"/>' for x in (1090,1660)),187.8)
s.g(f'<path d="M1180 250V470Q1255 530 1330 470V250" stroke="{CREAM}" stroke-width="5" stroke-dasharray="14 10" fill="{INK}"/>',190.0); s.g(scrap(1196,352,.29,False),at('tiny',190.2)); s.text('A small hidden\npocket in\nhis trousers',192,300,760,96,188.4)
t=193.3; s=S.shot(t-.4); s.g(scrap(480,190,2.35),t-.1,.8); s.text('“Tamám Shud”: Persian for “it is finished”',192,700,1536,76,t+.2,None,500,'center'); s.src(SAR,t+.8)
s=S.shot(at('poetry',196.8)-.2); s.g(f'<path d="M960 250C1100 200 1240 210 1360 270V860C1240 800 1100 790 960 840Z" fill="{DG}" stroke="{CREAM}" stroke-width="6"/><path d="M1360 270C1480 210 1620 200 1760 250V760L1700 748 1650 772 1590 742 1540 768 1500 800 1360 860Z" fill="{DG}" stroke="{CREAM}" stroke-width="6"/>'+''.join(f'<path d="M1030 {y}C1120 {y-34} 1220 {y-30} 1300 {y+6}" stroke="{LINE}" stroke-width="5"/>' for y in range(330,760,58)),at('poetry',196.8))
s.text('Torn from\nThe Rubaiyat\nof Omar\nKhayyam',192,250,740,112,at('poetry',196.8)+.1); s.src(SAR)
s=S.shot(at('inside',199.4)-.2); s.photo('somerton-code',760,110,1070,855,199.6); s.text('Pencilled\nin the back',192,300,560,104,at('scribbled',200.5)-.1); s.src('Police scan of the book',201.2,520)
s=S.shot(at('for',205.5)-.2); s.text('He was a Cold War spy,\nkilled by a poison\nnobody could trace,',192,220,1600,124,at('speculated',206.5)); s.allegedly(at('toxin',210)+.1,192,640,124); s.src('Public speculation since 1948',207.6)
s=S.shot(at('but',211.2)-.2); s.text('2022',192,360,1200,260,at('2022',211.4))
s=S.shot(at('professor',214.2)-.2); s.face('abbott',192,130,470,600,at('professor',214.2)-.05,'Derek Abbott','Professor'); s.face('fitzpatrick',730,130,470,600,at('genealogist',215.8),'Colleen Fitzpatrick','Genealogist')
A,Bb,R=dna(1520,130,790,120); s.line(A,217.3,1.6); s.line(Bb,217.5,1.6); s.g(f'<path d="{R}" stroke="{LINE}" stroke-width="5"/>',218,.8); s.src('Photos: Astonishing Legends',217)
s=S.shot(at('hairs',218.9)-.15); s.photo('bust',0,180,1350,900,at('hairs',218.9),folder='people'); s.text('DNA from hairs\ncaught in his\ndeath mask,\nmatched through\nfamily trees',1080,170,740,88,at('hairs',218.9)+.1,lh=1.15); s.src('Source and photo: ABC News',219.6,640,1220)
a=at('carl',222.3); s=S.shot(a-.3); s.face('webb',1270,110,480,640,a,'Carl Webb','1920s',alleged=True); s.text('He was Carl Webb,\nan electrical engineer\nfrom Melbourne,',192,220,1050,100,a); s.allegedly(224.5,192,550,100); s.src('Claimed by Abbott and Fitzpatrick, July 2022. Family photo: Stuart Webb, via ABC News',a+.7,1000)
s=S.shot(at('while',225.7)-.1); s.text('Police and the coroner\nhave not confirmed it.',192,340,1600,132,at('official',227.8)-.2); s.src('Source: ABC News Australia, July 2026',at('official',227.8)+.4)
s=S.shot(at('even',231)-.2); s.art('beach',1.25,1.33,40,60,'tops'); s.text('Cause of death: unknown',192,120,1500,112,at('cause',231.6))

# ---------------------------------------------------------------- Zodiac
S=Section('zodiac',234.3,315.2,V)
card(S,234.3,'The Zodiac Killer',4)
s=S.shot(at('between',237)-.1); p=s.map('bay',1.04); s.text('Four attacks\nin ten months',192,280,800,112,at('december',237.4)); s.text('Five people killed.\nTwo survived.',196,580,760,64,at('attacking',244)-.3,None,450,lh=1.25)
for k,l,t,dx,dy,an in (('lake','20 Dec 1968',238.4,30,46,'start'),('blue','4 July 1969',239.6,-28,-10,'end'),('berry','27 Sept 1969',240.8,30,14,'start'),('sf','San Francisco, 11 Oct 1969',242,30,14,'start')): s.pt(p[k],l,t,dx,dy,an,42)
s.src('Dates: Wikipedia, citing police reports',239)
s=S.shot(at('taunting',245)-.3)
for k in range(4): x=250+k*370;y=330+(k%2)*60; s.g(f'<g transform="rotate({(-4,3,-2,4)[k]} {x+160} {y+110})"><rect x="{x}" y="{y}" width="330" height="220" fill="{DG}" stroke="{CREAM}" stroke-width="6"/><path d="M{x} {y}L{x+165} {y+125}L{x+330} {y}" stroke="{CREAM}" stroke-width="6"/></g>',round(at('taunting',245)+k*.4,2),.4)
s.text('Letters to the newspapers',192,760,1536,92,at('letters',246.5),align='center')
s=S.shot(at('his',249.5)-.2); s.photo('zodiac-wanted',1050,70,700,900,249.6,folder='people'); s.text('The police\nsketch,\nOctober 1969',192,300,800,124,249.8); s.src('Wanted poster: San Francisco Police',250.4,780)
s=S.shot(at('challenged',253)-.3); s.art('zodiac-340',1.05,1.16,50,20,None,.92,False,'photos')
s=S.shot(at('for',258.4)-.2); s.photo('zodiac-340',1150,110,560,848,258.7); s.text('340 symbols',192,280,900,150,at('340',259.8)); s.text('Mailed in November 1969.\nUnsolved for 51 years.',196,480,860,64,at('legendary',262)-.2,None,450,lh=1.25); s.src('Zodiac letter to the San Francisco Chronicle')
s=S.shot(at('three',267)-.2); s.text('December 2020',192,110,1500,130,at('december',269.6)-.2)
for k,(n,c,f) in enumerate((('David Oranchak','United States','oranchak'),('Sam Blake','Australia','blake'),('Jarl Van Eycke','Belgium','vaneycke'))): s.face(f,192+k*528,290,480,470,round(267.6+k*.5,2),n,c,'50% 25%')
s.src('Photos: ABC News, Daily Mail, ScienceBlogs. Source: FBI, December 2020',270)
s=S.shot(at('yet',271.5)-.1); s.text('The FBI confirmed it.',192,320,1500,132,at('fbi',271.7)); s.text('It gave no name.',192,490,1600,132,at('no',274)-.2); s.src('Source: FBI statement, December 2020')
s=S.shot(at('then',277.2)-.2); s.text('April 1970. The Zodiac writes: “My name is”',192,190,1540,64,277.7,None,500)
for k,o in enumerate(z13(240,480,120,112,True)): s.g(o,round(278.3+k*.12,2),.25)
s.text('December 2025: a researcher says he has solved it.',192,640,1540,64,at('mystery',277.5)+1.2,None,500)
s=S.shot(at('weber',281.4)-.3); s.face('baber',192,130,440,540,281.5,'Alex Baber','Cold case consultant'); s.text('says the\ncode spells\nMarvin Merrill,\nthe Zodiac,',690,180,560,78,281.9,lh=1.15); s.allegedly(at('zodiac',283.3),690,548,78); s.face('merrill',1290,130,440,540,at('merrill',282.4),'Marvin Merrill','Died 1993. Never charged.',alleged=True); s.src('Photos: Alex Baber, via the Daily Mail and LA Times. Source: LA Times, December 2025',283.4,1540)
s=S.shot(at('perhaps',284)-.1); s.face('short',1190,110,560,690,at('perhaps',284)+.1,'Elizabeth Short','Killed in 1947, aged 22'); s.text('He says Merrill\nalso killed the\nBlack Dahlia,',192,200,950,116,at('perhaps',284)+.2); s.allegedly(at('dahlia',285.6),192,580,116); s.text('Many experts do not accept it.',196,745,900,60,at('experts',287.6),None,450); s.src('Source: Los Angeles Times, December 2025',286,900)
s=S.shot(at('13',289)-.2); s.text('71 million',192,250,1600,210,at('massive',290.5)); s.text('That is how many 13-letter names the software first suggested.',198,510,1400,72,at('allowing',292.5)-.2,None,450,lh=1.25); s.src('Source: New York Post, December 2025',293.5)
s=S.shot(at('journalists',297)-.2); p=s.map('ca',1.04); s.pt(p['bay'],'The murders',at('journalists',297)+.4,34,-14); s.pt(p['vista'],'Merrill’s home',at('merrill',300)-.1,-10,66,'end'); s.mline(f'M{p["bay"][0]+12} {p["bay"][1]+16}L{p["vista"][0]-12} {p["vista"][1]-16}',at('hundreds',301)-.4,1.6,6); s.text('About 500\nmiles apart',192,280,760,124,at('hundreds',301)-.1); s.src('Source: Elon Green, Defector, January 2026',at('hundreds',301)+.4,740)
s=S.shot(at('while',304.6)-.2); 
for k,(l,v) in enumerate((('A name from a code','Yes, allegedly'),('Fingerprints','None'),('DNA','None'),('Bullets or a gun','None'))):
    t=round(305.4+k*.55,2); y=370+k*135
    s.g(svgt(l,192,y,72,600)+svgt(v,1728,y,72,600,'end',PINK if k==0 else CREAM)+f'<path d="M192 {y+44}H1728" stroke="{LINE}" stroke-width="4"/>',t)
s.text('The evidence made public so far',192,150,1500,72,304.9,GREY,500); s.src('Source: Defector, January 2026',307)
s=S.shot(at('does',310.5)-.2); s.svgb.append(z13(240,290,120,108)); s.text('Would 13 symbols hold any weight in court?',192,450,1540,140,at('symbols',312)-.6)

# ---------------------------------------------------------------- Sodder children
S=Section('sodder',315.2,387.7,V); SM='Source: Smithsonian Magazine'
KIDS=(('Maurice',14),('Martha',12),('Louis','9 or 10'),('Jennie',8),('Betty',5))
card(S,315.2,'The Sodder children',5)
a=at('christmas',321.3); s=S.shot(318.3); s.art('fire',1.0,1.06,62,62)
s=S.shot(a-.4); p=s.map('wv'); s.pt(p['fay'],'Fayetteville',at('west',324.8)); s.text('Christmas\nmorning, 1945',192,360,740,96,a); s.src(SM)
s=S.shot(at('while',328.4)-.2); s.text('George and Jennie Sodder and four of their children got out.',192,120,1540,72,329,None,600,lh=1.2)
s.face('sodder-parents',192,320,940,546,329.2,pos='50% 60%')
for k,h in enumerate((172,165,150,110)): s.g(sil(1262+k*155,866,h),round(at('four',329)+k*.18,2),.4)
s.src('George and Jennie Sodder, about 1968. Photo: AP Wirephoto',329.6)
s=S.shot(at('five',331.8)-.2); s.text('Five did not.',192,120,1540,112,at('five',331.8))
for k,(n,a_) in enumerate(KIDS):
    t=at(n[:3].lower() if n!='Jennie' else 'jen',333); s.face(n.lower(),192+k*316,275,272,470,t-.1,n,str(a_),'50% 40%',size=52)
s.src('Photos: Sodder family. '+SM)
s=S.shot(at('official',338.5)-.2); s.text('The official ruling:\nan accident, caused by\nfaulty wiring.',192,250,1600,128,at('concluded',339)); s.src(SM)
s=S.shot(at('but',345.2)-.2); s.art('ash',1.0,1.05,65,60); 
s=S.shot(at('george',347.8)-.1); s.face('george',192,130,640,640,at('george',347.8),'George Sodder','On the right, with his wife Jennie',pos='50% 40%'); s.face('mussolini',1160,130,520,640,at('mussolini',349.4)-.1,'Benito Mussolini','Ruler of Italy until 1943'); s.text('spoke\nout\nagainst',872,370,280,66,at('opponent',349)); s.src('Photos: AP Wirephoto; Wikimedia Commons',349.8)
s=S.shot(at('claiming',352)-.7); s.text('A stranger had warned him that his house would burn,',192,220,1540,124,at('claiming',352)-.4); s.allegedly(at('burn',355)+.2,192,520,124); s.src('Claimed by George Sodder. '+SM,at('claiming',352)+.4)
s=S.shot(at('the',355.9)-.1); s.timeline([dict(a='1 a.m.',b='The fire starts',t=356.4),dict(a='8 a.m.',b='The fire crew arrives',c='from 2.5 miles away',t=358)],420); s.text('The family were told no remains had been found.',192,720,1540,64,at('vanish',359),None,500); s.src('Sources: Smithsonian Magazine; NPR, 2005',359)
def bb(s,t,names=True,kids=True):
    s.art('road',1.0,1.0); s.g(board(560,190,1180,470),t)
    if kids:
        for k,(n,h) in enumerate(zip(KIDS,(220,205,185,175,145))): s.g(sil(690+k*230,540,h,'#4A4D53')+(svgt(n[0],690+k*230,625,42,600,'middle') if names else ''),round(t+.5+k*.25,2),.4)
s=S.shot(at('in',362.7)-.1); s.art('billboard',1.0,1.09,42,55,label=False,folder='people'); s.h.append('<p class="note">Photo: Sodder family collection</p>')
s=S.shot(at('the',371.8)-.1); s.text('The billboard',192,130,1500,120,372.2); s.timeline([dict(a='1952',b='Goes up',t=372.8),dict(a='1989',b='Comes down after',c='Jennie Sodder’s death',t=at('only',377)-.2)],560); s.src('Source: NPR, 2005',373.4)
s=S.shot(at('the',380.2)-.1); s.art('ash',1.06,1.13,65,60,'tops'); s.text('No proof they lived.\nNo remains to bury.',192,100,1540,104,at('haunting',381.5))

# ---------------------------------------------------------------- Hinterkaifeck, part 2
S=Section('h2',387.7,467.9,V)
card(S,387.7,'Back to Hinterkaifeck',1,frm=5)
s=S.shot(at('tragedy',390.8)-.1); s.art('farm',1.12,1.2,72,60,'topp'); s.text('4 April 1922',192,120,1500,150,at('4th',393)-.1)
s=S.shot(at('when',395.5)-.2); s.art('barn-door',1.02,1.16,85,60)
s=S.shot(at('the',403.2)-.2)
for k,(n,d) in enumerate((('Andreas Gruber','the farmer'),('Cäzilia','his wife'),('Viktoria','their daughter'),('Cäzilia','Viktoria’s daughter, 7'),('Josef','Viktoria’s son, 2'),('Maria Baumgartner','the new maid'))):
    t=403.6+k*.45 if k<5 else at('maria',406.5); y=230+k*118; s.g(svgt(n,192,y,66,600)+svgt(d,870,y,46,450,fill=GREY),round(t,2))
s.photo('grave',1390,110,400,833,403.6,pos='50% 50%',folder='people'); s.src('Their memorial stone in Waidhofen: photo by Tegernbach, CC BY-SA 3.0. '+ARCH,404.6,1150)
s=S.shot(at('they',409.8)-.2); s.text('All killed with\nthe same farm tool.',192,340,1600,140,at('killed',410.2)); s.src(ARCH)
s=S.shot(at('police',413.6)-.2); s.timeline([dict(a='31 March',b='The killings',t=at('likely',415)),dict(a='1, 2 and 3 April',b='No alarm raised',t=at('four',415.3)),dict(a='4 April',b='The bodies are found',t=at('earlier',416))],560); s.src(ARCH)
s=S.shot(at('the',419.2)-.1); s.art('cows',1.0,1.09,50,45)
s=S.shot(at('tended',424)-.3); s.text('Fed.',192,170,1000,170,at('tended',424)); s.text('Watered.',192,380,1000,170,at('water',426)-.3); s.text('Milked.',192,590,1000,170,at('milked',428)-.1); s.src('Police analysis from 2000. '+ARCH)
s=S.shot(at('most',431)-.2); s.art('smoke',1.0,1.10,72,40)
s=S.shot(at('someone',437.9)-.2); s.g(house(1370,860,1.2)+f'<rect x="1090" y="650" width="90" height="110" fill="{CREAM}"/>',438.3); s.text('Someone\nstayed.',192,240,740,104,at('stayed',438)-.2); s.text('Or someone\ncame back.',192,540,740,104,at('returned',440.4)-.2)
s=S.shot(at('this',445.4)-.1); s.photo('schlittenbauer',1090,110,680,800,446.2,pos='50% 50%',folder='people'); s.text('Lorenz\nSchlittenbauer',192,270,1000,132,at('lorenz',447.5)); s.text('A neighbour. Never charged.',196,600,820,60,at('lorenz',447.5)+.3,None,450); s.src('Photo: Strange Outdoors',449,800)
s=S.shot(at('allegedly',450.3)-.1); s.text('He was in a dispute over\nwho fathered her son,',192,250,1600,124,at('complicated',451)); s.allegedly(at('paternity',454.5)+.2,192,530,124); s.src('Local rumour since 1922. '+ARCH,at('complicated',451)+.6)
s=S.shot(at('he',457.2)-.1); s.text('He helped to find them. He moved the bodies, looking for the boy.',192,250,1540,112,at('find',458)-.4); s.src(ARCH)
s=S.shot(at('cast',463)-.2); s.photo('schlittenbauer',1090,110,680,800,463.0,pos='50% 50%',folder='people'); s.text('Suspected for\na century.\nNever charged.',192,290,860,116,at('shadow',463.2)); s.src(ARCH,None,820)

# ---------------------------------------------------------------- the lost evidence
S=Section('lost',467.9,522.9,V)
s=S.shot(467.9); s.art('shelves',1.0,1.09,56,50)
s=S.shot(at('frustration',476)-.4); s.text('Not a lack of effort.',192,320,1600,132,at('lack',478)-.3,GREY); s.text('A lack of evidence.',192,490,1600,132,at('but',478.9)); 
s=S.shot(at('in',482.2)-.2); s.g(finger(1450,520,1.35),483,1.2); s.text('Hinterkaifeck',196,250,1000,60,483,GREY,500); s.text('Fingerprints\ncollected:\nnone',192,340,1000,132,at('fingerprints',486.4)); s.src('Source: Bayerischer Rundfunk, March 2022',487.4,1000)
s=S.shot(at('the',488.4)-.1); s.art('raid',1.0,1.08,50,70); s.text('The weapon: lost in a 1944 air raid',192,120,1540,100,at('primary',491.6)); s.src(ARCH.replace('Source: ','Source: '),492,1200)
s=S.shot(at('and',495.2)-.2); s.text('The victims’ skulls:\nalso missing',192,300,1500,140,at('skulls',495.8)-.1); s.text('The archive says they have been missing since the same raid, in February 1944.',196,650,1400,56,496.4,None,450,lh=1.3); s.src(ARCH,497)
s=S.shot(at('this',500.5)-.1); s.art('shelves',1.5,1.6,64,48)
s=S.shot(503.4); s.photo('cooper-tie',880,170,880,640,503.7,pos='30% 50%'); s.text('D.B.\nCooper’s tie',192,250,640,108,503.6); s.text('Handled by too many people for a clean DNA profile',196,560,620,56,503.9,None,450,lh=1.25); s.src('Photo: FBI',505)
s=S.shot(at('to',507.5)-.2); s.art('ash',1.0,1.05,65,60,'tops'); s.text('The Sodder fire: the missing remains',192,120,1540,92,at('missing',507.8)-.1)
s=S.shot(at('we',513)-.2); s.art('shelves',1.05,1.2,52,50,None,.7)

# ---------------------------------------------------------------- closing
S=Section('closing',522.9,END,V)
s=S.shot(522.9); s.art('farm',1.0,1.06,70,60,None,.8)
s=S.shot(at('a',529)-.1); s.art('billboard',1.05,1.12,42,55,label=False,folder='people'); s.h.append('<p class="note">Photo: Sodder family collection</p>')
s=S.shot(at('a',533.9)-.1)
for k,o in enumerate(z13(240,580,120,116,True)): s.g(o,round(534.4+k*.14,2),.3)
s=S.shot(at('a',539.7)-.1); s.g(scrap(480,290,2.35),540,.8)
s=S.shot(at('a',545.9)-.1); s.photo('cooper-tie',360,190,1200,700,546.3,pos='30% 50%'); s.src('Photo: FBI',547)
s=S.shot(at('and',550.2)-.1); s.art('footprints',1.0,1.16,58,45)
s=S.shot(at('do',558)-.2); s.text('Can any of these cases be called solved?',192,320,1540,148,at('do',558)+.2)
s=S.shot(at('or',561.9)-.2); s.text('Or is a mystery without a conviction still just a question?',192,320,1540,132,at('or',561.9)+.2)
s=S.shot(at('closure',566.4)-.2); s.art('jet',1.04,1.12,50,46,None,.85)
s=S.shot(at('if',569.9)-.2); s.text('Which one could still be solved?',192,110,1540,100,at('which',572.5)-.4)
for k,n in enumerate(('Hinterkaifeck','D.B. Cooper','The Somerton Man','The Zodiac Killer','The Sodder children')): s.g(svgt(n,192,360+k*122,76,600)+f'<path d="M192 {396+k*122}H1728" stroke="{LINE}" stroke-width="4"/>',round(570.5+k*.35,2))
s=S.shot(at("were",576)-.2); s.text('Which case next?',192,360,1540,148,at('drop',578)-.2); s.text('Tell us in the comments.',196,590,1400,64,at('drop',578)+.6,GREY,450)
s=S.shot(at('if',581.2)-.2); s.text('Like',192,330,900,170,at('like',584)); s.text('and subscribe',192,520,1500,170,at('subscribe',584.8))
s=S.shot(at('thank',587.2)-.2)
s.h.append('<img id="closing-logo" class="photo" alt="Allegedly" src="assets/logo.svg" style="left:192px;top:130px;width:900px;height:180px;object-fit:contain;object-position:0 50%" />'); s.fade('closing-logo',587.7,.8)
s.text('More cases',192,420,700,64,590.4,None,600)
s.g(f'<rect x="192" y="520" width="720" height="405" stroke="{LINE}" stroke-width="4" fill="#17191C"/><rect x="1008" y="520" width="720" height="405" stroke="{LINE}" stroke-width="4" fill="#17191C"/>',590.6)

for a in V: a.write()
hosts='\n'.join(f'      <div id="{a.name}" data-composition-id="{a.name}" data-composition-src="compositions/{a.name}.html" data-start="{a.start}" data-duration="{round(a.end-a.start,2)}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>' for a in V)
open(E+'index.html','w').write(f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="assets/gsap.min.js"></script>
    <style>
      *{{box-sizing:border-box}} html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:#101113}}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1920" data-height="1080">
{hosts}
      <audio id="voiceover" class="clip" src="assets/audio/mix.m4a" data-start="0" data-duration="{END}" data-track-index="2" data-track-kind="audio" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
print(sum(len(a.shots) for a in V),'shots')
json.dump([(a.name,round(q.t,2)) for a in V for q in a.shots],open(B+'/shots.json','w'))
