# Capa do vídeo 1 com o domo (02/01/2027, André). Monta a tela com o domo inteiro e chama capa_sessao.py. uso: cd tools/videos/capas && python3 capa1_domo.py
import cv2,numpy as np,subprocess,sys
i=cv2.imread('../truman/arte/v59_globo.png')[78:1000].astype(np.float32);h,w=i.shape[:2];W=int(h*760/660);p=(W-w)//2
f=np.zeros((h,W,3),np.float32);f[:]=(22,14,9);m=np.zeros((h,W),np.float32);m[:,p:p+w]=np.clip(np.minimum(np.arange(w),np.arange(w)[::-1])/14,0,1)[None];g=f.copy();g[:,p:p+w]=i
cv2.imwrite('/tmp/tela1.png',(g*m[...,None]+f*(1-m[...,None])).astype(np.uint8))
subprocess.run([sys.executable,'capa_sessao.py','/tmp/tela1.png','../truman/capa.png','SESSÃO 001','Ele viveu O Show de Truman','De Verdade'],check=True)
