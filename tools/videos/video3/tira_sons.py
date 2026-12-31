"""Vídeo 3 · v12: tira da mixagem o que pertencia às cenas desenhadas que saíram: chiado da TV (12,3 s) e os dois contadores da produção
(luas e dólares). Refaz cada som pela fórmula original (audio5.py e mix3.py), alinha e subtrai. uso: python3 tira_sons.py entrada.mp4 saida.wav"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, resample_poly
SR = 48000; a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64).copy()
def tira(nome, x, t0, folga, f1, f2):
    bp = butter(4, [f1, f2], 'band', fs=SR, output='sos'); s0 = int(t0 * SR); J = int(folga * SR); n = len(x); xb = sosfiltfilt(bp, x); seg = sosfiltfilt(bp, a[s0 - J:s0 + n + J].mean(1)); c = np.correlate(seg, xb, 'valid') / (xb @ xb); k = int(np.argmax(c)); g = c[k]; r = c[k] / (np.std(c) + 1e-12)
    s = s0 - J + k; e0 = sosfiltfilt(bp, a[s:s + n].mean(1)); 
    if r > 8 or abs(g - 1) < .05: a[s:s + n] -= g * x[:, None]
    e1 = sosfiltfilt(bp, a[s:s + n].mean(1)); print(nome, 'em', round(s / SR, 3), 's ganho', round(g, 4), 'destaque', round(r, 1), 'faixa', round(10 * np.log10((e1 @ e1) / (e0 @ e0)), 1), 'dB'); return r
# chiado: mesmo gerador, mesma ordem de sorteio
D = 18.6 + 1.2 - .76; n = int(SR * D); t = np.arange(n) / SR; rng = np.random.default_rng(1); rng.standard_normal(n); t0, dd = 11.1 + 1.2, .55; m = (t >= t0) & (t < t0 + dd); z = .05 * rng.standard_normal(m.sum()) * np.minimum((t[m] - t0) / .03, 1) * np.minimum((t0 + dd - t[m]) / .1, 1)
tira('chiado', z, t0, .15, 300, 9000)
q = int(.05 * SR); u = np.arange(q) / SR; tk = np.sin(2 * np.pi * 2200 * u) * np.exp(-u * 70); N = int(.9 / .08); x = np.zeros(int(.08 * SR * N) + q)
for j in range(N): i = int(j * .08 * SR); x[i:i + q] += .1 * tk
for t0 in (4022 / 30 - .2, 4099 / 30): tira('contador', x, t0, .5, 1500, 3000)
wavfile.write(sys.argv[2], SR, a.astype(np.float32))
