# Capa de sessão no padrão das capas 1–3 (feita para a grade 3:4 do perfil), a partir da capa do vídeo 3:
# sala de cinema, moldura dourada, @ no pé; troca o cabeçalho, a imagem da tela e o título (sem selo, decisão do André de 21/12/2026).
# uso: python3 capa_sessao.py imagem_da_tela.png saida.png "SESSÃO 004" "O que dá medo no cinema" "Não é a Imagem" [fx] [fy]
import sys, cv2, numpy as np
from PIL import Image
A = '/home/claude/pipocacomfeijao/tools/videos/assets/'
src, out, sessao, l1, l2 = sys.argv[1:6]; fx = float(sys.argv[6]) if len(sys.argv) > 6 else .5; fy = float(sys.argv[7]) if len(sys.argv) > 7 else .5
base = cv2.imread(A + 'capa_video3_referencia.png'); limpa = cv2.imread(A + 'sala_cinema_base.png'); H, W = base.shape[:2]
# troca o miolo (cabeçalho e área do título) pela sala limpa, mantendo a moldura e o @ da capa original
cap = base.copy()
for (y0, y1) in ((100, 175), (1015, 1340)): cap[y0:y1, 50:W - 50] = limpa[y0:y1, 50:W - 50]
cap[1105:1195, 32:W - 32] = limpa[1105:1195, 32:W - 32]
# imagem na tela (com a borda da tela original)
Q = np.float32([(279, 398), (1012, 316), (1028, 1000), (279, 1000)])
im = cv2.imread(src); qw, qh = 760, 660; sh, sw = im.shape[:2]
if sw / sh > qw / qh: cw = int(sh * qw / qh); x0 = int(min(max(fx * sw - cw / 2, 0), sw - cw)); im = im[:, x0:x0 + cw]
else: ch = int(sw * qh / qw); y0 = int(min(max(fy * sh - ch / 2, 0), sh - ch)); im = im[y0:y0 + ch]
M = cv2.getPerspectiveTransform(np.float32([(0, 0), (im.shape[1], 0), (im.shape[1], im.shape[0]), (0, im.shape[0])]), Q)
wv = cv2.warpPerspective(im, M, (W, H)).astype(np.float32)
m = np.zeros((H, W), np.float32); cv2.fillConvexPoly(m, Q.astype(np.int32), 1.0); m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
cap = (cap * (1 - m) + wv * 0.92 * m).astype(np.uint8)
from titulo_sem_selo import cabecalho, titulo      # cabeçalho e título comuns a todas as capas
pim = Image.fromarray(cv2.cvtColor(cap, cv2.COLOR_BGR2RGB))
titulo(cabecalho(pim, sessao), l1, l2).save(out); print('ok', out)
