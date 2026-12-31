# Vídeo 9 · Sessão 009 · "Pra variar, sua mãe estava certa". Texto do André, 31/12/2026.
# Trechos em /home/claude/v9/seg (cortes9.py), ilustrações do André em img/, card em assets/cards_padrao/video9.png, voz em narracao/. Nada desenhado por código: ilustração animada e trecho real.
# uso: python3 video9.py mudo.mp4      (TESTT=t1,t2,... gera uma folha em /home/claude/v9/quadros.jpg)
import os,sys,json,math,subprocess,difflib,re,unicodedata,cv2,numpy as np
from multiprocessing import Pool
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ+'/../lib'); sys.path.insert(0,AQ+'/../capas'); sys.path.insert(0,AQ+'/..')
from pcf_visual import *
M='/home/claude/v9/'; cv2.setNumThreads(1)
import tempo9 as TP
AB,N1=2.4,14.62                      # abertura de cinema: duração e onde entra, no tempo da narração
def v(n): return n+(AB if n>=N1 else 0)
DUR_N=TP.FALAV; T_FIN=v(DUR_N)+.05; FIM=T_FIN+3.45; XF=.2
def tokens(): return [[re.sub(r'^"','“',w).replace('"','”').upper(),x+(AB if x>=TP.N1 else 0),y+(AB if x>=TP.N1 else 0)] for w,x,y in TP.NOVO]     # legenda já no tempo da voz nova
def blocos(tk):                      # quebra no fim da frase mesmo com aspas de fechamento
    o,c=[],[]
    for i,x in enumerate(tk):
        if x[0]=='A' and i+1<len(tk) and tk[i+1][0].startswith('ONDA') and c: o.append(c); c=[]     # o nome do filme não se parte
        c.append(x)
        if len(c)>=3 or len(' '.join(y[0] for y in c))>15 or x[0].rstrip('”')[-1:] in '.,?!:': o.append(c); c=[]
    return o+([c] if c else [])
TK=tokens(); CH=blocos(TK)
# ---------- composição (igual ao vídeo 7) ----------
def arte(n): return cv2.imread(f'{AQ}/img/{n:02d}.jpg')
_FA=cv2.merge([(FULLA[...,0]*255).astype(np.uint8)]*3); _ESC=cv2.multiply(255-_FA,np.full(_FA.shape,(14,11,12),np.uint8),scale=1/255)
def cheia(im):
    fr=np.empty((H,W,3),np.uint8); fr[:]=(14,11,12); fr[:FH]=cv2.add(cv2.multiply(im,_FA,scale=1/255),_ESC); return fr
def cam(src,cx,cy,z):
    h,w=src.shape[:2]; b=min(w/W,h/FH)/z; cw,ch=W*b,FH*b; x=min(max(cx*w-cw/2,0),w-cw); y=min(max(cy*h-ch/2,0),h-ch); s=1/b
    return cv2.warpAffine(src,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,FH),flags=cv2.INTER_CUBIC)
def cam_k(src,ks,t):
    if t<=ks[0][0]: return cam(src,*ks[0][1:])
    for a,b in zip(ks,ks[1:]):
        if t<b[0]: k=sm((t-a[0])/(b[0]-a[0])); return cam(src,*[lerp(p,q,k) for p,q in zip(a[1:],b[1:])])
    return cam(src,*ks[-1][1:])
_G=[cv2.merge([cv2.resize(np.random.default_rng(i).integers(0,9,(H//2,W//2),dtype=np.uint8),(W,H),interpolation=cv2.INTER_NEAREST)]*3) for i in range(6)]
def grao(fr,t): return cv2.subtract(cv2.add(fr,_G[int(t*30)%6]),np.full_like(fr,4))
def brilho(im,masc,k): return cv2.add(im,cv2.multiply(im,masc,scale=float(max(0,k))/255))
def oval(im,*os_):
    h,w=im.shape[:2]; m=np.zeros((h//4,w//4),np.uint8)
    for cx,cy,rx,ry in os_: cv2.ellipse(m,(int(cx*w/4),int(cy*h/4)),(int(rx*w/4),int(ry*h/4)),0,0,360,255,-1)
    return cv2.merge([cv2.resize(cv2.GaussianBlur(m,(0,0),14),(w,h))]*3)
def vapor(im,t,x,y,dx,dy,e=1.):
    h,w=im.shape[:2]; m=np.zeros((h//4,w//4),np.uint8)
    for i in range(12):
        u=(t*.55+i/12)%1; cv2.circle(m,(int((x+dx*u+14*math.sin(u*7+i))/4),int((y+dy*u+12*math.sin(u*5+i*2))/4)),int(3+20*u),int(80*e*math.sin(math.pi*u)),-1)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),7),(w,h)); return cv2.add(im,cv2.merge([m]*3))
_AC={}
def ilus(n,ks,luz=None):          # ilustração com câmera por keyframes e, se houver, uma luz viva: luz=(ovais, função de t)
    def f(t):
        if n not in _AC: im=arte(n); _AC[n]=(im,oval(im,*luz[0]) if luz else None)
        im,m=_AC[n]; return grao(cheia(cam_k(brilho(im,m,luz[1](t)) if luz else im,ks,t)),t)
    return f
_lut=lambda g,k:np.clip(255*(np.arange(256)/255)**g*k,0,255).astype(np.uint8)
CLARO={**{n:_lut(.80,1.10) for n in('ma_ele','ma_x1','ma_x2')},**{n:_lut(.78,1.12) for n in('ex_mao','ex_1234','ex_amarra','ex_nervoso','ex_testa','ex_choro','ex_jaleco','ex_jaleco2')},**{n:_lut(.86,1.08) for n in('fm_marcha','fm_fuzil','on_corredor','on_karo','on_menino')}}
def lento(n,tl,rate,ini):
    fr_=clip(M+'seg/'+n+'.mp4'); x=min(len(fr_)-1.001,max(0,(ini+tl*rate)*30)); i=int(x); k=x-i; d=lambda j:cv2.imdecode(fr_[min(j,len(fr_)-1)],cv2.IMREAD_COLOR)
    return d(i) if k<.12 or rate>.95 else cv2.addWeighted(d(i),1-k,d(i+1),k,0)
MW,MH=1056,880; CX={}; INTEIRO=('ex_1234',)
def moldura(n,tl,dur,cred,ini=0,rate=1.0,perto=1.0):
    f=lento(n,tl,rate,ini)
    if perto>1: h,w=f.shape[:2]; a,b=int(h/perto),int(w/perto); y=int((h-a)*.38); f=f[y:y+a,(w-b)//2:(w-b)//2+b]
    if n in CLARO: f=cv2.LUT(f,CLARO[n])
    if n in INTEIRO:                    # o plano largo entra inteiro: a parede de cima e a base continuam até completar a moldura
        h,w=f.shape[:2]; p=int(w*MH/MW)-h; c=int(p*.55); o=cv2.copyMakeBorder(f,c,p-c,0,0,cv2.BORDER_REPLICATE); g=cv2.GaussianBlur(o,(0,0),18); m=np.zeros(o.shape[:2],np.float32); m[c+14:c+h-14]=1; m=cv2.GaussianBlur(m,(0,0),7)[...,None]; f=(o*m+g*(1-m)).astype(np.uint8)
    h,w=f.shape[:2]; cw=min(w,int(round(h*MW/MH))); ch=min(h,int(round(w*MH/MW))); x=int((w-cw)*CX.get(n,.5)); y=int((h-ch)*.4); f=f[y:y+ch,x:x+cw]
    bg=cv2.resize(cv2.GaussianBlur(cover(f,270,480),(0,0),10),(W,H)); bg=cv2.convertScaleAbs(bg,alpha=.38)
    fw_,fh_=MW,MH; x0=(W-fw_)//2; y0=1190-fh_                 # medida única e parada (André, 31/12): a moldura não cresce no trecho nem muda de um para outro
    sh=np.zeros((H//4,W//4),np.uint8); cv2.rectangle(sh,(x0//4,y0//4+3),((x0+fw_)//4,(y0+fh_)//4+4),165,-1); bg=cv2.multiply(bg,cv2.merge([255-cv2.resize(cv2.GaussianBlur(sh,(0,0),5),(W,H))]*3),scale=1/255)
    bg[y0:y0+fh_,x0:x0+fw_]=cv2.resize(f,(fw_,fh_),interpolation=cv2.INTER_AREA); cv2.rectangle(bg,(x0-2,y0-2),(x0+fw_+1,y0+fh_+1),(60,170,225),3,cv2.LINE_AA)
    if cred:
        f_=font(INTR,21); reg=bg[y0+fh_+10:y0+fh_+50]; pim=Image.fromarray(cv2.cvtColor(reg,cv2.COLOR_BGR2RGB)); ImageDraw.Draw(pim).text((x0+fw_-f_.getlength(cred)-4,4),cred,font=f_,fill=(176,165,146)); reg[:]=cv2.cvtColor(np.array(pim),cv2.COLOR_RGB2BGR)
    return bg
# ---------- cenas ----------
_AB={}
def cena_cine(t):
    if not _AB:
        from titulo_sem_selo import titulo,cabecalho
        b=cv2.imread(ASSETS+'sala_cinema_base.png'); a=arte(15); h,w=a.shape[:2]; im=a[int(h*.135):int(h*.135)+int(w*.915)]; Q=np.float32([(279,398),(1012,316),(1028,1000),(279,1000)])
        Mx=cv2.getPerspectiveTransform(np.float32([(0,0),(im.shape[1],0),(im.shape[1],im.shape[0]),(0,im.shape[0])]),Q); m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,Q.astype(np.int32),1.); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
        c=(b*(1-m)+cv2.warpPerspective(im,Mx,(W,H),flags=cv2.INTER_AREA)*.95*m).astype(np.uint8); P=lambda z:cabecalho(Image.fromarray(cv2.cvtColor(z,cv2.COLOR_BGR2RGB)),'SESSÃO 009')
        U=lambda p:cv2.cvtColor(np.array(p),cv2.COLOR_RGB2BGR); _AB.update(a=U(P(b)),b=U(P(c)),c=U(titulo(P(c),'Pra variar,','sua mãe estava certa')))
    tl=t-N1; fr=cv2.addWeighted(_AB['a'],1-sm((tl-.15)/.35),_AB['b'],sm((tl-.15)/.35),0); k=eo((tl-.6)/.35); fr=cv2.addWeighted(fr,1-k,_AB['c'],k,0)
    z=1+.05*sm(tl/AB); return cv2.warpAffine(fr,np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
ROST=[(.955,.27),(.75,.27),(.505,.27),(.32,.27),(.11,.28)]; ESQ=(28.42,29.16,29.86,30.54)      # rostos da mesa, da direita para a esquerda, e o instante de cada "Esquerda"
def cena_sala(t):                       # o espectador faz o teste: vê as linhas, acerta, e assiste a cada um apontar a errada
    if 'sala' not in _AC:
        from linhas9 import L as LI,BASE as BL
        im=cv2.imread(AQ+'/img/03-linhas.jpg'); li={n:oval(im,(x/941,(BL-c/2)/1672,.034,c/1672*.62)) for n,(x,c) in LI.items()}; card=oval(im,(518/941,292/1672,.16,.075),(326/941,292/1672,.07,.075))
        _AC['sala']=(im,cv2.convertScaleAbs(im,alpha=.42),[oval(im,(x,y+.05,.13,.13)) for x,y in ROST[:4]],li,cv2.convertScaleAbs(card,alpha=.62))
    im,esc,ms,li,card=_AC['sala']; k=sm((t-28.1)/.25)*(1-sm((t-31.35)/.35)); a=im
    certo=sm((t-24.2)/.3)*(1-sm((t-25.7)/.5))                 # "A do meio. Fácil.": as duas iguais ganham luz juntas
    if certo>0: a=brilho(brilho(a,li['ref'],.3*certo),li['meio'],.3*certo)
    if k>0:
        m=card.copy()
        for i,z in enumerate(ESQ): p=sm((t-z)/.12); m=cv2.max(m,cv2.convertScaleAbs(ms[i],alpha=p*(1-.6*sm((t-z-.6)/.3)))); m=cv2.max(m,cv2.convertScaleAbs(li['esq'],alpha=p*(1-sm((t-z-.25)/.35))))
        b=cv2.add(cv2.multiply(im,m,scale=1/255),cv2.multiply(esc,255-m,scale=1/255)); a=cv2.addWeighted(im,1-k,b,k,0)
    return grao(cheia(cam_k(a,[(14.6,.16,.12,1.7),(16.0,.3,.17,2.0),(17.3,.29,.175,3.0),(18.2,.29,.175,3.08),(19.3,.49,.18,2.05),(23.4,.49,.185,2.2),(25.5,.5,.185,2.25),(27.6,.56,.25,1.55),(28.3,.70,.26,1.62),(29.1,.66,.26,1.62),(30.9,.46,.26,1.62),(31.7,.5,.4,1.12),(33.8,.5,.32,1.5)],t)),t)
def cena_sombra(t):                     # a sombra de quem está de vermelho cede aos poucos
    if 'somb' not in _AC:
        im=arte(4); h,w=im.shape[:2]; r=im[:int(h*.30),:int(w*.42)]; H2,W2=r.shape[:2]; yy,xx=np.mgrid[0:H2,0:W2].astype(np.float32)
        p=np.clip(1-((xx/w-.10)/.24)**2,0,1)**1.0*np.clip((.285-yy/h)/.05,0,1)*np.clip(yy/h/.07,0,1); alt=np.clip((.285-yy/h)/.16,0,1); _AC['somb']=(im,xx,yy,p*alt*w*.075,p*alt**2*h*.012,H2,W2)
    im,xx,yy,dx,dy,H2,W2=_AC['somb']; k=sm((t-38.8)/4.2); a=im.copy(); q=cv2.remap(im[:H2,:W2],xx-dx*k,yy-dy*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if k>0:                              # o canto que a sombra deixa livre recebe a própria textura da parede
        h=im.shape[0]; e=.05*h; yb=.055*h+np.abs((yy%(2*e))-e); par=cv2.remap(im[:H2,:W2],xx+.03*W2,yb.astype(np.float32),cv2.INTER_LINEAR)
        f=cv2.GaussianBlur(np.clip((14-(xx-dx*k))/10,0,1).astype(np.float32),(0,0),5)[...,None]*np.clip((.262*h-yy)/(.02*h),0,1)[...,None]; q=(q*(1-f)+par*f).astype(np.uint8)
    a[:H2,:W2]=q
    return grao(cheia(cam_k(a,[(33.8,.68,.40,1.55),(37.4,.62,.42,1.35),(39.0,.5,.42,1.0),(41.6,.24,.22,1.7),(44.2,.3,.26,1.5)],t)),t)
def luzes(n,ks):                        # lâmpadas da própria ilustração cintilando em dois grupos
    def f(t):
        if ('lz',n) not in _AC:
            im=arte(n); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((hsv[...,2]>238)&(hsv[...,0]<34)&(hsv[...,1]>25)).astype(np.uint8)*255; m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),9)
            h,w=m.shape; q=((np.arange(w)[None]//95+np.arange(h)[:,None]//95)%2).astype(np.uint8)*255; q=cv2.GaussianBlur(q,(0,0),12); _AC['lz',n]=(im,cv2.merge([cv2.multiply(m,q,scale=1/255)]*3),cv2.merge([cv2.multiply(m,255-q,scale=1/255)]*3))
        im,a,b=_AC['lz',n]; return grao(cheia(cam_k(brilho(brilho(im,a,.16+.16*math.sin(t*4.2)),b,.16-.16*math.sin(t*4.2)),ks,t)),t)
    return f
def vela(t): return .12+.10*math.sin(t*9.1)+.07*math.sin(t*14.3+1)
def cena_xis(t):                        # a luz da janela acende e desenha a sombra nas testas
    if 'xis' not in _AC: im=arte(11); _AC['xis']=(im,cv2.convertScaleAbs(im,alpha=.5))
    im,e=_AC['xis']; k=.45+.55*sm((t-109.11)/.6); return grao(cheia(cam_k(cv2.addWeighted(im,k,e,1-k,0),[(109.11,.93,.07,2.3),(111.2,.93,.05,2.75)],t)),t)          # só a janela: as seguidoras aparecem de verdade em seguida
PERG=[['E','você,','qual'],['frase','dita'],['pela','sua','mãe'],['que','você','só','foi'],['entender','depois?']]; PERG_HL=(1,2,4); N_P0,N_P1=TP.Q0,TP.Q0+TP.DQ     # em amarelo, blocos inteiros (linhas) com as palavras-chave, sem intercalar com o branco
_i=max(i for i,w in enumerate(TP.NOVO) if w[0]=='qual')-2; _PT=[TP.velho(w[1]+AB)-AB for w in TP.NOVO[_i:_i+14]]     # as palavras sobem junto com a voz
def cena_perg(n):
    fr=cover(fundo_pergunta(),W,H,.5,.5,1+.05*sm((n-N_P0)/5))
    def dr(d,im):
        f=fw(FRA,118,700); y=430; k=0
        for ln in PERG:
            x=540-d.textlength(' '.join(ln),font=f)/2
            for w_ in ln:
                a=cl((n-_PT[k]+.06)/.16); col=GOLD if any(ln is PERG[j] for j in PERG_HL) else PAPER
                if a>0: d.text((x+3,y+4+int(16*(1-a))),w_,font=f,fill=(0,0,0,int(160*a))); d.text((x,y+int(16*(1-a))),w_,font=f,fill=col+(int(255*a),))
                x+=d.textlength(w_+' ',font=f); k+=1
            y+=146
    return pil(fr,dr)
def cena_capa(t):
    if 'capa' not in _AC: _AC['capa']=arte(15)
    h,w=_AC['capa'].shape[:2]; return grao(cheia(cam_k(vapor(_AC['capa'],t,.30*w,.49*h,10,-.09*h,.45),[(N_P1,.62,.26,1.45),(N_P1+3,.5,.42,1.0),(N_P1+5.4,.46,.42,1.05),(TP.FALAV+.1,.26,.42,1.5)],t)),t)
import cena_card_padrao as CP
N_CARD=139.68; N_JAN=TP.velho([w[1] for w in TP.NOVO if w[0]=='janela...'][-1]+AB-.13)-AB-XF; CP.FAIXA[9]=(0,142); CP.LEG['9']=[]      # a janela aparece junto com a palavra
TJ=[w[1] for w in TP.NOVO if w[0]=='janela...'][-1]+AB      # a legenda fica embaixo até a frase dita sobre o card acabar
def cena_card(n): return CP.quadro(9,int(round((n-N_CARD)*30)))
CM='Helter Skelter: An American Myth (2020)'; CE,CF,CO='Experimenter (2015)','Nascido para Matar (1987)','A Onda (2008)'     # filme revelado (André, 31/12)
def mo(n,a,b,cred='',ini=0,rate=1.0,perto=1.0):
    f=lambda t:moldura(n,t-a,b-a,cred,ini,rate,perto); f.mol=True; f.gr=cred; return (a,f)
LN=[(0,ilus(1,[(0,.5,.5,1.0),(1.9,.5,.42,1.1),(2.75,.58,.24,1.75),(3.9,.58,.23,1.8),(4.9,.24,.42,1.55),(6.0,.45,.35,1.15),(8.3,.57,.22,1.75),(8.8,.57,.21,1.8),(9.75,.24,.02,1.8)],([(.86,.27,.16,.18)],lambda t:.10+.08*math.sin(t*1.9)))),
    (10.12,ilus(2,[(10.12,.5,.5,1.0),(12.2,.5,.46,1.08),(14.65,.52,.29,2.2)],([(.51,.29,.14,.10)],lambda t:.10+.10*math.sin(t*2.3))))]
L2=[(N1+.001,cena_sala),(33.75,cena_sombra),
 (44.1,ilus(5,[(44.1,.25,.24,1.8),(44.6,.32,.25,1.6),(45.7,.56,.32,1.12),(46.65,.56,.34,1.08)],([(.27,.23,.10,.12)],lambda t:.10+.10*math.sin(t*2.3)))),
 mo('ex_painel',46.65,48.35,CE,0,.72),mo('ex_1234',48.35,50.22,CE,.05,.6),mo('ex_mao',50.22,51.35,CE,0,.44),mo('ex_amarra',51.35,52.5,CE,0,.77),mo('ex_fios',52.5,54.45,CE,0,.85),mo('ex_nervoso',54.45,56.52,CE,0,.86),mo('ex_testa',56.52,57.85,CE,0,.5),
 mo('ex_jaleco2',57.85,59.62,CE,0,.92),mo('ex_jaleco',59.62,61.15,CE,0,.95,1.55),
 (61.15,ilus(6,[(61.15,.5,.19,2.0),(63.9,.5,.5,1.0),(66.8,.5,.46,1.08),(69.3,.5,.27,1.6)],([(.5,.09,.18,.05),(.5,.3,.26,.17)],lambda t:.08+.06*math.sin(t*3.1)))),
 mo('fm_sarg2',69.3,70.28,CF,.2),mo('fm_sarg',70.28,71.25,CF,.1),mo('fm_cab1',71.25,72.15,CF,1.0),mo('fm_cab2',72.15,73.02,CF,.3),mo('fm_marcha',73.02,74.52,CF),mo('fm_forma',74.52,75.55,CF,.2),mo('fm_fuzil',75.55,77.15,CF,0,.78),
 mo('fm_pyle',77.15,78.08,CF,.2),mo('fm_rosca',78.08,79.15,CF),mo('fm_flexao',79.15,80.25,CF),
 (80.25,ilus(7,[(80.25,.54,.2,1.75),(82.4,.5,.36,1.25),(85.1,.5,.42,1.12),(86.3,.5,.66,1.45),(86.95,.5,.66,1.5)],([(.55,.2,.06,.04)],lambda t:.10+.05*math.sin(t*1.5)))),
 (86.95,ilus(8,[(86.95,.3,.3,1.75),(87.7,.42,.3,1.45),(89.9,.6,.3,1.14)],([(.23,.22,.09,.12)],lambda t:.10+.10*math.sin(t*2.3)))),
 (89.9,ilus(9,[(89.9,.5,.5,1.0),(92.0,.38,.36,1.4),(94.9,.45,.58,1.35),(97.3,.8,.34,1.6),(98.4,.34,.35,1.9),(101.0,.38,.35,2.1),(102.4,.5,.34,1.9),(104.25,.42,.34,2.3)],([(.37,.2,.1,.04),(.36,.42,.3,.12)],lambda t:.08+.07*math.sin(t*2.1)))),
 (104.25,ilus(10,[(104.25,.4,.45,1.5),(106.7,.45,.5,1.1),(107.75,.7,.5,1.15)],([(.32,.41,.07,.05),(.515,.43,.07,.05),(.4,.49,.28,.06)],vela))),
 mo('ma_ele',107.65,109.11,CM,0,0.96),(109.11,cena_xis),mo('ma_x1',111.2,113.21,CM,0,0.68),mo('ma_x2',113.21,114.65,CM,0,0.93),(114.65,luzes(12,[(114.65,.5,.75,1.3),(116.8,.5,.5,1.0),(119.2,.66,.24,1.4)])),
 mo('on_corredor',119.2,121.5,CO,.03,.42),mo('on_patio',121.5,122.65,CO,0,.42),mo('on_loiro',122.65,123.5,CO,0,.8),mo('on_menino',123.5,124.6,CO,0,.5),mo('on_trio',124.6,126.05,CO,0,.47),mo('on_karo',126.05,127.35,CO,0,.85),
 mo('on_prof',127.35,128.4,CO,0,.68),mo('on_vira',128.4,129.2,CO,.12),mo('on_depe',129.2,131.2,CO,0,.6),mo('on_turma',131.2,132.1,CO,0,.65),mo('sa_marco',132.1,133.35,CO),mo('sa_branco',133.35,134.58,CO),
 mo('sa_entra',134.58,136.5,CO),mo('sa_geral',136.5,138.5,CO,.6),mo('sa_meio',138.5,N_CARD,CO),(N_CARD,cena_card),
 (N_JAN,luzes(13,[(N_JAN,.13,.23,2.5),(145.0,.15,.24,2.35),(145.6,.27,.27,2.15),(147.3,.29,.27,2.1),(148.2,.55,.26,2.1),(149.3,.57,.26,2.1),(150.05,.8,.25,2.1),(150.5,.8,.25,2.08),(151.6,.5,.28,1.0),(152.4,.5,.28,1.0)])),
 (152.15,ilus(14,[(152.15,.52,.24,1.5),(152.9,.52,.25,1.42),(154.4,.5,.45,1.0),(156.5,.5,.42,1.07)],([(.24,.14,.12,.06)],lambda t:.10+.07*math.sin(t*2)))),
 (N_P0,cena_perg),(N_P1,cena_capa)]
CEN=[(a,f,0) for a,f in LN]+[(N1,cena_cine,1)]+[(v(a) if a>N1+.01 else N1+AB,f,2) for a,f in L2]+[(T_FIN,None,3)]
INI=[c[0] for c in CEN]
def roda(i,t):
    a,f,k=CEN[i]; return tela_final(t-T_FIN) if k==3 else f(t if k<2 else t-AB)
def n_mol(i): return getattr(CEN[i][1],'mol',False)
def quadro(tn):
    t=TP.velho(tn); i=max(k for k,a in enumerate(INI) if a<=t+1e-6); fr=roda(i,t); xf=0 if i<2 or (n_mol(i) and n_mol(i-1)) else (.6 if CEN[i][1] is cena_capa else XF)     # entre planos do mesmo filme, corte seco
    if xf and t<INI[i]+xf: k=sm((t-INI[i])/xf); fr=cv2.addWeighted(roda(i-1,t),1-k,fr,k,0)
    if CEN[i][2] in(1,3): return fr
    if CEN[i][1] is not cena_card: fr=topo(fr,9)
    if CEN[i][1] is cena_perg: return fr                                    # a pergunta já está escrita na tela: sem legenda, inclusive na passagem para a cena seguinte
    return legenda(fr,tn,CH,y=1600 if CEN[i][1] is cena_card or (CEN[i-1][1] is cena_card and tn<TJ-.05) else 1290)
def faixa(a):
    i0,i1,out=a; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(quadro(i/30).tobytes())
    p.stdin.close(); p.wait(); return out
if __name__=='__main__':
    if os.environ.get('TESTT'):
        I=[]
        for s in os.environ['TESTT'].split(','): t=float(s); x=cv2.resize(quadro(t),(216,384),interpolation=cv2.INTER_AREA); cv2.putText(x,s,(4,380),0,.5,(0,255,255),1); I.append(x)
        while len(I)%9: I.append(I[0]*0)
        cv2.imwrite(M+'quadros.jpg',np.vstack([np.hstack(I[k:k+9]) for k in range(0,len(I),9)]),[1,90]); sys.exit()
    n=int(TP.novo(FIM)*30); c=[n*k//8 for k in range(9)]; so=os.environ.get('PARTES'); idx=[int(x) for x in so.split(',')] if so else range(8)
    with Pool(int(os.environ.get('NP',2))) as p: p.map(faixa,[(c[k],c[k+1],M+f'parte{k}.mp4') for k in idx],chunksize=1)
    open(M+'partes.txt','w').write(''.join(f"file '{M}parte{k}.mp4'\n" for k in range(8))); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',M+'partes.txt','-c','copy',sys.argv[1]],check=True); print('ok',n/30)
