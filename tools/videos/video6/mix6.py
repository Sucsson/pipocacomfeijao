# Vídeo 6 · mixagem: narração (gancho em 0 s, resto em 12,9 s) + trilha que baixa sob a voz e cresce nas pausas.
# uso: python3 mix6.py trilha.wav saida.wav   (nível final -14 LUFS, pico -1,5 dBTP via ffmpeg depois)
import sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; R0 = 12.9; FIM = 157.90
VIR = [0, 12.9, 34.8, 60.51, 87.01, 97.78, 128.80, 142.10, FIM]   # frase do despejo regravada (22/12): +0,08 s   # tempos depois da emenda (Agente 09, P2)
ALVO = [-19, -19, -22, -19, -19, -22, -21, -19]   # síntese volta a −19 (C2); À Procura, Tokyo e reflexão −3 dB (C3)   # síntese e final sobem um pouco
M = '/home/claude/v6/'
def carrega(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def main(trilha, dst):
    N = int(FIM * SR)
    voz = np.zeros(N); g = carrega(M + 'gancho2.wav'); rr = carrega(M + 'resto2.wav')
    voz[:len(g)] += g; i = int(R0 * SR); voz[i:i + len(rr)] += rr[:N - i]
    mu, _ = sf.read(trilha); mu = mu[:N]
    if len(mu) < N: mu = np.pad(mu, ((0, N - len(mu)), (0, 0)))
    # nível por virada (rampas de 0,8 s entre elas)
    gain = np.ones(N); m1 = sosfilt(butter(2, 150, 'high', fs=SR, output='sos'), mu.mean(1))   # nível medido acima de 150 Hz (P5)
    for k in range(len(VIR) - 1):
        a, b = int(VIR[k] * SR), int(VIR[k + 1] * SR)
        rms = 20 * np.log10(np.sqrt(np.mean(m1[a:b] ** 2)) + 1e-9); gain[a:b] = 10 ** ((ALVO[k] - rms) / 20)
    w = int(0.8 * SR); gain = np.convolve(gain, np.ones(w) / w, 'same')
    # sidechain: -9 dB sob a voz, volta em ~0,6 s nas pausas
    env = np.abs(voz); sos = butter(2, 6, 'low', fs=SR, output='sos'); env = sosfilt(sos, env)
    fala = np.clip(env / (env.max() * 0.08), 0, 1)
    duck = np.zeros(N); a_at, a_rel = np.exp(-1 / (0.08 * SR)), np.exp(-1 / (0.3 * SR)); s = 0.0   # retorno 0,3 s (P4)
    for j in range(0, N, 48):     # envelope por blocos de 1 ms
        x = fala[j]; s = x + (s - x) * (a_at ** 48 if x > s else a_rel ** 48); duck[j:j + 48] = s
    dg = 10 ** (-11 * duck / 20)                                                   # ducking −11 dB (P1)
    mu = mu * (gain * dg)[:, None]
    # ganho de banda real de −6 dB em 1–4 kHz acionado pela voz (C3), por STFT
    from scipy.signal import stft, istft
    nper = 2048; f_, t_, Z = stft(mu.T, SR, nperseg=nper)
    db = np.interp(t_, np.arange(N) / SR, duck)
    sel = (f_ >= 1000) & (f_ <= 4000)
    Z[:, sel, :] *= (10 ** (-6 * db / 20))[None, None, :]
    mu = istft(Z, SR, nperseg=nper)[1].T[:N]
    sfx_p = M + 'sfx6.wav'                       # efeitos por função (C5), já no nível certo
    import os
    if os.path.exists(sfx_p):
        fx, _ = sf.read(sfx_p); fx = fx[:N]; mu[:len(fx)] += fx
    # garantia da meta (C3): voz ≥ 10 dB acima da trilha em 1–4 kHz em toda virada; corrige com a régua comum
    sys.path.insert(0, '/home/claude/pipocacomfeijao/tools/videos/lib'); from medir_mix import banda
    corr = np.ones(N)
    for a, b, d, pct, sobe in banda(voz, mu.mean(1), SR, VIR[:-1], FIM):
        if d == d and d < 11.5: corr[int(a * SR):int(b * SR)] = 10 ** (-(11.5 - d) / 20)
    w = int(0.8 * SR); corr = np.convolve(corr, np.ones(w) / w, 'same'); mu *= corr[:, None]
    # correção local: em qualquer trecho de fala em que a trilha chegue a menos de 9 dB da voz em 1–4 kHz, baixa só ali
    from scipy.signal import stft as _st
    f_, t_, V = _st(voz, SR, nperseg=2048); _, _, T = _st(mu.mean(1), SR, nperseg=2048); sb = (f_ >= 1000) & (f_ <= 4000)
    ev = 10 * np.log10((np.abs(V[sb]) ** 2).sum(0) + 1e-14); et = 10 * np.log10((np.abs(T[sb]) ** 2).sum(0) + 1e-14)
    full = 10 * np.log10((np.abs(V) ** 2).sum(0) + 1e-14); fala = full > full.max() - 35
    k = max(1, int(1.0 / (t_[1] - t_[0])))
    dif = np.convolve(np.where(fala, ev - et, 0), np.ones(k), 'same') / np.maximum(np.convolve(fala.astype(float), np.ones(k), 'same'), 1)
    red = np.where(np.convolve(fala.astype(float), np.ones(k), 'same') > k / 4, np.minimum(0, dif - 9), 0)
    loc = 10 ** (np.interp(np.arange(N) / SR, t_, red) / 20)
    w = int(0.4 * SR); loc = np.convolve(loc, np.ones(w) / w, 'same'); mu *= loc[:, None]
    fo = np.clip((FIM - 0.02 - np.arange(N) / SR) / 1.0, 0, 1); mu *= fo[:, None]   # fecho com fade de 1 s (P3)
    mix = mu + voz[:, None]
    cl, sr2 = sf.read('/home/claude/pipocacomfeijao/tools/videos/assets/tela_final_clique_audio.flac')   # clique da tela final
    if cl.ndim == 1: cl = np.stack([cl, cl], 1)
    i = int((R0 + 139.43) * SR); cl = cl[:N - i]; mix[i:i + len(cl)] += cl[:, :2] * 0.8
    tmp = dst + '.raw.wav'; sf.write(tmp, mix.astype(np.float32), SR)
    # loudnorm em 2 passadas (linear) + limitador
    import json, re
    pre = 'alimiter=limit=0.5:level=false:attack=2:release=60'   # pré-limite a −4,6 dBTP para a 2ª passada ficar linear (C4)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', pre + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    af = (pre + f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.82:level=false")
    r2 = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', tmp, '-af', af.replace(',alimiter=limit=0.82:level=false', '') + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    mt = re.search(r'"normalization_type"\s*:\s*"(\w+)"', r2); print('normalization_type:', mt.group(1) if mt else '?')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR), dst], check=True)
    # faixas separadas para a régua comum (S10)
    sf.write(dst.replace('.wav', '_voz.wav'), voz.astype(np.float32), SR); sf.write(dst.replace('.wav', '_trilha.wav'), mu.astype(np.float32), SR)
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
