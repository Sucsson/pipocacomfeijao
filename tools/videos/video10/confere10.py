# TRAVA do vídeo 10: cada palavra da gravação tem de estar no áudio do MP4, no tempo em que a legenda a mostra, e inteira.
# metas: .7 na faixa da voz (o compressor muda um pouco a forma da onda) e .45 no MP4 (com a música por cima); palavra ausente ou fora do lugar fica perto de 0,1
# uso: python3 confere10.py voz.wav [video.mp4]      sai com erro se faltar ou estiver fora do lugar
import sys,json,os,subprocess,numpy as np
from tempo10 import novo; AQ=os.path.dirname(os.path.abspath(__file__)); S=16000; AB,N1=2.4,17.5
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(S),'-f','f32le','-'],capture_output=True).stdout,np.float32)
W=json.load(open(AQ+'/narracao/palavras.json')); o=rd(AQ+'/narracao/narracao-video10.mp3'); ruim=[]
for arq,meta in zip(sys.argv[1:],(.7,.45)):
    v=rd(arq); cs=[]
    for a,b,w in W:
        b=max(b,a+.15); q=o[int(a*S):int(b*S)]; t=novo(a+(AB if a>=N1 else 0)); i=int((t-.06)*S); z=v[max(0,i):int((t+b-a+.06)*S)]; n=len(q); q=q-q.mean()
        c=np.correlate(z,q,'valid'); e=np.sqrt(np.convolve(z**2,np.ones(n),'valid')*(q**2).sum())+1e-9; r=c/e; k=int(r.argmax()); cs.append(r[k])
        if r[k]<meta: ruim.append((os.path.basename(arq),round(t,2),w,round(float(r[k]),2)))
    print(arq,len(W),'palavras · correlação mínima',round(float(min(cs)),2),'mediana',round(float(np.median(cs)),3))
print('fora do lugar ou incompletas:',ruim or 'nenhuma'); sys.exit(bool(ruim))
