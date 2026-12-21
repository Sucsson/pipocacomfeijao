# Régua comum de áudio do Pipoca com Feijão (Agentes 06, 09 e 10 medem com o mesmo código).
# uso: python3 medir_mix.py mix.wav voz.wav trilha.wav "0,12.9,34.8,..." [fim]
# Mede: loudness integrado e true peak (ffmpeg ebur128), vácuo (< −45 dBFS por > 0,4 s),
# e por virada a vantagem da voz sobre a trilha na banda 1–4 kHz nos quadros de fala (mediana e % de quadros
# em que a trilha passa a voz), além de quanto a trilha sobe nas pausas.
import sys, subprocess, re, numpy as np, soundfile as sf
from scipy.signal import stft

def ebur(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]; pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1]; lra = re.findall(r'LRA:\s+(-?[\d.]+) LU', r)[-1]
    return float(i), float(pk), float(lra)
def mono(p):
    y, sr = sf.read(p); return (y.mean(1) if y.ndim > 1 else y), sr
def vacuo(y, sr, lim=-45, dur=0.4):
    w = int(0.05 * sr); n = len(y) // w; r = 20 * np.log10(np.sqrt((y[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-12)
    run = 0; out = []
    for k, v in enumerate(r):
        run = run + 1 if v < lim else 0
        if run * 0.05 > dur: out.append(round(k * 0.05, 2))
    return out
def banda(voz, tri, sr, viradas, fim):
    f, t, V = stft(voz, sr, nperseg=2048); _, _, T = stft(tri, sr, nperseg=2048)
    sel = (f >= 1000) & (f <= 4000)
    ev = 10 * np.log10((np.abs(V[sel]) ** 2).sum(0) + 1e-14); et = 10 * np.log10((np.abs(T[sel]) ** 2).sum(0) + 1e-14)
    full = 10 * np.log10((np.abs(V) ** 2).sum(0) + 1e-14); fala = full > full.max() - 35
    tr_all = 10 * np.log10((np.abs(T) ** 2).sum(0) + 1e-14)
    lin = []
    global PIOR; PIOR = []
    vs = list(viradas) + [fim]
    for a, b in zip(vs, vs[1:]):
        m = (t >= a) & (t < b); mf = m & fala; mp = m & ~fala
        d = ev[mf] - et[mf]
        sobe = (np.median(tr_all[mp]) - np.median(tr_all[mf])) if mp.sum() > 3 and mf.sum() > 3 else float('nan')
        # pior trecho de 2 s (elementos curtos que a mediana esconde)
        idx = np.where(m)[0]; pior = (float('nan'), a)
        hop = t[1] - t[0]; k = max(1, int(2 / hop))
        for j in range(idx[0], idx[-1] - k + 1, max(1, k // 4)):
            mm = fala[j:j + k]
            if mm.sum() > k // 3:
                v = float(np.median((ev - et)[j:j + k][mm]))
                if not (pior[0] == pior[0]) or v < pior[0]: pior = (v, t[j])
        PIOR.append(pior)
        lin.append((a, b, float(np.median(d)) if len(d) else float('nan'), float((d < 0).mean() * 100) if len(d) else float('nan'), sobe))
    return lin
if __name__ == '__main__':
    mix, voz, tri = sys.argv[1:4]; vir = [float(x) for x in sys.argv[4].split(',')]
    I, pk, lra = ebur(mix); y, sr = mono(mix); v, _ = mono(voz); tr, _ = mono(tri)
    n = min(len(v), len(tr)); fim = float(sys.argv[5]) if len(sys.argv) > 5 else n / sr
    print(f'Loudness {I} LUFS · true peak {pk} dBTP · LRA {lra} LU · vácuo: {vacuo(y, sr) or "nenhum"}')
    print('virada (s)        voz−trilha 1–4 kHz (mediana dB) · % quadros com trilha acima · trilha sobe nas pausas (dB)')
    L_ = banda(v[:n], tr[:n], sr, vir, fim)
    for (a, b, d, pct, sobe), (pv, pt) in zip(L_, PIOR):
        print(f'{a:6.2f}–{b:6.2f}   {d:6.1f}   {pct:5.1f}%   {sobe:5.1f}   pior 2 s: {pv:5.1f} dB em {pt:6.2f}')
