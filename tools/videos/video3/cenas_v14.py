"""Vídeo 3 · v14 (31/12/2026; a v12 é a mesma sem as cenas c11 e c12, a v13 sem a c12): as animações desenhadas por código dão lugar às ilustrações do André (ChatGPT), animadas com câmera, profundidade e luz.
Mesmo método da v27 do vídeo 2 (../video2/cenas_v27.py). As onze imagens entraram.
uso: python3 cenas_v14.py entrada.mp4 saida.mp4 [teto]      (TESTE=q1,q2,... gera folha em /tmp/v3.jpg)"""
import os, sys, math, json, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/..', AQ + '/../lib', AQ + '/../video2']
import cenas_v27 as C
from cenas_v27 import P, W, H, FH, D, oval, suave, ks, filma, luz, masc, pisca, cheia, grao
C.LEG = json.load(open(AQ + '/cenas_v14_legendas.json')); _I = {}
def arte(n):
    if n not in _I:
        im = cv2.imread(f'{AQ}/arte/{n}.jpg'); k = 1882 / im.shape[1] if im.shape[0] > im.shape[1] * 1.5 else 3000 / im.shape[0]; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(im, (0, 0), 1.6); _I[n] = cv2.addWeighted(im, 1.4, b, -.4, 0)
    return _I[n]
def prof(n, s, *os_): return masc('p' + n, lambda: cv2.GaussianBlur(oval(s, *os_), (0, 0), 8))
def brilho(n, s, *os_, b=9): return masc('b' + n, lambda: suave(oval(s, *os_), b, s))
def poeira(fr, t, m, k=1., n=90, cor=(120, 190, 245)):       # pó suspenso na luz, subindo devagar
    a = np.zeros((FH // 2, W // 2), np.float32)
    for x, y, d, f in C.FL[:n]:
        yy = (y - t * (.012 + .03 * d)) % 1.04; xx = (x + .02 * math.sin(t * .7 + f)) % 1; cv2.circle(a, (int(xx * W / 2 * 16), int(yy * FH / 2 * 16)), int((.7 + 1.9 * d ** 3) * 16), (.3 + .5 * d) * (.6 + .4 * math.sin(t * 2 + f)), -1, cv2.LINE_AA, 4)
    a = cv2.resize(cv2.GaussianBlur(a, (0, 0), .9), (W, FH)) * m * k; return np.clip(fr + a[..., None] * np.float32(cor), 0, 255)
def janela(m, c): return filma(m, None, c)
def g2(u, v, x, y, rx, ry): return np.exp(-(((u - x) / rx) ** 2 + ((v - y) / ry) ** 2))
def c1(i):          # o reflexo desconfia antes do dono: a sobrancelha sobe em "se questionou"
    im = arte('1-espelho'); s = im.shape; t = i / 30; e = P.sm((i - 334) / 22); L = brilho('1', s, (.58, .11, .2, .07, 1), (.62, .28, .25, .16, .45)); p = prof('1', s, (.2, .55, .34, .42, 1), (.95, .65, .1, .16, .6))
    def o(u, v, X, Y):
        r = g2(u, v, .655, .32, .13, .13); X = X - r * (7 + 9 * math.sin(t * 1.1)) ; Y = Y + r * (5 * math.sin(t * 1.6) + 10 * e)
        return X, Y + g2(u, v, .612, .2655, .05, .012) * (-9 + 20 * e) * 1.2
    return filma(luz(im, L, .04 + .1 * pisca(t)), p, ks([(255, .42, .36, 1.0), (300, .46, .35, 1.12), (345, .64, .31, 1.6), (392, .64, .3, 1.85)], i), onda=o, amp=34)
def c2(i):          # todos emocionados com o que não está lá
    im = arte('2-pedestal'); s = im.shape; t = i / 30; fim = P.sm((i - 505) / 30); L = brilho('2', s, (.52, .1, .14, .2, .8), (.51, .3, .2, .14, 1), (.51, .43, .24, .05, .8)); p = prof('2', s, (.12, .65, .26, .28, 1), (.85, .78, .24, .22, 1), (.88, .5, .16, .12, .6), (.5, .5, .22, .12, .35))
    c = ks([(372, .16, .5, 1.85), (425, .3, .47, 1.5), (470, .5, .48, 1.0), (505, .5, .46, 1.04), (560, .51, .37, 1.7), (585, .51, .37, 1.75)], i); f = filma(luz(im, L, .05 + .07 * math.sin(t * 1.3) + .16 * fim), p, c, amp=34); return poeira(f, t, janela(L, c), .9)
def c3(i):          # do gramofone sem disco sai a lembrança; no fim a câmera volta para a corneta
    im = arte('3-gramofone'); s = im.shape; t = i / 30; L = brilho('3', s, (.62, .45, .13, .09, 1), (.05, .2, .12, .08, .7), (.55, .16, .35, .13, .4)); p = prof('3', s, (.65, .55, .25, .16, 1), (.6, .7, .5, .08, 1), (.1, .5, .2, .2, .45), (.88, .5, .15, .15, .5)); F = brilho('3f', s, (.52, .15, .37, .115, 1), (.62, .28, .14, .07, 1), (.58, .345, .07, .035, .7), b=6)
    F4 = masc('f4', lambda: cv2.resize(F, (s[1] // 4, s[0] // 4)))
    def o(u, v, X, Y):
        m = cv2.remap(F4, (u * F4.shape[1]).astype(np.float32), (v * F4.shape[0]).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return X + m * 13 * np.sin(v * 38 + t * 2.6 + u * 5), Y + m * 10 * np.sin(u * 24 - t * 2.1 + v * 9)
    return filma(luz(im, L, .06 + .12 * math.sin(t * 2.0) * math.sin(t * .9 + 1)), p, ks([(944, .64, .47, 1.8), (962, .63, .43, 1.75), (1000, .58, .19, 1.45), (1028, .5, .42, 1.0), (1055, .5, .44, 1.03), (1104, .64, .47, 1.95)], i), onda=o)
def c4(i):          # a busca: a lanterna varre a lata vazia; depois, as outras latas também estão vazias
    im = arte('4-arquivo'); s = im.shape; t = i / 30; x = .53 + .075 * math.sin((i - 1210) / 30 * 1.5); fx = brilho('4', s, (.53, .57, .16, .05, 1), b=7); xx = np.arange(s[1], dtype=np.float32)[None] / s[1]; foco = fx * (.05 + .42 * np.exp(-((xx - x) / .07) ** 2))
    LT = [(.09, .15), (.16, .355), (.32, .275), (.41, .185), (.96, .065), (.96, .295), (.98, .43), (.82, .26)]; Ls = masc('l4b', lambda: [suave(oval(s, (a, b, .075, .045, 1)), 5, s) for a, b in LT]); esc = sum(m * (-.5 + (.5 + .55 * P.sm((i - 1494 - 5 * n) / 7)) * (i >= 1430) + (.5 if i < 1430 else 0) + .06 * pisca(t, n)) if i >= 1400 else m * .06 * pisca(t, n) for n, m in enumerate(Ls))
    if 1400 <= i < 1430: q = P.sm((i - 1400) / 30); esc = sum(m * (-.5 * q + .06 * pisca(t, n)) for n, m in enumerate(Ls))
    elif i >= 1430: esc = sum(m * (-.5 + 1.0 * P.sm((i - 1494 - 5 * n) / 7) + .06 * pisca(t, n)) for n, m in enumerate(Ls))
    gx = ((i - 1210) / 95) % 1.35 - .15; fita = brilho('4g', s, (.3, .76, .32, .05, 1), (.6, .9, .45, .05, 1), (.2, .85, .25, .05, 1), b=9) * np.exp(-((xx - gx) / .1) ** 2) * .3
    p = prof('4', s, (.5, .88, .6, .13, 1), (.4, .55, .3, .15, .75), (.04, .3, .12, .35, .55), (.96, .3, .12, .35, .55)); c = ks([(1205, .42, .42, 1.5), (1262, .45, .5, 1.5), (1330, .5, .56, 1.25), (1385, .5, .5, 1.0), (1425, .5, .5, 1.05), (1478, .53, .575, 2.0), (1492, .53, .575, 2.05), (1522, .4, .27, 1.25), (1560, .5, .26, 1.18)], i)
    return poeira(filma(luz(im, foco + esc + fita, 1), p, c, amp=36), t, janela(masc('v4', lambda: suave(oval(s, (.47, .54, .13, .06, 1), (.64, .2, .1, .2, .5)), 9, s)), c), .8)
def c5(i):          # o fio treme com a voz; a luz da mensagem corre até a Terra em "problema"
    im = arte('5-lata'); s = im.shape; t = i / 30; A_, B_ = (.35, .475), (.9, .19); fala = P.sm((i - 2324) / 5) * (1 - P.sm((i - 2392) / 8)); k = (i - 2332) / 46; T = masc('t5', lambda: np.mgrid[0:s[0] // 4, 0:s[1] // 4].astype(np.float32)); v_, u_ = T[0] * 4 / s[0], T[1] * 4 / s[1]
    fio = np.polyfit([.351, .45, .556, .664, .73, .795, .903], [.475, .4405, .404, .348, .3035, .257, .185], 4); lin = lambda u: np.polyval(fio, np.clip(u, .34, .91)).astype(np.float32)
    L = brilho('5', s, (.89, .17, .1, .06, 1)) * (.06 + .06 * math.sin(t * 1.4) + .4 * P.sm((i - 2374) / 8) * (1 - P.sm((i - 2392) / 10)))
    if 0 <= k <= 1: x = P.lerp(A_[0], B_[0], P.sm(k)); L = L + cv2.resize(np.exp(-(((u_ - x) / .035) ** 2 + ((v_ - lin(u_)) / .012) ** 2)), (s[1], s[0])) * 1.6
    def o(u, v, X, Y):
        q = np.clip((u - A_[0]) / (B_[0] - A_[0]), 0, 1); m = np.exp(-((v - lin(u)) / .02) ** 2) * np.sin(np.pi * q) * (u > A_[0]) * (u < B_[0]); am = 2.2 + 8 * fala; Y = Y + m * am * np.sin(q * 34 - t * 26) + 0
        for n, (a, b, r) in enumerate(((.525, .636, .04), (.605, .765, .035), (.55, .835, .035), (.445, .905, .07), (.73, .683, .025), (.72, .71, .02))): g = g2(u, v, a, b, r, r * .56); X = X - g * 16 * math.sin(t * .7 + n); Y = Y - g * 14 * math.cos(t * .6 + 1.7 * n)
        return X, Y
    p = prof('5', s, (.2, .68, .3, .3, 1), (.25, .5, .2, .14, .9), (.25, .25, .3, .25, .35)); return filma(luz(im, L, 1), p, ks([(2131, .5, .3, 1.0), (2212, .5, .36, 1.04), (2262, .42, .48, 1.25), (2322, .3, .49, 1.85), (2336, .33, .48, 1.75), (2374, .74, .27, 1.7), (2400, .82, .2, 1.95)], i), onda=o, amp=40)
def c6(i):          # do astronauta de mentira, no foco, ao de verdade, no escuro
    im = arte('6-estudio'); s = im.shape; t = i / 30; L = brilho('6', s, (.37, .055, .1, .05, 1), (.36, .2, .06, .035, .9), (.7, .33, .3, .13, .5)); E = masc('e6', lambda: 1 - suave(oval(s, (.27, .55, .5, .42, 1)), 14, s)); k = P.sm((i - 2672) / 30)
    p = prof('6', s, (.25, .6, .36, .3, 1), (.15, .9, .3, .12, 1), (.45, .38, .22, .14, .45), (.92, .5, .14, .2, .55)); return filma(luz(im, L * (.05 + .1 * pisca(t)) - E * .4 * k + (1 - E) * .22 * k, 1), p, ks([(2583, .7, .3, 1.95), (2620, .69, .3, 1.8), (2668, .56, .36, 1.25), (2700, .3, .42, 1.3), (2760, .24, .41, 1.5)], i), amp=40)
def c7(i):          # cada passo para fora floresce
    im = arte('7-pegadas'); s = im.shape; t = i / 30; FL_ = [(.51, .83, .07), (.44, .705, .06), (.62, .63, .055), (.545, .57, .05), (.64, .523, .035), (.57, .49, .03), (.64, .46, .025)]; Ls = masc('l7b', lambda: [suave(oval(s, (a, b, r, r * .6, 1)), 5, s) for a, b, r in FL_]); esc = sum(m * (-.62 * (1 - P.sm((i - 3096 - 9 * n) / 9)) + .3 * math.exp(-max(0, i - 3102 - 9 * n) / 9) * (i >= 3102 + 9 * n)) for n, m in enumerate(Ls))
    S = brilho('7', s, (.65, .24, .28, .13, 1), (.6, .45, .3, .1, .4)); R = P.sm((i - 3130) / 60)
    def o(u, v, X, Y): return X + sum(g2(u, v, a, b - .004, r * .8, r * .5) for a, b, r in FL_) * 6 * math.sin(t * 2.1) + np.exp(-((v - .345) / .05) ** 2) * np.clip((u - .42) * 12, 0, 1) * np.clip((.76 - u) * 12, 0, 1) * 5 * np.sin(t * 2.3 + u * 26), Y
    p = prof('7', s, (.5, .95, .6, .2, 1), (.1, .5, .16, .12, .8), (.88, .3, .13, .3, .8), (.3, .3, .1, .3, .5)); c = ks([(3081, .5, .76, 1.7), (3108, .49, .7, 1.6), (3150, .57, .5, 1.55), (3190, .63, .3, 1.75), (3240, .52, .42, 1.0)], i); return poeira(filma(luz(im, esc + S * (.02 + .14 * R + .04 * math.sin(t * 1.5)), 1), p, c, onda=o, amp=36), t, janela(S, c), .6)
def c8(i):          # a memória remendada; os retalhos vêm das mãos dos outros
    im = arte('8-tapecaria'); s = im.shape; t = i / 30; L = brilho('8', s, (.12, .68, .16, .08, 1), (.3, .75, .4, .16, .3)); BU = [(.655, .305), (.7, .08), (.94, .175)]; Ls = masc('l8b', lambda: [suave(oval(s, (a, b, .07, .05, 1)), 5, s) for a, b in BU])
    PAN = [(.17, .155, .1, .09, 0), (.34, .13, .09, .08, 1.3), (.105, .29, .1, .08, 2.1), (.09, .465, .1, .08, 3.), (.25, .64, .13, .1, 4.), (.76, .78, .13, .13, 5.)]; ch = P.sm((i - 3330) / 24)
    def o(u, v, X, Y):
        for x, y, rx, ry, f in PAN: g = g2(u, v, x, y, rx * .75, ry * .75); X = X + g * (6 + 9 * ch) * np.sin(t * 2.4 + f + v * 6); Y = Y - g * 9 * ch * math.sin(t * 1.9 + f)
        g = g2(u, v, .67, .405, .1, .05); return X + g * 9 * math.sin(t * 3.3), Y + g * 13 * math.sin(t * 3.3 + .8)          # a agulha vai e vem
    p = prof('8', s, (.15, .86, .4, .16, 1), (.1, .3, .22, .3, .9), (.4, .5, .25, .2, .7), (.78, .78, .2, .13, .9)); return filma(luz(im, L * (.05 + .16 * pisca(t)) + sum(Ls) * .1, 1), p, ks([(3229, .72, .2, 1.5), (3275, .68, .26, 1.75), (3312, .62, .4, 1.75), (3330, .55, .41, 1.5), (3362, .22, .27, 1.55), (3404, .3, .4, 1.15)], i), onda=o, amp=34)
def c9(i):          # a outra plateia olha de volta, e alguém acena (a mão é uma camada recortada, gira no punho)
    im = arte('9-plateia-fundo').copy(); s = im.shape; t = i / 30; q = s[1] / 942; ac = P.sm((i - 3518) / 10) * (1 - P.sm((i - 3602) / 10)); an = ac * 13 * math.sin((i - 3518) / 30 * 8.2); mao = masc('mao', lambda: cv2.imread(AQ + '/arte/9-mao.png', -1)); e = q / 3; x0, y0 = int(440 * q), int(400 * q); w, h = int(300 * q), int(256 * q)
    R = cv2.getRotationMatrix2D((404, 448), an, 1) * e; r = cv2.warpAffine(mao, R, (w, h), flags=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); al = r[..., 3:].astype(np.float32) / 255; reg = im[y0:y0 + h, x0:x0 + w]; reg[:] = (reg * (1 - al) + r[..., :3] * al).astype(np.uint8)
    L = brilho('9', s, (.65, .21, .28, .09, 1), (.2, .44, .22, .05, .9), (.57, .33, .4, .12, .35)); p = prof('9', s, (.18, .72, .28, .18, 1), (.8, .74, .22, .16, 1), (.5, .9, .6, .12, 1), (.5, .58, .5, .05, .5))
    return filma(luz(im, L, .04 + .1 * pisca(t)), p, ks([(3394, .5, .6, 1.15), (3460, .5, .46, 1.0), (3512, .55, .32, 1.3), (3556, .63, .31, 1.95), (3625, .64, .31, 2.1)], i), amp=40)
def c10(i):         # um diretor, uma sala, uma câmera: o filme inteiro cabe numa casa
    im = arte('10-casa'); s = im.shape; t = i / 30; L = brilho('10', s, (.25, .49, .09, .05, 1), (.33, .32, .05, .04, .5), (.42, .62, .33, .16, .35)); K = brilho('10k', s, (.88, .07, .12, .06, 1), (.56, .505, .05, .03, 1), b=6)
    def o(u, v, X, Y): return X + (np.clip(.18 - v, 0, .18) * 6 * np.clip(.36 - u, 0, .36) + np.clip(v - .88, 0, .12) * 5) * 26 * np.sin(t * 1.5 + u * 11), Y
    p = prof('10', s, (.12, .95, .3, .1, 1), (.9, .92, .2, .12, 1), (.12, .05, .3, .12, 1), (.15, .7, .08, .16, .6), (.5, .72, .25, .13, .4)); return filma(luz(luz(im, L, .05 + .08 * pisca(t)), K, .12 + .22 * math.sin(t * 2.7)), p, ks([(3983, .2, .62, 2.0), (4018, .24, .62, 1.85), (4050, .5, .64, 1.8), (4082, .5, .6, 1.5), (4118, .5, .5, 1.0), (4155, .52, .5, 1.03)], i), onda=o, amp=34)
def c11(i):         # v13: a estrada é um rolo de filme; a luz corre por ela e, em "virou filme", chega ao sol
    im = arte('12-estrada'); s = im.shape; t = i / 30; q = P.sm((i - 3616) / 46); fl = P.sm((i - 3659) / 7) * (.75 + .25 * math.exp(-max(0, i - 3666) / 14)); L = brilho('11', s, (.87, .255, .16, .07, .9), (.87, .253, .085, .034, 1), b=7)
    F = np.float32([(400, 880), (510, 845), (620, 810), (740, 780), (850, 745), (895, 690), (830, 650), (700, 625), (560, 600), (460, 575), (540, 548), (680, 535), (770, 524), (700, 508), (600, 494), (530, 484)]); S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(F, axis=0).T))]); z = q * S[-1]; T = masc('g11', lambda: np.mgrid[0:s[0] // 4, 0:s[1] // 4].astype(np.float32) * 4 / s[1] * 942); a = 0
    for k in range(7):          # rastro
        w = max(0, z - k * 34); x, y = np.interp(w, S, F[:, 0]), np.interp(w, S, F[:, 1]); e = .35 + .65 * np.clip((y - 480) / 300, 0, 1); a = np.maximum(a, (1 - k / 8) * np.exp(-((T[1] - x) / (62 * e)) ** 2 - ((T[0] - y) / (74 * e)) ** 2))
    M = cv2.resize(a.astype(np.float32), (s[1], s[0])) * .75 * np.clip((i - 3612) / 8, 0, 1) * (1 - .6 * fl) + L * (.05 + .05 * math.sin(t * 2.2) + .42 * fl)
    def o(u, v, X, Y):
        c_ = np.clip((.26 - v) * 6, 0, 1); X = X - c_ * (i - 3648) * .55 + c_ * 4 * np.sin(v * 40 + t * 1.3); h = g2(u, v, .24, .22, .1, .035); X = X + h * 5 * np.sin(t * 5 + u * 50); m = g2(u, v, .3, .53, .12, .05); return X + m * 4 * np.sin(t * 6 + v * 60), Y
    p = prof('11', s, (.2, .65, .24, .5, 1), (.85, .7, .16, .26, .85), (.5, .98, .7, .08, 1), (.7, .46, .3, .09, .35)); return filma(luz(im, M, 1), p, ks([(3608, .5, .5, 1.0), (3634, .56, .42, 1.18), (3664, .72, .33, 1.55), (3690, .76, .31, 1.68)], i), onda=o, amp=38)
BIL = [(120, 1092), (200, 1054), (282, 991), (385, 1021), (518, 925), (637, 1031), (788, 1042), (869, 1107)]; CHAMA = [(53, 205), (74, 180), (95, 200), (125, 212), (316, 500), (342, 530), (445, 457), (594, 515), (614, 498)]
def c12(i):         # v14: em cima, um jantar qualquer; embaixo da mesa, cada um com o seu bilhete
    im = arte('11-bilhetes'); s = im.shape; t = i / 30; n = lambda x, y: (x / 941, y / 1672)
    yy = np.arange(s[0], dtype=np.float32)[:, None] / s[0]; cima = np.clip((.455 - yy) * 40, 0, 1); des = P.sm((i - 4204) / 22) * (1 - P.sm((i - 4278) / 26)); L = brilho('12', s, (.5, .34, .42, .07, .9), (.09, .125, .08, .035, 1), (.48, .29, .12, .04, 1), b=8); M = L * (.03 + .1 * pisca(t)) * cima - .3 * des * cima + .14 - .8 * np.clip((yy - .462) * 60, 0, 1) * (1 - P.sm((i - 4202) / 16))
    for k, (x, y) in enumerate(BIL):         # os bilhetes se acendem um a um a partir de "recebiam"
        u, v = n(x, y); e = P.sm((i - 4206 - (k * 3 if k != 4 else 27)) / 6); G = brilho(f'12b{k}', s, (u, v, .036, .014, 1), b=3); H_ = brilho(f'12h{k}', s, (u, v, .09, .045, 1), b=9); f = .8 + .2 * math.sin(t * 5 + k * 1.9); M = M + G * (-.45 + .95 * e * f) + H_ * .4 * e * f
    if True: u, v = n(515, 850); M = M + brilho('12r', s, (u, v, .06, .032, 1), b=6) * .3 * P.sm((i - 4236) / 10)
    vira = P.sm((i - 4262) / 6) * (1 - P.sm((i - 4280) / 5)) - P.sm((i - 4286) / 6)
    def o(u, v, X, Y):
        for k, (x, y) in enumerate(CHAMA): a, b = n(x, y); g = g2(u, v, a, b - .004, .009, .011); X = X + g * np.clip((b + .008 - v) * 90, 0, 1.4) * 5 * math.sin(t * (7 + k % 3) + k * 2); Y = Y + g * 3 * math.sin(t * 11 + k)
        for a, b, rx, ry, f, dx, dy in ((.12, .31, .07, .03, 2.1, 10, 7), (.55, .29, .055, .03, 2.7, 9, 9), (.27, .275, .05, .035, 1.5, 3, 9), (.66, .28, .05, .025, 2.3, 5, 6), (.82, .315, .05, .03, 1.9, 6, 5)): g = g2(u, v, a, b, rx, ry); X = X + g * dx * math.sin(t * f + a * 9); Y = Y + g * dy * math.sin(t * f * 1.3 + a * 5)
        for a, b, f in ((.07, .2, 3.1), (.16, .22, 3.6), (.59, .235, 2.8), (.39, .235, 2.2), (.69, .225, 2.5), (.95, .21, 1.7)): g = g2(u, v, a, b, .07, .045); Y = Y + g * 5 * math.sin(t * f + a * 20); X = X + g * 3 * math.sin(t * f * .7 + a * 11)
        p_ = np.clip((v - .4) * 22, 0, 1) * np.clip((.475 - v) * 60, 0, 1); X = X + p_ * 5 * np.sin(u * 22 + t * 1.7); Y = Y + p_ * 4 * np.sin(u * 30 - t * 1.4)
        for k, (x, y) in enumerate(BIL): a, b = n(x, y); g = g2(u, v, a, b, .05, .022); Y = Y + g * 5 * math.sin(t * 3.1 + k * 1.7); X = X + g * 3 * math.sin(t * 2.3 + k)
        g = g2(u, v, .547, .502, .075, .036); return X - g * 9 * vira, Y + g * 3 * math.sin(t * 1.8)
    p = prof('12', s, (.03, .27, .12, .12, 1), (.97, .27, .12, .13, 1), (.5, .35, .6, .045, .9), (.5, .425, .7, .05, 1), (.5, .62, .7, .14, .65), (.55, .51, .12, .06, .45)); return filma(luz(im, M, 1), p, ks([(4140, .5, .25, 1.35), (4176, .5, .29, 1.18), (4203, .5, .33, 1.22), (4228, .4, .6, 1.42), (4246, .54, .55, 1.95), (4264, .55, .54, 2.1), (4300, .5, .42, 1.05), (4340, .5, .42, 1.0)], i), onda=o, amp=36)
CEN = [(255, 581, [(255, c1), (374, c2)]), (944, 1099, [(944, c3)]), (1205, 1554, [(1205, c4)]), (2131, 2395, [(2131, c5)]), (2583, 2754, [(2583, c6)]), (3081, 3685, [(3081, c7), (3227, c8), (3392, c9), (3612, c11)]), (3983, 4334, [(3983, c10), (4141, c12)])]
SECO = {2583}       # aqui o vídeo já tinha corte seco
def monta(ent):
    c = cv2.VideoCapture(ent); g = lambda n: (c.set(1, n), c.read()[1])[1]; TR = []
    for a, b, S in CEN:
        an, de = g(a - 1), g(b)
        def fn(i, f, a=a, b=b, S=S, an=an, de=de):
            j = max([n for n, x in enumerate(S) if x[0] <= i] or [0]); q = S[j][1](i).astype(np.float32)
            if j and i < S[j][0] + D: k = P.sm((i - S[j][0] + 1) / D); q = q * k + S[j - 1][1](i).astype(np.float32) * (1 - k)
            q = C.legenda(P.topo(cheia(grao(q, i)), 3), i)
            for k, o in ((1 if a in SECO else P.sm((i - a + 1) / D), an), (P.sm((b - i) / D), de)):
                if k < 1: q = cv2.addWeighted(q, k, o, 1 - k, 0)
            return q
        TR.append((a, b, fn))
    return TR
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
        cv2.imwrite('/tmp/v3.jpg', np.vstack([np.hstack(r[k:k + 10]) for k in range(0, len(r), 10)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 32_000_000)
