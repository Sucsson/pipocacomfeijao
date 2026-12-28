import cv2,numpy as np
"""remendo do vídeo 6: base do campo limpa enquanto o desenho não entrou"""
P=cv2.imread('f/P6.png').astype(np.float32);N=cv2.imread('f/Pn6.png').astype(np.float32);A=cv2.imread('f/A6.png').astype(np.float32)
D=N-P;D[:165]=0;D[1275:]=0;D[np.abs(D).max(2)<2]=0;sa=np.abs(cv2.GaussianBlur(D,(0,0),3)).max(2);z=np.clip((sa-1)/3,0,1);D=(N-P)*z[...,None];D[:165]=0;D*=np.clip((1276-np.arange(1920))/50.,0,1)[:,None,None]
ref=None
def g(f):return cv2.cvtColor(f,6)[180:1260].astype(np.float32)
c=cv2.VideoCapture('o6.mp4')
def F(i):c.set(1,i);return c.read()[1]
rf=g(F(2215));msk=np.zeros((1080,1080),np.uint8);msk[400:760,200:1080]=1
def reg(f,M0):
    cc,M=cv2.findTransformECC(rf,g(f),M0.copy(),2,(3,60,1e-6),msk,5);return cc,M
def aplica(f,M,alfa,t):
    M2=M.copy();M2[:,2]+=(np.eye(2)-M[:,:2])@np.array([0,180]);w=lambda im:cv2.warpAffine(im,M2,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=1)
    d,p,a=w(D),w(P),w(A);fl=f.astype(np.float32)
    # quanto do desenho ja entrou em cada ponto
    q=a-p;num=cv2.GaussianBlur(((fl-p)*q).sum(2),(0,0),2.2);den=cv2.GaussianBlur((q*q).sum(2),(0,0),2.2);m=np.clip(num/(den+60),0,1);m=np.clip((m-.12)/.7,0,1)
    conf=np.clip(den/500,0,1);viz=cv2.GaussianBlur(m*conf,(0,0),12)/(cv2.GaussianBlur(conf,(0,0),12)+1e-3);m=m*conf+viz*(1-conf)
    if t<73.3:m[:]=0
    m[950:]*=min(1,max(0,(t*30-2343)/6))      # o tanque só começa a ser desenhado no quadro 2344
    d=d*(1-m)[...,None]*alfa;d[1276:]=0
    return np.clip(fl+d+.5,0,255).astype(np.uint8)
