"""Vídeo 4 · v15: imagem completa a partir da v13 (h/v4.mp4): dez ilustrações (cenas_v14, com o arco preso aos golpes do som) + título da abertura (titulo_v15).
uso: python3 monta_v15.py v13.mp4 saida.mp4 [teto]"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import cenas_v14 as C, titulo_v15 as T
from remenda_trecho import remenda
remenda(sys.argv[1], sys.argv[2], sorted(T.monta(sys.argv[1]) + C.monta(sys.argv[1]), key=lambda x: x[0]), int(sys.argv[3]) if len(sys.argv) > 3 else 33_000_000)
