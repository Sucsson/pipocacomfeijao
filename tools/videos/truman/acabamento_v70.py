"""Vídeo 1 v70: três acabamentos. 1) 0–3 s: o chiado fica só na tela da TV (antes cobria um retângulo em volta). 2) 2:12: a pergunta funde direto
na tela final, sem troca de fundo nem quadro preto. 3) card: IMDb de Reality 6,8 (estava 6,4). A legenda da cena do card é refeita em legenda_padrao_v69.
uso: python3 acabamento_v70.py entrada.mp4 saida.mp4 [teto]     (TESTE=... gera /tmp/ac.jpg)"""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..', AQ + '/../lib']
import pcf_visual as P
W, H = 1080, 1920
def tv(ent):
    c = cv2.VideoCapture(ent); I = [c.read()[1] for _ in range(92)]; G = lambda x: cv2.cvtColor(x, 6); o = cv2.ORB_create(4000); ms = np.zeros((H, W), np.uint8); ms[150:1250] = 255; ms[550:960, :400] = 0; K = [o.detectAndCompute(G(x), ms) for x in I[:89]]; Ms = []
    for k, d in K:
        mt = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d, K[0][1]); M, _ = cv2.estimateAffinePartial2D(np.float32([k[x.queryIdx].pt for x in mt]), np.float32([K[0][0][x.trainIdx].pt for x in mt]), ransacReprojThreshold=1.5); Ms.append([np.hypot(M[0, 0], M[1, 0]), M[0, 2], M[1, 2]])
    Ms = np.array(Ms); t = np.arange(89); Ms = np.stack([np.polyval(np.polyfit(t, Ms[:, j], 5), np.arange(92)) for j in range(3)], 1)
    Y0, hh, ww = 560, 400, 300; S = np.zeros((hh, ww, 3)); N = np.zeros((hh, ww, 1)); T = lambda i: np.float32([[Ms[i, 0], 0, Ms[i, 1]], [0, Ms[i, 0], Ms[i, 2] - Y0]])
    for i in range(60): v = (cv2.warpAffine(np.ones((H, W), np.float32), T(i), (ww, hh)) > .99)[..., None]; S += cv2.warpAffine(I[i], T(i), (ww, hh)) * v; N += v
    A = S / np.maximum(N, 1); x0, x1, y0, y1 = 46, 217, 69, 312; r = np.zeros((hh, ww), np.uint8); r[y0:y1, x0:x1] = 1
    # o chiado antigo era linear (claro = a * limpo + b): mede a e b na borda do retângulo
    hsv = cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV); tela = cv2.morphologyEx(((A[..., 0] > 95) & (A[..., 0] > A[..., 2] + 45)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))); cn = max(cv2.findContours(tela, 0, 2)[0], key=cv2.contourArea); tl = np.zeros_like(r); cv2.fillConvexPoly(tl, cv2.convexHull(cn), 1); tl = cv2.dilate(tl, np.ones((5, 5)))
    de, fo = [], []
    for y in range(y0 + 8, y1 - 8):
        for a, b in ((x0 + 8, x0 - 9), (x1 - 8, x1 + 8)):
            if not tl[y, a - 3:a + 4].any(): de.append(A[y, a - 2:a + 3].mean(0)); fo.append(A[y, b - 2:b + 3].mean(0))
    for x in range(x0 + 8, x1 - 8):
        for a, b in ((y0 + 8, y0 - 9), (y1 - 8, y1 + 8)): de.append(A[a - 2:a + 3, x].mean(0)); fo.append(A[b - 2:b + 3, x].mean(0))
    de, fo = np.array(de), np.array(fo); g = .8075; L = A.copy(); b = np.median(de - g * fo, 0); print('chiado: ganho', g, 'base', b.round(1)); dn = (A - b) / g; L[r > 0] = dn[r > 0]; L = np.clip(L, 0, 255)
    bd = cv2.dilate(r, np.ones((9, 9))) - cv2.erode(r, np.ones((9, 9))); L = cv2.inpaint(L.astype(np.uint8), (bd * (1 - tl)).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
    halo = cv2.GaussianBlur(tl.astype(np.float32), (0, 0), 14)[..., None] * np.float32([34, 28, 8]) * .6; L = np.clip(L + halo * (1 - tl[..., None]), 0, 255)
    m = cv2.dilate(r, np.ones((15, 15))).astype(np.float32) * (1 - cv2.erode(tl, np.ones((3, 3)))); cv2.imwrite('/tmp/tvlimpa.png', np.hstack([A, L]).astype(np.uint8)); rg = np.random.default_rng(4)
    def fn(i, f):
        M = cv2.invertAffineTransform(T(i)); q = cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); k = cv2.GaussianBlur(cv2.warpAffine(m, M, (W, H)), (0, 0), 1.5)[..., None]; gr = cv2.GaussianBlur(rg.normal(0, 7, (H, W, 1)).astype(np.float32), (0, 0), .8)[..., None]
        if i >= 89: k = k * 0          # 89 em diante já é a cena seguinte
        return np.clip(f * (1 - k) + (q + gr) * k, 0, 255).astype(np.uint8)
    return (0, 92, fn)
def fim(ent):
    c = cv2.VideoCapture(ent); g = lambda i: (c.set(1, i), c.read()[1])[1]; a, b = g(3959), g(3978)
    return (3960, 3978, lambda i, f: cv2.addWeighted(a, 1 - P.sm((i - 3958) / 18), b, P.sm((i - 3958) / 18), 0))
def entrada_card(ent):          # 1:59: fusão limpa do fundo para o card, sem mancha da legenda antiga
    c = cv2.VideoCapture(ent); g = lambda i: (c.set(1, i), c.read()[1])[1]; a, b = g(3565), g(3580)
    return (3566, 3580, lambda i, f: cv2.addWeighted(a, 1 - P.sm((i - 3564) / 14), b, P.sm((i - 3564) / 14), 0))
def nota(n, ent, caixa, novo):          # troca o texto da nota no card, com a câmera da cena (cena_card_padrao)
    import cena_card_padrao as CP
    v = cv2.imread(f'{AQ}/../assets/cards_padrao/video{n}_antes.png'); u = cv2.imread(novo); d = u.astype(np.float32) - v.astype(np.float32); A, B = CP.FAIXA[n]; ch = CP.CH; CW = v.shape[1] * ch / v.shape[0]
    def fn(i, f):
        tl = (min(max(i, A), B - 1) - A) / 30; e = P.eo((tl + .1) / .55); z = .975 + .025 * P.sm(tl / ((B - A) / 30)); s = CW * z / v.shape[1]; M = np.float32([[s, 0, 540 - CW * z / 2], [0, s, CP.TOPO + ch / 2 - ch * z / 2 + 70 * (1 - e)]]); k = min(1, P.sm((i - A + 5) / 11), P.sm((B + 4 - i) / 11)) * e
        return np.clip(f + cv2.warpAffine(cv2.GaussianBlur(d, (0, 0), .55), M, (W, H)) * k, 0, 255).astype(np.uint8)
    return (A - 4, B + 4, fn)
if __name__ == '__main__':
    ent = sys.argv[1]; TR = [entrada_card(ent)] if os.environ.get('SO_CARD') else [tv(ent), fim(ent), nota(1, ent, None, sys.argv[2] if os.environ.get('NOTA') else AQ + '/../assets/cards_padrao/video1.png')]
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); L = []
        for i in map(int, os.environ['TESTE'].split(',')): c.set(1, i); f = c.read()[1]; f = next((h(i, f) for a, b, h in TR if a <= i < b), f); L.append(cv2.resize(f, (270, 480), interpolation=3))
        cv2.imwrite('/tmp/ac.jpg', np.vstack([np.hstack(L[k:k + 7]) for k in range(0, len(L), 7)])); sys.exit()
    from remenda_trecho import remenda
    remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 31_500_000)
