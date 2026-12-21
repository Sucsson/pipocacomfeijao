# Peças visuais comuns dos vídeos do Pipoca com Feijão (extraídas dos vídeos 4 e 5).
# uso:  import sys; sys.path.insert(0, '<repo>/tools/videos/lib'); from pcf_visual import *
#       topo(fr, sessao=6); legenda(fr, t, CH, y=1290); pill(...); cheia(img); tela_anim(draw, t) ...
import os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TV = os.path.join(REPO, 'tools', 'videos') + '/'
ASSETS = TV + 'assets/'
FD = os.path.join(REPO, 'public', 'fonts') + '/'
BAR = FD + 'barlow-condensed-latin-800-normal.woff2'; BARB = FD + 'barlow-condensed-latin-700-normal.woff2'
FRA = FD + 'fraunces-latin-opsz-normal.woff2'; INTR = FD + 'inter-latin-400-normal.woff2'; INTB = FD + 'inter-latin-700-normal.woff2'

# paleta da casa (RGB)
GOLD = (240, 196, 60); PAPER = (243, 231, 207); RED = (214, 40, 44); INK = (22, 16, 14); CREAM = (244, 234, 214)

# ---------------- fontes ----------------
_FC = {}
def font(p, s):
    if (p, s) not in _FC: _FC[(p, s)] = ImageFont.truetype(p, s)
    return _FC[(p, s)]
def fw(p, s, w):
    """Fonte variável (Fraunces) com peso w."""
    k = (p, s, w)
    if k not in _FC:
        f = ImageFont.truetype(p, s)
        try: f.set_variation_by_axes([min(144, s), w])
        except Exception: pass
        _FC[k] = f
    return _FC[k]

# ---------------- curvas de movimento ----------------
def cl(x): return min(1, max(0, x))
def sm(x): x = cl(x); return x * x * (3 - 2 * x)                     # suave nas duas pontas
def eo(x): x = cl(x); return 1 - (1 - x) ** 3                         # sai rápido, assenta devagar
def ob(x): x = cl(x); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2   # passa do ponto e volta
def mola(x, amort=6.0, freq=2.2):
    """Mola amortecida: 0 -> 1 com balanço que some (para entradas vivas, no lugar de 'aparecer')."""
    if x <= 0: return 0.0
    return 1 - np.exp(-amort * x) * np.cos(2 * np.pi * freq * x)
def lerp(a, b, k): return a + (b - a) * k
def al(c, a): return tuple(c[:3]) + (int(255 * cl(a)),)

# ---------------- texto ----------------
def ctext(d, y, s, f, fill, cx=540): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)
def money(v): return f'{int(round(v)):,}'.replace(',', '.')

# ---------------- composição ----------------
def pil(fr, fn):
    """Desenha com PIL (RGBA) por cima de um quadro OpenCV (BGR)."""
    pim = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov), ov); pim = Image.alpha_composite(pim, ov)
    return cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR)

def topo(fr, sessao):
    """Marca no topo: PIPOCA COM FEIJÃO · SESSÃO 00X (vai em todas as cenas, inclusive tela cheia)."""
    reg = fr[:170]
    pim = Image.fromarray(cv2.cvtColor(reg, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(170): d.line((0, k, W, k), fill=(8, 6, 6, int(110 * (1 - k / 170) ** 1.6)))
    d.line((60, 99, 1020, 99), fill=(255, 245, 230, 70), width=2)
    f = font(BAR, 30)
    def sp(x, y, s, col):
        for c in s: d.text((x, y), c, font=f, fill=col); x += f.getlength(c) + 6
    sp(62, 114, "PIPOCA COM FEIJÃO", GOLD + (255,)); s_ = f"SESSÃO {int(sessao):03d}"; w_ = sum(f.getlength(c) + 6 for c in s_) - 6
    sp(1020 - w_, 114, s_, PAPER + (150,))
    fr[:170] = cv2.cvtColor(np.array(Image.alpha_composite(pim, ov).convert('RGB')), cv2.COLOR_RGB2BGR); return fr

def pill(fr, cx, cy, txt, a=1.0, size=34, bg=GOLD, fg=(25, 18, 14)):
    """Etiqueta em pílula. Lembrete: nunca repetir o que a narração ou a imagem já dizem."""
    if a <= 0: return fr
    def dr(d, im):
        f = font(BAR, size); sp = 3; tw = sum(f.getlength(c) + sp for c in txt) - sp; w_ = tw + 60; x0 = cx - w_ / 2; y0 = cy - size * 0.88
        d.rounded_rectangle((x0, y0, x0 + w_, y0 + size * 1.82), radius=10, fill=bg + (int(255 * a),))
        x = x0 + 30
        for c in txt: d.text((x, y0 + size * 0.26), c, font=f, fill=fg + (int(255 * a),)); x += f.getlength(c) + sp
    return pil(fr, dr)

def credito(fr, txt, y=1202):
    """Crédito discreto de trechos de filmes e trailers."""
    def dr(d, im):
        f = font(INTR, 21); tw = d.textlength(txt, font=f); d.text((1010 - tw, y), txt, font=f, fill=(200, 188, 165, 170))
    return pil(fr, dr)

def cover(src, w, h, fx=0.5, fy=0.5, zoom=1.0):
    """Recorta e escala como CSS object-fit: cover, com ponto focal (fx, fy) e zoom."""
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
    """Tela cheia (img 1080x1560) que se dissolve no escuro embaixo, onde fica a legenda."""
    fr = np.empty((H, W, 3), np.float32); fr[:] = np.array([14, 11, 12], np.float32)
    fr[:FH] = img_full.astype(np.float32) * FULLA + fr[:FH] * (1 - FULLA)
    return fr.astype(np.uint8)
def ken_burns(src, tl, dur, z0=1.0, z1=1.08, fx0=.5, fx1=.5, fy0=.5, fy1=.5):
    """Movimento lento de câmera numa imagem parada (nunca deixar ilustração estática)."""
    k = sm(tl / max(dur, 1e-6))
    return cover(src, W, FH, lerp(fx0, fx1, k), lerp(fy0, fy1, k), lerp(z0, z1, k))
def escurece(img, k): return (img.astype(np.float32) * (1 - k)).astype(np.uint8)
def grade_cor(fr, quente=0.06, contraste=1.05, vinheta=0.25):
    """Grade única para unir trechos de origens diferentes: puxa para o quente da casa e fecha as bordas."""
    f = fr.astype(np.float32)
    f[..., 2] *= 1 + quente; f[..., 0] *= 1 - quente      # BGR: mais vermelho, menos azul
    f = (f - 128) * contraste + 128
    if vinheta:
        f *= (1 - vinheta * ((_vx / 540) ** 2 + (_vy / 960) ** 2) / 2)[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)
_vy, _vx = np.mgrid[-960:960, -540:540].astype(np.float32)

# ---------------- trechos de vídeo ----------------
_CL = {}
def clip(path):
    """Carrega um trecho inteiro na memória (JPEG) uma vez só."""
    if path not in _CL:
        c = cv2.VideoCapture(path); out = []
        while True:
            ok, f_ = c.read()
            if not ok: break
            out.append(cv2.imencode('.jpg', f_, [cv2.IMWRITE_JPEG_QUALITY, 94])[1])
        _CL[path] = out
    return _CL[path]
def clipf(path, tl, rate=1.0, ini=0.0, fps=30):
    fr_ = clip(path); n = int(min(len(fr_) - 1, max(0, (ini + tl * rate) * fps))); return cv2.imdecode(fr_[n], cv2.IMREAD_COLOR)

# ---------------- fundos fixos ----------------
_BGA = None
def tela_anim(draw, t):
    """Fundo quente das animações (nunca preto chapado) + desenho draw(d, im, t)."""
    global _BGA
    if _BGA is None: _BGA = cv2.imread(ASSETS + 'fundo_quente_animacoes.png')
    pim = Image.fromarray(cv2.cvtColor(_BGA, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0))
    draw(ImageDraw.Draw(ov), ov, t); pim = Image.alpha_composite(pim, ov)
    return cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR)
def fundo_pergunta(): return cv2.imread(ASSETS + 'fundo_pergunta_cinema.png')
def sala_cinema(): return cv2.imread(ASSETS + 'sala_cinema_base.png')
_END = None
def tela_final(tl):
    """Tela final com o clique em DESCUBRA SUA PRÓXIMA HISTÓRIA (áudio: assets/tela_final_clique_audio.flac)."""
    global _END
    if _END is None:
        c = cv2.VideoCapture(ASSETS + 'tela_final_clique.mp4'); _END = []
        while True:
            ok, f_ = c.read()
            if not ok: break
            _END.append(f_)
    return _END[min(len(_END) - 1, int(tl * 30))].copy()

# ---------------- legendas palavra a palavra ----------------
def blocos_legenda(toks, max_pal=3, max_chars=15):
    """toks = [[PALAVRA, t_ini, t_fim], ...] já no tempo do vídeo. Agrupa em blocos curtos."""
    CH = []; cur = []
    for tk in sorted(toks, key=lambda x: x[1]):
        cur.append(tk)
        if len(cur) >= max_pal or len(' '.join(x[0] for x in cur)) > max_chars or tk[0][-1] in '.,?!:':
            CH.append(cur); cur = []
    if cur: CH.append(cur)
    return CH
def legenda(fr, t, CH, y=1290, size=82):
    """Legenda 100%: palavra falada em dourado, as seguintes em cinza."""
    sel = None
    for k, c in enumerate(CH):
        nxt = CH[k + 1][0][1] if k + 1 < len(CH) else c[-1][2] + 0.5
        if c[0][1] - 0.05 <= t < min(nxt, c[-1][2] + 0.45): sel = c
    if not sel: return fr
    pim = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pim); f = font(BAR, size)
    txt = ' '.join(x[0] for x in sel); x = (W - d.textlength(txt, font=f)) / 2
    for k, (wd, a, b) in enumerate(sel):
        if t >= a - 0.02: col = GOLD if (k == len(sel) - 1 or t < sel[k + 1][1] - 0.02) else (255, 250, 240)
        else: col = (150, 140, 130)
        d.text((x + 3, y + 4), wd, font=f, fill=(0, 0, 0)); d.text((x, y), wd, font=f, fill=col); x += d.textlength(wd + ' ', font=f)
    return cv2.cvtColor(np.array(pim), cv2.COLOR_RGB2BGR)
