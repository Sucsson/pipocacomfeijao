"""Vídeo 1: troca o card claro do Reality pelo card no tema escuro (igual ao vídeo 2), acompanhando o movimento do card
(entrada girando, zoom in & out, saída em fusão). Método: diferença transferida — soma-se ao quadro (card escuro − card claro)
deformados para a posição do card em cada quadro, na opacidade estimada; legendas por cima do card ficam preservadas."""
import numpy as np, cv2, subprocess
W,H,FPS=1080,1920,30
SRC,OUT='v41.mp4','v42.mp4'
T0,T1=112.15,117.75
seg0=111.6
a=np.load('seg.npy',mmap_mode='r')
ref=np.ascontiguousarray(a[int((115.5-seg0)*30)]).astype(np.float32)
X0,Y0,X1,Y1=180,252,900,1072
LIGHT=ref[Y0:Y1,X0:X1]; ch,cw=LIGHT.shape[:2]
d=cv2.imread('card/s384.png',cv2.IMREAD_UNCHANGED); ys,xs=np.where(d[:,:,3]>10); d=d[ys.min():ys.max()+1,xs.min():xs.max()+1]
d=cv2.resize(d,(cw,ch),interpolation=cv2.INTER_AREA).astype(np.float32)
DARK=d[:,:,:3]; DA=d[:,:,3:4]/255
# cantos arredondados: onde o card escuro é transparente, mostrar fundo escuro
BGC=np.array([22,18,19],np.float32)
DARKF=DARK*DA+BGC*(1-DA)
SRCQ=np.float32([[0,0],[cw,0],[cw,ch],[0,ch]])
STEADY=np.float32([[X0,Y0],[X1,Y0],[X1,Y1],[X0,Y1]])
def order(p):
    p=p[np.argsort(p[:,1])]; top=p[:2][np.argsort(p[:2,0])]; bot=p[2:][np.argsort(p[2:,0])]
    return np.float32([top[0],top[1],bot[1],bot[0]])
def quad(fr,t):
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)
    if t>=117.45: return STEADY
    thr=150 if t>=112.4 else 70
    m=(g>thr).astype(np.uint8)*255; m[1400:1700]=0 if t<112.65 else m[1400:1700]   # ignora a faixa da legenda na entrada
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    if not cs: return None
    c=max(cs,key=cv2.contourArea)
    if cv2.contourArea(c)<40000: return None
    r=cv2.minAreaRect(c); p=cv2.boxPoints(r).astype(np.float32)
    q=order(p)
    # se o card está cortado pela faixa ignorada (entrada), estima pelo tamanho normal
    return q
def frame(fr,t,prevq):
    q=quad(fr,t)
    if q is None: q=prevq
    if q is None: return fr,None
    # na entrada (faixa da legenda ignorada) o retângulo pode estar truncado: mantém a proporção do card
    if t<112.65:
        w=np.linalg.norm(q[1]-q[0]); h=np.linalg.norm(q[3]-q[0]); hh=w*ch/cw
        if h<hh*0.98:
            u=(q[3]-q[0])/max(h,1); q[3]=q[0]+u*hh; q[2]=q[1]+u*hh
    M=cv2.getPerspectiveTransform(SRCQ,q)
    # refino fino do encaixe (ECC afim, em escala 1/2)
    try:
        g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY).astype(np.float32)
        tmp=cv2.cvtColor(LIGHT.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
        warp=M[:2].astype(np.float32).copy() if abs(M[2,0])+abs(M[2,1])<1e-6 else None
        if warp is not None:
            sc=0.5; S=np.float32([[sc,0,0],[0,sc,0],[0,0,1]])
            tm=cv2.resize(tmp,None,fx=sc,fy=sc); gi=cv2.resize(g,None,fx=sc,fy=sc)
            w0=(S@np.vstack([warp,[0,0,1]])@np.linalg.inv(S))[:2].astype(np.float32)
            _,w1=cv2.findTransformECC(tm,gi,w0,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,60,1e-5),None,3)
            M=(np.linalg.inv(S)@np.vstack([w1,[0,0,1]])@S).astype(np.float64)
    except cv2.error: pass
    lw=cv2.warpPerspective(LIGHT,M,(W,H),flags=cv2.INTER_LINEAR)
    dw=cv2.warpPerspective(DARKF,M,(W,H),flags=cv2.INTER_LINEAR)
    mk=cv2.warpPerspective(np.ones((ch,cw),np.float32),M,(W,H),flags=cv2.INTER_LINEAR)
    mk=cv2.erode(mk,np.ones((3,3),np.uint8))[...,None]
    f=fr.astype(np.float32)
    inside=mk[...,0]>0.99
    bgm=f[inside].mean(0)*0+np.array([22,18,19],np.float32)
    num=((f-bgm)*(lw-bgm)).sum(axis=2)[inside].sum(); den=((lw-bgm)**2).sum(axis=2)[inside].sum()
    al=float(np.clip(num/max(den,1),0,1))
    pred=bgm+al*(lw-bgm)
    res=np.abs(f-pred).max(axis=2)
    keep=np.clip((res-45)/40,0,1)                       # pixels que não são do card (legenda etc.) ficam como estão
    keep[:1260]=0; keep[1410:]=0
    keep=cv2.dilate(keep,np.ones((3,3),np.uint8))[...,None]
    if al>0.9:   # card opaco: troca direta (sem resto do texto antigo)
        rep=dw*al+f*(1-al)
        out=f*(1-mk*(1-keep))+rep*mk*(1-keep)
    else:        # entrada: fundo limpo + card escuro na opacidade estimada (sem resto do card claro)
        out=BGP*(1-mk*al)+dw*mk*al
        out=f*(1-mk)+out*mk
    return np.clip(out,0,255).astype(np.uint8),q
CAP=np.ascontiguousarray(a[int((112.53-seg0)*30)]).copy()
_r=np.ascontiguousarray(a[int((117.3-seg0)*30)]).copy(); _m=np.zeros((H,W),np.uint8); _m[Y0-30:Y1+30,X0-30:X1+30]=255
_m[1090:1240,X0-30:X1+30]=255; _m[1260:1410]=255
BGP=cv2.inpaint(cv2.resize(_r,(W//4,H//4)),cv2.resize(_m,(W//4,H//4)),8,cv2.INPAINT_TELEA)
BGP=cv2.GaussianBlur(cv2.resize(BGP,(W,H),interpolation=cv2.INTER_CUBIC),(31,31),0).astype(np.float32)
cg=cv2.cvtColor(CAP,cv2.COLOR_BGR2GRAY); CM=np.zeros((H,W),np.float32)
CM[1260:1410]=(np.abs(CAP.astype(np.float32)-BGP).max(axis=2)[1260:1410]>14).astype(np.float32)
CM=cv2.dilate(CM,np.ones((7,7),np.uint8)); CM=cv2.GaussianBlur(CM,(5,5),0)[...,None]
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',SRC,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',SRC,
 '-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','23','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
i=0; pq=None
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    t=i/FPS; i+=1
    if T0<=t<=T1:
        fr=np.frombuffer(buf,np.uint8).reshape(H,W,3)
        o,pq=frame(fr,t,pq)
        if t<112.5: o=(o*(1-CM)+CAP*CM).astype(np.uint8)   # legenda limpa por cima do card na entrada
        buf=o.tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok',i)
