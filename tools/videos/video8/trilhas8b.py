# Vídeo 8 · segunda rodada (26/12/2026). O André recusou A/B/C (genéricas, repetidas) e "Uma nota só" (poluía) e pediu o som
# dos vídeos anteriores: discreto, contínuo, uma música por parte, na linguagem dos vídeos 1, 6 e 7. Melodia só nas pausas da voz.
#   1 · piano    piano e cama suave do começo ao fim (linguagem do vídeo 6)
#   2 · cenas    um instrumento leve por parte: violão, teclado, baixo, piano (linguagem dos vídeos 1 e 7)
#   3 · clima    quase só ambiente, com poucas notas nas viradas (a mais vazia)
# uso: python3 trilhas8b.py 1|2|3 saida.wav      tempos no código = tempo da narração
import sys, os, json, numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ+'/../truman', AQ+'/../video6']
from trilhas1 import SR, m, ch, lp, piano, rhodes, cordas, pad, drone, pulso, Pista, reverb, violao, baixo, chimbal
from trilhas6 import hp as _hp
from trilhas8 import T, FIM, FALA, P_ABRE, VIR as V0
FX = .8
def hp(x, f, o=2): return _hp(x, f, o)
VIR = V0
W = [(a+0., b+0.) for a, b, *_ in json.load(open(AQ+'/narracao/palavras.json'))]
PAUSAS = [(b, c) for (_, b), (c, _) in zip(W, W[1:]) if c-b >= .3]+[(W[-1][1], W[-1][1]+3)]
def suave(n, d, v): return lp(piano(n, d, v, .35), 1800)              # piano de feltro
def cama(P, prog, dur, passo, v, corte=1600):
    for k, t in enumerate(np.arange(0, dur, passo)): P.add(t, lp(pad(ch(*prog[k % len(prog)].split()), min(passo, dur-t+.8), v, att=min(1.2, passo*.35)), corte))
def nas_pausas(P, t0, a, b, inst, notas, v, passo=.2, minimo=.34, cada=1):   # frases curtas onde não há voz
    k = i = 0
    for p, q in PAUSAS:
        if a <= p < b and q-p >= minimo:
            i += 1
            if (i-1) % cada: continue
            for j in range(min(3, max(1, int((q-p+.12)/passo)))): P.add(T(p)-t0+.05+j*passo, inst(m(notas[k % len(notas)]), .5, v), 1, .2*(-1)**k); k += 1
DESEJO = 'F#4 A4 B4 D5 E5 D5 B4 A4'.split()                         # o tema do carro amarelo, volta no fim
PG = ['D3 F#3 A3 C#4', 'B2 F#3 A3 D4', 'G2 D3 F#3 B3', 'A2 E3 G3 C#4']
PC = ['B2 F#3 A3 D4', 'G2 D3 F#3 B3', 'E3 G3 B3 D4', 'F#2 C#3 E3 A3']
def tec(n, d, v): return rhodes(n, d, v)
def vio(n, d, v): return violao(n, max(1.0, d), v)
def dedilha(P, prog, a, b, be, inst, v, ordem=(0, 2, 1, 3), oit=0, passo=1.0):
    k = 0
    while a+k*be*passo < b:
        c = ch(*prog[int(k*passo//4) % len(prog)].split()); P.add(a+k*be*passo, inst(c[ordem[k % len(ordem)]]+oit, be*passo*1.4, v*(1.15 if k % 4 == 0 else .9)), 1, .25*((k % 4)/1.5-1)); k += 1

def secao(op, nome, dur, t0):
    P = Pista(dur); L = lambda n: T(n)-t0; r = op == 2; mel = {1: suave, 2: vio, 3: suave}[op]
    if nome == 'gancho':                     # vontade: violão/piano quente; nas dúvidas sobra só o chão; em "Menos na cor" volta
        be = 60/84; cama(P, PG, dur, 4*be, .32)
        if op < 3: dedilha(P, PG, .1, 4.6, be, mel, .34, oit=12 if op == 1 else 12); dedilha(P, PG, 5.72, 11.9, be, mel, .22, ordem=(0, 1), passo=2.0)
        nas_pausas(P, t0, 1.8, 12.4, mel, DESEJO, .42)
        for j, n in enumerate('D4 F#4 A4 D5'.split()): P.add(12.5+j*.16, mel(m(n), 2, .36), 1, .1*j)
    elif nome == 'cor':                      # melancolia leve, passo de quem arruma a casa
        be = 60/72; cama(P, PC, dur, 4*be, .32)
        if op < 3: dedilha(P, PC, .1, dur, be, tec if r else suave, .30, ordem=(0, 2, 3, 2), oit=0 if r else 12)
        nas_pausas(P, t0, 15, 36.2, tec if r else suave, 'D5 C#5 A4 F#4 B4 A4'.split(), .32, cada=1 if op < 3 else 2)
    elif nome == 'vingadores':               # tensão baixa, só no grave
        be = 60/96; P.add(0, drone(m('D2'), dur+.6, .5)); P.add(0, cordas(ch('D2', 'A2', 'D3'), dur, .4, att=2.0, bright=900))
        for k, t in enumerate(np.arange(.1, dur, be)):
            if op < 3 or k % 2 == 0: P.add(t, pulso(m('D2') if k % 8 < 6 else m('F2'), .4, .55 if k % 4 == 0 else .35))
            if r: P.add(t, baixo(m('D3' if k % 4 else 'D2'), be*.6, .3, 5))
        P.add(L(41.1), piano(m('D2'), 2.5, .6, .4)); P.add(L(43.0), piano(m('A1'), 2, .5, .4))
    elif nome == 'olhe':                     # o mesmo aperto, agora parado e estranho
        cama(P, ['E3 B3 D4', 'E3 Bb3 D4'], dur, dur/2, .42, 1400); P.add(0, drone(m('E2'), dur+.6, .4))
        nas_pausas(P, t0, 44, 53.4, tec if r else suave, 'B4 Bb4 G4 E4'.split(), .34, minimo=.3)
        if op < 3: [P.add(t, suave(m('E3'), 1.4, .3)) for t in np.arange(.3, dur-.5, 2.1)]
    elif nome == 'sintese':                  # raciocínio: calmo, vai se fechando até a tempestade
        be = 60/72; pr = ['A2 E3 G3 C4', 'F2 C3 E3 A3', 'D3 F3 A3 C4', 'E2 B2 D3 G3']; cama(P, pr, dur, 4*be, .34)
        if op < 3: dedilha(P, pr, .1, dur, be, vio if r else suave, .28, ordem=(0, 2, 1, 2), oit=12 if not r else 0, passo=1.0 if r else 2.0)
        nas_pausas(P, t0, 53.9, 67.5, mel, 'E4 G4 A4 C5'.split(), .3); P.add(L(62), cordas(ch('A2', 'E3'), 5.6, .28, att=3, bright=900))
    elif nome == 'gala':                     # leve e bobo: teclado e baixo andando; abre só na pausa do duelo
        be = 60/112; pr = ['D3 F#3 A3 C#4', 'B2 D3 F#3 A3', 'E3 G3 B3 D4', 'A2 C#3 E3 G3']; ab, fi = L(82.75), L(85.35); an = (0, 4, 7, 9)
        for k, t in enumerate(np.arange(.1, dur, be)):
            c = ch(*pr[(k//4) % 4].split()); so = ab-.1 < t < fi; tombo = 0 < t-L(84.1) < .7
            if tombo: continue
            if op < 3 or k % 2 == 0 or so: P.add(t, baixo(c[0]+an[k % 4]*(op < 3), be*.85, .55, 3))
            if op == 2 or so: P.add(t, chimbal(.05 if not so else .1, .1, 35))
            if k % 4 in (0, 2) and (op < 3 or so): [P.add(t+be*.5*(k % 4 == 2), (tec if r else suave)(n+12, be*.7, .3 if not so else .42), .6, .2) for n in c[1:]]
        if op == 3: cama(P, pr, dur, 4*be, .3)
        for j, n in enumerate('A4 D5 E5 F#5 E5'.split()): P.add(ab+j*be*.5, (tec if r else suave)(m(n), .3, .5), 1, .1)
        for j, n in enumerate('D5 F#5 A5'.split()): P.add(L(84.1)+.78+j*.14, (tec if r else suave)(m(n), .4, .42), 1, .2)
        P.add(L(84.1), piano(m('D2'), .8, .7, .5))
        nas_pausas(P, t0, 70, 82, tec if r else suave, 'F#4 A4 B4 D5'.split(), .34)
    elif nome == 'amarelo':                  # saudade que esquenta: a vontade do começo volta devagar
        cama(P, PG, dur, 3.1, .4); be = 60/66
        if op < 3: dedilha(P, PG, .1, dur, be, mel, .3, oit=12, ordem=(0, 1, 2, 3))
        nas_pausas(P, t0, 85, 92, mel, DESEJO, .36); [P.add(L(92.15)+j*.3, mel(m(n), 1.2, .4), 1, .2) for j, n in enumerate(['F#4', 'A4', 'D5'])]
    elif nome == 'filme':                    # certinho e frio, quase vazio; na flor abre em maior
        fl = L(116.2); pr = ['B2 F#3 D4', 'G2 D3 B3', 'E3 B3 G4', 'F#2 C#3 A3']; be = 60/66
        for k, t in enumerate(np.arange(0, fl, 4*be)): P.add(t, lp(pad(ch(*pr[k % 4].split()), min(4*be, fl-t), .3, att=1), 1400))
        for k, t in enumerate(np.arange(.15, fl-.3, 2*be if op == 1 else (be if r else 4*be))):
            c = ch(*pr[int(t//(4*be)) % 4].split()); P.add(t, (suave if not r else tec)(c[k % 3]+12, be*1.6, .28), 1, .2*(-1)**k)
        nas_pausas(P, t0, 97, 115.8, suave, 'F#5 D5 B4 A4 C#5'.split(), .3, cada=1 if op < 3 else 2)
        P.add(fl-.35, pad(ch('D3', 'A3', 'D4', 'F#4'), dur-fl+.4, .62, att=.35)); P.add(fl-.1, cordas(ch('D3', 'A3', 'F#4'), dur-fl, .3, att=.4, bright=1500))
        for j, n in enumerate('D4 F#4 A4 D5 F#5'.split()): P.add(L(117.75)+j*.13, piano(m(n), 2, .55, .7), 1, .15*(j-2))       # a flor abre quando a voz termina "vermelha"
    elif nome == 'fecho':                    # convite: o tema do desejo inteiro, claro
        fim = L(FALA)+1.7; be = 60/84; cama(P, PG, fim, 4*be, .34)
        if op < 3: dedilha(P, PG, .1, fim-.2, be, mel, .3, oit=12)
        nas_pausas(P, t0, 118.6, 137, mel, DESEJO, .38)
        for j, n in enumerate(['F#4', 'A4', 'B4', 'D5']): P.add(L(FALA)+.35+j*.3, mel(m(n), .6, .5), 1, .1*j)
        P.add(fim, pad(ch('D3', 'A3', 'D4', 'F#4'), 1.6, .5, att=.05)); [P.add(fim+j*.04, mel(m(n), 1.8, .45), 1, .2*(j-2)) for j, n in enumerate('D3 A3 F#4 A4 D5'.split())]
    return P.y
def bossa_casa(dur):                         # abertura de cinema: a bossa da página, como nos vídeos 2, 3 e 4
    import trilhas7 as t7
    P = t7.Pista('abertura', T(P_ABRE)-ABRE_, dur); t7.abertura(P, 'A'); return P.y
ABRE_ = 2.4
def proposta(op):
    out = np.zeros((int((FIM+4)*SR), 2))
    for i, (t0, nome) in enumerate(VIR):
        t1 = VIR[i+1][0] if i+1 < len(VIR) else FIM; ini = max(0, t0-FX/2); fim = min(FIM, t1+FX/2) if i+1 < len(VIR) else FIM
        n = int((fim-ini)*SR)
        y = bossa_casa(fim-ini) if nome == 'abertura' else reverb(secao(op, nome, fim-ini, ini), 2.4, .3, 3500)
        y = np.pad(y, ((0, max(0, n-len(y))), (0, 0)))[:n]; f = int(FX*SR); e = np.ones(n); cv = np.linspace(0, np.pi/2, f)
        if i: e[:f] = np.sin(cv)
        if i+1 < len(VIR): e[-f:] *= np.cos(cv)
        a = np.sqrt(np.mean(hp(y.mean(1), 200)**2))+1e-9; i0 = int(ini*SR); out[i0:i0+n] += y*(e/a*.08)[:, None]
    out = hp(out.T, 40).T[:int(FIM*SR)]; k = int(1.*SR); out[-k:] *= np.cos(np.linspace(0, np.pi/2, k))[:, None]
    return out/np.abs(out).max()*.89
if __name__ == '__main__':
    y = proposta(int(sys.argv[1])); sf.write(sys.argv[2], y.astype(np.float32), SR, subtype='PCM_24'); print('ok', sys.argv[1], len(y)/SR)
