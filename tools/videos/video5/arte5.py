# Vídeo 5 — cenas de arte (redesenho de 21/12/2026). Regra: nenhuma animação literal; cada cena nasce de uma ideia
# e tem a direção de arte da sua história (1937 art déco e lápis · 1976 grão dos anos 70 · 2024 mármore e ouro).
# Importado por video5.py depois das peças comuns (usa W, H, cover, pil, font, fw, ctext, al, eo, sm, ob, lerp, R, cores...).
import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter

def instala(g):
    """injeta as funções deste módulo no namespace do video5.py (para usar as peças comuns de lá)"""
    for k, v in list(globals().items()):
        if k not in ('instala',) and not k.startswith('__') and k not in g: g[k] = v
    exec(_CODIGO, g)

_CODIGO = r'''
ARTE = V5 + 'arte/'
def _ld(n):
    im = cv2.imread(ARTE + n + '.png'); return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
ART = {n: _ld(n) for n in ('estudio', 'escadaria', 'cidade', 'banqueiro', 'quarto_cao', 'quarto_coleira', 'diretoria')}
_rng0 = np.random.default_rng(3)
GRAO = [(_rng0.normal(0, 4.5, (H // 2, W // 2)).astype(np.float32)) for _ in range(6)]
def grao(fr, t, k=1.0):
    g = cv2.resize(GRAO[int(t * 6) % 6], (W, H), interpolation=cv2.INTER_LINEAR) * k      # grão leve, troca 6x por segundo (comprime bem)
    return np.clip(fr.astype(np.float32) + g[..., None], 0, 255).astype(np.uint8)
_vy, _vx = np.mgrid[0:H, 0:W].astype(np.float32)
VINH = (1 - 0.55 * (((_vx - 540) / 600) ** 2 + ((_vy - 860) / 1100) ** 2)).clip(0.25, 1)[..., None]
def vinheta(fr): return (fr.astype(np.float32) * VINH).astype(np.uint8)
def cena_img(n, t, t0, dur, z0=1.08, z1=1.0, fx0=.5, fx1=.5, fy0=.45, fy1=.45):
    k = sm((t - t0) / dur); src = ART[n]
    z = lerp(z0, z1, k); fx = lerp(fx0, fx1, k); fy = lerp(fy0, fy1, k)
    return cover(src, W, H, fx, fy, z)

# ---------------- fichas ilustradas (ChatGPT) ----------------
_CH = {}
def _chip_base(kind):
    if kind not in _CH:
        src = Image.open(ARTE + f'ficha_{kind}.png').convert('RGB')
        cx, cy, r = 612, 614, 584
        c = src.crop((cx - r, cy - r, cx + r, cy + r))
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).ellipse((2, 2, c.size[0] - 3, c.size[1] - 3), fill=255)
        c.putalpha(m.filter(ImageFilter.GaussianBlur(1.5))); _CH[kind] = c
    return _CH[kind]
def chip(im, cx, cy, r, kind, a=1.0, sx=1.0, rot=0.0):
    """cola a ficha ilustrada (raio r) no RGBA im; sx achata na horizontal (giro), rot em graus"""
    if a <= 0 or r < 2: return
    c = _chip_base(kind).resize((max(2, int(2 * r * max(0.02, sx))), int(2 * r)), Image.LANCZOS)
    if rot: c = c.rotate(rot, expand=True, resample=Image.BICUBIC)
    if a < 1: c.putalpha(c.getchannel('A').point(lambda p: int(p * a)))
    im.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))

def rgba(fr): return Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA')
def bgr(im): return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

# ---------------- abertura de cada mão: a época da história + o ano + a ficha com o emblema ----------------
def abre_parte(img, kind, a0, a1, t0, tch):
    def f(t):
        fr = cena_img(img, t, t0, 4.2, 1.12, 1.0, .5, .5, .40, .46)
        fr = escurece(fr, 0.42); fr = vinheta(fr)
        im = rgba(fr); d = ImageDraw.Draw(im)
        e = eo((t - t0) / 0.45); u = sm((t - t0 - 0.1) / 0.8); yy = int(round(lerp(a0, a1, u)))
        br = math.sin(max(0, t - t0 - 0.9) * 3.0) * 8 * min(1, max(0, t - t0 - 0.9))
        f_ = fw(FRA, 250, 700); s = str(yy); x = 540 - d.textlength(s, font=f_) / 2
        gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).text((x, 250 + 30 * (1 - e) + br), s, font=f_, fill=al(GOLD, 0.7 * e))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
        d.text((x, 250 + 30 * (1 - e) + br), s, font=f_, fill=al(GOLD, e))
        v = (t - tch) / 0.9
        if v > 0:      # a ficha cai girando e assenta de frente, com um clarão
            vv = min(1, v); ang = 5 * math.pi * (1 - (1 - vv) ** 3); sx = abs(math.cos(ang))
            cy = lerp(700, 930, ob(min(1, v * 1.25))); r = 215
            sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((540 - r * .85, 1135, 540 + r * .85, 1175), fill=(0, 0, 0, int(150 * min(1, v))))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
            fl = max(0, 1 - abs(v - 0.62) / 0.25)
            if fl > 0:
                hl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((540 - 330, 930 - 330, 540 + 330, 930 + 330), fill=(255, 220, 150, int(120 * fl)))
                im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(60)))
            chip(im, 540, cy, r, kind, min(1, v * 3), max(0.03, sx))
        return grao(bgr(im), t, 0.8)
    return f

# ---------------- DISNEY: o desenho do sonho cercado (lápis -> jornais -> nanquim -> casas que viram luz) ----------------
def _papel():
    rr = np.random.default_rng(11); n = rr.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 3), (W, H)) * 10
    base = np.zeros((H, W, 3), np.float32); base[:] = (34, 44, 58)          # papel escuro, sépia (BGR)
    fib = rr.normal(0, 1, (H, W)).astype(np.float32); fib = cv2.GaussianBlur(fib, (0, 0), 0.8) * 5
    return np.clip(base + (n + fib)[..., None], 0, 255).astype(np.uint8)
PAPEL = vinheta(_papel())
def _castelo():
    """o castelo do sonho em linhas (traço contínuo para o lápis desenhar)"""
    P = []
    def poly(pts): P.append([(x, y) for x, y in pts])
    bx, by = 540, 860
    poly([(250, by), (250, 610), (290, 610), (290, 580), (320, 580), (320, 610), (350, 610), (350, 580), (380, 580), (380, 610), (410, 610), (410, by)])
    poly([(670, by), (670, 610), (700, 610), (700, 580), (730, 580), (730, 610), (760, 610), (760, 580), (790, 580), (790, 610), (830, 610), (830, by)])
    poly([(410, by), (410, 520), (450, 520), (450, 330), (540, 170), (630, 330), (630, 520), (670, 520), (670, by)])
    poly([(250, 610), (330, 450), (410, 610)]); poly([(670, 610), (750, 450), (830, 610)])
    poly([(540, 170), (540, 110), (600, 128), (540, 146)])
    poly([(500, by), (500, 760), (540, 720), (580, 760), (580, by)])
    poly([(520, 400), (560, 400), (560, 460), (520, 460), (520, 400)])
    poly([(180, by), (900, by)])
    return P
CAST = _castelo()
_LEN = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p in CAST]; _TOT = sum(_LEN)
def desenha_castelo(d, frac, cor, w=5, glow=True):
    rest = frac * _TOT; tip = None
    for p, L in zip(CAST, _LEN):
        if rest <= 0: break
        acc = 0
        for a, b in zip(p, p[1:]):
            s = math.dist(a, b)
            if rest - acc <= 0: break
            k = min(1, (rest - acc) / s); e_ = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
            d.line([a, e_], fill=cor, width=w); tip = e_; acc += s
        rest -= L
    return tip
def _recorte(seed):
    rr = np.random.default_rng(seed); w, h = 300, 220
    im = Image.new('RGBA', (w, h), (228, 220, 198, 255)); d = ImageDraw.Draw(im)
    d.rectangle((14, 14, w - 14, 46), fill=(30, 26, 24, 255))                     # manchete (barra, sem texto legível)
    for c in range(3):
        x0 = 14 + c * ((w - 28) // 3)
        for k in range(9): d.line((x0 + 4, 62 + k * 16, x0 + (w - 28) // 3 - 8 - rr.integers(0, 22), 62 + k * 16), fill=(120, 112, 100, 255), width=4)
    return im
RECS = [_recorte(i) for i in range(5)]
REC_POS = [(300, 430, -14), (790, 380, 11), (420, 760, 8), (700, 800, -9), (540, 580, 4)]
def _mancha_r(ang, k):
    return 1 + 0.18 * math.sin(3 * ang + 1.3) + 0.12 * math.sin(7 * ang + 0.4) + 0.07 * math.sin(13 * ang + k)
CASAS = [(360, 1060), (720, 1060)]
LAMPADA = (900, 210)
def cena_desenho(t):
    im = rgba(PAPEL.copy()); d = ImageDraw.Draw(im)
    t0 = R(3.86)
    # um relógio fantasma girando além de uma hora atrás do desenho
    ang = 2 * math.pi * 1.25 * sm((t - t0) / 6.8)
    d.ellipse((540 - 430, 560 - 430, 540 + 430, 560 + 430), outline=(220, 190, 140, 34), width=3)
    for k in range(12):
        a = k * math.pi / 6; d.line((540 + 400 * math.sin(a), 560 - 400 * math.cos(a), 540 + 420 * math.sin(a), 560 - 420 * math.cos(a)), fill=(220, 190, 140, 40), width=4)
    d.line((540, 560, 540 + 380 * math.sin(ang), 560 - 380 * math.cos(ang)), fill=(220, 190, 140, 46), width=5)
    frac = eo((t - t0 - 0.2) / 6.4)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); tip = desenha_castelo(ImageDraw.Draw(L), frac, (240, 214, 160, 240), 5)
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(7))); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(2))); im.alpha_composite(L); d = ImageDraw.Draw(im)
    if tip and frac < 0.995:
        gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((tip[0] - 26, tip[1] - 26, tip[0] + 26, tip[1] + 26), fill=(255, 210, 120, 200))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    # "a loucura do Disney": os recortes de jornal caem por cima do desenho
    for k, (rc, (x, y, rot)) in enumerate(zip(RECS, REC_POS)):
        v = (t - R(10.95) - 0.38 * k) / 0.45
        if v <= 0: continue
        vv = min(1, v); sc = lerp(1.6, 1.0, eo(vv)); rr_ = rot + (1 - eo(vv)) * 25 * (1 if k % 2 else -1)
        c = rc.resize((int(rc.width * sc), int(rc.height * sc))).rotate(rr_, expand=True, resample=Image.BICUBIC)
        if vv < 1: c.putalpha(c.getchannel('A').point(lambda p: int(p * eo(vv))))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.alpha_composite(Image.new('RGBA', c.size, (0, 0, 0, 90)), (int(x - c.width / 2 + 10), int(y - c.height / 2 + 14)))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        wob = math.sin((t - R(10.95)) * 2.2 + k) * 2 if t < R(14.4) else 0
        im.alpha_composite(c.rotate(wob, resample=Image.BICUBIC, expand=False) if wob else c, (int(x - c.width / 2), int(y - c.height / 2)))
    # o orçamento: o nanquim se espalha e engole a folha (o castelo ainda brilha por baixo)
    v = sm((t - R(14.5)) / 4.6)
    if v > 0:
        ink = Image.new('RGBA', im.size, (0, 0, 0, 0)); di = ImageDraw.Draw(ink)
        rad = 40 + 760 * v; pts = [(540 + rad * _mancha_r(a, t * 0.3) * math.cos(a), 620 + rad * 1.15 * _mancha_r(a + 2, t * 0.3) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 120)]
        di.polygon(pts, fill=(18, 10, 14, 238))
        for k in range(14):
            a = k * 0.45 + 0.3; rr = rad * (1.05 + 0.25 * ((k * 37) % 10) / 10); s_ = 10 + (k * 13) % 26
            di.ellipse((540 + rr * math.cos(a) - s_, 620 + rr * 1.1 * math.sin(a) - s_, 540 + rr * math.cos(a) + s_, 620 + rr * 1.1 * math.sin(a) + s_), fill=(18, 10, 14, 230))
        im.alpha_composite(ink.filter(ImageFilter.GaussianBlur(1.2))); d = ImageDraw.Draw(im)
        if v > 0.3: desenha_castelo(d, 1.0, (240, 196, 60, int(150 * min(1, (v - 0.3) / 0.4))), 4)
    # as casas hipotecadas: as janelas acesas viram luz e escorrem para a lâmpada do projetor
    ca = eo((t - R(19.0)) / 0.6)
    if ca > 0:
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
        lamp = sm((t - R(19.6)) / 4.4)
        for k, (hx, hy) in enumerate(CASAS):
            tk = R(19.44) if k == 0 else R(20.96); lit = 1 - sm((t - tk) / 0.6)
            do.polygon([(hx - 110, hy), (hx - 110, hy - 120), (hx, hy - 200), (hx + 110, hy - 120), (hx + 110, hy)], outline=al((236, 214, 170), ca), width=4)
            do.rectangle((hx - 36, hy - 100, hx + 36, hy - 40), fill=al((255, 205, 110), 0.15 + 0.85 * lit * ca), outline=al((236, 214, 170), ca), width=3)
            u = (t - tk) / 1.6
            if 0 < u < 1:      # a luz da janela sobe em curva até a lâmpada
                uu = eo(u); px = lerp(hx, LAMPADA[0], uu); py = lerp(hy - 70, LAMPADA[1], uu) - 260 * math.sin(math.pi * uu)
                do.ellipse((px - 22, py - 22, px + 22, py + 22), fill=(255, 210, 120, 230))
        lx, ly = LAMPADA; rl = 30 + 70 * lamp
        do.ellipse((lx - rl, ly - rl, lx + rl, ly + rl), fill=(255, 215, 140, int(60 + 180 * lamp)))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2))); im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(26)))
        if lamp > 0.4:      # o feixe do projetor começa a sair: ponte para a sala escura do banqueiro
            bm = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(bm).polygon([(lx, ly), (-200, 1500), (300, 1700)], fill=(255, 215, 150, int(90 * (lamp - 0.4) / 0.6)))
            im.alpha_composite(bm.filter(ImageFilter.GaussianBlur(40)))
    return grao(bgr(im), t, 0.7)

# ---------------- o banqueiro: subjetivo, a cor do filme invadindo a sala até o "sim" ----------------
LENTES = [(430, 373), (606, 373)]
def cena_banqueiro(t):
    t0 = R(24.28); tl = t - t0
    base = ART['banqueiro'].astype(np.float32)
    calor = sm((t - R(29.6)) / 4.2)                         # o "sim": a sala esquenta e ganha cor
    fl = 0.93 + 0.05 * math.sin(t * 19) + 0.03 * math.sin(t * 7.3)
    fr = base * (fl * (0.85 + 0.25 * calor))
    if calor > 0:
        gray = fr.mean(axis=2, keepdims=True); fr = gray + (fr - gray) * (1 + 0.6 * calor)
        fr[..., 2] += 30 * calor; fr[..., 1] += 12 * calor
    im = Image.fromarray(cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    cores = [(255, 70, 60), (255, 210, 60), (70, 140, 255), (255, 120, 200)]
    for j, (lx, ly) in enumerate(LENTES):        # as cores do filme passando nas lentes
        for k in range(3):
            c = cores[(int(tl * 2.3) + j + k) % 4]; ph = tl * 3 + k * 2.1 + j
            ox, oy = 18 * math.sin(ph), 12 * math.cos(ph * 1.3)
            do.ellipse((lx + ox - 30, ly + oy - 24, lx + ox + 30, ly + oy + 24), fill=c + (int(110 + 60 * calor),))
    rr = np.random.default_rng(5)
    for k in range(60):                          # poeira no feixe do projetor
        px = rr.uniform(500, 1080); py0 = rr.uniform(0, 900); vy = rr.uniform(-20, 20)
        px = (px - tl * rr.uniform(10, 40)) % 1080; py = (py0 + tl * vy) % 900
        if px < 560 + (900 - py) * 0.0: continue
        s_ = rr.uniform(1.5, 4); do.ellipse((px - s_, py - s_, px + s_, py + s_), fill=(255, 230, 180, int(rr.uniform(60, 160))))
    if calor > 0:                                # a luz dourada se espalha a partir do projetor
        do.ellipse((1080 - 1400 * calor, -700 * calor, 1080 + 600, 300 + 900 * calor), fill=(255, 200, 110, int(70 * calor)))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(9)))
    fr = bgr(im)
    k = sm(tl / 10.0); fr = cover(fr, W, H, lerp(.5, .46, k), lerp(.45, .30, k), lerp(1.0, 1.16, k))
    return grao(vinheta(fr), t, 0.6)

# ---------------- STALLONE: o quartinho (106 dólares, o cachorro, 3 dias e meio) ----------------
FOLHAS = [(np.random.default_rng(40 + k).uniform(60, 1020), np.random.default_rng(80 + k).uniform(-25, 25)) for k in range(14)]
def cena_quarto(t):
    t0 = R(43.94); tl = t - t0
    a = ART['quarto_cao'].astype(np.float32); b = ART['quarto_coleira'].astype(np.float32)
    x = sm((t - R(47.5)) / 1.6)                  # "vendeu o próprio cachorro": o cachorro some, fica a coleira
    fr = a * (1 - x) + b * x
    dias = (t - R(50.18)) / 2.6                  # 3 dias e meio: dia e noite passando pela janela
    if 0 < dias < 1.15:
        ph = math.sin(dias * 3.5 * 2 * math.pi)
        tint = np.array([40, 10, -30], np.float32) if ph > 0 else np.array([-35, -25, -10], np.float32)
        fr = fr + tint * abs(ph) * 0.8 * min(1, (1.15 - dias) * 4)
    fr = np.clip(fr * (0.96 + 0.04 * math.sin(t * 13)), 0, 255).astype(np.uint8)
    fr = cover(fr, W, H, .5, lerp(.5, .58, sm(tl / 9)), lerp(1.04, 1.14, sm(tl / 9)))
    return grao(vinheta(fr), t, 1.1)

# ---------------- STALLONE: o palco (o holofote procura um astro, o cheque, e volta para ele) ----------------
def _palco_base():
    fr = np.zeros((H, W, 3), np.float32)
    for x in range(0, W, 6):
        v = 0.5 + 0.5 * math.sin(x / 34.0); fr[:, x:x + 6] = (18 + 10 * v, 14 + 6 * v, 60 + 40 * v)     # cortina vermelha (BGR)
    fr[1250:] = (14, 18, 26)
    for y in range(1250, H): fr[y] *= 0.6 + 0.4 * (y - 1250) / (H - 1250)
    return vinheta(np.clip(fr, 0, 255).astype(np.uint8))
PALCO = _palco_base()
def _silhueta(d, cx, base, alt, cor, astro=False):
    hr = alt * 0.075; d.ellipse((cx - hr, base - alt, cx + hr, base - alt + 2 * hr), fill=cor)
    d.polygon([(cx - alt * 0.16, base), (cx - alt * 0.13, base - alt * 0.78), (cx, base - alt * 0.84), (cx + alt * 0.13, base - alt * 0.78), (cx + alt * 0.16, base)], fill=cor)
    if astro:     # chapéu e brilho de estrela de cinema
        d.rectangle((cx - hr * 1.4, base - alt - hr * 0.3, cx + hr * 1.4, base - alt + hr * 0.15), fill=cor)
        d.rectangle((cx - hr * 0.9, base - alt - hr * 1.5, cx + hr * 0.9, base - alt), fill=cor)
WRITER = (300, 1250, 330); ASTRO = (800, 1250, 620)
def cena_palco(t):
    im = rgba(PALCO.copy())
    t0 = R(52.86)
    # para onde o holofote aponta: procura, para no astro, depois volta para o escritor ("ou ele mesmo")
    p1 = sm((t - t0 - 0.2) / 1.8); p2 = sm((t - R(61.5)) / 0.9)
    tx = lerp(lerp(140, ASTRO[0], p1), WRITER[0], p2)
    tx += math.sin((t - t0) * 2.1) * 40 * (1 - p1)
    bm = Image.new('RGBA', im.size, (0, 0, 0, 0)); db = ImageDraw.Draw(bm)
    db.polygon([(540 - 40, -20), (540 + 40, -20), (tx + 230, 1270), (tx - 230, 1270)], fill=(255, 236, 190, 70))
    db.ellipse((tx - 250, 1215, tx + 250, 1300), fill=(255, 236, 190, 120))
    im.alpha_composite(bm.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    lit_w = max(0, 1 - abs(tx - WRITER[0]) / 260); lit_a = max(0, 1 - abs(tx - ASTRO[0]) / 260)
    astro_a = 1 - sm((t - R(61.6)) / 0.8)
    _silhueta(d, *WRITER[:2], WRITER[2] * (1 + 0.5 * p2), al((8, 6, 6) if lit_w < .3 else (40, 30, 24), 1))
    if astro_a > 0: _silhueta(d, *ASTRO[:2], ASTRO[2], al((8, 6, 6) if lit_a < .3 else (46, 34, 26), astro_a), astro=True)
    if lit_a > 0.6 and astro_a > 0:     # o brilho de astro
        gx, gy = ASTRO[0] + 60, ASTRO[1] - ASTRO[2] - 30; s = 34 * (0.7 + 0.3 * math.sin((t - t0) * 6))
        d.polygon([(gx, gy - s), (gx + s * .25, gy - s * .25), (gx + s, gy), (gx + s * .25, gy + s * .25), (gx, gy + s), (gx - s * .25, gy + s * .25), (gx - s, gy), (gx - s * .25, gy - s * .25)], fill=al((255, 236, 170), lit_a * astro_a))
    # o cheque desce no holofote do astro e é rasgado; a ficha SI MESMO cai sobre o escritor
    ec = eo((t - R(56.3)) / 0.6)
    if ec > 0 and t < R(63.8):
        rip = (t - R(60.58)) / 0.5
        def cheque(x0, y0, side, ang, a):
            pg = Image.new('RGBA', (760, 340), (0, 0, 0, 0)); g = ImageDraw.Draw(pg)
            g.rounded_rectangle((0, 0, 760, 340), radius=16, fill=(214, 232, 214, 255)); g.rectangle((0, 0, 760, 60), fill=(60, 110, 80, 255))
            g.text((26, 10), 'PAGUE-SE A', font=font(BAR, 38), fill=(230, 240, 230, 255))
            g.text((34, 96), 'SYLVESTER STALLONE', font=font(BAR, 50), fill=(40, 50, 44, 255))
            for k in range(3): g.line((34, 200 + k * 40, 500 - k * 120, 200 + k * 40), fill=(150, 170, 150, 255), width=3)
            g.line((420, 300, 720, 300), fill=(60, 80, 70, 255), width=3)
            if side == 'L': pg = pg.crop((0, 0, 380, 340))
            elif side == 'R': pg = pg.crop((380, 0, 760, 340))
            pg = pg.rotate(ang, expand=True, resample=Image.BICUBIC)
            fade = a * (1 - sm((t - R(62.6)) / 1.0))
            if fade < 1: pg.putalpha(pg.getchannel('A').point(lambda p: int(p * fade)))
            im.alpha_composite(pg, (int(x0 - pg.width / 2), int(y0 - pg.height / 2)))
        if rip <= 0: cheque(560, 560 - 80 * (1 - ec), None, -4, ec)
        else:      # rasgado: as metades voam para os lados e somem antes da ficha cair
            v = eo(min(1, rip)); dr = max(0, rip - 0.6)
            sai = 1 - sm((t - R(60.9)) / 0.6)
            cheque(560 - 190 - 260 * dr * dr - 40 * v, 580 + 40 * v + 220 * dr * dr, 'L', 14 * v + 30 * dr, sai)
            cheque(560 + 190 + 260 * dr * dr + 40 * v, 580 + 60 * v + 220 * dr * dr, 'R', -16 * v - 30 * dr, sai)
    u = (t - R(61.5)) / 0.7
    if u > 0:
        pul = 1 + 0.03 * math.sin(max(0, t - R(62.3)) * 5)
        chip(im, WRITER[0], lerp(-200, 540, ob(min(1, u))), 150 * pul, 'si', 1.0, max(0.05, abs(math.cos(3 * math.pi * (1 - (1 - min(1, u)) ** 3)))))
    return grao(bgr(im), t, 1.0)

# ---------------- STALLONE: a escadaria em linhas douradas, cada degrau um dia, até os braços erguidos ----------------
def cena_degraus(t):
    t0 = R(64.46); tl = t - t0
    fr = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    fr[..., 0] = 60 * (1 - yy) + 20; fr[..., 1] = 40 + 40 * yy; fr[..., 2] = 30 + 150 * yy     # amanhecer: azul em cima, laranja embaixo (BGR)
    im = rgba(vinheta(np.clip(fr, 0, 255).astype(np.uint8))); d = ImageDraw.Draw(im)
    N = 28; top, bot = 330, 1240
    sol = sm((t - R(68.6)) / 1.0)
    if sol > 0:
        gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((540 - 420, top - 420, 540 + 420, top + 420), fill=(255, 210, 130, int(150 * sol)))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(70))); d = ImageDraw.Draw(im)
    def degrau_y(i): k = i / N; return bot - (bot - top) * (1 - (1 - k) ** 1.6)
    def larg(i): return lerp(980, 360, i / N)
    prog = sm(tl / 4.7) * N
    for i in range(N + 1):
        y = degrau_y(i); w2 = larg(i) / 2; aceso = i <= prog
        d.line((540 - w2, y, 540 + w2, y), fill=al(GOLD, 0.95 if aceso else 0.22), width=4 if aceso else 2)
    d.line((540 - larg(0) / 2, bot, 540 - larg(N) / 2, top), fill=al(GOLD, .35), width=2); d.line((540 + larg(0) / 2, bot, 540 + larg(N) / 2, top), fill=al(GOLD, .35), width=2)
    i = min(N, prog); y = degrau_y(i); alt = lerp(220, 90, i / N); cx = 540
    passo = math.sin(tl * 14) * (1 if i < N else 0)
    cor = al((12, 8, 10), 1)
    hr = alt * .09; d.ellipse((cx - hr, y - alt, cx + hr, y - alt + 2 * hr), fill=cor)
    d.line((cx, y - alt + 2 * hr, cx, y - alt * .45), fill=cor, width=int(max(3, alt * .09)))
    d.line((cx, y - alt * .45, cx - alt * .16 * (1 + passo * .5), y), fill=cor, width=int(max(3, alt * .08)))
    d.line((cx, y - alt * .45, cx + alt * .16 * (1 - passo * .5), y), fill=cor, width=int(max(3, alt * .08)))
    braco = sm((t - R(68.9)) / 0.4)      # no topo, os braços sobem
    for sg in (-1, 1):
        ax = cx + sg * alt * lerp(.2, .18, braco); ay = lerp(y - alt * .45, y - alt * 1.12, braco)
        d.line((cx, y - alt * .8, ax, ay), fill=cor, width=int(max(3, alt * .07)))
    return grao(bgr(im), t, 1.2)

# ---------------- COPPOLA: a diretoria apaga a luz sobre a maquete ----------------
def cena_diretoria(t):
    t0 = R(80.96); tl = t - t0
    base = ART['diretoria'].astype(np.float32)
    apaga = sm((t - R(85.6)) / 1.0)
    base = base * (0.94 + 0.06 * math.sin(t * 9) * (1 - apaga))       # o lustre tremula enquanto eles hesitam
    m = np.zeros(base.shape[:2], np.float32); cv2.ellipse(m, (520, 560), (420, 300), 0, 0, 360, 1.0, -1); m = cv2.GaussianBlur(m, (0, 0), 60)[..., None]
    fr = base * (1 - 0.75 * apaga * m) * (1 - 0.25 * apaga)
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    fr = cover(fr, W, H, lerp(.5, .52, sm(tl / 5.7)), lerp(.46, .38, sm(tl / 5.7)), lerp(1.22, 1.0, sm(tl / 5.7)))
    return grao(vinheta(fr), t, 0.7)

# ---------------- COPPOLA: o vinho vira moedas, as moedas erguem a cidade, a cidade vira pó; o placar ----------------
def _marmore():
    rr = np.random.default_rng(9); fr = np.zeros((H, W, 3), np.float32); fr[:] = (22, 24, 30)
    n = cv2.resize(cv2.GaussianBlur(rr.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 2), (W, H)) * 8
    fr += n[..., None]
    im = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    for k in range(9):       # veios dourados do mármore
        x, y = rr.uniform(0, W), rr.uniform(0, H); pts = [(x, y)]
        for j in range(40): x += rr.normal(6, 10); y += rr.normal(10, 14); pts.append((x, y))
        d.line(pts, fill=(200, 160, 70, 46), width=2)
    return vinheta(cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR))
MARM = _marmore()
def _cidade_pecas():
    """a cidade dourada em peças (para subir com as moedas e cair em pó)"""
    rr = np.random.default_rng(17); P = []; base = 1180
    xs = np.linspace(120, 960, 15)
    for k, x in enumerate(xs):
        tipo = k % 5; w = rr.uniform(46, 70)
        if tipo == 0: h = rr.uniform(330, 520); P.append(('torre', x, w * .7, h))
        elif tipo == 1: h = rr.uniform(160, 240); P.append(('cupula', x, w * 1.4, h))
        elif tipo == 2: h = rr.uniform(220, 320); P.append(('colunas', x, w * 1.3, h))
        elif tipo == 3: h = rr.uniform(380, 600); P.append(('torre', x, w * .6, h))
        else: h = rr.uniform(180, 260); P.append(('arco', x, w * 1.5, h))
    return P, base
CID, CBASE = _cidade_pecas()
FICA = 7          # a peça que sobra depois da bilheteria (1 de 15, perto da proporção 14 de 120)
def _peca(d, tipo, x, w, h, cor, base):
    if tipo == 'torre': d.polygon([(x - w / 2, base), (x - w / 2, base - h * .8), (x, base - h), (x + w / 2, base - h * .8), (x + w / 2, base)], fill=cor)
    elif tipo == 'cupula': d.rectangle((x - w / 2, base - h * .55, x + w / 2, base), fill=cor); d.chord((x - w / 2, base - h, x + w / 2, base - h * .1), 180, 360, fill=cor)
    elif tipo == 'colunas':
        d.rectangle((x - w / 2 - 8, base - h, x + w / 2 + 8, base - h + 18), fill=cor)
        for j in range(4): cx = x - w / 2 + j * w / 3; d.rectangle((cx - 6, base - h + 18, cx + 6, base), fill=cor)
    else: d.rectangle((x - w / 2, base - h, x + w / 2, base), fill=cor); d.chord((x - w / 4, base - h * .7, x + w / 4, base - h * .7 + w / 2 * 1.6), 180, 360, fill=(22, 24, 30, 255))
GARRAFA = (250, 380)
def cena_vinho(t):
    im = rgba(MARM.copy()); d = ImageDraw.Draw(im); t0 = R(86.68)
    # a garrafa inclina mais à medida que esvazia
    inc = lerp(-40, -110, sm((t - t0) / 9.0)) ; fim = sm((t - R(95.4)) / 0.6)
    gx, gy = GARRAFA
    gb = Image.new('RGBA', (360, 160), (0, 0, 0, 0)); g = ImageDraw.Draw(gb)
    g.rounded_rectangle((0, 20, 250, 140), radius=40, fill=(34, 70, 40, 255)); g.rectangle((240, 55, 340, 105), fill=(34, 70, 40, 255))
    g.rectangle((80, 40, 170, 120), fill=(236, 224, 196, 255)); g.rectangle((330, 52, 352, 108), fill=(150, 30, 34, 255))
    gb = gb.rotate(inc, expand=True, resample=Image.BICUBIC)
    alpha = 1 - sm((t - R(96.2)) / 0.8)
    if alpha < 1: gb.putalpha(gb.getchannel('A').point(lambda p: int(p * alpha)))
    im.alpha_composite(gb, (int(gx - gb.width / 2), int(gy - gb.height / 2)))
    bx = gx + 150 * math.cos(math.radians(-inc)); by = gy + 150 * math.sin(math.radians(-inc))     # boca da garrafa
    # moedas caindo: o jorro afina até as últimas gotas
    rr = np.random.default_rng(2)
    taxa_fim = R(95.6)
    for k in range(160):
        tk = t0 + 0.3 + k * 0.055
        if tk > taxa_fim and k % 6: continue
        v = t - tk
        if v <= 0 or v > 1.6: continue
        x = bx + rr.uniform(-6, 6) + v * rr.uniform(30, 90); y = by + 600 * v * v + 80 * v
        if y > CBASE - 30: continue
        s_ = rr.uniform(9, 14) * (0.4 + 0.6 * abs(math.cos(v * 9 + k)))
        d.ellipse((x - s_, y - 9, x + s_, y + 9), fill=(240, 196, 60, 255), outline=(150, 110, 30, 255))
    # a cidade sobe com as moedas; depois desmancha em pó e sobra só uma peça
    cres = sm((t - R(87.6)) / 6.0); cai = sm((t - R(96.4)) / 3.0)
    ouro = (236, 190, 70)
    for k, (tipo, x, w, h) in enumerate(CID):
        ordem = (k * 7) % len(CID) / len(CID)
        hh = h * min(1, max(0, (cres - ordem * 0.6) / 0.4))
        if hh <= 26: continue
        if k != FICA and cai > 0:
            q = min(1, max(0, (cai - ordem * 0.4) / 0.6))
            a = 1 - q
            if a <= 0:
                continue
            for j in range(10):      # pó caindo
                px = x + (j - 5) * w * 0.12 + math.sin(j * 3 + k) * 10; py = CBASE - hh * (1 - j / 10) + q * 300 * (1 + j * 0.1)
                d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=al(ouro, a * 0.8))
            _peca(d, tipo, x, w, hh * (1 - 0.5 * q), al(ouro, a), CBASE + q * 60)
        else:
            _peca(d, tipo, x, w, hh, al(ouro, 1.0), CBASE)
    d.line((60, CBASE, 1020, CBASE), fill=al(ouro, .6), width=4)
    # o placar: as três fichas sobre as ruínas; a da fortuna racha
    for k, kind in enumerate(('ideia', 'si', 'fortuna')):
        cx = 220 + k * 320; u = eo((t - R(99.95) - 0.12 * k) / 0.45)
        if u <= 0: continue
        cy = 700 + 40 * (1 - u)
        if kind != 'fortuna':
            g_ = 0.5 + 0.5 * math.sin((t - R(99.95)) * 3 + k)
            hl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((cx - 170, cy - 170, cx + 170, cy + 170), fill=(255, 210, 120, int((50 + 60 * g_) * u)))
            im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(30)))
            chip(im, cx, cy, 125, kind, u)
        else:
            c = sm((t - R(100.6)) / 0.5); dx = 38 * c; dy = 110 * c * c
            base_ = _chip_base(kind).resize((250, 250), Image.LANCZOS)
            for side, sg in (('L', -1), ('R', 1)):
                pg = base_.crop((0, 0, 125, 250)) if side == 'L' else base_.crop((125, 0, 250, 250))
                pg = pg.rotate(-sg * 18 * c, expand=True, resample=Image.BICUBIC)
                if u < 1: pg.putalpha(pg.getchannel('A').point(lambda p: int(p * u)))
                im.alpha_composite(pg, (int(cx + (sg - 1) * 62 + sg * dx - (pg.width - 125) / 2), int(cy - pg.height / 2 + dy)))
        d = ImageDraw.Draw(im)
    return grao(bgr(im), t, 0.6)
'''
