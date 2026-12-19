import cv2, numpy as np, math, json, subprocess, os
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
BAR='/home/claude/kit/fontes/BarlowCondensed-ExtraBold.ttf'; BARB='/home/claude/kit/fontes/BarlowCondensed-Bold.ttf'
FRA='/home/claude/kit/fontes/Fraunces-Variable.ttf'; LIME='/home/claude/kit/fontes/cine/Limelight-Regular.ttf'
GOLD=(60,196,240); BG=np.array([14,11,12],np.float32)
def sm(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eo(x): x=min(1,max(0,x)); return 1-(1-x)**3
WD=json.load(open('/home/claude/video2/voz/words_v2.json')); T=lambda i:WD[i][1]; TE=lambda i:WD[i][2]
IMG={k:cv2.imread(f'/home/claude/video2/img/{k}.png') for k in ['carminha','capitao','trex','trex_mata']}
CX={'carminha':0.40,'capitao':0.47,'trex':0.70,'trex_mata':0.62}
def crop(k,ar):
    im=IMG[k]; h,w=im.shape[:2]
    if w/h>ar: cw=int(h*ar); x0=int(min(max(CX[k]*w-cw/2,0),w-cw)); return im[:,x0:x0+cw]
    ch=int(w/ar); return im[:ch]
LBL={'carminha':'CARMINHA · AVENIDA BRASIL','capitao':'CAPITÃO RI · POUSANDO NO AMOR','trex':'T-REX'}
def pill(img,cx,cy,txt,a=1.0,size=40):
    if a<=0: return img
    pim=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)); ov=Image.new('RGBA',pim.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    f=ImageFont.truetype(BAR,size); sp=3; tw=sum(f.getlength(c)+sp for c in txt)-sp; w_=tw+60; x0=cx-w_/2; y0=cy-30
    d.rounded_rectangle((x0,y0,x0+w_,y0+62),radius=10,fill=(240,196,60,int(255*a)))
    for xx in (x0,x0+w_): d.ellipse((xx-11,y0+20,xx+11,y0+42),fill=(0,0,0,0))
    x=x0+30
    for c in txt: d.text((x,y0+9),c,font=f,fill=(25,18,14,int(255*a))); x+=f.getlength(c)+sp
    pim=Image.alpha_composite(pim.convert('RGBA'),ov); return cv2.cvtColor(np.array(pim.convert('RGB')),cv2.COLOR_RGB2BGR)
def tile(fr,k,rect,a=1.0,zoom=1.0,border=True,fade=False):
    x,y,w,h=[int(v) for v in rect]
    if w<4 or h<4 or a<=0: return
    src=crop(k,w/h); sh,sw=src.shape[:2]
    if zoom!=1.0:
        cw,ch=int(sw/zoom),int(sh/zoom); src=src[(sh-ch)//2:(sh-ch)//2+ch,(sw-cw)//2:(sw-cw)//2+cw]
    z=cv2.resize(src,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)
    m=np.zeros((h,w),np.float32); r=24
    cv2.rectangle(m,(r,0),(w-r,h),1,-1); cv2.rectangle(m,(0,r),(w,h-r),1,-1)
    for cx_,cy_ in ((r,r),(w-r,r),(r,h-r),(w-r,h-r)): cv2.circle(m,(cx_,cy_),r,1,-1,cv2.LINE_AA)
    if fade:
        yy=np.arange(h,dtype=np.float32)[:,None]; m=m*np.clip((h-yy)/(h*0.32),0,1)**1.3
    m=(m*a)[...,None]
    X0,Y0,X1,Y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if X1<=X0 or Y1<=Y0: return
    reg=fr[Y0:Y1,X0:X1].astype(np.float32); zz=z[Y0-y:Y1-y,X0-x:X1-x]; mm=m[Y0-y:Y1-y,X0-x:X1-x]
    fr[Y0:Y1,X0:X1]=np.clip(zz*mm+reg*(1-mm),0,255).astype(np.uint8)
    if border and not fade:
        cv2.rectangle(fr,(x,y),(x+w,y+h),tuple(int(c*a) for c in GOLD),2,cv2.LINE_AA)
def lerp(a,b,t): return [p+(q-p)*t for p,q in zip(a,b)]
SINGLE=(90,300,900,1130); TRI=[(40+i*340,560,320,480) for i in range(3)]; FULL=(0,0,1080,1560)
OUTL={'carminha':(-700,560,320,480),'capitao':(1500,560,320,480)}
# legenda: grupos (índices de palavras, texto mostrado)
G=[(0,4,"SABE O QUE A"),(4,5,"CARMINHA,"),(5,8,"O CAPITÃO RI"),(8,12,"E UM T-REX"),(12,15,"TÊM EM COMUM?"),(15,17,"A PRINCÍPIO,"),(17,18,"NADA."),(18,22,"MAS É POR CAUSA"),(22,24,"DESSE CARINHA"),(24,27,"QUE HOJE VOCÊ"),(27,29,"ACOMPANHA SEUS"),(29,31,"DORAMAS PREFERIDOS.")]
def legenda(fr,t):
    cur=None
    for a,b,txt in G:
        if T(a)-0.05<=t<TE(b-1)+0.35: cur=(a,b,txt)
    if not cur: return fr
    a,b,txt=cur; ws=txt.split(); n=b-a
    k=sum(1 for i in range(a,b) if T(i)<=t+0.02); k=max(1,min(len(ws),round(k*len(ws)/n)))
    pim=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(pim); f=ImageFont.truetype(BAR,82)
    tw=d.textlength(txt,font=f); x=(W-tw)/2; y=1600
    for i,wd in enumerate(ws):
        col=(240,196,60) if i==k-1 else ((255,250,240) if i<k else (150,140,130))
        d.text((x+3,y+4),wd,font=f,fill=(0,0,0)); d.text((x,y),wd,font=f,fill=col); x+=d.textlength(wd+' ',font=f)
    return cv2.cvtColor(np.array(pim),cv2.COLOR_RGB2BGR)
tC,tR,tX,tQ,tN,tD,tCar,tEnd=0.0,T(6),T(10),T(12),T(17),T(22),T(23),TE(30)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.55*np.clip(((xx-540)/700)**2+((yy-900)/1200)**2,0,1))[...,None]
def fundo(t):
    b=np.empty((H,W,3),np.float32); b[:]=BG*1.6
    g=np.exp(-(((xx-540)/600)**2+((yy-760)/700)**2))[...,None]
    b+=g*np.array([20,28,70],np.float32)*(0.6+0.2*math.sin(t*1.3))
    return np.clip(b*VIG,0,255).astype(np.uint8)

def selecao(fr,r,u):
    """moldura de seleção de lutador: luzes correndo, cantos e clarão de entrada"""
    x,y,w,h=r; pim=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)).convert('RGBA'); ov=Image.new('RGBA',pim.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    blink=u<0.9 and int(u*12)%2==0
    cor=(255,255,255) if blink else (240,196,60)
    for k in range(4,0,-1): d.rounded_rectangle((x-6*k,y-6*k,x+w+6*k,y+h+6*k),radius=26+6*k,outline=(240,170,50,int(55/k)),width=6)
    d.rounded_rectangle((x-4,y-4,x+w+4,y+h+4),radius=26,outline=cor+(255,),width=8)
    L=90
    for (cx,cy,sx,sy) in ((x-22,y-22,1,1),(x+w+22,y-22,-1,1),(x-22,y+h+22,1,-1),(x+w+22,y+h+22,-1,-1)):
        d.line((cx,cy,cx+sx*L,cy),fill=(200,30,40,255),width=12); d.line((cx,cy,cx,cy+sy*L),fill=(200,30,40,255),width=12)
    per=2*(w+h); n=int(per/46); off=u*7
    for i in range(n):
        p=(i/n)*per; 
        if p<w: px,py=x+p,y-34
        elif p<w+h: px,py=x+w+34,y+(p-w)
        elif p<2*w+h: px,py=x+w-(p-w-h),y+h+34
        else: px,py=x-34,y+h-(p-2*w-h)
        on=(int(i+off)%3)==0
        c=(255,230,120,255) if on else (110,70,30,200); rr=9 if on else 6
        d.ellipse((px-rr,py-rr,px+rr,py+rr),fill=c)
    if u<0.35:
        a=int(200*(1-u/0.35)); d.rounded_rectangle((x,y,x+w,y+h),radius=24,fill=(255,250,235,a))
    sw=(u-0.4)/0.5
    if 0<sw<1:
        cxs=x+sw*(w+400)-200
        d.polygon([(cxs-60,y),(cxs+40,y),(cxs-160,y+h),(cxs-260,y+h)],fill=(255,255,255,70))
    pim=Image.alpha_composite(pim,ov); return cv2.cvtColor(np.array(pim.convert('RGB')),cv2.COLOR_RGB2BGR)

def frame(t):
    fr=fundo(t)
    seq=[('carminha',tC),('capitao',tR),('trex',tX)]
    if t<tQ-0.1:
        cur=None
        for k,ts in seq:
            if t>=ts-0.12: cur=(k,ts)
        if cur:
            k,ts=cur; e=eo((t-ts+0.12)/0.3)
            r=lerp((SINGLE[0]+60,SINGLE[1]+80,SINGLE[2]-120,SINGLE[3]-160),SINGLE,e)
            tile(fr,k,r,a=e,zoom=1.0+0.04*(t-ts))
            fr=pill(fr,540,238,LBL[k],a=e)
    elif t<tD:
        e=eo((t-tQ+0.1)/0.45)
        for i,(k,_) in enumerate(seq):
            ei=eo((t-tQ+0.1-0.07*i)/0.45)
            r=lerp((SINGLE[0]+120*(i-1),SINGLE[1]+200,SINGLE[2]*0.5,SINGLE[3]*0.5),TRI[i],ei)
            if t>tN: # "nada": os três se afastam um pouco
                s=eo((t-tN)/0.35); r=[r[0]+(i-1)*14*s,r[1]+(i-1)*0,r[2],r[3]]
            tile(fr,k,r,a=ei)
        if t>tN:
            s=eo((t-tN)/0.3)
            fr=pill(fr,540,1140,"???",a=1-s,size=50)
        else: fr=pill(fr,540,1140,"???",a=e,size=50)
    else:
        e=eo((t-tD)/0.55)
        tile(fr,'carminha',lerp(TRI[0],OUTL['carminha'],e),a=1-e)
        tile(fr,'capitao',lerp(TRI[2],OUTL['capitao'],e),a=1-e)
        SQ=(60,265,960,1200)
        r=lerp(TRI[1],SQ,e); punch=1+0.05*max(0,1-abs(t-tCar-0.1)/0.25)
        sh=6*math.sin(t*60)*max(0,1-abs(t-tCar-0.05)/0.2)
        tile(fr,'trex_mata',(r[0]+sh,r[1],r[2],r[3]),zoom=(1.0+0.04*max(0,t-tD-0.5)/3)*punch,border=False)
        if e>0.35:
            fr=selecao(fr,[int(v) for v in r],t-tD)
        if e>0.7: fr=pill(fr,540,222,"T-REX",a=eo((e-0.7)/0.3))
    return legenda(fr,t)
if __name__=='__main__':
    if os.environ.get('TESTT'):
        for t in map(float,os.environ['TESTT'].split(',')): cv2.imwrite(f'/tmp/g_{t}.jpg',cv2.resize(frame(t),(270,480)))
        raise SystemExit
    DUR=float(os.environ.get('DUR','10.3'))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','/tmp/gancho.mp4'],stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
