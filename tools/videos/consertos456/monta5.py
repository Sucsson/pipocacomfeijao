from som5 import *
db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1)
t=rd(M+'sintese/tango-sombrio.mp3');t/=np.abs(t).max();m=t.mean(1);e=np.convolve(np.abs(m),np.ones(480)/480,'same')[::240];e-=e.mean();ref=e[:400]
c=[(round(k/200,3),round(float((e[k:k+400]*ref).sum()/np.sqrt((e[k:k+400]**2).sum()*(ref**2).sum())),3)) for k in range(200,len(e)-400)]
L=max(c,key=lambda q:q[1]);print('compasso',L,sorted(c,key=lambda q:-q[1])[:4]);L=2.18      # um compasso: mesma batida, trecho mais cheio
b=a.copy();rp=lambda n:.5-.5*np.cos(np.pi*np.arange(n)/n)
n=int(.9019*SR);i0=int(round((L-.9019)*SR));s=t[i0:i0+n+960]*.3317*1.0;w=np.ones(len(s));w[:2400]=rp(2400);w[-960:]=1-rp(960);s=s*w[:,None];b[:len(s)]+=s
q=rd(M+'eleven/misterio-caixa-de-musica-B.mp3');q/=np.abs(q).max()
A,B=138.22,138.86;i=int(A*SR);s=q[int(round((A-133.302)*SR)):][:int((B-A)*SR)].copy();print('trecho',[db(s[int(k*SR):int((k+.1)*SR)]) for k in np.arange(0,.6,.1)])
g=1.15;w=np.interp(np.arange(len(s))/SR,[0,.09,.33,.46,.64],[0,1,1,.32,0]);b[i:i+len(s)]+=s*(w*g)[:,None]
print('pico antes/depois',np.abs(a).max(),np.abs(b).max(),np.abs(b[:48000]).max())
print([(round(x,2),db(a[int(x*SR):int((x+.05)*SR)]),db(b[int(x*SR):int((x+.05)*SR)])) for x in list(np.arange(0,1.2,.1))+list(np.arange(138.1,139.1,.05))])
b.astype(np.float32).tofile('b5.raw')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i b5.raw -c:a aac -b:a 192k b5.m4a',shell=True,check=True)
