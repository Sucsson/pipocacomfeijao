# Vídeo 5 — 3 opções de trilha (originais, sintetizadas) para cada virada:
# gancho na mesa de pôquer, mão do Disney (1937), mão do Stallone (1976), mão do Coppola (2024) e o milionário (mistério).
# uso: python3 opcoes5.py pasta_saida
import numpy as np, soundfile as sf, sys, os, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(9)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def env(n, a, r):
    e = np.ones(n); A = max(1, int(a * SR)); R = max(1, int(r * SR)); e[:A] = np.linspace(0, 1, min(A, n)); e[-R:] *= np.linspace(1, 0, min(R, n)); return e
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += g * x[:j - i]
ir = rng.normal(0, 1, int(2.4 * SR)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.4); ir = lp(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2))
def verb(x, w=.3): return x + w * fftconvolve(x, ir)[:len(x)]
def tone(f, d, harm=((1, 1),), dec=3.0, a=.005, r=.05):
    n = int(d * SR); t = np.arange(n) / SR; v = sum(g * np.sin(2 * np.pi * f * k * t) for k, g in harm)
    return v * np.exp(-t * dec) * env(n, a, r)
def saw(f, d, det=0.0):
    t = T(d); return sum(np.sin(2 * np.pi * f * (1 + det) * k * t) / k for k in range(1, 16))
def strings(f, d, a=.08, r=.2, vib=5.0):
    t = T(d); ph = 2 * np.pi * f * t + 0.02 * np.sin(2 * np.pi * vib * t)
    v = sum(np.sin(ph * k + k) / k ** 1.3 for k in range(1, 12)) + .6 * sum(np.sin(ph * k * 1.003) / k ** 1.3 for k in range(1, 9))
    return lp(v, 4500) * env(len(t), a, r)
def brass(f, d, a=.05, r=.15, br=2500):
    t = T(d); v = saw(f, d, .001) + .7 * saw(f, d, -.002)
    return lp(v, br) * env(len(t), a, r) * (1 + .03 * np.sin(2 * np.pi * 5 * t))
def piano(f, d=.6):
    t = T(d); v = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k * k)) * np.exp(-t * (2 + k)) / k for k in range(1, 9))
    return v * env(len(t), .002, .05)
def pizz(f): return lp(tone(f, .35, ((1, 1), (2, .5), (3, .25), (4, .1)), 14, .002, .03), 2500)
def bell(f, d=1.4): return tone(f, d, ((1, 1), (2.76, .35), (5.4, .12)), 3.5)
def mbox(f, d=1.2):
    t = T(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 4.07 * t) * np.exp(-t * 6)) * np.exp(-t * 2.4) * env(len(t), .001, .1)
def ubass(f, d):   # contrabaixo acústico
    return lp(tone(f, d, ((1, 1), (2, .45), (3, .15)), 4, .008, .06), 600)
def kick(d=.45, f0=110, f1=42):
    t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 18); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
def snare(d=.2): t = T(d); return bp(rng.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t * 22) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * .4
def hat(d=.05, g=1): t = T(d); return bp(rng.normal(0, 1, len(t)), 6000, 12000) * np.exp(-t * 90) * g
def brush(d=.15): t = T(d); return bp(rng.normal(0, 1, len(t)), 2000, 8000) * np.exp(-t * 20) * .5
def taiko(d=.9): t = T(d); return np.sin(2 * np.pi * (60 + 40 * np.exp(-t * 20)) * t) * np.exp(-t * 5) + bp(rng.normal(0, 1, len(t)), 80, 600) * np.exp(-t * 25) * .5
def organ(f, d):
    t = T(d); v = sum(np.sin(2 * np.pi * f * k * t) * g for k, g in ((.5, .6), (1, 1), (2, .5), (3, .3), (4, .2), (6, .1)))
    return v * env(len(t), .08, .3) * (1 + .05 * np.sin(2 * np.pi * 6 * t))
def norm(x, pk=.9): return x / (np.abs(x).max() + 1e-9) * pk
def save(name, x, fade=.6):
    x = verb(x, .25); n = int(fade * SR); x[-n:] *= np.linspace(1, 0, n); x[:300] *= np.linspace(0, 1, 300)
    p = f'{OUT}/{name}.wav'; sf.write(p, np.stack([norm(x), norm(x)], 1), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-b:a', '160k', p[:-4] + '.mp3'], check=True); print(name)

# =============== GANCHO: você senta na mesa (0–13 s, tensão de jogo) ===============
D = 9.0
# A: jazz noir — contrabaixo caminhando, vassourinha e trompete abafado
x = np.zeros(int(D * SR)); be = 60 / 92
walk = [45, 48, 50, 51, 52, 51, 50, 48, 45, 44, 43, 44, 45, 47, 48, 51]
for i in range(int(D / be)):
    add(x, ubass(hz(walk[i % 16] - 12), be * .95), i * be, .8)
    add(x, brush(.18), i * be, .5); add(x, brush(.12), i * be + be * .66, .3)
for t0, m, d in [(1.3, 69, 1.2), (2.6, 72, .6), (3.3, 71, .5), (3.9, 68, 1.6), (6.2, 69, .7), (7.0, 64, 1.6)]:
    add(x, brass(hz(m), d, .06, .3, 1400), t0, .22)
for t0 in range(0, 9, 3): add(x, piano(hz(57), 1.5) + piano(hz(60), 1.5) + piano(hz(64), 1.5) + piano(hz(66), 1.5), t0 + be * 1.5, .15)
save('gancho_A_jazz_noir', x)
# B: cassino em suspense — relógio, pulso grave e cordas subindo
x = np.zeros(int(D * SR))
for i in range(int(D / .5)): add(x, hat(.04, 1.0), i * .5, .5 if i % 2 else .8)
for i in range(int(D / .25)):
    m = 33 if (i // 8) % 2 == 0 else 32
    add(x, lp(saw(hz(m), .2), 400 + 1600 * i / (D / .25)) * env(int(.2 * SR), .004, .06), i * .25, .45)
add(x, strings(hz(69), D, 3, .6) * np.linspace(.1, 1, int(D * SR)), 0, .25); add(x, strings(hz(70), D, 3, .6) * np.linspace(0, .8, int(D * SR)), 0, .18)
for t0 in (0, 4.5): add(x, kick(1.0, 70, 30), t0, 1.0)
save('gancho_B_cassino_suspense', x)
# C: tango sombrio — cordas em staccato e bandoneon grave
x = np.zeros(int(D * SR)); be = 60 / 110
pat = [1, 0, 0, 1, 0, 0, 1, 0]
prog = [[45, 52, 57, 60], [45, 52, 57, 60], [44, 52, 56, 59], [45, 52, 57, 60]]
for bar in range(int(D / (4 * be)) + 1):
    c = prog[bar % 4]
    for k in range(8):
        if pat[k]:
            for m in c: add(x, strings(hz(m), be * .4, .005, .06), bar * 4 * be + k * be / 2, .13)
    add(x, ubass(hz(c[0] - 12), be * 1.5), bar * 4 * be, .7)
mel = [(0.0, 69, 1.5), (1.5, 72, .5), (2.0, 71, .5), (2.5, 69, .5), (3.0, 68, 2.0), (5.0, 64, 1.0), (6.0, 65, .5), (6.5, 68, .5), (7.0, 69, 1.8)]
for t0, m, d in mel:
    t = T(d * be); add(x, lp(saw(hz(m - 12), d * be) + .5 * saw(hz(m), d * be, .003), 1800) * env(len(t), .05, .15), t0 * be, .1)
save('gancho_C_tango_sombrio', x)

# =============== DISNEY 1937 (virada: a ideia) ===============
D = 6.5
# A: orquestra de desenho dos anos 30 (pizzicato, sinos e madeiras)
x = np.zeros(int(D * SR)); be = 60 / 132
mel = [72, 74, 76, 79, 77, 76, 74, 72, 74, 76, 77, 79, 81, 79, 77, 76]
for i in range(int(D / (be / 2))):
    add(x, pizz(hz(mel[i % 16])), i * be / 2, .6)
    if i % 2 == 0: add(x, pizz(hz([48, 55, 53, 55][(i // 4) % 4])), i * be / 2, .5)
for k, m in enumerate([84, 88, 91, 96]): add(x, bell(hz(m)), 4.0 + k * .12, .3)
save('disney_A_orquestra_de_desenho', x)
# B: piano ragtime com clarinete
x = np.zeros(int(D * SR)); be = 60 / 170
ch = [[60, 64, 67], [60, 64, 67], [65, 69, 72], [55, 59, 62]]; ml = [76, 79, 81, 79, 76, 74, 72, 74, 76, 77, 79, 76, 74, 71, 72, 72]
for i in range(int(D / be)):
    c = ch[(i // 4) % 4]
    if i % 2 == 0: add(x, piano(hz(c[0] - 24 + (7 if i % 4 == 2 else 0)), .35), i * be, .6)
    else:
        for n in c: add(x, piano(hz(n), .3), i * be, .28)
    add(x, piano(hz(ml[i % 16]), .4), i * be, .5)
for t0, m, d in [(.4, 79, .8), (1.4, 81, .4), (1.9, 84, 1.2), (3.6, 83, .5), (4.2, 79, 1.4)]:
    t = T(d); add(x, lp(sum(np.sin(2 * np.pi * hz(m) * k * t) / k for k in (1, 3, 5, 7)), 3000) * env(len(t), .04, .1), t0, .2)
save('disney_B_ragtime_clarinete', x)
# C: conto de fadas — celesta, harpa e cordas encantadas
x = np.zeros(int(D * SR))
for i in range(24):
    m = [60, 64, 67, 72, 76, 79, 84, 79][i % 8] + (5 if i >= 16 else 0)
    add(x, tone(hz(m), 1.2, ((1, 1), (2, .3)), 3, .002, .2), i * .16, .3)
for k, m in enumerate([84, 88, 91, 86, 89, 93]): add(x, bell(hz(m), 1.8), 1.0 + k * .55, .25)
add(x, strings(hz(72), 5, .9, 1.0) + strings(hz(76), 5, .9, 1.0) + strings(hz(79), 5, .9, 1.0), 1.0, .12)
save('disney_C_conto_de_fadas', x)

# =============== STALLONE 1976 (virada: ele mesmo) ===============
D = 6.5
# A: metais de fanfarra dos anos 70 (determinação)
x = np.zeros(int(D * SR)); be = 60 / 100
for i in range(int(D / be)):
    add(x, kick(.4, 90, 40), i * be, .8); add(x, snare(), i * be + be / 2, .35 if i % 2 else .2)
for t0, ms, d in [(0, (55, 62, 67), 1.2), (1.2, (57, 64, 69), .6), (1.8, (59, 66, 71), 1.8), (4.0, (60, 67, 72), .5), (4.5, (62, 69, 74), 1.8)]:
    for m in ms: add(x, brass(hz(m), d, .03, .2, 3000), t0, .16)
add(x, ubass(hz(31), 6), 0, .5)
save('stallone_A_fanfarra_70', x)
# B: funk de rua dos anos 70 (guitarra com wah, baixo e bateria)
x = np.zeros(int(D * SR)); be = 60 / 104
bl = [40, 0, 40, 43, 0, 45, 0, 43]
for bar in range(int(D / (4 * be)) + 1):
    t0 = bar * 4 * be
    for k in range(8):
        if bl[k]: add(x, ubass(hz(bl[k]), be * .45), t0 + k * be / 2, .8)
        add(x, hat(.04), t0 + k * be / 2, .35)
    for k in (0, 2): add(x, kick(.4, 100, 45), t0 + k * be, .8)
    for k in (1, 3): add(x, snare(), t0 + k * be, .45)
    for k in range(16):
        t = T(be / 4 * .8); w = lp(saw(hz(64), be / 4 * .8), 600 + 2200 * (.5 + .5 * np.sin(2 * np.pi * k / 8)))
        add(x, w * env(len(t), .003, .03), t0 + k * be / 4, .12 if k % 2 else .2)
save('stallone_B_funk_70', x)
# C: piano solitário e cordas crescendo (azarão)
x = np.zeros(int(D * SR))
arp = [52, 59, 64, 67, 64, 59] * 4
for i, m in enumerate(arp): add(x, piano(hz(m), 1.2), i * .27, .35)
for t0, ms in [(0, (52, 59, 64)), (1.6, (48, 55, 64)), (3.2, (50, 57, 62)), (4.8, (55, 62, 67))]:
    for m in ms: add(x, strings(hz(m), 1.9, .5, .5), t0, .08 + .03 * t0)
save('stallone_C_piano_e_cordas', x)

# =============== COPPOLA 2024 (virada: a fortuna) ===============
D = 7.0
# A: épico romano (metais, tambores) que escurece no fim
x = np.zeros(int(D * SR))
for t0 in (0, .75, 1.5, 2.25, 3.0, 3.5, 4.0): add(x, taiko(), t0, .8)
for t0, ms, d in [(0, (50, 57, 62), 1.5), (1.5, (53, 60, 65), 1.5), (3.0, (55, 62, 67), 1.5), (4.5, (51, 58, 63), 2.4)]:
    for m in ms: add(x, brass(hz(m), d, .08, .4, 2200), t0, .14)
add(x, strings(hz(38), 3, .5, 1), 4.0, .4)
save('coppola_A_epico_romano', x)
# B: órgão e coro graves (grandeza em ruína)
x = np.zeros(int(D * SR))
for t0, ms in [(0, (38, 50, 57, 62)), (2.2, (41, 53, 60, 65)), (4.4, (37, 49, 56, 61))]:
    for m in ms: add(x, organ(hz(m), 2.6), t0, .12)
    t = T(2.6)
    for m in ms[1:]:
        f = hz(m + 12); v = sum(np.sin(2 * np.pi * f * k * t * (1 + .004 * np.sin(2 * np.pi * 5.5 * t))) * np.exp(-((k * f - 700) / 500) ** 2) for k in range(1, 8))
        add(x, v * env(len(t), .4, .6), t0, .05)
save('coppola_B_orgao_e_coro', x)
# C: cordas graves em tom menor e piano (tragédia)
x = np.zeros(int(D * SR))
for t0, ms in [(0, (38, 45, 50, 53)), (1.75, (36, 43, 48, 51)), (3.5, (34, 41, 46, 50)), (5.25, (33, 40, 45, 49))]:
    for m in ms: add(x, strings(hz(m), 2.0, .3, .5), t0, .12)
for i, m in enumerate([74, 72, 70, 69, 74, 72, 70, 69, 65]): add(x, piano(hz(m), 1.6), .4 + i * .7, .3)
save('coppola_C_cordas_tragicas', x)

# =============== O MILIONÁRIO (mistério: o jogo que tira tudo dele) ===============
D = 7.0
# A: caixa de música e relógio (o jogo)
x = np.zeros(int(D * SR)); mel = [76, 79, 78, 75, 76, 72, 71, 72, 74, 75]
for i, m in enumerate(mel): add(x, mbox(hz(m) * (1 - .004 * i), 1.4), .2 + i * .55, .5)
for i in range(int(D / .5)): add(x, hat(.03, 1), i * .5, .35)
add(x, ubass(hz(40), 6.5), 0, .4)
save('milionario_A_caixa_de_musica', x)
# B: arpejo de sintetizador misterioso com pulso
x = np.zeros(int(D * SR)); be = 60 / 100; seq = [57, 60, 64, 69, 68, 64, 60, 59]
for bar in range(int(D / (4 * be)) + 1):
    t0 = bar * 4 * be; g = min(1, .5 + bar * .25)
    for k, m in enumerate(seq): add(x, lp(tone(hz(m), .3, ((1, 1), (2, .4), (3, .25)), 6, .003, .05), 1600 + 500 * bar), t0 + k * be / 2, .16 * g)
    for k in range(4): add(x, kick(.35, 80, 40), t0 + k * be, .45 * g)
add(x, strings(hz(45), D, 1, .8), 0, .2)
save('milionario_B_arpejo_misterioso', x)
# C: cordas em trêmulo e batidas secas (perdendo peça por peça)
x = np.zeros(int(D * SR)); t = T(D); trem = .6 + .4 * np.sin(2 * np.pi * 11 * t)
add(x, (strings(hz(69), D, 1, .5) + strings(hz(70), D, 1, .5)) * trem, 0, .2)
add(x, strings(hz(45), D, 1, .5), 0, .25)
for t0 in (1.5, 3.0, 4.0, 4.7, 5.2, 5.6): add(x, kick(.6, 70, 30), t0, .9)
save('milionario_C_tremolo_e_batidas', x)
