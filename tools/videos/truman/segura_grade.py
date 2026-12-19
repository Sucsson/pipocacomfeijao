"""Vídeo 1: segura o quadro das câmeras até a entrada das fichas de Nova York (sem o vazio escuro antes de 'Nova York').
Quadro congelado em 90,0 s com aproximação lenta; legenda e marca vêm do original; fusão para as fichas em 91,1–91,35 s."""
import numpy as np, cv2, subprocess
W, H, FPS = 1080, 1920, 30
SRC, OUT = 'v47.mp4', 'v48.mp4'
T_FRZ, T_END, XF = 90.0, 91.55, 0.3
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(T_FRZ), '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
FR = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
CAP0, CAP1 = 1260, 1400
# quadro sem a legenda: apaga a faixa da legenda do congelado (fica o que está atrás, desfocado de leve)
g = cv2.cvtColor(FR.astype(np.uint8), cv2.COLOR_BGR2GRAY); m = np.zeros((H, W), np.uint8); m[CAP0:CAP1] = (g[CAP0:CAP1] > 70) * 255
m = cv2.dilate(m, np.ones((11, 11), np.uint8)); FRC = cv2.inpaint(FR.astype(np.uint8), m, 7, cv2.INPAINT_TELEA).astype(np.float32)
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; i += 1
    if T_FRZ <= t <= T_END:
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        z = 1 + 0.035 * (t - T_FRZ) / (T_END - T_FRZ)
        M = cv2.getRotationMatrix2D((W / 2, 700), 0, z)
        held = cv2.warpAffine(FRC, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        held[:150] = f[:150]                                           # marca
        gg = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2GRAY)     # legenda atual do original
        cm = np.zeros((H, W), np.float32); cm[CAP0:CAP1] = gg[CAP0:CAP1] > 70
        cm = cv2.GaussianBlur(cv2.dilate(cm, np.ones((9, 9), np.uint8)), (5, 5), 0)[..., None]
        held = held * (1 - cm) + f * cm
        k = np.clip((T_END - t) / XF, 0, 1)                            # some nas fichas
        out = f * (1 - k) + held * k
        buf = np.clip(out, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
