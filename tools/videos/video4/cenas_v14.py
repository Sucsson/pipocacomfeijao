"""Vídeo 4 · v14 (30/12/2026): as animações desenhadas por código dão lugar às dez ilustrações do André (ChatGPT), animadas com câmera, profundidade,
luz e camadas recortadas. Mesmo método da v27 do vídeo 2 e da v12 do vídeo 3. As notas do Tubarão e o piano da mixagem comandam as cordas e os dedos.
uso: python3 cenas_v14.py entrada.mp4 saida.mp4 [teto]      (TESTE=q1,q2,... gera folha em /tmp/v4.jpg)"""
import os, sys, math, json, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/..', AQ + '/../lib', AQ + '/../video2']
import cenas_v27 as C
from cenas_v27 import P, W, H, FH, D, oval, suave, ks, filma, luz, masc, pisca, cheia, grao, neve
C.LEG = json.load(open(AQ + '/cenas_v14_legendas.json')); _I = {}; NW = 941.
def arte(n):
    if n not in _I: im = cv2.imread(f'{AQ}/arte/{n}.jpg'); im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(im, (0, 0), 1.6); _I[n] = cv2.addWeighted(im, 1.4, b, -.4, 0)
    return _I[n]
def png(n, f=-1): return masc('png' + n, lambda: cv2.resize(cv2.imread(f'{AQ}/arte/{n}.png', f), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
def prof(n, s, *os_): return masc('p' + n, lambda: cv2.GaussianBlur(oval(s, *os_), (0, 0), 8))
def brilho(n, s, *os_, b=9): return masc('b' + n, lambda: suave(oval(s, *os_), b, s))
def g2(u, v, x, y, rx, ry): return np.exp(-(((u - x) / rx) ** 2 + ((v - y) / ry) ** 2))
def gira(X, Y, u, v, s, x, y, r, a):      # disco (carretel) girando: x, y, r em pixels da arte original
    dx, dy = X - 2 * x, Y - 2 * y; m = np.clip((r - np.hypot(dx, dy) / 2) / 3, 0, 1); c, z = math.cos(a), math.sin(a); return X + m * (c * dx + z * dy - dx), Y + m * (-z * dx + c * dy - dy)
def c1(i):          # a orquestra calada: só a gota cai, e o maestro pede silêncio
    im = arte('1-fundo').copy(); s = im.shape; t = i / 30; q = max(0, i - 1152) / 30; dy = 2 * (326 + 900 * q * q); a = 1 - P.sm((dy / 2 - 430) / 60)
    if a > 0: o = arte('1-orquestra')[590:714, 942:1006]; m = masc('gota', lambda: cv2.GaussianBlur(cv2.ellipse(np.zeros((124, 64), np.float32), (32, 62), (20, 40), 0, 0, 360, 1, -1), (0, 0), 3))[..., None] * a; y = int(dy) - 62; r = im[y:y + 124, 942:1006]; r[:] = (r * (1 - m) + o * m).astype(np.uint8)
    L = brilho('1', s, (.52, .1, .12, .16, 1), (.45, .4, .3, .12, .5)); p = prof('1', s, (.55, .85, .38, .3, 1), (.5, .62, .16, .12, 1), (.05, .1, .2, .2, .9), (.95, .1, .2, .2, .9), (.5, .45, .55, .14, .4))
    def o(u, v, X, Y):
        for n, (x, y) in enumerate(((.15, .42), (.31, .39), (.5, .31), (.6, .4), (.76, .43), (.88, .52), (.2, .54), (.47, .53), (.79, .3), (.95, .35))): g = g2(u, v, x, y, .07, .055); X = X + g * 5 * np.sin(t * 1.5 + n * 1.7 + v * 20); Y = Y - g * 6 * math.sin(t * 1.9 + n * 2.1)       # os lençóis respiram
        return X, Y
    return filma(luz(im, L, .05 + .06 * math.sin(t * 1.6)), p, ks([(1101, .5, .44, 1.0), (1136, .52, .3, 1.35), (1158, .52, .27, 1.5), (1180, .6, .5, 1.35), (1210, .66, .62, 1.75)], i), onda=o, amp=36)
BOW = ((320, 730), (600, 285))
GOLPES = [48.44 - .61 * k for k in range(9, -1, -1)]      # v15: um golpe de arco para cada golpe das cordas no som (trilha_miolo.py); o último já é o do filme
def c2(i):          # o arco vira faca: o som de Psicose nasce com o desenho e segue até o grito
    im = arte('2-violino'); s = im.shape; t = i / 30; n = max([k for k, g in enumerate(GOLPES) if t >= g - .02] or [-1]); f = P.sm((i - 1290) / 150); dt = t - GOLPES[n] if n >= 0 else 9; q = 1 - (1 - np.clip((dt + .02) / .4, 0, 1)) ** 3; lado = 1 if n % 2 else -1
    golpe = float((lado * (2 * q - 1) if n > 0 else lado * q) * (27 + 17 * f)); hit = math.exp(-max(0, dt) * 6) if n >= 0 else 0; dx, dy = .533, -.846
    L = brilho('2', s, (.42, .3, .3, .16, 1), (.65, .4, .2, .2, .6)); V = brilho('2v', s, (.57, .235, .05, .05, 1), (.53, .27, .05, .04, 1), b=4)
    def o(u, v, X, Y):
        px, py = u * NW - BOW[0][0], v * 1672 - BOW[0][1]; al = px * dx + py * dy; pe = px * -dy + py * dx; m = np.exp(-(pe / 34) ** 2) * np.clip((al + 40) / 40, 0, 1) * np.clip((590 - al) / 60, 0, 1); m = np.maximum(m, g2(u, v, .36, .395, .07, .04)); m = np.maximum(m, .55 * g2(u, v, .22, .385, .13, .045))
        X = X - m * golpe * 2 * dx * .8; Y = Y - m * golpe * 2 * dy * .8; c = np.clip((v - .08) * 6, 0, 1) * np.clip((.93 - u) * 12, 0, 1); return X + c * (3 + 6 * hit) * np.sin(u * 40 - t * 3 + v * 5), Y
    r = np.random.default_rng(i); tr = tuple(float(x) for x in r.uniform(-6, 6, 2) * hit * (.4 + .6 * f)); p = prof('2', s, (.9, .85, .2, .2, 1), (.95, .5, .08, .16, .8), (.82, .1, .12, .06, .9), (.4, .4, .4, .35, .4))
    return filma(luz(im, L * (.03 + .05 * pisca(t) + (.14 + .1 * f) * hit) + V * (.08 + (.35 + .3 * f) * hit), 1), p, ks([(1286, .62, .2, 1.45), (1340, .5, .34, 1.0), (1388, .47, .31, 1.12), (1401, .45, .29, 1.4), (1462, .46, .26, 1.85)], i), tremor=tr, onda=o, amp=34)
def c3(i):          # a sombra na parede é um crime; a mesa mostra o melão
    im = arte('3-fundo').copy(); s = im.shape; t = i / 30; e = 88 * (1 - P.sm((i - 1722) / 21)) + 3 * math.sin(t * 5) * (i < 1722)
    # sombra da faca, no próprio eixo, entrando na sombra do melão
    x0, y0, x1, y1 = 600, 380, 1100, 1080; yy, xx = masc('g3s', lambda: np.mgrid[y0:y1, x0:x1].astype(np.float32)); ux, uy = -.571, .82; es = 2 * e * .75; X = xx + ux * es; Y = yy + uy * es; k = np.maximum(0, (X - 750) * ux + (Y - 1000) * uy + 60); R = cv2.remap(png('3-sombra', 0), X - ux * k, Y - uy * k, cv2.INTER_LINEAR).astype(np.float32) / 255
    R = np.where((xx - 750) * ux + (yy - 1000) * uy > -30, 1, R); reg = im[y0:y1, x0:x1]; reg[:] = (reg * R[..., None]).astype(np.uint8)
    x0, y0, x1, y1 = 840, 860, 1500, 1880; yy, xx = masc('g3f', lambda: np.mgrid[y0:y1, x0:x1].astype(np.float32)); ux, uy = -.408, .913; S = (xx - 930) * ux + (yy - 1836) * uy; k = np.where(S < -300 - 2 * e, 2 * e, S * (300 / (300 + 2 * e) - 1)).astype(np.float32); F = cv2.remap(png('3-faca'), xx + ux * k, yy + uy * k, cv2.INTER_LINEAR); al = F[..., 3:].astype(np.float32) / 255 * np.clip(3 - ((xx - 930) * ux + (yy - 1836) * uy), 0, 1)[..., None]
    reg = im[y0:y1, x0:x1]; reg[:] = (reg * (1 - al) + F[..., :3] * al).astype(np.uint8)
    L = brilho('3', s, (.78, .08, .18, .07, 1), (.33, .26, .28, .16, .7), (.41, .62, .22, .12, .5)); p = prof('3', s, (.8, .5, .16, .26, 1), (.41, .62, .22, .13, .8), (.03, .75, .15, .06, 1), (.8, .06, .22, .1, .9))
    def o(u, v, X, Y): X, Y = gira(X, Y, u, v, s, 51, 788, 54, t * 3.2); return gira(X, Y, u, v, s, 171, 791, 52, t * 3.2)
    return filma(luz(im, L, .04 + .09 * pisca(t)), p, ks([(1697, .36, .24, 1.75), (1720, .39, .3, 1.6), (1745, .47, .5, 1.3), (1770, .47, .53, 1.4)], i), onda=o, amp=36)
def c4(i):          # o monstro era uma máquina quebrada; o chute não resolve
    im = arte('4-tubarao'); s = im.shape; t = i / 30; x = (i - 1786) / 30; ch = P.sm((i - 1778) / 7) * (1 - P.sm((i - 1789) / 9)); tr = math.exp(-x * 5) * math.sin(x * 55) if x > 0 else 0; L = brilho('4', s, (.045, .24, .06, .04, 1), (.9, .4, .12, .05, .6), (.5, .47, .13, .09, .25))
    def o(u, v, X, Y):
        g = g2(u, v, .77, .53, .08, .025); X = X + g * 26 * (ch - .25); b = np.clip(1.3 - ((u - .5) / .42) ** 2 - ((v - .4) / .19) ** 2, 0, 1); return X + b * tr * 9, Y + b * tr * 6
    p = prof('4', s, (.1, .62, .14, .2, 1), (.93, .58, .1, .14, 1), (.15, .72, .25, .1, 1), (.5, .43, .4, .16, .55), (.5, .85, .6, .14, .8)); return filma(luz(im, L * (.06 + .12 * pisca(t)), 1), p, ks([(1760, .32, .33, 1.65), (1785, .5, .43, 1.12), (1812, .5, .44, 1.0)], i), onda=o, amp=38)
BEAT = [1958 + 30 * b for b in (1.14, 1.56, 2.25, 2.7, 3.1, 3.45, 3.75, 4.0, 4.2, 4.38, 4.53, 4.66, 4.78, 4.89, 4.99, 5.08, 5.2)]
def c5(i):          # as duas notas são o tubarão: cada nota do som faz uma corda vibrar, e o contrabaixo sobe
    im = arte('5-contrabaixo'); s = im.shape; t = i / 30; env = [0., 0.]
    for n, b in enumerate(BEAT):
        if i >= b: env[n % 2] = max(env[n % 2], math.exp(-(i - b) / 30 * (2.6 if n < 16 else 1.6)))
    sobe = P.sm((i - 2036) / 100); XT, XB = np.float32([472, 484, 496, 509]) / NW, np.float32([297, 364, 434, 500]) / NW; T = masc('v5', lambda: np.mgrid[0:s[0] // 4, 0:s[1] // 4].astype(np.float32)); v_, u_ = T[0] * 4 / s[0], T[1] * 4 / s[1]; A = lambda u, v: [np.exp(-((u - (XT[j] + (XB[j] - XT[j]) * np.clip((v - .272) / .485, 0, 1.4))) / .0075) ** 2) for j in range(4)]
    cord = masc('c5', lambda: [cv2.resize(x * np.clip((v_ - .26) * 30, 0, 1), (s[1], s[0])) for x in A(u_, v_)]); L = brilho('5', s, (.55, .04, .22, .06, 1), (.52, .14, .3, .1, .5)); M = sum(cord[j] * env[j // 2] for j in range(4)) * 1.1 if max(env) > .02 else 0
    def o(u, v, X, Y):
        b = np.clip(1.25 - ((u - .5) / .44) ** 2 - ((v - .72) / .5) ** 2, 0, 1); b = b * b * (3 - 2 * b); Y = Y + b * 120 * (sobe - .25); vv = v + b * 120 * (sobe - .25) / s[0]; w = np.sin(np.pi * np.clip((vv - .272) / .485, 0, 1))
        if max(env) > .02:
            for j, g in enumerate(A(u, vv)): X = X + g * w * 15 * env[j // 2] * math.sin(i * 2.3 + j)
        g = g2(u, v, .53, .06, .06, .05); return X + g * 12 * np.sin(t * 5 + v * 60) + np.clip(.1 - v, 0, .1) * 60 * np.sin(u * 30 + t * 2), Y
    p = prof('5', s, (.5, .75, .45, .32, 1), (.52, .3, .12, .1, .8)); f = filma(luz(im, L * (.05 + .07 * math.sin(t * 1.7)) + M, 1), p, ks([(1958, .53, .1, 1.75), (1986, .47, .42, 1.15), (2006, .45, .52, 1.3), (2040, .45, .5, 1.35), (2075, .46, .46, 1.25), (2114, .5, .28, 1.45), (2142, .53, .1, 1.8), (2168, .53, .09, 1.95)], i), onda=o, amp=44); return neve(f, t, .35, 60, vento=.02)
NOTA = [2164.5 + 8.4 * k for k in range(4)]
def c6(i):          # os dois dedos batem nas quatro notas do som; ele ri, e ninguém olha pela janela
    im = arte('6-piano').copy(); s = im.shape; t = i / 30; dx = P.lerp(-64, 40, (i - 2158) / 66); fd = arte('6-fundo'); v = masc('vid', lambda: (png('6-vidro', 0).astype(np.float32) / 255)[:1340, 400:, None]); M = np.float32([[1, 0, dx - 400], [0, 1, 5 * math.sin(t * 1.3)]]); r = cv2.warpAffine(fd, M, (s[1] - 400, 1340), borderMode=cv2.BORDER_REFLECT); reg = im[:1340, 400:]; reg[:] = (reg * (1 - v) + r * v).astype(np.uint8)
    d = [0, 0]; 
    for n, q in enumerate(NOTA):
        if q - 3 < i < q + 7: d[n % 2] = P.sm((i - q + 3) / 3) * (1 - P.sm((i - q - 1) / 5))
    ri = P.sm((i - 2176) / 8); L = brilho('6', s, (.12, .24, .1, .05, 1), (.6, .05, .4, .06, .4))
    def o(u, v, X, Y):
        Y = Y - g2(u, v, .055, .672, .045, .02) * (26 * d[0] - 12); Y = Y - g2(u, v, .25, .633, .035, .018) * (22 * d[1] - 10); g = g2(u, v, .88, .42, .16, .1); return X + g * 4 * ri * math.sin(t * 31), Y + g * 12 * ri * math.sin(t * 27)
    p = prof('6', s, (.48, .68, .3, .26, 1), (.1, .6, .2, .16, .9), (.9, .65, .14, .1, 1), (.85, .45, .2, .1, .45)); return filma(luz(im, L, .05 + .08 * pisca(t)), p, ks([(2160, .16, .62, 1.75), (2180, .4, .54, 1.3), (2196, .62, .4, 1.12), (2224, .66, .36, 1.2)], i), onda=o, amp=40)
def c7(i):          # dois remam o mesmo barco: imagem e música; o rastro é o lucro
    im = arte('7-barco'); s = im.shape; t = i / 30; r = t * 2 * math.pi * .72; yy = np.arange(s[0], dtype=np.float32)[:, None] / s[0]; ouro = masc('m7', lambda: cv2.GaussianBlur(((im[..., 2] > 170) & (im[..., 1] > 110) & (im[..., 0] < 130)).astype(np.float32) * (yy > .47), (0, 0), 2)); fx = (i - 2262) / 52; L = brilho('7', s, (.55, .21, .12, .07, 1), (.55, .27, .12, .04, .8))
    M = L * (.05 + .06 * math.sin(t * 1.8)) + ouro * (.1 * np.sin(yy * 60 - t * 5) + .75 * np.exp(-((yy - (.47 + .55 * fx)) / .05) ** 2))
    def o(u, v, X, Y):
        b = np.clip(1.35 - ((u - .5) / .36) ** 2 - ((v - .34) / .17) ** 2, 0, 1); b = b * b * (3 - 2 * b); Y = Y + b * 7 * math.sin(r + .8); m = np.clip((v - .245) * 14, 0, 1) * (1 - b); X = X + m * 7 * np.sin(v * 90 - t * 2.4 + u * 7); Y = Y + m * 9 * np.sin(u * 13 + t * 2 + v * 40)
        for x in (.06, .955): g = g2(u, v, x, .425, .1, .05); Y = Y + g * 30 * math.sin(r); X = X + g * 16 * math.cos(r) * (1 if x < .5 else -1)          # os remos
        for x, z in ((.18, 1), (.82, -1)): g = g2(u, v, x, .315, .09, .045); Y = Y + g * 12 * math.sin(r); X = X + g * 8 * math.cos(r) * z
        return X, Y
    p = prof('7', s, (.5, .92, .7, .2, 1), (.5, .37, .34, .12, .65), (.5, .65, .6, .15, .75)); return filma(luz(im, M, 1), p, ks([(2215, .5, .24, 1.6), (2256, .5, .28, 1.35), (2296, .46, .5, 1.12), (2326, .5, .55, 1.0), (2366, .5, .46, 1.0)], i), onda=o, amp=40)
def c8(i):          # a lanterna do editor troca a estação: em "trocou a trilha", o inverno vira primavera
    im = arte('8-hotel'); s = im.shape; t = i / 30
    def pre():
        m = np.zeros(s[:2], np.float32); cv2.fillPoly(m, [np.int32([(440, 826), (578, 640), (694, 512), (826, 402), (880, 392), (941, 414), (941, 1006), (800, 1000), (655, 962), (500, 926), (478, 905), (462, 860)]) * 2], 1); m = cv2.GaussianBlur(m, (0, 0), 5); g = im.astype(np.float32).mean(2, keepdims=True); inv = (im * .12 + g * .88) * np.float32([1.12, .92, .78]) * .36; yy, xx = np.mgrid[0:s[0], 0:s[1]].astype(np.float32); return m[..., None], inv, np.hypot(xx - 980, yy - 1740)[..., None] / 1100
    m, inv, d = masc('h8', pre); on = np.clip((i - 2538) / 11 * 1.5 - d, 0, 1) if i < 2552 else 1.; on = on * (.55 if i in (2541, 2542, 2545) else 1); k = m * (1 - on)
    q = im if i >= 2552 else (im * (1 - k) + inv * k).astype(np.uint8); al = P.sm((i - 2538) / 10); L = brilho('8', s, (.2, .085, .13, .03, 1)) * (.05 + .08 * pisca(t)) + brilho('8l', s, (.53, .51, .05, .035, 1), (.8, .4, .2, .12, .35)) * al * (.12 + .06 * math.sin(t * 6))
    def o(u, v, X, Y):
        X, Y = gira(X, Y, u, v, s, 57, 249, 47, t * 2.6); X, Y = gira(X, Y, u, v, s, 167, 263, 47, t * 2.6)
        for a, b, rx, ry in ((.94, .43, .08, .04), (.83, .47, .06, .03), (.95, .53, .08, .03)): X = X + g2(u, v, a, b, rx, ry) * 7 * al * np.sin(t * 2.6 + v * 60)
        g = g2(u, v, .49, .54, .07, .05); return X - g * 10 * math.sin(t * 1.4) * (1 - al), Y - g * 14 * (1 - al)
    p = prof('8', s, (.2, .6, .24, .18, 1), (.3, .72, .34, .1, 1), (.85, .9, .3, .14, 1), (.6, .38, .4, .14, .4), (.1, .08, .25, .12, .6)); c = ks([(2409, .16, .2, 1.6), (2448, .4, .4, 1.12), (2496, .5, .42, 1.0), (2530, .5, .43, 1.35), (2552, .62, .43, 1.3), (2602, .78, .42, 1.6)], i)
    f = filma(luz(q, L, 1), p, c, onda=o, amp=34); nv = filma(masc('n8', lambda: suave(oval(s, (.35, .36, .45, .13, 1), (.75, .1, .3, .12, .8)), 7, s) * (1 - m[..., 0] * .999)), None, c)[..., None]; n2 = filma(m[..., 0] * 1., None, c)[..., None] * (1 - al); return neve(f, t, .8, 130, mask=np.clip(nv + n2, 0, 1))
def c9(i):          # aplausos para quem só mexeu no som
    im = arte('9-fundo').copy(); s = im.shape; t = i / 30; cf = png('9-confete'); M = np.float32([[1, 0, 10 * math.sin(t * 2)], [0, 1, (i - 2755) * 2.3]]); R = cv2.warpAffine(cf, M, (s[1], 1660)); al = R[..., 3:].astype(np.float32) / 255 * masc('a9', lambda: suave(oval(s, (.5, .25, .42, .23, 1)), 5, s)[:1660, :, None]) * (.8 + .2 * math.sin(t * 9)); reg = im[:1660]; reg[:] = (reg * (1 - np.clip(al, 0, 1)) + R[..., :3] * np.clip(al, 0, 1)).astype(np.uint8)
    L = brilho('9', s, (.6, .35, .06, .13, 1), (.55, .08, .12, .1, .5), (.55, .5, .15, .03, .6))
    PAL = [(.29, .677, 0), (.395, .583, 1.4), (.53, .615, 2.3), (.775, .68, 3.1), (.285, .815, 4.4), (.485, .86, .9), (.915, .84, 2.8), (.69, .578, 5.1), (.045, .625, 1.9), (.15, .557, 3.7), (.835, .565, .4)]
    def o(u, v, X, Y):
        for x, y, f in PAL: g = g2(u, v, x, y, .055, .038); X = X + g * (u - x) * s[1] * .34 * math.sin(t * 27 + f * 2); Y = Y + g * 5 * math.sin(t * 27 + f * 2)
        g = g2(u, v, .6, .33, .05, .04); return X - g * 5 * math.sin(t * 3), Y - g * 14 * P.sm((i - 2740) / 16)
    p = prof('9', s, (.5, .88, .7, .2, 1), (.5, .65, .6, .1, .75), (.05, .1, .25, .22, .9), (.95, .1, .25, .22, .9)); return filma(luz(im, L, .06 + .09 * pisca(t)), p, ks([(2713, .58, .3, 1.75), (2748, .52, .4, 1.2), (2800, .5, .47, 1.0)], i), onda=o, amp=42)
FIO = np.float32([(505, 1348), (420, 1375), (362, 1432), (300, 1410), (235, 1360), (190, 1230), (170, 1090), (172, 980), (200, 850), (258, 725), (330, 692), (400, 682), (445, 640), (480, 590), (530, 540), (600, 505), (700, 500), (795, 480), (820, 400)])
def c10(i):         # o monstro some do escuro e sobe pelo fio até o ouvido
    im = arte('10-quarto'); s = im.shape; t = i / 30; ab = P.sm((i - 2884) / 5) * (1 - P.sm((i - 2930) / 6)) * (0 if 2907 <= i <= 2910 else 1); E = brilho('10', s, (.6, .776, .045, .016, 1), (.767, .774, .045, .016, 1), b=3); k = (i - 2938) / 40; pul = 0
    S = masc('s10', lambda: np.concatenate([[0], np.cumsum(np.hypot(*np.diff(FIO, axis=0).T))]))
    if 0 <= k <= 1.15:
        q = P.sm(min(k, 1)) * S[-1]; x, y = np.interp(q, S, FIO[:, 0]), np.interp(q, S, FIO[:, 1]); T = masc('g10', lambda: np.mgrid[0:s[0] // 4, 0:s[1] // 4].astype(np.float32)); r2 = (T[1] * 2 - x) ** 2 + (T[0] * 2 - y) ** 2; pul = cv2.resize(np.exp(-r2 / 8.5 ** 2) + .22 * np.exp(-r2 / 42. ** 2), (s[1], s[0])) * (1 - P.sm((k - 1) / .15))
    F = brilho('10f', s, (.575, .25, .06, .05, 1), (.865, .245, .07, .055, 1), b=6); vb = P.sm((i - 2976) / 4) * math.exp(-max(0, i - 2980) / 30 * 1.1); A = brilho('10a', s, (.2, .13, .07, .02, 1)); im2 = luz(im, E * (-.97 * (1 - ab) + ab * (.15 + .2 * math.sin(t * 9))) + F * vb * (.45 + .3 * math.sin(i * 1.9)) + A * .1 * pisca(t), 1)
    if not isinstance(pul, int): im2 = np.clip(im2 + pul[..., None] * np.float32([40, 70, 235]), 0, 255).astype(np.uint8)       # brasa do vermelho dos olhos subindo pelo fio
    def o(u, v, X, Y):
        g = g2(u, v, .575, .25, .05, .05) + g2(u, v, .865, .245, .05, .05); X = X + g * 5 * vb * math.sin(i * 2.1)
        for x in (.666, .76): g = g2(u, v, x, .184, .032, .011); Y = Y - g * (v - .184) * s[0] * .22 * vb          # olhos arregalam
        return X, Y + g2(u, v, .55, .37, .4, .06) * 7 * math.sin(t * (2.2 + 2 * vb))
    p = prof('10', s, (.5, .55, .7, .1, .7), (.3, .88, .5, .1, 1), (.7, .2, .2, .12, .5), (.1, .15, .15, .15, .4)); return filma(im2, p, ks([(2851, .56, .36, 1.0), (2876, .64, .42, 1.1), (2893, .66, .76, 1.75), (2932, .64, .77, 1.95), (2944, .4, .76, 1.6), (2962, .3, .52, 1.45), (2980, .7, .25, 1.6), (3012, .72, .23, 1.85)], i), onda=o, amp=36)
CEN = [(1101, 1204, [(1101, c1)]), (1286, 1458, [(1286, c2)]), (1697, 1810, [(1697, c3), (1764, c4)]), (1958, 2360, [(1958, c5), (2159, c6), (2215, c7)]), (2409, 2597, [(2409, c8)]), (2713, 2797, [(2713, c9)]), (2851, 3009, [(2851, c10)])]
SECO = {1958}       # aqui o vídeo já tinha corte seco
def sem_play(i, f):      # ícone de play que veio na gravação do corredor (2797 a 2811), já apagado em arte/play-limpo.png
    k = i - 2797
    if 0 <= k < 15: f = f.copy(); f[476:556, 440:520] = masc('play', lambda: cv2.imread(AQ + '/arte/play-limpo.png'))[:, 80 * k:80 * k + 80]
    return f
def monta(ent):
    c = cv2.VideoCapture(ent); g = lambda n: (c.set(1, n), c.read()[1])[1]; TR = []
    for a, b, S in CEN:
        an, de = g(a - 1), sem_play(b, g(b))
        def fn(i, f, a=a, b=b, S=S, an=an, de=de):
            j = max([n for n, x in enumerate(S) if x[0] <= i] or [0]); q = S[j][1](i).astype(np.float32)
            if j and i < S[j][0] + D: k = P.sm((i - S[j][0] + 1) / D); q = q * k + S[j - 1][1](i).astype(np.float32) * (1 - k)
            q = C.legenda(P.topo(cheia(grao(q, i)), 4), i)
            for k, o in ((1 if a in SECO else P.sm((i - a + 1) / D), an), (P.sm((b - i) / D), de)):
                if k < 1: q = cv2.addWeighted(q, k, o, 1 - k, 0)
            return q
        TR.append((a, b, fn))
    TR.append((2797, 2812, sem_play)); TR.sort(key=lambda x: x[0]); return TR
if __name__ == '__main__':
    ent = sys.argv[1]; TR = monta(ent)
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); r = []
        for i in map(int, os.environ['TESTE'].split(',')):
            c.set(1, i); f = c.read()[1]
            for a, b, fn in TR:
                if a <= i < b: f = fn(i, f)
            f = cv2.resize(f, (216, 384), interpolation=3); cv2.putText(f, str(i), (4, 12), 0, .42, (0, 255, 0), 1); r.append(f)
        while len(r) % 10: r.append(r[0] * 0)
        cv2.imwrite('/tmp/v4.jpg', np.vstack([np.hstack(r[k:k + 10]) for k in range(0, len(r), 10)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 33_000_000)
