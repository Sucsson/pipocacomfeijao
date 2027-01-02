# Faixa dos cards com a arte da capa do vídeo (02/01/2027). Base: cf2/<card>.png (fotografar_cards.py). Arte: arvore/fN.jpg (artes_das_capas.py). Saída: arvore/c-<card>.jpg
import cv2,numpy as np
s=open('faixa_familia.py').read().split("for n in A:faixa(n)")[0]
s=s.replace("e=np.interp(xx/w,[0,te-.30,te-.06,te+.05,.80,.87,1],[0,.05,.26,.88,.84,.46,.42])","e=np.interp(xx/w,[0,tx-z/2,tx-z/2+.13,.81,.88,1],[0,.1,.92,.92,.5,.34])");exec(s)
# vídeo: centro x, centro y, tamanho
V={1:(.5,.56,.5),2:(.5,.45,.46),3:(.5,.40,.46),4:(.52,.41,.46),5:(.5,.32,.54),7:(.5,.46,.44),10:(.5,.35,.48),11:(.5,.33,.62)}
K={'contest':(1,.69),'reality':(1,.69),'coh':(3,.69),'berb':(4,.68),'vidas':(5,.72),'mega':(5,.68),'ela':(7,.64),'metro':(7,.66),'estranho':(10,.69),'toni':(11,.68)}
A={k:(f'arvore/f{v}.jpg',*V[v],tx,0) for k,(v,tx) in K.items()}
for k in A:faixa(k)
for n,v in(('truman',1),('alq',2)): # duas premissas: a arte entra como luz e sombra sobre as duas cores
    c=cv2.imread(f'cf2/{n}.png').astype(np.float32);b=c[8:268,8:1108];h,w=b.shape[:2];px,py,z=V[v];z*=1.1;I=cv2.imread(f'arvore/f{v}.jpg');g=w*z/I.shape[1];R=cv2.resize(I,None,fx=g,fy=g,interpolation=cv2.INTER_AREA);y=int(np.clip(py*R.shape[0]-h/2,0,R.shape[0]-h));x=int((.66 if v==2 else .68)*w-R.shape[1]/2)
    L=np.zeros((h,w),np.float32);e=L.copy();rw=min(R.shape[1],w-x);G=cv2.cvtColor(R[y:y+h],cv2.COLOR_BGR2GRAY).astype(np.float32)/255;G=np.clip((G-np.percentile(G,3))/(np.percentile(G,97)-np.percentile(G,3)),0,1);L[:,x:x+rw]=G[:,:rw]
    xx=np.linspace(0,1,w)[None];yy=np.arange(h)[:,None];e=np.interp(xx,[0,x/w,x/w+.14,.82,.9,(x+rw)/w],[0,0,1,1,.5,0])*np.clip((h-yy)/16,0,1)
    B=b.astype(np.uint8);d=np.abs(b-np.dstack([cv2.medianBlur(B[...,q],121) for q in range(3)]).astype(np.float32)).max(2);m=(d>16).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)))
    k,lb,st,_=cv2.connectedComponentsWithStats(m);m=np.isin(lb,[q for q in range(1,k) if 20<st[q,4] and st[q,3]<.75*h and st[q,1]>12 and st[q,1]+st[q,3]<h-8]).astype(np.uint8) # letras e símbolos ficam como no card
    C,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(m,C,-1,1,-1)
    m=cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7))).astype(np.float32),(0,0),2);e=e*(1-np.clip(m*1.2,0,1))
    c[8:268,8:1108]=np.clip(b*(1+(1.25*L-.55)*e)[...,None],0,255);cv2.imwrite(f'cf2/{n}_f.png',c.astype(np.uint8))
for n in [*K,'truman','alq']:cv2.imwrite(f'arvore/c-{n}.jpg',cv2.resize(cv2.imread(f'cf2/{n}_f.png'),(744,1360),interpolation=cv2.INTER_AREA),[1,90])
