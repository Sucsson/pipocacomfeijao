# Parecer do Agente 10 · plano-agentes-a

## 1. Resultado
**APROVADO COM RESSALVAS.** Os nove itens do pedido estão cobertos, toda etapa tem critério de conclusão e nenhum agente é dado como implementado. O André já pode decidir o formato (P11). As correções 1 a 4 entram antes da Etapa 1.

## 2. O que foi aberto
**Medido:** os arquivos do manifesto conferem com o SHA-256.
**Lido inteiro:** PEDIDO, dois critérios, seis documentos.
**Não verificado (sem prova no pacote):** 109 testes com três falhando; 157 fichas (a soma 145 + 12 fecha); 20 a 60 mil tokens por acionamento; três mudanças do vídeo 6 em 21/12; existência dos documentos citados nas fichas.

## 3. Avaliação
| Critério | Nota | Evidência | Base |
|---|---|---|---|
| Atende ao pedido | 9 | Itens 1 a 9: Etapa 0; §5; §3; §3; §5; §7; §8; §2; AGENTES-STATUS. Item 6 parcial: critérios desiguais | Verificado |
| Verdade | 8 | Formatos e etapas iguais em PLANO, STATUS e P11; números sem prova no pacote | Verificado |
| Coerência | 6 | Problemas 1, 2, 3 e 5 | Verificado |
| Executável | 6 | Início e fim em todas; sem responsável por etapa nem estimativa | Verificado |
| Justificativa | 8 | Motivo próprio para cada formato | Opinião |
| Riscos | 7 | Franco sobre custo e falsa independência; omite os problemas 4 e 6 | Opinião |
| Leitura | 7 | Explica skill e subagente; §10 não diz o que muda com cada escolha | Opinião |

Estratégia: boa, usa trabalho que o projeto já precisa fazer. Narrativa, criatividade, identidade e público: pouco aplicáveis a documento interno.

## 4. Pontos fortes
- Independência definida por par (02/03, 07/06, 08/quem é medido).
- O 01 não pode editar, resumir nem segurar parecer (§2).
- O teste pode reprovar um formato sem apagar a missão (§1).
- O limite da comparação está declarado (§6).

## 5. Problemas, por gravidade
**Importantes**
1. **Concluir a etapa não garante agente testado.** O §6 exige duas tarefas e teste comparado de todo subagente. A Etapa 4 pede do 08 só o modelo financeiro; a 5 não exige que o 04 passe no teste. O §7 lista uma tarefa só para 02, 05, 06 e 08, e nenhuma para o 04.
2. **Combinações sem regra de estado.** O §6 define teste de skill só para 01 e 05. Falta a metade skill do 04 e do 06, e o STATUS dá um só estado por agente.
3. **Decisões em conflito, ambas APROVADO** (DECISOES §6). 21/12: "os demais só se demonstrarem ganho real". 22/12: o ganho define o formato, não a existência. A antiga não desceu para Superadas, como manda o registro; uma conversa nova pode seguir a errada. Outra linha de 21/12 ainda põe "agentes 01–09" abaixo do Diretor-Geral, que é o 01.
4. **O fim do ciclo depende de fatos externos, sem alternativa.** A Etapa 5 espera o Instagram, que exige 15 vídeos (o ROADMAP conta 4 finais); a 6 espera a 5; a 4 espera metas do André. É o "indefinidamente pendente" que ele não quer.

**Médios**
5. **Ordem contraditória.** §1: uma etapa só começa quando a anterior termina. §7: a 4 depende da 2 e pode andar com a 3, somando quatro agentes novos, não dois.
6. **Permissão é instrução, não trava.** As fichas dizem "escreve só na pasta dele"; o STATUS mostra que só a instrução limita o 09. O plano não avisa nem lista ferramentas por agente.
7. **Teste A/B sem folha nem ordem.** Não define "vencer", nem como a conversa principal, que aciona o agente, fica sem ver a resposta dele.
8. **/historias pode sair antes do 02 ou esperar por ele.** O ROADMAP a prevê para 27/12 a 02/01; o 02 só entra depois das Etapas 0, 1 e 2.

**Menores**
9. "Só o 03 altera código" (§4) conflita com os scripts do 05 e da montagem do 06.
10. O 04 usa Docs externos, mas o §4 supõe subagentes sem conectores. Falta dizer que o 01 exporta.

## 6. Correções exigidas
**Antes da Etapa 1**
1. Exigir "Testado" pelo §6 em todo subagente e nomear as duas tarefas de cada um.
2. Dar estado separado à skill e ao subagente de 04 e 06; o agente vale o menor.
3. Mover a regra de 21/12 para Superadas e corrigir "01–09".
4. Criar saída para a espera externa: por exemplo, testar o 04 com pesquisa e hipótese antes da estreia e medir depois.

**Antes da Etapa 2**
5. Alinhar §1 e §7; incluir responsável, ferramentas e o risco 6.
6. Escrever a folha A/B: a conversa principal entrega primeiro; critérios fixos; empate definido.
7. Decidir com o André se a /historias espera o 02.
8. Ajustar o texto dos problemas 9 e 10.

## 7. O que a faria memorável
Abrir com uma página para o André: ganho e custo de cada etapa, e cada decisão com a consequência do sim e do não. Hoje o plano é sólido e honesto, mas fala mais com quem executa do que com quem decide.

## 8. Contaminação recebida
- Mensagens do André a outra conversa: "perfeito", "deixaria o titulo original", "tudo certo", "1. de boa. 3. tranqiuilo. 3. mantem", "por enquanto nao", e o pedido deste plano, igual ao de `criterios/`.
- Preferências e perfil salvos; CLAUDE.md, com histórico de carregamento do 10.
- No pacote, STATUS e DECISOES citam pareceres de outras entregas (filtro liberado no PEDIDO).

Nada opinava sobre este plano; não usei como prova. O PEDIDO.md foi aberto pela ferramenta de leitura; os comandos de terminal passaram pela caixa.
