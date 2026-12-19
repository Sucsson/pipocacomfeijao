"""Vídeo 1: tira do quadro o corpo nu do Nasubi para o Instagram não ler como nudez (e não limitar o alcance).
- 'tiraram a roupa dele' (29,8–32,6): recorte fechado, do peito para cima;
- 'preenchendo cartões de sorteio' (49,1–53,2): recorte na mesa com os cartões, o globo e a TV (ele fica fora do quadro);
- '15 meses' (56,35–57,95): a estrelinha sem roupa vira um calendário de mesa virando 15 meses (jan/1998 → abr/1999);
- 'bateu a meta' (58,0–61,2): recorte sem a parte de baixo (sai a berinjela da censura original).
Marca, etiquetas e legendas continuam as do original; fusões nas pontas."""
import numpy as np, cv2, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
SRC, OUT = 'v52.mp4', 'v53.mp4'
FA = (0, 245, 1080, 1190)                                  # área da imagem na tela (x0, y0, x1, y1)
CROPS = [(29.8, 32.6, (40, 290, 440, 642)),
         (58.0, 61.2, (100, 245, 960, 1000))]
CAL = (56.35, 57.95)
CARDS = (49.1, 53.2)
BG = cv2.imread('bg_v2card.png').astype(np.float32)
FD = '/home/claude/pipocacomfeijao/public/fonts/'
FB = ImageFont.truetype(FD + 'barlow-condensed-latin-800-normal.woff2', 210)
FS = ImageFont.truetype(FD + 'barlow-condensed-latin-700-normal.woff2', 90)
MESES = ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ']
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def crop_frame(f, win):
    x0, y0, x1, y1 = win; fx0, fy0, fx1, fy1 = FA
    out = f.copy()
    out[fy0:fy1, fx0:fx1] = cv2.resize(f[y0:y1, x0:x1], (fx1 - fx0, fy1 - fy0), interpolation=cv2.INTER_CUBIC)
    return out
def calendar(t):
    u = (t - CAL[0]) / (CAL[1] - CAL[0] - 0.25)
    k = min(15, int(16 * ease(min(1, max(0, u)))))           # jan/1998 → abr/1999: 15 meses passados
    m = k; y = 1998 + m // 12; mes = MESES[m % 12]
    img = Image.fromarray(np.clip(BG, 0, 255).astype(np.uint8)[:, :, ::-1]).convert('RGB'); d = ImageDraw.Draw(img)
    cx, cy, w, h = 540, 720, 720, 760
    d.rounded_rectangle((cx - w // 2 + 14, cy - h // 2 + 18, cx + w // 2 + 14, cy + h // 2 + 18), 28, fill=(10, 6, 6))          # sombra
    d.rounded_rectangle((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), 28, fill=(243, 234, 214))
    d.rounded_rectangle((cx - w // 2, cy - h // 2, cx + w // 2, cy - h // 2 + 150), 28, fill=(200, 40, 44))
    d.rectangle((cx - w // 2, cy - h // 2 + 120, cx + w // 2, cy - h // 2 + 150), fill=(200, 40, 44))
    for rx in (cx - 150, cx + 150):                                     # argolas
        d.rounded_rectangle((rx - 14, cy - h // 2 - 40, rx + 14, cy - h // 2 + 30), 10, fill=(60, 56, 54))
    tw = d.textlength(mes, font=FB); d.text((cx - tw / 2, cy - h // 2 + 165), mes, font=FB, fill=(30, 22, 20))
    ys = str(y); tw = d.textlength(ys, font=FS); d.text((cx - tw / 2, cy - h // 2 + 410), ys, font=FS, fill=(120, 100, 90))
    # risquinhos de contagem dos meses que já passaram
    for i in range(k):
        gx = cx - 290 + i * 41; gy = cy + h // 2 - 80
        d.line((gx, gy - 28, gx, gy + 28), fill=(200, 40, 44), width=8)
    arr = np.array(img)[:, :, ::-1].astype(np.float32)
    # página virando (faixa clara passando de cima para baixo a cada troca)
    frac = (15 * ease(min(1, max(0, u)))) % 1
    if 0 < u < 1 and frac < 0.5:
        yy = int(cy - h // 2 + 150 + (h - 150) * frac * 2)
        arr[yy:yy + 14, cx - w // 2:cx + w // 2] *= 0.75
    return arr
def postcard(img, cx, cy, ang, fill, seed):
    """cartão-postal de sorteio: selo, linhas de endereço e rabiscos de caneta preenchendo"""
    w, h = 520, 340
    c = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((26, 30, w + 26, h + 30), 14, fill=(0, 0, 0, 110))
    d.rounded_rectangle((20, 20, w + 20, h + 20), 14, fill=(246, 238, 220, 255), outline=(200, 186, 160, 255), width=3)
    d.rectangle((w - 110, 44, w - 6, 160), outline=(200, 40, 44, 255), width=5)               # selo
    d.rectangle((w - 96, 58, w - 20, 146), fill=(200, 40, 44, 255))
    d.line((w // 2 + 10, 50, w // 2 + 10, h - 10), fill=(190, 175, 150, 255), width=3)        # divisória
    for k in range(4): d.line((w // 2 + 40, 190 + k * 42, w - 20, 190 + k * 42), fill=(190, 175, 150, 255), width=3)
    r = np.random.default_rng(seed)
    n = int(fill * 7)
    for k in range(n):                                                                          # rabiscos de caneta (escrita)
        y = 70 + k * 38; x0 = 46; L = r.uniform(140, 230)
        pts = [(x0 + j * 6, y + 6 * math.sin(j * 1.3 + seed) + r.uniform(-2, 2)) for j in range(int(L / 6))]
        d.line(pts, fill=(40, 60, 140, 255), width=5, joint='curve')
    c = c.rotate(ang, resample=Image.BICUBIC, expand=True)
    c = c.resize((int(c.width * 1.45), int(c.height * 1.45)), Image.LANCZOS)
    img.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
def cards(t):
    u = min(1.0, max(0.0, (t - CARDS[0]) / (CARDS[1] - CARDS[0])))
    img = Image.fromarray(np.clip(BG, 0, 255).astype(np.uint8)[:, :, ::-1]).convert('RGBA')
    nmax = 9
    n = min(nmax, int(1 + u * nmax * 1.1))
    for k in range(n):                                                     # pilha crescendo: cada cartão chega já preenchido
        r = np.random.default_rng(k)
        cx = 540 + r.uniform(-90, 90); cy = 760 + r.uniform(-120, 120); ang = r.uniform(-18, 18)
        arrive = min(1, (u * nmax * 1.1 - k) / 0.6)
        if k == n - 1:
            cy = cy - (1 - ease(arrive)) * 500; fill = ease(arrive)
        else: fill = 1
        postcard(img, cx, cy, ang, fill, k)
    # caneta escrevendo no cartão de cima
    k = n - 1; r = np.random.default_rng(k)
    px = 540 + r.uniform(-90, 90) - 200 + 220 * ((u * nmax * 1.1) % 1); py = 760 + r.uniform(-120, 120) + 30
    d = ImageDraw.Draw(img)
    d.line((px, py, px + 210, py - 300), fill=(25, 25, 30, 255), width=34)
    d.line((px, py, px + 18, py - 26), fill=(200, 200, 205, 255), width=12)
    return np.array(img.convert('RGB'))[:, :, ::-1].astype(np.float32)
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
def keep_overlay(out, f, label=True):
    out[:150] = f[:150]
    if label: out[150:FA[1]] = f[150:FA[1]]                      # etiqueta (DIA 1 DO DESAFIO, O PLACAR...)
    g = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2GRAY)
    cm = np.zeros((H, W), np.float32); cm[1260:1420] = g[1260:1420] > 70
    cm = cv2.GaussianBlur(cv2.dilate(cm, np.ones((7, 7), np.uint8)), (5, 5), 0)[..., None]
    return out * (1 - cm) + f * cm
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    f = None
    for a, b, win in CROPS:
        if a - 0.2 <= t <= b + 0.2:
            f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
            out = crop_frame(f, win)
            k = min(1.0, (t - (a - 0.2)) / 0.2, ((b + 0.2) - t) / 0.2)
            out = f * (1 - k) + out * k
            buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    if CARDS[0] - 0.05 <= t <= CARDS[1] + 0.05:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        out = keep_overlay(cards(t), f, label=False)
        k = min(1.0, (t - (CARDS[0] - 0.05)) / 0.25, ((CARDS[1] + 0.05) - t) / 0.25)
        out = f * (1 - k) + out * k
        buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    if CAL[0] - 0.15 <= t <= CAL[1] + 0.1:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        out = keep_overlay(calendar(t), f, label=False)
        k = min(1.0, (t - (CAL[0] - 0.15)) / 0.15, ((CAL[1] + 0.1) - t) / 0.15)
        out = f * (1 - k) + out * k
        buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
