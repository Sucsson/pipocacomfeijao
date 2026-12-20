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
for c0, c1 in E.get('cortes', [])[::-1]: a = np.concatenate([a[:int(c0 * SR)], a[int(c1 * SR):]])   # cortes na narração
def ac(x): return x - sum(c1 - c0 for c0, c1 in E.get('cortes', []) if x >= c1)
a = a[int(17.95 * SR):] * k; a[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))
# narração cortada em pedaços, com as falas originais dos filmes nas pausas
cuts = [0] + [int(ac(f['a']) * SR) - int(17.95 * SR) for f in E['falas']] + [len(a)]; fd = int(0.02 * SR)
t_at = E['g']
for k_ in range(len(cuts) - 1):
    p = a[cuts[k_]:cuts[k_ + 1]].copy()
    if k_ > 0: p[:fd] *= np.linspace(0, 1, fd)
    if k_ < len(cuts) - 2: p[-fd:] *= np.linspace(1, 0, fd)
    add(p, t_at); t_at += len(p) / SR
    if k_ < len(E['falas']):
        f = E['falas'][k_]
        fv, _ = sf.read(V3 + f"raw/{f['raw']}48.wav") if f['raw'] != 'vader' else sf.read(V3 + 'raw/vader48.wav')
        fv = fv[int(f['s0'] * SR):int((f['s0'] + f['d']) * SR)].copy()
        fv = fv * k if f.get('voz') else fv / np.abs(fv).max() * 0.8; z1, z2 = int(.08 * SR), int(.25 * SR)
        fv[:z1] *= np.linspace(0, 1, z1)[:, None]; fv[-z2:] *= np.linspace(1, 0, z2)[:, None]
        add(fv, t_at); t_at += f['d']                  # a fala original do filme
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
    if ev[0] == 'whoosh_bilhetes': add(whoosh(1.1), ev[1], 0.14)
    elif ev[0] == 'ticks':
        for j in range(int(ev[2] / 0.08)): add(tick(), ev[1] + j * 0.08, 0.10)
    elif ev[0] == 'pop': add(pop(), ev[1], 0.22)
    elif ev[0] == 'satelite':   # bipe rápido de satélite/rádio para disfarçar o corte do "Sam" (e já puxa o clima da Apollo)
        n = int(0.42 * SR); u = np.arange(n) / SR; y = np.zeros(n)
        st = bp(rng.normal(0, 1, n), 1500, 7000) * np.exp(-u * 18) * 0.5            # estalo de rádio
        for t0_, f_ in ((0.04, 2525), (0.17, 2475)):                                 # dois bipes (tom Quindar)
            mk = (u >= t0_) & (u < t0_ + 0.1); w = u[mk] - t0_
            y[mk] += np.sin(2 * np.pi * f_ * w) * np.minimum(w / 0.005, 1) * np.minimum((0.1 - w) / 0.01, 1)
        y += st; y += 0.25 * bp(rng.normal(0, 1, n), 2000, 5000) * (np.sin(2 * np.pi * 60 * u) > 0) * np.exp(-u * 6)
        add(y, ev[1], 0.22)
    elif ev[0] == 'glitch':   # chiado digital curto no efeito de edição do Mandela
        n = int(0.7 * SR); u = np.arange(n) / SR; z = rng.normal(0, 1, n) * (np.sin(2 * np.pi * 37 * u) > 0)
        add(bp(z, 800, 6000) * np.exp(-u * 3) * 0.6, ev[1], 0.25)
out = np.clip(out, -0.98, 0.98)
sf.write(V3 + 'mix3.wav', out, SR)
print('ok', N / SR)
