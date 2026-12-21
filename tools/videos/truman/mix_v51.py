# Vídeo 1 v51 — som: mantém a mixagem da v50 e acrescenta uma ambiência de quarto com TV de tubo (ronco grave,
# chiado de fita bem baixo) na parte do Nasubi, para acabar com os vácuos (regra de 21/12: dinâmica, nunca vácuo).
# A ambiência fica abaixo da voz e sobe um pouco nas pausas (dosada pelo envelope da própria mixagem).
# Uso: python3 mix_v51.py v50.mp4 v51_video.mp4 saida.mp4
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
v50, vid, out = sys.argv[1:4]
SR = 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v50, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); n = len(a); t = np.arange(n) / SR
rng = np.random.default_rng(11)

def faixa(lo, hi, nivel):
    x = rng.normal(0, 1, (n, 2)).astype(np.float32)
    sos = butter(2, [lo, hi], btype='band', fs=SR, output='sos')
    y = sosfilt(sos, x, axis=0); return (y / (np.sqrt((y ** 2).mean()) + 1e-9) * 10 ** (nivel / 20)).astype(np.float32)

cama = faixa(40, 260, -40) + faixa(5000, 11000, -56)                     # ronco do quarto + chiado de fita
cama += (10 ** (-50 / 20) * np.sin(2 * np.pi * 60 * t) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.13 * t)))[:, None].astype(np.float32)  # zumbido da TV
jan = np.clip((t - 18.4) / 1.0, 0, 1) * np.clip((98.6 - t) / 0.8, 0, 1)
# envelope da mixagem original (janela de 200 ms): onde a mix cai, a ambiência sobe até +6 dB
w = int(0.2 * SR); e = np.sqrt(np.convolve((a ** 2).mean(1), np.ones(w) / w, mode='same')) + 1e-6
db = 20 * np.log10(e); sobe = 10 ** (np.clip((-30 - db) / 20 * 6, 0, 6) / 20)
cama *= (jan * sobe)[:, None]
mix = a + cama
pk = np.abs(mix).max(); g = min(1.0, 10 ** (-1.2 / 20) / pk); mix *= g
p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out],
                   input=mix.astype(np.float32).tobytes())
print('ganho final', round(20 * np.log10(g), 2), 'dB')
