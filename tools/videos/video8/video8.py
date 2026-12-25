# Vídeo 8 · Sessão 008 · "O mundo está ficando cinza". Texto do André, 25/12/2026.
# Trechos em /home/claude/v8/seg (cortes8.py), ilustrações em img/, card em card/, voz em narracao/. Nada desenhado por código: ilustração animada e trecho real.
# uso: python3 video8.py mudo.mp4      (TESTT=t1,t2,... gera uma folha em /home/claude/v8/quadros.jpg)
import os,sys,json,math,subprocess,difflib,re,unicodedata,cv2,numpy as np
from multiprocessing import Pool
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ+'/../lib'); sys.path.insert(0,AQ+'/../capas')
from pcf_visual import *
M='/home/claude/v8/'; cv2.setNumThreads(1)
AB,N1=2.4,14.62                      # abertura de cinema: duração e onde entra, no tempo da narração
def v(n): return n+(AB if n>=N1 else 0)
DUR_N=137.575; T_FIN=v(DUR_N)+.05; FIM=T_FIN+3.45; XF=.2
def _n(w): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',w.lower()).encode('ascii','ignore').decode())
def tokens():
    W_=json.load(open(AQ+'/narracao/palavras.json')); T=open(AQ+'/../../../docs/roteiros/video8-mundo-cinza.txt',encoding='utf8').read()
    T=T[T.index('[GANCHO'):]; S=[w for l in T.split('\n') if l and l[0]!='[' for w in l.split()]
    a=[_n(w) for w in S]; b=[_n(w[2]) for w in W_]; out=[]
    for op,i0,i1,j0,j1 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': out+=[[S[i],W_[j0+i-i0][0],W_[j0+i-i0][1]] for i in range(i0,i1)]
        elif i1>i0:
            t0=W_[j0][0] if j1>j0 else out[-1][2]; t1=W_[j1-1][1] if j1>j0 else t0+.3; t1=max(t1,t0+.1*(i1-i0)); L=[len(x)+1 for x in S[i0:i1]]; c=t0
            for x,l in zip(S[i0:i1],L): d=(t1-t0)*l/sum(L); out.append([x,c,c+d]); c+=d
    return [[re.sub(r'^"','“',w).replace('"','”').upper(),v(x),v(y)] for w,x,y in out]     # aspas curvas na legenda
TK=tokens(); CH=blocos_legenda(TK)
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
def ilus(n,ks,luz=None):          # ilustração com câmera por keyframes e, se houver, uma luz viva: luz=(ovais, função de t)
    def f(t):
        if n not in _AC: im=arte(n); _AC[n]=(im,oval(im,*luz[0]) if luz else None)
        im,m=_AC[n]; return grao(cheia(cam_k(brilho(im,m,luz[1](t)) if luz else im,ks,t)),t)
    return f
_lut=lambda g,k:np.clip(255*(np.arange(256)/255)**g*k,0,255).astype(np.uint8)
CLARO={**{n:_lut(.72,1.15) for n in('pl_carro','pl_moca','pl_beijo','pl_rosa','pl_olha')},**{n:_lut(.82,1.12) for n in('av_loki','av_surra','dl_duelo','pl_bomb','pl_time')}}
def moldura(n,tl,dur,cred,ini=0,rate=1.0):
    f=clipf(M+'seg/'+n+'.mp4',tl,rate,ini)
    if n in CLARO: f=cv2.LUT(f,CLARO[n])
    bg=cv2.resize(cv2.GaussianBlur(cover(f,270,480),(0,0),10),(W,H)); bg=cv2.convertScaleAbs(bg,alpha=.38)
    z=lerp(1.0,1.035,sm(tl/max(dur,.01))); fw_=int(1020*z)//2*2; fh_=int(fw_*f.shape[0]/f.shape[1])//2*2; x0=(W-fw_)//2; y0=690-fh_//2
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
        b=cv2.imread(ASSETS+'sala_cinema_base.png'); im=arte('10-capa')[459:1277]; Q=np.float32([(279,398),(1012,316),(1028,1000),(279,1000)])
        Mx=cv2.getPerspectiveTransform(np.float32([(0,0),(im.shape[1],0),(im.shape[1],im.shape[0]),(0,im.shape[0])]),Q); m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,Q.astype(np.int32),1.); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
        c=(b*(1-m)+cv2.warpPerspective(im,Mx,(W,H))*.95*m).astype(np.uint8); P=lambda z:cabecalho(Image.fromarray(cv2.cvtColor(z,cv2.COLOR_BGR2RGB)),'SESSÃO 008')
        U=lambda p:cv2.cvtColor(np.array(p),cv2.COLOR_RGB2BGR); _AB.update(a=U(P(b)),b=U(P(c)),c=U(titulo(P(c),'O mundo está','Ficando cinza')))
    tl=t-N1; fr=cv2.addWeighted(_AB['a'],1-sm((tl-.15)/.35),_AB['b'],sm((tl-.15)/.35),0); k=eo((tl-.6)/.35); fr=cv2.addWeighted(fr,1-k,_AB['c'],k,0)
    z=1+.05*sm(tl/AB); return cv2.warpAffine(fr,np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
def cena_valvula(t):
    if 'val' not in _AC: _AC['val']=arte('11-valvula')
    im=vapor(vapor(_AC['val'],t,735,825,330,-140,1.),t+.4,400,330,60,-300,.7); q=sm((t-59.4)/1.6)*(1-sm((t-61.2)/.3)); j=.0035*q
    return grao(cheia(cam_k(im,[(56.9,.24,.2,1.55),(58.7,.5,.47,1.3),(61.5,.58,.52,1.6)],t) if q<=0 else cam_k(im,[(56.9,.24+j*math.sin(t*71),.2,1.55),(58.7,.5+j*math.sin(t*71),.47+j*math.sin(t*83),1.3),(61.5,.58+j*math.sin(t*71),.52+j*math.sin(t*83),1.6)],t)),t)
def raio(t): return sum(math.exp(-(t-a)*7)*(t>=a) for a in (61.9,62.15,64.0,65.6,65.8,66.9))*.9
def falta(t):                        # marcação da prévia: some quando chegar o trecho
    fr=cover(cv2.imread(ASSETS+'fundo_quente_animacoes.png'),W,H,.5,.5,1.02)
    def dr(d,im): ctext(d,560,'FALTA ESTE TRECHO',font(BAR,84),GOLD+(255,)); ctext(d,680,'Não Olhe para Cima',font(BARB,54),PAPER+(255,)); ctext(d,760,'o programa de TV e a ex-mulher',font(INTR,36),PAPER+(200,))
    return pil(fr,dr)
_CI=cv2.imread(AQ+'/card/card_cor.png',cv2.IMREAD_UNCHANGED); _BQ=cv2.imread(ASSETS+'fundo_quente_animacoes.png'); N_CARD=118.5
def cena_card(n):
    tl=n-N_CARD; fr=cover(_BQ,W,H,.5,.5,1+.04*sm(tl/7)); e=eo(tl/.55); cw=int(930*(.96+.04*sm(tl/6))); ch=int(cw*_CI.shape[0]/_CI.shape[1]); c=cv2.resize(_CI,(cw,ch),interpolation=cv2.INTER_AREA)
    x0=(W-cw)//2; y0=715-ch//2+int(110*(1-e)); a=c[...,3:].astype(np.float32)/255*e; sh=np.zeros((H//4,W//4),np.uint8); cv2.rectangle(sh,(x0//4,y0//4+5),((x0+cw)//4,(y0+ch)//4+8),int(150*e),-1)
    fr=cv2.multiply(fr,cv2.merge([255-cv2.resize(cv2.GaussianBlur(sh,(0,0),7),(W,H))]*3),scale=1/255); r=fr[y0:y0+ch,x0:x0+cw]; fr[y0:y0+ch,x0:x0+cw]=(c[...,:3]*a+r*(1-a)).astype(np.uint8); return fr
PERG=[['Qual','filme'],['sempre','colore'],['o','seu','dia?']]; N_P0,N_P1=123.82,127.62; _PT=[x[1]-AB for x in TK if 125.2<=x[1]-AB<127.3]
def cena_perg(n):
    fr=cover(fundo_pergunta(),W,H,.5,.5,1+.05*sm((n-N_P0)/5))
    def dr(d,im):
        f=fw(FRA,128,700); y=520; k=0
        for ln in PERG:
            x=540-d.textlength(' '.join(ln),font=f)/2
            for w_ in ln:
                a=cl((n-_PT[min(k,len(_PT)-1)]+.06)/.16); col=GOLD if w_=='colore' else PAPER
                if a>0: d.text((x+3,y+4+int(16*(1-a))),w_,font=f,fill=(0,0,0,int(160*a))); d.text((x,y+int(16*(1-a))),w_,font=f,fill=col+(int(255*a),))
                x+=d.textlength(w_+' ',font=f); k+=1
            y+=156
    return pil(fr,dr)
CA,CD='Os Vingadores (2012)','Debi & Lóide (1994)'          # o filme do acervo fica em mistério: sem crédito
def mo(n,a,b,cred='',ini=0,rate=1.0):
    f=lambda t:moldura(n,t-a,b-a,cred,ini,rate); f.mol=True; return (a,f)
def cena_duelo(n):                   # a bengalada cai em "Um dá uma bengalada"; a rasteira, na pausa sem voz
    k=(n-71.5)*.753 if n<80.2 else 6.55+(n-80.2)*1.25; return moldura('dl_duelo',n-71.5,13.9,CD,k-(n-71.5))
cena_duelo.mol=True
LN=[(0,ilus('01-vitrine',[(0,.5,.5,1.0),(4.62,.62,.485,1.4)],([(.62,.49,.2,.07),(.55,.75,.12,.2)],lambda t:.12+.12*math.sin(t*2.6)))),
    (4.62,ilus('02-calculo-v2',[(4.62,.56,.5,1.02),(11.7,.56,.5,1.2),(14.4,.52,.495,2.05)]))]
L2=[(N1+.001,ilus('03-parede',[(N1,.5,.5,1.0),(17.0,.55,.48,1.08),(19.6,.78,.33,1.65),(21.3,.76,.36,1.6),(22.6,.2,.58,1.7),(24.5,.24,.6,1.6)],([(.75,.35,.13,.24),(.65,.64,.2,.05)],lambda t:.12+.13*math.sin(t*1.7)))),
 (24.4,ilus('04-lanchonete',[(24.4,.5,.5,1.0),(26.3,.28,.33,1.35),(29.4,.26,.36,1.75),(30.8,.47,.5,1.55),(32.0,.82,.42,1.9),(33.6,.82,.42,2.05)])),
 (33.6,ilus('06-ferramentas',[(33.6,.5,.5,1.0),(36.4,.505,.52,2.0)],([(.5,.45,.2,.3)],lambda t:.1+.08*math.sin(t*3)))),
 mo('av_caos',36.35,38.75,CA),mo('av_loki',38.75,41.05,CA),mo('av_surra',41.05,44.5,CA,0,1.95),
 (44.5,falta),
 (53.2,ilus('07-coadjuvante',[(53.2,.2,.42,1.75),(54.6,.24,.42,1.65),(56.95,.74,.42,1.6)],([(.6,.33,.2,.12),(.78,.54,.2,.04)],lambda t:.35*sm((t-54.9)/.3)))),
 (56.95,cena_valvula),(61.5,ilus('12-plateia',[(61.5,.5,.24,1.7),(63.4,.5,.3,1.5),(65.2,.505,.55,1.75),(67.6,.5,.5,1.0)],([(.52,.3,.4,.26)],raio))),
 mo('dl_banda1',67.65,70.2,CD,0,.55),mo('dl_banda2',70.2,71.5,CD,0,.55),(71.5,cena_duelo),
 (85.4,ilus('05-achados',[(85.4,.18,.33,2.1),(87.6,.36,.38,1.9),(89.6,.6,.36,1.9),(92.1,.5,.5,1.0)])),
 (92.1,ilus('08-carro-no-palco',[(92.1,.5,.38,1.75),(94.6,.5,.5,1.0)],([(.52,.3,.24,.2)],lambda t:.15+.12*math.sin(t*4)))),
 (94.6,ilus('09-caixa-de-musica',[(94.6,.8,.82,1.8),(96.6,.45,.62,1.45),(98.9,.5,.3,1.55),(101.2,.52,.3,1.75)])),
 mo('pl_time',101.2,104.25,'',0,.8),mo('pl_bomb',104.25,107.15,'',0,.92),mo('pl_rega',107.15,108.65,'',0,.48),
 mo('pl_tv',108.65,110.35,'',0,1.4),mo('pl_casa',110.35,111.75),mo('pl_carro',111.75,113.1),mo('pl_moca',113.1,114.4),mo('pl_beijo',114.4,115.5,'',0,.66),mo('pl_olha',115.5,116.55,'',0,.56),mo('pl_rosa',116.55,N_CARD,'',0,.4),
 (N_CARD,cena_card),(N_P0,cena_perg),
 (N_P1,ilus('05-achados-opcao-b',[(N_P1,.5,.5,1.0),(130.2,.72,.36,1.55),(132.6,.7,.42,1.75)])),
 (132.6,ilus('10-capa',[(132.6,.44,.56,2.0),(137.7,.5,.5,1.0)]))]
CEN=[(a,f,0) for a,f in LN]+[(N1,cena_cine,1)]+[(v(a) if a>N1+.01 else N1+AB,f,2) for a,f in L2]+[(T_FIN,None,3)]
INI=[c[0] for c in CEN]
def roda(i,t):
    a,f,k=CEN[i]; return tela_final(t-T_FIN) if k==3 else f(t if k<2 else t-AB)
def n_mol(i): return getattr(CEN[i][1],'mol',False)
def quadro(t):
    i=max(k for k,a in enumerate(INI) if a<=t+1e-6); fr=roda(i,t); xf=0 if i<2 or (n_mol(i) and n_mol(i-1)) else XF     # entre planos do mesmo filme, corte seco
    if xf and t<INI[i]+xf: k=sm((t-INI[i])/xf); fr=cv2.addWeighted(roda(i-1,t),1-k,fr,k,0)
    if CEN[i][2] in(1,3): return fr
    fr=topo(fr,8)
    if CEN[i][1] is cena_perg and t-AB>125.15: return fr
    return legenda(fr,t,CH,y=1420 if CEN[i][1] is cena_card else 1290)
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
    n=int(FIM*30); c=[n*k//8 for k in range(9)]; so=os.environ.get('PARTES'); idx=[int(x) for x in so.split(',')] if so else range(8)
    with Pool(2) as p: p.map(faixa,[(c[k],c[k+1],M+f'parte{k}.mp4') for k in idx],chunksize=1)
    open(M+'partes.txt','w').write(''.join(f"file '{M}parte{k}.mp4'\n" for k in range(8))); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',M+'partes.txt','-c','copy',sys.argv[1]],check=True); print('ok',n/30)
