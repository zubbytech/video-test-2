"""Original, licence-free music bed and sound effects, mixed under the recording. Run: python3 sound.py /path/to/ffmpeg
Never run this beside a render."""
import numpy as np, wave, json, os, subprocess, sys
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.ndimage import gaussian_filter1d
B=os.path.dirname(os.path.abspath(__file__)); FF=sys.argv[1]; SR=48000; TMP='/tmp/b/'; C=json.load(open(B+'/sound-cues.json')); T=C['end']; N=int(T*SR)
# the voice: same words, same timing; only cleaned, levelled and brought to 48 kHz
subprocess.run([FF,'-loglevel','error','-y','-i',B+'/../audio/voiceover.wav','-af','aresample=48000:resampler=soxr,highpass=f=75,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=4200:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140:makeup=1.5,loudnorm=I=-15:TP=-1.5:LRA=8,aresample=48000','-ac','1','-c:a','pcm_s16le',TMP+'vo.wav'],check=True)
w=wave.open(TMP+'vo.wav'); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; vo=np.zeros(N,np.float32); vo[:min(N,len(v))]=v[:N]
r=np.random.default_rng(16); f=lambda m:440*2**((m-69)/12); db=lambda x:10**(x/20)
filt=lambda x,k,hz,o=2: sosfilt(butter(o,hz,k,fs=SR,output='sos'),x).astype(np.float32)
# ---- music: slow strings in C minor, one low piano-like note per bar
CH=[(36,48,55,60,63),(32,48,56,60,63),(29,48,53,56,60),(31,47,55,59,62),(36,48,55,58,63),(34,46,53,58,62),(32,51,56,60,63),(31,50,55,59,65)]
L=np.zeros(N,np.float32);R=np.zeros(N,np.float32); bar=12.; xf=4.
def note(m,d,ph):
    t=np.arange(int(d*SR))/SR; o=np.zeros((2,len(t)),np.float32); vib=1+.0015*np.sin(2*np.pi*(4.4+ph)*t+ph*9)
    for c,det in ((0,-.002),(1,.002),(0,.0008),(1,-.001)):
        base=2*np.pi*np.cumsum(f(m)*(1+det)*vib)/SR
        for h in range(1,8):
            if f(m)*h>2400: break
            o[c]+=(np.sin(base*h+r.random()*6.28)/h**1.8).astype(np.float32)
    return o
for k in range(int(T/bar)+1):
    d=bar+xf; ch=CH[k%8]; a=int(k*bar*SR)
    if a>=N: break
    for j,m in enumerate(ch):
        x=note(m,d,r.random()); t=np.arange(x.shape[1])/SR; env=np.sin(np.clip(t/xf,0,1)*np.clip((d-t)/xf,0,1)*np.pi/2); sw=1 if j<2 else .4+.6*np.sin(np.pi*np.clip(t/d,0,1))**2; e=min(N,a+len(t)); g=(.8,.5,.4,.33,.28)[j]
        L[a:e]+=(x[0]*env*sw*g)[:e-a]; R[a:e]+=(x[1]*env*sw*g)[:e-a]
    for b,(m,p) in enumerate(((ch[4]+12,.35),(ch[3]+12,.65),(ch[2]+12,.45))):
        s0=a+int((b*4+.0)*SR); t=np.arange(int(4*SR))/SR; x=sum(np.sin(2*np.pi*f(m)*h*(1+.0004*h*h)*t)*np.exp(-t*(1.1+.7*h))/h**1.3 for h in range(1,7))*np.clip(t/.006,0,1)*1.1
        e=min(N,s0+len(t))
        if s0<N: L[s0:e]+=(x*(1-p))[:e-s0]; R[s0:e]+=(x*p)[:e-s0]
q=np.arange(int(2.8*SR))/SR
def room(x,hz=1900):
    ir=filt(r.standard_normal(len(q)).astype(np.float32)*np.exp(-q*2.2),'low',hz); ir/=np.sqrt((ir**2).sum()); return fftconvolve(x,ir)[:len(x)]
M=np.stack([filt(filt(x*.7+room(x)*.5,'low',1900),'high',34) for x in (L,R)]); M/=np.sqrt((M**2).mean())
pts=[(0,-40),(1,-33),(4,-36)]
for s in C['chapters']: pts+=[(s-.8,-36),(s+.3,-29),(s+3,-31),(s+4.5,-36)]
quiet=lambda a,b:[(a-1.5,-36),(a,-62),(b,-62),(b+3,-36)]
pts+=quiet(265.5,275.5)+quiet(416,424)+quiet(505,513)                     # silence while victims are named or counted
pts+=[(308,-36),(309.9,-60),(310.2,-28),(316,-31)]+[(400,-36),(402.5,-60),(402.9,-28),(408.4,-31)]   # the two reveals
pts+=[(636.8,-35),(640,-27),(645,-28),(T-.3,-70),(T,-80)]; pts.sort()
gt=np.arange(0,N,480); g=np.interp(np.arange(N),gt,np.interp(gt/SR,[p[0] for p in pts],[p[1] for p in pts]))
e=gaussian_filter1d(np.abs(vo[::480]),18); g+=np.interp(np.arange(N),gt,-2.5*np.clip(e[:len(gt)]/.05,0,1)+1.5); M*=db(g)[None].astype(np.float32)
# ---- effects, all synthesised here
def tt(d): return np.arange(int(d*SR))/SR
def nz(d): return r.standard_normal(int(d*SR)).astype(np.float32)
def pan(x,p=.5): return np.stack([x*np.sqrt(1-p),x*np.sqrt(p)])*1.41
def norm(x,peak=1.): return x/np.abs(x).max()*peak
def boom(): t=tt(4); x=np.sin(2*np.pi*(38*t+9*(1-np.exp(-t*9))))*np.exp(-t*1.5)+.25*filt(nz(4),'low',220)*np.exp(-t*4); return pan(norm(x+.35*room(x)))
def stamp(): t=tt(.7); x=np.sin(2*np.pi*(80*t+5*(1-np.exp(-t*40))))*np.exp(-t*16)+.5*filt(nz(.7),'low',1400)*np.exp(-t*45); return pan(norm(x+.2*room(x)))
def click(): t=tt(.25); x=filt(nz(.25),'band',(1500,5200))*(np.exp(-t*420)+.7*np.where(t>.055,np.exp(-(t-.055)*380),0)); return pan(norm(x),.6)
def bell():
    t=tt(2.6); x=0
    for s,a in ((0,1),(.23,.7),(.41,.4)): u=np.clip(t-s,0,None); x=x+a*(t>s)*sum(np.sin(2*np.pi*h*u)*np.exp(-u*k) for h,k in ((2350,3),(3530,4.5),(5120,7)))
    return pan(norm(x+.3*room(x,6000)),.68)
def car():
    d=5.5;t=tt(d); p=np.exp(-((t-1.8)/.9)**2)+.25*np.exp(-((t-2.8)/1.6)**2); x=filt(nz(d),'band',(120,900))*p+.35*filt(nz(d),'low',130)*p; P=np.clip((t-.6)/3,0,1); return norm(np.stack([x*np.sqrt(1-P),x*np.sqrt(P)]))
def slow(d,lo,hi,per,seed): # wind or waves: filtered noise that swells
    t=tt(d); w=.45+.55*np.sin(np.pi*t/per+seed)**2; w*=np.clip(t/1.5,0,1)*np.clip((d-t)/2,0,1); return norm(np.stack([filt(nz(d),'band',(lo,hi))*w,filt(nz(d),'band',(lo,hi))*w]))
def train():
    d=6;t=tt(d); x=.7*filt(nz(d),'low',260)
    for k in np.arange(.5,5.3,.62):
        for o in (0,.13): u=np.clip(t-k-o,0,None); x+=(t>k+o)*np.sin(2*np.pi*95*u)*np.exp(-u*24)*1.2
    return pan(norm(filt(x,'low',900)*np.sin(np.pi*t/d)**1.2),.65)
def rise(): d=1.6;t=tt(d); return pan(norm((filt(nz(d),'band',(500,3500))+.5*np.sin(2*np.pi*(90*t+45*t*t)))*(t/d)**3*np.clip((d-t)/.03,0,1)))
def hit(): t=tt(4.5); x=np.sin(2*np.pi*(44*t+12*(1-np.exp(-t*12))))*np.exp(-t*1.2)+.5*sum(np.sin(2*np.pi*f(m)*t) for m in (48,55,63))*np.exp(-t*1.4)*.4+.4*filt(nz(4.5),'low',900)*np.exp(-t*9); return pan(norm(x+.4*room(x)))
F=dict(boom=(boom,-15),stamp=(stamp,-14),click=(click,-17),bell=(bell,-27),car=(car,-23),wind=(lambda:slow(8,180,700,4,.4),-31),waves=(lambda:slow(9,150,1500,3.6,.2),-29),train=(train,-24),rise=(rise,-21),hit=(hit,-11))
X=np.zeros((2,N),np.float32); cache={}
for n,t,d in C['sfx']:
    if n not in cache: cache[n]=F[n][0]().astype(np.float32)
    x=cache[n]; a=int(t*SR); e=min(N,a+x.shape[1]); X[:,a:e]+=x[:,:e-a]*db(F[n][1]+d)
mix=np.stack([vo,vo])*db(-.3)+M*db(-.3)+X
def save(x,p):
    w=wave.open(p,'wb'); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR); w.writeframes((np.clip(x,-1.4,1.4)/1.4*32767).astype('<i2').T.tobytes()); w.close()
save(mix,TMP+'x.wav'); G=float(sys.argv[2]) if len(sys.argv)>2 else 0
subprocess.run([FF,'-loglevel','error','-y','-i',TMP+'x.wav','-af',f'volume={1.4*db(G):.4f},alimiter=limit=0.84:level=false:attack=4:release=80','-c:a','aac','-b:a','256k',B+'/../edit/assets/audio/mix.m4a'],check=True)
save(X*3,TMP+'fx.wav'); save(M*10,TMP+'music.wav')
sp=lambda x,a,b:20*np.log10(np.sqrt((x[...,int(a*SR):int(b*SR)]**2).mean())+1e-9)
print('voice',sp(vo,20,40),'music',sp(M,20,40),'chapter music',sp(M,143,145),'fx stamp',sp(X,6,6.4))
