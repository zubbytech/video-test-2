"""The cast: every figure is a paper cut-out with a cream edge. Each function returns SVG around (0,0), the middle of the chest."""
import math
INK='#101113';CR='#F2E9D0';PAPER='#FBF6E6';PK='#FF93BE';GR='#9C9789'
RED='#E2553D';YEL='#F0B43C';TEAL='#2F7F79';GREEN='#6E9A52';BLUE='#3E5C8A'
def asterisk(x,y,r,c=PK,w=None):
    w=w or r*.42
    return ''.join(f'<line x1="{x}" y1="{y}" x2="{x+r*math.sin(a):.1f}" y2="{y-r*math.cos(a):.1f}" stroke="{c}" stroke-width="{w}"/>' for a in [i*2*math.pi/5 for i in range(5)])
def limb(d,c,w=22): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def face(x,y,m='talk',b='flat',s=1,c=INK,gap=34,look=0):
    o=f'<g transform="translate({x+look} {y}) scale({s})">'
    if b=='shut': o+=''.join(f'<path d="M{k-15} 0Q{k} 11 {k+15} 0" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round"/>' for k in (-gap,gap)); b='worry'
    else: o+=''.join(f'<ellipse cx="{k}" cy="0" rx="8.5" ry="11" fill="{c}"/>' for k in (-gap,gap))
    B={'flat':('M-50 -26H-20','M20 -26H50'),'raise':('M-50 -22H-20','M20 -40Q36 -52 52 -42'),'worry':('M-52 -22L-22 -34','M22 -34L52 -22'),'angry':('M-52 -36L-20 -22','M20 -22L52 -36'),'none':()}[b]
    o+=''.join(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>' for p in B)
    o+={'talk':f'<path d="M-20 32Q0 22 20 32Q22 58 0 58Q-22 58 -20 32Z" fill="{c}"/>','flat':f'<path d="M-20 42H22" stroke="{c}" stroke-width="8" stroke-linecap="round"/>','smirk':f'<path d="M-20 44Q6 50 26 32" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>','smile':f'<path d="M-24 36Q0 58 24 36" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>','oh':f'<ellipse cy="44" rx="11" ry="14" fill="{c}"/>','grit':f'<rect x="-24" y="30" width="48" height="24" rx="8" fill="{PAPER}" stroke="{c}" stroke-width="7"/><path d="M-8 32V52M8 32V52" stroke="{c}" stroke-width="5"/>','none':''}[m]
    return o+'</g>'
# one arm: state, shoulder, side (-1 left, 1 right) -> path, hand, in front of the body?
def arm(a,x,y,d):
    return {'down':(f'M{x} {y}Q{x+34*d} {y+50} {x+22*d} {y+110}',(x+22*d,y+116),0),
    'out':(f'M{x} {y}Q{x+60*d} {y+60} {x+104*d} {y+6}',(x+108*d,y),0),
    'point':(f'M{x} {y}Q{x+60*d} {y+30} {x+120*d} {y-40}',(x+124*d,y-46),0),
    'fwd':(f'M{x} {y}Q{x+60*d} {y+26} {x+126*d} {y+8}',(x+132*d,y+6),0),
    'up':(f'M{x} {y}Q{x+74*d} {y+4} {x+66*d} {y-96}',(x+66*d,y-106),0),
    'hip':(f'M{x} {y}Q{x+72*d} {y+50} {x+2*d} {y+92}',(x-2*d,y+94),1),
    'chin':(f'M{x} {y}Q{x+72*d} {y+56} {x-10*d} {y-14}',(x-16*d,y-22),1),
    'hold':(f'M{x} {y}Q{x+40*d} {y+92} {x-18*d} {y+76}',(x-26*d,y+74),1),
    'cross':(f'M{x} {y}Q{x+36*d} {y+74} {x-74*d} {y+50}',(x-80*d,y+48),1)}[a]
POSE={'down':('down','down'),'open':('out','out'),'point':('down','point'),'pointl':('point','down'),'chin':('hip','chin'),'hold':('hold','hold'),'cross':('cross','cross'),'up':('up','up'),'fwd':('down','fwd'),'pull':('fwd','fwd'),'hip':('hip','hip'),'pointhip':('hip','point'),'wave':('hip','up'),'grab':('hold','fwd')}
def arms(p,lx,rx,y,c,hand,w=22):
    back=front='';
    for a,x,d in ((POSE[p][0],lx,-1),(POSE[p][1],rx,1)):
        q,h,f=arm(a,x,y,d); L=limb(q,c,w); H=f'<circle cx="{h[0]}" cy="{h[1]}" r="15" fill="{hand}" stroke="{INK}" stroke-width="5"/>'
        if f: front+=limb(q,'#00000055',w+7)+L+H
        else: back+=L; front+=H
    return back,front
def legs(lx,rx,y,h,c,w=24,mode='stand'):
    o='';shoe=lambda x,yy,d:f'<rect x="{x-14 if d>0 else x-28}" y="{yy-8}" width="42" height="22" rx="10" fill="{c}"/>'
    if mode=='stand':
        for x,d in ((lx,-1),(rx,1)): o+=limb(f'M{x} {y}V{y+h}',c,w)+shoe(x,y+h,d)
    if mode=='walk1': o+=limb(f'M{lx+12} {y}L{lx-34} {y+h-6}',c,w)+shoe(lx-34,y+h-6,1)+limb(f'M{rx-12} {y}L{rx+36} {y+h}',c,w)+shoe(rx+36,y+h,1)
    if mode=='walk2': o+=limb(f'M{lx+18} {y}Q{lx+4} {y+h*.6} {lx+14} {y+h}',c,w)+shoe(lx+14,y+h,1)+limb(f'M{rx-18} {y}Q{rx+14} {y+h*.5} {rx-22} {y+h-26}',c,w)+shoe(rx-22,y+h-26,1)
    if mode=='run': o+=limb(f'M{lx+12} {y}Q{lx-20} {y+h*.7} {lx-86} {y+h*.55}',c,w)+shoe(lx-90,y+h*.5,1)+limb(f'M{rx-12} {y}Q{rx+60} {y+h*.3} {rx+66} {y+h}',c,w)+shoe(rx+66,y+h,1)
    return o
def fedora(c='#6B7078',band='#33363D'):
    return f'<path d="M-72 -180Q-78 -252 -34 -246Q0 -228 34 -248Q80 -252 72 -180Z" fill="{c}"/><path d="M-73 -200H73V-178H-73Z" fill="{band}"/><rect x="-124" y="-184" width="248" height="24" rx="12" fill="{c}"/>'
def detective(p='open',m='talk',b='raise',hat=True,leg='stand',look=0,item=''):
    "the host. hat=False: he holds the hat to his chest. Use it whenever a death is told."
    if not hat: p='hold'
    a,h=arms(p,-62,62,10,'#4A4E57',CR)
    s=legs(-28,28,150,70,'#33363D',mode=leg)+a
    s+='<path d="M-66 0Q-66 -34 -30 -36H30Q66 -34 66 0L92 170H-92Z" fill="#4A4E57"/><path d="M0 -20V170" stroke="#33363D" stroke-width="6"/><path d="M-40 -36L0 26L40 -36Z" fill="#F2E9D0"/><path d="M-44 -38L-18 30L0 6M44 -38L18 30L0 6" fill="none" stroke="#33363D" stroke-width="8" stroke-linejoin="round"/>'
    s+=asterisk(44,54,17)
    s+=f'<rect x="-84" y="-196" width="168" height="160" rx="54" fill="{CR}"/>'
    if hat: s+=face(0,-103,m,b,1.02,look=look)+fedora()
    else: s+='<path d="M-88 -128Q-98 -214 -8 -214Q96 -218 88 -128Q78 -168 40 -172Q-20 -158 -56 -174Q-80 -158 -88 -128Z" fill="#33363D"/>'+face(0,-108,m,b,1.05,look=look)
    if not hat: s+=f'<g transform="translate(0 236) scale(.86)">{fedora()}</g>'
    return s+item+h
def hatart(k,c,b=INK):
    return {'cap':f'<path d="M-92 -160Q-104 -232 0 -236Q104 -232 92 -160Z" fill="{c}"/><path d="M-84 -164Q0 -186 84 -164L76 -146Q0 -166 -76 -146Z" fill="{INK}"/><path d="M0 -218l14 10v14l-14 12l-14 -12v-14z" fill="{YEL}"/>',
    'flat':f'<path d="M-60 -176Q-62 -244 0 -248Q62 -244 60 -176Z" fill="{c}"/><path d="M-61 -194H61V-174H-61Z" fill="{b}"/><rect x="-128" y="-180" width="256" height="22" rx="11" fill="{c}"/>',
    'west':f'<path d="M-62 -176Q-66 -250 -26 -240Q0 -224 26 -240Q66 -250 62 -176Z" fill="{c}"/><path d="M-63 -192H63V-174H-63Z" fill="{b}"/><path d="M-138 -196Q-120 -156 0 -156Q120 -156 138 -196Q132 -150 0 -146Q-132 -150 -138 -196Z" fill="{c}" stroke="{c}" stroke-width="8" stroke-linejoin="round"/>'}[k]
def person(skin,top,hair,style='short',p='down',m='talk',b='flat',hat=None,trouser='#33363D',extra='',leg='stand',look=0,beard=None,fc=INK,over=''):
    a,h=arms(p,-60,60,14,top,skin,24)
    s=legs(-30,30,120,96,trouser,mode=leg)+a+f'<path d="M-64 10Q-64 -30 -30 -32H30Q64 -30 64 10L70 140H-70Z" fill="{top}"/>'+extra
    if style=='long': s+=f'<path d="M-88 -120Q-96 -206 0 -206Q96 -206 88 -120L94 -10H-94Z" fill="{hair}"/>'
    if style=='mid': s+=f'<path d="M-86 -120Q-96 -206 0 -206Q96 -206 86 -120L92 -62L60 -50H-60L-92 -62Z" fill="{hair}"/>'
    if style=='puff': s+=f'<path d="M-96 -96Q-130 -160 -78 -196Q-40 -246 0 -232Q40 -246 78 -196Q130 -160 96 -96Z" fill="{hair}"/>'
    s+=f'<rect x="-76" y="-186" width="152" height="156" rx="50" fill="{skin}"/>'
    if beard: s+=f'<path d="M-52 -72Q-30 -84 0 -80Q30 -84 52 -72Q50 -32 0 -30Q-50 -32 -52 -72Z" fill="{beard}"/>'+(f'<path d="M-20 -64Q0 -72 20 -64Q18 -50 0 -50Q-18 -50 -20 -64Z" fill="{skin}"/>' if m!='none' else '')
    s+=face(0,-104,m,b,1,fc,look=look)
    if style=='short': s+=f'<path d="M-82 -124Q-92 -210 0 -212Q92 -210 82 -124Q70 -164 30 -166Q-30 -160 -60 -168Q-76 -150 -82 -124Z" fill="{hair}"/>'
    if style in('long','mid','puff'): s+=f'<path d="M-82 -118Q-90 -208 0 -208Q90 -208 82 -118Q60 -170 10 -172Q-50 -166 -82 -118Z" fill="{hair}"/>'
    if style=='side': s+=f'<path d="M-84 -118Q-94 -214 6 -212Q96 -206 82 -118Q74 -156 52 -168Q0 -146 -44 -170Q-78 -152 -84 -118Z" fill="{hair}"/>'
    if hat: s+=hatart(*hat)
    return s+over+h
star=lambda x,y,r,c=YEL:'<path d="M'+'L'.join(f'{x+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5):.1f} {y-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5):.1f}' for i in range(10))+f'Z" fill="{c}"/>'
txt=lambda t,x,y,s,c=INK,w=900,a='middle':f'<text x="{x}" y="{y}" font-family="Schibsted Grotesk" font-size="{s}" font-weight="{w}" text-anchor="{a}" fill="{c}" letter-spacing="-.02em">{t}</text>'
# the four agencies, and other people used again and again
def fbi(p='down',m='flat',b='flat',**k): return person('#A9714B','#26396B','#1E1A19','short',p,m,b,trouser='#6B5B43',extra=txt('FBI',0,74,52,YEL),**k)
def ranger(p='down',m='flat',b='flat',**k): return person('#F0C7A2','#8C8A5C','#8A5A33','short',p,m,b,('flat','#B99A62','#5B4326'),'#3F5A3C',extra='<path d="M22 34q18 -10 26 0q2 26 -13 36q-16 -10 -13 -36z" fill="#5B4326"/>',**k)
def trooper(p='down',m='flat',b='flat',**k): return person('#E3B088','#5F86B0','#2B2320','short',p,m,b,('flat','#2B3F66','#101113'),'#2B3F66',extra='<path d="M-6 -32H6L10 60L0 72L-10 60Z" fill="#2B3F66"/>',**k)
def sheriff(p='down',m='flat',b='flat',**k): return person('#7E5136','#A2703F','#1E1A19','short',p,m,b,('west','#D9B77C','#6B4426'),'#5B4326',extra=star(32,42,24),**k)
def cop(p='down',m='flat',b='flat',**k): return person('#A9714B',BLUE,'#1E1A19','short',p,m,b,('cap','#2B4268'),'#2B4268',**k)
def shadow(p='down',b='none',m='none',**k): return person('#30343C','#1D1F25','#1D1F25','short',p,m,b,trouser='#1D1F25',fc=CR,**k)
def wilmer(p='down',m='flat',b='angry',**k): return person('#EBC19C','#2F343C','#B08A54','mid',p,m,b,trouser='#4A5A74',beard='#C99E70',**k)
