"""Vídeo 2 · v27: tira da mixagem pronta o tique dos três contadores que saíram da imagem (18,12 · 39,96 · 81,72 s).
O som é refeito pela mesma fórmula de trilha_v2.py ('numeros'), alinhado e subtraído, faixa a faixa. uso: python3 tira_contadores.py entrada.mp4 saida.wav"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt
SR = 44100; a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64).copy(); o = a.copy()
lp = butter(2, 3000, 'low', fs=SR, output='sos')
def tiques(d):
    u = np.arange(int(.03 * SR)) / SR; w = sosfilt(lp, np.sin(2 * np.pi * 1700 * u) * np.exp(-u * 160)); nn = int(d / .05 + 1e-6); L = []
    for i in range(nn): L.append((int(i * .05 * SR), .16 * (1 - .4 * i / nn) * w))
    return L
m = int(.25 * SR); u2 = np.arange(m) / SR; fim = .35 * np.sin(2 * np.pi * (240 + 120 * np.exp(-u2 * 30)) * u2) * np.exp(-u2 * 16)
for t0, d in ((18.12, 1.5), (39.96, 1.0), (81.72, 1.5)):
    s0 = int(t0 * SR); n = int((d + .4) * SR)
    for nome, pecas, (f1, f2) in (('tiques', tiques(d), (1200, 2600)), ('fim', [(int(d * SR), fim)], (180, 420))):
        x = np.zeros(n)
        for k, w in pecas: x[k:k + len(w)] += w[:n - k]
        bp = butter(4, [f1, f2], 'band', fs=SR, output='sos'); xb = sosfiltfilt(bp, x); best = None
        for dl in range(-40, 41):
            y = sosfiltfilt(bp, a[s0 + dl:s0 + dl + n].mean(1)); g = (y @ xb) / (xb @ xb)
            if best is None or g > best[0]: best = (g, dl)
        g, dl = best; e0 = sosfiltfilt(bp, a[s0 + dl:s0 + dl + n].mean(1))
        for c in (0, 1): a[s0 + dl:s0 + dl + n, c] -= g * x
        e1 = sosfiltfilt(bp, a[s0 + dl:s0 + dl + n].mean(1)); print(t0, nome, 'ganho', round(g, 3), 'atraso', dl, 'sobra', round(20 * np.log10(abs((e1 @ xb) / (e0 @ xb)) + 1e-9), 1), 'dB; faixa', round(10 * np.log10((e1 @ e1) / (e0 @ e0)), 1), 'dB')
wavfile.write(sys.argv[2], SR, a.astype(np.float32))
