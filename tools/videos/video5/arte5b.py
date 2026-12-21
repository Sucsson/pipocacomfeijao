# Vídeo 5 — segunda leva de cenas de arte (21/12/2026): as cenas que eram desenhadas por código viraram ilustração animada.
# Disney: o esboço cercado (limpo -> caricaturas rindo -> nanquim) e as casas cuja luz vira o projetor.
# Stallone: o cabo de guerra pelo roteiro; a mão do produtor some e a ficha das luvas cai sobre as páginas.
# Coppola: o vinho que derrama moedas e ergue a cidade; a cidade desaba e sobra a coluna; o placar das fichas.
import numpy as np

def instala(g):
    exec(_CODIGO, g)

_CODIGO = r'''
for _n in ('esboco_a', 'esboco_b', 'esboco_c', 'casas', 'maos_a', 'maos_b', 'moedas_a', 'moedas_b'):
    ART[_n] = _ld(_n)
_cx, _cy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
_RN = np.sqrt(((_cx - 540) / 540) ** 2 + ((_cy - 820) / 820) ** 2)                 # distância normalizada do centro do esboço
_lb = cv2.cvtColor(ART['esboco_b'], cv2.COLOR_BGR2GRAY).astype(np.float32); _lc = cv2.cvtColor(ART['esboco_c'], cv2.COLOR_BGR2GRAY).astype(np.float32)
TINTA = np.clip((_lb - _lc - 35) / 60, 0, 1); TINTA = cv2.GaussianBlur(TINTA, (0, 0), 2)    # onde o nanquim existe na imagem C
_DT = np.sqrt((_cx - 505) ** 2 + ((_cy - 900) * 0.8) ** 2) / 900                       # distância do coração da mancha
_rr = np.random.default_rng(4); _NZ = cv2.resize(cv2.GaussianBlur(_rr.normal(0, 1, (H // 16, W // 16)).astype(np.float32), (0, 0), 1.2), (W, H)) * 0.12
BASE_ESC = (1 - 0.62 * np.clip((np.arange(H, dtype=np.float32) - 1060) / 260, 0, 1))[:, None, None]
def cena_esboco(t):
    a, b, c = ART['esboco_a'].astype(np.float32), ART['esboco_b'].astype(np.float32), ART['esboco_c'].astype(np.float32)
    # 1) "impossível aguentar mais de uma hora": a luz da janela passa sobre a folha, como as horas
    g1 = sm((t - R(7.6)) / 6.4)                           # 2) a imprensa: as caricaturas vão surgindo das margens para dentro, aos poucos
    m1 = np.clip((_RN + _NZ - (1.25 - 0.75 * g1)) / 0.12, 0, 1)[..., None] if g1 > 0 else 0
    fr = a * (1 - m1) + b * m1
    g2 = sm((t - R(14.5)) / 4.4)                          # 3) o orçamento: o nanquim se espalha do centro e engole a folha
    if g2 > 0:
        m2 = (TINTA * np.clip((g2 * 1.25 - _DT - _NZ) / 0.08, 0, 1))[..., None]
        fr = fr * (1 - m2) + c * m2
    ang = (t - R(3.86)) * 0.55                             # a faixa de sombra das horas atravessando a folha
    faixa = 0.5 + 0.5 * np.cos((_cx * math.cos(ang) + _cy * math.sin(ang)) / 520 - (t - R(3.86)) * 1.4)
    fr = fr * (0.80 + 0.20 * faixa[..., None])
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    f3 = int(t * 10)                                       # "teste de lápis": o desenho treme como animação antiga
    rr_ = np.random.default_rng(f3); M = cv2.getRotationMatrix2D((540, 760), rr_.uniform(-0.25, 0.25), 1.0); M[:, 2] += rr_.uniform(-1.6, 1.6, 2)
    fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    k = sm((t - R(3.86)) / 15.0)
    fr = cover(fr, W, H, .5, lerp(.50, .40, k), lerp(1.02, 1.16, k))
    fr = (fr.astype(np.float32) * BASE_ESC).astype(np.uint8)      # pé escuro para a legenda ler sobre o papel claro
    return grao(vinheta(fr), t, 0.6)

# as casas: as janelas apagam uma a uma e a luz delas vai para o projetor, que acende o facho
_D = ART['casas'].astype(np.float32)
_JAN = ((_D[..., 2] > 190) & (_D[..., 0] < 130) & (_cy > 600) & (_cy < 860)).astype(np.float32)
JAN1 = cv2.GaussianBlur(_JAN * (_cx < 380), (0, 0), 3)[..., None]; JAN2 = cv2.GaussianBlur(_JAN * ((_cx >= 380) & (_cx < 720)), (0, 0), 3)[..., None]
LENTE = (845, 805); CASA1 = (202, 712); CASA2 = (556, 712)
def cena_casas(t):
    fr = _D.copy()
    l1 = 1 - sm((t - R(19.44)) / 0.7); l2 = 1 - sm((t - R(20.96)) / 0.7)
    fr = fr * (1 - JAN1 * (1 - l1) * 0.85) * (1 - JAN2 * (1 - l2) * 0.85)
    im = Image.fromarray(cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    for (hx, hy), tk in ((CASA1, R(19.44)), (CASA2, R(20.96))):
        for j in range(7):                                   # a luz da casa vira faíscas que voam até a lente
            u = (t - tk - j * 0.09) / 1.5
            if 0 < u < 1:
                uu = eo(u); px = lerp(hx + (j - 3) * 12, LENTE[0], uu); py = lerp(hy, LENTE[1], uu) - 160 * math.sin(math.pi * uu)
                s_ = 10 + 6 * (1 - uu); do.ellipse((px - s_, py - s_, px + s_, py + s_), fill=(255, 214, 140, int(230 * (1 - 0.4 * uu))))
    lamp = sm((t - R(19.8)) / 3.8)
    lx, ly = LENTE; rl = 22 + 26 * lamp
    do.ellipse((lx - rl, ly - rl, lx + rl, ly + rl), fill=(255, 220, 150, int(70 + 120 * lamp)))
    if lamp > 0:       # o facho cresce na direção da câmera: ponte para a sala escura do banqueiro
        do.polygon([(lx, ly - 20), (lx, ly + 20), (-300, ly + 900 * lamp), (-300, ly - 500 * lamp)], fill=(255, 215, 150, int(34 * lamp)))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(4))); im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(45)))
    fr = bgr(im)
    k = sm((t - R(19.24)) / 5.0)
    fr = cover(fr, W, H, lerp(.45, .62, k), lerp(.45, .44, k), lerp(1.05, 1.18, k))
    flash = sm((t - R(23.7)) / 0.55)
    if flash > 0: fr = cv2.addWeighted(fr, 1 - 0.6 * flash, np.full_like(fr, (150, 210, 255)), 0.6 * flash, 0)
    return grao(vinheta(fr), t, 0.6)

# o cabo de guerra pelo roteiro
def cena_maos(t):
    t0 = R(52.86); tl = t - t0
    a = ART['maos_a']; b = ART['maos_b']
    x = sm((t - R(60.5)) / 1.0)                            # "ele recusou": a mão do produtor sai de cena
    fr = cv2.addWeighted(a, 1 - x, b, x, 0) if x > 0 else a.copy()
    tens = (0.45 + 0.55 * sm((t - R(56.2)) / 3.0)) * (1 - x)    # puxões alternados; na oferta o produtor ganha terreno
    puxa = math.sin(tl * 2.6) * 22 * tens + 30 * sm((t - R(56.2)) / 4.0) * (1 - x)
    treme = 4 * tens * math.sin(tl * 41)
    M = cv2.getRotationMatrix2D((540, 900), -0.9 * math.sin(tl * 2.6) * tens, 1.0); M[0, 2] += puxa + treme; M[1, 2] += 3 * tens * math.cos(tl * 33)
    fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    k = sm(tl / 11.0)
    fr = cover(fr, W, H, lerp(.56, .52, k), lerp(.52, .50, k), lerp(1.04, 1.16, k))
    im = rgba(vinheta(fr))
    u = (t - R(61.5)) / 0.8                                # "ou ele mesmo fazia o Rocky": a ficha das luvas cai sobre o roteiro
    if u > 0:
        vv = min(1, u); ang = 4 * math.pi * (1 - (1 - vv) ** 3); sx = abs(math.cos(ang))
        cy = lerp(560, 930, ob(min(1, u * 1.2)))
        fl = max(0, 1 - abs(u - 0.7) / 0.25)
        if fl > 0:
            hl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((600 - 300, 930 - 300, 600 + 300, 930 + 300), fill=(255, 220, 150, int(110 * fl)))
            im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(55)))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((600 - 140, 1060, 600 + 140, 1100), fill=(0, 0, 0, int(140 * min(1, u))))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
        chip(im, 600, cy, 160 * (1 + 0.02 * math.sin(max(0, t - R(62.4)) * 5)), 'si', min(1, u * 3), max(0.03, sx))
    return grao(bgr(im), t, 1.0)

# o vinho que vira moedas e ergue a cidade; a cidade desaba e sobra a coluna; o placar
BOCA = (352, 318)
def cena_moedas(t):
    t0 = R(86.68); tl = t - t0
    cai = sm((t - R(96.2)) / 1.4)                          # "bilheteria: apenas 14 milhões": a cidade desaba
    a = ART['moedas_a']; b = ART['moedas_b']
    fr = cv2.addWeighted(a, 1 - cai, b, cai, 0) if cai > 0 else a.copy()
    if 0 < cai < 1:     # tremor do desabamento
        s = 1 - cai; dx = int(9 * s * math.sin(t * 41)); dy = int(6 * s * math.cos(t * 33))
        fr = cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    luz = 0.92 + 0.08 * math.sin(t * 1.7)
    fr = np.clip(fr.astype(np.float32) * luz, 0, 255).astype(np.uint8)
    im = rgba(fr); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    rr = np.random.default_rng(2)
    fim = R(95.4)
    for k in range(140):                                   # moedas saindo da garrafa; o fio afina nas "últimas"
        tk = t0 + k * 0.07
        if tk > fim and k % 5: continue
        if tk > R(96.0): continue
        v = t - tk
        if v <= 0 or v > 1.3: continue
        x = BOCA[0] + v * rr.uniform(40, 120); y = BOCA[1] + 520 * v * v + 60 * v
        if y > 1000: continue
        s_ = rr.uniform(10, 16) * (0.35 + 0.65 * abs(math.cos(v * 10 + k)))
        do.ellipse((x - s_, y - 10, x + s_, y + 10), fill=(255, 205, 80, 255), outline=(160, 110, 30, 255))
    for k in range(70):                                    # brilhos e pó dourado no ar (mais forte depois do desabamento)
        px = rr.uniform(0, W); py0 = rr.uniform(200, 1150); sp = rr.uniform(8, 30)
        py = py0 - ((t * sp) % 300); a_ = (0.25 + 0.75 * cai) * max(0, math.sin(t * rr.uniform(1, 3) + k))
        if py > 1230: continue
        s_ = rr.uniform(1.5, 4); do.ellipse((px - s_, py - s_, px + s_, py + s_), fill=(255, 220, 140, int(200 * a_)))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(0.8)))
    # o placar: as fichas na mesa, diante das ruínas; a da fortuna racha
    for k, kind in enumerate(('ideia', 'si', 'fortuna')):
        cx = 230 + k * 310; u = eo((t - R(99.95) - 0.12 * k) / 0.45)
        if u <= 0: continue
        cy = 1100 + 40 * (1 - u); r = 135
        if kind != 'fortuna':
            g_ = 0.5 + 0.5 * math.sin((t - R(99.95)) * 3 + k)
            hl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((cx - 185, cy - 185, cx + 185, cy + 185), fill=(255, 210, 120, int((50 + 70 * g_) * u)))
            im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(32)))
            chip(im, cx, cy, r, kind, u)
        else:
            c = sm((t - R(100.6)) / 0.5); dx = 40 * c; dy = 40 * c * c
            base_ = _chip_base(kind).resize((2 * r, 2 * r), Image.LANCZOS)
            for side, sg in (('L', -1), ('R', 1)):
                pg = base_.crop((0, 0, r, 2 * r)) if side == 'L' else base_.crop((r, 0, 2 * r, 2 * r))
                pg = pg.rotate(-sg * 22 * c, expand=True, resample=Image.BICUBIC)
                if u < 1: pg.putalpha(pg.getchannel('A').point(lambda p: int(p * u)))
                im.alpha_composite(pg, (int(cx + (sg - 1) * r / 2 + sg * dx - (pg.width - r) / 2), int(cy - pg.height / 2 + dy)))
    fr = bgr(im)
    k = sm(tl / 16.0)
    fr = cover(fr, W, H, lerp(.5, .52, k), lerp(.40, .44, k), lerp(1.10, 1.0, k))
    return grao(vinheta(fr), t, 0.6)
'''
