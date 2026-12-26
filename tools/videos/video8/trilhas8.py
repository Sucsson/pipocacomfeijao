# Vídeo 8 · três propostas de trilha (nenhum crédito do ElevenLabs; instrumentos sintetizados de video7/trilhas7.py).
#   A · "Cada cena com a sua banda"  uma música por mundo: soul, elevador e realejo, tambores, vinheta de TV, big band, caixinha de música
#   B · "O tema do carro amarelo"    uma melodia só: colorida no desejo, apagada nas partes cinzas, inteira na gala, na flor e no fim
#   C · "Do banco"                   faixas prontas do banco (Meta Sound Collection e Eleven já pagas), com filtro que apaga e reacende a cor
# Tempos no código: tempo da NARRAÇÃO; T() leva para o tempo do vídeo (abertura de 2,4 s em 14,62). uso: python3 trilhas8.py A|B|C saida.wav
import sys, os, subprocess, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../video7')
import trilhas7 as t7
from trilhas7 import *
P_ABRE, ABRE, FALA, FX = 14.62, 2.4, 137.575, .6
def T(t): return t + (ABRE if t >= P_ABRE else 0)
t7.T = T                                            # Pista.L passa a usar os tempos deste vídeo
FIM = T(FALA) + .05 + 3.45
VIR = [(0., 'gancho'), (14.62, 'abertura'), (T(14.75), 'cor'), (T(36.35), 'vingadores'), (T(44.5), 'olhe'), (T(53.2), 'sintese'),
       (T(67.65), 'gala'), (T(85.4), 'amarelo'), (T(94.6), 'filme'), (T(118.6), 'fecho')]
BENG, TOMBO, FLOR = 80.6, 84.1, 116.2               # bengalada, tombo (pausa sem voz) e a flor vermelha

@lru_cache(None)
def caixinha_m(n, d=1.6):                           # dente de caixa de música
    t = tt(d); f = hz(n); return (np.sin(2*np.pi*f*t)*np.exp(-t*3.2) + .35*np.sin(2*np.pi*2.0*f*t)*np.exp(-t*6) + .12*np.sin(2*np.pi*5.3*f*t)*np.exp(-t*22))*env(t, d, .002, .3)*.45
@lru_cache(None)
def cordas(n, d, corte=1500):                       # naipe macio
    t = tt(d+.4); f = hz(n); v = 1+.004*np.sin(2*np.pi*5.2*t)
    y = sum(saw(f*k, t*1.0+.003*np.sin(2*np.pi*(4.6+i*.4)*t)/(2*np.pi)) for i, k in enumerate((1, 1.004, .996, 1.002)))
    return lp(y, corte)*env(t, d+.4, min(.5, d*.3), .4)*.13
@lru_cache(None)
def pizz(n, d=.4):
    t = tt(.5); f = hz(n); return lp(sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+3*k))/k for k in range(1, 6)), 1800)*env(t, .5, .002, .1)*.6
def frase(P, a, inst, s, be, g, pan=0., tr=0):      # "G4:.5 A4:1 -:.5": nota e duração em tempos
    t = a
    for x in s.split():
        n, d = x.split(':'); d = float(d)*be
        if n != '-': P.add(t, inst(m(n)+tr, max(.12, d*.95)), g, pan)
        t += d
    return t
def acorde(P, t, inst, c, d, g, larg=.4):
    c = ch(c) if isinstance(c, str) else c
    for i, n in enumerate(c): P.add(t, inst(n, d), g, larg*(2*i/max(1, len(c)-1)-1))
def bateria(P, a, b, be, g=1., sw=.5, bum=(0, 2), cx=(1, 3)):
    k = 0
    while a+k*be < b-.05:
        t = a+k*be
        P.add(t, brilho(.05, 70, 6000, k % 3), .6*g, .3); P.add(t+sw*be, brilho(.04, 90, 7000, k % 2), .4*g, .3)
        if k % 4 in bum: P.add(t, bumbo(), .7*g)
        if k % 4 in cx: P.add(t, caixa80(), .35*g, -.1)
        k += 1
def marcha(P, a, b, be, prog, inst, g, passo=2, fbaixo=baixo):       # baixo + acorde a cada tempo
    k = 0
    while a+k*be < b-.05:
        c = ch(prog[(k//(2*passo)) % len(prog)]); t = a+k*be
        if k % 2 == 0: P.add(t, fbaixo(c[0], be*.8), .8*g)
        else: [P.add(t, inst(x, be*.6), .32*g, .25) for x in c[1:]]
        k += 1
TEMA = 'G4:.5 A4:.5 C5:1 E5:1 D5:.5 C5:1.5'         # o carro amarelo (B)
TEMA2 = 'G4:.5 A4:.5 C5:1 G5:1 E5:.5 D5:.5 C5:2'
SOUL = ['C3 E4 G4 B4', 'A2 E4 G4 C5', 'D3 F4 A4 C5', 'G2 F4 A4 B4']

# ------------------------------------------------------------------ gancho: o desejo toca inteiro; cada cálculo tira um instrumento
def gancho(P, op):
    be = 60/96; k = 0
    while k*be < 12.3:
        t = k*be; c = ch(SOUL[(k//4) % 4])
        P.add(t, baixo_el(c[0] if c[0] > 40 else c[0]+12, be*.8), .9)
        if k % 2: P.add(t+be*.5, baixo_el((c[0] if c[0] > 40 else c[0]+12)+7, be*.35), .6)
        if t < 10.1 and k % 4 in (0, 2): [P.add(t+(be*.5 if k % 4 == 2 else 0), teclado(x, be*1.3), .3, .25*(i-1)) for i, x in enumerate(c[1:])]
        k += 1
    bateria(P, 0, 7.2, be, .8, .6)
    for a, b in ((7.2, 14.4),):                    # sobra o relógio de quem calcula
        for j in range(int((b-a)/be)): P.add(a+j*be, madeira((760, 600)[j % 2], 60), .35 if a+j*be < 12.3 else .12)
    if op == 'A':
        frase(P, .1, vibes, 'E5:.5 G5:1 E5:.5 D5:.5 C5:1.5 -:.5 A4:.5 C5:.5 D5:1', be, .5, -.2)
    else:
        frase(P, .1, vibes, TEMA, be, .6, -.2); frase(P, 4.7, clarone, 'G4:.5 A4:.5 C5:1', be, .4, .2, -12)
    acorde(P, 12.45, teclado, 'C3 E4 G4 B4 D5', 2.3, .4); (frase(P, 12.6, vibes, TEMA, .27, .55) if op == 'B' else frase(P, 13.0, vibes, 'G4:.5 B4:.5 E5:2', .5, .5))
def fim_bossa(P, op):
    L = P.L; fim = L(FALA)+1.95; bpm = 124; n = 4*round(((fim-.3)/(4*60/bpm)-2)/4)+2; be = (fim-.3)/(4*n)
    mel = []
    if op == 'B':
        for a, s in ((123.55, 'G5 A5'), (127.4, 'E5 D5'), (137.3, 'G4 A4 C5 E5 D5 C5')): mel += [(L(a)+j*be*.6, m(x), be*.55) for j, x in enumerate(s.split())]*2
    else:
        for a, s in ((123.4, 'A5 G5'), (127.4, 'E5 G5'), (137.4, 'E5 G5 A5 G5 E5 D5')): mel += [(L(a)+j*be*.5, m(x), be*.48) for j, x in enumerate(s.split())]*2
    bossa(P, .3, fim, 'A', bpm=60/be, mel=mel); P.add(fim, baixo(m('G2'), 1.6), 1.); P.add(fim, tambor(62, 5, .3), .5)
    for j, x in enumerate(ch('G3 B3 D4 F#4 A4 D5')): P.add(fim+j*.035, nylon(x, 1.9), .42, .4*(j/5-.5))

# ================================================================== A
def A_gancho(P): gancho(P, 'A')
def A_abertura(P): abertura(P, 'A')
def A_cor(P):                                      # elevador bem-comportado; na lanchonete, o realejo do palhaço vai perdendo corda
    L = P.L; be = 60/88; pr = ['C3 E4 G4 B4', 'A2 E4 G4 C5', 'F2 E4 A4 C5', 'G2 F4 A4 B4']
    a1, a2 = L(24.4), L(33.5); marcha(P, .1, a1, be, pr, vibes, .8)
    k = 0
    while .1+k*be/2 < a1: P.add(.1+k*be/2, brilho(.04, 90, 7000, k % 2), .35, .3); k += 1
    frase(P, .2, marimba, 'G4:.5 E4:.5 G4:1 A4:.5 G4:1.5 -:1 E4:.5 G4:.5 C5:1 B4:2', be, .45, -.2)
    v = .46; t = a1; k = 0; mel = 'E5 D5 C5 G4 A4 B4 C5 E5 D5 C5 B4 A4 G4 E4 G4 C5'.split()
    while t < a2:                                  # valsa de realejo, cada compasso mais lenta e mais desafinada
        p = (t-a1)/(a2-a1); b = v*(1+.55*p**2)/1.0; c = ch(('C3 E4 G4', 'G2 D4 F4')[(k//3) % 2])
        P.add(t, orgao(c[0]+12, b*.7, 5), .5*(1-.4*p))
        [P.add(t+b*j, orgao(x, b*.35, 5), .28*(1-.4*p), .3) for j in (1, 2) for x in c[1:]]
        P.add(t, orgao(m(mel[k % 16]), b*1.7, 5-2*p), .55*(1-.5*p), -.3); P.add(t+2*b, orgao(m(mel[(k+1) % 16]), b*.8, 5-2*p), .45*(1-.5*p), -.3)
        k += 2 if k % 3 == 1 else 1; t += 3*b
    for j, x in enumerate('G2 Bb2 D3 C#3 D3'.split()): P.add(a2+.1+j*.42, baixo(m(x), .35), .9)
    cama(P, a1, P.dur, 'C3 G3', .1)
def A_vingadores(P):                               # tambores grandes e metais graves
    L = P.L; be = 60/132; k = 0; hit = L(41.3)
    while k*be/2 < P.dur:
        t = k*be/2; j = k % 8; P.add(t, tambor((58, 82, 82, 58, 82, 82, 58, 98)[j], 9, .5, .5), (1.1, .4, .5, .95, .4, .5, .9, .6)[j], .3*(-1)**k)
        P.add(t, cordas(m(('D3', 'D3', 'F3', 'D3', 'D3', 'G3', 'D3', 'F3')[j]), be*.35, 1100), .7, -.2); k += 1
    for a, c in ((0, 'D2 A2 D3'), (L(38.75), 'Bb1 F2 D3'), (hit, 'C2 G2 E3'), (L(43.2), 'D2 A2 F3')): acorde(P, a, metal, c, 1.9, .8)
    for q in (0, .55, 1.1, 1.65): P.add(hit+q, tambor(46, 4, 1, .5), 1.1)
def A_olhe(P):                                     # vinheta animada de TV por cima de um grave que não resolve
    L = P.L; be = 60/126; pr = ['C3 E4 G4 C5', 'F2 F4 A4 C5', 'G2 F4 B4 D5', 'C3 E4 G4 C5']; marcha(P, .1, P.dur, be, pr, marimba, .8, 1, baixo_el); bateria(P, .1, P.dur, be, .5)
    for a in (.15, 4.0, 7.75): frase(P, a, metal, 'G4:.5 C5:.5 E5:.5 G5:1', be, .5, -.2)
    for i, x in enumerate(ch('C#2 G2')): P.add(0, arco(x+12*(x < 36), P.dur, 260), 1.4, .3*(-1)**i)
    P.add(L(48.4), gongo(4), .8)
def A_sintese(P):                                  # contrabaixo desconfiado; a válvula enche de vapor; aplauso de circo com trovoada embaixo
    L = P.L; be = 60/92; a1, a2 = L(56.95), L(61.5); anda = ch('G2 Bb2 D3 C3 G2 F2 D3 F#2'); k = 0
    while k*be < P.dur:
        t = k*be; n = anda[k % 8]; P.add(t, baixo(n if n > 40 else n+12, be*.7), .9); P.add(t, escova(), .6, .3)
        if k % 2: P.add(t, estalo(k % 3), .4, -.3)
        if a1 < t < a2: P.add(t, pistao(.3), .5+.5*(t-a1)/(a2-a1), .3); P.add(t+be/2, pistao(.25), .8*(t-a1)/(a2-a1), -.3)
        k += 1
    for a, s in ((.3, 'D4:.25 Bb3:.25 G3:.5'), (L(54.2), 'G3:.25 Bb3:.25 D4:.5'), (L(57.0), 'D4:.25 Eb4:.25 D4:.5')): frase(P, a, clarone, s, be, .7, -.2)
    P.add(a2-.1, tambor(50, 4, 1, .5), .9)
    k = 0; b2 = 60/120
    while a2+k*b2 < P.dur:                         # marchinha de picadeiro
        c = ch(('G2 B3 D4', 'D3 A3 C4')[(k//4) % 2]); t = a2+k*b2
        (P.add(t, tuba(c[0], b2*.7), .8) if k % 2 == 0 else [P.add(t, orgao(x, b2*.4), .35, .2) for x in c[1:]]); k += 1
    P.add(L(63.4), arco(m('C#2')+12, P.dur-L(63.4), 240), 1.2); P.add(L(65.2), gongo(3), 1.)
def big(P, op):                                    # big band: baixo andando, pratos em suíngue, ataques; solta tudo na pausa do duelo
    L = P.L; be = 60/152; sw = .66; pr = [ch(x) for x in ('C3 E3 G3 A3', 'A2 C3 E3 G3', 'D3 F3 A3 C4', 'G2 B2 D3 F3')]; ab, fi = L(82.55), L(85.2); k = 0; t0 = .1
    while t0+k*be < P.dur:
        t = t0+k*be; c = pr[(k//4) % 4]; solto = ab < t < fi; n = c[k % 4]
        if not (0 < t-L(TOMBO) < .75):
            P.add(t, baixo(n if n > 40 else n+12, be*.8), .95); P.add(t, brilho(.1, 35, 6000, k % 3), .8, .3)
            if k % 2: P.add(t+sw*be, brilho(.06, 60, 6500, k % 2), .7, .3); P.add(t, caixa80(), .3+.35*solto)
            if k % 4 == 0 or solto: P.add(t, bumbo(), .6)
        if k % 8 in (1, 6) or (solto and k % 2): P.add(t+(sw*be if k % 8 == 6 else 0), metal(c[1]+12, .16, 1100), .5+.3*solto, -.3); [P.add(t+(sw*be if k % 8 == 6 else 0), metal(x+12, .16, 1100), .4+.3*solto, .3) for x in c[2:]]
        k += 1
    for a, s in ((L(73.4-2.4+.2), 'G4:.66 A4:.34 C5:1 A4:.66 G4:1'), (L(77.0-2.4), 'E4:.66 G4:.34 A4:1 C5:1')): frase(P, a, clarone, s, be, .8, -.2)
    if op == 'B': frase(P, .3, marimba, TEMA, be, .6, .2); frase(P, ab, lambda n, d: metal(n, d, 1500), TEMA2, be*.55, 1.1); frase(P, L(TOMBO)+.75, vibes, 'C5:.5 E5:.5 G5:1', be, .8)
    else: frase(P, ab, lambda n, d: metal(n, d, 1500), 'E5:.66 D5:.34 C5:.66 A4:.34 C5:.66 D5:.34 E5:.5', be, 1.0)
    P.add(L(BENG), madeira(520, 30), 1.); P.add(L(TOMBO), tambor(70, 5, 1.2, .4), 1.1); acorde(P, L(TOMBO), metal, 'G3 C#4 F4', .3, .7)
def A_gala(P): big(P, 'A')
def amarelo(P, op):                                # estação vazia: um violão só; a luz acende e o acorde abre
    L = P.L; be = 60/76; ac = L(92.1); pr = ['A2 E3 C4 E4', 'F2 C3 A3 E4', 'C3 G3 E4 G4', 'G2 D3 B3 D4']; k = 0
    while k*be/2 < P.dur:
        t = k*be/2; c = ch(pr[(k//8) % 4] if t < ac else 'C3 G3 E4 B4'); P.add(t, nylon(c[(0, 1, 2, 3, 2, 1, 2, 3)[k % 8]], be), .7, .3*(k % 4/3-.5)); k += 1
    acorde(P, 0, cordas, 'A3 E4', 4, .35); acorde(P, ac-.5, cordas, 'C3 G3 E4 G4 B4', 3.1, .8); P.add(ac, brilho(.6, 6, 6000), .25)
    frase(P, L(87.85), vibes, 'E4:.5 G4:.5 A4:1', be, .45, .2) if op == 'A' else (frase(P, L(89.1), vibes, 'G4:.5 A4:.5 C5:1.5', be, .4, .2), frase(P, ac, vibes, TEMA, .42, .6, .1))
def A_amarelo(P): amarelo(P, 'A')
def filme(P, op):                                  # caixinha de corda, certinha demais; tropeça nos irmãos; na flor, as cordas entram
    L = P.L; be = 60/100; irm, fl = L(108.65), L(FLOR); t = .1; k = 0
    des = ('C5 G4 E5 G4 D5 G4 E5 G4 C5 A4 E5 A4 D5 B4 G4 B4' if op == 'A' else 'G4 A4 C5 C5 E5 E5 D5 C5 G4 A4 C5 G5 E5 D5 C5 C5').split()
    bx = ('C3', 'E3', 'F3', 'G3')
    while t < P.dur:
        seg = irm < t < fl; P.add(t, caixinha_m(m(des[k % 16])), .5 if not seg else .32, .25*(-1)**k)
        if k % 4 == 0: P.add(t, caixinha_m(m(bx[(k//4) % 4])), .6)
        P.add(t, madeira(1400, 120), .05, -.4)
        t += be/2*(1.0 if not seg else (1.25 if k % 5 == 4 else 1.02)); k += 1
    cama(P, 0, P.dur, 'C3 G3', .1)
    for j, x in enumerate(('A3 E4', 'F3 C4', 'D3 A3')): acorde(P, irm+j*2.4, cordas, x, 2.6, .35)
    for j, x in enumerate(('C3 G3 E4 G4', 'F3 A3 C4 A4')): acorde(P, fl+j*1.35, cordas, x, 1.6, 1.1)
    frase(P, fl+.1, flauta, 'G4:.5 A4:.5 C5:1 E5:2' if op == 'B' else 'E4:.5 G4:.5 C5:1 B4:.5 G4:1', .55, .6)
def A_filme(P): filme(P, 'A')
def A_fecho(P): fim_bossa(P, 'A')

# ================================================================== B · uma melodia só
def B_gancho(P): gancho(P, 'B')
def B_abertura(P): bossa(P, .15, P.dur+.3, 'A', mel=[(t, n, d) for t, n, d in _mel(.4, TEMA, .33)])
def _mel(a, s, be):
    t = a; r = []
    for x in s.split(): n, d = x.split(':'); r.append((t, m(n)+12, float(d)*be*.95)); t += float(d)*be
    return r
def B_cor(P):                                      # o tema em tom menor, faltando notas, sobre piano elétrico e baixo
    L = P.L; be = 60/80; pr = ['A2 E4 G4 C5', 'F2 E4 A4 C5', 'D3 F4 A4 C5', 'E2 D4 G#4 B4']; marcha(P, .1, P.dur, be, pr, teclado, .9, 2)
    k = 0
    while .1+k*be < P.dur: P.add(.1+k*be, escova(), .5, .3); k += 1
    for a, s in ((.3, 'E4:.5 -:.5 A4:1 C5:1 B4:.5 A4:1.5'), (L(21.0), 'E4:.5 -:.5 A4:1 -:1 B4:1'), (L(24.6), 'G4:.5 A4:.5 C5:1 E5:1 D5:.5 C5:1.5'), (L(29.3), 'G4:.75 A4:.75 -:1 E5:1.5'), (L(33.4), 'G4:1 -:1 C5:1')):
        realejo = L(24) < a < L(33); frase(P, a, orgao if realejo else clarone, s, be*(1 if a < L(29) else 1.15), .45, -.2)
def B_vingadores(P):                               # o tema vira marcha de guerra, sem alegria
    A_vingadores(P); frase(P, .2, lambda n, d: metal(n, d, 900), 'D3:.5 E3:.5 F3:1 A3:1 G3:.5 F3:1.5', .5, .9, .2); frase(P, P.L(41.1), lambda n, d: metal(n, d, 900), 'D3:.5 E3:.5 F3:1 A3:1 G3:.5 F3:1.5', .5, .9, .2)
def B_olhe(P):                                     # o tema virou jingle
    L = P.L; be = 60/126; marcha(P, .1, P.dur, be, ['C3 E4 G4', 'F2 A4 C5', 'G2 B4 D5', 'C3 E4 G4'], quad, .7, 1, baixo_el); bateria(P, .1, P.dur, be, .5)
    for a in (.15, 4.0, 7.2): frase(P, a, vibes, TEMA, be*.6, .6, -.2)
    for i, x in enumerate(ch('C#2 G2')): P.add(0, arco(x+12*(x < 36), P.dur, 260), 1.4, .3*(-1)**i)
def B_sintese(P):                                  # pizzicato: o tema sempre interrompido antes da última nota
    L = P.L; be = 60/100; anda = 'A2 E3 A3 E3 F2 C3 F3 C3 D3 A3 D3 F3 E3 B3 G#3 E3'.split(); k = 0
    while k*be/2 < P.dur:
        P.add(k*be/2, pizz(m(anda[k % 16])+(12 if m(anda[k % 16]) < 43 else 0)), .7+.2*(k % 4 == 0), .2*(-1)**k)
        if k % 4 == 2: P.add(k*be/2, escova(), .5, .3)
        k += 1
    for a in (.4, L(57.1), L(61.7), L(65.2)): frase(P, a, lambda n, d: pizz(n), 'E4:.5 -:.0 A4:.5 C5:.5 B4:.5', be, .8, -.2)
    for j in range(8): P.add(L(57.4)+j*.5, pistao(.3), .25+.09*j, .3)
    P.add(L(61.4), tambor(50, 4, 1, .5), .8); P.add(L(63.4), arco(m('E2'), P.dur-L(63.4), 260), 1.); P.add(L(65.2), gongo(3), .9)
def B_gala(P): big(P, 'B')
def B_amarelo(P): amarelo(P, 'B')
def B_filme(P): filme(P, 'B')
def B_fecho(P): fim_bossa(P, 'B')

# ================================================================== C · do banco
MUS = AQ+'/../assets/musicas/'
@lru_cache(None)
def faixa(n):
    p = MUS+n; r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(float)
def toca(P, a, b, n, ini=0., g=1., apaga=None):    # apaga=[(t, corte em Hz)]: a cor da música some e volta
    x = faixa(n); f = int(.8*SR); q = int(.1*SR); r = np.sqrt((x[:len(x)//q*q].reshape(-1, q, 2)**2).mean((1, 2))); x = x[:(np.where(r > np.median(r)*.45)[0][-1]+1)*q]   # sem o final que some
    L_ = int((b-a+.4)*SR); y = x[int(ini*SR):]; y = y.copy()
    while len(y) < L_:                              # emenda em fusão se a faixa acabar
        z = x[int(1*SR):].copy(); k = np.linspace(0, np.pi/2, f)[:, None]; y[-f:] = y[-f:]*np.cos(k)+z[:f]*np.sin(k); y = np.concatenate([y, z[f:]])
    y = y[:L_]
    if apaga:
        t = np.arange(L_)/SR; c = np.interp(t, [p-a for p, _ in apaga], [np.log2(q) for _, q in apaga]); nv = np.log2([350, 700, 1400, 3000, 16000]); fs = [y if q > 15.0e3 else t7.sosfilt(butter(2, q, 'low', fs=SR, output='sos'), y, axis=0) for q in (350, 700, 1400, 3000, 16000)]
        y = sum(fs[i]*np.interp(c, nv, np.eye(5)[i])[:, None] for i in range(5))
    e = np.ones(L_); k = int(.4*SR); e[:k] = np.linspace(0, 1, k) if a > .5 else 1; e[-k:] = np.linspace(1, 0, k); y *= (e*g/(np.sqrt(np.mean(y**2))+1e-9)*.1)[:, None]
    i = int(a*SR); y = y[:len(P.y)-i]; P.y[i:i+len(y)] += y
SOL, TRQ = 'alegre - Sunny Day Instrumental (Meta Sound Collection).m4a', 'comedia - Bag Of Tricks (Meta Sound Collection).m4a'
def C_gancho(P): toca(P, 0, P.dur, SOL, 43, apaga=[(0, 16000), (4.6, 16000), (7.2, 3000), (10, 700), (12.2, 350), (13.3, 16000), (15, 16000)])
def C_abertura(P): toca(P, 0, P.dur, 'eleven/superacao-anos-70-fanfarra-C.mp3', 12)
def C_cor(P): toca(P, 0, P.dur, 'eleven/orquestra-desenho-anos-30-B.mp3', 0)
def C_vingadores(P): toca(P, 0, P.dur, 'eleven/epico-orquestral-tragico-B.mp3', 6)
def C_olhe(P): toca(P, 0, P.dur, 'eleven/noir-jazz-tensao-B.mp3', 6)
def C_sintese(P): toca(P, 0, P.dur, 'eleven/noir-jazz-tensao-C.mp3', 2)
def C_gala(P): toca(P, 0, P.dur, TRQ, 8)
def C_amarelo(P): L = P.L; toca(P, 0, P.dur, SOL, 60, apaga=[(0, 700), (L(89), 700), (L(92.1), 3000), (L(92.8), 16000), (30, 16000)])
def C_filme(P): L = P.L; toca(P, 0, L(FLOR)+.4, 'eleven/misterio-caixa-de-musica-B.mp3', 0); toca(P, L(FLOR)-.2, P.dur, 'eleven/orquestra-desenho-anos-30-C.mp3', 10, 1.2)
def C_fecho(P): fim_bossa(P, 'A')

def proposta(op):
    out = np.zeros((int((FIM+4)*SR), 2)); g = globals()
    for i, (t0, nome) in enumerate(VIR):
        t1 = VIR[i+1][0] if i+1 < len(VIR) else FIM; ini = max(0, t0-FX/2); fim = t1+(FX/2 if i+1 < len(VIR) else 0)
        P = Pista(nome, ini, fim-ini); g[f'{op}_{nome}'](P)
        banco = op == 'C' and nome != 'fecho'
        y = hp((P.y if banco else sala(P.y, 1.2, .3 if nome in ('amarelo', 'filme') else .16)).T, 38).T
        n = int((fim-ini)*SR); y = y[:n]; e = np.ones(n); f = int(FX*SR); cv = np.linspace(0, np.pi/2, f)
        if i: e[:f] = np.sin(cv)
        if i+1 < len(VIR): e[-f:] *= np.cos(cv)
        i0 = int(ini*SR); out[i0:i0+n] += y*e[:, None]/(nivel(y)+1e-9)*.08
    out = out[:int(FIM*SR)]; k = int(1.2*SR); out[-k:] *= (np.cos(np.linspace(0, np.pi/2, k))**1.2)[:, None]
    return out/np.abs(out).max()*.89
if __name__ == '__main__':
    y = proposta(sys.argv[1]); sf.write(sys.argv[2], y.astype(np.float32), SR, subtype='PCM_24'); print(sys.argv[1], f'{len(y)/SR:.2f} s')
