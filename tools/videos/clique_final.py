"""Clique simulado no botão "DESCUBRA SUA PRÓXIMA HISTÓRIA" da tela final (vale para todos os vídeos).
Uso: python3 clique_final.py entrada.mp4 saida.mp4
- acha sozinho o início da tela final (fundo marrom-avermelhado) e o botão (contorno creme);
- 1,0 s depois que a tela final entra: um toque (ponto branco translúcido, como dedo no celular) chega,
  aperta o botão (encolhe 4% e preenche de creme, texto vira marrom), onda de toque se espalha, solta;
  o botão fica preenchido até o fim;
- som do clique: um único "tique" curto (sempre o mesmo em todos os vídeos), misturado no áudio original.
Só os quadros da tela final são alterados; o resto do vídeo é copiado quadro a quadro."""
import sys, subprocess, json, numpy as np, cv2, soundfile as sf

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', SRC], capture_output=True, text=True).stdout)
DUR = float(info['format']['duration'])

def grab(t0, dur):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t0), '-i', SRC, '-t', str(dur), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

# 1) início da tela final: últimos 8 s, primeiro quadro estável com o fundo marrom em (100,1000)
tail0 = max(0.0, DUR - 8.0); fr = grab(tail0, 8.0)
def marrom(px): b, g, r = [int(v) for v in px]; return r > 120 and r > 2.5 * g and b < 30
ok = [marrom(f[1000, 100]) for f in fr]
last_bad = max([i for i, o in enumerate(ok) if not o], default=-1)
T_END = tail0 + (last_bad + 1) / FPS            # fundo já cheio
ref = fr[-5].copy()

# 2) botão: pixels claros entre y=1100 e y=1600
m = (ref.astype(int).sum(axis=2) > 520); m[:1100] = 0; m[1600:] = 0
ys, xs = np.where(m); X0, Y0, X1, Y1 = xs.min(), ys.min(), xs.max(), ys.max()
R = (Y1 - Y0) // 2
pad = 60; bx0, by0, bx1, by1 = X0 - pad, Y0 - pad, X1 + pad, Y1 + pad
def pill(shrink=0):
    big = np.zeros(((by1 - by0) * 4, (bx1 - bx0) * 4), np.uint8)
    x0, y0, x1, y1 = (pad + shrink) * 4, (pad + shrink) * 4, (X1 - bx0 - shrink) * 4, (Y1 - by0 - shrink) * 4
    r = (R - shrink) * 4
    cv2.rectangle(big, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.circle(big, (x0 + r, y0 + r), r, 255, -1); cv2.circle(big, (x1 - r, y0 + r), r, 255, -1)
    return cv2.resize(big, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
crop = ref[by0:by1, bx0:bx1].astype(np.float32)
lum = crop.sum(axis=2)
# forma real do botão: contorno claro preenchido
_b = (lum > 450).astype(np.uint8) * 255
_cs, _ = cv2.findContours(_b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
_shape = np.zeros_like(_b); cv2.drawContours(_shape, [max(_cs, key=cv2.contourArea)], -1, 255, -1, cv2.LINE_AA)
PILL = cv2.GaussianBlur(_shape, (3, 3), 0).astype(np.float32) / 255
INNER = cv2.erode(_shape, np.ones((19, 19), np.uint8)).astype(np.float32) / 255
HOLE = cv2.dilate(((lum > 380) | (PILL > 0.02)).astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
TXT = np.clip((lum - 330) / 250, 0, 1) * (INNER > 0.99)      # letras (dentro do contorno)
outline = crop[(PILL > 0.9) & (INNER < 0.1) & (lum > 520)]
CREME = np.percentile(outline, 90, axis=0) if len(outline) else np.array([190, 226, 246], np.float32)
MARROM = ref[1000, 100].astype(np.float32) * 0.85
PRESS = crop * (1 - PILL[..., None]) + (CREME * (1 - TXT[..., None]) + MARROM * TXT[..., None]) * PILL[..., None]
CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
TAPX, TAPY = CX + (X1 - X0) * 0.22, CY + 6

T_TAP = T_END + 1.0
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def frame(img, t):
    u = t - T_TAP
    out = img.astype(np.float32)
    # botão: aperta (encolhe) e preenche; volta ao tamanho e fica preenchido
    fill = ease((u + 0.02) / 0.10)
    if fill > 0:
        # a tela final tem zoom lento: acha o botão neste quadro e acompanha
        mm = (img[1100:1600].astype(np.int32).sum(axis=2) > 520)
        yy_, xx_ = np.where(mm)
        cx_, cy_ = (xx_.min() + xx_.max()) / 2, 1100 + (yy_.min() + yy_.max()) / 2
        zf = (xx_.max() - xx_.min()) / (X1 - X0)
        s = zf * (1 - 0.04 * (ease(u / 0.08) - ease((u - 0.14) / 0.12)))
        layer = crop * (1 - fill) + PRESS * fill
        M = np.float32([[s, 0, cx_ - s * (CX - bx0)], [0, s, cy_ - s * (CY - by0)]])
        lay = cv2.warpAffine(layer, M, (W, H), borderMode=cv2.BORDER_CONSTANT)
        pm = cv2.warpAffine(PILL, M, (W, H))[..., None]
        hole = cv2.warpAffine(HOLE, np.float32([[zf, 0, cx_ - zf * (CX - bx0)], [0, zf, cy_ - zf * (CY - by0)]]), (W, H))
        hole = cv2.dilate(hole, np.ones((5, 5), np.uint8))
        y0_, y1_ = 1100, 1600
        sub = np.clip(out[y0_:y1_], 0, 255).astype(np.uint8)
        bg = cv2.inpaint(sub, hole[y0_:y1_], 5, cv2.INPAINT_TELEA).astype(np.float32)
        out[y0_:y1_] = bg * (1 - pm[y0_:y1_]) + lay[y0_:y1_] * pm[y0_:y1_]
    ov = np.zeros((H, W), np.float32)
    # dedo: ponto branco translúcido que chega, aperta e some
    a_in = ease((u + 0.45) / 0.35); a_out = 1 - ease((u - 0.25) / 0.35)
    if a_in > 0 and a_out > 0:
        k = ease((u + 0.45) / 0.45)
        x = TAPX + (1 - k) * 260; y = TAPY + (1 - k) * 380
        r = 46 - 10 * (ease(u / 0.08) - ease((u - 0.14) / 0.12))
        cv2.circle(ov, (int(x), int(y)), int(r), 0.42 * a_in * a_out, -1, cv2.LINE_AA)
        cv2.circle(ov, (int(x), int(y)), int(r), 0.75 * a_in * a_out, 3, cv2.LINE_AA)
    # onda do toque
    if 0 <= u <= 0.55:
        rr = 40 + 300 * ease(u / 0.55); aa = 0.55 * (1 - u / 0.55)
        cv2.circle(ov, (int(TAPX), int(TAPY)), int(rr), aa, 5, cv2.LINE_AA)
    out = out * (1 - ov[..., None]) + 255 * ov[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

# 3) áudio: tique curto no toque
sr = 48000
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SRC, '-vn', '-ac', '2', '-ar', str(sr), '/tmp/_cf_a.wav'], check=True)
a, _ = sf.read('/tmp/_cf_a.wav', dtype='float32')
n = int(0.05 * sr); tt = np.arange(n) / sr
tick = (np.sin(2 * np.pi * 1900 * tt) * 0.6 + np.random.default_rng(2).standard_normal(n) * 0.25) * np.exp(-tt * 140)
tick = np.convolve(tick, np.ones(6) / 6, 'same') * 0.35
i0 = int(T_TAP * sr)
if i0 < len(a): a[i0:i0 + n] += tick[:len(a[i0:i0 + n]), None]
sf.write('/tmp/_cf_b.wav', np.clip(a, -1, 1), sr)

# 4) vídeo: copia tudo e redesenha só a tela final
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/_cf_b.wav',
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    if t >= T_TAP - 0.5:
        buf = frame(np.frombuffer(buf, np.uint8).reshape(H, W, 3), t).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait()
print(json.dumps(dict(tela_final=round(T_END, 3), toque=round(T_TAP, 3), botao=[int(X0), int(Y0), int(X1), int(Y1)])))
