"""Turns a list of shots into HyperFrames scenes in the cartoon style. See brand/CARTOON-STYLE.md."""
import json,os,re,subprocess,hashlib
from sets import *
import cast,props
FR=30
q=lambda t:round(round(t*FR)/FR,4)
class Film:
    def __init__(s,edit,tools): s.edit=edit;s.tools=tools;s.sp={};s.k={};s.sets={};s.shots=[];s.sfx=[];s.noedge=set()
    def sprite(s,name,svg,edge=True):
        s.sp[name]=svg
        if not edge: s.noedge.add(name)
        return name
    def host(s,p='open',m='talk',b='raise',hat=True,**k):
        n='host-'+'-'.join([p if hat else 'hatoff',m,b]+[f'{a}{v}' for a,v in k.items() if a!='item'])
        return s.sprite(n,cast.detective(p,m,b,hat,**k))
    def who(s,f,p='down',m='flat',b='flat',**k): return s.sprite('-'.join([f,p,m,b]+[str(v) for v in k.values()]),getattr(cast,f)(p,m,b,**k))
    def thing(s,f,*a,edge=True): n=re.sub(r'[^a-z0-9-]+','_','-'.join([f]+[str(x).lower() for x in a])); return s.sprite(n if len(n)<48 else n[:36]+hashlib.md5(n.encode()).hexdigest()[:6],getattr(props,f)(*a),edge)
    def place(s,name,svg): s.sets[name]=svg;return name
    def shot(s,t,bg='ink',zoom=None,ease='none'): x=Shot(s,q(t),bg,zoom,ease);s.shots.append(x);return x
    def snd(s,n,t,db=0): s.sfx.append((n,round(t,3),db))
SOUND={'pop':('pop',0),'up':('swish',-4),'left':('swish',-2),'right':('swish',-2),'peek':('swish',-2),'drop':('thud',0),'stamp':('stamp',0)}
class Shot:
    def __init__(s,f,t,bg,zoom,ease): s.f=f;s.t=t;s.bg=bg;s.zoom=zoom;s.ease=ease;s.low=[];s.top=[];s.fx=[];s.n=0;s.quiet=False
    def add(s,html,t,anim,top,snd,until=None,move=(),wob=None,origin='50% 50%',rot=0):
        t=s.t if t is None else q(t); s.n+=1; i=f'@@-{s.n}'
        (s.top if top else s.low).append(f'<div id="{i}" class="m"><div id="{i}i" class="i" style="transform-origin:{origin}">{html}</div></div>')
        if anim=='cut' and t<=s.t and not rot: pass
        else: s.fx.append([anim,i+'i',t,rot])
        if until: s.fx.append(['off',i+'i',q(until)])
        x=y=0
        for (a,d,dx,dy,*e) in move: s.fx.append(['mv',i,q(a),d,x,y,x+dx,y+dy,(e or ['none'])[0]]); x+=dx;y+=dy
        if wob: s.fx.append(['wob',i+'i',q(wob[0]),wob[1]])
        if snd is None and anim in SOUND: s.f.snd(SOUND[anim][0],t+(.18 if anim=='drop' else .06 if anim=='stamp' else 0),SOUND[anim][1])
        elif snd: s.f.snd(snd,t)
        return i
    def put(s,name,x,y,k=1,t=None,anim='cut',flip=False,top=False,snd=None,rot=0,clip=None,**kw):
        s.f.k[name]=max(s.f.k.get(name,0),k)
        c=f'<div class="full" style="clip-path:circle({clip[2]}px at {clip[0]}px {clip[1]}px)">' if clip else ''
        return s.add(f'{c}<img alt="" src="assets/sprites/{name}.png" style="[[{name}|{x}|{y}|{k}|{int(flip)}]]" />'+('</div>' if c else ''),t,anim,top,snd,origin=f'{x}px {y}px',rot=rot,**kw)
    def swap(s,seq,x,y,k,top=False,flip=False):   # one figure, new pose on each phrase: [(time, sprite)]
        for j,(t,n) in enumerate(seq): s.put(n,x,y,k,t,'cut' if j==0 else 'snap',flip,top,until=seq[j+1][0] if j+1<len(seq) else None)
    def walk(s,a,b,x,y,k,t0,t1,dx,flip=False,step=.15,top=False,dy=0):
        z=t0;j=0;v=dx/(t1-t0)
        s.put(a,x,y,k,t0,'cut',flip,top,move=[(t0,t1-t0,dx,dy)]);i1=s.n; s.put(b,x,y,k,t0,'cut',flip,top,move=[(t0,t1-t0,dx,dy)]);i2=s.n
        s.fx.append(['alt',f'@@-{i1}i',f'@@-{i2}i',q(t0),q(t1),step])
    def text(s,t_,x,y,size=120,color=CR,t=None,anim='cut',w=1700,align='left',weight=850,top=True,cls='',rot=0,snd=None,lh=1.02,**kw):
        ox={'left':x,'center':x+w/2,'right':x+w}[align]
        return s.add(f'<p class="t {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;color:{color};text-align:{align};font-weight:{weight};line-height:{lh}">{t_}</p>',t,anim,top,snd,origin=f'{ox}px {y+size*.55:.0f}px',rot=rot,**kw)
    def tag(s,t_,x,y,size=56,t=None,anim='pop',rot=-2,color=INK,bg=PAPER,top=True,snd=None,**kw): # a strip of paper, centred on x,y
        return s.add(f'<p class="tag" style="left:{x-800}px;top:{y-size}px;width:1600px;font-size:{size}px;"><span style="color:{color};background:{bg}">{t_}</span></p>',t,anim,top,snd,origin=f'{x}px {y}px',rot=rot,**kw)
    def stamp(s,t_,x,y,size=150,t=None,color=RED,rot=-8,**kw):
        return s.add(f'<p class="stamp" style="left:{x-900}px;top:{y-size*.75:.0f}px;width:1800px;font-size:{size}px;color:{color}"><span>{t_}</span></p>',t,'stamp',True,kw.pop('snd',None),origin=f'{x}px {y}px',rot=rot,**kw)
    def svg(s,inner,t=None,anim='cut',top=False,origin='960px 540px',snd='',**kw): return s.add(f'<svg class="full" width="1920" height="1080" viewBox="0 0 1920 1080">{inner}</svg>',t,anim,top,snd,origin=origin,**kw)
    def line(s,d,t,dur,c=RED,w=14,top=False,dash=False):
        s.n+=1;i=f'@@-{s.n}'
        if dash: body=f'<defs><mask id="{i}k" maskUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><path id="{i}" d="{d}" stroke="#fff" stroke-width="{w+8}" fill="none" pathLength="1" stroke-dasharray="1 1.01"/></mask></defs><path d="{d}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{w*2.2} {w*1.6}" fill="none" mask="url(#{i}k)"/>'
        else: body=f'<path id="{i}" d="{d}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" fill="none" pathLength="1" stroke-dasharray="1 1.01"/>'
        (s.top if top else s.low).append(f'<svg class="full" width="1920" height="1080" viewBox="0 0 1920 1080">{body}</svg>'); s.fx.append(['draw',i,q(t),dur])
    def disc(s,c,x=960,y=560,r=430): s.low.append(f'<svg class="full" width="1920" height="1080" viewBox="0 0 1920 1080"><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/></svg>')
    def photo(s,name,x,y,w,h,t=None,anim='cut',cap=None,rot=0,pos='50% 40%',top=False,snd=None):
        return s.add(f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img alt="" src="assets/photos/{name}.jpg" style="object-position:{pos}" /></div>',t,anim,top,snd,origin=f'{x+w/2}px {y+h/2}px',rot=rot)
    def src(s,t_): s.top.append(f'<p class="src">{t_}</p>')
    def dim(s,t,blur=9,bright=.5,d=.18): s.fx.append(['dim','@@-low',q(t),d,blur,bright])
    def shake(s,t,a=26,d=.45): s.fx.append(['shake','@@-in',q(t),a,d])
JS='''
      const tl = gsap.timeline({ paused: true });
      const S = (e, v, t) => tl.set(e, v, t);
      const early = (t) => Math.max(0, t - 0.003); // finished just before its frame, so no frame is ever empty
      for (const f of fx) {
        const [k, id, t, a, b] = f, e = "#" + id, r = a || 0;
        if (k === "cut") { tl.fromTo(e, { opacity: 0, rotation: r }, { opacity: 1, rotation: r, duration: 0.001, ease: "none" }, early(t)); }
        if (k === "snap") { tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: 0.001 }, early(t)); tl.fromTo(e, { scaleY: 0.965, scaleX: 1.02 }, { scaleY: 1, scaleX: 1, duration: 0.14, ease: "power2.out", immediateRender: false }, t); }
        if (k === "fade") tl.fromTo(e, { opacity: 0, rotation: r }, { opacity: 1, rotation: r, duration: 0.12, ease: "none" }, t);
        if (k === "pop") tl.fromTo(e, { scale: 0, rotation: r - 8 }, { scale: 1, rotation: r, duration: 0.27, ease: "back.out(1.6)" }, t);
        if (k === "up") tl.fromTo(e, { y: 1100, rotation: r }, { y: 0, rotation: r, duration: 0.3, ease: "back.out(1.1)" }, t);
        if (k === "left") tl.fromTo(e, { x: -1700, rotation: r }, { x: 0, rotation: r, duration: 0.33, ease: "power3.out" }, t);
        if (k === "right") tl.fromTo(e, { x: 1700, rotation: r }, { x: 0, rotation: r, duration: 0.33, ease: "power3.out" }, t);
        if (k === "drop") tl.fromTo(e, { y: -1100, rotation: r }, { y: 0, rotation: r, duration: 0.2, ease: "power2.in" }, t);
        if (k === "stamp") tl.fromTo(e, { scale: 2.4, opacity: 0, rotation: r }, { scale: 1, opacity: 1, rotation: r, duration: 0.1, ease: "power2.in" }, t);
        if (k === "off") S(e, { opacity: 0 }, t);
        if (k === "mv") tl.fromTo(e, { x: f[4], y: f[5] }, { x: f[6], y: f[7], duration: a, ease: f[8], immediateRender: f[4] === 0 && f[5] === 0 }, t);
        if (k === "wob") { const n = Math.round(a / 0.12); for (let i = 0; i < n; i++) S(e, { rotation: i % 2 ? 2.5 : -2.5 }, t + i * 0.12); S(e, { rotation: 0 }, t + n * 0.12); }
        if (k === "alt") { const A = "#" + f[1], B = "#" + f[2]; let i = 0; for (let z = f[3]; z < f[4]; z += f[5], i++) { S(A, { opacity: i % 2 ? 0 : 1 }, early(z)); S(B, { opacity: i % 2 ? 1 : 0 }, early(z)); } }
        if (k === "draw") tl.fromTo(e, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: a, ease: "power1.inOut" }, t);
        if (k === "dim") tl.fromTo(e, { filter: "blur(0px) brightness(1)" }, { filter: `blur(${f[4]}px) brightness(${f[5]})`, duration: a, ease: "none" }, t);
        if (k === "shake") { const w = [1, -0.8, 0.6, -0.45, 0.3, -0.15, 0]; w.forEach((v, i) => S(e, { x: v * a, y: -v * a * 0.5, scale: i < 6 ? 1.05 : 1 }, early(t + (i * b) / 7))); }
        if (k === "peek") tl.fromTo(e, { x: -430, rotation: r }, { x: 0, rotation: r, duration: 0.4, ease: "back.out(1.3)" }, t);
        if (k === "zoom") tl.fromTo(e, { scale: f[4] }, { scale: f[5], duration: a, ease: f[6] }, t);
        if (k === "spin") tl.fromTo(e, { rotation: 0 }, { rotation: 14, duration: a, ease: "none" }, t);
      }
'''
CSS='''
    @font-face{font-family:"Schibsted Grotesk";src:url("assets/fonts/schibsted-grotesk.woff2") format("woff2");font-weight:400 900}
    #root{position:absolute;inset:0;background:#101113;color:#F2E9D0;font-family:"Schibsted Grotesk";overflow:hidden}
    .clip,.in,.low,.m,.i,.full{position:absolute;inset:0} .clip{overflow:hidden}
    .bg{position:absolute;inset:0;width:1920px;height:1080px}
    .i img{position:absolute}
    .t{position:absolute;margin:0;letter-spacing:-.035em;white-space:pre-line}
    .tag,.stamp{position:absolute;margin:0;text-align:center;white-space:nowrap;font-weight:800;letter-spacing:-.02em;line-height:1.1}
    .tag span{display:inline-block;padding:.22em .5em .3em;box-shadow:5px 7px 8px rgba(0,0,0,.4)}
    .stamp span{display:inline-block;padding:.08em .3em .14em;border:.075em solid currentColor;border-radius:.12em;font-weight:900;background:#FBF6E6}
    .ph{position:absolute;border:16px solid #FBF6E6;box-shadow:8px 12px 22px rgba(0,0,0,.5);background:#FBF6E6;overflow:hidden} .ph img{position:absolute;width:100%;height:100%;object-fit:cover}
    .src{position:absolute;left:0;bottom:0;margin:0;padding:10px 28px 14px 60px;font-size:36px;line-height:1.2;font-weight:500;color:#C9C3B0;background:rgba(16,17,19,.84)}
'''
def build(f,scenes,end,audio):
    "scenes: [(name, first time)], a new file every few shots"
    b=[(n,q(a)) for n,a in scenes]; S=sorted(f.shots,key=lambda x:x.t)
    os.makedirs(f.edit+'/compositions',exist_ok=True); A=f.edit+'/assets/'
    kmax={n:min(3.8,max(.5,k)) for n,k in f.k.items()}
    jobs=dict(defs=DEFS,out=A+'sprites',setout=A+'sets',meta=A+'sprites.json',sprites=[],sets=[])
    old=json.load(open(A+'.done.json')) if os.path.exists(A+'.done.json') else {}
    now={}
    for n,k in kmax.items():
        now[n]=[f.sp[n],round(k,2)]
        if old.get(n)!=now[n] or not os.path.exists(A+f'sprites/{n}.png'): jobs['sprites'].append(dict(name=n,svg=f.sp[n],k=k,edge=n not in f.noedge,sw=16 if n not in f.noedge else 14))
    for n,v in f.sets.items():
        now['set-'+n]=v
        if old.get('set-'+n)!=v or not os.path.exists(A+f'sets/{n}.jpg'): jobs['sets'].append(dict(name=n,svg=v))
    if jobs['sprites'] or jobs['sets']:
        json.dump(jobs,open('/tmp/jobs.json','w')); subprocess.run(['node',os.path.dirname(os.path.abspath(__file__))+'/render.mjs','/tmp/jobs.json',A+'fonts/schibsted-grotesk.woff2'],check=True,env={**os.environ,'TOOLS':f.tools+'/x.js'})
        json.dump(now,open(A+'.done.json','w'))
    M=json.load(open(A+'sprites.json')); hosts=[]
    def place(m):
        n,x,y,k,fl=m[1].split('|'); x,y,k=float(x),float(y),float(k); d=M[n]; w=d['w']*k;h=d['h']*k
        lx=x+d['x']*k if fl=='0' else x-(d['x']+d['w'])*k
        return f'left:{lx:.1f}px;top:{y+d["y"]*k:.1f}px;width:{w:.1f}px;height:{h:.1f}px'+(';transform:scaleX(-1)' if fl=='1' else '')
    for j,(n,a) in enumerate(b):
        z=b[j+1][1] if j+1<len(b) else q(end); body=[];fx=[]
        G=[x for x in S if a<=x.t<z]
        for i,x in enumerate(G):
            e=G[i+1].t if i+1<len(G) else z; c=f'{n}-{i+1}'; r=lambda v:round(v-a,4)
            if x.bg=='ink': bg=''
            elif isinstance(x.bg,tuple): cc,rays=burst(*x.bg); bg=f'<div class="bg" style="background:{cc}"></div><svg id="{c}-rays" class="full" width="1920" height="1080" viewBox="-960 -540 1920 1080" style="overflow:visible">{rays}</svg>'; fx.append(['spin',c+'-rays',r(x.t),round(e-x.t,3)])
            elif x.bg.startswith('#'): bg=f'<div class="bg" style="background:{x.bg}"></div>'
            else: bg=f'<img class="bg" alt="" src="assets/sets/{x.bg}.jpg" />'
            H=(f'<div id="{c}-low" class="low">{bg}'+'\n      '.join(x.low)+'</div>'+'\n      '.join(x.top)).replace('@@',c)
            H=re.sub(r'\[\[(.*?)\]\]',place,H)
            body.append(f'    <section id="{c}" class="clip" data-start="{r(x.t)}" data-duration="{round(e-x.t,4)}" data-track-index="1"><div id="{c}-in" class="in" data-layout-allow-overflow data-layout-allow-overlap>\n      {H}\n    </div></section>')
            if x.zoom: fx.append(['zoom',c+'-low',r(x.t),round(e-x.t,3),*x.zoom,x.ease])
            for g in x.fx:
                g=[v.replace('@@',c) if isinstance(v,str) else v for v in g]
                if g[0]=='alt': g[3]=r(g[3]);g[4]=r(min(g[4],e))
                else: g[2]=max(r(g[2]),r(x.t))
                fx.append(g)
        open(f'{f.edit}/compositions/{n}.html','w').write(f'<!-- Made by make/build.py. Change the shot there and run it again. -->\n<!doctype html>\n<html>\n<body>\n<template>\n  <style>{CSS}</style>\n  <div id="root" data-composition-id="{n}" data-width="1920" data-height="1080">\n'+'\n'.join(body)+f'\n  </div>\n  <script>\n    {{\n      const fx = {json.dumps(fx,separators=(",",":"))};{JS}      window.__timelines["{n}"] = tl;\n    }}\n  </script>\n</template>\n</body>\n</html>\n')
        hosts.append(f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{a}" data-duration="{round(z-a,4)}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    open(f.edit+'/index.html','w').write('<!doctype html>\n<html lang="en">\n  <head>\n    <meta charset="UTF-8" />\n    <meta name="viewport" content="width=1920, height=1080" />\n    <script src="assets/gsap.min.js"></script>\n    <style>*{box-sizing:border-box} html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#101113}</style>\n  </head>\n  <body>\n'+f'    <div id="root" data-composition-id="main" data-start="0" data-duration="{q(end)}" data-width="1920" data-height="1080">\n'+'\n'.join(hosts)+f'\n      <audio id="sound" class="clip" src="{audio}" data-start="0" data-duration="{q(end)}" data-track-index="2" data-track-kind="audio" data-volume="1"></audio>\n    </div>\n    <script>\n      window.__timelines = window.__timelines || {{}};\n      window.__timelines["main"] = gsap.timeline({{ paused: true }});\n    </script>\n  </body>\n</html>\n')
    print(len(S),'shots,',round(len(S)/end*60,1),'a minute,',len(kmax),'pictures')
