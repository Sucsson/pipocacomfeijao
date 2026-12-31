# TRAVA (André, 31/12/2026: "nunca cortar palavras"): procura cada palavra da gravação original na voz que vai para o vídeo e acusa a que perdeu som.
# uso: python3 confere_palavras.py [voz.wav]      sai com erro se alguma palavra estiver incompleta. Transcrição não serve para isso: ela completa a palavra sozinha.
import json,subprocess,sys,os,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ); import tempo9 as T
S=16000; VOZ=sys.argv[1] if len(sys.argv)>1 else '/home/claude/v9/trilhas/faixas/voz-B.wav'; D=AQ+'/narracao/final/'
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(S),'-f','f32le','-'],capture_output=True).stdout,np.float32)
B,F,N=[json.load(open(D+n)) for n in('base.json','fim.json','palavras.json')]; b,f,v=rd(D+'base.mp3'),rd(D+'fim.mp3'),rd(VOZ)
i=[k for k,w in enumerate(B) if w[0].lower().startswith('quer')][-1]; O=[(w,b) for w in B[:i]]+[(w,f) for w in F]; assert len(O)==len(N)
kE=max(k for k in range(len(O)-1) if O[k][0][0]=='E' and O[k+1][0][0].startswith('já')); O[kE]=(["E",O[kE][0][1]+.29,O[kE+1][0][2]],f)      # este "E" foi marcado em cima de uma respiração retirada: a palavra começa 0,25 s depois
env=lambda z:np.sqrt(np.convolve(z**2,np.ones(160)/160,'same'))[::80]
ruim=[]
for k,((w,src),(_,a,c)) in enumerate(zip(O,N)):
    a0=a+(T.AB if a>=T.N1 else 0); s0=max(0,w[1]-.04); d=max(w[2]-w[1],.12)+.16
    if k+1<len(O) and O[k+1][1] is src: d=min(d,O[k+1][0][1]-s0+.02)
    e=env(src[int(s0*S):int((s0+d)*S)]); g=env(v[int(max(0,a0-.2)*S):int((a0+d+.16)*S)]); n=len(e)
    if len(g)<=n: g=np.pad(g,(0,n+1-len(g)))
    q=max((g[j:j+n] for j in range(len(g)-n)),key=lambda z:np.dot(e,z)/(np.linalg.norm(z)+1e-9)); alto=e>max(e.max()*.06,.003)
    falta=float((q[alto]<e[alto]*.3).mean()) if alto.any() else 0
    if falta>.12: ruim.append((round(falta,2),w[0],round(a0,2)))
print(len(N),'palavras conferidas;','incompletas:',sorted(ruim,reverse=True) or 'nenhuma'); sys.exit(1 if ruim else 0)
