"""Vídeo 2 v36: a mulher com o celular (imagem com cara de foto) dá lugar à ilustração do André: a rede entre as cerejeiras, com a tempestade da
novela indo embora. A câmera sai da tempestade, passa pelo rosto e abre no "dá pra relaxar". As pétalas que caem são recortadas da própria arte.
uso: python3 cena_rede_v36.py entrada.mp4 saida.mp4 [teto]      (TESTE=q1,q2,... gera /tmp/rd.jpg)"""
import os, sys, math, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..', AQ + '/../lib']
import cenas_v27 as V, pcf_visual as P
W, H, FH = V.W, V.H, V.FH; A, B, D = 2188, 2351, 11
V.LEG = [[A, '', 0], [2197, 'NÃO À TOA,', 0], [2201, 'NÃO À TOA,', 1], [2206, 'NÃO À TOA,', 2], [2215, 'QUEM LARGOU A', 0], [2222, 'QUEM LARGOU A', 1], [2234, 'QUEM LARGOU A', 2], [2237, 'NOVELA REPETE A', 0],
         [2246, 'NOVELA REPETE A', 1], [2261, 'NOVELA REPETE A', 2], [2263, 'MESMA FRASE.', 0], [2273, 'MESMA FRASE.', 1], [2292, 'NO DORAMA,', 0], [2300, 'NO DORAMA,', 1], [2316, 'DÁ PRA RELAXAR.', 0], [2323, 'DÁ PRA RELAXAR.', 1], [2328, 'DÁ PRA RELAXAR.', 2]]
def petalas():
    im = V.arte('10-rede'); R = []
    for x, y in ((236, 490), (565, 787), (61, 1150), (815, 1080), (670, 1208), (200, 418)):
        c = im[2 * y - 80:2 * y + 80, max(0, 2 * x - 80):2 * x + 80]; g = c.astype(int); m = ((g[..., 2] > 125) & (g[..., 2] - g[..., 1] > 45)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5)))
        n, lb, st, ce = cv2.connectedComponentsWithStats(m); j = 1 + np.argmax(st[1:, 4]); m = (lb == j).astype(np.float32); x0, y0, w, h = st[j, :4]; p = 6; x0, y0 = max(0, x0 - p), max(0, y0 - p); s = slice(y0, y0 + h + 2 * p), slice(x0, x0 + w + 2 * p)
        R.append((c[s].astype(np.float32), cv2.GaussianBlur(m, (0, 0), 1.4)[s]))
    return R
_r = np.random.default_rng(11); PT = [(_r.random(), _r.random(), _r.random(), _r.random() * 6.3, int(_r.integers(6))) for _ in range(20)]
def chuva(f, t):
    S = V.masc('pet', petalas); f = f.astype(np.float32)
    for x, y, d, a, n in sorted(PT, key=lambda q: q[2]):
        c, m = S[n]; e = .35 + 1.0 * d ** 2.5; yy = ((y + t * (.055 + .13 * d)) % 1.16 - .08) * FH; xx = ((x + .035 * t * (.5 + d) + .03 * math.sin(t * 1.1 + a)) % 1.1 - .05) * W; g = math.degrees(a) + 40 * math.sin(t * 1.4 + a); aq = .55 + .45 * abs(math.cos(t * 1.5 + a))
        r = int(max(c.shape[:2]) * e * .75) + 4; M = cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), g, e); M[:, 2] += r - np.float64([c.shape[1] / 2, c.shape[0] / 2]); M[1] = M[1] * aq + np.float64([0, 0, r * (1 - aq)])
        q = cv2.warpAffine(c, M, (2 * r, 2 * r), borderMode=cv2.BORDER_REPLICATE); k = cv2.warpAffine(m, M, (2 * r, 2 * r))
        if d > .8: k = cv2.GaussianBlur(k, (0, 0), 2.5)
        X, Y = int(xx) - r, int(yy) - r; a0, b0, a1, b1 = max(0, X), max(0, Y), min(W, X + 2 * r), min(FH, Y + 2 * r)
        if a1 <= a0 or b1 <= b0: continue
        s = slice(b0 - Y, b1 - Y), slice(a0 - X, a1 - X); k = k[s][..., None] * (.6 + .4 * d); f[b0:b1, a0:a1] = f[b0:b1, a0:a1] * (1 - k) + q[s] * k
    return f
def c10(i):
    im = V.arte('10-rede'); s = im.shape; t = i / 30; o_ = V.oval
    L = V.masc('l10', lambda: V.suave(o_(s, (.82, .148, .13, .075, 1), (.105, .197, .11, .06, 1), (.045, .127, .08, .05, .9)), 9, s)); F = V.masc('f10', lambda: V.suave(o_(s, (.44, .515, .13, .05, 1)), 9, s)); R = V.masc('r10', lambda: V.suave(o_(s, (.84, .33, .22, .075, 1)), 10, s))
    Pf = V.masc('p10', lambda: cv2.GaussianBlur(o_(s, (.5, .02, .7, .1, 1), (.02, .5, .1, .6, .9), (.99, .5, .1, .6, .9), (.45, .56, .5, .16, .7), (.5, .85, .8, .16, .8)), (0, 0), 9))
    raio = sum(k * math.exp(-(i - q) / 3.5) for q, k in ((2203, .8), (2209, 1.), (2284, .5)) if i >= q)
    def bal(u, v, X, Y):          # a rede balança, presa nas pontas
        g = np.exp(-((u - .47) / .34) ** 2) * np.clip((v - .3) / .12, 0, 1) * np.clip((.74 - v) / .07, 0, 1); w = math.sin(t * 1.55); return X + 15 * g * w, Y + 7 * g * math.sin(t * 1.55 + 1.2)
    f = V.filma(V.luz(im, L * (.1 + .14 * V.pisca(t)) + F * (.08 + .1 * math.sin(t * 2.2)) + R * raio, 1), Pf, V.ks([(A, .8, .37, 1.95), (2212, .74, .37, 1.85), (2258, .3, .42, 1.7), (2288, .3, .42, 1.62), (2330, .5, .5, 1.0), (B, .5, .49, 1.03)], i), onda=bal, amp=30)
    return chuva(f, t)
def monta(ent):
    c = cv2.VideoCapture(ent); g = lambda n: (c.set(1, n), c.read()[1])[1]; an, de = g(A - 1), g(B)
    def fn(i, f):
        q = V.legenda(V.quadro([(A, c10)], i), i)
        for k, o in ((P.sm((i - A + 1) / D), an), (P.sm((B - i) / 6), de)):
            if k < 1: q = cv2.addWeighted(q, k, o, 1 - k, 0)
        return q
    return [(A, B, fn)]
if __name__ == '__main__':
    ent = sys.argv[1]; TR = monta(ent)
    if os.environ.get('TESTE'):
        r = [cv2.resize(TR[0][2](i, None), (270, 480), interpolation=3) for i in map(int, os.environ['TESTE'].split(','))]
        cv2.imwrite('/tmp/rd.jpg', np.vstack([np.hstack(r[k:k + 7]) for k in range(0, len(r), 7)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 31_700_000)
