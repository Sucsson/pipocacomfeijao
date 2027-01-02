# Gerador de imagens gratuito (testado em 02/01/2027)
Z-Image Turbo (Tongyi-MAI, Apache-2.0, uso comercial liberado) no computador da conversa, só com CPU: cerca de 5,5 min por imagem de 576×1024.
1. `pip install torch diffusers transformers accelerate`; baixar `Tongyi-MAI/Z-Image-Turbo` para `/home/claude/z/m`.
2. `echo 1 > /proc/sys/vm/overcommit_memory`; `conv.py` converte o modelo em partes pequenas (só há 8 GB de memória).
3. `gera.py pedidos.json pasta 576 1024`. Pedidos em inglês; exemplo: `docs/roteiros/trailers/travessia/`.
Para volume, usar o Kaggle (notebook ainda por fazer).
