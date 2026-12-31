"""Vídeo 2 v36: a família vendo TV (imagem com cara de foto) dá lugar à ilustração do André: o navio que sai do Brasil carregado de TVs acesas,
emendando na TV tropical que chega à neve da China. Exporta junto a cena da rede (cena_rede_v36).
uso: python3 cena_navio_v36.py entrada.mp4 saida.mp4 [teto]      (TESTE=q1,q2,... gera /tmp/nv.jpg)"""
import os, sys, math, cv2, numpy as np
import cena_rede_v36 as R
V, P = R.V, R.P; A, B, D = 418, 545, 11
LEG = [[A, '', 0], [424, 'POR DÉCADAS,', 0], [432, 'POR DÉCADAS,', 1], [451, 'QUEM EXPORTAVA NOVELA', 0], [461, 'QUEM EXPORTAVA NOVELA', 1], [475, 'QUEM EXPORTAVA NOVELA', 2], [487, 'PRA O MUNDO', 0], [492, 'PRA O MUNDO', 1], [497, 'PRA O MUNDO', 2], [504, 'ERA O BRASIL.', 0], [511, 'ERA O BRASIL.', 1], [514, 'ERA O BRASIL.', 2], [537, '', 0], [543, 'ESCRAVA ISAURA FOI', 0]]
def c11(i):
    im = V.arte('11-navio'); s = im.shape; t = i / 30; o_ = V.oval; S = 1 / (1 + np.exp(-(i - 460) / 30))
    TV = [(.545, .361), (.655, .352), (.683, .323), (.8, .348), (.86, .384), (.594, .397), (.416, .422), (.386, .396), (.343, .374), (.257, .417), (.224, .449), (.19, .437), (.327, .437), (.15, .455), (.118, .461)]
    Ls = V.masc('l11', lambda: [V.suave(o_(s, (x, y, .05, .021, 1)), 5, s) for x, y in TV]); k = sum(m * (.1 + .22 * V.pisca(t, 1.9 * n)) for n, m in enumerate(Ls)); Rf = V.masc('r11', lambda: V.suave(o_(s, (.6, .63, .12, .05, 1), (.33, .59, .16, .025, .8), (.88, .63, .06, .06, .8)), 8, s))
    Pf = V.masc('p11', lambda: cv2.GaussianBlur(o_(s, (.25, .84, .36, .2, 1), (.1, .1, .3, .16, .95), (.8, .86, .3, .08, .85), (.5, .46, .5, .1, .5)), (0, 0), 7))
    def mov(u, v, X, Y):
        n = np.clip((v - .19) / .05, 0, 1) * np.clip((.575 - v) / .02, 0, 1) * np.clip((u + .02) / .06, 0, 1) * np.clip((1.03 - u) / .08, 0, 1)          # navio
        X = X - (i - 470) * .13 * n; Y = Y + 5 * n * math.sin(t * 1.5) + 5 * n * (u - .5) * math.sin(t * 1.2)
        a = np.clip((v - .56) / .02, 0, 1) * np.clip((.83 - v) / .03, 0, 1) * np.clip((u - .3 - np.clip(v - .6, 0, 1) * 1.6) / .05, 0, 1)          # água
        X = X + 5 * a * np.sin(v * 260 + t * 4) + 3 * a * np.sin(v * 95 - t * 2.6)
        for x, y, f in ((.16, .557, 0), (.29, .625, 1.7), (.5, .64, 3.1)):          # lenços e braços
            g = np.exp(-((u - x) / .065) ** 2 - ((v - y) / .04) ** 2); X = X + 24 * g * math.sin(t * 6.2 + f); Y = Y + 9 * g * np.sin(t * 9 + u * 60 + f)
        g = np.clip((.27 - v) / .1, 0, 1) * np.clip((.42 - u) / .2, 0, 1); return X + 10 * g * np.sin(t * 1.4 + v * 9), Y + 6 * g * np.sin(t * 1.7 + u * 8)          # coqueiro
    return V.filma(V.luz(im, k + Rf * (.08 + .12 * math.sin(t * 2.6)), 1), Pf, V.ks([(A, .62, .36, 2.0), (440, .6, .365, 1.85), (500, .5, .47, 1.0), (533, .5, .475, 1.03), (B, .5, .475, 1.04)], i), onda=mov, amp=30)
def monta(ent):
    c = cv2.VideoCapture(ent); g = lambda n: (c.set(1, n), c.read()[1])[1]; an, de = g(A - 1), g(B); L0 = V.LEG; S = [(A, c11), (533, V.c1)]
    def fn(i, f):
        V.LEG = LEG; q = V.legenda(V.quadro(S, i), i); V.LEG = L0
        for k, o in ((P.sm((i - A + 1) / D), an), (P.sm((B - i) / 3), de)):
            if k < 1: q = cv2.addWeighted(q, k, o, 1 - k, 0)
        return q
    return [(A, B, fn)] + R.monta(ent)
if __name__ == '__main__':
    ent = sys.argv[1]; TR = monta(ent)
    if os.environ.get('TESTE'):
        r = [cv2.resize(TR[0][2](i, None), (270, 480), interpolation=3) for i in map(int, os.environ['TESTE'].split(','))]
        cv2.imwrite('/tmp/nv.jpg', np.vstack([np.hstack(r[k:k + 7]) for k in range(0, len(r), 7)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 33_200_000)
