# Faixa dos cards com a arte da capa do vídeo (02/01/2027). Base: cf2/<card>.png (fotografar_cards.py). Arte: arvore/fN.jpg (artes_das_capas.py). Saída: arvore/c-<card>.jpg
import cv2,numpy as np
s=open('faixa_familia.py').read().split("for n in A:faixa(n)")[0]
s=s.replace("e=np.interp(xx/w,[0,te-.30,te-.06,te+.05,.80,.87,1],[0,.05,.26,.88,.84,.46,.42])","e=np.interp(xx/w,[0,tx-z/2,tx-z/2+(.02 if z<.4 else .13),.81,.88,1],[0,.1,.95,.95,.5,.34])");exec(s)
# vídeo: centro x, centro y, tamanho
V={1:(.5,.405,.262),2:(.5,.47,.34),3:(.5,.41,.38),4:(.52,.41,.46),5:(.5,.437,.31),7:(.53,.55,.36),8:(.46,.56,.43),10:(.5,.37,.40),11:(.5,.33,.62)}
K={'contest':(1,.7),'reality':(1,.7),'coh':(3,.69),'berb':(4,.68),'vidas':(5,.67),'mega':(5,.675),'ela':(7,.64),'metro':(7,.66),'estranho':(10,.69),'toni':(11,.68),'pb':(8,.7)}
# domo: fora do vidro a faixa fica na cor do card (cinza neutro para as duas contas de luz)
D=cv2.imread('../truman/arte/v59_globo.png')[60:1130];D=cv2.resize(D,(900,1023),interpolation=cv2.INTER_AREA);G=cv2.cvtColor(D,cv2.COLOR_BGR2GRAY).astype(np.float32);Y,X=np.mgrid[0:D.shape[0],0:D.shape[1]];k=D.shape[1]/941;vid=(((X-470*k)/(466*k))**2+((Y-435*k)/(428*k))**2<1)
h1=int(D.shape[1]/.262*.236);t1=int(.40*D.shape[0]-h1/2);viz=np.zeros_like(vid);viz[t1:t1+h1]=1;L=G[vid&viz];n=np.percentile(L,3)+.40*(np.percentile(L,97)-np.percentile(L,3))
q=cv2.GaussianBlur(vid.astype(np.float32),(0,0),3)[...,None];cv2.imwrite('cf2/domo.png',(D*q+n*(1-q)).astype(np.uint8))
ARTE=lambda v:'cf2/domo.png' if v==1 else f'arvore/f{v}.jpg'
A={k:(ARTE(v),*(V[v] if k!='vidas' else (.5,.48,.28)),tx,0) for k,(v,tx) in K.items()}
base=s
for k in A:
    if k=='pb':continue
    faixa(k)
# vídeo 8: o assunto é o cinza tomando o amarelo; aqui a arte entra com as cores dela (André, 02/01/2027)
s=base.replace("o=bg*(1-e)+duo*e","cor=R.astype(np.float32)*1.06+6;e=np.clip(e*1.05,0,1);o=bg*(1-e)+cor*e");assert s!=base;Q=A;exec(s);A=Q;faixa('pb')
for n,v in(('truman',1),('alq',2)): # duas premissas: a arte entra como luz e sombra sobre as duas cores
    c=cv2.imread(f'cf2/{n}.png').astype(np.float32);b=c[8:268,8:1108];h,w=b.shape[:2];px,py,z=V[v];z*=1.0 if v==1 else 1.1;I=cv2.imread(ARTE(v));g=w*z/I.shape[1];R=cv2.resize(I,None,fx=g,fy=g,interpolation=cv2.INTER_AREA);y=int(np.clip(py*R.shape[0]-h/2,0,R.shape[0]-h));x=int((.63 if v==2 else .665)*w-R.shape[1]/2)
    L=np.zeros((h,w),np.float32);e=L.copy();rw=min(R.shape[1],w-x);G=cv2.cvtColor(R[y:y+h],cv2.COLOR_BGR2GRAY).astype(np.float32)/255;G=np.clip((G-np.percentile(G,3))/(np.percentile(G,97)-np.percentile(G,3)),0,1);L[:,x:x+rw]=G[:,:rw]
    xx=np.linspace(0,1,w)[None];yy=np.arange(h)[:,None];e=np.interp(xx,[0,x/w,x/w+.14,.82,.9,(x+rw)/w],[0,0,1,1,.5,0])*np.clip((h-yy)/16,0,1)
    B=b.astype(np.uint8);d=np.abs(b-np.dstack([cv2.medianBlur(B[...,q],121) for q in range(3)]).astype(np.float32)).max(2);m=(d>16).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)))
    k,lb,st,_=cv2.connectedComponentsWithStats(m);m=np.isin(lb,[q for q in range(1,k) if 20<st[q,4] and st[q,3]<.75*h and st[q,1]>12 and st[q,1]+st[q,3]<h-8]).astype(np.uint8) # letras e símbolos ficam como no card
    C,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(m,C,-1,1,-1)
    m=cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7))).astype(np.float32),(0,0),2);e=e*(1-np.clip(m*1.2,0,1))
    c[8:268,8:1108]=np.clip(b*(1+(1.25*L-.55)*e)[...,None],0,255);cv2.imwrite(f'cf2/{n}_f.png',c.astype(np.uint8))
for n in [*K,'truman','alq']:cv2.imwrite(f'arvore/c-{n}.jpg',cv2.resize(cv2.imread(f'cf2/{n}_f.png'),(744,1360),interpolation=cv2.INTER_AREA),[1,90])
