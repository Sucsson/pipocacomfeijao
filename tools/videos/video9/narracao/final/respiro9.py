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
# pausas (André, 31/12): sem respiração audível e sem pausa de enfeite. Cada pausa vira silêncio limpo com a medida abaixo (s); só as que dão peso passam de 0,4.
VIRG,FRASE=.27,.38
PESO={'janela.':.88,'três.':.48,'primeira?':.65,'você.':.42,'linha.':.5,'gritar.':.52,'continue.':.5,'amigo.':.48,'mandar.':.52,'carinho.':.42,'duvida.':.42,'matar.':.45,'vão.':.58,'sentido.':.46,'escolas?':.45,'prova.':.45,'ela.':.5,'onda.':.56,'pular.':.52,'certa.':.58,'depois?':.58,'bio.':.45}
kE=max(k for k,w in enumerate(P) if w[0]=='E' and P[k+1][0].lower().startswith('já')); x=x.copy()      # a transcrição marca este "E" em cima de uma respiração
if P[kE][1]<159.8: x[int(159.62*sr):int(159.875*sr)]=0; P[kE][1]=159.88; P[kE][2]=max(P[kE][2],159.95)
kR=[k for k,w in enumerate(P) if w[0].lower().startswith('recrutas')][0]-1      # outra respiração marcada como palavra, antes de "Os recrutas"
if P[kR][1]<70.6: x[int(70.60*sr):int(70.80*sr)]=0; P[kR][1]=70.81
h=480; lv=20*np.log10(np.array([np.sqrt((x[a:a+h]**2).mean()) for a in range(0,len(x)-h,h)])+1e-9); mudo=lv<-50      # quadros de 10 ms
def trechos_som(a,b):                 # pedaços com som entre dois quadros
    o=[];i=a
    while i<b:
        if mudo[i]: i+=1; continue
        j=i
        while j<b and not mudo[j]: j+=1
        o.append((i,j)); i=j
    return o
cortes=[]; tirados=[]
for k in range(len(P)-1):
    w=P[k][0]; a,b=P[k][2],P[k+1][1]
    if b-a<.16 or w[-1] not in ',.?!': continue
    i0,i1=int((a-.12)*100),int((b+.10)*100); som=trechos_som(i0,i1)
    ini=i0; fim=i1
    for p,q in som:                    # quem encosta na palavra anterior, ou é forte e vem logo depois, ainda é a palavra
        if p<=ini+1 or (lv[p:q].max()>-40 and p<(a+.25)*100 and q<i1): ini=q
    for p,q in som[::-1]:
        if q>=fim-1 and p>ini: fim=p
    if w.lower().startswith('único') : ini=min(fim-8,ini+10)      # o "o" final é sussurrado: não cortar
    if fim-ini<8: continue
    tirados+=[(round(p/100,2),w) for p,q in som if p>=ini and q<=fim and q-p>=8]
    T_=PESO.get(w.lower(),FRASE if w[-1] in '.?!' else VIRG); atual=(fim-ini)/100
    if w.lower() not in ('bio.','onda.','vão.','janela.'): T_=min(T_,atual)
    cortes.append((k,ini*h,fim*h,T_))
# 3 palavras por segundo em qualquer trecho de 8 s: onde passar disso, as pausas do trecho crescem juntas, aos poucos, até um teto que não chama atenção
C=[list(c) for c in cortes]; teto=[.60 if P[c[0]][0].lower() in PESO else .44 if P[c[0]][0][-1] in '.?!' else .32 for c in C]; ini_=np.array([w[1] for w in P])
def tempos():
    d=np.zeros(len(P))
    for k,p,q,T_ in C: d[k+1:]+=T_-(q-p)/sr
    return ini_+d
while 1:
    t=tempos(); fimt=t[-1]+.7; c_=[]
    for q in t[t<=fimt-8]: n=int(((t>=q-1e-6)&(t<q+8)).sum()); c_.append((n,q))
    feito=False
    for n,q in sorted(c_,reverse=True):
        if n<=25: break
        J=[i for i,c in enumerate(C) if q<=t[c[0]]<q+8 and c[3]<teto[i]-.005]
        if J: i=min(J,key=lambda i:C[i][3]/teto[i]); C[i][3]+=.01; feito=True; break
    if not feito: break
cortes=C
out=[]; ant=0; sh=0.; N=[[w,a,b] for w,a,b in P]; 
for k,p,q,T_ in cortes:
    livre=[i for i in range(p//h,q//h) if not mudo[i]]; n=int(min(.09*sr,max(.03*sr,((livre[0]*h if livre else q-int(.03*sr))-p)*.8)))      # a cauda da palavra se apaga em até 0,09 s
    seg=x[ant:p+n].copy(); seg[-n:]*=np.linspace(1,0,n); 
    if ant: seg[:240]*=np.linspace(0,1,240)
    out+=[seg,np.zeros(max(0,int(T_*sr)-n-int(.02*sr)),np.float32)]; ant=q-int(.02*sr); d=T_-(q-p)/sr
    for w in N[k+1:]: w[1]+=d; w[2]+=d
    N[k][2]=min(N[k][2],N[k+1][1]-T_)
seg=x[ant:].copy(); seg[:240]*=np.linspace(0,1,240); out.append(seg); y=np.concatenate(out); y*=.84/np.abs(y).max(); N=[[w,round(a,3),round(b,3)] for w,a,b in N]
y.astype(np.float32).tofile('v.raw')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i v.raw -c:a libmp3lame -b:a 192k narracao-video9.mp3'.split()); json.dump(N,open('palavras.json','w'),ensure_ascii=False)
# TRAVA (André, 31/12): nunca cortar palavra. Tudo o que tem voz na gravação tem de estar na narração final; o que saiu só pode ser silêncio ou sopro sem altura de voz.
def altura(z):
    o=[]
    for a in range(0,max(1,len(z)-1920),960):
        v=z[a:a+1920]-z[a:a+1920].mean(); c=np.correlate(v,v,'full')[len(v)-1:]
        if len(c)>690: o.append(c[180:690].max()/(c[0]+1e-9))
    return float(np.median(o)) if o else 0.
ruim=[]
for k,p,q,T_ in cortes:
    for a_,b_ in trechos_som(p//h,q//h):
        z=x[a_*h:b_*h]; nv=lv[a_:b_].max()
        if b_-a_>=4 and (nv>-28 or altura(z)>.55 and nv>-42): ruim.append((P[k][0],round(a_/100,2),round((b_-a_)/100,2),round(float(nv)),round(altura(z),2)))
assert not ruim,('PALAVRA CORTADA',ruim)
ly=20*np.log10(np.array([np.sqrt((y[a:a+h]**2).mean()) for a in range(0,len(y)-h,h)])+1e-9); g=[k for k,w in enumerate(N) if w[0].lower().startswith('janela')][1]
f_=int((N[g][1]+.15)*100)
while ly[f_:f_+6].max()>-55: f_+=1
ABRE=f_/100+.30; assert ABRE<N[g+1][1]-.05,'a abertura cairia em cima da fala'      # a abertura espera a palavra acabar e assentar
r0=[w for w in N if w[0].lower().startswith('entra')][0]; ini=[w for w in N if w[1]<r0[1]][-1][1]; json.dump({'gancho':0,'resto':round(ini-.08,3),'fim':round(len(y)/sr,3),'abre':round(ABRE,3)},open('blocos.json','w'))
print(open('blocos.json').read(),'respirações tiradas:',tirados); print('pausas > 0,5:',[(a[0],round(b[1]-a[2],2)) for a,b in zip(N,N[1:]) if b[1]-a[2]>.5])
t=np.array([w[1] for w in N]); n_=[(int(((t>=q)&(t<q+8)).sum())/8,round(q,1)) for q in np.arange(0,t[-1]-8,.5)]; print('ritmo geral',round(len(N)/N[-1][2],2),'piores 8 s',sorted(n_)[-6:])
