import cv2, numpy as np, math, subprocess, os
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
BAR='/home/claude/kit/fontes/BarlowCondensed-ExtraBold.ttf'; BARB='/home/claude/kit/fontes/BarlowCondensed-Bold.ttf'; FRA='/home/claude/kit/fontes/Fraunces-Variable.ttf'
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def sm(x): x=min(1,max(0,x)); return x*x*(3-2*x)
L=0.0; T0, T1 = 4.43, 5.72
# ---------- fundo: imagem com o @ corrigido ----------
bg=cv2.imread('/home/claude/truman/capa_gpt/bg.png')
m=np.zeros(bg.shape[:2],np.uint8); cv2.rectangle(m,(230,1735),(850,1785),255,-1)
bg=cv2.inpaint(bg,m,9,cv2.INPAINT_TELEA)
pim=Image.fromarray(cv2.cvtColor(bg,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(pim)
f=ImageFont.truetype(BARB,34); s="@PIPOCACOMFEIJAO1"; sp=9; tw=sum(f.getlength(c)+sp for c in s)-sp; x=(W-tw)/2
for c in s: d.text((x,1740),c,font=f,fill=(226,206,170)); x+=f.getlength(c)+sp
d.line(((W-tw)/2-130,1762,(W-tw)/2-40,1762),fill=(170,130,70),width=2); d.line(((W+tw)/2+40,1762,(W+tw)/2+130,1762),fill=(170,130,70),width=2)
bg=cv2.cvtColor(np.array(pim),cv2.COLOR_RGB2BGR)
m2=np.zeros(bg.shape[:2],np.uint8); cv2.rectangle(m2,(180,112),(900,158),255,-1); bg=cv2.inpaint(bg,m2,9,cv2.INPAINT_TELEA)
pim=Image.fromarray(cv2.cvtColor(bg,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(pim)
f=ImageFont.truetype(BARB,34); s_="SESSÃO 002   ·   PIPOCA COM FEIJÃO"; sp=8; tw=sum(f.getlength(c)+sp for c in s_)-sp; x=(W-tw)/2
for c in s_: d.text((x,116),c,font=f,fill=(226,206,170)); x+=f.getlength(c)+sp
bg=cv2.cvtColor(np.array(pim),cv2.COLOR_RGB2BGR).astype(np.float32)
# ---------- tela de projeção ----------
Q=np.float32([(279,398),(1012,316),(1028,1000),(279,1000)])
qm=np.zeros((H,W),np.float32); cv2.fillConvexPoly(qm,Q.astype(np.int32),1.0); qm=cv2.GaussianBlur(qm,(0,0),3)[...,None]
scr_tex=bg.copy()
# ---------- trecho do filme ----------
cap=cv2.VideoCapture('/home/claude/video2/trailers/clips/ombro.mp4'); FR=[]
while True:
    ok,fr_=cap.read()
    if not ok: break
    FR.append(fr_)
CAP=cv2.imread('/home/claude/video2/img/capitao.png')
def clipframe(t):
    n=int(min(len(FR)-1,max(0,t)*30*0.7)); f=FR[n]; return f[:, :]
def fit(src,w,h):
    sh,sw=src.shape[:2]; ar=w/h
    if sw/sh>ar: nw=int(sh*ar); src=src[:,(sw-nw)//2:(sw-nw)//2+nw]
    else: nh=int(sw/ar); src=src[(sh-nh)//2:(sh-nh)//2+nh]
    return src
# ---------- título + picote ----------
tl=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(tl)
def picote(cx,y,txt):
    f=ImageFont.truetype(BAR,38); sp=4; tw=sum(f.getlength(c)+sp for c in txt); w_=tw+90; x0=cx-w_/2
    d.rounded_rectangle((x0,y,x0+w_,y+70),radius=10,fill=(240,196,60,255))
    for xx in (x0,x0+w_): d.ellipse((xx-13,y+22,xx+13,y+48),fill=(0,0,0,0))
    for i in range(int(w_//18)): d.ellipse((x0+22+i*18-2,y+62,x0+22+i*18+2,y+66),fill=(150,110,30,255))
    x=x0+45
    for c in txt: d.text((x,y+12),c,font=f,fill=(25,18,14,255)); x+=f.getlength(c)+sp
picote(540,190,"POR QUÊ?")
fT=ImageFont.truetype(FRA,76); fT.set_variation_by_axes([700]) if hasattr(fT,'set_variation_by_axes') else None
try: fT.set_variation_by_axes([144,700])
except Exception:
    try: fT.set_variation_by_axes([700])
    except Exception: pass
l1="O Brasil trocou a novela"; tw=d.textlength(l1,font=fT)
d.text(((W-tw)/2+3,1023),l1,font=fT,fill=(0,0,0,170)); d.text(((W-tw)/2,1020),l1,font=fT,fill=(255,250,240,255))
fI=ImageFont.truetype('/home/claude/kit/fontes/cine/Limelight-Regular.ttf',86)
l2="Pelo Dorama"; spc=2; tw=sum(fI.getlength(c)+spc for c in l2)-spc; bx=(W-tw)/2
d.rounded_rectangle((bx-30,1108,bx+tw+30,1222),radius=12,fill=(214,40,43,255))
x_=bx
for c in l2: d.text((x_+2,1167),c,font=fI,fill=(90,10,12,200),anchor='lm'); d.text((x_,1165),c,font=fI,fill=(255,250,240,255),anchor='lm'); x_+=fI.getlength(c)+spc
tlA=np.array(tl).astype(np.float32); tl_rgb=tlA[...,[2,1,0]]; tl_a=tlA[...,3:4]/255
# área do título escurecida para leitura
sh=np.zeros((H,W),np.float32); cv2.rectangle(sh,(0,1000),(W,1230),1,-1); sh=cv2.GaussianBlur(sh,(0,0),40)[...,None]*.55
# ---------- vídeo principal e legenda ----------
vid=cv2.VideoCapture('/home/claude/truman/motion16.mp4'); _vc={}
def vframe(t):
    n=int(round(max(0,t)*FPS))
    if n not in _vc:
        vid.set(cv2.CAP_PROP_POS_FRAMES,n); ok,f_=vid.read(); _vc.clear(); _vc[n]=f_
    return _vc[n]
CB0,CB1=1480,1720
def legenda(img,t,k=1.0):
    if t<0: return img
    band=vframe(t)[CB0:CB1].astype(np.float32); lum=band.mean(2,keepdims=True); al=np.clip((lum-95)/60,0,1)*k
    s_=cv2.GaussianBlur(cv2.dilate(al,np.ones((9,9))),(0,0),6)[...,None]*.85
    reg=img[CB0:CB1].astype(np.float32); reg=reg*(1-s_); reg=reg*(1-al)+band*al
    img[CB0:CB1]=np.clip(reg,0,255).astype(np.uint8); return img
FOTO=(0,0,1080,1560)
def projetar(img,src,quad,alpha,flick):
    h_,w_=src.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(w_,0),(w_,h_),(0,h_)]),np.float32(quad))
    wp=cv2.warpPerspective(src,M,(W,H)).astype(np.float32)
    mk=cv2.warpPerspective(np.ones((h_,w_),np.float32),M,(W,H)); mk=cv2.GaussianBlur(mk,(0,0),1.5)[...,None]*alpha
    wp=wp*np.array([0.82,0.93,1.05],np.float32)*flick
    return img*(1-mk)+(wp*0.88+img*0.22)*mk
_y=np.arange(H,dtype=np.float32)[:,None]; _x=np.arange(W,dtype=np.float32)[None,:]
FADE=np.clip((1560-_y)/480,0,1)**1.4*(1-0.55*np.clip(1-_y/260,0,1))*(1-0.45*(np.abs(_x-540)/540)**2.5)
FADE=FADE[...,None].astype(np.float32)
def frameG(g):
    t=g-L
    li=sm(g/0.7)                         # projetor acende
    img=bg*(0.35+0.65*li)
    dim=sm((t-T0)/0.45) if t>T0 else 0  # sala apaga
    img=img*(1-0.93*dim)
    e=sm((t-4.86)/0.62) if t>4.86 else 0
    quad=Q*(1-e)+np.float32([(0,0),(1080,0),(1080,1560),(0,1560)])*e
    a=sm((g-0.25)/0.5); flick=1+0.05*math.sin(g*61)*(1-sm((g-1)/0.5))
    if t<5.38:
        src=fit(clipframe(t+L),int(749+331*e),int(684+876*e))
    else: src=None
    sw_=sm((t-5.38)/0.22) if t>5.38 else 0
    if t>=5.38:
        x1,y1,w1,h1=FOTO; src=vframe(max(t,5.48))[y1:y1+h1,x1:x1+w1]
        if sw_<1: src=cv2.addWeighted(cv2.resize(fit(clipframe(t+L),1080,1560),(1080,1560)),1-sw_,src,sw_,0)
    if a>0: img=projetar(img,src,quad,a,flick)
    if e>0:   # a tela cresce já se dissolvendo no escuro, como as telas cheias do vídeo
        img=img*(1-e*(1-FADE))+np.array([14,12,13],np.float32)*e*(1-FADE)
    # título e picote
    ta=sm((g-0.55)/0.45)*(1-dim)
    if ta>0:
        img=img*(1-sh*ta); img=img*(1-tl_a*ta)+tl_rgb*tl_a*ta
    rv=sm((t-5.46)/0.25) if t>5.46 else 0
    if rv>0: img=img*(1-rv)+vframe(t).astype(np.float32)*rv
    out=np.clip(img,0,255).astype(np.uint8)
    return out
if os.environ.get('TESTT'):
    for g in map(float,os.environ['TESTT'].split(',')): cv2.imwrite(f'/tmp/ag_{g}.jpg',frameG(g))
    raise SystemExit
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','/tmp/cine2.mp4'],stdin=subprocess.PIPE)
for i in range(int(4.4*FPS)): p.stdin.write(frameG(i/FPS).tobytes())
p.stdin.close(); p.wait()
