# Mixagem do corte de montagem do vídeo 3: gancho (com música e relincho) + narração + efeitos poucos + tela final.
# A trilha do miolo entra depois que o André escolher entre 3 opções por virada.
import numpy as np, soundfile as sf, json, subprocess
from scipy.signal import butter, sosfilt
V3 = '/home/claude/v3/'; SR = 48000
E = json.load(open(V3 + 'eventos3.json'))
N = int((E['end'] + 0.2) * SR); out = np.zeros((N, 2))
rng = np.random.default_rng(2)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def add(x, t0, g=1.0):
    if x.ndim == 1: x = np.stack([x, x], 1)
    i = int(t0 * SR); j = min(N, i + len(x)); out[i:j] += g * x[:j - i]
g, _ = sf.read(V3 + 'gancho5_audio.wav'); add(g[:int(E['g'] * SR)], 0)
a, _ = sf.read(V3 + 'voz/a48.wav'); b, _ = sf.read(V3 + 'voz/b48.wav')
k = 0.855 / np.abs(b).max()                     # mesmo ganho da voz do gancho
a = a[int(17.95 * SR):] * k; a[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))
ia = int(E['ins_a'] * SR) - int(17.95 * SR); f = int(0.02 * SR)
a1 = a[:ia].copy(); a1[-f:] *= np.linspace(1, 0, f); a2 = a[ia:].copy(); a2[:f] *= np.linspace(0, 1, f)
add(a1, E['g']); add(a2, E['ins'] + E['d_ins'])
fv, _ = sf.read(V3 + 'clips/vader_fala.wav'); fv = fv[:int(E['d_ins'] * SR)]
fv = fv / np.abs(fv).max() * 0.8; fv[:int(.15 * SR)] *= np.linspace(0, 1, int(.15 * SR))[:, None]; fv[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]
add(fv, E['ins'])                                   # a fala original do filme
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V3 + 'end.mov', '-vn', '-ar', str(SR), '-ac', '2', '/tmp/end3.wav'])
e_, _ = sf.read('/tmp/end3.wav'); add(e_, E['end_n'])
def whoosh(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.normal(0, 1, n)
    y = np.zeros(n)
    for i in range(0, n, 960):
        f = 500 + 3000 * (i / n); y[i:i + 960] = bp(x[i:i + 960], f * .6, f * 1.4)
    return y * np.sin(np.pi * t / d) ** 2
def tick():
    n = int(0.05 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 70)
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 300 + 900 * np.exp(-t * 40); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
for ev in E['ev']:
    if ev[0] == 'whoosh': add(whoosh(), ev[1], 0.05)
    elif ev[0] == 'ticks':
        for j in range(int(ev[2] / 0.08)): add(tick(), ev[1] + j * 0.08, 0.10)
    elif ev[0] == 'pop': add(pop(), ev[1], 0.22)
out = np.clip(out, -0.98, 0.98)
sf.write(V3 + 'mix3.wav', out, SR)
print('ok', N / SR)
