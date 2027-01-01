# Vídeo 11 · Sessão 011 · "Sua segunda-feira começa na sexta". Texto aprovado pelo André em 31/12/2026. Compositor derivado de video10/video10.py.
# Trechos em /home/claude/v11/seg (cortes11.py), ilustrações do André em img/, card em assets/cards_padrao/video11.png, voz em narracao/. Nada desenhado por código: ilustração animada e trecho real.
# uso: python3 video11.py mudo.mp4      (TESTT=t1,t2,... no tempo do vídeo gera uma folha em /home/claude/v11/quadros.jpg)
import os,sys,json,math,subprocess,difflib,re,unicodedata,cv2,numpy as np
from multiprocessing import Pool
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ+'/../lib'); sys.path.insert(0,AQ+'/../capas'); sys.path.insert(0,AQ+'/..')
from pcf_visual import *
DG=0.; novo=velho=lambda t:t
M='/home/claude/v11/'; cv2.setNumThreads(1)
AB,N1=2.4,11.42                       # abertura de cinema: duração e onde entra, no tempo da narração
def v(n): return n+(AB if n>=N1 else 0)
def _n(w): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',w.lower()).encode('ascii','ignore').decode())
def palavras():                     # texto do roteiro com o tempo da voz
    W_=json.load(open(AQ+'/narracao/palavras.json')); T=open(AQ+'/../../../docs/roteiros/video11-segunda-comeca-na-sexta.txt',encoding='utf8').read()
    S=[w for l in T[T.index('[GANCHO'):].split('\n') if l and l[0]!='[' for w in l.split()]; a=[_n(w) for w in S]; b=[_n(w[2]) for w in W_]; out=[]
    for op,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': out+=[[S[i],W_[j0+i-i0][0],W_[j0+i-i0][1]] for i in range(i0,i1)]
        elif i1>i0:
            t0=W_[j0][0] if j1>j0 else out[-1][2]; t1=max(W_[j1-1][1] if j1>j0 else t0+.3,t0+.1*(i1-i0)); L=[len(x)+1 for x in S[i0:i1]]; c=t0
            for x,l in zip(S[i0:i1],L): d=(t1-t0)*l/sum(L); out.append([x,c,c+d]); c+=d
    return out
PAL=palavras(); FALA=148.23; T_FIN=v(FALA)+.05; FIM=T_FIN+3.45; XF=.2
def tokens(): return [[re.sub(r'^"','“',w).replace('"','”').upper(),novo(v(x)),novo(v(y))] for w,x,y in PAL]
def blocos(tk):                      # quebra no fim da frase mesmo com aspas de fechamento
    o,c=[],[]
    for x in tk:
        c.append(x)
        if len(c)>=3 or len(' '.join(y[0] for y in c))>15 or x[0].rstrip('”')[-1:] in '.,?!:': o.append(c); c=[]
    return o+([c] if c else [])
TK=tokens(); CH=blocos(TK)
# ---------- composição (igual ao vídeo 7) ----------
def arte(n): return cv2.imread(f'{AQ}/img/{n}.jpg')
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
_TP=cv2.merge([cv2.convertScaleAbs(np.repeat((255*(1-.62*np.clip(1-(np.arange(H)-95)/150,0,1)*np.clip((np.arange(H)+60)/110,0,1)))[:,None],W,1).astype(np.uint8))]*3)     # o topo escurece de leve para a marca ficar legível sobre papel claro e lâmpadas
def ilus(n,ks,luz=None):          # ilustração com câmera por keyframes e, se houver, uma luz viva: luz=(ovais, função de t)
    def f(t):
        if n not in _AC: im=arte(n); _AC[n]=(im,oval(im,*luz[0]) if luz else None)
        im,m=_AC[n]; return grao(cheia(cam_k(brilho(im,m,luz[1](t)) if luz else im,ks,t)),t)
    return f
_lut=lambda g,k:np.clip(255*(np.arange(256)/255)**g*k,0,255).astype(np.uint8)
CLARO={**{n:_lut(.72,1.15) for n in('pa_ri','pa_plateia','pa_limpo','pa_costas')},**{n:_lut(.86,1.06) for n in('pt_osso','pt_diretor','pa_festa')}}
def lento(n,tl,rate,ini):
    fr_=clip(M+'seg/'+n+'.mp4'); x=min(len(fr_)-1.001,max(0,(ini+tl*rate)*30)); i=int(x); k=x-i; d=lambda j:cv2.imdecode(fr_[min(j,len(fr_)-1)],cv2.IMREAD_COLOR)
    return d(int(round(x))) if k<.12 or rate>.95 else cv2.addWeighted(d(i),1-k,d(i+1),k,0)
MW,MH=1056,880; CX={}; INTEIRO=()
def moldura(n,tl,dur,cred,ini=0,rate=1.0,perto=1.0):
    f=lento(n,tl,rate,ini)
    if perto>1: h,w=f.shape[:2]; a,b=int(h/perto),int(w/perto); y=int((h-a)*.38); f=f[y:y+a,(w-b)//2:(w-b)//2+b]
    if n in CLARO: f=cv2.LUT(f,CLARO[n])
    h,w=f.shape[:2]; cw=min(w,int(round(h*MW/MH))); ch=min(h,int(round(w*MH/MW))); x=int((w-cw)*CX.get(n,.5)); y=int((h-ch)*.4); f=f[y:y+ch,x:x+cw]
    bg=cv2.resize(cv2.GaussianBlur(cover(f,270,480),(0,0),10),(W,H)); bg=cv2.convertScaleAbs(bg,alpha=.38)
    fw_,fh_=MW,MH; x0=(W-fw_)//2; y0=1190-fh_                 # medida única e parada (André, 31/12): a moldura não cresce no trecho nem muda de um para outro
    sh=np.zeros((H//4,W//4),np.uint8); cv2.rectangle(sh,(x0//4,y0//4+3),((x0+fw_)//4,(y0+fh_)//4+4),165,-1); bg=cv2.multiply(bg,cv2.merge([255-cv2.resize(cv2.GaussianBlur(sh,(0,0),5),(W,H))]*3),scale=1/255)
    bg[y0:y0+fh_,x0:x0+fw_]=cv2.resize(f,(fw_,fh_),interpolation=cv2.INTER_AREA); cv2.rectangle(bg,(x0-2,y0-2),(x0+fw_+1,y0+fh_+1),(60,170,225),3,cv2.LINE_AA)
    if cred:
        # crédito legível no celular sem disputar com a legenda (André, 31/12): 29 px, bege claro, sombra suave
        f_=font(INTR,29); reg=bg[y0+fh_+8:y0+fh_+60]; pim=Image.fromarray(cv2.cvtColor(reg,cv2.COLOR_BGR2RGB)); d_=ImageDraw.Draw(pim); xy=(x0+fw_-f_.getlength(cred)-6,5); d_.text((xy[0]+1,xy[1]+2),cred,font=f_,fill=(0,0,0)); d_.text(xy,cred,font=f_,fill=(204,194,175)); reg[:]=cv2.cvtColor(np.array(pim),cv2.COLOR_RGB2BGR)
    return bg
# ---------- cenas ----------
_AB={}
def cena_cine(t):
    if not _AB:
        from titulo_sem_selo import titulo,cabecalho
        b=cv2.imread(ASSETS+'sala_cinema_base.png'); a=arte('14-capa'); h,w=a.shape[:2]; im=a[int(h*.165):int(h*.165)+int(w*.915)]; Q=np.float32([(279,398),(1012,316),(1028,1000),(279,1000)])
        Mx=cv2.getPerspectiveTransform(np.float32([(0,0),(im.shape[1],0),(im.shape[1],im.shape[0]),(0,im.shape[0])]),Q); m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,Q.astype(np.int32),1.); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
        c=(b*(1-m)+cv2.warpPerspective(im,Mx,(W,H),flags=cv2.INTER_AREA)*.95*m).astype(np.uint8); P=lambda z:cabecalho(Image.fromarray(cv2.cvtColor(z,cv2.COLOR_BGR2RGB)),'SESSÃO 011')
        U=lambda p:cv2.cvtColor(np.array(p),cv2.COLOR_RGB2BGR); _AB.update(a=U(P(b)),b=U(P(c)),c=U(titulo(P(c),'Sua segunda-feira','começa na sexta')))
    tl=t-N1; fr=cv2.addWeighted(_AB['a'],1-sm((tl-.15)/.35),_AB['b'],sm((tl-.15)/.35),0); k=eo((tl-.6)/.35); fr=cv2.addWeighted(fr,1-k,_AB['c'],k,0)
    z=1+.05*sm(tl/AB); return cv2.warpAffine(fr,np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
def luzes(n,ks):                        # lâmpadas da própria ilustração cintilando em dois grupos
    def f(t):
        if ('lz',n) not in _AC:
            im=arte(n); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((hsv[...,2]>238)&(hsv[...,0]<34)&(hsv[...,1]>25)).astype(np.uint8)*255; m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),9)
            h,w=m.shape; q=((np.arange(w)[None]//95+np.arange(h)[:,None]//95)%2).astype(np.uint8)*255; q=cv2.GaussianBlur(q,(0,0),12); _AC['lz',n]=(im,cv2.merge([cv2.multiply(m,q,scale=1/255)]*3),cv2.merge([cv2.multiply(m,255-q,scale=1/255)]*3))
        im,a,b=_AC['lz',n]; return grao(cheia(cam_k(brilho(brilho(im,a,.16+.16*math.sin(t*4.2)),b,.16-.16*math.sin(t*4.2)),ks,t)),t)
    return f
def vela(t): return .12+.10*math.sin(t*9.1)+.07*math.sin(t*14.3+1)
def neve(n,ks):                         # a neve da ilustração ganha queda: flocos macios em três profundidades
    r=np.random.default_rng(10); F=[(r.random(),r.random(),r.uniform(.05,.13)*(1+k),1.6+1.5*k,r.random()*6,k) for k in range(3) for _ in range(34-9*k)]
    def f(t):
        if n not in _AC: _AC[n]=arte(n)
        im=_AC[n]; h,w=im.shape[:2]; m=np.zeros((h,w),np.uint8)
        for x,y,vel,ra,fa,k in F: cv2.circle(m,(int(((x+.018*math.sin(t*.9+fa)-t*.012*(k+1))%1)*w*16),int(((y+t*vel)%1)*h*16)),int(ra*16),150+25*k,-1,cv2.LINE_AA,4)
        m=cv2.GaussianBlur(m,(0,0),1.3); return grao(cheia(cam_k(cv2.add(im,cv2.merge([m]*3)),ks,t)),t)
    return f
PERG=[['Na','sua','casa,'],['quem','é','a'],['segunda-feira'],['e','quem','é','a'],['sexta-feira?']]; PERG_HL=(1,2,3,4)     # em amarelo, o bloco inteiro da pergunta
N_P0,N_P1=134.4,138.8; _i=max(i for i,w in enumerate(PAL) if w[0]=='casa,')-2; _PT=[w[1] for w in PAL[_i:_i+12]]
def cena_perg(n):
    fr=cover(fundo_pergunta(),W,H,.5,.5,1+.05*sm((n-N_P0)/5))
    def dr(d,im):
        f=fw(FRA,112,700); y=430; k=0
        for i,ln in enumerate(PERG):
            x=540-d.textlength(' '.join(ln),font=f)/2
            for w_ in ln:
                a=cl((n-_PT[k]+.06)/.16); col=GOLD if i in PERG_HL else PAPER
                if a>0: d.text((x+3,y+4+int(16*(1-a))),w_,font=f,fill=(0,0,0,int(160*a))); d.text((x,y+int(16*(1-a))),w_,font=f,fill=col+(int(255*a),))
                x+=d.textlength(w_+' ',font=f); k+=1
            y+=150
    return pil(fr,dr)
import cena_card_padrao as CP
N_CARD=128.98; CP.FAIXA[11]=(0,int((N_P0-N_CARD)*30)); CP.LEG['11']=[]
def cena_card(n): return CP.quadro(11,int(round((n-N_CARD)*30)))
CP_,CT='O Palhaço (2011)','Patch Adams: O Amor É Contagioso (1998)'
def mo(n,a,b,ini=0,rate=1.0,perto=1.0):
    cred=CP_ if n[:2]=='pa' else CT; f=lambda t:moldura(n,t-a,b-a,cred,ini,rate,perto); f.mol=True; f.gr=cred; return (a,f)
_so=mo('pa_so',44.08,47.38,rate=.53)[1]; _xx,_yy=np.meshgrid(np.linspace(-1,1,W),np.linspace(0,1,H))
def apaga(t):                      # "aí apaga a luz": o palco do próprio trecho escurece e sobra um resto de luz nele; moldura e crédito não escurecem (Agente 10, aprovado pelo André)
    f=_so(t); k=sm((t-44.62)/.35); m=1-k*(1-(.10+.62*np.exp(-((_xx+.02)/.26)**2-((_yy-.47)/.15)**2)))
    x0,y0=(W-MW)//2,1190-MH; B=np.zeros((H,W),np.uint8); cv2.rectangle(B,(x0-2,y0-2),(x0+MW+1,1191),255,3); m=np.where(B>0,1.,m)
    q=slice(1196,1250); m[q]=np.maximum(m[q],np.clip((f[q].max(2)-120.)/60,0,1)); return (f*m[...,None]).astype(np.uint8)
apaga.mol=True; apaga.gr=CP_
pisca=lambda t:.10+.07*math.sin(t*5.2)+.05*math.sin(t*8.7+1)
LN=[(0,ilus('01',[(0,.5,.40,1.95),(1.9,.5,.395,2.15),(2.7,.5,.40,1.5),(5.7,.5,.42,1.0)],([(.5,.392,.055,.032),(.5,.392,.11,.065)],lambda t:.20+.20*math.sin(t*4.4)))),
    (5.72,ilus('02',[(5.72,.5,.30,1.0),(7.4,.53,.48,1.3),(9.0,.56,.50,1.75),(11.5,.56,.50,1.95)],([(.57,.50,.10,.05)],lambda t:.06+.06*math.sin(t*2.1))))]
L2=[(N1+.001,ilus('03b',[(N1,.5,.18,1.0),(13.1,.5,.30,1.05),(14.6,.5,.33,1.2),(17.2,.5,.37,1.75),(19.0,.5,.375,1.95)],([(.5,.25,.20,.015),(.07,.16,.1,.05),(.96,.16,.1,.05)],lambda t:.10+(.10 if int(t*11)%17 in(0,2) else 0)))),
 (18.92,luzes('04',[(18.92,.44,.16,1.0),(20.3,.42,.28,1.1),(21.6,.37,.24,1.7),(22.6,.45,.30,1.5),(24.0,.66,.33,1.6),(25.1,.5,.32,1.1)])),
 (24.98,luzes('05',[(24.98,.5,.5,1.0),(26.8,.48,.36,1.25),(28.0,.46,.30,1.8),(28.6,.2,.27,1.55),(30.3,.84,.34,1.5)])),
 (30.22,ilus('06',[(30.22,.5,.60,1.0),(32.3,.56,.30,1.5),(33.6,.57,.235,2.5),(34.7,.57,.232,2.9)],([(.57,.23,.05,.05),(.57,.33,.06,.12)],lambda t:.14+.12*math.sin(t*2.4)))),
 mo('pa_dupla',34.55,37.22,rate=.87),mo('pa_zaira',37.22,39.82,rate=.84),mo('pa_cara',39.82,42.0,rate=.84),mo('pa_ri',42.0,43.2,rate=.88),mo('pa_plateia',43.2,44.08,rate=.64),(44.08,apaga),
 mo('pa_triste',47.38,50.58,ini=.2),mo('pa_limpo',50.58,51.62,rate=.78),
 (51.62,ilus('07',[(51.62,.70,.30,1.35),(53.1,.62,.32,1.3),(53.9,.26,.32,1.8),(54.9,.25,.325,1.95)],([(.1,.03,.2,.05)],lambda t:.05+.04*math.sin(t*1.8)))),
 mo('pa_onibus',54.78,57.02,rate=.85),mo('pa_moto',57.02,58.12,rate=.68),mo('pa_papel',58.12,59.5,rate=.92),mo('pa_balcao',59.5,61.05),mo('pa_vento',61.05,62.02),
 mo('pa_festa',62.02,63.05,rate=.76),mo('pa_ring',63.05,64.5,rate=.54),mo('pa_costas',64.5,66.72,rate=.62),
 (66.72,ilus('08',[(66.72,.30,.66,1.45),(68.0,.38,.42,1.3),(69.7,.72,.42,1.6)],([(.27,.64,.2,.07),(.8,.45,.16,.05)],pisca))),
 mo('pt_ala',69.62,71.92,ini=.5),mo('pt_entra',71.92,75.22,ini=.3),mo('pt_olha',75.22,76.02,ini=.2),mo('pt_bandeja',76.02,77.55),mo('pt_mao',77.55,78.75,ini=.35),mo('pt_vira',78.75,80.12,ini=.08),mo('pt_nariz',80.12,81.62,ini=.3),
 mo('pt_menina',81.62,82.95),mo('pt_riem',82.95,83.86),mo('pt_diretor',83.86,87.12,rate=.66),mo('pt_corredor',87.12,88.42,rate=.85),mo('pt_osso',88.42,90.88,rate=.65),mo('pt_nome',90.88,93.2,ini=1.95),mo('pt_mao_menina',93.2,95.92,ini=.35),
 (95.92,ilus('09',[(95.92,.5,.36,1.0),(97.1,.40,.36,1.12),(98.4,.22,.36,1.75),(100.1,.22,.49,1.8),(101.0,.66,.34,1.5),(102.2,.72,.36,1.55),(103.2,.90,.50,2.3),(104.7,.91,.50,2.5)],([(.95,.12,.16,.08)],lambda t:.07+.05*math.sin(t*1.9)))),
 (104.62,ilus('10',[(104.62,.30,.30,1.15),(106.6,.5,.38,1.1),(107.9,.70,.44,1.7),(108.9,.73,.40,2.0),(110.6,.75,.335,2.5)],([(.705,.452,.05,.03),(.705,.47,.10,.06)],lambda t:.18+.16*math.sin(t*3.6)))),
 (110.5,ilus('11',[(110.5,.25,.38,1.55),(111.9,.40,.38,1.35),(112.7,.48,.35,1.5),(114.1,.52,.37,1.3)],([(.47,.30,.18,.13)],lambda t:.10+.08*math.sin(t*2.6)))),
 (113.95,ilus('12',[(113.95,.12,.28,1.9),(114.9,.15,.28,1.85),(115.7,.86,.28,1.85),(116.4,.84,.28,1.8),(117.5,.5,.20,1.7),(118.8,.5,.36,1.05),(120.2,.5,.42,1.2),(121.9,.5,.37,2.0)])),
 (121.72,luzes('extra-palhaco',[(121.72,.48,.20,1.9),(122.5,.48,.22,1.7),(124.3,.5,.40,1.0)])),
 (124.2,ilus('13',[(124.2,.20,.30,1.5),(125.6,.72,.30,1.4),(126.5,.5,.50,1.35),(127.3,.5,.51,1.9),(129.1,.5,.51,2.15)],([(.51,.12,.25,.04),(.51,.37,.04,.05)],lambda t:.08+.06*math.sin(t*1.7)))),
 (N_CARD,cena_card),(N_P0,cena_perg),
 (N_P1,ilus('extra-cinema',[(N_P1,.60,.16,1.6),(140.6,.55,.22,1.3),(142.0,.5,.36,1.0),(144.1,.5,.37,1.08)],([(.62,.13,.34,.10)],lambda t:.07+.06*math.sin(t*7.1)+.03*math.sin(t*11.3)))),
 (143.95,ilus('03',[(143.95,.5,.36,1.0),(145.4,.5,.33,1.25),(148.4,.5,.30,1.85)],([(.5,.03,.3,.02)],lambda t:.06+.04*math.sin(t*2.))))]
CEN=[(a,f,0) for a,f in LN]+[(N1,cena_cine,1)]+[(v(a) if a>N1+.01 else N1+AB,f,2) for a,f in L2]+[(T_FIN,None,3)]
INI=[c[0] for c in CEN]
def roda(i,t):
    a,f,k=CEN[i]; return tela_final(t-T_FIN) if k==3 else f(t if k<2 else t-AB)
def n_mol(i): return getattr(CEN[i][1],'mol',False)
# a legenda não invade a cena vizinha: as palavras da pergunta só existem na própria pergunta, e as de antes do card não descem para o lugar da legenda do card
_c0,_q0,_q1=[novo(v(x)) for x in (N_CARD,N_P0,N_P1)]; CH_CENAS=[c for c in CH if not _q0-.05<=c[0][1]<_q1-.05]; CH_CARD=[c for c in CH if _c0-.05<=c[0][1]<_q0-.05]
def quadro(tn):
    t=velho(tn); i=max(k for k,a in enumerate(INI) if a<=t+1e-6); fr=roda(i,t); xf=0 if i in(0,3) or (n_mol(i) and n_mol(i-1)) or CEN[i-1][1] is cena_perg else XF
    if xf and t<INI[i]+xf: k=sm((t-INI[i])/xf); fr=cv2.addWeighted(roda(i-1,t),1-k,fr,k,0)
    if CEN[i][2] in(1,3): return fr
    if CEN[i][1] is not cena_card: fr=topo(cv2.multiply(fr,_TP,scale=1/255) if not n_mol(i) else fr,11)
    if CEN[i][1] is cena_perg: return fr            # a pergunta já está escrita na tela
    return legenda(fr,tn,CH_CARD,y=1600) if CEN[i][1] is cena_card else legenda(fr,tn,CH_CENAS,y=1290)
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
    n=int((FIM-DG)*30); c=[n*k//8 for k in range(9)]; so=os.environ.get('PARTES'); idx=[int(x) for x in so.split(',')] if so else range(8)
    with Pool(int(os.environ.get('NP',2))) as p: p.map(faixa,[(c[k],c[k+1],M+f'parte{k}.mp4') for k in idx],chunksize=1)
    open(M+'partes.txt','w').write(''.join(f"file '{M}parte{k}.mp4'\n" for k in range(8))); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',M+'partes.txt','-c','copy',sys.argv[1]],check=True); print('ok',n/30)
