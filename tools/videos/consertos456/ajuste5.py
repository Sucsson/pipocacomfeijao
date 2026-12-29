"""Vídeo 5 (29/12/2026): vinheta igual à capa, legenda "E VOCÊ," até a pergunta entrar, som sem vazios."""
import sys;sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos')
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from remenda_trecho import remenda
R='/home/claude/pipocacomfeijao/'
CINE=cv2.imread(R+'tools/videos/assets/sala_cinema_base.png').astype(np.float32);CAPA=cv2.imread('pc/n3/capa-video-5.png').astype(np.float32)
def zona(*b):
    m=np.zeros((1920,1080),np.float32)
    for x0,x1,y0,y1 in b:m[y0:y1,x0:x1]=1
    return m
D=CAPA-CINE;D0=D*zona((150,930,112,168))[...,None];D1=D*zona((225,860,1040,1150))[...,None];D2=D*zona((150,930,1150,1330))[...,None]
Z=cv2.GaussianBlur(zona((140,940,106,174),(110,970,1034,1336)),(0,0),4)[...,None]
def Q(i):
    c=cv2.VideoCapture('q5.mp4');c.set(1,i);return c.read()[1].astype(np.float32)
OLD=(Q(480)+Q(490)+Q(500))/3
sm=lambda x:(lambda v:v*v*(3-2*v))(np.clip(x,0,1));eo=lambda x:1-(1-np.clip(x,0,1))**3
T0=417.35/30
def novo(t):
    e=eo((t-T0-.7)/.45);e2=eo((t-T0-1.05)/.4);d=int(round(20*(1-e)));A=np.roll(D1,d,0) if d else D1
    return CINE+D0+A*e+D2*e2
hp=lambda q:q-cv2.GaussianBlur(q,(0,0),14)
_o=hp((OLD-CINE)*zona((140,940,1040,1230))[...,None]);_rg=slice(1040,1230)
def vinheta(i,f):
    F=f.astype(np.float32);t=i/30
    if i<426:
        a=float(sm((t-T0)/.25));O=CINE*0;hd=zona((140,940,106,174));hd=cv2.GaussianBlur(hd,(0,0),4)[...,None]
        return np.clip(F+a*(CINE+D0-OLD)*hd+.5,0,255).astype(np.uint8)
    if i<510:return np.clip(F*(1-Z)+novo(t)*Z+.5,0,255).astype(np.uint8)
    h=hp(F)[_rg];w=float(np.clip((h*_o[_rg]).sum()/(_o[_rg]**2).sum(),0,1))
    G=F-w*(OLD-CINE)*Z                               # tira o letreiro antigo (inclusive o resto que o compressor deixou na cena seguinte)
    if i<517:G=G+w*(novo(t)-CINE)*Z
    L.append((i,round(w,3)));return np.clip(G+.5,0,255).astype(np.uint8)
L=[]
FT=ImageFont.truetype(R+'public/fonts/barlow-condensed-latin-800-normal.woff2',82)
def voce(i,f):
    im=Image.fromarray(f[1580:1720,:,::-1].copy());d=ImageDraw.Draw(im);x=(1080-d.textlength('E VOCÊ,',font=FT))/2;k=min(1,max(0,(4189-i)/4))
    ov=Image.new('RGBA',im.size,(0,0,0,0));o=ImageDraw.Draw(ov)
    for w,c in (('E',(255,250,240)),('VOCÊ,',(240,196,60))):
        o.text((x+3,20+4),w,font=FT,fill=(0,0,0,int(255*k)));o.text((x,20),w,font=FT,fill=c+(int(255*k),));x+=d.textlength(w+' ',font=FT)
    im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB');g=f.copy();g[1580:1720]=np.array(im)[:,:,::-1];return g
if 0:
    c=cv2.VideoCapture('q5.mp4')
    def g(i,fn):c.set(1,i);return cv2.resize(fn(i,c.read()[1]),(300,533),interpolation=3)
    a=np.hstack([g(i,vinheta) for i in (421,430,441,446,451,456,480,512,514,517,530)])
    c.set(1,4155);b=[]
    for i in range(4155,4166):b.append(cv2.resize(c.read()[1],(300,533),interpolation=3))
    cv2.imwrite('f/n5.png',np.vstack([a,np.hstack(b)]));print(L)
    print([i for i in range(4155,4195)][:1])
    c.set(1,4150);p=None
    for i in range(4150,4195):
        f=c.read()[1][1600:1700];print(i,int((f.min(2)>150).sum()),int(((f[...,2]>200)&(f[...,0]<110)).sum()),end=' | ')
    for i in (518,540,560,600,640,700):
        c.set(1,i);vinheta(i,c.read()[1])
    print(L)
FP=R+'public/fonts/fraunces-latin-opsz-normal.woff2'
def fraunces():
    f=ImageFont.truetype(FP,82);f.set_variation_by_axes([82,700]);return f
CORTE=None
def amarelo(i,f):          # "você" e "empurraria" passam do creme para o amarelo de "qual ficha"
    if i>=CORTE:return f
    F=f.astype(np.float32);a=np.clip((F[...,0]-34)/(207-34),0,1)*AM;g=np.clip(F+a[...,None]*np.float32([60-207,196-231,240-243])+.5,0,255)
    return g.astype(np.uint8)
def caixas():
    f=fraunces();d=ImageDraw.Draw(Image.new('L',(8,8)));m=np.zeros((1920,1080),np.float32);o=[]
    for ln,w,y in (('qual ficha você','qual ficha ',508),('empurraria pra mesa?','',612)):
        x=540-d.textlength(ln,font=f)/2;a=x+d.textlength(w,font=f);b=a+d.textlength('você' if w else 'empurraria',font=f);o.append((round(a),round(b)));m[y:y+128 if not w else y+104,int(a-6):int(b+7)]=1
    return m,o
AM,_cx=caixas()
c_=cv2.VideoCapture('q5.mp4');c_.set(1,4400);_p=None
for i in range(4400,4500):
    g_=c_.read()[1]
    if _p is not None and np.abs(g_[280:760].astype(int)-_p[280:760]).mean()>12:CORTE=i;break
    _p=g_
if len(sys.argv)>1:
    import subprocess
    def fala(i,f):
        if i>=4165:return voce(i,f)
        im=Image.fromarray(f[1580:1720,:,::-1].copy());d=ImageDraw.Draw(im);x=(1080-d.textlength('E VOCÊ,',font=FT))/2
        for w,c in (('E',(240,196,60)),('VOCÊ,',(150,140,130))):
            d.text((x+3,24),w,font=FT,fill=(0,0,0));d.text((x,20),w,font=FT,fill=c);x+=d.textlength(w+' ',font=FT)
        g=f.copy();g[1580:1720]=np.array(im)[:,:,::-1];return g
    remenda('q5.mp4','s5v.mp4',[(418,540,vinheta),(4162,4189,fala),(4240,CORTE,amarelo)],teto=32_900_000)
    subprocess.run('ffmpeg -v error -y -i s5v.mp4 -i b5.m4a -map 0:v -map 1:a -c copy -movflags +faststart -video_track_timescale 15360 s5.mp4',shell=True,check=True)
