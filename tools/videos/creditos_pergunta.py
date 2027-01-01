"""Vídeos 1 a 8 (31/12/2026, pedido do André), dentro do MP4 pronto, sem mexer em narração, trilha nem moldura:
1) crédito dos trechos de filme igual ao do vídeo 9 (Inter 29 px, bege claro 204,194,175, sombra suave, à direita, logo abaixo da moldura);
   em tela cheia, mesmo tamanho e cor, acima da legenda. O texto antigo é achado quadro a quadro pelo desenho das próprias letras.
2) pergunta final: amarelo só nas palavras-chave, em blocos seguidos, sem linha que misture amarelo e branco.
uso: python3 creditos_pergunta.py N entrada.mp4 saida.mp4 [teto]      MAPA=1 só mostra onde estão os créditos      TESTE=q1,q2,... gera /tmp/cp.png"""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/lib']
import pcf_visual as P
W, H = 1080, 1920
I_ = 'Imagens: '; UN = ' · Universal Pictures'; WB = ' · Warner Bros.'
# estilo do crédito antigo: (borda direita, y, corpo, cor RGB, opacidade, sombra)
EST = {'A': (1064, 1202, 21, (190, 179, 160), 1., 0), 'J': (1068, 1202, 21, (214, 202, 180), 215 / 255, 0), 'F': (1010, 1202, 21, (200, 188, 165), 170 / 255, 0),
       'R': (1010, 1202, 27, (236, 226, 204), 235 / 255, 200 / 255), 'S': (1010, 1556, 21, (200, 188, 165), 170 / 255, 0)}
NOVO = {'A': (1062, 1203), 'J': (1062, 1203), 'F': (1010, 1203), 'R': (1010, 1203), 'S': (1010, 1566)}          # borda direita e y do crédito novo
CR = {1: [('A', I_ + 'O Show de Truman · Paramount Pictures'), ('A', I_ + 'The Contestant · Hulu'), ('A', 'Animação · no quarto, imagens de The Contestant · Hulu'), ('A', I_ + 'Reality · Oscilloscope Laboratories')],
      2: [('J', I_ + 'Jurassic Park' + UN), ('J', I_ + 'Pousando no Amor · tvN / Netflix'), ('F', I_ + 'abertura de Avenida Brasil · TV Globo'), ('F', I_ + 'Jurassic Park' + UN)],
      3: [('J', I_ + 'O Império Contra-Ataca · Lucasfilm'), ('J', I_ + 'Apollo 13' + UN), ('J', I_ + 'trailer oficial'), ('F', 'Imagens e áudio: O Império Contra-Ataca · Lucasfilm'), ('F', I_ + 'Forrest Gump · Paramount Pictures'), ('F', I_ + 'Casablanca' + WB)],
      4: [('F', I_ + 'Psicose' + UN), ('F', 'Imagens e áudio: Psicose' + UN), ('F', I_ + 'Tubarão' + UN), ('F', I_ + 'O Iluminado' + WB), ('F', I_ + 'trailer "Shining" (2005) · Robert Ryang'), ('J', I_ + 'trailer oficial · IFC Films'), ('S', I_ + 'O Iluminado · Warner Bros. / trailer de Robert Ryang')],
      5: [('A', I_ + 'Branca de Neve e os Sete Anões · Disney (dublagem de 1938)'), ('A', I_ + 'Rocky · United Artists'), ('R', I_ + 'Rocky · United Artists')],
      6: [('A', 'Aftersun (2022)'), ('A', 'À Procura da Felicidade (2006)'), ('A', 'A Vida é Bela (1997)'), ('A', 'Tokyo Sonata (2008)')],
      7: [('A', 'De Volta para o Futuro 2 (1989)'), ('A', 'Ela (2013)'), ('A', 'Metrópolis (1927), de Fritz Lang'), ('A', 'O Planeta dos Macacos (1968)'), ('A', '100 Years, teaser oficial (2015)')],
      8: [('A', 'Os Vingadores (2012)'), ('A', 'Não Olhe para Cima (2021)'), ('A', 'Debi & Lóide (1994)')]}
def mascara(txt, f, x, y):          # cobertura das letras (0 a 1) no quadro inteiro
    from PIL import Image, ImageDraw
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((x, y), txt, font=f, fill=255); return np.asarray(m, np.float32) / 255
class Cred:
    def __init__(s, est, txt):
        r, y, t, c, o, so = EST[est]; f = P.font(P.INTR, t); x = r - f.getlength(txt); s.est, s.txt = est, txt; s.y0, s.y1 = (1540, 1612) if est == 'S' else (1194, 1246); w = slice(s.y0, s.y1)
        s.m = mascara(txt, f, x, y)[w] * o; s.c = np.float32(c[::-1]); s.s = mascara(txt, f, x + 2, y + 2)[w] * so if so else None
        s.x0 = max(0, int(min(x, NOVO[est][0] - P.font(P.INTR, 29).getlength(txt))) - 14); q = s.m - cv2.GaussianBlur(s.m, (0, 0), 3); s.hp = q; s.cols = slice(int(x) - 2, r + 3); s.lin = slice(y - s.y0, y - s.y0 + 30)
        g = P.font(P.INTR, 29); xn, yn = NOVO[est][0] - g.getlength(txt), NOVO[est][1]; s.n, s.ns = mascara(txt, g, xn, yn)[w][..., None], mascara(txt, g, xn + 1, yn + 2)[w][..., None]; s.cn = np.float32((175, 194, 204))
    def reg(s, f): return f[s.y0:s.y1].astype(np.float32)
    def peso(s, f):          # quanto do crédito antigo está no quadro (0 a 1) e quanto o desenho bate com as letras
        g = s.reg(f)[s.lin, s.cols].mean(2); lo = cv2.GaussianBlur(g, (0, 0), 3); d = g - lo; T = s.hp[s.lin, s.cols] * (s.c.mean() - cv2.GaussianBlur(g, (0, 0), 12)); u = float((T * d).sum() / max((T * T).sum(), 1e-6)); return u, float((T * d).sum() / max(np.sqrt((T * T).sum() * (d * d).sum()), 1e-6))
    def limpa(s, f):          # tira o crédito antigo
        g = s.reg(f); m = s.m[..., None]
        if s.est in 'AJS':          # fundo desfocado: refeito pelas linhas logo acima e logo abaixo do texto
            a, b = (1196 - s.y0, 1236 - s.y0) if s.est != 'S' else (1562 - s.y0, 1596 - s.y0); k = lambda l: cv2.GaussianBlur(l.mean(0, keepdims=True), (0, 0), 5, borderType=cv2.BORDER_REPLICATE)
            p, q = k(g[a:a + 3]), k(g[b:b + 4]); t = np.clip((np.arange(g.shape[0]) - a - 1) / (b - a), 0, 1)[:, None, None]; l = p * (1 - t) + q * t
            if s.est == 'S': l = np.broadcast_to(np.median(g[b:b + 10, 200:], axis=(0, 1)), g.shape)
            z = cv2.GaussianBlur(cv2.dilate((s.m > .02).astype(np.float32), np.ones((11, 11))), (0, 0), 2)[..., None]; z[:19 if s.est == 'S' else 0] = 0; return l * z + g * (1 - z)
        b = (g - s.c * m * .97) / (1 - m * .97)          # tela cheia: desfaz a mistura da letra com a imagem
        if s.s is not None:          # crédito do Rocky (quase opaco, com sombra): refaz por vizinhança
            z = cv2.dilate(((s.m + s.s) > .03).astype(np.uint8), np.ones((3, 3), np.uint8)); b = cv2.inpaint(np.clip(g, 0, 255).astype(np.uint8), z, 4, cv2.INPAINT_TELEA).astype(np.float32); b = b * z[..., None] + g * (1 - z[..., None])
        else:
            z = np.clip(cv2.GaussianBlur(cv2.dilate((s.m > .03).astype(np.float32), np.ones((3, 3))), (0, 0), 1), 0, 1)[..., None]; b = np.clip(b, 0, 255); b = cv2.medianBlur(b.astype(np.uint8), 5).astype(np.float32) * z + b * (1 - z)
        return np.clip(b, 0, 255)
    def novo(s, f):
        b = s.limpa(f); so = cv2.GaussianBlur(s.ns[..., 0], (0, 0), 1.6)[..., None]; b = b * (1 - np.clip(so * .9 + s.ns * .5, 0, .92)); return b * (1 - s.n) + s.cn * s.n
def varre(n, ent):
    L = [Cred(*x) for x in CR[n]]; c = cv2.VideoCapture(ent); U = []
    while True:
        ok, f = c.read()
        if not ok: break
        U.append([s.peso(f) for s in L])
    return L, np.array(U)
# trechos achados por `varre` e conferidos: (índice em CR, 1º quadro da fusão, 1º limpo, último limpo, último quadro da fusão)
SEG = {1: [(0, 472, 482, 645, 653), (1, 905, 916, 1169, 1174), (1, 1498, 1510, 1888, 1892), (1, 1958, 1965, 2039, 2039), (2, 2040, 2040, 2292, 2300), (1, 2417, 2427, 2590, 2601), (3, 3157, 3163, 3554, 3563)],
       2: [(2, 668, 674, 747, 753), (0, 1032, 1040, 1186, 1195), (1, 1997, 2004, 2188, 2196), (3, 3034, 3039, 3099, 3106)],
       3: [(0, 572, 580, 945, 951), (3, 1091, 1097, 1207, 1213), (4, 1546, 1553, 1899, 1905), (5, 1899, 1905, 2128, 2138), (1, 2386, 2395, 2582, 2582), (2, 3675, 3689, 3883, 3890), (2, 4324, 4333, 4396, 4404)],
       4: [(0, 1028, 1031, 1102, 1108), (0, 1196, 1202, 1289, 1293), (1, 1450, 1454, 1524, 1524), (0, 1531, 1531, 1699, 1704), (2, 1803, 1808, 1957, 1957), (3, 2352, 2358, 2412, 2416), (4, 2590, 2595, 2714, 2720), (6, 2788, 2795, 2853, 2859), (5, 3000, 3009, 3774, 3782)],
       5: [(0, 1541, 1548, 1705, 1712), (1, 2445, 2453, 2700, 2708), (2, 2701, 2707, 2802, 2808)],
       6: [(0, 381, 386, 812, 818), (1, 1038, 1043, 1267, 1272), (1, 1497, 1502, 1815, 1820), (2, 1814, 1820, 2183, 2189), (2, 2388, 2393, 2608, 2614), (3, 3080, 3085, 3329, 3334), (3, 3722, 3728, 3862, 3868)],
       7: [(0, 537, 542, 883, 888), (1, 998, 1003, 1537, 1541), (2, 1648, 1653, 2171, 2176), (3, 2276, 2280, 2565, 2569), (4, 2868, 2872, 3265, 3270)],
       8: [(0, 1164, 1169, 1406, 1406), (1, 1407, 1407, 1669, 1673), (2, 2103, 2107, 2635, 2639)]}
class Faixa:          # guarda só as linhas que interessam e responde a [y0:y1] do quadro inteiro
    def __init__(s, f, a): s.f, s.a = f.copy(), a
    def __getitem__(s, k): k = k if isinstance(k, tuple) else (k,); return s.f[(slice(k[0].start - s.a, k[0].stop - s.a),) + k[1:]]
# trechos que estavam sem crédito (31/12): (texto, borda direita, y, 1º quadro, 1º cheio, último cheio, último)
GL, PO = 'abertura de Avenida Brasil · TV Globo', 'Pousando no Amor · tvN / Netflix'
SEM = {2: [(I_ + PO, 1010, 1010, 316, 325, 416, 425), (I_ + PO + ' · Avenida Brasil · TV Globo', 1040, 1566, 2906, 2914, 3033, 3041), (I_ + 'Avenida Brasil · TV Globo · Pousando no Amor · tvN / Netflix', 1056, 1256, 3576, 3586, 3734, 3736)],
       8: [('Trechos de filme', 1062, 1203, 3114, 3122, 3626, 3634)],          # filme em mistério: crédito sem o nome
       4: [(I_ + 'O Iluminado · Warner Bros.', 1010, 1006, 884, 896, 1026, 1031), (I_ + 'Curtindo a Vida Adoidado · Paramount Pictures', 1010, 1203, 456, 464, 572, 572), (I_ + 'Curtindo a Vida Adoidado · Paramount Pictures', 1010, 1566, 573, 573, 665, 665)]}          # no 4, só depois da virada, para não entregar a brincadeira da abertura
def sem_credito(n):
    G = []; f = P.font(P.INTR, 29)
    for t, r, y, a, i0, i1, b in SEM.get(n, []): x = r - f.getlength(t); w = slice(y - 4, y + 44); G.append((w, mascara(t, f, x, y)[w][..., None], mascara(t, f, x + 1, y + 2)[w][..., None], a, i0, i1, b))
    def fn(i, q):
        for w, m, s, a, i0, i1, b in G:
            if a <= i <= b:
                k = P.sm((i - a + 1) / (i0 - a + 1)) if i < i0 else P.sm((b + 1 - i) / (b + 1 - i1)) if i > i1 else 1.; g = q[w].astype(np.float32); g *= 1 - k * np.clip(cv2.GaussianBlur(s[..., 0], (0, 0), 1.6)[..., None] * .9 + s * .5, 0, .92); q[w] = np.clip(g * (1 - m * k) + np.float32((175, 194, 204)) * m * k, 0, 255).astype(np.uint8)
        return q
    return [(g[3], g[6] + 1, fn) for g in G]
def sem_barra(i, f):          # vídeo 4, tela dividida de O Iluminado: a linha de progresso do player (y=833) e a setinha saem
    a, b = f[824:828].mean(0), f[839:843].mean(0); t = np.linspace(0, 1, 11)[:, None, None]; f[828:839] = (a * (1 - t) + b * t).astype(np.uint8)
    m = np.zeros((28, 44), np.uint8); m[5:23, 6:38] = 1; f[836:864 - 4, 458:502] = cv2.inpaint(f[836:860, 458:502].copy(), m[:24], 4, cv2.INPAINT_TELEA); return f
def le(ent, quadros, fx=None):
    c = cv2.VideoCapture(ent); r = {}
    p = -2
    for q in sorted(set(quadros)):
        if q != p + 1: c.set(1, q)
        f = c.read()[1]; r[q] = Faixa(f[fx[0]:fx[1]], fx[0]) if fx else f; p = q
    return r
def creditos(n, ent):
    L = {k: Cred(*CR[n][k]) for k in {s[0] for s in SEG[n]}}; Q = le(ent, [q for _, a, i0, i1, b in SEG[n] for q in [*range(a, i0 + 1), *range(i1, b + 1)]]); G = []
    for k, a, i0, i1, b in SEG[n]:
        s = L[k]; w = {}
        for z, lado in ((i0, range(i0 - 1, a - 1, -1)), (i1, range(i1 + 1, b + 1))):
            ref = s.peso(Q[z])[0]; ant = 1.; D = s.novo(Q[z]) - s.reg(Q[z]); N = len(lado)
            for j, q in enumerate(lado): ideal = 1 - (j + 1) / (N + 1); v = min(ant, max(0., s.peso(Q[q])[0] / ref)); v = float(np.clip(v, ideal - .22, ideal + .22)); w[q] = (v, D); ant = v
        G.append((s, a, i0, i1, b, w))
    def fn(i, f):
        for s, a, i0, i1, b, w in G:
            if a <= i <= b: x = s.novo(f) if i0 <= i <= i1 else s.reg(f) + w[i][0] * w[i][1]; f[s.y0:s.y1] = np.clip(x, 0, 255).astype(np.uint8)
        if n == 4 and 1524 < i < 1531:          # o crédito "Imagens e áudio" vira "Imagens" por fusão
            import copy
            t = (i - 1524) / 7; s = copy.copy(L[1]); s.m, s.n, s.ns = [getattr(L[1], x) * (1 - t) + getattr(L[0], x) * t for x in ('m', 'n', 'ns')]; f[s.y0:s.y1] = np.clip(s.novo(f), 0, 255).astype(np.uint8)
        return f
    return ([(1525, 1531, fn)] if n == 4 else []) + [(a, b + 1, fn) for _, a, _, _, b in SEG[n]], fn

# ---------------- pergunta final ----------------
# antes: linhas como estão no vídeo (corpo, y da 1ª linha, passo); depois: linhas novas, com as amarelas marcadas; quadros: (1º, último com a pergunta parada, último da fusão)
PG = {2: dict(ant=[['Você', 'é', 'time', 'novela'], ['ou', 'time', 'dorama?']], g=80, y=190, p=98, op=72, som=0, cor=('novela', 'dorama?'), nov=[['Você', 'é'], ['time', 'novela', 'ou', 'time', 'dorama?']], hl=(1,), ng=76, ny=188, np=100, q=(3534, 3734, 3736), faixa=(150, 404)),
      4: dict(ant=[['Qual', 'trilha', 'de', 'terror'], ['você', 'não', 'consegue'], ['ouvir', 'sem', 'olhar'], ['pra', 'trás?']], g=82, y=330, p=104, cor=('trilha', 'de', 'terror'),
              nov=[['Qual'], ['trilha', 'de', 'terror'], ['você', 'não', 'consegue'], ['ouvir', 'sem'], ['olhar', 'pra', 'trás?']], hl=(1, 4), ng=82, ny=232, np=104, q=(3899, 4172, 4172), faixa=(200, 800)),
      5: dict(ant=[['Se', 'o', 'mundo', 'dissesse'], ['não', 'pro', 'seu', 'sonho,'], ['qual', 'ficha', 'você'], ['empurraria', 'pra', 'mesa?']], g=82, y=300, p=104, cor=('qual', 'ficha', 'você', 'empurraria'),
              nov=[['Se', 'o', 'mundo', 'dissesse'], ['não', 'pro', 'seu', 'sonho,'], ['qual', 'ficha'], ['você', 'empurraria'], ['pra', 'mesa?']], hl=(1, 2), ng=82, ny=224, np=104, q=(4186, 4445, 4445), faixa=(190, 796)),
      8: dict(ant=[['Qual', 'filme'], ['sempre', 'colore'], ['o', 'seu', 'dia?']], g=128, y=520, p=156, cor=('colore',), nov=[['Qual', 'filme'], ['sempre'], ['colore'], ['o', 'seu', 'dia?']], hl=(0, 2, 3), ng=128, ny=442, np=156, q=(3830, 3901, 3905), faixa=(420, 1120))}
def caixas(lin, g, y, p, op=None):          # [(palavra, x, y, linha)]
    from PIL import ImageFont
    f = ImageFont.truetype(P.FRA, g); f.set_variation_by_axes([op or min(144, g), 700]); r = []
    for k, ln in enumerate(lin):
        x = 540 - f.getlength(' '.join(ln)) / 2
        for w in ln: r.append((w, x, y + k * p, k)); x += f.getlength(w + ' ')
    return r, f
def fundo(r, m):          # preenche o lugar das letras com o fundo desfocado em volta (de perto para longe)
    k = cv2.dilate((m > .02).astype(np.uint8), np.ones((15, 15), np.uint8)); h = (r.shape[1] // 4, r.shape[0] // 4); v = cv2.resize(1 - k.astype(np.float32), h, interpolation=cv2.INTER_AREA); v = (v > .99).astype(np.float32)[..., None]; q = cv2.resize(r, h, interpolation=cv2.INTER_AREA).astype(np.float32); o = q * v; c = v.copy()
    for s in (3, 6, 12, 24, 48): a, b = cv2.GaussianBlur(q * v, (0, 0), s), cv2.GaussianBlur(v[..., 0], (0, 0), s)[..., None]; w = np.clip((b - .08) / .2, 0, 1) * (1 - c); o += a / np.maximum(b, 1e-4) * w; c = c + w
    o = cv2.GaussianBlur(o / np.maximum(c, 1e-3), (0, 0), 2.5); o = cv2.resize(o, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_CUBIC); z = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 2)[..., None]; z = np.maximum(z, k[..., None]); return o * z + r * (1 - z)
DUR = {5: 9., 8: 5.}          # zoom lento da sala de cinema atrás da pergunta: 1 + 0,05 em DUR segundos
def modelo(n, Q, A, Z, y0, y1, livre):          # o fundo original da cena, quadro a quadro
    if n == 2:
        sys.path.insert(0, AQ + '/video2'); import fundo_pergunta_v28 as F; return lambda i: F.fundo(i)[y0:y1]
    C = cv2.imread(P.ASSETS + 'fundo_pergunta_cinema.png'); g = lambda i, t0: P.cover(C, W, H, .5, .5, 1 + .05 * P.sm((i / 30 - t0) / DUR[n]))[y0:y1].astype(np.float32)
    if n == 4: return lambda i: C[y0:y1].astype(np.float32)
    qs = [A + 20, (A + Z) // 2, Z - 20]; e = lambda t0: sum(np.abs(cv2.GaussianBlur(Q[i][y0:y1].astype(np.float32) - g(i, t0), (0, 0), 3)[livre]).mean() for i in qs); t0 = min(np.arange(A / 30 - 4, A / 30 + 1.5, .1), key=e); print('fundo: t0', round(t0, 2), 'erro', round(float(e(t0)) / 3, 2)); return lambda i: g(i, t0)
def pergunta(n, ent):
    from PIL import Image, ImageDraw
    d = PG[n]; A, Z, B = d['q']; y0, y1 = d['faixa']; V, fv = caixas(d['ant'], d['g'], d['y'], d['p'], d.get('op')); N, fn_ = caixas(d['nov'], d['ng'], d['ny'], d['np'], d.get('op')); Q = le(ent, range(A, B + 1), (y0, y1)); M = [mascara(w, fv, x, y)[y0:y1] for w, x, y, _ in V]; tot = np.clip(sum(M) + sum(mascara(w, fv, x + 3, y + 4)[y0:y1] for w, x, y, _ in V), 0, 1)
    ts = []          # quando cada palavra acaba de entrar, medido nas próprias letras
    for m in M: k = m > .95; l = np.array([Q[i][y0:y1][k].mean() for i in range(A, Z + 1)]); fim = np.median(l[-12:]); l0 = l.min(); ts.append((A + int(np.where(l < l0 + .9 * (fim - l0))[0][-1]) + 1) / 30 - .115)
    if n == 4: ts[0] = 130.          # já está na tela quando a cena entra por fusão sobre o card
    print('palavras', [(w[0], round(t, 2)) for w, t in zip(V, ts)])
    tot = np.clip(tot + np.roll(tot, 9, 0) + np.roll(tot, 16, 0), 0, 1)          # elas sobem 16 px ao entrar
    MO = modelo(n, Q, A, Z, y0, y1, cv2.dilate(tot, np.ones((25, 25))) < .01)
    def novo(i, e_=1., c_=1.):          # e_ e c_: quanto a cena e as letras já escureceram (saída do vídeo 2)
        q = [np.maximum.reduce([np.roll(m, e, (0, 1)) for e in ((0, 0), (4, 3), (10, 1), (18, 2))]) if i / 30 < t + .2 else np.maximum(m, np.roll(m, (4, 3), (0, 1))) for m, t in zip(M, ts) if i / 30 > t - .06]; b = MO(i) * e_; r = Q[i][y0:y1].astype(np.float32)
        if q: r = b + fundo(r - b, np.maximum.reduce(q))
        im = Image.fromarray(np.clip(r, 0, 255).astype(np.uint8)[..., ::-1]).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        for (w, x, y, l), t in zip(N, ts):
            a = min(1, max(0, (i / 30 - t + .06) / .16)); e = int(16 * (1 - a))
            if a > 0: dr.text((x + 3, y - y0 + 4 + e), w, font=fn_, fill=(0, 0, 0, int(160 * a * d.get('som', 1)))); dr.text((x, y - y0 + e), w, font=fn_, fill=tuple(int(v * c_) for v in (P.GOLD if l in d['hl'] else P.PAPER)) + (int(255 * a),))
        return np.asarray(Image.alpha_composite(im, ov).convert('RGB'))[..., ::-1].astype(np.float32)
    D = novo(Z) - Q[Z][y0:y1]; hp = lambda g: g - cv2.GaussianBlur(g, (0, 0), 8); T = hp(Q[Z][y0:y1].mean(2).astype(np.float32)) * (tot > 0); wf = {}; ant = 1.
    for i in range(Z + 1, B + 1): ant = min(ant, max(0., float((T * hp(Q[i][y0:y1].mean(2).astype(np.float32))).sum() / (T * T).sum()))); wf[i] = ant
    if n == 2: z = Q[Z][y0:y1].astype(np.float32); wf = {i: float((z * Q[i][y0:y1]).sum() / (z * z).sum()) for i in wf}          # aqui a cena inteira escurece junto
    print('fusão', {k: round(v, 2) for k, v in wf.items()})
    EN, DE = {}, 0
    if n == 4:          # a cena entra por fusão sobre o card, com o quadro 3908 parado
        c, r = [x[y0 + 120:y0 + 260, 60:1000].astype(np.float32) for x in (le(ent, [3897])[3897], Q[3908])]; EN = {i: float(np.clip(((Q[i][y0 + 120:y0 + 260, 60:1000] - c) * (r - c)).sum() / ((r - c) ** 2).sum(), 0, 1)) for i in range(3899, 3909)}; DE = novo(3908) - Q[3908][y0:y1]; print('entrada', {k: round(v, 2) for k, v in EN.items()})
    def fn(i, f): f[y0:y1] = np.clip(f[y0:y1] + EN[i] * DE if i in EN else novo(i) if i <= Z else novo(i, {3735: .883, 3736: .625}[i], wf[i]) if n == 2 else f[y0:y1] + wf[i] * D, 0, 255).astype(np.uint8); return f
    return [(A, B + 1, fn)], fn
def pergunta1(ent):          # vídeo 1: as letras do próprio vídeo mudam de lugar ("24" desce para a linha amarela)
    A, Z, y0, y1 = 3783, 3968, 400, 720; Q = le(ent, range(A, Z + 1), (y0, y1)); MO = lambda i: Q[3783][y0:y1].astype(np.float32); cx = np.zeros((y1 - y0, W), np.float32); cx[48:172, 820:972] = 1; cx[168:308, 48:716] = 1; a_ = (Q[3900][y0:y1].max(2) > 75) * cx; a_ = np.maximum.reduce([np.roll(a_, e, 0) for e in (0, 6, 12, 18)]); tot = (Q[3900][y0:y1].max(2) > 75).astype(np.float32); tot = np.maximum(a_, tot); L9 = Q[3900][y0:y1].astype(np.float32) - MO(0); m = cv2.GaussianBlur(cv2.dilate(a_, np.ones((9, 9), np.uint8)), (0, 0), 1.5) * cx
    def novo(i):
        r = Q[i][y0:y1].astype(np.float32); b = MO(i) if i < 3953 else 0 * r; b = b + fundo(r - b, tot); L = (r - b) * m[..., None]; o = r * (1 - m[..., None]) + b * m[..., None]
        for (x0, x1, a, c), (dx, dy) in (((820, 972, 48, 172), (-767, 115)), ((48, 716, 168, 308), (153, 0))): l = L[a:c, x0:x1]; al = np.clip(l[..., 2:] / 175, 0, 1); d_ = o[a + dy:c + dy, x0 + dx:x1 + dx]; d_ += l + al * (b[a:c, x0:x1] - b[a + dy:c + dy, x0 + dx:x1 + dx])
        return o
    def fn(i, f): f[y0:y1] = np.clip(novo(i), 0, 255).astype(np.uint8); return f
    return [(A, Z + 1, fn)], fn
def monta(n, ent):
    T, _ = creditos(n, ent)
    if n == 1: T += pergunta1(ent)[0]
    elif n in PG: T += pergunta(n, ent)[0]
    if n == 8: sys.path.insert(0, AQ + '/truman'); import acabamento_v70 as AC; T.append(AC.nota(8, ent, None, AQ + '/assets/cards_padrao/video8.png'))          # IMDb 7,5
    return T + sem_credito(n) + ([(2787, 2860, sem_barra)] if n == 4 else [])
if __name__ == '__main__':
    n, ent = int(sys.argv[1]), sys.argv[2]
    if os.environ.get('MAPA'):
        L, U = varre(n, ent)
        for s, i, j, fu, ref in segs(L, U): print(n, s.est, i, j, round(ref, 2), s.txt, {k: round(v[0], 2) for k, v in sorted(fu.items())})
        raise SystemExit
    TR = monta(n, ent)
    if os.environ.get('LEG69'):          # vídeo 1: a partir da v68, aplica junto a legenda padrão da v69 (uma compressão a menos)
        sys.path.insert(0, AQ + '/truman'); import legenda_padrao_v69 as LG, subprocess
        def disco(ent, y, h): q = f'/tmp/_leg{y}.raw'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ent, '-an', '-vf', f'crop={W}:{h}:0:{y}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', q], check=True); return np.memmap(q, np.uint8, 'r').reshape(-1, h, W, 3)
        LG.le = disco; TR = LG.trechos(ent)[0] + TR
    if os.environ.get('PRONTO'): sys.path.insert(0, AQ + '/truman'); import conserta_v70 as CT; TR += CT.consertos(os.environ['PRONTO'])
    if os.environ.get('TESTE'):
        y = [int(v) for v in os.environ.get('FAIXA', '0,1920').split(',')]; r = []; qs = [int(v) for v in os.environ['TESTE'].split(',')]; q = le(ent, qs); C_ = int(os.environ.get('COL', 1)); z = float(os.environ.get('ZOOM', 1))
        for i in qs:
            f = q[i].copy()
            for a, b, fn in {id(t[2]): t for t in TR if t[0] <= i < t[1]}.values(): f = fn(i, f)
            f = cv2.resize(f[y[0]:y[1]], None, fx=z, fy=z, interpolation=cv2.INTER_AREA); cv2.putText(f, str(i), (4, 14), 0, .45, (0, 255, 0), 1); r.append(f)
        while len(r) % C_: r.append(r[0] * 0)
        cv2.imwrite(os.environ.get('SAI', '/tmp/cp.png'), np.vstack([np.hstack(r[k:k + C_]) for k in range(0, len(r), C_)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[3], TR, int(sys.argv[4]) if len(sys.argv) > 4 else 33_000_000)
