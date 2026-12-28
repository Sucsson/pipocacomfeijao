import sys;sys.path.insert(0,'/home/claude/pipocacomfeijao/tools/videos');sys.path.insert(0,'/home/claude/v')
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from remenda_trecho import remenda
FT=ImageFont.truetype('/home/claude/pipocacomfeijao/public/fonts/barlow-condensed-latin-800-normal.woff2',82)
def vert(f,x0,x1,y0,y1):       # fecha uma faixa horizontal com o que está logo acima e abaixo
    f=f.astype(np.float32) if f.dtype!=np.float32 else f
    a=f[y0-3:y0,x0:x1].mean(0);b=f[y1:y1+3,x0:x1].mean(0);k=((np.arange(y1-y0)+.5)/(y1-y0))[:,None,None];f[y0:y1,x0:x1]=a*(1-k)+b*k;return f
def horiz(f,x0,x1,y0,y1): return vert(f.transpose(1,0,2).copy(),y0,y1,x0,x1).transpose(1,0,2).copy()
fim=lambda f:np.clip(f+.5,0,255).astype(np.uint8)
# ---- vídeo 5
def rocky(i,f):
    f=vert(f,30,1050,431,446);g=f.copy();f[:]=g;f=vert(f,30,1050,950,960);f=horiz(f,529,552,958,977)
    f=vert(f,0,500,1826,1858);f=horiz(f,512,568,1858,1908);return fim(f)
def _tm(s,sx=0,sy=0,ref='MILIONÁRIO QUE TÊM'):
    im=Image.new('L',(1080,1920));d=ImageDraw.Draw(im);d.text(((1080-d.textlength(ref,font=FT))/2+sx,1290+sy),s,font=FT,fill=255);return np.array(im)
_c=(_tm('MILIONÁRIO QUE TÊM')>20)&(_tm('MILIONÁRIO QUE TEM')<20);_cs=(_tm('MILIONÁRIO QUE TÊM',3,4)>20)&(_tm('MILIONÁRIO QUE TEM',3,4)<20)
_ac=cv2.dilate((_c|_cs).astype(np.uint8),np.ones((5,5),np.uint8));_ac[cv2.dilate((_tm('MILIONÁRIO QUE TEM')>20).astype(np.uint8),np.ones((3,3),np.uint8))>0]=0
_ref=_tm('MILIONÁRIO QUE TÊM')>200
def tem(i,f):
    y=cv2.cvtColor(f,6);ys=slice(1300,1375)
    on=y[ys][_ref[ys]].min() if 0 else np.percentile(y[ys][_ref[ys]],3)
    if on<110:return f
    return cv2.inpaint(f,_ac,4,cv2.INPAINT_TELEA)
# ---- vídeo 4
def porta(i,f):
    b=f[974:978,300:1000].astype(float).mean((0,));v=(f[966:970,300:1000].astype(float).mean(0)+f[981:985,300:1000].astype(float).mean(0))/2
    if np.abs(b-v).mean()<1.2:return f
    f=vert(f,279,1029,970,981);f=horiz(f,618,641,978,997);f=vert(f,277,287,406,421);return fim(f)
_BG=cv2.imread('/home/claude/pipocacomfeijao/tools/videos/assets/fundo_quente_animacoes.png').astype(np.float32)-np.float32([5,2,2])
def teclado(dy,press):
    S=2;im=Image.new('RGBA',(1080*1,1920),(0,0,0,0));d=ImageDraw.Draw(im);x0,y0,kw=100,820-dy,110
    for k in range(8):
        dn=k in press;yy=y0+(14 if dn else 0);d.rounded_rectangle((x0+k*kw,yy,x0+k*kw+kw-8,yy+520),radius=10,fill=(240,196,60,255) if dn else (246,238,224,255))
    for k in (0,1,3,4,5):
        xb=x0+(k+1)*kw-37;d.rounded_rectangle((xb,y0,xb+66,y0+320),radius=8,fill=(20,16,16,255))
    a=np.array(im);return a[...,2::-1].astype(np.float32),(a[...,3:]/255.).astype(np.float32)
_tc={}
def tec(dy,pr):
    if (dy,pr) not in _tc:
        c,a=teclado(dy,pr);_tc[(dy,pr)]=(a*(c-_BG))
    return _tc[(dy,pr)]
TX=['PELA PRIMEIRA VEZ,','SPIELBERG ACHOU QUE','ERA PIADA.','DEPOIS,'];_mk=[]
for s in TX: _mk.append((_tm(s,ref=s)/255.,_tm(s,3,4,ref=s)/255.))
SOBE=64
_ch={};_tl={}
def _cheio(pr):
    if pr not in _ch:_ch[pr]=teclado(SOBE,pr)
    return _ch[pr]
def T_livre(k):
    if k not in _tl:
        g,s_=_mk[k];m=(np.maximum(g,s_)>.01).astype(np.uint8);_tl[k]=1-cv2.dilate(m,np.ones((3,3),np.uint8)).astype(np.float32)
    return _tl[k]
def piano(i,f):
    F=f.astype(np.float32);p=float((F[850:900,130:170].mean()-_BG[850:900,130:170].mean())/(np.float32([224,238,246]).mean()-_BG[850:900,130:170].mean()))
    p=min(1,max(0,p));
    if p<.02:return f
    pr=tuple(k for k,x in ((2,365),(3,460)) if F[1160:1240,x+(0 if k==2 else 10):x+15,0].mean()-_BG[1160:1240,x:x+15,0].mean()<.55*p*(224-_BG[1160:1240,x:x+15,0].mean()))
    # qual legenda está na tela: pela parte de baixo das letras, já fora das teclas
    r=slice(1356,1376);best=max(range(4),key=lambda k:(lambda m,g:g[m>.9].mean()-g[m<.05].mean() if (m>.9).any() else -1)(_mk[k][0][r,60:1020],F[r,60:1020].mean(2)))
    g,s=_mk[best];T=1-(1-g)*(1-s);d=p*(tec(SOBE,pr)-tec(0,pr))
    O=F+(1-T)[...,None]*d
    if p>.97:      # piano parado: redesenha por inteiro (sem sombra do contorno antigo), menos onde há letra
        c,al_=_cheio(pr);le,ld=(F[812:1420,15:85]-_BG[812:1420,15:85]).mean((0,1)),(F[812:1420,1000:1065]-_BG[812:1420,1000:1065]).mean((0,1))
        k=(np.arange(1080)/1080.)[None,:,None];bg=_BG+le*(1-k)+ld*k;S=bg*(1-al_)+c*al_
        z=np.zeros((1920,1080),np.float32);z[812:1400,92:990]=1;z=cv2.GaussianBlur(z,(0,0),3);z[:812]=0;z=z*(T_livre(best))
        O=O*(1-z[...,None])+S*z[...,None]
    return fim(O)
if __name__=='__main__':
    q=sys.argv[1]
    if q=='5':remenda('o5.mp4','p5.mp4',[(2435,2505,rocky),(3610,3665,tem)])
    if q=='4':remenda('o4.mp4','p4.mp4',[(870,1040,porta),(2145,2235,piano)])
    if q=='6':
        import aplica6 as a6
        est={'M':np.eye(2,3,dtype=np.float32)}
        def campo(i,f):
            t=i/30
            try:cc,M=a6.reg(f,est['M'])
            except cv2.error:cc,M=0,est['M']
            M2=M.copy();M2[:,2]+=(np.eye(2)-M[:,:2])@np.array([0,180]);w=cv2.warpAffine(a6.P,M2,(1080,1920),flags=1,borderMode=1);hp=lambda z:z-cv2.GaussianBlur(z,(0,0),5)
            R=(slice(600,1050),slice(20,420));x,y=hp(w)[R],hp(f.astype(np.float32))[R];al=float((x*y).sum()/(x*x).sum())
            est['log'].append((i,round(cc,3),round(al,2)));est['M']=M if cc>.98 else est['M'];return a6.aplica(f,M if cc>.9 else est['M'],min(1,max(0,al)) if al<.93 else 1,t)
        est['log']=[];remenda('o6.mp4','p6.mp4',[(2170,2378,campo)]);print(est['log'][:14],est['log'][-14:])
