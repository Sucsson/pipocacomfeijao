"""Vídeo 1: tira a etiqueta "SÍNDROME DE TRUMAN" do topo da ficha (o carimbo já diz o mesmo)."""
import numpy as np, cv2, subprocess
W, H, FPS = 1080, 1920, 30
SRC, OUT = 'v50.mp4', 'v51.mp4'
Y0, Y1, X0, X1 = 165, 250, 230, 870
TA, TE, TX = 96.4, 98.05, 98.45
def grab(t):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
CLEAN = grab(96.3)[Y0:Y1, X0:X1]; LAB = grab(97.9)[Y0:Y1, X0:X1]; NXT = grab(98.7)[Y0:Y1, X0:X1]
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
        if t <= TE: f[Y0:Y1, X0:X1] = CLEAN
        else:
            cur = f[Y0:Y1, X0:X1]; d = (LAB - NXT).ravel()
            a = float(np.clip(np.dot((cur - NXT).ravel(), d) / max(np.dot(d, d), 1), 0, 1))
            f[Y0:Y1, X0:X1] = cur + a * (CLEAN - LAB)
        buf = np.clip(f, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('ok', i)
