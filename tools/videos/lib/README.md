# Biblioteca comum dos vídeos

Peças que todo vídeo usa, para não reescrever o compositor do zero. Testada em 20/12/2026 com uma amostra de 4 s (especificações corretas, −13,8 LUFS, pico −1,3 dB).

- `pcf_visual.py`: paleta, fontes, curvas (`sm`, `eo`, `ob`, `mola`), `topo(fr, sessao)`, `legenda` palavra a palavra (`blocos_legenda`), `pill`, `credito`, `cover`, `cheia`, `ken_burns`, `grade_cor`, `clip/clipf`, `tela_anim`, `fundo_pergunta`, `sala_cinema`, `tela_final`.
- `pcf_som.py`: `Mix` (voz, efeitos, contagem, trilhas, abaixamento, −14 LUFS) e efeitos por função (`tick`, `carimbo`, `baque`, `clique`, `deslize`, `picote`, `rasgo`, `claquete`, `estrondo`).
- `pcf_render.py`: `escritor`, `faixa` (F0/F1), `render_paralelo`, `exportar`, `medir_audio`, `folha_contato`.

Uso no script de um vídeo:

```python
import sys; sys.path.insert(0, '/home/claude/pipocacomfeijao/tools/videos/lib')
from pcf_visual import *
from pcf_render import escritor, faixa
```

Animações ricas ficam no Remotion: ver `tools/videos/remotion/README.md`.
