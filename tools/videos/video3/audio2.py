import numpy as np, soundfile as sf
sr=48000; D=14.0; t=np.arange(int(sr*D))/sr; out=np.zeros_like(t)
def env(t0,a,r):
    e=np.zeros_like(t); m=t>=t0; x=t[m]-t0; e[m]=np.minimum(x/a,1)*np.exp(-x/r); return e
mfade=np.clip(t/0.8,0,1)*np.clip((6.6-t)/0.5,0,1)
drone=0.18*np.sin(2*np.pi*55*t)+0.10*np.sin(2*np.pi*82.4*t+0.3*np.sin(2*np.pi*0.3*t))
pulse=np.zeros_like(t)
for k,t0 in enumerate(np.arange(0.4,6.6,0.5)):
    f=[110,110,130.8,98][k%4]; pulse+=0.22*env(t0,0.005,0.18)*np.sin(2*np.pi*f*t)
mel=np.zeros_like(t)
for t0,f in [(0.9,659.3),(1.9,622.3),(2.9,587.3),(3.9,523.3),(4.9,493.9)]:
    mel+=0.07*env(t0,0.01,0.9)*(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t))
out+=mfade*(drone+pulse+mel)
ts=6.7; rng=np.random.default_rng(1)
out+=0.9*env(ts,0.001,0.09)*np.sin(2*np.pi*(70+60*np.exp(-np.clip(t-ts,0,None)*30))*(t-ts))
out+=0.35*env(ts,0.0005,0.025)*rng.standard_normal(len(t))
# volta discreta na sala: tom grave que sobe até a abertura do cinema
f2=np.clip((t-8.2)/2.5,0,1)*np.clip((13.9-t)/0.8,0,1)
out+=f2*(0.10*np.sin(2*np.pi*73.4*t)+0.06*np.sin(2*np.pi*110*t)+0.04*np.sin(2*np.pi*146.8*t))
out=out/np.max(np.abs(out))*0.8
sf.write('gancho_audio2.wav',np.stack([out,out],1),sr)
