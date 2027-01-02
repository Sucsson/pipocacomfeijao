# Gerador de imagens gratuito (testado em 02/01/2027)
Z-Image Turbo (Tongyi-MAI, Apache-2.0, uso comercial liberado) no computador da conversa, só com CPU: cerca de 5,5 min por imagem de 576×1024.
1. `pip install torch diffusers transformers accelerate`; baixar `Tongyi-MAI/Z-Image-Turbo` para `/home/claude/z/m`.
2. `echo 1 > /proc/sys/vm/overcommit_memory`; `conv.py` converte o modelo em partes pequenas (só há 8 GB de memória).
3. `gera.py pedidos.json pasta 576 1024`. Pedidos em inglês; exemplo: `docs/roteiros/trailers/travessia/`.
Para volume, usar o Kaggle (notebook ainda por fazer).

## Lote no Kaggle (02/01/2027)
`trailers-pcf-kaggle.ipynb` gera Tokyo Sonata, The Contestant e Berberian (8 cenas cada). Ainda não rodado no Kaggle. `monta.py` refaz o notebook a partir dos pedidos.
Tempos medidos aqui (CPU): 384×688 com 5 a 6 passos = 3 a 3,5 min; 576×1024 com 6 passos = 5 min; com 9 = 5,5 a 7,5 min.

## Universo PCF nos trailers (pedido do André, 02/01/2027; elementos propostos pelo Claude)
Todo trailer está contido no universo PCF: cor da premissa, broto de feijão, ingresso picotado, um objeto do vídeo do Instagram e o filme citado por objeto ou situação. Sem recriar personagem do filme nem pessoa real.

## Vídeo a partir de imagem (testado em 02/01/2027)
Wan2.2 TI2V-5B Turbo (`yetter-ai/Wan2.2-TI2V-5B-Turbo-Diffusers`, base Apache-2.0; o pacote convertido não declara licença: conferir antes de publicar) só com CPU: `video.py` calcula o movimento (2 s em 480×832: 4,5 min) e `decod.py` transforma em imagem (13 min, em faixas, por causa da memória). `video.py` pode parar por falta de memória depois de salvar o `.pt`: rodar `decod.py` em seguida. Defeito visto: manchas de cor no rosto e no fundo.
