# Vídeo 1 (Truman) v57 = gancho novo em flashes (ideia do André, 21/12/2026) + v56 inteira em seguida.
# Narração do gancho (ElevenLabs, Rafael, eleven_v4, estabilidade 0.4):
#   "Quinze meses trancado num apartamento vazio. Sem roupa. Vivendo de sorteios de revista.
#    Vigiado por um país inteiro, como num reality show. Parece um certo filme. Mas aconteceu de verdade."
# Cada frase = um flash de vídeo real (tirado das molduras da base de 18/12), em moldura do perfil do vídeo 5,
# com clarão branco + tranco de fita VHS no corte e REC piscando. Corte seco para a sala de cinema da abertura.
# Uso: python3 gancho_v57.py base.mp4 gancho.mp3 v56_video.mp4 base_audio.wav saida.mp4
import sys, os, subprocess, math, numpy as np, cv2, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, '..', 'lib'))
from pcf_visual import legenda, credito, cover, escurece, sm, W, H
from pcf_som import SR, lp, hp, bp, fade, st
from scipy.signal import resample_poly

FPS = 30
base, gancho_mp3, v56, base_wav, saida = sys.argv[1:6]
CROP = (76, 286, 1004, 1018)                    # trecho dentro da moldura da base (sem selo e sem crédito)
CR_N = 'Imagens: The Contestant · Hulu'; CR_T = 'Imagens: O Show de Truman (1998) · Paramount Pictures'

# ---------- narração e tempos ----------
def ld(p, sr=SR):
    d = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True).stdout
    return np.frombuffer(d, np.float32).reshape(-1, 2).astype(np.float64)
voz = ld(gancho_mp3)
FR = [  # (frase, início, fim) — pelas pausas da gravação
    ('Quinze meses trancado num apartamento vazio.', 0.02, 2.81),
    ('Sem roupa.', 3.16, 3.81),
    ('Vivendo de sorteios de revista.', 4.24, 5.90),
    ('Vigiado por um país inteiro, como num reality show.', 6.15, 9.17),
    ('Parece um certo filme.', 9.72, 10.88),
    ('Mas aconteceu de verdade.', 11.35, 12.72)]
DUR = 13.0
toks = []
for txt, a, b in FR:
    ws = txt.split(); tot = sum(len(w) + 1 for w in ws); x = a
    for w in ws:
        d = (b - a) * (len(w) + 1) / tot; toks.append((w.strip('.,'), x, x + d)); x += d
CH = []
for txt, a, b in FR:                              # blocos de até 3 palavras dentro de cada frase
    ws = [tk for tk in toks if a - 1e-6 <= tk[1] < b]
    for i in range(0, len(ws), 3): CH.append([(w.upper(), p, q) for w, p, q in ws[i:i + 3]])

# ---------- flashes: ilustrações aprovadas que não aparecem no resto do vídeo (nada se repete) ----------
# (início no gancho, ilustração, câmera inicial (zoom, fx, fy), câmera final)
import arte_v51 as A
CORTES = [(0.00, 'camera',  (1.10, 0.50, 0.42), (1.30, 0.55, 0.50)),   # trancado: o quarto visto pela câmera
          (2.95, 'cartoes', (2.10, 0.30, 0.38), (2.30, 0.32, 0.40)),   # sem roupa: só a TV chiando e a pilha
          (4.10, 'cartoes', (1.15, 0.50, 0.45), (1.30, 0.55, 0.50)),   # sorteios de revista: a montanha de cartões
          (6.00, 'estudio', (1.70, 0.30, 0.58), (1.04, 0.55, 0.45)),   # vigiado por um país: o quarto vira palco diante da plateia
          (9.45, 'ceu',     (2.40, 0.78, 0.17), (2.00, 0.70, 0.20)),   # parece um certo filme: o céu pintado do Truman
          (11.10, 'ceu',    (1.45, 0.58, 0.47), (1.18, 0.56, 0.47))]   # mas aconteceu de verdade: o rasgo e a janela de Tóquio
cap = cv2.VideoCapture(base)
def quadro_base(t):
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * FPS))); ok, f = cap.read(); return f
HDR = quadro_base(120.0)[:150].astype(np.float32)
mh = (HDR.max(2) > 70).astype(np.uint8) * 255
MH = cv2.GaussianBlur(cv2.dilate(mh, np.ones((3, 3), np.uint8)), (3, 3), 0).astype(np.float32)[..., None] / 255
_y = np.arange(170, dtype=np.float32)[:, None, None]; GRAD = 0.35 + 0.65 * np.clip(_y / 170, 0, 1)

def moldura(src, z, cred):
    bg = cv2.GaussianBlur(cv2.resize(cover(src, W // 6, H // 6, .5, .5, 1.0), (W, H)), (0, 0), 6)
    fr = escurece(bg, 0.62)
    fw_ = 1020; fh_ = int(round(src.shape[0] * fw_ / src.shape[1]))
    fg = cv2.resize(src, (int(fw_ * z), int(fh_ * z)), interpolation=cv2.INTER_CUBIC)
    oy, ox = (fg.shape[0] - fh_) // 2, (fg.shape[1] - fw_) // 2; fg = fg[oy:oy + fh_, ox:ox + fw_]
    y0 = 700 - fh_ // 2; x0 = (W - fw_) // 2
    fr[y0 + 14:y0 + fh_ + 14, x0 + 10:x0 + fw_ + 10] = (fr[y0 + 14:y0 + fh_ + 14, x0 + 10:x0 + fw_ + 10] * 0.35).astype(np.uint8)
    fr[y0 - 3:y0 + fh_ + 3, x0 - 3:x0 + fw_ + 3] = (60, 170, 225)
    fr[y0:y0 + fh_, x0:x0 + fw_] = fg
    return credito(fr, cred, y=min(y0 + fh_ + 24, 1160)), (x0, y0, fw_, fh_)

rng = np.random.default_rng(9)
def vhs(fr, k):
    """tranco de fita: faixas deslocadas na horizontal e separação de cor, proporcional a k"""
    if k <= 0: return fr
    out = fr.copy()
    for _ in range(int(6 * k) + 1):
        y = int(rng.uniform(0, H - 60)); h = int(rng.uniform(8, 60)); dx = int(rng.uniform(-40, 40) * k)
        out[y:y + h] = np.roll(out[y:y + h], dx, axis=1)
    b, g, r = cv2.split(out); sh = int(10 * k)
    return cv2.merge([np.roll(b, -sh, 1), g, np.roll(r, sh, 1)])

def quadro_gancho(t):
    j = max(i for i, c in enumerate(CORTES) if c[0] <= t)
    t0, nome, c0, c1 = CORTES[j]
    t1 = CORTES[j + 1][0] if j + 1 < len(CORTES) else DUR
    cam = A.cam_lerp((t - t0) / (t1 - t0), c0, c1)
    fr = cam.render(A.img(nome))
    if nome in ('camera', 'cartoes'): fr = A.estatica(fr, cam, (80, 500, 215, 690) if nome == 'camera' else (25, 505, 158, 662), t, 0.6)
    if nome == 'estudio' and t > 7.6:
        for i, (x, y) in enumerate([(120, 180), (300, 232), (468, 296), (668, 195), (870, 216)]):
            fr = A.brilho(fr, cam.p(x, y), 170 * cam.s / 1.15, (150, 225, 255), 0.35 + 0.2 * math.sin(t * 7 + i))
    if nome == 'ceu' and t > 11.1:
        fr = A.brilho(fr, cam.p(545, 757), 150 * cam.s / 1.15, (255, 230, 90), 0.5 * sm((t - 11.3) / 0.6))
        fr = A.estatica(fr, cam, (528, 742, 562, 772), t, 0.5)
    fr = A.acabamento(fr, t)
    dt = t - t0
    fr = vhs(fr, max(0, 1 - dt / 0.18) if j > 0 else 0)
    if dt < 0.22 and j > 0:                                           # clarão branco do flash
        k = (1 - dt / 0.22) ** 2 * 0.85
        fr = cv2.addWeighted(fr, 1 - k, np.full_like(fr, 255), k, 0)
    if int(t * 2.5) % 2 == 0:                                          # REC piscando
        cv2.circle(fr, (70, 230), 12, (40, 40, 235), -1, cv2.LINE_AA)
    fr[:170] = (fr[:170].astype(np.float32) * GRAD).astype(np.uint8)  # marca do topo da base
    fr[:150] = (HDR * MH + fr[:150] * (1 - MH)).astype(np.uint8)
    return legenda(fr, t, CH)

# ---------- vídeo: gancho + v56 ----------
REFAZ = not os.path.exists('v57_video.mp4')
if REFAZ: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', 'v57_video.mp4'], stdin=subprocess.PIPE)
if REFAZ:
    for i in range(int(DUR * FPS)): p.stdin.write(quadro_gancho(i / FPS).tobytes())
    c2 = cv2.VideoCapture(v56)
    while True:
        ok, f = c2.read()
        if not ok: break
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()

# ---------- som: voz do gancho + suspense (zumbido, coração, trêmulo) + estalo de flash a cada corte; depois a v56 ----------
n = int(DUR * SR); t = np.arange(n) / SR
drone = 0.5 * np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 57.5 * t) + 0.25 * np.sin(2 * np.pi * 110 * t + 0.3 * np.sin(2 * np.pi * 0.2 * t))
hb = np.zeros(n)
for b0 in np.arange(0.2, DUR - 0.4, 60 / 72):
    for off, g in ((0, 1), (0.16, 0.6)):
        i = int((b0 + off) * SR); L = int(0.12 * SR)
        if i + L < n: hb[i:i + L] += g * np.sin(2 * np.pi * 48 * np.arange(L) / SR) * np.exp(-np.arange(L) / SR * 30)
trem = bp(rng.normal(0, 1, n), 2500, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t)) * np.linspace(0.15, 1, n)
bed = lp(drone, 400) * 0.35 + hb * 0.9 + trem * 0.08
bed *= np.clip((DUR - t) / 0.08, 0, 1)                                 # corta seco na sala de cinema
def estalo():
    L = int(0.25 * SR); x = hp(rng.normal(0, 1, L), 1500) * np.exp(-np.arange(L) / SR * 28)
    return x + 0.6 * np.sin(2 * np.pi * 90 * np.arange(L) / SR) * np.exp(-np.arange(L) / SR * 22)
fx = np.zeros(n)
for c in CORTES[1:]:
    i = int(c[0] * SR); e = estalo(); fx[i:i + len(e)] += e[:n - i]
bv = ld(base_wav)
vz = voz[:n] if len(voz) >= n else np.pad(voz, ((0, n - len(voz)), (0, 0)))
# nível: voz do gancho igual à voz da base; trilha e efeitos bem abaixo
ref = np.sqrt((bv[int(20 * SR):int(30 * SR)] ** 2).mean()); vr = np.sqrt((vz[vz.any(1)] ** 2).mean())
vz *= ref / vr * 0.86
duck = np.clip(1 - 0.5 * (np.convolve(np.abs(vz.mean(1)), np.ones(4800) / 4800, 'same') > 0.01), 0.5, 1)
mus = (bed * duck)[:, None] * ref * 1.3 / (np.sqrt((bed ** 2).mean()) + 1e-9)
fxs = fx[:, None] * ref * 1.0 / (np.abs(fx).max() + 1e-9)
g = vz + mus + fxs
g = np.tanh(g / 0.7) * 0.7                                            # segura os picos dos estalos
full = np.concatenate([g, bv])
sf.write('v57_audio.wav', full.astype(np.float32), SR)
import json, re
e = subprocess.run(['ffmpeg', '-nostats', '-i', 'v57_audio.wav', '-af', 'loudnorm=I=-14.3:TP=-1.5:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
js = json.loads(re.findall(r'\{[^{}]*\}', e)[-1])
af = (f"loudnorm=I=-14.3:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.8:level=false")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-itsoffset', '0.0667', '-i', 'v57_video.mp4', '-i', 'v57_audio.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-af', af, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', saida], check=True)
