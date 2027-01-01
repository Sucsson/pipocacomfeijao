"""Vídeo 7 (31/12/2026): tira a linha de progresso do player e a setinha que entravam no trecho de 100 Years de 1:40,2 a 1:40,6.
uso: python3 tira_player.py entrada.mp4 saida.mp4 [teto]"""
import os, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
def fn(i, f):
    a, b = f[1152:1155, 12:1068].mean(0), f[1165:1168, 12:1068].mean(0); t = np.linspace(0, 1, 11)[:, None, None]; f[1155:1166, 12:1068] = (a * (1 - t) + b * t).astype(np.uint8)
    m = np.zeros((20, 40), np.uint8); m[3:17, 8:33] = 1; f[1168:1188, 521:561] = cv2.inpaint(f[1168:1188, 521:561].copy(), m, 4, cv2.INPAINT_TELEA); return f
if __name__ == '__main__':
    from remenda_trecho import remenda
    remenda(sys.argv[1], sys.argv[2], [(3006, 3018, fn)], int(sys.argv[3]) if len(sys.argv) > 3 else 31_900_000)
