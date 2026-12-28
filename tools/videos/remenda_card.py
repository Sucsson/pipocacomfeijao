"""Troca uma linha do card do acervo dentro de um MP4 pronto, sem remontar o vídeo.
Acha o card em cada quadro (posição, zoom, opacidade, cor), troca só a faixa que mudou entre card antigo e novo,
recodifica apenas os blocos entre quadros-chave da cena do card e copia o resto da imagem e todo o áudio.
uso: python3 remenda_card.py entrada.mp4 antigo.png novo.png saida.mp4 inicio fim cw_min cw_max [zoom]   (tempos em s, com folga)
"""
import cv2, numpy as np, subprocess, sys, os, json, tempfile
W, H, FPS = 1080, 1920, 30
ent, pa, pn, sai = sys.argv[1:5]; t0, t1 = float(sys.argv[5]), float(sys.argv[6]); C0, C1 = int(sys.argv[7]), int(sys.argv[8]); ZOOM = len(sys.argv) > 9
def run(*a, **k): return subprocess.run(a, check=True, capture_output=True, **k).stdout
old = cv2.imread(pa, -1); new = cv2.imread(pn, -1); assert old.shape == new.shape, (old.shape, new.shape)
pre = lambda c: (c[..., :3] * (c[..., 3:] / 255.)).astype(np.uint8)
old, new = pre(old), pre(new); hh, ww = old.shape[:2]
ys, xs = np.where(np.abs(old.astype(int) - new).max(2) > 6); BX = (xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7)   # faixa que muda
F0, F1 = BX[1] / hh - .075, min(BX[3] / hh + .085, .985) if BX[3] / hh < .85 else BX[3] / hh + .012      # tira usada para achar o card: linha de cima e a de baixo
_m = {}
def card(cw):
    if cw not in _m:
        ch = int(round(hh * cw / ww)); _m[cw] = [cv2.resize(i, (cw, ch), interpolation=cv2.INTER_AREA) for i in (old, new)]
    return _m[cw]
def acha(g, cws):
    b = (-1, 0, 0)
    for cw in cws:
        o = card(cw)[0]; a, z = int(o.shape[0] * F0), int(o.shape[0] * F1); x0 = (W - cw) // 2
        tp = cv2.cvtColor(o[a:z, 24:-24], cv2.COLOR_BGR2GRAY); roi = g[150 + a:min(H, 420 + z), x0 + 22:x0 + cw - 22]
        _, v, _, p = cv2.minMaxLoc(cv2.matchTemplate(roi, tp, cv2.TM_CCOEFF_NORMED))
        if v > b[0]: b = (v, cw, 150 + p[1], x0 - 2 + p[0])
    return b
def telas(cw, x0, y0, M=None):
    r = []
    for c in card(cw):
        t = np.zeros((H, W, 3), np.uint8); q = c[:H - y0]; t[y0:y0 + q.shape[0], x0:x0 + cw] = q
        r.append(cv2.warpAffine(t, M, (W, H), flags=cv2.INTER_LINEAR) if M is not None else t)
    return r
XR = []
def remenda(f, o, n, tira, cx, gref):
    ya, yb = tira; xa, xb = cx[0], cx[2]
    F = f[ya:yb, xa:xb].astype(np.float32); O = o[ya:yb, xa:xb].astype(np.float32); N = n[ya:yb, xa:xb].astype(np.float32)
    A = np.c_[O.reshape(-1, 3), np.ones(O.size // 3, np.float32)]; X = np.linalg.lstsq(A[::3], F.reshape(-1, 3)[::3], rcond=None)[0]
    g = float(np.ones(3) @ X[:3] @ np.ones(3) / 3)
    hp = lambda q: q - cv2.GaussianBlur(q, (0, 0), 9)
    if gref:      # transição quase toda na outra cena: só a diferença entre os cards, na opacidade medida nos contornos
        ho, hf = hp(O @ XR[0][:3]), hp(F); k = float((ho * hf).sum() / (ho * ho).sum())
        if k < .9:      # card translúcido: tira o card antigo, fecha o lugar das letras com o que há em volta e põe o novo
            k = max(k, 0); B = F - k * (O @ XR[0][:3]); lm = np.abs(hp(O)).max(2) > 5; lm[:, :6] = lm[:, -6:] = False
            dz = np.abs(O - N).max(2) > 3; zona = cv2.dilate((lm & dz).astype(np.uint8), np.ones((11, 11), np.uint8)).astype(np.float32)
            fora = 1 - zona; ch = sum(1e-3 ** n_ * cv2.GaussianBlur(B * fora[..., None], (0, 0), q_) for n_, q_ in enumerate((5, 14))) / (sum(1e-3 ** n_ * cv2.GaussianBlur(fora, (0, 0), q_) for n_, q_ in enumerate((5, 14)))[..., None] + 1e-7)
            z = cv2.GaussianBlur(zona, (0, 0), 1.2)[..., None]; B = B * (1 - z) + ch * z
            m = np.zeros(F.shape[:2], np.float32); m[cx[1] - ya:cx[3] - ya, 5:-5] = 1; m = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None]
            out = f.copy(); out[ya:yb, xa:xb] = np.clip(F * (1 - m) + (B + k * (N @ XR[0][:3])) * m + .5, 0, 255).astype(np.uint8); return out, k * gref
    else: XR[:] = [X]
    R = F - (A @ X).reshape(F.shape); Rb = cv2.resize(cv2.GaussianBlur(cv2.resize(R, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 7), (F.shape[1], F.shape[0]))
    w = float(np.clip((.88 - g / gref) / .2, 0, 1)) if gref else 0
    # onde havia texto/linha do card antigo, nada do resto original passa (senão fica sombra do botão velho na entrada e na saída)
    v = cv2.dilate((np.abs(O - N).max(2) > 3).astype(np.uint8), np.ones((13, 13), np.uint8)).astype(np.float32); w = w * (1 - cv2.GaussianBlur(v, (0, 0), 2))[..., None]
    S = (np.c_[N.reshape(-1, 3), np.ones(N.size // 3, np.float32)] @ X).reshape(F.shape) + Rb + w * (R - Rb)
    m = np.zeros(F.shape[:2], np.float32); m[cx[1] - ya:cx[3] - ya, 5:-5] = 1; m = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None]
    out = f.copy(); out[ya:yb, xa:xb] = np.clip(F * (1 - m) + S * m + .5, 0, 255).astype(np.uint8); return out, g
# quadros-chave
pk = [l.split(',') for l in run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', ent, text=True).split()]
nt = len(pk); K = sorted(round(float(p[0]) * FPS) for p in pk if 'K' in p[1]) + [nt]
c = cv2.VideoCapture(ent); a = int(t0 * FPS); b = min(nt, int(t1 * FPS)); k0 = max(k for k in K if k <= a)
raw = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{(k0 - .5) / FPS if k0 else 0:.5f}', '-i', ent, '-frames:v', str(b - k0), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
fr = lambda p: (lambda d: np.frombuffer(d, np.uint8).reshape(H, W, 3) if len(d) == W * H * 3 else None)(p.stdout.read(W * H * 3))
# 1a passada: posições
P = {}; cwp = None; zp = None
for i in range(k0, b):
    f = fr(raw)
    if f is None: break
    if i < a: continue
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    if not ZOOM: r = acha(g, range(C0, C1 + 1) if cwp is None else range(max(C0, cwp - 2), min(C1, cwp + 3) + 1))
    else:
        r = (-1,)
        for z in [0.] + [z for z in np.arange(.004, .1661, .004) if zp is None or abs(z - zp) < .017]:
            s = 1 / (1 + z); cy = 175 + 690 * 1380 / hh; cxp = (W - C0) / 2 + 500 * 1380 / hh
            if z: M = np.float32([[1 + z, 0, -cxp * z], [0, 1 + z, -cy * z]]); h = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP)
            else: h = g
            q = acha(h, [C0])
            if q[0] > r[0]: r = q + (z,)
        if r[4] > 0:      # refino do zoom
            for z in np.arange(r[4] - .004, r[4] + .0041, .0005):
                if z <= 0: continue
                M = np.float32([[1 + z, 0, -cxp * z], [0, 1 + z, -cy * z]]); q = acha(cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP), [C0])
                if q[0] > r[0]: r = q + (float(z),)
    if ZOOM and r[0] > .8: zp = r[4]
    if r[0] > .55: P[i] = r; cwp = r[1] if r[0] > .8 else cwp
raw.wait()
ii = sorted(P); s, e = ii[0], ii[-1]
# pontas da entrada e da saída: card quase transparente, a posição sai da vizinhança
def solto(i, viz, sobe):
    c.set(cv2.CAP_PROP_POS_FRAMES, i); g = cv2.cvtColor(c.read()[1], cv2.COLOR_BGR2GRAY).astype(np.float32); g = g - cv2.GaussianBlur(g, (0, 0), 6)
    v, cw, y, x = P[viz][:4]; o = card(cw)[0]; a_, z_ = int(o.shape[0] * F0), int(o.shape[0] * F1); tp = cv2.cvtColor(o[a_:z_, 24:-24], cv2.COLOR_BGR2GRAY).astype(np.float32); tp = tp - cv2.GaussianBlur(tp, (0, 0), 6)
    roi = g[y + a_ - 1:min(H, y + z_ + (50 if sobe else 1)), x + 24:x + 24 + tp.shape[1]]; _, q, _, l = cv2.minMaxLoc(cv2.matchTemplate(roi, tp, cv2.TM_CCOEFF_NORMED)); return q, (q, cw, y - 1 + l[1], x) + tuple(P[viz][4:])
for passo, viz, sobe in ((-1, s, True), (1, e, False)):
    for _k in range(4):
        i = viz + passo
        if not 0 <= i < nt: break
        q, d = solto(i, viz, sobe)
        if q < .1: break
        P[i] = d; print('  ponta', i, round(q, 2), d[1:4]); viz = i
ii = sorted(P); s, e = ii[0], ii[-1]
print(os.path.basename(ent), 'card', s / FPS, e / FPS, 'quadros', len(ii), 'buracos', [i for i in range(s, e) if i not in P], 'pior', sorted((round(P[i][0], 3), i) for i in ii)[:4])
print('  amostra', [(i, *[round(float(v), 4) for v in P[i]]) for i in ii[::max(1, len(ii) // 10)]])
k1 = max(k for k in K if k <= s); k2 = min(k for k in K if k > e)
tmp = tempfile.mkdtemp(); T = lambda n: os.path.join(tmp, n)
# estático: posição única (evita tremor)
yb_ = max(set(P[i][2] for i in ii), key=[P[i][2] for i in ii].count); xb_ = max(set(P[i][3] for i in ii), key=[P[i][3] for i in ii].count)
nivel = run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=level', '-of', 'csv=p=0', ent, text=True).strip()
sps = lambda p: run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=extradata_hash', '-show_data_hash', 'md5', '-of', 'csv=p=0', p, text=True).strip()
cod = None      # o trecho novo precisa do mesmo cabeçalho H.264 do original para a emenda tocar em qualquer aparelho
cand = [['-crf', '14', '-x264-params', 'stitchable=1'], ['-b:v', '3500k', '-maxrate', '9M', '-bufsize', '18M']]
for pre in ([], ['-preset', 'slow']):
    cand += [[*pre, '-b:v', '5M', '-crf', str(q), '-x264-params', f'zones=0,99999,b={max(1.0, 2 ** ((q - 15) / 5)):.2f}'] for q in range(16, 31)]
for o_ in cand:
    run('ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '/dev/zero', '-frames:v', '4', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-level', str(int(nivel) / 10), *o_, T('t.mp4'))
    if sps(T('t.mp4')) == sps(ent): cod = o_; break
print('  codificacao', cod, flush=True)
assert cod, 'sem cabecalho igual'
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{(k1 - .5) / FPS if k1 else 0:.5f}', '-i', ent, '-frames:v', str(k2 - k1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-pix_fmt', 'yuv420p', '-c:v', 'ffv1', T('m.mkv')], stdin=subprocess.PIPE)
gs = []; gref = None; ult = None
frames = []
def dados(i):
    r = P[i]; cw = r[1]; y0, x0 = r[2], r[3]; M = None
    if ZOOM:
        x0 = xb_; y0 = yb_ if abs(y0 - yb_) <= 1 or r[4] > 0 else y0; z = 0 if r[4] < .002 else (.16 if r[4] > .1585 else r[4])
        cy = 175 + 690 * 1380 / hh; cxp = (W - C0) / 2 + 500 * 1380 / hh
        if z: M = np.float32([[1 + z, 0, -cxp * z], [0, 1 + z, -cy * z]])
    elif C0 == C1: x0 = xb_; y0 = yb_ if abs(y0 - yb_) <= 1 else y0
    o, n = telas(cw, x0, y0, M); s_ = cw / ww
    def pt(x, y):
        x, y = x0 + x * s_, y0 + y * s_
        return (x * M[0, 0] + M[0, 2], y * M[1, 1] + M[1, 2]) if M is not None else (x, y)
    p, q = pt(BX[0], BX[1]), pt(BX[2], BX[3]); u, v = pt(0, F0 * hh), pt(0, F1 * hh)
    return o, n, (int(u[1]), min(H, int(v[1]))), (int(p[0]) - 6, int(p[1]), int(q[0]) + 7, int(q[1]) + 1)
meio = ii[len(ii) // 2]
c.set(cv2.CAP_PROP_POS_FRAMES, meio); gref = remenda(c.read()[1], *dados(meio), None)[1]
for i in range(k1, k2):
    y_ = np.frombuffer(rd.stdout.read(W * H * 3 // 2), np.uint8).reshape(H * 3 // 2, W)
    if i in P:
        f = cv2.cvtColor(y_, cv2.COLOR_YUV2BGR_I420); h_, g = remenda(f, *dados(i), gref); gs.append(round(g / gref, 2))
        y_ = np.clip(y_.astype(np.int16) + cv2.cvtColor(h_, cv2.COLOR_BGR2YUV_I420).astype(np.int16) - cv2.cvtColor(f, cv2.COLOR_BGR2YUV_I420), 0, 255).astype(np.uint8)
    wr.stdin.write(y_.tobytes())
wr.stdin.close(); wr.wait(); rd.wait()
# codifica uma vez; se o arquivo passar do limite da página (32 MiB), repete com menos folga a partir do trecho sem perda
pos = [(round(float(l.split(',')[0]) * FPS), int(l.split(',')[1])) for l in run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time,size', '-of', 'csv=p=0', ent, text=True).split()]
teto = 33_300_000 - (os.path.getsize(ent) - sum(z for q, z in pos if k1 <= q < k2)); print('  teto do trecho MB', round(teto / 1e6, 2), 'original', round(sum(z for q, z in pos if k1 <= q < k2) / 1e6, 2))
import re
for f_ in (1, .7, .5, .36, .26, .19, .14):
    x = [re.sub(r'b=([\d.]+)$', lambda m: f'b={float(m[1]) * f_:.2f}', re.sub(r'^3500k$', f'{int(3500 * f_)}k', v)) for v in cod]
    if '14' in x: x[x.index('14')] = str(round(14 + 6 * (1 / f_ - 1) ** .6))
    run('ffmpeg', '-v', 'error', '-y', '-i', T('m.mkv'), '-an', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-level', str(int(nivel) / 10), *x, '-video_track_timescale', '15360', T('m.mp4'))
    if os.path.getsize(T('m.mp4')) <= teto: break
print('  trecho', x, round(os.path.getsize(T('m.mp4')) / 1e6, 2), 'MB', flush=True)
print('  opacidade', gs[:14], '...', gs[-12:])
# emenda
def corta(x, y, n): run('ffmpeg', '-v', 'error', '-y', '-ss', f'{x / FPS + (.001 if x else 0):.5f}', '-i', ent, '-an', '-c', 'copy', '-frames:v', str(y - x), '-video_track_timescale', '15360', T(n))
print('  cabecalho igual:', sps(ent) == sps(T('m.mp4')), sps(ent), sps(T('m.mp4')), 'blocos', k1, k2, nt)
partes = []
if k1: corta(0, k1, 'a.mp4'); partes.append('a')
partes.append('m')
if k2 < nt: corta(k2, nt, 'c.mp4'); partes.append('c')
dur = dict(a=k1, m=k2 - k1 + 1, c=nt - k2)   # +1: o corte copiado começa 1 quadro adiantado na emenda; a PROVA confere os tempos
open(T('l.txt'), 'w').write(''.join(f"file '{T(p + '.mp4')}'\nduration {dur[p] / FPS:.6f}\n" for p in partes))
run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', T('l.txt'), '-i', ent, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', '-video_track_timescale', '15360', sai)
# prova: mesmos tempos, mesmo audio, imagem identica fora da cena
def md5(p, m): return [l.split(',')[-1].strip() for l in run('ffmpeg', '-v', 'error', '-i', p, '-map', m, *(['-c', 'copy'] if m == '0:a' else []), '-f', 'framemd5', '-', text=True).splitlines() if not l.startswith('#')]
def pts(p): return sorted(round(float(x) * FPS, 2) for x in run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', p, text=True).split())
A, B = md5(ent, '0:v'), md5(sai, '0:v')
dif = [i for i in range(max(len(A), len(B))) if i >= len(A) or i >= len(B) or A[i] != B[i]]
print('  PROVA quadros', len(A), len(B), 'tempos iguais', pts(ent) == pts(sai), 'audio igual', md5(ent, '0:a') == md5(sai, '0:a'), 'imagem difere so em', dif[0], dif[-1], 'bloco', k1, k2 - 1, 'MB', round(os.path.getsize(ent) / 1e6, 1), round(os.path.getsize(sai) / 1e6, 1))
# sincronia: no bloco refeito, a parte de fora da faixa tem de casar com o MESMO quadro do original (e não com o vizinho)
def faixa(p): return np.frombuffer(run('ffmpeg', '-v', 'error', '-i', p, '-vf', f"select='between(n,{k1},{k2 - 1})',crop={W}:700:0:0,scale=270:176", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'), np.uint8).reshape(-1, 176, 270).astype(np.int16)
U, V = faixa(ent), faixa(sai); d0 = np.abs(U - V).mean((1, 2)); d1 = np.abs(U[:-1] - V[1:]).mean(); print('  SINCRONIA mesmo quadro: media', round(float(d0.mean()), 3), 'pior', round(float(d0.max()), 3), '| quadro vizinho: media', round(float(d1), 3), '| ok', bool(d0.mean() < d1 and d0.max() < 1))
