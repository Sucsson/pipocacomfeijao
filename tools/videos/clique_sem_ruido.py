"""Tira o som grave que entra no último instante da tela final (66 e 131 Hz, vem do próprio tela_final_clique_audio.flac a partir de 3,16 s; achado pelo
Agente 09 no vídeo 9). Só os pacotes de áudio do fim são refeitos: o resto do som e toda a imagem são copiados, bit a bit.
uso: python3 clique_sem_ruido.py entrada.mp4 saida.mp4 INICIO_DO_RUIDO (segundos)"""
import sys, subprocess, numpy as np, av
ent, sai, t0 = sys.argv[1], sys.argv[2], float(sys.argv[3]); SR = av.open(ent).streams.audio[0].rate
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', ent, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
a, b = int((t0 - .36) * SR), int((t0 - .02) * SR); x[a:b] *= (np.cos(np.linspace(0, np.pi / 2, b - a)) ** 2)[:, None]; x[b:] = 0
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'aac', '-b:a', '192k', '/tmp/_csr.m4a'], input=x.tobytes(), check=True)
A, B, O = av.open(ent), av.open('/tmp/_csr.m4a'), av.open(sai, 'w', options={'movflags': 'faststart', 'video_track_timescale': '15360'})
v, s = O.add_stream_from_template(A.streams.video[0]), O.add_stream_from_template(A.streams.audio[0]); corte = (a // 1024 - 1) * 1024; P = []; n = [0, 0]
for p in A.demux():
    if p.dts is None: continue
    if p.stream.type == 'video': P.append((float(p.dts * p.time_base), p, v))
    elif p.pts < corte: P.append((float(p.dts * p.time_base), p, s)); n[0] += 1; fim = p.pts
for p in B.demux():
    if p.dts is not None and p.pts >= corte: P.append((float(p.dts * p.time_base), p, s)); n[1] += 1; assert n[1] > 1 or p.pts == fim + 1024, (p.pts, fim)
for _, p, k in sorted(P, key=lambda q: q[0]): p.stream = k; O.mux(p)
O.close(); md = lambda f, m: [l.split(',')[-1] for l in subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', m, '-c', 'copy', '-f', 'framemd5', '-'], capture_output=True, text=True, check=True).stdout.splitlines() if l[0] != '#']
va, vb, aa, ab = md(ent, '0:v'), md(sai, '0:v'), md(ent, '0:a'), md(sai, '0:a'); d = [i for i, (p, q) in enumerate(zip(aa, ab)) if p != q]
print('imagem igual', va == vb, '| pacotes de som', len(aa), len(ab), '| mudou do pacote', d[0] if d else None, f'({d[0] * 1024 / SR:.2f} s)' if d else '')
