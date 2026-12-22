# Vídeo 6 · três propostas de trilha (síntese própria, sem crédito do ElevenLabs).
# Cada proposta cobre o vídeo inteiro com uma música por virada (gancho, Aftersun, À Procura, A Vida é Bela,
# síntese, Tokyo Sonata, reflexão, final), trocando por fusão. uso: python3 trilhas6.py A|B|C saida.wav
import sys, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
# viradas no tempo da narração emendada (16h12 de 21/12): mesmas do vídeo, via r() do video6.py
VIR = [(0.0, 'gancho'), (12.9, 'aftersun'), (34.8, 'procura'), (60.51, 'vidabela'), (87.01, 'sintese'),
       (97.78, 'tokyo'), (128.80, 'reflexao'), (142.10, 'final')]
FIM = 157.90
# R = combinação recomendada pelo Agente 09: A onde a cor carrega a ideia, C onde a fala é densa
RECOM = {'gancho': 'A', 'aftersun': 'A', 'sintese': 'C', 'tokyo': 'A', 'procura': 'C', 'vidabela': 'C', 'reflexao': 'C', 'final': 'C'}
def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def m(s):  # 'A3', 'F#4', 'Bb2'
    k = NOTE[s[0]]; i = 1
    if s[1] in '#b': k += 1 if s[1] == '#' else -1; i = 2
    return 12 * (int(s[i:]) + 1) + k
def ch(*ns): return [m(n) for n in ns]

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
rng = np.random.default_rng(6)

# ---------------- instrumentos ----------------
def piano(n, dur, vel=0.6, bright=1.0):
    L = int((dur + 2.5) * SR); t = np.arange(L) / SR; f = hz(n); y = np.zeros(L)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 16000: break
        dec = 0.9 + 2.2 * (60 / n) ** 2 / k ** 0.7
        y += (vel ** (1 + 0.15 * k * (1.2 - bright))) / k ** 1.15 * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6)) * np.exp(-t / dec)
    rel = np.clip((dur + 0.25 - t) / 0.25, 0, 1); y *= np.where(t > dur, rel, 1)
    att = np.clip(t / 0.004, 0, 1); ham = rng.standard_normal(L) * np.exp(-t / 0.01) * 0.02 * vel
    return (y * att + ham) * 0.5
def rhodes(n, dur, vel=0.5):
    L = int((dur + 1.8) * SR); t = np.arange(L) / SR; f = hz(n)
    mod = np.sin(2 * np.pi * f * t) * (1.6 * vel) * np.exp(-t / 0.35)
    y = np.sin(2 * np.pi * f * t + mod) * np.exp(-t / 1.6) + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.6)
    y *= np.where(t > dur, np.clip((dur + 0.4 - t) / 0.4, 0, 1), 1) * np.clip(t / 0.003, 0, 1)
    return y * vel * 0.45
def caixa(n, dur, vel=0.5):   # caixa de música
    L = int(2.2 * SR); t = np.arange(L) / SR; f = hz(n)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.9) + 0.35 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / 0.25) + 0.15 * np.sin(2 * np.pi * f * 6.1 * t) * np.exp(-t / 0.1)
    return y * vel * 0.35 * np.clip(t / 0.002, 0, 1)
def cordas(ns, dur, vel=0.4, att=1.2, bright=2500, det=0.12):
    L = int((dur + 2.0) * SR); t = np.arange(L) / SR; y = np.zeros(L)
    for n in ns:
        for d in (-det, 0, det):
            f = hz(n) * 2 ** (d / 12) * (1 + 0.002 * np.sin(2 * np.pi * 5.2 * t + rng.uniform(0, 6)))
            ph = np.cumsum(f) / SR; y += 2 * (ph % 1) - 1
    y = lp(y, bright, 2) / (len(ns) * 3)
    env = np.clip(t / att, 0, 1) * np.where(t > dur, np.clip((dur + 1.6 - t) / 1.6, 0, 1), 1)
    return y * env * vel
def pad(ns, dur, vel=0.35, att=2.0):
    L = int((dur + 3.0) * SR); t = np.arange(L) / SR; y = np.zeros(L)
    for n in ns:
        for d in (-0.07, 0.07):
            y += np.sin(2 * np.pi * hz(n) * 2 ** (d / 12) * t) + 0.3 * np.sin(2 * np.pi * hz(n) * 2 * t)
    env = np.clip(t / att, 0, 1) * np.where(t > dur, np.clip((dur + 2.5 - t) / 2.5, 0, 1), 1)
    return y / len(ns) * env * vel * 0.5
def drone(n, dur, vel=0.3):
    L = int(dur * SR); t = np.arange(L) / SR
    y = np.sin(2 * np.pi * hz(n) * t) + 0.6 * np.sin(2 * np.pi * hz(n) * 1.003 * t) + 0.3 * np.sin(2 * np.pi * hz(n + 12) * t)
    return y * vel * 0.4 * (0.75 + 0.25 * np.sin(2 * np.pi * 0.12 * t))
def pulso(n, dur, vel=0.4):   # baixo curto, batida de coração
    L = int(0.6 * SR); t = np.arange(L) / SR
    return np.sin(2 * np.pi * hz(n) * t * (1 + 0.5 * np.exp(-t / 0.02))) * np.exp(-t / 0.18) * vel

class Pista:
    def __init__(s, dur): s.y = np.zeros((int((dur + 6) * SR), 2))
    def add(s, t, sig, g=1.0, pan=0.0):
        i = int(t * SR); sig = sig[:max(0, len(s.y) - i)]
        s.y[i:i + len(sig), 0] += sig * g * (1 - pan) ** 0.5; s.y[i:i + len(sig), 1] += sig * g * (1 + pan) ** 0.5
def reverb(x, sec=2.6, wet=0.35, damp=5000):
    L = int(sec * SR); t = np.arange(L) / SR
    ir = np.stack([lp(rng.standard_normal(L), damp) * np.exp(-t / (sec / 5)) for _ in range(2)], 1); ir /= np.abs(ir).sum(0) ** 0.5 * 4
    w = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    return x * (1 - wet) + w * wet * 6

# ---------------- seções ----------------
def secao(op, nome, dur):
    oit = 12
    if op == 'R':
        op = RECOM[nome]; oit = 0      # no Tokyo a melodia desce uma oitava
    P = Pista(dur)
    if nome == 'gancho':
        P.add(0, drone(m('D2'), dur + 1, 0.5))
        notas = ['D3', 'A3', 'F3', 'E3'] if op != 'C' else ['A2', 'D3', 'C3', 'A2']
        for i, tt in enumerate(np.arange(0.4, dur, 2.6)):
            if op == 'B': P.add(tt, cordas([m(notas[i % 4]) - 12, m(notas[i % 4])], 2.4, 0.35, att=0.6, bright=1200))
            else: P.add(tt, piano(m(notas[i % 4]), 2.2, 0.55, 0.6), 0.9, -0.2)
        for tt in np.arange(0.8, dur, 0.83 if op == 'C' else 1.66): P.add(tt, pulso(m('D1'), 0.4, 0.35))
    elif nome == 'aftersun':        # ternura de férias que esconde tristeza
        prog = [ch('D3', 'F#3', 'A3', 'C#4'), ch('G2', 'B3', 'D4', 'F#4'), ch('B2', 'D4', 'F#4', 'A4'), ch('G2', 'B3', 'D4', 'A4')]
        bpm = 76; b = 60 / bpm
        for k, tt in enumerate(np.arange(0, dur, 4 * b)):
            c = prog[k % 4]
            if op == 'A':
                for j, n in enumerate([c[0], c[1], c[2], c[3], c[2], c[1], c[2], c[3]]): P.add(tt + j * b / 2, rhodes(n + 12 * (j > 3), b, 0.45), 1, 0.3 * (j % 2 - .5))
                P.add(tt, rhodes(c[0] - 12, 4 * b, 0.4))
            elif op == 'B':
                P.add(tt, cordas(c, 4 * b, 0.35, att=1.0, bright=2200)); P.add(tt, piano(c[3] + 12, b * 2, 0.35, 0.9), 0.8, 0.4)
                P.add(tt + 2 * b, piano(c[2] + 12, b * 2, 0.3, 0.9), 0.8, -0.3)
            else:
                P.add(tt, pad(c, 4 * b, 0.45, att=0.8))
                for j in range(8): P.add(tt + j * b / 2, piano(c[(j * 3) % 4] + 12, b / 2, 0.28, 0.5), 0.8, 0.5 * np.sin(j))
    elif nome == 'procura':          # aperto e luta
        prog = [ch('A2', 'C4', 'E4'), ch('F2', 'A3', 'C4'), ch('C3', 'E4', 'G4'), ch('G2', 'B3', 'D4')]
        bpm = 92; b = 60 / bpm
        for k, tt in enumerate(np.arange(0, dur, 4 * b)):
            c = prog[k % 4]; cres = 0.6 + 0.4 * min(1, tt / dur * 1.6)
            if op in 'AC':
                for j in range(8): P.add(tt + j * b / 2, piano(c[1 + j % 2] + (12 if op == 'A' else 0), b / 2, 0.42 * cres, 0.8 if op == 'A' else 0.4), 1, 0.4 * (j % 2 - .5))
                P.add(tt, cordas([c[0], c[0] + 12], 4 * b, 0.35 * cres, att=0.8, bright=1500))
            else:
                for j in range(8): P.add(tt + j * b / 2, cordas([c[0] + 12], b / 2 * 0.8, 0.45 * cres, att=0.02, bright=3000))
                P.add(tt, cordas(c[1:], 4 * b, 0.3 * cres, att=1.0, bright=2400))
            P.add(tt, pulso(c[0] - 12, 0.3, 0.3)); P.add(tt + 2 * b, pulso(c[0] - 12, 0.3, 0.25))
    elif nome == 'vidabela':         # valsa agridoce
        prog = [ch('C3', 'E4', 'G4'), ch('A2', 'C4', 'E4'), ch('F2', 'A3', 'C4'), ch('G2', 'B3', 'D4')]
        mel = ['E5', 'G5', 'C6', 'B5', 'A5', 'E5', 'A5', 'G5', 'F5', 'A5', 'C6', 'A5', 'G5', 'D5', 'B4', 'D5']
        bpm = 132; b = 60 / bpm
        for k, tt in enumerate(np.arange(0, dur, 3 * b)):
            c = prog[(k // 2) % 4]
            for j in range(3):
                n = mel[(k * 3 + j) % len(mel)] if j != 1 or k % 2 == 0 else None
                if op == 'A' and n: P.add(tt + j * b, caixa(m(n), b, 0.55), 1, 0.2)
                if op == 'B' and n: P.add(tt + j * b, piano(m(n), b, 0.4, 1.0), 0.9, 0.2)
                if op == 'C' and n: P.add(tt + j * b, caixa(m(n) - 12, b, 0.5), 1, 0.2)
            if k % 2 == 0:
                if op == 'B': P.add(tt, cordas([c[0]], 6 * b, 0.4, att=0.4, bright=1200))
                else: P.add(tt, pad([c[0] + 12, c[1], c[2]], 6 * b, 0.3, att=0.6))
            P.add(tt, piano(c[0], b, 0.3, 0.5), 0.8)
            P.add(tt + b, piano(c[1], b, 0.2, 0.5), 0.7, -0.3); P.add(tt + 2 * b, piano(c[2], b, 0.2, 0.5), 0.7, 0.3)
    elif nome == 'sintese':          # revelação que cresce
        prog = [ch('F2', 'A3', 'C4', 'E4'), ch('G2', 'B3', 'D4', 'G4'), ch('A2', 'C4', 'E4', 'A4')]
        seg = dur / 3
        for k, c in enumerate(prog):
            v = 0.3 + 0.12 * k
            if op == 'C': P.add(k * seg, pad(c, seg, v + 0.1, att=1.0))
            else: P.add(k * seg, cordas(c + [c[0] + 12], seg, v, att=1.2, bright=1800 + 700 * k))
            if op != 'B': P.add(k * seg, piano(c[-1] + 12, seg, 0.4, 0.9), 0.8)
    elif nome == 'tokyo':            # piano frio e esparso, a sonata
        P.add(0, (pad(ch('E2', 'B2'), dur, 0.35, att=3) if op != 'B' else cordas(ch('E2', 'B2', 'G3'), dur, 0.22, att=3, bright=900)))
        frase = ['B4', 'G4', 'E4', 'F#4', 'D4', 'E4', 'B3', None, 'C5', 'B4', 'G4', 'A4', 'F#4', None, 'E4', None]
        b = 60 / 58
        # as 5 primeiras notas caem quando as teclas afundam na abertura (98,13 · 98,53 · 98,93 · 99,38 · 100,08 s;
        # a seção começa em 97,70 − 0,40 de fusão); a última, a tecla que não volta, é abafada
        t_teclas = [0.83, 1.23, 1.63, 2.08, 2.78]
        for k, tt in enumerate(t_teclas + list(np.arange(2.78 + b, dur - 1, b))):
            n = frase[k % len(frase)]
            if n:
                if op == 'A': P.add(tt, piano(m(n) + oit, (0.35 if k == 4 else b * 1.5), (0.28 if k == 4 else 0.42), (0.4 if k == 4 else 1.0)), 1, 0.3 * np.sin(k))
                elif op == 'B': P.add(tt, cordas([m(n) + 12], b * 1.2, 0.22, att=0.3, bright=4000, det=0.03))
                else: P.add(tt, rhodes(m(n) + 12, b * 1.2, 0.45), 1, 0.3 * np.sin(k))
            if k % 4 == 0: P.add(tt, piano(m('E2') if (k // 4) % 2 == 0 else m('C2'), 4 * b, 0.35, 0.4), 0.8)
    elif nome == 'reflexao':         # calor e emoção
        prog = [ch('D3', 'F#3', 'A3', 'D4'), ch('A2', 'E3', 'A3', 'C#4'), ch('B2', 'F#3', 'B3', 'D4'), ch('G2', 'D3', 'G3', 'B3')]
        b = 60 / 64; mel = ['F#5', 'E5', 'D5', 'B4', 'A4', 'B4', 'D5', 'E5']
        for k, tt in enumerate(np.arange(0, dur, 4 * b)):
            c = prog[k % 4]
            if op == 'C': P.add(tt, pad(c, 4 * b, 0.45, att=1.0))
            else: P.add(tt, cordas(c, 4 * b, 0.32 + 0.05 * k, att=1.0, bright=2000))
            for j in range(2): P.add(tt + j * 2 * b, piano(m(mel[(2 * k + j) % 8]), 2 * b, 0.42, 0.9), 0.9, 0.2)
            P.add(tt, piano(c[0] - 12, 4 * b, 0.35, 0.5))
    elif nome == 'final':            # resolve na luz
        c = ch('D3', 'A3', 'D4', 'F#4', 'A4')
        if op == 'C': P.add(0, pad(c, dur, 0.45, att=1.0))
        else: P.add(0, cordas(c, dur, 0.35, att=1.5, bright=2600))
        for j, n in enumerate(['A4', 'D5', 'F#5', 'A5', 'D6']): P.add(4.85 + j * 0.1, (caixa(m(n), 0.3, 0.4) if op == 'A' else piano(m(n), 0.3, 0.34, 1.0)), 1, 0.3 * (j - 2) / 2)   # arpejo na pausa 146,45–146,95 (B1)
    return P.y

def proposta(op):
    out = np.zeros((int((FIM + 4) * SR), 2))
    FX = 0.8
    for i, (t0, nome) in enumerate(VIR):
        t1 = VIR[i + 1][0] if i + 1 < len(VIR) else FIM
        y = secao(op, nome, t1 - t0 + FX)
        y = reverb(y, 3.2 if nome in ('tokyo', 'gancho', 'reflexao') else 2.2, 0.45 if nome == 'tokyo' else 0.32)
        L = int((t1 - t0 + FX) * SR); y = y[:L]
        e = np.ones(L); fi = int(FX * SR); cv = np.linspace(0, np.pi / 2, fi)
        if i: e[:fi] = np.sin(cv)                 # fusão de potência constante (C7)
        e[-fi:] *= np.cos(cv)
        y *= e[:, None]
        i0 = int(max(0, t0 - FX / 2) * SR); out[i0:i0 + L] += y[:len(out) - i0]
    out = hp(out.T, 35).T
    out /= np.abs(out).max() + 1e-9
    return out[:int(FIM * SR)] * 0.9

if __name__ == '__main__':
    op, dst = sys.argv[1], sys.argv[2]
    sf.write(dst, proposta(op).astype(np.float32), SR)
    print('ok', op, dst)
