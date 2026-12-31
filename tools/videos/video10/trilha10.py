# Vídeo 10 "Todo mundo quer ser galã" · 3 propostas de trilha. Instrumentos gravados de verdade: VSCO 2 CE (CC0), em /home/claude/v8/inst/vsco. Tempos em V() = tempo da voz -> tempo do vídeo.
# A "O figurino": uma valsa de galã veste a roupa de cada filme e nunca termina (para sempre na nota de espera); só resolve no fim, quando o papel é de quem assiste.
# B "O ensaio": pouca melodia, muito ritmo: palmas, estalos, pizzicatos e metais curtos, com humor. A praia do Ken ganha a bossa da página.
# C "Banco": faixas prontas do banco e da Meta Sound Collection.
# uso: python3 trilha10.py A|B|C saida.wav ; depois python3 mix10.py A|B|C
import sys, os, numpy as np, soundfile as sf
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQ,AQ+'/../video8',AQ+'/../video7',AQ+'/../lib']
from trilha_sensacoes import ac, anda, sala
from trilha_tema import Pista, SR, m, filt, bumbo, timpano, caixa, pand, chocalho, madeira
AB,N1=2.4,17.5; FALA=153.99; FIM=FALA+AB+.05+3.45; N=int(FIM*SR); V=lambda t:t+(AB if t>=N1 else 0)
from tempo10 import DG       # o gancho encurtou DG segundos: só a 'estreia' é tocada mais curta; o resto entra igual, DG segundos antes
CAT=[ # (início, nome, sensação, nível em relação à voz (dB), quanto a voz abaixa a música (dB), fusão de entrada)
 (0.,'estreia','noite de gala: o papel é seu',-6,7,0),(V(12.3),'nome','a música para no meio: qual é o meu nome?',-7,7,.1),(N1,'abertura','convite: a casa do canal',-3.5,7,.2),
 (V(17.5),'branca','anos 30, brincalhão',-7,7,.3),(V(33.5),'vitrine','bonito e vazio',-7.5,8,.4),(V(39.6),'tira','a beleza cai: castelo no escuro',-7,8,.15),
 (V(51.3),'fera','a fera aprende a valsar',-6,7,.5),(V(70.8),'espera','mesa para dois, cadeira vazia',-8,8,.5),(V(75.5),'ken','praia, sol e nada na cabeça',-6,7,.12),
 (V(87.7),'revolta','marcha pomposa de um rei sem reino',-5.5,7,.1),(V(98.74),'espelho','quase só o ambiente: ninguém perguntou',-9,7,.2),(V(106.8),'livro','relógio, rotina, uma voz de fora',-7,8,.4),
 (V(124.3),'card','mistério',-7,8,.3),(V(128.7),'papel','calor: o papel é de quem assiste',-6.5,8,.5),(V(143.6),'fecho','a melodia enfim termina',-6,7,.6)]
VIR=[(c[0],c[1]) for c in CAT]; ALVO={c[1]:c[3] for c in CAT}; CEDE={c[1]:c[4] for c in CAT}
# a valsa do galã, em ré: a 1ª metade para na espera (dó sustenido); só a 2ª metade resolve
T1='A4:1 D5:1.5 E5:.5 F#5:1 E5:1 D5:1 B4:1 E5:1.5 D5:.5 C#5:3'; T2='A4:1 D5:1.5 E5:.5 F#5:1 A5:1 F#5:1 E5:1.5 D5:.5 C#5:1 D5:3'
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
class A_:
    def estreia(P,a,b):
        be=.40; timpano(P,.05,'D3',.6); valsa(P,.05,b-.3,be,('baixo','trompa_st'),.5); P.frase('violino',.05,T1,be,.62,.1); P.frase('trompete',.05,T1,be,.42,-.1); P.frase('violino',.05+12*be,T2.replace('D5:3','C#5:2'),be,.6,.1); P.frase('flauta',.05+12*be,T2.replace('D5:3','C#5:2'),be,.5,.3)
        ac(P,'viola/A3 cello/D3',.05,4.6,.4,2600); ac(P,'viola/F#3 cello/D3',.05+12*be,4.6,.4,2600); ac(P,'viola/E4 cello/A2',8.9,1.35,.34,2000,.3); ac(P,'violino/D5 viola/F#4 viola/A3 cello/D3',10.7-DG*.7,2.0-DG*.3,.42,2600,.2); [P.n('harpa',9.9+j*.07,x,1.4,.45,.2) for j,x in enumerate('D4 F#4 A4 D5 F#5'.split())]
    def nome(P,a,b): P.n('clar',a+.15,'C#5',1.2,.42,.2); P.n('viola_pizz',13.9,'A3',.3,.5); P.n('viola_pizz',14.3,'C#4',.3,.5); P.n('fag_st',15.1,'A2',.3,.62,-.2); P.n('fag_st',15.55,'G#2',.3,.62,-.2); P.n('cello_trem',a+.1,'A3',4.6,.24,-.1,1200,.5); P.n('glock',16.9,'C#6',1.,.36,.3)
    def branca(P,a,b):
        be=.26; dois(P,a+.05,b-.1,be,('baixo','viola_pizz'),.55,'D D G A D Bm Em A'); t='A4:1 D5:1 E5:1 F#5:1 E5:1 D5:1 B4:2 B4:1 E5:1 D5:1 C#5:3 A4:2'
        P.frase('clar_st',a+.05,t,be,.55,.2); P.frase('clar',a+.05+16*be,t,be,.45,.2); P.frase('oboe_st',a+.05+32*be,t,be,.5,-.2); P.frase('clar_st',a+.05+48*be,'A4:1 D5:1 E5:1 F#5:1 E5:1 D5:1 C#5:4',be,.5,.2)
        [P.n('glock',a+.05+k*16*be+15*be,'A5',.6,.36,.3) for k in range(3)]; P.frase('fag_st',a+.05+32*be,'D3:1 A2:1 D3:1 F#3:1 G3:1 E3:1 C#3:1 A2:1 G2:1 B2:1 E3:1 G3:1 A3:2 A2:2',be,.5,-.25)
    def vitrine(P,a,b): be=.5; P.frase('glock',a+.1,T1,be,.42,.25); P.frase('harpa',a+.1,T1,be,.4,-.2,-12); ac(P,'viola/A4 violino/F#5 viola/D4',a,b-a,.24,3000)
    def tira(P,a,b):
        P.n('cello_trem',a,'A2',1.2,.4,-.1,1300,.2); P.n('viola',a,'C#4',1.,.36,.2,1600); timpano(P,V(40.3),'D2',.8); P.n('piano',V(40.3),'D1',3,.7); ac(P,'cello_trem/D3 baixo_trem/D2',V(40.3),5.4,.42,1100,.4); ac(P,'cello_trem/A#2 baixo_trem/A#1',V(45.6),5.6,.4,1100,.4)
        P.frase('fag',V(42.2),men(T1),.5,.5,-.2,-12); P.frase('clar',V(48.),'F4:1 E4:.5 D4:.5 C#4:2.5',.55,.42,.2)
    def fera(P,a,b):
        be=.42; valsa(P,a+.05,b-.1,be,('baixo','viola_pizz'),.5,'Dm Bb Gm A Dm Bb A D D Bm Em A D Bm Em A'); P.frase('fag',a+.05,men(T1),be,.55,-.2,-12); P.frase('fag_st',a+.05+12*be,men(T2),be,.5,-.2,-12); P.frase('clar',a+.05+12*be,men(T2),be,.42,.2)
        P.frase('violino',a+.05+24*be,T1,be,.55,.1); P.frase('clar',a+.05+24*be,T1,be,.42,.2); ac(P,'viola/A3 cello/D3',a+24*be,5.,.36,2400); P.frase('violino',a+.05+36*be,T2.replace('D5:3','C#5:3'),be,.55,.1); P.frase('trompa',a+.05+36*be,T2.replace('D5:3','C#5:3'),be,.42,-.2,-12); ac(P,'viola/F#3 cello/D3',a+36*be,4.6,.38,2400)
    def espera(P,a,b): P.frase('oboe',a+.3,'A4:1 D5:1.5 E5:.5 C#5:3',.55,.4,.2); ac(P,'cello/A2 viola/E3',a,b-a+.2,.3,1300); P.n('harpa',a+3.4,'C#5',1.4,.4,.2)
    def ken(P,a,b):
        be=.24; loop(P,a,b-.1,be,[('marimba','D4 F#4 A4 F#4 B3 F#4 A4 F#4 G3 D4 B4 D4 A3 E4 G4 E4','8565856585658565',1,-.2),('baixo','D2 - - D2 B1 - - B1 G1 - - G1 A1 - - A1','9006900690069006',1.1,0)],.55)
        [chocalho(P,a+.05+k*be,(.55,.3)[k%2]) for k in range(int((b-a-.1)/be))]; [pand(P,a+.05+k*4*be+2*be,.5) for k in range(int((b-a-.1)/be/4))]; P.frase('flauta_st',a+.05,'A4:1 D5:1 D5:1 E5:1 F#5:1 E5:1 D5:2 B4:1 E5:1 D5:2 C#5:4',be,.6,.2); P.frase('flauta',a+.05+16*be,'A4:1 D5:1 D5:1 E5:1 F#5:1 A5:1 F#5:2 E5:1 D5:1 E5:2 C#5:4',be,.5,.2); P.frase('flauta_st',a+.05+32*be,'A4:1 D5:1 D5:1 E5:1 F#5:1 E5:1 D5:2 B4:1 E5:1 D5:2 C#5:4',be,.55,.2)
    def revolta(P,a,b):
        be=.30; c=V(97.15); k=0; t=a+.05
        while t<c-.1:
            caixa(P,t,.75 if k%2==0 else .5); k%4==3 and [caixa(P,t+be*j/3,.35) for j in (1,2)]
            if k%2==0: bumbo(P,t,.6); P.n('tuba',t,('D2','A1')[k//2%2],.25,.65)
            t+=be; k+=1
        tm='A3:1 D4:1.5 E4:.5 F#4:1 E4:1 D4:2 B3:1 E4:1.5 D4:.5 C#4:4 '; P.frase('trompa_st',a+.05,tm+'A3:1 D4:1.5 E4:.5 F#4:1 A4:1 F#4:2 E4:2 C#4:3',be,.72,-.1); P.frase('trp_st',a+.05,tm+'A3:1 D4:1.5 E4:.5 F#4:1 A4:1 F#4:2 E4:2 C#4:3',be,.62,.2,12); P.frase('trb_st',a+.05,tm,be,.6,.3,-12)
        [(timpano(P,x,'D2',.8),P.n('trb_st',x,'D3',.2,.7)) for x in (c,)]; [madeira(P,V(98.12)+j*.10,1.7-.25*(j%3)) for j in range(6)]         # cavalinho: cascos de madeira
    def espelho(P,a,b): P.n('piano',a+.2,'D2',3.5,.5); P.frase('piano',a+1.0,'A4:1 D5:1.5 E5:.5 F#5:1 E5:1 D5:1 C#5:3',.62,.4,.1); P.n('viola',a-.15,'A3',6.4,.3,-.1,1200,.2); P.n('piano',V(105.3),'C#4',2.2,.45,.1); P.n('cello',V(104.),'A2',3.,.24,-.2,900,.4)
    def livro(P,a,b):
        q=V(115.6); be=.25; ac(P,'cello/D3',a,q-a+.4,.42,1100,.0); [madeira(P,t,(.55,.35)[i%2]) for i,t in enumerate(np.arange(a+.1,q-.3,.5))]; loop(P,a+.05,q-.3,be,[('viola_pizz','D4 - A3 - D4 - A3 -','80608060',1,.2),('baixo','D2 - - - A1 - - -','90006000',1,-.1)]); P.frase('clar_st',V(110.),'A4:1 A4:1 A4:1 A4:1 D5:2 A4:2 A4:1 A4:1 A4:1 A4:1 C#5:4',be,.5,.2)
        P.n('glock',q,'D6',1.4,.4,.3); ac(P,'violino/A5 violino/D5',q,8.4,.22,4000,.4); P.frase('harpa',q+.4,T1,.42,.45,.2); [madeira(P,t,.3) for t in np.arange(q+.5,b-.4,1.)]; ac(P,'cello/D3 viola/F#3',q-.05,b-q+.3,.28,1500)
    def card(P,a,b): anda(P,'viola_pizz',a+.05,b-.2,.3,'D4 F#4 G#4 F#4',.42,.2); anda(P,'baixo',a+.05,b-.2,1.2,'D2 E2',.45); P.n('glock',a+1.5,'G#5',1.3,.38,.3); P.frase('harpa',a+2.6,'A4:.5 B4:.5 C#5:2',.3,.48,.2)
    def papel(P,a,b):
        be=.62; P.frase('piano',a+.1,T1,be,.48,.0); ac(P,'cello/D3 viola/A3',a,3.7,.3,1500); ac(P,'cello/E3 viola/B3',a+6*be,1.9,.3,1500); ac(P,'cello/A2 viola/E3',a+9*be,1.9,.32,1500)
        P.frase('piano',a+.1+12*be,T1,be,.5,.0); P.frase('viola',a+.1+12*be,T1,be,.42,.2,-12,abafa=2200); ac(P,'cello/D3 viola/F#3',a+12*be,3.8,.34,1700); ac(P,'cello/B2 viola/E3',a+18*be,1.9,.34,1700); ac(P,'cello/A2 viola/E3',a+21*be,1.9,.36,1700)
    def fecho(P,a,b):
        fim=FIM-3.45+.2; n=8; be=(fim-a-.05)/(3*n-3); valsa(P,a+.05,fim-.05,be,('baixo','viola_pizz'),.5); P.frase('violino',a+.05,T1+' '+T2[:-5],be,.55,.1); P.frase('flauta',a+.05+12*be,T2[:-5],be,.45,.3); ac(P,'viola/A3 cello/D3',a,(fim-a)/2,.34,2400); ac(P,'viola/F#3 cello/D3',a+(fim-a)/2,(fim-a)/2,.38,2400)
        ac(P,'violino/D5 cello/D3 viola/A3 viola/F#4 baixo_arco/D2',fim,2.6,.5,3000); [P.n('harpa',fim+j*.08,x,2,.5,.1*j-.2) for j,x in enumerate('D3 A3 D4 F#4 A4 D5'.split())]; P.n('glock',fim+.6,'D6',1.8,.42,.3)
class B_:
    def estreia(P,a,b):
        be=.23; loop(P,a,b-.2,be,[('viola_pizz','D4 - F#4 A4 - F#4 D4 - B3 - D4 F#4 - E4 C#4 -','8056805680568056',1,.2),('baixo','D2 - - D2 - - A1 - B1 - - B1 - - A1 -','9005007090050070',1.1,-.1)]); [palma(P,a+.03+(2+4*k)*be,.5) for k in range(int((b-a-.4)/be/4))]
        [P.n(i,t,x,.22,.62,p) for t in (a+7*be+.03,a+23*be+.03,a+39*be+.03) for i,x,p in (('trp_st','A4',.2),('trb_st','F#3',-.2),('trp_st','D5',.1))]; caixa(P,b-.5,.5); caixa(P,b-.38,.6)
    def nome(P,a,b): P.n('trb_st',a+.1,'D3',.2,.6); P.n('viola_pizz',13.9,'D4',.3,.55); P.n('viola_pizz',14.3,'G#4',.3,.55); [madeira(P,t,.55) for t in (12.9,13.4,14.9,15.4,15.9)]; P.n('tuba',15.12,'D2',.3,.65); P.n('tuba',15.6,'C#2',.4,.65); P.n('cello_trem',a+.1,'D3',4.6,.22,0,1100,.5)
    def branca(P,a,b):
        be=.23; dois(P,a+.05,b-.1,be,('baixo','trompa_st'),.5,'D D G A'); [caixa(P,a+.05+(1+2*k)*be,.35) for k in range(int((b-a-.3)/be/2))]; loop(P,a,b-.1,be/2*2,[('xilo','A4 - D5 - F#5 - E5 D5 B4 - E5 - C#5 - - -','8060806580608000',.85,.25)]); [P.n('trp_surd',a+.05+k*16*be+12*be,x,.7,.45,.2) for k,x in enumerate(('A4','C#5','E5'))]
    def vitrine(P,a,b): loop(P,a,b-.1,.3,[('harpa','D5 A4 F#4 A4 C#5 A4 E4 A4','75657565',1,.2)]); ac(P,'viola/A3 viola/F#4',a,b-a,.24,2400); [P.n('glock',a+t,x,1.,.34,.3) for t,x in ((1.2,'F#5'),(3.6,'E5'))]
    def tira(P,a,b): t=V(40.3); P.n('cello_trem',a,'A2',1.2,.4,-.1,1300,.2); P.n('viola',a,'C#4',1.,.36,.2,1600); bumbo(P,t,.9); P.n('piano',t,'D1',3,.7); loop(P,V(42.),b-.1,.4,[('cello_spic','D3 - D3 F3 - D3 C#3 -','80670760',.9,-.2),('baixo','D2 - - - - - A1 -','90000070',1,0)]); ac(P,'cello_trem/D3 viola/F3',t,b-t,.34,1100,.4); [bumbo(P,x,.5) for x in np.arange(V(42.),b-.2,1.6)]; P.frase('fag_st',V(47.),'D3:1 F3:1 E3:1 C#3:2 D3:2',.4,.55,-.2)
    def fera(P,a,b):
        be=.23; loop(P,a,b-.1,be,[('fag_st','D3 - A2 - D3 F3 A2 -','80608560',1,-.25),('viola_pizz','- - D4 - - - F4 -' if False else '- - A3 - - - D4 -','00600060',1,.2),('baixo','D2 - - - A1 - - -','90007000',1,0)]); [madeira(P,a+.03+(2+4*k)*be,.35) for k in range(int((b-a-.3)/be/4))]
        q=V(58.); P.frase('clar_st',q,'D5:1 E5:1 F#5:2 A4:2 D5:1 E5:1 F#5:2 E5:4',be,.5,.2); q=V(62.5); ac(P,'viola/A3 viola/F#4 cello/D3',q,4.6,.36,2200); ac(P,'viola/B3 viola/G4 cello/G2',V(67.1),3.8,.34,2200); P.frase('clar',q,'F#4:4 A4:4 G4:4 E4:4',be,.42,.2)
    def espera(P,a,b): ac(P,'cello/B2 viola/F#3',a,b-a-.2,.3,1300); [madeira(P,t,.35) for t in np.arange(a+.3,b-.4,.92)]; P.n('piano',a+.2,'B1',2.5,.42); P.n('clar',V(74.1),'C#5',1.2,.4,.2)
    ken=None
    def revolta(P,a,b):
        be=.23; c=V(97.15); t=a+.05; k=0
        while t<c-.08: caixa(P,t,(.8,.35,.5,.35)[k%4]); k%4==0 and (bumbo(P,t,.8),timpano(P,t,'D2',.6)); t+=be; k+=1
        anda(P,'tuba',a+.05,c-.1,be*2,'D2 D2 F2 D2 A1 A1 C2 D2',.65); anda(P,'trb_st',V(91.),c-.1,be*2,'D3 D3 F3 D3 A3 A3 G3 F3',.62,.2); anda(P,'trp_st',V(94.),c-.1,be*2,'A4 A4 C5 A4 D5 D5 C5 A4',.55,-.2); timpano(P,c,'D2',.9); [madeira(P,V(98.12)+j*.10,1.7-.25*(j%3)) for j in range(6)]
    def espelho(P,a,b): P.n('piano',a+.2,'D2',3.5,.5); P.n('viola',a+.3,'D4',7.,.24,.1,1300,.5); P.n('cello',a+.3,'A2',7.,.24,-.1,900,.5); [madeira(P,t,.28) for t in np.arange(a+1.,b-.6,1.38)]; P.n('piano',V(105.3),'D3',2.2,.42)
    def livro(P,a,b):
        q=V(115.6); [madeira(P,t,(.6,.4)[i%2]) for i,t in enumerate(np.arange(a+.1,b-.2,.46))]; loop(P,a+.05,q-.2,.23,[('marimba','D4 - D4 - A3 - D4 -','80608060',1,-.2),('baixo','D2 - - - - - A1 -','90000060',1,0)]); loop(P,q,b-.1,.23,[('marimba','D4 - G#4 - F#4 - D4 E4','80607065',.9,-.2),('baixo','D2 - - - - - E2 -','90000060',1,0)]); P.n('glock',q,'G#5',1.5,.42,.3); P.n('glock',V(119.5),'A5',1.5,.38,.3); ac(P,'viola/D4 cello/D3',q,8.4,.26,1500,.4)
    def card(P,a,b): [madeira(P,t,.42) for t in np.arange(a+.05,b-.2,.46)]; anda(P,'viola_pizz',a+.05,b-.2,.23,'D4 - G#4 - F#4 - G#4 -',.45,.2); P.n('piano',a+.05,'D2',2.5,.5); P.n('glock',a+1.6,'G#5',1.3,.38,.3)
    def papel(P,a,b): loop(P,a+.4,b-.1,.31,[('harpa','D4 F#4 A4 F#4 B3 F#4 A4 F#4 G3 D4 B4 D4 A3 E4 G4 E4','7455745574557455',1,.2)]); [ac(P,q,a+k*4*.62,2.6,.32,1700,.3) for k,q in enumerate(('cello/D3 viola/A3','cello/G2 viola/B3','cello/D3 viola/F#3','cello/B2 viola/D4','cello/G2 viola/B3','cello/A2 viola/E3'))]; [madeira(P,t,.22) for t in np.arange(a+3,b-.3,1.24)]
    fecho=None
M_=AQ+'/../assets/musicas/'; E=M_+'eleven/'; SOL=M_+'alegre - Sunny Day Instrumental (Meta Sound Collection).m4a'; COM=M_+'comedia - Bag Of Tricks (Meta Sound Collection).m4a'
BANCO=dict(estreia=(E+'superacao-anos-70-fanfarra-C.mp3',8),nome=(E+'misterio-caixa-de-musica-C.mp3',1),branca=(E+'orquestra-desenho-anos-30-C.mp3',1),vitrine=(E+'misterio-caixa-de-musica-C.mp3',9),tira=(E+'epico-orquestral-tragico-A.mp3',6),
 fera=(E+'orquestra-desenho-anos-30-B.mp3',0),espera=(E+'misterio-caixa-de-musica-A.mp3',0),ken=(SOL,43),revolta=(E+'superacao-anos-70-fanfarra-A.mp3',6),espelho=(E+'misterio-caixa-de-musica-B.mp3',0),livro=(COM,8),card=(E+'misterio-caixa-de-musica-B.mp3',11),papel=(E+'orquestra-desenho-anos-30-A.mp3',0),fecho=(E+'orquestra-desenho-anos-30-A.mp3',8))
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
        elif op=='B' and n in ('ken','fecho'):                # a bossa da página
            Q=t7.Pista(n,a,b-a+.6); fim=(FIM-3.45+.2-a) if ult else b-a; t7_mel=[]; be=60/(124 if ult else 132); t=.1+16*be*0
            for nt,d in (t7.MEL*(3 if ult else 2)): t7_mel.append((t+2*be,t7.m(nt) if hasattr(t7,'m') else m(nt),d*be*.95)); t+=d*be
            t7.bossa(Q,.05,fim,'A' if ult else 'C',bpm=60/be,mel=[x for x in t7_mel if x[0]<fim-.3]); y=Q.y; t0=a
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
