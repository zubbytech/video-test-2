"""Voice, light "sneaking" music and effects for the cartoon style. All sounds are made here, so nothing needs a licence.
python3 sound.py <make folder> <voice.wav> <ffmpeg> <out.m4a>"""
import sys,json,subprocess,wave,os
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d
mk,vo,FF,out=sys.argv[1:5]; SR=48000; C=json.load(open(mk+'/sound-cues.json')); T=C['end']; N=int(T*SR); rng=np.random.default_rng(7); db=lambda x:10**(x/20); hz=lambda m:440*2**((m-69)/12)
filt=lambda x,k,f,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
subprocess.run([FF,'-loglevel','error','-y','-i',vo,'-af','aresample=48000,highpass=f=75,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=4200:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140:makeup=1.5,loudnorm=I=-15:TP=-1.5:LRA=8,aresample=48000','-ac','1','-c:a','pcm_s16le','/tmp/b/vc.wav'],check=True)
w=wave.open('/tmp/b/vc.wav'); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
V=np.zeros(N); a=int(C['a0']*SR); c=int(C['cut']*SR); g=int(C['gap']*SR); f=int(.02*SR); ramp=np.linspace(0,1,f)
p1=v[a:a+c].copy(); p1[-f:]*=ramp[::-1]; p1[:f]*=ramp; V[:c]=p1
e=int((C.get('voice_end') or T)*SR); p2=v[a+c:a+c+(e-c-g)].copy(); p2[:f]*=ramp; p2[-f:]*=ramp[::-1]; V[c+g:c+g+len(p2)]=p2
# ---- music: plucked bass, short off-beat chords, soft brushes, a small bell tune. 104 beats a minute, C minor
bt=60/104; tt=lambda d:np.arange(int(d*SR))/SR
def pluck(m,d=.5,br=3.,k=7):
    t=tt(d); x=sum(np.sin(2*np.pi*hz(m)*h*t)*np.exp(-t*(k+br*h))/h**1.1 for h in range(1,9)); return x*np.clip(t/.003,0,1)*np.clip((d-t)/.03,0,1)
def bell(m,d=1.6): t=tt(d); return (np.sin(2*np.pi*hz(m)*t+1.2*np.sin(2*np.pi*hz(m)*3.5*t)*np.exp(-t*9))*np.exp(-t*3.2))*np.clip(t/.002,0,1)*np.clip((d-t)/.05,0,1)
def brush(d=.12): t=tt(d); return filt(rng.standard_normal(len(t)),'high',5000)*np.exp(-t*38)
B=np.zeros((2,N)); P=np.zeros((2,N)); D=np.zeros((2,N))
def add(X,x,t,pan=.5,g=1):
    i=int(t*SR)
    if i<0 or i>=N: return
    j=min(N,i+x.shape[-1]); q=x if x.ndim==2 else np.stack([x*np.sqrt(1-pan),x*np.sqrt(pan)])*1.41; X[:,i:j]+=q[:,:j-i]*g
bass=[[36,43,39,43],[36,43,39,38],[32,39,36,39],[31,38,35,38]]; ch=[(60,63,67),(60,63,67),(60,63,68),(59,62,67)]
tune=[(0,75),(1.5,74),(2,72),None,(4,75),(5.5,79),(6,74),None,(8,72),(9.5,72),(10,68),None,(12,71),(13.5,74),(14,67)]
nb=int(T/bt)+1
for k in range(nb):
    bar=(k//4)%4; t=k*bt; add(P,pluck(bass[bar][k%4],.55,1.4,5),t,.5,.95); add(D,brush(),t+bt/2*1.06,.62,.5); 
    if k%2: add(D,brush(.2),t,.4,.55)
    if k%2: [add(P,pluck(m+0,.22,2,16),t+(bt/2 if k%4==3 else 0),.35+.15*i,.34) for i,m in enumerate(ch[bar])]
for b16 in range(int(T/(16*bt))+1):
    if b16%2==1:
        for n in tune:
            if n: add(P,bell(n[1]),(b16*16+n[0])*bt,.66,.24)
# long soft notes that stay when the rest goes quiet
for k in range(int(T/(4*bt))+1):
    t=tt(4*bt+1.2); env=np.clip(t/.9,0,1)*np.clip((t[-1]-t)/1.2,0,1); x=sum(np.sin(2*np.pi*hz(m-12)*t+i)+.3*np.sin(4*np.pi*hz(m-12)*t) for i,m in enumerate(ch[k%4])); add(B,x*env,k*4*bt,.5,.12)
ir=filt(rng.standard_normal(int(1.1*SR))*np.exp(-tt(1.1)*5),'low',4200); ir/=np.sqrt((ir**2).sum())
P=np.stack([x+.22*fftconvolve(x,ir)[:N] for x in P]); 
gate=np.ones(N)
for a_,b_ in C['quiet']: gate[int(max(0,a_-.15)*SR):int(b_*SR)]=0
rv=C['cut']; gate[int((rv-.6)*SR):int((rv+C['gap']+2.6)*SR)]=0
gate=gaussian_filter1d(gate[::480],14); gate=np.interp(np.arange(N),np.arange(len(gate))*480,gate)
M=(P+D*.5)*gate+B*(1.25-.45*gate)
still=np.ones(N); still[int((rv-.35)*SR):int((rv+1.1)*SR)]=0; still[int((T-1.6)*SR):]=1; still=gaussian_filter1d(still[::480],5); M*=np.interp(np.arange(N),np.arange(len(still))*480,still)
M=np.stack([filt(x,'high',45) for x in M]); act=np.sqrt((M[:,gate>.9]**2).mean()); M*=db(-32.5)/act
ev=gaussian_filter1d(np.abs(V[::480]),16); M*=np.interp(np.arange(N),np.arange(len(ev))*480,db(-3*np.clip(ev/.05,0,1)+2)); M*=np.clip((T-np.arange(N)/SR)/1.2,0,1)
# ---- effects
n_=lambda d:rng.standard_normal(int(d*SR)); nm=lambda x:x/np.abs(x).max()
def pop(): t=tt(.13); return nm(np.sin(2*np.pi*(320*t+1900*t*t))*np.exp(-t*34)*np.clip(t/.002,0,1))
def swish(): t=tt(.32); e_=np.exp(-((t-.13)/.07)**2); return nm(filt(n_(.32),'band',(700,4200))*e_)
def thud(): t=tt(.4); return nm(np.sin(2*np.pi*(70*t+3*(1-np.exp(-t*50))))*np.exp(-t*15)+.35*filt(n_(.4),'low',900)*np.exp(-t*40))
def stamp(): t=tt(.45); return nm(np.sin(2*np.pi*(95*t+5*(1-np.exp(-t*60))))*np.exp(-t*18)+.6*filt(n_(.45),'band',(300,2600))*np.exp(-t*55))
def tick(): t=tt(.08); return nm(filt(n_(.08),'band',(1800,6500))*np.exp(-t*120))
def step(): t=tt(.12); return nm(filt(n_(.12),'low',700)*np.exp(-t*50))
def rip(): t=tt(.42); return nm(filt(n_(.42),'band',(1200,7000))*(.4+.6*(np.sin(2*np.pi*38*t)>0))*np.exp(-((t-.16)/.13)**2))
def slam(): t=tt(.9); return nm(np.sin(2*np.pi*(52*t+7*(1-np.exp(-t*30))))*np.exp(-t*7)+.7*filt(n_(.9),'low',1800)*np.exp(-t*22))
def hit(): t=tt(3); return nm(np.sin(2*np.pi*(46*t+9*(1-np.exp(-t*14))))*np.exp(-t*1.7)+.35*sum(np.sin(2*np.pi*hz(m)*t) for m in (48,55,60,63))*np.exp(-t*2.2)*.5+.4*filt(n_(3),'low',1400)*np.exp(-t*12))
G=dict(pop=-23,swish=-26,thud=-19,stamp=-16,tick=-25,step=-24,rip=-22,slam=-13,hit=-10); K={k:globals()[k]() for k in G}; X=np.zeros((2,N)); last={}
for n,t,d in C['sfx']:
    if t-last.get(n,-9)<.07: continue
    last[n]=t; add(X,K[n],t,.5,db(G[n]+d))
q_=[(a_,b_) for a_,b_ in C['quiet']]
mix=np.stack([V,V])*db(-.3)+M+X
def save(x,p): w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x/1.4,-1,1)*32767).astype('<i2').T.tobytes()); w.close()
save(mix,'/tmp/b/cx.wav'); subprocess.run([FF,'-loglevel','error','-y','-i','/tmp/b/cx.wav','-af','volume=1.33,alimiter=limit=0.84:level=false:attack=4:release=80','-c:a','aac','-b:a','256k',out],check=True)
L=lambda x,a_,b_:round(20*np.log10(np.sqrt((x[...,int(a_*SR):int(b_*SR)]**2).mean())+1e-9),1)
print('voice',L(V,20,40),'music under it',L(M,55,65),'effects',L(X,20,80)); subprocess.run(f"{FF} -hide_banner -i {out} -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2",shell=True)
