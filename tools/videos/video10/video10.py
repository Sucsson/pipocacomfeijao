# Vídeo 10 · Sessão 010 · "Todo mundo quer ser galã". Texto aprovado pelo André em 31/12/2026.
# Trechos em /home/claude/v10/seg (cortes10.py), ilustrações do André em img/, card em assets/cards_padrao/video10.png, voz em narracao/. Nada desenhado por código: ilustração animada e trecho real.
# uso: python3 video10.py mudo.mp4      (TESTT=t1,t2,... no tempo do vídeo gera uma folha em /home/claude/v10/quadros.jpg)
import os,sys,json,math,subprocess,difflib,re,unicodedata,cv2,numpy as np
from multiprocessing import Pool
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ+'/../lib'); sys.path.insert(0,AQ+'/../capas'); sys.path.insert(0,AQ+'/..')
from pcf_visual import *
from tempo10 import DG,novo,velho
M='/home/claude/v10/'; cv2.setNumThreads(1)
AB,N1=2.4,17.5                       # abertura de cinema: duração e onde entra, no tempo da narração
def v(n): return n+(AB if n>=N1 else 0)
def _n(w): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',w.lower()).encode('ascii','ignore').decode())
def palavras():                     # texto do roteiro com o tempo da voz
    W_=json.load(open(AQ+'/narracao/palavras.json')); T=open(AQ+'/../../../docs/roteiros/video10-todo-mundo-quer-ser-gala.txt',encoding='utf8').read()
    S=[w for l in T[T.index('[GANCHO'):].split('\n') if l and l[0]!='[' for w in l.split()]; a=[_n(w) for w in S]; b=[_n(w[2]) for w in W_]; out=[]
    for op,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': out+=[[S[i],W_[j0+i-i0][0],W_[j0+i-i0][1]] for i in range(i0,i1)]
        elif i1>i0:
            t0=W_[j0][0] if j1>j0 else out[-1][2]; t1=max(W_[j1-1][1] if j1>j0 else t0+.3,t0+.1*(i1-i0)); L=[len(x)+1 for x in S[i0:i1]]; c=t0
            for x,l in zip(S[i0:i1],L): d=(t1-t0)*l/sum(L); out.append([x,c,c+d]); c+=d
    return out
PAL=palavras(); FALA=153.99; T_FIN=v(FALA)+.05; FIM=T_FIN+3.45; XF=.2
def tokens(): return [[re.sub(r'^"','“',w).replace('"','”').upper(),novo(v(x)),novo(v(y))] for w,x,y in PAL]
def blocos(tk):                      # quebra no fim da frase mesmo com aspas de fechamento
    o,c=[],[]
    for x in tk:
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
_TP=cv2.merge([cv2.convertScaleAbs(np.repeat((255*(1-.62*np.clip(1-(np.arange(H)-95)/150,0,1)*np.clip((np.arange(H)+60)/110,0,1)))[:,None],W,1).astype(np.uint8))]*3)     # o topo escurece de leve para a marca ficar legível sobre papel claro e lâmpadas
def ilus(n,ks,luz=None):          # ilustração com câmera por keyframes e, se houver, uma luz viva: luz=(ovais, função de t)
    def f(t):
        if n not in _AC: im=arte(n); _AC[n]=(im,oval(im,*luz[0]) if luz else None)
        im,m=_AC[n]; return grao(cheia(cam_k(brilho(im,m,luz[1](t)) if luz else im,ks,t)),t)
    return f
_lut=lambda g,k:np.clip(255*(np.arange(256)/255)**g*k,0,255).astype(np.uint8)
CLARO={**{n:_lut(.80,1.10) for n in('fe_livro','fe_abre','fe_bib')}}
def lento(n,tl,rate,ini):
    fr_=clip(M+'seg/'+n+'.mp4'); x=min(len(fr_)-1.001,max(0,(ini+tl*rate)*30)); i=int(x); k=x-i; d=lambda j:cv2.imdecode(fr_[min(j,len(fr_)-1)],cv2.IMREAD_COLOR)
    return d(int(round(x))) if k<.12 or rate>.95 or n[:2] in('fe','bn') else cv2.addWeighted(d(i),1-k,d(i+1),k,0)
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
        b=cv2.imread(ASSETS+'sala_cinema_base.png'); a=arte(15); h,w=a.shape[:2]; im=a[int(h*.12):int(h*.12)+int(w*.915)]; Q=np.float32([(279,398),(1012,316),(1028,1000),(279,1000)])
        Mx=cv2.getPerspectiveTransform(np.float32([(0,0),(im.shape[1],0),(im.shape[1],im.shape[0]),(0,im.shape[0])]),Q); m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,Q.astype(np.int32),1.); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
        c=(b*(1-m)+cv2.warpPerspective(im,Mx,(W,H),flags=cv2.INTER_AREA)*.95*m).astype(np.uint8); P=lambda z:cabecalho(Image.fromarray(cv2.cvtColor(z,cv2.COLOR_BGR2RGB)),'SESSÃO 010')
        U=lambda p:cv2.cvtColor(np.array(p),cv2.COLOR_RGB2BGR); _AB.update(a=U(P(b)),b=U(P(c)),c=U(titulo(P(c),'Todo mundo quer','ser galã')))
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
PERG=[['E','você,'],['tá','vivendo'],['o','papel'],['que','escolheu'],['ou','o','que'],['escreveram'],['pra','você?']]; PERG_HL=(2,3,5,6)     # em amarelo, só os dois blocos com as palavras-chave
N_P0,N_P1=128.75,133.12; _i=max(i for i,w in enumerate(PAL) if w[0]=='vivendo')-3; _PT=[w[1] for w in PAL[_i:_i+15]]
def cena_perg(n):
    fr=cover(fundo_pergunta(),W,H,.5,.5,1+.05*sm((n-N_P0)/5))
    def dr(d,im):
        f=fw(FRA,118,700); y=330; k=0
        for i,ln in enumerate(PERG):
            x=540-d.textlength(' '.join(ln),font=f)/2
            for w_ in ln:
                a=cl((n-_PT[k]+.06)/.16); col=GOLD if i in PERG_HL else PAPER
                if a>0: d.text((x+3,y+4+int(16*(1-a))),w_,font=f,fill=(0,0,0,int(160*a))); d.text((x,y+int(16*(1-a))),w_,font=f,fill=col+(int(255*a),))
                x+=d.textlength(w_+' ',font=f); k+=1
            y+=140
    return pil(fr,dr)
import cena_card_padrao as CP
N_CARD=124.4; CP.FAIXA[10]=(0,int((N_P0-N_CARD)*30)); CP.LEG['10']=[]
def cena_card(n): return CP.quadro(10,int(round((n-N_CARD)*30)))
CB,CA,CK='Branca de Neve e os Sete Anões (1937)','A Bela e a Fera (1991)','Barbie (2023)'
def mo(n,a,b,cred='',ini=0,rate=1.0,perto=1.0):
    f=lambda t:moldura(n,t-a,b-a,cred,ini,rate,perto); f.mol=True; f.gr=cred; return (a,f)
_lamp=lambda t:.10+.08*math.sin(t*2.3)
LN=[(0,luzes(1,[(0,.13,.25,2.3),(1.2,.15,.27,2.0),(2.6,.62,.36,1.55),(4.6,.66,.30,1.75),(7.0,.60,.40,1.25)])),
    (6.95,ilus(2,[(6.95,.95,.42,1.7),(8.4,.72,.38,1.55),(9.6,.5,.42,1.12),(10.2,.30,.36,1.4),(11.4,.74,.24,2.0),(12.6,.74,.21,2.25)],([(.78,.33,.17,.25)],lambda t:.08+.06*math.sin(t*1.9)))),
    (12.5,ilus(3,[(12.5,.5,.56,2.2),(14.3,.5,.52,1.7),(15.0,.5,.30,1.12),(17.6,.5,.28,1.25)],([(.52,.36,.15,.06),(.5,.56,.22,.06)],vela)))]
L2=[mo('bn_canta',N1+.001,20.5,CB,.3),mo('bn_perto',20.5,22.62,CB,.5),
 (22.62,ilus(4,[(22.62,.5,.45,1.05),(24.3,.45,.30,1.5),(26.2,.43,.25,2.3),(27.2,.45,.27,2.1),(29.3,.5,.66,1.25)],([(.46,.12,.16,.06),(.42,.32,.30,.16)],vela))),
 (29.15,ilus(5,[(29.15,.5,.12,1.6),(30.8,.5,.28,1.2),(31.8,.5,.36,1.15),(33.7,.51,.51,2.0)],([(.5,.10,.40,.10)],lambda t:.10+.08*math.sin(t*7.3)))),
 (33.62,ilus(6,[(33.62,.5,.42,1.0),(35.6,.57,.36,1.3),(38.4,.58,.14,2.1),(40.1,.58,.13,2.25)],([(.60,.05,.35,.06),(.58,.25,.22,.16)],lambda t:.07+.05*math.sin(t*1.7)))),
 (39.95,ilus(7,[(39.95,.24,.45,1.9),(41.9,.3,.52,1.55),(43.2,.76,.16,1.75),(45.2,.72,.26,1.45),(46.4,.5,.38,1.06),(48.0,.5,.36,1.1)],([(.2,.13,.14,.14),(.45,.3,.12,.10)],lambda t:.08+.06*math.sin(t*1.2)))),
 mo('fe_cara',47.8,51.5,CA,0,.95),mo('fe_mao',51.5,53.6,CA,0,.9),mo('fe_ave',53.6,55.3,CA,0,1.0),
 (55.2,ilus(17,[(55.2,.40,.33,2.0),(56.3,.42,.34,1.85),(57.1,.52,.46,1.2),(57.95,.52,.47,1.12)],([(.95,.31,.10,.08),(.10,.10,.14,.08)],vela))),
 mo('fe_livro',57.75,59.68,CA,1.6),mo('fe_abre',59.68,60.62,CA,.4),mo('fe_bib',60.62,62.5,CA,3.2,1.6),
 (62.5,neve(8,[(62.5,.62,.42,1.25),(64.6,.74,.38,1.55),(65.6,.45,.5,1.15),(67.2,.36,.52,1.45)])),
 mo('fe_salao',67.1,68.75,CA,.03,.68),mo('fe_danca',68.75,71.0,CA,0,.52),
 (71.0,ilus(9,[(71.0,.25,.38,1.55),(73.0,.4,.40,1.15),(74.1,.62,.38,1.3),(75.9,.80,.36,1.9)],([(.61,.40,.13,.07),(.55,.5,.32,.10)],vela))),
 mo('ke_sol',75.8,77.45,CK,0),mo('ke_olha',77.45,83.25,CK,.75,.94),mo('ke_praia',83.25,85.45,CK,.6),mo('ke_patins',85.45,86.38,CK),mo('ke_grupo',86.38,87.98,CK,.2),
 mo('ke_fala',87.98,91.05,CK,0,.78),mo('ke_grupo2',91.05,92.0,CK),mo('ke_cidade',92.0,92.95,CK,1.2),mo('ke_porta',92.95,94.05,CK,0),
 (94.05,ilus(10,[(94.05,.5,.40,1.0),(95.4,.45,.30,1.35),(97.2,.37,.24,1.9)],([(.5,.05,.22,.08)],lambda t:.10+.08*math.sin(t*2.0)))),
 mo('ke_monte',97.12,98.7,CK,.2),
 (98.7,ilus(11,[(98.7,.17,.30,2.1),(100.7,.2,.33,2.0),(101.3,.84,.58,2.0),(102.4,.84,.58,2.05),(103.8,.5,.36,1.12),(105.4,.5,.34,1.2),(107.2,.49,.24,1.9)],([(.14,.25,.12,.09),(.49,.46,.2,.10)],lambda t:.07+.05*math.sin(t*1.5)))),
 (107.05,ilus(12,[(107.05,.33,.66,1.9),(109.8,.36,.66,1.75),(112.0,.42,.60,1.45),(113.5,.55,.55,1.25),(115.8,.62,.30,1.35)],([(.31,.28,.16,.10)],lambda t:.05+.05*math.sin(t*1.3)))),
 (115.65,ilus(13,[(115.65,.5,.76,1.35),(117.5,.5,.70,1.45),(119.0,.5,.45,1.05),(120.6,.46,.30,1.7),(123.0,.45,.31,2.3),(124.5,.45,.30,2.35)],([(.62,.18,.07,.05),(.77,.24,.08,.09)],vela))),
 (N_CARD,cena_card),(N_P0,cena_perg),
 (N_P1,luzes(16,[(N_P1,.18,.35,1.35),(134.8,.45,.35,1.0),(136.6,.72,.42,1.5),(138.0,.73,.24,1.7),(139.2,.73,.22,1.9)])),
 (139.1,ilus(14,[(139.1,.84,.56,2.5),(139.9,.82,.55,2.35),(140.75,.17,.53,2.45),(141.75,.18,.53,2.3),(142.6,.49,.21,1.9),(143.9,.5,.34,1.1)],([(.13,.2,.2,.18),(.82,.1,.2,.12)],lambda t:.05+.04*math.sin(t*1.6)))),
 (143.8,ilus(18,[(143.8,.5,.36,1.0),(145.6,.5,.36,1.06),(147.4,.16,.34,1.75),(148.4,.18,.34,1.7),(150.6,.86,.36,1.75),(151.5,.84,.36,1.7),(154.1,.5,.34,2.3)],([(.5,.10,.09,.05),(.5,.37,.10,.12)],lambda t:.09+.07*math.sin(t*1.8))))]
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
    if CEN[i][1] is not cena_card: fr=topo(cv2.multiply(fr,_TP,scale=1/255) if not n_mol(i) else fr,10)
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
