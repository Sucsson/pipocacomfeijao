"""Vídeo 1: troca o título 'The Contestant' (redundante: a narração já diz o nome) por uma cena de entrevista de documentário:
estúdio escuro, homem sentado em silhueta contra a luz, dois rebatedores, câmera no tripé com a luz vermelha piscando;
em 'Nasubi contando' aparecem as ondas da voz ao lado dele. Etiqueta 'DIREÇÃO: CLAIR TITLEY' e legendas vêm do original."""
import numpy as np, cv2, subprocess, math
W, H, FPS = 1080, 1920, 30
SRC, OUT = 'v48.mp4', 'v49.mp4'
TA, TB = 73.8, 80.05
T_FALA = 77.9
BG = cv2.imread('bg_v2card.png').astype(np.float32)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def glow(img, cx, cy, rx, ry, col, a):
    m = np.zeros(img.shape[:2], np.float32); cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), max(rx, ry) / 2.5)[..., None]; img += m * np.array(col, np.float32) * a
# cena estática (2x maior para a aproximação lenta)
S = 1.25; SW, SH = int(W * S), int(H * S)
def base():
    s = cv2.resize(BG, (SW, SH))
    cx, fy = SW // 2, int(SH * 0.62)
    # chão
    s[fy:] = s[fy:] * 0.6 + np.array([14, 18, 26], np.float32) * 0.4
    cv2.line(s, (0, fy), (SW, fy), (30, 40, 55), 2, cv2.LINE_AA)
    glow(s, cx, fy - 260, 420, 520, (40, 70, 120), 0.6)              # luz atrás do entrevistado
    # rebatedores (softbox) nos cantos
    for sx, d in ((int(SW * 0.13), 1), (int(SW * 0.87), -1)):
        cv2.line(s, (sx, fy + 40), (sx, fy - 330), (60, 60, 64), 6, cv2.LINE_AA)
        for k in (-1, 1): cv2.line(s, (sx, fy + 40), (sx + k * 70, fy + 110), (60, 60, 64), 5, cv2.LINE_AA)
        box = np.array([[sx - 110, fy - 620], [sx + 110, fy - 650], [sx + 110, fy - 380], [sx - 110, fy - 350]], np.int32)
        cv2.fillConvexPoly(s, box, (150, 205, 235)); cv2.polylines(s, [box], True, (40, 40, 44), 8, cv2.LINE_AA)
        glow(s, sx + d * 160, fy - 500, 260, 300, (90, 140, 190), 0.6)
    # cadeira e homem sentado em silhueta (de frente, contra a luz)
    ch = (12, 9, 10)
    cv2.rectangle(s, (cx - 150, fy - 150), (cx + 150, fy - 110), ch, -1)                 # assento
    cv2.rectangle(s, (cx - 140, fy - 420), (cx - 110, fy - 110), ch, -1); cv2.rectangle(s, (cx + 110, fy - 420), (cx + 140, fy - 110), ch, -1)
    for lx in (cx - 130, cx + 130): cv2.line(s, (lx, fy - 110), (lx - np.sign(lx - cx) * -10, fy + 30), ch, 14, cv2.LINE_AA)
    body = np.array([[cx - 120, fy - 140], [cx - 130, fy - 430], [cx - 60, fy - 500], [cx + 60, fy - 500], [cx + 130, fy - 430], [cx + 120, fy - 140]], np.int32)
    cv2.fillConvexPoly(s, body, ch)
    cv2.rectangle(s, (cx - 40, fy - 540), (cx + 40, fy - 490), ch, -1)                  # pescoço
    cv2.ellipse(s, (cx, fy - 610), (78, 98), 0, 0, 360, ch, -1, cv2.LINE_AA)            # cabeça
    for k in (-1, 1):                                                                   # pernas
        cv2.line(s, (cx + k * 60, fy - 140), (cx + k * 150, fy - 120), ch, 60, cv2.LINE_AA)
        cv2.line(s, (cx + k * 150, fy - 120), (cx + k * 160, fy + 60), ch, 50, cv2.LINE_AA)
    # luz de recorte (rim) na cabeça e ombros
    cv2.ellipse(s, (cx, fy - 610), (78, 98), 0, 200, 340, (120, 200, 250), 5, cv2.LINE_AA)
    cv2.line(s, (cx - 128, fy - 430), (cx - 60, fy - 498), (90, 160, 220), 4, cv2.LINE_AA)
    cv2.line(s, (cx + 128, fy - 430), (cx + 60, fy - 498), (90, 160, 220), 4, cv2.LINE_AA)
    # câmera no tripé, em primeiro plano à esquerda
    tx, ty = int(SW * 0.24), int(SH * 0.80)
    for k in (-1, 0, 1): cv2.line(s, (tx, ty), (tx + k * 120, SH), (8, 8, 9), 14, cv2.LINE_AA)
    cv2.rectangle(s, (tx - 150, ty - 170), (tx + 120, ty - 10), (10, 10, 11), -1)
    cv2.rectangle(s, (tx + 120, ty - 140), (tx + 230, ty - 40), (10, 10, 11), -1)
    cv2.circle(s, (tx + 240, ty - 90), 58, (14, 14, 16), -1, cv2.LINE_AA); cv2.circle(s, (tx + 240, ty - 90), 58, (60, 60, 66), 4, cv2.LINE_AA)
    cv2.rectangle(s, (tx - 150, ty - 170), (tx + 120, ty - 10), (50, 50, 56), 3)
    return s, (tx - 110, ty - 140)
BASE, REC = base()
CX, FY = SW // 2, int(SH * 0.62)
def frame(t):
    s = BASE.copy()
    if int(t * 2) % 2 == 0: cv2.circle(s, REC, 14, (40, 40, 230), -1, cv2.LINE_AA); glow(s, REC[0], REC[1], 30, 30, (30, 30, 200), 0.8)
    # ondas da voz quando "Nasubi contando"
    a = ease((t - T_FALA) / 0.3)
    if a > 0:
        for side in (-1, 1):
            for j in range(5):
                h = 30 + 110 * abs(math.sin(t * (7 + j * 1.7) + j))
                x = CX + side * (170 + j * 34)
                cv2.line(s, (int(x), int(FY - 610 - h / 2)), (int(x), int(FY - 610 + h / 2)), tuple(float(c) * a for c in (60, 196, 240)), 12, cv2.LINE_AA)
    z = 1.0 + 0.10 * ease((t - TA) / (TB - TA))     # aproximação lenta
    M = np.float32([[z / S, 0, W / 2 - z / S * CX], [0, z / S, H * 0.42 - z / S * (FY - 450)]])
    return cv2.warpAffine(s, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
def grab(t):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
PREV, NEXT = grab(73.77), grab(80.06)
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    if TA <= t <= TB:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        out = frame(t)
        g = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2GRAY)
        tm = np.zeros((H, W), np.float32); tm[:150] = 1                     # marca
        hsv = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2HSV)                 # etiqueta DIREÇÃO (pílula amarela)
        yl = ((hsv[..., 0] > 15) & (hsv[..., 0] < 35) & (hsv[..., 1] > 120) & (hsv[..., 2] > 150)).astype(np.uint8)[150:330] * 255
        cs, _ = cv2.findContours(cv2.morphologyEx(yl, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        pl = np.zeros_like(yl)
        for c in cs:
            if cv2.contourArea(c) > 2000: cv2.drawContours(pl, [cv2.convexHull(c)], -1, 255, -1)
        tm[150:330] = pl / 255
        tm[1280:1460] = g[1280:1460] > 70                                   # legenda
        tm = cv2.GaussianBlur(cv2.dilate(tm, np.ones((7, 7), np.uint8)), (5, 5), 0)[..., None]
        out = out * (1 - tm) + f * tm
        if t < TA + 0.3:  k = (t - TA) / 0.3; out = PREV * (1 - k) + out * k        # entra a partir da plateia
        if t > TB - 0.35: k = (TB - t) / 0.35; out = NEXT * (1 - k) + out * k       # sai para a linha do tempo
        buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
