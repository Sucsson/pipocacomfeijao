import sys,cv2,numpy as np,torch
sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos');import tira_etiquetas as T
torch.set_num_threads(2);M=torch.jit.load('lama/big-lama.pt',map_location='cpu').eval();D=dict(np.load('e/3d.npz'));F3=np.load('e/3f.npz')
_,_,x0,y0,x1,y1,_=T.E[3][1];R=T.trechos(3,'e/3d.npz')[1][2]
gx0,gy0=x0-12,y0-12;h,w=y1-y0+24,x1-x0+24;P={};L={}
FR={i:f.copy() for i,f in T.quadros('w/3.mp4',1770,1862)}
for i,f in FR.items(): L[i]=R(i,f.copy())[gy0:gy0+h,gx0:gx0+w].astype(np.float32)
X,Y,S=512,88,320
for i in range(1796,1858):
    g=F3[f'1_{i}'].astype(np.float32);q=FR[i].copy();q[gy0+3:gy0+h-3,gx0+3:gx0+w-3]=g[3:-3,3:-3]
    # halo do contorno: suaviza só o traço claro
    c=q[Y:Y+S,X:X+S];m=np.zeros((S,S),np.float32);xe=668 if i<1836 else int(668-(i-1836)*3.5);m[y0-9-Y:y1+9-Y,xe-X:x1+9-X]=1
    with torch.inference_mode(): o=M(torch.from_numpy(c[...,::-1].copy()).permute(2,0,1)[None].float()/255,torch.from_numpy(m)[None,None])[0].permute(1,2,0).numpy()[...,::-1]*255
    q[Y:Y+S,X:X+S]=np.clip(o,0,255);P[i]=q[gy0:gy0+h,gx0:gx0+w].astype(np.float32)
sm=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
for i in range(1770,1858):
    g=F3[f'1_{i}'].astype(np.float32)
    if i in P: g=g+(P[i]-g)*sm((i-1796)/8)
    t=sm((i-1770)/8)*(1-sm((i-1846)/11));D[f'1_{i}']=np.clip(L[i]*(1-t)+g*t+.5,0,255).astype(np.uint8)
np.savez('e/3g.npz',**D)
