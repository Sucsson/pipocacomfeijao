# Vídeo 10 · pausas do gancho encurtadas (André, 31/12/2026: "tem uma pausa abrupta depois de 'o papel é seu'"). A partitura (cenas, trilha, palavras.json) continua nos tempos antigos;
# aqui saem os silêncios e a conta entre o tempo antigo e o novo. CORTES: (início, fim) do silêncio retirado.
CORTES=[(2.170,2.764),(6.55,6.55+31/30-.594)]; LIMPA=[(1.92,2.168)]      # no 1º ponto sai exatamente o silêncio que o respiro10.py tinha posto: volta a emenda natural da gravação; no 2º, idem
DG=sum(b-a for a,b in CORTES); C1=6.95      # tudo depois de C1 anda DG segundos para trás
def novo(t): return t-sum(min(max(t-a,0),b-a) for a,b in CORTES)
def velho(t): return t*C1/(C1-DG) if t<C1-DG else t+DG      # para a imagem: a câmera da 1ª cena corre um pouco mais, sem salto
