import sys,cv2,numpy as np,torch
sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos');import tira_etiquetas as T
torch.set_num_threads(2);M=torch.jit.load('lama/big-lama.pt',map_location='cpu').eval();Z=dict(np.load('e/3b.npz'));R=T.trechos(3,'e/3b.npz')[1:2]
_,_,x0,y0,x1,y1,_=T.E[3][1];A,B=1600,1776;X,Y,S=560,96,288;P={}
mx0,mx1,my0,my1=648,728,184,264
def one(i,f):
    q=f.copy()
    for a,b,fn in R:q=fn(i,q)
    c=q[Y:Y+S,X:X+S];m=np.zeros((S,S),np.float32);m[my0-Y:my1-Y,mx0-X:mx1-X]=1;m=cv2.GaussianBlur(m,(0,0),2)>.3;m=m.astype(np.float32)
    t=torch.from_numpy(c[...,::-1].copy()).permute(2,0,1)[None].float()/255
    with torch.inference_mode():o=M(t,torch.from_numpy(m)[None,None])[0].permute(1,2,0).numpy()[...,::-1]*255
    return q,o
F=dict(T.quadros('w/3.mp4',A,B+1));K=list(range(A,B+1,2))+([B] if (B-A)%2 else [])
for i in K:
    q,o=one(i,F[i]);P[i]=o
al=np.zeros((S,S),np.float32);al[my0-Y:my1-Y,mx0-X:mx1-X]=1;al=np.clip(cv2.GaussianBlur(al,(0,0),2.5)*1.0,0,1)[...,None]
N={}
for i in range(A,B+1):
    q=F[i].copy()
    for a,b,fn in R:q=fn(i,q)
    js=[j for j in (i-3,i-2,i-1,i,i+1,i+2,i+3) if j in P];w=[1/(1+abs(j-i)) for j in js];o=sum(P[j]*v for j,v in zip(js,w))/sum(w);t=min(1,(i-A)/8,(B-i)/10);g=q.astype(np.float32);r=g[Y:Y+S,X:X+S];r[:]=r*(1-al*t)+o*al*t
    N[i]=np.clip(g+.5,0,255).astype(np.uint8)[y0-12:y1+12,x0-12:x1+12]
for i in N:Z[f'1_{i}']=N[i]
np.savez('e/3c.npz',**Z)
