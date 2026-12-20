# Vídeo 4 — 3 opções de música alegre ORIGINAL para a pausa do trailer de O Iluminado (no lugar da música do trailer
# de 2005, para não ter problema de direitos autorais). ~7,5 s: entra cheia na pausa e segue baixa sob a narração.
import numpy as np, soundfile as sf, sys, os
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(21)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def env(n, a, r):
    e = np.ones(n); A = max(1, int(a * SR)); R = max(1, int(r * SR)); e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R); return e
def add(b, x, t0, g=1.0):
    i = int(t0 * SR); j = min(len(b), i + len(x))
    if i < len(b): b[i:j] += g * x[:j - i]
ir = rng.normal(0, 1, int(1.8 * SR)) * np.exp(-np.arange(int(1.8 * SR)) / SR * 3.0); ir = lp(ir, 7000); ir /= np.sqrt(np.sum(ir ** 2))
def verb(x, w=.22): return x + w * fftconvolve(x, ir)[:len(x)]
def pluck(f, d=.6, br=4000, dec=.996):
    n = int(d * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * dec
    return lp(out, br)
def piano(f, d=.8):
    t = T(d); return sum(np.sin(2 * np.pi * f * k * t * (1 + .0003 * k * k)) * np.exp(-t * (2.2 + k)) / k for k in range(1, 9)) * env(len(t), .002, .05)
def bell(f, d=.9):
    t = T(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5)) * np.exp(-t * 3.5) * env(len(t), .001, .05)
def flute(f, d, a=.06):
    t = T(d); ff = f * (1 + .006 * np.sin(2 * np.pi * 5.5 * t)); v = np.sin(2 * np.pi * np.cumsum(ff) / SR) + .15 * np.sin(4 * np.pi * np.cumsum(ff) / SR)
    return (v + .04 * bp(rng.normal(0, 1, len(t)), f, f * 3)) * env(len(t), a, .1)
def strings(f, d, a=.15, r=.3):
    t = T(d); ph = 2 * np.pi * f * t + .015 * np.sin(2 * np.pi * 5 * t)
    return lp(sum(np.sin(ph * k + k) / k ** 1.4 for k in range(1, 12)), 5000) * env(len(t), a, r)
def clap(): t = T(.12); return bp(rng.normal(0, 1, len(t)), 900, 4000) * np.exp(-t * 40)
def kick(): t = T(.3); f = 45 + 80 * np.exp(-t * 25); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
def shaker(): t = T(.07); return bp(rng.normal(0, 1, len(t)), 5000, 11000) * np.exp(-t * 50)
def norm(x, pk=.9): return x / (np.abs(x).max() + 1e-9) * pk
def save(n, x):
    x = verb(x); f = int(.6 * SR); x[-f:] *= np.linspace(1, 0, f); x[:200] *= np.linspace(0, 1, 200)
    sf.write(f'{OUT}/{n}.wav', np.stack([norm(x), norm(x)], 1), SR); print(n)
D = 7.5
# A: violão dedilhado + palmas e bumbo (folk-pop "vida nova", de trailer feel-good)
x = np.zeros(int(D * SR)); b = 60 / 124 / 2
CH = [[52, 59, 64, 67, 71], [48, 55, 64, 67, 72], [55, 62, 67, 71, 74], [50, 57, 62, 66, 69]]
for i in range(int(D / b)):
    c = CH[(i // 8) % 4]; pat = [0, 2, 3, 4, 1, 3, 2, 4]
    add(x, pluck(hz(c[pat[i % 8]]), .7), i * b, .55 if i % 2 == 0 else .4)
    if i % 4 == 0: add(x, kick(), i * b, .5)
    if i % 4 == 2: add(x, clap(), i * b, .45)
    add(x, shaker(), i * b, .12)
mel = [(0, 76, .5), (.5, 79, .5), (1.0, 81, 1.0), (2.0, 79, .5), (2.5, 76, .5), (3.0, 74, 1.0), (4.0, 76, .5), (4.5, 79, .5), (5.0, 83, 1.0), (6.0, 81, 1.2)]
for t0, m, d in mel: add(x, strings(hz(m), d * .97, .05, .15), t0 * 60 / 124 * 1.0 * 1.94, .22)
save('alegre_A_violao_e_palmas', x)
# B: piano pop saltitante + sininhos (comédia romântica)
x = np.zeros(int(D * SR)); b = 60 / 132
CH = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
for i in range(int(D / (b / 2))):
    c = CH[(i // 4) % 4]
    if i % 2 == 0: add(x, piano(hz(c[0] - 12), .6), i * b / 2, .6)
    else: [add(x, piano(hz(n), .35), i * b / 2, .25) for n in c]
mel = [79, 81, 84, 81, 79, 76, 77, 79, 81, 79, 77, 76, 74, 76, 79, 84]
for i, m in enumerate(mel): add(x, piano(hz(m), .7), i * b / 2 * 1.0 + 0.0, .45)
for i in range(0, int(D / b), 2): add(x, bell(hz(96), .8), i * b + b / 2, .15)
save('alegre_B_piano_pop', x)
# C: orquestra leve de "família feliz": pizzicato, flauta e cordas sustentando
x = np.zeros(int(D * SR)); b = 60 / 110
CH = [[48, 55, 64], [53, 57, 65], [55, 59, 67], [48, 55, 64]]
for i in range(int(D / (b / 2))):
    c = CH[(i // 4) % 4]; add(x, pluck(hz(c[i % 3] + 12), .4, 3000, .99), i * b / 2, .4)
for k, c in enumerate(CH):
    for m in c: add(x, strings(hz(m + 12), b * 2 + .2, .3, .4), k * b * 2, .12)
fl = [(0, 79, 1.0), (1, 81, .5), (1.5, 83, .5), (2, 84, 1.5), (3.5, 83, .5), (4, 81, 1.0), (5, 79, .5), (5.5, 77, .5), (6, 76, 1.5)]
for t0, m, d in fl: add(x, flute(hz(m), d * b * .95), t0 * b, .35)
save('alegre_C_orquestra_familia', x)
