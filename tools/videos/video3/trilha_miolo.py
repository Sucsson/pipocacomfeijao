"""Vídeo 3 · v15: trilha do miolo (0:18 em diante), que estava só com a voz. Uma música por obra; nas falas originais dos filmes a trilha quase some.
uso: python3 trilha_miolo.py base.mp4 palavras.json pasta_14s pasta_7s A|B|C saida.wav   (pastas: video4/opcoes_viradas.py e opcoes_trilha.py)"""
import sys, os, json, re, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../lib', AQ + '/../video7']
import cama as K
BASE, PALJ, P14, P7, OP, SAI = sys.argv[1:7]; sys.argv = ['x', 'A', '/tmp/x.wav']
import trilhas7 as T7
_s = open(AQ + '/../video6/trilhas6.py').read(); G6 = {}; exec(_s[:_s.index('def proposta(op)')], G6)
BK = AQ + '/../assets/musicas/eleven/'; ek = lambda n, a, b: (lambda: K.le(BK + n + '.mp3', a, b)); w14 = lambda n: (lambda: K.le(f'{P14}/{n}.wav')[:int(13.2 * K.SR)]); w7 = lambda n: (lambda: K.le(f'{P7}/{n}.wav')[:int(6.3 * K.SR)])
def s6(op, nome, d): return lambda: G6['reverb'](G6['secao'](op, nome, d + 1), 2.2, .3)[:int(d * K.SR)]
def bossa(op, d):
    def f(): T7.T = lambda t: t; P = T7.Pista('b', 0, d + 1); T7.abertura(P, op); return T7.sala(P.y)[int(.15 * K.SR):int((.15 + d) * K.SR)]
    return f
M = {   # vilão · arquivo · Forrest · Casablanca · Apollo (1970 → 1995) · Efeito Mandela · Mandela livre · realidade paralela · jantar do cometa · acervo e fecho
 'A': [ek('epico-orquestral-tragico-A', 1, 19), ek('orquestra-desenho-anos-30-B', 1, 14), s6('C', 'reflexao', 12), ek('noir-jazz-tensao-A', 2, 13), ek('superacao-anos-70-fanfarra-C', 0, 19.6), ek('misterio-caixa-de-musica-C', 2, 16), s6('B', 'reflexao', 12), w14('iluminado_C_coro_estranho'), ek('misterio-caixa-de-musica-A', 3, 19.5), bossa('A', 12)],
 'B': [s6('B', 'procura', 19), s6('A', 'gancho', 13), s6('A', 'reflexao', 12), s6('C', 'aftersun', 9), s6('A', 'sintese', 20), s6('A', 'tokyo', 13), s6('C', 'reflexao', 12), s6('B', 'sintese', 8.5), s6('C', 'procura', 27), bossa('B', 12)],
 'C': [w14('suspense_B_coracao_metais'), w14('suspense_C_relogio_sintetizador'), s6('C', 'aftersun', 12), w7('iluminado_B_valsa_do_salao'), w7('iluminado_A_sintetizador_solene'), w14('berberian_B_fita_magnetica'), s6('A', 'aftersun', 12), w14('iluminado_C_coro_estranho'), w14('tubarao_C_coracao_e_boia'), bossa('C', 12)]}[OP]
TR = [(17.95, 36.65, 'o vilão, o abismo, a frase', .6, .25), (40.2, 52.5, 'procurando no arquivo', .5, .6), (51.9, 63.2, 'Forrest: ternura no banco da praça', .6, .6), (62.6, 71.2, 'Casablanca: fumaça e piano', .6, .5),
      (70.8, 90.6, 'Apollo 13: da nave ao filme', .5, .7), (90.0, 102.7, 'isso tem nome: estranheza', .7, .6), (102.1, 113.0, 'Mandela livre; a memória que remenda', .7, .7), (112.4, 120.6, 'e se fosse uma realidade paralela?', .7, .7), (119.9, 146.5, 'o jantar, o cometa, a outra casa', .7, .6), (145.8, 157.25, 'acervo e fecho: tema da página', .6, .5)]
CAT = [(a, b, s, (lambda k=k: K.cauda(M[k](), g=.6)), fi, fo, -30, -25) for k, (a, b, s, fi, fo) in enumerate(TR)]
K.soma(K.le(BASE), CAT, json.load(open(PALJ)), [(54.0, 58.9, -13), (65.9, 69.4, -13), (76.9, 79.3, -5), (84.1, 85.9, -9)], SAI)
