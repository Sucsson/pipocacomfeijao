"""Vídeo 2 v37: a cena do globo (sem a vila suíça), o navio, a rede e os dois trechos em janela na medida única do vídeo 9, numa exportação só.
uso: python3 monta_v37.py base_v36_sem_cenas.mp4 v33_tela_cheia.mp4 saida.mp4 [teto]     (TESTE=... gera /tmp/v37.jpg)"""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..']
import cena_globo_v37 as G, janela_menor as J
ent, cheia, sai = sys.argv[1:4]; c = cv2.VideoCapture(cheia); JT = [(a, b, (lambda i, f, h=h: (c.set(1, i), h(i, c.read()[1]))[1])) for a, b, h in J.monta(2, cheia)]
R = G.N.R; A = R.A; ult = next(h for a, b, h in JT if a < A <= b)(A - 1, None)          # a rede funde a partir da janela nova
TR = G.monta(ent); a, b, h = next(t for t in TR if t[0] == A); D = R.D; de = cv2.VideoCapture(ent); de.set(1, R.B); de = de.read()[1]
def rede(i, f):
    q = R.V.legenda(R.V.quadro([(A, R.c10)], i), i)
    for k, o in ((R.P.sm((i - A + 1) / D), ult), (R.P.sm((R.B - i) / 6), de)):
        if k < 1: q = cv2.addWeighted(q, k, o, 1 - k, 0)
    return q
TR = [t for t in TR if t[0] != A] + [(A, R.B, rede)] + [(x, min(y, A) if x < A else y, z) for x, y, z in JT]
if os.environ.get('TESTE'):
    v = cv2.VideoCapture(ent); r = []
    for i in map(int, os.environ['TESTE'].split(',')):
        v.set(1, i); f = v.read()[1]; f = next((z(i, f) for x, y, z in TR if x <= i < y), f); f = cv2.resize(f[:1500], (216, 300), interpolation=3); cv2.putText(f, str(i), (4, 12), 0, .42, (0, 255, 0), 1); r.append(f)
    while len(r) % 11: r.append(r[0] * 0)
    cv2.imwrite('/tmp/v37.jpg', np.vstack([np.hstack(r[k:k + 11]) for k in range(0, len(r), 11)])); raise SystemExit
from remenda_trecho import remenda
remenda(ent, sai, TR, int(sys.argv[4]) if len(sys.argv) > 4 else 33_200_000)
