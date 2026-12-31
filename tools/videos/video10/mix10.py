# Vídeo 10 · mixagem de prova (derivada de video8/mix9.py): narração com a abertura aberta + uma proposta de trilha.
# uso: python3 mix8.py A|B|C [pasta]      lê trilha-X.wav da pasta e grava video10-trilha-X.mp3 (−14 LUFS, pico ≤ −1,5 dBTP)
# Alisa a voz, abaixa a trilha sob a fala (−7 dB, volta em ~0,15 s nas pausas ≥ 0,3 s), abre espaço em 1–4 kHz e corrige onde faltar vantagem da voz.
import sys, os, subprocess, re, numpy as np, soundfile as sf
from scipy.signal import stft, istft
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../video8', AQ + '/../lib']
from scipy.ndimage import uniform_filter1d
from trilha10 import SR, VIR, FIM, N1, AB
from tempo10 import DG,CORTES,LIMPA
VIR=[(max(0,t-DG),n) for t,n in VIR]; FIM-=DG; P_ABRE=N1-DG     # tempos novos, com as pausas do gancho encurtadas
def T(t): return t+(AB if t>=P_ABRE-1e-3 else 0)      # a folga evita que o arredondamento deixe a voz entrar antes da abertura
from scipy.signal import butter, sosfilt
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
import medir_mix as mm
op = sys.argv[1]; PASTA = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/v10/trilhas'
FAIXAS = PASTA + '/faixas'; os.makedirs(FAIXAS, exist_ok=True); N = int(FIM * SR); nomes = [n for _, n in VIR]; ts = [t for t, _ in VIR] + [FIM]
# nível de cada virada em relação à voz falando (dB, acima de 200 Hz), antes do abaixamento
from trilha10 import CAT, ALVO, CEDE
if op=='C': ALVO={k:v-1.5-3*(k=='nome') for k,v in ALVO.items()}
FX=.12
def liso(x, s): return uniform_filter1d(x, int(s * SR), mode='nearest')
def enxuga(v):                            # tira o silêncio excedente e o resto de respiração do gancho
    v = v.copy()
    for a, b in LIMPA: i, j = int(a * SR), int(b * SR); v[i:j] *= np.cos(np.linspace(0, np.pi / 2, j - i)) ** 2      # some aos poucos, sem corte
    for a, b in CORTES[::-1]: v = np.delete(v, slice(int(a * SR), int(b * SR)))
    return v
def voz_pronta():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', AQ + '/narracao/narracao-video10.mp3', '-af', 'highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=140:knee=4',
                          '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32).astype(float); v = enxuga(v); out = np.zeros(N); c = [0, int(P_ABRE * SR), len(v)]
    for a, b in zip(c, c[1:]):
        x = v[a:b].copy(); f = int(.01 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); i = int(round(T(a / SR) * SR)); out[i:i + len(x)] += x
    return out
def main():
    voz = voz_pronta(); mu, _ = sf.read(f'{PASTA}/trilha-{op}.wav'); mu = mu[:N]
    # onde há fala: RMS em blocos de 10 ms, limiar 30 dB abaixo do nível de fala
    w = int(.01 * SR); r = np.sqrt((voz[:N // w * w].reshape(-1, w) ** 2).mean(1)); ref = np.sqrt(np.mean(r[r > r.max() * .05] ** 2)); fala = (r > ref * 10 ** (-22 / 20)).astype(float)
    vfala = np.sqrt(np.mean(np.repeat(r > r.max() * .05, w) * hp(voz, 200)[:len(r) * w] ** 2) / np.mean(r > r.max() * .05))
    d = np.ones(len(fala)); i = 0                                    # como a narração já é conhecida, a trilha sobe assim que a frase acaba e
    while i < len(fala):                                             # desce pouco antes da próxima; entre palavras coladas ela não se mexe
        j = i
        while j < len(fala) and not fala[j]: j += 1
        if j - i >= 30 and i > 700: d[i + 4:j - 8 if j < len(fala) else j] = 0
        i = max(j, i + 1)
    duck = liso(np.interp(np.arange(N), (np.arange(len(d)) + .5) * w, d), .16)
    g = np.ones(N); alto = hp(mu.mean(1), 200)
    for a, b, n in zip(ts, ts[1:], nomes):
        i, j = int(a * SR), int(b * SR); g[i:j] = vfala / (np.sqrt(np.mean(alto[i:j] ** 2)) + 1e-9) * 10 ** (ALVO[n] / 20)
    dk = liso(np.interp(np.arange(N) / SR, [x for a, b in zip(ts, ts[1:]) for x in (a, b - .01)], [CEDE[n] for n in nomes for _ in (0, 1)]), .12) if 1 else 0
    mu = mu * (liso(g, FX) * 10 ** (-dk * duck / 20))[:, None]
    f_, t_, Z = stft(mu.T, SR, nperseg=2048); sel = (f_ >= 1000) & (f_ <= 4000)
    Z[:, sel, :] *= 10 ** (-6 * np.interp(t_, np.arange(N) / SR, duck) / 20)[None, None, :]
    mu = istft(Z, SR, nperseg=2048)[1].T[:N]; mu = np.pad(mu, ((0, N - len(mu)), (0, 0)))
    if op == 'K':
        f_, t_, V = stft(voz, SR, nperseg=2048); Z = stft(mu.T, SR, nperseg=2048)[2]; sb = (f_ >= 1000) & (f_ <= 4000); fl_ = np.interp(t_, (np.arange(len(fala)) + .5) * .01, fala); q = np.ones(int(.6 / (t_[1] - t_[0])))
        ev, em = [np.convolve(e * fl_, q, 'same') for e in ((np.abs(V[sb]) ** 2).sum(0), (np.abs(Z.mean(0)[sb]) ** 2).sum(0))]
        cut = np.clip(10 * np.log10((ev + 1e-14) / (em + 1e-14)) - 12, -12, 0) * np.clip(fl_ * 2, 0, 1); cut = np.convolve(cut, np.ones(9) / 9, 'same')
        Z[:, sb, :] *= (10 ** (cut / 20))[None, None, :]; mu = istft(Z, SR, nperseg=2048)[1].T[:N]; mu = np.pad(mu, ((0, N - len(mu)), (0, 0)))
    # correção local: em janelas de 1 s de fala, garante 12 dB de vantagem da voz em 1–4 kHz e 8 dB no total acima de 200 Hz
    f_, t_, V = stft(voz, SR, nperseg=2048); M = stft(mu.mean(1), SR, nperseg=2048)[2]; fl = np.interp(t_, (np.arange(len(fala)) + .5) * .01, fala) > .5
    k = int(1 / (t_[1] - t_[0])); red = np.zeros(len(t_)); K = np.ones(k); nf = np.convolve(fl, K, 'same')
    for faixa, meta in (((f_ >= 1000) & (f_ <= 4000), 9.5 if op == 'K' else 13.0), (f_ >= 200, 6.5 if op == 'S' else 5.5 if op == 'K' else 9.0)):
        ev, em = [np.convolve((np.abs(X[faixa]) ** 2).sum(0) * fl, K, 'same') for X in (V, M)]
        red = np.minimum(red, np.where(nf > k * .35, 10 * np.log10((ev + 1e-14) / (em + 1e-14)) - meta, 0))
    red = np.maximum(red, -7)
    red = np.interp(np.arange(N) / SR, t_, red) * duck; mu *= liso(10 ** (red / 20), .25)[:, None]
    if op in 'SK':                       # segura só os picos graves das pancadas, para o limitador final não achatar a voz
        from scipy.ndimage import maximum_filter1d
        teto = (.34 if op == 'K' else .75) * np.abs(voz).max(); pk_ = maximum_filter1d(np.abs(mu).max(1), int(.012 * SR)); mu *= liso(np.minimum(1, teto / (pk_ + 1e-9)), .006)[:, None]
    if op == 'K':                        # ajustes de altura do volume (Agente 09, 26/12): (início, fim, dB, rampa)
        def janela(a, b, db, r=.13): x = np.arange(N) / SR; return 10 ** (db * np.clip(np.minimum((x - a + r) / r, (b + r - x) / r), 0, 1) / 20)
        grave = np.stack([mu[:, c] - hp(mu[:, c], 200) for c in (0, 1)], 1)
        mu = mu + grave * (janela(36.1, 38.55, -5) - 1)[:, None]                                       # o tambor entrava de susto
        mu = mu * (janela(94.45, 96.9, -1) * janela(140.15, 143.4, -3))[:, None]                       # orgulho e final um pouco abaixo da voz
        voz = voz * janela(113.55, 120.35, 2.5)                                                        # a voz caía no trecho da flor
    cl, _ = sf.read(AQ + '/../assets/tela_final_clique_audio.flac'); cl = np.stack([cl, cl], 1) if cl.ndim == 1 else cl; cl = cl[:int(3.1 * SR)] * np.clip((3.1 - np.arange(min(len(cl), int(3.1 * SR))) / SR) / .3, 0, 1)[:, None]; ck = np.zeros_like(mu); i = int((FIM - 3.45) * SR); L = min(len(cl), N - i); ck[i:i + L] = cl[:L]
    ck -= 0; ck *= .5 * np.abs(voz).max() / (np.abs(ck).max() + 1e-9)
    z_ = np.arange(N) / SR; jan = lambda x0, x1, g, r=.1: 10 ** (g * np.clip(np.minimum((z_ - x0 + r) / r, (x1 + r - z_) / r), 0, 1) / 20)
    if op == 'A':                                                     # retoques do Agente 09 (31/12): acentos na altura da voz, vitrine em 1–4 kHz e fecho
        for x0, x1, g in ((15.5, 15.8, -4), (90.05, 90.35, -3), (99.05, 99.3, -3), (126.75, 127., -2)): mu *= jan(x0 - DG, x1 - DG, g)[:, None]
        for x0, x1, g, r in ((1.95, 2.15, 3, .2), (5.82, 6.0, 7, .15), (8.6, 9.05, -4, .1)): mu *= jan(x0, x1, g, r)[:, None]      # gancho v5: a música segura as duas pausas curtas e não incha depois de 'some'
        f_, t_, Z = stft(mu.T, SR, nperseg=2048); sb = (f_ >= 1000) & (f_ <= 4000); Z[:, sb, :] *= np.interp(t_, z_, jan(36.3 - DG, 41.5 - DG, -2, .3))[None, None, :]; q = istft(Z, SR, nperseg=2048)[1].T[:N]; mu = np.pad(q, ((0, N - len(q)), (0, 0)))
        k6 = jan(146.3 - DG, 156.2 - DG, -1, .3); mu *= k6[:, None]; voz = voz * k6; f_, t_, V = stft(voz, SR, nperseg=2048)
    mix = mu + voz[:, None] + ck; tmp = f'{FAIXAS}/cru-{op}.wav'; saida = f'{PASTA}/video10-trilha-{op}.mp3'
    ganho, lim = 6.0, .80                                             # acerta ganho e teto medindo o próprio mp3
    for volta in range(8):
        sf.write(tmp, (mix * 10 ** (ganho / 20)).astype(np.float32), SR, subtype='FLOAT')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'aresample=192000,alimiter=limit={lim}:attack=3:release=60:level=false,aresample={SR}', '-c:a', 'libmp3lame', '-b:a', '320k', saida], check=True)
        I, pk, lra = mm.ebur(saida)
        if abs(I + 14) <= .15 and pk <= -1.5: break
        ganho += -14 - I
        if pk > -1.5: lim *= 10 ** ((-1.6 - pk) / 20)
    pk0 = np.abs(mix).max(); print(f'ganho {ganho:.1f} dB · limitador segura no máximo {20 * np.log10(pk0 * 10 ** (ganho / 20) / lim):.1f} dB'); os.remove(tmp); k = 10 ** (ganho / 20)
    sf.write(f'{FAIXAS}/voz-{op}.wav', (voz * k).astype(np.float32), SR, subtype='FLOAT'); sf.write(f'{FAIXAS}/trilha-{op}-na-mix.wav', (mu * k).astype(np.float32), SR, subtype='FLOAT')
    relatorio(saida, voz * k, mu.mean(1) * k, fl, t_, red)
def relatorio(saida, voz, mu, fl, t_, red):
    I, pk, lra = mm.ebur(saida); dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', saida], capture_output=True, text=True).stdout)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', saida, '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout; y = np.frombuffer(raw, np.float32).astype(float)
    print(f'== {op}: {I} LUFS · pico {pk} dBTP · LRA {lra} · {dur:.2f} s · vácuo no mix: {mm.vacuo(y[:int((FIM - 1) * SR)], SR) or "nenhum"} · vácuo da trilha > 200 Hz: {mm.vacuo(hp(mu, 200)[:int((FIM - 1) * SR)], SR, -50) or "nenhum"}')
    print('virada       início   voz−trilha 1–4k (mediana / pior 2 s em t) · voz−trilha >200 Hz na fala · trilha sobe nas pausas ≥0,35 s · nível da trilha nelas (dBFS >200 Hz) · correção local máx. (em t)')
    f_, t2, V = stft(voz, SR, nperseg=2048); M = stft(mu, SR, nperseg=2048)[2]; h = f_ >= 200
    em, ev = [(np.abs(X[h]) ** 2).sum(0) + 1e-14 for X in (M, V)]; ha = hp(mu, 200); dt = t2[1] - t2[0]
    pausa = np.zeros(len(t2), bool); i = 0
    while i < len(t2):                                                  # pausas de verdade, sem a beirada em que o som ainda volta
        j = i
        while j < len(t2) and not fl[j]: j += 1
        if (j - i) * dt >= .35 and j < len(t2): pausa[i + int(.12 / dt):j - int(.04 / dt)] = True
        i = max(j, i + 1)
    rr = red[(t2 * SR).astype(int).clip(0, len(red) - 1)]; L = mm.banda(voz, mu, SR, ts[:-1], FIM); P = mm.PIOR; db = lambda x: 10 * np.log10(x)
    for (a, b, med, _, _), (pv, pt), n in zip(L, P, nomes):
        s = (t2 >= a) & (t2 < b); q, p = s & fl, s & pausa; tem = q.sum() > 20
        x = db(ev[q].mean() / em[q].mean()) if tem else np.nan; y_ = db(em[p].mean() / em[q].mean()) if tem and p.sum() else np.nan
        nv = np.sqrt(np.mean([np.mean(ha[int(z * SR):int((z + dt) * SR)] ** 2) for z in t2[p]])) if p.sum() else np.nan
        im = np.where(s)[0][rr[s].argmin()]
        print(f'{n:11s} {a:7.2f}   {med if tem else np.nan:6.1f} / {pv:5.1f} em {pt:6.2f} · {x:5.1f} · {y_:5.1f} · {20 * np.log10(nv):6.1f} · {rr[im]:5.1f} em {t2[im]:.1f}')
if __name__ == '__main__': main()
