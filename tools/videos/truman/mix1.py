# Vídeo 1 (Truman) · mixagem da trilha nova no método do vídeo 6 (mix6.py): nível por virada medido acima de 150 Hz,
# ducking −11 dB (ataque 80 ms, retorno 0,3 s), −6 dB em 1–4 kHz acionado pela voz, garantia de 11,5 dB por seção e
# 9 dB local, fusões de 0,8 s, fade de 1 s, loudnorm linear em 2 passadas (−14 LUFS, pico ≤ −1,5 dBTP).
# 0–13 s: o gancho da v59 como está (mix aprovado). Depois: voz (demucs da v59), trilha nova e os efeitos que têm ação
# na tela (ping da janela, bipes e REC das câmeras, impacto da virada Japão e da plateia, clique da tela final).
# uso: python3 mix1.py trilha.wav saida.wav
import sys, os, json, re, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, stft, istft
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from medir_mix import banda
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trilhas1 import VIR as _V, FIM, tom, bumbo, lp, hp

SR = 48000; G = 13.0
VIR = [v[0] for v in _V] + [FIM]
# André (22/12, 01h48): "tô achando alto a trilha" → tudo −5 dB
ALVO = {k: v - 5 for k, v in {'truman': -19, 'nasubi': -20, 'revelacao': -18, 'contestant': -21, 'datas': -19, 'ny': -21, 'reality': -19, 'final': -19}.items()}
A59 = '/home/claude/v1r/audio_v59.wav'; VOC = '/home/claude/agente09/v1/sep59/htdemucs/audio_v59/vocals_48.wav'
CLIQUE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'tela_final_clique_audio.flac')
BIPES = [94.412, 94.564, 94.718, 95.029, 95.358, 95.508, 95.675, 95.83]; REC = 95.97; TELA_FINAL = 132.366

def efeitos(N):
    fx = np.zeros(N); rng = np.random.default_rng(3)
    def add(x, t, g): i = int(t * SR); j = min(N, i + len(x)); fx[i:j] += x[:j - i] * g
    def bip(f, d): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * np.clip(t / .003, 0, 1) * np.clip((d - t) / .01, 0, 1)
    add(tom(1320, 1.6, ((1, 1), (2, .3)), 3.2), 28.45, .10)                       # a janela de Tóquio acende
    for b in BIPES: add(bip(960, .06), b, .08)                                    # um LED por bipe
    add(bip(1650, .07), REC, .09); add(bip(1650, .07), REC + .16, .09); add(bip(2200, .12), REC + .32, .07)   # REC: todos
    def impacto():
        n = int(2.4 * SR); t = np.arange(n) / SR; f = 30 + 55 * np.exp(-t * 3)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6) + lp(rng.standard_normal(n), 600) * np.exp(-t * 4) * .5
    add(impacto(), 25.6, .30)                                                     # virada: era real
    add(impacto(), 79.0, .28)                                                     # a plateia
    return fx

def main(trilha, dst):
    a59, _ = sf.read(A59); N = len(a59)
    voc, _ = sf.read(VOC); voz = np.zeros(N); v = voc.mean(1)[:N]; voz[:len(v)] = v
    i13 = int(G * SR); voz[:i13] = 0
    mu, _ = sf.read(trilha); mu = mu[:N]
    if len(mu) < N: mu = np.pad(mu, ((0, N - len(mu)), (0, 0)))
    m1 = sosfilt(butter(2, 150, 'high', fs=SR, output='sos'), mu.mean(1)); gain = np.ones(N)
    for k in range(len(VIR) - 1):
        a, b = int(VIR[k] * SR), int(VIR[k + 1] * SR)
        rms = 20 * np.log10(np.sqrt(np.mean(m1[a:b] ** 2)) + 1e-9); gain[a:b] = 10 ** ((ALVO[_V[k][1]] - rms) / 20)
    w = int(.8 * SR); gain = np.convolve(gain, np.ones(w) / w, 'same'); gain[:i13 + int(.4 * SR)] = gain[i13 + int(.4 * SR)]
    env = sosfilt(butter(2, 6, 'low', fs=SR, output='sos'), np.abs(voz)); fala = np.clip(env / (env.max() * .08), 0, 1)
    duck = np.zeros(N); a_at, a_rel = np.exp(-1 / (.08 * SR)), np.exp(-1 / (.3 * SR)); s = 0.0
    for j in range(0, N, 48):
        x = fala[j]; s = x + (s - x) * (a_at ** 48 if x > s else a_rel ** 48); duck[j:j + 48] = s
    mu = mu * (gain * 10 ** (-11 * duck / 20))[:, None]
    f_, t_, Z = stft(mu.T, SR, nperseg=2048); db = np.interp(t_, np.arange(N) / SR, duck); sel = (f_ >= 1000) & (f_ <= 4000)
    Z[:, sel, :] *= (10 ** (-6 * db / 20))[None, None, :]; mu = istft(Z, SR, nperseg=2048)[1].T[:N]
    # controle do Agente 09 (22/12): duas janelas abaixo do piso de 9 dB → corte local na banda da voz, rampas de 0,3 s
    f_, t_, Z = stft(mu.T, SR, nperseg=2048)
    for a, b, f0, f1, dbc in ((122.6, 125.2, 1000, 2000, -3.0), (93.6, 95.9, 1000, 4000, -1.5)):
        env = np.clip(np.minimum((t_ - a + .3) / .3, (b + .3 - t_) / .3), 0, 1); bs = (f_ >= f0) & (f_ <= f1)
        Z[:, bs, :] *= (10 ** (dbc * env / 20))[None, None, :]
    mu = istft(Z, SR, nperseg=2048)[1].T[:N]
    mu = mu + efeitos(N)[:, None]
    corr = np.ones(N)
    for a, b, d, pct, sobe in banda(voz, mu.mean(1), SR, VIR[:-1], FIM):
        if d == d and d < 11.5: corr[int(a * SR):int(b * SR)] = 10 ** (-(11.5 - d) / 20)
    corr = np.convolve(corr, np.ones(w) / w, 'same'); mu *= corr[:, None]
    f_, t_, V = stft(voz, SR, nperseg=2048); _, _, T = stft(mu.mean(1), SR, nperseg=2048); sb = (f_ >= 1000) & (f_ <= 4000)
    ev = 10 * np.log10((np.abs(V[sb]) ** 2).sum(0) + 1e-14); et = 10 * np.log10((np.abs(T[sb]) ** 2).sum(0) + 1e-14)
    full = 10 * np.log10((np.abs(V) ** 2).sum(0) + 1e-14); fl = full > full.max() - 35; k = max(1, int(1.0 / (t_[1] - t_[0])))
    dif = np.convolve(np.where(fl, ev - et, 0), np.ones(k), 'same') / np.maximum(np.convolve(fl.astype(float), np.ones(k), 'same'), 1)
    red = np.where(np.convolve(fl.astype(float), np.ones(k), 'same') > k / 4, np.minimum(0, dif - 9), 0)
    loc = 10 ** (np.interp(np.arange(N) / SR, t_, red) / 20); w4 = int(.4 * SR); loc = np.convolve(loc, np.ones(w4) / w4, 'same'); mu *= loc[:, None]
    mu *= np.clip((FIM - .62 - np.arange(N) / SR) / 1.0, 0, 1)[:, None]          # fecho: fade de 1 s
    cl, _ = sf.read(CLIQUE); cl = np.stack([cl, cl], 1) if cl.ndim == 1 else cl[:, :2]
    i = int(TELA_FINAL * SR); cl = cl[:N - i].copy()
    tt = TELA_FINAL + np.arange(len(cl)) / SR; cl *= np.clip((135.4 - tt) / .3, 0, 1)[:, None]   # sem a batida grave depois que a trilha some
    novo = mu + voz[:, None]; novo[i:i + len(cl)] += cl * .8
    # gancho da v59 até 13,0 (corte seco, como aprovado) + o novo depois, emenda de 15 ms
    xf = int(.015 * SR); r = np.linspace(0, 1, xf)[:, None]
    mix = np.zeros((N, 2)); mix[:i13] = a59[:i13]; mix[i13:] = novo[i13:]
    mix[i13:i13 + xf] = a59[i13:i13 + xf] * (1 - r) + novo[i13:i13 + xf] * r
    tmp = dst + '.raw.wav'; sf.write(tmp, mix.astype(np.float32), SR)
    pre = 'alimiter=limit=0.5:level=false:attack=2:release=60'
    rr = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', pre + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(rr[rr.rindex('{'):rr.rindex('}') + 1])
    af = (pre + f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    r2 = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', af + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    mt = re.search(r'"normalization_type"\s*:\s*"(\w+)"', r2); print('normalization_type:', mt.group(1) if mt else '?')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af + ',alimiter=limit=0.82:level=false', '-ar', str(SR), dst], check=True)
    sf.write(dst.replace('.wav', '_voz.wav'), voz.astype(np.float32), SR); sf.write(dst.replace('.wav', '_trilha.wav'), mu.astype(np.float32), SR)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
