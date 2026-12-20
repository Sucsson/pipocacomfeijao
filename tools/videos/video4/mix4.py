# Mixagem do vídeo 4: narração (gancho + 1º parágrafo + resto com as pausas), áudios originais (violinos de Psicose,
# trailer alegre), trilhas escolhidas da abertura (suspense C, comédia C, terror A), notas do Tubarão e efeitos por função.
# uso: python3 mix4.py saida.wav
import numpy as np, soundfile as sf, json, sys, subprocess
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000; V4 = '/home/claude/v4/'
E = json.load(open(V4 + 'eventos4.json'))
N = int((E['end'] + 0.3) * SR); out = np.zeros((N, 2)); mus = np.zeros((N, 2))
rng = np.random.default_rng(3)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def st(x): return np.stack([x, x], 1) if x.ndim == 1 else x
def add(buf, x, t0, g=1.0):
    x = st(x); i = int(t0 * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(len(buf), i + len(x)); buf[i:j] += g * x[:j - i]
def rd(p):
    if p.lower().endswith(('.m4a', '.mp4', '.aac')):      # faixas baixadas da Sound Collection vêm em m4a/mp4
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-vn', '-ar', str(SR), '/tmp/_rd.wav'], check=True); p = '/tmp/_rd.wav'
    x, sr = sf.read(p)
    if sr != SR: x = resample_poly(x, SR, sr, axis=0)
    return x
def fade(x, a=0.01, b=0.01):
    x = st(x).copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb: x[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return x
def seg(x, a, b): return x[int(a * SR):int(b * SR) if b else None]

# ---------------- narração ----------------
g = rd(V4 + 'narr/gancho.mp3'); p1 = rd(V4 + 'narr/par1.mp3'); r = rd(V4 + 'narr/resto.mp3')
k = 0.85 / max(np.abs(g).max(), np.abs(p1).max(), np.abs(r).max())
add(out, fade(seg(g, 0, E['gcut']), 0, .03) * k, E['g1'])
add(out, fade(seg(g, E['gcut'], None), .02, .05) * k, E['g2'])
add(out, fade(p1, 0, .05) * k, E['p'])
cuts = [E['r0']] + [a for a, d, n, t in E['ins']] + [None]
for j in range(len(cuts) - 1):
    a, b = cuts[j], cuts[j + 1]
    t0 = a + E['off'] + sum(d for aa, d, n, t in E['ins'] if aa < a + 1e-6 and aa <= a)
    add(out, fade(seg(r, a, b), .015, .015) * k, t0)
VOZ = out.copy()

# ---------------- áudios originais nas pausas ----------------
ins = {n: (t, d) for a, d, n, t in E['ins']}
R_ = lambda x: x + E['off'] + sum(d for a, d, n, t in E['ins'] if x >= a)
ps = rd(V4 + 'clips/a_psycho.wav'); t, d = ins['psicose']; add(out, fade(ps[:int(d * SR)], .02, .12) / np.abs(ps).max() * .8, t)
import os
ha = rd(os.environ.get('ALEGRE', '/home/claude/pipocacomfeijao/tools/videos/assets/musicas/alegre - Sunny Day Instrumental (Meta Sound Collection).m4a'))[int(float(os.environ.get('ALEGRE_INI', 43)) * SR):]   # escolha do André: Sunny Day a partir de 0:43   # música alegre original (não a do trailer de 2005)
t = E['alegre_in']; dd = R_(70.5) - t                                            # de "alegre" até o fim do trecho do Iluminado (some antes de "Ou seja")
hx = ha[:int(dd * SR)] / np.abs(ha).max() * .16
e_ = np.ones(len(hx)); e_[:int(.4 * SR)] = np.linspace(0, 1, int(.4 * SR)); e_[-int(.7 * SR):] = np.linspace(1, 0, int(.7 * SR))
add(out, hx * e_[:, None], t)

# ---------------- trilhas da abertura ----------------
def mp(p): return rd(p)
sC = mp(V4 + 'trilhas/suspense_C_relogio_sintetizador.wav'); cC = mp('/home/claude/pipocacomfeijao/tools/videos/assets/musicas/comedia - Bag Of Tricks (Meta Sound Collection).m4a')[int(8.0 * SR):]   # escolha do André: Bag Of Tricks, já no balanço (0:08)
tA = mp(V4 + 'trilhas/terror_A_caixinha_de_musica.wav')
# suspense ALTO, e no "PARA TUDO" a fita para (tape stop)
F = E['freeze']; s1 = sC[int(1.2 * SR):int((1.2 + F) * SR)]   # começa no pulso já andando
n_ts = int(0.38 * SR); tail = sC[int((1.2 + F) * SR):int((1.2 + F) * SR) + n_ts * 3]
idx = np.cumsum(np.linspace(1.0, 0.05, n_ts)); idx = idx[idx < len(tail) - 1].astype(int)
ts_ = tail[idx] * np.linspace(1, 0, len(idx))[:, None]
add(mus, fade(s1, .01, 0), 0, 1.0); add(mus, ts_, F, 1.0)
# comédia na mesma cena (depois do rebobinar)
c0, c1 = E['com'], E['bal'] + 0.2          # do rebobinar até o fim da tela dividida (some na entrada do balanço vazio)
cc = cC[:int((c1 - c0) * SR)]; e_ = np.ones(len(cc)); e_[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
add(mus, cc * e_[:, None], c0, .75)
# terror no balanço: entra em "Agora tem alguém ali" e some na entrada do cinema
t_in = E['terror_in']; dur = E['cine'] + 0.35 - t_in
tt = tA[int(2.0 * SR):int((2.0 + dur) * SR)]; e_ = np.ones(len(tt)); e_[:int(.4 * SR)] = np.linspace(0, 1, int(.4 * SR)); e_[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR))
add(mus, tt * e_[:, None], t_in - 0.15, .8)

# ---------------- notas do Tubarão (duas notas graves, acelerando) ----------------
BEATS = [1.14, 1.56, 2.25, 2.7, 3.1, 3.45, 3.75, 4.0, 4.2, 4.38, 4.53, 4.66, 4.78, 4.89, 4.99, 5.08]
t_not = [c for c in E['cenas'] if c[1] == 'notas'][0][0]
def corda(f, d, a=.03):
    n = int(d * SR); tt_ = np.arange(n) / SR; v = sum(np.sin(2 * np.pi * f * kk * tt_ + kk) / kk ** 1.1 for kk in range(1, 12))
    v = lp(v, 900) * np.exp(-tt_ * 1.5); A = int(a * SR); v[:A] *= np.linspace(0, 1, A); v[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); return v
for i_, b in enumerate(BEATS):
    nxt = BEATS[i_ + 1] if i_ + 1 < len(BEATS) else b + 0.6
    f0 = 41.2 if i_ % 2 == 0 else 43.65            # mi e fá graves
    add(mus, corda(f0, max(.12, nxt - b + .05)), t_not + b, .55 + .35 * i_ / len(BEATS))
add(mus, corda(41.2, 1.4) * np.linspace(1, 0, int(1.4 * SR)), t_not + 5.2, .9)

# ---------------- efeitos (som segue a função) ----------------
def tick():   # o mesmo tique para toda contagem
    n = int(.03 * SR); return bp(rng.normal(0, 1, n), 2500, 7000) * np.exp(-np.arange(n) / SR * 160) * .5
def picote(d=.55):   # o picote seco do ingresso (abertura do cinema)
    n = int(d * SR); x = np.zeros(n)
    for kk in range(int(d * 90)):
        i = int(kk / 90 * SR + rng.uniform(0, .004) * SR)
        if i < n - 400: x[i:i + 400] += bp(rng.normal(0, 1, 400), 1500, 6000) * np.exp(-np.arange(400) / 60) * rng.uniform(.4, 1)
    return x * .6
def rebobinar(d):    # fita voltando rápido (só aqui)
    n = int(d * SR); tt_ = np.arange(n) / SR
    f = 900 + 700 * np.sin(2 * np.pi * 7 * tt_) + 1500 * tt_ / d
    v = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25 + bp(rng.normal(0, 1, n), 1500, 6000) * .35
    e_ = np.minimum(1, np.minimum(tt_ / .08, (d - tt_) / .1)); return v * e_
def piano(f, d=.7):
    n = int(d * SR); tt_ = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * kk * tt_) * np.exp(-tt_ * (2 + kk)) / kk for kk in range(1, 8)) * .35
add(out, rebobinar(E['com'] - E['rew']), E['rew'], .6)
add(out, picote(), E['cine'], .9)
R = lambda x: x + E['off'] + sum(d for a, d, n, t in E['ins'] if x >= a)
for kk in range(16): add(out, tick(), R(36.1) + .9 * kk / 15)                 # 1960 -> 1975
for kk in range(11): add(out, tick(), R(50.5) + 1.2 * kk / 10)                # 0% -> 50%
for kk in range(4): add(out, piano(329.6 if kk % 2 == 0 else 349.2), R(47.5) + kk * .28, .8)   # as duas teclas

# Berberian em diante: a trilha marca a virada, segue baixa sob a narração, sobe um pouco no card e some antes da tela final
BERB = os.environ.get('BERB', 'nenhuma')   # decisão do André: sem música no Berberian, só sons específicos (abaixo)
if BERB and BERB != 'nenhuma':
    b0 = R_(75.45) - 0.15; b1 = E['end_n']; n = int((b1 - b0) * SR)
    bx = rd(BERB); bx = bx / np.abs(bx).max()
    seg_ = int(6.4 * SR); xf = int(.6 * SR); loop = bx[:seg_].copy()     # repete o motivo com fusão suave até cobrir o trecho
    while len(loop) < n:
        nx = bx[int(.3 * SR):seg_].copy(); w = np.linspace(0, 1, xf)[:, None]
        loop[-xf:] = loop[-xf:] * (1 - w) + nx[:xf] * w; loop = np.concatenate([loop, nx[xf:]])
    loop = loop[:n]; tt_ = np.arange(n) / SR; g_ = np.full(n, .3)
    g_[tt_ < 4.5] = .75; k_ = (tt_ >= 4.5) & (tt_ < 5.5); g_[k_] = np.linspace(.75, .3, k_.sum())
    c_ = (tt_ >= E['card'] - b0) & (tt_ < E['card'] - b0 + 3.5); g_[c_] = .5
    g_[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR)); g_[-int(1.0 * SR):] *= np.linspace(1, 0, int(1.0 * SR))
    add(mus, loop * g_[:, None] * .7, b0)

# Berberian: sons específicos (escolha do André) — o grito da atriz e o golpe na melancia (áudio do trailer),
# e um som de estúdio que sobe de leve quando o técnico aumenta o volume (VU) e segue até "caos na combinação"
BA = rd(V4 + 'raw/Berberian_00-49-29.wav'); BA = BA / np.abs(BA).max()
grito = fade(seg(BA, 26.72, 28.35), .02, .25); add(out, grito * .55, R_(85.6) + 0.05)
mel = np.concatenate([seg(BA, 23.66, 24.05), np.zeros((int(.2 * SR), BA.shape[1] if BA.ndim > 1 else 1))[:, 0] if BA.ndim == 1 else np.zeros((int(.2 * SR), BA.shape[1])), seg(BA, 25.02, 25.32)])
add(out, fade(mel, .005, .08) * .8, R_(88.6) + 0.02)
# o "vuuu" começa no quadro em que a mão do técnico aparece no fader (dentro do plano das fichas, fonte 10,25 s, câmera lenta 0,41)
SUBIR = (10.25 - 9.72) / 0.41; RAMPA = (10.82 - 10.25) / 0.41
s0, s1 = R_(93.9) + SUBIR, E['perg'] + 2.8;   # some aos poucos quando entra a pergunta final
n = int((s1 - s0) * SR); tt_ = np.arange(n) / SR
f_ = 110 * (1 + .12 * np.clip(tt_ / RAMPA, 0, 1)) * (1 + .003 * np.sin(2 * np.pi * .4 * tt_))
tom = sum(np.sin(2 * np.pi * np.cumsum(f_ * h) / SR + h) * a for h, a in ((1, 1), (2, .5), (3, .3), (4, .15)))
tom = lp(tom, 1400) + .25 * bp(rng.normal(0, 1, n), 2000, 7000)          # tom de estúdio + chiado de fita
g_ = np.clip(tt_ / RAMPA, 0, 1) ** 1.5; nf_ = int(2.8 * SR); g_[-nf_:] *= np.linspace(1, 0, nf_) ** 1.5
add(mus, tom / np.abs(tom).max() * g_ * .2, s0)
# faca no repolho: o golpe (fonte 18,5 s no plano b_repolho, velocidade 0,9) e o repolho esmagando na tigela (início de b_mush)
def golpe(d=.35):
    nn = int(d * SR); x_ = bp(rng.normal(0, 1, nn), 700, 5000) * np.exp(-np.arange(nn) / SR * 22)
    for c_ in range(14):                     # estalos das folhas
        i_ = int(rng.uniform(0, .12) * SR); L_ = int(.006 * SR); x_[i_:i_ + L_] += bp(rng.normal(0, 1, L_), 2000, 8000) * 2.5
    tt2 = np.arange(nn) / SR; x_ += np.sin(2 * np.pi * (60 + 90 * np.exp(-tt2 * 30)) * tt2) * np.exp(-tt2 * 18) * 1.6   # baque
    return x_ / np.abs(x_).max()
def esmaga(d=.6):
    nn = int(d * SR); x_ = lp(rng.normal(0, 1, nn), 1800) * np.exp(-np.arange(nn) / SR * 7) * (1 + .6 * np.sin(2 * np.pi * 23 * np.arange(nn) / SR))
    return x_ / np.abs(x_).max()
add(out, golpe() * .55, R_(90.55) + (18.5 - 17.3) / 0.9 - 0.17)   # adiantado: o golpe cai no movimento rápido da faca (≈1:56.36)
add(out, esmaga() * .4, R_(92.0) + 0.03)

# tela final (a mesma do vídeo 3, com o tique do clique)
add(out, rd('/home/claude/pipocacomfeijao/tools/videos/assets/tela_final_clique_audio.flac'), E['end_n'], 1.0)

# ---------------- ducking da trilha sob a voz e soma ----------------
env = np.abs(VOZ[:, 0]); env = lp(env, 6) ; env = env / (env.max() + 1e-9)
duck = 1 - 0.55 * np.clip(env * 6, 0, 1)
out += mus * duck[:, None]
out = hp(out, 30)
sf.write('/tmp/mix4_raw.wav', out / (np.abs(out).max() + 1e-9) * .9, SR)
o = sys.argv[1] if len(sys.argv) > 1 else V4 + 'mix4.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/mix4_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), o], check=True)
print('ok', o)
