import cv2,numpy as np
T='/home/claude/pipocacomfeijao/tools/videos/'
A={'toni':(T+'video11/img/14-capa.jpg',.5,.318,.92,.70,.55),'onda':(T+'video9/img/12.jpg',.62,.205,.95,.72,.72),'estranho':(T+'video10/img/13.jpg',.62,.235,1.05,.76,.66),'metro':(T+'video7/arte/06_conta_desce.png',.55,.125,1.0,.69,.54)}
def faixa(n,forca=1.0):
    c=cv2.imread(f'cf2/{n}.png').astype(np.float32);W=1116;H=268;x0,y0=8,8
    b=c[y0:H,x0:W-8].copy();h,w=b.shape[:2];yy,xx=np.mgrid[0:h,0:w];u=(xx/w).ravel();v=(yy/h).ravel();M=np.stack([np.ones_like(u),u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3],1)
    ok=np.ones(h*w,bool);flat=b.reshape(-1,3)
    for _ in range(5):
        i=np.flatnonzero(ok)[::23];k=np.linalg.lstsq(M[i],flat[i],rcond=None)[0];d=np.abs(flat-M@k).max(1);ok=d<7
    bg=(M@k).reshape(h,w,3);m=(np.abs(b-bg).max(2)>9).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)))
    halo=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))).astype(np.float32),(0,0),7)
    f,px,py,z,tx,te=A[n];I=cv2.imread(f);ih,iw=I.shape[:2];g=w/iw*z;R=cv2.resize(I,None,fx=g,fy=g,interpolation=cv2.INTER_AREA);t=int(np.clip(py*R.shape[0]-h/2,0,R.shape[0]-h));R=R[t:t+h];ox=int(tx*w-px*R.shape[1]);K=np.zeros((h,w,3),np.uint8);a0=max(0,ox);a1=min(w,ox+R.shape[1]);K[:,a0:a1]=R[:,a0-ox:a1-ox];al=np.zeros((h,w),np.float32);al[:,a0:a1]=1;al=al*np.clip((xx-a0)/(.12*w),0,1)*np.where(a1<w,np.clip((a1-xx)/(.06*w),0,1),1);R=K
    L=cv2.cvtColor(R,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;L=(L-np.percentile(L,3))/(np.percentile(L,97)-np.percentile(L,3));L=np.clip(L,0,1)
    duo=bg*(.42+1.35*L[...,None]**.95)+np.float32([10,14,18])*L[...,None]
    e=np.interp(xx/w,[0,te-.30,te-.06,te+.05,.80,.87,1],[0,.05,.26,.88,.84,.46,.42])*al*(1-.72*halo)*np.clip((h-yy)/16,0,1);e=e[...,None]
    o=bg*(1-e)+duo*e;mm=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)[...,None];mm=np.maximum(mm,m[...,None]);o=o*(1-mm)+b*mm
    c[y0:H,x0:W-8]=o;cv2.imwrite(f'cf2/{n}_f.png',np.clip(c,0,255).astype(np.uint8))
for n in A:faixa(n)
