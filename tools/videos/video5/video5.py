# Vídeo 5 — A mesa do all in (Disney 1937 · Stallone 1976 · Coppola 2024 -> Vidas em Jogo, em mistério). Compositor quadro a quadro.
# Gatilho em POV na mesa de pôquer -> os 3 jogadores -> cinema -> 3 mãos (fichas UMA IDEIA / SI MESMO / A FORTUNA)
# -> o milionário (ilustração) -> card em mistério -> pergunta -> tela final.
# Mídia em /home/claude/video5 (clips/, narr/, retratos/, card/). uso: python3 video5.py saida.mp4  (TESTT=t1,t2 para quadros soltos)
import cv2, numpy as np, math, json, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
V5 = '/home/claude/video5/'
TV = '/home/claude/pipocacomfeijao/tools/videos/'
FD = '/home/claude/pipocacomfeijao/public/fonts/'
BAR = FD + 'barlow-condensed-latin-800-normal.woff2'; BARB = FD + 'barlow-condensed-latin-700-normal.woff2'
FRA = FD + 'fraunces-latin-opsz-normal.woff2'; INTR = FD + 'inter-latin-400-normal.woff2'; INTB = FD + 'inter-latin-700-normal.woff2'
GOLD = (240, 196, 60); PAPER = (243, 231, 207); RED = (214, 40, 44); INK = (22, 16, 14); CREAM = (244, 234, 214)
FELT = (24, 74, 44); GREEN = (70, 150, 80)
_FC = {}
def font(p, s):
    if (p, s) not in _FC: _FC[(p, s)] = ImageFont.truetype(p, s)
    return _FC[(p, s)]
def fw(p, s, w):
    k = (p, s, w)
    if k not in _FC:
        f = ImageFont.truetype(p, s)
        try: f.set_variation_by_axes([min(144, s), w])
        except Exception: pass
        _FC[k] = f
    return _FC[k]
def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ob(x):   # entra com um leve repique
    x = min(1, max(0, x)); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def al(c, a): return tuple(c[:3]) + (int(255 * max(0, min(1, a))),)
def ctext(d, y, s, f, fill, cx=540): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)
def money(v): return f'{int(round(v)):,}'.replace(',', '.')

# ---------------- tempos da narração ----------------
GW = json.load(open(V5 + 'narr/gancho_words.json')); RW = json.load(open(V5 + 'narr/resto_words.json'))
T_G = 0.6                     # a voz entra logo: os três em silhueta já estão na tela
def G(g): return T_G + g
T_CINE = G(13.30)             # "Vem comigo" já sobre a sala de cinema
T_R = 17.1                    # começo do "resto" ("O ano é 1937")
def R(r): return T_R + r

# ---------------- legendas ----------------
FIX = {'poker': 'PÔQUER', 'silvester': 'SYLVESTER', 'tem': 'TÊM', 'coppola.': 'COPPOLA.', 'coppola': 'COPPOLA', 'rock': 'ROCKY', 'rock,': 'ROCKY,',
       'fortuna.': 'FORTUNA.', 'megalópolis': 'MEGALÓPOLIS', 'bilheteria?': 'BILHETERIA:', 'tudo,': 'TUDO!', 'comum,': 'COMUM:'}
toks = []
for a, b, w in GW:
    k = w.strip().lower(); toks.append([FIX.get(k, w.strip()).upper(), G(a), G(b)])
skip_next = False
for i, (a, b, w) in enumerate(RW):
    k = w.strip().lower()
    if k == 'a' and 102.1 < a < 102.3: continue          # "mais o que arriscar" (o reconhecedor ouviu um "a" a mais)
    if k == '1' and 17.6 < a < 17.8: w = '1,5'
    elif k == ',5': continue
    elif k == 'para' and (17.0 < a < 17.3 or 24.2 < a < 24.4): w = 'PRA' if a < 20 else 'PRA'
    elif k in FIX: w = FIX[k]
    toks.append([w.strip().upper(), R(a), R(b)])
toks.sort(key=lambda x: x[1])
CH = []; cur = []
for tk in toks:
    cur.append(tk)
    if len(cur) >= 3 or len(' '.join(x[0] for x in cur)) > 15 or tk[0][-1] in '.,?!:':
        CH.append(cur); cur = []
if cur: CH.append(cur)
for k in range(len(CH) - 1):
    if CH[k][-1][0] == 'DE' and CH[k + 1][0][0] == 'VOCÊS': CH[k].append(CH[k + 1].pop(0))
CH = [c for c in CH if c]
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

# ---------------- peças visuais comuns ----------------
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
    sp(62, 114, "PIPOCA COM FEIJÃO", GOLD + (255,)); s_ = "SESSÃO 005"; w_ = sum(f.getlength(c) + 6 for c in s_) - 6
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
def credito(fr, txt, y=1202):
    def dr(d, im):
        sz = 27; f = font(INTR, sz)
        while d.textlength(txt, font=f) > 940 and sz > 18: sz -= 1; f = font(INTR, sz)
        tw = d.textlength(txt, font=f); d.text((1012 - tw, y + 2), txt, font=f, fill=(0, 0, 0, 200)); d.text((1010 - tw, y), txt, font=f, fill=(236, 226, 204, 235))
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
def escurece(img, k):
    return (img.astype(np.float32) * (1 - k)).astype(np.uint8)

# ---------------- trechos ----------------
CL = {}
def clip(nome):
    if nome not in CL:
        c = cv2.VideoCapture(V5 + f'clips/{nome}.mp4'); out = []
        while True:
            ok, f_ = c.read()
            if not ok: break
            out.append(cv2.imencode('.jpg', f_, [cv2.IMWRITE_JPEG_QUALITY, 94])[1])
        CL[nome] = out
    return CL[nome]
def clipf(nome, tl, rate=1.0, ini=0.0):
    fr_ = clip(nome); n = int(min(len(fr_) - 1, max(0, (ini + tl * rate) * 30))); return cv2.imdecode(fr_[n], cv2.IMREAD_COLOR)

# ---------------- retratos (ilustrações em quadrinho) ----------------
RET = {n: cv2.imread(V5 + f'retratos/{n}.png') for n in ('disney', 'stallone', 'coppola', 'milionario')}

# ---------------- fundo das animações ----------------
BGA = cv2.imread(TV + 'assets/fundo_quente_animacoes.png')
def tela_anim(draw, t):
    pim = Image.fromarray(cv2.cvtColor(BGA, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0))
    draw(ImageDraw.Draw(ov), ov, t); pim = Image.alpha_composite(pim, ov)
    return cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR)

# ---------------- fichas ----------------
def icone(d, kind, cx, cy, s, col):
    if kind == 'ideia':     # lâmpada
        d.ellipse((cx - 30 * s, cy - 44 * s, cx + 30 * s, cy + 16 * s), fill=col)
        d.rectangle((cx - 15 * s, cy + 12 * s, cx + 15 * s, cy + 34 * s), fill=col)
        for k in range(3): d.line((cx - 15 * s, cy + (18 + 7 * k) * s, cx + 15 * s, cy + (18 + 7 * k) * s), fill=(0, 0, 0, 120), width=max(1, int(2 * s)))
        for ang in (-150, -110, -70, -30):
            a_ = math.radians(ang); d.line((cx + math.cos(a_) * 42 * s, cy - 14 * s + math.sin(a_) * 42 * s, cx + math.cos(a_) * 56 * s, cy - 14 * s + math.sin(a_) * 56 * s), fill=col, width=max(2, int(5 * s)))
    elif kind == 'si':      # a própria pessoa
        d.ellipse((cx - 20 * s, cy - 44 * s, cx + 20 * s, cy - 4 * s), fill=col)
        d.pieslice((cx - 42 * s, cy + 2 * s, cx + 42 * s, cy + 78 * s), 180, 360, fill=col)
    elif kind == 'fortuna': # saco de dinheiro
        d.ellipse((cx - 38 * s, cy - 18 * s, cx + 38 * s, cy + 44 * s), fill=col)
        d.polygon([(cx - 16 * s, cy - 16 * s), (cx + 16 * s, cy - 16 * s), (cx + 24 * s, cy - 40 * s), (cx - 24 * s, cy - 40 * s)], fill=col)
        f = font(BAR, int(46 * s)); d.text((cx - f.getlength('$') / 2, cy - 14 * s), '$', font=f, fill=(0, 0, 0, 170))
def ficha(d, cx, cy, r, col, a=1.0, kind=None, tilt=0.0):
    """ficha de pôquer vista de frente (tilt>0 achata, como deitada na mesa)"""
    ry = r * (1 - 0.55 * tilt)
    if tilt > 0:
        for k in range(6, 0, -1):
            d.ellipse((cx - r, cy - ry + k * 4, cx + r, cy + ry + k * 4), fill=al(tuple(int(c * .55) for c in col), a))
    d.ellipse((cx - r, cy - ry, cx + r, cy + ry), fill=al(col, a))
    for k in range(8):       # faixas brancas da borda
        ang = k * math.pi / 4
        x1, y1 = cx + math.cos(ang - .14) * r, cy + math.sin(ang - .14) * ry
        x2, y2 = cx + math.cos(ang + .14) * r, cy + math.sin(ang + .14) * ry
        x3, y3 = cx + math.cos(ang + .14) * r * .78, cy + math.sin(ang + .14) * ry * .78
        x4, y4 = cx + math.cos(ang - .14) * r * .78, cy + math.sin(ang - .14) * ry * .78
        d.polygon([(x1, y1), (x2, y2), (x3, y3), (x4, y4)], fill=al(CREAM, a))
    d.ellipse((cx - r * .7, cy - ry * .7, cx + r * .7, cy + ry * .7), outline=al(CREAM, a * .9), width=max(2, int(r * .035)))
    d.ellipse((cx - r * .66, cy - ry * .66, cx + r * .66, cy + ry * .66), fill=al(tuple(int(c * .8) for c in col), a))
    if kind and tilt < 0.3: icone(d, kind, cx, cy, r / 150, al(CREAM, a))
FICHAS = {'ideia': (GOLD[0], 150, 30), 'si': (180, 32, 38), 'fortuna': (36, 30, 34)}
FCOL = {'ideia': (214, 160, 30), 'si': (178, 30, 36), 'fortuna': (40, 36, 44)}
def feltro(d, a=1.0, y0=1180):
    d.ellipse((-260, y0, 1340, y0 + 900), fill=al(FELT, a))
    d.ellipse((-200, y0 + 30, 1280, y0 + 870), fill=al((30, 88, 52), a * .7))
def anim_mao(ano, kind, t0, tch):
    """abre cada mão: o ano chega grande e a ficha do jogador cai na mesa"""
    def fn(d, im, t):
        e = eo((t - t0) / 0.45)
        feltro(d, e)
        u = sm((t - t0 - 0.1) / 0.7); yy = int(round(lerp(int(ano) - 40, int(ano), u))) if kind != 'si' else int(round(lerp(1937, 1976, u)))
        if kind == 'fortuna': yy = int(round(lerp(1976, 2024, u)))
        if kind == 'ideia': yy = int(round(lerp(1900, 1937, u)))
        br = math.sin(max(0, t - t0 - 0.8) * 3.2) * 10 * min(1, max(0, t - t0 - 0.8))
        ctext(d, 300 + 30 * (1 - e) + br, str(yy), fw(FRA, 260, 700), al(GOLD, e))
        rr = np.random.default_rng(int(ano))
        for k in range(30):     # poeira dourada subindo devagar
            px = rr.uniform(80, 1000); vy = rr.uniform(40, 110); ph = rr.uniform(0, 3)
            py = 1150 - ((t - t0) * vy + ph * 300) % 900; s_ = rr.uniform(3, 7)
            d.ellipse((px - s_, py - s_, px + s_, py + s_), fill=al(GOLD, e * rr.uniform(.15, .45)))
        # a ficha cai girando e assenta na mesa
        v = (t - tch) / 0.55
        if v > 0:
            yv = lerp(-200, 1020, ob(v)); tl = min(1, max(0, (v - 0.6) / 0.4)) * 0.0
            r = 210
            d.ellipse((540 - r * .9, 1240, 540 + r * .9, 1300), fill=(0, 0, 0, int(90 * min(1, v))))
            ficha(d, 540, yv - 160 * (1 - min(1, v)), r, FCOL[kind], 1.0, kind, tl)
        else:   # antes de cair: brilho no ponto da mesa
            pass
    return fn

# ---------------- GATILHO: mesa em primeira pessoa ----------------
def mesa_base(t):
    """a mesa no escuro: o lustre acende em 0,4 s; duas cartas deslizam até você"""
    im = Image.new('RGBA', (W, H), (6, 4, 5, 255)); d = ImageDraw.Draw(im)
    lamp = sm((t - 0.35) / 0.12) * (0.92 + 0.08 * math.sin(t * 31) * (1 if t < 0.8 else 0.2))
    if lamp > 0:
        glow = Image.new('L', (W, H), 0); g = ImageDraw.Draw(glow)
        g.polygon([(390, 300), (690, 300), (1180, 1920), (-100, 1920)], fill=int(70 * lamp))
        glow = glow.filter(__import__('PIL.ImageFilter', fromlist=['GaussianBlur']).GaussianBlur(60))
        im.paste(Image.new('RGBA', (W, H), (255, 200, 120, 255)), (0, 0), glow)
        d = ImageDraw.Draw(im)
        d.ellipse((-300, 1000, 1380, 2300), fill=al(FELT, lamp)); d.ellipse((-200, 1060, 1280, 2240), fill=al((34, 98, 58), lamp * .8))
        d.ellipse((-300, 1000, 1380, 2300), outline=al((90, 40, 30), lamp), width=40)
    # o lustre (sempre visível como silhueta)
    d.polygon([(360, 290), (720, 290), (640, 170), (440, 170)], fill=al((200, 150, 60), 0.25 + 0.75 * lamp))
    d.line((540, 0, 540, 170), fill=al((60, 50, 40), 1), width=6)
    d.ellipse((500, 270, 580, 320), fill=al((255, 240, 200), lamp))
    # duas cartas deslizam até a câmera (viradas para baixo)
    for k, (tk, xf, ang) in enumerate(((1.0, 410, -9), (1.25, 670, 7))):
        u = eo((t - tk) / 0.55)
        if u <= 0: continue
        cx = lerp(540, xf, u); cy = lerp(1150, 1620, u); s = lerp(0.35, 1.0, u)
        wc, hc = 230 * s, 320 * s; a_ = math.radians(ang * u)
        pts = [(-wc / 2, -hc / 2), (wc / 2, -hc / 2), (wc / 2, hc / 2), (-wc / 2, hc / 2)]
        rot = lambda p, r_=0: (cx + p[0] * math.cos(a_) - p[1] * math.sin(a_), cy + p[0] * math.sin(a_) + p[1] * math.cos(a_))
        d.polygon([rot(p) for p in pts], fill=(244, 236, 220, 255))
        inner = [(p[0] * .86, p[1] * .9) for p in pts]; d.polygon([rot(p) for p in inner], fill=(150, 28, 34, 255))
        for j in range(-4, 5):
            d.line([rot((j * wc * .1 - wc * .3, -hc * .42)), rot((j * wc * .1 + wc * .3, hc * .42))], fill=(200, 60, 64, 255), width=2)
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
T_DIS, T_STA, T_COP, T_TRI, T_PUSH, T_SEM = G(2.48), G(3.44), G(4.66), G(6.26), G(9.34), G(10.38)
def retrato_cheio(nome, t, t0):
    z = 1.06 - 0.05 * min(1, (t - t0) / 1.2)
    return cheia(cover(RET[nome], W, FH, .5, .38, z))
TRI = ('disney', 'stallone', 'coppola')
_SIL = {}
def silhueta(n, sw, sh_):
    """o retrato no escuro: só o contorno pega uma luz quente de contraluz"""
    if n not in _SIL:
        img = cover(RET[n], sw, sh_, .5, .42, 1.0)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        ed = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 2.2), 40, 110).astype(np.float32) / 255
        ed = cv2.GaussianBlur(ed, (0, 0), 2.5) * 2.2 + cv2.GaussianBlur(ed, (0, 0), 9) * 1.6
        yy = np.linspace(1, 0.35, sh_, dtype=np.float32)[:, None]       # a luz vem de cima (o lustre)
        rim = np.clip(ed * yy, 0, 1)[..., None] * np.array([60, 170, 250], np.float32)
        base = img.astype(np.float32) * 0.07
        _SIL[n] = (np.clip(base + rim, 0, 255).astype(np.uint8), img)
    return _SIL[n]
T_NOME = {'disney': T_DIS, 'stallone': T_STA, 'coppola': T_COP}
def triptico(t):
    """tela dividida: os três entram em silhueta, cada um acende no próprio nome; depois as fichas vão para o meio e o lustre pisca"""
    fr = np.empty((H, W, 3), np.uint8); fr[:] = (10, 8, 9)
    sw, sh_, y0 = 352, 1250, 200
    for k, n in enumerate(TRI):
        u = eo((t - 0.05 - 0.12 * k) / 0.5)
        if u <= 0: continue
        sil, img = silhueta(n, sw, sh_)
        acc = eo((t - T_NOME[n] + 0.04) / 0.35)                      # acende no nome
        flash = max(0, 1 - abs(t - T_NOME[n] - 0.12) / 0.18) * 0.25 if t > T_NOME[n] - 0.06 else 0
        pan = cv2.addWeighted(sil, 1 - acc, img, acc, 0) if acc > 0 else sil.copy()
        if flash > 0: pan = cv2.addWeighted(pan, 1, np.full_like(pan, 255), flash, 0)
        if t < T_NOME[n]:                                            # respiração leve da luz no escuro
            pan = escurece(pan, 0.15 * (0.5 + 0.5 * math.sin(t * 2.2 + k * 1.3)))
        fl = 1.0
        if t > T_SEM:     # o lustre falha: cada retrato apaga e volta num ritmo diferente
            ph = (t - T_SEM) * (7 + 3 * k) + k * 1.7
            fl = 0.35 + 0.65 * (0.5 + 0.5 * math.copysign(1, math.sin(ph)) * (abs(math.sin(ph * 2.3)) > .25))
        pan = escurece(pan, 1 - fl)
        z = 1.0 + 0.04 * sm((t - T_NOME[n]) / 3.0)                  # aproxima devagar depois de acender
        if z > 1.0: pan = cover(pan, sw, sh_, .5, .45, z)
        x = k * (sw + 12); yy = int(y0 - 60 * (1 - u))
        fr[yy:yy + sh_, x:x + sw] = (pan.astype(np.float32) * u + fr[yy:yy + sh_, x:x + sw].astype(np.float32) * (1 - u)).astype(np.uint8)
    def dr(d, im):
        # pilhas de fichas empurradas para o centro
        v = (t - T_PUSH) / 0.5
        if v > 0:
            vv = eo(v)
            for k, kind in enumerate(('ideia', 'si', 'fortuna')):
                sx = 176 + k * 364; cx = lerp(sx, 540 + (k - 1) * 150, vv); cy = lerp(1640, 1400, vv)
                chip(im, cx, cy, 95, kind, 1.0, 1.0, (1 - vv) * 25 * (k - 1))
    return pil(fr, dr)

# ---------------- cinema (abertura) ----------------
CINE = cv2.imread(TV + 'assets/sala_cinema_base.png')
Q = np.float32([(279, 398), (1012, 316), (1028, 1000), (279, 1000)])
QM = np.zeros((H, W), np.float32); cv2.fillConvexPoly(QM, Q.astype(np.int32), 1.0); QM = cv2.GaussianBlur(QM, (0, 0), 3)[..., None]
def cab(d, y=116):
    f = font(BARB, 34); s_ = "SESSÃO 005   ·   PIPOCA COM FEIJÃO"; sp = 8; tw = sum(f.getlength(c) + sp for c in s_) - sp; x = (W - tw) / 2
    for c in s_: d.text((x, y), c, font=f, fill=(226, 206, 170, 255)); x += f.getlength(c) + sp
_FUNDO_TELA = None
def tela_cine(t, t0):
    """o que passa na tela do cinema: uma ficha girando no foco de luz; a cada meia-volta mostra UMA IDEIA, SI MESMO, A FORTUNA"""
    global _FUNDO_TELA
    TW, TH = 1280, 720
    if _FUNDO_TELA is None:
        b = Image.new('RGBA', (TW, TH), (8, 6, 7, 255)); g = Image.new('L', (TW, TH), 0); gd = ImageDraw.Draw(g)
        gd.polygon([(560, 0), (720, 0), (1050, TH), (230, TH)], fill=90)
        g = g.filter(__import__('PIL.ImageFilter', fromlist=['GaussianBlur']).GaussianBlur(50))
        b.paste(Image.new('RGBA', (TW, TH), (255, 205, 130, 255)), (0, 0), g)
        bd = ImageDraw.Draw(b); bd.ellipse((-200, 560, TW + 200, 1100), fill=FELT + (255,)); bd.ellipse((-140, 585, TW + 140, 1080), fill=(30, 88, 52, 255))
        _FUNDO_TELA = b
    im = _FUNDO_TELA.copy(); d = ImageDraw.Draw(im)
    tl = max(0, t - t0)
    # gira rápido e vai desacelerando até parar de frente (dá 3 meias-voltas visíveis por ficha)
    ang = 8 * math.pi * eo(tl / 2.4)                   # dourada → vermelha → preta (3x) e para de frente na A FORTUNA, segurando até o corte
    w = abs(math.cos(ang)); kinds = ('ideia', 'si', 'fortuna'); kind = kinds[int((ang + math.pi / 2) // math.pi) % 3]
    hop = abs(math.sin(ang)) * 26 * (1 - eo(tl / 2.4))
    r = 170; cx, cy = 640, 330 - hop
    sh_w = int(r * (0.55 + 0.45 * w)); d.ellipse((cx - sh_w, 615, cx + sh_w, 645), fill=(0, 0, 0, 55))
    c = Image.new('RGBA', (2 * r + 20, 2 * r + 20), (0, 0, 0, 0)); chip(c, r + 10, r + 10, r, kind)
    cw = max(6, int(c.width * w))
    if w < 0.18:     # de lado: a borda da ficha
        d.rounded_rectangle((cx - 10, cy - r, cx + 10, cy + r), radius=8, fill=FCOL[kind] + (255,))
    else:
        c = c.resize((cw, c.height), Image.LANCZOS); im.alpha_composite(c, (int(cx - cw / 2), int(cy - c.height / 2)))
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
def cena_cine(t, t0):
    fr = CINE.astype(np.float32)
    src = tela_cine(t, t0 + 0.2)
    a = sm((t - t0 - 0.2) / 0.5)
    if a > 0:
        sh_, sw = src.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (sw, 0), (sw, sh_), (0, sh_)]), Q)
        wv = cv2.warpPerspective(src, M, (W, H)).astype(np.float32) * (0.85 + 0.06 * math.sin(t * 23))
        fr = fr * (1 - QM * a) + wv * QM * a
    fr = fr.astype(np.uint8)
    t1 = t0 + 0.7
    def dr(d, im):
        cab(d)
        e = eo((t - t1) / 0.45)
        if e <= 0: return
        f = font(FRA, 56); s = 'O maior all in'
        d.text((540 - d.textlength(s, font=f) / 2 + 3, 1044 + 3 + 20 * (1 - e)), s, font=f, fill=(0, 0, 0, int(200 * e)))
        d.text((540 - d.textlength(s, font=f) / 2, 1044 + 20 * (1 - e)), s, font=f, fill=al(PAPER, e))
        e2 = eo((t - t1 - 0.35) / 0.4)
        if e2 > 0:
            f2 = font(FRA, 70); s2 = 'da história do cinema'; w2 = d.textlength(s2, font=f2)
            d.rectangle((540 - w2 / 2 - 26, 1130, 540 + w2 / 2 + 26, 1222), fill=al((178, 30, 36), e2))
            d.text((540 - w2 / 2, 1134), s2, font=f2, fill=al((255, 238, 225), e2))
    return pil(fr, dr)

# ======================= DISNEY =======================
def anim_hora(d, im, t):
    t0 = R(3.86); e = eo((t - t0) / 0.4)
    # um curta da época x o longa da Branca de Neve
    for k, (cx, rmax, lab) in enumerate(((270, 170, 'CURTA DA ÉPOCA'), (750, 300, 'O LONGA DO DISNEY'))):
        u = sm((t - R(7.4)) / 2.6) if k == 1 else 1.0
        mins = 8 if k == 0 else int(round(lerp(8, 83, u)))
        r = rmax * (0.45 + 0.55 * (mins / 83 if k == 1 else 1))
        if k == 0: r = rmax
        cy = 700
        rot = (t - t0) * (40 if k == 1 else 20)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=al((40, 32, 34), e), outline=al(PAPER, e * .8), width=8)
        for j in range(5):   # furos do rolo
            ang = math.radians(rot + j * 72); hx, hy = cx + math.cos(ang) * r * .55, cy + math.sin(ang) * r * .55
            d.ellipse((hx - r * .16, hy - r * .16, hx + r * .16, hy + r * .16), fill=al((14, 10, 11), e))
        d.ellipse((cx - r * .12, cy - r * .12, cx + r * .12, cy + r * .12), fill=al(GOLD, e))
        ctext(d, 1030, f'{mins} MIN', font(BAR, 120 if k == 1 else 84), al(GOLD if k == 1 else PAPER, e), cx)
        ctext(d, 1160, lab, font(BAR, 44), al(PAPER, e * .7), cx)
def anim_jornal(d, im, t):
    t0 = R(10.84); u = eo((t - t0) / 0.9)
    ang = (1 - u) * 540; s = 0.15 + 0.85 * u
    pg = Image.new('RGBA', (760, 980), (236, 226, 204, 255)); g = ImageDraw.Draw(pg)
    g.rectangle((30, 30, 730, 120), fill=(40, 30, 28, 255))
    for k in range(4): g.rectangle((60 + k * 170, 62, 190 + k * 170, 88), fill=(236, 226, 204, 255))
    g.line((30, 140, 730, 140), fill=(40, 30, 28, 255), width=4)
    f = font(FRA, 112); txt = '"DISNEY\'S'; g.text((380 - g.textlength(txt, font=f) / 2, 170), txt, font=f, fill=(20, 14, 12, 255))
    txt = 'FOLLY"'; g.text((380 - g.textlength(txt, font=f) / 2, 300), txt, font=f, fill=(170, 24, 30, 255))
    g.line((30, 450, 730, 450), fill=(40, 30, 28, 255), width=3)
    for c in range(3):
        for r_ in range(14): g.rectangle((40 + c * 235, 480 + r_ * 34, 40 + c * 235 + (200 if (r_ * 7 + c) % 5 else 130), 494 + r_ * 34), fill=(120, 110, 100, 255))
    pg = pg.resize((int(760 * s), int(980 * s))).rotate(ang, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(pg, (540 - pg.width // 2, 820 - pg.height // 2))
    if t > R(12.5):
        e = eo((t - R(12.5)) / 0.4); ctext(d, 1380, '"A LOUCURA DO DISNEY"', font(BAR, 54), al(GOLD, e * 0))   # (não escrever o que a narração diz)
def anim_orcamento(d, im, t):
    t0 = R(14.40); e = eo((t - t0) / 0.4)
    base = 1110; hmax = 700; vmax = 1488000
    bars = ((330, 250000, R(15.2), 'PREVISTO'), (750, 1488000, R(17.0), 'CUSTO FINAL'))
    for x, v, tb, lab in bars:
        u = sm((t - tb) / 1.2); val = lerp(0, v, u)
        h = hmax * val / vmax
        d.rectangle((x - 130, base - h, x + 130, base), fill=al(GOLD if v > 300000 else PAPER, e))
        ctext(d, base - h - 100, 'US$ ' + money(val), font(BAR, 76), al(GOLD if v > 300000 else PAPER, e * min(1, u * 4)), x)
        ctext(d, base + 24, lab, font(BAR, 40), al(PAPER, e * .75), x)
    d.line((120, base, 960, base), fill=al(PAPER, e * .6), width=4)
def casa(d, cx, by, s, a):
    d.polygon([(cx - 150 * s, by - 220 * s), (cx, by - 340 * s), (cx + 150 * s, by - 220 * s)], fill=al((150, 40, 40), a))
    d.rectangle((cx - 125 * s, by - 220 * s, cx + 125 * s, by), fill=al((235, 222, 196), a))
    d.rectangle((cx - 35 * s, by - 120 * s, cx + 35 * s, by), fill=al((90, 60, 40), a))
    for dx in (-85, 85): d.rectangle((cx + (dx - 28) * s, by - 190 * s, cx + (dx + 28) * s, by - 135 * s), fill=al((60, 90, 120), a))
def selo_cadeado(d, cx, cy, u, a=1.0):
    if u <= 0: return
    s = 1.4 - 0.6 * eo(u / 1.0); al_ = min(1, u * 3) * a
    d.ellipse((cx - 95 * s, cy - 95 * s, cx + 95 * s, cy + 95 * s), outline=al(RED, al_), width=int(12 * s))
    d.rounded_rectangle((cx - 45 * s, cy - 10 * s, cx + 45 * s, cy + 55 * s), radius=int(8 * s), fill=al(RED, al_))
    d.arc((cx - 32 * s, cy - 60 * s, cx + 32 * s, cy + 10 * s), 180, 360, fill=al(RED, al_), width=int(12 * s))
def anim_casas(d, im, t):
    t0 = R(19.24); e = eo((t - t0) / 0.4)
    for k, (cx, lab, ts) in enumerate(((290, 'WALT', R(19.44)), (790, 'ROY', R(20.96)))):
        casa(d, cx, 820, 1.35, e)
        ctext(d, 850, lab, font(BAR, 56), al(PAPER, e * .8), cx)
        selo_cadeado(d, cx + 120, 420, (t - ts) / 0.25)
    # o dinheiro acaba: o pote esvazia
    u = sm((t - R(22.2)) / 1.2)
    jx, jy = 540, 1040
    d.rounded_rectangle((jx - 130, jy - 160, jx + 130, jy + 120), radius=40, outline=al(PAPER, e * .8), width=8)
    lvl = 240 * (1 - u)
    if lvl > 4: d.rounded_rectangle((jx - 118, jy + 108 - lvl, jx + 118, jy + 108), radius=30, fill=al(GOLD, e))
    rng = np.random.default_rng(7)
    for k in range(14):     # moedas saindo pelo fundo
        tk = R(22.2) + k * 0.08; v = t - tk
        if 0 < v < 1.0:
            x = jx + rng.uniform(-90, 90); y = jy + 120 + 300 * v * v
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=al(GOLD, 1 - v))
def anim_sala(d, im, t):
    """a sala escura: o banqueiro assiste ao filme pela metade"""
    t0 = R(24.28); e = eo((t - t0) / 0.5)
    fl = 0.85 + 0.15 * math.sin(t * 37) * math.sin(t * 13)
    d.rectangle((0, 0, W, H), fill=(6, 4, 6, int(200 * e)))
    # tela lá na frente com um rascunho de castelo
    d.rectangle((170, 330, 910, 760), fill=al((210, 205, 190), e * fl * .9))
    cs = [(300, 700), (300, 560), (340, 560), (340, 520), (380, 520), (380, 560), (470, 560), (470, 460), (510, 420), (550, 460), (550, 560), (640, 560), (640, 520), (680, 520), (680, 560), (720, 560), (720, 700)]
    u = sm((t - t0 - 0.4) / 2.0); n = max(2, int(len(cs) * u))
    d.line(cs[:n], fill=al((70, 60, 55), e), width=5)
    # feixe do projetor
    d.polygon([(540, 1900), (170, 330), (910, 760)], fill=al((255, 240, 200), e * .06 * fl))
    for k in range(18):
        rng = np.random.default_rng(k); px = rng.uniform(300, 800); py = rng.uniform(500, 1500) + 40 * math.sin(t * .7 + k)
        d.ellipse((px - 2, py - 2, px + 2, py + 2), fill=al((255, 240, 210), e * .4))
    # poltronas e duas cabeças (de costas): o banqueiro de chapéu e o Walt
    for row in range(3):
        y = 1200 + row * 210
        for k in range(6):
            x = 40 + k * 180 + (row % 2) * 90
            d.rounded_rectangle((x, y, x + 150, y + 260), radius=50, fill=al((40 - row * 8, 18, 20), e))
    for k, (x, hat) in enumerate(((430, True), (640, False))):
        y = 1130
        d.ellipse((x - 62, y - 70, x + 62, y + 70), fill=al((14, 10, 10), e))
        d.pieslice((x - 120, y + 40, x + 120, y + 260), 180, 360, fill=al((14, 10, 10), e))
        if hat:
            d.ellipse((x - 100, y - 70, x + 100, y - 30), fill=al((10, 8, 8), e)); d.rectangle((x - 58, y - 140, x + 58, y - 50), fill=al((10, 8, 8), e))
def anim_chapeu(d, im, t):
    t0 = R(29.88); e = eo((t - t0) / 0.4)
    cx, cy = 540, 1120
    d.ellipse((cx - 330, cy + 60, cx + 330, cy + 170), fill=al((30, 24, 22), e))
    d.rounded_rectangle((cx - 190, cy - 210, cx + 190, cy + 120), radius=50, fill=al((44, 36, 34), e))
    d.rectangle((cx - 192, cy + 10, cx + 192, cy + 60), fill=al((150, 30, 36), e))
    rng = np.random.default_rng(11)
    for k in range(34):     # notas de dinheiro voando para dentro do chapéu e transbordando
        tk = R(32.0) + k * 0.06; v = (t - tk) / 0.6
        if v <= 0: continue
        sx = rng.uniform(-600, 1680); sy = rng.uniform(150, 500)
        tx = cx + rng.uniform(-170, 170); ty = cy - 220 - min(k, 30) * 7 + rng.uniform(-20, 20)
        vv = eo(v); x = lerp(sx, tx, vv); y = lerp(sy, ty, vv); ang = math.radians(rng.uniform(-40, 40) * (1 - vv) + rng.uniform(-15, 15))
        wv, hv = 150, 70
        pts = [(-wv / 2, -hv / 2), (wv / 2, -hv / 2), (wv / 2, hv / 2), (-wv / 2, hv / 2)]
        P = [(x + p[0] * math.cos(ang) - p[1] * math.sin(ang), y + p[0] * math.sin(ang) + p[1] * math.cos(ang)) for p in pts]
        d.polygon(P, fill=al((110, 160, 90), e)); d.polygon([((P[0][0] * 3 + P[2][0]) / 4, (P[0][1] * 3 + P[2][1]) / 4), ((P[1][0] * 3 + P[3][0]) / 4, (P[1][1] * 3 + P[3][1]) / 4), ((P[2][0] * 3 + P[0][0]) / 4, (P[2][1] * 3 + P[0][1]) / 4), ((P[3][0] * 3 + P[1][0]) / 4, (P[3][1] * 3 + P[1][1]) / 4)], outline=al((60, 100, 50), e), width=3)

# ======================= STALLONE =======================
def anim_106(d, im, t):
    t0 = R(43.94); e = eo((t - t0) / 0.3)
    d.rounded_rectangle((200, 300, 880, 420), radius=20, fill=al((40, 34, 36), e))
    d.rectangle((260, 350, 820, 380), fill=al((10, 8, 8), e))
    u = sm((t - t0 - 0.1) / 0.8); h = 900 * u
    d.rectangle((300, 365, 780, 365 + h), fill=al((246, 240, 228), e))
    f = font(BAR, 44); f2 = font(BAR, 150)
    if h > 120: d.text((340, 420), 'SALDO EM CONTA', font=f, fill=al((60, 50, 46), e))
    if h > 300:
        v = sm((t - R(44.18)) / 0.7); ctext(d, 520, 'US$ ' + str(int(round(106 * v))), f2, al((22, 16, 14), e))
    if h > 700:
        for k in range(5): d.line((340, 760 + k * 40, 740 - (k % 2) * 120, 760 + k * 40), fill=al((180, 170, 160), e), width=6)
def anim_cachorro(d, im, t):
    t0 = R(46.24); e = eo((t - t0) / 0.4)
    feltro(d, 0)
    cx, cy = 540, 960
    d.ellipse((cx - 340, cy - 55, cx + 340, cy + 90), fill=al((150, 40, 40), e))
    d.polygon([(cx - 340, cy + 20), (cx + 340, cy + 20), (cx + 280, cy + 230), (cx - 280, cy + 230)], fill=al((120, 30, 32), e))
    d.ellipse((cx - 285, cy - 30, cx + 285, cy + 65), fill=al((30, 20, 20), e))     # tigela vazia
    if t > R(48.4):   # balança vazia
        w_ = math.sin((t - R(48.4)) * 14) * 6 * max(0, 1 - (t - R(48.4)) / 1.5)
        d.ellipse((cx - 30 + w_, cy - 5, cx - 18 + w_, cy + 5), fill=al((200, 170, 120), e))
    # a coleira com a plaquinha sai de cena puxada pela guia
    u = sm((t - R(47.1)) / 1.2); ox = 1400 * u
    lx, ly = 420 + ox, 560
    d.ellipse((lx - 170, ly - 90, lx + 170, ly + 90), outline=al((235, 120, 40), e), width=32)
    d.line((lx + 160, ly, lx + 1000, ly - 260), fill=al((230, 220, 200), e), width=9)
    d.ellipse((lx - 40, ly + 78, lx + 40, ly + 158), fill=al(GOLD, e))
    tf = font(BAR, 46); d.text((lx - tf.getlength('BUTKUS') / 2, ly + 170), 'BUTKUS', font=tf, fill=al(PAPER, e * (1 - u)))
def anim_dias(d, im, t):
    t0 = R(50.18); e = eo((t - t0) / 0.35)
    flips = [R(50.9), R(51.25), R(51.6), R(52.0)]
    labs = ['DIA 1', 'DIA 2', 'DIA 3', '½ DIA']
    k = sum(1 for f_ in flips if t >= f_)
    # pilha de páginas datilografadas crescendo ao lado
    for j in range(int(4 + 22 * sm((t - t0) / 2.6))):
        d.rectangle((640 + (j % 3) * 3, 1240 - j * 9, 960 + (j % 3) * 3, 1260 - j * 9), fill=al((240, 232, 216), e), outline=al((150, 140, 130), e))
    cx, cy = 340, 900
    d.rounded_rectangle((cx - 210, cy - 250, cx + 210, cy + 250), radius=24, fill=al(PAPER, e))
    d.rectangle((cx - 210, cy - 250, cx + 210, cy - 140), fill=al(RED, e))
    if k > 0:
        s = labs[k - 1]
        f = font(BAR, 150 if k < 4 else 120); ctext(d, cy - 60, s.split()[0] if k < 4 else '½', f, al(INK, e), cx)
        ctext(d, cy + 120, s.split()[1] if k < 4 else 'DIA', font(BAR, 70), al(INK, e * .8), cx)
    for f_ in flips:     # a folha anterior voando
        v = (t - f_) / 0.4
        if 0 < v < 1: d.polygon([(cx - 210 + 300 * v, cy - 140 - 200 * v), (cx + 210 + 300 * v, cy - 140 - 260 * v), (cx + 210 + 300 * v, cy + 250 - 260 * v), (cx - 210 + 300 * v, cy + 250 - 200 * v)], fill=al(PAPER, 1 - v))
def anim_astro(d, im, t):
    t0 = R(52.86); e = eo((t - t0) / 0.35)
    d.rounded_rectangle((250, 330, 830, 1270), radius=14, fill=al((236, 228, 210), e))
    f = font(BAR, 110); ctext(d, 420, 'ROCKY', f, al(INK, e))
    ctext(d, 550, 'ROTEIRO ORIGINAL', font(BAR, 36), al((90, 80, 70), e))
    for k in range(9): d.line((330, 680 + k * 52, 750 - (k * 37) % 140, 680 + k * 52), fill=al((170, 160, 150), e), width=8)
    # o astro que eles queriam: uma estrela dourada carimbada sobre a capa
    u = (t - R(54.9)) / 0.3
    if u > 0:
        s = 1.8 - 0.8 * eo(min(1, u)); cx, cy = 540, 900; a_ = min(1, u * 3)
        pts = []
        for k in range(10):
            r = (220 if k % 2 == 0 else 95) * s; ang = math.radians(-90 + k * 36); pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        d.polygon(pts, fill=al(GOLD, a_)); d.polygon([(cx + (x - cx) * .8, cy + (y - cy) * .8) for x, y in pts], outline=al((150, 110, 30), a_), width=6)
        f2 = font(BAR, 62); ctext(d, cy - 30, '?', f2, al(INK, a_), cx)
def anim_cheque(d, im, t):
    """a oferta sobe até 360 mil e o cheque é rasgado ao meio"""
    t0 = R(56.22); e = eo((t - t0) / 0.35)
    rip = (t - R(60.58)) / 0.5
    def cheque(dd, x0, y0, side, ang, a):
        pg = Image.new('RGBA', (900, 420), (0, 0, 0, 0)); g = ImageDraw.Draw(pg)
        g.rounded_rectangle((0, 0, 900, 420), radius=18, fill=(214, 232, 214, 255))
        g.rectangle((0, 0, 900, 70), fill=(60, 110, 80, 255))
        g.text((30, 12), 'PAGUE-SE A', font=font(BAR, 42), fill=(230, 240, 230, 255))
        g.text((40, 110), 'SYLVESTER STALLONE', font=font(BAR, 56), fill=(40, 50, 44, 255))
        v = sm((t - R(57.6)) / 1.6); s = 'US$ ' + money(360000 * v)
        g.rounded_rectangle((420, 220, 870, 330), radius=12, fill=(250, 250, 245, 255), outline=(60, 110, 80, 255), width=4)
        g.text((645 - g.textlength(s, font=font(BAR, 76)) / 2, 230), s, font=font(BAR, 76), fill=(20, 60, 36, 255))
        g.line((40, 380, 380, 380), fill=(60, 80, 70, 255), width=3)
        if side == 'L': pg = pg.crop((0, 0, 450, 420))
        elif side == 'R': pg = pg.crop((450, 0, 900, 420))
        pg = pg.rotate(ang, expand=True, resample=Image.BICUBIC)
        if a < 1: pg.putalpha(pg.getchannel('A').point(lambda p: int(p * a)))
        im.alpha_composite(pg, (int(x0 - pg.width / 2), int(y0 - pg.height / 2)))
    if rip <= 0:
        s = 0.9 + 0.1 * e
        cheque(d, 540, 860 + 60 * (1 - e), None, 0, e)
    else:
        v = eo(min(1, rip)); dr_ = max(0, rip - 1.0) * 0.08        # as metades se afastam devagar e escurecem
        a_ = max(0.35, 1 - max(0, t - R(61.4)) / 0.8 * 0.65)
        cheque(d, 315 - 120 * v - 40 * dr_, 860 + 40 * v, 'L', 12 * v + 3 * dr_, a_)
        cheque(d, 765 + 120 * v + 40 * dr_, 860 + 60 * v, 'R', -14 * v - 3 * dr_, a_)
        u = (t - R(61.5)) / 0.55                                   # "ou ele mesmo fazia o Rocky": a ficha SI MESMO cai no meio
        if u > 0:
            pul = 1 + 0.03 * math.sin(max(0, t - R(62.1)) * 5)
            yy = lerp(-200, 880, ob(u)); r = 170 * pul
            d.ellipse((540 - r * .9, 1060, 540 + r * .9, 1110), fill=(0, 0, 0, int(80 * min(1, u))))
            ficha(d, 540, yy, r, FCOL['si'], 1.0, 'si', 0)
def anim_filmagem(d, im, t):
    t0 = R(64.46); e = eo((t - t0) / 0.35)
    # claquete batendo em "E assim foi feito"
    cx, cy = 540, 400
    cl = 1 - eo((t - R(64.72)) / 0.12) if t < R(64.72) + 0.12 else 0
    ang = -25 * (1 if t < R(64.72) else cl)
    d.rectangle((cx - 220, cy, cx + 220, cy + 200), fill=al((24, 20, 20), e))
    for j in range(5): d.line((cx - 200 + j * 90, cy + 60, cx - 160 + j * 90, cy + 60), fill=al(PAPER, e), width=4)
    a_ = math.radians(ang); pts = [(0, 0), (440, 0), (440, -56), (0, -56)]
    P = [(cx - 220 + p[0] * math.cos(a_) - p[1] * math.sin(a_), cy + p[0] * math.sin(a_) + p[1] * math.cos(a_)) for p in pts]
    d.polygon(P, fill=al(PAPER, e))
    for j in range(5):
        q = [(40 + j * 88, 0), (80 + j * 88, 0), (60 + j * 88, -56), (20 + j * 88, -56)]
        d.polygon([(cx - 220 + p[0] * math.cos(a_) - p[1] * math.sin(a_), cy + p[0] * math.sin(a_) + p[1] * math.cos(a_)) for p in q], fill=al(INK, e))
    # orçamento: o ponteiro para antes de 1 milhão
    u = sm((t - R(65.74)) / 0.9)
    gx, gy, gr = 280, 960, 200
    d.arc((gx - gr, gy - gr, gx + gr, gy + gr), 180, 360, fill=al(PAPER, e * .6), width=14)
    d.arc((gx - gr, gy - gr, gx + gr, gy + gr), 330, 360, fill=al(RED, e), width=14)
    ang2 = math.radians(180 + 160 * u); d.line((gx, gy, gx + math.cos(ang2) * gr * .85, gy + math.sin(ang2) * gr * .85), fill=al(GOLD, e), width=10)
    ctext(d, gy + 40, 'ORÇAMENTO', font(BAR, 40), al(PAPER, e * .75), gx)
    ctext(d, gy - gr - 70, 'US$ 1 MI', font(BAR, 40), al(RED, e * .9), gx + 150)
    # 28 dias de filmagem: o calendário vai sendo riscado
    v = (t - R(67.74)) / 0.9; nd = int(28 * min(1, max(0, v)))
    x0, y0, cs = 520, 700, 76
    for k in range(28):
        x = x0 + (k % 7) * cs; y = y0 + (k // 7) * cs
        d.rectangle((x, y, x + cs - 8, y + cs - 8), fill=al((236, 228, 210) if k < nd else (70, 60, 58), e))
        if k < nd: d.line((x + 10, y + 10, x + cs - 18, y + cs - 18), fill=al(RED, e), width=5)
    ctext(d, y0 + 4 * cs + 20, f'{nd} DIAS', font(BAR, 70), al(GOLD, e * min(1, max(0, v) * 3)), x0 + 3.5 * cs - 4)

# ======================= COPPOLA =======================
def anim_estudios(d, im, t):
    t0 = R(85.12); e = eo((t - t0) / 0.25)
    for k in range(4):
        cx = 170 + k * 247; cy = 880
        d.rectangle((cx - 100, cy - 160, cx + 100, cy + 220), fill=al((44, 36, 38), e))
        d.pieslice((cx - 100, cy - 260, cx + 100, cy - 60), 180, 360, fill=al((44, 36, 38), e))
        d.rectangle((cx - 60, cy - 40, cx + 60, cy + 220), fill=al((14, 10, 11), e))
        for j in range(5): d.line((cx - 60 + j * 30, cy - 40, cx - 60 + j * 30, cy + 220), fill=al((90, 80, 80), e), width=4)
        u = (t - (R(85.3) + k * 0.2)) / 0.22
        if u > 0:
            s = 1.6 - 0.6 * eo(min(1, u)); a_ = min(1, u * 3)
            d.line((cx - 80 * s, cy - 80 * s, cx + 80 * s, cy + 80 * s), fill=al(RED, a_), width=int(22 * s))
            d.line((cx - 80 * s, cy + 80 * s, cx + 80 * s, cy - 80 * s), fill=al(RED, a_), width=int(22 * s))
def anim_vinho(d, im, t):
    t0 = R(86.68); e = eo((t - t0) / 0.35)
    u = sm((t - R(87.1)) / 0.6); ang = -80 * u
    bx, by = 400, 560
    a_ = math.radians(ang)
    def P(pts): return [(bx + x * math.cos(a_) - y * math.sin(a_), by + x * math.sin(a_) + y * math.cos(a_)) for x, y in pts]
    d.polygon(P([(-70, -120), (70, -120), (70, 260), (-70, 260)]), fill=al((40, 70, 40), e))
    d.polygon(P([(-28, -260), (28, -260), (28, -120), (-28, -120)]), fill=al((40, 70, 40), e))
    d.polygon(P([(-60, 20), (60, 20), (60, 150), (-60, 150)]), fill=al((236, 226, 200), e))
    if u > 0.9:   # o vinho que sai vira moeda
        tip = P([(0, -265)])[0]
        rng = np.random.default_rng(3)
        for k in range(24):
            tk = R(87.7) + k * 0.06; v = t - tk
            if v <= 0: continue
            x = tip[0] + 30 * v + rng.uniform(-8, 8); y = tip[1] + 200 * v + 900 * v * v
            if y > 1150: y = 1150 - (k % 6) * 22; x = 640 + (k // 6) * 70 - 100
            if v < 0.25: d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=al((140, 20, 40), e))
            else: d.ellipse((x - 30, y - 12, x + 30, y + 12), fill=al(GOLD, e)); d.ellipse((x - 30, y - 12, x + 30, y + 12), outline=al((150, 110, 30), e), width=3)
def anim_120(d, im, t):
    t0 = R(89.10); e = eo((t - t0) / 0.35)
    feltro(d, e, 1000)
    v = sm((t - R(89.34)) / 1.4)
    n = int(1 + 14 * v)
    for k in range(3):
        for j in range(n):
            ficha(d, 340 + k * 200 + (j % 2) * 5, 1170 - j * 24, 90, (FCOL['fortuna'], (200, 160, 40), (60, 50, 60))[k], e, None, 1.0)
    ctext(d, 420, 'US$ ' + money(120e6 * v), fw(FRA, 120, 700), al(GOLD, e))
def anim_allin(d, im, t):
    """todas as fichas pretas da fortuna deslizam para o centro da mesa; a última vai sozinha"""
    t0 = R(92.82); e = eo((t - t0) / 0.35); feltro(d, e, 1000)
    rr = np.random.default_rng(7)
    for k in range(5):
        sx = 140 + k * 200; dl = 0.25 * k; v = eo((t - R(93.6) - dl) / 0.7)
        cx = lerp(sx, 540 + (k - 2) * 46, v); cy = lerp(1100, 990 - abs(k - 2) * 10, v)
        for j in range(8 - abs(k - 2)):
            ficha(d, cx + (j % 2) * 5, cy - j * 22, 78, FCOL['fortuna'], e, None, 1.0)
    v = eo((t - R(94.6)) / 0.6)                                 # a última ficha
    if v > 0: ficha(d, lerp(980, 560, v), lerp(1150, 800, v) - 60 * math.sin(math.pi * v), 78, FCOL['fortuna'], 1.0, 'fortuna', 0)
    for k in range(18):                                          # brilho sobre a pilha
        px = rr.uniform(260, 820); ph = rr.uniform(0, 6)
        a_ = max(0, math.sin((t - t0) * 2 + ph)) * 0.35 * e
        d.ellipse((px - 4, 700 + (k * 37) % 300 - 4, px + 4, 700 + (k * 37) % 300 + 4), fill=al(GOLD, a_))
def anim_placar(d, im, t):
    """o placar: UMA IDEIA e SI MESMO brilham; A FORTUNA racha ao meio"""
    t0 = R(99.92); e = eo((t - t0) / 0.35); feltro(d, e, 1000)
    for k, kind in enumerate(('ideia', 'si', 'fortuna')):
        cx = 220 + k * 320; u = eo((t - t0 - 0.12 * k) / 0.45)
        if u <= 0: continue
        cy = 760 + 40 * (1 - u)
        if kind != 'fortuna':
            g = 0.5 + 0.5 * math.sin((t - t0) * 3 + k)
            d.ellipse((cx - 150, cy - 150, cx + 150, cy + 150), fill=al(GOLD, 0.10 + 0.12 * g * u))
            ficha(d, cx, cy, 120, FCOL[kind], u, kind, 0)
        else:
            c = sm((t - R(100.6)) / 0.5); dx = 40 * c; dy = 90 * c * c
            for side, sg in (('L', -1), ('R', 1)):
                pg = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); ficha(ImageDraw.Draw(pg), 150, 150, 120, FCOL[kind], u, kind, 0)
                pg = pg.crop((0, 0, 150, 300)) if side == 'L' else pg.crop((150, 0, 300, 300))
                pg = pg.rotate(-sg * 18 * c, expand=True, resample=Image.BICUBIC)
                im.alpha_composite(pg, (int(cx + (sg - 1) * 75 + sg * dx - (pg.width - 150) / 2), int(cy - pg.height / 2 + dy)))
def anim_bilheteria(d, im, t):
    t0 = R(96.10); e = eo((t - t0) / 0.35)
    base = 1110; hmax = 700
    d.rectangle((210, base - hmax, 470, base), fill=al(GOLD, e))
    ctext(d, base - hmax - 100, 'US$ 120 MI', font(BAR, 70), al(GOLD, e), 340)
    ctext(d, base + 24, 'CUSTO', font(BAR, 40), al(PAPER, e * .75), 340)
    u = sm((t - R(97.3)) / 0.8); val = 14 * u; h = hmax * val / 120
    d.rectangle((610, base - hmax, 870, base), outline=al(PAPER, e * .25), width=4)
    d.rectangle((610, base - h, 870, base), fill=al(RED, e))
    ctext(d, base - h - 100, f'US$ {int(round(val))} MI', font(BAR, 70), al(RED, e * min(1, u * 4)), 740)
    ctext(d, base + 24, 'BILHETERIA MUNDIAL', font(BAR, 40), al(PAPER, e * .75), 740)
    d.line((120, base, 960, base), fill=al(PAPER, e * .6), width=4)

# ---------------- o milionário (ilustração) ----------------
def cena_milionario(t, t0):
    tl = t - t0; z = 1.04 + 0.08 * min(1, tl / 8.5)
    img = cover(RET['milionario'], W, FH, .5, .55 - 0.08 * min(1, tl / 8.5), z)
    fr = cheia(img)
    fecha = sm((t - R(108.6)) / 2.6)      # "peça por peça": a luz do lustre vai se fechando sobre ele
    if fecha > 0:
        _yy, _xx = np.ogrid[0:H, 0:W]; rad = lerp(1400, 430, fecha)
        m = np.clip((rad - np.sqrt((_xx - 560.0) ** 2 + ((_yy - 640.0) * 0.9) ** 2)) / 260, 0, 1).astype(np.float32)
        fr = (fr.astype(np.float32) * (0.12 + 0.88 * m)[..., None]).astype(np.uint8)
    return fr

# ---------------- card, pergunta, tela final ----------------
_CI = cv2.imread(V5 + 'card/card_vidas.png', cv2.IMREAD_UNCHANGED)
CHh = 1380; CW = int(round(CHh * _CI.shape[1] / _CI.shape[0]))
if CW > 1000: CW = 1000; CHh = int(round(CW * _CI.shape[0] / _CI.shape[1]))
_CR = cv2.resize(_CI, (CW, CHh), interpolation=cv2.INTER_AREA)
def cena_card(t, t0):
    fr = BGA.copy().astype(np.float32)
    e = eo((t - t0) / 0.6); tl = max(0, t - t0)
    sc = 0.95 + 0.05 * sm(tl / 10.0); cw, chh = int(CW * sc), int(CHh * sc)
    cr = cv2.resize(_CR, (cw, chh), interpolation=cv2.INTER_AREA)
    y0 = 175 + int(120 * (1 - e)) + (CHh - chh) // 3; x0 = (W - cw) // 2
    a = cr[..., 3:4].astype(np.float32) / 255 * e
    gl = 1.0 + 0.10 * (0.5 + 0.5 * math.sin(tl * 2.4)) * min(1, tl / 1.5)     # brilho pulsando no card
    fr[y0:y0 + chh, x0:x0 + cw] = np.clip(cr[..., :3].astype(np.float32) * gl, 0, 255) * a + fr[y0:y0 + chh, x0:x0 + cw] * (1 - a)
    return fr.astype(np.uint8)
CINEBLUR = cv2.imread(TV + 'assets/fundo_pergunta_cinema.png')
PERG = [['Se', 'o', 'mundo', 'dissesse'], ['não', 'pro', 'seu', 'sonho,'], ['qual', 'ficha', 'você'], ['empurraria', 'pra', 'mesa?']]
PERG_HL = {'qual', 'ficha'}
def perg_tempos(): return [R(a) for a, b, w in RW if 122.3 < a < 126.1]
def cena_perg(t, t0):
    fr = cover(CINEBLUR, W, H, .5, .5, 1.0 + 0.05 * sm((t - t0) / 9.0)); ts = perg_tempos()
    def dr(d, im):
        f = fw(FRA, 82, 700); y = 300; k = 0
        for ln in PERG:
            x = 540 - d.textlength(' '.join(ln), font=f) / 2
            for w_ in ln:
                a = min(1, max(0, (t - ts[min(k, len(ts) - 1)] + 0.06) / 0.16)); col = GOLD if w_ in PERG_HL else PAPER
                if a > 0:
                    d.text((x + 3, y + 4 + int(16 * (1 - a))), w_, font=f, fill=(0, 0, 0, int(160 * a)))
                    d.text((x, y + int(16 * (1 - a))), w_, font=f, fill=col + (int(255 * a),))
                x += d.textlength(w_ + ' ', font=f); k += 1
            y += 104
        tb = ts[-1] + 0.35
        for j, (txt, kind) in enumerate((("SI MESMO", 'si'), ("A FORTUNA", 'fortuna'), ("UMA IDEIA", 'ideia'))):
            a = eo((t - tb - 0.18 * j) / 0.3)
            if a <= 0: continue
            sc = (0.8 + 0.2 * a) * (1 + 0.025 * a * math.sin((t - tb) * 3 + j * 2.1)); bw, bh = int(600 * sc), int(112 * sc); cx = 540; cy = 860 + j * 142
            bg = {'si': (178, 30, 36), 'fortuna': (243, 236, 226), 'ideia': GOLD}[kind]; fg = (255, 245, 235) if kind == 'si' else INK
            d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), radius=bh // 2, fill=bg + (255,))
            chip(im, cx - bw // 2 + bh // 2 + 4, cy, bh * .46, kind)
            ctext(d, cy - int(38 * sc), txt, font(BAR, int(66 * sc)), fg + (255,), cx + 30)
        if t > tb + 0.6: ctext(d, 1290, "responde aqui nos comentários ↓", font(INTR, 34), (200, 190, 175, 255))
    return pil(fr, dr)
END_P = TV + 'assets/tela_final_clique.mp4'
ENDF = None
def tela_final(tl):
    global ENDF
    if ENDF is None:
        c = cv2.VideoCapture(END_P); ENDF = []
        while True:
            ok, f_ = c.read()
            if not ok: break
            ENDF.append(f_)
    return ENDF[min(len(ENDF) - 1, int(tl * 30))].copy()

# ---------------- roteiro de cenas ----------------
S = []
def add(t0, kind, **kw): S.append((t0, kind, kw))
CBR = 'Imagens: Branca de Neve e os Sete Anões · Disney (dublagem de 1938)'
CRK = 'Imagens: Rocky · United Artists'; CMG = 'Imagens: trailer oficial de Megalópolis · Lionsgate'
add(0, 'tri')      # abertura: tela dividida com os três em silhueta; cada um acende no próprio nome
add(T_CINE, 'cine')
import arte5; arte5.instala(globals())
import arte5b; arte5b.instala(globals())   # 2ª leva: ilustrações no lugar das cenas por código      # cenas de arte (redesenho de 21/12: nada literal; direção de arte por história)
# Disney (1937: art déco, lápis e papel)
add(R(0.0), 'arte', fn=abre_parte('estudio', 'ideia', 1900, 1937, R(0.0), R(2.82)))
add(R(3.86), 'arte', fn=cena_esboco)         # o esboço do castelo; as caricaturas rindo surgem das margens; o nanquim engole a folha
add(R(19.24), 'arte', fn=cena_casas)         # as janelas das duas casas apagam e a luz vai para o projetor
add(R(24.28), 'arte', fn=cena_banqueiro)     # subjetivo: a cor do filme nas lentes até o "sim"
add(R(34.32), 'clip', clip='branca', ini=1.0, moldura=True, cred=CBR)
# Stallone (1976: grão dos anos 70, Filadélfia)
add(R(39.82), 'arte', fn=abre_parte('escadaria', 'si', 1937, 1976, R(39.82), R(42.98)))
add(R(43.94), 'arte', fn=cena_quarto)        # o quartinho: o cachorro some e fica a coleira; dias e noites; folhas no chão
add(R(52.86), 'arte', fn=cena_maos)          # o cabo de guerra pelo roteiro; a mão do produtor some; a ficha das luvas cai
add(R(64.46), 'clip', clip='r_run', ini=0.5, moldura=True, cred=CRK)   # o treino real do Rocky ao amanhecer, emendando nos braços erguidos
add(R(69.68), 'clip', clip='r_arms', ini=4.0, moldura=True, cred=CRK)
add(R(72.98), 'clip', clip='r_dog', ini=7.6, fx=.55, fy=.55, cred=CRK)
# Coppola (2024: mármore e ouro)
add(R(76.40), 'arte', fn=abre_parte('cidade', 'fortuna', 1976, 2024, R(76.40), R(79.90)))
add(R(80.96), 'arte', fn=cena_diretoria)     # décadas diante da diretoria; a luz se apaga sobre a maquete em "quis"
add(R(86.68), 'arte', fn=cena_moedas)        # o vinho derrama moedas que ergueram a cidade; a cidade desaba; o placar
add(R(103.06), 'milionario')
add(R(111.62), 'card')
add(R(121.62), 'perg')
END_N = R(130.58) + 0.5
add(END_N, 'end')
END = END_N + 3.43
STARTS = [s[0] for s in S]
def cena(j, t):
    t0, kind, kw = S[j]
    if kind == 'mesa': return mesa_base(t)
    if kind == 'ret': return retrato_cheio(kw['nome'], t, t0)
    if kind == 'tri': return triptico(t)
    if kind == 'cine': return cena_cine(t, t0)
    if kind == 'card': return cena_card(t, t0)
    if kind == 'perg': return cena_perg(t, t0)
    if kind == 'end': return tela_final(t - t0)
    if kind == 'milionario': return cena_milionario(t, t0)
    if kind == 'clip':
        src = clipf(kw['clip'], t - t0, kw.get('rate', 1.0), kw.get('ini', 0.0))
        if kw.get('moldura'):      # fonte sem resolução para tela cheia: quadro nítido no tamanho certo sobre o próprio trecho desfocado
            bg = cv2.GaussianBlur(cv2.resize(cover(src, W // 6, H // 6, .5, .5, 1.0), (W, H)), (0, 0), 6)
            fr = escurece(bg, 0.62)
            fw_ = 1020; fh_ = int(round(src.shape[0] * fw_ / src.shape[1])); z_ = 1.0 + 0.03 * min(1, (t - t0) / 4)
            fg = cv2.resize(src, (int(fw_ * z_), int(fh_ * z_)), interpolation=cv2.INTER_AREA)
            fg = fg[(fg.shape[0] - fh_) // 2:(fg.shape[0] - fh_) // 2 + fh_, (fg.shape[1] - fw_) // 2:(fg.shape[1] - fw_) // 2 + fw_]
            y0_ = 700 - fh_ // 2; x0_ = (W - fw_) // 2
            sh_ = fr[y0_ + 14:y0_ + fh_ + 14, x0_ + 10:x0_ + fw_ + 10]; fr[y0_ + 14:y0_ + fh_ + 14, x0_ + 10:x0_ + fw_ + 10] = (sh_ * 0.35).astype(np.uint8)
            fr[y0_ - 3:y0_ + fh_ + 3, x0_ - 3:x0_ + fw_ + 3] = (60, 170, 225)
            fr[y0_:y0_ + fh_, x0_:x0_ + fw_] = fg
        else:
            fr = cheia(cover(src, W, FH, kw.get('fx', .5), kw.get('fy', .5), kw.get('zoom', 1.0) * (1.06 - 0.05 * min(1, (t - t0) / 4))))
        if kw.get('esc'): fr = escurece(fr, kw['esc'] * min(1, (t - t0) / 2.5))
        if kw.get('anos'):     # há quanto tempo o Coppola tenta: 1977 -> 2024
            u = sm((t - R(82.6)) / 1.4); yy = int(round(lerp(1977, 2024, u)))
            if t > R(82.4): fr = pill(fr, 540, 250, f'1977  –  {yy}', a=eo((t - R(82.4)) / 0.3), size=40)
    elif kind == 'arte':
        fr = kw['fn'](t)
    elif kind == 'anim':
        fr = tela_anim(kw['fn'], t)
    if kw.get('cred'): fr = credito(fr, kw['cred'])
    return fr
NOFADE = ('cine', 'end', 'ret', 'tri')
def frame(t):
    j = max(k for k, s in enumerate(STARTS) if s <= t)
    fr = cena(j, t)
    X = 0.3; kind = S[j][1]
    if j + 1 < len(S) and t > STARTS[j + 1] - X / 2 and S[j + 1][1] not in NOFADE and kind not in ('mesa', 'ret', 'tri'):
        a = sm((t - (STARTS[j + 1] - X / 2)) / X); fr = cv2.addWeighted(fr, 1 - a, cena(j + 1, t), a, 0)
    if j >= 1 and t < STARTS[j] + X / 2 and kind not in NOFADE and S[j - 1][1] not in ('mesa', 'ret', 'tri'):
        a = sm((t - (STARTS[j] - X / 2)) / X); fr = cv2.addWeighted(cena(j - 1, t), 1 - a, fr, a, 0)
    if kind == 'cine' and t < T_CINE + 0.25:
        a = sm((t - T_CINE) / 0.25); fr = cv2.addWeighted(triptico(T_CINE - 0.01), 1 - a, fr, a, 0)
    if kind == 'end': return fr
    if kind != 'cine': fr = topo(fr)
    if kind == 'perg' and t < R(126.7): return fr      # pergunta escrita na tela: sem legenda; o bordão volta a ter legenda
    y = 1600 if kind in ('cine', 'card', 'perg', 'tri') else 1290
    if kind in ('mesa',): y = 1290
    return legenda(fr, t, y)
EV = {'end': END, 'end_n': END_N, 'tg': T_G, 'tr': T_R, 'cine': T_CINE, 'dis': T_DIS, 'sta': T_STA, 'cop': T_COP, 'tri': T_TRI, 'push': T_PUSH, 'sem': T_SEM,
      'cenas': [(s[0], s[1], s[2].get('clip', '')) for s in S]}
if __name__ == '__main__':
    if os.environ.get('TESTT'):
        for t in map(float, os.environ['TESTT'].split(',')): cv2.imwrite(f'/tmp/v5_{t}.jpg', cv2.resize(frame(t), (360, 640)))
        raise SystemExit
    json.dump(EV, open(V5 + 'eventos5.json', 'w'), ensure_ascii=False, indent=1)
    out = sys.argv[1] if len(sys.argv) > 1 else V5 + 'v1_video.mp4'
    a_, b_ = int(os.environ.get('F0', 0)), int(os.environ.get('F1', int(END * FPS)))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a_, b_): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', END)
