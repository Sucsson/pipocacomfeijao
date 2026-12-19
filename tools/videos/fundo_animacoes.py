"""Toda animação tem fundo: troca o preto puro das cenas de animação pelo fundo quente da identidade
(o mesmo da cena do card do vídeo 2: escuro com brilho vinho). O que é conteúdo — inclusive o miolo escuro
de cards (cinza-escuro, não preto) — fica intacto; só o preto chapado (máx. do canal < ~10) vira fundo.
Uso: python3 fundo_animacoes.py entrada.mp4 saida.mp4 INI-FIM [INI-FIM ...]   (segundos; fusões de 0,25 s nas bordas)"""
import sys, subprocess, numpy as np, cv2, os
SRC, OUT = sys.argv[1], sys.argv[2]
SEGS = [tuple(map(float, s.split('-'))) for s in sys.argv[3:]]
W, H, FPS = 1080, 1920, 30
BG = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'truman', 'card', 'bg_v2card.png')).astype(np.float32)
def weight(t):
    k = 0.0
    for a, b in SEGS:
        k = max(k, min(1.0, (t - a + 0.25) / 0.25, (b + 0.25 - t) / 0.25))
    return max(0.0, k)
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    k = weight(t)
    if k > 0:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        mx = cv2.GaussianBlur(f.max(axis=2), (5, 5), 0)
        w = (np.clip((10 - mx) / 5, 0, 1) * k)[..., None]
        out = f * (1 - w) + np.maximum(BG, f) * w
        buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
