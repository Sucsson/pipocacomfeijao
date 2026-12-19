"""Vídeo 1: troca só a música da abertura (0–6,1 s) por uma trilha de choque/insanidade.
Voz separada da mistura original (UVR-MDX-NET-Voc_FT), picote original mantido, fusão com a mistura original em 6,0–6,12 s."""
import numpy as np, soundfile as sf
from scipy.signal import butter, lfilter
sr=44100
full,_=sf.read('full.wav'); voc,_=sf.read('sep/head_(Vocals)_UVR-MDX-NET-Voc_FT.wav'); ins,_=sf.read('sep/head_(Instrumental)_UVR-MDX-NET-Voc_FT.wav')
T_CUT,XF=6.0,0.12
n=int((T_CUT+XF)*sr); t=np.arange(n)/sr
rng=np.random.default_rng(5)
def lp(x,f,o=2): b,a=butter(o,f/(sr/2)); return lfilter(b,a,x)
def hp(x,f,o=2): b,a=butter(o,f/(sr/2),'high'); return lfilter(b,a,x)
def env(m,a,r): x=np.arange(m)/sr; return np.minimum(x/a,1)*np.exp(-x/r)
mus=np.zeros(n)
def put(s,t0,g):
    i=int(t0*sr); j=min(n,i+len(s))
    if i<n: mus[i:j]+=g*s[:j-i]
# 1) drone grave instável + cluster de cordas dissonante crescendo (choque)
k=np.clip((t-0.85)/4.5,0,1)
dr=sum(np.sin(2*np.pi*f*t+0.4*np.sin(2*np.pi*0.23*t*i))+0.5*np.sin(2*np.pi*2*f*t) for i,f in enumerate([110,111.3,164.8]))
cl=sum(np.sin(2*np.pi*f*(1+0.004*np.sin(2*np.pi*6*t+i))*t) for i,f in enumerate([220,233.1,246.9,329.6,349.2]))
trem=(0.55+0.45*np.sin(2*np.pi*(7+5*k)*t))          # cordas em trêmulo acelerando
mus+=(0.15*dr+0.55*cl*(0.35+0.65*k**1.2)*trem)*np.clip((t-0.8)/0.4,0,1)
# 2) batimento cardíaco acelerando
tt=0.9; per=0.62
while tt<5.55:
    for d,g in ((0,1),(0.16,0.7)):
        m=int(0.25*sr); x=np.arange(m)/sr; put((np.sin(2*np.pi*(90+60*np.exp(-x*25))*x)+0.4*lp(rng.standard_normal(m),1200)*np.exp(-x*60))*env(m,0.002,0.07),tt+d,0.8*g)
    tt+=per; per=max(0.40,per*0.94)
# 3) estática de TV + impacto em "de verdade" (~2,0 s) e "Hollywood" (~4,9 s)
def hit():
    m=int(1.2*sr); x=np.arange(m)/sr
    return np.sin(2*np.pi*(40+80*np.exp(-x*20))*x)*env(m,0.002,0.45)+lp(rng.standard_normal(m),2500)*env(m,0.001,0.06)*0.6
def static(d):
    m=int(d*sr); return hp(rng.standard_normal(m),2500)*np.sin(np.pi*np.arange(m)/m)**2
put(hit(),2.0,0.9); put(static(0.35),1.85,0.18)
put(hit(),4.4,0.7)
# 4) agudo tenso (violino em harmônico) subindo até o fim da frase
m=int(4.0*sr); x=np.arange(m)/sr
put(np.sin(2*np.pi*(1318+220*(x/x[-1]))*x)*(x/x[-1])**2*np.clip((4.0-x)/0.3,0,1),1.6,0.08)
# a trilha some antes de "Todo mundo conhece" (respiro curto)
mus*=np.clip((5.75-t)/0.5,0,1)
# nível e ducking sob a voz
v=voc[:n].mean(1) if voc.ndim>1 else voc[:n]
vr=np.sqrt(np.mean(v[np.abs(v)>1e-3]**2)); mr=np.sqrt(np.mean(mus[np.abs(mus)>1e-4]**2))
mus=mus/mr*vr*10**(-2/20)
e=lp(np.abs(v),6); e=np.clip(e/(e.max()+1e-9)*5,0,1); e=lp(e,2); mus*=1-0.3*np.clip(e*2.5,0,1)
new=np.stack([mus,mus],1)+voc[:n]
# picote original (antes da voz) mantido
pk=int(0.85*sr); new[:pk]=full[:pk]
w=np.clip((np.arange(n)/sr-T_CUT)/XF,0,1)[:,None]
out=full.copy(); out[:n]=new*(1-w)+full[:n]*w
sf.write('full_novo.wav',np.clip(out,-1,1),sr)
