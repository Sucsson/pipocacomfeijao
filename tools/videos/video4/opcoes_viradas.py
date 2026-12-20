# Vídeo 4 — 3 opções de trilha para cada virada do miolo (originais, sintetizadas; entram, seguram e somem):
# Psicose (curiosidade sobre um clássico), Tubarão (o mar, o que não se vê), O Iluminado (o caminho contrário, estranho),
# Berberian (estúdio de som dos anos 70, analógico e inquietante).  uso: python3 opcoes_viradas.py pasta
import numpy as np, soundfile as sf, sys, os
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def env(n, a, r):
    e = np.ones(n); A = max(1, int(a * SR)); R = max(1, int(r * SR)); e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R); return e
def add(b, x, t0, g=1.0):
    i = int(t0 * SR); j = min(len(b), i + len(x))
    if i < len(b): b[i:j] += g * x[:j - i]
ir = rng.normal(0, 1, int(2.8 * SR)) * np.exp(-np.arange(int(2.8 * SR)) / SR * 2.0); ir = lp(ir, 6000); ir /= np.sqrt(np.sum(ir ** 2))
def verb(x, w=.35): return x + w * fftconvolve(x, ir)[:len(x)]
def strings(f, d, a=.3, r=.6, vib=5.0, br=4500):
    t = T(d); ph = 2 * np.pi * f * t + 0.02 * np.sin(2 * np.pi * vib * t)
    v = sum(np.sin(ph * k + k) / k ** 1.3 for k in range(1, 14)) + .6 * sum(np.sin(ph * k * 1.004) / k ** 1.3 for k in range(1, 9))
    return lp(v, br) * env(len(t), a, r)
def pizz(f, d=.5):
    t = T(d); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (8 + 3 * k)) / k for k in range(1, 7)) * env(len(t), .002, .05)
def piano(f, d=1.5):
    t = T(d); return sum(np.sin(2 * np.pi * f * k * t * (1 + .0004 * k * k)) * np.exp(-t * (1.5 + k)) / k for k in range(1, 9)) * env(len(t), .002, .1)
def celesta(f, d=1.2):
    t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 8)) * np.exp(-t * 3) * env(len(t), .001, .1)
def saw(f, d, det=0):
    t = T(d); return sum(np.sin(2 * np.pi * f * (1 + det) * k * t) / k for k in range(1, 20))
def synth(f, d, cut=1200, a=.02, r=.2):
    return lp(saw(f, d, .003) + saw(f, d, -.004), cut) * env(int(d * SR), a, r)
def drum(d=.5, f0=90, f1=40):
    t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 20); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
def hat(): t = T(.06); return bp(rng.normal(0, 1, len(t)), 6000, 12000) * np.exp(-t * 80)
def norm(x, pk=.9): return x / (np.abs(x).max() + 1e-9) * pk
def save(n, x):
    x = verb(x); f = int(.8 * SR); x[-f:] *= np.linspace(1, 0, f); x[:200] *= np.linspace(0, 1, 200)
    sf.write(f'{OUT}/{n}.wav', np.stack([norm(x), norm(x)], 1), SR); print(n)
D = 7.0
# ---------- PSICOSE: "você conhece a cena do chuveiro" (clássico, suspense elegante) ----------
x = np.zeros(int(D * SR))        # A: cordas em ostinato nervoso (preto e branco, anos 60)
for i in range(int(D / .2)):
    m = [62, 65, 62, 66][(i // 2) % 4]; add(x, strings(hz(m), .18, .01, .05, br=5000), i * .2, .5 if i % 2 == 0 else .3)
add(x, strings(hz(38), D, 1.0, 1.0), 0, .4)
save('psicose_A_cordas_nervosas', x)
x = np.zeros(int(D * SR))        # B: piano grave + gotas (água do chuveiro)
for i, m in enumerate([50, 53, 49, 50, 53, 56]): add(x, piano(hz(m), 1.6), i * 1.05, .7)
for i in range(28): add(x, celesta(hz(rng.integers(84, 96)), .4), rng.uniform(0, D - .5), .12)
save('psicose_B_piano_e_gotas', x)
x = np.zeros(int(D * SR))        # C: cordas agudas sustentadas em dissonância crescendo (tensão pura)
t = T(D)
for m in (79, 80, 86): add(x, strings(hz(m), D, 2.0, .4, vib=6) * np.linspace(.2, 1, len(t)), 0, .35)
add(x, strings(hz(43), D, 1.5, .5), 0, .5)
save('psicose_C_cordas_agudas', x)
# ---------- TUBARÃO: "quinze anos depois", o mar, o que não aparece ----------
x = np.zeros(int(D * SR))        # A: metais graves e mar aberto (aventura sombria)
for t0, ch in [(0, [41, 48, 53]), (2.3, [39, 46, 51]), (4.6, [38, 45, 50])]:
    for m in ch: add(x, lp(saw(hz(m), 2.3, .002), 900) * env(int(2.3 * SR), .25, .6), t0, .4)
add(x, lp(rng.normal(0, 1, int(D * SR)), 500) * (.5 + .5 * np.sin(2 * np.pi * .25 * T(D))), 0, .12)
save('tubarao_A_metais_e_mar', x)
x = np.zeros(int(D * SR))        # B: harpa e cordas subaquáticas (calmo demais, desconfortável)
for i, m in enumerate([57, 60, 64, 67, 72, 67, 64, 60, 57, 60, 64, 69]): add(x, pizz(hz(m), 1.0), i * .55, .5)
add(x, lp(strings(hz(45), D, 1.2, 1.0), 700), 0, .5)
save('tubarao_B_harpa_submersa', x)
x = np.zeros(int(D * SR))        # C: tambor grave de batida de coração + boia (sino distante de navio)
for i in range(int(D / .9)): add(x, drum(.6, 70, 32), i * .9, 1.0)
for t0 in (.4, 3.6): add(x, celesta(hz(64), 2.5) + .5 * celesta(hz(71), 2.5), t0, .35)
save('tubarao_C_coracao_e_boia', x)
# ---------- O ILUMINADO: "dá pra fazer o caminho contrário" (estranho, hotel vazio) ----------
x = np.zeros(int(D * SR))        # A: sintetizador grave solene (clima de hotel isolado)
for t0, m in [(0, 38), (1.75, 41), (3.5, 36), (5.25, 34)]:
    add(x, synth(hz(m), 1.9, 600, .3, .5), t0, .6); add(x, synth(hz(m + 12), 1.9, 1400, .3, .5), t0, .25)
save('iluminado_A_sintetizador_solene', x)
x = np.zeros(int(D * SR))        # B: valsa de salão antiga, levemente desafinada (o baile dos anos 20)
b = .5
for i in range(int(D / b)):
    c = [[57, 60, 64], [55, 59, 62], [57, 60, 64], [52, 56, 59]][(i // 3) % 4]
    if i % 3 == 0: add(x, piano(hz(c[0] - 12), .9), i * b, .5)
    else: [add(x, piano(hz(n) * 1.006, .5), i * b, .18) for n in c]
mel = [76, 74, 72, 71, 72, 76, 81, 79, 77, 76, 74, 72, 71, 69]
for i, m in enumerate(mel): add(x, strings(hz(m), .9, .05, .3, vib=4) , i * .5, .25)
x = lp(x, 3500)   # som de gramofone
save('iluminado_B_valsa_do_salao', x)
x = np.zeros(int(D * SR))        # C: vozes graves em cluster subindo (coro estranho)
t = T(D)
for k, m in enumerate((45, 46, 50, 51)):
    f = hz(m) * (1 + .02 * np.sin(2 * np.pi * (.2 + .05 * k) * t))
    v = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) * np.exp(-h * .5) for h in range(1, 7))
    add(x, bp(v, 300, 2500) * env(len(t), 1.5 + .3 * k, .8), 0, .3)
save('iluminado_C_coro_estranho', x)
# ---------- BERBERIAN: o estúdio de som dos anos 70 (analógico, inquietante, giallo) ----------
x = np.zeros(int(D * SR))        # A: baixo de giallo + chimbal + órgão (anos 70 italianos)
for i in range(int(D / .25)):
    m = [40, 40, 52, 40, 43, 40, 50, 47][i % 8]; add(x, lp(saw(hz(m), .22), 800) * env(int(.22 * SR), .005, .08), i * .25, .5)
    add(x, hat(), i * .25, .25 if i % 2 else .1)
for t0, ch in [(0, [64, 67, 71]), (2.0, [62, 65, 69]), (4.0, [60, 64, 67])]:
    for m in ch: add(x, synth(hz(m), 2.0, 2500, .05, .3), t0, .12)
save('berberian_A_giallo_anos70', x)
x = np.zeros(int(D * SR))        # B: fita magnética: tom que oscila, chiado e cliques de rolo
t = T(D); f = hz(57) * (1 + .03 * np.sin(2 * np.pi * .7 * t))
add(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * .25, 0, .6)
add(x, bp(rng.normal(0, 1, len(t)), 3000, 9000), 0, .05)
for t0 in np.arange(.3, D, .8): add(x, bp(rng.normal(0, 1, 600), 2000, 6000) * np.exp(-np.arange(600) / 80), t0, .5)
save('berberian_B_fita_magnetica', x)
x = np.zeros(int(D * SR))        # C: coro feminino sussurrado + cravo (gótico italiano)
for i, m in enumerate([69, 72, 76, 75, 72, 69, 68, 71]):
    t2 = T(.8); add(x, sum(np.sin(2 * np.pi * hz(m) * k * t2) * np.exp(-t2 * (6 + 2 * k)) / k for k in range(1, 9)), i * .8, .45)
for m in (57, 60, 64):
    tt = T(D); fv = hz(m) * (1 + .006 * np.sin(2 * np.pi * 5 * tt))
    add(x, bp(sum(np.sin(2 * np.pi * np.cumsum(fv * h) / SR) / h for h in range(1, 6)), 400, 3000) * env(len(tt), 1.0, 1.0), 0, .15)
save('berberian_C_coro_e_cravo', x)
