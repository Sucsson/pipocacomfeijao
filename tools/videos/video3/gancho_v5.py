import math, random, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/home/claude/pipocacomfeijao/public/fonts/'
BAR = FD + 'barlow-condensed-latin-800-normal.woff2'
BAR6 = FD + 'barlow-condensed-latin-600-normal.woff2'
FRI = FD + 'fraunces-latin-opsz-italic.woff2'
PAUSA = 1.2   # pausa antes de "É claro que ele nunca disse isso"
CORTE = 0.76   # tirado "uma frase" (fica: "...a frase mais famosa do cinema. Que nunca foi dita.")
W, H, FPS, DUR = 1080, 1920, 30, 18.6 + PAUSA - CORTE
import json
VW = json.load(open('/home/claude/v3/voz/b_words.json'))[:16]   # tempos reais das palavras da frase na narração
OUT = '/home/claude/v3/'
GOLD = (240, 196, 60); CREAM = (244, 234, 214); RED = (214, 40, 44)

# ---------- cena fixa (desenhada 1x, 2x maior para o zoom lento) ----------
S = 2
SW, SH = int(W * 1.18), int(H * 1.18)
def scene_static():
    im = Image.new('RGB', (SW * S, SH * S), (14, 8, 8)); d = ImageDraw.Draw(im)
    # parede com gradiente quente (vinho -> escuro)
    for y in range(0, SH * S, 4):
        k = y / (SH * S); c = (int(34 - 22 * k), int(14 - 8 * k), int(16 - 9 * k))
        d.rectangle((0, y, SW * S, y + 4), fill=c)
    # piso
    fy = int(SH * 0.70) * S
    for y in range(fy, SH * S, 4):
        k = (y - fy) / (SH * S - fy); d.rectangle((0, y, SW * S, y + 4), fill=(int(26 - 14 * k), int(14 - 8 * k), int(12 - 7 * k)))
    # rack baixo
    cx = SW * S // 2
    d.rounded_rectangle((cx - 330 * S, fy - 60 * S, cx + 330 * S, fy + 40 * S), 10 * S, fill=(30, 18, 14))
    d.rectangle((cx - 330 * S, fy - 60 * S, cx + 330 * S, fy - 52 * S), fill=(52, 32, 24))
    # TV de tubo
    tx0, ty0, tx1, ty1 = cx - 290 * S, fy - 520 * S, cx + 290 * S, fy - 60 * S
    d.rounded_rectangle((tx0, ty0, tx1, ty1), 34 * S, fill=(40, 34, 30), outline=(70, 60, 52), width=4 * S)
    d.rounded_rectangle((tx0 + 24 * S, ty0 + 24 * S, tx1 - 120 * S, ty1 - 24 * S), 40 * S, fill=(8, 8, 8))
    for i in range(2):  # botões
        bx = tx1 - 70 * S; by = ty0 + 110 * S + i * 110 * S
        d.ellipse((bx - 26 * S, by - 26 * S, bx + 26 * S, by + 26 * S), fill=(24, 20, 18), outline=(90, 78, 66), width=3 * S)
    for i in range(6): d.line((tx1 - 96 * S, ty1 - 150 * S + i * 18 * S, tx1 - 44 * S, ty1 - 150 * S + i * 18 * S), fill=(24, 20, 18), width=5 * S)
    # antena
    d.line((cx - 40 * S, ty0, cx - 170 * S, ty0 - 210 * S), fill=(90, 84, 78), width=5 * S)
    d.line((cx + 40 * S, ty0, cx + 150 * S, ty0 - 230 * S), fill=(90, 84, 78), width=5 * S)
    # cadeira de diretor (de costas, em silhueta) com claquete no assento
    ch = Image.new('RGBA', im.size, (0, 0, 0, 0)); c = ImageDraw.Draw(ch)
    ccx, sy = cx - 20 * S, fy + 330 * S
    col = (8, 5, 5, 255)
    c.line((ccx - 210 * S, sy + 330 * S, ccx + 190 * S, sy - 20 * S), fill=col, width=22 * S)
    c.line((ccx + 210 * S, sy + 330 * S, ccx - 190 * S, sy - 20 * S), fill=col, width=22 * S)
    c.line((ccx - 210 * S, sy - 330 * S, ccx - 210 * S, sy + 330 * S), fill=col, width=24 * S)
    c.line((ccx + 210 * S, sy - 330 * S, ccx + 210 * S, sy + 330 * S), fill=col, width=24 * S)
    c.rectangle((ccx - 230 * S, sy - 330 * S, ccx + 230 * S, sy - 180 * S), fill=(120, 22, 26, 255))  # lona do encosto
    c.rectangle((ccx - 230 * S, sy - 330 * S, ccx + 230 * S, sy - 318 * S), fill=(150, 34, 36, 255))
    c.rectangle((ccx - 230 * S, sy - 40 * S, ccx + 230 * S, sy - 8 * S), fill=(10, 6, 6, 255))  # assento
    # claquete apoiada no braço
    kx, ky = ccx + 240 * S, sy - 70 * S
    c.polygon([(kx, ky), (kx + 200 * S, ky - 20 * S), (kx + 210 * S, ky + 120 * S), (kx + 10 * S, ky + 140 * S)], fill=(16, 14, 14, 255))
    c.polygon([(kx - 4 * S, ky - 8 * S), (kx + 196 * S, ky - 28 * S), (kx + 192 * S, ky - 66 * S), (kx - 8 * S, ky - 46 * S)], fill=(230, 226, 218, 255))
    for i in range(5):
        x0 = kx + 6 * S + i * 40 * S
        c.polygon([(x0, ky - 10 * S - i * 4 * S), (x0 + 20 * S, ky - 12 * S - i * 4 * S), (x0 + 34 * S, ky - 50 * S - i * 4 * S), (x0 + 14 * S, ky - 48 * S - i * 4 * S)], fill=(16, 14, 14, 255))
    im = Image.alpha_composite(im.convert('RGBA'), ch).convert('RGB')
    im = im.resize((SW, SH), Image.LANCZOS)
    tvbox = tuple(int(v / S) for v in (tx0 + 24 * S, ty0 + 24 * S, tx1 - 120 * S, ty1 - 24 * S))
    return np.array(im)[:, :, ::-1].copy(), tvbox

BG, TV = scene_static()
tw, th = TV[2] - TV[0], TV[3] - TV[1]
tvmask = np.zeros((th, tw), np.uint8)
cv2.rectangle(tvmask, (0, 0), (tw - 1, th - 1), 255, -1)
tvmask = Image.new('L', (tw * 2, th * 2), 0); ImageDraw.Draw(tvmask).rounded_rectangle((0, 0, tw * 2 - 1, th * 2 - 1), 40, fill=255)
tvmask = np.array(tvmask.resize((tw, th), Image.LANCZOS)).astype(np.float32)[:, :, None] / 255

# programa policial genérico na TV (sem logo nem nome real)
random.seed(3)
city = [(x, random.randint(int(th * 0.35), int(th * 0.62))) for x in range(0, tw + 40, 34)]
def tv_frame(t):
    im = Image.new('RGB', (tw, th), (18, 10, 14)); d = ImageDraw.Draw(im)
    for y in range(th):
        k = y / th; d.line((0, y, tw, y), fill=(int(40 + 30 * (1 - k)), int(10 + 8 * k), int(30 + 20 * k)))
    for x, y in city: d.rectangle((x, y, x + 30, th), fill=(10, 8, 12))
    for x, y in city[::2]:
        for wy in range(y + 14, th - 90, 26):
            if (x * 7 + wy) % 5 < 2: d.rectangle((x + 8, wy, x + 14, wy + 8), fill=(200, 160, 70))
    ph = (t * 2.2) % 1  # giroflex
    a = 0.5 + 0.5 * math.sin(t * 13)
    glow = Image.new('RGB', (tw, th), (0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse((tw * 0.15 - 160, th * 0.62 - 160, tw * 0.15 + 160, th * 0.62 + 160), fill=(int(230 * a), 20, 20))
    g.ellipse((tw * 0.85 - 160, th * 0.62 - 160, tw * 0.85 + 160, th * 0.62 + 160), fill=(20, 40, int(230 * (1 - a))))
    glow = glow.filter(ImageFilter.GaussianBlur(50))
    im = Image.fromarray(np.clip(np.array(im).astype(np.int16) + np.array(glow), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    # faixa de plantão sem texto legível + selo piscando
    d.rectangle((0, th - 84, tw, th - 30), fill=(196, 24, 30)); d.rectangle((0, th - 30, tw, th), fill=(20, 16, 16))
    for i in range(9): d.rectangle((150 + i * 44 - (t * 90) % 44, th - 64, 180 + i * 44 - (t * 90) % 44, th - 50), fill=(250, 220, 210))
    d.rectangle((0, th - 84, 128, th - 30), fill=(250, 200, 40))
    if (t * 2) % 1 < 0.6: d.ellipse((tw - 70, 26, tw - 40, 56), fill=(240, 30, 30))
    ta = t + TROOM
    if ta >= TSTATIC:
        rng = np.random.default_rng(int(ta * 30))
        if ta < TQ or TGONE <= ta < TGONE + 0.35:
            n = rng.integers(0, 255, (th // 3, tw // 3), dtype=np.uint8)
            im = Image.fromarray(cv2.resize(n, (tw, th), interpolation=cv2.INTER_NEAREST)).convert('RGB')
        else:
            im = Image.new('RGB', (tw, th), (16, 12, 10)); d = ImageDraw.Draw(im)
            for y in range(0, th, 2):
                k = abs(y / th - 0.5) * 2; d.line((0, y, tw, y), fill=(int(34 - 18 * k), int(24 - 14 * k), int(16 - 9 * k)))
            if ta < TQV:   # o trecho real do filme passando na TV
                fv = VF[int(min(len(VF) - 1, (ta - TQ) * 24 + 18))]
                sh_, sw_ = fv.shape[:2]; cw_ = int(sh_ * tw / th); x0_ = (sw_ - cw_) // 2
                fv = cv2.resize(fv[:, x0_:x0_ + cw_], (tw, th))[:, :, ::-1]
                im = Image.fromarray(np.clip(fv.astype(np.float32) * 1.15 + 8, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
            elif ta < TGONE:
                qa = ease((ta - TQV) / 0.25)
                FQQ = ImageFont.truetype(FRI, 210)
                col = tuple(int(c * qa + 16 * (1 - qa)) for c in GOLD)
                d.text((tw * 0.13, th * 0.12), '“', font=FQQ, fill=col)
                d.text((tw * 0.64, th * 0.12), '”', font=FQQ, fill=col)
                if (ta * 1.8) % 1 < 0.55: d.rectangle((tw * 0.5 - 5, th * 0.36, tw * 0.5 + 5, th * 0.64), fill=CREAM)
    arr = np.array(im).astype(np.float32)
    arr[::3] *= 0.78  # linhas do tubo
    arr *= 0.92 + 0.08 * math.sin(t * 40)
    return arr[:, :, ::-1], a

# ---------- textos ----------
QUOTE = 'Passei a dirigir cenas de violência muito melhor depois de começar a acompanhar o Cidade Alerta.'
WORDS = QUOTE.split()
T0, T1 = 0.4, 5.0               # a frase vai sendo escrita
TSIG, TSTRIKE = 5.3, 6.8 + PAUSA
_c = cv2.VideoCapture('/home/claude/v3/clips/vader_fala.mp4'); VF = []
while True:
    _ok, _f = _c.read()
    if not _ok: break
    VF.append(cv2.resize(_f, (640, 272)))
TQV = 16.31 + PAUSA - CORTE   # "que nunca foi dita": a cena some e ficam as aspas vazias
TSTATIC, TQ, TGONE = 11.1 + PAUSA, 11.65 + PAUSA, 17.16 + PAUSA - CORTE   # TV chia -> aspas vazias com cursor -> somem em "nunca foi dita"        # assinatura / risco vermelho
TQOUT, TROOM = 7.2 + PAUSA, 7.0 + PAUSA          # frase sai / sala entra ("você acreditou")

FQ = ImageFont.truetype(FRI, 72); FA = ImageFont.truetype(FRI, 200); FS = ImageFont.truetype(BAR6, 58); FB = ImageFont.truetype(BAR, 30)
def wrap(words, f, maxw):
    lines, cur = [], ''
    for w in words:
        s = (cur + ' ' + w).strip()
        if f.getlength(s) > maxw and cur: lines.append(cur); cur = w
        else: cur = s
    return lines + [cur]
LINES = wrap(WORDS, FQ, 880)

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def overlay(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # cabeçalho
    d.line((60, 99, 1020, 99), fill=(120, 112, 104), width=2)
    def sp(x, y, s, col):
        for c in s: d.text((x, y), c, font=FB, fill=col); x += FB.getlength(c) + 6
    sp(62, 114, 'PIPOCA COM FEIJÃO', GOLD); w_ = sum(FB.getlength(c) + 6 for c in 'SESSÃO 003') - 6; sp(1020 - w_, 114, 'SESSÃO 003', (170, 160, 150))
    # aspas grandes
    d.text((70, 150), '“', font=FA, fill=(240, 196, 60, int(255 * ease((t - 0.1) / 0.4))))
    # palavras
    shown = sum(min(1.0, max(0.0, (t - VW[j][0] + 0.05) / 0.25)) for j in range(len(VW)))
    y = 330; k = 0
    for ln in LINES:
        x = 100
        for w in ln.split():
            a = ease(shown - k) if shown > k else 0
            if a > 0: d.text((x, y + (1 - a) * 14), w, font=FQ, fill=GOLD + (int(255 * a),))
            x += FQ.getlength(w + ' '); k += 1
        y += 100
    # assinatura
    sa = ease((t - TSIG) / 0.45)
    sig = '— MARTIN SCORSESE'; sx = 1000 - sum(FS.getlength(c) + 4 for c in sig); sy = y + 20
    if sa > 0:
        xx = sx
        for c in sig: d.text((xx, sy), c, font=FS, fill=CREAM + (int(255 * sa),)); xx += FS.getlength(c) + 4
    # risco vermelho (desenha da esquerda pra direita, levemente inclinado)
    ra = ease((t - TSTRIKE) / 0.22)
    if ra > 0:
        x0, x1 = sx - 18, 1012; yy = sy + 34
        d.line((x0, yy + 6, x0 + (x1 - x0) * ra, yy - 6 * ra), fill=RED + (255,), width=10)
    arr = np.array(im)
    q = 1 - ease((t - TQOUT) / 0.6)
    arr[150:, :, 3] = (arr[150:, :, 3].astype(np.float32) * q).astype(np.uint8)
    return arr, (sy if sa > 0 else None)

# ---------- retrato recortado sobre a sala ----------
P = cv2.imread(OUT + 'scorsese_ilustra.png'); PM = cv2.imread(OUT + 'scorsese_mask2.png', 0)
PS = 1.15
P = cv2.resize(P, None, fx=PS, fy=PS, interpolation=cv2.INTER_AREA).astype(np.float32)
PM = cv2.resize(PM, (P.shape[1], P.shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32)[:, :, None] / 255
POX, POY = int(540 - 560 * PS), 330
ph, pw = P.shape[:2]
gx = np.linspace(-1, 1, pw, dtype=np.float32)[None, :, None]
RIM_L = np.clip(-gx, 0, 1) ** 1.5; RIM_R = np.clip(gx, 0, 1) ** 1.5
def put_portrait(fr, t, a, mix):
    dy = int(1300 * ease(mix)); alpha = 1 - ease((mix - 0.3) / 0.7)
    if alpha <= 0: return fr
    z = 1.0 + 0.05 * ease(t / 7.0)
    Pz = cv2.resize(P, None, fx=z, fy=z); Mz = cv2.resize(PM, None, fx=z, fy=z)[:, :, None]
    rl = cv2.resize(RIM_L, (Pz.shape[1], Pz.shape[0]))[:, :, None]; rr = cv2.resize(RIM_R, (Pz.shape[1], Pz.shape[0]))[:, :, None]
    # luz da sirene batendo no rosto: vermelho de um lado, azul do outro
    lit = Pz * 0.9 + rl * np.array([25, 25, 190], np.float32) * a + rr * np.array([200, 60, 30], np.float32) * (1 - a)
    ox = int(540 - (540 - POX) * z); oy = int(POY - (z - 1) * 600) + dy
    y0, y1 = max(0, oy), min(H, oy + Pz.shape[0]); x0, x1 = max(0, ox), min(W, ox + Pz.shape[1])
    if y1 <= y0: return fr
    sub = lit[y0 - oy:y1 - oy, x0 - ox:x1 - ox]; m = Mz[y0 - oy:y1 - oy, x0 - ox:x1 - ox] * alpha
    fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - m) + sub * m
    return fr

# ---------- render ----------
frames = int(DUR * FPS)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', OUT + 'gancho5_audio.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT + 'gancho_v5.mp4'], stdin=subprocess.PIPE)
# vinheta
yy, xx = np.mgrid[0:H, 0:W]
vig = (1 - 0.65 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.62) / (H * 0.7)) ** 2, 0, 1)).astype(np.float32)[:, :, None]
topdark = np.clip((yy - 500) / 700, 0, 1).astype(np.float32)[:, :, None] * 0.75 + 0.25
for i in range(frames):
    t = i / FPS
    tr = max(0.0, t - TROOM)
    sc = 1.0 + 0.12 * ease(tr / (DUR - TROOM))           # aproximação lenta
    dx = -12 * math.sin(tr * 0.5)
    bg = BG.copy()
    tvimg, a = tv_frame(tr)
    roi = bg[TV[1]:TV[3], TV[0]:TV[2]].astype(np.float32)
    bg[TV[1]:TV[3], TV[0]:TV[2]] = (roi * (1 - tvmask) + tvimg * tvmask).astype(np.uint8)
    # luz da TV na sala (vermelho/azul pulsando)
    cx, cy = (TV[0] + TV[2]) / 2, (TV[1] + TV[3]) / 2
    km = ease(max(0.0, min(1.0, (t - TROOM) / 1.1)))
    px = W / 2 + 330 * (1 - km); py = H * (0.58 + 0.12 * km); sc = sc * (0.85 + 0.15 * km)
    kz = ease((t - 11.1 - PAUSA) / 1.6); sc = sc * (1 + 0.5 * kz); py = py - H * 0.05 * kz
    M = np.float32([[sc, 0, px - sc * cx + dx], [0, sc, py - sc * cy]])
    fr = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    lx, ly = px + dx, py
    light = np.exp(-(((xx - lx) / 520.0) ** 2 + ((yy - ly) / 620.0) ** 2)).astype(np.float32)[:, :, None]
    tint = np.array([60 * (1 - a) + 10, 14, 70 * a + 20], np.float32)
    fr = fr * vig * topdark + light * tint * (0.9 + 0.1 * math.sin(t * 31))
    mix = max(0.0, min(1.0, (t - TROOM) / 1.1))
    if mix < 1:
        # sala desfocada atrás do retrato; foca quando ele sai
        bl = cv2.GaussianBlur(cv2.resize(fr, (W // 4, H // 4)), (0, 0), 3)
        bl = cv2.resize(bl, (W, H)) * 1.05
        k = ease(mix); fr = bl * (1 - k) + fr * k
        fr = put_portrait(fr, t, a, mix)
    ov, _ = overlay(t)
    al = ov[:, :, 3:4].astype(np.float32) / 255
    fr = fr * (1 - al) + ov[:, :, 2::-1].astype(np.float32) * al
    # dissolve para o escuro (entra a abertura do cinema)
    fade = ease((t - 17.75 - PAUSA + CORTE) / 0.85); fr *= (1 - fade)
    # mantém a marca visível até o fim
    if fade > 0:
        hb = ov[:150, :, 3:4].astype(np.float32) / 255
        fr[:150] = fr[:150] * (1 - hb) + ov[:150, :, 2::-1].astype(np.float32) * hb
    p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
