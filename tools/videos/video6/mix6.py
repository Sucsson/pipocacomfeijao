# Vídeo 6 · mixagem: narração (gancho em 0 s, resto em 12,9 s) + trilha que baixa sob a voz e cresce nas pausas.
# uso: python3 mix6.py trilha.wav saida.wav   (nível final -14 LUFS, pico -1,5 dBTP via ffmpeg depois)
import sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; R0 = 12.9; FIM = 158.1
VIR = [0, 12.9, 34.8, 60.2, 86.7, 97.05, 128.55, 141.85, FIM]
ALVO = [-19, -19, -19, -19, -17, -19, -18.5, -17]   # síntese e final sobem um pouco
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
    gain = np.ones(N); m1 = mu.mean(1)
    for k in range(len(VIR) - 1):
        a, b = int(VIR[k] * SR), int(VIR[k + 1] * SR)
        rms = 20 * np.log10(np.sqrt(np.mean(m1[a:b] ** 2)) + 1e-9); gain[a:b] = 10 ** ((ALVO[k] - rms) / 20)
    w = int(0.8 * SR); gain = np.convolve(gain, np.ones(w) / w, 'same')
    # sidechain: -9 dB sob a voz, volta em ~0,6 s nas pausas
    env = np.abs(voz); sos = butter(2, 6, 'low', fs=SR, output='sos'); env = sosfilt(sos, env)
    fala = np.clip(env / (env.max() * 0.08), 0, 1)
    duck = np.zeros(N); a_at, a_rel = np.exp(-1 / (0.08 * SR)), np.exp(-1 / (0.6 * SR)); s = 0.0
    for j in range(0, N, 48):     # envelope por blocos de 1 ms
        x = fala[j]; s = x + (s - x) * (a_at ** 48 if x > s else a_rel ** 48); duck[j:j + 48] = s
    dg = 10 ** (-9 * duck / 20)
    mix = mu * (gain * dg)[:, None] * 1.0 + voz[:, None] * 1.0
    cl, sr2 = sf.read('/home/claude/pipocacomfeijao/tools/videos/assets/tela_final_clique_audio.flac')   # clique da tela final
    if cl.ndim == 1: cl = np.stack([cl, cl], 1)
    i = int((R0 + 139.35) * SR); cl = cl[:N - i]; mix[i:i + len(cl)] += cl[:, :2] * 0.8
    tmp = dst + '.raw.wav'; sf.write(tmp, mix.astype(np.float32), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.8:level=false', '-ar', str(SR), dst], check=True)
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
