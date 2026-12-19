"""Trilha do gancho do vídeo 3: urgência de "plantão" (absurdo, insano), original.
Ostinato rápido em semicolcheias, batidas graves, chimbal de relógio, metais sintéticos em estocada
e um riser que sobe até o risco vermelho (6,7 s) — corte seco + carimbo; volta só um tom grave na sala."""
import numpy as np, soundfile as sf
from scipy.signal import butter, lfilter
sr=48000; D=14.0; N=int(sr*D); t=np.arange(N)/sr; out=np.zeros(N)
rng=np.random.default_rng(3)
BPM=150; beat=60/BPM; s16=beat/4
def env(n,a,r):
    x=np.arange(n)/sr; return np.minimum(x/a,1)*np.exp(-x/r)
def put(sig,t0,g=1.0):
    i=int(t0*sr); j=min(N,i+len(sig))
    if i<N: out[i:j]+=g*sig[:j-i]
def saw(f,n):
    x=np.arange(n)/sr; return 2*((x*f)%1)-1
def lp(x,fc,o=2):
    b,a=butter(o,fc/(sr/2)); return lfilter(b,a,x)
END=6.7
# 1) estocada inicial (metal grave + timbale)
def stab(f,dur=0.5):
    n=int(dur*sr); s=sum(saw(f*m,n)*w for m,w in [(1,1),(1.006,.7),(2,.4),(1.5,.3)])
    return lp(s,2200)*env(n,0.004,0.18)
for f in (73.4,110,146.8): put(stab(f),0.0,0.25)
def boom(dur=0.9):
    n=int(dur*sr); x=np.arange(n)/sr; return np.sin(2*np.pi*(48+70*np.exp(-x*18))*x)*env(n,0.002,0.35)
put(boom(),0.0,0.9)
# 2) ostinato em semicolcheias (ré menor, nervoso), de 0,4 s até o corte
notes=[293.7,349.2,440,349.2, 293.7,415.3,440,415.3]
k=0; tt=0.4
while tt<END-0.02:
    f=notes[k%8]*(1 if (k//16)%2==0 else 1.122)   # sobe um tom a cada 2 compassos
    n=int(s16*0.9*sr); put(lp(saw(f,n)+0.5*saw(f*2,n),3000)*env(n,0.002,0.07),tt,0.10+0.06*min(1,tt/END))
    k+=1; tt+=s16
# 3) baixo pulsando e batidas no 1 e no 3
tt=0.4; i=0
while tt<END-0.05:
    n=int(beat*0.8*sr); put(lp(saw(73.4 if (i//8)%2==0 else 82.4,n),400)*env(n,0.003,0.15),tt,0.35)
    if i%2==0: put(boom(0.5),tt,0.45)
    i+=1; tt+=beat
# 4) chimbal de relógio (tic-tac)
tt=0.4
while tt<END-0.05:
    n=int(0.03*sr); h=np.diff(rng.standard_normal(n+1))*env(n,0.0005,0.008); put(h,tt,0.18); tt+=beat/2
# 5) estocadas de metal nas palavras fortes (violência, Cidade Alerta, Martin Scorsese)
for t0,f in [(1.25,146.8),(3.9,164.8),(4.5,174.6),(5.3,110)]: put(stab(f,0.4),t0,0.22)
# 6) riser até o risco
n=int((END-4.6)*sr); x=np.arange(n)/sr
nz=rng.standard_normal(n); ris=np.zeros(n); seg=n//8
for q in range(8):
    a_,b_=q*seg,(q+1)*seg if q<7 else n
    ris[a_:b_]=lp(nz[a_:b_],900+5000*((q+1)/8)**2)
ris*=(x/x[-1])**2
ris+=0.3*np.sin(2*np.pi*(200+900*(x/x[-1])**2)*x)*(x/x[-1])**2
put(ris,4.6,0.25)
# corte seco no risco
out[int(END*sr):]=0
# carimbo (mesmo de sempre)
put(np.sin(2*np.pi*(70+60*np.exp(-np.arange(int(.4*sr))/sr*30))*np.arange(int(.4*sr))/sr)*env(int(.4*sr),0.001,0.09),END,0.9)
put(rng.standard_normal(int(.1*sr))*env(int(.1*sr),0.0005,0.025),END,0.35)
# sala: tom grave discreto subindo até o cinema
f2=np.clip((t-8.4)/2.5,0,1)*np.clip((13.9-t)/0.8,0,1)
out+=f2*(0.10*np.sin(2*np.pi*73.4*t)+0.06*np.sin(2*np.pi*110*t)+0.04*np.sin(2*np.pi*146.8*t))
out=np.tanh(out*1.3); out=out/np.max(np.abs(out))*0.85
sf.write('gancho_audio3.wav',np.stack([out,out],1),sr)
