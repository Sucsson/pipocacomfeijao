# Vídeo 8 · Revisão sonora final (Agente 09) · 26/12/2026 · 2ª medição, com análise de volume

Arquivo: `video-8-mundo-cinza.mp4` · sha256 `7ded5c12833fc04b3f82980972c61d4b64d3a4f05aab61def7d18a2f943817be` · 143,47 s.
Substitui a revisão do arquivo `58bdd091…`. **Nada foi ouvido**: são medições do arquivo, com voz e trilha separadas. 👂 = depende do ouvido do André.

## Veredito sonoro: APROVADO COM RESSALVAS
**O volume geral da música está certo.** Na fala ela fica 12,8 LU abaixo da voz no som cheio e 12,9 LU no celular, praticamente no início da faixa de 13 a 18 das diretrizes. Não recomendo baixar a trilha inteira. Nenhum ajuste é impeditivo; há 4 pontuais recomendados.
Fora do trecho das bengaladas e do final, o volume é o mesmo do arquivo gerado às 3h08, já com a trilha baixada (diferença de 0,0 dB em 5, 40 e 100 s).

## 1. Itens da revisão anterior
| Item | Agora |
|---|---|
| Sobra de música em 143,25 s | **resolvido**: depois de 143 s o som só decai, de −45 a −79 dBFS |
| Clique do botão | **resolvido**: 141,18 s, pico de −13,9 dBFS, 7 dB acima da trilha em 1–4 kHz |
| 1ª bengalada | **resolvido**: som em 82,84 s, chapéu em 82,83 s |

Arquivo: −14,0 LUFS, pico −1,7 dBTP, LRA 4,5 LU.

## 2. Música × voz, por bloco (LUFS; diferença em LU)
"Celular" = sem o que está abaixo de 200 Hz. "Banda" = voz − trilha em 1–4 kHz pela régua comum (`medir_mix.py`, mediana; meta ≥ 10 dB).

| Bloco | Início | Diferença na fala | No celular | Banda | Maior momentâneo da música |
|---|---|---|---|---|---|
| curioso | 0,00 | 13,0 | 12,3 | 18,2 | −19,9 |
| abertura | 14,62 | sem fala | sem fala | — | −21,2 |
| casa | 17,10 | 14,7 | 14,5 | 19,4 | −25,5 |
| parque | 26,80 | 14,8 | 13,9 | 18,0 | −24,3 |
| perda | 32,35 | 16,2 | 14,4 | 15,0 | −21,0 |
| **suspeita** | 36,00 | **8,6** | 14,8 | 33,5 | −18,0 |
| ação | 38,70 | 9,7 | 11,0 | 17,0 | −18,5 |
| alarme | 46,95 | 13,5 | 14,5 | 25,7 | −22,9 |
| absurdo | 51,90 | 13,6 | 13,1 | 27,8 | −24,0 |
| ficha | 55,60 | 12,7 | 16,0 | 25,7 | −21,4 |
| crítica | 63,90 | 13,9 | 13,1 | 13,7 | −25,1 |
| e se | 69,95 | 14,8 | 14,6 | 24,6 | −25,0 |
| gala | 73,75 | 15,3 | 14,6 | 15,0 | −24,7 |
| amigos | 77,10 | 10,8 | 10,5 | 13,3 | −22,8 |
| duelo | 82,20 | 12,7 | 12,1 | 13,5 | −16,3 |
| saudade | 87,75 | 13,6 | 12,2 | 14,8 | −21,8 |
| **amarelo** | 94,45 | 11,6 | 11,4 | **9,6** | −23,0 |
| mistério | 97,00 | 18,7 | 16,3 | 27,6 | −26,4 |
| cidade | 101,20 | 13,4 | 11,5 | 19,8 | −21,1 |
| **vontade** | 113,50 | 12,2 | 10,3 | **9,9** | −24,9 |
| **flor** | 118,30 | **9,0** | **7,5** | **9,4** | −17,8 |
| **conversa** | 121,00 | 13,5 | 14,5 | 17,2 | **−15,2** (final) |

**Correção do meu parecer anterior:** eu disse que todos os blocos passavam de 10 dB em 1–4 kHz. Era a média de energia. Pela régua comum, amarelo, vontade e flor ficam de 0,1 a 0,6 dB abaixo da meta.

**Pausas:** a música sobe para −20,7 LUFS em média, 6,6 LU abaixo da voz falando (−14,1). Não a ultrapassa.

**Acentos (momentâneo, 400 ms)**
| Momento | Música | Voz | Leitura |
|---|---|---|---|
| Hulk | −18,5 | −11,1 | certo: a ação aparece e a voz manda |
| 1ª bengalada | −23,8 | −10,5 | certo |
| 2ª bengalada | −20,8 | −12,7 | certo |
| Duelo e tombo (85,2 a 87,7 s) | −16,3 | sem fala | é o momento da música; 2 LU abaixo da voz média 👂 |
| Flor | −17,8 | −16,3 | quase empata, porque a voz ali é mais baixa |
| Final (140,1 a 142,7 s) | −15,2 | sem fala | ponto mais alto da música no vídeo, só 1 LU abaixo da voz média |

A música só passa da voz por instantes, entre palavras e em fins de frase. O caso mais sensível é o fim de "vermelha" (120,2 a 120,5 s).

## 3. Saltos e entradas
Critério meu, não medido em norma: até 6 LU entre blocos passa como troca natural; até 10 LU cabe quando há golpe ou corte; acima disso, só com intenção clara. Comparação de 1 s antes com 1 s depois:

| Troca | Som cheio | Celular | Leitura |
|---|---|---|---|
| 36,00 perda → suspeita | **+9,0** | −1,9 | única entrada que pode assustar: tambor grave depois do quase silêncio. Em 37,06 s ele sobe 24 LU sobre o instante anterior |
| 87,75 duelo → saudade | −13,6 | −12,7 | queda brusca, com um vale sem voz |
| 97,00 amarelo → mistério | −11,7 | −11,0 | intencional; a voz entra logo em seguida |
| 113,50 cidade → vontade | −7,8 | −7,7 | aceitável; é queda, não susto |
| 77,10 gala → amigos | +4,3 | +3,5 | aceitável |
| Demais trocas | até 5,7 | até 7,5 | aceitáveis; as maiores são quedas |

No gancho, a madeira entra de 14 a 17 LU acima do vazio anterior (5,5 a 9,2 s), mas chega só a cerca de −26 LUFS, 12 abaixo da voz: não assusta. O fagote de 9,84 s chega a −19,8, em pausa: aceitável.

## 4. Celular
O equilíbrio geral se mantém. Mudam dois pontos:
- **36,0 a 38,7 s:** o tambor quase desaparece (some de 36,46 a 37,0 s, sob a voz). O excesso é problema de fone e caixa de som.
- **113,5 a 121 s:** é onde a voz perde mais folga.

## 5. Comparação com os vídeos aprovados
Os arquivos finais dos vídeos 1, 6 e 7 não estão neste ambiente; comparo com o que está documentado.

| Referência | Documentado | Vídeo 8 |
|---|---|---|
| Vídeo 7, voz − trilha na fala, acima de 200 Hz | 12 a 16 dB | 10,0 a 19,1; só a flor fica abaixo de 12 |
| Vídeo 7, banda 1–4 kHz (mediana da opção A) | 17,8 a 27,5 | 9,4 a 33,5 |
| Vídeo 6, banda 1–4 kHz | 11,5 a 18,4 (sem o final) | 9,4 a 33,5 |
| Vídeo 1 (`mix1.py`) | alvo −5 dB e redução de 11 dB na fala | não comparável: é ajuste antes do volume final, sem medida do resultado |

O vídeo 8 está na mesma faixa dos aprovados. Tem mais contraste entre blocos, e os extremos são os trechos do item 7.

## 6. Baixa demais?
Não há vácuo no meio do vídeo. O único vale sem voz é **87,7 a 88,0 s**: 0,3 s abaixo de −34 LUFS, com mínimo de −48,6, logo depois do trecho mais cheio. O começo do mistério (97,0 a 97,6 s) também é muito baixo, mas está coberto pela voz. O decaimento depois de 143 s é o fim do vídeo.

## 7. Ajustes
| # | Trecho | O que fazer | Peso | Efeito |
|---|---|---|---|---|
| A | 36,0 a 38,6 s | −5 dB na trilha, só abaixo de 200 Hz | recomendado | diferença de 8,6 para 12,2 LU; o celular não muda |
| B | 113,5 a 120,4 s | +2,5 dB na **voz**, sem mexer na trilha | recomendado | vontade 14,6 e flor 11,4 LU; no celular, 12,5 e 9,7 |
| C | 94,45 a 97,0 s | −1 dB na trilha | recomendado | banda de 9,6 para cerca de 10,6 dB |
| D | 140,05 a 142,8 s | −3 dB na trilha, sem mexer no clique | recomendado | momentâneo de −15,2 para −18,2 LUFS |
| E | 87,8 a 88,15 s | +5 dB na trilha, rampas de 0,1 s | opcional 👂 | preenche o vale depois do tombo |
| F | 77,1 a 82,2 s | −2 dB na trilha | opcional 👂 | diferença de 10,8 para cerca de 12,8 LU |

Os efeitos de A, B, D e E foram simulados nas faixas separadas; C e F são conta direta. Usar rampas de 0,1 a 0,15 s e passar pelo limitador no fim: sem ele, a simulação chega a +1,4 dBTP.
**Não mexer:** Hulk, bengaladas, duelo e tombo, mistério, gancho e nível geral.

## 8. Continua em aberto
- **Tombo (86,50 s):** o som cai entre o grito (86,30 s) e os joelhos no chão (cerca de 86,97 s). Mantido por decisão da montagem 👂.
- Qualquer novo arquivo precisa de nova medição e do parecer do Agente 10.
