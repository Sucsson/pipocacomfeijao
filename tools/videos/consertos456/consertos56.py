"""Consertos dos vídeos 5 e 6 (28/12/2026): luz que passa uma vez pelos três retratos; visor da filmadora acima da legenda, só com REC."""
import sys;sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos')
import cv2,numpy as np
from remenda_trecho import remenda
sm=lambda x:(lambda v:v*v*(3-2*v))(np.clip(x,0,1))
_c=cv2.VideoCapture('p5.mp4');_c.set(1,325);PL=_c.read()[1].astype(np.float32)      # os três acesos, parados
_c.set(1,348)
def _q(i):
    c=cv2.VideoCapture('p5.mp4');c.set(1,i);return c.read()[1].astype(np.float32)
# máscara: retratos menos as fichas
MK=np.zeros((1920,1080),np.float32)
for x in (0,364,728):MK[200:1450,x:x+352]=1
_ch=np.zeros((1920,1080),np.uint8)
for k in range(3):cv2.circle(_ch,(540+(k-1)*150,1400),100,1,-1)
_vis=np.zeros((1920,1080),np.uint8)
for i in (331,346,372,414):           # onde não escurece = ficha
    _vis|=((_q(i).sum(2)<.6*PL.sum(2))).astype(np.uint8)
_ch=((_ch>0)&(cv2.morphologyEx(_vis,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))==0)).astype(np.uint8)
_g=cv2.morphologyEx(_ch,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8));MK[_g>0]=0;MK=cv2.GaussianBlur(MK,(0,0),.8)
MK[:200]=0;MK[1452:]=0
A0,A1=329,418;X=np.arange(1080,dtype=np.float32)
def ganho(i):
    t=(i-A0)/30;esc=sm(t/.45);piso=1-.64*esc+.26*sm((t-2.05)/.6)
    xc=-230+(t-.25)*850;f=np.exp(-((X-xc)/185)**2)*esc
    return (piso+(1-piso)*f)[None,:,None]
OLD=None
def luz(i,f):
    global OLD
    F=f.astype(np.float32);m=MK[...,None]
    if i<A1:return np.clip(F*(1-m)+PL*ganho(i)*m+.5,0,255).astype(np.uint8)
    if OLD is None:OLD=_q(417)
    a=float(sm((i-417.35)/7.5));w=1-a          # fusão para a sala de cinema: só troca o quadro que está saindo
    return np.clip(F+w*(PL*ganho(417)-OLD)*m+.5,0,255).astype(np.uint8)
# ---- vídeo 6
SOBE=188
M6=np.zeros((1920,1080),np.uint8);C6=np.zeros_like(M6)
def cantos(M,y1,e):
    for x,dx in ((70,1),(1010,-1)):cv2.line(M,(x,y1),(x+dx*70,y1),1,e);cv2.line(M,(x,y1),(x,y1-70),1,e)
cantos(C6,1450,9);C6[1390:1432,742:902]=1
M6[:]=C6;M6[280:314,862:952]=1;C6[:1378]=0;M6[1300:1378]=0
def limpa(f,chiado=False):
    g=f.copy()
    for y0,y1,x0,x1 in ((1360,1470,50,160),(1360,1470,925,1030),(1375,1445,730,915),(268,326,850,964)):
        r=f[y0:y1,x0:x1];m=M6[y0:y1,x0:x1];z=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA)
        dy=26 if y0<1000 else 0;vz=f[y0-46:y1-46,x0:x1] if y0<1000 else f[1470:1470+y1-y0,x0:x1]    # grão de um vizinho limpo
        vz=vz.astype(np.float32);gr=vz-cv2.GaussianBlur(vz,(0,0),8 if chiado else 2.2);gr=gr if chiado else np.clip(gr,-14,14)
        q=np.clip(z+gr+.5,0,255).astype(np.uint8);k=m[...,None];g[y0:y1,x0:x1]=r*(1-k)+q*k
    return g
def visor(i,f):
    if i>=934:return f          # o visor já desligou
    g=limpa(f,i>=929).astype(np.float32);D=np.clip(f.astype(np.float32)-g,0,255)*C6[...,None];D[D.max(2)<(5 if i<820 else 60 if i>=929 else 18)]=0
    E=np.zeros_like(D);E[:-SOBE]=D[SOBE:];a=np.clip(E/225.,0,1);g=g*(1-a)+E+a*8
    return np.clip(g+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    if '5' in sys.argv[1]:remenda('p5.mp4','q5.mp4',[(A0,426,luz)])
    if '6' in sys.argv[1]:remenda('p6.mp4','q6.mp4',[(810,940,visor)])
