from PIL import ImageFilter
import json, re, os, subprocess, math, difflib, glob, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
TXT=open('texto_v13.txt').read(); D=TXT.split()
V='/home/claude/voz1/v15/'
W=json.load(open(V+'words_v15.json')); RESP=json.load(open(V+'respiro.json'))
def nz(t): return re.sub(r'[^\wÀ-ÿ]','',t.lower())
sm=difflib.SequenceMatcher(None,[nz(t) for t in D],[nz(w[0]) for w in W],autojunk=False)
T=[None]*len(D)
for b in sm.get_matching_blocks():
    for k in range(b.size): T[b.a+k]=W[b.b+k][1]
idx=[i for i,t in enumerate(T) if t is not None]
for i in range(len(T)):
    if T[i] is None:
        p=max([j for j in idx if j<i],default=None); q=min([j for j in idx if j>i],default=None)
        T[i]=T[p]+(T[q]-T[p])*(i-p)/(q-p) if p is not None and q is not None else (T[p]+0.3 if p is not None else 0.0)
# energia da narração (10 ms)
x,sr=sf.read('/tmp/v15.wav',dtype='float32'); h=sr//100
DB=20*np.log10(np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)])+1e-9)
def onset(t):  # início real da fala perto de t
    i=int(max(0,t-0.25)*100)
    while i<len(DB)-1 and DB[i]<-38: i+=1
    return i/100
def corte(t):
    """corta dentro da pausa que antecede a frase: ~35% da pausa, nunca em cima da fala"""
    on=onset(t); i=int(on*100)-1; j=i
    while j>0 and DB[j]<-38: j-=1
    pausa=(i-j)/100
    if pausa>=0.12: return (j+1)/100+0.7*pausa
    return on-0.06
ANC=[("Esse homem","capa"),("Todo mundo conhece","domo"),("a vida inteira","bebe"),("Estreou em","logo"),("e todo mundo saiu","fim"),("Só que cinco","mapa"),
("Um comediante","nasubi"),("Levaram ele","quartovazio"),("e deram a","regra"),("uma câmera","camera"),("Não sabia","multidao"),
("Ele passava","mesa"),("quando ganhou ração","racao"),("Ficou assim","estrela"),("Foi levado","estudio"),
("Tudo isso","titulo"),("Repara nas","linha"),("Um ano depois","cameras"),("e em Nova","prontuario"),("Na Itália","peixe"),("Ganhou o Grande","festa"),("Tem muito mais","acervo"),(os.environ.get("PERG_ANC","você toparia"),"pergunta")]
SEQ={"domo":["domo"],"logo":["logo"],"revistas":["revistas"],"multidao":["multidao","tvrest"],"plateia":["plateia"],
"titulo":["titulo"],"bebe":["bebe","passo"],"festa":["grandprix","salao","festa"],"nasubi":["nasubi"],"monitores":["monitores","controle","tvrosto"],"quartovazio":["chegada"],"estrela":["estrela","contador"],"peixe":["peixe","palco"]}
for k in ["capa","mesa","racao","mudanca","tvrosto","grandprix"]: SEQ[k]=[k]
starts=[];pos=0
for frase,k in ANC:
    f=[nz(x) for x in frase.split()]
    for i in range(pos,len(D)):
        if [nz(x) for x in D[i:i+len(f)]]==f: starts.append([corte(T[i]) if starts else 0.0,k,i]); pos=i+1; break
    else: raise SystemExit('âncora '+frase)
for s in starts:
    pass
END=len(x)/sr+0.4
st=[s[0] for s in starts]+[END]
FPS=30; CY0,CY1=1230,1420; XF=0.6
FOTO=(70,250,940,940,24); SALA=(150,300,780,780,0)
SP={k:dict(r=FOTO,z=(1.0,1.08),f=(.5,.5)) for k in ["casa","ntv","camera","casacam","cannes","napoles"]}
SP.update({"salaestudio":dict(r=SALA,z=(1.0,1.12),f=(.5,.5)),"acervo2":dict(r=(60,290,960,800,30),z=(1.35,1.6),f=(.35,.4)),
})
SALAS={"salaestudio"}
keys=set(s[1] for s in starts)
lab={k:cv2.imread(f'planos12/{k}.png') for k in keys}; nl={k:cv2.imread(f'planos12_nl/{k}.png') for k in keys}
lbox={};pbox={}
for k in keys:
    d=cv2.absdiff(lab[k],nl[k]).max(axis=2)
    a=d.copy(); a[260:]=0; ys,xs=np.where(a>8)
    if len(xs): lbox[k]=(xs.min()-14,ys.min()-14,xs.max()+14,ys.max()+16)
    b=d.copy(); b[:260]=0; b[CY0:]=0; ys,xs=np.where(b>8)
    if len(xs): pbox[k]=(xs.min()-4,ys.min()-4,xs.max()+5,ys.max()+6)
# etiquetas: sem redundância (a animação ou a narração já dizem) e com respiro abaixo da marca
for _k in ("regra","cameras","peixe","acervo"): lbox.pop(_k,None)
SHL=28
for _k,(x1_,y1_,x2_,y2_) in list(lbox.items()):
    _l=lab[_k].copy(); _l[y1_:y2_,x1_:x2_]=nl[_k][y1_:y2_,x1_:x2_]
    _l[y1_+SHL:y2_+SHL,x1_:x2_]=lab[_k][y1_:y2_,x1_:x2_]
    _m=cv2.absdiff(lab[_k][y1_:y2_,x1_:x2_],nl[_k][y1_:y2_,x1_:x2_]).max(axis=2)>8
    _bg=nl[_k][y1_+SHL:y2_+SHL,x1_:x2_].copy(); _bg[_m]=lab[_k][y1_:y2_,x1_:x2_][_m]; _l[y1_+SHL:y2_+SHL,x1_:x2_]=_bg
    lab[_k]=_l; lbox[_k]=(x1_,y1_+SHL,x2_,y2_+SHL)
NEED=set(c for k,v in SEQ.items() if k in keys for c in v)
def ler(f):
    c=cv2.VideoCapture(f); fs=[]
    while True:
        ok,y=c.read()
        if not ok: return fs
        fs.append(y)
def junta(nomes):
    fs=ler(f'/home/claude/trailers/clips/{nomes[0]}.mp4'); X=6
    for n in nomes[1:]:
        b=ler(f'/home/claude/trailers/clips/{n}.mp4')
        for q in range(X): a=(q+1)/(X+1); fs[-X+q]=cv2.addWeighted(fs[-X+q],1-a,b[q],a,0)
        fs+=b[X:]
    return [cv2.imencode('.jpg',z,[cv2.IMWRITE_JPEG_QUALITY,94])[1] for z in fs]
SEQF={k:junta(v) for k,v in SEQ.items() if k in keys}
masks={}
def mask(r):
    x,y,w,h,rad=r
    if r not in masks:
        m=np.zeros((h,w),np.uint8); cv2.rectangle(m,(rad,0),(w-rad,h),255,-1); cv2.rectangle(m,(0,rad),(w,h-rad),255,-1)
        for cx,cy in [(rad,rad),(w-rad,rad),(rad,h-rad),(w-rad,h-rad)]:
            if rad: cv2.circle(m,(cx,cy),rad,255,-1,lineType=cv2.LINE_AA)
        masks[r]=(m.astype(np.float32)/255)[...,None]
    return masks[r]
def ease(u): return 0.5-0.5*math.cos(math.pi*min(1,max(0,u)))
FR='/home/claude/kit/fontes/Fraunces-Variable.ttf'; BAR='/home/claude/kit/fontes/BarlowCondensed-ExtraBold.ttf'
INT='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; INTR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'; CJK='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
_fc={}
def font(p,s,w=None):
    k=(p,s,w)
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        if w: f.set_variation_by_axes([min(144,s),w])
        _fc[k]=f
    return _fc[k]
PAPER=(243,231,207); GOLD=(240,196,60); WINE=(165,29,38); NIGHT=(37,34,31)
def pil_on(fr,draw_fn,box=(0,0,1080,1920)):
    x0,y0,x1,y1=box; im=Image.fromarray(cv2.cvtColor(fr[y0:y1,x0:x1],cv2.COLOR_BGR2RGB)); draw_fn(ImageDraw.Draw(im),im)
    fr[y0:y1,x0:x1]=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
def ctext(d,y,txt,f,fill,cx=540):
    w=d.textlength(txt,font=f); d.text((cx-w/2,y),txt,font=f,fill=fill)
# mapa recolorido
mp=cv2.imread('real/mapa.png'); MH,MW=mp.shape[:2]
land=(mp[...,2].astype(int)-mp[...,0].astype(int))>-8
mapc=np.zeros_like(mp); mapc[:]=(16,18,23); mapc[land]=(194,220,233)
edges=cv2.Canny(land.astype(np.uint8)*255,50,150); mapc[edges>0]=(120,150,170)
JX=(139.69+180)/360*MW-95; JY=(90-35.69)/180*MH+12
def anim_mapa(fr,u,t,JX=JX,JY=JY,NOME='TÓQUIO',CX0=0.62,FIM=420):
    x,y,w,h,_=FOTO; e=ease(min(1,u/0.75)); size=MH*(1-e)+FIM*e
    s=size; cx=JX*e+MW*CX0*(1-e); cy=JY*e+MH*0.42*(1-e)
    M=np.float32([[w/s,0,-(cx-s/2)*w/s],[0,h/s,-(cy-s/2)*h/s]])
    z=cv2.warpAffine(mapc,M,(w,h),flags=cv2.INTER_AREA if s>w else cv2.INTER_LINEAR,borderValue=(16,18,23))
    m=mask(FOTO); fr[y:y+h,x:x+w]=(z*m+fr[y:y+h,x:x+w]*(1-m)).astype(np.uint8)
    if u>0.55:
        px=int(x+(JX-(cx-s/2))*w/s); py=int(y+(JY-(cy-s/2))*h/s); ph=(t*1.6)%1
        cv2.circle(fr,(px,py),int(12+50*ph),(60,196,240),3,cv2.LINE_AA); cv2.circle(fr,(px,py),12,(38,29,165),-1,cv2.LINE_AA)
        pil_on(fr,lambda d,im:d.text((px+24,py-34),NOME,font=font(BAR,48),fill=GOLD,stroke_width=4,stroke_fill=(16,13,11)))
def anim_busca(fr,u,t,dur):
    x,y,w,h,_=FOTO; tt=u*dur
    def dr(d,im):
        d.rounded_rectangle((x+60,y+110,x+w-60,y+210),radius=50,fill=(255,250,242))
        d.ellipse((x+95,y+140,x+135,y+180),outline=(120,110,100),width=5); d.line((x+130,y+175,x+148,y+193),fill=(120,110,100),width=5)
        q="Nasubi"; n=min(len(q),int(tt/0.11)); typed=q[:n]
        d.text((x+170,y+132),typed,font=font(INT,52),fill=NIGHT)
        if (tt*2)%1<0.6 and n<len(q)+1: cx=x+170+d.textlength(typed,font=font(INT,52)); d.line((cx+4,y+135,cx+4,y+190),fill=NIGHT,width=4)
        if tt>1.1:
            a=min(1,(tt-1.1)/0.4)
            d.rounded_rectangle((x+60,y+260,x+w-60,y+640),radius=28,fill=(42,35,30))
            d.text((x+100,y+300),"なすび",font=font(CJK,70),fill=PAPER)
            d.text((x+100,y+400),"Nasubi (\"berinjela\")",font=font(INT,46),fill=GOLD)
            d.text((x+100,y+470),"Tomoaki Hamatsu",font=font(INTR,40),fill=PAPER)
            d.text((x+100,y+530),"Comediante japonês · nascido em 1975",font=font(INTR,36),fill=(200,190,175))
    pil_on(fr,dr)
def fmt(n): return f"{n:,}".replace(",",".")
def anim_iene(fr,u,t,dur):
    v=int(round(1_000_000*ease(min(1,u*dur/2.6))/1000)*1000) if u<1 else 1_000_000
    def dr(d,im):
        fy=font('/usr/share/fonts/opentype/inter/Inter-Bold.otf',170); fn=font(FR,200,800); s=fmt(v)
        w1=d.textlength("¥ ",font=fy); w2=d.textlength(s,font=fn); x=540-(w1+w2)/2
        d.text((x,492),"¥",font=fy,fill=GOLD); d.text((x+w1,470),s,font=fn,fill=PAPER)
    pil_on(fr,dr)
def anim_aovivo(fr,u,t,dur):
    v=int(15_000_000*ease(min(1,u*dur/2.6))); v=v//1000*1000
    def dr(d,im):
        ctext(d,520,fmt(v),font(FR,170,800),PAPER)
        d.rounded_rectangle((380,380,700,450),radius=35,fill=(165,29,38))
        if (t*1.5)%1<0.6: d.ellipse((410,400,440,430),fill=(255,250,242))
        d.text((455,388),"AO VIVO",font=font(BAR,50),fill=(255,250,242))
    pil_on(fr,dr)
def anim_cal(fr,u,t,dur):
    m=1+min(14,int(14*ease(min(1,u/0.85))))
    def dr(d,im):
        d.rounded_rectangle((720,1070,990,1160),radius=45,fill=(165,29,38)); d.text((752,1075),f"MÊS {m:02d}",font=font(BAR,72),fill=(255,250,242))
    pil_on(fr,dr)
EV=[("JAN 1998","Nasubi entra no quarto",0.0),("JUN 1998","O Show de Truman estreia",0.33),("SET 1999","Big Brother estreia",0.66)]
def anim_linha(fr,u,t,dur):
    def dr(d,im):
        x0,x1,yl=230,850,720; g=min(1,u/0.9); d.line((x0,yl,x0+(x1-x0)*g,yl),fill=(120,108,96),width=6)
        for i,(dt,tx,th) in enumerate(EV):
            if u>=th:
                a=min(1,(u-th)/0.08); cx=x0+(x1-x0)*i/2
                d.ellipse((cx-18,yl-18,cx+18,yl+18),fill=GOLD if i!=1 else (165,29,38))
                fdt=font(FR,56,800); w=d.textlength(dt,font=fdt); d.text((cx-w/2,yl-120),dt,font=fdt,fill=PAPER)
                for j,l in enumerate(tx.split(' ',2) if len(tx)>16 else [tx]):
                    pass
                words=tx.split(); l1=' '.join(words[:2]); l2=' '.join(words[2:])
                for j,l in enumerate([l1,l2]):
                    fi=font(INT,32); w=d.textlength(l,font=fi); d.text((cx-w/2,yl+44+j*42),l,font=fi,fill=(220,208,190))
    pil_on(fr,dr)

EV=[("JAN 1998","Nasubi entra no quarto",0.0),("JUN 1998","O Show de Truman estreia",0.33),("SET 1999","Big Brother estreia",0.66)]
NX=(4.9+180)/360*MW-95; NY=(90-52.37)/180*MH+12
def anim_mapanl(fr,u,t,dur): anim_mapa(fr,u,t,NX,NY,'HOLANDA',0.5,520)
from casa_bb import camera as camera_bb
_rng=np.random.default_rng(3)
STAT=[(_rng.random((96,96))*255).astype(np.uint8) for _ in range(8)]
def anim_cameras(fr,u,t,dur):
    x,y,w,h,_=FOTO; g=3; pad=22; cw=(w-pad*(g+1))//g; t0=t-u*dur
    for i in range(9):
        r_,c_=divmod(i,3); xx=x+pad+c_*(cw+pad); yy=y+pad+r_*(cw+pad)
        on=min(1,max(0,(t-t0-0.12-0.16*i)/0.2))
        if on<=0:
            cv2.rectangle(fr,(xx,yy),(xx+cw,yy+cw),(24,20,18),-1); continue
        img=camera_bb(i,t,cw)
        fr[yy:yy+cw,xx:xx+cw]=cv2.addWeighted(fr[yy:yy+cw,xx:xx+cw],1-on,img,on,0)
        cv2.rectangle(fr,(xx,yy),(xx+cw,yy+cw),(150,140,130),2,cv2.LINE_AA)
        if int(t*2.2+i*0.37)%2==0: cv2.circle(fr,(xx+22,yy+24),8,(40,40,230),-1,cv2.LINE_AA)
        pil_on(fr,lambda d,im,i=i:d.text((8,4),f"CAM {i+1:02d}",font=font(BAR,26),fill=(240,236,226),stroke_width=2,stroke_fill=(10,10,10)),(xx+30,yy+6,xx+170,yy+46))
def _carimbo(linhas,larg,alt,cor,seed):
    im=Image.new('RGBA',(larg,alt),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((6,6,larg-6,alt-6),radius=22,outline=cor+(255,),width=9)
    d.rounded_rectangle((22,22,larg-22,alt-22),radius=14,outline=cor+(255,),width=3)
    y=40
    for txt,sz in linhas:
        f=font(BAR,sz); w=d.textlength(txt,font=f); d.text(((larg-w)/2,y),txt,font=f,fill=cor+(255,)); y+=int(sz*1.08)
    a=np.array(im); r=np.random.default_rng(seed).random(a.shape[:2])
    a[...,3]=(a[...,3]*np.clip((r*1.6+0.15),0,1)*(cv2.GaussianBlur(np.random.default_rng(seed+1).random(a.shape[:2]).astype(np.float32),(0,0),9)*1.6+0.35).clip(0,1)).astype(np.uint8)
    return cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)
def _pagina():
    x,y,w,h,_=FOTO; im=Image.new('RGB',(w,h),(251,244,228)); d=ImageDraw.Draw(im)
    for k in range(14): d.line((40,120+k*58,w-40,120+k*58),fill=(232,218,195),width=2)
    f=font(BAR,30); d.text((44,40),"VISTOS  ·  VISAS  ·  CARIMBOS DE ENTRADA",font=f,fill=(150,128,105))
    d.text((w-130,h-60),"PÁG. 07",font=font(BAR,28),fill=(150,128,105))
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
PAG=_pagina()
ST1=_carimbo([("JAPÃO",92),("ENTRADA · 1998",44)],470,250,(70,90,130),11)     # carimbo antigo (azul-acinzentado em BGR)
ST2=_carimbo([("HOLANDA",104),("BIG BROTHER",50),("1999",50)],520,330,(165,29,38),12)
def _cola(dst,st,cx,cy,ang,sc,alpha):
    h_,w_=st.shape[:2]; M=cv2.getRotationMatrix2D((w_/2,h_/2),ang,sc); M[0,2]+=cx-w_/2; M[1,2]+=cy-h_/2
    wp=cv2.warpAffine(st,M,(dst.shape[1],dst.shape[0]),borderValue=(0,0,0,0)); al=wp[...,3:4].astype(np.float32)/255*alpha
    dst[:]=(dst*(1-al)+wp[...,:3]*al).astype(np.uint8)
def anim_passaporte(fr,u,t,dur):
    x,y,w,h,_=FOTO; pg=PAG.copy(); tt=u*dur
    _cola(pg,ST1,300,330,9,1.0,0.55)
    ts=0.55; g=min(1,max(0,(tt-ts)/0.22))
    if g>0:
        sc=1.0+0.45*(1-g)**2; _cola(pg,ST2,560,620,-7,sc,min(1,g*1.4))
    if 0<tt-ts-0.22<0.12: pg=cv2.warpAffine(pg,np.float32([[1,0,0],[0,1,4]]),(w,h),borderMode=cv2.BORDER_REPLICATE)
    m_=mask(FOTO); fr[y:y+h,x:x+w]=(pg*m_+fr[y:y+h,x:x+w]*(1-m_)).astype(np.uint8)
def anim_bb(fr,u,t,dur):
    tt=u*dur; d1=dur*0.47
    if tt<d1+0.4:
        a=fr.copy(); anim_passaporte(a,min(1,tt/d1),t,d1)
    if tt>d1-0.01:
        b=fr.copy(); t2=tt-d1; anim_cameras(b,min(1,t2/(dur-d1)),t,dur-d1) if False else anim_cameras(b,t2/max(.1,dur-d1),t,dur-d1)
    if tt<d1: fr[:]=a
    elif tt<d1+0.4: g=ease((tt-d1)/0.4); fr[:]=cv2.addWeighted(a,1-g,b,g,0)
    else: fr[:]=b
from PIL import ImageFilter
def _cena():
    Wc=1880; im=Image.new('RGB',(Wc,Wc),(14,12,12)); d=ImageDraw.Draw(im)
    d.rectangle((0,1180,Wc,1500),fill=(34,30,30))
    for k in range(12): d.line([(0,1190+k*26),(Wc,1190+k*26)],fill=(40,36,36),width=2)
    d.rectangle((0,170,Wc,200),fill=(40,40,44))
    glow=Image.new('L',(Wc,Wc),0); dg=ImageDraw.Draw(glow)
    for x in (180,480,780,1100,1400,1700):
        d.line([(x,200),(x,240)],fill=(50,50,54),width=8); d.rectangle((x-70,240,x+70,320),fill=(250,246,232)); dg.ellipse((x-260,160,x+260,520),fill=110)
    glow=glow.filter(ImageFilter.GaussianBlur(70)); im=Image.composite(Image.new('RGB',(Wc,Wc),(255,240,210)),im,glow.point(lambda v:v*0.45))
    d=ImageDraw.Draw(im)
    d.polygon([(500,520),(560,560),(560,1140),(500,1190)],fill=(150,120,85)); d.polygon([(1380,520),(1320,560),(1320,1140),(1380,1190)],fill=(150,120,85))
    d.polygon([(500,520),(1380,520),(1320,560),(560,560)],fill=(175,145,105)); d.rectangle((500,1140,1380,1190),fill=(120,95,70))
    for x in (230,1650):
        d.line([(x,1180),(x-60,1400)],fill=(20,20,22),width=10); d.line([(x,1180),(x+60,1400)],fill=(20,20,22),width=10); d.line([(x,1180),(x,1400)],fill=(20,20,22),width=10)
        d.rectangle((x-80,1060,x+80,1180),fill=(25,25,28)); d.rectangle((x+80,1095,x+130,1145),fill=(25,25,28))
    for row,(y,r_,n_) in enumerate([(1560,58,12),(1700,70,10),(1860,86,8)]):
        for j in range(n_+1):
            x=(j+ (0.5 if row%2 else 0))*Wc/n_; c=(8+row*2,7+row*2,9+row*2)
            d.ellipse((x-r_,y-r_*2.3,x+r_,y-r_*0.3),fill=c); d.rounded_rectangle((x-r_*1.9,y-r_*0.6,x+r_*1.9,y+r_*2),radius=int(r_),fill=c)
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
CENA=_cena(); FACE=(560,560,1320,1140)
QV=[cv2.imdecode(z,cv2.IMREAD_COLOR) for z in junta(["quartovazio"])]
def anim_estudio(fr,u,t,dur):
    x,y,w,h,_=FOTO; t0=t-u*dur
    sc=CENA.copy(); pq=min(len(QV)-1.001,(t-t0)/max(0.1,dur)*(len(QV)-1)); n=int(pq); fq=pq-n; q=QV[n] if fq<0.05 else cv2.addWeighted(QV[n],1-fq,QV[n+1],fq,0); ch=int(q.shape[1]*580/760); y_=(q.shape[0]-ch)//2
    sc[560:1140,560:1320]=cv2.resize(q[y_:y_+ch],(760,580),interpolation=cv2.INTER_AREA)
    tA=T[WT("estava a plateia")]; tV=T[WT("ao vivo")]
    act=ease(min(1,max(0,(t-tA+0.4)/0.6)))
    for row,(yb,r_,n_) in enumerate([(1560,58,12),(1700,70,10),(1860,86,8)]):
        for j in range(n_+1):
            xb=(j+(0.5 if row%2 else 0))*1880/n_; ph=j*1.7+row*0.9
            bob=act*(10+6*row)*abs(math.sin(t*5.5+ph)); yy=yb-bob
            c=(30+row*8,26+row*7,28+row*7)
            cv2.ellipse(sc,(int(xb),int(yy-r_*1.3)),(int(r_),int(r_)),0,0,360,c,-1,cv2.LINE_AA)
            cv2.rectangle(sc,(int(xb-r_*1.9),int(yy-r_*0.6)),(int(xb+r_*1.9),int(yy+r_*2.2)),c,-1,cv2.LINE_AA)
            cv2.ellipse(sc,(int(xb),int(yy-r_*1.3)),(int(r_),int(r_)),0,200,340,(120,150,190),4,cv2.LINE_AA)
            if act>0 and (j+row)%3==0:   # braços levantados batendo palma
                up=act*(0.6+0.4*abs(math.sin(t*7+ph)))
                for sgn in (-1,1):
                    cv2.line(sc,(int(xb+sgn*r_*1.3),int(yy)),(int(xb+sgn*r_*0.5),int(yy-r_*2.6*up)),c,int(r_*0.45),cv2.LINE_AA)
    av=min(1,max(0,(t-tV+0.1)/0.2))
    if av>0:
        # luz de "no ar" sem escrita: a narração já diz "ao vivo"
        rr=int(46*av); on=(t*2)%1<0.65
        cv2.circle(sc,(940,85),rr+18,(30,22,120),-1,cv2.LINE_AA)
        cv2.circle(sc,(940,85),rr,(70,60,235) if on else (40,30,150),-1,cv2.LINE_AA)
    tp=T[WT("só que montado")]-0.2; g=ease(min(1,max(0,(t-tp)/1.7)))
    pre=ease(min(1,max(0,(t-t0)/max(0.1,tp-t0)))); z0=1880/780*(1+0.16*pre); s=z0+(1-z0)*g; cwid=1880/s
    cx=940; cy=850*(1-g)+940*g
    x0=int(min(max(cx-cwid/2,0),1880-cwid)); y0=int(min(max(cy-cwid/2,0),1880-cwid)); cw_=int(cwid)
    z=cv2.resize(sc[y0:y0+cw_,x0:x0+cw_],(w,h),interpolation=cv2.INTER_AREA)
    m_=mask(FOTO); fr[y:y+h,x:x+w]=(z*m_+fr[y:y+h,x:x+w]*(1-m_)).astype(np.uint8)
_rf=np.random.default_rng(9)
PUB=[(r_,x_,_rf.uniform(-1,1),_rf.uniform(0.15,0.9)) for r_ in range(3) for x_ in np.linspace(40,900,9-r_)]
def anim_fim(fr,u,t,dur):
    x,y,w,h,_=FOTO; tt=u*dur; luz=min(1,max(0,(tt-0.4)/2.2))
    bgc=tuple(int(a+(b-a)*luz) for a,b in zip((14,11,10),(92,70,58)))
    im=Image.new('RGB',(w,h),bgc); d=ImageDraw.Draw(im)
    d.rectangle((90,70,w-90,470),fill=(8,7,7)); d.rectangle((110,90,w-110,450),fill=(26,22,20))
    f=font(FR,150,700); txt="Fim"; tw=d.textlength(txt,font=f); d.text(((w-tw)/2,170),txt,font=f,fill=(243,231,207))
    for k_ in range(int(6*luz)+1): d.ellipse((60+k_*160,20,90+k_*160,50),fill=(255,226,170) if luz>0.05 else (40,34,30))
    for (r_,x_,dx,dl) in sorted(PUB,key=lambda p:p[0]):
        yb=620+r_*120; g=min(1,max(0,(tt-0.6-dl*1.6)/1.4)); e=g*g*(3-2*g)
        xx=x_+dx*160*e; yy=yb-40*min(1,e*2)+120*max(0,e-0.5); c=(20+r_*6,15+r_*5,14+r_*5)
        d.ellipse((xx-34,yy-120,xx+34,yy-52),fill=c); d.rounded_rectangle((xx-62,yy-58,xx+62,yy+90),radius=40,fill=c)
    for r_ in range(3):
        yb=620+r_*120; d.rounded_rectangle((0,yb+10,w,yb+140),radius=20,fill=(60+r_*10,16,22))
    z=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR); m_=mask(FOTO); fr[y:y+h,x:x+w]=(z*m_+fr[y:y+h,x:x+w]*(1-m_)).astype(np.uint8)

def anim_regra(fr,u,t,dur):
    x,y,w,h,_=FOTO; t0=t-u*dur
    tA=T[WT("deram a regra")]+0.75; tM=T[WT("um milhão")]; 
    im=Image.new('RGB',(w,h),(13,11,10)); d=ImageDraw.Draw(im)
    # cartão do regulamento
    g=ease(min(1,(t-t0)/0.5)); cy=int(60*(1-g))
    d.rounded_rectangle((60,70+cy,w-60,h-70+cy),radius=28,fill=(24,20,18),outline=(90,70,30),width=2)
    d.rounded_rectangle((60,70+cy,w-60,190+cy),radius=28,fill=GOLD); d.rectangle((60,160+cy,w-60,190+cy),fill=GOLD)
    for xx in range(86,w-70,26): d.ellipse((xx,186+cy,xx+8,194+cy),fill=(13,11,10))
    f=font(BAR,64); tw=d.textlength("A REGRA",font=f); d.text(((w-tw)/2,96+cy),"A REGRA",font=f,fill=(20,16,14))
    a=min(1,max(0,(t-tA+0.1)/0.35))
    if a>0:
        c=tuple(int(v*a+20*(1-a)) for v in PAPER); f2=font(FR,88,600)
        for i,l in enumerate(["Só sai do quarto","quando ganhar"]):
            tw=d.textlength(l,font=f2); d.text(((w-tw)/2,250+i*106+cy+int(14*(1-a))),l,font=f2,fill=c)
    b=min(1,max(0,(t-tM+0.15)/0.3))
    if b>0:
        v=cnt(t,tM-0.15,0.7,1_000_000); f3=font(FR,150,800); txt="¥ "+fmt(v)
        tw=d.textlength(txt,font=f3); s_=1+0.1*max(0,1-abs(t-(tM+0.6))/0.25)
        f3=font(FR,int(150*s_),800); tw=d.textlength(txt,font=f3)
        d.text(((w-tw)/2,500+cy-int(75*(s_-1))),txt,font=f3,fill=tuple(int(c_*b+13*(1-b)) for c_ in GOLD))
    tS=T[WT("em sorteios de")]; e_=min(1,max(0,(t-tS+0.05)/0.3))
    if e_>0:
        f4=font(BAR,62); l="EM SORTEIOS DE REVISTA"; tw=d.textlength(l,font=f4)
        d.text(((w-tw)/2,720+cy+int(16*(1-e_))),l,font=f4,fill=tuple(int(c_*e_*0.85+13*(1-e_)) for c_ in PAPER))
    z=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR); m_=mask(FOTO); fr[y:y+h,x:x+w]=(z*m_+fr[y:y+h,x:x+w]*(1-m_)).astype(np.uint8)

def anim_apto(fr,u,t,dur):
    x,y,w,h,_=FOTO; t0=t-u*dur
    tL=T[WT("Levaram ele")]; tV=T[WT("apartamento vazio")]; tR=T[WT("tiraram a roupa")]
    im=Image.new('RGB',(w,h),(13,11,10)); d=ImageDraw.Draw(im)
    fi=ease(min(1,(t-t0)/0.5))
    def col(c,k=1.0): return tuple(int(v*fi*k+13*(1-fi)) for v in c)
    d.polygon([(0,0),(w,0),(710,250),(230,250)],fill=col((34,29,26)))
    d.polygon([(0,0),(230,250),(230,600),(0,h)],fill=col((48,40,35)))
    d.polygon([(w,0),(710,250),(710,600),(w,h)],fill=col((44,37,32)))
    d.rectangle((230,250,710,600),fill=col((60,50,43)))
    d.polygon([(230,600),(710,600),(w,h),(0,h)],fill=col((72,58,46)))
    for i in range(1,7):  # tábuas do chão
        xa=230+i*480/7; d.line((xa,600,xa+(xa-470)*1.9,h),fill=col((60,48,38)),width=3)
    d.rectangle((530,300,670,430),fill=col((120,150,190))); d.line((600,300,600,430),fill=col((60,50,43)),width=6); d.line((530,365,670,365),fill=col((60,50,43)),width=6)
    lum=Image.new('L',(w,h),0); ImageDraw.Draw(lum).polygon([(530,430),(670,430),(760,760),(520,760)],fill=60); lum=lum.filter(ImageFilter.GaussianBlur(30))
    im.paste(Image.new('RGB',(w,h),(150,175,210)),(0,0),Image.eval(lum,lambda v:int(v*fi*.6)))
    d=ImageDraw.Draw(im)
    # porta abre, ele entra e anda até o meio do quarto
    op=ease(min(1,max(0,(t-tL+0.2)/0.5))); cl=ease(min(1,max(0,(t-tL-1.6)/0.4)))
    d.rectangle((270,380,360,600),fill=col((20,16,14)))
    dw=int(90*(1-op*(1-cl)))
    d.polygon([(270,380),(270+dw,380+int(12*(1-dw/90))),(270+dw,600-int(12*(1-dw/90))),(270,600)],fill=col((96,74,56)))
    wk=ease(min(1,max(0,(t-tL)/1.6)))
    if t>tL-0.1:
        px=315+(470-315)*wk; py=600+(800-600)*wk; sc=0.55+0.45*wk; bob=6*abs(math.sin(wk*9))*(wk<1)
        ro=1-min(1,max(0,(t-tR)/0.45))
        H_=int(300*sc); hx,hy=px,py-H_-bob
        skin=(150,112,88); d.ellipse((hx-26*sc,hy,hx+26*sc,hy+52*sc),fill=skin)
        tx0,ty0,tx1,ty1=px-42*sc,hy+56*sc,px+42*sc,hy+170*sc
        d.rounded_rectangle((tx0,ty0,tx1,ty1),radius=int(18*sc),fill=skin)
        d.rounded_rectangle((px-38*sc,ty1-6*sc,px+38*sc,py-bob),radius=int(14*sc),fill=skin)
        if ro>0:   # a roupa sai voando para fora do quadro
            off=(1-ro)*260; a_=ro
            sh=tuple(int(c*a_+s_*(1-a_)) for c,s_ in zip((185,40,45),skin)); pa=tuple(int(c*a_+s_*(1-a_)) for c,s_ in zip((40,55,90),skin))
            d.rounded_rectangle((tx0+off,ty0-off*.8,tx1+off,ty1-off*.8),radius=int(18*sc),fill=sh)
            d.rounded_rectangle((px-38*sc-off*.7,ty1-6*sc-off*.5,px+38*sc-off*.7,py-bob-off*.5),radius=int(14*sc),fill=pa)
    a1=min(1,max(0,(t-tV+0.05)/0.3))
    if a1>0:
        f=font(BAR,66); l="APARTAMENTO VAZIO"; tw=d.textlength(l,font=f); yy=90+int(14*(1-a1))
        d.rounded_rectangle(((w-tw)/2-30,yy-8,(w+tw)/2+30,yy+82),radius=41,fill=tuple(int(c*a1+13*(1-a1)) for c in GOLD))
        d.text(((w-tw)/2,yy),l,font=f,fill=(20,16,14))
    a2=min(1,max(0,(t-tR-0.1)/0.25))
    if a2>0:
        sc2=1+0.25*math.sin(a2*math.pi); f=font(BAR,int(54*sc2)); l="✕ SEM ROUPA"; l="SEM ROUPA"; tw=d.textlength(l,font=f)
        cx_,cy_=w/2,200
        d.rounded_rectangle((cx_-tw/2-26,cy_-6,cx_+tw/2+26,cy_+int(66*sc2)),radius=34,fill=tuple(int(c*a2+13*(1-a2)) for c in (190,30,40)))
        d.text((cx_-tw/2,cy_),l,font=f,fill=(255,245,235))
    z=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR); m_=mask(FOTO); fr[y:y+h,x:x+w]=(z*m_+fr[y:y+h,x:x+w]*(1-m_)).astype(np.uint8)
PRON_L=["Paciente acredita que","a própria vida","é um reality."]
def anim_prontuario(fr,u,t,dur):
    x,y,w,h,_=FOTO; t0=t-u*dur
    tP=T[WT("pessoas convencidas")]; tE=T[WT("era um reality")]+0.5; tN=T[WT("o nome do")]+0.35
    im=Image.new('RGB',(w,h),(13,11,10)); d=ImageDraw.Draw(im)
    f=font(BAR,44); l="NOVA YORK · CONSULTÓRIO PSIQUIÁTRICO"; tw=d.textlength(l,font=f); d.text(((w-tw)/2,70),l,font=f,fill=GOLD)
    # fichas de pacientes chegando em pilha
    tp=T[WT("psiquiatras")]
    for i,(ang,dx) in enumerate([(-7,-40),(5,30),(-2,0)]):
        g=ease(min(1,max(0,(t-(tp+0.25*i))/0.5)))
        if g<=0: continue
        card=Image.new('RGBA',(760,720),(0,0,0,0)); cd=ImageDraw.Draw(card)
        cd.rounded_rectangle((0,0,759,719),radius=18,fill=(236,224,198,255))
        cd.rectangle((0,0,759,80),fill=(214,198,165,255)); cd.text((34,18),f"FICHA Nº {1043+i*17}",font=font(BAR,44),fill=(90,70,50,255))
        for yy in range(150,700,72): cd.line((34,yy+62,726,yy+62),fill=(205,190,160,255),width=2)
        if i==2:
            # texto da queixa digitado ao longo da fala
            cd.text((34,104),"QUEIXA:",font=font(BAR,42),fill=(165,29,38,255))
            tot=sum(len(q) for q in PRON_L); k_=int(tot*min(1,max(0,(t-tP)/max(0.3,tE-tP)))); 
            for j,q in enumerate(PRON_L):
                n_=max(0,min(len(q),k_)); k_-=len(q)
                cd.text((34,154+j*72),q[:n_],font=font(FR,58,500),fill=(30,24,20,255))
        card=card.rotate(ang*(1-0.3*g),resample=Image.BICUBIC,expand=True)
        px=(w-card.size[0])//2+dx; py=150+int(600*(1-g))
        im.paste(card,(px,py),card)
    # carimbo
    s=min(1,max(0,(t-tN)/0.18))
    if s>0:
        st_=Image.new('RGBA',(620,200),(0,0,0,0)); sd=ImageDraw.Draw(st_)
        sd.rounded_rectangle((6,6,613,193),radius=16,outline=(190,30,40,235),width=9)
        f5=font(BAR,58); l1="SÍNDROME DE TRUMAN"; tw=sd.textlength(l1,font=f5); sd.text(((620-tw)/2,22),l1,font=f5,fill=(190,30,40,235))
        f6=font(BAR,34); l2="O NOME VEIO DO FILME"; tw=sd.textlength(l2,font=f6); sd.text(((620-tw)/2,112),l2,font=f6,fill=(190,30,40,210))
        sc=1.6-0.6*s; st_=st_.resize((int(620*sc),int(200*sc))).rotate(-8,resample=Image.BICUBIC,expand=True)
        im.paste(st_,((w-st_.size[0])//2,690-st_.size[1]//2),st_)
    z=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR); m_=mask(FOTO); fr[y:y+h,x:x+w]=(z*m_+fr[y:y+h,x:x+w]*(1-m_)).astype(np.uint8)
ANIM={"regra":anim_regra,"prontuario":anim_prontuario,"fim":anim_fim,"estudio":anim_estudio,"cameras":anim_bb,"mapa":anim_mapa,"linha":anim_linha,"acervo":lambda *a: anim_acervo(*a),"pergunta":lambda *a: anim_pergunta(*a)}
DOT=(558,470)  # luz vermelha na imagem 12, coordenadas do quadro 940
def blink(src,t,k):
    if k not in("camera","camera2"): return src
    on=(t%1.0)<0.55
    if not on: 
        z=src.copy(); cv2.circle(z,DOT,9,(30,30,60),-1,cv2.LINE_AA); return z
    g=np.zeros_like(src,np.float32); cv2.circle(g,DOT,38,(40,40,255),-1,cv2.LINE_AA); g=cv2.GaussianBlur(g,(0,0),18)
    return np.clip(src.astype(np.float32)+g*0.9,0,255).astype(np.uint8)

KEY={'VERDADE','HOLLYWOOD','CENÁRIO','JUNHO','JAPÃO','NASUBI','MILHÃO','CÂMERA','NASUBI','DOCUMENTÁRIO','CONTESTANT','15','MILHÕES','SORTEIO','RAÇÃO','MESES','NOVO','PLATEIA','2023','DATAS','EXAGERO','BIG','BROTHER','FILME','REALITY','CANNES','REAL','BIO','24','HORAS'}
CLARO=set()
def cap(k,words,n):
    im=Image.new('RGBA',(1080,CY1-CY0),(0,0,0,0)); d=ImageDraw.Draw(im); claro=k in CLARO
    toks=[w.upper().rstrip(',.:') for w in words]
    for size in (104,94,84,74):
        f=font(BAR,size); sp=f.getlength(' '); wid=sum(f.getlength(t) for t in toks)+sp*(len(toks)-1)
        if wid<=980: break
    x=(1080-wid)/2; y=35
    for i,t in enumerate(toks):
        fal=i<n; key=re.sub(r'[^\wÀ-ÿ]','',t) in KEY
        if claro: col=WINE if (fal and key) else (NIGHT if fal else (190,176,150)); kw={}
        else: col=GOLD if (fal and key) else ((255,250,242) if fal else (120,108,96)); kw=dict(stroke_width=5,stroke_fill=(18,13,11))
        d.text((x,y),t,font=f,fill=col+(255,),**kw); x+=f.getlength(t)+sp
    a=np.array(im); return a[...,[2,1,0]].astype(np.float32),(a[...,3:4].astype(np.float32)/255)

startidx=set(s[2] for s in starts)
claus=[];g=[]
for i,w in enumerate(D):
    g.append(i)
    if re.search(r'[,.:?!]$',w) or (i+1) in startidx: claus.append(g); g=[]
if g: claus.append(g)
grupos=[]
for c in claus:
    n=math.ceil(len(c)/4); base=len(c)//n; extra=len(c)%n; p_=0
    for q in range(n):
        L=base+(1 if q<extra else 0); grupos.append(c[p_:p_+L]); p_+=L
ev=[]
for gr in grupos:
    for kk,i in enumerate(gr): ev.append((T[i],[D[j] for j in gr],kk+1))
ev.sort(key=lambda e:e[0]); evt=[e[0] for e in ev]; cache={}
CAPA_FIM=st[1]
def WT(frase,ini=0):
    f=[nz(v) for v in frase.split()]
    for i in range(ini,len(D)):
        if [nz(v) for v in D[i:i+len(f)]]==f: return i
    raise SystemExit('WT '+frase)
FB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def badge(fr,txt,lab,a,esq=False):
    if a<=0: return
    wl=max(font(FR,56,800).getlength(txt),font(BAR,28).getlength(lab))+52
    x1,y1,x2,y2=(94,282,int(94+max(346,wl)),392) if esq else (int(986-max(346,wl)),282,986,392)
    def dr(d,im):
        ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
        od.rounded_rectangle((0,0,x2-x1,y2-y1),radius=22,fill=(18,13,11,int(215*a)))
        od.text((24,12),lab,font=font(BAR,28),fill=GOLD+(int(255*a),))
        od.text((24,40),txt,font=font(FR,56,800),fill=PAPER+(int(255*a),))
        im.paste(Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB'))
    pil_on(fr,dr,(x1,y1,x2,y2))
def cnt(t,t1,dur,alvo):
    return int(alvo*ease(min(1,max(0,(t-t1)/dur))))
BT={"revistas":T[WT("um milhão de")] ,"multidao":T[WT("15 milhões")],"estrela":(T[WT("Ficou assim")],T[WT("15 meses")])}
def badges(fr,k,t):
    if k=="multidao":
        t1=BT[k]-0.4; a=min(1,max(0,(t-t1)/0.25)); v=cnt(t,t1,1.5,15_000_000)//1000*1000
        badge(fr,fmt(v),"ASSISTINDO POR SEMANA",a)
    elif k=="estrela":
        t1,t2=BT[k]; a=min(1,max(0,(t-t1+0.1)/0.25))*(1 if t<t2+0.9 else max(0,1-(t-t2-0.9)/0.3)); m_=1+int(14*ease(min(1,max(0,(t-t1)/max(0.3,t2+0.3-t1)))))
        badge(fr,f"MÊS {m_:02d}","DENTRO DO QUARTO",a,True)
# acervo: cartas em leque
def rgba_round(p,wid):
    im=Image.open(p).convert('RGBA'); h_=int(im.size[1]*wid/im.size[0]); im=im.resize((wid,h_),Image.LANCZOS)
    mk=Image.new('L',im.size,0); ImageDraw.Draw(mk).rounded_rectangle((0,0,wid-1,h_-1),radius=26,fill=255); im.putalpha(mk)
    return np.array(im)[...,[2,1,0,3]]
def rgba_png(p,wid):
    im=Image.open(p).convert('RGBA'); h_=int(im.size[1]*wid/im.size[0]); return np.array(im.resize((wid,h_),Image.LANCZOS))[...,[2,1,0,3]]
CARDS=[rgba_png('card-reality-li.png',720)]
POSE=[(0,0,-18)]
def cola(fr,cardi,ang,dx,dy,scale,alpha):
    c=CARDS[cardi]; h_,w_=c.shape[:2]; cx,cy=540+dx,680+dy
    M=cv2.getRotationMatrix2D((w_/2,h_/2),ang,scale); M[0,2]+=cx-w_/2; M[1,2]+=cy-h_/2
    wp=cv2.warpAffine(c,M,(1080,1920),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    al=(wp[...,3:4].astype(np.float32)/255)*alpha
    sh=cv2.GaussianBlur(cv2.resize(al,(270,480)),(0,0),6); sh=cv2.resize(sh,(1080,1920))[...,None]
    sh=np.roll(sh,22,axis=0)*0.28
    f=fr.astype(np.float32); f=f*(1-sh)+np.array([40,30,60],np.float32)*sh
    f=f*(1-al)+wp[...,:3].astype(np.float32)*al; fr[:]=f.astype(np.uint8)
LINK_T=None
def anim_acervo(fr,u,t,dur):
    t0=t-u*dur
    for i in range(len(CARDS)):
        ti=t0+0.4+0.42*i; g=min(1,max(0,(t-ti)/0.55))
        if g<=0: continue
        e=1-(1-g)**3; ang,dx,dy=POSE[i]
        cola(fr,i,ang*e+(-20 if i%2 else 20)*(1-e),dx,dy+900*(1-e),0.92+0.08*e,min(1,g*3))
    tl=T[WT("o link tá",len(D)-40)]-0.1; g=min(1,max(0,(t-tl)/0.35))
    if g>0:
        s=1+0.25*math.sin(g*math.pi)*(1-g)+0.03*math.sin(max(0,t-tl-0.35)*7)
        def dr(d,im):
            w_,h_=int(420*s),int(96*s); x_,y_=540-w_//2,1150-h_//2
            d.rounded_rectangle((x_,y_,x_+w_,y_+h_),radius=h_//2,fill=WINE)
            ctext(d,y_+int(14*s),"LINK NA BIO",font(BAR,int(60*s)),(255,250,242))
        pil_on(fr,dr)
# pergunta: palavras + enquete
PF=cv2.imread('planos12/pergunta_full.png'); PB=json.load(open('planos12/pergunta_boxes.json'))
PW=[b_ for b_ in PB if b_[0]=='w']; PBT=[b_ for b_ in PB if b_[0]=='b']
QI=WT(os.environ.get("PERG_ANC","você toparia"),len(D)-40)
QT=[T[QI+i] for i in range(len(PW))]
def anim_pergunta(fr,u,t,dur):
    for (c_,x_,y_,w_,h_),tw in zip(PW,QT):
        a=min(1,max(0,(t-tw+0.06)/0.16))
        if a<=0: continue
        x0,y0,x1_,y1_=int(x_)-6,int(y_),int(x_+w_)+10,int(y_+h_)
        dy=int(18*(1-a)); reg=PF[y0:y1_,x0:x1_]
        dst=fr[y0+dy:y1_+dy,x0:x1_]; hh=min(dst.shape[0],reg.shape[0])
        fr[y0+dy:y0+dy+hh,x0:x1_]=cv2.addWeighted(fr[y0+dy:y0+dy+hh,x0:x1_],1-a,reg[:hh],a,0)
    tb=QT[-1]+0.45
    for i,(c_,x_,y_,w_,h_) in enumerate(PBT):
        g=min(1,max(0,(t-tb-0.18*i)/0.45))
        if g<=0: continue
        if i==2:
            y0,y1_=int(y_)-4,int(y_+h_)+8; fr[y0:y1_]=cv2.addWeighted(fr[y0:y1_],1-g,PF[y0:y1_],g,0); continue
        s=(1-(1-g)**3)*(1+0.18*math.sin(g*math.pi)); s*=1+0.025*math.sin(max(0,t-tb-0.6)*5+i) if i<2 else 1
        x0,y0,w0,h0=int(x_)-20,int(y_)-20,int(w_)+40,int(h_)+40
        reg=PF[y0:y0+h0,x0:x0+w0]; base=fr[y0:y0+h0,x0:x0+w0].copy()
        M=cv2.getRotationMatrix2D((w0/2,h0/2),0,max(0.01,s))
        z=cv2.warpAffine(reg,M,(w0,h0),borderMode=cv2.BORDER_CONSTANT,borderValue=(207,231,243))
        mk=cv2.warpAffine(np.full((h0,w0),255,np.uint8),M,(w0,h0))
        diff=(cv2.absdiff(reg,PF[0:1,0:1].repeat(h0,0).repeat(w0,1)).max(axis=2)>6).astype(np.uint8)*255
        mk2=cv2.warpAffine(diff,M,(w0,h0)); al=(cv2.min(mk,mk2).astype(np.float32)/255)[...,None]*min(1,g*2)
        fr[y0:y0+h0,x0:x0+w0]=(z*al+base*(1-al)).astype(np.uint8)
JA_T=T[[i for i,w in enumerate(D) if w=='Já'][-1]]-0.1
QUIET=np.zeros(len(DB),bool); qi=0
while qi<len(DB):
    if DB[qi]<-38:
        qj=qi
        while qj<len(DB) and DB[qj]<-38: qj+=1
        if qj-qi>=40: QUIET[qi+25:qj]=True
        qi=qj
    else: qi+=1
ROTD={"logo":0.4,"peixe":3.1,"quartovazio":0.3,"estudio":T[WT("O final parece")]-T[WT("Foi levado")]-0.3,"prontuario":T[WT("o nome do")]-T[WT("e em Nova")]-0.2,"estrela":2.1,"monitores":5.6,"festa":1.9}
ROTEND={}

def _pill(d,cx,cy,txt,fill,tc,sc=1.0,size=66):
    f=font(BAR,int(size*sc)); tw=d.textlength(txt,font=f); h_=int((size+28)*sc)
    d.rounded_rectangle((cx-tw/2-34*sc,cy-h_/2,cx+tw/2+34*sc,cy+h_/2),radius=h_//2,fill=fill)
    d.text((cx-tw/2,cy-h_/2+10*sc),txt,font=f,fill=tc)
def selos_apto(fr,t):
    tV=T[WT("apartamento vazio")]; tR=T[WT("tiraram a roupa")]
    a1=min(1,max(0,(t-tV+0.05)/0.25)); a2=min(1,max(0,(t-tR-0.1)/0.25))
    def dr(d,im):
        if a1>0: _pill(d,540,330+int(20*(1-a1)),"APARTAMENTO VAZIO",GOLD,(20,16,14),1+0.15*math.sin(a1*math.pi))
        if a2>0: _pill(d,540,450+int(20*(1-a2)),"SEM ROUPA",(190,30,40),(255,245,235),1+0.2*math.sin(a2*math.pi),58)
    if a1>0 or a2>0: pil_on(fr,dr)
def selo_aovivo(fr,t):
    tA=T[WT("ao vivo")]; a=min(1,max(0,(t-tA+0.1)/0.2))
    if a<=0: return
    def dr(d,im):
        sc=1+0.2*math.sin(a*math.pi); f=font(BAR,int(70*sc)); txt="AO VIVO"; tw=d.textlength(txt,font=f); h_=int(104*sc); w_=tw+130*sc
        x0=540-w_/2; y0=300-h_/2
        d.rounded_rectangle((x0,y0,x0+w_,y0+h_),radius=18,fill=(200,28,36))
        if (t*2)%1<0.65: d.ellipse((x0+30*sc,y0+h_/2-18*sc,x0+66*sc,y0+h_/2+18*sc),fill=(255,255,255))
        d.text((x0+90*sc,y0+14*sc),txt,font=f,fill=(255,255,255))
    pil_on(fr,dr)

def topo_marca(fr):
    """cabeçalho da marca também na tela cheia: linha fina, PIPOCA COM FEIJÃO e SESSÃO 001"""
    def dr(d,im):
        d.line((60,99,1020,99),fill=(120,112,104),width=2)
        f=font(BAR,30)
        def sp(x,y,s_,col):
            for c in s_: d.text((x,y),c,font=f,fill=col); x+=f.getlength(c)+6
        sp(62,114,"PIPOCA COM FEIJÃO",(240,196,60)); w_=sum(f.getlength(c)+6 for c in "SESSÃO 001")-6
        sp(1020-w_,114,"SESSÃO 001",(170,160,150))
    pil_on(fr,dr)
PM={}
FULL={"domo":0.5,"peixe":0.42,"camera":0.5,"plateia":0.5}
FULLFIT={"bebe","logo","nasubi","quartovazio","multidao","mesa","racao","estrela","titulo","festa"}
for _k in FULLFIT: FULL[_k]=0.5
FULLY={"quartovazio":0.25,"plateia":0.45}
FULLIMG={"plateia":cv2.imread("real/plateia_gpt.png")}
FH=1560; FULLBG=np.array([14,12,13],np.float32)
_y=np.arange(FH,dtype=np.float32)[:,None]; _x=np.arange(1080,dtype=np.float32)[None,:]
FULLA=np.clip((FH-_y)/480,0,1)**1.4*(1-0.55*np.clip(1-_y/260,0,1))*(1-0.45*(np.abs(_x-540)/540)**2.5)
FULLA=FULLA[...,None].astype(np.float32)
_yy=np.arange(1920,dtype=np.float32)[:,None,None]
FULLGRAD=(1-0.55*np.clip(1-_yy/320,0,1))*(1-0.7*np.clip((_yy-1080)/300,0,1)*np.clip((1640-_yy)/200+1,0,1))
FULLGRAD=np.clip(FULLGRAD,0.25,1).astype(np.float32)
def plano_base(j,t):
    k=starts[j][1]; t0=st[j]; dur=max(0.5,st[j+1]-t0); u=min(1,max(0,(t-t0)/dur))
    fr=nl[k].copy()
    if k in FULL:
        if k in FULLIMG: fs=[1]; src=FULLIMG[k]
        elif k in SEQF:
            fs=SEQF[k]; rate=min(0.85,max(0.34,(len(fs)-1)/((dur+XF)*FPS)))
            pos_=min(len(fs)-1.0,max(0.0,(t-t0+XF/2)*FPS*rate)); n=int(pos_); fa=pos_-n
            src=cv2.imdecode(fs[n],cv2.IMREAD_COLOR)
            if fa>0.05 and n+1<len(fs): src=cv2.addWeighted(src,1-fa,cv2.imdecode(fs[n+1],cv2.IMREAD_COLOR),fa,0)
        else:
            fs=[1]; x0_,y0_,w0_,h0_,_=FOTO; src=blink(nl[k][y0_:y0_+h0_,x0_:x0_+w0_],t,k)
        if ('Y',k) not in PM and (k not in SEQF or k in FULLIMG): PM[('Y',k)]=(0,src.shape[0])
        if ('Y',k) not in PM:
            mids=[cv2.imdecode(fs[i_],cv2.IMREAD_GRAYSCALE) for i_ in range(0,len(fs),max(1,len(fs)//6))]
            rm=np.max([m.mean(axis=1) for m in mids],axis=0); rows=np.where(rm>14)[0]
            PM[('Y',k)]=(int(rows.min())+4,int(rows.max())-4)
        ya,yb=PM[('Y',k)]; src=src[ya:yb]
        if k in FULLFIT:
            sh_,sw_=src.shape[:2]; s=1.04+0.05*ease(u) if j%2==0 else 1.09-0.05*ease(u)
            bg=cv2.resize(src,(int(sw_*FH/sh_),FH)); xo=(bg.shape[1]-1080)//2; bg=bg[:,max(0,xo):max(0,xo)+1080]
            if bg.shape[1]<1080: bg=cv2.resize(bg,(1080,FH))
            bg=cv2.GaussianBlur(cv2.resize(bg,(270,FH//4)),(0,0),6); bg=cv2.resize(bg,(1080,FH)).astype(np.float32)*0.42
            fw=int(1080*s); fh=int(sh_*fw/sw_)
            if fh>FH*0.86: fh=int(FH*0.86); fw=int(sw_*fh/sh_)
            img=cv2.resize(src,(fw,fh),interpolation=cv2.INTER_CUBIC).astype(np.float32)
            x0f=(1080-fw)//2; y0f=int((FH-fh)*0.42)
            z=bg.copy(); xa_,xb_=max(0,x0f),min(1080,x0f+fw)
            ef=np.ones((fh,1),np.float32); fz=24; ef[:fz,0]=np.linspace(0,1,fz); ef[-fz:,0]=np.linspace(1,0,fz)
            z[y0f:y0f+fh,xa_:xb_]=img[:,xa_-x0f:xb_-x0f]*ef[...,None]+z[y0f:y0f+fh,xa_:xb_]*(1-ef[...,None])
            fr=np.empty((1920,1080,3),np.float32); fr[:]=FULLBG
            fr[:FH]=z*FULLA+FULLBG*(1-FULLA)
            fr=fr.astype(np.uint8); topo_marca(fr)
            if k in lbox:
                x1_,y1_,x2_,y2_=lbox[k]; prog=min(1,max(0,(t-t0-0.15-ROTD.get(k,0))/0.6)); xr=x1_+int((x2_-x1_)*math.ceil(prog*18)/18)
                if xr>x1_:
                    if ('L',k) not in PM:
                        dd=cv2.absdiff(lab[k][y1_:y2_,x1_:x2_],nl[k][y1_:y2_,x1_:x2_]).max(axis=2).astype(np.float32)
                        PM[('L',k)]=np.clip(cv2.GaussianBlur(cv2.dilate((dd>10).astype(np.float32),np.ones((5,5))),(0,0),0.8),0,1)[...,None]
                    m_=PM[('L',k)][:,:xr-x1_]; fr[y1_:y2_,x1_:xr]=(lab[k][y1_:y2_,x1_:xr]*m_+fr[y1_:y2_,x1_:xr]*(1-m_)).astype(np.uint8)
            return fr
        if src.shape[0]*1080/FH>src.shape[1]:
            chh=int(src.shape[1]*FH/1080); oy=int((src.shape[0]-chh)*FULLY.get(k,0.4)); src=src[oy:oy+chh]
        sh_,sw_=src.shape[:2]; cw=int(sh_*1080/FH); fx=FULL[k]; xa=int((sw_-cw)*fx)
        s=1.0+0.07*ease(u) if j%2==0 else 1.07-0.07*ease(u); ch2=sh_/s; cw2=cw/s
        M=cv2.getAffineTransform(np.float32([[xa+(cw-cw2)/2,(sh_-ch2)/2],[xa+(cw+cw2)/2,(sh_-ch2)/2],[xa+(cw-cw2)/2,(sh_+ch2)/2]]),np.float32([[0,0],[1080,0],[0,FH]]))
        z=cv2.warpAffine(src,M,(1080,FH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        fr=np.empty((1920,1080,3),np.float32); fr[:]=FULLBG
        fr[:FH]=z*FULLA+FULLBG*(1-FULLA)
        fr=fr.astype(np.uint8); topo_marca(fr)
        badges(fr,k,t)
        if k in pbox:
            a0,b0,a1,b1=pbox[k]
            if k not in PM:
                dd=cv2.absdiff(lab[k][b0:b1,a0:a1],nl[k][b0:b1,a0:a1]).max(axis=2).astype(np.float32)
                PM[k]=np.clip(cv2.GaussianBlur(cv2.dilate((dd>10).astype(np.float32),np.ones((3,3))),(0,0),0.8),0,1)[...,None]
            pass
        if ('C',k) not in PM:
            st_=nl[k][1186:1232,60:1020].astype(np.float32); lum=st_.mean(2,keepdims=True); bgv=np.median(lum)
            PM[('C',k)]=(st_,np.clip((lum-bgv-12)/40,0,1))
        st_,cm=PM[('C',k)]
        if k not in SEQF or k in FULLIMG: pil_on(fr,lambda d,im:ctext(d,1848,"Recriação · imagem ilustrativa",font(INTR,21),(200,188,165)))
        elif cm.max()>0: pass
        pass  # selo AO VIVO removido: repetia a narração
        if False: fr[1840:1886,60:1020]=(st_*cm+fr[1840:1886,60:1020]*(1-cm)).astype(np.uint8)
        if k in lbox:
            x1_,y1_,x2_,y2_=lbox[k]; prog=min(1,max(0,(t-t0-0.15-ROTD.get(k,0))/0.6)); xr=x1_+int((x2_-x1_)*math.ceil(prog*18)/18)
            if xr>x1_:
                if ('L',k) not in PM:
                    dd=cv2.absdiff(lab[k][y1_:y2_,x1_:x2_],nl[k][y1_:y2_,x1_:x2_]).max(axis=2).astype(np.float32)
                    PM[('L',k)]=np.clip(cv2.GaussianBlur(cv2.dilate((dd>10).astype(np.float32),np.ones((5,5))),(0,0),0.8),0,1)[...,None]
                m_=PM[('L',k)][:,:xr-x1_]; fr[y1_:y2_,x1_:xr]=(lab[k][y1_:y2_,x1_:xr]*m_+fr[y1_:y2_,x1_:xr]*(1-m_)).astype(np.uint8)
        return fr
    if k in SEQF:
        fs=SEQF[k]; r=(104,746,872,600,20) if k=="capa" else FOTO; x0,y0,w,hh,_=r
        rate=min(0.85,max(0.34,(len(fs)-1)/((dur+XF)*FPS)))
        pos_=min(len(fs)-1.0,max(0.0,(t-t0+XF/2)*FPS*rate)); n=int(pos_); fa=pos_-n
        src=cv2.imdecode(fs[n],cv2.IMREAD_COLOR)
        if fa>0.05 and n+1<len(fs): src=cv2.addWeighted(src,1-fa,cv2.imdecode(fs[n+1],cv2.IMREAD_COLOR),fa,0)
        if src.shape[:2]!=(hh,w):
            sh_,sw_=src.shape[:2]; ar=w/hh
            if sw_/sh_<ar: nh=int(sw_/ar); y_=int((sh_-nh)*0.3); src=src[y_:y_+nh]
            src=cv2.resize(src,(w,hh),interpolation=cv2.INTER_AREA)
        s=1.0+0.05*ease(u) if j%2==0 else 1.05-0.05*ease(u); cw,ch=w/s,hh/s; ox,oy=(w-cw)/2,(hh-ch)/2
        M=np.float32([[s,0,-ox*s],[0,s,-oy*s]]); z=cv2.warpAffine(src,M,(w,hh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        mm=mask(r); fr[y0:y0+hh,x0:x0+w]=(z*mm+fr[y0:y0+hh,x0:x0+w]*(1-mm)).astype(np.uint8)
    elif k in ANIM:
        f=ANIM[k]; f(fr,u,t) if k=="mapa" else f(fr,u,t,dur)
    elif k in SP:
        sp=SP[k]; r=sp['r']; x0,y0,w,hh,_=r; z0,z1=sp['z']
        if j%2==1 and z0<1.3: z0,z1=z1,z0
        s=z0+(z1-z0)*ease(u); fx,fy=sp['f']
        cx=fx*w+((-1)**j)*w*0.02*(u-0.5); cy=fy*hh
        cw,ch=w/s,hh/s; ox=min(max(cx-cw/2,0),w-cw); oy=min(max(cy-ch/2,0),hh-ch)
        src=blink(nl[k][y0:y0+hh,x0:x0+w],t,k)
        M=np.float32([[s,0,-ox*s],[0,s,-oy*s]])
        z=cv2.warpAffine(src,M,(w,hh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if k in SALAS: z=cv2.convertScaleAbs(z,alpha=1+0.03*math.sin(t*23)+0.015*math.sin(t*7.3))
        m=mask(r); fr[y0:y0+hh,x0:x0+w]=(z*m+fr[y0:y0+hh,x0:x0+w]*(1-m)).astype(np.uint8)
    badges(fr,k,t)
    if k=="capa": pil_on(fr,lambda d,im:ctext(d,1360,"Imagens: O Show de Truman · Paramount Pictures",font(INTR,21),(200,188,165)))
    if k in pbox:
        a0,b0,a1,b1=pbox[k]
        if k not in PM:
            dd=cv2.absdiff(lab[k][b0:b1,a0:a1],nl[k][b0:b1,a0:a1]).max(axis=2).astype(np.float32)
            PM[k]=np.clip(cv2.GaussianBlur(cv2.dilate((dd>10).astype(np.float32),np.ones((3,3))),(0,0),0.8),0,1)[...,None]
        m_=PM[k]; fr[b0:b1,a0:a1]=(lab[k][b0:b1,a0:a1]*m_+fr[b0:b1,a0:a1]*(1-m_)).astype(np.uint8)
    if k in lbox and not (k in ROTEND and t-t0>ROTEND[k]):
        x1_,y1_,x2_,y2_=lbox[k]; prog=min(1,max(0,(t-t0-0.15-ROTD.get(k,0))/0.6)); xr=x1_+int((x2_-x1_)*math.ceil(prog*18)/18)
        fr[y1_:y2_,x1_:xr]=lab[k][y1_:y2_,x1_:xr]
    return fr
EVS=[]
for j_,(t_,k_,_) in enumerate(starts):
    t0_=st[j_]; d_=st[j_+1]-t0_
    if j_>0: EVS.append(("whoosh",t0_-0.25))
    if k_ in lbox: EVS.append(("type",t0_+0.15+ROTD.get(k_,0)))
    if k_=="mapa": EVS.append(("ping",t0_+0.6*d_))
    if k_=="prontuario": EVS.append(("stamp",T[WT("o nome do")]+0.5))
    if k_=="regra": EVS.append(("ticks",T[WT("um milhão")]-0.15,1.1)) if False else EVS.append(("pop",T[WT("um milhão")]+0.55))
    if k_=="cameras": EVS.append(("stamp",t0_+0.55+0.2))
    if k_=="cameras":
        for i_ in range(9): EVS.append(("blip",t0_+d_*0.47+0.12+0.16*i_))
        EVS.append(("rec",t0_+d_*0.47+1.5)); EVS.append(("hum",t0_+d_*0.47,d_*0.53))
    if k_=="linha":
        for _,_,th in EV: EVS.append(("pop",t0_+th*d_+0.02))
    if k_=="camera": EVS.append(("rec",t0_+0.35)); EVS.append(("hum",t0_,d_))
    if k_=="monitores": EVS.append(("static",t0_+0.05))
    if k_=="plateia": EVS.append(("boom",t0_))
    if k_=="estudio": EVS.append(("rise",T[WT("só que montado")]-0.1))
    if k_=="festa": EVS.append(("shimmer",t0_+0.1))
    if k_=="acervo": EVS.append(("rise",t0_)); EVS.append(("pop",T[WT("o link tá",len(D)-40)]-0.1))
    if k_=="pergunta":
        tb_=QT[-1]+0.45
        for i_ in range(2): EVS.append(("pop",tb_+0.18*i_))
EVS.append(("ticks",BT["revistas"]-0.3,1.4)); EVS.append(("ticks",BT["multidao"]-0.4,1.5)); EVS.append(("ticks",BT["estrela"][0],max(0.4,BT["estrela"][1]+0.3-BT["estrela"][0])))
EVS.append(("boom",RESP['respiro_ini'])); EVS.append(("boom",0.0)); EVS.append(("shimmer",0.05))
json.dump({"ev":EVS,"secoes":{"japao":st[[s[1] for s in starts].index("mapa")],"respiro":RESP['respiro_ini'],"respiro_fim":RESP['respiro_ini']+RESP['respiro'],"italia":st[[s[1] for s in starts].index("peixe")],"plateia":T[WT("estava a plateia")],"titulo":st[[s[1] for s in starts].index("titulo")],"pergunta":st[[s[1] for s in starts].index("pergunta")]},"end":END},open('eventos18.json','w'))

# ---- tela cheia com movimento para as animações (amplitude e dinâmica) ----
AMPLA={"fim","mapa","regra","estudio","linha","cameras","prontuario"}
_IN=14; _SQ=940-2*_IN
_fm=np.ones((_SQ,_SQ),np.float32); _e=np.clip(np.minimum(np.arange(_SQ),_SQ-1-np.arange(_SQ))/70,0,1)
_FM=(np.minimum(_e[:,None],_e[None,:])**0.9)
_yy=np.arange(1920,dtype=np.float32)[:,None]
_BOT=(np.clip((1330-_yy)/330,0,1)**1.3)[...,None]; _TOP=np.clip((_yy-185)/110,0,1)[...,None]
ZB={"linha":1.03,"regra":1.16,"cameras":1.24,"prontuario":1.28}; CYA={"regra":770,"linha":760,"cameras":800,"prontuario":800}   # escurece embaixo para a legenda
def plano(j,t):
    fr=plano_base(j,t); k=starts[j][1]
    if k=="acervo":   # zoom in & out no card do filme
        t0=st[j]; tl_=T[WT("o link tá",len(D)-40)]-0.1
        a1,a2=t0+1.15,t0+1.95; b2=min(tl_-0.05,t0+3.2); b1=b2-0.7
        z=0.0
        if a1<t<a2: z=ease((t-a1)/(a2-a1))
        elif a2<=t<=b1: z=1.0
        elif b1<t<b2: z=1-ease((t-b1)/(b2-b1))
        if z>0:
            sc=1+0.16*z; cx,cy=540,640
            M=np.float32([[sc,0,cx-sc*cx],[0,sc,cy-sc*cy]])
            zz=cv2.warpAffine(fr,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            zz[:160]=fr[:160]; fr=zz
        return fr
    if k not in AMPLA: return fr
    t0=st[j]; dur=max(0.5,st[j+1]-t0); u=min(1,max(0,(t-t0)/dur)); e_=ease(u)
    sq=fr[250+_IN:250+_IN+_SQ,70+_IN:70+_IN+_SQ]
    base=ZB.get(k,1.45); z=base*((1.0+0.07*e_) if j%2==0 else (1.07-0.07*e_))
    dx=(-1)**j*40*(e_-0.5); cx=540+dx*(0 if k=="linha" else 0.4 if k in ZB else 1); cy=CYA.get(k,820)
    M=np.float32([[z,0,cx-z*_SQ/2],[0,z,cy-z*_SQ/2]])
    big=cv2.warpAffine(sq,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    m=cv2.warpAffine(_FM,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)[...,None]*_TOP
    bg=np.empty_like(fr); bg[:]=(14,12,13)
    out=big.astype(np.float32)*m+bg.astype(np.float32)*(1-m)
    out=out*_BOT+np.array([14,12,13],np.float32)*(1-_BOT)
    out=out.astype(np.uint8)
    # cabeçalho e etiqueta da cena voltam por cima, com borda suave
    top=fr[:248].astype(np.float32); w_=np.clip((248-np.arange(248,dtype=np.float32))/20,0,1)[:,None,None]
    lum=fr[:248].max(axis=2,keepdims=True).astype(np.float32); keep=np.clip((lum-30)/40,0,1)
    km=np.clip((lum-28)/30,0,1)*w_ ; km[:170]=0
    out[:248]=(top*km+out[:248].astype(np.float32)*(1-km)).astype(np.uint8)
    topo_marca(out)   # mesmo cabeçalho das cenas cheias (sem duplicar na transição)
    return out
NF=int(END*FPS)
TEST=[float(v) for v in os.environ.get('TESTT','').split(',') if v]
rng=np.random.default_rng(1); grains=[rng.normal(0,3,(1920,1080,1)).astype(np.float32) for _ in range(6)]
p=None if TEST else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','motion18.mp4'],stdin=subprocess.PIPE)
for fi in (range(len(TEST)) if TEST else range(NF)):
    t=TEST[fi] if TEST else fi/FPS
    j=max(i for i in range(len(starts)) if t>=st[i]-0.001); k=starts[j][1]
    fr=plano(j,t)
    # dissolve centrado no corte
    if j+1<len(starts) and t>st[j+1]-XF/2:
        g=ease((t-(st[j+1]-XF/2))/XF); fr=cv2.addWeighted(fr,1-g,plano(j+1,t),g,0)
    elif j>0 and t<st[j]+XF/2:
        g=ease(0.5+(t-st[j])/XF); fr=cv2.addWeighted(plano(j-1,t),1-g,fr,g,0)
    i=np.searchsorted(evt,t,side='right')-1
    resp=RESP['respiro_ini']<=t<RESP['respiro_ini']+RESP['respiro']-0.05
    if i>=0 and not resp and not QUIET[min(len(QUIET)-1,int(t*100))] and not (k=='pergunta' and t<JA_T) and not (k=='acervo' and t>=T[WT('Agora me diz',len(D)-40)]-0.05):
        ck=(i,k in CLARO)
        if ck not in cache: cache[ck]=cap(k,ev[i][1],ev[i][2])
        rgb,al=cache[ck]; y0c=1545 if k=='capa' else CY0; y1c=y0c+(CY1-CY0); band=fr[y0c:y1c].astype(np.float32); fr[y0c:y1c]=(rgb*al+band*(1-al)).astype(np.uint8)
    fr=np.clip(fr.astype(np.int16)+grains[fi%6].astype(np.int16),0,255).astype(np.uint8)
    (cv2.imwrite(f'/tmp/test_{fi:02d}.jpg',cv2.resize(fr,(270,480))) if TEST else p.stdin.write(fr.tobytes()))
(None if TEST else (p.stdin.close(), p.wait()))
d=np.diff(st); print('ok',NF,'planos',len(starts),'media',round(d.mean(),2),'min',round(d.min(),2),[(starts[i][1],round(d[i],1)) for i in np.argsort(d)[:6]],'max',[(starts[i][1],round(d[i],1)) for i in np.argsort(-d)[:4]])
json.dump([(round(s[0],2),s[1]) for s in starts],open('planos18_tempos.json','w'))
