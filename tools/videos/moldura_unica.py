"""Moldura de medida única em todos os vídeos (André, 31/12/2026; referência: vídeo 9): 1056 x 880, x de 12 a 1068, base em y=1190, parada.
Vídeos 1, 5, 6, 7 e 8: pinta a moldura nova por cima da antiga, dentro do MP4 pronto; nas fusões, soma só a diferença (o resto e a legenda não mudam).
O conteúdo vem da versão mais antiga do vídeo (uma compressão a menos). Os vídeos 2, 3 e 4 usam janela_menor.py.
uso: python3 moldura_unica.py N atual.mp4 antiga.mp4 saida.mp4 [teto]     TESTE=q1,q2,... gera /tmp/mu.jpg     MAPA=1 gera a folha de planos"""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/lib']
import pcf_visual as P
W, H, MW, MH, MX, BASE = 1080, 1920, 1056, 880, 12, 1190; MY = BASE - MH
import moldura_678_foco as FO
def recorta(c, foco):
    """foco = (cx, cy, zoom) ou 'inteiro' (plano largo entra todo, com o fundo do plano estendido)"""
    h, w = c.shape[:2]
    if foco == 'inteiro' or isinstance(foco, tuple) and foco[0] == 'inteiro':
        z = foco[1] if isinstance(foco, tuple) else 1.; cx = foco[2] if isinstance(foco, tuple) else .5; nw = int(w / z); x = int((w - nw) * cx); c = c[:, x:x + nw]; w = nw
        nh = int(round(w * MH / MW)); p = nh - h; a = int(p * .5); o = cv2.copyMakeBorder(c, a, p - a, 0, 0, cv2.BORDER_REFLECT); g = cv2.GaussianBlur(o, (0, 0), 16); esc = np.ones(nh, np.float32); y = np.arange(nh); d = np.maximum(a - y, y - (a + h)).clip(0) / max(a, 1); esc = 1 - .45 * np.clip(d, 0, 1)
        m = np.zeros(nh, np.float32); m[a + 8:a + h - 8] = 1; m = cv2.GaussianBlur(m[:, None], (0, 0), 5)[..., None]; r = (o * m + g * esc[:, None, None] * (1 - m)).astype(np.uint8)
    else:
        cx, cy, z = foco; k = min(w / MW, h / MH) / z; cw, ch = int(MW * k), int(MH * k); x = int(np.clip(cx * w - cw / 2, 0, w - cw)); y = int(np.clip(cy * h - ch / 2, 0, h - ch)); r = c[y:y + ch, x:x + cw]
    q = cv2.resize(r, (MW, MH), interpolation=cv2.INTER_AREA if r.shape[1] > MW else cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(q, (0, 0), 1.8); return cv2.addWeighted(q, 1.35, b, -.35, 0)
def pinta(f, c, cred, foco):
    o = f.copy(); y = np.arange(1194, 1242); faixa = cv2.GaussianBlur(f[1240:1246].mean(0, keepdims=True).astype(np.float32), (0, 0), 12, borderType=cv2.BORDER_REPLICATE)
    k = np.clip((1242 - y) / 10, 0, 1)[:, None, None]; som = 1 - .3 * np.clip((1215 - y) / 21, 0, 1)[:, None, None]; o[1194:1242] = np.clip(faixa * som * k + o[1194:1242] * (1 - k), 0, 255)
    o[MY:BASE, MX:MX + MW] = recorta(c, foco); cv2.rectangle(o, (MX - 2, MY - 2), (MX + MW + 1, BASE + 1), (60, 170, 225), 3, cv2.LINE_AA)
    if cred: ft = P.font(P.INTR, 21); o = P.pil(o, lambda d, im: d.text((MX + MW - ft.getlength(cred) - 4, 1202), cred, font=ft, fill=(190, 179, 160)))
    return o
def tira(f, y): o = f.copy(); l = cv2.GaussianBlur(f[y - 4:y].mean(0, keepdims=True).astype(np.float32), (0, 0), 14, borderType=cv2.BORDER_REPLICATE); o[y:BASE + 6] = np.clip(l, 0, 255); return o
def abre(ent):          # leitura em sequência (sem voltar no arquivo a cada quadro) e outra captura para os saltos
    seq, sal = cv2.VideoCapture(ent), cv2.VideoCapture(ent); C = {}; p = [0]
    def g(i):
        if i not in C:
            if len(C) > 60: C.pop(next(iter(C)))
            if 0 <= i - p[0] < 400:
                while p[0] < i: seq.grab(); p[0] += 1
                C[i] = seq.read()[1]; p[0] += 1
            elif i > p[0]: seq.set(1, i); C[i] = seq.read()[1]; p[0] = i + 1
            else: sal.set(1, i); C[i] = sal.read()[1]
        return C[i]
    g.zera = lambda: (seq.set(1, 0), p.__setitem__(0, 0)); return g
def cenas(n, ant):          # [(quadro limpo inicial, final, rect(i) no arquivo antigo, crédito, nome)]
    if n == 5: return [(1551, 1703, lambda i: (30, 343, 1020, 714), 'Imagens: Branca de Neve e os Sete Anões · Disney (dublagem de 1938)', 'neve'), (2454, 2699, lambda i: (30, 424, 1020, 551), 'Imagens: Rocky · United Artists', 'rocky')]
    if n == 1: return FO.cenas1()
    import molduras_678 as M
    S, XF, _ = M.plano(n); g = abre(ant); q = lambda t: int(np.ceil(t * 30 - 1e-4)); seco = lambda k: (n == 6 and (S[k][2] or '').startswith('*')) or (n == 8 and S[k][2] and S[k - 1][2]); R = []
    for k, s in enumerate(S):
        if not s[2]: continue
        i0 = q(s[0] + (0 if n == 6 or seco(k) else XF)); i1 = q(s[1] - (XF if n == 6 and not seco(k + 1) else 0)) - 1; m = (i0 + i1) // 2; f = g(m).astype(int); best = None
        L = np.array([np.abs(f[y, 200:880] - (60, 170, 225)).sum(1).mean() for y in range(180, 1200)])
        for ar in np.arange(.38, 1.25, .0005):
            x0, y0, w, h = M.tam(s, m / 30, ar, n)
            if y0 < 185 or y0 + h > 1195 or x0 < 3: continue
            e = L[y0 - 182] + L[y0 + h - 179] + sum(np.abs(f[560:820, x] - (60, 170, 225)).sum(1).mean() for x in (x0 - 2, x0 + w + 1))
            if best is None or e < best[0] - 1e-6: best = [e, ar, ar]
            elif abs(e - best[0]) < 1e-6: best[2] = ar
        ar = (best[1] + best[2]) / 2; R.append((i0, i1, lambda i, s=s, ar=ar: M.tam(s, i / 30, ar, n), s[3], s[2].strip('*')))
    return R
def foco(n, nome, i, i0):
    f = FO.FOCO.get(n, {}).get(nome, (.5, .45, 1.))
    if isinstance(f, list):          # planos diferentes dentro do mesmo trecho: [(quadro, foco)]
        f = [x[1] for x in f if x[0] <= i][-1] if f[0][0] <= i else f[0][1]
    if isinstance(f, dict):
        K = [tuple(k) + (f.get('cy', .5), f.get('z', 1.))[len(k) - 2:] for k in f['pan']]; x = K[0][1:]
        for a, b in zip(K, K[1:]):
            if i >= a[0]: u = P.sm(min(1, (i - a[0]) / (b[0] - a[0]))); x = tuple(p + (q - p) * u for p, q in zip(a[1:], b[1:]))
        f = x
    return f
def trechos(n, atual, ant):
    A, O = abre(atual), abre(ant); R = cenas(n, ant); peg = lambda i, r: (lambda q: O(i)[q[1] + 3:q[1] + q[3] - 3, q[0] + 3:q[0] + q[2] - 3])(r(i)); lon = 20 if n == 1 else 13
    base = lambda f, c, i: tira(f, 230 if c[4] == 'reality' else 243) if n == 1 else tira(f, BASE - c[2](i)[3] - 6) if c[2](i)[3] > MH - 8 else f          # janela antiga mais alta que a nova
    cr = lambda i, c: 'Animação · no quarto, imagens de The Contestant · Hulu' if c[4] == 'meta' and i >= 2040 else c[3]
    limpo = lambda i, c: pinta(base(A(i), c, i), peg(i, c[2]), cr(i, c), foco(n, c[4], i, c[0]))
    dif = {}
    def D(j, c):
        if (j, c[0]) not in dif: dif[j, c[0]] = limpo(j, c).astype(np.float32) - A(j)
        return dif[j, c[0]]
    peso = {}
    def pesos(c, lado):          # mede a fusão nas bordas do trecho: f = u * trecho + (1 - u) * vizinho
        z = c[0] if lado < 0 else c[1]; viz = next((d for d in R if d is not c and (d[1] if lado < 0 else d[0]) - z in range(-lon - 1 if lado < 0 else 1, 0 if lado < 0 else lon + 2)), None)
        j = (viz[1] if lado < 0 else viz[0]) if viz else z + lado * lon; a, b = [cv2.resize(A(x)[320:1180, 40:1040], (125, 107), interpolation=cv2.INTER_AREA).astype(np.float32) for x in (z, j)]; r = {}
        for i in range(min(z, j) + 1, max(z, j)):
            if n == 1 and not (c[4] == 'meta' and lado > 0):          # vídeo 1: a etiqueta creme mede a fusão com exatidão
                y, x = (1095, 60) if c[4] == 'reality' else (1130, 104); e = lambda k: A(k)[y:y + 16, x:x + 14].reshape(-1, 3).astype(float).mean(0).min(); r[i] = float(np.clip((e(i) - e(j)) / max(e(z) - e(j), 1), 0, 1)); continue
            f = cv2.resize(A(i)[320:1180, 40:1040], (125, 107), interpolation=cv2.INTER_AREA).astype(np.float32); v = a - b; r[i] = float(np.clip(((f - b) * v).sum() / max((v * v).sum(), 1), 0, 1))
        return r
    T = []
    for c in R:
        e, s = pesos(c, -1), pesos(c, 1); W0 = {**{i: (u, c[0]) for i, u in e.items() if u > .012}, **{i: (u, c[1]) for i, u in s.items() if u > .012}}
        for i in range(c[0], c[1] + 1): W0[i] = (1., None)
        T.append((c, W0))
    todos = {}
    for c, w in T:
        for i, (u, j) in w.items(): todos.setdefault(i, []).append((u, j, c))
    Q = sorted(todos); J = []
    for i in Q:
        if J and i == J[-1][1]: J[-1][1] = i + 1
        else: J.append([i, i + 1])
    def fn(i, f):
        L = todos.get(i)
        if not L: return f
        for u, j, c in L:
            if j is None: return pinta(base(f, c, i), peg(i, c[2]), cr(i, c), foco(n, c[4], i, c[0]))
        s = sum(u for u, _, _ in L); s = max(s, 1.); r = f.astype(np.float32)
        for u, j, c in L: r += u / s * D(j, c)
        return np.clip(r, 0, 255).astype(np.uint8)
    A.zera(); O.zera(); return [(a, b, fn) for a, b in J], R, peg, A
if __name__ == '__main__':
    n, atual, ant = int(sys.argv[1]), sys.argv[2], sys.argv[3]; TR, R, peg, A = trechos(n, atual, ant); print([(c[0], c[1], c[4], c[2](c[0])) for c in R])
    if os.environ.get('MAPA'):
        L = []
        for c in R:
            for i in np.linspace(c[0] + 2, c[1] - 2, max(3, (c[1] - c[0]) // 28)).astype(int): z = peg(i, c[2]); z = cv2.resize(z, (300, min(300, int(300 * z.shape[0] / z.shape[1])))); z = cv2.copyMakeBorder(z, 0, max(0, 300 - z.shape[0]), 0, 0, cv2.BORDER_CONSTANT); cv2.putText(z, f'{c[4]} {i}', (4, 290), 0, .55, (0, 255, 0), 1); L.append(z)
        while len(L) % 8: L.append(L[0] * 0)
        cv2.imwrite('/tmp/mu.jpg', np.vstack([np.hstack(L[k:k + 8]) for k in range(0, len(L), 8)])); raise SystemExit
    if os.environ.get('TESTE'):
        r = []
        for i in map(int, os.environ['TESTE'].split(',')): f = A(i).copy(); f = next((fn(i, f) for a, b, fn in TR if a <= i < b), f); f = cv2.resize(f[:1500], (216, 300), interpolation=3); cv2.putText(f, str(i), (4, 12), 0, .42, (0, 255, 0), 1); r.append(f)
        while len(r) % 11: r.append(r[0] * 0)
        cv2.imwrite('/tmp/mu.jpg', np.vstack([np.hstack(r[k:k + 11]) for k in range(0, len(r), 11)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(atual, sys.argv[4], TR, int(sys.argv[5]) if len(sys.argv) > 5 else 33_000_000)
