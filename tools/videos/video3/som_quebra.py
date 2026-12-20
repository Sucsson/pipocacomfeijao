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

# ---- rodada 2: na linha do relincho (bichos que "zombam" da frase) ----
def jitter(n, amt, rate, seed):
    r = np.random.default_rng(seed); k = max(2, int(n / SR * rate))
    return 1 + amt * np.interp(np.arange(n), np.linspace(0, n, k), r.normal(0, 1, k))
def voz_animal(cont, ff, rough=0.3, seed=1, nh=14):
    n = len(cont); ph = phase(cont * jitter(n, 0.02, 40, seed))
    x = sum(np.sin(k * ph) / k ** 0.7 for k in range(1, nh))
    x = x * (1 + rough * jitter(n, 0.6, 90, seed + 1) - rough)
    y = sum(g * bp(x, f * 0.8, f * 1.25) for f, g in ff)
    return y + 0.08 * bp(rng.normal(0, 1, n), 2000, 7000)
def relincho2():
    """relincho mais natural: trinado longo, voz rachando, e bufada pelas narinas no fim"""
    d = 1.5; n = int(d * SR); t = np.arange(n) / SR
    cont = np.interp(t, [0, .1, .3, .7, 1.1, 1.35], [700, 1300, 1250, 950, 520, 420])
    trill = 1 + 0.11 * np.sin(2 * np.pi * np.interp(t, [0, 1.35], [18, 9]) * t)
    x = voz_animal(cont * trill, [(900, 1), (1700, .8), (2900, .5)], rough=0.35, seed=3)
    am = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * np.interp(t, [0, 1.35], [12, 6]) * t))
    e = np.minimum(t / 0.04, 1) * np.clip((1.35 - t) / 0.2, 0, 1)
    out = x * am * e
    sn = np.zeros(n); m = t > 1.3; u = t[m] - 1.3
    sn[m] = bp(rng.normal(0, 1, m.sum()), 300, 2500) * np.exp(-u * 9) * np.minimum(u / 0.01, 1) * (1 + 0.6 * np.sin(2 * np.pi * 35 * u))
    return out + 1.2 * sn
def burro():
    """zurro de burro: iii-ó, iii-ó (puxando o ar agudo, soltando grave)"""
    out = []
    for k, (hi, lo) in enumerate([(950, 260), (900, 240)]):
        d1, d2 = 0.32, 0.42
        t1 = np.arange(int(d1 * SR)) / SR; c1 = np.interp(t1, [0, d1], [hi * .9, hi])
        a = voz_animal(c1, [(1100, 1), (2300, .6)], rough=0.5, seed=10 + k) * np.minimum(t1 / 0.03, 1) * np.minimum((d1 - t1) / 0.04, 1)
        t2 = np.arange(int(d2 * SR)) / SR; c2 = np.interp(t2, [0, .05, d2], [lo * 1.3, lo, lo * .85])
        b = voz_animal(c2, [(500, 1), (900, .9), (1500, .5)], rough=0.6, seed=20 + k) * np.minimum(t2 / 0.02, 1) * np.minimum((d2 - t2) / 0.06, 1)
        out += [0.8 * a, 1.1 * b]
    return np.concatenate(out)
def cabra():
    """cabra berrando (méééé) com o tremido do bicho"""
    d = 1.05; n = int(d * SR); t = np.arange(n) / SR
    cont = np.interp(t, [0, .08, .8, 1.05], [380, 520, 470, 400]) * (1 + 0.045 * np.sin(2 * np.pi * 7.5 * t))
    x = voz_animal(cont, [(700, .8), (1250, 1), (2600, .6)], rough=0.25, seed=31)
    am = 0.75 + 0.25 * np.sin(2 * np.pi * 7.5 * t)
    e = np.minimum(t / 0.05, 1) * np.minimum((d - t) / 0.18, 1)
    return x * am * e
SONS2 = {'D_relincho_natural': relincho2, 'E_burro': burro, 'F_cabra': cabra}
if __name__ == '__main__':
    for k, f in SONS2.items():
        x = f(); x = x / np.abs(x).max() * 0.8; sf.write(f'/home/claude/v3/som_{k}.wav', x, SR)
