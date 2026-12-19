# Vídeo 2 — Novela x dorama. Compositor quadro a quadro.
import cv2, numpy as np, math, json, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/video2/build')
import gancho as GA
W, H, FPS = 1080, 1920, 30
BAR = '/home/claude/kit/fontes/BarlowCondensed-ExtraBold.ttf'
BARB = '/home/claude/kit/fontes/BarlowCondensed-Bold.ttf'
FRA = '/home/claude/kit/fontes/Fraunces-Variable.ttf'
INTR = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
INTB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
GOLD = (240, 196, 60); PAPER = (243, 231, 207); RED = (200, 32, 40); INK = (22, 16, 14)
_FC = {}
def font(p, s, w=None):
    k = (p, s, w)
    if k not in _FC:
        f = ImageFont.truetype(p, s)
        if w is not None:
            try: f.set_variation_by_axes([72, w])
            except Exception: pass
        _FC[k] = f
    return _FC[k]
def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def fmt(n): return f"{int(n):,}".replace(",", ".")

# ---------------- narração / legendas ----------------
WD = json.load(open('/home/claude/video2/voz/words_v3.json'))
def T(i): return WD[i][1]
FIX = {'escravizaura': 'ESCRAVA ISAURA', 'impouzando': 'EM POUSANDO', 'sugeria': 'SUGERIU', 'rio': 'RI'}
toks = []; i = 0
while i < len(WD):
    w, a, b = WD[i][0], WD[i][1], WD[i][2]
    lw = w.lower().strip('.,?!:')
    if i + 1 < len(WD) and WD[i + 1][0].startswith(','): w = w + WD[i + 1][0].replace(' ', ''); b = WD[i + 1][2]; i += 1
    elif lw == 't' and WD[i + 1][0].startswith('-rex'): w = 'T-REX' + WD[i + 1][0][4:]; b = WD[i + 1][2]; i += 1
    elif i + 1 < len(WD) and WD[i + 1][0].startswith('%'): w = w + '%'; b = WD[i + 1][2]; i += 1
    else:
        p = w[len(w.rstrip('.,?!:')):]
        if lw in FIX: w = FIX[lw] + p
        elif lw.startswith('dora'): w = 'DORAMA' + p
        elif lw == 'tem' and i < 20: w = 'TÊM' + p
        elif lw == 'para' and i < 60: w = 'PRA' + p
        elif lw == '1' and WD[i + 1][0].startswith('ano'): w = 'UM'
    toks.append([w.upper(), a, b]); i += 1
CH = []; cur = []
for tk in toks:
    cur.append(tk)
    if len(cur) >= 3 or len(' '.join(x[0] for x in cur)) > 15 or tk[0][-1] in '.,?!:':
        CH.append(cur); cur = []
if cur: CH.append(cur)
HIDE = [(T(341) - 0.2, T(351) - 0.08)]  # pergunta escrita na tela
def legenda(fr, t, y):
    for a, b in HIDE:
        if a <= t < b: return fr
    sel = None
    for k, c in enumerate(CH):
        nxt = CH[k + 1][0][1] if k + 1 < len(CH) else c[-1][2] + 0.5
        end = min(nxt, c[-1][2] + 0.45)
        if c[0][1] - 0.05 <= t < end: sel = c
    if not sel: return fr
    pim = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pim); f = font(BAR, 82)
    txt = ' '.join(x[0] for x in sel); tw = d.textlength(txt, font=f); x = (W - tw) / 2
    for k, (wd, a, b) in enumerate(sel):
        if t >= a - 0.02: col = GOLD if (k == len(sel) - 1 or t < sel[k + 1][1] - 0.02) else (255, 250, 240)
        else: col = (150, 140, 130)
        d.text((x + 3, y + 4), wd, font=f, fill=(0, 0, 0)); d.text((x, y), wd, font=f, fill=col); x += d.textlength(wd + ' ', font=f)
    return cv2.cvtColor(np.array(pim), cv2.COLOR_RGB2BGR)

# ---------------- peças visuais ----------------
FOTO = (70, 250, 940, 940)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(((xx - 540) / 700) ** 2 + ((yy - 900) / 1200) ** 2, 0, 1))[..., None]
BASE = np.empty((H, W, 3), np.float32); BASE[:] = np.array([14, 11, 12], np.float32) * 1.6
BASE = np.clip(BASE * VIG + np.exp(-(((xx - 540) / 600) ** 2 + ((yy - 760) / 700) ** 2))[..., None] * np.array([16, 22, 56], np.float32), 0, 255).astype(np.uint8)
def topo(fr):
    # cabeçalho igual ao do vídeo 1: linha fina em cima, PIPOCA COM FEIJÃO à esquerda e SESSÃO 002 à direita
    reg = fr[:170]
    pim = Image.fromarray(cv2.cvtColor(reg, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(170): d.line((0, k, W, k), fill=(8, 6, 6, int(110 * (1 - k / 170) ** 1.6)))
    d.line((60, 99, 1020, 99), fill=(255, 245, 230, 70), width=2)
    f = font(BAR, 30)
    def sp(x, y, s, col):
        for c in s: d.text((x, y), c, font=f, fill=col); x += f.getlength(c) + 6
    sp(62, 114, "PIPOCA COM FEIJÃO", GOLD + (255,)); s_ = "SESSÃO 002"; w_ = sum(f.getlength(c) + 6 for c in s_) - 6
    sp(1020 - w_, 114, s_, PAPER + (150,))
    pim = Image.alpha_composite(pim, ov)
    fr[:170] = cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR); return fr
def base(): return topo(BASE.copy())
def rmask(w, h, r=24):
    m = np.zeros((h, w), np.float32)
    cv2.rectangle(m, (r, 0), (w - r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h - r), 1, -1)
    for cx_, cy_ in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)): cv2.circle(m, (cx_, cy_), r, 1, -1, cv2.LINE_AA)
    return m[..., None]
MQ = rmask(940, 940)
def cover(src, w, h, fx=0.5, fy=0.5, zoom=1.0):
    sh, sw = src.shape[:2]; ar = w / h
    if sw / sh > ar: cw, ch = int(sh * ar), sh
    else: cw, ch = sw, int(sw / ar)
    cw, ch = int(cw / zoom), int(ch / zoom)
    x0 = int(min(max(fx * sw - cw / 2, 0), sw - cw)); y0 = int(min(max(fy * sh - ch / 2, 0), sh - ch))
    return cv2.resize(src[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_AREA if cw > w else cv2.INTER_CUBIC)
def quadro(fr, img):
    x, y, w, h = FOTO; reg = fr[y:y + h, x:x + w].astype(np.float32)
    fr[y:y + h, x:x + w] = (img.astype(np.float32) * MQ + reg * (1 - MQ)).astype(np.uint8)
    return fr
FH = 1560
_y = np.arange(FH, dtype=np.float32)[:, None]; _x = np.arange(W, dtype=np.float32)[None, :]
FULLA = (np.clip((FH - _y) / 480, 0, 1) ** 1.4 * (1 - 0.5 * np.clip(1 - _y / 260, 0, 1)) * (1 - 0.45 * (np.abs(_x - 540) / 540) ** 2.5))[..., None].astype(np.float32)
def cheia(img_full):
    fr = np.empty((H, W, 3), np.float32); fr[:] = np.array([14, 11, 12], np.float32)
    fr[:FH] = img_full.astype(np.float32) * FULLA + fr[:FH] * (1 - FULLA)
    return fr.astype(np.uint8)
def pil(fr, fn):
    pim = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA'); ov = Image.new('RGBA', pim.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov), ov); pim = Image.alpha_composite(pim, ov)
    return cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR)
def rotulo(fr, txt, t, t0, cy=222):
    prog = min(1, max(0, (t - t0) / 0.5))
    if prog <= 0: return fr
    n = int(math.ceil(prog * len(txt)))
    return GA.pill(fr, 540, cy, txt[:n] if prog < 1 else txt, a=1.0, size=34)
def selo(fr, txt, x=100, y=1120, a=1.0):
    def dr(d, im):
        f = font(BAR, 30); tw = d.textlength(txt, font=f)
        d.rounded_rectangle((x, y, x + tw + 64, y + 50), radius=25, fill=(243, 236, 226, int(235 * a)))
        d.ellipse((x + 20, y + 20, x + 30, y + 30), fill=RED + (int(255 * a),)); d.text((x + 40, y + 8), txt, font=f, fill=RED + (int(255 * a),))
    return pil(fr, dr)
def credito(fr, txt, y=1202, right=True):
    def dr(d, im):
        f = font(INTR, 21); tw = d.textlength(txt, font=f); d.text(((1010 - tw) if right else (W - tw) / 2, y), txt, font=f, fill=(200, 188, 165, 170))
    return pil(fr, dr)
def badge(fr, lab, val, a=1.0, x2=986, y1=282, pulse=0.0):
    def dr(d, im):
        fv = font(FRA, int(60 * (1 + 0.12 * pulse)), 800); fl = font(BAR, 28)
        wl = max(d.textlength(val, font=fv), d.textlength(lab, font=fl)) + 52; x1 = x2 - wl
        d.rounded_rectangle((x1, y1, x2, y1 + 112), radius=22, fill=(18, 13, 11, int(220 * a)))
        d.text((x1 + 24, y1 + 12), lab, font=fl, fill=GOLD + (int(255 * a),)); d.text((x1 + 24, y1 + 40), val, font=fv, fill=PAPER + (int(255 * a),))
    return pil(fr, dr)

# ---------------- trechos de filme e imagens ----------------
def ler(p, maxh=760):
    cap = cv2.VideoCapture(p); fs = []
    while True:
        ok, f = cap.read()
        if not ok: break
        rows = np.where(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).mean(1) > 14)[0]
        if len(rows) > 10 and rows[-1] - rows[0] < f.shape[0] - 8: f = f[rows[0]:rows[-1] + 1]
        if f.shape[0] > maxh: f = cv2.resize(f, (int(f.shape[1] * maxh / f.shape[0]), maxh), interpolation=cv2.INTER_AREA)
        fs.append(f)
    return fs
CL = {k: ler(f'/home/claude/video2/trailers/clips/{k}.mp4') for k in ['alan', 'braquio', 'abraco', 'cabelo', 'lago', 'pe', 'avenida']}
IM = {k: cv2.imread(f'/home/claude/video2/img/{k}.png') for k in ['familia', 'maratona', 'carminha', 'trex', 'capitao']}
DFR = cv2.imread('/home/claude/video2/banco/dorama_frame.jpg')
IM['familia_tv'] = cv2.imread('/home/claude/video2/img/familia_tv.png')
IM.update({k: cv2.imread(f'/home/claude/video2/banco/{k}.jpg') for k in ['navio', 'tv', 'netflix', 'projac', 'myeongdong', 'lotte', 'estaleiro']})
def clipf(k, t, t0, rate=0.75):
    fs = CL[k]; p = min(len(fs) - 1.0, max(0.0, (t - t0) * FPS * rate)); n = int(p); a = p - n
    if a > 0.05 and n + 1 < len(fs):
        f2 = fs[n + 1] if fs[n + 1].shape == fs[n].shape else cv2.resize(fs[n + 1], (fs[n].shape[1], fs[n].shape[0]))
        return cv2.addWeighted(fs[n], 1 - a, f2, a, 0)
    return fs[n]

# ---------------- mapa ----------------
mp = cv2.imread('/home/claude/truman/real/mapa.png'); MH, MW = mp.shape[:2]
land = (mp[..., 2].astype(int) - mp[..., 0].astype(int)) > -8
mapc = np.zeros_like(mp); mapc[:] = (16, 18, 23); mapc[land] = (70, 82, 92)
edges = cv2.Canny(land.astype(np.uint8) * 255, 50, 150); mapc[edges > 0] = (110, 130, 145)
def geo(lon, lat): return ((lon + 180) / 360 * MW - 95, (90 - lat) / 180 * MH + 12)
_r = np.random.default_rng(7); PTS = []
while len(PTS) < 160:
    x_, y_ = int(_r.uniform(0, MW)), int(_r.uniform(MH * 0.08, MH * 0.75))
    if land[y_, x_] and not any(abs(x_ - p[0]) + abs(y_ - p[1]) < 70 for p in PTS): PTS.append((x_, y_, _r.uniform(0, 1)))
PTS.sort(key=lambda p: p[2])
CHINA = geo(104, 35); KOREA = geo(127.8, 36.4)
def mapa(t, n_on, cx, cy, size, pins=()):
    x, y, w, h = FOTO; s = size
    M = np.float32([[w / s, 0, -(cx - s / 2) * w / s], [0, w / s, -(cy - s / 2) * w / s]])
    z = cv2.warpAffine(mapc, M, (w, h), flags=cv2.INTER_AREA if s > w else cv2.INTER_LINEAR, borderValue=(16, 18, 23))
    for k, (px, py, _) in enumerate(PTS):
        a = min(1, max(0, n_on - k))
        if a <= 0: continue
        qx, qy = int((px - (cx - s / 2)) * w / s), int((py - (cy - s / 2)) * w / s)
        if 0 <= qx < w and 0 <= qy < h:
            cv2.circle(z, (qx, qy), int(9 * a + 2), (60, 196, 240), -1, cv2.LINE_AA)
            cv2.circle(z, (qx, qy), int(20 * a), (60, 196, 240), 1, cv2.LINE_AA)
    for (gx, gy, nome, t1) in pins:
        if t < t1: continue
        qx, qy = int((gx - (cx - s / 2)) * w / s), int((gy - (cy - s / 2)) * w / s); ph = ((t - t1) * 1.4) % 1
        cv2.circle(z, (qx, qy), int(14 + 60 * ph), (60, 60, 230), 3, cv2.LINE_AA); cv2.circle(z, (qx, qy), 14, (40, 40, 210), -1, cv2.LINE_AA)
        zi = Image.fromarray(cv2.cvtColor(z, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(zi)
        d.text((qx + 26, qy - 40), nome, font=font(BAR, 54), fill=GOLD, stroke_width=5, stroke_fill=(16, 13, 11))
        z = cv2.cvtColor(np.array(zi), cv2.COLOR_RGB2BGR)
    return z

# ---------------- animações (desenhadas em 940x940) ----------------
def canvas(): return Image.new('RGB', (940, 940), (13, 11, 10))
def tocv(im): return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
def ctext(d, y, s, f, fill, cx=470):
    w_ = d.textlength(s, font=f); d.text((cx - w_ / 2, y), s, font=f, fill=fill)
def anim_relatorio(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    for k in range(0, 940, 6): d.line((0, k, 940, k), fill=(42 + (k // 6) % 3 * 2, 26, 18))
    e = eo((t - t0) / 0.8); py = int(900 * (1 - e)) + 120; ang = -4 * (1 - e) - 2
    pg = Image.new('RGBA', (620, 760), (0, 0, 0, 0)); dp = ImageDraw.Draw(pg)
    dp.rectangle((0, 0, 619, 759), fill=(238, 230, 210, 255)); dp.rectangle((0, 0, 619, 90), fill=(225, 214, 188, 255))
    fm = font('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 30)
    dp.text((36, 28), "RELATÓRIO · 1994", font=fm, fill=(60, 45, 35, 255))
    dp.text((36, 120), "CONSELHO CONSULTIVO", font=font('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 24), fill=(90, 75, 60, 255))
    dp.text((36, 152), "CIÊNCIA E TECNOLOGIA", font=font('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 24), fill=(90, 75, 60, 255))
    for k in range(9): dp.rectangle((36, 220 + k * 50, 36 + [520, 480, 540, 300, 500, 460, 520, 380, 250][k], 232 + k * 50), fill=(175, 165, 145, 255))
    sa = min(1, max(0, (t - T(91) + 0.05) / 0.18))
    if sa > 0:
        st = Image.new('RGBA', (560, 170), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
        ds.rounded_rectangle((5, 5, 554, 164), radius=14, outline=(185, 30, 40, 230), width=8)
        f1 = font(BAR, 58); w_ = ds.textlength("PRESIDÊNCIA", font=f1); ds.text(((560 - w_) / 2, 18), "PRESIDÊNCIA", font=f1, fill=(185, 30, 40, 230))
        f2 = font(BAR, 36); w_ = ds.textlength("COREIA DO SUL", font=f2); ds.text(((560 - w_) / 2, 96), "COREIA DO SUL", font=f2, fill=(185, 30, 40, 210))
        sc = 1.6 - 0.6 * sa; st = st.resize((int(560 * sc), int(170 * sc))).rotate(9, expand=True, resample=Image.BICUBIC)
        pg.alpha_composite(st, ((620 - st.size[0]) // 2, 470 - st.size[1] // 2))
    pg = pg.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(pg, ((940 - pg.size[0]) // 2, py - 60), pg)
    return tocv(im)
def car(d, x, y, s, col):
    d.rounded_rectangle((x, y + 10 * s, x + 60 * s, y + 26 * s), radius=int(5 * s), fill=col)
    d.rounded_rectangle((x + 12 * s, y, x + 46 * s, y + 14 * s), radius=int(5 * s), fill=col)
    for wx in (x + 14 * s, x + 46 * s): d.ellipse((wx - 7 * s, y + 20 * s, wx + 7 * s, y + 34 * s), fill=(30, 26, 24))
def reel(d, cx, cy, r, ang, col=GOLD):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    for k in range(5):
        a = ang + k * 2 * math.pi / 5; hx, hy = cx + r * .56 * math.cos(a), cy + r * .56 * math.sin(a); hr = r * .2
        d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=(13, 11, 10))
    d.ellipse((cx - r * .18, cy - r * .18, cx + r * .18, cy + r * .18), fill=(13, 11, 10))
def anim_balanca(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    e = eo((t - t0) / 0.5); p1 = max(0, 1 - abs(t - T(116) - 0.1) / 0.3); p2 = max(0, 1 - abs(t - T(118) - 0.1) / 0.3)
    r = int(120 * e * (1 + 0.15 * p1)); reel(d, 235, 330, r, t * 1.5)
    ctext(d, 480, "1 FILME", font(BAR, 64), PAPER, 235)
    ctext(d, 280, "=", font(BAR, 140), GOLD, 470)
    tc = T(108); v = 1_500_000 * eo((t - tc) / (T(111) - tc + 0.2)) if t > tc else 0
    nshow = int(48 * v / 1_500_000)
    for k in range(nshow):
        rr, cc = divmod(k, 4); car(d, 560 + cc * 88, 560 - rr * 40, 1.25, (210 - 3 * rr, 60 + 2 * rr, 50))
    fv = font(FRA, int(78 * (1 + 0.12 * p2)), 800); ctext(d, 640, fmt(v), fv, PAPER, 705)
    ctext(d, 740, "CARROS HYUNDAI", font(BAR, 50), GOLD, 705)
    return tocv(im)
def claquete(d, x, y, s):
    d.rectangle((x, y + 14 * s, x + 70 * s, y + 60 * s), fill=(30, 28, 28), outline=PAPER, width=2)
    for k in range(4): d.polygon([(x + k * 18 * s, y + 14 * s), (x + (k * 18 + 9) * s, y), (x + (k * 18 + 18) * s, y), (x + (k * 18 + 9) * s, y + 14 * s)], fill=PAPER)
def nota(d, x, y, s):
    d.ellipse((x, y + 40 * s, x + 26 * s, y + 60 * s), fill=GOLD); d.ellipse((x + 40 * s, y + 34 * s, x + 66 * s, y + 54 * s), fill=GOLD)
    d.rectangle((x + 22 * s, y, x + 27 * s, y + 50 * s), fill=GOLD); d.rectangle((x + 62 * s, y - 6 * s, x + 67 * s, y + 44 * s), fill=GOLD)
    d.polygon([(x + 22 * s, y), (x + 67 * s, y - 6 * s), (x + 67 * s, y + 6 * s), (x + 22 * s, y + 12 * s)], fill=GOLD)
def tv(d, x, y, s):
    d.rounded_rectangle((x, y, x + 76 * s, y + 56 * s), radius=int(8 * s), fill=(60, 52, 48), outline=PAPER, width=2)
    d.rectangle((x + 8 * s, y + 8 * s, x + 58 * s, y + 48 * s), fill=(120, 170, 210))
    d.line((x + 26 * s, y, x + 16 * s, y - 16 * s), fill=PAPER, width=2); d.line((x + 46 * s, y, x + 58 * s, y - 16 * s), fill=PAPER, width=2)
def anim_fabrica(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    for k in range(0, 940, 6): d.line((0, k, 940, k), fill=(20, 17, 16))
    d.rectangle((40, 620, 900, 650), fill=(70, 62, 58)); off = (t * 120) % 60
    for k in range(-1, 16): d.line((40 + k * 60 + off, 620, 40 + k * 60 + off - 20, 650), fill=(45, 40, 37), width=4)
    for k in range(3): d.ellipse((70 + k * 380, 640, 110 + k * 380, 680), fill=(50, 45, 42))
    # máquina carimbando "EXPORTAÇÃO"
    d.rectangle((600, 360, 800, 470), fill=(60, 50, 46), outline=GOLD, width=3); ctext(d, 392, "EXPORTAÇÃO", font(BAR, 40), GOLD, 700)
    ph = (t * 1.1) % 1; ry = 470 + int(70 * max(0, math.sin(ph * math.pi)) ** 3)
    d.rectangle((690, 470, 710, ry), fill=(120, 110, 100))
    icons = [claquete, nota, tv]; hi = None
    if t > T(139) - 0.1: hi = 0
    if t > T(140) - 0.1: hi = 1
    if t > T(142) - 0.1: hi = 2
    if t > T(143): hi = None
    for k in range(9):
        x = 40 + ((t - t0) * 120 + k * 160) % 1100 - 120; s = 1.3
        fn = icons[k % 3]
        if hi is not None and k % 3 == hi: s = 1.7
        fn(d, x, 610 - 66 * s, s)
        if x > 690: d.rounded_rectangle((x - 6, 618 - 82 * s, x + 96 * s, 610 - 66 * s - 6), radius=6, outline=GOLD, width=2)
    if t > T(135) - 0.1:
        a = eo((t - T(135) + 0.1) / 0.3)
        f = font(BAR, 44); txt = "GOVERNO DA COREIA DO SUL"; w_ = d.textlength(txt, font=f)
        d.rounded_rectangle((470 - w_ / 2 - 30, 110, 470 + w_ / 2 + 30, 180), radius=14, fill=tuple(int(c * a + 13 * (1 - a)) for c in (190, 30, 40)))
        d.text((470 - w_ / 2, 120), txt, font=f, fill=tuple(int(c * a + 13 * (1 - a)) for c in (255, 245, 235)))
    return tocv(im)
def anim_formato(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    fl = font(BAR, 56); fs = font(BAR, 36)
    # dorama
    a = eo((t - t0 - 0.2) / 0.4)
    if a > 0:
        d.text((60, 90), "DORAMA", font=fl, fill=GOLD)
        n = int(20 * eo((t - T(160)) / (T(163) - T(160) + 0.3)))
        for k in range(n): d.rounded_rectangle((60 + k * 30, 170, 84 + k * 30, 230), radius=6, fill=GOLD if k < 12 else (150, 118, 40))
        if n >= 12: d.text((60, 236 - 2), "", font=fs)
        if n: d.text((60 + n * 30 + 14, 176), ("12 A 20" if n >= 20 else str(n)), font=font(FRA, 44, 800), fill=PAPER)
        if t > T(165) - 0.1: d.rounded_rectangle((60, 262, 340, 318), radius=28, fill=(190, 30, 40)); d.text((84, 268), "1 TEMPORADA", font=fs, fill=(255, 245, 235))
        if t > T(167) - 0.1: d.rounded_rectangle((360, 262, 760, 318), radius=28, outline=PAPER, width=3); d.text((386, 268), "COMEÇO · MEIO · FIM", font=fs, fill=PAPER)
        if t > T(181) - 0.1:
            b = eo((t - T(181) + 0.1) / 0.3); d.rounded_rectangle((60, 340, 420, 396), radius=28, fill=tuple(int(c * b + 13 * (1 - b)) for c in GOLD)); d.text((84, 346), "ACABA NO FIM DE SEMANA", font=fs, fill=INK)
    if t > T(171) - 0.1:
        d.text((60, 470), "NOVELA", font=fl, fill=(200, 190, 175))
        n = int(151 * eo((t - T(171)) / (T(177) - T(171) + 0.3)))
        for k in range(min(n,150)):
            rr, cc = divmod(k, 30); d.rectangle((60 + cc * 27, 550 + rr * 34, 80 + cc * 27, 574 + rr * 34), fill=(150, 140, 130))
        if n: d.text((60, 550 + ((min(n,150) - 1) // 30 + 1) * 34 + 14), f"{min(n,150)}{'+' if n >= 150 else ''} CAPÍTULOS", font=font(FRA, 48, 800), fill=PAPER)
    return tocv(im)
def anim_netflix(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    if t > T(222) - 0.1:
        a = eo((t - T(222) + 0.1) / 0.3); f = font(BAR, 48); txt = "NETFLIX · 2023"; w_ = d.textlength(txt, font=f)
        d.rounded_rectangle((470 - w_ / 2 - 30, 200, 470 + w_ / 2 + 30, 272), radius=14, fill=tuple(int(c * a + 13 * (1 - a)) for c in (190, 30, 40)))
        d.text((470 - w_ / 2, 210), txt, font=f, fill=(255, 245, 235))
    tc = T(227) - 0.1; v = 2_500_000_000 * eo((t - tc) / (T(229) - tc + 0.3)) if t > tc else 0
    if t > tc:
        p = max(0, 1 - abs(t - T(231) - 0.2) / 0.3)
        ctext(d, 380, "US$ " + fmt(v // 1_000_000 * 1_000_000), font(FRA, int(86 * (1 + 0.08 * p)), 800), GOLD)
    if t > T(233) - 0.1: ctext(d, 520, "EM CONTEÚDO COREANO", font(BAR, 54), PAPER)
    return tocv(im)
def casa(d, x, y, s, col):
    d.polygon([(x, y + 40 * s), (x + 50 * s, y), (x + 100 * s, y + 40 * s)], fill=col)
    d.rectangle((x + 12 * s, y + 40 * s, x + 88 * s, y + 110 * s), fill=col); d.rectangle((x + 40 * s, y + 70 * s, x + 60 * s, y + 110 * s), fill=(13, 11, 10))
def pessoa(d, x, y, s, col):
    d.ellipse((x + 30 * s, y, x + 70 * s, y + 40 * s), fill=col); d.pieslice((x + 5 * s, y + 46 * s, x + 95 * s, y + 160 * s), 180, 360, fill=col)
    d.rectangle((x + 5 * s, y + 103 * s, x + 95 * s, y + 130 * s), fill=col)
def anim_casas(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    mul = t > T(264) - 0.15
    if not mul:
        if t > T(236) - 0.1:
            for k in range(5):
                a = eo((t - T(236) - 0.08 * k + 0.1) / 0.3)
                if a <= 0: continue
                lit = k == 2 and t > T(249) - 0.05
                casa(d, 60 + k * 168, 300 - int(40 * (1 - a)), 1.4, GOLD if lit else (90, 82, 76))
            if t > T(249) - 0.05: ctext(d, 520, "1 EM CADA 5 LARES", font(BAR, 64), PAPER)
        if t > T(257) - 0.1:
            a = eo((t - T(257) + 0.1) / 0.3); f = font(BAR, 58); txt = "+30% EM UM ANO"; w_ = d.textlength(txt, font=f)
            d.rounded_rectangle((470 - w_ / 2 - 30, 640, 470 + w_ / 2 + 30, 724), radius=16, fill=tuple(int(c * a + 13 * (1 - a)) for c in (190, 30, 40)))
            d.text((470 - w_ / 2, 652), txt, font=f, fill=(255, 245, 235))
    else:
        for k in range(4):
            a = eo((t - T(264) - 0.08 * k) / 0.3)
            lit = k == 1 and t > T(267) - 0.1
            if a > 0: pessoa(d, 110 + k * 190, 300 - int(40 * (1 - a)), 1.5, GOLD if lit else (90, 82, 76))
        if t > T(267) - 0.1: ctext(d, 580, "1 EM CADA 4 MULHERES", font(BAR, 64), PAPER)
    return tocv(im)
def anim_espelho(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    def linha(y, a, pais, ano, alvo):
        if a <= 0: return
        col = tuple(int(c * a + 13 * (1 - a)) for c in PAPER); g = tuple(int(c * a + 13 * (1 - a)) for c in GOLD)
        d.text((60, y), pais, font=font(BAR, 64), fill=col); d.text((60, y + 72), ano, font=font(BAR, 40), fill=g)
        d.line((470, y + 50, 660, y + 50), fill=g, width=6); d.polygon([(660, y + 34), (690, y + 50), (660, y + 66)], fill=g)
        d.text((710, y + 12), alvo, font=font(BAR, 64), fill=col)
    linha(200, eo((t - T(274) + 0.1) / 0.35), "COREIA", "HOJE · DORAMA", "MUNDO")
    linha(520, eo((t - T(283) + 0.1) / 0.35), "BRASIL", "1976 · NOVELA", "MUNDO")
    if t > T(279): ctext(d, 400, "=", font(BAR, 110), GOLD)
    return tocv(im)
CARD = cv2.imread('/home/claude/video2/img/card.png', cv2.IMREAD_UNCHANGED)
def anim_acervo(t, t0):
    im = canvas(); c = Image.open('/home/claude/video2/img/card.png').convert('RGBA')
    d0 = ImageDraw.Draw(c)
    # esconde título, subtítulo coreano e nota do IMDb: o filme fica em mistério
    bgc = c.getpixel((300, 140)); d0.rectangle((10, 112, 342, 172), fill=bgc)
    s = 1.6; c = c.resize((int(c.size[0] * s), int(c.size[1] * s)), Image.LANCZOS)
    pic = Image.new('RGBA', (300, 70), (0, 0, 0, 0)); dp = ImageDraw.Draw(pic)
    dp.rounded_rectangle((0, 0, 299, 69), radius=10, fill=(240, 196, 60, 255))
    for xx_ in (0, 299): dp.ellipse((xx_ - 12, 23, xx_ + 12, 47), fill=(0, 0, 0, 0))
    f = font(BAR, 50); w_ = dp.textlength("???", font=f); dp.text(((300 - w_) / 2, 6), "???", font=f, fill=INK)
    c.alpha_composite(pic, (int(20 * s), int(114 * s)))
    e = eo((t - t0) / 0.5); y0 = 16 + int(60 * (1 - e))
    im.paste(c, ((940 - c.size[0]) // 2, y0), c)
    return tocv(im)
def anim_pergunta(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    ws = ["Você", "é", "time", "novela", "ou", "time", "dorama?"]; ts = [T(344 + k) for k in range(7)]
    f = font(FRA, 88, 700); fi = font(FRA, 88, 700)
    lines = [ws[:4], ws[4:]]; y = 200; k = 0
    for ln in lines:
        x = 60
        for w_ in ln:
            a = min(1, max(0, (t - ts[k] + 0.06) / 0.16)); col = GOLD if w_ in ("novela", "dorama?") else PAPER
            if a > 0: d.text((x, y + int(16 * (1 - a))), w_, font=f, fill=tuple(int(cc * a + 13 * (1 - a)) for cc in col))
            x += d.textlength(w_ + ' ', font=f); k += 1
        y += 110
    tb = ts[-1] + 0.35
    for j, (txt, bg, fg) in enumerate([("TIME NOVELA", (190, 30, 40), (255, 245, 235)), ("TIME DORAMA", (243, 236, 226), INK)]):
        a = eo((t - tb - 0.18 * j) / 0.3)
        if a <= 0: continue
        sc = 0.8 + 0.2 * a; bw, bh = int(380 * sc), int(100 * sc); cx = 250 + j * 440
        d.rounded_rectangle((cx - bw // 2, 560 - bh // 2, cx + bw // 2, 560 + bh // 2), radius=bh // 2, fill=bg)
        ctext(d, 560 - int(30 * sc), txt, font(BAR, int(56 * sc)), fg, cx)
    if t > tb + 0.4: ctext(d, 650, "responde aqui nos comentários ↓", font(INTR, 30), (200, 190, 175))
    return tocv(im)

# ---------------- preenchimento: miniaturas reais de Pousando no Amor ----------------
THB = [cv2.imread(f'/home/claude/video2/trailers/{l.strip()}') for l in open('/home/claude/video2/trailers/thumbs/ok.txt')]
THB = [t_ for t_ in THB if t_ is not None]
def thumb_pil(k, w, h, poster=False):
    src = THB[k % len(THB)]; return Image.fromarray(cv2.cvtColor(cover(src, w, h), cv2.COLOR_BGR2RGB))
FAM = IM['familia']
def anim_formato(t, t0):
    im = canvas(); d = ImageDraw.Draw(im); fl = font(BAR, 54); fs = font(BAR, 34)
    a = eo((t - t0 - 0.2) / 0.4)
    if a > 0:
        d.text((40, 24), "DORAMA", font=fl, fill=GOLD)
        n = int(20 * eo((t - T(160) + 0.1) / (T(163) - T(160) + 0.3)))
        pass
        for k in range(20):
            r_, c_ = divmod(k, 5); x, y = 40 + c_ * 174, 100 + r_ * 104
            if k < n:
                tb = thumb_pil(k, 164, 94); im.paste(tb, (x, y))
                if k >= 12: d.rectangle((x, y, x + 163, y + 93), outline=(150, 118, 40), width=3)
                f2 = font(BAR, 26); d.text((x + 8, y + 62), f"EP {k + 1}", font=f2, fill=(255, 250, 240), stroke_width=3, stroke_fill=(0, 0, 0))
            else: d.rectangle((x, y, x + 163, y + 93), outline=(45, 38, 34), width=2)
        if t > T(165) - 0.1:  # uma temporada: colchete abraçando todos os episódios
            q = eo((t - T(165) + 0.1) / 0.4); xe = 40 + (870 - 40) * q
            d.line((40, 520, xe, 520), fill=GOLD, width=5); d.line((40, 505, 40, 520), fill=GOLD, width=5)
            if q >= 1: d.line((870, 505, 870, 520), fill=GOLD, width=5)
        if t > T(167) - 0.1:  # começo, meio e fim: primeiro, do meio e último acendem em sequência
            for j, (kk, tt) in enumerate(((0, T(167)), (9, T(168) if len(WD) > 168 else T(167) + 0.3), (19, T(170) if len(WD) > 170 else T(167) + 0.6))):
                if t > tt - 0.1:
                    r_, c_ = divmod(kk, 5); x, y = 40 + c_ * 174, 100 + r_ * 104
                    d.rectangle((x - 4, y - 4, x + 167, y + 97), outline=((90, 200, 110), GOLD, (220, 60, 70))[j], width=6)
    if t > T(171) - 0.1:
        d.text((40, 610), "NOVELA", font=fl, fill=(200, 190, 175))
        n = int(151 * eo((t - T(171)) / (T(177) - T(171) + 0.3))); nn = min(n, 150)
        mini = Image.fromarray(cv2.cvtColor(cover(FAM, 25, 24, .55, .5), cv2.COLOR_BGR2RGB))
        for k in range(nn):
            r_, c_ = divmod(k, 30); x, y = 40 + c_ * 29, 680 + r_ * 30; im.paste(mini, (x, y))
        if n: d.text((40, 840), f"{nn}{'+' if n >= 150 else ''}", font=font(FRA, 56, 800), fill=PAPER)
    if t > T(181) - 0.1:
        b = eo((t - T(181) + 0.1) / 0.3)  # calendário: sábado e domingo
        for j, dia in enumerate(("SÁB", "DOM")):
            x = 300 + j * 180; y = 230 + int(30 * (1 - b))
            d.rounded_rectangle((x, y, x + 160, y + 170), radius=16, fill=(243, 236, 226))
            d.rounded_rectangle((x, y, x + 160, y + 48), radius=16, fill=(190, 30, 40)); d.rectangle((x, y + 30, x + 160, y + 48), fill=(190, 30, 40))
            ctext(d, y + 4, dia, font(BAR, 38), (255, 245, 235), x + 80); ctext(d, y + 62, ("✓"), font('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 80), (40, 140, 70), x + 80)
    return tocv(im)
def anim_netflix(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    for row, (y, sp, k0) in enumerate(((30, -60, 0), (650, 55, 11))):
        off = (t - t0) * sp
        for k in range(-1, 8):
            x = int(k * 170 + off % 170) - 60; tb = thumb_pil(k0 + (k - int(off // 170)) % 15, 156, 230)
            tb = Image.blend(tb, Image.new('RGB', tb.size, (13, 11, 10)), 0.35); im.paste(tb, (x, y))
    g = Image.new('RGBA', (940, 940), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    for k in range(60): dg.rectangle((0, 270 + k, 940, 271 + k), fill=(13, 11, 10, int(255 * k / 60)))
    dg.rectangle((0, 330, 940, 600), fill=(13, 11, 10, 255))
    for k in range(50): dg.rectangle((0, 600 + k, 940, 601 + k), fill=(13, 11, 10, int(255 * (1 - k / 50))))
    im = Image.alpha_composite(im.convert('RGBA'), g).convert('RGB'); d = ImageDraw.Draw(im)
    if t > T(222) - 0.1:
        a = eo((t - T(222) + 0.1) / 0.3); f = font(BAR, 46); txt = "NETFLIX · 2023"; w_ = d.textlength(txt, font=f)
        d.rounded_rectangle((470 - w_ / 2 - 30, 320, 470 + w_ / 2 + 30, 390), radius=14, fill=tuple(int(c * a + 13 * (1 - a)) for c in (190, 30, 40)))
        d.text((470 - w_ / 2, 329), txt, font=f, fill=(255, 245, 235))
    tc = T(227) - 0.1; v = 2_500_000_000 * eo((t - tc) / (T(229) - tc + 0.3)) if t > tc else 0
    if t > tc:
        p = max(0, 1 - abs(t - T(231) - 0.2) / 0.3)
        ctext(d, 420, "US$ " + fmt(v // 1_000_000 * 1_000_000), font(FRA, int(84 * (1 + 0.08 * p)), 800), GOLD)
    if t > T(233) - 0.1: ctext(d, 540, "EM CONTEÚDO COREANO", font(BAR, 52), PAPER)
    return tocv(im)
def anim_casas(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    mul = t > T(264) - 0.15
    if not mul:
        if t > T(236) - 0.1:
            for k in range(5):
                a = eo((t - T(236) - 0.08 * k + 0.1) / 0.3)
                if a <= 0: continue
                lit = k == 2 and t > T(249) - 0.05; x, y = 30 + k * 178, 230 - int(40 * (1 - a)); s = 1.7
                casa(d, x, y, s, GOLD if lit else (90, 82, 76))
                if lit:  # a janela vira uma tela de dorama
                    tb = thumb_pil(26, 100, 62); im.paste(tb, (int(x + 35), int(y + 82)))
            if t > T(249) - 0.05: ctext(d, 440, "1 EM CADA 5 LARES", font(BAR, 70), PAPER)
            if t > T(249) - 0.05: ctext(d, 518, "COM INTERNET", font(BAR, 40), (170, 160, 150))
        if t > T(257) - 0.1:  # gráfico de crescimento
            a = eo((t - T(257) + 0.1) / 0.6)
            d.rectangle((200, 860 - 140, 380, 860), fill=(90, 82, 76)); d.rectangle((560, 860 - int(182 * a), 740, 860), fill=(190, 30, 40))
            ctext(d, 868, "ANTES", font(BAR, 32), (170, 160, 150), 290); ctext(d, 868, "1 ANO DEPOIS", font(BAR, 32), PAPER, 650)
            if a > 0.9: ctext(d, 860 - 182 - 74, "+30%", font(FRA, 64, 800), GOLD, 650)
    else:
        for k in range(4):
            a = eo((t - T(264) - 0.08 * k) / 0.3)
            lit = k == 1 and t > T(267) - 0.1
            if a > 0: pessoa(d, 40 + k * 225, 200 - int(40 * (1 - a)), 2.0, GOLD if lit else (90, 82, 76))
        if t > T(267) - 0.1: ctext(d, 600, "1 EM CADA 4 MULHERES", font(BAR, 76), PAPER)
    return tocv(im)
MAPMINI = None
def anim_espelho(t, t0):
    global MAPMINI
    if MAPMINI is None:
        z = mapa(0, 160, MW * .5, MH * .42, MW * .9); MAPMINI = Image.fromarray(cv2.cvtColor(cv2.resize(z, (330, 330))[70:250], cv2.COLOR_BGR2RGB))
    im = canvas(); d = ImageDraw.Draw(im)
    def linha(y, a, img, pais, ano):
        if a <= 0: return
        yy_ = y + int(30 * (1 - a))
        im.paste(img, (40, yy_)); im.paste(MAPMINI, (570, yy_))
        g = GOLD; d.line((390, yy_ + 90, 520, yy_ + 90), fill=g, width=6); d.polygon([(520, yy_ + 72), (552, yy_ + 90), (520, yy_ + 108)], fill=g)
        d.text((40, yy_ + 190), pais, font=font(BAR, 58), fill=PAPER); d.text((40 + d.textlength(pais + '  ', font=font(BAR, 58)), yy_ + 204), ano, font=font(BAR, 38), fill=GOLD)
    car_ = Image.fromarray(cv2.cvtColor(cover(IM['projac'], 330, 180, .5, .5), cv2.COLOR_BGR2RGB))
    cor_ = Image.fromarray(cv2.cvtColor(cover(IM['myeongdong'], 330, 180, .5, .45), cv2.COLOR_BGR2RGB))
    linha(40, eo((t - T(274) + 0.1) / 0.35), cor_, "SEUL", "HOJE")
    linha(500, eo((t - T(283) + 0.1) / 0.35), car_, "RIO", "1976")
    if t > T(279): ctext(d, 340, "=", font(BAR, 120), GOLD)
    return tocv(im)
def anim_pergunta(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    ws = ["Você", "é", "time", "novela", "ou", "time", "dorama?"]; ts = [T(344 + k) for k in range(7)]
    f = font(FRA, 76, 700); lines = [ws[:4], ws[4:]]; y = 30; k = 0
    for ln in lines:
        x = 470 - d.textlength(' '.join(ln), font=f) / 2
        for w_ in ln:
            a = min(1, max(0, (t - ts[k] + 0.06) / 0.16)); col = GOLD if w_ in ("novela", "dorama?") else PAPER
            if a > 0: d.text((x, y + int(16 * (1 - a))), w_, font=f, fill=tuple(int(cc * a + 13 * (1 - a)) for cc in col))
            x += d.textlength(w_ + ' ', font=f); k += 1
        y += 92
    for j, (key, tt) in enumerate((('carminha', ts[3]), ('capitao', ts[6]))):
        a = eo((t - tt + 0.05) / 0.35)
        if a <= 0: continue
        src = IM['tv'] if j == 0 else DFR; tl_ = Image.fromarray(cv2.cvtColor(cover(src, 410, 400, .5 if j == 0 else .52, .4, 1.0 + 0.03 * (t - tt)), cv2.COLOR_BGR2RGB))
        x = 40 + j * 450; y_ = 230 + int(40 * (1 - a))
        msk = Image.new('L', tl_.size, 0); ImageDraw.Draw(msk).rounded_rectangle((0, 0, 409, 399), radius=20, fill=int(255 * a)); im.paste(tl_, (x, y_), msk)
        d.rounded_rectangle((x, y_, x + 409, y_ + 399), radius=20, outline=(190, 30, 40) if j == 0 else PAPER, width=4)
    tb = ts[-1] + 0.35
    for j, (txt, bg, fg) in enumerate([("TIME NOVELA", (190, 30, 40), (255, 245, 235)), ("TIME DORAMA", (243, 236, 226), INK)]):
        a = eo((t - tb - 0.18 * j) / 0.3)
        if a <= 0: continue
        sc = 0.8 + 0.2 * a; bw, bh = int(380 * sc), int(96 * sc); cx = 245 + j * 450
        d.rounded_rectangle((cx - bw // 2, 700 - bh // 2, cx + bw // 2, 700 + bh // 2), radius=bh // 2, fill=bg)
        ctext(d, 700 - int(30 * sc), txt, font(BAR, int(56 * sc)), fg, cx)
    if t > tb + 0.4: ctext(d, 790, "responde aqui nos comentários ↓", font(INTR, 30), (200, 190, 175))
    return tocv(im)


_fab_old = anim_fabrica
def anim_fabrica(t, t0):
    base_ = Image.fromarray(cv2.cvtColor(_fab_old(t, t0), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(base_)
    d.rectangle((0, 205, 940, 345), fill=(24, 20, 19)); off = (t - t0) * 70
    for k in range(-1, 9):
        x = int(k * 150 - off % 150); tb = thumb_pil(20 + (k + int(off // 150)) % 10, 136, 96); base_.paste(tb, (x + 7, 227))
    for k in range(-1, 40):
        x = int(k * 30 - (off % 30))
        d.rectangle((x + 8, 211, x + 20, 220), fill=(13, 11, 10)); d.rectangle((x + 8, 330, x + 20, 339), fill=(13, 11, 10))
    return tocv(base_)


def anim_balanca(t, t0):
    im = canvas(); d = ImageDraw.Draw(im)
    ph = Image.fromarray(cv2.cvtColor(cover(IM['navio'], 940, 430, .5, .55, 1.0 + 0.04 * (t - t0) / 7), cv2.COLOR_BGR2RGB))
    tc = t0 + 0.3; show = t > tc - 0.3
    a = eo((t - tc + 0.3) / 0.5) if show else 0
    if a > 0:
        msk = Image.new('L', ph.size, int(255 * a)); im.paste(ph, (0, 0), msk)
        g = Image.new('RGBA', (940, 140), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
        for k in range(140): dg.line((0, k, 940, k), fill=(13, 11, 10, int(255 * (k / 140) ** 1.5)))
        im.paste(g, (0, 290), g)
    e = eo((t - t0) / 0.5); p1 = max(0, 1 - abs(t - T(116) - 0.1) / 0.3); p2 = max(0, 1 - abs(t - T(118) - 0.1) / 0.3)
    r = int(105 * e * (1 + 0.15 * p1)); reel(d, 220, 640, r, t * 1.5)
    ctext(d, 570, "=", font(BAR, 130), GOLD, 430)
    v = 1_500_000 * eo((t - tc) / 1.0) if t > tc else 0
    fv = font(FRA, int(84 * (1 + 0.12 * p2)), 800); ctext(d, 580, fmt(v), fv, PAPER, 690)
    return tocv(im)
_fab2 = anim_fabrica
_EST = None
def anim_fabrica(t, t0):
    global _EST
    if _EST is None: _EST = cover(IM['estaleiro'], 940, 940, .5, .5)
    a = _fab2(t, t0); m = (a.max(2) < 30).astype(np.float32)[..., None]
    bg = (_EST.astype(np.float32) * 0.28)
    return (a.astype(np.float32) * (1 - m) + np.maximum(a.astype(np.float32), bg) * m).astype(np.uint8)
def netflix_overlay(fr, t):
    if t > T(227) - 0.1:
        tc = T(227) - 0.1; v = 2_500_000_000 * eo((t - tc) / (T(229) - tc + 0.3)); p = max(0, 1 - abs(t - T(231) - 0.2) / 0.3)
        def dr(d, im_):
            f = font(FRA, int(92 * (1 + 0.06 * p)), 800); txt = "US$ " + fmt(v // 1_000_000 * 1_000_000); w_ = d.textlength(txt, font=f)
            d.rounded_rectangle((540 - w_ / 2 - 40, 960, 540 + w_ / 2 + 40, 1090), radius=26, fill=(18, 13, 11, 225))
            d.text((540 - w_ / 2, 972), txt, font=f, fill=GOLD + (255,))
            if False:
                f2 = font(BAR, 52); s2 = "EM CONTEÚDO COREANO"; w2 = d.textlength(s2, font=f2)
                d.rounded_rectangle((540 - w2 / 2 - 30, 1110, 540 + w2 / 2 + 30, 1180), radius=18, fill=(190, 30, 40, 235)); d.text((540 - w2 / 2, 1116), s2, font=f2, fill=(255, 245, 235, 255))
        fr = pil(fr, dr)
    return fr

def janela_bg():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle((150, 90, 790, 940), fill=(34, 28, 26)); d.rectangle((150, 90, 790, 110), fill=(52, 44, 40))
    return im
WIN = [(190 + c * 122, 150 + r * 128) for r in range(6) for c in range(5)]
_rw = np.random.default_rng(3); ORD = list(_rw.permutation(30))
def anim_casas(t, t0):
    tB, tC = T(257) - 0.15, T(264) - 0.15
    if t < tB:  # prédio: as janelas viram telas de dorama
        im = janela_bg(); d = ImageDraw.Draw(im)
        a0 = eo((t - t0) / 0.5)
        ta = T(245) - 0.1; nlit = 6 * eo((t - ta) / (T(249) - ta + 0.4)) if t > ta else 0
        lit = set(ORD[:int(nlit)])
        for k, (x, y) in enumerate(WIN):
            if k in lit:
                for yy2 in range(90):
                    c_ = int(150 + 70 * (1 - yy2 / 90)); d.line((x, y + yy2, x + 89, y + yy2), fill=(60, c_ - 30, 255))
                fl = 0.85 + 0.15 * math.sin(t * 9 + k)
                d.rectangle((x, y, x + 89, y + 89), fill=None, outline=(int(140 * fl), int(200 * fl), 255), width=3)
                d.ellipse((x + 30, y + 38, x + 58, y + 66), fill=(14, 14, 30)); d.pieslice((x + 14, y + 62, x + 74, y + 122), 180, 360, fill=(14, 14, 30))
                d.line((x + 45, y, x + 45, y + 89), fill=(34, 28, 26), width=4)
            else:
                d.rectangle((x, y, x + 89, y + 89), fill=(int(90 * a0), int(78 * a0), int(52 * a0)))
                d.line((x + 45, y, x + 45, y + 89), fill=(34, 28, 26), width=4)
        if t > ta:
            v = 20 * eo((t - ta) / (T(249) - ta + 0.4)); p = max(0, 1 - abs(t - T(249) - 0.3) / 0.3)
            f = font(FRA, int(150 * (1 + 0.1 * p)), 800); txt = f"{v:.0f}%"; w_ = d.textlength(txt, font=f)
            d.rounded_rectangle((470 - w_ / 2 - 40, 330, 470 + w_ / 2 + 40, 520), radius=30, fill=(13, 11, 10))
            d.text((470 - w_ / 2, 340), txt, font=f, fill=GOLD)
        return tocv(im)
    if t < tC:  # gráfico subindo +30%
        im = canvas(); d = ImageDraw.Draw(im)
        x0, y0, x1, y1 = 120, 760, 840, 300
        for k in range(5): d.line((x0, y0 - k * 115, x1, y0 - k * 115), fill=(40, 34, 32), width=2)
        d.text((x0 - 20, y0 + 20), "ANTES", font=font(BAR, 40), fill=(170, 160, 150)); d.text((x1 - 175, y0 + 20), "1 ANO DEPOIS", font=font(BAR, 40), fill=PAPER)
        e = eo((t - tB) / 1.6); pts = []
        for i in range(41):
            u = i / 40
            if u > e: break
            yv = 600 - 280 * (u ** 1.6) + 14 * math.sin(u * 19)
            pts.append((x0 + u * (x1 - x0), yv))
        if len(pts) > 1:
            d.polygon(pts + [(pts[-1][0], y0), (x0, y0)], fill=(60, 22, 24)); d.line(pts, fill=(220, 40, 50), width=8, joint='curve')
            px, py = pts[-1]; d.ellipse((px - 16, py - 16, px + 16, py + 16), fill=GOLD)
            ph = ((t - tB) * 1.4) % 1; rr = 18 + 30 * ph
            d.ellipse((px - rr, py - rr, px + rr, py + rr), outline=tuple(int(c * (1 - ph) + 20 * ph) for c in GOLD), width=4)
            v = 30 * e; f = font(FRA, 96, 800); txt = f"+{v:.0f}%"; w_ = d.textlength(txt, font=f)
            d.text((min(px - w_ / 2, 900 - w_), py - 130), txt, font=f, fill=GOLD)
        return tocv(im)
    # 100 mulheres, 25 acendem
    im = canvas(); d = ImageDraw.Draw(im)
    tl = T(267) - 0.1; n = int(25 * eo((t - tl) / 0.9)) if t > tl else 0
    for k in range(100):
        r_, c_ = divmod(k, 10); a = eo((t - tC - 0.006 * k) / 0.25)
        if a <= 0: continue
        x, y = 75 + c_ * 81, 300 + r_ * 62; col = GOLD if k < n else (80, 72, 66)
        s_ = 0.42 * a
        d.ellipse((x + 30 * s_ + 6, y, x + 70 * s_ + 6, y + 40 * s_), fill=col); d.pieslice((x + 5 * s_ + 6, y + 44 * s_, x + 95 * s_ + 6, y + 130 * s_), 180, 360, fill=col)
    if n:
        p = max(0, 1 - abs(t - tl - 0.9) / 0.3); f = font(FRA, int(120 * (1 + 0.1 * p)), 800); ctext(d, 60, f"{int(n)}%", f, GOLD)
    return tocv(im)


_CI = cv2.imread('/home/claude/video2/card/card3x.png', cv2.IMREAD_UNCHANGED)
_ys, _xs = np.where(_CI[..., 3] > 10); _CI = _CI[_ys.min():_ys.max() + 1, _xs.min():_xs.max() + 1]
CSC = 1380 / _CI.shape[0]; CW, CHh = int(_CI.shape[1] * CSC), 1380
_CR = cv2.resize(_CI, (CW, CHh), interpolation=cv2.INTER_AREA)
CBG = np.empty((H, W, 3), np.uint8); CBG[:] = BASE
def cardpos(px, py): return (W - CW) / 2 + px * CSC, 175 + py * CSC   # coordenadas do png 3x -> tela
def cena_card(t, t0):
    fr = CBG.copy().astype(np.float32)
    e = eo((t - t0) / 0.6); y0 = 175 + int(120 * (1 - e)); x0 = (W - CW) // 2
    a = _CR[..., 3:4].astype(np.float32) / 255 * e
    fr[y0:y0 + CHh, x0:x0 + CW] = _CR[..., :3].astype(np.float32) * a + fr[y0:y0 + CHh, x0:x0 + CW] * (1 - a)
    fr = fr.astype(np.uint8)
    def glow(fr, box, p):
        if p <= 0: return fr
        x1, y1 = cardpos(box[0], box[1]); x2, y2 = cardpos(box[2], box[3])
        g = np.zeros((H, W), np.float32); cv2.rectangle(g, (int(x1), int(y1)), (int(x2), int(y2)), 1, 6, cv2.LINE_AA)
        g = cv2.GaussianBlur(g, (0, 0), 9) * 3 * p + g * p
        col = np.array([60, 196, 240], np.float32)
        return np.clip(fr.astype(np.float32) + np.clip(g, 0, 1)[..., None] * col, 0, 255).astype(np.uint8)
    # ??? pulsa em "Quer saber"
    fr = glow(fr, (40, 300, 360, 440), max(0, 1 - abs(t - T(323) - 0.3) / 0.6))
    # Bastidores em "Tá no acervo", Onde assistir em "Confere o link"
    # zoom na sinopse em "Uma feiticeira..."
    z = 0.16 * (sm((t - T(311) + 0.2) / 0.7) - sm((t - T(323) + 0.4) / 0.6))
    if z > 0.002:
        cx, cy = cardpos(500, 690); M = np.float32([[1 + z, 0, -cx * z], [0, 1 + z, -cy * z]])
        fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if t > T(298) - 0.1:
        sx, sy = cardpos(420, 340); fr = selo(fr, 'SUGESTÃO DE ASSINANTE', int(sx), int(sy), eo((t - T(298) + 0.1) / 0.3))
    if t > T(336) - 0.1:
        fr = GA.pill(fr, 540, 1585, 'LINK NA BIO', a=eo((t - T(336) + 0.1) / 0.3), size=40)
    return fr


def container(w, h, col, icon):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=col + (255,))
    dk = tuple(int(c * 0.72) for c in col)
    for x in range(14, w - 10, 22): d.rectangle((x, 10, x + 8, h - 12), fill=dk + (255,))
    d.rectangle((0, 0, w - 1, 9), fill=dk + (255,)); d.rectangle((0, h - 10, w - 1, h - 1), fill=dk + (255,))
    d.rectangle((0, 0, w - 1, h - 1), outline=(20, 16, 14, 255), width=3)
    cx, cy = w // 2, h // 2; r = int(h * 0.36)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(18, 13, 11, 235))
    icon(d, cx, cy, r)
    return im
def ic_claq(d, cx, cy, r):
    s = r / 40; x, y = cx - 35 * s, cy - 30 * s; claquete(d, x, y, s)
def ic_nota(d, cx, cy, r):
    s = r / 40; nota(d, cx - 34 * s, cy - 26 * s, s)
def ic_tv(d, cx, cy, r):
    s = r / 40; tv(d, cx - 38 * s, cy - 20 * s, s)
CONT = [container(330, 190, (178, 34, 44), ic_claq), container(330, 190, (214, 160, 38), ic_nota), container(330, 190, (60, 92, 120), ic_tv)]
_FB = None
def cena_fabrica(t, t0):
    global _FB
    if _FB is None: _FB = (cover(IM['estaleiro'], W, FH, .5, .5).astype(np.float32) * 0.72).astype(np.uint8)
    z = 1.0 + 0.05 * (t - t0) / 5
    M = np.float32([[z, 0, -540 * (z - 1)], [0, z, -700 * (z - 1)]])
    fr = cheia(cv2.warpAffine(_FB, M, (W, FH)))
    pim = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA')
    slots = [(380, 980), (380 - 175, 790), (380 + 175, 790)]  # base, depois topo esq/dir... reorganizado abaixo
    slots = [(205, 980), (545, 980), (375, 790)]
    tts = [T(139), T(140), T(142)]
    for k in range(3):
        u = (t - tts[k] + 0.25) / 0.45
        if u <= 0: continue
        ytar = slots[k][1]; y = -220 + (ytar + 220) * min(1, eo(u))
        if u > 1: y = ytar - 14 * math.sin(min(1, (u - 1) * 2.2) * math.pi) * math.exp(-(u - 1) * 3)
        # cabo do guindaste enquanto desce
        if u < 1.2:
            dd = ImageDraw.Draw(pim); xc = slots[k][0] + 165; dd.line((xc, 0, xc, y), fill=(30, 26, 24, 255), width=5)
        pim.alpha_composite(CONT[k], (slots[k][0], int(y)))
    if t > T(146) - 0.15:  # carimbo de exportação sobre a pilha
        a = min(1, (t - T(146) + 0.15) / 0.18); sc = 1.5 - 0.5 * a
        st = Image.new('RGBA', (520, 130), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
        ds.rounded_rectangle((5, 5, 514, 124), radius=14, outline=(240, 196, 60, int(250 * a)), width=8)
        f = font(BAR, 76); w_ = ds.textlength("MADE IN KOREA", font=f); ds.text(((520 - w_) / 2, 18), "MADE IN KOREA", font=f, fill=(240, 196, 60, int(250 * a)))
        st = st.resize((int(520 * sc), int(130 * sc))).rotate(-8, expand=True, resample=Image.BICUBIC)
        pim.alpha_composite(st, (540 - st.size[0] // 2, 1010 - st.size[1] // 2))
    return cv2.cvtColor(np.array(pim.convert('RGB')), cv2.COLOR_RGB2BGR)


ANIMBG = np.empty((FH, W, 3), np.uint8); ANIMBG[:] = (10, 9, 8)
def full_anim(img940):
    big = cv2.resize(img940, (1080, 1080), interpolation=cv2.INTER_LINEAR)
    f = ANIMBG.copy(); f[230:1310] = (big.astype(np.float32) * FEATH + f[230:1310].astype(np.float32) * (1 - FEATH)).astype(np.uint8)
    return cheia(f)
_r = np.clip(np.minimum(np.arange(1080), 1079 - np.arange(1080)) / 90, 0, 1).astype(np.float32)
FEATH = (np.minimum(_r[:, None], _r[None, :]) ** 0.8)[..., None]

# ---------------- rodada 6: espelho, pergunta e mulheres ----------------
for _k in ['carminha_real', 'po_esp', 'tufao', 'po_perg']: CL[_k] = ler(f'/home/claude/video2/trailers/clips/{_k}.mp4')
def bandeira_br(d, x, y, w):
    h = int(w * 0.7); d.rectangle((x, y, x + w, y + h), fill=(0, 156, 59))
    d.polygon([(x + w * .08, y + h / 2), (x + w / 2, y + h * .1), (x + w * .92, y + h / 2), (x + w / 2, y + h * .9)], fill=(255, 223, 0))
    r = h * .26; d.ellipse((x + w / 2 - r, y + h / 2 - r, x + w / 2 + r, y + h / 2 + r), fill=(0, 39, 118))
def bandeira_kr(d, x, y, w):
    h = int(w * 0.67); d.rectangle((x, y, x + w, y + h), fill=(255, 255, 255))
    cx, cy, r = x + w / 2, y + h / 2, h * .25
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=(205, 46, 58)); d.pieslice((cx - r, cy - r, cx + r, cy + r), 0, 180, fill=(0, 71, 160))
    for (bx, by) in ((x + w * .12, y + h * .12), (x + w * .74, y + h * .12), (x + w * .12, y + h * .66), (x + w * .74, y + h * .66)):
        for k in range(3): d.rectangle((bx, by + k * h * .08, bx + w * .14, by + k * h * .08 + h * .045), fill=(0, 0, 0))
def cena_espelho(t, t0):
    fr = np.empty((H, W, 3), np.uint8); fr[:] = (12, 10, 11)
    hh = 780
    for j, (clip, tt, fx, y0) in enumerate((('po_esp', t0 + 0.2, .45, 0), ('carminha_real', T(283), .55, hh + 6))):
        a = eo((t - tt + 0.25) / 0.45)
        if a <= 0: continue
        img = cover(clipf(clip, t, tt - 0.25, .8), W, hh, fx, .5, 1.04 - 0.04 * min(1, (t - tt) / 3))
        dx = int((1 - a) * (W if j == 0 else -W))
        M = np.float32([[1, 0, dx], [0, 1, 0]]); img = cv2.warpAffine(img, M, (W, hh))
        fr[y0:y0 + hh] = img
    fr[hh - 2:hh + 8] = (60, 196, 240)
    def dr(d, im):
        if t > t0 + 0.3: bandeira_kr(d, 60, 640, 120)
        if t > T(283) - 0.1: bandeira_br(d, 60, 1420 - 30, 120)
        if t > T(279) - 0.1:
            a = eo((t - T(279) + 0.1) / 0.3); r = int(70 * (0.6 + 0.4 * a))
            d.ellipse((540 - r, hh + 3 - r, 540 + r, hh + 3 + r), fill=(240, 196, 60, int(255 * a)))
            bw, bh, gap = int(r * 0.95), max(6, int(r * 0.2)), int(r * 0.22)
            for yy3 in (hh + 3 - gap // 2 - bh, hh + 3 + gap // 2):
                d.rounded_rectangle((540 - bw // 2, yy3, 540 + bw // 2, yy3 + bh), radius=bh // 2, fill=(22, 16, 14, int(255 * a)))
    fr = pil(fr, dr)
    v = np.ones((H, 1, 1), np.float32); v[1490:] = np.linspace(1, 0.25, H - 1490)[:, None, None]
    return (fr.astype(np.float32) * v).astype(np.uint8)
def cena_pergunta(t, t0):
    fr = np.empty((H, W, 3), np.uint8); fr[:] = (12, 10, 11)
    ws = ["Você", "é", "time", "novela", "ou", "time", "dorama?"]; ts = [T(344 + k) for k in range(7)]
    TFZ = ts[3] + (len(CL['tufao']) - 1) / FPS / 0.9   # novela e dorama congelam juntos
    tiles = (('tufao', ts[3], 24, (200, 34, 44)), ('po_perg', ts[6], 548, (243, 236, 226)))
    for clip, tt, x, col in tiles:
        a = eo((t - tt + 0.05) / 0.4)
        if a <= 0: continue
        w, h = 508, 780; y = 420 + int(60 * (1 - a))
        if clip == 'tufao':  # Tufão segue rodando até o fim, como o dorama
            img = cover(clipf(clip, min(t, TFZ), tt, .9), w, h, .42, .42)
        else:
            img = cover(clipf(clip, min(t, TFZ), tt, .9), w, h, .45, .45)
        reg = fr[y:y + h, x:x + w].astype(np.float32); m = rmask(w, h, 22)
        fr[y:y + h, x:x + w] = (img.astype(np.float32) * m * a + reg * (1 - m * a)).astype(np.uint8)
        cv2.rectangle(fr, (x, y), (x + w, y + h), col[::-1], 5, cv2.LINE_AA)
    def dr(d, im):
        f = font(FRA, 80, 700); y = 190; k = 0
        for ln in (ws[:4], ws[4:]):
            x = 540 - d.textlength(' '.join(ln), font=f) / 2
            for w_ in ln:
                a = min(1, max(0, (t - ts[k] + 0.06) / 0.16)); col = GOLD if w_ in ("novela", "dorama?") else PAPER
                if a > 0: d.text((x, y + int(16 * (1 - a))), w_, font=f, fill=col + (int(255 * a),))
                x += d.textlength(w_ + ' ', font=f); k += 1
            y += 98
        tb = ts[-1] + 0.35
        for j, (txt, bg, fg) in enumerate([("TIME NOVELA", (190, 30, 40), (255, 245, 235)), ("TIME DORAMA", (243, 236, 226), INK)]):
            a = eo((t - tb - 0.18 * j) / 0.3)
            if a <= 0: continue
            sc = 0.8 + 0.2 * a; bw, bh = int(440 * sc), int(110 * sc); cx = 278 + j * 524; cy = 1185
            d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), radius=bh // 2, fill=bg + (255,))
            ctext(d, cy - int(36 * sc), txt, font(BAR, int(66 * sc)), fg, cx)
    return pil(fr, dr)
def mulher(d, cx, y, s, col):
    # cabelo longo, rosto e vestido: silhueta feminina clara
    d.ellipse((cx - 46 * s, y + 4 * s, cx + 46 * s, y + 120 * s), fill=col)          # cabelo
    d.rectangle((cx - 46 * s, y + 60 * s, cx + 46 * s, y + 150 * s), fill=col)
    d.ellipse((cx - 32 * s, y + 18 * s, cx + 32 * s, y + 92 * s), fill=tuple(min(255, int(c * 1.25)) for c in col))  # rosto
    d.rectangle((cx - 10 * s, y + 88 * s, cx + 10 * s, y + 110 * s), fill=tuple(min(255, int(c * 1.25)) for c in col))
    d.polygon([(cx - 34 * s, y + 108 * s), (cx + 34 * s, y + 108 * s), (cx + 92 * s, y + 360 * s), (cx - 92 * s, y + 360 * s)], fill=col)  # vestido
    d.polygon([(cx - 34 * s, y + 112 * s), (cx - 70 * s, y + 230 * s), (cx - 52 * s, y + 236 * s), (cx - 22 * s, y + 140 * s)], fill=col)
    d.polygon([(cx + 34 * s, y + 112 * s), (cx + 70 * s, y + 230 * s), (cx + 52 * s, y + 236 * s), (cx + 22 * s, y + 140 * s)], fill=col)
    d.rectangle((cx - 40 * s, y + 360 * s, cx - 20 * s, y + 430 * s), fill=col); d.rectangle((cx + 20 * s, y + 360 * s, cx + 40 * s, y + 430 * s), fill=col)
_casas_old = anim_casas
def anim_casas(t, t0):
    tC = T(264) - 0.15
    if t < tC: return _casas_old(t, t0)
    im = canvas(); d = ImageDraw.Draw(im)
    tl = T(267) - 0.1
    for k in range(4):
        a = eo((t - tC - 0.1 * k) / 0.35)
        if a <= 0: continue
        lit = k == 1 and t > tl
        col = (240, 196, 60) if lit else (88, 78, 72)
        s = 0.9 * (1 + 0.06 * max(0, 1 - abs(t - tl - 0.15) / 0.3)) if lit else 0.9
        mulher(d, 125 + k * 230, 330 + int(50 * (1 - a)), s, col)
    if t > tl:
        b = eo((t - tl) / 0.4); r = 175; cx, cy = 470, 175
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(60, 50, 46), width=30)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 90 * b, fill=(240, 196, 60), width=30)
        ctext(d, cy - 62, f"{int(25 * b)}%", font(FRA, 110, 800), GOLD, cx)
    return tocv(im)
# fundo das animações: gradiente quente em vez de preto chapado
_gy, _gx = np.mgrid[0:1080, 0:1080].astype(np.float32)
_GR = np.exp(-(((_gx - 540) / 620) ** 2 + ((_gy - 470) / 560) ** 2))[..., None]
GRADBG = (np.array([12, 9, 11], np.float32) + _GR * np.array([22, 16, 74], np.float32)).astype(np.uint8)
def full_anim(img940):
    big = cv2.resize(img940, (1080, 1080), interpolation=cv2.INTER_LINEAR)
    d_ = np.abs(big.astype(np.int16) - np.array([10, 11, 13], np.int16)).max(2)
    m = (d_ < 9).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
    big = (GRADBG.astype(np.float32) * m + big.astype(np.float32) * (1 - m)).astype(np.uint8)
    f = ANIMBG.copy(); f[230:1310] = (big.astype(np.float32) * FEATH + f[230:1310].astype(np.float32) * (1 - FEATH)).astype(np.uint8)
    return cheia(f)


_casas_v2 = anim_casas
def anim_casas(t, t0):
    tB, tC, X = T(257) - 0.15, T(264) - 0.15, 0.35
    if abs(t - tB) < X / 2:
        a = sm((t - (tB - X / 2)) / X)
        return cv2.addWeighted(_casas_v2(min(t, tB - 0.001), t0), 1 - a, _casas_v2(max(t, tB + 0.001), t0), a, 0)
    if abs(t - tC) < X / 2:
        a = sm((t - (tC - X / 2)) / X)
        return cv2.addWeighted(_casas_v2(min(t, tC - 0.001), t0), 1 - a, _casas_v2(max(t, tC + 0.001), t0), a, 0)
    return _casas_v2(t, t0)

# ---------------- roteiro de cenas ----------------
def at(i, lead=0.18): return T(i) - lead
TC = 9.95; CINE = cv2.VideoCapture('/tmp/cine2.mp4'); CINEF = []
while True:
    ok, f_ = CINE.read()
    if not ok: break
    CINEF.append(f_)
S = []  # (início, tipo, dados)
def add(t0, kind, **kw): S.append((t0, kind, kw))
add(0, 'gancho'); add(TC, 'cine')
add(at(37), 'full_img', img='familia_tv', fx=.55, rot='A NOVELA DAS OITO', cred='Recriação · imagem ilustrativa')
add(at(48), 'mapa1', rot='TV GLOBO · 1976')
add(at(61), 'full_clip', clip='avenida', fx=.5, rot='TV GLOBO · 2012', cred='Imagens: abertura de Avenida Brasil · TV Globo', rate=0.85)
add(at(68), 'mapa2')
add(at(76), 'mapa3')
add(at(85), 'anim', fn=anim_relatorio, rot='SEUL · 1994')
add(at(96), 'full_clip', clip='alan', fx=.63, rate=0.8, rot='MAIOR BILHETERIA DE 1993', cred='Imagens: Jurassic Park · Universal Pictures')
add(at(101), 'full_clip', clip='braquio', fx=.42, rate=0.95, cred='Imagens: Jurassic Park · Universal Pictures')
add(at(108) + 1.0, 'anim', fn=anim_balanca, rot='A CONTA DO RELATÓRIO')
add(at(123), 'full_img', img='lotte', fx=.5, rot='SEUL, HOJE', cred='Foto: Wikimedia Commons')
add(at(134), 'fabrica', rot='ULSAN · ESTALEIRO HYUNDAI', cred='Foto: Wikimedia Commons')
add(at(147), 'full_clip', clip='lago', fx=.6, rot='POUSANDO NO AMOR · 2019', cred='Imagens: Pousando no Amor · tvN / Netflix')
add(at(156), 'anim', fn=anim_formato, rot='DORAMA × NOVELA')
add(at(185), 'full_clip', clip='abraco', fx=.5, cred='Imagens: Pousando no Amor · tvN / Netflix', rate=0.6)
add(at(194), 'full_clip', clip='cabelo', fx=.45, cred='Imagens: Pousando no Amor · tvN / Netflix')
add(at(202), 'full_img', img='maratona', fx=.45, rot='MADRUGADA DE DORAMA', cred='Recriação · imagem ilustrativa')
add(at(218), 'full_img', img='netflix', fx=.45, rot='SEDE DA NETFLIX · CALIFÓRNIA', cred='Foto: Wikimedia Commons', netflix=True)
add(at(236), 'anim', fn=anim_casas, rot='OS NÚMEROS NO BRASIL')
add(at(271), 'espelho')
add(at(285), 'full_clip', clip='pe', fx=.4, cred='Imagens: Jurassic Park · Universal Pictures', rate=0.6)
add(at(291), 'card')
add(at(341), 'pergunta')
END = WD[-1][2] + 0.5
STARTS = [s[0] for s in S]
def cena(j, t):
    t0, kind, kw = S[j]
    if kind == 'gancho': return GA.frame(t)
    if kind == 'card': return cena_card(t, t0)
    if kind == 'espelho': return cena_espelho(t, t0)
    if kind == 'pergunta': return cena_pergunta(t, t0)
    if kind == 'fabrica':
        fr = cena_fabrica(t, t0); fr = credito(fr, kw['cred']); return rotulo(fr, kw['rot'], t, t0 + 0.15)
    if kind == 'cine':
        n = min(len(CINEF) - 1, int((t - TC) * FPS)); return CINEF[n].copy()
    if kind == 'full_img':
        fr = cheia(cover(IM[kw['img']], W, FH, kw.get('fx', .5), .5, 1.0 + 0.05 * (t - t0) / 4))
        if kw.get('cred'): fr = credito(fr, kw['cred'], y=1250 if kw.get('netflix') else 1202)
        if kw.get('netflix'): fr = netflix_overlay(fr, t)
    elif kind == 'full_clip':
        fr = cheia(cover(clipf(kw['clip'], t, t0, kw.get('rate', .75)), W, FH, kw.get('fx', .5), .5, 1.04 - 0.04 * min(1, (t - t0) / 4)))
        if kw.get('cred'): fr = credito(fr, kw['cred'])
        if kw.get('badge'):
            lab, val = kw['badge']; a = eo((t - t0 - 0.3) / 0.3)
            if a > 0: fr = badge(fr, lab, val, a, y1=300)
    elif kind in ('quadro_img', 'quadro_clip'):
        src = IM[kw['img']] if kind == 'quadro_img' else clipf(kw['clip'], t, t0)
        fr = quadro(base(), cover(src, 940, 940, kw.get('fx', .5), .5, 1.0 + 0.05 * min(1, (t - t0) / 4)))
        if kw.get('selo'): fr = selo(fr, kw['selo'])
        if kw.get('cred'): fr = credito(fr, kw['cred'])
        if kw.get('badge'):
            lab, val = kw['badge']; a = eo((t - t0 - 0.3) / 0.3)
            if a > 0: fr = badge(fr, lab, val, a)
    elif kind in ('mapa1', 'mapa2', 'mapa3'):
        if kind == 'mapa1':
            n = 100 * eo((t - T(48)) / (T(54) - T(48) + 0.2)); z = mapa(t, n, MW * .5, MH * .45, MW, pins=((CHINA[0], CHINA[1], 'CHINA', T(60) - 0.05),))
            fr = full_anim(z); fr = badge(fr, 'PAÍSES', fmt(n) + ('+' if n >= 99.5 else ''), 1.0)
        elif kind == 'mapa2':
            z = mapa(t, 160, MW * .5, MH * .45, MW * (1 - 0.06 * min(1, (t - t0) / 3))); fr = full_anim(z)
        else:
            e = sm((t - t0 - 0.3) / 2.2); s = MW * (1 - e) + 560 * e; cx = MW * .5 * (1 - e) + KOREA[0] * e; cy = MH * .45 * (1 - e) + KOREA[1] * e
            z = mapa(t, 160 * (1 - e), cx, cy, s, pins=((KOREA[0], KOREA[1], 'COREIA DO SUL', t0 + 2.2),)); fr = full_anim(z)
        fr = credito(fr, 'Animação · mapa Natural Earth')
    elif kind == 'anim':
        fr = full_anim(kw['fn'](t, t0))
        if kw['fn'] is anim_acervo and t > T(336) - 0.1:
            a = eo((t - T(336) + 0.1) / 0.3)
            fr = GA.pill(fr, 540, 222, 'LINK NA BIO', a=a, size=40)
        if kw['fn'] is anim_acervo and t > T(298) - 0.1:
            fr = selo(fr, 'SUGESTÃO DE ASSINANTE', 345, 1206, eo((t - T(298) + 0.1) / 0.3))
    if kw.get('rot') and not (kind == 'anim' and kw['fn'] is anim_acervo and t > T(336) - 0.1): fr = rotulo(fr, kw['rot'], t, t0 + 0.15)
    return fr
def frame(t):
    j = max(k for k, s in enumerate(STARTS) if s <= t)
    fr = cena(j, t)
    X = 0.35
    if j + 1 < len(S) and t > STARTS[j + 1] - X / 2 and S[j + 1][1] != 'cine':
        a = sm((t - (STARTS[j + 1] - X / 2)) / X); fr = cv2.addWeighted(fr, 1 - a, cena(j + 1, t), a, 0)
    if j >= 1 and t < STARTS[j] + X / 2 and S[j][1] != 'cine' and S[j - 1][1] != 'gancho':
        a = sm((t - (STARTS[j] - X / 2)) / X); fr = cv2.addWeighted(cena(j - 1, t), 1 - a, fr, a, 0)
    if S[j][1] == 'cine' and t < TC + 0.25:
        a = (t - TC) / 0.25; fr = cv2.addWeighted(GA.frame(t), 1 - a, fr, a, 0)
    if S[j][1] != 'cine': fr = topo(fr)  # marca do Pipoca sempre no topo, como no vídeo 1
    if S[j][1] == 'gancho': return fr  # o gancho já tem legenda
    y = 1600 if S[j][1] in ('cine', 'card', 'espelho') else 1290
    return legenda(fr, t, y)
EV = []
for j, (t0, kind, kw) in enumerate(S):
    if j > 1: EV.append(('whoosh', t0 - 0.2))
    if kw.get('rot'): EV.append(('type', t0 + 0.15))
EV += [('ping', T(60)), ('ping', at(76) + 2.2), ('stamp', T(91) + 0.05), ('ticks', T(108), T(111) - T(108) + 0.2), ('ticks', T(48), T(54) - T(48)),
       ('ticks', T(227), T(229) - T(227) + 0.3), ('pop', T(165)), ('pop', T(167)), ('pop', T(181)), ('pop', T(249)), ('pop', T(257)), ('pop', T(267)),
       ('pop', T(298)), ('pop', T(336)), ('pop', T(350) + 0.35), ('pop', T(350) + 0.53), ('shimmer', T(287))]
if __name__ == '__main__':
    if os.environ.get('TESTT'):
        for t in map(float, os.environ['TESTT'].split(',')): cv2.imwrite(f'/tmp/v_{t}.jpg', cv2.resize(frame(t), (270, 480)))
        raise SystemExit
    json.dump({'ev': EV, 'end': END, 'cenas': [(s[0], s[1]) for s in S]}, open('/home/claude/video2/build/eventos.json', 'w'))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-crf', '18', '-pix_fmt', 'yuv420p', f'/home/claude/video2/build/motion_{os.environ.get("PART","0")}.mp4'], stdin=subprocess.PIPE)
    a_, b_ = int(os.environ.get('F0', 0)), int(os.environ.get('F1', int(END * FPS)))
    for i in range(a_, b_): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', END)
