# Peças fixas dos vídeos (reaproveitar em todo vídeo novo, sem pedir arquivos ao André)

| Arquivo | O que é | Onde entra |
|---|---|---|
| `sala_cinema_base.png` | Sala de cinema da identidade (projetor, tela vazia, poltronas), tirada da capa do vídeo 3 sem textos e sem moldura. Tela = quadrilátero (279,398) (1012,316) (1028,1000) (279,1000). | Abertura "filme iniciando" (imagem do filme projetada na tela + título) e base das capas |
| `capa_video3_referencia.png` | Capa original do vídeo 3 (com moldura dourada e @pipocacomfeijao1 no pé) | Base de `../capas/capa_sessao.py` |
| `fundo_pergunta_cinema.png` | A mesma sala desfocada e escurecida (fundo da pergunta final) | Cena da pergunta/comentários |
| `fundo_quente_animacoes.png` | Fundo escuro quente com brilho vinho (antigo `truman/card/bg_v2card.png`) | Fundo de toda animação e da cena do card |
| `tela_final_clique.mp4` + `tela_final_clique_audio.flac` | Tela final do site com o clique simulado em "DESCUBRA SUA PRÓXIMA HISTÓRIA" (3,45 s, tirada do vídeo 3 v7) e o som dela | Fecho de todo vídeo, logo depois do bordão |
| `card_modelo_revelado.html` + `card_shot.py` | Card do acervo no tema escuro, filme revelado (largura CSS 338 px = mesma proporção do card do vídeo 3). Trocar premissa/cores/título/sinopse/meta/Grau de Feijão; renderizar com `python3 card_shot.py card.html card.png` (Chrome, 3x) | Cena do card: altura 1380 px, centralizado, topo em y=175 (≈958 px de largura), legenda em y≈1600, sem pílula LINK NA BIO (padrão do vídeo 3) |

Capa nova: `python3 ../capas/capa_sessao.py imagem_tela.png saida.png "SESSÃO 00X" "SELO?" "Linha de cima" "Título na faixa" [fx]`.
Card em mistério (título coberto por "???"): ver `../video2/card.html`.

## Banco de trilhas
Catálogo completo (clima, instrumentos, onde já foi usada) em `docs/audiovisual/banco-trilhas.md`. As 15 faixas do Eleven Music estão em `musicas/eleven/`.

## Músicas da Meta Sound Collection (`musicas/`)
Faixas que o André baixa em https://www.facebook.com/sound/collection (liberadas para uso no Facebook e no Instagram, inclusive comercial; NÃO valem para TikTok/YouTube). Nome do arquivo: `clima - Nome da faixa (Meta Sound Collection)`. Usar como opções de trilha junto com as sintetizadas (sempre 3 opções por momento antes de colocar). Nunca usar música comercial original (ex.: trilha de trailer) — mesmo baixinha é reconhecida.
- `alegre - Sunny Day Instrumental` (3:19; entra no clima logo no começo; parte mais cheia a partir de 0:43)
- `comedia - Bag Of Tricks` (0:58; introdução vazia até 0:08, depois balanço completo; usado na comédia do Ferris no vídeo 4)

## Atenção: som da tela final
`tela_final_clique_audio.flac` traz, a partir de 3,2 s, uma sobra de música de outro vídeo (achado do Agente 09 em 31/12/2026). Usar só o clique (1,14 a 1,20 s, como nos vídeos 7 e 8) ou cortar em 3,1 s com saída suave (vídeo 9). Os vídeos 4, 5 e 6 têm no script o arquivo inteiro: conferir o último segundo antes de publicar.
