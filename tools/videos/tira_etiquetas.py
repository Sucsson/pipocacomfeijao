"""Tira as etiquetas amarelas gravadas nos MP4 prontos (29/12/2026, pedido do André). Fundo liso: preenche pela vizinhança; foto ou filme:
reconstrói o que havia atrás com o modelo LaMa (big-lama.pt, github.com/enesmsahin/simple-lama-inpainting, release v0.1.0; torch<=2.9).
uso: python3 tira_etiquetas.py N entrada.mp4 cache.npz              calcula as reconstruções
     python3 tira_etiquetas.py N entrada.mp4 cache.npz saida.mp4 [teto]   monta"""
import sys, os, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/lib']
# (1º quadro, último, x0, y0, x1, y1, passo): passo 0 = fundo liso; 1..4 = a cada quantos quadros o modelo reconstrói (4 = foto parada)
E = {1: [(476, 580, 122, 150, 958, 218, 0), (582, 655, 304, 150, 776, 218, 0), (905, 1102, 332, 150, 748, 218, 0), (1103, 1181, 342, 150, 738, 218, 0), (2166, 2303, 330, 150, 750, 218, 0), (2418, 2600, 290, 150, 790, 218, 0), (3448, 3567, 258, 150, 822, 218, 0)],
     2: [(0, 71, 220, 207, 860, 272, 2), (68, 89, 452, 207, 630, 272, 1), (86, 158, 470, 1108, 612, 1175, 2), (196, 312, 452, 189, 634, 268, 3), (317, 428, 408, 190, 675, 260, 4), (418, 544, 357, 190, 724, 256, 4), (664, 756, 382, 190, 698, 256, 2), (1028, 1094, 304, 190, 776, 256, 2), (1339, 1484, 420, 190, 662, 256, 4), (1600, 1683, 306, 190, 776, 256, 2), (2187, 2345, 326, 190, 756, 256, 4), (2346, 2556, 272, 190, 808, 256, 4), (3464, 3516, 420, 1532, 660, 1602, 0)],
     3: [(569, 700, 260, 190, 822, 256, 2), (1545, 1902, 342, 190, 738, 256, 2), (1903, 2139, 356, 190, 724, 256, 2), (2386, 2595, 378, 190, 704, 256, 2)],
     4: [(878, 1026, 374, 194, 708, 252, 4), (1037, 1113, 470, 219, 610, 284, 2), (1801, 1904, 386, 219, 694, 284, 2), (2350, 2422, 360, 219, 722, 284, 2), (2588, 2724, 283, 219, 798, 284, 2), (3145, 3220, 412, 219, 668, 284, 2), (1027, 1036, 374, 194, 708, 284, 1)],
     6: [(4484, 4560, 420, 1532, 660, 1602, 0)]}
PX, PY = 64, 60
def janela(e): a, b, x0, y0, x1, y1, p = e; X0 = max(0, x0 - PX); Y0 = max(0, y0 - PY); w = -(-(x1 + PX - X0) // 8) * 8; h = -(-(y1 + PY - Y0) // 8) * 8; X0 = min(X0, 1080 - w); return X0, Y0, w, h
def quadros(ent, a, b):
    import subprocess; W, H = 1080, 1920
    r = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, a - .5) / 30:.5f}', '-i', ent, '-frames:v', str(b - a), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    for i in range(a, b): yield i, np.frombuffer(r.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3)
def calcula(n, ent, cache):
    import torch, time; torch.set_num_threads(int(os.environ.get('THR', 2))); M = torch.jit.load(os.environ.get('LAMA', 'big-lama.pt'), map_location='cpu').eval(); O = {}; t0 = time.time(); nn = 0
    for k, e in enumerate(E[n]):
        a, b, x0, y0, x1, y1, p = e
        if not p or os.environ.get('SO') and k != int(os.environ['SO']): continue
        X, Y, w, h = janela(e); m = np.zeros((h, w), np.float32); m[y0 - 9 - Y:y1 + 9 - Y, x0 - 9 - X:x1 + 9 - X] = 1; F = [f[Y:Y + h, X:X + w].copy() for _, f in quadros(ent, a, b + 1)]
        d = [0] + [float(np.abs(cv2.resize(F[i], (64, 24)).astype(int) - cv2.resize(F[i - 1], (64, 24))).mean()) for i in range(1, len(F))]
        K = {i for i in range(0, len(F), p)} | {len(F) - 1}
        for i, v in enumerate(d):
            if v > 14: K |= {i, i - 1}           # corte: reconstrói dos dois lados
        for i in sorted(K):
            q = torch.from_numpy(F[i][..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
            with torch.inference_mode(): o = M(q, torch.from_numpy(m)[None, None])[0].permute(1, 2, 0).numpy()
            O[f'{k}_{a + i}'] = np.clip(o * 255, 0, 255).astype(np.uint8)[y0 - 12 - Y:y1 + 12 - Y, x0 - 12 - X:x1 + 12 - X, ::-1]; nn += 1
        O[f'{k}_cortes'] = np.array([a + i for i, v in enumerate(d) if v > 14]); print(n, k, len(K), nn, round(time.time() - t0), 's', flush=True)
    np.savez(cache, **O)
def confere(n, ent, cache, lim=3.):   # borda do preenchimento x quadro real: onde o intermediário não casa (corte, fusão, movimento rápido), reconstrói aquele quadro
    Z = dict(np.load(cache)); M = None; tot = 0
    for k, e in enumerate(E[n]):
        a, b, x0, y0, x1, y1, p = e
        if not p: continue
        ks = sorted(int(s.split('_')[1]) for s in Z if s.startswith(f'{k}_') and s.split('_')[1].isdigit()); X, Y, w, h = janela(e); ruim = []
        an = np.ones((y1 - y0 + 24, x1 - x0 + 24), bool); an[3:-3, 3:-3] = False
        for i, f in quadros(ent, a, b + 1):
            if i in ks: continue
            u = max(q for q in ks if q < i); v = min(q for q in ks if q > i); t = (i - u) / (v - u); g = Z[f'{k}_{u}'] * (1 - t) + Z[f'{k}_{v}'] * t
            d = np.abs(g - f[y0 - 12:y1 + 12, x0 - 12:x1 + 12]).mean(2) * an; m = max(d[:3].mean(), d[-3:].mean(), d[:, :3].mean(), d[:, -3:].mean(), cv2.blur(d.astype(np.float32), (15, 3)).max() / 5)
            if m > lim: ruim.append((i, round(float(m), 1), f[Y:Y + h, X:X + w].copy()))
        print(n, k, (a, b), 'refaz', len(ruim), [q[:2] for q in ruim][:12], flush=True)
        for i, _, q in ruim:
            import torch
            if M is None: torch.set_num_threads(2); M = torch.jit.load(os.environ.get('LAMA', 'big-lama.pt'), map_location='cpu').eval()
            m = np.zeros((h, w), np.float32); m[y0 - 9 - Y:y1 + 9 - Y, x0 - 9 - X:x1 + 9 - X] = 1; tq = torch.from_numpy(q[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
            with torch.inference_mode(): o = M(tq, torch.from_numpy(m)[None, None])[0].permute(1, 2, 0).numpy()
            Z[f'{k}_{i}'] = np.clip(o * 255, 0, 255).astype(np.uint8)[y0 - 12 - Y:y1 + 12 - Y, x0 - 12 - X:x1 + 12 - X, ::-1]; tot += 1
    np.savez(cache, **Z); print('refeitos', tot)
def fusoes(n, ent):          # etiqueta dentro de uma fusão: tira só a parte dela da mistura
    import pcf_visual as P, cena_card_padrao as CP
    sm = P.sm
    if n == 1:                # card entra (3568-3578) sobre o quadro 3567, que ainda tinha a etiqueta
        an = [f for _, f in quadros(ent, 3567, 3568)][0]; li = trechos(1, None)[-1][2](3567, an.copy()); dif = li.astype(np.float32) - an
        return [(3568, 3580, lambda i, f: np.clip(f + dif * (1 - sm((i - 3567) / 11)) + .5, 0, 255).astype(np.uint8))]
    if n == 6:                # card sai (4561-4571) para a tela final
        def fn(i, f):
            com = CP.quadro(6, min(i, 4567)); pl = P.pill; P.pill = lambda fr, *a, **k: fr; sem = CP.quadro(6, min(i, 4567)); P.pill = pl
            return np.clip(f + (sem.astype(np.float32) - com) * sm((4572 - i) / 11) + .5, 0, 255).astype(np.uint8)
        return [(4561, 4572, fn)]
    return []
def trechos(n, cache):
    Z = dict(np.load(cache)) if cache and os.path.exists(cache) else {}; R = []
    for k, e in enumerate(E[n]):
        a, b, x0, y0, x1, y1, p = e
        if p:
            ks = sorted(int(s.split('_')[1]) for s in Z if s.startswith(f'{k}_') and s.split('_')[1].isdigit())
            A = np.zeros((y1 - y0 + 24, x1 - x0 + 24), np.float32); A[7:-7, 7:-7] = 1; A = cv2.GaussianBlur(A, (0, 0), 2.2)[..., None]
            def fn(i, f, k=k, ks=ks, A=A, x0=x0, y0=y0, x1=x1, y1=y1):
                u = max(q for q in ks if q <= i); v = min(q for q in ks if q >= i); g = Z[f'{k}_{u}'].astype(np.float32)
                if v > u: t = (i - u) / (v - u); g = g * (1 - t) + Z[f'{k}_{v}'] * t
                r = f[y0 - 12:y1 + 12, x0 - 12:x1 + 12]; r[:] = (r * (1 - A) + g * A + .5).astype(np.uint8); return f
        else:
            def fn(i, f, x0=x0, y0=y0, x1=x1, y1=y1):
                X0, X1 = max(0, x0 - 8), min(1080, x1 + 8); s = f[y0 - 9:y0 - 4, X0:X1].astype(np.float32).mean(0); d = f[y1 + 2:y1 + 6, X0:X1].astype(np.float32).mean(0); s, d = [cv2.GaussianBlur(q[None], (0, 0), 25, borderType=cv2.BORDER_REPLICATE)[0] for q in (s, d)]
                h = y1 - y0 + 6; t = np.linspace(0, 1, h)[:, None, None]; g = s[None] * (1 - t) + d[None] * t + np.random.default_rng(i % 4).normal(0, .8, (h, X1 - X0, 1)); f[y0 - 4:y1 + 2, X0:X1] = np.clip(g + .5, 0, 255).astype(np.uint8); return f
        R.append((a, b + 1, fn))
    return R
if __name__ == '__main__':
    n, ent, cache = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    if len(sys.argv) == 4: calcula(n, ent, cache); confere(n, ent, cache)
    else:
        from remenda_trecho import remenda
        remenda(ent, sys.argv[4], trechos(n, cache) + fusoes(n, ent), int(sys.argv[5]) if len(sys.argv) > 5 else 33_000_000)
