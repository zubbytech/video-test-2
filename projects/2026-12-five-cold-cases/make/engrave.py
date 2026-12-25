"""Draws scenes in the same engraved style as the illustrations: light and shade become lines."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
W,H=1920,1080; S=2; w,h=W*S,H*S
INK=np.array([16,17,19.]); CREAM=np.array([242,233,208.])
OUT=os.path.join(os.path.dirname(__file__),'../edit/assets/art')
Y,X=np.mgrid[0:h,0:w].astype(np.float32)/S
def fbm(seed,sx,sy,oct=5):
    r=np.random.default_rng(seed); out=np.zeros((h,w),np.float32); a=1;t=0
    for o in range(oct):
        n=r.random((max(2,int(H/sy*2**o))+3,max(2,int(W/sx*2**o))+3)).astype(np.float32)
        im=Image.fromarray(n).resize((w,h),Image.BICUBIC); out+=a*np.asarray(im); t+=a; a*=.55
    out/=t; return (out-out.min())/(out.max()-out.min())
def mask(fn,blur=0):
    im=Image.new('L',(w,h),0); fn(ImageDraw.Draw(im)); a=np.asarray(im,np.float32)/255
    return gaussian_filter(a,blur*S) if blur else a
P=lambda *p:[(x*S,y*S) for x,y in p]
def glow(cx,cy,r,p=2): return np.clip(1-np.hypot(X-cx,(Y-cy))/r,0,1)**p
def engrave(L,name,ang=None,period=6.5,seed=1):
    n=fbm(seed,90,30,3)-.5; n2=fbm(seed+1,14,14,2)-.5
    A=np.zeros((h,w),np.float32) if ang is None else ang
    c=X*np.sin(A)+Y*np.cos(A)+n*16
    tri=np.abs(((c/period)%1)*2-1)
    d=(-X*np.cos(A)*.8+Y*np.sin(A)*.8)+Y*.6+n*14
    tri2=np.abs(((d/(period*1.05))%1)*2-1)
    L=np.clip(L+n2*.16*(L>.02),0,1)
    k=np.clip((L*1.08-tri)*9,0,1)*(L>.03)
    k=np.maximum(k,np.clip(((L-.45)*1.7-tri2)*9,0,1))
    tone=np.clip(.30+L*.95,0,1)
    im=INK+(CREAM-INK)*(k*tone)[...,None]+ (CREAM-INK)*(L*.07)[...,None]
    Image.fromarray(im.clip(0,255).astype(np.uint8)).resize((W,H),Image.LANCZOS).save(f'{OUT}/{name}.jpg',quality=90)
def vig(L,k=.55): return L*(1-k*np.clip(np.hypot((X-960)/1150,(Y-540)/700)-.35,0,1))

def beach():
    c=fbm(3,900,120); sky=np.clip((Y/470),0,1)**2.2*.42*(.35+c)+glow(1330,470,620,2)*.55
    sea=(.10+.5*glow(1330,470,520,1.6))*(.4+1.1*(fbm(4,260,9,3)>.52))
    L=np.where(Y<470,sky,sea)
    shore=650+np.sin(X/210)*16+(X-960)*.03
    foam=np.exp(-((Y-shore)/9)**2)*.75; L=np.where(Y>shore,.16+.24*fbm(5,120,26)+glow(1330,640,800)*.25,L); L=np.maximum(L,foam)
    # sea wall, running from the left foreground to the distance, with steps
    wall=mask(lambda d:d.polygon(P((0,520),(1010,640),(1010,682),(0,1080)),fill=255))
    top=mask(lambda d:d.polygon(P((0,470),(1010,630),(1010,642),(0,530)),fill=255))
    st=np.zeros_like(L)
    joints=(np.abs(((X/ (90+ (X*0)))%1)-.5)>.47)
    L=np.where(wall>0,.13+.13*fbm(6,60,20),L); L=np.where((wall>0)&joints,.03,L); L=np.where(top>0,.62,L)
    for i in range(7):
        x0=560+i*34;y=610+i*17+40;
        m=mask(lambda d:d.rectangle(P((x0,y),(x0+190-i*6,y+17)),fill=255)); L=np.where(m>0,.55 if i%1==0 else .2,L)
        m=mask(lambda d:d.rectangle(P((x0,y+7),(x0+190-i*6,y+17)),fill=255)); L=np.where(m>0,.08,L)
    engrave(vig(L),'beach',seed=11)

def fire(name='fire',burnt=False):
    gy=790; hill=lambda x,b,a,f,p:b+np.sin(x/f+p)*a+np.sin(x/f*2.3+p)*a*.35
    f1=fbm(21,520,240); smoke=np.clip(1-np.abs(X-(1240+ (gy-Y)*.32+ (f1-.5)*300))/(120+(gy-Y)*.42),0,1)*(Y<gy)
    if burnt:
        L=.10*np.clip(1-Y/700,0,1)+.30*np.clip(Y/760,0,1)**3+smoke**1.4*fbm(23,160,110)*.33
    else:
        L=smoke**1.1*fbm(23,170,120)**1.3*(.25+.95*np.clip(Y/gy,0,1)**1.5)+glow(1240,700,620,2)*.55+.03
    h1=hill(X,640,60,300,1.); L=np.where(Y>h1,.10+.06*fbm(24,40,14)+(0 if burnt else glow(1240,760,560)*.25),L)
    h2=hill(X,gy,14,420,.4); L=np.where(Y>h2,.20+.18*fbm(25,120,20)+(0 if burnt else glow(1240,860,760)*.5),L)
    x0,x1=1040,1440; 
    if not burnt:
        body=mask(lambda d:(d.rectangle(P((x0,560),(x1,gy+14)),fill=255),d.polygon(P((x0-30,565),(1240,430),(x1+30,565)),fill=255)))
        L=np.where(body>0,.05,L)
        fl=fbm(28,60,90); halo=gaussian_filter(body,38*S); L=np.where(body>0,L,np.maximum(L,halo*.75*(.35+fbm(27,120,80))))
        win=mask(lambda d:[d.rectangle(P((q,z),(q+40,z+54)),fill=255) for q,z in ((1085,612),(1220,612),(1350,612),(1085,710),(1350,710))],2)
        L=np.maximum(L,win*(.45+.4*fl))
        roof=mask(lambda d:d.line(P((x0-30,565),(1240,430),(x1+30,565)),fill=255,width=7*S),1.5); L=np.maximum(L,roof*.75)
        fr=fbm(30,90,150); lick=np.clip(1-np.abs(X-1240-(fr-.5)*150)/(190*np.clip((Y-190)/330,0,1)**1.3+1),0,1)*(Y>190)*(Y<560)*(body<=0); L=np.maximum(L,np.clip(lick**.8*(.2+1.1*fr)*np.clip((Y-170)/300,0,1),0,.92))
        L=np.where(mask(lambda d:d.rectangle(P((1210,715),(1268,gy+14)),fill=255))>0,.03,L)
    else:
        L=np.where(mask(lambda d:d.polygon(P((x0-20,gy-22),(x1+20,gy-22),(x1+50,gy+36),(x0-50,gy+36)),fill=255))>0,.42*fbm(29,40,18)+.15,L)
        ch=mask(lambda d:d.polygon(P((1205,470),(1275,462),(1290,gy),(1192,gy)),fill=255)); br=(np.abs((Y/15)%1-.5)>.4)|(np.abs((X/30+np.floor(Y/15)*.5)%1-.5)>.46)
        L=np.where(ch>0,np.where(br,.05,.42),L)
    r=np.random.default_rng(5)                      # bare trees
    def tree(d,x,y,l,a,wd):
        if l<9: return
        x2,y2=x+l*np.cos(a),y-l*np.sin(a); d.line(P((x,y),(x2,y2)),fill=255,width=max(1,int(wd*S)))
        for _ in range(2 if l>20 else 3): tree(d,x2,y2,l*r.uniform(.62,.8),a+r.uniform(-.55,.55),wd*.66)
    for tx,ty,l in ((250,860,130),(470,810,95),(1720,830,120),(90,900,150),(820,800,70)):
        t=mask(lambda d:tree(d,tx,ty,l,1.57,9)); L=np.where(t>.3,.02 if tx>1500 and not burnt else .015,L)
        L=np.maximum(L,np.where(t>.3,.0,0))
    engrave(vig(L*(1.45 if burnt else 1.1),.5),name,seed=31)

def bridge():
    fog=fbm(41,760,150); L=.05+.10*fog+glow(1500,520,900)*.12
    wt=700; L=np.where(Y>wt,.07+.16*(fbm(42,300,8,3)>.55),L)
    hills=600+np.sin(X/260+2)*38; L=np.where((Y>hills)&(Y<wt)&(X>1100),.05,L)
    r=np.random.default_rng(3)
    for _ in range(170):
        a,b=r.uniform(1120,1900),r.uniform(610,694); L=np.maximum(L,np.exp(-((X-a)**2+(Y-b)**2)/5)*.95)
    def struct(d):
        for tx,sc in ((560,1.),(1290,.55)):
            t0=700-470*sc
            for s in (-1,1): d.rectangle(P((tx+s*30*sc-9*sc,t0),(tx+s*30*sc+9*sc,725)),fill=255)
            for k in range(5): d.rectangle(P((tx-30*sc,t0+18*sc+k*88*sc),(tx+30*sc,t0+32*sc+k*88*sc)),fill=255)
        d.polygon(P((-20,606),(560,590),(1290,612),(1700,622),(1700,628),(1290,622),(560,606),(-20,626)),fill=255)
    def cab(d):
        def cat(x0,y0,x1,y1,sag,deck):
            pts=[(x0+(x1-x0)*t,y0+(y1-y0)*t+4*sag*t*(1-t)) for t in np.linspace(0,1,80)]
            d.line(P(*pts),fill=255,width=4*S)
            for q in pts[2:-2:3]: d.line(P(q,(q[0],deck)),fill=255,width=2)
        cat(560,232,1290,444,150,598); cat(560,232,-300,700,40,606); cat(1290,444,1760,620,20,618)
    s=mask(struct); L=np.where(s>0,.62,L); L=np.maximum(L,mask(cab)*.55)
    fb=np.clip(fbm(44,900,150)*1.9-.75,0,1)*np.exp(-((Y-600)/130)**2); L=L*(1-fb*.8)+fb*.42
    fg=880+np.sin(X/300)*22-(X/1920)*40; L=np.where(Y>fg,.10+.22*fbm(46,60,22)*np.clip((Y-fg)/60,0,1),L)
    engrave(vig(L*1.25),'bridge',seed=51)

def raid():
    sm=fbm(61,520,170); L=.03+.12*sm*np.clip(Y/800,0,1)
    for bx,a,wd in ((300,.33,.045),(820,-.22,.04),(1180,.16,.05),(1700,-.42,.045)):
        ang=np.arctan2(X-bx,980-Y); b=np.clip(1-np.abs(ang-a)/wd,0,1)**.6*np.clip((980-Y)/980,0,1)**.25; L=np.maximum(L,b*(.24+.26*sm))
    L=np.maximum(L,glow(1450,860,460,1.5)*.75*(.5+sm)); L=np.maximum(L,glow(420,880,330,1.6)*.55*(.5+sm))
    def city(d):
        r=np.random.default_rng(9); x=-20
        while x<1940:
            wd=r.integers(50,130); ht=r.integers(90,210); y=1080-120-ht; d.rectangle(P((x,y),(x+wd,1080)),fill=255); d.polygon(P((x-5,y+2),(x+wd/2,y-wd*.55),(x+wd+5,y+2)),fill=255); x+=wd-4
        d.rectangle(P((640,500),(712,1080)),fill=255); d.ellipse(P((632,418),(720,512)),fill=255); d.rectangle(P((662,380),(690,430)),fill=255); d.ellipse(P((656,352),(696,396)),fill=255); d.rectangle(P((674,318),(678,360)),fill=255)
        d.polygon(P((712,1080),(712,700),(800,610),(900,700),(900,1080)),fill=255); d.rectangle(P((1290,560),(1350,1080)),fill=255); d.polygon(P((1284,562),(1320,400),(1356,562)),fill=255)
    m=mask(city); e=np.clip(m-gaussian_filter(m,3),0,1); L=np.where(m>0,.02+e*.9,L)
    engrave(vig(L*1.5,.35),'raid',seed=71)

def shelves():
    L=np.full((h,w),.035,np.float32); lamp=glow(960,250,1050,1.5)
    r=np.random.default_rng(12); g=fbm(80,50,40)
    for si,sy in enumerate((330,585,840)):
        L=np.where(mask(lambda d:d.rectangle(P((120,sy),(1800,sy+16)),fill=255))>0,.25+lamp*.8,L)
        x=150;i=0
        while x<1700:
            wd=int(r.integers(120,175)); ht=int(r.integers(130,172))
            if not (si==1 and 5<=i<=6):
                f=mask(lambda d:d.rectangle(P((x,sy-ht),(x+wd,sy)),fill=255)); L=np.where(f>0,(.10+lamp*.42)*(.6+.7*g),L)
                L=np.where(mask(lambda d:d.rectangle(P((x-3,sy-ht),(x+wd+3,sy-ht+26)),fill=255))>0,.13+lamp*.62,L)
                L=np.where(mask(lambda d:d.rectangle(P((x+wd/2-26,sy-ht/2-6),(x+wd/2+26,sy-ht/2+24)),fill=255))>0,.2+lamp*.8,L)
            x+=wd+16;i+=1
    for px in (120,955,1786): L=np.where(mask(lambda d:d.rectangle(P((px,60),(px+16,1000)),fill=255))>0,.2+lamp*.5,L)
    fl=Y>900; L=np.where(fl&(L<.05),.03+lamp*.25,L)
    engrave(vig(L,.6),'shelves',seed=81)

def road():
    L=.05+.34*np.clip(Y/620,0,1)**2.4*(.5+.8*fbm(91,800,110))
    for b,a,f,p,v in ((560,70,330,.6,.09),(640,45,210,2.2,.06)):
        hh=b+np.sin(X/f+p)*a+np.sin(X/f*2.1)*a*.3; tr=fbm(92,14,60,3)*16; L=np.where(Y>hh-tr,v+.05*fbm(93,30,30),L)
    L=np.where(Y>760,.13+.2*fbm(94,70,16),L)
    rd=mask(lambda d:d.polygon(P((-200,1080),(760,762),(830,762),(1000,1080)),fill=255)); L=np.where(rd>0,.32+.1*fbm(95,80,10),L)
    L=np.where(mask(lambda d:[d.polygon(P((390+q*92-(q*q)*2,1080-q*60),(410+q*92-(q*q)*2,1080-q*60),(446+q*92-(q*q)*2,1050-q*60),(434+q*92-(q*q)*2,1050-q*60)),fill=255) for q in range(5)])>0,.75,L)
    engrave(vig(L*1.35),'road',seed=101)
S_=dict(beach=beach,fire=fire,ash=lambda:fire('ash',True),bridge=bridge,raid=raid,shelves=shelves,road=road)
for n in (sys.argv[1:] or S_): S_[n](); print(n)
