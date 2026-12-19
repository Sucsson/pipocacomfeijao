"""Vídeo 1: revelação da plateia mais clara. O quarto vira cenário num palco iluminado; a câmera recua e a plateia
(fileiras de cabeças e ombros com luz de recorte do palco) sobe na frente, bem visível, em "estava a plateia".
O vídeo do quarto continua tocando dentro da moldura; cabeçalho, etiqueta e legendas vêm do original."""
import numpy as np, cv2, subprocess, math
W, H, FPS = 1080, 1920, 30
SRC, OUT = 'v46.mp4', 'v47.mp4'
SEG0 = 67.5
A = np.load('pl.npy', mmap_mode='r')
TA, TB = 70.2, 73.85
T_OUTRO, T_PLAT = 71.35, 72.2
rng = np.random.default_rng(11)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

# ---------- palco (desenhado uma vez, maior que a tela para o recuo da câmera) ----------
SW, SH = 1400, 2500
def stage():
    s = np.zeros((SH, SW, 3), np.float32)
    yy = np.arange(SH, dtype=np.float32)[:, None]
    s[:] = (np.array([22, 14, 30]) * (1 - yy / SH) + np.array([10, 6, 10]) * (yy / SH))[:, None, :]  # parede vinho escura
    floor_y = 1500
    for y in range(floor_y, SH):                                   # piso de madeira em perspectiva
        k = (y - floor_y) / (SH - floor_y)
        s[y] = np.array([30, 52, 82]) * (0.55 + 0.45 * k)
    for i in range(-20, 21):
        cv2.line(s, (SW // 2 + i * 30, floor_y), (SW // 2 + i * 140, SH), (18, 32, 52), 2, cv2.LINE_AA)
    cv2.rectangle(s, (0, floor_y - 10), (SW, floor_y + 6), (40, 70, 110), -1)  # borda do palco
    # cortinas laterais vermelhas
    for side in (0, 1):
        x0 = 0 if side == 0 else SW - 230
        for k in range(9):
            xx = x0 + k * 26
            cv2.rectangle(s, (xx, 0), (xx + 26, floor_y), (24, 20, 120 + 30 * (k % 2)), -1)
        cv2.rectangle(s, (x0, 0), (x0 + 230, 90), (20, 16, 110), -1)
    return s
STAGE = stage()
SET = (300, 640, 800, 580)   # x, y, w, h da moldura no palco (coordenadas do palco)

# ---------- plateia (camadas, da fileira do fundo para a da frente) ----------
def row_layer(y_base, scale, n, seed):
    L = np.zeros((SH, SW, 4), np.float32)
    r = np.random.default_rng(seed)
    xs = np.linspace(-60, SW + 60, n) + r.uniform(-12, 12, n)
    for x in xs:
        hw = 44 * scale * r.uniform(0.9, 1.1); hh = 56 * scale * r.uniform(0.92, 1.08)
        hy = y_base - 70 * scale
        # ombros
        cv2.ellipse(L, (int(x), int(y_base + 40 * scale)), (int(120 * scale), int(80 * scale)), 0, 180, 360, (10, 7, 8, 1), -1, cv2.LINE_AA)
        cv2.rectangle(L, (int(x - 120 * scale), int(y_base + 40 * scale)), (int(x + 120 * scale), SH), (10, 7, 8, 1), -1)
        # cabeça
        cv2.ellipse(L, (int(x), int(hy)), (int(hw), int(hh)), 0, 0, 360, (12, 8, 9, 1), -1, cv2.LINE_AA)
        # luz de recorte do palco (borda de cima da cabeça e dos ombros)
        cv2.ellipse(L, (int(x), int(hy)), (int(hw), int(hh)), 0, 200, 340, (110, 190, 250, 1), max(2, int(4 * scale)), cv2.LINE_AA)
        cv2.ellipse(L, (int(x), int(y_base + 40 * scale)), (int(120 * scale), int(80 * scale)), 0, 210, 330, (70, 130, 200, 1), max(2, int(3 * scale)), cv2.LINE_AA)
    return L
ROWS = [(row_layer(1640, 0.75, 13, 1), 0.0), (row_layer(1830, 0.95, 10, 2), 0.12), (row_layer(2060, 1.2, 8, 3), 0.24), (row_layer(2330, 1.5, 6, 4), 0.36)]

def spot(img, cx, top, bot, w0, w1, col, a):
    m = np.zeros(img.shape[:2], np.float32)
    pts = np.array([[cx - w0, top], [cx + w0, top], [cx + w1, bot], [cx - w1, bot]], np.int32)
    cv2.fillConvexPoly(m, pts, 1.0)
    m = cv2.GaussianBlur(m, (0, 0), 25)[..., None]
    img += m * np.array(col, np.float32) * a

def compose(t, room):
    s = STAGE.copy()
    # fachos de luz sobre o cenário
    fl = 0.85 + 0.15 * math.sin(t * 7.0)
    for cx in (480, 920):
        spot(s, cx, 0, 1500, 20, 200, (70, 150, 220), 0.28 * fl)
    # cenário: moldura de madeira com o vídeo do quarto
    x, y, w, h = SET
    cv2.rectangle(s, (x - 34, y - 34), (x + w + 34, y + h + 34), (40, 110, 165), -1)
    cv2.rectangle(s, (x - 34, y - 34), (x + w + 34, y + h + 34), (25, 70, 110), 6)
    s[y:y + h, x:x + w] = cv2.resize(room, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    # câmera: começa perto do cenário e recua em "e do outro lado"
    k = ease((t - T_OUTRO) / 0.9)
    sc = 1.1 - 0.15 * k            # zoom
    cy = 1072 + 200 * k              # centro vertical olhado no palco
    # plateia sobe, fileira por fileira (a da frente por último) e balança de leve
    for L, delay in ROWS:
        u = ease((t - T_OUTRO - 0.15 - delay) / 0.6)
        dy = int((1 - u) * 600 + 6 * math.sin(t * 3 + delay * 20))
        if u <= 0: continue
        Ls = np.roll(L, dy, axis=0)
        if dy > 0: Ls[:dy] = 0
        al = Ls[..., 3:4]
        s = s * (1 - al) + Ls[..., :3] * al
    # varredura de luz sobre a plateia em "plateia"
    sw = (t - T_PLAT) / 0.8
    if 0 < sw < 1:
        spot(s, int(-200 + sw * (SW + 400)), 1300, SH, 120, 260, (80, 140, 200), 0.6 * math.sin(math.pi * sw))
    M = np.float32([[sc, 0, W / 2 - sc * SW / 2], [0, sc, H * 0.46 - sc * cy]])
    return cv2.warpAffine(s, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def room_from(orig):
    hsv = cv2.cvtColor(orig, cv2.COLOR_BGR2HSV)
    wood = ((hsv[..., 0] > 10) & (hsv[..., 0] < 30) & (hsv[..., 1] > 60) & (hsv[..., 2] > 90)).astype(np.uint8) * 255
    wood[:250] = 0; wood[1250:] = 0
    cs, _ = cv2.findContours(cv2.morphologyEx(wood, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs: return None
    x, y, w, h = cv2.boundingRect(max(cs, key=cv2.contourArea))
    wm = wood[y:y + h, x:x + w] > 0
    cols = np.where(wm.mean(0) < 0.25)[0]; rows = np.where(wm.mean(1) < 0.25)[0]   # miolo = onde quase não há madeira
    if len(cols) < 20 or len(rows) < 20: return None
    x0, x1, y0, y1 = x + cols.min(), x + cols.max(), y + rows.min(), y + rows.max()
    r = orig[y0:y1, x0:x1]
    hv = cv2.cvtColor(r, cv2.COLOR_BGR2HSV)
    wd = (hv[..., 0] >= 5) & (hv[..., 0] <= 35) & (hv[..., 1] > 45) & (hv[..., 2] > 45)   # madeira, inclusive o chanfro mais escuro
    t0, t1, l0, l1 = 0, r.shape[0], 0, r.shape[1]
    for _ in range(80):
        ch = False
        if wd[t0, l0:l1].mean() > 0.2: t0 += 1; ch = True
        if wd[t1 - 1, l0:l1].mean() > 0.2: t1 -= 1; ch = True
        if wd[t0:t1, l0].mean() > 0.2: l0 += 1; ch = True
        if wd[t0:t1, l1 - 1].mean() > 0.2: l1 -= 1; ch = True
        if not ch: break
    b = 5
    return r[t0 + b:t1 - b, l0 + b:l1 - b]

dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
last_room = None; i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    if TA <= t <= TB:
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        r = room_from(fr)
        if r is not None and r.size > 1000 and t < 73.75: last_room = r
        out = compose(t, last_room if last_room is not None else fr[300:1000, 100:980])
        f = fr.astype(np.float32)
        out[:300] = f[:300]                                       # marca e etiqueta do original
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)                  # legenda do original
        cm = np.zeros((H, W), np.float32); cm[1260:1400] = (g[1260:1400] > 70)
        cm = cv2.GaussianBlur(cv2.dilate(cm, np.ones((9, 9), np.uint8)), (5, 5), 0)[..., None]
        out = out * (1 - cm) + f * cm
        k = min(1.0, (t - TA) / 0.25, (TB - t) / 0.25)
        out = f * (1 - k) + out * k
        buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
