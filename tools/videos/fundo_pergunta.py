"""Fundo de cinema desfocado na cena da pergunta final (vale para todos os vídeos).
Uso: python3 fundo_pergunta.py entrada.mp4 saida.mp4 T_INICIO T_FIM T_CINEMA
- T_INICIO/T_FIM: trecho da pergunta (o script só mexe onde o fundo liso escuro aparece; fusões de entrada e saída seguem sozinhas);
- T_CINEMA: um quadro da abertura no cinema sem título (tela vazia), que vira o fundo, desfocado e escurecido.
Método: estima o fundo liso original da cena, separa o que está por cima (pergunta, botões, legendas, quadros de vídeo)
e troca só o fundo pelo cinema desfocado."""
import sys, subprocess, numpy as np, cv2

SRC, OUT = sys.argv[1], sys.argv[2]
TA, TB, TC = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
W, H, FPS = 1080, 1920, 30

def grab(t):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()

# cinema desfocado: tira cabeçalho, moldura e @ do quadro da abertura, desfoca e escurece
cin = grab(TC)
m = np.zeros((H, W), np.uint8); m[:150] = 255; m[-170:] = 255; m[:, :22] = 255; m[:, -22:] = 255
cin = cv2.inpaint(cin, m, 9, cv2.INPAINT_TELEA)
cin = cv2.GaussianBlur(cin, (0, 0), 16).astype(np.float32)
yy = np.arange(H, dtype=np.float32)[:, None, None]
CIN = cin * 0.55 * (0.75 + 0.25 * np.clip((yy - 200) / 400, 0, 1))   # um pouco mais escuro no topo (pergunta legível)

# fundo liso original: primeiro quadro estável da cena, sem o que está por cima
b0 = grab(TA + 0.35)
lum = cv2.cvtColor(b0, cv2.COLOR_BGR2GRAY)
mk = cv2.dilate((lum > 45).astype(np.uint8) * 255, np.ones((25, 25), np.uint8))
BG = cv2.inpaint(cv2.resize(b0, (W // 4, H // 4)), cv2.resize(mk, (W // 4, H // 4)), 6, cv2.INPAINT_TELEA)
BG = cv2.GaussianBlur(cv2.resize(BG, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 12).astype(np.float32)
# amostras de canto para saber se o fundo liso está na tela (entra/sai com as fusões)
PTS = [(y, x) for y in (230, 600, 1000, 1500, 1750) for x in (25, 60, W - 60, W - 25)]

def frame(fr):
    f = fr.astype(np.float32)
    on = np.mean([np.abs(f[y, x] - BG[y, x]).max() < 10 for y, x in PTS])
    if on < 0.4: return fr
    k = min(1.0, (on - 0.4) / 0.4)
    d = np.abs(f - BG).max(axis=2)
    a = np.clip((d - 7) / 22, 0, 1)
    # preenche componentes grandes (botões, quadros de vídeo): o miolo escuro deles também é "por cima"
    b = (a > 0.5).astype(np.uint8) * 255
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    cs, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    fill = np.zeros((H, W), np.uint8)
    for c in cs:
        x, y, w, h = cv2.boundingRect(c)
        if w * h > 25000 and w > 120 and h > 60:
            cv2.drawContours(fill, [c], -1, 255, -1)
    a = np.maximum(a, fill.astype(np.float32) / 255)
    a = cv2.GaussianBlur(a, (3, 3), 0)[..., None]
    out = f + (CIN - BG) * (1 - a) * k
    return np.clip(out, 0, 255).astype(np.uint8)

dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    if TA - 0.4 <= t <= TB + 0.4:
        buf = frame(np.frombuffer(buf, np.uint8).reshape(H, W, 3)).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
