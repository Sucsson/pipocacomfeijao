# Vídeo 7 · Sessão 007 · "O futuro tem 188 anos" (o cobrador do futuro). Texto do André, 22/12/2026.
# Trechos em /home/claude/v7/seg (cortes.py), ilustrações em arte/, voz em narracao/. Nada desenhado por código: ilustração animada e trecho real.
# uso: python3 video7.py saida.mp4        (TESTT=t1,t2,... gera quadros em /home/claude/v7/quadros)
import os,sys,json,math,subprocess,difflib,re,unicodedata,cv2,numpy as np
from multiprocessing import Pool
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ+'/../lib'); sys.path.insert(0,AQ+'/../capas')
from pcf_visual import *
M='/home/claude/v7/'; cv2.setNumThreads(1)
AB,PA=2.4,2.5                 # abertura de cinema e pausa da conta
N1,N2=15.45,113.0             # onde entram, no tempo da narração
def v(n): return n+(AB if n>=N1 else 0)+(PA if n>=N2 else 0)
DUR_N=131.95; T_FIN=v(DUR_N)+.05; FIM=T_FIN+3.45; XF=.22

# ---------- legenda: o texto do André com os tempos da voz ----------
def _n(w): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',w.lower()).encode('ascii','ignore').decode())
def tokens():
    W=json.load(open(AQ+'/narracao/palavras.json')); T=open(AQ+'/../../../docs/roteiros/video7-188-anos.txt').read()
    T=T[T.index('[GANCHO'):]; S=[w for l in T.split('\n') if l and l[0]!='[' for w in l.split()]
    a=[_n(w) for w in S]; b=[_n(w[2]) for w in W]; out=[]
    for op,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': out+=[[S[i],W[j0+i-i0][0],W[j0+i-i0][1]] for i in range(i0,i1)]
        elif i1>i0:
            t0=W[j0][0] if j1>j0 else out[-1][2]; t1=W[j1-1][1] if j1>j0 else (W[j0][0] if j0<len(W) else t0+.3); t1=max(t1,t0+.1*(i1-i0)); L=[len(x)+1 for x in S[i0:i1]]; c=t0
            for x,l in zip(S[i0:i1],L): d=(t1-t0)*l/sum(L); out.append([x,c,c+d]); c+=d
    return [[w.upper(),v(x),v(y)] for w,x,y in out]
CH=blocos_legenda(tokens())

# ---------- composição ----------
def arte(n): return cv2.imread(f'{AQ}/arte/{n}.png')
_FA=cv2.merge([(FULLA[...,0]*255).astype(np.uint8)]*3); _FI=cv2.multiply(255-_FA,np.full_like(_FA,1),scale=1); _ESC=cv2.multiply(_FI,np.full(_FA.shape,(14,11,12),np.uint8),scale=1/255)
def cheia(im):
    fr=np.empty((H,W,3),np.uint8); fr[:]=(14,11,12); fr[:FH]=cv2.add(cv2.multiply(im,_FA,scale=1/255),_ESC); return fr
def cam(src,cx,cy,z):       # câmera com precisão de subpixel: centro (0-1) e zoom sobre a ilustração
    h,w=src.shape[:2]; b=min(w/W,h/FH)/z; cw,ch=W*b,FH*b; x=min(max(cx*w-cw/2,0),w-cw); y=min(max(cy*h-ch/2,0),h-ch); s=1/b
    return cv2.warpAffine(src,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,FH),flags=cv2.INTER_CUBIC)
def cam_k(src,ks,t):        # keyframes (t,cx,cy,z)
    if t<=ks[0][0]: return cam(src,*ks[0][1:])
    for a,b in zip(ks,ks[1:]):
        if t<b[0]: k=sm((t-a[0])/(b[0]-a[0])); return cam(src,*[lerp(p,q,k) for p,q in zip(a[1:],b[1:])])
    return cam(src,*ks[-1][1:])
_G=[cv2.resize(np.random.default_rng(i).integers(0,9,(H//2,W//2),dtype=np.uint8),(W,H),interpolation=cv2.INTER_NEAREST) for i in range(6)]; _G=[cv2.merge([g]*3) for g in _G]
def grao(fr,t): return cv2.subtract(cv2.add(fr,_G[int(t*30)%6]),np.full_like(fr,4))
def brilho(im,masc,k):      # soma luz da própria cor da imagem onde a máscara pede
    return cv2.add(im,cv2.multiply(im,masc,scale=float(max(0,k))/255))
def oval(im,*os_):          # máscara suave de elipses (cx,cy,rx,ry) em pixels da imagem
    h,w=im.shape[:2]; m=np.zeros((h//4,w//4),np.uint8)
    for cx,cy,rx,ry in os_: cv2.ellipse(m,(int(cx/4),int(cy/4)),(int(rx/4),int(ry/4)),0,0,360,255,-1)
    return cv2.merge([cv2.resize(cv2.GaussianBlur(m,(0,0),max(6,min(o[2] for o in os_)/12)),(w,h))]*3)
_cl=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
_lut=lambda g,k:np.clip(255*(np.arange(256)/255)**g*k,0,255).astype(np.uint8)
CLARO={**{n:_lut(.8,1.12) for n in('ela_por','ela_bolso','ela_ri','ela_luz','ela_trem','na_malk','re_malk','na_cofre','re_cont','re_vulto')},**{n:_lut(.88,1.08) for n in('fi_marty','fi_tv','na_cid')}}
def moldura(n,tl,dur,cred,ini=0,rate=1.0):
    f=clipf(M+'seg/'+n+'.mp4',tl,rate,ini)
    if n in CLARO: f=cv2.LUT(f,CLARO[n])
    q=cv2.resize(f,(270,480*f.shape[1]//f.shape[1]),interpolation=cv2.INTER_AREA) if False else cover(f,270,480)
    bg=cv2.resize(cv2.GaussianBlur(q,(0,0),10),(W,H),interpolation=cv2.INTER_LINEAR); bg=cv2.convertScaleAbs(bg,alpha=.38)
    z=lerp(1.0,1.035,sm(tl/max(dur,.01))); fw_=1020*z; fh_=fw_*f.shape[0]/f.shape[1]
    if fh_>900*z: fw_*=900*z/fh_; fh_=900*z
    fw_=int(fw_)//2*2; fh_=int(fh_)//2*2; x0=(W-fw_)//2; y0=690-fh_//2
    sh=np.zeros((H//4,W//4),np.uint8); cv2.rectangle(sh,(x0//4,y0//4+3),((x0+fw_)//4,(y0+fh_)//4+4),165,-1); sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),5),(W,H)); bg=cv2.multiply(bg,cv2.merge([255-sh]*3),scale=1/255)
    bg[y0:y0+fh_,x0:x0+fw_]=cv2.resize(f,(fw_,fh_),interpolation=cv2.INTER_AREA if fw_<f.shape[1] else cv2.INTER_CUBIC)
    cv2.rectangle(bg,(x0-2,y0-2),(x0+fw_+1,y0+fh_+1),(60,170,225),3,cv2.LINE_AA)
    f_=font(INTR,21); reg=bg[y0+fh_+10:y0+fh_+50]; pim=Image.fromarray(cv2.cvtColor(reg,cv2.COLOR_BGR2RGB)); ImageDraw.Draw(pim).text((x0+fw_-f_.getlength(cred)-4,4),cred,font=f_,fill=(176,165,146)); reg[:]=cv2.cvtColor(np.array(pim),cv2.COLOR_RGB2BGR)
    return bg

# ---------- gancho ----------
A1=arte('01_telefone'); FIO=np.array([(340,362),(385,385),(440,400),(540,405),(620,394),(700,370),(780,345),(850,322),(905,302),(925,290),(905,274),(858,268),(870,260),(910,250)],np.float32)
_d=np.r_[0,np.cumsum(np.hypot(*np.diff(FIO,axis=0).T))]; _d/=_d[-1]
def cena_fone(t):
    im=A1; h,w=im.shape[:2]
    # a voz viaja pelo cabo: um pulso de luz sai do telefone e some na cidade; ninguém responde
    m=np.zeros((h//4,w//4),np.uint8)
    for k0 in (.55,1.7,4.4,6.4,7.9):
        u=(t-k0)/1.15
        if 0<u<1.25: x,y=np.interp(min(u,1),_d,FIO[:,0]),np.interp(min(u,1),_d,FIO[:,1]); r=(10 if u<1 else 26); cv2.circle(m,(int(x/4),int(y/4)),r,int(255*(1 if u<1 else (1.25-u)/.25)),-1)
    m=cv2.merge([cv2.resize(cv2.GaussianBlur(m,(0,0),7),(w,h))]*3); im=brilho(im,m,1.5)
    im=cv2.convertScaleAbs(im,alpha=1+.03*math.sin(t*8)*math.sin(t*2.7))
    return grao(cheia(cam_k(im,[(0,.60,.62,1.45),(1.6,.56,.50,1.12),(5.0,.62,.42,1.22),(8.9,.80,.22,1.95)],t)),t)
A2=arte('02_arquivo'); _L2=oval(A2,(610,560,150,160))
def cena_arq(t):
    im=brilho(A2,_L2,.25+.2*math.sin(t*5)*math.sin(t*1.9)); return grao(cheia(cam_k(im,[(8.7,.5,.62,1.0),(N1,.565,.44,1.75)],t)),t)
# ---------- abertura de cinema ----------
_AB={}
def cena_cine(t):
    if not _AB:
        from titulo_sem_selo import titulo,cabecalho
        b=cv2.imread(ASSETS+'sala_cinema_base.png'); im=arte('11_capa_cofre')[560:1470]; Q=np.float32([(279,398),(1012,316),(1028,1000),(279,1000)]); iw=int(im.shape[0]*760/660); x=max(0,(im.shape[1]-iw)//2); im=im[:,x:x+iw]
        Mx=cv2.getPerspectiveTransform(np.float32([(0,0),(im.shape[1],0),(im.shape[1],im.shape[0]),(0,im.shape[0])]),Q); m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,Q.astype(np.int32),1.); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
        c=(b*(1-m)+cv2.warpPerspective(im,Mx,(W,H))*.95*m).astype(np.uint8); P=lambda z:cabecalho(Image.fromarray(cv2.cvtColor(z,cv2.COLOR_BGR2RGB)),'SESSÃO 007')
        U=lambda p:cv2.cvtColor(np.array(p),cv2.COLOR_RGB2BGR); _AB.update(a=U(P(b)),b=U(P(c)),c=U(titulo(P(c),'O futuro tem','188 anos')))
    tl=t-N1; fr=cv2.addWeighted(_AB['a'],1-sm((tl-.15)/.35),_AB['b'],sm((tl-.15)/.35),0); k=eo((tl-.6)/.35); fr=cv2.addWeighted(fr,1-k,_AB['c'],k,0)
    z=1+.05*sm(tl/AB); return cv2.warpAffine(fr,np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
# ---------- ilustrações ----------
A3=arte('03_garagem'); _N3=oval(A3,(280,85,170,70)); _T3=oval(A3,(533,555,75,70)); _P3=oval(A3,(895,850,120,60))
def cena_garagem(n):
    im=brilho(A3,_N3,.5 if int(n*13)%7 in (0,3) else .05); im=brilho(im,_T3,.25+.12*math.sin(n*9)); im=brilho(im,_P3,.6*abs(math.sin(n*11)) if n<28.6 else 0)   # o motor de voar ainda pisca e desiste
    return grao(cheia(cam_k(im,[(26.9,.84,.56,2.0),(28.1,.78,.52,1.7),(29.3,.45,.44,1.18),(31,.45,.45,1.06)],n)),n)
from janelas7 import janelas
def cena_jan(n): return grao(cheia(janelas((n-48.75)/(52.55-48.75))),n)
A6=arte('06_conta_desce')
def cena_conta_desce(n): return grao(cheia(cam_k(A6,[(69.9,.62,.14,1.75),(71.0,.62,.15,1.7),(72.2,.45,.80,1.62),(73.5,.45,.83,1.5)],n)),n)
A7=arte('07_feira'); _T7=oval(A7,(342,675,175,155))
def cena_feira(n):
    im=A7
    al_=max(0,math.sin((n-84.6)*4.2))*sm((n-84.7)/.4)*(1-sm((n-87.3)/.5))      # o alarme da Guerra Fria pisca no planeta
    if al_>0: r=cv2.multiply(im,np.full_like(im,(70,70,255)),scale=1.35/255); im=cv2.add(cv2.multiply(im,255-cv2.convertScaleAbs(_T7,alpha=al_),scale=1/255),cv2.multiply(r,cv2.convertScaleAbs(_T7,alpha=al_),scale=1/255))
    return grao(cheia(cam_k(im,[(82.9,.33,.44,2.3),(86.4,.35,.45,2.0),(87.7,.66,.47,1.75),(89.0,.64,.48,1.6),(90.5,.5,.5,1.0),(93.3,.5,.5,1.05)],n)),n)
A8=arte('08_cofre'); _L8=oval(A8,(800,560,110,330),(690,900,160,50))
def cena_cofre(n): return grao(cheia(cam_k(brilho(A8,_L8,.35+.3*math.sin((n-106.3)*3)),[(106.3,.5,.55,1.0),(108.5,.54,.42,1.3)],n)),n)
A9=arte('09_pedreiro'); _L9=oval(A9,(830,520,60,250))
def vapor(im,t,x,y,e=1.):
    h,w=im.shape[:2]; m=np.zeros((h//4,w//4),np.uint8)
    for i in range(9):
        u=(t*.42+i/9)%1; cv2.circle(m,(int((x+16*math.sin(u*7+i))/4),int((y-150*u)/4)),int(3+9*u),int(70*e*math.sin(math.pi*u)),-1)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),4),(w,h)); return cv2.add(im,cv2.merge([cv2.convertScaleAbs(m,alpha=a) for a in(.75,.9,1.)]))
def cena_pedreiro(n): return grao(cheia(cam_k(brilho(vapor(A9,n,590,745),_L9,.25+.2*math.sin(n*2.6)),[(108.3,.5,.52,1.0),(110.6,.49,.47,1.12),(111.5,.46,.46,1.75),(113.2,.46,.46,1.85)],n)),n)
# ---------- a conta: a escrita aparece seguindo o lápis ----------
C12=arte('12_conta'); C13=arte('13_folha'); _g=cv2.absdiff(C12,C13); 
_ink=np.zeros(C12.shape[:2],np.uint8); cv2.fillPoly(_ink,[np.int32([(230,295),(810,295),(810,905),(230,905)])],255)
_b12=cv2.blur(cv2.inpaint(cv2.resize(C12,(262,374)),cv2.resize(cv2.dilate(((cv2.cvtColor(C12,cv2.COLOR_BGR2GRAY)<cv2.blur(cv2.cvtColor(C12,cv2.COLOR_BGR2GRAY),(61,61))-22)|(C12[...,2].astype(int)-C12[...,1]>120)).astype(np.uint8)*255&_ink,np.ones((13,13),np.uint8)),(262,374),interpolation=cv2.INTER_NEAREST),9,cv2.INPAINT_TELEA),(41,41)).astype(np.float32)
_b13=cv2.blur(cv2.resize(C13,(262,374)),(41,41)).astype(np.float32); FOLHA=np.clip(C13*cv2.resize(np.clip(_b12/np.maximum(_b13,2),.6,1.5),(C13.shape[1],C13.shape[0])),0,255).astype(np.uint8)
_y,_x=np.mgrid[0:C12.shape[0],0:C12.shape[1]].astype(np.float32); TR=np.full(C12.shape[:2],1e3,np.float32)
def _bl(x0,y0,x1,y1,a,b): s=(_x>=x0)&(_x<x1)&(_y>=y0)&(_y<y1); TR[s]=a+(b-a)*(_x[s]-x0+.12*(_y[s]-y0))/(x1-x0+.12*(y1-y0))
_bl(320,295,770,470,.15,.70); _bl(235,540,335,585,.80,.88); _bl(355,462,770,622,.92,1.42); _bl(235,618,810,672,1.50,1.68); _bl(430,672,745,850,1.75,2.10)
_ang=(np.arctan2(_y-770,_x-567)+math.pi*1.15)%(2*math.pi)/(2*math.pi); _r=np.hypot((_x-567)/228,(_y-770)/122); _verm=cv2.dilate(((C12[...,2].astype(int)-C12[...,1]>85)&(_r>.8)&(_r<1.25)).astype(np.uint8),np.ones((9,9),np.uint8))>0; TR[_verm]=2.18+.42*_ang[_verm]
_F0=cv2.GaussianBlur(C12,(0,0),.1) if False else C12
def cena_conta(t):          # tempo de vídeo
    tl=t-T_CONTA; a=np.clip((tl-TR)/.05,0,1); a=cv2.GaussianBlur((a*255).astype(np.uint8),(0,0),1.2); m=cv2.merge([a]*3); im=cv2.add(cv2.multiply(C12,m,scale=1/255),cv2.multiply(FOLHA,255-m,scale=1/255))
    j=.0015*math.sin(tl*9); return grao(cheia(cam_k(im,[(0,.52+j,.36,1.18),(1.6,.52+j,.40,1.28),(2.6,.54,.47,1.5),(3,.54,.48,1.52)],tl)),t)
T_CONTA=v(N2-.001)-.25; 
# ---------- card trancado ----------
_CI=cv2.imread(AQ+'/card100.png',cv2.IMREAD_UNCHANGED); _BQ=cv2.imread(ASSETS+'fundo_quente_animacoes.png')
def cena_card(n):
    tl=n-113.2; fr=cover(_BQ,W,H,.5,.5,1+.04*sm(tl/7)); e=eo(tl/.55); s=.90*(.95+.05*sm(tl/6)); cw=int(1014*s); ch=int(cw*_CI.shape[0]/_CI.shape[1]); c=cv2.resize(_CI,(cw,ch),interpolation=cv2.INTER_AREA)
    dx=0
    if 118.0<n<118.7: dx=int(16*math.sin((n-118.0)*48)*math.exp(-(n-118.0)*5))      # tenta abrir, não abre
    x0=(W-cw)//2+dx; y0=690-ch//2+int(110*(1-e)); a=c[...,3:].astype(np.float32)/255*e; sh=np.zeros((H//4,W//4),np.uint8); cv2.rectangle(sh,(x0//4,y0//4+5),((x0+cw)//4,(y0+ch)//4+8),int(150*e),-1)
    fr=cv2.multiply(fr,cv2.merge([255-cv2.resize(cv2.GaussianBlur(sh,(0,0),7),(W,H))]*3),scale=1/255); r=fr[y0:y0+ch,x0:x0+cw]; fr[y0:y0+ch,x0:x0+cw]=(c[...,:3]*a+r*(1-a)).astype(np.uint8); return fr
A10=arte('10_amigos'); _L10=oval(A10,(670,540,170,270))
def cena_amigos(n): return grao(cheia(cam_k(brilho(A10,_L10,.18+.16*math.sin(n*2.1)),[(119.3,.64,.36,2.1),(121.2,.62,.38,1.9),(123.0,.42,.68,1.55),(125.6,.60,.70,1.5),(128.6,.5,.52,1.04),(132,.5,.5,1.0)],n)),n)

CB,CE,CM,CP,CC='De Volta para o Futuro 2 (1989)','Ela (2013)','Metrópolis (1927), de Fritz Lang','O Planeta dos Macacos (1968)','100 Years, teaser oficial (2015)'
def mo(n,a,b,cred,ini=0,rate=1.0): return (a,lambda t:moldura(n,t-a,b-a,cred,ini,rate))
LN=[(0,cena_fone),(8.7,cena_arq)]                               # antes da abertura (tempo = narração)
L2=[mo('hv_beco',N1,18.75,CB,.3),mo('hv_carro',18.75,20.9,CB,.55),mo('hb_skate',20.9,22.15,CB,.5),mo('la_tenis',22.15,23.95,CB,1.75),mo('fi_marty',23.95,25.6,CB,.1),mo('fi_tv',25.6,27.0,CB,.7),(27.0,cena_garagem),
 mo('ela_por',30.85,34.2,CE,2.3),mo('ela_bolso',34.2,36.95,CE,1.2),mo('ela_ri',36.95,39.2,CE,3.0),mo('ela_deita',39.2,42.95,CE),mo('ela_luz',42.95,46.0,CE,.4),mo('ela_trem',46.0,48.8,CE,1.0),(48.8,cena_jan),
 mo('me_trem',52.5,56.4,CM,.6),mo('me_cid',56.4,60.6,CM,1.2),mo('me_rua',60.6,62.75,CM,.5),mo('me_torre',62.75,65.45,CM,2.0),mo('sh_marcha',65.45,67.6,CM,2.9),mo('sh_elev',67.6,69.95,CM,3.0),(69.95,cena_conta_desce),
 mo('mad_agua',73.4,76.15,CP,0,.82),mo('mad_homem',76.15,78.15,CP,0,.95),mo('mad_fim',78.15,81.95,CP,0,.57),mo('mad_ri',81.95,83.05,CP,.35),(83.05,cena_feira),
 mo('na_cid',93.15,96.7,CC,1.3),mo('na_malk',96.7,97.8,CC,3.75),mo('re_malk',97.8,101.35,CC,.55,.92),mo('na_cofre',101.35,103.0,CC,3.1),mo('re_cont',103.0,104.7,CC,3.55),mo('re_vulto',104.7,106.4,CC,3.25),(106.4,cena_cofre),(108.4,cena_pedreiro)]
CEN=[(a,f,'n') for a,f in LN]+[(N1,cena_cine,'c')]+[(v(a),f,'2') for a,f in L2]+[(T_CONTA,cena_conta,'v'),(v(113.25),cena_card,'3'),(v(119.35),cena_amigos,'3'),(T_FIN,None,'f')]
def roda(i,t):
    a,f,k=CEN[i]; return tela_final(t-T_FIN) if k=='f' else f(t if k in 'ncv' else t-AB-(PA if k=='3' else 0))
INI=[c[0] for c in CEN]; SECO={'hv_carro'}
def quadro(t):
    i=max(k for k,a in enumerate(INI) if a<=t+1e-6); fr=roda(i,t)
    if i and t<INI[i]+XF: k=sm((t-INI[i])/XF); fr=cv2.addWeighted(roda(i-1,t),1-k,fr,k,0)     # fusão com os dois planos em movimento
    if CEN[i][2]=='c' or (CEN[i][2]=='f'): return fr
    fr=topo(fr,7); return legenda(fr,t,CH,y=1290)
def faixa(a):
    i0,i1,out=a; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(quadro(i/30).tobytes())
    p.stdin.close(); p.wait(); return out
if __name__=='__main__':
    if os.environ.get('TESTT'):
        import time
        for s in os.environ['TESTT'].split(','): z=time.time(); cv2.imwrite(M+f'quadros/q_{float(s):07.2f}.jpg',quadro(float(s)),[1,88]); print(s,round(time.time()-z,2))
        sys.exit()
    n=int(FIM*30); c=[n*k//6 for k in range(7)]
    with Pool(2) as p: P=p.map(faixa,[(c[k],c[k+1],M+f'parte{k}.mp4') for k in range(6)],chunksize=1)
    open(M+'partes.txt','w').write(''.join(f"file '{q}'\n" for q in P)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',M+'partes.txt','-c','copy',sys.argv[1]],check=True); print('ok',n/30)
