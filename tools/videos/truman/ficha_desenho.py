"""Vídeo 1: na ficha 1077, troca a frase datilografada (redundante com a narração) por um desenho a caneta que vai sendo
traçado: o paciente dentro de um quarto-caixa, com câmeras apontadas para ele de todos os lados."""
import numpy as np, cv2, subprocess, math
W, H, FPS = 1080, 1920, 30
SRC, OUT = 'v49.mp4', 'v50.mp4'
T0, T1, TE = 92.75, 95.6, 98.05          # começa a desenhar, termina, fim da cena (fusão para a Itália)
X0, X1, Y0, Y1 = 60, 1040, 585, 905     # área da frase na ficha
def grab(t):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
BLANK = grab(92.7)[Y0:Y1, X0:X1].copy()
INK = (48, 38, 42)
rng = np.random.default_rng(4)
def wob(pts, amp=2.0):
    p = np.array(pts, np.float32); return p + rng.normal(0, amp, p.shape)
def seg(a, b, n=12): return [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
def circle(c, r, n=28, a0=0, a1=2 * math.pi): return [(c[0] + r * math.cos(a0 + (a1 - a0) * k / n), c[1] + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
# coordenadas locais (dentro da área 980 x 320)
cx, cy = 490, 190
strokes = []
bx0, by0, bx1, by1 = cx - 120, cy - 105, cx + 120, cy + 125          # o quarto-caixa
strokes.append(wob(seg((bx0, by0), (bx1, by0)) + seg((bx1, by0), (bx1, by1))[1:] + seg((bx1, by1), (bx0, by1))[1:] + seg((bx0, by1), (bx0, by0))[1:]))
strokes.append(wob(circle((cx, cy - 40), 18)))                       # cabeça
strokes.append(wob(seg((cx, cy - 22), (cx, cy + 45))))               # corpo
strokes.append(wob(seg((cx - 35, cy + 5), (cx + 35, cy + 5))))       # braços
strokes.append(wob(seg((cx, cy + 45), (cx - 25, cy + 100)) + seg((cx - 25, cy + 100), (cx - 25, cy + 100))))
strokes.append(wob(seg((cx, cy + 45), (cx + 25, cy + 100))))
def camera(px, py, ang):                                              # câmera: corpo + lente apontando para o quarto
    c, s = math.cos(ang), math.sin(ang)
    R = lambda x, y: (px + x * c - y * s, py + x * s + y * c)
    body = [R(-40, -24), R(20, -24), R(20, 24), R(-40, 24), R(-40, -24)]
    lens = [R(20, -10), R(44, -20), R(44, 20), R(20, 10)]
    ray = [R(52, 0), R(110, 0)]
    return [wob(body, 1.5), wob(lens, 1.5), wob(seg(ray[0], ray[1], 6), 1.2)]
for (px, py, tx, ty) in ((150, 70, bx0, cy - 40), (830, 70, bx1, cy - 40), (150, 270, bx0, cy + 60), (830, 270, bx1, cy + 60)):
    strokes += camera(px, py, math.atan2(ty - py, tx - px))
strokes.append(wob(circle((cx, 22), 34, 30, math.pi * 0.15, math.pi * 0.85), 1.5))   # olho por cima (pálpebra)
strokes.append(wob(circle((cx, 70), 34, 30, -math.pi * 0.85, -math.pi * 0.15), 1.5))
strokes.append(wob(circle((cx, 46), 9), 1.0))
LENS = [sum(np.linalg.norm(np.diff(s, axis=0), axis=1)) for s in strokes]; TOT = sum(LENS)
def draw(frac):
    img = BLANK.copy(); budget = frac * TOT
    for s, L in zip(strokes, LENS):
        if budget <= 0: break
        if budget >= L: pts = s
        else:
            d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]); k = np.searchsorted(d, budget)
            pts = s[:max(2, k)]
        cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, INK, 5, cv2.LINE_AA, shift=2)
        budget -= L
    return img
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
FULL = draw(1.0)
SENT = grab(97.9)[Y0:Y1, X0:X1]; NXT = grab(98.7)[Y0:Y1, X0:X1]
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    if T0 <= t <= TE + 0.4:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        frac = min(1.0, (t - T0) / (T1 - T0)); frac = frac * frac * (3 - 2 * frac)
        patch = draw(frac) if frac < 1 else FULL
        if t <= TE:
            f[Y0:Y1, X0:X1] = patch
        else:                                   # na fusão: cur = a·SENT + (1−a)·N  →  cur + a·(FULL − SENT)
            cur = f[Y0:Y1, X0:X1]; d = (SENT - NXT).ravel()
            a = float(np.clip(np.dot((cur - NXT).ravel(), d) / max(np.dot(d, d), 1), 0, 1))
            f[Y0:Y1, X0:X1] = cur + a * (FULL - SENT)
        buf = np.clip(f, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
