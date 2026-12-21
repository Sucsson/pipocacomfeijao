# Mixagem do vídeo 5: narração (gancho + resto) e efeitos por função. Trilhas entram depois que o André escolher
# (3 opções por virada). uso: python3 mix5.py saida.wav   [TRILHAS=arquivo.json com {momento: caminho}]
import numpy as np, soundfile as sf, json, sys, subprocess, os
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000; V5 = '/home/claude/video5/'
E = json.load(open(V5 + 'eventos5.json'))
TG, TR = E['tg'], E['tr']
def R(r): return TR + r
N = int((E['end'] + 0.3) * SR); out = np.zeros((N, 2)); mus = np.zeros((N, 2))
rng = np.random.default_rng(5)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def st(x): return np.stack([x, x], 1) if x.ndim == 1 else x
def add(buf, x, t0, g=1.0):
    x = st(x); i = int(t0 * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(len(buf), i + len(x)); buf[i:j] += g * x[:j - i]
def rd(p):
    if not p.lower().endswith(('.wav', '.flac')):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-vn', '-ar', str(SR), '/tmp/_rd5.wav'], check=True); p = '/tmp/_rd5.wav'
    x, sr = sf.read(p)
    if sr != SR: x = resample_poly(x, SR, sr, axis=0)
    return x
def fade(x, a=0.01, b=0.01):
    x = st(x).copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb: x[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return x

# ---------------- narração ----------------
g = rd(V5 + 'narr/gancho.mp3'); r = rd(V5 + 'narr/resto.mp3')
k = 0.85 / max(np.abs(g).max(), np.abs(r).max())
add(out, fade(g, 0, .05) * k, TG); add(out, fade(r, 0, .05) * k, TR)
VOZ = out.copy()

# ---------------- efeitos (o som segue a função) ----------------
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * d)
def tick():          # o mesmo tique para toda contagem
    n = int(.03 * SR); return bp(rng.normal(0, 1, n), 2500, 7000) * np.exp(-np.arange(n) / SR * 160) * .5
def clique_luz():    # o interruptor do lustre
    n = int(.08 * SR); x = bp(rng.normal(0, 1, n), 1500, 6000) * env(n, .001, 90); x[:int(.004 * SR)] *= 3; return x * .6
def carta():         # carta deslizando no feltro (as duas cartas: o mesmo som)
    n = int(.42 * SR); t = np.arange(n) / SR; x = bp(rng.normal(0, 1, n), 800, 4500) * np.sin(np.pi * t / t[-1]) ** 1.5; return x * .35
def baque():         # cada jogador que aparece (os três e o tríptico: o mesmo som)
    n = int(.6 * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 25)) * t) * np.exp(-t * 7)
    return (x + lp(rng.normal(0, 1, n), 400) * np.exp(-t * 30) * .4) * .8
def fichas(nf=26, d=.9):     # fichas de pôquer batendo umas nas outras
    n = int(d * SR); x = np.zeros(n)
    for _ in range(nf):
        i = int(rng.uniform(0, d - .06) * SR); L = int(.03 * SR); f0 = rng.uniform(2200, 4200); t = np.arange(L) / SR
        x[i:i + L] += np.sin(2 * np.pi * f0 * t) * np.exp(-t * 140) * rng.uniform(.4, 1) + bp(rng.normal(0, 1, L), 3000, 9000) * np.exp(-t * 200) * .5
    return x * .5
def ficha_cai():      # a ficha de cada mão assentando na mesa (o mesmo som nas três)
    return fichas(5, .35) * 1.4
def zumbido(d):       # o lustre falhando
    n = int(d * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 120 * t) + .4 * np.sin(2 * np.pi * 240 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7.3 * t + np.sin(t * 13))))
    return lp(x, 900) * .12 * np.minimum(1, (d - t) / .3)
def picote(d=.55):    # o picote seco do ingresso (abertura do cinema)
    n = int(d * SR); x = np.zeros(n)
    for kk in range(int(d * 90)):
        i = int(kk / 90 * SR + rng.uniform(0, .004) * SR)
        if i < n - 400: x[i:i + 400] += bp(rng.normal(0, 1, 400), 1500, 6000) * np.exp(-np.arange(400) / 60) * rng.uniform(.4, 1)
    return x * .6
def carimbo():        # todo carimbo/selo: o mesmo som
    n = int(.35 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 18) + bp(rng.normal(0, 1, n), 300, 2500) * np.exp(-t * 45) * .6) * .8
def rasgo(d=.5):
    n = int(d * SR); t = np.arange(n) / SR; x = bp(rng.normal(0, 1, n), 1200, 7000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 37 * t))) * np.minimum(1, t / .03) * np.exp(-t * 3)
    return x * .5
def claquete():
    n = int(.2 * SR); t = np.arange(n) / SR; return (bp(rng.normal(0, 1, n), 1500, 8000) * np.exp(-t * 90) * 1.2 + np.sin(2 * np.pi * 700 * t) * np.exp(-t * 60) * .4)
def lascas():         # as fichas do milionário quebrando
    return fichas(30, 1.0) * .5 + lp(rng.normal(0, 1, int(1.0 * SR)), 1200) * np.exp(-np.arange(int(1.0 * SR)) / SR * 6) * .06
def contagem(t0, t1, n):
    for kk in range(n): add(out, tick(), t0 + (t1 - t0) * kk / max(1, n - 1))

# gatilho na mesa
add(out, clique_luz(), .35, 1.0)
add(out, carta(), 1.0); add(out, carta(), 1.25)
for tt in (E['dis'], E['sta'], E['cop'], E['tri']): add(out, baque(), tt - .02, .7)
add(out, fichas(), E['push'] + .05, 0.7)
add(out, zumbido(E['cine'] - E['sem']), E['sem'], .45)
add(out, picote(), E['cine'], .9)
# as três mãos: o ano conta e a ficha cai na mesa
for r0, rch in ((0.0, 2.82), (39.82, 42.98), (76.40, 79.90)):
    contagem(R(r0) + .1, R(r0) + .8, 9); add(out, ficha_cai(), R(rch) + .38)
# Disney
contagem(R(7.4), R(10.0), 14)                                  # 8 -> 83 min
contagem(R(15.2), R(16.4), 6); contagem(R(17.0), R(18.2), 10)  # orçamento
add(out, carimbo(), R(19.44), .35); add(out, carimbo(), R(20.96), .35)  # as duas casas hipotecadas
# Stallone
contagem(R(44.18), R(44.88), 8)                                # US$ 106
for f_ in (50.9, 51.25, 51.6, 52.0): add(out, tick(), R(f_))   # dias do calendário
add(out, carimbo(), R(54.9), .35)                                   # a estrela do astro
contagem(R(57.6), R(59.2), 12)                                 # a oferta
add(out, rasgo(), R(60.58)); add(out, ficha_cai(), R(61.5) + .38, .8)          # a ficha SI MESMO assentando (mesmo som das mãos)
add(out, claquete(), R(64.72))
contagem(R(67.74), R(68.64), 14)                               # 28 dias
# Coppola
contagem(R(82.6), R(84.0), 10)                                 # 1977 -> 2024
add(out, carimbo(), R(85.3), .4)                                # os estúdios dizendo não (um carimbo só)
contagem(R(89.34), R(90.74), 12)                               # US$ 120 milhões
contagem(R(97.3), R(98.1), 6)                                  # 14 milhões
add(out, lascas(), R(108.9))
# tela final
add(out, rd('/home/claude/pipocacomfeijao/tools/videos/assets/tela_final_clique_audio.flac'), E['end_n'], 1.0)

# ---------------- trilhas (só depois da escolha do André) ----------------
TJ = os.environ.get('TRILHAS')
if TJ and os.path.exists(TJ):
    for item in json.load(open(TJ)):      # [{arquivo, ini, t0, t1, g}]
        x = rd(item['arquivo']); x = x / (np.abs(x).max() + 1e-9)
        a, b = item['t0'], item['t1']; seg_ = x[int(item.get('ini', 0) * SR):int((item.get('ini', 0) + b - a) * SR)]
        add(mus, fade(seg_, item.get('fi', .3), item.get('fo', 1.0)), a, item.get('g', .5))

env_ = np.abs(VOZ[:, 0]); env_ = lp(env_, 6); env_ = env_ / (env_.max() + 1e-9)
duck = 1 - 0.55 * np.clip(env_ * 6, 0, 1)
out += mus * duck[:, None]
out = hp(out, 30)
sf.write('/tmp/mix5_raw.wav', out / (np.abs(out).max() + 1e-9) * .9, SR)
o = sys.argv[1] if len(sys.argv) > 1 else V5 + 'mix5.wav'
r_ = subprocess.run(['ffmpeg', '-nostdin', '-i', '/tmp/mix5_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m_ = json.loads(r_[r_.rfind('{'):r_.rfind('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m_['input_i']}:measured_TP={m_['input_tp']}:measured_LRA={m_['input_lra']}"
      f":measured_thresh={m_['input_thresh']}:offset={m_['target_offset']}:linear=true,alimiter=limit=0.74:attack=2:release=60:level=0")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/mix5_raw.wav', '-af', af, '-ar', str(SR), o], check=True)
print('ok', o)
