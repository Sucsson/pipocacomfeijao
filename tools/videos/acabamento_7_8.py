"""Vídeos 7 e 8: acabamentos de 31/12/2026 depois do Agente 10. 7 (v8): re_malk sem a barra do player. 8 (v7): IMDb 7,5 no card e crédito sem título nos trechos do filme em mistério.
uso: python3 acabamento_7_8.py N entrada.mp4 saida.mp4 [base7.mp4 antiga7.mp4]     TESTE=quadros gera /tmp/a78.jpg"""
import os, sys, cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/lib', AQ + '/truman']
import pcf_visual as P
def sete(base, antiga):
    import moldura_unica as U
    T = U.trechos(7, base, antiga); T = T[0] if isinstance(T, tuple) else T; g = U.abre(base); h = [f for a, b, f in T if a <= 3060 < b][0]; 
    def fn(i, f):
        o = h(i, g(i).copy())
        if 3005 <= i <= 3018: u = np.linspace(0, 1, 50)[:, None, None]; o[1825:1875] = o[1822:1825].mean(0) * (1 - u) + o[1875:1878].mean(0) * u          # a barra também aparecia, desfocada, no fundo
        return o
    return [(3000, 3120, fn)]
def oito(ent):
    import acabamento_v70 as A
    ft = P.font(P.INTR, 21); tx = 'Trechos de filme'; L = ft.getlength(tx)
    def cred(i, f):
        k = min(1, P.sm((i - CR[0]) / 8), P.sm((CR[1] - i) / 8)); g = P.pil(f.copy(), lambda d, im: d.text((1064 - L, 1202), tx, font=ft, fill=(190, 179, 160))); return cv2.addWeighted(f, 1 - k, g, k, 0)
    return [A.nota(8, ent, None, AQ + '/assets/cards_padrao/video8.png')] + ([(CR[0], CR[1], cred)] if CR else [])
CR = (3114, 3634)
if __name__ == '__main__':
    n, ent, sai = int(sys.argv[1]), sys.argv[2], sys.argv[3]; TR = sete(*sys.argv[4:6]) if n == 7 else oito(ent)
    if os.environ.get('TESTE'):
        c = cv2.VideoCapture(ent); L = []
        for i in map(int, os.environ['TESTE'].split(',')): c.set(1, i); f = c.read()[1]; f = next((h(i, f) for a, b, h in TR if a <= i < b), f); L.append(cv2.resize(f, (270, 480), interpolation=3)); cv2.putText(L[-1], str(i), (4, 20), 0, .6, (0, 255, 0), 1)
        while len(L) % 8: L.append(L[0] * 0)
        cv2.imwrite('/tmp/a78.jpg', np.vstack([np.hstack(L[k:k + 8]) for k in range(0, len(L), 8)])); sys.exit()
    from remenda_trecho import remenda
    remenda(ent, sai, TR, 31_500_000)
