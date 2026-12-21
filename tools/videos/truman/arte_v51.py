# Vídeo 1 (Truman) v51 — redesenho pela regra da não literalidade (21/12/2026).
# Troca só as cenas reprovadas na reavaliação (docs/audiovisual/reavaliacao-videos-1-a-4.md) por ilustrações do
# ChatGPT animadas (luz, partículas, máscaras, câmera). Mantém a narração e a trilha da v50; a legenda e a marca do
# topo são copiadas da v50 quadro a quadro; uma ambiência de quarto/TV de tubo preenche os vácuos da parte do Nasubi.
# Uso: python3 arte_v51.py v50.mp4 saida.mp4 [t_ini t_fim]  (os dois últimos para testar um trecho)
import sys, os, math, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from pcf_visual import topo, pil, font, BAR, sm, eo, lerp, cl, W, H
from PIL import ImageDraw

ARTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arte') + '/'
FPS = 30
SW, SH = 941, 1672                      # tamanho das ilustrações

def _ld(n):
    im = cv2.imread(ARTE + n + '.png'); im = cv2.resize(im, (SW, SH), interpolation=cv2.INTER_AREA)
    return cv2.resize(im, (SW * 2, SH * 2), interpolation=cv2.INTER_CUBIC)      # 2x para o zoom não borrar
IMG = {}
def img(n):
    if n not in IMG: IMG[n] = _ld(n)
    return IMG[n]

class Cam:
    """enquadramento tipo cover em tela cheia com zoom e ponto focal; converte coordenadas da ilustração para o quadro"""
    def __init__(self, z, fx, fy):
        s = W / SW * z; cw, ch = W / s, H / s
        x0 = min(max(fx * SW - cw / 2, 0), SW - cw); y0 = min(max(fy * SH - ch / 2, 0), SH - ch)
        self.s, self.x0, self.y0, self.cw, self.ch = s, x0, y0, cw, ch
    def render(self, src):
        x0, y0 = self.x0 * 2, self.y0 * 2; cw, ch = self.cw * 2, self.ch * 2
        M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
        return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def p(self, x, y): return ((x - self.x0) * self.s, (y - self.y0) * self.s)

def cam_lerp(t, a, b):
    k = sm(t); return Cam(*(lerp(a[i], b[i], k) for i in range(3)))

# ---------------- efeitos ----------------
_rng = np.random.default_rng(7)
GRAO = [_rng.normal(0, 5.0, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VINH = (1 - 0.5 * (((_xx - 540) / 620) ** 2 + ((_yy - 880) / 1150) ** 2)).clip(0.3, 1)[..., None]
LEG = np.clip((_yy - 1120) / 260, 0, 1) * np.clip((1520 - _yy) / 200 + 0.6, 0, 1)        # escurece a faixa da legenda
LEG = (1 - 0.55 * LEG)[..., None]
SCAN = (1 - 0.06 * (np.sin(_yy * math.pi / 2.0) > 0))[..., None]                         # linhas de VHS bem leves

def acabamento(fr, t, vhs=True):
    f = fr.astype(np.float32)
    g = cv2.resize(GRAO[int(t * 8) % 6], (W, H), interpolation=cv2.INTER_LINEAR)
    f = f + g[..., None]
    f = f * VINH * LEG
    if vhs: f = f * SCAN
    return np.clip(f, 0, 255).astype(np.uint8)

def brilho(fr, c, r, cor, k):
    """luz aditiva radial em c (coord. do quadro), raio r, cor BGR, intensidade k"""
    if k <= 0: return fr
    x, y = c; x0, x1 = int(max(0, x - r)), int(min(W, x + r)); y0, y1 = int(max(0, y - r)), int(min(H, y + r))
    if x1 <= x0 or y1 <= y0: return fr
    d = np.sqrt((_xx[y0:y1, x0:x1] - x) ** 2 + (_yy[y0:y1, x0:x1] - y) ** 2) / r
    m = (np.clip(1 - d, 0, 1) ** 2 * k)[..., None]
    reg = fr[y0:y1, x0:x1].astype(np.float32) + m * np.array(cor, np.float32)
    fr[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8); return fr

def estatica(fr, cam, rect, t, k=0.55, cor=(255, 235, 150)):
    """chiado ciano de TV de tubo dentro do retângulo da tela (coord. da ilustração)"""
    (ax, ay), (bx, by) = cam.p(rect[0], rect[1]), cam.p(rect[2], rect[3])
    x0, y0, x1, y1 = int(max(0, ax)), int(max(0, ay)), int(min(W, bx)), int(min(H, by))
    if x1 - x0 < 4 or y1 - y0 < 4: return fr
    rng = np.random.default_rng(int(t * 30))
    n = rng.random(((y1 - y0) // 3 + 1, (x1 - x0) // 3 + 1)).astype(np.float32)
    n = cv2.resize(n, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
    roll = 0.5 + 0.5 * np.sin((_yy[y0:y1, x0:x1] - t * 260) / 22)
    m = (n * (0.55 + 0.45 * roll) * k)[..., None]
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    reg = reg * (1 - 0.35 * k) + m * np.array(cor, np.float32) * 0.8
    fr[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8); return fr

class Particulas:
    def __init__(self, n, seed, area, vel, tam, cor, alfa):
        r = np.random.default_rng(seed); self.n = n
        self.x = r.uniform(area[0], area[2], n); self.y = r.uniform(area[1], area[3], n)
        self.ph = r.uniform(0, 6.28, n); self.sz = r.uniform(*tam, n); self.area = area
        self.v = vel; self.cor = cor; self.a = alfa; self.sp = r.uniform(0.6, 1.4, n)
    def desenha(self, fr, t, cam=None, k=1.0, mask=None):
        if k <= 0: return fr
        ov = np.zeros_like(fr, np.float32)
        a = self.area; wdt, hgt = a[2] - a[0], a[3] - a[1]
        for i in range(self.n):
            x = a[0] + (self.x[i] - a[0] + self.v[0] * t * self.sp[i] + 12 * math.sin(t * 0.9 + self.ph[i])) % wdt
            y = a[1] + (self.y[i] - a[1] + self.v[1] * t * self.sp[i] + 8 * math.cos(t * 0.7 + self.ph[i])) % hgt
            if cam: x, y = cam.p(x, y)
            tw = 0.6 + 0.4 * math.sin(t * 2.3 + self.ph[i] * 3)
            cv2.circle(ov, (int(x), int(y)), max(1, int(self.sz[i] * (cam.s / 1.15 if cam else 1))), [c * tw for c in self.cor], -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 1.6)
        if mask is not None: ov *= mask
        return np.clip(fr.astype(np.float32) + ov * self.a * k, 0, 255).astype(np.uint8)

def escuro(fr, k): return (fr.astype(np.float32) * (1 - k)).astype(np.uint8) if k > 0 else fr

# ---------------- cenas (t = tempo absoluto no vídeo) ----------------
P_FEIXE = Particulas(70, 1, (300, 700, 640, 1160), (-6, 10), (1.2, 2.6), (150, 220, 255), 1.0)
P_POEIRA = Particulas(45, 2, (80, 300, 900, 1250), (4, -6), (1.0, 2.2), (140, 200, 250), 0.7)
P_PETALA = Particulas(40, 3, (150, 150, 800, 1000), (30, 60), (2.0, 3.6), (200, 170, 255), 0.9)
P_NEVE = Particulas(90, 4, (150, 150, 800, 1000), (8, 90), (1.4, 3.0), (255, 250, 245), 0.9)
P_HOLO = Particulas(50, 5, (0, 0, 941, 900), (3, 12), (1.2, 2.4), (170, 220, 255), 0.6)

def c_ceu(t, a, b):          # 0:18.7 "Só que cinco meses antes, no Japão, já existia um Truman de verdade"
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (2.4, 0.78, 0.17), (1.18, 0.56, 0.47))   # das nuvens pintadas para o rasgo, terminando na janela
    fr = cam.render(img('ceu'))
    pis = 0.75 + 0.25 * math.sin(t * 9) * math.sin(t * 3.3)
    fr = brilho(fr, cam.p(545, 757), 150 * cam.s / 1.15, (255, 230, 90), 0.55 * pis * sm((t - a - 1.0) / 1.5))
    fr = estatica(fr, cam, (528, 742, 562, 772), t, 0.5)
    return acabamento(fr, t)

def c_porta(t, a, b):        # 0:32.75 "e deram a regra, ele só sairia dali quando ganhasse um milhão de ienes em sorteios de revista"
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (1.05, 0.5, 0.5), (1.55, 0.53, 0.47))
    fr = cam.render(img('porta'))
    abre = sm((t - 35.1) / 0.5)                         # a fenda "abre" junto com o clique da trilha (35,18 s)
    sombra = 0.25 * max(0, math.sin((t - 36.3) * 2.4)) if 36.3 < t < 38.0 else 0   # alguém passa lá fora
    fr = escuro(fr, 0.62 * (1 - abre) + sombra)
    fr = brilho(fr, cam.p(530, 752), 120 * cam.s / 1.15, (110, 200, 255), 0.7 * abre * (1 - sombra))
    mask = None
    fr = P_FEIXE.desenha(fr, t - a, cam, abre * (1 - 2 * sombra))
    return acabamento(fr, t, vhs=False)

def c_camera(t, a, b):       # 0:39.75 "Ele sabia que tinha uma câmera no quarto, mas achava que aquilo ia virar um programa um dia"
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (1.12, 0.42, 0.40), (1.12, 0.58, 0.44))   # a câmera de vigilância varre o quarto
    fr = cam.render(img('camera'))
    fr = estatica(fr, cam, (80, 500, 215, 690), t, 0.6)
    fr = brilho(fr, cam.p(612, 660), 210 * cam.s / 1.15, (80, 170, 255), 0.22 + 0.06 * math.sin(t * 13))
    # olho de peixe: escurece a borda redonda e um ponto vermelho de gravação pulsa no canto
    fr = acabamento(fr, t)
    if int(t * 2) % 2 == 0: cv2.circle(fr, (96, 228), 11, (40, 40, 230), -1, cv2.LINE_AA)
    return fr

def c_cartoes(t, a, b):      # 0:49.25 "Ele passava o dia preenchendo cartões de sorteio e vivia do que ganhava"
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (1.45, 0.62, 0.62), (1.08, 0.5, 0.42))    # da caneta para a montanha de cartões
    fr = cam.render(img('cartoes'))
    fr = estatica(fr, cam, (25, 505, 158, 662), t, 0.55)
    fr = brilho(fr, cam.p(860, 690), 260 * cam.s / 1.15, (90, 190, 255), 0.25 + 0.05 * math.sin(t * 11))
    fr = P_POEIRA.desenha(fr, t - a, cam, 0.8)
    return acabamento(fr, t)

def c_racao(t, a, b):        # 0:53.25 "quando ganhou ração de cachorro, comeu ração de cachorro"
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (1.35, 0.45, 0.42), (1.12, 0.5, 0.40))
    fr = cam.render(img('racao'))
    fl = 0.8 + 0.12 * math.sin(t * 17) + 0.08 * math.sin(t * 29.3)
    fr = brilho(fr, cam.p(792, 150), 330 * cam.s / 1.15, (70, 160, 255), 0.35 * fl)
    fr = estatica(fr, cam, (0, 0, 150, 170), t, 0.35)
    return acabamento(fr, t)

def c_estacoes(t, a, b):     # 0:56.0 "Ficou assim por 15 meses" — a mesma janela atravessando as estações
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (1.06, 0.5, 0.40), (1.32, 0.55, 0.46))     # aproxima da pilha que cresce
    seq = ['prim', 'verao', 'inverno']; pos = u * 2.15
    i = min(2, int(pos)); k = sm((pos - i - 0.62) / 0.38) if i < 2 else 0
    fr = cam.render(img(seq[i]))
    if k > 0: fr = cv2.addWeighted(fr, 1 - k, cam.render(img(seq[i + 1])), k, 0)
    if i == 0: fr = P_PETALA.desenha(fr, t - a, cam, 1 - k)
    if i >= 1: fr = P_NEVE.desenha(fr, t - a, cam, k if i == 1 else 1)
    return acabamento(fr, t)

def c_estudio(t, a, b):      # 1:10.25 "de um estúdio, e do outro lado estava a plateia, ao vivo"
    u = (t - a) / (b - a)
    cam = cam_lerp(sm((t - 71.0) / 1.6), (1.75, 0.28, 0.58), (1.04, 0.55, 0.45))  # o quarto parece normal; a câmera recua e mostra a plateia
    fr = cam.render(img('estudio'))
    vivo = sm((t - 72.9) / 0.3)
    for i, (x, y) in enumerate([(120, 180), (300, 232), (468, 296), (668, 195), (870, 216)]):
        fl = 0.55 + 0.45 * vivo * (0.6 + 0.4 * math.sin(t * 7 + i * 1.7))
        fr = brilho(fr, cam.p(x, y), 170 * cam.s / 1.15, (150, 225, 255), 0.45 * fl)
    if 72.95 < t < 73.75:                                         # flashes da plateia "ao vivo"
        rng = np.random.default_rng(int(t * 15))
        for _ in range(3): fr = brilho(fr, cam.p(rng.uniform(420, 930), rng.uniform(300, 650)), 40, (255, 255, 255), 0.9)
    fr = estatica(fr, cam, (50, 750, 150, 850), t, 0.5)
    fr = acabamento(fr, t)
    return pill_v50(fr, 'ult')

def c_assiste(t, a, b):      # 1:13.75 "Tudo isso está no documentário The Contestant, de 2023, com o próprio Nasubi contando"
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (1.0, 0.5, 0.45), (1.45, 0.62, 0.44))     # entra devagar na TV: ele vendo o próprio quarto
    fr = cam.render(img('assiste'))
    fr = estatica(fr, cam, (432, 598, 850, 792), t, 0.22, cor=(255, 240, 190))
    fr = brilho(fr, cam.p(640, 700), 330 * cam.s / 1.15, (255, 215, 120), 0.18 + 0.05 * math.sin(t * 9))
    fr = acabamento(fr, t)
    return pill_v50(fr, 'dir')

def c_cinema(t, a, b):       # 1:19.75 "Repara nas datas. O filme parecia exagero, e a TV já estava fazendo"
    k1 = sm((t - a) / 3.3); k2 = sm((t - 83.1) / 1.0)
    z = lerp(lerp(2.6, 2.5, k1), 1.02, k2); fx = 0.5; fy = lerp(lerp(0.14, 0.19, k1), 0.47, k2)  # começa no céu pintado; em "e a TV" recua e mostra a TV sentada na 1ª fila
    cam = Cam(z, fx, fy)
    fr = cam.render(img('cinema_tv'))
    proj = 0.85 + 0.1 * math.sin(t * 24) * math.sin(t * 5)
    fr = brilho(fr, cam.p(470, 185), 140 * cam.s / 1.15, (255, 240, 200), 0.5 * proj)
    fr = estatica(fr, cam, (408, 772, 538, 868), t, 0.5)
    fr = brilho(fr, cam.p(473, 820), 230 * cam.s / 1.15, (255, 230, 90), 0.35 * k2)
    fr = P_HOLO.desenha(fr, t - a, cam, 0.7)
    return acabamento(fr, t)

def c_casa(t, a, b):         # 1:28.0 "agora com todo mundo sabendo das câmeras, e em Nova York"
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (1.45, 0.5, 0.58), (1.05, 0.5, 0.42))
    fr = cam.render(img('casa'))
    for i, (x, y, t0) in enumerate([(150, 170, 88.3), (870, 190, 88.9)]):
        k = sm((t - t0) / 0.4)
        fr = brilho(fr, cam.p(x, y), 230 * cam.s / 1.15, (150, 225, 255), 0.55 * k)
    return acabamento(fr, t)

def c_consultorio(t, a, b):  # 1:31.25 "psiquiatras começaram a atender pessoas convencidas de que a própria vida era um reality, e deram a isso o nome do filme"
    u = (t - a) / (b - a)
    cam = cam_lerp(u, (1.3, 0.42, 0.62), (1.12, 0.55, 0.30))    # do divã vazio sobe até o teto que virou céu de cenário
    fr = cam.render(img('consultorio'))
    liga = sm((t - 94.6) / 0.35)                                 # o refletor acende em "a própria vida era um reality"
    fr = brilho(fr, cam.p(608, 300), 260 * cam.s / 1.15, (170, 235, 255), 0.7 * liga)
    fr = acabamento(fr, t)
    return carimbo(fr, t, 97.2)

# ---------------- peças copiadas da v50 (etiquetas) e o carimbo ----------------
PILLS = {}
def prepara_pills(v50):
    cap = cv2.VideoCapture(v50)
    for nome, tt in (('ult', 69.0), ('dir', 77.0)):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(tt * FPS)); ok, f = cap.read()
        reg = f[170:256, 200:880]; hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV)
        m = ((hsv[..., 1] > 120) & (hsv[..., 2] > 150)).astype(np.uint8) * 255
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
        m = cv2.GaussianBlur(m, (3, 3), 0).astype(np.float32)[..., None] / 255
        PILLS[nome] = (reg, m)
def pill_v50(fr, nome):
    reg, m = PILLS[nome]
    fr[170:256, 200:880] = (reg * m + fr[170:256, 200:880] * (1 - m)).astype(np.uint8); return fr

def carimbo(fr, t, t0):
    """o carimbo SÍNDROME DE TRUMAN (o nome que a narração não diz) bate no bloco de notas — mesmo tempo do som da v50"""
    if t < t0: return fr
    k = eo((t - t0) / 0.18); esc = lerp(1.6, 1.0, k)
    def dr(d, im):
        f1 = font(BAR, int(66 * esc)); f2 = font(BAR, int(30 * esc))
        cx, cy = 540, 1560
        w1 = d.textlength('SÍNDROME DE TRUMAN', font=f1)
        bx0, by0, bx1, by1 = cx - w1 / 2 - 26, cy - 50 * esc, cx + w1 / 2 + 26, cy + 42 * esc
        a = int(235 * k)
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=10, outline=(214, 40, 44, a), width=int(6 * esc))
        d.text((cx - w1 / 2, cy - 46 * esc), 'SÍNDROME DE TRUMAN', font=f1, fill=(214, 40, 44, a))
    return pil(fr, dr)

# ---------------- montagem ----------------
CENAS = [  # (início, fim, função, quadro limpo da v50 para a fusão de entrada, idem de saída)
    (18.70, 23.80, c_ceu, 18.55, 24.00), (32.40, 39.78, c_porta, 32.20, None), (39.78, 43.50, c_camera, None, 43.65),
    (49.10, 53.25, c_cartoes, 48.60, None), (53.25, 56.05, c_racao, None, None), (56.05, 58.20, c_estacoes, None, 58.40),
    (70.25, 73.80, c_estudio, 70.10, None), (73.80, 79.80, c_assiste, None, None), (79.80, 85.75, c_cinema, None, 85.95),
    (87.78, 91.28, c_casa, 87.50, None), (91.28, 98.45, c_consultorio, None, 98.60)]
FUSAO = 0.3

Y0L, Y1L = 1245, 1375
def mascara_legenda(band):
    """letras da legenda: traço grosso (transformada de distância), cor de texto (branco, cinza neutro ou dourado);
    acentos e cedilha só acima/abaixo das colunas das letras. Linhas finas e manchas dos desenhos antigos ficam de fora."""
    mx = band.max(2); hsv = cv2.cvtColor(band, cv2.COLOR_BGR2HSV)
    cand = (mx > 55).astype(np.uint8)
    core = (cv2.distanceTransform(cand, cv2.DIST_L2, 3) >= 3.2).astype(np.uint8)
    rec = cv2.dilate(core, np.ones((9, 9), np.uint8)) & cand
    n, lab, st, _ = cv2.connectedComponentsWithStats(rec, 8)
    Hb = band.shape[0]; main = []; small = []
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if (y <= 1 or y + h >= Hb - 1) and h > 95: continue
        px = lab == i; sat = hsv[..., 1][px].mean(); val = hsv[..., 2][px].mean(); hue = np.median(hsv[..., 0][px])
        if not (sat < 70 or (val > 150 and 15 <= hue <= 35)): continue
        (main if 34 <= h <= 95 else small).append(i)
    keep = np.zeros(n, bool); keep[main] = True
    m = keep[lab]
    if main:
        top = min(st[i][1] for i in main); bot = max(st[i][1] + st[i][3] for i in main)
        cols = np.zeros(band.shape[1], bool)
        for j in main: cols[st[j][0]:st[j][0] + st[j][2]] = True
        for i in small:
            x, y, w, h, ar = st[i]
            if cols[x:x + w].any() and (y + h <= top + 8 or y >= bot - 8): m |= lab == i
        txt = (mx > 100) & ((hsv[..., 1] < 70) | ((hsv[..., 0] >= 15) & (hsv[..., 0] <= 35) & (hsv[..., 2] > 150)))
        ac = np.zeros_like(m); ac[max(0, top - 34):top + 2] = txt[max(0, top - 34):top + 2]
        m |= ac & cols[None, :]
    return m

def legenda_v50(novo, orig):
    """copia a legenda (e a marca do topo) da v50 por cima da cena nova"""
    band = orig[Y0L:Y1L]; m = mascara_legenda(band)
    if m.any():
        mm = cv2.dilate(m.astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
        mm = cv2.GaussianBlur(mm, (5, 5), 0).astype(np.float32)[..., None] / 255
        novo[Y0L:Y1L] = (band * mm + novo[Y0L:Y1L] * (1 - mm)).astype(np.uint8)
    return topo(novo, 1)

def sem_legenda(fr):
    """apaga a legenda que já vem gravada num quadro da v50 (para as fusões com quadro parado)"""
    fr = fr.copy(); band = fr[Y0L:Y1L]; m = mascara_legenda(band)
    if m.any():
        mm = cv2.dilate(m.astype(np.uint8) * 255, np.ones((11, 11), np.uint8))
        fr[Y0L:Y1L] = cv2.inpaint(band, mm, 7, cv2.INPAINT_TELEA)
    return fr

HELD = {}
def prepara_held(v50):
    cap = cv2.VideoCapture(v50)
    for a, b, fn, ti, to in CENAS:
        for tt in (ti, to):
            if tt is not None and tt not in HELD:
                cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(tt * FPS))); HELD[tt] = sem_legenda(cap.read()[1])
                if 85.74 <= tt < 87.79: HELD[tt] = (HELD[tt].astype(np.float32) * VIN_P).astype(np.uint8)

VIN_P = (0.45 * (1 - 0.6 * (((_xx - 540) / 700) ** 2 + ((_yy - 760) / 900) ** 2)).clip(0.25, 1))[..., None]
def quadro(orig, t):
    if 85.74 <= t < 87.79:                       # página dos carimbos (cena aprovada antes): escurecida com vinheta
        f = (orig.astype(np.float32) * VIN_P).astype(np.uint8)
        return legenda_v50(f, orig)
    for a, b, fn, ti, to in CENAS:
        if a - 1e-6 <= t < b:
            nv = legenda_v50(fn(t, a, b), orig)
            if ti is not None and t < a + FUSAO:
                k = sm((t - a) / FUSAO); nv = cv2.addWeighted(legenda_v50(HELD[ti].copy(), orig), 1 - k, nv, k, 0)
            if to is not None and t > b - FUSAO:
                k = sm((b - t) / FUSAO); nv = cv2.addWeighted(legenda_v50(HELD[to].copy(), orig), 1 - k, nv, k, 0)
            return nv
    return orig

def main():
    v50, saida = sys.argv[1], sys.argv[2]
    ti = float(sys.argv[3]) if len(sys.argv) > 3 else 0; tf = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
    prepara_pills(v50); prepara_held(v50)
    cap = cv2.VideoCapture(v50); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if ti > 0: cap.set(cv2.CAP_PROP_POS_FRAMES, int(ti * FPS))
    i0 = int(ti * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', saida],
                         stdin=subprocess.PIPE)
    i = i0
    while i < n and i / FPS < tf:
        ok, f = cap.read()
        if not ok: break
        p.stdin.write(quadro(f, i / FPS).tobytes()); i += 1
        if i % 300 == 0: print(f'{i / FPS:.0f}s', flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    main()
