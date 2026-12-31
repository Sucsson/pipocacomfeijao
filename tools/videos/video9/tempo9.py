# Vídeo 9 · as cenas e a trilha foram desenhadas nos tempos da 2ª gravação; aqui os tempos passam para a 3ª (tom sério), frase por frase.
import json,os,re,difflib,unicodedata,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); AB=2.4; N1V=14.62; DQ=5.0; Q0=154.45; FALAV=164.577+DQ; TELA=3.45      # DQ: tempo aberto na partitura para a pergunta final, em Q0
B_=json.load(open(AQ+'/narracao/final/blocos.json')); FALA=B_['fim']; N1=round(B_['resto']-.47,3)
def _n(w): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',w.lower()).encode('ascii','ignore').decode())
def tokens(arq,rot=AQ+'/../../../docs/roteiros/video9-sua-mae-esta-certa.txt'):
    W=[(max(0,w[1]),w[2],w[0]) for w in json.load(open(arq))]; T=open(rot,encoding='utf8').read()
    S=[w for l in T[T.index('[GANCHO'):].split('\n') if l and l[0]!='[' for w in l.split()]; a=[_n(w) for w in S]; b=[_n(w[2]) for w in W]; out=[]
    for op,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': out+=[[S[i],W[j0+i-i0][0],W[j0+i-i0][1]] for i in range(i0,i1)]
        elif i1>i0:
            t0=W[j0][0] if j1>j0 else out[-1][2]; t1=W[j1-1][1] if j1>j0 else t0+.3; t1=max(t1,t0+.1*(i1-i0)); L=[len(x)+1 for x in S[i0:i1]]; c=t0
            for x,l in zip(S[i0:i1],L): d=(t1-t0)*l/sum(L); out.append([x,c,c+d]); c+=d
    return out
VELHO,NOVO=tokens(AQ+'/narracao/palavras.json',AQ+'/narracao/roteiro-anterior.txt'),tokens(AQ+'/narracao/final/palavras.json')
def _abre(v):    # A Onda revelada + pergunta final (André, 31/12): frases novas entram no tempo da partitura antiga
    d=lambda fr,a,b: (lambda W,L: [[w,a+(b-a)*sum(L[:i])/sum(L),a+(b-a)*sum(L[:i+1])/sum(L)-.02] for i,w in enumerate(W)])(fr.split(),[len(w)+1 for w in fr.split()])
    q=max(i for i,w in enumerate(v) if w[0]=='Quer'); p=max(i for i,w in enumerate(v) if w[0]=='Primeiro,'); c=max(i for i,w in enumerate(v) if w[0]=='certa.')
    return v[:q]+d('Essa é a história de A Onda.',139.75,142.5)+d('Agora, volta comigo pra janela...',143.55,144.95)+v[p:c+1]+d('E você, qual frase dita pela sua mãe que você só foi entender depois?',Q0+.25,Q0+DQ-.55)+[[w,a+DQ,b+DQ] for w,a,b in v[c+1:]]
VELHO=_abre(VELHO); assert [w[0] for w in VELHO]==[w[0] for w in NOVO]
P=[(0.,0.)]
for i,(a,b) in enumerate(zip(VELHO,NOVO)):
    if i and VELHO[i-1][0].rstrip('"')[-1:] in '.,?!:' and a[1]-P[-1][0]>.55 and b[1]-P[-1][1]>.4 and abs(a[1]-N1V)>.6: P.append((a[1],b[1]))
P=[p for p in P if p[0]<N1V-.3]+[(N1V,N1)]+[p for p in P if p[0]>N1V+.3]+[(FALAV,FALA)]
X,Y=np.array(P).T
def novo(t):      # tempo do vídeo na montagem antiga -> tempo do vídeo agora
    if t<N1V: return float(np.interp(t,X,Y))
    if t<N1V+AB: return N1+t-N1V
    if t>FALAV+AB: return t-FALAV+FALA
    return float(np.interp(t-AB,X,Y))+AB
def velho(t):     # o contrário
    if t<N1: return float(np.interp(t,Y,X))
    if t<N1+AB: return N1V+t-N1
    if t>FALA+AB: return t-FALA+FALAV
    return float(np.interp(t-AB,Y,X))+AB
if __name__=='__main__': r=np.diff(Y)/np.diff(X); print(len(P),'âncoras · razão',r.min().round(2),np.median(r).round(2),r.max().round(2)); print([(round(a,1),round(b,1),round(q,2)) for a,b,q in zip(X,Y,r) if q<.7 or q>1.35])
