# Vídeo 8 · a trilha da temática auditiva (Agente 09, 26/12/2026). Instrumentos gravados de verdade: VSCO 2 Community Edition (CC0, sem crédito obrigatório).
# TEMA  "Uma nota só": o vídeo inteiro corre em cima de um ré que não para. No mundo cinza todos os instrumentos só podem dizer esse ré;
#       a cor é o que acontece quando alguém toca outra nota sem precisar (o fá sustenido da trompa é o carro amarelo).
# ALT1  "O riso é a partitura": trompete, trombone e tuba; em público tocam certinho, sozinhos riem.                      (amostra)
# ALT2  "O enfeite": a mesma frase em osso e enfeitada; cinza = só as notas necessárias, cor = trinados e bordaduras.     (amostra)
# uso: python3 trilha_tema.py tema|alt1|alt2|tudo      saídas em /home/claude/v8/tema/      tempos no código = tempo do VÍDEO
import sys, os, re, json, subprocess, glob, numpy as np, soundfile as sf
from functools import lru_cache
from scipy.ndimage import map_coordinates, uniform_filter1d, minimum_filter1d, maximum_filter1d
from scipy.signal import fftconvolve, butter, sosfilt, stft, istft
AQ = os.path.dirname(os.path.abspath(__file__)); BIB = '/home/claude/v8/inst/vsco/'; SAI = '/home/claude/v8/tema/'; SR = 48000
FIM = 137.575 + 2.4 + .05 + 3.45; N = int(FIM * SR)
VIR = [(0., 'gancho'), (14.62, 'abertura'), (17.15, 'cor'), (38.75, 'vingadores'), (46.9, 'olhe'), (55.6, 'sintese'), (70.05, 'gala'), (87.8, 'amarelo'), (97.0, 'filme'), (121.0, 'fecho')]
SEMI = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def m(s):
    if not isinstance(s, str): return s
    q = re.match(r'([A-G])([#b]?)(-?\d)', s); return SEMI[q[1]] + {'#': 1, 'b': -1, '': 0}[q[2]] + 12 * (int(q[3]) + 1)
def filt(x, f, tipo, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output='sos'), x, axis=0)

# ------------------------------------------------------------------ amostras: nota-raiz conferida por análise, nome do arquivo só como pista
def f0(x, sr, nominal=None):
    """autocorrelação sem viés; perto da nota nominal (se dada) para não errar a oitava"""
    n = int(.35 * sr); x = np.pad(x, (0, max(0, n - len(x))))[:n]; w = np.hanning(n)
    ac = lambda v: np.fft.irfft(np.abs(np.fft.rfft(v, 4 * n)) ** 2)
    r = ac(x * w); q = ac(w); k0, k1 = int(sr / 4500), int(sr / 28); r = r[:k1 + 2] / (r[0] + 1e-15) / (q[:k1 + 2] / q[0] + 1e-9)
    if nominal is not None: h = 440 * 2 ** ((nominal - 69) / 12); k0, k1 = int(sr / h / 2 ** (1.6 / 12)), int(sr / h * 2 ** (1.6 / 12)) + 1
    k0 = max(2, k0); k = k0 + int(np.argmax(r[k0:k1 + 1])); d = .5 * (r[k - 1] - r[k + 1]) / (r[k - 1] - 2 * r[k] + r[k + 1] + 1e-15); d = float(np.clip(d, -.5, .5))
    return 69 + 12 * np.log2(sr / (k + d) / 440), float(r[k])
def f_pico(x, sr, nominal):                                    # teclas de metal: parcial mais forte perto da nota nominal
    n = 1 << 17; X = np.abs(np.fft.rfft(x[:n] * np.hanning(min(n, len(x))) if len(x) >= n else x * np.hanning(len(x)), n)); f = np.fft.rfftfreq(n, 1 / sr); h = 440 * 2 ** ((nominal - 69) / 12)
    s = (f > h * .9) & (f < h * 1.11); return 69 + 12 * np.log2(f[s][X[s].argmax()] / 440), 1.
@lru_cache(None)
def bruto(p):
    y, sr = sf.read(BIB + p, dtype='float32'); return (y if y.ndim > 1 else np.stack([y, y], 1)), sr
CACHE = SAI + 'q/raizes.json'; RAIZ = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
INST = dict(   # pasta, camadas em ordem de força, tipo ('p' percutido, 's' sustentado), oitavas do nome até a nota real
    baixo=('Strings/Solo Contrabass/Pizz', 'v1 v3', 'p', 12), baixo_arco=('Strings/Solo Contrabass/SusVib', 'v1 v3', 's', 12), baixo_trem=('Strings/Solo Contrabass/Trem', 'v1 v2', 's', 12),
    cello=('Strings/Cello Section/susvib', 'v1 v3', 's', 12), cello_pizz=('Strings/Cello Section/pizzT', 'v1 v2', 'p', 12), cello_spic=('Strings/Cello Section/spic', 'v1 v2', 'p', 12), cello_trem=('Strings/Cello Section/trem', 'v1 v2', 's', 12),
    viola=('Strings/Viola Section/susvib', 'v1 v2', 's', 12), viola_pizz=('Strings/Viola Section/pizz', 'v1 v2', 'p', 12), viola_spic=('Strings/Viola Section/spic', 'v1 v2', 'p', 12),
    violino=('Strings/Violin Section/susVib', 'v1 v2', 's', 12), violino_pizz=('Strings/Violin Section/Pizz', 'v1 v2', 'p', 12), harpa=('Strings/Harp', '', 'p', 0),
    clar=('Woodwinds/Clarinet/susLong', 'v1 v2 v3', 's', 12), clar_st=('Woodwinds/Clarinet/stac', 'v1 v2 v3', 'p', 12), flauta=('Woodwinds/Flute/susvib', '', 's', 12), flauta_st=('Woodwinds/Flute/stac', 'v1 v2 v3', 'p', 12),
    pic_st=('Woodwinds/Piccolo/Stac', '', 'p', 12), fag=('Woodwinds/Bassoon/vib', 'v1 v2', 's', 12), fag_st=('Woodwinds/Bassoon/stac', 'v1 v2', 'p', 12),
    trp_st=('Brass/Trumpet/stac', 'v1 v2 v3', 'p', 12), trp_surd=('Brass/Trumpet/straightM-sus', 'v1 v3', 's', 12), tuba=('Brass/Tuba/stac', 'v1 v2', 'p', 12), trb_st=('Brass/Tenor Trombone/stac', 'v1 v2 v3', 'p', 12), trb=('Brass/Tenor Trombone/sus', 'v1 v2 v3', 's', 12),
    oboe=('Woodwinds/Oboe/Vib', '', 's', 12), oboe_st=('Woodwinds/Oboe/Stacc', '', 'p', 12), trompa_st=('Brass/F Horn/stac', 'v1 v2 v3', 'p', 12), trompete=('Brass/Trumpet/susvib', '', 's', 12), baixo_spic=('Strings/Solo Contrabass/Spic', 'v1 v3', 'p', 12), violino_spic=('Strings/Violin Section/Spic', 'v1 v2', 'p', 12),
    trompa=('Brass/F Horn/sus', 'v1 v2 v3', 's', 12), piano=('Keys/Upright Nr1', 'pp mf f', 'p', 0), glock=('Percussion/Glock', '', 'g', 12), marimba=('Percussion/Marimba', '', 'p', 12), xilo=('Percussion/Xylo', '', 'p', 12))
def pico_em(y, sr):
    e = uniform_filter1d(np.abs(y).mean(1), int(.005 * sr)); return e, float(e.max())
@lru_cache(None)
def banco(nome):
    """[(raiz, camada 0..1, y, sr, início, ganho)]; início = ponto a partir do qual o ataque cabe em ~60 ms"""
    out = []
    if nome == 'orgao':
        for i, p in enumerate(sorted(glob.glob(BIB + 'Keys/Organ/Quiet/NT5_Man3Quiet_*'))): out.append((p[len(BIB):], 36 + 3 * i, .5))
        tipo = 's'
    else:
        pasta, cam, tipo, oit = INST[nome]; cam = cam.split()
        for p in sorted(glob.glob(BIB + pasta + '/*.wav')):
            b = os.path.basename(p)[:-4]; q = re.search(r'_([A-G]#?)(-?\d)(?=_|$|\.)', b)
            if not q: continue
            c = next((i for i, x in enumerate(cam) if re.search(rf'_{x}(_|$)', b)), None) if cam else 0
            if c is None: continue
            out.append((p[len(BIB):], SEMI[q[1]] + 12 * (int(q[2]) + 1) + oit, c / max(1, len(cam) - 1) if cam else .5))
    r = []
    for p, nom, c in out:
        y, sr = bruto(p); e, pk = pico_em(y[:int(2.2 * sr)], sr)   # o ataque, não um sopro tardio
        if 20 * np.log10(pk + 1e-9) < -47: continue             # gravação baixa demais: subir traria chiado
        a = int(np.argmax(e > pk * .5)); s = max(0, int(np.argmax(e > pk * .06)), a - int((.05 if tipo == 's' else .018) * sr))
        if p not in RAIZ:
            x = y.mean(1)[a + int(.05 * sr):]; v, conf = f_pico(x, sr, nom) if tipo == 'g' else f0(x, sr, nom); RAIZ[p] = [round(float(v), 3), round(conf, 2), nom]
        v, conf, _ = RAIZ[p]; raiz = v
        if conf < .6 or abs(v - nom) > 1.45: continue           # nota duvidosa: fica fora do banco
        w = y[a:a + int(.25 * sr)]; nv = np.sqrt((filt(w, 90, 'high') ** 2).mean()) if len(w) > 100 else pk
        r.append((raiz, c, y, sr, s, .1 / (nv + 1e-6), p))
    json.dump(RAIZ, open(CACHE, 'w'), indent=0); return r, tipo
CALA, INVERTE = set(), False                                    # só para medir melodia × acompanhamento
_rr = {}; RNG = np.random.default_rng(8)
@lru_cache(4000)
def _nota(nome, n, dur, cam, rr, abafa):
    B, tipo = banco(nome); cs = sorted({b[1] for b in B}); perto = min(abs(b[0] - n) for b in B)
    cand = [b for b in B if abs(b[0] - n) < perto + 1.2]; c = min((abs(b[1] - cam), b[1]) for b in cand)[1]; cand = [b for b in cand if b[1] == c]
    raiz, _, y, sr, s, g, _p = cand[rr % len(cand)]; r = 2 ** ((n - raiz) / 12) * sr / SR; solta = .07 if tipo == 's' else .16
    L = min(int((dur + solta) * SR), int((len(y) - s - 4) / r)); i0 = s + np.arange(L) * r
    seg = y[s:int(i0[-1]) + 4]; x = np.stack([map_coordinates(seg[:, k], (i0 - s)[None], order=3 if r < 2 else 1, mode='nearest') for k in (0, 1)], 1) * g
    e = np.ones(L); a = int((.022 if tipo == 's' else .001) * SR); e[:a] = np.linspace(0, 1, a) ** .7; k = min(L, int(solta * SR)); e[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; x *= e[:, None]
    return filt(x, abafa, 'low', 1) if abafa else x
class Pista:
    """camada de uma parte: tempos absolutos do vídeo"""
    def __init__(s, t0, t1, cauda=2.5): s.t0, s.t1 = t0 - .6, t1; s.y = np.zeros((int((t1 - t0 + .6 + cauda) * SR), 2)); s.exato = False
    def poe(s, t, x, g=1., pan=0.):
        i = int(round((t - s.t0) * SR))
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, len(s.y) - i)]; s.y[i:i + len(x)] += x * g * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414
    def n(s, nome, t, n, dur, f=.6, pan=0., abafa=None, incha=0.):
        n = m(n)
        t -= .03 if nome == 'orgao' or INST[nome][2] == 's' else .008    # o ouvido marca o ataque, não o começo do sopro
        if not s.exato: t += RNG.normal(0, .007); f = f * (1 + RNG.normal(0, .06))
        k = _rr.get((nome, n), int(RNG.integers(4))) ; _rr[(nome, n)] = k + 1
        x = _nota(nome, n, round(dur, 3), round(min(1, max(0, f)) * 4) / 4, 0 if s.exato else k, abafa)
        if incha: q = len(x); x = x * (1 + incha * np.sin(np.linspace(0, np.pi, q)) ** 1.5)[:, None] / (1 + incha * .4)
        s.poe(t, x, 0. if (nome in CALA) != INVERTE else 10 ** ((f - 1) * 22 / 20), pan)
    def perc(s, arq, t, g=1., pan=0., dur=None, solta=.1, ate_pico=False):
        y, sr = bruto(arq); e, pk = pico_em(y, sr); a = 0 if ate_pico else int(np.argmax(e > pk * .1)); L = int((len(y) - a) / sr * SR); L = min(L, int(dur * SR)) if dur else L
        x = np.stack([np.interp(np.arange(L) * sr / SR + a, np.arange(len(y)), y[:, k]) for k in (0, 1)], 1) / pk * .25; k = min(L, int(solta * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
        if not s.exato: t += RNG.normal(0, .006); g *= 1 + RNG.normal(0, .08)
        s.poe(t - (int(np.argmax(e)) / sr if ate_pico else 0), x, g, pan)
    def frase(s, nome, t, txt, be, f=.6, pan=0., tr=0, sw=0., leg=1.02, abafa=None, oit=None):
        """"G4:.5 F#4:.5 G4:.5 E5:2": nota:tempos. As notas sobem de força até a mais aguda; notas longas incham e cedem."""
        q = [x.split(':') for x in txt.split()]; alto = max(m(a) for a, _ in q if a != '-'); b = 0.
        for a, d in q:
            d = float(d); fr = b % 1; t1 = t + (b + (sw if abs(fr - .5) < .02 else 0)) * be
            if a != '-': k = m(a); s.n(nome, t1, k + tr, d * be * leg, f * (.86 + .14 * (1 - min(12, alto - k) / 12)) * (1.06 if d >= 1 else 1), pan, abafa, .35 if d >= 1.5 else 0); oit and s.n(oit[0], t1, k + tr + oit[1], d * be * leg, f * oit[2], -pan, abafa, .3 if d >= 1.5 else 0)
            b += d
P_ = 'Percussion/'
def caixa(P, t, f): i = 1 + int(RNG.integers(2)); P.perc(f'{P_}Snare2-taps_v{1 + int(f * 3.9)}_rr{i}_Sum.wav', t, f * .5, -.1, .25)
def pand(P, t, f): P.perc(f'{P_}Tamb1-Hit_v{1 + (f > .5)}_rr{1 + int(RNG.integers(2))}_Sum.wav', t, f * .5, .35, .3)
def chocalho(P, t, f): P.perc(f'VSCO 1 Percussion/varWood/maraca{1 + int(RNG.integers(5))}.wav', t, f * .4, .3, .12)
def bumbo(P, t, f): P.perc(f'{P_}BDrumNewhit_v{max(1, min(7, int(f * 7)))}_rr{1 + int(RNG.integers(2))}_Sum.wav', t, f * 1.3, 0, 1.6, .5)
def madeira(P, t, f, k=1): P.perc(f'{P_}Claves1_Hit_v{k}_rr{1 if P.exato else 1 + int(RNG.integers(2))}_Sum.wav', t, f * .35, -.35, .2)
def bastao(P, t, f): P.perc('VSCO 1 Percussion/varWood/slapstick1.wav', t, f, .1, .5, .1, True)   # o estalo (pico) cai no golpe
TIMP = {42: 'Timpani1', 46.2: 'Timpani2', 49.4: 'Timpani3', 52.2: 'Timpani4', 54.5: 'Timpani5'}
def timpano(P, t, n, f, rolo=None):
    n = m(n); r = min(TIMP, key=lambda k: abs(k - n)); q = f'{P_}Timpani/' + (f'Rolls/{TIMP[r]}_Roll_v3_rr1_Sum.wav' if rolo else f'{TIMP[r]}_Hit_v{4 if f > .7 and r > 45 else 3}_rr{1 + int(RNG.integers(2))}_Sum.wav')
    y, sr = bruto(q); R = 2 ** ((n - r) / 12) * sr / SR; L = int((rolo or 1.8) * SR); L = min(L, int((len(y) - 9) / R)); x = np.stack([np.interp(np.arange(L) * R, np.arange(len(y)), y[:, k]) for k in (0, 1)], 1); x *= .3 / (np.abs(x).max() + 1e-9)
    e = np.linspace(.12, 1, L) ** 1.6 if rolo else np.ones(L); k = int((.12 if rolo else .6) * SR); e[-k:] *= np.linspace(1, 0, k) ** 2; P.poe(t, x * e[:, None], f, .1)

# ------------------------------------------------------------------ TEMA · uma nota só
# Todos os acordes contêm o ré: a nota não muda, quem está em volta é que dá a cor. [fundamental, vozes]
COR = {k: [m(x) for x in v.split()] for k, v in dict(D='D2 A3 F#4', G='G2 B3 F#4', Bm='B1 F#3 A3', Em='E2 G3 B3', Bb='A#1 F3 A3', C='C2 E3 B3', Am='A1 C4 E4', A='A1 E3 G3', F='F2 A3 C4').items()}
def pulso(P, t0, passo, desenho, insts, t1=1e9, f=.6, **k):
    """o ré repetido; desenho = força de cada passo ('8.44'); insts = [(instrumento, nota, peso, pan)]"""
    i = 0
    while t0 + i * passo < min(t1, t0 + passo * len(desenho) * (999 if t1 < 1e9 else 1)) - .02:
        c = desenho[i % len(desenho)]
        if c != '.':
            for n, x, g, p in insts: P.n(n, t0 + i * passo, x, min(.3, passo * 1.1), f * g * (.55 + .45 * int(c) / 8), p, **k)
        i += 1
def cama(P, t, dur, c, f=.42, abafa=1500, graves=True):
    r, *v = COR[c]
    for i, x in enumerate(v): P.n(('cello' if x < 60 else 'viola'), t, x, dur, f, (-.3, .3)[i], abafa, .25)
    if graves: P.n('baixo_arco', t, r, dur, f, 0, None, .2)
def baque(P, t0, passo, desenho, c, f=.62):                     # o baixo com arco diz a fundamental nos acentos
    r = COR[c][0]
    for i, x in enumerate(desenho):
        if int(x) >= 7: P.n('baixo_spic', t0 + i * passo, r if i % 8 < 5 else r + (12 if r < 33 else 0), .3, f, 0); P.n('cello_spic', t0 + i * passo, r + 12, .25, f - .12, -.2)
def desliza(P, nome, t, n0, n1, dur, f=.55, pan=0., abafa=2200, espera=.12):
    """uma voz só escorrega até outra nota: a cor sendo puxada para o ré (e vice-versa)"""
    n0, n1 = m(n0), m(n1); B, _ = banco(nome); raiz, _, y, sr, s, g, _p = min(B, key=lambda b: abs(b[0] - n0) + abs(b[1] - .5)); L = int((dur + .12) * SR); u = np.clip((np.arange(L) / SR / dur - espera) / (1 - espera), 0, 1); u = u * u * (3 - 2 * u)
    r = 2 ** ((n0 + (n1 - n0) * u - raiz) / 12) * sr / SR; i = s + np.cumsum(r); i = i[i < len(y) - 2]; x = np.stack([np.interp(i, np.arange(len(y)), y[:, k]) for k in (0, 1)], 1) * g
    e = np.ones(len(x)); a = int(.03 * SR); e[:a] = np.linspace(0, 1, a); k = min(len(x), int(.12 * SR)); e[-k:] *= np.linspace(1, 0, k); P.poe(t - .03, filt(x * e[:, None], abafa, 'low', 1), 0. if (nome in CALA) != INVERTE else 10 ** ((f - 1) * 22 / 20), pan)
FILA = '84474474'                                              # 3+3+2: o passo do vídeo inteiro
CORDAS = [('viola_spic', 'D4', 1, .2), ('cello_spic', 'D3', 1, -.2)]
def T_gancho(P):
    be = .5; q = be / 2; pulso(P, .05, q, FILA * 2, CORDAS, f=.62)                                           # a paixão: a trompa canta, o ré muda de cor
    for t, c in ((.05, 'D'), (2.05, 'G')): cama(P, t, 1.95, c, .45, 1800, False); baque(P, t, q, FILA, c)
    P.frase('trompa', .05, 'F#4:1.5 A4:.5 B4:1 A4:1 D5:1.5 B4:.5 F#4:.4', be, .82, .1)
    for n, a, z, p in (('trompa', 'F#4', 'D4', .1), ('cello', 'B3', 'D4', -.3), ('trb', 'F#3', 'D3', .3), ('viola', 'A4', 'D4', .3)): desliza(P, n, 4.22, a, z, .72, .66, p)   # "e pra vender depois?": a cor escorrega para o ré
    t1 = 11.62; pulso(P, 5.05, q, FILA, CORDAS, t1, .55); pulso(P, 7.05, q, '8..8..8.', [('piano', 'D2', .95, 0), ('piano', 'D3', .8, 0)], t1, .62)
    pulso(P, 8.55, q, '.6..6..6', [('fag_st', 'D3', 1, .3), ('trompa_st', 'D4', .85, -.35)], t1, .6); pulso(P, 10.05, q, FILA, [('violino_spic', 'D5', .75, -.35), ('baixo_spic', 'D2', 1, 0), ('trb_st', 'D3', .75, .35)], t1, .6)   # cada cálculo é mais um a concordar
    P.n('piano', 11.55, 'D2', 1.5, .7); P.n('viola', 11.6, 'D4', 3., .5, .1, 1600); P.n('cello', 11.6, 'D3', 3., .42, -.2, 1200)
    pulso(P, 12.55, be, '5', [('viola_spic', 'D4', .8, .2)], 14.3, .45); P.n('trompa', 14.12, 'F#4', .5, .55, .1)                                     # a nota amarela aparece
FILA2 = '83383383' + '38338338'
def T_abertura(P):
    q = .25; t = 14.62; pulso(P, t, q, FILA2[:10], CORDAS + [('violino_spic', 'D5', .7, -.35)], f=.7)            # a harmonia da casa (Lá m, Ré, Sol) sem bossa: arco, metais e o ré
    for a, c, d in ((0, 'Am', .75), (.75, 'D', .75), (1.5, 'G', 1.15)): cama(P, t + a, d, c, .5, 2400); [P.n('trb_st', t + a, x, .2, .55, .3) for x in COR[c][1:]]; P.n('piano', t + a, COR[c][0] + 12, .5, .62)
    P.frase('trompa', t, 'C5:1 B4:.5 A4:.5 F#4:1 B4:2', .5, .8, .1); P.frase('trompete', t, 'E5:1 D5:.5 C5:.5 A4:1 D5:2', .5, .58, -.25)
def T_cor(P):
    e = .3; casa = [('viola_spic', 'D4', 1, .2), None, ('flauta_st', 'D5', .75, -.4), ('fag_st', 'D3', 1, .3), None, ('trompa_st', 'D4', .8, -.3), ('viola_spic', 'D4', .9, .2), ('oboe_st', 'D5', .6, .4)]
    def comodos(t0, t1, f=.55):                                # cada móvel no seu lugar, todos da mesma cor
        k = 0
        while t0 + k * e < t1:
            if casa[k % 8]: n, x, g, p = casa[k % 8]; P.n(n, t0 + k * e, x, .2, f * g, p); k % 8 == 0 and P.n('piano', t0 + k * e, 'D2', .8, f)
            k += 1
        [P.n('cello', t0 + i * (t1 - t0) / 2, 'D3', (t1 - t0) / 2 + .2, .36, -.2, 900) for i in (0, 1)]
    comodos(17.15, 26.8)
    for t, err in ((19.16, 'F#4'), (23.84, 'F4'), (24.90, 'C#4')): P.n('oboe_st', t, err, .15, .72, .1); P.n('oboe_st', t + .19, 'D4', .15, .6, .1)   # alguém tenta outra nota e é corrigido
    q = .17; t = 26.95                                                                                     # o parque de diversões: os acordes todos de uma vez
    for c, a, b_ in (('G', 'B4:1 D5:.5 B4:.5', 'D5'), ('C', 'E5:1 D5:.5 E5:.5', 'G5'), ('Bb', 'F5:1 D5:.5 F5:.5', 'A#5'), ('D', 'F#5:1.5 A5:.4', 'A5')):
        pulso(P, t, q, FILA, CORDAS, f=.6); baque(P, t, q, FILA, c, .66); [P.n('trb_st', t + k * q, x, .15, .58, .3) for k in (3, 6) for x in COR[c][1:]]; cama(P, t, 1.33, c, .4, 1800, False)
        P.frase('trompete', t, a, q * 4, .62, -.2, -12); P.n('flauta_st', t + 3 * q, b_, .15, .5, .35); P.n('trompa_st', t + 6 * q, m(b_) - 12, .15, .6, .1); t += 8 * q
    for n, a, z, p in (('trompete', 'F#4', 'D4', -.2), ('trb', 'A3', 'D3', .3), ('trompa', 'A4', 'D4', .1), ('cello', 'F#3', 'D3', -.3), ('viola', 'C5', 'D4', .2)): desliza(P, n, 32.42, a, z, 2.9, .6, p, 1700, .1)   # vermelho vivo → chumbo
    for i, d in enumerate(np.cumsum([0, .2, .23, .27, .32, .38, .46, .55])): P.n('cello_spic', 32.45 + d, 'D3', .25, .55 - .02 * i, -.2)
    P.n('piano', 35.0, 'D1', 2, .7); P.n('baixo_arco', 35., 'D2', 2.2, .42); P.n('trompa_st', 35.88, 'F#4', .15, .66, .1); comodos(36.35, 38.6, .5)
def T_vingadores(P):
    p = 8.15 / 64; t0 = 38.75; D = ['8338338338338383', '8338383383383383', '8383383833838338', '8338833883388338']       # o mesmo ré, apertado: a tensão vem dos acentos que mudam de lugar
    for b, d in enumerate(D):
        t = t0 + 16 * b * p; pulso(P, t, p, d, [('cello_spic', 'D3', 1, -.25), ('viola_spic', 'D3', .7, .25)], f=.56 + .04 * b)
        for i, x in enumerate(d):
            if x == '8': P.n('baixo_spic', t + i * p, 'D2', .2, .72, 0); i % 2 == 0 and P.n('piano', t + i * p, 'D1' if b > 1 else 'D2', .3, .6 + .04 * b); b >= 1 and P.n('trb_st', t + i * p, 'D3', .12, .45 + .05 * b, .3)
    P.n('cello_trem', 40.4, 'D3', 6.1, .5, -.1, 1000, .9); P.n('trompa', 43.2, 'D4', 3.2, .42, .2, 1200, .8)
    for t in (44.5, 45.25, 46.0): P.n('tuba', t, 'D2', .3, .9); P.n('piano', t, 'D1', .8, .95); P.n('trb_st', t, 'D2', .2, .8, .3); bumbo(P, t, .6)
    P.n('trp_st', 46.64, 'F#4', .15, .72, -.1); P.n('pic_st', 46.64, 'F#6', .12, .5, .3)                         # a piada: uma nota só de cor, engolida em seguida
def T_olhe(P):
    q = 8.7 / 40; t0 = 46.9; pulso(P, t0, q, '8.558.5.', [('flauta_st', 'D5', .85, -.3), ('trp_surd', 'D4', .75, .25), ('violino_spic', 'D5', .7, .1)], 55.45, .6)   # o ré de sorriso colado, que não se abala
    pulso(P, t0, q, '8...7...', [('trompa_st', 'D3', .9, 0), ('piano', 'D3', .7, 0)], 55.45, .55)
    for n, x, t, f in (('baixo_trem', 'D#2', 48.5, .5), ('cello_trem', 'D#3', 50.4, .46), ('trb', 'C#3', 52.4, .33)): P.n(n, t, x, 55.5 - t, f, -.1, 800, .9)   # por baixo, o meio-tom que ninguém comenta
def T_sintese(P):
    q = 14.45 / 56; t0 = 55.6; pulso(P, t0, q, FILA, CORDAS, 60.3, .54); pulso(P, t0, q, '8.......', [('piano', 'D2', 1, 0)], 60.3, .6)
    pulso(P, 56.0, q, '...5..5.', [('oboe_st', 'F#4', .85, .35)], 59.3, .5); P.n('oboe_st', 59.1, 'F#4', .15, .62, .35)    # a cor virou coadjuvante: só no contratempo, bem atrás
    t, d, i = 60.35, .3, 0
    while t < 63.9: f = .4 + .35 * (t - 60.35) / 3.5; P.n('viola_spic', t, 'D4', .15, f, .2); P.n('cello_spic', t, 'D3', .15, f, -.2); i % 2 or P.n('clar_st', t, 'D4', .1, f * .8, .3); t += d; d = max(.075, d * .93); i += 1   # a pressão sobe na mesma nota
    P.n('cello_trem', 61, 'D3', 2.9, .5, 0, 1000, .5); desliza(P, 'trb', 63.96, 'F#3', 'D3', .75, .72, .2, 2500, .05); P.n('trp_st', 63.96, 'F#4', .15, .68, -.2); P.n('pic_st', 63.96, 'F#6', .1, .42, .3)
    pulso(P, 64.62, q, FILA, CORDAS, 69.8, .48)
    for n, x, t, f, p in (('cello', 'D2', 65.0, .5, -.2), ('trompa', 'D3', 65.8, .48, .2), ('trb', 'D3', 66.8, .46, .35), ('viola', 'D4', 67.4, .5, .3), ('trompete', 'D4', 68.2, .42, -.3), ('violino', 'D5', 68.4, .45, -.4)): P.n(n, t, x, 69.75 - t, f, p, 1500, 1.2)   # espetáculo: enorme, grandioso e oco (só ré)
def T_gala(P):
    be = .4375; bar = lambda k: 83.0 + 4 * be * k; q = be / 2
    P.n('piano', 70.05, 'D3', 1.2, .6); P.n('piano', 70.05, 'D4', 1.2, .5); pulso(P, bar(-7), be, '7454', [('viola_spic', 'D4', .9, .2)], bar(-3) - .1, .5)             # a festa: todo mundo de preto, todo mundo em ré
    for k in range(-7, -3): P.n('cello', bar(k), 'D3', 1.7, .42, -.25, 1300); P.n('violino', bar(k), 'D4', 1.7, .38, -.35, 1600); P.n('piano', bar(k), 'D2', 1, .52)
    P.n('trp_st', 73.66, 'F#4', .12, .62, -.35); P.n('trompa_st', 73.66 + .15, 'B3', .12, .62, .35); P.n('trp_st', 75.45, 'F#4', .12, .5, -.35); P.n('trompa_st', 75.6, 'B3', .12, .5, .35)      # alguém ri do lado de fora
    L_ = ['F#4:.5 F#4:.5 A4:1.6', 'B4:.5 B4:.5 D5:1.6', 'A#4:.5 A#4:.5 D5:1.6']; Z_ = ['B3:.5 B3:.5 F#4:1.4', 'D4:.5 D4:.5 G4:1.4', 'F4:.5 F4:.5 D4:1.4']
    for k, c in ((-3, 'D'), (-2, 'G'), (-1, 'Bb'), (0, 'C'), (1, 'A')):                                       # entram os dois: trompete (laranja) e trompa (azul-bebê)
        pulso(P, bar(k), q, FILA, CORDAS + ([('violino_spic', 'D5', .6, -.35)] if k > -2 else []), f=.62); baque(P, bar(k), q, FILA, c, .7); [P.n('trb_st', bar(k) + j * q, x, .13, .5, .15) for j in (3, 6) for x in COR[c][1:]]; cama(P, bar(k), 1.7, c, .36, 1500, False)
        if k < 0: P.frase('trompete', bar(k), L_[k + 3], be, .66, -.35, 0, .1, .8); P.frase('trompa', bar(k) + 2 * be, Z_[k + 3], be, .72, .35, 0, .1, .8)
    bastao(P, 83.0, .75); P.frase('trompete', 83.0, 'E5:.7 -:.3 E5:.5 C5:.9', be, .86, -.35, 0, .1, .85); P.frase('trompa', 84.2, 'G3:.5 A3:.5', .4, .72, .35); bastao(P, 84.75, .5); P.frase('trompa', 84.75, 'E4:.9', be, .9, .35)
    sobe, desce = 'E5 F#5 G5 A5 B5 C#6'.split(), 'A4 G4 E4 C#4 B3 A3'.split()                                   # sem ninguém falando: cada um numa direção, o ré no meio
    for i in range(6):
        t = bar(1) + (2 + i) * q; [P.n(n, t, m(x) + o, .16, f, p) for n, x, o, f, p in (('trp_st', sobe[i], -12, .85, -.3), ('violino_spic', sobe[i], 0, .8, -.4), ('flauta_st', sobe[i], 0, .7, .4), ('trompa_st', desce[i], 0, .88, .3), ('trb_st', desce[i], -12, .85, .2), ('fag_st', desce[i], -12, .8, .35), ('viola_spic', 'D5', 0, .7, .1))]; bumbo(P, t, .28 + .04 * i)
    bumbo(P, 86.5, .8); P.n('piano', 86.5, 'G1', .9, .9); P.n('tuba', 86.5, 'G1', .5, .9); [P.n('trb_st', 86.5, x, .25, .8, .2) for x in ('B2', 'D3', 'F#3')]
    for i, x in enumerate('B5 A5 F#5 E5 B4 A4 F#4 E4 B3 G3'.split()): P.n(('flauta_st', 'trp_st', 'oboe_st', 'viola_spic', 'trompa_st')[i % 5], 86.54 + i * .052, x, .12, .72 - .015 * i, (-.4, .4, 0, .2, -.2)[i % 5])   # o tombo espalha as notas
    for t, n, x, f in ((87.14, 'trp_st', 'F#4', .74), (87.27, 'trp_st', 'F#4', .66), (87.40, 'trompa_st', 'B3', .8), (87.53, 'trompa_st', 'B3', .7), (87.68, 'trp_st', 'A4', .72)): P.n(n, t, x, .11, f, -.35 if n[1:3] == 'rp' else .35)   # riem
    P.n('cello', 87.0, 'D3', 1.3, .42, -.2, 1200); P.n('viola', 87.0, 'B3', 1.2, .4, .2, 1400)
def T_amarelo(P):
    for k in range(10): P.n('viola', 87.95 + k * .656, 'D4', .62, .44 + .015 * k, .2, 1700)                       # achados e perdidos: o ré em arcadas lentas; cada acorde é um objeto que reaparece
    for t, c, d in ((87.95, 'Bm', 2.5), (90.46, 'G', 2.25), (92.72, 'Em', 1.75)): cama(P, t, d, c, .37, 1500)
    P.frase('trompa', 87.95, 'F#4:1.5 A4:.5 B4:1.8', .6, .63, .1); P.frase('trompa', 90.46, 'D5:1.5 B4:.5 F#4:1.6', .6, .66, .1); P.frase('trompa', 92.72, 'E4:1 F#4:.5 G4:1.3', .6, .66, .1)
    t = 94.45; q = .25; pulso(P, t, q, FILA + '84', CORDAS + [('violino_spic', 'D5', .7, -.35)], f=.6); baque(P, t, q, FILA, 'D', .62)                               # o refletor muda de dono
    for n, x, f, p in (('baixo_arco', 'D2', .6, 0), ('cello', 'A2', .58, -.3), ('viola', 'A3', .56, .3), ('violino', 'A4', .5, -.35), ('trb', 'F#3', .5, .3)): P.n(n, t - .04, x, 2.45, f, p, 2600, .2)
    P.frase('trompa', t, 'F#4:1.5 A4:.5 B4:1 A4:1.8', .5, .8, .1); P.frase('trompete', t, 'F#5:1.5 E5:.5 F#5:1 F#5:1.8', .5, .56, -.25)
def T_filme(P):
    P.exato = True; pulso(P, 97.0, .25, '6.6.6.66', [('viola_spic', 'D4', 1, 0), ('flauta_st', 'D5', .62, -.3), ('fag_st', 'D3', .9, .3)], 111.0, .5); pulso(P, 97.0, .5, '6...', [('baixo_spic', 'D2', 1.1, 0), ('piano', 'D3', .8, 0)], 111., .5)   # a cidade: todos na mesma nota, com a mesma força
    P.n('viola', 97.0, 'D4', 7.2, .34, .1, 1000); P.n('viola', 104.1, 'D4', 7.2, .34, .1, 1000); P.exato = False
    for i, t in enumerate((111.0, 111.5, 112.0, 112.55, 113.1, 113.75, 114.4, 115.2, 116.0, 116.9)): P.n('viola_spic', t, 'D4', .25, .5 - .015 * i, .1); i % 2 or P.n('fag_st', t, 'D3', .2, .45, .3)
    P.n('viola', 111.1, 'D4', 7.4, .36, .1, 1100, .3); P.n('oboe', 111.95, 'E4', 1.5, .42, .2, 2200, .3); P.n('cello', 113.6, 'A3', 2.2, .4, -.25, 1300, .3); P.n('cello', 115.5, 'G3', 3., .42, -.25, 1300, .3); P.n('oboe', 115.5, 'E4', 1.3, .4, .2, 2000, .3)   # os irmãos: a primeira nota que ninguém pediu
    P.n('trompa', 117.3, 'E4', 1.25, .6, .1, None, .2); f = 118.55                                              # deu vontade…
    P.n('trompa', f, 'F#4', 1.25, .86, .1, None, .3); P.n('flauta', f, 'F#5', 1.7, .74, -.2, None, .3)                # …e a flor: o fá sustenido, e o mesmo ré vira outra coisa
    for n, x, g, p in (('baixo_arco', 'G2', .55, 0), ('cello', 'G2', .55, -.3), ('cello', 'D3', .5, -.1), ('viola', 'B3', .36, .3), ('violino', 'D5', .36, -.35)): P.n(n, f - .05, x, 2.4, g, p, 2300, .3)
    P.frase('trompa', f + 1.3, 'A4:.5 B4:1.2', .6, .66, .1); pulso(P, f + .3, .22, FILA, CORDAS, 120.95, .45)
def T_fecho(P):
    be = .44375; q = be / 2; bar = lambda k: 121.0 + 4 * be * k; H = ['Am', 'D', 'G', 'C'] * 3
    M = ['C5:1.5 B4:.5 A4:1 E4:.9', 'F#4:1.5 E4:.5 F#4:1 A4:.9', 'B4:1.5 A4:.5 F#4:1.8', 'E4:1.5 G4:.5 B4:1 A4:.9']
    for k, c in enumerate(H):                                   # a mesma fila de ré, agora com um acorde diferente em cada compasso (harmonia da casa)
        t = bar(k); pulso(P, t, q, (FILA2[:8], FILA2[8:])[k % 2], CORDAS + ([('violino_spic', 'D5', .6, -.35)] if k % 4 == 3 or k > 9 else []), f=.6); baque(P, t, q, FILA, c, .66); cama(P, t, 1.72, c, .4, 1700, False)
        [P.n('trb_st', t + j * q, x, .12, .42, .3) for j in (3, 6) for x in COR[c][1:]]; P.frase('trompa', t, M[k % 4] if k < 11 else 'E4:.5 G4:.5 B4:.5 D5:.5 E5:1 D5:1', be, .75 if k < 10 else .9, .1)
    for t, x, d in ((122.48, 'E5', .3), (125.9, 'B4', .3), (127.3, 'A4', .3), (129.84, 'F#5', .3), (134.74, 'E5', .3)): P.n('trompete', t, x, d, .6, -.3); P.n('flauta_st', t + d * .6, m(x) + 5, .15, .5, .35)
    t = bar(11); P.frase('trompete', 139.86, 'G4:.5 A4:.5 B4:.5', be, .72, -.3); P.frase('trompete', t, 'G4:.5 B4:.5 D5:.5 F#5:.5 G5:1 F#5:1', be, .7, -.3); P.frase('violino_spic', t, 'E5:.5 G5:.5 B5:.5 D6:.5 E6:1 D6:1', be, .6, -.4)
    e = bar(12); bumbo(P, e, .45); P.n('piano', e, 'D2', 1.2, .8)                                               # último acorde: a nota de todos, com a amarela em cima
    for n, x, g, p in (('trompa', 'F#4', .85, .1), ('trompete', 'F#5', .84, -.3), ('trb', 'A3', .55, .3), ('tuba', 'D2', .8, 0), ('violino', 'A4', .62, -.35), ('viola', 'D4', .65, .25), ('cello', 'D3', .65, -.2), ('flauta', 'F#5', .6, .35)): P.n(n, e, x, .75, g, p, None, .2)
TEMA = [T_gancho, T_abertura, T_cor, T_vingadores, T_olhe, T_sintese, T_gala, T_amarelo, T_filme, T_fecho]
ALVO = dict(gancho=-4.5, abertura=-2.5, cor=-5.5, vingadores=-5.5, olhe=-6, sintese=-6, gala=-4.5, amarelo=-5.5, filme=-7, fecho=-5)
SALA = dict(gancho=(.9, .22), abertura=(1.1, .25), cor=(1., .22), vingadores=(1.7, .3), olhe=(.6, .12), sintese=(.9, .2), gala=(.8, .18), amarelo=(1.8, .38), filme=(1.5, .3), fecho=(1., .22))

# ------------------------------------------------------------------ ALT 1 · o riso é a partitura (trompete, trombone e tuba, só eles)
# ha-ha-ha: a mesma nota batida cada vez mais curta e caindo no fim; em público, os dois tocam certinho, juntos e sem rir.
def ri(P, nome, t, n, k=5, f=.75, pan=0., q=.15, cai=(0, 0, -1, -3, -5, -8)):
    for i in range(k): P.n(nome, t + sum(q * (1 + .07 * j) for j in range(i)), m(n) + cai[min(5, i + 6 - k)] , .11, f * (1.1 if i == 0 else .98 - .05 * i), pan)
def serio(P, t0, t1, be, f=.55):
    k = 0
    while t0 + k * be < t1: x = 'F3 F3 G3 A3 A#3 A3 G3 C3'.split()[k % 8]; P.n('trb', t0 + k * be, x, be * .8, f, .3, 1500); P.n('trompete', t0 + k * be, m(x) + 7 + (k % 8 in (3,)), be * .8, f - .08, -.3, 1700); k % 2 or P.n('tuba', t0 + k * be, 'F2' if k % 8 < 6 else 'C2', .4, f); k += 1
def A1_sintese(P): serio(P, 64.0, 69.7, .6); P.n('trb', 69.75, 'F3', .8, .5, .3, 1500)
def A1_gala(P):
    serio(P, 70.3, 77.0, .4375 * 1.5, .5); ri(P, 'trp_st', 73.6, 'C4', 3, .55, -.3, .12); be = .4375; bar = lambda k: 83.0 + 4 * be * k
    for k in range(-3, 2):
        for j in range(4): P.n('tuba', bar(k) + j * be, ('F2', 'C2', 'F2', 'C2')[j] if k % 2 else ('A#1', 'F2', 'C2', 'C2')[j], .22, .72); j % 2 and [P.n('trompa_st', bar(k) + j * be, x, .14, .55, .1) for x in (('A3', 'C4') if k % 2 else ('A#3', 'D4'))]
    for k, a, b in ((-3, 'A4', 'F3'), (-2, 'A#4', 'G3'), (-1, 'C5', 'A3')): ri(P, 'trp_st', bar(k), a, 4, .68, -.35); ri(P, 'trb_st', bar(k) + 2 * be, b, 5, .75, .35)
    bastao(P, 83.0, .75); ri(P, 'trp_st', 83.05, 'F5', 6, .85, -.35, .13); bastao(P, 84.75, .5); ri(P, 'trb_st', 84.2, 'C4', 4, .85, .35, .13)
    for i, (n, x, p) in enumerate((('trp_st', 'F5', -.35), ('trb_st', 'A3', .35)) * 2): ri(P, n, 85.15 + i * .33, x, 4, .9, p, .1)
    bumbo(P, 86.5, .8); P.n('tuba', 86.5, 'F1', .5, .95); P.n('trb_st', 86.5, 'F2', .3, .9, .3); ri(P, 'trb_st', 86.95, 'A3', 3, .7, .35, .13); ri(P, 'trp_st', 87.35, 'C5', 3, .7, -.35, .11)
def A1_amarelo(P):
    P.frase('trompete', 88.0, 'C4:1.5 A3:.5 F4:2 G4:1 F4:1 D4:2.4', .72, .5, -.2, 0, 0, 1.02, 1800); P.frase('trb', 88.0, 'F3:2 D3:2 A#2:2 G2:2.4', .72, .5, .25, 0, 0, 1.02, 1400); P.n('tuba', 88., 'F2', .6, .45)
    for n, x, p in (('trompete', 'A4', -.3), ('trb', 'F3', .3), ('trompa', 'C4', .1), ('tuba', 'F1', 0), ('trb', 'C3', .3)): P.n(n, 94.45, x, 1.6, .75, p)
    ri(P, 'trp_st', 96.1, 'C5', 4, .7, -.3, .13); ri(P, 'trb_st', 96.5, 'F3', 4, .7, .3, .13)
def A1_filme(P): serio(P, 97.0, 104.6, .6, .5)
# ------------------------------------------------------------------ ALT 2 · o enfeite (oboé, viola e violoncelo com arco)
# cinza = só as notas necessárias; cor = trinados, apojaturas e bordaduras, tudo o que a frase não precisava ter.
OSSO = [('G4', 'G2', 'B3'), ('E4', 'C3', 'G3'), ('F#4', 'D3', 'A3'), ('G4', 'G2', 'B3'), ('A4', 'F#2', 'D4'), ('B4', 'E2', 'G3'), ('A4', 'D3', 'F#3'), ('D4', 'D3', 'A3')]
def osso(P, t0, t1, be, f=.5):
    k = 0
    while t0 + k * be < t1: a, b, c = OSSO[k % 8]; P.n('viola', t0 + k * be, a, be * .92, f, .1, 1500); P.n('cello', t0 + k * be, b, be * .92, f, -.25, 1100); P.n('viola', t0 + k * be, c, be * .92, f - .12, .3, 1100); k += 1
def enfeita(P, t, n, be, tipo, f=.72, nome='oboe_st', pan=.1):
    n = m(n); r = {'trinado': [0, 2] * 4 + [0], 'bordadura': [0, 2, 0, -1, 0, 4, 2, 0], 'escada': [-5, -3, -1, 0, 2, 4, 2, 0], 'salto': [0, 12, 11, 7, 4, 2, 0, -1]}[tipo]
    for i, x in enumerate(r): P.n(nome, t + i * be / len(r) * .98, n + x, be / len(r) * .95, f * (1 if i == 0 else .9), pan)
def A2_sintese(P): osso(P, 64.0, 69.6, 1.2, .5)
def A2_gala(P):
    osso(P, 70.0, 77.0, 1.3, .45); enfeita(P, 73.55, 'G4', .4, 'trinado', .5); be = .4375; bar = lambda k: 83.0 + 4 * be * k; ks = ['trinado', 'bordadura', 'escada', 'salto']
    for k in range(-3, 2):
        for j in range(4):
            a, b, c = OSSO[((k + 3) * 4 + j) % 8]; t = bar(k) + j * be; P.n('cello_spic', t, b, .3, .7, -.25); P.n('viola_spic', t + be / 2, c, .2, .58, .3); P.n('viola_spic', t, m(c), .2, .5, .3)
            enfeita(P, t, a, be, ks[(k + 3 + j) % 4], .66 if k < 0 else .8, 'oboe_st' if (j // 2) % 2 == 0 else 'flauta_st', .15 if (j // 2) % 2 == 0 else -.35)
            if k == 1 and j: enfeita(P, t, m(a) + 7, be, 'escada', .8, 'violino_spic', -.3)
    bastao(P, 83.0, .7); bastao(P, 84.75, .45); bumbo(P, 86.5, .7); [P.n(n, 86.5, x, .5, .85, p) for n, x, p in (('cello', 'G2', -.2), ('viola', 'D4', .2), ('oboe_st', 'B4', .1))]; enfeita(P, 86.95, 'G5', .5, 'salto', .7, 'flauta_st', -.3); enfeita(P, 87.4, 'G4', .35, 'trinado', .65)
def A2_amarelo(P):
    P.frase('oboe', 88.0, 'G4:1 A4:.25 G4:.25 F#4:.5 G4:1 B4:2 A4:.5 B4:.25 A4:.25 G4:1 E4:1.4', .75, .55, .15, 0, 0, 1.02, 2600)
    for i, (a, b, c) in enumerate(OSSO[:4]): P.n('cello', 88.0 + i * 1.6, b, 1.6, .42, -.25, 1100, .3); P.n('viola', 88. + i * 1.6, c, 1.6, .42, .25, 1300, .3)
    for n, x, p in (('cello', 'G2', -.25), ('cello', 'D3', -.1), ('viola', 'B3', .3), ('violino', 'G4', -.3), ('violino', 'D5', -.4)): P.n(n, 94.4, x, 2.4, .6, p, 2800, .2)
    enfeita(P, 94.45, 'B4', .8, 'bordadura', .75); enfeita(P, 95.3, 'D5', .7, 'trinado', .7, 'flauta_st', -.3); enfeita(P, 96.2, 'G4', .7, 'salto', .75)
def A2_filme(P): osso(P, 97.0, 104.6, 1.2, .5)

def sala(x, seg, molhado):                                     # sala: reflexões iniciais e cauda que escurece
    r = np.random.default_rng(int(seg * 100)); t = np.arange(int(seg * 1.3 * SR)) / SR; h = np.zeros((len(t), 2))
    for fa, fb, k in ((180, 700, 1.), (700, 2200, .75), (2200, 6500, .45)): h += filt(r.standard_normal((len(t), 2)), [fa, fb], 'band') * np.exp(-6.9 * t / (seg * k))[:, None] * (1.4 - k * .3)
    h *= np.clip((t - .012) / .01, 0, 1)[:, None]
    for d, g in ((.011, .5), (.017, .42), (.023, .36), (.031, .3), (.041, .24)): i = int(d * SR); h[i, 0] += g * 3; h[i + int(.003 * SR), 1] += g * 3
    h /= np.sqrt((h ** 2).sum(0)); return x + molhado * np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)
def nivel(y): return np.sqrt(np.mean(filt(y.mean(1), 200, 'high') ** 2))
def monta(partes):
    """cada parte com a sua sala; a nota que já soou termina por cima da parte seguinte (fusão), sem vácuo"""
    out = np.zeros((N + 5 * SR, 2)); ts = [t for t, _ in VIR] + [FIM]
    for i, fn in enumerate(partes):
        if fn is None: continue
        nome = VIR[i][1]; a, b = ts[i], ts[i + 1]; P = Pista(a, b); fn(P); y = filt(sala(P.y, *SALA[nome]), 36, 'high'); t = np.arange(len(y)) / SR + P.t0
        y *= np.interp(t, [b - .05, b + .75], [1, 0])[:, None] if i + 1 < len(partes) else 1; u = y[(t >= a) & (t < b)]
        if partes[0] is None and nome == 'sintese': u = y[(t >= 64) & (t < b)]
        if partes[0] is None and nome == 'filme': u = y[(t >= a) & (t < 104.5)]
        y *= .08 * 10 ** ((ALVO[nome] + 5) / 20) / (nivel(u) + 1e-9); j = int(P.t0 * SR); y = y[max(0, -j):]; j = max(0, j); out[j:j + len(y)] += y
    e = maximum_filter1d(np.abs(out).max(1)[::16], int(.03 * SR / 16)); g = uniform_filter1d(np.minimum(1, .30 / (e + 1e-9)) ** .8, int(.03 * SR / 16)); out *= np.interp(np.arange(len(out)), np.arange(len(g)) * 16, g)[:, None]   # picos do bumbo e do tombo contidos
    out = out[:N]; k = int(.35 * SR); out[-k:] *= np.linspace(1, 0, k)[:, None]; return out
# ------------------------------------------------------------------ mixagem: parte da lógica de mix8.py, com o nível de cada parte já desenhado na trilha
def mistura(mu, nome, trecho=None, wav=False):
    a_ = sys.argv; sys.argv = ['mix8.py', 'T']; sys.path[:0] = [AQ, AQ + '/../lib']; import mix8; import medir_mix as mm; from pcf_som import rd, st as est, picote; sys.argv = a_
    voz = mix8.voz_pronta()[:N]; ts = [t for t, _ in VIR] + [FIM]; w = int(.01 * SR); r = np.sqrt((voz[:N // w * w].reshape(-1, w) ** 2).mean(1)); ativo = r > r.max() * .05; ref = np.sqrt(np.mean(r[ativo] ** 2)); fala = (r > ref * 10 ** (-22 / 20)).astype(float)
    vf = np.sqrt(np.mean(np.repeat(ativo, w) * filt(voz, 200, 'high')[:len(r) * w] ** 2) / np.mean(ativo)); d = np.ones(len(fala)); i = 0
    while i < len(fala):
        j = i
        while j < len(fala) and not fala[j]: j += 1
        if j - i >= 28: d[i + 4:j - 6 if j < len(fala) else j] = 0
        i = max(j, i + 1)
    duck = uniform_filter1d(np.interp(np.arange(N), (np.arange(len(d)) + .5) * w, d), int(.14 * SR), mode='nearest'); mu = mu * (vf * 10 ** (-5 / 20) / .08) * (10 ** (-7.5 * duck / 20))[:, None]
    f_, t_, Z = stft(mu.T, SR, nperseg=2048); V = stft(voz, SR, nperseg=2048)[2]; sel = (f_ >= 1000) & (f_ <= 4000); dk = np.interp(t_, np.arange(N) / SR, duck); fl = np.interp(t_, (np.arange(len(fala)) + .5) * .01, fala) > .5
    Z[:, sel, :] *= 10 ** (-4 * dk / 20); k = int(1 / (t_[1] - t_[0])); K = np.ones(k); nf = np.convolve(fl, K, 'same'); M = Z.mean(0)
    def falta(faixa, meta): ev, em = [np.convolve((np.abs(X[faixa]) ** 2).sum(0) * fl, K, 'same') for X in (V, M)]; return np.clip(np.where(nf > k * .3, 10 * np.log10((ev + 1e-14) / (em + 1e-14)) - meta, 0), -14, 0)
    suave = lambda x: uniform_filter1d(uniform_filter1d(minimum_filter1d(x, k // 2), k // 3), k // 3)
    banda = suave(falta(sel, 15.)) * dk; Z[:, sel, :] *= 10 ** (banda / 20)                                  # só a banda da voz cede onde faltar vantagem
    M = Z.mean(0); geral = suave(falta(f_ >= 200, 9.)) * dk; Z *= 10 ** (geral / 20); mu = istft(Z, SR, nperseg=2048)[1].T[:N]; mu = np.pad(mu, ((0, N - len(mu)), (0, 0)))
    fx = np.zeros((N, 2)); esc = .20                                                                         # só os sons já aprovados: picote na abertura e toque da tela final
    for y, t, g in ((est(picote()), 14.62 + .55, .35), (est(rd(AQ + '/../assets/tela_final_clique_audio.flac')), FIM - 3.45, .8)): i = int(t * SR); y = y[:N - i]; fx[i:i + len(y)] += y * g * esc
    mix = mu + voz[:, None] + fx; A, B = trecho or (0, FIM); c = slice(int(A * SR), int(B * SR)); mix = mix[c].copy()
    if trecho: k = int(.25 * SR); mix[:k] *= np.linspace(0, 1, k)[:, None]; k = int(.6 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
    ganho, lim = 6., .8; tmp = SAI + 'cru.wav'; saida = SAI + nome + '-com-voz.mp3'
    for _ in range(9):
        sf.write(tmp, (mix * 10 ** (ganho / 20)).astype(np.float32), SR, subtype='FLOAT'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'aresample=192000,alimiter=limit={lim}:attack=3:release=60:level=false,aresample={SR}', '-c:a', 'libmp3lame', '-b:a', '128k', saida], check=True)
        I, pk, lra = mm.ebur(saida)
        if abs(I + 14) <= .1 and pk <= -1.5: break
        ganho += -14 - I; lim *= 10 ** ((-1.65 - pk) / 20) if pk > -1.5 else 1
    os.remove(tmp); G = 10 ** (ganho / 20); red = np.abs(mix).max() * G / lim; vz, tr = voz * G, mu.mean(1) * G
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', saida, '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
    print(f'== {nome}: {I} LUFS · pico {pk} dBTP · LRA {lra} · {len(y) / SR:.2f} s · limitador no máximo {20 * np.log10(red):.1f} dB · vácuo no mix: {mm.vacuo(y, SR) or "nenhum"} · vácuo da trilha: {mm.vacuo(filt(tr, 150, "high")[c], SR, -50) or "nenhum"}')
    vi = [t for t, _ in VIR if t < B - 1 and t >= A - 9]; vi[0] = max(vi[0], A); L = mm.banda(vz, tr, SR, vi, B)
    f2, t2, V2 = stft(vz, SR, nperseg=2048); M2 = stft(tr, SR, nperseg=2048)[2]; h = f2 >= 200; ev, em = [(np.abs(X[h]) ** 2).sum(0) + 1e-14 for X in (V2, M2)]; pausa = ~fl & (dk[:len(fl)] < .3); db = lambda x: 10 * np.log10(x)
    for (a, b, med, _, _), (pv, pt) in zip(L, mm.PIOR):
        s = (t2 >= a) & (t2 < b); q, p = s & fl, s & pausa; no = [n for t, n in VIR if t <= a + .01][-1]
        print(f'{no:11s}{a:7.2f}  1–4k: mediana {med if q.sum() > 20 else np.nan:5.1f} · pior 2 s {pv:5.1f} em {pt:6.1f} | >200 Hz na fala {db(ev[q].sum() / em[q].sum()) if q.sum() > 20 else np.nan:5.1f} | sobe nas pausas {db(em[p].mean() / em[q].mean()) if p.sum() > 8 and q.sum() > 20 else np.nan:5.1f} | nível pausa {db(em[p].mean()) if p.sum() > 8 else np.nan:6.1f} | cortes máx. banda {banda[s].min():5.1f} geral {geral[s].min():5.1f}')
    if wav: sf.write(SAI + 'tema-trilha.wav', (mu * G).astype(np.float32), SR, subtype='PCM_24')
    return mu * G, voz * G
TRECHO = (64.0, 104.5)
if __name__ == '__main__':
    import time; os.makedirs(SAI + 'q', exist_ok=True); q = sys.argv[1] if len(sys.argv) > 1 else 'tudo'; t = time.time(); Z5 = [None] * 5
    if q in ('tema', 'tudo'): mu = monta(TEMA); print(f'composto em {time.time() - t:.0f} s'); mistura(mu, 'tema', wav=True)
    if q in ('alt1', 'tudo'): mistura(monta(Z5 + [A1_sintese, A1_gala, A1_amarelo, A1_filme, None]), 'alt1', TRECHO)
    if q in ('alt2', 'tudo'): mistura(monta(Z5 + [A2_sintese, A2_gala, A2_amarelo, A2_filme, None]), 'alt2', TRECHO)
    if q in ('trecho', 'tudo'): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(TRECHO[0]), '-to', str(TRECHO[1]), '-i', SAI + 'tema-com-voz.mp3', '-af', 'afade=t=in:d=0.25,afade=t=out:st=39.9:d=0.6', '-b:a', '128k', SAI + 'tema-trecho-com-voz.mp3'], check=True)
    print(f'{time.time() - t:.0f} s')
