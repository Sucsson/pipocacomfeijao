import cv2,numpy as np
exec(open('faixa_familia.py').read().split("for n in A:faixa(n)")[0])
t=(.70,.55);l=(.76,.70)
A.update(reality=(T+'truman/arte/camera.png',.5,.335,.95,*l),contest=(T+'truman/arte/camera.png',.5,.335,.95,*l),coh=(T+'video3/arte/10-casa.jpg',.5,.62,.9,*l),berb=(T+'video4/arte/5-contrabaixo.jpg',.5,.3,.95,*t),vidas=(T+'video5/arte/quarto_cao.png',.52,.69,.95,*l),mega=(T+'video5/arte/quarto_cao.png',.52,.69,.95,*t),tokyo=('arvore/f6.jpg',.5,.4,.95,.62,.42),ela=(T+'video7/arte/06_conta_desce.png',.55,.125,1.0,*t),pb=(T+'video8/img/10-capa.jpg',.5,.55,1.0,*l))
for n in('reality','contest','coh','berb','vidas','mega','tokyo','ela','metro','pb','estranho'):faixa(n)
for n,P,py in(('truman',T+'truman/arte/camera.png',.34),('alq',T+'video2/img/6-trem-dorama.jpg',.5)):
    c=cv2.imread(f'cf2/{n}.png').astype(np.float32);b=c[8:268,8:1108];h,w=b.shape[:2];I=cv2.imread(P);R=cv2.resize(I,None,fx=w/I.shape[1],fy=w/I.shape[1],interpolation=cv2.INTER_AREA);y=int(py*R.shape[0]-h/2);L=cv2.cvtColor(R[y:y+h],cv2.COLOR_BGR2GRAY).astype(np.float32)/255;L=np.clip((L-.05)/.6,0,1)
    xx=np.linspace(0,1,w)[None];yy=np.arange(h)[:,None];e=np.interp(xx,[0,.45,.62,.74,1],[0,0,.6,1,1])*np.clip((h-yy)/16,0,1)
    c[8:268,8:1108]=np.clip(b*(1+(1.15*L-.42)*.62*e)[...,None],0,255);cv2.imwrite(f'cf2/{n}_f.png',c.astype(np.uint8))
for n in('reality','contest','coh','berb','vidas','mega','tokyo','ela','metro','pb','estranho','truman','alq'):cv2.imwrite(f'arvore/c-{n}.jpg',cv2.resize(cv2.imread(f'cf2/{n}_f.png'),(744,1360),interpolation=cv2.INTER_AREA),[1,90])
