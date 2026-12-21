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
for tt in (E['dis'], E['sta'], E['cop'], E['tri']): add(out, baque(), tt - .10, .38)   # cada silhueta acendendo: o mesmo baque, abaixo da voz
add(out, fichas(), E['push'] + .05, 0.7)
add(out, zumbido(E['cine'] - E['sem']), E['sem'], .45)
add(out, picote(), E['cine'], .9)
# as três mãos: o ano conta e a ficha cai na mesa
for r0, rch in ((0.0, 2.82), (39.82, 42.98), (76.40, 79.90)):      # cada abertura: o ano conta e a ficha cai
    contagem(R(r0) + .1, R(r0) + .9, 9); add(out, ficha_cai(), R(rch) + .7)
# Stallone: o cheque rasgado e a ficha SI MESMO caindo sobre ele (mesmo som das fichas)
add(out, ficha_cai(), R(61.5) + .67, .8)
# ---------------- som das cenas de arte (21/12): cada ação tem som, pela função ----------------
def lapis(d):        # o teste de lápis: riscos curtos e secos no papel
    n = int(d * SR); x = np.zeros(n)
    for k in range(int(d * 5)):
        i = int(rng.uniform(0, d - .3) * SR); L = int(rng.uniform(.12, .3) * SR); t_ = np.arange(L) / SR
        x[i:i + L] += bp(rng.normal(0, 1, L), 2200, 6500) * np.sin(np.pi * t_ / t_[-1]) ** 2 * rng.uniform(.4, 1)
    return x * .5
def tinta(d):        # o nanquim escorrendo: um inchaço grave e úmido
    n = int(d * SR); t_ = np.arange(n) / SR
    return lp(rng.normal(0, 1, n), 260) * np.minimum(1, t_ / 1.2) * np.minimum(1, (d - t_) / 1.0) * 1.6 + np.sin(2 * np.pi * 48 * t_) * .25 * np.minimum(1, t_ / 2) * np.minimum(1, (d - t_) / 1.0)
def projetor(d):     # o motor do projetor e o tremor do filme passando (24 quadros por segundo)
    n = int(d * SR); t_ = np.arange(n) / SR
    clac = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 24 * t_))) * bp(rng.normal(0, 1, n), 250, 800) * .9      # só o ronco e o clac grave do carretel
    return (clac + np.sin(2 * np.pi * 58 * t_) * .25) * np.minimum(1, t_ / 1.5) * np.minimum(1, (d - t_) / 1.5)
def tecla():         # cada tecla da máquina de escrever
    L = int(.05 * SR); t_ = np.arange(L) / SR
    return bp(rng.normal(0, 1, L), 1500, 5000) * np.exp(-t_ * 90) + np.sin(2 * np.pi * 180 * t_) * np.exp(-t_ * 60) * .4
def papel():         # o roteiro esticando no puxão
    L = int(.45 * SR); t_ = np.arange(L) / SR
    return bp(rng.normal(0, 1, L), 1800, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * t_))) * np.sin(np.pi * t_ / t_[-1]) * .7
def moeda():         # cada moeda caindo (o mesmo tilintar para todas)
    L = int(.25 * SR); t_ = np.arange(L) / SR; f0 = rng.uniform(3200, 5200)
    return (np.sin(2 * np.pi * f0 * t_) + .5 * np.sin(2 * np.pi * f0 * 1.51 * t_)) * np.exp(-t_ * 22) * .35
def desaba():        # a cidade desabando: estrondo grave e moedas espalhando
    n = int(2.2 * SR); t_ = np.arange(n) / SR
    return (np.sin(2 * np.pi * (36 + 28 * np.exp(-t_ * 6)) * t_) * np.exp(-t_ * 2.2) + lp(rng.normal(0, 1, n), 220) * np.exp(-t_ * 2.5) * .9) * .9
def racha():         # a ficha da fortuna rachando: estalo seco
    L = int(.35 * SR); t_ = np.arange(L) / SR
    return bp(rng.normal(0, 1, L), 1200, 8000) * np.exp(-t_ * 40) * 1.4 + np.sin(2 * np.pi * 90 * t_) * np.exp(-t_ * 25) * .6
def drone(d):        # a luz fechando sobre o milionário
    n = int(d * SR); t_ = np.arange(n) / SR
    return (np.sin(2 * np.pi * 55 * t_) + .6 * np.sin(2 * np.pi * 82.6 * t_)) * np.minimum(1, t_ / 1.5) * np.minimum(1, (d - t_) / .6) * .5
# Disney: o lápis, o nanquim, as janelas apagando (o mesmo clique de luz), o projetor ligando e rodando na sala do banqueiro
add(out, lapis(R(10.8) - R(3.9)), R(3.9), .065)
add(out, tinta(4.6), R(14.5), .18)
CLIQ = clique_luz()      # o mesmo clique, idêntico, para cada luz que apaga
add(out, CLIQ, R(19.44), .35); add(out, CLIQ, R(20.96), .35)
add(out, projetor(4.4), R(20.0), .045)
# Stallone: três dias e meio de máquina de escrever; o roteiro esticando a cada puxão
for k in range(18): add(out, tecla(), R(50.25) + k * 0.13 + rng.uniform(0, .04), .045)
for k in range(4): add(out, papel(), R(52.86) + 0.6 + k * 2.42, .07)
# Coppola: a luz da diretoria apaga (mesmo clique); moedas caindo e afinando; a cidade desaba; a ficha racha; a luz fecha no milionário
for k in range(90):
    tk = R(86.9) + k * 0.2
    if tk > R(95.4) and k % 4: continue
    if tk > R(96.0): break
    add(out, moeda(), tk + rng.uniform(0, .05), .06)
add(out, desaba(), R(96.75), .28)
add(out, racha(), R(100.6), .20)
add(out, drone(R(111.5) - R(108.6)), R(108.6), .10)
# ---------------- ambiência dosada (21/12): imersão em volume baixo, nunca vácuo ----------------
def cidade(d):       # a cidade lá fora: rumor grave de trânsito distante, ondulando
    n = int(d * SR); t_ = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), 90, 520) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t_ + 1)) * np.minimum(1, t_ / 1.0) * np.minimum(1, (d - t_) / 1.0) * 1.4
def vento(d):        # o vento frio do amanhecer
    n = int(d * SR); t_ = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), 300, 1800) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.21 * t_) ** 2) * np.minimum(1, t_ / 0.8) * np.minimum(1, (d - t_) / 0.8)
def relogio(d):      # o relógio da sala marcando a disputa (tique-taque, diferente do tique das contagens)
    n = int(d * SR); x = np.zeros(n)
    for k in range(int(d)):
        for h, f0 in ((0.0, 2600), (0.5, 2100)):
            i = int((k + h) * SR); L = int(.03 * SR)
            if i + L < n: tt = np.arange(L) / SR; x[i:i + L] += np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 140)
    return x * .6
def passos(d, bpm=168):   # passadas de corrida no asfalto
    n = int(d * SR); x = np.zeros(n); dt = 60 / bpm
    for k in range(int(d / dt)):
        i = int(k * dt * SR); L = int(.12 * SR)
        if i + L < n: tt = np.arange(L) / SR; x[i:i + L] += (lp(rng.normal(0, 1, L), 180) * 3 + bp(rng.normal(0, 1, L), 1500, 4000) * .3) * np.exp(-tt * 35) * (0.8 + 0.2 * (k % 2))
    return x
def sala(d):         # o ar pesado de uma sala grande (tom de sala + zumbido do lustre)
    n = int(d * SR); t_ = np.arange(n) / SR
    return (lp(rng.normal(0, 1, n), 200) * 1.2 + np.sin(2 * np.pi * 120 * t_) * .08) * np.minimum(1, t_ / 1.0) * np.minimum(1, (d - t_) / 0.8)
add(out, projetor(R(34.2) - R(24.2)), R(24.2), .028)            # o projetor continua rodando baixinho na sala do banqueiro
add(out, vento(R(43.94) - R(39.7)), R(39.7), .05)                # 1976: amanhecer na escadaria
add(out, cidade(R(52.9) - R(43.9)), R(43.9), .07)                # o quartinho: a cidade lá fora
add(out, relogio(R(61.4) - R(52.9)), R(52.9), .035)              # o cabo de guerra: o relógio marcando
add(out, cidade(R(64.5) - R(60.6)), R(60.6), .05)                # depois da recusa: o silêncio da sala com a cidade ao fundo
add(out, passos(R(69.7) - R(64.5)), R(64.5), .10)                # o treino: as passadas
add(out, vento(R(72.98) - R(69.6)), R(69.6), .045)               # no alto da escadaria
add(out, sala(R(86.7) - R(80.9)), R(80.9), .06)                  # a diretoria
add(out, sala(2.2), E['end_n'] - 9.6, .30)                         # a passagem do milionário para o card: o ar da sala segura o ambiente
# tela final
add(out, rd('/home/claude/pipocacomfeijao/tools/videos/assets/tela_final_clique_audio.flac'), E['end_n'], 1.0)

# ---------------- trilhas (só depois da escolha do André) ----------------
TJ = os.environ.get('TRILHAS')
if TJ and os.path.exists(TJ):
    for item in json.load(open(TJ)):      # [{arquivo, ini, t0, t1, g}]
        x = rd(item['arquivo']); x = x / (np.abs(x).max() + 1e-9)
        a, b = item['t0'], item['t1']; seg_ = x[int(item.get('ini', 0) * SR):int((item.get('ini', 0) + b - a) * SR)]
        add(mus, fade(seg_, item.get('fi', .3), item.get('fo', 1.0)), a, item.get('g', .5))

# dinâmica (21/12): a trilha nunca some; baixa sob a voz e cresce nas pausas, com subida lenta e descida rápida
env_ = np.abs(VOZ[:, 0]); env_ = lp(env_, 8); env_ = env_ / (env_.max() + 1e-9)
fala = (env_ > 0.035).astype(np.float64)[::480]                    # 100 Hz
sg = np.zeros_like(fala); v = 0.0
for i, f in enumerate(fala):                                        # ataque 0,12 s (baixa rápido quando a voz entra), soltura 0,7 s (sobe devagar na pausa)
    k = 1 - np.exp(-1 / (100 * (0.12 if f > v else 0.7))); v += (f - v) * k; sg[i] = v
sg = np.interp(np.arange(len(env_)) / 480, np.arange(len(sg)), sg)
duck = 1 - float(os.environ.get('DUCK', '0.62')) * sg
CV = os.environ.get('CURVA')
if CV and os.path.exists(CV):     # mapa de intensidade da trilha: [[t, dB], ...] (sobe nas viradas sem fala, desce sob a narração)
    pts = json.load(open(CV)); tt_ = np.arange(len(mus)) / SR
    mus = mus * (10 ** (np.interp(tt_, [p_[0] for p_ in pts], [p_[1] for p_ in pts]) / 20))[:, None]
# enquanto a voz fala, a trilha abre espaço na faixa das palavras (1–4 kHz) sem perder corpo
mus = mus - bp(mus, 1000, 4000) * (0.5 * sg)[:, None]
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
