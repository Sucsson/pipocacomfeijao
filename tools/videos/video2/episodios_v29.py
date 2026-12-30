"""Vídeo 2 · v29 (29/12/2026): os trens saem; cada balde de pipoca vale um episódio (ideia aprovada pelo André, imagens dele no ChatGPT).
Sexta com poucos baldes (dorama) -> a sala soterrada (novela) -> domingo, tudo acabou. uso: python3 episodios_v29.py entrada.mp4 saida.mp4"""
import os, sys, math, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..', AQ + '/../lib']
import cenas_v27 as V
from cenas_v27 import P, arte, oval, suave, masc, luz, filma, ks, neve, pisca, quadro, legenda, D
A, B = 1672, 2006
def janela(n, im, cab):          # neve só no vidro, atrás dela
    s = im.shape; return masc(n, lambda: np.clip(suave(oval(s, (.33, .15, .19, .16, 1), (.72, .15, .19, .16, 1)), 5, s) - 1.4 * suave(oval(s, (*cab, 1)), 5, s), 0, 1))
def sexta(i):          # "começo, meio e fim": acende o primeiro, o do meio e o último balde
    im = arte('6b-dorama-sexta'); s = im.shape; t = i / 30; X = (.184, .343, .498, .656, .814)
    Bs = masc('b6b', lambda: [suave(oval(s, (x, .675, .062, .085, 1)), 4, s) for x in X]); k = 0
    for q0, j in ((1709, 0), (1722, 1), (1734, 2), (1743, 3), (1752, 4), (1806, 0), (1829, 2), (1845, 4)):
        if i >= q0: k = k + Bs[j] * (.75 if q0 < 1800 else 1.0) * math.exp(-(i - q0) / (9 if q0 < 1800 else 15))
    F = masc('f6b', lambda: suave(oval(s, (.5, .4, .25, .25, .6), (.5, .85, .4, .1, 1)), 10, s)); Dp = masc('d6b', lambda: cv2.GaussianBlur(oval(s, (.5, .45, .26, .28, .55), (.5, .72, .6, .12, 1), (.5, .9, .6, .12, .9)), (0, 0), 7))
    c = ks([(1670, .5, .27, 1.62), (1700, .5, .3, 1.5), (1718, .36, .5, 1.24), (1756, .64, .51, 1.24), (1800, .5, .5, 1.0), (1870, .5, .5, 1.05)], i); f = filma(luz(im, k + F * (.05 + .1 * pisca(t)), 1), Dp, c)
    return neve(f, t, .8, 120, .03, mask=filma((janela('j6b', im, (.5, .3, .13, .16)) * 255).astype(np.uint8), None, c)[..., None] / 255.)
def montanha(i):       # do rosto do menino para a sala inteira soterrada
    im = arte('7b-novela-montanha'); s = im.shape; t = i / 30; L = masc('l7b', lambda: suave(oval(s, (.5, .38, .35, .16, 1), (.15, .16, .1, .1, .8), (.87, .33, .08, .08, .8)), 9, s))
    Dp = masc('d7b', lambda: cv2.GaussianBlur(np.clip(np.linspace(-.1, 1.05, s[0] // 8), 0, 1).astype(np.float32)[:, None].repeat(s[1] // 8, 1), (0, 0), 6))
    return filma(luz(im, L, .08 + .14 * pisca(t)), Dp, ks([(1855, .52, .4, 2.0), (1872, .52, .4, 1.9), (1914, .5, .5, 1.0), (1960, .5, .47, 1.05)], i), amp=30)
def domingo(i):        # a fileira vazia, e ela feliz
    im = arte('7c-dorama-domingo'); s = im.shape; t = i / 30; F = masc('f7c', lambda: suave(oval(s, (.5, .38, .25, .22, 1), (.5, .85, .4, .1, .8)), 10, s)); Dp = masc('d7c', lambda: cv2.GaussianBlur(oval(s, (.5, .45, .26, .28, .55), (.5, .74, .6, .12, 1), (.5, .9, .6, .12, .9)), (0, 0), 7))
    return filma(luz(im, F, .06 + .1 * pisca(t)), Dp, ks([(1944, .42, .58, 1.3), (1962, .5, .56, 1.24), (1990, .5, .48, 1.0), (2010, .5, .47, 1.03)], i))
S = [(A, sexta), (1861, montanha), (1946, domingo)]
def trecho(ent):
    c = cv2.VideoCapture(ent); g = lambda n: (c.set(1, n), c.read()[1])[1]; an, de = g(A - 1), g(B)
    def fn(i, f):
        q = legenda(quadro(S, i), i)
        for k, o in ((P.sm((i - A + 1) / D), an), (P.sm((B - i) / D), de)):
            if k < 1: q = cv2.addWeighted(q, k, o, 1 - k, 0)
        return q
    return A, B, fn
if __name__ == '__main__':
    a, b, fn = trecho(sys.argv[1])
    if os.environ.get('TESTE'):
        r = [cv2.resize(fn(i, None), (300, 533), interpolation=3) for i in map(int, os.environ['TESTE'].split(','))]; cv2.imwrite('/tmp/v5.jpg', np.vstack([np.hstack(r[k:k + 8]) for k in range(0, len(r), 8)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(sys.argv[1], sys.argv[2], [(a, b, fn)], int(sys.argv[3]) if len(sys.argv) > 3 else 31_000_000)
