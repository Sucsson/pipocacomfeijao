# Foto → vídeo de graça, sem placa de vídeo (02/01/2027)
Wan 2.2 I2V A14B acelerado em 4 passos (`lightx2v/Wan2.2-Distill-Models`, Apache-2.0), um bloco por vez na memória. Cabe em 8 GB de RAM e 2 núcleos com AMX; pede uns 31 GB de disco.
1. `baixa.py 0` e `baixa.py 1` (modelo e VAE). 2. `textos.py` (textos das cenas → `textos.pt`; usa tokenizer e text_encoder UMT5 do Wan 2.2 em `/home/claude/z/w`, que podem ser apagados depois). 3. `gera.py foto.png chave saida 240 416 33 1`. 4. `dec.py saida` → `saida.mp4` a 16 qps.
Tempos medidos: rascunho 240×416 de 2 s, cerca de 13 min. Estimado para 480×832 de 2 s: cerca de 40 min.
Resultado no Toni Erdmann: rosto, nariz, jantar e camarim estáveis, muito acima do Wan 5B (reprovado). Rascunho de 15 s enviado ao André, aguardando a avaliação dele. Sem parecer dos Agentes 09 e 10.
Cuidado: o olhar sério abriu um sorriso cedo demais; não pedir "segura o sorriso" nesse texto.
