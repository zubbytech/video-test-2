"""An original, licence-free tension bed: low strings and a slow pulse, quiet under the voice. Writes the final mix."""
import numpy as np, wave, json, os, subprocess, sys
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.ndimage import gaussian_filter1d
B=os.path.dirname(os.path.abspath(__file__)); FF=sys.argv[1]; SR=48000
w=wave.open(B+'/../audio/voiceover-edit.wav'); vo=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; N=len(vo); T=N/SR
r=np.random.default_rng(7); f=lambda m:440*2**((m-69)/12)
CH=[(38,50,57,62,65),(34,50,58,62,65),(31,50,55,58,62),(33,49,57,61,64),(38,50,57,60,65),(36,48,55,60,63),(34,50,53,58,62),(33,52,57,61,64)]  # D minor
L=np.zeros(N,np.float32);R=np.zeros(N,np.float32); bar=14.; xf=4.
def note(m,d,ph):
    t=np.arange(int(d*SR))/SR; o=np.zeros((2,len(t)),np.float32); vib=1+.0016*np.sin(2*np.pi*(4.6+ph)*t+ph*9)
    for c,det in ((0,-.0022),(1,.0022),(0,.0009),(1,-.0011)):
        base=2*np.pi*np.cumsum(f(m)*(1+det)*vib)/SR
        for h in range(1,9):
            if f(m)*h>2600: break
            o[c]+=(np.sin(base*h+r.random()*6.28)/h**1.75).astype(np.float32)
    return o
for k in range(int(T/bar)+1):
    s0=k*bar; d=bar+xf; ch=CH[k%len(CH)]
    env=None
    for j,m in enumerate(ch):
        x=note(m,d,r.random()); n=x.shape[1]; t=np.arange(n)/SR; env=np.clip(t/xf,0,1)*np.clip((d-t)/xf,0,1); env=np.sin(env*np.pi/2)
        sw=1 if j<2 else .45+.55*np.sin(np.pi*np.clip(t/d,0,1))**2
        a=int(s0*SR); e=min(N,a+n); g=(.9,.55,.42,.34,.3)[j]
        if a<N: L[a:e]+=(x[0]*env*sw*g)[:e-a]; R[a:e]+=(x[1]*env*sw*g)[:e-a]
t=np.arange(int(1.6*SR))/SR; th=(np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*16))))*np.exp(-t*3.4)*np.clip(t/.03,0,1)).astype(np.float32)
for p in np.arange(1.,T-10,bar/4):
    a=int(p*SR); e=min(N,a+len(th)); L[a:e]+=th[:e-a]*1.5; R[a:e]+=th[:e-a]*1.5
q=np.arange(int(2.8*SR))/SR; out=[]
for x in (L,R):
    ir=r.standard_normal(len(q)).astype(np.float32)*np.exp(-q*2.3); ir=sosfilt(butter(2,1800,'low',fs=SR,output='sos'),ir); ir/=np.sqrt((ir**2).sum())
    y=x*.7+fftconvolve(x,ir)[:N]*.5; y=sosfilt(butter(2,1500,'low',fs=SR,output='sos'),y); out.append(sosfilt(butter(2,34,'high',fs=SR,output='sos'),y))
M=np.stack(out).astype(np.float32); M/=np.sqrt((M**2).mean())
db=lambda x:10**(x/20)
# level over time, in dB: low under the voice, a little higher in the chapter pauses, silent for the names
pts=[(0,-60),(1.5,-37),(3.6,-36),(4.4,-31),(6.2,-37)]
for s in (79,159.3,234.3,315.2,387.7): pts+=[(s-.3,-37),(s+.7,-29),(s+2.4,-31),(s+3.6,-37)]
pts+=[(330.3,-37),(331.8,-64),(338.6,-64),(342,-37),(401.8,-37),(403.2,-64),(413.4,-64),(417,-37),(538.8,-37),(539.8,-60),(543.4,-60),(546.5,-37),(588.6,-36),(591.5,-30),(598,-31),(602.1,-70),(T,-80)]
pts.sort(); g=np.interp(np.arange(0,N,480)/SR,[p[0] for p in pts],[p[1] for p in pts]); g=np.interp(np.arange(N),np.arange(0,N,480),g)
# step back further while the voice is speaking
e=gaussian_filter1d(np.abs(vo[::480]),18); duck=np.interp(np.arange(N),np.arange(0,N,480),-2.5*np.clip(e/.05,0,1)+1.5)
M*=db(g+duck)[None].astype(np.float32); mix=np.stack([vo,vo])*db(-0.3)+M*db(-0.3)
def save(x,p):
    w=wave.open(p,'wb'); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR); w.writeframes((np.clip(x,-1.4,1.4)/1.4*32767).astype('<i2').T.tobytes()); w.close()
for x,n in ((mix,'mix'),(np.stack([vo,vo])*db(-0.3),'mix-voice-only')):
    save(x,'/tmp/b/x.wav'); subprocess.run([FF,'-loglevel','error','-y','-i','/tmp/b/x.wav','-af',f'volume=1.4,alimiter=limit=0.82:level=false:attack=4:release=80','-c:a','aac','-b:a','256k',B+f'/../audio/{n}.m4a'],check=True)
save(M*12,'/tmp/b/music-only.wav')
