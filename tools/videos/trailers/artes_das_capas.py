# 02/01/2027 (André): fruto, abertura e faixa do card usam SEMPRE a arte da capa do vídeo no Instagram. Gera arvore/fN.jpg (a arte, sem título).
# Os vídeos 6, 8 e 9 já usavam a capa. O 2 não tem a arte solta: endireita a tela da capa (capa-video-2.png, página Vídeos prontos) -> python3 artes_das_capas.py capa-video-2.png
import cv2,numpy as np,sys
T='../'
C={1:('truman/arte/v59_globo.png',0,60,941,1130),3:('video3/arte/retrato_cineasta.png',50,360,1072,1402),4:('video4/arte/cortina.png',0,0,1254,1254),7:('video7/arte/11_capa_cofre.png',0,340,1051,1470),10:('video10/img/15.jpg',0,170,941,1230),11:('video11/img/14-capa.jpg',0,150,1024,1300)}
def salva(n,i):cv2.imwrite(f'arvore/f{n}.jpg',cv2.resize(i,(900,round(900*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA if i.shape[1]>900 else cv2.INTER_CUBIC),[1,88])
for n,(f,x,y,X,Y) in C.items():salva(n,cv2.imread(T+f)[y:Y,x:X])
P=[]
for k,cx in(('disney',478),('stallone',478),('coppola',492)):
    i=cv2.imread(T+f'video5/retratos/{k}.jpg')[90:1250,cx-189:cx+189];P.append(cv2.resize(i,(300,920),interpolation=cv2.INTER_AREA))
i=np.hstack(P);[cv2.line(i,(x,0),(x,920),(56,192,242),4) for x in(300,600)];salva(5,i)
if len(sys.argv)>1:
    M=cv2.getPerspectiveTransform(np.float32([[284,399],[1009,323],[1022,994],[284,994]]),np.float32([[0,0],[900,0],[900,820],[0,820]]));salva(2,cv2.warpPerspective(cv2.imread(sys.argv[1]),M,(900,820),flags=cv2.INTER_CUBIC))
