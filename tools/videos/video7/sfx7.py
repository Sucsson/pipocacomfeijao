# Vídeo 7 · efeitos por função (seção 6 da direção sonora) + mixagem final com a trilha escolhida (A).
# uso: python3 sfx7.py [pasta de trilhas] -> final-A.wav, faixas/efeitos.wav (rodar antes: trilhas7.py e mix7.py A)
import sys,os,subprocess,numpy as np,soundfile as sf
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQ,AQ+'/../lib']
from trilhas7 import SR,FIM
import pcf_som as S, medir_mix as mm
P=sys.argv[1] if len(sys.argv)>1 else '/home/claude/v7/trilhas'; N=int(FIM*SR); out=np.zeros((N,2)); rng=np.random.default_rng(7)
def pico(x,d): return x/np.abs(x).max()*10**(d/20)
def put(t,x,pan=0.):
    i=int(t*SR); x=x[:N-i]; out[i:i+len(x),0]+=x*np.sqrt((1-pan)/2)*1.41; out[i:i+len(x),1]+=x*np.sqrt((1+pan)/2)*1.41
def chamada(d=.6):                                    # tom de chamada abafado, voz de telefone
    t=np.arange(int(d*SR))/SR; x=np.sin(2*np.pi*425*t)+.25*np.sin(2*np.pi*850*t); return x*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)
put(1.5,pico(chamada(),-23)); put(8.4,pico(chamada(.5),-23))
put(15.45,pico(S.picote(),-15))
INI=[.20+.062*i for i in range(9)]                    # mesmas frações de janelas7.py; só 5 cliques iguais
for i in (0,2,4,6,8): put(51.2+INI[i]*3.8,pico(S.clique(),-22),(-.3,.3)[i//2%2])
put(107.15,pico(S.estrondo(),-13)); put(107.25,pico(S.claquete(),-20))      # porta do cofre
_t=np.arange(int(.5*SR))/SR; put(107.15,pico(S.bp(rng.standard_normal(len(_t)),150,400)*np.exp(-_t*11),-20))   # corpo que se ouve no celular
T0=113+2.4-.25                                         # T_CONTA de video7.py: um risco por traço da conta
for a,b in ((.15,.27),(.30,.38),(.42,.50),(.55,.70),(.80,.88),(.92,1.0),(1.05,1.17),(1.2,1.28),(1.31,1.42),(1.50,1.68),(1.75,1.83),(1.87,1.97),(2.0,2.10),(2.18,2.60)):
    n=int((b-a+.03)*SR); t=np.arange(n)/n; x=S.bp(rng.standard_normal(n),3500,9000)*np.sin(np.pi*t)**.5*(.7+.3*np.sin(2*np.pi*3*t+a)); put(T0+a,pico(x,-19),.15)
y,sr=sf.read(AQ+'/../assets/tela_final_clique_audio.flac'); y=y.mean(1) if y.ndim>1 else y
y=S.hp(y,1000)[int(1.14*sr):int(1.20*sr)]; assert sr==SR; i=np.arange(len(y)); put(138.085,pico(y*np.minimum(1,i/96)*np.minimum(1,i[::-1]/960),-13))
# só o clique (1,14-1,20 s do arquivo, no quadro em que o botão acende); o resto do arquivo é resto de música de outro vídeo
voz,mu=[sf.read(f'{P}/faixas/{n}.wav')[0][:N] for n in('voz','trilha-A-na-mix')]
fo=np.clip((FIM-.02-np.arange(N)/SR)/.5,0,1)[:,None]
mix=voz[:,None]+mu*fo+out; sf.write(P+'/faixas/efeitos.wav',out.astype(np.float32),SR,subtype='FLOAT'); g,l=0.,.80
for _ in range(8):
    sf.write(P+'/cru.wav',(mix*10**(g/20)).astype(np.float32),SR,subtype='FLOAT')
    subprocess.run(['ffmpeg','-v','error','-y','-i',P+'/cru.wav','-af',f'aresample=192000,alimiter=limit={l}:attack=3:release=60:level=false,aresample={SR}','-c:a','pcm_s24le',P+'/final-A.wav'],check=True)
    I,pk,lra=mm.ebur(P+'/final-A.wav')
    if abs(I+14)<=.1 and pk<=-1.8: break
    g+=-14-I; l*=10**((-1.9-pk)/20) if pk>-1.8 else 1
os.remove(P+'/cru.wav'); print(I,pk,lra,'ganho',round(g,2))
