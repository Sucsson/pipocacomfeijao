# 31/12/2026: o André pediu a pergunta final com "segunda-feira" e "sexta-feira". Troca só essa frase (pergunta2.mp3) na narração e desloca o que vem depois.
# uso (uma vez só, a partir da narração da v1): python3 pergunta11.py
import json,subprocess,numpy as np,os
os.chdir(os.path.dirname(os.path.abspath(__file__))); S=44100
L=lambda f:np.frombuffer(subprocess.run(f'ffmpeg -v error -i {f} -ar {S} -ac 1 -f f32le -'.split(),capture_output=True).stdout,np.float32).copy()
a,p=L('narracao-video11.mp3'),L('pergunta2.mp3'); A,B,DUR=133.02,137.31,5.52; W=json.load(open('palavras.json')); assert W[-1][1]<147.3 and not any('feira?' in w[2] for w in W)
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); i=lambda t:int(t*S)
print('emendas (dB):',db(a[i(A-.03):i(A)]),db(p[i(DUR-.03):i(DUR)]),db(a[i(B):i(B+.03)]),'nível',db(a[i(133.1):i(137.2)]),db(p[i(.05):i(5.4)]))
q=p[:i(DUR+.1)]*10**((db(a[i(133.1):i(137.2)])-db(p[i(.05):i(5.4)]))/20); f=i(.008); q[:f//2]*=np.linspace(0,1,f//2); k=i(.06); q[-k:]*=np.linspace(1,0,k); x=a[:i(A)]; x[-f:]*=np.linspace(1,0,f); y=a[i(B):]; z=i(.31); y[:z]=0; y[z:z+f]*=np.linspace(0,1,f); y[:len(q)-i(DUR)]+=q[i(DUR):]; q=q[:i(DUR)]   # o 'sexta' antigo acabava depois do tempo da transcrição: zera a sobra (Agente 09)
n=np.concatenate([x,q,y]); subprocess.run(f'ffmpeg -v error -y -f f32le -ar {S} -ac 1 -i - -b:a 192k narracao-video11.mp3'.split(),input=n.astype(np.float32).tobytes(),check=True)
N=json.load(open('pergunta2.json')); M=[]
for w in N:
    if w[2].startswith('-'): M[-1]=[M[-1][0],w[1],M[-1][2]+w[2]]
    else: M.append(list(w))
D=A+DUR-B; M=[[round(s+A,2),round(e+A,2),w] for s,e,w in M]; V=[w for w in W if w[0]<A-.05]+M+[[round(s+D,2),round(e+D,2),w] for s,e,w in W if s>=B-.0+.1]
print(len(W),len(V),'D',round(D,3),'dur',len(n)/S,V[-45:-20]); json.dump(V,open('palavras.json','w'),ensure_ascii=False)
