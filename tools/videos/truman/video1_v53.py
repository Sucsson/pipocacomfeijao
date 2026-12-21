# Vídeo 1 (Truman) v53 — remontagem a partir da v50 (21/12/2026), depois do retorno do André sobre a v52:
#  - vídeo real onde ele existe (Nasubi comendo a ração, o quarto montado no estúdio); ilustração só onde havia animação;
#  - trechos de filme no perfil do vídeo 5: quadro nítido com borda dourada sobre o próprio trecho desfocado e escurecido;
#  - cortes por fusão entre imagens em movimento (sem quadro congelado longo);
#  - etiquetas só com nomes que a voz não diz (Tomoaki Hamatsu, Clair Titley, Matteo Garrone);
#  - legenda e marca do topo copiadas da v50.
# Uso: python3 video1_v53.py v50.mp4 saida.mp4 [t_ini t_fim]
import sys, os, subprocess, numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import arte_v51 as A
from pcf_visual import topo, credito, sm, escurece, cover, W, H

FPS = 30
CR_TRUMAN = 'Imagens: O Show de Truman (1998) · Paramount Pictures'
CR_NASUBI = 'Imagens: Susunu! Denpa Shōnen (1998) · Nippon TV'
CR_REAL = 'Imagens: Reality (2012) · direção de Matteo Garrone'

# recortes limpos do trecho dentro do quadro da v50 (x0, y0, x1, y1): abaixo das etiquetas antigas, acima do degradê
CROP = (0, 255, 1080, 1037)          # 1080x782 (≈ 4:3 de VHS)
CROP_DOG = (0, 255, 1080, 950)       # sem o letreiro DOG FOOD antigo
CROP_SALA = (189, 410, 902, 903)     # dentro da TV emoldurada da v50: mesmo enquadramento do CROP_Q (casado por template)
CROP_Q = (0, 290, 1080, 1037)        # quarto azul/placar: abaixo da faixa dourada da etiqueta antiga

def moldura(src, t, t0, cred):
    """perfil do vídeo 5: trecho nítido no tamanho certo, borda dourada e sombra, sobre o próprio trecho desfocado"""
    bg = cv2.GaussianBlur(cv2.resize(cover(src, W // 6, H // 6, .5, .5, 1.0), (W, H)), (0, 0), 6)
    fr = escurece(bg, 0.62)
    fw_ = 1020; fh_ = int(round(src.shape[0] * fw_ / src.shape[1])); z_ = 1.0 + 0.03 * min(1, (t - t0) / 4)
    fg = cv2.resize(src, (int(fw_ * z_), int(fh_ * z_)), interpolation=cv2.INTER_CUBIC)
    fg = fg[(fg.shape[0] - fh_) // 2:(fg.shape[0] - fh_) // 2 + fh_, (fg.shape[1] - fw_) // 2:(fg.shape[1] - fw_) // 2 + fw_]
    y0_ = 700 - fh_ // 2; x0_ = (W - fw_) // 2
    sh_ = fr[y0_ + 14:y0_ + fh_ + 14, x0_ + 10:x0_ + fw_ + 10]; fr[y0_ + 14:y0_ + fh_ + 14, x0_ + 10:x0_ + fw_ + 10] = (sh_ * 0.35).astype(np.uint8)
    fr[y0_ - 3:y0_ + fh_ + 3, x0_ - 3:x0_ + fw_ + 3] = (60, 170, 225)
    fr[y0_:y0_ + fh_, x0_:x0_ + fw_] = fg
    cy = min(y0_ + fh_ + 24, 1160)
    return credito(fr, cred, y=cy)

def pill_viva(fr, orig):
    """copia da v50 a etiqueta amarela do topo (só nos trechos em que ela fica)"""
    reg = orig[170:256, 200:880]; hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 1] > 120) & (hsv[..., 2] > 150)).astype(np.uint8) * 255
    if m.sum() < 255 * 2000: return fr
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    m = cv2.GaussianBlur(m, (3, 3), 0).astype(np.float32)[..., None] / 255
    fr[170:256, 200:880] = (reg * m + fr[170:256, 200:880] * (1 - m)).astype(np.uint8); return fr

# segmentos: (início na saída, tipo, a_limpo, b_limpo, parâmetros). a_limpo/b_limpo = trecho da v50 sem transição antiga;
# fora dele o quadro da v50 fica preso na borda (só durante a fusão de 0,3 s).
S = [
    (0.00, 'orig', 0.00, 6.25, {}),                                   # abertura no cinema (aprovada)
    (6.30, 'mold', 6.40, 14.70, {'crop': CROP, 'cred': CR_TRUMAN}),   # Seahaven, a mão no cenário, jornal, título
    (14.85, 'orig', 15.00, 18.65, {}),                                # "Fim" com a plateia (aprovada)
    (18.70, 'arte', None, None, {'fn': A.c_ceu}),
    (23.55, 'mold', 23.75, 32.35, {'crop': CROP, 'cred': CR_NASUBI, 'pill': (23.75, 29.60)}),   # Tomoaki Hamatsu
    (32.45, 'arte', None, None, {'fn': A.c_porta}),
    (39.78, 'arte', None, None, {'fn': A.c_camera}),
    (43.35, 'orig', 43.50, 49.00, {}),                                # plateia e família (recriações aprovadas)
    (49.05, 'arte', None, None, {'fn': A.c_cartoes}),
    (53.20, 'mold', 53.30, 56.10, {'crop': CROP_DOG, 'cred': CR_NASUBI}),   # ele comendo a ração (vídeo real)
    (56.15, 'arte', None, None, {'fn': A.c_estacoes}),
    (58.10, 'mold', 58.20, 70.10, {'crop': CROP_Q, 'cred': CR_NASUBI}),       # placar, outro apartamento, quarto igual
    (70.25, 'mold', 70.40, 73.70, {'crop': CROP_SALA, 'cred': CR_NASUBI, 'corte': True, 't0': 58.10}),  # o quarto montado no estúdio
    (71.20, 'arte', None, None, {'fn': 'estudio'}),
    (73.80, 'arte', None, None, {'fn': 'assiste'}),
    (79.80, 'arte', None, None, {'fn': A.c_cinema}),
    (85.75, 'carimbos', 85.60, 87.75, {}),
    (87.78, 'arte', None, None, {'fn': A.c_casa}),
    (91.28, 'arte', None, None, {'fn': A.c_consultorio}),
    (98.20, 'mold', 98.30, 106.30, {'crop': CROP, 'cred': CR_REAL}),
    (106.45, 'orig', 106.60, 108.25, {}),                             # Grand Prix (aprovado)
    (108.40, 'mold', 108.60, 111.80, {'crop': CROP, 'cred': CR_REAL}),  # Matteo Garrone
    (111.95, 'orig', 112.10, 1e9, {}),                                # card, pergunta, tela final
]
FUS = 0.3

def c_estudio(t, a, b):
    """a câmera recua do quarto (continua do vídeo real) e mostra a plateia — sem etiqueta"""
    cam = A.cam_lerp(A.sm((t - 71.25) / 1.7), (1.75, 0.28, 0.58), (1.04, 0.55, 0.45))
    fr = cam.render(A.img('estudio'))
    vivo = A.sm((t - 72.9) / 0.3)
    for i, (x, y) in enumerate([(120, 180), (300, 232), (468, 296), (668, 195), (870, 216)]):
        fl = 0.55 + 0.45 * vivo * (0.6 + 0.4 * np.sin(t * 7 + i * 1.7))
        fr = A.brilho(fr, cam.p(x, y), 170 * cam.s / 1.15, (150, 225, 255), 0.45 * fl)
    if 72.95 < t < 73.75:
        rng = np.random.default_rng(int(t * 15))
        for _ in range(3): fr = A.brilho(fr, cam.p(rng.uniform(420, 930), rng.uniform(300, 650)), 40, (255, 255, 255), 0.9)
    fr = A.estatica(fr, cam, (50, 750, 150, 850), t, 0.5)
    return A.acabamento(fr, t)

def c_assiste(t, a, b):
    fr = A.c_assiste(t, a, b)          # já traz a etiqueta DIREÇÃO: CLAIR TITLEY (nome que a voz não diz)
    return fr

ARTE = {'estudio': c_estudio, 'assiste': c_assiste}

class Fonte:
    """leitura sequencial da v50 com cache dos quadros presos nas bordas dos segmentos"""
    def __init__(self, path):
        self.path = path; self.cache = {}
        cap = cv2.VideoCapture(path)
        tempos = set()
        for s in S:
            if s[2] is not None: tempos.add(s[2]); tempos.add(min(s[3], 129.0))
        for tt in sorted(tempos):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(tt * FPS))); ok, f = cap.read()
            if ok: self.cache[round(tt, 2)] = A.sem_legenda(f)
    def quadro(self, orig, t, a, b):
        if a is None: return orig
        if t < a: return self.cache[round(a, 2)]
        if t > b: return self.cache[round(min(b, 129.0), 2)]
        return orig

def render_seg(j, t, orig, fonte):
    t0, kind, a, b, kw = S[j]
    t1 = S[j + 1][0] if j + 1 < len(S) else 1e9
    if kind == 'arte':
        fn = kw['fn']; fn = ARTE[fn] if isinstance(fn, str) else fn
        return fn(t, t0, t1)
    src = fonte.quadro(orig, t, a, b)
    if kind == 'orig': return src.copy()
    if kind == 'carimbos':
        return (src.astype(np.float32) * A.VIN_P).astype(np.uint8)
    x0, y0, x1, y1 = kw['crop']
    fr = moldura(np.ascontiguousarray(src[y0:y1, x0:x1]), t, kw.get('t0', t0), kw['cred'])
    if 'pill' in kw and kw['pill'][0] <= t <= kw['pill'][1]: fr = pill_viva(fr, orig)
    return fr

def quadro(orig, t, fonte):
    j = max(k for k, s in enumerate(S) if s[0] <= t)
    fr = render_seg(j, t, orig, fonte)
    if j + 1 < len(S) and t > S[j + 1][0] - FUS / 2 and not S[j + 1][4].get('corte'):                 # fusão para o próximo
        k = sm((t - (S[j + 1][0] - FUS / 2)) / FUS)
        fr = cv2.addWeighted(fr, 1 - k, render_seg(j + 1, t, orig, fonte), k, 0)
    elif j > 0 and t < S[j][0] + FUS / 2 and not S[j][4].get('corte'):                             # fusão vinda do anterior
        k = sm((t - (S[j][0] - FUS / 2)) / FUS)
        fr = cv2.addWeighted(render_seg(j - 1, t, orig, fonte), 1 - k, fr, k, 0)
    if S[j][1] == 'orig' and S[j][2] <= t <= S[j][3] and not (j + 1 < len(S) and t > S[j + 1][0] - FUS / 2) and not (t < S[j][0] + FUS / 2):
        return fr                                                     # quadro original inteiro: já tem legenda e marca
    return A.legenda_v50(fr, orig)

def main():
    v50, saida = sys.argv[1], sys.argv[2]
    ti = float(sys.argv[3]) if len(sys.argv) > 3 else 0; tf = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
    A.prepara_pills(v50); A.prepara_held(v50)
    fonte = Fonte(v50)
    cap = cv2.VideoCapture(v50); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if ti > 0: cap.set(cv2.CAP_PROP_POS_FRAMES, int(ti * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', saida], stdin=subprocess.PIPE)
    i = int(ti * FPS)
    while i < n and i / FPS < tf:
        ok, f = cap.read()
        if not ok: break
        p.stdin.write(quadro(f, i / FPS, fonte).tobytes()); i += 1
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    main()
