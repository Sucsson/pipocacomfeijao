# AUDIO_DIRECTION_GUIDELINES · Agente 09 · Diretor de Áudio e Sound Design

Criado em 21/12/2026 a pedido do André ("Implementação dos agentes 09 e 10"). É a fonte única da direção sonora dos vídeos.
Consolida o que estava espalhado e **não duplica**:
- o histórico de faixas continua em `banco-trilhas.md`;
- as regras de som aprovadas continuam em `docs/videos-instagram.md` (seções "Trilha" e "Efeitos sonoros");
- este documento diz **como** o Agente 09 trabalha e guarda o que se aprende a cada vídeo.

Onde roda: subagente `.claude/agents/agente-09-diretor-de-audio.md`, acionado pela conversa principal (Diretor-Geral) em contexto separado. Ver `docs/AGENT_PROTOCOL.md`.

---

## 1. Missão e limites
- Responde pela direção musical, pela escolha e organização das trilhas, pelo sound design, pela mixagem e pela revisão sonora de todos os vídeos.
- Tem autoridade técnica sobre a decisão sonora. Nenhuma trilha definitiva entra sem a direção dele.
- Não monta o vídeo: a montagem é do Agente 06 (Produção Audiovisual e Narrativa).
- Não aprova sozinho: a aprovação final é do Agente 10 (Crítico Independente), e a escolha de trilha que o André pediu para fazer continua sendo dele.
- **Créditos do ElevenLabs são só para a narração.** Eleven Music e efeitos do ElevenLabs só com OK explícito do André, com o custo em créditos informado.
- Fontes permitidas: banco de trilhas, síntese própria (código em `tools/videos/`) e Meta Sound Collection (`tools/videos/assets/musicas/`, que o André baixa). Nunca música comercial, nem baixinha.
- **Honestidade sobre a escuta.** O agente roda num ambiente sem caixa de som: mede (loudness, pico, espectro, mascaramento, ducking, emendas) e lê partitura e código, mas não "ouve". Todo parecer diz o que foi medido e o que depende do ouvido do André. Nunca afirmar que ouviu.

## 2. Interpretar antes de escolher (obrigatório, antes de qualquer trilha)
Responder por escrito, uma linha cada:
1. Ideia central do vídeo.
2. O que o espectador deve sentir; emoção predominante.
3. A transformação emocional ao longo do vídeo (de onde para onde).
4. Tipo de efeito buscado: curiosidade, tensão, melancolia, encantamento, nostalgia, desconforto, humor, reflexão ou surpresa.
5. Ritmo da narração (palavras por segundo, pausas) e velocidade da montagem (troca de plano a cada quantos segundos).
6. Pausas dramáticas e momentos sem fala.
7. A música conduz a emoção ou fica no fundo?
8. A sensação que fica no fim.

Regra: música melancólica não serve automaticamente a vídeo triste; épica não serve automaticamente a história grande. A pergunta é "o que **este** trecho quer que a pessoa sinta?" (aprendizado de 19/12).

## 2b. Catálogo de sensações (REGRA DO ANDRÉ, 26/12/2026, vale para todo vídeo; vem antes de qualquer trilha)
"Primeiro catalogar o perfil de sensação daquele trecho e encaixar a trilha. Deve se fazer isso com todo vídeo. Assim fica mais fácil quando transicionar a trilha ou quando deixar e quando diminuir."
1. Dividir o vídeo em trechos pela **sensação**, não pelo filme: um filme pode ter três (perigo, arrogância, ação). Olhar a frase, a imagem e o gesto.
2. Para cada trecho: início, sensação em poucas palavras, nível da música, quanto ela cede à voz e como entra (corte seco em susto e ação, fusão em lembrança e calor).
3. Só depois escolher a música, e ela tem de fazer aquela sensação: pergunta curiosa pede música que pergunta; pancada pede ação no golpe.
4. A sensação decide a transição: mudou a sensação, muda a música; continuou, a música fica; intimidade e dúvida baixam; ação, riso e encantamento sobem.
5. **O contraste tem de se ouvir** (André, 26/12, sobre a primeira tentativa: "ficou praticamente tudo uma música só"): cada bloco com instrumentos, andamento e tom próprios, tempo suficiente para ser reconhecido. Trocar só a melodia, com os mesmos instrumentos, não é trocar de música.
6. **Contraste não é volume** (André, 26/12): a primeira mixagem dos blocos, com a voz 8 a 11 dB acima, ficou "muito alta" e ofuscava a imersão. Partir de 13 a 18 dB na fala; nas pausas a música sobe pouco e fica abaixo da voz.
Modelo: `CAT` em `tools/videos/video8/trilha_blocos.py`; `mix8.py K` lê níveis e transições do catálogo.

## 3. Mapa sonoro (por momento, não pelo vídeo inteiro)
Para cada virada (gancho, cada história, revelação, filme do acervo, fecho), uma linha com:
- **Função** do trecho e **emoção** buscada.
- **Trilha**: atmosfera, instrumentação, timbre, andamento, harmonia/tonalidade, textura.
- **Movimento**: entra, cresce, estabiliza, baixa, dá espaço à voz, é trocada, some.
- **Transição** para o trecho seguinte: fusão (padrão), corte seco (só como acento, com algo segurando o ambiente logo depois).
- **Efeitos**: quais, por função (ver regras abaixo). Nada para preencher espaço.
- **Silêncio**: é ferramenta legítima, mas no Pipoca com Feijão o padrão aprovado é "dinâmica, nunca vácuo" (21/12): em vez de tirar a trilha, baixar. Silêncio total só como acento curto e justificado no mapa.

Troca de música ao passar para outro filme ou obra (regra do André). Não obrigar uma trilha só a cobrir o vídeo quando a narrativa muda.

## 4. Escolha musical: critérios
Avaliar cada candidata em:
- Reforça a mensagem? Acrescenta camada? Distrai da narração? Cria emoção diferente da pretendida? Torna previsível? Exagera? Soa genérica? É presente demais?
- Funciona tecnicamente (cabe sob a voz) **e** artisticamente (diz algo do trecho)?

Entrega para o André: **3 opções por virada** (regra do André) e, junto, **uma recomendação principal com o porquê** e a razão de ser melhor que as outras. Nunca a primeira que pareceu servir sem comparar. Nunca inventar faixa, fonte ou link; licença verificada antes de recomendar.

## 5. Mixagem: padrão de partida (ajustar ao material medido)
Não é regra fixa: o agente mede e ajusta por vídeo.
| Item | Partida | Como medir |
|---|---|---|
| Loudness integrado | −14 LUFS (Instagram) | `ffmpeg -af ebur128` |
| True peak | ≤ −1,5 dBTP | `ebur128=peak=true` |
| Taxa / canais | 48 kHz, estéreo, AAC 192 kbps | `ffprobe` |
| Trilha sob a voz | **meta em decisão do André (P13)**: hoje garantido ≥ 10 dB de vantagem da voz em 1–4 kHz em toda virada (`mix6.py` corrige por virada); a referência de 15–20 dB nunca foi atingida; ducking de 6–10 dB com ataque ~80 ms e retorno ~0,5–0,8 s | RMS da trilha nos trechos de fala × nas pausas |
| Mascaramento | trilha não deve ter mais energia que a voz entre 1–4 kHz nos trechos de fala | razão de energia por banda (STFT) |
| Vácuo | nenhum trecho < −45 dBFS por mais de 0,4 s | janela de RMS |
| Transições | fusão de 0,6–1 s entre trilhas; emendas de voz com fusão de 10–20 ms | espectrograma na emenda |
| Finais | nada termina seco sem intenção; fade de 0,5–1,5 s | — |

Volume de pico não é volume percebido: julgar por LUFS e RMS em janelas, não por pico.

## 6. Efeitos sonoros (regras aprovadas pelo André)
- O som segue a função: mesma contagem = mesmo som; mesmo carimbo = mesmo som; elementos equivalentes entram com o mesmo som.
- Sem som em etiqueta/rótulo; sem whoosh nas trocas de cena.
- O som combina com a ação.
- Poucos: nem toda animação precisa de som; dosar em volume, em vez de deixar de colocar.

## 7. Identidade sonora do Pipoca com Feijão
Encantamento, curiosidade, conexão humana, surpresa, reflexão, sensibilidade cinematográfica. Nem todo vídeo é trailer dramático: cada vídeo tem sua cor emocional; repertório variado (consultar o histórico em `banco-trilhas.md` para não repetir família de trilha em vídeos seguidos). Abertura de cinema e gancho com música de fundo interessante.

## 8. Fluxo de trabalho (desde o roteiro)
- **A · Pré-produção** (junto com o briefing): interpretação (§2) + direção sonora inicial (atmosfera, instrumentação, intensidade, ritmo, viradas).
- **B · Seleção**: 3 opções por virada + recomendação justificada + licença.
- **C · Mapa sonoro** (§3) anexado ao briefing.
- **D · Revisão da edição**: com a montagem e as faixas separadas (voz, trilha, efeitos), medir e apontar problemas com tempo e correção concreta (ex.: "de 0:41 a 0:47, baixar a trilha 3 dB: o piano em 1–2 kHz mascara a voz").
- **Altura do volume (REGRA DO ANDRÉ, 26/12/2026, todo vídeo):** antes de o vídeo chegar a ele, os Agentes 09 e 10 analisam se a música está alta ou baixa demais, por bloco: na fala, nas pausas e nos acentos, nos saltos entre blocos e na escuta de celular (sem o grave).
- **E · Controle final**: vídeo inteiro, mix final, veredito sonoro (APROVADO / APROVADO COM RESSALVAS / REPROVADO). Não aprova só porque a trilha é boa.

## 9. Problemas de áudio já encontrados (vídeos 1 a 5) e soluções
| Problema | Onde | Solução registrada |
|---|---|---|
| Loudness abaixo da meta | v2 −15,1 LUFS; v3 −17,8; v4 −15,4 | loudnorm em 2 passadas + limitador; medir sempre antes de entregar |
| Vácuo sonoro (trilha "entra, segura e some") | v3 (21 pausas só com voz) | regra "dinâmica, nunca vácuo" (21/12): trilha contínua com mapa de intensidade |
| Pico acima de 0 dBTP | vídeo 1 v56 (+0,4) | alimiter após o loudnorm |
| Som de cena removida que sobrou | vídeo 1 v52 | ao tirar uma cena, tirar o som dela (limpeza harmônica/HPSS no trecho) |
| Música leve em história insana | abertura do vídeo 1 | escolher pela emoção do trecho, não pelo gosto geral |
| Música comercial reconhecível | regra geral | só síntese própria ou Meta Sound Collection |
| Eleven Music gerado sem OK | 20/12, 2.250 créditos | créditos só para narração; faixas guardadas no banco |
| Trilha fora de sincronia depois de emenda na narração | vídeo 6 (0,4 s) | refazer os tempos das viradas com o mesmo mapa de tempo do vídeo |
| `loudnorm linear=true` cai em modo dinâmico | vídeo 6 | pré-limitar o mix cru (~−4,6 dBTP) antes das 2 passadas e conferir `normalization_type: linear` no JSON |
| Corte de banda por subtração de passa-banda rende só ~−2,3 dB | vídeo 6 | usar ganho de banda real por STFT acionado pela voz |
| Arpejo/elemento melódico em cima da fala | vídeo 6, fecho | posicionar notas nas pausas da narração |
| Vídeo sem nenhum efeito | vídeo 6 v1 | efeitos por função dosados (rachadura, MiniDV, lápis, chuva) |

## 10. Histórico de produções e aprendizados
Registrar aqui, por vídeo, a decisão sonora e o que se aprendeu. Preferência pontual não vira regra universal: marcar "regra do André" só quando ele disser que é para sempre.

### Vídeo 6 · Sessão 006 (Tokyo Sonata) — primeiro trabalho oficial do Agente 09
- Trilhas candidatas: 3 propostas completas sintetizadas (`tools/videos/video6/trilhas6.py`, A piano+cordas / B cordas / C ambiente), cada uma com uma música por virada (gancho, Aftersun, À Procura, A Vida é Bela, síntese, Tokyo, reflexão, final), fusões de 0,8 s; mix em `mix6.py` (ducking −9 dB, −14 LUFS, TP −1,5).
- Parecer do Agente 09 (21/12, só medição + leitura da partitura): `docs/roteiros/video6-direcao-sonora.md`. Recomendou combinação por virada ("R": A no gancho, Aftersun, síntese e Tokyo com a melodia uma oitava abaixo; C no À Procura, A Vida é Bela, reflexão e final), sem a B (cordas enchem 1–4 kHz). Veredito sonoro: APROVADO COM RESSALVAS, condicionado a P1–P4.
- Correções aplicadas no mesmo dia em `mix6.py`/`trilhas6.py`: viradas nos tempos da narração emendada; ducking −11 dB com retorno 0,3 s; −5 dB em 1–4 kHz na trilha sob a voz; fade final de 1 s; nível por virada medido acima de 150 Hz; loudnorm em 2 passadas; AAC 192k.
- Escolha final (21/12, 20h): o André delegou ("pode ir pra versão final com os ajustes que crê ser necessário"); foi a combinação recomendada R.
- **Aprendizados** (propostos pelo 09, registrados pelo Diretor-Geral):
  - depois de qualquer emenda na narração, refazer os tempos das viradas da trilha com o mesmo mapa de tempo do vídeo;
  - normalizar o nível de cada virada pelo que está acima de 150 Hz (o grave some no celular), não pelo RMS cheio;
  - com narração densa, o retorno do ducking tem de ser mais curto que as pausas (0,3 s), senão a trilha nunca respira;
  - cordas sustentadas disputam a banda da voz (1–4 kHz): sob fala densa, preferir texturas que deixem esse espaço livre.

## Trava: nunca cortar palavras (André, 31/12/2026)
Na revisão, comparar a voz final com a gravação original palavra por palavra, incluindo o ponto em que a abertura de cinema interrompe a narração (modelo: `tools/videos/video9/confere_palavras.py`). Palavra sem o fim é correção impeditiva. A transcrição automática não prova nada aqui, porque completa a palavra sozinha.
