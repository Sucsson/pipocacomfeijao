# Vídeo 1 (Truman) v59 — troca as 9 cenas feitas por código da v58 (padrão dos vídeos 5 e 6, pedido do André 22/12/2026):
# 6 ilustrações do ChatGPT animadas (arte/v59_*.png), o contador "15.000.000" e o "DOG FOOD" saem por recorte do próprio
# trecho, o carimbo SÍNDROME DE TRUMAN sai do consultório. Resto quadro a quadro igual à v58; legenda e marca copiadas.
# Áudio: audio_v59.wav do Agente 09 (pop, batida e carimbo órfãos retirados; ping e bipes mantidos porque a cena nova
# tem a ação: janela que acende em 28,45 s e LEDs das câmeras nos bipes).
# Uso: python3 video1_v59.py v58.mp4 audio_v59.wav saida.mp4 [quadro_ini quadro_fim]
import sys, os, math, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arte_v51 import (Cam, cam_lerp, img, acabamento, brilho, Particulas, legenda_v50, W, H, FPS)
from pcf_visual import sm, eo, lerp, cl
from arte_v51 import mascara_legenda, Y0L, Y1L

T = lambda i: i / FPS

def rampa(i, a, b): return min(1.0, max(0.0, (i - a) / max(1, b - a)))

def janela_luz(fr, cam, rect, k, cor, esc=0.12):
    """apaga (k=0) ou acende (k=1) a luz de uma janela da ilustração: escurece e dessatura a região, máscara suave"""
    if k >= 1: return fr
    (ax, ay), (bx, by) = cam.p(rect[0], rect[1]), cam.p(rect[2], rect[3])
    x0, y0, x1, y1 = int(max(0, ax)), int(max(0, ay)), int(min(W, bx)), int(min(H, by))
    if x1 - x0 < 4 or y1 - y0 < 4: return fr
    m = np.zeros((y1 - y0, x1 - x0), np.float32); pad = max(3, int(0.06 * (x1 - x0)))
    m[pad:-pad, pad:-pad] = 1; m = cv2.GaussianBlur(m, (0, 0), pad * 0.6)[..., None] * (1 - k)
    reg = fr[y0:y1, x0:x1].astype(np.float32); g = reg.mean(2, keepdims=True)
    apagado = (0.6 * g + 0.4 * reg) * esc + np.array(cor, np.float32) * 0.02
    fr[y0:y1, x0:x1] = (reg * (1 - m) + apagado * m).astype(np.uint8); return fr

def chuva(fr, t, seed, n=170, k=0.16, ang=0.12):
    r = np.random.default_rng(seed); ov = np.zeros((H // 2, W // 2), np.uint8)
    x = r.uniform(0, W // 2, n); y0 = r.uniform(0, H // 2, n); v = r.uniform(900, 1400, n) / 2; L = r.uniform(14, 30, n)
    for i in range(n):
        y = (y0[i] + v[i] * t) % (H // 2 + 40) - 20; xx = x[i] + ang * y
        cv2.line(ov, (int(xx), int(y)), (int(xx + ang * L[i]), int(y + L[i])), 200, 1, cv2.LINE_AA)
    ov = cv2.resize(ov, (W, H))
    return cv2.addWeighted(fr, 1, cv2.merge([ov, ov, ov]), k, 0)

# ---------------- cenas novas (i = quadro da v58) ----------------
NEVE = Particulas(140, 3, (60, 90, 900, 900), (6, 38), (1.2, 3.2), (255, 250, 245), 0.75)
def c_globo(i):              # 13,0 "Todo mundo conhece o filme. A cidade que era um cenário"
    t = T(i); u = rampa(i, 390, 484)
    cam = cam_lerp(u, (1.02, 0.5, 0.42), (1.32, 0.5, 0.40))
    fr = cam.render(img('v59_globo'))
    fr = brilho(fr, cam.p(500, 290), 300 * cam.s / 1.15, (150, 215, 255), 0.45 + 0.12 * math.sin(t * 9) * math.sin(t * 3.7))
    msk = np.zeros((H, W), np.float32); c = cam.p(470, 520)
    cv2.circle(msk, (int(c[0]), int(c[1])), int(450 * cam.s), 1, -1, cv2.LINE_AA)
    fr = NEVE.desenha(fr, t, cam, 1.0, cv2.GaussianBlur(msk, (0, 0), 6)[..., None])
    return acabamento(fr, t, vhs=False)

def c_cinema(i):             # 21,4 "e todo mundo saiu do cinema aliviado. Ainda bem que isso é ficção"
    t = T(i); u = rampa(i, 642, 773)
    cam = cam_lerp(u, (1.28, 0.36, 0.52), (1.42, 0.78, 0.44))
    fr = cam.render(img('v59_cinema_chuva'))
    liga = sm(rampa(i, 732, 745))                                   # a TV da vitrine se acende em "ficção"
    fr = brilho(fr, cam.p(800, 615), 230 * cam.s / 1.15, (255, 190, 110), (0.25 + 0.55 * liga) * (0.85 + 0.15 * math.sin(t * 23)))
    fr = chuva(fr, t, 11)
    return acabamento(fr, t, vhs=False)

def c_toquio(i):             # 25,4 "Só que cinco meses antes, no Japão, já existia um Truman de verdade" — a janela acende no ping
    t = T(i); u = rampa(i, 761, 916)
    cam = cam_lerp(u, (1.0, 0.5, 0.40), (1.7, 0.505, 0.575))
    fr = cam.render(img('v59_toquio'))
    liga = sm(rampa(i, 853, 858))
    fr = janela_luz(fr, cam, (420, 900, 560, 1012), liga, (60, 40, 20))
    fr = brilho(fr, cam.p(490, 962), 210 * cam.s / 1.15, (255, 170, 60), 0.55 * liga * (0.9 + 0.1 * math.sin(t * 17)))
    pisca = 0.5 + 0.5 * math.sin(t * 4.0)                                         # luz de topo da torre
    fr = brilho(fr, cam.p(818, 40), 40 * cam.s, (90, 90, 255), 0.6 * pisca)
    return acabamento(fr, t, vhs=False)

def c_palco(i):              # 76,3 "só que montado dentro de um estúdio, e do outro lado estava a plateia, ao vivo"
    t = T(i); u = sm(rampa(i, 2290, 2366))
    cam = Cam(lerp(1.95, 1.02, u), lerp(0.40, 0.5, u), lerp(0.40, 0.52, u))      # do quarto para o palco e a plateia
    fr = cam.render(img('v59_palco'))
    for j, (x, y, q) in enumerate(((115, 180, 2322), (735, 100, 2330), (495, 272, 2338), (838, 30, 2346))):
        k = sm(rampa(i, q, q + 5))                                                   # refletores acendem um a um
        fr = brilho(fr, cam.p(x, y), 170 * cam.s / 1.15, (150, 210, 255), 0.5 * k)
    fr = brilho(fr, cam.p(510, 465), 120 * cam.s / 1.15, (120, 200, 255), 0.25 + 0.05 * math.sin(t * 5))
    tally = sm(rampa(i, 2392, 2396)) * (0.75 + 0.25 * math.sin(t * 8))           # luz de "no ar" da câmera em "ao vivo"
    fr = brilho(fr, cam.p(62, 625), 60 * cam.s / 1.15, (40, 40, 255), 0.9 * tally)
    return acabamento(fr, t, vhs=False)

def c_cartaz(i):             # 86,5 "Repara nas datas. O filme parecia exagero, e a TV já estava fazendo"
    t = T(i); u = sm(rampa(i, 2650, 2722))
    cam = Cam(1.42, 0.62, lerp(0.66, 0.17, u))                                      # do cartaz sobe para a janela
    fr = cam.render(img('v59_cartaz'))
    for x in (395, 625, 857):
        fr = brilho(fr, cam.p(x, 590), 120 * cam.s / 1.15, (110, 190, 255), 0.25 + 0.04 * math.sin(t * 6 + x))
    fr = brilho(fr, cam.p(812, 318), 200 * cam.s / 1.15, (255, 170, 80), 0.35 + 0.2 * abs(math.sin(t * 11)) * math.sin(t * 3.1))
    fr = chuva(fr, t, 21, 120, 0.12)
    return acabamento(fr, t, vhs=False)

BIPES = [94.412, 94.564, 94.718, 95.029, 95.358, 95.508, 95.675, 95.83]
LEDS = [(330, 387), (190, 468), (802, 382), (905, 467), (345, 389), (812, 384)]
def c_casa(i):               # 92,0 "Um ano depois, a Holanda estreou o Big Brother, agora com todo mundo sabendo das câmeras"
    t = T(i); u = rampa(i, 2757, 2911)
    cam = cam_lerp(u, (1.0, 0.5, 0.55), (1.38, 0.56, 0.36))
    fr = cam.render(img('v59_casa_vidro'))
    fr = brilho(fr, cam.p(290, 572), 90 * cam.s / 1.15, (255, 160, 60), 0.3 + 0.08 * math.sin(t * 13))   # TV dentro da casa
    for j, (x, y) in enumerate(LEDS[:4]):                                            # um LED acende a cada bipe; no REC, todos
        k = 0.0
        for n, b in enumerate(BIPES):
            if n % 4 == j and t >= b: k = max(k, 1.0 if t - b < 0.12 else 0.55)
        if t >= 95.95: k = 0.8 + 0.2 * math.sin(t * 12)
        fr = brilho(fr, cam.p(x, y), 34 * cam.s / 1.15, (40, 40, 255), 1.1 * k)
    return acabamento(fr, t, vhs=False)

# ---------------- consertos dentro do próprio trecho (contador e DOG FOOD) ----------------
def recorta(fr, rect, z, ax, ay, rad=14, pill=None):
    """amplia o conteúdo do cartão (rect) por z, ancorado em (ax, ay) frações; mantém os cantos e a pílula da v58"""
    x0, y0, x1, y1 = rect; w, h = x1 - x0, y1 - y0
    if z <= 1.0005: return fr
    if pill:                                    # ponto fixo no centro da pílula, que é apagada antes de ampliar
        fx, fy = (pill[0] + pill[2]) / 2, (pill[1] + pill[3]) / 2
        src = fr.copy(); px0, py0, px1, py1 = pill
        mk = np.zeros(fr.shape[:2], np.uint8); mk[py0 - 4:py1 + 4, px0 - 4:px1 + 4] = 255
        src = cv2.inpaint(src, mk, 9, cv2.INPAINT_TELEA)
    else:
        fx, fy = x0 + w * ax, y0 + h * ay; src = fr
    M = np.float32([[z, 0, fx * (1 - z)], [0, z, fy * (1 - z)]])
    nv = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC)
    m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (x0 + rad, y0), (x1 - rad, y1), 255, -1)
    cv2.rectangle(m, (x0, y0 + rad), (x1, y1 - rad), 255, -1)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad), (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        cv2.circle(m, (cx, cy), rad, 255, -1, cv2.LINE_AA)
    if pill:
        px0, py0, px1, py1 = pill; r = (py1 - py0) // 2
        cv2.rectangle(m, (px0 + r, py0), (px1 - r, py1), 0, -1)
        cv2.circle(m, (px0 + r, py0 + r), r, 0, -1, cv2.LINE_AA); cv2.circle(m, (px1 - r, py0 + r), r, 0, -1, cv2.LINE_AA)
    mm = cv2.GaussianBlur(m, (3, 3), 0).astype(np.float32)[..., None] / 255
    return (nv * mm + fr * (1 - mm)).astype(np.uint8)

CARD_A = (70, 250, 1010, 1188); PILL_A = (98, 1107, 478, 1175)
def conserto_contador(fr, i):     # 52,2–56,9: aproxima o trecho até o contador sair do quadro, e volta devagar no seguinte
    z = 1.0 + 0.2 * sm(rampa(i, 1540, 1563)) * (1 - sm(rampa(i, 1690, 1712)))
    return recorta(fr, CARD_A, z, 0.42, 1.0, pill=PILL_A)

CARD_B = (70, 250, 1010, 1080)
def conserto_dogfood(fr, i):      # 59,5–62,4: close no rosto e no pacote (o letreiro fica fora) e abre quando ele some
    z = 1.0 + 0.42 * sm(rampa(i, 1768, 1790)) * (1 - sm(rampa(i, 1856, 1872)))
    return recorta(fr, CARD_B, z, 0.38, 0.0, rad=4)

# ---------------- carimbo SÍNDROME DE TRUMAN: tapado com o próprio consultório limpo ----------------
REF_LIMPO = 3108; BOX = (60, 1450, 1020, 1660)
class SemCarimbo:
    def __init__(self, cap):
        cap.set(1, REF_LIMPO); self.ref = cap.read()[1]; self.ult = None; self.R = None
        x0, y0, x1, y1 = BOX; m = np.zeros((H, W), np.float32); m[y0 + 12:y1 - 12, x0 + 12:x1 - 12] = 1
        self.m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
        self.viz = np.zeros((H, W), np.uint8); self.viz[1000:1780, :] = 255; self.viz[y0 - 10:y1 + 10, :] = 0; self.viz[1235:1385] = 0
    def limpo(self, fr):
        a = cv2.cvtColor(self.ref, cv2.COLOR_BGR2GRAY).astype(np.float32); b = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
        Wm = np.eye(2, 3, dtype=np.float32)
        try:
            _, Wm = cv2.findTransformECC(b, a, Wm, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), self.viz, 5)
        except cv2.error: pass
        return cv2.warpAffine(self.ref, Wm, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    def __call__(self, fr, i):
        if i < 3156:
            lp = self.limpo(fr); self.ult = (lp.astype(np.float32), fr.astype(np.float32))
            return (lp * self.m + fr * (1 - self.m)).astype(np.uint8)
        if self.R is None:
            c = cv2.VideoCapture(SRC); c.set(1, 3166); self.R = c.read()[1].astype(np.float32)
        lp, st = self.ult                                   # fusão com Reality: mede quanto do consultório ainda resta
        sl = (slice(150, 1200, 8), slice(0, W, 8))
        d = (st - self.R)[sl]; a = float(((fr.astype(np.float32) - self.R)[sl] * d).sum() / max(1.0, (d * d).sum()))
        a = min(1.0, max(0.0, a))
        return np.clip(fr + a * self.m * (lp - st), 0, 255).astype(np.uint8)

# ---------------- legenda e marca copiadas da v58 ----------------
CAB = {}
def letras(nv, orig):
    """legenda da v58 por máscara (arte_v51) e a marca do topo da v58 por máscara fixa"""
    band = orig[Y0L:Y1L]; m = mascara_legenda(band)
    if m.any():
        mm = cv2.dilate(m.astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
        mm = cv2.GaussianBlur(mm, (5, 5), 0).astype(np.float32)[..., None] / 255
        nv[Y0L:Y1L] = (band * mm + nv[Y0L:Y1L] * (1 - mm)).astype(np.uint8)
    if not CAB:
        cap = cv2.VideoCapture(SRC); cap.set(1, 1830); f = cap.read()[1][55:125]
        m = (f.max(2) > 60).astype(np.uint8) * 255; m = cv2.dilate(m, np.ones((3, 3), np.uint8))
        CAB['p'] = f; CAB['m'] = cv2.GaussianBlur(m, (3, 3), 0).astype(np.float32)[..., None] / 255
    reg = nv[55:125].astype(np.float32) * (1 - 0.55 * CAB['m'])                    # leve sombra para a marca ler em fundo claro
    nv[55:125] = (CAB['p'] * CAB['m'] + reg * (1 - CAB['m'])).astype(np.uint8)
    return nv

SRC = '/home/claude/v1r/v58.mp4'
# ---------------- montagem ----------------
# (quadro inicial, quadro final exclusivo, cena, fusão de entrada sobre a v58, fusão de saída sobre a v58)
NOVAS = [(390, 485, c_globo, None, (468, 485)),            # entra em corte seco depois dos flashes (sem o trecho do Truman)
         (642, 767, c_cinema, (642, 656), None), (761, 918, c_toquio, None, (903, 918)),
         (2290, 2431, c_palco, (2290, 2301), (2414, 2431)),
         (2596, 2771, c_cartaz, (2596, 2608), None), (2757, 2912, c_casa, None, (2903, 2912))]
CRUZ = {(761, 767), (2757, 2771)}     # passagens entre duas cenas novas

def quadro(orig, i, carimbo):
    if 1540 <= i < 1712: return conserto_contador(orig, i)
    if 1768 <= i < 1872: return conserto_dogfood(orig, i)
    if 3110 <= i < 3165: return carimbo(orig, i)
    ativas = [(a, b, fn, fi, fo) for a, b, fn, fi, fo in NOVAS if a <= i < b]
    if not ativas: return orig
    if len(ativas) == 2:                                            # fusão entre duas cenas novas
        (a1, b1, f1, _, _), (a2, b2, f2, _, _) = ativas; k = sm(rampa(i, a2, b1 - 1))
        nv = cv2.addWeighted(f1(i), 1 - k, f2(i), k, 0)
    else:
        a, b, fn, fi, fo = ativas[0]; nv = fn(i); k = 1.0
        if fi: k = min(k, 1 - (1 - rampa(i, fi[0], fi[1])) ** 3)     # a cena antiga quase não aparece na fusão
        if fo: k = min(k, 1 - rampa(i, fo[0], fo[1]) ** 3)
        if k < 1: nv = cv2.addWeighted(nv, k, orig, 1 - k, 0)
    return letras(nv, orig)

def main():
    global SRC
    src, aud, out = sys.argv[1:4]; SRC = src
    q0, q1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 10 ** 9)
    cap = cv2.VideoCapture(src); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); q1 = min(q1, n)
    carimbo = SemCarimbo(cap); cap.set(1, q0)
    ss = '-ss %.4f -t %.4f ' % (q0 / FPS, (q1 - q0) / FPS)
    p = subprocess.Popen(('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - ' + ss + '-i %s -map 0:v -map 1:a '
                          '-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest %s') % (aud, out),
                         shell=True, stdin=subprocess.PIPE)
    for i in range(q0, q1):
        ok, f = cap.read()
        if not ok: break
        p.stdin.write(quadro(f, i, carimbo).tobytes())
        if i % 300 == 0: print(i, flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    main()
