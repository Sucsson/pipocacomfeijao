"""Vídeo 2 v36: painel TIME DORAMA da pergunta final com o rosto dela no centro.
Sai o plano em que o rosto vinha cortado; o Capitão entra primeiro e o plano dela fica mais lento, travado no rosto. O pedaço que falta à
direita vem do primeiro quadro do mesmo plano, alinhado pelo rosto.
Uso: python3 time_dorama_v36.py entrada.mp4 saida.mp4   (TESTE=q1,q2 gera /tmp/td.jpg)"""
import cv2, numpy as np, os, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W, H = 1080, 1920; X0, X1, Y0, Y1 = 552, 1053, 424, 1197; PW, PH = X1 - X0, Y1 - Y0
I, F = 3578, 3738; TB = 3650; FUS = 8      # painel de I a F; troca de plano em TB
def le(ent, a, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{(a - .5) / 30:.5f}', '-i', ent, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
def limpa(f):      # painel sem a etiqueta: a parte de baixo é o espelho do que está logo acima
    p = f[Y0:Y1, X0:X1].astype(np.float32).copy(); c = 1108 - Y0; n = PH - c
    r = p[c - n:c][::-1]; p[c:] = cv2.GaussianBlur(r, (0, 0), 4); return p
def prepara(ent):
    q = le(ent, 3570, 170); g = lambda i: q[i - 3570]
    B = [limpa(g(i)) for i in range(3622, 3680)]; C = [limpa(g(i)) for i in range(3682, 3710)]
    # rosto: deslocamento de cada quadro em relação ao primeiro (casamento do rosto, encadeado)
    s = [0.]; bx = [200, 215, 330, 440]      # x0, y0, x1, y1 do rosto no 1º quadro
    for a, b in zip(C, C[1:]):
        x = bx[0] + s[-1]; xi = int(round(x)); t = a[bx[1]:bx[3], xi:min(PW, xi + 130)].astype(np.uint8); z = b[bx[1] - 14:bx[3] + 14, max(0, xi - 14):min(PW, xi + 144)].astype(np.uint8)
        m = cv2.minMaxLoc(cv2.matchTemplate(z, t, cv2.TM_CCOEFF_NORMED))[3]; s.append(s[-1] + m[0] - (xi - max(0, xi - 14)))
    s = cv2.GaussianBlur(np.float32(s)[None], (0, 0), 1.5, borderType=cv2.BORDER_REPLICATE)[0]; print('deslocamento do rosto', s.round(0).tolist())
    s -= s[0]; E = []; base = C[0]
    for p, d in zip(C, s):      # trava no rosto e completa a direita com o 1º quadro
        v = PW - d; w = cv2.warpAffine(p, np.float32([[1, 0, -d], [0, 1, 0]]), (PW, PH), borderMode=cv2.BORDER_REPLICATE)
        k = np.clip((v - 6 - np.arange(PW)) / 50, 0, 1).astype(np.float32); k = (k * k * (3 - 2 * k))[None, :, None] if d > 1 else 1
        E.append(w * k + base * (1 - k))
    return q, B, E
def amostra(L, u):
    u = min(max(u, 0), len(L) - 1.001); a = int(u); return L[a] * (1 - u + a) + L[a + 1] * (u - a)
def zoom(p, z, fx, fy):
    w, h = PW / z, PH / z; x, y = (PW - w) * fx, (PH - h) * fy
    return cv2.warpAffine(p, np.float32([[z, 0, -x * z], [0, z, -y * z]]), (PW, PH), flags=cv2.INTER_CUBIC)
eo = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def faz(q, B, E):
    ref = q[3700 - 3570][600:900, 1054:1058].astype(float).mean()
    def fn(i, f):
        o = f.copy(); b = zoom(B[round(min((i - I) * 57 / (TB + FUS - I), 57))], 1.35, 1, .08) if i < TB + FUS else None
        c = zoom(amostra(E, (i - TB) * 27 / (F - 1 - TB)), 1.04 + .05 * (i - TB) / (F - TB), .5, .45) if i >= TB else None
        k = min(1, max(0, (i - TB + 1) / (FUS + 1))); n = b if c is None else c if b is None else b * (1 - k) + c * k
        cl = o.min(2) > 185; y0, a, lum = Y0, 1., 1.
        if i < 3589:      # entrada do painel: sobe e aparece
            l = np.where(cl[380:520, 600:1040].mean(1) > .6)[0]
            if not len(l): return f
            y0 = 380 + l.max() + 1; a = eo((i - 3577.6) / 9)
        if i >= 3734: lum = o[600:900, 1054:1058].astype(float).mean() / ref
        y1 = min(y0 + PH, H); r = f[y0:y1, X0:X1].astype(np.float32)
        z = n if a >= 1 else n * a + q[3577 - 3570][y0:y1, X0:X1] * (1 - a)
        f[y0:y1, X0:X1] = np.clip(z * lum, 0, 255)
        lim = 185 * lum; m = (o.min(2) > lim).astype(np.uint8); m[:1085] = 0; m[1290:] = 0; m[:, :545] = 0; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((17, 5)))      # etiqueta
        m[:, :560] = 0; m[:, 1046:] = 0
        if i >= 3590 and m.sum() > 2500:
            h = cv2.convexHull(cv2.findNonZero(m)); t = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(t, h, 255); t = cv2.GaussianBlur(cv2.dilate(t, np.ones((3, 3))), (0, 0), .8)[..., None] / 255.; f = (o * t + f * (1 - t)).astype(np.uint8)
        return f
    return fn
if __name__ == '__main__':
    ent, sai = sys.argv[1:3]; q, B, E = prepara(ent); fn = faz(q, B, E)
    if os.environ.get('TESTE'):
        L = []
        for i in map(int, os.environ['TESTE'].split(',')):
            g = q[i - 3570].copy(); g = fn(i, g) if I <= i < F else g; g = cv2.resize(g[380:1300], (324, 276), interpolation=3); cv2.putText(g, str(i), (4, 16), 0, .5, (0, 255, 0), 1); L.append(g)
        while len(L) % 7: L.append(L[-1] * 0)
        cv2.imwrite('/tmp/td.jpg', np.vstack([np.hstack(L[k:k + 7]) for k in range(0, len(L), 7)])); sys.exit()
    from remenda_trecho import remenda
    remenda(ent, sai, [(I, F, fn)], 31_300_000)
