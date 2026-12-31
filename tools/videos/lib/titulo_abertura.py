"""Título da abertura (sala de cinema) no padrão de todos os vídeos: MAIÚSCULAS, letra reta e tamanho da capa; cabeçalho com a marca primeiro.
Regra do André (31/12/2026). Nasceu em video4/titulo_v15.py; os vídeos 5, 7 e 8 já saíram neste padrão.
uso: python3 titulo_abertura.py entrada.mp4 saida.mp4 VIDEO [teto]   (TESTE=capa.jpg gera /tmp/t.jpg)"""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/..', AQ]
import pcf_visual as P
from PIL import Image, ImageDraw
W = 1080
# linha 1, linha 2, A e B (trecho), T1 (1º quadro do título), ini (antes da sala), firme de/até (título parado), limpo (sem título), cheio (título parado), fim (já na cena seguinte)
CFG = {2: ('O BRASIL TROCOU A NOVELA', 'PELO DORAMA', 300, 426, 316, 300, 328, 419, 314, 400, 427)}
V = int(sys.argv[3]) if len(sys.argv) > 3 else 2; L1, L2, A, B, T1, INI, F0, F1, LIMPO, CHEIO, FIM = CFG[V]
def cabe(d, s, t, mx):
    while d.textlength(s, font=P.font(P.BAR, t)) > mx: t -= 2
    return P.font(P.BAR, t)
def camada(e1, e2):     # RGBA do título em 1080 x 330, a partir de y = 1040
    im = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = L1; f = cabe(d, s, 108, 930); q = d.textbbox((0, 0), s, font=f); Q1 = d.textbbox((0, 0), 'O', font=f)[1]; y = 28 + 20 * (1 - e1)
    d.text((540 - (q[0] + q[2]) / 2 + 3, y - Q1 + 3), s, font=f, fill=(0, 0, 0, int(200 * e1))); d.text((540 - (q[0] + q[2]) / 2, y - Q1), s, font=f, fill=(247, 238, 218, int(255 * e1)))
    if e2 > 0:
        o = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); s = L2; f = cabe(d, s, 154, 900); q = d.textbbox((0, 0), s, font=f); w = q[2] - q[0]
        d.rectangle((540 - w / 2 - 36, 142, 540 + w / 2 + 36, 306), fill=(178, 30, 36, 255)); d.text((540 - (q[0] + q[2]) / 2, 224 - (d.textbbox((0, 0), 'NAE', font=f)[1] + q[3]) / 2), s, font=f, fill=(255, 238, 225, 255))
        o.putalpha(o.getchannel('A').point(lambda v: int(v * e2))); im = Image.alpha_composite(im, o)
    a = np.asarray(im).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255
def monta(ent):
    c = cv2.VideoCapture(ent); g = lambda n: (c.set(1, n), c.read()[1].astype(np.float32))[1]
    limpo, cheio, ini, fim = g(LIMPO), g(CHEIO), g(INI), g(FIM); R, C = slice(1040, 1370), slice(100, 190)
    d = np.abs(limpo[C] - 0).max(2); hy = cheio[C]; m = hy.max(2) > 90; m[:, :150] = 0; m[:, 930:] = 0; xs = np.where(m.any(0))[0]; ys = np.where(m.any(1))[0]; x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    buracos = sorted(np.argsort(-np.diff(xs), kind='stable')[:2]); p1 = xs[buracos[0]] + 1; p2 = xs[buracos[1]] + 1; q1 = xs[buracos[0] + 1]; q2 = xs[buracos[1] + 1]      # SESSÃO | · | PIPOCA
    tr = hy.copy(); fundo = np.minimum(hy, np.median(hy, axis=(0, 1))); tr[y0 - 3:y1 + 3, x0 - 3:x1 + 3] = cv2.GaussianBlur(fundo, (0, 0), 6)[y0 - 3:y1 + 3, x0 - 3:x1 + 3]
    la, lb = p1 - x0, x1 - q2; Y = slice(y0 - 2, y1 + 2); g1 = q1 - p1; tr[Y, x0:x0 + lb] = hy[Y, q2:x1]; tr[Y, x0 + lb + g1:x0 + lb + g1 + (p2 - q1)] = hy[Y, q1:p2]; tr[Y, x1 - la:x1] = hy[Y, x0:p1]
    dC = tr - hy
    def fn(i, f):
        q = f.astype(np.float32); S = slice(C.start + y0 - 2, C.start + y1 + 2) if i < F0 else slice(1040, 1130); k = 1.
        if i < F0 or i > F1: hp = lambda z: (z[S].mean(2) - cv2.GaussianBlur(z[S].mean(2), (0, 0), 5))[:, 230:850]; a = hp(cheio); k = float(np.clip((hp(q) * a).sum() / (a * a).sum(), 0, 1))
        q[C] += dC * k
        if i >= T1:
            e = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3; cor, al = camada(e((i - T1) / 13.5), e((i - T1 - 10.5) / 12)); novo = limpo[R] * (1 - al) + cor * al
            q[R] = novo if i <= F1 else q[R] + (novo - cheio[R]) * k
        return np.clip(q, 0, 255).astype(np.uint8)
    return [(A, B, fn)]
if __name__ == '__main__':
    TR = monta(sys.argv[1])
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(sys.argv[1]); r = []
        for i in [int(x) for x in np.linspace(A, T1, 3)] + [T1 + 4, T1 + 9, T1 + 14, T1 + 22, CHEIO, F1] + [int(x) for x in np.linspace(F1 + 1, B - 1, 4)]: c.set(1, i); r.append(cv2.resize(TR[0][2](i, c.read()[1])[:1800], (288, 480), interpolation=3))
        r.append(cv2.resize(cv2.imread(os.environ['TESTE']), (288, 512))[:480] if os.path.exists(os.environ['TESTE']) else r[0]); cv2.imwrite('/tmp/t.jpg', np.vstack([np.hstack(r[:7]), np.hstack(r[7:])])); raise SystemExit
    from remenda_trecho import remenda
    remenda(sys.argv[1], sys.argv[2], TR, int(sys.argv[4]) if len(sys.argv) > 4 else 33_000_000)
