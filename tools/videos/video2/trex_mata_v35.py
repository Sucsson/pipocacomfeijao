"""Vídeo 2 v35: o T-Rex do gancho ganha o mesmo fundo de mata que ele tem logo depois.
Uso: python3 trex_mata_v35.py entrada.mp4 saida.mp4   (TESTE=q1,q2 gera /tmp/tr.jpg)"""
import cv2, numpy as np, os, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W, H = 1080, 1920
eo = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def quadro(ent, n):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{(n - .5) / 30:.5f}', '-i', ent, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3)
I0, F0, F1 = 65.9, 89.4, 144.0      # início do quadro sozinho, do trio e do afastamento
Z = lambda i: 1 + .04 * ((i - I0) / 30 - .12)
def prepara(ent):      # dois quadros 900x1130 iguais: com a mata e no preto
    A = np.array([[.922015, 0, 40.755 + 0], [0, .922015, 66.913]])      # quadro 290 -> quadro 80 (medido, 1005 pontos)
    z = Z(80); P = np.array([[1 / z, 0, 450 - 540 / z], [0, 1 / z, 565 - 865 / z], [0, 0, 1]])
    A = P @ np.vstack([A, [0, 0, 1]]); m = quadro(ent, 290)[280:1450, 75:1005]
    A = A @ np.array([[1, 0, 75], [0, 1, 280], [0, 0, 1.]])
    t = cv2.warpAffine(quadro(ent, 80), P[:2], (900, 1130), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    t = cv2.copyMakeBorder(t[6:-6, 6:-6], 6, 6, 6, 6, cv2.BORDER_REPLICATE)
    M = cv2.warpAffine(m, A[:2], (900, 1130), flags=cv2.INTER_CUBIC); cob = cv2.erode(cv2.warpAffine(np.full(m.shape[:2], 255, np.uint8), A[:2], (900, 1130)), np.ones((9, 9)), borderValue=0)
    # onde a cena da mata não alcança (beirada): mata sem o bicho por trás do dinossauro do quadro preto
    d = cv2.morphologyEx((t.max(2) > 16).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5))); k = cv2.connectedComponentsWithStats(d); d = (k[1] == 1 + np.argmax(k[2][1:, 4])).astype(np.uint8)
    lv = (cob > 0) & (cv2.dilate(d, np.ones((19, 19))) == 0); J = cv2.inpaint(cv2.resize(M, (225, 283)), (cv2.resize(lv.astype(np.uint8), (225, 283), interpolation=0) == 0).astype(np.uint8), 5, cv2.INPAINT_TELEA); J = cv2.resize(J, (900, 1130), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    d = cv2.erode(d, np.ones((3, 3))); d[-14:] = 0
    a = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.2)[..., None]; q = J * (1 - a) + t * a; w = cv2.GaussianBlur(cv2.erode(cob, np.ones((9, 9)), borderValue=0).astype(np.float32) / 255, (0, 0), 2)[..., None]
    return np.clip(M * w + q * (1 - w), 0, 255).astype(np.uint8), t
def geo(i):
    if i < 86:
        e = eo((i - I0) / 9); return e, 150 - 60 * e, 380 - 80 * e, 780 + 120 * e, 970 + 160 * e, Z(i)
    e = eo((i - F0) / 13.5); s = eo((i - F1) / 10.5)
    return e, 210 + 510 * e + 14 * s, 500 + 60 * e, 450 - 130 * e, 565 - 85 * e, 1
def faz(M, T):
    def fn(i, f):
        a, x, y, w, h, z = geo(i)
        if a <= 0 or 86 <= i < 92: return f
        x, y, w, h = int(x), int(y), int(w), int(h); s = h / 1130
        # recorte alinhado à direita, altura inteira; zoom no centro
        B = np.array([[s * z, 0, (w - 900 * s) * z + w / 2 * (1 - z)], [0, s * z, h / 2 * (1 - z)]])
        L = [cv2.warpAffine(cv2.GaussianBlur(k, (0, 0), .45 / s) if s < .8 else k, B, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32) for k in (M, T)]
        m = np.zeros((h, w), np.float32); m[3:h - 2, 3:w - 2] = 1; r = f[y:y + h, x:x + w].astype(np.float32)
        n = L[0] if a > .97 else r + a * (L[0] - L[1] * (i >= 70))
        m = m[..., None]; f[y:y + h, x:x + w] = np.clip(n * m + r * (1 - m), 0, 255).astype(np.uint8); return f
    return fn
if __name__ == '__main__':
    ent, sai = sys.argv[1:3]; fn = faz(*prepara(ent))
    if os.environ.get('TESTE'):
        L = []
        for q in map(int, os.environ['TESTE'].split(',')):
            g = quadro(ent, q).copy(); g = cv2.resize(fn(q, g) if q < 195 else g, (360, 640), interpolation=cv2.INTER_AREA)[60:520]; cv2.putText(g, str(q), (4, 16), 0, .5, (0, 255, 0), 1); L.append(g)
        while len(L) % 6: L.append(L[-1] * 0)
        cv2.imwrite('/tmp/tr.jpg', np.vstack([np.hstack(L[k:k + 6]) for k in range(0, len(L), 6)])); sys.exit()
    from remenda_trecho import remenda
    remenda(ent, sai, [(66, 195, fn)], 31_000_000)
