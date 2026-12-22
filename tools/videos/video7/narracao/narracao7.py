# Narração do vídeo 7: emenda gancho + resto, com zap, "fizeram um filme chamado 100 anos", pedreiro e fecho regravados.
import numpy as np,subprocess,json,os
os.chdir(os.path.dirname(os.path.abspath(__file__))); sr=48000
def L(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f+'.mp3','-ar',str(sr),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def rms(x):
    w=x[:len(x)//2400*2400].reshape(-1,2400); r=np.sqrt((w**2).mean(1)); r=r[r>10**(-35/20)]; return np.sqrt((r**2).mean())
r=L('resto'); ref=rms(r); G,Z,C,P,F=[(lambda x:x*ref/rms(x))(L(n)) for n in('gancho','zap','cem_anos','pedreiro','fecho1')]
def fd(x,i=.012,o=.012):
    x=x.copy(); n=int(i*sr); m=int(o*sr); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
s=lambda a,b:r[int(a*sr):int(b*sr)]
def X(p,q,d=.010):
    n=int(d*sr); k=np.linspace(0,1,n,dtype=np.float32); return np.concatenate([p[:-n],p[-n:]*(1-k)+q[:n]*k,q[n:]])
sil=lambda t:np.zeros(int(t*sr),np.float32)
B=[('gancho',fd(G[:int(15.25*sr)])),('',sil(.45)),('resto1',fd(s(0,28.75))),('',sil(.10)),('zap',fd(Z)),('',sil(.45)),
   ('resto2',fd(s(36.02,82.99))),('cem_anos',fd(C[int(.05*sr):int(2.17*sr)])),('',sil(.14)),('resto3',fd(s(85.72,88.70))),('',sil(.12)),('pedreiro',fd(P[:int(8.05*sr)],o=.05)),('',sil(.5)),('fecho',fd(F))]
t=0; M={}
for n,x in B:
    if n: M[n]=round(t,3); print(n,round(t,2))
    t+=len(x)/sr
v=np.concatenate([x for _,x in B]); v=v*.84/abs(v).max(); json.dump(M,open('blocos.json','w')); print('dur',len(v)/sr)
v.astype(np.float32).tofile('/tmp/v.raw')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i /tmp/v.raw -c:a pcm_s16le narracao7.wav'.split()); subprocess.run('ffmpeg -v error -y -i narracao7.wav -c:a libmp3lame -b:a 192k narracao-video7-final.mp3'.split())
