# Cabeçalho e título padrão das capas (21/12/2026): "PIPOCA COM FEIJÃO · SESSÃO 00X" no topo; sem selo amarelo; bloco centrado entre a tela e o emblema; a faixa vermelha
# começa abaixo das letras que descem (q, g, p) e envolve as da 2ª linha.
# uso: python3 titulo_sem_selo.py capa_entrada.png saida.png "SESSÃO 007" "1ª linha" "2ª linha" [opsz: 144 nas capas 4+, 14 nas capas 1-3]
import sys, os
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))
TOPO, PE = 1003, 1385          # fim da tela e começo do emblema da poltrona
def fonte(s, opsz):
    f = ImageFont.truetype(R + '/public/fonts/fraunces-latin-opsz-normal.woff2', s); f.set_variation_by_axes([opsz, 800]); return f
def cabe(t, s, larg, opsz):
    while fonte(s, opsz).getlength(t) > larg: s -= 1
    return fonte(s, opsz)
def sala():   # sala limpa; escurece o borrão do retoque antigo entre o título e a poltrona (y 1190-1334)
    im = Image.open(R + '/tools/videos/assets/sala_cinema_base.png').convert('RGB'); W, H = im.size
    m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); d.rectangle((90, 1200, W - 90, 1420), fill=150); d.rectangle((205, 1240, 875, 1420), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(14)); corte = Image.new('L', im.size, 0); d = ImageDraw.Draw(corte)
    d.polygon([(0, 0), (W, 0), (W, 1318), (1012, 1318), (985, 1333), (838, 1339), (800, 1334), (540, 1331), (290, 1334), (252, 1339), (100, 1333), (70, 1318), (0, 1318)], fill=255)
    return Image.composite(Image.new('RGB', im.size, (4, 2, 3)), im, ImageChops.multiply(m, corte.filter(ImageFilter.GaussianBlur(1.2))))
def titulo(im, l1, l2, opsz=144):
    W, H = im.size; limpa = sala()
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle((34, TOPO + 6, W - 35, 1362), fill=255); m = m.filter(ImageFilter.GaussianBlur(2))
    im = Image.composite(limpa, im, m)
    f1 = cabe(l1, 84, 940, opsz); f2 = cabe(l2, 118, 900, opsz)
    b1 = f1.getbbox(l1); b2 = f2.getbbox(l2); h1 = b1[3] - b1[1]; faixa = b2[3] - b2[1] + 46; vao = 20
    y = TOPO + (PE - TOPO - (h1 + vao + faixa)) / 2 - 4; x1 = W / 2 - f1.getlength(l1) / 2; x2 = W / 2 - f2.getlength(l2) / 2
    s = Image.new('L', im.size, 0); ImageDraw.Draw(s).text((x1 + 2, y - b1[1] + 4), l1, font=f1, fill=220); s = s.filter(ImageFilter.GaussianBlur(4)); im.paste((0, 0, 0), (0, 0), s)
    d = ImageDraw.Draw(im); d.text((x1, y - b1[1]), l1, font=f1, fill=(244, 233, 210))
    t = y + h1 + vao; d.rectangle((x2 - 34, t, W - x2 + 34, t + faixa), fill=(180, 30, 36)); d.text((x2, t + 23 - b2[1]), l2, font=f2, fill=(255, 248, 240))
    return im
def cabecalho(im, sessao):
    W, H = im.size; limpa = Image.open(R + '/tools/videos/assets/sala_cinema_base.png').convert('RGB')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle((56, 104, W - 57, 170), fill=255); im = Image.composite(limpa, im, m.filter(ImageFilter.GaussianBlur(2)))
    d = ImageDraw.Draw(im); f = ImageFont.truetype(R + '/public/fonts/barlow-condensed-latin-700-normal.woff2', 36); t = f'PIPOCA COM FEIJÃO  ·  {sessao}'
    x = (W - sum(f.getlength(c) + 10 for c in t) + 10) / 2
    for c in t: d.text((x, 118), c, font=f, fill=(226, 206, 170)); x += f.getlength(c) + 10
    return im
if __name__ == '__main__':
    e, s, ses, l1, l2 = sys.argv[1:6]; titulo(cabecalho(Image.open(e).convert('RGB'), ses), l1, l2, int(sys.argv[6]) if len(sys.argv) > 6 else 144).save(s)
