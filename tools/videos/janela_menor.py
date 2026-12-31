"""Vídeos 2, 3 e 4 (31/12/2026, pedido do André): os trechos de filme em tela cheia passam para a janela menor dos últimos vídeos, com o próprio
trecho desfocado no fundo. Usa a imagem que já está no MP4 (cortada na vertical). Janela na medida única do vídeo 9 (1056 x 880).
Cena a cena (31/12): só vai para a janela o trecho que corta rosto ou ação em tela cheia (dicionário SO); o que cabe bem segue em tela cheia, como o Rocky com o cachorro.
Base da janela em y=1190, crédito em 1202 e legenda em 1290, como nos vídeos 5 a 8. Legendas lidas do próprio vídeo: videoN/janelas_legendas.json.
uso: python3 janela_menor.py N entrada.mp4 saida.mp4 [teto]      TESTE=q1,q2,... gera /tmp/jan.jpg"""
import os, sys, json, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/lib']
import pcf_visual as P
from moldura_padrao import legenda
W, H, BASE, YCRED = 1080, 1920, 1190, 1202
Y0, Y1 = 152, 1196                       # parte da tela cheia sem cabeçalho e sem crédito
LJ, HJ = 1056, 880                       # medida única da moldura (André, 31/12, referência: vídeo 9)
JP, PA, UN, WB = 'Imagens: Jurassic Park · Universal Pictures', 'Imagens: Pousando no Amor · tvN / Netflix', ' · Universal Pictures', ' · Warner Bros.'
# (A = 1º quadro da fusão, 1º limpo, último limpo, B = 1º quadro da cena seguinte, [(a partir do quadro, crédito)])
C = {2: [(669, 677, 744, 754, [(0, 'Imagens: abertura de Avenida Brasil · TV Globo')]), (1033, 1041, 1184, 1195, [(0, JP)]), (1605, 1613, 1672, 1680, [(0, PA)]), (1997, 2005, 2187, 2197, [(0, PA)]), (3035, 3042, 3098, 3108, [(0, JP)])],
     3: [(573, 581, 942, 952, [(0, 'Imagens: O Império Contra-Ataca · Lucasfilm')]), (1090, 1099, 1204, 1214, [(0, 'Imagens e áudio: O Império Contra-Ataca · Lucasfilm')]), (1545, 1553, 2128, 2141, [(0, 'Imagens: Forrest Gump · Paramount Pictures'), (1902, 'Imagens: Casablanca' + WB)]),
         (2386, 2395, 2582, 2583, [(0, 'Imagens: Apollo 13' + UN)]), (3676, 3685, 3880, 3890, [(0, 'Imagens: trailer oficial')]), (4325, 4333, 4394, 4404, [(0, 'Imagens: trailer oficial')])],
     4: [(0, 0, 572, 573, [(0, '')]), (1027, 1035, 1102, 1110, [(0, 'Imagens: Psicose' + UN)]), (1196, 1204, 1285, 1293, [(0, 'Imagens: Psicose' + UN)]), (1451, 1458, 1696, 1705, [(0, 'Imagens e áudio: Psicose' + UN)]), (1803, 1809, 1957, 1958, [(0, 'Imagens: Tubarão' + UN)]),
         (2352, 2360, 2409, 2417, [(0, 'Imagens: O Iluminado' + WB)]), (2589, 2597, 2712, 2721, [(0, 'Imagens: trailer "Shining" (2005) · Robert Ryang')]), (3001, 3010, 3772, 3782, [(0, 'Imagens: trailer oficial · IFC Films')])]}
_fa = np.broadcast_to(P.FULLA, (P.FH, W, 1) if P.FULLA.ndim == 3 else P.FULLA.shape)[Y0:Y1].astype(np.float32); _fa = _fa if _fa.ndim == 3 else _fa[..., None]; _fa = np.maximum(_fa, .35); _es = (1 - _fa) * np.float32([14, 11, 12])
def trecho(f): return np.clip((f[Y0:Y1].astype(np.float32) - _es) / _fa, 0, 255).astype(np.uint8)
ALTO = {2: [(1033, 1200)], 3: [(858, 945), (3676, 3892), (4325, 4406)], 4: [(3304, 3332), (3364, 3407)]}          # planos em que o recorte sobe para mostrar os olhos
def janela(f, cred, n, i=0):
    c = trecho(f); bg = P.escurece(cv2.GaussianBlur(cv2.resize(P.cover(c, W // 6, H // 6, .5, .5, 1.), (W, H)), (0, 0), 7), .62)
    h = round(W * HJ / LJ); d = 0 if any(a <= i < b for a, b in ALTO[n]) else max(0, (c.shape[0] - h) // 2); p = cv2.resize(c[d:d + h], (LJ, HJ), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(p, (0, 0), 1.2); p = cv2.addWeighted(p, 1.3, b, -.3, 0)
    x0 = (W - LJ) // 2; x1 = x0 + LJ; a = BASE - HJ; s = bg[a + 14:BASE + 14, x0 + 10:min(W, x1 + 10)]; s[:] = (s * .35).astype(np.uint8); bg[a - 3:BASE + 3, x0 - 3:x1 + 3] = (60, 170, 225); bg[a:BASE, x0:x1] = p
    if cred: bg = P.pil(bg, lambda d, im: d.text((x1 - d.textlength(cred, font=P.font(P.INTR, 21)), YCRED), cred, font=P.font(P.INTR, 21), fill=(214, 202, 180, 215)))
    return P.topo(bg, n)
C = {v: [(a - 2 * (a < i0), i0, i1, b + 2 * (b > i1 + 1), cr) for a, i0, i1, b, cr in L] for v, L in C.items()}      # dois quadros de folga nas fusões
# trechos que vão para a janela; os outros ficam em tela cheia: 2 Avenida Brasil, vila suíça, pata do T-Rex · 3 "I am your father", Forrest, Casablanca · 4 Ferris, Psicose, Tubarão, O Iluminado, Shining
SO = {2: (1, 3), 3: (0, 3, 4, 5), 4: (7,)}
C = {v: [L[k] for k in SO[v]] for v, L in C.items()}
def monta(n, ent):
    c = cv2.VideoCapture(ent); g = lambda i: (c.set(1, i), c.read()[1])[1]; L = json.load(open(f'{AQ}/video{n}/janelas_legendas.json')); TR = []
    for A, i0, i1, B, cr in C[n]:
        an = g(A - 1) if A < i0 else None; de = g(B) if B > i1 + 1 else None; f0, f1 = g(i0), g(i1)
        def fn(i, f, A=A, B=B, i0=i0, i1=i1, cr=cr, an=an, de=de, f0=f0, f1=f1):
            q = janela(f0 if i < i0 else f1 if i > i1 else f, [x for a, x in cr if a <= i][-1], n, i); l = [x for x in L if x[0] <= min(max(i, i0), i1)]
            if l and l[-1][1] and l[-1][0] >= A: q = legenda(q, l[-1][1], l[-1][2])
            if i < i0: k = P.sm((i - A + 1) / (i0 - A + 1)); q = cv2.addWeighted(q, k, an, 1 - k, 0)
            if i > i1: k = P.sm((B - i) / (B - i1)); q = cv2.addWeighted(q, k, de, 1 - k, 0)
            return q
        TR.append((A, B, fn))
    return TR
if __name__ == '__main__':
    n, ent = int(sys.argv[1]), sys.argv[2]; TR = monta(n, ent)
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); r = []
        for i in map(int, os.environ['TESTE'].split(',')):
            c.set(1, i); f = c.read()[1]
            for a, b, fn in TR: f = fn(i, f) if a <= i < b else f
            f = cv2.resize(f, (216, 384), interpolation=3); cv2.putText(f, str(i), (4, 12), 0, .42, (0, 255, 0), 1); r.append(f)
        while len(r) % 10: r.append(r[0] * 0)
        cv2.imwrite('/tmp/jan.jpg', np.vstack([np.hstack(r[k:k + 10]) for k in range(0, len(r), 10)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[3], TR, int(sys.argv[4]) if len(sys.argv) > 4 else 33_000_000)
