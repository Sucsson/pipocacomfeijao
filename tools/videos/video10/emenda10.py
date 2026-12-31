# Vídeo 10 v4: só a abertura musical (0 a 11,47 s) é nova; dali em diante entra a trilha A aprovada pelo André, amostra por amostra, DG segundos antes (a síntese varia um pouco a cada vez).
# uso: python3 emenda10.py trilha-aprovada.wav trilha-nova.wav saida.wav
import sys,numpy as np,soundfile as sf; from tempo10 import DG
a,S=sf.read(sys.argv[1]); n,_=sf.read(sys.argv[2]); d=round(DG*S); a=a[d:]; m=min(len(a),len(n)); a,n=a[:m],n[:m]; c=int((12.3-DG)*S)
n=n*(a[c+S:c+5*S].std()/n[c+S:c+5*S].std()); f=int(.12*S); g=np.zeros(m); g[c:]=1; g[c-f//2:c+f//2]=np.linspace(0,1,f); g=g[:,None]
sf.write(sys.argv[3],(n*np.sqrt(1-g)+a*np.sqrt(g)).astype(np.float32),S,subtype='PCM_24')
