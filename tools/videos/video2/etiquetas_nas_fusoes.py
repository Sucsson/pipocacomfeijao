"""Vídeo 2: nas fusões entre as ilustrações novas e as cenas antigas, reconstrói o fundo da etiqueta a partir do quadro já montado (não da v25).
uso: LAMA=... python3 etiquetas_nas_fusoes.py v25.mp4 etiquetas.npz"""
import os, sys, numpy as np, torch
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..', AQ + '/../lib']
import cenas_v27 as V, episodios_v29 as EP, tira_etiquetas as TE
V.CEN = [(a, b, EP.S if a == 1672 else S) for a, b, S in V.CEN]
ent, npz = sys.argv[1:3]; Z = dict(np.load(npz)); TR = V.monta(ent); torch.set_num_threads(2); M = torch.jit.load(os.environ['LAMA'], map_location='cpu').eval()
for k, e in enumerate(TE.E[2][:-1]):
    a, b, x0, y0, x1, y1, p = e; X, Y, w, h = TE.janela(e); fe = []
    if not any(A < b + 1 and B > a for A, B, _ in TR): continue
    for i, f0 in TE.quadros(ent, a, b + 1):
        if not any(A <= i < B for A, B, _ in TR): continue
        f = f0.copy()
        for A, B, fn in TR:
            if A <= i < B: f = fn(i, f)
        c = f[Y:Y + h, X:X + w]
        if np.abs(c.astype(int) - f0[Y:Y + h, X:X + w]).mean() < .3: continue
        m = np.zeros((h, w), np.float32); m[y0 - 9 - Y:y1 + 9 - Y, x0 - 9 - X:x1 + 9 - X] = 1; q = torch.from_numpy(c[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
        with torch.inference_mode(): o = M(q, torch.from_numpy(m)[None, None])[0].permute(1, 2, 0).numpy()
        Z[f'{k}_{i}'] = np.clip(o * 255, 0, 255).astype(np.uint8)[y0 - 12 - Y:y1 + 12 - Y, x0 - 12 - X:x1 + 12 - X, ::-1]; fe.append(i)
    print(k, (a, b), len(fe), fe[:1], fe[-1:], flush=True)
np.savez(npz, **Z)
