# Pipoca com Feijão — leia primeiro

Ponto de partida de **toda conversa nova** (site, vídeos, Instagram, negócio). Criado em 20/12/2026 para juntar o que estava espalhado. Leva 2 minutos.

## Ordem de leitura

1. **Este arquivo**: onde está cada coisa e o que vale sobre o quê.
2. **`docs/STATUS.md`**: como está cada frente hoje e qual é o próximo trabalho.
3. **`docs/DECISOES.md`**: as decisões que valem agora, as que foram substituídas e as que estão pendentes.
4. Depois, só o documento da frente em que você vai trabalhar (tabela abaixo).

`docs/PLANO.md` virou **histórico** (o diário de tudo que foi feito no site, ~250 KB). Consulte quando precisar saber *como* ou *quando* algo foi feito. Não precisa ler inteiro para começar.

## O que vale sobre o quê

Quando dois documentos discordam, vale o de cima:

1. O que o André disser na conversa.
2. `docs/DECISOES.md` (registro vigente).
3. `docs/posicionamento.md` (15/12/2026): o produto é a descoberta, a IA fica nos bastidores, a comunicação é humana.
4. Documento da frente (`historias.md`, `videos-instagram.md`…).
5. `docs/identidade-oficial.md` (10/12/2026), com as exceções anotadas no PLANO.md.
6. `docs/documento-mestre.md` e os planos de funil antigos (só como origem; muita coisa foi substituída).
7. **O código** é a verdade sobre o que está no ar (preços em `functions/_lib.js`, créditos em `functions/_creditos.js`).

## Onde está cada coisa

### No repositório (Sucsson/pipocacomfeijao)

| Arquivo | Assunto | Situação |
|---|---|---|
| `docs/AGENT_PROTOCOL.md` | Hierarquia (André → Crítico → Agente 01, o Diretor-Geral → agentes 02–09), fluxo de aprovação e mapa dos documentos oficiais | **Vigente** (21/12) |
| `docs/AGENTES-STATUS.md` | O que cada agente é de fato: estado, permissões, acionamento, testes e limites | **Vigente** (21/12) |
| `docs/PLANO-AGENTES.md` | Plano dos agentes 01 a 08: formato, fichas, etapas, testes | **Vigente** (22/12); próximo ciclo depois de fechar 09 e 10 |
| `docs/INDEPENDENT_CRITIC_PROTOCOL.md` | Agente 10: como auditar, escala de resultado, limites | **Vigente** (21/12) |
| `docs/STATUS.md` | Estado de cada frente e prioridades | **Vigente** |
| `docs/DECISOES.md` | Decisões vigentes, substituídas e pendentes | **Vigente** |
| `docs/ROADMAP.md` | Próximos 30 dias e marcos | **Vigente** |
| `docs/posicionamento.md` | Posicionamento e comunicação | **Vigente** (topo da hierarquia de marca) |
| `docs/porta-de-entrada.md` | Conta grátis: 1 ingresso + 9 títulos; filmes já marcados | **Vigente** (28/12) |
| `docs/historias.md` | Página /historias e "Comece por aqui" | **Vigente**: próximo trabalho do site |
| `docs/videos-instagram.md` | Regras e status dos vídeos em escala | **Vigente**: ler antes de qualquer vídeo |
| `docs/identidade-textual.md` | Identidade textual dos roteiros: as seis características e a conferência | **Vigente** (30/12): ler antes de escrever qualquer roteiro |
| `docs/audiovisual/` | Padrão de qualidade, método, checklist do crítico, briefing, modelo de imagem, **direção de áudio (Agente 09, `AUDIO_DIRECTION_GUIDELINES.md`)** | **Vigente**: ler `padrao-de-qualidade.md` antes de qualquer vídeo |
| `docs/arvore-das-descobertas.md` | Pé de feijão (vídeos = famílias), prévia do link da bio e faixa do card | **Vigente** (01/01/2027), em teste fora do site |
| `docs/roteiros/trailers/LEIA-ME.md` | Trailers autorais: regras, leitura de cada filme e pedidos de imagem | **Vigente** (01/01/2027): ler antes de qualquer trailer |
| `tools/videos/assets/README.md` | Peças fixas dos vídeos | **Vigente** |
| `docs/roteiros/` | Roteiros, briefings e pareceres por vídeo (vídeo 4, vídeo 6 Tokyo Sonata) | **Vigente** |
| `docs/pedidos-pesquisa.md` | Pedido padrão PCF-IMPORT v1 (ChatGPT/Gemini/Grok) | **Vigente** |
| `curadoria/LEIA-ME.md` | Como conferir "onde assistir" e montar lotes | **Vigente** |
| `docs/identidade-oficial.md` | Identidade, experiência e diretrizes | Vigente, **com exceções** (frases, chat e paleta mudaram depois) |
| `docs/monetizacao-recuperacao.md` | Crédito de recuperação da conta grátis | **Superado** (20/12): vira e-mail com mais uma história |
| `docs/funil-maratona.md`, `maratona-diretrizes-visuais.md` | Maratona dos 3 ingressos | **Só do assinante** (28/12): "Comece por aqui" |
| `docs/plano-funil-vendas.md`, `plano-funil-v5.md` | Planos de funil de 11/12 | **Superados em grande parte** (porta de entrada agora é /historias) |
| `docs/documento-mestre.md` | Planejamento original (ainda como FDC) | **Histórico**: várias regras substituídas |
| `docs/atualizacoes-dez2026.md` | Grau de Feijão, chat, Meu Perfil, comunidade | Executado; detalhes no PLANO.md |
| `docs/painel-inteligencia.md`, `auditoria-painel.md` | Painel de Controle | Referência técnica |
| `docs/PLANO.md` | Diário completo de execução do site | **Histórico** |
| `README.md` | Como o site funciona (técnico) | **Desatualizado** em partes (ver DECISOES.md › Pendentes) |

### Fora do repositório (artefatos e Docs do André no Claude)

| Nome | Tipo | Situação |
|---|---|---|
| Pipoca com Feijão · Vídeos prontos (https://claude.ai/artifact/Ks7e2pRWjUVXkGHTvFVTUS) | Página | **Vigente**: última versão de cada vídeo, com capa e botão de baixar |
| Pipoca com Feijão · Painel de operações (https://claude.ai/artifact/YQgBoYnX3vKdZtxPZznpHc) | Planilha | **Vigente**: abas Tarefas, Decisões pendentes e Frentes (criada em 20/12/2026). Edite pelo conector Claude Docs |
| Roteiros dos vídeos · Pipoca com Feijão (https://claude.ai/artifact/UbGmaPuH2SnFKFS6WLfiHP) | Doc | **Vigente**: só os textos de todos os roteiros; atualizar junto com `docs/roteiros/` |
| Pipoca com Feijão – nova porta de entrada | Design | **Vigente**: protótipo aprovado da /historias |
| Formato Arquivo — reels diários do Pipoca com Feijão | Doc | **Vigente**: manual do formato dos vídeos em escala |
| Jornada do encantamento — roteiros do Instagram | Doc | Manual editorial dos vídeos especiais (histórias animadas) |
| Plano de lançamento do Instagram | Doc | Em execução desde 17/12 (perfil configurado) |
| Instagram do Pipoca com Feijão: estratégia | Doc | Base da estratégia em 3 frentes |
| Estreia do Instagram | Design | Peças de estreia |
| Briefing do mascote | Doc | Redesenho do curador (feijão de óculos e jaqueta) |
| Auditoria do site — diagnóstico e plano de conversão | Doc | Histórico (10/12) |
| Protótipo · Maratona Pipoca com Feijão | Página | Histórico |
| Pipoca com Feijão (antiga "Filmes Fora da Caixa") | Página **pública** | Desde 20/12/2026 é só um aviso de mudança com botão para o site (`?utm_source=pagina_antiga`) |

### Na memória do Claude
Preferências de trabalho do André (vídeos, links diretos, publicar PRs testados etc.) e um resumo do projeto. A memória é um complemento: **a fonte oficial é o repositório**.

## Quando o André for postar um vídeo (pedido dele, 31/12/2026)
Lembrar, antes de qualquer outra coisa: se o vídeo pede palavra-chave, a resposta automática tem de estar ligada e testada. Lista em `docs/videos-instagram.md` (Palavra-chave = resposta automática).

## Rotina de fechamento (todo trabalho relevante)

Antes de dar um trabalho por concluído:
1. O entregável existe e foi testado (site publicado, vídeo na página Vídeos prontos, doc salvo).
2. Bate com `DECISOES.md`? Se mudou alguma regra, registrar lá (a antiga vira SUPERADO, com data).
3. Atualizar `STATUS.md` da frente (uma ou duas linhas, não um diário).
4. Mudança técnica do site: registrar também no `PLANO.md`, como sempre.
5. Atualizar o Painel de operações (tarefa concluída, nova tarefa, decisão pendente).

Nada disso é automático: cada conversa precisa fazer a atualização.
