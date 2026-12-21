# Relatório de implantação · Agentes 09 e 10 (21/12/2026)

## A. Agente 09 · Diretor de Áudio e Sound Design
- **Configurado:** sim, como subagente do projeto em `.claude/agents/agente-09-diretor-de-audio.md` (ferramentas: leitura, escrita, shell, busca). Depois do reinício da sessão o ambiente passou a listá-lo como tipo de subagente `agente-09-diretor-de-audio` e ele foi acionado assim (controle final do vídeo 6).
- **Acionamento:** pela conversa principal (Diretor-Geral), em contexto separado, no briefing (interpretação e mapa sonoro), na revisão da mixagem e no controle final. Previsto nas skills `video-pipoca-com-feijao` e `retomar-pipoca-com-feijao` (propostas de atualização enviadas ao André).
- **Documento:** `docs/audiovisual/AUDIO_DIRECTION_GUIDELINES.md` (método, padrões de mixagem medidos, problemas já encontrados e aprendizados por vídeo). O histórico de faixas continua em `banco-trilhas.md`.
- **Limite honesto:** não ouve; mede (loudness, pico, vácuo, mascaramento 1–4 kHz, emendas) e lê a partitura. O que depende de ouvido vai marcado para o André.

## B. Agente 10 · Crítico Independente
- **Configurado:** sim, `.claude/agents/agente-10-critico-independente.md`, só com ferramentas de leitura e medição (sem Write/Edit). Listado e acionado como tipo `agente-10-critico-independente` nas 3 últimas auditorias.
- **Método:** `docs/INDEPENDENT_CRITIC_PROTOCOL.md` (5 avaliações, escala EXCELENTE → INSUFICIENTE, pendência impeditiva = REPROVADO, formato de parecer). Pedido padrão: `docs/audiovisual/pedido-critico.md` (só material congelado com SHA-256 e critérios; o que o executor mudou só depois do parecer próprio).
- **Independência:** contexto novo a cada auditoria, sem o histórico de produção, régua de medição comum (`tools/videos/lib/medir_mix.py`). Limite: é o mesmo modelo do executor, em outro contexto; não equivale a um revisor humano.
- **Aprovação:** reprovação volta ao executor com correções concretas; toda correção volta ao Crítico. Decisão estratégica continua com o André (divergências vão para `DECISOES.md` › Pendentes).

## C. Memória
- **Criados:** `docs/AGENT_PROTOCOL.md`, `docs/INDEPENDENT_CRITIC_PROTOCOL.md`, `docs/audiovisual/AUDIO_DIRECTION_GUIDELINES.md`, `docs/audiovisual/pedido-critico.md`, `docs/roteiros/video6-direcao-sonora.md`, `docs/auditorias/` (5 pareceres + este relatório), `tools/videos/lib/medir_mix.py`, `.claude/agents/` (2 arquivos).
- **Modificados:** `DECISOES.md` (2 decisões APROVADO de 21/12 e pendentes P11–P14), `LEIA-PRIMEIRO.md`, `STATUS.md`, `audiovisual/funcoes.md`, `audiovisual/checklist-qualidade.md` (pergunta "quando combinado"; varredura de interface de player).
- **Sem duplicar:** dos 14 documentos pedidos, 12 já tinham equivalente; o mapa está em `AGENT_PROTOCOL.md` §5. FINANCIAL_MODEL não existe vigente (P12).

## D. Vídeo 6
- Agente 09: interpretação, mapa sonoro, avaliação das propostas A/B/C, recomendação "R" (A no gancho, Aftersun e Tokyo; C no resto), 2 rodadas (APROVADO COM RESSALVAS → REPROVADO por B1/B2 → corrigido).
- Agente 10: 5 rodadas. Achou, entre outros, trilha fora de sincronia depois da emenda, voz mascarada, vídeo sem efeitos, interface de player gravada em 3 trechos e um engasgo criado por correção. Resultado final do v8: **APROVADO COM RESSALVAS**.
- Falta: o André escolher a trilha (A, B, C ou recomendada) e decidir P13/P14. Na exportação final: restaurar o quadro de 66,9 s.

## E. Estrutura geral e limites
- Agentes 01–08 **não estavam configurados** em nada acessível (repositório, skills, memória); hoje a conversa principal exerce esses papéis guiada pelos documentos de cada área (P11).
- Subagentes não persistem entre conversas: a memória está nos documentos.
- Melhorias pendentes: configurar 01–08; régua comum para imagem (varredura de interface/congelamento) em `tools/videos/lib`; decisões P13 e P14.
