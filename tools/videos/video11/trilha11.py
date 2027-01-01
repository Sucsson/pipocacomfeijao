# Vídeo 11 "Sua segunda-feira começa na sexta" · 3 propostas de trilha. Instrumentos gravados de verdade: VSCO 2 CE (CC0), em /home/claude/v8/inst/vsco. Tempos em V() = tempo da voz -> tempo do vídeo.
# A "A mesma música": uma melodia só. Na segunda ela é música de elevador, quadrada e sem graça; na sexta a mesma melodia vira banda de circo. Com pai e filha, vira dueto (fagote desajeitado e violino certinho) e só termina no fecho.
# B "Bater ponto": quase tudo é ritmo: relógio de ponto, palmas, tuba e marimba com humor. A bossa da página entra quando é sexta.
# C "Banco": faixas prontas do banco e da Meta Sound Collection.
# uso: python3 trilha11.py A|B|C saida.wav ; depois python3 mix11.py A|B|C
import sys, os, numpy as np, soundfile as sf
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQ,AQ+'/../video8',AQ+'/../video7',AQ+'/../lib']
from trilha_sensacoes import ac, anda, sala
from trilha_tema import Pista, SR, m, filt, bumbo, timpano, caixa, pand, chocalho, madeira
AB,N1=2.4,11.42; FALA=148.23; FIM=FALA+AB+.05+3.45; N=int(FIM*SR); V=lambda t:t+(AB if t>=N1 else 0)
DG=0.
CAT=[ # (início, nome, sensação, nível em relação à voz (dB), quanto a voz abaixa a música (dB), fusão de entrada)
 (0.,'encarada','duelo cômico: quem é o palhaço aqui?',-6.5,7,0),(N1,'abertura','convite: a casa do canal',-3.5,7,.2),
 (V(N1),'elevador','música de elevador, cinza',-7,7,.25),(V(18.9),'festa','sexta: a banda solta',-5.5,7,.1),(V(27.93),'bronca','a festa trava; volta a espera',-8,7,.05),
 (V(34.5),'picadeiro','circo de interior, alegre',-6,7,.15),(V(44.05),'apaga','a lona vazia',-8,8,.35),(V(54.72),'estrada','longe de casa, procurando',-7,8,.4),
 (V(62.),'volta','o circo de novo, com vontade',-5.5,7,.2),(V(66.7),'ponte','a alegria atravessa a noite',-7,8,.3),(V(69.6),'ala','hospital quieto',-8.5,8,.4),
 (V(76.0),'nariz','travessura que pega a ala inteira',-6.5,7,.15),(V(83.84),'diretor','cara séria',-7.5,7,.05),(V(90.88),'nome','ternura',-7,8,.4),
 (V(95.9),'familia','dois instrumentos que não combinam',-6.5,7,.3),(V(104.6),'feliz','a pergunta fica no ar',-9,7,.4),(V(110.48),'peruca','plano bobo em andamento',-6.5,7,.2),
 (V(121.7),'vai','ele vai mesmo assim',-5.5,7,.2),(V(124.2),'algema','passo em falso',-7.5,7,.1),(V(128.98),'card','mistério',-7,8,.3),(V(134.4),'pergunta','convite quente',-7,7,.3),(V(138.8),'fecho','a melodia enfim termina',-6,7,.3)]
VIR=[(c[0],c[1]) for c in CAT]; ALVO={c[1]:c[3] for c in CAT}; CEDE={c[1]:c[4] for c in CAT}
# a melodia da semana, em ré: T1 para no mi (fica esperando a sexta); só T2 chega em casa
T1='D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2 G4:1 E4:1 F#4:1 D4:1 E4:4'; T2='D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2 G4:1 F#4:1 E4:1 C#4:1 D4:4'; HAR='D Bm G A'; HAR2='D Bm G A D'
men=lambda s:s.replace('F#','F').replace('B4','A#4')
AC=dict(D=('D3','F#4','A4'),Bm=('B2','D4','F#4'),G=('G2','D4','B4'),Em=('E3','G4','B4'),A=('A2','E4','G4'),Dm=('D3','F4','A4'),Bb=('A#2','D4','F4'),Gm=('G2','D4','A#4'))
def valsa(P,a,b,be,insts,f,acs='D Bm Em A D Bm A D'):
    q=acs.split(); t=a; k=0
    while t<b-.12:
        r,x,y=AC[q[k%len(q)]]; P.n(insts[0],t,r,be*.9,f,-.15)
        for j in (1,2):
            if t+j*be<b-.05: P.n(insts[1],t+j*be,x,be*.6,f*.75,.2); P.n(insts[1],t+j*be,y,be*.6,f*.7,.3)
        t+=3*be; k+=1
def dois(P,a,b,be,insts,f,acs):                       # tum-tá de desenho antigo
    q=acs.split(); t=a; k=0
    while t<b-.1:
        r,x,y=AC[q[k//2%len(q)]]; P.n(insts[0],t,r,be*.7,f,-.15)
        if t+be<b-.05: P.n(insts[1],t+be,x,.2,f*.75,.2); P.n(insts[1],t+be,y,.2,f*.7,.3)
        t+=2*be; k+=1
def loop(P,a,b,be,cam,f=.5):
    for ins,nt,des,g,p in cam: anda(P,ins,a+.03,b-.03,be,nt,f*g,p,des)
def palma(P,t,f): P.perc('VSCO 1 Percussion/varWood/slapstick1.wav',t,f*.5,.1,.3,.1,True)
def caixinhas(P,a,b,be,f=.35): [caixa(P,t,f*(1 if k%2 else .6)) for k,t in enumerate(np.arange(a,b-.08,be))]
def rufo(P,a,b): [caixa(P,t,.22+.4*k/max(1,int((b-a)/.055))) for k,t in enumerate(np.arange(a,b-.05,.055))]   # rufo de circo que abre a volta
class A_:
    def encarada(P,a,b):
        P.n('trp_st',.06,'A4',.2,.6,.1); P.n('trb_st',.06,'D3',.2,.6,-.2); P.n('cello_trem',.05,'A2',2.3,.3,0,1200,.5); P.n('fag_st',2.02,'D3',.3,.66,-.2); P.n('fag_st',2.3,'A2',.3,.6,-.2)
        be=.42; loop(P,2.75,11.0,be/2,[('viola_pizz','D4 - A3 - D4 - C#4 -','80607060',1,.2),('baixo','D2 - - - A1 - - -','90008000',1,-.1)]); P.frase('clar_st',3.6,men('D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2'),be/2*1.5,.5,.2); P.frase('fag_st',5.9,men('D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2 G4:1 E4:1 F#4:1 D4:1 E4:3'),be*.9,.55,-.2,-12)
        P.n('glock',8.9,'E6',1.,.36,.3); P.n('trb_st',11.0,'D3',.2,.55,-.2); P.n('viola_pizz',11.02,'A3',.3,.5,.2)
    def elevador(P,a,b):
        be=.46; P.frase('flauta',a+.1,T1,be,.4,.15,12); loop(P,a+.1,b-.1,be/2,[('marimba','- D4 - F#4 - D4 - F#4 - D4 - F#4 - D4 - F#4 - D4 - G4 - D4 - G4 - E4 - G4 - E4 - G4','0605060506050605060506050605060',1,-.2),('baixo','D2 - - - A1 - - - B1 - - - F#2 - - - G2 - - - D2 - - - A1 - - - E2 - - -','7000600070006000700060007000600',1,0)]); [madeira(P,t,.3) for t in np.arange(a+.1,b-.2,be*2)]
    def festa(P,a,b):
        be=.235; f=b-.02; timpano(P,a+.02,'D2',.8); dois(P,a+.02,f,be,('tuba','trompa_st'),.62,HAR); [bumbo(P,t,.55) for t in np.arange(a+.02,f-.1,be*2)]; caixinhas(P,a+.02+be,f,be*2,.55); [pand(P,t,.55) for t in np.arange(a+.02+be,f-.1,be*2)]
        for k in range(3):
            t=a+.02+k*16*be
            if t<f-1.: q=[x for x in T1.split()]; n=int(min(16,(f-t)/be)); s=0; u=[]
            for x in q:
                d=int(x.split(':')[1]);
                if s+d<=n: u.append(x); s+=d
            P.frase('trp_st',t,' '.join(u),be,.66,.15,12); P.frase(('clar','violino','clar')[k],t,' '.join(u),be,.52,-.1,12); k and P.frase('pic_st',t,' '.join(u),be,.42,.3,24)
    def bronca(P,a,b):
        P.n('trb_st',a+.02,'D3',.25,.62,-.2); P.n('tuba',a+.03,'G#1',.5,.62); P.n('cello_trem',a+.1,'A2',2.,.24,0,1100,.5); be=.46; q=V(30.25); [madeira(P,t,.5) for t in np.arange(q,b-.2,be)]; P.frase('flauta',q+be,'D4:1 F#4:1 A4:1 B4:1 A4:4',be,.38,.15,12); loop(P,q,b-.1,be,[('baixo','D2 - A1 -','7060',1,0)]); ac(P,'viola/E4 cello/A2',V(33.),1.7,.3,1500,.5)
    def picadeiro(P,a,b):
        be=.25; dois(P,a+.04,b-.25,be,('tuba','clar_st'),.52,HAR); caixinhas(P,a+.04+be,b-.3,be*2,.4); [pand(P,t,.4) for t in np.arange(a+.04+be,b-.3,be*2)]; P.frase('violino',a+.04,T1,be,.55,.1,12); P.frase('flauta_st',a+.04,T1,be,.5,.3,12); P.frase('trp_surd',a+.04+16*be,T1,be,.52,-.15,12); P.frase('clar',a+.04+16*be,T1,be,.45,.2,12); P.frase('trb_st',a+.04+32*be,'D3:1 F#3:1 A3:1 B3:1 A3:1',be,.6,-.2)
    def apaga(P,a,b):
        P.n('glock',a+.15,'E6',1.6,.34,.3); P.frase('clar',a+.5,T1,.50,.44,.1); ac(P,'cello/D3 viola/A3',a+.1,3.4,.3,1400,.4); ac(P,'cello/B2 viola/F#3',a+3.3,3.,.3,1400,.4); ac(P,'cello/G2 viola/D4',a+6.1,2.3,.3,1400,.4); ac(P,'cello/A2 viola/E3',a+8.2,2.5,.3,1400,.4); [P.n('harpa',a+t,x,1.3,.38,-.2) for t,x in ((3.4,'B3'),(6.2,'G3'),(8.3,'A3'))]
    def estrada(P,a,b):
        be=.36; loop(P,a+.05,b-.15,be/2,[('harpa','D3 A3 D4 F#4 A4 F#4 D4 A3 B2 F#3 B3 D4 F#4 D4 B3 F#3 G2 D3 G3 B3 D4 B3 G3 D3 A2 E3 A3 C#4 E4 C#4 A3 E3','76555555765555557655555576555555',1,-.2)]); P.frase('oboe',a+.05+4*be,'A4:2 B4:1 A4:1 F#4:3 E4:1 D4:2 E4:4',be,.46,.2); ac(P,'cello/D3',a,2.9,.3,1300); ac(P,'cello/B2',a+2.9,2.9,.3,1300); P.n('cello',V(60.7),'A2',1.6,.4,0,1600,.4); rufo(P,V(61.45),b+.05)
    def volta(P,a,b):
        be=.235; timpano(P,a+.03,'D2',.8); dois(P,a+.03,b-.1,be,('tuba','trompa_st'),.6,HAR); [bumbo(P,t,.5) for t in np.arange(a+.03,b-.2,be*2)]; caixinhas(P,a+.03+be,b-.2,be*2,.5); P.frase('trompete',a+.03,T1,be,.55,.1,12); P.frase('violino',a+.03,T1,be,.55,-.1,12); P.frase('pic_st',a+.03,T1,be,.4,.3,24)
    def ponte(P,a,b): be=.28; loop(P,a,b-.1,be/2,[('harpa','D4 F#4 A4 D5 F#5 A5 F#5 D5 E4 A4 C#5 E5 A5 E5 C#5 A4','7666677666776666',1,.2)]); ac(P,'violino/A4 viola/F#4 cello/D3',a,b-a+.2,.34,3000,.5); P.n('glock',a+.3,'A5',1.,.38,.3); P.n('glock',a+1.5,'D6',1.,.38,.3)
    def ala(P,a,b): P.frase('glock',a+.3,'D5:1 F#5:1 A5:1 B5:1 A5:2 F#5:2',.62,.36,.25); ac(P,'viola/A3 cello/D3',a,3.2,.28,1500,.4); ac(P,'viola/B3 cello/G2',a+3.1,3.4,.28,1500,.4); P.n('fag_st',V(75.25),'D3',.3,.5,-.2); P.n('fag_st',V(75.65),'A2',.3,.5,-.2)
    def nariz(P,a,b):
        q=V(79.05); be=.26; P.frase('fag_st',a+.05,'D3:1 E3:1 F#3:1 G3:1 A3:1 B3:1 C#4:1 D4:1 E4:1 F#4:1',(q-a-.2)/10,.6,-.2); anda(P,'viola_pizz',a+.05,q-.15,be,'A3 A3 B3 B3',.45,.2); P.n('trb_st',q,'D3',.25,.66,-.2); P.n('glock',q,'D6',1.,.42,.3); pand(P,q,.7); P.n('tuba',V(79.6),'D2',.3,.6)
        q=V(80.15); be=.235; dois(P,q,b-.1,be,('tuba','clar_st'),.55,'D G A D'); [pand(P,t,.5) for t in np.arange(q+be,b-.2,be*2)]; P.frase('clar_st',q,'D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2 G4:1 F#4:1 E4:1 C#4:1 D4:3',be,.6,.2,12); P.frase('flauta_st',q+8*be,'G4:1 F#4:1 E4:1 C#4:1 D4:2',be,.5,-.2,24)
    def diretor(P,a,b):
        P.n('trb_st',a+.03,'D3',.3,.6,-.2); P.n('tuba',a+.05,'G#1',.5,.58); be=.52; loop(P,a+.6,b-.2,be,[('cello_pizz','D2 - F2 - E2 - C#2 -','80706070',1,-.1)]) if 0 else anda(P,'baixo',a+.6,b-.2,be,'D2 F2 E2 C#2',.6,-.1); P.frase('fag',a+1.2,men('D4:1 F#4:1 A4:1 B4:1 A4:3'),be,.48,-.2,-12); ac(P,'cello/D3 viola/F3',V(87.2),3.5,.28,1200,.4); [madeira(P,t,.35) for t in np.arange(V(87.2),b-.3,be)]
    def nome(P,a,b): P.frase('violino',a+.1,'D4:1 F#4:1 A4:1 B4:1 A4:3',.56,.42,.1,abafa=2600); ac(P,'cello/D3 viola/A3',a,2.5,.34,1700,.4); ac(P,'cello/G2 viola/B3 viola/D4',a+2.4,2.7,.34,1700,.4); [P.n('harpa',a+2.5+j*.09,x,1.5,.4,.2) for j,x in enumerate('G3 D4 G4 B4'.split())]
    def familia(P,a,b):
        be=.34; loop(P,a+.05,b-.15,be/2,[('violino_pizz','D5 - A4 - D5 - A4 - B4 - F#4 - B4 - F#4 -','70507050705070507',.9,.35)]); anda(P,'baixo',a+.05,b-.1,be*2,'D2 A1 B1 F#2 G2 D2 A1 E2',.5); q=V(100.65); P.frase('fag_st',q,'D4:1 F#4:1 A4:1.5 B4:.5 A4:1 - :0'.replace(' - :0','')+' F#4:1 G4:1 E4:1 F#4:1 D4:1 E4:1',be*.95,.68,-.35,-12); P.frase('violino',a+.1,'A4:3 B4:1 A4:3 F#4:1 G4:4',be,.38,.35,abafa=3000); P.n('tuba',q+.1,'D2',.4,.5,-.3); P.n('xilo',V(103.2),'D5',.2,.5,.1); [P.n('xilo',V(103.2)+k*.11,x,.15,.46,.1) for k,x in enumerate(('D5','D5','D5','D5'))]
    def feliz(P,a,b): ac(P,'cello/D3 viola/A3',a-.35,1.7,.24,1200,.4); P.frase('piano',a+.2,'D4:1 F#4:1 A4:1 B4:1',.56,.42); ac(P,'cello/G2 viola/D4',a+1.,5.2,.24,1200,.5); P.n('violino',V(108.95),'E5',1.9,.3,.3,2600,.5); P.n('harpa',V(108.95),'E4',1.6,.42,.2); P.n('viola_pizz',V(110.15),'A3',.3,.4,.2)
    def peruca(P,a,b):
        be=.27; q=V(113.95); loop(P,a+.05,q-.1,be,[('baixo','D2 - A1 - D2 - C#2 -','80708070',1,0),('viola_pizz','- D4 - F4 - D4 - E4','07070707',.9,.2)]); P.frase('fag_st',a+.3,men('D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2'),be,.6,-.3,-12); P.n('glock',V(112.9),'D6',1.,.4,.3)
        for k,(t,i,tr) in enumerate(((114.95,'clar_st',12),(115.75,'flauta_st',12),(116.45,'trp_st',12))): P.frase(i,V(t),'D4:1 F#4:1 A4:1',.15,.55,(-.3,.3,0)[k],tr)
        dois(P,q,V(120.2),.25,('tuba','clar_st'),.5,HAR); [pand(P,t,.4) for t in np.arange(q+.25,V(120.1),.5)]; P.frase('fag',V(117.5),T1[:47],.25,.55,-.3); P.frase('violino',V(120.25),'F4:1 E4:1 C#4:1.5',.42,.42,.35); ac(P,'cello/A2',V(120.2),1.6,.3,1300)
    def vai(P,a,b): be=.27; timpano(P,a+.05,'D2',.7); P.frase('trompete',a+.05,'D4:1 F#4:1 A4:1 B4:1 A4:4',be,.55,.1,12); P.frase('violino',a+.05,'D4:1 F#4:1 A4:1 B4:1 A4:4',be,.55,-.1,12); ac(P,'trompa/A3 trompa/D4 cello/D3 viola/F#4',a+.05,1.1,.42,2600,.3); ac(P,'trompa/B3 trompa/D4 cello/G2 viola/G4',a+1.13,1.5,.42,2600,.3)
    def algema(P,a,b):
        be=.3; loop(P,a+.05,V(126.9),be/2,[('viola_pizz','D4 - E4 - F#4 - G4 -','70707070',1,.2)]); P.frase('fag_st',a+.35,'D3:1 E3:1 F#3:1 G3:1 A3:1 B3:1 C#4:2',be,.6,-.3); q=V(126.95); P.n('glock',q,'G#5',.8,.42,.3); P.n('glock',q+.12,'D6',.8,.42,-.2); P.n('violino_pizz',q,'D5',.3,.55,.3); P.n('fag_st',q,'D3',.3,.62,-.3); q=V(127.5); P.n('cello_trem',q-.45,'G#2',2.,.3,0,1100,.5); P.n('tuba',V(128.72),'D2',.4,.6); P.n('trb_surd' if 0 else 'trp_surd',V(128.72),'G#4',.35,.45,.2)
    def card(P,a,b): anda(P,'viola_pizz',a+.05,b-.2,.3,'D4 F#4 G#4 F#4',.42,.2); anda(P,'baixo',a+.05,b-.2,1.2,'D2 E2',.45); P.n('glock',a+1.5,'G#5',1.3,.36,.3); P.frase('harpa',a+2.7,'A4:.5 B4:.5 C#5:2',.3,.48,.2); P.frase('clar_st',a+3.9,'D4:1 F#4:1 A4:1 B4:1',.3,.42,-.2)
    def pergunta(P,a,b): P.frase('piano',a+.1,'D4:1 F#4:1 A4:1 B4:1 A4:3',.42,.46); ac(P,'cello/D3 viola/A3',a,2.2,.32,1600,.4); ac(P,'cello/A2 viola/E3 viola/C#4',a+2.1,2.3,.34,1600,.4); P.frase('harpa',a+3.1,'E4:1 A4:1 C#5:1',.38,.4,.2)
    def fecho(P,a,b):
        fim=FIM-3.45+.15; be=(fim-a-.05)/44; u=a+.05; dois(P,u,fim-.05,be,('baixo','clar_st'),.5,HAR); [pand(P,t,.35) for t in np.arange(u+be,fim-.2,be*2)]; P.frase('violino',u,T1,be,.5,.25,12); P.frase('fag_st',u,T1,be,.55,-.3); P.frase('clar',u+16*be,T1,be,.48,.2,12); P.frase('fag_st',u+16*be,T1,be,.55,-.3); [caixa(P,t,.35) for t in np.arange(u+33*be,fim-.1,be*2)]
        P.frase('trp_st',u+32*be,'D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2 G4:1 F#4:1 E4:1 C#4:1',be,.55,.1,12); P.frase('violino',u+32*be,'D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2 G4:1 F#4:1 E4:1 C#4:1',be,.55,.2,12); P.frase('fag_st',u+32*be,'D4:1 F#4:1 A4:1 B4:1 A4:2 F#4:2 G4:1 F#4:1 E4:1 C#4:1',be,.55,-.3)
        ac(P,'violino/D5 cello/D3 viola/A3 viola/F#4 baixo_arco/D2 fag/D3',fim,2.5,.5,3000); [P.n('harpa',fim+j*.08,x,2,.5,.1*j-.2) for j,x in enumerate('D3 A3 D4 F#4 A4 D5'.split())]; P.n('glock',fim+.6,'D6',1.8,.42,.3); pand(P,fim,.6)
class B_:
    def encarada(P,a,b):
        P.n('tuba',.06,'D2',.3,.66); palma(P,.06,.5); P.n('cello_trem',.05,'D3',2.6,.32,0,1400,.5); P.n('viola',.4,'A3',2.2,.3,.2,1500,.5); [palma(P,t,.45) for t in (2.05,2.32)]; be=.26; loop(P,2.75,11.1,be,[('tuba','D2 - - D2 - - F2 -','90070060',.9,0),('marimba','- D4 - F4 - G#4 - F4','06060706',1,.2)]); [madeira(P,t,.45) for t in np.arange(2.75+2*be,11.,be*4)]; palma(P,8.9,.5); P.n('trb_st',9.35,'D3',.2,.55,-.2); P.n('trb_st',11.0,'A2',.3,.6,-.2)
    def elevador(P,a,b): be=.5; [madeira(P,t,(.6,.35)[k%2]) for k,t in enumerate(np.arange(a+.1,b-.1,be))]; loop(P,a+.1,b-.1,be/2,[('marimba','D4 - - A3 - - D4 -','70050060',1,-.2),('baixo','D2 - - - A1 - - -','80007000',1,0)]); [P.n('glock',t,'A5',.6,.34,.3) for t in np.arange(a+1.1,b-.5,2.)]
    festa=None
    def bronca(P,a,b): palma(P,a+.03,.6); P.n('tuba',a+.03,'G#1',.6,.66); P.n('cello_trem',a+.1,'D3',2.,.24,0,1100,.5); be=.5; q=V(30.25); [madeira(P,t,(.6,.35)[k%2]) for k,t in enumerate(np.arange(q,b-.15,be))]; loop(P,q,b-.15,be/2,[('marimba','D4 - - A3 - - D4 -','60050050',1,-.2)]); ac(P,'cello/D3 viola/A3',q,b-q,.26,1200,.4)
    def picadeiro(P,a,b):
        be=.225; loop(P,a+.03,b-.2,be,[('tuba','D2 - A1 - D2 - A1 - G2 - D2 - A1 - E2 -','9070907090709070',.95,0),('trompa_st','- F#3 - F#3 - F#3 - F#3 - B3 - B3 - C#4 - C#4','0606060606060606',.9,.3),('xilo','D5 - F#5 A5 - F#5 D5 - B4 - D5 G5 E5 - C#5 -','7067060670676050',.85,.2)]); caixinhas(P,a+.03+be,b-.3,be*2,.45); [palma(P,t,.4) for t in np.arange(a+.03+be*6,b-.4,be*8)]
    def apaga(P,a,b): [madeira(P,t,.3) for t in np.arange(a+.4,b-.3,1.)]; ac(P,'cello/D3 viola/F3',a,5.,.3,1200,.4); ac(P,'cello/A#2 viola/D4',a+4.9,5.9,.3,1200,.4); [P.n('marimba',a+t,x,.5,.42,-.1) for t,x in ((.6,'A4'),(1.6,'F4'),(3.6,'D4'),(5.6,'A#4'),(6.6,'F4'),(8.6,'D4'))]; P.n('piano',a+.05,'D2',3,.42)
    def estrada(P,a,b): be=.24; loop(P,a+.05,b-.15,be,[('marimba','D4 - A3 D4 - F#4 - A3','70670605',1,-.2),('baixo','D2 - - - - - A1 -','90000060',1,0)]); [chocalho(P,t,(.5,.3)[k%2]) for k,t in enumerate(np.arange(a+.05,b-.1,be))]; ac(P,'viola/A3 cello/D3',a,b-a,.26,1500,.4); P.n('clar',V(57.),'A4',2.,.4,.2); P.n('clar',V(59.6),'F#4',1.4,.4,.2); ac(P,'viola/E4 cello/A2',V(61.2),1.1,.36,1700,.4); rufo(P,V(61.45),b+.05)
    volta=None
    def ponte(P,a,b): loop(P,a,b-.1,.14,[('marimba','D4 F#4 A4 D5 F#5 D5 A4 F#4','76667666',1,.2)]); ac(P,'viola/A3 viola/F#4 cello/D3',a,b-a+.2,.32,2000,.5); [P.n('glock',a+t,x,.8,.38,.3) for t,x in ((.4,'D6'),(1.4,'F#6'),(2.2,'A5'))]
    def ala(P,a,b): [madeira(P,t,.28) for t in np.arange(a+.3,b-.3,.92)]; ac(P,'viola/A3 cello/D3',a,b-a,.28,1300,.4); [P.n('glock',a+t,x,1.2,.36,.3) for t,x in ((.5,'A5'),(2.4,'F#5'),(4.2,'D5'))]
    def nariz(P,a,b):
        q=V(79.05); anda(P,'tuba',a+.05,q-.2,.39,'D2 E2 F#2 G2 A2 B2 C#3',.6); [madeira(P,t,.45) for t in np.arange(a+.25,q-.2,.39)]; palma(P,q,.6); P.n('glock',q,'D6',1.,.42,.3); P.n('trp_st',q,'D5',.2,.55,.2); be=.225; w=V(80.15); loop(P,w,b-.1,be,[('tuba','D2 - A1 - D2 - A1 -','90709070',.95,0),('marimba','D5 - F#5 A5 - F#5 D5 -','70670670',1,.2)]); [palma(P,t,.42) for t in np.arange(w+be*2,b-.3,be*4)]; caixinhas(P,w+be,b-.2,be*2,.4)
    def diretor(P,a,b): palma(P,a+.03,.5); P.n('tuba',a+.05,'G#1',.6,.62); [madeira(P,t,(.55,.35)[k%2]) for k,t in enumerate(np.arange(a+.8,b-.2,.5))]; anda(P,'tuba',a+.8,b-.3,1.,'D2 C#2 C2 C#2',.5); ac(P,'cello/D3 viola/F3',a+.3,b-a-.4,.28,1100,.4)
    def nome(P,a,b): loop(P,a+.05,b-.1,.28,[('marimba','D4 F#4 A4 B4 A4 F#4 D4 F#4','65666555',1,-.1)]); ac(P,'cello/D3 viola/A3 viola/F#4',a,b-a+.2,.32,1700,.4); P.n('clar',a+1.,'A4',2.,.42,.2)
    def familia(P,a,b): be=.25; q=V(100.65); [madeira(P,t,(.5,.3)[k%2]) for k,t in enumerate(np.arange(a+.05,q-.1,be*2))]; loop(P,a+.05,q-.1,be,[('violino_pizz','D5 - D5 - D5 - D5 -','70507050',.9,.35),('baixo','D2 - - - A1 - - -','80007000',1,0)]); loop(P,q,b-.15,be,[('tuba','D2 - - F#2 - A2 - -','90070700',1,-.3),('xilo','- D5 - - F#5 - A5 B5','06006065',.9,.3)]); [palma(P,t,.38) for t in np.arange(q+be*4,b-.3,be*8)]
    def feliz(P,a,b): [madeira(P,t,.28) for t in np.arange(a+.3,b-.3,1.)]; ac(P,'cello/B2 viola/F#3 viola/D4',a,b-a,.28,1200,.5); P.n('marimba',V(108.95),'E4',.6,.45,.1); P.n('glock',V(109.0),'E5',1.3,.36,.3)
    def peruca(P,a,b):
        be=.225; q=V(113.95); anda(P,'tuba',a+.05,q-.2,be*2,'D2 F2 E2 C#2',.6); anda(P,'viola_pizz',a+.05+be,q-.2,be*2,'D4 A3',.45,.2); loop(P,q,V(120.2),be,[('tuba','D2 - A1 - D2 - A1 - G2 - D2 - A1 - E2 -','9070907090709070',.95,-.2),('marimba','D5 - F#5 A5 - F#5 D5 - B4 - D5 G5 E5 - C#5 -','7067060670676050',.9,.2)]); [palma(P,V(t),.5) for t in (114.95,115.75,116.45)]; P.n('tuba',V(120.3),'F2',.4,.6); P.n('tuba',V(120.75),'E2',.4,.6); P.n('tuba',V(121.2),'D#2',.5,.6); ac(P,'cello/A2',V(120.2),1.6,.28,1200)
    vai=None
    def algema(P,a,b): anda(P,'tuba',a+.05,V(126.85),.45,'D2 E2 F#2 G2 A2 B2',.6,-.2); [madeira(P,t,.45) for t in np.arange(a+.27,V(126.8),.45)]; q=V(126.95); palma(P,q,.6); palma(P,q+.16,.5); P.n('glock',q+.05,'D6',.8,.42,.3); P.n('cello_trem',q+.1,'G#2',1.9,.3,0,1100,.5); P.n('tuba',V(128.72),'D2',.5,.64); [madeira(P,q+.6+j*.3,.3) for j in range(3)]
    def card(P,a,b): [madeira(P,t,.42) for t in np.arange(a+.05,b-.2,.46)]; anda(P,'viola_pizz',a+.05,b-.2,.23,'D4 - G#4 - F#4 - G#4 -',.45,.2); P.n('piano',a+.05,'D2',2.5,.5); P.n('glock',a+1.6,'G#5',1.3,.38,.3); P.n('piano',a+3.,'E2',2.3,.45)
    pergunta=None
    fecho=None
M_=AQ+'/../assets/musicas/'; E=M_+'eleven/'; SOL=M_+'alegre - Sunny Day Instrumental (Meta Sound Collection).m4a'; COM=M_+'comedia - Bag Of Tricks (Meta Sound Collection).m4a'
BANCO=dict(encarada=(E+'noir-jazz-tensao-A.mp3',2),elevador=(SOL,20),festa=(E+'superacao-anos-70-fanfarra-A.mp3',6),bronca=(E+'noir-jazz-tensao-C.mp3',3),picadeiro=(E+'orquestra-desenho-anos-30-C.mp3',1),apaga=(E+'misterio-caixa-de-musica-A.mp3',0),estrada=(SOL,2),volta=(E+'orquestra-desenho-anos-30-C.mp3',11),ponte=(E+'misterio-caixa-de-musica-C.mp3',9),ala=(E+'misterio-caixa-de-musica-B.mp3',0),
 nariz=(COM,8),diretor=(E+'noir-jazz-tensao-B.mp3',2),nome=(E+'orquestra-desenho-anos-30-A.mp3',0),familia=(COM,24),feliz=(E+'misterio-caixa-de-musica-A.mp3',9),peruca=(COM,40),vai=(E+'superacao-anos-70-fanfarra-C.mp3',8),algema=(E+'noir-jazz-tensao-A.mp3',12),card=(E+'misterio-caixa-de-musica-B.mp3',11),pergunta=(E+'orquestra-desenho-anos-30-A.mp3',5),fecho=(E+'orquestra-desenho-anos-30-A.mp3',8))
def banco(f,ini,a,b):
    from pcf_som import rd
    x=rd(f); x=np.stack([x,x],1) if x.ndim==1 else x; x=x[:-int(1.6*SR)] if '/eleven/' in f else x; pr=min(.6,ini,a); w=int(.1*SR); r=np.sqrt((filt(x.mean(1),200,'high')[:len(x)//w*w].reshape(-1,w)**2).mean(1)); L=int((b-a)*10)
    c=[(sum(r[j:j+L]<.12*np.median(r)),abs(j/10-ini),j/10) for j in range(0,max(1,len(r)-L))]; ini=min(c)[2]; pr=min(pr,ini); i0=int((ini-pr)*SR); y=x[i0:i0+int((b-a+pr+1.)*SR)]; falta=(b-a)-(len(y)/SR-pr)
    if falta>.05: print('  curta:',os.path.basename(f),round(falta,1),'s: repete com fusão'); k=int(.8*SR); z=x[int(.5*SR):int((falta+2.5)*SR)].copy(); g=np.linspace(0,1,k)[:,None]; y=np.concatenate([y[:-k],y[-k:]*(1-g)+z[:k]*g,z[k:]])
    return y,a-pr
def compoe(op):
    out=np.zeros((N,2)); import trilhas7 as t7
    for i,(a,n,_,alvo,ced,fe) in enumerate(CAT):
        ult=i+1==len(CAT); b=FIM if ult else CAT[i+1][0]-(0 if i else DG); fs=0 if ult else CAT[i+1][5]
        if n=='abertura': Q=t7.Pista('abertura',a-.6,b-a+1.2); t7.abertura(Q,'A'); y=np.concatenate([np.zeros((int(.5*SR),2)),Q.y]); t0=a-.6
        elif op=='C': y,t0=banco(*BANCO[n],a,b)
        elif op=='B' and n in ('festa','volta','vai','pergunta','fecho'):                # a bossa da página
            Q=t7.Pista(n,a,b-a+.6); fim=(FIM-3.45+.2-a) if ult else b-a; t7_mel=[]; be=60/{'festa':136,'volta':136,'vai':128,'pergunta':112}.get(n,124); t=.1+16*be*0
            for nt,d in (t7.MEL*(3 if ult else 2)): t7_mel.append((t+2*be,t7.m(nt) if hasattr(t7,'m') else m(nt),d*be*.95)); t+=d*be
            t7.bossa(Q,.05,fim,'C' if n in('festa','volta') else 'A',bpm=60/be,mel=[x for x in t7_mel if x[0]<fim-.3]); y=Q.y; t0=a
            if ult: R=Pista(a,b); ac(R,'violino/D5 cello/D3 viola/A3 viola/F#4 baixo_arco/D2',a+fim,2.4,.44,2800); [R.n('harpa',a+fim+j*.08,x,2,.5) for j,x in enumerate('D3 A3 D4 F#4 A4 D5'.split())]; z=R.y/np.abs(R.y).max()*np.abs(y).max()*.6; o=int(.6*SR); z=z[o:]; L=max(len(y),len(z)); y=np.pad(y,((0,L-len(y)),(0,0)))+np.pad(z,((0,L-len(z)),(0,0)))
        else: P=Pista(a,b); getattr(A_ if op=='A' else B_,n)(P,a,b); y=sala(P.y); t0=P.t0
        x=np.arange(len(y))/SR+t0; e=np.ones(len(y)); fe_=max(fe,.01)
        if i: e*=np.sin(np.clip((x-(a-fe_/2))/fe_,0,1)*np.pi/2)
        solta=max(fs,.05); fim=b+solta/2
        if fs<=.15 and not ult: solta=.35; fim=b+.33
        if not ult: e*=np.cos(np.clip((x-(fim-solta))/solta,0,1)*np.pi/2)
        y=filt(y*e[:,None],38,'high'); s=(x>=a)&(x<b); nv=np.sqrt((filt(y[s].mean(1),200,'high')**2).mean())+1e-9; i0=int((t0-(DG if i else 0))*SR); y=y/nv*.08
        if i0<0: y=y[-i0:]; i0=0
        L=min(len(y),N-i0); out[i0:i0+L]+=y[:L]
    out=out[:int((FIM-DG)*SR)]; k=int(.9*SR); out[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]; return out/np.abs(out).max()*.89
if __name__=='__main__': y=compoe(sys.argv[1]); sf.write(sys.argv[2],y.astype(np.float32),SR,subtype='PCM_24'); print('ok',sys.argv[1],len(y)/SR)
