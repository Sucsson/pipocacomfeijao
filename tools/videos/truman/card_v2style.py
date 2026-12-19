"""Vídeo 1: refaz a cena do card no padrão do vídeo 2 (mesmo enquadramento, mesmo fundo).
Card escuro com a largura e a posição do card do vídeo 2 (x≈95–985, topo y≈175), fundo da cena do card do vídeo 2,
o mesmo movimento do vídeo 1 (entrada girando, zoom in & out mais contido), LINK NA BIO logo abaixo do card
e a legenda descida para a altura do vídeo 2. Fusões de entrada e saída preservadas."""
import numpy as np, cv2, subprocess
W, H, FPS = 1080, 1920, 30
SRC, OUT = 'base.mp4', 'v44a.mp4'
seg0 = 111.6
A = np.load('seg.npy', mmap_mode='r')            # quadros do v41 (card claro) 111,6–118,2 s, para ler o movimento original
BG2 = cv2.imread('bg_v2card.png').astype(np.float32)
CW, CX0, CY0 = 890, 95, 175                       # card como no vídeo 2
d = cv2.imread('card/s384.png', cv2.IMREAD_UNCHANGED); ys, xs = np.where(d[:, :, 3] > 10); d = d[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
CH = int(round(CW * d.shape[0] / d.shape[1]))
D = cv2.resize(d, (CW, CH), interpolation=cv2.INTER_AREA).astype(np.float32)
DC, DA = D[:, :, :3], D[:, :, 3] / 255
NCX, NCY = CX0 + CW / 2, CY0 + CH / 2
OCX, OCY, OW = 539.5, 661.5, 720.0               # card claro do v1 em repouso
T0, T1 = 112.15, 118.15
# fundo liso original da cena do card no v1 (para separar legenda e LINK NA BIO)
r = np.ascontiguousarray(A[int((117.3 - seg0) * 30)]).copy(); m = np.zeros((H, W), np.uint8); m[222:1102, 150:930] = 255; m[1090:1240, 150:930] = 255; m[1260:1410] = 255
BG1 = cv2.inpaint(cv2.resize(r, (W // 4, H // 4)), cv2.resize(m, (W // 4, H // 4)), 8, cv2.INPAINT_TELEA)
BG1 = cv2.GaussianBlur(cv2.resize(BG1, (W, H), interpolation=cv2.INTER_CUBIC), (31, 31), 0).astype(np.float32)
CAPF = np.ascontiguousarray(A[int((112.53 - seg0) * 30)]).astype(np.float32)   # legenda limpa da entrada
S_STEADY = np.ascontiguousarray(A[int((117.3 - seg0) * 30)]).astype(np.float32)
CAP_Y0, CAP_Y1, CAP_SHIFT = 1260, 1410, 1640 - 1330       # legenda vai para a altura do vídeo 2
PIL_Y0, PIL_Y1 = 1090, 1215
def light_quad(t):
    i = int(round((t - seg0) * 30)); i = min(max(i, 0), len(A) - 1)
    g = cv2.cvtColor(np.ascontiguousarray(A[i]), cv2.COLOR_BGR2GRAY)
    thr = 150 if t >= 112.4 else 70
    mm = (g > thr).astype(np.uint8) * 255
    if t < 112.65: mm[1250:1700] = 0
    mm = cv2.morphologyEx(mm, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    cs, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs: return None
    c = max(cs, key=cv2.contourArea)
    if cv2.contourArea(c) < 40000: return None
    (cx, cy), (w, h), ang = cv2.minAreaRect(c)
    if w < h: w, h = h, w; ang += 90          # w = lado maior? card é mais alto que largo
    # normaliza: largura do card = lado menor (720 em repouso)
    wid = min(w, h); hei = max(w, h)
    while ang > 45: ang -= 90
    while ang < -45: ang += 90
    if t < 112.65:                             # topo truncado na entrada: centro corrigido pela altura esperada
        exp_h = wid * 822 / 720
        if hei < exp_h * 0.98:
            cy = cy + (exp_h - hei) / 2 * np.cos(np.radians(ang)); hei = exp_h
    return cx, cy, wid, ang
def render_card(fr_bg, cx, cy, wid, ang, alpha):
    rel = wid / OW
    s = (CW * (1 + (rel - 1) * 0.45)) / CW      # zoom mais contido (o card agora é maior)
    ncx = NCX + (cx - OCX) * 1.0
    ncy = NCY + (cy - OCY) * 1.236
    M = cv2.getRotationMatrix2D((CW / 2, CH / 2), -ang, s)
    M[0, 2] += ncx - CW / 2; M[1, 2] += ncy - CH / 2
    col = cv2.warpAffine(DC, M, (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpAffine(DA, M, (W, H), flags=cv2.INTER_LINEAR)[..., None] * alpha
    return fr_bg * (1 - al) + col * al
def overlay_mask(f, y0, y1, ref_bg, thr=16):
    mk = np.zeros((H, W), np.float32)
    mk[y0:y1] = (np.abs(f[y0:y1] - ref_bg[y0:y1]).max(axis=2) > thr)
    mk = cv2.dilate(mk, np.ones((5, 5), np.uint8)); return cv2.GaussianBlur(mk, (5, 5), 0)[..., None]
def card_alpha(t):
    if t < 112.4: return float(np.clip((t - 112.17) / 0.25, 0, 1))
    return 1.0
def scene(t, orig):
    """quadro completo da cena do card no padrão do vídeo 2"""
    q = light_quad(t)
    out = BG2.copy()
    if q is not None:
        out = render_card(out, *q, card_alpha(t))
    src = orig.astype(np.float32)
    # cabeçalho
    out[:150] = src[:150]
    # LINK NA BIO: do quadro original, descido para baixo do card novo
    if t > 113.0:
        hsv = cv2.cvtColor(np.clip(src, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
        red = ((hsv[..., 1] > 110) & (hsv[..., 2] > 70) & ((hsv[..., 0] < 12) | (hsv[..., 0] > 168))).astype(np.uint8) * 255
        red[:PIL_Y0] = 0; red[PIL_Y1:] = 0
        cs, _ = cv2.findContours(cv2.morphologyEx(red, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        pmk = np.zeros((H, W), np.uint8)
        for c in cs:
            if cv2.contourArea(c) > 3000: cv2.drawContours(pmk, [cv2.convexHull(c)], -1, 255, -1)
        pm = cv2.GaussianBlur(cv2.dilate(pmk, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (5, 5), 0)[..., None]
        sh = (CY0 + CH + 28) - 1101
        out = out * (1 - np.roll(pm, sh, 0)) + np.roll(src, sh, 0) * np.roll(pm, sh, 0)
    # legenda: limpa da entrada quando o card a cobria; descida para a altura do vídeo 2
    capsrc = CAPF if t < 112.5 else src
    cm = overlay_mask(capsrc, CAP_Y0, CAP_Y1, BG1, 16)
    out = out * (1 - np.roll(cm, CAP_SHIFT, 0)) + np.roll(capsrc, CAP_SHIFT, 0) * np.roll(cm, CAP_SHIFT, 0)
    return out
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
R_STEADY = None; S43 = None
_raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '118.4', '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
N43 = np.frombuffer(_raw, np.uint8).reshape(H, W, 3).astype(np.float32)
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    if 111.9 <= t <= T1:
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        orig_v41 = np.ascontiguousarray(A[min(len(A) - 1, int(round((t - seg0) * 30)))]).astype(np.float32)
        if t < 112.15:                               # fusão de entrada: fundo do v1 → fundo do vídeo 2
            k = (t - 111.9) / 0.25
            out = fr + (BG2 - BG1) * k * np.clip(1 - np.abs(fr - BG1).max(axis=2, keepdims=True) / 30, 0, 1)
        elif t <= 117.45:
            out = scene(t, orig_v41)
            if t >= 117.3 and R_STEADY is None: R_STEADY = out.copy(); S43 = S_STEADY
        else:                                        # fusão de saída: orig = a·S + (1−a)·N  →  out = orig + a·(R − S)
            Sv, Nv = S43, N43
            rows = slice(560, 1250)                       # região do card, longe do texto da pergunta
            dS = (Sv[rows] - Nv[rows]).ravel(); a_ = float(np.clip(np.dot((fr[rows] - Nv[rows]).ravel(), dS) / max(np.dot(dS, dS), 1), 0, 1))
            out = fr + a_ * (R_STEADY - S43)
        buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
