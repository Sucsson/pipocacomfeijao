# Parecer do Agente 10 · Crítico Independente — 21/12/2026

Primeira missão oficial. Duas auditorias: a PARTE 2 (vídeo 6) foi feita primeiro e a PARTE 1 (estrutura de agentes) depois.
Pasta de trabalho: `/home/claude/critico10/` (scripts `an1.py` a `an15.py`, folhas de contato em `cs/`, quadros em `f/`). Nenhum arquivo do repositório foi alterado.

---

# PARTE 2 · Vídeo 6 (Sessão 006) · `auditoria_v6.mp4` (trilha R)

## 1. Resultado
**APROVADO COM RESSALVAS.** A imagem e a narrativa podem seguir. **O áudio não deve ser publicado** antes das correções C1 a C3. Pelo corte do checklist não há FALHA nos blocos A, B ou F, e há 3 FALHAs nos blocos C e D (o limite é 3). Mesmo assim, as FALHAs de som são de inteligibilidade, e a correção P1 que o Agente 09 pediu **não atingiu a meta que ele mesmo fixou**.

Arquivo auditado: `auditoria_v6.mp4` (sha256 começa por `db55c32402a0fefa`). O áudio é idêntico ao `mix_R.wav` (`49991cf00ef4ae15`): −14,0 LUFS, LRA 2,9 LU, nas duas medições.

## 2. Critérios avaliados e o que foi de fato medido
| Bloco | Como foi verificado | Situação |
|---|---|---|
| A Narrativa | roteiro × legendas da folha de contato (1 quadro/s, 158 quadros) × `palavras2.json` (transcrição automática que já existia) | OK* |
| B Cena a cena | 8 folhas de contato, quadros em resolução cheia nos pontos de dúvida, diferença entre quadros (cortes e fusões), segmentos em `v6/seg/` | OK, com ressalvas |
| C Visual | quadros 1080×1920 (marca, legenda, crédito, card) e card × `functions/_catalog.js` | 1 FALHA leve |
| D Som | separação voz/trilha por regressão em janelas de 0,1 s (voz = `gancho2`+`resto2`, trilha = `trilha_R` e versão filtrada em 1–4 kHz; resíduo −26 dB), LUFS de curto prazo, STFT da banda 1–4 kHz, vácuo em janelas de 50 ms, leitura do `mix6.py`/`trilhas6.py` e simulação do corte de banda | 2 FALHAs |
| E Técnico | ffprobe, ebur128 com true peak, blackdetect, contagem de palavras | OK |
| F Fatos | card × acervo publicado (`_catalog.js`, `_cannes.js`) | OK |

\*Limite: não há transcritor local e não usei o do ElevenLabs (os créditos são só da narração). A conferência palavra por palavra se apoia nas legendas e na transcrição que já existia. **Eu meço e não ouço.** Timbre, pronúncia e gosto musical dependem da escuta do André.

## 3. Pontos fortes (reconhecer)
- **O ponto de vista funciona na tela.** O espectador é o pai em três situações, e a metáfora pilar/casa começa no batente (0 s) e fecha na casa acesa nas mãos (128,7 s). As ilustrações têm nível de capa: o mar à noite com visor MiniDV, o arame com desenho de criança, os três emblemas e as mãos com a casa.
- **Escolhas de imagem com ideia, sem literalidade.** O REC que "desliga" em chiado (31,0 s) tira a lembrança do quadro, e as teclas de piano (97,3 s) abrem a "Sonata". Não há etiquetas, e o crédito em cada moldura é legível. Os trechos reais estão no perfil do vídeo 5.
- **Técnica correta.** 1080×1920, 30 fps, H.264, AAC 197 kbps, 48 kHz; −14,0 LUFS; true peak −1,6 dBTP; nenhum quadro preto; 426 palavras em 157,8 s (2,7 palavras/s).
- **Nenhum vácuo:** a janela mais baixa de 50 ms fica em −30 dBFS. O fade final de 1 s vai de 156,8 a 157,8 s.
- **Viradas sincronizadas** (P2 do 09 resolvido): as trocas de trilha em 34,8 · 60,43 · 86,93 · 97,28 · 128,72 · 142,02 caem a ≤0,2 s dos cortes de imagem medidos.
- **Sem áudio dos clipes.** O resíduo depois de tirar voz e trilha é só o clique final: não sobrou nada de "Under Pressure" nem de outra música comercial.
- O card bate com o acervo publicado: premissa, Japão · Drama · 2h · IMDb 7,5, selo Cannes.

## 4. Problemas (com tempo e arquivo)
| # | Tempo | Problema medido | Item |
|---|---|---|---|
| 1 | **142,4–145,0** ("é uma dessas histórias que vão muito", logo depois do título) e 141 s ("quem mais ama") | O arpejo de piano do "final" cai sobre a voz. Na banda 1–4 kHz, a mediana voz−trilha é **−3,4 dB** em 142–145 s, com janelas de 1 s em −8,5 dB (143) e −7,2 dB (144); em 141 s, −6,0 dB. É o P8 do 09, **não tratado** | D · voz inteligível · FALHA |
| 2 | **86,93–97,28** (síntese: "Em cada uma delas existe um pai…", a frase-tese) | Na banda, voz−trilha tem mediana **1,3 dB**, e em **47%** dos quadros de fala a trilha fica acima da voz (janelas de 90 a 97 s entre −1 e −3,9 dB). A R usa a A aqui (cordas que abrem até 3,2 kHz), o P7 não foi aplicado e o `ALVO` da síntese ainda **subiu** para −17 | D · FALHA |
| 3 | fala inteira | Voz−trilha em loudness de curto prazo: **mediana 6,2 LU** (de 3,9 a 8,8 por trecho de 8 s). A diretriz pede 15–20 dB. Na banda 1–4 kHz: À Procura 4,9 dB, Tokyo 4,4, Reflexão 6,0, Vida é Bela 10,3, Aftersun 15,2 (a meta do 09 é ≥10). Ponto isolado pior: **124 s, −13,5 dB** ("esconder seus próprios problemas") | D · mascaramento |
| 4 | todo o vídeo | **Nenhum efeito nem ambiência**: o resíduo depois de voz e trilha fica em −40 LUFS, só com o clique da tela final. A rachadura (4,6–7,4 s), o chiado do REC (30,9–31,2 s), o desenho que se risca (73–79,5 s) e a chuva (97–102 e 111–118 s) estão mudos. Contraria `padrao-de-qualidade.md` §8 ("dosados, nunca omitidos") e a lição do vídeo 5 v9 | D · efeitos · FALHA |
| 5 | 97,28 | O corte de imagem e a troca de trilha caem dentro de "conseguir" (97,12–97,58). A pausa vem em 97,58–98,10 | B/D · ressalva |
| 6 | 97,3 · 60,4 · 128,7 · 142,0 | As fusões continuam lineares: a trilha afunda 7–8 dB em 97,3 s e cerca de 4 dB nas outras viradas (P6 do 09, não tratado) | D · ressalva |
| 7 | mix | O "loudnorm em 2 passadas (linear)" **roda em modo dinâmico**: a 2ª passada informa `normalization_type: dynamic` porque o mix cru tem TP +0,02 dBTP e precisa de +2,6 dB. O ganho da voz varia cerca de 2,5 dB (razão de 1,12 a 1,50 entre janelas) | E · ressalva |
| 8 | 142–152 | O card começa em y≈350 (o padrão é ≈175) e não tem "LINK NA BIO", e a narração revista também não fala do link. O espectador ouve "conheça o acervo" sem saber onde | C · FALHA leve |
| 9 | 42–55 | A ilustração 3 (pai abraçando o filho dormindo, 42–49,8 s) é seguida pelo trecho real do mesmo gesto (49,8–54,9 s): repete a ideia, e a imagem real existe (`padrao` §10). O material de À Procura vem de um clipe só, então a margem é pequena | B · ressalva (André) |
| 10 | 106,7–118 | O `seg/tk_praca.mp4` (trecho real: o pai de terno na praça, entre outros demitidos) foi preparado e **não entrou**. No lugar, a ilustração 6 (homem no banco) mostra quase o mesmo (`padrao` §10) | B · ressalva (André) |
| 11 | 0–12,9 | O gancho é uma imagem só por 12,9 s (zoom lento, fissura e luz que baixa). As "velas que não acendem / porta que fecha" do briefing não entraram. É risco de retenção, não falha | risco |
| 12 | 61–72 e 80–86 | A Vida é Bela: o mesmo cenário (a cena da "tradução") aparece, é interrompido pelo desenho (73–79,5 s) e volta. Julguei **OK**: são momentos diferentes, e a volta é o desfecho da ideia ("faz o menino acreditar que é um jogo"). Fica registrado porque o checklist é estrito nesse ponto | B · observação |

## 5. Riscos
- **Celular:** com voz só cerca de 6 LU acima da trilha e a banda da fala disputada, a voz pode embolar em alto-falante pequeno justo na tese (síntese) e no fecho. O gancho tem 82% da energia da trilha abaixo de 250 Hz: no celular, quase só a voz fica.
- **Escuta pendente (👂 André):** "enredos" em 148,3 s (a transcrição automática leu "em redes"); "Tokyo" dito "Tóquio"; o caráter de cada trilha; se as emendas A↔C soam da mesma família.
- **Reprodutibilidade:** `/home/claude/v6` é compartilhado e sobrescrito. As `mix_A/B/C` que o 09 mediu foram regeneradas depois do parecer dele, e um mp4 estava sendo gravado nessa pasta durante a auditoria. Auditoria só sobre cópia congelada, com hash.
- **A trilha ainda vai ser escolhida:** qualquer troca (A, B, C ou R) refaz o mix, e o mix novo volta ao 09 e ao 10 (protocolo §2).

## 6. Correções exigidas
| # | Onde | Correção concreta | Meta de verificação |
|---|---|---|---|
| **C1** (bloqueia publicar) | `trilhas6.py`, seção `final`; 142,0–145,5 s | Pôr as 5 notas do arpejo dentro da pausa 141,8–142,3 (uma a cada 0,1 s) ou começar depois de 146,2 s ("arroz."); como alternativa, −8 dB no arpejo | banda 1–4 kHz voz−trilha ≥10 dB em 141–146 s, sem janela de 1 s abaixo de 0 dB |
| **C2** (bloqueia) | `trilhas6.py`/`mix6.py`, síntese 86,93–97,28 | Aplicar o P7 (piano −4 dB e cordas com passa-baixa fixo em 1,8 kHz) e voltar o `ALVO` da síntese de −17 para −19; ou usar a C na síntese (medi 4,7 dB antes de qualquer ajuste) | mediana na banda ≥10 dB, menos de 10% dos quadros com trilha acima da voz |
| **C3** (bloqueia) | `mix6.py`, linhas do corte "−5 dB em 1–4 kHz" | O corte atual subtrai um passa-banda de 2ª ordem e rende **−2,3 dB** de média em 1–4 kHz (−4,6 só em 1,5–2,5 kHz; simulei sobre a trilha R). Trocar por ganho de banda real (STFT ou filtro de fase zero, `sosfiltfilt`) de −6 dB acionado pela voz. Se À Procura, Tokyo e Reflexão não chegarem a 10 dB, baixar o `ALVO` delas em 3 dB. Corrigir o ponto de 124 s | todas as viradas ≥10 dB na banda; voz−trilha ≥10 LU de curto prazo sob a fala, ou decisão registrada que rebaixe a meta de 15–20 dB (ver Parte 1) |
| **C4** | `mix6.py`, loudnorm | Limitar o mix cru a ≤ −4,5 dBTP **antes** da 1ª passada, para a 2ª ficar linear, e conferir `normalization_type: linear` no JSON. Se não for possível, registrar que é dinâmico | JSON da 2ª passada |
| **C5** | som do vídeo | Efeitos mínimos, abaixo da voz em 1–4 kHz: estalo grave na fissura (4,6–7,4 s, <800 Hz, ≈ −32 dBFS); clique de MiniDV + 0,25 s de chiado em 30,9 s (≈ −30 dBFS); lápis em 73–79,5 s (>4 kHz, ≈ −38 dBFS); chuva fina em 97–102 e 111–118 s (≈ −42 dBFS) | resíduo com eventos nesses tempos e banda ainda ≥10 dB |
| C6 | montagem (`video6.py`) + `VIR`, 97,28 | Mover o corte das teclas e a troca de trilha para **97,7 s**, na pausa depois de "conseguir" | corte medido entre 97,58 e 98,10 |
| C7 | `trilhas6.py`, `proposta()` | Fusão de potência constante (seno/cosseno) de 0,8 s | trilha sem queda >2 dB no meio das fusões |
| — | André decide | Problemas 8, 9, 10 e 11 (LINK NA BIO no card; ilustração 3 × trecho real; `tk_praca` em 106,7–110,9 s no lugar de `tk_sai`; gancho com uma imagem só) | — |

Depois de C1 a C5, o mix volta ao Agente 09 para a medição e depois a mim para reavaliação. Sugestão: exportar no `mix6.py` as faixas separadas (voz, trilha já processada, efeitos). Sem elas, toda auditoria tem de separar por regressão, como eu fiz.

## 7. Justificativa
A montagem cumpre o roteiro, o padrão de qualidade e a direção de arte: nenhuma FALHA em A, B ou F. Por isso o vídeo não é reprovado. O som, porém, foi dado como "corrigido" e não está: a meta de inteligibilidade do próprio Agente 09 (≥10 dB na banda da fala) só é atingida em 3 das 8 viradas, e a frase-tese (síntese) e o fecho logo depois do título do filme seguem mascarados. Há duas ressalvas de método: o corte de −5 dB rende −2,3 dB, e o loudnorm não é linear. O vídeo também não tem nenhum efeito sonoro, contra uma regra que o André já cobrou no vídeo 5. São correções de mixagem baratas e localizadas, que não pedem remontagem (`padrao` §15).

## 8. Auditoria do trabalho do Agente 09 (`docs/roteiros/video6-direcao-sonora.md`, lido só depois da análise acima)
| Afirmação do 09 | Minha verificação | Confere? |
|---|---|---|
| Pausas (7,56–8,0 · 86,42–87,22 · 97,58–98,1 · 141,8–142,3 · bordão até 156,64) e 2,7 palavras/s | `palavras2.json` e a contagem do roteiro (426 palavras / 157,8 s) | ✓ |
| P2: viradas atrasadas pela emenda das 16h12 | os tempos novos coincidem com os cortes medidos | ✓ diagnóstico certo; corrigido |
| Voz−trilha de 6,9 a 9,1 dB (antes) contra a meta de 15–20 | hoje mediana de 6,2 LU, e o protótipo dele (`/home/claude/agente09/mix_combo.wav`) mede 6,4 dB | ✓ a medição confere, mas **nem a correção proposta resolvia isso**, e o parecer não disse |
| Banda depois da correção (protótipo): 11–15 dB na maioria das viradas | pelo meu método, no protótipo dele: Procura 7,5 · Tokyo 8,5 · Reflexão 8,9 · Síntese 3,3; no mix atual: 4,9 · 4,4 · 6,0 · 1,3 | ✗ parcial: o meu método dá de 2 a 4 dB a menos no mesmo arquivo (diferença de método, mesma ordenação), **e o mix implementado ficou mais 2,5–4 dB abaixo do protótipo** |
| Fusões lineares afundam de 2 a 7 dB (P6) | 4 dB e 7–8 dB na trilha R atual | ✓ |
| Gancho com cerca de 90% da energia abaixo de 200 Hz (P5) | 82% abaixo de 250 Hz na R | ✓ (ordem de grandeza) |
| Efeitos ausentes na rachadura e no REC (P10) | resíduo sem nenhum evento | ✓ |
| Arpejo do final sobre "Tóquio Sonata é…" (P8) | −3,4 dB em 142–145 s na R | ✓ continua aberto |
| AAC a 164 kbps | as cópias que existem (`critico_v2/v3.mp4`, auditoria) têm 197 kbps; não dá para refazer a medida dele (arquivos sobrescritos) | não verificável |

**A recomendação se sustenta?** Em boa parte, sim. No mix atual, a R é a melhor ou empata com a melhor em 6 das 8 viradas na banda da fala (gancho e Aftersun pela A, Vida é Bela pela C). As exceções: **na síntese**, a escolha da A dependia do P7, que não foi feito, e assim a C mede melhor (4,7 contra 1,3 dB); **no final**, nenhuma opção resolve o P8 sem mexer no arpejo. A leitura musical (cor de cada virada, risco de clichê nas progressões I–V–vi–IV e i–VI–III–VII) é razoável, e ele marcou com honestidade o que depende do ouvido.

**Falhas de processo no trabalho do 09:**
1. Veredito "APROVADO COM RESSALVAS" junto com "não devem ir para publicação sem P1 a P4". Pela escala, isso é REPROVADO.
2. Aceitou que a meta de 15–20 dB fica de fora sem propor rebaixá-la nem um caminho para chegar lá.
3. **Não houve controle final do 09 sobre o mix corrigido** (etapa E das diretrizes). O parecer dele é sobre os mixes antigos ("provisório"), e as correções P1–P5 foram aplicadas e enviadas direto ao 10.

**Itens P1–P5/P3 declarados como resolvidos, conferidos no áudio atual:**
| Item | No código | No áudio | Situação |
|---|---|---|---|
| P2 tempos das viradas | ✓ | ✓ (≤0,2 s dos cortes) | **resolvido** (só o 97,28 cai dentro de uma palavra, herdado da montagem) |
| P1 ducking −11 dB | ✓ | nas pausas longas a trilha sobe +8,4 dB (12,0–12,9) e +11,4 dB (86,5–87,3); sob a fala corrida, a redução média efetiva é de ~5 dB | **parcial** |
| P1 −5 dB em 1–4 kHz sob a voz | ✓ (subtração de passa-banda) | rende −2,3 dB de média (−4,6 no centro) | **não atinge** |
| P1 meta "banda ≥10 dB" | — | 3 de 8 viradas | **não resolvido** |
| P4 retorno de 0,3 s | ✓ | respiros sobem (ver acima); oscilação mediana da trilha dentro da fala de 2,5 dB em 3 s, máx. 8,7 dB (25, 41–42, 71–72, 89–90, 141 s) | **resolvido** (👂 conferir se "bombeia" nesses pontos) |
| P3 fade final | ✓ | 1 s, de −18 a −55 dBFS no último quadro | **resolvido** |
| P5 nível medido acima de 150 Hz | ✓ | — | **resolvido** (no código) |
| P11 loudnorm em 2 passadas | ✓ escrito | a 2ª passada roda em **modo dinâmico** | **não resolvido de fato** |
| AAC 192k | — | 197 kbps | **resolvido** |

---

# PARTE 1 · Estrutura de agentes

## 1. Resultado
**APROVADO COM RESSALVAS.** A estrutura é honesta no essencial: admite que o Crítico é o mesmo modelo, que não há escuta e que os agentes 01–08 não existem. Há, porém, documentos em conflito, uma etapa do fluxo que na prática foi pulada e uma independência que depende de disciplina, não de isolamento.

## 2. O que foi lido e verificado
`AGENT_PROTOCOL.md`, `INDEPENDENT_CRITIC_PROTOCOL.md`, `AUDIO_DIRECTION_GUIDELINES.md`, `.claude/agents/agente-09*.md` e `agente-10*.md`, `DECISOES.md` (§5, §6, Pendentes), `LEIA-PRIMEIRO.md`, `funcoes.md`, `checklist-qualidade.md`, `padrao-de-qualidade.md`, `videos-instagram.md`, as skills `video-pipoca-com-feijao` e `retomar-pipoca-com-feijao` (cópias sincronizadas em `/root/.claude/skills/synced/…`) e `tools/videos/lib/pcf_render.py`. Testei a independência na prática nesta própria missão.

## 3. Pontos fortes
- O limite honesto está escrito: é o mesmo modelo em outro contexto, sem escuta humana, e o que depende do André vem marcado com 👂.
- Hierarquia clara: o Crítico não decide estratégia, e a aprovação técnica não substitui a autorização do André.
- Agentes 01–08 inexistentes declarados como tais (DECISOES P11), sem fingir que funcionam.
- Mapa de documentos sem duplicar arquivos (`AGENT_PROTOCOL` §5).
- O parecer do 09 é medido, com tempos e correções concretas. Foi útil: P2, P6 e P8 estavam certos.

## 4. Problemas
| # | Tipo | Onde | Problema |
|---|---|---|---|
| E1 | Independência | este acionamento | O pedido ao Crítico já trazia a justificativa do executor ("a mixagem foi refeita para tratar P1–P5… ducking −11 dB…"), o que contraria o protocolo §2 ("material primeiro"). O briefing, o §10 das diretrizes e a tabela de status de `videos-instagram.md` também trazem relatos do executor dentro dos "critérios". A independência hoje é **disciplina**, não isolamento |
| E2 | Independência / ferramentas | `AGENT_PROTOCOL` §2 | "Quando a sessão não carrega os subagentes… o efeito é o mesmo." **Não é.** Rodando como subagente geral, eu tinha Write, Edit e as demais ferramentas: a restrição `tools:` do `agente-10*.md` (sem Write) não vale nesse modo. Só a instrução "não altere o repositório" impede a alteração |
| E3 | Fluxo pulado | vídeo 6 | O fluxo é "revisão sonora do 09 → auditoria do 10". As correções do 09 foram aplicadas e vieram direto ao 10, sem o controle final do 09 (etapa E das diretrizes). O parecer dele continua "provisório" sobre mixes que já não existem |
| E4 | Conflito | registro do parecer | O protocolo §6.9 e o §9 mandam o Crítico registrar aprendizado em `STATUS`/`DECISOES`/diretrizes, mas o `agente-10*.md` proíbe alterar o repositório. Não está escrito quem registra (presumo que seja o Diretor-Geral) |
| E5 | Conflito | entradas do Crítico | `funcoes.md` §8 e a skill de vídeo dizem "só três entradas: vídeo, roteiro, checklist"; o protocolo do 10 manda ler também `DECISOES` e as diretrizes; nesta missão vieram ainda o briefing, as faixas separadas e o parecer do 09. É preciso uma lista única |
| E6 | Conflito | metas de som | Pico: "≤ −1,5 dBTP" (diretrizes, `funcoes` §4), "abaixo de −1 dB" (checklist E), −2 dBTP (vídeo 1 v56). Ducking: "6–10 dB, retorno 0,5–0,8 s" (diretrizes §5) contra o aplicado (−11 dB, 0,3 s), sem atualizar a diretriz. "Trilha 15–20 dB abaixo da voz" nunca foi atingida em nenhum mix medido (6–9 dB): ou a meta é irreal, ou ninguém a cumpre. Isso precisa de decisão |
| E7 | Conflito | checklist A | "O fecho tem a pergunta para comentar" é obrigatório, mas o André decidiu sem pergunta no vídeo 6. Deveria ser "quando combinado no briefing" |
| E8 | Conflito | card | `videos-instagram.md`: "LINK NA BIO logo abaixo do card" × vídeo 1 v56 "sem LINK NA BIO". O vídeo 6 saiu sem, e a narração também não fala do link |
| E9 | Sobreposição | quem mixa | `funcoes.md` §4 e §7 ainda põem a mixagem com o "Diretor técnico"; as diretrizes dizem que o 09 "responde pela mixagem", mas "não monta". Na prática, a conversa principal mixou seguindo o 09. Não está escrito quem executa a mixagem e quem só a dirige |
| E10 | Desatualização | `AGENT_PROTOCOL` §2 | Diz que a entrada nas skills foi "proposta enviada ao André"; as skills sincronizadas já citam os agentes 09 e 10 |
| E11 | Lacuna de ferramenta | `tools/videos/lib` | `medir_audio` só mede LUFS e TP. Não há rotina comum de voz × trilha (banda, ducking, vácuo), e o `mix6.py` não exporta as faixas separadas. O 09 e o 10 medem com scripts próprios, com métodos diferentes: no mesmo arquivo, o resultado difere de 2 a 4 dB |
| E12 | Lacuna de processo | pasta de trabalho | Auditoria sobre arquivos que mudam (`/home/claude/v6` sobrescrito durante a auditoria). Falta a regra de cópia congelada com hash |
| E13 | Escala | parecer do 09 | Veredito "APROVADO COM RESSALVAS" junto com "não publicar". Falta uma regra: pendência impeditiva = REPROVADO |
| E14 | Acesso | 01–08 | O protocolo §7 descreve como o Crítico audita os agentes 01–08, que não existem: na prática ele audita a conversa principal. Não é falha, mas convém escrever assim |

Sobre o acesso: para o vídeo 6, eu tive o que precisava (vídeo, narração separada, trilhas cruas, código, acervo). O que falta é escuta humana (limite assumido) e um transcritor local para conferir a narração palavra por palavra sem gastar créditos.

## 5. Riscos
- A independência pode ser contaminada pelo próprio pedido do Diretor-Geral (E1), e o Crítico pode acabar validando o relato em vez do material.
- Sem uma meta de mixagem decidida (E6), cada vídeo é aprovado ou reprovado por um número diferente.
- Sem o controle final do 09 (E3), o 10 vira o único verificador de som, e a dupla checagem prometida não existe.

## 6. Correções exigidas (estrutura)
| # | Arquivo | Correção |
|---|---|---|
| S1 | `AGENT_PROTOCOL.md` §3 e skill de vídeo | Escrever um **modelo de pedido ao Crítico**: só caminhos de material e critérios, nenhuma descrição do que foi corrigido. A lista do que foi feito vai num arquivo à parte, que o Crítico abre depois do próprio parecer (como foi feito aqui com o parecer do 09) |
| S2 | `AGENT_PROTOCOL.md` §2 | Trocar "o efeito é o mesmo" por: "o contexto é separado, mas a restrição de ferramentas não vale; o Crítico só escreve em `/home/claude/critico*/`" |
| S3 | `AGENT_PROTOCOL.md` §3 / diretrizes §8 | Depois de corrigir o mix, o 09 faz o controle final (etapa E) **antes** de chamar o 10; o parecer do 09 ganha uma seção "verificação do mix corrigido" |
| S4 | `INDEPENDENT_CRITIC_PROTOCOL.md` §6 e §9 | Escrever que o **Diretor-Geral** registra o resumo do parecer em `STATUS`/`DECISOES`; o Crítico entrega o texto pronto |
| S5 | `funcoes.md` §8 + skill de vídeo | Uma lista única de entradas do Crítico: vídeo (cópia congelada com hash), roteiro, briefing, checklist, padrão, diretrizes, faixas separadas; o parecer do especialista só depois |
| S6 | `DECISOES.md` › Pendentes (para o André) | Decidir a meta de mixagem: manter "15–20 dB" (e então os mixes atuais reprovam) ou adotar "voz ≥10 LU acima da trilha sob a fala e ≥10 dB na banda 1–4 kHz em toda virada". Unificar o pico (−1,5 dBTP) no checklist E e em `funcoes.md` |
| S7 | `checklist-qualidade.md` A | "Pergunta para comentar **quando combinado no briefing**" |
| S8 | `videos-instagram.md` (card) | Resolver LINK NA BIO (sim ou não) e registrar como regra |
| S9 | `funcoes.md` §4 | Dizer que o 09 dirige e mede, e que a conversa principal (06) executa a mixagem |
| S10 | `tools/videos/lib` | Criar `medir_mix.py` (LUFS, TP, banda 1–4 kHz voz × trilha por virada, ducking, vácuo, conferência de que o loudnorm ficou linear) e fazer os scripts de mix exportarem as faixas separadas. O 09 e o 10 passam a usar a mesma régua |
| S11 | `INDEPENDENT_CRITIC_PROTOCOL.md` §4 | "Pendência impeditiva de publicação = REPROVADO" vale também para os pareceres de especialista |
| S12 | `AGENT_PROTOCOL.md` §2 | Atualizar a frase sobre as skills (já integradas) |

## 7. Justificativa
O desenho é bom e honesto nos limites que importam. A falha principal está no que só o uso revelou: nesta primeira rodada, o pedido trouxe a justificativa junto, a revisão final do 09 foi pulada e as metas de som se contradizem entre os documentos. Nada disso pede uma estrutura nova: são ajustes de texto e uma ferramenta comum de medição. A decisão da meta de mixagem (S6) e a do LINK NA BIO (S8) são do André.

---

## Para registrar (sugestão ao Diretor-Geral)
- `AUDIO_DIRECTION_GUIDELINES.md` §9, problema novo: "loudnorm `linear=true` cai em modo dinâmico quando TP medido + ganho > alvo; pré-limitar o mix cru e conferir `normalization_type`". Outro: "corte de banda por subtração de passa-banda de 2ª ordem rende ~−2,3 dB, não o valor nominal".
- `STATUS.md` (vídeo 6): "Agente 10, 21/12: APROVADO COM RESSALVAS; som bloqueado para publicação até C1–C5."
