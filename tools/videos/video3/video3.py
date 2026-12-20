# Vídeo 3 — Essa frase nunca foi dita (efeito Mandela -> Coherence). Compositor quadro a quadro.
# Gancho pronto (gancho_v5.mp4) + cinema + miolo + card em mistério + comentário + tela final.
import cv2, numpy as np, math, json, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
V3 = '/home/claude/v3/'
FD = '/home/claude/pipocacomfeijao/public/fonts/'
BAR = FD + 'barlow-condensed-latin-800-normal.woff2'
BARB = FD + 'barlow-condensed-latin-700-normal.woff2'
FRA = FD + 'fraunces-latin-opsz-normal.woff2'
FRI = FD + 'fraunces-latin-opsz-italic.woff2'
INTR = FD + 'inter-latin-400-normal.woff2'
INTB = FD + 'inter-latin-700-normal.woff2'
GOLD = (240, 196, 60); PAPER = (243, 231, 207); RED = (214, 40, 44); INK = (22, 16, 14); CREAM = (244, 234, 214)
_FC = {}
def font(p, s):
    k = (p, s)
    if k not in _FC: _FC[k] = ImageFont.truetype(p, s)
    return _FC[k]
def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def lerp(a, b, k): return a + (b - a) * k

# ---------------- tempos ----------------
class _Lazy:
    """lê o gancho quadro a quadro (sem guardar tudo na memória)"""
    def __init__(s, p): s.p = p; s.c = cv2.VideoCapture(p); s.n = int(s.c.get(7)); s.i = -1; s.f = None
    def __len__(s): return s.n
    def __getitem__(s, k):
        k = min(max(k if k >= 0 else s.n + k, 0), s.n - 1)
        if k != s.i:
            if k != s.i + 1: s.c.set(1, k)
            ok, f_ = s.c.read(); s.f = f_ if ok else s.f; s.i = k
        return s.f
GF = _Lazy(V3 + 'gancho_v5.mp4')
G = len(GF) / FPS                       # duração do gancho
A0 = 17.95                              # a narração "a" entra daqui (depois de "nunca foi dita")
OFF = G - A0
WD = [w for w in json.load(open(V3 + 'voz/a_words.json')) if w[0] >= 17.9]
# falas originais dos filmes, encaixadas em pausas da narração: (tempo na narração "a", duração, arquivo bruto, início no bruto, legenda)
FALAS = [
    dict(a=35.45, d=3.8, raw='vader', s0=58.3, leg=[('NO.', .35, .9), ('I', 1.45, 1.7), ('AM', 2.1, 2.6), ('YOUR', 2.75, 3.0), ('FATHER.', 3.0, 3.6)]),
    dict(a=48.83, d=5.0, raw='forrest2', s0=1.3, leg=[('MY', .1, .25), ('MOM', .25, .45), ('ALWAYS', .45, .8), ('SAID', .8, 1.1), ('LIFE', 1.1, 2.3), ('WAS', 2.3, 2.5), ('LIKE', 2.5, 2.8), ('A', 2.8, 3.1), ('BOX', 3.1, 3.4), ('OF', 3.4, 3.6), ('CHOCOLATES.', 3.6, 4.8)]),
    dict(a=56.22, d=3.1, raw='casa', s0=23.2, leg=[('IF', .0, .2), ('SHE', .2, .4), ('CAN', .4, .6), ('STAND', .6, .9), ('IT,', .9, 1.2), ('I', 1.2, 1.3), ('CAN.', 1.3, 1.7), ('PLAY', 2.6, 2.8), ('IT!', 2.8, 3.1)]),
    dict(a=71.48, d=1.6, raw='apollo', s0=20.5, leg=[('HOUSTON,', .1, .6), ('WE', .65, .75), ('HAVE', .75, .9), ('A', .9, 1.0), ('PROBLEM.', 1.0, 1.5)]),
    dict(a=56.40, d=1.45, raw='toca', s0=3.12, voz=True, leg=[('É', .08, .2), ('SÓ:', .2, .45), ('TOCA.', .95, 1.3)]),   # regravado sem o "Sam"
]
CORTES = [(56.40, 57.87)]   # trechos tirados da narração "a" (o "Sam" de "toca, Sam": no trecho do filme o Rick só diz "Play it")
def sh(x): return x + OFF + sum(f['d'] for f in FALAS if x >= f['a']) - sum(b - a for a, b in CORTES if x >= b)
for f in FALAS: f['t'] = sh(f['a'] - 0.001)      # início da fala no vídeo final
INS, D_INS, INS_A = FALAS[0]['t'], FALAS[0]['d'], FALAS[0]['a']
def T(i): return sh(WD[i][0])
def TE(i): return sh(WD[i][1])

# ---------------- legendas ----------------
FIX = {114: 'TOCA.', 25: 'IMITOU', 30: 'LUKE,', 52: 'LUKE.', 129: '13', 174: 'BROOME,', 328: 'NO ACERVO.', 343: 'O LINK.', 97: 'CHOCOLATES,', 261: 'TERRA,'}
toks = []; i = 0
while i < len(WD):
    a, b, w = WD[i]; w = FIX.get(i, w.strip()).upper()
    if any(c0 <= a < c1 for c0, c1 in CORTES): i += 1; continue
    if i == 104: w = 'CASABLANCA,'; b = WD[105][1]; toks.append([w, sh(a), sh(b)]); i += 2; continue
    toks.append([w, sh(a), sh(b)]); i += 1
for f in FALAS: toks += [[w, f['t'] + a, f['t'] + b] for w, a, b in f['leg']]
toks.sort(key=lambda x: x[1])
CH = []; cur = []
for tk in toks:
    cur.append(tk)
    if len(cur) >= 3 or len(' '.join(x[0] for x in cur)) > 15 or tk[0][-1] in '.,?!:':
        CH.append(cur); cur = []
if cur: CH.append(cur)
def legenda(fr, t, y):
    sel = None
    for k, c in enumerate(CH):
        nxt = CH[k + 1][0][1] if k + 1 < len(CH) else c[-1][2] + 0.5
        if c[0][1] - 0.05 <= t < min(nxt, c[-1][2] + 0.45): sel = c
    if not sel: return fr
    pim = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pim); f = font(BAR, 82)
    txt = ' '.join(x[0] for x in sel); x = (W - d.textlength(txt, font=f)) / 2
    for k, (wd, a, b) in enumerate(sel):
        if t >= a - 0.02: col = GOLD if (k == len(sel) - 1 or t < sel[k + 1][1] - 0.02) else (255, 250, 240)
        else: col = (150, 140, 130)
        d.text((x + 3, y + 4), wd, font=f, fill=(0, 0, 0)); d.text((x, y), wd, font=f, fill=col); x += d.textlength(wd + ' ', font=f)
    return cv2.cvtColor(np.array(pim), cv2.COLOR_RGB2BGR)

# ---------------- peças ----------------
def pil(fr, fn):
    pim = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov), ov); pim = Image.alpha_composite(pim, ov)
    return cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR)
def topo(fr):
    reg = fr[:170]
    pim = Image.fromarray(cv2.cvtColor(reg, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(170): d.line((0, k, W, k), fill=(8, 6, 6, int(110 * (1 - k / 170) ** 1.6)))
    d.line((60, 99, 1020, 99), fill=(255, 245, 230, 70), width=2)
    f = font(BAR, 30)
    def sp(x, y, s, col):
        for c in s: d.text((x, y), c, font=f, fill=col); x += f.getlength(c) + 6
    sp(62, 114, "PIPOCA COM FEIJÃO", GOLD + (255,)); s_ = "SESSÃO 003"; w_ = sum(f.getlength(c) + 6 for c in s_) - 6
    sp(1020 - w_, 114, s_, PAPER + (150,))
    fr[:170] = cv2.cvtColor(np.array(Image.alpha_composite(pim, ov).convert('RGB')), cv2.COLOR_RGB2BGR); return fr
def pill(fr, cx, cy, txt, a=1.0, size=34, bg=GOLD, fg=(25, 18, 14)):
    if a <= 0: return fr
    def dr(d, im):
        f = font(BAR, size); sp = 3; tw = sum(f.getlength(c) + sp for c in txt) - sp; w_ = tw + 60; x0 = cx - w_ / 2; y0 = cy - size * 0.88
        hh = size * 1.82
        d.rounded_rectangle((x0, y0, x0 + w_, y0 + hh), radius=10, fill=bg + (int(255 * a),))
        x = x0 + 30
        for c in txt: d.text((x, y0 + size * 0.26), c, font=f, fill=fg + (int(255 * a),)); x += f.getlength(c) + sp
    return pil(fr, dr)
def rotulo(fr, txt, t, t0, cy=222):
    prog = min(1, max(0, (t - t0) / 0.5))
    if prog <= 0: return fr
    return pill(fr, 540, cy, txt[:int(math.ceil(prog * len(txt)))])
def credito(fr, txt, y=1202):
    def dr(d, im):
        f = font(INTR, 21); tw = d.textlength(txt, font=f); d.text((1010 - tw, y), txt, font=f, fill=(200, 188, 165, 170))
    return pil(fr, dr)
def cover(src, w, h, fx=0.5, fy=0.5, zoom=1.0):
    sh, sw = src.shape[:2]; ar = w / h
    if sw / sh > ar: cw, ch = int(sh * ar), sh
    else: cw, ch = sw, int(sw / ar)
    cw, ch = int(cw / zoom), int(ch / zoom)
    x0 = int(min(max(fx * sw - cw / 2, 0), sw - cw)); y0 = int(min(max(fy * sh - ch / 2, 0), sh - ch))
    return cv2.resize(src[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_AREA if cw > w else cv2.INTER_CUBIC)
FH = 1560
_y = np.arange(FH, dtype=np.float32)[:, None]; _x = np.arange(W, dtype=np.float32)[None, :]
FULLA = (np.clip((FH - _y) / 480, 0, 1) ** 1.4 * (1 - 0.5 * np.clip(1 - _y / 260, 0, 1)) * (1 - 0.45 * (np.abs(_x - 540) / 540) ** 2.5))[..., None].astype(np.float32)
def cheia(img_full):
    fr = np.empty((H, W, 3), np.float32); fr[:] = np.array([14, 11, 12], np.float32)
    fr[:FH] = img_full.astype(np.float32) * FULLA + fr[:FH] * (1 - FULLA)
    return fr.astype(np.uint8)

# ---------------- imagens e trechos ----------------
IM = {k: cv2.imread(V3 + f'img/{k}.png') for k in ('fiona_monitor', 'cela', 'casas_cometa')}
CL = {}
def ler(nome, ini=0.0, dur=None):
    p = V3 + f'clips/{nome}.mp4'
    if not os.path.exists(p): return None
    c = cv2.VideoCapture(p); fps = c.get(5) or 30; c.set(0, ini * 1000); out = []
    while True:
        ok, f_ = c.read()
        if not ok or (dur and len(out) >= dur * fps): break
        h_ = 1000; out.append(cv2.imencode('.jpg', cv2.resize(f_, (int(f_.shape[1] * h_ / f_.shape[0]), h_), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 95])[1])
    return (out, fps)
def placeholder(nome):
    fr = np.empty((FH, W, 3), np.uint8); fr[:] = (24, 20, 20)
    def dr(d, im):
        for x in range(90, 990, 36): d.line((x, 330, x + 18, 330), fill=(120, 110, 100, 255), width=4); d.line((x, 1230, x + 18, 1230), fill=(120, 110, 100, 255), width=4)
        for y in range(330, 1230, 36): d.line((90, y, 90, y + 18), fill=(120, 110, 100, 255), width=4); d.line((990, y, 990, y + 18), fill=(120, 110, 100, 255), width=4)
        f = font(BAR, 46); s = 'TRECHO A CHEGAR'; d.text((540 - d.textlength(s, font=f) / 2, 700), s, font=f, fill=(150, 140, 130, 255))
        f2 = font(INTR, 34); d.text((540 - d.textlength(nome, font=f2) / 2, 770), nome, font=f2, fill=(200, 188, 165, 255))
    return pil(fr, dr)
_PH = {}
def clipf(nome, t, t0, rate=1.0, ini=0.0, label=''):
    k_ = (nome, ini)
    if k_ not in CL: CL[k_] = ler(nome, ini)
    if CL[k_] is None:
        if nome not in _PH: _PH[nome] = placeholder(label or nome)
        return _PH[nome]
    fr_, fps = CL[k_]; n = int(min(len(fr_) - 1, max(0, (t - t0) * fps * rate))); return cv2.imdecode(fr_[n], cv2.IMREAD_COLOR)

# ---------------- fundo das animações (padrão do vídeo 1/2) ----------------
BGA = cv2.imread('/home/claude/pipocacomfeijao/tools/videos/truman/card/bg_v2card.png')
def tela_anim(draw, t):
    """draw(d, im, t) desenha em RGBA sobre o fundo quente"""
    pim = Image.fromarray(cv2.cvtColor(BGA, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0))
    draw(ImageDraw.Draw(ov), ov, t); pim = Image.alpha_composite(pim, ov)
    return cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR)
def ctext(d, y, s, f, fill, cx=540):
    d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)
def al(c, a): return tuple(c[:3]) + (int(255 * max(0, min(1, a))),)

# ---------------- cinema (abertura) ----------------
CINE = cv2.imread(V3 + 'cine_raw.png')
m = np.zeros(CINE.shape[:2], np.uint8); cv2.rectangle(m, (150, 104), (930, 162), 255, -1); CINE = cv2.inpaint(CINE, m, 9, cv2.INPAINT_TELEA)
def _hdr(d, im):
    f = font(BARB, 34); s_ = "SESSÃO 003   ·   PIPOCA COM FEIJÃO"; sp = 8; tw = sum(f.getlength(c) + sp for c in s_) - sp; x = (W - tw) / 2
    for c in s_: d.text((x, 116), c, font=f, fill=(226, 206, 170, 255)); x += f.getlength(c) + sp
CINE = pil(CINE, _hdr)
Q = np.float32([(279, 398), (1012, 316), (1028, 1000), (279, 1000)])
QM = np.zeros((H, W), np.float32); cv2.fillConvexPoly(QM, Q.astype(np.int32), 1.0); QM = cv2.GaussianBlur(QM, (0, 0), 3)[..., None]
def cena_cine(t, t0):
    fr = CINE.astype(np.float32)
    src = clipf('vader_cine', t, t0 + 0.3, 0.8, label='O Império Contra-Ataca — Vader estende a mão')
    a = sm((t - t0 - 0.3) / 0.5)
    if a > 0:
        sh, sw = src.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (sw, 0), (sw, sh), (0, sh)]), Q)
        wv = cv2.warpPerspective(src, M, (W, H)).astype(np.float32) * (0.9 + 0.06 * math.sin(t * 23))
        fr = fr * (1 - QM * a) + wv * QM * a
    fr = fr.astype(np.uint8)
    t1 = t0 + 0.9
    def dr(d, im):
        e = eo((t - t1) / 0.45)
        if e <= 0: return
        f = font(FRA, 52); s = 'A frase mais famosa do cinema'
        d.text((540 - d.textlength(s, font=f) / 2 + 3, 1048 + 3 + 20 * (1 - e)), s, font=f, fill=(0, 0, 0, int(200 * e)))
        d.text((540 - d.textlength(s, font=f) / 2, 1048 + 20 * (1 - e)), s, font=f, fill=al(PAPER, e))
        e2 = eo((t - t1 - 0.35) / 0.4)
        if e2 > 0:
            f2 = font(FRA, 74); s2 = 'Nunca Foi Dita'; w2 = d.textlength(s2, font=f2)
            d.rectangle((540 - w2 / 2 - 26, 1130, 540 + w2 / 2 + 26, 1224), fill=al((178, 30, 36), e2))
            d.text((540 - w2 / 2, 1134), s2, font=f2, fill=al((255, 238, 225), e2))
    fr = pil(fr, dr)
    if t > t0 + 0.5: fr = pill(fr, 540, 222, 'VOCÊ LEMBRA?', a=eo((t - t0 - 0.5) / 0.3), size=30)
    return fr

# ---------------- animações ----------------
def cabeca(d, cx, cy, s, col):
    # perfil de cabeça virado para a direita
    pts = [(-60, 120), (-80, 40), (-78, -40), (-50, -100), (0, -128), (55, -110), (88, -60), (96, -10), (118, 30), (98, 44), (104, 70), (92, 84), (96, 108), (60, 120), (40, 150), (-60, 150)]
    d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=col)
def anim_voz(d, im, t):
    t0 = T(35) - 0.2
    cabeca(d, 470, 760, 2.4, (36, 28, 26, 255))
    cabeca(d, 470, 760, 2.32, (60, 46, 40, 255))
    # lembrança: onda dourada dentro da cabeça, ecoando para fora
    n = 30
    for k in range(n):
        x = 330 + k * 9.5; amp = (40 + 60 * abs(math.sin(k * 0.7 + t * 6))) * eo((t - t0 - 0.2) / 0.6) * (0.5 + 0.5 * math.sin(k / n * math.pi))
        d.rounded_rectangle((x, 640 - amp, x + 5, 640 + amp), radius=2, fill=al(GOLD, 0.9))
    for k in range(4):
        r = 120 + ((t - t0) * 160 + k * 90) % 360
        a = max(0, 1 - (r - 120) / 360) * eo((t - t0 - 0.4) / 0.5)
        d.arc((700 - r * 0.6, 640 - r, 700 + r * 0.6, 640 + r), -50, 50, fill=al(GOLD, a * 0.8), width=8)
    # coração/brilho de "jura": selo com a mão no peito -> ponto de interrogação que pisca na volta
    if t > T(44) - 0.1:
        e = eo((t - T(44) + 0.1) / 0.35)
        d.ellipse((760 - 70 * e, 360 - 70 * e, 760 + 70 * e, 360 + 70 * e), fill=al(RED, e))
        ctext(d, 360 - 62 * e, '?', font(FRA, int(1 + 110 * e)), al((255, 240, 230), e), 760)
WAV = np.abs(np.random.default_rng(3).normal(0, 1, 64)) * np.hanning(64) * 0 + np.abs(np.sin(np.linspace(0, 19, 64))) * (0.4 + 0.6 * np.random.default_rng(4).random(64))
SEG = [(6, 16), (24, 58)]   # "No." | "I am your father."
def anim_audio(d, im, t):
    t0 = INS + D_INS - 0.1                # entra só depois da fala original (sem aparecer antes e ser cortado)
    e = eo((t - t0) / 0.5)
    # cartão do áudio original
    x0, y0, x1, y1 = 90, 430, 990, 930
    d.rounded_rectangle((x0, y0 + 40 * (1 - e), x1, y1 + 40 * (1 - e)), radius=34, fill=al((22, 17, 16), 0.92 * e), outline=al(GOLD, 0.5 * e), width=3)
    oy = 40 * (1 - e)
    d.ellipse((140, 480 + oy, 230, 570 + oy), fill=al(GOLD, e)); d.polygon([(174, 500 + oy), (174, 550 + oy), (212, 525 + oy)], fill=al(INK, e))
    f = font(BAR, 40); d.text((262, 494 + oy), 'ÁUDIO ORIGINAL · 1980', font=f, fill=al(PAPER, e))
    play = min(1, max(0, (t - T(53)) / (TE(60) - T(53))))
    for k in range(64):
        x = 130 + k * 13; h_ = 18 + 150 * WAV[k]
        inseg = any(a <= k < b for a, b in SEG)
        col = (90, 80, 74)
        if inseg and k / 64 < play + 0.02: col = GOLD
        elif not inseg: col = (60, 54, 50)
        d.rounded_rectangle((x, 740 - h_ / 2 + oy, x + 7, 740 + h_ / 2 + oy), radius=3, fill=al(col, e))
    if play > 0:
        px = 130 + play * 64 * 13; d.line((px, 620 + oy, px, 860 + oy), fill=al(CREAM, e), width=3)
    # lupa procurando "Luke" (antes de tocar)
    if T(50) - 0.2 < t < T(53) + 0.2:
        u = (t - T(50) + 0.2) / (T(53) - T(50) + 0.2); lx = 160 + 700 * sm(u); a = min(1, (t - T(50) + 0.2) / 0.2, (T(53) + 0.2 - t) / 0.2)
        d.ellipse((lx - 70, 670, lx + 70, 810), outline=al(CREAM, a), width=10); d.line((lx + 50, 790, lx + 110, 860), fill=al(CREAM, a), width=16)
    # busca pelo nome: some sem achar
    if t > T(66) - 0.2:
        e2 = eo((t - T(66) + 0.2) / 0.4)
        d.rounded_rectangle((190, 1010, 890, 1110), radius=50, fill=al((243, 236, 226), e2))
        n = int(min(4, max(0, (t - T(67)) / 0.12)))
        d.text((250, 1028), 'LUKE'[:n], font=font(BAR, 60), fill=al(INK, e2))
        if n < 4 or (t * 2) % 1 < 0.5: d.line((250 + font(BAR, 60).getlength('LUKE'[:n]) + 6, 1030, 250 + font(BAR, 60).getlength('LUKE'[:n]) + 6, 1090), fill=al(INK, e2), width=4)
        if t > T(71) - 0.1:
            e3 = eo((t - T(71) + 0.1) / 0.3); r = 46 * (0.6 + 0.4 * e3)
            d.ellipse((820 - r, 1060 - r, 820 + r, 1060 + r), fill=al(RED, e3))
            d.line((820 - r * .45, 1060 - r * .45, 820 + r * .45, 1060 + r * .45), fill=al((255, 255, 255), e3), width=9)
            d.line((820 - r * .45, 1060 + r * .45, 820 + r * .45, 1060 - r * .45), fill=al((255, 255, 255), e3), width=9)
            ctext(d, 1150, '0 RESULTADOS', font(BAR, 48), al(RED, e3))
def fotograma(d, x, y, w, h, a, inner=None):
    d.rectangle((x, y, x + w, y + h), fill=al((18, 14, 13), a))
    for k in range(int(h / 34)):
        d.rounded_rectangle((x + 10, y + 12 + k * 34, x + 26, y + 30 + k * 34), radius=3, fill=al((70, 62, 56), a))
        d.rounded_rectangle((x + w - 26, y + 12 + k * 34, x + w - 10, y + 30 + k * 34), radius=3, fill=al((70, 62, 56), a))
    d.rectangle((x + 40, y + 20, x + w - 40, y + h - 20), fill=al((48, 38, 34), a))
def anim_casos(d, im, t):
    t0 = T(74) - 0.2
    for k in range(3):
        e = eo((t - t0 - 0.12 * k) / 0.45)
        if e <= 0: continue
        x = 80 + k * 320 + 300 * (1 - e); y = 560 + (k % 2) * 60
        fotograma(d, x, y, 280, 420, e)
        ctext(d, y + 120, '?', font(FRA, 180), al(GOLD, e), x + 140)
def capsula(d, cx, cy, s, a):
    d.polygon([(cx - 70 * s, cy + 60 * s), (cx + 70 * s, cy + 60 * s), (cx + 30 * s, cy - 60 * s), (cx - 30 * s, cy - 60 * s)], fill=al((205, 200, 190), a))
    d.rectangle((cx - 72 * s, cy + 60 * s, cx + 72 * s, cy + 90 * s), fill=al((120, 116, 110), a))
    d.ellipse((cx - 16 * s, cy - 20 * s, cx + 16 * s, cy + 12 * s), fill=al((40, 52, 70), a))
    d.rectangle((cx - 60 * s, cy + 90 * s, cx + 60 * s, cy + 190 * s), fill=al((170, 166, 160), a))
    d.polygon([(cx - 40 * s, cy + 190 * s), (cx + 40 * s, cy + 190 * s), (cx + 60 * s, cy + 240 * s), (cx - 60 * s, cy + 240 * s)], fill=al((90, 86, 82), a))
STARS = [(int(x), int(y), r) for x, y, r in zip(np.random.default_rng(9).uniform(0, 1080, 140), np.random.default_rng(10).uniform(180, 1500, 140), np.random.default_rng(11).uniform(1, 3.4, 140))]
def anim_apollo(d, im, t):
    t0 = T(116) - 0.2
    e = eo((t - t0) / 0.5)
    for x, y, r in STARS: d.ellipse((x - r, y - r, x + r, y + r), fill=al(CREAM, e * (0.4 + 0.6 * abs(math.sin(x + t)))))
    dx = (t - t0) * 14
    capsula(d, 600 + dx, 640, 1.5, e)
    if t > T(123) - 0.1:
        e2 = eo((t - T(123) + 0.1) / 0.35)
        d.rounded_rectangle((90, 300, 380, 420), radius=24, fill=al((18, 13, 11), 0.85 * e2))
        d.text((118, 302), '1970', font=font(FRA, 96), fill=al(GOLD, e2))
    if t > T(130) - 0.1:   # rádio para Houston
        for k in range(4):
            r = 40 + ((t - T(130)) * 220 + k * 70) % 280; a = max(0, 1 - r / 320) * min(1, (t - T(130) + 0.1) / 0.3)
            d.arc((520 + dx - r, 700 - r, 520 + dx + r, 700 + r), 120, 220, fill=al(GOLD, a), width=8)
def anim_venceu(d, im, t):
    t0 = T(146) - 0.2
    e = eo((t - t0) / 0.45)
    k = sm((t - T(152)) / 0.8)   # o filme cresce, a vida real encolhe
    # rolo de filme
    s1 = 1.0 + 0.35 * k; cx, cy = 340, 760
    r = 150 * s1; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=al(GOLD, e))
    d.ellipse((cx - r * .2, cy - r * .2, cx + r * .2, cy + r * .2), fill=al((60, 40, 20), e))
    for j in range(6):
        ang = j * math.pi / 3 + t * 0.8; px, py = cx + r * .58 * math.cos(ang), cy + r * .58 * math.sin(ang)
        d.ellipse((px - r * .17, py - r * .17, px + r * .17, py + r * .17), fill=al((60, 40, 20), e))
    ctext(d, cy + r + 30, '1995', font(FRA, int(80 * s1)), al(GOLD, e), cx)
    # rádio da missão (antena + caixa) que perde força
    s2 = 1.0 - 0.3 * k; a2 = e * (1 - 0.6 * k); cx2, cy2 = 780, 790
    d.rounded_rectangle((cx2 - 110 * s2, cy2 - 70 * s2, cx2 + 110 * s2, cy2 + 70 * s2), radius=16, fill=al((150, 144, 136), a2))
    d.ellipse((cx2 - 80 * s2, cy2 - 40 * s2, cx2 - 0 * s2, cy2 + 40 * s2), fill=al((70, 66, 62), a2))
    for j in range(3): d.rectangle((cx2 + 20 * s2, cy2 - 40 * s2 + j * 28 * s2, cx2 + 90 * s2, cy2 - 30 * s2 + j * 28 * s2), fill=al((70, 66, 62), a2))
    d.line((cx2 + 60 * s2, cy2 - 70 * s2, cx2 + 110 * s2, cy2 - 190 * s2), fill=al((150, 144, 136), a2), width=8)
    ctext(d, cy2 + 100 * s2, '1970', font(FRA, int(80 * s2)), al(PAPER, a2), cx2)
def anim_mandela(d, im, t):
    """efeito Mandela: a mesma lembrança, em duas versões que não batem"""
    t0 = T(162) - 0.2
    e = eo((t - t0) / 0.45); sp = 70 * sm((t - T(165)) / 0.6)
    for j, (dx, col) in enumerate(((-sp, (90, 170, 220)), (sp, (230, 80, 70)))):
        x0, y0 = 270 + dx, 520
        d.rounded_rectangle((x0, y0, x0 + 540, y0 + 640), radius=20, fill=al((243, 236, 226), e * (0.55 if j else 0.9)), outline=al(col, e * 0.8), width=6)
        d.rectangle((x0 + 30, y0 + 30, x0 + 510, y0 + 500), fill=al((40, 32, 30), e * (0.55 if j else 0.9)))
        # silhueta de lembrança (pessoa)
        cx = x0 + 270
        d.ellipse((cx - 70, y0 + 150, cx + 70, y0 + 290), fill=al(col, e * 0.8))
        d.pieslice((cx - 160, y0 + 300, cx + 160, y0 + 640), 180, 360, fill=al(col, e * 0.8))
MAND = None
def cena_mandela(t, t0):
    """efeito Mandela: o retrato 'falha' como lembrança — fatias deslizam, as cores se separam e ele se divide em duas versões"""
    global MAND
    if MAND is None: MAND = cover(cv2.imread(V3 + 'img/mandela.png'), W, FH, .5, .32)
    z = 1.0 + 0.05 * (t - t0) / 3
    base_ = cv2.warpAffine(MAND, np.float32([[z, 0, -540 * (z - 1)], [0, z, -600 * (z - 1)]]), (W, FH), borderMode=cv2.BORDER_REFLECT)
    # inverso: o retrato surge de uma lembrança quebrada (duas versões, fatias, cores separadas) e assenta nítido em "Mandela"
    tf = T(166) + 0.2                      # assenta nítido logo no começo de "Mandela" e fica na tela
    g = 1 - sm((t - t0) / max(0.4, tf - t0 - 0.2))
    sp = 1 - sm((t - t0 - 0.2) / max(0.4, tf - t0 - 0.2))
    img = base_.astype(np.float32)
    if sp > 0:
        dx = int(70 * sp)
        A = np.roll(base_, -dx, 1).astype(np.float32); B = np.roll(base_, dx, 1).astype(np.float32)
        A[..., 0] *= 1.15; A[..., 2] *= 0.85               # versão fria
        B[..., 2] *= 1.15; B[..., 0] *= 0.8                # versão quente
        img = img * (1 - 0.7 * sp) + (A * 0.5 + B * 0.5) * 0.7 * sp
    if g > 0:
        rng = np.random.default_rng(int(t * 30))
        out = img.copy()
        for _ in range(int(4 + 10 * g)):               # fatias deslizando
            y0 = int(rng.integers(0, FH - 60)); h_ = int(rng.integers(12, 90)); sx = int(rng.integers(-120, 120) * g)
            out[y0:y0 + h_] = np.roll(img[y0:y0 + h_], sx, 1)
        k = int(18 * g)                                 # separação RGB
        out[..., 2] = np.roll(out[..., 2], k, 1); out[..., 0] = np.roll(out[..., 0], -k, 1)
        out[::3] *= 1 - 0.25 * g                        # linhas de tela
        img = out * (1 + 0.25 * g * (rng.random() > 0.6))
    fr = cheia(np.clip(img, 0, 255).astype(np.uint8))
    return credito(fr, 'Ilustração')
def anim_linha(d, im, t):
    t0 = T(192) - 0.2
    pts = [(1990, T(195), 'porta'), (1994, T(198), 'faixa'), (2013, T(203), 'vela')]
    e = eo((t - t0) / 0.4)
    d.line((140, 780, 940, 780), fill=al((120, 108, 96), e), width=6)
    for k, (ano, tt, ic) in enumerate(pts):
        x = 200 + k * 340
        a = eo((t - tt + 0.15) / 0.35)
        d.ellipse((x - 20, 760, x + 20, 800), fill=al(GOLD if a > 0 else (90, 80, 72), max(e, a)))
        if a <= 0: continue
        ctext(d, 820, str(ano), font(FRA, 84), al(GOLD, a), x)
        if ic == 'porta':   # grade aberta: saída da prisão
            d.rectangle((x - 80, 520, x + 80, 720), outline=al(PAPER, a), width=6)
            for j in range(4): d.line((x - 80 + j * 30 - 40 * a, 520, x - 80 + j * 30 - 40 * a, 720), fill=al(PAPER, a), width=6)
        elif ic == 'faixa':  # faixa presidencial
            d.polygon([(x - 90, 540), (x - 50, 540), (x + 90, 720), (x + 50, 720)], fill=al((0, 122, 77), a))
            d.polygon([(x - 70, 540), (x - 58, 540), (x + 78, 720), (x + 66, 720)], fill=al(GOLD, a))
            d.polygon([(x - 50, 540), (x - 40, 540), (x + 90, 712), (x + 82, 720)], fill=al((200, 30, 40), a))
        else:               # vela
            d.rectangle((x - 22, 600, x + 22, 720), fill=al(PAPER, a))
            fl = 1 + 0.12 * math.sin(t * 17); d.ellipse((x - 14, 600 - 60 * fl, x + 14, 596), fill=al(GOLD, a))
def anim_memoria(d, im, t):
    t0 = T(205) - 0.2
    e = eo((t - t0) / 0.4)
    # quebra-cabeça da lembrança com uma peça faltando que é tapada
    for i_ in range(3):
        for j in range(3):
            x, y = 300 + j * 160, 420 + i_ * 160
            miss = (i_, j) == (1, 2)
            if miss:
                f = eo((t - T(211)) / 0.5)
                if f <= 0:
                    d.rectangle((x + 6, y + 6, x + 154, y + 154), outline=al((140, 120, 100), e), width=4); continue
                d.rectangle((x + 6 + 200 * (1 - f), y + 6, x + 154 + 200 * (1 - f), y + 154), fill=al(GOLD, f))
                continue
            d.rectangle((x + 6, y + 6, x + 154, y + 154), fill=al((92 + 10 * ((i_ + j) % 2), 74, 64), e))
    # a gente repete o que ouviu: balões passando de cabeça em cabeça
    if t > T(214) - 0.2:
        e2 = eo((t - T(214) + 0.2) / 0.4)
        for k in range(4):
            cx = 180 + k * 240; cabeca(d, cx - 20, 1130, 0.75, al((70, 56, 48), e2))
        ph = (t - T(214)) / 0.55
        k = int(min(3, max(0, ph))); u = ph - k if ph < 3 else 1
        bx = 180 + k * 240 + 240 * sm(u) * (1 if k < 3 else 0)
        d.rounded_rectangle((bx - 60, 960, bx + 60, 1030), radius=30, fill=al(PAPER, e2)); d.polygon([(bx - 10, 1030), (bx + 10, 1030), (bx - 18, 1056)], fill=al(PAPER, e2))
        for j in range(3): d.ellipse((bx - 34 + j * 26, 988, bx - 20 + j * 26, 1002), fill=al(INK, e2))
def anim_paralela(d, im, t):
    t0 = T(223) - 0.2
    e = eo((t - t0) / 0.4); s = sm((t - T(236)) / 0.7)
    # um mundo vira dois: a mesma cena em duas faixas
    for j in range(2):
        a = e if j == 0 else s
        if a <= 0: continue
        y0 = 330 + 470 * a if j else 330 + 235 * (1 - s)
        d.rounded_rectangle((120, y0, 960, y0 + 400), radius=26, fill=al((24, 18, 20), 0.9 * a), outline=al(GOLD if j else (140, 120, 100), a), width=5)
        # horizonte com o vilão e a mão estendida (silhueta)
        d.rectangle((140, y0 + 300, 940, y0 + 385), fill=al((40, 30, 34), a))
        d.polygon([(560, y0 + 300), (600, y0 + 120), (640, y0 + 110), (690, y0 + 300)], fill=al((10, 8, 8), a))
        d.ellipse((598, y0 + 70, 650, y0 + 122), fill=al((10, 8, 8), a))
        d.line((640, y0 + 170, 760, y0 + 150), fill=al((10, 8, 8), a), width=16)
        if j == 1 and t > T(238) - 0.1:   # no mundo paralelo, o balão existe
            e3 = eo((t - T(238) + 0.1) / 0.35)
            d.rounded_rectangle((330, y0 + 40, 560, y0 + 130), radius=30, fill=al(PAPER, e3)); d.polygon([(520, y0 + 130), (545, y0 + 130), (580, y0 + 160)], fill=al(PAPER, e3))
            ctext(d, y0 + 52, 'LUKE…', font(BAR, 56), al(INK, e3), 445)
def anim_cometa(d, im, t):
    t0 = T(252) - 0.2
    e = eo((t - t0) / 0.4)
    for x, y, r in STARS: d.ellipse((x - r, y - r, x + r, y + r), fill=al(CREAM, e * (0.3 + 0.5 * abs(math.sin(x * 3 + t)))))
    # a Terra embaixo, com a borda azul
    d.ellipse((-500, 1180, 1580, 3100), fill=al((12, 18, 30), e)); d.arc((-500, 1180, 1580, 3100), 200, 340, fill=al((90, 160, 230), e * 0.7), width=8)
    # cometa cruzando
    u = (t - t0) / 3.2; cx, cy = 900 - 520 * u, 420 + 260 * u
    for k in range(40):
        a = (1 - k / 40) * e; r = 26 * (1 - k / 45)
        d.ellipse((cx + k * 13 - r, cy - k * 6.5 - r, cx + k * 13 + r, cy - k * 6.5 + r), fill=al((255, 220, 150), a * 0.5))
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=al((255, 250, 235), e))
def anim_producao(d, im, t):
    t0 = T(285) - 0.2
    e = eo((t - t0) / 0.4)
    # 5 noites: luas acendendo
    n = 5 * sm((t - T(289) + 0.2) / 0.9)
    for k in range(5):
        a = min(1, max(0, n - k)); x = 180 + k * 180
        d.ellipse((x - 55, 380, x + 55, 490), fill=al(PAPER if a > 0 else (70, 62, 56), max(e * 0.5, a)))
        d.ellipse((x - 30, 365, x + 70, 480), fill=al((20, 22, 40), max(e * 0.5, a)))
    # sala da casa
    if t > T(291) - 0.2:
        a = eo((t - T(291) + 0.2) / 0.4)
        d.polygon([(340, 760), (540, 600), (740, 760)], fill=al((150, 70, 50), a)); d.rectangle((380, 760, 700, 960), fill=al((205, 190, 170), a))
        d.rectangle((500, 850, 580, 960), fill=al((90, 60, 40), a)); d.rectangle((410, 800, 470, 860), fill=al(GOLD, a)); d.rectangle((610, 800, 670, 860), fill=al(GOLD, a))
    # dinheiro
    if t > T(296) - 0.1:
        a = eo((t - T(296) + 0.1) / 0.3); v = 50000 * sm((t - T(296)) / 0.9)
        ctext(d, 1020, f"US$ {int(v):,}".replace(',', '.'), font(FRA, 120), al(GOLD, a))
def bilhete(d, x, y, ang, a, col=PAPER):
    c = Image.new('RGBA', (170, 120), (0, 0, 0, 0)); g = ImageDraw.Draw(c)
    g.polygon([(0, 0), (150, 0), (170, 20), (170, 120), (0, 120)], fill=col + (255,)); g.polygon([(150, 0), (150, 20), (170, 20)], fill=(200, 186, 160, 255))
    for j in range(3): g.line((16, 34 + j * 24, 140 - j * 20, 34 + j * 24), fill=(70, 60, 110, 255), width=4)
    c = c.rotate(ang, expand=True, resample=Image.BICUBIC)
    if a < 1: c.putalpha(c.getchannel('A').point(lambda p: int(p * a)))
    return c, (int(x - c.width / 2), int(y - c.height / 2))
_PESS = [(150 + k * 112, 1060 + (k % 2) * 30) for k in range(8)]
def anim_bilhetes(d, im, t):
    t0 = T(300) - 0.2
    e = eo((t - t0) / 0.4)
    # roteiro: aparece e é riscado
    d.rounded_rectangle((380, 360, 700, 760), radius=10, fill=al(PAPER, e * (1 - 0.7 * sm((t - T(305)) / 0.4))))
    ctext(d, 400, 'ROTEIRO', font(BAR, 56), al(INK, e * (1 - 0.7 * sm((t - T(305)) / 0.4))), 540)
    for j in range(8): d.line((420, 490 + j * 30, 660 - (j % 3) * 30, 490 + j * 30), fill=al((120, 110, 100), e * (1 - 0.7 * sm((t - T(305)) / 0.4))), width=5)
    if t > T(303) - 0.1:
        k = sm((t - T(303) + 0.1) / 0.3); d.line((360, 340, 360 + 360 * k, 340 + 440 * k), fill=al(RED, 1), width=14)
    # 8 atores, cada um recebe um bilhete diferente
    for k, (x, y) in enumerate(_PESS):
        cabeca(d, x - 10, y, 0.55, al((80, 64, 56), e))
    for k, (x, y) in enumerate(_PESS):
        tt = T(306) + 0.12 * k; u = eo((t - tt) / 0.45)
        if u <= 0: continue
        bx, by = lerp(540, x, u), lerp(800, y - 150, u)
        c, pos = bilhete(d, bx, by, (k * 37) % 40 - 20, 1, PAPER if k % 2 else (250, 226, 160))
        im.alpha_composite(c, pos)
    # ninguém sabe o do outro: interrogações
    if t > T(311) - 0.1:
        a = eo((t - T(311) + 0.1) / 0.3)
        for k, (x, y) in enumerate(_PESS):
            if k % 2 == 0: ctext(d, y - 300, '?', font(FRA, 70), al(GOLD, a), x)

# ---------------- card e comentário ----------------
_CI = cv2.imread(V3 + 'card/card_crop.png', cv2.IMREAD_UNCHANGED)
CSC = 1380 / _CI.shape[0]; CW, CHh = int(_CI.shape[1] * CSC), 1380
_CR = cv2.resize(_CI, (CW, CHh), interpolation=cv2.INTER_AREA)
def cardpos(px, py): return (W - CW) / 2 + px / 3 * 3 * CSC, 175 + py * CSC
def cena_card(t, t0):
    fr = BGA.copy().astype(np.float32)
    e = eo((t - t0) / 0.6); y0 = 175 + int(120 * (1 - e)); x0 = (W - CW) // 2
    a = _CR[..., 3:4].astype(np.float32) / 255 * e
    fr[y0:y0 + CHh, x0:x0 + CW] = _CR[..., :3].astype(np.float32) * a + fr[y0:y0 + CHh, x0:x0 + CW] * (1 - a)
    fr = fr.astype(np.uint8)
    p = max(0, 1 - abs(t - T(332) - 0.3) / 0.6)   # ??? brilha em "quer saber qual é"
    if p > 0:
        x1, y1 = cardpos(40, 300); x2, y2 = cardpos(360, 440)
        g = np.zeros((H, W), np.float32); cv2.rectangle(g, (int(x1), int(y1)), (int(x2), int(y2)), 1, 6, cv2.LINE_AA)
        g = cv2.GaussianBlur(g, (0, 0), 9) * 3 * p + g * p
        fr = np.clip(fr.astype(np.float32) + np.clip(g, 0, 1)[..., None] * np.array([60, 196, 240], np.float32), 0, 255).astype(np.uint8)
    return fr
# fundo da pergunta: a sala do cinema desfocada e mais escura (padrão fundo_pergunta)
_cb = cv2.GaussianBlur(CINE, (0, 0), 16).astype(np.float32) * 0.75
CINEBLUR = np.clip(_cb, 0, 255).astype(np.uint8)
def cena_coment(t, t0):
    fr = CINEBLUR.copy()
    def dr(d, im):
        e = eo((t - t0) / 0.45); oy = 60 * (1 - e)
        # janela de comentários estilo app
        d.rounded_rectangle((70, 470 + oy, 1010, 1180 + oy), radius=36, fill=al((22, 18, 18), 0.94 * e), outline=al((255, 240, 220), 0.12 * e), width=2)
        ctext(d, 500 + oy, 'Comentários', font(INTB, 40), al(PAPER, e))
        d.line((70, 570 + oy, 1010, 570 + oy), fill=al((255, 240, 220), 0.1 * e), width=2)
        # campo de texto
        d.rounded_rectangle((110, 1060 + oy, 970, 1150 + oy), radius=45, fill=al((40, 34, 34), e), outline=al((255, 240, 220), 0.2 * e), width=2)
        d.ellipse((128, 1072 + oy, 194, 1138 + oy), fill=al(GOLD, e))
        txt = 'Feijão'; n = int(min(len(txt), max(0, (t - T(336) + 0.05) / 0.09)))
        sent = t > T(338) + 0.15
        if n == 0 and not sent: d.text((220, 1084 + oy), 'Adicione um comentário…', font=font(INTR, 34), fill=al((150, 140, 130), e))
        elif not sent:
            d.text((220, 1080 + oy), txt[:n], font=font(INTB, 40), fill=al(PAPER, e))
            if (t * 2) % 1 < 0.6: d.line((222 + font(INTB, 40).getlength(txt[:n]), 1084 + oy, 222 + font(INTB, 40).getlength(txt[:n]), 1128 + oy), fill=al(PAPER, e), width=3)
        if n > 0 and not sent: ctext(d, 1082 + oy, 'Publicar', font(INTB, 34), al((90, 170, 255), e), 880)
        # comentário publicado sobe para a lista
        if sent:
            u = eo((t - T(338) - 0.15) / 0.4)
            y = lerp(1060, 620, u) + oy
            d.ellipse((110, y, 190, y + 80), fill=al(GOLD, u))
            d.text((214, y + 2), 'você', font=font(INTB, 30), fill=al((200, 188, 175), u))
            d.text((214, y + 38), 'Feijão', font=font(INTB, 40), fill=al(PAPER, u))
            # resposta: link no direct
            if t > T(342) - 0.1:
                u2 = eo((t - T(342) + 0.1) / 0.35); y2 = 760 + oy
                d.rounded_rectangle((300, y2, 960, y2 + 150), radius=36, fill=al((60, 46, 120), u2))
                d.ellipse((326, y2 + 30, 416, y2 + 120), fill=al(GOLD, u2))
                d.rounded_rectangle((346, y2 + 64, 386, y2 + 86), radius=11, outline=al(INK, u2), width=5); d.rounded_rectangle((356, y2 + 64, 396, y2 + 86), radius=11, outline=al(INK, u2), width=5)
                d.text((440, y2 + 28), 'Pipoca com Feijão', font=font(INTB, 32), fill=al(PAPER, u2))
                d.text((440, y2 + 74), 'te mandou o link no direct', font=font(INTR, 30), fill=al((215, 205, 240), u2))
        # botão seguir
        if t > T(345) - 0.1:
            u3 = eo((t - T(345) + 0.1) / 0.3); seg = t > T(347) + 0.1
            bx, by = 540, 1310
            cor = (60, 54, 52) if seg else (0, 149, 246)
            d.rounded_rectangle((bx - 200, by - 50, bx + 200, by + 50), radius=16, fill=al(cor, u3))
            ctext(d, by - 26, 'Seguindo' if seg else 'Seguir', font(INTB, 40), al((255, 255, 255), u3), bx)
    fr = pil(fr, dr)
    return fr

# ---------------- tela final ----------------
ec = cv2.VideoCapture(V3 + 'end.mov'); ENDF = []
while True:
    ok, f_ = ec.read()
    if not ok: break
    ENDF.append(f_)

# ---------------- roteiro de cenas ----------------
def at(i, lead=0.18): return T(i) - lead
S = []
def add(t0, kind, **kw): S.append((t0, kind, kw))
add(0, 'gancho')
# sem capa dentro do vídeo: a capa (cinema + título) fica só como capa na hora de publicar (capa_video3.png)
add(G, 'clip', clip='vader_cine', rot='O IMPÉRIO CONTRA-ATACA · 1980', cred='Imagens: O Império Contra-Ataca · Lucasfilm', rate=1.0, fxk=[(0, .5), (25, .52)])
add(at(12), 'clip', clip='vader', ini=0, cred='Imagens: O Império Contra-Ataca · Lucasfilm', rate=0.7, fx=.62)
add(at(18), 'clip', clip='vader', ini=1.5, cred='Imagens: O Império Contra-Ataca · Lucasfilm', rate=0.6, fxk=[(0, .3), (70, .55)])
add(at(35), 'anim', fn=anim_voz)
add(INS - 0.1, 'clip', clip='vader_fala', cred='Imagens e áudio: O Império Contra-Ataca · Lucasfilm', fx=.4)
add(INS + D_INS - 0.1, 'anim', fn=anim_audio)
add(at(74), 'anim', fn=anim_casos)
add(at(81), 'clip', clip='forrest', sync=(1, 0.0), fx=.6, fy=.62, zoom=1.7, rot='FORREST GUMP · 1994', cred='Imagens: Forrest Gump · Paramount Pictures', label='Forrest Gump — o banco e os chocolates')
add(at(104), 'clip', clip='casablanca', sync=(2, 19.0), fx=.6, rot='CASABLANCA · 1942', cred='Imagens: Casablanca · Warner Bros.', label='Casablanca — Ilsa e Sam no piano')
add(at(116), 'anim', fn=anim_apollo)
add(at(136), 'clip', clip='apollo13', sync=(3, 14.0), rot='APOLLO 13 · 1995', cred='Imagens: Apollo 13 · Universal Pictures', label='Apollo 13 — "Houston, we have a problem"')
add(at(146), 'anim', fn=anim_venceu)
add(T(165) - 0.12, 'mandela')   # surge junto com "efeito Mandela"
add(at(169), 'img', img='fiona_monitor', fx=.5, cred='Recriação · imagem ilustrativa')
add(at(183), 'img', img='cela', fx=.45, cred='Recriação · imagem ilustrativa')
add(at(192), 'anim', fn=anim_linha)
add(at(205), 'anim', fn=anim_memoria)
add(at(223), 'anim', fn=anim_paralela)
add(at(244), 'clip', clip='coh_jantar', label='Trailer — o jantar', cred='Imagens: trailer oficial')
add(at(252), 'clip', clip='coh_cometa', cred='Imagens: trailer oficial')
add(at(262), 'clip', clip='coh_amigos', label='Trailer — os oito amigos', cred='Imagens: trailer oficial')
add(at(268), 'clip', clip='coh_luz', label='Trailer — a luz cai', cred='Imagens: trailer oficial')
add(at(276), 'img', img='casas_cometa', fx=.5, cred='Recriação · imagem ilustrativa')
add(at(285), 'anim', fn=anim_producao)
add(at(300), 'anim', fn=anim_bilhetes)
add(at(319), 'clip', clip='coh_susto', label='Trailer — rostos assustados', cred='Imagens: trailer oficial')
add(at(325), 'card')
add(at(335), 'coment')
END_N = TE(359) + 0.6
add(END_N, 'end')
END = END_N + len(ENDF) / FPS
for k_, (t0_, kind_, kw_) in enumerate(S):
    if kw_.get('sync'):
        fi, cs = kw_['sync']; f = FALAS[fi]; kw_['ini'] = round((f['s0'] - cs) - (f['t'] - t0_) * kw_.get('rate', 1.0), 3)
STARTS = [s[0] for s in S]
def cena(j, t):
    t0, kind, kw = S[j]
    if kind == 'gancho': return GF[min(len(GF) - 1, int(t * FPS))].copy()
    if kind == 'cine': return cena_cine(t, t0)
    if kind == 'card': return cena_card(t, t0)
    if kind == 'coment': return cena_coment(t, t0)
    if kind == 'mandela': return cena_mandela(t, t0)
    if kind == 'end': return ENDF[min(len(ENDF) - 1, int((t - t0) * FPS))].copy()
    if kind == 'img':
        fr = cheia(cover(IM[kw['img']], W, FH, kw.get('fx', .5), .45, 1.0 + 0.06 * (t - t0) / 4))
    elif kind == 'clip':
        src = clipf(kw['clip'], t, t0, kw.get('rate', 1.0), kw.get('ini', 0), kw.get('label', ''))
        fx_ = kw.get('fx', .5)
        if kw.get('fxk'):   # enquadramento por plano: [(quadro do trecho, fx)]
            n_ = (t - t0) * 30 * kw.get('rate', 1.0)
            for q_, f_ in kw['fxk']:
                if n_ >= q_: fx_ = f_
        fr = cheia(cover(src, W, FH, fx_, kw.get('fy', .5), kw.get('zoom', 1.0) * (1.04 - 0.04 * min(1, (t - t0) / 4))))
    elif kind == 'anim':
        fr = tela_anim(kw['fn'], t)
    if kw.get('cred'): fr = credito(fr, kw['cred'])
    if kw.get('rot'): fr = rotulo(fr, kw['rot'], t, t0 + 0.15)
    return fr
def frame(t):
    j = max(k for k, s in enumerate(STARTS) if s <= t)
    fr = cena(j, t)
    X = 0.35
    kind = S[j][1]
    if j + 1 < len(S) and t > STARTS[j + 1] - X / 2 and S[j + 1][1] not in ('cine', 'end'):
        a = sm((t - (STARTS[j + 1] - X / 2)) / X); fr = cv2.addWeighted(fr, 1 - a, cena(j + 1, t), a, 0)
    if j >= 1 and t < STARTS[j] + X / 2 and kind not in ('cine', 'end') and S[j - 1][1] != 'gancho':
        a = sm((t - (STARTS[j] - X / 2)) / X); fr = cv2.addWeighted(cena(j - 1, t), 1 - a, fr, a, 0)
    if j == 1 and t < G + 0.3:
        a = sm((t - G) / 0.3); fr = cv2.addWeighted(GF[-1], 1 - a, fr, a, 0)
    if kind in ('gancho', 'end'): return fr
    if kind != 'cine': fr = topo(fr)
    y = 1600 if kind in ('cine', 'card', 'coment') else 1290
    return legenda(fr, t, y)
EV = []
# sem som nas trocas de cena; o whoosh fica só para os bilhetes voando até os atores
EV.append(('whoosh_bilhetes', T(306) - 0.05))
EV += [('glitch', T(165) - 0.12), ('ticks', T(296), 0.9), ('ticks', T(289) - 0.2, 0.9), ('stamp', T(71)), ('pop', T(338) + 0.15), ('pop', T(342)), ('pop', T(347) + 0.1)]
if __name__ == '__main__':
    if os.environ.get('CAPA'):
        fr = cena_cine(G + 2.6, G); cv2.imwrite(V3 + 'capa_video3.png', fr); raise SystemExit
    if os.environ.get('TESTT'):
        for t in map(float, os.environ['TESTT'].split(',')): cv2.imwrite(f'/tmp/v3_{t}.jpg', cv2.resize(frame(t), (270, 480)))
        raise SystemExit
    json.dump({'ev': EV, 'end': END, 'g': G, 'off': OFF, 'falas': sorted([dict(a=f['a'], d=f['d'], raw=f['raw'], s0=f['s0'], t=f['t'], voz=f.get('voz', False)) for f in FALAS], key=lambda f: f['a']), 'cortes': CORTES, 'end_n': END_N, 'cenas': [(s[0], s[1]) for s in S]}, open(V3 + 'eventos3.json', 'w'))
    a_, b_ = int(os.environ.get('F0', 0)), int(os.environ.get('F1', int(END * FPS)))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '1', '-crf', '19', '-pix_fmt', 'yuv420p', V3 + f'motion_{os.environ.get("PART", "0")}.mp4'], stdin=subprocess.PIPE)
    for i in range(a_, b_): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', END)
