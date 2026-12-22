# Vídeo 6 · efeitos por função (correção C5 do Agente 10), dosados em volume, sem poluir:
#  - estalos graves da rachadura do batente (gancho, 4,6–7,4 s, abaixo de 800 Hz, ~−32 dBFS)
#  - clique da MiniDV desligando + chiado (≈31,0 s, ~−30 dBFS)
#  - lápis de cor riscando enquanto o desenho aparece sobre o arame (~−38 dBFS)
#  - chuva fina no piano frio e no banco (Tokyo, ~−42 dBFS)
# Tempos pelo mesmo mapa r() do video6.py. uso: python3 sfx6.py saida.wav
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; R0 = 12.9; FIM = 157.90
_MAPA = [(25.28, 29.383, 4.608), (97.6, 104.697, 7.036), (133.71, 139.309, 5.128)]
def r(x):
    d = 0.0
    for a, b, n in _MAPA:
        if x >= b: d += n - (b - a)
        elif x > a: d += (x - a) * (n / (b - a) - 1)
    return x + d + R0
rng = np.random.default_rng(66)
def db(x): return 10 ** (x / 20)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def norm_rms(x, alvo):
    r_ = np.sqrt(np.mean(x[np.abs(x) > 1e-6] ** 2)) + 1e-12; return x * db(alvo) / r_
out = np.zeros((int(FIM * SR) + SR, 2))
def put(t, x, pan=0.0):
    i = int(t * SR); x = x[:len(out) - i]
    out[i:i + len(x), 0] += x * np.sqrt((1 - pan) / 2) * 1.41; out[i:i + len(x), 1] += x * np.sqrt((1 + pan) / 2) * 1.41

# 1) rachadura: 5 estalos graves que acompanham a fissura crescendo
for k, t in enumerate([]):   # estalos retirados junto com a rachadura desenhada (21/12)
    L = int(0.35 * SR); tt = np.arange(L) / SR
    x = rng.standard_normal(L) * np.exp(-tt / (0.03 + 0.02 * k)); x = lp(x, 700) + 0.6 * np.sin(2 * np.pi * (70 + 15 * k) * tt) * np.exp(-tt / 0.08)
    put(t + rng.uniform(-0.05, 0.05), norm_rms(x, -32 + k * 0.8), 0.35)

# 2) MiniDV: clique seco do botão + chiado de fita que morre
t0 = r(18.1); L = int(0.5 * SR); tt = np.arange(L) / SR
cl = bp(rng.standard_normal(int(0.012 * SR)), 1500, 6000)
hi = bp(rng.standard_normal(L), 2000, 9000) * np.exp(-tt / 0.05)
put(t0 - 0.03, norm_rms(cl, -24)); put(t0, norm_rms(hi, -34))

# 3) lápis de cor: riscos curtos enquanto cada parte do desenho aparece
a, b = r(60.9), r(66.2); t = a
while t < b:
    d = rng.uniform(0.18, 0.38); L = int(d * SR); tt = np.arange(L) / SR
    x = bp(rng.standard_normal(L), 4000, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(9, 15) * tt)) * np.sin(np.pi * tt / d) ** 0.6
    put(t, norm_rms(x, -42), rng.uniform(-0.4, 0.4)); t += d + rng.uniform(0.05, 0.25)

# 4) chuva fina (piano frio e banco), com entrada e saída suaves
for a, b in ((r(84.45), r(89.5)), (r(97.8), r(104.95))):
    L = int((b - a) * SR); tt = np.arange(L) / SR
    x = np.stack([lp(bp(rng.standard_normal(L), 1200, 9000), 7000) for _ in range(2)], 1)
    gotas = (rng.random((L, 2)) > 0.9993) * rng.uniform(0.5, 1.0, (L, 2)); x += bp(gotas[:, 0], 2500, 8000)[:, None] * 3
    env = np.clip(tt / 0.8, 0, 1) * np.clip((b - a - tt) / 0.8, 0, 1)
    x *= env[:, None]; x = x / (np.sqrt(np.mean(x ** 2)) + 1e-12) * db(-46)
    i = int(a * SR); out[i:i + L] += x[:len(out) - i]

sf.write(sys.argv[1], out[:int(FIM * SR)].astype(np.float32), SR); print('ok', sys.argv[1])
