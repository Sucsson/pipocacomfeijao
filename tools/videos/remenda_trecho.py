"""Troca a imagem de alguns trechos de um MP4 pronto sem remontar o vídeo: recodifica só os blocos (entre quadros-chave)
que contêm os trechos; o resto da imagem e todo o áudio são copiados.
uso: from remenda_trecho import remenda; remenda('entrada.mp4', 'saida.mp4', [(a, b, fn), ...])   a, b em quadros; fn(i, bgr) -> bgr"""
import cv2, numpy as np, subprocess, os, re, tempfile
W, H, FPS = 1080, 1920, 30
def run(*a, **k): return subprocess.run(a, check=True, capture_output=True, **k).stdout
def sps(p): return run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=extradata_hash', '-show_data_hash', 'md5', '-of', 'csv=p=0', p, text=True).strip()
def remenda(ent, sai, trechos, teto=33_300_000):
    tmp = tempfile.mkdtemp(); T = lambda n: os.path.join(tmp, n)
    pos = [l.split(',') for l in run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time,size,flags', '-of', 'csv=p=0', ent, text=True).split()]
    pos = [(round(float(a) * FPS), int(b), c) for a, b, c in pos]; nt = len(pos); K = sorted(q for q, _, c in pos if 'K' in c) + [nt]
    bl = []      # blocos a refazer
    for a, b, _ in sorted(trechos, key=lambda x: x[0]):
        k1, k2 = max(k for k in K if k <= a), min(k for k in K if k >= b)
        if bl and k1 <= bl[-1][1] + 8:          # sobra de poucos quadros entre dois blocos se perde na junção: entra no bloco
            bl[-1][1] = max(k2, bl[-1][1])
        else: bl.append([k1, k2])
    nivel = int(run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=level', '-of', 'csv=p=0', ent, text=True)) / 10
    cand = [['-crf', '14', '-x264-params', 'stitchable=1'], ['-b:v', '3500k', '-maxrate', '9M', '-bufsize', '18M']]
    for pre in ([], ['-preset', 'slow']): cand += [[*pre, '-b:v', '5M', '-crf', str(q), '-x264-params', f'zones=0,99999,b={max(1.0, 2 ** ((q - 15) / 5)):.2f}'] for q in range(16, 31)]
    base = ['-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-level', str(nivel)]; cod = None
    for o in cand:      # o trecho novo precisa do mesmo cabeçalho H.264 do original
        run('ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '/dev/zero', '-frames:v', '4', *base, *o, T('t.mp4'))
        if sps(T('t.mp4')) == sps(ent): cod = o; break
    assert cod, 'sem cabeçalho igual'
    for n, (k1, k2) in enumerate(bl):
        rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, k1 - .5) / FPS:.5f}', '-i', ent, '-frames:v', str(k2 - k1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
        wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'ffv1', T(f'm{n}.mkv')], stdin=subprocess.PIPE)
        for i in range(k1, k2):
            y = np.frombuffer(rd.stdout.read(W * H * 3 // 2), np.uint8).reshape(H * 3 // 2, W)
            for a, b, fn in trechos:
                if a <= i < b:
                    f = cv2.cvtColor(y, cv2.COLOR_YUV2BGR_I420); g = fn(i, f.copy())
                    y = np.clip(y.astype(np.int16) + cv2.cvtColor(g, cv2.COLOR_BGR2YUV_I420).astype(np.int16) - cv2.cvtColor(f, cv2.COLOR_BGR2YUV_I420), 0, 255).astype(np.uint8)
            wr.stdin.write(y.tobytes())
        wr.stdin.close(); wr.wait(); rd.wait()
    resto = os.path.getsize(ent) - sum(z for q, z, _ in pos if any(a <= q < b for a, b in bl))
    F_ = (1, .7, .5, .36, .3, .26, .22, .19, .165, .14)
    def tenta(k):          # comprime os blocos com o nível k e devolve o tamanho total
        f_ = F_[k]; x = [re.sub(r'b=([\d.]+)$', lambda m: f'b={float(m[1]) * f_:.2f}', re.sub(r'^3500k$', f'{int(3500 * f_)}k', v)) for v in cod]
        if '14' in x: x[x.index('14')] = str(round(14 + 6 * (1 / f_ - 1) ** .6))
        for n in range(len(bl)): run('ffmpeg', '-v', 'error', '-y', '-i', T(f'm{n}.mkv'), '-an', *base, *x, '-video_track_timescale', '15360', T(f'm{n}.mp4'))
        return x, resto + sum(os.path.getsize(T(f'm{n}.mp4')) for n in range(len(bl)))
    prev = lambda k: 2 ** (-(6 * (1 / F_[k] - 1) ** .6) / 6) if '14' in cod else F_[k]          # tamanho relativo esperado de cada nível
    k = 5; x, z = tenta(k); vi = {k: z}
    while True:          # estima o melhor nível que cabe no teto a partir da última medida; para quando ele já foi medido
        cabe = [j for j in range(len(F_)) if (vi[j] if j in vi else resto + (z - resto) * prev(j) / prev(k)) <= teto and not any(vi[i] > teto and j < i for i in vi)]; j = min(cabe or [len(F_) - 1])
        if j in vi: break
        k = j; x, z = tenta(k); vi[k] = z
    if k != j: x, z = tenta(j)
    usado = x; partes = []; p = 0
    def copia(x, y):
        n = f'c{x}.mp4'; run('ffmpeg', '-v', 'error', '-y', '-ss', f'{x / FPS + (.001 if x else 0):.5f}', '-i', ent, '-an', '-c', 'copy', '-frames:v', str(y - x), '-video_track_timescale', '15360', T(n)); partes.append([n, y - x, x])
    for n, (k1, k2) in enumerate(bl):
        if k1 > p: copia(p, k1)
        partes.append([f'm{n}.mp4', k2 - k1, None]); p = k2
    if p < nt: copia(p, nt)
    ini = lambda q: round(float(run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=start_time', '-of', 'csv=p=0', T(q), text=True)) * FPS)
    linhas = []
    for j, (n, d, x) in enumerate(partes):     # um corte copiado do meio pode começar 1 quadro adiantado: compensa na duração do anterior
        prox = partes[j + 1] if j + 1 < len(partes) else None
        linhas.append(f"file '{T(n)}'\nduration {(d + (1 if prox and prox[2] else 0) - (1 if x else 0)) / FPS:.6f}\n")
    open(T('l.txt'), 'w').write(''.join(linhas))
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', T('l.txt'), '-i', ent, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', '-video_track_timescale', '15360', sai)
    md5 = lambda p, m: [l.split(',')[-1].strip() for l in run('ffmpeg', '-v', 'error', '-i', p, '-map', m, *(['-c', 'copy'] if m == '0:a' else []), '-f', 'framemd5', '-', text=True).splitlines() if not l.startswith('#')]
    pts = lambda p: sorted(round(float(q) * FPS, 2) for q in run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', p, text=True).split())
    A, B = md5(ent, '0:v'), md5(sai, '0:v'); fora = [i for i in range(len(A)) if A[i] != B[i] and not any(a <= i < b for a, b in bl)] if len(A) == len(B) else 'nº de quadros diferente'
    print(os.path.basename(sai), 'blocos', bl, 'cod', usado, '\n  PROVA quadros', len(A), len(B), '| tempos iguais', pts(ent) == pts(sai), '| audio igual', md5(ent, '0:a') == md5(sai, '0:a'), '| mudou fora dos blocos', fora, '| MB', round(os.path.getsize(sai) / 1e6, 1), flush=True)
