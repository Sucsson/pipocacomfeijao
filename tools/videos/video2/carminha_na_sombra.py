"""Vídeo 2 (OK do André, 30/12/2026): em 1:37, a metade de baixo da tela dividida deixa de ser preta. A Carminha já está lá, na sombra e fora de foco,
e em 1:40 a luz acende nela (antes, ela deslizava sobre o preto).
uso: LAMA=big-lama.pt python3 carminha_na_sombra.py entrada.mp4 saida.mp4 [teto]     TESTE=1 gera folha em /tmp/ca.jpg"""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/..')
A, ENT, FIM, Y0, Y1, W = 2905, 3002, 3014, 788, 1566, 1080
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
def prepara(ent):
    import torch
    c = cv2.VideoCapture(ent); c.set(1, FIM); f = c.read()[1]; torch.set_num_threads(1); M = torch.jit.load(os.environ['LAMA'], map_location='cpu').eval(); q = f[Y0:Y0 + 776].copy(); h = q.shape[0]
    m = np.zeros((h, W), np.float32); m[1380 - Y0:1485 - Y0, 48:194] = 1; cv2.circle(m, (540, 783 - Y0), 80, 1., -1)
    with torch.inference_mode(): o = M(torch.from_numpy(q[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255, torch.from_numpy(m)[None, None])[0].permute(1, 2, 0).numpy()[..., ::-1] * 255
    s = cv2.resize(np.clip(o, 0, 255).astype(np.uint8), (W, Y1 - Y0)); return f, s
def trecho(ent):
    luz, s = prepara(ent); h = Y1 - Y0; b = cv2.GaussianBlur(s, (0, 0), 9).astype(np.float32); g = b.mean(2, keepdims=True); b = (b * .7 + g * .3) * np.float32([1.05, .92, 1.]) * .46      # sombra: fora de foco, fria e escura
    vx = (np.arange(W) - W / 2) / (W / 2); vy = (np.arange(h) - h / 2) / (h / 2); vin = (1 - .28 * np.clip(vx[None] ** 2 + vy[:, None] ** 2, 0, 1.6) / 1.6)[..., None].astype(np.float32)
    def fn(i, f):
        z = 1.06 - .06 * sm((i - A) / (ENT - A)); d = cv2.warpAffine(b, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, h / 2 * (1 - z)]]), (W, h), borderMode=cv2.BORDER_REPLICATE) * vin; p = f[Y0:Y1].astype(np.float32)
        if i < 2913: k = sm((i - A) / 8); f[Y0:Y1] = np.clip(p + d * k * k, 0, 255); return f         # sai da fusão anterior
        if i >= ENT: k = sm((i - ENT + 1) / 9); r = d * (1 - k) + luz[Y0:Y1] * k
        else: r = d
        y = f[700:870, 455:625].max(2); a = np.zeros((h, W), np.float32)        # o selo "=" continua na frente
        cor = f[700:870, 455:625].astype(int); am = ((cor[..., 2] - cor[..., 0]) > 45).astype(np.uint8)
        if i >= ENT: a[:870 - Y0, 455:625] = np.hypot(*np.meshgrid(np.arange(455, 625) - 540, np.arange(Y0, 870) - 783)) < 71
        elif am[Y0 - 700:].sum() > 40:
            am = cv2.morphologyEx(am, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))); op = min(1., np.percentile(cor[..., 2][am > 0], 90) / 225); a[:870 - Y0, 455:625] = am[Y0 - 700:] * op
        a = cv2.GaussianBlur(a, (0, 0), .7)[..., None]; r = r * (1 - a) + (p * a if i >= ENT else p * (a > .02)); f[Y0:Y1] = np.clip(r, 0, 255); return f
    return [(A, FIM, fn)]
if __name__ == '__main__':
    ent = sys.argv[1]; TR = trecho(ent)
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); r = []
        for i in (2904, 2907, 2909, 2911, 2913, 2930, 2972, 2974, 2976, 2980, 3001, 3002, 3003, 3005, 3007, 3009, 3012, 3014):
            c.set(1, i); f = c.read()[1]; f = TR[0][2](i, f) if A <= i < FIM else f; x = cv2.resize(f[:1760], (216, 352), interpolation=3); cv2.putText(x, str(i), (4, 346), 0, .5, (0, 255, 0), 1); r.append(x)
        cv2.imwrite('/tmp/ca.jpg', np.vstack([np.hstack(r[:9]), np.hstack(r[9:])])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 31_300_000)
