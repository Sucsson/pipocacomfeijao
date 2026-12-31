# Vídeo 9 · os dois cartões do teste das linhas, encaixados na parede da ilustração 3 -> img/03-linhas.jpg (pedido do André, 31/12/2026).
# A medida precisa ser exata (a do meio é IGUAL à primeira), por isso não vem do ChatGPT. Papel e tinta recebem a luz e a textura da própria parede.
import os,cv2,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); S=2; R=np.random.default_rng(9)
REF,OPC=(286,202,366,382),(404,202,632,382)            # cartões, na escala de 941 px de largura
BASE=364; L=dict(ref=(326,118),esq=(446,78),meio=(518,118),dir=(590,146))      # linha: centro x e comprimento
def faz():
    im=cv2.imread(AQ+'/img/03.jpg'); k=im.shape[1]/941; h,w=im.shape[:2]; f=im.astype(np.float32)
    a=int(420*k); reg=f[:a]; g=reg.mean(2); claro=cv2.GaussianBlur(g,(0,0),40); tex=np.clip(g/(cv2.GaussianBlur(g,(0,0),5)+1),.8,1.2)
    luz=np.clip(claro/np.percentile(claro[int(200*k):int(380*k),int(290*k):int(620*k)],70),.62,1.12)
    out=reg.copy()
    def poly(pts,big=4):
        m=np.zeros((a*big//2,w*big//2),np.uint8); cv2.fillPoly(m,[np.round(np.array(pts)*big/2).astype(np.int32)],255,cv2.LINE_AA); return cv2.resize(m,(w,a),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    def borda(p,q,n,amp): t=np.linspace(0,1,n)[:,None]; j=np.convolve(R.normal(0,1,n+8),np.ones(9)/9,'valid')[:n]*amp; d=(np.array(q)-p)/np.linalg.norm(np.array(q)-np.array(p)); return np.array(p)*(1-t)+np.array(q)*t+j[:,None]*np.array([-d[1],d[0]])
    def quad(x0,y0,x1,y1,amp=1.2,g_=0.):
        c=np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)*k; o=c.mean(0); s,cs=np.sin(g_),np.cos(g_); c=(c-o)@np.array([[cs,s],[-s,cs]])+o
        return np.vstack([borda(c[i],c[(i+1)%4],40,amp) for i in range(4)])
    for (x0,y0,x1,y1) in (REF,OPC):
        sh=cv2.GaussianBlur(poly(quad(x0+4,y0+6,x1+5,y1+8,0)),(0,0),9)[...,None]; out*=1-.55*sh
        m=poly(quad(x0-1.6,y0-1.6,x1+1.6,y1+1.6,2.2))[...,None]; out=out*(1-m)+np.float32((14,18,26))*m      # contorno de nanquim
        m=poly(quad(x0,y0,x1,y1))[...,None]; pap=np.float32((150,200,226))*(luz*tex)[...,None]; out=out*(1-m)+pap*m
        for px in ((x0+x1)/2,) if x1-x0<120 else (x0+22,x1-22):                                    # tachinha
            for r,c in ((4.6,(14,18,26)),(3.4,(52,70,92)),(1.3,(150,180,205))): cv2.circle(out,(int((px-(r<2)*.9)*k),int((y0+9-(r<2)*.9)*k)),int(r*k),c,-1,cv2.LINE_AA)
    for x,c in L.values():
        m=poly(quad(x-3.6,BASE-c,x+3.6,BASE,1.0))[...,None]; out=out*(1-m*.96)+np.float32((22,20,24))*tex[...,None]*m*.96
    f[:a]=out; cv2.imwrite(AQ+'/img/03-linhas.jpg',np.clip(f,0,255).astype(np.uint8),[1,93])
if __name__=='__main__': faz()
