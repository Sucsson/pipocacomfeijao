# Capa de sessão no padrão das capas 1–3 (feita para a grade 3:4 do perfil), a partir da capa do vídeo 3:
# sala de cinema, moldura dourada, @ no pé; troca o cabeçalho, a imagem da tela, o selo e o título.
# uso: python3 capa_sessao.py imagem_da_tela.png saida.png "SESSÃO 004" "VOCÊ JÁ REPAROU?" "O que dá medo no cinema" "Não é a Imagem" [fx] [fy]
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/pipocacomfeijao/tools/videos/assets/'; FD = '/home/claude/pipocacomfeijao/public/fonts/'
src, out, sessao, selo, l1, l2 = sys.argv[1:7]; fx = float(sys.argv[7]) if len(sys.argv) > 7 else .5; fy = float(sys.argv[8]) if len(sys.argv) > 8 else .5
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
pim = Image.fromarray(cv2.cvtColor(cap, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pim)
def F(p, s, w=None):
    f = ImageFont.truetype(FD + p, s)
    if w:
        try: f.set_variation_by_axes([w] + [x['default'] for x in f.get_variation_axes()[1:]])
        except Exception: pass
    return f
# cabeçalho
f = F('barlow-condensed-latin-700-normal.woff2', 36); s_ = f"{sessao}  ·  PIPOCA COM FEIJÃO"; sp = 10
tw = sum(f.getlength(c) + sp for c in s_) - sp; x = (W - tw) / 2
for c in s_: d.text((x, 118), c, font=f, fill=(226, 206, 170)); x += f.getlength(c) + sp
# selo
f = F('barlow-condensed-latin-800-normal.woff2', 40); sp = 3; tw = sum(f.getlength(c) + sp for c in selo) - sp
d.rounded_rectangle((540 - tw / 2 - 30, 1030, 540 + tw / 2 + 30, 1090), radius=10, fill=(240, 196, 60))
x = 540 - tw / 2
for c in selo: d.text((x, 1038), c, font=f, fill=(25, 18, 14)); x += f.getlength(c) + sp
# título
f1 = F('fraunces-latin-opsz-normal.woff2', 74, 144)
for wt in (800,):
    try: f1.set_variation_by_axes([144, wt])
    except Exception: pass
w1 = d.textlength(l1, font=f1); d.text((540 - w1 / 2 + 3, 1112 + 3), l1, font=f1, fill=(0, 0, 0)); d.text((540 - w1 / 2, 1112), l1, font=f1, fill=(243, 231, 207))
s2 = 118
while True:   # 2ª linha cabe com respiro dentro da moldura (≤ 900 px)
    f2 = F('fraunces-latin-opsz-normal.woff2', s2)
    try: f2.set_variation_by_axes([144, 800])
    except Exception: pass
    w2 = d.textlength(l2, font=f2)
    if w2 <= 900 or s2 <= 70: break
    s2 -= 2
dy = (118 - s2) * 0.55
d.rectangle((540 - w2 / 2 - 36, 1198, 540 + w2 / 2 + 36, 1330), fill=(178, 30, 36))
d.text((540 - w2 / 2, 1196 + dy), l2, font=f2, fill=(255, 245, 235))
pim.save(out); print('ok', out)
