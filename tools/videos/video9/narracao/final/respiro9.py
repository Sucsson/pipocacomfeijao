# Narração final do vídeo 9: tom sério + fecho regravado em tomada única (de "Essa é a história de A Onda" ao fim, com a pergunta final) + pausas entre frases (voz nunca esticada).
import json,subprocess,sys,numpy as np
sr=48000; # unidade de respiro: 0,087 s x peso; meta 3 palavras por segundo em cada trecho, sem duração fixa
L=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar',str(sr),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def niv(x): w=x[:len(x)//2400*2400].reshape(-1,2400); r=np.sqrt((w**2).mean(1)); r=r[r>.01]; return np.sqrt((r**2).mean())
B,P=L('base.mp3'),json.load(open('base.json')); F,Q=L('fim.mp3'),json.load(open('fim.json')); bl=json.load(open('base_blocos.json'))
def quieto(x,a,b):                 # ponto mais silencioso entre duas palavras
    a,b=int(a*sr),int(b*sr); c=np.convolve(x[a:b]**2,np.ones(960)/960,'same'); return a+int(np.argmin(c))
i=[k for k,w in enumerate(P) if w[0].lower().startswith('quer')][-1]; j=[k for k,w in enumerate(P) if w[0].lower().startswith('variar')][-1]
corte=quieto(B,P[i-1][2]-.05,P[i][1]+.05); s=np.where(np.abs(F)>.006)[0]; f0_=max(0,s[0]-int(.06*sr)); F=F[f0_:s[-1]+int(.2*sr)]; F=F*niv(B[int(P[i-60][1]*sr):int(P[i-1][2]*sr)])/niv(F)*1.0
v_=[k for k,w in enumerate(Q) if w[0].lower().startswith('certa')][-1]; e=quieto(F,Q[v_][2]-f0_/sr-.02,Q[v_+1][1]-f0_/sr+.03); G=np.ones(len(F),np.float32); G[e:]=1.; F=F*G; F=np.tanh(F/.9)*.9; x=np.concatenate([B[:corte],F]); d=(corte-f0_)/sr; P=P[:i]+[[w,a+d,b+d] for w,a,b in Q]
# respiros: (fim da frase, peso); o resto dos pontos finais leva peso 1
FORTE={'três.':5,'primeira?':7,'fácil,':3,'você.':3,'linha.':4,'gritar.':5,'continue.':3,'não.':3,'pagam.':3,'amigo.':3,'mandar.':6,'carinho.':3,'família.':2.5,'duvida.':3,'vão.':6,'sentido.':5,'prova.':3,'ela.':4,'link.':3,'janela,':3,'único,':2.5,'mandaram.':3,'pular.':6,'certa.':5,'assim,':3,'bio.':6,'aqui,':4,'esse?':4,'onda.':9,'janela...':3,'depois?':5}
cort=[]
for k in range(len(P)-1):
    w=P[k][0].lower(); g=P[k+1][1]-P[k][2]; fim=w[-1] in '.?!'
    if fim or w in FORTE and g>.12: cort.append((k,FORTE.get(w,1.)))
FIM_=float(sys.argv[1]) if len(sys.argv)>1 else 173.5      # teto: Reels acima de 3:00 não é recomendado a quem não segue (3:00 - abertura - tela final)
out=[]; ant=0; sh=0; N=[]; R=0; z_={k:.04*w for k,w in cort}      # base curta em toda pausa; o resto do tempo vai para onde a fala passa de 3 palavras por segundo
ini_=np.array([w[1] for w in P]); fim_=len(x)/sr
def tempos(): d=np.zeros(len(P)); [d.__setitem__(slice(k+1,None),d[k+1:]+v) for k,v in z_.items()]; return ini_+d
while fim_+sum(z_.values())<FIM_-.02:
    t=tempos(); n=[(t<q+8).sum()-(t<q).sum() for q in t]; j=int(np.argmax(n)); q=t[j]; c=[k for k in z_ if q<=t[k]<q+8 and z_[k]<1.0 and k+1<len(P)]
    if not c: c=[k for k in z_ if z_[k]<1.0]
    k=min(c,key=lambda k:z_[k]/dict(cort)[k]**.5); z_[k]+=.02
m=z_; u=1.
for k,(w,a,b) in enumerate(P):
    N.append([w,round(a+sh,3),round(b+sh,3)])
    if abs(a-bl['resto'])<.8 and not R and k>40: R=a+sh
    if k in m:
        c=quieto(x,max(b-.12,a),P[k+1][1]+.04); q=x[ant:c].copy(); n=min(240,len(q)); q[-n:]*=np.linspace(1,0,n); q[:n]*=np.linspace(0,1,n) if ant else 1; z=u*m[k]; out+=[q,np.zeros(int(z*sr),np.float32)]; ant=c; sh+=int(z*sr)/sr
q=x[ant:].copy(); q[:240]*=np.linspace(0,1,240); out.append(q); y=np.concatenate(out); y*=.84/np.abs(y).max(); y.astype(np.float32).tofile('v.raw')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i v.raw -c:a libmp3lame -b:a 192k narracao-video9.mp3'.split()); json.dump(N,open('palavras.json','w'),ensure_ascii=False)
r0=[w for w in N if w[0].lower().startswith('entra')][0]; ini=[w for w in N if w[1]<r0[1]][-1][1]; json.dump({'gancho':0,'resto':round(ini-.08,3),'fim':round(len(y)/sr,3)},open('blocos.json','w'))
print('unidade %.3f s'%u,open('blocos.json').read(),'maior pausa %.2f'%max(b[1]-a[2] for a,b in zip(N,N[1:])),[ (a[0],round(b[1]-a[2],2)) for a,b in zip(N,N[1:]) if b[1]-a[2]>1.1])
