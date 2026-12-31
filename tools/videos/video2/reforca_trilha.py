"""Vídeo 2 · v32: a partitura dele (trilha_v2.py) seguia a regra antiga "entra, segura e some" (parâmetro tom). Agora cada bloco toca até o fim,
no mesmo tempo da original; só entra o que faltava, inclusive nos três silêncios de 41,6, 96,8 e 116,8 s.
uso: python3 reforca_trilha.py base.mp4 palavras.json saida.wav"""
import sys, os, json, re, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../lib']
import cama as K
from scipy.signal import resample_poly
BASE, PALJ, SAI = sys.argv[1:4]
s = open(AQ + '/trilha_v2.py').read(); s = s[:s.index('# momentos sem música de fundo')].replace('E = json.load(open(sys.argv[1]))', f"E = json.load(open('{AQ}/eventos5.json'))"); s = s.replace('if tom is not None and', 'if False and'); s = re.sub(r'sys\.argv\[\d\]', "''", s); g = {}; exec(s, g)
m = resample_poly(g['mus'], K.SR, g['SR']); m = K.cauda(np.stack([m, m], 1), g=.35); f = lambda a, b: (lambda: m[int(a * K.SR):int(b * K.SR)])
TR = [(19.4, 27.6, 'novela brasileira: saudade'), (32.0, 34.7, 'o relatório na mesa'), (41.4, 45.0, 'um filme, um milhão e meio de carros'), (49.6, 54.0, 'a Coreia fabrica histórias'), (60.0, 67.2, 'o dorama não tem pressa'), (72.4, 78.7, 'relaxar com o dorama'),
      (82.6, 97.3, 'o Brasil virou plateia'), (96.6, 103.6, 'o espelho'), (108.8, 118.0, 'que história é essa?')]
K.soma(K.le(BASE), [(a, b, n, f(a, b), .8, .8, -28, -25) for a, b, n in TR], json.load(open(PALJ)), (), SAI)
