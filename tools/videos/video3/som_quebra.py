# Sons que quebram o clima policial antes de "É claro que ele nunca disse isso" (3 opções)
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000
rng = np.random.default_rng(5)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def phase(f): return 2 * np.pi * np.cumsum(f) / SR
def buzina():
    """buzina de palhaço (fon-fon): palheta anasalada com a borracha apertada duas vezes"""
    out = np.zeros(int(0.95 * SR))
    for t0, d, f0 in [(0.0, 0.30, 400), (0.38, 0.42, 380)]:
        n = int(d * SR); t = np.arange(n) / SR
        f = f0 * (1 + 0.06 * np.sin(np.pi * t / d)) * (1 + 0.012 * np.sin(2 * np.pi * 31 * t))
        ph = phase(f); x = np.sign(np.sin(ph)) * 0.5 + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
        x = bp(x, 500, 3200) * 1.4 + 0.15 * bp(rng.normal(0, 1, n), 1500, 5000)
        e = np.minimum(t / 0.015, 1) * np.minimum((d - t) / 0.05, 1); i = int(t0 * SR); out[i:i + n] += x * e
    return out
def relincho():
    """relincho de cavalo: sobe, trina rápido e desce, com ar nas narinas"""
    d = 1.25; n = int(d * SR); t = np.arange(n) / SR
    cont = np.interp(t, [0, .12, .35, .8, 1.25], [520, 1150, 1050, 700, 380])
    trill = 1 + 0.09 * np.sin(2 * np.pi * (14 + 10 * t) * t)
    ph = phase(cont * trill)
    x = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 9))
    x = bp(x, 600, 4200) + 0.5 * bp(x, 2200, 3400)
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * (11 + 6 * t) * t))
    x = x * am + 0.25 * bp(rng.normal(0, 1, n), 2500, 7000) * np.exp(-((t - 1.05) / 0.15) ** 2)  # bufada no fim
    e = np.minimum(t / 0.03, 1) * np.minimum((d - t) / 0.12, 1)
    return x * e
def disco():
    """agulha arranhando o disco (o clima é cortado na hora)"""
    d = 0.7; n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for t0, dd, a, b in [(0.0, 0.22, 600, 4500), (0.24, 0.30, 400, 3000)]:
        m = int(dd * SR); u = np.arange(m) / SR
        z = rng.normal(0, 1, m); f = np.interp(u, [0, dd], [a, b]) if t0 == 0 else np.interp(u, [0, dd], [b, a])
        y = np.zeros(m)
        for k in range(0, m, 480): fc = f[k]; y[k:k + 480] = bp(z[k:k + 480], fc * .6, min(fc * 1.6, 20000))
        y *= np.sin(np.pi * u / dd); i = int(t0 * SR); out[i:i + m] += y * 2.2
    return out
SONS = {'A_buzina': buzina, 'B_relincho': relincho, 'C_disco': disco}
if __name__ == '__main__':
    for k, f in SONS.items():
        x = f(); x = x / np.abs(x).max() * 0.8; sf.write(f'/home/claude/v3/som_{k}.wav', x, SR)
