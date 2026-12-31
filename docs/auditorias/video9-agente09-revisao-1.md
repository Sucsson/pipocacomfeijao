# Vídeo 9 · parecer sonoro do Agente 09 · 31/12/2026

**Veredito: REPROVADO para este arquivo (`video-9.mp4`).** São 4 correções impeditivas, todas curtas. A direção da trilha B está certa e a voz está bem à frente: não é preciso refazer a trilha. Corrigidas as quatro e medidas de novo, o parecer passa a APROVADO COM RESSALVAS (só as opcionais).

Eu medi e li a partitura; não ouvi. O que depende da escuta do André está no fim.

## 1. Interpretação
- Ideia: ninguém começa pela janela; chega-se a ela em degraus (pertencer, obedecer, acreditar).
- De onde para onde: bronca familiar, desconforto, ordem, aconchego suspeito, vertigem, e a mãe de volta, em tom sério.
- Efeito: inquietação que cresce sem alarde. A música fica no fundo e só conduz nas pausas e viradas.
- Fala densa, com pausas de 0,35 a 1,1 s. É nelas que a trilha aparece e que qualquer buraco fica exposto.
- Fica no fim: a mãe tinha razão, dito com gravidade.

## 2. Mapa sonoro
| Trecho | Função | Situação |
|---|---|---|
| 0:00–0:14 gancho | pulso de pizzicato e madeira | cumpre |
| 0:14–0:50 sala e linha | passo discreto, "Esquerda" em golpes iguais | cumpre; mesmo som para o mesmo gesto |
| 0:50–1:35 botão e quartel | tensão, marcha, ameaça | cumpre; buraco em 1:32 |
| 1:35–2:06 seita | harpa e cordas claras, depois o chão some | cumpre; trilha quase some em 1:50 |
| 2:06–2:32 escola e card | expectativa, mistério | cumpre |
| 2:32–2:43 rampa | três degraus graves | buraco na entrada (2:33) e na saída (2:42) |
| 2:43–2:56 mãe e fecho | mesmo clima | cumpre |
| 2:56–2:59 tela final | acorde e clique | som estranho no último instante |

## 3. Escolha da trilha
A B serve à ideia (um passo que ninguém questiona) e deixa a faixa da voz livre. Manter.

## 4. Medições
| Item | Medido | Meta |
|---|---|---|
| Loudness | −14,0 LUFS, LRA 2,7 | −14 |
| True peak | −1,6 dBTP | ≤ −1,5 |
| Formato | AAC estéreo 48 kHz, 166 kbps | 192 kbps |
| Voz sobre trilha em 1–4 kHz (janelas de 1 s de fala) | mediana 18,6 dB; 3 de 656 janelas abaixo de 10, a pior com 9,5 (2:23,7) | ≥ 10 |
| Voz sobre trilha acima de 200 Hz | mediana 14,6 dB; pior 5,5 (0:31,0) | 13 a 18 na fala |
| Sincronia do arquivo com as faixas | 3 ms | ok |
| Vácuo no MP4 (régua do projeto) | acusa 2:42 | nenhum |

`medicao.txt` diz "vácuo: nenhum" porque mediu o MP3 da mixagem. No MP4 a mesma régua acusa o trecho de 2:42.

**Fecho (decisão do André): atendido na fala.** Da frase da mãe para o convite, a trilha vai de −29,7 para −29,5 dBFS (acima de 200 Hz), sem salto, com a mesma harmonia de ré maior. A voz fica 14,4 dB acima.

## 5. Correções IMPEDITIVAS
**I1 · 2:58,96 até o fim · som estranho, cortado seco.**
Um som grave novo (cerca de 66 e 131 Hz) entra a −17,5 dBFS, quando o resto já tinha caído para perto de −33, e o arquivo acaba com ele no volume cheio. Não é da trilha nem da voz: está no próprio `tela_final_clique_audio.flac`, a partir de 3,23 s.
*Correção:* em `mix9.py`, usar só os primeiros 3,10 s do clique, com fade de saída de 0,30 s (2,80 a 3,10 s).

**I2 · 2:42,2 a 2:42,7 · vácuo entre "pular" e "Pra variar".**
Mix abaixo de −45 dBFS por 0,45 s, chegando a −58. O último acorde da rampa dura 2,2 s e acaba antes de a mãe entrar.
*Correção:* em `B_.rampa`, terceiro degrau (i=2), acorde de `cello`/`viola` com 3,3 s em vez de 2,2. Alvo na pausa: trilha entre −30 e −34 dBFS.

**I3 · 2:32,2 a 2:33,8 · a música some em "E por falar em janela...".**
Trilha entre −46 e −73 dBFS por 1,6 s; depois da frase, o mix fica cerca de 0,4 s abaixo de −45 (mínimo −56). Até o primeiro degrau, a partitura só tem batidas de madeira.
*Correção:* no início de `B_.rampa`, somar `ac(P,'cello/D3 viola/A3',a,2.0,.34,1500,.2)`. Alvo: −30 a −34 dBFS em 2:33,3–2:33,8.

**I4 · 1:32,2 a 1:32,7 · vácuo depois de "Ninguém precisou mandar".**
Mix abaixo de −45 dBFS por 0,4 s, chegando a −58. Em `B_.noite`, o tremolo dura `b-a` = 6,7 s, mas o trecho foi esticado para 7,2 s com a voz nova: ele acaba em 1:32,2 e a virada só vem em 1:32,7.
*Correção:* em `B_.noite`, `ac(P,'cello_trem/D3 baixo_trem/D2',a,(b-a)*1.1,...)`, que leva o som até 1:32,9. Alvo: −30 a −34 dBFS.

Critério: pela régua (mais de 0,4 s), só I2 estoura; I3 e I4 ficam no limite. Classifiquei as três como impeditivas pela regra do André de nunca haver vácuo.

## 6. Correções opcionais, em ordem de valor
| Tempo | Medido | Correção |
|---|---|---|
| 2:55,9–2:58,4 acorde final | 8,7 dB acima da trilha do fecho e mais brilhante (parte em 1–4 kHz sobe 3,5 dB) | −3 dB; tirar o `viola/F#4` e abafar em 1500 em vez de 2200, para não clarear depois do bordão |
| 1:50,7–1:52,0 "um dia, ele manda matar" | trilha entre −39 e −67 dBFS, voz quase sozinha | tremolo grave (`cello_trem/D3`) perto de −38 dBFS; o vazio ainda se percebe, sem sumir |
| 2:44,0–2:45,4 "tava certa" | voz só 5,8 dB acima (>200 Hz) | trilha −2 dB |
| 0:30,9–0:31,3 "antes de você" | voz só 5,5 dB acima (>200 Hz) | trilha −3 dB |
| 0:07,2 · 2:14,0 · 2:39,1 (pausas) | trilha a −19,4, −20,2 e −20,1; a voz fica em −17,4 | −2 dB nas três |
| arquivo | AAC 166 kbps | exportar a 192 kbps |

## 7. Depende da escuta do André
- Se o acorde final soa como continuação da frase da mãe.
- Se o vazio de 1:50 é susto bem-vindo ou falta de música.
- Se o passo da sala (0:17 a 0:31), muito discreto sob a fala, basta.

## 8. Depois de corrigir
Medir vácuo e último segundo **no MP4**, não no MP3. O arquivo muda, então o Agente 10 precisa dar parecer novo.
O clique é um arquivo comum: vale conferir o último segundo dos outros vídeos que o usam.
