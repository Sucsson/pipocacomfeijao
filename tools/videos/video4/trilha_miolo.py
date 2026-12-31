"""Vídeo 4 · v15: a música que faltava. A mixagem até a v14 só tinha trilha na abertura, em 'alegre' e no fim; no resto era a voz sozinha.
Catálogo de sensações (cada filme com a sua música) e 3 propostas para o André escolher. A trilha some de propósito em dois pontos do roteiro:
'sem música nenhuma, só a água' (fica a água) e 'duas notas' (ficam as notas do Tubarão, que já estão na mixagem).
uso: python3 trilha_miolo.py base.wav palavras.json pasta_7s pasta_14s A|B|C saida.wav"""
import sys, os, json, re, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly
AQ = os.path.dirname(os.path.abspath(__file__)); BK = AQ + '/../assets/musicas/eleven/'; base, SR = sf.read(sys.argv[1]); PAL = json.load(open(sys.argv[2])); P7, P14, OP, SAI = sys.argv[3:7]; N = len(base); rng = np.random.default_rng(15)
def filt(x, f, t): return sosfiltfilt(butter(2, f, t, fs=SR, output='sos'), x, axis=0)
def le(p):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-ac', '2', '-ar', str(SR), '/tmp/_f.wav'], check=True); return sf.read('/tmp/_f.wav')[0]
def rms(x): return np.sqrt((x ** 2).mean() + 1e-12)
def cobre(x, n, xf=.7):         # repete com fusão até cobrir n amostras
    k = int(xf * SR); o = x.copy(); w = np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    while len(o) < n: o[-k:] = o[-k:] * w[::-1] + x[:k] * w; o = np.concatenate([o, x[k:]])
    return o[:n]
def bossa(d):                   # tema da página: o mesmo trecho s13 da abertura dos vídeos 2 e 3
    s = open(AQ + '/../video2/trilha_v2.py').read(); a = s.index('ir = rng.normal'); s = s[:s.index('# ---------- 1) o que todo mundo')] + s[s.index('def rhodes'):s.index('# ---------- 14)')]
    s = re.sub(r'E = json.load.*', 'E = {"end": 10}; NARR = OUT = ""; CARD = 0.0', s); g = {}; exec(s, g); b = np.zeros(int((d + 1) * 44100)); g['s13'](b, d); return resample_poly(np.stack([b, b], 1), 480, 441)[:int(d * SR)] if SR == 48000 else np.stack([b, b], 1)
def agua(d):                    # o chuveiro: chiado filtrado e pingos
    n = int(d * SR); x = filt(rng.normal(0, 1, (n, 2)), [900, 5200], 'band') * (1 + .12 * np.sin(2 * np.pi * .7 * np.arange(n) / SR))[:, None]
    for _ in range(int(d * 9)):
        k = rng.integers(0, max(1, n - 2400)); t = np.arange(2400) / SR; x[k:k + 2400] += (np.sin(2 * np.pi * (rng.uniform(900, 2200) + 9000 * t) * t) * np.exp(-t * 90) * .8)[:, None] * rng.uniform(.3, 1, 2)
    return x
def vento(d): n = int(d * SR); t = np.arange(n) / SR; return filt(rng.normal(0, 1, (n, 2)), [180, 700], 'band') * (.55 + .45 * np.sin(2 * np.pi * .23 * t + 1))[:, None]
def fita(d): n = int(d * SR); t = np.arange(n) / SR; return filt(rng.normal(0, 1, (n, 2)), [250, 3500], 'band') * .6 + (np.sin(2 * np.pi * 60 * t) + .5 * np.sin(2 * np.pi * 120 * t))[:, None] * .5
b7 = lambda n: le(f'{P7}/{n}.wav')[:int(6.3 * SR)]; b14 = lambda n: le(f'{P14}/{n}.wav')[:int(13.2 * SR)]; ek = lambda n, a, b: le(BK + n + '.mp3')[int(a * SR):int(b * SR)]
OPC = {   # gancho · Psicose · Tubarão · metade do sucesso · O Iluminado · "ou seja" · pergunta
 'A': dict(g=lambda: ek('misterio-caixa-de-musica-B', 2, 17), p=lambda: ek('noir-jazz-tensao-B', 2, 13), t=lambda: ek('epico-orquestral-tragico-B', 0, 13), m=lambda: ek('epico-orquestral-tragico-C', 6, 15), i=lambda: ek('misterio-caixa-de-musica-A', 8, 17), s=lambda: ek('misterio-caixa-de-musica-B', 8, 17), q=lambda: ek('misterio-caixa-de-musica-B', 8, 17)),
 'B': dict(g=lambda: b14('berberian_B_fita_magnetica'), p=lambda: b7('psicose_B_piano_e_gotas'), t=lambda: b7('tubarao_B_harpa_submersa'), m=lambda: b7('tubarao_A_metais_e_mar'), i=lambda: b7('iluminado_B_valsa_do_salao'), s=lambda: b14('iluminado_C_coro_estranho'), q=lambda: b7('psicose_B_piano_e_gotas')),
 'C': dict(g=lambda: le(f'{P14}/suspense_C_relogio_sintetizador.wav')[int(.5 * SR):int(3.9 * SR)], p=lambda: b14('psicose_A_cordas_nervosas'), t=lambda: b14('tubarao_C_coracao_e_boia'), m=lambda: b7('tubarao_A_metais_e_mar'), i=lambda: b7('iluminado_A_sintetizador_solene'), s=lambda: b14('psicose_C_cordas_agudas'), q=lambda: b7('iluminado_A_sintetizador_solene'))}[OP]
# (início, fim, sensação, fonte, fusão de entrada, fusão de saída, dB sob a voz, dB na pausa)
CAT = [(3.45, 13.45, 'curiosidade: do que ele foge?', OPC['g'], .8, .15, -31, -26), (21.9, 25.9, 'um lugar vazio demais', lambda: vento(6), .8, .8, -36, -32),
 (28.75, 34.5, 'sala de cinema, tema da página', lambda: bossa(6.6), .25, .7, -29, -22), (34.2, 38.95, 'clássico, elegância e perigo', OPC['p'], .6, .35, -30, -26),
 (38.7, 43.1, 'sem música: só a água', lambda: agua(5), .5, .6, -35, -31), (42.9, 47.75, 'a música que ele escreveu escondido', OPC['p'], .5, .3, -30, -26), (50.8, 58.9, 'ele mudou de ideia; e a faca?', OPC['p'], .5, .5, -31, -26),
 (58.6, 65.25, 'o mar e o que não aparece', OPC['t'], .5, .12, -30, -26), (73.75, 78.6, 'grandeza: metade do sucesso', OPC['m'], .4, .5, -29, -25), (78.3, 86.1, 'frio, o caminho contrário', OPC['i'], .5, .12, -30, -26),
 (95.0, 100.2, 'o monstro no ouvido', OPC['s'], .5, .8, -30, -25), (99.8, 126.2, 'estúdio vazio: chiado e zumbido (decisão do André: sem música no Berberian)', lambda: fita(27), .8, .8, -40, -37), (131.0, 138.15, 'pergunta no escuro', OPC['q'], .9, .3, -31, -27)]
m = np.zeros(N // 480 + 1)      # máscara da fala, a partir das palavras (100 por segundo)
for k, (t, _, w) in enumerate(PAL):
    e = min(PAL[k + 1][0], t + .12 + .075 * len(w)) if k + 1 < len(PAL) else t + .6
    if k + 1 < len(PAL) and PAL[k + 1][0] - e < .3: e = PAL[k + 1][0]
    m[int((t - .12) * 100):int((e + .05) * 100)] = 1
r = m.copy()
for k in range(1, len(r)): r[k] = max(m[k], r[k - 1] - 1 / 35) if m[k] < r[k - 1] else min(m[k], r[k - 1] + 1 / 12)
fala = np.interp(np.arange(N) / 480, np.arange(len(r)), r)[:, None]
bus = np.zeros_like(base); db = lambda v: 10 ** (v / 20); rel = []
for a, b, sens, fonte, fi, fo, dv, dp in CAT:
    ia, ib = int(a * SR), int(b * SR); n = ib - ia; x = filt(cobre(fonte(), n), 45, 'high')
    w = int(.8 * SR); nv = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(w) / w, 'same') + 1e-9); x = x * (nv.max() * .7 / np.maximum(nv, nv.max() * .12))[:, None] ** .6; x /= rms(x)     # nivela um pouco: a trilha não some no meio
    f = fala[ia:ib]; meio = filt(x, [900, 4200], 'band'); x = x - meio * .45 * f; g = db(dv) * f + db(dp) * (1 - f)
    e = np.ones(n); k = int(fi * SR); e[:k] = np.sin(np.linspace(0, np.pi / 2, k)); k = int(fo * SR); e[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)); bus[ia:ib] += x * g * e[:, None]
out = base + bus; pk = np.abs(out).max(); print(OP, 'pico', round(20 * np.log10(pk), 2)); 
if pk > db(-1): out = np.where(np.abs(out) > db(-1.5), np.sign(out) * (db(-1.5) + (1 - db(-1.5)) * .5 * np.tanh((np.abs(out) - db(-1.5)) / .1)), out)
sf.write(SAI, out, SR); sf.write(SAI[:-4] + '-trilha.wav', bus, SR)
for a, b, s, *_ in CAT:
    k = slice(int(a * SR), int(b * SR)); print(f'{a:6.1f}-{b:6.1f}  voz+efeitos {20*np.log10(rms(base[k])):6.1f}  trilha {20*np.log10(rms(bus[k])):6.1f}  {s}')
