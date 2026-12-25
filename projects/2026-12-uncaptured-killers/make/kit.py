"""Small helpers that turn a list of shots into HyperFrames scenes, timed to the recording."""
import json,os,html,re
B=os.path.dirname(os.path.abspath(__file__)); E=B+'/../edit/'
WORDS=json.load(open(B+'/word-timings.json')); MAPS=json.load(open(B+'/maps.json'))
CREAM,PINK,GREY,DG,LINE,INK='#F2E9D0','#FF93BE','#9C9789','#24262A','#4A4D53','#101113'
def at(word,after):
    for w,a,b in WORDS:
        if a>=after-.02 and re.sub(r'[^a-z0-9]','',w.lower()).startswith(word.lower()) and a<after+4: return round(a,2)
    print('CHECK',word,after,[(w.strip(),a) for w,a,b in WORDS if after-3<a<after+3]); return after
TAIL=.5
SFX=[]
def sfx(name,t,db=0): SFX.append((name,round(t,2),db))
class Shot:
    def __init__(s,sec,t): s.sec=sec;s.t=t;s.h=[];s.fx=[];s.n=0;s.svgb=[];s.srcs=[];s.up=False;s.paper=False;sec.shots.append(s)
    def id(s): s.n+=1;return f'{s.sec.name}-{s.sec.shots.index(s)+1}-{s.n}'
    def fade(s,i,t,d=.6,to=1): s.fx.append(['f',i,t,d,to]);return s
    def out(s,i,t,d=.5,to=0): s.fx.append(['o',i,t,d,to])
    def art(s,name,z0=1.0,z1=1.07,ox=50,oy=50,scrim=None,dim=1,label=True,folder='art'):
        i=s.id(); s.h.append(f'<img id="{i}" class="art" alt="" src="assets/{folder}/{name}.jpg" style="transform-origin:{ox}% {oy}%;opacity:{dim}" />'); s.fx.append(['z',i,z0,z1])
        if scrim: s.h.append(f'<div class="scrim {scrim}"></div>')
        if label: s.h.append('<p class="note">Illustration</p>')
    def photo(s,name,x,y,w,h,t=None,cap=None,pos='50% 50%',folder='photos'):
        i=s.id(); s.h.append(f'<img id="{i}" class="photo" alt="" src="assets/{folder}/{name}.jpg" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-position:{pos}" />'); s.fade(i,s.t+.3 if t is None else t,.8); return i
    def face(s,name,x,y,w,h,t,cap=None,sub=None,pos='50% 30%',alleged=False,size=48):
        s.photo(name,x,y,w,h,t,pos=pos,folder='people')   # a real portrait, with the name under it
        if alleged: s.g(f'<rect x="{x-10}" y="{y-10}" width="{w+20}" height="{h+20}" stroke="{PINK}" stroke-width="5" stroke-dasharray="18 12" fill="none"/>',t+.2)
        if cap: s.g(svgt(cap,x,y+h+66,size,600)+(svgt(sub,x,y+h+120,40,450,fill=GREY) if sub else ''),t+.1)
    def text(s,txt,x=192,y=300,w=1500,size=132,t=None,color=None,weight=600,align=None,lh=None,d=.6,cls=''):
        i=s.id(); st=f'left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;font-weight:{weight};'
        if color: st+=f'color:{color};'
        if align: st+=f'text-align:{align};'
        if lh: st+=f'line-height:{lh};'
        if size<80: st+='letter-spacing:-.015em;'
        s.h.append(f'<p id="{i}" class="t {cls}" style="{st}">{txt}</p>')
        if t!=0: s.fade(i,s.t+.4 if t is None else t,d)
        return i
    def src(s,txt,t=None,w=1500,x=196): i=s.id(); s.srcs.append(i); s.h.append(f'<p id="{i}" class="src" style="left:{x}px;width:{w}px">{txt}</p>'); s.fade(i,s.t+.5 if t is None else t); return i
    def cred(s,txt): s.h.append(f'<p class="cred">{txt}</p>')
    def fact(s,txt,t,src,size=62):   # the correction band: always the same place and look
        i=s.id(); s.up=True; s.factid=i; s.h.append(f'<div id="{i}" class="fact"><p class="fh">Fact check</p><p style="font-size:{size}px">{txt}</p><p class="fs">{src}</p></div>'); s.fade(i,t,.25); sfx('stamp',t)
    def allegedly(s,t,x=192,y=700,size=132): return s.text('allegedly.',x,y,900,size,t,PINK,d=.15)
    # svg pieces: drawn into one full-frame svg per shot
    def g(s,inner,t=None,d=.6,extra=''):
        i=s.id(); s.svgb.append(f'<g id="{i}" {extra}>{inner}</g>')
        if t is not None: s.fade(i,t,d)
        return i
    def line(s,dd,t,d=1.4,color=CREAM,w=6,ease=None):
        i=s.id(); s.svgb.append(f'<path id="{i}" d="{dd}" stroke="{color}" stroke-width="{w}" pathLength="1" stroke-dasharray="1 1.01" stroke-dashoffset="1" fill="none"/>'); s.fx.append(['d',i,t,d]);return i
    def flush(s):
        if s.svgb: s.h.append(f'<svg class="full" width="1920" height="1080" viewBox="0 0 1920 1080" fill="none">{"".join(s.svgb)}</svg>'); s.svgb=[]
    def map(s,key,push=1.05,ox=70,oy=55,scrim='left',extra=''):
        m=MAPS[key];i=s.id()
        s.h.append(f'<svg id="{i}" class="full" width="1920" height="1080" viewBox="0 0 1920 1080" fill="none" style="transform-origin:{ox}% {oy}%"><path d="{m["rest"]}" fill="#17191C"/><path d="{m["hi"]}" fill="{DG}"/><path d="{m["lines"]}" stroke="#3A3D42" stroke-width="2.5"/><path d="{m["hi"]}" stroke="{GREY}" stroke-width="3.5"/>{extra}@@{i}@@</svg>'+(f'<div class="scrim {scrim}"></div>' if scrim else ''))
        s.fx.append(['z',i,1,push]); s.mapid=i; s.mapin=[]; return {k:tuple(v) for k,v in m['p'].items()}
    def mg(s,inner,t,d=.5): i=s.id(); s.mapin.append(f'<g id="{i}">{inner}</g>'); s.fade(i,t,d); return i
    def mline(s,dd,t,d=1.5,w=7):
        i=s.id(); s.mapin.append(f'<path id="{i}" d="{dd}" stroke="{CREAM}" stroke-width="{w}" pathLength="1" stroke-dasharray="1 1.01" stroke-dashoffset="1"/>'); s.fx.append(['d',i,t,d])
    def pt(s,p,label,t,dx=30,dy=14,anchor='start',size=44,r=14):
        return s.mg(f'<circle cx="{p[0]}" cy="{p[1]}" r="{r}" fill="{CREAM}"/>'+svgt(label,p[0]+dx,p[1]+dy,size,anchor=anchor),t)
    def timeline(s,pts,y=640,x0=230,x1=1690,t0=None):
        n=len(pts); xs=[p.get('x',x0+(x1-x0)*k/(n-1)) for k,p in enumerate(pts)]
        s.line(f'M{x0} {y}H{x1}',t0 or s.t+.5,1.6,LINE)
        for k,p in enumerate(pts):
            a='start' if k==0 else ('end' if k==n-1 else 'middle'); xx=xs[k]-(14 if a=='start' else -14 if a=='end' else 0)
            c=f'<circle cx="{xs[k]}" cy="{y}" r="16" fill="{CREAM}"/>'
            s.g(c+svgt(p['a'],xx,y-58,72,600,a)+svgt(p['b'],xx,y+84,46,450,a)+(svgt(p['c'],xx,y+142,46,450,a) if p.get('c') else ''),p['t'])
def svgt(txt,x,y,size=44,weight=500,anchor='start',fill=CREAM,extra=''):
    ls='-.03em' if size>=80 else '-.01em'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" stroke="none" letter-spacing="{ls}" {extra}>{txt}</text>'
class Section:
    def __init__(s,name,start,end,video): s.name=name;s.start=start;s.end=end;s.shots=[];s.last=False;video.append(s)
    def shot(s,t): return Shot(s,t)
    def write(s):
        L=s.end-s.start; body=[];fx=[]; sh=s.shots
        for k,a in enumerate(sh):   # hold the previous picture until this shot has something to show
            if k and not any(f[0]=='z' for f in a.fx):
                first=[f[2] for f in a.fx if f[0] in 'fd' and f[1] not in a.srcs]
                if first and min(first)-.3>a.t: a.t=round(min(first)-.3,2)
        for k,a in enumerate(sh):
            nx=sh[k+1].t+TAIL if k+1<len(sh) else s.end; a.flush()
            if a.up: a.h=[q.replace('class="note"','class="note up"') for q in a.h]
            if a.up: a.h.sort(key=lambda q:'class="fact"' in q)
            if hasattr(a,'mapid'): a.h=[q.replace(f'@@{a.mapid}@@',''.join(a.mapin)) for q in a.h]
            st=round(a.t-s.start,2); du=round(min(nx,s.end)-a.t,2); cid=f'{s.name}-s{k+1}'
            body.append(f'    <section id="{cid}" class="clip" data-start="{st}" data-duration="{du}" data-track-index="{k%2+1}" style="z-index:{k+1}"><div id="{cid}-in" class="in{" paper" if a.paper else ""}" data-layout-allow-overlap>\n      '+'\n      '.join(a.h)+'\n    </div></section>')
            if a.t>0: fx.append(['f',cid+'-in',st,TAIL,1])
            for f in a.fx:
                if f[0]=='z': fx.append(['z',f[1],st,du,f[2],f[3]])
                else: fx.append([f[0],f[1],round(max(f[2],a.t)-s.start,2)]+f[3:])
        out=f'''<!-- Made by make/build.py. Change the shot there and run it again. -->
<!doctype html>
<html>
<body>
<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{s.name}" data-width="1920" data-height="1080">
{chr(10).join(body)}
  </div>
  <script>
    {{
      const fx = {json.dumps(fx,separators=(",",":"))};
      const tl = gsap.timeline({{ paused: true }});
      for (const [k, id, t, d, a, b] of fx) {{
        const e = "#" + id;
        if (k === "f") tl.fromTo(e, {{ opacity: 0 }}, {{ opacity: a, duration: d, ease: "power1.out" }}, t);
        if (k === "o") tl.to(e, {{ opacity: a, duration: d, ease: "power1.inOut" }}, t);
        if (k === "d") tl.fromTo(e, {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: d, ease: "power1.inOut" }}, t);
        if (k === "z") tl.fromTo(e, {{ scale: a }}, {{ scale: b, duration: d, ease: "none" }}, t);
        if (k === "p") tl.fromTo(e, {{ x: 0, y: 0 }}, {{ x: a, y: b, duration: d, ease: "power1.inOut" }}, t);
      }}
      window.__timelines["{s.name}"] = tl;
    }}
  </script>
</template>
</body>
</html>
'''
        open(E+f'compositions/{s.name}.html','w').write(out)
CSS='''
    @font-face{font-family:"Schibsted Grotesk";src:url("assets/fonts/schibsted-grotesk.woff2") format("woff2");font-weight:400 900}
    #root{position:absolute;inset:0;background:#101113;color:#F2E9D0;font-family:"Schibsted Grotesk";overflow:hidden}
    .clip,.in{position:absolute;inset:0;overflow:hidden}
    .in{background:#101113}
    .art{position:absolute;inset:0;width:1920px;height:1080px;object-fit:cover}
    .photo{position:absolute;object-fit:cover}
    .full{position:absolute;inset:0;font-family:"Schibsted Grotesk"}
    .scrim{position:absolute;inset:0}
    .left{background:linear-gradient(90deg,rgba(16,17,19,.94) 0%,rgba(16,17,19,.78) 38%,rgba(16,17,19,0) 66%)}
    .right{background:linear-gradient(270deg,rgba(16,17,19,.94) 0%,rgba(16,17,19,.75) 38%,rgba(16,17,19,0) 66%)}
    .bottom{background:linear-gradient(0deg,rgba(16,17,19,.95) 0%,rgba(16,17,19,.72) 30%,rgba(16,17,19,0) 62%)}
    .topp{background:linear-gradient(180deg,rgba(16,17,19,.93) 0%,rgba(16,17,19,.7) 34%,rgba(16,17,19,0) 66%)}
    .t{position:absolute;margin:0;line-height:1.08;letter-spacing:-.035em;white-space:pre-line}
    .src{position:absolute;bottom:108px;margin:0;font-size:36px;line-height:1.3;font-weight:450;color:#9C9789}
    .note{position:absolute;right:96px;bottom:54px;margin:0;padding:6px 16px 8px;font-size:36px;line-height:1.2;font-weight:450;color:#B9B4A5;background:rgba(16,17,19,.82)}
    .left2{background:linear-gradient(90deg,rgba(16,17,19,.94) 0%,rgba(16,17,19,.7) 30%,rgba(16,17,19,0) 48%)}
    .cred{position:absolute;left:96px;bottom:54px;margin:0;padding:6px 16px 8px;font-size:36px;line-height:1.2;font-weight:450;color:#B9B4A5;background:rgba(16,17,19,.82)}
    .up{bottom:auto;top:54px}
    .paper{background:#F2E9D0}
    .paper .t{color:#101113} .paper .src{color:#5A5648}
    .fact{position:absolute;left:0;right:0;bottom:0;padding:34px 192px 40px;background:#F2E9D0;color:#101113}
    .fact p{margin:0;font-weight:600;line-height:1.16;letter-spacing:-.02em;max-width:1536px}
    .fact .fh{font-size:40px;font-weight:700;margin-bottom:8px;letter-spacing:-.01em}
    .fact .fs{font-size:36px;font-weight:450;margin-top:12px;color:#5A5648;letter-spacing:0}
    .tops{background:linear-gradient(180deg,rgba(16,17,19,.8) 0%,rgba(16,17,19,.45) 26%,rgba(16,17,19,0) 42%)}
  '''
