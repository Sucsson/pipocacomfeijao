"""Vídeo 2 v37: sai o trecho solto da vila suíça ("e a novela coreana começou a rodar o mundo"). A cena da fábrica continua: a câmera mergulha no
globo do casal, a neve toma a tela e vira a neve da janela dela. Exporta junto o navio e a rede (v36).
uso: python3 cena_globo_v37.py entrada.mp4 saida.mp4 [teto]      (TESTE=q1,q2,... gera /tmp/gl.jpg)"""
import os, sys, math, json, cv2, numpy as np
import cena_navio_v36 as N, episodios_v29 as EP
V, P = N.V, N.P; A, B = 1584, 1688      # 1583 é um ponto parado da câmera antiga: a emenda não aparece
LEG = [x for x in json.load(open(V.AQ + '/cenas_v27_legendas.json')) if x[0] < 1600 or x[0] >= 1679] + [[1608, 'E A NOVELA', 0], [1615, 'E A NOVELA', 1], [1618, 'E A NOVELA', 2], [1627, 'COREANA COMEÇOU A', 0], [1644, 'COREANA COMEÇOU A', 1], [1656, 'COREANA COMEÇOU A', 2], [1658, 'RODAR O MUNDO.', 0], [1668, 'RODAR O MUNDO.', 1], [1670, 'RODAR O MUNDO.', 2]]
LEG.sort(key=lambda x: x[0])
def globo(i):
    im = V.arte('5-fabrica'); s = im.shape; t = i / 30; BT = [(1513, 1.), (1536, .85), (1550, 1.15), (1585, 1.4)]; q = sum(k * V.baque(i, b, 9) for b, k in BT); fl = sum(k * math.exp(-(i - b) / 4) for b, k in BT if i >= b); u = P.sm((i - 1600) / 75)
    L = V.masc('l5', lambda: V.suave(V.oval(s, (.62, .56, .2, .11, 1), (.7, .37, .16, .07, .8), (.38, .3, .1, .06, .8), (.85, .32, .09, .04, .7)), 8, s)); Dp = V.masc('d5', lambda: cv2.GaussianBlur(V.oval(s, (.2, .65, .3, .3, 1), (.62, .58, .28, .17, .85), (.7, .37, .2, .07, .5), (.2, .3, .2, .1, .45)), (0, 0), 8)); G = V.masc('g5', lambda: V.suave(V.oval(s, (.612, .562, .235, .125, 1)), 2, s))
    c = V.ks([(1583, .55, .6, 1.4), (1684, .6, .555, 2.5)], i); f = V.filma(V.luz(im, L, .1 + .1 * math.sin(t * 2.3) + .22 * fl), Dp, c, (3 * q, 11 * q)); m = V.filma(G, None, c)[..., None]
    f = V.neve(f, t * 1.4, .55, 90, .02, mask=m)
    return V.neve(f, t * 1.15 + 3, .85 * u, 150, .03, mask=m) if u > 0 else f
def monta(ent):
    c = cv2.VideoCapture(ent); c.set(1, B); de = c.read()[1]; S = [(A - 60, globo), (1672, EP.sexta)]
    def fn(i, f):
        a = V.LEG; V.LEG = LEG; q = V.legenda(V.quadro(S, i), i); V.LEG = a; k = P.sm((B - i) / 3)
        return cv2.addWeighted(q, k, de, 1 - k, 0) if k < 1 else q
    return [(A, B, fn)] + N.monta(ent)
if __name__ == '__main__':
    ent = sys.argv[1]; TR = monta(ent)
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); r = []
        for i in map(int, os.environ['TESTE'].split(',')): c.set(1, i); f = c.read()[1]; f = TR[0][2](i, f) if A <= i < B else f; r.append(cv2.resize(f, (270, 480), interpolation=3))
        cv2.imwrite('/tmp/gl.jpg', np.vstack([np.hstack(r[k:k + 7]) for k in range(0, len(r), 7)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 33_200_000)
