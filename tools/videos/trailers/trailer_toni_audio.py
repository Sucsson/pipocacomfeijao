import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos/lib');import pcf_som as s
from v2 import S,DR,AL,TI,D,E0,b,q
SR=48000;M='/home/claude/pipocacomfeijao/tools/videos/assets/musicas/eleven/';N=int(D*SR);mus=np.zeros((N,2));fx=np.zeros((N,2));rng=np.random.default_rng(3)
def Lo(f,a,d):
    r=subprocess.run(['ffmpeg','-v','error','-i',M+f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(float)[int(a*SR):int((a+d)*SR)]
def nor(x,a):return x*10**(a/20)/np.sqrt((x**2).mean())
def put(o,x,t,g=1):
    if x.ndim==1:x=np.stack([x,x],1)
    i=int(t*SR);n=min(len(x),N-i)
    if n>0:o[i:i+n]+=x[:n]*g
def T(d):return np.arange(int(d*SR))/SR
def lp(x,f):return sosfilt(butter(3,f,'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f):return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x,axis=0)
def taiko(f=62,d=1.1):
    t=T(d);x=np.sin(2*np.pi*(f*t+f*.9*(1-np.exp(-t*28))/28))*np.exp(-t*5.5);n=lp(rng.normal(0,1,len(t)),1400)*np.exp(-t*38)*1.1;return np.tanh(1.5*(x+n))*np.minimum(1,t/.002)
def boom(f=38,d=3.4):
    t=T(d);x=np.sin(2*np.pi*(f*t+34*(1-np.exp(-t*12))/12))*np.exp(-t*1.5)+lp(rng.normal(0,1,len(t)),500)*np.exp(-t*9)*.9;return np.tanh(1.7*x)*np.minimum(1,t/.003)
def prato(d=2.6):
    t=T(d);return hp(rng.normal(0,1,(len(t),2)),3800)*np.exp(-t*2.1)[:,None]*.3
def metais(nota=36.7,d=2.2):   # acorde grave de metal
    t=T(d);x=sum(np.sin(2*np.pi*nota*k*m*t+k)/k**.75 for k in range(1,16) for m in(1,1.004,1.5));e=np.minimum(1,t/.05)*np.exp(-t*1.5);return np.tanh(.35*lp(x*e,1500))
# vinheta: projetor, picote, nota grave que abre
t=T(3.4);proj=sum(np.exp(-((t*24%1))*16)*k for k in(1,))*hp(rng.normal(0,1,len(t)),900)*.05*np.minimum(1,t/.3)*np.clip((3.2-t)/.5,0,1);put(fx,proj,0,.8)
put(fx,s.clique()/np.abs(s.clique()).max(),.25,.25);pk=s.st(s.picote());put(fx,pk/np.abs(pk).max(),1.2,.55);put(fx,boom(44,2.2),1.33,.42)
ped=sum(np.sin(2*np.pi*f*t+i)*a for i,(f,a) in enumerate([(73.4,1),(110,.6),(146.8,.5),(220,.3),(293.7,.18)]))*np.minimum(1,t/2.6)**1.6*np.clip((3.25-t)/.12,0,1);put(mus,ped,0,.10)
rv=hp(rng.normal(0,1,(int(1.3*SR),2)),1200)*(np.linspace(0,1,int(1.3*SR))**3)[:,None];put(fx,rv,1.9,.10)
# segunda-feira: épico abafado que vai abrindo
d=DR-E0-.36;x=nor(Lo('epico-orquestral-tragico-A.mp3',1.63,d),-15);tt=T(d+.05)[:len(x)];x0=lp(x,420);x1=lp(x,1700);p=tt
w1=np.interp(p,[0,3.3,6.6],[0,.55,1]);w2=np.interp(p,[3.3,6.6,8],[0,.75,1]);y=x0*1.5*(1-w1)[:,None]+x1*1.2*(w1*(1-w2))[:,None]+x*w2[:,None];y*=np.interp(p,[0,6,d-.05,d],[.85,1,1.15,0])[:,None];put(mus,y,E0)
for c in S:
    if c['a']<DR-.01:put(fx,taiko(58),c['a'],.50)
k=E0
while k<DR-.5:
    if k>E0+6.6:put(fx,taiko(88,.5),k+b/2,.20)
    k+=b
put(fx,metais(),E0,.34);put(fx,metais(36.7),E0+8*b,.30);put(fx,metais(41.2),E0+16*b,.36)
put(fx,taiko(70,.9),E0+10*b,.3)
for j in range(12):put(fx,taiko(80+4*j,.35),DR-.38-1.5*b+j*1.5*b/12,.10+.028*j)   # rufo
d=3.32;r=T(d);n=rng.normal(0,1,(len(r),2));ris=hp(n,700)*((r/d)**3)[:,None]*.20;ph=2*np.pi*np.cumsum(90*2**(2.6*(r/d)**2))/SR;ris+= (np.sin(ph)+.5*np.sin(2*ph))[:,None]*((r/d)**2.4)[:,None]*.11;put(fx,ris,DR-.38-d)
# sexta-feira
d=AL-DR+.5;x=nor(Lo('superacao-anos-70-fanfarra-C.mp3',.615+14*q,d),-11.5);tt=T(d+.05)[:len(x)];x*=np.clip((d-tt)/.48,0,1)[:,None];put(mus,x,DR)
put(fx,boom(40,2.6),DR,.62);put(fx,prato(),DR,.5)
for c in S:
    if DR<=c['a']<AL-.01:put(fx,taiko(64),c['a'],.42)
put(fx,prato(1.6),DR+8*q,.3)
# algema: parada com cauda e coração
put(fx,boom(36,3),AL,.72);cl=s.clique();cl=cl/np.abs(cl).max()
for j,g in((0,.5),(.07,.42),(.15,.6)):put(fx,cl,AL+.02+j,g)
for h in(.95,1.25,2.0,2.3):put(fx,taiko(48,.6),AL+h,.30)
cx=nor(Lo('misterio-caixa-de-musica-C.mp3',7,9.5),-25);cc=T(9.6)[:len(cx)];put(mus,cx*np.minimum(1,cc/1.2)[:,None],AL+.5)
rr=hp(rng.normal(0,1,(int(.9*SR),2)),900)*(np.linspace(0,1,int(.9*SR))**3)[:,None];put(fx,rr,TI-.9,.14)
put(fx,boom(36,3.6),TI,.85);put(fx,metais(36.7,3),TI,.55);put(fx,prato(3),TI,.35)
# sala
ir=rng.normal(0,1,(int(1.9*SR),2))*np.exp(-T(1.9)*3.4)[:,None];ir=lp(hp(ir,180),5200);ir/=np.sqrt((ir**2).sum(0))
mix=mus+fx;wet=np.stack([fftconvolve(mix[:,c],ir[:,c])[:N] for c in(0,1)],1);tt=np.arange(N)/SR
w=np.where((tt>AL)&(tt<TI),.26,.13);mix=mix+wet*w[:,None];mix=hp(mix,26);mix*=np.clip((D-tt)/.8,0,1)[:,None]
mix=np.tanh(mix*1.25)/1.1
subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.8:LRA=16,volume=-0.8dB','-ar','48000','a2.wav'],input=mix.tobytes())
m=mix.mean(1);print([int(20*np.log10(np.sqrt((m[i:i+SR//2]**2).mean())+1e-6)) for i in range(0,N,SR//2)])
