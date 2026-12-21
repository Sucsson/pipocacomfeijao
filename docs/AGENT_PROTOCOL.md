# AGENT_PROTOCOL · Hierarquia, delegação e aprovação

Criado em 21/12/2026 (implantação dos agentes 09 e 10, pedido do André). Vale para todo trabalho do Pipoca com Feijão.

## 1. Hierarquia
| Nível | Quem | Papel |
|---|---|---|
| 1 | **André (proprietário)** | Decide estratégia, negócio, investimentos, identidade e prioridades. Autoriza publicar, enviar, pagar, apagar e mudanças irreversíveis. |
| 2 | **Agente 10 · Crítico Independente** | Instância final de qualidade técnica e qualitativa. Audita os agentes 01–09 e o Diretor-Geral. Protocolo: `INDEPENDENT_CRITIC_PROTOCOL.md`. |
| 3 | **Diretor-Geral** (a conversa principal com o Claude) | Analisa o pedido, distribui, integra, coordena correções. Não ignora uma reprovação do Crítico. |
| 4 | **Agentes 01–09** | Executam e respondem pela qualidade do próprio trabalho. |

Especialidades (nível 4):
01 Estratégia e Direção-Geral · 02 Produto e UX · 03 Engenharia e Tecnologia · 04 Marketing e Growth · 05 Direção Criativa e Design · 06 Produção Audiovisual e Narrativa · 07 Curadoria e Pesquisa Cinematográfica · 08 BI, Finanças e Qualidade · **09 Direção de Áudio e Sound Design** (`audiovisual/AUDIO_DIRECTION_GUIDELINES.md`).

## 2. Como cada agente existe de fato (estado em 21/12/2026)
- **Agentes 09 e 10**: configurados como subagentes do projeto em `.claude/agents/agente-09-diretor-de-audio.md` e `.claude/agents/agente-10-critico-independente.md`, com instruções, ferramentas e documentos próprios. Também estão no fluxo das skills `video-pipoca-com-feijao` e `retomar-pipoca-com-feijao` (proposta enviada ao André em 21/12). Quando a sessão não carrega os subagentes do repositório, a conversa principal os aciona como subagente geral passando o arquivo de instruções como missão: o efeito (contexto separado, material primeiro) é o mesmo.
- **Agentes 01–08**: na data da implantação, **não havia configuração deles** no repositório, nas skills nem na memória acessíveis ao Claude. Hoje essas especialidades são exercidas pela conversa principal, guiadas pelos documentos da área (tabela do §5). Configurar cada um como subagente é melhoria pendente (ver `DECISOES.md`, Pendentes).
- Subagentes não são persistentes entre conversas: cada acionamento começa do zero e se apoia nos documentos. Por isso a memória oficial está nos arquivos do repositório.

## 3. Fluxo padrão
1. André pede. 2. Diretor-Geral analisa e escolhe só os especialistas necessários. 3. Execução. 4. Diretor-Geral integra. 5. **Crítico audita** (material primeiro, justificativa depois). 6. Aprovado → segue; com ressalvas → registradas e tratadas; reprovado → volta ao executor. 7. Crítico reavalia. 8. Aprendizados nos documentos.
- Tarefa trivial e reversível: fluxo simplificado, sem Crítico.
- Tudo que vai a público, mudança estrutural e decisão com custo: Crítico obrigatório.
- **Vídeos (a partir do vídeo 6):** briefing com direção sonora do 09 → montagem (06) → revisão sonora do 09 → auditoria do 10 → André → entrega. Nenhum vídeo é final sem os dois pareceres.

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
