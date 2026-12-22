# AGENT_PROTOCOL · Hierarquia, delegação e aprovação

Criado em 21/12/2026 (implantação dos agentes 09 e 10, pedido do André). Vale para todo trabalho do Pipoca com Feijão.

## 1. Hierarquia
| Nível | Quem | Papel |
|---|---|---|
| 1 | **André (proprietário)** | Decide estratégia, negócio, investimentos, identidade e prioridades. Autoriza publicar, enviar, pagar, apagar e mudanças irreversíveis. |
| 2 | **Agente 10 · Crítico Independente** | Instância final de qualidade técnica e qualitativa. Audita os agentes 01–09 e o Diretor-Geral. Protocolo: `INDEPENDENT_CRITIC_PROTOCOL.md`. |
| 3 | **Agente 01 · Estratégia e Direção-Geral** (o "Diretor-Geral" destes documentos: a conversa principal com o Claude) | Coordena a operação: analisa o pedido, distribui, integra, coordena correções. Propõe estratégia, não decide. Não ignora, resume nem segura uma reprovação do Crítico. |
| 4 | **Agentes 02–09** | Especialistas: executam a missão e respondem pela qualidade do próprio trabalho (hoje só o 09 é um agente separado; ver `AGENTES-STATUS.md`). |

Especialidades: **01 Estratégia e Direção-Geral (nível 3)** · nível 4: 02 Produto e UX · 03 Engenharia e Tecnologia · 04 Marketing e Growth · 05 Direção Criativa e Design · 06 Produção Audiovisual e Narrativa · 07 Curadoria e Pesquisa Cinematográfica · 08 BI, Finanças e Qualidade · **09 Direção de Áudio e Sound Design** (`audiovisual/AUDIO_DIRECTION_GUIDELINES.md`).

## 2. Como cada agente existe de fato
O estado de cada um (Planejado · Configurado · Disponível · Testado · Aprovado operacionalmente), permissões, acionamento, testes e limites ficam só em **`AGENTES-STATUS.md`**. "Está no organograma" não quer dizer que existe.
- Os agentes 09 e 10 são subagentes em `.claude/agents/`. Os papéis 01 a 08 são exercidos pela conversa principal: isso não é delegação e não deve ser descrito como equipe.
- Subagentes não guardam memória entre acionamentos: a memória oficial são os documentos.
- A implementação dos agentes 01 a 08 (formato, fichas, etapas e testes) está em **`PLANO-AGENTES.md`**.

## 3. Fluxo padrão
1. André pede. 2. Diretor-Geral analisa e escolhe só os especialistas necessários. 3. Execução. 4. Diretor-Geral integra. 5. **Crítico audita** (material primeiro, justificativa depois). 6. Aprovado → segue; com ressalvas → registradas e tratadas; reprovado → volta ao executor. 7. Crítico reavalia. 8. Aprendizados nos documentos.
- Tarefa trivial e reversível: fluxo simplificado, sem Crítico.
- Tudo que vai a público, mudança estrutural e decisão com custo: Crítico obrigatório.
- **Vídeos (a partir do vídeo 6):** briefing com direção sonora do 09 → montagem (06) → revisão sonora do 09 → correções → **controle final do 09 no mix corrigido** (S3) → auditoria do 10 → André → entrega. Nenhum vídeo é final sem os dois pareceres.
- **Quem executa o quê no som (S9):** o 09 dirige e mede; a conversa principal (Diretor-Geral/06) executa a mixagem nos scripts; o 09 confere o resultado.
- **Pedido ao Crítico (S1):** montar o pacote com `tools/agentes/pacote_critico.py` e mandar só o caminho dele (`docs/audiovisual/pedido-critico.md`). Quem compara com pareceres anteriores é o Diretor-Geral, depois do parecer.
- **Portão de versão final:** o parecer vale para um arquivo exato (SHA-256). Nova exportação = novo parecer, mesmo para um ajuste pedido pelo André; sem `LIBERADO` no portão, a versão é "sem parecer", nunca "final". O André pode publicar assim mesmo: registra-se como decisão dele.
- **Quem registra (S4):** o Diretor-Geral escreve nos documentos (STATUS, DECISOES, diretrizes) o resultado e os aprendizados dos pareceres; o Crítico não altera o repositório.
- **Régua comum (S10):** áudio é medido por todos com `tools/videos/lib/medir_mix.py`, sobre as faixas separadas que o script de mix exporta (`*_voz.wav`, `*_trilha.wav`).
- **Material congelado:** o Crítico audita uma cópia com SHA-256 anotado no pedido; o executor não mexe nela durante a auditoria.

## 4. Critério de concluído
Só é "concluído" o que foi executado e verificado: site publicado e testado; vídeo na página Vídeos prontos; documento salvo e mesclado no `main`. Nenhum agente esconde reprovação nem apresenta como pronto algo com pendência impeditiva.

## 5. Documentação oficial (mapa, sem duplicar)
O André pediu 14 documentos. Onde já existia um equivalente, ele foi mantido e este mapa aponta para ele.
| Pedido | Arquivo oficial |
|---|---|
| MASTER_PROJECT_BIBLE | `docs/documento-mestre.md` (+ `LEIA-PRIMEIRO.md` como índice) |
| APPROVED_DECISIONS | `docs/DECISOES.md` |
| CURRENT_STATUS | `docs/STATUS.md` |
| ROADMAP | `docs/ROADMAP.md` |
| BRAND_GUIDELINES | `docs/posicionamento.md` (vale acima) + `docs/identidade-oficial.md` |
| CONTENT_PLAYBOOK | `docs/videos-instagram.md` + `docs/audiovisual/` |
| TECHNICAL_DOCUMENTATION | `docs/PLANO.md` |
| PRODUCT_DOCUMENTATION | `docs/documento-mestre.md` (seções de produto) + `docs/historias.md` |
| GROWTH_PLAYBOOK | `docs/plano-funil-v5.md` + `docs/funil-maratona.md` |
| FINANCIAL_MODEL | **não há documento vigente** (`monetizacao-recuperacao.md` foi superado em 20/12). Pendente: criar quando o André definir preços e metas |
| LESSONS_LEARNED | aprendizados ficam no documento da área (ex.: §9–10 de `AUDIO_DIRECTION_GUIDELINES.md`, `padrao-de-qualidade.md`); conflito entre documentos vai para `DECISOES.md` |
| AGENT_PROTOCOL | este arquivo |
| AUDIO_DIRECTION_GUIDELINES | `docs/audiovisual/AUDIO_DIRECTION_GUIDELINES.md` (novo) |
| INDEPENDENT_CRITIC_PROTOCOL | `docs/INDEPENDENT_CRITIC_PROTOCOL.md` (novo) |

## 6. Regras de memória
Preservar decisões aprovadas; registrar mudança com data e motivo; separar sugestão (Pendente) de decisão (APROVADO); hipótese não vira regra; registrar erro recorrente e solução; não inventar o que falta; apontar conflito entre documentos; nunca declarar atualização que não foi feita.
