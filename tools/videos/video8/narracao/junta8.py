# Narração do vídeo 8: gancho (0.4) + resto (0.6) + trecho "essa cor que anda sumida" regravado, com 3 s abertos para o duelo; "Quer saber... o seu dia?" regravado (pedido).
import numpy as np,subprocess,json
sr=48000
def L(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f+'.mp3','-ar',str(sr),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def rms(x):
    w=x[:len(x)//2400*2400].reshape(-1,2400); r=np.sqrt((w**2).mean(1)); r=r[r>10**(-35/20)]; return np.sqrt((r**2).mean())
def ap(x,d=.05,lim=10**(-42/20)):
    i=np.where(abs(x)>lim)[0]; n=int(d*sr); return x[max(0,i[0]-n):i[-1]+int(.12*sr)]
def fd(x,i=.01,o=.03):
    x=x.copy(); n=int(i*sr); m=int(o*sr); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
r=L('resto'); ref=rms(r); G,C,P=[x*ref/rms(x) for x in (L('gancho'),L('cor'),L('pedido'))]
s=lambda a,b:r[int(a*sr):int(b*sr)]
sil=lambda t:np.zeros(int(t*sr),np.float32)
B=[('gancho',fd(ap(G))),('',sil(.45)),('resto1',fd(ap(s(0,68.3)))),('duelo',sil(3.0)),('cor',fd(ap(C))),('',sil(.5)),('resto2',fd(ap(s(77.35,101.3)))),('',sil(.45)),('pedido',fd(ap(P))),('',sil(.3)),('resto3',fd(ap(s(108.3,len(r)/sr))))]
t=0;M={}
for n,x in B:
    if n: M[n]=round(t,3)
    t+=len(x)/sr
M['fim']=round(t,3)
v=np.concatenate([x for _,x in B]).astype(np.float32); v*=.84/abs(v).max()
json.dump(M,open('blocos.json','w')); print(M)
v.tofile('v.raw')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i v.raw -c:a pcm_s16le narracao8.wav'.split())
subprocess.run('ffmpeg -v error -y -i narracao8.wav -c:a libmp3lame -b:a 192k narracao-video8.mp3'.split())
