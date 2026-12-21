# Vídeo 6 · Sessão 006 · Direção e revisão sonora (Agente 09)

21/12/2026 · Material: `v6_mudo.mp4` (157,8 s), narração `gancho2.wav` + `resto2.wav`, trilhas `trilha_A/B/C.wav`, mixes `mix_A/B/C.wav`, código `tools/videos/video6/trilhas6.py` e `mix6.py`.
**Honestidade sobre a escuta:** eu não ouvi nada. Tudo o que está aqui vem de **medição** (ffmpeg ebur128, RMS em janelas, STFT voz × trilha, ducking reconstruído do `mix6.py` com erro de −63 dB contra o mix real) e da **leitura da partitura no código**. Marquei com 👂 o que só o ouvido do André decide.
A escolha da trilha é do André; a aprovação final é do Agente 10.

---

## 1. Interpretação (§2)
| # | Pergunta | Resposta |
|---|---|---|
| 1 | Ideia central | O pai que segura a casa em pé enquanto desmorona por dentro; Tokyo Sonata é a versão em que a família inteira esconde. |
| 2 | O que sentir | Aperto no peito e ternura doída. Predomina uma melancolia contida, de compaixão, não de tragédia ("não é sobre mortes"). |
| 3 | Transformação | Peso e curiosidade (gancho) → ternura que esconde (Aftersun) → aperto e luta (À Procura) → agridoce (A Vida é Bela) → reconhecimento (síntese) → frio que racha (Tokyo) → emoção aberta e identificação (reflexão) → calor e acolhimento (card e fecho). |
| 4 | Efeito buscado | Reflexão e melancolia. Curiosidade no gancho e uma surpresa leve na revelação de Tokyo. |
| 5 | Ritmo | Narração a 2,7 palavras/s, quase sem respiro: só 9 pausas ≥ 0,45 s em 157 s. Montagem lenta, com 22 cenas (um plano a cada ~7 s). |
| 6 | Pausas e trechos sem fala | 7,56–8,0 · 12,0–12,9 · 34,34–34,92 · 60,14–60,72 · 86,42–87,22 · 97,58–98,1 · 102,3–102,94 · 128,5–128,98 · 141,8–142,3 · depois do bordão 156,64–157,8. |
| 7 | A música conduz ou fica no fundo? | Fica no fundo da voz, mas conduz pela cor (timbre e harmonia de cada virada) e pelos respiros. Como quase não há pausa, a emoção não pode depender de volume. |
| 8 | O que fica no fim | Calor e identificação ("falhando com quem mais ama"), e vontade de ver Tokyo Sonata. |

## 2. Mapa sonoro por virada (§3) — com a recomendação já aplicada
Os tempos já estão corrigidos (ver P2).
| Virada | Tempo (s) | Função / emoção | Trilha recomendada | Movimento | Transição | Efeitos |
|---|---|---|---|---|---|---|
| Gancho | 0–12,9 | curiosidade, peso íntimo | **A**: drone em Ré, piano grave em Ré menor a cada 2,6 s, pulso de coração a cada 1,66 s | entra em 0 sob a voz e sobe ~8 dB na pausa 12,0–12,9 | fusão de 0,8 s | rachadura na parede (estalo grave, < 800 Hz) de 4,6 a 7,4 s, junto da fissura |
| Aftersun | 12,9–34,8 | ternura que esconde tristeza | **A**: Rhodes em arpejo lo-fi (Dmaj7–Gmaj7–Bm7–G, 76 bpm) | estável; **em 31,43 (REC desliga)** sai o arpejo agudo e o filtro fecha em ~1 kHz: a lembrança sai do quadro | fusão | clique de MiniDV + 0,25 s de chiado de fita em 31,43 (a imagem já tem o chiado, falta o som) |
| À Procura | 34,8–60,43 | aperto, luta | **C**: piano em colcheias no registro médio + cordas graves (Lá menor, 92 bpm, crescendo já composto) | cresce até o fim da virada | fusão | — |
| A Vida é Bela | 60,43–86,93 | agridoce | **C**: valsa (132 bpm) com caixinha de música uma oitava abaixo + pad | estável | fusão | opcional: lápis de cor riscando de 74,2 a 79,5, a −38 dBFS, só acima de 4 kHz |
| Síntese | 86,93–97,28 | reconhecimento, revelação | **A**: cordas que crescem (Fá–Sol–Lá menor) + piano | sobe +4 dB na pausa 86,42–87,22 e cresce em 3 degraus | fusão com o corte das teclas | — |
| Tokyo Sonata | 97,28–128,72 | frio, silêncio que racha | **A**: pad grave em Mi + piano esparso (58 bpm, reverb longo), **melodia uma oitava abaixo** e nível 1 dB menor | as 5 primeiras notas caem nas teclas que afundam (97,83 · 98,23 · 98,63 · 99,08 · 99,78); a 5ª, a tecla que não volta, é uma nota abafada e curta, seguida de um tempo sem piano | fusão | opcional: chuva fina de 111,1 a 118,2 (cena do banco), a −42 dBFS |
| Reflexão | 128,72–142,02 | emoção aberta | **C**: pad + piano (Ré maior, 64 bpm) 👂 ou A (cordas crescendo), se o André quiser mais emoção | sobe na pausa 141,8–142,3, entrando no card | fusão | — |
| Card + final | 142,02–157,8 | calor, fecho | **C**: acorde de Ré maior em pad + arpejo de piano | sustenta; **fade de 1 s de 156,8 a 157,8** | — | clique em 153,40 (já existe; cai na pausa 153,28–153,52 ✓) |

O briefing pedia "tema da identidade" no fecho. Nenhuma das 3 propostas tem a bossa PCF, e eu não recomendo colocá-la depois de uma reflexão emotiva. 👂 Decisão do André.

## 3. Avaliação das propostas A, B e C

### 3a. Pela composição (leitura do código)
| Virada | A | B | C |
|---|---|---|---|
| Gancho | piano + drone: bate com o briefing ("piano grave + drone, suspense íntimo") | cordas em oitavas: mais denso | pulso no dobro da velocidade (0,83 s): lê como thriller, o que contraria "não é sobre tragédias" |
| Aftersun | Rhodes lo-fi: é a textura MiniDV dos anos 90 do briefing | cordas + piano: anuncia a tristeza antes da virada "ela não sabe" | pad + piano em arpejo: etéreo, menos memória caseira |
| À Procura | piano agudo e brilhante: soa motivacional/pop, risco de "superação genérica" | ostinato de cordas: o mais "urgente/luta" | piano médio e escuro: aperto, sem triunfalismo |
| A Vida é Bela | caixinha aguda: lado da criança, mais doce | piano: perde a ideia do brinquedo | caixinha uma oitava abaixo: agridoce, "a corda acabando" |
| Síntese | cordas que crescem + piano: bate com o briefing | só cordas | pad: cresce menos |
| Tokyo | piano esparso e frio: casa com "Sonata" e com o briefing | cordas agudas finas | Rhodes: quente, e repetiria o timbre do Aftersun |
| Reflexão | cordas crescendo + piano (**idêntica à B**: o código só diferencia a C) | = A | pad + piano: mais contido |
| Final | arpejo de caixinha (eco da Vida é Bela) | arpejo de piano | pad + piano |

Atenção, risco de "soar genérico" (§4): a reflexão usa I–V–vi–IV e a À Procura usa i–VI–III–VII, as progressões mais batidas do pop. 👂 O André diz se soa clichê.

### 3b. Por medição
**Global (os três mixes):**
| Medida | A | B | C | Meta |
|---|---|---|---|---|
| Loudness integrado (wav / mp4) | −14,1 / −14,1 | −14,1 / −14,2 | −14,2 / −14,2 | −14 ✓ |
| True peak (wav / mp4) | −1,9 / −1,7 | −1,9 / −1,7 | −1,9 / −1,8 | ≤ −1,5 ✓ |
| LRA | 2,8 LU | 2,7 | 2,9 | — (muito plano para um vídeo emotivo) |
| Vácuo (< −45 dBFS por > 0,4 s) | nenhum | nenhum | nenhum | ✓ |
| Voz − trilha em RMS, nos trechos de fala | 6,9 a 9,1 dB | 6,7 a 9,2 | 6,6 a 9,1 | 15–20 dB ✗ |
| Ducking efetivo (trilha na pausa − trilha na fala) | 0,8 a 2,7 dB | 0,0 a 3,3 | 0,4 a 2,7 | nominal 9 dB ✗ |
| Ganho do loudnorm (dinâmico) | varia de 1,1 a 3,1 dB | 1,4 a 3,0 | 1,3 a 3,0 | constante |
| Áudio AAC do mp4 | 164 kbps | 164 | 164 | 192 kbps |

**Mascaramento na banda de 1 a 4 kHz, por virada.** A primeira cifra é voz − trilha na banda (dB; maior é melhor). Entre parênteses, o % dos quadros de fala em que a trilha fica a menos de 10 dB da voz (menor é melhor).
| Virada | A | B | C | Melhor |
|---|---|---|---|---|
| Gancho | 18,4 (0%) | 18,0 (0%) | 24,4 (0%) | todas ok* |
| Aftersun | **9,2 (25%)** | 2,8 (83%) | 9,8 (43%) | A |
| À Procura | 2,1 (89%) | 3,4 (85%) | **6,7 (67%)** | C |
| A Vida é Bela | 4,9 (29%) | 2,3 (78%) | **12,3 (10%)** | C |
| Síntese | 2,2 (78%) | 3,1 (79%) | **5,1 (64%)** | C (A após a correção P7) |
| Tokyo | 2,1 (78%) | 1,4 (86%) | **2,9 (49%)** | C (A uma oitava abaixo: 11,5, ver §6) |
| Reflexão | 2,8 (89%) | 4,6 (83%) | **8,4 (55%)** | C |
| Final (sob "Tóquio Sonata") | 1,1 (88%) | **−0,2 (82%)**: a trilha passa a voz | **3,4 (22%)** | C |

\*No gancho a trilha tem quase toda a energia abaixo de 200 Hz. Acima de 300 Hz (o que o alto-falante do celular reproduz) fica 8,6 dB (A), 11,1 dB (B) e 12,9 dB (C) abaixo do próprio nível. No celular, o gancho fica praticamente só com a voz. A é a que melhor se traduz, por causa das notas de piano.

**Transições** (trilha antes do ducking): no meio de cada fusão linear o nível cai de 2 a 7 dB (ex.: Tokyo em 97,05, na A, vai de −16,7 a −23,3 dBFS). As faixas não se correlacionam, então a fusão linear afunda. É preciso uma fusão de potência constante.

## 4. Recomendação principal
**Combinação por virada: A no gancho, no Aftersun, na síntese e no Tokyo (este uma oitava abaixo); C na À Procura, na Vida é Bela, na reflexão e no final.** B não entra.

Por quê:
- **Nas viradas em que a cor da música carrega a ideia, A é a única que cumpre o briefing.** No gancho, o piano é o que aparece no celular. No Aftersun, o Rhodes lo-fi é a câmera caseira dos anos 90 e é também a virada mais limpa sob a voz. No Tokyo, o piano frio é "a sonata" e acompanha a animação das teclas.
- **Nas viradas de fala densa, C mede melhor em todas** (6,7 a 12,3 dB na banda contra 1,1 a 4,9 da A) e é, artisticamente, a mais contida. A caixinha grave dá o agridoce, e o pad da reflexão não puxa para o melodrama.
- **Contra a A inteira:** a A mascara a voz na À Procura, na reflexão e no final (incluindo o nome "Tóquio Sonata"). **Contra a C inteira:** a C perde o gancho no celular, deixa o pulso com cara de thriller e repete o Rhodes no Tokyo, o que enfraquece a troca audível entre filmes. **Contra a B:** a B é a pior em 5 das 8 viradas na banda da voz (as cordas sustentadas de dente de serra enchem 1–4 kHz), e a paleta de um timbre só apaga a troca entre filmes.
- **A combinação mantém a troca audível a cada filme:** Rhodes → piano com cordas → caixinha → cordas → piano frio → pad.
- **Se o André preferir uma proposta inteira:** **A**, com as correções P1–P7. Ela é a que mais diz o roteiro, mas exige o corte dinâmico na banda.
- 👂 Fica para o ouvido do André: se as emendas A↔C soam de uma mesma família; se a caixinha grave (C) soa agridoce ou sombria; se a reflexão pede as cordas da A; se a valsa não lembra o tema original de *A Vida é Bela* (a melodia do código é original, mas só o ouvido confere).

## 5. Problemas, com tempo e correção
| # | Onde (s) | Problema (medido) | Correção concreta |
|---|---|---|---|
| P1 | toda a fala | A trilha fica só 7–9 dB abaixo da voz, e na banda 1–4 kHz a 1–5 dB em 6 das 8 viradas | No `mix6.py`: ducking de −9 para **−11 dB** e **corte extra de −5 dB em 1–4 kHz na trilha, acionado pela voz** (EQ dinâmico, como no vídeo 5 v10). Meta: banda ≥ 10 dB |
| P2 | 60,2 · 86,7 · 97,05 · 128,55 · 141,85 | As viradas da trilha usam os tempos **de antes da emenda das 16h12**: `VIR` não passou pelo `r()` do `video6.py`, então a trilha troca 0,37–0,43 s antes do corte de imagem. A fusão do Tokyo (96,65–97,45) cai sobre "sabe se vai conseguir" | `VIR` = r(tempo antigo) − 0,2 s: **60,43 · 86,93 · 97,28 · 128,72 · 142,02**, nos dois scripts (trilhas6 e mix6) |
| P3 | 157,82 (fim) | O vídeo acaba em 157,82, mas a trilha previa o fim em 158,1: o mp4 corta seco com a trilha a −19 dBFS (amostra final 0,39) | `FIM = 157.8` e fade de 1 s de 156,8 a 157,8, depois do bordão (que termina em 156,64) |
| P4 | todas as pausas | O retorno do ducking (0,6 s) é mais longo que as pausas (0,3–0,9 s): a trilha só sobe 0–2 dB nos respiros, contrariando "cresce nas pausas" | Retorno de **0,3 s**. No protótipo, os respiros subiram +2,5 a +8,5 dB |
| P5 | 0–12,9 | Gancho com ~90% da energia abaixo de 200 Hz (pulso em Ré1 = 37 Hz): no celular a música some, e o ganho por virada é calculado sobre um grave que ninguém ouve | Normalizar cada virada pelo nível acima de 150 Hz (ou K-weighting), não pelo RMS cheio; pulso uma oitava acima (Ré2) ou com harmônico; passa-alta de 60 Hz |
| P6 | 12,9 · 34,8 · 60,4 · 86,9 · 97,3 · 128,7 · 142,0 | Fusão linear: buraco de 2–7 dB no meio da troca | Fusão de potência constante (seno/cosseno), 0,8 s |
| P7 | 97,3–128,7 (Tokyo A) e 86,9–97,3 (síntese A) | Melodia do Tokyo em Si5/Sol5 (+12 no código): fundamentais e harmônicos em cima da voz. Na síntese, piano agudo e cordas abrindo até 3,2 kHz | Tokyo: tirar o `+12` da melodia (ou usar `bright` 0,75). Síntese: piano −4 dB (ou uma oitava abaixo) e cordas com passa-baixa fixo em 1,8 kHz |
| P8 | 142,0–144,1 | O arpejo do final (A e B) cai sobre "Tóquio Sonata é…": é o pior mascaramento do vídeo (B: −0,2 dB) | Arpejo dentro da pausa 141,8–142,3 (notas a cada 0,1 s) ou −6 dB; com a C, o problema já fica menor |
| P9 | 97,8–99,8 | As notas do Tokyo não coincidem com as teclas que afundam na animação | Notas em 97,83 · 98,23 · 98,63 · 99,08 · 99,78; a última abafada e curta (a tecla que não volta) |
| P10 | 31,43 · 4,6–7,4 | A imagem tem o chiado de fita e a rachadura, mas eles não têm som | Clique de MiniDV + chiado de 0,25 s em 31,43, a ~−30 dBFS; estalo grave na fissura, < 800 Hz, a ~−32 dBFS |
| P11 | mix inteiro | loudnorm de uma passada (dinâmico): ganho variando 1,1–3,1 dB; AAC a 164 kbps | loudnorm em 2 passadas `linear=true` + alimiter; exportar `-b:a 192k` |
| P12 | 152,25–155,7 | O áudio do clique (asset tirado do vídeo 3) traz uma cama própria de ~250 Hz a ~−35 dBFS, sob o acorde de Ré | 👂 Conferir de ouvido; se embolar, passa-alta de 400 Hz no asset, mantendo o tique |

**Verificação (protótipo só para medir, fora do repositório: `/home/claude/agente09/prototipo.py` + `prototipo2.py` → `mix_combo.wav`).** Combinação recomendada + P1, P2, P3*, P4, P5, P6, P7 (Tokyo) e P11:
| Virada | Banda 1–4 kHz antes (A / C) | Depois |
|---|---|---|
| Aftersun | 9,2 / 9,8 | 12,1 |
| À Procura | 2,1 / 6,7 | 11,1 |
| A Vida é Bela | 4,9 / 12,3 | 15,0 |
| Síntese | 2,2 / 5,1 | 5,7 (falta o piano −4 dB do P7) |
| Tokyo | 2,1 / 2,9 | 11,5 |
| Reflexão | 2,8 / 8,4 | 11,1 |
| Final | 1,1 / 3,4 | 7,8 |

−14,0 LUFS, −2,0 dBTP, sem vácuo, respiros de +2,5 a +8,5 dB.
*O fade do protótipo ainda terminou 0,4 s depois do último quadro: a correção do P3 tem que descontar o meio da fusão.

## 6. Veredito sonoro (provisório)
**APROVADO COM RESSALVAS.**
- Está certo e foi medido: loudness, true peak, nenhum vácuo, troca de música a cada filme, clique na pausa certa.
- Os três mixes atuais **não devem ir para publicação** sem P1 a P4: voz pouco acima da trilha na banda da fala, viradas fora de sincronia depois da emenda e fim cortado seco.
- P5 a P10 melhoram o vídeo sem bloquear a publicação.
- A trilha é escolha do André (recomendação: §4); a aprovação final é do Agente 10.
