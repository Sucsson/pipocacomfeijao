"""Vídeos 6, 7 e 8 (30/12/2026, OK do André): trechos em moldura no espaço padrão do vídeo 5 (base em y=1190, crédito em 1202, legenda em 1290),
dentro do MP4 pronto. Tempos, zoom, fusões e legendas vêm do código original de cada vídeo.
uso: python3 molduras_678.py N entrada.mp4 saida.mp4 [teto]      TESTE=q1,q2,... gera folha em /tmp/mol.jpg"""
import os, sys, re, json, difflib, unicodedata, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/lib']
import pcf_visual as P
from PIL import Image, ImageDraw
W, H, BASE, YCRED = 1080, 1920, 1190, 1202
FX = np.clip((np.arange(H, dtype=np.float32) - 1225) / 25, 0, 1)[:, None, None]
def _n(w): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', w.lower()).encode('ascii', 'ignore').decode())
def tokens(n, v):
    J = json.load(open(f'{AQ}/video{n}/narracao/palavras.json')); T = open(AQ + '/../../docs/roteiros/' + {7: 'video7-188-anos.txt', 8: 'video8-mundo-cinza.txt'}[n], encoding='utf8').read()
    T = T[T.index('[GANCHO'):]; S = [w for l in T.split('\n') if l and l[0] != '[' for w in l.split()]; a = [_n(w) for w in S]; b = [_n(w[2]) for w in J]; out = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal': out += [[S[i], J[j0 + i - i0][0], J[j0 + i - i0][1]] for i in range(i0, i1)]
        elif i1 > i0:
            t0 = J[j0][0] if j1 > j0 else out[-1][2]; t1 = J[j1 - 1][1] if j1 > j0 else (J[j0][0] if n == 7 and j0 < len(J) else t0 + .3); t1 = max(t1, t0 + .1 * (i1 - i0)); L = [len(x) + 1 for x in S[i0:i1]]; c = t0
            for x, l in zip(S[i0:i1], L): d = (t1 - t0) * l / sum(L); out.append([x, c, c + d]); c += d
    q = (lambda w: re.sub(r'^"', '“', w).replace('"', '”')) if n == 8 else (lambda w: w)
    return [[q(w).upper(), v(x), v(y)] for w, x, y in out]
def plano(n):       # [(início, fim, nome ou None, crédito, duração do zoom)], fusão, legendas
    if n == 6:
        R0 = 12.9; MP = [(25.28, 29.383, 4.608), (97.6, 104.697, 7.036), (133.71, 139.309, 5.128)]
        def r(x):
            d = 0.
            for a, b, m in MP:
                if x >= b: d += m - (b - a)
                elif x > a: d += (x - a) * (m / (b - a) - 1)
            return x + d + R0
        af, pr, vb, tk = 'Aftersun (2022)', 'À Procura da Felicidade (2006)', 'A Vida é Bela (1997)', 'Tokyo Sonata (2008)'
        X = [(None, 0, ''), ('af_danca', 0.0, af, 11.5), ('af_filha', 11.5, af, 2.9), (None, 14.4, ''), ('pr_corre', 21.9, pr, 3.3), ('pr_banh', 25.2, pr, 3.9), (None, 29.1, ''), ('pr_porta', 36.7, pr, r(41.7) - r(36.7)), ('*pr_choro', 41.7, pr, r(47.3) - r(41.7)),
             ('vb_chega', 47.3, vb, 5.2), ('vb_menino', 52.5, vb, 7.1), (None, 59.6, ''), ('vb_pai', 66.4, vb, r(71.2) - r(66.4)), ('*vb_sorri', 71.2, vb, r(73.8) - r(71.2)), (None, 73.8, ''), ('tk_escrit', 89.5, tk, 4.15), ('tk_sai', 93.65, tk, 4.15), (None, 97.8, ''), ('tk_jantar', 110.95, tk, 4.7), (None, 115.65, '')]
        ini = [0.] + [r(x[1]) for x in X[1:]]; d_ = json.load(open(AQ + '/video6/narracao/palavras2.json')); TK = [[w.strip().upper(), a, b] for w, a, b in d_['gancho']] + [[w.strip().upper(), a + R0, b + R0] for w, a, b in d_['resto']]; fx = []
        for t_ in TK:
            w = t_[0]
            if w == 'ESTOU' and fx and fx[-1][0] == 'EU': t_[0] = 'TÔ'
            if w.startswith('TÓQUIO'): t_[0] = w.replace('TÓQUIO', 'TOKYO')
            if w == 'REDES' and fx and fx[-1][0] == 'EM': fx[-1][0] = 'ENREDOS'; fx[-1][2] = t_[2]; continue
            fx.append(t_)
        S = [(ini[i], ini[i + 1] if i + 1 < len(X) else 1e9, x[0], x[2], x[3] if len(x) > 3 else 0) for i, x in enumerate(X)]; return S, .28, P.blocos_legenda(fx)
    src = open(f'{AQ}/video{n}/video{n}.py', encoding='utf8').read(); AB = 2.4; N1 = 15.45 if n == 7 else 14.62; v = lambda q: q + (AB if q >= N1 else 0) + (2.5 if n == 7 and q >= 113 else 0)
    if n == 7: C = dict(CB='De Volta para o Futuro 2 (1989)', CE='Ela (2013)', CM='Metrópolis (1927), de Fritz Lang', CP='O Planeta dos Macacos (1968)', CC='100 Years, teaser oficial (2015)'); fim = [27.0, 48.8, 69.95, 83.05, 106.4]
    else: C = dict(CN='Não Olhe para Cima (2021)', CA='Os Vingadores (2012)', CD='Debi & Lóide (1994)'); fim = [53.2, 85.4]; src = src.replace('(71.5,cena_duelo)', "mo('dl_duelo',71.5,85.4,CD)")
    NC = float(re.search(r'N_CARD\s*(?:,[^=]*)?=\s*([\d.]+)', src)[1]) if n == 8 else 0; M = []
    for nm, a, b, c in re.findall(r"mo\('(\w+)',([\w.]+),([\w.]+),?([A-Z]{2}|'')?", src[src.index('L2='):]): a = N1 if a == 'N1' else float(a); b = NC if b == 'N_CARD' else float(b); M.append((a, b, nm, C.get(c, ''), 13.9 if nm == 'dl_duelo' else b - a))
    S = [(0, 0, None, '', 0)]
    for a, b, nm, c, d in M:
        if S[-1][2] is None or abs(S[-1][1] - v(a)) > .01:
            if S[-1][2]: S.append((S[-1][1], v(a), None, '', 0))
            else: S[-1] = (0, v(a), None, '', 0)
        S.append((v(a), v(b), nm, c, d))
    S.append((S[-1][1], 1e9, None, '', 0)); return S, .22 if n == 7 else .2, P.blocos_legenda(tokens(n, v))
def tam(s, t, ar, n):
    z = P.lerp(1., 1.035, P.sm((t - s[0]) / max(s[4], .01)))
    if n in (6, 8): w = int(1020 * z) // 2 * 2; h = int(ar * w) // 2 * 2
    else:
        w = 1020 * z; h = w * ar
        if h > 900 * z: w *= 900 * z / h; h = 900 * z
        w = int(w) // 2 * 2; h = int(h) // 2 * 2
    return (W - w) // 2, 690 - h // 2, w, h
def pega(f, r): x, y, w, h = r; return f[y:y + h, x:x + w].copy()
def antiga(c, r, cred, n):
    x0, y0, w, h = r
    if n == 6:
        g = P.cover(c, W, H, .5, .5, 1.); s = cv2.GaussianBlur(cv2.resize(g, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 41 / 4); bg = P.escurece(cv2.resize(s, (W, H)), .62)
        sh = np.zeros((H, W), np.float32); cv2.rectangle(sh, (x0 + 6, y0 + 14), (x0 + w + 6, y0 + h + 14), 1., -1); bg = (bg.astype(np.float32) * (1 - .65 * cv2.GaussianBlur(sh, (0, 0), 18)[..., None])).astype(np.uint8)
    else:
        bg = cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(P.cover(c, 270, 480), (0, 0), 10), (W, H)), alpha=.38); sh = np.zeros((H // 4, W // 4), np.uint8); cv2.rectangle(sh, (x0 // 4, y0 // 4 + 3), ((x0 + w) // 4, (y0 + h) // 4 + 4), 165, -1)
        bg = cv2.multiply(bg, cv2.merge([255 - cv2.resize(cv2.GaussianBlur(sh, (0, 0), 5), (W, H))] * 3), scale=1 / 255)
    bg[y0:y0 + h, x0:x0 + w] = c; cv2.rectangle(bg, (x0 - 2, y0 - 2), (x0 + w + 1, y0 + h + 1), (60, 170, 225), 3, cv2.LINE_AA)
    if cred:
        if n == 6: return P.credito(bg, cred, y=y0 + h + 16)
        return P.pil(bg, lambda d, im: d.text((x0 + w - P.font(P.INTR, 21).getlength(cred) - 4, y0 + h + 14), cred, font=P.font(P.INTR, 21), fill=(176, 165, 146)))
    return bg
def nova(c, r, cred):
    x0, _, w, h = r; fr = P.escurece(cv2.GaussianBlur(cv2.resize(P.cover(c, W // 6, H // 6, .5, .5, 1.), (W, H)), (0, 0), 6), .62); a = BASE - h; x1 = x0 + w
    s = fr[a + 14:BASE + 14, x0 + 10:x1 + 10]; s[:] = (s * .35).astype(np.uint8); fr[a - 3:BASE + 3, x0 - 3:x1 + 3] = (60, 170, 225); fr[a:BASE, x0:x1] = c
    if cred: fr = P.pil(fr, lambda d, im: d.text((x1 - d.textlength(cred, font=P.font(P.INTR, 21)), YCRED), cred, font=P.font(P.INTR, 21), fill=(214, 202, 180, 215)))
    return fr
def trechos(n, ent):
    S, XF, CH = plano(n); cap = cv2.VideoCapture(ent); g = lambda i: (cap.set(1, i), cap.read()[1])[1]; q = lambda t: int(np.ceil(t * 30 - 1e-4)); AR = {}; CG = {}
    seco = lambda k: (n == 6 and (S[k][2] or '').startswith('*')) or (n == 8 and S[k][2] and S[k - 1][2])      # entrada da cena k sem fusão
    lim = {}
    for k, s in enumerate(S):
        if not s[2]: continue
        i0 = q(s[0] + (0 if n == 6 or seco(k) else XF)); i1 = q(s[1] - (XF if n == 6 and not seco(k + 1) else 0)) - 1; lim[k] = (i0, i1); m = (i0 + i1) // 2; f = g(m).astype(int); best = None
        L = np.array([np.abs(f[y, 200:880] - (60, 170, 225)).sum(1).mean() for y in range(180, 1200)])       # acha a linha dourada de cima e de baixo
        for ar in np.arange(.38, 1.25, .0005):
            x0, y0, w, h = tam(s, m / 30, ar, n)
            if y0 < 185 or y0 + h > 1195 or x0 < 3: continue
            e = L[y0 - 2 - 180] + L[y0 + h + 1 - 180] + sum(np.abs(f[560:820, x] - (60, 170, 225)).sum(1).mean() for x in (x0 - 2, x0 + w + 1))
            if best is None or e < best[0] - 1e-6: best = [e, ar, ar]
            elif abs(e - best[0]) < 1e-6: best[2] = ar
        AR[k] = (best[1] + best[2]) / 2; print(n, s[2], (i0, i1), 'proporção', round(AR[k], 4), 'erro', round(best[0]), tam(s, m / 30, AR[k], n), flush=True)
    def parado(k, i):        # imagem limpa mais próxima da cena k
        j = min(max(i, lim[k][0]), lim[k][1])
        if (k, j) not in CG: CG[k, j] = g(j)
        return pega(CG[k, j], tam(S[k], j / 30, AR[k], n)), tam(S[k], j / 30, AR[k], n)
    def fn(i, f):
        t = i / 30; k = max(j for j, s in enumerate(S) if s[0] <= t + (1e-6 if n > 6 else 0)); a, b, u = k, k, 1.
        if n == 6:
            if k + 1 < len(S) and t > S[k][1] - XF and not seco(k + 1): a, b, u = k, k + 1, P.sm((t - (S[k][1] - XF)) / XF)
        elif k and not seco(k) and t < S[k][0] + XF: a, b, u = k - 1, k, P.sm((t - S[k][0]) / XF)
        ca, cb = S[a][2], S[b][2]
        if not ca and not cb: return f
        if a == b: r = tam(S[k], t, AR[k], n); return P.legenda(P.topo(nova(pega(f, r), r, S[k][3]), n), t, CH)
        if ca and cb:
            x, y = [nova(*parado(k_, i), S[k_][3]) for k_ in (a, b)]; return P.legenda(P.topo(cv2.addWeighted(x, 1 - u, y, u, 0), n), t, CH)
        k_, w = (a, 1 - u) if ca else (b, u); c, r = parado(k_, i); N = P.topo(nova(c, r, S[k_][3]), n).astype(np.float32); d = N - P.topo(antiga(c, r, S[k_][3], n), n)
        j = lim[k_][1] + 1 if ca else lim[k_][0] - 1; e = 1 if ca else -1; T0 = S[k_][1 if ca else 0]          # quadro limpo da outra cena, logo fora da fusão
        while (j / 30 - (T0 + (XF if n > 6 else 0) if ca else T0 - (XF if n == 6 else 0))) * e < (-1e-4 if ca else 1e-4) and 0 < j: j += e
        if ('o', j) not in CG: CG['o', j] = g(j)
        o = np.clip(CG['o', j] * (1 - w) + w * N, 0, 255); o = o * (1 - FX) + np.clip(f + w * d, 0, 255) * FX      # na faixa da legenda, a conta sobre o quadro original
        return P.legenda(o.astype(np.uint8), t, CH)
    TR = []
    for k, s in enumerate(S):
        if s[2]:
            A, B = q(s[0] - (XF if n == 6 else 0)), q(s[1] + (XF if n > 6 else 0))
            if TR and A <= TR[-1][1]: TR[-1] = (TR[-1][0], B, fn)
            else: TR.append((A, B, fn))
    return TR
if __name__ == '__main__':
    n, ent = int(sys.argv[1]), sys.argv[2]; TR = trechos(n, ent); print([(a, b) for a, b, _ in TR])
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); r = []
        for i in map(int, os.environ['TESTE'].split(',')):
            c.set(1, i); f = c.read()[1]; o = f
            for a, b, fn in TR: o = fn(i, f.copy()) if a <= i < b else o
            x = np.hstack([cv2.resize(z[:1500], (216, 300), interpolation=3) for z in (f, o)]); cv2.putText(x, str(i), (4, 295), 0, .5, (0, 255, 0), 1); r.append(x)
        while len(r) % 5: r.append(r[0] * 0)
        cv2.imwrite('/tmp/mol.jpg', np.vstack([np.hstack(r[k:k + 5]) for k in range(0, len(r), 5)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[3], TR, int(sys.argv[4]) if len(sys.argv) > 4 else 33_000_000)
