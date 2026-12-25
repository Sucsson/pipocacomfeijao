import sys,json,subprocess
R='/home/claude/pipocacomfeijao/';sys.path.insert(0,R+'tools/videos/lib')
from pcf_visual import *
from pcf_render import escritor
D=R+'tools/videos/video8/'
A=cv2.imread(D+'img/01-vitrine.jpg');B=cv2.imread(D+'img/02-calculo-v2.jpg')
T='IMAGINA QUE VOCÊ SE APAIXONOU POR UM CARRO AMARELO. VOCÊ COMPRARIA? PROVAVELMENTE PASSOU PELA SUA CABEÇA: “E PRA VENDER DEPOIS?” “SERÁ QUE SUJA MUITO?” VOCÊ PENSOU EM TUDO. MENOS NA COR QUE TE FEZ PARAR PRA OLHAR.'.split()
WD=[w for w in json.load(open(D+'narracao/palavras.json')) if w[0]<14.9]; assert len(T)==len(WD),(len(T),len(WD))
tk=[[t,w[0],w[1]] for t,w in zip(T,WD)]; CH=[];cur=[]
for x in tk:
    cur.append(x)
    if len(cur)>=3 or len(' '.join(c[0] for c in cur))>15 or x[0].rstrip('”')[-1] in '.,?!:': CH.append(cur);cur=[]
if cur: CH.append(cur)
CUT=4.62;FIM=14.9
def quadro(t):
    if t<CUT:
        k=t/CUT; im=cover(A,W,FH,lerp(.5,.6,sm(k)),lerp(.5,.485,sm(k)),1+.38*k**1.5)
    else:
        u=(t-CUT)/(FIM-CUT); k=.22*u+.78*sm((t-11.7)/2.9); im=cover(B,W,FH,lerp(.5,.52,k),lerp(.5,.495,k),1.02+1.0*k)
    fr=grade_cor(cheia(im),quente=.0,contraste=1.04,vinheta=.2); fr=topo(fr,8); return legenda(fr,t,CH,y=1290)
if __name__=='__main__':
    if len(sys.argv)>2: cv2.imwrite(sys.argv[1],np.hstack([cv2.resize(quadro(float(x)),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]))
    else:
        p=escritor('mudo.mp4')
        for i in range(int(FIM*FPS)): p.stdin.write(quadro(i/FPS).tobytes())
        p.stdin.close();p.wait()
        subprocess.run('ffmpeg -v error -y -i mudo.mp4 -i'.split()+[D+'narracao/narracao-video8.mp3']+'-map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -t 14.9 -movflags +faststart teste-gancho-video8.mp4'.split(),check=True)
