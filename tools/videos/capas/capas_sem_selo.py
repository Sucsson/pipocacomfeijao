# HISTÓRICO: a capa 1 passou a usar truman/arte/estudio.png e, em 02/01/2027, o domo (truman/arte/v59_globo.png) (ver docs/videos-instagram.md).
# Refaz as capas 1-6 sem selo a partir das publicadas em 21/12 (em D/antes); na 6, desenho 20% maior e sem o boneco malformado.
import sys, cv2, numpy as np
sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos/capas')
from titulo_sem_selo import *
D='/home/claude/capas/'
def desenho(A):
    x0,y0,x1,y1=748,412,890,560; S=4; pap=A.crop((x0,y0,x1,y1)); a=np.array(pap); m=np.zeros(a.shape[:2],np.uint8); m[498-y0:530-y0,828-x0:848-x0]=255   # boneco malformado sai
    pap=Image.fromarray(cv2.inpaint(a,m,4,cv2.INPAINT_TELEA)); esc=1.20; nw,nh=int((x1-x0)*esc),int((y1-y0)*esc)
    mk=Image.new('L',((x1-x0)*S,(y1-y0)*S),0); ImageDraw.Draw(mk).polygon([(q[0]*S,q[1]*S) for q in ((4,26),(15,25),(12,12),(20,10),(25,24),(122,15),(119,3),(128,2),(131,15),(139,14),(141,122),(24,133),(4,135))],fill=255)
    mk=mk.resize((nw,nh),Image.LANCZOS); pap=pap.resize((nw,nh),Image.LANCZOS); B=A.copy(); px,py=x1-nw+1,546-int(134*esc)+2
    sh=Image.new('L',B.size,0); sh.paste(mk,(px-3,py+4)); sh=sh.filter(ImageFilter.GaussianBlur(4)).point(lambda v:int(v*.4)); B.paste((25,8,0),(0,0),sh); B.paste(pap,(px,py),mk)
    h=np.array(A).astype(int).sum(2); c=np.zeros((1920,1080),np.uint8); c[300:1000,889:1012]=255
    B.paste(A,(0,0),Image.fromarray(c).filter(ImageFilter.GaussianBlur(.7))); return B
T={1:('Ele viveu O Show de Truman','De Verdade'),2:('O Brasil trocou a novela','Pelo Dorama'),3:('A frase mais famosa','Nunca Foi Dita'),4:('O que dá medo','Não é a Imagem'),5:('O maior all in','Da História'),6:('A história que faz','Todo Homem Chorar')}
P=[]
for n,(a,b) in T.items():
    A=Image.open(f'{D}antes/{n}.png').convert('RGB'); N=titulo(cabecalho(desenho(A) if n==6 else A,f'SESSÃO 00{n}'),a,b)
    N.save(f'{D}capa-video-{n}.png'); N.resize((540,960),Image.LANCZOS).save(f'{D}capa-video-{n}.jpg',quality=88); P.append((A,N))
F=Image.new('RGB',(6*340+20,2*604+40),(24,20,18))
for i,(A,N) in enumerate(P):
    for j,q in enumerate((A,N)): F.paste(q.resize((324,576),Image.LANCZOS),(20+i*340,20+j*604))
F.save(D+'antes-depois.png'); P[5][1].crop((540,300,1040,1010)).resize((750,1065),Image.LANCZOS).save(D+'z6.png')
