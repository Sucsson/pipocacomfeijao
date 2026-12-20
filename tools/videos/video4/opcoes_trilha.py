# Vídeo 4 — 3 opções de trilha para cada momento da abertura (originais, sintetizadas):
# suspense alto (Ferris correndo), comédia (mesma cena depois do rebobinar) e terror (balanço vazio).
# uso: python3 opcoes_trilha.py pasta_saida
import numpy as np, soundfile as sf, sys, os
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(4)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def env(n, a, r):
    e = np.ones(n); A = max(1, int(a * SR)); R = max(1, int(r * SR)); e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R); return e
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR); j = min(len(buf), i + len(x))
    if i < len(buf): buf[i:j] += g * x[:j - i]
ir = rng.normal(0, 1, int(2.6 * SR)) * np.exp(-np.arange(int(2.6 * SR)) / SR * 2.2); ir = lp(ir, 6000); ir /= np.sqrt(np.sum(ir ** 2))
def verb(x, w=.3): return x + w * fftconvolve(x, ir)[:len(x)]
def saw(f, d, det=0.0):
    t = T(d); v = 0
    for k in range(1, 18): v = v + np.sin(2 * np.pi * f * (1 + det) * k * t) / k
    return v
def strings(f, d, a=.08, r=.2, vib=5.0):
    t = T(d); ph = 2 * np.pi * f * t + 0.004 * f / vib * np.sin(2 * np.pi * vib * t) * 2 * np.pi
    v = sum(np.sin(ph * k + k) / k ** 1.3 for k in range(1, 14))
    v = v + 0.6 * sum(np.sin(ph * k * 1.003) / k ** 1.3 for k in range(1, 10))
    return lp(v, 4500) * env(len(t), a, r)
def pluck(f, d=.35, br=3000):
    n = int(d * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * .996
    return lp(out, br)
def kick(d=.5, f0=110, f1=40):
    t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 18); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
def noiseburst(d, a, b, dec): t = T(d); return bp(rng.normal(0, 1, len(t)), a, b) * np.exp(-t * dec)
def braam(f, d=2.2):
    t = T(d); v = saw(f, d, .002) + saw(f * 1.5, d, -.003) * .6 + saw(f / 2, d) * .8
    return lp(v, 900) * np.exp(-t * 1.2) * env(len(t), .01, .6)
def piano(f, d=.6):
    t = T(d); v = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k * k)) * np.exp(-t * (2 + k)) / k for k in range(1, 9))
    return v * env(len(t), .002, .05)
def mbox(f, d=1.2):
    t = T(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 4.07 * t) * np.exp(-t * 6)) * np.exp(-t * 2.4) * env(len(t), .001, .1)
def norm(x, pk=.9): return x / (np.abs(x).max() + 1e-9) * pk
def save(name, x, fade=.4):
    x = verb(x, .25); n = int(fade * SR); x[-n:] *= np.linspace(1, 0, n); x[:200] *= np.linspace(0, 1, 200)
    sf.write(f'{OUT}/{name}.wav', np.stack([norm(x), norm(x)], 1), SR); print(name)

# ---------- SUSPENSE ALTO (perseguição) ----------
D = 7.0
# A: ostinato de cordas em semicolcheias + pulso grave + subida
x = np.zeros(int(D * SR)); bpm = 150; s16 = 60 / bpm / 4
seq = [45, 45, 52, 45, 45, 53, 45, 52]
for i in range(int(D / s16)):
    m = seq[i % 8] + (2 if i * s16 > 3.6 else 0)
    add(x, strings(hz(m + 12), s16 * .9, .005, .03) * (1.0 if i % 4 == 0 else .7), i * s16, .35)
for i in range(int(D / (s16 * 4))): add(x, kick(.4, 90, 38), i * s16 * 4, .9)
add(x, strings(hz(69), D, 1.5, .5) * np.linspace(.2, 1, int(D * SR)), 0, .25)
add(x, braam(hz(33), 2.5), 0, .7); add(x, braam(hz(35), 2.5), 3.6, .7)
save('suspense_A_cordas_perseguicao', x)
# B: batida de coração + metais graves + trêmulo
x = np.zeros(int(D * SR)); beat = .5
for i in range(int(D / beat)):
    add(x, kick(.3, 70, 35), i * beat, 1.0); add(x, kick(.25, 60, 32), i * beat + .16, .6)
for t0, m in [(0, 36), (1.75, 37), (3.5, 36), (5.25, 39)]: add(x, braam(hz(m), 1.9), t0, .8)
t = T(D); trem = (0.6 + 0.4 * np.sin(2 * np.pi * 12 * t)) * np.linspace(.2, 1, len(t))
add(x, (strings(hz(76), D, .5, .4) + strings(hz(77), D, .5, .4)) * trem, 0, .22)
save('suspense_B_coracao_metais', x)
# C: relógio + baixo pulsante sintético + crescendo
x = np.zeros(int(D * SR))
for i in range(int(D / .25)): add(x, noiseburst(.03, 3000, 8000, 120), i * .25, .5 if i % 2 else .8)
for i in range(int(D / .125)):
    m = 33 if (i // 16) % 2 == 0 else 34
    add(x, lp(saw(hz(m), .11), 500 + 1500 * i / (D / .125)) * env(int(.11 * SR), .003, .04), i * .125, .5)
add(x, lp(rng.normal(0, 1, int(D * SR)), 2000) * np.linspace(0, 1, int(D * SR)) ** 3, 0, .15)
add(x, braam(hz(29), 3), 4.0, .9)
save('suspense_C_relogio_sintetizador', x)

# ---------- COMÉDIA (mesma cena, ele só está atrasado) ----------
D = 6.0
# A: pizzicato saltitante + fagote (estilo desenho animado)
x = np.zeros(int(D * SR)); b = 60 / 168
mel = [72, 76, 79, 76, 77, 74, 71, 74, 72, 76, 79, 84, 83, 79, 77, 74]
for i in range(int(D / (b / 2))):
    add(x, pluck(hz(mel[i % 16]), .25, 3500), i * b / 2, .7)
    if i % 2 == 0: add(x, lp(saw(hz([48, 43][(i // 4) % 2]), b * .45), 700) * env(int(b * .45 * SR), .01, .08), i * b / 2, .35)
save('comedia_A_pizzicato_desenho', x)
# B: piano ragtime (stride)
x = np.zeros(int(D * SR)); b = 60 / 190
ch = [[60, 64, 67], [60, 64, 67], [58, 62, 65], [55, 59, 62]]; ml = [76, 79, 81, 79, 76, 74, 72, 74, 76, 77, 79, 76, 74, 71, 72, 72]
for i in range(int(D / b)):
    c = ch[(i // 4) % 4]
    add(x, piano(hz(c[0] - 24 + (7 if i % 4 == 2 else 0)), .35), i * b, .6) if i % 2 == 0 else [add(x, piano(hz(n), .3), i * b, .3) for n in c]
    add(x, piano(hz(ml[i % 16]), .4), i * b, .55)
    if i % 2: add(x, piano(hz(ml[(i + 3) % 16]), .2), i * b + b / 2, .35)
save('comedia_B_piano_ragtime', x)
# C: assobio + ukulele (leve e bobinho)
x = np.zeros(int(D * SR)); b = 60 / 132
for i in range(int(D / (b / 2))):
    c = [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [60, 64, 67, 72]][(i // 8) % 4]
    for k, n in enumerate(c): add(x, pluck(hz(n), .3, 5000), i * b / 2 + k * .012, .25 if i % 2 else .35)
wh = [(0, 79, .5), (.5, 81, .25), (.75, 79, .25), (1.0, 76, .9), (2.1, 84, .4), (2.5, 83, .25), (2.75, 81, .25), (3.0, 79, 1.0), (4.2, 76, .3), (4.5, 77, .3), (4.8, 79, .9)]
for t0, m, d in wh:
    tt = T(d); f = hz(m) * (1 + .01 * np.sin(2 * np.pi * 6 * tt))
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) + .05 * bp(rng.normal(0, 1, len(tt)), hz(m), hz(m) * 2)
    add(x, w * env(len(tt), .03, .08), t0 * b / (60 / 132) * 1.0, .35)
save('comedia_C_assobio_ukulele', x)

# ---------- TERROR (balanço vazio, alguém que você não vê) ----------
D = 8.0
# A: caixinha de música desafinada + zumbido grave
x = np.zeros(int(D * SR)); mel = [76, 74, 72, 71, 72, 74, 76, 76, 79, 77, 76, 74]
for i, m in enumerate(mel):
    det = 1 + .012 * i / len(mel) * (-1 if i % 2 else 1)
    add(x, mbox(hz(m) * det, 1.4), .2 + i * .52 * (1 + i * .02), .5)
t = T(D); add(x, (np.sin(2 * np.pi * 41 * t) + .5 * np.sin(2 * np.pi * 43.3 * t)) * np.linspace(0, 1, len(t)), 0, .5)
save('terror_A_caixinha_de_musica', x)
# B: rangido de cordas (glissandos) + cluster dissonante
x = np.zeros(int(D * SR)); t = T(D)
for f0, f1, g in [(hz(64), hz(65), .3), (hz(70), hz(69), .25), (hz(75), hz(76.5), .2)]:
    f = np.linspace(f0, f1, len(t)); v = np.sin(2 * np.pi * np.cumsum(f) / SR + 3 * np.sin(2 * np.pi * 0.3 * t))
    add(x, bp(v + .3 * rng.normal(0, 1, len(t)) * .2, 200, 6000) * np.linspace(.35, 1, len(t)), 0, g)
for k in range(4):  # rangido seco, como corrente de balanço
    tt = T(.6); f = 900 + 300 * np.sin(np.linspace(0, np.pi, len(tt)))
    cr = np.sign(np.sin(2 * np.pi * np.cumsum(f / 18) / SR)) * bp(rng.normal(0, 1, len(tt)), 1200, 4000)
    add(x, cr * env(len(tt), .05, .2), .6 + k * 1.9, .25)
add(x, braam(hz(28), 3.5), 4.5, .12)
save('terror_B_cordas_rangendo', x)
# C: grave subindo + sussurro de ar + batida seca no fim
x = np.zeros(int(D * SR)); t = T(D)
f = 30 + 25 * (t / D) ** 2; add(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(.2, 1, len(t)), 0, .6)
air = bp(rng.normal(0, 1, len(t)), 400, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * t)) ** 2
add(x, air, 0, .18)
rev = (strings(hz(62), 2.5, 2.2, .05) + strings(hz(63), 2.5, 2.2, .05))
add(x, rev, 4.6, .4); add(x, kick(1.2, 60, 25) + noiseburst(1.2, 60, 400, 4), 7.1, 1.0)
save('terror_C_grave_e_batida', x)
