# Trilha original em blocos que mudam a cada virada da história + efeitos + mixagem com a narração
import numpy as np, soundfile as sf, json, sys, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100
E = json.load(open(sys.argv[1])); NARR = sys.argv[2]; OUT = sys.argv[3]; CARD = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
S = E["secoes"]; DUR = E["end"] + CARD; N = int(DUR * SR)
rng = np.random.default_rng(7)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, a, r):
    e = np.ones(n); A = max(1, int(a * SR)); R = max(1, int(r * SR)); e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R); return e
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += g * x[:j - i]
ir = rng.normal(0, 1, int(2.4 * SR)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.4); ir = lp(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2))
def verb(x, w=.3): return x + w * fftconvolve(x, ir)[:len(x)]
# ---------- instrumentos ----------
def tone(f, d, harm=((1, 1),), dec=3.0, a=.005, r=.05):
    n = int(d * SR); t = np.arange(n) / SR; v = sum(g * np.sin(2 * np.pi * f * k * t) for k, g in harm)
    return v * np.exp(-t * dec) * env(n, a, r)
def bell(f, d=1.4): return tone(f, d, ((1, 1), (2.76, .35), (5.4, .12)), 3.5)
def pluck(f, d=.5): return tone(f, d, ((1, 1), (2, .4), (3, .15)), 8)
def pizz(f): return lp(tone(f, .35, ((1, 1), (2, .5), (3, .25), (4, .1)), 14, .002, .03), 2500)
def mando(f, d=.18): return tone(f, d, ((1, 1), (2, .6), (3, .35), (4, .2), (5, .1)), 16, .002, .02)
def pad(fs, d, cut=1500, a=.6, r=.8):
    n = int(d * SR); t = np.arange(n) / SR; v = np.zeros(n)
    for f in fs:
        for dt in (-.08, .08):
            ff = f * 2 ** (dt / 12); v += sum(np.sin(2 * np.pi * ff * k * t) / k for k in range(1, 6))
    return lp(v / (len(fs) * 6), cut) * env(n, a, r)
def bass(f, d, dec=1.5): return lp(tone(f, d, ((1, 1), (2, .3)), dec, .01, .08), 400)
def kick(g=1):
    n = int(.4 * SR); t = np.arange(n) / SR; return g * np.sin(2 * np.pi * (45 + 70 * np.exp(-t * 28)) * t) * np.exp(-t * 8)
def noise(d, a, b, dec): n = int(d * SR); return bp(rng.normal(0, 1, n), a, b) * np.exp(-np.arange(n) / SR * dec)
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 180 + 1400 * (t / d) ** 2
    return (0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * bp(rng.normal(0, 1, n), 1500, 9000)) * (t / d) ** 2
def impact():
    n = int(2.4 * SR); t = np.arange(n) / SR; f = 30 + 55 * np.exp(-t * 3)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6) + lp(rng.normal(0, 1, n), 600) * np.exp(-t * 4) * .5 + hp(rng.normal(0, 1, n), 4000) * np.exp(-t * 2.2) * .15)
def revswell(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR; return hp(rng.normal(0, 1, n), 2500) * (t / d) ** 3
def sec(t0, t1, fn, g, fin=.5, fout=.6, tom=None):
    """a música dá o tom: entra, segura tom segundos e some"""
    if tom is not None and t1 - t0 > tom + 1.6: t1 = t0 + tom; fout = max(fout, 1.6)
    return _sec(t0, t1, fn, g, fin, fout)
def _sec(t0, t1, fn, g, fin=.5, fout=.6):
    """renderiza um bloco entre t0 e t1 (com sobra para o fade)"""
    d = t1 - t0 + fout; b = np.zeros(int(d * SR) + SR); fn(b, d)
    e = np.ones(len(b)); A = int(fin * SR); Z = int(fout * SR); e[:A] = np.linspace(0, 1, A); k = int((t1 - t0) * SR); e[k:k + Z] = np.linspace(1, 0, Z); e[k + Z:] = 0
    out = np.zeros(N); add(out, b * e, t0, g); return out
# ---------- 1) o que todo mundo conhece: Dó maior, sinos leves, clima de comédia de TV ----------
def s1(b, d):
    bpm = 104; be = 60 / bpm; ch = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    for bar in range(int(d / (4 * be)) + 1):
        c = ch[bar % 4]; t0 = bar * 4 * be
        for k, m in enumerate([c[0] + 12, c[1] + 12, c[2] + 12, c[1] + 12, c[0] + 24, c[2] + 12, c[1] + 12, c[2] + 12]):
            add(b, bell(hz(m)), t0 + k * be / 2, .22)
        for k in (0, 2): add(b, bass(hz(c[0] - 24), be * 1.8), t0 + k * be, .5)
        add(b, pad([hz(m) for m in c], 4 * be + .8, 2200, .3, .6), t0, .5)
        for k in range(8): add(b, noise(.05, 6000, 12000, 60), t0 + k * be / 2 + .01, .05 if k % 2 else .09)
# ---------- 2) tensão: Ré menor, ostinato de baixo, relógio, coração ----------
def s2(b, d):
    bpm = 84; be = 60 / bpm; ost = [38, 38, 41, 38, 45, 38, 44, 41]
    for bar in range(int(d / (4 * be)) + 1):
        t0 = bar * 4 * be
        for k, m in enumerate(ost): add(b, bass(hz(m), be * .6, 5), t0 + k * be / 2, .55)
        add(b, pad([hz(50), hz(57), hz(62)], 4 * be + 1, 700, .8, .8), t0, .6)
        if bar % 2: add(b, pad([hz(69), hz(70)], 4 * be + 1, 3000, 1.2, 1), t0, .08)  # dissonância no agudo
        for k in range(4): add(b, noise(.03, 3000, 9000, 150), t0 + k * be, .18)
        add(b, kick(.8), t0, 1); add(b, kick(.5), t0 + .28, 1)
        if bar >= 4:
            for k in range(8): add(b, pluck(hz([74, 77, 81, 77][k % 4]), .4), t0 + k * be / 2, .07)
# ---------- 3) revelação: sobe até a plateia, explode e abre em acorde maior ----------
def s3(b, d):
    tp = S["plateia"] - S["respiro_fim"]
    add(b, riser(tp), 0, .45)
    for k in range(int(tp / .5)): add(b, kick(.4 + .6 * k / max(1, tp / .5)), k * .5, 1)
    add(b, pad([hz(50), hz(57), hz(62)], tp + .3, 900, 1.5, .3), 0, .5)
    chs = [[46, 53, 58, 62], [41, 48, 53, 57], [48, 55, 60, 64], [50, 57, 62, 66]]
    t = tp
    for c in chs:
        add(b, pad([hz(m) for m in c], 2.2, 2600, .05, .8), t, .9); add(b, kick(1), t, 1); add(b, bass(hz(c[0] - 12), 2), t, .6)
        t += 1.9
# ---------- 4) investigação: Lá menor, pizzicato curioso, bem baixo ----------
def s4(b, d):
    bpm = 96; be = 60 / bpm; ch = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]
    for bar in range(int(d / (4 * be)) + 1):
        c = ch[bar % 4]; t0 = bar * 4 * be
        for k, m in enumerate([c[0], c[1], c[2], c[0] + 12, c[2], c[1], c[0], c[1]]): add(b, pizz(hz(m)), t0 + k * be / 2, .35)
        add(b, bass(hz(c[0] - 24), be * 3), t0, .35)
        for k in range(4): add(b, noise(.025, 4000, 10000, 200), t0 + k * be + be / 2, .1)
# ---------- 5) Itália: 6/8 de tarantela, bandolim em trêmulo, pandeiro ----------
def s5(b, d):
    bpm = 126; e8 = 60 / bpm / 2 * 2 / 3 * 1.5  # colcheia do 6/8
    bar6 = 6 * e8; ch = [[57, 60, 64], [52, 56, 59], [57, 60, 64], [52, 56, 59], [50, 53, 57], [57, 60, 64], [52, 56, 59], [57, 60, 64]]
    mel = [[76, 74, 72, 71, 72, 74], [76, 76, 74, 72, 71, 68], [69, 71, 72, 74, 76, 77], [76, 74, 72, 71, 72, 71]]
    for bar in range(int(d / bar6) + 1):
        c = ch[bar % 8]; t0 = bar * bar6; ml = mel[bar % 4]
        for k, m in enumerate(ml):
            for r in range(3): add(b, mando(hz(m)), t0 + k * e8 + r * e8 / 3, .16 * (1 - .15 * r))  # trêmulo
        for k in (0, 3): add(b, bass(hz(c[0] - 24), e8 * 2.5, 3), t0 + k * e8, .45)
        for k in (1, 2, 4, 5):
            for m in c: add(b, pluck(hz(m), .25), t0 + k * e8, .06)
        for k in range(6): add(b, noise(.08, 5000, 14000, 40), t0 + k * e8, .12 if k in (0, 3) else .06)
def rhodes(f, d):
    n = int(d * SR); tt = np.arange(n) / SR
    v = (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6) + .12 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 9))
    return v * np.exp(-tt * 1.6) * (1 + .08 * np.sin(2 * np.pi * 4.5 * tt)) * env(n, .004, .15) * .5
def flauta(f, d):
    n = int(d * SR); tt = np.arange(n) / SR; vib = 1 + .005 * np.sin(2 * np.pi * 5 * tt) * np.minimum(1, tt / .3)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    return (np.sin(ph) + .15 * np.sin(2 * ph) + lp(rng.normal(0, 1, n), 3000) * .03) * env(n, .05, .12) * .5
def s13(b, d):
    be = 60 / 128
    prog = [[57, 60, 64, 67, 71], [50, 54, 57, 60, 64], [55, 59, 62, 66, 69], [48, 52, 55, 59, 62]]   # Am9 D9 Gmaj9 Cmaj9
    bossa = [0, 1.5, 3, 4, 5.5, 7]
    for bar in range(int(d / (4 * be)) + 1):
        c = prog[bar % 4]; t0 = bar * 4 * be
        for k in (0, 1.5, 2.5): add(b, sum(rhodes(hz(m), be * 1.4) for m in c[1:]) * .35, t0 + k * be, .5)
        add(b, bass(hz(c[0] - 12), be * 1.4, 2), t0, .6); add(b, bass(hz(c[0] - 5), be * 1.2, 2), t0 + 2 * be, .5)
        for k in range(8): add(b, noise(.12, 2500, 9000, 25), t0 + k * be / 2, .05 if k % 2 else .08)
        for k in bossa: add(b, noise(.03, 1200, 4000, 120), t0 + k * be / 2, .12)
    mel = [(76, .5), (79, .5), (81, 1), (79, .5), (76, .5), (74, 1), (72, .5), (74, .5), (76, 2)]
    tt = be * 0.5
    for m, du in mel:
        add(b, flauta(hz(m), du * be * .95), tt, .32); tt += du * be
# ---------- 6) fecho: Dó maior suave, sinos espaçados ----------
def s6(b, d):
    ch = [[48, 55, 60, 64], [45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59]]
    t = 0; i = 0
    while t < d:
        c = ch[i % 4]; add(b, pad([hz(m) for m in c], 3.2, 1800, .8, 1), t, .55); add(b, bell(hz(c[-1] + 12), 2), t + .4, .12); add(b, bass(hz(c[0] - 12), 3), t, .3)
        t += 2.8; i += 1
jp, rs, rf, tl, it, pg, pl = S["japao"], S["respiro"], S["respiro_fim"], S["titulo"], S["italia"], S["pergunta"], S["plateia"]
P = dict((k, t) for t, k in json.load(open('planos18_tempos.json')))
END = DUR
# a música entra para dar o tom de cada virada e some; entre elas, só a voz
mus = (sec(0, P['logo'], s13, 1.0, .1, .6, tom=6.5)                 # abertura: tema PCF (bossa)
       + sec(P['logo'], jp, s1, .8, .3, .6, tom=5.0)               # o filme que todo mundo conhece
       + sec(jp, P['camera'], s2, .95, .3, .6, tom=6.0)            # virada: Japão
       + sec(P['regra'], P['camera'], s4, .55, .5, .6, tom=4.5)    # a regra do jogo
       + sec(P['multidao'] - .2, P['estrela'], s2, .9, .6, .6, tom=5.0)   # 15 milhões assistindo
       + sec(P['estrela'], rs, s2, .8, .8, .8, tom=4.5)            # 15 meses no quarto
       + sec(rf, tl + .3, s3, 1.0, .05, .8)                        # revelação: a plateia
       + sec(tl, P['linha'], s4, .55, .6, .6, tom=5.0)             # o documentário
       + sec(P['cameras'], it, s4, .55, .6, .6, tom=5.0)           # um ano depois
       + sec(it, P['acervo'], s5, 1.0, .15, .8, tom=6.5)           # Itália
       + sec(P['acervo'] - .2, pg, s6, 1.2, .6, .6, tom=5.0)       # acervo
       + sec(pg - .2, END, s6, 1.4, .8, 1.5))                      # fecho
mus = hp(verb(mus, .25), 35)
# ---------- efeitos ----------
fx = np.zeros(N)
def beep(f, d): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * env(n, .003, .01)
def click(f=3500): n = int(.012 * SR); return bp(rng.normal(0, 1, n), f * .7, f * 1.3) * np.exp(-np.arange(n) / SR * 400)
def pop():
    n = int(.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 18) + 260; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
def ping(): return tone(1320, 1.6, ((1, 1), (2, .3)), 3.2)
def whoosh(d=.5):
    n = int(d * SR); t = np.arange(n) / SR; return bp(rng.normal(0, 1, n), 600, 5000) * np.sin(np.pi * t / d) ** 2 * .5
VIRADAS = [P['titulo'], P['cameras'], P['acervo']]          # whoosh só nas viradas
for ev in E["ev"]:
    k, t0 = ev[0], ev[1]
    if k == "whoosh" and min(abs(t0 - v) for v in VIRADAS) < .8: add(fx, whoosh(), t0, .12)
    elif k == "rec": add(fx, beep(1650, .07), t0, .22); add(fx, beep(1650, .07), t0 + .16, .22); add(fx, beep(2200, .12), t0 + .32, .18)
    elif k == "static":
        n = int(.45 * SR); add(fx, bp(rng.normal(0, 1, n), 1500, 9000) * np.sin(np.pi * np.arange(n) / n) * .6, t0, .2)
    elif k == "stamp":
        n = int(.35 * SR); t = np.arange(n) / SR
        add(fx, np.sin(2 * np.pi * (70 + 90 * np.exp(-t * 40)) * t) * np.exp(-t * 14) + lp(rng.normal(0, 1, n), 1800) * np.exp(-t * 40) * .8, t0, .6)
    elif k == "shimmer" and t0 > 1: add(fx, sum(bell(f, 2.2) * g for f, g in ((1568, 1), (2093, .7), (2637, .5))), t0, .2)
    elif k == "ticks":                                          # toda contagem tem o mesmo som
        nn = int(ev[2] / .055)
        for i in range(nn): add(fx, click(4200 + 1500 * i / max(1, nn)), t0 + i * .055, .2)
    elif k == "pop" and P['linha'] <= t0 < P['cameras']: add(fx, pop(), t0, .4)   # as datas da linha do tempo, iguais entre si
# transições contadas pelo som (abertura fica só com o picote)
add(fx, revswell(1.1), jp - 1.1, .35); add(fx, impact(), jp, .6)          # 1ª virada: era real
add(fx, impact(), rs, .55)                                                  # respiro
add(fx, impact(), pl, .75)                                                  # a plateia
add(fx, revswell(.8), it - .8, .3); add(fx, whoosh(.7), it - .2, .3)        # Itália
for i, m in enumerate([57, 60, 64, 69, 72]): add(fx, mando(hz(m), .4), it + .05 + i * .045, .3)
# ---------- mix ----------
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', NARR, '-ac', '1', '-ar', str(SR), '/tmp/narr_mix.wav'])
v, _ = sf.read('/tmp/narr_mix.wav'); vv = np.zeros(N); vv[:min(N, len(v))] = v[:N]
envv = lp(np.abs(vv), 6); envv = np.clip(envv / (envv.max() + 1e-9) * 5, 0, 1); envv = lp(envv, 2)
duck = 1 - .55 * np.clip(envv * 2.5, 0, 1)
def rms(x): x = x[np.abs(x) > 1e-4]; return np.sqrt(np.mean(x ** 2))
vr = rms(vv); mus = mus / rms(mus) * vr * 10 ** (-15 / 20)
fx = fx / (np.max(np.abs(fx)) + 1e-9) * np.max(np.abs(vv)) * .6
mix = vv + mus * duck + fx; mix = mix / (np.max(np.abs(mix)) + 1e-9) * .95
sf.write('/tmp/mix_pre.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-b:a', '192k', OUT])
sf.write('/tmp/trilha_so.wav', mus / (np.max(np.abs(mus)) + 1e-9) * .9, SR)
print('ok', DUR)
