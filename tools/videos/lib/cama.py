"""Cama musical sob uma mixagem pronta: cada trecho recebe a sua música, nivelada, com fusão, baixando sob a voz e crescendo nas pausas.
A voz e os efeitos da mixagem não são tocados; a trilha só é somada. Usada nos vídeos 2 e 3 (nasceu em video4/trilha_miolo.py)."""
import subprocess, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import minimum_filter1d, uniform_filter1d
SR = 48000; db = lambda v: 10 ** (v / 20)
def filt(x, f, t): return sosfiltfilt(butter(2, f, t, fs=SR, output='sos'), x, axis=0)
def rms(x): return np.sqrt((x ** 2).mean() + 1e-12)
def le(p, a=0, b=None):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-vn', '-ac', '2', '-ar', str(SR), '/tmp/_cama.wav'], check=True); x = sf.read('/tmp/_cama.wav')[0]; return x[int(a * SR):int(b * SR) if b else None]
def cobre(x, n, xf=.7):         # repete com fusão até cobrir n amostras
    k = int(xf * SR); o = x.copy(); w = np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    while len(o) < n: o[-k:] = o[-k:] * w[::-1] + x[:k] * w; o = np.concatenate([o, x[k:]])
    return o[:n]
def cauda(x, sec=2.6, g=.9):    # a própria música, em eco longo e escuro: segura o ambiente entre as notas, sem acorde novo
    from scipy.signal import fftconvolve
    r = np.random.default_rng(3); n = int(sec * SR); t = np.arange(n) / SR; h = filt(r.normal(0, 1, (n, 2)), [160, 2200], 'band') * np.exp(-t * 2.2)[:, None] * np.minimum(1, t / .03)[:, None]
    w = np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1); return x + w * g * rms(x) / rms(w)
def fala(PAL, N):               # 1 sob a voz, 0 nas pausas; PAL = [[segundos, _, palavra], ...]
    m = np.zeros(N // 480 + 1)
    for k, (t, _, w) in enumerate(PAL):
        px = PAL[k + 1][0] if k + 1 < len(PAL) else 1e9; e = min(px, t + .12 + .075 * len(w)); e = px if px - e < .3 else e; m[int(max(0, t - .12) * 100):int((e + .05) * 100)] = 1
    r = m.copy()
    for k in range(1, len(r)): r[k] = max(m[k], r[k - 1] - 1 / 35) if m[k] < r[k - 1] else min(m[k], r[k - 1] + 1 / 12)
    return np.interp(np.arange(N) / 480, np.arange(len(r)), r)[:, None]
def trecho(x, n, f, fi, fo, dv, dp, nivela=.6):
    x = filt(cobre(x, n), 45, 'high'); w = int(.8 * SR); nv = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(w) / w, 'same') + 1e-9); x = x * (nv.max() * .7 / np.maximum(nv, nv.max() * .12))[:, None] ** nivela; x /= rms(x)
    x = x - filt(x, [900, 4200], 'band') * .45 * f; e = np.ones(n); k = int(fi * SR); e[:k] = np.sin(np.linspace(0, np.pi / 2, k)); k = int(fo * SR); e[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)); return x * (db(dv) * f + db(dp) * (1 - f)) * e[:, None]
def soma(base, CAT, PAL, falas_filme=(), sai=None):
    """CAT: (início, fim, sensação, fonte(), fusão de entrada, fusão de saída, dB sob a voz, dB nas pausas). falas_filme: [(a, b, dB a menos)] onde o filme fala."""
    N = len(base); F = fala(PAL, N); bus = np.zeros_like(base)
    for a, b, s, fonte, fi, fo, dv, dp in CAT:
        ia, ib = int(a * SR), min(N, int(b * SR)); bus[ia:ib] += trecho(fonte(), ib - ia, F[ia:ib], fi, fo, dv, dp)
    g = np.zeros(N // 480 + 1)
    for a, b, q in falas_filme: g[int(a * 100):int(b * 100)] = q
    bus *= db(np.interp(np.arange(N) / 480, np.arange(len(g)), uniform_filter1d(g, 40)))[:, None]; out = base + bus; pk = np.abs(out).max()
    if pk > db(-1.2): z = np.minimum(1, db(-1.3) / np.maximum(np.abs(out).max(1), 1e-9)); out = out * uniform_filter1d(minimum_filter1d(z, int(.012 * SR)), int(.006 * SR))[:, None]
    for a, b, s, *_ in CAT: k = slice(int(a * SR), int(b * SR)); print(f'{a:6.1f}-{b:6.1f} base {20*np.log10(rms(base[k])):6.1f} trilha {20*np.log10(rms(bus[k])):6.1f} {s}')
    if sai: sf.write(sai, out, SR); sf.write(sai[:-4] + '-trilha.wav', bus, SR)
    return out
