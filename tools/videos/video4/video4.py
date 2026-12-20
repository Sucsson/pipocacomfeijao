# Vídeo 4 — O medo está no ouvido (trilha do terror -> Berberian Sound Studio). Compositor quadro a quadro.
# Abertura: Ferris com suspense -> PARA TUDO (congela) -> rebobinar VHS -> mesma cena com comédia -> balanço com terror
# -> cinema -> miolo (Psicose, Tubarão, O Iluminado alegre, Berberian) -> card revelado -> pergunta -> tela final.
# Mídia em /home/claude/v4 (clips/, narr/, anim/, card/). uso: python3 video4.py saida.mp4   (TESTT=t1,t2 para quadros soltos)
import cv2, numpy as np, math, json, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
V4 = '/home/claude/v4/'
FD = '/home/claude/pipocacomfeijao/public/fonts/'
BAR = FD + 'barlow-condensed-latin-800-normal.woff2'; BARB = FD + 'barlow-condensed-latin-700-normal.woff2'
FRA = FD + 'fraunces-latin-opsz-normal.woff2'; INTR = FD + 'inter-latin-400-normal.woff2'; INTB = FD + 'inter-latin-700-normal.woff2'
GOLD = (240, 196, 60); PAPER = (243, 231, 207); RED = (214, 40, 44); INK = (22, 16, 14); CREAM = (244, 234, 214)
_FC = {}
def font(p, s):
    if (p, s) not in _FC: _FC[(p, s)] = ImageFont.truetype(p, s)
    return _FC[(p, s)]
def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def lerp(a, b, k): return a + (b - a) * k
def al(c, a): return tuple(c[:3]) + (int(255 * max(0, min(1, a))),)
def ctext(d, y, s, f, fill, cx=540): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)

# ---------------- tempos da narração ----------------
GW = json.load(open(V4 + 'narr/gancho_words.json')); PW = json.load(open(V4 + 'narr/par1_words.json')); RW = json.load(open(V4 + 'narr/resto_words.json'))
T_G1, G_CUT, T_G2 = 3.0, 10.45, 16.45          # gancho até "outra música." em 3,0 s; "Ele só está atrasado." em 16,45 s
T_P = 18.6                                       # 1º parágrafo do miolo ("A cena é a mesma...")
R0 = 11.0; T_R = 31.4; OFF = T_R - R0            # resto a partir de "E o cinema de terror..."
INS = [(28.03, 2.45, 'psicose'), (44.66, 1.8, 'notas')]   # sem pausa no Iluminado: a música alegre (original nossa) entra baixa em "alegre"   # pausas com áudio original/notas
def sh(r): return r + OFF + sum(d for a, d, _ in INS if r >= a)
def ins_t(k): a, d, _ = INS[k]; return a + OFF + sum(dd for aa, dd, _ in INS if aa < a)
def gt(g): return T_G1 + g if g < G_CUT else T_G2 + (g - G_CUT)

# ---------------- legendas ----------------
FIXR = {'psicose.': 'PSICOSE.', 'herman': 'HERRMANN', 'u': 'O', '15': 'QUINZE', '70.': 'SETENTA.', 'burberry': 'BERBERIAN', 'and': None,
        'pipoca': 'PIPOCA', 'feijão.': 'FEIJÃO,', 'está': 'ESTÁ'}
toks = []
for a, b, w in GW: toks.append([w.strip().upper(), gt(a), gt(b)])
for a, b, w in PW: toks.append([w.strip().upper(), T_P + a, T_P + b])
for i, (a, b, w) in enumerate(RW):
    if a < R0: continue
    k = w.strip().lower()
    if k == 'como' and 25.0 < a < 25.2: continue      # "mesmo assim" (o reconhecedor ouviu um "como" a mais)
    if k == 'and': continue
    if k == 'um' and 102.7 < a < 102.9: w = 'NO'       # "assim no acervo"
    elif k in FIXR and FIXR[k]: w = FIXR[k]
    elif k == 'tá' or (k == 'está' and 104.6 < a < 104.8): w = 'TÁ'
    toks.append([w.strip().upper(), sh(a), sh(b)])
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

# ---------------- peças visuais ----------------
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
    sp(62, 114, "PIPOCA COM FEIJÃO", GOLD + (255,)); s_ = "SESSÃO 004"; w_ = sum(f.getlength(c) + 6 for c in s_) - 6
    sp(1020 - w_, 114, s_, PAPER + (150,))
    fr[:170] = cv2.cvtColor(np.array(Image.alpha_composite(pim, ov).convert('RGB')), cv2.COLOR_RGB2BGR); return fr
def pill(fr, cx, cy, txt, a=1.0, size=34, bg=GOLD, fg=(25, 18, 14)):
    if a <= 0: return fr
    def dr(d, im):
        f = font(BAR, size); sp = 3; tw = sum(f.getlength(c) + sp for c in txt) - sp; w_ = tw + 60; x0 = cx - w_ / 2; y0 = cy - size * 0.88
        d.rounded_rectangle((x0, y0, x0 + w_, y0 + size * 1.82), radius=10, fill=bg + (int(255 * a),))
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
    sh_, sw = src.shape[:2]; ar = w / h
    if sw / sh_ > ar: cw, ch = int(sh_ * ar), sh_
    else: cw, ch = sw, int(sw / ar)
    zoom = max(1.0, zoom); cw, ch = int(cw / zoom), int(ch / zoom)
    x0 = int(min(max(fx * sw - cw / 2, 0), sw - cw)); y0 = int(min(max(fy * sh_ - ch / 2, 0), sh_ - ch))
    return cv2.resize(src[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_AREA if cw > w else cv2.INTER_CUBIC)
FH = 1560
_y = np.arange(FH, dtype=np.float32)[:, None]; _x = np.arange(W, dtype=np.float32)[None, :]
FULLA = (np.clip((FH - _y) / 480, 0, 1) ** 1.4 * (1 - 0.5 * np.clip(1 - _y / 260, 0, 1)) * (1 - 0.45 * (np.abs(_x - 540) / 540) ** 2.5))[..., None].astype(np.float32)
def cheia(img_full):
    fr = np.empty((H, W, 3), np.float32); fr[:] = np.array([14, 11, 12], np.float32)
    fr[:FH] = img_full.astype(np.float32) * FULLA + fr[:FH] * (1 - FULLA)
    return fr.astype(np.uint8)
def grade(img, kind, k=1.0):
    f = img.astype(np.float32)
    if kind == 'frio':      # suspense/terror: dessatura, azula, escurece
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
        f = f * (1 - 0.6 * k) + g * 0.6 * k; f = f * np.array([1 + .16 * k, 1, 1 - .12 * k], np.float32) * (1 - .22 * k)
    elif kind == 'quente':  # comédia: mais saturado e quente
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
        f = g + (f - g) * (1 + .35 * k); f = f * np.array([1 - .08 * k, 1 + .02 * k, 1 + .12 * k], np.float32) * (1 + .05 * k)
    return np.clip(f, 0, 255).astype(np.uint8)

# ---------------- trechos ----------------
CL = {}
def clip(nome):
    if nome not in CL:
        c = cv2.VideoCapture(V4 + f'clips/{nome}.mp4'); out = []
        while True:
            ok, f_ = c.read()
            if not ok: break
            out.append(cv2.imencode('.jpg', f_, [cv2.IMWRITE_JPEG_QUALITY, 94])[1])
        CL[nome] = out
    return CL[nome]
def clipf(nome, tl, rate=1.0):
    fr_ = clip(nome); n = int(min(len(fr_) - 1, max(0, tl * 30 * rate))); return cv2.imdecode(fr_[n], cv2.IMREAD_COLOR)
def nframes(nome): return len(clip(nome))

# ---------------- fundo das animações ----------------
BGA = cv2.imread('/home/claude/pipocacomfeijao/tools/videos/assets/fundo_quente_animacoes.png')
def tela_anim(draw, t):
    pim = Image.fromarray(cv2.cvtColor(BGA, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0))
    draw(ImageDraw.Draw(ov), ov, t); pim = Image.alpha_composite(pim, ov)
    return cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR)
def R(r): return sh(r)            # tempo do vídeo de uma marca da narração "resto"

# ---- 1. a pauta fica vazia (Hitchcock queria a cena sem música) ----
NOTAS = [(170 + k * 95, 640 + ((k * 37) % 5) * 26 - 52) for k in range(9)]
def pauta(d, y0, a, gap=52):
    for i in range(5): d.line((90, y0 + i * gap, 990, y0 + i * gap), fill=al(PAPER, a * .8), width=4)
def nota(d, x, y, a, col=GOLD, s=1.0):
    d.ellipse((x - 26 * s, y - 19 * s, x + 26 * s, y + 19 * s), fill=al(col, a))
    d.line((x + 22 * s, y, x + 22 * s, y - 120 * s), fill=al(col, a), width=int(7 * s))
def anim_pauta(d, im, t):
    t0 = R(16.4); e = eo((t - t0) / 0.4)
    pauta(d, 560, e)
    for k, (x, y) in enumerate(NOTAS):     # as notas caem da pauta uma a uma até sobrar só a pauta vazia
        tk = R(17.3) + k * 0.16
        u = max(0, (t - tk) / 0.6)
        yy = y + 900 * u * u; a = e * (1 - min(1, u * 1.3))
        if a > 0: nota(d, x, yy, a)
    # silêncio: alto-falante cortado
    if t > R(18.3):
        u = eo((t - R(18.3)) / 0.35)
        cx, cy = 540, 1060
        d.polygon([(cx - 70, cy - 30), (cx - 30, cy - 30), (cx + 20, cy - 75), (cx + 20, cy + 75), (cx - 30, cy + 30), (cx - 70, cy + 30)], fill=al(CREAM, u))
        d.line((cx + 50, cy - 50, cx + 140, cy + 50), fill=al(RED, u), width=14); d.line((cx + 50, cy + 50, cx + 140, cy - 50), fill=al(RED, u), width=14)

# ---- 2. violinos gritando (Bernard Herrmann) ----
def anim_violinos(d, im, t):
    t0 = R(22.6); e = eo((t - t0) / 0.4)
    xs = [380, 470, 560, 650]
    hit = 0.0
    stabs = [R(26.0) + k * 0.24 for k in range(8)] + [R(27.2) + k * 0.12 for k in range(7)]
    for s in stabs:
        if 0 <= t - s < 0.22: hit = max(hit, 1 - (t - s) / 0.22)
    for i, x in enumerate(xs):          # cordas vibrando (mais forte nas facadas)
        amp = (2 + 26 * hit) * e
        pts = [(x + amp * math.sin(yy * 0.05 + t * 60 + i) * math.sin(math.pi * (yy - 330) / 1000), yy) for yy in range(330, 1331, 20)]
        d.line(pts, fill=al(PAPER, e * .85), width=5 + i)
    # o arco corta as cordas a cada facada
    for s in stabs:
        u = (t - s) / 0.22
        if 0 <= u < 1:
            y = 620 + 260 * math.sin(s * 7)
            x0 = lerp(160, 920, eo(u)); a = 1 - u
            d.line((x0 - 260, y + 80, x0 + 60, y - 40), fill=al(RED, a), width=16)
            d.line((x0 - 260, y + 96, x0 + 60, y - 24), fill=al((255, 240, 225), a * .6), width=3)
    # pauta aguda: notas escritas lá no alto
    if t > R(23.9):
        for k in range(10):
            tk = R(24.0) + k * 0.13
            if t > tk:
                a = eo((t - tk) / 0.15) * e
                nota(d, 180 + k * 76, 260 - (k % 3) * 18, a, RED if k % 2 else GOLD, 0.6)
    if hit > 0:
        im.paste(Image.new('RGBA', im.size, (214, 40, 44, int(45 * hit))), (0, 0), Image.new('L', im.size, int(255 * .25 * hit)))

# ---- 3. quinze anos depois ----
def anim_anos(d, im, t):
    t0 = R(35.95); e = eo((t - t0) / 0.35)
    u = sm((t - R(36.1)) / 0.9); ano = int(round(1960 + 15 * u))
    d.line((140, 1080, 940, 1080), fill=al(PAPER, e * .5), width=5)
    for k in range(16):
        x = 140 + k * 800 / 15; on = k <= (ano - 1960)
        r = 9 if k in (0, 15) else 5
        d.ellipse((x - r, 1080 - r, x + r, 1080 + r), fill=al(GOLD if on else (110, 100, 90), e))
    xm = 140 + 800 * u
    d.polygon([(xm - 16, 1040), (xm + 16, 1040), (xm, 1062)], fill=al(GOLD, e))
    ctext(d, 760, str(ano), font(FRA, 230), al(GOLD, e))

# ---- 4. a piada: duas teclas ----
def anim_piada(d, im, t):
    t0 = R(47.45); e = eo((t - t0) / 0.3)
    x0, y0, kw = 100, 820, 110
    pres = [(R(47.5) + k * 0.28) for k in range(4)]
    for k in range(8):
        down = any(0 <= t - p < 0.18 and (j % 2) == (k - 2) for j, p in enumerate(pres)) if k in (2, 3) else False
        yy = y0 + (14 if down else 0)
        d.rounded_rectangle((x0 + k * kw, yy, x0 + k * kw + kw - 8, yy + 520), radius=10, fill=al((246, 238, 224) if not down else GOLD, e))
    for k in (0, 1, 3, 4, 5):
        xb = x0 + (k + 1) * kw - 4 - 33
        d.rounded_rectangle((xb, y0, xb + 66, y0 + 320), radius=8, fill=al((20, 16, 16), e))
    if t > R(48.2):     # "ha ha" sobe das teclas
        for j in range(3):
            u = eo((t - R(48.2) - j * 0.15) / 0.5)
            if u > 0: ctext(d, 700 - 160 * u - j * 70, 'HA', font(BAR, 90 + j * 20), al(GOLD, u * (1 - .2 * j)), 360 + j * 180)

# ---- 5. metade do sucesso ----
def anim_metade(d, im, t):
    t0 = R(49.25); e = eo((t - t0) / 0.4)
    cx, cy, r = 540, 760, 300
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=al(PAPER, e * .7), width=8)
    u = sm((t - R(50.5)) / 1.2)
    if u > 0:
        d.pieslice((cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), -90, -90 + 180 * u, fill=al(GOLD, e))
    # nota musical no lado da música e claquete no lado do filme
    nota(d, cx + 130, cy + 60, e * min(1, u * 2), INK, 1.3)
    bx, by = cx - 230, cy - 10
    d.rectangle((bx, by, bx + 160, by + 110), fill=al(PAPER, e * .85))
    d.polygon([(bx, by - 6), (bx + 160, by - 30), (bx + 155, by - 62), (bx - 5, by - 38)], fill=al(PAPER, e * .85))
    for j in range(4):
        d.polygon([(bx + 8 + j * 40, by - 40 - j * 6), (bx + 28 + j * 40, by - 43 - j * 6), (bx + 34 + j * 40, by - 12 - j * 6), (bx + 14 + j * 40, by - 9 - j * 6)], fill=al(INK, e))
        d.rectangle((bx + j * 40, by, bx + 20 + j * 40, by + 22), fill=al(INK, e))
    ctext(d, cy + r + 40, f'{int(round(50 * u))}%', font(FRA, 150), al(GOLD, e))

# ---- 6. a ilha de edição (2005): a trilha é trocada ----
_TH = None
def thumbs():
    global _TH
    if _TH is None:
        _TH = []
        for nm, q in (('s_axe', 0.3), ('s_elev', 0.5), ('s_trike', 0.5), ('s_jack', 0.5)):
            f_ = clipf(nm, q); f_ = cover(f_, 200, 130, .5, .5)
            _TH.append(Image.fromarray(cv2.cvtColor(f_, cv2.COLOR_BGR2RGB)))
    return _TH
def anim_edicao(d, im, t):
    t0 = R(55.8); e = eo((t - t0) / 0.4)
    d.rounded_rectangle((60, 430, 1020, 1200), radius=28, fill=al((20, 16, 16), .9 * e), outline=al(PAPER, .15 * e), width=2)
    ctext(d, 460, '2005', font(FRA, 90), al(GOLD, e))
    th = thumbs()
    for k, img in enumerate(th):
        u = eo((t - R(56.5) - k * 0.25) / 0.35)
        if u > 0:
            x = 110 + k * 218; y = 640 + 40 * (1 - u)
            if e > .5: im.paste(img, (int(x), int(y)))
    d.text((84, 600), 'V1', font=font(BAR, 34), fill=al(PAPER, e * .6)); d.text((84, 880), 'A1', font=font(BAR, 34), fill=al(PAPER, e * .6))
    sw = sm((t - R(60.0)) / 0.7)        # "trocou a trilha": a onda de terror sai, a alegre entra
    for k in range(80):
        x = 110 + k * 10.8
        h1 = 70 * abs(math.sin(k * 1.7)) * (0.4 + 0.6 * abs(math.sin(k * 0.31)))
        h2 = 42 * (0.5 + 0.5 * math.sin(k * 0.6 + t * 8)) + 10
        if sw < 1: d.line((x, 940 - h1 + 300 * sw, x, 940 + h1 + 300 * sw), fill=al(RED, e * (1 - sw)), width=6)
        if sw > 0: d.line((x, 940 - h2 - 300 * (1 - sw), x, 940 + h2 - 300 * (1 - sw)), fill=al(GOLD, e * sw), width=6)
    px = 110 + 860 * min(1, (t - t0) / (R(61.77) - t0))
    d.line((px, 620, px, 1040), fill=al(CREAM, e), width=4); d.polygon([(px - 14, 610), (px + 14, 610), (px, 630)], fill=al(CREAM, e))

# ---- 7. troféu em Nova York ----
SKY = [(0, 120), (60, 200), (110, 150), (150, 330), (190, 230), (240, 420), (270, 260), (320, 180), (360, 300), (400, 210), (450, 380), (490, 250), (540, 470), (580, 280), (620, 200), (680, 350), (720, 230), (770, 160), (820, 300), (870, 190), (930, 260), (980, 150), (1080, 120)]
def anim_trofeu(d, im, t):
    t0 = R(65.85); e = eo((t - t0) / 0.4)
    for k in range(len(SKY) - 1):
        x0, h0 = SKY[k]; x1 = SKY[k + 1][0]
        d.rectangle((x0, 1250 - h0 * e, x1, 1250), fill=al((40, 30, 34), e))
        for j in range(int(h0 / 40)):
            if (k * 7 + j * 3) % 4 == 0: d.rectangle((x0 + 12, 1250 - h0 * e + 20 + j * 38, x0 + 20, 1250 - h0 * e + 30 + j * 38), fill=al(GOLD, e * .6))
    u = eo((t - R(66.3)) / 0.6); cy = lerp(1300, 760, u)
    if u > 0:
        cx = 540; s = 1.4
        d.pieslice((cx - 120 * s, cy - 150 * s, cx + 120 * s, cy + 90 * s), 0, 180, fill=al(GOLD, u))
        d.rectangle((cx - 120 * s, cy - 150 * s, cx + 120 * s, cy - 30 * s), fill=al(GOLD, u))
        d.arc((cx - 180 * s, cy - 130 * s, cx - 80 * s, cy - 10 * s), 90, 270, fill=al(GOLD, u), width=14)
        d.arc((cx + 80 * s, cy - 130 * s, cx + 180 * s, cy - 10 * s), 270, 90, fill=al(GOLD, u), width=14)
        d.rectangle((cx - 20 * s, cy + 85 * s, cx + 20 * s, cy + 150 * s), fill=al(GOLD, u))
        d.rounded_rectangle((cx - 90 * s, cy + 150 * s, cx + 90 * s, cy + 190 * s), radius=8, fill=al((150, 110, 40), u))
        rng = np.random.default_rng(5)
        for k in range(40):
            ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(200, 520); tt = t - R(66.8)
            if tt > 0:
                x = cx + math.cos(ang) * sp * tt; y = cy - 100 + math.sin(ang) * sp * tt + 400 * tt * tt
                c = [GOLD, RED, CREAM][k % 3]; d.rectangle((x, y, x + 12, y + 18), fill=al(c, max(0, 1 - tt / 1.4)))

# ---- 8. o monstro está no ouvido ----
EAR_O = [(-10, -230), (60, -235), (125, -205), (165, -150), (175, -80), (160, -15), (125, 45), (95, 95), (85, 150), (60, 205), (15, 235), (-30, 225), (-55, 190), (-58, 150)]
EAR_I = [(-20, -175), (45, -180), (100, -145), (118, -85), (105, -25), (70, 20), (40, 45)]
EAR_T = [(-70, 20), (-48, -10), (-40, 30), (-55, 60)]
def anim_ouvido(d, im, t):
    t0 = R(70.55); e = eo((t - t0) / 0.5)
    cx, cy, s_ = 560, 780, 1.55
    P = lambda L: [(cx + x * s_, cy + y * s_) for x, y in L]
    o = P(EAR_O); n = max(2, int(len(o) * min(1, (t - t0) / 0.8)))
    d.line(o[:n], fill=al(PAPER, e), width=18, joint='curve')
    if t > t0 + 0.5:
        u = eo((t - t0 - 0.5) / 0.4); d.line(P(EAR_I), fill=al(PAPER, u * .8), width=12, joint='curve'); d.line(P(EAR_T), fill=al(PAPER, u * .8), width=12, joint='curve')
    # ondas entrando
    for k in range(4):
        r = 80 + ((t - t0) * 160 + k * 70) % 280
        a = max(0, 1 - r / 340) * e
        d.arc((cx - 620 - r, cy - r, cx - 620 + r, cy + r), -40, 40, fill=al(RED, a), width=10)
    # e lá dentro do ouvido, dois olhos
    if t > R(74.0):
        u = eo((t - R(74.0)) / 0.3); bl = 1.0 if (t - R(74.0)) % 1.6 > 0.12 else 0.15
        for dx in (-26, 26):
            x = cx + 20 * s_ + dx; y = cy - 40 * s_
            d.ellipse((x - 15, y - 11 * bl, x + 15, y + 11 * bl), fill=al(GOLD, u))

# ---------------- notas do Tubarão (pré-renderizada) ----------------
NOT = None
def notasf(tl):
    global NOT
    if NOT is None: NOT = [f for f in clip_raw(V4 + 'anim/notas7.mp4')]
    return cv2.imdecode(NOT[min(len(NOT) - 1, int(tl * 30))], cv2.IMREAD_COLOR)
def clip_raw(p):
    c = cv2.VideoCapture(p); out = []
    while True:
        ok, f_ = c.read()
        if not ok: break
        out.append(cv2.imencode('.jpg', f_, [cv2.IMWRITE_JPEG_QUALITY, 94])[1])
    return out

# ---------------- cinema (sala desenhada provisória: trocar pela do vídeo 3 quando chegar) ----------------
CINE_P = '/home/claude/pipocacomfeijao/tools/videos/assets/sala_cinema_base.png'   # sala do vídeo 3, sem textos e com a tela vazia
def _cine_draw():
    if os.path.exists(CINE_P): return cv2.imread(CINE_P)
    im = Image.new('RGB', (W, H), (12, 8, 9)); d = ImageDraw.Draw(im)
    for y in range(H): d.line((0, y, W, y), fill=(int(14 + 20 * (1 - abs(y - 700) / 1200)), 8, 10))
    d.polygon([(140, 360), (940, 360), (980, 1000), (100, 1000)], fill=(30, 26, 28))
    for row in range(5):
        y = 1160 + row * 150
        for k in range(9):
            x = -60 + k * 140 + (row % 2) * 70
            d.rounded_rectangle((x, y, x + 120, y + 200), radius=40, fill=(36 - row * 4, 14, 16))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
CINE = _cine_draw()
Q = np.float32([(279, 398), (1012, 316), (1028, 1000), (279, 1000)])
QM = np.zeros((H, W), np.float32); cv2.fillConvexPoly(QM, Q.astype(np.int32), 1.0); QM = cv2.GaussianBlur(QM, (0, 0), 3)[..., None]
def cab(d, y=116):
    f = font(BARB, 34); s_ = "SESSÃO 004   ·   PIPOCA COM FEIJÃO"; sp = 8; tw = sum(f.getlength(c) + sp for c in s_) - sp; x = (W - tw) / 2
    for c in s_: d.text((x, y), c, font=f, fill=(226, 206, 170, 255)); x += f.getlength(c) + sp
def cena_cine(t, t0):
    fr = CINE.astype(np.float32)
    src = clipf('s_elev', (t - t0) * 0.35)
    a = sm((t - t0 - 0.3) / 0.6)
    if a > 0:
        sh_, sw = src.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (sw, 0), (sw, sh_), (0, sh_)]), Q)
        wv = cv2.warpPerspective(src, M, (W, H)).astype(np.float32) * (0.85 + 0.06 * math.sin(t * 23))
        fr = fr * (1 - QM * a) + wv * QM * a
    fr = fr.astype(np.uint8)
    t1 = t0 + 0.9
    def dr(d, im):
        cab(d)
        e = eo((t - t1) / 0.45)
        if e <= 0: return
        f = font(FRA, 52); s = 'O que dá medo no cinema'
        d.text((540 - d.textlength(s, font=f) / 2 + 3, 1048 + 3 + 20 * (1 - e)), s, font=f, fill=(0, 0, 0, int(200 * e)))
        d.text((540 - d.textlength(s, font=f) / 2, 1048 + 20 * (1 - e)), s, font=f, fill=al(PAPER, e))
        e2 = eo((t - t1 - 0.35) / 0.4)
        if e2 > 0:
            f2 = font(FRA, 74); s2 = 'Não é a Imagem'; w2 = d.textlength(s2, font=f2)
            d.rectangle((540 - w2 / 2 - 26, 1130, 540 + w2 / 2 + 26, 1224), fill=al((178, 30, 36), e2))
            d.text((540 - w2 / 2, 1134), s2, font=f2, fill=al((255, 238, 225), e2))
    fr = pil(fr, dr)
    if t > t0 + 0.5: fr = pill(fr, 540, 222, 'VOCÊ JÁ REPAROU?', a=eo((t - t0 - 0.5) / 0.3), size=30)
    return fr

# ---------------- abertura ----------------
def vhs(fr, k, t):
    """efeito de fita rebobinando: linhas, desalinhamento de cor, faixa de ruído e ◀◀"""
    f = fr.copy()
    b, g, r = cv2.split(f); s = int(8 + 10 * k)
    r = np.roll(r, s, 1); b = np.roll(b, -s, 1); f = cv2.merge([b, g, r])
    rng = np.random.default_rng(int(t * 1000))
    for _ in range(6):
        y = rng.integers(0, H - 40); h_ = rng.integers(6, 30); dx = rng.integers(-60, 60)
        f[y:y + h_] = np.roll(f[y:y + h_], dx, 1)
    yb = int((t * 900) % H); f[yb:yb + 70] = np.clip(f[yb:yb + 70].astype(np.int16) + rng.integers(-60, 90, (min(70, H - yb), W, 1)), 0, 255).astype(np.uint8)
    f[::4] = (f[::4] * 0.8).astype(np.uint8)
    def dr(d, im):
        d.polygon([(130, 300), (180, 270), (180, 330)], fill=(255, 255, 255, 230)); d.polygon([(180, 300), (230, 270), (230, 330)], fill=(255, 255, 255, 230))
        d.text((250, 268), 'REW', font=font(BAR, 58), fill=(255, 255, 255, 230))
    return pil(f, dr)
T_FREEZE, T_REW, T_COM, T_SPLIT, T_BAL, T_CINE = 3.0, 13.4, 14.9, 19.1, 22.2, 28.9
def corrida(tl, rate2=1.0):
    """a mesma sequência de correria: quintais (f_run2, devagar) e o salto da cerca (f_run1)"""
    return clipf('f_run2', 1.0 + tl * 0.67) if tl < 2.4 else clipf('f_run1', 1.5 + (tl - 2.4) * rate2)
def abertura(t):
    if t < T_FREEZE:
        return cheia(cover(grade(corrida(t), 'frio', .5), W, FH, .5, .45, 1.07 - .02 * t))
    if t < T_REW:
        u = (t - T_FREEZE) / (T_REW - T_FREEZE)
        f = grade(corrida(T_FREEZE), 'frio', .5 + .4 * min(1, u * 3))
        fr = cheia(cover(f, W, FH, .5, .3, 1.0 + 0.1 * sm(u)))
        if t < T_FREEZE + 0.12: fr = cv2.addWeighted(fr, 0.4, np.full_like(fr, 255), 0.6, 0)
        return fr
    if t < T_COM:
        u = (t - T_REW) / (T_COM - T_REW)
        f = corrida(T_FREEZE * (1 - u) ** 1.2)
        return vhs(cheia(cover(f, W, FH, .5, .45, 1.04)), 1 - abs(2 * u - 1), t)
    if t < T_SPLIT:
        f = corrida(t - T_COM, 1.0)
        return cheia(cover(grade(f, 'quente', 1), W, FH, .5, .45, 1.03))
    if t < T_BAL:   # a mesma cena, em cima com o som do medo, embaixo com o da comédia
        tl = 1.5 + (t - T_SPLIT) * 0.55; f = clipf('f_run1', tl)
        hh = 690; fr = np.empty((H, W, 3), np.uint8); fr[:] = (14, 11, 12)
        fr[170:170 + hh] = cover(grade(f, 'frio', 1), W, hh, .5, .5); fr[170 + hh + 8:170 + 2 * hh + 8] = cover(grade(f, 'quente', 1), W, hh, .5, .5)
        fr[170 + hh:170 + hh + 8] = GOLD[::-1]
        return fr
    tl = t - T_BAL; k = min(1, tl / 5)
    f = clipf('balanco', tl, 0.88)
    return cheia(cover(grade(f, 'frio', .3 + .5 * k), W, FH, .5, .5, 1.0 + 0.06 * tl / 6.6))

# ---------------- card, pergunta, tela final ----------------
_CI = cv2.imread(V4 + 'card/card_berberian.png', cv2.IMREAD_UNCHANGED)
CHh = 1380; CW = int(round(CHh * _CI.shape[1] / _CI.shape[0]))   # mesmo enquadramento do card do vídeo 3 (≈958 × 1380, topo em y=175)
_CR = cv2.resize(_CI, (CW, CHh), interpolation=cv2.INTER_AREA)
def cena_card(t, t0):
    fr = BGA.copy().astype(np.float32)
    e = eo((t - t0) / 0.6); y0 = 175 + int(120 * (1 - e)); x0 = (W - CW) // 2
    a = _CR[..., 3:4].astype(np.float32) / 255 * e
    fr[y0:y0 + CHh, x0:x0 + CW] = _CR[..., :3].astype(np.float32) * a + fr[y0:y0 + CHh, x0:x0 + CW] * (1 - a)
    return fr.astype(np.uint8)
CINEBLUR = cv2.imread('/home/claude/pipocacomfeijao/tools/videos/assets/fundo_pergunta_cinema.png')   # o mesmo fundo da pergunta do vídeo 3 (sala desfocada)
def fw(p, s, w):
    f = ImageFont.truetype(p, s)
    try: f.set_variation_by_axes([min(144, s), w])
    except Exception: pass
    return f
PERG = [['Qual', 'trilha', 'de', 'terror'], ['você', 'não', 'consegue'], ['ouvir', 'sem', 'olhar'], ['pra', 'trás?']]
PERG_HL = {'trilha', 'de', 'terror'}
def perg_tempos(): return [sh(a) for a, b, w in RW if 105.4 < a < 109.0]
def cena_perg(t, t0):
    """pergunta no padrão do vídeo 2: palavras entrando uma a uma com a narração, o principal em amarelo, botões de resposta"""
    fr = CINEBLUR.copy(); ts = perg_tempos()
    def dr(d, im):
        f = fw(FRA, 82, 700); y = 330; k = 0
        for ln in PERG:
            x = 540 - d.textlength(' '.join(ln), font=f) / 2
            for w_ in ln:
                a = min(1, max(0, (t - ts[k] + 0.06) / 0.16)); col = GOLD if w_ in PERG_HL and k < 4 else PAPER
                if a > 0:
                    d.text((x + 3, y + 4 + int(16 * (1 - a))), w_, font=f, fill=(0, 0, 0, int(160 * a)))
                    d.text((x, y + int(16 * (1 - a))), w_, font=f, fill=col + (int(255 * a),))
                x += d.textlength(w_ + ' ', font=f); k += 1
            y += 104
        tb = ts[-1] + 0.35
        for j, (txt, bg, fg) in enumerate([("PSICOSE", (190, 30, 40), (255, 245, 235)), ("TUBARÃO", (243, 236, 226), INK), ("O ILUMINADO", GOLD, INK)]):
            a = eo((t - tb - 0.18 * j) / 0.3)
            if a <= 0: continue
            sc = 0.8 + 0.2 * a; bw, bh = int(560 * sc), int(108 * sc); cx = 540; cy = 860 + j * 138
            d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), radius=bh // 2, fill=bg + (255,))
            ctext(d, cy - int(36 * sc), txt, font(BAR, int(64 * sc)), fg + (255,), cx)
        if t > tb + 0.6: ctext(d, 1275, "responde aqui nos comentários ↓", font(INTR, 34), (200, 190, 175, 255))
    return pil(fr, dr)
END_P = '/home/claude/pipocacomfeijao/tools/videos/assets/tela_final_clique.mp4'   # tela final do site com o clique (igual em todos os vídeos)
ENDF = None
def tela_final(tl):
    global ENDF
    if ENDF is None:
        ENDF = clip_raw(END_P) if os.path.exists(END_P) else []
    if ENDF: return cv2.imdecode(ENDF[min(len(ENDF) - 1, int(tl * 30))], cv2.IMREAD_COLOR)
    fr = np.empty((H, W, 3), np.uint8); fr[:] = (20, 14, 16)
    def dr(d, im):
        ctext(d, 760, 'PIPOCA COM FEIJÃO', font(BAR, 90), al(GOLD, 1))
        ctext(d, 880, 'tela final do site (provisória)', font(INTR, 34), al(PAPER, .6))
        d.rounded_rectangle((170, 1040, 910, 1150), radius=55, outline=al(PAPER, 1), width=4)
        ctext(d, 1072, 'DESCUBRA SUA PRÓXIMA HISTÓRIA', font(BAR, 44), al(PAPER, 1))
    return pil(fr, dr)

# ---------------- roteiro de cenas ----------------
S = []
def add(t0, kind, **kw): S.append((t0, kind, kw))
add(0, 'abertura')
add(T_CINE, 'cine')
CPS = 'Imagens: Psicose · Universal Pictures'; CJ = 'Imagens: Tubarão · Universal Pictures'; CS = 'Imagens: O Iluminado · Warner Bros.'
CH_ = 'Imagens: trailer "Shining" (2005) · Robert Ryang'; CB = 'Imagens: trailer oficial · IFC Films'
add(R(13.9), 'clip', clip='p_head', rate=.54, fx=.32, fy=.4, cred=CPS, rot='1960')
add(R(16.4), 'anim', fn=anim_pauta)
add(R(19.5), 'clip', clip='p_water', fx=.36, fy=.28, zoom=1.3, cred=CPS)
add(R(20.55), 'clip', clip='p_scream', fx=.5, cred=CPS)
add(R(21.05), 'clip', clip='p_cortina', rate=.78, fx=.5, cred=CPS)
add(R(22.6), 'anim', fn=anim_violinos)
add(ins_t(0), 'clip', clip='p_knife', fx=.42, cred='Imagens e áudio: Psicose · Universal Pictures')
add(R(28.03), 'clip', clip='p_shadow', fx=.3, cred=CPS)
add(R(32.4), 'clip', clip='p_knife2', fx=.5, cred=CPS)
add(R(33.85), 'clip', clip='melao', rate=1.14, cred='Imagem ilustrativa · Pexels')
add(R(35.95), 'anim', fn=anim_anos)
add(R(37.35), 'clip', clip='j_shark', fx=.45, cred=CJ, rot='TUBARÃO · 1975')
add(R(40.3), 'clip', clip='j_boat', rate=1.1, fx=.5, cred=CJ)
add(R(42.4), 'notas')
add(R(47.45), 'anim', fn=anim_piada)
add(R(49.25), 'anim', fn=anim_metade)
add(R(53.85), 'clip', clip='s_jack', rate=.44, fx=.5, cred=CS, rot='O ILUMINADO · 1980')
add(R(55.8), 'anim', fn=anim_edicao)
add(R(61.77), 'clip', clip='h_lap', fx=.45, cred=CH_, rot='MONTAGEM DE ROBERT RYANG')
add(R(65.85), 'anim', fn=anim_trofeu)
add(R(68.4), 'split')
add(R(70.55), 'anim', fn=anim_ouvido)
add(R(75.45), 'clip', clip='b_walk', rate=.55, fx=.5, cred=CB)
add(R(77.55), 'clip', clip='b_studio', rate=.95, fx=.4, cred=CB)
add(R(78.75), 'clip', clip='b_meet', fx=.45, cred=CB)
add(R(80.35), 'clip', clip='b_toby', rate=.63, fx=.35, cred=CB, rot='TOBY JONES')
add(R(82.4), 'clip', clip='b_men', rate=.53, fx=.5, cred=CB)
add(R(85.6), 'clip', clip='b_mic', rate=.5, fx=.4, cred=CB)
add(R(88.6), 'clip', clip='b_melancia', rate=.46, fx=.5, cred=CB)
add(R(90.55), 'clip', clip='b_repolho', rate=.9, fx=.4, cred=CB)
add(R(92.0), 'clip', clip='b_mush', rate=.42, fx=.5, cred=CB)
add(R(93.9), 'clip', clip='b_cards', rate=.41, fx=.5, cred=CB)
add(R(97.4), 'clip', clip='b_vu', fx=.5, cred=CB)
add(R(98.0), 'clip', clip='b_listen', fx=.55, cred=CB)
add(R(99.05), 'clip', clip='b_eye', rate=.49, fx=.5, cred=CB)
add(R(101.2), 'card')
add(R(105.4), 'perg')
END_N = R(113.95) + 0.5
add(END_N, 'end')
END = END_N + 3.45
STARTS = [s[0] for s in S]
def cena(j, t):
    t0, kind, kw = S[j]
    if kind == 'abertura': return abertura(t)
    if kind == 'cine': return cena_cine(t, t0)
    if kind == 'card': return cena_card(t, t0)
    if kind == 'perg': return cena_perg(t, t0)
    if kind == 'end': return tela_final(t - t0)
    if kind == 'notas': return notasf(t - t0)
    if kind == 'split':
        tl = t - t0; hh = 690; fr = np.empty((H, W, 3), np.uint8); fr[:] = (14, 11, 12)
        fr[170:170 + hh] = cover(clipf('s_trike', tl, .6), W, hh, .55, .5); fr[170 + hh + 8:170 + 2 * hh + 8] = cover(clipf('h_trike', tl, .9), W, hh, .45, .55)
        fr[170 + hh:170 + hh + 8] = GOLD[::-1]
        return credito(fr, 'Imagens: O Iluminado · Warner Bros. / trailer de Robert Ryang', 1556)
    if kind == 'clip':
        src = clipf(kw['clip'], t - t0, kw.get('rate', 1.0))
        fr = cheia(cover(src, W, FH, kw.get('fx', .5), kw.get('fy', .5), kw.get('zoom', 1.0) * (1.04 - 0.04 * min(1, (t - t0) / 4))))
    elif kind == 'anim':
        fr = tela_anim(kw['fn'], t)
    if kw.get('cred'): fr = credito(fr, kw['cred'])
    if kw.get('rot'): fr = rotulo(fr, kw['rot'], t, t0 + 0.15, cy=250)
    return fr
NOFADE = ('cine', 'end', 'notas')
def frame(t):
    j = max(k for k, s in enumerate(STARTS) if s <= t)
    fr = cena(j, t)
    X = 0.3; kind = S[j][1]
    if j + 1 < len(S) and t > STARTS[j + 1] - X / 2 and S[j + 1][1] not in NOFADE and kind != 'abertura':
        a = sm((t - (STARTS[j + 1] - X / 2)) / X); fr = cv2.addWeighted(fr, 1 - a, cena(j + 1, t), a, 0)
    if j >= 1 and t < STARTS[j] + X / 2 and kind not in NOFADE and S[j - 1][1] != 'abertura':
        a = sm((t - (STARTS[j] - X / 2)) / X); fr = cv2.addWeighted(cena(j - 1, t), 1 - a, fr, a, 0)
    if kind == 'cine' and t < T_CINE + 0.25:      # entra a sala do cinema (com o picote)
        a = sm((t - T_CINE) / 0.25); fr = cv2.addWeighted(abertura(T_CINE - 0.01), 1 - a, fr, a, 0)
    if kind == 'end': return fr
    if kind != 'cine': fr = topo(fr)
    if kind == 'perg' and t < sh(108.9) + 0.3: return fr      # pergunta escrita na tela: sem legenda (padrão do vídeo 2)
    y = 1600 if kind in ('cine', 'card', 'perg', 'split') else 1290
    if kind == 'split': y = 1700
    return legenda(fr, t, y)
# eventos de som (para a mixagem)
EV = {'end': END, 'end_n': END_N, 'freeze': T_FREEZE, 'rew': T_REW, 'com': T_COM, 'split': T_SPLIT, 'bal': T_BAL, 'cine': T_CINE,
      'g1': T_G1, 'gcut': G_CUT, 'g2': T_G2, 'p': T_P, 'r0': R0, 'off': OFF, 'ins': [(a, d, n, ins_t(k)) for k, (a, d, n) in enumerate(INS)],
      'terror_in': T_P + 7.0, 'alegre_in': R(61.36), 'card': R(101.2), 'perg': R(105.4),
      'cenas': [(s[0], s[1], s[2].get('clip', s[2].get('fn').__name__ if s[2].get('fn') else '')) for s in S]}
if __name__ == '__main__':
    if os.environ.get('TESTT'):
        for t in map(float, os.environ['TESTT'].split(',')): cv2.imwrite(f'/tmp/v4_{t}.jpg', cv2.resize(frame(t), (360, 640)))
        raise SystemExit
    json.dump(EV, open(V4 + 'eventos4.json', 'w'), ensure_ascii=False, indent=1)
    out = sys.argv[1] if len(sys.argv) > 1 else V4 + 'v1_video.mp4'
    a_, b_ = int(os.environ.get('F0', 0)), int(os.environ.get('F1', int(END * FPS)))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a_, b_): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', END)
