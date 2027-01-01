"""Vídeo 1 v69: a legenda a partir de 0:13 tinha letra própria (104 px, 73 px de altura; os outros vídeos usam 82 px, 56 px de altura) e amarelo só em
algumas palavras. Apaga a letra antiga (redesenhada em cima dela mesma, para saber o pixel exato) e escreve no padrão de todos: 82 px, y=1290
(y=1600 na cena do card) e a palavra falada em amarelo.
uso: python3 legenda_padrao_v69.py entrada.mp4 saida.mp4 [teto]     (TESTE=q1,q2,... gera /tmp/lp.jpg)"""
import os, sys, json, subprocess, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/..', AQ + '/../lib']
import pcf_visual as P
from PIL import Image, ImageDraw
W, H = 1080, 1920
T = '''406-417 TODO MUNDO CONHECE|418-441 O FILME|442-458 A CIDADE QUE|459-483 ERA UM CENÁRIO|484-524 A VIDA INTEIRA TRANSMITIDA|525-567 SEM O PROTAGONISTA SABER|580-603 ESTREOU EM JUNHO|604-652 DE 1998|653-676 E TODO MUNDO SAIU|677-712 DO CINEMA ALIVIADO
713-730 AINDA BEM QUE|731-755 ISSO É FICÇÃO|777-793 SÓ QUE CINCO|794-819 MESES ANTES|820-844 NO JAPÃO|845-866 JÁ EXISTIA UM|867-898 TRUMAN DE VERDADE|918-939 UM COMEDIANTE DE|940-965 22 ANOS|966-1008 APELIDADO DE NASUBI|1009-1035 BERINJELA|1036-1058 PASSOU NUM TESTE|1059-1083 PARA A TV
1106-1123 LEVARAM ELE PARA|1124-1161 UM APARTAMENTO VAZIO|1162-1190 TIRARAM A ROUPA DELE|1191-1223 E DERAM A REGRA|1245-1277 ELE SÓ SAIRIA DALI|1278-1313 QUANDO GANHASSE UM MILHÃO|1314-1330 DE IENES EM|1331-1365 SORTEIOS DE REVISTA|1379-1401 ELE SABIA QUE TINHA|1402-1434 UMA CÂMERA NO QUARTO|1435-1457 MAS ACHAVA QUE AQUILO
1458-1468 IA VIRAR UM|1469-1498 PROGRAMA UM DIA|1510-1531 NÃO SABIA QUE|1532-1561 TODA SEMANA|1562-1598 CERCA DE 15 MILHÕES|1599-1636 DE PESSOAS ASSISTIAM À|1637-1668 VIDA DELE NA TV|1691-1714 ELE PASSAVA O DIA|1715-1742 PREENCHENDO CARTÕES DE|1743-1770 SORTEIO E VIVIA|1771-1798 DO QUE GANHAVA|1799-1817 QUANDO GANHOU RAÇÃO|1818-1841 DE CACHORRO|1842-1883 COMEU RAÇÃO DE CACHORRO
1903-1921 FICOU ASSIM POR|1922-1953 15 MESES|1954-1976 E QUANDO FINALMENTE|1977-2003 BATEU A META|2004-2034 NÃO FOI PARA CASA|2043-2059 FOI LEVADO PARA|2060-2088 OUTRO APARTAMENTO|2089-2116 E MANDARAM TIRAR A|2117-2139 ROUPA DE NOVO|2189-2230 O FINAL PARECE ROTEIRO|2231-2258 COLOCARAM ELE NUM QUARTO|2259-2288 IGUAL AO DELE|2289-2314 SÓ QUE MONTADO DENTRO|2315-2340 DE UM ESTÚDIO|2341-2358 E DO OUTRO LADO|2359-2388 ESTAVA A PLATEIA|2389-2410 AO VIVO
2430-2449 TUDO ISSO ESTÁ NO|2450-2493 DOCUMENTÁRIO THE CONTESTANT|2494-2528 DE 2023|2534-2550 COM O PRÓPRIO|2551-2586 NASUBI CONTANDO|2607-2641 REPARA NAS DATAS|2653-2700 O FILME PARECIA EXAGERO|2701-2711 E A TV|2712-2753 JÁ ESTAVA FAZENDO|2772-2798 UM ANO DEPOIS|2799-2819 A HOLANDA ESTREOU|2820-2844 O BIG BROTHER|2845-2873 AGORA COM TODO MUNDO|2874-2914 SABENDO DAS CÂMERAS|2915-2947 E EM NOVA YORK
2948-2984 PSIQUIATRAS COMEÇARAM A ATENDER|2985-3025 PESSOAS CONVENCIDAS DE QUE|3026-3046 A PRÓPRIA VIDA|3047-3075 ERA UM REALITY|3083-3102 E DERAM A ISSO|3103-3134 O NOME DO FILME|3155-3174 NA ITÁLIA|3175-3221 ESSA OBSESSÃO VIROU CINEMA|3233-3254 REALITY|3255-3284 DE 2012|3285-3301 CONTA A HISTÓRIA DE|3302-3330 UM PEIXEIRO DE NÁPOLES|3331-3364 OBCECADO EM ENTRAR|3365-3391 NO BIG BROTHER
3403-3429 GANHOU O GRANDE PRÊMIO|3430-3451 EM CANNES E É|3452-3489 BASEADO NUM CASO REAL|3490-3509 QUE ACONTECEU COM O|3510-3545 CUNHADO DO DIRETOR|3566-3577 TEM MUITO MAIS HISTÓRIA|3845-3871 JÁ ME SEGUE AQUI|3872-3887 PORQUE EU SIGO COM|3888-3924 CRITÉRIO NA CURADORIA E|3925-3968 CAOS NA COMBINAÇÃO
*3574-3593 TEM MUITO MAIS HISTÓRIA|*3594-3616 ASSIM NO ACERVO DO|*3617-3651 PIPOCA COM FEIJÃO|*3654-3663 O LINK TÁ|*3666-3682 NA BIO'''
GR = []
for x in T.replace('\n', '|').split('|'): r, t = x.split(' ', 1); c = r[0] == '*'; a, b = map(int, r.strip('*').split('-')); GR.append([a, b, t, c])
def corpo(t):          # regra de tamanho da legenda antiga
    for s in (104, 94, 84, 74):
        if P.font(P.BAR, s).getlength(t) <= 980: break
    return s
def velha(t, c, y0):          # letra e contorno antigos, na posição exata; e a caixa de cada palavra
    s = corpo(t); f = P.font(P.BAR, s); ws = t.split(); sp = f.getlength(' '); wid = sum(f.getlength(w) for w in ws) + sp * (len(ws) - 1); x = (1080 - wid) / 2; A = np.zeros((170, W), np.float32); I = []
    fr = Image.new('L', (W, 170)); d = ImageDraw.Draw(fr)
    for w in ws:
        k = Image.new('L', (W, 170)); ImageDraw.Draw(k).text((x, 15), w, font=f, fill=255); I.append(np.array(k)); d.text((x, 15), w, font=f, fill=255, stroke_width=5, stroke_fill=255); x += f.getlength(w) + sp
    return np.array(fr), I, y0 - 15
def nova(fr, t, k, y, peso=1.):
    f = P.font(P.BAR, 82); ws = t.split()
    if f.getlength(t) > 960:          # frase longa demais para 82 px: entra em duas partes, como nos outros vídeos
        n = {'PSIQUIATRAS': 2, 'DOCUMENTÁRIO': 1}[ws[0]]; t, k = (' '.join(ws[:n]), k) if k < n else (' '.join(ws[n:]), k - n)
    a, b = y - 20, y + 130; o = fr[a:b].copy(); pim = Image.fromarray(cv2.cvtColor(o, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pim); f = P.font(P.BAR, 82); ws = t.split(); x = (W - d.textlength(t, font=f)) / 2
    for j, w in enumerate(ws): col = P.GOLD if j == k else (255, 250, 240) if j < k else (150, 140, 130); d.text((x + 3, 24), w, font=f, fill=(0, 0, 0)); d.text((x, 20), w, font=f, fill=col); x += d.textlength(w + ' ', font=f)
    n = cv2.cvtColor(np.array(pim), cv2.COLOR_RGB2BGR); fr[a:b] = n if peso >= 1 else cv2.addWeighted(n, peso, o, 1 - peso, 0); return fr
def le(ent, y, h):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', ent, '-an', '-vf', f'crop={W}:{h}:0:{y}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE).stdout; return np.frombuffer(p, np.uint8).reshape(-1, h, W, 3)
def prepara(ent):
    BA = {False: (1240, le(ent, 1240, 220)), True: (1560, le(ent, 1560, 220))}; R = []
    def posicao(c, i, t):          # altura exata do texto antigo
        y0, B = BA[c]; g = B[i].max(2); best = None
        for dy in range(-25, 26):
            y = (1273 if not c else 1596) + dy; F, I, top = velha(t, c, y); I = np.max(I, 0); a = top - y0; lo, hi = max(0, a), min(220, a + 170); m = I[lo - a:hi - a] > 200; s = (F[lo - a:hi - a] > 200) & (I[lo - a:hi - a] < 30); e = g[lo:hi][m].mean() - g[lo:hi][s].mean()
            if best is None or e > best[0]: best = (e, y)
        return best
    ya, yb = posicao(False, 470, 'ERA UM CENÁRIO'), posicao(True, 3640, 'PIPOCA COM FEIJÃO'); print('altura antiga', ya, yb)
    for n, (a, b, t, c) in enumerate(GR):
        y0, B = BA[c]; y = (yb if c else ya)[1]; F, I, top = velha(t.replace('NÁPOLES', 'NAPOLES') if False else t, c, y); off = top - y0; U = np.max(I, 0); lo, hi = max(0, off), min(220, off + 170); sl = slice(lo - off, hi - off); anel = (F[sl] > 200) & (U[sl] < 30); NU = [cv2.erode((x[sl] > 200).astype(np.uint8), np.ones((3, 3))) > 0 for x in I]
        def mede(i): g = B[i][lo:hi].max(2).astype(np.float32); r = g[anel].mean(); return [float(g[m].mean() - r) for m in NU]
        viz = [g for g in GR if g[3] == c]; j = viz.index(GR[n]); p0 = viz[j - 1][1] + 1 if j else a - 12; p1 = viz[j + 1][0] - 1 if j + 1 < len(viz) else b + 12
        Q = {i: mede(i) for i in range(max(p0, a - 12), min(p1, b + 12) + 1)}; pres = {i: max(0, max(v)) for i, v in Q.items() if min(v) > 14}
        if not pres: print('SEM TEXTO', a, b, t); continue
        a1, b1 = min(pres), max(pres) + 3 * (a == 3566); ini = [next((i for i in range(a1, b1 + 1) if i in Q and Q[i][k] > 155), b1 + 1) for k in range(len(I))]; forte = np.median([max(Q[i]) for i in range(a1, b1 + 1) if max(Q[i]) > 155] or [220])
        mk = np.zeros((H, W), np.uint8); mk[top:top + 170] = F; mk = cv2.dilate((mk > 20).astype(np.uint8), np.ones((7, 7)))
        pe = {i: 1. if max(Q[i]) > .8 * forte else float(np.clip(max(Q[i]) / forte, 0, 1)) for i in range(a1, b1 + 1)}; R.append((a1, b1, t, 1600 if c else 1290, mk, ini, pe, top))
        if abs(a1 - a) > 2 or abs(b1 - b) > 2 or any(x > b1 for x in ini): print((a, b), '->', (a1, b1), t, ini)
    return R
def limpa(f, mk, top):
    a, b = top - 30, min(H, top + 200); r = f[a:b]; m = mk[a:b]; q = cv2.resize(cv2.inpaint(cv2.resize(r, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), (cv2.resize(m, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) > 0).astype(np.uint8), 4, cv2.INPAINT_TELEA), (W, b - a), interpolation=cv2.INTER_CUBIC)
    s = cv2.GaussianBlur(q, (0, 0), 5); w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]; w = np.maximum(w, m[..., None]); f[a:b] = np.clip(r * (1 - w) + (q * .5 + s * .5) * w, 0, 255); return f
def trechos(ent):
    R = prepara(ent)
    FX = np.clip(np.minimum((np.arange(1232, 1440) - 1231) / 7, (1439 - np.arange(1232, 1440)) / 24), 0, 1)[:, None, None]
    def fn(i, f):
        L = [g for g in R if g[0] <= i <= g[1]]; f = f.copy()
        for g in L: f = limpa(f, g[4], g[7])
        if 3167 <= i <= 3389: z = f[1232:1440].astype(np.float32); f[1232:1440] = np.clip(z * (1 - FX) + cv2.GaussianBlur(cv2.medianBlur(f[1232:1440], 61), (0, 0), 22).astype(np.float32) * FX, 0, 255)          # fundo desfocado: some com manchas antigas
        for a, b, t, y, mk, ini, pe, top in L: f = nova(f, t, max([k for k, q in enumerate(ini) if q <= i] or [0 if i >= ini[0] else -1]), y, pe[i])
        return f
    J = []
    for g in sorted(R + [(3167, 3389)], key=lambda g: g[0]):
        if J and g[0] <= J[-1][1]: J[-1][1] = max(J[-1][1], g[1] + 1)
        else: J.append([g[0], g[1] + 1])
    return [(a, b, fn) for a, b in J], R
if __name__ == '__main__':
    ent = sys.argv[1]; TR, R = trechos(ent)
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); L = []
        for i in map(int, os.environ['TESTE'].split(',')):
            c.set(1, i); f = c.read()[1]; y = 1560 if 3574 < i < 3700 else 1250; h = next((z(i, f) for a, b, z in TR if a <= i < b), f); L.append(np.vstack([f[y:y + 160], h[y:y + 160]])[::2, ::2].copy()); cv2.putText(L[-1], str(i), (4, 14), 0, .45, (0, 255, 0), 1)
        while len(L) % 4: L.append(L[0] * 0)
        cv2.imwrite('/tmp/lp.jpg', np.vstack([np.hstack(L[k:k + 4]) for k in range(0, len(L), 4)])); raise SystemExit
    from remenda_trecho import remenda
    remenda(ent, sys.argv[2], TR, int(sys.argv[3]) if len(sys.argv) > 3 else 31_000_000)
