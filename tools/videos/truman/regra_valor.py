"""Vídeo 1: card "A REGRA" sem texto. Sai a frase "Só sai do quarto quando ganhar" e o "EM SORTEIOS DE REVISTA";
no lugar da frase, um cadeado dourado desenhado ("ele só sairia dali"); depois fica só o valor (¥ contando), centralizado no card."""
import numpy as np, cv2, subprocess, math
W, H, FPS = 1080, 1920, 30
SRC, OUT = 'v51.mp4', 'v52.mp4'
TA, TE, TX = 32.85, 39.5, 39.85
T_LOCK0, T_LOCK1 = 33.5, 36.25          # cadeado aparece / some quando o valor começa
SHIFT = -120                             # valor sobe para o centro do card
XL, XR = 30, 1050
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
GOLD = (60, 196, 240)
def padlock(img, cx, cy, s, a):
    if a <= 0: return img
    lay = img.copy()
    cv2.ellipse(lay, (int(cx), int(cy - 70 * s)), (int(70 * s), int(80 * s)), 0, 180, 360, GOLD, int(16 * s), cv2.LINE_AA)
    cv2.line(lay, (int(cx - 70 * s), int(cy - 70 * s)), (int(cx - 70 * s), int(cy - 20 * s)), GOLD, int(16 * s), cv2.LINE_AA)
    cv2.line(lay, (int(cx + 70 * s), int(cy - 70 * s)), (int(cx + 70 * s), int(cy - 20 * s)), GOLD, int(16 * s), cv2.LINE_AA)
    cv2.rectangle(lay, (int(cx - 115 * s), int(cy - 20 * s)), (int(cx + 115 * s), int(cy + 150 * s)), GOLD, -1, cv2.LINE_AA)
    cv2.circle(lay, (int(cx), int(cy + 50 * s)), int(20 * s), (10, 10, 12), -1, cv2.LINE_AA)
    cv2.line(lay, (int(cx), int(cy + 55 * s)), (int(cx), int(cy + 105 * s)), (10, 10, 12), int(14 * s), cv2.LINE_AA)
    return img * (1 - a) + lay * a
def process(f, t):
    f = f.copy()
    fill = f[800:801, XL:XR]                                    # cor do miolo do card, coluna a coluna
    val = f[840:1005].copy(); g = val.max(axis=2)
    vm = cv2.GaussianBlur(cv2.dilate((g > 55).astype(np.float32), np.ones((5, 5), np.uint8)), (5, 5), 0)[..., None]
    for y0, y1 in ((505, 785), (840, 1005), (1085, 1170)):     # apaga frase, valor (será reposto) e "em sorteios"
        f[y0:y1, XL:XR] = np.repeat(fill, y1 - y0, axis=0)
    # valor centralizado
    reg = f[840 + SHIFT:1005 + SHIFT]
    f[840 + SHIFT:1005 + SHIFT] = reg * (1 - vm) + val * vm
    # cadeado
    a = ease((t - T_LOCK0) / 0.3) * (1 - ease((t - T_LOCK1 + 0.25) / 0.3))
    pop = 0.85 + 0.15 * ease((t - T_LOCK0) / 0.25)
    return padlock(f, 540, 760, 1.25 * pop, a)
def grab(t):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
S = grab(39.4); PS = process(S, 39.4); N = grab(39.9)
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    if TA <= t <= TX:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        if t <= TE: out = process(f, t)
        else:                                                   # fusão: f = a·S + (1−a)·N
            k = ease((t - TE) / (TX - TE))
            out = PS * (1 - k) + N * k
            g = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2GRAY)           # legenda e marca do quadro atual
            cm = np.zeros((H, W), np.float32); cm[:150] = 1; cm[1280:1400] = g[1280:1400] > 70
            cm = cv2.GaussianBlur(cv2.dilate(cm, np.ones((7, 7), np.uint8)), (5, 5), 0)[..., None]
            out = out * (1 - cm) + f * cm
        buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
