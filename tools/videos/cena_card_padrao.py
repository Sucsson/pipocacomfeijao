"""Cena do card do acervo igual em TODOS os vídeos (29/12/2026, André): card do próprio site (card_do_site.py) com o tamanho único do acervo,
790 px de largura (790 x 1348), topo em y=172, fundo quente do vídeo 2, mesma entrada e legenda em y=1600.
quadro(n, i): quadro i da cena do vídeo n. Refazer num MP4 pronto: python3 cena_card_padrao.py n entrada.mp4 saida.mp4 [teto em bytes]"""
import os, sys, math, json, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/lib']
import pcf_visual as P
from PIL import Image, ImageDraw
CW, TOPO, YLEG = 790, 172, 1600
BG = cv2.imread(AQ + '/truman/card/bg_v2card.png')
# faixa de quadros da cena no MP4 final e textos (quadro inicial, bloco, palavra falada; -1 = nenhuma ainda), lidos do próprio vídeo
FAIXA = {1: (3572, 3738), 2: (3102, 3512), 3: (4398, 4489), 4: (3776, 3905), 5: (3863, 4165), 6: (4269, 4568), 7: (3541, 3737), 8: (3630, 3792)}
LEG = json.load(open(AQ + '/cena_card_legendas.json'))
def _card(n):
    c = cv2.imread(f'{AQ}/assets/cards_padrao/video{n}.png'); h, w = c.shape[:2]; m = np.zeros((h, w), np.uint8); r = 48
    cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for x in (r, w - r - 1):
        for y in (r, h - r - 1): cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    return np.dstack([c, m])
_c = {}
def legenda(fr, txt, k):
    ws = txt.split(); pim = Image.fromarray(cv2.cvtColor(fr[1580:1760], cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pim); f = P.font(P.BAR, 82); x = (1080 - d.textlength(txt, font=f)) / 2; y = YLEG - 1580
    for j, w in enumerate(ws):
        col = P.GOLD if j == k else (255, 250, 240) if j < k else (150, 140, 130); d.text((x + 3, y + 4), w, font=f, fill=(0, 0, 0)); d.text((x, y), w, font=f, fill=col); x += d.textlength(w + ' ', font=f)
    fr[1580:1760] = cv2.cvtColor(np.array(pim), cv2.COLOR_RGB2BGR); return fr
def quadro(n, i, orig=None):
    if n not in _c: _c[n] = _card(n)
    a, b = FAIXA[n]; tl = (i - a) / 30; c0 = _c[n]; e = P.eo((tl + .1) / .55); z = .975 + .025 * P.sm(tl / ((b - a) / 30)); s = CW * z / c0.shape[1]; ch = c0.shape[0] * CW / c0.shape[1]
    dx = 16 * math.sin((tl - 4.8) * 48) * math.exp(-(tl - 4.8) * 5) if n == 7 and 4.8 < tl < 5.5 else 0      # vídeo 7: o cofre tenta abrir e não abre
    M = np.float32([[s, 0, 540 + dx - CW * z / 2], [0, s, TOPO + ch / 2 - ch * z / 2 + 70 * (1 - e)]])
    c = cv2.GaussianBlur(c0, (0, 0), .55); q = cv2.warpAffine(c, M, (1080, 1920), flags=cv2.INTER_LINEAR); al = q[..., 3:].astype(np.float32) / 255
    sh = cv2.GaussianBlur(cv2.resize(q[..., 3], (270, 480)), (0, 0), 9); sh = np.roll(cv2.resize(sh, (1080, 1920)), 14, 0)[..., None].astype(np.float32) / 255
    fr = BG.astype(np.float32); fr = fr * (1 - .55 * sh * e); fr = fr * (1 - al * e) + q[..., :3] * al * e
    p = lambda x, y: (int(M[0, 0] * x + M[0, 2]), int(M[1, 1] * y + M[1, 2]))
    br = {2: (3382, 3426), 3: (4457, 4489)}.get(n)                  # o ingresso ??? acende na pergunta
    if br and br[0] <= i < br[1]:
        k = min(1, (i - br[0]) / 8, (br[1] - i) / 8 if n == 2 else 1) * (.8 + .2 * math.cos((i - br[0]) * .35)); x1, y1 = p(TK[0], TK[1]); x2, y2 = p(TK[2], TK[3]); g = np.zeros((1920, 1080), np.uint8); cv2.rectangle(g, (x1 - 6, y1 - 6), (x2 + 6, y2 + 6), 255, -1); cv2.rectangle(g, (x1, y1), (x2, y2), 0, -1)
        g = np.maximum(cv2.GaussianBlur(g, (0, 0), 2.5), np.clip(cv2.GaussianBlur(g, (0, 0), 16).astype(np.int16) * 2, 0, 200).astype(np.uint8)); g[y1 + 2:y2 - 2, x1 + 2:x2 - 2] = 0; g = g[..., None] / 255. * k
        fr = fr * (1 - g) + np.float32([110, 214, 255]) * g
    fr = np.clip(fr, 0, 255).astype(np.uint8); fr = P.topo(fr, n)
    if n == 2 and i >= 3135: x, y = p(TK[2] + 285, (TK[1] + TK[3]) / 2); P_ = P.pill(fr, x, y, 'SUGESTÃO DE ASSINANTE', P.sm((i - 3135) / 9), 25, (246, 236, 220), (176, 24, 40)); fr = P_ if P_ is not None else fr
    pi = {2: 3470, 6: 4491}.get(n)
    if pi and i >= pi: P_ = P.pill(fr, 540, 1566, 'LINK NA BIO', P.sm((i - pi) / 8), 32); fr = P_ if P_ is not None else fr
    if n == 1 and orig is not None and i >= a + 2:                                       # vídeo 1 tem letra própria: a legenda original só desce
        fr[1563:1743] = np.maximum(fr[1563:1743], orig[1390:1570])
    L = [x for x in LEG.get(str(n), []) if x[0] <= i]
    if L and L[-1][1]: fr = legenda(fr, L[-1][1], L[-1][2])
    return fr
TK = (42, 366, 322, 479)      # ingresso ??? no card 3x
def trecho(n, ent):
    a, b = FAIXA[n]; A, B = a - 4, b + 4; c = cv2.VideoCapture(ent); c.set(1, A - 1); an = c.read()[1]; c.set(1, B); de = c.read()[1]; D = 11      # fusão curta com a cena de antes e a de depois
    def fn(i, f):
        g = quadro(n, min(max(i, a), b - 1), f)
        for k, o in ((P.sm((i - A + 1) / D), an), (P.sm((B - i) / D), de)):
            if k < 1: g = cv2.addWeighted(g, k, o, 1 - k, 0)
        return g
    return A, B, fn
def refaz(n, ent, sai, teto=33_300_000):
    from remenda_trecho import remenda
    remenda(ent, sai, [trecho(n, ent)], teto)
if __name__ == '__main__': refaz(int(sys.argv[1]), sys.argv[2], sys.argv[3], *map(int, sys.argv[4:5]))
