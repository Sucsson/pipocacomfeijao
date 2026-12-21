# Vídeo 6 · troca de 4 frases da narração (texto revisto pelo André em 21/12, 16h12) sem regravar o resto.
# Corta cada frase antiga no ponto mais silencioso perto das bordas e cola a nova, com 15 ms de fusão.
import subprocess, numpy as np, soundfile as sf, json
SR = 48000; M = '/home/claude/v6/'
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def vale(x, a, b):   # instante mais silencioso entre a e b (janela de 20 ms)
    i0, i1 = int(a * SR), int(b * SR); e = np.convolve(x[i0:i1] ** 2, np.ones(960), 'same'); return (i0 + int(np.argmin(e))) / SR
def fala(y, thr=0.01):
    idx = np.where(np.abs(y) > thr)[0]; return idx[0] / SR, idx[-1] / SR
def emenda(x, trocas):
    out = []; pos = 0; mapa = []
    for (a, b, novo, folga) in trocas:
        ia, ib = int(a * SR), int(b * SR)
        s0, s1 = fala(novo); nv = novo[max(0, int(s0 * SR) - 480): int(s1 * SR) + 2400]
        nv = np.concatenate([nv, np.zeros(int(folga * SR))])
        out.append(x[pos:ia]); out.append(nv); mapa.append((a, b, len(nv) / SR)); pos = ib
    out.append(x[pos:])
    y = out[0]
    for seg in out[1:]:
        f = 720; seg = seg.copy()
        if len(y) > f and len(seg) > f:
            seg[:f] = seg[:f] * np.linspace(0, 1, f) + y[-f:] * np.linspace(1, 0, f); y = y[:-f]
        y = np.concatenate([y, seg])
    return y, mapa
g = load(M + 'gancho.mp3'); r_ = load(M + 'resto.mp3')
p = [load(M + f'troca/p{i}.mp3') for i in range(1, 5)]
ga = vale(g, 3.35, 3.66); gb = vale(g, 7.74, 8.12)
G2, mg = emenda(g, [(ga, gb, p[0], 0.05)])
a1 = vale(r_, 25.0, 25.28); b1 = vale(r_, 29.1, 29.85)
a2 = vale(r_, 97.6, 98.0); b2 = vale(r_, 104.52, 105.06)
a3 = vale(r_, 133.2, 133.71); b3 = vale(r_, 139.16, 139.55)
R2, mr = emenda(r_, [(a1, b1, p[1], 0.05), (a2, b2, p[2], 0.05), (a3, b3, p[3], 0.05)])
sf.write(M + 'gancho2.wav', G2.astype(np.float32), SR); sf.write(M + 'resto2.wav', R2.astype(np.float32), SR)
json.dump({'gancho': mg, 'resto': mr}, open(M + 'mapa_emenda.json', 'w'))
print('gancho', len(g) / SR, '->', len(G2) / SR, mg); print('resto', len(r_) / SR, '->', len(R2) / SR, mr)
