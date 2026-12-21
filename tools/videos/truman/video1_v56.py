# Vídeo 1 (Truman) v56 = v55 + três acertos pedidos pelo André (21/12/2026):
#  1) marca d'água "PIPOCA COM FEIJÃO · SESSÃO 001" nos trechos em tela cheia que estavam sem ela
#     (câmera de vigilância 0:39–0:43 e Reality 1:38–1:46);
#  2) card do acervo no padrão escuro (o mesmo do vídeo 5, premissa Experimentos psicológicos), grande, sobre o fundo
#     quente das animações, legenda descida para baixo do card, sem a pílula LINK NA BIO;
#  3) pergunta final sobre a sala de cinema desfocada (fundo_pergunta_cinema.png), mantendo o texto e os botões da base.
# Entrada: o vídeo sem som da v55 (mesma contagem de quadros da base). Uso: python3 video1_v56.py v55_video.mp4 saida.mp4
import sys, os, subprocess, numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import arte_v51 as A
from pcf_visual import sm, eo, cover, W, H

A.Y0L, A.Y1L = 1262, 1402
FPS = 30
TV = os.path.join(AQUI, '..') + '/'
BG_QUENTE = cover(cv2.imread(TV + 'assets/fundo_quente_animacoes.png'), W, H, .5, .5, 1.0)
CINE = cv2.imread(TV + 'assets/fundo_pergunta_cinema.png')

# ---- 1) marca do topo (copiada de um quadro da própria base com a marca sobre fundo liso)
MARCA_T = 120.0
SEM_MARCA = [(6.00, 8.65), (39.40, 43.00), (98.05, 106.45)]
_y = np.arange(170, dtype=np.float32)[:, None, None]
GRAD = 0.35 + 0.65 * np.clip(_y / 170, 0, 1)
MARCA = None
LEG_ANTES = None
def poe_marca(fr):
    band, m = MARCA
    fr[:170] = (fr[:170].astype(np.float32) * GRAD).astype(np.uint8)
    fr[:150] = (band * m + fr[:150] * (1 - m)).astype(np.uint8)
    return fr

# ---- 2) card
_CI = cv2.imread(os.path.join(AQUI, 'card', 'card_reality.png'), cv2.IMREAD_UNCHANGED)
CHh = 1380; CW = int(round(CHh * _CI.shape[1] / _CI.shape[0]))
if CW > 1000: CW = 1000; CHh = int(round(CW * _CI.shape[0] / _CI.shape[1]))
_CR = cv2.resize(_CI, (CW, CHh), interpolation=cv2.INTER_AREA)
CARD = (111.90, 117.60)
def cena_card(t, base):
    t0 = CARD[0]; fr = BG_QUENTE.astype(np.float32) * sm((t - t0) / 0.3)
    e = eo((t - 112.0) / 0.6); tl = max(0, t - 112.0)
    if e > 0:
        sc = 0.95 + 0.05 * sm(tl / 6.0); cw, chh = int(CW * sc), int(CHh * sc)
        cr = cv2.resize(_CR, (cw, chh), interpolation=cv2.INTER_AREA)
        y0 = 190 + int(120 * (1 - e)) + (CHh - chh) // 3; x0 = (W - cw) // 2
        a = cr[..., 3:4].astype(np.float32) / 255 * e
        gl = 1.0 + 0.10 * (0.5 + 0.5 * np.sin(tl * 2.4)) * min(1, tl / 1.5)
        fr[y0:y0 + chh, x0:x0 + cw] = np.clip(cr[..., :3].astype(np.float32) * gl, 0, 255) * a + fr[y0:y0 + chh, x0:x0 + cw] * (1 - a)
    fr = fr.astype(np.uint8)
    if t < 112.35: base = LEG_ANTES                                   # o card antigo da base passa voando pela legenda
    band = base[A.Y0L:A.Y1L]; m = A.mascara_legenda(band)           # legenda da base, descida para baixo do card
    if m.any():
        mm = cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8) * 255, np.ones((7, 7), np.uint8)), (5, 5), 0).astype(np.float32)[..., None] / 255
        D = 150; fr[A.Y0L + D:A.Y1L + D] = (band * mm + fr[A.Y0L + D:A.Y1L + D] * (1 - mm)).astype(np.uint8)
    return poe_marca(fr)

# ---- 3) pergunta: o texto e os botões da base sobre a sala de cinema desfocada
PERG = (117.60, 124.95)
def cena_perg(t, base):
    bgc = cover(CINE, W, H, .5, .5, 1.0 + 0.05 * sm((t - PERG[0]) / 7.0)).astype(np.float32)
    bgc *= np.clip((124.95 - t) / 0.35, 0, 1)                           # escurece junto com a passagem para a tela final
    f = base.astype(np.float32); lum = f.max(2)
    a = np.clip((lum - 46) / 22, 0, 1)                                 # o fundo da base é escuro e liso
    a = cv2.GaussianBlur(a, (3, 3), 0)[..., None]
    return (f * a + bgc * (1 - a)).astype(np.uint8)

def quadro(fr, t):
    if CARD[0] <= t < CARD[1]:
        nv = cena_card(t, fr)
        if t > CARD[1] - 0.3:                                            # passa para a sala do cinema
            k = sm((t - (CARD[1] - 0.3)) / 0.3); nv = cv2.addWeighted(nv, 1 - k, cena_perg(PERG[0], fr * 0), k, 0)
        return nv
    if PERG[0] <= t < PERG[1]: return cena_perg(t, fr)
    if any(a <= t < b for a, b in SEM_MARCA): return poe_marca(fr.copy())
    return fr

def main():
    global MARCA, LEG_ANTES
    src, saida = sys.argv[1], sys.argv[2]
    cap = cv2.VideoCapture(src); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(MARCA_T * FPS)); g = cap.read()[1][:150]
    m = (g.max(2) > 70).astype(np.uint8) * 255
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (3, 3), 0).astype(np.float32)[..., None] / 255
    MARCA = (g.astype(np.float32), m)
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(111.85 * FPS))); LEG_ANTES = cap.read()[1]
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', saida], stdin=subprocess.PIPE)
    i = 0
    while i < n:
        ok, f = cap.read()
        if not ok: break
        p.stdin.write(quadro(f, i / FPS).tobytes()); i += 1
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    main()
