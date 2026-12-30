"""Vídeo 2 · v30: refaz de uma vez, a partir da v25, tudo o que mudou da v26 à v30 (card padrão, ilustrações, baldes, fundo da pergunta e
etiquetas amarelas fora), para a imagem passar por uma compressão só. uso: python3 monta_v30.py v25.mp4 etiquetas.npz saida.mp4 [teto]"""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..', AQ + '/../lib']
import cenas_v27 as V, episodios_v29 as EP, fundo_pergunta_v28 as FP, cena_card_padrao as CP, tira_etiquetas as TE, pcf_visual as P
V.CEN = [(a, b, EP.S if a == 1672 else S) for a, b, S in V.CEN]
def trechos(ent, npz):
    pl = P.pill; CP.P.pill = lambda fr, *a, **k: fr if a[2] == 'LINK NA BIO' else pl(fr, *a, **k)
    TR = V.monta(ent) + [CP.trecho(2, ent), (FP.A, FP.B, FP.fn)]
    et = [x for x in TE.trechos(2, npz)][:-1]          # a última era a LINK NA BIO, que aqui já nem é desenhada
    TR += et; A, B = min(t[0] for t in TR), max(t[1] for t in TR)
    def tudo(i, f):
        for a, b, fn in TR:
            if a <= i < b: f = fn(i, f)
        return f
    return [(a, b, tudo) for a, b in ((0, 545), (533, 757), (745, 1095), (1028, 1352), (1184, 1485), (1339, 1684), (1600, 2006), (2187, 2913), (3098, 3738))], tudo
if __name__ == '__main__':
    R, tudo = trechos(sys.argv[1], sys.argv[2])
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(sys.argv[1]); r = []
        for i in map(int, os.environ['TESTE'].split(',')): c.set(1, i); f = tudo(i, c.read()[1].copy()); f = cv2.resize(f, (240, 427), interpolation=3); cv2.putText(f, str(i), (3, 420), 0, .45, (0, 255, 0), 1); r.append(f)
        while len(r) % 10: r.append(r[0] * 0)
        cv2.imwrite('/tmp/v6.jpg', np.vstack([np.hstack(r[k:k + 10]) for k in range(0, len(r), 10)])); raise SystemExit
    # junta os intervalos que se tocam: cada quadro é feito uma vez só
    J = []
    for a, b, _ in sorted(R, key=lambda x: x[0]):
        if J and a <= J[-1][1]: J[-1][1] = max(b, J[-1][1])
        else: J.append([a, b])
    from remenda_trecho import remenda
    remenda(sys.argv[1], sys.argv[3], [(a, b, tudo) for a, b in J], int(sys.argv[4]) if len(sys.argv) > 4 else 31_300_000)
