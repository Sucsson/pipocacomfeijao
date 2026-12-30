"""Reconstrói o que a etiqueta escondia com os pixels verdadeiros de outros quadros: a cena anda por trás dela, então cada ponto coberto já
esteve (ou vai estar) à vista. Segue o movimento quadro a quadro até o quadro em que o ponto aparece. Atualiza o cache de tira_etiquetas.py.
uso: python3 etiqueta_por_fluxo.py N entrada.mp4 cache.npz indice_da_etiqueta a b [x,y,w,h da pessoa no quadro a]"""
import sys, os, cv2, numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import tira_etiquetas as TE
n, ent, cache, k, a, b = int(sys.argv[1]), sys.argv[2], sys.argv[3], *map(int, sys.argv[4:7])
_, _, x0, y0, x1, y1, _ = TE.E[n][k]; Z = dict(np.load(cache)); ks = sorted(int(s.split('_')[1]) for s in Z if s.startswith(f'{k}_') and s.split('_')[1].isdigit())
X0, X1, Y0, Y1 = max(0, x0 - 150), min(1080, x1 + 190), 0, y1 + 330
F = {i: f[Y0:Y1, X0:X1].copy() for i, f in TE.quadros(ent, a, b + 1)}; H, W = F[a].shape[:2]
hx0, hx1, hy0, hy1 = x0 - 10 - X0, x1 + 10 - X0, y0 - 10, y1 + 10; HO = np.zeros((H, W), np.uint8); HO[hy0:hy1, hx0:hx1] = 1
TOPO = np.zeros((H, W), np.uint8); TOPO[92:150] = 1                      # marca do topo: também não se move com a cena
def ini(i):        # chute inicial: LaMa
    u = min(ks, key=lambda q: abs(q - i)); f = F[i].copy(); g = Z[f'{k}_{u}']; f[y0 - 12:y1 + 12, x0 - 12 - X0:x1 + 12 - X0][3:-3, 3:-3] = g[3:-3, 3:-3]; return f
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1)
gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
def fluxo(p, q, PE):   # onde cada ponto de p estava em q, em duas camadas: pessoa e fundo andam diferente; dentro da etiqueta, vem das bordas
    fl = dis.calc(cv2.cvtColor(p, 6), cv2.cvtColor(q, 6), None); M = cv2.dilate(HO | TOPO, np.ones((9, 9), np.uint8)); R = []
    for lado in (PE, 1 - PE):
        w = (1 - M).astype(np.float32) * cv2.erode(lado, np.ones((7, 7), np.uint8)); r = np.zeros_like(fl); W_ = np.zeros((H, W, 1), np.float32)
        for s, e in ((6, 1), (18, 1e-2), (60, 1e-4), (160, 1e-6)): r += e * cv2.GaussianBlur(fl * w[..., None], (0, 0), s); W_ += e * cv2.GaussianBlur(w, (0, 0), s)[..., None]
        R.append(r / (W_ + 1e-12))
    return R
def leva(PA, fp, ff):  # pessoa no quadro novo: quem, seguindo o movimento dela, cai em cima da pessoa do quadro anterior
    return cv2.remap(PA, gx + fp[..., 0], gy + fp[..., 1], cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
hs = np.s_[hy0:hy1, hx0:hx1]; hh, hw = hy1 - hy0, hx1 - hx0
PES = {}
def passa(ordem):      # por quadro, de onde vem cada ponto coberto: (quadro, x, y, passos), só na área da etiqueta
    S = {}; ant = None; PA = PESSOA
    for i in ordem:
        if ant is None: S[i] = (np.full((hh, hw), i, np.int32), gx[hs].copy(), gy[hs].copy(), np.zeros((hh, hw), np.float32)); ant = i; continue
        fp, ff = fluxo(F[i], F[ant], PA); PV = cv2.dilate(PA, np.ones((9, 9), np.uint8)); PA = leva(PA, fp, ff); fl = np.where(PA[..., None] > 0, fp, ff)[hs]; px, py = gx[hs] + fl[..., 0], gy[hs] + fl[..., 1]; ix = np.clip(np.rint(px).astype(int), 0, W - 1); iy = np.clip(np.rint(py).astype(int), 0, H - 1)
        sj = np.full((hh, hw), ant, np.int32); sx, sy = px.astype(np.float32), py.astype(np.float32); d = np.ones((hh, hw), np.float32)
        c = (ix >= hx0) & (ix < hx1) & (iy >= hy0) & (iy < hy1); pj, qx, qy, pd = S[ant]; u, v = iy[c] - hy0, ix[c] - hx0
        sj[c] = pj[u, v]; sx[c] = qx[u, v] + px[c] - ix[c]; sy[c] = qy[u, v] + py[c] - iy[c]; d[c] = np.minimum(pd[u, v] + 1, 1e4); d[(PA[hs] == 0) & (PV[iy, ix] > 0)] = 1e4;          # fundo que estava atrás da pessoa: ninguém viu ainda
        PES[i] = PA[hs].copy(); S[i] = (sj, sx, sy, d); ant = i
    return S
F[a] = ini(a)          # parte de um quadro já limpo pelo modelo e segue para a frente
PESSOA = np.zeros((H, W), np.uint8)
if len(sys.argv) > 7:
    rx, ry, rw, rh = map(int, sys.argv[7].split(',')); m_ = np.zeros((H, W), np.uint8); cv2.grabCut(F[a], m_, (rx - X0, ry, min(rw, W - (rx - X0) - 1), min(rh, H - ry - 1)), np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    PESSOA = cv2.morphologyEx(((m_ == 1) | (m_ == 3)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); PESSOA = cv2.morphologyEx(PESSOA, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); cv2.imwrite('/tmp/pessoa.jpg', np.hstack([F[a], F[a] * PESSOA[..., None]]))
I = list(range(a, b + 1)); P1 = passa(I)
def pinta(i, S, base):
    sj, sx, sy, d = S[i]; o = base.copy(); m = d < 9e3
    for j in np.unique(sj[m]):
        q = m & (sj == j); o[q] = cv2.remap(F[j], sx, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[q]
    return o
def costura(g, f):     # acerta só o brilho geral pela beirada
    G = f.copy(); G[hs] = g; e = np.zeros((H, W, 1), np.float32); e[hy0 - 12:hy1 + 12, hx0 - 12:hx1 + 12] = 1; e[hs] = 0; q = np.zeros((H, W, 1), np.float32); q[hs] = 1; q[hy0 + 12:hy1 - 12, hx0 + 12:hx1 - 12] = 0; B = lambda z: cv2.GaussianBlur(z, (0, 0), 22).reshape(H, W, -1)
    return g + np.clip(B(f * e) / (B(e) + 1e-4) - B(G * q) / (B(q) + 1e-4), -7, 7)[hs]
FUS = 16
for i in I:
    base = ini(i)[hs].astype(np.float32); f = F[i].astype(np.float32); g = pinta(i, P1, base); v = ((P1[i][3] > 9e3) & (PES.get(i, np.ones((hh, hw), np.uint8)) == 0)).astype(np.uint8)
    if v.any():        # completa com o fundo do lado (nunca com a pessoa)
        G = f.copy(); G[hs] = np.clip(g, 0, 255); Vm = np.zeros((H, W), np.uint8); Vm[hs] = cv2.dilate(v, np.ones((3, 3), np.uint8)); y_ = slice(max(0, hy0 - 40), hy1 + 40); G = cv2.inpaint(G[y_].astype(np.uint8), Vm[y_], 7, cv2.INPAINT_TELEA); g = G[hy0 - y_.start:hy1 - y_.start, hx0:hx1].astype(np.float32)
    g = costura(g, f); t = min(1, (i - a) / 6, (b - i) / FUS); f[hs] = g * t + base * (1 - t)
    Z[f'{k}_{i}'] = np.clip(f + .5, 0, 255).astype(np.uint8)[y0 - 12:y1 + 12, x0 - 12 - X0:x1 + 12 - X0]
np.savez(cache, **Z)
