import sys;sys.path.insert(0,'/home/claude/xcv')
import cv2,numpy as np
print(cv2.__version__,hasattr(cv2,'xphoto'))
P=cv2.imread('f/P6.png');A=cv2.imread('f/A6.png');Y=150
def shift(img,m):   # preenche por amostras da propria imagem
    out=np.zeros_like(img);lab=cv2.cvtColor(img,cv2.COLOR_BGR2Lab);cv2.xphoto.inpaint(lab,(1-m).astype(np.uint8)*255,out,cv2.xphoto.INPAINT_SHIFTMAP);return cv2.cvtColor(out,cv2.COLOR_Lab2BGR)
def poly(im,pts,w=1):
    m=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(pts)+[0,Y]],1);return m
# ---- tracado dos arames na arte (coordenadas do recorte)
def traca(im,p):
    g=cv2.GaussianBlur(cv2.cvtColor(im,6),(0,0),1.2).astype(np.float32);xs=np.arange(p[0][0],p[-1][0]+1);yy=np.interp(xs,[a for a,_ in p],[b for _,b in p]);o=[]
    for x,y in zip(xs,yy):
        y0=int(y)+Y;c=g[y0-9:y0+10,x]-0;w=np.exp(-(c-c.min())/4)*np.exp(-((np.arange(19)-9)/6.)**2);o.append(y0-9+(w*np.arange(19)).sum()/w.sum())
    o=np.array(o);k=41;pad=np.pad(o,k//2,mode='reflect',reflect_type='odd');return xs,np.convolve(pad,np.ones(k)/k,'valid')
# ---- 1) ceu: tira restos de desenho e pontas soltas
ceu=P.copy();m=np.zeros(P.shape[:2],np.uint8)
for a in ([(318,240),(420,250),(560,280),(700,300),(790,330),(960,372),(1000,395),(990,430),(880,408),(740,372),(600,330),(420,300),(318,285)],[(850,190),(1080,190),(1080,330),(1000,310),(850,300)],[(735,175),(800,195),(800,235),(735,215)]): m|=poly(P,a)
ceu=cv2.inpaint(ceu,m,9,cv2.INPAINT_TELEA);bl=cv2.GaussianBlur(ceu,(0,0),14);z=cv2.GaussianBlur(m.astype(np.float32),(0,0),5)[...,None]
ceu=ceu*(1-z)+bl*z
# textura fina do ceu (de uma area limpa) para nao ficar liso
src=P[Y+20:Y+200,820:1060].astype(np.float32) if 0 else P[Y+300:Y+420,240:560].astype(np.float32);tx=src-cv2.GaussianBlur(src,(0,0),8);tx=np.vstack([np.hstack([tx,tx[:,::-1]]),np.hstack([tx,tx[:,::-1]])[::-1]]);tx=np.tile(tx,(9,2,1))[:1920,:1080]
ceu=np.clip(ceu+tx*z*.8,0,255).astype(np.uint8)
# ---- 2) chao: arte pronta fora do tanque e do capim; dentro, amostras do proprio chao
hs=cv2.cvtColor(A,40);cor=np.zeros(P.shape[:2],np.uint8);cor[Y+845:Y+1115,470:1080]=1
tk=poly(P,[(725,880),(790,865),(850,865),(900,890),(1030,845),(1048,850),(1048,895),(905,935),(905,955),(975,965),(980,1000),(975,1040),(960,1085),(690,1085),(655,1040),(655,1000),(725,960)])
cap=poly(P,[(465,1025),(660,1000),(980,1000),(1080,985),(1080,1125),(465,1125)])
M=((tk|cap)>0).astype(np.uint8);ch=ceu.copy();R=(slice(Y+800,Y+1130),slice(130,1080))
ch[Y+820:Y+1130,440:]=A[Y+820:Y+1130,440:];sub=ch[R].copy();f=shift(sub,M[R]);
zz=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.5)[R][...,None];ch[R]=np.clip(sub*(1-zz)+f*zz,0,255)
# chao a direita: gramado da esquerda repetido (com espelho), sem o arame de baixo
g=np.zeros((195,1080,3),np.float32);w=np.zeros((195,1080,1),np.float32);y0=Y+940
gr=P[y0:y0+195].astype(np.float32).copy();gr[128:195]=P[y0+61:y0+128][::-1].astype(np.float32)
esq=P[y0:y0+195,150:460].astype(np.float32);lum=lambda q:np.convolve(np.pad(np.median(q.mean(2),1),12,mode='edge'),np.ones(25)/25,'valid')
gr*=np.clip(lum(esq)/np.maximum(lum(gr[:,150:460]),1),.4,1.6)[:,None,None]
fl=gr[:,150:460]
for k,(x,sr) in enumerate(((430,fl),(650,fl[:,::-1]),(870,fl))):
    n=min(310,1080-x);rp=np.clip(np.minimum(np.arange(n)/60.,1 if x+310>=1080 else (310-np.arange(n))/60.),0.001,1)[None,:,None];g[:,x:x+n]+=sr[:,:n]*rp;w[:,x:x+n]+=rp
g/=np.maximum(w,1e-6)
# luz geral acompanha a arte (escurece embaixo e nas bordas)
mz=np.zeros((195,1080),np.float32);mz[:,455:]=1;mz=cv2.GaussianBlur(mz,(0,0),8);mz*=np.clip(np.arange(195)/34.,0,1)[:,None]**1.3
ch[y0:y0+195]=np.clip(ch[y0:y0+195]*(1-mz[...,None])+g*mz[...,None],0,255)
# mancha solta na parede
mm=np.zeros(P.shape[:2],np.uint8);mm[Y+868:Y+898,996:1040]=1;ch=cv2.inpaint(ch,mm,7,cv2.INPAINT_TELEA)
# ---- 3) arames: copia so o escuro do arame (razao com o fundo) seguindo o tracado
def razao(im):
    f=im.astype(np.float32);cl=cv2.GaussianBlur(cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((23,23),np.uint8)),(0,0),3).astype(np.float32);return np.clip(f/np.maximum(cl,1),0,1.02)
RP=razao(P)
def copia(dst,sx,sy,dx,dy,x0,x1,off,h=24,esp=False):
    """dst em x0..x1 recebe o arame de origem (tracado sx,sy) deslocado de off"""
    xs=np.arange(x0,x1);yd=np.interp(xs,dx,dy);xo=xs-off;ys=np.interp(xo,sx,sy);mx=np.tile(xo,(2*h+1,1)).astype(np.float32);my=(ys[None]+np.arange(-h,h+1)[:,None]).astype(np.float32);r=cv2.remap(RP,mx,my,1)
    pe=np.clip(np.minimum(xs-x0+1,x1-xs)/6.,0,1)[None,:]*np.clip((h-np.abs(np.arange(-h,h+1)))/6.,0,1)[:,None];r=1-(1-r)*pe[...,None]
    X=np.tile(xs,(2*h+1,1));Yd=yd[None]+np.arange(-h,h+1)[:,None]
    cv=np.ones((dst.shape[0],dst.shape[1],3),np.float32)
    for k,x in enumerate(xs):
        yy=np.arange(max(0,int(yd[k])-h+1),min(dst.shape[0],int(yd[k])+h));pos=yy-yd[k]+h;cv[yy,x]=np.stack([np.interp(pos,np.arange(2*h+1),r[:,k,c]) for c in range(3)],1)
    return np.clip(dst.astype(np.float32)*cv,0,255).astype(np.uint8)
w3=traca(P,[(180,425),(330,452),(470,472),(620,494),(760,519),(900,543),(1000,556),(1075,565)])
w1=traca(A,[(150,40),(400,117),(600,166),(760,205),(900,244),(1000,268),(1075,286)])
w2=traca(A,[(180,212),(290,245),(370,268),(470,290),(560,301),(640,307),(700,318),(760,345),(900,388),(1000,410),(1075,428)])
k=121;q=np.pad(w2[1],k//2,mode='reflect',reflect_type='odd');w2=(w2[0],np.where((w2[0]>420)&(w2[0]<900),np.convolve(q,np.hanning(k)/np.hanning(k).sum(),'valid'),w2[1]))
out=ch
out=copia(out,*w3,*w2,300,665,60);out=copia(out,*w3,*w2,665,1004,-60)
wa=traca(P,[(150,40),(400,117),(600,166),(730,198)]);out=copia(out,*wa,*w1,728,806,380);out=copia(out,*wa,*w1,848,1080,440)
w5=traca(P,[(170,1112),(300,1104),(440,1093)]);bx=np.array([170,440,700,1080]);by=np.array([1112,1093,1073,1052])+Y
RP=razao(P);out=copia(out,*w5,bx,by,425,690,255,20);out=copia(out,*w5,bx,by,690,945,520,20);out=copia(out,*w5,bx,by,945,1080,775,20)
cv2.imwrite('f/Pn6.png',out);cv2.imwrite('f/et1.png',out[Y:Y+1130])
