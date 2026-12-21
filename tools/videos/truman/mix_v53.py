# Vídeo 1 v53 — som. A mixagem da v50 é separada em voz e resto (demucs htdemucs, --two-stems=vocals).
# Nas cenas trocadas, os efeitos antigos (cadeado, contagem, calendário, desenho da ficha, linha do tempo...) saem do
# "resto" por separação harmônico/percussivo (fica a música sustentada); cada cena nova ganha o som da sua ação,
# por função e abaixo da voz; ambiência de quarto com TV de tubo contra os vácuos. Final em −14 LUFS.
# Uso: python3 mix_v53.py vocals.wav no_vocals.wav video_sem_som.mp4 saida.mp4
import sys, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import stft, istft, resample_poly
from scipy.ndimage import median_filter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from pcf_som import SR, lp, hp, bp, st, fade, rasgo, clique, carimbo, env

voc_p, rest_p, vid, out = sys.argv[1:5]
def rd(p):
    x, sr = sf.read(p)
    return resample_poly(x, SR, sr, axis=0) if sr != SR else x
voc = rd(voc_p); rest = rd(rest_p); n = min(len(voc), len(rest)); voc, rest = voc[:n], rest[:n]
t = np.arange(n) / SR; rng = np.random.default_rng(21)

# 1) tira os efeitos órfãos do "resto" nas cenas trocadas (fica só a parte harmônica = a trilha)
TROCADAS = [(18.6, 23.6), (32.4, 43.4), (49.0, 53.25), (56.1, 58.15), (64.4, 66.4), (71.15, 87.7), (87.7, 98.25)]
def harmonico(x):
    ys = []
    for c in range(2):
        f, tt, Z = stft(x[:, c], SR, nperseg=2048, noverlap=1536)
        M = np.abs(Z); Hm = median_filter(M, size=(1, 17)); Pm = median_filter(M, size=(17, 1))
        mask = Hm ** 2 / (Hm ** 2 + Pm ** 2 + 1e-12)
        _, y = istft(Z * mask, SR, nperseg=2048, noverlap=1536); ys.append(y[:len(x)])
    return np.stack(ys, 1)
for a, b in TROCADAS:
    i0, i1 = int((a - 0.3) * SR), int((b + 0.3) * SR); seg = rest[i0:i1]
    h = harmonico(seg); h = np.pad(h, ((0, len(seg) - len(h)), (0, 0)))
    w = np.clip(np.minimum((np.arange(len(seg)) / SR) / 0.3, (len(seg) / SR - np.arange(len(seg)) / SR) / 0.3), 0, 1)[:, None]
    rest[i0:i1] = seg * (1 - w) + h * w

# 2) efeitos das cenas novas (por função, abaixo da voz)
fx = np.zeros((n, 2))
def add(x, t0, g):
    x = st(x); i = int(t0 * SR); j = min(n, i + len(x)); fx[i:j] += x[:j - i] * g
def ruido(d): return rng.normal(0, 1, int(round(d * SR)))
def caneta(d):        # caneta riscando cartões: rajadas curtas de ruído agudo
    x = np.zeros(int(d * SR)); k = 0
    while k < len(x) - 4000:
        L = int(rng.uniform(0.08, 0.22) * SR); s = bp(ruido(L / SR), 2500, 7000) * env(L, 0.01, 9)
        x[k:k + L] += s * rng.uniform(0.5, 1.0); k += L + int(rng.uniform(0.04, 0.2) * SR)
    return fade(x, 0.2, 0.3)
def plateia(d):       # murmúrio de plateia: ruído na faixa da voz com modulação lenta, crescendo
    m = bp(ruido(d), 250, 2200); mod = 0.6 + 0.4 * np.abs(lp(ruido(d), 3))
    m = m * mod / (np.abs(m).max() + 1e-9); rise = np.linspace(0.3, 1.0, len(m))
    return fade(m * rise, 0.5, 0.4)
def aplauso(d):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * 90)):
        i = int(rng.uniform(0, len(x) - 900)); L = 600; x[i:i + L] += hp(ruido(L / SR), 1200) * env(L, 0.001, 70) * rng.uniform(0.3, 1)
    return fade(x / (np.abs(x).max() + 1e-9), 0.15, 0.5)
def projetor(d):      # motor do projetor: zumbido grave + tique-tique de 24 quadros
    tt = np.arange(int(d * SR)) / SR
    hum = 0.5 * np.sin(2 * np.pi * 55 * tt) + 0.25 * np.sin(2 * np.pi * 110 * tt)
    clk = np.zeros_like(tt); per = int(SR / 24)
    for i in range(0, len(tt) - 300, per): clk[i:i + 300] += hp(ruido(300 / SR), 2000) * env(300, 0.0005, 120)
    return fade(lp(hum, 300) * 0.5 + clk * 0.6, 0.6, 0.6)
add(rasgo(0.6), 18.85, 0.30)                       # o céu de cenário rasga
add(clique(), 35.10, 0.90)                         # a fenda do correio acende
add(caneta(3.6), 49.35, 0.10)                      # caneta nos cartões
add(plateia(2.3), 71.55, 0.16)                     # a plateia aparece
add(aplauso(0.9), 72.95, 0.20)                     # "ao vivo"
add(projetor(5.4), 79.85, 0.22)
for tt0 in (85.72, 86.02): add(carimbo(), tt0, 0.45)   # carimbos JAPÃO e HOLANDA (mesmo som)                    # projetor do cinema
for tt0 in (88.30, 88.90, 94.60): add(clique(), tt0, 0.35)   # refletores acendendo
add(carimbo(), 97.20, 0.55)                        # SÍNDROME DE TRUMAN
fx = hp(lp(fx, 9000), 120)

# 3) ambiência de quarto/TV de tubo na parte do Nasubi (abaixo de tudo, sobe só nas pausas)
def faixa(lo, hi, nivel):
    y = bp(rng.normal(0, 1, (n, 2)), lo, hi); return y / (np.sqrt((y ** 2).mean()) + 1e-9) * 10 ** (nivel / 20)
cama = faixa(40, 260, -40) + faixa(5000, 11000, -56) + (10 ** (-50 / 20) * np.sin(2 * np.pi * 60 * t))[:, None]
jan = np.clip((t - 18.4) / 1.0, 0, 1) * np.clip((98.6 - t) / 0.8, 0, 1)
mixa = voc + rest
w = int(0.2 * SR); e = np.sqrt(np.convolve((mixa ** 2).mean(1), np.ones(w) / w, mode='same')) + 1e-6
sobe = 10 ** (np.clip((-30 - 20 * np.log10(e)) / 20 * 6, 0, 6) / 20)
cama *= (jan * sobe)[:, None]

# 4) efeitos abaixo da voz: corte de 1–4 kHz nos efeitos quando há voz
ve = np.sqrt(np.convolve((voc ** 2).mean(1), np.ones(w) / w, mode='same'))
duck = np.clip(1 - 0.6 * (ve > 0.01), 0.4, 1)[:, None]
mid = bp(fx, 1000, 4000); fx = fx - mid + mid * duck

mix = voc + rest + fx + cama
tmp = out + '.wav'; sf.write(tmp, mix.astype(np.float32), SR)
meas = subprocess.run(['ffmpeg', '-nostats', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json', '-f', 'null', '-'],
                      capture_output=True, text=True).stderr
import json, re
js = json.loads(re.findall(r'\{[^{}]*\}', meas)[-1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', tmp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af,
                '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
os.remove(tmp)
