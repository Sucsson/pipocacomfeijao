"""Vídeo 1, v71 (31/12/2026): defeitos de montagem apontados pelo Agente 10, que já vinham de antes. Não mexe em som, moldura nem legenda.
1) o chiado da TV do gancho só dentro da tela; 2) janela das estações na mesma escala, com a neve inteira; 3) topo do consultório sem a faixa de outro plano;
4) fusões refeitas (Reality, Cannes, palco) entre dois quadros limpos; 5) mancha acima da moldura e contorno dos botões da pergunta.
Usado por creditos_pergunta.py quando PRONTO=<exportação anterior, só como fonte de quadros limpos>."""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../lib']
import pcf_visual as P
W, H = 1080, 1920; sm = P.sm
_y = np.arange(H, dtype=np.float32)[:, None, None]; FAIXA = 1 - np.clip((_y - 1246) / 14, 0, 1) * np.clip((1440 - _y) / 14, 0, 1)          # tudo, menos a faixa da legenda
def mistura(f, n, m=FAIXA): return np.clip(f * (1 - m) + n * m, 0, 255).astype(np.uint8)
def gancho():
    import arte_v51 as A
    C = [(0.00, 2.95, 'camera', (1.10, 0.50, 0.42), (1.30, 0.55, 0.50), (80, 500, 215, 690)), (2.95, 4.10, 'cartoes', (2.10, 0.30, 0.38), (2.30, 0.32, 0.40), (25, 505, 158, 662)), (4.10, 6.00, 'cartoes', (1.15, 0.50, 0.45), (1.30, 0.55, 0.50), (25, 505, 158, 662))]
    def fn(i, f):
        t = i / 30; a, b, n, c0, c1, r = next(c for c in C if c[0] <= t < c[1]); dt = t - a
        if a > 0 and dt < .19: return f
        cam = A.cam_lerp((t - a) / (b - a), c0, c1); art = cam.render(A.img(n)); (x0, y0), (x1, y1) = cam.p(r[0], r[1]), cam.p(r[2], r[3]); x0, y0, x1, y1 = max(0, int(x0) - 5), max(0, int(y0) - 5), int(x1) + 6, int(y1) + 6
        if x1 <= 8: return f
        z = art[y0:y1, x0:x1].astype(int); tela = ((z[..., 0] - z[..., 2] > 45) & (z[..., 0] > 95)).astype(np.uint8); nc, lb, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(tela, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)))
        tela = (lb == 1 + int(np.argmax(st[1:, 4])) if nc > 1 else lb > 0).astype(np.uint8); m = 1 - cv2.GaussianBlur(tela.astype(np.float32), (0, 0), 1.2)[..., None]; g = A.acabamento(art, t)[y0:y1, x0:x1].astype(np.float32); d = f[y0:y1, x0:x1].astype(np.float32); f[y0:y1, x0:x1] = np.clip(d * (1 - m) + g * m, 0, 255).astype(np.uint8); return f
    return [(0, 180, fn)]
def consertos(pronto):
    c = cv2.VideoCapture(pronto); g = lambda i: (c.set(1, i), c.read()[1])[1]; T = gancho()
    # ---- janela: o verão parado em 1938 e o inverno na mesma câmera, com neve caindo
    V = g(1932); q = lambda n: cv2.imread(f'{AQ}/arte/{n}.png'); va, ia = q('verao'), q('inverno'); esc = 1 / 1.
    k1, d1 = cv2.ORB_create(6000).detectAndCompute(cv2.cvtColor(va, 6), None); k2, d2 = cv2.ORB_create(6000).detectAndCompute(cv2.cvtColor(V[160:1180], 6), None); mt = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, True).match(d1, d2), key=lambda m: m.distance)[:500]
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in mt]), np.float32([(k2[m.trainIdx].pt[0], k2[m.trainIdx].pt[1] + 160) for m in mt]), ransacReprojThreshold=3); print('janela', M.round(3).tolist(), 'pontos', int(inl.sum()))
    vw, iw = [cv2.warpAffine(x, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) for x in (va, ia)]; ga = np.clip((cv2.GaussianBlur(V.astype(np.float32), (0, 0), 25) + 1) / (cv2.GaussianBlur(vw, (0, 0), 25) + 1), 0, 1.3); inv = np.clip(iw * ga, 0, 255); inv[:160] = np.where(V[:160].max(2, keepdims=True) > 110, V[:160], inv[:160]); N = g(1966).astype(np.float32); R = np.random.default_rng(4); FL = [(R.random(), R.random(), .4 + .6 * R.random()) for _ in range(150)]
    def zoom(im, i): z = 1 + .0011 * (i - 1932); r = cv2.warpAffine(im, np.float32([[z, 0, 540 * (1 - z)], [0, z, 700 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE); r[:150] = im[:150]; return r
    def janela(i, f):
        k = sm((i - 1933) / 8); a = zoom(V.astype(np.float32), i) * (1 - k) + zoom(inv, i) * k
        if k > 0:
            n = np.zeros((H, W), np.float32)
            for x, y, s in FL: yy = (y + (i - 1930) / 30 * (.10 + .14 * s)) % 1; cv2.circle(n, (int((x * 1.05 % 1) * 860 + 110), int(190 + yy * 800)), int(1 + 3 * s), .75 * s, -1, cv2.LINE_AA)
            n = (cv2.GaussianBlur(n, (0, 0), 1) * k * (inv.mean(2) < 400))[..., None]; a = a * (1 - n) + 240 * n
        u = sm((i - 1956) / 9); return mistura(f, a * (1 - u) + N * u)
    T.append((1933, 1966, janela))
    # ---- consultório: topo refeito do próprio plano, e as fusões
    K = g(3130); cz = lambda x: cv2.cvtColor(x[420:1180], 6); k2, d2 = cv2.ORB_create(4000).detectAndCompute(cz(K), None); AF = {}
    def alinha(i):
        if i not in AF:
            k1, d1 = cv2.ORB_create(4000).detectAndCompute(cz(g(i)), None); mt = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, True).match(d2, d1), key=lambda m: m.distance)[:400]; p = lambda q: np.float32([(a, b + 420) for a, b in q])
            AF[i] = cv2.estimateAffinePartial2D(p([k2[m.queryIdx].pt for m in mt]), p([k1[m.trainIdx].pt for m in mt]), ransacReprojThreshold=2)[0]
        return AF[i]
    TP = 1 - np.clip((_y - 330) / 60, 0, 1)
    def topo(i, f): w = cv2.warpAffine(K, alinha(i), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); w[:150] = K[:150]; return mistura(f, w, TP)
    T.append((3131, 3156, topo)); c56 = topo(3152, g(3152)).astype(np.float32)
    def fusao(a, b, A, B, t0, t1):
        A, B = A.astype(np.float32), B.astype(np.float32); T.append((a, b, lambda i, f: mistura(f, A + (B - A) * sm((i - t0) / (t1 - t0)))))
    fusao(3153, 3167, c56, g(3167), 3153, 3164); fusao(3390, 3409, g(3389), g(3410), 3390, 3402); fusao(2289, 2304, g(2288), g(2304), 2289, 2301)
    fusao(470, 486, g(469), g(486), 470, 482); fusao(1170, 1186, g(1169), g(1186), 1170, 1182); fusao(1496, 1512, g(1495), g(1512), 1496, 1508); fusao(2033, 2048, g(2032), g(2048), 2033, 2045); fusao(3554, 3566, g(3553), g(3565), 3554, 3565)          # entradas com etiqueta fantasma
    def inteira(a, b, A, B): A, B = A.copy(), B.copy(); T.append((a, b, lambda i, f: cv2.addWeighted(A, 1 - sm((i - a + 1) / (b - a + 1)), B, sm((i - a + 1) / (b - a + 1)), 0)))
    inteira(3566, 3580, g(3565), g(3580)); inteira(3960, 3978, g(3959), g(3978))          # entrada do card e fim da pergunta (como na v70)
    import acabamento_v70 as AC; T.append(AC.nota(1, None, None, AQ + '/../assets/cards_padrao/video1.png'))          # IMDb 6,8
    import legenda_padrao_v69 as LG; T.append((3692, 3715, lambda i, f: LG.nova(f, 'AGORA ME DIZ', 0 if i < 3702 else 1 if i < 3706 else 2, 1600, min(1., (i - 3691) / 3, (3715 - i) / 3))))
    # ---- mancha acima da moldura e contorno dos botões
    L6 = g(610)[150:300].copy()
    def mancha(i, f): f[150:300] = L6; return f
    T += [(a, b, mancha) for a, b in ((486, 642), (918, 1169), (1512, 1887), (1968, 2032), (2048, 2288), (2428, 2588))]; PB = g(3812)[900:1160].astype(np.float32)
    def botoes(i, f): r = f[900:1160].astype(np.float32); d = cv2.GaussianBlur(np.abs(r - PB).max(2), (0, 0), 1.2); k = np.clip((d - 14) / 14, 0, 1); k = cv2.dilate(k, np.ones((5, 5)))[..., None]; f[900:1160] = np.clip(PB * (1 - k) + r * k, 0, 255).astype(np.uint8); return f
    T.append((3813, 3953, botoes)); return T
