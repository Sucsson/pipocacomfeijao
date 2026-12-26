# Vídeo 8 · trilha por sensação com CONTRASTE (26/12/2026). O André achou a primeira (trilha_sensacoes.py) "praticamente uma música só":
# mesmo tom, mesmos instrumentos, trechos curtos demais. Aqui são blocos com instrumento, andamento e tom próprios.
# Tempos = tempo do VÍDEO. uso: python3 trilha_blocos.py saida.wav ; python3 mix8.py K ; python3 trilha_blocos.py medir saida.wav
import sys, os, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ+'/../truman', AQ+'/../video6', AQ+'/../video7']
from trilha_sensacoes import (Pista, SR, N, FIM, m, filt, bumbo, timpano, caixa, pand, chocalho, madeira, bastao, ac, anda, cresce, corre, sala, GOLPES, BENG, DEVOLVE, TOMBO)
import trilhas7 as t7, trilhas1 as t1
BENG = 82.84                                            # o chapéu salta em 82,83 s (Agente 09)
CAT = [  # início, nome, sensação · mundo sonoro, nível, cede à voz, fusão
 (0.00, 'curioso',  'curiosidade · madeiras e pizzicato, ré',                      -4,  5, 0),
 (14.62, 'abertura', 'a casa do canal · bossa da página',                          -3,  5, .15),
 (17.10, 'casa',    'rotina · piano sozinho, valsa dura, fá',                      -6,  6, .3),
 (26.80, 'parque',  'nostalgia · realejo de parque, fá',                           -4.5, 5, .15),
 (32.35, 'perda',   'perda · o realejo perde o fôlego',                            -6,  6, .3),
 (36.00, 'suspeita', 'expectativa · só tambor',                                    -4,  4, .1),
 (38.70, 'acao',    'perigo e ação · percussão, metais e cordas, dó menor',        -1,  2.5, .03),
 (46.95, 'alarme',  'alarme · pulso eletrônico de telejornal, mi menor',           -3,  4, .05),
 (51.90, 'absurdo', 'absurdo · musiquinha de sala de espera, mi maior',            -4,  4, .03),
 (55.60, 'ficha',   'tensão que cresce · sintetizador grave e coração, lá menor',  -5,  5, .15),
 (63.90, 'critica', 'incômodo · o realejo volta desafinado',                       -5,  5, .3),
 (69.95, 'ese',     'possibilidade · um violão só, sol',                      -5,  6, .5),
 (73.75, 'gala',    'elegância · quarteto de cordas em valsa',                     -5,  6, .15),
 (77.10, 'amigos',  'travessura · piano de comédia muda, si bemol',                -3,  4, .03),
 (82.20, 'duelo',   'riso solto · o piano dispara',                                -1,  4, .03),
 (87.75, 'saudade', 'saudade que vira coragem · violoncelo e trompa, mi bemol',    -4.5, 5, .4),
 (94.45, 'amarelo', 'orgulho · orquestra aberta, mi bemol',                        -2,  4, .2),
 (97.00, 'misterio', 'mistério · vidro, quase nada',                               -7,  7, .6),
 (101.20, 'cidade', 'frieza · uma tecla de piano, sempre igual, fá sustenido',     -7,  6, .2),
 (113.50, 'vontade', 'delicadeza · flauta sozinha',                                -5,  5, .3),
 (118.30, 'flor',   'encantamento · harpa e orquestra, ré',                        -1.5, 4, .3),
 (121.00, 'conversa', 'curiosidade respondida · a música do começo, completa',     -4,  5, .3),
]
VIR = [(a, n) for a, n, *_ in CAT]; ALVO = {c[1]: c[3] for c in CAT}; CEDE = {c[1]: c[4] for c in CAT}
def S(P, t, x, g=.3, pan=0.): P.poe(t, np.stack([x, x], 1), g, pan)          # instrumento sintetizado dos vídeos aprovados
def marcado(P, a, b, be, cheio):
    """a música da curiosidade: madeira e corda beliscada"""
    q = 'D3 - A3 F#4 - A3 G#4 -'.split(); k = 0
    while a+k*be < b-.05:
        t = a+k*be; x = q[k % 8]
        if x != '-': P.n('marimba', t, x, .3, .62, -.2); P.n('viola_pizz', t, x, .3, .5, .25)
        if k % 8 in (0, 5): P.n('baixo', t, 'D2' if (k//16) % 2 == 0 else 'E2', .5, .7)
        if k % 4 == 2: madeira(P, t, .7)
        if cheio: chocalho(P, t, .8 if k % 2 == 0 else .5); k % 8 == 4 and S(P, t, t7.palma(k % 2), .22, .1)
        k += 1
def curioso(P, a, b):
    be = .19; marcado(P, .05, 3.55, be, False); P.frase('clar', .12, 'D4:1 F#4:1 G#4:3', be, .6, .1)
    P.frase('viola_pizz', 3.6, 'D4:1 F#4:1 G#4:1 C#5:1', be, .8); [P.n('xilo', 4.17, 'C#5', .3, .6, .2)]
    k = 0
    for t0, t1_ in ((4.75, 8.05), (8.45, 9.75)):              # a conta: só madeira batendo, cada dúvida para e pergunta
        for i, t in enumerate(np.arange(t0, t1_-.1, be)): madeira(P, t, .8 if i % 4 == 0 else .45); i % 4 == 0 and P.n('fag_st', t, 'D3' if (i//4) % 2 == 0 else 'F3', .2, .62, -.1)
    for t in (8.1, 9.8): P.frase('fag_st', t, 'F3:1 G#3:2', .16, .75, -.1)
    ac(P, 'cello/D3 viola/A3', 10.3, 1.7, .38, 1400); [P.n('harpa', 12.4+j*.1, x, 2.2, .66, .1*j-.2) for j, x in enumerate('D4 F#4 A4 D5 F#5'.split())]; ac(P, 'viola/A3 viola/F#4 cello/D3', 12.4, 2.2, .46, 2200)
def casa(P, a, b):
    be = .30; pr = ['F2 A3 C4', 'C2 G3 A#3', 'F2 A3 C4', 'C2 G3 A#3']; k = 0; t = a+.08
    while t < b-.2:
        r, x, y = pr[k % 4].split(); P.n('piano', t, r, .3, .62, -.2)
        for j in (1, 2): P.n('piano', t+j*be, x, .2, .5, .1); P.n('piano', t+j*be, y, .2, .5, .1)
        P.n('piano', t, ('A4', 'G4', 'C5', 'A#4')[k % 4], .35, .6, .2); t += 3*be; k += 1
def realejo(P, a, b, be, torto=0., some=False):
    mel = 'A4 - C5 F5 - E5 D5 - C5 A4 - - G4 - A#4 E5 - D5 C5 - A4 F4 - -'.split(); pr = ['F2 A3 C4', 'F2 A3 C4', 'A#2 D4 F4', 'F2 A3 C4', 'C3 G3 A#3', 'C3 G3 A#3', 'F2 A3 C4', 'F2 A3 C4']; k = 0; t = a
    while t < b-.05:
        u = (t-a)/(b-a); g = (1-.75*u if some else 1)*.34; bt = be*(1+.9*u**1.5 if some else 1); r, x, y = pr[(k//3) % 8].split(); d = lambda n: n+torto*(1 if k % 2 else -.6)
        f = lambda n, dur, w: S(P, t, t7.orgao(d(m(n)), dur, 6.0), w, 0)
        if k % 3 == 0: f(r, bt*.8, g*.9)
        else: f(x, bt*.4, g*.55); f(y, bt*.4, g*.55)
        n = mel[k % 24]
        if n != '-': f(n, bt*(1.8 if mel[(k+1) % 24] == '-' else .9), g)
        t += bt; k += 1
def parque(P, a, b): realejo(P, a+.05, b, .20); [P.n('glock', t, x, 1, .5, .3) for t, x in ((28.75, 'C5'), (30.8, 'F5'), (31.0, 'A5'), (31.6, 'C5'))]; [pand(P, t, .7) for t in np.arange(a+.45, b-.1, .6)]
def perda(P, a, b): realejo(P, a+.02, 35.6, .22, .12, True); S(P, 35.35, t7.orgao(m('F2'), .5, 3), .2)
def suspeita(P, a, b):
    for t, f in ((36.05, .6), (36.35, .4), (37.05, .7), (37.35, .5), (37.65, .5)): bumbo(P, t, f)
    timpano(P, 37.7, 'C2', 1., 1.0); [caixa(P, t, .3+.5*i/9) for i, t in enumerate(np.arange(37.95, 38.68, .08))]
def acao(P, a, b):
    be = .2; rif = 'C2 C2 D#2 C2 F2 C2 F#2 F2'.split()
    def motor(t0, t1_, passo, f, metais=True):
        for i, t in enumerate(np.arange(t0, t1_-.03, passo)):
            n = m(rif[i % 8]); P.n('cello_spic', t, n+12, .15, f, -.3); P.n('baixo_spic', t, n, .18, f, .1); P.n('viola_spic', t, n+24, .12, f-.1, .3)
            if metais and i % 8 in (0, 2, 4, 6): P.n('trb_st', t, n+12, .16, f+.05, -.15)
            bumbo(P, t, .95 if i % 8 in (0, 3, 6) else .35); i % 4 == 2 and caixa(P, t, .85)
    motor(38.76, 41.05, be, .78); timpano(P, 38.76, 'C2', 1.2); ac(P, 'trb/C3 trompa/G3 trompa/D#4', 38.78, 1.0, .75, 5000, 0); ac(P, 'trb/G#2 trompa/D#3 trompa/C4', 40.2, .8, .75, 5000, 0)
    for t, c in ((41.12, 'trb/G#2 trompa/D#3 trompa/C4 tuba/G#1'), (42.0, 'trb/A#2 trompa/F3 trompa/D4 tuba/A#1'), (42.75, 'trb/C3 trompa/G3 trompa/E4 tuba/C2')): ac(P, c, t, .62, .85, 6000, 0); timpano(P, t, 'C2', 1.1); bumbo(P, t, .9)      # o vilão entra de fanfarra
    motor(43.47, 46.0, .15, .72, False)
    for i, t in enumerate(GOLPES+(45.98,)): bumbo(P, t, 1.); timpano(P, t, 'C2', 1.3); caixa(P, t, 1.); ac(P, f"trb_st/{'C3 D#3 F3 F#3 G3 C3'.split()[i]} trompa_st/{'G3 C4 C4 D#4 D4 G3'.split()[i]} tuba/C2 trp_st/{'C4 D#4 F4 F#4 G4 C4'.split()[i]}", t, .25, 1., 7000, 0)
    P.frase('tuba', 46.35, 'G2:1 F#2:1 C2:1', .16, .85)       # estatelado
def alarme(P, a, b):
    be = .125; q = 'E2 E2 E3 E2 G2 E2 E3 F2'.split()
    for i, t in enumerate(np.arange(a+.02, b-.06, be)): S(P, t, t7.synbaixo(m(q[i % 8]), be*.8), .32); i % 2 or S(P, t, t7.brilho(.04, 90, 7000, i % 3), .5, .3); i % 4 == 0 and S(P, t, t7.bumbo(), .3)
    for t in np.arange(a+.05, b-.2, 1.0): [S(P, t+j*.125, t7.quad(m(n), .1, 2200), .55, .2) for j, n in enumerate(('B4', 'B4', 'C5'))]
    S(P, a, t1.pad([m(x) for x in ('E3', 'G3', 'B3')], b-a, .5, att=.3), .5); cresce(P, a, b-.1, -5, 0)
def absurdo(P, a, b):
    be = 60/126; pr = [[52, 68, 71, 75], [49, 68, 71, 76], [54, 66, 69, 73], [47, 66, 69, 75]]
    for i, t in enumerate(np.arange(a+.08, b-.1, be/2)):
        c = pr[(i//4) % 4]
        if i % 4 in (0, 3): S(P, t, t7.baixo_el(c[0], be*.6), .3)
        if i % 4 in (1, 2): [S(P, t, t7.vibes(n, .3), .22, .2) for n in c[1:]]
        S(P, t, t7.brilho(.05, 70, 6000, i % 3), .45, -.3)
    for j, n in enumerate((76, 80, 83, 80, 78, 76)): S(P, 55.12+j*.075, t7.vibes(n, .2), .25, .2) if j < 4 else None
def ficha(P, a, b):
    S(P, a, t1.pad([m('A2'), m('E3')], 7.5, .6, att=1.0), .55); t = a+.1; i = 0
    while t < 63.0:                                           # o coração acelera até a explosão
        u = max(0, (t-59.3)/3.7); S(P, t, t1.coracao(.7), .32+.2*u); S(P, t, t7.synbaixo(m('A1')+12, .3), .22+.2*u); t += .95-.55*u; i += 1
    for t, n in ((55.7, 'E4'), (57.5, 'C4'), (59.15, 'B3')): S(P, t, t1.piano(m(n), 2.2, .55, .5), .5, .2)
    S(P, 60.0, t1.riser(3.08, .9), .6); S(P, 60.4, t1.pad([m('A3'), m('A#3')], 2.6, .6, att=2.4), .5)
    bumbo(P, 63.1, 1.); timpano(P, 63.1, 'A1' if False else 'C2', 1.); S(P, 63.1, t7.gongo(3), .7)
def critica(P, a, b): realejo(P, a+.1, 69.6, .27, .38); [bumbo(P, t, .45) for t in np.arange(a+.1, 69, .81)]
def ese(P, a, b):
    for i, t in enumerate(np.arange(a+.1, b-.05, .26)): S(P, t, t7.nylon(m('G2 D3 B3 F#4 A2 E3 C4 G4'.split()[i % 8] if i < 8 else 'G2 D3 B3 F#4 B4 F#4 B3 D3'.split()[i % 8]), .8), .42, .15*(-1)**i)
def gala(P, a, b):
    be = .33; k = 0; t = a+.05
    while t < b-.1:
        r, x, y = ('A#2 F3 D4', 'F2 A3 D#4', 'A#2 F3 D4', 'F2 A3 D#4')[k % 4].split(); P.n('cello', t, r, be*1.1, .62, -.2, 3000)
        for j in (1, 2): P.n('viola_spic', t+j*be, x, .15, .5, .2); P.n('viola_spic', t+j*be, y, .15, .5, .2)
        t += 3*be; k += 1
    P.frase('violino', a+.05, 'D5:2 F5:1 D#5:2 C5:1 A#4:2 D5:1 C5:1', be, .6, .1)
def rag(P, a, b, p, f, dir=True):
    pr = [('A#2 F2', 'D4 F4', 'D5 F5 A#5 - F5 D5 - F5'), ('G2 D2', 'B3 F4', 'D5 F5 B5 - F5 D5 - B4'), ('C2 G2', 'E4 A#4', 'E5 G5 A#5 - G5 E5 - G5'), ('F2 C2', 'D#4 A4', 'D#5 A5 C5 - A5 F5 - D#5')]; i = 0
    while a+i*p < b-.03:
        t = a+i*p; bx, ac_, me = [x.split() for x in pr[(i//8) % 4]]; k = i % 8
        if k in (0, 4): P.n('piano', t, bx[k//4], .16, f+.08, -.3); P.n('tuba', t, bx[k//4], .16, f-.05, -.1)
        if k in (2, 6): [P.n('piano', t, x, .12, f-.05, -.1) for x in ac_]
        if dir and me[k] != '-': P.n('piano', t, me[k], .14, f, .3)
        if k in (2, 6): madeira(P, t, .6)
        i += 1
def amigos(P, a, b):
    P.frase('trb_st', 77.1, 'F3:1 A#3:1', .1, .8); rag(P, 77.32, b, .125, .7); [bumbo(P, t, .4) for t in np.arange(77.32, b, .5)]
def duelo(P, a, b):
    rag(P, a, BENG, .125, .7); rag(P, 83.3, DEVOLVE, .125, .7); rag(P, 84.9, TOMBO-.02, .088, .85)
    for t in (BENG, DEVOLVE): P.exato = True; bastao(P, t, 1.1); P.exato = False; ac(P, 'trb_st/B2 trp_st/F4 tuba/G2', t, .2, .9, 6000, 0)
    [caixa(P, t, .5) for t in np.arange(84.9, 86.45, .176)]; P.frase('trp_st', 85.6, 'F4:1 A#4:1 D5:1 F5:1 G5:1', .176, .8, .2)
    P.exato = True; bumbo(P, TOMBO, 1.); bastao(P, TOMBO, 1.); P.exato = False; [P.n('piano', TOMBO, x, .7, .95) for x in ('C2', 'F#2', 'B3', 'F4')]; ac(P, 'tuba/A#1 trb_st/E3', TOMBO, .3, 1., 6000, 0)
    P.frase('tuba', 87.0, 'F2:1 A#1:1', .22, .85); [P.n('piano', 87.22, x, .4, .7) for x in ('A#2', 'D4', 'F4', 'A#4')]
def saudade(P, a, b):
    P.frase('cello', a+.1, 'G3:1.5 A#3:.5 D#4:2 D4:1 C4:1', .62, .74, -.1, abafa=3500); ac(P, 'viola/G3 viola/A#3', 88.6, 1.8, .34, 1500)
    ac(P, 'cello/C3 viola/G3 viola/D#4', 90.45, 1.3, .5, 2200); ac(P, 'cello/G#2 viola/C4 viola/D#4', 91.8, 1.3, .56, 2600); ac(P, 'cello/A#2 viola/F3 viola/D4 violino/G#4', 93.1, 1.4, .66, 3500)
    P.frase('trompa', 91.8, 'D#4:1 F4:1 G4:2', .6, .66, .1); timpano(P, 93.0, 'A#1' if False else 'D#2', .8, 1.45); cresce(P, a, b, -5, 0)
def amarelo(P, a, b):
    ac(P, 'cello/D#3 viola/A#3 viola/G4 violino/D#5 baixo_arco/D#2', a+.03, 2.4, .72, 6000); P.frase('trompa', a+.05, 'G4:1 F4:.5 D#4:.5 A#4:3', .42, .85, -.1); P.frase('trompete', a+.05, 'G4:1 F4:.5 D#4:.5 A#4:3', .42, .6, .2); timpano(P, a+.03, 'D#2', 1.1); timpano(P, 95.75, 'A#2', .8)
    [P.n('harpa', a+j*.06, x, 2, .66, .1*j-.2) for j, x in enumerate('D#3 A#3 D#4 G4 A#4 D#5'.split())]
def misterio(P, a, b): [S(P, t, t7.vidro(m(n), 2.6), .6, p) for t, n, p in ((a, 'F#4', -.3), (98.3, 'C#5', .3), (99.6, 'D5', 0))]
def cidade(P, a, b):
    P.exato = True; [P.n('piano', t, 'F#4', .35, .55, 0) for t in np.arange(a+.05, 110.7, .5)]; [P.n('piano', t, 'F#2', .4, .5, 0) for t in np.arange(a+.05, 110.7, 2.0)]; P.exato = False
    for t in (111.05, 111.6, 112.3): P.n('piano', t, 'F#4', .35, .5)
    P.n('piano', 112.95, 'G4', 1.2, .62); S(P, 111.0, t7.vidro(m('G5')-12, 2.6), .4, .3)
def vontade(P, a, b): P.frase('flauta', a+.1, 'A4:1 B4:.5 C#5:.5 E5:2 D5:1 C#5:1 A4:1.5 -:.5 F#4:.5 A4:.5', .44, .72); ac(P, 'viola/D4 viola/A3', 116.2, 2.2, .26, 1500)
def flor(P, a, b):
    [P.n('harpa', a+.05+j*.07, x, 1.6, .55, .08*j-.35) for j, x in enumerate('D3 A3 D4 E4 F#4 A4 B4 D5'.split())]; ac(P, 'cello/D3 viola/A3 viola/F#4 baixo_arco/D2', a+.1, 2.7, .5, 3000, .2)
    [P.n('harpa', 120.0+j*.055, x, 2, .72, .08*j-.35) for j, x in enumerate('D4 F#4 A4 D5 E5 F#5 A5'.split())]; ac(P, 'violino/A4 violino/F#5 trompa/D4 trompa/A3', 120.3, .9, .75, 6000, .1); timpano(P, 120.3, 'D2', .8); [P.n('glock', 120.3+j*.12, x, 1.4, .55, .3) for j, x in enumerate(('A5', 'D5', 'F#5'))]
def conversa(P, a, b):
    be = .19; fim = FIM-3.45+.12; marcado(P, a+.1, 129.35, be, True); P.frase('clar', 122.45, 'D4:1 F#4:1', be, .55, .1); P.frase('harpa', 129.45, 'D4:1 F#4:1 G#4:1 C#5:3', be*.8, .75)
    marcado(P, 130.3, fim-.15, be, True)
    for t in np.arange(130.3, fim-1.6, be*16): ac(P, 'viola/A3 viola/F#4 cello/D3', t, be*7.5, .32, 2000); ac(P, 'viola/B3 viola/G4 cello/G2' if False else 'viola/B3 viola/G4 cello/G3', t+be*8, be*7.5, .32, 2000)
    P.frase('clar', fim, 'D4:1 F#4:1 A4:1 D5:4', be, .75, .1); P.frase('viola_pizz', fim, 'D4:1 F#4:1 A4:1', be, .8, .2); f = fim+be*3; ac(P, 'cello/D3 viola/A3 viola/F#4 baixo_arco/D2', f, 2., .55, 4000); [P.n('harpa', f+j*.05, x, 2, .66, .1*j-.2) for j, x in enumerate('D3 A3 D4 F#4 A4 D5'.split())]; timpano(P, f, 'D2', .6)
SECO = dict(casa=.10, parque=.10, acao=.14, alarme=.03, absurdo=.05, amigos=.06, duelo=.06, cidade=.30, vontade=.38, saudade=.30, amarelo=.30, flor=.32)
def compoe():
    out = np.zeros((N, 2)); g = globals()
    for i, (a, n, _, alvo, ced, fe) in enumerate(CAT):
        b = CAT[i+1][0] if i+1 < len(CAT) else FIM; fs = CAT[i+1][5] if i+1 < len(CAT) else 0
        if n == 'abertura': Q = t7.Pista('abertura', a-.6, b-a+1.2); t7.abertura(Q, 'A'); y = np.concatenate([np.zeros((int(.5*SR), 2)), Q.y]); t0 = a-.6
        else: P = Pista(a, b); g[n](P, a, b); y = sala(P.y, 1.3 if SECO.get(n, .15) < .25 else 2.4, SECO.get(n, .15)); t0 = P.t0
        x = np.arange(len(y))/SR+t0; e = np.ones(len(y)); fe_ = max(fe, .01)
        if i: e *= np.sin(np.clip((x-(a-fe_/2))/fe_, 0, 1)*np.pi/2)
        if i+1 < len(CAT): solta = max(fs, .18); e *= np.cos(np.clip((x-(b+.02+fs/2-solta*.4))/solta, 0, 1)*np.pi/2)
        y = filt(y*e[:, None], 38, 'high'); s = (x >= a) & (x < b); nv = np.sqrt((filt(y[s].mean(1), 200, 'high')**2).mean())+1e-9; y = y/nv*.08; i0 = int(t0*SR)
        if i0 < 0: y = y[-i0:]; i0 = 0
        L = min(len(y), N-i0); out[i0:i0+L] += y[:L]
    k = int(.9*SR); out[-k:] *= np.cos(np.linspace(0, np.pi/2, k))[:, None]; return out/np.abs(out).max()*.89
def medir(arq, cat):
    """contraste entre blocos vizinhos: 1 = mesmas notas/mesmo timbre; quanto menor, mais a troca se percebe"""
    y, _ = sf.read(arq); y = y.mean(1); V = []; H = []
    for i, c in enumerate(cat):
        a, b = c[0], cat[i+1][0] if i+1 < len(cat) else FIM; z = y[int(a*SR):int(b*SR)]; n = 8192; w = np.hanning(n)
        X = np.mean([np.abs(np.fft.rfft(z[k:k+n]*w))**2 for k in range(0, max(1, len(z)-n), n//2)], 0); f = np.fft.rfftfreq(n, 1/SR); s = (f > 70) & (f < 2500)
        c_ = np.zeros(12); np.add.at(c_, np.round(12*np.log2(f[s]/440)+69).astype(int) % 12, X[s]); q = np.geomspace(60, 9000, 25); t = np.array([X[(f >= u) & (f < v)].sum() for u, v in zip(q, q[1:])]); t = np.log10(t/t.sum()+1e-5)
        H.append(c_/np.linalg.norm(c_)); t = t-t.mean(); V.append(t/np.linalg.norm(t))
    h = [float(p@q) for p, q in zip(H, H[1:])]; v = [float(p@q) for p, q in zip(V, V[1:])]; print('notas em comum entre vizinhos: média', round(np.mean(h), 2), '· timbre parecido: média', round(np.mean(v), 2)); return h, v
if __name__ == '__main__':
    if sys.argv[1] == 'medir':
        medir(sys.argv[2], CAT)
    else: y = compoe(); sf.write(sys.argv[1], y.astype(np.float32), SR, subtype='PCM_24'); print('ok', len(y)/SR)
