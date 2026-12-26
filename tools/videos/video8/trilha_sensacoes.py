# Vídeo 8 · trilha por SENSAÇÃO (método do André, 26/12/2026): primeiro o catálogo do que cada trecho expressa, depois a música.
# Tempos = tempo do VÍDEO. Instrumentos gravados de verdade: VSCO 2 CE (CC0), leitor de amostras de trilha_tema.py.
# uso: python3 trilha_sensacoes.py saida.wav     depois: python3 mix8.py S
import sys, os, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ+'/../video7']
from trilha_tema import (Pista, SR, N, FIM, m, filt, bumbo, timpano, caixa, pand, chocalho, madeira, bastao)
# (início, nome, sensação, nível em relação à voz (dB), quanto a voz abaixa a música (dB), entrada: segundos de fusão)
CAT = [
 (0.00, 'curioso',    'curiosidade: uma pergunta no ar',               -6,  7, 0),
 (4.60, 'calculo',    'dúvida: a cabeça fazendo conta',                -8,  8, .3),
 (10.10, 'virada1',   'suspensão, e a vontade reaparece',              -8,  8, .5),
 (14.62, 'abertura',  'convite: a casa do canal',                      -3.5, 7, .25),
 (17.10, 'casa',      'ironia: rotina comportada demais',              -9,  8, .5),
 (26.80, 'parque',    'nostalgia: lembrança de infância',              -7,  7, .6),
 (32.35, 'perda',     'perda: a cor vai embora',                       -9,  8, .8),
 (36.00, 'suspeita',  'expectativa: tem coisa vindo',                  -8,  7, .4),
 (38.70, 'colapso',   'perigo: urgência',                              -4,  5, .08),
 (41.10, 'deus',      'arrogância: o vilão se acha enorme',            -4,  5, .25),
 (43.45, 'hulk',      'ação: pancada atrás de pancada',                -1.5, 3, .03),
 (46.10, 'tapete',    'graça: o vilão estatelado',                     -7,  5, .1),
 (46.95, 'alarme',    'alarme: ninguém está ouvindo',                  -6,  6, .3),
 (51.90, 'absurdo',   'absurdo: conversa fiada no fim do mundo',       -8,  7, .06),
 (55.60, 'percebeu',  'curiosidade: cair a ficha',                     -8,  8, .3),
 (59.30, 'tensao',    'tensão que cresce até explodir',                -6,  6, .5),
 (63.90, 'critica',   'incômodo: aplaudir a tragédia',                 -8,  8, .5),
 (69.95, 'ese',       'possibilidade: abre uma janela',                -7,  8, .6),
 (73.75, 'gala',      'elegância: todo mundo igual',                   -8,  8, .4),
 (77.05, 'amigos',    'travessura: chegaram os dois',                  -6,  7, .25),
 (82.20, 'duelo',     'riso solto: a briga boba',                      -3,  6, .1),
 (87.75, 'sumida',    'saudade',                                       -9,  8, .5),
 (90.40, 'coragem',   'coragem que cresce',                            -6,  7, .7),
 (94.45, 'amarelo',   'orgulho: a cor inteira',                        -4,  6, .4),
 (97.00, 'convite',   'mistério: vem um segredo',                      -9,  8, .6),
 (101.20, 'cidade',   'frieza: tudo certinho, nada vivo',              -9,  8, .5),
 (111.00, 'irmaos',   'estranhamento: algo saiu do lugar',             -9,  7, .3),
 (113.50, 'vontade',  'delicadeza: a primeira vontade',                -7,  7, .6),
 (117.90, 'flor',     'encantamento',                                  -3,  5, .5),
 (121.00, 'pergunta', 'curiosidade: a conversa com quem assiste',      -7,  8, .6),
 (130.10, 'convida',  'acolhimento: fica por aqui',                    -7,  8, .5),
]
VIR = [(a, n) for a, n, *_ in CAT]
ALVO = {n: v for _, n, _, v, _, _ in CAT}; CEDE = {n: d for _, n, _, _, d, _ in CAT}
GOLPES = (43.62, 44.05, 44.40, 45.12, 45.47)            # as pancadas do Hulk, medidas no som original e nos quadros
BENG, DEVOLVE, TOMBO = 83.0, 84.62, 86.5
PERG = 'D4:.5 F#4:.5 G#4:1'                             # a pergunta: sobe e não resolve (o sol sustenido fica no ar)
RESP = 'D4:.5 F#4:.5 A4:.5 D5:1.5'                      # a mesma pergunta, respondida: o carro amarelo
def ac(P, insts, t, dur, f, abafa=2200, incha=.3):
    for i, x in enumerate(insts.split()): a, b = x.split('/'); P.n(a, t, b, dur, f, (-.35, .3, 0, -.15, .2)[i % 5], abafa, incha)
def anda(P, inst, t0, t1, passo, notas, f=.55, pan=0., des=None, dur=None, abafa=2600):
    q = notas.split(); k = 0
    while t0+k*passo < t1-.05:
        x = q[k % len(q)]; g = 1 if des is None else int(des[k % len(des)])/9
        if x != '-' and g: P.n(inst, t0+k*passo, x, dur or passo*.9, f*(.6+.4*g), pan, abafa)
        k += 1
def cresce(P, t0, t1, a=-14., b=0.):                    # desenho de volume dentro do trecho
    x = np.arange(len(P.y))/SR+P.t0; P.y *= (10**(np.interp(x, [t0, t1], [a, b])/20))[:, None]

def curioso(P, a, b):
    be = .30; anda(P, 'marimba', a+.05, 3.55, be, 'D3 - A3 F#4 - A3 E4 -', .55, -.2); anda(P, 'baixo', a+.05, 3.55, be*8, 'D2 E2', .55)
    P.frase('clar', .1, PERG, .34, .5, .15); P.n('glock', 2.22, 'A5', 1.5, .42, .3); P.n('glock', 2.42, 'D6', 1.5, .4, .3)
    P.frase('harpa', 3.62, 'D4:.5 F#4:.5 G#4:.5 C#5:2', .26, .6, .2); P.n('viola', 3.7, 'G#4', .9, .3, 0, 1800)
def calculo(P, a, b):
    be = .28; anda(P, 'marimba', a, b-.2, be, 'D3 F3 D3 G#3 D3 F3 D3 A3', .5, -.2, '95759575'); anda(P, 'baixo', a, b-.2, be*4, 'D2 - D2 C2', .45)
    anda(P, 'viola_pizz', 7.0, b-.2, be*2, 'A3 G#3', .4, .3); anda(P, 'clar_st', 8.45, b-.3, be*2, 'F4 D4', .35, .2)
    for t in (4.62, 8.05, 9.72): P.frase('fag_st', t, 'D3:.5 F3:.5 G#3:1', .3, .55, -.1)          # cada dúvida termina subindo
def virada1(P, a, b):
    ac(P, 'cello/D3 baixo_arco/D2', a, 2.3, .35, 1200); P.n('clar', 11.75, 'G#4', .7, .3, .1, 1800, .4)
    ac(P, 'cello/D3 viola/A3 viola/F#4', 12.4, 2.3, .4, 2000, .5)
    for j, x in enumerate('D4 F#4 A4 D5 F#5'.split()): P.n('harpa', 12.45+j*.11, x, 2, .5, .1*j-.2)
    P.n('glock', 12.95, 'A5', 1.5, .35, .3)
def casa(P, a, b):                                      # um passo certinho, de quem nunca sai da linha
    be = .33
    for t0, t1 in ((17.15, 21.05), (21.6, 25.05), (25.75, b)):
        anda(P, 'fag_st', t0, t1, be*2, 'D3 A2 D3 A2 G2 D3 A2 A2', .42, -.2); anda(P, 'clar_st', t0+be, t1, be*2, 'F#4 E4 F#4 E4 G4 F#4 E4 E4', .36, .2); anda(P, 'viola_pizz', t0+be, t1, be*2, 'A3 G3 A3 G3 B3 A3 G3 G3', .34, .3)
    for t in (21.12, 25.2): P.n('baixo', t, 'D2', .5, .6); P.n('fag_st', t, 'D3', .2, .5)          # "branca", "cinza": ponto final
def valsa(P, a, b, be, pr, mel, inst, f, lead, fl):
    k = 0; t = a
    while t < b-.1:
        r, x, y = pr[k % len(pr)].split(); P.n('baixo', t, r, be, f, -.1); [P.n(inst, t+be*j, z, be*.6, f*.8, .2) for j in (1, 2) for z in (x, y)]; t += 3*be; k += 1
    P.frase(lead, a, mel, be, fl, -.15, 0, 0., 1.05)
def parque(P, a, b):
    valsa(P, a+.05, b, .30, ['D2 F#4 A4', 'A2 E4 G4', 'D2 F#4 A4', 'G2 D4 B4'], 'A4:1 D5:1 F#5:1 E5:2 C#5:1 D5:1 A4:1 F#4:1 G4:2 B4:1 A4:2 F#4:1 E4:3', 'harpa', .45, 'flauta', .48)
    for t in (30.8, 31.4): P.n('glock', t, 'F#5', 1.4, .35, .3); P.n('glock', t+.3, 'A5', 1.4, .33, .3)
def perda(P, a, b):
    ac(P, 'cello/D3 viola/F3 viola/A3', a, 1.9, .36, 1500); ac(P, 'cello/C3 viola/E3', 34.2, 1.3, .33, 1200); ac(P, 'cello/D3 baixo_arco/D2', 35.3, 1.1, .36, 1000)
    P.frase('fag', 32.4, 'A3:1 F3:1 E3:1 D3:2', .42, .4)
def suspeita(P, a, b):
    P.frase('fag_st', a+.05, 'D3:.5 F3:.5 G#3:1', .28, .6); ac(P, 'cello_trem/D3 baixo_trem/D2', 37.0, b-37.0, .45, 1800); timpano(P, 37.2, 'D2', .75, b-37.2)
def corre(P, a, b, passo, r, f):                        # cordas em galope
    k = 0; des = '94479447'; s = [0, 0, 0, 0, 3, 0, -2, 0]
    while a+k*passo < b-.03:
        g = int(des[k % 8])/9; n = m(r)+s[k % 8]; P.n('cello_spic', a+k*passo, n+12, .12, f*(.6+.4*g), -.25); k % 2 or P.n('baixo_spic', a+k*passo, n, .15, f*(.6+.4*g), .1); P.n('viola_spic', a+k*passo, n+24, .1, f*.8*g, .3); k += 1
def colapso(P, a, b):
    corre(P, 38.76, b, .10, 'D2', .72); [bumbo(P, t, .75) for t in (38.76, 39.56, 40.36)]; timpano(P, 38.76, 'D2', .9); [timpano(P, t, 'A2', .6) for t in (39.86, 40.66)]
    ac(P, 'trombone/D3 trompa/A3', 38.78, .9, .5) if False else ac(P, 'trb/D3 trompa/A3', 38.78, .9, .5)
def deus(P, a, b):
    corre(P, a, 43.30, .10, 'D2', .45); ac(P, 'trb/A#2 trompa/F3 trompa/D4', 41.15, 1.0, .55); ac(P, 'trb/C3 trompa/G3 trompa/E4', 42.2, .65, .62); ac(P, 'trb/D3 trompa/A3 trompa/F#4 tuba/D2', 42.88, .42, .75)
    timpano(P, 42.2, 'D2', .8, 1.1); cresce(P, 41.1, 43.3, -5, 0)
def hulk(P, a, b):
    corre(P, a+.02, 46.0, .087, 'D2', .62)
    for i, t in enumerate(GOLPES):
        bumbo(P, t, 1.); timpano(P, t, 'D2', 1.1); caixa(P, t, .95); ac(P, f"trb_st/{'D3 F3 G#3 A3 D3'.split()[i]} trompa_st/{'A3 D4 D4 F4 A3'.split()[i]} tuba/D2", t, .22, .85, 4000, 0)
    [bumbo(P, t, .6) for t in (43.83, 44.75, 45.3)]; bumbo(P, 45.98, 1.); ac(P, 'trb_st/D3 tuba/D2 trompa_st/A3', 45.98, .3, .9, 4000, 0)
def tapete(P, a, b): P.frase('fag_st', 46.38, 'A2:.5 G#2:.5 D2:1' if False else 'A2:.5 G#2:.5 D3:1', .24, .62); P.n('baixo', 46.62, 'D2', .5, .5)
def alarme(P, a, b):
    ac(P, 'cello_trem/D3 baixo_trem/D2', a, b-a, .5, 2200, 0); anda(P, 'oboe_st', a+.05, b-.1, .32, 'D#5 D5', .42, .25); anda(P, 'piano', a+.05, b-.1, .64, 'D2 D2 D#2 D2', .5, -.1); ac(P, 'viola/D#4 viola/A3', 49.7, b-49.7, .4, 2200, .2); cresce(P, a, b-.05, -9, 0)
def absurdo(P, a, b):
    anda(P, 'tuba', a+.12, b-.3, .56, 'D2 A2 D2 A2', .42, -.1); anda(P, 'clar_st', a+.40, b-.3, .56, 'F#4 G4', .36, .2); anda(P, 'viola_pizz', a+.40, b-.3, .56, 'A3 C#4', .34, .3); P.frase('clar_st', 55.12, 'A4:.5 F#4:.5 D4:1', .2, .5)
def percebeu(P, a, b):
    P.frase('harpa', 55.65, PERG, .26, .55, .2); anda(P, 'marimba', 56.6, b-.1, .30, 'D3 - A3 F#4 - A3 E4 -', .42, -.2); anda(P, 'baixo', 56.6, b, 2.4, 'D2 E2', .42); P.frase('clar', 58.95, 'D4:.5 F#4:.5', .3, .35)
def tensao(P, a, b):
    ac(P, 'cello_trem/D3 baixo_trem/D2 viola/D#4', a, 63.1-a, .5, 2200, 0); timpano(P, 60.6, 'D2', .8, 2.45); anda(P, 'cello_spic', 60.4, 63.05, .2, 'D3', .5, -.2); cresce(P, a, 63.0, -13, 0)
    bumbo(P, 63.12, 1.); timpano(P, 63.12, 'D2', 1.); ac(P, 'trb_st/D3 tuba/D2 trompa_st/A3', 63.12, .3, .7, 3000, 0)
def critica(P, a, b):                                   # um circo triste, meio torto
    valsa(P, a+.1, 68.4, .40, ['D2 F3 A3', 'G#2 F3 B3', 'A2 E3 G3', 'D2 F3 A3'], 'A4:2 G#4:1 F4:2 D4:1', 'viola_pizz', .42, 'trp_surd', .34); ac(P, 'cello_trem/D3 baixo_trem/G#2', 67.4, 2.2, .45, 1800); cresce(P, 64, 69.4, -5, 0)
def ese(P, a, b):
    ac(P, 'viola/A3 cello/D3', a, b-a, .32, 1800); P.frase('harpa', 70.0, 'D4:.5 F#4:.5 G#4:1 A3:.5 D4:.5 F#4:1', .42, .5, .2); P.frase('clar', 73.35, 'F#4:.5 G#4:1', .3, .4)
def gala(P, a, b):
    valsa(P, a+.05, b, .36, ['D2 F#4 A3', 'A2 E4 C#4', 'B1 D4 F#3'], 'F#5:2 E5:1 D5:2 C#5:1 B4:2 A4:1', 'viola_pizz', .40, 'violino', .36); ac(P, 'cello/D3 viola/A3', a, b-a, .3, 1800)
def amigos(P, a, b):                                    # ponta do pé: dois instrumentos que não combinam com a festa
    be = .27; anda(P, 'fag_st', a+.05, b-.05, be*2, 'D3 A2 F#3 A2 G3 A2 E3 A2', .58, -.3); anda(P, 'clar_st', a+.05+be, b-.05, be*2, 'A4 F#4 D5 A4 B4 G4 C#5 A4', .46, .3); anda(P, 'baixo', a+.05, b-.05, be*4, 'D2 D2 G2 A2', .5)
    anda(P, 'viola_pizz', 79.0, b-.05, be*2, 'F#4 A4', .36, .2); chocalho_(P, 78.2, b, be)
    P.n('trp_st', 78.55, 'D5', .15, .5, -.3); P.n('trompa_st', 79.75, 'A3', .15, .55, .3)          # laranja · azul-bebê
def chocalho_(P, a, b, passo): [chocalho(P, t, .5 if i % 2 else .7) for i, t in enumerate(np.arange(a, b-.05, passo))]
def duelo(P, a, b):
    be = .21; anda(P, 'baixo', a+.05, 82.95, be*2, 'D2 F#2', .5); P.exato = True; bastao(P, BENG, 1.0); P.exato = False; ac(P, 'trb_st/D3 tuba/D2', BENG, .2, .7, 3000, 0)
    anda(P, 'fag_st', 83.35, 84.55, be*2, 'D3 A2 F#3', .5, -.3); P.exato = True; bastao(P, DEVOLVE, .9); P.exato = False; ac(P, 'trompa_st/A3 tuba/A1', DEVOLVE, .2, .65, 3000, 0)
    anda(P, 'baixo', 85.0, 86.4, be, 'D2 D3 A2 D3 E2 D3 A2 C#3', .62); anda(P, 'viola_pizz', 85.0, 86.4, be, '- A4 - F#4 - G4 - E4', .5, .2); chocalho_(P, 85.0, 86.4, be/1)
    P.frase('trp_st', 85.02, 'D5:.5 D5:.5 F#5:.5 A5:.5', be*2, .72, -.35); P.frase('trb_st', 85.88, 'A3:.5 F#3:.5 E3:.5', be*2, .72, .35)
    P.exato = True; bumbo(P, TOMBO, 1.); bastao(P, TOMBO, .8); P.exato = False; ac(P, 'tuba/D2 trb_st/G#2 trompa_st/C#4', TOMBO, .3, .85, 3500, 0)
    P.frase('fag_st', 87.0, 'A2:.5 D3:.5', .3, .6); P.n('glock', 87.35, 'D6', 1., .4, .2)
def sumida(P, a, b): ac(P, 'cello/B2 viola/F#3 viola/D4', a, b-a, .34, 1500); P.frase('clar', 89.95, 'F#4:1 D4:1', .3, .38)
def coragem(P, a, b):
    ac(P, 'cello/G2 viola/D3 viola/B3', a, 1.45, .4, 1800); ac(P, 'cello/A2 viola/E3 viola/C#4', 91.8, 1.3, .46, 2200); ac(P, 'cello/B2 viola/F#3 viola/D4 violino/F#4', 93.0, 1.5, .52, 2600)
    anda(P, 'viola_spic', 91.7, b-.1, .24, 'A3 D4 A3 E4', .42, .2); anda(P, 'baixo', 90.5, b-.1, .96, 'G2 A2 A2 B2', .5); timpano(P, 93.2, 'A2', .55, 1.25); P.frase('trompa', 92.2, 'A3:1 B3:1 D4:2', .5, .45); cresce(P, a, b, -7, 0)
def amarelo(P, a, b):
    ac(P, 'cello/D3 viola/A3 viola/F#4 violino/A4 baixo_arco/D2', a+.05, 2.4, .5, 3000); P.frase('trompa', a+.1, RESP, .42, .62, -.1); timpano(P, a+.05, 'D2', .6); [P.n('harpa', a+.05+j*.09, x, 2, .5, .1*j-.2) for j, x in enumerate('D3 A3 D4 F#4 A4'.split())]; P.n('glock', 95.35, 'A5', 1.5, .42, .3); P.n('glock', 96.55, 'D6', 1.5, .42, .3)
def convite(P, a, b): ac(P, 'viola/D4 cello/G#2', a, 2.2, .3, 1500); ac(P, 'viola/C#4 cello/A2', 99.2, 2.0, .3, 1500); P.frase('harpa', 97.0, 'D4:1 F#4:1 G#4:2', .42, .42, .2); P.frase('harpa', 100.0, 'E4:1 G4:1', .42, .36, .2)
def cidade(P, a, b):                                    # tudo no mesmo peso, na mesma hora, sem ninguém respirar
    P.exato = True; be = .46; t1 = 110.55
    anda(P, 'piano', a+.05, t1, be, 'D4 A3 D4 A3', .36, -.2); anda(P, 'marimba', a+.05, t1, be*2, 'D3', .42, .1); [madeira(P, t, .35) for t in np.arange(a+.05, t1, be)]; anda(P, 'glock', a+.05+be, t1, be*4, 'D5', .24, .35); P.exato = False
    ac(P, 'cello/D3', a, 109.2-a, .2, 900, 0) if False else None; P.exato = True; P.n('piano', 110.62, 'D3', 1, .4); P.exato = False
def irmaos(P, a, b): ac(P, 'viola/D#4 viola/A3', a, b-a, .3, 1700, .3); [P.n('piano', t, x, .5, .36, -.2) for t, x in ((111.1, 'D4'), (111.68, 'A3'), (112.05, 'D4'), (112.95, 'D#4'))]; P.n('glock', 113.05, 'G#5', 1.4, .3, .3)
def vontade(P, a, b):
    ac(P, 'cello/G2 viola/D3', a, 2.1, .3, 1500); ac(P, 'cello/A2 viola/E3 viola/A3', 115.55, 2.4, .36, 1800); P.frase('flauta', 115.1, 'D4:.5 E4:.5', .36, .42); P.frase('flauta', 117.3, 'F#4:.5 A4:1.5', .36, .46); [P.n('harpa', t, x, 1.5, .4, .2) for t, x in ((113.6, 'D4'), (114.4, 'F#4'), (115.6, 'A4'), (116.6, 'C#5'))]; cresce(P, a, b, -4, 0)
def flor(P, a, b):
    ac(P, 'cello/D3 viola/A3 viola/F#4 baixo_arco/D2', a, 2.2, .42, 2200, .1); ac(P, 'violino/A4 violino/D5', 119.6, 1.7, .42, 3000, .2)
    for j, x in enumerate('D3 A3 D4 F#4 A4 D5 F#5 A5'.split()): P.n('harpa', 119.95+j*.075, x, 2, .52, .1*j-.35)
    P.frase('trompa', 120.38, 'A3:.5 D4:1.5', .4, .5); P.n('glock', 120.55, 'F#5', 1.5, .4, .3); P.n('glock', 120.75, 'A5', 1.5, .4, .3); cresce(P, a, 120.3, -6, 0)
def pergunta(P, a, b):
    be = .30; anda(P, 'marimba', a+.1, 129.3, be, 'D3 - A3 F#4 - A3 E4 -', .5, -.2); anda(P, 'baixo', a+.1, 129.3, be*8, 'D2 E2 G2 A2', .5)
    P.frase('clar', 122.45, 'D4:.5 F#4:.5', .3, .42); P.frase('harpa', 126.0, PERG, .2, .45, .2); P.frase('clar', 127.35, 'F#4:.5 G#4:.5', .28, .4); P.frase('harpa', 129.55, 'D4:.5 F#4:.5 G#4:.5 C#5:1', .24, .55, .2)
def convida(P, a, b):
    be = .30; pr = [('D2', 'D3 - A3 F#4 - A3 D4 -'), ('G2', 'G3 - B3 D4 - B3 F#4 -'), ('E2', 'E3 - B3 G4 - B3 D4 -'), ('A2', 'A3 - C#4 E4 - C#4 G4 -')]; t = a+.05; k = 0; fim = FIM-3.45+.15
    while t < fim-.3: r, q = pr[k % 4]; anda(P, 'marimba', t, min(t+8*be, fim-.05), be, q, .48, -.2); P.n('baixo', t, r, 1.2, .5); P.n('baixo', t+4*be, r, .8, .4) if t+4*be < fim-.2 else None; t += 8*be; k += 1
    ac(P, 'viola/A3 cello/D3', a, 4.6, .26, 1500); ac(P, 'viola/B3 cello/G3', a+4.8, 4.6, .28, 1600); P.frase('clar', 134.75, 'A4:.5 B4:.5', .24, .42)
    P.frase('trompa', fim, RESP, .34, .62, -.1); ac(P, 'cello/D3 viola/A3 viola/F#4 baixo_arco/D2', fim+.5, 2.2, .46, 2600); [P.n('harpa', fim+.52+j*.08, x, 2, .5, .1*j-.2) for j, x in enumerate('D3 A3 D4 F#4 A4'.split())]; P.n('glock', fim+1.35, 'D6', 1.5, .42, .3)

def sala(x, sec=1.3, wet=.16):
    from scipy.signal import fftconvolve
    r = np.random.default_rng(3); t = np.arange(int(sec*SR))/SR; h = np.stack([filt(filt(r.standard_normal(len(t)), 3500, 'low'), 180, 'high')*np.exp(-t*6/sec) for _ in range(2)], 1); h /= np.sqrt((h**2).sum(0)); return x+wet*np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)
def compoe():
    out = np.zeros((N, 2)); g = globals()
    for i, (a, n, _, alvo, ced, fe) in enumerate(CAT):
        b = CAT[i+1][0] if i+1 < len(CAT) else FIM; fs = CAT[i+1][5] if i+1 < len(CAT) else 0     # a saída usa a fusão do trecho seguinte
        if n == 'abertura':
            import trilhas7 as t7
            Q = t7.Pista('abertura', a-.6, b-a+1.2); t7.abertura(Q, 'A'); y = np.concatenate([np.zeros((int(.5*SR), 2)), Q.y]); t0 = a-.6
        else: P = Pista(a, b); g[n](P, a, b); y = sala(P.y); t0 = P.t0
        x = np.arange(len(y))/SR+t0; e = np.ones(len(y)); fe_ = max(fe, .01)
        if i: e *= np.sin(np.clip((x-(a-fe_/2))/fe_, 0, 1)*np.pi/2)
        solta = max(fs, .05); fim = b+solta/2
        if fs <= .1 and i+1 < len(CAT): solta = .35; fim = b+.33                                     # corte seco: o rabo da nota ainda respira
        if i+1 < len(CAT): e *= np.cos(np.clip((x-(fim-solta))/solta, 0, 1)*np.pi/2)
        y = filt(y*e[:, None], 38, 'high'); s = (x >= a) & (x < b); nv = np.sqrt((filt(y[s].mean(1), 200, 'high')**2).mean())+1e-9
        i0 = int(t0*SR); y = y/nv*.08
        if i0 < 0: y = y[-i0:]; i0 = 0
        L = min(len(y), N-i0); out[i0:i0+L] += y[:L]
    k = int(.9*SR); out[-k:] *= np.cos(np.linspace(0, np.pi/2, k))[:, None]; return out/np.abs(out).max()*.89
if __name__ == '__main__': y = compoe(); sf.write(sys.argv[1], y.astype(np.float32), SR, subtype='PCM_24'); print('ok', len(y)/SR)
