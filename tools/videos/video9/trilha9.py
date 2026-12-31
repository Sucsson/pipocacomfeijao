# Vídeo 9 · 3 propostas de trilha, pela mesma sequência de sensações. Tempos = tempo do VÍDEO. Instrumentos gravados de verdade: VSCO 2 CE (CC0).
# A "A cantiga": a cantiga de mãe do gancho é a melodia do vídeo inteiro. No grupo ela vira uníssono, no quartel vira marcha, na seita fica linda demais; no fim, volta para casa.
# B "O compasso": sem melodia. Um passo que ninguém questiona, e cada virada põe mais gente andando nele.
# C "Banco": faixas prontas do banco (Eleven, dez/2026) e da Meta Sound Collection; na seita, a música mais ensolarada do vídeo.
# uso: python3 trilha9.py A|B|C saida.wav      depois: python3 mix9.py A|B|C
import sys, os, numpy as np, soundfile as sf
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQ,AQ+'/../video8',AQ+'/../video7',AQ+'/../lib']
import trilha_sensacoes as ts
from trilha_sensacoes import ac, anda, sala
from trilha_tema import Pista, SR, m, filt, bumbo, timpano, caixa, pand, chocalho, madeira
import tempo9 as TP
AB,N1=2.4,14.62; FALA=TP.FALAV; FIM=FALA+AB+.05+3.45; T=lambda n:n+(AB if n>=N1 else 0)     # partitura nos tempos antigos
W=TP.novo; FIMN=W(FIM); N=int(FIMN*SR)                                                      # e gravada nos tempos da voz nova
CAT=[ # (início, nome, sensação, nível em relação à voz (dB), quanto a voz abaixa a música (dB), fusão de entrada)
 (0.,'casa','graça: bronca de mãe',-6,7,0),(10.1,'janela','curiosidade: a pergunta fica no ar',-7,7,.5),(14.62,'abertura','convite: a casa do canal',-3.5,7,.2),
 (17.02,'sala','estranheza educada',-8,8,.4),(30.75,'esquerda','constrangimento: um por um',-6,6,.15),(36.15,'sombra','incômodo: a sombra cede',-8,8,.5),(46.5,'pertencer','alívio: é só uma linha',-6,7,.4),
 (49.05,'botao','tensão que sobe a cada botão',-7,7,.12),(58.95,'silencio','frio: ele parou de gritar',-9,7,.12),(63.55,'jaleco','autoridade vazia',-8,8,.4),(71.68,'quartel','ordem: marcha',-5,6,.05),(79.5,'umso','isolado: menos um',-6,7,.08),
 (82.6,'noite','ameaça muda',-8,7,.3),(89.3,'obedecer','a ordem amolece',-6,7,.3),(92.25,'familia','aconchego bonito demais',-6,7,.5),(106.6,'manda','o chão some',-7,7,.15),(110.1,'xis','devoção',-8,8,.4),(117.0,'acreditar','grandeza perturbadora',-5,7,.4),
 (121.55,'escola','expectativa: e se fosse aqui',-7,7,.3),(131.6,'semana','um dia de cada vez, cada vez mais iguais',-6,7,.1),(139.2,'ela','isolamento: o problema é ela',-7,7,.1),(142.05,'card','mistério',-7,8,.4),
 (145.9,'rampa','descida: cada verbo, um degrau',-5,7,.3),(154.55,'mae','volta para casa',-6,7,.4),(156.95,'fecho','o mesmo clima da mãe, até o fim',-6.5,7,.9)]
VIR=[(W(c[0]),c[1]) for c in CAT]; ALVO={c[1]:c[3] for c in CAT}; CEDE={c[1]:c[4] for c in CAT}
EXATO=('esquerda','botao','rampa')                         # partes presas às palavras: tempo palavra a palavra; nas outras, o andamento fica constante
TOM=dict(quartel=-2,umso=-2,familia=3,manda=3)                # muda de tom ao entrar no quartel e na seita, para não soar uma música só
class Tom(Pista):
    tr=0
    def n(s,nome,t,n,*a,**k): Pista.n(s,nome,t,m(n)+s.tr,*a,**k)
    def poe(s,t,x,g=1.,pan=0.): Pista.poe(s,s.w(t),x,g,pan)
def cresce(P,t0,t1,a=-14.,b=0.): x=np.arange(len(P.y))/SR+P.t0; P.y*=(10**(np.interp(x,[P.w(t0),P.w(t1)],[a,b])/20))[:,None]
ESQ=[x+AB for x in (28.42,29.16,29.86,30.54)]; APERTA=[T(x) for x in (50.48,53.66,55.62)]
# a cantiga: três descidas e um pouso, em ré
C1='A4:1 B4:.5 A4:.5 F#4:1'; C2='G4:1 A4:.5 G4:.5 E4:1'; C3='F#4:1 G4:.5 F#4:.5 D4:1'; C4='E4:1.5 F#4:.5 D4:1'; CANT=' '.join((C1,C2,C3,C4))
MEN=CANT.replace('F#4','F4').replace('B4','A#4')
def valsa(P,a,b,be,insts,f,acs='D G Em D'):
    A=dict(D=('D3','F#4','A4'),G=('G2','D4','B4'),Em=('E3','G4','B4'),A=('A2','E4','G4'),Dm=('D3','F4','A4'),Gm=('G2','D4','A#4'),Bb=('A#2','D4','F4'),Bm=('B2','D4','F#4')); q=acs.split(); t=a; k=0
    while t<b-.12:
        r,x,y=A[q[k%len(q)]]; P.n(insts[0],t,r,be*.9,f,-.15)
        for j in(1,2):
            if t+j*be<b-.05: P.n(insts[1],t+j*be,x,be*.6,f*.75,.2); P.n(insts[1],t+j*be,y,be*.6,f*.7,.3)
        t+=3*be; k+=1
class A_:
    def casa(P,a,b):
        be=.42; valsa(P,.05,9.9,be,('baixo','viola_pizz'),.5,'D G D A'); P.frase('clar',.05,CANT,be,.55,.1); P.frase('fag_st',5.09,'D3:1 E3:.5 D3:.5 B2:1 C3:1 D3:.5 C3:.5 A2:1',be,.5,-.25)
        P.frase('clar_st',5.09,C1+' '+C2,be,.5,.2)
        for j,x in enumerate('A5 G5 F#5 D5'.split()): P.n('glock',8.95+j*.16,x,.8,.36,.3)      # olhos revirando
    def janela(P,a,b):
        ac(P,'viola/A3 cello/D3',a,4.4,.32,1600); P.frase('harpa',a+.1,'A4:1 B4:.5 A4:.5 G#4:2',.4,.5,.2); P.frase('harpa',12.35,'A4:.5 B4:.5 D5:.5 G#5:2',.4,.55,.2); P.n('glock',13.85,'G#5',1.4,.36,.3)
    def sala(P,a,b):
        be=.34; anda(P,'marimba',a+.05,b-.1,be,'D3 - A3 F#4 - A3 E4 -',.5,-.2); anda(P,'baixo',a+.05,b-.1,be*4,'D2 D2 E2 A1',.5)
        P.frase('clar',18.0,C1,be*1.4,.42,.2); P.frase('fag_st',22.9,'F#3:.5 A3:.5 D4:1',be,.5,-.2); P.n('glock',26.5,'D5',1.,.4,.3); P.n('clar_st',27.36,'A4',.2,.5,.2); P.frase('harpa',28.4,'A4:.5 G4:.5 E4:1',.34,.42,.2)
    def esquerda(P,a,b):
        for t,i,x in zip(ESQ,('fag_st','clar_st','trompa_st','oboe_st'),('A3','A4','A4','A5')): P.n(i,t,x,.22,.72,.0); P.n('viola_pizz',t,'A3',.3,.55); P.n('baixo',t,'A1',.4,.5)
        P.n('cello_trem',33.6,'A3',2.5,.3,-.1,1400,.6); P.n('piano',34.55,'A3',1.2,.5); P.n('piano',35.45,'G#3',1.2,.5)
    def sombra(P,a,b):
        be=.62; ac(P,'cello/D3 baixo_arco/D2',a,5.,.34,1000); ac(P,'cello/A#2 baixo_arco/A#1',41.1,5.2,.36,1000)
        P.frase('viola',a+.2,'A3:1 A#3:.5 A3:.5 F3:1 G3:1 A3:.5 G3:.5 E3:1',be,.42,.2,abafa=1700); P.frase('cello',41.3,'F3:1 G3:.5 F3:.5 D3:1 E3:1.5 F3:.5 D3:1',be,.46,-.2,abafa=1500); P.frase('clar',41.3,'F4:1 G4:.5 F4:.5 D4:1 E4:1.5 F4:.5 D4:1',be,.36,.2)
    def pertencer(P,a,b): ac(P,'viola/A3 viola/F#4 cello/D3',a,2.4,.4,2200,.4); P.frase('harpa',a+.05,'F#4:1 G4:.5 F#4:.5 D4:2',.34,.55,.2); P.n('baixo',a+1.05,'D2',1,.55)
    def botao(P,a,b):
        anda(P,'cello_spic',a+.05,b,.21,'D3 D3 F3 D3 D3 D#3 D3 D3',.5,-.2,'95556555'); anda(P,'baixo',a+.05,b,.84,'D2',.5); anda(P,'viola_spic',54.95,b,.21,'- A3 - A3 - G#3 - A3',.42,.2); anda(P,'violino_pizz',57.0,b,.21,'D5 - D#5 -',.4,.3)
        for i,t in enumerate(APERTA): ac(P,f"piano/{('D2','D#2','E2')[i]} piano/{('D3','D#3','E3')[i]} trb_st/{('D3','D#3','E3')[i]}",t,.6,.72,2600,0); bumbo(P,t,.55+.15*i)
    def silencio(P,a,b): P.n('piano',59.1,'D2',3,.62); P.n('cello_trem',59.2,'D3',4.4,.3,-.1,900,.3); P.n('viola',60.4,'D#4',3.2,.26,.2,1500,.6); P.n('glock',62.1,'A5',1.4,.3,.3)
    def jaleco(P,a,b):
        for k,t in enumerate(np.arange(a+.05,b-.6,1.0)): P.n('piano',t,('D3','A2')[k%2],.9,.4,-.1)
        ac(P,'cello/D3 viola/A3',a,4,.3,1100); P.frase('oboe',64.1,'A4:1 A#4:.5 A4:.5 F4:2',.5,.3,.2); ac(P,'cello/A#2 viola/F3',67.9,3.8,.32,1100); P.frase('oboe',68.2,'G4:1 A4:.5 G4:.5 E4:2',.5,.3,.2)
    def quartel(P,a,b):
        be=.36; t=a+.02; k=0
        while t<b-.05: caixa(P,t,.8 if k%2==0 else .5); k%4==3 and [caixa(P,t+be*j/3,.35) for j in(1,2)]; k%2==0 and (bumbo(P,t,.6),P.n('tuba',t,('D2','A1')[k//2%2],.25,.65)); t+=be; k+=1
        P.frase('trompa_st',a+.02,'A3:1 A#3:.5 A3:.5 F3:1 F3:1 G3:1 A3:.5 G3:.5 E3:1 E3:1',be,.72,-.1); P.frase('trb_st',a+.02,'A2:1 A#2:.5 A2:.5 F2:1 F2:1 G2:1 A2:.5 G2:.5 E2:1 E2:1',be,.66,.25)
        P.frase('trompa',a+.02+8*be,'F3:1 G3:.5 F3:.5 D3:2 E3:1.5 F3:.5 D3:2',be,.6,-.1); P.frase('trp_st',a+.02+8*be,'F4:1 G4:.5 F4:.5 D4:2 E4:1.5 F4:.5 D4:2',be,.55,.2)
    def umso(P,a,b): P.frase('fag',a+.05,'F3:1 E3:.5 D3:1.5',.34,.5,-.1); P.n('cello_trem',80.4,'D3',2.2,.4,.1,1300,.3); [(bumbo(P,t,.75),P.n('trb_st',t,'D2',.2,.65),caixa(P,t,.7)) for t in (81.6,81.96,82.32)]
    def noite(P,a,b):
        ac(P,'cello_trem/D3 baixo_trem/D2',a,4.8,.42,1100,0); [bumbo(P,t+d,.42*g) for t in np.arange(a+.3,87.5,1.15) for d,g in((0,1),(.26,.7))]; P.frase('clar',84.3,'A3:1 A#3:.5 A3:.5 F3:2',.55,.3,.2); P.n('piano',87.75,'D2',1.6,.62); P.n('viola',87.8,'G#3',1.5,.26,.1,1200)
    def obedecer(P,a,b): ac(P,'cello/D3 viola/A3',a,1.4,.36,1500); [caixa(P,a+.1+j*.36,.4-.08*j) for j in range(4)]; ac(P,'cello/D3 viola/A3 viola/F#4',90.8,1.8,.4,2400,.5); P.frase('harpa',90.85,'D4:.5 F#4:.5 A4:.5 D5:1.5',.26,.55,.2)
    def familia(P,a,b):
        be=.40; valsa(P,a+.05,b,be,('baixo','harpa'),.5,'D G Em A Bm G Em A'); P.frase('flauta',a+.05,CANT,be,.55,.15); P.frase('flauta',a+.05+12*be,CANT,be,.58,.15); P.frase('viola',a+.05+12*be,CANT,be,.4,-.2,-5,abafa=2400)
        P.frase('violino',a+.05+24*be,C1+' '+C2,be,.5,.0,abafa=3600); P.frase('flauta',a+.05+24*be,C1+' '+C2,be,.5,.2); ac(P,'viola/A3 viola/F#4 cello/D3',a,7,.26,1800); ac(P,'viola/B3 viola/G4 cello/G3',a+7,7.2,.28,2000); pand(P,a+.45,.3)
    def manda(P,a,b): P.frase('glock',a+.1,'A4:1 B4:.5 A4:1',.42,.38,.2); P.n('baixo_trem',108.05,'D2',2.6,.5,0,900,.4); P.n('piano',108.12,'D1',2.6,.75); P.n('viola',108.6,'D#4',1.7,.3,.2,1500,.5)
    def xis(P,a,b):
        be=.5; P.frase('glock',a+.1,MEN,be,.4,.25); P.frase('harpa',a+.1,MEN,be,.4,-.2,-12); ac(P,'cello_trem/D3 viola/F3',a,3.4,.34,1300,0); ac(P,'cello_trem/A#2 viola/D3',113.5,3.6,.36,1300,0)
    def acreditar(P,a,b):
        be=.38; P.frase('violino',a+.05,CANT,be,.62,.0,0); P.frase('trompa',a+.05,CANT,be,.6,-.2,-12); P.frase('viola',a+.05,CANT,be,.5,.25,-5)
        for t,q in((a,'cello/D3 viola/A3 baixo_arco/D2'),(a+3*be,'cello/G2 viola/B3 baixo_arco/G1'),(a+6*be,'cello/B2 viola/F#3 baixo_arco/B1'),(a+9*be,'cello/A2 viola/E3 baixo_arco/A1')): ac(P,q,t,3*be+.1,.5,2400,.1); timpano(P,t+.05,q[6:8],.45)
    def escola(P,a,b):
        be=.27; anda(P,'marimba',a+.05,b-.05,be,'D3 A3 D4 A3 F3 A3 D4 A3',.44,-.2); anda(P,'baixo',a+.05,b-.05,be*8,'D2 A#1 G1 A1',.5); P.frase('clar',a+.3,'A4:1 A#4:.5 A4:.5 F4:2',.54,.36,.2); P.frase('viola',126.0,'F4:1 G4:.5 F4:.5 D4:2',.54,.34,.2); P.frase('oboe',129.8,'A4:.5 A#4:.5 A4:1',.4,.38,.2)
    def semana(P,a,b):                                  # segunda, terça, quarta: mais um naipe na mesma nota
        be=.26; anda(P,'viola_spic',a+.05,b,be,'D4',.45,.2,'95559555'); anda(P,'baixo',a+.05,b,be*4,'D2',.55); anda(P,'cello_spic',134.5,b,be,'D3',.5,-.2,'95559555'); anda(P,'clar_st',134.5,b,be*2,'D4',.42,.3); anda(P,'violino_spic',137.0,b,be,'D5',.45,-.3,'95559555'); anda(P,'trompa_st',137.0,b,be*4,'D4',.5,.1)
        [ (timpano(P,t,'D2',.7),P.n('piano',t,'D2',1,.6)) for t in (131.66,134.54,137.06) ]; P.n('oboe',138.2,'F#4',.9,.46,.1)
    def ela(P,a,b): P.n('oboe',a+.15,'F#4',1.2,.45,.1,None,.4); P.n('piano',a+.05,'D2',2,.62); P.n('cello_trem',140.2,'D3',1.9,.36,-.1,1200,.5); P.frase('oboe',140.65,'G4:.5 F#4:.5 D4:1.4',.36,.42,.1)
    def card(P,a,b): be=.3; anda(P,'viola_pizz',a+.05,b-.2,be,'D4 F#4 G#4 F#4',.42,.2); anda(P,'baixo',a+.05,b-.2,be*4,'D2 E2',.45); P.n('glock',143.1,'G#5',1.3,.4,.3); P.frase('harpa',144.7,'A4:.5 B4:.5 G#5:1.5',.3,.5,.2)
    def rampa(P,a,b):
        ac(P,'viola/A3 viola/F#4 cello/D3',a,1.6,.34,1800); 
        for i,(t,q,fr,tr) in enumerate(((T(145.1),'cello/D3 viola/A3 baixo_arco/D2',C1,0),(T(147.44),'cello/C3 viola/G3 baixo_arco/C2',C2,0),(T(149.56),'cello/A#2 viola/F3 baixo_arco/A#1','F4:1 G4:.5 F4:.5 D4:1 E4:2',0))):
            ac(P,q,t,2.2,.42+.06*i,1800,.1); timpano(P,t,q.split()[0][6:],.5+.12*i); P.frase('clar',t,fr,.5,.4,.2); i and P.frase('viola',t,fr,.5,.42,-.1); i>1 and P.frase('trompa',t,fr,.5,.55,0,-12)
        timpano(P,152.6,'A2',.6,1.25); cresce(P,a,153.8,-6,0)
    def mae(P,a,b): P.frase('clar',a+.08,C3,.42,.55,.1); P.n('baixo',a+.08,'D2',.8,.55); P.n('viola_pizz',a+.5,'F#4',.3,.45,.2); P.n('viola_pizz',a+.92,'A4',.3,.45,.2); P.n('fag_st',a+1.34,'D3',.3,.55,-.2)
    def fecho(P,a,b):
        fim=FIM-3.45+.2; n=8; be=(fim-a-.05)/(3*n); valsa(P,a+.05,fim-.05,be,('baixo','viola_pizz'),.5,'D G D A D G Em A'); P.frase('clar',a+.05,CANT,be,.5,.15); P.frase('flauta',a+.05+12*be,CANT,be,.5,.2); P.frase('fag_st',a+.05+12*be,'D3:1 E3:.5 D3:.5 B2:1 C3:1 D3:.5 C3:.5 A2:1 B2:1 C3:.5 B2:.5 G2:1 A2:3',be,.45,-.25)
        ac(P,'cello/D3 viola/A3 viola/F#4 baixo_arco/D2',fim,2.4,.46,2600); [P.n('harpa',fim+j*.08,x,2,.5,.1*j-.2) for j,x in enumerate('D3 A3 D4 F#4 A4 D5'.split())]; P.n('glock',fim+.55,'A5',1.6,.4,.3); P.n('glock',fim+1.5,'D6',1.6,.42,.3)
def passo(P,a,b,be,cam,f=.5):                            # B: quem anda no compasso
    for ins,nt,des,g,p in cam: anda(P,ins,a+.03,b-.03,be,nt,f*g,p,des)
class B_:
    be=.25
    def casa(P,a,b): passo(P,.02,9.9,.25,[('madeira_','','',1,0)] if False else [('viola_pizz','D4 - A3 - D4 F4 A3 -','90609360',1,.2),('baixo','D2 - - - A1 - - -','90006000',1,-.1)]); [madeira(P,t,.45) for t in np.arange(.02,9.9,.5)]; P.n('cello_trem',5.02,'D3',5.15,.34,-.1,1200,.5)
    def janela(P,a,b): P.n('cello_trem',a,'D3',4.4,.36,-.1,1200,.4); [madeira(P,t,.4) for t in np.arange(a+.1,14.3,.5)]; P.n('piano',12.4,'D2',2.4,.6); P.n('viola',12.5,'D#4',2.0,.3,.2,1500,.6)
    def sala(P,a,b): passo(P,a,b,.25,[('marimba','D3 - F3 - D3 A3 - -','90609350',1,-.2),('baixo','D2 - - - - - A1 -','90000060',1,0)]); [madeira(P,t,.35) for t in np.arange(a+.03,b,.5)]; anda(P,'viola_pizz',23.0,b,.25,'- F4 - A4 - - E4 -',.4,.25)
    def esquerda(P,a,b): [(P.n('piano',t,'D3',.3,.7),P.n('viola_pizz',t,'D4',.3,.65),bumbo(P,t,.4+.12*i)) for i,t in enumerate(ESQ)]; P.n('cello_trem',33.8,'D3',2.3,.36,-.1,1200,.5); [madeira(P,t,.45) for t in (34.5,35.0,35.5)]
    def sombra(P,a,b): passo(P,a,b,.25,[('cello_spic','D3 D3 - D3 F3 - D3 -','74060460',.8,-.2),('baixo','D2 - - - - - - -','90000000',1,0)]); ac(P,'cello/D3 viola/F3',a,5,.3,1000); ac(P,'cello/A#2 viola/F3',41.1,5.3,.32,1000)
    def pertencer(P,a,b): P.n('piano',a+.05,'D2',2.4,.6); ac(P,'viola/A3 cello/D3',a,2.4,.36,1500,.3); [madeira(P,t,.5) for t in np.arange(a+.1,b,.5)]
    def botao(P,a,b):
        passo(P,a,b,.2,[('cello_spic','D3 D3 D#3 D3','9565',1,-.2),('baixo','D2 - - -','9000',1,0)]); anda(P,'viola_spic',54.9,b,.2,'A3 G#3',.45,.25); [caixa(P,t,.3) for t in np.arange(57,b,.2)]
        for i,t in enumerate(APERTA): bumbo(P,t,.7+.15*i); timpano(P,t,'D2',.8); P.n('trb_st',t,'D2',.25,.75)
    A=A_
    silencio=A_.silencio
    def jaleco(P,a,b): [P.n('piano',t,'D2',.9,.5) for t in np.arange(a+.05,b-.4,1.)]; [madeira(P,t,.32) for t in np.arange(a+.05,b-.2,.5)]; ac(P,'cello/D3 viola/D#4',a,4,.28,1100); ac(P,'cello/D3 viola/F4',67.8,3.8,.3,1200)
    def quartel(P,a,b):
        t=a+.02;k=0
        while t<b-.04: caixa(P,t,(.85,.4,.55,.4)[k%4]); k%4==0 and (bumbo(P,t,.85),timpano(P,t,'D2',.7)); t+=.18; k+=1
        anda(P,'trb_st',a+.02,b,.36,'D2 D2 F2 D2',.7,.2); anda(P,'trompa_st',74.0,b,.36,'A3 A3 A#3 A3',.62,-.2); anda(P,'cello_spic',a+.02,b,.18,'D3',.55,-.2,'9565')
    umso=A_.umso
    def noite(P,a,b): ac(P,'cello_trem/D3 baixo_trem/D2',a,(b-a)*1.12,.42,1000,0); [bumbo(P,t+d,.5*g) for t in np.arange(a+.3,b-.4,1.0) for d,g in((0,1),(.25,.7))]; P.n('viola',85.2,'D#4',3.6,.28,.2,1300,.8)
    def obedecer(P,a,b): P.n('piano',a+.05,'D2',2.6,.65); [caixa(P,a+.1+j*.25,.45-.03*j) for j in range(10)]; ac(P,'cello/D3 viola/A3 viola/F#4',90.8,1.6,.36,2000,.4)
    def familia(P,a,b): passo(P,a,b,.25,[('harpa','D4 F#4 A4 F#4 B4 A4 F#4 A4','85658565',1,.2),('baixo','D2 - - - - - A1 -','90000060',.9,-.1)]); [madeira(P,t,.28) for t in np.arange(a+.03,b,.5)]; ac(P,'viola/A3 viola/F#4 cello/D3',a,7.1,.34,2000,.2); ac(P,'viola/B3 viola/G4 cello/G3',a+7,7.3,.36,2200,.2); [P.n('glock',t,x,1.2,.32,.3) for t,x in ((96.3,'A5'),(98.3,'F#5'),(102.3,'B5'),(104.3,'A5'))]
    def manda(P,a,b): P.n('cello_trem',a,'D3',2.4,.32,-.1,900,.4); [madeira(P,t,.5) for t in (106.9,107.4,107.9)]; bumbo(P,108.12,.9); P.n('piano',108.12,'D1',2.6,.8); P.n('baixo_trem',108.1,'D2',2.5,.5,0,900,.3)
    def xis(P,a,b): passo(P,a,b,.25,[('glock','D5 - - - F5 - - -','70006000',.75,.3),('cello_spic','D3 - D3 -','6040',.8,-.2)]); [madeira(P,t,.35) for t in np.arange(a+.03,b,.5)]; ac(P,'cello_trem/D3 viola/F3',a,b-a,.34,1200,.2)
    def acreditar(P,a,b):
        passo(P,a,b,.25,[('viola_spic','D4 A3 F#4 A3','9565',1,.2),('cello_spic','D3','9595',1,-.2),('trompa_st','D4 - - -','9000',1,0)]); [(bumbo(P,t,.8),timpano(P,t,'D2',.7),caixa(P,t+.5,.5)) for t in np.arange(a+.03,b-.2,1.)]; ac(P,'violino/F#5 violino/A4 viola/D4 cello/D3 baixo_arco/D2',a,4.6,.5,3200,.3)
    def escola(P,a,b): passo(P,a,b,.25,[('marimba','D3 - F3 - D3 A3 - -','90609350',1,-.2),('baixo','D2 - - - - - A#1 -','90000060',1,0)]); [madeira(P,t,.35) for t in np.arange(a+.03,b,.5)]; ac(P,'cello/D3 viola/F3',a,5,.26,1100); ac(P,'cello/A#2 viola/F3',126.5,5.6,.28,1100)
    semana=A_.semana; ela=A_.ela
    def card(P,a,b): [madeira(P,t,.42) for t in np.arange(a+.05,b,.5)]; anda(P,'viola_pizz',a+.05,b-.2,.25,'D4 - G#4 - F4 - G#4 -',.45,.2); P.n('piano',a+.05,'D2',2.5,.55); P.n('glock',143.1,'G#5',1.3,.38,.3)
    def rampa(P,a,b):
        ac(P,'cello/D3 viola/A3',a,2.6,.34,1500,.2); [madeira(P,t,.45) for t in np.arange(a+.05,b-.3,.5)]
        for i,(t,x) in enumerate(((T(145.1),'D'),(T(147.44),'C'),(T(149.56),'A#'))):
            bumbo(P,t,.7+.1*i); P.n('piano',t,x+('1' if x=='A#' else '2'),2.2,.7); ac(P,f"cello/{x}{'2' if x=='A#' else '3'} viola/{('A3','G3','F3')[i]}",t,(2.2,2.2,3.5)[i],.4+.06*i,1500,.2); anda(P,'cello_spic',t,min(t+2.3,153.7),.25/(1+(i>1)),x+('2' if x=='A#' else '3'),.45+.08*i,-.2)
        timpano(P,152.6,'A2',.6,1.25); cresce(P,a,153.8,-6,0)
    def mae(P,a,b): P.n('piano',a+.05,'D3',2,.5); P.n('viola_pizz',a+.55,'F#4',.3,.5,.2); P.n('viola_pizz',a+1.05,'A4',.3,.5,.2); P.n('fag_st',a+1.55,'D3',.3,.55,-.2)
    def fecho(P,a,b):                                   # continua no clima da frase da mãe: nada clareia de repente (André, 31/12)
        fim=FIM-3.45+.2; [madeira(P,t,.28) for t in np.arange(a+.3,fim-.3,1.)]; L=[('D2','cello/D3 viola/A3'),('B1','cello/B2 viola/F#3'),('G1','cello/G2 viola/D3'),('A1','cello/A2 viola/E3')]; k=max(4,round((fim-a)/2.5)); p=(fim-a)/k
        for i in range(k): x,q=L[i%4] if i<k-1 else L[3]; P.n('piano',a+i*p+.1,x,p+.1,.42); ac(P,q,a+i*p,p+.2,.36,1500,.25)          # os mesmos quatro acordes, até o fim: a pergunta não muda o clima
        ac(P,'cello/D3 viola/A3 baixo_arco/D2',fim,2.6,.32,1500,.2); P.n('piano',fim,'D2',2.6,.38)
    def mae(P,a,b): P.n('piano',a+.05,'D2',2.6,.46); ac(P,'cello/D3 viola/F#3',a,2.6,.36,1500,.3)
M_=AQ+'/../assets/musicas/'; E=M_+'eleven/'
BANCO=dict(casa=(E+'orquestra-desenho-anos-30-B.mp3',0),janela=(E+'misterio-caixa-de-musica-B.mp3',.5),sala=(E+'orquestra-desenho-anos-30-C.mp3',1),esquerda=(E+'orquestra-desenho-anos-30-C.mp3',14.7),sombra=(E+'noir-jazz-tensao-C.mp3',0),pertencer=(E+'misterio-caixa-de-musica-C.mp3',0),
 botao=(E+'noir-jazz-tensao-C.mp3',10),silencio=(E+'misterio-caixa-de-musica-C.mp3',3),jaleco=(E+'misterio-caixa-de-musica-C.mp3',7.6),quartel=(E+'epico-orquestral-tragico-B.mp3',2),umso=(E+'epico-orquestral-tragico-B.mp3',10),noite=(E+'noir-jazz-tensao-A.mp3',0),obedecer=(E+'noir-jazz-tensao-A.mp3',7),
 familia=(M_+'alegre - Sunny Day Instrumental (Meta Sound Collection).m4a',43),manda=(E+'misterio-caixa-de-musica-A.mp3',0),xis=(E+'misterio-caixa-de-musica-A.mp3',4),acreditar=(E+'epico-orquestral-tragico-C.mp3',8),escola=(E+'noir-jazz-tensao-B.mp3',0),semana=(E+'epico-orquestral-tragico-A.mp3',0),ela=(E+'epico-orquestral-tragico-A.mp3',7.6),
 card=(E+'misterio-caixa-de-musica-B.mp3',10),rampa=(E+'epico-orquestral-tragico-C.mp3',0),mae=(E+'orquestra-desenho-anos-30-A.mp3',0),fecho=(E+'orquestra-desenho-anos-30-A.mp3',2.4))
def compoe(op):
    out=np.zeros((N,2)); from pcf_som import rd
    for i,(a,n,_,alvo,ced,fe) in enumerate(CAT):
        ult=i+1==len(CAT); av,bv=a,FIM if ult else CAT[i+1][0]; a,b=W(av),W(bv) if not ult else FIMN; fs=0 if ult else CAT[i+1][5]
        if n=='abertura':
            import trilhas7 as t7
            Q=t7.Pista('abertura',a-.6,b-a+1.2); t7.abertura(Q,'A'); y=np.concatenate([np.zeros((int(.5*SR),2)),Q.y]); t0=a-.6
        elif op=='C':
            f,ini=BANCO[n]; x=rd(f); x=np.stack([x,x],1) if x.ndim==1 else x; pr=min(.6,ini,a); w=int(.1*SR); r=np.sqrt((filt(x.mean(1),200,'high')[:len(x)//w*w].reshape(-1,w)**2).mean(1)); L=int((b-a)*10)
            if '/eleven/' in f:                                  # entrada mais próxima da pedida em que a faixa não tem trecho mudo
                c=[(sum(r[j:j+L]<.12*np.median(r)),abs(j/10-ini),j/10) for j in range(0,max(1,min(195,len(r))-L))]; ini=min(c)[2]; pr=min(.6,ini,a)
            i0=int((ini-pr)*SR); y=x[i0:i0+int((b-a+pr+1.)*SR)]; t0=a-pr
        else: P=Tom(a,b); P.tr=TOM.get(n,0); P.w=(lambda t,av=av,bv=bv,a=a,b=b: a+(t-av)*(b-a)/(bv-av)) if n not in EXATO else W; getattr(A_ if op=='A' else B_,n)(P,av,bv); y=sala(P.y); t0=P.t0
        x=np.arange(len(y))/SR+t0; e=np.ones(len(y)); fe_=max(fe,.01)
        if i: e*=np.sin(np.clip((x-(a-fe_/2))/fe_,0,1)*np.pi/2)
        solta=max(fs,.05); fim=b+solta/2
        if fs<=.15 and not ult: solta=.35; fim=b+.33
        if not ult: e*=np.cos(np.clip((x-(fim-solta))/solta,0,1)*np.pi/2)
        y=filt(y*e[:,None],38,'high'); s=(x>=a)&(x<b); nv=np.sqrt((filt(y[s].mean(1),200,'high')**2).mean())+1e-9; i0=int(t0*SR); y=y/nv*.08
        if i0<0: y=y[-i0:]; i0=0
        L=min(len(y),N-i0); out[i0:i0+L]+=y[:L]
    k=int(.9*SR); out[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]; return out/np.abs(out).max()*.89
if __name__=='__main__': y=compoe(sys.argv[1]); sf.write(sys.argv[2],y.astype(np.float32),SR,subtype='PCM_24'); print('ok',sys.argv[1],len(y)/SR)
