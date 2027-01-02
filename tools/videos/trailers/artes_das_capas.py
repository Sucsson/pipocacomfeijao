# 02/01/2027 (André): fruto, abertura e faixa do card usam SEMPRE a arte da capa do vídeo no Instagram. Gera arvore/fN.jpg (a arte, sem título).
# Os vídeos 6, 8 e 9 já usavam a capa. O 2 não tem a arte solta: endireita a tela da capa (capa-video-2.png, página Vídeos prontos) -> python3 artes_das_capas.py capa-video-2.png
import cv2,numpy as np,sys
T='../'
C={3:('video3/arte/retrato_cineasta.png',50,360,1072,1402),4:('video4/arte/cortina.png',0,0,1254,1254),7:('video7/arte/11_capa_cofre.png',0,340,1051,1470),10:('video10/img/15.jpg',0,170,941,1230),11:('video11/img/14-capa.jpg',0,150,1024,1300)}
def salva(n,i):cv2.imwrite(f'arvore/f{n}.jpg',cv2.resize(i,(900,round(900*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA if i.shape[1]>900 else cv2.INTER_CUBIC),[1,88])
for n,(f,x,y,X,Y) in C.items():salva(n,cv2.imread(T+f)[y:Y,x:X])
# vídeo 1: o domo inteiro, com o ambiente escuro continuado dos lados (a arte original encosta nas bordas)
i=cv2.imread(T+'truman/arte/v59_globo.png')[40:1290].astype(np.float32);h,w=i.shape[:2];p=270;y=np.arange(h)
c=np.minimum(i[:,2:12].mean(1),i[:,-12:-2].mean(1))*.85;fora=(y<270)|(y>1010);c=np.stack([np.interp(y,y[fora],c[fora,q]) for q in range(3)],1);c=cv2.blur(c.astype(np.float32).reshape(h,1,3),(1,81))
g=np.repeat(c,w+2*p,1);m=np.zeros((h,w+2*p,1),np.float32);m[:,p:p+w,0]=np.clip(np.minimum(y[:w],y[:w][::-1])/22,0,1)[None];F=g.copy();F[:,p:p+w]=i;r=np.random.default_rng(1).normal(0,1.5,(h,w+2*p,1))
salva(1,np.clip(F*m+g*(1-m)+r*(1-m),0,255).astype(np.uint8))
P=[]
for k,cx in(('disney',478),('stallone',478),('coppola',492)):
    i=cv2.imread(T+f'video5/retratos/{k}.jpg')[90:1250,cx-189:cx+189];P.append(cv2.resize(i,(300,920),interpolation=cv2.INTER_AREA))
i=np.hstack(P);[cv2.line(i,(x,0),(x,920),(56,192,242),4) for x in(300,600)];salva(5,i)
if len(sys.argv)>1:
    M=cv2.getPerspectiveTransform(np.float32([[284,399],[1009,323],[1022,994],[284,994]]),np.float32([[0,0],[900,0],[900,820],[0,820]]));salva(2,cv2.warpPerspective(cv2.imread(sys.argv[1]),M,(900,820),flags=cv2.INTER_CUBIC))
# arte da abertura (aN.jpg, 7:5): o melhor da imagem inteiro, sem título nem botão por cima (André, 02/01/2027: se está cortando o melhor, reduza o zoom)
def abre(n,i,y,Y,lados=0):
    i=i[y:Y].astype(np.float32);h,w=i.shape[:2];W=round(h*1.4)
    if W<=w:x=(w-W)//2;o=i[:,x:x+W]
    else:
        p=(W-w)//2+1;o=cv2.copyMakeBorder(i,0,0,p,p,cv2.BORDER_REPLICATE);b=cv2.GaussianBlur(o,(0,0),22);X=np.arange(o.shape[1]);d=np.clip(np.minimum(X-p,w+p-X)/40,0,1)[None,:,None];q=np.clip(np.minimum(X,X[::-1])/p,0,1)[None,:,None];o=o*d+b*(1-d)*(.15+.6*q);o=o[:,:W]
    cv2.imwrite(f'arvore/a{n}.jpg',cv2.resize(np.clip(o,0,255).astype(np.uint8),(1050,750),interpolation=cv2.INTER_AREA if o.shape[1]>1050 else cv2.INTER_CUBIC),[1,88])
R=lambda f:cv2.imread(T+f)
f=cv2.imread('arvore/f1.jpg');abre(1,f[:,52:848],8,577)
for n,g,y,Y in((2,'arvore/f2.jpg',70,713),(5,'arvore/f5.jpg',50,693),(6,'arvore/f6.jpg',0,643),(8,'arvore/f8.jpg',600,1243),(9,'arvore/f9.jpg',265,908)):abre(n,cv2.imread(g),y,Y)
for n,g,y,Y in((3,'video3/arte/retrato_cineasta.png',430,1231),(4,'video4/arte/cortina.png',60,956),(7,'video7/arte/11_capa_cofre.png',420,1445),(10,'video10/img/15.jpg',200,872),(11,'video11/img/14-capa.jpg',130,861)):abre(n,R(g),y,Y)
