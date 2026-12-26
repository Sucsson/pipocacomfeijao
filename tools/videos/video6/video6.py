# Vídeo 6 · Sessão 006 · "O pai que segura a casa" (roteiro do André, 21/12/2026)
# Metáfora que costura: o pai como pilar da casa (abre segurando o batente, fecha com a casa acesa nas mãos).
# Mídia em /home/claude/v6 (seg/ trechos já recortados, arte/ ilustrações do ChatGPT, gancho.mp3, resto.mp3, palavras.json).
# uso: python3 video6.py saida.mp4            (TESTT=t1,t2,... gera quadros soltos em quadros/)
import os, sys, json, math, subprocess, cv2, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from pcf_visual import *

M = '/home/claude/v6/'
R0 = 12.9                      # o "resto" da narração começa aqui
# texto revisto pelo André (21/12, 16h12): 4 frases regravadas e emendadas (emenda6.py). r() leva o tempo da
# narração antiga para a nova, para que todos os cortes de cena acompanhem a voz.
_MAPA = [(25.28, 29.383, 4.608), (97.6, 104.697, 7.036), (133.71, 139.309, 5.128)]
def r(x):
    d = 0.0
    for a, b, n in _MAPA:
        if x >= b: d += n - (b - a)
        elif x > a: d += (x - a) * (n / (b - a) - 1)
    return x + d + R0
FIM = R0 + 144.122 + 0.9
XF = 0.28                      # fusão entre cenas (sempre com quadros vivos dos dois lados)

# ---------------- legenda ----------------
_d = json.load(open(M + 'palavras2.json'))
TOK = [[w.strip().upper(), a, b] for w, a, b in _d['gancho']] + [[w.strip().upper(), a + R0, b + R0] for w, a, b in _d['resto']]
_fix = []
for t_ in TOK:     # o reconhecimento normaliza a fala; a legenda segue o texto do André
    w = t_[0]
    if w == 'ESTOU' and _fix and _fix[-1][0] == 'EU': t_[0] = 'TÔ'
    if w.startswith('TÓQUIO'): t_[0] = w.replace('TÓQUIO', 'TOKYO')
    if w == 'REDES' and _fix and _fix[-1][0] == 'EM': _fix[-1][0] = 'ENREDOS'; _fix[-1][2] = t_[2]; continue
    _fix.append(t_)
TOK = _fix
_GW = {w.strip(' .,').lower(): a for w, a, b in _d['gancho']}
CH = blocos_legenda(TOK)

# ---------------- utilidades ----------------
def arte(n):
    return cv2.imread(M + 'arte/' + n + '.png')
def blur_q(img, k=31):
    s = cv2.resize(img, (img.shape[1] // 4, img.shape[0] // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), k / 4)
    return cv2.resize(s, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
def grao(fr, t, a=6):
    rng = np.random.default_rng(int(t * 30) % 997)
    n = rng.integers(-a, a + 1, (H // 2, W // 2, 1), dtype=np.int16)
    n = cv2.resize(n.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    return np.clip(fr.astype(np.float32) + n, 0, 255).astype(np.uint8)
def luz(img, k):
    return np.clip(img.astype(np.float32) * k, 0, 255).astype(np.uint8)

# ---------------- moldura (padrão do vídeo 5) ----------------
_SEG = {}
def seg(n):
    if n not in _SEG: _SEG[n] = clip(M + 'seg/' + n + '.mp4')
    return _SEG[n]
def segf(n, tl):
    fr_ = seg(n); k = int(min(len(fr_) - 1, max(0, tl * 30))); return cv2.imdecode(fr_[k], cv2.IMREAD_COLOR)
OURO = (60, 170, 225)
def moldura(n, tl, dur, cred, zoom=(1.0, 1.035)):
    f = segf(n, tl)
    bg = escurece(blur_q(cover(f, W, H, .5, .5, 1.0), 41), 0.62)
    z = lerp(zoom[0], zoom[1], sm(tl / max(dur, 1e-3)))
    fw_ = int(1020 * z) // 2 * 2; fh_ = int(f.shape[0] * fw_ / f.shape[1]) // 2 * 2
    fg = cv2.resize(f, (fw_, fh_), interpolation=cv2.INTER_AREA)
    cy = 690; x0 = (W - fw_) // 2; y0 = cy - fh_ // 2
    sh = np.zeros((H, W), np.float32); cv2.rectangle(sh, (x0 + 6, y0 + 14), (x0 + fw_ + 6, y0 + fh_ + 14), 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 18)[..., None]
    bg = (bg.astype(np.float32) * (1 - 0.65 * sh)).astype(np.uint8)
    bg[y0:y0 + fh_, x0:x0 + fw_] = fg
    cv2.rectangle(bg, (x0 - 2, y0 - 2), (x0 + fw_ + 1, y0 + fh_ + 1), OURO, 3, cv2.LINE_AA)
    return credito(bg, cred, y=y0 + fh_ + 16)
def cena_mold(n, t0, dur, cred):
    return lambda t: moldura(n, t - t0, dur, cred)
def cena_mold2(a, b, tc, t0, t1, cred):
    # dois planos do mesmo filme em sequência (corte seco no meio, como na montagem original)
    def f(t):
        if t < tc: return moldura(a, t - t0, tc - t0, cred)
        return moldura(b, t - tc, t1 - tc, cred)
    return f

# ======================= CENAS =======================
# 1) gancho: o pai segura o batente; a parede racha; a luz da casa vacila em cada palavra e apaga
A1 = arte('1_batente')
TRINCA = [(828, 420), (836, 470), (824, 520), (840, 575), (829, 640), (846, 700), (833, 770), (850, 830), (838, 905), (852, 980), (842, 1060)]
RAMOS = [(4, [(808, 600), (790, 640)]), (6, [(866, 735), (884, 790)]), (8, [(820, 940), (800, 990)])]
_L1 = cv2.cvtColor(A1, cv2.COLOR_BGR2GRAY).astype(np.float32)
_INT = cv2.GaussianBlur(np.clip((_L1 - 70) / 90, 0, 1), (0, 0), 25)[..., None]      # a luz que vem de dentro da casa
TRINCA_C = [(838, 905), (852, 980), (842, 1060), (856, 1130)]
def _trinca(im, k):
    if k <= 0: return im
    tot = TRINCA[::-1][:]                      # cresce de baixo (onde a mão aperta) para cima
    n = max(2, int(len(tot) * k) + 1); pts = np.array(tot[:n], np.int32)
    gl = np.zeros(im.shape[:2], np.float32); cv2.polylines(gl, [pts], False, 1.0, 7, cv2.LINE_AA)
    gl = cv2.GaussianBlur(gl, (0, 0), 7)[..., None]
    im = np.clip(im.astype(np.float32) + gl * np.array([40, 140, 255], np.float32) * 1.4, 0, 255).astype(np.uint8)
    cv2.polylines(im, [pts], False, (4, 3, 3), 6, cv2.LINE_AA)
    for i, rm in RAMOS:
        j = len(tot) - 1 - i
        if n > j: cv2.polylines(im, [np.array([TRINCA[i]] + rm, np.int32)], False, (6, 4, 4), 3, cv2.LINE_AA)
    return im
def cena_gancho(t):
    k = sm((t - 4.6) / 2.8)
    # a luz de dentro vacila em "despedidas", "mortes", "tragédias" e a casa vai ficando escura atrás dele
    dip = 0.0
    for tp in (_GW['despedidas'], _GW['mortes'], _GW['tragédias']): dip += 0.45 * math.exp(-((t - tp - 0.12) / 0.14) ** 2)
    apaga = 0.8 * sm((t - 8.1) / 4.4)
    fl = 0.03 * math.sin(t * 7.3) * math.sin(t * 2.1)
    g = np.maximum((1.0 + fl - (dip + apaga) * _INT) * (1 - 0.62 * sm((t - 8.6) / 3.6)), 0.06)
    im = A1.astype(np.float32) * np.concatenate([g ** 1.7, g ** 1.3, g], 2)      # luz que apaga puxa para o laranja, nunca para o verde
    im = np.clip(im, 0, 255).astype(np.uint8)
    # rachadura desenhada retirada a pedido do André (21/12): parecia rabisco; fica só a luz apagando
    dx = 0.004 * math.sin(t * 0.9); dy = 0.003 * math.sin(t * 1.3 + 1)       # câmera na mão, bem leve
    kb = ken_burns(im, t, 12.9, 1.02, 1.16, .5 + dx, .54 + dx, .40 + dy, .40 + dy)
    return grao(cheia(kb), t, 5)

# 2) Aftersun: as férias (trechos reais) e o que fica fora do quadro (ilustração do mar à noite)
A2 = arte('2_mar')
def visor(fr, tl, a):
    if a <= 0: return fr
    o = fr.copy(); c = (235, 235, 235); L = 70; m = 70; y0, y1 = 230, 1450
    for (x, y, dx, dy) in [(m, y0, 1, 1), (W - m, y0, -1, 1), (m, y1, 1, -1), (W - m, y1, -1, -1)]:
        cv2.line(o, (x, y), (x + dx * L, y), c, 4, cv2.LINE_AA); cv2.line(o, (x, y), (x, y + dy * L), c, 4, cv2.LINE_AA)
    if int(tl * 2) % 2 == 0: cv2.circle(o, (m + 40, y0 + 64), 14, (40, 40, 230), -1, cv2.LINE_AA)
    cv2.putText(o, 'REC', (m + 66, y0 + 76), cv2.FONT_HERSHEY_SIMPLEX, 1.25, c, 3, cv2.LINE_AA)
    s = int(tl) + 47; cv2.putText(o, f'00:12:{s:02d}', (W - m - 260, y1 - 26), cv2.FONT_HERSHEY_SIMPLEX, 1.15, c, 3, cv2.LINE_AA)
    cv2.putText(o, 'PLAY', (W - m - 140, y0 + 76), cv2.FONT_HERSHEY_SIMPLEX, 1.0, c, 2, cv2.LINE_AA)
    return cv2.addWeighted(o, a, fr, 1 - a, 0)
def cena_mar(t):
    t0 = r(14.4); tl = t - t0; dur = r(21.9) - t0
    kb = ken_burns(A2, tl, dur, 1.0, 1.14, .5, .5, .40, .34)
    # câmera caseira (memória da filha) liga, treme e desliga quando a tristeza dele aparece
    toff = r(18.1) - t0
    a = 1.0 if tl < toff else max(0.0, 1 - (tl - toff) / 0.12)
    if tl < toff:   # leve cor de MiniDV enquanto ainda é "lembrança"
        kb = cv2.addWeighted(kb, 0.85, cv2.cvtColor(cv2.cvtColor(kb, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), 0.15, 8)
    fr = cheia(kb)
    if toff - 0.02 < tl < toff + 0.25:   # chiado de fita no desligar
        rng = np.random.default_rng(int(t * 30)); nz = rng.integers(0, 255, (H // 6, W // 6), dtype=np.uint8)
        nz = cv2.resize(nz, (W, H), interpolation=cv2.INTER_NEAREST); k = 0.55 * (1 - abs(tl - toff - 0.1) / 0.15)
        fr = cv2.addWeighted(fr, 1 - max(0, k), cv2.cvtColor(nz, cv2.COLOR_GRAY2BGR), max(0, k), 0)
    fr = visor(fr, tl, a)
    return grao(fr, t, 7)

# 3) À Procura da Felicidade: o chão some; a criança acredita (ilustração); a luta (trechos reais)
A3 = arte('3_metro')
def cena_metro(t):
    t0 = r(29.1); tl = t - t0; dur = r(36.7) - t0
    kb = ken_burns(A3, tl, dur, 1.0, 1.12, .5, .45, .46, .30)
    # as lâmpadas da plataforma oscilam; o calor fica só no abraço
    fl = 1.0 + 0.05 * math.sin(tl * 9.0) * math.sin(tl * 3.3)
    return grao(cheia(luz(kb, fl)), t, 6)

# 4) A Vida é Bela: o desenho de criança se desenha por cima do arame
A4 = arte('4_arame')
_hsv = cv2.cvtColor(A4, cv2.COLOR_BGR2HSV)
_m = ((_hsv[..., 1] > 85) & (_hsv[..., 2] > 70)).astype(np.uint8)
_m = cv2.morphologyEx(_m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
_md = cv2.dilate(_m, np.ones((9, 9), np.uint8))
A4_BASE = cv2.inpaint(A4, _md * 255, 15, cv2.INPAINT_TELEA)
_n, _lab, _st, _cen = cv2.connectedComponentsWithStats(cv2.dilate(_m, np.ones((25, 25), np.uint8)))
# ordem do desenho: sol, bandeirinhas, estrelas e nuvem, tanque (de cima para baixo, com o tanque por último)
_ord = sorted(range(1, _n), key=lambda i: (_cen[i][1] > 1100, _cen[i][1] if _cen[i][1] < 600 else 600, _cen[i][0]))
T_DES = r(60.9); T_DES1 = r(66.2)
_tc = np.full(_lab.shape, 1e9, np.float32); _span = (T_DES1 - T_DES) / max(1, len(_ord))
_xx = np.tile(np.arange(A4.shape[1], dtype=np.float32), (A4.shape[0], 1))
for k_, i in enumerate(_ord):
    x0, y0, w0, h0, _a = _st[i]; sel = _lab == i
    _tc[sel] = T_DES + k_ * _span + 0.9 * _span * (_xx[sel] - x0) / max(1, w0)
_noise = np.random.default_rng(3).random(_lab.shape).astype(np.float32) * 0.12
_MS = cv2.GaussianBlur(_md.astype(np.float32), (0, 0), 1.5)
def cena_arame(t):
    t0 = r(59.6); tl = t - t0; dur = r(66.4) - t0
    rev = np.clip((t - _tc - _noise) / 0.18, 0, 1) * _MS
    im = (A4.astype(np.float32) * rev[..., None] + A4_BASE.astype(np.float32) * (1 - rev[..., None])).astype(np.uint8)
    kb = ken_burns(im, tl, dur, 1.06, 1.0, .5, .5, .42, .40)
    return grao(cheia(kb), t, 6)

# 5) Síntese: três objetos, uma só luz
A5 = arte('5_objetos')
OBJ = [((215, 665), r(74.0)), ((470, 735), r(74.25)), ((750, 690), r(74.5))]
_yy5, _xx5 = np.mgrid[0:A5.shape[0], 0:A5.shape[1]].astype(np.float32)
_G5 = [np.exp(-(((_xx5 - x) / 190) ** 2 + ((_yy5 - y) / 230) ** 2)) for (x, y), _ in OBJ]
def cena_obj(t):
    t0 = r(73.8); tl = t - t0; dur = r(84.45) - t0
    lit = np.full(A5.shape[:2], 0.28, np.float32)
    for g, (_, ta) in zip(_G5, OBJ): lit += 0.72 * eo((t - ta) / 0.35) * g
    lit = np.maximum(lit, 0.28 + 0.72 * eo((t - r(75.4)) / 0.8))          # "uma mesma angústia": a luz toma a mesa toda
    lit *= 1 - 0.45 * sm((t - r(83.3)) / 0.8)                             # "...se vai conseguir": a luz baixa
    im = np.clip(A5.astype(np.float32) * np.minimum(lit, 1.15)[..., None], 0, 255).astype(np.uint8)
    kb = ken_burns(im, tl, dur, 1.0, 1.10, .5, .5, .44, .42)
    return grao(cheia(kb), t, 6)

# 6) Tokyo Sonata · abertura: teclas de piano sob luz fria; uma tecla afunda e não volta
def cena_piano(t):
    t0 = r(84.45); tl = t - t0
    def dr(d, im):
        pass
    fr = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    fr[..., 0] = 46 + 30 * (1 - yy); fr[..., 1] = 44 + 22 * (1 - yy); fr[..., 2] = 34 + 10 * (1 - yy)   # cinza-esverdeado frio
    fr = fr.astype(np.uint8)
    # chuva fina atrás
    rng = np.random.default_rng(11)
    for i in range(140):
        x = rng.uniform(0, W); sp = rng.uniform(900, 1500); y = (rng.uniform(0, H) + tl * sp) % (H + 200) - 100
        cv2.line(fr, (int(x), int(y)), (int(x - 6), int(y + 46)), (120, 128, 118), 1, cv2.LINE_AA)
    fr = cv2.GaussianBlur(fr, (0, 0), 1.2)
    # teclado em perspectiva
    cam = 1.0 + 0.06 * sm(tl / 5.4)
    N = 13; top_y, bot_y = 560, 1180; xl0, xr0 = 120, 960; xl1, xr1 = -40, 1120
    def P(u, v):  # u em [0,1] ao longo do teclado, v em [0,1] do fundo para a frente
        xl = lerp(xl0, xl1, v); xr = lerp(xr0, xr1, v); y = lerp(top_y, bot_y, v)
        x = lerp(xl, xr, u); return (540 + (x - 540) * cam, 760 + (y - 760) * cam)
    seq = [(0.35, 3), (0.75, 6), (1.15, 8), (1.6, 5), (2.3, 9)]   # tecla, momento
    ov = np.zeros_like(fr)
    for i in range(N):
        u0, u1 = i / N, (i + 1) / N
        press = 0.0
        for tt, ki in seq:
            if ki == i: press = max(press, math.exp(-max(0, tl - tt) * 3.0) * sm((tl - tt + 0.05) / 0.08)) if ki != 9 else sm((tl - tt) / 0.25)
        dv = 0.018 * press
        q = np.array([P(u0 + .004, 0 + dv), P(u1 - .004, 0 + dv), P(u1 - .004, 1 + dv), P(u0 + .004, 1 + dv)], np.int32)
        base = 214 - 40 * press
        cv2.fillPoly(fr, [q], (base, base + 4, base - 6), cv2.LINE_AA)
        front = np.array([P(u0 + .004, 1 + dv), P(u1 - .004, 1 + dv), (P(u1 - .004, 1 + dv)[0], P(u1 - .004, 1 + dv)[1] + 34), (P(u0 + .004, 1 + dv)[0], P(u0 + .004, 1 + dv)[1] + 34)], np.int32)
        cv2.fillPoly(fr, [front], (150, 152, 140), cv2.LINE_AA)
        if press > 0.05:
            c = np.mean(q, 0).astype(int); cv2.circle(ov, tuple(c), int(120 + 160 * (1 - press)), (110, 150, 170), -1)
    for i in [0, 1, 3, 4, 5, 7, 8, 10, 11]:   # pretas
        u = (i + 1) / N; q = np.array([P(u - .022, 0), P(u + .022, 0), P(u + .02, .6), P(u - .02, .6)], np.int32)
        cv2.fillPoly(fr, [q], (24, 24, 22), cv2.LINE_AA)
    # a tecla que não volta: uma rachadura fina nela
    if False:   # rachadura na tecla retirada a pedido do André (21/12): parecia rabisco
        k = sm((tl - 2.5) / 0.9); u = 9.5 / N
        a_ = P(u - .01, .15 + .018); b_ = P(u + .015, .15 + .018 + .7 * k)
        cv2.line(fr, (int(a_[0]), int(a_[1])), (int(lerp(a_[0], b_[0], .5) + 9), int(lerp(a_[1], b_[1], .5))), (40, 40, 40), 2, cv2.LINE_AA)
        cv2.line(fr, (int(lerp(a_[0], b_[0], .5) + 9), int(lerp(a_[1], b_[1], .5))), (int(b_[0]), int(b_[1])), (40, 40, 40), 2, cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 60)
    fr = cv2.add(fr, (ov * 0.35).astype(np.uint8))
    vg = grade_cor(fr, quente=-0.04, contraste=1.04, vinheta=0.55)
    fr = cheia(vg[:1560]) if False else vg
    fr[1500:] = (fr[1500:].astype(np.float32) * np.linspace(1, 0.25, H - 1500)[:, None, None]).astype(np.uint8)
    return grao(fr, t, 5)

# 7) Tokyo · o banco na chuva (ilustração) com a chuva caindo
A6 = arte('6_banco')
def chuva(fr, tl, n=220, cor=(190, 195, 185), a=0.35):
    ov = np.zeros_like(fr); rng = np.random.default_rng(5)
    for i in range(n):
        x = rng.uniform(-100, W); sp = rng.uniform(1300, 2100); L = rng.uniform(30, 70); y = (rng.uniform(0, 1600) + tl * sp) % 1700 - 100
        cv2.line(ov, (int(x), int(y)), (int(x + L * 0.12), int(y + L)), cor, 1, cv2.LINE_AA)
    return cv2.addWeighted(fr, 1, ov, a, 0)
def cena_banco(t):
    t0 = r(97.8); tl = t - t0; dur = r(104.95) - t0
    kb = ken_burns(A6, tl, dur, 1.0, 1.12, .5, .42, .42, .36)
    return grao(cheia(chuva(kb, tl)), t, 5)

# 8) Tokyo · a mesa: cada mão esconde alguma coisa
A7 = arte('7_mesa')
MAOS = [((150, 565), r(106.2)), ((800, 560), r(106.9)), ((300, 1090), r(107.7)), ((700, 1080), r(108.5))]
_yy7, _xx7 = np.mgrid[0:A7.shape[0], 0:A7.shape[1]].astype(np.float32)
_G7 = [np.exp(-(((_xx7 - x) / 120) ** 2 + ((_yy7 - y) / 120) ** 2)) for (x, y), _ in MAOS]
def cena_mesa(t):
    t0 = r(104.95); tl = t - t0; dur = r(110.95) - t0
    lit = np.full(A7.shape[:2], 0.78, np.float32)
    for g, (_, ta) in zip(_G7, MAOS): lit += 0.45 * eo((t - ta) / 0.3) * g
    im = np.clip(A7.astype(np.float32) * lit[..., None], 0, 255).astype(np.uint8)
    ang = -2.5 * sm(tl / dur); Mr = cv2.getRotationMatrix2D((A7.shape[1] / 2, A7.shape[0] / 2.3), ang, 1.0)
    im = cv2.warpAffine(im, Mr, (A7.shape[1], A7.shape[0]), borderMode=cv2.BORDER_REFLECT)
    kb = ken_burns(im, tl, dur, 1.06, 1.16, .5, .5, .40, .40)
    return grao(cheia(kb), t, 5)

# 9) Reflexão: a casa acesa nas mãos; a rachada da palma acende em "falhando"
A8 = arte('8_maos')
PALMA = np.array([(735, 690), (718, 760), (700, 830), (680, 900), (655, 960), (622, 1000)], np.int32)
_yy8, _xx8 = np.mgrid[0:A8.shape[0], 0:A8.shape[1]].astype(np.float32)
_JAN = np.exp(-(((_xx8 - 430) / 210) ** 2 + ((_yy8 - 650) / 110) ** 2))
def cena_maos(t):
    t0 = r(115.65); tl = t - t0; dur = r(128.95) - t0
    im = A8.astype(np.float32)
    pulso = 0.10 + 0.08 * math.sin(tl * 2.2)
    im = im * (1 + pulso * _JAN[..., None])
    kf = 0.0   # linha acesa na palma retirada a pedido do André (21/12): parecia rabisco
    if kf > 0:
        gl = np.zeros(A8.shape[:2], np.float32); cv2.polylines(gl, [PALMA], False, 1.0, 5, cv2.LINE_AA)
        gl = cv2.GaussianBlur(gl, (0, 0), 6) * 2.2
        im += (kf * gl)[..., None] * np.array([40, 90, 255], np.float32)
    im = np.clip(im, 0, 255).astype(np.uint8)
    kb = ken_burns(im, tl, dur, 1.0, 1.16, .5, .5, .46, .44)
    fr = cheia(kb)
    fr = luz(fr, sm(tl / 0.9) * 0.6 + 0.4)
    return grao(fr, t, 5)

# 10) Card do acervo (padrão escuro do vídeo 2) sobre o fundo quente; topo em 245 (era 330) porque a linha do Grau de Feijão deixou o card mais alto
_CI = cv2.imread(M + 'card_tokyo.png', cv2.IMREAD_UNCHANGED)
CW = 980; CHh = int(round(CW * _CI.shape[0] / _CI.shape[1]))
_CR = cv2.resize(_CI, (CW, CHh), interpolation=cv2.INTER_AREA)
BGQ = cv2.imread(ASSETS + 'fundo_quente_animacoes.png')
T_CARD = r(128.95); T_FIN = r(139.45)
T_LINK = 149.68     # "conheça" na narração emendada
def cena_card(t):
    tl = t - T_CARD
    fr = cover(BGQ, W, H, .5, .5, 1.0 + 0.04 * sm(tl / 10)).astype(np.float32)
    e = eo(tl / 0.6)
    sc = 0.95 + 0.05 * sm(tl / 8.0); cw, chh = int(CW * sc), int(CHh * sc)
    cr = cv2.resize(_CR, (cw, chh), interpolation=cv2.INTER_AREA)
    y0 = 245 + int(120 * (1 - e)) + (CHh - chh) // 2; x0 = (W - cw) // 2
    sh = np.zeros((H, W), np.float32); cv2.rectangle(sh, (x0 + 10, y0 + 24), (x0 + cw + 10, y0 + chh + 24), 1.0, -1)
    fr *= 1 - 0.55 * e * cv2.GaussianBlur(sh, (0, 0), 26)[..., None]
    a = cr[..., 3:4].astype(np.float32) / 255 * e
    gl = 1.0 + 0.08 * (0.5 + 0.5 * math.sin(tl * 2.4)) * min(1, tl / 1.5)
    fr[y0:y0 + chh, x0:x0 + cw] = np.clip(cr[..., :3].astype(np.float32) * gl, 0, 255) * a + fr[y0:y0 + chh, x0:x0 + cw] * (1 - a)
    fr = fr.astype(np.uint8)
    # "conheça o acervo": pílula LINK NA BIO abaixo da legenda (diz onde fica, sem repetir a narração; sem som)
    k = eo((t - T_LINK) / 0.45)
    if k > 0: fr = pill(fr, 540, 1590 + int(30 * (1 - k)), 'LINK NA BIO', a=k, size=40)
    return fr

# 11) Tela final com o clique em DESCUBRA SUA PRÓXIMA HISTÓRIA
def cena_final(t):
    return tela_final(max(0, t - T_FIN))

CREDS = {'af': 'Aftersun (2022)', 'pr': 'À Procura da Felicidade (2006)', 'vb': 'A Vida é Bela (1997)', 'tk': 'Tokyo Sonata (2008)'}
CENAS = [
    (0.0, r(0.0), cena_gancho),
    (r(0.0), r(11.5), cena_mold('af_danca', r(0.0), 11.5, CREDS['af'])),
    (r(11.5), r(14.4), cena_mold('af_filha', r(11.5), 2.9, CREDS['af'])),
    (r(14.4), r(21.9), cena_mar),
    (r(21.9), r(25.2), cena_mold('pr_corre', r(21.9), 3.3, CREDS['pr'])),
    (r(25.2), r(29.1), cena_mold('pr_banh', r(25.2), 3.9, CREDS['pr'])),
    (r(29.1), r(36.7), cena_metro),
    (r(36.7), r(47.3), cena_mold2('pr_porta', 'pr_choro', r(41.7), r(36.7), r(47.3), CREDS['pr'])),
    (r(47.3), r(52.5), cena_mold('vb_chega', r(47.3), 5.2, CREDS['vb'])),
    (r(52.5), r(59.6), cena_mold('vb_menino', r(52.5), 7.1, CREDS['vb'])),
    (r(59.6), r(66.4), cena_arame),
    (r(66.4), r(73.8), cena_mold2('vb_pai', 'vb_sorri', r(71.2), r(66.4), r(73.8), CREDS['vb'])),
    (r(73.8), r(84.45), cena_obj),
    (r(84.45), r(89.5), cena_piano),
    (r(89.5), r(93.65), cena_mold('tk_escrit', r(89.5), 4.15, CREDS['tk'])),
    (r(93.65), r(97.8), cena_mold('tk_sai', r(93.65), 4.15, CREDS['tk'])),
    (r(97.8), r(104.95), cena_banco),
    (r(104.95), r(110.95), cena_mesa),
    (r(110.95), r(115.65), cena_mold('tk_jantar', r(110.95), 4.7, CREDS['tk'])),
    (r(115.65), r(128.95), cena_maos),
    (r(128.95), T_FIN, cena_card),
    (T_FIN, FIM + 1, cena_final),
]
CENAS[0] = (0.0, r(0.0), cena_gancho)

def base(t):
    for i, (a, b, f) in enumerate(CENAS):
        if a <= t < b:
            fr = f(t)
            if i + 1 < len(CENAS) and t > b - XF and CENAS[i + 1][2] is not cena_final:
                k = sm((t - (b - XF)) / XF); fr = cv2.addWeighted(fr, 1 - k, CENAS[i + 1][2](t), k, 0)
            if CENAS[i][2] is cena_card and t > b - 0.3:
                k = sm((t - (b - 0.3)) / 0.3); fr = cv2.addWeighted(fr, 1 - k, cena_final(T_FIN), k, 0)
            return fr
    return CENAS[-1][2](t)

def quadro(t):
    fr = base(t)
    if t < T_FIN:
        fr = topo(fr, 6)
        fr = legenda(fr, t, CH, y=1290 if not (T_CARD <= t) else 1430)
    else:
        fr = legenda(fr, t, CH, y=1480)
    return fr

def faixa(args):
    i0, i1, out = args
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(quadro(i / 30).tobytes())
    p.stdin.close(); p.wait(); return out

if __name__ == '__main__':
    if os.environ.get('TESTT'):
        os.makedirs(M + 'quadros', exist_ok=True)
        for s in os.environ['TESTT'].split(','):
            cv2.imwrite(M + f'quadros/q_{float(s):07.2f}.jpg', quadro(float(s)), [cv2.IMWRITE_JPEG_QUALITY, 85])
        sys.exit()
    out = sys.argv[1]; N = int(FIM * 30); P_ = 4
    cuts = [N * k // P_ for k in range(P_ + 1)]
    with Pool(2) as pool:
        parts = pool.map(faixa, [(cuts[k], cuts[k + 1], M + f'parte{k}.mp4') for k in range(P_)])
    open(M + 'partes.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', M + 'partes.txt', '-c', 'copy', out], check=True)
    print('ok', out, N / 30)
