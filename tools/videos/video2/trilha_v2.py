# Trilha original em blocos que mudam a cada virada da história + efeitos + mixagem com a narração
import numpy as np, soundfile as sf, json, sys, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100
E = json.load(open(sys.argv[1])); NARR = sys.argv[2]; OUT = sys.argv[3]; CARD = 0.0
S = {}; DUR = E["end"] + CARD; N = int(DUR * SR)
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
    """a música dá o tom da virada: entra, segura alguns segundos e some (tom = segundos audíveis)"""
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
            add(b, pluck(hz(m), .4), t0 + k * be / 2, .2)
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
# ---------- 6) fecho: Dó maior suave, sinos espaçados ----------
def s6(b, d):
    ch = [[48, 55, 60, 64], [45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59]]
    t = 0; i = 0
    while t < d:
        c = ch[i % 4]; add(b, pad([hz(m) for m in c], 3.2, 1800, .8, 1), t, .55); add(b, piano(hz(c[-1] + 12), 2.2), t + .4, .14); add(b, bass(hz(c[0] - 12), 3), t, .3)
        t += 2.8; i += 1
# ---------- 7) romance: 3/4 lento, arpejo de sino + pad quente (Mi bemol) ----------
def s7(b, d):
    be = 60 / 72; ch = [[51, 55, 58, 62], [48, 51, 55, 58], [44, 48, 51, 55], [46, 50, 53, 58]]
    for bar in range(int(d / (3 * be)) + 1):
        c = ch[bar % 4]; t0 = bar * 3 * be
        add(b, pad([hz(m) for m in c], 3 * be + 1, 1600, .5, .9), t0, .5); add(b, bass(hz(c[0] - 12), 3 * be, 1), t0, .4)
        for k, m in enumerate([c[0] + 12, c[2] + 12, c[3] + 12, c[1] + 24, c[3] + 12, c[2] + 12]): add(b, bell(hz(m), 1.8), t0 + k * be / 2, .13)
# ---------- 8) streaming/dados: pulso pop em Sol maior, batida firme ----------
def s8(b, d):
    be = 60 / 112; ch = [[55, 59, 62], [52, 55, 59], [48, 52, 55], [50, 54, 57]]
    for bar in range(int(d / (4 * be)) + 1):
        c = ch[bar % 4]; t0 = bar * 4 * be
        for k in range(4): add(b, kick(.9), t0 + k * be, .9); add(b, noise(.06, 5000, 12000, 50), t0 + k * be + be / 2, .1)
        for k in range(8): add(b, pluck(hz(c[k % 3] + 12), .3), t0 + k * be / 2, .1)
        add(b, pad([hz(m) for m in c], 4 * be + .5, 2400, .2, .5), t0, .35); add(b, bass(hz(c[0] - 24), be * 3.5), t0, .5)

# ---------- 9) OST de dorama: balada de piano em Ré maior (I–V–vi–IV), cordas entram no romance ----------
def piano(f, d=1.6): return lp(tone(f, d, ((1, 1), (2, .45), (3, .22), (4, .1), (5, .05)), 2.4, .003, .2), 5200)
def s9(b, d, cordas_em=0.0, mel=True):
    bpm = 70; be = 60 / bpm; prog = [[50, 54, 57], [45, 49, 52], [47, 50, 54], [43, 47, 50], [43, 47, 50], [45, 49, 52], [42, 45, 49], [47, 50, 54]]
    MEL = [[78, 76, 74, 69], [76, 74, 73, 69], [74, 73, 71, 66], [71, 69, 67, 69], [71, 74, 76, 74], [73, 74, 76, 69], [73, 69, 66, 69], [71, 73, 74, 74]]
    for bar in range(int(d / (4 * be)) + 1):
        c = prog[bar % 8]; t0 = bar * 4 * be
        add(b, piano(hz(c[0] - 12), 3.5), t0, .32); add(b, piano(hz(c[0] - 24), 3.5), t0, .18)
        arp = [c[0], c[1] + 12, c[2], c[1] + 12, c[0] + 12, c[2], c[1] + 12, c[2]]
        for k, m in enumerate(arp): add(b, piano(hz(m), 1.4), t0 + k * be / 2, .12)
        if mel and bar >= 1:
            for k, m in enumerate(MEL[bar % 8]): add(b, piano(hz(m), 1.8 if k < 3 else 3.0), t0 + k * be, .22)
        if mel and bar >= 2:
            for k, m in enumerate(MEL[bar % 8]): add(b, violino(hz(m - 12), be * (1.0 if k < 3 else 1.6), .12, .35), t0 + k * be, .32)
        if t0 >= cordas_em:
            add(b, pad([hz(m + 12) for m in c] + [hz(c[0])], 4 * be + 1.2, 2600, 1.0, 1.0), t0, .38)
            add(b, pad([hz(c[2] + 24)], 4 * be + 1, 3800, 1.4, 1.0), t0, .10)


# ---------- 10) aventura (Jurassic Park): fanfarra de metais em Si bemol, tímpanos ----------
def brass(f, d):
    n = int(d * SR); tt = np.arange(n) / SR
    v = sum(np.sin(2 * np.pi * f * k * tt + 0.3 * np.sin(2 * np.pi * 5 * tt)) / k ** 0.9 for k in range(1, 9))
    return lp(v * env(n, .06, .25), 2600) * .5
def timp(g=1.0):
    n = int(1.2 * SR); tt = np.arange(n) / SR
    return g * (np.sin(2 * np.pi * 58 * tt) * np.exp(-tt * 3.5) + lp(rng.normal(0, 1, n), 300) * np.exp(-tt * 18) * .6)
def s10(b, d):
    be = 60 / 96
    prog = [[46, 50, 53], [44, 48, 51], [51, 55, 58], [46, 50, 53]]
    mel = [(70, 1), (77, 1), (75, 0.5), (74, 0.5), (75, 1), (82, 2), (80, 1), (77, 1), (75, 2)]
    for bar in range(int(d / (4 * be)) + 1):
        c = prog[bar % 4]; t0 = bar * 4 * be
        add(b, pad([hz(m) for m in c] + [hz(c[0] + 12)], 4 * be + .6, 2200, .15, .5), t0, .55)
        for k in (0, 1.5, 2, 3, 3.5): add(b, timp(1 if k == 0 else .6), t0 + k * be, .5)
        for k in range(8): add(b, noise(.05, 3000, 9000, 80), t0 + k * be / 2, .07)
        add(b, bass(hz(c[0] - 12), be * 3.5, 1.2), t0, .5)
    tt = 0.2
    for m, dur in mel:
        add(b, brass(hz(m - 12), dur * be * 0.95), tt, .5); add(b, brass(hz(m - 24), dur * be * 0.95), tt, .25)
        tt += dur * be
        if tt > d: break


# ---------- 11) aflição: o dinossauro perto (drone grave, cordas em trêmulo dissonante, coração e passos) ----------
def s11(b, d):
    n = int(d * SR); tt = np.arange(n) / SR
    drone = (np.sin(2 * np.pi * 36.7 * tt) + .5 * np.sin(2 * np.pi * 55 * tt + .3 * np.sin(2 * np.pi * .2 * tt))) * np.minimum(1, tt / 1.2)
    add(b, lp(drone, 220) * .5, 0, 1)
    trem = np.zeros(n)
    for f in (hz(62), hz(63), hz(69)):
        trem += np.sin(2 * np.pi * f * tt + .2 * np.sin(2 * np.pi * 6 * tt)) * (0.55 + 0.45 * np.sin(2 * np.pi * 11 * tt))
    add(b, lp(trem, 2400) * (tt / d) ** 1.3 * .22, 0, 1)
    hb = 0.0; per = 0.86
    while hb < d:
        add(b, kick(.9), hb, .55); add(b, kick(.6), hb + .22, .4); hb += per; per = max(.55, per * .96)
    for k, st in enumerate(np.arange(0.4, d, 1.25)):
        m = int(1.6 * SR); u = np.arange(m) / SR; f0, g = ((34, .7), (29, .85), (38, .6))[k % 3]
        boom = np.sin(2 * np.pi * (f0 + 30 * np.exp(-u * 9)) * u) * np.exp(-u * 3.2) + lp(rng.normal(0, 1, m), 140 + 40 * (k % 3)) * np.exp(-u * 7) * .5
        add(b, boom, st + .06 * (k % 2), g)


def violino(f, d, a=.35, r=.5):
    n = int(d * SR); tt = np.arange(n) / SR; vib = 1 + .006 * np.sin(2 * np.pi * 5.5 * tt) * np.minimum(1, tt / .4)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    v = sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 10))
    return lp(v * env(n, a, r), 3200) * .35
def s12(b, d):
    """suspense: ostinato de cordas em Ré menor, piano grave martelado, violino agudo inquieto"""
    s11(b, d)
    be = 60 / 104; ost = [62, 65, 69, 65, 62, 65, 70, 65]
    for bar in range(int(d / (4 * be)) + 1):
        t0 = bar * 4 * be
        for k, m in enumerate(ost): add(b, lp(tone(hz(m - 12), .22, ((1, 1), (2, .5), (3, .3), (4, .15)), 9, .004, .05), 2400), t0 + k * be / 2, .22)
        add(b, piano(hz(38), 2.5), t0, .5); add(b, piano(hz(37 + (bar % 2)), 2.5), t0 + 2 * be, .35)
        if bar % 2 == 1: add(b, violino(hz(81 + (bar // 2) % 2), 4 * be + .4, .8, .6), t0, .22)


# ---------- 13) tema de abertura do Pipoca com Feijão: bossa de cinema (Rhodes, baixo acústico, vassourinha, flauta) ----------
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
# ---------- 14) gancho: mistério com pulso (arpejo de sintetizador, batida grave crescendo) ----------
def s14(b, d):
    be = 60 / 100; seq = [57, 64, 69, 72, 69, 64, 60, 64]
    for bar in range(int(d / (4 * be)) + 1):
        t0 = bar * 4 * be; g = min(1, .45 + bar * .2)
        for k, m in enumerate(seq): add(b, lp(tone(hz(m), .3, ((1, 1), (2, .4), (3, .25)), 6, .003, .05), 1800 + 500 * bar), t0 + k * be / 2, .16 * g)
        add(b, pad([hz(45), hz(52), hz(57)], 4 * be + .6, 900, .8, .6), t0, .5)
        for k in range(4): add(b, kick(.7 * g), t0 + k * be, .6)
    add(b, riser(1.4), max(0, d - 1.6), .25)


# ---------- 15) Seul / virada coreana: pulso moderno e suave, sem impacto ----------
def s15(b, d):
    be = 60 / 108; prog = [[57, 61, 64, 68], [54, 57, 61, 64], [50, 54, 57, 61], [52, 56, 59, 62]]   # A maj7, F#m7, Dmaj7, E6
    for bar in range(int(d / (4 * be)) + 1):
        c = prog[bar % 4]; t0 = bar * 4 * be
        add(b, pad([hz(m) for m in c], 4 * be + .8, 2000, .6, .7), t0, .45)
        for k in range(8): add(b, lp(tone(hz(c[k % 4] + 12), .25, ((1, 1), (2, .3)), 7, .004, .06), 2600), t0 + k * be / 2, .1)
        add(b, bass(hz(c[0] - 24), be * 3.5, 1.5), t0, .35)
        if bar >= 1:
            for k in range(4): add(b, kick(.45), t0 + k * be, .5)
            for k in (1, 3): add(b, noise(.08, 1500, 6000, 30), t0 + k * be, .08)


# ---------- 16) Brasil das novelas: violão de nylon, cordas e pandeiro leve (tema de novela, nostálgico e quente) ----------
def nylon(f, d=1.2):
    n = int(d * SR); tt = np.arange(n) / SR
    v = sum(np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (2.2 + 1.3 * k)) / k ** 1.1 for k in range(1, 7))
    return lp(v * env(n, .002, .1), 3400) * .6
def s16(b, d):
    be = 60 / 92; prog = [[43, 50, 55, 59], [40, 47, 52, 55], [36, 48, 52, 55], [38, 50, 54, 57]]   # G Em C D
    mel = [[71, 74, 76, 74], [71, 67, 69, 71], [72, 71, 69, 67], [69, 71, 72, 74]]
    for bar in range(int(d / (4 * be)) + 1):
        c = prog[bar % 4]; t0 = bar * 4 * be
        add(b, nylon(hz(c[0]), 2.5), t0, .5)
        for k, m in enumerate([c[1], c[2], c[3], c[2] + 12, c[3], c[2], c[1] + 12, c[3]]): add(b, nylon(hz(m), 1.2), t0 + k * be / 2, .26)
        add(b, pad([hz(m + 12) for m in c[1:]], 4 * be + 1, 2200, .9, .9), t0, .3)
        for k in range(8): add(b, noise(.06, 4000, 11000, 45), t0 + k * be / 2, .05 if k % 2 else .09)
        if bar >= 1:
            for k, m in enumerate(mel[bar % 4]): add(b, violino(hz(m - 12), be * (.95 if k < 3 else 1.4), .1, .3), t0 + k * be, .26)

C = {k: v for k, v in E['marcas'].items()}
S = {'plateia': C['coreia_virada'], 'respiro_fim': C['coreia_virada'] - 3.0}
END = DUR
mus = (sec(0, E['picote_t'] + .1, s14, .9, .2, .25)
       + sec(E['picote_t'] + .55, C['brasil'] + .3, s13, 1.0, .1, .6)
       + sec(C['brasil'] - .2, C['tensao'], s16, 1.0, .8, .5, tom=6.0)
       + sec(C['tensao'], C['jurassic'], s2, .95, .3, .25, tom=5.0)
       + sec(C['jurassic'] - 0.1, C['coreia_virada'] - 0.3, s12, 1.2, .25, .9)
       + sec(C['coreia_virada'] - .4, C['lago'], s15, .85, 1.0, .8, tom=5.5)
       + sec(C['lago'], C['stream'], lambda b, d: s9(b, d, cordas_em=C['romance'] - C['lago']), 1.45, .6, .7, tom=7.0)
       + sec(C['romance'] - .3, C['stream'], lambda b, d: s9(b, d, cordas_em=0), 1.45, .8, .7, tom=6.5)
       + sec(C['stream'], C['espelho'], s8, .75, .2, .6, tom=5.0)
       + sec(C['espelho'], C['acervo'], s6, 1.2, .4, .4, tom=4.5)
       + sec(C['acervo'], C['pergunta'], lambda b, d: s9(b, d, cordas_em=0, mel=False), .8, .6, .5, tom=6.0)
       + sec(C['pergunta'] - .2, END, s6, 1.3, .6, 1.0))
mus = hp(verb(mus, .25), 35)
# momentos sem música de fundo: o silêncio também marca a história
for a_, b_ in E.get('silencios', []):
    i0, i1 = int(a_ * SR), int(b_ * SR); fd = int(.25 * SR)
    g = np.ones(N); g[i0:i1] = 0; g[max(0, i0 - fd):i0] = np.linspace(1, 0, min(fd, i0)); g[i1:i1 + fd] = np.linspace(0, 1, len(g[i1:i1 + fd]))
    mus = mus * g
fx = np.zeros(N)
def beep(f, d): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * env(n, .003, .01)
def click(f=3500): n = int(.012 * SR); return bp(rng.normal(0, 1, n), f * .7, f * 1.3) * np.exp(-np.arange(n) / SR * 400)
def pop():
    n = int(.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 18) + 260; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
def ping(): return tone(1320, 1.6, ((1, 1), (2, .3)), 3.2)
def whoosh(d=.5):
    n = int(d * SR); t = np.arange(n) / SR; return bp(rng.normal(0, 1, n), 600, 5000) * np.sin(np.pi * t / d) ** 2 * .5

def wood(): n = int(.18 * SR); u = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * u) * np.exp(-u * 40) for f in (900, 1460)) * .6
def radar():
    n = int(.9 * SR); u = np.arange(n) / SR; f = 1500 * np.exp(-u * 2.5) + 400
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 4) * .7
def clank(p=1.0):
    n = int(.7 * SR); u = np.arange(n) / SR
    v = sum(np.sin(2 * np.pi * f * p * u) * np.exp(-u * dd) for f, dd in ((310, 6), (520, 9), (870, 13), (1330, 18)))
    return v * .35 + lp(rng.normal(0, 1, n), 900) * np.exp(-u * 25) * .6 + np.sin(2 * np.pi * 60 * u) * np.exp(-u * 10) * .8
def sweep_up(d=.7):
    n = int(d * SR); u = np.arange(n) / SR; f = 300 + 1700 * (u / d) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u / d) * .4
def tick_hi(f=2200): n = int(.06 * SR); u = np.arange(n) / SR; return np.sin(2 * np.pi * f * u) * np.exp(-u * 70)
def page():
    n = int(.35 * SR); u = np.arange(n) / SR; return bp(rng.normal(0, 1, n), 1500, 7000) * np.exp(-((u - .12) / .06) ** 2) * .6
def tvon():
    n = int(.4 * SR); u = np.arange(n) / SR
    return (bp(rng.normal(0, 1, n), 2000, 9000) * np.exp(-u * 14) * .5 + np.sin(2 * np.pi * 15600 * u) * np.exp(-u * 3) * .05 + np.sin(2 * np.pi * 120 * u) * np.exp(-u * 8) * .3)
def pluckpop(f=520): return pluck(f, .4) * .8
def stomp():
    n = int(1.8 * SR); u = np.arange(n) / SR
    return np.sin(2 * np.pi * (30 + 40 * np.exp(-u * 8)) * u) * np.exp(-u * 2.5) + lp(rng.normal(0, 1, n), 200) * np.exp(-u * 6) * .7
def glint():
    n = int(.5 * SR); u = np.arange(n) / SR; f = 2600 + 1800 * u
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 9) * .3
def tap(): n = int(.08 * SR); u = np.arange(n) / SR; return lp(rng.normal(0, 1, n), 3000) * np.exp(-u * 60)
def select_fx():
    out = np.zeros(int(.8 * SR))
    for i, m in enumerate((72, 76, 79, 84)):
        n = int(.12 * SR); u = np.arange(n) / SR; sq = np.sign(np.sin(2 * np.pi * hz(m) * u)) * .25 * np.exp(-u * 10)
        j = int(i * .06 * SR); out[j:j + n] += sq
    return lp(out, 6000)
def freeze_fx():
    n = int(1.2 * SR); u = np.arange(n) / SR
    shut = bp(rng.normal(0, 1, n), 1000, 6000) * (np.exp(-u * 60) + np.exp(-np.maximum(0, u - .07) * 60) * (u > .07)) * .8
    f = 600 * np.exp(-u * 3) + 60
    return shut + np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 2) * .3
def coins(d):
    out = np.zeros(int((d + .3) * SR))
    for i in range(int(d / .07)):
        n = int(.09 * SR); u = np.arange(n) / SR; f = 3000 + 900 * rng.random()
        j = int(i * .07 * SR); out[j:j + n] += (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 1.5 * u)) * np.exp(-u * 45) * .25
    return out

WV = [0]; STOMPS = []
for ev in E["ev"]:
    k, t0 = ev[0], ev[1]
    if k == "whoosh":
        WV[0] += 1; dd = (.35, .5, .65)[WV[0] % 3]; add(fx, whoosh(dd), t0 + .5 - dd, (.10, .12, .09)[WV[0] % 3])
    elif k == "type":
        for i in range(10): add(fx, click(2800 + 500 * rng.random()), t0 + i * .045, .15)
    elif k == "wood": add(fx, wood(), t0, .35)
    elif k == "radar": add(fx, radar(), t0, .25)
    elif k == "clank": add(fx, clank(ev[2] if len(ev) > 2 else 1.0), t0, .45)
    elif k == "sweep": add(fx, sweep_up(), t0, .3)
    elif k == "tickhi": add(fx, tick_hi(ev[2]), t0, .35)
    elif k == "page": add(fx, page(), t0, .4)
    elif k == "tvon": add(fx, tvon(), t0, .3)
    elif k == "pluckpop": add(fx, pluckpop(ev[2]), t0, .35)
    elif k == "stompfx":
        n = int(3.0 * SR); u = np.arange(n) / SR
        hit = np.sin(2 * np.pi * (24 + 50 * np.exp(-u * 8)) * u) * np.exp(-u * 1.4) * 1.4
        crunch = lp(rng.normal(0, 1, n), 700) * np.exp(-u * 9) * .9
        debris = lp(rng.normal(0, 1, n), 120) * np.exp(-u * 1.1) * .8 * np.minimum(1, u / .05)
        STOMPS.append((t0, hit + crunch + debris))
    elif k == "glint": add(fx, glint(), t0, .35)
    elif k == "tap": add(fx, tap(), t0, .4)
    elif k == "select": add(fx, select_fx(), t0, .35)
    elif k == "freeze": add(fx, freeze_fx(), t0, .45)
    elif k == "slide": add(fx, whoosh(.5), t0, .14)
    elif k == "numeros":
        nn = int(ev[2] / .05); u = np.arange(int(.03 * SR)) / SR
        for i in range(nn): add(fx, lp(np.sin(2 * np.pi * 1700 * u) * np.exp(-u * 160), 3000), t0 + i * .05, .16 * (1 - .4 * i / max(1, nn)))
        m = int(.25 * SR); u2 = np.arange(m) / SR
        add(fx, np.sin(2 * np.pi * (240 + 120 * np.exp(-u2 * 30)) * u2) * np.exp(-u2 * 16), t0 + ev[2], .35)
    elif k == "coins": add(fx, coins(ev[2]), t0, .3)
    elif k == "ticks2":
        nn = int(ev[2] / .07)
        for i in range(nn): add(fx, click(1700 + 600 * i / max(1, nn)), t0 + i * .07, .22)
    elif k == "ping": add(fx, ping(), t0, .22)
    elif k == "pop":
        WV[0] += 1; f0 = (900, 1150, 760)[WV[0] % 3]
        n = int(.12 * SR); u = np.arange(n) / SR; f = f0 * np.exp(-u * 18) + 260
        add(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 28), t0, .4)
    elif k == "stamp":
        n = int(.35 * SR); t = np.arange(n) / SR
        add(fx, np.sin(2 * np.pi * (70 + 90 * np.exp(-t * 40)) * t) * np.exp(-t * 14) + lp(rng.normal(0, 1, n), 1800) * np.exp(-t * 40) * .8, t0, .6)
    elif k == "shimmer": add(fx, sum(bell(f, 2.2) * g for f, g in ((1568, 1), (2093, .7), (2637, .5))), t0, .2)
    elif k == "ticks":
        nn = int(ev[2] / .055)
        for i in range(nn): add(fx, click(4200 + 1500 * i / max(1, nn)), t0 + i * .055, .2)
add(fx, impact(), C['carinha'], .5)
add(fx, revswell(1.1), C['tensao'] - 1.1, .35); add(fx, impact(), C['tensao'], .55)        # Brasil -> Coreia 1994
pass                                                   # virada coreana
add(fx, revswell(1.0), C['lago'] - 1.0, .22)                                                # entra o dorama
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', NARR, '-ac', '1', '-ar', str(SR), '/tmp/narr_mix.wav'])
v, _ = sf.read('/tmp/narr_mix.wav'); vv = np.zeros(N); vv[:min(N, len(v))] = v[:N]
envv = lp(np.abs(vv), 6); envv = np.clip(envv / (envv.max() + 1e-9) * 5, 0, 1); envv = lp(envv, 2)
duck = 1 - .55 * np.clip(envv * 2.5, 0, 1)
def rms(x): x = x[np.abs(x) > 1e-4]; return np.sqrt(np.mean(x ** 2))
vr = rms(vv); mus = mus / rms(mus) * vr * 10 ** (-15 / 20)
fx = fx / (np.max(np.abs(fx)) + 1e-9) * np.max(np.abs(vv)) * .6
for _t0, _s in STOMPS: add(fx, _s / np.max(np.abs(_s)) * np.max(np.abs(vv)) * .95, _t0, 1.0)  # pisada final bem presente
# picote (vinheta) no início do cinema
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', E['picote'], '-ac', '1', '-ar', str(SR), '/tmp/pic.wav'])
pc, _ = sf.read('/tmp/pic.wav'); pk = np.zeros(N); add(pk, pc, E['picote_t'], 1.0)
pk = pk / (np.max(np.abs(pk)) + 1e-9) * np.max(np.abs(vv)) * .8
mix = vv + mus * duck + fx + pk; mix = mix / (np.max(np.abs(mix)) + 1e-9) * .95
sf.write('/tmp/mix_pre.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-b:a', '192k', OUT])
print('ok', DUR)
