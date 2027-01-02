import cv2,numpy as np,runpy
s=open('faixa_familia.py').read().split("for n in A:faixa(n)")[0];exec(s)
P=T+'video9/img/12.jpg'
A.update(exper=(P,.62,.205,.95,.72,.72),expe=(P,.62,.205,.95,.72,.72),zelig=(P,.62,.205,.95,.72,.72),onda=(P,.62,.205,.95,.72,.72))
for n in('toni','onda','exper','zelig','expe'):faixa(n)
c=cv2.imread('cf2/sound.png').astype(np.float32);b=c[8:268,8:1108];h,w=b.shape[:2];I=cv2.imread(P);R=cv2.resize(I,None,fx=w/I.shape[1],fy=w/I.shape[1],interpolation=cv2.INTER_AREA);t=int(.205*R.shape[0]-h/2);L=cv2.cvtColor(R[t:t+h],cv2.COLOR_BGR2GRAY).astype(np.float32)/255;L=np.clip((L-.05)/.6,0,1)
xx=np.linspace(0,1,w)[None];yy=np.arange(h)[:,None];e=np.interp(xx,[0,.52,.64,.74,1],[0,0,.55,1,1])*np.clip((h-yy)/16,0,1)
c[8:268,8:1108]=np.clip(b*(1+(1.15*L-.42)*.62*e)[...,None],0,255);cv2.imwrite('cf2/sound_f.png',c.astype(np.uint8))
for n in('toni','onda','exper','zelig','expe','sound'):cv2.imwrite(f'arvore/c-{n}.jpg',cv2.resize(cv2.imread(f'cf2/{n}_f.png'),(744,1360),interpolation=cv2.INTER_AREA),[1,90])
