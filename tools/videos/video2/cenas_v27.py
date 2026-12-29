"""Vídeo 2 · v27 (29/12/2026): as animações desenhadas por código dão lugar às 9 ilustrações do André (ChatGPT), animadas com câmera,
profundidade, luz e neve. Troca as cenas dentro do MP4 pronto, refaz a legenda por cima e mantém o resto.
uso: python3 cenas_v27.py entrada.mp4 saida.mp4      (TESTE=q1,q2,... gera uma folha em /tmp/v2.jpg)"""
import os, sys, math, json, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/..', AQ + '/../lib']
import pcf_visual as P, cena_card_padrao as CP
from PIL import Image, ImageDraw
W, H, FH = 1080, 1920, P.FH
LEG = json.load(open(AQ + '/cenas_v27_legendas.json'))
_FA = P.FULLA; _ESC = (1 - _FA) * np.float32([14, 11, 12])
def cheia(im): fr = np.empty((H, W, 3), np.uint8); fr[:] = (14, 11, 12); fr[:FH] = (im * _FA + _ESC).astype(np.uint8); return fr
_I = {}
def arte(n):
    if n not in _I:
        im = cv2.imread(f'{AQ}/img/{n}.jpg'); im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(im, (0, 0), 1.6); _I[n] = cv2.addWeighted(im, 1.45, b, -.45, 0)
    return _I[n]
def oval(shape, *os_):          # máscara macia 0..1 (coordenadas de 0 a 1)
    h, w = shape[:2]; m = np.zeros((h // 8, w // 8), np.float32)
    for cx, cy, rx, ry, k in os_: a = np.zeros_like(m); cv2.ellipse(a, (int(cx * w / 8), int(cy * h / 8)), (max(1, int(rx * w / 8)), max(1, int(ry * h / 8))), 0, 0, 360, k, -1); m = np.maximum(m, a)
    return m
def suave(m, s, shape): return cv2.resize(cv2.GaussianBlur(m, (0, 0), s), (shape[1], shape[0]))
def ks(K, i):                   # câmera: (quadro, cx, cy, zoom)
    if i <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if i < b[0]: k = P.sm((i - a[0]) / (b[0] - a[0])); return [P.lerp(p, q, k) for p, q in zip(a[1:], b[1:])]
    return K[-1][1:]
_yy, _xx = np.mgrid[0:FH, 0:W].astype(np.float32)
def filma(im, prof, c, tremor=(0, 0), onda=None, amp=26):
    """câmera com profundidade: o que está perto (prof 1) anda mais que o fundo (prof 0)"""
    h, w = im.shape[:2]; cx, cy, z = c; b = min(w / W, h / FH) / z; cw, ch = W * b, FH * b; x = min(max(cx * w - cw / 2, 0), w - cw); y = min(max(cy * h - ch / 2, 0), h - ch)
    X = _xx * b + x + tremor[0]; Y = _yy * b + y + tremor[1]
    if prof is not None:
        D = cv2.remap(prof, X / w * prof.shape[1], Y / h * prof.shape[0], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .5
        X = X + D * amp * (.5 - cx) * 4 * -1; Y = Y + D * amp * (.5 - cy) * 3 * -1; zc = (z - 1) * .05 * D; X = X - (X - (x + cw / 2)) * zc; Y = Y - (Y - (y + ch / 2)) * zc
    if onda is not None: X, Y = onda(X / w, Y / h, X, Y)
    return cv2.remap(im, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
_R = np.random.default_rng(5); FL = [(_R.random(), _R.random(), .35 + .65 * _R.random(), _R.random() * 6.3) for _ in range(150)]
def neve(fr, t, k=1., n=110, vento=.05, teto=1., mask=None):          # flocos macios em três distâncias
    m = np.zeros((FH // 2, W // 2), np.float32)
    for x, y, d, f in FL[:n]:
        yy = (y + t * (.05 + .16 * d)) % 1.05; xx = (x + vento * t * d + .012 * math.sin(t * 1.3 + f)) % 1
        if yy > teto: continue
        r = 1 + 3.2 * d ** 3; cv2.circle(m, (int(xx * W / 2 * 16), int(yy * FH / 2 * 16)), int(r * 16), .3 + .55 * d, -1, cv2.LINE_AA, 4)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.1), (W, FH))[..., None] * k
    if mask is not None: m = m * mask
    return np.clip(fr + m * np.float32([238, 232, 225]) * .8, 0, 255)
_G = [np.random.default_rng(i).integers(-5, 6, (FH // 2, W // 2), dtype=np.int8).astype(np.float32) for i in range(6)]
def grao(fr, i): return np.clip(fr + cv2.resize(_G[i % 6], (W, FH), interpolation=cv2.INTER_NEAREST)[..., None], 0, 255)
_M = {}
def masc(n, f):
    if n not in _M: _M[n] = f()
    return _M[n]
def luz(im, m, k): return np.clip(im.astype(np.float32) * (1 + m[..., None] * k), 0, 255).astype(np.uint8)
def pisca(t, f=0): return .5 * math.sin(t * 3.1 + f) + .3 * math.sin(t * 7.7 + 2 * f) + .2 * math.sin(t * 13.3 + 3 * f)
def baque(i, q0, d=5.): x = (i - q0) / 30; return math.exp(-x * d) * math.sin(x * 62) if x >= 0 else 0
# ---------- as 9 cenas (i = quadro do vídeo) ----------
def c1(i):          # a novela aquece o pátio na neve: do brilho da TV para a vila inteira
    im = arte('1-neve-novela'); s = im.shape; t = i / 30; L = masc('l1', lambda: suave(oval(s, (.66, .355, .1, .05, 1), (.62, .62, .1, .12, .8), (.6, .4, .3, .12, .45)), 9, s)); D = masc('d1', lambda: cv2.GaussianBlur(oval(s, (.25, .8, .35, .26, 1), (.85, .8, .28, .26, 1), (.45, .55, .16, .13, .7), (.12, .4, .25, .15, .55), (.95, .45, .15, .15, .6)), (0, 0), 9))
    f = filma(luz(im, L, .1 + .13 * pisca(t)), D, ks([(530, .7, .33, 1.85), (560, .67, .35, 1.7), (650, .5, .47, 1.0), (680, .5, .48, 1.03)], i)); return neve(f, t, .8, 120)
def c2(i):          # as janelas do mundo com a mesma luz
    im = arte('2-vizinhos'); s = im.shape; t = i / 30
    J = [(.18, .22), (.44, .27), (.69, .32), (.95, .42), (.17, .56), (.37, .58), (.7, .56), (.95, .88)]; Ls = masc('l2', lambda: [suave(oval(s, (x, y, .09, .05, 1)), 7, s) for x, y in J]); k = sum(m * (.05 + .16 * pisca(t, 1.7 * n)) for n, m in enumerate(Ls))
    D = masc('d2', lambda: cv2.GaussianBlur(oval(s, (.1, .4, .2, .5, .8), (.98, .7, .2, .45, 1), (.5, .4, .3, .06, .7), (.55, .72, .3, .06, .7)), (0, 0), 9))
    def o(u, v, X, Y): g = np.exp(-((v - .4) / .05) ** 2) + np.exp(-((v - .73) / .05) ** 2); return X + 5 * g * np.sin(t * 2.2 + u * 9) * np.clip(1 - np.abs(u - .5) * 2.4, 0, 1), Y
    return filma(luz(im, k, 1), D, ks([(740, .3, .3, 1.5), (775, .5, .33, 1.32), (832, .55, .56, 1.12)], i), onda=o)
def c3(i):          # a sombra chega antes do relatório; o carimbo antigo virou a pisada (987)
    im = arte('3-sombra-relatorio'); s = im.shape; t = i / 30; q = baque(i, 987, 5.5); r = max(0, (i - 987) / 30)
    L = masc('l3', lambda: suave(oval(s, (.44, .71, .14, .05, 1)), 8, s)); C = masc('c3', lambda: suave(oval(s, (.62, .25, .42, .28, 1)), 10, s)); D = masc('d3', lambda: cv2.GaussianBlur(oval(s, (.45, .76, .5, .14, .8), (.84, .65, .12, .09, .9), (.08, .9, .12, .12, 1), (.1, .5, .14, .2, .6)), (0, 0), 8))
    def o(u, v, X, Y):
        e = ((u - .84) / .1) ** 2 + ((v - .6225) / .0135) ** 2; k = np.clip(1 - e, 0, 1); a = (5 + 26 * math.exp(-r * 1.6) * (r > 0)) * k; return X, Y + a * np.sin(np.sqrt(e) * 15 - t * 13)          # anéis na água
    raio = .38 * math.exp(-max(0, i - 902) / 5) * (i >= 902) + .6 * math.exp(-r * 7) * (r > 0)
    f = filma(luz(luz(im, C, raio + .05 * math.sin(t * 1.7)), L, .12 + .1 * math.sin(t * 2.4)), D, ks([(820, .72, .16, 1.8), (900, .6, .24, 1.5), (938, .5, .33, 1.3), (972, .5, .68, 1.45), (1000, .66, .66, 1.45), (1042, .6, .6, 1.25)], i), (0, 16 * q), o)
    return f
def c4(i):          # um filme pequeno, um mar de carros
    im = arte('4-drive-in'); s = im.shape; t = i / 30; L = masc('l4', lambda: suave(oval(s, (.51, .255, .15, .045, 1), (.5, .4, .5, .07, .7), (.5, .62, .45, .1, .35)), 9, s)); D = masc('d4', lambda: cv2.GaussianBlur(np.clip(np.linspace(-.5, 1.1, s[0] // 8), 0, 1).astype(np.float32)[:, None].repeat(s[1] // 8, 1), (0, 0), 6))
    f = filma(luz(im, L, .1 + .14 * pisca(t)), D, ks([(1184, .51, .27, 1.9), (1262, .51, .27, 1.72), (1287, .51, .3, 1.55), (1335, .5, .52, 1.0), (1355, .5, .52, 1.02)], i), amp=30); return neve(f, t, .85, 120)
def c5(i):          # fábrica de histórias: as pancadas que já existiam no som movem a linha
    im = arte('5-fabrica'); s = im.shape; t = i / 30; B = [(1513, 1.), (1536, .85), (1550, 1.15), (1585, 1.4)]; q = sum(k * baque(i, b, 9) for b, k in B); fl = sum(k * math.exp(-(i - b) / 4) for b, k in B if i >= b)
    L = masc('l5', lambda: suave(oval(s, (.62, .56, .2, .11, 1), (.7, .37, .16, .07, .8), (.38, .3, .1, .06, .8), (.85, .32, .09, .04, .7)), 8, s)); D = masc('d5', lambda: cv2.GaussianBlur(oval(s, (.2, .65, .3, .3, 1), (.62, .58, .28, .17, .85), (.7, .37, .2, .07, .5), (.2, .3, .2, .1, .45)), (0, 0), 8)); G = masc('g5', lambda: suave(oval(s, (.612, .562, .235, .125, 1)), 2, s))
    c = ks([(1470, .3, .2, 1.65), (1510, .4, .27, 1.55), (1550, .7, .38, 1.5), (1583, .55, .6, 1.4), (1615, .56, .6, 1.5)], i); f = filma(luz(im, L, .1 + .1 * math.sin(t * 2.3) + .22 * fl), D, c, (3 * q, 11 * q))
    return neve(f, t * 1.4, .55, 90, .02, mask=filma(G, None, c)[..., None])
def c6(i):          # cada janela, um momento; o fim é o abraço
    im = arte('6-trem-dorama'); s = im.shape; t = i / 30; L = masc('l6', lambda: suave(oval(s, (.84, .5, .13, .15, 1), (.45, .5, .1, .07, .8), (.25, .53, .06, .05, .8), (.9, .15, .07, .06, .8)), 8, s)); D = masc('d6', lambda: cv2.GaussianBlur(oval(s, (.7, .62, .2, .2, 1), (.2, .82, .25, .12, 1), (.2, .15, .4, .2, .8), (.95, .4, .1, .6, .9), (.45, .5, .15, .12, .55)), (0, 0), 8))
    f = filma(luz(im, L, .07 + .07 * math.sin(t * 2.1)), D, ks([(1670, .1, .53, 1.9), (1710, .14, .53, 1.9), (1772, .3, .52, 1.8), (1806, .47, .5, 1.6), (1845, .78, .5, 1.4), (1875, .6, .5, 1.08)], i)); return neve(f, t, .8, 110, .07)
def c7(i):          # a novela é um trem que não acaba
    im = arte('7-trem-novela'); s = im.shape; t = i / 30; TR = [(.6, .205), (.72, .235), (.88, .255), (.9, .285), (.75, .305), (.6, .335), (.46, .365), (.47, .4), (.58, .42), (.72, .44), (.88, .465)]; u = (t * 1.9) % 1
    Ls = masc('l7', lambda: [suave(oval(s, (x, y, .055, .022, 1)), 3, s) for x, y in TR]); k = sum(m * .55 * max(0, math.cos((n / 3. - t * 1.9) * 2 * math.pi)) ** 2 for n, m in enumerate(Ls)); S = masc('s7', lambda: suave(oval(s, (.63, .14, .25, .06, 1), (.2, .3, .1, .05, .7)), 10, s))
    D = masc('d7', lambda: cv2.GaussianBlur(oval(s, (.3, .6, .3, .27, .9), (.1, .9, .3, .14, 1), (.1, .2, .3, .25, .8), (.8, .45, .25, .06, .4)), (0, 0), 8))
    return filma(luz(im, k + S * (.06 + .06 * math.sin(t * 1.6)), 1), D, ks([(1855, .72, .18, 1.9), (1885, .72, .24, 1.8), (1925, .62, .36, 1.6), (1965, .5, .5, 1.0), (2010, .5, .52, 1.05)], i))
def c8(i):          # a neve da tela cai de verdade na praça
    im = arte('8-praca'); s = im.shape; t = i / 30; L = masc('l8', lambda: suave(oval(s, (.68, .3, .27, .12, 1), (.6, .48, .35, .05, .5)), 9, s)); D = masc('d8', lambda: cv2.GaussianBlur(oval(s, (.45, .8, .6, .16, 1), (.85, .58, .15, .1, .8), (.1, .57, .15, .1, .7), (.5, .5, .3, .06, .45), (.15, .08, .3, .1, .8)), (0, 0), 8))
    f = filma(luz(im, L, .1 + .12 * pisca(t)), D, ks([(2540, .68, .29, 1.95), (2580, .68, .3, 1.8), (2632, .5, .48, 1.0), (2700, .5, .47, 1.03), (2760, .5, .56, 1.12)], i)); return neve(f, t, .9, 130, .04)
def c9(i):          # as janelas azuis se acendem uma a uma, até a dela
    im = arte('9-janela'); s = im.shape; t = i / 30
    def f_():
        g = im.astype(np.int16); a = ((g[..., 0] > 150) & (g[..., 0] - g[..., 2] > 60)).astype(np.uint8); a[:, :int(.44 * s[1])] = 0; a[:int(.2 * s[0])] = 0; a[int(.72 * s[0]):] = 0
        a = cv2.dilate(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((23, 23), np.uint8)); n, lb, st, ce = cv2.connectedComponentsWithStats(a); J = [j for j in range(1, n) if st[j, 4] > 900]; J.sort(key=lambda j: -(ce[j, 1] * .3 + ce[j, 0] * 0) + (j * 7919 % 97) * 9); return [cv2.GaussianBlur((lb == j).astype(np.float32)[::4, ::4], (0, 0), 3) for j in J]
    Js = masc('j9', f_); n = len(Js); ap = np.zeros_like(Js[0])
    for j, m in enumerate(Js): ap = np.maximum(ap, m * (1 - P.sm((i - (2758 + 58 * j / max(1, n))) / 6)))
    ap = cv2.resize(ap, (s[1], s[0])); im2 = (im * (1 - .82 * ap[..., None])).astype(np.uint8); L = masc('l9', lambda: suave(oval(s, (.2, .47, .13, .1, 1), (.79, .53, .07, .06, .6)), 9, s)); D = masc('d9', lambda: cv2.GaussianBlur(oval(s, (.2, .55, .3, .25, .85), (.12, .85, .3, .15, 1), (.6, .05, .4, .1, .9), (.6, .55, .1, .2, .5)), (0, 0), 8))
    return filma(luz(im2, L, .05 + .1 * math.sin(t * 1.9)), D, ks([(2745, .8, .4, 1.75), (2815, .76, .38, 1.6), (2858, .3, .45, 1.55), (2915, .27, .46, 1.7)], i))
CEN = [(533, 676, [(533, c1)]), (745, 1040, [(745, c2), (826, c3)]), (1184, 1352, [(1184, c4)]), (1472, 1612, [(1472, c5)]), (1672, 2006, [(1672, c6), (1861, c7)]), (2545, 2913, [(2545, c8), (2752, c9)])]
D = 11
def legenda(fr, i):
    L = [x for x in LEG if x[0] <= i]
    if not L or not L[-1][1]: return fr
    _, txt, k = L[-1]; reg = fr[1270:1420]; pim = Image.fromarray(cv2.cvtColor(reg, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pim); f = P.font(P.BAR, 82); x = (W - d.textlength(txt, font=f)) / 2; ws = txt.split()
    for j, w in enumerate(ws):
        col = P.GOLD if j == k else (255, 250, 240) if j < k else (150, 140, 130); d.text((x + 3, 24), w, font=f, fill=(0, 0, 0)); d.text((x, 20), w, font=f, fill=col); x += d.textlength(w + ' ', font=f)
    reg[:] = cv2.cvtColor(np.array(pim), cv2.COLOR_RGB2BGR); return fr
def quadro(S, i):
    j = max([n for n, c in enumerate(S) if c[0] <= i] or [0]); f = S[j][1](i).astype(np.float32)
    if j and i < S[j][0] + D: k = P.sm((i - S[j][0] + 1) / D); f = f * k + S[j - 1][1](i).astype(np.float32) * (1 - k)
    return P.topo(cheia(grao(f, i)), 2)
def monta(ent):
    c = cv2.VideoCapture(ent); g = lambda n: (c.set(1, n), c.read()[1])[1]; TR = []
    for a, b, S in CEN:
        an, de = g(a - 1), g(b)
        def fn(i, f, a=a, b=b, S=S, an=an, de=de):
            q = legenda(quadro(S, i), i)
            for k, o in ((P.sm((i - a + 1) / D), an), (P.sm((b - i) / D), de)):
                if k < 1: q = cv2.addWeighted(q, k, o, 1 - k, 0)
            return q
        TR.append((a, b, fn))
    # contador em dólar sobre a sede da Netflix: volta a foto limpa (quadro 2446), no zoom de cada quadro
    lim = g(2446); y0, y1 = 925, 1135; m = np.zeros((y1 - y0, W, 1), np.float32); m[14:-14, :] = 1; m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]; z = lambda i: 1 + .05 * (i / 30 - 78.28) / 4
    def net(i, f):
        r = z(i) / z(2446); w = cv2.warpAffine(lim, np.float32([[r, 0, 540 * (1 - r)], [0, r, FH / 2 * (1 - r)]]), (W, H), flags=cv2.INTER_CUBIC); f = f.astype(np.float32); f[y0:y1] = f[y0:y1] * (1 - m) + w[y0:y1] * m; return f.astype(np.uint8)
    a, b, h = TR[-1]; lz = net(2544, g(2544))
    def ult(i, f, h=h): q = legenda(quadro(CEN[-1][2], i), i); k = P.sm((i - a + 1) / D); q = cv2.addWeighted(q, k, lz, 1 - k, 0) if k < 1 else q; k = P.sm((b - i) / D); return cv2.addWeighted(q, k, de, 1 - k, 0) if k < 1 else q
    TR[-1] = (a, b, ult); TR.append((2448, 2545, net)); return TR
if __name__ == '__main__':
    ent = sys.argv[1]; TR = monta(ent)
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); r = []
        for i in map(int, os.environ['TESTE'].split(',')):
            c.set(1, i); f = c.read()[1]
            for a, b, fn in TR:
                if a <= i < b: f = fn(i, f)
            f = cv2.resize(f, (270, 480), interpolation=3); cv2.putText(f, str(i), (4, 14), 0, .5, (0, 255, 255), 1); r.append(f)
        while len(r) % 8: r.append(r[0] * 0)
        cv2.imwrite('/tmp/v2.jpg', np.vstack([np.hstack(r[k:k + 8]) for k in range(0, len(r), 8)])); raise SystemExit
    from remenda_trecho import remenda
    TR.append(CP.trecho(2, ent)); remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 31_500_000)
