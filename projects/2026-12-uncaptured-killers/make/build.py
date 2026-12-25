"""Builds every scene of the video. Run: python3 build.py, then render in ../edit."""
from kit import *
import math,random
V=[]; END=649.5
SIL='M20 760V600C20 480 120 430 215 408C260 397 270 362 260 334C220 300 198 244 198 184C198 84 262 16 350 16C438 16 502 84 502 184C502 244 480 300 440 334C430 362 440 397 485 408C580 430 680 480 680 600V760Z'
def sil(x,y,h,fill='#33363B',stroke=None,sw=0): k=h/760; return f'<path transform="translate({x-350*k:.1f} {y-h}) scale({k:.4f})" d="{SIL}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw/k:.1f}"' if stroke else '')+'/>'
def dna(x,y,L,amp,n=22):
    a='';b=''
    for i in range(121):
        t=i/120; yy=y+L*t; p=t*math.pi*5; a+=('M' if i==0 else 'L')+f'{x+amp*math.sin(p):.1f} {yy:.1f}'; b+=('M' if i==0 else 'L')+f'{x-amp*math.sin(p):.1f} {yy:.1f}'
    r=''.join(f'M{x+amp*math.sin((i+.5)/n*math.pi*5):.1f} {y+L*(i+.5)/n:.1f}H{x-amp*math.sin((i+.5)/n*math.pi*5):.1f}' for i in range(n)); return a,b,r
STARTS=[]
def card(sec,t,name,cur,sub,subt=None):
    s=sec.shot(t); s.text(name,192,340,1560,168 if len(name)<19 else 146,t+.4); s.text(sub,198,560,1400,60,subt or t+1,GREY,450)
    X=lambda n:208+(n-1)*300; f=max(cur-1,1); STARTS.append(t); sfx('boom',t+.1)
    s.svgb.append(f'<path d="M208 800H1708" stroke="{LINE}" stroke-width="6"/>'+''.join(f'<circle cx="{X(n)}" cy="800" r="12" fill="{CREAM if n<cur else "#6B6F76"}"/>' for n in range(1,7)))
    if f>1: s.svgb.append(f'<path d="M208 800H{X(f)}" stroke="{CREAM}" stroke-width="6"/>')
    if cur>1: s.line(f'M{X(f)} 800H{X(cur)}',t+.9,1.2)
    i=s.id(); s.svgb.append(f'<circle id="{i}" cx="{X(f)}" cy="800" r="24" fill="{CREAM}"/>')
    if f!=cur: s.fx.append(['p',i,t+.9,1.2,X(cur)-X(f),0])
    return s
def rows(s,items,x=192,y=300,step=135,size=84,color=None):
    for k,(l,t) in enumerate(items): s.g(svgt(l,x,y+k*step,size,600,fill=color or CREAM),t)
def folder(x,y,w=220,h=150): return f'<path d="M{x} {y}h{w*.36:.0f}l18 22H{x+w}V{y+h}H{x}Z" fill="{DG}" stroke="{CREAM}" stroke-width="5"/>'
def path(p,keys): return 'M'+'L'.join(f'{p[k][0]} {p[k][1]}' for k in keys)
I70=[f'r{k}' for k in range(14)]

# ---------------------------------------------------------------- introduction
S=Section('intro',0,63.0,V)
s=S.shot(0); s.art('crowd',1.0,1.06,64,60,'left',.8,label=False); s.text('The most\ndangerous\nuncaptured\npredators\nwalking\namong us.',192,130,900,136,0); sfx('boom',.05,-3)
s=S.shot(3.45); s.text('Murders solved by US police',192,120,1500,72,3.6,GREY,500)
for k,(y,v,w) in enumerate((('2022','52%',.52),('2024','61%',.61),('2025','69%',.69))):
    yy=260+k*150; t=4.1+k*.45; s.g(svgt(y,192,yy+76,64,600)+f'<rect x="400" y="{yy}" width="1130" height="104" fill="{DG}"/>',t); s.g(f'<rect x="400" y="{yy}" width="{1130*w:.0f}" height="104" fill="{CREAM}"/>'+svgt(v,1580,yy+80,84,600),t+.25)
s.fact('The share of murders solved is rising, not falling.',5.9,'Source: Murder Accountability Project, August 2026')
s=S.shot(8.5); s.text('In 2025, about seven\nin ten were solved.',192,130,1500,104,8.8); 
for k in range(10): s.g(sil(284+k*150,800,162,CREAM if k<7 else '#17191C',None if k<7 else GREY,4),round(9.1+k*.12,2),.3)
s.g(svgt('Solved',192,880,48,500)+svgt('Not solved',1290,880,48,500,fill=GREY),10.6)
s=S.shot(12.5); rows(s,(('They cross state lines.',12.9),('Police databases do not connect.',14.2),('They avoid leaving DNA.',at('avoid',17.5)-.2)),y=390,step=170,size=96)
s=S.shot(22.4); s.text('25 to 50',192,190,1600,280,at('25',24)-.2); s.text('active serial killers in the United States?',200,520,1500,64,at('active',25),None,450); s.fact('That figure is one former FBI investigator’s belief.\nNobody has an official count.',25.2,'Source: National Institute of Justice, 2020')
s=S.shot(28.7); s.art('gas',1.0,1.06,55,55,None,1,False,'photos'); s.cred('Photo: Chris Rycroft, CC BY 2.0'); sfx('wind',28.8,-6)
s=S.shot(31.7); s.art('nightroad',1.0,1.14,54,46); sfx('car',32.2)
s=S.shot(36.8); s.art('desk-off',1.0,1.07,82,45)
s=S.shot(40.0); s.text('We are starting with\nthe most terrifying.',192,370,1600,148,40.2)
s=S.shot(41.9); p=s.map('i70',1.06,50,60,None); s.mline(path(p,I70),43.2,8); s.text('Interstate 70',192,110,1500,132,42.6); 
s=S.shot(53.2); rows(s,(('Highway of Tears',54.0),('Gilgo Beach',54.7),('Colonial Parkway',55.4),('Oakland County',56.1),('Chicago',56.8)),y=290,step=140,size=100); s.text('Then five\nmore cases',1240,210,560,84,53.6,GREY,500)

# ---------------------------------------------------------------- I-70
S=Section('i70',63.0,142.2,V)
card(S,63.0,'The I-70 Killer',1,'American Midwest, spring 1992')
s=S.shot(67.3); 
for k in range(24): s.g(f'<path d="M0 -34L30 -22V8C30 28 14 38 0 44C-14 38 -30 28 -30 8V-22Z" transform="translate({1010+k%6*140} {270+k//6*170})" fill="{DG}" stroke="{GREY}" stroke-width="4"/>',round(69.6+k*.07,2),.3)
s.g(sil(520,900,620,CREAM),at('single',67.3)-.1); s.g(svgt('One man',520,970,52,600,'middle')+svgt('Every police department on the road',1360,970,52,600,'middle'),70.6)
s=S.shot(72.8); s.art('shop',1.0,1.1,76,55); sfx('bell',73.4)
s=S.shot(81.1); rows(s,(('He walks into a small shop.',81.4),('He shoots whoever is working.',83.0),('He takes a little cash.',at('modest',84.6)),('He drives away.',at('disappear',87))),y=270,step=185,size=96)
s=S.shot(89.9); p=s.map('i70',1.04,50,60,None); s.mline(path(p,I70),90,1.6,5)
for k,l,d,t,dx,dy,an in (('indy','Indianapolis','8 April',at('indianapolis',90),10,-96,'start'),('wichita','Wichita','11 April',at('wichita',90.4),30,8,'start'),('terre','Terre Haute','27 April',at('terre',91),14,60,'start'),('charles','St. Charles','3 May',at('charles',92),-60,70,'end'),('raytown','Raytown','7 May',94.2,-20,-86,'end')): s.pt(p[k],l,t,dx,dy,an,46); s.mg(svgt(d,p[k][0]+dx,p[k][1]+dy+50,40,450,an,GREY),t+.1)
s.text('Six people in one month, 1992',192,90,1540,92,at('six',92.6)); s.fact('The sixth murder was in Raytown, Missouri.',94.2,'Source: St. Charles County Regional Crime Stoppers')
s=S.shot(95.9); s.text('Five separate robbery files',192,130,1540,100,at('isolated',98)-.6)
for k,l in enumerate(('Indianapolis','Wichita','Terre Haute','St. Charles','Raytown')): x=192+k*325; s.g(folder(x,430,236,170)+svgt(l,x,680,42,500),round(96.5+k*.3,2))
s.line('M310 780H1610',102.0,1.4); s.g(svgt('One killer',960,870,72,600,'middle'),102.6)
s=S.shot(105.2); s.art('nightroad',1.14,1.24,54,46); sfx('car',105.8,-3); s.text('Hundreds of miles away',192,150,1540,112,at('hundreds',107)-.1)
s=S.shot(111.1); s.text('The same gun',192,120,1540,120,at('linked',112)-.1)
for k in range(6): x=300+k*245; s.g(f'<path d="M{x} 640V400Q{x} 380 {x+20} 380H{x+72}Q{x+92} 380 {x+92} 400V640Z" fill="{DG}" stroke="{CREAM}" stroke-width="6"/><path d="M{x-10} 640H{x+102}V672H{x-10}Z" fill="{CREAM}"/>',round(112.0+k*.2,2),.3)
s.fact('One gun, yes. But its exact model was never proven.',114.6,'Source: police statements collected on Wikipedia, “I-70 killer”')
s=S.shot(117.8); p=s.map('texas',1.04,72,55,None); s.pt(p['fw'],'Texas shootings',119.6,-30,-2,'end',46); s.mg(svgt('1993 and 1994, different gun',p['fw'][0]-30,p['fw'][1]+52,40,450,'end',GREY),119.8); s.pt(p['terre'],'Terre Haute, 2001',121.0,-30,14,'end',46)
s.text('Texas,\nor Indiana?',192,110,900,120,118.3); s.fact('The 2001 murder was in Terre Haute, Indiana, not Texas.\nIt has never been proven to be the same killer.',121.4,'Source: Wikipedia, “I-70 killer”, citing police',58)
s=S.shot(127.1); s.g(sil(1500,1080,800,DG,GREY,5)+svgt('?',1500,540,240,600,'middle',GREY),127.4); rows(s,(('No fingerprints',127.3),('No usable DNA',128.0),('5 ft 7 to 5 ft 9',at('slender',130.4)),('Sandy or reddish hair',at('sandy',131.4)-.1)),y=280,step=150,size=88); s.src('Source: police, via the Kansas City Star',130.6,800)
s=S.shot(133.4); s.art('shelves',1.0,1.07,50,50,'topp'); s.text('Still open.',192,110,1500,140,at('files',134)); s.text('Tips: St. Charles police, 800-800-3510',196,290,1500,60,135.6,None,450)
s=S.shot(137.7); s.art('nightroad',1.0,1.08,54,46); sfx('car',138.4,-5)

# ---------------------------------------------------------------- Highway of Tears
S=Section('tears',142.2,227.4,V)
card(S,142.2,'Highway of Tears',2,'British Columbia, Canada',144.2)
s=S.shot(147.4); s.art('busstop',1.0,1.07,78,55); sfx('wind',147.6)
s=S.shot(151.8); p=s.map('bc',1.05,50,65,None); s.mline(path(p,['pr','terrace','kit','haz','smithers','houston','burns','fraser','vander','pg']),153,3.6,8); s.pt(p['pg'],'Prince George',at('prince',153.5)-.2,-10,72,'start',48); s.pt(p['pr'],'Prince Rupert',154.2,30,72,'start',48)
s.text('Highway 16: 450 miles',192,90,1540,100,152.3); s.fact('By the end of 2024, new towers closed most phone gaps.',159.2,'Source: Rogers Communications, December 2024',58)
s=S.shot(162.3); s.g(svgt('18',192,470,340,600)+svgt('cases on the official police list',200,560,48,450),at('dozens',163.3)); s.g(svgt('40+',1040,470,340,600)+svgt('by the count of Indigenous groups',1048,560,48,450),164.4); s.text('Ten of the 18 were Indigenous women and girls.',196,720,1540,68,165.2); s.src('Source: The Canadian Encyclopedia',166.4)
s=S.shot(168.2); s.photo('hwy16',820,110,1000,860,168.4,pos='70% 50%'); s.text('“They left\nby choice.”',192,320,620,100,at('voluntary',172.3)-.1); s.text('What police often assumed',196,560,560,48,at('voluntary',172.3)+.4,GREY,450); s.src('Photo: Longbomb, public domain',169,600)
s=S.shot(177.3); s.text('A devastating delay',192,130,1540,132,at('devastating',179)-.1); s.timeline([dict(a='1969',b='First case on the list',t=177.9),dict(a='2005',b='Special police unit begins',t=179.4)],560); s.src('Source: The Canadian Encyclopedia',179.8)
s=S.shot(181.0); p=s.map('bc',1.05,50,65,None); s.mline(path(p,['pr','terrace','kit','haz','smithers','houston','burns','fraser','vander','pg']),181.2,1.4,6)
for k,(n,l,dx,dy,an) in enumerate((('terrace','Terrace',14,60,'start'),('smithers','Smithers',30,-14,'start'),('burns','Burns Lake',0,-34,'start'),('vander','Vanderhoof',-10,66,'middle'))): s.pt(p[n],l,round(182.2+k*.4,2),dx,dy,an,42)
s.text('One pattern?',192,90,1540,120,182.0); s.fact('Police do not believe this was one killer.\nWe found no public source for the geographic profiling.',182.7,'Source: The Globe and Mail, 2012',58)
s=S.shot(187.3); s.art('busstop',1.1,1.22,82,55,'left'); rows(s,(('Few buses',at('transit',190.6)-.1),('Lonely stops',at('isolated',192)-.1),('No safe ride',at('no',195)-.1)),y=330,step=160,size=104)
s=S.shot(198.7); s.photo('hwy16',0,-100,1920,1280,198.8); s.cred('Photo: Longbomb, public domain'); sfx('wind',198.9)
s=S.shot(207.2); s.text('One name, so far',192,120,1500,132,207.6); s.text('DNA showed that Bobby Jack Fowler killed Colleen MacMillen, 16, in 1974. He had died in prison in 2006.',196,330,1500,72,208.0,None,450,lh=1.3); s.src('Source: The Globe and Mail, September 2012',209.6)
s=S.shot(215.3); s.art('ocean',1.0,1.08,55,70,None,.95,False,'photos'); s.cred('Ocean Parkway, Long Island. Photo: DanTD, CC BY-SA 4.0')
s=S.shot(221.6); s.art('beach',1.0,1.07,68,45); sfx('waves',221.4)

# ---------------------------------------------------------------- Gilgo Beach
S=Section('gilgo',227.4,317.7,V)
card(S,227.4,'Gilgo Beach',3,'Long Island, New York')
s=S.shot(231.4); s.art('search',1.0,1.09,75,70); s.text('December 2010',192,90,1500,120,at('december',232)-.1); s.h.insert(1,'<div class="scrim topp"></div>'); sfx('wind',231.8)
s=S.shot(238.9); p=s.map('li',1.06,50,75,None); s.mline(f'M{p["jones"][0]} {p["jones"][1]}L{p["gilgo"][0]} {p["gilgo"][1]}L{p["oak"][0]+50} {p["oak"][1]-12}',239.4,1.8,8); s.pt(p['gilgo'],'Gilgo Beach',240,10,72,'start',50); s.pt(p['nyc'],'New York City',240.8,-24,-26,'middle',44)
s.text('Eleven sets of remains',192,90,1540,120,241.4-.1); s.src('Found by 2011. Source: NBC News',243.4)
s=S.shot(246.7); s.art('search',1.3,1.42,72,78)
s=S.shot(253.4); rows(s,(('No stray hairs',at('no',257)),('No obvious DNA',at('no',258.3)),('No weapons',at('no',259.4))),y=300,step=160,size=120); s.text('What was left behind?',196,90,1400,60,253.8,GREY,500); s.fact('There were hairs. Years later, their DNA could be read.',260.6,'Source: CBS News, September 2025')
s=S.shot(264.9); s.line('M260 470H1660',265.3,2.4,LINE,8)
for k,(a,b) in enumerate((('Melissa Barthelemy','24'),('Maureen Brainard-Barnes','25'),('Megan Waterman','22'),('Amber Lynn Costello','27'))):
    x=260+k*466; f,l=a.rsplit(' ',1); an=('start','middle','middle','end')[k]; xx=x+(-16 if k==0 else 16 if k==3 else 0); s.g(f'<circle cx="{x}" cy="470" r="18" fill="{CREAM}"/>'+svgt(f,xx,566,44,600,an)+svgt(l,xx,622,44,600,an)+svgt(b,xx,684,44,450,an,GREY),round(266.4+k*.9,2))
s.text('Found within a quarter of a mile',192,150,1540,92,269.4-.2); s.src('Source: Suffolk County District Attorney',272)
s=S.shot(276.2); s.text('Not a moment of panic.',192,330,1560,132,at('panic',279)-.7,GREY); s.text('A plan.',192,510,1500,190,at('hallmark',280.3))
s=S.shot(285.6); s.art('beach',1.0,1.09,58,45); sfx('waves',285.6)
s=S.shot(293.6); rows(s,(('The same road.',at('same',294)-.1),('The same method.',at('same',296)-.1),('And no name.',at('without',299.4))),y=360,step=190,size=130)
s=S.shot(302.6); p=s.map('li',1.12,50,75,None); s.pt(p['gilgo'],'Gilgo Beach',303,10,72,'start',50); s.text('One killer, or more?',192,90,1540,120,303.4); s.fact('Police do not think one person killed all eleven.',304.9,'Source: NBC News, 2026')
s=S.shot(310.0); s.paper=True; sfx('rise',308.6); sfx('hit',310.1)
s.text('Solved.',192,90,1500,210,310.2); s.text('Rex Heuermann, an architect\nfrom Long Island',196,350,1300,88,311.5); s.text('DNA linked him. In April 2026 he pleaded guilty to seven murders. He is in prison for life.',196,590,1240,64,313.0,None,450,lh=1.28); s.g(sil(1610,1080,620,INK),310.4); s.src('Source: USA Today, June 2026',313.4)

# ---------------------------------------------------------------- Colonial Parkway
S=Section('parkway',317.7,409.2,V)
card(S,317.7,'Colonial Parkway',4,'Virginia, 1986 to 1989')
s=S.shot(324.7); p=s.map('va',1.05,70,45,'left2'); s.mg(f'<path d="{MAPS["va"]["lines"]}" stroke="{CREAM}" stroke-width="3.5"/>',325.4,1); s.text('Too many\nborders',192,360,760,140,at('too',326)-.1)
s=S.shot(327.7); s.art('parkway',1.0,1.07,68,40,'left',1,False,'photos'); s.text('Four young\ncouples',192,300,900,140,at('four',330)-.1); s.src('Photo: National Park Service')
s=S.shot(333.6); p=s.map('va',1.05,72,45,'left2'); s.mline(path(p,['james','a','will','b','c','d','york']),334.6,3); s.text('23 miles',192,380,760,160,at('23',333.6)-.1)
s.pt(p['james'],'Jamestown',at('jamestown',335)-.1,-28,14,'end',44); s.pt(p['will'],'Williamsburg',at('williamsburg',336)-.1,-28,-14,'end',44); s.pt(p['york'],'Yorktown',at('yorktown',337)-.1,28,14,'start',44)
s=S.shot(338.6); s.text('Four places, four years',192,120,1540,112,339); s.timeline([dict(a='1986',b='In a parked car',t=340.2),dict(a='1987',b='By a river',t=341.8),dict(a='1988',b='Car left behind',c='Never found',t=343.6),dict(a='1989',b='Off I-64',t=345.2)],520); s.src('Source: FBI',345.8)
s=S.shot(347.8); s.text('Not a cleverer killer.',192,330,1560,132,at('forensic',349.6)-.3,GREY); s.text('A blind spot.',192,500,1500,190,352.6-.1)
s=S.shot(356.2)
for k,(l,t) in enumerate((('FBI',at('fbi',363)),('National\nPark Service',at('national',363.4)),('Virginia\nState Police',at('virginia',365)),('County\nsheriffs',at('county',366.4)))):
    x=192+k*394; s.g(f'<rect x="{x}" y="330" width="354" height="560" fill="#17191C" stroke="{LINE}" stroke-width="5"/>'+folder(x+67,440)+folder(x+87,490)+''.join(svgt(q,x+177,740+j*58,50,600,'middle') for j,q in enumerate(l.split('\n'))),t-.1)
s.text('Who was in charge?',192,120,1540,112,at('responsibility',361))
s=S.shot(368.0); s.art('desk-off',1.05,1.13,82,45,'left'); rows(s,(('Separate files',at('guarding',370)-.1),('Separate databases',at('separate',372)-.1),('Separate theories',at('isolated',374)-.1)),y=330,step=150,size=80)
s=S.shot(376.0); s.line('M0 560H1290',376.4,3.6,CREAM,10); s.g(f'<path d="M1330 200V920M1390 200V920" stroke="{GREY}" stroke-width="10"/>'+''.join(f'<path d="M1330 {y}H1390" stroke="{GREY}" stroke-width="6"/>' for y in range(200,930,60)),376.4); s.text('A new lead',192,410,900,92,at('viable',378)-.2)
s=S.shot(382.4); s.art('shelves',1.1,1.22,60,48,'topp'); s.text('Evidence lost. Witnesses not compared.',192,110,1540,84,382.8)
s=S.shot(389.3); p=s.map('va',1.08,70,45,'left2',f'<path d="{MAPS["va"]["lines"]}" stroke="{GREY}" stroke-width="3"/>'); s.mline(f'M{p["kent"][0]-120} {p["kent"][1]-60}C{p["kent"][0]+140} {p["kent"][1]+260} {p["will"][0]-60} {p["will"][1]-160} {p["c"][0]} {p["c"][1]}S{p["ragged"][0]-160} {p["ragged"][1]-200} {p["ragged"][0]} {p["ragged"][1]}',389.8,6.5,8); s.text('No borders\nfor him',192,380,760,132,at('freely',390)-.1); 
CP=(('1986','Cathleen Thomas and Rebecca Dowski','Solved by DNA'),('1987','David Knobling and Robin Edwards','Solved by DNA'),('1988','Keith Call and Cassandra Hailey','Attributed to him, no DNA'),('1989','Annamaria Phelps and Daniel Lauer','Still unsolved'))
def couples(s,t,st=None):
    ink=INK if s.paper else CREAM
    for k,(y,n,v) in enumerate(CP):
        yy=315+k*160; q=svgt(y,192,yy,56,450,fill='#5A5648' if s.paper else GREY)+svgt(n,350,yy,56,600,fill=ink)
        if s.paper: s.svgb.append(q)
        else: s.g(q,round(t+k*.35,2),.4)
        if st: s.g(svgt(v,350,yy+62,46,450,fill='#5A5648' if k<3 else INK),round(st+k*.25,2),.3)
s=S.shot(397.7); s.text('“Officially unsolved”',192,90,1540,112,at('officially',400.5)-.1); couples(s,397.9)
s=S.shot(402.7); s.paper=True; sfx('rise',401.3); sfx('hit',402.8); s.text('Not any more.',192,90,1540,112,402.8); couples(s,0,402.9); s.src('Sources: Virginia State Police, 2024; FBI, 2026',402.9)
s=S.shot(405.5); s.paper=True; s.photo('wilmer',1130,100,632,760,405.6,folder='people'); s.text('Alan Wade\nWilmer Sr.',192,170,900,140,405.7); s.text('A Virginia fisherman. He died in 2017 and was never tried.',198,520,840,60,405.9,None,450,lh=1.3); s.src('Photo: FBI and Virginia State Police',406.4)

# ---------------------------------------------------------------- Oakland County
S=Section('oakland',409.2,497.8,V)
card(S,409.2,'Oakland County',5,'Michigan, 1976 to 1977')
s=S.shot(412.6); p=s.map('mi',1.06,82,75,extra=f'<path d="{MAPS["mi"]["oak"]}" fill="{CREAM}"/>'); s.mg(svgt('Oakland County',p['oak'][0]-60,p['oak'][1]-50,48,600,'end'),413); s.text('Thirteen\nmonths',192,340,800,140,413.4)
s=S.shot(416.2)
for k,(n,a) in enumerate((('Mark Stebbins',12),('Jill Robinson',12),('Kristine Mihelich',10),('Timothy King',11))): s.g(svgt(n,192,290+k*165,110,600)+svgt(str(a),1728,290+k*165,110,450,'end',GREY),round(416.5+k*.55,2))
s=S.shot(420.0); s.art('suburb',1.0,1.1,70,60); sfx('wind',420.2,-4)
s=S.shot(at('everyday',425)-.1); s.art('crowd',1.12,1.2,64,60)
s=S.shot(430.7); s.photo('gremlin',860,150,900,680,at('blue',437.6)-.2,pos='40% 50%'); rows(s,(('Thousands of tips',at('tips',433)-.1),('White man',at('white',435)-.1),('Late 20s or 30s',at('late',436)-.1),('Blue AMC Gremlin',at('blue',437.6)-.1)),y=250,step=140,size=72); s.fact('Police now doubt that a Gremlin was involved at all.',440.2,'Source: WDIV Detroit, February 2026. Photo: CZmarlin, CC BY-SA 4.0')
s=S.shot(445.2); s.art('birmingham',1.0,1.06,50,55,None,.95,False,'photos'); s.cred('Birmingham, Michigan. Photo: Ken Lund, CC BY-SA 2.0')
s=S.shot(452.4)
for k,v in enumerate((1,.86,1.08,.92,1.02)): x=192+k*312; s.g(f'<rect x="{x}" y="290" width="288" height="380" fill="{CREAM}"/><g transform="translate({x+144} 670) scale({v} 1)">'+sil(0,0,300,'#33363B')+'</g>'+svgt('?',x+144,480,120,600,'middle'),round(453.2+k*.9,2))
s.text('Which face?',192,90,1500,112,at('unreliable',456.4)-.2); s.text('It could have been thousands of men.',192,760,1540,72,459.6); s.h.append('<p class="note">Illustration, not the police sketches</p>')
s=S.shot(463.5); s.art('crowd',1.06,1.14,64,60)
s=S.shot(467.2); s.text('We look for a monster.',192,320,1560,132,469.0-.2,GREY); s.text('He looks like anyone.',192,490,1560,132,at('utterly',475)-.6)
s=S.shot(476.7); s.art('suburb',1.18,1.32,84,72); sfx('car',480,-6)
s=S.shot(486.2); s.text('In plain sight.',192,380,1560,190,at('plain',488.4)-.3)
s=S.shot(489.4); s.art('desk-on',1.0,1.07,82,45); s.text('No one has ever\nbeen charged.',192,330,800,96,490.4); sfx('click',489.6,-4); s.src('Source: WDIV Detroit, 2026',491,900)

# ---------------------------------------------------------------- Chicago
S=Section('chicago',497.8,585.9,V)
card(S,497.8,'The Chicago Strangler',6,'Chicago, since 2001')
s=S.shot(504.1); random.seed(5)
for r in range(3): s.g(''.join(sil(236+k*90,470+r*170,98,CREAM) for k in range(17)),round(505+r*.5,2))
s.text('51 women, 2001 to 2018',192,120,1540,120,505.3-.2); s.src('Source: Murder Accountability Project',507)
s=S.shot(510.4); s.photo('alley',900,40,920,1000,510.5); s.text('Abandoned\nbuildings,\nalleys and\nvacant lots',192,280,680,104,at('abandoned',511.4)-.1); s.src('Photo: LHOON, CC BY-SA 2.0',511,600)
s=S.shot(514.5); s.text('One at a time.',192,250,1540,168,at('isolated',517.4)-.3); s.fact('Police still say there is no evidence of one killer.',518.0,'Source: Wikipedia, “Chicago Strangler”, citing Chicago Police')
s=S.shot(521.6); s.art('vacant',1.0,1.09,72,45); sfx('train',521.8)
s=S.shot(526.9); g=''.join(f'<path d="M{x} 100V980" stroke="{DG}" stroke-width="4"/>' for x in range(900,1840,78))+''.join(f'<path d="M860 {y}H1840" stroke="{DG}" stroke-width="4"/>' for y in range(140,980,78)); s.svgb.append(g)
for k in range(51):
    x=1340+random.gauss(0,170);y=560+random.gauss(0,150); s.g(f'<circle cx="{min(1810,max(890,x)):.0f}" cy="{min(950,max(130,y)):.0f}" r="11" fill="{CREAM}"/>',round(528+k*.085,2),.25)
s.text('Mapped\ntogether',192,340,680,132,529.6-.1); s.h.append('<p class="note">Illustration, not real locations</p>')
s=S.shot(533.8); s.text('The same method?',192,220,1540,150,at('startlingly',534.6)-.1); s.fact('In 2019 police had 21 DNA profiles from these cases.\nNone of them matched each other.',537.2,'Source: Chicago Sun-Times, 2019')
s=S.shot(543.4); s.art('desk-on',1.07,1.14,82,45)
s=S.shot(547.3); s.text('Not forgotten',192,120,1540,120,547.8); s.timeline([dict(a='2019',b='Police begin a review',t=at('specialized',548.6)-.1),dict(a='December 2025',b='Arthur Hilliard is convicted',c='of murdering Diamond Turner',t=551.6)],500); s.text('One of the 51 cases.',192,760,1540,60,553.6,GREY,450); s.src('Sources: Chicago Sun-Times, 2019; ABC 7 Chicago, 2025',554)
s=S.shot(558.5); s.art('vacant',1.2,1.32,45,30); sfx('wind',558.6,-3)
s=S.shot(567.1); s.photo('dna',860,120,960,840,567.3,pos='60% 50%'); s.text('Family trees\nand touch\nDNA',192,290,640,112,at('genealogy',570)-.2); s.src('Photo: Daekow, CC BY-SA 4.0',568,600)
s=S.shot(573.6); s.art('shelves',1.0,1.08,50,48); s.fact('We found no public record of how often this is done.',575.4,'Checked December 2026')
s=S.shot(579.2); A,Bb,R=dna(1420,110,860,150); s.line(A,579.5,2.4); s.line(Bb,579.7,2.4); s.g(f'<path d="{R}" stroke="{LINE}" stroke-width="5"/>',581,1); s.text('Waiting for\none match',192,360,900,140,579.6)

# ---------------------------------------------------------------- closing
S=Section('closing',585.9,END,V)
s=S.shot(585.9); s.text('All six cases today',192,70,1500,72,586.2,GREY,500)
for k,(n,v) in enumerate((('The I-70 Killer','Unsolved'),('Highway of Tears','Most unsolved'),('Gilgo Beach','Solved, 2026'),('Colonial Parkway','Mostly solved, 2026'),('Oakland County','Unsolved'),('Chicago','One conviction, 2025'))): s.g(svgt(n,192,285+k*126,72,600)+svgt(v,1728,285+k*126,60,450,'end',CREAM if 'olved, 2' in v else GREY)+f'<path d="M192 {319+k*126}H1728" stroke="{LINE}" stroke-width="4"/>',round(586.6+k*.4,2))
s=S.shot(591.1); s.text('Almost never\na chase.',192,330,1540,180,at('almost',592)-.1)
s=S.shot(596.2); s.art('desk-on',1.1,1.17,82,45)
s=S.shot(599.0); s.text('From crime to answer',192,110,1540,104,599.4); 
for k,(n,a,b,y) in enumerate((('Gilgo Beach, remains found','2010','2026',430),('Colonial Parkway, first couple','1986','2026',720))):
    x0=1050 if k==0 else 192; x0=192+(int(a)-1986)*37.4; s.g(svgt(n,192 if k else 192,y-90,52,450,fill=GREY),600+k*1.6); s.line(f'M{x0:.0f} {y}H1688',600.6+k*1.6,1.6); s.g(f'<circle cx="{x0:.0f}" cy="{y}" r="16" fill="{CREAM}"/>'+svgt(a,x0-14,y+76,60,600),600.4+k*1.6); s.g(f'<circle cx="1688" cy="{y}" r="16" fill="{CREAM}"/>'+svgt(b,1704,y+76,60,600,'end'),602+k*1.6)
s=S.shot(608.2); s.art('nightroad',1.0,1.1,54,46); sfx('car',611,-3)
s=S.shot(at('living',612)-.1); s.art('suburb',1.0,1.05,60,60)
s=S.shot(at('walking',614)-.1); s.art('crowd',1.0,1.07,64,60)
s=S.shot(618.1); s.text('Subscribe',192,340,1540,240,at('subscribe',623.6)-.4); s.text('For the cases police are still trying to solve',198,240,1540,60,618.8,GREY,450); sfx('click',at('subscribe',623.6),-3)
s=S.shot(626.6); s.art('desk-on',1.0,1.05,82,45)
s=S.shot(at('change',629.4)-.1); s.photo('desk-off',192,220,744,560,at('change',629.4),pos='92% 50%',folder='art'); s.photo('desk-on',984,220,744,560,at('lighting',630)-.1,pos='92% 50%',folder='art'); sfx('click',at('lighting',630)-.1)
s.g(svgt('At 0:37, lamp off',192,860,56,600),at('change',629.4)+.1); s.g(svgt('At 8:10, lamp on',984,860,56,600),at('lighting',630)); 
s=S.shot(633.0); s.text('Did you see it?',192,320,1540,168,633.2); s.text('Tell us in the comments.',198,560,1400,68,633.9,GREY,450)
s=S.shot(636.8)
s.h.append('<img id="closing-logo" class="photo" alt="Allegedly" src="assets/logo.svg" style="left:192px;top:130px;width:900px;height:180px;object-fit:contain;object-position:0 50%" />'); s.fade('closing-logo',637.2,.8)
s.text('More cases',192,420,700,64,639.4,None,600)
s.g(f'<rect x="192" y="520" width="720" height="405" stroke="{LINE}" stroke-width="4" fill="#17191C"/><rect x="1008" y="520" width="720" height="405" stroke="{LINE}" stroke-width="4" fill="#17191C"/>',639.6)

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
T=[(a.name,round(q.t,2)) for a in V for q in a.shots]
json.dump(T,open(B+'/shots.json','w')); json.dump(dict(end=END,chapters=STARTS,sfx=sorted(SFX,key=lambda x:x[1])),open(B+'/sound-cues.json','w'))
print(len(T),'shots; longest',sorted(((round(T[i+1][1]-T[i][1],1),T[i]) for i in range(len(T)-1)),reverse=True)[:6]); print([x for x in SFX if x[0]=='stamp'].__len__(),'fact bands')
