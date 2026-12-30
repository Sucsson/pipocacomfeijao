"""Vídeo 2 · v28 (29/12/2026, pedido do André): a pergunta final sai do preto. Fundo com as duas luzes da história: o Brasil quente do lado
da novela, a Coreia fria com neve do lado do dorama. Cobre também a tela preta de 1:57. uso: python3 fundo_pergunta_v28.py entrada.mp4 saida.mp4"""
import os, sys, math, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..', AQ + '/../lib']
import pcf_visual as P
W, H = 1080, 1920; A, B = 3508, 3738; TOM = .62
def _f(n, cx, s):
    im = cv2.imread(f'{AQ}/img/{n}.jpg'); h, w = im.shape[:2]; k = 2060 / h; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); im = cv2.GaussianBlur(im, (0, 0), s); return im
L_, R_ = _f('2-vizinhos', 0, 7), _f('6-trem-dorama', 0, 7)
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32); SE = np.clip((_x - 540 + (_y - 960) * .10) / 150 + .5, 0, 1); SE = (SE * SE * (3 - 2 * SE))[..., None]
VI = (np.clip(1.08 - ((_x - 540) / 900) ** 2 - ((_y - 900) / 1350) ** 2, .35, 1) * (1 - .42 * np.exp(-((_y - 285) / 120) ** 2)) * (1 - .5 * np.exp(-((_y - 1345) / 80) ** 2)))[..., None]
TX = np.clip(1 - np.exp(-((_y - 262) / 95) ** 4) - np.exp(-((_y - 1345) / 75) ** 4) - np.exp(-((_y - 125) / 26) ** 4), 0, 1)[..., None]          # sem flocos em cima das letras
G = np.random.default_rng(9); FL = [(G.random(), G.random(), .3 + .7 * G.random(), G.random() * 6.3) for _ in range(90)]
def fundo(i):
    t = (i - A) / 30; d = 10 * t
    def c(im, dx, dy): h, w = im.shape[:2]; return cv2.warpAffine(im, np.float32([[1, 0, -(w - W) / 2 + dx], [0, 1, -(h - H) / 2 + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    q = c(L_, 170 - d, 40 - d * .6) * np.float32([.8, .95, 1.12]) * (1 + .05 * math.sin(t * 2.3)); f = c(R_, 215 + d, -40 + d * .6) * np.float32([1.15, .95, .85]); fr = (q * (1 - SE) + f * SE) * VI * TOM
    m = np.zeros((H // 2, W // 2, 3), np.float32)
    for x, y, z, p in FL:          # neve do lado da Coreia, brasa dourada subindo do lado do Brasil
        if x > .5: yy = (y + t * (.04 + .12 * z)) % 1; xx = x + .012 * math.sin(t * 1.2 + p); co = (235, 228, 220); g = .75
        else: yy = (y - t * (.02 + .05 * z)) % 1; xx = x + .015 * math.sin(t * .9 + p); co = (60, 170, 245); g = .6 * (.6 + .4 * math.sin(t * 2.5 + p))
        cv2.circle(m, (int(xx * W / 2 * 16), int(yy * H / 2 * 16)), int((1 + 2.6 * z ** 2) * 16), tuple(k * g * (.3 + .6 * z) for k in co), -1, cv2.LINE_AA, 4)
    return np.clip(fr + cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.2), (W, H)) * TX, 0, 255)
def painel(fr, x0, x1):          # onde está o quadro do ator e com que opacidade (ele sobe 60 px ao entrar)
    g = fr[405:500, x0 + 60:x1 - 60].max(2).mean(1); ys = np.where(g > 120)[0]
    if not len(ys): return None
    y = 405 + int(ys[0]) + 2; return y, min(1., max(.02, 1 - (y - 420) / 60))
def fn(i, fr):
    bg = fundo(i) * P.sm((i - A + 1) / 11); f = fr.astype(np.float32); o = np.maximum(f, bg)
    if i >= 3538:
        for x0, x1 in ((24, 532), (548, 1056)):
            p = painel(fr, x0, x1)
            if p: y, a = p; y1 = y + 780; m = np.zeros((H, W), np.float32); cv2.rectangle(m, (x0 - 2, y - 2), (x1 + 2, y1 + 2), 1, -1); m = m[..., None]; o = o * (1 - m) + np.minimum(255, f + bg * (1 - a)) * m
    if i >= 3586:                # etiquetas: o miolo delas é sólido
        r = slice(1190, 1275); b = (fr[r].max(2) > 95).astype(np.uint8); b = cv2.morphologyEx(cv2.copyMakeBorder(b, 60, 60, 60, 60, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))[60:-60, 60:-60]; n, lb, st, _ = cv2.connectedComponentsWithStats(b); k = np.isin(lb, [j for j in range(1, n) if st[j, 2] > 150])[..., None]; o[r] = np.where(k, f[r], o[r])
    if i >= 3735: k = P.sm((i - 3734) / 4); o = o * (1 - k * .75)
    return P.topo(o.astype(np.uint8), 2) if i < 3508 else o.astype(np.uint8)
if __name__ == '__main__':
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(sys.argv[1]); r = []
        for i in map(int, os.environ['TESTE'].split(',')): c.set(1, i); f = c.read()[1]; r.append(cv2.resize(fn(i, f) if A <= i < B else f, (360, 640), interpolation=3))
        cv2.imwrite('/tmp/v3.jpg', np.vstack([np.hstack(r[k:k + 6]) for k in range(0, len(r), 6)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(sys.argv[1], sys.argv[2], [(A, B, fn)], 31_300_000)
