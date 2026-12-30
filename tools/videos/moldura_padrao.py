"""Moldura no espaço padrão (29/12/2026, pedido do André): a BASE da moldura fica sempre em y=1190, com o crédito logo abaixo (1202) e a
legenda na altura de sempre (1290). Molduras mais altas sobem; a distância até a legenda nunca muda. Refaz a cena dentro do MP4 pronto.
uso: python3 moldura_padrao.py 5 entrada.mp4 saida.mp4 [teto em bytes]"""
import os, sys, json, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/lib']
import pcf_visual as P
from PIL import Image, ImageDraw
W, H, BASE, YCRED, YLEG = 1080, 1920, 1190, 1202, 1290
# vídeo: [(A, B, 1º e último quadro limpos, retângulo do trecho x0 y0 x1 y1, crédito)]
CENAS = {5: [(1540, 1714, 1551, 1703, (30, 343, 1050, 1057), 'Imagens: Branca de Neve e os Sete Anões · Disney (dublagem de 1938)'),
             (2444, 2710, 2454, 2699, (30, 424, 1050, 975), 'Imagens: Rocky · United Artists')]}
LEG = {5: 'video5/legendas_moldura.json'}; D = 11
def legenda(fr, txt, k):
    reg = fr[YLEG - 20:YLEG + 130]; pim = Image.fromarray(cv2.cvtColor(reg, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pim); f = P.font(P.BAR, 82); x = (W - d.textlength(txt, font=f)) / 2; ws = txt.split()
    for j, w in enumerate(ws):
        col = P.GOLD if j == k else (255, 250, 240) if j < k else (150, 140, 130); d.text((x + 3, 24), w, font=f, fill=(0, 0, 0)); d.text((x, 20), w, font=f, fill=col); x += d.textlength(w + ' ', font=f)
    reg[:] = cv2.cvtColor(np.array(pim), cv2.COLOR_RGB2BGR); return fr
def monta(f, r, cred, n):
    x0, y0, x1, y1 = r; c = f[y0:y1, x0:x1].copy(); h, w = c.shape[:2]
    fr = P.escurece(cv2.GaussianBlur(cv2.resize(P.cover(c, W // 6, H // 6, .5, .5, 1.0), (W, H)), (0, 0), 6), .62)
    a = BASE - h; s = fr[a + 14:BASE + 14, x0 + 10:x1 + 10]; fr[a + 14:BASE + 14, x0 + 10:min(W, x1 + 10)] = (s * .35).astype(np.uint8)
    fr[a - 3:BASE + 3, x0 - 3:x1 + 3] = (60, 170, 225); fr[a:BASE, x0:x1] = c
    def dr(d, im): g = P.font(P.INTR, 21); d.text((x1 - d.textlength(cred, font=g), YCRED), cred, font=g, fill=(214, 202, 180, 215))
    return P.topo(P.pil(fr, dr), n)
def trechos(n, ent):
    c = cv2.VideoCapture(ent); g = lambda i: (c.set(1, i), c.read()[1])[1]; L = json.load(open(f'{AQ}/{LEG[n]}')); TR = []
    for A, B, i0, i1, r, cred in CENAS[n]:
        an, de, f0, f1 = g(A - 1), g(B), g(i0), g(i1)
        def fn(i, f, A=A, B=B, i0=i0, i1=i1, r=r, cred=cred, an=an, de=de, f0=f0, f1=f1):
            q = monta(f0 if i < i0 else f1 if i > i1 else f, r, cred, n); l = [x for x in L if x[0] <= i]
            if l and l[-1][1]: q = legenda(q, l[-1][1], l[-1][2])
            for k, o in ((P.sm((i - A + 1) / D), an), (P.sm((B - i) / D), de)):
                if k < 1: q = cv2.addWeighted(q, k, o, 1 - k, 0)
            return q
        TR.append((A, B, fn))
    return TR
if __name__ == '__main__':
    n, ent = int(sys.argv[1]), sys.argv[2]; TR = trechos(n, ent)
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); r = []
        for i in map(int, os.environ['TESTE'].split(',')):
            c.set(1, i); f = c.read()[1]
            for a, b, fn in TR: f = fn(i, f) if a <= i < b else f
            r.append(cv2.resize(f, (300, 533), interpolation=3))
        cv2.imwrite('/tmp/v4.jpg', np.vstack([np.hstack(r[k:k + 7]) for k in range(0, len(r), 7)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[3], TR, int(sys.argv[4]) if len(sys.argv) > 4 else 33_000_000)
