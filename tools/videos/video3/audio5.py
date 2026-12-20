import numpy as np, soundfile as sf
sr=48000; P=1.2; import os; SOM=os.environ.get('SOM','D_relincho_natural'); TQB=6.55; C=0.76; D=18.6+P-C; t=np.arange(int(sr*D))/sr; out=np.zeros_like(t)
def env(t0,a,r):
    e=np.zeros_like(t); m=t>=t0; x=t[m]-t0; e[m]=np.minimum(x/a,1)*np.exp(-x/r); return e
mfade=np.clip(t/0.8,0,1)*np.clip((TQB-t)/0.04,0,1)
drone=0.18*np.sin(2*np.pi*55*t)+0.10*np.sin(2*np.pi*82.4*t+0.3*np.sin(2*np.pi*0.3*t))
pulse=np.zeros_like(t)
for k,t0 in enumerate(np.arange(0.4,TQB-0.1,0.5)):
    f=[110,110,130.8,98][k%4]; pulse+=0.22*env(t0,0.005,0.18)*np.sin(2*np.pi*f*t)
mel=np.zeros_like(t)
for t0,f in [(0.9,659.3),(1.9,622.3),(2.9,587.3),(3.9,523.3),(4.9,493.9),(5.9,466.2)]:
    mel+=0.07*env(t0,0.01,0.9)*(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t))
out+=mfade*(drone+pulse+mel)
ts=6.8+P; rng=np.random.default_rng(1)
out+=0.9*env(ts,0.001,0.09)*np.sin(2*np.pi*(70+60*np.exp(-np.clip(t-ts,0,None)*30))*(t-ts))
out+=0.35*env(ts,0.0005,0.025)*rng.standard_normal(len(t))
# volta discreta na sala: tom grave que sobe até a abertura do cinema
f2=np.clip((t-8.2-P)/2.5,0,1)*np.clip((18.5+P-C-t)/1.2,0,1)
out+=f2*(0.10*np.sin(2*np.pi*73.4*t)+0.06*np.sin(2*np.pi*110*t)+0.04*np.sin(2*np.pi*146.8*t))
# chiado da TV (só na troca de canal)
for t0,dd in [(12.9+P,0.55)]:
    m=(t>=t0)&(t<t0+dd); out[m]+=0.05*rng.standard_normal(m.sum())*np.minimum((t[m]-t0)/0.03,1)*np.minimum((t0+dd-t[m])/0.1,1)
out=out/np.max(np.abs(out))*0.8
import soundfile as sf2
v,_=sf2.read('/home/claude/v3/voz/b48.wav'); v=v[:int(17.8*sr)]; v=v*np.clip((17.8-np.arange(len(v))/sr)/0.05,0,1); c=int(6.6*sr); x0,x1=int(15.70*sr),int(16.46*sr); f=int(0.01*sr); seg=v[x1:].copy(); seg[:f]*=np.linspace(0,1,f); pre=v[c:x0].copy(); pre[-f:]*=np.linspace(1,0,f)
v=np.concatenate([v[:c],np.zeros(int(P*sr)),pre,seg])
voz=np.zeros_like(t); voz[:len(v)]=v
# música um pouco abaixo da voz (faixa média), voz no nível de sempre
out=0.42*out+0.95*voz/np.max(np.abs(voz))*0.9
if SOM:
    q,_=sf2.read(f'/home/claude/v3/som_{SOM}.wav'); i=int(TQB*sr); out[i:i+len(q)]+=0.55*q[:len(out)-i]
sf.write(f'/home/claude/v3/gancho5_audio{SOM}.wav',np.stack([out,out],1),sr)
sf.write('/home/claude/v3/gancho5_audio.wav',np.stack([out,out],1),sr)
