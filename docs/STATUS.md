# Status do Pipoca com Feijão

Atualizado em **25/12/2026**. Uma ou duas linhas por frente: o diário fica no `PLANO.md`. Ao terminar um trabalho, atualizar a linha da frente.

## Visão geral
- **Fase:** pré-lançamento. Site no ar (pipocacomfeijao.com.br) com assinatura funcionando, 4 assinantes fundadores, Instagram @pipocacomfeijao1 começando.
- **Aposta atual:** ganhar audiência com vídeos em escala no Instagram e trocar a porta de entrada do site pela /historias (entra pelo desejo, assina pela descoberta).
- **Gargalo principal:** a porta de entrada do site ainda é a Maratona dos 3 ingressos, que o André já decidiu substituir. Os vídeos vão levar público para um funil que ele considera errado.

## Frentes

| Frente | Como está | Próximo passo |
|---|---|---|
| **Site · porta de entrada** | /historias especificada e aprovada (`historias.md`, protótipo no Design "nova porta de entrada"), **ainda não construída**. Conta grátis continua com a Maratona. | Construir a /historias com O Lagosta, tirar a Maratona da conta grátis, boas-vindas pós-pagamento |
| **Site · área do assinante** | Acervo com filtros especiais (Premissa, Emoção, Grau de Feijão) e avançados de múltipla escolha, sorteios, "Consulte o PCF", Meu Perfil, Comunidade (só resenhas e HYPAR), carteira no chat, filtro "Premiados" (Oscar + Cannes, 18/12), faixa de aviso para filmes pesados. "Suas 3 primeiras descobertas" já está no ar para o assinante. | Sem pendência aberta: o foco é a porta de entrada |
| **Site · Painel de Controle** | Avisos, métricas, custos da IA, aba Supabase, importador, Instagram/pautas. | Sem pendência aberta |
| **Acervo e curadoria** | ~510 filmes com Grau de Feijão revisado. "Onde assistir" com ChatGPT, Gemini, Grok, a planilha da amiga e correções manuais. Toni Erdmann incluído em 16/12 (Grau de Feijão 6, revisado). | ~05/01/2027 renovar "onde assistir"; meta de 80% de cobertura no lançamento |
| **Vídeos em escala** (quadro "Descobertas do Cinema") | Vídeo 1 Truman v63 final (22/12: cenas no padrão dos vídeos 5 e 6 e trilha nova; Agente 10 APROVADO COM RESSALVAS, portão LIBERADO) · vídeo 2 Dorama v24 final · vídeo 3 Mandela v7 final · vídeo 4 "O medo está no ouvido" v8 final (20/12) · vídeo 5 "A mesa do all in" v10 final (21/12; referência do padrão de qualidade) · vídeo 6 "O pai que segura a casa" (Tokyo Sonata) montado; v8 (trilha recomendada) **APROVADO COM RESSALVAS pelo Agente 10** (21/12, pareceres em `docs/auditorias/`), depois de 2 rodadas do Agente 09 e 5 do 10. A **v12** (a da página) passou no portão, APROVADO COM RESSALVAS, e o André a aprovou em 22/12 mantendo os três pontos levantados; falta só o parecer sonoro do 09 nessa versão. Vídeo 7 "O futuro tem 188 anos" **v3 final** (22/12: trilha A, portão LIBERADO, capa do cofre escolhida pelo André). Tudo na página Vídeos prontos. Vídeo 8 "O mundo está ficando cinza": roteiro aprovado (25/12, versão do carro amarelo); briefing aguardando aprovação, imagens e trechos. | Vídeos 1 a 4 reavaliados em 21/12 (`docs/audiovisual/reavaliacao-videos-1-a-4.md`): os 4 reprovam nas animações literais; o 3 também no som. Vídeo 1 refeito (v62). Próximos: 2, 3 e 4 no mesmo padrão; chegar a 15 antes da estreia |
| **Agentes** | 09 e 10: Testados, ainda não aprovados operacionalmente. 01 a 08: **Planejados**, com plano completo em `PLANO-AGENTES.md` (22/12). Estado provado de cada um em `AGENTES-STATUS.md` | Etapa 0: um vídeo inteiro pelo fluxo 09 → 10 → portão e carregamento anotado em conversa nova. Depois, Etapa 1 (Agente 01) e Etapa 2 (07 e 03) |
| **Método audiovisual** (20/12) | Custos fixos: ElevenLabs Starter, Claude, ChatGPT Go. Prontos e testados: checklist + crítico independente, biblioteca `tools/videos/lib`, Remotion renderizando, créditos do ElevenLabs só para narração (Eleven Music testado uma vez, 2.250 créditos), modelos de briefing e de imagem, guia por função (`docs/audiovisual/`). Auditoria no Claude Doc "Auditoria e plano audiovisual". | Usar o Remotion nas animações do vídeo 6 e medir versões até a aprovação (meta: até 5) |
| **Vídeos especiais** (histórias animadas e vídeo de abertura) | Imagens de O Lagosta prontas (estilo 3D). Vídeo de abertura em produção pelo André. Pipeline Wan 2.2 em estudo (sem placa de vídeo). | Terminar o vídeo de abertura e depois o reel de O Lagosta (é a 1ª história da /historias) |
| **Instagram · perfil e posts** | Perfil de criador configurado (17/12), bio e foto do curador. Estratégia em 3 frentes; prioridade nos vídeos em escala (meta: 1 a cada 2 dias). Posts do acervo só depois de ter audiência. **Estreia só com ≥ 15 vídeos prontos** (20/12). | Calendário de posts quando os 15 estiverem prontos |
| **Narração** | ElevenLabs Starter (31.220 créditos/mês), voz Rafael, conector ligado ao Claude. Rende cerca de 12 vídeos/mês; meta de 24 (11 vídeos novos até a estreia). | Confirmar o custo real por vídeo depois da promoção do MCP (até 31/12). **Teste do VoxCPM2** (grátis, Apache-2.0, roda no Kaggle) com o roteiro do vídeo 5: notebook em `tools/narracao/`, aguardando o André rodar e comparar (21/12) |
| **Marca e jurídico** | MEI aberto (09/12, CNPJ). Pedido da marca nominativa "Pipoca com Feijão" no INPI em 06/12 (classe 41). | Decidir o registro do mascote como marca figurativa (R$ 440) antes do lançamento |
| **Pagamentos** | Mercado Pago no CNPJ, só cartão, sem Pix. Mensal R$ 14,90 e Anual R$ 119,90 (R$ 9,99/mês). Fundadores em R$ 9,99. Pacotes de créditos na carteira. | Confirmar se os 4 fundadores já assinaram de novo na conta do CNPJ |
| **Custos de IA** | Crédito mensal de API do plano Max, com avisos em US$ 20 e US$ 5. Recarga automática desligada. | Sem pendência aberta |

## Decisões esperando o André
Lista completa em `DECISOES.md` › **Pendentes de decisão** e no Painel de operações.
