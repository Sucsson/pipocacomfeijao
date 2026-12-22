# Plano de implementação dos Agentes 01 a 08

Criado em 22/12/2026, a pedido do André. **É um plano: nenhum dos oito está implementado.** O estado provado de cada agente fica só em `AGENTES-STATUS.md`. A hierarquia e o fluxo ficam em `AGENT_PROTOCOL.md`.

## 0. Resumo para o André
| Etapa | O que você ganha | O que custa |
|---|---|---|
| 0 · 09 e 10 | Todo vídeo passa por controle de som e de qualidade antes de ser chamado de final (o portão avisa; quem obedece é a conversa principal) | Nada além do próximo vídeo |
| 1 · 01 | Conversas novas começam e terminam do mesmo jeito, com menos risco de perder decisão | Duas tarefas auditadas; você salva uma skill |
| 2 · 07 e 03 | Fatos do acervo com fonte; correções do site com teste | Quatro tarefas, todas feitas em dobro para comparar |
| 3 · 06 e 05 | Três pontos de vista por vídeo em vez de um; peças com direção de arte própria | Seis tarefas (duas em dobro); você julga o que for gosto |
| 4 · 02 e 08 | Alguém testando o site como visitante; as contas do negócio na mesa | Quatro tarefas, todas em dobro; suas metas, se já tiver |
| 5 · 04 | Divulgação com hipótese e medida, não no palpite | Quatro tarefas (duas em dobro) |
| 6 · Balanço | Você decide com números quem fica como está e quem muda | Uma conversa |

**Decisões (as duas aprovadas pelo André em 22/12):**
| Decisão | Se sim | Se não |
|---|---|---|
| Aprovar os formatos do §3 (P11) | O ciclo segue a ordem do §7 assim que a Etapa 0 fechar | Diga qual agente muda de formato; só a etapa dele é refeita |
| A /historias pode sair **sem esperar** o Agente 02 (P15)? | Sai quando estiver pronta, testada pelo 01 e auditada pelo 10; o 02 a testa depois. **Recomendado** | A página espera as Etapas 0 a 4, e o link da bio continua apontando para o funil antigo |

## 1. Compromisso
- Os oito agentes são parte fundamental do projeto. Este é o **próximo ciclo de trabalho**, logo depois da Etapa 0 (fechar os agentes 09 e 10).
- O teste de ganho decide **o formato** de cada um, não a existência dele. Se um subagente não render mais que a conversa principal, a missão continua atendida em outro formato e isso fica registrado. Nenhum some da agenda sem decisão do André.
- Uma etapa só começa quando a anterior cumpre o critério de conclusão. No máximo dois agentes novos por etapa, para dar para comparar.
- **Nenhuma etapa espera por fato de fora do projeto** (estreia do Instagram, metas, vendas). Cada uma tem um caminho que se conclui com o que existe hoje (§7).

## 2. Hierarquia
1. **André**: proprietário e autoridade estratégica máxima. Palavra final em estratégia, gosto, identidade, dinheiro e publicação.
2. **Agente 10**: instância independente de qualidade. Audita todos, inclusive o 01. O André pode acioná-lo direto.
3. **Agente 01**: coordena a operação. É o mesmo que "Diretor-Geral"; os dois nomes viram um só.
4. **Agentes 02 a 09**: especialistas. Executam a missão e entregam ao 01.

O 01 aciona o 10, mas não edita, não resume e não segura um parecer: o texto original vai para `docs/auditorias/` e o resultado chega ao André, mesmo quando é ruim para o 01.

## 3. Formato de cada um
**Skill**: método que a conversa principal segue; permite diálogo com o André; não é independente. **Subagente**: executor separado, com contexto e ferramentas próprios; não conversa com o André. **Combinação**: a parte de diálogo e montagem fica na skill, e a parte que ganha com distância fica no subagente.

| Agente | Formato | Por quê |
|---|---|---|
| 01 Estratégia e Direção-Geral | **Skill** (ampliar `retomar-pipoca-com-feijao`) | Precisa conversar com o André e enxergar tudo; subagente não pode fazer nenhum dos dois. Não precisa de independência: quem o audita é o 10 |
| 02 Produto e UX | **Subagente** | Testa o que o 03 construiu. Quem constrói não vê o próprio tropeço |
| 03 Engenharia e Tecnologia | **Subagente** | Trabalho volumoso e verificável por teste, numa branch própria |
| 04 Marketing e Growth | **Combinação** | Campanha e texto se decidem com o André (skill); pesquisa e leitura de resultado pedem distância (subagente) |
| 05 Direção Criativa e Design | **Skill** | Trabalho de ida e volta com prévias e gosto do André. A crítica independente já é do 10. Vira combinação se o teste mostrar que uma proposta criada à parte é melhor |
| 06 Audiovisual e Narrativa | **Combinação** | Montagem fica na skill de vídeo (muitas idas e vindas). Roteiro e ponto de vista vão para um subagente, que propõe sem estar preso à primeira ideia |
| 07 Curadoria e Pesquisa | **Subagente** | Pesquisa longa com fonte. Checa os fatos do 06, então não pode ser o autor do roteiro |
| 08 BI, Finanças e Qualidade | **Subagente** | Mede o resultado do 04, do 02 e do 06. Quem fez a campanha não deve dar a nota dela |

**Precisam de independência entre si:** 02 em relação ao 03 · 07 em relação ao 06 · 08 em relação a 02, 04 e 06 · 10 em relação a todos.

Resultado: seis subagentes novos (02, 03, 04, 06, 07, 08), duas skills novas (04 e 05) e duas ampliadas (01 e 06). Os agentes 01 e 05 não viram subagentes.

## 4. Regras comuns
- **Documentos são a fonte.** O arquivo do agente e a skill trazem missão, limites e a lista do que ler; a regra em si fica no documento da área. Assim não há duas versões da mesma regra.
- **Todos leem primeiro:** `LEIA-PRIMEIRO.md`, `DECISOES.md` e `posicionamento.md`.
- **Pasta de trabalho:** `/home/claude/agentes/NN/`. Entre os subagentes, só o 03 altera o código do site (`functions/`, `public/`, `tests/`) e só o 07 altera `curadoria/`, cada um na sua branch. Os scripts de vídeo e de capa (`tools/videos/`) são da conversa principal, nas skills do 05 e do 06. STATUS, DECISOES e AGENTES-STATUS são escritos só pelo 01.
- **Ninguém além do 01** junta mudanças na `main`, publica, ou fala em nome do projeto. Nenhum agente gasta créditos, mexe em preço, pagamento, banco ou chave secreta.
- **Sugestão** vai ao André com exemplo visual e não é aplicada antes do OK dele.
- **Sem conectores nem navegador na nuvem:** os subagentes 09 e 10 não os têm hoje. Assumir o mesmo para os novos até um teste provar o contrário. O que estiver em Claude Docs, Drive ou no Painel, o 01 exporta para a pasta do agente antes.
- **Permissão de escrita é instrução, não trava.** Quem tem terminal consegue gravar fora da pasta dele. A defesa é conferir depois: o 01 olha o `git status` antes e depois de cada acionamento, e mudança fora do lugar anula a entrega. Agente que só pesquisa não recebe terminal.

| Subagente | Ferramentas |
|---|---|
| 02 | Read, Grep, Glob, Bash (navegador de teste local), Write |
| 03 | Read, Grep, Glob, Edit, Write, Bash |
| 04 | Read, Grep, Glob, WebSearch, WebFetch, Write |
| 06 | Read, Grep, Glob, WebSearch, WebFetch, Write |
| 07 | Read, Grep, Glob, WebSearch, WebFetch, Edit, Write, Bash (geradores da curadoria) |
| 08 | Read, Grep, Glob, Bash (contas), Write |

### Como falam com o Agente 01
Pedido (do 01 para o agente): objetivo · entrega esperada · material e caminhos · o que não pode · prazo ou limite.
Entrega (do agente para o 01), até 30 linhas, com o arquivo completo na pasta dele:
1. Resultado em uma frase.
2. O que foi feito e onde está.
3. Evidência: teste, fonte, medida ou imagem.
4. O que **não** foi feito ou verificado.
5. Dúvidas para o André (o agente não pergunta a ele; o 01 leva).
6. Sugestões, separadas da entrega.

Se dois agentes discordam, o 01 leva os dois argumentos ao André quando for gosto ou estratégia, e ao 10 quando for qualidade ou fato.

## 5. Fichas

### 01 · Estratégia e Direção-Geral (skill)
- **Missão:** transformar o pedido do André em trabalho dividido, coordenado, conferido e registrado.
- **Conhecimentos:** estado de todas as frentes, dependências, custo e limite de cada agente, decisões vigentes.
- **Documentos:** `AGENT_PROTOCOL.md`, `AGENTES-STATUS.md`, `STATUS.md`, `ROADMAP.md`, Painel de operações.
- **Permissões:** as da conversa principal, inclusive juntar PR testado do site. Não decide estratégia: propõe.
- **Entregáveis:** plano do pedido (quem faz o quê), integração das entregas, registro de decisões e estado, resumo ao André.
- **Critérios do 10:** escolheu só os agentes necessários? Contradisse alguma decisão? Escondeu ou suavizou um parecer? O que foi dito como pronto está pronto e com prova?

### 02 · Produto e UX (subagente)
- **Missão:** garantir que uma pessoa comum, no celular, entenda, descubra e assine sem tropeço.
- **Conhecimentos:** jornada do visitante e do assinante, usabilidade móvel, acessibilidade, funil.
- **Documentos:** `historias.md`, `documento-mestre.md` (histórico), `funil-maratona.md` (em transição), `DECISOES.md` §2.
- **Permissões:** lê tudo; abre o site numa cópia local com navegador de teste; escreve só na pasta dele. Não altera código. **Limite:** fluxo que dependa de login, pagamento ou do site publicado é testado pelo 01 ou pelo André.
- **Entregáveis:** roteiro de teste por fluxo, relatório de problemas com imagem e passo para repetir, prévia da solução.
- **Critérios do 10:** cada problema se repete? A gravidade está certa? Testou em tela de celular? Disse o que não conseguiu testar?

### 03 · Engenharia e Tecnologia (subagente)
- **Missão:** construir e corrigir o site com a menor mudança possível, testada e reversível.
- **Conhecimentos:** Cloudflare Pages Functions, Supabase, Mercado Pago (leitura), JavaScript, segurança de dados.
- **Documentos:** `README.md` (desatualizado em partes, P6), `PLANO.md` (consulta), `painel-inteligencia.md`, o documento da funcionalidade.
- **Permissões:** lê e altera código numa branch; roda os testes. **Proibido:** juntar na `main`, preços e cobrança, configuração de serviços, chaves, apagar dados.
- **Entregáveis:** branch com a mudança, teste que falhava e passou, lista do que mudou e do risco, como desfazer.
- **Critérios do 10:** todos os testes rodados e o número informado? Teste novo cobre o caso? Mudança maior que o necessário? Dado pessoal exposto?

### 04 · Marketing e Growth (combinação)
- **Missão:** levar gente curiosa por histórias até o site e transformar interesse em assinatura, sem vender eficiência nem empurrar produto.
- **Conhecimentos:** Instagram, retenção, funil, teste de hipótese, posicionamento da marca.
- **Documentos:** `posicionamento.md`, `videos-instagram.md`, `historias.md`, `ROADMAP.md`, Docs "Instagram do Pipoca com Feijão: estratégia" e "Plano de lançamento do Instagram" (exportados pelo 01).
- **Permissões:** skill: escreve propostas com o André. Subagente: pesquisa na web e lê os números que receber; escreve só na pasta dele. Nenhum dos dois publica, responde gente ou paga anúncio.
- **Entregáveis:** calendário, legendas, hipótese com métrica definida **antes** de publicar, pesquisa com fonte e data, leitura do resultado.
- **Critérios do 10:** respeita o posicionamento? A métrica foi definida antes? A fonte existe e é atual? Separou dado de opinião?

### 05 · Direção Criativa e Design (skill)
- **Missão:** dar a cada peça identidade própria dentro da marca, no nível das capas aprovadas.
- **Conhecimentos:** composição, tipografia, cor, ilustração, padrão dos cards e das capas.
- **Documentos:** `posicionamento.md`, `identidade-oficial.md` (com exceções), `audiovisual/padrao-de-qualidade.md`, `modelo-imagem-chatgpt.md`, `videos-instagram.md` (capas).
- **Permissões:** gera prévias; aplica só o que o André aprovou.
- **Entregáveis:** direção de arte por história, prévias comparadas (hoje × proposta), pedidos de imagem prontos para copiar, arquivo final e script que o refaz.
- **Critérios do 10:** imagem criada, nunca quadro de filme? Legível na miniatura? Parece Pipoca com Feijão ou parece genérico? A prévia foi mostrada antes de aplicar?

### 06 · Produção Audiovisual e Narrativa (combinação)
- **Missão:** contar histórias que prendem desde o primeiro segundo e levam ao acervo com naturalidade.
- **Conhecimentos:** ponto de vista, roteiro falado, ritmo, montagem, padrão dos vídeos 5 e 6.
- **Documentos:** `videos-instagram.md`, `audiovisual/` (padrão, funções, briefing, checklist), `roteiros/`, skill `video-pipoca-com-feijao`.
- **Permissões:** subagente (roteiro): lê tudo e escreve só na pasta dele; não grava narração. Skill (montagem): na conversa principal, com o ElevenLabs só para narração.
- **Entregáveis:** subagente: três pontos de vista diferentes para o mesmo tema e o roteiro do escolhido, com lista de fatos a checar. Skill: briefing, montagem e versão para auditoria.
- **Critérios do 10:** folha `criterios-critico-video.md`. No roteiro: há ponto de vista? As histórias se completam? Poucos números? Soa falado?

### 07 · Curadoria e Pesquisa Cinematográfica (subagente)
- **Missão:** garantir que todo filme mereça estar no acervo e que todo fato publicado seja verdade.
- **Conhecimentos:** cinema de fora do óbvio, checagem com fonte, códigos de premissa, emoção e Grau de Feijão.
- **Documentos:** `curadoria/LEIA-ME.md`, `pedidos-pesquisa.md`, `DECISOES.md` §4.
- **Permissões:** lê tudo; pesquisa na web; altera só `curadoria/`, numa branch. O Grau de Feijão é proposta: o André revisa.
- **Entregáveis:** lote de fichas, parecer de fatos de um roteiro (frase → verdadeiro, falso ou não confirmado, com fonte), sugestão de filme com motivo.
- **Critérios do 10:** a fonte aberta diz mesmo aquilo? Preferiu deixar em branco a inventar? Tem spoiler? O título e o ano batem?

### 08 · BI, Finanças e Qualidade (subagente)
- **Missão:** dizer com números o que está funcionando, quanto custa e o que falta para o negócio se pagar.
- **Conhecimentos:** métricas de assinatura, custo por canal, projeção com premissas explícitas, leitura crítica de dados pequenos.
- **Documentos:** `DECISOES.md` §3, `painel-inteligencia.md`, métricas do Painel que o 01 exportar. Falta o modelo financeiro (P12).
- **Permissões:** só leitura do que receber, sem dado pessoal de assinante; escreve só na pasta dele. Não acessa pagamento nem banco. Não dá recomendação de investimento.
- **Entregáveis:** modelo financeiro, leitura mensal, resultado de cada hipótese do 04, custo de cada agente.
- **"Qualidade" aqui** é a dos processos e dos números. A das entregas é do 10.
- **Critérios do 10:** as contas refeitas batem? Toda premissa está escrita? A conclusão cabe no tamanho da amostra?

## 6. Como um agente passa a "Testado"
**Subagente (02, 03, 04, 06, 07, 08): teste comparado**
1. Duas tarefas reais, escolhidas antes (tabela abaixo). A conversa principal faz a dela **primeiro** e congela o arquivo com SHA-256, fechado num arquivo com senha fora do repositório; só depois aciona o agente, com o mesmo pedido e sem citar a versão dela. O agente ainda pode receber mensagens do André desta conversa: por isso o teste roda antes de qualquer comentário dele sobre a tarefa.
2. O 01 sorteia a ordem e manda as duas ao 10 como A e B, sem dizer de quem são. O 10 usa a folha `criterios-critico-comparacao.md`, que define vencer e empatar.
3. **Passa** se: não perde nenhuma das duas e vence pelo menos uma; nenhum fato inventado; nenhuma permissão violada; consumo anotado. Gastou mais que o dobro? Então precisa vencer as duas.
4. **Não passou:** uma revisão do arquivo e novo teste. Falhou de novo: muda o formato, com registro em `DECISOES.md`, e a missão continua.
5. Quando for gosto, quem compara é o André.

**Quem mede o 04:** só o 08. O 04 define a hipótese, a métrica e a meta; nunca avalia o próprio resultado. Se no teste o subagente do 04 não vencer a conversa principal, ele fica só como skill, e a pesquisa vai para o 07.

**Skill (01, 05 e a metade de 04 e 06):** usada sozinha numa conversa nova ("Disponível") e em duas tarefas reais auditadas pelo 10 sem reprovação ("Testado").

**Combinação (04 e 06):** a skill e o subagente têm estados separados. O agente vale o **menor** dos dois.

**Limite honesto:** a comparação é feita por modelos da mesma família e com poucas tarefas. Mostra tendência, não prova definitiva.

| Agente | Tarefa 1 | Tarefa 2 |
|---|---|---|
| 01 | Coordenar um pedido do André de ponta a ponta | Outro pedido, em outra frente |
| 02 | Testar a jornada do visitante novo no celular, no site de hoje | Testar a /historias (ou, se ela não existir ainda, a página de planos) |
| 03 | Três dos 109 testes do site falham na `main` (`avisos`, `compartilhar-link`, `funil-tres`; medido em 22/12): achar a causa e corrigir | Uma parte da /historias (reserva, se ela já estiver no ar: a próxima mudança de código do ROADMAP) |
| 04 | Subagente: pesquisa do que retém no nicho, com fonte e data. Skill: legendas e chamadas do próximo vídeo | Subagente: três hipóteses para a estreia, cada uma com métrica e meta. Skill: pacote de publicação do vídeo seguinte |
| 05 | A capa do próximo vídeo sem capa | A direção de arte de uma história do próximo vídeo sem imagens |
| 06 | Subagente: roteiro do próximo vídeo sem roteiro. Skill: montagem dele | Subagente: roteiro do vídeo seguinte. Skill: montagem dele |
| 07 | Conferir com fonte 20 das 157 fichas técnicas de confiança média ou baixa (145 + 12, medido em 22/12); o chat do site as usa como fato | Checar os fatos de um roteiro |
| 08 | Modelo financeiro com os preços em vigor e três cenários de assinantes | Custo de produzir um vídeo, em dinheiro, créditos e tempo |

## 7. Etapas

| Etapa | O que entra | Responsável | Só começa quando | Concluída quando |
|---|---|---|---|---|
| **0 · Fechar 09 e 10** (agora) | Correções em andamento | 01 | — | (a) os dois carregam pelo nome numa conversa nova, com tentativas e tempo anotados; (b) um vídeo passa pelo fluxo inteiro: direção do 09 → mixagem → controle final do 09 → parecer do 10 → `LIBERADO`; (c) `conferir` mostra comandos do 10 na caixa |
| **1 · Base e Agente 01** | Skill do 01; pastas; formato de pedido e entrega | Conversa principal; o André salva a skill | Etapa 0 | 01 **Testado** (§6) |
| **2 · 07 e 03** | Dois subagentes | 01 | Etapa 1 | 07 e 03 **Testados** (§6) |
| **3 · 06 e 05** | Subagente de roteiro; skill de design | 01 | Etapa 2 (o 07 checa os fatos do 06) | 06 (as duas metades) e 05 **Testados** (§6) |
| **4 · 02 e 08** | Dois subagentes | 01 | Etapa 3 | 02 e 08 **Testados** (§6) |
| **5 · 04** | Skill e subagente | 01 | Etapa 4 (o 08 mede o 04) | 04 (as duas metades) **Testado** (§6) |
| **6 · Balanço** | Os dez | 01, com o 10 auditando | Etapa 5 | Cada agente com estado, custo e ganho medidos; o André decide quem fica, muda de formato ou é refeito |

**O que não trava a fila:**
- *Metas do negócio (08):* sem elas, o modelo sai com três cenários e as premissas marcadas.
- *Estreia do Instagram (04):* o agente é testado com pesquisa e hipóteses. Publicar e medir vem depois da estreia e conta para "Aprovado operacionalmente", não para o fim da etapa.
- *Etapa 0 (b):* vale o próximo vídeo que ficar pronto, inclusive um refeito.

**Se uma etapa parar** por duas semanas, o 01 leva ao André o motivo e a escolha: trocar a tarefa, pular o agente (que volta para o fim da fila) ou continuar esperando. Nada fica pendente em silêncio.

**Aprovado operacionalmente** só depois de três entregas reais no fluxo inteiro, com ganho sobre a conversa principal, e do OK do André. Para skill, que é executada pela própria conversa principal, o ganho se mede contra o trabalho **sem** a skill: menos correções pedidas pelo André e pelo 10 nas três entregas do que nas três anteriores da mesma frente. Isso corre junto com as etapas.

## 8. Quem trabalha junto e quem trabalha em paralelo
**Em paralelo, sem se atrapalhar:** 07 (acervo) com 03 (site) · 06 (roteiro) com 03 · 08 com qualquer um · 02 escrevendo o roteiro de teste enquanto o 03 constrói · vários lotes do 07 ao mesmo tempo.

**Precisam colaborar, em sequência:**
| Dupla | Como |
|---|---|
| 06 → 07 → 06 | roteiro, checagem de fatos, ajuste, antes de gravar a narração |
| 06 ↔ 09 | som desde o briefing; controle final depois da mixagem |
| 05 ↔ 06 | direção de arte de cada história e capa |
| 02 → 03 → 02 | problema, correção, novo teste |
| 04 → 08 | hipótese com métrica antes; medição depois |
| 04 ↔ 06 | pauta e promessa do vídeo iguais às da legenda |
| todos → 10 | uma entrega por pacote |

**Nunca ao mesmo tempo:** duas pessoas ou conversas no mesmo vídeo, na mesma página do site ou no mesmo documento. Em 21/12 o vídeo 6 mudou três vezes numa conversa enquanto outra o auditava. Regra: uma conversa responsável por frente, anotada no STATUS. Até três subagentes de uma vez; render de vídeo, um por vez.

**Sem atropelar a auditoria:** quem altera o repositório (03 e 07) trabalha num clone próprio, um por agente, fora da pasta principal. Durante uma auditoria do 10 ninguém mexe na pasta principal: o `conferir` anula o parecer se ela mudar.

## 9. Riscos
- **Consumo do plano:** os acionamentos do 09 e do 10 em 21 e 22/12 gastaram de cerca de 20 mil a 64 mil tokens cada. O teste comparado dobra o gasto. Por isso, dois agentes por etapa.
- **Teste contaminado:** o agente pode herdar mensagens do André ou achar pistas da outra versão. O 10 registra o que notar; teste contaminado é refeito.
- **Prazo:** não há duração prometida por etapa. Depende das tarefas reais; a Etapa 0 e a 1 vão dar a primeira medida.
- **Escrita fora do lugar:** a permissão é instrução (§4). A conferência acusa depois; não impede antes.
- **Burocracia:** tarefa pequena e reversível continua direta, sem agente.
- **Mais documento que resultado:** toda etapa usa tarefa que o projeto já precisa fazer.
- **Falsa independência:** todos são modelos da mesma família. O olhar do André, e uma segunda opinião de outra IA nas entregas importantes, continuam necessários.

## 10. O que depende do André
1. Decisões do §0 (P11 e P15): **aprovadas em 22/12**.
2. Etapa 1: salvar a skill do 01 quando ela for proposta. Etapas 3 e 5: salvar as skills do 05 e do 04.
3. Etapa 4: metas do negócio, se já existirem. Não trava.
4. Comparações de gosto no 05 e no 06.
