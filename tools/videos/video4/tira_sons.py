"""Vídeo 4 · v14: tira da mixagem os tiques das duas contagens que saíram de cena (1960 a 1975 e 0% a 50%). Refaz cada tique com o mesmo sorteio do
mix4.py, alinha e subtrai. As notas do Tubarão e o piano ficam: agora comandam as cordas e os dedos. uso: python3 tira_sons.py entrada.mp4 saida.wav"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt
SR = 48000; a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64).copy()
rng = np.random.default_rng(3); rng.normal(0, 1, int((14.9 - 13.4) * SR)); n = int(.55 * SR)
def bp(x, f1, f2): return sosfilt(butter(2, [f1, f2], 'band', fs=SR, output='sos'), x)
for k in range(int(.55 * 90)):
    i = int(k / 90 * SR + rng.uniform(0, .004) * SR)
    if i < n - 400: rng.normal(0, 1, 400); rng.uniform(.4, 1)
def tick(): m = int(.03 * SR); return bp(rng.normal(0, 1, m), 2500, 7000) * np.exp(-np.arange(m) / SR * 160) * .5
R = lambda x: x + 20.4 + (2.45 if x >= 28.03 else 0) + (1.8 if x >= 44.66 else 0)
T = [R(36.1) + .9 * k / 15 for k in range(16)] + [R(50.5) + 1.2 * k / 10 for k in range(11)]; b = butter(4, [2000, 8000], 'band', fs=SR, output='sos')
for t0 in T:
    x = tick(); J = 240; s0 = int(t0 * SR); xb = sosfiltfilt(b, np.pad(x, J)); g_ = sosfiltfilt(b, a[s0 - 3 * J:s0 + len(x) + 3 * J].mean(1)); c = np.correlate(g_, xb, 'valid') / (xb @ xb); k = int(np.argmax(np.abs(c))); g = c[k]; s = s0 - 3 * J + k + J
    e0 = (a[s:s + 480].mean(1) ** 2).mean(); q = np.abs(np.corrcoef(g_[k:k + len(xb)], xb)[0, 1]); a[s:s + len(x)] -= g * x[:, None]; e1 = (a[s:s + 480].mean(1) ** 2).mean(); print(round(t0, 3), 'deslocamento', s - s0, 'ganho', round(g, 2), 'semelhança', round(q, 2), 'dB', round(10 * np.log10(e1 / e0), 1))
wavfile.write(sys.argv[2], SR, a.astype(np.float32))
