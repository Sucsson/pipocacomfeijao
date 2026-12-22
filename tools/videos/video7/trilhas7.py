# Vídeo 7 · três propostas de trilha (síntese própria: nenhum crédito do ElevenLabs, nenhuma amostra de terceiros).
#   A · "Cada promessa na sua época"   uma música por filme, com o timbre do ano dele
#   B · "Música de espera"             um motivo só (o do cobrador), vestido de cada filme, como espera de telefone
#   C · "Batucada do cobrador"         baixo e percussão brasileira, quase sem melodia
# Todos os tempos no código estão no tempo da NARRAÇÃO ATUAL (narracao7.wav). T() leva para o tempo do vídeo,
# com os dois espaços abertos: abertura de cinema (ABRE s em 15,45) e a conta no papel (CONTA s em 113,00).
# uso: python3 trilhas7.py A|B|C saida.wav        (a mixagem com a voz fica em mix7.py)
import sys, numpy as np, soundfile as sf
from functools import lru_cache
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000
P_ABRE, ABRE = 15.45, 2.4
P_CONTA, CONTA = 113.00, 2.5
FALA = 131.95                       # fim da narração
TELA = 3.45                         # tela final com clique, depois do bordão
def T(t): return t + (ABRE if t >= P_ABRE else 0) + (CONTA if t >= P_CONTA else 0)
FIM = T(FALA) + TELA
# (início no tempo do vídeo, nome)
VIR = [(0.0, 'gancho'), (15.20, 'abertura'), (T(15.75), 'volta2'), (T(30.95), 'ela'), (T(52.55), 'metropolis'),
       (T(73.70), 'macacos'), (T(93.40), 'cofre'), (T(112.75), 'conta'), (T(113.40), 'fecho')]
FX = 0.6                            # fusão entre viradas

def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
NT = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def m(s):
    k = NT[s[0]]; i = 1
    if s[1] in '#b': k += 1 if s[1] == '#' else -1; i = 2
    return 12 * (int(s[i:]) + 1) + k
def ch(s): return [m(x) for x in s.split()]
def _f(x, f, t, o=2): return sosfilt(butter(o, f, t, fs=SR, output='sos'), x)
def lp(x, f, o=2): return _f(x, f, 'low', o)
def hp(x, f, o=2): return _f(x, f, 'high', o)
def bp(x, a, b, o=2): return _f(x, [a, b], 'band', o)
_r = np.random.default_rng(7)
def tt(d): return np.arange(int(d * SR)) / SR
def ruido(n): return _r.standard_normal(n)
def env(t, d, a=.005, r=.05): return np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)
def saw(f, t): return 2 * ((f * t) % 1) - 1

# ---------------- instrumentos melódicos (guardados em memória: cada nota é calculada uma vez) ----------------
@lru_cache(None)
def baixo(n, d):                    # contrabaixo dedilhado; harmônicos de 150–700 Hz para existir no celular
    t = tt(d + .25); f = hz(n) * (1 + .012 * np.exp(-t / .03))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(g * np.sin(k * ph) * np.exp(-t * (1.6 + 1.5 * k)) for k, g in ((1, 1), (2, .85), (3, .5), (4, .3), (5, .15)))
    return (y + lp(ruido(len(t)), 700) * np.exp(-t / .012) * .7) * env(t, d + .25, .004, .12) * .5
@lru_cache(None)
def baixo_el(n, d):                 # baixo elétrico, mais redondo
    t = tt(d + .1); f = hz(n)
    y = sum(g * np.sin(2 * np.pi * k * f * t) * np.exp(-t * (1 + .9 * k)) for k, g in ((1, 1), (2, .7), (3, .55), (4, .25), (6, .1)))
    return np.tanh(1.6 * y) * env(t, d + .1, .003, .07) * .45
@lru_cache(None)
def marimba(n, d=.5):
    t = tt(.9); f = hz(n)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + .22 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 22) + lp(ruido(len(t)), 900) * np.exp(-t / .006) * .25) * env(t, .9, .002, .1) * .6
@lru_cache(None)
def vibes(n, d=1.2):
    t = tt(d + 1.0); f = hz(n)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.8) * (1 + .25 * np.sin(2 * np.pi * 5.5 * t)) + .12 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 9)) * env(t, d + 1, .003, .8) * .45
@lru_cache(None)
def clarone(n, d):                  # clarinete baixo: harmônicos ímpares, escuro
    t = tt(d); f = hz(n) * (1 + .004 * np.sin(2 * np.pi * 5 * t) * np.clip(t / .3, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return lp(sum(np.sin(k * ph) * g for k, g in ((1, 1), (3, .5), (5, .28), (7, .12))), 1100) * env(t, d, .03, .06) * .45
@lru_cache(None)
def tuba(n, d):
    t = tt(d + .08); f = hz(n); y = lp(saw(f, t) + .3 * saw(f * 1.003, t), 520, 2)
    return np.tanh(1.5 * y) * env(t, d + .08, .02, .08) * .5
@lru_cache(None)
def metal(n, d, corte=800):         # trombone abafado / metais de sintetizador
    t = tt(d + .15); f = hz(n)
    y = saw(f, t) + saw(f * 1.004, t) + saw(f * .996, t)
    a, b = lp(y, corte), lp(y, corte * .4); k = np.exp(-t / .25)
    return (a * k + b * (1 - k)) * env(t, d + .15, .012, .15) * .28
@lru_cache(None)
def synbaixo(n, d):
    t = tt(d); f = hz(n); y = saw(f, t) + .6 * np.sign(np.sin(2 * np.pi * f / 2 * t)); k = np.exp(-t / .09)
    return (lp(y, 1000) * k + lp(y, 330) * (1 - k)) * env(t, d, .003, .03) * .42
@lru_cache(None)
def quad(n, d, corte=1000):         # onda quadrada de fliperama, filtrada
    t = tt(d); return lp(np.sign(np.sin(2 * np.pi * hz(n) * t)), corte) * env(t, d, .003, .03) * np.exp(-t * 2) * .3
@lru_cache(None)
def nylon(n, d):
    t = tt(d + .5); f = hz(n)
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.8 + 1.3 * k)) / k ** 1.25 for k in range(1, 7))
    return lp(y, 2200) * env(t, d + .5, .003, .35) * .5
@lru_cache(None)
def kalimba(n, d=.8):
    t = tt(1.3); f = hz(n)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + .15 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 30) + lp(ruido(len(t)), 800) * np.exp(-t / .008) * .15) * env(t, 1.3, .002, .2) * .5
@lru_cache(None)
def orgao(n, d, vib=6.0):           # órgão de salão com tremulante
    t = tt(d + .05); f = hz(n) * (1 + .0045 * np.sin(2 * np.pi * vib * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .55 * np.sin(2 * ph) + .3 * np.sin(3 * ph) + .1 * np.sin(4 * ph)) * env(t, d + .05, .008, .04) * (1 + .15 * np.sin(2 * np.pi * vib * t)) * .3
@lru_cache(None)
def flauta(n, d):
    t = tt(d + .05); f = hz(n) * (1 + .005 * np.sin(2 * np.pi * 5 * t) * np.clip(t / .25, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .18 * np.sin(2 * ph)) * env(t, d + .05, .035, .06) * .4
@lru_cache(None)
def teclado(n, d):                  # piano elétrico da bossa da página (só na abertura e no fecho)
    t = tt(d + .3); f = hz(n)
    return np.sin(2 * np.pi * f * t + .8 * np.exp(-t / .3) * np.sin(2 * np.pi * f * t)) * np.exp(-t * 1.8) * env(t, d + .3, .004, .25) * .4
def arco(n, d, corte=420):          # contrabaixo com arco, bem grave, respirando
    t = tt(d); f = hz(n); y = lp(saw(f, t) + saw(f * 1.004, t + .3) + .5 * saw(2 * f * .998, t), corte)
    return y * env(t, d, min(.9, d * .3), min(1.0, d * .3)) * (.85 + .15 * np.sin(2 * np.pi * .3 * t)) * .32
def vidro(n, d):                    # taça friccionada, batimento lento
    t = tt(d); f = hz(n)
    return (np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.003 * t) + .2 * np.sin(2 * np.pi * 2.01 * f * t)) * env(t, d, d * .4, d * .4) * .22
def teremim(ns, passo, desl=.12):   # uma voz só que escorrega de nota em nota
    d = passo * len(ns); t = tt(d); alvo = np.array([hz(n) for n in ns])[np.minimum((t / passo).astype(int), len(ns) - 1)]
    k = int(desl * SR); f = np.convolve(np.pad(alvo, (k, k), 'edge'), np.ones(k) / k, 'same')[k:-k] * (1 + .007 * np.sin(2 * np.pi * 5.5 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, d, .1, .25) * .32

# ---------------- percussão (corpo abaixo de 900 Hz ou brilho acima de 5 kHz: longe da banda da voz) ----------------
@lru_cache(None)
def tambor(f, dec=9, desce=.5, pele=.35):
    t = tt(min(1.2, 6 / dec)); ff = f * (1 + desce * np.exp(-t * 28)); n = len(t)
    return (np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * dec) + .4 * np.sin(2 * np.pi * np.cumsum(ff) * 1.59 / SR) * np.exp(-t * dec * 1.8) + pele * lp(ruido(n), 1000) * np.exp(-t * 70)) * env(t, t[-1], .001, .03) * .7
def surdo(): return tambor(68, 5, .35, .25)
def bumbo(): return tambor(52, 9, 1.6, .4)
@lru_cache(None)
def brilho(d=.05, dec=70, f=6000, k=0):  # vassourinha, chocalho, pandeiro (k = variação)
    t = tt(d); return hp(ruido(len(t)), f, 3) * np.exp(-t * dec) * np.clip(t / .002, 0, 1) * .35
@lru_cache(None)
def escova(d=.22):
    t = tt(d); return hp(ruido(len(t)), 5000, 3) * np.sin(np.pi * t / d) ** 1.5 * .2
@lru_cache(None)
def estalo(k=0):                    # estalo de dedo
    t = tt(.12); return (bp(ruido(len(t)), 700, 1700) * np.exp(-t * 60) * .9 + np.sin(2 * np.pi * 820 * t) * np.exp(-t * 70) * .3)
@lru_cache(None)
def madeira(f=820, dec=48):
    t = tt(.16); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.47 * t)) * np.exp(-t * dec) * np.clip(t / .001, 0, 1) * .5
@lru_cache(None)
def ferro(f=330, dec=8):            # agogô grave, ferro de oficina
    t = tt(.6); return sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dec * q) for r, g, q in ((1, 1, 1), (1.51, .6, 1.3), (2.43, .25, 2.5))) * np.clip(t / .001, 0, 1) * env(t, .6, .001, .1) * .4
@lru_cache(None)
def caixa80():                      # caixa com reverb cortado, anos 80
    t = tt(.3); n = len(t); return (np.sin(2 * np.pi * 190 * t) * np.exp(-t * 18) + lp(ruido(n), 1100) * .55 * (t < .19) * np.exp(-t * 3) + hp(ruido(n), 5500) * .22 * (t < .17)) * .6
@lru_cache(None)
def palma(k=0):
    t = tt(.2); y = np.zeros(len(t))
    for a in (0, .011, .023): y += (t >= a) * np.exp(-np.clip(t - a, 0, 1) * 70)
    return bp(ruido(len(t)), 600, 1300) * y * .7
def pistao(d=.3):                   # vapor da máquina: ar grave + ar agudo
    t = tt(d); n = len(t); return (bp(ruido(n), 150, 700) * .9 + hp(ruido(n), 6000) * .18) * np.sin(np.pi * t / d) ** 2 * .6
def cuica(f0, f1, d=.22):
    t = tt(d); f = f0 + (f1 - f0) * np.sin(np.pi * t / d * .5); y = saw(1, np.cumsum(f) / SR)
    return bp(y, 250, 900) * env(t, d, .02, .05) * .7
def gongo(d=5): t = tt(d); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * (.7 + .25 * i)) for i, f in enumerate((73.4, 110.6, 158, 221, 297, 402))) * np.clip(t / .02, 0, 1) * env(t, d, .02, 1) * .14

class Pista:
    """camada de uma virada; L(t) converte o tempo da narração para o tempo local"""
    def __init__(s, nome, t0, dur): s.nome, s.t0, s.dur = nome, t0, dur; s.y = np.zeros((int((dur + 3) * SR), 2)); s.corta = None
    def L(s, t): return T(t) - s.t0
    def add(s, t, x, g=1.0, pan=0.0):
        i = int(round(t * SR))
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, len(s.y) - i)]
        s.y[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414; s.y[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414
    def grade(s, bpm, tempos=4):    # ajusta o andamento para a virada ter um número inteiro de compassos
        n = max(1, round(s.dur_util * bpm / 60 / tempos)); return s.dur_util / (n * tempos), n
    @property
    def dur_util(s): return s.dur - FX
    def curva(s, pts):              # volume desenhado: [(tempo local, dB), ...]
        x = np.arange(len(s.y)) / SR; s.y *= (10 ** (np.interp(x, [p[0] for p in pts], [p[1] for p in pts]) / 20))[:, None]
    def murcha(s, a, b, vfim=.45):  # a fita perde força: entre a e b a velocidade cai até vfim; depois de b, silêncio
        n = len(s.y); i0, i1 = int(a * SR), int(b * SR); v = np.ones(n); k = np.linspace(0, 1, i1 - i0); v[i0:i1] = 1 - (1 - vfim) * k ** 1.3
        pos = np.cumsum(v); y = np.stack([np.interp(pos, np.arange(n), s.y[:, c]) for c in (0, 1)], 1)
        g = np.ones(n); g[i0:i1] = 1 - .75 * k ** 2; f = int(.12 * SR); g[i1:i1 + f] = np.linspace(.25, 0, f); g[i1 + f:] = 0; s.y = y * g[:, None]
_ir = {}
def sala(x, sec=1.2, wet=.2):       # sala curta e escura (a fala é densa)
    if sec not in _ir:
        r = np.random.default_rng(int(sec * 100)); t = tt(sec)
        h = np.stack([hp(lp(r.standard_normal(len(t)), 2600), 150) * np.exp(-t * 6.0 / sec) for _ in range(2)], 1); _ir[sec] = h / np.sqrt((h ** 2).sum(0))
    h = _ir[sec]; return x + wet * np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)

# ---------------- identidade: bossa PCF (harmonia e melodia de video2/trilha_v2.py, s13) ----------------
BOSSA = [ch('A3 C4 E4 G4 B4'), ch('D3 F#3 A3 C4 E4'), ch('G3 B3 D4 F#4 A4'), ch('C3 E3 G3 B3 D4')]
def bossa(P, a, b, op, bpm=128, mel=(), baixo_f=None, forca=1.0):
    be = 60 / bpm; bar = 0; t0 = a
    while t0 < b - .05:
        c = BOSSA[bar % 4]
        for k in (0, 1.5, 2.5) + ((3.5,) if bar % 2 else ()):
            if t0 + k * be >= b: continue
            for n in c[1:]: P.add(t0 + k * be, {'A': nylon, 'B': orgao, 'C': nylon}[op](n, be * (.8 if op != 'B' else .4)), .3 * forca * (.8 if op == 'B' else 1), .25)
        for k, n in ((0, c[0] - 12), (1.5, c[0] - 12), (2, c[0] - 5), (3.5, c[0] - 5)):
            if t0 + k * be < b: P.add(t0 + k * be, (baixo_el if op == 'C' else baixo)(n if n >= 38 else n + 12, be * .9), .75 * forca)
        for k in range(8):
            if t0 + k * be / 2 >= b: continue
            P.add(t0 + k * be / 2, brilho(.06, 60, 6000, k % 3), (.5 if k % 2 else .8) * forca, -.3)
            if op == 'C': P.add(t0 + k * be / 2, brilho(.04, 90, 7000, 3), .6 * forca * (k in (0, 3, 6)), .4)
        for k in (0, 1.5, 3) if bar % 2 == 0 else (1, 2.5):
            if t0 + k * be < b: P.add(t0 + k * be, madeira(700), .3 * forca, .35)
        if op == 'C':
            P.add(t0 + be, surdo(), .8 * forca); P.add(t0 + 3 * be, surdo(), 1.0 * forca)
        t0 += 4 * be; bar += 1
    for t, n, d in mel: P.add(t, (vibes if op == 'B' else flauta)(n, d), .55 if op == 'B' else .5, -.15)
MEL = [('E5', .5), ('G5', .5), ('A5', 1), ('G5', .5), ('E5', .5), ('D5', 1), ('C5', .5), ('D5', .5), ('E5', 2)]
def cama(P, a, b, notas, g=.3):     # nota presa bem baixa e escura: segura o ambiente entre os toques
    for i, x in enumerate(ch(notas)): P.add(a, arco(x, b - a, 480), g, .5 * (-1) ** i)
def abertura(P, op):
    be = 60 / 128; t = .15 + be * .5; mel = []
    for n, du in MEL:
        if t > P.dur - .3: break
        mel.append((t, m(n), du * be * .95)); t += du * be
    bossa(P, .15, P.dur + .3, op, mel=mel)
def fecho(P, op):
    """a página assina: bossa que abre; melodia só nas pausas da fala; acorde final no meio da tela do clique"""
    L = P.L; fim = L(FALA) + 1.95; be = 60 / 124
    n = 4 * round(((fim - .3) / (4 * be) - 2) / 4) + 2; be = (fim - .3) / (4 * n)          # o último compasso termina no acorde da tela final, vindo do Ré com nona
    mel = []
    for a, notas in ((114.02, 'E5 G5'), (118.56, 'A5 G5 E5'), (120.98, 'D5 E5'), (125.72, 'G5 A5'), (131.86, 'E5 G5 A5 G5 E5 D5')):
        for j, x in enumerate(notas.split()): mel.append((L(a) + j * be / 2, m(x), be * .48))
    mel = [(t, n, d) for t, n, d in mel for _ in (0, 1)]                  # melodia mais presente: só toca onde não há fala
    bossa(P, .3, fim, op, bpm=60 / be, mel=mel)
    # final: a segunda e a quarta resolvem em Sol maior com nona
    P.add(fim, baixo(m('G2'), 1.6), 1.0); P.add(fim, tambor(62, 5, .3), .5)
    inst = {'A': nylon, 'B': vibes, 'C': nylon}[op]
    for j, x in enumerate(ch('G3 B3 D4 F#4 A4 D5')): P.add(fim + j * .035, inst(x, 1.9), .42, .4 * (j / 5 - .5))
    P.curva([(0, -2), (L(118.9), -1), (L(121.4), 0), (L(131.8), 1), (L(132.0), 1), (P.dur + 3, 1)])

# ======================================================= A · CADA PROMESSA NA SUA ÉPOCA
def A_gancho(P):                    # detetive de meia-tigela: contrabaixo andando na ponta do pé, escovinha, clarinete baixo
    be, n = P.grade(100); L = P.L; sw = .64
    anda = ch('G2 D3 Bb2 C3 Eb3 D3 A2 F#2 G2 Bb2 D3 F3 Eb3 C3 D3 D2')
    for k in range(n * 4):
        t = k * be; P.add(t, baixo(anda[k % 16] if anda[k % 16] > 39 else anda[k % 16] + 12, be * .7), .95)
        P.add(t, escova(), .7, .3)
        if k % 2: P.add(t, estalo(k % 3), .5, -.3); P.add(t + sw * be, brilho(.05, 70, 6000, k % 3), .6, .3)
    cama(P, 0, P.dur, 'G2 D3', .14)
    for a, s in ((1.46, 'D4 Bb3 G3'), (5.42, 'Bb3'), (8.42, 'C4 A3 F#3'), (10.80, 'G3 D3'), (12.62, 'D4 Eb4 D4')):     # respostas de deboche nas pausas
        for j, x in enumerate(s.split()): P.add(L(a) + j * .17, clarone(m(x), .15 if j < 2 else .3), .85, -.2)
    P.add(L(15.0), marimba(m('D4')), .6); P.add(L(15.2), marimba(m('F#4')), .6)
def A_volta2(P):                    # sintetizador 1989 eufórico → a fita perde força em "chamada de vídeo" → musiquinha de escritório
    L = P.L; be = 60 / 118; pr = [ch('F2 A3 C4 E4'), ch('G2 B3 D4 G4'), ch('A2 C4 E4 A4'), ch('G2 B3 D4 F4')]; fim = L(26.3)
    for bar in range(int(fim / (4 * be)) + 2):
        c = pr[bar % 4]; t0 = bar * 4 * be
        for k in range(8): P.add(t0 + k * be / 2, synbaixo(c[0] if k % 4 != 3 else c[0] + 12, be * .42), .8)
        for k in (0, 2): P.add(t0 + k * be, bumbo(), .9)
        for k in (1, 3): P.add(t0 + k * be, caixa80(), .8)
        for k in range(16): P.add(t0 + k * be / 4, quad(c[1 + (k * 2) % 3] + (12 if k % 8 == 6 else 0), be * .2, 900), .32, .5 * (-1) ** k)
        for k in (0, 1.5, 3): [P.add(t0 + k * be, metal(x, be * .4, 750), .5, .2) for x in c[1:]]
        for k in range(8): P.add(t0 + k * be / 2, brilho(.04, 90, 7000, k % 3), .7, .3)
    P.murcha(L(25.10), L(26.45), .4)
    # home office: marimbinha de elevador, comportada e meio ridícula
    b2 = 60 / 104; a = L(26.56); cama(P, a - .3, P.dur, 'C3 G3', .10); c2 = [ch('C3 E4 G4'), ch('A2 E4 C4'), ch('D3 F4 A4'), ch('G2 D4 B3')]
    for k in range(int((P.dur - a) / b2) + 1):
        c = c2[(k // 2) % 4]; t = a + k * b2
        P.add(t, baixo(c[0], b2 * .6), .7) if k % 2 == 0 else [P.add(t, marimba(x), .4, .2) for x in c[1:]]
        P.add(t + b2 / 2, brilho(.04, 90, 7000, 1), .4, -.3)
    for j, x in enumerate('G4 E4 C4'.split()): P.add(L(30.70) + j * .11, marimba(m(x)), .6, -.2)
def A_ela(P):                       # violão de nylon a dois; o motivo dela se multiplica nas "oito mil pessoas"; mensagens pingando no grupo
    L = P.L; be, n = P.grade(74); pr = [ch('D3 A3 C#4 F#4'), ch('B2 A3 D4 F#4'), ch('G2 B3 D4 F#4'), ch('A2 G3 C#4 E4')]
    for bar in range(n + 1):
        c = pr[bar % 4]; t0 = bar * 4 * be
        for j, x in enumerate((0, 1, 2, 3, 2, 1, 2, 3)):
            t = t0 + j * be / 2
            if L(48.9) < t < L(50.7) and j % 2: continue        # a multidão some e sobra um violão só
            P.add(t, nylon(c[x], be), .62 if j else .85, .25 * (x / 3 - .5))
        if t0 < L(48): P.add(t0, baixo(c[0] if c[0] > 40 else c[0] + 12, be * 3), .3)
    mot = 'F#4 A4 E4'.split()
    for a in (33.42, 38.94, 42.60): [P.add(L(a) + j * .15, vibes(m(x), .6), .5, .1) for j, x in enumerate(mot)]
    r = np.random.default_rng(8)      # de uma para uma multidão, sempre a mesma frase
    for k in range(34):
        t = L(45.7) + 3.0 * (k / 34) ** .75; [P.add(t + j * .15, vibes(m(x), .5), .10 + .07 * (k / 34), r.uniform(-.9, .9)) for j, x in enumerate(mot)]
    for k in range(9): P.add(L(51.88) + k * .08 + r.uniform(0, .03), kalimba(m(('D5', 'A4', 'F#4', 'E5')[k % 4])), .28 + .03 * k, r.uniform(-.8, .8))
def A_metropolis(P):                # orquestra-máquina de 1927: pistões, tuba, bigorna abafada; sobe até a cobertura e desaba para o porão
    L = P.L; be, n = P.grade(108); sobe = ch('C2 C2 D2 Eb2 F2 G2 Ab2 Bb2'); desce = ch('C3 Bb2 Ab2 G2 F2 Eb2 D2 C2')
    for bar in range(n + 1):
        t0 = bar * 4 * be; alto = t0 < L(64.1); r = sobe[min(bar, 7)] if alto else desce[min(int((t0 - L(64.1)) / (4 * be)) * 2, 7)]
        r = r + 12 if r < 40 else r
        for k in range(8):
            t = t0 + k * be / 2; P.add(t, metal(r + (0, 0, 7, 0, 3, 0, 7, 0)[k], be * .3, 700 if alto else 420), .75 if k % 2 == 0 else .5, -.2)
        for k in range(4):
            P.add(t0 + k * be, tambor(58, 8, .4, .3), .9 if k in (0, 2) else .4); P.add(t0 + (k + .5) * be, pistao(.26), .8, .4)
        P.add(t0 + 3 * be, ferro(196, 9), .6, .35); P.add(t0 + be, ferro(165, 11), .35, .35)
        P.add(t0, tuba(r - 12 if r - 12 >= 31 else r, be * 1.6), .8)
        if alto and t0 > L(58.6): [P.add(t0, metal(r + x, be * 1.8, 900), .5, .3 * (-1) ** i) for i, x in enumerate((12, 15, 19))]
    for a, s in ((56.32, 'C4 Eb4 G4'), (60.42, 'Eb4 G4 C5'), (62.64, 'G4 C5 Eb5')): [P.add(L(a) + j * .12, metal(m(x), .2 if j < 2 else .4, 1000), .7, -.3) for j, x in enumerate(s.split())]
    for j, x in enumerate('G2 F#2 F2 C2'.split()): P.add(L(73.18) + j * .11, tuba(m(x), .12 if j < 3 else .35), 1.1)
def A_macacos(P):                   # percussão tribal seca, madeira grave dissonante; vira feira na "banana"; quebra no troco
    L = P.L; be = 60 / 132; pad_ = (1, 0, 0, .7, 0, .5, 1, 0, .4, 0, .8, .5); alt = (82, 0, 0, 122, 0, 146, 82, 0, 122, 0, 98, 146)
    a1, a2, a3 = L(86.40), L(89.0), L(91.9); cama(P, 0, a1, 'E3 F3', .15)
    for k in range(int(a1 / (be / 3 * 1.5)) + 1):
        t = k * be / 2; j = k % 12
        if t >= a1: break
        if pad_[j]: P.add(t, tambor(alt[j], 13, .35, .45), pad_[j] * 1.1, .4 * ((j % 3) - 1))
        if k % 3 == 0: P.add(t, brilho(.05, 70, 6000, k % 4), .5, .5)
        if j in (0, 5, 8): P.add(t, marimba(m({0: 'E3', 5: 'F3', 8: 'Bb2'}[j])), .75, -.3)
        if j == 0 and (k // 12) % 2: P.add(t, tuba(m('E2'), .5), .6)
    for k in range(18): P.add(L(84.9) + 1.15 * (k / 18) ** .8, tambor(98 + 2 * k, 15, .3, .4), .25 + .035 * k)      # alguém chega perto do botão
    P.add(L(86.22), tambor(48, 4, 1, .5), 1.3)
    b2 = .27                                                                                                       # planeta na feira: calipso torto
    for k in range(int((a2 - a1) / b2)):
        t = a1 + k * b2; P.add(t, marimba(m('C4 E4 G4 E4 F4 A4 G4 D4 B3 C4'.split()[k % 10])), .6, .2)
        if k % 2 == 0: P.add(t, baixo(m('C3 G2 F2 G2 C3'.split()[(k // 2) % 5]), .25), .7)
        P.add(t, brilho(.04, 80, 7000, k % 2), .6, -.4)
    for k in range(int((a3 - a2) / (be * 1.5)) + 1): P.add(a2 + k * be * 1.5, tambor(82 if k % 2 == 0 else 122, 13, .35, .45), .95); P.add(a2 + (k + .5) * be * 1.5, madeira(520, 40), .5, .4)
    P.add(a2 - .2, clarone(m('E3'), 4.3), .5, -.3); P.add(a2 - .2, tuba(m('E2'), 4.3), .5)
    for j, x in enumerate(('E3', 'E3', 'C3')): P.add(L(92.68) + (0, .15, .34)[j], marimba(m(x)), .9); P.add(L(92.68) + (0, .15, .34)[j], tambor(82, 13), .7)
def tique(P, a, b, passo, f=(760, 600), g=.6, ini=0):
    k = ini; t = a
    while t < b - .02: P.add(t, madeira(f[k % 2], 60), g, .15 * (-1) ** k); P.add(t, brilho(.02, 200, 6500, 5), g * .5, .15 * (-1) ** k); k += 1; t += passo
def A_cofre(P):                     # relógio de cofre, contrabaixo com arco no grave, taças; no pedreiro volta o contrabaixo do cobrador
    L = P.L; b = .625; ped = L(108.35); cama(P, ped, P.dur, 'G2 D3', 0.2); tique(P, .1, P.dur, b)
    for k, (x, y) in enumerate((('D2', 'A2'), ('D2', 'Bb2'), ('Eb2', 'Bb2'), ('D2', 'A2'))):
        t = k * 4.0
        if t < ped: P.add(t, arco(m(x) + 12, min(4.6, ped - t + .8)), .8, -.3); P.add(t, arco(m(y), min(4.6, ped - t + .8)), .6, .3)
    for a, x in ((1.0, 'D4'), (3.6, 'F4'), (8.5, 'Eb4'), (11.2, 'A3')): P.add(a, vidro(m(x), 3.0), .55, .4)
    P.add(0, gongo(), 1.0); P.add(L(104.50), gongo(3.5), .8)
    for j, (a, x) in enumerate(((108.38, 'G2'), (108.90, 'Bb2'), (109.40, 'D3'), (109.78, 'C#3'), (110.00, 'D3'), (111.45, 'A2'), (112.05, 'D3'))): P.add(L(a), baixo(m(x), .4), 1.0)
def conta(P, op):
    """2,5 s de lápis no papel: o relógio dobra, o motivo do cobrador sobe por degraus e abre no acorde do fecho"""
    d = P.dur_util; b = d / 14
    for k in range(14):
        t = .3 + k * b; g = .5 + .5 * k / 13
        n = ch('G2 D3 G3 Bb3 G2 D3 A3 C4 E3 B3 D4 E4 G#4 B4')[k]     # termina em Mi com sétima, que resolve no Lá menor da bossa
        if op == 'A':
            P.add(t, madeira((760, 600)[k % 2], 60), .7); P.add(t, baixo(n if k % 4 == 0 or n < 55 else n - 12, b * .8), .9 * g); P.add(t, marimba(n + 12 if n < 58 else n), .75 * g, .2)
            if k >= 8: P.add(t, brilho(.05, 70, 6000, k % 3), g, -.3)
        elif op == 'B':
            P.add(t, tambor(300, 22, .1, .2), .5); P.add(t + b / 2, brilho(.03, 110, 7000, 1), .7, .3); P.add(t, orgao(n if n >= 50 else n + 12, b * .5), .8 * g); P.add(t, vibes(n + 12 if n < 58 else n, .3), .6 * g, -.3)
            if k % 2 == 0: P.add(t, baixo(m('G2') if k < 8 else m('D3'), b * 1.5), .8)
        else:
            P.add(t, madeira(900 if k % 2 else 640, 70), .5); P.add(t + b / 2, brilho(.03, 110, 6500, 2), .8, .3)
            P.add(t, baixo_el(n if n < 52 else n - 12, b * .8), .9 * g); P.add(t, tambor((98, 122, 146, 122)[k % 4], 14, .3, .4), .8 * g, .3 * (-1) ** k)
            if k >= 8: P.add(t, palma(k % 2), .6 * g, -.2)
    P.add(.3 + 14 * b - .02, tambor(60, 5, .5), .9)
def A_conta(P): conta(P, 'A')

# ======================================================= B · MÚSICA DE ESPERA (motivo do cobrador: 5–3–4–2–1 com a última nota atrasada)
def motivo(P, t, inst, notas, passo, g, pan=0.0):
    for j, x in enumerate(notas):
        if x is not None: P.add(t + (0, 1, 1.5, 2.5, 4)[j % 5] * passo + (j // 5) * 6 * passo, inst(x, passo * .9), g, pan)
MOT_m = ch('D4 Bb3 C4 A3 G3'); MOT_M = ch('D4 B3 C4 A3 G3')
def caixinha(P, a, b, be, g=1.0):   # bateria eletrônica de órgão, chá-chá-chá
    t, k = a, 0
    while t < b:
        j = k % 8; P.add(t, brilho(.03, 110, 7000, k % 2), g * (.8 if j % 2 == 0 else .45), .3)
        if j in (0, 5): P.add(t, tambor(70, 14, .5, .2), g * .8)
        if j in (2, 6, 7): P.add(t, tambor(310 if j != 7 else 390, 24, .1, .2), g * .5, -.3)
        if j == 4: P.add(t, madeira(780, 55), g * .4, .3)
        t += be / 2; k += 1
def B_gancho(P):                    # "sua ligação é muito importante para nós"
    L = P.L; be, n = P.grade(112); caixinha(P, 0, P.dur, be); cama(P, 0, P.dur, 'G2 D3', .14); h = [ch('G2 Bb3 D4'), ch('C3 Eb4 G3'), ch('D3 F#3 C4'), ch('G2 Bb3 D4')]
    for bar in range(n + 1):
        c = h[bar % 4]; t0 = bar * 4 * be; P.add(t0, baixo(c[0], be), .9); P.add(t0 + 2 * be, baixo(c[0] + 7 if c[0] < 48 else c[0] - 5, be), .7); P.add(t0 + 3.5 * be, baixo(c[0], be * .4), .6)
        for k in (1, 2.5, 3): [P.add(t0 + k * be, orgao(x, be * .25), .42, .25) for x in c[1:]]
    for a in (1.45, 8.42, 12.62): motivo(P, L(a), orgao, MOT_m, .16, .75, -.25)
    for a in (5.40, 10.82): P.add(L(a), vibes(m('F#4')), .4, .4); P.add(L(a) + .18, vibes(m('G4')), .4, .4)
def B_volta2(P):                    # o motivo vira fliperama; "chamada de vídeo" devolve a pessoa para a espera
    L = P.L; be = 60 / 126; corte = L(25.26); h = [ch('G2 B3 D4'), ch('E3 G3 B3'), ch('C3 E4 G3'), ch('D3 F#3 A3')]
    t0, bar = 0, 0
    while t0 < corte:
        c = h[bar % 4]
        for k in range(8):
            t = t0 + k * be / 2
            if t >= corte - .05: break
            P.add(t, quad(c[0] + (12 if k % 2 else 0), be * .4, 600), 1.0); P.add(t, quad(c[1 + k % 2] + 12 * (k % 4 == 3), be * .22, 900), .55, .4 * (-1) ** k)
            if k in (0, 4): P.add(t, bumbo(), .9)
            if k in (2, 6): P.add(t, caixa80(), .6)
            P.add(t, brilho(.03, 110, 7000, k % 2), .6, .3)
        if bar % 2 == 0: motivo(P, t0, lambda x, d: quad(x, d, 1300), MOT_M, be * .8, .6, -.3)
        t0 += 4 * be; bar += 1
    for j in range(5): P.add(corte + j * .10, quad(m('D4') - 3 * j, .10, 900), .8)            # fim de jogo
    [P.add(L(25.70), orgao(x, .8), .3) for x in ch('G3 B3 D4')]            # a linha cai na espera
    b2 = 60 / 100; a = L(26.5); caixinha(P, a, P.dur, b2, .9); h2 = [ch('G2 B3 D4'), ch('C3 E4 G3')]
    for k in range(6):
        c = h2[k % 2]; P.add(a + k * 2 * b2, baixo(c[0], b2), .8); [P.add(a + k * 2 * b2 + b2, orgao(x, b2 * .5), .5, .25) for x in c[1:]]
    motivo(P, L(28.2), orgao, MOT_M, .3, .5, -.25)
def B_ela(P):                       # valsa de salão com teremim sussurrando; o motivo entra em cânone até virar multidão
    L = P.L; be, n = P.grade(96, 3); h = [ch('G2 B3 D4 F#4'), ch('E3 G3 B3 D4'), ch('A2 C4 E4 G4'), ch('D3 F#3 C4 E4')]
    for bar in range(n + 1):
        c = h[(bar // 2) % 4]; t0 = bar * 3 * be; P.add(t0, baixo(c[0], be * 1.6), .8)
        for k in ((1,) if L(48.85) < t0 < L(50.6) else (1, 2)): [P.add(t0 + k * be, vibes(x, .5), .28, .3 * (i - 1)) for i, x in enumerate(c[1:])]
        P.add(t0 + 2 * be, escova(.3), .5, -.3)
    P.add(L(33.0), teremim(ch('D4 F#4 E4'), .42), .5, -.2); P.add(L(38.7), teremim(ch('E4 G4 F#4'), .3), .5, -.2); P.add(L(42.4), teremim(ch('F#4 E4 D4'), .3), .5, -.2)
    r = np.random.default_rng(9)
    for k in range(12): motivo(P, L(45.6) + .27 * k, orgao if k % 2 else vibes, [x + 12 * (k % 3 == 2) for x in MOT_M], .2, .16 + .012 * k, r.uniform(-.9, .9))
    for k in range(5): P.add(L(51.90) + (0, .13, .24, .42, .55)[k], orgao(m(('D4', 'G4', 'B3', 'D4', 'G4')[k]), .09), .6, r.uniform(-.8, .8))
def B_metropolis(P):                # realejo-usina: o motivo de cabeça para baixo tocado por uma máquina; metade da velocidade no porão
    L = P.L; be, n = P.grade(100); ba = L(65.4); h = [ch('C3 Eb3 G3'), ch('Ab2 C3 Eb3'), ch('F2 C3 Ab3'), ch('G2 B2 F3')]
    inv = ch('G3 Bb3 Ab3 C4 D4')
    for bar in range(n + 1):
        c = h[bar % 4]; t0 = bar * 4 * be; em = t0 >= ba - .1
        P.add(t0, tuba(c[0] if c[0] < 46 else c[0] - 12 + 12 * (c[0] < 48), be * .8), 1.0); P.add(t0 + 2 * be, tuba(c[0] - 5 if c[0] > 43 else c[0] + 7, be * .8), .8)
        for k in (range(8) if not em else range(0, 8, 2)):
            t = t0 + k * be / 2; P.add(t, orgao(c[1 + k % 2] + (12 if not em else 0), be * .3, 7.5), .55 if not em else .5, .3 * (-1) ** k); P.add(t, pistao(.2 if not em else .4), .7, .5)
        for k in (0, 2): P.add(t0 + k * be, tambor(60, 9, .4, .4), .9)
        P.add(t0 + 3 * be, ferro(220, 10), .45, .4)
        if bar % 2 == 0: motivo(P, t0, lambda x, d: orgao(x, d, 7.5), [x if not em else x - 12 for x in inv], be * .7, .6, -.3)
    for a in (56.33, 62.65, 73.18): P.add(L(a), ferro(294, 7), .6, .3); P.add(L(a) + .2, ferro(392, 7), .6, .3)
def B_macacos(P):                   # exótica de salão dos anos 60: bongô, marimba e órgão em falsa calma
    L = P.L; be = 60 / 104; h = [ch('E2 G3 Bb3'), ch('F2 A3 B3')]; a1, a2, a3 = L(86.30), L(89.0), L(91.95); t0, bar = 0, 0
    bongo = ((0, 210), (.75, 280), (1, 210), (1.5, 280), (2, 160), (2.75, 280), (3, 210), (3.5, 210))
    while t0 < a3:
        c = h[(bar // 1) % 2]; feira = a1 <= t0 < a2
        for k, f in bongo:
            t = t0 + k * be
            if t < a3 and not (a2 < t and k % 1): P.add(t, tambor(f, 18, .15, .35), .7, .3 if f > 200 else -.3)
        if t0 < a1 - .3:
            P.add(t0, baixo(c[0] + 12, be), .8); P.add(t0 + 1.5 * be, baixo(c[0] + 19, be * .6), .6); [P.add(t0 + 2.5 * be, orgao(x, be * 1.2, 4), .4, .3) for x in c[1:]]
            motivo(P, t0 + (bar % 2) * be, marimba, ch('Bb3 G3 A3 F3 E3'), be * .5, .75, -.3)
        t0 += 4 * be; bar += 1
    for k in range(int((a2 - a1) / .29)): P.add(a1 + k * .29, orgao(ch('G3 B3 D4 B3 C4 E4 D4 A3')[k % 8], .14), .6, .2); (k % 2 == 0) and P.add(a1 + k * .29, baixo(ch('G2 D3 C3 D3')[(k // 2) % 4], .22), .8)
    P.add(L(84.9), teremim(ch('E3 F3 G3 A3 Bb3 B3 C4 C#4'), .165), .8); P.add(L(86.22), tambor(48, 4, 1, .5), 1.2)
    for k in range(4): P.add(a2 + k * .68, baixo(m('E2') + 12, .3), .8)
    P.add(a2 - .2, orgao(m('E3'), 4.3, 3.5), .4, -.3); P.add(a2 - .2, orgao(m('Bb3'), 4.3, 3.7), .25, .3)
    P.add(L(92.68), orgao(m('D4'), .1), .8); P.add(L(92.82), orgao(m('D4'), .1), .8); P.add(L(92.99), orgao(m('G3'), .3), .8); P.add(L(92.99), baixo(m('G2'), .5), .9)
def B_cofre(P):                     # a espera de cem anos: a caixinha de ritmo quase parando, motivo esticado em vibrafone
    L = P.L; tique(P, .1, P.dur, .75, (700, 540), .55); ped = L(108.35); cama(P, ped, P.dur, 'G2 D3', 0.16)
    for k, t in enumerate(np.arange(0, ped - 1, 3.0)):
        x = ch('G2 Eb3 C3 D3 G2')[k % 5]; P.add(t, baixo(x, 2.6), .9); P.add(t, orgao(x + 12, 2.7, 3.0), .28, -.3); P.add(t, orgao(x + 19 - (k % 5 == 1), 2.7, 3.2), .22, .3)
        P.add(t + .75, tambor(70, 10, .5, .2), .5)
    for j, t in enumerate(np.arange(1.5, ped - 1.5, 2.25)): P.add(t, vibes(MOT_m[j % 5], 2.0), .5, .3 * (-1) ** j)
    P.add(L(104.50), teremim(ch('D4 Eb4 D4'), .3), .45)
    for a, x in ((108.38, 'G2'), (108.95, 'D3'), (109.45, 'G2')): P.add(L(a), baixo(m(x), .5), .9)
    motivo(P, L(109.76), orgao, MOT_m, .11, .75, -.2); P.add(L(111.5), baixo(m('D3'), .4), .8)
def B_conta(P): conta(P, 'B')

# ======================================================= C · BATUCADA DO COBRADOR (percussão brasileira + baixo elétrico)
def levada(P, a, b, be, mapa, g=1.0):
    """mapa: {nome: (16 forças, função(k), pan)} em semicolcheias"""
    k = 0; t = a
    while t < b - .02:
        for v, fn, pan in mapa:
            if v[k % len(v)]: P.add(t, fn(k), v[k % len(v)] * g, pan)
        k += 1; t = a + k * be / 4
def V(s): return [int(c) / 9 if c != '.' else 0 for c in s]
def linha(P, a, b, be, notas, g=1.0):   # baixo: [(tempo em batidas dentro de 2 compassos, nota, duração)]
    t0 = a
    while t0 < b:
        for k, x, d in notas:
            if t0 + k * be < b: P.add(t0 + k * be, baixo_el(m(x), d * be), g)
        t0 += 8 * be
panda = (V('9.4.6.4.9.4.6.47'), lambda k: brilho(.05, 75, 6200, k % 4), .35)
def C_gancho(P):                    # estalo, baixo manhoso e cuíca respondendo no lugar do telefone
    L = P.L; be, n = P.grade(96)
    levada(P, 0, P.dur, be, [panda, (V('....8.......8...'), lambda k: estalo(k % 3), -.25), (V('9.........7.....'), lambda k: surdo(), 0), (V('..5..5....5..4..'), lambda k: madeira(640, 70), .4)], .8)
    cama(P, 0, P.dur, 'G2 D3', .2)
    linha(P, 0, P.dur, be, [(0, 'G2', .6), (.75, 'Bb2', .3), (1.5, 'C3', .4), (2.5, 'D3', .4), (3.5, 'F2', .4), (4, 'G2', .8), (5.5, 'D3', .3), (6, 'C3', .4), (6.75, 'Bb2', .4), (7.5, 'F#2', .4)], .95)
    for a in (1.46, 8.42, 12.62): P.add(L(a), cuica(330, 520), .55, -.2); P.add(L(a) + .24, cuica(520, 300, .3), .55, -.2)
    P.add(L(5.42), cuica(300, 420, .14), .6); P.add(L(10.82), cuica(420, 280, .25), .7)
def C_volta2(P):                    # batida eletrônica de baile; as peças vão desligando até sobrar um tec-tec de escritório
    L = P.L; be = 60 / 124; fim = P.dur
    levada(P, 0, L(25.6), be, [(V('9.....9...9.....'), lambda k: bumbo(), 0), (V('....9..5....9...'), lambda k: caixa80(), 0), (V('..7..7.7..7..7.7'), lambda k: tambor(240 if k % 3 else 320, 20, .2, .3), .35), (V('9.9.9.9.9.9.9.99'), lambda k: brilho(.03, 110, 7200, k % 3), -.3)], .9)
    linha(P, 0, L(25.5), be, [(0, 'A2', .4), (.75, 'A2', .3), (1.5, 'C3', .3), (2.5, 'D3', .4), (3.5, 'E3', .3), (4, 'A2', .4), (4.75, 'G2', .3), (5.5, 'A2', .4), (6.5, 'E3', .4), (7.25, 'D3', .3)], 1.0)
    for k in range(int(L(25.3) / (4 * be)) + 1): [P.add(k * 4 * be + z * be, metal(x, .16, 800), .45, .25) for z in (0, 1.5) for x in ch('A3 C4 E4')]
    levada(P, L(25.6), L(28.2), be * 1.08, [(V('9.......9.......'), lambda k: bumbo(), 0), (V('..6...6...6...6.'), lambda k: brilho(.03, 110, 7200, 1), -.3)], .8)
    cama(P, L(25.3), fim, 'A2 E3', .25)
    for k in range(3): P.add(L(25.27) + k * .14, baixo_el(m(('E3', 'D3', 'A2')[k]), .25), .9)
    levada(P, L(27.0), fim, .52, [(V('8..76.5.8.7..65.'), lambda k: madeira((900, 760, 820)[k % 3], 95), .3), (V('9...............'), lambda k: tambor(75, 12, .3), 0)], .8)  # dedos no teclado
    for a, x in ((28.2, 'A2'), (29.3, 'A2'), (30.4, 'G2')): P.add(L(a), baixo_el(m(x), .7), .8)
def C_ela(P):                       # ijexá macio com kalimba e surdo de coração; a kalimba vira enxame; palmas no grupo
    L = P.L; be, n = P.grade(80); ks = ch('D4 F#4 A4 E4 F#4 B3 D4 A3')
    levada(P, 0, P.dur, be, [(V('7..4....7..4....'), lambda k: tambor(62, 8, .2, .15), 0), (V('5...3...5...3.3.'), lambda k: brilho(.08, 45, 6500, k % 3), .3), (V('..4...4..4..4...'), lambda k: ferro(330, 14), -.4)], .8)
    linha(P, 0, P.dur, be, [(0, 'D3', 1.6), (2.5, 'A2', 1), (4, 'G2', 1.6), (6.5, 'A2', 1)], .8); cama(P, 0, P.dur, 'D3 A3', .12)
    k = 0
    while k * be / 2 < P.dur:
        if k % 8 in (0, 1, 3, 4, 6): P.add(k * be / 2, kalimba(ks[(k * 3) % 8]), .5, .3)
        k += 1
    r = np.random.default_rng(10)
    for k in range(70): P.add(L(45.7) + 3.1 * (k / 70) ** .7, kalimba(ks[k % 8] + 12 * (k % 5 == 4)), .12 + .16 * k / 70, r.uniform(-.9, .9))
    for k in range(4): P.add(L(51.90) + (0, .18, .36, .46)[k], palma(k % 2), .7, r.uniform(-.6, .6)); P.add(L(51.90) + (0, .18, .36, .46)[k], tambor(146, 14), .6)
def C_metropolis(P):                # bate-estaca: surdo, caixa de guerra, ferro; o baixo sobe os andares e despenca
    L = P.L; be, n = P.grade(92); alto = L(64.2); sob = ch('C2 Eb2 F2 G2 Ab2 Bb2 C3 D3'); desc = ch('C3 Ab2 F2 Eb2 D2 C2')
    levada(P, 0, alto, be, [(V('9...7...9...7...'), lambda k: surdo(), 0), (V('..3...35..3.3.35'), lambda k: tambor(175, 26, .1, .45), .3), (V('....8.......8..5'), lambda k: ferro(185, 9), -.35), (V('9...5...9...5...'), lambda k: brilho(.09, 40, 6500, k % 3), .4)], .85)
    levada(P, alto, P.dur, be, [(V('9.......7.......'), lambda k: surdo(), 0), (V('..........3...35'), lambda k: tambor(140, 20, .1, .7), .3), (V('....7.......7...'), lambda k: ferro(147, 8), -.35), (V('5...3...5...3...'), lambda k: brilho(.09, 40, 6500, k % 3), .4)], .9)
    k = 0
    while k * 2 * be < P.dur:
        t = k * 2 * be; r = sob[min(k // 1, 7)] if t < alto - .1 else desc[min(int((t - alto) / (2 * be)), 5)]; r += 12 if r < 38 else 0
        P.add(t, baixo_el(r, be * .8), 1.0); P.add(t + be, baixo_el(r, be * .35), .8); P.add(t + 1.5 * be, baixo_el(r + 7, be * .35), .8); k += 1
    for a in (56.32, 62.64): [P.add(L(a) + j * .1, tambor(f, 14, .3, .5), .9, .3 * (j - 1)) for j, f in enumerate((98, 122, 160))]
    P.add(L(73.18), surdo(), 1.1); P.add(L(73.18) + .2, ferro(147, 6), .7)
def C_macacos(P):                   # atabaque e berimbau grave; ameaça que vira pagode de feira e fecha no troco
    L = P.L; be = 60 / 112; a1, a2, a3 = L(86.35), L(89.0), L(91.95)
    levada(P, 0, a1, be, [(V('9..6..7.9..6.57.'), lambda k: tambor((92, 128, 164)[k % 3], 11, .35, .5), .25), (V('8...............'), lambda k: tambor(55, 6, .5), 0), (V('..5.5...5.5.5...'), lambda k: ferro(262, 13), -.4), (V('4.4.4.4.4.4.4.4.'), lambda k: brilho(.05, 80, 6500, k % 3), .4)], .9)
    k = 0
    while k * be < a1:
        P.add(k * be, metal(m('E3') if k % 4 < 2 else m('F3'), .22, 650), .6 if k % 4 != 3 else 0, -.2); k += 1     # berimbau: duas notas vizinhas
    for k in range(16): P.add(L(84.9) + 1.2 * (k / 16) ** .8, tambor(110 + 4 * k, 15, .3, .4), .3 + .04 * k)
    P.add(L(86.22), tambor(48, 4, 1, .5), 1.2)
    b2 = 60 / 104; levada(P, a1, a2, b2, [panda, (V('....8.......9...'), lambda k: surdo(), 0), (V('7..7..7...7.7...'), lambda k: madeira(720, 60), .3)], .85)
    linha(P, a1, a2, b2, [(0, 'C3', .4), (.75, 'G2', .4), (1.5, 'A2', .4), (2.5, 'G2', .4), (3.5, 'C3', .4)], .9)
    levada(P, a2, a3, be, [(V('9.....7.........'), lambda k: tambor(92, 11, .35, .5), .2), (V('....4.......4...'), lambda k: brilho(.05, 80, 6500, 1), .4)], .9)
    P.add(a2 - .2, metal(m('E3'), 4.3, 700), .7, -.2); P.add(a2 - .2, metal(m('B2'), 4.3, 700), .6, .2)
    for j, z in enumerate((0, .15, .34)): P.add(L(92.68) + z, tambor((164, 164, 92)[j], 12, .3, .5), 1.0); P.add(L(92.68) + z, ferro((330, 330, 262)[j], 9), .4, .3)
def C_cofre(P):                     # caixinha de fósforo no lugar do relógio, surdo longe, baixo com arco
    L = P.L; be = .72; ped = L(108.35); cama(P, ped, P.dur, 'G2 D3', 0.2)
    levada(P, .1, P.dur, be, [(V('8...5...7...5..4'), lambda k: madeira((620, 740)[(k // 4) % 2], 75), .2), (V('5...3...5...3..3'), lambda k: brilho(.03, 110, 6500, 5), .2)], .85)
    levada(P, 0, ped, be, [(V('8...............'), lambda k: tambor(58, 4, .2, .15), 0), (V('........5.......'), lambda k: ferro(131, 5), -.4)], .9)
    for k, x in enumerate('D2 Eb2 D2 C2'.split()):
        t = k * 4.0
        if t < ped: P.add(t, arco(m(x) + 12, min(4.6, ped - t + .8), 380), .8, -.2); P.add(t, arco(m(x) + 19, min(4.6, ped - t + .8), 500), .45, .3)
    for a, x in ((108.38, 'G2'), (108.92, 'Bb2'), (109.42, 'C3'), (111.5, 'D3')): P.add(L(a), baixo_el(m(x), .4), .9)
    P.add(L(109.76), cuica(330, 520), .5, -.2); P.add(L(109.98), cuica(520, 290, .34), .5, -.2)
def C_conta(P): conta(P, 'C')

SECO = {'volta2': .10, 'macacos': .08, 'gancho': .14, 'conta': .14, 'metropolis': .22, 'cofre': .4, 'ela': .22, 'abertura': .15, 'fecho': .15}
def proposta(op):
    out = np.zeros((int((FIM + 4) * SR), 2)); g = globals()
    for i, (t0, nome) in enumerate(VIR):
        t1 = VIR[i + 1][0] if i + 1 < len(VIR) else FIM
        ini = max(0, t0 - FX / 2); fim = t1 + (FX / 2 if i + 1 < len(VIR) else 0)
        P = Pista(nome, ini, fim - ini)
        if nome in ('abertura', 'fecho'): g[nome](P, op)
        else: g[f'{op}_{nome}'](P)
        y = hp(sala(P.y, 2.2 if nome == 'cofre' else 1.0, SECO[nome] if op != 'C' else SECO[nome] * .8).T, 38).T
        n = int((fim - ini) * SR); y = y[:n]; e = np.ones(n); f = int(FX * SR); cv = np.linspace(0, np.pi / 2, f)
        if i: e[:f] = np.sin(cv)
        if i + 1 < len(VIR): e[-f:] *= np.cos(cv)            # fusão de potência constante
        i0 = int(ini * SR); out[i0:i0 + n] += y * e[:, None] / (nivel(y) + 1e-9) * .08
    out = out[:int(FIM * SR)]; k = int(1.2 * SR); out[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** 1.2)[:, None]
    return out / np.abs(out).max() * .89
def nivel(y): return np.sqrt(np.mean(hp(y.mean(1), 200) ** 2))   # nível acima de 200 Hz, o que o celular toca
if __name__ == '__main__':
    import time; t = time.time(); op, dst = sys.argv[1], sys.argv[2]
    y = proposta(op); sf.write(dst, y.astype(np.float32), SR, subtype='PCM_24'); print(op, dst, f'{len(y) / SR:.2f} s · {time.time() - t:.0f} s de cálculo')
