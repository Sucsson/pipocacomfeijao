import numpy as np,subprocess
sr=48000
def L(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar',str(sr),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def rms(x):
    w=x[:len(x)//2400*2400].reshape(-1,2400); r=np.sqrt((w**2).mean(1)); r=r[r>10**(-35/20)]; return np.sqrt((r**2).mean())
g,r,a,b,c=[L(f+'.mp3') for f in('gancho','resto','a','b','c')]
ref=rms(r); print({n:round(20*np.log10(ref/rms(x)),2) for n,x in dict(g=g,a=a,b=b,c=c).items()})
g,a,b=[x*ref/rms(x) for x in(g,a,b)]
# tira "100 Years," e deixa "100 anos": corte entre o fim de "chamado" (84.075) e o s de "cem anos" (84.945)
def X(p,q,d):
    n=int(d*sr); k=np.linspace(0,1,n,dtype=np.float32); return np.concatenate([p[:-n],p[-n:]*(1-k)+q[:n]*k,q[n:]])
sg=lambda p,q:r[int(p*sr):int(q*sr)].copy()
# "WhatsApp" -> "Zap": "de" + z de "fizeram" + "ap" final
n0=len(r); zz=X(X(sg(0,35.075),sg(83.225,83.305),.006),sg(35.375,200),.008); 
n=int(.010*sr); DZ=(n0-len(zz))/sr; r=zz; i,j=int((84.075-DZ)*sr),int((84.945-DZ)*sr); k=np.linspace(0,1,n,dtype=np.float32)
r=np.concatenate([r[:i],r[i:i+n]*(1-k)+r[j:j+n]*k,r[j+n:]]); CORTE=(j-i)/sr
def fd(x,i=.012,o=.012):
    x=x.copy(); n=int(i*sr); m=int(o*sr); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def sil(s): return np.zeros(int(s*sr),np.float32)
P=[fd(g[:int(15.25*sr)]),sil(.45),fd(r[:int((88.70-DZ-CORTE)*sr)]),sil(.12),fd(a[:int(8.05*sr)],o=.05),sil(.5),fd(b)]
v=np.concatenate(P); pk=abs(v).max(); print('pico',pk,'dur',len(v)/sr)
t=0
for n,p in zip('g - resto - pedreiro - fecho'.split(),P): print(n,round(t,2)); t+=len(p)/sr
v=v*0.84/pk
v.astype(np.float32).tofile('v.raw')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i v.raw -af alimiter=limit=0.84:level=false -c:a libmp3lame -b:a 192k narracao-video7-v4.mp3'.split())
