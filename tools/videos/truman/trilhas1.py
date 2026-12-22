# Vídeo 1 (Truman) · três propostas de trilha nova de 13,0 s ao fim (síntese própria, sem crédito do ElevenLabs).
# Pedido do André (22/12/2026) a partir da etapa B do Agente 09: uma música por obra/virada, contínua, no padrão do
# vídeo 6. O gancho (0–13 s) fica como está. A = temas atuais do vídeo 1 (trilha3.py) contínuos; B = recomendada;
# C = alternativa. uso: python3 trilhas1.py A|B|C saida.wav
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'video6'))
from trilhas6 import (SR, hz, m, ch, lp, hp, piano, rhodes, caixa, cordas, pad, drone, pulso, Pista, reverb)
from scipy.signal import butter, sosfilt

VIR = [(13.0, 'truman'), (25.6, 'nasubi'), (73.0, 'revelacao'), (81.2, 'contestant'), (86.9, 'datas'),
       (97.2, 'ny'), (105.25, 'reality'), (118.4, 'final')]
FIM = 135.936
DEGRAUS = (50.3 - 25.6, 63.5 - 25.6)        # escalada do Nasubi: 15 milhões / 15 meses
PLATEIA = 79.0 - 73.0                       # "estava a plateia"
UM_ANO = 92.3 - 86.9                        # "Um ano depois"
rng = np.random.default_rng(1)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)

# ---------------- instrumentos que faltavam ----------------
def tom(f, d, harm=((1, 1),), dec=3.0, a=.004):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(g * np.sin(2 * np.pi * f * k * t) for k, g in harm) * np.exp(-t * dec) * np.clip(t / a, 0, 1)
def sino(n, d=1.6, v=.5): return tom(hz(n), d, ((1, 1), (2.76, .3), (5.4, .1)), 3.5) * v
def pizz(n, v=.5): return lp(tom(hz(n), .4, ((1, 1), (2, .5), (3, .25), (4, .1)), 14, .002), 2500) * v
def bandolim(n, d=.16, v=.4): return tom(hz(n), d, ((1, 1), (2, .6), (3, .35), (4, .2), (5, .1)), 16, .002) * v
def violao(n, d=1.2, v=.4):
    x = tom(hz(n) * (1 + .003 * rng.standard_normal()), d, ((1, 1), (2, .5), (3, .3), (4, .12)), 4.5, .002)
    return lp(x, 3200) * v
def baixo(n, d, v=.5, dec=1.5): return lp(tom(hz(n), d, ((1, 1), (2, .3)), dec, .01), 400) * v
def bumbo(v=.6):
    n = int(.4 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (45 + 70 * np.exp(-t * 28)) * t) * np.exp(-t * 8) * v
def chimbal(v=.1, d=.05, dec=60): n = int(d * SR); return hp(rng.standard_normal(n), 6000) * np.exp(-np.arange(n) / SR * dec) * v
def tique(v=.12): n = int(.02 * SR); return bp(rng.standard_normal(n), 2500, 7000) * np.exp(-np.arange(n) / SR * 260) * v
def sintetizador(n, d, v=.3, cut=1800):        # analógico de 1999: serra com filtro e leve desafinação
    L = int(d * SR); t = np.arange(L) / SR; y = np.zeros(L)
    for dd in (-.06, .06):
        ph = np.cumsum(np.full(L, hz(n) * 2 ** (dd / 12))) / SR; y += 2 * (ph % 1) - 1
    return lp(y, cut, 2) * np.exp(-t * 2.5) * np.clip(t / .005, 0, 1) * v * .5
def acordeao(ns, d, v=.3):                     # palheta: serra + quadrada filtradas, com batimento de palheta dupla
    L = int((d + .4) * SR); t = np.arange(L) / SR; y = np.zeros(L)
    for n in ns:
        for dd in (0, .09):
            ph = np.cumsum(np.full(L, hz(n) * 2 ** (dd / 12))) / SR; y += (2 * (ph % 1) - 1) + .5 * np.sign(np.sin(2 * np.pi * ph))
    env = np.clip(t / .12, 0, 1) * np.where(t > d, np.clip((d + .4 - t) / .4, 0, 1), 1)
    return lp(y / (len(ns) * 3), 2200) * env * v * (1 + .12 * np.sin(2 * np.pi * 5.5 * t))
def orgao(ns, d, v=.35):
    L = int((d + 1.5) * SR); t = np.arange(L) / SR; y = np.zeros(L)
    for n in ns:
        for k, g in ((1, 1), (2, .5), (3, .3), (4, .25), (6, .12)): y += g * np.sin(2 * np.pi * hz(n) * k * t)
    env = np.clip(t / .08, 0, 1) * np.where(t > d, np.clip((d + 1.5 - t) / 1.5, 0, 1), 1)
    return lp(y / len(ns) / 2.2, 3000) * env * v
def riser(d, v=.4):
    n = int(d * SR); t = np.arange(n) / SR; f = 60 + 160 * (t / d) ** 2
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .6 + lp(rng.standard_normal(n), 900) * .3) * (t / d) ** 2 * v
def timpano(v=.5):
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 65 * t) * np.exp(-t * 3.5) + lp(rng.standard_normal(n), 400) * np.exp(-t * 25) * .5) * v
def zumbido(d, v=.05):                         # TV de tubo: 15,7 kHz é agudo demais; usa chiado filtrado acima de 4 kHz
    n = int(d * SR); return bp(rng.standard_normal(n), 4500, 9000) * v
def coracao(v=.5):
    return np.concatenate([bumbo(v), np.zeros(int(.02 * SR)), bumbo(v * .6)])

# ---------------- seções ----------------
def secao(op, nome, dur):
    P = Pista(dur)
    if nome == 'truman':                                   # o familiar: comédia de TV perfeita demais
        if op == 'A':
            be = 60 / 104; prog = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                c = prog[k % 4]
                for j, n in enumerate([c[0] + 12, c[1] + 12, c[2] + 12, c[1] + 12, c[0] + 24, c[2] + 12, c[1] + 12, c[2] + 12]):
                    P.add(tt + j * be / 2, sino(n, 1.4, .35), 1, .3 * (j % 2 - .5))
                for j in (0, 2): P.add(tt + j * be, baixo(c[0] - 24, be * 1.8, .6))
                P.add(tt, pad(c, 4 * be, .3, att=.4))
                for j in range(8): P.add(tt + j * be / 2, chimbal(.08 if j % 2 else .12))
        elif op == 'B':                                    # sitcom dos anos 90: Rhodes e baixo andando
            be = 60 / 112; prog = [ch('C3', 'E3', 'G3', 'B3'), ch('A2', 'C3', 'E3', 'G3'), ch('D3', 'F3', 'A3', 'C4'), ch('G2', 'B2', 'D3', 'F3')]
            walk = [0, 4, 7, 9]
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                c = prog[k % 4]
                for j in (0, 1.5, 2.5): P.add(tt + j * be, sum(rhodes(n + 12, be * 1.1, .4) for n in c[1:]), .5, .2)
                for j in range(4): P.add(tt + j * be, baixo(c[0] - 12 + walk[j], be * .9, .55, 3))
                for j in range(8): P.add(tt + j * be / 2, chimbal(.05 if j % 2 else .09, .12, 30))
                P.add(tt + be, chimbal(.12, .15, 18), 1, -.3); P.add(tt + 3 * be, chimbal(.12, .15, 18), 1, -.3)
                if k % 2 == 1: P.add(tt + 2 * be, sino(84, 1.2, .2), 1, .4)        # brilho de estúdio a cada 2 compassos
        else:                                              # caixinha de música "perfeita demais"
            be = 60 / 138; prog = [ch('C3', 'E4', 'G4'), ch('A2', 'C4', 'E4'), ch('F2', 'A3', 'C4'), ch('G2', 'B3', 'D4')]
            mel = ['E5', 'G5', 'C6', 'G5', 'A5', 'E5', 'F5', 'A5', 'C6', 'B5', 'G5', 'D5']
            for k, tt in enumerate(np.arange(0, dur, 3 * be)):
                c = prog[(k // 2) % 4]
                for j in range(3): P.add(tt + j * be, caixa(m(mel[(k * 3 + j) % 12]), be, .55), 1, .2)
                if k % 2 == 0: P.add(tt, cordas([c[0] - 12, c[0]], 6 * be, .3, att=.3, bright=700))
    elif nome == 'nasubi':                                 # escalada em três degraus
        d1, d2 = DEGRAUS
        if op == 'A':
            be = 60 / 84; ost = [38, 38, 41, 38, 45, 38, 44, 41]
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                lv = 0 if tt < d1 else (1 if tt < d2 else 2)
                for j, n in enumerate(ost): P.add(tt + j * be / 2, baixo(n, be * .6, .6, 5))
                P.add(tt, pad(ch('D3', 'A3', 'D4'), 4 * be, .35, att=.8))
                for j in range(4): P.add(tt + j * be, tique(.15))
                if lv >= 1: P.add(tt, pad([m('A5'), m('Bb5')], 4 * be, .08, att=1.2))
                if lv >= 2: P.add(tt, bumbo(.7)); P.add(tt + .28, bumbo(.4))
                if lv >= 1:
                    for j in range(8): P.add(tt + j * be / 2, violao([74, 77, 81, 77][j % 4], .4, .12), 1, .3)
        elif op == 'B':                                    # relógio + baixo sintético + chiado de TV de tubo
            be = 60 / 90
            P.add(0, zumbido(dur, .035))
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                lv = 0 if tt < d1 else (1 if tt < d2 else 2)
                for j in range(4): P.add(tt + j * be, tique(.14 + .04 * lv), 1, .4 * (j % 2 - .5))
                for j, n in enumerate(['D2', 'D2', 'F2', 'D2', 'A1', 'D2', 'C2', 'D2']):
                    P.add(tt + j * be / 2, sintetizador(m(n), be * .45, .45 + .1 * lv, 500 + 250 * lv))
                if lv >= 1: P.add(tt, pad(ch('D3', 'F3', 'A3') if k % 2 == 0 else ch('Bb2', 'D3', 'F3'), 4 * be, .3 + .08 * lv, att=1.0))
                if lv >= 2:
                    P.add(tt, coracao(.6)); P.add(tt + 2 * be, coracao(.5))
                    for j in range(8): P.add(tt + j * be / 2, sintetizador(m(['D4', 'F4', 'A4', 'C5'][j % 4]), be * .4, .12, 1400), 1, .3)
        else:                                              # piano grave repetido, pad que escurece
            be = 60 / 72
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                lv = 0 if tt < d1 else (1 if tt < d2 else 2)
                for j in range(4): P.add(tt + j * be, piano(m(['D2', 'A2', 'D3', 'A2'][j]), be, .45 + .08 * lv, .4))
                P.add(tt, pad(ch('D3', 'F3', 'A3') if lv < 2 else ch('D3', 'F3', 'Ab3'), 4 * be, .25 + .1 * lv, att=1.2))
                if lv >= 1: P.add(tt + 2 * be, piano(m('F4') + (k % 2), be * 2, .25, .7), .9, .3)
                if lv >= 2: P.add(tt, cordas([m('D2')], 4 * be, .3, att=.8, bright=600))
    elif nome == 'revelacao':                              # sobe até a plateia e abre
        tp = PLATEIA
        if op == 'C':
            for tt in np.arange(0, tp, max(.35, .8 - .06 * 0)): pass
            k = 0; tt = 0.0
            while tt < tp:
                P.add(tt, coracao(.4 + .5 * tt / tp)); tt += .85 - .45 * tt / tp; k += 1
            P.add(0, drone(m('C2'), tp + .2, .5))
            P.add(tp, orgao(ch('C3', 'G3', 'C4', 'E4', 'G4'), dur - tp, .5))
        else:
            P.add(0, riser(tp, .5)); P.add(0, cordas(ch('C2', 'G2', 'C3'), tp, .45, att=tp * .8, bright=700))
            if op == 'B':
                tt = 0.0
                while tt < tp: P.add(tt, timpano(.25 + .5 * tt / tp)); tt += max(.12, .5 - .38 * tt / tp)
                P.add(tp, timpano(.9)); P.add(tp, cordas(ch('C3', 'G3', 'C4', 'E4', 'G4'), dur - tp, .55, att=.15, bright=2600))
                P.add(tp, piano(m('C2'), 3, .6, .5))
            else:
                for j in range(int(tp / .5)): P.add(j * .5, bumbo(.3 + .5 * j / (tp / .5)))
                for k, c in enumerate([ch('Bb2', 'F3', 'Bb3', 'D4'), ch('F2', 'C3', 'F3', 'A3'), ch('C3', 'G3', 'C4', 'E4')]):
                    P.add(tp + k * 1.9, pad(c, 2.2, .5, att=.05)); P.add(tp + k * 1.9, bumbo(.8))
    elif nome == 'contestant':                             # o próprio Nasubi contando
        prog = [ch('A2', 'C4', 'E4'), ch('F2', 'A3', 'C4'), ch('C3', 'E4', 'G4'), ch('G2', 'B3', 'D4')]
        be = 60 / 70
        for k, tt in enumerate(np.arange(0, dur, 4 * be)):
            c = prog[k % 4]
            if op == 'A':
                for j, n in enumerate([c[0] + 12, c[1], c[2], c[1] + 12, c[2], c[1], c[0] + 12, c[1]]): P.add(tt + j * be / 2, pizz(n, .45), 1, .3 * (j % 2 - .5))
                P.add(tt, baixo(c[0] - 12, be * 3, .4))
            elif op == 'B':
                P.add(tt, cordas(c, 4 * be, .3, att=1.0, bright=1100))
                P.add(tt, piano(c[0], 4 * be, .35, .5)); P.add(tt + be, piano(c[2] + 12, 2 * be, .3, .8), .9, .3)
                P.add(tt + 2.5 * be, piano(c[1] + 12, 1.5 * be, .25, .8), .9, -.3)
            else:
                for j, n in enumerate([c[0], c[1], c[2], c[1] + 12, c[2], c[1]]): P.add(tt + j * be * 2 / 3, violao(n, 1.4, .45), 1, .3 * np.sin(j))
                P.add(tt, pad(c, 4 * be, .18, att=1.0))
    elif nome == 'datas':                                  # "Um ano depois": TV ao vivo, 1999
        if op in 'AB':
            be = 60 / (96 if op == 'A' else 100); prog = [ch('A2', 'C3', 'E3'), ch('F2', 'A2', 'C3'), ch('D2', 'F2', 'A2'), ch('E2', 'G#2', 'B2')]
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                c = prog[k % 4]; vivo = tt >= UM_ANO - .2
                if op == 'A':
                    for j, n in enumerate([c[0], c[1], c[2], c[0] + 12, c[2], c[1], c[0], c[1]]): P.add(tt + j * be / 2, pizz(n + 12, .45), 1, .3 * (j % 2 - .5))
                    P.add(tt, baixo(c[0] - 12, be * 3, .45))
                    if vivo:
                        for j in range(4): P.add(tt + j * be, bumbo(.45))
                else:
                    P.add(tt, pad([n + 12 for n in c], 4 * be, .28, att=.6))
                    if vivo:
                        for j in range(16): P.add(tt + j * be / 4, sintetizador(c[j % 3] + 24 + (12 if j % 8 >= 6 else 0), be / 4 * .9, .3, 2600), 1, .3 * np.sin(j))
                        for j in range(4): P.add(tt + j * be, bumbo(.5)); P.add(tt + j * be + be / 2, chimbal(.07))
                        P.add(tt, baixo(c[0] - 12, be * 3.5, .5))
                    else:
                        for j in range(4): P.add(tt + j * be, tique(.12))
        else:                                              # tique-taque e cordas em staccato
            be = 60 / 100
            for k, tt in enumerate(np.arange(0, dur, be)):
                P.add(tt, tique(.18 if k % 2 else .1), 1, .3 if k % 2 else -.3)
                if tt >= UM_ANO - .2 or k % 2 == 0:
                    c = [m('A3'), m('C4'), m('E4')] if (k // 8) % 2 == 0 else [m('G3'), m('B3'), m('D4')]
                    P.add(tt, cordas([c[k % 3]], be * .35, .4, att=.02, bright=2600))
            P.add(0, cordas(ch('A2'), dur, .25, att=1, bright=500))
    elif nome == 'ny':                                     # consultório: desconforto contido
        if op == 'A':
            be = 60 / 80; prog = [ch('D3', 'F3', 'A3'), ch('Bb2', 'D3', 'F3'), ch('G2', 'Bb2', 'D3'), ch('A2', 'C#3', 'E3')]
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                c = prog[k % 4]
                for j, n in enumerate([c[0], c[1], c[2], c[1]]): P.add(tt + j * be, pizz(n + 12, .4))
                P.add(tt, pad(c, 4 * be, .3, att=1.0))
        elif op == 'B':
            P.add(0, pad(ch('E3', 'B3', 'E4'), dur, .35, att=1.5))
            for k, tt in enumerate(np.arange(.5, dur, 2.0)):
                P.add(tt, sino(m('B5'), 2.2, .25), 1, .4); P.add(tt + .45, sino(m('C6'), 1.8, .18), 1, -.4)   # segunda menor que volta
                if k % 2: P.add(tt, piano(m('E2'), 2.0, .35, .4))
        else:
            P.add(0, drone(m('E2'), dur + .5, .45)); n = int((dur + .5) * SR)
            P.add(0, lp(hp(rng.standard_normal(n), 200), 1200) * .05)                  # ar-condicionado do consultório
            for tt in np.arange(1, dur, 3.0): P.add(tt, piano(m('F4'), 2, .25, .5), .9, .3)
    elif nome == 'reality':                                # Nápoles: agridoce
        if op == 'B':                                      # André (22/12): na B, o Reality fica com a tarantela original (trilha3.py, s5)
            e8 = 60 / 126 / 2 * 2 / 3 * 1.5; bar6 = 6 * e8
            prog = [[57, 60, 64], [52, 56, 59], [57, 60, 64], [52, 56, 59], [50, 53, 57], [57, 60, 64], [52, 56, 59], [57, 60, 64]]
            mel = [[76, 74, 72, 71, 72, 74], [76, 76, 74, 72, 71, 68], [69, 71, 72, 74, 76, 77], [76, 74, 72, 71, 72, 71]]
            def mando(f): return tom(hz(f), .18, ((1, 1), (2, .6), (3, .35), (4, .2), (5, .1)), 16, .002)
            def pluck(f): return tom(hz(f), .25, ((1, 1), (2, .4), (3, .15)), 8)
            def ruido(): n = int(.08 * SR); return bp(rng.standard_normal(n), 5000, 14000) * np.exp(-np.arange(n) / SR * 40)
            for k in range(int(dur / bar6) + 1):
                c = prog[k % 8]; t0 = k * bar6; ml = mel[k % 4]
                for j, n in enumerate(ml):
                    for r in range(3): P.add(t0 + j * e8 + r * e8 / 3, mando(n) * .16 * (1 - .15 * r) * 2.5)
                for j in (0, 3): P.add(t0 + j * e8, baixo(c[0] - 24, e8 * 2.5, .45 * 2.5, 3))
                for j in (1, 2, 4, 5):
                    for n in c: P.add(t0 + j * e8, pluck(n) * .06 * 2.5)
                for j in range(6): P.add(t0 + j * e8, ruido() * (.12 if j in (0, 3) else .06) * 2.5)
        elif op in 'AC':
            e8 = 60 / 126 / 2 * 2 / 3 * 1.5; bar6 = 6 * e8
            prog = [[57, 60, 64], [52, 56, 59], [57, 60, 64], [52, 56, 59], [50, 53, 57], [57, 60, 64], [52, 56, 59], [57, 60, 64]]
            mel = [[76, 74, 72, 71, 72, 74], [76, 76, 74, 72, 71, 68], [69, 71, 72, 74, 76, 77], [76, 74, 72, 71, 72, 71]]
            for k, tt in enumerate(np.arange(0, dur, bar6)):
                c = prog[k % 8]; ml = mel[k % 4]
                for j, n in enumerate(ml):
                    for r in range(3 if op == 'A' else 1): P.add(tt + j * e8 + r * e8 / 3, bandolim(n, .16, .35 * (1 - .15 * r)), 1, .2)
                for j in (0, 3): P.add(tt + j * e8, baixo(c[0] - 24, e8 * 2.5, .5, 3))
                for j in (1, 2, 4, 5):
                    for n in c: P.add(tt + j * e8, violao(n, .3, .08))
                if op == 'A':
                    for j in range(6): P.add(tt + j * e8, chimbal(.12 if j in (0, 3) else .06, .08, 40))
                elif k % 4 == 3: P.add(tt + 3 * e8, chimbal(.1, .1, 30))
        elif False:                                        # (proposta B antiga: bandolim em trêmulo lento e acordeão)
            be = 60 / 66; prog = [ch('A3', 'C4', 'E4'), ch('D3', 'F3', 'A3'), ch('E3', 'G#3', 'B3'), ch('A3', 'C4', 'E4')]
            mel = ['E5', 'D5', 'C5', 'B4', 'C5', 'A4', 'B4', 'G#4']
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                c = prog[k % 4]
                P.add(tt, acordeao(c, 4 * be, .35), 1, -.25)
                for j in range(2):
                    n = m(mel[(2 * k + j) % 8]); t0 = tt + j * 2 * be
                    for r, x in enumerate(np.arange(0, 2 * be * .9, .075)): P.add(t0 + x, bandolim(n, .1, .22 * (1 - .3 * (r % 2))), 1, .3)
                P.add(tt, baixo(c[0] - 12, 4 * be, .45))
    elif nome == 'final':                                  # acervo, pergunta e tela final
        if op == 'A':
            prog = [[48, 55, 60, 64], [45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59]]
            for k, tt in enumerate(np.arange(0, dur, 2.8)):
                c = prog[k % 4]; P.add(tt, pad(c, 3.2, .4, att=.8)); P.add(tt + .4, sino(c[-1] + 12, 2, .3)); P.add(tt, baixo(c[0] - 12, 3, .4))
        elif op == 'B':                                    # piano e Rhodes calorosos (identidade PCF)
            be = 60 / 76; prog = [ch('C3', 'E3', 'G3', 'B3'), ch('A2', 'C3', 'E3', 'G3'), ch('F2', 'A2', 'C3', 'E3'), ch('G2', 'B2', 'D3', 'F3')]
            mel = ['G5', 'E5', 'C5', 'D5', 'E5', 'C5', 'A4', 'B4']
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                c = prog[k % 4]
                P.add(tt, sum(rhodes(n + 12, 4 * be, .35) for n in c[1:]), .45)
                P.add(tt, piano(c[0] - 12, 4 * be, .4, .5))
                for j in range(2): P.add(tt + j * 2 * be + be * .5, piano(m(mel[(2 * k + j) % 8]), 1.5 * be, .35, .9), .9, .25)
        else:                                              # bossa PCF reduzida
            be = 60 / 124; prog = [[57, 60, 64, 67, 71], [50, 54, 57, 60, 64], [55, 59, 62, 66, 69], [48, 52, 55, 59, 62]]
            for k, tt in enumerate(np.arange(0, dur, 4 * be)):
                c = prog[k % 4]
                for j in (0, 1.5, 2.5): P.add(tt + j * be, sum(rhodes(n, be * 1.3, .35) for n in c[1:]), .45)
                P.add(tt, baixo(c[0] - 12, be * 1.4, .55, 2)); P.add(tt + 2 * be, baixo(c[0] - 5, be * 1.2, .45, 2))
                for j in (0, 1.5, 3, 4, 5.5, 7): P.add(tt + j * be / 2, bp(rng.standard_normal(int(.03 * SR)), 1200, 4000) * .08)
    return P.y

def proposta(op):
    out = np.zeros((int((FIM + 4) * SR), 2)); FX = 0.8
    for i, (t0, nome) in enumerate(VIR):
        t1 = VIR[i + 1][0] if i + 1 < len(VIR) else FIM
        y = secao(op, nome, t1 - t0 + FX)
        y = reverb(y, 3.4 if nome in ('revelacao', 'ny', 'final') else 2.2, .38 if nome in ('revelacao', 'ny') else .28)
        L = int((t1 - t0 + FX) * SR); y = y[:L]; y = np.pad(y, ((0, L - len(y)), (0, 0)))
        e = np.ones(L); fi = int(FX * SR); cv = np.linspace(0, np.pi / 2, fi)
        if i: e[:fi] = np.sin(cv)                      # fusão de potência constante
        else: e[:int(.02 * SR)] = np.linspace(0, 1, int(.02 * SR))   # entra no corte seco do gancho
        e[-fi:] *= np.cos(cv)
        i0 = int((t0 if i == 0 else t0 - FX / 2) * SR); out[i0:i0 + L] += (y * e[:, None])[:len(out) - i0]
    out = hp(out.T, 35).T; out /= np.abs(out).max() + 1e-9
    return out[:int(FIM * SR)] * .9

if __name__ == '__main__':
    op, dst = sys.argv[1], sys.argv[2]
    sf.write(dst, proposta(op).astype(np.float32), SR); print('ok', op, dst)
