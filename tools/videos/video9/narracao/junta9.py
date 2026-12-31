# Narração do vídeo 9: gancho (0.4) + resto (0.6), mesmo volume, 0,6 s entre os dois.
import numpy as np,subprocess,json
sr=48000
def L(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f+'.mp3','-ar',str(sr),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def rms(x):
    w=x[:len(x)//2400*2400].reshape(-1,2400); r=np.sqrt((w**2).mean(1)); r=r[r>10**(-35/20)]; return np.sqrt((r**2).mean())
def ap(x,d=.05,lim=10**(-42/20)):
    i=np.where(abs(x)>lim)[0]; a=max(0,i[0]-int(d*sr)); return a,x[a:i[-1]+int(.15*sr)]
def fd(x):
    x=x.copy(); n=int(.01*sr); m=int(.03*sr); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
g,r=L('gancho'),L('resto'); g=g*rms(r)/rms(g)
ag,g=ap(g); ar,r=ap(r); g,r=fd(g),fd(r); gap=int(.6*sr)
v=np.concatenate([g,np.zeros(gap,np.float32),r]).astype(np.float32); v*=.84/abs(v).max()
off={'gancho':-ag/sr,'resto':(len(g)+gap-ar)/sr}
W=json.load(open('whisper.json')); P=[[w,round(a+off[k],2),round(b+off[k],2)] for k in W for w,a,b in W[k]]
json.dump(P,open('palavras.json','w'),ensure_ascii=False)
json.dump({'gancho':0,'resto':round((len(g)+gap)/sr,3),'fim':round(len(v)/sr,3)},open('blocos.json','w'))
v.tofile('v.raw')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i v.raw -c:a libmp3lame -b:a 192k narracao-video9.mp3'.split())
print(open('blocos.json').read())
f=lambda t:'%d:%04.1f'%(t//60,t%60)
for i,(w,a,b) in enumerate(P):
    if w.lower() in('homem','comenta','berro.','entra','então','berro','califórnia,','segunda,'): print(f(a),' '.join(x[0] for x in P[i:i+6]))
